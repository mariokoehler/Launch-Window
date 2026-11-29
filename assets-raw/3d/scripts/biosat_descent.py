"""biosat_return.py's `descent` clip, as its own script for render_parallel.py.

    blender -b --python assets-raw/3d/scripts/biosat_descent.py -- <variant> [first last] [--still t]
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import biosat_return  # noqa: E402

biosat_return.main("descent")
