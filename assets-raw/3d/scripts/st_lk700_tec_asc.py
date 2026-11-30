"""soyuz_trip.py's `tec` clip for the LK-700 home from the Moon (its landing stage left there) (shots/soyuz.md).

    blender -b --python assets-raw/3d/scripts/st_lk700_tec_asc.py -- <variant> [first last] [--still t]
"""
import os
import sys
from pathlib import Path

os.environ["LW_SOYUZ"] = "lk700"
os.environ["LW_SOYUZ_ASC"] = "1"
sys.path.insert(0, str(Path(__file__).resolve().parent))
import soyuz_trip  # noqa: E402

soyuz_trip.main("tec")
