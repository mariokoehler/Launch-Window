"""`atlas-centaur-launch-preparations`: atlas_pad.py's clip with the Atlas-Centaur (atlas.py's "centaur" kind), as its own
script for render_parallel.py; the look's rules give it to the Surveyors (shots/surveyor.md, steps 1-3).

    blender -b --python assets-raw/3d/scripts/centaur_prep.py -- <variant> [first last] [--still t] | --sidecars
"""
import os
import sys
from pathlib import Path

os.environ["LW_ATLAS"] = "centaur"
sys.path.insert(0, str(Path(__file__).resolve().parent))
import atlas_pad  # noqa: E402

if "--sidecars" in sys.argv:
    atlas_pad.write_sidecars(prefix="atlas-centaur")
else:
    atlas_pad.main("launch-preparations", prefix="atlas-centaur")
