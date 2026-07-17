import logging
logger = logging.getLogger(__name__)
from cfg.loggingconfig import setup_logging
from scripts.GridPlot import GridPlot
from scripts.IndividualPlot import PlotIndividual
from cfg.databaseconfig import database_wave, database_wind
from cfg.dirconfig import DirManager
# from cfg.seasonconfig import lastseason
from cfg.seasonconfig import currentseason

setup_logging()

STATIONS = ['AN', 'SR', 'PL', 'UP', 'GR']

class RunSeasonal(GridPlot, PlotIndividual):
    def run(self, stations):
        season, year, sd, ed = currentseason()
        # season, year, sd, ed = lastseason()

        logger.info(f"[seasonal] {season.title()} {year} — {sd} -> {ed}")

        wave_results = {}
        wind_results = {}
        wave_stats   = {}
        wind_stats   = {}

        for station in stations:
            self.setupParameters(station=station, sd=sd, ed=ed)
            try:
                wave, wind = self.getData()
                if wave.empty or wind.empty:
                    logger.warning(f"No data for {station} — skipping")
                    continue

                database_wave(self, wave)
                database_wind(self, wind)

                w_stats = self.getMeasurementStats(wave, sd, ed, "wave_height")
                n_stats = self.getMeasurementStats(wind, sd, ed, "wind_speed")

                wave_stats[station] = w_stats
                wind_stats[station] = n_stats

                wave_grouped = self.WaveBins(wave)
                wind_grouped = self.WindBins(wind)

                wave_results[station] = wave_grouped
                wind_results[station] = wind_grouped

                # Individual wind plot
                self.plotWind(
                    wind_grouped,
                    fname      = f"{station}_{season}_{year}_wind",
                    sd=sd, ed=ed,
                    wind_stats = n_stats,
                    output_dir = DirManager.getSeasonalIndividualWindDir(season, year)
                )

                # Individual wave plot
                self.plotWave(
                    wave_grouped,
                    fname      = f"{station}_{season}_{year}_wave",
                    sd=sd, ed=ed,
                    wave_stats = w_stats,
                    output_dir = DirManager.getSeasonalIndividualWaveDir(season, year)
                )

            except Exception as e:
                logger.error(f"Skipping {station}: {e}")

        if not wave_results and not wind_results:
            logger.error("No data — nothing to plot")
            return

        # Combined grid
        fig = self.buildGrid(
            wave_results, wind_results,
            fname      = f"{season.title()} {year} Rose — {sd[:10]} to {ed[:10]}",
            wave_stats = wave_stats,
            wind_stats = wind_stats
        )
        self.save(
            fig,
            fname      = f"{season}_{year}_rose",
            output_dir = DirManager.getSeasonalCombinedDir(season, year)
        )


if __name__ == "__main__":
    RunSeasonal().run(STATIONS)