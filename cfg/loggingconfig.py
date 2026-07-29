# cfg/loggingconfig.py
import sys
import logging
import os

sys.path.append(r"C:\Users\ncbof\hypoxia\cbibsbaseproj")
sys.path.append(r"C:\Users\ncbof\hypoxia\cbibsbaseproj\cbibsbase")

ROOT_DIR = r"C:\Users\ncbof\hypoxia\roseproj\dataOutput"

def setup_logging():
    from cfg.dirconfig import DirManager
    dirs = DirManager(ROOT_DIR)
    dirs.createAll()

    log_path = dirs.getLogPath("rose.log")
    logging.basicConfig(
        level=logging.DEBUG,
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
        handlers=[
            logging.FileHandler(log_path),
            logging.StreamHandler()
        ]
    )