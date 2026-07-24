import os

OUTPUT_ROOT = r"C:\Users\ncbof\hypoxia\roseproj\dataOutput"

class DirManager:

    @staticmethod
    def getDailyIndividualWindDir():
        path = os.path.join(OUTPUT_ROOT, "daily", "individual", "wnd")
        os.makedirs(path, exist_ok=True)
        return path

    @staticmethod
    def getDailyIndividualWaveDir():
        path = os.path.join(OUTPUT_ROOT, "daily", "individual", "wav")
        os.makedirs(path, exist_ok=True)
        return path

    @staticmethod
    def getDailyCombinedDir():
        path = os.path.join(OUTPUT_ROOT, "daily", "combined")
        os.makedirs(path, exist_ok=True)
        return path

    @staticmethod
    def getWeeklyIndividualWindDir():
        path = os.path.join(OUTPUT_ROOT, "weekly", "individual", "wnd")
        os.makedirs(path, exist_ok=True)
        return path

    @staticmethod
    def getWeeklyIndividualWaveDir():
        path = os.path.join(OUTPUT_ROOT, "weekly", "individual", "wav")
        os.makedirs(path, exist_ok=True)
        return path

    @staticmethod
    def getWeeklyCombinedDir():
        path = os.path.join(OUTPUT_ROOT, "weekly", "combined")
        os.makedirs(path, exist_ok=True)
        return path

    @staticmethod
    def getSeasonalIndividualWindDir(season, year):
        path = os.path.join(OUTPUT_ROOT, "seasonal", f"{season}_{year}", "individual", "wnd")
        os.makedirs(path, exist_ok=True)
        return path

    @staticmethod
    def getSeasonalIndividualWaveDir(season, year):
        path = os.path.join(OUTPUT_ROOT, "seasonal", f"{season}_{year}", "individual", "wav")
        os.makedirs(path, exist_ok=True)
        return path

    @staticmethod
    def getSeasonalCombinedDir(season, year):
        path = os.path.join(OUTPUT_ROOT, "seasonal", f"{season}_{year}", "combined")
        os.makedirs(path, exist_ok=True)
        return path

    @staticmethod
    def getEventDir(event_name):
        path = os.path.join(OUTPUT_ROOT, "Events", event_name)
        os.makedirs(path, exist_ok=True)
        return path

    @staticmethod
    def getDbDir():
        path = os.path.join(OUTPUT_ROOT, "db")
        os.makedirs(path, exist_ok=True)
        return path

    @staticmethod
    def getThirtyDayIndividualWindDir():
        path = os.path.join(OUTPUT_ROOT, "30day", "individual", "wnd")
        os.makedirs(path, exist_ok=True)
        return path

    @staticmethod
    def getThirtyDayIndividualWaveDir():
        path = os.path.join(OUTPUT_ROOT, "30day", "individual", "wav")
        os.makedirs(path, exist_ok=True)
        return path

    @staticmethod
    def getThirtyDayCombinedDir():
        path = os.path.join(OUTPUT_ROOT, "30day", "combined")
        os.makedirs(path, exist_ok=True)
        return path