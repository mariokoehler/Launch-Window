"""Run another clip's script with its frames under a second clip's name: the uncrewed copies whose pictures are the crewed
clip's (an empty Gemini looks the same from outside), e.g. Gemini EOR's `gemini-eor-empty-*` (#138; shots/lunar-gemini.md).

    blender -b --python assets-raw/3d/scripts/empty_as.py -- <variant> ... with LW_CLIP_AS=<clip> LW_CLIP_SCRIPT=<script.py>
or through a wrapper (geoe_*.py) that sets both.
"""
import os
import runpy
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
runpy.run_path(str(Path(__file__).resolve().parent / os.environ["LW_CLIP_SCRIPT"]), run_name="__main__")
