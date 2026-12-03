# Shot list: Luna 3 (written and built 2026-11-29 night, defaults chosen alone)

Missions: `luna-3-flyby`. Clips: `luna-3-ascent`, `-deployment`, `-tpi`, `-trans-lunar-coast`, `-lunar-flyby`; the pad
clips through the look's rules as its own (`r7-luna3-*`: Luna 2's scripts with our Block E, cone and probe, since Luna 2's
own fly the user's model).

**What happened** (from recall, not checked tonight: Wikipedia's Luna 3): October 1959, the 8K72 Luna; the E-2A
looped behind the Moon and photographed its far side, then sunlit, from about 65,000 km on 7 October: the
first pictures of it, developed aboard and scanned back to Earth.

## Steps (defaults, to review)

1-7. Luna 2's clips with the E-2A (a cylinder with domed ends, solar cells round its middle, whips at
   both ends).
8. **Flyby:** past the sunlit far side, the probe turning its camera's port to it. Glitch: its pointing
   drifts and the jets bring it back. Failure: it drifts and the Moon slides away.

## As built (2026-11-29 night)

`luna3_probe.py`, `r7.py`'s luna upper with `LW_LUNA_PROBE=e2a`, `luna3_space.py` (+ `l3_ascent`, `_deploy`,
`_tpi`, `_coast`, `_flyby`). The drawn sidecars kept.

2026-12-03: Luna 2's clips fly the user's Luna 2 model; Luna 3's keep ours (`LW_LUNA2_MODEL=` in `luna3_space.py`,
`l3_ascent.py` and the new pad wrappers `luna3_prep`, `_countdown`, `_launch`, whose clips are `r7-luna3-*` in the look's
rules): the E-2A (3.1 m long, its whips 2.4 m across) overlaps the model's fairing (a cone, 2.3 m across at its base)
at any height on the model's Block E. Its pad and ascent clips show our E-1 under our cone, as before.
