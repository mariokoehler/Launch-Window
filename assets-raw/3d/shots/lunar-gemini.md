# The lunar Gemini proposals' Earth-orbit tests (#73-78)

Never flown: drawn from the user's mission art (`assets-raw/Mission Configuration/gemini_*`), with the Transtage's facts
(design.md §1.1). Scripts: `lunar_gemini.py` (the hardware), `lunar_gemini_space.py` (the clips), entry scripts `gtt_*`
(Gemini on the Transtage), `tts_*` (the Transtage alone), `glm_*` (Gemini with the propulsion module), `gda_*` (the
direct-ascent craft). Clips built: `gemini-transtage-*`, `gemini-high-orbit`, `gemini-high-orbit-return`, `transtage-*`
(launch to deployment, target approach, docking, undocking), `gemini-transtage-docked-hoi`, `gemini-lpm-*`, `gemini-da-*`
(launch to return, the reentry preparations).

**Decided alone** *(unconfirmed)*:
1. **The rocket:** a Titan IIIC for all four (atlas.py's "titan" kind with `LW_TITAN_TOP`: the core and solids, no
   Centaur, no shroud), the stack on the core; the Transtage stacks carry their own Transtage. The game lets the player
   pick the rocket; the 2D clips drew a generic one. Storable propellants: no frost, no venting. Lunar-orbit Gemini's
   flights and circumlunar Gemini's Transtage fly the three-stage Saturn IB instead (13).
   **The direct ascent flies the Saturn V** (the user, 2026-12-11: the game's direct-ascent stack, about 67,400 kg, lifts
   only on the Saturn V or the Nova to low orbit, and toward the Moon on the Nova alone): its pad clips at LC-39, its ascent and
   its deployment (`gda_prep`, `gda_countdown`, `gda_launch`, `gda_ascent`: apollo_pad.py's and apollo_ascent.py's with
   saturn5.py's `LW_SAT5_TOP=da`, the craft's landing module on the IU in the SLA's place, no escape tower; `gda_deploy`:
   sat5_lunar.py, the craft off the S-IVB), in Apollo's timings. **The lunar missions fly the Nova** (the user's model,
   Launch-Window-3d `Nova/`: the Saturn C-8 at its published lengths, fitted to LC-39A; 2026-12-11): `gemini-da-nova-*`
   (`gdn_*.py`, the look's rules) are the same clips with `LW_SAT5_KIND=nova` (nova.py, saturn5.py's interface): the craft on
   its retrograde module on the Nova's payload adapter, which stays on the S-IVB; the I/II interstage stays on the S-II
   *(it dropped on its own)*; LC-39A's arms and tail service masts held open clear of its wider stages (lc39_model.REST, the
   model's angles; the swing arms' heights left for the user's look, 2026-12-11); in the launch failure its first stage,
   wider than the launcher's opening, passes through the launcher's deck (sat1_fx.SHY: met, it was thrown out at 300 m/s).
2. **The propulsion module:** a silver flare 4.6 m across at its open end (gold inside), one big engine; the
   direct-ascent craft: a white ascent module (a frustum) on a wider landing module, dark panels, a small engine, no
   adapter. Sizes from the art.
3. **The high-orbit injection** (the 2D clip's timings): the burn 1.0 to 2.6 s; glitch cut at 1.6, relit 2.2 to 3.2;
   failure: the relight sputters and dies at 2.6. The heat-shield test's Transtage lets go 0.4 s after and drifts back.
4. **The high orbit:** the Earth far below (9,000 km); glitch: the attitude drifts from 2.0 and the thrusters catch it
   (3.4); failure: a slow tumble (the 2D clip's lost radio, without its rings).
5. **The trim:** tail first (0.6-1.8 s), the burn (2.0-2.6), nose first again (2.8-4.0); glitch: cut at 2.2, a second
   burn at 3.0; failure: the second sputters. It turns about its middle (the user, 2026-12-09: it turned about a point
   behind the engine bell; `middle()`, and `mercury_space.PIVOT` for the reentry preparations). **The direct-ascent
   craft's "Ascent module burn"** (`gemini-da-trim`, the user's, 2026-12-09) is its own story: the landing module lets go
   (0.6 s) and falls back, the ascent module burns (1.4-2.3 s; glitch: cut at 1.9, relit 2.8-3.2; failure: the relight
   sputters), the camera following it; the radio calls the burn (good, short, failed). From there it flies without the
   landing module: the coast to reentry and the reentry preparations ("da-asc"), which let the ascent module go.
   Its launch adapter (the model's, on the rocket's payload empty) lets go of it late in the deployment (4.2 s; glitch
   4.6; none in the failure), falling back (the user, 2026-12-09: it rode on to the end and was gone in the next clip).
   **The lunar-orbit Gemini's reentry preparations** (`gemini-lpm-reentry-preparations`, 3D only, the user's,
   2026-12-09: Gemini's own showed the wrong craft): the capsule on its propulsion module, which it lets go (the
   direct-ascent clip's drawn timings); the 3D look's `clips/rules.json` names it for the program.
6. **The return:** heat shield first over a big Earth (2,500 km: the moving Earth broke its air's shader, so it holds);
   glitch: drift from 2.0, a puff at 3.0 corrects it; failure: the puff misfires.
7. **The Transtage test:** Gemini's approach and docking with the Transtage's cone as the target, the nose seated 0.55 m
   into its funnel (`TT_SEAT`: it stopped at the rim, a gap showing; the user, 2026-12-09); the docked burn as the Agena's; undocking: the latches let go at 0.8 s (glitch: they hold, a second try at 2.2 works; failure: they hold
   again, Gemini jerks and stays).
8. **Gemini EOR's lander test** (#118; `lunar_gemini.py`'s "eor" and `langley()`, `eor_space.py`, `geo_*.py`; the user's
   art): Gemini (its capsule and retro section) on a white service module, the Langley lander in an open bay behind it,
   a flared skirt with dark panels and the engine aft. **On the Saturn IB** (the user, 2026-12-11: the stack, about 18.3 t,
   is past the Titan IIIC's 14.5 t; it was on the Titan IIIC as the others): saturn1.py's "1b-eor", an open cone *(ours,
   2.6 m)* from the IU to the skirt, the stack's Titan adapter left out; its pad clips at LC-37B and its climb Pegasus's
   (`geo_prep`, `geo_countdown`, `geo_launch`, `geo_ascent`), its deployment off the S-IVB (`geo_deploy`, sat_lunar.py).
   The lander: a round gold deck on
   four tanks, a seat with its back and console, the engine under it, four legs folded up. Its insertion (before the
   deployment in every EOR mission) is the stack still on the S-IVB, its J-2 burning (sat_lunar.py with `LW_SAT_INSERTION`,
   the deployment's scene, nothing parting; the user, 2026-12-10: it showed the craft alone, then on the rocket again). The crossings start
   outside: the astronaut floats over the bay's open side, tethered to Gemini's hatch, and drifts slowly down toward the
   lander, upright, feet first; the clip ends before it climbs in (the way back: the same drift up and away; glitch: a
   tumble at 2.2, steadied, on at 3.4; failure: the visor fogs at 3.0 and it drifts back; no hatch opens; the user,
   2026-12-10). The lander rises out of its bay's top (0.9 s; glitch: a second try at 2.2; failure: the latches hold),
   flies its engine test (0.8 to 3.4 s) and restart (to 2.2), comes back in (contact 1.8 s), and is cast off; its pilot
   is not drawn (`eor_space.PILOT`: the figure stood out through the shut canopy, the user, 2026-12-10); Gemini lets the whole trunk go for the way home (its equipment section's timing), seen side on, the trunk
   drifting across the view; in Earth orbit Gemini keeps its retro section through it, the retrofire coming next (riding
   inside the service module until then; at the Moon it goes home bare, the reentry next; the user, 2026-12-10). The descent and recovery are
   Gemini's own clips, by the look's rules (`gemini-descent-and-splashdown`, `gemini-recovery`).
9. **The S-IVB tug** (#119; `saturn1.py`'s "1b-tug" kind, `tug_*.py` through Pegasus's pad and ascent clips at LC-37,
   `tug_space.py`, `tugs_*.py`): the Saturn IB (the Saturn I's first stage, the S-IVB 6.6 m across and 17.8 m long with
   its one J-2, the instrument unit), the tug's nose a cone over its docking ring *(a guess)*, no Apollo and no tower. The
   cone pushed off at 1.8 s (the bolts at 1.0 in every variant; glitch: a second try at 2.3; failure: it stays on);
   Gemini EOR's approach and docking are Gemini's with the stack as the chaser, its nose into the ring; the burn to the
   high orbit is the heat-shield test's, the tug's J-2 burning, then letting go.
10. **To the Moon** (#120-126; `lunar_trip.py`, `lt_<gt|tt|lpm|da>_*.py`): the injection is the heat-shield test's burn (the
    same drawn timings; the Transtage lets Gemini go after, backing straight off 1.3 s before it turns about its middle, as the
    Centaur and the hydrogen stage do: they turned about their tails at once, through the craft; the user, 2026-12-10); the coasts and the flyby are Zond 5's, the lunar approach
    Ranger's, each with the craft through its hook; the Earth approach turns heat shield first over a big Earth and lets
    the adapter go (the propulsion module with it; the direct-ascent craft's modules). The re-entry from the Moon plays
    Gemini's re-entry (the look's rules). The direct-ascent craft burns for the Moon on its own engine *(the 2D clips gave it
    a hydrogen stage, left out)*. The lunar orbit (#124, #128) is Lunar Orbiter's scene with the craft;
    its injection turns the engine forward and brakes (1.0 to 3.6 s; glitch: cut at 2.35, relit 2.9; failure: the relight
    sputters), the burn for home the same aft (1.0 to 3.4; glitch: cut at 2.2, relit 2.7; failure: cut at 2.2). 
11. **The direct ascent's stack and its landing** (#126, #130; `lunar_gemini.py`'s "da-stack", "da-legs", "da-asc";
    `gds_*.py`, `da_moon.py`, `dam_*.py`, `lt_dasc_*.py`): the craft on a plain hydrogen stage (3.05 m, 9.1 m, two
    engines), which burns for the Moon and lets go. On the Moon the landing module has four legs. The powered descent
    starts engine first and pitches upright (glitch: it shudders, 1.95 to 3.2; failure: the engine stops at 2.8 and it
    aborts at 3.0, the ascent module and capsule climbing off). The landing touches at 2.6 (glitch: a hover, down at 3.4;
    failure: the engine dies over the ground and it lands hard, leaning). A figure walks out (the briefcase walk at its own pace, the flag in its right hand like a spear, as Apollo's; the user,
    2026-12-13: it carried it in both hands like a box; the same in Langley's and the LK's flag clips, da_moon.build_flag), plants the flag and salutes it (glitch:
    it falls and is planted again, then the salute; failure: it topples, no salute; the salute Mixamo's, 2026-12-10). The ascent module and capsule lift off at 0.6 (glitch: 1.6;
    failure: it dies at 2.4 and falls beside), climb to orbit, and fly home as their own craft (`-tei-asc`, `-tec-asc`,
    `-earth-approach-asc`, the ascent module let go before the air). *(Apollo's drawn stories; no legs or flag hardware is
    known for the proposal.)*

## 12. Gemini EOR's uncrewed flights (#138)

The empty Gemini's launch, ascent, insertion, deployment and orbit (`gemini-eor-empty-*`) and its approach and docking to the
tug (`gemini-eor-tug-approach-empty`, `-tug-docking-empty`) are the crewed clips' pictures under the empty copies' names
(`empty_as.py`, `geoe_*.py`; `LW_CLIP_AS` in launch_clip.render_frames): their drawn timings are the same and an empty capsule
looks the same from outside. Their sidecars are the crewed ones' copies. 
Its flights to the Moon and home (`lt_eor_*.py`; lunar_trip.py's "eor" top): the injection the tug's burn, docked (tugs_btm.py's
pictures under the injection's name: the same drawn timings), the coasts, the lunar orbit and its burns, the Earth approach letting the module
go; home without the lander (left in lunar orbit). The uncrewed copies (`-tli-empty`, `-tlc-empty`, `-lunar-approach-empty`,
`-lunar-flyby-empty`, `-loi-empty`, `-lunar-orbit-empty`) are the same pictures under their names (`geoe_*.py`). 
At the Moon (`eor_moon.py`, `eom_*.py`): the crossings, the lander out, its docking and its cast-off in lunar orbit are
eor_space.py's with the Moon below; the trunk let go on the way home is eor_space.py's with the bay empty; Langley's descent,
landing, flag, liftoff and ascent are da_moon.py's stories with Langley as the craft. Langley is one stage: it lifts off whole
and its abort climbs away whole *(as drawn in the user's art: check)*.

## 13. The three-stage Saturn IB (2026-12-03, user: "include the Saturn in the candidates")

The user's Saturn IB model's three-stage variant (its Centaur adapter, Centaur and shroud) flies the two lunar Gemini
programs the history ties to it (design.md §1.1, "The lunar Gemini plans' rockets"). The Earth-orbit tests keep the Titan
IIIC: their clips are shared with these programs' where they show no rocket. Its own clips, beside the game's (the
3D look's `clips/rules.json`):
- **Lunar-orbit Gemini** (`gemini-lpm-saturn-*`; saturn1.py's "1b-lpm", lunar_gemini.py's "lpm-centaur" stack): the
  Saturn IB with the Centaur on the S-IVB, the propulsion module and Gemini on the Centaur, no shroud (Gemini rode bare on
  its Titan II, and the module and capsule stand 8.3 m above the Centaur's top, the shroud only 6 m). The pad clips
  (Pegasus's at LC-37), the ascent (Pegasus's: the S-IB drops away, the S-IVB lights; nothing leaves the stack), the
  deployment (sat_lunar.py: the S-IVB with its adapter falls back, the Centaur's stack goes on; Ranger's timings), the
  parking orbit (the stack on its Centaur) and, in place, `gemini-lpm-tli`: the Centaur burns (the high-orbit injection's
  timings) and lets go 0.4 s after, as the direct-ascent craft's hydrogen stage. The propulsion module makes the lunar
  burns, as the Agena would have in the lunar-orbit plan. *(The plan launched the Centaur and the Agena on a Saturn IB and
  Gemini on a Titan II, to meet in Earth orbit; the game flies one launch, so Gemini rides the Saturn too. The real Saturn
  IB-Centaur could send far less than this stack to the Moon: the look, not the numbers. The game's rule for the rocket
  doesn't change: the player picks it.)*
- **Circumlunar Gemini's Transtage** (`transtage-saturn-*`; "1b-transtage"): the Transtage, with its docking cone, on the
  Centaur adapter in the Centaur's place, under the shroud: the game names the Transtage (its stage, its burn, its goals),
  and the plans would have launched it on a Titan or a Saturn IB. The shroud's halves swing open on their hinges after
  the S-IVB lights (5.0 s, where Pegasus's tower leaves; not in the failure) and fall behind. The deployment as above,
  the Transtage going on; from its Earth orbit on, the Transtage's own clips. Gemini still launches on its Titan II.
- **Break-ups** (the pad's and the ascent's failures): the adapter, the stack and the shroud go as one piece, as Pegasus's
  nose does (sat1_fx.GROUPS' "nose"); the shroud stays closed.
- **Model off** (`LW_SATURN_MODEL=`): a plain adapter cone, a silver Centaur with two RL10s (lunar_gemini.centaur), a
  white shroud in two halves; the model's sizes.
- *To review:* the S-IVB's tumble and push at the deployment (Ranger's numbers); the shroud's halves' swing; the Centaur
  burning in the TLI clip's framing (the camera pulls back for the 17.4 m stack); whether the Earth-orbit tests should
  fly the Saturn too (the game lets them).

## With the user's Titan IIIC model (2026-12-05)

- The Titan IIIC as 3C-9 flew it (`LW_TITAN3C_MODEL=` brings ours back) carries every lunar Gemini stack:
  `craft_models.titan3c` behind atlas.py's "titan" kind when the top isn't the Centaur. Its two stages sit under our
  `-core`, each solid under its `-boosters-srb<k>`, named as the Titan IIIE's, so the solids' jettison and the
  break-ups work unchanged. It is turned a quarter, as the IIIE is, its star-and-bar toward the pads' cameras.
- Its Transtage is lunar_gemini.transtage's, on the rocket and alone (`craft_models.transtage`). Its root is at the
  engines' exits, and the stage reaches 4.42 m up to the Sta 77 ring Gemini seats on. On the Titan it nests 2.5 m down
  in Stage II's skirt, where the deployment lifts it straight out (atlas.MODEL's back-off, as the Agena's). On the
  Saturn IB its ring sits on the adapter cone's, its engines inside. Alone it wears the model's docking cone.
- The stacks without a Transtage (lpm, da, eor) sit on Stage II's skirt ring, 1.8 m higher than on ours.
- *To review:* the core's top is the model's skirt, an open cup once the stack is gone; the lpm, da and eor
  stacks on a Titan IIIC without its Transtage (what the proposals flew is unsettled).

**With the user's Gemini lunar proposals (2026-12-06):** `craft_models.lpm`, `.eor`, `.langley`, `.direct` and `.tug`
replace ours (`LW_GLP_MODEL=` for ours; `lunar_gemini.LPM_MODEL`).
- Each stack's root stays at its tail, now the launch adapter's base: the adapter goes to the rocket's payload holder
  (the Centaur, with its spacer ring, for `lpm-centaur`) and stays there; in orbit it is left out. Gemini's capsule alone
  sits on each craft's rim (its PAYLOAD_INTERFACE's gemini_dz); its equipment and retro sections are hidden (each craft
  is its trunk). `LENGTH` follows the models.
- The LPM: the module's own engine exit (`lpm-engine`).
- The EOR stack is turned 180 deg about its axis (`GLP_YAW`, Gemini with it) so its bay opens where our clips send the
  lander (up in their views); the doors open in eor_space's clips (`eor_doors`); `eor-trunk` holds skirt, bay and
  service module. The lander rides upright out of the bay (`ll`) (its pilot on `ll-seat` once; not drawn since 2026-12-10).
  The trunk is moved under `eor-trunk` once that empty's world is known (built on the rocket it took the rocket's offset
  twice, 25 m up, and the pad, ascent and deployment showed Gemini and the lander without it; 2026-12-10).
- The Langley lander alone (`craft_models.langley`): legs out, canopy shut, its deck 0.30 m up so its seat sits where ours
  did; eor_moon's Moon clips use it as before.
- The direct-ascent craft: `gd-landing`, `gd-ascent` (at the model's split, 1.981 m: `lg.LAND_H`), the landing and
  ascent engines' exits; `da-stack` uses its retrograde module as the hydrogen stage (`hs`, its two exits;
  `lg.HS_TOP` the let-go). Its legs out for the Moon (pads 1.049 m below the base: `da_moon.FOOT`).
- The tug: the model's adapter and docking cone on the IU's top, its nose halves under our cone (pushed off as before,
  swinging open as they go: `tug_open`); `tug_space.RING` the model's docked nose depth (`TUG_DOCK`), `EOR_NOSE` the
  model stack's length.
- Not used: the LPM's and the others' RCS exits; the lander's canopy opening on the Moon.

LC-41 (2026-12-07): the Titan III's pad clips (the IIIE-Centaur's, and the IIIC's with the Transtage or a Gemini stack)
stand on the user's LC-41 (lc41.py, lc41_model.py) in place of lc12's stand-in, the 1966 pad with the IIIE's Centaur
frame, boom and 1975 sign when the Centaur flies. Its platforms are drawn back into the umbilical tower and the service
tower is parked north. The shots are turned a quarter turn, so the rocket stands before its tower with the service tower
aside, and raised with the pad; the tail shot looks over the transporter's railing. At lift-off the umbilical booms
swing open and the supports drop, both before the rocket rises.

**Clearances (2026-12-10, the user's):** the Titan's core turns only 3.3 s after the Transtage parts (`rs.DP_CLEAR`; its aft 2.7 m
sit inside the core's top), the Saturn IB's S-IVB 1.6 s after its upper stage (`sat_lunar.CLEAR`); the Centaur's spacer ring
sits under the propulsion module's adapter (`craft_models.lpm`: it stood on the adapter's top, inside the module, leaving a
0.3 m gap above the Centaur and a ring afloat in the adapter after the let-go).
