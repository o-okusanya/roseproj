import sys
import logging
import os

def setup_logging():
    from cfg.dirconfig import DirManager
    from cfg.pathconfig import OUTPUT_ROOT

    dirs = DirManager(OUTPUT_ROOT)
    dirs.createAll()

    log_path = dirs.getLogPath("rose.log")

    logging.basicConfig(
        level=logging.DEBUG,
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
        handlers=[
            logging.FileHandler(log_path, encoding="utf-8"),
            logging.StreamHandler(
                stream=open(sys.stdout.fileno(), mode="w",
                            encoding="utf-8", buffering=1)
            )
        ]
    )