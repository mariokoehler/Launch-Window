"""`venera-7-ascent`: sputnik_ascent.py's clip with the 8K78 Molniya (r7.py's "molniya" upper, Venera 7 under its fairing),
as its own script for render_parallel.py (shots/venera-7.md).

    blender -b --python assets-raw/3d/scripts/v7_ascent.py -- <variant> [first last] [--still t] | --sidecars
"""
import os
import runpy
from pathlib import Path

os.environ["LW_R7_UPPER"] = "molniya"
os.environ["LW_R7_PROBE"] = "venera-7"
os.environ["LW_CLIP"] = "venera-7-ascent"
runpy.run_path(str(Path(__file__).resolve().parent / "sputnik_ascent.py"), run_name="__main__")
