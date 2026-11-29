"""x15_clips.py's `descent` clip, as its own script for render_parallel.py.

    blender -b --python assets-raw/3d/scripts/x15_descent.py -- <variant> [first last] [--still t]
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import x15_clips  # noqa: E402

x15_clips.main("descent")
