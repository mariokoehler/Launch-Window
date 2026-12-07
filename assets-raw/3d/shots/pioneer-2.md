# Shot list: Pioneer 2 (written and built 2026-11-29 night, defaults chosen alone)

Missions: `pioneer-2-orbit`. Clips: `pioneer-2-ascent`, `-deployment`, `-tpi`, `-trans-lunar-coast`,
`-lunar-approach`, `-lunar-orbit`; the pad clips through the look's rules as `thor-able-launch-preparations`,
`-countdown`, `-launch`.

**What happened** (Wikipedia's Pioneer 2, Thor-Able; checks marked): launched 8 November 1958 from LC-17A
at Cape Canaveral on a Thor-Able I, meant for lunar orbit; the third stage didn't ignite, and the probe
fell back after reaching about 1,550 km, re-entering over Africa 45 minutes after launch. The Able probe:
a short cylinder between two squat cones, 74 cm across, spin-stabilized, a solid retro motor for braking
into lunar orbit and eight small verniers; striped for its temperature *(check)*. Its launch was in the
early morning (before dawn): shown by day, per the rule.

## Steps

1-3. **Pad:** Biosatellite's clips (`biosat_pad.py`) with the Thor-Able at LC-17: the Thor's oxygen tank
   frosting, the vent, the leak, the hold, the pad fire; one main engine and two verniers at liftoff.
4. **Ascent:** the long-lens climb; high up the Thor drops away (2.9 s) and the Able lights (3.15 s).
   Glitch: the Able drifts off its line and comes back. Failure: it breaks apart (3.4 s).
5. **Deployment:** the Able pulls away from the Thor; the fairing opens. Glitch: the stages part late (2.3 s).
   Failure: they never part (user, 2026-11-29: failures may be anti-climactic).
6. **TPI:** the third stage spinning with the probe on it, its burn, then the probe let go. Glitch: a
   short burn. Failure: it never lights (Pioneer 2's own end).
7-8. **Coast, approach:** Ranger's clips with the Able probe, the cameras nearer.
9. **Lunar orbit:** over the Moon, the probe spinning, the ground turning below. Glitch: a wobble (safe
   mode), settling. Failure: the spin goes to a tumble and it drifts into the Moon's shadow (data lost).

## Decided

The defaults above (chosen alone, 2026-11-29; to review).

## As built (2026-11-29 night)

- Scripts: `able_probe.py`, `delta.py`'s "thor-able" kind (`LW_DELTA`; the Delta's default unchanged,
  checked object by object), `thorable_prep`, `_countdown`, `_launch` (`biosat_pad.py` with the prefix
  `thor-able`), `pioneer2_space.py` (+ `pioneer2_ascent`, `_deploy`, `_tpi`, `_coast`, `_approach`,
  `_orbit`); `ranger_space.py`'s `VIEW` brings its coast's and approach's cameras nearer a small probe.
- The drawn sidecars kept as they are; the launch takes the game's generic one.

## With the user's Thor-Able model (2026-12-03, defaults chosen alone)

The model's staging order (design.md §1.1, "How the Thor-Able staged"), its blast band the detail to show:
- **Deployment:** the camera opens close on the joint between the stages. 1.0 s (the drawn first decoupler cue): the
  band's two bolts fire and its halves fly off, one up and one down the frame, tumbling once clear. 1.5 s: the Able
  lights on the Thor (in every variant: they match until 1.8 s), its exhaust a ring of flame out of the gap the band
  covered (its own flame can't show in the Thor's top: the flame's glow is wider than the bore, and showed through the
  Thor's skin). 1.8 s: the stages part (the glitch 2.3 s, so it burns on the Thor longer), the Able's flame growing with
  the gap as the ring fades, and the camera pulls back to the old view (from 1.7 s in every variant); 1.2 s after the
  parting the fairing's halves are pushed off (a decoupler cue added) and the Able pulls away from them; the probe's
  antenna then telescopes out. The failure's four bolts never fire: its Able shuts down still on the Thor at 2.3 s (the
  reveal). Before, the fairing opened at 1.0 s.
- **Ascent:** the band off at 2.9 s (the decoupler cue, as the Thor's engine stops), the Able lit at 3.15 s with its
  exhaust out of the gap, the stages part at 3.3 s (were 2.9 s), its flame growing with the gap; the Thor drops straight
  for 0.35 s before it tumbles (the Able's engine sits 0.23 m inside it), the glitch's drift from 3.4 s. The band is
  small at this distance.
- **TPI:** the model's X-248 (its struts go with the Able); **pad:** the model, its oxygen tank frosting forward *(check:
  the Delta G model's tank, from this Thor's aft ring)*, turned so its umbilical plate is on the mast's side (the plate at 352°, the mast at 25°).

**With the user's Pioneer 2 model (2026-12-04):** the probe and its vernier cluster replace ours in every clip that shows the probe (`craft_models.pioneer2` through `able_probe.build`, `LW_PIONEER2_MODEL=` for ours), its root at the attach plane as ours; the cluster stays on (no clip jettisons it). The ascent doesn't show the probe and is unchanged.

**The deployment as the second and third stages parting (user, 2026-12-07):** the ascent already ends on the Thor and the
Able parting, and the deployment showed the same parting again. Now (`pioneer2_space.build_deploy`, Pioneer 6's Delta E
too) it opens on the Able burning, the Thor gone: the fairing's halves thrown off at 1.0 s (the drawn decoupler cue), the
antenna out, the Able shut down at 1.35 s, the third stage and the probe spun up on its table (two spin-rocket puffs;
on Pioneer 6 the model's spin table turns with it), and at the parting (1.8 s; the glitch 2.3 s) the two back straight
apart until 1 m clear (the X-248's nozzle sits in the Able's top, the struts round it) before the Able turns away. The
failure's bolts never fire. The camera is wide from above the sunlit side, so the TPI's close shot reads as a cut; the
blast band's close-up left with the old deployment. The extra fairing cue after the parting is gone from the sidecars.
**One spin (user, 2026-12-07):** the probe turns at `SPIN` (1.8 turns a second, Pioneer 1's) from the spin-up through
the TPI, the coast and approach (`ranger_space.SPIN`) and lunar orbit (was 2.0 in the TPI, none in the coast and
approach, 1.2 in orbit). Pioneer 6 keeps 0.6, its sun measurements' rate, in its deployment and TPI.
