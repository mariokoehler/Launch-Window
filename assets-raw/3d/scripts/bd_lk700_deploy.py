"""`lk-700-deployment-tl`: lk7_deploy.py's (the LK-700's own deployment) (the Block D's, the same drawn timings) with the lk700 on it (LW_SOYUZ), under its name (empty_as.py;
shots/soyuz.md).

    blender -b --python assets-raw/3d/scripts/bd_lk700_deploy.py -- <variant> [first last] [--still t]
"""
import os
import runpy
from pathlib import Path

os.environ["LW_SOYUZ"] = "lk700"
os.environ["LW_PROTON"] = "lk700"
os.environ["LW_CLIP_AS"] = "lk-700-deployment-tl"
os.environ["LW_CLIP_SCRIPT"] = "lk7_deploy.py"
import sys  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
import zond5_flight  # noqa: E402  (the LK-700 on the Block D under its plain fairing's payload hook, as soyuz_space.py's)

zond5_flight.PAYLOAD_BUILD = lambda col, parent: __import__("lk700").build(col, parent, name="lk7")
runpy.run_path(str(Path(__file__).resolve().parent / "empty_as.py"), run_name="__main__")
