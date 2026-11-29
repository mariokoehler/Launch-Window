"""mars_mariner_space.py's `approach` clip for Mariner 6, as its own script for render_parallel.py.

    blender -b --python assets-raw/3d/scripts/m6_approach.py -- <variant> [first last] [--still t]
"""
import os
import sys
from pathlib import Path

os.environ["LW_ATLAS"] = "centaur"
os.environ["LW_PREFIX"] = "mariner-6"
sys.path.insert(0, str(Path(__file__).resolve().parent))
import mars_mariner_space  # noqa: E402,F401
import surveyor_space  # noqa: E402

surveyor_space.main("approach")
