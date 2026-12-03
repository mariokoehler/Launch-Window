# Shot list: Mars 2 and 3 (written and built 2026-11-29 night, defaults chosen alone)

Missions: `mars-2-orbiter-lander-rover` (program `mars-2`). Clips: `mars-2-ascent`, `-deployment`, `-tpi`, `-earth-departure`,
`-earth-mars-transit`, `-mars-approach`, `-lander-detachment`, `-mars-descent`, `-mars-landing`, `-mars-surface`, `-mars-rover`,
`-mars-orbit`; the pad clips through the look's rules as the Proton's (`proton-*`).

**What happened** (from recall, not checked tonight: Wikipedia's Mars 2, Mars 3, PrOP-M): May 1971, two Protons with the
Block D; Mars 2's lander crashed on 27 November 1971 (the first object on Mars), Mars 3's landed on 2 December, opened
its petals and sent for about 20 seconds, then fell silent; neither PrOP-M rover (a small box that walked on two skis
at the end of a 15 m tether) was ever used. Both orbiters worked for months.

## Steps (defaults, to review)

4-6. Luna 15's ascent, deployment and TPI with the M-71 on the Block D (zond5_flight.PAYLOAD_BUILD).
7. **Earth departure** (planets.py's): off the Block D, the panels opening.
8-9. **Transit, approach:** Ranger's coast; Mars ahead.
10. **Lander detachment** (planets.py's separation, Viking's timings): the capsule let go, its de-orbit burn.
11. **Descent** (planets.py's, over Mars): the capsule under its parachute in the butterscotch sky. Glitch: it swings
    hard. Failure: it falls away.
12. **Landing** (planets.py's, on Mars): the station under its canopy, the canopy let go (2.67 s) in every variant.
    Success: it settles (3.2 s). Glitch: down hard (2.8 s), it rocks. Failure: it hits (3.3 s) and rolls over.
13. **Surface:** the petals open (0.4 s), the antennas swing up (1.7 s). Glitch: one stops half way. Failure: they
    never move (Mars 3's 20 seconds).
14. **Rover:** the arm sets the PrOP-M down (0.3 s), it hitches itself along on its skis (1.9 s), its tether
    trailing. Glitch: its skis work but it sits stuck. Failure: it stops.
15. **Orbit** (planets.py's): the orbiter over Mars.

## As built (2026-11-29 night)

`mars2.py` (the orbiter, the capsule, the station with the PrOP-M), `planets.py`'s `build_separation` (moved from Viking's),
the descent's `world` and `fork`, `mars2_space.py` (+ `mt2_*.py`). The drawn sidecars kept.

**With the user's Proton-K model (2026-12-04):** its stages, Block D and adapter replace ours in every clip that shows the Proton (`craft_models.proton_k`, `LW_PROTON_MODEL=` for ours), turned a quarter so its fairings' halves part sideways, as ours did; `proton.py` takes its stations (the spacecraft's plane 47.97). The flames sit on its exits: the six RD-253s, the second stage's four engines' plane, the RD-58 deep in stage 3's adapter. The Proton pad clips show its planetary fairing (no payload on the pad). The craft keeps our fairing's halves, on the model's adapter: it is wider than the model's fairing, and its panels poke through ours as before (for its own model project). Stage 3 no longer tumbles until the Block D is out of the adapter.
