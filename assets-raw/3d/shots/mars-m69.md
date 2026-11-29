# Shot list: Mars M-69 (written and built 2026-11-29 night, defaults chosen alone)

Missions: `mars-m69-orbit` (program `mars-m69`). Clips: `mars-m69-ascent`, `-deployment`, `-tpi`, `-earth-mars-transit`,
`-mars-approach`, `-mars-orbit-injection`, `-mars-orbit`; the pad clips through the look's rules as the Proton's (`proton-*`).

**What happened** (from recall, not checked tonight: Wikipedia's Mars 1969A and 1969B): 27 March and 2 April 1969, two
Protons with the Block D; the first's third stage failed, the second's first stage blew up just after liftoff. Neither
orbiter left the Earth. (In the game the mission can succeed: these clips show it going to Mars.)

## Steps (defaults, to review)

4-6. Luna 15's ascent, deployment and TPI with the M-69 on the Block D.
7-8. **Transit, approach:** Ranger's coast; Mars ahead.
9. **Orbit insertion** (planets.py's, Mariner 9's): the big tank's engine braking it into orbit.
10. **Orbit** (planets.py's): over Mars.

## As built (2026-11-29 night)

`mars2.py`'s m69 kind (a big spherical tank, the instrument compartment above it), `m69_space.py` (+ `m69_*.py`). The drawn
sidecars kept.
