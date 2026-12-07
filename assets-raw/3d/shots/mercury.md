# Shot list: Mercury (written and built 2026-11-30 night, defaults chosen alone)

Missions: `mercury-uncrewed-suborbital`, `-suborbital`, `-uncrewed-orbital`, `-orbital`, `-orbital-duration-1`, `-joint-orbital`
(program `mercury`). Clips: the pad's, the ascent and the deployment twice over: `mercury-*` with the Mercury-Redstone (the game's
own names; its suborbital flights) and `mercury-atlas-*` with the Mercury-Atlas (the look's rules give them to the flights with
an orbital flight later in their plan); then `mercury-suborbital-flight`, `-retrofire-hop`, `-retrofire`, `-deorbit-burn`,
`-reentry-trim`, `-reentry-preparations`, `-retrofire-jettison`, `-earth-orbit`, `-duration`, `-rendezvous`, `-reentry`,
`-descent-and-splashdown`.

**What happened** (from recall, not checked tonight: Wikipedia's Project Mercury, Mercury-Redstone, Mercury-Atlas): the
Redstone flew the suborbital hops (Shepard, 5 May 1961; Grissom, whose capsule sank after its hatch blew), the Atlas the
orbital flights (Glenn, 20 February 1962, to Cooper's 34 hours in May 1963). The escape tower was jettisoned in the climb; in
orbit the capsule flew heat shield forward; three retrorockets on a pack strapped over the heat shield slowed it, the pack
was then dropped; it came down under a ring-sail parachute, its landing bag let down beneath it, into the sea. Mercury never
flew a rendezvous (the joint flight is the game's).

## Steps (defaults, to review)

1-3. **Pad:** the Atlas pad's clips with the Mercury-Redstone (`atlas.py`'s "redstone" kind: white, four fins, its oxygen
   tank frosting) or the Mercury-Atlas ("mercury" kind), the capsule and its red escape tower on top; LC-12's pad stands in
   for LC-5 and LC-14.
4. **Ascent:** Ranger's; the escape tower's rocket pulls it away at the staging cue (2.9 s).
5. **Deployment:** Ranger's: the booster falls back, the capsule goes on.
6. **Suborbital flight:** on its arc over the Earth, heat shield leading, a thruster puff (1.2 s). Glitch: it drifts and the
   thrusters bring it back. Failure: it tumbles.
7. **Retrofire (the hop's and the orbit's):** pitched up 34 degrees, the three retrorockets firing in turn (1.0, 1.3, 1.6 s).
   Glitch: one lights late and burns long, pushing it off line. Failure: all three cut out at 2.6 s.
8. **De-orbit burn** (the joint flight's): turned to the retro attitude by its thrusters, then the retros.
9. **Re-entry trim, preparations:** the attitude held (pitching down into it), thrusters puffing. Glitch: a drift.
   Failure: a tumble.
10. **Retropack jettison:** let go at 1.0 s. Glitch: it hangs on until 2.8 s. Failure: it stays on.
11. **Earth orbit:** over the Earth. Glitch: a drift. Failure: a tumble, then a retrorocket fires on its own (4.43 s).
12. **Duration:** a long day in orbit. Glitch: the power sags (the light dims and comes back). Failure: the cabin vents gas.
13. **Rendezvous** (the game's): a second capsule closing on the first, braking. Glitch: it stops short. Failure: it drifts
    past.
14. **Re-entry:** Biosatellite's (`biosat_return`), the capsule heat shield first, glowing.
15. **Descent and splashdown:** the Soyuz's (`soyuz_return`), the capsule under the orange-and-white main, its landing bag let
    down.

## As built (2026-11-30 night)

`mercury.py`, `atlas.py`'s "mercury" and "redstone" kinds (and `engine_exits` for one engine), `atlas_pad.py`'s Redstone shots,
`atlas_fx.py`'s break-up knowing the capsule, `mr_*.py`/`ma_*.py` (the pads), `mercury_space.py` (+ `mq_*.py`, `mqa_*.py`),
the look's rules (`later: orbital-flight`). The drawn sidecars kept (the re-entry's and splashdown's their builders' own).

**With the user's Mercury-Redstone model (2026-12-05):** the MR-3 and the Mercury capsule replace ours everywhere
(`LW_MERCURY_MODEL=` brings ours back; `craft_models.mercury_capsule` behind `mercury.build`, `mercury_redstone` behind
`atlas.py`'s "redstone" kind). The capsule keeps our part names, so every clip works unchanged: the tower jettisons on
its own jettison motor's three nozzles, the retros fire from the retropack's exits and the pack drops away, the heat
shield drops on landing and the model's driver lets the landing bag out under it. The main is the model's own ring-sail
(`recovery.model_canopy`), the antenna canister and packed main leaving when it comes out. The capsule's variant:
Freedom 7 (portholes, the beryllium shield) on the Redstone's clips and those only suborbital flights reach (the
flight, the hop, the trim), and on the shared retro jettison, re-entry and splashdown; the Atlas flights' (the window,
the ablative shield) on the Mercury-Atlas pad clips and the clips only orbital flights reach (`mercury_space.ATLAS_CLIPS`,
by the missions' step order). To review: Freedom 7's FREEDOM 7 lettering also flies the retro jettison, re-entry and
splashdown of orbital flights (the model has no Friendship 7 texture); the main's ring-sail is a gathered bag while it
streams (the model has no streaming shape).

**With the user's Mercury-Atlas model (2026-12-05):** the Atlas LV-3B as MA-6 flew it, with its capsule adapter, replaces
our Atlas in the Mercury-Atlas clips (the pad, countdown, launch, ascent and deployment; `LW_MERCURY_ATLAS_MODEL=` brings
ours back; `craft_models.mercury_atlas` behind `atlas.py`'s "mercury" kind). Its parts hang flat under our empties, the
booster section under `-boosters` so the staging drops it; our engines' anchors sit on the model's exits; its LOX frost
is keyed as the Atlas-Agena's. The capsule sits on the model's clamp ring, turned -101 degrees as the model's spec says.
The model's MA-6 serial (109D) and lettering show on every flight.

LC-26 (2026-12-06): the Mercury-Redstone's pad clips stand on the user's LC-26 (lc26.py, lc26_model.py) in place of
lc12's stand-in, the gantry parked on the stand-in's tower side; the shots drop to the lower table, the tail shot seen
from the other side (the deluge block stood in front of it). At lift-off the cable mast and the capsule mast fall
away and the tail coupling drops.

## Retro attitude and the rendezvous, 2026-12-07

- Retro attitude (user's review: the capsule points up in the orbital retrofires too): left as it is. Every Mercury
  flight, the suborbital hops as well as the orbital ones, fired its retros at -34 degrees pitch: the heat shield forward
  and tilted 34 degrees up, the small end down (design.md 1.1; MR-4's pilot-performance report, MA-6's flight
  reports). Retrograde in orbit is level, but the capsule was pitched so the retros' push also pointed down, out of
  orbit; the clips' `RETRO_M` is that attitude, shared by the hop, the retrofire, the de-orbit burn, the trim, the
  re-entry preparations and the jettison. Kept as history (user, 2026-12-07).
- Rendezvous (user: the second capsule came in fast and braked hard): it drifts in at 2.4 m/s from the frame's edge
  (`RV_V0`, `RV_GAP0` 16.5 m), its braking from the first puff (1.6 s) a long ease-out (speed falling as (1-u)^2) to a
  stop 8 m off at about 7.4 s, trim puffs at 3.4, 4.6 and 5.8 s. The clip is longer (`RV_D`: 8 s, the failure 7 s;
  the 3D sidecars rewritten, the drawn reveals and cues kept). Glitch: from the fork (2.1 s) the burn ends short, it
  stops 10 m off (`RV_GLITCH_STOP`). Failure: a jet sticks on, it speeds up to 4.5 m/s past the first and away.
