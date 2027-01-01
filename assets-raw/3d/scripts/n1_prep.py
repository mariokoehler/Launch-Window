"""`n1-launch-preparations`: n1_pad.py's, as its own script for render_parallel.py.

    blender -b --python assets-raw/3d/scripts/n1_prep.py -- <variant> [first last] [--still t[,t..]]
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import n1_pad  # noqa: E402

n1_pad.main("launch-preparations")
