"""Launch Complex 26 under the Mercury-Redstone, for atlas_pad.py's "redstone" kind (atlas_fx.PAD): the user's model
(lc26_model.py) with the interface atlas_fx and atlas_pad use of a pad module (`build`, `roll_gantry`, `COLLIDERS`).
The Juno clips build it through style_tests.build_scene.
"""
import lc26_model

MODEL = lc26_model.model_for("MR")
COLLIDERS = lc26_model.COLLIDERS
GANTRY_DEG = 90.0            # where lc12.py's stand-in parked its service tower (along +Y): the cameras expect it there


def build(col):
    top, _ = lc26_model.build(col, "MR", 0.0, GANTRY_DEG)
    return top               # (the Redstone's root is its fin base, the model's z 0, on the support pads)


def roll_gantry(start, seconds, n, fps=30, from_pad=True, last=None):
    """The gantry stays parked (the README: it rolls only with the doors open and its inserts hidden, as here)."""
