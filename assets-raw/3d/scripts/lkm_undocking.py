"""lk_moon_orbit.py's `undocking` clip (shots/lk.md).

    blender -b --python assets-raw/3d/scripts/lkm_undocking.py -- <variant> [first last] [--still t]
"""
import os
import sys
from pathlib import Path

os.environ["LW_SOYUZ"] = "lok"
sys.path.insert(0, str(Path(__file__).resolve().parent))
import lk_moon_orbit  # noqa: E402

lk_moon_orbit.main("undocking")
