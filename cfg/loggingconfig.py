import sys
import logging
import os
from cfg.pathconfig import OUTPUT_ROOT, LOG_ROOT

def setup_logging():
    from cfg.dirconfig import DirManager
    dirs = DirManager(OUTPUT_ROOT)
    dirs.createAll()

    os.makedirs(LOG_ROOT, exist_ok=True)
    log_path = os.path.join(LOG_ROOT, "rose.log")
    logging.basicConfig(
        level=logging.DEBUG,
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
        handlers=[
            logging.FileHandler(log_path),
            logging.StreamHandler()
        ]
    )