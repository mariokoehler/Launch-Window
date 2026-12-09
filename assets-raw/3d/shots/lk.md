# The LK's uncrewed Earth-orbit test (#105; Kosmos 379's T2K)

Scripts: `lk.py` (the lander), `r7.py`'s "lk" upper (the Soyuz-L: the R-7 with the Block I, the LK under the Molniya's
fairing), the pad and ascent through `lkp_*.py` (sputnik_*.py's clips), the rest `lk_space.py` (`lks_*.py`). Built:
`lk-launch-preparations`, `-countdown`, `-launch`, `-ascent`, `-insertion`, `-deployment`, `-earth-orbit`,
`-engine-test`, `-staging`, `-high-orbit`; the crewed test with the LOK (#106, `lk_crew.py`, `lkc_*.py`):
`soyuz-lok-insertion-lk`, `-blok-d-deployment-lk`, `-earth-orbit-lk`, `-transfer-to-lk`, `-docking-lk`, `-transfer-from-lk`,
`-undocking-lk`, `lk-engine-test-undock`, `lk-engine-test-check`, `lk-staging-check`.

**Decided alone** *(unconfirmed)*:
1. **The LK** (design.md §1.1; the user's art): the landing unit a braced frame with tanks, no legs (as the T2K flew);
   the Blok E (one main nozzle, the backup's two either side); the cabin a squashed sphere 2.3 m across, its window,
   hatch, Kontakt's plate on top, thruster pods on short booms (kept inside the fairing's 2.7 m).
2. **The insertion:** the Block I's last burn with the LK on it, the fairing gone (1.6 to 2.4 s; glitch cut at 1.95 and
   relit at 2.7; failure: the relight sputters, a burst at 3.27).
3. **The engine test:** the Blok E's three nozzles light at 0.8 s, the backup's two shut down at 1.4, the main burns to
   3.4 and the lander climbs; glitch: the main sputters (0.95) while the backup carries it, steady from 1.6; failure:
   both go out at 1.6. (The 2D clip's sputter began at the light, 0.8, before the fork: here at 0.95.)
4. **The staging:** the ascent stage climbs off the landing unit at 0.8 s, the camera drawing back to keep both; glitch:
   it sputters and climbs off at 1.6; failure: they don't part, the stack tumbles, the engine stops at 2.8.
5. **The high orbit:** the ascent stage alone far out (9,000 km drawn; Kosmos 379 reached about 14,000 km).
6. **The crewed test** (a rehearsal never flown): the LOK docked nose first on the LK's Kontakt plate, upside down above it
   as on the N1; insertion and deployment as the LK's (a Block I standing in for the stage under them: R7-Molniya's model,
   as the LK's, since 2026-12-09; ours before). The crossings:
   the cosmonaut already out, drifting slowly along the outside, 3.2 m off the pair's axis, from the LOK's end to the LK's
   (right to left; back, left to right), never reaching a hatch: the viewer fills in the rest (the user, 2026-12-09: it
   popped out of one hull and through the other); on a tether, no hatch sound (glitch: it tumbles at 2.2, steadies, and
   drifts on, late; failure: its visor fogs, 3.0, and it drifts back). The first engine test opens docked: the LOK
   backs off (0.3 s), the LK drops back from the plate (0.35 m/s) and turns 65 deg away about its middle (0.4 to 1.4 s),
   so its burn carries it off sideways, clear of the LOK (it burned up through it; the user, 2026-12-09); the camera
   follows. The Blok E lights all three nozzles (1.0), the backup's shut down (2.3), the main burns to 4.4
   (glitch: it sputters at 2.15, the backup carrying it; failure: both out at 2.7). The check burn: the main alone (0.8
   to 2.2). The docking: Gemini's, the LOK the chaser, the ascent stage's plate the target. The undocking: the latches at
   0.8 (glitch: a second try at 2.2; failure: they hold, and the pair starts to turn).

## On the Moon (#149, #154)

The LK's and the LK-700's powered descent, landing, flag, samples and liftoff, and the LK-700's moonwalk and lunar ascent
(`lander_moon.py`, `lm_<kind>_*.py`, `LW_LANDER`) are da_moon.py's stories (the direct-ascent Gemini's) and apollo_moon.py's
moonwalk and samples with these landers (the same drawn timings). The LK's Blok E both lands and lifts off, leaving the
landing unit; the LK-700's return stage and capsule lift off its landing stage. The LK's tests and the crossings in lunar orbit (#148;
`lk_moon_orbit.py`, `lkm_*.py`) are lk_crew.py's and lk_space.py's with the Moon below; the release (the LOK letting the LK
go for its landing) is the undocking's story with the whole LK, its legs out. Not yet: The LK-700's way home after the ascent (`-tei-asc`, `-tec-asc`;
`st_lk700_*_asc.py`, `LW_SOYUZ_ASC`) is soyuz_trip.py's with the landing stage left on the Moon, the return stage's
engine burning; its reentry preparations (`lk7_prep_asc.py`) soyuz_space.py's, the same.

The N1 flight's LOK and LK (#148): the deployment and Earth orbit (`n1_*.py`) are the crewed LK test's pictures (the pair docked
as on the N1) under the "-n1" names; the coast, braking burn and lunar orbit (`st_n1_*.py`, soyuz_trip.py's "lok-n1") fly
lk_crew.py's pair, the LOK's engine leading in the braking (it rides upside down at the pair's far end) *(the N1's Blok G and
D, which did the injection and the braking, not drawn)*. Not yet: the injection itself (`-tli-n1`).

**With the user's L3 model (2026-12-06):** `craft_models.lk_model`, `.lok_model`, `.lk_upper` and `.lk_blocki` replace ours
(`LW_L3_MODEL=` for ours; it needs the R7-Molniya model on).
- The LK: the landing unit under `lk-lpu`, the Block E and the cabin under `lk-asc` (`lk.H_LPU` the model's separation
  plane, 0.78 m), turned 70 deg so its hatch is where ours was; the T2K hides the legs, braces, dishes and ladder, the
  lunar LK shows them at their deployed angles (`lw_deploy_deg`, recorded by the cache from the model's own poses). Our
  nozzles (the flames) on the model's main and backup exits, `lk-hatch` on its hatch. On the Moon the foot is found from
  the meshes (lander_moon's `_foot`): the pads 1.05 m below the landing unit.
- The LOK: the power and propulsion module (with the EVA boom and the antenna out) under `-sm`, the descent and orbital
  modules under `-dm`, `-om` (moved onto the model's), the probe extended, the SKG3 out; `-engine` on the main exits;
  `-om-hatchpt` the side hatch's opening (the spacewalks and crossings leave from it; the hatch opens as the 7K-OK's).
- Docked (lk_crew's pair): the Kontakt plate's top 4.15 m above the LK's base, the probe's tip 6 cm into it.
- The Soyuz-L: R7-Molniya's core, blocks and Block I, the Soyuz-L's adapter and fairing; the LK on the adapter. Its own
  deployment (lk_space's Block I) keeps the Block I and the adapter, the aft segments long gone.
- Not used: the RCS and turbine exits; the LK's fairing never opens in a clip. *(The spacewalk's handrail path is still
  ours, round the orbital module's middle.)*
