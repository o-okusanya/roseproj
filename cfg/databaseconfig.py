import sys
sys.path.append(r"C:\Users\ncbof\hypoxia\cbibsbaseproj")
sys.path.append(r"C:\Users\ncbof\hypoxia\cbibsbaseproj\cbibsbase")

import os
import logging
logger = logging.getLogger(__name__)

from src.slDb.DBWindMgr import DBWindMgr
from src.slDb.DBWaveMgr import DBWaveMgr
from cfg.dirconfig import DirManager

try:
    from src.slDb.DBCurrentsMgr import DBCurrentsMgr
except ImportError:
    DBCurrentsMgr = None

# Target database directory inside dataOutput/
ROOT_DB_DIR = r"C:\Users\ncbof\hypoxia\roseproj\dataOutput\db"


def database_wave(self, df):
    if df is None or df.empty:
        logger.warning(f"No wave dataframe to write for {self.station}")
        return

    db_dir = DirManager.getDbDir(ROOT_DB_DIR)
    mgr    = DBWaveMgr(self.station)
    conn   = mgr.getSqlLiteConnection(db_dir)

    begin = int(df["epoch"].min())
    end   = int(df["epoch"].max())

    cur = conn.cursor()
    cur.execute("BEGIN TRANSACTION")
    cur.execute("DELETE FROM wave WHERE obs_time BETWEEN ? AND ?", (begin, end))
    cur.execute("COMMIT")

    cur.execute("BEGIN TRANSACTION")
    for _, row in df.iterrows():
        cur.execute(
            "INSERT OR IGNORE INTO wave "
            "(obs_time, wave_from_dir, wave_from_dir_unit, "
            "wind_period, wind_period_unit, "
            "sig_height, sig_height_unit, sig_height_qc) "
            "VALUES (?,?,?,?,?,?,?,?)",
            (
                int(row["epoch"]),
                row.get("wave_dir"),    "degrees",
                row.get("wave_period"), "s",
                row.get("wave_height"), "m",
                row.get("wave_height_qa")
            )
        )
    conn.commit()
    conn.close()

    msg = f"[DATABASE] Successfully saved {len(df)} wave rows for station {self.station} -> {db_dir}"
    logger.info(msg)
    print(msg)


def database_wind(self, df):
    if df is None or df.empty:
        logger.warning(f"No wind dataframe to write for {self.station}")
        return

    db_dir = DirManager.getDbDir(ROOT_DB_DIR)
    mgr    = DBWindMgr(self.station)
    conn   = mgr.getSqlLiteConnection(db_dir)

    begin = int(df["epoch"].min())
    end   = int(df["epoch"].max())

    cur = conn.cursor()
    cur.execute("BEGIN TRANSACTION")
    cur.execute("DELETE FROM wind WHERE obs_time BETWEEN ? AND ?", (begin, end))
    cur.execute("COMMIT")

    cur.execute("BEGIN TRANSACTION")
    for _, row in df.iterrows():
        cur.execute(
            "INSERT OR IGNORE INTO wind "
            "(obs_time, ws, ws_unit, wd, wd_unit, u, v, wind_qc) "
            "VALUES (?,?,?,?,?,?,?,?)",
            (
                int(row["epoch"]),
                row.get("wind_speed"), "kt",
                row.get("wind_dir"),   "degrees",
                None, None,
                row.get("wind_speed_qa")
            )
        )
    conn.commit()
    conn.close()

    msg = f"[DATABASE] Successfully saved {len(df)} wind rows for station {self.station} -> {db_dir}"
    logger.info(msg)
    print(msg)


def database_currents(self, df):
    if df is None or df.empty:
        logger.warning(f"No currents dataframe to write for {self.station}")
        return

    if DBCurrentsMgr is None:
        logger.warning(f"DBCurrentsMgr unavailable — skipped database write for station {self.station}")
        return

    db_dir = DirManager.getDbDir(ROOT_DB_DIR)

    try:
        mgr  = DBCurrentsMgr(self.station)
        conn = mgr.getSqlLiteConnection(db_dir)

        begin = int(df["epoch"].min())
        end   = int(df["epoch"].max())

        cur = conn.cursor()
        cur.execute("BEGIN TRANSACTION")
        cur.execute("DELETE FROM currents WHERE obs_time BETWEEN ? AND ?", (begin, end))
        cur.execute("COMMIT")

        cur.execute("BEGIN TRANSACTION")
        for _, row in df.iterrows():
            cur.execute(
                "INSERT OR IGNORE INTO currents "
                "(obs_time, cs, cs_unit, cd, cd_unit, currents_qc) "
                "VALUES (?,?,?,?,?,?)",
                (
                    int(row["epoch"]),
                    row.get("current_speed"), "kt",
                    row.get("current_dir"),   "degrees",
                    row.get("current_speed_qa")
                )
            )
        conn.commit()
        conn.close()

        msg = f"[DATABASE] Successfully saved {len(df)} currents rows for station {self.station} -> {db_dir}"
        logger.info(msg)
        print(msg)
    except Exception as e:
        logger.error(f"Failed to write currents to DB for {self.station}: {e}")