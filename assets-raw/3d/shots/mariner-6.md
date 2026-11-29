# Shot list: Mariner 6 (written and built 2026-11-29 night, defaults chosen alone)

Missions: `mariner-6-flyby` (program `mariner-6`). Clips: `mariner-6-ascent`, `-deployment`, `-tpi`, `-earth-mars-transit`,
`-mars-approach`, `-mars-flyby`; the pad clips through the look's rules as the Atlas-Centaur's (`atlas-centaur-*`).

**What happened** (from recall, not checked tonight: Wikipedia's Mariner 6 and 7): 25 February 1969, an Atlas-Centaur;
past Mars on 31 July 1969 at about 3,400 km, with Mariner 7 five days behind it, sending back some 75 pictures of the
equatorial regions.

## Steps (defaults, to review)

4-6. Surveyor's ascent, deployment and TPI with Mariner 6 under the shroud (its four panels folded up).
7. **Transit:** Ranger's coast.
8. **Approach** (planets.py's): Mars ahead: rust with darker markings and white polar caps.
9. **Flyby** (planets.py's, Mariner 10's): past Mars's lit side.

## As built (2026-11-29 night)

`mariner4.py`'s mariner-6 kind (the scan platform), `planets.py`'s `mars()`, `build_mars_approach`, the flyby and the orbit
with a planet, `mars_mariner_space.py` (`LW_PREFIX`; + `m6_*.py`). The drawn sidecars kept.
