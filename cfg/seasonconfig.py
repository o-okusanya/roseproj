from datetime import datetime, timezone

SEASON_MONTHS = {
    "winter": (12, 1, 2),
    "spring": (3,  4, 5),
    "summer": (6,  7, 8),
    "fall":   (9, 10, 11),
}

def getSeasonDates(season, year):
    """Return (sd, ed) UTC strings for a given season and year."""
    if season == "winter":
        sd = datetime(year - 1, 12, 1, tzinfo=timezone.utc)
        ed = datetime(year,      2, 28, tzinfo=timezone.utc)
    elif season == "spring":
        sd = datetime(year, 3, 1, tzinfo=timezone.utc)
        ed = datetime(year, 5, 31, tzinfo=timezone.utc)
    elif season == "summer":
        sd = datetime(year, 6, 1, tzinfo=timezone.utc)
        ed = datetime(year, 8, 31, tzinfo=timezone.utc)
    elif season == "fall":
        sd = datetime(year, 9,  1, tzinfo=timezone.utc)
        ed = datetime(year, 11, 30, tzinfo=timezone.utc)
    else:
        raise ValueError(f"Unknown season: {season}")
    return (
        sd.strftime("%Y-%m-%dT%H:%M:%SZ"),
        ed.strftime("%Y-%m-%dT%H:%M:%SZ")
    )

def getAllSeasons(start_year=2007):
    """Generate all (season, year, sd, ed) tuples from start_year to now."""
    current_year     = datetime.now(timezone.utc).year
    seasons_ordered  = ["winter", "spring", "summer", "fall"]
    results          = []
    for year in range(start_year, current_year + 1):
        for season in seasons_ordered:
            sd, ed = getSeasonDates(season, year)
            results.append((season, year, sd, ed))
    return results

def lastseason():
    """
    Works out which season just ended based on today's month.
    Called on Mar 2, Jun 2, Sep 2, Dec 2 by Task Scheduler.
    Returns (season_name, year, sd_str, ed_str).
    """
    now   = datetime.now(timezone.utc)
    month = now.month

    if month == 3:
        season, year = "winter", now.year
        sd = datetime(now.year - 1, 12, 1, tzinfo=timezone.utc)
        ed = datetime(now.year,      2, 28, tzinfo=timezone.utc)
    elif month == 6:
        season, year = "spring", now.year
        sd = datetime(now.year, 3, 1, tzinfo=timezone.utc)
        ed = datetime(now.year, 5, 31, tzinfo=timezone.utc)
    elif month == 9:
        season, year = "summer", now.year
        sd = datetime(now.year, 6, 1, tzinfo=timezone.utc)
        ed = datetime(now.year, 8, 31, tzinfo=timezone.utc)
    elif month == 12:
        season, year = "fall", now.year
        sd = datetime(now.year, 9,  1, tzinfo=timezone.utc)
        ed = datetime(now.year, 11, 30, tzinfo=timezone.utc)
    else:
        raise ValueError(
            f"lastseason() called in unexpected month: {month}. "
            f"Expected Mar(3), Jun(6), Sep(9), or Dec(12)."
        )

    return (
        season,
        year,
        sd.strftime("%Y-%m-%dT%H:%M:%SZ"),
        ed.strftime("%Y-%m-%dT%H:%M:%SZ")
    )

def currentseason():
    """
    Returns the current season based on today's month.
    Use for manual testing — lastseason() is for Task Scheduler only.
    """
    now   = datetime.now(timezone.utc)
    month = now.month
    year  = now.year

    if month in (12, 1, 2):
        season = "winter"
        if month == 12:
            sd = datetime(year,     12, 1, tzinfo=timezone.utc)
            ed = datetime(year + 1,  2, 28, tzinfo=timezone.utc)
        else:
            sd = datetime(year - 1, 12, 1, tzinfo=timezone.utc)
            ed = datetime(year,      2, 28, tzinfo=timezone.utc)
    elif month in (3, 4, 5):
        season = "spring"
        sd = datetime(year, 3, 1, tzinfo=timezone.utc)
        ed = datetime(year, 5, 31, tzinfo=timezone.utc)
    elif month in (6, 7, 8):
        season = "summer"
        sd = datetime(year, 6, 1, tzinfo=timezone.utc)
        ed = datetime(year, 8, 31, tzinfo=timezone.utc)
    else:
        season = "fall"
        sd = datetime(year, 9,  1, tzinfo=timezone.utc)
        ed = datetime(year, 11, 30, tzinfo=timezone.utc)

    return (
        season,
        year,
        sd.strftime("%Y-%m-%dT%H:%M:%SZ"),
        ed.strftime("%Y-%m-%dT%H:%M:%SZ")
    )