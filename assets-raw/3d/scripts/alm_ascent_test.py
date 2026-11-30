"""apollo_lm.py's `ascent_test` clip (shots/apollo.md).

    blender -b --python assets-raw/3d/scripts/alm_ascent_test.py -- <variant> [first last] [--still t]
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import apollo_lm  # noqa: E402

apollo_lm.main("ascent_test")
