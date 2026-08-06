import os
import sys

PROJECT_NAME = "roseprojpart2"
CBIBS_NAME   = "cbibsbaseproj"

def getRootDir(proj_name, the_file):
    path, directory = os.path.split(os.path.abspath(the_file))
    while directory and directory != proj_name:
        path, directory = os.path.split(path)
    if directory == proj_name:
        return os.path.join(path, directory)
    raise FileNotFoundError(f"Could not find project root '{proj_name}' from '{the_file}'")


def getCbibsRootDir(the_file):
    """Walk up to find cbibsbaseproj root."""
    path, directory = os.path.split(os.path.abspath(the_file))
    while directory and directory != CBIBS_NAME:
        path, directory = os.path.split(path)
    if directory == CBIBS_NAME:
        return os.path.join(path, directory)
    raise FileNotFoundError(f"Could not find '{CBIBS_NAME}' from '{the_file}'")


# Resolve all paths relative to this file
_THIS_FILE   = os.path.abspath(__file__)
PROJECT_ROOT = getRootDir(PROJECT_NAME, _THIS_FILE)

# Derived paths — platform independent
#OUTPUT_ROOT  = os.path.join(PROJECT_ROOT, "dataOutput") #Update to local path if testing
OUTPUT_ROOT  = r"/var/www/html/cbibs/wr"
DB_ROOT      = os.path.join(PROJECT_ROOT,  "db")
LOG_ROOT     = os.path.join(PROJECT_ROOT,  "logs")
API_ROOT     = PROJECT_ROOT

# cbibsbaseproj — walks up then back down
# Assumes cbibsbaseproj is a sibling of roseproj
_PARENT      = os.path.dirname(PROJECT_ROOT)
CBIBS_PROJ   = os.path.join(_PARENT, "cbibsbaseproj")
CBIBS_ROOT   = os.path.join(CBIBS_PROJ, "cbibsbase")

# Add cbibsbaseproj to path
if CBIBS_PROJ not in sys.path:
    sys.path.insert(0, CBIBS_PROJ)
if CBIBS_ROOT not in sys.path:
    sys.path.insert(0, CBIBS_ROOT)