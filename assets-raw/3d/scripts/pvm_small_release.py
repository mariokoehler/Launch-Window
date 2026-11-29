"""pvm_space.py's `small_release` clip, as its own script for render_parallel.py.

    blender -b --python assets-raw/3d/scripts/pvm_small_release.py -- <variant> [first last] [--still t]
"""
import os
import sys
from pathlib import Path

os.environ["LW_ATLAS"] = "centaur"
sys.path.insert(0, str(Path(__file__).resolve().parent))
import pvm_space  # noqa: E402,F401
import surveyor_space  # noqa: E402

surveyor_space.main("small_release")
