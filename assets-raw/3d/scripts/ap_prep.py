"""apollo_pad.py's `prep` clip (shots/apollo.md).

    blender -b --python assets-raw/3d/scripts/ap_prep.py -- <variant> [first last] [--still t] | --sidecars
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import apollo_pad  # noqa: E402

apollo_pad.main("prep")
