"""`soyuz-lok-tli-n1`: zond5_tli.py's (the Block D's, the same drawn timings) with the LOK and the LK docked on it (the N1 flight's pair) (LW_SOYUZ), under its name (empty_as.py;
shots/soyuz.md).

    blender -b --python assets-raw/3d/scripts/bd_n1_tli.py -- <variant> [first last] [--still t]
"""
import os
import runpy
from pathlib import Path

os.environ["LW_SOYUZ"] = "lok"
os.environ["LW_PROTON"] = "lk700"
os.environ["LW_CLIP_AS"] = "soyuz-lok-tli-n1"
os.environ["LW_CLIP_SCRIPT"] = "zond5_tli.py"
import sys  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
import zond5_flight  # noqa: E402  (the pair on the Block D through its plain fairing's payload hook)

def _pair(col, parent):
    root = __import__("lk_crew").pair(col)
    root.parent = parent
    return root


zond5_flight.PAYLOAD_BUILD = _pair
runpy.run_path(str(Path(__file__).resolve().parent / "empty_as.py"), run_name="__main__")
