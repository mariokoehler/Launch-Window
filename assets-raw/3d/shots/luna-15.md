# Shot list: Luna 15 (written and built 2026-11-29 night, defaults chosen alone)

Missions: `luna-15-sample-return`. Clips: `luna-15-ascent`, `-deployment`, `-tpi`, `-trans-lunar-coast`,
`-lunar-approach`, `luna-landing-sampler`, `luna-sampler`, `luna-liftoff`, `luna-15-trans-earth-coast`,
`-earth-approach`, `-descent-and-landing`; the pad clips through the look's rules as `proton-launch-preparations`,
`-countdown`, `-launch` (the Proton under a plain fairing).

**What happened** (from recall, not checked tonight: Wikipedia's Luna 15, Luna 16): Luna 15, July 1969, the
first Ye-8-5 sample-return lander, launched three days before Apollo 11; in lunar orbit while Apollo 11 was
on the surface, it came down on 21 July and crashed into a mountainside in Mare Crisium. Luna 16 (1970)
did it all: landed, drilled, lifted its sample off and brought the capsule down in Kazakhstan.

## Steps (defaults, to review)

1-3. **Pad:** Zond 5's Proton pad clips with a plain fairing.
4. **Ascent:** Zond 5's (its own timing, as Zond's).
5-6. **Deployment, TPI:** in parking orbit, the Block D with the lander parts from the third stage (the
   fairing off at 1.0 s; parting at 1.8 s, the glitch's late, the failure's never); its burn; the lander
   let go.
7-8. **Coast, approach:** Ranger's clips with the Ye-8-5.
9. **Landing:** down on the main engine into a level crater floor. Glitch: the thrust falters and it lands
   hard, bouncing a little and settling askew. Failure: the engine cuts at 1.7 s and it crashes (Luna 15).
10. **Sampling:** the arm swings down, the drill stands on the ground and turns, dust spitting; the arm
    lifts the core up over the capsule. Glitch: the drill jams and frees itself. Failure: everything stops.
11. **Liftoff:** the ascent stage climbs off the descent stage. Glitch: it lights a second late. Failure: it
    bursts.
12-13. **Coast home, Earth approach:** the ascent stage with the capsule; the capsule let go, the Earth
    growing. Glitch: a correction. Failure: too shallow, the Earth slides away.
14. **Descent:** the capsule under a cloth parachute over the steppe. Glitch: the canopy half filled, a hard
    landing. Failure: it streams and never fills.

## As built (2026-11-29 night)

`ye8.py`, `proton.py`'s `LW_PROTON` (a plain fairing), `protonluna_prep`, `_countdown`, `_launch`,
`luna15_space.py` (+ `l15_*.py`). The drawn sidecars kept (the ascent's Zond 5's own, the deployment's with
its separation cues).

**With the user's Proton-K model (2026-12-04):** its stages, Block D and adapter replace ours in every clip that shows the Proton (`craft_models.proton_k`, `LW_PROTON_MODEL=` for ours), turned a quarter so its fairings' halves part sideways, as ours did; `proton.py` takes its stations (the spacecraft's plane 47.97). The flames sit on its exits: the six RD-253s, the second stage's four engines' plane, the RD-58 deep in stage 3's adapter. The Proton pad clips show its planetary fairing (no payload on the pad). The lander keeps our fairing's halves, on the model's adapter: its footpads (r 2.28 m) are wider than the model's fairing. They poke out of our halves too, as they did before; the Luna-15 model project settles how the real craft fitted. Stage 3 no longer tumbles until the Block D is out of the adapter (2.1 s after parting).
