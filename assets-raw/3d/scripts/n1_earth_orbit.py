"""`soyuz-lok-earth-orbit-n1`: lkc_orbit.py's pictures (the LOK and the LK docked, the crewed LK test's) under the N1 flight's name
(empty_as.py; the same drawn timings).

    blender -b --python assets-raw/3d/scripts/n1_earth_orbit.py -- <variant> [first last] [--still t]
"""
import os
import runpy
from pathlib import Path

os.environ["LW_CLIP_AS"] = "soyuz-lok-earth-orbit-n1"
os.environ["LW_CLIP_SCRIPT"] = "lkc_orbit.py"
runpy.run_path(str(Path(__file__).resolve().parent / "empty_as.py"), run_name="__main__")
