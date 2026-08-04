import concurrent.futures
import numpy as np
import pandas as pd
import logging
logger = logging.getLogger(__name__)
from datetime import datetime, timedelta, timezone
from cfg.apiconfig import APIConfig

# Direction Bins (N, NE, E, SE, S, SW, W, NW)
dir_bins = [0, 45, 90, 135, 180, 225, 270, 315, 360]
dir_labels  = ["N", "NE", "E", "SE", "S", "SW", "W", "NW"]

# Wave Height Bins (m)
hgt_bins    = [0, 0.5, 1, 2, 4]
hgt_labels  = ["0-.5", ".5-1", "1-2", "2-4"]

# Wind Speed Bins (kt)
spd_bins    = [0, 5, 10, 15, 20, 999]
spd_labels  = ["0-5", "5-10", "10-15", "15-20", "20+"]

# Current Speed Bins (kt) — mm/s converted to knots
current_spd_bins   = [0, 0.25, 0.5, 1.0, 1.5, 999]
current_spd_labels = ["0-0.25", "0.25-0.5", "0.5-1.0", "1.0-1.5", "1.5+"]

ms_to_knots   = 1.94384
mms_to_knots  = 0.00194384  # mm/s -> kt conversion factor


class Initializer(APIConfig):

    def generateChunks(self, sd, ed):
        chunks    = []
        currentsd = sd
        while currentsd <= ed:
            currented = min(currentsd + timedelta(days=13), ed)
            chunks.append({
                "start": currentsd.strftime("%Y-%m-%d"),
                "end":   currented.strftime("%Y-%m-%d"),
            })
            currentsd = currentsd + timedelta(days=14)
        return chunks

    def setupParameters(self, station, sd, ed):
        self.base    = "https://mw.buoybay.noaa.gov/api/v1"
        self.key     = "f159959c117f473477edbdf3245cc2a4831ac61f"
        self.station = station
        self.sd      = sd
        self.ed      = ed
        logger.info(f"Parameters set for station {self.station} ({self.sd} to {self.ed})")
        return self

    def getMeasurementStats(self, df, sd, ed, primary_col):
        """Returns days, actual count, expected count, and operational %."""
        sd_dt = datetime.strptime(sd, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)
        ed_dt = datetime.strptime(ed, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)
        days = (ed_dt - sd_dt).days

        sd_epoch = int(sd_dt.timestamp())
        ed_epoch = int(ed_dt.timestamp())
        df_window = df[(df["epoch"] >= sd_epoch) & (df["epoch"] <= ed_epoch)]

        if df_window.empty or primary_col not in df_window.columns:
            return days, 0, 0, 0.0

        actual = int(df_window[primary_col].notna().sum())
        total_s = (ed_dt - sd_dt).total_seconds()

        diffs = df_window.sort_values("epoch")["epoch"].diff().dropna()
        # Filter out 0 and negative time diffs caused by duplicate API timestamps
        normal = diffs[(diffs > 0) & (diffs <= 3600)]
        interval_s = int(normal.min()) if len(normal) > 0 else 360

        expected = int(total_s / interval_s) + 1
        pct = round((actual / expected * 100), 1) if expected > 0 else 0

        logger.debug(
            f"{self.station} — interval: {interval_s}s ({interval_s / 60:.1f} min), "
            f"expected: {expected}, actual: {actual}, operational: {pct}%"
        )
        return days, actual, expected, pct

    def fetchChunk(self, chunk):
        sd = f"{chunk['start']}T00:00:00Z"
        ed = f"{chunk['end']}T23:59:59Z"

        logger.info(f"Fetching chunk {chunk['start']} -> {chunk['end']}")

        with concurrent.futures.ThreadPoolExecutor(max_workers=10) as executor:
            # Wave futures
            f_wave_hgt = executor.submit(self.fetch_var, "sea_surface_wave_significant_height", sd, ed)
            f_wave_dir = executor.submit(self.fetch_var, "sea_surface_wave_from_direction",     sd, ed)
            f_wave_per = executor.submit(self.fetch_var, "sea_surface_wind_wave_period",        sd, ed)

            # Wind futures
            f_wind_spd = executor.submit(self.fetch_var, "wind_speed",                         sd, ed)
            f_wind_gst = executor.submit(self.fetch_var, "wind_speed_of_gust",                 sd, ed)
            f_wind_dir = executor.submit(self.fetch_var, "wind_from_direction",                 sd, ed)

            # Currents futures (fetching directly with fetch_var)
            f_curr_avg_spd = executor.submit(self.fetch_var, "current_average_speed",     sd, ed)
            f_curr_spd     = executor.submit(self.fetch_var, "current_speed",             sd, ed)
            f_curr_avg_dir = executor.submit(self.fetch_var, "current_average_direction", sd, ed)
            f_curr_dir     = executor.submit(self.fetch_var, "current_direction",         sd, ed)

            # Gather results
            wave_height    = f_wave_hgt.result()
            wave_direction = f_wave_dir.result()
            wave_period    = f_wave_per.result()

            wind_speed     = f_wind_spd.result()
            wind_gust      = f_wind_gst.result()
            wind_direction = f_wind_dir.result()

            curr_avg_spd   = f_curr_avg_spd.result()
            curr_spd       = f_curr_spd.result()
            curr_avg_dir   = f_curr_avg_dir.result()
            curr_dir       = f_curr_dir.result()

        # Process Wave Chunk
        df_wave = pd.DataFrame()
        if not wave_height.empty and "epoch" in wave_height.columns:
            wave_height = wave_height.rename(columns={"value": "wave_height", "qa": "wave_height_qa"})
            wave_dir    = wave_direction.rename(columns={"value": "wave_dir", "qa": "wave_dir_qa"}) if not wave_direction.empty else pd.DataFrame()
            wave_per    = wave_period.rename(columns={"value": "wave_period", "qa": "wave_period_qa"}) if not wave_period.empty else pd.DataFrame()

            df_wave = wave_height
            if not wave_dir.empty:
                df_wave = pd.merge(df_wave, wave_dir, on="epoch", how="outer")
            if not wave_per.empty:
                df_wave = pd.merge(df_wave, wave_per, on="epoch", how="outer")

        # Process Wind Chunk
        df_wind = pd.DataFrame()
        if not wind_speed.empty and "epoch" in wind_speed.columns:
            wind_speed = wind_speed.rename(columns={"value": "wind_speed", "qa": "wind_speed_qa"})
            wind_speed["wind_speed"] = wind_speed["wind_speed"] * ms_to_knots  # m/s -> knots

            wind_dir   = wind_direction.rename(columns={"value": "wind_dir", "qa": "wind_dir_qa"}) if not wind_direction.empty else pd.DataFrame()
            wind_g     = wind_gust.rename(columns={"value": "wind_gust", "qa": "wind_gust_qa"}) if not wind_gust.empty else pd.DataFrame()

            df_wind = wind_speed
            if not wind_dir.empty:
                df_wind = pd.merge(df_wind, wind_dir, on="epoch", how="outer")
            if not wind_g.empty:
                wind_g["wind_gust"] = wind_g["wind_gust"] * ms_to_knots
                df_wind = pd.merge(df_wind, wind_g, on="epoch", how="outer")

        # Process Currents Chunk
        # Fallback logic: prefer average speed/direction, use standard if empty
        df_c_speed = curr_avg_spd if not curr_avg_spd.empty else curr_spd
        df_c_dir   = curr_avg_dir if not curr_avg_dir.empty else curr_dir

        df_curr = pd.DataFrame()
        if not df_c_speed.empty and "epoch" in df_c_speed.columns:
            df_c_speed = df_c_speed.rename(columns={"value": "current_speed", "qa": "current_speed_qa"})
            df_c_speed["current_speed"] = df_c_speed["current_speed"] * mms_to_knots  # mm/s -> knots

            df_c_dir = df_c_dir.rename(columns={"value": "current_dir", "qa": "current_dir_qa"}) if not df_c_dir.empty else pd.DataFrame()

            df_curr = df_c_speed
            if not df_c_dir.empty:
                df_curr = pd.merge(df_curr, df_c_dir, on="epoch", how="outer")

        return df_wave, df_wind, df_curr

    def getData(self):
        """
        Fetches wave, wind, and currents data for the initialized station and date range.
        Returns:
            (df_wave, df_wind, df_currents)
        """
        sd_dt = datetime.strptime(self.sd, "%Y-%m-%dT%H:%M:%SZ")
        ed_dt = datetime.strptime(self.ed, "%Y-%m-%dT%H:%M:%SZ")
        chunks = self.generateChunks(sd_dt, ed_dt)

        wave_dfs  = []
        wind_dfs  = []
        curr_dfs  = []

        with concurrent.futures.ThreadPoolExecutor(max_workers=4) as executor:
            futures = [executor.submit(self.fetchChunk, c) for c in chunks]
            for future in concurrent.futures.as_completed(futures):
                try:
                    df_wave, df_wind, df_curr = future.result()
                    if not df_wave.empty:
                        wave_dfs.append(df_wave)
                    if not df_wind.empty:
                        wind_dfs.append(df_wind)
                    if not df_curr.empty:
                        curr_dfs.append(df_curr)
                except Exception as e:
                    logger.error(f"Error fetching chunk: {e}")

        df_wave = pd.concat(wave_dfs, ignore_index=True).sort_values("epoch").reset_index(drop=True) if wave_dfs else pd.DataFrame()
        df_wind = pd.concat(wind_dfs, ignore_index=True).sort_values("epoch").reset_index(drop=True) if wind_dfs else pd.DataFrame()
        df_curr = pd.concat(curr_dfs, ignore_index=True).sort_values("epoch").reset_index(drop=True) if curr_dfs else pd.DataFrame()

        logger.info(f"Retrieved {len(df_wave)} wave, {len(df_wind)} wind, and {len(df_curr)} currents rows for {self.station}")
        return df_wave, df_wind, df_curr

    def WaveBins(self, wave):
        wave["dir_bin"] = pd.cut(
            wave["wave_dir"],
            bins=dir_bins,
            labels=dir_labels,
            include_lowest=True
        )
        wave["hgt_bin"] = pd.cut(  # ← was spd_bin
            wave["wave_height"],
            bins=hgt_bins,
            labels=hgt_labels,
            include_lowest=True
        )
        wavegrouped = (
            wave.groupby(["dir_bin", "hgt_bin"], observed=True)  # ← was spd_bin
            .size()
            .reset_index(name="count")
        )

        full_grid = pd.DataFrame(
            [(d, h) for d in dir_labels for h in hgt_labels],
            columns=["dir_bin", "hgt_bin"]  # ← was spd_bin
        )
        wavegrouped = full_grid.merge(wavegrouped, on=["dir_bin", "hgt_bin"], how="left").fillna(0)
        wavegrouped["count"] = wavegrouped["count"].astype(int)

        dir_totals = wavegrouped.groupby("dir_bin", observed=True)["count"].transform("sum")
        wavegrouped["pct"] = (wavegrouped["count"] / dir_totals.replace(0, 1) * 100).round(1)

        logger.debug(f"Wave grouped shape: {wavegrouped.shape}")
        return wavegrouped

    def WindBins(self, wind):
        wind["dir_bin"] = pd.cut(
            wind["wind_dir"],
            bins=dir_bins,
            labels=dir_labels,
            include_lowest=True
        )
        wind["spd_bin"] = pd.cut(
            wind["wind_speed"],
            bins=spd_bins,
            labels=spd_labels,
            include_lowest=True
        )
        windgrouped = (
            wind.groupby(["dir_bin", "spd_bin"], observed=True)
                .size()
                .reset_index(name="count")
        )

        full_grid = pd.DataFrame(
            [(d, s) for d in dir_labels for s in spd_labels],
            columns=["dir_bin", "spd_bin"]
        )
        windgrouped = full_grid.merge(windgrouped, on=["dir_bin", "spd_bin"], how="left").fillna(0)
        windgrouped["count"] = windgrouped["count"].astype(int)

        dir_totals = windgrouped.groupby("dir_bin", observed=True)["count"].transform("sum")
        windgrouped["pct"] = (windgrouped["count"] / dir_totals.replace(0, 1) * 100).round(1)

        logger.debug(f"Wind grouped shape: {windgrouped.shape}")
        return windgrouped

    def CurrentsBins(self, currents):
        """Bins currents speed and direction into standard polar rose bins."""
        currents["dir_bin"] = pd.cut(
            currents["current_dir"],
            bins=dir_bins,
            labels=dir_labels,
            include_lowest=True
        )
        currents["spd_bin"] = pd.cut(
            currents["current_speed"],
            bins=current_spd_bins,
            labels=current_spd_labels,
            include_lowest=True
        )
        currgrouped = (
            currents.groupby(["dir_bin", "spd_bin"], observed=True)
                .size()
                .reset_index(name="count")
        )

        full_grid = pd.DataFrame(
            [(d, s) for d in dir_labels for s in current_spd_labels],
            columns=["dir_bin", "spd_bin"]
        )
        currgrouped = full_grid.merge(currgrouped, on=["dir_bin", "spd_bin"], how="left").fillna(0)
        currgrouped["count"] = currgrouped["count"].astype(int)

        dir_totals = currgrouped.groupby("dir_bin", observed=True)["count"].transform("sum")
        currgrouped["pct"] = (currgrouped["count"] / dir_totals.replace(0, 1) * 100).round(1)

        logger.debug(f"Currents grouped shape: {currgrouped.shape}")
        return currgrouped