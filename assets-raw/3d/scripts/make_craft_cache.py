"""Builds the render copies of the user's own craft models (the private Launch-Window-3d repo, R:\\LaunchWindow\\3d-models;
see the 3D README) that craft_models.py loads: the source .blend opened read-only (never saved back), only the model's
objects kept (no studio cameras, lights or world), its textures halved where they are 4K or more and packed, saved on
the NAS beside the suit caches. The source commit is stored on the root (`source_commit`), so a clip's model is the
version the user called ready.

    blender -b --factory-startup --python assets-raw/3d/scripts/make_craft_cache.py -- titan|lc19|r7|baikonur|saturn|deltag|scout|pioneer4|sputnik2|zond5|\
        r7vostok|atlasagena|ranger3|thorable|luna2|atlascentaur|protonk|juno1|lunarorbiter|pioneer2|surveyor|pegasus|juno2|mariner10|r7molniya|luna15|titan3e|luna17|viking|mercury|mercuryatlas|titan3c|saturn5|soyuz7k|luna3|pioneer6|mariner5|pvo|venera15|apollo_csm|apollo_lm|pvm|venera7|mariner6|venera9|mariner9|mars2|mars69|x15|e154|gatv|glp|voskhod|l3|nova|lrv|n1|n1head|site110|ur700

- `titan`: the Titan II GLV + Gemini (Titan-II-Gemini/). The adapter (one mesh in the source) is split at the
  equipment/retro joint (titan_spec.AD_RING_Z = 28.47 m), since the clips drop the equipment section before the
  retrofire and the retro section after it.
- `lc19`: Launch Complex 19 (Launch-Complex-19/), the pad the Gemini-Titans flew from.
- `r7`: the R-7 8K71PS with Sputnik 1 (R7-Sputnik/).
- `baikonur`: the Baikonur launch complex, Gagarin's Start (Baikonur-Launch-Complex/), fitted to the R-7.
- `saturn`: the Saturn IB, both variants (Saturn-I/; the three-stage one's hidden collection shown, so its parts are
  evaluated). The service module's SPS nozzle is split off (`Service_Module_SPS`): Pegasus's boilerplate had none, and
  it would sweep through the folded Pegasus as the boilerplate leaves.
- `deltag`: the Thor-Delta G with Biosatellite 1 (Delta-G-Biosatellite/). The re-entry vehicle's thrust cone (below its
  base plane, its origin: the A-45 retro-rocket and the spin jets) is split off (`Biosat_RV_ThrustCone`): it is thrown
  off after the de-orbit burn.
- `scout`: the Scout B with the Orbiting Frog Otolith (Scout-B-OFO/), as it is.
- `pioneer4`: the Pioneer 4 probe (Pioneer-4/), as it is (one mesh; its studio's softboxes are left out with the rest).
- `sputnik2`: Sputnik 2 with its fairing and its adapter onto the R-7's core (Sputnik-2/), as it is.
- `zond5`: Zond 5, the Soyuz 7K-L1 (Zond-5/), as it is: saved in its launch pose, every hinge's stowed angle in its
  `stow_deg` property and the dish's in its "Stowed" shape key (craft_models.zond5_set reads them).
- `r7vostok`: the R-7 8K72K with the Vostok spacecraft (R7-Vostok/). The entry hatch's cover (proud of the sphere:
  its faces within the hatch's cone and off the sphere's skin, by the model's spec.py) is split off the sphere
  (`VK_SA_Hatch`): the landing blows it off.
- `atlasagena`: the Atlas-Agena B without a payload (Atlas-Agena/), as it is (its `Frost` value nodes at 0).
- `ranger3`: Ranger 3 (Ranger-3/), as it is: saved in its cruise pose, every deployable's stowed angle or travel in its
  `stow_deg` or `stow_m` property (craft_models.ranger_set reads them).
- `thorable`: the Thor-Able I (Thor-Able/), as it is: saved in its stack pose, every jettisoned piece its own object (the
  blast band's two halves, the Able, the fairing's halves, the X-248, its four struts).
- `luna2`: Luna 2 on its 1959 Block E (Luna-2/), as it is: saved in its launch pose, its whips' hinges at 0 (folded, their
  `deploy_deg` out) and its ribbon rigs coiled (`deploy` 0 to 1); the rigs' bones follow `deploy` by drivers, kept here
  (every other model's animation data is cleared whole).
- `protonk`: the Proton-K with the Block D and both heads, the L1 fairing with its tower and the planetary fairing
  (Proton-K/), as it is (the planetary halves saved hidden at z 0: craft_models.proton_k places and shows them).
- `juno1`: the Juno I (RS-29) with Explorer 1 (Juno-I-Explorer-1/), as it is: saved in its launch pose, the whips folded
  under their bands; the whip rigs' bones follow each rig's `deploy` by drivers, kept here (as Luna 2's).
- `lunarorbiter`: Lunar Orbiter 4 with its one-piece shroud and its adapter onto the Atlas-Agena (Lunar-Orbiter/), as it is:
  saved at rest (deployed), every hinge's stowed angle in its `stow_deg` property (craft_models.lunar_orbiter_set reads them).
- `pioneer2`: Pioneer 2, the Able probe with its vernier cluster (Pioneer-2/), as it is.
- `surveyor`: Surveyor 3 and its two Centaur adapters (Surveyor/), as it is: two roots (`SV_Root`, `SV_Adapter`), both
  kept; saved at rest (legs and booms deployed, the A/SPP stowed), the poses' angles in each hinge's properties
  (craft_models.surveyor_open reads them); the scoop's lazy tongs run on drivers, kept (as Luna 2's).
- `pegasus`: Pegasus, folded for launch, with its payload adapter and forward restraint (Pegasus/), as it is: its wings
  run on drivers from each wing's `deploy` (and `steps`, each frame's `hinge_offset`), kept (as Luna 2's).
- `juno2`: the Juno II (AM-14) without a payload (Juno-II/), as it is: saved in its launch pose, the shroud on.
- `r7molniya`: the R-7 Molniya (8K78M) as it launched Venera 7 (R7-Molniya/), without a payload, as it is.
- `mariner10`: Mariner 10 and its D-1A launch hardware (Mariner-10/), as it is: two roots (`M10_Root`, `M10_Launch`),
  both kept; saved at rest (cruise), every hinge's launch angle in its `stow_deg` (craft_models.mariner10_open reads
  them); the sunshade's shape keys run on drivers from its `fold`, kept.
- `luna15`: the Luna 15 lander (Ye-8-5) and its adapter truss (Luna-15/), as it is: two roots (`KT_Root`,
  `KT_AdapterRoot`), both kept; saved landed (every hinge W = 0), the launch and working angles in each hinge's
  properties (craft_models.luna15 reads them); the Earth-only parts (the parachute, balloons, whips) saved hidden.
- `titan3e`: the Titan IIIE-Centaur (TC-4, as it launched Viking 1) without a payload (Titan-IIIE-Centaur/), as it is:
  the core's two stages, the two solids, the interstage, the Centaur D-1T with its truss adapter, the shroud's two
  halves on their hinge lines (AXIS_ANGLE, W 0 closed, `release_deg` in their properties), seven exit empties.
- `luna17`: Luna 17 (Luna-17/): Luna 15's KT with the rover deck, its four folding rails and Lunokhod 1 (`LK_Root`
  under `KT_Root`), and the adapter truss (`KT_AdapterRoot`), as it is: saved at rest (rails down, lid closed, every hinge
  W = 0), the other angles in each hinge's properties (craft_models.luna17 reads them); the СССР decal saved hidden.
- `viking`: Viking 1's orbiter, lander capsule, lander and launch adapter (Viking/), as it is: saved at rest (every
  hinge W = 0: the orbiter in cruise, the lander landed), the launch angles in each hinge's `stow_deg`, the parachute
  saved hidden; its drivers kept (the legs' struts follow the legs, the parachute's `open` and the sampler's `extend`
  run its shape keys).
- `mercury`: the Mercury-Redstone (MR-3) and the Mercury capsule (Freedom 7) on their two roots (Mercury-Redstone/:
  `MR_Root`, `MC_Root`), as they are: the variants (Liberty Bell 7's window and hatch, the ablative shield) and the deployed
  chutes saved hidden; its drivers kept (the landing bag's shape key and the ablative shield follow the shield's drop).
- `mercuryatlas`: the Atlas LV-3B (MA-6) and its capsule adapter (Mercury-Atlas/: `MA_Root`); the capsule is
  Mercury-Redstone's (`mercury`).
- `titan3c`: the Titan IIIC with its Transtage (3C-9; Titan-IIIC-Transtage/: `T3_Root`), the docking cone saved hidden.
- `saturn5`: the Saturn V SA-506 to its SLA (Saturn-V/: `SV_Root`); the CSM, LM and tower stay ours.
- `apollo_csm`: the Apollo CSM with its escape tower and return hardware (Apollo-CSM/: `AP_Root`, on the Saturn V's SLA).
- `apollo_lm`: the Apollo LM-5 (Apollo-LM/: `LM_Root`, its legs folded at rest).
- `venera15`: Venera 15 (the 4V-2) with its adapter (Venera-15/: `V15_Root`, `V15_AdapterRoot`, on the Proton-K's Block D).
- `pvo`: the Pioneer Venus Orbiter with its D-1A fairing, base ring, equipment cone and attach fitting (Pioneer-Venus-Orbiter/:
  `PVO_Root`, `PVO_Launch`, on the Atlas-Centaur's separation plane).
- `pvm`: the Pioneer Venus Multiprobe, the bus and its four probes (Pioneer-Venus-Multiprobe/: `PVM_Root`; its launch
  hardware is the Orbiter's, `pvo`).
- `venera7`: Venera 7 (the V-70) with its adapter (Venera-7/: `V7_Root`, `V7_AdapterRoot`, on the R7-Molniya's Block L).
- `venera9`: Venera 9 (the 4V-1) with its adapter (Venera-9/: `V9_Root`, `V9_AdapterRoot`, on the Proton-K's Block D).
- `mars2`: Mars 2 (the M-71) with its adapter (Mars-2/: `M2_Root`, `M2_AdapterRoot`, on the Proton-K's Block D; the
  tray's leveling driver kept).
- `mars69`: the Mars M-69 with its adapter (Mars-M69/: `M69_Root`, `M69_AdapterRoot`, on the Proton-K's Block D).
- `voskhod`: Voskhod 2 with Volga, and Voskhod 1 (Voskhod/: `VH_Root`; its adapter and fairing onto R7-Molniya's Block I).
  Every object shown in the viewport before saving, so the variant's hidden parts carry their places; the char and
  Volga's drivers kept.
- `nova`: the Nova, the Saturn C-8 (Nova/: `NV_Root`), as it is: its payload adapter on the IU, the direct-ascent
  stack ours (the Gemini-Lunar-Proposals model's).
- `lrv`: the Lunar Roving Vehicle, Apollo 15's (Lunar-Roving-Vehicle/: `LRV_Root`), as it is: its wheels spin on
  `LRV_Wheel_*` under the steering's `LRV_Steer_*` (axis-angle hinges at 0; apollo_moon.lrv drives them).
- `ur700`: the UR-700 (UR-700/: `UR7_Root`, without a payload) and its launch table (`UR7_Table_Root`), as they are.
- `l3`: the L3: the LK, its Soyuz-L adapter and fairing, the LOK (Soyuz-7K-L3-LK/: `LK_Root`, `LK_FairingRoot`,
  `LOK_Root`; saved as the T2K under its fairing). Each hinge's deployed angle is recorded in its `lw_deploy_deg` (the
  LK's legs, braces and dishes from the model's `poses.lunar`, the LOK's booms from `poses.lok_orbit`), the probe's
  extended place in `lw_out_loc`; every object shown in the viewport before saving, as the Voskhod's.
- `glp`: the Gemini lunar proposals (Gemini-Lunar-Proposals/: `LPM_Root`, `DA_Root`, `EOR_Root`, `TUG_Root`).
- `gatv`: the Gemini Agena Target vehicle (Gemini-Agena-Target/: `GT_Root`, saved in the pad pose).
- `e154`: the E-154 and its Tu-95K carrier (MiG-E-154/: `E154_Root`, `TU95_Root`).
- `x15`: the X-15-1 and its NB-52B carrier (X-15/: `X15_Root`, `NB52_Root`; saved in the carry pose).
- `mariner9`: Mariner 9 with its forward and aft adapters (Mariner-9/: `M9_Root`, `M9_Launch`, on the Atlas-Centaur, turned 180 deg).
- `mariner6`: Mariner 6 with its forward and aft adapters (Mariner-6/: `M6_Root`, `M6_Launch`, on the Atlas-Centaur, turned 180 deg).
- `mariner5`: Mariner 5 with its own shroud and adapter (Mariner-5/: `M5_Root`, on the Atlas-Agena's payload plane).
- `pioneer6`: Pioneer 6 with the Delta E's X-258, spin table and fitting (Pioneer-6/: `P6_Root`, on the Delta G's interface).
- `luna3`: Luna 3's E-2A with its adapter and fairing (Luna-3/: `L3_Root`, in Luna 2's frame).
- `soyuz7k`: the 11A511 with the 7K-OK (Soyuz-7K-OK/: `SZ_Root`, the ship its second root `SZ_Ship`).
- `atlascentaur`: the Atlas-Centaur (AC-10) with Surveyor's fairing, without a payload (Atlas-Centaur/), as it is, but for
  its frost: the source reads it off the Atlas's `frost` property (an Attribute node named `Frost` in each frosted
  material), which a clip can't share between the materials as one number; here each becomes a value node `Frost`
  at 0, as the Atlas-Agena's are.

Textures are halved until their longer side is at most the target's `MAX_SIDE` (the Titan's and LC-19's: 2048, as
first built; the Scout's, the Vostok's, the Atlas-Agena's, the Thor-Able's and the Atlas-Centaur's 6144; the others 4096), and theirs also until their
shorter side is at most 2048 (their maps are tall strips round a slim stack: the longer side alone would leave the
Scout's first stage four times coarser than its third, the Vostok's core and the Atlas's tank lettering blurred). The source's textures are generated files outside git (their projects' textures/), so
the cache fails if any image has no pixels.
"""
import math
import subprocess
import sys
from pathlib import Path

import bmesh
import bpy
from mathutils import Vector

SRC = Path(r"R:\LaunchWindow\3d-models")
SRC_COLLECTION = Path(r"R:\Space-Race-Collection\sources")     # (the N1, its pad and its head section were built there; read only)
OUT = Path(r"X:\Video\LaunchWindow\replay-3d\models")
argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
WHICH = argv[0] if argv else "titan"
SOURCE, CACHE, ROOT = {
    "titan": (SRC / "Titan-II-Gemini" / "blender" / "TitanII_Gemini.blend", OUT / "titan-gemini" / "titan_gemini_cache.blend",
              "TitanII_Gemini_Root"),
    "lc19": (SRC / "Launch-Complex-19" / "blender" / "LaunchComplex19.blend", OUT / "lc19" / "lc19_cache.blend", "LC19_Root"),
    "r7": (SRC / "R7-Sputnik" / "blender" / "R7_Sputnik.blend", OUT / "r7-sputnik" / "r7_sputnik_cache.blend", "R7_Root"),
    "baikonur": (SRC / "Baikonur-Launch-Complex" / "blender" / "Baikonur_LC.blend", OUT / "baikonur" / "baikonur_cache.blend",
                 "LC_Root"),
    "saturn": (SRC / "Saturn-I" / "blender" / "Saturn-I.blend", OUT / "saturn-i" / "saturn_i_cache.blend", "Saturn_Root"),
    "deltag": (SRC / "Delta-G-Biosatellite" / "blender" / "Delta-G-Biosatellite.blend", OUT / "delta-g" / "delta_g_cache.blend",
               "DeltaG_Root"),
    "scout": (SRC / "Scout-B-OFO" / "blender" / "ScoutB_OFO.blend", OUT / "scout-b" / "scout_b_cache.blend", "SB_Root"),
    "pioneer4": (SRC / "Pioneer-4" / "blender" / "Pioneer-4.blend", OUT / "pioneer-4" / "pioneer4_cache.blend", "P4_Root"),
    "sputnik2": (SRC / "Sputnik-2" / "blender" / "Sputnik-2.blend", OUT / "sputnik-2" / "sputnik2_cache.blend", "SP2_Root"),
    "zond5": (SRC / "Zond-5" / "blender" / "Zond-5.blend", OUT / "zond-5" / "zond5_cache.blend", "Z5_Root"),
    "r7vostok": (SRC / "R7-Vostok" / "blender" / "R7-Vostok.blend", OUT / "r7-vostok" / "r7_vostok_cache.blend", "VK_Root"),
    "atlasagena": (SRC / "Atlas-Agena" / "blender" / "Atlas-Agena.blend", OUT / "atlas-agena" / "atlas_agena_cache.blend",
                   "AA_Root"),
    "ranger3": (SRC / "Ranger-3" / "blender" / "Ranger-3.blend", OUT / "ranger-3" / "ranger3_cache.blend", "R3_Root"),
    "thorable": (SRC / "Thor-Able" / "blender" / "Thor-Able.blend", OUT / "thor-able" / "thor_able_cache.blend", "TA_Root"),
    "luna2": (SRC / "Luna-2" / "blender" / "Luna-2.blend", OUT / "luna-2" / "luna2_cache.blend", "L2_Root"),
    "atlascentaur": (SRC / "Atlas-Centaur" / "blender" / "Atlas-Centaur.blend",
                     OUT / "atlas-centaur" / "atlas_centaur_cache.blend", "AC_Root"),
    "protonk": (SRC / "Proton-K" / "blender" / "Proton-K.blend", OUT / "proton-k" / "proton_k_cache.blend", "PK_Root"),
    "juno1": (SRC / "Juno-I-Explorer-1" / "blender" / "Juno-I-Explorer-1.blend", OUT / "juno-1" / "juno1_cache.blend",
              "JE_Root"),
    "lunarorbiter": (SRC / "Lunar-Orbiter" / "blender" / "Lunar-Orbiter.blend",
                     OUT / "lunar-orbiter" / "lunar_orbiter_cache.blend", "LO_Root"),
    "pioneer2": (SRC / "Pioneer-2" / "blender" / "Pioneer-2.blend", OUT / "pioneer-2" / "pioneer2_cache.blend", "P2_Root"),
    "surveyor": (SRC / "Surveyor" / "blender" / "Surveyor.blend", OUT / "surveyor" / "surveyor_cache.blend", "SV_Root"),
    "pegasus": (SRC / "Pegasus" / "blender" / "Pegasus.blend", OUT / "pegasus" / "pegasus_cache.blend", "PG_Root"),
    "juno2": (SRC / "Juno-II" / "blender" / "Juno-II.blend", OUT / "juno-2" / "juno2_cache.blend", "J2_Root"),
    "r7molniya": (SRC / "R7-Molniya" / "blender" / "R7-Molniya.blend", OUT / "r7-molniya" / "r7_molniya_cache.blend",
                  "MO_Root"),
    "mariner10": (SRC / "Mariner-10" / "blender" / "Mariner-10.blend", OUT / "mariner-10" / "mariner10_cache.blend",
                  "M10_Root"),
    "luna15": (SRC / "Luna-15" / "blender" / "Luna-15.blend", OUT / "luna-15" / "luna15_cache.blend", "KT_Root"),
    "titan3e": (SRC / "Titan-IIIE-Centaur" / "blender" / "Titan-IIIE-Centaur.blend", OUT / "titan-3e" / "titan3e_cache.blend",
                "TC_Root"),
    "luna17": (SRC / "Luna-17" / "blender" / "Luna-17.blend", OUT / "luna-17" / "luna17_cache.blend", "KT_Root"),
    "viking": (SRC / "Viking" / "blender" / "Viking.blend", OUT / "viking" / "viking_cache.blend", "VK_Root"),
    "mercury": (SRC / "Mercury-Redstone" / "blender" / "Mercury-Redstone.blend", OUT / "mercury" / "mercury_cache.blend", "MR_Root"),
    "mercuryatlas": (SRC / "Mercury-Atlas" / "blender" / "Mercury-Atlas.blend", OUT / "mercury-atlas" / "mercury_atlas_cache.blend",
                     "MA_Root"),
    "titan3c": (SRC / "Titan-IIIC-Transtage" / "blender" / "Titan-IIIC-Transtage.blend", OUT / "titan-3c" / "titan3c_cache.blend",
                "T3_Root"),
    "saturn5": (SRC / "Saturn-V" / "blender" / "Saturn-V.blend", OUT / "saturn-5" / "saturn5_cache.blend", "SV_Root"),
    "soyuz7k": (SRC / "Soyuz-7K-OK" / "blender" / "Soyuz-7K-OK.blend", OUT / "soyuz-7k" / "soyuz7k_cache.blend", "SZ_Root"),
    "luna3": (SRC / "Luna-3" / "blender" / "Luna-3.blend", OUT / "luna-3" / "luna3_cache.blend", "L3_Root"),
    "pioneer6": (SRC / "Pioneer-6" / "blender" / "Pioneer-6.blend", OUT / "pioneer-6" / "pioneer6_cache.blend", "P6_Root"),
    "mariner5": (SRC / "Mariner-5" / "blender" / "Mariner-5.blend", OUT / "mariner-5" / "mariner5_cache.blend", "M5_Root"),
    "apollo_csm": (SRC / "Apollo-CSM" / "blender" / "Apollo-CSM.blend", OUT / "apollo-csm" / "apollo_csm_cache.blend", "AP_Root"),
    "apollo_lm": (SRC / "Apollo-LM" / "blender" / "Apollo-LM.blend", OUT / "apollo-lm" / "apollo_lm_cache.blend", "LM_Root"),
    "venera15": (SRC / "Venera-15" / "blender" / "Venera-15.blend", OUT / "venera-15" / "venera15_cache.blend", "V15_Root"),
    "pvo": (SRC / "Pioneer-Venus-Orbiter" / "blender" / "Pioneer-Venus-Orbiter.blend", OUT / "pioneer-venus-orbiter" / "pvo_cache.blend",
            "PVO_Root"),
    "pvm": (SRC / "Pioneer-Venus-Multiprobe" / "blender" / "Pioneer-Venus-Multiprobe.blend",
            OUT / "pioneer-venus-multiprobe" / "pvm_cache.blend", "PVM_Root"),
    "venera7": (SRC / "Venera-7" / "blender" / "Venera-7.blend", OUT / "venera-7" / "venera7_cache.blend", "V7_Root"),
    "mariner6": (SRC / "Mariner-6" / "blender" / "Mariner-6.blend", OUT / "mariner-6" / "mariner6_cache.blend", "M6_Root"),
    "mariner9": (SRC / "Mariner-9" / "blender" / "Mariner-9.blend", OUT / "mariner-9" / "mariner9_cache.blend", "M9_Root"),
    "mars2": (SRC / "Mars-2" / "blender" / "Mars-2.blend", OUT / "mars-2" / "mars2_cache.blend", "M2_Root"),
    "voskhod": (SRC / "Voskhod" / "blender" / "Voskhod.blend", OUT / "voskhod" / "voskhod_cache.blend", "VH_Root"),
    "l3": (SRC / "Soyuz-7K-L3-LK" / "blender" / "Soyuz-7K-L3-LK.blend", OUT / "l3" / "l3_cache.blend", "LK_Root"),
    "nova": (SRC / "Nova" / "blender" / "Nova.blend", OUT / "nova" / "nova_cache.blend", "NV_Root"),
    "lrv": (SRC / "Lunar-Roving-Vehicle" / "blender" / "Lunar-Roving-Vehicle.blend", OUT / "lrv" / "lrv_cache.blend", "LRV_Root"),
    "glp": (SRC / "Gemini-Lunar-Proposals" / "blender" / "Gemini-Lunar-Proposals.blend", OUT / "gemini-lunar" / "glp_cache.blend", "LPM_Root"),
    "gatv": (SRC / "Gemini-Agena-Target" / "blender" / "Gemini-Agena-Target.blend", OUT / "gemini-agena-target" / "gatv_cache.blend", "GT_Root"),
    "e154": (SRC / "MiG-E-154" / "blender" / "MiG-E-154.blend", OUT / "mig-e-154" / "e154_cache.blend", "E154_Root"),
    "x15": (SRC / "X-15" / "blender" / "X-15.blend", OUT / "x-15" / "x15_cache.blend", "X15_Root"),
    "mars69": (SRC / "Mars-M69" / "blender" / "Mars-M69.blend", OUT / "mars-m69" / "mars69_cache.blend", "M69_Root"),
    "venera9": (SRC / "Venera-9" / "blender" / "Venera-9.blend", OUT / "venera-9" / "venera9_cache.blend", "V9_Root"),
    "lk700": (SRC / "LK-700" / "blender" / "LK-700.blend", OUT / "lk-700" / "lk700_cache.blend", "LK7_Root"),
    "seaking": (SRC / "Sikorsky-SH-3-Sea-King" / "blender" / "Sikorsky-SH-3-Sea-King.blend", OUT / "sea-king" / "seaking_cache.blend",
                "SH3_Root"),
    "mi4": (SRC / "Mil-Mi-4" / "blender" / "Mil-Mi-4.blend", OUT / "mi-4" / "mi4_cache.blend", "MI4_Root"),
    "pioneer10": (SRC / "Pioneer-10" / "blender" / "Pioneer-10.blend", OUT / "pioneer-10" / "pioneer10_cache.blend", "P10_Root"),
    "n1": (SRC_COLLECTION / "N1" / "blender" / "N1.blend", OUT / "n1" / "n1_cache.blend", "N1_Root"),
    "n1head": (SRC_COLLECTION / "L3-Lunar-Complex" / "blender" / "L3-Lunar-Complex.blend", OUT / "n1" / "n1_head_cache.blend", "L3_Root"),
    "site110": (SRC_COLLECTION / "Baikonur-Site-110" / "blender" / "Baikonur-Site-110.blend", OUT / "site110" / "site110_cache.blend", "S110_Root"),
    "ur700": (SRC / "UR-700" / "blender" / "UR-700.blend", OUT / "ur-700" / "ur700_cache.blend", "UR7_Root"),
    "site81": (SRC / "Baikonur-Site-81" / "blender" / "Baikonur-Site-81.blend", OUT / "site81" / "site81_cache.blend", "S81_Root"),
    "lc12": (SRC / "Launch-Complex-12" / "blender" / "Launch-Complex-12.blend", OUT / "lc12" / "lc12_cache.blend", "LC12_Root"),
    "lc17": (SRC / "Launch-Complex-17" / "blender" / "Launch-Complex-17.blend", OUT / "lc17" / "lc17_cache.blend", "LC17_Root"),
    "lc37": (SRC / "Launch-Complex-37B" / "blender" / "Launch-Complex-37B.blend", OUT / "lc37" / "lc37_cache.blend", "LC37_Root"),
    "lc26": (SRC / "Launch-Complex-26" / "blender" / "Launch-Complex-26.blend", OUT / "lc26" / "lc26_cache.blend", "LC26_Root"),
    "lc39": (SRC / "Launch-Complex-39A" / "blender" / "Launch-Complex-39A.blend", OUT / "lc39" / "lc39_cache.blend", "LC39_Root"),
    "lc41": (SRC / "Launch-Complex-41" / "blender" / "Launch-Complex-41.blend", OUT / "lc41" / "lc41_cache.blend", "LC41_Root"),
    "la3": (SRC / "Wallops-Launch-Area-3" / "blender" / "Wallops-Launch-Area-3.blend", OUT / "la3" / "la3_cache.blend", "LA3A_Root"),
}[WHICH]
AD_RING_Z = 28.47            # (titan_spec.py) the equipment / retrograde section joint
TALL = ("scout", "r7vostok", "atlasagena", "thorable", "atlascentaur", "protonk", "juno1", "juno2", "r7molniya", "titan3e", "titan3c", "mercuryatlas", "saturn5", "soyuz7k", "nova", "n1", "n1head", "ur700")
MAX_SIDE = {"titan": 2048, "lc19": 2048, **{k: 6144 for k in TALL}}.get(WHICH, 4096)    # (960 x 540 drafts, 1920 x 1080 finals)
MAX_SHORT = 2048 if WHICH in TALL else 1 << 20

commit = subprocess.run(["git", "-C", str(SOURCE.parents[2]), "log", "-1", "--format=%h", "--", SOURCE.parent.parent.name],
                        capture_output=True, text=True).stdout.strip()
dirty = subprocess.run(["git", "-C", str(SOURCE.parents[2]), "status", "--short", "--", SOURCE.parent.parent.name],
                       capture_output=True, text=True).stdout.strip()
if dirty:
    print("WARNING: uncommitted changes in the source:\n" + dirty)
if not commit:                                       # (never committed: the stamp says so, with the file's date)
    import datetime
    commit = "uncommitted " + datetime.datetime.fromtimestamp(SOURCE.stat().st_mtime).strftime("%Y-%m-%d %H:%M")

bpy.ops.wm.open_mainfile(filepath=str(SOURCE))
for c in bpy.data.collections:                       # (Saturn's three-stage variant is saved hidden: unhidden, so its parts
    c.hide_viewport = c.hide_render = False          # evaluate; the loader appends objects, never these collections)
bpy.context.view_layer.update()
root = bpy.data.objects[ROOT]
keep = {root} | set(root.children_recursive)
for extra in {"surveyor": ["SV_Adapter"], "mariner10": ["M10_Launch"], "luna15": ["KT_AdapterRoot"], "luna17": ["KT_AdapterRoot"], "mercury": ["MC_Root"], "soyuz7k": ["SZ_Ship"], "pvo": ["PVO_Launch"], "venera15": ["V15_AdapterRoot"], "venera7": ["V7_AdapterRoot"], "mariner6": ["M6_Launch"], "venera9": ["V9_AdapterRoot"], "mariner9": ["M9_Launch"], "mars2": ["M2_AdapterRoot"], "mars69": ["M69_AdapterRoot"], "x15": ["NB52_Root"], "e154": ["TU95_Root"], "l3": ["LK_FairingRoot", "LOK_Root"], "glp": ["DA_Root", "EOR_Root", "TUG_Root"], "pioneer10": ["P10_Stage3", "P10_Launch"], "ur700": ["UR7_Table_Root"]}.get(WHICH, []):   # (a second root, kept with its tree)
    keep |= {bpy.data.objects[extra]} | set(bpy.data.objects[extra].children_recursive)
if WHICH in ("baikonur", "site81"):                  # the steppe's plant sources: outside the root, instanced by its scatter
    for c in bpy.data.collections:                   # (`LC_Scatter`, `S81_Scatter`) from their own collections
        if c.name.startswith(("LCS_PL_", "S81_PL_")):
            keep |= set(c.all_objects)
if WHICH == "l3":                                   # (the deployed angles, from the model's own poses; then its rest)
    sys.path[:0] = [str(SOURCE.parent.parent / "scripts"), str(SOURCE.parent.parent / "scripts" / "lib")]
    import poses as _poses
    _poses.lunar(1.0)
    for o in keep:
        if o.name.startswith("LK_") and o.rotation_mode == "AXIS_ANGLE":
            o["lw_deploy_deg"] = math.degrees(o.rotation_axis_angle[0])
    _poses.lok_orbit(1.0)
    for o in keep:
        if o.name.startswith("LOK_") and o.rotation_mode == "AXIS_ANGLE":
            o["lw_deploy_deg"] = math.degrees(o.rotation_axis_angle[0])
    bpy.data.objects["LOK_Probe"]["lw_out_loc"] = list(bpy.data.objects["LOK_Probe"].location)
    _poses.rest()
if WHICH in ("voskhod", "l3"):                       # (the 3KV parts and the soft-landing pack are saved hidden: shown here
    for o in keep:                                   # in the viewport, so their places evaluate; hide_render stays)
        o.hide_viewport = False
        o.hide_set(False)
    bpy.context.view_layer.update()
for o in [o for o in bpy.data.objects if o not in keep]:
    bpy.data.objects.remove(o, do_unlink=True)
for o in keep:
    if WHICH in ("luna2", "juno1", "surveyor", "pegasus", "viking", "mercury", "mars2", "voskhod", "seaking", "mi4") and o.animation_data:   # (their rigs run on drivers: only the actions go)
        o.animation_data.action = None
    else:
        o.animation_data_clear()

if WHICH == "titan":                                 # the adapter in two: faces above the joint go to the retro section
    sm = bpy.data.objects["Gemini_ServiceModule"]
    z_local = AD_RING_Z - sm.matrix_world.translation.z
    bm = bmesh.new()
    bm.from_mesh(sm.data)
    upper = bmesh.new()
    upper.from_mesh(sm.data)
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.calc_center_median().z > z_local], context="FACES")
    bmesh.ops.delete(upper, geom=[f for f in upper.faces if f.calc_center_median().z <= z_local], context="FACES")
    retro_me = sm.data.copy()
    upper.to_mesh(retro_me)
    bm.to_mesh(sm.data)
    bm.free()
    upper.free()
    retro = sm.copy()
    retro.data = retro_me
    for c in sm.users_collection:
        c.objects.link(retro)
    sm.name, retro.name = "Gemini_Equipment", "Gemini_Retro"
    print("adapter split at z %.2f: equipment %d faces, retro %d" % (AD_RING_Z, len(sm.data.polygons), len(retro_me.polygons)))

if WHICH == "deltag":                                # the RV's thrust cone (below its base plane) on its own
    rv = bpy.data.objects["Biosat_RV"]
    bm = bmesh.new()
    bm.from_mesh(rv.data)
    cone = bmesh.new()
    cone.from_mesh(rv.data)
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.calc_center_median().z < -0.005], context="FACES")
    bmesh.ops.delete(cone, geom=[f for f in cone.faces if f.calc_center_median().z >= -0.005], context="FACES")
    cone_me = rv.data.copy()
    cone.to_mesh(cone_me)
    bm.to_mesh(rv.data)
    bm.free()
    cone.free()
    tc = rv.copy()
    tc.data = cone_me
    for c in rv.users_collection:
        c.objects.link(tc)
    tc.name = "Biosat_RV_ThrustCone"
    keep.add(tc)
    print("RV split at its base: RV %d faces, thrust cone %d" % (len(rv.data.polygons), len(cone_me.polygons)))

if WHICH == "saturn":                                # the SPS nozzle (below the SM's base plane, its origin) on its own
    sm = bpy.data.objects["Service_Module"]
    bm = bmesh.new()
    bm.from_mesh(sm.data)
    low = bmesh.new()
    low.from_mesh(sm.data)
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.calc_center_median().z < -0.05], context="FACES")
    bmesh.ops.delete(low, geom=[f for f in low.faces if f.calc_center_median().z >= -0.05], context="FACES")
    sps_me = sm.data.copy()
    low.to_mesh(sps_me)
    bm.to_mesh(sm.data)
    bm.free()
    low.free()
    sps = sm.copy()
    sps.data = sps_me
    for c in sm.users_collection:
        c.objects.link(sps)
    sps.name = "Service_Module_SPS"
    keep.add(sps)
    print("SM split at its base: SM %d faces, SPS %d" % (len(sm.data.polygons), len(sps_me.polygons)))

if WHICH == "r7vostok":                             # the entry hatch's cover on its own (the model's spec.py: pure Python)
    sys.path.insert(0, str(SOURCE.parent.parent / "scripts"))
    import spec as vk
    sa = bpy.data.objects["VK_SA"]
    dphi, polar, rad = vk.SA_HATCH["entry"]
    a, p = math.radians(vk.FRONT_PHI + dphi), math.radians(polar)
    axis = Vector((math.sin(p) * math.cos(a), math.sin(p) * math.sin(a), math.cos(p)))
    centre = Vector((0, 0, vk.SA_ZC - sa.matrix_world.translation.z))
    lim = math.asin(rad / vk.SA_R) + math.radians(1.0)

    def cover(f):
        d = f.calc_center_median() - centre
        return d.length > vk.SA_R + 0.002 and d.angle(axis) < lim
    bm = bmesh.new()
    bm.from_mesh(sa.data)
    lid = bmesh.new()
    lid.from_mesh(sa.data)
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if cover(f)], context="FACES")
    bmesh.ops.delete(lid, geom=[f for f in lid.faces if not cover(f)], context="FACES")
    lid_me = sa.data.copy()
    lid.to_mesh(lid_me)
    bm.to_mesh(sa.data)
    bm.free()
    lid.free()
    h = sa.copy()
    h.data = lid_me
    for c in sa.users_collection:
        c.objects.link(h)
    h.name = "VK_SA_Hatch"
    keep.add(h)
    print("sphere split: sphere %d faces, hatch cover %d" % (len(sa.data.polygons), len(lid_me.polygons)))

if WHICH == "atlascentaur":                          # the frost: a value node in place of the object attribute
    done = set()
    for o in keep:
        for slot in getattr(o, "material_slots", []):
            mat = slot.material
            if mat is None or mat.name in done or not mat.node_tree:
                continue
            nt = mat.node_tree
            att = nt.nodes.get("Frost")
            if att is None or att.type != "ATTRIBUTE":
                continue
            val = nt.nodes.new("ShaderNodeValue")
            val.outputs[0].default_value = 0.0
            for link in list(att.outputs["Fac"].links):
                nt.links.new(val.outputs[0], link.to_socket)
            nt.nodes.remove(att)
            val.name = val.label = "Frost"
            done.add(mat.name)
    print("frost value nodes in", sorted(done))
    if not done:
        raise SystemExit("no frost Attribute nodes found: the source changed")

missing = [im.name for im in bpy.data.images if im.source == "FILE" and im.users and not im.size[0]]
if missing:
    raise SystemExit(f"images without pixels (regenerate the source's textures/): {missing}")
for im in bpy.data.images:
    if im.source != "FILE" or not im.size[0]:
        continue
    w0, h0 = w, h = im.size
    while max(w, h) > MAX_SIDE or min(w, h) > MAX_SHORT:
        w, h = w // 2, h // 2
    if (w, h) != (w0, h0):
        im.scale(w, h)
        print("scaled", im.name, (w0, h0), "->", tuple(im.size))
for o in sorted(keep, key=lambda o: o.name):
    print(o.name, o.type, len(o.data.polygons) if o.type == "MESH" else "", "parent", o.parent.name if o.parent else None,
          "at", tuple(round(v, 3) for v in o.matrix_world.translation), o.rotation_mode,
          tuple(round(v, 4) for v in (o.rotation_axis_angle if o.rotation_mode == "AXIS_ANGLE" else o.rotation_euler)),
          "bounds z", (round(min((o.matrix_world @ v.co).z for v in o.data.vertices), 3),
                       round(max((o.matrix_world @ v.co).z for v in o.data.vertices), 3)) if o.type == "MESH" else "")
root["source_commit"] = commit + ("+dirty" if dirty and not commit.startswith("uncommitted") else "")
CACHE.parent.mkdir(parents=True, exist_ok=True)
bpy.ops.file.pack_all()
bpy.ops.outliner.orphans_purge(do_recursive=True)
bpy.ops.wm.save_as_mainfile(filepath=str(CACHE), compress=True, relative_remap=False)
print("saved", CACHE, "from", commit)
