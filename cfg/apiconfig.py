import pandas as pd
import logging
import pytz
from datetime import datetime
from cfg.pathconfig import API_ROOT, CBIBS_ROOT, CBIBS_PROJ

# sys.path already handled by pathconfig.py import
from src.api.CbibsApiQuery import CbibsApiQuery
from src.api.CbibsApiAllStations import CbibsApiAllStations

logger = logging.getLogger(__name__)
_STATION_NAMES_CACHE = {}

def getStationNames():
    global _STATION_NAMES_CACHE
    if _STATION_NAMES_CACHE:
        return _STATION_NAMES_CACHE
    try:
        api      = CbibsApiAllStations(API_ROOT)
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
        try:
            api      = CbibsApiAllStations(API_ROOT)
            stations = api.getCbibsAllStations(active=True)
            codes    = [st.stationShortName for st in stations]
            logger.info(f"Active stations: {codes}")
            return codes
        except Exception as e:
            logger.error(f"Could not fetch active stations: {e}")
            return []

    def fetch_var(self, var, sd=None, ed=None):
        sd_str = sd or self.sd
        ed_str = ed or self.ed

        tz    = pytz.timezone('UTC')
        sd_dt = tz.localize(datetime.strptime(sd_str, "%Y-%m-%dT%H:%M:%SZ"))
        ed_dt = tz.localize(datetime.strptime(ed_str, "%Y-%m-%dT%H:%M:%SZ"))

        query       = CbibsApiQuery(API_ROOT, self.station, var, sd_dt, ed_dt)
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