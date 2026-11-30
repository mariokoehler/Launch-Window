# Shot list: Luna 2 (written and built 2026-11-29 night, defaults chosen alone)

Missions: `luna-2-impact`. Clips: `luna-2-ascent`, `-deployment`, `-tpi`, `-trans-lunar-coast`,
`-lunar-approach`, `-lunar-impact`; the pad clips through the look's rules as `r7-luna-launch-preparations`,
`-countdown`, `-launch` (Luna 3 flew the same rocket and gets them too).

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
   on the core); the cone opens. Glitch: a half hangs on, then goes (2.3 s). Failure: the core, tailing
   off, catches the Block E.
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
