# Voskhod (#79-88)

The Vostok's clips with the Voskhod in its place (`LW_VOSKHOD`, set by `scripts/vh_*.py`): `vostok_ship.py` adds the
backup solid retrorocket on the sphere's crown (and, for Voskhod 2's spacewalk, Volga, the inflatable airlock over the
hatch); `r7.py`'s "voskhod" upper puts it on the Molniya's Block I under a fairing over the whole ship (the Voskhod
rocket, 11A57). `vostok_flight.py` and `vostok_extra.py` name their clips `voskhod-*`. Built: the pad clips, ascent,
deployment, earth orbit, suborbital flight, duration, rendezvous, reentry preparations and trim, retrofire, retro
shutdown, modules separation, reentry, descent, landing and recovery; the spacewalk (`voskhod_eva.py`, `vhe_*.py`):
`voskhod-eva-out`, `-eva-film`, `-eva-in`.

**Decided alone** *(unconfirmed)*:
1. **The backup retro lets go at the modules' separation** (0.6 s, every variant, a puff and the decoupler; before the
   instrument module at 1.3), drifting off the sphere's crown, and is gone after (the user, 2026-12-09: it vanished at
   the cut; it sat over the parachutes' hatch, so it had to go before the descent; its real fate unconfirmed).
2. **The descent ends in the air** (the Vostok's, with no hatch blown: the crew stayed aboard): the landing is its own clip.
   Its failure (the main fails) still hits the ground, as the Vostok's.
3. **The landing and recovery** (`vostok_flight.build_soft`, the drawn reveals 1.2 / 1.8 / 1.8): under the full main,
   the braking rocket in the lines fires at 1.0 s and it settles at 1.1; the recovery helicopter (Gemini's) comes in at
   2.4; down, the main collapses and lies over downwind on the ground, its lines slack from the sphere (the user,
   2026-12-09: it stood upright; Soyuz's and the LK-700's landings share it). Glitch: a gust swings it (0.75), the rocket fires high (0.8), it lands hard (1.1) and tips onto its side.
   Failure: the main tears loose (0.8), it falls and hits (1.05): dust, and it lies dented, no fire.
4. **The spacewalk** (Gemini's suited figure; Volga a white fabric cylinder 1.2 m across, 2.3 m long, over the hatch,
   its lid hinged): out of the mouth (1.0 s) and away on the tether to where it floats; glitch: it tumbles at the line's
   end (2.4) and steadies itself on it (3.0); failure: the same, its visor fogs (3.0) and it is hauled back in. Filming:
   the camera up twice; glitch: the stiff suit's hand slips (1.15), one picture at 2.2; failure: no pictures. In: feet
   first (1.4); glitch (what happened to Leonov): stuck half in, the suit bled down (2.1), out, turned over, in head
   first, the lid shut at 4.6; failure: the same with the visor fogged, in at 5.8. The cine camera on the airlock is left
   out (as in the 2D clips).

**With the user's Voskhod (2026-12-06):** `craft_models.voskhod` (the ship, from vostok_ship.build with `LW_VOSKHOD`) and
`craft_models.voskhod_upper` (r7.py's "voskhod" upper) replace ours (`LW_VOSKHOD_MODEL=` for ours; it needs the R7-Molniya
model on).
- The rocket is R7-Molniya's core, blocks and Block I (its aft segments hidden in the deployment, long gone by then), the
  Voskhod's adapter on the Block I (it stays there) and its fairing (removed with ours in the deployment). The ship's
  separation plane sits on the adapter (`r7.VOSTOK_AT` 35.98), its front (Volga, hatch No. 3) toward the blister.
- The voskhod clips (`LW_VOSKHOD` "1") fly Voskhod 1 (3KV: Vostok's entry hatch, no Volga, a fairing without the
  blister); the spacewalk's ("airlock") Voskhod 2 (3KD) with Volga deployed and its camera swung out, our airlock empty
  moved onto it (its mouth on the top ring) and Volga's own outer hatch opening (`voskhod_lid`). *(Which variant the
  plain voskhod clips show is an assumption: as before, without the airlock.)*
- The instrument module's clamps follow our straps (`_drive_clamp`, as the Vostok's); the backup retro rides our
  `-backup` (`vostok-sphere-backup-model`, hidden from the separation on, as ours); the TDU's flame from the model's exit.
- The sphere chars through the re-entry (0 to 1 by 70 %) and stays charred for the descent and landing
  (`voskhod_char`, the model's `char` and its drivers).
- Not used: the soft-landing pack and its motors, the attitude jets' and backup retro's exits.
