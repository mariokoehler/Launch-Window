"""`titan-centaur-launch-preparations`: atlas_pad.py's clip with the Titan IIIE-Centaur (atlas.py's "titan" kind; the pad LC-12's, a stand-in for LC-41), as its own
script for render_parallel.py; the look's rules give it to the Vikings (shots/viking.md, steps 1-3).

    blender -b --python assets-raw/3d/scripts/titan_prep.py -- <variant> [first last] [--still t] | --sidecars
"""
import os
import sys
from pathlib import Path

os.environ["LW_ATLAS"] = "titan"
sys.path.insert(0, str(Path(__file__).resolve().parent))
import atlas_pad  # noqa: E402

if "--sidecars" in sys.argv:
    atlas_pad.write_sidecars(prefix="titan-centaur")
else:
    atlas_pad.main("launch-preparations", prefix="titan-centaur")
