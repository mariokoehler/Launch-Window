"""soyuz_trip.py's `flyby` clip for the lok (shots/soyuz.md).

    blender -b --python assets-raw/3d/scripts/st_lok_flyby.py -- <variant> [first last] [--still t]
"""
import os
import sys
from pathlib import Path

os.environ["LW_SOYUZ"] = "lok"
sys.path.insert(0, str(Path(__file__).resolve().parent))
import soyuz_trip  # noqa: E402

soyuz_trip.main("flyby")
