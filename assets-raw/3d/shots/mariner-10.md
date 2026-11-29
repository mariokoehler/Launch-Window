# Shot list: Mariner 10 (written and built 2026-11-29 night, defaults chosen alone)

Missions: `mariner-10-flyby` (program `mariner-10`). Clips: `mariner-10-ascent`, `-deployment`, `-tpi`,
`-earth-venus-transit`, `-venus-flyby`, `-venus-mercury-transit`, `-mercury-flyby`; the pad clips through the look's
rules as the Atlas-Centaur's (`atlas-centaur-*`, Surveyor's).

**What happened** (from recall, not checked tonight: Wikipedia's Mariner 10): 3 November 1973, an Atlas-Centaur;
past Venus on 5 February 1974 (the first gravity assist used to reach another planet), then three passes of
Mercury in 1974-75, the first pictures of it.

## Steps (defaults, to review)

4-6. Surveyor's ascent, deployment and TPI with Mariner 10 under the shroud (its panels and magnetometer boom
   folded up; they open after it is let go).
7. **Earth-Venus transit:** Ranger's coast, the Earth falling behind.
8. **Venus flyby:** past the lit side of a pale, faintly banded cloud ball, the probe turning its cameras to
   it. Glitch: its pointing drifts and the jets bring it back. Failure: it drifts and Venus slides away.
9. **Venus-Mercury transit:** the coast with Venus behind.
10. **Mercury flyby:** the same as Venus's, Mercury drawn from the Moon's far side, darker (a stand-in:
    cratered, without maria).

## As built (2026-11-29 night)

`mariner10.py`, `mariner10_space.py` (+ `m10_ascent`, `_deploy`, `_tpi`, `_evt`, `_venus`, `_vmt`, `_mercury`). The
drawn sidecars kept.
