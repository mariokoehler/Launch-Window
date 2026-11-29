"""`mercury-launch-preparations`: atlas_pad.py's clip with the Mercury-Redstone (atlas.py's "redstone" kind; LC-12's pad, a stand-in for LC-5), as its own
script for render_parallel.py; the look's rules give it to Mercury's suborbital flights (shots/mercury.md).

    blender -b --python assets-raw/3d/scripts/titan_prep.py -- <variant> [first last] [--still t] | --sidecars
"""
import os
import sys
from pathlib import Path

os.environ["LW_ATLAS"] = "redstone"
sys.path.insert(0, str(Path(__file__).resolve().parent))
import atlas_pad  # noqa: E402

if "--sidecars" in sys.argv:
    atlas_pad.write_sidecars(prefix="mercury")
else:
    atlas_pad.main("launch-preparations", prefix="mercury")
