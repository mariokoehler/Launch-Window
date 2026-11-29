"""mariner10_space.py's `mercury` clip, as its own script for render_parallel.py.

    blender -b --python assets-raw/3d/scripts/m10_mercury.py -- <variant> [first last] [--still t]
"""
import os
import sys
from pathlib import Path

os.environ["LW_ATLAS"] = "centaur"
os.environ["LW_PREFIX"] = "mariner-10"
sys.path.insert(0, str(Path(__file__).resolve().parent))
import mariner10_space  # noqa: E402,F401
import surveyor_space  # noqa: E402

surveyor_space.main("mercury")
