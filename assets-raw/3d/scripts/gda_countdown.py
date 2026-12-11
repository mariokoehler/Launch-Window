"""`gemini-da-countdown`: apollo_pad.py's clip with the direct-ascent craft on the Saturn V in Apollo's place (saturn5.py's
`LW_SAT5_TOP=da`; the user's, 2026-12-11: the Earth-orbit tests on the Saturn V, the lunar missions on the Nova once it's built;
shots/lunar-gemini.md).

    blender -b --python assets-raw/3d/scripts/gda_countdown.py -- <variant> [first last] [--still t] | --sidecars
"""
import os
import sys
from pathlib import Path

os.environ["LW_SAT_PREFIX"] = "gemini-da"
os.environ["LW_SAT5_TOP"] = "da"
sys.path.insert(0, str(Path(__file__).resolve().parent))
import apollo_pad  # noqa: E402

apollo_pad.main("countdown")
