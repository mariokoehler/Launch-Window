"""viking_space.py's `separation` clip, as its own script for render_parallel.py.

    blender -b --python assets-raw/3d/scripts/vk_separation.py -- <variant> [first last] [--still t]
"""
import os
import sys
from pathlib import Path

os.environ["LW_ATLAS"] = "titan"
sys.path.insert(0, str(Path(__file__).resolve().parent))
import surveyor_space  # noqa: E402
import viking_space  # noqa: E402,F401

surveyor_space.main("separation")
