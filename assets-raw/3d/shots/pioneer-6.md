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

**With the user's Pioneer 6 model (2026-12-05):** the probe, its X-258 with the attach fitting, and the spin base and table
replace ours in every Pioneer 6 clip (`LW_PIONEER6_MODEL=` for ours), on the Delta G model's Delta E
(`craft_models.pioneer6_stack`, called by delta.py for the "delta-e" kind).
- The spin base and table stay on the Delta E (hidden with it in the TPI, which shows the third stage alone); the X-258
  spins and burns from the model's exit; the probe's origin is its separation plane on the fitting.
- The booms lie stowed along the drum until the TPI's let-go, then swing out on our timing; the Stanford antenna lets go
  once they have swung 40 degrees, as in the model's poses (`craft_models.pioneer6_set`). The sun measurements fly it
  deployed.
- Not shown: the petals opening and the V-band halves flying off (the table is out of shot when the stage lifts).

## The Sun in the frame (2026-12-07)

The sun measurements: the probe from about 100 m through a 500 mm lens, whole with its booms, the Sun behind its
shoulder at its true size from 0.75-0.8 AU (0.7 degrees; design.md section 1.1), boiling (sun_disc.py: 4D noise and
cells, darker and redder to the limb, a corona fading out). The user wanted a wider frame and the Sun in it, after a
CGTrader animated Sun. The Sun is behind the probe, so it's backlit; a soft fill from the camera's side keeps its cells
readable. `LW_P6_SUN=0` brings back the close shot.
