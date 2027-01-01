"""`n1-countdown`: n1_pad.py's, as its own script for render_parallel.py.

    blender -b --python assets-raw/3d/scripts/n1_countdown.py -- <variant> [first last] [--still t[,t..]]
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import n1_pad  # noqa: E402

n1_pad.main("countdown")
