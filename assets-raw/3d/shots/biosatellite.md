# Shot list: Biosatellite (batch 1, 2026-11-29; not built)

Missions: `biosatellite-orbit` (9 clips) and `biosatellite-extended` (1 more). Clips:
`biosatellite-launch-preparations`, `-countdown`, `-launch`, `-ascent`, `-deployment`,
`-earth-orbit`, `-deorbit-burn`, `-reentry`, `-descent-and-splashdown`,
`-advanced-experiments-earth-orbit`. The drawn clips are the generic satellite's timelines with
Biosatellite (`bs-`), its capsule coming home alone: the de-orbit burn turns it first
(`deorbit-burn.jsx`), the reentry (`reentry.jsx`: the glow, an oscillation for the glitch, a
break-up for the failure), the descent (`descent-and-splashdown.jsx`: drogue, main, splash; the
glitch's main streams then fills; the failure's never fills and the capsule sinks).

**What happened** (Wikipedia's Biosatellite 2; NASM's Biosatellite 2 object page; Britannica;
NTRS 19680018169, 20040114241): three flights on **Delta** rockets from Cape Canaveral
(**Launch Complex 17** *(check the pad and the Delta versions: G for 1 and 2, N for 3)*).
Biosatellite 1 (14 December 1966): **its retrorocket didn't fire** and the capsule was never
recovered. Biosatellite 2 (7 September 1967): 45 hours of biology and radiation experiments, cut
short by a storm in the recovery area and tracking trouble; the capsule separated, fired its
retrorocket, came down under a parachute and was **caught in the air by a US Air Force aircraft**
near Hawaii *(check: a mid-air snatch by a JC-130 or C-119 with a trapeze, as the film capsules
were)*. Biosatellite 3 (1969) carried a monkey for 8.5 days *(check before using; see the
questions)*. The spacecraft: a blunt recovery capsule riding on an adapter section *(check the
shape against photographs)*.

## The new shared assets

- **LC-17 and the Delta** *(check)*: the pad's service tower, the slim Thor-based first stage
  with its strap-on solids (on the later versions), the second stage, the fairing. Delta flies many
  later missions' probes: worth building well.
- **The capsule's return** (every capsule after this reuses it): a reentry's plasma sheath on a
  blunt heat shield (the orbit failures' glow, refined), parachutes (drogue, main: cloth simulation
  or a well-made rig; the main the user's Viking parachute's canopy since 2026-12-05, `recovery.viking_canopy`), the open ocean from the air, a recovery aircraft.

## 1-6. Pad to orbit

As Explorer's steps 1 to 6 with the Delta on LC-17 (frost on the first stage's LOX tank; the
service tower rolling back; the solids lit at lift-off *(check)*), and as the ground rules want:
- *Launch glitch:* a strap-on solid lights late: a thrust dip, recovered.
- *Launch failure:* the first stage's engine dies: smoke, range safety, debris.
- *Ascent:* ground long lens (the solids burning out and falling away), then high up: staging, the
  fairing halves peeling off the capsule. *Glitch:* a fairing half slow to clear; *failure:* the
  stages don't part.
- *Deployment:* springs push the spacecraft off the second stage, which backs away. *Glitch:* a
  hang-up, freed on a second try. *Failure:* the stage's thrusters push it back into the
  spacecraft.
- *Earth orbit:* the spacecraft over the Earth, cut to a ground station. *Glitch:* lost signal in
  the shadow. *Failure:* decay, a streak.

## 7. De-orbit burn (`biosatellite-deorbit-burn`)

**3D:** the capsule separates from its adapter (springs; the adapter drifts away), its attitude
jets puff and turn it base first, then the **retrorocket fires**: a short hard burn, the capsule
slowing, the Earth below.
- *Glitch:* the turn overshoots, the jets correct, then the burn.
- *Failure (history's own, Biosatellite 1):* **the retrorocket doesn't fire**: the capsule turns,
  waits, nothing; it drifts on in orbit, never coming home.

## 8. Reentry (`biosatellite-reentry`)

**3D:** the capsule base first into the upper air: a faint glow on the shield building to an
orange-white sheath, a trail streaming behind; the Earth's horizon rising; the glow dies, the trail
of ionised air fading.
- *Glitch:* the capsule oscillates, the glow spilling up its side; it steadies.
- *Failure:* the oscillation grows, it goes sideways into the glow and breaks up.

## 9. Descent and splashdown (`biosatellite-descent-and-splashdown`)

**3D:** under the clouds over the Pacific: drogue, then the main parachute blossoming; then, as
Biosatellite 2 ended, **an aircraft trailing a trapeze sweeps over the canopy and snatches it**,
reeling the capsule up behind it *(check the method)*.
- *Glitch:* the main streams, then fills late; the aircraft misses its pass; the capsule splashes
  down and floats (sea recovery as the backup *(check: did the capsule float?)*).
- *Failure:* the main never fills: the capsule hits the sea hard and sinks.

## 10. Advanced experiments (`biosatellite-advanced-experiments-earth-orbit`)

**3D:** more orbits; the spacecraft in sun and shadow; inside, what the experiments needed: the
capsule's interior is not shown (see questions). Told by light and the call-outs.
- *Glitch:* a long night pass, low power, resuming in the sun.
- *Failure:* the power fails, the spacecraft goes quiet.

## Open questions

1. **The recovery:** show Biosatellite 2's mid-air catch (historical, spectacular, a new aircraft
   to build), or a splashdown as the step's name says (simpler; the ocean and floating capsule are
   needed anyway for later capsules)?
2. **Biosatellite 3's monkey** died soon after the flight. Keep the experiments abstract (no
   animals shown: recommended), or show the capsule's living cargo?

## Defaults (if not answered)

The mid-air catch for success, a splashdown for the glitch, sinking for the failure; no animals
shown.

## Decided

Decided (user, 2026-11-29): the defaults: the mid-air catch, no animals shown.

## As built (in progress, 2026-11-29)

New shared assets: `scripts/delta.py` (the Delta G: Thor with three Castors, the second stage, a
fairing in two halves), `scripts/lc17.py` (LC-26's parts scaled to the Delta: stand, mast, the service
tower on rails), `scripts/delta_fx.py` (flames, vent, vapour, pad cloud, break-up), `scripts/biosat.py`
(the adapter and the re-entry vehicle: heat shield, capsule, retro motor), `scripts/recovery.py` (the
ocean, parachutes, a generic four-engine transport with its catch rig), `scripts/space_fx.py` (a stack
breaking apart in space, small gas puffs; for every later space clip).
- All ten clips scripted: `biosat_pad.py` (+ `biosat_prep.py`, `biosat_countdown.py`, `biosat_launch.py`),
  `biosat_flight.py` (+ `biosat_ascent.py`, `biosat_deploy.py`), `biosat_return.py` (+ `biosat_orbit.py`,
  `biosat_advanced.py`, `biosat_deorbit.py`, `biosat_reentry.py`, `biosat_descent.py`).
- Decided alone: the re-entry vehicle rides heat shield forward with the retro motor on the shield,
  firing forward; a 35-degree pitch-down by the jets before the burn; the failure's igniter gives a
  click and a wisp, nothing more; the catch happens high (3 km), the glitch's and failure's endings
  are cut to a low shot by the sea; the glow is an orange shell over the shield plus a plasma trail.
- Unconfirmed: the retro motor's place, the spacecraft's details, LC-17's layout, the aircraft and
  its rig (no source names the aircraft for Biosatellite 2).

## The user's model (2026-12-02)

The user's Thor-Delta G with Biosatellite 1 (Launch-Window-3d `Delta-G-Biosatellite/`, f3c0d1c) replaces delta.py's
Delta and biosat.py's spacecraft in all ten clips (`LW_DELTA_MODEL=` for ours; Pioneer 6's Delta E wears it too, the
Thor-Able stays ours). What it changed:
- *The retro motor's place, settled:* the A-45 sits in a thrust cone on the re-entry vehicle's base, inside the adapter,
  firing aft (NASA's Biosatellite B press kit, 1967: separation, spin-up after 2.5 s, the A-45's ten-second burn,
  de-spin, the burnt-out cone dropped at 16 s; the air then turns the vehicle heat shield forward). The de-orbit burn
  flies the stack end for end: the adapter ahead, the vehicle's base towards it, the flame forward past the drifting
  adapter, the cone thrown off the base afterwards: "base first", as this list first had it.
- *Ascent, three shots (8.8 s; 9.0 the glitch):* the ground shot with the three Castors burning; a new one beside the
  rocket a minute up, the solids' flames dying and the three casings falling away, aft and outward, noses tipping out
  (the same in every variant); then the high shot as before, 1.8 s later. The press kit's order, compressed: the
  Castors burn out at 43 s and go at 70 s, the main engine stops at 2:27, the Delta E lights 3 s later, the fairing goes
  at 2:47. The Delta E's engine sits 1.5 m down inside the Thor's interstage, so the Thor drops faster and the second
  stage lights once it is clear.
- *The pad:* the Castors on the model's 1.80 m at 75, 195 and 315 degrees, its umbilicals towards LC-17's mast (no
  overlaps with the stand, ring or mast); the oxygen tank is forward in the Thor's taper (8.9 to 15.95 m), so the frost,
  the vapour and the vent are up there, and the countdown's vent shot with them.
- *The fairing* is turned a quarter round on the rocket, so its halves part across the high shot's frame as ours did.
- *Re-entry failure:* the vehicle is one mesh, so it is cut in three across its axis to come apart.
- *Advanced experiments:* turned side on (end on, the adapter's dark base read as a hole).
- *Earth orbit failure:* the model's whips are part of its adapter: they no longer burn off one by one.

**LC-17 with the user's model (2026-12-06):** `lc17_model.py` replaces the LC-26-based stand-in for the Delta G, Pioneer 6
and the Thor-Able (`LW_LC17_MODEL=` for ours).
- The model's frame is ours, unturned, lifted 5.40 m so its grade is at z 0: the rocket's root on the deck at 5.40. Every
  pad shot moves up with it; the wide shot 5 m more (over the deck's edge), the countdown's tail shot stands on the deck.
- The Delta: the 1965 tower, its post heads and three umbilicals; the prep's catwalks swing out to the rocket once the
  service tower has parked (it parks 85 m out along -Y). The Thor-Able: the 1958 mast instead, its own heads and swags.
- Lift-off: the cables drop off their plugs and go. The west guys stay hidden (they ran through the tower's path).
