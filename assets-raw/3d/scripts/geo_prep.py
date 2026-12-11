"""`gemini-eor-launch-preparations`: pegasus_pad.py's clip at LC-37B with Gemini EOR's stack on the Saturn IB (saturn1.py's "1b-eor"; the user's, 2026-12-11: the
stack, about 18.3 t, is past the Titan IIIC's lift; shots/lunar-gemini.md). Its uncrewed copy (`geoe_*.py`) shows the same.

    blender -b --python assets-raw/3d/scripts/geo_prep.py -- <variant> [first last] [--still t] | --sidecars
"""
import os
import sys
from pathlib import Path

os.environ["LW_SATURN"] = "1b-eor"
os.environ["LW_SAT_PREFIX"] = "gemini-eor"
sys.path.insert(0, str(Path(__file__).resolve().parent))
import pegasus_pad  # noqa: E402

if "--sidecars" in sys.argv:
    pegasus_pad.write_sidecars()
else:
    pegasus_pad.main(pegasus_pad.PREP)
