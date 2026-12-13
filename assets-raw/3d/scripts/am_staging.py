"""apollo_moon.py's `staging` clip: the ascent straight after the powered descent (shots/apollo.md).

    blender -b --python assets-raw/3d/scripts/am_staging.py -- <variant> [first last] [--still t]
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import apollo_moon  # noqa: E402

apollo_moon.main("staging")
