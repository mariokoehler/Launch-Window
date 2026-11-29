"""`vostok-countdown`: sputnik_countdown.py's clip with the Vostok rocket (the R-7 with the Block E and the spacecraft),
as its own script for render_parallel.py. The story is the Sputnik's (shots/vostok.md, steps 1-4).

    blender -b --python assets-raw/3d/scripts/vostok_countdown.py -- <variant> [first last] [--still t] | --sidecars
"""
import os
import runpy
from pathlib import Path

os.environ["LW_R7_UPPER"] = "vostok"
os.environ["LW_CLIP"] = "vostok-countdown"
runpy.run_path(str(Path(__file__).resolve().parent / "sputnik_countdown.py"), run_name="__main__")
