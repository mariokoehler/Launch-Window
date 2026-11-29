"""`<prefix>-launch-preparations` (Zond 5's `soyuz-l1-launch-preparations` by default; `LW_PREFIX` for another Proton mission's):
proton_pad.py's, as its own script for render_parallel.py.

    blender -b --python assets-raw/3d/scripts/proton_prep.py -- <variant> [first last] [--still t]
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import proton_pad  # noqa: E402

proton_pad.main("launch-preparations")
