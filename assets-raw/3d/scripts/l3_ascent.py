"""`luna-3-ascent`: luna2_ascent.py's clip (the Sputnik's ascent with the 8K72 Luna) under Luna 3's name, as its own
script for render_parallel.py (shots/luna-3.md).

    blender -b --python assets-raw/3d/scripts/l3_ascent.py -- <variant> [first last] [--still t] | --sidecars
"""
import os
import runpy
from pathlib import Path

os.environ["LW_CLIP"] = "luna-3-ascent"
runpy.run_path(str(Path(__file__).resolve().parent / "luna2_ascent.py"), run_name="__main__")
