import sys
sys.path.append(r"C:\Users\ncbof\hypoxia\cbibsbaseproj")
sys.path.append(r"C:\Users\ncbof\hypoxia\cbibsbaseproj\cbibsbase")

import pandas as pd
import logging
import pytz
from datetime import datetime

from src.api.CbibsApiQuery import CbibsApiQuery
from src.api.CbibsApiAllStations import CbibsApiAllStations

logger   = logging.getLogger(__name__)
ROOT_DIR = r"C:\Users\ncbof\hypoxia\cbibsbaseproj\cbibsbase"

# Cache station names so we only call the API once
_STATION_NAMES_CACHE = {}

def getStationNames():
    """
    Fetch all active station short and long names from the API.
    Cached after first call so it only hits the API once per run.
    Returns dict of {shortName: longName}
    e.g. {"AN": "Annapolis", "SR": "Stingray Point"}
    """
    global _STATION_NAMES_CACHE
    if _STATION_NAMES_CACHE:
        return _STATION_NAMES_CACHE

    try:
        api      = CbibsApiAllStations(ROOT_DIR)
        stations = api.getCbibsAllStations(active=True)
        _STATION_NAMES_CACHE = {
            st.stationShortName: st.stationLongName
            for st in stations
        }
        logger.info(f"Loaded {len(_STATION_NAMES_CACHE)} station names from API")
    except Exception as e:
        logger.error(f"Could not fetch station names: {e} — using empty dict")
        _STATION_NAMES_CACHE = {}

    return _STATION_NAMES_CACHE


class APIConfig:
    def getActiveStations(self):
        """Fetch all active CBIBS station codes from the API."""
        try:
            api      = CbibsApiAllStations(ROOT_DIR)
            stations = api.getCbibsAllStations(active=True)
            codes    = [st.stationShortName for st in stations]
            logger.info(f"Active stations: {codes}")
            return codes
        except Exception as e:
            logger.error(f"Could not fetch active stations: {e}")
            return []

    def fetch_var(self, var, sd=None, ed=None):
        # All dates are UTC — API returns UTC, never assume local time
        sd_str = sd or self.sd
        ed_str = ed or self.ed

        tz    = pytz.timezone('UTC')
        sd_dt = tz.localize(datetime.strptime(sd_str, "%Y-%m-%dT%H:%M:%SZ"))
        ed_dt = tz.localize(datetime.strptime(ed_str, "%Y-%m-%dT%H:%M:%SZ"))

        query       = CbibsApiQuery(ROOT_DIR, self.station, var, sd_dt, ed_dt)
        stationList = query.getApiData()

        rows = []
        for station in stationList:
            for variable in station.variable:
                for m in variable.measurements:
                    dt    = pd.to_datetime(m.time, utc=True)
                    epoch = int(dt.timestamp())
                    rows.append({
                        "epoch": epoch,
                        "value": float(m.value),
                        "qa":    m.QA,
                    })

        logger.debug(f"Fetched {len(rows)} rows for {var}")
        return pd.DataFrame(rows) if rows else pd.DataFrame(columns=["epoch", "value", "qa"])