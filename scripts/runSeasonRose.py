import logging
logger = logging.getLogger(__name__)
from cfg.loggingconfig import setup_logging
from scripts.GridPlot import GridPlot
from scripts.IndividualPlot import PlotIndividual
from scripts.NoDataPlot import NoDataPlot
from cfg.databaseconfig import database_wave, database_wind, database_currents
from cfg.dirconfig import DirManager
from cfg.seasonconfig import lastseason, currentseason
from cfg.apiconfig import getStationNames
from cfg.pathconfig import OUTPUT_ROOT

setup_logging()

STATIONS  = ['AN', 'SR', 'PL', 'UP', 'GR', 'BH', 'YS']
MIN_ROWS  = 120
ROOT_DIR = OUTPUT_ROOT

STATION_NAMES = getStationNames()

class RunSeasonal(GridPlot, PlotIndividual):
    def run(self, stations):
        dirs = DirManager(ROOT_DIR)

        # season, year, sd, ed = currentseason() #testing

        season, year, sd, ed = lastseason() #previous season actual

        logger.info(f"[seasonal] {season.title()} {year} — {sd} -> {ed}")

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
                if wave.empty or ("wave_height" in wave.columns and wave["wave_height"].notna().sum() < MIN_ROWS):
                    logger.warning(f"Insufficient wave data for {station} — placeholder")
                    dirs.removePlot(dirs.getSeasonalPlotPath(year, season, size="wave"))
                    NoDataPlot.buildAndSave(
                        full_name, "wave", sd, ed,
                        dirs.getSeasonalPlotPath(year, season, size="wave")
                    )
                else:
                    database_wave(self, wave)
                    w_stats               = self.getMeasurementStats(wave, sd, ed, "wave_height")
                    wave_stats[station]   = w_stats
                    wave_grouped          = self.WaveBins(wave)
                    wave_results[station] = wave_grouped
                    self.plotWave(
                        wave_grouped,
                        fname      = f"{station}_{season}_{year}_wave",
                        sd=sd, ed=ed,
                        wave_stats = w_stats,
                        output_dir = dirs.getSeasonalDir(year, season)
                    )

                # Wind
                if wind.empty or ("wind_speed" in wind.columns and wind["wind_speed"].notna().sum() < MIN_ROWS):
                    logger.warning(f"Insufficient wind data for {station} — placeholder")
                    dirs.removePlot(dirs.getSeasonalPlotPath(year, season, size="wind"))
                    NoDataPlot.buildAndSave(
                        full_name, "wind", sd, ed,
                        dirs.getSeasonalPlotPath(year, season, size="wind")
                    )
                else:
                    database_wind(self, wind)
                    n_stats               = self.getMeasurementStats(wind, sd, ed, "wind_speed")
                    wind_stats[station]   = n_stats
                    wind_grouped          = self.WindBins(wind)
                    wind_results[station] = wind_grouped
                    self.plotWind(
                        wind_grouped,
                        fname      = f"{station}_{season}_{year}_wind",
                        sd=sd, ed=ed,
                        wind_stats = n_stats,
                        output_dir = dirs.getSeasonalDir(year, season)
                    )

                # Currents
                if currents.empty or ("current_speed" in currents.columns and currents["current_speed"].notna().sum() < MIN_ROWS):
                    logger.warning(f"Insufficient currents data for {station} — placeholder")
                    dirs.removePlot(dirs.getSeasonalPlotPath(year, season, size="currents"))
                    NoDataPlot.buildAndSave(
                        full_name, "currents", sd, ed,
                        dirs.getSeasonalPlotPath(year, season, size="currents")
                    )
                else:
                    database_currents(self, currents)
                    c_stats               = self.getMeasurementStats(currents, sd, ed, "current_speed")
                    curr_stats[station]   = c_stats
                    curr_grouped          = self.CurrentsBins(currents)
                    curr_results[station] = curr_grouped
                    self.plotCurrents(
                        curr_grouped,
                        fname      = f"{station}_{season}_{year}_currents",
                        sd=sd, ed=ed,
                        curr_stats = c_stats,
                        output_dir = dirs.getSeasonalDir(year, season)
                    )

            except Exception as e:
                logger.error(f"Skipping {station}: {e}")

        if not wave_results and not wind_results and not curr_results:
            logger.error("No data — nothing to plot")
            return

        fig = self.buildGrid(
            wave_results, wind_results,
            fname           = f"{season.title()} {year} Rose — {sd[:10]} to {ed[:10]}",
            wave_stats      = wave_stats,
            wind_stats      = wind_stats,
            current_results = curr_results,
            current_stats   = curr_stats
        )
        self.save(
            fig,
            fname      = f"{season}_{year}_rose",
            output_dir = dirs.getSeasonalDir(year, season)
        )


if __name__ == "__main__":
    pipeline = RunSeasonal()
    try:
        stations = pipeline.getActiveStations()
        if not stations:
            raise ValueError("Empty station list")
    except Exception as e:
        logger.error(f"Could not fetch stations: {e} — using fallback")
        stations = ['AN', 'SR', 'PL', 'UP', 'GR', 'BH', 'YS']
    pipeline.run(stations)