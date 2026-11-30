"""soyuz_trip.py's `orbit` clip for the LOK and the LK docked (the N1 flight) (shots/soyuz.md).

    blender -b --python assets-raw/3d/scripts/st_n1_orbit.py -- <variant> [first last] [--still t]
"""
import os
import sys
from pathlib import Path

os.environ["LW_SOYUZ"] = "lok-n1"
sys.path.insert(0, str(Path(__file__).resolve().parent))
import soyuz_trip  # noqa: E402

soyuz_trip.main("orbit")
