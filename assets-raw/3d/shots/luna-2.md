# Shot list: Luna 2 (written and built 2026-11-29 night, defaults chosen alone)

Missions: `luna-2-impact`. Clips: `luna-2-ascent`, `-deployment`, `-tpi`, `-trans-lunar-coast`,
`-lunar-approach`, `-lunar-impact`; the pad clips through the look's rules as `r7-luna-launch-preparations`,
`-countdown`, `-launch` (Luna 3 flew the same rocket; since Luna 2's fly the user's model, its own are `r7-luna3-*`).

**What happened** (Wikipedia's Luna 2, Luna (rocket); checks marked): launched 12 September 1959 from
Baikonur on the 8K72 Luna (the R-7 with the Block E upper stage); no parking orbit: the Block E lit
through its open truss as the core burned out and sent the probe straight to the Moon. The E-1 probe
(a polished sphere with whip antennas) hit the Moon on 13 September (UTC; the 14th in Moscow) near the craters
Archimedes and Autolycus, the first craft to reach another world; its Block E hit about half an hour later. A cloud of
sodium released on the way, seen from Earth, is not shown; nor are the pennants inside.

## Steps

1-4. **Pad and ascent:** the Sputnik's clips (`sputnik_prep`, `_countdown`, `_launch`, `_ascent`) with
   the 8K72 Luna: the Block E and the probe's cone on the core (`r7.py`'s "luna" upper).
5. **Deployment:** the Block E lights inside its truss and pulls away from the core (the truss stays
   on the core); the cone opens. Glitch: the stages part late (2.3 s). Failure: they never part (as built;
   the plan was the core, tailing off, catching the Block E).
6. **TPI:** the Block E's burn, then the probe let go, its whips swinging out. Glitch: a short burn.
   Failure: no burn.
7-9. **Coast, approach, impact:** Ranger's clips with the E-1.

## Decided

The defaults above (chosen alone, 2026-11-29; to review).

## As built (2026-11-29 night)

- Scripts: `luna_probe.py`, `r7.py`'s "luna" upper (`_blocke` shared with the Vostok's), `luna_prep`,
  `_countdown`, `_launch`, `luna2_ascent` (the Sputnik's scripts), `luna2_space.py` (+ `luna2_deploy`,
  `_tpi`, `_coast`, `_approach`, `_impact`; `LW_PREFIX` for Luna 3's); the coast, approach and impact
  are `ranger_space.py`'s through its `SHIP` hook.
- The drawn sidecars kept as they are (the same timings as Ranger's).

## With the user's Luna 2 model (2026-12-03, defaults chosen alone)

The model (Launch-Window-3d `Luna-2/`): the 1959 Block E, the E-1A sphere with four whips and two ribbon antennas, its
one-piece fairing, on the R-7 Vostok model's core and blocks (r7.py's "luna" upper, `craft_models.luna2_upper`). The
order the model's rig supports is fairing, whips, the sphere out of its basket, the tapes; the clips keep the shot
list's (the whips after the let-go) *(check: when the whips went out)*.
- **Pad and ascent:** the model on the core, under its fairing.
- **Deployment:** 1.0 s (the drawn decoupler cue): the fairing lifts straight off in one piece (2 m/s; the rod from its
  tip to the mast's cup needs 2.5 m), then drifts up the frame and away, turning. Whether it came off whole is not
  known (the model's brief); the model's is one piece. 1.5 s: the Block E lights in its truss, in every variant (they
  match until 1.8 s): its exhaust spreads out over the core's heat shield (a disc across the truss, 0.7 m under the
  engine) and out between the struts, its own flame only as long as the core leaves it room (0.5 m in the truss; it
  grows as the stages part, its tip 0.15 m short of the core's nearest surface over the glow's width). 1.8 s: the
  stages part (the glitch 2.3 s, burning in the truss longer); the core tumbles only once the engine is out of the
  truss (0.75 m apart). The failure never parts: its Block E shuts down still on the core at 2.3 s (the reveal).
  *(check: that the 8K72's Block E lit before the stages parted, as the open truss suggests: the sources read on
  2026-12-03, Wikipedia's Luna (rocket) and Vostok (rocket family) and RussianSpaceWeb's Vostok launcher page, don't say)*
- **TPI:** 3 s longer (9 s; the failure's 6 s, never let go), the drawn reveal and cue kept. 4.4 s: the sphere springs
  straight out of its basket (its tapes' drums sit 0.56 m down in the well) and turns from 5.1 s; 5.0 s: the whips swing
  out; 6.2 s: the two tapes unroll, out and down (by then 1.8 m out: their 1.46 m drop clears the basket); the camera
  closes in from 4.7 s.
- **Coast, approach, impact:** the model's sphere, unfolded, the camera nearer (0.6 of Ranger's distance, the impact's
  dive too: the sphere is 0.8 m across, our E-1 was 1.2 m with longer whips). The clean mirror sphere reads dark against
  black space in the approach (the model's finish, kept); over the Earth and the Moon it shows them.
- **Ascent's failure:** the break-up's upper piece carries the model's Block E, fairing and sphere; the coiled tapes
  are copied in their shape at the break (a copy of a rigged tape would stay with the original's rig).
