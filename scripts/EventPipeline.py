import logging
logger = logging.getLogger(__name__)
from cfg.loggingconfig import setup_logging
from datetime import datetime, timedelta, timezone
from scripts.GridPlot import GridPlot
from scripts.IndividualPlot import PlotIndividual
from scripts.NoDataPlot import NoDataPlot
from cfg.databaseconfig import database_wave, database_wind
from cfg.dirconfig import DirManager
from cfg.pathconfig import OUTPUT_ROOT

setup_logging()

STATION_NAMES = {
    "AN": "Annapolis",      "SR": "Stingray Point",
    "PL": "Point Lookout",  "UP": "Upper Potomac",
    "GR": "Gooses Reef"
}
MIN_ROWS = 120
ROOT_DIR = OUTPUT_ROOT

class PipelineEventGrid(GridPlot, PlotIndividual):
    def runEvent(self, stations, event_name, event_sd, event_ed, window_days=1):
        event_display = event_name.replace("_", " ")
        dirs          = DirManager(ROOT_DIR)

        sd_dt      = datetime.strptime(event_sd, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)
        ed_dt      = datetime.strptime(event_ed, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)
        output_dir = dirs.getEventDir(event_name.replace(" ", "_"))

        phases = [
            {
                "label": "Before",
                "sd":    sd_dt - timedelta(days=3),
                "ed":    sd_dt,
            },
            {
                "label":       "During",
                "sd":          sd_dt,
                "ed":          ed_dt,
                "rolling":     True,
                "window_days": window_days,
            },
            {
                "label": "After",
                "sd":    ed_dt,
                "ed":    ed_dt + timedelta(days=3),
            },
        ]

        for phase in phases:
            if phase.get("rolling"):
                current = phase["sd"]
                while current < phase["ed"]:
                    window_ed = min(current + timedelta(days=phase["window_days"]), phase["ed"])
                    self._runWindow(
                        stations   = stations,
                        sd_dt      = current,
                        ed_dt      = window_ed,
                        label      = f"During — {current.strftime('%b %d')} to {window_ed.strftime('%b %d %Y')}",
                        event_name = event_display,
                        output_dir = output_dir,
                        fname_tag  = f"during_{current.strftime('%Y-%m-%d')}"
                    )
                    current += timedelta(days=phase["window_days"])
            else:
                self._runWindow(
                    stations   = stations,
                    sd_dt      = phase["sd"],
                    ed_dt      = phase["ed"],
                    label      = f"{phase['label']} — {phase['sd'].strftime('%b %d')} to {phase['ed'].strftime('%b %d %Y')}",
                    event_name = event_display,
                    output_dir = output_dir,
                    fname_tag  = phase["label"].lower()
                )

    def _runWindow(self, stations, sd_dt, ed_dt, label, event_name, output_dir, fname_tag):
        sd_str = sd_dt.strftime("%Y-%m-%dT%H:%M:%SZ")
        ed_str = ed_dt.strftime("%Y-%m-%dT%H:%M:%SZ")

        logger.info(f"[event grid] {event_name} {label}")

        wave_results = {}
        wind_results = {}
        wave_stats   = {}
        wind_stats   = {}

        for station in stations:
            full_name = STATION_NAMES.get(station, station)
            self.setupParameters(station=station, sd=sd_str, ed=ed_str)
            try:
                wave, wind = self.getData()

                # ── Wave ────────────────────────────────────────
                if wave.empty or wave["wave_height"].notna().sum() < MIN_ROWS:
                    logger.warning(f"Insufficient wave data for {station} {label} — placeholder")
                    NoDataPlot.buildAndSave(
                        full_name, "wave", sd_str, ed_str,
                        os.path.join(output_dir, f"{event_name.replace(' ','_')}_{station}_{fname_tag}_wave")
                    )
                else:
                    database_wave(self, wave)
                    wave_stats[station]   = self.getMeasurementStats(wave, sd_str, ed_str, "wave_height")
                    wave_results[station] = self.WaveBins(wave)

                # ── Wind ────────────────────────────────────────
                if wind.empty or wind["wind_speed"].notna().sum() < MIN_ROWS:
                    logger.warning(f"Insufficient wind data for {station} {label} — placeholder")
                    NoDataPlot.buildAndSave(
                        full_name, "wind", sd_str, ed_str,
                        os.path.join(output_dir, f"{event_name.replace(' ','_')}_{station}_{fname_tag}_wind")
                    )
                else:
                    database_wind(self, wind)
                    wind_stats[station]   = self.getMeasurementStats(wind, sd_str, ed_str, "wind_speed")
                    wind_results[station] = self.WindBins(wind)

            except Exception as e:
                logger.error(f"Skipping {station}: {e}")

        if not wave_results and not wind_results:
            logger.error(f"No data for {label} — skipping")
            return

        display_title = f"{event_name} — {label}"
        out_name      = f"{event_name.replace(' ', '_')}_{fname_tag}"

        fig = self.buildGrid(
            wave_results, wind_results,
            fname      = display_title,
            wave_stats = wave_stats,
            wind_stats = wind_stats
        )
        self.save(fig, fname=out_name, output_dir=output_dir)


if __name__ == "__main__":
    import os
    stations = ['AN', 'SR', 'PL', 'GR']
    PipelineEventGrid().runEvent(
        stations    = stations,
        event_name  = "Hurricane IDA",
        event_sd    = "2021-08-26T00:00:00Z",
        event_ed    = "2021-09-02T00:00:00Z",
        window_days = 1
    )