"""vostok_extra.py's `rendezvous` clip for the Voskhod (LW_VOSKHOD; shots/voskhod.md).

    blender -b --python assets-raw/3d/scripts/vh_rendezvous.py -- <variant> [first last] [--still t]
"""
import os
import sys
from pathlib import Path

os.environ["LW_R7_UPPER"] = "voskhod"
os.environ["LW_VOSKHOD"] = "1"
sys.path.insert(0, str(Path(__file__).resolve().parent))
import vostok_extra  # noqa: E402

vostok_extra.main("rendezvous")
