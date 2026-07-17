import sys
import logging
import os

# Add cbibsbaseproj to path once here — all pipelines get it via setup_logging()
sys.path.append(r"C:\Users\ncbof\hypoxia\cbibsbaseproj")
sys.path.append(r"C:\Users\ncbof\hypoxia\cbibsbaseproj\cbibsbase")

def setup_logging():
    log_dir = r"C:\Users\ncbof\hypoxia\roseproj\logs"
    os.makedirs(log_dir, exist_ok=True)
    logging.basicConfig(
        level=logging.DEBUG,
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
        handlers=[
            logging.FileHandler(
                r"C:\Users\ncbof\hypoxia\roseproj\logs\rose.log"
            ),
            logging.StreamHandler()
        ]
    )