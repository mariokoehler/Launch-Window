"""`luna-2-ascent` (or another Luna's, `LW_CLIP`): sputnik_ascent.py's clip with the 8K72 Luna, as its own
script for render_parallel.py (shots/luna-2.md, step 4).

    blender -b --python assets-raw/3d/scripts/luna2_ascent.py -- <variant> [first last] [--still t] | --sidecars
"""
import os
import runpy
from pathlib import Path

os.environ["LW_R7_UPPER"] = "luna"
os.environ.setdefault("LW_CLIP", "luna-2-ascent")
runpy.run_path(str(Path(__file__).resolve().parent / "sputnik_ascent.py"), run_name="__main__")
