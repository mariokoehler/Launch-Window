"""`r7-luna3-launch`: luna_launch.py's clip (sputnik_launch.py's with the 8K72 Luna) for Luna 3, with our Block E,
cone and probe (not the user's Luna 2, `LW_LUNA2_MODEL`, whose fairing can't hold the E-2A; under the cone it's our E-1, as
the ascent's), as its own script for render_parallel.py; the look's rules give it to Luna 3 (shots/luna-3.md).

    blender -b --python assets-raw/3d/scripts/luna3_launch.py -- <variant> [first last] [--still t]

Its sidecars are r7-luna-launch's, copied (the drawn launch clip's; sputnik_launch.py writes none).
"""
import os
import runpy
from pathlib import Path

os.environ["LW_R7_UPPER"] = "luna"
os.environ["LW_LUNA2_MODEL"] = ""
if os.environ.get("LW_LUNA3_MODEL", "1"):            # the user's Luna 3 (its own fairing, on Luna 2's Block E)
    os.environ["LW_LUNA_PROBE"] = "e2a"
os.environ["LW_CLIP"] = "r7-luna3-launch"
runpy.run_path(str(Path(__file__).resolve().parent / "sputnik_launch.py"), run_name="__main__")
