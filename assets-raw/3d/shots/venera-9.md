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

**With the user's Proton-K model (2026-12-04):** its stages, Block D and adapter replace ours in every clip that shows the Proton (`craft_models.proton_k`, `LW_PROTON_MODEL=` for ours), turned a quarter so its fairings' halves part sideways, as ours did; `proton.py` takes its stations (the spacecraft's plane 47.97). The flames sit on its exits: the six RD-253s, the second stage's four engines' plane, the RD-58 deep in stage 3's adapter. The Proton pad clips show its planetary fairing (no payload on the pad). The Venera flies under its planetary fairing (0.36 m to spare).

**With the user's Venera 9 model (2026-12-05):** the 4V-1 replaces ours in every clip (`LW_VENERA9_MODEL=` for ours;
only with the Proton-K's model): `craft_models.venera9`, its descent vehicle `vn-lander`.
- On the Block D: turned with the Proton-K model, its adapter staying on the ring; in the planetary fairing, the wings
  folded twice (the panels onto their frames, the frames round the bus), the magnetometer boom on the left panel.
- The deployment and the earth departure: the panels unfold first, then the frames swing out, then the boom.
- The probe release: the four straps swing open (0.4-0.65 s, alike in every variant), then the descent vehicle leaves
  as before; in the failure it stays put with the straps open. The flyby and the orbit: the bus alone, the straps open.
- The entry: the descent vehicle alone, the lower half (the heat shield) leading, its cooling line gone.
- The descent: the lander alone on its disc brake (the lid gone with the mains, the chutes cut), its covers on.
- The landing: the same lander. Success and glitch: the -Y camera's cover pops off and lands beside it, and the
  densitometer swings down to the ground (3.4 s, the glitch's 4.3 s, after its rocking). Failure: it rolls over, nothing.
- Not used: the parachute sequence (pilot, two braking chutes, three mains, the shell's halves parting: the model has
  them all, `poses.STAGES`), the dish's ±15 deg, the tilt on the slope.

## Earth departure, 2026-12-07

- The departure continues from the TPI, which already parts the probe from its stage: the probe alone, its own model, drifting off over the Earth. The clip no longer draws planets.upper_stage (the old stand-in stage) or a second separation (planets.build_departure; `stage` is ignored now). The drawn timings and cues are kept.
- It flies as the TPI left it, already deployed: the puff trims it, a pyro fires (the cues' `deploy`), and it turns about 25 deg to its cruise attitude (2.2 s; the glitch's latch fires again and it turns late, 3.1 s; the failure's turn sticks part way and it starts to tumble, silent at 5.5 s).

The ground (2026-12-07): the shared Venus and Mars ground (planets.venus_ground) is at z 0 now, level round the
landing spot, its stones bedded in it (it sat 0.25 m low, and the lander and stones floated over it). The lander's
ring stands on it (rest 0, as before); the camera cover lands leaning, one edge in the ground. The failure (user,
2026-12-07) tips over the ring's rim (`build_venus_landing(tip="rim")`, planets._tip_over), accelerating over in 0.9 s
with a small bounce, and stops where its meshes first touch the ground: it lies on the ring and the drag disc's edge.
It used to roll 95 degrees about the foot's centre and sink half into the ground.
