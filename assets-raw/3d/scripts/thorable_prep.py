"""`thor-able-launch-preparations`: biosat_pad.py's clip with the Thor-Able I at LC-17, as its own script for
render_parallel.py; the look's rules give it to Pioneer 2 (shots/pioneer-2.md, steps 1-3).

    blender -b --python assets-raw/3d/scripts/thorable_prep.py -- <variant> [first last] [--still t] | --sidecars
"""
import os
import sys
from pathlib import Path

os.environ["LW_DELTA"] = "thor-able"
sys.path.insert(0, str(Path(__file__).resolve().parent))
import biosat_pad  # noqa: E402

if "--sidecars" in sys.argv:
    biosat_pad.write_sidecars(prefix="thor-able")
else:
    biosat_pad.main("launch-preparations", prefix="thor-able")
