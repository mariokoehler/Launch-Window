"""Launch Complex 41 under the Titan III (atlas_pad.py's "titan" kind, atlas_fx.PAD): the user's model (lc41_model.py) with
the interface atlas_fx and atlas_pad use of a pad module (`build`, `roll_gantry`, `COLLIDERS`).
"""
import lc41_model

MODEL = lc41_model.MODEL
COLLIDERS = lc41_model.COLLIDERS


def build(col):
    return lc41_model.build(col)


def roll_gantry(start, seconds, n, fps=30, from_pad=True, last=None):
    """The service tower stays parked (it is parked before the booms swing and before lift-off)."""
