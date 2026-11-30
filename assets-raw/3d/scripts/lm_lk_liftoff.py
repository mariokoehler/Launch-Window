"""lander_moon.py's `liftoff` clip for the lk (shots/lk.md).

    blender -b --python assets-raw/3d/scripts/lm_lk_liftoff.py -- <variant> [first last] [--still t]
"""
import os
import sys
from pathlib import Path

os.environ["LW_LANDER"] = "lk"
sys.path.insert(0, str(Path(__file__).resolve().parent))
import lander_moon  # noqa: E402

lander_moon.main("liftoff")
