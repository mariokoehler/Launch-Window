"""`proton-launch-preparations`: proton_pad.py's clip with the Proton under a plain fairing (a Luna's), as its own script
for render_parallel.py; the look's rules give it to the Ye-8 Lunas (shots/luna-15.md, steps 1-3).

    blender -b --python assets-raw/3d/scripts/protonluna_prep.py -- <variant> [first last] [--still t] | --sidecars
"""
import os
import sys
from pathlib import Path

os.environ["LW_PROTON"] = "ye8"
os.environ["LW_PREFIX"] = "proton"
sys.path.insert(0, str(Path(__file__).resolve().parent))
import proton_pad  # noqa: E402

if "--sidecars" in sys.argv:
    proton_pad.write_sidecars()
else:
    proton_pad.main("launch-preparations")
