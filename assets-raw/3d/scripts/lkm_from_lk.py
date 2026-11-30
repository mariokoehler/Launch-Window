"""lk_moon_orbit.py's `from_lk` clip (shots/lk.md).

    blender -b --python assets-raw/3d/scripts/lkm_from_lk.py -- <variant> [first last] [--still t]
"""
import os
import sys
from pathlib import Path

os.environ["LW_SOYUZ"] = "lok"
sys.path.insert(0, str(Path(__file__).resolve().parent))
import lk_moon_orbit  # noqa: E402

lk_moon_orbit.main("from_lk")
