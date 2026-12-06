# Shot list: Pegasus (batch 1, 2026-11-29; not built)

Missions: `pegasus-orbit` (6 clips) and `pegasus-extended` (1 more). Clips today:
`apollo-launch-preparations`, `apollo-countdown`, `apollo-launch`, `apollo-ascent` (shared with
22 Apollo missions), `pegasus-deployment`, `pegasus-earth-orbit`,
`pegasus-advanced-experiments-earth-orbit`. The drawn clips: Apollo's pad clips (`ap-`: the
boilerplate CSM under its tower), then the generic satellite's timelines with Pegasus (`pg-`), its
wings unfolding after the boilerplate leaves (`pegasus-wings.jsx`).

**What happened** (Wikipedia's Pegasus 1 and AS-103; NASA's Pegasus history page; NTRS
19650007038, 19660030608): three flights in 1965 (16 February, 25 May, 30 July) on the **Saturn I**
(Block II: eight H-1 engines on the S-I, six RL10s on the S-IV) from **Launch Complex 37B**
*(check the pad for all three)*. A boilerplate Apollo CSM and escape tower sat on top, Pegasus folded
inside the service module. The escape tower was dropped after staging; the boilerplate was
jettisoned about 804 s after lift-off; a minute later a motor began unfolding the two wings of
meteoroid-detector panels to a 96-foot span. Pegasus **stayed on the S-IV stage**: the orbiting
thing was the spent stage, its instrument unit and the satellite with its wings.

## A clip split (needs a decision)

The four pad and launch clips are Apollo's, so in 3D they would show one rocket for Pegasus (a
Saturn I) and for Apollo (a Saturn IB in Earth orbit, a Saturn V to the Moon). Proposal: give
Pegasus its own: rules in `replay-clips.json` for `pegasus-launch-preparations`, `-countdown`,
`-launch`, `-ascent` (drawn copies from Apollo's with `variant_of`, so the game is unchanged to the
eye), built in 3D as the Saturn I on LC-37B. Apollo's clips are planned with the Apollo missions.

## The new shared assets

- **Launch Complex 37** *(check against photographs)*: the pad and its launch pedestal, the
  umbilical tower with swing arms, the mobile service structure (rolled back for launch).
- **The Saturn I (Block II)**: the S-I's cluster of tanks (a central LOX tank and eight around
  it), eight engines, the fins, the S-IV, the instrument unit, the boilerplate CSM and its tower.
  The S-I carries over largely to the Saturn IB's first stage.

## 1. Launch preparations (`pegasus-launch-preparations`)

**3D:** morning *(check: the launch times)*; the service structure rolls back from the rocket;
fuelling as on Explorer: frost on the S-I's LOX tanks and on the S-IV (liquid hydrogen: heavy
frost, vapour pouring off it). Opens wide on the tower and rocket, closes along the S-IV.
- *Glitch:* a fill-line leak at a swing arm; frost stops, valve shuts, frost climbs on.
- *Failure:* fire at the S-I's base, the pad explosion (a much bigger rocket: scale the blast).

## 2. Countdown

**3D:** the swing arms pulling back one by one; vents; the last shot wide, holding.
- *Glitch (hold):* a swing arm stops half retracted; the count waits; it moves on.
- *Failure:* an early, rough start blows out the engine section: the pad explosion.

## 3. Launch

**3D:** the eight engines light in pairs *(check the sequence)*, hold-down, release; the rocket rises
past the tower, its fins catching the light; the exhaust cloud rolling along the pad.
- *Glitch:* a thrust dip on one engine, the climb slowing, recovering.
- *Failure:* engines die on one side, smoke, range safety, debris.

## 4. Ascent

**3D:** long lens from the ground, the rocket climbing and pitching; cut to high up: **S-I/S-IV
separation** (the retro and ullage motors flashing, the S-I falling away, six RL10s lighting with
their nearly invisible flame), then the **escape tower fires away** from the boilerplate.
- *Glitch:* the tower jettison late, or one RL10 late to light *(pick one)*: a wobble, steadied.
- *Failure:* the stages don't part cleanly; the S-IV lights into the S-I's interstage; break-up.

## 5. Deployment (`pegasus-deployment`)

**3D:** in orbit over the sunlit Earth; the boilerplate CSM separates and drifts away; Pegasus's
folded wings, standing up along the S-IV, **unfold** panel by panel, motor-driven, to 96 feet.
A big, slow, beautiful shot: the camera pulling back to frame the whole span.
- *Glitch:* one wing stalls half open, then completes (as the drawn clip).
- *Failure:* the boilerplate, not clear, falls back against the folded wings: they jam and buckle
  (Bullet).

## 6. Earth orbit (`pegasus-earth-orbit`)

**3D:** the S-IV with its wings passing over the Earth, the wings flashing as they catch the sun;
cut to a ground station (the Microlock station's successors: a Minitrack antenna field
*(check what tracked Pegasus)*).
- *Glitch:* the shadow pass and lost signal (as Explorer's).
- *Failure:* orbit decays: the wings tear off in the upper air, then the stage glows and breaks up.

## 7. Advanced experiments (`pegasus-advanced-experiments-earth-orbit`)

**3D:** Pegasus at work: close on a wing's detector panels, and **a micrometeoroid strike**, a tiny
bright flash on a panel *(a hypervelocity impact flashes; check whether that's fair at these
sizes)*; the wings slowly precessing in their tumble *(check: the NTRS thermal note says the stack
precessed)*.
- *Glitch:* a long night pass, low power; readings resume in the sun.
- *Failure:* the power fails: last pass in sunlight, the radio quiet.

## Open questions

1. **Split the clips** (above): Pegasus gets its own pad and launch clips (recommended), or Pegasus
   flies whatever rocket Apollo's clips show?
2. **The meteoroid flash:** a stylised but plausible touch; keep it, or leave the experiment to the
   call-outs?

## Defaults (if not answered)

The split (the rules and drawn copies are added when the 3D clips are built); the flash, small
and brief.

## Decided

Decided (user, 2026-11-29): the defaults: the split, and the flash.

## As built (in progress, 2026-11-29)

New shared assets: `scripts/saturn1.py` (Saturn I Block II: the clustered S-I with its banded oxygen
tanks, eight H-1s, eight fins; the S-IV, IU, adapter, boilerplate CSM, escape tower), `scripts/lc37.py`
(pedestal, the umbilical tower with five swing arms, the rolling service structure, the domed
blockhouse), `scripts/sat1_fx.py` (flames, vents, the S-IV's vapour, the deflector cloud, the cluster's
break-up), `scripts/pegasus_sat.py` (the centre section and two seven-panel wings that open like an
accordion).
- All seven clips scripted: `pegasus_pad.py` (with `pegasus_prep.py`, `pegasus_countdown.py`,
  `pegasus_launch.py`), `pegasus_ascent.py`, `pegasus_deploy.py`, `pegasus_orbit.py` (+ `pegasus_advanced.py`).
- The split is in the 3D look only: `clips/rules.json` gives Pegasus `pegasus-launch-preparations`,
  `-countdown`, `-launch`, `-ascent` (the replayer reads it from the look's folder); the game's
  `replay-clips.json` gets those rules (and drawn copies or none) only when the 3D clips ship.
- Decided alone: RL10 flames pale blue; the escape tower fires 1.4 s after staging in the same shot;
  the deployment's failure keeps the plan (the boilerplate drifts back into the wings); the orbit's
  station is Explorer's Microlock station standing in (unconfirmed what tracked Pegasus); the
  meteoroid flashes are 0.1 s sparks on random panels.
- Unconfirmed: the S-I's paint pattern, LC-37's arms and their order, the wings' panel layout.

**With the user's Pegasus model (2026-12-04):** it replaces ours in the deployment, the orbit and the advanced experiments (`craft_models.pegasus` through pegasus_sat.build, `LW_PEGASUS_MODEL=` for ours), on the Saturn IB model's SLA top (its datum). Each wing opens by its `deploy` (the restraints let go over its first tenth, the frames and scissor bars follow by the model's drivers); the forward restraint leaves with the boilerplate; the service module's aft bulkhead is cut away for it, as the model's fit check asks. The failure's jam is each inner frame's `hinge_offset` (the scissor bars follow); the meteoroid flashes land on its frames.

**LC-37B with the user's model (2026-12-06):** `lc37_model.py` replaces the stand-in pad in every Saturn I/IB clip
(Pegasus, Apollo 5's LM, the lunar Gemini's LPM, the Transtage, the tug; `LW_LC37_MODEL=` for ours).
- The model's frame is ours, unturned, lifted 10.37 m so its grade is at z 0: the Saturn's root at 10.37. Its tower
  stands on phi 315 (the stand-in's on 180): every pad shot is turned 135 degrees round the rocket and lifted with it.
- The swing arms follow the clips' arm keys (an empty per arm, a driver scaled to the model's 130-degree swing); the
  command module's arm shows only with a CSM on top. The service structure rolls the last 14 m to its park in the prep.
- Lift-off: the eight hold-downs swing clear.
- Apollo's Saturn V clips (LW_SAT_PREFIX apollo) keep the stand-in, and LC-39.
