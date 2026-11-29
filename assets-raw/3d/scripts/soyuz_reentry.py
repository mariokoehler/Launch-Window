"""soyuz_return.py's `reentry` clip, as its own script for render_parallel.py.

    blender -b --python assets-raw/3d/scripts/soyuz_reentry.py -- <variant> [first last] [--still t]
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import soyuz_return  # noqa: E402

soyuz_return.main("reentry")
