# Shot list: Venera 9 (written and built 2026-11-29 night, defaults chosen alone)

Missions: `venera-flyby-and-lander` and `venera-orbiter-and-lander` (program `venera-lander`). Clips: `venera-9-ascent`,
`-deployment`, `-tpi`, `-earth-departure`, `-earth-venus-transit`, `-probe-release`, `-venus-flyby`, `-venus-approach`,
`-venus-entry`, `-venus-descent`, `-probe-landing`, `-venus-orbit`; the pad clips through the look's rules as the Proton's
(`proton-*`).

**What happened** (from recall, not checked tonight: Wikipedia's Venera 9): 8 June 1975, a Proton with the Block D;
on 20 October the bus released the lander and went into orbit round Venus, the first craft to; on 22 October the
lander came down under parachutes, then on its disc brake, landed on a slope of rocks and sent back the first
pictures from another planet's surface for 53 minutes.

## Steps (defaults, to review)

4-8. Venera 15's clips (venera_space.py) with the 4V-1: the lander's 2.4 m sphere on top of the bus.
9. **Probe release** (planets.py's, Venera 7's timings): the sphere pushed off the bus.
10. **Venus flyby** (planets.py's, Mariner 10's): the bus without its lander past Venus.
11. **Approach:** Ranger's, Venus ahead.
12. **Venus entry** (planets.py's, Venera 7's timings): the sphere glowing in.
13. **Descent** (planets.py's): the lander out of its shell, under its disc brake, falling through the clouds.
    Glitch: it swings hard and steadies. Failure: it sinks away into the murk.
14. **Landing** (planets.py's, Venera 7's timings, no canopy): down on its crushable ring onto the plain of slabs.
15. **Venus orbit** (planets.py's): the bus over the clouds, holding its attitude.

## As built (2026-11-29 night)

`venera.py`'s `surface_lander()`, `venera_space.py` with `LW_VENERA=4v1` (+ `v9_*.py`), `planets.py`'s landing without
a canopy and the flyby's `view`. The drawn sidecars kept.
