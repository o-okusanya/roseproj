import logging
logger = logging.getLogger(__name__)
from cfg.loggingconfig import setup_logging
from datetime import datetime, timedelta, timezone
from scripts.IndividualPlot import PlotIndividual
from cfg.databaseconfig import database_wave, database_wind
from cfg.dirconfig import DirManager

setup_logging()

class PipelineEvent(PlotIndividual):
    def runEvent(self, stations, event_name, event_sd, event_ed, window_days=1):
        event_display = event_name.replace("_", " ")

        sd_dt      = datetime.strptime(event_sd, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)
        ed_dt      = datetime.strptime(event_ed, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)
        output_dir = DirManager.getEventDir(event_name)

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
                    for station in stations:
                        self._runWindow(
                            station    = station,
                            sd_dt      = current,
                            ed_dt      = window_ed,
                            label      = f"During — {current.strftime('%b %d')} to {window_ed.strftime('%b %d %Y')}",
                            event_name = event_display,
                            output_dir = output_dir,
                            fname_tag  = f"during_{current.strftime('%Y-%m-%d')}"
                        )
                    current += timedelta(days=phase["window_days"])
            else:
                for station in stations:
                    self._runWindow(
                        station    = station,
                        sd_dt      = phase["sd"],
                        ed_dt      = phase["ed"],
                        label      = f"{phase['label']} — {phase['sd'].strftime('%b %d')} to {phase['ed'].strftime('%b %d %Y')}",
                        event_name = event_display,
                        output_dir = output_dir,
                        fname_tag  = phase["label"].lower()
                    )

    def _runWindow(self, station, sd_dt, ed_dt, label, event_name, output_dir, fname_tag):
        sd_str = sd_dt.strftime("%Y-%m-%dT%H:%M:%SZ")
        ed_str = ed_dt.strftime("%Y-%m-%dT%H:%M:%SZ")

        logger.info(f"[event individual] {event_name} {station} {label}")

        self.setupParameters(station=station, sd=sd_str, ed=ed_str)
        try:
            wave, wind = self.getData()
            if wave.empty or wind.empty:
                logger.warning(f"No data for {station} {label} — skipping")
                return

            database_wave(self, wave)
            database_wind(self, wind)

            # Restore dates after getData() chunk overwrites
            self.sd = sd_str
            self.ed = ed_str

            wave_stats = self.getMeasurementStats(wave, sd_str, ed_str, "wave_height")
            wind_stats = self.getMeasurementStats(wind, sd_str, ed_str, "wind_speed")

            wave_grouped = self.WaveBins(wave)
            wind_grouped = self.WindBins(wind)

            out_name = f"{event_name.replace(' ', '_')}_{station}_{fname_tag}"

            self.plot(
                wave_grouped, wind_grouped,
                fname      = out_name,
                sd         = sd_str,
                ed         = ed_str,
                wave_stats = wave_stats,
                wind_stats = wind_stats,
                output_dir = output_dir
            )

        except Exception as e:
            logger.error(f"Skipping {station} {label}: {e}")


if __name__ == "__main__":
    stations = ['AN', 'SR', 'PL', 'GR']
    PipelineEvent().runEvent(
        stations    = stations,
        event_name  = "Hurricane IDA",
        event_sd    = "2021-08-26T00:00:00Z",
        event_ed    = "2021-09-02T00:00:00Z",
        window_days = 1
    )