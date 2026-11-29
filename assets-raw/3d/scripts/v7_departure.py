"""venera7_space.py's `departure` clip, as its own script for render_parallel.py.

    blender -b --python assets-raw/3d/scripts/v7_departure.py -- <variant> [first last] [--still t]
"""
import os
import sys
from pathlib import Path

os.environ["LW_R7_PROBE"] = "venera-7"
os.environ["LW_PREFIX"] = "venera-7"
sys.path.insert(0, str(Path(__file__).resolve().parent))
import luna2_space  # noqa: E402
import venera7_space  # noqa: E402,F401

luna2_space.main("departure")
