"""lander_moon.py's `moonwalk` clip for the lk700 (shots/lk.md).

    blender -b --python assets-raw/3d/scripts/lm_lk700_moonwalk.py -- <variant> [first last] [--still t]
"""
import os
import sys
from pathlib import Path

os.environ["LW_LANDER"] = "lk700"
sys.path.insert(0, str(Path(__file__).resolve().parent))
import lander_moon  # noqa: E402

lander_moon.main("moonwalk")
