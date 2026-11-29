"""x15_clips.py's `landing` clip with the OKB-MiG E-154 (`e154-landing`), as its own script for render_parallel.py.

    blender -b --python assets-raw/3d/scripts/e154_landing.py -- <variant> [first last] [--still t]
"""
import os
import sys
from pathlib import Path

os.environ["LW_PLANE"] = "e154"
sys.path.insert(0, str(Path(__file__).resolve().parent))
import x15_clips  # noqa: E402

x15_clips.main("landing")
