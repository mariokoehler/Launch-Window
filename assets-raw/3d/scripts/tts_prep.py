"""`transtage-launch-preparations`: atlas_pad.py's clip with a lunar Gemini stack (transtage) on a Titan IIIC (atlas.py's "titan" kind, LW_TITAN_TOP; shots/lunar-gemini.md).

    blender -b --python assets-raw/3d/scripts/tts_prep.py -- <variant> [first last] [--still t] | --sidecars
"""
import os
import sys
from pathlib import Path

os.environ["LW_ATLAS"] = "titan"
os.environ["LW_TITAN_TOP"] = "transtage"
sys.path.insert(0, str(Path(__file__).resolve().parent))
import atlas_pad  # noqa: E402

if "--sidecars" in sys.argv:
    atlas_pad.write_sidecars(prefix="transtage")
else:
    atlas_pad.main("launch-preparations", prefix="transtage")
