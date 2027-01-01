"""`ur700-countdown`: ur700_pad.py's, as its own script for render_parallel.py.

    blender -b --python assets-raw/3d/scripts/ur700_countdown.py -- <variant> [first last] [--still t[,t..]]
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ur700_pad  # noqa: E402

ur700_pad.main("countdown")
