"""mariner5_space.py's `approach` clip, as its own script for render_parallel.py.

    blender -b --python assets-raw/3d/scripts/m5_approach.py -- <variant> [first last] [--still t]
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lunar_orbiter_space  # noqa: E402
import mariner5_space  # noqa: E402,F401

lunar_orbiter_space.main("approach")
