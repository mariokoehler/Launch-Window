"""`voskhod-countdown`: sputnik_countdown.py's clip with the Voskhod rocket (the R-7 with the Block I, the Voskhod under its fairing; r7.py's
"voskhod" upper), as its own script for render_parallel.py (shots/voskhod.md).

    blender -b --python assets-raw/3d/scripts/vh_countdown.py -- <variant> [first last] [--still t] | --sidecars
"""
import os
import runpy
from pathlib import Path

os.environ["LW_R7_UPPER"] = "voskhod"
os.environ["LW_VOSKHOD"] = "1"
os.environ["LW_CLIP"] = "voskhod-countdown"
runpy.run_path(str(Path(__file__).resolve().parent / "sputnik_countdown.py"), run_name="__main__")
