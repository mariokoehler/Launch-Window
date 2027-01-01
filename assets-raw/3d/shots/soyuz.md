# The Soyuz's Earth-orbit clips (#89-94, and the family's descent and landing)

`scripts/soyuz_space.py` (`LW_SOYUZ`: "l1", the 7K-L1 without its orbital module; "ok" for the 7K-OK later), entry
scripts `sz_*.py`. Built: `soyuz-l1-deployment`, `-suborbital-flight`, `-earth-orbit`, `-duration-level-i`,
`-reentry-preparations`, `-reentry-trim`, `-retrofire`, `-modules-separation`; `soyuz-descent`,
`soyuz-landing-and-recovery`. The 7K-LOK's (#95-103; `LW_SOYUZ=lok`, entry scripts `lok_*.py`): `soyuz-lok-deployment`,
`-blok-d-deployment`, `-suborbital-flight`, `-earth-orbit`, `-duration-level-i`, `-reentry-preparations`, `-reentry-trim`,
`-retrofire`, `-deorbit-burn`, `-retrofire-jettison`, `-orbital-module-separation`, `-modules-separation`, `-joint`.
Then `soyuz-lok-rendezvous` and the spacewalk (`lok_eva.py`, `loke_*.py`): `soyuz-lok-eva-out`, `-eva-rail`, `-eva-photo`.
The LK: shots/lk.md.

**Decided alone** *(unconfirmed)*:
1. **The capsule clips** are Mercury's (mercury_space.py, the same drawn timings) with the Soyuz in its place; the
   retrofire is the main engine's one burn (1.0 to 4.4 s); glitch: it cuts out at 2.4 and relights at 2.9; failure: it
   cuts out at 2.6.
2. **The modules' separation, descent and soft landing** are the Vostok's and Voskhod's (vostok_flight.py, through
   `SEP_SHIP` and `lander`): the descent module pulls away from the service module (glitch: a cable holds them; failure:
   they stay together, as on Soyuz 5); the descent ends in the air; the soft landing fires the engines under the heat
   shield just before the touch (glitch: early, hard, tipped over; failure: the main torn loose).
3. **The deployment:** the L1 on Zond 5's Block D (the third stage hidden), the bolts at 1.0 s; glitch: a second try at
   2.3; failure: it never parts.
4. **The LOK** (`soyuz.py`'s "lok" kind; 10.06 m, 2.93 m across: design.md §1.1): the Soyuz's three modules, no wings
   (fuel cells), its own engine unit under the service module (1.9 m, its tanks' domes round it: a guess), Kontakt's
   probe on the orbital module's nose and a handrail over it.
5. **The LOK's launch:** Zond 5's Proton clips (`soyuz-l1-launch-preparations`, `-countdown`, `-launch`, `-ascent`),
   through the look's rules (the LOK hides under the same fairing; its ascent shows the L1 for a moment when the fairing
   goes, small and far). The LK's own launch keeps its rule ahead of them. Its deployment: the LOK on its Block D off the
   third stage (Zond 5's), then off the Block D (the L1's). Since 2027-01-01 only its Earth-orbit tests fly on the Proton;
   its Moon flights have the N1's clips (shots/n1.md).
6. **The LOK's jettisons:** the service module with its engine unit after the burn (1.0 s; glitch 2.8; failure: it holds),
   then the orbital module off the nose, drifting ahead (0.8 s; glitch 2.8; failure: it holds and the capsule rocks in
   the air); its deorbit burn turns it base first and burns from 2.2 s (glitch: a cut at 3.4, relit 3.9; failure: cut
   at 3.8). In the modules' separation the orbital module is already gone (the 2D clips let both go at once).
7. **The LOK's automatic rendezvous:** two LOKs nose to nose; the chaser brakes (1.4 s) and holds a few metres off;
   glitch: it drifts back and down (2.2) and a puff brings it back (3.0); failure: the puff sputters and it drifts on.
8. **The LOK's spacewalk:** voskhod_eva.py's figure by the hatch on the orbital module's side. The model has no opening
   behind its lid, so `out` opens with the cosmonaut already out by the open hatch, drifting slowly away on the tether
   (glitch: a tumble from 2.4, steadied by 3.0; failure: the visor fogs at 3.0 and it is hauled back to the hatch); `rail`
   is a slow float along the ship toward the nose, where the LK would dock, well off the hull (glitch: it drifts off at 1.9,
   a puff of its gun brings it back at 2.5; failure: the visor fogs at 2.5 and it is hauled back to the hatch) (the user,
   2026-12-09: it climbed out through the closed hull, and along the rail it whirled through it); the photo as Voskhod's
   filming, its beats after this clip's fork. Every spacewalk's tether ends at the suit's waist (`voskhod_eva.waist`), in the
   figure's own frame (it speared the body once the body turned).
   On a Block D (`zond5_flight.stack`: its deployments, the stage's Earth orbit, the TLI) the LOK stands on the spacecraft
   ring, lifted by its engine unit's length (`craft_models.LOKM_AT`; it sat 1.58 m deep in the truss; the user, 2026-12-09).
9. **The LK-700** (#107-116; `lk700.py`, `LW_SOYUZ=lk700`, entry scripts `lk7_*.py`; never built, from the user's art and
   design.md §1.1): the capsule in front (a cone, its heat shield at its base), the return stage, a dark lattice
   interstage and the landing stage aft with its six legs folded along it, its engine at the root. The Earth-orbit tests
   are BASPM's invention on the 7K-OK's steps, so: the landing stage is the retro pack (its engine burns the retrofire and
   it is let go after), the modules' separation parts the capsule from the return stage, and the capsule comes home as
   the Soyuz's descent module does (biosat_return's re-entry, the descent, the soft landing). Its launch is Zond 5's
   Proton (the look's rules: the UR-700 was never built), and so is its insertion: the Proton's third stage burning its
   four chambers under the Block D and the craft (`build_insertion_proton`; the Block I stood in before, the user,
   2026-12-09). The landing stage, let go as the retro pack, is pushed off at 1 m/s and only turns once its legs have
   cleared the return stage (`mercury_space.JETTISON_SPIN` (22, 2.6, 1.0); its legs swung through it, the user,
   2026-12-09). In the re-entry the dish and its mast tear off at the peak (2.6 s), carried back down the wake, tumbling
   and shrinking until gone by 3.4; the descent and the landing have none (`craft_models.LK7_MAST_ON`; it rode home, the
   user, 2026-12-09).
   The spacewalk (#117, `lk7e_*.py`): the LOK's (lok_eva.py, `LW_EVA_CRAFT=lk700`) from a hatch on the return stage, the rail
   along it to the capsule.

## To the Moon (#142-154)

The 7K-L1's lunar approach, the 7K-LOK's and the LK-700's coasts, flybys, approaches, lunar orbits and their burns
(`soyuz_trip.py`, `st_<kind>_<which>.py`, `LW_SOYUZ`) are lunar_trip.py's builders with these craft (the same drawn
timings) *(the LOK's own engine burns into and out of lunar orbit: the Blok D's part in the braking is not drawn)*. The
modules' separations after a Moon flight (`soyuz-l1-`, `soyuz-lok-`, `lk-700-modules-separation-moon`) are the Earth-orbit
ones' pictures under their names (`moon_*.py`, empty_as.py; the same drawn timings). Not yet: the stacks in Earth orbit, the
injections with the Blok D, the N1's flights, and the LK at the Moon (#148, #149).

## The 7K-OK (#171-186)

Its orbit, suborbital flight, retrofire, modules' separation, insertion (the Block I's last burn), reentry preparations,
duration flights, joint flight and automatic rendezvous are soyuz_space.py's (`ok_*.py`, `LW_SOYUZ=ok`: four panels, the
docking probe), the same builders as the L1's and the LOK's. Its pad clips and ascent (`okp_*.py`) are the R-7's
(sputnik_prep.py's and on) with r7.py's new "soyuz" upper: the Block I, the 7K-OK under a fairing about 9.3 m long *(a guess)*
and the escape tower; its panels hidden under the fairing (ours is the ship's own width: the real one was wider, the panels
folded inside). Its docking set (`ok_target`, `ok_docking`, `ok_undocking`,
`ok_rv_approach`): gemini_space.py's approach, docking and rendezvous approach and lunar_gemini_space.py's undocking with two
7K-OKs (the same drawn timings); docked, the collars' rims meet (`soyuz_space._dock_face`: the model's orbital module
0.56 to 0.66 m off the axis; the probe's dome and the antennas' knobs stand higher, and measured to them the pair kept a
gap); the target ("sb") carries the drogue.
Soyuz 4 and 5's crossing (`ok_cross.py`) is lk_crew.py's
crossing (the LOK to the LK: the same drawn timings) between two 7K-OKs docked nose to nose (rim to rim, as the docking's),
hatch to hatch on the same side;
the spacewalk's photo (`oke_photo.py`) is lok_eva.py's with the 7K-OK. The stand-up and the standing there (`oke_standup`,
`oke_standing`) are the LOK's out and rail: outside already, drifting off on the tether, then slowly along the ship (the
model's hatch doesn't open: the figure came up through the wall, and the next clip did it again). The exit onto the hull
and the way in (`oke_egress`, `oke_ingress`; lok_eva.py's `build_hatch`): at the orbital module's side hatch; glitch: a foot
slipping, the suit snagging at the rim; failure: it goes back in, or can't get in and waits outside. Its deployment (`ok_deploy.py`) is lk_space.py's (the LK off
its Block I: the same drawn timings) with the 7K-OK, its panels unfolding once clear (folded along the Block I before).
The longer durations (levels III to VI) are level II's pictures under their names (`ok_duration_*.py`; the same drawn
timings), and the suborbital flight's trim (`soyuz-reentry-trim-sub`) is soyuz_space.py's trim (`ok_trim.py`).

The LOK's and the LK-700's injections on the Block D (`bd_lok_tli`, `bd_lk700_tli`) are Zond 5's (the same drawn timings) with
that craft on the stage (`LW_SOYUZ`; the LK-700 through zond5_flight.py's payload hook); the LK-700's deployment for the Moon
(`bd_lk700_deploy`) is its own deployment's pictures under the "-tl" name. The stacks in parking orbit before the
injection (`bd_orbit.py`, `bdo_*.py`) are mercury_space.py's orbit with Zond 5's orbit stack (the Block D and the craft).
The N1 flight's injection (`bd_n1_tli`) is Zond 5's with lk_crew.py's
docked LOK and LK on the Block D *(the N1's Blok G, which did the injection, not drawn: the Block D stands in)*; the Block D's
separation at the Moon (`bd_n1_sep`) is soyuz_space.py's Block D deployment with that pair, the Moon below.

## A more detailed Soyuz (2026-11-30; the default since, `LW_SOYUZ_SIMPLE` for the plain one)

`soyuz_hq.py`: the same dimensions, part names and anchors as soyuz.py's (its `build` hands over when the switch is set), with
the service module's flared skirt, ribbed radiator band, seams and thruster clusters, the main engine and its backup, the
panels' roots, hinges, frames and cell grids, the descent module's windows, periscope and parachute lid, the orbital module's
hatch (a lid on a hinge), windows, whips, handrails, the 7K-OK's Igla antenna, the active ship's probe and the passive one's
drogue (a ship named "sb"). Reference: photographs and NASA's Apollo-Soyuz model (`X:/Video/LaunchWindow/models/`, not in
the repo) *(positions approximate)*. Comparison stills: `previews/soyuz-hq/`.
Its materials (surface.py): quilted blankets, glossy paint with panel lines and streaked shine, bare metal for the frames,
nozzles and docking gear. With them, every space scene's world (earth.sky) shows the camera black space but lights the
surfaces from below with the Earth's blue-white (the Moon's grey in the lunar scenes), so metal has something to mirror and
shadowed sides some light: every clip from here on, old models included.
The panels fold accordion-style (each segment on a hinge driven by the root's fold), at a hinge 0.7 m out on the root strut so
the folded stack stands clear of the hull; the orbital module's pads keep their size to its ends (mapped over the sphere).

## The user's model (2026-12-02)

The 7K-L1's clips here show the user's Zond 5, unfolded, without its support cone (shots/zond-5.md; `LW_ZOND5_MODEL=`
for ours). `soyuz-descent` and `soyuz-landing-and-recovery` keep our capsule.

**With the user's Proton-K model (2026-12-04):** its stages, Block D and adapter replace ours in every clip that shows the Proton (`craft_models.proton_k`, `LW_PROTON_MODEL=` for ours), turned a quarter so its fairings' halves part sideways, as ours did; `proton.py` takes its stations (the spacecraft's plane 47.97). The flames sit on its exits: the six RD-253s, the second stage's four engines' plane, the RD-58 deep in stage 3's adapter. The Proton pad clips show its planetary fairing (no payload on the pad). The LOK's and the LK-700's clips on the Block D use its Block D and stage 3.

**With the user's Soyuz 7K-OK model (2026-12-05):** the ship replaces ours in every 7K-OK clip (`craft_models.soyuz7k`
behind soyuz.py's "ok" kind; `LW_SOYUZ7K_MODEL=` for ours), and its launcher's parts replace ours above the core: on the
pad the Block I with its verniers and aft segments, the adapter, the fairing halves with their grid fins and the escape
tower, on the Molniya model's core and strap-ons (the model's launcher is the Molniya's, checked by its `reuse_check`);
in the deployment and the insertion the same Block I under the ship (lk_space.blocki, the 7K-OK's clips only).
- The ship turns 45 degrees so its orbital module's side hatch faces -Y, where the clips put the hatch; the second ship
  ("sb") turns the other way, so the two hatches face the same side when the ships meet nose to nose.
- The wings and the antennas follow our panels' pivots (drivers), so the clips' keys still fold and unfold them: stowed on
  the pad, open in orbit, unfolding after the deployment.
- `<name>-om-hatchpt` marks the hatch's opening: the spacewalks (lok_eva.py) and the crossings (lk_crew.py, ok_cross.py)
  go out and in there, with the model's hatch open. In the crossing the active ship's probe sits 0.25 m into the passive
  ship's drogue.
- The passive ship ("sb", as before) shows the drogue, not the probe. The model's file leaves the drogue at the origin;
  the loader seats it on the nose *(for the user's review: a fix in the model?)*.
- `soyuz-descent` and `soyuz-landing-and-recovery` keep our capsule: the whole family's landings share them.

**The LOK with the user's L3 model (2026-12-06):** see shots/lk.md (`craft_models.lok_model`).

**The LK-700 with the user's model (2026-12-06):** `craft_models.lk700_model` replaces ours (`LW_LK700_MODEL=` for ours).
- Our root stays the landing stage's base; the model's landing stage (legs, skis, interstage, ladder) under `lk7-landing`, its
  return stage under `lk7-return`, its capsule under `lk7-capsule`, turned so its service hatch faces our spacewalk's side
  (-Y). The model is shorter than ours: `lk700.CAPSULE_AT`, `CAP_H` and `CAP_R` are the model's (4.60, 2.30, 1.35).
- On the Block D (zond5_flight's payload hook, `-payload`) our root sits 0.35 m up on the model's adapter, which stays on
  the stage; the dish is stowed there and out everywhere else, folded again for the capsule's re-entry and landing.
- Both engines' flames from the return stage's bell in the dome's opening (the model's landing on that engine; its three
  retro chambers aren't used).
- On the Moon (lander_moon, `lunar=True`): the legs, skis and the ladder's foot out; the foot found from the shown meshes.
- The spacewalk leaves from the service hatch (`lk7-hatchpt`, opened 95 deg), the rail up the return stage and the cone
  *(an approximation of the model's handrails)*.
