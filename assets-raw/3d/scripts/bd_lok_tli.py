"""`soyuz-lok-tli`: zond5_tli.py's (the Block D's, the same drawn timings) with the lok on it (LW_SOYUZ), under its name (empty_as.py;
shots/soyuz.md).

    blender -b --python assets-raw/3d/scripts/bd_lok_tli.py -- <variant> [first last] [--still t]
"""
import os
import runpy
from pathlib import Path

os.environ["LW_SOYUZ"] = "lok"
os.environ["LW_PROTON"] = "l1"
os.environ["LW_CLIP_AS"] = "soyuz-lok-tli"
os.environ["LW_CLIP_SCRIPT"] = "zond5_tli.py"
runpy.run_path(str(Path(__file__).resolve().parent / "empty_as.py"), run_name="__main__")
