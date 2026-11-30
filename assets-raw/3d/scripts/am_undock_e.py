"""apollo_moon.py's `undock_e` clip (shots/apollo.md).

    blender -b --python assets-raw/3d/scripts/am_undock_e.py -- <variant> [first last] [--still t]
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import apollo_moon  # noqa: E402

apollo_moon.main("undock_e")
