# Apollo (#131 on)

**The hardware** (scripts `saturn5.py`, `lc39.py`; checked 2026-11-30 against Wikipedia's "Saturn V", "Apollo command and
service module", "Apollo Lunar Module" and "Mobile launcher platform", NASA SP-4029's key facts and SP-4204 appendix B):
- the Saturn V: the S-IC 42 m tall, 10 m across, five F-1s, four fins (its black roll pattern low, at the intertank and at
  the top); the S-II 24.8 m, five J-2s; the S-IVB 17.8 m and 6.6 m across with its conical interstage and auxiliary
  propulsion modules; the instrument unit 0.9 m; the spacecraft-LM adapter 8.5 m tapering to 3.9 m, in four panels; the
  service module 3.9 m across (its engine bell inside the adapter), the command module a cone 3.2 m tall, the escape tower
  about 10 m; about 111 m in all *(the stages' exact splits between sources differ by a metre; the paint simplified)*;
- the lunar module, about 7 m tall on its legs: the descent stage a gold octagon with four legs and footpads (folded in the
  adapter), the ascent stage grey and black with its tunnel on top *(drawn simply)*;
- LC-39's mobile launcher: the platform on six 7 m pedestals (its 49 by 41 by 7.6 m plan from memory *(check)*), the red
  launch umbilical tower 116 m above the deck with a hammerhead crane and nine swing arms *(their heights by eye)*, the
  hold-down arms.

**Built:** the hardware; the pad clips (`apollo_pad.py`, `ap_*.py`): Pegasus's at LC-37 with the Saturn V and LC-39 in their
place, the cameras drawn back twice as far, the tower's five highest swing arms swinging, the Cape's ground and scrub round the
pad. *(No frost is drawn on the Saturn V yet, and its vents and skin vapour sit where the Saturn I's were: both to do.)*
The ascent (`apollo_ascent.py`): Pegasus's climb with the Saturn V, the S-IC falling away, the S-II's J-2s drawn as one flame
*(five)*, the escape tower firing away. The uncrewed flights (#131, #133; `apollo_space.py`, `aps_*.py`): the stack (the S-IVB, the adapter with the LM, the CSM)
off the S-II (the bolts at 1.0 s in every variant, parting at 1.8) and in Earth orbit; the S-IVB's injection (the lunar
Geminis' burn timings); the CSM alone to the Moon, round it or into orbit and home (lunar_trip.py's Zond 5, Ranger and Lunar
Orbiter scenes); the reentry preparations letting the service module go; the re-entry (Mercury's, the
command module the vehicle); the descent under three mains (soyuz_return's splash builder's high shot to the end, the canopy copied twice; glitch: one main
folds up from 2.9 s, as on Apollo 15; failure: they never fill) *(the two drogues drawn as one)*; the splashdown and recovery
(it comes down on its risers and splashes at the game's splash cue, 2.43 s; then afloat, a helicopter over it; glitch: it turns apex down, Stable 2, and the three uprighting bags right it;
failure: it lists and settles awash) *(no swimmers or flotation collar yet)*. 
With the lunar module (#135, #136; `apollo_moon.py`, `am_*.py`): the docked CSM and LM to the Moon, the burn into lunar orbit
and the orbit (lunar_trip.py's, the LM's legs folded until lunar orbit *(the folded legs drawn roughly)*); the LM's powered
descent, landing, flag, liftoff and lunar ascent (da_moon.py's stories, the direct-ascent Gemini's, with the LM in its place:
the descent stage the landing module, the ascent stage the ascent module). The powered descent sinks slowly toward the
frame's foot once it turns upright (da_moon.descent_drop, the same in every lander's; the user's, 2026-12-13: it turned in place).
An ascent straight after the descent (the lander test in lunar orbit) is `apollo-lunar-ascent-staging` (`am_staging`,
da_moon.build_staging, the rules' `after`): the whole LM low in the frame, the camera looking down on it, the ascent stage firing
off the descent stage and climbing, the camera following it up (the user's, 2026-12-13: it was alone from the start). The flag clip opens on two shots of its own
(2026-12-10, the user's: cuts rather than transitions between the suit's animations; da_moon's `_ladder_intro`, 6 s, the
sidecar's reveal and cues moved with it, approach.FLAG_LEAD: 8.67 s with the stop below): close on the ladder, the astronaut climbing down it (the user's
Mixamo climb, his body along the ladder, the shot ending as his lower foot reaches the bottom rung), then from low ahead, the
LM behind, the walk out with the flag (2026-12-11, the user's: Mixamo's slow briefcase walk at its own pace, the flag in the
right hand like a spear, its top ahead (raised, it stands up), its cloth furled until it stands, `_in_hand`); then on the story's camera his last steps (Mixamo's slow stop, the right arm still the
briefcase walk's, `astronaut.holding`), standing at the flag's place 1.4 s into the story, and the story as before (push, salute). In lunar orbit (`am_undock`, `am_dock`, `am_jettison`): the CSM
backing off the LM (lunar_gemini_space's undocking: the latches at 0.9 s; glitch: they hold, the second try works; failure:
they hold), closing on the ascent stage and docking (gemini_space's: contact at 1.8 s; glitch: a bounce; failure: it backs
away), and backing off the empty ascent stage for its jettison (the undocking's story) *(the CSM backs off rather than the LM
flying away, for both partings)*. The transposition, docking and extraction (`aps_transposition`, `aps_dock_sivb`, `aps_extraction`): the CSM lets go
(0.4 s), the adapter's panels swing out and are thrown off (from Apollo 8 on; Apollo 7's stayed hinged at 45 deg: NASA SP-4029), it draws ahead and
turns round (1.0 to 3.0 s in the drawn story, played at half speed: 4 s, the clip that much longer, its cues moved;
the user's, 2026-12-13: it whipped round; approach.SLOWED; glitch: it overshoots and is brought back; failure: the turn won't stop); docks on the LM's
tunnel in the open adapter (the panels gone) (gemini_space's docking story); draws the LM out (springs at 0.75 s; glitch: it holds, the second pull
frees it; failure: it holds twice and the CSM's latches give at 2.6 s). On foot (`am_moonwalk`, `am_samples`): loping out from the LM (the suit, 2026-12-11: walking off from standing beside it, the
user's slow Mixamo start and walk at their own pace, `astronaut.stroll`; glitch: a trip at 2.6 s, down on a knee and up;
failure: down, slow to rise, back toward the LM); a fist-sized rock taken up and kept in the right hand (the suited figure; a bag on the hip read as a white box and the rock slid up the arm into it, the user's, 2026-12-11) (glitch: it slips
at 4.1 s and is taken up again; failure: it slips and rolls away) *(the figure is astronaut.py's, no backpack)*. The rover (`am_rover`): the user's Lunar Roving Vehicle
(Apollo 15's LRV-1, `apollo_moon.lrv_model`, the user's 2026-12-11; ours with `LW_LRV_MODEL=`), its wheels spinning, with two
crew on its seats (the model's fit: leant back 25 deg; the commander drives on the left), dust off its rear wheels, the camera following; glitch: a bump throws it up (2.4 s) and it lands hard
and drives on; failure: a drive goes (2.4 s), it slews and stops, its wheels steering into the slew.

In Earth orbit (#155-163; `aps_csm_orbit`, `aps_trim`, `aps_duration1`, `aps_duration2`): Mercury's builders with the CSM (the
same drawn timings). The retrofire and the suborbital flight (`aps_retrofire`,
`aps_suborbital`) burn the SPS as Mercury's retros, its flame the SPS's size (the SPS's bell hangs below the service module). Not yet: the
deployment off the Saturn IB, the insertion, the modules' separation (its own timing), the LM's Earth-orbit tests, the
spacewalk and the rendezvous.

Apollo 9's tests in Earth orbit (#160, #170; `am_undock_e`, `am_dock_e`, `am_jettison_e`, `am_rv_approach`, `am_rendezvous`):
the lunar-orbit partings and docking with the Earth below. The rendezvous approach and station keeping (`apollo-rendezvous`,
steps 15 and 16) close on a second CSM (`apollo_moon.csm_pair`: a copy of the chaser, nose to nose), since the mission
launches two CSMs on two rockets and brings both home (gemini_space.py's stories) *(no Apollo flew two CSMs; the game's
mission is Gemini 6A and 7's, in Apollos)*.

The LM's tests (#159, #160; `apollo_lm.py`, `alm_*.py`): lk_space.py's engine test, staging and orbit with the LM in the
LK's place (the same drawn timings): the descent engine's burn (Apollo 5's and Apollo 9's), the ascent stage lifting off the
descent stage on its own engine, the ascent engine's burn alone, the LM and its ascent stage in Earth orbit *(Apollo 9's
descent-engine burns were made docked to the CSM; drawn here alone, as Apollo 5's)*. Apollo 5's pad clips and ascent (`apm_*.py`) are the
tug's (pegasus_pad.py's and pegasus_ascent.py's) with saturn1.py's new "1b-lm" kind: the Saturn IB's S-IVB and instrument unit,
the adapter with the LM inside (unseen) and a nose cone in the CSM's place *(the cone's shape a guess)*. Not yet: its
insertion and deployment, the spacewalk to the LM (`apollo-eva-lm`).
The high orbit (#161; `am_hoi`, `am_high`): the docked CSM and LM, the SPS burning (the lunar Geminis' injection timings),
then the far Earth below (lunar_gemini_space.py's high orbit).

The deployment (#155; `aps_deploy_csm`): the CSM leaving the S-IVB with no LM aboard, the adapter's panels opening and left
hinged at 45 deg (as on Apollo 7); the bolts at 1.0 s in every variant, the success parting at 1.8 s, the glitch's second try
at 2.3 s, the failure holding *(the S-IVB drawn is the Saturn V's: the Saturn IB's looked much the same)*.
The modules' separation (#155; `aps_sep.py`): vostok_flight.py's (the Soyuz family's story and timings) with the command module
in front and the service module behind, the camera drawn back for the CSM.
The spacewalk (#166; `ae_*.py`, lok_eva.py's `LW_EVA_CRAFT=apollo`): the LOK's (out on the tether, along the rail, the photo)
by the command module's side hatch: outside already, drifting off on the line (the model's hatch doesn't open: the figure
climbed out through the wall), then slowly aft along the service module *(the deep-space spacewalks' route to its bay;
Apollo 9's was from the LM's porch)*.
The insertions (#157, #159; `aps_insertion`, `aps_lm_insertion`): the S-IVB's burn into orbit with the CSM, or with Apollo 5's
LM under a nose cap (gemini_space.py's docked-burn story and timings). Apollo 5's LM deployment (`aps_lm_deploy`): the cap and
the adapter's panels thrown off (1.0 s), the LM drawn out at the fork (1.8 s); glitch: a second try (2.3 s); failure: it holds
*(the S-IVB drawn is the Saturn V's)*. The cap turns about its own middle as it drifts ahead (it swooped in from off screen,
turned about the stack's).
The spacewalk to the LM (#160; `ae_lm.py`): lk_crew.py's crossing with the docked CSM and LM, from the command module's side
hatch to the LM's front hatch *(Apollo 9's spacewalk was out of the LM's hatch onto its porch; the game's clip is a crossing)*.

## A more detailed CSM (2026-11-30; `LW_SAT5_SIMPLE` for the plain one)

saturn5.py's `_csm_detail`: the service module brushed aluminium with its eight radiator panels, rims at the bulkheads, the RCS
quads with four nozzles each, the S-band high-gain antenna on its boom at the aft end and two scimitar antennas; the command
module's reflective foil skin, five windows, the hatch's outline and the docking probe. Each piece rides on the part the clips
move (the service module's jettison takes its own). Positions from photographs *(approximate)*.

## A more detailed LM (2026-11-30; `LW_SAT5_SIMPLE` for the plain one)

saturn5.py's `_lm_detail`: the descent stage in crinkled gold foil (surface.foil: wrinkles and crumpling) with black patches,
the ladder and porch on the front leg, secondary struts, contact probes under three pads; the ascent stage panelled grey, its
triangular windows and square hatch, the quads' nozzles, the rendezvous radar, the S-band steerable dish, two VHF antennas,
the docking hatch's rim *(placed from photographs)*.

## The lunar surface (2026-11-30)

lunar_ground.py's regolith has texture at three scales (undulation, lumpy soil, grain), tiny pitted craters and speckled
grains; craters go down to 1 m; stones (8 to 60 cm) and a few boulders lie round the centre, clear of the landing spot and of
a corridor along +X where the rovers drive. The Apollo-style sites (da_moon.py's: the LM's, the LK's, Langley's) cap their
craters at 120 m, a flat mare plain as Apollo's sites were chosen; the other landers keep their own sites.

## With the user's Saturn V model (2026-12-05)

- **What it replaces:** the Saturn V SA-506 (Apollo 11's, to its SLA) stands in for our stages in every Apollo clip
  that shows them: the pad, the ascent, the S-II's let-go, the TLI, the transposition, the docking, the extraction,
  the deployments and insertions. `LW_SATURN5_MODEL=` brings ours back; `craft_models.saturn5` sits behind
  saturn5.build.
- **Orientation:** it is turned a quarter so its position II (the tower's side) faces LC-39's tower.
- **How the parts follow our stages:**
  - The S-IC hangs under our `-s1`.
  - The S-II, the S-IC/S-II ring and the S-IVB's aft cone hang under `-s2`. The cone now leaves with the S-II, as it
    did in flight, so the S-IVB flies on without it.
  - The S-IVB and the IU hang under `-s4`, and the SLA's fixed ring under `-sla`.
  - Each panel sits under our `-sla-panel<k>`, moved onto the model's hinge line, with its azimuth in the panel's
    `az`. The panel clips read that azimuth.
- **The CSM, LM and tower stay ours.** saturn5.py's stations from the IU up (IU, SLA, SM, CM, LES) move onto the
  model's (the SM's aft face at 94.222, 0.22 m up). Clips with the CSM alone look as before: only its origins
  moved.
- *To review:* our LM inside the model's SLA (the real one had 8 mm to spare); the S-IC/S-II ring stays on the
  S-II (it dropped about 30 s after staging).

**With the user's Apollo CSM model (2026-12-05):** CSM-107 with its escape tower replaces ours in every Apollo clip
(`LW_APOLLO_CSM_MODEL=` for ours), turned with the Saturn V model (S5_YAW) on the SLA's top ring (`craft_models.apollo_csm`).
- The service module (quads, radiators, the SPS on its gimbal, the high-gain antenna) rides under our `sat5-sm`, the
  command module (hatch, apex cover, probe, the return hardware saved hidden) under `sat5-cm`, the tower with its boost
  protective cover and canards under `sat5-les`: the tower jettison, the service module's jettison and the pad and
  ascent break-ups take the model's parts as they took ours. The SPS's flame sits on the model's exit.
- The stations follow the model (saturn5.SM, CM, LES): the heat shield's foot 98.27, the docking ring's top 101.44,
  the tower's tip 110.64 (ours 98.12, 101.32, 111.42), so the docked LM and the cameras that read them moved a little.
- The high-gain antenna stays stowed while the SLA is on and swings out for the free CSM (`apollo_space.csm`,
  `craft_models.apollo_hga`).
- The re-entry and the recovery fly the model's command module alone, charred, without the tower and the probe
  (`craft_models.apollo_cm`); its own uprighting bags fill in the recovery as ours did (their `deploy` key).
- Not used yet: the drogues and mains (the recovery's risers still run out of the frame), the apex cover's jettison, the
  SPS's gimbal and the canards.

**With the user's Apollo LM model (2026-12-05):** LM-5 replaces ours in every clip with an LM (`LW_APOLLO_LM_MODEL=` for
ours; `craft_models.apollo_lm`), in the SLA, the extraction, docked, in lunar orbit, the landing, on the surface, the
lift-off and Apollo 5's and 9's tests.
- The descent stage (legs, ladder, porch, MESA, the descent engine) rides under our `lm-descent`, the ascent stage (the
  quads, hatches, drogue, radar and S-band) under `lm-ascent`: the staging and the lift-off take them as they took ours.
  Its front (the hatch, the ladder) faces our +X. The engines' flames sit on the model's exits.
- The stations follow the model: the pads 1.43 m below the descent stage's bottom (ours 1.45), the ascent stage's base
  1.80 above it (ours 1.70), the docking ring's top 4.66 (ours 4.90) (apollo_moon's PAD_BOTTOM, ASC_AT, TUNNEL_TOP).
- The legs folded in the SLA and out everywhere else, by the model's own deploy tables (`craft_models.apollo_lm_legs`);
  the probes hang under three pads, into the ground on the surface.
- In the SLA the LM sits where its own fit with the Saturn V and CSM models puts it (`apollo_lm_seat`); docked, it is
  clocked to the CSM model as after the transposition (apollo_moon.csm_lm).
- The crossing to the LM's forward hatch (`apollo-eva-lm`) aims at the model's hatch (`LM_HATCH`).
- Not used yet: the hatches, the MESA and the EVA antenna open on the surface, the radar and S-band pointing, the probes
  bending at touchdown.

**The recovery helicopter (2026-12-06):** the user's Sea King in its 1969 livery (shots/gemini.md).

LC-39A (2026-12-07): with the Saturn V's model on, the pad clips stand on the user's LC-39A with Mobile Launcher 1
(lc39_model.py) in place of lc39.py's: the tower on the clips' -X as before, the rocket 3.4 m lower on the launcher's
mounts (the shots move down with it). The clips' five arms are the model's arms 5 to 9; at lift-off the hold-downs open,
the tail service masts swing up and arms 1 to 4 swing back.
