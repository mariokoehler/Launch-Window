"""zond5_flight.py's `deploy` clip, as its own script for render_parallel.py.

    blender -b --python assets-raw/3d/scripts/zond5_deploy.py -- <variant> [first last] [--still t]
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import zond5_flight  # noqa: E402

zond5_flight.main("deploy")
