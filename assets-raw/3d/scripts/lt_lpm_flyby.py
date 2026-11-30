"""lunar_trip.py's `flyby` clip with the lpm stack (shots/lunar-gemini.md).

    blender -b --python assets-raw/3d/scripts/lt_lpm_flyby.py -- <variant> [first last] [--still t]
"""
import os
import sys
from pathlib import Path

os.environ["LW_TITAN_TOP"] = "lpm"
sys.path.insert(0, str(Path(__file__).resolve().parent))
import lunar_trip  # noqa: E402

lunar_trip.main("flyby")
