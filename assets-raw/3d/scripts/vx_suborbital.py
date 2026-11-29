"""vostok_extra.py's `suborbital` clip, as its own script for render_parallel.py.

    blender -b --python assets-raw/3d/scripts/vx_suborbital.py -- <variant> [first last] [--still t]
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import vostok_extra  # noqa: E402

vostok_extra.main("suborbital")
