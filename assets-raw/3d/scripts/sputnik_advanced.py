"""Sputnik 1's extended experiments (`sputnik-1-advanced-experiments-earth-orbit`): `sputnik_orbit.py
--advanced`, as its own script for render_parallel.py (which passes only variant and frames).

    blender -b --python assets-raw/3d/scripts/sputnik_advanced.py -- <variant> [first last] [--still t]
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
if "--" in sys.argv:
    sys.argv.append("--advanced")
else:
    sys.argv += ["--", "--advanced"]
import runpy  # noqa: E402

runpy.run_path(str(Path(__file__).resolve().parent / "sputnik_orbit.py"), run_name="__main__")
