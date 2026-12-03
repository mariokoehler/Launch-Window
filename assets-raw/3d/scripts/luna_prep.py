"""`r7-luna-launch-preparations`: sputnik_prep.py's clip with the 8K72 Luna (the R-7 with the Block E and the E-1 probe under
its cone; with the R-7 Vostok's model the user's Luna 2, `LW_LUNA2_MODEL`), as its own script for render_parallel.py; the
look's rules give it to Luna 2 (Luna 3's: luna3_prep.py) (shots/luna-2.md, steps 1-3).

    blender -b --python assets-raw/3d/scripts/luna_prep.py -- <variant> [first last] [--still t] | --sidecars
"""
import os
import runpy
from pathlib import Path

os.environ["LW_R7_UPPER"] = "luna"
os.environ["LW_CLIP"] = "r7-luna-launch-preparations"
runpy.run_path(str(Path(__file__).resolve().parent / "sputnik_prep.py"), run_name="__main__")
