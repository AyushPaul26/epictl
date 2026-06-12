import os
import pathlib
CONFIG_FILE_PATH = os.path.expanduser("~/.epictl.json")
CONFIG_FILE_DEFAULT = {
    "active_config": None,
    "configs": []
}

HOME_DIR = os.path.expanduser("~")
CWD = pathlib.Path("..") / pathlib.Path(os.getcwd())
