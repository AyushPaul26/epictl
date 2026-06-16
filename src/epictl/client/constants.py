import os
import pathlib
CONFIG_FILE_PATH = pathlib.Path("~/.epictl.json").expanduser()  
CONFIG_FILE_DEFAULT = {
    "active_config": None,
    "configs": []
}

