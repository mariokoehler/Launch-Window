# 3D replay clips (experiment, since 2026-11-29)

Can real 3D, rendered in Blender, replace the replay's EffectCraft clips? Nothing here is in the
game. The new clips replace the old ones only once **every** clip exists in the new style (user):
until then renders stay out of the repo, in `X:\Video\LaunchWindow\replay-3d\` (the user's backup),
and only what rebuilds them is committed here:

- `clean\`: the finished clips under the game's names
  (`<clip>-<variant>.webm`, 960 × 540, VP9 at 800 kbps like the game's) with the game's sidecar
  beside each (length, reveal, sound cues). Swapping a look in later is a plain copy into
  `assets/ui/replay/`. (The archival look's clips, from before the choice, are in
  `previews\archival-look\`.)
- `frames\<clip>-<variant>\`: the rendered frames (1920 × 1080; volumes resolve better at full
  size, then the frames are scaled down). Throwaway: they render again.
- `previews\`: stills and tests.

**Watching them:** `start_replayer.cmd` passes the folder to the replayer
(`mvn -pl dev-tools compile exec:exec@replayer -Dreplayer.looks=X:\Video\LaunchWindow\replay-3d`);
in a replay, **L** switches between the game's clips and each look, which wins wherever it has a
clip (`ReplayClips.load(assets, override)`); the window's title says which plays.

**What to build:** `shots/` holds a shot list per program, written in batches ahead of building, and
`shots/INDEX.md` lists every mission's clips in the replayer's order (which are new, which built).
Read `shots/README.md` and the one mission's file, not the whole folder.

## Scripts

Everything is built by script, never hand-edited in a `.blend`, so it rebuilds headless:
`blender -b --factory-startup --python assets-raw/3d/scripts/<script>.py -- <args>` (Blender 5.3).
The same scripts run live through the Blender MCP for exploring (add `scripts/` to `sys.path`,
`importlib.reload`).

- `common.py`: meshes turned from a profile (`lathe`), prisms, boxes, beams; materials, among them
  `cylinder_mapped` (paint from a map wrapped round the object's Z axis), with an optional frost
  band (a cryogenic tank frosting over as it fills; key its `frost_level` node).
- `juno1.py`: Juno I with Explorer 1, from a side drawing (drawing units, 1400 for the whole
  21.2 m); parts named for animating (`juno1-booster`, `juno1-upper`, `juno1-explorer`).
- `pad.py`: Launch Complex 26 in 1958, from the complex's descriptions: pads 26A (the rocket's,
  at the origin) and 26B on one set of rails, the red-orange service gantry parked between them
  (open lattice low, enclosed rooms with window bands higher up, a hammerhead crane), the
  blockhouse behind its sand berm about 105 m off, cableways under steel plates, a road, ground
  equipment, a hardstand in 6 m slabs scorched round both stands, other complexes' gantries on
  the horizon; and its oxygen service (`lox_service`: the road
  trailer, the fill hose across the pad, the coupling at the tail plug, which stays on the stand
  when the rocket lifts off).
- `style_tests.py`: the looks on the pad (`clean`, `night`; `archival` is `clean` graded by
  `grade_archival.py`, which runs in the system Python). **The `clean` look it is** (user,
  2026-11-29, after seeing both in motion); `publish_clip.py --looks clean,archival` still makes the
  graded one. Grain stays out of clips (hard on the codec: 3x the size at the clips' bitrate, and
  smeared); grain at playback, a shader in the client, may be tried once a whole mission plays.
- `exhaust.py`: the flame (emission cones) and the pad cloud (a volume of noisy lobes, lit orange
  from inside by emission confined to the cloud); `liftoff_test.py` the lift-off still.
- `puffs.py`: small soft volumes, one object each, keyed over their lives (`lw_fade`, `lw_dark`,
  `lw_heat`): exhaust trails that follow any path, soot, smoke, fireballs.
- `earth.py`: the Earth from orbit, real size: NASA's Blue Marble with specular seas, clouds drawn by
  the shader (banded by latitude), NASA's city lights on the night side, haze towards the horizon,
  and a limb glow worked out per line of sight from how low it passes (blue by day, orange at the
  terminator); black sky with faint stars, the sun and earthshine. `over=(lat, lon)` puts a place
  under the origin. Its maps: `textures/fetch_earth.py` (from Wikimedia Commons, public domain;
  git-ignored).
- `pad_fx.py`: what a fuelled rocket does on the pad, for every pad clip: vapour rolling off the
  frosted tank, the vent's plume.
- `countdown_clip.py`: `explorer-1-countdown`: three shots, cut (the tub spinning up, the vent, the
  launch's own opening framing); the glitch's hold (the spin winds down and starts again); the
  failure's early start on the stand. `juno1.spin` keys the tub's spin (550 rpm on the pad, JPL;
  the launch clip spins it too).
- `ascent_clip.py`: `explorer-1-ascent`: a long-lens ground shot of the climb and its trail; cut,
  high up at burnout (a frame that falls with the rocket: no gravity): bolts and springs part the
  instrument section from the tanks; closer, the second stage's eleven motors fire. Glitch: one
  motor dark, the stage coning. Failure: the tanks run into the instrument section (Bullet), which
  tumbles and fires the wrong way (as on Explorer 5).
- `deployment_clip.py`: `explorer-1-deployment`: the fourth stage burns out, the spent third stage
  drifts back, the four whips swing out under the 750 rpm spin. Glitch: the real one, the spin
  decaying into a widening wobble. Failure: the third stage drifts back into it.
- `ground_station.py`: a 1958 Microlock station at dusk (helix array on an az-el mount, the
  instrument van, a generator, hills); `point()` aims the array.
- `earth_orbit_clip.py`: `explorer-1-earth-orbit`: the satellite over the Earth; cut, the station:
  the array in profile, then wide with the satellite a point of light. Glitch: the array hunts and
  locks again. Failure: too low, it glows and burns; from the ground a streak breaking up.
- `advanced_clip.py`: `explorer-1-advanced-experiments-earth-orbit` (the extended configuration's
  later seasons): the satellite in its flat spin over the night side's city lights, the sun
  rising over the limb (the sun's direction moves, and the Earth's shaders with it). Glitch: a long
  night pass, low voltage, then sunrise. Failure: a last sunset, the radio silent.
- `launch_prep_clip.py`: `explorer-1-launch-preparations` (the tank frosting, vapour off the
  skin, the vent; the glitch's leak jet; the failure's pad fire and burst).
- `launch_clip.py`: `explorer-1-launch`, `success`/`glitch`/`failure`, on the game's timing (see
  its docstring); `-- <variant> --still <t>` renders one moment to `previews\launch\`.
- `physics.py`: debris by Bullet (Blender's rigid bodies), baked to keyframes: `joined` makes one
  rigid piece of several parts (origin at its middle, paint maps kept in place), `simulate` hands
  each piece from its keyed motion to the simulation at the breakup (Bullet takes over the velocity
  of the last animated frames: that's how the rocket's momentum and the blast's kick get in) and
  bakes the result, so every frame renders on its own in any process.
- `render_parallel.py <clip> <variant> [-j 3] [--script <clip script>]`: a clip's frames in three
  Blender processes at once.
- `publish_clip.py <clip>-<variant>`: frames to the clean WebM, with the sidecar (scaling spread
  over the CPU's cores).
- `../clips/`: a 3D clip's own sidecar (length, reveal, sound cues) where its story needs other
  timing than the drawn clip's (shots/explorer-1.md, decision 1); written by its script's `--sidecars`. Render
  and publish read it before the game's.
- `../textures/`: maps and the scripts that draw them (`make_juno1_paint.py`; the "UE" is set in
  Work Sans, the game's own font).

**Batch 1's assets** (2026-11-29 night; their stories in `shots/<program>.md`):
- The R-7 family: `r7.py` (the 8K71PS: core, four leaning strap-on cones, 20 chambers, frost bands),
  `site1.py` (Site 1 at Tyuratam: the platform over the flame pit, four trusses that swing back,
  two masts that lower, the rail line, the steppe), `r7_fx.py` (flames on every chamber, vents, skin
  vapour, the pit cloud, the R-7's break-up, the scene, a pad fire), `town.py` (a town at dusk with a
  radio amateur's mast, for ground cutaways).
- The Saturn I: `saturn1.py`, `lc37.py` (pedestal, umbilical tower with swing arms, rolling service
  structure), `sat1_fx.py`; `pegasus_sat.py` (the wings that unfold accordion-wise).
- The Delta: `delta.py`, `lc17.py` (LC-26's parts scaled), `delta_fx.py`; `biosat.py` (the adapter
  and re-entry vehicle); `recovery.py` (the ocean, parachutes, a recovery aircraft with its catch rig).
- The Scout: `scout.py`, `wallops.py` (the launcher boom that raises it, the shelter shed, the
  umbilical, marsh and sea); `ofo.py` (the spacecraft, its booms and yo-yo weights; the centrifuge
  package for a cutaway).
- Shared: `space_fx.py` (a stack breaking apart in space; small gas puffs), `wreck.py` (a ground
  break-up for any vehicle: groups of parts, Bullet, smoke, fires, a fireball).
- The clips: `sputnik_*.py`, `pegasus_*.py`, `biosat_*.py`, `ofo_*.py`; a module per mission or
  step group (`pegasus_pad.py`, `biosat_flight.py`, `biosat_return.py`, `ofo_clips.py`) with a
  three-line entry script per clip for `render_parallel.py`. Explorer's clip modules
  (`launch_clip`, `launch_prep_clip`, `countdown_clip`, `earth_orbit_clip`, `advanced_clip`,
  `ascent_clip`, `deployment_clip`) serve the later missions by import and patched globals (their
  timing, their station, their sunrise): **treat them as frozen**, an edit changes every mission.

A clip: `python assets-raw/3d/scripts/render_parallel.py explorer-1-launch success`, then
`python assets-raw/3d/scripts/publish_clip.py explorer-1-launch-success`: about 2 minutes. Several:
`python assets-raw/3d/scripts/batch.py <clip>:<script> ... [--variants glitch,failure]` (every
variant, published, the cue check first, the index refreshed after). `check_cues.py` checks the own
sidecars' sounds and times against the game's sound list. Two files beside the renders steer a running batch: `PAUSE` holds
it before its next clip, and `DRAFT` (user, 2026-12-01: the first full pass is for motion and framing) renders at the
published 960 x 540 with 12 samples instead of 1920 x 1080 with 24, each draft clip listed in `draft-clips.txt` (taken
off when it's rendered in full again).

**The render farm** (the user's, since 2026-12-03: Flamenco 3.9, its Manager and one worker on this PC, three workers on
the others, the shared folder `X:` on all four; the Manager's page is http://localhost:8080/):
`python assets-raw/3d/scripts/farm_batch.py <clip>:<script> ... [--variants ...] [--keep]` is `batch.py` on the farm.
It builds each variant's scene here and saves it instead of rendering it (`LW_FARM_SAVE`, `launch_clip.farm_save`: a
file per shot in `X:\Video\LaunchWindow\replay-3d\farm\<run>\`, every image packed; it refuses a file that would
need anything off `X:`), sends each shot to the Manager as a Simple Blender Render job of one task, and publishes a
variant here once every frame is in. All the builds come first (about 15 s a variant), so after the first minutes the
batch only waits and publishes. A build waits until 12 GB are free here (`BUILD_FREE_GB`): beside this PC's worker
rendering a shot of the user's models and other work on this PC, builds ran memory out once (2026-12-03) and Claude
Code's reaper stopped the batch; the batch's own Python lived on without its console, and every Blender it started then
failed at once (exit 0xC0000142), so a reaped batch is stopped (`taskkill`) before it's run again. Each finished shot's line names its worker, the worker's GPU and the seconds a frame
took. The run's state is in `state.json` beside the files: killed, the same command takes up the jobs already sent;
after a run that ended with failures it renders just those again, and a run with none puts its state aside
(`state-<time>.json`), so the same command later renders everything anew. `--keep` keeps the saved files (otherwise
they go once their variant is published) for `farm_check.py <run folder>`, which renders three frames of one shot per
worker here and compares them with the worker's. The pilot (2026-12-03, the five Transtage clips, 15 variants, 3,174 frames in draft): 16 minutes, the
seconds a frame, file loading included, about 0.55 on this PC's RTX 4090 and on the RTX 5070 Laptop, 0.8 to 1.7 on
the RTX 4070, 2.2 on the Quadro T1000 (0.8 for a shot it rendered alone afterwards, the deployment's failure). The
Manager's task timeout (10 minutes) counts silence, not a task's length: a rendering task is touched every few seconds.
- **A shot is one task, never split:** the first frame a Blender process renders has less motion blur than the same
  frame rendered after the one before it (Findings), so every chunk's first frame would jump. Like with like (a frame
  in a run against one in a run, a fresh one against a fresh one), every worker's frames are this PC's within 9
  levels in 255, and a saved file renders pixel for pixel what its script renders itself.
- **The job skips frames already there** (Flamenco sets `use_overwrite = False`): `farm_batch.py` empties a variant's
  frames folder before it sends the variant. So a task handed to a second worker (its first slept "immediately", went
  away or failed it) goes on from the first missing frame, a fresh start mid-shot, and keeps whatever frame the first
  left half-written: `farm_batch.py` counts such a variant as failed, and a rerun renders it again. Not when the first
  had saved no frame (the task's log says what each worker saved): the second then rendered the whole shot in one run.
  On the user's models (2026-12-03) the RTX 5070 Laptop's GPU lost its device (Vulkan, `VK_ERROR_DEVICE_LOST`) on two
  of the first Ranger shots, once before its first frame and once 29 frames in; the Manager handed both on.
- **Freeing this PC** (for ComfyUI, say): in the Manager's page, send its worker to sleep "after task is finished"
  (not "immediately", above), and wake it after; the other three render on.
- **The rules:** the Manager, its variables and the other workers are shared and never changed from here (the user's
  setup notes, `X:\Flamenco\new-worker-prompt.md`); only the batch's own jobs are touched. `PAUSE` holds only the
  batch's next build, never the farm or this PC's worker. Since 2026-12-05 stills and modelling renders may run beside
  farm jobs (the user's experiment: low-memory reaping, the one problem seen, was on 32 GB; the PC has 64 GB now); a
  local render chain (`batch.py`, `render_parallel.py`) still doesn't. The local scripts stay for stills and a single
  quick clip.

**A program's own clip where the game shares another's** (Pegasus's pad clips, which the game takes
from Apollo's): a rule in `assets/content/replay-clips.json`, before the shared one. The 3D look's own rules
(`../clips/rules.json`) and sidecars joined the game's when the 3D clips shipped as the movie pack (2026-12-14,
`ideas/movie-pack.md`): sidecars are written to and read from `assets/ui/replay/`, and the clean renders here are the
pack's master copy (`assets-raw/replay/make_movie_pack.py`).

**Playing a look in the replayer, unattended** (the smoke test, a frame of a success and a failure):
from `assets/`, `java --enable-native-access=ALL-UNNAMED -Dreplayer.smoke=<folder>
-Dreplayer.smoke.mission=<configuration> -Dreplayer.smoke.step=<n> -Dreplayer.smoke.look=1 -cp
"../dev-tools/target/classes;<dev-tools classpath>" de.mkoehler.launchwindow.devtools.replay.MissionReplayer
standard X:\Video\LaunchWindow\replay-3d` (the classpath from `mvn -pl dev-tools
dependency:build-classpath -Dmdep.outputFile=target/cp.txt`).

**Variants fork late:** every variant of a clip runs the same until about half a second before its
earliest reveal (a stuck part, a missed light, a weak push all show the outcome); batch 1 had several
forking a second or more early and was re-timed.

**Glitches are realistic, not cartoon** (user, 2026-11-29): no wobbling rocket, but what a real
anomaly looks like. A launch glitch is a thrust hiccup only: the flame stutters, soot rolls out
round the tail, the climb stalls for a moment and recovers; no drift (user, after seeing one). Failures likewise: a turn that grows, breakup and the
range safety charge, pieces falling trailing smoke.

**Failures follow physics** (user, 2026-11-29): a launch failure is a dead engine: a sputter, the
flame out, dark smoke from the nozzle; the rocket coasts under gravity alone, turning only a few
degrees about its centre of mass (`CG`, `DRIFT` in `launch_clip.py`), slows and starts to fall, and
range safety's destruct charge breaks it up (`BREAKUP`). The pieces (the booster cut at its joints
with torn edges, the upper stages, shards of skin) are simulated by Bullet against the pad and the
ground. So that a dead engine at the fork still leaves the rocket in the air until the charge, every
variant leaves the stand at 1.6 s and climbs at 5 m/s² (about 5 m up at 7 m/s at the fork). A glitch
cuts the thrust to a third for most of a second: the climb visibly sags.

**Cuts between clips are fine** (user, 2026-11-29): the drawn clips end where the next begins, for
one continuous film; the 3D clips feel like a film already, and a film has cuts. Each clip picks the
camera that shows its step best; the next may open on a new angle. Keep the story continuous (the
same rocket, time of day, where it is in its flight), not the framing.

### Added on the night of 2026-11-29/30

Each module's docstring says what it builds and how its variants differ; each mission's file in `shots/` says what was
decided alone. Entry scripts (`<prefix>_<which>.py`, a few lines each) set the environment and call one of these.

- **Checks:** `forkcheck.py` (the published variants compared from their renders before the first reveal), `keycheck.py`
  (every variant built without rendering and its keyed motion compared: parting before the fork, turns, flames, one-frame
  jumps; `launch_clip.keycheck_dump`).
- **Shared:** `astronaut.py` (a suited figure), `planets.py` (Venus, Mars, Mercury, Jupiter, Saturn and the probe clips
  shared by every planetary mission), `moon.py`, `lunar_ground.py`, `pioneer2_space.py`/`ranger_space.py` (the probe
  clips most missions borrow: ascent, deployment, coast, approach), `mercury_space.py` (the capsule clips every crewed
  craft borrows through its hooks), `vostok_flight.py` (the modules' separation, descent and soft landing, also for the
  Voskhod and the Soyuz family through `lander` and `SEP_SHIP`).
- **Rockets and pads:** `atlas.py`, `atlas_fx.py`, `atlas_pad.py`, `lc12.py` (the Atlas with its Agena or Centaur; the Titan
  IIIE and IIIC, `LW_TITAN_TOP`; the Mercury-Atlas, Mercury-Redstone and Gemini-Titan II as its kinds), `proton.py`,
  `proton_pad.py`, `site81.py`, `zond5_flight.py`, `sputnik_*.py` (the R-7's clips for every R-7 mission through `LW_CLIP`
  and `r7.py`'s uppers: Vostok, Voskhod, Molniya, the Soyuz-L with the LK), `biosat_pad.py`, `pegasus_*.py`, `x15.py`,
  `edwards.py`, `e154.py`; the N1 at Site 110: `n1.py`, `site110.py`, `n1_pad.py`, `n1_ascent.py` (the user's models from the
  Space Race Collection, `R:\Space-Race-Collection\sources`, read only; shots/n1.md); the UR-700 on the same pad and its Moon stages:
  `ur700.py`, `ur700_pad.py`, `ur700_ascent.py`, `ur700_space.py` (the user's model in `UR-700/`; shots/ur700.md).
- **The user's own craft models** (2026-12-02; the private `mariokoehler/Launch-Window-3d` repo at `R:\LaunchWindow\3d-models`,
  one folder a model, each with its own README): `make_craft_cache.py -- titan|lc19|r7|baikonur|saturn|deltag|scout|pioneer4|sputnik2|zond5` builds a render copy on the NAS from the
  version the user calls ready (read-only, source commit stored on the root, textures halved, below), `craft_models.py`
  appends it under our names so the clips' code keeps working, `lc19.py` is the pad. The Titan II GLV + Gemini replaces
  gemini.py's Gemini (everywhere a Gemini flies: the Gemini-Titan clips and the lunar Gemini stacks) and atlas.py's
  Gemini-Titan II stages (`LW_GEMINI_MODEL=` for ours); LC-19 replaces the LC-12 stand-in in the Gemini-Titan's pad clips
  (`LW_LC19=` for LC-12), with its own cameras in atlas_pad.py: the erector lowers through the preparations, the swing
  arms part at liftoff (arm 7 off the nose before it), the break-up's debris lands on its deck, stand and ramp. The
  user keeps the Gemini's adapter white (2026-12-01: "i like the contrast it provides"), not the configuration art's look.
  The R-7 8K71PS with Sputnik 1 (`LW_R7_MODEL=` for ours) carries every R-7 of ours: its core and four blocks under r7.py's
  empties, our upper stages on its core's top plate (every station 0.83 m lower, its core being shorter; their paint its
  grey-green), its fairing and Sputnik for the Sputnik's clips. Sputnik's antennas stow down in a well in the core's top
  and are driven by our whips (0 stowed to the model's `deploy_deg`); they may swing out only once the sphere is 2.2 m out of
  the well, so sputnik_deploy pushes it faster (1.0 m/s, the glitch's 0.65) and swings them once it is clear, and its
  failure keeps them stowed. Baikonur's Gagarin's Start (`LW_BAIKONUR=` for our Site 1; `baikonur.py`, behind site1.py's
  build, arms and masts) was built round that R-7: the rocket's datum 2.20 m under its deck and the packet turned 225
  degrees (`r7.PACKET_YAW`, whenever the pad is in the scene), its four support arms open at lift-off with the cable mast,
  its two gantries lower in the countdown; the prep's camera rounds its flood towers. The Saturn IB (`LW_SATURN_MODEL=` for
  ours; the user's "Saturn-I" folder, a Saturn IB with an S-IVB) stands under every Saturn I/IB clip of ours: Pegasus's
  stack is its two-stage Apollo variant (SLA, service module without its SPS nozzle, command module, escape tower with
  the boost cover), the tug's its S-IVB under our cone, Apollo 5's its SLA under our nose cone; LC-37's swing arms meet
  its stations. Its three-stage Centaur variant flies the lunar Gemini stacks (2026-12-03; saturn1.py's "1b-lpm" and
  "1b-transtage", shots/lunar-gemini.md, 13): its Centaur adapter, its Centaur under lunar-orbit Gemini's propulsion
  module (in space too: lunar_gemini.centaur), its shroud over circumlunar Gemini's Transtage, each half under a hinge of
  ours that turns about X. The oxygen tanks frost through the prep clips as ours did (`craft_models.frost` grafts
  common._frost into a model's material; the S-IB's oxygen tanks by azimuth, since
  one material covers them and the kerosene tanks). The Thor-Delta G with Biosatellite 1 (`LW_DELTA_MODEL=` for ours)
  carries delta.py's "delta" and "delta-e" kinds (Biosatellite's clips, Pioneer 6's) and
  biosat.py's spacecraft: the Thor (cut in two at its tiles' seam for the break-ups), its three Castors on the model's
  axes (our holders moved there, the nozzles' exits canted 9 degrees out), the Delta E, the fairing halves (turned a
  quarter round, so they part along X as ours), the Biosatellite's adapter section, re-entry vehicle and thrust cone.
  The model put the A-45 retro-rocket in that cone on the vehicle's base, so the de-orbit burn flies the stack end for
  end; the ascent got a third shot for the Castors' jettison (shots/biosatellite.md). The Scout B with the Orbiting Frog
  Otolith (`LW_SCOUT_MODEL=` for ours) carries scout.py's Scout and ofo.py's spacecraft: each stage straight under our
  stage empties (its interstage carried by the stage above it, so the second and third stages fire from inside their own
  skirts), the heat shield's halves turned a quarter round as the Delta's, the OFO with its four whip antennas on our
  boom pivots (stowed hanging down beside the fourth stage, swung up to 10 degrees below the horizontal); the yo-yo
  masses stay ours. The ascent got a third shot for the second staging, where the heat shield goes now, as Scout's did
  (shots/ofo.md). Pioneer 4 (`LW_PIONEER4_MODEL=` for our gold cone) rides the Juno II's last motor in the pad clips and
  the ascent (juno1.py) and the fourth stage in space (pioneer4_space.py), with its own despin weights in place of our
  yo-yo masses. Sputnik 2 (`LW_SPUTNIK2_MODEL=` for ours; only with the R-7's model, whose core its adapter is fitted to)
  stands on the core in its seven clips, its adapter and satellite welded on; its fairing is one piece, which the
  deployment pushes straight off along the axis on its spring (2.84 m before it may turn), where ours parted in two
  halves (shots/sputnik-2.md). Zond 5 (`LW_ZOND5_MODEL=` for ours) is every 7K-L1 of ours but in the Soyuz family's
  landing clips (they keep our capsule, as the shared re-entry before them does): folded, its support cone on, on the
  Proton (under the fairing and after it goes in the ascent); unfolded, the cone gone, everywhere in space
  (shots/zond-5.md). The R-7 Vostok with the Vostok (`LW_VOSTOK_MODEL=` for ours; only with the R-7's model) is every
  Vostok's rocket and ship but the Voskhod's (shots/vostok.md). The Atlas-Agena B (`LW_ATLAS_MODEL=` for ours) is atlas.py's
  "agena" kind, its ice layer keyed with the oxygen on the pad; Ranger 3 (`LW_RANGER_MODEL=` for ours) unfolds in stages
  through its space clips, the TPI 3 s longer for it and the approach 2 s (at its start: the drawn timeline after it;
  shots/ranger-3.md). The Thor-Able I (`LW_THORABLE_MODEL=` for ours) is delta.py's "thor-able" kind (Pioneer 2's clips,
  the Thor-Able's pad clips), turned half round so its umbilical plates are on LC-17's mast's side (33° off it); its
  blast band's two halves (over the vent gap under the Able, turned a further quarter so they part along X as the
  fairing's) are blown off just before the Able lights on the Thor, its exhaust out of the gap; then the stages part, its
  flame growing with the gap, and the fairing goes (shots/pioneer-2.md).
  Our probe stays on its X-248, its antenna telescoped under the model's fairing (the Pioneer 2 model isn't ready).
  Luna 2 (`LW_LUNA2_MODEL=` for ours; only with the R-7's model) is r7.py's "luna" upper on the R-7 Vostok's core and
  blocks: its Block E, its one-piece fairing (thrown straight off in the deployment) and its sphere, whose whips swing
  out and two tapes unroll after the TPI's let-go (3 s longer for it); the Block E lights in its truss before the stages
  part, its exhaust out between the struts and its own flame as long as the core leaves it room (shots/luna-2.md). Luna 3
  (`LW_LUNA3_MODEL=` for ours) is the same upper with the user's Luna 3: Luna 2's Block E with its sphere basket cut out,
  Luna 3's adapter, E-2A and own fairing, in its pad clips (`r7-luna3-*`), ascent and space clips (shots/luna-3.md).
  Pioneer 6 (`LW_PIONEER6_MODEL=` for ours) is the user's model on delta.py's "delta-e" kind: its spin base and table on
  the Delta G's interface, its X-258 and fitting under our `-stage3`, its probe behind pioneer6_probe.build, the booms and
  the Stanford antenna swinging out after the TPI's let-go (shots/pioneer-6.md).
  Mariner 9 (`LW_MARINER9_MODEL=` for ours; only with the Atlas-Centaur's model) is mariner4.build's "mariner-9" with the
  user's model, seated and turned as Mariner 6 in the Atlas-Centaur model's own fairing; it opens in the model's order
  (the IRIS shade, the horn's plug, the panels a little apart, the dish), fires its own engine into Mars orbit and
  orbits with its dish in the second position and its platform turned to Mars (shots/mariner-9.md).
  Mariner 6 (`LW_MARINER6_MODEL=` for ours; only with the Atlas-Centaur's model) is mariner4.build's "mariner-6" with the
  user's model, turned 180 deg on the Centaur in the Atlas-Centaur model's own fairing, its adapters staying on the Centaur
  (shots/mariner-6.md).
  Mariner 5 (`LW_MARINER5_MODEL=` for ours) is mariner4.build's "mariner-5" kind with the user's model, its own one-piece
  shroud and adapter on the Atlas-Agena (as Lunar Orbiter's), its panels and sunshade opening after the let-go
  (shots/mariner-5.md).
  The Pioneer Venus Orbiter (`LW_PVO_MODEL=` for ours) is pioneer_venus.build's orbiter with the user's model, its own D-1A
  fairing, base ring, equipment cone and attach fitting on the Atlas-Centaur (as Mariner 10's), its whips and boom
  unfolding in the earth departure (shots/pioneer-venus.md).
  The Pioneer Venus Multiprobe (`LW_PVM_MODEL=` for ours; only with the Orbiter's model) is pioneer_venus.build's
  multiprobe with the user's model under the Orbiter model's launch hardware; its probes leave the bus with their clamps
  swinging out and drifting off, then fly alone through the entries (charring) and descents (the large one under its own
  main chute) (shots/pioneer-venus-multiprobe.md).
  Venera 7 (`LW_VENERA7_MODEL=` for ours; only with the R7-Molniya's model) is venera.build's "venera-7" with the user's
  model: on its adapter on the Block L, lander down; free, its lander leading; the lander alone through the entry (charring)
  and the landing under its own canopy (shots/venera-7.md).
  Mars 2 (`LW_MARS2_MODEL=` for ours; only with the Proton-K's model) is mars2.orbiter's M-71 with the user's model, in
  the Proton-K model's planetary fairing, its adapter staying on the Block D; its descent module under its own main chute;
  its station landing in its cover, throwing it off, opening its petals and antennas, the arm setting PrOP-M down to walk
  off on its tether (shots/mars-2.md).
  The X-15 (`LW_X15_MODEL=` for ours) is x15.x15 and x15.b52 with the user's X-15-1 and NB-52B: the X-15 seated on the
  NB-52's pylon by the model's own seat, the bomber's gear up in flight, the lower rudder dropped from the model, its
  gear and flaps down for the landing (shots/x-15.md). The E-154 (`LW_E154_MODEL=` for ours) is e154.e154 and e154.tu95
  with the user's E-154 and Tu-95K: carried semi-recessed on the model's cradle with the bay doors open, the
  propellers turning, the gear swinging down on its hinges in the descent (shots/mig-e-154.md).
  The Mars M-69 (`LW_MARS69_MODEL=` for ours; only with the Proton-K's model) is mars2.orbiter's M-69 with the user's
  model, in the Proton-K model's planetary fairing, its adapter staying on the Block D; it unfolds in the model's order
  (each panel off its boom, the booms out, the dish last) and fires its own engine into Mars orbit (shots/mars-m69.md).
  The Gemini Agena Target (`LW_GATV_MODEL=` for ours) is gemini.agena_target with the user's GATV in the model's orbit
  pose (its boom out, the acquisition lights out; lit for the approach), the docking cone pushed home by the Gemini's
  nose, the latches closing and DOCK / RIGID lit; docked with the index bar out; its own engine's exit for the insertion
  (shots/gemini.md). Its launch (`agena-deployment`) keeps ours under the Atlas-Agena's shroud.
  Wallops LA-3A (`LW_LA3_MODEL=` for ours; it needs the Scout model on) is the user's launcher, pad and shelter for the
  Scout's clips: wallops_model.py, which wallops.py builds in place of its own (its marsh, beach, sea, reeds and
  blockhouse stay). The clips' pivot stands on the model's boom hinge and drives the boom; the Scout rides it at the
  model's rocket mount; the shelter slides along -X; at lift-off the clamps, the lower pin and the umbilical arms open
  (shots/ofo.md). Its drivers read the empties' rotation as a property: a TRANSFORMS variable read 0 (so did LC-37B's
  and LC-39A's, fixed 2026-12-07).
  LC-41 (`LW_LC41_MODEL=` for ours; it needs that Titan's model on) is the user's pad for the Titan III's pad clips (the
  IIIE-Centaur, the IIIC with the Transtage or a Gemini stack): lc41_model.py, which lc41.py hands to atlas_fx.PAD for the
  "titan" kind. The pad turns as the Titan models do; the shots turn a quarter turn (the rocket before its umbilical
  tower, the service tower parked aside); at lift-off the booms swing open and the supports drop (shots/viking.md).
  LC-39A (`LW_LC39_MODEL=` for ours; it needs the Saturn V model on) is the user's pad with Mobile Launcher 1 for Apollo's
  pad clips: lc39_model.py, which apollo_pad.py builds in lc39.py's place; the clips' arm keys drive its nine swing arms
  (by drivers, each to its own swing), and at lift-off the hold-downs, the tail service masts and the four lowest arms let
  go (shots/apollo.md).
  The Nova (`nova.py`, the user's model, the Saturn C-8; 2026-12-11) stands on it too, by `LW_SAT5_KIND=nova` in the Saturn V's
  clips: saturn5.py's interface, the arms and masts resting at the model's clear angles (lc39_model.REST; shots/lunar-gemini.md).
  The Lunar Roving Vehicle (Apollo 15's, the user's model; 2026-12-11) is the rover clip's (`apollo_moon.lrv_model`,
  `LW_LRV_MODEL=` for ours): its wheels and steering under our names, the crew on its seats (shots/apollo.md).
  LC-26 (`LW_LC26_MODEL=` for ours) is the user's pad for the Juno I, the Juno II and the Mercury-Redstone: lc26_model.py,
  built by style_tests.build_scene in pad.py's place and by lc26.py as atlas_fx.PAD for the "redstone" kind. The pad turns
  round the rocket in quarter turns (the tail coupling stays between two fins), its gantry parked behind the rocket in
  the Juno's wide shot and on lc12's side for the Redstone; pad.py's oxygen hose ends at the model's tail coupling
  (shots/explorer-1.md, shots/mercury.md).
  LC-37B (`LW_LC37_MODEL=` for ours; it needs the Saturn model on) is the user's pad for the Saturn I/IB clips:
  lc37_model.py, which lc37.py hands its build, arms, the service structure's roll and its colliders to (Apollo's
  Saturn V clips keep theirs; shots/pegasus.md).
  LC-17 (`LW_LC17_MODEL=` for ours) is the user's pad for the Delta and the Thor-Able: lc17_model.py, which lc17.py
  hands its build, the service tower's roll and its colliders to (lc12.py's stand-in still builds on lc17's own,
  `standin=True`; shots/biosatellite.md).
  LC-12 (`LW_LC12_MODEL=` for ours) is the user's pad for the Atlas-Agena, Atlas-Centaur and Mercury-Atlas: lc12_model.py,
  which lc12.py hands its build, the service tower's roll and its colliders to (the Titans and the Redstone keep the
  stand-in until their own pads; shots/ranger-3.md).
  The Cape's surroundings (`LW_CAPE_SURR=0` for the bare pads) are the user's, round each Cape pad model as it is
  integrated (LC-12, LC-17, LC-19, LC-26, LC-37B, LC-39A and LC-41 since 2026-12-08; Wallops LA-3A's `CC_WI3` too, `wallops_model` adding it and `wallops.py`
  hiding its own sea, beach and marsh (the marsh only from the render: the debris still lands on it), its reeds and blockhouse left out): cape_surroundings.py appends the pad's variant `CC_<pad>` under the
  pad's root (unturned: it turns with the pad, LC-26's quarter turns and LC-39A's 90 included) and cuts the pad's own far ground at the variant's edge (a copy of the model's .blend with its node-built shells
  baked to meshes, plus each pad's edge, `cape_rr.json`: `blender -b --python cape_surroundings.py` refreshes both,
  about 6 min). Bake them: the farm renders frame by frame, each a fresh render that evaluated every node tree again
  (17-19 s a frame on LC-12, 2026-12-08; baked about 1 s more than the bare pad). The pads' lawns are in
  their own models (their masks in their textures/: regenerate them before make_craft_cache.py). About 1 s a frame more
  and about 1 GB more GPU memory in a launch's smoke on the 4090; `LW_CAPE_PLANTS=0` hides the plant instances
  (about 0.1 GB of it).
  The steppe round both Baikonur pads (the user's, approved 2026-12-07; `LW_STEPPE_SURR=0` leaves it out): baikonur.py
  and site81_model.py append the pads' `*_Scatter` (27,205 and 36,695 plants; make_craft_cache.py keeps their sources,
  `LCS_PL_*`/`S81_PL_*`, unlinked) and their middle and background ground, and the cameras reach `CLIP_END` (32 km). About
  0.2-0.35 s a frame and 0.4-0.7 GB of GPU memory more (a Proton launch frame 7.9 GB). The R-7 ascent's ground camera,
  6.7 km out, stands inside a hill: sputnik_ascent.py hides the hills there (the shot sees only sky).
  Site 81 (`LW_SITE81_MODEL=` for ours; it needs the Proton-K model on) is the user's pad: site81_model.py, which
  site81.py hands its build, the mast's swing and its colliders to (shots/zond-5.md).
  The steppe (`LW_STEPPE_MODEL=0` for the old plane) is the user's, for the Soviet landings (Vostok's, Voskhod's,
  Soyuz's and the LK-700's descents and soft landings, Luna 15's descent) and the E-154's airfield: steppe_terrain.py
  appends it (a plain copy of the model's .blend: its scatter instances plant sources outside the root, which
  make_craft_cache.py would prune) and, for the airfield, presses a strip flat under a concrete runway and clears its
  plants. Cameras need `clip_end` of at least 31 km (shots/vostok.md).
  Pioneer 10 (`LW_PIONEER10_MODEL=` for ours; it needs the Atlas-Centaur model on) is the user's, as Mariner 10's: its
  own D-1A stub and fairing, its spin table and adapters staying on the Centaur (shots/pioneer-10.md).
  The LK-700 (`LW_LK700_MODEL=` for ours) is the user's: lk700.build's landing stage, return stage and capsule
  (craft_models.lk700_model; shots/soyuz.md). The recovery helicopters (`LW_HELI_MODEL=` for ours) are the user's Sea
  King (Gemini's and Apollo's, in each one's livery) and Mi-4 (the Soviet landings): gemini_space.helicopter's `kind`.
  The L3 (`LW_L3_MODEL=` for ours; it needs the R7-Molniya model on) is the user's LK, LOK and Soyuz-L: lk.build's LK
  (the T2K without legs, the lunar LK with its legs, braces, dishes and ladder out), soyuz.build's "lok", the Soyuz-L's
  adapter and fairing on R7-Molniya's Block I (r7.py's "lk" upper, lk_space's Block I) (shots/lk.md, shots/soyuz.md).
  The Voskhod (`LW_VOSKHOD_MODEL=` for ours) is the user's model, on R7-Molniya's core, blocks and Block I with the
  Voskhod's own adapter and fairing (Voskhod 1's for the voskhod clips, Voskhod 2's with the blister on the spacewalk's),
  and as the ship in every voskhod clip (shots/voskhod.md).
  The Gemini lunar proposals (`LW_GLP_MODEL=` for ours) are lunar_gemini's craft with the user's models: the lunar
  propulsion module, the EOR stack with its Langley lander, the direct-ascent craft (with its retrograde module as the
  hydrogen stage) and the S-IVB tug's nose; each launch adapter stays on its rocket, Gemini's capsule alone on each
  craft's rim (shots/lunar-gemini.md).
  Venera 9 (`LW_VENERA9_MODEL=` for ours; only with the Proton-K's model) is venera.build's 4V-1 with the user's model:
  its adapter staying on the Block D, its wings unfolding in the model's order; its straps open at the probe release; the
  descent vehicle alone through the entry, the lander alone through the descent and the landing, its camera cover off
  and its densitometer down once on the ground (shots/venera-9.md).
  Venera 15 (`LW_VENERA15_MODEL=` for ours; only with the Proton-K's model) is venera.build's 4V-2 with the user's model,
  its adapter staying on the Block D, unfolding in the earth departure in the model's order (shots/venera-15.md).
  The Mercury-Redstone (`LW_MERCURY_MODEL=` for ours) is atlas.py's "redstone" kind and every Mercury capsule (the MR-3
  on suborbital and shared clips, the Atlas flights' on orbital ones); the Mercury-Atlas (`LW_MERCURY_ATLAS_MODEL=` for
  ours) is its "mercury" kind, the LV-3B as MA-6 flew it, the capsule on its clamp ring (shots/mercury.md).
  The Titan IIIC with its Transtage (`LW_TITAN3C_MODEL=` for ours) is the "titan" kind under every lunar Gemini stack,
  and its Transtage is lunar_gemini.py's on the rocket, alone and on the Saturn IB (shots/lunar-gemini.md).
  The Saturn V SA-506 (`LW_SATURN5_MODEL=` for ours) is saturn5.py's stages, IU and SLA (shots/apollo.md).
  The Apollo LM-5 (`LW_APOLLO_LM_MODEL=` for ours; only with the CSM's model) is saturn5.py's LM in every clip that has one:
  its descent and ascent stages under our `-descent` and `-ascent` (so the staging and the lift-off take them), its legs
  folded in the SLA and out elsewhere, seated in the SLA by the model's own fit, docked to the CSM model as after the
  transposition (shots/apollo.md).
  The Apollo CSM-107 (`LW_APOLLO_CSM_MODEL=` for ours; only with the Saturn V's model) is saturn5.py's CSM and tower: its
  service module, command module and escape tower under our `-sm`, `-cm` and `-les` (so every jettison and break-up takes
  them), the free CSM's antenna out, and the command module alone, charred, in the re-entry and the recovery
  (shots/apollo.md).
  The Soyuz 7K-OK on its 11A511 (`LW_SOYUZ7K_MODEL=` for ours) is soyuz.py's "ok" kind in every 7K-OK clip, and r7.py's
  "soyuz" upper (its Block I, adapter, fairing and tower on the Molniya model's core) and lk_space.py's Block I in the
  7K-OK's clips (shots/soyuz.md).
- **Spacecraft:** `able_probe.py`, `luna_probe.py`, `luna3_probe.py`, `ranger.py`, `lunar_orbiter.py`, `surveyor.py`,
  `ye8.py`, `lunokhod.py`, `pioneer6_probe.py`, `mariner4.py`, `mariner10.py`, `pioneer_venus.py`, `venera.py`, `viking.py`,
  `mars2.py`, `pioneer10.py`, `mercury.py`, `gemini.py`, `vostok_ship.py`, `soyuz.py` (the 7K-L1, 7K-OK and 7K-LOK), `lk.py`,
  `lk700.py`, `lunar_gemini.py` (the Transtage, the propulsion module, the direct-ascent craft, Gemini EOR's stack and the
  Langley lander).
- **Missions' clips:** `sputnik2_space.py`, `pioneer4_space.py`, `luna2_space.py`, `luna3_space.py`, `luna15_space.py`,
  `luna17_space.py`, `lunar_orbiter_space.py`, `surveyor_space.py`, `pioneer6_space.py`, `mariner5_space.py`,
  `mariner10_space.py`, `mars_mariner_space.py`, `pvo_space.py`, `pvm_space.py`, `venera_space.py`, `venera7_space.py`,
  `viking_space.py`, `mars2_space.py`, `m69_space.py`, `pioneer10_space.py`, `x15_clips.py`, `gemini_space.py`,
  `agena_tv.py`, `vostok_extra.py`, `voskhod_eva.py`, `lunar_gemini_space.py`, `eor_space.py`, `soyuz_space.py`
  (`LW_SOYUZ`: the 7K-L1, the 7K-LOK, the LK-700), `soyuz_return.py`, `lok_eva.py`, `lk_space.py`, `lk_crew.py`, `eor_space.py`,
  `tug_space.py`, `lunar_trip.py` (any craft to the Moon and back, into lunar orbit and out), `da_moon.py`, `apollo_pad.py`
  and `apollo_ascent.py` (Pegasus's pad clips and climb with the Saturn V through stand-ins), `apollo_space.py`, `apollo_moon.py`; `empty_as.py` (one clip's pictures under another's name), `eor_moon.py`, `soyuz_trip.py`, `apollo_lm.py`, `lander_moon.py`, `lk_moon_orbit.py`, `bd_orbit.py`; `soyuz_hq.py` and `surface.py` (materials with texture: quilted blankets, painted metal with panel lines, foil, corrugated sheet; rounded edges). Detailed models and textured materials are the default; each has a switch back to its plain first draft: `LW_SOYUZ_SIMPLE`, `LW_SAT5_SIMPLE` (CSM and LM), `LW_GEMINI_SIMPLE` (Gemini and Agena), `LW_BLOCKD_SIMPLE`, `LW_PAINT_SIMPLE` (the rockets' shared paint: no seams or grime). The lunar surface (lunar_ground.py) has textured regolith, craters down to 1 m and stones round the centre. At the landing sites (the user's choice, 2026-12-01: our craters cut away under the landers' pads and left legs in the air) the ground is BlenderKit's tileable *Moon Surface Terrain* instead (lunar_scan.py; the file stays on the NAS, below): each program's site one of its flat spots, levelled within 24 m, the terrain turned to the program's own heading (one backdrop per program, the same for all of a mission's clips), laid 13 x 13 out to the liftoff's 8 km horizon, our regolith shading over it; `LW_NO_MOON_SCAN` for our own mesh. The sites also have the Apollo photographs' harsh light (ranger_space's `black_space(surface=True)`: the sun 2.6 times as strong, almost no fill, exposure -0.85; `LW_NO_MOON_HARSH`). After comparing with the in-game configuration art (2026-11-30): the Earth at 24000 px, `textures/earth/day24k.jpg` from Commons' *Whole world - land and oceans 12000*, NASA, public domain; land detail, crisp clouds with cumulus fields and shadows, the air's veil; the default since, `LW_EARTH_SIMPLE` for the first draft's. The look of the configuration art, the user's choice (2026-11-30), on by default with a switch back each (surface.py's ART, WEAR, GREEBLES): each craft in the art's palette (the Soyuz dark polished metal with olive satin descent and orbital modules; Gemini navy with a corrugated silver adapter; Mercury's gunmetal shingles; Vostok and Voskhod's mirror spheres; the LK silver and gold; the LK-700 white tiles with navy bands; `LW_HISTORICAL` for the real colours), wear (surface.wear: chipped edges, grime in the joints, scratches, smudged gloss, dust, from ambientCG's CC0 maps, `textures/fetch_wear.py`; `LW_NO_WEAR`; the free edge-wear add-ons were checked and don't fit: they read Pointiness, which EEVEE lacks), small hardware over the hulls (greebles.py; `LW_NO_GREEBLES`). Tried and not adopted (2026-11-30): BlenderKit's free *Procedural Earth* (`LW_EARTH_PROC`, earth.py's `proc_material`; the add-on downloads it into `~/blenderkit_data`, royalty-free, so not redistributed here): fine as a far disc, but blurry and brown from low orbit, and its first shader compile takes over a minute. `look_lab.py` renders one shot with several lighting, grading and material looks (comparison in `X:/.../previews/look-lab/`).
- **Later the same night:** `saturn5.py` (the Saturn V, the CSM, the LM), `lc39.py` (LC-39's mobile launcher), `lk700.py`,
  `lk.py`; `saturn1.py`'s "1b-tug" kind (the Saturn IB).

## Findings so far

- **A fresh start blurs less** (2026-12-03): the first frame a Blender process renders has less motion blur than the
  same frame rendered right after the frame before it (frames rendered in a run match each other, on any GPU). How much
  depends on what moves: in the Transtage countdown's frame 105, 0.6 % of the pixels off by up to 107 levels in 255.
  So `render_parallel.py`'s three slices can give a clip a one-frame jump in its blur where the second and third begin:
  in the lunar-orbit Gemini countdown's success, slice 2's first frame is off by up to 15 levels (0.02 % of the
  pixels), slice 3's not at all (the frames before them, rendered in a run both ways, match exactly). The farm renders a
  shot in one run, so the final pass on the farm leaves none.
- **Speed:** EEVEE renders on the GPU, which runs at 97-99 % (380 W) while it does; Task Manager's
  default GPU graph doesn't show it, so the machine looks idle. Blender prepares each frame on one
  CPU thread, so three processes on slices of the frames still gain a little. What counts is the
  GPU's work: volume tile 4 at 1920 × 1080 (tile 2 at the game's size) and 24 samples take 0.64 s a
  frame instead of 1.4 s, the published frame within one level in 255. A 6 s clip: 68 s to render,
  about 60 s to publish (was 3 + 3 minutes). PNG compression and persistent data made no difference.
- **Lighting:** the physical sky (`MULTIPLE_SCATTERING`) runs at strength ~0.12 beside a sun lamp
  of ~3; its own sun disc is off, or it lights the scene a second time from its own direction.
- **Volumes:** EEVEE scatters light once, so thin steam renders darker than the sky behind it (a
  sun `volume_factor` of ~3 makes up for it), and volumes live in a coarse grid along the view, so
  detail under a metre comes out blocky (a custom volume range round the subject helps; render at
  full size). Large volumes are fine: the pad cloud billows convincingly, and it holds steady as the
  camera moves. Emission in a volume lights empty space too: multiply it by the density's mask. A
  light that rises past a volume can light it up in two frames (a pop): keep moving lights' volume
  factor low. Dark smoke must absorb (`Absorption Color` below white), or it reads as pale haze.
- **Far away in orbit scenes:** a camera's near clip of 5 cm made solid surfaces thousands of
  kilometres off take the background's depth and vanish (the sun's disc); 50 cm keeps them
  (`earth.build` sets it). The real half-degree sun is a few pixels: drawn about three times
  larger, as glare shows it. The Earth casts no shadow (its shadow maps can't cover it).
- **Stale matrices:** an object's `matrix_world` isn't current until `view_layer.update()`. Reading
  the globe's position before it put the Earth at the origin (the camera inside it, the Earth's
  inside filling every frame); reading a coupling's before it misplaced a leak. Update first.
- **Bmeshes are single-use:** `common.mesh_object` frees its bmesh; build one per object.
- **Cloth parachutes** (`recovery.cloth_canopy`): Blender's cloth with the hem and vent rim pinned, a
  shape key opening it from a gathered bag, "dynamic mesh" on (else its rest shape stays the bag's and
  the fabric stretches taut), a wind from below to fill it (pressure does nothing on an open canopy).
  Cloth simulates in world space, so it runs on a still copy 60 km below and the canopy seen takes its
  shape through geometry nodes (Object Info, original space). `recovery.preroll(n)` steps every frame
  once the keys are set: each render process starts part way through the clip.
  **Since 2026-12-05 the mains wear the user's Viking parachute** (`recovery.viking_canopy`, the user: "we should use
  that in our descent and splashdown clips"): its canopy only (from `viking_cache.blend`), the disk's rim at the
  clip's radius and the skirt on the clip's own lines, the model's inflated shape the basis and its streaming shape
  the `closed` key, so `key_fill` and every call site work unchanged, in each clip's own colours. `LW_VIKING_CHUTE=`
  brings the cloth back. Mercury's splash hangs its own model's ring-sail main instead (`recovery.model_canopy`,
  `CANOPY = "mercury"`: its gores in their orange and white, a gathered `closed` key made from it).
  **Since 2026-12-14 the mains are real cloth** (`real_chute.py`; the user approved the private Realistic-Parachute and
  Realistic-Triple-Parachute models: "integrate the new parachutes in all our clips that use parachutes"). It runs
  their simulation (`chute_sim.py`, read from `R:\LaunchWindow\3d-models\Realistic-Parachute\scripts`, so building
  these clips needs that repo): canopy, lines and riser in one cloth mesh, the riser's foot pinned, pressure and a
  wind from below holding it open. `cloth_canopy` hands one out while `recovery.REAL_CHUTE` is on (`LW_REAL_CHUTE=0`
  gives the Viking canopy back); Apollo's descent sets `recovery.TRIPLE` for the cluster of three, kept apart by
  repelling fields. The clips are unchanged: `key_fill` only records the fill, and `preroll` turns the fills into the
  cloth's keys and bakes it (the .blend carries the cache to the farm). From the fills: the deployment (bag, streaming
  lines, the canopy opening), a partial fill held partly streamed, a streamer, and a collapse in the air (the fill
  below 0.6 of its most: pressure off, back to streaming). A landing clip names its touch (`real_chute.ground`);
  there the air stops and a downward breeze lays the canopy over in the clips' last 2 s. The shown canopy follows the
  root's place, not its tilts (the old slump keys no longer apply). Simulated at 8 m (6 m for the triple) and scaled to
  the clip's radius. Findings: 60 km down, single floats made the cloth sag (1 km now); self-collision crumpled it
  in the air; a 3D clip's still build takes 1 to 10 minutes for the bake.
  Not changed (to review): every drogue (`recovery.parachute`'s rigid dome), Biosatellite's rigid main in
  `biosat_return._chutes`, and `planets.py`'s canopies over the Venus and Mars descents (Mars 2's is Viking's
  closest cousin).
  Apollo's three splay 46 degrees instead of 34 (the fuller canopy). *(To review: the canopy is taller than the
  cloth's, so Luna 15's opening crops its top, and the collapsed canopy after a soft landing stands as a tall
  streamer, as the cloth's gathered bag did.)*
- **The far Earth** (above `earth.FAR`, 2,000 km): EEVEE's depth buffer can't resolve a globe
  tens of thousands of km off; its screen-space passes drew the sphere's facets as hexagons, then a
  seam with the far hemisphere's city lights showing through. `earth.build` draws it a thousandth
  the size and distance (the air shader scales back to true metres), and drops the fine cloud
  fields, which only alias from there. Moving a globe: `earth.key_moved`, which moves the air
  shader's centre too.
- **Euler flips smear through a spin** (2026-12-07, the user's report on Pegasus's preparations): a clip that keys an
  aim every frame as `to_track_quat(...).to_euler()` gets the same orientation as -180 degrees one frame and +180 the
  next (or as the other of an Euler's two solutions). Each frame's pose is right, but motion blur turns the object
  through the whole spin between them, smearing the picture. Pegasus's camera hit it once its shots turned with the
  user's LC-37B (its heading across -Y). `launch_clip.render_frames` (and `render_still`) now run
  `unwrap_rotations()` first, which makes every object's per-frame Euler keys continuous; `LW_WRAPCHECK=<file.jsonl>`
  only lists the keys it would rewrite, per shot, and renders nothing. Quaternion keys flip too: Blender hands a
  matrix's quaternion back with w >= 0, so anything keyed from a matrix each frame (`vostok_flight.keyed` and most
  spinning craft) changes sign past half a turn, and the blur spun it through a whole turn; `unwrap_rotations` negates
  such a key as well. `basecheck.py` compares whole frames only, so it can't see either fix: the wrap scan can.
- **A probe's spin is one rate across its clips** (2026-12-07, the user: the spin came and went between clips): a
  spin-stabilized probe turns at one rate from its spin-up to its last clip; Ranger's coast and approach take it from
  `ranger_space.SPIN` (0, Ranger's slow roll, for everyone else). Slow turns for interest (Lunar Orbiter) are fine.
- **Near-cuts read as stutters** (2026-12-07, the user: "it doesn't read as a cut to the viewer but like a stutter"): two
  clips that play back to back and end and open on nearly the same picture. Found by comparing every cut's frames
  (X:\...\replay-3d\tools\cutscan.py, sheets by cutsheet.py). Fixed at render time in `launch_clip`:
  `restation(clip)` gives the orbit chain's shared shot (`mercury_space.orbit_clip`, tagged `lw_station`) a station per
  clip (`STATIONS`, by the name's ending; neighbours differ), and `recut_countdown(clip)` turns and moves in a
  countdown's last shot (from its last cut; `RECUT`, `RECUT_OF`), so the launch keeps its opening. By hand:
  `lunar_trip.MOON_STATIONS` (lunar orbit insertion, lunar orbit, TEI), the LM jettison from the LM's end
  (`apollo_moon._pair_camera`), the soft landings (`vostok_flight.build_soft`), Viking's and Mars 2's surface clips and
  Pegasus's orbit, each opening from another side than the clip before ends on.
- **A craft model built off the origin** (2026-12-09, the user: the direct-ascent capsule floating over its adapter on the
  pad): `craft_models._glp_hold` re-parented a part to a new empty before Blender knew where that empty was, so a part
  built under the rocket took the rocket's height twice (the landing module 30 m up, out of the frame). Update the view
  layer before reading a world matrix you are about to re-parent under. `X:\...\replay-3d\tools\clipname\
  hold_probe.py` lists which clips such a fix moves.
- **Craft meet slowly** (2026-12-09, the user: "comes in way too fast and then brakes unrealisticly hard"): every
  closing-in, target approach and docking draws its gap from `approach.py`: a drift at a walking pace (3 m/s at most),
  braking gently (about 1 m/s^2) to a stop, and dockings from 3 m slowing to 0.3 m/s at contact (3.6 s). Its `RETIME`
  (applied in `ranger_space.drawn`) gives those clips their lengths and moved cues, so every module's main() and sidecar
  writer agree; the joint flights' slow glide is `mercury_space`'s `RV_*`. Checked by X:\...\replay-3d\tools\clipname\
  approach_probe.py (`probe_run.py <list> success,glitch,failure`: speed and braking per pair of craft).
- **Python in a Bash heredoc** mangles backslashes: write patch scripts to a file.
- **Colour:** emission brighter than the view transform's range bleaches to white, so flames and
  fire stay moderate in strength and saturated in colour; a see-through flame over blue sky turns
  pink unless its colour leans yellow.

## Open

**Which rocket a clip shows** (user, 2026-11-29): a configuration takes any rocket of its class
(`@rocket-1`) and the turn report doesn't say which flew, and a clip can't be made for every
choice. So a mission flown in history shows its historical rocket (Explorer 1: Juno I); one never
flown shows the simplest, cheapest rocket that can do it (a Redstone for a suborbital Mercury, not an
Atlas). The replay will sometimes show another rocket than the player's: accepted.
- The change from a 3D clip to the next step's drawn clip is jarring until the whole mission is 3D.

## Models kept outside the repository

Large or generated models live beside the renders, under `X:/Video/LaunchWindow/replay-3d/models/`, never in git:

- `berkut-suit/`: the Berkut, the cosmonauts' spacewalk suit, the user's own rigged model (2026-12-09): `Berkut_Space_Suit.glb` (281,000 faces, the same 71-bone skeleton as the Gemini and A7L suits, carrying only `idle_loop_fit`; a stray `Icosphere`); `make_suit_cache.py -- berkut` builds `berkut_suit_cache.blend` (halved to 140,000 faces, every other action borrowed from the Gemini suit's file). astronaut.py's `SOVIET_EVA_SUIT`: voskhod_eva, lok_eva (the LOK's, the LK-700's and the 7K-OK's spacewalks) and lk_crew (the crossings between LOK and LK, Soyuz 4/5's) dress their walkers in it unless a clip set `DEFAULT_SUIT` (Apollo's A7L; `LW_APOLLO_SUIT=` now gives Apollo's walkers the stick figure, not the Berkut).
- `krechet94-suit/`: the Krechet-94, the cosmonauts' lunar suit, the user's own rigged model (2026-12-09): `Krechet-94-Suit.glb` (287,000 faces, the same skeleton, only `idle_loop_fit`; the stray `Icosphere`); `make_suit_cache.py -- krechet` builds `krechet_suit_cache.blend` (143,000 faces, the Gemini suit's actions borrowed). astronaut.py's `SOVIET_MOON_SUIT`: lander_moon.py sets da_moon's and apollo_moon's `CREW_SUIT` to it, so the LK's and the LK-700's flag, samples and moonwalk show it (before, the flag clips had the stick figure and the samples and moonwalk Apollo's A7L).
- `../animations/` (beside `models/`): the user's Mixamo downloads (Adobe, 2026-12-10; FBX without skin, 30 fps). Mixamo's terms
  allow them in rendered work but not passing the files on: they stay on `X:`, never in a repo, and are credited when the 3D clips
  ship. `Salute.fbx` (86 frames): make_suit_cache.py retargets it onto every suit as `salute_fit` (`retarget_mixamo`: the
  same bones under Mixamo's names; its T-pose rest lined up with the suits' A-pose bone by bone first), which the flag clips
  play after the push (da_moon's `build_flag`, all five).
  `Climbing Down Wall.fbx` (121 frames, not in place, the user's slow and careful settings): `climb_down_fit`, a loop
  0.98 m down at the suits' size, its hips moved so the feet that hold stay on their rungs (0.47 m apart: two rungs of a
  real ladder; the hands slide a little, as down a rail); astronaut.py's `climb` plays it, its phase set by the height
  climbed (`up`: backwards, climbing up), and `play(..., reverse=True)` plays any action backwards. Apollo's flag clip climbs it (da_moon's
  `_ladder_intro`). **Cuts, not transitions** (the user, 2026-12-10): a clip that chains the suits' animations cuts between
  camera shots (timeline markers bound to cameras), each shot ending before its animation would have to change, rather than
  blending one into the next; such clips may run longer (`approach.FLAG_LEAD`). The user names the clips to restructure.
  The slow walks (2026-12-11; Mixamo's *Overdrive* at its lowest, the user's: slower, for the Moon): `Walk With Briefcase.fbx`
  (`walk_briefcase_loop_fit`, a hand steady at its side: the flag's carry), `Start Walking.fbx`, `Standard Walk Loop.fbx`,
  `Stop Walking.fbx` (`walk_start_fit`, `walk_slow_loop_fit`, `walk_stop_fit`), retargeted with their travel on the feet (a loop's
  stride on the action as `stride_hips`, a start's or stop's distance frame by frame as `travel_hips`). astronaut.py's `walk`
  plays a loop by the distance walked, `stroll` plays start, loop and stop at their own pace (about 0.75 m/s) and returns the
  distances for the clip to move the walker by, `holding` lays one arm of another action over whatever plays (the flag's arm).
- `apollo-suit/`: an Apollo A7L-style suit, the user's own generation (2026-12-01) the same way as the Gemini suit below (from their own A-pose reference sheet, gold visor down), rigged with Action Forge on the same 71-bone skeleton (hands as mitten and thumb). `Apollo_A7L_space_suit_rigged_w_animations.glb` (286,000 faces, 18 animations: the Gemini set but `farm_harvest` and `push_loop` for `interact` and `hit_knockback`); `make_suit_cache.py -- a7l` builds `a7l_suit_cache.blend` (halved to 143,000 faces, `interact_fit` borrowed from the Gemini suit's file); astronaut.py's `suit="a7l"`, Apollo's crews' default.
- `titan-gemini/titan_gemini_cache.blend`: the user's Titan II GLV + Gemini (Launch-Window-3d `Titan-II-Gemini/`, 8fa7d36), built
  by `make_craft_cache.py -- titan`: the two stages, the adapter split at its equipment/retro joint (28.47 m), the capsule and its
  two hinged hatches; textures halved (stage 1 to 2048 x 4096). It packs four BlenderKit materials, all royalty-free (renders
  may use them, the files may not be passed on): *Metal Burnt* and *Metal Scratched White* by James Middleton, *Aluminium
  Brushed Worn* by Nikhil G Krishnan, *Crinkled Gold Foil* by KID (Ajay Anil). Credit them in `assets/CREDITS.md` when the
  clips ship.
- `lc19/lc19_cache.blend`: the user's Launch Complex 19 (Launch-Window-3d `Launch-Complex-19/`, 00b2de0), built by
  `make_craft_cache.py -- lc19`; procedural materials of its own, the apron's 8K maps halved.
- `r7-sputnik/r7_sputnik_cache.blend`: the user's R-7 8K71PS with Sputnik 1 (Launch-Window-3d `R7-Sputnik/`, 6064a27), built
  by `make_craft_cache.py -- r7`; its generated textures (outside git there, regenerated by its own script) at most 4096 a
  side (the core's 4096 x 12288 to 1024 x 3072).
- `baikonur/baikonur_cache.blend`: the user's Baikonur launch complex (Launch-Window-3d `Baikonur-Launch-Complex/`, 7573b89),
  built by `make_craft_cache.py -- baikonur`; the deck's and terrain's 8K maps halved. The terrain ends at +-2.5 km.
- `saturn-i/saturn_i_cache.blend`: the user's Saturn IB, both variants (Launch-Window-3d `Saturn-I/`, af2e4a1), built by
  `make_craft_cache.py -- saturn`; the service module's SPS nozzle split off, the 8K maps halved.
- `delta-g/delta_g_cache.blend`: the user's Thor-Delta G with Biosatellite 1 (Launch-Window-3d `Delta-G-Biosatellite/`,
  f3c0d1c), built by `make_craft_cache.py -- deltag`; the re-entry vehicle's thrust cone split off (`Biosat_RV_ThrustCone`),
  the 8K maps halved (the Castors' 4096 x 8192 to 2048 x 4096).
- `scout-b/scout_b_cache.blend`: the user's Scout B with the Orbiting Frog Otolith (Launch-Window-3d `Scout-B-OFO/`,
  4e779ea), built by `make_craft_cache.py -- scout`; its maps halved to 2048 round (the first stage's 4096 x 12288 to
  2048 x 6144).
- `pioneer-4/pioneer4_cache.blend` and `sputnik-2/sputnik2_cache.blend`: the user's Pioneer 4 (Launch-Window-3d
  `Pioneer-4/`, f3befa5) and Sputnik 2 with its fairing and adapter (`Sputnik-2/`, 5419d25), built by
  `make_craft_cache.py -- pioneer4` and `-- sputnik2`.
- `zond-5/zond5_cache.blend`: the user's Zond 5, the Soyuz 7K-L1 (Launch-Window-3d `Zond-5/`, d719645), built by
  `make_craft_cache.py -- zond5`; its 8K maps halved. Saved in its launch pose: each hinge's stowed angle is its
  `stow_deg`, the dish's its "Stowed" shape key (craft_models.zond5_set reads them).
- `r7-vostok/r7_vostok_cache.blend`: the user's R-7 Vostok (8K72K) with the Vostok spacecraft (Launch-Window-3d
  `R7-Vostok/`, 295e171), built by `make_craft_cache.py -- r7vostok`; the sphere's entry hatch cover cut out of it
  (`VK_SA_Hatch`: the landing blows it off), the tall maps at most 2048 x 6144.
- `atlas-agena/atlas_agena_cache.blend`: the user's Atlas-Agena B (Launch-Window-3d `Atlas-Agena/`, 76ed0d2: committed
  after the cache was built from the same file, so the cache is stamped with the file's time), built by
  `make_craft_cache.py -- atlasagena` as it is (its ice layer's `Frost` values at 0; craft_models sets them); the tall maps at most 2048 x 4096.
- `ranger-3/ranger3_cache.blend`: the user's Ranger 3 (Launch-Window-3d `Ranger-3/`, 4ca9ff0), built by
  `make_craft_cache.py -- ranger3`; saved in its cruise pose: each hinge's stowed angle is its `stow_deg`, each telescope
  section's travel its `stow_m` (craft_models.ranger_set reads them); the panels' maps 2048 x 4096.
- `thor-able/thor_able_cache.blend`: the user's Thor-Able I (Launch-Window-3d `Thor-Able/`, 0c4783f), built by
  `make_craft_cache.py -- thorable` as it is (its stack pose); the Thor's 8192 x 16384 maps and the Able's to 2048 x 4096.
- `luna-2/luna2_cache.blend`: the user's Luna 2 on its Block E (Launch-Window-3d `Luna-2/`, 633bc6a), built by
  `make_craft_cache.py -- luna2` as it is (its launch pose: whips folded, tapes coiled), the ribbon rigs' bone drivers
  kept; the Block E's 8192 x 4096 maps to 4096 x 2048.
- `gemini-suit/`: a Gemini-era spacesuit, the user's own generation (2026-11-30): TRELLIS.2 (MIT; its NVIDIA rasterizer dependencies research and non-commercial use) for the coarse mesh, Hi3D v1.0 (Hi3D Open License 1.0: outputs free to use and distribute) to refine it, rigged with Action Forge (a 71-bone Unreal-mannequin skeleton with fingers). Files: `Gemini_Space_Suit_A-Pose.glb` (unrigged), `..._Rigged.glb`, `..._Rigged_Animated.glb` (5 animations) and `..._Rigged_18_Animations.glb` (the one to use: walk, walk_carry, fixing_kneeling, interact, treechopping, jump_start / jump_loop / jump_land, death01, hit_knockback, laytoidle, sitting_enter / idle / exit, driving_loop, swim_idle_loop, idle_loop, consume). About 1 unit tall (scale it to 1.85 m); 700,000 faces; a stray helper `Icosphere` in the rigged files to delete on import. In use since 2026-11-30: make_suit_cache.py builds `gemini_suit_cache.blend` beside them (decimated to 140,000 faces, weights kept, textures packed, the actions kept for later), and astronaut.py's `build(..., suit="gemini")` dresses the walker in it, its arm and leg bones aimed along the stick figure's limbs (which the clips pose as before); the US crews' callers ask for it (gemini_space, eor_space, da_moon's `CREW_SUIT`), the cosmonauts' don't (lander_moon, lok_eva, lk_crew, voskhod_eva). Apollo's crews wear the user's A7L since 2026-12-01 (below, `apollo-suit/`; apollo_moon's `CREW_SUIT`, lok_eva's for the CSM's spacewalks, ae_lm through apollo_moon): the moonwalk, samples, rover, flag and spacewalks; `LW_APOLLO_SUIT=gemini` puts them back in the Gemini suit (the walk is to become a lope with hang time at the review). `LW_NO_SUITS` brings the stick figure back. The suit's own animations (astronaut.py's `free`, `play`, `walk`: the 18 actions as NLA strips, a walk's phase driven by the distance walked) pose it where the stick's limbs can't: the flag clips' walk up with the flag in hand (the carrying walk) and push, Apollo's moonwalk (kneeling at the glitch's trip, flat on its back at the failure's), the samples (kneeling for the rock) and the rover (seated, driving); and wherever a clip floats it (`pose(..., "float")`) the suit treads space in its swim loop, each walker at its own phase (`LW_NO_SUIT_FLOAT` for the aimed limbs alone).
- `moon-terrain-blenderkit/moon_surface_terrain.blend`: BlenderKit's *Moon Surface Terrain* by EB Adventure Photoscans (asset base id `a4ae4f6c-f6a0-486b-8bc7-c6dd6a6378b8`), free, BlenderKit's royalty-free licence: renders may use it, the file itself may not be passed on, so it stays here. Downloaded through BlenderKit's API (2026-12-01). One 1540 m tileable tile (610,000 triangles, 71 m of relief, a 4K colour and normal map). The landing sites' ground since 2026-12-01 (lunar_scan.py, below).
- `moon-rock-material-blenderkit/`, `moon-soil-material-blenderkit/`: BlenderKit's *Procedural Rock Moon* (Yuriy Madar) and *Moon* (antoine f), royalty-free, tried on the sites and not adopted (2026-12-01: too dark, and busy and repetitive near the camera).
- `nasa-apollo-soyuz/`: NASA's Apollo-Soyuz model, reference only.

## Sources

The wear maps (`textures/fetch_wear.py`): created using Scratches003, SurfaceImperfections013, SurfaceImperfections015 and Smear004 from ambientCG.com, licensed under the Creative Commons CC0 1.0 Universal License.

Juno I's shape and paint come from public-domain NASA photos of the Explorer 1 launch and a
side drawing on Wikimedia Commons (`File:Juno I.svg` by SpectraKo, CC0), whose proportions were
measured; nothing of either is copied in. Explorer 1's skin: NASA's description (sandblasted
stainless steel, white stripes on the instrument section).
