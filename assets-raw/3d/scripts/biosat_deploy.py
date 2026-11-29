"""`biosatellite-deployment`: biosat_flight.py's, as its own script for render_parallel.py.

    blender -b --python assets-raw/3d/scripts/biosat_deploy.py -- <variant> [first last] [--still t]
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import biosat_flight  # noqa: E402

biosat_flight.main("deploy")
