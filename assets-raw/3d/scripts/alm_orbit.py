"""apollo_lm.py's `orbit` clip (shots/apollo.md).

    blender -b --python assets-raw/3d/scripts/alm_orbit.py -- <variant> [first last] [--still t]
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import apollo_lm  # noqa: E402

apollo_lm.main("orbit")
