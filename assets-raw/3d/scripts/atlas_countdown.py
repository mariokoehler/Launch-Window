"""`atlas-agena-countdown`: atlas_pad.py's, as its own script for render_parallel.py.

    blender -b --python assets-raw/3d/scripts/atlas_countdown.py -- <variant> [first last] [--still t]
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import atlas_pad  # noqa: E402

atlas_pad.main("countdown")
