import logging
logger = logging.getLogger(__name__)
from cfg.loggingconfig import setup_logging
from scripts.GridPlot import GridPlot
from scripts.IndividualPlot import PlotIndividual
from scripts.NoDataPlot import NoDataPlot
from cfg.databaseconfig import database_wave, database_wind
from cfg.dirconfig import DirManager
from cfg.seasonconfig import lastseason, currentseason

setup_logging()

STATIONS = ['AN', 'SR', 'PL', 'UP', 'GR']
MIN_ROWS = 120
ROOT_DIR = r"C:\Users\ncbof\hypoxia\roseproj\dataOutput"

STATION_NAMES = {
    "AN": "Annapolis",      "SR": "Stingray Point",
    "PL": "Point Lookout",  "UP": "Upper Potomac",
    "GR": "Gooses Reef"
}

class RunSeasonal(GridPlot, PlotIndividual):
    def run(self, stations, testing=False):
        dirs = DirManager(ROOT_DIR)

        # Use currentseason() for testing/incremental daily active season updates,
        # or lastseason() for processing the most recently completed season.
        season, year, sd, ed = currentseason() if testing else lastseason()

        logger.info(f"[seasonal] {season.title()} {year} — {sd} -> {ed}")

        wave_results = {}
        wind_results = {}
        wave_stats   = {}
        wind_stats   = {}

        for station in stations:
            full_name = STATION_NAMES.get(station, station)
            self.setupParameters(station=station, sd=sd, ed=ed)
            try:
                wave, wind = self.getData()

                # ── Wave ────────────────────────────────────────
                if wave.empty or wave["wave_height"].notna().sum() < MIN_ROWS:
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

                # ── Wind ────────────────────────────────────────
                if wind.empty or wind["wind_speed"].notna().sum() < MIN_ROWS:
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

            except Exception as e:
                logger.error(f"Skipping {station}: {e}")

        if not wave_results and not wind_results:
            logger.error("No data — nothing to plot")
            return

        fig = self.buildGrid(
            wave_results, wind_results,
            fname      = f"{season.title()} {year} Rose — {sd[:10]} to {ed[:10]}",
            wave_stats = wave_stats,
            wind_stats = wind_stats
        )
        self.save(
            fig,
            fname      = f"{season}_{year}_rose",
            output_dir = dirs.getSeasonalDir(year, season)
        )


if __name__ == "__main__":
    # Pass testing=True to generate the active in-progress season (Summer 2026 for July)
    RunSeasonal().run(STATIONS, testing=False)