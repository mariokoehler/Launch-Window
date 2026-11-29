"""`r7-molniya-launch-preparations`: sputnik_prep.py's clip with the 8K78 Molniya (the R-7 with the Block I, and the Block L and Venera 7
under its long fairing), as its own script for render_parallel.py; the look's rules give it to Venera 7
(shots/venera-7.md, steps 1-3).

    blender -b --python assets-raw/3d/scripts/molniya_prep.py -- <variant> [first last] [--still t] | --sidecars
"""
import os
import runpy
from pathlib import Path

os.environ["LW_R7_UPPER"] = "molniya"
os.environ["LW_R7_PROBE"] = "venera-7"
os.environ["LW_CLIP"] = "r7-molniya-launch-preparations"
runpy.run_path(str(Path(__file__).resolve().parent / "sputnik_prep.py"), run_name="__main__")
