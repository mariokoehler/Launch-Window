# Shot list: Pioneer 6 (written and built 2026-11-29 night, defaults chosen alone)

Missions: `pioneer-sun-orbit` (program `pioneer-sun-orbiter`). Clips: `pioneer-6-ascent`, `-deployment`, `-tpi`,
`-sun-measurements`; the pad clips through the look's rules as Biosatellite's (`biosatellite-*`: the same Delta
outside, the payload hidden under the fairing).

**What happened** (from recall, not checked tonight: Wikipedia's Pioneer 6): 16 December 1965, a Delta E from
the Cape; the first of four spin-stabilized Pioneers in orbit round the Sun measuring the solar wind and
fields; it outlived every expectation and still answered in 2000.

## Steps (defaults, to review)

4-6. Pioneer 2's ascent, deployment and TPI (pioneer2_space.py) on the Delta E: the Castors at liftoff, the
   Delta second stage, the X-258 third stage spinning on its table; after the probe is let go its booms
   swing out.
7. **Sun measurements:** the drum spinning in deep space, its booms out, lit from over the camera's shoulder.
   Glitch: it wobbles (safe mode) and settles. Failure: its spin goes to a tumble and it drifts away.

## As built (2026-11-29 night)

`pioneer6_probe.py`, `delta.py`'s `delta-e` kind, `pioneer2_space.py` generalized (`LW_DELTA`, `LW_PREFIX`,
`PROBE`), `pioneer6_space.py` (+ `p6_ascent`, `_deploy`, `_tpi`, `_sun`). The drawn sidecars kept.
