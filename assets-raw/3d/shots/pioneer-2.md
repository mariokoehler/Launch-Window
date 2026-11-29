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
5. **Deployment:** the Able pulls away from the Thor; the fairing opens. Glitch: a half hangs on (2.3 s).
   Failure: the Thor, tailing off, catches the Able.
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
