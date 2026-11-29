"""venera_space.py's `departure` clip for Venera 15, as its own script for render_parallel.py.

    blender -b --python assets-raw/3d/scripts/v15_departure.py -- <variant> [first last] [--still t]
"""
import os
import sys
from pathlib import Path

os.environ["LW_PROTON"] = "ye8"
os.environ["LW_PREFIX"] = "venera-15"
os.environ["LW_VENERA"] = "4v2"
sys.path.insert(0, str(Path(__file__).resolve().parent))
import luna15_space  # noqa: E402
import venera_space  # noqa: E402,F401

luna15_space.main("departure")
