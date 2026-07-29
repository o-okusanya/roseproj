import logging
logger = logging.getLogger(__name__)
from cfg.loggingconfig import setup_logging
from datetime import datetime, timedelta, timezone
from scripts.IndividualPlot import PlotIndividual
from scripts.NoDataPlot import NoDataPlot
from cfg.databaseconfig import database_wave, database_wind
from cfg.dirconfig import DirManager

setup_logging()

STATIONS   = ['AN', 'SR', 'PL', 'UP', 'GR', 'BH', 'YS']
MIN_ROWS = 120
ROOT_DIR = r"C:\Users\ncbof\hypoxia\roseproj\dataOutput"

STATION_NAMES = {
    "AN": "Annapolis",      "SR": "Stingray Point",
    "PL": "Point Lookout",  "UP": "Upper Potomac",
    "GR": "Gooses Reef",    "BH": "Baltimore Harbour",
    "YS": "York Spit"
}

class RunRolling24(PlotIndividual):
    def run(self, stations):
        dirs = DirManager(ROOT_DIR)
        now  = datetime.now(timezone.utc)
        ed   = now.strftime("%Y-%m-%dT%H:%M:%SZ")
        sd   = (now - timedelta(hours=24)).strftime("%Y-%m-%dT%H:%M:%SZ")

        logger.info(f"[rolling24] {sd} -> {ed}")

        for station in stations:
            full_name = STATION_NAMES.get(station, station)
            self.setupParameters(station=station, sd=sd, ed=ed)
            try:
                wave, wind, currents = self.getData()

                # ── Wave ────────────────────────────────────────
                if wave.empty or wave["wave_height"].notna().sum() < MIN_ROWS:
                    logger.warning(f"Insufficient wave data for {station} — placeholder")
                    dirs.removePlot(dirs.getRollingWavePath(station, "html"))
                    dirs.removePlot(dirs.getRollingWavePath(station, "svg"))
                    NoDataPlot.buildAndSave(
                        full_name, "wave", sd, ed,
                        dirs.getRollingWavePath(station)
                    )
                else:
                    database_wave(self, wave)
                    w_stats      = self.getMeasurementStats(wave, sd, ed, "wave_height")
                    wave_grouped = self.WaveBins(wave)
                    self.plotWave(
                        wave_grouped,
                        fname      = "wave_wr",
                        sd=sd, ed=ed,
                        wave_stats = w_stats,
                        output_dir = dirs.getRollingDir(station)
                    )

                # ── Wind ────────────────────────────────────────
                if wind.empty or wind["wind_speed"].notna().sum() < MIN_ROWS:
                    logger.warning(f"Insufficient wind data for {station} — placeholder")
                    dirs.removePlot(dirs.getRollingWindPath(station, "html"))
                    dirs.removePlot(dirs.getRollingWindPath(station, "svg"))
                    NoDataPlot.buildAndSave(
                        full_name, "wind", sd, ed,
                        dirs.getRollingWindPath(station)
                    )
                else:
                    database_wind(self, wind)
                    n_stats      = self.getMeasurementStats(wind, sd, ed, "wind_speed")
                    wind_grouped = self.WindBins(wind)
                    self.plotWind(
                        wind_grouped,
                        fname      = "wind_wr",
                        sd=sd, ed=ed,
                        wind_stats = n_stats,
                        output_dir = dirs.getRollingDir(station)
                    )

                # ── Currents ─────────────────────────────────────
                if currents.empty or currents["current_speed"].notna().sum() < MIN_ROWS:
                    logger.warning(f"Insufficient currents data for {station} — placeholder")
                    dirs.removePlot(dirs.getRollingCurrentsPath(station, "html"))
                    dirs.removePlot(dirs.getRollingCurrentsPath(station, "svg"))
                    NoDataPlot.buildAndSave(
                        full_name, "currents", sd, ed,
                        dirs.getRollingCurrentsPath(station)
                    )
                else:
                    c_stats          = self.getMeasurementStats(currents, sd, ed, "current_speed")
                    curr_grouped     = self.CurrentsBins(currents)
                    self.plotCurrents(
                        curr_grouped,
                        fname      = "currents_wr",
                        sd=sd, ed=ed,
                        curr_stats = c_stats,
                        output_dir = dirs.getRollingDir(station)
                    )

            except Exception as e:
                logger.error(f"Skipping {station}: {e}")


if __name__ == "__main__":
    RunRolling24().run(STATIONS)