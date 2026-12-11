"""The user's own craft models (the private Launch-Window-3d repo; render copies built by make_craft_cache.py, see the 3D
README) in place of our procedural builds, behind switches:
- `LW_GEMINI_MODEL` (default on; empty for gemini.py's and atlas.py's procedural Gemini and Titan II): the Titan II GLV +
  Gemini (2026-12-02), for `gemini.build` and `atlas._titan2`.
- `LW_LC19` (default on; empty for the LC-12 stand-in): Launch Complex 19 (lc19.py), the Gemini-Titans' pad.
- `LW_R7_MODEL` (default on; empty for r7.py's procedural R-7): the R-7 8K71PS with Sputnik 1 (2026-12-02). Its core
  and four blocks carry every R-7 of ours (r7.py's upper stages stay on its core's top); its fairing and Sputnik only
  the Sputnik's (`UPPER` "sputnik").
- `LW_BAIKONUR` (default on; empty for site1.py's Site 1): the Baikonur launch complex, Gagarin's Start (baikonur.py).
- `LW_SATURN_MODEL` (default on; empty for saturn1.py's procedural Saturn I/IB): the Saturn IB (2026-12-02), its two
  stages under every kind of ours, the two-stage Apollo variant's SLA, service module, command module and escape tower
  for Pegasus's boilerplate, the SLA alone for Apollo 5's (under our nose cone). The three-stage variant (2026-12-03): its
  Centaur adapter under the lunar Gemini stacks' kinds ("1b-lpm", "1b-transtage"), its Centaur under lunar-orbit Gemini's
  propulsion module (lunar_gemini.centaur, in space too), its shroud over circumlunar Gemini's Transtage.
- `LW_DELTA_MODEL` (default on; empty for delta.py's and biosat.py's procedural builds): the Thor-Delta G with
  Biosatellite 1 (2026-12-02): the Thor (in two at its tiles' seam), the three Castors, the Delta E and the fairing under
  delta.py's "delta" and "delta-e" kinds (the Thor-Able stays ours); the Biosatellite's adapter section, re-entry vehicle
  and its thrust cone (the A-45 retro-rocket) under biosat.py's.
- `LW_SCOUT_MODEL` (default on; empty for scout.py's and ofo.py's procedural builds): the Scout B with the Orbiting
  Frog Otolith (2026-12-02): its four stages and the heat shield's halves under scout.py's, the spacecraft and its four
  whip antennas under ofo.py's (the yo-yo masses stay ours: the model has none).
- `LW_PIONEER4_MODEL` (default on; empty for our gold cone): Pioneer 4 (2026-12-02), on the Juno II's last motor
  (juno1.py) and on the fourth stage in space (pioneer4_space.py), with its own despin weights in place of ours.
- `LW_SPUTNIK2_MODEL` (default on, and only with the R-7's model, whose core its adapter is fitted to; empty for r7.py's
  frame and two-half fairing): Sputnik 2 (2026-12-02), its adapter, satellite and one-piece fairing on the core.
- `LW_ZOND5_MODEL` (default on; empty for soyuz.py's procedural 7K-L1): Zond 5 (2026-12-02) for every `soyuz.build` of
  the "l1" kind but the Soyuz family's landing clips (vostok_flight.py keeps ours there, as the shared re-entry before
  them): its instrument compartment with the wings under our `-sm`, its descent module with the dish's boom under our
  `-dm` (moved down to the model's heat shield, `Z5_DM_Z`), its support cone (the nose) there too, as our adapter.
- `LW_VOSTOK_MODEL` (default on, and only with the R-7's model; empty for r7.py's and vostok_ship.py's procedural
  builds): the R-7 Vostok (8K72K) with the Vostok spacecraft (2026-12-03). For r7.py's "vostok" upper (never the
  Voskhod's): its core (the Block E's truss on it), its four blocks, its Block E under our `-blocke` and its one-piece
  fairing (`-vfairing-model`, its window over the sphere's entry hatch). For every `vostok_ship.build` but the
  Voskhod's: the instrument module under our `-module` (its four clamps following our straps' hinges), the sphere under
  our `-sphere` (its centre on ours), the entry hatch's cover under our `-hatch` (the landing blows it off).
- `LW_ATLAS_MODEL` (default on; empty for atlas.py's procedural Atlas-Agena): the Atlas-Agena B (2026-12-03) for atlas.py's
  "agena" kind (Ranger, Lunar Orbiter, Mariner 5, the Agena target vehicle, the Atlas-Agena's pad clips): the Atlas (in two
  at its adapter's base) under our `-core`, its booster section under `-boosters`, the Agena under `-agena`, its one-piece
  shroud too unless a wider payload keeps our halves (`atlas.build`'s `shroud_r`). Its ice layer (the materials' `Frost`)
  is full on the pad; the prep clip keys it as the tank fills (atlas.lox_levels), the space shots clear it (atlas.frost).
- `LW_RANGER_MODEL` (default on; empty for ranger.py's procedural Block II): Ranger 3 (2026-12-03), every part under our
  root, its hinges and the gamma-ray boom's telescope set by `ranger_set` (ranger.set_open, ranger.key).
- `LW_THORABLE_MODEL` (default on; empty for delta.py's procedural "thor-able" kind): the Thor-Able I (2026-12-03) for
  delta.py's "thor-able" kind (Pioneer 2's clips, the Thor-Able's pad clips): the Thor (in two at its cone's start) under
  our `-thor-body`, the blast band's two halves under new holders `-band-a`/`-b` on the Thor, the Able and its four X-248
  struts under `-stage2-body`, the X-248 under `-stage3-body`, the fairing's halves under ours (`thor_able`).
- `LW_LUNA2_MODEL` (default on, and only with the R-7's model; empty for r7.py's procedural Block E, cone and E-1, as
  Luna 3's clips keep, its E-2A too big for the model's fairing): Luna 2 on its 1959 Block E (2026-12-03), for r7.py's
  "luna" upper: the R-7 Vostok's core (its truss) and blocks, the model's Block E under our `-blocke`, its one-piece
  fairing under a new holder `-lfairing` there, its sphere (the whips and ribbon rigs on it) under our `-luna`, moved onto
  the sphere's centre (`luna2_upper`); `luna2_sphere` builds the sphere alone (the coast), `luna2_set` folds and unfolds it.
- `LW_LUNA3_MODEL` (default on, and only with the R-7's model; empty for ours): Luna 3's E-2A with its adapter and
  fairing (2026-12-05), on Luna 2's Block E with its sphere basket cut out: `luna2_upper`'s "e2a" branch for r7.py's
  "luna" upper with `LW_LUNA_PROBE=e2a`, `luna3_probe` behind luna3_probe.build (the clips' E-2A), `luna3_set`.
- `LW_APOLLO_LM_MODEL` (default on, with the CSM's; empty for ours): the Apollo LM-5 (2026-12-05) in saturn5.lm
  (`apollo_lm`: its descent and ascent stages under our holders, its legs by `apollo_lm_legs`), seated in the SLA by
  the model's own fit (`apollo_lm_seat`); its stations (LM_ASC_AT, LM_TUNNEL_TOP, LM_DS_BOTTOM) for the clips.
- `LW_APOLLO_CSM_MODEL` (default on, with the Saturn V's; empty for ours): the Apollo CSM (2026-12-05) in saturn5.build
  (`apollo_csm`: its service module, command module and tower under our holders), the free CSM's antenna out
  (`apollo_hga`), the command module alone for the re-entry and the recovery (`apollo_cm`, charred).
- `LW_MARS2_MODEL` (default on, with the Proton-K's; empty for ours): Mars 2 (2026-12-05) as mars2.orbiter's M-71
  (`mars2`, its wings by `mars2_set`), its descent module under its own main chute (`mars2_dm`), its station
  (`mars2_station`: the cover thrown off, the petals, the antennas, the arm and PrOP-M's walk by `mars2_surface`).
- `LW_VENERA9_MODEL` (default on, with the Proton-K's; empty for ours): Venera 9 (2026-12-05) as venera.build's 4V-1
  (`venera9`, its wings by `venera9_set`, its straps by `venera9_straps`), its descent vehicle for the entry
  (`venera9_dv`) and its lander for the descent and the landing (`venera9_lander`, `venera9_unpack`).
- `LW_VENERA7_MODEL` (default on, with the R7-Molniya's; empty for ours): Venera 7 (2026-12-05) as venera.build's
  "venera-7" (`venera7`: on its adapter on the Block L, or free with its lander leading), its panels (`venera7_set`)
  and straps (`venera7_straps`), the lander alone for the entry and the landing (`venera7_lander`, `venera7_canopy`,
  `venera7_char`).
- `LW_VENERA15_MODEL` (default on, with the Proton-K's; empty for ours): Venera 15 (2026-12-05) as venera.build's
  4V-2 (`venera15`), its adapter on the Block D; its panels, reflector wings, frames, booms and dish by `venera15_set`.
- `LW_PVM_MODEL` (default on, with the Orbiter's; empty for ours): the Pioneer Venus Multiprobe (2026-12-05) as
  pioneer_venus.build's multiprobe (`pvm`: the bus and its four probes, under the Orbiter's launch hardware), its
  clamps (`rest_loc`) swinging out in pvm_space, each probe alone for the entries and descents (`pvm_probe`, `pvm_char`).
- `LW_PVO_MODEL` (default on, with the Atlas-Centaur's; empty for ours): the Pioneer Venus Orbiter (2026-12-05) as
  pioneer_venus.build's orbiter (`pvo`), its own D-1A fairing, base ring, equipment cone and attach fitting on the
  Centaur (`pvo_shroud`, as Mariner 10's), its whips and boom by `pvo_set`.
- `LW_MARINER9_MODEL` (default on, with the Atlas-Centaur's; empty for ours): Mariner 9 (2026-12-05) as mariner4.build's
  "mariner-9" (`mariner9`: seated and turned as Mariner 6, in the Atlas-Centaur model's own fairing, its adapters
  staying on the Centaur), opening by `mariner9_set`, in Mars orbit by `mariner9_orbit`.
- `LW_MARINER6_MODEL` (default on, with the Atlas-Centaur's; empty for ours): Mariner 6 (2026-12-05) as mariner4.build's
  "mariner-6" (`mariner6`: turned 180 deg on the Centaur, in the Atlas-Centaur model's own fairing, its adapters staying
  on the Centaur), its panels and scan platform by `mariner6_set`.
- `LW_MARINER5_MODEL` (default on, with the Atlas-Agena's; empty for ours): Mariner 5 (2026-12-05) as mariner4.build's
  "mariner-5" kind (`mariner5`), its own one-piece shroud and adapter on the Agena (`mariner5_shroud`), its panels and
  sunshade by `mariner5_set`.
- `LW_PIONEER6_MODEL` (default on; empty for ours): Pioneer 6 with the Delta E's X-258, spin table and fitting
  (2026-12-05): `pioneer6_stack` for delta.py's "delta-e" kind on the Delta G model, `pioneer6_probe` behind
  pioneer6_probe.build, `pioneer6_set` for its booms and antenna.
- `LW_PROTON_MODEL` (default on; empty for proton.py's procedural Proton): the Proton-K with the Block D (Proton-K/,
  2026-12-04), turned a quarter (its fairings' split on our +-X, where the clips open ours): its stages under our `-s1`, `-s2`, `-s3` (the Block
  D's adapter staying on stage 3), the Block D under `-blockd`, and the head by payload: the L1 fairing and escape
  tower for the Zond, its planetary fairing for the Veneras and the pad, our halves for the payloads wider than that
  (the Lunas, the Mars craft). proton.py takes the model's stations; the flames' anchors sit on its exits.
- `LW_MOLNIYA_MODEL` (default on, with the R-7's): the R-7 Molniya (R7-Molniya/, 2026-12-04) for r7.py's "molniya" and
  "molniya-l" uppers: its core and blocks (`r7`'s `molniya`), its Block I, Block L, adapter and fairing (`molniya_upper`).
- `LW_MARINER10_MODEL` (default on, with the Atlas-Centaur's): Mariner 10 (Mariner-10/, 2026-12-04) as mariner10.build's
  (`mariner10`), unfolded on its own timeline (`mariner10_open`), in its own D-1A fairing on its stub (`mariner10_shroud`).
- `LW_JUNO2_MODEL` (default on; empty for juno1.py's procedural Juno II): the Juno II (Juno-II/, 2026-12-04) as
  juno1.py's `juno2` variant (`juno2`): the Jupiter's mesh as our `-booster`'s, the instrument compartment with the
  shroud on it, the cluster under `-upper` (the tub on a holder, as Juno I's); Pioneer 4 on stage 4's skirt.
- `LW_JUNO1_MODEL` (default on; empty for juno1.py's procedural Juno I): the Juno I with Explorer 1
  (Juno-I-Explorer-1/, 2026-12-04; not the Juno II, which keeps ours): the Redstone's mesh as our `-booster`'s, the
  guidance section on it, the tub unit under `-upper` (the tub on a holder: it stays on the guidance section when stage 2
  slides out), stage 4 with Explorer under `-explorer`. Its whips by the model's rigs, driven from our hinges
  (`juno1_satellite`).
- `LW_LO_MODEL` (default on, with the Atlas-Agena's): Lunar Orbiter 4 (Lunar-Orbiter/, 2026-12-04) as our `lo`, at
  its separation plane, its adapter on the Agena's forward face; its own one-piece shroud for the Atlas-Agena's
  (`lunar_orbiter_shroud`, through ranger_space's PAYLOAD hook); its hinges by `lunar_orbiter_set`.
- `LW_PIONEER2_MODEL` (default on): Pioneer 2, the Able probe (Pioneer-2/, 2026-12-04), as able_probe.build's `p2`
  (`pioneer2`): its root at the attach plane, as ours.
- `LW_SURVEYOR_MODEL` (default on, with the Atlas-Centaur's): Surveyor 3 (Surveyor/, 2026-12-04) as surveyor.build's
  `sv` (`surveyor`), its adapters on the Centaur, flying in the Atlas-Centaur model's fairing; its hinges by
  `surveyor_open`, `surveyor_collapse` and `surveyor_mirror`.
- `LW_PEGASUS_MODEL` (default on, with the Saturn's): Pegasus (Pegasus/, 2026-12-04) as pegasus_sat.build's (`pegasus`),
  its wings by each one's `deploy` (`pegasus_unfold`), the service module's aft bulkhead cut for it (PG_CUT).
- `LW_SOYUZ7K_MODEL` (default on; empty for ours): the Soyuz 7K-OK on its 11A511 (Soyuz 4 and 5; 2026-12-05):
  `soyuz7k` behind soyuz.build's "ok" kind (never the L1 or LOK), `soyuz_upper` for r7.py's "soyuz" upper on the
  Molniya model's core (the model's launcher is the R7-Molniya's); the family's shared landings keep our capsule.
- `LW_SATURN5_MODEL` (default on; empty for ours): the Saturn V SA-506 to its SLA (2026-12-05): `saturn5` behind
  saturn5.build, our CSM, tower and LM on it (saturn5.py's stations from the SLA up moved onto the model's seat).
- `LW_TITAN3C_MODEL` (default on; empty for ours): the Titan IIIC with its Transtage (3C-9; 2026-12-05): `titan3c` under
  atlas.py's "titan" kind with a lunar Gemini stack, `transtage` for lunar_gemini.transtage (on the rocket and alone).
- `LW_TITAN3E_MODEL` (default on; empty for atlas.py's procedural one): the Titan IIIE-Centaur (TC-4; 2026-12-04) for
  atlas.py's "titan" kind with the Centaur on top (not the Titan IIIC under the lunar Gemini stacks), turned a quarter
  (its solids on our +-Y, its front toward the pads' cameras): its two stages and the interstage under our `-core`, each
  solid under its `-boosters-srb<k>`, the Centaur and the shroud's holder under `-agena`, the shroud's halves
  (`-shroud-a-tc`/`-b-tc`, hinged on their own lines) under the holder; our chambers on its exits.
- `LW_LUNA17_MODEL` (default on; empty for ye8.py's rover and lunokhod.py): Luna 17 (Luna-17/, 2026-12-04), Luna 15's
  KT with the rover deck, four folding rails and Lunokhod 1, as ye8.build's rover kind (`luna17`: the KT's names as
  luna15's, the rover's root `lk`); the rails, lid, antenna, ninth wheel and wheels by `luna17_ramps`, `_lid`, `_hga`,
  `_odo`, `_spin`, the way off the deck by `luna17_path`.
- `LW_VIKING_MODEL` (default on; empty for viking.py's): Viking 1 (Viking/, 2026-12-05): the orbiter on its adapter
  (`viking`, seated on the Titan IIIE model's VTA as the model's gate proved), its deployment (`viking_deploy`), the
  entry vehicle (`viking_entry`), the descent's base cover under the open parachute and the lander (`viking_descent`),
  the lander alone (`viking_lander`) and its sampler (`viking_arm`).
- `LW_MERCURY_MODEL` (default on; empty for ours): the Mercury-Redstone MR-3 and the Mercury capsule (Mercury-Redstone/,
  2026-12-05): `mercury_capsule` behind mercury.build (Freedom 7, or the Atlas flights' variant), `mercury_redstone`
  behind atlas.py's "redstone" kind; the splash hangs the model's main (recovery.model_canopy).
- `LW_MERCURY_ATLAS_MODEL` (default on; empty for ours): the Atlas LV-3B (MA-6) and its capsule adapter (Mercury-Atlas/,
  2026-12-05): `mercury_atlas` behind atlas.py's "mercury" kind, the capsule on the model's seat.
- `LW_ATLAS_CENTAUR_MODEL` (default on; empty for atlas.py's procedural Atlas-Centaur): the Atlas-Centaur (AC-10, with
  Surveyor's fairing; 2026-12-03) for atlas.py's "centaur" kind, turned a quarter (its boosters on our +-X): the Atlas (in
  two at the interstage's base) under our `-core`, its booster section under `-boosters`, the Centaur with its four
  insulation panels (`-agena-panel1..4-model`, hinged at their feet) under `-agena`, the fairing's two halves (hinged at
  their feet, `-shroud-a-model`/`-b-model`) under a holder there, unless a wider payload keeps our halves. Its ice layer
  as the Atlas-Agena's (the cache's `Frost` value nodes).

The models are real scale, Z up, like ours, and their frames match ours: the Gemini's adapter base at 27.10 m in the
model is gemini.py's root, its heat shield 2.29 m above it (ours 2.3), its hatches on +X. The R-7's and the Saturn's
z = 0 is their engines' exits, as ours. Appended objects take our names as prefixes (`gm-capsule-model`,
`atlas-boosters-model`, `r7-core-model`, `sat1-s1-tail-model`, ...), so the clips' name-based code (the pad break-up's
groups, the ascent's staging) picks them up, while our own empties stay the parts that move.

Frost: the R-7's and the Saturn's prep clips frost the oxygen tanks (common._frost's `frost_level` node in our
materials). `frost(...)` grafts the same into a model's body material, on object-space z; r7.MODEL_FROST and
saturn1.MODEL_FROST list the sockets for r7_fx.frost_levels and saturn1.lox_levels.
"""
import math
import os
from pathlib import Path

import bpy
from mathutils import Matrix, Vector

MODELS = Path(r"X:\Video\LaunchWindow\replay-3d\models")
TITAN = MODELS / "titan-gemini" / "titan_gemini_cache.blend"
LC19 = MODELS / "lc19" / "lc19_cache.blend"
R7 = MODELS / "r7-sputnik" / "r7_sputnik_cache.blend"
BAIKONUR = MODELS / "baikonur" / "baikonur_cache.blend"
SATURN = MODELS / "saturn-i" / "saturn_i_cache.blend"
DELTA = MODELS / "delta-g" / "delta_g_cache.blend"
SCOUT = MODELS / "scout-b" / "scout_b_cache.blend"
PIONEER4 = MODELS / "pioneer-4" / "pioneer4_cache.blend"
SPUTNIK2 = MODELS / "sputnik-2" / "sputnik2_cache.blend"
ZOND5 = MODELS / "zond-5" / "zond5_cache.blend"
R7VOSTOK = MODELS / "r7-vostok" / "r7_vostok_cache.blend"
ATLAS_AGENA = MODELS / "atlas-agena" / "atlas_agena_cache.blend"
RANGER3 = MODELS / "ranger-3" / "ranger3_cache.blend"
THORABLE = MODELS / "thor-able" / "thor_able_cache.blend"
LUNA2 = MODELS / "luna-2" / "luna2_cache.blend"
LUNA3 = MODELS / "luna-3" / "luna3_cache.blend"
PIONEER6 = MODELS / "pioneer-6" / "pioneer6_cache.blend"
MARINER5 = MODELS / "mariner-5" / "mariner5_cache.blend"
MARINER6 = MODELS / "mariner-6" / "mariner6_cache.blend"
MARINER9 = MODELS / "mariner-9" / "mariner9_cache.blend"
PVO = MODELS / "pioneer-venus-orbiter" / "pvo_cache.blend"
PVM = MODELS / "pioneer-venus-multiprobe" / "pvm_cache.blend"
VENERA15 = MODELS / "venera-15" / "venera15_cache.blend"
VENERA7 = MODELS / "venera-7" / "venera7_cache.blend"
VENERA9 = MODELS / "venera-9" / "venera9_cache.blend"
MARS2 = MODELS / "mars-2" / "mars2_cache.blend"
MARS69 = MODELS / "mars-m69" / "mars69_cache.blend"
X15 = MODELS / "x-15" / "x15_cache.blend"
E154 = MODELS / "mig-e-154" / "e154_cache.blend"
GATV = MODELS / "gemini-agena-target" / "gatv_cache.blend"
GLP = MODELS / "gemini-lunar" / "glp_cache.blend"
APOLLO_CSM = MODELS / "apollo-csm" / "apollo_csm_cache.blend"
APOLLO_LM = MODELS / "apollo-lm" / "apollo_lm_cache.blend"
ATLAS_CENTAUR = MODELS / "atlas-centaur" / "atlas_centaur_cache.blend"
PROTON_K = MODELS / "proton-k" / "proton_k_cache.blend"
JUNO1 = MODELS / "juno-1" / "juno1_cache.blend"
JUNO2 = MODELS / "juno-2" / "juno2_cache.blend"
MARINER10 = MODELS / "mariner-10" / "mariner10_cache.blend"
MOLNIYA = MODELS / "r7-molniya" / "r7_molniya_cache.blend"
LUNA15 = MODELS / "luna-15" / "luna15_cache.blend"
TITAN3E = MODELS / "titan-3e" / "titan3e_cache.blend"
TITAN3C = MODELS / "titan-3c" / "titan3c_cache.blend"
SATURN5 = MODELS / "saturn-5" / "saturn5_cache.blend"
NOVA = MODELS / "nova" / "nova_cache.blend"                  # (nova.py loads it)
LRV = MODELS / "lrv" / "lrv_cache.blend"                     # (Apollo 15's rover: apollo_moon.lrv loads it)
LRV_ON = bool(os.environ.get("LW_LRV_MODEL", "1"))
SOYUZ7K = MODELS / "soyuz-7k" / "soyuz7k_cache.blend"
LUNA17 = MODELS / "luna-17" / "luna17_cache.blend"
VIKING = MODELS / "viking" / "viking_cache.blend"
MERCURY = MODELS / "mercury" / "mercury_cache.blend"
MERCURY_ATLAS = MODELS / "mercury-atlas" / "mercury_atlas_cache.blend"
LUNAR_ORBITER = MODELS / "lunar-orbiter" / "lunar_orbiter_cache.blend"
PIONEER2_PROBE = MODELS / "pioneer-2" / "pioneer2_cache.blend"
SURVEYOR = MODELS / "surveyor" / "surveyor_cache.blend"
PEGASUS = MODELS / "pegasus" / "pegasus_cache.blend"
GEMINI_ON = bool(os.environ.get("LW_GEMINI_MODEL", "1"))
LC19_ON = bool(os.environ.get("LW_LC19", "1"))
R7_ON = bool(os.environ.get("LW_R7_MODEL", "1"))
BAIKONUR_ON = bool(os.environ.get("LW_BAIKONUR", "1"))
SATURN_ON = bool(os.environ.get("LW_SATURN_MODEL", "1"))
DELTA_ON = bool(os.environ.get("LW_DELTA_MODEL", "1"))
SCOUT_ON = bool(os.environ.get("LW_SCOUT_MODEL", "1"))
PIONEER4_ON = bool(os.environ.get("LW_PIONEER4_MODEL", "1"))
SPUTNIK2_ON = bool(os.environ.get("LW_SPUTNIK2_MODEL", "1")) and R7_ON
ZOND5_ON = bool(os.environ.get("LW_ZOND5_MODEL", "1"))
VOSTOK_ON = bool(os.environ.get("LW_VOSTOK_MODEL", "1")) and R7_ON
ATLAS_ON = bool(os.environ.get("LW_ATLAS_MODEL", "1"))
ATLAS_CENTAUR_ON = bool(os.environ.get("LW_ATLAS_CENTAUR_MODEL", "1"))
PROTON_ON = bool(os.environ.get("LW_PROTON_MODEL", "1"))
JUNO1_ON = bool(os.environ.get("LW_JUNO1_MODEL", "1"))
JUNO2_ON = bool(os.environ.get("LW_JUNO2_MODEL", "1"))
LO_ON = bool(os.environ.get("LW_LO_MODEL", "1")) and ATLAS_ON
PIONEER2_ON = bool(os.environ.get("LW_PIONEER2_MODEL", "1"))
SURVEYOR_ON = bool(os.environ.get("LW_SURVEYOR_MODEL", "1")) and ATLAS_CENTAUR_ON
MARINER10_ON = bool(os.environ.get("LW_MARINER10_MODEL", "1")) and ATLAS_CENTAUR_ON
MOLNIYA_ON = bool(os.environ.get("LW_MOLNIYA_MODEL", "1")) and R7_ON
LUNA15_ON = bool(os.environ.get("LW_LUNA15_MODEL", "1"))
TITAN3E_ON = bool(os.environ.get("LW_TITAN3E_MODEL", "1"))
TITAN3C_ON = bool(os.environ.get("LW_TITAN3C_MODEL", "1"))
SATURN5_ON = bool(os.environ.get("LW_SATURN5_MODEL", "1"))
SOYUZ7K_ON = bool(os.environ.get("LW_SOYUZ7K_MODEL", "1"))
LUNA17_ON = bool(os.environ.get("LW_LUNA17_MODEL", "1"))
VIKING_ON = bool(os.environ.get("LW_VIKING_MODEL", "1"))
MERCURY_ON = bool(os.environ.get("LW_MERCURY_MODEL", "1"))
MERCURY_ATLAS_ON = bool(os.environ.get("LW_MERCURY_ATLAS_MODEL", "1"))
PEGASUS_ON = bool(os.environ.get("LW_PEGASUS_MODEL", "1")) and SATURN_ON
RANGER_ON = bool(os.environ.get("LW_RANGER_MODEL", "1"))
THORABLE_ON = bool(os.environ.get("LW_THORABLE_MODEL", "1"))
LUNA2_ON = bool(os.environ.get("LW_LUNA2_MODEL", "1")) and R7_ON
LUNA3_ON = bool(os.environ.get("LW_LUNA3_MODEL", "1")) and R7_ON
PIONEER6_ON = bool(os.environ.get("LW_PIONEER6_MODEL", "1"))
MARINER5_ON = bool(os.environ.get("LW_MARINER5_MODEL", "1")) and ATLAS_ON
MARINER6_ON = bool(os.environ.get("LW_MARINER6_MODEL", "1")) and ATLAS_CENTAUR_ON
MARINER9_ON = bool(os.environ.get("LW_MARINER9_MODEL", "1")) and ATLAS_CENTAUR_ON
PVO_ON = bool(os.environ.get("LW_PVO_MODEL", "1")) and ATLAS_CENTAUR_ON
PVM_ON = bool(os.environ.get("LW_PVM_MODEL", "1")) and PVO_ON
VENERA15_ON = bool(os.environ.get("LW_VENERA15_MODEL", "1")) and PROTON_ON
VENERA7_ON = bool(os.environ.get("LW_VENERA7_MODEL", "1")) and MOLNIYA_ON
VENERA9_ON = bool(os.environ.get("LW_VENERA9_MODEL", "1")) and PROTON_ON
MARS2_ON = bool(os.environ.get("LW_MARS2_MODEL", "1")) and PROTON_ON
MARS69_ON = bool(os.environ.get("LW_MARS69_MODEL", "1")) and PROTON_ON
X15_ON = bool(os.environ.get("LW_X15_MODEL", "1"))
E154_ON = bool(os.environ.get("LW_E154_MODEL", "1"))
GATV_ON = bool(os.environ.get("LW_GATV_MODEL", "1"))
GLP_ON = bool(os.environ.get("LW_GLP_MODEL", "1"))
APOLLO_CSM_ON = bool(os.environ.get("LW_APOLLO_CSM_MODEL", "1")) and SATURN5_ON
APOLLO_LM_ON = bool(os.environ.get("LW_APOLLO_LM_MODEL", "1")) and APOLLO_CSM_ON

SM_Z, CAP_Z, S2_Z = 27.10, 29.39, 20.80     # (the model's stations: the adapter's base, the heat shield, the staging plane)
S1_ENGINE_X, S1_EXIT_R = 0.74, 0.64         # (the LR87s on +-X, their exits at z 0)
S2_EXIT_Z = 18.60                           # (the LR91's exit, nested in the interstage)
RETRO_R, RETRO_Z = 0.52, 1.93               # (the four retro motors at 45 + 90k degrees, above the adapter's base)
OPEN_DEG = 100.0                            # (a hatch's "open": its hinge is checked to 110)


def append(path, names, prefix):
    """Appends objects `names` from `path`, renamed `<prefix><name>`; returns {name: object}. Children of appended
    objects keep their parents (the hatches stay the capsule's)."""
    with bpy.data.libraries.load(str(path), link=False) as (src, dst):
        missing = [n for n in names if n not in src.objects]
        if missing:
            raise KeyError(f"{path.name} lacks {missing}")
        dst.objects = list(names)
    out = {}
    for name, o in zip(names, dst.objects):
        o.name = f"{prefix}{name}"
        out[name] = o
    return out


def place(o, col, parent, loc=(0, 0, 0), yaw=0.0):
    col.objects.link(o)
    o.parent = parent
    o.matrix_parent_inverse.identity()
    o.location = loc
    o.rotation_mode = "XYZ"
    o.rotation_euler = (0, 0, yaw)


# --- the Gemini ---------------------------------------------------------------------------------

def gemini(col, parent, name, consts):
    """gemini.build's names and frame with the model's parts: `<name>` (the adapter's base), `-equipment`, `-retro` (with
    `-retro0..3` at the motors), `-capsule` (at the heat shield, `-nose` at its tip), `-hatch0/1` (the openings' centres:
    0 the pilot's on -Y, 1 the command pilot's on +Y)."""
    import common
    root = common.empty(name, col, parent)
    eq = common.empty(f"{name}-equipment", col, root)
    rt = common.empty(f"{name}-retro", col, root)
    for k in range(4):
        a = math.radians(45 + 90 * k)
        common.empty(f"{name}-retro{k}", col, rt, (RETRO_R * math.cos(a), RETRO_R * math.sin(a), RETRO_Z))
    cap = common.empty(f"{name}-capsule", col, root, (0, 0, consts.CAPSULE_AT))
    common.empty(f"{name}-nose", col, cap, (0, 0, consts.CAP_H))
    p = append(TITAN, ["Gemini_Equipment", "Gemini_Retro", "Gemini_Capsule", "Gemini_Hatch_Right", "Gemini_Hatch_Left"],
               f"{name}-model-")
    place(p["Gemini_Equipment"], col, eq)
    place(p["Gemini_Retro"], col, rt)
    place(p["Gemini_Capsule"], col, cap)                    # (its origin is the heat shield, like our capsule empty)
    p["Gemini_Equipment"].name, p["Gemini_Retro"].name = f"{name}-equipment-model", f"{name}-retro-model"
    p["Gemini_Capsule"].name = f"{name}-capsule-model"
    bpy.context.view_layer.update()
    for k, hn in ((0, "Gemini_Hatch_Right"), (1, "Gemini_Hatch_Left")):
        h = p[hn]
        col.objects.link(h)
        h.name = f"{name}-capsule-model-hatch{k}"
        h["lw_hatch"] = f"{name}-hatch{k}"
        bpy.context.view_layer.update()
        mid = sum((h.matrix_world @ Vector(c) for c in h.bound_box), Vector()) / 8
        e = common.empty(f"{name}-hatch{k}", col, cap)
        e.location = cap.matrix_world.inverted() @ mid
    return root


def hatch(k, name="gm"):
    tag = f"{name}-hatch{k}"
    return next((o for o in bpy.data.objects if o.get("lw_hatch") == tag), None)


def set_hatch(h, u):
    h.rotation_axis_angle[0] = math.radians(OPEN_DEG) * u


def key_hatch(h, f, u):
    set_hatch(h, u)
    h.keyframe_insert("rotation_axis_angle", index=0, frame=f)


# --- the Titan II GLV -----------------------------------------------------------------------------

TITAN_YAW = math.radians(104)   # (the stages turned so stage 1's "UNITED STATES" faces the pad shots' cameras; LC-19 is
                                # clearance-checked at this yaw, Launch-Complex-19/README.md)


def titan2(name, payload_z_setter):
    """atlas._titan2 with the model's stages: our meshes hidden, the model's under our `-boosters` and `-core` empties,
    the engines' exits (flames) moved to the model's, the payload's mount on the model's adapter base."""
    import common
    for nm in (f"{name}-boosters-body", f"{name}-boosters-band", f"{name}-core-body", f"{name}-core-seam",
               f"{name}-booster0", f"{name}-booster1", f"{name}-sustainer"):
        o = bpy.data.objects[nm]
        o.hide_render = True
    for k, x in enumerate((S1_ENGINE_X, -S1_ENGINE_X)):
        b = bpy.data.objects[f"{name}-booster{k}"]
        b.location = (x * math.cos(TITAN_YAW), x * math.sin(TITAN_YAW), 0.0)
    bpy.data.objects[f"{name}-sustainer"].location = (0, 0, S2_EXIT_Z)
    col = bpy.data.objects[f"{name}-boosters"].users_collection[0]
    p = append(TITAN, ["Stage1_Booster", "Stage2"], f"{name}-model-")
    place(p["Stage1_Booster"], col, bpy.data.objects[f"{name}-boosters"], yaw=TITAN_YAW)
    place(p["Stage2"], col, bpy.data.objects[f"{name}-core"], (0, 0, S2_Z), yaw=TITAN_YAW)
    p["Stage1_Booster"].name, p["Stage2"].name = f"{name}-boosters-model", f"{name}-core-model"
    payload_z_setter(SM_Z)


# --- frost on a model's oxygen tanks ---------------------------------------------------------------

def _math(nt, op, a, b=None):
    n = nt.nodes.new("ShaderNodeMath")
    n.operation = op
    for i, v in enumerate((a, b)):
        if v is None:
            continue
        if isinstance(v, (int, float)):
            n.inputs[i].default_value = v
        else:
            nt.links.new(v, n.inputs[i])
    return n.outputs[0]


def frost(mat, band, lox_azimuths=None):
    """common._frost grafted into a model's material, between its colour and its BSDF: frost over `band` (bottom, top, in
    the object's own z) up to the material's `frost_level` node. `lox_azimuths` (first, step; degrees): one material
    covering oxygen and kerosene tanks round the axis (the S-IB's): only the sectors round first + k * step frost.
    Grafted once per material (blocks sharing one share their frost). Returns the frost_level socket."""
    import common
    nt = mat.node_tree
    if "frost_level" in nt.nodes:
        return nt.nodes["frost_level"].outputs[0]
    bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    base = bsdf.inputs["Base Color"]
    if base.is_linked:
        color = base.links[0].from_socket
    else:
        rgb = nt.nodes.new("ShaderNodeRGB")
        rgb.outputs[0].default_value = base.default_value
        color = rgb.outputs[0]
    coords = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(coords.outputs["Object"], sep.inputs[0])
    if lox_azimuths is not None:                      # outside the oxygen sectors, the height lifted far above the band
        first, step = lox_azimuths
        phi = _math(nt, "ARCTAN2", sep.outputs["Y"], sep.outputs["X"])
        wave = _math(nt, "COSINE", _math(nt, "MULTIPLY", _math(nt, "SUBTRACT", phi, math.radians(first)), 360.0 / step))
        lift = _math(nt, "MULTIPLY", _math(nt, "LESS_THAN", wave, 0.0), 1000.0)
        comb = nt.nodes.new("ShaderNodeCombineXYZ")
        nt.links.new(sep.outputs["X"], comb.inputs["X"])
        nt.links.new(sep.outputs["Y"], comb.inputs["Y"])
        nt.links.new(_math(nt, "ADD", sep.outputs["Z"], lift), comb.inputs["Z"])
        sep = nt.nodes.new("ShaderNodeSeparateXYZ")
        nt.links.new(comb.outputs[0], sep.inputs[0])
    nt.links.new(common._frost(nt, coords, sep, bsdf, color, band, 0.5), base)
    return nt.nodes["frost_level"].outputs[0]


def _material(o, prefix):
    return next(m for m in o.data.materials if m and m.name.startswith(prefix))


def split(o, cuts, names):
    """`o` in pieces between the heights `cuts` (its own z), each a copy of it (its modifiers, materials and frame kept)
    named from `names` (one more than the cuts), linked where `o` is; `o` is removed. The pieces abut: no seam shows."""
    import bmesh
    edges = [None] + list(cuts) + [None]
    out = []
    for (lo, hi), name in zip(zip(edges, edges[1:]), names):
        c = o.copy()
        c.data = o.data.copy()
        c.name = c.data.name = name
        bm = bmesh.new()
        bm.from_mesh(c.data)
        for zc, keep_above in ((lo, True), (hi, False)):
            if zc is None:
                continue
            geom = bm.verts[:] + bm.edges[:] + bm.faces[:]
            bmesh.ops.bisect_plane(bm, geom=geom, plane_co=(0, 0, zc), plane_no=(0, 0, 1),
                                   clear_inner=keep_above, clear_outer=not keep_above)
        bm.to_mesh(c.data)
        bm.free()
        for cl in o.users_collection:
            cl.objects.link(c)
        out.append(c)
    bpy.data.objects.remove(o, do_unlink=True)
    return out


# --- the R-7 --------------------------------------------------------------------------------------

R7_BLOCKS = ("R7_Booster_B", "R7_Booster_V", "R7_Booster_G", "R7_Booster_D")   # at 0, 90, 180, 270 degrees: r7.py's 0..3
R7_CHAMBER = 0.47           # every block's four main chambers at (+-0.47, +-0.47) round its axis, their exits at z 0
R7_FAIRING_Z = 26.17        # the fairing's base, on the core's top plate (26.2; a 0.56 m well in it holds the antennas)
R7_SPUTNIK_Z = 26.33        # Sputnik's base on the plate; its sphere's centre 0.32 above
R7_SPHERE_UP = 0.32
R7_CORE_LOX = (19.6, 25.8)  # the oxygen tanks: the core's wide upper part, the blocks' cones (each object's own z)
R7_BLOCK_LOX = (8.6, 18.8)
R7_CLEAR = 2.2              # how far Sputnik rises out of the plate before its antennas may swing (the model's README)
WHIP_FOLDED, WHIP_SWEPT = math.radians(-12), math.radians(-35)    # r7.py's whips: as stowed, and swept back


def _drive_antenna(a, whip):
    """The model's antenna (`rotation_axis_angle[0]`, 0 stowed to its `deploy_deg`) follows our whip (`rotation_euler[1]`,
    stowed to swept back)."""
    full = math.radians(a.get("deploy_deg", 33.0))
    fc = a.driver_add("rotation_axis_angle", 0)
    d = fc.driver
    d.type = "SCRIPTED"
    v = d.variables.new()
    v.name = "w"
    v.type = "SINGLE_PROP"
    v.targets[0].id_type = "OBJECT"
    v.targets[0].id = whip
    v.targets[0].data_path = "rotation_euler[1]"
    d.expression = f"(w + {-WHIP_FOLDED:.6f}) * {full / (WHIP_SWEPT - WHIP_FOLDED):.6f}"


def r7(name, yaw, sputnik, vostok=False, luna2=False, molniya=False):
    """r7.build's packet with the model's blocks: our core's and strap-ons' meshes hidden, the model's under our `-core`
    and `-strapon<k>` empties, turned `yaw` about the axis (on the Baikonur pad its 225 degrees, else 0), the main
    chambers (the flames' exits) moved onto the model's. `sputnik`: the model's fairing under ours, its Sputnik under our
    `-sputnik` empty (turned with the core: the antennas stow in the core's well, which fits them at its own turn), each
    antenna driven by our whip k. `vostok`: the R-7 Vostok's core (its truss on it) and blocks, its Block E under our
    `-blocke` (ours hidden, its chamber, the flame's exit, moved onto the model's), its fairing there too
    (`-vfairing-model`; our halves hidden). `luna2`: the R-7 Vostok's core and blocks too, the Luna 2 model's Block E,
    fairing and sphere on them (`luna2_upper`). `molniya`: the R-7 Molniya's core (its truss on it) and blocks (its
    upper: `molniya_upper`, from r7.py). Returns [(frost_level socket, band)] for the core and the blocks."""
    core = bpy.data.objects[f"{name}-core"]
    col = core.users_collection[0]
    vk = vostok or luna2
    src, cn, blocks = (R7VOSTOK, "VK_Core", VK_BLOCKS) if vk else (R7, "R7_Core", R7_BLOCKS)
    if molniya:
        src, cn, blocks = MOLNIYA, "MO_Core", MO_BLOCKS
    names = [cn, *blocks]
    if sputnik:
        names += ["R7_Fairing", "R7_Sputnik"] + [f"R7_Antenna_{k}" for k in range(1, 5)]
    if vostok:
        names += ["VK_BlokE", "VK_Fairing"]
    p = append(src, names, f"{name}-model-")
    turn = Matrix.Rotation(yaw, 3, "Z")
    diag = ((1, 1), (-1, 1), (-1, -1), (1, -1))
    core.hide_render = True
    for o in core.children:
        if o.type == "MESH" and any(t in o.name for t in ("-core-chamber", "-core-vernier", "-core-band")):
            o.hide_render = True
    for k, (dx, dy) in enumerate(diag):
        bpy.data.objects[f"{name}-core-chamber{k}"].location = turn @ Vector((R7_CHAMBER * dx, R7_CHAMBER * dy, 0.0))
    place(p[cn], col, core, yaw=yaw)
    p[cn].name = f"{name}-core-model"
    for k, mn in enumerate(blocks):
        holder = bpy.data.objects[f"{name}-strapon{k}"]
        for o in holder.children:
            if o.type == "MESH":
                o.hide_render = True
        for j, (dx, dy) in enumerate(diag):
            bpy.data.objects[f"{name}-strapon{k}-chamber{j}"].location = (R7_CHAMBER * dx, R7_CHAMBER * dy, 0.0)
        place(p[mn], col, holder, yaw=-(k * math.pi / 2 + math.pi))   # (the holder is turned k * 90 + yaw + 180)
        p[mn].name = f"{name}-strapon{k}-model"
    if sputnik:
        fairing = bpy.data.objects[f"{name}-fairing"]
        fairing.hide_render = True
        place(p["R7_Fairing"], col, fairing, (0, 0, R7_FAIRING_Z), yaw=yaw)
        p["R7_Fairing"].name = f"{name}-fairing-model"
        sat = bpy.data.objects[f"{name}-sputnik"]
        sat.location.z = R7_SPUTNIK_Z + R7_SPHERE_UP
        for o in sat.children_recursive:
            if o.type == "MESH":
                o.hide_render = True
        place(p["R7_Sputnik"], col, sat, (0, 0, -R7_SPHERE_UP), yaw=yaw)
        p["R7_Sputnik"].name = f"{name}-sputnik-model"
        for k in range(4):
            a = p[f"R7_Antenna_{k + 1}"]
            col.objects.link(a)
            a.name = f"{name}-sputnik-model-antenna{k}"
            _drive_antenna(a, bpy.data.objects[f"{name}-sputnik-whip{k}"])
    if vostok:
        blocke = bpy.data.objects[f"{name}-blocke"]
        z0 = blocke.location.z                          # (r7.FAIRING_BASE: the Block E's empty on the core's top)
        for o in blocke.children:                       # our Block E's truss, body, band and chamber, the fairing's halves
            if o.type == "MESH":
                o.hide_render = True
        bpy.data.objects[f"{name}-blocke-chamber"].location = (0, 0, VK_BLOCKE_EXIT - z0)
        place(p["VK_BlokE"], col, blocke, (0, 0, VK_BLOCKE_Z - z0), yaw=yaw)
        p["VK_BlokE"].name = f"{name}-blocke-model"
        place(p["VK_Fairing"], col, blocke, (0, 0, VK_TOP_Z - z0), yaw=yaw)
        p["VK_Fairing"].name = f"{name}-vfairing-model"
    if luna2:
        luna2_upper(name, yaw, os.environ.get("LW_LUNA_PROBE") == "e2a")
    core_frost = frost(_material(p[cn], cn), R7_CORE_LOX)
    block_frost = frost(_material(p[blocks[0]], "MO_Booster" if molniya else "VK_Booster" if vk else "R7_Booster"),
                        R7_BLOCK_LOX)
    return [(core_frost, R7_CORE_LOX), (block_frost, R7_BLOCK_LOX)]


# --- the R-7 Vostok's upper stack and the Vostok ---------------------------------------------------

VK_BLOCKS = ("VK_Booster_B", "VK_Booster_V", "VK_Booster_G", "VK_Booster_D")   # (as R7_BLOCKS; the lower stack the same)
VK_BLOCKE_Z = 28.75         # the Block E's base on the core's truss (the separation plane)
VK_BLOCKE_EXIT = 28.20      # its chamber's exit, inside the truss
VK_TOP_Z = 31.73            # the Block E's rim: the instrument module's flange (its origin) and the fairing's base
VK_SA_Z, VK_SA_C = 32.86, 33.50     # the sphere's seat (its origin) and its centre
VK_TDU_EXIT = 30.43         # the retro-rocket's exit (inside the Block E's skirt on the stack)
VK_HATCH_PHI = 270.0        # the entry hatch's azimuth (behind the fairing's window)


def vostok(name, root, sphere, module):
    """vostok_ship.build's Vostok with the model's parts: our meshes hidden, the instrument module under our `-module`
    and the sphere under our `-sphere`, the sphere's centre on ours, both turned about the axis so the entry hatch is
    where ours is (`root["lw_model_yaw"]` keeps the turn: r7.py turns the ship back on the stack, the hatch behind the
    fairing's window); the hatch's cover under our `-hatch` (the landing blows it off); the four clamps
    (`-module-model-clamp<k>`) following our straps' hinges (`-strap<k>`, swung open by the modules' separation); our TDU
    (the retro flame's parent, its exit 0.45 below it) moved onto the model's."""
    for o in root.children_recursive:
        if o.type == "MESH":
            o.hide_render = True
    col = root.users_collection[0]
    h = bpy.data.objects[f"{name}-hatch"]
    yaw = math.atan2(h.location.y, h.location.x) - math.radians(VK_HATCH_PHI)
    clamps = [f"VK_Clamp_{k}" for k in range(1, 5)]
    p = append(R7VOSTOK, ["VK_PO", "VK_SA", "VK_SA_Hatch"] + clamps, f"{name}-model-")
    zc = sphere.location.z
    place(p["VK_PO"], col, module, (0, 0, zc - (VK_SA_C - VK_TOP_Z)), yaw=yaw)
    place(p["VK_SA"], col, sphere, (0, 0, VK_SA_Z - VK_SA_C), yaw=yaw)
    place(p["VK_SA_Hatch"], col, sphere, (0, 0, VK_SA_Z - VK_SA_C), yaw=yaw)
    p["VK_PO"].name, p["VK_SA"].name = f"{name}-module-model", f"{name}-sphere-model"
    lid = p["VK_SA_Hatch"]
    lid.name = f"{name}-sphere-model-hatch"
    bpy.context.view_layer.update()
    mw = lid.matrix_world.copy()
    lid.parent = h
    lid.matrix_world = mw
    for k, cn in enumerate(clamps):
        c = p[cn]
        col.objects.link(c)
        c.name = f"{name}-module-model-clamp{k}"
        _drive_clamp(c, bpy.data.objects[f"{name}-strap{k}"])
    bpy.data.objects[f"{name}-tdu"].location = (0, 0, zc - (VK_SA_C - VK_TDU_EXIT) + 0.45)
    root["lw_model_yaw"] = yaw


def _drive_clamp(c, strap):
    """The model's clamp (`rotation_axis_angle[0]`, 0 closed, opening outward to its `open_deg`) follows our strap's
    hinge (`rotation_euler[0]`, its swing outward) up to the clamp's own stop."""
    full = math.radians(c.get("open_deg", 40.0))
    d = c.driver_add("rotation_axis_angle", 0).driver
    d.type = "SCRIPTED"
    v = d.variables.new()
    v.name = "s"
    v.type = "SINGLE_PROP"
    v.targets[0].id_type = "OBJECT"
    v.targets[0].id = strap
    v.targets[0].data_path = "rotation_euler[0]"
    d.expression = f"min(s, {full:.6f})"


# --- Luna 2 on its Block E -------------------------------------------------------------------------

L2_SPH_ZC = 2.55            # the sphere's centre above the Block E's base (the separation plane, VK_BLOCKE_Z)
L2_SPH_ORIGIN = 2.533       # the sphere's origin: its flange's underside, on the basket's ring
L2_FAIR_Z = 2.32            # the fairing's origin: its base, on the Block E's rim (its tip 4.75)
L2_NOZZLE_R = 0.30          # the Block E's engine: its exit's radius (the exit at VK_BLOCKE_EXIT, as the Vostok's)
L2_HEAT_Z = 27.50           # the core's heat shield, a disc across the truss (the Block E's exhaust spreads out on it)
L2_WHIPS = [f"L2_Whip_{k}" for k in range(1, 5)]
L2_RIBBONS = ["L2_RibbonRig_1", "L2_RibbonRig_2"]
L2_SPHERE = ["L2_Sphere", *L2_WHIPS, *L2_RIBBONS, "L2_Ribbon_1", "L2_Ribbon_2"]


def luna2_sphere(col, parent, prefix, yaw=0.0):
    """The model's sphere, its whips and ribbon rigs on it, under `parent` with its centre on the parent's origin, folded
    (`luna2_set`). The rigs' bones follow their `deploy` by drivers, which the cache keeps."""
    p = append(LUNA2, L2_SPHERE, prefix)
    place(p["L2_Sphere"], col, parent, (0, 0, L2_SPH_ORIGIN - L2_SPH_ZC), yaw=yaw)
    for n in L2_SPHERE[1:]:
        col.objects.link(p[n])
    luna2_set(prefix, 0.0, 0.0)
    return p


def luna2_set(prefix, whips=None, ribbons=None, frame=None):
    """The sphere's whips out by `whips` (0 folded along the mast, 1 out: each hinge's `deploy_deg`) and its ribbons by
    `ribbons` (0 coiled, 1 the tape straight out), keyed at `frame` if given; None leaves them."""
    if whips is not None:
        for n in L2_WHIPS:
            w = bpy.data.objects[f"{prefix}{n}"]
            w.rotation_axis_angle[0] = math.radians(w["deploy_deg"]) * whips
            if frame is not None:
                w.keyframe_insert("rotation_axis_angle", index=0, frame=frame)
    if ribbons is not None:
        for n in L2_RIBBONS:
            rig = bpy.data.objects[f"{prefix}{n}"]
            rig["deploy"] = ribbons
            if frame is not None:
                rig.keyframe_insert('["deploy"]', frame=frame)


def luna2_upper(name, yaw, e2a=False):
    """r7.py's "luna" upper with the model's parts (r7(..., luna2=True)): our Block E's, adapter's, probe's and cone's
    meshes hidden; the model's Block E under our `-blocke` (`-blocke-model`; our chamber, the flame's exit, moved onto
    its engine's), its one-piece fairing under a new holder `-lfairing` on it (`-lfairing-model`; it lifts straight
    off), the sphere under our `-luna`, which moves onto the sphere's centre (its parts `<name>-luna-model-L2_*`). The
    Block E's ten lugs sit on the truss's ten nodes at the core's turn, `yaw`. `e2a`: Luna 3 (the Luna 3 model's): the
    Block E's sphere basket cut out, its adapter (`-luna3-adapter-model`) on the Block E, its own fairing in Luna 2's place,
    the E-2A already under our `-luna` (luna3_probe.build's) moved onto its seat, its whips gathered and tapes coiled."""
    import common
    blocke = bpy.data.objects[f"{name}-blocke"]
    col = blocke.users_collection[0]
    z0 = blocke.location.z                          # (r7.FAIRING_BASE: the Block E's empty on the core's top)
    for o in blocke.children_recursive:             # our Block E's truss, body, band and chamber, the adapter, the E-1, the cone
        if o.type == "MESH" and not o.name.startswith(f"{name}-luna-model-"):
            o.hide_render = True
    bpy.data.objects[f"{name}-blocke-chamber"].location = (0, 0, VK_BLOCKE_EXIT - z0)
    p = append(LUNA2, ["L2_BlockE"] + ([] if e2a else ["L2_Fairing"]), f"{name}-model-")
    place(p["L2_BlockE"], col, blocke, (0, 0, VK_BLOCKE_Z - z0), yaw=yaw)
    p["L2_BlockE"].name = f"{name}-blocke-model"
    holder = common.empty(f"{name}-lfairing", col, blocke, (0, 0, VK_BLOCKE_Z + L2_FAIR_Z - z0))
    if e2a:
        _l3_cut_basket(p["L2_BlockE"])
        p.update(append(LUNA3, ["L3_Adapter", "L3_Fairing"], f"{name}-model-"))
        place(p["L3_Adapter"], col, blocke, (0, 0, VK_BLOCKE_Z + 2.05 - z0), yaw=yaw)
        p["L3_Adapter"].name = f"{name}-luna3-adapter-model"
        p["L2_Fairing"] = p["L3_Fairing"]
    place(p["L2_Fairing"], col, holder, yaw=yaw)
    p["L2_Fairing"].name = f"{name}-lfairing-model"
    probe = bpy.data.objects[f"{name}-luna"]
    if e2a:
        probe.location = (0, 0, VK_BLOCKE_Z + L3_MID - z0)
        luna3_set(f"{name}-luna-model-", 0.0, 0.0, 0.0)
        return
    probe.location = (0, 0, VK_BLOCKE_Z + L2_SPH_ZC - z0)
    luna2_sphere(col, probe, f"{name}-luna-model-", yaw=yaw)


# --- the Atlas-Agena B ------------------------------------------------------------------------------

AA_Z = -0.55                # the model's z 0 (its boosters' exits) in atlas.py's frame: where our boosters' exits were
AA_SUSTAINER = 0.15         # the sustainer's exit, on the axis
AA_BOOSTER_X = 1.65         # the boosters' exits, on +-X at z 0
AA_BOOSTER_TOP = 4.60       # the booster section's origin: the top of its ring round the tank's foot (it drops straight aft)
AA_VERNIER = (1.794, 4.387, 19.3)   # the verniers' exits (at 90 and 270 degrees): out from the axis, height, cant outward
AA_TANK = (16.40, 20.30)    # the tank's cylinder top; the cone's top (the oxygen tank's dome), the adapter's base
AA_LOX = 9.25               # the ice layer's lower edge, the oxygen tank's base (the materials' own z)
AA_SEP = 23.75              # the Agena's origin: the separation plane, the adapter's top
AA_BELL = 21.14             # the Agena's engine's exit, 2.6 m down inside the adapter
AA_PAYLOAD = 27.07          # the shroud's origin: the payload plane
AA_FIT = 0.08               # the spacecraft's base above it (the Ranger's: the model's shroud fit is checked there)
AA_FROST = 0.85             # the materials' `Frost` at full


def atlas_agena(name="atlas", shroud=True):
    """atlas.build's Atlas-Agena with the model's parts: the Atlas under our `-core` (in two at the adapter's base:
    `-core-body-model` and `-adapter-model`, for the break-ups' groups), its booster section under `-boosters`, the Agena
    under `-agena`, the one-piece shroud there too (`-shroud-model`; `shroud` False keeps our halves for a wider payload).
    Our meshes hidden, the engines' chambers (the flames' anchors) moved onto the model's exits. Returns the two
    materials' `Frost` sockets, set full."""
    root = bpy.data.objects[name]
    col = root.users_collection[0]
    for o in root.children_recursive:
        if o.type == "MESH" and (shroud or not o.name.startswith(f"{name}-shroud")):
            o.hide_render = True
    p = append(ATLAS_AGENA, ["AA_Atlas", "AA_Booster", "AA_Agena"] + (["AA_Shroud"] if shroud else []), f"{name}-model-")
    z = AA_Z
    bpy.data.objects[f"{name}-sustainer"].location = (0, 0, AA_SUSTAINER + z)
    for k, side in enumerate((1, -1)):
        nac = bpy.data.objects[f"{name}-boosters-nacelle{k}"]
        bpy.data.objects[f"{name}-booster{k}"].location = (side * AA_BOOSTER_X - nac.location.x, 0, z - nac.location.z)
    r, h, cant = AA_VERNIER
    for k, a in enumerate((math.radians(90), math.radians(270))):
        v = bpy.data.objects[f"{name}-vernier{k}"]
        v.location = (r * math.cos(a), r * math.sin(a), h + z)
        v.rotation_euler = (math.radians(cant) * math.sin(a), 0, 0)
    bpy.data.objects[f"{name}-agena-chamber"].location = (0, 0, AA_BELL + z)
    place(p["AA_Atlas"], col, bpy.data.objects[f"{name}-core"], (0, 0, z))
    tank, _ = split(p["AA_Atlas"], (AA_TANK[1],), [f"{name}-core-body-model", f"{name}-adapter-model"])
    place(p["AA_Booster"], col, bpy.data.objects[f"{name}-boosters"], (0, 0, AA_BOOSTER_TOP + z))
    p["AA_Booster"].name = f"{name}-boosters-model"
    ag = bpy.data.objects[f"{name}-agena"]
    place(p["AA_Agena"], col, ag, (0, 0, AA_SEP + z))
    p["AA_Agena"].name = f"{name}-agena-model"
    if shroud:
        place(p["AA_Shroud"], col, ag, (0, 0, AA_PAYLOAD + z))
        p["AA_Shroud"].name = f"{name}-shroud-model"
    out = []
    for mn in ("AA_Atlas", "AA_Stainless"):
        s = _material(tank, mn).node_tree.nodes["Frost"].outputs[0]
        s.default_value = AA_FROST
        out.append(s)
    return out


# --- the Atlas-Centaur (AC-10) -----------------------------------------------------------------------

AC_Z = -0.55                # the model's z 0 (its boosters' exits) in atlas.py's frame, as the Atlas-Agena's
AC_YAW = math.radians(90)   # its boosters on its +-Y: turned onto ours (+-X), its down-range side (-Y) onto our +X
AC_SUSTAINER = 0.15         # the sustainer's exit, on the axis
AC_BOOSTER_X = 1.65         # the boosters' exits, out along the nacelles at z 0
AC_BOOSTER_TOP = 4.242      # the booster section's origin: the thrust ring (it drops straight aft)
AC_VERNIER = (1.793, 4.029, 19.3)   # the verniers' exits (at 90 and 270 degrees once turned): out, height, cant outward
AC_TANK = 18.542            # the tank's top, the interstage's base (station 570)
AC_LOX = 8.636              # the oxygen tank's base: the ice layer's lower edge (station 960)
AC_SEP = 22.537             # the Centaur's origin: the separation plane, in the interstage's top (station 412.72)
AC_RL10 = (0.533, 19.787)   # the two RL10s' exits (at 90 and 270 degrees once turned), 2.75 m down in the interstage
AC_PANEL_HINGE = 0.037      # the insulation panels' hinges above the separation plane (each panel's origin)
AC_FAIRING = 27.457         # the fairing's base (station 219), its halves hinged at their feet on +-X once turned
AC_FLANGE = (0.757, 28.640)   # the mounting ring on the Centaur's forward cone (Surveyor's adapter sits on it): r, z
AC_CAP = 28.847             # the forward bulkhead's cap, 0.2 m above the ring
AC_MOUNT = 29.39            # our payloads' base on our adapter over the ring (their parts hang up to 0.65 m below it)
AC_FROST = 1.0              # the materials' `Frost` at full (the model's own scale)


def atlas_centaur(name="atlas", shroud=True):
    """atlas.build's Atlas-Centaur with the model's parts: the Atlas under our `-core` (in two at the interstage's base:
    `-core-body-model` and `-adapter-model`, for the break-ups' groups), its booster section under `-boosters`, the
    Centaur under `-agena` with its insulation panels (`-agena-panel1..4-model`), the fairing's halves under a holder
    there (`-shroud-holder-model`, `-shroud-a-model`/`-b-model`; `shroud` False keeps our halves for a wider payload).
    Our meshes hidden, the engines' chambers (the flames' anchors) moved onto the model's exits. Returns the materials'
    `Frost` sockets, set full."""
    root = bpy.data.objects[name]
    col = root.users_collection[0]
    for o in root.children_recursive:
        if o.type == "MESH" and (shroud or not o.name.startswith(f"{name}-shroud")):
            o.hide_render = True
    panels = [f"AC_Panel_{k}" for k in range(1, 5)]
    halves = ["AC_FairingHalf_1", "AC_FairingHalf_2"]
    p = append(ATLAS_CENTAUR, ["AC_Atlas", "AC_Booster", "AC_Centaur"] + panels + (["AC_Fairing"] + halves if shroud else []),
               f"{name}-model-")
    mats = {m for o in p.values() if o.type == "MESH" for m in o.data.materials if m and m.node_tree}
    z = AC_Z
    bpy.data.objects[f"{name}-sustainer"].location = (0, 0, AC_SUSTAINER + z)
    for k, side in enumerate((1, -1)):
        nac = bpy.data.objects[f"{name}-boosters-nacelle{k}"]
        bpy.data.objects[f"{name}-booster{k}"].location = (side * AC_BOOSTER_X - nac.location.x, 0, z - nac.location.z)
    r, h, cant = AC_VERNIER
    for k, a in enumerate((math.radians(90), math.radians(270))):
        v = bpy.data.objects[f"{name}-vernier{k}"]
        v.location = (r * math.cos(a), r * math.sin(a), h + z)
        v.rotation_euler = (math.radians(cant) * math.sin(a), 0, 0)
    for k, s in enumerate((1, -1)):
        bpy.data.objects[f"{name}-agena-chamber" + ("2" if k else "")].location = (0, s * AC_RL10[0], AC_RL10[1] + z)
    place(p["AC_Atlas"], col, bpy.data.objects[f"{name}-core"], (0, 0, z), yaw=AC_YAW)
    place(p["AC_Booster"], col, bpy.data.objects[f"{name}-boosters"], (0, 0, AC_BOOSTER_TOP + z), yaw=AC_YAW)
    p["AC_Booster"].name = f"{name}-boosters-model"
    split(p["AC_Atlas"], (AC_TANK,), [f"{name}-core-body-model", f"{name}-adapter-model"])
    ag = bpy.data.objects[f"{name}-agena"]
    place(p["AC_Centaur"], col, ag, (0, 0, AC_SEP + z), yaw=AC_YAW)
    p["AC_Centaur"].name = f"{name}-agena-model"
    for k, n in enumerate(panels):
        col.objects.link(p[n])
        p[n].name = f"{name}-agena-panel{k + 1}-model"
    if shroud:
        place(p["AC_Fairing"], col, ag, (0, 0, AC_FAIRING + z), yaw=AC_YAW)
        p["AC_Fairing"].name = f"{name}-shroud-holder-model"
        for n, half in zip(halves, ("a", "b")):
            col.objects.link(p[n])
            p[n].name = f"{name}-shroud-{half}-model"
    out = []
    for mat in mats:
        node = mat.node_tree.nodes.get("Frost")
        if node is not None and node.type == "VALUE":
            node.outputs[0].default_value = AC_FROST
            out.append(node.outputs[0])
    return out


def atlas_centaur_panels(name="atlas"):
    """The insulation panels' objects (1..4: on our +Y, -X, -Y, +X once turned), each hinged at its foot: AXIS_ANGLE,
    its angle `rotation_axis_angle[0]` (positive swings its top outward)."""
    return [bpy.data.objects[f"{name}-agena-panel{k}-model"] for k in range(1, 5)]


# --- Ranger 3 ---------------------------------------------------------------------------------------

R3_PARTS = {"panels": ("R3_Panel_1", "R3_Panel_2"), "dish": ("R3_Dish",), "omni": ("R3_Omni", "R3_OmniHead"),
            "altimeter": ("R3_Altimeter",), "gamma": ("R3_Gamma_1", "R3_Gamma_2", "R3_Gamma_3", "R3_Gamma_4", "R3_Gamma")}


def ranger3(name="ranger"):
    """ranger.build's Ranger Block II with the model's (Ranger 3 as flown, not the proof-test model's shield): all of it
    under our root (its base plane, the separation plane on the Agena, on our root's), in its cruise pose; our meshes
    hidden. Its objects are `<name>-model-R3_...`; `ranger_set` moves them."""
    root = bpy.data.objects[name]
    col = root.users_collection[0]
    for o in root.children_recursive:
        if o.type == "MESH":
            o.hide_render = True
    with bpy.data.libraries.load(str(RANGER3), link=False) as (src, dst):
        names = [n for n in src.objects if n.startswith("R3_") and n != "R3_Shield_PTM"]
    p = append(RANGER3, names, f"{name}-model-")
    for n, o in p.items():
        if n != "R3_Root":
            col.objects.link(o)
    place(p["R3_Root"], col, root)
    for n in R3_PARTS["gamma"]:
        p[n]["lw_rest_y"] = p[n].location.y
    return p["R3_Root"]


def ranger_set(name="ranger", **deployed):
    """The model's parts by group (R3_PARTS' keys) `deployed` (1, the cruise pose: the hinges at 0, the gamma-ray boom
    out) or stowed (0: each hinge at its `stow_deg`, each telescope section `stow_m` back). Returns [(object, data path)]
    moved, for keying."""
    out = []
    for part, u in deployed.items():
        for n in R3_PARTS[part]:
            o = bpy.data.objects[f"{name}-model-{n}"]
            if part == "gamma":
                o.location.y = o["lw_rest_y"] + o["stow_m"] * (1.0 - u)
                out.append((o, "location"))
            else:
                o.rotation_axis_angle[0] = math.radians(o["stow_deg"]) * (1.0 - u)
                out.append((o, "rotation_axis_angle"))
    return out


# --- the Saturn IB ---------------------------------------------------------------------------------

SAT_S4_Z = 30.119           # the S-IVB's base (the S-IB's interstage top); the S-IB's tanks between 6.07 and 24.3
SAT_IU = (42.21, 43.129)
SAT_SLA = (43.129, 51.66)
SAT_CEN_SEP = 45.441        # the three-stage variant: the Centaur adapter's top (the Centaur's aft ring, its origin)
SAT_SM_Z, SAT_CM_Z, SAT_LES_Z = 51.66, 56.147, 57.894   # (the objects' origins)
SAT_CM_TOP, SAT_LES_TOP = 59.19, 68.09
SAT_S1_CUTS = (5.9, 24.4)   # the S-IB in three for the break-ups' groups: the tail, the tank cluster, the interstage
SAT_H1_IN, SAT_H1_OUT = (0.668, -0.027), (2.672, -0.047)   # inboard (on the diagonals, x = y) and outboard (on the axes)
SAT_H1_R = 0.58
SAT_J2_EXIT = 25.059
SAT_TANKS = (6.1, 24.3)     # the S-IB's oxygen tanks (outer ones at 22.5 + 90k degrees; the material's own z)
SAT_S4_LOX = (1.5, 11.09)   # the S-IVB's frost (its own z: from 30.12 + 1.5 to the IU less 1 m, as ours)


def saturn(name, kind, cone_profile=None):
    """saturn1.build's stack with the model's parts: the S-IB (in three, `-s1-tail-model`, `-s1-centre-model`,
    `-s1-interstage-model`, so the break-ups' groups find them) under our `-s1-stage`, the S-IVB with its instrument unit
    under `-s4-stage`; for `kind` "1" (Pegasus's boilerplate) the SLA under our `-adapter`, the service module (without
    its SPS nozzle) and the command module under `-csm`, the escape tower (its boost cover over the CM) under `-les`; for
    "1b-lm" the SLA and our nose cone (`cone_profile`, (radius, z) pairs) over it; for "1b-tug" our adapter cone stays; for
    "1b-lpm" and "1b-transtage" the three-stage variant's Centaur adapter under our `-adapter` (the stack on it is
    lunar_gemini's), for "1b-transtage" its shroud's halves under our hinges `-fairing-a`, `-fairing-b`.
    Our meshes hidden, the engines' exits moved onto the model's. Returns [(frost_level socket, band)]."""
    import common
    s1 = bpy.data.objects[f"{name}-s1-stage"]
    s4 = bpy.data.objects[f"{name}-s4-stage"]
    col = s1.users_collection[0]
    names = ["S-IB", "S-IVB"] + (["SLA"] if kind in ("1", "1b-lm") else []) \
        + (["Service_Module", "Command_Module", "Launch_Escape_System"] if kind == "1" else []) \
        + (["Centaur_Adapter"] if kind in ("1b-lpm", "1b-transtage") else []) \
        + (["Shroud_Half_A", "Shroud_Half_B"] if kind == "1b-transtage" else [])
    p = append(SATURN, names, f"{name}-model-")
    for o in s1.children:
        if o.type == "MESH":
            o.hide_render = True
    for k in range(4):
        a = math.pi / 4 + k * math.pi / 2
        r, z = SAT_H1_IN[0] * math.sqrt(2), SAT_H1_IN[1]
        bpy.data.objects[f"{name}-s1-chamber-in{k}"].location = (r * math.cos(a), r * math.sin(a), z)
        a = k * math.pi / 2
        r, z = SAT_H1_OUT
        bpy.data.objects[f"{name}-s1-chamber-out{k}"].location = (r * math.cos(a), r * math.sin(a), z)
    place(p["S-IB"], col, s1)
    tail, tanks, inter = split(p["S-IB"], SAT_S1_CUTS,
                               [f"{name}-s1-tail-model", f"{name}-s1-centre-model", f"{name}-s1-interstage-model"])
    for nm in ("s4", "s4-band", "iu") + tuple(f"s4-chamber{k}" for k in range(6)):
        o = bpy.data.objects.get(f"{name}-{nm}")
        if o is not None:
            o.hide_render = True
    bpy.data.objects[f"{name}-s4-chamber0"].location = (0, 0, SAT_J2_EXIT)
    place(p["S-IVB"], col, s4, (0, 0, SAT_S4_Z))
    p["S-IVB"].name = f"{name}-s4-model"
    adapter = bpy.data.objects[f"{name}-adapter"]
    if "SLA" in p:
        adapter.hide_render = True
        place(p["SLA"], col, adapter, (0, 0, SAT_SLA[0]))
        p["SLA"].name = f"{name}-adapter-model"
    if "Centaur_Adapter" in p:
        adapter.hide_render = True
        place(p["Centaur_Adapter"], col, adapter, (0, 0, SAT_IU[1]))
        p["Centaur_Adapter"].name = f"{name}-adapter-model"
    for half in ("a", "b"):                             # (each half's origin its hinge, as our hinge empty's)
        mn = f"Shroud_Half_{half.upper()}"
        if mn in p:
            hinge = bpy.data.objects[f"{name}-fairing-{half}"]
            for o in hinge.children:
                if o.type == "MESH":
                    o.hide_render = True
            place(p[mn], col, hinge)
            p[mn].name = f"{name}-fairing-{half}-model"
    if kind == "1b-lm" and cone_profile:
        common.mesh_object(f"{name}-adapter-cone", common.lathe(cone_profile, 96), col, adapter.active_material, adapter,
                           smooth_angle=30)
    if kind == "1":
        csm = bpy.data.objects[f"{name}-csm"]
        les = bpy.data.objects[f"{name}-les"]
        for o in list(csm.children) + list(les.children):
            if o.type == "MESH":
                o.hide_render = True
        place(p["Service_Module"], col, csm, (0, 0, SAT_SM_Z))
        place(p["Command_Module"], col, csm, (0, 0, SAT_CM_Z))
        place(p["Launch_Escape_System"], col, les, (0, 0, SAT_LES_Z))
        p["Service_Module"].name, p["Command_Module"].name = f"{name}-sm-model", f"{name}-cm-model"
        p["Launch_Escape_System"].name = f"{name}-les-model"
    out = []
    for mn in ("SAT_S1B_TanksA", "SAT_S1B_TanksB"):
        out.append((frost(_material(tanks, mn), SAT_TANKS, lox_azimuths=(22.5, 90.0)), SAT_TANKS))
    out.append((frost(_material(p["S-IVB"], "SAT_S4B_Body"), SAT_S4_LOX), SAT_S4_LOX))
    return out


def centaur(name="ce"):
    """lunar_gemini.centaur's stage with the Saturn IB model's Centaur under its root (the aft ring, the model's origin): our
    meshes hidden, the RL10s' exits (lunar_gemini.CE_RL10) already on the model's."""
    root = bpy.data.objects[name]
    col = root.users_collection[0]
    for o in root.children:
        if o.type == "MESH":
            o.hide_render = True
    p = append(SATURN, ["Centaur"], f"{name}-model-")
    place(p["Centaur"], col, root)
    p["Centaur"].name = f"{name}-model"
    return p["Centaur"]


# --- the Thor-Delta G and Biosatellite ------------------------------------------------------------

DG_CASTORS = ("Castor_2", "Castor_3", "Castor_1")    # at 75, 195, 315 degrees (delta.CASTOR_AZ): delta.py's castor 0..2
DG_THOR_Z = 1.30            # the Thor's origin (its aft ring); its tiles' seam at 9.85, where it's cut in two
DG_THOR_CUT = 9.85
DG_CASTOR_Z = 1.66          # each Castor's origin on its own axis (its aft attach)
DG_CASTOR_EXIT = (0.086, 0.557, 9.0)   # a Castor's nozzle exit: out from its axis, height, cant outward (degrees)
DG_DE_Z = 18.41             # the Delta E's origin (the separation plane)
DG_FAIRING = (0.76, 22.0)   # each fairing half's hinge: out from the axis, height
DG_THOR_LOX = (8.90, 15.95)  # the Thor's oxygen tank, in the taper (the rocket's z)
DG_VERNIERS = (1.02, 1.00, (45.0, 225.0))   # the LR101s' exits: out from the axis, height, azimuths
DG_AJ10_EXIT = 16.95
DG_RV_CONE = -0.38          # the thrust cone's lowest point (the A-45's exit), below the RV's base


def delta_g(name="delta"):
    """delta.build's Delta with the model's parts: the Thor under our `-thor-body` (in two: `-thor-body-model` below its
    tiles' seam, `-thor-taper-model` above, for the break-ups' groups), each Castor under our `-castor<k>-body` (delta.py
    moves the holders onto the model's axes), the Delta E under `-stage2-body`, the fairing halves under ours, turned a
    quarter round so they part along X as ours (the user's split along Y; their seams don't show from the clips' sides).
    Our meshes hidden, the engines' exits moved onto the model's. Returns [(frost_level socket, band)] (the Thor's two
    tiles' materials; the band in its own z)."""
    import delta
    thor_body = bpy.data.objects[f"{name}-thor-body"]
    col = thor_body.users_collection[0]
    p = append(DELTA, ["Thor", *DG_CASTORS, "Delta_E", "Fairing_Half_A", "Fairing_Half_B"], f"{name}-model-")
    for o in bpy.data.objects[f"{name}-thor"].children:
        if o.type == "MESH":
            o.hide_render = True
    r, z, azs = DG_VERNIERS
    for k, a in enumerate(azs):
        a = math.radians(a)
        bpy.data.objects[f"{name}-vernier{k}"].location = (r * math.cos(a), r * math.sin(a), z)
    place(p["Thor"], col, thor_body, (0, 0, DG_THOR_Z))
    lower, upper = split(p["Thor"], (DG_THOR_CUT - DG_THOR_Z,), [f"{name}-thor-body-model", f"{name}-thor-taper-model"])
    dr, dz, cant = DG_CASTOR_EXIT
    for k, mn in enumerate(DG_CASTORS):
        holder = bpy.data.objects[f"{name}-castor{k}"]
        for o in holder.children:
            if o.type == "MESH":
                o.hide_render = True
        ch = bpy.data.objects[f"{name}-castor{k}-chamber"]
        ch.location = (dr, 0.0, dz)
        ch.rotation_euler = (0.0, math.radians(-cant), 0.0)
        place(p[mn], col, bpy.data.objects[f"{name}-castor{k}-body"], (0, 0, DG_CASTOR_Z), yaw=-holder.rotation_euler.z)
        p[mn].name = f"{name}-castor{k}-body-model"
    s2 = bpy.data.objects[f"{name}-stage2"]
    for nm in ("body", "band", "chamber"):
        bpy.data.objects[f"{name}-stage2-{nm}"].hide_render = True
    bpy.data.objects[f"{name}-stage2-chamber"].location = (0, 0, DG_AJ10_EXIT)
    place(p["Delta_E"], col, bpy.data.objects[f"{name}-stage2-body"], (0, 0, DG_DE_Z))
    p["Delta_E"].name = f"{name}-stage2-body-model"
    hr, hz = DG_FAIRING
    for half, mn, x in (("a", "Fairing_Half_A", hr), ("b", "Fairing_Half_B", -hr)):
        ours = bpy.data.objects[f"{name}-fairing-{half}"]
        ours.hide_render = True
        place(p[mn], col, ours, (x, 0, hz), yaw=math.pi / 2)        # (A's hinge at -Y turned to +X)
        p[mn].name = f"{name}-fairing-{half}-model"
    band = (DG_THOR_LOX[0] - DG_THOR_Z, DG_THOR_LOX[1] - DG_THOR_Z)
    return [(frost(_material(lower, mn), band), band) for mn in ("DG_Thor_A", "DG_Thor_B")]


def biosat_g(name="biosat"):
    """biosat.build's Biosatellite with the model's: its adapter section (the Space Support Module, with its whips) under
    our `-adapter`, the re-entry vehicle under `-capsule`, its thrust cone (the A-45) under `-retro` (biosat.py puts that
    on the vehicle's base). Our meshes hidden."""
    adapter = bpy.data.objects[f"{name}-adapter"]
    col = adapter.users_collection[0]
    p = append(DELTA, ["Biosat_SSM", "Biosat_RV", "Biosat_RV_ThrustCone"], f"{name}-model-")
    for o in bpy.data.objects[name].children_recursive:
        if o.type == "MESH":
            o.hide_render = True
    place(p["Biosat_SSM"], col, adapter)
    p["Biosat_SSM"].name = f"{name}-adapter-model"
    place(p["Biosat_RV"], col, bpy.data.objects[f"{name}-capsule"])
    p["Biosat_RV"].name = f"{name}-capsule-model"
    place(p["Biosat_RV_ThrustCone"], col, bpy.data.objects[f"{name}-retro"])
    p["Biosat_RV_ThrustCone"].name = f"{name}-retro-model"


# --- the Thor-Able I ----------------------------------------------------------------------------------

TA_YAW = math.pi            # the model turned half round: its umbilical plates (172 degrees, Thor and Able) to 352, the side
#                             of LC-17's mast (it stands at 25 degrees: 33 off, left for the user's review)
TA_BAND_TURN = math.pi / 2  # the band turned a further quarter: its halves part along X as the fairing's (the user's along
#                             Y; checked as clear as the model's own pose: the Thor's top is round under it)
TA_THOR_CUT = 11.18         # the Thor's cylinder meets its cone: cut in two there, for the break-ups' groups
TA_THOR_SKIN = ((11.18, 1.219), (18.73, 0.80))   # (z, r): the cone's start and the guidance bay's top
TA_THOR_LOX = (9.10, 16.15)  # the oxygen tank (forward): the Delta G model's, from this Thor's aft ring *(check)*
TA_VERNIERS = (1.00, 1.18, (45.0, 225.0))   # the LR101s' exits: out from the axis, height, azimuths (the model's)
TA_BAND = (18.68, 0.79)     # the blast band's halves' origin (the band's base, on the axis), its outer radius
TA_VENT = (18.755, 0.70)    # the 2-in vent gap the band covers (its middle, its radius): the Able's exhaust out of it
TA_SEP_Z = 19.126           # the stage-2 separation plane (four bolts): the Able's origin
TA_ABLE_EXIT = (18.895, 0.28)   # the AJ10's exit, 0.23 m down inside the Thor's transition, and its radius
TA_STRUTS_Z = 24.47         # the struts' origin (their lower sockets)
TA_X248_Z = 24.411          # the X-248's origin: its nozzle's exit flange (the stage-3 separation plane)
TA_X248_EXIT_R = 0.18
TA_PROBE_Z = 25.889         # the probe's attach plane (the X-248's adapter)
TA_FAIRING = (24.556, 26.835)   # the fairing's base (its halves' origins, on the axis) and tip
TA_FAIRING_IN = 0.378       # the fairing's inside: its seam stiffeners (the probe's limit)


def thor_able(name="delta"):
    """delta.build's Thor-Able with the model's parts: the Thor under our `-thor-body` (in two: `-thor-body-model` below
    its cone, `-thor-taper-model` above), the blast band's halves under new empties `-band-a` (+X) and `-band-b` (-X) on
    `-thor` (`-band-a-model`, `-band-b-model`; at the band's base on the axis: a clip throws each half out along its X),
    the Able under `-stage2-body`, its struts there too (`-stage2-strut<k>-model`), the X-248 under `-stage3-body` (delta.py
    puts `-stage3` at its exit flange), the fairing halves under ours (`-fairing-a-model` on +X). The whole model turned
    half round (TA_YAW), the band a further quarter (TA_BAND_TURN). Our meshes hidden, the engines' exits moved onto the
    model's. Returns [(frost_level socket, band)] (the Thor's material; the band in its own z)."""
    import common
    thor = bpy.data.objects[f"{name}-thor"]
    thor_body = bpy.data.objects[f"{name}-thor-body"]
    col = thor_body.users_collection[0]
    struts = [f"TA_Strut_{k}" for k in range(1, 5)]
    p = append(THORABLE, ["TA_Thor", "TA_BlastBand_Front", "TA_BlastBand_Back", "TA_Able", "TA_Fairing_Left",
                          "TA_Fairing_Right", "TA_X248", *struts], f"{name}-model-")
    for o in thor.children:
        if o.type == "MESH":
            o.hide_render = True
    r, z, azs = TA_VERNIERS
    for k, a in enumerate(azs):
        a = math.radians(a) + TA_YAW
        bpy.data.objects[f"{name}-vernier{k}"].location = (r * math.cos(a), r * math.sin(a), z)
    place(p["TA_Thor"], col, thor_body, yaw=TA_YAW)
    lower, upper = split(p["TA_Thor"], (TA_THOR_CUT,), [f"{name}-thor-body-model", f"{name}-thor-taper-model"])
    for half, mn in (("a", "TA_BlastBand_Back"), ("b", "TA_BlastBand_Front")):   # (front on -Y, turned 270: on -X)
        holder = common.empty(f"{name}-band-{half}", col, thor, (0, 0, TA_BAND[0]))
        place(p[mn], col, holder, yaw=TA_YAW + TA_BAND_TURN)
        p[mn].name = f"{name}-band-{half}-model"
    for nm in ("body", "band", "chamber"):
        bpy.data.objects[f"{name}-stage2-{nm}"].hide_render = True
    bpy.data.objects[f"{name}-stage2-chamber"].location = (0, 0, TA_ABLE_EXIT[0])
    s2_body = bpy.data.objects[f"{name}-stage2-body"]
    place(p["TA_Able"], col, s2_body, (0, 0, TA_SEP_Z), yaw=TA_YAW)
    p["TA_Able"].name = f"{name}-stage2-body-model"
    for k, mn in enumerate(struts):
        place(p[mn], col, s2_body, (0, 0, TA_STRUTS_Z), yaw=TA_YAW)
        p[mn].name = f"{name}-stage2-strut{k}-model"
    for nm in ("body", "chamber"):
        bpy.data.objects[f"{name}-stage3-{nm}"].hide_render = True
    bpy.data.objects[f"{name}-stage3-chamber"].location = (0, 0, 0)
    place(p["TA_X248"], col, bpy.data.objects[f"{name}-stage3-body"], yaw=TA_YAW)
    p["TA_X248"].name = f"{name}-stage3-body-model"
    for half, mn in (("a", "TA_Fairing_Left"), ("b", "TA_Fairing_Right")):      # (left on -X, turned half round: on +X)
        ours = bpy.data.objects[f"{name}-fairing-{half}"]
        ours.hide_render = True
        place(p[mn], col, ours, (0, 0, TA_FAIRING[0]), yaw=TA_YAW)
        p[mn].name = f"{name}-fairing-{half}-model"
    return [(frost(_material(lower, "TA_Thor"), TA_THOR_LOX), TA_THOR_LOX)]


# --- the Scout B and the Orbiting Frog Otolith -------------------------------------------------------

SB_STAGES = (0.0, 10.80, 17.70, 21.10)     # each stage's origin: the bottom of its interstage (the stage above carries it)
SB_EXITS = ((0.03, 0.40), (11.02, 0.30), (17.80, 0.27), (20.94, 0.17))    # each motor's nozzle exit: height, radius
SB_TOP = 22.87              # the fourth stage's top: the spacecraft's base
SB_SHIELD = (0.43, 21.35, 25.10)   # the heat shield: its halves' hinges out from the axis, its base, its tip
SB_PLUG = (0.0, -0.55, 9.6)        # the umbilical plug, on the first stage's front (-Y) above "UNITED STATES"
SB_ANT = (0.365, 0.035, 80.0)      # the OFO's antennas: hinges out from the axis and above its base; deployed (degrees)


def scout_b(name="scout"):
    """scout.build's Scout with the model's: each stage straight under our `-stage<k>` empty (named `-stage<k>-model`: the
    clips clear a spent stage's meshes by its empty's children, and the break-ups group parts by name), the heat
    shield's halves under ours, turned a quarter round so they part along X as ours (the user's split along Y). Our
    meshes hidden, the motors' exits moved onto the model's."""
    col = bpy.data.objects[f"{name}-stage1-body"].users_collection[0]
    p = append(SCOUT, ["SB_Stage1", "SB_Stage2", "SB_Stage3", "SB_Stage4", "SB_Fairing_N", "SB_Fairing_S"], f"{name}-model-")
    for o in bpy.data.objects[name].children_recursive:
        if o.type == "MESH":
            o.hide_render = True
    for k in range(4):
        mn = f"SB_Stage{k + 1}"
        place(p[mn], col, bpy.data.objects[f"{name}-stage{k + 1}"])
        p[mn].name = f"{name}-stage{k + 1}-model"
        bpy.data.objects[f"{name}-stage{k + 1}-chamber"].location = (0, 0, SB_EXITS[k][0] - SB_STAGES[k])
    r, z0, _ = SB_SHIELD
    for half, mn, x in (("a", "SB_Fairing_N", r), ("b", "SB_Fairing_S", -r)):
        place(p[mn], col, bpy.data.objects[f"{name}-shield-{half}"], (x, 0, z0 - SB_STAGES[3]), yaw=-math.pi / 2)  # (N: +Y to +X)
        p[mn].name = f"{name}-shield-{half}-model"


def ofo_b(name="ofo"):
    """ofo.build's spacecraft with the model's: the spacecraft under our root, each whip antenna under our boom pivot
    (ofo.py puts the pivots on the model's hinges; ofo.fold swings them through the model's range), stowed at the pivots'
    rest. Our meshes hidden but the yo-yo masses (the model has none)."""
    root = bpy.data.objects[name]
    col = bpy.data.objects[f"{name}-octagon"].users_collection[0]
    ants = [f"SB_OFO_Antenna_{k + 1}" for k in range(4)]
    p = append(SCOUT, ["SB_OFO", *ants], f"{name}-model-")
    for o in root.children_recursive:
        if o.type == "MESH" and "-yoyo" not in o.name:
            o.hide_render = True
    place(p["SB_OFO"], col, root)
    p["SB_OFO"].name = f"{name}-model"
    for k, mn in enumerate(ants):                  # (boom k at 45 + 90k degrees: the model's antenna k + 1)
        pivot = bpy.data.objects[f"{name}-boom{k}"]
        place(p[mn], col, pivot, yaw=-pivot.rotation_euler.z)
        p[mn].name = f"{name}-boom{k}-model"


# --- Pioneer 4 -------------------------------------------------------------------------------------

def pioneer4(parent, name, z=0.0):
    """The Pioneer 4 model (one mesh: the battery ring with the despin weights, the cone, the probe; 0.51 m tall, its base
    0.23 m across) on `parent`'s axis, its base `z` above it, named `<name>-model`. The caller removes our cone."""
    col = parent.users_collection[0]
    p = append(PIONEER4, ["P4_Probe"], f"{name}-")
    place(p["P4_Probe"], col, parent, (0, 0, z))
    p["P4_Probe"].name = f"{name}-model"
    return p["P4_Probe"]


# --- Sputnik 2 -------------------------------------------------------------------------------------

SP2_SAT_Z = 0.95            # the satellite's base on the adapter (the adapter's base the core's top plate, r7-sp2's origin)
SP2_FAIRING_Z = 1.87        # the fairing's base, on the transfer cone's rim
SP2_FAIRING_R = 0.885       # its base ring's radius; its two locks at 0 and 180 degrees there
SP2_FAIRING_TIP = 4.95      # its tip (r7-sp2's z)
SP2_CLEAR = 2.84            # how far it must lift straight along the axis before it may turn (the model's README)


def sputnik2(name="r7", yaw=0.0):
    """r7._sputnik2_upper's Sputnik 2 with the model's: our frame, satellite, whips and two fairing halves removed, the
    model's adapter and satellite under our `-sp2` (welded on, as it flew), its fairing (one piece) under a new empty
    `-sp2fairing` at the fairing's base, all turned `yaw` (the core's turn: the adapter is fitted to the core's struts)."""
    import common
    sp2 = bpy.data.objects[f"{name}-sp2"]
    col = sp2.users_collection[0]
    for o in list(sp2.children_recursive):
        if o.type == "MESH":
            bpy.data.objects.remove(o, do_unlink=True)
    p = append(SPUTNIK2, ["SP2_Adapter", "SP2_Satellite", "SP2_Fairing"], f"{name}-sp2-")
    place(p["SP2_Adapter"], col, sp2, yaw=yaw)
    place(p["SP2_Satellite"], col, sp2, (0, 0, SP2_SAT_Z), yaw=yaw)
    fairing = common.empty(f"{name}-sp2fairing", col, sp2, (0, 0, SP2_FAIRING_Z))
    fairing.rotation_euler = (0, 0, yaw)
    place(p["SP2_Fairing"], col, fairing)
    p["SP2_Adapter"].name, p["SP2_Satellite"].name = f"{name}-sp2-adapter-model", f"{name}-sp2-model"
    p["SP2_Fairing"].name = f"{name}-sp2fairing-model"
    return fairing


# --- the Proton-K ---------------------------------------------------------------------------------

PK_S2, PK_S3, PK_S3_TOP = 19.90, 38.20, 42.35    # the stage joints (the model's spec.py); stage 3's top: the adapter's base
PK_BD, PK_TOP = 43.92, 47.97     # the Block D's origin (its attach ring) and its top ring, the spacecraft's plane
PK_BD_EXIT = 42.47               # the RD-58's exit, deep in stage 3's adapter (the Block D slides 4.5 m to clear it)
PK_FAIRING = 47.00               # either fairing's base, on the adapter's top
PK_SAS, PK_SAS_TIP = 53.40, 59.45
PK_TANK_C, PK_ENGINE1 = 2.90, 2.15   # the outboard tanks' axes and the RD-253s' (exits at z 0), at 0, 60, ... 300 degrees
PK_S2_EXIT = 20.12               # the second stage's four engines' exits (r 0.98, inside the lattice)
PK_CLEAR = 4.6                   # how far the Block D moves before it is out of the adapter
PK_YAW = math.radians(-90)       # the model turned: its halves' split (its +-X) onto our +-Y, so they open along our
                                 # +-X as ours do (its front, -Y, onto our -X); its tanks land on ours (30, 90, ...)


def proton_k(name="proton", head="l1"):
    """proton.build's Proton-K with the model's parts, turned PK_YAW (its fairings' halves open along our +-X): the stages
    under our `-s1`, `-s2`, `-s3` (`-s1-model`, `-s2-model`, `-s3-model`; the Block D's adapter `-s3-adapter-model` stays
    on stage 3), the Block D under `-blockd` (`-blockd-model`, its pods `-blockd-soz1-model`, `-soz2-model`), and by
    `head`: "l1" the L1 fairing's halves under our `-fairing-a`/`-b` (`-fairing-a-model`, ...) and its tower under `-sas`;
    "planetary" the planetary fairing's halves; "ours" our halves kept (payloads wider than its fairing). Our other meshes
    hidden, the flames' anchors moved onto the model's exits (the RD-253s, the second stage's engines, the RD-58). The
    model's half A (its front) goes under our `-b` (our -X), B under `-a`. With the L1 head the payload's mount turns
    with the rocket (the Zond was fitted to the fairing in the model's frame; zond5_flight.orbit_stack turns it back once
    the fairing is gone)."""
    root = bpy.data.objects[name]
    col = root.users_collection[0]
    model_head = head in ("l1", "planetary")
    for o in root.children_recursive:
        if o.type == "MESH" and (model_head or not o.name.startswith(f"{name}-fairing")):
            o.hide_render = True
    stages = ["PK_Stage1", "PK_Stage2", "PK_Stage3", "PK_Adapter", "PK_BlockD", "PK_BlockD_SOZ_1", "PK_BlockD_SOZ_2"]
    halves = {"l1": ["PK_L1_Fairing_A", "PK_L1_Fairing_B"], "planetary": ["PK_PL_Fairing_A", "PK_PL_Fairing_B"]}.get(head, [])
    p = append(PROTON_K, stages + halves + (["PK_L1_SAS"] if head == "l1" else []), f"{name}-model-")
    for part, empty in (("PK_Stage1", "s1"), ("PK_Stage2", "s2"), ("PK_Stage3", "s3"), ("PK_BlockD", "blockd")):
        place(p[part], col, bpy.data.objects[f"{name}-{empty}"], yaw=PK_YAW)
        p[part].name = f"{name}-{empty}-model"
    for part, new in (("PK_Adapter", "s3-adapter"), ("PK_BlockD_SOZ_1", "blockd-soz1"), ("PK_BlockD_SOZ_2", "blockd-soz2")):
        col.objects.link(p[part])                    # (their parents as in the model)
        p[part].name = f"{name}-{new}-model"
    for part, half in zip(halves, ("b", "a")):
        place(p[part], col, bpy.data.objects[f"{name}-fairing-{half}"], yaw=PK_YAW)   # (the planetary halves: saved hidden, at z 0)
        p[part].hide_render = False
        p[part].name = f"{name}-fairing-{half}-model"
    r = bpy.data.objects.get("PK_Root")             # (the stages' parent, appended with them, in no collection)
    if r and not r.users_collection:
        bpy.data.objects.remove(r)
    if head == "l1":
        place(p["PK_L1_SAS"], col, bpy.data.objects[f"{name}-sas"], yaw=PK_YAW)
        p["PK_L1_SAS"].name = f"{name}-sas-model"
        bpy.data.objects[f"{name}-payload"].rotation_euler.z = PK_YAW
    for k in range(6):
        a = math.radians(60 * k) + PK_YAW
        bpy.data.objects[f"{name}-s1-module{k}"].location = (PK_ENGINE1 * math.cos(a), PK_ENGINE1 * math.sin(a), 0.0)
    bpy.data.objects[f"{name}-s2-body"].location.z = PK_S2_EXIT - PK_S2 + 0.2     # (the clips hang its flame 0.2 below)
    bpy.data.objects[f"{name}-blockd-chamber"].location.z = PK_BD_EXIT - PK_BD


# --- Zond 5 (the Soyuz 7K-L1) ------------------------------------------------------------------------

Z5_DM_Z = 2.38              # the descent module's heat shield over the instrument compartment's aft flange (ours 2.75)
Z5_NOSE_Z = 4.55            # the support cone's base, the hatch's rim
Z5_PARTS = {"Z5_Instrument": "sm", "Z5_Descent": "dm", "Z5_Nose": "adapter",
            "Z5_Wing_R1": "wing-r1", "Z5_Wing_R2": "wing-r2", "Z5_Wing_R3": "wing-r3",
            "Z5_Wing_L1": "wing-l1", "Z5_Wing_L2": "wing-l2", "Z5_Wing_L3": "wing-l3",
            "Z5_Whip_R": "whip-r", "Z5_Whip_L": "whip-l", "Z5_Boom": "hga-boom", "Z5_Dish": "hga"}
Z5_HINGES = {"wings": ("wing-r1", "wing-l1"), "panels2": ("wing-r2", "wing-l2"), "panels3": ("wing-r3", "wing-l3"),
             "whips": ("whip-r", "whip-l"), "boom": ("hga-boom",)}     # (the model's deployment order; then "dish")
Z5_POSE = "flight"          # how soyuz.build leaves it: "flight" (all deployed, the cone gone) or "launch" (all stowed, the
                            # cone on: zond5_flight.stack sets it for the Proton)


def zond5(root, dm, sm, name="soyuz"):
    """soyuz.build's 7K-L1 (`root`, `dm`, `sm` its empties) with the model's parts: our meshes removed (the `-engine`
    object kept, empty, where the retro clips' flame hangs), `dm` moved down to the model's heat shield, the parts named
    `<name>-<part>-model` (Z5_PARTS: `-sm-model`, `-dm-model`, `-adapter-model` for the cone, `-wing-r1-model`, ...,
    `-hga-boom-model`, `-hga-model`), then posed by Z5_POSE. Every hinge keeps the model's axis-angle rotation."""
    col = root.users_collection[0]
    engine = bpy.data.objects[f"{name}-engine"]
    for o in list(root.children_recursive):
        if o.type == "MESH" and o is not engine:
            bpy.data.objects.remove(o, do_unlink=True)
    engine.data = bpy.data.meshes.new(f"{name}-engine-none")
    dm.location = (0, 0, Z5_DM_Z)
    p = append(ZOND5, list(Z5_PARTS), f"{name}-z5-")
    place(p["Z5_Instrument"], col, sm)
    place(p["Z5_Descent"], col, dm)
    place(p["Z5_Nose"], col, dm, (0, 0, Z5_NOSE_Z - Z5_DM_Z))
    for k, o in p.items():
        if k not in ("Z5_Instrument", "Z5_Descent", "Z5_Nose"):
            col.objects.link(o)                      # (their parents and hinges as in the model)
        o.name = f"{name}-{Z5_PARTS[k]}-model"
    for parts in Z5_HINGES.values():
        for part in parts:
            o = bpy.data.objects[f"{name}-{part}-model"]
            if "stow_deg" not in o or o.rotation_mode != "AXIS_ANGLE":
                raise KeyError(f"{o.name}: no stow_deg or not axis-angle (the cache's model changed?)")
    keys = p["Z5_Dish"].data.shape_keys
    if keys is None or "Stowed" not in keys.key_blocks:
        raise KeyError("the dish has no Stowed shape key (the cache's model changed?)")
    zond5_set(name, 0.0 if Z5_POSE == "launch" else 1.0)
    if Z5_POSE != "launch":
        zond5_drop_cone(name)


def zond5_set(name, u, frame=None):
    """Every hinge from stowed (0) to deployed (1), from the model's `stow_deg` (and the dish's "Stowed" shape key):
    `u` one number for all, or {group: u} (Z5_HINGES' groups and "dish"; a missing one deployed); keyed at `frame` if
    given."""
    get = (lambda g: u) if isinstance(u, (int, float)) else (lambda g: u.get(g, 1.0))
    for g, parts in Z5_HINGES.items():
        for part in parts:
            o = bpy.data.objects[f"{name}-{part}-model"]
            o.rotation_axis_angle[0] = math.radians(o["stow_deg"]) * (1.0 - get(g))
            if frame is not None:
                o.keyframe_insert("rotation_axis_angle", index=0, frame=frame)
    d = bpy.data.objects[f"{name}-hga-model"]
    kb = d.data.shape_keys.key_blocks["Stowed"]
    kb.value = d.get("stow_shape", 1.0) * (1.0 - get("dish"))
    if frame is not None:
        kb.keyframe_insert("value", frame=frame)


def zond5_drop_cone(name="soyuz"):
    """The support cone gone (removed, not hidden)."""
    o = bpy.data.objects.get(f"{name}-adapter-model")
    if o is not None:
        bpy.data.objects.remove(o, do_unlink=True)


# --- the Juno I and Explorer 1 ---------------------------------------------------------------------

JE_SEP = 14.254          # the tank / guidance section joint (the model's z: its fins' trailing edges at 0)
JE_SPINDLE = 17.64       # the tub's spindle (ours: juno1.z(236), 17.626)
JE_EXIT = 0.373          # the A-7's nozzle exit (radius 0.322: ours 0.318)
JE_LOX = (2.824, 9.26)   # the oxygen tank's skin (MAT_LOX_Tank)
JE_S4_BASE = 18.88       # stage 4's base (Explorer's motor) in the stack
JE_CONE_TOP = 19.312     # the support cone's top, stage 4's seat
JE_STAGE3 = 17.673       # stage 3's origin (its motors' exits)
JE_WHIP = (math.radians(172.0), math.radians(90.0))   # deployment_clip's hinge angles: folded, out


def juno1(name="juno1", yaw=0.0):
    """juno1.build's Juno I with the model's parts: the Redstone's mesh (tail, fins, tanks) as `-booster`'s own (its
    modifiers dropped; the clips cut it at its joints), its rudders and jet vanes and the guidance section under it; the
    tub unit under `-upper`, the tub on a holder of its own (`-tub-holder`: the ascent leaves it on the guidance section
    while stage 2 slides out); stage 4 with Explorer, its bands and whip rigs under `-explorer`, moved onto stage 4's base.
    Our meshes hidden, the eleven nozzles (anchors for the flames) moved onto the model's exits. The oxygen tank's
    material grafted with the frost and named `juno1-paint`, as ours (the clips read its `frost_level`)."""
    import common
    root = bpy.data.objects[name]
    booster = bpy.data.objects[f"{name}-booster"]
    upper = bpy.data.objects[f"{name}-upper"]
    explorer = bpy.data.objects[f"{name}-explorer"]
    col = booster.users_collection[0]
    whips = [f"JE_Whip_{k}" for k in range(1, 5)]
    rigs = [f"JE_WhipRig_{k}" for k in range(1, 5)]
    tail = [f"JE_{p}_{n}" for p in ("Rudder", "JetVane") for n in ("I", "II", "III", "IV")]
    exits = [f"JE_Exit_S2_{k:02d}" for k in range(1, 12)]
    names = ["JE_Booster", "JE_Guidance", *tail, "JE_Cluster", "JE_Tub", "JE_Stage2", "JE_Stage3", "JE_Cone4",
             "JE_Stage4", "JE_Explorer", "JE_Band_1", "JE_Band_2", "JE_Band_3", *rigs, *whips, *exits]
    for o in root.children_recursive:
        if o.type == "MESH":
            o.hide_render = True
    p = append(JUNO1, names, f"{name}-model-")
    for o in p.values():
        col.objects.link(o)
    r = bpy.data.objects.get("JE_Root")
    if r and not r.users_collection:
        bpy.data.objects.remove(r)

    def adopt(o, parent, loc, rot=0.0):
        o.parent = parent
        o.matrix_parent_inverse.identity()
        o.location = loc
        o.rotation_mode = "XYZ"
        o.rotation_euler = (0, 0, rot)

    # the Redstone: the model's mesh in our booster (the clips' cuts and break-ups read its data)
    model = p["JE_Booster"]
    booster.modifiers.clear()
    booster.data = model.data
    booster.hide_render = False
    booster.rotation_euler.z = yaw
    for n in tail:
        o = p[n]
        adopt(o, booster, tuple(o.location))
    bpy.data.objects.remove(model, do_unlink=True)
    adopt(p["JE_Guidance"], booster, (0, 0, JE_SEP))
    ours = bpy.data.materials.get(f"{name}-paint")
    if ours is not None:
        ours.name = f"{name}-paint-ours"
    lox = next(m for m in booster.data.materials if m and m.name == "MAT_LOX_Tank")
    frost(lox, JE_LOX)
    lox.name = f"{name}-paint"
    # the tub unit: the cluster at the spindle, the tub on its own holder there
    off = JE_SPINDLE - upper.location.z
    adopt(p["JE_Cluster"], upper, (0, 0, off), yaw)
    holder = common.empty(f"{name}-tub-holder", col, upper, (0, 0, off))
    holder.rotation_euler = (0, 0, yaw)
    adopt(p["JE_Tub"], holder, (0, 0, 0))
    # stage 4 and Explorer under our explorer, which moves onto stage 4's base
    explorer.location = (0, 0, off + JE_S4_BASE - JE_SPINDLE)
    adopt(p["JE_Stage4"], explorer, (0, 0, JE_CONE_TOP - JE_S4_BASE), yaw)
    # the eleven flames' anchors (our hidden nozzles: the flames start 0.12 below them) on the model's exits
    bpy.context.view_layer.update()
    inv = upper.matrix_world.inverted()
    for k, n in enumerate(exits):
        nz = bpy.data.objects[f"{name}-s2-nozzle{k}"]
        at = inv @ p[n].matrix_world.translation
        nz.location = (at.x, at.y, at.z + 0.12)
        nz.rotation_euler = (0, 0, 0)
    return root


def _drive(owner, path, expr, variables):
    """A simple-expression driver on owner's `path` from (name, object, data path) variables."""
    owner.driver_remove(path)
    d = owner.driver_add(path).driver
    d.type = "SCRIPTED"
    for vn, ob, dp in variables:
        v = d.variables.new()
        v.name = vn
        v.type = "SINGLE_PROP"
        v.targets[0].id = ob
        v.targets[0].data_path = dp
    d.expression = expr
    return d


def juno1_stage3(name="juno1"):
    """Stage 3's ring of motors with the support cone, taken off the stack and out of `juno1`'s names (deployment_clip
    removes the rest of the rocket), for juno1_satellite."""
    s3 = bpy.data.objects.get(f"{name}-model-JE_Stage3")
    if s3 is None:
        return None
    s3.parent = None
    s3.name = "deploy-s3-model"
    cone = bpy.data.objects.get(f"{name}-model-JE_Cone4")
    if cone is not None:
        cone.name = "deploy-s3-cone-model"
    return s3


def juno1_satellite(explorer, hinges, cluster, s3, name="juno1"):
    """deployment_clip.build_satellite's Explorer with the model: our whip rods and third stage removed (not hidden: the
    clips key their hinges' visibility); each whip rig's `deploy` driven from our hinge's angle (folded 0, out 1), the
    whip shown while its hinge is; the bands gone once the whips start out; stage 3 and its cone under our `stage3`, the
    cone's top where our motors' tops were."""
    for h in hinges:
        for o in list(h.children_recursive):
            bpy.data.objects.remove(o, do_unlink=True)
    for o in list(cluster.children_recursive):
        bpy.data.objects.remove(o, do_unlink=True)
    if s3 is not None:
        s3.parent = cluster
        s3.matrix_parent_inverse.identity()
        s3.location = (0, 0, 1.25 - (JE_CONE_TOP - JE_STAGE3))
        s3.rotation_euler = (0, 0, 0)
    folded, out = JE_WHIP
    for k, h in enumerate(hinges):
        rig = bpy.data.objects[f"{name}-model-JE_WhipRig_{k + 1}"]
        whip = bpy.data.objects[f"{name}-model-JE_Whip_{k + 1}"]
        d = _drive(rig, '["deploy"]', f"max(0.0, min(1.0, ({folded:.5f} - a) / {folded - out:.5f}))",
                   [("a", h, "rotation_euler[1]")])
        assert d.is_simple_expression, d.expression
        for o in (rig, whip):
            d = _drive(o, "hide_render", "h > 0.5", [("h", h, "hide_render")])
            assert d.is_simple_expression
    rig = bpy.data.objects[f"{name}-model-JE_WhipRig_1"]
    for k in range(1, 4):
        d = _drive(bpy.data.objects[f"{name}-model-JE_Band_{k}"], "hide_render", "d > 0.002", [("d", rig, '["deploy"]')])
        assert d.is_simple_expression


# --- Lunar Orbiter -----------------------------------------------------------------------------------

LO_SEP = 0.257           # the spacecraft's separation plane above the Agena's forward face (the model's LO_Root)
LO_SHROUD = 0.12         # its shroud's origin (its joint) above that face
LO_HINGES = ["LO_Panel_1", "LO_Panel_2", "LO_Panel_3", "LO_Panel_4", "LO_HGA_Boom", "LO_LGA_Boom"]


def lunar_orbiter(col, parent=None, name="lo"):
    """lunar_orbiter.build with the model: `<name>` the spacecraft at its separation plane (its parts under it, named
    `<name>-model-LO_...`); on the Agena (`parent`: atlas.build's `-payload`) its adapter with the V-band too, on the
    Agena's forward face (the model's payload plane), staying there. Its hinges in their `stow_deg` (lunar_orbiter_set)."""
    import common
    parts = ["LO_Bus", "LO_Blanket", "LO_CameraDoor", "LO_HGA_Dish", *LO_HINGES]
    adapter = parent is not None and bpy.data.objects.get(f"{name}-model-LO_Adapter") is None
    names = parts + (["LO_Adapter", "LO_VBand_A", "LO_VBand_B"] if adapter else [])
    p = append(LUNAR_ORBITER, names, f"{name}-model-")
    for o in p.values():
        col.objects.link(o)
    for n in ("LO_Spacecraft", "LO_Root"):          # (dragged in as parents, unlinked)
        o = bpy.data.objects.get(n)
        if o is not None and not o.users_collection:
            bpy.data.objects.remove(o)
    face = 0.0 if parent is None else AA_PAYLOAD + AA_Z - parent.location.z
    root = common.empty(name, col, parent, (0, 0, face + (LO_SEP if parent is not None else 0.0)))
    for n in parts:
        o = p[n]
        if o.parent is None:                         # (the spacecraft's: the dish stays on its boom)
            o.parent = root
            o.matrix_parent_inverse.identity()
    if adapter:
        ad = p["LO_Adapter"]
        ad.parent = parent
        ad.matrix_parent_inverse.identity()
        ad.location = (0, 0, face)
    return root


def lunar_orbiter_shroud(name="atlas", prefix="lo"):
    """The Atlas-Agena's shroud swapped for Lunar Orbiter's own (one piece, thrown forward as the model's): the
    Agena model's removed, our halves hidden, Lunar Orbiter's as `<name>-shroud-model` on the Agena, with the
    spacecraft's adapter under it on the Agena's forward face (`<prefix>-model-LO_Adapter`: the ascent has no payload)."""
    o = bpy.data.objects.get(f"{name}-shroud-model")
    if o is not None:
        bpy.data.objects.remove(o, do_unlink=True)
    for half in ("a", "b"):
        h = bpy.data.objects.get(f"{name}-shroud-{half}")
        if h is not None:
            h.hide_render = True
    ag = bpy.data.objects[f"{name}-agena"]
    adapter = bpy.data.objects.get(f"{prefix}-model-LO_Adapter") is None
    p = append(LUNAR_ORBITER, ["LO_Shroud"] + (["LO_Adapter", "LO_VBand_A", "LO_VBand_B"] if adapter else []),
               f"{prefix}-model-")
    r = bpy.data.objects.get("LO_Root")
    if r is not None and not r.users_collection:
        bpy.data.objects.remove(r)
    place(p["LO_Shroud"], ag.users_collection[0], ag, (0, 0, AA_PAYLOAD + AA_Z + LO_SHROUD))
    if adapter:
        for n in ("LO_VBand_A", "LO_VBand_B"):
            ag.users_collection[0].objects.link(p[n])
        place(p["LO_Adapter"], ag.users_collection[0], ag, (0, 0, AA_PAYLOAD + AA_Z))
    p["LO_Shroud"].name = f"{name}-shroud-model"


def lunar_orbiter_set(u, name="lo", frame=None):
    """The model's hinges from stowed (0) to deployed (1): the panels first, then the antenna booms; keyed at `frame`."""
    for n in LO_HINGES:
        o = bpy.data.objects.get(f"{name}-model-{n}")
        if o is None:
            continue
        k = min(1.0, u * 1.6) if n.startswith("LO_Panel") else max(0.0, min(1.0, u * 1.6 - 0.6))
        o.rotation_axis_angle[0] = math.radians(o["stow_deg"]) * (1.0 - k)
        if frame is not None:
            o.keyframe_insert("rotation_axis_angle", index=0, frame=frame)


# --- Pioneer 2 (the Able probe) ------------------------------------------------------------------------

def pioneer2(col, parent=None, name="p2"):
    """able_probe.build with the model: `<name>` at the attach plane (the X-248's adapter), the probe and its vernier
    cluster under it (`<name>-model`, `<name>-verniers-model`), Z forward through the probe as ours."""
    import common
    p = append(PIONEER2_PROBE, ["P2_Probe", "P2_Verniers"], f"{name}-model-")
    for o in p.values():
        col.objects.link(o)
    r = bpy.data.objects.get("P2_Root")
    if r is not None and not r.users_collection:
        bpy.data.objects.remove(r)
    root = common.empty(name, col, parent)
    pr = p["P2_Probe"]
    pr.parent = root
    pr.matrix_parent_inverse.identity()
    pr.name = f"{name}-model"
    p["P2_Verniers"].name = f"{name}-verniers-model"
    return root


# --- Surveyor ----------------------------------------------------------------------------------------

SV_SEP = 29.824          # the spacecraft's separation plane on the Atlas-Centaur model (its PAYLOAD_INTERFACE)
SV_GROUND = 0.4618       # that plane above the pads' plane, the legs deployed and unstroked (the model's GROUND_Z)
SV_LEG_R = 1.96          # the footpads from the axis, deployed (hinge r 0.97 + the 1.04 m leg at 18.7 degrees)
SV_LEGS = (1, 2, 3)
SV_STOWED = ["SV_OmniA_Boom", "SV_OmniB_Boom", "SV_Scoop_Azimuth", "SV_Scoop_Elevation"]
SV_CRUISE = ["SV_ASPP_Roll", "SV_ASPP_Polar", "SV_PlanarArray", "SV_SolarPanel"]


def surveyor(col, parent=None, name="sv"):
    """surveyor.build with the model: `<name>` at the pads' plane (legs open), as ours, the spacecraft (`SV_Root`, at the
    separation plane) under it. Alone (no `parent`): turned so leg 1 points along +X, as our leg 0. On the Centaur
    (`parent`: atlas.build's `-payload`): turned with the Atlas-Centaur model (AC_YAW), its separation plane on the
    model's, and its two adapters under `parent` there (they stay on the Centaur). Objects are `<name>-model-SV_...`;
    `<name>-retro` is the retro with its AMR, `<name>-vernier1..3` the flames' anchors (-Z along the exhaust)."""
    import common
    with bpy.data.libraries.load(str(SURVEYOR), link=False) as (src, dst):
        dst.objects = list(src.objects)
    objs = {o.name: o for o in dst.objects}
    for o in objs.values():
        col.objects.link(o)
    ad = objs["SV_Adapter"]
    if parent is None:
        for o in [ad] + list(ad.children_recursive):
            bpy.data.objects.remove(o, do_unlink=True)
        objs = {k: o for k, o in objs.items() if k in bpy.data.objects and bpy.data.objects[k] == o}
        root = common.empty(name, col, None)
        root.rotation_euler = (0, 0, -math.pi / 2)
    else:
        face = SV_SEP + AC_Z - parent.location.z
        root = common.empty(name, col, parent, (0, 0, face - SV_GROUND))
        root.rotation_euler = (0, 0, AC_YAW)
        drop = ad.location.z                             # (the model's: its base 1.18 m under the separation plane, its top on it;
        ad.parent = parent                               #  placed at the plane, it sat up inside the lander: user, 2026-12-07)
        ad.matrix_parent_inverse.identity()
        ad.location = (0, 0, face + drop)
        ad.rotation_euler = (0, 0, AC_YAW)
    sv = objs["SV_Root"]
    sv.parent = root
    sv.matrix_parent_inverse.identity()
    sv.location = (0, 0, SV_GROUND)
    for k in SV_LEGS:                                    # the flames' anchors: the exits' +Z is the exhaust, the flames hang on -Z
        a = common.empty(f"{name}-vernier{k}", col, objs[f"SV_VernierExit_{k}"])
        a.rotation_euler = (math.pi, 0, 0)
    for o in objs.values():
        o.name = f"{name}-model-{o.name}"
    bpy.data.objects[f"{name}-model-SV_Retro"].name = f"{name}-retro"
    return root


def _sv_set(o, deg, frame):
    o.rotation_axis_angle[0] = math.radians(deg)
    if frame is not None:
        o.keyframe_insert("rotation_axis_angle", index=0, frame=frame)


def surveyor_open(u, name="sv", frame=None):
    """Stowed for launch (0: legs, booms and scoop folded, the A/SPP stowed) to cruise (1: unfolded, the solar panel at
    its cruise angle); keyed at `frame`."""
    ob = lambda n: bpy.data.objects[f"{name}-model-{n}"]
    for k in SV_LEGS:
        _sv_set(ob(f"SV_AFrame_{k}"), ob(f"SV_AFrame_{k}")["stow_deg"] * (1.0 - u), frame)
    for n in SV_STOWED:
        _sv_set(ob(n), ob(n).get("stow_deg", 0.0) * (1.0 - u), frame)
    for n in SV_CRUISE:
        _sv_set(ob(n), ob(n).get("cruise_deg", 0.0) * u, frame)


def surveyor_collapse(u, name="sv", frame=None):
    """Leg 1 folding past its stroke (0 to 1), its footpad kept level with the leg."""
    leg = bpy.data.objects[f"{name}-model-SV_Leg_1"]
    a = leg["collapse_deg"] * u
    _sv_set(leg, a, frame)
    _sv_set(bpy.data.objects[f"{name}-model-SV_Footpad_1"], -a, frame)


def surveyor_mirror(u, name="sv", frame=None):
    """The camera's hood turned through its survey pan (0 to 1: `landed_turn_deg`)."""
    hood = bpy.data.objects[f"{name}-model-SV_CameraHood"]
    _sv_set(hood, hood.get("landed_turn_deg", 120.0) * u, frame)


def fairing_halves(name="atlas"):
    """The Atlas-Centaur model's fairing halves, if it flies its own (else None)."""
    a, b = (bpy.data.objects.get(f"{name}-shroud-{h}-model") for h in "ab")
    return [a, b] if a and b else None


# --- Pegasus -----------------------------------------------------------------------------------------

PG_CUT = (0.03, 1.956)   # Pegasus's clips: the service module's faces wholly below this (local z, over its base) within
#                          this radius go (its aft bulkhead annulus, the SPS mount): the folded package fits with that cut
PG_SIDES = ("PX", "NX")  # our wing 0 (+X), wing 1 (-X)


def pegasus(col, parent, base_z, name="pegasus"):
    """pegasus_sat.build with the model: `<name>` at the SLA's top (the model's datum), Pegasus folded on it (its objects
    `<name>-model-PG_...`), its forward restraint on the boilerplate (`sat1-csm`: it leaves with it), the service module's
    aft bulkhead cut away (PG_CUT). Returns (root, wings): each wing's frames, root to tip (PX first)."""
    import bmesh
    import common
    with bpy.data.libraries.load(str(PEGASUS), link=False) as (src, dst):
        dst.objects = list(src.objects)
    objs = {o.name: o for o in dst.objects}
    for o in objs.values():
        col.objects.link(o)
    root = common.empty(name, col, parent, (0, 0, base_z))
    pg = objs["PG_Root"]
    pg.parent = root
    pg.matrix_parent_inverse.identity()
    pg.location = (0, 0, 0)
    for o in objs.values():
        o.name = f"{name}-model-{o.name}"
    bpy.context.view_layer.update()
    csm = bpy.data.objects.get("sat1-csm")
    fr = objs["PG_Forward_Restraint"]
    if csm is not None:
        m = fr.matrix_world.copy()
        fr.parent = csm
        fr.matrix_world = m
    sm = bpy.data.objects.get("sat1-sm-model")
    if sm is not None and not sm.get("pegasus_cut"):
        z1, r = PG_CUT
        sm.data = sm.data.copy()
        bm = bmesh.new()
        bm.from_mesh(sm.data)
        cut = [f for f in bm.faces if all(v.co.z < z1 and v.co.xy.length < r for v in f.verts)]
        bmesh.ops.delete(bm, geom=cut, context="FACES")
        bm.to_mesh(sm.data)
        bm.free()
        sm["pegasus_cut"] = len(cut)
    wings = [[bpy.data.objects[f"{name}-model-PG_{s}_Frame{k}"] for k in range(7)] for s in PG_SIDES]
    return root, wings


def pegasus_unfold(u_of, frame=None, name="pegasus"):
    """Each wing's `deploy` (0 folded .. 1 open; the restraints let go over its first tenth), keyed at `frame`."""
    for w, s in enumerate(PG_SIDES):
        o = bpy.data.objects[f"{name}-model-PG_Wing_{s}"]
        o["deploy"] = float(u_of(w))
        if frame is not None:
            o.keyframe_insert('["deploy"]', frame=frame)


# --- Juno II ---------------------------------------------------------------------------------------

J2_SEP = 13.36           # the booster / instrument compartment joint (the model's z: the tail skirt's bottom edge at 0)
J2_SPINDLE = 15.634      # the cluster's pivot, the tub's base (the shroud's base too)
J2_EXIT = -0.887         # the Jupiter's nozzle exit
J2_EXIT_R = 0.5875       # its radius
J2_LOX = (3.886, 10.239)   # the oxygen tank's frost band (J2_Booster's frost_z0, frost_z1)
J2_PAYLOAD = 18.463      # stage 4's forward skirt: Pioneer 4's seat
J2_CUTS = [2.1, 8.0, J2_SEP - 0.004]   # the break-ups' joints: tail | lower tank | upper tank | instrument compartment
J2_SHROUD_LIFT = 3.35    # how far the shroud must rise along the axis before it may move sideways (the model's README)


def juno2(name="juno1"):
    """juno1.build's Juno II (the `juno2` variant) with the model's parts: the Jupiter's mesh as `-booster`'s own (its NASA
    columns' switches baked on, so the clips' cut pieces keep them), the engine and turbine exhaust on it, the instrument
    compartment on it with the shroud (`<name>-model-J2_Shroud`, on the compartment, not spinning); the cluster under
    `-upper` (moved to the model's pivot), the tub on a holder of its own (`-tub-holder`, as Juno I's: the ascent leaves it
    on the compartment); `-explorer` moved so Pioneer 4 (juno1._pioneer4's, 0.9 above it) sits on stage 4's skirt. Our
    meshes hidden (Pioneer 4's kept), the eleven nozzles (the flames' anchors) moved onto the model's exits. The oxygen
    tank's material grafted with the frost and named `juno1-paint`, as ours."""
    import common
    root = bpy.data.objects[name]
    booster = bpy.data.objects[f"{name}-booster"]
    upper = bpy.data.objects[f"{name}-upper"]
    explorer = bpy.data.objects[f"{name}-explorer"]
    col = booster.users_collection[0]
    exits = [f"J2_Exit_S2_{k:02d}" for k in range(1, 12)]
    names = ["J2_Booster", "J2_Engine", "J2_Exit_S1", "J2_TurbineExhaust", "J2_Exit_Turbine", "J2_Guidance",
             "J2_Shroud", "J2_Shroud_Frustum", "J2_Shroud_Cylinder", "J2_Shroud_Cone", "J2_KickRocket", "J2_Cluster",
             "J2_Tub", "J2_Stage2", "J2_Stage3", "J2_Cone4", "J2_Stage4", "J2_Exit_S4", *exits]
    for o in root.children_recursive:
        if o.type == "MESH" and "-pioneer" not in o.name:
            o.hide_render = True
    p = append(JUNO2, names, f"{name}-model-")
    for o in p.values():
        col.objects.link(o)
    r = bpy.data.objects.get("J2_Root")
    if r and not r.users_collection:
        bpy.data.objects.remove(r)

    def adopt(o, parent, loc):
        o.parent = parent
        o.matrix_parent_inverse.identity()
        o.location = loc
        o.rotation_mode = "XYZ"
        o.rotation_euler = (0, 0, 0)

    model = p["J2_Booster"]
    booster.modifiers.clear()
    booster.data = model.data
    booster.hide_render = False
    for n in ("J2_Engine", "J2_TurbineExhaust"):
        o = p[n]
        m = o.matrix_local.copy()
        o.parent = booster
        o.matrix_parent_inverse.identity()
        o.matrix_basis = m
    bpy.data.objects.remove(model, do_unlink=True)
    # the NASA columns' switches (object properties the cut pieces wouldn't carry): baked to their values
    for mat in booster.data.materials:
        if not (mat and mat.use_nodes):
            continue
        nt = mat.node_tree
        for at in [n for n in nt.nodes if n.type == "ATTRIBUTE" and n.attribute_name.startswith("nasa_phi")]:
            v = nt.nodes.new("ShaderNodeValue")
            v.outputs[0].default_value = 1.0
            for link in list(at.outputs["Fac"].links):
                nt.links.new(v.outputs[0], link.to_socket)
            nt.nodes.remove(at)
    adopt(p["J2_Guidance"], booster, (0, 0, J2_SEP))
    adopt(p["J2_Shroud"], p["J2_Guidance"], (0, 0, J2_SPINDLE - J2_SEP))
    ours = bpy.data.materials.get(f"{name}-paint")
    if ours is not None:
        ours.name = f"{name}-paint-ours"
    lox = next(m for m in booster.data.materials if m and m.name == "J2_LOX_Tank")
    frost(lox, J2_LOX)
    lox.name = f"{name}-paint"
    # the cluster at the pivot, the tub on its own holder there
    upper.location.z = J2_SPINDLE
    adopt(p["J2_Cluster"], upper, (0, 0, 0))
    holder = common.empty(f"{name}-tub-holder", col, upper, (0, 0, 0))
    adopt(p["J2_Tub"], holder, (0, 0, 0))
    explorer.location = (0, 0, J2_PAYLOAD - 0.9 - J2_SPINDLE)
    # the eleven flames' anchors (our hidden nozzles: the flames start 0.12 below them) on the model's exits
    bpy.context.view_layer.update()
    inv = upper.matrix_world.inverted()
    for k, n in enumerate(exits):
        nz = bpy.data.objects[f"{name}-s2-nozzle{k}"]
        at = inv @ p[n].matrix_world.translation
        nz.location = (at.x, at.y, at.z + 0.12)
        nz.rotation_euler = (0, 0, 0)
    return root


J2_S4_SEAT = 17.559      # stage 4's origin, its seat in the support cone
J2_S4_EXIT = 17.128      # its nozzle's exit
J2_S3 = 15.667           # stage 3's origin (its motors' exits)


def juno2_stage4(stage, cone, name="p4"):
    """pioneer4_space.probe's fourth stage with the model's (`<name>-motor-model`: the coast and flyby remove it with ours):
    its exit where our motor's was (0.12 under the stage's origin), Pioneer 4 (under `cone`) raised onto its skirt; our
    motor hidden (its nozzle stays, the flame's anchor). Returns the stage's offset (model z to the stage's z)."""
    col = stage.users_collection[0]
    off = -0.12 - J2_S4_EXIT
    p = append(JUNO2, ["J2_Stage4", "J2_Exit_S4"], f"{name}-motor-model-")
    for o in [o for o in bpy.data.objects if o.name.startswith("J2_") and not o.users_collection]:
        bpy.data.objects.remove(o)
    place(p["J2_Stage4"], col, stage, (0, 0, J2_S4_SEAT + off))
    col.objects.link(p["J2_Exit_S4"])
    for n in (f"{name}-motor", f"{name}-motor-nozzle"):
        bpy.data.objects[n].hide_render = True
    cone.location = (0, 0, J2_PAYLOAD + off)
    return off


def juno2_stage3(ring, ring_z, name="p3"):
    """pioneer4_space.build_deploy's third stage with the model's (stage 3's ring of motors with the support cone, under
    `ring`, which sits `ring_z` along the stage's axis): fitted round stage 4 as in the stack; our three motors removed."""
    col = ring.users_collection[0]
    for o in [o for o in ring.children_recursive]:
        bpy.data.objects.remove(o, do_unlink=True)
    p = append(JUNO2, ["J2_Stage3", "J2_Cone4"], f"{name}-model-")
    for o in [o for o in bpy.data.objects if o.name.startswith("J2_") and not o.users_collection]:
        bpy.data.objects.remove(o)
    place(p["J2_Stage3"], col, ring, (0, 0, J2_S3 - 0.12 - J2_S4_EXIT - ring_z))
    col.objects.link(p["J2_Cone4"])


# --- Mariner 10 --------------------------------------------------------------------------------------

M10_SEP = 29.8196        # the separation plane (the model's z 0) in the Atlas-Centaur model's frame (its PAYLOAD_INTERFACE)
M10_HINGE = (1.559, -1.725)   # the D-1A halves' hinge lines: r, and z below the separation plane (on the stub's top)
M10_LAUNCH_HW = ("M10_Launch", "M10_StubAdapter", "M10_FairingHalf_1", "M10_FairingHalf_2", "M10_PayloadAdapter")
M10_SHADE = "M10_Sunshade"
_M10_E0, _M10_E1 = 0.05, 0.65


def _m10_ev(sec):
    return _M10_E0 + (_M10_E1 - _M10_E0) * sec / 235.0


M10_SEQUENCE = [   # the model's poses.SEQUENCE (TM 33-734): (object, u from, u to)
    (M10_SHADE, 0.00, 0.05),
    ("M10_LGA_Mast", _m10_ev(12), _m10_ev(17)), ("M10_MagBoom_Inner", _M10_E0, _m10_ev(10)),
    ("M10_MagBoom_Outer", _m10_ev(10), _m10_ev(20)), ("M10_PanelFold_PX", _M10_E0, _m10_ev(90)),
    ("M10_PanelFold_NX", _M10_E0, _m10_ev(90)), ("M10_HGA_Boom", _M10_E0, _M10_E1),
    ("M10_PSE_Boom", 0.70, 0.78), ("M10_HGA_Dish", 0.82, 0.90),
    ("M10_Scan_Clock", 0.92, 1.00), ("M10_Scan_Cone", 0.92, 1.00)]


def mariner10_shroud(name="atlas"):
    """ranger_space's PAYLOAD `shroud` for Mariner 10: the Atlas-Centaur model's fairing (Surveyor's) swapped for the model's
    own D-1A hardware: the stub on the Centaur, the two halves (`<name>-shroud-a-model`/`-b-model`, hinged at their feet:
    `pin_z`, in the Centaur's frame) under a holder at the separation plane, turned with the Centaur (AC_YAW)."""
    import common
    ag = bpy.data.objects[f"{name}-agena"]
    col = ag.users_collection[0]
    old = bpy.data.objects.get(f"{name}-shroud-holder-model")
    if old is not None:
        for o in [old] + list(old.children_recursive):
            bpy.data.objects.remove(o, do_unlink=True)
    p = append(MARINER10, ["M10_StubAdapter", "M10_FairingHalf_1", "M10_FairingHalf_2"], f"{name}-m10-")
    for o in [o for o in bpy.data.objects if o.name.startswith("M10_") and not o.users_collection]:
        bpy.data.objects.remove(o)
    holder = common.empty(f"{name}-shroud-holder-model", col, ag, (0, 0, M10_SEP + AC_Z))
    holder.rotation_euler = (0, 0, AC_YAW)
    for n in p:
        o = p[n]
        m = o.matrix_basis.copy()
        col.objects.link(o)
        o.parent = holder
        o.matrix_parent_inverse.identity()
        o.matrix_basis = m
    p["M10_StubAdapter"].name = f"{name}-m10-stub-model"
    for n, half in (("M10_FairingHalf_1", "a"), ("M10_FairingHalf_2", "b")):
        p[n].name = f"{name}-shroud-{half}-model"
        p[n]["pin_z"] = M10_SEP + AC_Z + M10_HINGE[1]


def mariner10(col, parent=None, name="m10"):
    """mariner10.build with the model: `<name>` at the separation plane, the spacecraft (`M10_Root`) under it, stowed
    (mariner10_open(0)). Alone (no `parent`): turned over (its Sun side up, the cameras and the low-gain antenna along -Z),
    no launch hardware. On the Centaur (`parent`: atlas.build's `-payload`): turned with the Atlas-Centaur model (AC_YAW),
    its separation plane on the model's, the payload adapter under `parent` there (it stays on the Centaur; the stub and
    the fairing come with mariner10_shroud). Objects are `<name>-model-M10_...`."""
    import common
    with bpy.data.libraries.load(str(MARINER10), link=False) as (src, dst):
        dst.objects = list(src.objects)
    objs = {o.name: o for o in dst.objects}
    for o in objs.values():
        col.objects.link(o)
    drop = [n for n in M10_LAUNCH_HW if not (parent is not None and n == "M10_PayloadAdapter")]
    for n in drop:
        bpy.data.objects.remove(objs.pop(n), do_unlink=True)
    if parent is None:
        root = common.empty(name, col, None)
        root.rotation_euler = (math.pi, 0, 0)
    else:
        face = M10_SEP + AC_Z - parent.location.z
        root = common.empty(name, col, parent, (0, 0, face))
        root.rotation_euler = (0, 0, AC_YAW)
        ad = objs["M10_PayloadAdapter"]
        m = ad.matrix_basis.copy()
        ad.parent = root
        ad.matrix_parent_inverse.identity()
        ad.matrix_basis = m
        bpy.context.view_layer.update()
        w = ad.matrix_world.copy()
        ad.parent = parent
        ad.matrix_world = w
    m10 = objs["M10_Root"]
    m10.parent = root
    m10.matrix_parent_inverse.identity()
    m10.location = (0, 0, 0)
    for o in objs.values():
        o.name = f"{name}-model-{o.name}"
    mariner10_open(0.0, name)
    return root


def mariner10_open(u, name="m10", frame=None):
    """Stowed for launch (0: every hinge at its `stow_deg`, the sunshade folded, the panels' tip tie on) to cruise (1), on
    the model's deployment timeline (M10_SEQUENCE); keyed at `frame`."""
    ob = lambda n: bpy.data.objects[f"{name}-model-{n}"]
    for n, t0, t1 in M10_SEQUENCE:
        x = min(1.0, max(0.0, (u - t0) / (t1 - t0)))
        f = x * x * (3 - 2 * x)
        o = ob(n)
        if n == M10_SHADE:
            o["fold"] = float(o.get("stow_value", 1.0) * (1.0 - f))
            if frame is not None:
                o.keyframe_insert('["fold"]', frame=frame)
        else:
            _sv_set(o, o.get("stow_deg", 0.0) * (1.0 - f), frame)
    tie = bpy.data.objects.get(f"{name}-model-M10_PanelTipTie")
    if tie is not None:
        tie.hide_render = u > 0.0
        if frame is not None:
            tie.keyframe_insert("hide_render", frame=frame)


# --- the R-7 Molniya (8K78M) -------------------------------------------------------------------------

MO_BLOCKS = ("MO_Booster_B", "MO_Booster_V", "MO_Booster_G", "MO_Booster_D")   # (as VK_BLOCKS; copied from R7-Vostok)
MO_BLOCKI_EXIT = 27.89      # the Block I's four chambers' exits (the model's z, r7.py's with the R-7 models)
MO_BLOCKI_XY = 0.495        # each at (+-, +-) this round the axis
MO_BLOCKI_NOZZLE_R = 0.35   # their flames' nozzle radius (the exits about 0.41 across their skirts)
MO_BLOCKL_EXIT = 35.60      # the Block L's engine's exit
MO_BLOCKL_NOZZLE_R = 0.28
MO_PAYLOAD = 37.70          # the payload plane: the Block L's spacecraft truss ring (PAYLOAD_INTERFACE)
MO_TOP = 37.70              # the Block L's top (alone, for planets.build_departure: its top at the origin)
MO_FAIR_HINGE = (1.32, 37.46)   # the fairing halves' hinges: out on +-X (their own origins), height
MO_BLOCKI_PARTS = ["MO_BlockI"] + [f"MO_BlockI_Vernier_{k}" for k in range(1, 5)] + ["MO_Adapter"]
MO_TAILS = [f"MO_BlockI_Tail_{k}" for k in range(1, 4)]
MO_BLOCKL_PARTS = ["MO_BlockL", "MO_BlockL_Engine"]


def _mo_holder(parent, zref, yaw, nm):
    """An empty under `parent` where the model's frame sits: the model's z `zref` on the parent's origin, turned `yaw`."""
    import common
    h = common.empty(nm, parent.users_collection[0], parent, (0, 0, -zref))
    h.rotation_euler = (0, 0, yaw)
    return h


def _mo_put(parts, holder, prefix, path=None):
    """The model's `parts` (appended, parents among them kept) under `holder`, each at its own place in the model's frame
    (`path`: another cache in the same frame, the Soyuz's)."""
    col = holder.users_collection[0]
    p = append(path or MOLNIYA, parts, prefix)
    roots = set()
    for n, o in p.items():
        col.objects.link(o)
        if o.parent not in p.values():               # (the model's flat parts hang under MO_Root, not brought along)
            if o.parent is not None:
                roots.add(o.parent)
            m = o.matrix_basis.copy()
            o.parent = holder
            o.matrix_parent_inverse.identity()
            o.matrix_basis = m
    for r in roots:                                   # (the orphaned roots, in no scene)
        if not r.users_collection:
            bpy.data.objects.remove(r)
    return p


def _mo_hide(o):
    for c in o.children:
        if c.type == "MESH":
            c.hide_render = True


def molniya_upper(name, yaw, l_only):
    """r7.py's "molniya" upper with the model's: our Block I (`-blocke`), Block L (`-blockl`) and fairing halves
    (`-lfairing-a/-b`) hidden, the model's under them (`<name>-mo-MO_...`): the Block I with its verniers, its three aft
    segments (`molniya_tails`) and the adapter under `-blocke`; the Block L with its engine and the BOZ truss under
    `-blockl`; each fairing half under ours (`pin_x` on ours: its hinge out on +-X, for the deployment's swing). The
    Block I's chamber (the flames' parent) moved onto its exits, `lw_exits` their four places, `lw_nozzle_r` theirs.
    "molniya-l" (`l_only`): the Block L alone with its engine under `-blocke`, its exit where our chamber is. Returns the
    probe's height over the probe's parent (`-blockl`, or `-blocke` alone)."""
    be = bpy.data.objects[f"{name}-blocke"]
    z0 = be.location.z
    pre = f"{name}-mo-"
    _mo_hide(be)
    ch = bpy.data.objects[f"{name}-blocke-chamber"]
    if l_only:
        zl = MO_BLOCKL_EXIT - ch.location.z
        _mo_put(MO_BLOCKL_PARTS, _mo_holder(be, zl, yaw, f"{name}-blocke-mo"), pre)
        ch["lw_nozzle_r"] = MO_BLOCKL_NOZZLE_R
        return MO_PAYLOAD - zl
    _mo_put(MO_BLOCKI_PARTS + MO_TAILS, _mo_holder(be, z0, yaw, f"{name}-blocke-mo"), pre)
    ch.location = (0, 0, MO_BLOCKI_EXIT - z0)
    ch["lw_exits"] = [(MO_BLOCKI_XY * dx, MO_BLOCKI_XY * dy) for dx, dy in ((1, 1), (-1, 1), (-1, -1), (1, -1))]
    ch["lw_nozzle_r"] = MO_BLOCKI_NOZZLE_R
    bl = bpy.data.objects[f"{name}-blockl"]
    _mo_hide(bl)
    zl = z0 + bl.location.z
    _mo_put(MO_BLOCKL_PARTS + ["MO_BlockL_BOZ"], _mo_holder(bl, zl, yaw, f"{name}-blockl-mo"), pre)
    for half, part in (("a", "MO_Fairing_1"), ("b", "MO_Fairing_2")):
        h = bpy.data.objects[f"{name}-lfairing-{half}"]
        h.hide_render = True
        h["pin_x"] = MO_FAIR_HINGE[0]
        _mo_put([part], _mo_holder(h, z0, yaw, f"{name}-lfairing-{half}-mo"), pre)
    return MO_PAYLOAD - zl


def molniya_tails(name="r7"):
    """The Block I's three aft segments (`rotation_axis_angle[0]` tips one out by its `swing_deg`), or []."""
    return [o for o in (bpy.data.objects.get(f"{name}-mo-{n}") for n in MO_TAILS) if o is not None]


def key_molniya_tails(tails, f, w):
    """The aft segments let go `w` seconds ago: pushed straight out 0.4 m first (tipped in place, one hits the Block I),
    then tipping out and falling behind (the Block I's thrust, about 1 m/s/s, in its own frame)."""
    for k, o in enumerate(tails):
        if "lw_rest" not in o:
            o["lw_rest"] = list(o.location)
        rest = Vector(o["lw_rest"])
        out = Vector((rest.x, rest.y, 0.0)).normalized()
        u = max(0.0, w - 0.05 * k)
        push = 0.4 * min(1.0, u / 0.35) + 0.5 * max(0.0, u - 0.35)
        o.location = rest + out * push + Vector((0, 0, -0.5 * u * u))
        o.rotation_axis_angle[0] = math.radians(o.get("swing_deg", 35.0)) * min(1.0, max(0.0, u - 0.35) / 1.2) \
            + math.radians(20) * max(0.0, u - 1.55)
        o.keyframe_insert("location", frame=f)
        o.keyframe_insert("rotation_axis_angle", index=0, frame=f)


def molniya_blockl(col, name="blockl"):
    """The model's Block L alone, with its engine, along +Z, its top at the origin (planets.upper_stage's frame)."""
    import common
    root = common.empty(name, col)
    _mo_put(MO_BLOCKL_PARTS, _mo_holder(root, MO_TOP, 0.0, f"{name}-mo"), f"{name}-mo-")
    return root

# --- the Titan IIIE-Centaur ---------------------------------------------------------------------------

TC_YAW = math.radians(-90)  # its solids (its +-X) onto our +-Y, its front (-Y: the lettering, the "4") toward the pads' -X
TC_INTERSTAGE = 29.353      # Stage II's top, the interstage's base (its z 0 at the core's exits, as ours)
TC_SEP = 32.233             # the Centaur's origin: the separation plane in the interstage's top
TC_PAYLOAD = 39.162         # the payload plane: the Viking transition adapter's top face
TC_SHROUD = (31.425, 48.533)   # the shroud: its hinge plane, its tip
TC_SHROUD_R = 2.162         # its outer radius
TC_PARTS = {"TC_Stage1": ("core", "core-body-model"), "TC_Stage2": ("core", "core-body2-model"),
            "TC_Interstage": ("core", "adapter-model"), "TC_Centaur": ("agena", "agena-model"),
            "TC_Shroud": ("agena", "shroud-holder-tc")}


def titan3e(name="atlas"):
    """atlas.build's Titan IIIE-Centaur with the model's parts (TITAN3E_ON's note); our meshes hidden, our chambers (the
    flames' anchors) on the model's exits: the core's between its two LR87s, each solid's on its own (canted), the
    Centaur's two on the RL10s."""
    from mathutils import Matrix, Vector
    root = bpy.data.objects[name]
    col = root.users_collection[0]
    for o in root.children_recursive:
        if o.type == "MESH":
            o.hide_render = True
    with bpy.data.libraries.load(str(TITAN3E), link=False) as (src, dst):
        names = [n for n in src.objects if n.startswith("TC_")]
    p = append(TITAN3E, names, f"{name}-model-")
    for n, o in p.items():
        if n != "TC_Root":
            col.objects.link(o)
    place(p["TC_Root"], col, root, yaw=TC_YAW)
    bpy.context.view_layer.update()
    moves = []
    for n, (holder, new) in TC_PARTS.items():
        moves.append((p[n], bpy.data.objects[f"{name}-{holder}"], f"{name}-{new}"))
    for k in (1, 2):
        srm = p[f"TC_SRM_{k}"]
        y = srm.matrix_world.translation.y
        j = next(j for j in range(2) if (bpy.data.objects[f"{name}-boosters-srb{j}"].matrix_world.translation.y > 0) == (y > 0))
        moves.append((srm, bpy.data.objects[f"{name}-boosters-srb{j}"], f"{name}-boosters-model{j}"))
        bpy.data.objects[f"{name}-booster{j}"].matrix_world = p[f"TC_Exit_SRM_{k}"].matrix_world.copy()
    worlds = [(o, parent, new, o.matrix_world.copy()) for o, parent, new in moves]
    for o, parent, new, mw in worlds:
        o.parent = parent
        o.matrix_parent_inverse.identity()
        o.matrix_world = mw
        o.name = new
    for half in (p["TC_ShroudHalf_1"], p["TC_ShroudHalf_2"]):
        mid = sum((half.matrix_world @ Vector(c) for c in half.bound_box), Vector()) / 8
        half.name = f"{name}-shroud-{'a' if mid.x > 0 else 'b'}-tc"
    e1, e2 = p["TC_Exit_S1_1"].matrix_world, p["TC_Exit_S1_2"].matrix_world
    bpy.data.objects[f"{name}-sustainer"].matrix_world = Matrix.Translation((e1.translation + e2.translation) / 2) @ \
        e1.to_quaternion().to_matrix().to_4x4()
    for k, nm in enumerate(("", "2")):
        bpy.data.objects[f"{name}-agena-chamber{nm}"].matrix_world = p[f"TC_Exit_Centaur_{k + 1}"].matrix_world.copy()
    bpy.data.objects.remove(p["TC_Root"], do_unlink=True)
    bpy.context.view_layer.update()
    return root


def titan3e_halves(name="atlas"):
    """The Titan IIIE model's shroud halves (each hinged on its own line: AXIS_ANGLE, W only, its `release_deg`), or None."""
    a, b = (bpy.data.objects.get(f"{name}-shroud-{h}-tc") for h in "ab")
    return [a, b] if a and b else None


def titan3e_solids(name="atlas"):
    """[(the solid's empty, its side: +1 on our +Y, -1 on -Y)] when the Titan IIIE model flies, else []."""
    if bpy.data.objects.get(f"{name}-boosters-model0") is None:
        return []
    out = []
    for k in range(2):
        s = bpy.data.objects[f"{name}-boosters-srb{k}"]
        out.append((s, 1 if s.location.y > 0 else -1))
    return out


# --- Luna 15 (the Ye-8-5 sample-return lander, the user's model) -------------------------------------------

L15_SEP_UP = 0.85         # the model's z 0 (its separation plane) above the Block D's top: the adapter truss's height
L15_GROUND = 0.40         # the model's z 0 above the ground, landed (its pads' plane)
L15_PAD_R, L15_PAD_A0 = 2.333, math.pi / 4     # the pads' centres, landed: r and the first one's azimuth (then every 90)
L15_MAIN_R, L15_ASC_R = 0.158, 0.12            # the main engine's nozzle exit, the return rocket's
L15_POSE = None           # "launch", "cruise" or "landed" (None: launch on a parent, landed alone; luna15_space sets it)
L15_EARTH = ("LU_Parachute", "LU_CapsuleBalloon_1", "LU_CapsuleBalloon_2", "LU_CapsuleWhips")   # (saved hidden: dropped)
L15_ALIAS = {"KT_Body": "desc", "KT_Exit_Main": "engine", "LU_Arm": "arm", "LU_DrillBit": "drill", "LU_Ascent": "asc",
             "LU_Exit_Ascent": "asc-engine", "LU_Capsule": "capsule"}     # (ye8.build's names, which the clips address)


def _aa(o, deg):
    aa = list(o.rotation_axis_angle)
    aa[0] = math.radians(deg)
    o.rotation_axis_angle = aa


def luna15(col, parent=None, name="ye8", pose=None):
    """ye8.build's sampler with the model: `<name>` at the pads' plane alone (landed or cruise), or at `parent`'s origin
    (proton.build's `-payload`, the Block D's top) with the craft stowed for launch on its adapter truss, the truss under
    `parent` (it stays on the Block D). Objects are `<name>-model-<model name>`, but for ye8's own names (L15_ALIAS:
    `<name>-desc`, `-engine` (the main engine's exit), `-arm`, `-drill` (the bit: its spin and travel), `-asc`,
    `-asc-engine`, `-capsule`). Drop tanks on in launch and cruise, gone landed."""
    import common
    pose = pose or L15_POSE or ("launch" if parent is not None else "landed")
    with bpy.data.libraries.load(str(LUNA15), link=False) as (src, dst):
        dst.objects = list(src.objects)
    objs = {o.name: o for o in dst.objects}
    for o in objs.values():
        col.objects.link(o)
    drop = list(L15_EARTH)
    if parent is None:
        drop += ["KT_Adapter", "KT_AdapterRoot"]
    if pose == "landed":
        drop += ["KT_DropTank_A", "KT_DropTank_B"]
    for n in drop:
        bpy.data.objects.remove(objs.pop(n), do_unlink=True)
    root = common.empty(name, col, parent)
    kt = objs["KT_Root"]
    kt.parent = root
    kt.matrix_parent_inverse.identity()
    kt.location = (0, 0, L15_SEP_UP if parent is not None else L15_GROUND)
    if parent is not None:
        ad = objs["KT_AdapterRoot"]
        ad.parent = parent
        ad.matrix_parent_inverse.identity()
        ad.location = (0, 0, 0)
    if pose == "launch":
        for o in objs.values():
            if o.name.startswith("KT_Leg_") or o.name.startswith("LU_AscentAntenna_"):
                _aa(o, o["stow_deg"])
    for n, o in objs.items():
        o.name = f"{name}-" + L15_ALIAS[n] if n in L15_ALIAS else f"{name}-model-{n}"
    bpy.context.view_layer.update()
    return root


def luna15_arm(u, name="ye8", key=None):
    """The sampling arm stowed upright (0) or down at the ground (1), its drill head turning bit-down with it (the sweep
    the model's gate proved); `key`: the frame to key them on."""
    arm, head = bpy.data.objects[f"{name}-arm"], bpy.data.objects[f"{name}-model-LU_DrillHead"]
    _aa(arm, arm["sample_deg"] * u)
    _aa(head, head["sample_deg"] * u)
    if key is not None:
        arm.keyframe_insert("rotation_axis_angle", frame=key)
        head.keyframe_insert("rotation_axis_angle", frame=key)


def luna15_clear(name="ye8"):
    """The arm swung out by its `clear_deg`, clear of the rising return rocket (the model's liftoff_ready)."""
    arm = bpy.data.objects[f"{name}-arm"]
    _aa(arm, arm["clear_deg"])


def luna15_bit(u, spin, name="ye8", key=None):
    """The coring bit: `u` of its travel into the ground, turned by `spin` (radians) about its axis."""
    bit = bpy.data.objects[f"{name}-drill"]
    bit.location = (0.0, 0.0, -0.03 + u * bit.get("travel", 0.35))
    bit.rotation_euler = (0.0, 0.0, spin)
    if key is not None:
        bit.keyframe_insert("location", frame=key)
        bit.keyframe_insert("rotation_euler", frame=key)


def luna15_tip(name="ye8"):
    """The coring bit's lowest point, in the world (the dust's source)."""
    from mathutils import Vector
    bit = bpy.data.objects[f"{name}-drill"]
    return min((bit.matrix_world @ Vector(c) for c in bit.bound_box), key=lambda v: v.z)


# --- Luna 17 (the Ye-8 with Lunokhod 1, the user's model: Luna 15's KT, the rover deck, four folding rails) ---------

L17_DECK = 1.30           # the lanes' running surface in the KT's frame (the rover's root, its wheels' contact plane)
L17_LANE_X = 1.33         # the lanes' ends: the front rails' hinges
L17_WHEEL_R, L17_ODO_R = 0.255, 0.125
L17_WHEEL_X = (0.8525, 0.284, -0.284, -0.8525)
L17_HIDDEN = ("LK_Decal_CCCP",)
L17_RAMPS = ("L17_Ramp_Fwd_L", "L17_Ramp_Fwd_R", "L17_Ramp_Aft_L", "L17_Ramp_Aft_R")
L17_WHEELS = tuple(f"LK_Wheel_{k}" for k in range(1, 9))


def luna17(col, parent=None, name="ye8", pose=None, rover="lk"):
    """ye8.build's rover lander with the model, placed as luna15() places Luna 15 (the same KT, the same names for its
    parts: `<name>-desc`, `-engine`), the rover's root `rover` (its wheels' contact plane, +X forward; unparent it to
    drive off), the rest `<name>-model-<model name>`. Every pose here has the rails folded up, the high-gain antenna
    stowed, the lid closed and the ninth wheel raised (luna17_ramps, _lid, _hga, _odo move them); drop tanks on in
    launch and cruise, gone landed."""
    import common
    pose = pose or L15_POSE or ("launch" if parent is not None else "landed")
    with bpy.data.libraries.load(str(LUNA17), link=False) as (src, dst):
        dst.objects = list(src.objects)
    objs = {o.name: o for o in dst.objects}
    for o in objs.values():
        col.objects.link(o)
    drop = list(L17_HIDDEN)
    if parent is None:
        drop += ["KT_Adapter", "KT_AdapterRoot"]
    if pose == "landed":
        drop += ["KT_DropTank_A", "KT_DropTank_B"]
    for n in drop:
        if n in objs:
            bpy.data.objects.remove(objs.pop(n), do_unlink=True)
    root = common.empty(name, col, parent)
    kt = objs["KT_Root"]
    kt.parent = root
    kt.matrix_parent_inverse.identity()
    kt.location = (0, 0, L15_SEP_UP if parent is not None else L15_GROUND)
    if parent is not None:
        ad = objs["KT_AdapterRoot"]
        ad.parent = parent
        ad.matrix_parent_inverse.identity()
        ad.location = (0, 0, 0)
    for n, o in objs.items():
        if pose == "launch" and n.startswith("KT_Leg_"):
            _aa(o, o["stow_deg"])
    for n, o in objs.items():
        o.name = rover if n == "LK_Root" else f"{name}-" + L15_ALIAS[n] if n in L15_ALIAS else f"{name}-model-{n}"
    luna17_ramps(0.0, name)
    luna17_hga(0.0, name)
    luna17_odo(0.0, name)
    bpy.context.view_layer.update()
    return root


def _l17_key(o, key):
    if key is not None:
        o.keyframe_insert("rotation_axis_angle", frame=key)


def luna17_ramps(u, name="ye8", key=None):
    """The four rails folded up (0) or unfolded to the ground (1), both their hinges together (the model's sweep)."""
    for n in L17_RAMPS:
        for m in (n, n + "_Tip"):
            o = bpy.data.objects[f"{name}-model-{m}"]
            _aa(o, o["stow_deg"] * (1 - u))
            _l17_key(o, key)


def luna17_lid(u, name="ye8", key=None):
    """The rover's lid closed (0) or open to its driving angle (1); open it only with the high-gain antenna working."""
    o = bpy.data.objects[f"{name}-model-LK_Lid"]
    _aa(o, o["open_deg"] * u)
    _l17_key(o, key)


def luna17_hga(u, name="ye8", key=None):
    """The high-gain antenna stowed back over the lid (0) or working, forward and up (1)."""
    o = bpy.data.objects[f"{name}-model-LK_HGA"]
    _aa(o, o["stow_deg"] * (1 - u))
    _l17_key(o, key)


def luna17_odo(u, name="ye8", key=None):
    """The ninth (odometer) wheel's arm raised (0) or down on the ground (1)."""
    o = bpy.data.objects[f"{name}-model-LK_OdoArm"]
    _aa(o, o["stow_deg"] * (1 - u))
    _l17_key(o, key)


def luna17_spin(dist, name="ye8", key=None):
    """Every wheel turned for `dist` metres rolled forward (+X), the ninth wheel with them."""
    for n in L17_WHEELS + ("LK_OdoWheel",):
        o = bpy.data.objects[f"{name}-model-{n}"]
        _aa(o, math.degrees(dist / (L17_ODO_R if n == "LK_OdoWheel" else L17_WHEEL_R)))
        _l17_key(o, key)


def luna17_path(x, slope_deg, name="ye8"):
    """The rover rolled off along +X with its centre x from the deck's centre (the KT's frame): (z, pitch) of its root
    above the ground, all eight wheels on or above the lane, the front rail and the ground, the lowest touching
    (the model's poses.path, which its drive-off check proved); pitch negative nose down."""
    th = math.radians(slope_deg)
    ground = -L15_GROUND

    def surface(px):
        if px <= L17_LANE_X:
            return L17_DECK
        return max(L17_DECK - (px - L17_LANE_X) * math.tan(th), ground)
    xf, xr = x + L17_WHEEL_X[0], x + L17_WHEEL_X[-1]
    pitch = math.atan2(surface(xf) - surface(xr), xf - xr)
    need = -1e9
    for wx in L17_WHEEL_X:
        cx = x + wx * math.cos(pitch) - L17_WHEEL_R * math.sin(pitch)
        cz = wx * math.sin(pitch) + L17_WHEEL_R * math.cos(pitch)
        for i in range(-25, 26):
            k = L17_WHEEL_R * i / 25.5
            bottom = cz - math.sqrt(max(L17_WHEEL_R ** 2 - k * k, 0.0))
            need = max(need, surface(cx + k) - bottom)
    return need - ground, pitch


# --- Viking 1 (the user's model: the orbiter, the lander capsule, the lander, the launch adapter) --------------------

VK_SEAT_DZ = 1.9533       # the model's z 0 (the orbiter's separation plane) above the VTA's top (the payload's mount)
VK_SEAT_YAW = 37.0        # its seat about the axis, in the Titan IIIE model's frame (then TC_YAW into ours)
VK_RIM = 1.76             # the capsule's rim plane (VK_Capsule), in the model's frame
VK_NOSE = 1.105           # the aeroshell's nose (the heat shield faces -Z, toward the orbiter)
VK_BODY = 1.45            # the lander's body bottom (VK_Lander's origin)
VK_GROUND = 0.22          # landed: the pads' plane this far below the body's bottom
VK_WINGS = ("VK_Wing_PX", "VK_Wing_PY", "VK_Wing_NX", "VK_Wing_NY")
VK_WINGS_OUT = tuple(n.replace("Wing_", "WingOuter_") for n in VK_WINGS)
VK_ORBITER_STOW = VK_WINGS + VK_WINGS_OUT + ("VK_RelayAntenna", "VK_HGA", "VK_ScanPlatform")
VK_LEGS = ("VK_Leg_1", "VK_Leg_2", "VK_Leg_3")
VK_LHGA = ("VK_LHGA_Mast", "VK_LHGA_Upper", "VK_LHGA_Dish")
VK_LANDER_STOW = VK_LEGS + ("VK_MetBoom",) + VK_LHGA + ("VK_Sampler_Az",)
VK_CAP = ("VK_BioshieldCap", "VK_EquipmentModule")
VK_SEQ = {"cap": (0.00, 0.12), "inner1": (0.15, 0.30), "outer": (0.30, 0.50), "inner2": (0.50, 0.62),
          "VK_RelayAntenna": (0.62, 0.72), "VK_HGA": (0.72, 0.88), "VK_ScanPlatform": (0.86, 1.00)}   # (poses.SEQUENCE)
VK_CAP_THROW = 3.0
VK_LANDER_ALIAS = {"VK_TDE_1": "tde0", "VK_TDE_2": "tde1", "VK_TDE_3": "tde2", "VK_Camera_1": "cam0", "VK_Camera_2": "cam1"}


def _vk_load(col):
    with bpy.data.libraries.load(str(VIKING), link=False) as (src, dst):
        dst.objects = list(src.objects)
    objs = {o.name: o for o in dst.objects}
    for o in objs.values():
        col.objects.link(o)
    bpy.context.view_layer.update()          # (their world matrices, before any is moved)
    return objs


def _vk_drop(objs, n):
    """`n` and everything under it, gone."""
    o = objs.get(n)
    if o is None:
        return
    for c in [o] + list(o.children_recursive):
        objs.pop(c.name, None)
        bpy.data.objects.remove(c, do_unlink=True)


def _vk_seat(o, parent, loc, rot=None):
    o.parent = parent
    o.matrix_parent_inverse.identity()
    o.matrix_basis = Matrix.Translation(loc) @ (rot or Matrix())


def _vk_ease(u, span):
    x = min(1.0, max(0.0, (u - span[0]) / (span[1] - span[0])))
    return x * x * (3 - 2 * x)


def _vk_stow(objs, names, u=1.0):
    for n in names:
        if n in objs:
            _aa(objs[n], objs[n]["stow_deg"] * u)


def viking(col, parent=None, name="vo", pose="launch", with_capsule=True):
    """viking.orbiter's craft with the model, its root `name` on the orbiter's separation plane (+Z toward the capsule,
    which rides as `<name>-cap` and leaves along +Z), the rest `<name>-model-<model name>`. On `parent` (atlas.py's
    payload mount, the Centaur's VTA top) it sits on its adapter, seated as the model's gate proved; the adapter goes on
    the mount (it stays on the Centaur). `pose`: "launch" (everything stowed, the bioshield's cap on: viking_deploy
    unfolds it) or "cruise" (deployed, the cap gone, the lander folded in its capsule); `with_capsule`: False for the
    orbiter alone (the capsule adapter and the bioshield's base stay on it)."""
    import common
    objs = _vk_load(col)
    _vk_drop(objs, "VK_Parachute")
    if parent is None:
        _vk_drop(objs, "VK_SCAdapter")
    if pose != "launch":
        for n in VK_CAP:
            _vk_drop(objs, n)
    if not with_capsule:
        _vk_drop(objs, "VK_Capsule")
    root = common.empty(name, col, parent)
    vk = objs["VK_Root"]
    ad = objs.get("VK_SCAdapter")
    # the adapter's own seat in the model (its field joint VK_SEAT_DZ below the separation plane): kept when it moves to
    # the stage, or its tripods rode 1.95 m up inside the orbiter and floated that far off the VTA once it left (user,
    # 2026-12-07)
    ad_off = (vk.matrix_world.inverted() @ ad.matrix_world) if ad is not None else None
    yaw = Matrix.Rotation(math.radians(VK_SEAT_YAW) + TC_YAW, 4, "Z") if parent is not None else Matrix()
    _vk_seat(vk, root, (0, 0, 0))
    if parent is not None:
        root.location = (0, 0, VK_SEAT_DZ)
        root.rotation_euler = yaw.to_euler()
        _vk_seat(ad, parent, (0, 0, VK_SEAT_DZ), yaw)
        ad.matrix_basis = ad.matrix_basis @ ad_off
    _vk_stow(objs, VK_LANDER_STOW)
    if pose == "launch":
        _vk_stow(objs, VK_ORBITER_STOW)
        objs["VK_BioshieldCap"]["lw_home"] = tuple(objs["VK_BioshieldCap"].location)
    for n, o in objs.items():
        o.name = f"{name}-cap" if n == "VK_Capsule" else f"{name}-model-{n}"
    bpy.context.view_layer.update()
    return root


def viking_deploy(u, name="vo", key=None):
    """The model's deployment after the Centaur lets go, 0 (launch) to 1 (cruise) on its own timeline: the bioshield's
    cap thrown off along +Z, the solar panels' two stages and their outer panels, the relay antenna, the high-gain
    antenna, the scan platform."""
    ob = bpy.data.objects
    cap = ob.get(f"{name}-model-VK_BioshieldCap")
    if cap is not None:
        fc = _vk_ease(u, VK_SEQ["cap"])
        home = Vector(cap["lw_home"])
        cap.location = home + Vector((0, 0, VK_CAP_THROW * fc))
        for o in [cap] + list(cap.children_recursive):
            o.hide_render = fc >= 1.0
            if key is not None:
                o.keyframe_insert("hide_render", frame=key)
        if key is not None:
            cap.keyframe_insert("location", frame=key)
    i1, o_, i2 = (_vk_ease(u, VK_SEQ[k]) for k in ("inner1", "outer", "inner2"))
    moved = []
    for n in VK_WINGS:
        w = ob[f"{name}-model-{n}"]
        s, step = w["stow_deg"], w.get("step1_deg", w["stow_deg"] * 0.6)
        _aa(w, s - step * i1 - (s - step) * i2)
        moved.append(w)
    for n in VK_WINGS_OUT:
        w = ob[f"{name}-model-{n}"]
        _aa(w, w["stow_deg"] * (1 - o_))
        moved.append(w)
    for n in ("VK_RelayAntenna", "VK_HGA", "VK_ScanPlatform"):
        w = ob[f"{name}-model-{n}"]
        _aa(w, w["stow_deg"] * (1 - _vk_ease(u, VK_SEQ[n])))
        moved.append(w)
    if key is not None:
        for w in moved:
            w.keyframe_insert("rotation_axis_angle", frame=key)


def viking_entry(col, name="vc"):
    """viking.capsule's entry vehicle with the model: the aeroshell, the base cover and the lander folded inside, its
    heat shield along +Z, its nose 0.85 m ahead of the root (planets.build_venus_entry's probe)."""
    import common
    objs = _vk_load(col)
    for n in ("VK_Orbiter", "VK_SCAdapter", "VK_VLCA", "VK_BioshieldCap", "VK_Parachute"):
        _vk_drop(objs, n)
    root = common.empty(name, col)
    cap = objs["VK_Capsule"]
    _vk_seat(cap, root, (0, 0, 0.85 - (VK_RIM - VK_NOSE)), Matrix.Rotation(math.pi, 4, "X"))
    _vk_drop(objs, "VK_Root")  # (its children: only what the drops above left, if any)
    _vk_stow(objs, VK_LANDER_STOW)
    for n, o in objs.items():
        o.name = f"{name}-model-{n}"
    bpy.context.view_layer.update()
    return root


def viking_lander(col, name="vl", pose="landed"):
    """viking.lander's lander with the model, its root `name` on its pads' plane, +Z up. `pose`: "landing" (the legs
    out, the meteorology boom and the high-gain antenna still folded, the sampler's shroud on) or "landed" (everything
    out, the shroud gone). The terminal engines' exits are `<name>-tde0..2` (local -Z along the exhaust), the camera
    heads `<name>-cam0/1` (they turn about local Z: AXIS_ANGLE), the rest `<name>-model-<model name>`."""
    import common
    objs = _vk_load(col)
    lander = objs["VK_Lander"]
    keep = {lander.name} | {c.name for c in lander.children_recursive}
    root = common.empty(name, col)
    _vk_seat(lander, root, (0, 0, VK_GROUND))
    for n in [n for n in objs if n not in keep]:
        if n in objs:
            _vk_drop(objs, n)
    if pose == "landing":
        _vk_stow(objs, ("VK_MetBoom",) + VK_LHGA + ("VK_Sampler_Az",))
    else:
        objs["VK_SamplerShroud"].hide_render = True
    for n, o in objs.items():
        o.name = f"{name}-" + VK_LANDER_ALIAS[n] if n in VK_LANDER_ALIAS else f"{name}-model-{n}"
    bpy.context.view_layer.update()
    return root


def viking_descent(col, cap="vc", lander="vl"):
    """The descent's two parts with the model: the base cover with the parachute open over it (`cap`, its root on the
    capsule's rim plane, +Z up toward the chute) and the lander below it, its legs out (`lander`, on its pads' plane);
    the aeroshell long gone. The lander's names as viking_lander's."""
    import common
    objs = _vk_load(col)
    croot, lroot = common.empty(cap, col), common.empty(lander, col)
    bc, ld = objs["VK_BaseCover"], objs["VK_Lander"]
    keep = {bc.name, ld.name} | {c.name for c in bc.children_recursive} | {c.name for c in ld.children_recursive}
    bcm = bc.matrix_world.copy()
    _vk_seat(ld, lroot, (0, 0, VK_GROUND))
    bc.parent = croot
    bc.matrix_parent_inverse.identity()
    bc.matrix_basis = Matrix.Translation((0, 0, -VK_RIM)) @ bcm
    for n in [n for n in objs if n not in keep]:
        if n in objs:
            _vk_drop(objs, n)
    _vk_stow(objs, ("VK_MetBoom",) + VK_LHGA + ("VK_Sampler_Az",))
    chute = objs["VK_Parachute"]
    chute.hide_render = False
    chute.hide_viewport = False
    chute["open"] = 1.0
    keys = chute.data.shape_keys
    if keys is not None:                     # (its drivers set them too; set at once, as the model's poses do)
        kb = keys.key_blocks
        if "stream" in kb:
            kb["stream"].value = 0.0
        if "inflate" in kb:
            kb["inflate"].value = 1.0
    for n, o in objs.items():
        o.name = f"{lander}-" + VK_LANDER_ALIAS[n] if n in VK_LANDER_ALIAS else f"{lander}-model-{n}"
    bpy.context.view_layer.update()
    return croot, lroot


def viking_arm(u, name="vl", key=None, down=0.0):
    """The sampler's boom out by `u` (its `extend`), aimed `down` degrees below level, from its stowed azimuth to its
    working one as it starts."""
    ob = bpy.data.objects
    boom, el, az = ob[f"{name}-model-VK_SamplerBoom"], ob[f"{name}-model-VK_Sampler_El"], ob[f"{name}-model-VK_Sampler_Az"]
    boom["extend"] = u
    boom.update_tag()                        # (its drivers: the boom's shape key, the head's place)
    _aa(el, -down * min(1.0, u * 3.0))
    _aa(az, az["stow_deg"] * (1 - min(1.0, u * 4.0)))
    if key is not None:
        boom.keyframe_insert('["extend"]', frame=key)
        el.keyframe_insert("rotation_axis_angle", frame=key)
        az.keyframe_insert("rotation_axis_angle", frame=key)


# --- the Mercury-Redstone (MR-3) and the Mercury capsule (the user's model) ------------------------------------------

MC_SHIELD = 17.988        # the heat shield's face in the model's frame: the procedural capsule's root (mercury.build's)
MC_RIM = 18.0604          # MC_Root: the capsule's rim (McDonnell Z104.50)
MC_TOP = 20.117 - MC_SHIELD   # the recovery cylinder's top above the shield's face (the main's attachment)
MC_ALIAS = {"MC_Retropack": "retropack", "MC_Tower": "tower", "MC_HeatShield": "shield",
            "MC_Exit_Retro_1": "retro0", "MC_Exit_Retro_2": "retro1", "MC_Exit_Retro_3": "retro2",
            "MC_Exit_TowerJettison_1": "tower-nozzle0", "MC_Exit_TowerJettison_2": "tower-nozzle1",
            "MC_Exit_TowerJettison_3": "tower-nozzle2"}     # (the clips' jettison is the normal one: its own motor)
MC_ATLAS_SHOW = ("MC_Window_LB7", "MC_Hatch_LB7", "MC_HeatShield_Ablative")
MC_ATLAS_HIDE = ("MC_PortholePanel_MR3", "MC_Hatch_MR3")


def _mc_load(col):
    """The Mercury cache's objects, by their saved names (a second copy in one file gets suffixed names)."""
    with bpy.data.libraries.load(str(MERCURY), link=False) as (src, dst):
        names = list(src.objects)
        dst.objects = list(names)            # (a copy: Blender fills the list it is given with the objects)
    objs = dict(zip(names, dst.objects))
    for o in objs.values():
        col.objects.link(o)
    bpy.context.view_layer.update()
    return objs


def _mc_drop(objs, n):
    o = objs.get(n)
    if o is None:
        return
    gone = [o] + list(o.children_recursive)
    for k in [k for k, v in objs.items() if v in gone]:
        objs.pop(k)
    for c in gone:
        bpy.data.objects.remove(c, do_unlink=True)


def mercury_capsule(col, parent=None, name="mc", tower=True, variant="mr3"):
    """mercury.build's capsule with the model, its root `name` on the heat shield's face, +Z through the nose. Freedom 7
    as flown (`variant` "mr3": the portholes, the bolted hatch, the beryllium shield) or the Atlas flights' ("atlas": the
    window, the explosive hatch, the ablative shield). The parts the clips move keep mercury.build's names:
    `<name>-retropack` (its exits `<name>-retro0..2`), `<name>-tower` (its escape motor's exits `<name>-tower-nozzle0..2`),
    `<name>-shield` (its drop lets the landing bag out, by the model's driver); the rest `<name>-model-<model name>`. The
    deployed chutes are left off (the splash hangs the main's canopy on its own rigging: recovery.model_canopy)."""
    import common
    objs = _mc_load(col)
    _mc_drop(objs, "MR_Root")
    for n in ("MC_Main", "MC_Drogue"):
        _mc_drop(objs, n)
    if not tower:
        _mc_drop(objs, "MC_Tower")
    root = common.empty(name, col, parent)
    mc = objs["MC_Root"]
    mc.parent = root
    mc.matrix_parent_inverse.identity()
    mc.matrix_basis = Matrix.Translation((0, 0, MC_RIM - MC_SHIELD))
    if variant == "atlas":
        for n in MC_ATLAS_HIDE:
            objs[n].hide_render = True
        for n in MC_ATLAS_SHOW:
            objs[n].hide_render = False
        objs["MC_HeatShield"].hide_render = True              # (it still drives the ablative one and the bag)
    for n, o in objs.items():
        o.name = f"{name}-" + MC_ALIAS[n] if n in MC_ALIAS else f"{name}-model-{n}"
    bpy.context.view_layer.update()
    return root


def mercury_redstone(col, parent, name="atlas"):
    """The model's Redstone (MR-3) on `parent` (atlas.py's core empty, at the fin base): its booster, aft section and
    adapter as `<name>-core-model-<model name>`, the A-7's exit `<name>-sustainer` (atlas.engine_exits' flame there)."""
    objs = _mc_load(col)
    _mc_drop(objs, "MC_Root")
    mr = objs["MR_Root"]
    mr.parent = parent
    mr.matrix_parent_inverse.identity()
    mr.matrix_basis = Matrix()
    for n, o in objs.items():                           # (named for atlas_fx.GROUPS' prefixes: the pad's break-up)
        o.name = f"{name}-sustainer" if n == "MR_Exit_A7" else f"{name}-adapter-model" if n == "MR_Adapter" else f"{name}-core-body-{n}"
    bpy.context.view_layer.update()
    return mr


# --- the Mercury-Atlas (the LV-3B as MA-6 flew it, with its capsule adapter) -----------------------------------------

MA_TANK = 4.60                # the model's tank origin: the thrust ring (its booster section drops straight aft from it)
MA_CLAMP = 21.5964            # the capsule's clamp / separation plane (the model's z)
MA_CAPSULE = 21.616 - (MC_RIM - MC_SHIELD)   # our capsule's root (its heat shield's face) on the model's seat
MA_CAPSULE_YAW = math.radians(-101)          # the capsule's clocking on the Atlas (its UNITED STATES at phi 124)
MA_FROST = 1.0                # the materials' `Frost` at full (the model's own scale)
MA_PARTS = {"MA_Tank": "core-body-model", "MA_Sustainer": "sustainer-model", "MA_Vernier_1": "vernier-model0",
            "MA_Vernier_2": "vernier-model1", "MA_Adapter": "adapter-model", "MA_Booster": "boosters-model"}
MA_ANCHORS = {"sustainer": "MA_Exit_Sustainer", "booster0": "MA_Exit_Booster_1", "booster1": "MA_Exit_Booster_2",
              "vernier0": "MA_Exit_Vernier_1", "vernier1": "MA_Exit_Vernier_2"}


def mercury_atlas(name="atlas"):
    """atlas.build's "mercury" kind with the model's LV-3B: its parts flat under our empties (the booster section under
    `-boosters`, so the staging drops it; the rest under `-core`), named for the break-ups' groups (`-core-body-model`,
    `-sustainer-model`, `-vernier-model<k>`, `-adapter-model`, `-boosters-model`). Our meshes hidden (the capsule's
    under `-payload` kept), our engines' chambers (the flames' anchors) moved onto the model's exits. Returns the
    materials' `Frost` sockets, set full."""
    root = bpy.data.objects[name]
    col = root.users_collection[0]
    pay = bpy.data.objects[f"{name}-payload"]
    keep = set(pay.children_recursive)
    for o in root.children_recursive:
        if o.type == "MESH" and o not in keep:
            o.hide_render = True
    with bpy.data.libraries.load(str(MERCURY_ATLAS), link=False) as (src, dst):
        names = [n for n in src.objects if n != "MA_Root"]
        dst.objects = list(names)
    objs = dict(zip(names, dst.objects))
    for o in objs.values():
        col.objects.link(o)
    tank = objs["MA_Tank"]
    tank.parent = None
    tank.matrix_parent_inverse.identity()
    tank.matrix_basis = root.matrix_world @ Matrix.Translation((0, 0, MA_TANK + AA_Z))
    bpy.context.view_layer.update()
    core = bpy.data.objects[f"{name}-core"]
    boosters = bpy.data.objects[f"{name}-boosters"]
    for n, suffix in MA_PARTS.items():                     # flat: each part straight under our empty, where it is
        o = objs[n]
        w = o.matrix_world.copy()
        o.parent = boosters if n == "MA_Booster" else core
        o.matrix_parent_inverse.identity()
        o.matrix_world = w
        o.name = f"{name}-{suffix}"
    bpy.context.view_layer.update()
    for ours, theirs in MA_ANCHORS.items():                # the flames' anchors on the model's exits (exhaust along -Z)
        a = bpy.data.objects[f"{name}-{ours}"]
        a.rotation_mode = "XYZ"
        a.matrix_world = objs[theirs].matrix_world.copy()
    for n, o in objs.items():
        if n.startswith("MA_Exit_"):
            o.name = f"{name}-model-{n}"
    bpy.context.view_layer.update()
    out = []
    for m in {s for o in objs.values() if o.type == "MESH" for s in o.data.materials if s}:
        f = m.node_tree.nodes.get("Frost") if m.node_tree else None
        if f is not None and f.type == "VALUE":
            f.outputs[0].default_value = MA_FROST
            out.append(f.outputs[0])
    return out


# --- the Titan IIIC and its Transtage (3C-9) ---------------------------------------------------------------------------

T3_YAW = TC_YAW               # its solids (its +-X) onto our +-Y, its front (-Y: the star-and-bar) toward the pads' -X
T3_CORE_TOP = 31.095          # Stage II's forward skirt's ring: the Transtage's separation plane (the stacks without it sit there)
T3_SKIRT = 29.354             # Stage II's tank top, the skirt's base
T3_TT_EXIT = 28.57            # the Transtage's engines' exits, 2.5 m down in the skirt: our Transtage's root (its tail)
T3_TT_TOP = 32.994            # its control module's Sta 77 ring: Gemini's adapter seats on it
T3_CONE = 0.92                # the docking cone over that ring
T3_CORE = {"T3_Stage1": ("core", "core-body-model"), "T3_Stage2": ("core", "core-body2-model")}


def _t3_load(col, parent, prefix, frame):
    """Every object of the Titan IIIC appended (`<prefix>T3_...`) and linked, its root under `parent` at `frame`."""
    with bpy.data.libraries.load(str(TITAN3C), link=False) as (src, dst):
        names = [n for n in src.objects if n.startswith("T3_")]
    p = append(TITAN3C, names, prefix)
    for n, o in p.items():
        if n != "T3_Root":
            col.objects.link(o)
    place(p["T3_Root"], col, parent)
    p["T3_Root"].matrix_basis = frame
    bpy.context.view_layer.update()
    return p


def _t3_drop(p, keep):
    for n, o in p.items():
        if n not in keep:
            bpy.data.objects.remove(o, do_unlink=True)


def titan3c(name="atlas"):
    """atlas.build's Titan IIIC (the "titan" kind under a lunar Gemini stack) with the model's core and solids: Stage I and
    Stage II (with the skirt the Transtage nests in) under our `-core`, each solid under its `-boosters-srb<k>` (named as the
    Titan IIIE's, so titan3e_solids and the break-ups find them). Our meshes hidden but the stack's under `-payload` (its
    Transtage is the model's too: `transtage`); our chambers (the flames' anchors) on the model's exits."""
    root = bpy.data.objects[name]
    col = root.users_collection[0]
    keep = set(bpy.data.objects[f"{name}-payload"].children_recursive)
    for o in root.children_recursive:
        if o.type == "MESH" and o not in keep:
            o.hide_render = True
    p = _t3_load(col, root, f"{name}-model-", Matrix.Rotation(T3_YAW, 4, "Z"))
    moves = [(p[n], bpy.data.objects[f"{name}-{holder}"], f"{name}-{new}") for n, (holder, new) in T3_CORE.items()]
    for k in (1, 2):
        y = p[f"T3_SRM_{k}"].matrix_world.translation.y
        j = next(j for j in range(2) if (bpy.data.objects[f"{name}-boosters-srb{j}"].matrix_world.translation.y > 0) == (y > 0))
        moves.append((p[f"T3_SRM_{k}"], bpy.data.objects[f"{name}-boosters-srb{j}"], f"{name}-boosters-model{j}"))
        bpy.data.objects[f"{name}-booster{j}"].matrix_world = p[f"T3_Exit_SRM_{k}"].matrix_world.copy()
    e1, e2 = p["T3_Exit_S1_1"].matrix_world, p["T3_Exit_S1_2"].matrix_world
    bpy.data.objects[f"{name}-sustainer"].matrix_world = Matrix.Translation((e1.translation + e2.translation) / 2) @ \
        e1.to_quaternion().to_matrix().to_4x4()
    worlds = [(o, parent, new, o.matrix_world.copy()) for o, parent, new in moves]
    for o, parent, new, mw in worlds:
        o.parent = parent
        o.matrix_parent_inverse.identity()
        o.matrix_world = mw
        o.name = new
    _t3_drop(p, {"T3_Stage1", "T3_Stage2", "T3_SRM_1", "T3_SRM_2"})
    bpy.context.view_layer.update()
    return root


def transtage(col, parent=None, name="tt", cone=False):
    """lunar_gemini.transtage with the model's Transtage: its root (`<name>`) at its engines' exits, the stage up to its
    Sta 77 ring T3_TT_TOP - T3_TT_EXIT above (Gemini's seat); `-engine0/1` its exits (the flames' anchors, burning along
    -Z), the docking cone (`-cone`) shown with `cone`. Its gimbals keep their own hierarchy."""
    root = bpy.data.objects.new(name, None)
    col.objects.link(root)
    root.parent = parent
    bpy.context.view_layer.update()
    p = _t3_load(col, root, f"{name}-model-", Matrix.Rotation(T3_YAW, 4, "Z") @ Matrix.Translation((0, 0, -T3_TT_EXIT)))
    tt = p["T3_Transtage"]
    mw = tt.matrix_world.copy()
    tt.parent = root
    tt.matrix_parent_inverse.identity()
    tt.matrix_world = mw
    for k in (1, 2):                                       # (engine 0 on our +X once turned, as ours)
        e = p[f"T3_Exit_TT_{k}"]
        e.name = f"{name}-engine{0 if e.matrix_world.translation.x > 0 else 1}"
    p["T3_DockingCone"].name = f"{name}-cone"
    p["T3_DockingCone"].hide_render = not cone
    _t3_drop(p, {"T3_Transtage", "T3_TT_Gimbal_1", "T3_TT_Gimbal_2", "T3_TT_Engine_1", "T3_TT_Engine_2", "T3_TT_Control",
                 "T3_DockingCone", "T3_Exit_TT_1", "T3_Exit_TT_2"} | {n for n in p if n.startswith("T3_Exit_ACS")})
    bpy.context.view_layer.update()
    return root


# --- the Saturn V (SA-506, Apollo 11's, to its SLA) -------------------------------------------------------------------

S5_YAW = math.radians(90)     # its position II (the tower's side, +Y) onto LC-39's tower (our -X)
S5_SEAT = 94.222              # the SLA panels' top ring: the service module's aft face (station 3594.6)
S5_SLA = 85.690               # the SLA's fixed ring's base, on the IU
S5_IU = 84.776                # the IU's base, on the S-IVB
S5_PARTS = {"SV_SIC": ("s1", "s1-body"), "SV_Interstage": ("s2", "s2-aft"), "SV_SII": ("s2", "s2-body"),
            "SV_SIVB": ("s4", "s4-body"), "SV_IU": ("s4", "iu"), "SV_SLA": ("sla", "sla")}


def saturn5(name="sat5"):
    """saturn5.build's stages with the model's: the S-IC under our `-s1`, the S-II (with the S-IVB's aft cone, which stays
    on it) and the S-IC/S-II ring under `-s2`, the S-IVB and the IU under `-s4`, the SLA's fixed ring under `-sla` and each
    panel under our `-sla-panel<k>` (moved onto the panel's hinge line, its azimuth in the property `az`). Every mesh named
    `<name>-<group>-model-...` for the break-ups' groups. Our meshes hidden but the CSM's, the tower's and the LM's; our
    chambers (the flames' anchors) on the model's exits, each on the nearest."""
    root = bpy.data.objects[name]
    col = root.users_collection[0]
    keep = set()
    for k in ("csm", "les", "lm"):
        o = bpy.data.objects.get(f"{name}-{k}")
        if o:
            keep |= {o} | set(o.children_recursive)
    for o in root.children_recursive:
        if o.type == "MESH" and o not in keep:
            o.hide_render = True
    with bpy.data.libraries.load(str(SATURN5), link=False) as (src, dst):
        names = [n for n in src.objects if n.startswith("SV_")]
    p = append(SATURN5, names, f"{name}-model-")
    for n, o in p.items():
        if n != "SV_Root":
            col.objects.link(o)
    place(p["SV_Root"], col, root, yaw=S5_YAW)
    bpy.context.view_layer.update()
    exits = {n: o.matrix_world.copy() for n, o in p.items() if n.startswith("SV_Exit_")}

    def nearest(ours, prefix):
        o = bpy.data.objects[ours]
        w = o.matrix_world.translation
        best = min((n for n in exits if n.startswith(prefix)), key=lambda n: (exits[n].translation - w).xy.length)
        o.matrix_world = exits[best]
    for k in range(5):
        nearest(f"{name}-f1-{k}", "SV_Exit_F1_")
        nearest(f"{name}-j2-{k}", "SV_Exit_SII_J2_")
    nearest(f"{name}-s4-j2", "SV_Exit_SIVB_J2")
    moves = []
    for n, (holder, group) in S5_PARTS.items():
        moves.append((p[n], bpy.data.objects[f"{name}-{holder}"], group))
    for n, o in p.items():
        if n.startswith("SV_SLA_Panel_"):
            c = o.matrix_world.translation.copy()
            az = math.atan2(c.y, c.x)
            k = min(range(4), key=lambda j: abs(math.remainder(az - (j * math.pi / 2 + math.pi / 4), 2 * math.pi)))
            pnl = bpy.data.objects[f"{name}-sla-panel{k}"]
            pnl.matrix_world = Matrix.Translation(c)
            pnl["az"] = az
            moves.append((o, pnl, "sla"))
    bpy.context.view_layer.update()
    worlds = [(o, parent, group, o.matrix_world.copy()) for o, parent, group in moves]
    for o, parent, group, mw in worlds:
        o.parent = parent
        o.matrix_parent_inverse.identity()
        o.matrix_world = mw
    for o, parent, group, mw in worlds:
        for m in [o] + list(o.children_recursive):
            if m.type == "MESH" and m.name.startswith(f"{name}-model-"):
                m.name = f"{name}-{group}-model-{m.name[len(name) + 7:]}"
    bpy.data.objects.remove(p["SV_Root"], do_unlink=True)
    bpy.context.view_layer.update()
    return root


# --- the Soyuz 7K-OK and its 11A511 (Soyuz 4 and 5, January 1969) ------------------------------------------------------

SZ_SHIP = 36.39               # the ship's datum in the model's frame: the service module's aft frame on the adapter
SZ_DM = 2.24                  # the descent module's origin (its heat shield's centre, 38.63) above the ship's datum
SZ_OM = 2.17                  # the orbital module's base (40.80) above the descent module's origin
SZ_NOSE = 2.84                # the docking face (the probe's base, the drogue's rim: 43.64) above the orbital module's base
SZ_YAW = math.radians(-45)    # the orbital module's side hatch (the model's azimuth -45) onto our -Y, where the clips put it
SZ_YAW_SB = math.radians(135) # the second ship ("sb"): its hatch on +Y, on the first's side once turned nose to nose
SZ_SM_PARTS = (["SZ_SM", "SZ_SM_Igla", "SZ_Exit_SM_Main"] + [f"SZ_Wing_{s}{k}" for s in "RL" for k in range(1, 5)])
SZ_DM_PARTS = ["SZ_DM", "SZ_DM_HeatShield", "SZ_DM_ChuteLid", "SZ_DM_ChutePack"]
SZ_OM_PARTS = ["SZ_OM", "SZ_OM_Hatch", "SZ_OM_IglaMast", "SZ_OM_DockAntenna", "SZ_OM_Probe", "SZ_OM_ProbeRod", "SZ_OM_Drogue"]
SZ_ANTENNAS = ["SZ_SM_Igla", "SZ_OM_IglaMast", "SZ_OM_DockAntenna"]
SZ_BLOCKI = (["SZ_BlockI", "SZ_Adapter"] + [f"SZ_BlockI_Vernier_{k}" for k in range(1, 5)]
             + [f"SZ_BlockI_Tail_{k}" for k in range(1, 4)])
SZ_HALVES = {"a": ["SZ_Fairing_1", "SZ_GridFin_2", "SZ_GridFin_3"], "b": ["SZ_Fairing_2", "SZ_GridFin_1", "SZ_GridFin_4"]}


def _sz_follow(o, pivot):
    """`o`'s hinge (axis-angle W, `travel_deg` its open angle) as open as `pivot` (our panel's: its Y 90 deg folded, 0 open)."""
    d = o.driver_add("rotation_axis_angle", 0).driver
    d.type = "SCRIPTED"
    v = d.variables.new()
    v.name = "r"
    v.type = "SINGLE_PROP"
    v.targets[0].id = pivot
    v.targets[0].data_path = "rotation_euler[1]"
    d.expression = f"{math.radians(o['travel_deg']):.6f}*max(0.0,min(1.0,1.0-abs(r)/1.5707963))"


def soyuz7k(root, dm, sm, om, name="soyuz"):
    """soyuz.build's 7K-OK (`root`, `dm`, `sm`, `om` its empties) with the model's parts (`<name>-sz-SZ_...`): our meshes
    removed (the `-engine` object kept, empty, on the model's main engine's exit, where the retro clips' flame starts), `dm`
    and `om` moved onto the model's modules, each module under ours, turned SZ_YAW (SZ_YAW_SB for "sb"). The wings and the
    antennas open as our panels' pivots (`-panel1`, `-panel-1`) unfold, through drivers; "sb", the passive ship as in
    soyuz_hq, shows the drogue, not the probe (the model's drogue seated on the nose: its own file leaves it at the origin).
    `<name>-om-hatchpt`: the side hatch's opening, under `om` (soyuz7k_hatch opens the hatch)."""
    import common
    col = root.users_collection[0]
    engine = bpy.data.objects[f"{name}-engine"]
    for o in list(root.children_recursive):
        if o.type == "MESH" and o is not engine:
            bpy.data.objects.remove(o, do_unlink=True)
    engine.data = bpy.data.meshes.new(f"{name}-engine-none")
    dm.location = (0, 0, SZ_DM)
    om.location = (0, 0, SZ_OM)
    yaw = SZ_YAW_SB if name == "sb" else SZ_YAW
    p = append(SOYUZ7K, SZ_SM_PARTS + SZ_DM_PARTS + SZ_OM_PARTS, f"{name}-sz-")
    tops = {"SZ_SM": sm, "SZ_DM": dm, "SZ_OM": om}
    orphans = {p[k].parent for k in tops if p[k].parent is not None}
    for k, o in p.items():
        if k in tops:
            place(o, col, tops[k], yaw=yaw)
        else:
            col.objects.link(o)
    for r in orphans:                                    # (the model's ship root, in no scene)
        if not r.users_collection:
            bpy.data.objects.remove(r)
    dr = p["SZ_OM_Drogue"]
    dr.matrix_parent_inverse.identity()
    dr.matrix_basis = Matrix.Translation((0, 0, SZ_NOSE))
    passive = name == "sb"
    dr.hide_render = not passive
    p["SZ_OM_Probe"].hide_render = p["SZ_OM_ProbeRod"].hide_render = passive
    for side, s in ((1, "R"), (-1, "L")):
        for k in range(1, 5):
            _sz_follow(p[f"SZ_Wing_{s}{k}"], bpy.data.objects[f"{name}-panel{side}"])
    for n in SZ_ANTENNAS:
        _sz_follow(p[n], bpy.data.objects[f"{name}-panel1"])
    bpy.context.view_layer.update()
    engine.matrix_world = p["SZ_Exit_SM_Main"].matrix_world.copy()
    h = p["SZ_OM_Hatch"]
    c = sum((h.matrix_world @ Vector(b) for b in h.bound_box), Vector()) / 8
    common.empty(f"{name}-om-hatchpt", col, om, tuple(om.matrix_world.inverted() @ c))


def soyuz7k_hatch(name="soyuz", u=1.0):
    """The model's orbital-module side hatch `u` open (0 shut, 1 its full 100 degrees outward); nothing on ours."""
    o = bpy.data.objects.get(f"{name}-sz-SZ_OM_Hatch")
    if o is not None:
        o.rotation_axis_angle[0] = math.radians(o["travel_deg"]) * u
    o = bpy.data.objects.get(f"{name}-lok-LOK_OM_Hatch")         # (the user's LOK: its own side hatch)
    if o is not None:
        o.rotation_axis_angle[0] = math.radians(o.get("travel_deg", o.get("open_deg", 90.0))) * u


def soyuz_upper(name, yaw):
    """r7.py's "soyuz" upper with the model's (on the Molniya model's core, the same launcher): our Block I (`-blocke`), fairing
    halves (`-lfairing-a/-b`) and tower (`-sas`) hidden, the model's under them (`<name>-sz-SZ_...`): the Block I with its
    verniers, aft segments and adapter under `-blocke`, each fairing half with its grid fins under ours, the escape tower under
    `-sas`. The Block I's chamber (the flames' parent) on its exits, as molniya_upper's. Returns the ship's height over
    `-blocke`."""
    be = bpy.data.objects[f"{name}-blocke"]
    z0 = be.location.z
    pre = f"{name}-sz-"
    _mo_hide(be)
    ch = bpy.data.objects[f"{name}-blocke-chamber"]
    ch.location = (0, 0, MO_BLOCKI_EXIT - z0)
    ch["lw_exits"] = [(MO_BLOCKI_XY * dx, MO_BLOCKI_XY * dy) for dx, dy in ((1, 1), (-1, 1), (-1, -1), (1, -1))]
    ch["lw_nozzle_r"] = MO_BLOCKI_NOZZLE_R
    _mo_put(SZ_BLOCKI, _mo_holder(be, z0, yaw, f"{name}-blocke-sz"), pre, SOYUZ7K)
    for half, parts in SZ_HALVES.items():
        h = bpy.data.objects[f"{name}-lfairing-{half}"]
        h.hide_render = True
        _mo_put(parts, _mo_holder(h, z0 + h.location.z, yaw, f"{name}-lfairing-{half}-sz"), pre, SOYUZ7K)
    sas = bpy.data.objects[f"{name}-sas"]
    _mo_hide(sas)
    _mo_put(["SZ_Tower"], _mo_holder(sas, z0 + sas.location.z, yaw, f"{name}-sas-sz"), pre, SOYUZ7K)
    return SZ_SHIP - z0


def soyuz_blocki(root):
    """lk_space.blocki's Block I (`root`: its top at the origin, the craft 0.3 m above) with the model's: ours hidden, the
    model's Block I with its verniers, aft segments and adapter under it (the adapter's top, SZ_SHIP, 0.3 m above the
    origin), `blocki-chamber` (the flame's parent) on the four chambers' exit plane."""
    _mo_hide(root)
    z = SZ_SHIP - 0.3
    _mo_put(SZ_BLOCKI, _mo_holder(root, z, 0.0, "blocki-sz"), "blocki-sz-", SOYUZ7K)
    bpy.data.objects["blocki-chamber"].location = (0, 0, MO_BLOCKI_EXIT - z)


# --- Luna 3 (the E-2A) on Luna 2's Block E -------------------------------------------------------------------------------

L3_SEAT = 2.705             # the probe's origin, its joint ring on the adapter, above the Block E's base (Luna 2's frame)
L3_MID = 2.93               # its body's middle (2.163 to 3.70): our E-2A's root, where the clips hold it
L3_WHIPS = [f"L3_Whip_{k}" for k in range(1, 5)]
L3_LEAVES = ["L3_Leaf_1", "L3_Leaf_2"]
L3_RIBBONS = ["L3_RibbonRig_1", "L3_RibbonRig_2"]
L3_PROBE = (["L3_Probe", "L3_Louvres", *L3_WHIPS, *L3_LEAVES, *L3_RIBBONS, "L3_Ribbon_1", "L3_Ribbon_2"]
            + [f"L3_Jet_{k}" for k in range(1, 9)])


def luna3_probe(col, parent, prefix):
    """The model's E-2A under `parent` (its origin the body's middle, +Z the camera's end), as flown: the whips out, the
    tapes paid out, the porthole's leaves shut (`luna3_set`)."""
    p = append(LUNA3, L3_PROBE, prefix)
    place(p["L3_Probe"], col, parent, (0, 0, L3_SEAT - L3_MID))
    for n in L3_PROBE[1:]:
        col.objects.link(p[n])
    luna3_set(prefix, 1.0, 1.0, 0.0)
    return p


def luna3_set(prefix, whips=None, ribbons=None, leaves=None, frame=None):
    """The E-2A's whips out by `whips` (0 gathered over the top, under the fairing; 1 out), its tapes by `ribbons` (0 coiled,
    1 paid out) and its porthole's leaves by `leaves` (0 shut, 1 open), keyed at `frame` if given; None leaves them."""
    for names, u in ((L3_WHIPS, whips), (L3_LEAVES, leaves)):
        if u is None:
            continue
        for n in names:
            o = bpy.data.objects[f"{prefix}{n}"]
            o.rotation_axis_angle[0] = math.radians(o["stow_deg"]) * (1.0 - u)
            if frame is not None:
                o.keyframe_insert("rotation_axis_angle", index=0, frame=frame)
    if ribbons is not None:
        for n in L3_RIBBONS:
            rig = bpy.data.objects[f"{prefix}{n}"]
            rig["deploy"] = ribbons
            if frame is not None:
                rig.keyframe_insert('["deploy"]', frame=frame)


def _l3_cut_basket(o):
    """Luna 2's sphere basket out of the Block E (Luna-3's PAYLOAD_INTERFACE `basket_cut`, its 3600 faces, nothing else):
    a cylinder, eight spokes and the well's rim, in the Block E's own frame (Luna 2's)."""
    import bmesh
    from mathutils.geometry import intersect_point_line

    def inside(c):
        r = c.xy.length
        if r <= 0.48 and 1.705 <= c.z <= 2.54:
            return True
        if abs(r - 0.625) ** 2 + (c.z - 2.062) ** 2 <= 0.022 ** 2:
            return True
        for k in range(8):
            a = math.radians(22.5 + 45 * k)
            d = Vector((math.cos(a), math.sin(a), 0))
            p0, p1 = d * 0.45 + Vector((0, 0, 2.50)), d * 0.61 + Vector((0, 0, 2.074))
            q, u = intersect_point_line(c, p0, p1)
            q = p0 if u < 0 else (p1 if u > 1 else q)
            if (c - q).length <= 0.022:
                return True
        return False
    o.data = o.data.copy()
    bm = bmesh.new()
    bm.from_mesh(o.data)
    gone = [f for f in bm.faces if inside(f.calc_center_median())]
    bmesh.ops.delete(bm, geom=gone, context="FACES")
    bm.to_mesh(o.data)
    bm.free()
    return len(gone)


# --- Pioneer 6 on the Delta E's third stage --------------------------------------------------------------------------------

P6_Z = 23.23                # the model's root: the Delta G's payload interface (DE_Z_TOP), in delta.py's stage 2 frame
P6_STAGE = 0.70             # the X-258's origin above it (it lifts off the table along Z)
P6_SEP = 1.737              # the probe's origin, its separation plane on the attach fitting, above the root
P6_BOOMS = ["P6_Boom_Mag", "P6_Boom_Damper", "P6_Boom_Nozzle"]
P6_ANTENNA = ["P6_Stanford", "P6_StanfordUpper"]
P6_LET_GO = 40.0            # the Stanford antenna lets go after this much of the booms' travel (degrees; the model's poses)
P6_PROBE = ["P6_Probe", *P6_BOOMS, *P6_ANTENNA, "P6_OrientationNozzleExit"]
P6_TABLE = ["P6_SpinBase", "P6_SpinTable", *[f"P6_Petal_{k}" for k in range(1, 5)], "P6_VBand_1", "P6_VBand_2",
            *[f"P6_SpinRocketExit_{k}" for k in range(1, 9)]]


def pioneer6_stack(name="delta"):
    """delta.build's "delta-e" kind with the model's third stage: our X-258, its table and chamber hidden; the spin base and
    table (petals, V-band halves, spin rockets) under a holder `-stage2-p6` on stage 2 (named `<name>-stage2-p6-P6_...`,
    so they go with stage 2), the X-258 with its fitting under our `-stage3`, which moves onto its origin
    (`<name>-stage3-p6-P6_ThirdStage`); the chamber (the flame's parent) on its exit, the payload empty on the probe's
    separation plane."""
    import common
    s2 = bpy.data.objects[f"{name}-stage2"]
    s3 = bpy.data.objects[f"{name}-stage3"]
    col = s2.users_collection[0]
    for n in ("stage3-body", "stage3-chamber", "stage2-table"):
        bpy.data.objects[f"{name}-{n}"].hide_render = True
    holder = common.empty(f"{name}-stage2-p6", col, s2, (0, 0, P6_Z))
    p = append(PIONEER6, P6_TABLE + ["P6_ThirdStage", "P6_X258_Exit"], f"{name}-stage2-p6-")
    orphans = {p[k].parent for k in ("P6_SpinBase", "P6_SpinTable", "P6_ThirdStage") if p[k].parent is not None}
    for k in ("P6_SpinBase", "P6_SpinTable"):
        m = p[k].matrix_basis.copy()
        col.objects.link(p[k])
        p[k].parent = holder
        p[k].matrix_parent_inverse.identity()
        p[k].matrix_basis = m
    for k, o in p.items():
        if k not in ("P6_SpinBase", "P6_SpinTable", "P6_ThirdStage"):
            col.objects.link(o)
    s3.location = (0, 0, P6_Z + P6_STAGE)
    place(p["P6_ThirdStage"], col, s3)
    p["P6_ThirdStage"].name = f"{name}-stage3-p6-P6_ThirdStage"
    for r in orphans:
        if not r.users_collection:
            bpy.data.objects.remove(r)
    bpy.context.view_layer.update()
    bpy.data.objects[f"{name}-stage3-chamber"].matrix_world = p["P6_X258_Exit"].matrix_world.copy()
    bpy.data.objects[f"{name}-payload"].location = (0, 0, P6_SEP - P6_STAGE)


def pioneer6_probe(col, parent, prefix):
    """The model's probe under `parent` (its origin the separation plane, +Z the spin axis), booms and antenna stowed."""
    p = append(PIONEER6, P6_PROBE, prefix)
    place(p["P6_Probe"], col, parent)
    for n in P6_PROBE[1:]:
        col.objects.link(p[n])
    pioneer6_set(prefix, 0.0)
    return p


def pioneer6_set(prefix, u, frame=None):
    """The booms out by `u` (0 stowed along the drum, 1 out), the Stanford antenna letting go once they have swung
    P6_LET_GO degrees; keyed at `frame` if given."""
    travel = bpy.data.objects[f"{prefix}{P6_BOOMS[0]}"]["stow_deg"]
    ua = max(0.0, min(1.0, (u * travel - P6_LET_GO) / (travel - P6_LET_GO)))
    for names, v in ((P6_BOOMS, u), (P6_ANTENNA, ua)):
        for n in names:
            o = bpy.data.objects[f"{prefix}{n}"]
            o.rotation_axis_angle[0] = math.radians(o["stow_deg"]) * (1.0 - v)
            if frame is not None:
                o.keyframe_insert("rotation_axis_angle", index=0, frame=frame)


# --- Mariner 5 ---------------------------------------------------------------------------------------------------------------

M5_SEP = 0.2134             # the spacecraft's separation plane above the Agena's forward face (the model's M5_Root)
M5_SHROUD = 0.1206          # its shroud's origin (its joint) above that face
M5_PANELS = ["M5_Panel_I", "M5_Panel_III", "M5_Panel_V", "M5_Panel_VII"]
M5_SHADE_OUT = 0.75         # the sunshade fully out at this much of the panels' travel (the model's poses)
M5_JETS = [f"M5_Jet_{b}_{k}" for b in ("I", "V") for k in ("ZN", "ZP", "TN", "TP")] + \
          [f"M5_Jet_{b}_{k}" for b in ("III", "VII") for k in ("ZN", "ZP")]


def mariner5(col, parent=None, name="m4"):
    """mariner4.build's "mariner-5" kind with the model: `<name>` the spacecraft at its separation plane (its parts under
    it, `<name>-model-M5_...`); on the Agena (`parent`: atlas.build's `-payload`) its adapter with the V-band too, on the
    Agena's forward face, staying there. Folded (mariner5_set)."""
    import common
    parts = ["M5_Bus", "M5_Exit_Midcourse", "M5_HGA", "M5_Sunshade", *M5_PANELS, *M5_JETS]
    adapter = parent is not None and bpy.data.objects.get(f"{name}-model-M5_Adapter") is None
    names = parts + (["M5_Adapter", "M5_VBand_A", "M5_VBand_B"] if adapter else [])
    p = append(MARINER5, names, f"{name}-model-")
    for o in p.values():
        col.objects.link(o)
    for n in ("M5_Spacecraft", "M5_Root"):          # (dragged in as parents, unlinked)
        o = bpy.data.objects.get(n)
        if o is not None and not o.users_collection:
            bpy.data.objects.remove(o)
    face = 0.0 if parent is None else AA_PAYLOAD + AA_Z - parent.location.z
    root = common.empty(name, col, parent, (0, 0, face + (M5_SEP if parent is not None else 0.0)))
    for n in parts:
        o = p[n]
        if o.parent is None:
            o.parent = root
            o.matrix_parent_inverse.identity()
    if adapter:
        ad = p["M5_Adapter"]
        ad.parent = parent
        ad.matrix_parent_inverse.identity()
        ad.location = (0, 0, face)
    mariner5_set(0.0, name)
    return root


def mariner5_shroud(name="atlas", prefix="m4"):
    """The Atlas-Agena's shroud swapped for Mariner 5's own (one piece, thrown forward): the Agena model's removed, our
    halves hidden, Mariner 5's as `<name>-shroud-model` on the Agena, with the adapter under it on the Agena's forward face
    (`<prefix>-model-M5_Adapter`: the ascent has no payload)."""
    o = bpy.data.objects.get(f"{name}-shroud-model")
    if o is not None:
        bpy.data.objects.remove(o, do_unlink=True)
    for half in ("a", "b"):
        h = bpy.data.objects.get(f"{name}-shroud-{half}")
        if h is not None:
            h.hide_render = True
    ag = bpy.data.objects[f"{name}-agena"]
    adapter = bpy.data.objects.get(f"{prefix}-model-M5_Adapter") is None
    p = append(MARINER5, ["M5_Shroud"] + (["M5_Adapter", "M5_VBand_A", "M5_VBand_B"] if adapter else []), f"{prefix}-model-")
    r = bpy.data.objects.get("M5_Root")
    if r is not None and not r.users_collection:
        bpy.data.objects.remove(r)
    place(p["M5_Shroud"], ag.users_collection[0], ag, (0, 0, AA_PAYLOAD + AA_Z + M5_SHROUD))
    if adapter:
        for n in ("M5_VBand_A", "M5_VBand_B"):
            ag.users_collection[0].objects.link(p[n])
        place(p["M5_Adapter"], ag.users_collection[0], ag, (0, 0, AA_PAYLOAD + AA_Z))
    p["M5_Shroud"].name = f"{name}-shroud-model"


def mariner5_set(u, name="m4", frame=None):
    """The panels from folded (0) to out (1), the sunshade out by three-quarters of their travel (its `fold`, which drives
    its shape keys); keyed at `frame`."""
    for n in M5_PANELS:
        o = bpy.data.objects[f"{name}-model-{n}"]
        o.rotation_axis_angle[0] = math.radians(o["stow_deg"]) * (1.0 - u)
        if frame is not None:
            o.keyframe_insert("rotation_axis_angle", index=0, frame=frame)
    sh = bpy.data.objects[f"{name}-model-M5_Sunshade"]
    sh["fold"] = 1.0 - min(1.0, u / M5_SHADE_OUT)
    if frame is not None:
        sh.keyframe_insert('["fold"]', frame=frame)


# --- Pioneer Venus Orbiter ---------------------------------------------------------------------------------------------------

PVO_SEP = 29.6697           # the separation plane (the model's z 0) in the Atlas-Centaur model's frame (its PAYLOAD_INTERFACE)
PVO_HINGE_Z = -1.571        # the D-1A halves' hinge plane below it (on the base ring's top; r 1.559 as Mariner 10's)
PVO_LAUNCH_HW = ["PVO_BaseRing", "PVO_EquipmentCone", "PVO_AttachFitting", "PVO_FairingHalf_1", "PVO_FairingHalf_2"]
PVO_SEQUENCE = [("PVO_Whip_1", 0.00, 0.08), ("PVO_Whip_2", 0.00, 0.08),     # the model's poses.SEQUENCE: the whips
                ("PVO_Boom_2", 0.10, 0.40), ("PVO_Boom_3", 0.15, 0.45),     # spring out, the boom's outer hinges unfold,
                ("PVO_Boom_1", 0.50, 1.00)]                                 # then it swings round its root


def pvo(col, parent=None, name="pv"):
    """pioneer_venus.build's orbiter with the model: `<name>` at the separation plane, the spacecraft (`PVO_Root`: the drum,
    the despun mast and dish, the boom, the whips) under it, stowed (pvo_set(0)), objects `<name>-model-PVO_...`. On the
    Centaur (`parent`: atlas.build's `-payload`) turned with the Atlas-Centaur model (AC_YAW), its separation plane on the
    model's; the launch hardware comes with pvo_shroud."""
    import common
    with bpy.data.libraries.load(str(PVO), link=False) as (src, dst):
        dst.objects = [n for n in src.objects if n not in PVO_LAUNCH_HW and n != "PVO_Launch"]
    objs = {o.name: o for o in dst.objects}
    for o in objs.values():
        col.objects.link(o)
    if parent is None:
        root = common.empty(name, col, None)
    else:
        root = common.empty(name, col, parent, (0, 0, PVO_SEP + AC_Z - parent.location.z))
        root.rotation_euler = (0, 0, AC_YAW)
    r = objs["PVO_Root"]
    r.parent = root
    r.matrix_parent_inverse.identity()
    r.location = (0, 0, 0)
    for n, o in objs.items():
        o.name = f"{name}-model-{n}"
    pvo_set(0.0, name)
    return root


def pvo_shroud(name="atlas"):
    """ranger_space's PAYLOAD `shroud` for the Pioneer Venus Orbiter: the Atlas-Centaur model's fairing (Surveyor's) swapped
    for the model's own launch hardware: the base ring on the Centaur's fairing seat, the equipment cone, the attach fitting
    (all staying on the Centaur), the two D-1A halves (`<name>-shroud-a-model`/`-b-model`, hinged at their feet: `pin_z`,
    in the Centaur's frame), under a holder at the separation plane, turned with the Centaur (AC_YAW)."""
    import common
    ag = bpy.data.objects[f"{name}-agena"]
    col = ag.users_collection[0]
    old = bpy.data.objects.get(f"{name}-shroud-holder-model")
    if old is not None:
        for o in [old] + list(old.children_recursive):
            bpy.data.objects.remove(o, do_unlink=True)
    p = append(PVO, PVO_LAUNCH_HW, f"{name}-pvo-")
    for o in [o for o in bpy.data.objects if o.name.startswith("PVO_") and not o.users_collection]:
        bpy.data.objects.remove(o)
    holder = common.empty(f"{name}-shroud-holder-model", col, ag, (0, 0, PVO_SEP + AC_Z))
    holder.rotation_euler = (0, 0, AC_YAW)
    for n in p:
        o = p[n]
        m = o.matrix_basis.copy()
        col.objects.link(o)
        o.parent = holder
        o.matrix_parent_inverse.identity()
        o.matrix_basis = m
    for n, half in (("PVO_FairingHalf_1", "a"), ("PVO_FairingHalf_2", "b")):
        p[n].name = f"{name}-shroud-{half}-model"
        p[n]["pin_z"] = PVO_SEP + AC_Z + PVO_HINGE_Z


def pvo_set(u, name="pv", frame=None):
    """The whips and the boom from stowed (0) to deployed (1) in the model's order; keyed at `frame`."""
    for n, t0, t1 in PVO_SEQUENCE:
        o = bpy.data.objects[f"{name}-model-{n}"]
        x = min(1.0, max(0.0, (u - t0) / (t1 - t0)))
        o.rotation_axis_angle[0] = math.radians(o["stow_deg"]) * (1.0 - x * x * (3 - 2 * x))
        if frame is not None:
            o.keyframe_insert("rotation_axis_angle", index=0, frame=frame)


# --- Venera 15 (the 4V-2) ----------------------------------------------------------------------------------------------------

V15_SEP_UP = 0.10           # the separation plane (the model's z 0) above the Block D's spacecraft ring (its adapter's height)
V15_PHASES = [(["V15_Panel_R1", "V15_Panel_L1"], 0.00, 0.20), (["V15_Panel_R2", "V15_Panel_L2"], 0.16, 0.36),   # the model's
              (["V15_Reflector_R", "V15_Reflector_L"], 0.36, 0.60), (["V15_Arm_R", "V15_Arm_L"], 0.60, 0.82),     # poses.PHASES
              (["V15_LGA_1", "V15_LGA_2"], 0.80, 0.90), (["V15_HGA"], 0.86, 1.00)]


def venera15(col, parent=None, name="vn"):
    """venera.build's 4V-2 with the model: `<name>` at the separation plane, the spacecraft (`V15_Root`) under it, stowed
    (venera15_set(0)), objects `<name>-model-V15_...`. On the Block D (`parent`: proton.build's `-payload`, its spacecraft
    ring) turned with the Proton-K model (PK_YAW), the adapter (`V15_AdapterRoot`) under `parent`, staying there."""
    import common
    with bpy.data.libraries.load(str(VENERA15), link=False) as (src, dst):
        dst.objects = list(src.objects)
    objs = {o.name: o for o in dst.objects}
    if parent is None:
        for n in ("V15_AdapterRoot", "V15_Adapter"):
            bpy.data.objects.remove(objs.pop(n), do_unlink=True)
    for o in objs.values():
        col.objects.link(o)
    root = common.empty(name, col, parent, (0, 0, V15_SEP_UP if parent is not None else 0.0))
    if parent is not None:
        root.rotation_euler = (0, 0, PK_YAW)
        ad = objs["V15_AdapterRoot"]
        ad.parent = parent
        ad.matrix_parent_inverse.identity()
        ad.location = (0, 0, 0)
        ad.rotation_euler = (0, 0, PK_YAW)
    r = objs["V15_Root"]
    r.parent = root
    r.matrix_parent_inverse.identity()
    r.location = (0, 0, 0)
    for n, o in objs.items():
        o.name = f"{name}-model-{n}"
    venera15_set(0.0, name)
    return root


def venera15_set(u, name="vn", frame=None):
    """From stowed (0) to deployed (1) in the model's order: the panels unfold, the reflector's wings rise, the frames
    swing out, the low-gain booms rise, the dish swings out to its working position; keyed at `frame`."""
    for names, t0, t1 in V15_PHASES:
        x = min(1.0, max(0.0, (u - t0) / (t1 - t0)))
        for n in names:
            o = bpy.data.objects[f"{name}-model-{n}"]
            o.rotation_axis_angle[0] = math.radians(o["stow_deg"]) * (1.0 - x * x * (3 - 2 * x))
            if frame is not None:
                o.keyframe_insert("rotation_axis_angle", index=0, frame=frame)


# --- the Apollo CSM ----------------------------------------------------------------------------------------------------------

AP_SEAT = 94.224            # the model's datum (the SM's aft face) in the Saturn V model's frame (its AP_Root)
AP_CM_BASE = 98.27          # the command module's heat shield's lowest point (the SM's top, for the stations)
AP_CM_ORIGIN = 98.339       # its origin
AP_APEX = 101.437           # the docking ring's top (the CM's apex, the probe's foot)
AP_LES_TOP = 110.638        # the escape motor's nose cone's tip
AP_GROUPS = (("AP_SM", "sm"), ("AP_CM", "cm"), ("AP_LES", "les"))


def _ap_objects():
    with bpy.data.libraries.load(str(APOLLO_CSM), link=False) as (src, dst):
        dst.objects = [n for n in src.objects if n.startswith("AP_")]
    return {o.name: o for o in dst.objects}


def apollo_csm(name="sat5"):
    """saturn5.build's CSM with the model: the service module (its quads, radiators, SPS and high-gain antenna) under our
    `-sm`, the command module (hatch, apex cover, probe, the return hardware, saved hidden) under `-cm`, the escape tower
    with its boost protective cover and canards under `-les`, each `<name>-<group>-model-AP_...`, so the clips' jettisons
    and break-ups take them along. The model turned with the Saturn V's (S5_YAW), on its seat; our meshes hidden; the
    SPS's anchor (`-sps`, the flame's) on the model's exit. The high-gain antenna stowed (apollo_hga for the free CSM)."""
    root = bpy.data.objects[name]
    col = root.users_collection[0]
    csm = bpy.data.objects[f"{name}-csm"]
    for o in [csm] + list(csm.children_recursive):
        if o.type == "MESH":
            o.hide_render = True
    objs = _ap_objects()
    ap = objs["AP_Root"]
    seat = ap.location.z
    for n, o in objs.items():
        if n != "AP_Root":
            col.objects.link(o)
    place(ap, col, root, (0, 0, seat), yaw=S5_YAW)
    bpy.context.view_layer.update()
    exit_w = objs["AP_Exit_SPS"].matrix_world.copy()
    worlds = [(objs[n], bpy.data.objects[f"{name}-{g}"], g, objs[n].matrix_world.copy()) for n, g in AP_GROUPS]
    for o, holder, g, mw in worlds:
        o.parent = holder
        o.matrix_parent_inverse.identity()
        o.matrix_world = mw
    for o, holder, g, mw in reversed(worlds):          # (the tower's first: it rode on the command module)
        for m in [o] + list(o.children_recursive):
            if m.name.startswith("AP_"):
                m.name = f"{name}-{g}-model-{m.name}"
    bpy.data.objects.remove(ap, do_unlink=True)
    bpy.data.objects[f"{name}-sps"].matrix_world = exit_w
    bpy.context.view_layer.update()


def apollo_hga(name="sat5", deployed=True):
    """The model's high-gain antenna's boom swung out (its full travel) or stowed in the SLA."""
    o = bpy.data.objects.get(f"{name}-sm-model-AP_HGA_Boom")
    if o is not None:
        o.rotation_axis_angle[0] = math.radians(o["travel_deg"]) if deployed else 0.0


def apollo_cm(col, parent, prefix="apcm", charred=1.0, bags=0.0):
    """The model's command module alone under `parent`, its heat shield's lowest point at `parent`'s origin, +Z the apex
    (the re-entry and the recovery): without the tower, its cover and the probe, `["charred"]` set, the uprighting bags'
    `deploy` shape key at `bags`. Objects `<prefix>-model-AP_...`; returns the command module."""
    objs = _ap_objects()
    cm = objs["AP_CM"]
    keep = {cm} | set(cm.children_recursive)
    drop = {objs["AP_LES"]} | set(objs["AP_LES"].children_recursive) | {objs["AP_Probe"]} | set(objs["AP_Probe"].children_recursive)
    for o in list(objs.values()):
        if o not in keep or o in drop:
            bpy.data.objects.remove(o, do_unlink=True)
    for o in keep - drop:
        col.objects.link(o)
    cm.parent = parent
    cm.matrix_parent_inverse.identity()
    cm.location = (0, 0, AP_CM_ORIGIN - AP_CM_BASE)
    cm.rotation_euler = (0, 0, 0)
    cm["charred"] = charred
    for o in keep - drop:
        if o.name.startswith("AP_UprightBag_") and o.data.shape_keys is not None:
            o.data.shape_keys.key_blocks["deploy"].value = bags
        o.name = f"{prefix}-model-{o.name}"
    return cm


# --- the Apollo LM -----------------------------------------------------------------------------------------------------------

LM_IN = 0.0254
LM_DS_BOTTOM = (129.14 - 72.85) * LM_IN    # our LM's root (the descent stage's bottom) above the model's LM_Root (the pads' plane)
LM_ASC_AT = (200.0 - 129.14) * LM_IN       # the ascent stage's base above our root (the interstage plane; ours 1.7)
LM_TUNNEL_TOP = (312.5 - 129.14) * LM_IN   # the docking ring's top above our root (ours 4.9)
LM_HATCH = (1.9, 0.0, (230.0 - 200.0) * LM_IN)   # the forward hatch's middle in the ascent stage's frame (ae_lm's `lk-hatch`)
LM_YAW = math.pi / 2                       # the model's front (-Y: hatch, ladder) turned to our +X
LM_LEGS = ("Fwd", "Aft", "Left", "Right")
LM_HINGES = ("Primary", "Truss", "Secondary", "Probe")


def apollo_lm(name="lm", folded=False):
    """saturn5.lm's LM with the model: our meshes hidden, the model's descent stage (legs, engine, MESA, ladder) under our
    `-descent`, its ascent stage (quads, hatches, drogue, antennas) under our `-ascent` (moved to the model's interstage
    plane, LM_ASC_AT), each `<name>-model-LM_...`; the model turned so its front faces our +X (LM_YAW); the legs folded or
    out (apollo_lm_legs); the engines (`-descent-engine`, `-ascent-engine`: the flames' anchors) on the model's exits."""
    root = bpy.data.objects[name]
    col = root.users_collection[0]
    for o in root.children_recursive:
        if o.type == "MESH":
            o.hide_render = True
    bpy.data.objects[f"{name}-ascent"].location.z = LM_ASC_AT
    with bpy.data.libraries.load(str(APOLLO_LM), link=False) as (src, dst):
        dst.objects = [n for n in src.objects if n.startswith("LM_")]
    objs = {o.name: o for o in dst.objects}
    for o in objs.values():
        col.objects.link(o)
    lr = objs["LM_Root"]
    root["lm_root_z"] = lr.location.z
    lr.parent = root
    lr.matrix_parent_inverse.identity()
    lr.location = (0, 0, -LM_DS_BOTTOM)
    lr.rotation_mode = "XYZ"
    lr.rotation_euler = (0, 0, LM_YAW)
    bpy.context.view_layer.update()
    for n, holder in (("LM_Descent", "descent"), ("LM_Ascent", "ascent")):
        o = objs[n]
        mw = o.matrix_world.copy()
        o.parent = bpy.data.objects[f"{name}-{holder}"]
        o.matrix_parent_inverse.identity()
        o.matrix_world = mw
    bpy.data.objects.remove(lr, do_unlink=True)
    for n, o in objs.items():
        if n != "LM_Root":
            o.name = f"{name}-model-{n}"
    apollo_lm_legs(name, 0.0 if folded else 1.0)
    bpy.context.view_layer.update()
    for eng, ex in (("descent-engine", "LM_Exit_DPS"), ("ascent-engine", "LM_Exit_APS")):
        e = bpy.data.objects[f"{name}-{eng}"]
        e.matrix_world = bpy.data.objects[f"{name}-model-{ex}"].matrix_world.copy()
    bpy.context.view_layer.update()


def apollo_lm_legs(name="lm", f=1.0, frame=None):
    """The model's four legs from folded (0) to out (1) by their hinges' `deploy_table`s (the probes swing down with
    them); keyed at `frame`."""
    for leg in LM_LEGS:
        for h in LM_HINGES:
            o = bpy.data.objects.get(f"{name}-model-LM_Leg_{leg}_{h}")
            if o is None or "deploy_table" not in o:
                continue
            tab = list(o["deploy_table"])
            x = min(1.0, max(0.0, f)) * (len(tab) - 1)
            k = min(int(x), len(tab) - 2)
            o.rotation_axis_angle[0] = math.radians(tab[k] + (tab[k + 1] - tab[k]) * (x - k))
            if frame is not None:
                o.keyframe_insert("rotation_axis_angle", index=0, frame=frame)


def apollo_lm_seat(name="sat5"):
    """saturn5.build's LM in the SLA where the model's own fit puts it (its LM_Root at its Saturn V station), turned with
    the Saturn V model (S5_YAW) as the CSM is."""
    lm = bpy.data.objects[f"{name}-lm"]
    bpy.context.view_layer.update()
    lm.matrix_world = (bpy.data.objects[name].matrix_world @ Matrix.Translation((0, 0, lm["lm_root_z"] + LM_DS_BOTTOM))
                       @ Matrix.Rotation(S5_YAW - LM_YAW, 4, "Z"))
    bpy.context.view_layer.update()


# --- Pioneer Venus Multiprobe ------------------------------------------------------------------------------------------------

PVM_LP_NOSE = 0.704         # the large probe's nose ahead of its holder (PVM_LargeProbe, on the cone's top ring)
PVM_LP_R = 0.71             # its aeroshell's radius
PVM_SP_NOSE = 0.311         # a small probe's nose ahead of its origin
PVM_SP_R = 0.39


def _pvm_load(col):
    with bpy.data.libraries.load(str(PVM), link=False) as (src, dst):
        dst.objects = list(src.objects)
    objs = {o.name: o for o in dst.objects}
    for o in objs.values():
        col.objects.link(o)
    return objs


def pvm(col, parent=None, name="mp"):
    """pioneer_venus.build's Multiprobe with the model: `<name>` at the separation plane (the Orbiter's frame, so
    pvo_shroud's launch hardware fits), the bus with its four probes (`PVM_Root`) under it, objects `<name>-model-PVM_...`;
    the large probe's holder is `<name>-large`, the small probes `<name>-small0..2` (PC-403's 1..3), as pvm_space's
    release clips name ours. On the Centaur (`parent`: atlas.build's `-payload`) turned with the Atlas-Centaur model."""
    import common
    objs = _pvm_load(col)
    if parent is None:
        root = common.empty(name, col, None)
    else:
        root = common.empty(name, col, parent, (0, 0, PVO_SEP + AC_Z - parent.location.z))
        root.rotation_euler = (0, 0, AC_YAW)
    r = objs["PVM_Root"]
    r.parent = root
    r.matrix_parent_inverse.identity()
    r.location = (0, 0, 0)
    for n, o in objs.items():
        if n == "PVM_LargeProbe":
            o.name = f"{name}-large"
        elif n.startswith("PVM_SmallProbe_"):
            o.name = f"{name}-small{int(n[-1]) - 1}"
        else:
            o.name = f"{name}-model-{n}"
        if n.startswith("PVM_Clamp_"):
            o["rest_loc"] = list(o.location)
    return root


def pvm_probe(col, name="lp", which="large", pose="entry"):
    """One of the model's probes alone, its root `name` (+Z its nose, the heat shield; planets.build_venus_entry's and
    build_cloud_descent's probe). Large, "entry": the whole probe (aeroshell, aft cover, the vessel inside), its holder at
    the root, the nose PVM_LP_NOSE ahead. Large, "descent": the vessel alone under its main chute, open (the chute along
    -Z), its centre at the root. Small (PC-403's probe 1): the yo-yos gone (they despun it before entry), the doors shut
    ("entry") or open ("descent")."""
    import common
    objs = _pvm_load(col)
    if which == "large":
        top = objs["PVM_LargeProbe" if pose == "entry" else "PVM_LP_Vessel"]
    else:
        top = objs["PVM_SmallProbe_1"]
    keep = {top.name} | {c.name for c in top.children_recursive}
    if which == "small":
        keep -= {"PVM_SP1_YoYo_1", "PVM_SP1_YoYo_2"}
    root = common.empty(name, col)
    top.parent = root
    top.matrix_parent_inverse.identity()
    top.location = (0, 0, 0)
    for n in [n for n in objs if n not in keep]:
        bpy.data.objects.remove(objs.pop(n), do_unlink=True)
    if which == "large" and pose == "descent":
        objs["PVM_LP_MainChute"].data.shape_keys.eval_time = 20.0
    if which == "small" and pose == "descent":
        for n in ("PVM_SP1_Door_A", "PVM_SP1_Door_B", "PVM_SP1_NephDoor"):
            objs[n].rotation_axis_angle[0] = math.radians(objs[n]["travel_deg"])
    for n, o in objs.items():
        o.name = f"{name}-model-{n}"
    bpy.context.view_layer.update()
    return root


def pvm_char(root, v, frame=None):
    """The heat shields under `root` charred (0 as launched, 1 after entry: the model's `char`); keyed at `frame`."""
    for o in [root] + list(root.children_recursive):
        if "char" in o:
            o["char"] = float(v)
            if frame is not None:
                o.keyframe_insert('["char"]', frame=frame)


# --- Venera 7 (the V-70) ------------------------------------------------------------------------------------------------------

V7_SEP_UP = 1.03            # the separation plane above the Block L's payload plane (the adapter's height; MOLNIYA_SEAT_Z - 37.70)
V7_ENGINE = 2.559           # the engine cage's top above the separation plane (venera.build's root, free: its engine end)
V7_LANDER_MID = 0.5         # the lander's middle above its origin (its lowest point; the sphere 1 m across)
V7_BUS_FRONT = 3.25         # free, without its lander: the bus's lander end ahead of the root
V7_STRAPS = ("V7_Strap_1", "V7_Strap_2", "V7_Strap_3", "V7_Strap_4")


def _v7_load(col):
    with bpy.data.libraries.load(str(VENERA7), link=False) as (src, dst):
        dst.objects = list(src.objects)
    objs = {o.name: o for o in dst.objects}
    for o in objs.values():
        col.objects.link(o)
    return objs


def _v7_remove(objs, top):
    for o in [objs[top]] + list(objs[top].children_recursive):
        objs.pop(o.name, None)
        bpy.data.objects.remove(o, do_unlink=True)


def venera7(col, parent=None, name="vn", flip=None, yaw=0.0):
    """venera.build's Venera 7 with the model, its panels stowed (venera7_set), objects `<name>-model-V7_...`, the lander
    `<name>-lander` (planets.build_probe_release's). As on the Block L (`parent`, or `flip` False): the root on the payload
    plane, the craft upright on its adapter (the lander down, inside the adapter's cone), turned `yaw` with the packet.
    Free (`flip`, the default without a parent): the root at the engine's end, the lander leading along +Z, no adapter."""
    import common
    objs = _v7_load(col)
    flip = parent is None if flip is None else flip
    root = common.empty(name, col, parent)
    root.rotation_euler = (0, 0, yaw)
    r = objs["V7_Root"]
    r.parent = root
    r.matrix_parent_inverse.identity()
    if flip:
        r.matrix_basis = Matrix.Rotation(math.pi, 4, "X") @ Matrix.Translation((0, 0, -V7_ENGINE))
        _v7_remove(objs, "V7_AdapterRoot")
    else:
        r.matrix_basis = Matrix.Translation((0, 0, V7_SEP_UP))
        ad = objs["V7_AdapterRoot"]
        ad.parent = root
        ad.matrix_parent_inverse.identity()
        ad.matrix_basis = Matrix()
    for n, o in objs.items():
        o.name = f"{name}-lander" if n == "V7_Lander" else f"{name}-model-{n}"
    venera7_set(0.0, name)
    return root


def venera7_set(u, name="vn", frame=None):
    """The two panels from stowed along the compartment (0) to open (1); keyed at `frame`."""
    x = min(1.0, max(0.0, u))
    for n in ("V7_Panel_R", "V7_Panel_L"):
        o = bpy.data.objects[f"{name}-model-{n}"]
        o.rotation_axis_angle[0] = math.radians(o["stow_deg"]) * (1.0 - x * x * (3 - 2 * x))
        if frame is not None:
            o.keyframe_insert("rotation_axis_angle", index=0, frame=frame)


def venera7_straps(u, name="vn", frame=None):
    """The four straps holding the lander latched (0) or swung open (1); keyed at `frame`."""
    for n in V7_STRAPS:
        o = bpy.data.objects[f"{name}-model-{n}"]
        o.rotation_axis_angle[0] = math.radians(o["open_deg"]) * min(1.0, max(0.0, u))
        if frame is not None:
            o.keyframe_insert("rotation_axis_angle", index=0, frame=frame)


def venera7_lander(col, name="vl", pose="entry"):
    """The model's lander alone, its root `name` at its middle. "entry": the heat shield (its underside) leading along
    +Z, the lid on, the canopy packed (planets.build_venus_entry's probe). "landing": upright (+Z up), charred, the lid
    gone, the riser out, the canopy open over it (venera7_canopy takes it off for the clip)."""
    import common
    objs = _v7_load(col)
    la = objs["V7_Lander"]
    keep = {la.name} | {c.name for c in la.children_recursive}
    root = common.empty(name, col)
    la.parent = root
    la.matrix_parent_inverse.identity()
    up = Matrix.Translation((0, 0, -V7_LANDER_MID))
    la.matrix_basis = Matrix.Rotation(math.pi, 4, "X") @ up if pose == "entry" else up
    for n in [n for n in objs if n not in keep]:
        bpy.data.objects.remove(objs.pop(n), do_unlink=True)
    if pose == "entry":
        for n in ("V7_Chute", "V7_Chute_Riser"):
            bpy.data.objects.remove(objs.pop(n), do_unlink=True)
    else:
        bpy.data.objects.remove(objs.pop("V7_Lander_Lid"), do_unlink=True)
        objs["V7_Chute_Pack"].hide_render = True
        for n in ("V7_Chute", "V7_Chute_Riser"):
            objs[n].hide_render = False
            objs[n].hide_viewport = False
    for n, o in objs.items():
        o.name = f"{name}-model-{n}"
    venera7_char(root, 1.0 if pose != "entry" else 0.0)
    bpy.context.view_layer.update()
    return root


def venera7_canopy(name="vl"):
    """venera7_lander("landing")'s canopy and lines, let go of the riser (planets.build_venus_landing's `canopy`): the
    object and its place in the lander root's frame."""
    root = bpy.data.objects[name]
    c = bpy.data.objects[f"{name}-model-V7_Chute"]
    bpy.context.view_layer.update()
    off = root.matrix_world.inverted() @ c.matrix_world
    m = c.matrix_world.copy()
    c.parent = None
    c.matrix_world = m
    return c, off


def venera7_char(root, v, frame=None, key="char"):
    """Under `root`: the lander's ablator charred (`key` "char") or dusty ("dust"), 0 to 1; keyed at `frame`."""
    for o in [root] + list(root.children_recursive):
        if key in o:
            o[key] = float(v)
            if frame is not None:
                o.keyframe_insert(f'["{key}"]', frame=frame)


# --- Mariner 6 ----------------------------------------------------------------------------------------------------------------

M6_SEP = 29.591             # the separation plane (Centaur station 135.00) in the Atlas-Centaur model's frame (PAYLOAD_INTERFACE)
M6_CLOCK = math.pi          # the spacecraft turned 180 deg about Z on the Centaur (its `ac_clock_deg`: bay I to the model's -X)
M6_PANELS = ("M6_Panel_I", "M6_Panel_III", "M6_Panel_V", "M6_Panel_VII")
M6_SCAN = ("M6_Scan_Clock", "M6_Scan_Cone")


def mariner6(col, parent=None, name="m4"):
    """mariner4.build's "mariner-6" kind with the model: `<name>` the spacecraft at its separation plane (`M6_Root`, its
    parts `<name>-model-M6_...`), its panels folded forward and the scan platform latched (mariner6_set). On the Centaur
    (`parent`: atlas.build's `-payload`) turned with the Atlas-Centaur model and its own 180 deg, its adapters and V-band
    (`M6_Launch`) under `parent`, staying there."""
    import common
    with bpy.data.libraries.load(str(MARINER6), link=False) as (src, dst):
        dst.objects = list(src.objects)
    objs = {o.name: o for o in dst.objects}
    if parent is None:
        la = objs["M6_Launch"]
        for o in [la] + list(la.children_recursive):
            objs.pop(o.name)
            bpy.data.objects.remove(o, do_unlink=True)
    for o in objs.values():
        col.objects.link(o)
    if parent is None:
        root = common.empty(name, col, None)
    else:
        root = common.empty(name, col, parent, (0, 0, M6_SEP + AC_Z - parent.location.z))
        root.rotation_euler = (0, 0, AC_YAW + M6_CLOCK)
        la = objs["M6_Launch"]
        la.parent = parent
        la.matrix_parent_inverse.identity()
        la.location = root.location.copy()
        la.rotation_euler = root.rotation_euler.copy()
    r = objs["M6_Root"]
    r.parent = root
    r.matrix_parent_inverse.identity()
    r.matrix_basis = Matrix()
    for n, o in objs.items():
        o.name = f"{name}-model-{n}"
    mariner6_set(0.0, name)
    return root


def mariner6_set(u, name="m4", frame=None, scan=False):
    """The four panels from folded forward (0) to out (1), keyed at `frame`; `scan`: the scan platform let go of its
    launch latch into its cruise pose once they're out (u 1), else latched."""
    for n in M6_PANELS:
        o = bpy.data.objects[f"{name}-model-{n}"]
        o.rotation_axis_angle[0] = math.radians(o["stow_deg"]) * (1.0 - min(1.0, max(0.0, u)))
        if frame is not None:
            o.keyframe_insert("rotation_axis_angle", index=0, frame=frame)
    for n in M6_SCAN:
        o = bpy.data.objects[f"{name}-model-{n}"]
        o.rotation_axis_angle[0] = 0.0 if scan and u >= 1.0 else math.radians(o["stow_deg"])


# --- Venera 9 (the 4V-1) -----------------------------------------------------------------------------------------------------

V9_SEP_UP = 0.10            # the separation plane (the model's z 0) above the Block D's spacecraft ring (its adapter's height)
V9_PHASES = [(["V9_Panel_R", "V9_Panel_L"], 0.00, 0.42), (["V9_Frame_R", "V9_Frame_L"], 0.45, 0.88),   # the model's
             (["V9_MagBoom"], 0.88, 1.00)]                                                             # poses.PHASES
V9_STRAPS = ("V9_Strap_1", "V9_Strap_2", "V9_Strap_3", "V9_Strap_4")
V9_COVER = "V9_Cover_2"     # the camera cover that pops off on the ground (the -Y one, the clips' camera side)


def _v9_load(col):
    with bpy.data.libraries.load(str(VENERA9), link=False) as (src, dst):
        dst.objects = list(src.objects)
    objs = {o.name: o for o in dst.objects}
    for o in objs.values():
        col.objects.link(o)
    return objs


def _v9_only(objs, top, root):
    """Keep `top`'s tree under `root` (identity), remove every other object."""
    t = objs[top]
    keep = {t.name} | {c.name for c in t.children_recursive}
    t.parent = root
    t.matrix_parent_inverse.identity()
    t.matrix_basis = Matrix()
    for n in [n for n in objs if n not in keep]:
        bpy.data.objects.remove(objs.pop(n), do_unlink=True)


def venera9(col, parent=None, name="vn"):
    """venera.build's 4V-1 with the model: `<name>` at the separation plane, the spacecraft (`V9_Root`) under it, its
    wings stowed (venera9_set(0)), objects `<name>-model-V9_...`, the descent vehicle `<name>-lander` (its middle;
    planets.build_probe_release's). On the Block D (`parent`: proton.build's `-payload`, its spacecraft ring) turned with
    the Proton-K model (PK_YAW), the adapter (`V9_AdapterRoot`) under `parent`, staying there."""
    import common
    objs = _v9_load(col)
    if parent is None:
        _v7_remove(objs, "V9_AdapterRoot")
    root = common.empty(name, col, parent, (0, 0, V9_SEP_UP if parent is not None else 0.0))
    if parent is not None:
        root.rotation_euler = (0, 0, PK_YAW)
        ad = objs["V9_AdapterRoot"]
        ad.parent = parent
        ad.matrix_parent_inverse.identity()
        ad.location = (0, 0, 0)
        ad.rotation_euler = (0, 0, PK_YAW)
    r = objs["V9_Root"]
    r.parent = root
    r.matrix_parent_inverse.identity()
    r.location = (0, 0, 0)
    for n, o in objs.items():
        o.name = f"{name}-lander" if n == "V9_DV_Root" else f"{name}-model-{n}"
    venera9_set(0.0, name)
    return root


def venera9_set(u, name="vn", frame=None):
    """From stowed (0) to deployed (1) in the model's order: the panels unfold off the frames, the frames swing out round
    their posts, the magnetometer boom; keyed at `frame`."""
    for names, t0, t1 in V9_PHASES:
        x = min(1.0, max(0.0, (u - t0) / (t1 - t0)))
        for n in names:
            o = bpy.data.objects[f"{name}-model-{n}"]
            o.rotation_axis_angle[0] = math.radians(o["stow_deg"]) * (1.0 - x * x * (3 - 2 * x))
            if frame is not None:
                o.keyframe_insert("rotation_axis_angle", index=0, frame=frame)


def venera9_straps(u, name="vn", frame=None):
    """The four straps over the descent vehicle latched (0) or swung open (1); keyed at `frame`."""
    for n in V9_STRAPS:
        o = bpy.data.objects[f"{name}-model-{n}"]
        o.rotation_axis_angle[0] = math.radians(o["open_deg"]) * min(1.0, max(0.0, u))
        if frame is not None:
            o.keyframe_insert("rotation_axis_angle", index=0, frame=frame)


def venera9_dv(col, name="vl"):
    """The model's descent vehicle alone (venera.lander's 4V-1 for planets.build_venus_entry): `name` at its middle, the
    lower half (the heat shield) leading along +Z, closed, its chutes packed; no cooling line."""
    import common
    objs = _v9_load(col)
    root = common.empty(name, col)
    _v9_only(objs, "V9_DV_Root", root)
    objs["V9_DV_Root"].matrix_basis = Matrix.Rotation(math.pi, 4, "X")
    bpy.data.objects.remove(objs.pop("V9_CoolPipe"), do_unlink=True)
    for n, o in objs.items():
        o.name = f"{name}-model-{n}"
    bpy.context.view_layer.update()
    return root


def venera9_lander(col, name="vs"):
    """The model's lander alone on its disc brake (venera.surface_lander's): `name` at the landing ring's bottom, +Z up,
    the lid gone with the mains, the covers on, the densitometer stowed (venera9_unpack deploys them)."""
    import common
    objs = _v9_load(col)
    root = common.empty(name, col)
    _v9_only(objs, "V9_Lander", root)
    for n in ["V9_Lander_Lid"] + [n for n in objs if n.startswith("V9_Chute_")]:
        bpy.data.objects.remove(objs.pop(n), do_unlink=True)
    for n, o in objs.items():
        o.name = f"{name}-model-{n}"
    bpy.context.view_layer.update()
    return root


def venera9_unpack(t0, name="vs", fps=30):
    """On the ground: the camera cover (V9_COVER) pops off from `t0` s and lands beside the lander, the densitometer
    swings down to the ground from 0.3 s later (the model's poses.surface, keyed)."""
    c = bpy.data.objects[f"{name}-model-{V9_COVER}"]
    p0, r0 = c.location.copy(), c.rotation_euler.copy()
    out = Vector((p0.x, p0.y, 0)).normalized()
    a = math.atan2(out.y, out.x)
    p1 = Vector((p0.x, p0.y, 0.03)) + out * 0.75
    r1 = Vector((math.radians(20), math.radians(70), a))
    f0, f1 = int(round(t0 * fps)), int(round((t0 + 0.55) * fps))
    for f in range(f0, f1 + 1):
        s = (f - f0) / (f1 - f0)
        c.location = p0.lerp(p1, s) + Vector((0, 0, 0.3 * math.sin(math.pi * s)))
        c.rotation_euler = Vector(r0).lerp(r1, s)
        c.keyframe_insert("location", frame=f)
        c.keyframe_insert("rotation_euler", frame=f)
    d = bpy.data.objects[f"{name}-model-V9_Densitometer"]
    g0, g1 = int(round((t0 + 0.3) * fps)), int(round((t0 + 1.3) * fps))
    for f, w in ((g0, 0.0), (g1, math.radians(d["deploy_deg"]))):
        d.rotation_axis_angle[0] = w
        d.keyframe_insert("rotation_axis_angle", index=0, frame=f)


# --- Mariner 9 ----------------------------------------------------------------------------------------------------------------

M9_PANELS = {"M9_Panel_I": 0.0, "M9_Panel_III": 0.05, "M9_Panel_V": 0.11, "M9_Panel_VII": 0.03}   # their delays (spec.DEPLOY_DELAY)
M9_SCAN = ("M9_Scan_Clock", "M9_Scan_Cone")
M9_ORBIT_SCAN = (10.0, 10.0)    # in Mars orbit the platform turned to the planet: clock 250, cone 140 (from rest's 240, 130)


def mariner9(col, parent=None, name="m4"):
    """mariner4.build's "mariner-9" kind with the model: `<name>` the spacecraft at its separation plane (`M9_Root`, its
    parts `<name>-model-M9_...`, the engine's exit `<name>-engine`: planets.build_orbit_insertion's), stowed
    (mariner9_set). On the Centaur (`parent`: atlas.build's `-payload`) turned as Mariner 6 is, its adapters and V-band
    (`M9_Launch`) under `parent`, staying there. Its blanket on, the seal hidden (the model's defaults)."""
    import common
    with bpy.data.libraries.load(str(MARINER9), link=False) as (src, dst):
        dst.objects = list(src.objects)
    objs = {o.name: o for o in dst.objects}
    if parent is None:
        la = objs["M9_Launch"]
        for o in [la] + list(la.children_recursive):
            objs.pop(o.name)
            bpy.data.objects.remove(o, do_unlink=True)
    for o in objs.values():
        col.objects.link(o)
    if parent is None:
        root = common.empty(name, col, None)
    else:
        root = common.empty(name, col, parent, (0, 0, M6_SEP + AC_Z - parent.location.z))
        root.rotation_euler = (0, 0, AC_YAW + M6_CLOCK)
        la = objs["M9_Launch"]
        la.parent = parent
        la.matrix_parent_inverse.identity()
        la.location = root.location.copy()
        la.rotation_euler = root.rotation_euler.copy()
    r = objs["M9_Root"]
    r.parent = root
    r.matrix_parent_inverse.identity()
    r.matrix_basis = Matrix()
    for n, o in objs.items():
        o.name = f"{name}-engine" if n == "M9_Exit_Engine" else f"{name}-model-{n}"
    mariner9_set(0.0, name)
    return root


def mariner9_set(u, name="m4", frame=None, scan=False):
    """From stowed (0) to open (1) in the model's order (its poses.deploy): the IRIS shade opens first, the medium-gain
    horn's plug is pulled out as the panels start, the four panels open a little apart, the high-gain dish swings to
    its cruise tilt last; keyed at `frame`. `scan`: the platform let go of its latch to its cruise pose once open (u 1)."""
    def sm(x):
        x = min(1.0, max(0.0, x))
        return x * x * (3 - 2 * x)

    def w(n, deg):
        o = bpy.data.objects[f"{name}-model-{n}"]
        o.rotation_axis_angle[0] = math.radians(deg)
        if frame is not None:
            o.keyframe_insert("rotation_axis_angle", index=0, frame=frame)
        return o

    sh = bpy.data.objects[f"{name}-model-M9_IRIS_Shade"]
    w("M9_IRIS_Shade", sh["stow_deg"] * (1.0 - sm(u / 0.1)))
    hga = bpy.data.objects[f"{name}-model-M9_HGA"]
    w("M9_HGA", hga["stow_deg"] * (1.0 - sm((u - 0.80) / 0.2)))
    for n, delay in M9_PANELS.items():
        o = bpy.data.objects[f"{name}-model-{n}"]
        w(n, o["stow_deg"] * (1.0 - sm((u - 0.12 - delay) / 0.75)))
    for n in M9_SCAN:
        o = bpy.data.objects[f"{name}-model-{n}"]
        o.rotation_axis_angle[0] = 0.0 if scan and u >= 1.0 else math.radians(o["stow_deg"])
    p = bpy.data.objects[f"{name}-model-M9_MGA_Plug"]
    f = 1.3 * sm((u - 0.10) / 0.25) if u > 0.10 else 0.0
    p.location = Vector(p["rest_loc"]) + Vector(p["release_dir"]) * (min(f, 1.0) * p["release_m"])
    p.hide_render = f > 1.0
    if frame is not None:
        p.keyframe_insert("location", frame=frame)
        p.keyframe_insert("hide_render", frame=frame)


def mariner9_orbit(name="m4"):
    """Open, in Mars orbit (the model's poses.mars_orbit): the high-gain dish in its second position, the scan platform
    turned to the planet."""
    mariner9_set(1.0, name, scan=True)
    hga = bpy.data.objects[f"{name}-model-M9_HGA"]
    hga.rotation_axis_angle[0] = math.radians(hga["second_deg"])
    for n, d in zip(M9_SCAN, M9_ORBIT_SCAN):
        bpy.data.objects[f"{name}-model-{n}"].rotation_axis_angle[0] = math.radians(d)


# --- Mars 2 (the M-71) -------------------------------------------------------------------------------------------------------

M69_SEP_UP = 0.30           # (the M-69: its adapter's height, as Mars 2's)
M69_PHASES = {"unfold": (0.00, 0.35), "swing": (0.35, 0.70), "hga": (0.72, 1.00)}   # its poses.PHASES
M2_SEP_UP = 0.30            # the separation plane (the model's z 0) above the Block D's spacecraft ring (its adapter's height)
M2_PHASES = [(["M2_Panel_R", "M2_Panel_L"], 0.00, 0.45), (["M2_Radiator_R", "M2_Radiator_L"], 0.50, 1.00)]   # poses.PHASES
M2_PETALS = tuple(f"M2_Petal_{k}" for k in range(1, 5))
M2_ANTS = tuple(f"M2_Antenna_{k}" for k in range(1, 5))
M2_CRANKS = ("M2_Crank_L1", "M2_Crank_L2", "M2_Crank_R1", "M2_Crank_R2")
M2_SKIS = ("M2_Ski_L", "M2_Ski_R")
M2_ARM_PHI = math.radians(49.0)     # the arm and PrOP-M's azimuth on the station
M2_COVER_PHI = math.radians(150.0)  # where the cover is thrown
M2_COVER_Z0 = 0.43                  # (the model's spec)
M2_CRANK_R = 0.050
M2_CLEAR = 0.010 + 0.006            # the rover body's bottom over its skis' at rest (SKI thickness + 6 mm)


def _m2_load(col):
    with bpy.data.libraries.load(str(MARS2), link=False) as (src, dst):
        dst.objects = list(src.objects)
    objs = {o.name: o for o in dst.objects}
    for o in objs.values():
        col.objects.link(o)
    return objs


def mars2(col, parent=None, name="m2", with_capsule=True):
    """mars2.orbiter's M-71 with the model: `<name>` at the separation plane, the spacecraft (`M2_Root`) under it, its
    wings stowed (mars2_set(0)), objects `<name>-model-M2_...`, the descent module `<name>-cap` (its rim plane, the
    aeroshell's apex along +Z; planets.build_separation's), or none (`with_capsule` False). On the Block D (`parent`)
    turned with the Proton-K model (PK_YAW), the adapter (`M2_AdapterRoot`) under `parent`, staying there."""
    import common
    objs = _m2_load(col)
    if parent is None:
        _v7_remove(objs, "M2_AdapterRoot")
    if not with_capsule:
        _v7_remove(objs, "M2_DM_Root")
    root = common.empty(name, col, parent, (0, 0, M2_SEP_UP if parent is not None else 0.0))
    if parent is not None:
        root.rotation_euler = (0, 0, PK_YAW)
        ad = objs["M2_AdapterRoot"]
        ad.parent = parent
        ad.matrix_parent_inverse.identity()
        ad.location = (0, 0, 0)
        ad.rotation_euler = (0, 0, PK_YAW)
    r = objs["M2_Root"]
    r.parent = root
    r.matrix_parent_inverse.identity()
    r.location = (0, 0, 0)
    for n, o in objs.items():
        o.name = f"{name}-cap" if n == "M2_DM_Root" else f"{name}-model-{n}"
    mars2_set(0.0, name)
    return root


def mars2_set(u, name="m2", frame=None):
    """From stowed (0) to deployed (1) in the model's order: the panels unfold off the radiators, then the radiators swing
    out round their posts; keyed at `frame`."""
    for names, t0, t1 in M2_PHASES:
        x = min(1.0, max(0.0, (u - t0) / (t1 - t0)))
        for n in names:
            o = bpy.data.objects[f"{name}-model-{n}"]
            o.rotation_axis_angle[0] = math.radians(o["stow_deg"]) * (1.0 - x * x * (3 - 2 * x))
            if frame is not None:
                o.keyframe_insert("rotation_axis_angle", index=0, frame=frame)


def mars69(col, parent=None, name="m69"):
    """mars2.orbiter's M-69 with the model: `<name>` at the separation plane, the spacecraft (`M69_Root`) under it,
    stowed (mars69_set(0)), objects `<name>-model-M69_...`, the main engine's exit `<name>-engine`
    (planets.build_orbit_insertion's). On the Block D (`parent`) turned with the Proton-K model (PK_YAW), the adapter
    (`M69_AdapterRoot`) under `parent`, staying there."""
    import common
    with bpy.data.libraries.load(str(MARS69), link=False) as (src, dst):
        dst.objects = list(src.objects)
    objs = {o.name: o for o in dst.objects}
    for o in objs.values():
        col.objects.link(o)
    if parent is None:
        _v7_remove(objs, "M69_AdapterRoot")
    root = common.empty(name, col, parent, (0, 0, M69_SEP_UP if parent is not None else 0.0))
    if parent is not None:
        root.rotation_euler = (0, 0, PK_YAW)
        ad = objs["M69_AdapterRoot"]
        ad.parent = parent
        ad.matrix_parent_inverse.identity()
        ad.location = (0, 0, 0)
        ad.rotation_euler = (0, 0, PK_YAW)
    r = objs["M69_Root"]
    r.parent = root
    r.matrix_parent_inverse.identity()
    r.location = (0, 0, 0)
    for n, o in objs.items():
        o.name = f"{name}-engine" if n == "M69_Exit_Main" else f"{name}-model-{n}"
    mars69_set(0.0, name)
    return root


def mars69_set(u, name="m69", frame=None):
    """From stowed (0) to deployed (1) in the model's order (its poses.deploy): each panel unfolds off its boom until it
    points out, then the boom swings out while the panel turns back (a parallel motion), the dish swings out last;
    keyed at `frame`."""
    def ph(a, b):
        x = min(1.0, max(0.0, (u - a) / (b - a)))
        return x * x * (3 - 2 * x)
    un, sw, hg = ph(*M69_PHASES["unfold"]), ph(*M69_PHASES["swing"]), ph(*M69_PHASES["hga"])
    ws = {"M69_Boom_R": -90.0 * (1 - sw), "M69_Boom_L": -90.0 * (1 - sw),
          "M69_Panel_R": 180.0 - 90.0 * un - 90.0 * sw, "M69_Panel_L": 180.0 - 90.0 * un - 90.0 * sw}
    hga = bpy.data.objects[f"{name}-model-M69_HGA"]
    ws["M69_HGA"] = hga["stow_deg"] * (1 - hg)
    for n, d in ws.items():
        o = bpy.data.objects[f"{name}-model-{n}"]
        o.rotation_axis_angle[0] = math.radians(d)
        if frame is not None:
            o.keyframe_insert("rotation_axis_angle", index=0, frame=frame)


def mars2_dm(col, name="m2c"):
    """The model's descent module alone under its main chute (the model's "main" stage: the drogue gone, the joint frame
    left on the orbiter): `name` at its rim plane, the aeroshell's apex along +Z (mars2.capsule's), the chute opening
    along -Z."""
    import common
    objs = _m2_load(col)
    root = common.empty(name, col)
    _v9_only(objs, "M2_DM_Root", root)
    for n in ("M2_DM_Frame", "M2_Chute_Drogue"):
        bpy.data.objects.remove(objs.pop(n), do_unlink=True)
    objs["M2_Chute_Main"]["open"] = 1.0
    for n, o in objs.items():
        o.name = f"{name}-model-{n}"
    bpy.context.view_layer.update()
    return root


def mars2_station(col, name="m2s"):
    """The model's station alone (mars2.station's): `name` at the absorber's bottom (the ground), +Z up, the cover on, the
    petals closed, the antennas and the arm stowed, PrOP-M on its tray, the tether hidden (mars2_surface moves them)."""
    import common
    objs = _m2_load(col)
    root = common.empty(name, col)
    _v9_only(objs, "M2_Station", root)
    for n, o in objs.items():
        o.name = f"{name}-model-{n}"
    bpy.context.view_layer.update()
    return root


def _m2_gait(turns, n=720):
    """The model's poses.gait: PrOP-M's body x and z after `turns` crank turns (both skis in phase), and the crank angle."""
    th_end = 2 * math.pi * turns
    xb = xs = th = 0.0
    steps = max(1, int(n * max(turns, 0.01)))
    for i in range(1, steps + 1):
        th = th_end * i / steps
        dx1 = -M2_CRANK_R * math.sin(th)
        if M2_CRANK_R * (1.0 - math.cos(th)) < M2_CLEAR:
            xb = xs - dx1
        else:
            xs = xb + dx1
    return xb, -min(M2_CRANK_R * (1.0 - math.cos(th)), M2_CLEAR), th


def mars2_surface(name="m2s", shell=0.0, petals=0.0, antennas=0.0, arm=0.0, walk_d=0.0, turns=None, frame=None):
    """The model's poses.surface on mars2_station's station, each step 0..1, keyed at `frame`: the cover thrown off (over
    the side, landing rim up beside it), the petals open, the antennas up, the arm down with PrOP-M, PrOP-M walked
    `walk_d` metres out (its cranks at `turns` if given: they turn on while it stays put)."""
    def sm(x):
        x = min(1.0, max(0.0, x))
        return x * x * (3 - 2 * x)

    ob = lambda n: bpy.data.objects[f"{name}-model-{n}"]
    keys = []
    sh = ob("M2_Shell")
    u = sm(shell)
    out = Vector((math.cos(M2_COVER_PHI), math.sin(M2_COVER_PHI), 0.0))
    p = out * (1.9 * u) + Vector((0, 0, 0.35 * math.sin(math.pi * u) - (M2_COVER_Z0 + 0.08) * u))
    sh.location = Vector(sh["rest_loc"]) + p + Vector((0, 0, sh.get("lw_settle", 0.0) * u))
    sh.rotation_euler = (math.radians(-150) * u * out.y, math.radians(150) * u * out.x, 0.0)
    keys += [(sh, "location"), (sh, "rotation_euler")]
    for n in M2_PETALS:
        o = ob(n)
        o.rotation_axis_angle[0] = math.radians(o["max_deg"]) * sm(petals)
        keys.append((o, "rotation_axis_angle"))
    for n in M2_ANTS:
        o = ob(n)
        o.rotation_axis_angle[0] = math.radians(o["max_deg"]) * sm(antennas)
        keys.append((o, "rotation_axis_angle"))
    a = ob("M2_Arm")
    a.rotation_axis_angle[0] = math.radians(a["max_deg"]) * sm(arm)
    keys.append((a, "rotation_axis_angle"))
    # PrOP-M (poses.walk): off the tray and down to the ground, on along its azimuth
    pm = ob("M2_PropM")
    step = _m2_gait(1.0)[0]
    xb, z, th = _m2_gait(walk_d / max(step, 1e-4))
    if turns is not None:
        th = 2 * math.pi * turns
        z = -min(M2_CRANK_R * (1.0 - math.cos(th)), M2_CLEAR)
    ex = Vector((math.cos(M2_ARM_PHI), math.sin(M2_ARM_PHI), 0.0))
    base = Vector(pm["rest_loc"])
    pm.location = base
    bpy.context.view_layer.update()
    st = bpy.data.objects[name]
    bottom = pm.matrix_world.translation.z - st.matrix_world.translation.z
    off_tray = min(1.0, max(0.0, (walk_d - 0.10) / 0.12))
    pm.location = base + ex * xb + Vector((0, 0, -bottom * off_tray + z))
    keys.append((pm, "location"))
    for n in M2_CRANKS:
        o = ob(n)
        o.rotation_axis_angle[0] = th
        keys.append((o, "rotation_axis_angle"))
    R = Matrix((ex, Vector((-math.sin(M2_ARM_PHI), math.cos(M2_ARM_PHI), 0.0)), Vector((0, 0, 1)))).transposed()
    dx = -M2_CRANK_R * math.sin(th)
    for n in M2_SKIS:
        o = ob(n)
        o.location = Vector(o["rest_loc"]) + R @ Vector((dx, 0.0, M2_CRANK_R * (1.0 - math.cos(th))))
        keys.append((o, "location"))
    te = ob("M2_Tether")
    te.hide_render = te.hide_viewport = walk_d <= 0.05
    keys += [(te, "hide_render"), (te, "hide_viewport")]
    if frame is not None:
        for o, path in keys:
            if path == "rotation_axis_angle":
                o.keyframe_insert(path, index=0, frame=frame)
            else:
                o.keyframe_insert(path, frame=frame)


def mars2_cover_settle(name="m2s"):
    """Once, before keying: how far the thrown cover's lowest point would be off the ground, stored (`lw_settle`) so it
    lands on it (the model's poses.surface)."""
    sh = bpy.data.objects[f"{name}-model-M2_Shell"]
    sh["lw_settle"] = 0.0
    mars2_surface(name, shell=1.0)
    bpy.context.view_layer.update()
    st = bpy.data.objects[name]
    low = min((sh.matrix_world @ v.co).z for v in sh.data.vertices) - st.matrix_world.translation.z
    sh["lw_settle"] = -low
    mars2_surface(name)


# --- the X-15 and its NB-52 ---------------------------------------------------------------------------------------------------

X15_AT = (-1.0, 0.0, 0.345)     # X15_Root in x15.x15's frame (centre, +X forward): the nose at 8.0, the skids' bottom at
                                # -1.07 with the gear down (x15_clips' landing z_rest)
NB52_AT = (-12.1, 0.0, -2.9)    # NB52_Root (its z 0 the ground) in x15.b52's frame: the ground at -2.9 (the takeoff's z0),
                                # the seat near the old pylon (the X-15 stays where the cameras look)


def _x15_load(col, drop):
    with bpy.data.libraries.load(str(X15), link=False) as (src, dst):
        dst.objects = list(src.objects)
    objs = {o.name: o for o in dst.objects}
    for o in objs.values():
        col.objects.link(o)
    _v7_remove(objs, drop)
    return objs


def x15(col, parent=None, name="x15"):
    """x15.x15 with the model: `<name>` at its frame (+X forward, +Z up), the X-15-1 (`X15_Root`) under it, its gear
    stowed, the lower rudder on, under `<name>-ventral` (to drop); the XLR99's exit `<name>-nozzle` (local -Z along the
    exhaust: x15_clips' flame); `<name>-gear` empty (the model's gear isn't hidden: x15_landed lowers it)."""
    import common
    objs = _x15_load(col, "NB52_Root")
    root = common.empty(name, col, parent)
    r = objs["X15_Root"]
    r.parent = root
    r.matrix_parent_inverse.identity()
    r.matrix_basis = Matrix.Translation(X15_AT)
    common.empty(f"{name}-gear", col, root)
    v = common.empty(f"{name}-ventral", col, root)
    bpy.context.view_layer.update()
    rl = objs["X15_Rudder_Lower"]
    m = rl.matrix_world.copy()
    rl.parent = v
    rl.matrix_parent_inverse.identity()
    rl.matrix_world = m
    for n, o in objs.items():
        o.name = f"{name}-nozzle" if n == "X15_Exit_XLR99" else f"{name}-model-{n}"
    bpy.context.view_layer.update()
    return root


def x15_landed(name="x15"):
    """The model's gear down and locked, the flaps down (its poses.x15_landed; the clips hide the lower rudder)."""
    def w(n, d):
        bpy.data.objects[f"{name}-model-{n}"].rotation_axis_angle[0] = math.radians(d)
    for n in ("X15_SkidStrut_R", "X15_SkidStrut_L", "X15_NoseGear"):
        w(n, bpy.data.objects[f"{name}-model-{n}"]["deploy_deg"])
    for n in ("X15_NoseDoor_R", "X15_NoseDoor_L"):
        w(n, 95.0)
    for n in ("X15_Flap_R", "X15_Flap_L"):
        w(n, 40.0)
    bpy.context.view_layer.update()


def b52(col, parent=None, name="b52"):
    """x15.b52 with the model: `<name>` at its frame (+X forward), the NB-52B (`NB52_Root`) under it, its gear down;
    `<name>-pylon` placed so x15_clips' carrier (the X-15's root 1.0 m below it) seats the X-15 on the model's
    `NB52_Seat_X15`; `<name>-engine-...` empties 2.8 m ahead of each J57's exit (x15_clips' smoke trails)."""
    import common
    objs = _x15_load(col, "X15_Root")
    root = common.empty(name, col, parent)
    r = objs["NB52_Root"]
    r.parent = root
    r.matrix_parent_inverse.identity()
    r.matrix_basis = Matrix.Translation(NB52_AT)
    bpy.context.view_layer.update()
    seat = root.matrix_world.inverted() @ objs["NB52_Seat_X15"].matrix_world
    py = common.empty(f"{name}-pylon", col, root)
    py.matrix_basis = seat @ Matrix.Translation(X15_AT).inverted() @ Matrix.Translation((0, 0, 1.0))
    for n, o in objs.items():
        if n.startswith("NB52_Exit_J57_"):
            p = root.matrix_world.inverted() @ o.matrix_world.translation
            common.empty(f"{name}-engine-{n[14:]}", col, root, (p.x + 2.8, p.y, p.z))
    for n, o in objs.items():
        o.name = f"{name}-model-{n}"
    bpy.context.view_layer.update()
    return root


def b52_gear(t, name="b52"):
    """t 0 down .. 1 retracted (the model's poses.nb_gear)."""
    def w(n, d):
        bpy.data.objects[f"{name}-model-{n}"].rotation_axis_angle[0] = math.radians(d)
    for k in ("FR", "FL", "AR", "AL"):
        w(f"NB52_Gear_{k}", 90.0 * t)
        w(f"NB52_Truck_{k}", 90.0 * t * (1 if k.endswith("L") else -1))
    for n in ("R", "L"):
        w(f"NB52_Outrigger_{n}", 95.0 * t)
    bpy.context.view_layer.update()


# --- the E-154 and its Tu-95K -------------------------------------------------------------------------------------------------

E154_AT = (-0.4, 0.0, 0.04)     # E154_Root in e154.e154's frame: the nose at 8.6, the wheels' bottom at -1.58 with the gear
                                # down (x15_clips' landing z_rest)
TU95_AT = (1.6, 0.0, -2.9)      # TU95_Root (its z 0 the ground) in e154.tu95's frame: the ground at -2.9 (the takeoff's z0),
                                # the seat over the old pylon's x
TU95_PROP_STEP = 50.0           # degrees a frame the propellers turn (front and rear halves counter-rotating)


def _e154_load(col, drop):
    with bpy.data.libraries.load(str(E154), link=False) as (src, dst):
        dst.objects = list(src.objects)
    objs = {o.name: o for o in dst.objects}
    for o in objs.values():
        col.objects.link(o)
    _v7_remove(objs, drop)
    return objs


def e154(col, parent=None, name="x15"):
    """e154.e154 with the model: `<name>` at its frame (+X forward, +Z up), the E-154 (`E154_Root`) under it, its gear
    up; its four chambers' exits `<name>-nozzle`, `-nozzle1..3` (local -Z along the exhaust: x15_clips' flames; the
    model's exit empties sit at twice their chambers' offsets, their parents' inverse missing: set here, so they land
    on the chambers' exits); `<name>-gear` and `<name>-ventral` empties (e154_gear moves the model's)."""
    import common
    objs = _e154_load(col, "TU95_Root")
    root = common.empty(name, col, parent)
    r = objs["E154_Root"]
    r.parent = root
    r.matrix_parent_inverse.identity()
    r.matrix_basis = Matrix.Translation(E154_AT)
    common.empty(f"{name}-gear", col, root)
    common.empty(f"{name}-ventral", col, root)
    bpy.context.view_layer.update()
    for k, c in enumerate(("UL", "UR", "LL", "LR")):
        ex = objs[f"E154_Exit_Chamber_{c}"]
        ex.matrix_parent_inverse = objs[f"E154_Chamber_{c}"].matrix_basis.inverted()
        ex.name = f"{name}-nozzle{k}" if k else f"{name}-nozzle"
        objs.pop(f"E154_Exit_Chamber_{c}")
    for n, o in objs.items():
        o.name = f"{name}-model-{n}"
    bpy.context.view_layer.update()
    return root


def e154_gear(t, name="x15", frame=None):
    """The model's gear from up (0) to down and locked (1), its ventral fin folding with it (its poses.e_gear,
    e_ventral); keyed at `frame`."""
    def w(n, d):
        o = bpy.data.objects[f"{name}-model-{n}"]
        o.rotation_axis_angle[0] = math.radians(d)
        if frame is not None:
            o.keyframe_insert("rotation_axis_angle", index=0, frame=frame)
    for n in ("E154_MainGear_R", "E154_MainGear_L", "E154_NoseGear"):
        w(n, bpy.data.objects[f"{name}-model-{n}"]["deploy_deg"] * t)
    for s in ("R", "L"):
        w(f"E154_NoseDoor_{s}", 95.0 * min(1.0, t * 2.0))
        w(f"E154_InnerDoor_{s}", 95.0 * min(1.0, 4.0 * t * (1.0 - t) * 1.6))
    w("E154_Ventral", bpy.data.objects[f"{name}-model-E154_Ventral"]["fold_deg"] * t)
    bpy.context.view_layer.update()


def tu95(col, parent=None, name="b52"):
    """e154.tu95 with the model: `<name>` at its frame (+X forward), the Tu-95K (`TU95_Root`) under it, its gear down,
    its bay doors open and the cradle at the carry height (the model's poses.carry); `<name>-pylon` placed so
    x15_clips' carrier (the E-154's root 0.7 m below it) seats the E-154 on `TU95_Seat_E154`; `<name>-engine-...`
    empties 2.8 m ahead of each turboprop's exit (the smoke trails); the propellers turning (keyed, extrapolated)."""
    import common
    objs = _e154_load(col, "E154_Root")
    root = common.empty(name, col, parent)
    r = objs["TU95_Root"]
    r.parent = root
    r.matrix_parent_inverse.identity()
    r.matrix_basis = Matrix.Translation(TU95_AT)
    for n in ("TU95_BayDoor_R", "TU95_BayDoor_L"):
        objs[n].rotation_axis_angle[0] = math.radians(objs[n]["open_deg"])
    bpy.context.view_layer.update()
    seat = root.matrix_world.inverted() @ objs["TU95_Seat_E154"].matrix_world
    py = common.empty(f"{name}-pylon", col, root)
    py.matrix_basis = seat @ Matrix.Translation(E154_AT).inverted() @ Matrix.Translation((0, 0, 0.7))
    for n, o in objs.items():
        if n.startswith("TU95_Exit_Engine_"):
            p = root.matrix_world.inverted() @ o.matrix_world.translation
            common.empty(f"{name}-engine-{n[17:]}", col, root, (p.x + 2.8, p.y, p.z))
        if n.startswith("TU95_Prop_"):
            for f in (0, 1):
                o.rotation_axis_angle[0] = math.radians(TU95_PROP_STEP * f * o.get("spin_sign", 1.0))
                o.keyframe_insert("rotation_axis_angle", index=0, frame=f)
            import puffs
            for fc in puffs._fcurves(o):
                fc.extrapolation = "LINEAR"
                for kp in fc.keyframe_points:
                    kp.interpolation = "LINEAR"
    for n, o in objs.items():
        o.name = f"{name}-model-{n}"
    bpy.context.view_layer.update()
    return root


def tu95_gear(t, name="b52"):
    """t 0 down .. 1 retracted, its doors shut at the end (the model's poses.tu_gear)."""
    def w(n, d):
        bpy.data.objects[f"{name}-model-{n}"].rotation_axis_angle[0] = math.radians(d)
    for n in ("TU95_MainGear_R", "TU95_MainGear_L", "TU95_NoseGear"):
        w(n, bpy.data.objects[f"{name}-model-{n}"]["retract_deg"] * t)
    for s in ("R", "L"):
        w(f"TU95_Bogie_{s}", -bpy.data.objects[f"{name}-model-TU95_MainGear_{s}"]["retract_deg"] * t)
    shut = 0.0 if t < 0.85 else (t - 0.85) / 0.15
    for n in ("TU95_NoseDoor_R", "TU95_NoseDoor_L", "TU95_PodDoor_RO", "TU95_PodDoor_RI", "TU95_PodDoor_LO", "TU95_PodDoor_LI"):
        w(n, bpy.data.objects[f"{name}-model-{n}"]["max_deg"] * shut)
    bpy.context.view_layer.update()


# --- the Gemini Agena Target ------------------------------------------------------------------------------------------------

GATV_DOCK = 28.207              # the docked Gemini's nose face in the model's frame (rigidized; its PAYLOAD_INTERFACE)
GATV_AT = 7.44 - GATV_DOCK      # GT_Root along gemini.agena_target's +Z: gemini_space docks the nose 0.2 m inside our
                                # cone's tip (7.25), the model Gemini's nose 0.01 m longer than CAP_H: there it meets the cone
GATV_HIDE = ("GT_BoosterAdapter", "GT_Shroud_A", "GT_Shroud_B")
GATV_PROPS = ("GT_IndexBar", "GT_IndexBar_Bar")
GATV_LIGHTS = ("GT_LightAcq", "GT_LightApproach", "GT_LightRunning")
GATV_LAMPS = ("DOCK", "RIGID", "PWR", "MAIN_R", "MAIN", "ARMED", "SEC_HI", "SEC_LO", "ATT")


def _gatv_mats(name):
    return {s.material for o in bpy.data.objects if o.name.startswith(f"{name}-model-") for s in o.material_slots if s.material}


def gatv_lights(on, panel=(), name="tv", frame=None):
    """The running, acquisition and approach lights, and the status panel's lamps (`panel`: the lit ones; the
    model's poses.lights), keyed at `frame`."""
    def put(sock, v):
        sock.default_value = v
        if frame is not None:
            sock.keyframe_insert("default_value", frame=frame)
    for m in _gatv_mats(name):
        nt = m.node_tree if m.use_nodes else None
        if nt is None:
            continue
        if any(m.name.startswith(k) for k in GATV_LIGHTS) and nt.nodes.get("On") is not None:
            put(nt.nodes["On"].outputs[0], 1.0 if on else 0.0)
        for lp in GATV_LAMPS:
            n = nt.nodes.get("Lamp_" + lp)
            if n is not None and n.type == "VALUE":
                put(n.outputs[0], 1.0 if lp in panel else 0.0)
        n = nt.nodes.get("Backlight")
        if n is not None and n.type == "VALUE":
            put(n.outputs[0], 1.0 if panel else 0.0)


def gatv(col, parent=None, name="tv", pose="orbit"):
    """gemini.agena_target with the model: `<name>` at its frame (+Z to the docking cone), the GATV (`GT_Root`) under it
    in the model's orbit pose (its shroud and booster adapter gone, the boom out, the acquisition lights out; "approach"
    with its lights on; "docked" with the cone rigidized, the latches in, the index bar out and DOCK / RIGID lit), objects
    `<name>-model-GT_...`, the main engine's exit `<name>-engine` (gemini_space's insertion flame)."""
    import common
    with bpy.data.libraries.load(str(GATV), link=False) as (src, dst):
        dst.objects = list(src.objects)
    objs = {o.name: o for o in dst.objects}
    for o in objs.values():
        col.objects.link(o)
    root = common.empty(name, col, parent)
    r = objs["GT_Root"]
    r.parent = root
    r.matrix_parent_inverse.identity()
    r.matrix_basis = Matrix.Translation((0, 0, GATV_AT))
    for n in GATV_HIDE + (GATV_PROPS if pose != "docked" else ()):
        if n in objs:
            objs[n].hide_render = objs[n].hide_viewport = True
    for n in ("GT_Boom", "GT_Boom_Tip"):
        o = objs.get(n)
        if o is not None:
            o.location = Vector(o["_rest_loc"]) + Vector((o["extend_m"], 0, 0))
    if pose in ("orbit", "approach"):
        for n in ("GT_AcqLight_1", "GT_AcqLight_2"):
            objs[n].rotation_axis_angle[0] = math.radians(objs[n]["deploy_deg"])
    if pose == "docked":
        c = objs["GT_TDA_Cone"]
        c.location = Vector(c["_rest_loc"]) + Vector((0, 0, c["rigidize_dz"]))
        for k in (1, 2, 3):
            objs[f"GT_Latch_{k}"].rotation_axis_angle[0] = math.radians(objs[f"GT_Latch_{k}"]["latch_deg"])
        hb = objs["GT_IndexBar"]
        hb.location = Vector(hb["_rest_loc"]) + Vector((0, 0, -0.1524))
        b = objs.get("GT_IndexBar_Bar")
        if b is not None:
            b.location = Vector(b["_rest_loc"]) + Vector((b["extend_m"], 0, 0))
    for n, o in objs.items():
        o.name = f"{name}-engine" if n == "GT_Exit_Main" else f"{name}-model-{n}"
    if pose == "approach":
        gatv_lights(True, ("PWR", "MAIN", "SEC_HI", "SEC_LO", "ATT"), name)
    elif pose == "docked":
        gatv_lights(True, ("DOCK", "RIGID", "PWR", "MAIN", "SEC_HI", "SEC_LO", "ATT"), name)
    else:
        gatv_lights(False, (), name)
    bpy.context.view_layer.update()
    return root


def gatv_dock(f, gap, latched, name="tv"):
    """gemini_space.build_docking's frame `f` with the model: the docking cone pushed home by the nose over its last
    15 cm (`gap`, the nose short of docked), the latches closing and DOCK lit once `latched`, RIGID once also home."""
    c = bpy.data.objects.get(f"{name}-model-GT_TDA_Cone")
    if c is None:
        return
    home = 1.0 - min(1.0, max(0.0, gap) / abs(c["rigidize_dz"]))
    c.location = Vector(c["_rest_loc"]) + Vector((0, 0, c["rigidize_dz"] * home))
    c.keyframe_insert("location", frame=f)
    for k in (1, 2, 3):
        o = bpy.data.objects[f"{name}-model-GT_Latch_{k}"]
        o.rotation_axis_angle[0] = math.radians(o["latch_deg"]) if latched else 0.0
        o.keyframe_insert("rotation_axis_angle", index=0, frame=f)
    lit = ("PWR", "MAIN", "SEC_HI", "SEC_LO", "ATT") + (("DOCK",) if latched else ()) + (("RIGID",) if latched and home >= 1.0 else ())
    gatv_lights(True, lit, name, f)


# --- the Gemini lunar proposals --------------------------------------------------------------------------------------------

GLP_AD = 1.65                   # the LPM's (and EOR's) launch adapter: its base (the stack's tail) to the open end
GLP_CR = 0.30                   # the Centaur spacer ring under it
GLP_CAP_Z = 29.39               # the Titan-II-Gemini model's capsule origin (its heat shield) in the Titan frame
GLP_GEMINI = {"lpm": -26.772, "da": -24.8, "eor": -24.2304}     # its PAYLOAD_INTERFACE's gemini_dz per craft
GLP_ROOTS = ("LPM_Root", "DA_Root", "EOR_Root", "TUG_Root")


def glp_gemini_z(kind):
    """Where gemini.build's root goes in a craft's frame (its heat shield on the craft's seat ring)."""
    import gemini
    return GLP_CAP_Z + GLP_GEMINI[kind] - gemini.CAPSULE_AT


def _glp_load(col, keep):
    with bpy.data.libraries.load(str(GLP), link=False) as (src, dst):
        dst.objects = list(src.objects)
    objs = {o.name: o for o in dst.objects}
    for o in objs.values():
        col.objects.link(o)
    for r in GLP_ROOTS:
        if r != keep:
            _v7_remove(objs, r)
    return objs


def _glp_root(col, parent, name, objs, top):
    import common
    root = common.empty(name, col, parent)
    r = objs[top]
    r.parent = root
    r.matrix_parent_inverse.identity()
    r.matrix_basis = Matrix()
    return root


def _glp_keep(o, holder, at):
    """`o` (a launch adapter, a spacer) moved to `holder` (the rocket's or the stage's empty) at `at` there: it stays."""
    o.parent = holder
    o.matrix_parent_inverse.identity()
    o.matrix_basis = Matrix.Translation(at)


def lpm(col, parent=None, name="lpm", holder=None, at=(0, 0, 0), centaur=False):
    """lunar_gemini.lpm with the model: `<name>` at the module's open end (+Z to Gemini), objects `<name>-model-LPM_...`, the
    engine's exit `<name>-engine`. Its launch adapter (on the Centaur's spacer ring if `centaur`) goes to `holder` at `at`
    (the rocket's payload empty, or the Centaur: it stays there); without a holder it is left out (in orbit)."""
    objs = _glp_load(col, "LPM_Root")
    root = _glp_root(col, parent, name, objs, "LPM_Root")
    ad, ring = objs["LPM_Adapter"], objs["LPM_CentaurRing"]
    if holder is None:
        for o in (ad, ring):
            bpy.data.objects.remove(o, do_unlink=True)
        objs.pop("LPM_Adapter")
        objs.pop("LPM_CentaurRing")
    else:
        _glp_keep(ad, holder, Vector(at) + Vector((0, 0, GLP_CR if centaur else 0.0)))
        if centaur:
            ring.hide_render = ring.hide_viewport = False
            _glp_keep(ring, holder, Vector(at))          # (under the adapter, on the Centaur: it stood on the adapter's top, inside
            #                                              the module, a 0.3 m gap under the adapter; the user, 2026-12-10)
        else:
            bpy.data.objects.remove(ring, do_unlink=True)
            objs.pop("LPM_CentaurRing")
    for n, o in objs.items():
        o.name = f"{name}-engine" if n == "LPM_EngineExit" else f"{name}-model-{n}"
    bpy.context.view_layer.update()
    return root


GLP_YAW = math.pi               # the EOR model turned about its axis: its bay opens on the stack's -X (where our clips' lander
                                # leaves: up in their views), Gemini turned with it (its hatches toward the bay, as the model's)
LL_LIFT = 0.30                  # the lander alone: its deck's underside 0.30 m up, its seat's cushion where our seat was
LL_SEAT = (0.02, 0.0, 0.30)     # `ll-seat` in the lander's frame (the walkers sit 0.1 m above it)
LL_FACE = 0.0                   # the lander alone turned about its axis (the pilot faces its -X)
LL_PILOT = 0.0                  # the pilot turned about the lander's axis in eor_space (to face its console)


def _glp_subtree_only(objs, top):
    keep = {objs[top]} | set(objs[top].children_recursive)
    for n in [n for n, o in objs.items() if o not in keep]:
        bpy.data.objects.remove(objs.pop(n), do_unlink=True)


def _ll_setup(objs, col, name, legs, canopy):
    import common
    ll = objs["LL_Lander"]
    common.empty(f"{name}-seat", col, ll, LL_SEAT)
    for k in (1, 2, 3, 4):
        o = objs[f"LL_Leg_{k}"]
        o.rotation_axis_angle[0] = math.radians(o["deploy_deg"] * legs)
    c = objs["LL_Canopy"]
    c.rotation_axis_angle[0] = math.radians(c["open_deg"] * canopy)
    objs["LL_EngineExit"].name = f"{name}-engine"
    objs.pop("LL_EngineExit")


def langley(col, parent=None, name="ll", legs=1.0, canopy=0.0):
    """lunar_gemini.langley with the model: `<name>` under it the lander upright (its deck LL_LIFT up), legs out (`legs`),
    canopy shut (`canopy`), `<name>-seat`, the engine's exit `<name>-engine`, objects `<name>-model-LL_...`."""
    import common
    objs = _glp_load(col, "EOR_Root")
    _glp_subtree_only(objs, "LL_Lander")
    root = common.empty(name, col, parent)
    ll = objs["LL_Lander"]
    ll.parent = root
    ll.matrix_parent_inverse.identity()
    ll.matrix_basis = Matrix.Translation((0, 0, LL_LIFT)) @ Matrix.Rotation(LL_FACE, 4, "Z")
    _ll_setup(objs, col, name, legs, canopy)
    for n, o in objs.items():
        o.name = f"{name}-model-{n}"
    bpy.context.view_layer.update()
    return root


def eor(col, parent=None, name="eor", lander=True, holder=None):
    """lunar_gemini.eor with the model (without Gemini): `<name>` at the skirt's open end, the stack turned by GLP_YAW;
    `<name>-trunk` holding the skirt, bay and service module (let go as one), the engine's exit `<name>-engine`; the launch
    adapter to `holder` (it stays on the rocket; none: left out). With `lander`, the Langley lander stowed in its bay under
    `ll` (legs folded, canopy shut; `ll-seat`, `ll-engine`), else left out; the doors shut (eor_doors)."""
    import common
    objs = _glp_load(col, "EOR_Root")
    root = _glp_root(col, parent, name, objs, "EOR_Root")
    objs["EOR_Root"].matrix_basis = Matrix.Rotation(GLP_YAW, 4, "Z")
    bpy.context.view_layer.update()
    ad = objs["EOR_Adapter"]
    if holder is None:
        bpy.data.objects.remove(objs.pop("EOR_Adapter"), do_unlink=True)
    else:
        _glp_keep(ad, holder, (0, 0, 0))
    trunk = common.empty(f"{name}-trunk", col, root)
    bpy.context.view_layer.update()                    # (the trunk's world known: built on the rocket, off the origin, the
    tr = objs["EOR_Trunk"]                             # trunk took that offset twice, 25 m up: 2026-12-10, as _glp_hold's)
    m = tr.matrix_world.copy()
    tr.parent = trunk
    tr.matrix_parent_inverse.identity()
    tr.matrix_world = m
    ll = objs["LL_Lander"]
    if lander:
        e = common.empty("ll", col, root)
        bpy.context.view_layer.update()
        e.matrix_world = ll.matrix_world.copy()
        ll.parent = e
        ll.matrix_parent_inverse.identity()
        ll.matrix_basis = Matrix()
        _ll_setup(objs, col, "ll", 0.0, 0.0)
    else:
        for o in [ll] + list(ll.children_recursive):
            objs.pop(o.name)
            bpy.data.objects.remove(o, do_unlink=True)
    for n, o in objs.items():
        if n.startswith("LL_"):
            o.name = f"ll-model-{n}"
        else:
            o.name = f"{name}-engine" if n == "EOR_EngineExit" else f"{name}-model-{n}"
    bpy.context.view_layer.update()
    return root


def eor_doors(u, name="eor", frame=None):
    for k in (1, 2):
        o = bpy.data.objects.get(f"{name}-model-EOR_Door_{k}")
        if o is None:
            return
        o.rotation_axis_angle[0] = math.radians(o["open_deg"] * u)
        if frame is not None:
            o.keyframe_insert("rotation_axis_angle", index=0, frame=frame)


DA_SPLIT = 1.981                # the direct-ascent craft: the landing module's top (the ascent module's base)
DA_AD = 2.30                    # its launch adapter's height (onto the Titan IIIC's core)
DA_RM = 4.999                   # its retrograde module's length (the hydrogen stage under it)
DA_FOOT = 1.049                 # its pads' soles below the landing module's base, the legs out


def _glp_hold(col, root, o, name):
    import common
    e = common.empty(name, col, root)
    bpy.context.view_layer.update()                    # (e's world known: else a part of a craft built on the rocket, off the
    m = o.matrix_world.copy()                          # origin, took that offset twice: the landing module 30 m up, 2026-12-09)
    o.parent = e
    o.matrix_parent_inverse.identity()
    o.matrix_world = m
    return e


def direct(col, parent=None, name="gd", legs=0.0, retro=False, holder=None):
    """lunar_gemini.direct with the model (without Gemini): `<name>` at the landing module's base; `<name>-landing` holding
    it and its legs (out by `legs`), its engine's exit `<name>-engine`; `<name>-ascent` (at DA_SPLIT) holding the ascent
    module, its exit `<name>-asc-engine`; with `retro` the retrograde module under `hs` (its exits `hs-engine0/1`), else
    left out; the launch adapter (under the retrograde module, or the landing module) to `holder` at its origin (it stays
    on the rocket; none: left out)."""
    import common
    objs = _glp_load(col, "DA_Root")
    root = _glp_root(col, parent, name, objs, "DA_Root")
    bpy.context.view_layer.update()
    _glp_hold(col, root, objs["DA_LandingModule"], f"{name}-landing")
    asc = _glp_hold(col, root, objs["DA_AscentModule"], f"{name}-ascent")
    asc.location = (0, 0, DA_SPLIT)
    objs["DA_AscentModule"].matrix_basis = Matrix()
    for k in (1, 2, 3, 4):
        o = objs[f"DA_Leg_{k}"]
        o.rotation_axis_angle[0] = math.radians(o["deploy_deg"] * legs)
    rm, ad = objs["DA_RetroModule"], objs["DA_Adapter"]
    if retro:
        _glp_hold(col, root, rm, "hs")
        objs["DA_RetroExit_1"].name, objs["DA_RetroExit_2"].name = "hs-engine0", "hs-engine1"
        objs.pop("DA_RetroExit_1")
        objs.pop("DA_RetroExit_2")
    else:
        for o in [rm] + list(rm.children_recursive):
            objs.pop(o.name)
            bpy.data.objects.remove(o, do_unlink=True)
    if holder is None:
        bpy.data.objects.remove(objs.pop("DA_Adapter"), do_unlink=True)
    else:
        _glp_keep(ad, holder, (0, 0, 0))
    for n, o in objs.items():
        o.name = {"DA_LandingExit": f"{name}-engine", "DA_AscentExit": f"{name}-asc-engine"}.get(n, f"{name}-model-{n}")
    bpy.context.view_layer.update()
    return root


TUG_DOCK = 3.25 - 0.56          # the tug's docked Gemini's nose above the IU's top (its cone's lip less the nose's depth in it)


def tug(col, stage4, iu_top, name="sat1"):
    """saturn1's "1b-tug" nose with the model: our ring and cone hidden, the model's adapter and docking cone (`TUG_Root`) on
    the IU's top under `stage4`; its nose halves under our `-adapter` (tug_space's deployment pushes that off; tug_open
    swings them open), objects `<name>-tug-model-TUG_...`."""
    objs = _glp_load(col, "TUG_Root")
    r = objs["TUG_Root"]
    r.parent = stage4
    r.matrix_parent_inverse.identity()
    r.matrix_basis = Matrix.Translation((0, 0, iu_top))
    bpy.context.view_layer.update()
    ad = bpy.data.objects[f"{name}-adapter"]
    ad.hide_render = True
    bpy.data.objects[f"{name}-tug-ring"].hide_render = True
    for k in (1, 2):
        h = objs[f"TUG_Nose_{k}"]
        m = h.matrix_world.copy()
        h.parent = ad
        h.matrix_parent_inverse.identity()
        h.matrix_world = m
    for n, o in objs.items():
        o.name = f"{name}-tug-model-{n}"
    bpy.context.view_layer.update()


def tug_open(u, name="sat1", frame=None):
    for k in (1, 2):
        o = bpy.data.objects.get(f"{name}-tug-model-TUG_Nose_{k}")
        if o is None:
            return
        o.rotation_axis_angle[0] = math.radians(o["open_deg"] * u)
        if frame is not None:
            o.keyframe_insert("rotation_axis_angle", index=0, frame=frame)


# --- the Voskhod (Voskhod 2 with Volga, Voskhod 1) on the R-7 Molniya's Block I ------------------------------------------

VOSKHOD = MODELS / "voskhod" / "voskhod_cache.blend"
VOSKHOD_ON = bool(os.environ.get("LW_VOSKHOD_MODEL", "1")) and MOLNIYA_ON
VH_SP = 37.49               # the ship's separation plane (the PO's flange, on the adapter; the model's z, the R-7 datum)
VH_SA_C = 39.26             # the sphere's centre
VH_TDU_EXIT = 36.19         # the TDU's exit
VH_FRONT_PHI = 270.0        # Volga, hatch No. 3 and the fairing's blister (the model's front, -Y)
VH_PO = ["VH_PO"] + [f"VH_Clamp_{k}" for k in range(1, 5)]
VH_SA = ["VH_SA", "VH_Antennas", "VH_HatchFrame", "VH_Hatch", "VH_Hatch_3KV", "VH_Retro", "VH_Volga_Base", "VH_Volga",
         "VH_Volga_Top", "VH_Volga_Lid", "VH_Volga_Camera"]
VH_ONLY_3KD = ["VH_Volga_Base", "VH_Volga", "VH_Volga_Top", "VH_Volga_Lid", "VH_Volga_Camera", "VH_HatchFrame", "VH_Hatch"]


def _vh_put(names, holder, prefix, path=None):
    """The Voskhod model's (or `path`'s) `names` (appended, parents among them kept) under `holder` (the model's frame),
    each where it is in the model; returns {name: object}."""
    col = holder.users_collection[0]
    p = append(path or VOSKHOD, names, prefix)
    for o in p.values():
        col.objects.link(o)
    def model_frame(o):                                 # (an appended object's matrix_world leaves its parents out)
        return model_frame(o.parent) @ o.matrix_parent_inverse @ o.matrix_basis if o.parent else o.matrix_basis.copy()

    orphans = []
    for o in p.values():
        if o.parent not in p.values():
            if o.parent is not None:
                orphans.append(o.parent)
            m = model_frame(o)
            o.parent = holder
            o.matrix_parent_inverse.identity()
            o.matrix_basis = m
    names = set()
    for r in orphans:                                   # (the source's VH_Ship and VH_Root, in no scene)
        while r is not None:
            names.add(r.name)
            r = r.parent
    for n in names:
        r = bpy.data.objects.get(n)
        if r is not None and not r.users_collection:
            bpy.data.objects.remove(r)
    return p


def voskhod(name, root, sphere, module, kd):
    """vostok_ship.build's Voskhod with the model's: our meshes hidden, the instrument module (its clamps following our
    straps, `_drive_clamp`) under our `-module`, the sphere with its antennas, hatch, backup retro and Volga under our
    `-sphere`, the sphere's centre on ours, both turned so the front (Volga, hatch No. 3) is where our hatch is
    (`root["lw_model_yaw"]`); the backup retro (`<name>-sphere-backup-model`) under our `-backup`; Voskhod 1's entry hatch
    under our `-hatch`. `kd` (Voskhod 2, our "airlock"): Volga deployed with its camera out, our `-airlock` moved onto
    it (its mouth, our z 2.35, on the model's top ring); else Voskhod 1 (no Volga). Our TDU on the model's."""
    import common
    for o in root.children_recursive:
        if o.type == "MESH":
            o.hide_render = True
    col = root.users_collection[0]
    h = bpy.data.objects[f"{name}-hatch"]
    yaw = math.atan2(h.location.y, h.location.x) - math.radians(VH_FRONT_PHI)
    zc = sphere.location.z
    hm = common.empty(f"{name}-module-vh", col, module, (0, 0, zc - (VH_SA_C - VH_SP) - VH_SP))
    hm.rotation_euler = (0, 0, yaw)
    hs = common.empty(f"{name}-sphere-vh", col, sphere, (0, 0, -VH_SA_C))
    hs.rotation_euler = (0, 0, yaw)
    p = _vh_put(VH_PO, hm, f"{name}-module-model-")
    q = _vh_put(VH_SA, hs, f"{name}-sphere-model-")
    for n in VH_ONLY_3KD:
        q[n].hide_render = not kd
    q["VH_Hatch_3KV"].hide_render = kd
    for k in range(4):
        _drive_clamp(p[f"VH_Clamp_{k + 1}"], bpy.data.objects[f"{name}-strap{k}"])
    bpy.data.objects[f"{name}-tdu"].location = (0, 0, zc - (VH_SA_C - VH_TDU_EXIT) + 0.45)
    if kd:
        v = q["VH_Volga"]
        v["deploy"] = 1.0
        if v.data.shape_keys:                           # (the model's poses set the key itself; the material reads `deploy`)
            v.data.shape_keys.key_blocks["deploy"].value = 1.0
        cam = q["VH_Volga_Camera"]
        cam.rotation_axis_angle[0] = math.radians(cam["open_deg"])
    bpy.context.view_layer.update()
    for o, holder in ((q["VH_Hatch_3KV"], h), (q["VH_Retro"], bpy.data.objects.get(f"{name}-backup"))):
        if holder is not None:
            m = o.matrix_world.copy()
            o.parent = holder
            o.matrix_parent_inverse.identity()
            o.matrix_world = m
    q["VH_Retro"].name = f"{name}-sphere-backup-model"
    al = bpy.data.objects.get(f"{name}-airlock")
    if kd and al is not None:
        top = q["VH_Volga_Top"]
        zt = max(v.co.z for v in top.data.vertices)
        rot = q["VH_Volga_Base"].matrix_world.to_3x3().normalized()
        mouth = top.matrix_world @ Vector((0, 0, zt))
        al.matrix_world = Matrix.Translation(mouth - rot @ Vector((0, 0, 2.35))) @ rot.to_4x4()
    root["lw_model_yaw"] = yaw
    bpy.context.view_layer.update()


def voskhod_lid(u, frame=None, name="vostok"):
    """Volga's outer hatch open by `u` (0 shut, 1 its `open_deg`); False without the model."""
    o = bpy.data.objects.get(f"{name}-sphere-model-VH_Volga_Lid")
    if o is None:
        return False
    o.rotation_axis_angle[0] = math.radians(o["open_deg"] * u)
    if frame is not None:
        o.keyframe_insert("rotation_axis_angle", index=0, frame=frame)
    return True


def voskhod_char(v, frame=None, name="vostok"):
    """The sphere's re-entry char (0 clean, 1 burnt; its hatch, frame and antennas follow by the model's drivers)."""
    sa = bpy.data.objects.get(f"{name}-sphere-model-VH_SA")
    if sa is None:
        return
    sa["char"] = float(v)
    if frame is not None:
        sa.keyframe_insert('["char"]', frame=frame)


def voskhod_upper(name, yaw, kd):
    """r7.py's "voskhod" upper with the model's: our Block I (`-blocke`) and fairing halves hidden; R7-Molniya's Block I
    with its verniers and its three aft segments (`molniya_tails`) and the Voskhod's adapter under `-blocke`; its fairing
    (Voskhod 2's front half with the blister for `kd`, else Voskhod 1's) under `-vfairing-mo` there (vostok_flight's
    deployment removes `r7-vfairing*`). The Block I's chamber moved onto its exits, as `molniya_upper`'s."""
    be = bpy.data.objects[f"{name}-blocke"]
    z0 = be.location.z
    _mo_hide(be)
    _mo_put(MO_BLOCKI_PARTS[:-1] + MO_TAILS, _mo_holder(be, z0, yaw, f"{name}-blocke-mo"), f"{name}-mo-")
    ch = bpy.data.objects[f"{name}-blocke-chamber"]
    ch.location = (0, 0, MO_BLOCKI_EXIT - z0)
    ch["lw_exits"] = [(MO_BLOCKI_XY * dx, MO_BLOCKI_XY * dy) for dx, dy in ((1, 1), (-1, 1), (-1, -1), (1, -1))]
    ch["lw_nozzle_r"] = MO_BLOCKI_NOZZLE_R
    _vh_put(["VH_Adapter"], _mo_holder(be, z0, yaw, f"{name}-blocke-vh"), f"{name}-blocke-model-")
    halves = ["VH_Fairing_F" if kd else "VH_Fairing_F_3KV", "VH_Fairing_B"]
    for o in _vh_put(halves, _mo_holder(be, z0, yaw, f"{name}-vfairing-mo"), f"{name}-vfairing-model-").values():
        o.hide_render = False


# --- the L3: the LK (lunar, and the T2K), the Soyuz-L's adapter and fairing, the LOK ------------------------------------

L3LK = MODELS / "l3" / "l3_cache.blend"
L3LK_ON = bool(os.environ.get("LW_L3_MODEL", "1")) and MOLNIYA_ON
LKM_AD = 0.82               # LK_Root's height in the cache (on its adapter, over the Block I's top)
LKM_SEP = 0.78              # the Block E's base (the separation plane) above LK_Root (the landing unit's bottom ring)
LKM_PLATE = 4.15            # the Kontakt plate's top above LK_Root
LKM_YAW = math.radians(70.0)    # the model's hatch (+X) turned to our LK's hatch
LKM_BI_TOP = 35.19          # the Block I's top in R7-Molniya's frame (LK_FairingRoot's origin)
LKM_LUNAR = [f"LK_Leg_{k}" for k in range(1, 5)] + [f"LK_Brace_{k}_{p}" for k in range(1, 5) for p in ("Cyl", "Rod")] \
    + ["LK_Dish_1", "LK_Dish_2", "LK_Ladder"]
LKM_LPU = ["LK_LPU"] + LKM_LUNAR
LKM_ASC = ["LK_BlockE", "LK_Cabin", "LK_Cabin_Hatch"]
LKM_MAIN = -0.42            # the Block E's main exit below LK_Root; the backups' 0.14 higher, 0.47 out on +-Y
LKM_BACKUP = (0.47, -0.28)
LOKM_REST_Y = 5.0           # the LOK beside the LK in the cache
LOKM_AT = 1.58              # our LOK root (the service module's aft end) above LOK_Root (the engine unit's aft rim)
LOKM_DM, LOKM_OM = 4.33, 6.33   # the descent and orbital modules' bases above LOK_Root
LOKM_EXIT = 0.06            # the main engine's exits above LOK_Root
LOKM_TIP = 10.06            # the probe's tip, extended, above LOK_Root
LOKM_PAO = ["LOK_PAO", "LOK_EVABoom", "LOK_PAO_Antenna"]
LOKM_OM_PARTS = ["LOK_OM", "LOK_OM_Hatch", "LOK_Probe", "LOK_SKG3"]


def lk_model(root, name, legs):
    """lk.build's LK with the model's (`<name>-lk-LK_...`): our meshes hidden; the landing unit (with the legs, braces,
    dishes and ladder for `legs`, out at their deployed angles, else hidden: the T2K) under our `-lpu`, the Block E and the
    cabin under our `-asc` (lk.H_LPU the model's separation plane), turned so the hatch is where ours is; our nozzles
    (the flames' parents) on the model's exits, our `-hatch` on the model's."""
    import common
    col = root.users_collection[0]
    for o in root.children_recursive:
        if o.type == "MESH":
            o.hide_render = True
    lpu, asc = bpy.data.objects[f"{name}-lpu"], bpy.data.objects[f"{name}-asc"]
    asc.location = (0, 0, LKM_SEP)
    hl = common.empty(f"{name}-lpu-lk", col, lpu, (0, 0, -LKM_AD))
    ha = common.empty(f"{name}-asc-lk", col, asc, (0, 0, -LKM_AD - LKM_SEP))
    hl.rotation_euler = ha.rotation_euler = (0, 0, LKM_YAW)
    p = _vh_put(LKM_LPU, hl, f"{name}-lk-", L3LK)
    q = _vh_put(LKM_ASC, ha, f"{name}-lk-", L3LK)
    for n in LKM_LUNAR:
        o = p[n]
        o.hide_render = not legs
        if legs and o.rotation_mode == "AXIS_ANGLE":
            o.rotation_axis_angle[0] = math.radians(o.get("lw_deploy_deg", 0.0))
    turn = Matrix.Rotation(LKM_YAW, 3, "Z")
    bpy.data.objects[f"{name}-main"].location = (0, 0, LKM_MAIN - LKM_SEP)
    for k, s in enumerate((1, -1)):
        bpy.data.objects[f"{name}-backup{k}"].location = turn @ Vector((0, s * LKM_BACKUP[0], LKM_BACKUP[1] - LKM_SEP))
    bpy.context.view_layer.update()
    h, mh = bpy.data.objects[f"{name}-hatch"], q["LK_Cabin_Hatch"]
    c = sum((mh.matrix_world @ v.co for v in mh.data.vertices), Vector()) / len(mh.data.vertices)
    h.matrix_world = Matrix.Translation(c) @ h.matrix_world.to_3x3().normalized().to_4x4()
    bpy.context.view_layer.update()


def lk_upper(name, yaw):
    """r7.py's "lk" upper (the Soyuz-L) with the model's: our Block I and fairing halves hidden, R7-Molniya's Block I with
    its verniers and aft segments under `-blocke`, the Soyuz-L's adapter and fairing (`<name>-lfairing-model-...`) on it.
    The Block I's chamber on its exits, as molniya_upper's. Returns the LK's root's height over `-blocke`."""
    be = bpy.data.objects[f"{name}-blocke"]
    z0 = be.location.z
    _mo_hide(be)
    _mo_put(MO_BLOCKI_PARTS[:-1] + MO_TAILS, _mo_holder(be, z0, yaw, f"{name}-blocke-mo"), f"{name}-mo-")
    ch = bpy.data.objects[f"{name}-blocke-chamber"]
    ch.location = (0, 0, MO_BLOCKI_EXIT - z0)
    ch["lw_exits"] = [(MO_BLOCKI_XY * dx, MO_BLOCKI_XY * dy) for dx, dy in ((1, 1), (-1, 1), (-1, -1), (1, -1))]
    ch["lw_nozzle_r"] = MO_BLOCKI_NOZZLE_R
    _vh_put(["LK_Adapter", "LK_Fairing_1", "LK_Fairing_2"], _mo_holder(be, z0 - LKM_BI_TOP, yaw, f"{name}-lfairing-mo"),
            f"{name}-lfairing-model-", L3LK)
    return LKM_BI_TOP + LKM_AD - z0


def lk_blocki(root):
    """lk_space.blocki's Block I (`root`: its top at the origin, the LK 0.3 m above) with the model's: ours hidden,
    R7-Molniya's Block I with its verniers (its aft segments long gone) and the Soyuz-L's adapter, the LK's seat 0.3 m
    above the origin; `blocki-chamber` on the exits."""
    _mo_hide(root)
    z = LKM_BI_TOP + LKM_AD - 0.3
    _mo_put(MO_BLOCKI_PARTS[:-1], _mo_holder(root, z, 0.0, "blocki-mo"), "blocki-mo-")
    _vh_put(["LK_Adapter"], _mo_holder(root, z - LKM_BI_TOP, 0.0, "blocki-lk"), "blocki-lk-", L3LK)
    bpy.data.objects["blocki-chamber"].location = (0, 0, MO_BLOCKI_EXIT - z)


def lok_model(root, dm, sm, om, name):
    """soyuz.build's LOK with the model's (`<name>-lok-LOK_...`): our meshes hidden (the `-engine` kept, unscaled, on the
    model's main exits); the power and propulsion module with its EVA boom and antenna under `sm`, the descent module
    under `dm`, the orbital module with its hatch, probe and SKG3 under `om` (`dm`, `om` moved onto the model's), the
    booms out and the probe extended; `<name>-om-hatchpt` the side hatch's opening (soyuz7k_hatch opens it)."""
    import common
    col = root.users_collection[0]
    engine = bpy.data.objects[f"{name}-engine"]
    for o in root.children_recursive:
        if o.type == "MESH":
            o.hide_render = True
    engine.location = (0, 0, LOKM_EXIT - LOKM_AT)
    engine.scale = (1, 1, 1)
    dm.location = (0, 0, LOKM_DM - LOKM_AT)
    om.location = (0, 0, LOKM_OM - LOKM_DM)
    p = {}
    for parts, holder, z in ((LOKM_PAO, sm, LOKM_AT), (["LOK_DM"], dm, LOKM_DM), (LOKM_OM_PARTS, om, LOKM_OM)):
        h = common.empty(f"{holder.name}-lok", col, holder, (0, -LOKM_REST_Y, -z))
        p.update(_vh_put(parts, h, f"{name}-lok-", L3LK))
    for n in ("LOK_EVABoom", "LOK_PAO_Antenna", "LOK_SKG3"):
        p[n].rotation_axis_angle[0] = math.radians(p[n].get("lw_deploy_deg", 0.0))
    pr = p["LOK_Probe"]
    if "lw_out_loc" in pr:
        pr.location = Vector(pr["lw_out_loc"])
    bpy.context.view_layer.update()
    mh = p["LOK_OM_Hatch"]
    c = sum((mh.matrix_world @ v.co for v in mh.data.vertices), Vector()) / len(mh.data.vertices)
    hp = common.empty(f"{name}-om-hatchpt", col, om)
    hp.location = om.matrix_world.inverted() @ c
    bpy.context.view_layer.update()


LK700 = MODELS / "lk-700" / "lk700_cache.blend"
LK700_ON = bool(os.environ.get("LW_LK700_MODEL", "1"))
LK7M_LS = 0.35              # the landing stage's base (our root) above LK7_Root (the adapter's base, the Block D's plane)
LK7M_CAP_AT = 4.95 - LK7M_LS    # the capsule's seat (its heat shield) above our root
LK7M_CAP_H = 7.25 - 4.95    # the cone's top above the seat
LK7M_CAP_R = 1.35
LK7M_EXIT = 0.16 - LK7M_LS  # the return stage's bell's exit in the dome's opening (both engines' flames)
LK7M_YAW = math.pi          # the model's service hatch (+Y) to our spacewalk's side (-Y); its ladders and cone hatch to +Y
LK7M_MOON_YAW = math.pi     # on the Moon
LK7M_LEGS = [f"LK7_Leg_{k}" for k in range(1, 7)] + [f"LK7_Ski_{k}" for k in range(1, 7)]
LK7M_LANDING = ["LK7_Landing", "LK7_Interstage", "LK7_LadderLow"] + LK7M_LEGS
LK7M_RETURN = ["LK7_Return", "LK7_Return_Hatch"]
LK7M_CAPSULE = ["LK7_Capsule", "LK7_Capsule_Hatch", "LK7_ChuteLid", "LK7_HeatShield", "LK7_Mast", "LK7_Dish"]


def _lk7_set(name, part, u):
    o = bpy.data.objects.get(f"{name}-lk7-{part}")
    if o is not None and "travel_deg" in o:
        o.rotation_axis_angle[0] = math.radians(o["travel_deg"] * u)
    return o


def lk700_model(root, name, parent=None, lunar=False):
    """lk700.build's LK-700 with the model's (`<name>-lk7-LK7_...`): our meshes hidden; the landing stage with its legs,
    skis, interstage and ladder under our `-landing`, the return stage under `-return`, the capsule under `-capsule` (lk700's
    CAPSULE_AT, CAP_H and CAP_R the model's), turned LK7M_YAW. On the Proton's Block D (`parent` its `-payload`): our root
    0.35 m up, the model's adapter under `parent` (it stays there), the dish stowed; else the dish out. `lunar`: the legs,
    skis and the ladder's foot out. Both engines on the bell's exit; `<name>-hatchpt` (under `-return`) the service hatch's
    opening (lk700_hatch opens it)."""
    import common
    col = root.users_collection[0]
    for o in root.children_recursive:
        if o.type == "MESH":
            o.hide_render = True
    land, ret, cap = (bpy.data.objects[f"{name}-{k}"] for k in ("landing", "return", "capsule"))
    cap.location = (0, 0, LK7M_CAP_AT)
    yaw = LK7M_MOON_YAW if lunar else LK7M_YAW

    def holder(par, z, tag):
        h = common.empty(f"{name}-{tag}-lk7", col, par, (0, 0, z))
        h.rotation_euler = (0, 0, yaw)
        return h

    _vh_put(LK7M_LANDING, holder(land, -LK7M_LS, "landing"), f"{name}-lk7-", LK700)
    q = _vh_put(LK7M_RETURN, holder(ret, -LK7M_LS, "return"), f"{name}-lk7-", LK700)
    _vh_put(LK7M_CAPSULE, holder(cap, -4.95, "capsule"), f"{name}-lk7-", LK700)
    on_bd = parent is not None and parent.name.endswith("-payload")
    if on_bd:
        root.location.z += LK7M_LS
        _vh_put(["LK7_Adapter"], holder(parent, 0.0, "adapter"), f"{name}-lk7-", LK700)
    for part in ("LK7_Mast", "LK7_Dish"):
        _lk7_set(name, part, 0.0 if on_bd else 1.0)
        if not LK7_MAST_ON:                                 # (burned off in the re-entry: the descent and the landing)
            for o in (lambda r: [r] + list(r.children_recursive))(bpy.data.objects[f"{name}-lk7-{part}"]):
                o.hide_render = True
    if lunar:
        for part in LK7M_LEGS + ["LK7_LadderLow"]:
            _lk7_set(name, part, 1.0)
    for e in ("engine", "return-engine"):
        bpy.data.objects[f"{name}-{e}"].location = (0, 0, LK7M_EXIT)
    bpy.context.view_layer.update()
    mh = q["LK7_Return_Hatch"]
    c = sum((mh.matrix_world @ v.co for v in mh.data.vertices), Vector()) / len(mh.data.vertices)
    hp = common.empty(f"{name}-hatchpt", col, ret)
    hp.matrix_world = Matrix.Translation(c)
    bpy.context.view_layer.update()


LK7_MAST_ON = True          # the LK-700 model's dish on its mast: off after the re-entry (soyuz_space.py; the user, 2026-12-09)


def lk700_hatch(name, u):
    """The LK-700 model's service hatch open by `u` (0 shut, 1 out 95 deg)."""
    _lk7_set(name, "LK7_Return_Hatch", u)


def lk700_fold(name):
    """The LK-700 model's dish folded down the cone (the capsule alone, for the re-entry and the landing)."""
    for part in ("LK7_Mast", "LK7_Dish"):
        _lk7_set(name, part, 0.0)


def lk700_cone_r(zm):
    """The LK-700 model's capsule's radius at model height `zm` (the cylinder to 5.2, the cone to 0.45 at 7.25) *(approx.)*."""
    return LK7M_CAP_R if zm <= 5.2 else LK7M_CAP_R + (0.45 - LK7M_CAP_R) * min(1.0, (zm - 5.2) / 2.05)


SEAKING = MODELS / "sea-king" / "seaking_cache.blend"
MI4 = MODELS / "mi-4" / "mi4_cache.blend"
HELI_ON = bool(os.environ.get("LW_HELI_MODEL", "1"))
HELI = {          # kind: (cache, prefix, the rotor hub's height over the model's root, main and tail rotor rpm)
    "seaking": (SEAKING, "SH3", 4.45, 203.0, 1244.0),
    "mi4": (MI4, "MI4", 4.42, 120.0, 1000.0),
}
HELI_HUB = (0.5, 0.0, 2.3)  # our rotor disc's centre on gemini_space.helicopter's root
FPS_CLIPS = 30


def heli_model(root, name, kind, era=0):
    """gemini_space.helicopter's craft with the model's (`<name>-model-<PREFIX>_...`): our meshes removed, the model's
    whole rig under `<name>-model` on our root, its rotor hub on our disc's centre; the rotors spin on drivers at their
    rpm (the clips' motion blur smears them); the Sea King's `era` (0 Apollo, 1 Gemini), its basket and collar hidden,
    the gear up."""
    import common
    path, pre, hub, rpm, trpm = HELI[kind]
    col = root.users_collection[0]
    for o in list(root.children_recursive):
        bpy.data.objects.remove(o, do_unlink=True)
    h = common.empty(f"{name}-model", col, root, (HELI_HUB[0], HELI_HUB[1], HELI_HUB[2] - hub))
    with bpy.data.libraries.load(str(path), link=False) as (src, dst):
        dst.objects = list(src.objects)
    objs = {o.name: o for o in dst.objects}
    for n, o in objs.items():
        col.objects.link(o)
        o.name = f"{name}-model-{n}"
    r = objs[f"{pre}_Root"]
    r.parent = h
    r.matrix_parent_inverse.identity()
    r.matrix_basis = Matrix.Identity(4)
    if kind == "seaking":
        r["era"] = era
        for part in ("SH3_Basket", "SH3_HorseCollar"):
            objs[part].hide_render = True
    for part, n in ((f"{pre}_RotorHead", rpm), (f"{pre}_TailRotor", trpm)):
        o = objs[part]
        o.rotation_mode = "AXIS_ANGLE"
        d = o.driver_add("rotation_axis_angle", 0).driver
        d.type = "SCRIPTED"
        d.expression = f"frame * {2 * math.pi * n / 60 / FPS_CLIPS:.5f}"
    for o in objs.values():
        if o.type == "EMPTY" and o is not r:
            o.hide_render = True
    r.update_tag()
    bpy.context.view_layer.update()
    return r


PIONEER10 = MODELS / "pioneer-10" / "pioneer10_cache.blend"
PIONEER10_ON = bool(os.environ.get("LW_PIONEER10_MODEL", "1")) and ATLAS_CENTAUR_ON
P10_SEP = 31.756            # the spacecraft's separation plane (the model's z 0) in the Atlas-Centaur model's frame
P10_HINGE_Z = -1.725 - 1.936    # the D-1A halves' hinge lines below it (Mariner 10's, the stack 1.936 m taller)
P10_SHROUD = ("P10_StubAdapter", "P10_FairingHalf_1", "P10_FairingHalf_2")
P10_RTG = ("P10_RTGBoom_A", "P10_RTGBoom_B")
P10_PETALS = tuple(f"P10_Petal_{k}" for k in range(1, 5))
P10_SEQUENCE = [("RTG", 0.05, 0.55), ("P10_MagBoom_1", 0.60, 0.72), ("P10_MagBoom_2", 0.72, 0.86),
                ("P10_MagBoom_3", 0.78, 0.93), ("P10_MagBoom_4", 0.85, 1.0)]   # the model's poses.SEQUENCE


def pioneer10_shroud(name="atlas"):
    """ranger_space's PAYLOAD `shroud` for Pioneer 10: the model's D-1A stub and halves (Mariner 10's, as mariner10_shroud)."""
    import common
    ag = bpy.data.objects[f"{name}-agena"]
    col = ag.users_collection[0]
    old = bpy.data.objects.get(f"{name}-shroud-holder-model")
    if old is not None:
        for o in [old] + list(old.children_recursive):
            bpy.data.objects.remove(o, do_unlink=True)
    p = append(PIONEER10, list(P10_SHROUD), f"{name}-p10-")
    for o in [o for o in bpy.data.objects if o.name.startswith("P10_") and not o.users_collection]:
        bpy.data.objects.remove(o)
    holder = common.empty(f"{name}-shroud-holder-model", col, ag, (0, 0, P10_SEP + AC_Z))
    holder.rotation_euler = (0, 0, AC_YAW)
    for n in p:
        o = p[n]
        m = o.matrix_basis.copy()
        col.objects.link(o)
        o.parent = holder
        o.matrix_parent_inverse.identity()
        o.matrix_basis = m
    p["P10_StubAdapter"].name = f"{name}-p10-stub-model"
    for n, half in (("P10_FairingHalf_1", "a"), ("P10_FairingHalf_2", "b")):
        p[n].name = f"{name}-shroud-{half}-model"
        p[n]["pin_z"] = P10_SEP + AC_Z + P10_HINGE_Z


def pioneer10(col, parent=None, name="p10"):
    """pioneer10.build with the model: `<name>` at the separation plane, the spacecraft (`P10_Root`) under it, stowed
    (pioneer10_open(0)). Alone (no `parent`): the spacecraft only. On the Centaur (`parent`: atlas.build's `-payload`):
    turned with the Atlas-Centaur model (AC_YAW), its separation plane on the model's, the third stage (the TE364 and its
    attach fitting) under `<name>` (it leaves with the spacecraft), the spin table, its petals and the adapters under
    `parent` (they stay on the Centaur; the stub and the fairing come with pioneer10_shroud). Objects
    `<name>-model-P10_...`."""
    import common
    with bpy.data.libraries.load(str(PIONEER10), link=False) as (src, dst):
        dst.objects = list(src.objects)
    objs = {o.name: o for o in dst.objects}
    for o in objs.values():
        col.objects.link(o)
    drop = list(P10_SHROUD)
    if parent is None:
        drop += [n for n, o in objs.items() if n in ("P10_Stage3", "P10_Launch") or (o.parent is not None and
                 o.parent.name in ("P10_Stage3", "P10_Launch", "P10_SpinTable"))]
    for n in drop:
        o = objs.pop(n, None)
        if o is not None:
            bpy.data.objects.remove(o, do_unlink=True)
    if parent is None:
        root = common.empty(name, col, None)
    else:
        root = common.empty(name, col, parent, (0, 0, P10_SEP + AC_Z - parent.location.z))
        root.rotation_euler = (0, 0, AC_YAW)
        bpy.context.view_layer.update()
        objs["P10_Stage3"].parent = root
        objs["P10_Stage3"].matrix_parent_inverse.identity()
        objs["P10_Stage3"].matrix_basis = Matrix.Identity(4)
        la = objs["P10_Launch"]
        la.parent = root
        la.matrix_parent_inverse.identity()
        la.matrix_basis = Matrix.Identity(4)
        bpy.context.view_layer.update()
        w = la.matrix_world.copy()
        la.parent = parent
        la.matrix_world = w
    r = objs["P10_Root"]
    r.parent = root
    r.matrix_parent_inverse.identity()
    r.matrix_basis = Matrix.Identity(4)
    for o in objs.values():
        o.name = f"{name}-model-{o.name}"
        if o.type == "EMPTY" and not o.name.endswith(("_Root", "_Stage3", "_Launch")):
            o.hide_render = True
    pioneer10_open(0.0, name)
    return root


def pioneer10_open(u, name="p10", frame=None):
    """Stowed for launch (0: the RTG booms in, the magnetometer folded at its `stow_deg`) to cruise (1), on the model's
    deployment timeline (P10_SEQUENCE); the spin table's petals swing back and its clamp band goes as it leaves (u > 0).
    Keyed at `frame`."""
    ob = lambda n: bpy.data.objects.get(f"{name}-model-{n}")
    for n, t0, t1 in P10_SEQUENCE:
        x = min(1.0, max(0.0, (u - t0) / (t1 - t0)))
        f = x * x * (3 - 2 * x)
        if n == "RTG":
            for b in P10_RTG:
                o = ob(b)
                d, tr = o.get("deploy_dir", (0, 0, 0)), o.get("travel_m", 0.0)
                o.delta_location = ((f - 1.0) * tr * d[0], (f - 1.0) * tr * d[1], 0.0)
                if frame is not None:
                    o.keyframe_insert("delta_location", frame=frame)
        else:
            _sv_set(ob(n), ob(n).get("stow_deg", 0.0) * (1.0 - f), frame)
    x = min(1.0, max(0.0, u / 0.05))
    for n in P10_PETALS:
        o = ob(n)
        if o is not None:
            _sv_set(o, o.get("release_deg", 60.0) * x * x * (3 - 2 * x), frame)
    c = ob("P10_SpinClamp")
    if c is not None:
        c.hide_render = u > 0.0
        if frame is not None:
            c.keyframe_insert("hide_render", frame=frame)
