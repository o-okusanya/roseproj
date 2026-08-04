import sys
import logging
import os
from cfg.pathconfig import PROJECT_ROOT, OUTPUT_ROOT

def setup_logging():
    from cfg.dirconfig import DirManager
    dirs = DirManager(OUTPUT_ROOT)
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