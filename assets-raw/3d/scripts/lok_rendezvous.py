"""soyuz_space.py's `rendezvous` clip for the 7K-LOK (LW_SOYUZ=lok; shots/soyuz.md).

    blender -b --python assets-raw/3d/scripts/lok_rendezvous.py -- <variant> [first last] [--still t]
"""
import os
import sys
from pathlib import Path

os.environ["LW_SOYUZ"] = "lok"
sys.path.insert(0, str(Path(__file__).resolve().parent))
import soyuz_space  # noqa: E402

soyuz_space.main("rendezvous")
