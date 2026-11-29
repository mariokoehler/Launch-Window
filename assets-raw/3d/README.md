# 3D replay clips (experiment, since 2026-11-29)

Can real 3D, rendered in Blender, replace the replay's EffectCraft clips? Nothing here is in the
game. The new clips replace the old ones only once **every** clip exists in the new style (user):
until then renders stay out of the repo, in `O:\Video\LaunchWindow\replay-3d\` (the user's backup),
and only what rebuilds them is committed here:

- `clean\`: the finished clips under the game's names
  (`<clip>-<variant>.webm`, 960 × 540, VP9 at 800 kbps like the game's) with the game's sidecar
  beside each (length, reveal, sound cues). Swapping a look in later is a plain copy into
  `assets/ui/replay/`. (The archival look's clips, from before the choice, are in
  `previewsrchival-look\`.)
- `frames\<clip>-<variant>\`: the rendered frames (1920 × 1080; volumes resolve better at full
  size, then the frames are scaled down). Throwaway: they render again.
- `previews\`: stills and tests.

**Watching them:** `start_replayer.cmd` passes the folder to the replayer
(`mvn -pl dev-tools compile exec:exec@replayer -Dreplayer.looks=O:\Video\LaunchWindow\replay-3d`);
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

A clip: `python assets-raw/3d/scripts/render_parallel.py explorer-1-launch success`, then
`python assets-raw/3d/scripts/publish_clip.py explorer-1-launch-success`: about 2 minutes.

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

## Findings so far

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

## Sources

Juno I's shape and paint come from public-domain NASA photos of the Explorer 1 launch and a
side drawing on Wikimedia Commons (`File:Juno I.svg` by SpectraKo, CC0), whose proportions were
measured; nothing of either is copied in. Explorer 1's skin: NASA's description (sandblasted
stainless steel, white stripes on the instrument section).
