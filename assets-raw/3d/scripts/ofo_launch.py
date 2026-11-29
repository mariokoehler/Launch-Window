"""ofo_clips.py's `launch` clip, as its own script for render_parallel.py.

    blender -b --python assets-raw/3d/scripts/ofo_launch.py -- <variant> [first last] [--still t]
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ofo_clips  # noqa: E402

ofo_clips.main("launch")
