# Shot list: Mariner 5 (written and built 2026-11-29 night, defaults chosen alone)

Missions: `mariner-5-flyby` (program `mariner-5`). Clips: `mariner-5-ascent`, `-deployment`, `-tpi`, `-earth-venus-transit`,
`-venus-approach`, `-venus-flyby`; the pad clips through the look's rules as the Atlas-Agena's (`atlas-agena-*`, Ranger's).

**What happened** (from recall, not checked tonight: Wikipedia's Mariner 5): 14 June 1967, an Atlas-Agena D; Mariner 4's
spare reworked for Venus (its camera taken off, a sunshade fitted); past Venus on 19 October 1967 at about
4,000 km, a day after Venera 4 arrived, measuring the atmosphere by radio occultation.

## Steps (defaults, to review)

4-6. Lunar Orbiter's ascent, deployment and TPI with Mariner 5 on the Agena (its four panels folded up; they
   open after it is let go).
7. **Earth-Venus transit:** Ranger's coast, the Earth falling behind.
8. **Venus approach:** Ranger's approach with Venus growing ahead.
9. **Venus flyby:** planets.py's flyby (Mariner 10's), past Venus's lit side.

## As built (2026-11-29 night)

`mariner4.py` (Mariner 4 and 5: `kind`), `planets.py` (split from mariner10_space.py: Venus, Mercury, the flyby),
`mariner5_space.py` (+ `m5_ascent`, `_deploy`, `_tpi`, `_evt`, `_approach`, `_flyby`). The drawn sidecars kept.
