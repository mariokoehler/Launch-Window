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

**With the user's Mars 2 model (2026-12-05):** the M-71 replaces ours in every clip (`LW_MARS2_MODEL=` for ours; only with
the Proton-K's model): `craft_models.mars2`, its descent module `m2-cap`.
- On the Block D in the Proton-K model's planetary fairing (5.7 cm to spare), its adapter staying on the ring; the
  departure unfolds it in the model's order (the panels off the radiators, then the radiators out).
- The lander detachment: the descent module with its joint frame and transfer motor.
- The descent: the module alone, apex (the aeroshell) down, under its own 13 m main chute (the drogue gone), seen from
  below so the canopy fits (`DS_LOOK`).
- The landing: the station alone in its red СССР cover, without our canopy (it fell free of the container).
- The surface: the cover thrown off over the side first (0-0.45 s, every variant), then the petals and the antennas as
  before.
- The rover: the station turned so its arm faces the camera, open, its cover beside it; the arm lowers PrOP-M (0.3-1.6 s),
  it walks off on its cranks and skis (0.15 m/s from 1.9 s), its tether paying out. Glitch: the cranks turn on but it
  stays put. Failure: it stops.
- Not used: the drogue, the aeroshell shed and the soft-landing motor (the model's `poses.STAGES`), the dish's ±10 deg.

## Earth departure, 2026-12-07

- The departure continues from the TPI, which already parts the probe from its stage: the probe alone, its own model, drifting off over the Earth. The clip no longer draws planets.upper_stage (the old stand-in stage) or a second separation (planets.build_departure; `stage` is ignored now). The drawn timings and cues are kept.
- It flies as the TPI left it, already deployed: the puff trims it, a pyro fires (the cues' `deploy`), and it turns about 25 deg to its cruise attitude (2.2 s; the glitch's latch fires again and it turns late, 3.1 s; the failure's turn sticks part way and it starts to tumble, silent at 5.5 s).

**The ground, the descent and the landing (2026-12-07, user):** the station floated about 25 cm over the ground in
the landing, surface and rover clips, and the landing's station came down with nothing holding it.
- The ground (planets.venus_ground, shared with Viking and the Veneras) sat 0.25 m low; it is at z 0 now, level within
  3 m of the landing spot (`GROUND_FLAT_R`), and every stone is bedded in it at its own spot. The station's foot is on
  it in the surface and the rover (z 0, where the petals' tips and PrOP-M's skis are modelled to touch).
- The descent: the aeroshell falls away at 4.0 s (`DS_SHED`, every variant) under the open main chute (Mars 3's order,
  `design.md` §1.1), in the world from the shed on (keeping the module's own fall in the failure, not swinging with the
  glitch's sway). From the shed the model's own station shows, hanging absorber-down under the container with
  its straps on (the model turned it over the same day, below).
- The landing (`build_landing_model`, Perminov's order): the station under the ring (the parachute-instrument module)
  and the main chute; the ring's three soft-landing motors lit (1.3 s), braking to 0.5 m/s by the fork (2.3 s); the
  station let go about a metre up at the drawn "deploy" cue (2.667 s, a puff at the ring), dropping onto its foam
  (3.2 s), the ring drawn up and off by its motors with the chute still on it, burning to the end. Glitch: the motors
  quit at the fork and light again at the release to draw the ring off; a hard landing (2.85 s), it bounces and rocks.
  Failure: they sputter out, the release puffs but the ring hangs on; it hits (3.05 s) and tips over (65 degrees,
  `LDM_ROLL`), the chute drifting off. The drawn timing is kept (6.0 s, the cues unchanged).
- The "Not used" above: the aeroshell shed and the soft-landing motors are used now; the drogue still isn't.
- The station turned over in the model (user, 2026-12-07; models repo Mars-2 578b8bd): it sat cover toward the cone's
  apex, so it would have landed on its cover. Perminov's order (the module and its engines over the station, the foam
  on its lower part taking the impact) puts its absorber toward the apex; the container moved 11 cm down to make room,
  its straps now running over the absorber. The landing's ring sits at the model's seat (`LDM_RING_UP` 0.57, was
  1.05), and the straps are hidden at the release (`LDM_SEP`, the ribbons cut).
