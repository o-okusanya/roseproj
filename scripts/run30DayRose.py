import logging
logger = logging.getLogger(__name__)
from cfg.loggingconfig import setup_logging
from datetime import datetime, timedelta, timezone
from scripts.GridPlot import GridPlot
from scripts.IndividualPlot import PlotIndividual
from scripts.NoDataPlot import NoDataPlot
from cfg.databaseconfig import database_wave, database_wind, database_currents
from cfg.dirconfig import DirManager
from cfg.apiconfig import getStationNames
from cfg.pathconfig import OUTPUT_ROOT

setup_logging()

STATIONS   = ['AN', 'SR', 'PL', 'UP', 'GR', 'BH', 'YS']
TIME_RANGE = 30
MIN_ROWS   = 120
ROOT_DIR = OUTPUT_ROOT

STATION_NAMES = getStationNames()

class Run30Day(GridPlot, PlotIndividual):
    def run(self, stations):
        dirs     = DirManager(ROOT_DIR)
        now      = datetime.now(timezone.utc)
        ed       = now.strftime("%Y-%m-%dT%H:%M:%SZ")
        sd       = (now - timedelta(days=30)).strftime("%Y-%m-%dT%H:%M:%SZ")
        date_str = now.strftime("%Y-%m-%d")

        logger.info(f"[30day] {sd} -> {ed}")

        wave_results = {}
        wind_results = {}
        curr_results = {}
        wave_stats   = {}
        wind_stats   = {}
        curr_stats   = {}

        for station in stations:
            full_name = STATION_NAMES.get(station, station)
            self.setupParameters(station=station, sd=sd, ed=ed)
            try:
                wave, wind, currents = self.getData()

                # Wave
                if wave.empty or wave["wave_height"].notna().sum() < MIN_ROWS:
                    logger.warning(f"Insufficient wave data for {station} — placeholder")
                    dirs.removePlot(dirs.getIndividualWavePath(station, TIME_RANGE, "html"))
                    dirs.removePlot(dirs.getIndividualWavePath(station, TIME_RANGE, "svg"))
                    NoDataPlot.buildAndSave(
                        full_name, "wave", sd, ed,
                        dirs.getIndividualWavePath(station, TIME_RANGE)
                    )
                else:
                    database_wave(self, wave)
                    w_stats               = self.getMeasurementStats(wave, sd, ed, "wave_height")
                    wave_stats[station]   = w_stats
                    wave_grouped          = self.WaveBins(wave)
                    wave_results[station] = wave_grouped
                    self.plotWave(
                        wave_grouped,
                        fname      = f"{station}_30day_wave",
                        sd=sd, ed=ed,
                        wave_stats = w_stats,
                        output_dir = dirs.getIndividualDir(station, TIME_RANGE)
                    )

                # Wind
                if wind.empty or wind["wind_speed"].notna().sum() < MIN_ROWS:
                    logger.warning(f"Insufficient wind data for {station} — placeholder")
                    dirs.removePlot(dirs.getIndividualWindPath(station, TIME_RANGE, "html"))
                    dirs.removePlot(dirs.getIndividualWindPath(station, TIME_RANGE, "svg"))
                    NoDataPlot.buildAndSave(
                        full_name, "wind", sd, ed,
                        dirs.getIndividualWindPath(station, TIME_RANGE)
                    )
                else:
                    database_wind(self, wind)
                    n_stats               = self.getMeasurementStats(wind, sd, ed, "wind_speed")
                    wind_stats[station]   = n_stats
                    wind_grouped          = self.WindBins(wind)
                    wind_results[station] = wind_grouped
                    self.plotWind(
                        wind_grouped,
                        fname      = f"{station}_30day_wind",
                        sd=sd, ed=ed,
                        wind_stats = n_stats,
                        output_dir = dirs.getIndividualDir(station, TIME_RANGE)
                    )

                # Currents
                if currents.empty or currents["current_speed"].notna().sum() < MIN_ROWS:
                    logger.warning(f"Insufficient currents data for {station} — placeholder")
                    dirs.removePlot(dirs.getIndividualCurrentsPath(station, TIME_RANGE, "html"))
                    dirs.removePlot(dirs.getIndividualCurrentsPath(station, TIME_RANGE, "svg"))
                    NoDataPlot.buildAndSave(
                        full_name, "currents", sd, ed,
                        dirs.getIndividualCurrentsPath(station, TIME_RANGE)
                    )
                else:
                    database_currents(self, currents)
                    c_stats               = self.getMeasurementStats(currents, sd, ed, "current_speed")
                    curr_stats[station]   = c_stats
                    curr_grouped          = self.CurrentsBins(currents)
                    curr_results[station] = curr_grouped
                    self.plotCurrents(
                        curr_grouped,
                        fname      = f"{station}_30day_currents",
                        sd=sd, ed=ed,
                        curr_stats = c_stats,
                        output_dir = dirs.getIndividualDir(station, TIME_RANGE)
                    )

            except Exception as e:
                logger.error(f"Skipping {station}: {e}")

        if not wave_results and not wind_results and not curr_results:
            logger.error("No data — nothing to plot")
            return

        fig = self.buildGrid(
            wave_results, wind_results,
            fname           = f"30 Day Rose — {sd[:10]} to {ed[:10]}",
            wave_stats      = wave_stats,
            wind_stats      = wind_stats,
            current_results = curr_results,
            current_stats   = curr_stats
        )
        self.save(
            fig,
            fname      = f"30day_rose_{date_str}",
            output_dir = dirs.getCombinedDir(TIME_RANGE)
        )


if __name__ == "__main__":
    pipeline = Run30Day()
    try:
        stations = pipeline.getActiveStations()
        if not stations:
            raise ValueError("Empty station list")
    except Exception as e:
        logger.error(f"Could not fetch stations: {e} — using fallback")
        stations = ['AN', 'SR', 'PL', 'UP', 'GR', 'BH', 'YS']
    pipeline.run(stations)