# Shot list: Orbiting Frog Otolith (batch 1, 2026-11-29; not built)

Missions: `orbiting-frog-otolith-orbit` (6 clips) and `orbiting-frog-otolith-extended` (no new
clips: its later seasons replay `ofo-earth-orbit`). Clips: `ofo-launch-preparations`,
`-countdown`, `-launch`, `-ascent`, `-deployment`, `-earth-orbit`. The drawn clips are the
generic satellite's timelines with OFO (`of-`), its booms swinging out after the push as
Explorer 1's whips do (`explorer-whips.jsx`).

**What happened** (Wikipedia's Orbiting Frog Otolith; David Darling's encyclopedia; Astronautix's
OFO page; NTRS 19720022405; launch listings at orbitalradar.com and keeptrack.space): launched
9 November 1970 at 06:00 UTC (**1 a.m. local: at night**) on a **Scout B** from **Wallops Island,
Launch Area 3A**. Two bullfrogs sat in a water-filled **centrifuge** inside the Frog Otolith
Experiment Package (built for an Apollo flight that slipped), with electrodes on their balance
nerves; the centrifuge gave them test accelerations in orbit. About six to seven days in orbit
(sources differ); never meant to be recovered. 133 kg. The catalogue lists two **"OFO despin
weights"** as their own objects (1970-094D and E): the spacecraft was spun up and then despun by
yo-yo weights *(an inference from the catalogue: check)*. The spacecraft's shape: *(check
against photographs)*.

## The new shared assets

- **Wallops Island LA-3** *(check against photographs)*: the Scout on its **rail launcher**, which
  tilts the rocket to its launch angle; the launcher's shelter; the island's flat marsh and the
  Atlantic beyond. Daylight.
- **The Scout**: four solid stages (Algol, Castor, Antares, Altair *(check Scout B's)*), slim, with
  fins and the first stage's jet vanes; a small heat shield over the payload.

## 1. Launch preparations

A solid rocket isn't fuelled on the pad, so Explorer's frost story doesn't apply.
**3D:** daylight (the real launch was at 1 a.m.); the shelter rolls back from the launcher; the launcher **raises the
Scout from horizontal to its launch angle** *(check: elevation near 80°)*; technicians' last
connections told by the umbilical. 
- *Glitch:* the launcher's elevation drive stalls part-way, a pause, then it climbs on.
- *Failure:* a fire in the launcher's base (a cable or a hydraulic leak) spreads to the Algol:
  a solid motor burning on the stand: a long, fierce, roaring fire rather than a blast.

## 2. Countdown

**3D:** the umbilical drops away; the rocket alone on its tilted rail; the Atlantic
behind; close on the nose, then wide, holding.
- *Glitch (hold):* the umbilical stays connected; the count waits; it drops.
- *Failure:* the first stage ignites early, before release: the rocket tears off its rail at an
  angle; range safety.

## 3. Launch

**3D:** the Algol lights: a solid's dense white plume and a huge bright smoke cloud lit from
inside; the Scout leaves the rail fast, angled out over the sea.
- *Glitch:* a thrust dip (a solid's chuff), recovered.
- *Failure:* the motor's case burns through: a side jet, the rocket turning, range safety.

## 4. Ascent

**3D:** long lens from the shore: four stages lighting in turn, each a new point of light; then high
up: the third and fourth stages, the heat shield off, the spinning last stage *(check: Scout's
fourth stage was spun up on a spin table)*.
- *Glitch:* a stage lights late; a wobble, steadied.
- *Failure:* a stage doesn't light: the stack coasts and falls back.

## 5. Deployment

**3D:** in orbit; the spacecraft separates from the burnt-out Altair; then the **despin: two
weights on cables unwind from the spinning spacecraft, flying out, slowing the spin, and let go**,
drifting off as their own small objects; the spacecraft settles.
- *Glitch:* one weight releases late: the spacecraft wobbles, then settles.
- *Failure:* a cable fouls: the weight wraps back round the spacecraft, which tumbles out of control
  (Bullet).

## 6. Earth orbit (also the extended mission's later seasons)

**3D:** the spacecraft over the Earth; then **inside**: the experiment package, the water-filled
centrifuge turning *(no frogs shown in detail: see the question)*; then a ground station hearing
it.
- *Glitch:* the shadow pass and lost signal.
- *Failure:* decay and a streak in the upper air.

## Open questions

1. **Inside the spacecraft:** a cutaway to the centrifuge is the clearest way to show what OFO did.
   Show the package (and how much of the frogs, if anything), or stay outside?
2. **The failure on the stand** for a solid rocket is a fire, not an explosion. OK?

## Defaults (if not answered)

The cutaway, with the centrifuge and its sealed water chamber, the frogs only as dark shapes; the
fire.

## Decided

Decided (user, 2026-11-29): the defaults, but **daylight** (a general rule: no night
launches): the cutaway with the frogs as dark shapes; the fire.

## As built (in progress, 2026-11-29)

New shared assets: `scripts/scout.py` (the Scout B: four solid stages, fins, the heat shield in halves),
`scripts/wallops.py` (the pad, the launcher boom that raises the Scout to 82 degrees, the shelter
shed that rolls sideways off it, the umbilical, the marsh and the sea), `scripts/ofo.py` (the
spacecraft with its octagon, four booms and two yo-yo weights; the experiment package with its
centrifuge for the cutaway), `scripts/wreck.py` (a generic ground break-up for any vehicle).
- All six clips scripted: `ofo_clips.py` (+ `ofo_prep.py`, `ofo_countdown.py`, `ofo_launch.py`,
  `ofo_ascent.py`, `ofo_deploy.py`, `ofo_orbit.py`).
- Decided alone: the preparations' sound is the servo (no fuelling); the stand fire lights the Algol
  and it burns on the rail, held; the countdown's failure tears the Scout off its rail at 45 degrees
  and range safety ends it at 6.3 s; the launch failure's burn-through is a side jet on the Algol;
  the frogs are dark shapes in the water.
- Unconfirmed: the launcher's and shelter's form, the spacecraft's details, the Scout's paint.

## The user's model (2026-12-02)

The user's Scout B with the OFO (Launch-Window-3d `Scout-B-OFO/`, 4e779ea) wears scout.py's and ofo.py's builds
(`LW_SCOUT_MODEL=` for ours):
- **Stations:** 25.1 m in all; each stage's interstage travels with the stage above it, so the Castor and the Antares
  fire from inside their own skirts. The heat shield, 0.86 m across, stands proud of the third stage; its halves are
  turned a quarter round to part along X, as ours.
- **The pad:** the countdown's nose shot follows the model's higher heat shield. Its umbilical plug is on its front,
  above "UNITED STATES", 9.6 m up: the umbilical, 12.7 m to it, lay over the boom from our plug shot's camera, so the
  model's plug shot looks up across it from the east, against the sky. It drops by falling aside to the south-east
  about its own line, 88 degrees, to lie on the ground (our Euler drop, or falling the other way, swung it through the
  launcher's boom). In the first pass the cable stood at the pad's
  origin, inside the rocket, and dropped from there: its matrix was read before Blender had worked it out. The
  launcher's rail runs half into the rocket and the fins dip into the turntable while the boom is down, both as with
  ours; the nose just touches the shelter's end wall while it is closed.
- **The ascent, three shots** (8.8 s, the glitch and the failure 9.0): from the shore, the Algol drops off and the
  Castor lights; *new*, beside it at the second staging, the same in every variant: the Castor burns out, the heat
  shield's halves swing off about their base edges, and the Antares lights inside its skirt (fire in the hole: gas
  bursts out of the joint, the spent Castor falls back with the flame reaching to its top); high up, the Antares burns
  out, the fourth stage is spun up, springs let it go and the third falls back (in every variant now: before, the
  third stayed on in the failure, and the Altair lit 0.14 m out of its spin table), then it lights. Both builds.
- **Scout's order** (Vought Heritage's Scout history, its pages "Sequencing the Flight Events" and "Stage
  Separation"): the heat shield was let go once the second stage had burned out, and the third lit shortly after; the
  first two stagings came apart as the upper stage lit, its blast breaking the diaphragm that held the two; the fourth
  stage was spun up, its clamp's bolts fired and springs pushed it off while the third's reaction motors backed away,
  and it lit 4.5 s after the signal. Before, our heat shield went in the high shot, as the Antares burned out. The
  ground shot still lights the Castor 0.15 s after the Algol lets go: from the shore, at 700 mm, it doesn't read.
- **The high shot had no heat shield** since it was built: the halves were let go of the fourth stage at its pose keyed
  for the last frame, 90 m up the path, so the first pass rendered the spacecraft bare from the cut. The halves now go
  in the staging shot, after frame 0 is set (`shield_off`).
- **The OFO:** the model's four whip antennas are the booms: stowed hanging down beside the Altair, they swing up to
  10 degrees below the horizontal (ofo.fold: 0 to 80 degrees). The yo-yo masses stay ours, on the octagon's side.

Wallops LA-3A (2026-12-07): with the Scout's model on, the clips stand on the user's LA-3A (wallops_model.py) in place of
our launcher, pad and shelter: the boom raises the Scout from lying to its 82 degrees on the clips' pivot, the shelter
slides back along the launch line (its doors rolled up), and at lift-off the clamps, the lower ring-pin and the umbilical
arms open as the rocket starts up. The countdown's ground umbilical keeps its own mast, moved clear of the turntable.
