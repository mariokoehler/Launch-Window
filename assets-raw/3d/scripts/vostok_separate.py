"""`vostok-modules-separation`: vostok_flight.py's, as its own script for render_parallel.py.

    blender -b --python assets-raw/3d/scripts/vostok_separate.py -- <variant> [first last] [--still t]
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import vostok_flight  # noqa: E402

vostok_flight.main("separate")
