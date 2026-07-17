import concurrent.futures
import numpy as np
import pandas as pd
import logging
logger = logging.getLogger(__name__)
from datetime import datetime, timedelta, timezone
from cfg.apiconfig import APIConfig

dir_bins    = np.arange(0, 361, 45)
dir_labels  = ["N", "NE", "E", "SE", "S", "SW", "W", "NW"]
hgt_bins    = [0, 0.5, 1, 2, 4]
hgt_labels  = ["0-.5", ".5-1", "1-2", "2-4"]
spd_bins    = [0, 5, 10, 15, 20, 999]
spd_labels  = ["0-5", "5-10", "10-15", "15-20", "20+"]
ms_to_knots = 1.94384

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
        # All dates are UTC — API returns UTC, never assume local time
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

        # Filter to only observations within the requested window
        # chunks fetch to 23:59:59 so data may spill beyond ed
        sd_epoch = int(sd_dt.timestamp())
        ed_epoch = int(ed_dt.timestamp())
        df_window = df[(df["epoch"] >= sd_epoch) & (df["epoch"] <= ed_epoch)]

        actual = int(df_window[primary_col].notna().sum())
        total_s = (ed_dt - sd_dt).total_seconds()

        # Detect interval automatically — handles both 3 min and 6 min reporting
        diffs = df_window.sort_values("epoch")["epoch"].diff().dropna()
        normal = diffs[diffs <= 3600]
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

        with concurrent.futures.ThreadPoolExecutor(max_workers=6) as executor:
            future_wave_height    = executor.submit(self.fetch_var, "sea_surface_wave_significant_height", sd, ed)
            future_wave_direction = executor.submit(self.fetch_var, "sea_surface_wave_from_direction",     sd, ed)
            future_wave_period    = executor.submit(self.fetch_var, "sea_surface_wind_wave_period",        sd, ed)
            future_wind_speed     = executor.submit(self.fetch_var, "wind_speed",                         sd, ed)
            future_wind_gust      = executor.submit(self.fetch_var, "wind_speed_of_gust",                 sd, ed)
            future_wind_direction = executor.submit(self.fetch_var, "wind_from_direction",                sd, ed)

            wave_height    = future_wave_height.result()
            wave_direction = future_wave_direction.result()
            wave_period    = future_wave_period.result()
            wind_speed     = future_wind_speed.result()
            wind_gust      = future_wind_gust.result()
            wind_direction = future_wind_direction.result()

        if wave_height.empty or "epoch" not in wave_height.columns:
            logger.warning(f"Empty wave response for chunk {chunk['start']} -> {chunk['end']} — skipping")
            return None

        if wind_speed.empty or "epoch" not in wind_speed.columns:
            logger.warning(f"Empty wind response for chunk {chunk['start']} -> {chunk['end']} — skipping")
            return None

        wave_height    = wave_height.rename(columns={"value": "wave_height",  "qa": "wave_height_qa"})
        wave_direction = wave_direction.rename(columns={"value": "wave_dir",   "qa": "wave_dir_qa"})
        wave_period    = wave_period.rename(columns={"value": "wave_period",  "qa": "wave_period_qa"})
        wind_speed     = wind_speed.rename(columns={"value": "wind_speed",    "qa": "wind_speed_qa"})
        wind_gust      = wind_gust.rename(columns={"value": "wind_gust",      "qa": "wind_gust_qa"})
        wind_direction = wind_direction.rename(columns={"value": "wind_dir",  "qa": "wind_dir_qa"})

        # Convert wind to knots
        wind_speed["wind_speed"] = wind_speed["wind_speed"] * ms_to_knots
        wind_gust["wind_gust"]   = wind_gust["wind_gust"]   * ms_to_knots

        dfwave = pd.merge(wave_height, wave_direction, on="epoch", how="inner")
        dfwave = pd.merge(dfwave, wave_period, on="epoch", how="inner")

        dfwind = pd.merge(wind_speed, wind_gust, on="epoch", how="inner")
        dfwind = pd.merge(dfwind, wind_direction, on="epoch", how="inner")

        return dfwave, dfwind

    def getData(self):
        logger.info(f"Fetching data for station {self.station}")

        sd = datetime.strptime(self.sd, "%Y-%m-%dT%H:%M:%SZ")
        ed = datetime.strptime(self.ed, "%Y-%m-%dT%H:%M:%SZ")

        chunks = self.generateChunks(sd, ed)
        logger.info(f"Split into {len(chunks)} chunks")

        all_wave_frames = []
        all_wind_frames = []

        with concurrent.futures.ThreadPoolExecutor(max_workers=4) as executor:
            futures = {executor.submit(self.fetchChunk, chunk): chunk for chunk in chunks}
            for future in concurrent.futures.as_completed(futures):
                try:
                    result = future.result()
                    if result is not None:
                        dfwave, dfwind = result
                        if not dfwave.empty:
                            all_wave_frames.append(dfwave)
                        if not dfwind.empty:
                            all_wind_frames.append(dfwind)
                except Exception as e:
                    logger.error(f"Chunk failed: {e}")

        wave = pd.DataFrame()
        wind = pd.DataFrame()

        if all_wave_frames:
            wave = pd.concat(all_wave_frames, ignore_index=True)
            wave = wave.drop_duplicates(subset=["epoch"])
            wave = wave.sort_values(by="epoch").reset_index(drop=True)

        if all_wind_frames:
            wind = pd.concat(all_wind_frames, ignore_index=True)
            wind = wind.drop_duplicates(subset=["epoch"])
            wind = wind.sort_values(by="epoch").reset_index(drop=True)

        logger.debug(f"Wave shape: {wave.shape}, Wind shape: {wind.shape}")
        return wave, wind

    def WaveBins(self, wave):
        wave["dir_bin"] = pd.cut(
            wave["wave_dir"],
            bins=dir_bins,
            labels=dir_labels,
            include_lowest=True
        )
        wave["hgt_bin"] = pd.cut(
            wave["wave_height"],
            bins=hgt_bins,
            labels=hgt_labels,
            include_lowest=True
        )
        wavegrouped = (
            wave.groupby(["dir_bin", "hgt_bin"], observed=True)
                .size()
                .reset_index(name="count")
        )

        # Fill all direction/height combos so compass is always complete
        full_grid   = pd.DataFrame(
            [(d, h) for d in dir_labels for h in hgt_labels],
            columns=["dir_bin", "hgt_bin"]
        )
        wavegrouped = full_grid.merge(wavegrouped, on=["dir_bin", "hgt_bin"], how="left").fillna(0)
        wavegrouped["count"] = wavegrouped["count"].astype(int)

        dir_totals         = wavegrouped.groupby("dir_bin", observed=True)["count"].transform("sum")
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

        # Fill all direction/speed combos so compass is always complete
        full_grid   = pd.DataFrame(
            [(d, s) for d in dir_labels for s in spd_labels],
            columns=["dir_bin", "spd_bin"]
        )
        windgrouped = full_grid.merge(windgrouped, on=["dir_bin", "spd_bin"], how="left").fillna(0)
        windgrouped["count"] = windgrouped["count"].astype(int)

        dir_totals          = windgrouped.groupby("dir_bin", observed=True)["count"].transform("sum")
        windgrouped["pct"]  = (windgrouped["count"] / dir_totals.replace(0, 1) * 100).round(1)

        logger.debug(f"Wind grouped shape: {windgrouped.shape}")
        return windgrouped