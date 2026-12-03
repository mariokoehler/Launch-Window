# Shot list: Venera 15 (written and built 2026-11-29 night, defaults chosen alone)

Missions: `venera-15-orbit` (program `venera-15`). Clips: `venera-15-ascent`, `-deployment`, `-tpi`, `-earth-departure`,
`-earth-venus-transit`, `-venus-orbit`; the pad clips through the look's rules as the Proton's (`proton-*`, Luna 15's: the
plain fairing).

**What happened** (from recall, not checked tonight: Wikipedia's Venera 15): 2 June 1983, a Proton with the Block D;
in Venus orbit from 10 October 1983 with Venera 16, mapping the northern hemisphere by side-looking radar
through the clouds until mid-1984.

## Steps (defaults, to review)

4-6. Luna 15's ascent, deployment and TPI with the 4V-2 on the Block D (its panels folded up along the bus).
7. **Earth departure** (planets.py's): let go of the Block D, its panels opening; no spin (it holds its
   attitude). Glitch: the panels' latch holds until a second firing, they open late. Failure: they stick part way and it
   tumbles.
8. **Transit:** Ranger's coast.
9. **Venus orbit** (planets.py's): over the clouds, lying along its orbit, the radar's antenna turned down to
   Venus. Glitch: it wobbles and settles. Failure: it tumbles and drifts away.

## As built (2026-11-29 night)

`venera.py` (the 4V-2 here; the 4V-1 and Venera 7 for later), `zond5_flight.PAYLOAD_BUILD` and
`luna15_space.SHIP_ROOT` (another probe on the Block D), `venera_space.py` (`LW_PREFIX`, `LW_VENERA`; + `v15_*.py`).
The radar's antenna is drawn 3.5 m long, not 6, to fit the fairing. The drawn sidecars kept.

**With the user's Proton-K model (2026-12-04):** its stages, Block D and adapter replace ours in every clip that shows the Proton (`craft_models.proton_k`, `LW_PROTON_MODEL=` for ours), turned a quarter so its fairings' halves part sideways, as ours did; `proton.py` takes its stations (the spacecraft's plane 47.97). The flames sit on its exits: the six RD-253s, the second stage's four engines' plane, the RD-58 deep in stage 3's adapter. The Proton pad clips show its planetary fairing (no payload on the pad). The Venera flies under its planetary fairing (0.36 m to spare).
