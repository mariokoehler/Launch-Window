"""The S-IVB tug's `countdown` pad clip (Gemini EOR's, #119): pegasus_pad.py's with the Saturn IB (saturn1.py's "1b-tug" kind;
shots/lunar-gemini.md).

    blender -b --python assets-raw/3d/scripts/tug_countdown.py -- <variant> [first last] [--still t] | --sidecars
"""
import os
import sys
from pathlib import Path

os.environ["LW_SATURN"] = "1b-tug"
os.environ["LW_SAT_PREFIX"] = "tug"
sys.path.insert(0, str(Path(__file__).resolve().parent))
import pegasus_pad  # noqa: E402

if "--sidecars" in sys.argv:
    pegasus_pad.write_sidecars()
else:
    pegasus_pad.main(pegasus_pad.COUNT)
