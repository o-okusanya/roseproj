import logging
from datetime import datetime, timezone

logger = logging.getLogger(__name__)


def currentseason():
    """
    Returns the current in-progress season based on meteorological definitions:
      - Winter: Dec 1 - Feb 28/29
      - Spring: Mar 1 - May 31
      - Summer: Jun 1 - Aug 31
      - Fall:   Sep 1 - Nov 30
    """
    now = datetime.now(timezone.utc)
    month = now.month
    year = now.year

    if month in [12, 1, 2]:
        season = "winter"
        s_year = year if month == 12 else year - 1
        sd = f"{s_year}-12-01T00:00:00Z"
        ed = f"{s_year + 1}-02-28T23:59:59Z"
    elif month in [3, 4, 5]:
        season = "spring"
        sd = f"{year}-03-01T00:00:00Z"
        ed = f"{year}-05-31T23:59:59Z"
    elif month in [6, 7, 8]:
        season = "summer"
        sd = f"{year}-06-01T00:00:00Z"
        ed = f"{year}-08-31T23:59:59Z"
    else:  # [9, 10, 11]
        season = "fall"
        sd = f"{year}-09-01T00:00:00Z"
        ed = f"{year}-11-30T23:59:59Z"

    return season, year, sd, ed


def lastseason():
    """
    Returns the most recently completed full season prior to today.
    """
    now = datetime.now(timezone.utc)
    month = now.month
    year = now.year

    if month in [12, 1, 2]:
        season = "fall"
        s_year = year if month == 12 else year - 1
        sd = f"{s_year}-09-01T00:00:00Z"
        ed = f"{s_year}-11-30T23:59:59Z"
    elif month in [3, 4, 5]:
        season = "winter"
        s_year = year - 1
        sd = f"{s_year}-12-01T00:00:00Z"
        ed = f"{year}-02-28T23:59:59Z"
    elif month in [6, 7, 8]:
        season = "spring"
        sd = f"{year}-03-01T00:00:00Z"
        ed = f"{year}-05-31T23:59:59Z"
    else:  # [9, 10, 11]
        season = "summer"
        sd = f"{year}-06-01T00:00:00Z"
        ed = f"{year}-08-31T23:59:59Z"

    return season, year, sd, ed