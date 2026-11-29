"""m69_space.py's `approach` clip, as its own script for render_parallel.py.

    blender -b --python assets-raw/3d/scripts/m69_ascent.py -- <variant> [first last] [--still t]
"""
import os
import sys
from pathlib import Path

os.environ["LW_PROTON"] = "ye8"
os.environ["LW_PREFIX"] = "mars-m69"
sys.path.insert(0, str(Path(__file__).resolve().parent))
import luna15_space  # noqa: E402
import m69_space  # noqa: E402,F401

luna15_space.main("approach")
