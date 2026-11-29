# 3D replay clips (experiment, since 2026-11-29)

Can real 3D, rendered in Blender, replace the replay's EffectCraft clips? Nothing here is in the
game. The new clips replace the old ones only once **every** clip exists in the new style (user):
until then renders stay out of the repo, in `O:\Video\LaunchWindow\replay-3d\` (`clips\` finished
WebMs with their sidecars under the game's names, `frames\` rendered frames, `previews\` stills
and tests). Only what rebuilds them is committed here.

- `scripts/`: everything is built by script, never hand-edited in a `.blend`, so it rebuilds
  headless: `blender -b --python assets-raw/3d/scripts/<script>.py -- <args>` (Blender 5.3).
  The same scripts run live through the Blender MCP for exploring (add `scripts/` to `sys.path`,
  `importlib.reload`).
  - `common.py`: meshes turned from a profile (`lathe`), prisms, boxes, beams; materials,
    among them `cylinder_mapped` (paint from a map wrapped round the object's Z axis).
  - `juno1.py`: Juno I with Explorer 1, from a side drawing (drawing units, 1400 for the whole
    21.2 m); parts named for animating (`juno1-booster`, `juno1-upper` spins, `juno1-explorer`).
  - `pad.py`: a 1950s Cape pad, loosely LC-26A.
  - `style_tests.py`: the three looks on the pad (`clean`, `night`; `archival` is `clean`
    graded by `grade_archival.py`, which runs in the system Python). **Chosen (user, 2026-11-29):
    the daytime `archival` look without grain** (`--no-grain`: grain is hard on the codec, 3x
    the size at the clips' bitrate and smeared; grain at playback, as a shader in the client, is
    to be tried once a whole mission plays).
  - `exhaust.py`: the flame (emission cones) and the pad cloud (a volume of noisy lobes, lit
    orange from inside by emission confined to the cloud); `liftoff_test.py` the lift-off still.
- `textures/`: maps and the scripts that draw them (`make_juno1_paint.py`; the "UE" is set in
  Work Sans, the game's own font).

## Findings so far

- **EEVEE is fast:** a 1920 × 1080 still at 128 samples takes about a second on the RTX 4090.
- **Lighting:** the physical sky (`MULTIPLE_SCATTERING`) runs at strength ~0.12 beside a sun lamp
  of ~3; its own sun disc is off, or it lights the scene a second time from its own direction.
- **Volumes (smoke, vapour, haze) are EEVEE's weak spot:** it scatters light once, so thin
  steam renders darker than the sky behind it (a sun `volume_factor` of ~3 makes up for it), and
  volumes live in a coarse grid along the view, so detail under a metre comes out blocky (a
  custom volume range round the subject helps). Large volumes are fine, though: the pad cloud
  (tens of metres) billows convincingly. Emission in a volume lights empty space too: multiply it
  by the density's mask. Emission brighter than the view transform's range bleaches to white
  (the flame's strengths are kept low for that). Open: the flame still reads thin.

## Sources

Juno I's shape and paint come from public-domain NASA photos of the Explorer 1 launch and a
side drawing on Wikimedia Commons (`File:Juno I.svg` by SpectraKo, CC0), whose proportions were
measured; nothing of either is copied in. Explorer 1's
skin: NASA's description (sandblasted stainless steel, white stripes on the instrument section).
