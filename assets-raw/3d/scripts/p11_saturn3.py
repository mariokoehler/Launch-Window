"""pioneer10_space.py's `scruise3` clip (Pioneer 11's cruise to Saturn, step 3 of 4), as its own script for render_parallel.py.

    blender -b --python assets-raw/3d/scripts/p11_saturn3.py -- <variant> [first last] [--still t]
"""
import os
import sys
from pathlib import Path

os.environ["LW_ATLAS"] = "centaur"
sys.path.insert(0, str(Path(__file__).resolve().parent))
import pioneer10_space  # noqa: E402,F401
import surveyor_space  # noqa: E402

surveyor_space.main("scruise3")
