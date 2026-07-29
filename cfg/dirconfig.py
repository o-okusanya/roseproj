import os
import logging
logger = logging.getLogger(__name__)

PROJECT_NAME = "roseproj"

class DirManager:
    """
    Manages all directory creation and path generation
    for the CBIBS Rose Plot project.

    Directory roots:
        cirp  — CBIBS Individual Rose Plots
        ccrp  — CBIBS Combined Rose Plots
        cr24p — CBIBS Rolling 24hr Plots
        logs  — Log files
    """

    def __init__(self, root_dir):
        self.root     = root_dir
        self.cirp     = os.path.join(root_dir, "cirp")
        self.ccrp     = os.path.join(root_dir, "ccrp")
        self.cr24p    = os.path.join(root_dir, "cr24p")
        self.seasonal = os.path.join(root_dir, "seasonal")
        self.events   = os.path.join(root_dir, "events")
        self.logs     = os.path.join(root_dir, "logs")
        self.db       = os.path.join(root_dir, "db")

    # ── Logging ───────────────────────────────────────────────
    def getLogPath(self, log_name):
        """Get path for a log file, creating the logs dir if needed."""
        os.makedirs(self.logs, exist_ok=True)
        return os.path.join(self.logs, log_name)

    # ── Individual Rose Plots (cirp) ──────────────────────────
    def getIndividualDir(self, station, time_range):
        """
        cirp/AN/1/
        cirp/AN/7/
        cirp/AN/30/
        time_range: 1, 7, or 30
        """
        path = os.path.join(self.cirp, station, str(time_range))
        os.makedirs(path, exist_ok=True)
        return path

    def getIndividualWindPath(self, station, time_range, suffix="html"):
        """cirp/AN/1/wind_rs.html"""
        d = self.getIndividualDir(station, time_range)
        return os.path.join(d, f"wind_rs.{suffix}")

    def getIndividualWavePath(self, station, time_range, suffix="html"):
        """cirp/AN/1/wave_rs.html"""
        d = self.getIndividualDir(station, time_range)
        return os.path.join(d, f"wave_rs.{suffix}")

    def getIndividualCurrentsPath(self, station, time_range, suffix="html"):
        """cirp/AN/1/currents_rs.html"""
        d = self.getIndividualDir(station, time_range)
        return os.path.join(d, f"currents_rs.{suffix}")

    # ── Combined Rose Plots (ccrp) ────────────────────────────
    def getCombinedDir(self, time_range):
        """
        ccrp/1/
        ccrp/7/
        ccrp/30/
        """
        path = os.path.join(self.ccrp, str(time_range))
        os.makedirs(path, exist_ok=True)
        return path

    def getCombinedPlotPath(self, time_range, suffix="html"):
        """ccrp/1/cplot.html"""
        d = self.getCombinedDir(time_range)
        return os.path.join(d, f"cplot.{suffix}")

    # ── Rolling 24hr Plots (cr24p) ────────────────────────────
    def getRollingDir(self, station):
        """cr24p/AN/"""
        path = os.path.join(self.cr24p, station)
        os.makedirs(path, exist_ok=True)
        return path

    def getRollingWindPath(self, station, suffix="html"):
        """cr24p/AN/wind_wr.html"""
        d = self.getRollingDir(station)
        return os.path.join(d, f"wind_wr.{suffix}")

    def getRollingWavePath(self, station, suffix="html"):
        """cr24p/AN/wave_wr.html"""
        d = self.getRollingDir(station)
        return os.path.join(d, f"wave_wr.{suffix}")

    def getRollingCurrentsPath(self, station, suffix="html"):
        """cr24p/AN/currents_wr.html"""
        d = self.getRollingDir(station)
        return os.path.join(d, f"currents_wr.{suffix}")

    # ── Seasonal Plots ────────────────────────────────────────
    def getSeasonalDir(self, year, season):
        """seasonal/2026/winter/"""
        path = os.path.join(self.seasonal, str(year), season)
        os.makedirs(path, exist_ok=True)
        return path

    def getSeasonalPlotPath(self, year, season, size="m", suffix="png"):
        """seasonal/2026/winter/2026_winter_ss_m.png"""
        d = self.getSeasonalDir(year, season)
        return os.path.join(d, f"{year}_{season}_ss_{size}.{suffix}")

    # ── Event Plots ───────────────────────────────────────────
    def getEventDir(self, event_name):
        """events/Hurricane_IDA/"""
        path = os.path.join(self.events, event_name)
        os.makedirs(path, exist_ok=True)
        return path

    # ── Database ──────────────────────────────────────────────
    @staticmethod
    def getDbDir(db_path="db"):
        """db/"""
        os.makedirs(db_path, exist_ok=True)
        return db_path

    # ── Remove a plot file ────────────────────────────────────
    def removePlot(self, path):
        """Remove a plot file if it exists — used when sensor goes offline."""
        if os.path.exists(path):
            os.remove(path)
            logger.info(f"Removed plot: {path}")
        else:
            logger.debug(f"Plot not found to remove: {path}")

    # ── Create all root directories ───────────────────────────
    def createAll(self):
        """Create all top-level directories at project startup."""
        for path in [self.cirp, self.ccrp, self.cr24p,
                     self.seasonal, self.events, self.logs, self.db]:
            os.makedirs(path, exist_ok=True)
            logger.debug(f"Directory ready: {path}")