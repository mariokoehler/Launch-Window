"""`gemini-da-ascent`: apollo_ascent.py's clip (the S-IC falls away, the S-II burns) with the direct-ascent craft on the Saturn V in Apollo's place (saturn5.py's
`LW_SAT5_TOP=da`; the user's, 2026-12-11: the Earth-orbit tests on the Saturn V, the lunar missions on the Nova once it's built;
shots/lunar-gemini.md).

    blender -b --python assets-raw/3d/scripts/gda_ascent.py -- <variant> [first last] [--still t] | --sidecars
"""
import os
import sys
from pathlib import Path

os.environ["LW_SAT_PREFIX"] = "gemini-da"
os.environ["LW_SAT5_TOP"] = "da"
sys.path.insert(0, str(Path(__file__).resolve().parent))
import apollo_ascent  # noqa: E402,F401  (it runs the clip)
