"""Two craft meeting, slowly (the user, 2026-12-09: "the second capsule comes in way too fast and then brakes unrealisticly
hard"; the joint flight's fix, mercury_space's RV_*, made the rule for every approach and docking).

Every meeting clip draws its chaser's gap (to its stop, or to contact) from here, so they all move alike:
- **Closing in** (`gemini-/apollo-/soyuz-rendezvous-target-approach`): drifting in at RV_V0 (a walking pace), its braking
  puffs from RV_TB, a long ease-out to its station RV_SETTLE in; 8 s long (RV_D), the drawn reveal and radio kept.
- **The LOKs' rendezvous** (`soyuz-rendezvous`, `soyuz-lok-rendezvous`): the same glide, slower and shorter.
- **Target approach** (Gemini, Soyuz, the EOR tug, the Transtage): the last few metres to its station, braking from the first
  puff (0.2 s); the glitch closes too fast and brakes firmly, the failure can't brake and slides past.
- **Docking** (Gemini, Soyuz, the LOK and LK, Apollo's ascent stage and the S-IVB, the tug, the Transtage, the Langley):
  nose in from 3 m, slowing from 1.4 to a docking crawl (0.3 m/s), contact at DK_CONTACT (3.6 s; was 5 m in 1.8 s),
  latched 0.2 s later; the reveal, the radio and the later puffs moved with it (DK_MOVES).

`RETIME` (ranger_space.drawn applies it) gives each clip its lengths and moved cues, so every module's main() and sidecar
writer agree. Kept free of Blender and of the clip modules (ranger_space imports it)."""
import math


def smooth(x):
    x = max(0.0, min(1.0, x))
    return x * x * (3 - 2 * x)


class Glide:
    """Drifting in at `v0`, braking from `tb`: the speed falling as (1-u)^2 to a stop at `stop`, `settle` s in."""

    def __init__(self, stop, v0, tb, settle):
        self.stop, self.v0, self.tb = stop, v0, tb
        self.T = settle - tb
        self.g0 = stop + v0 * (tb + self.T / 3)

    def gap(self, t):
        if t <= self.tb:
            return self.g0 - self.v0 * t
        u = min(1.0, (t - self.tb) / self.T)
        return self.g0 - self.v0 * self.tb - self.v0 * self.T / 3 * (1 - (1 - u) ** 3)

    def speed(self, t):
        if t <= self.tb:
            return self.v0
        u = min(1.0, (t - self.tb) / self.T)
        return self.v0 * (1 - u) ** 2

    def stop_at(self, t, tf, g_stop):
        """From `tf`, braked to a stop at `g_stop` (an ease-out from its speed there)."""
        if t <= tf:
            return self.gap(t)
        g1, v1 = self.gap(tf), self.speed(tf)
        T2 = 3 * (g1 - g_stop) / max(v1, 1e-6)
        u = min(1.0, (t - tf) / T2)
        return g1 - v1 * T2 / 3 * (1 - (1 - u) ** 3)

    def pushed(self, t, tf, a):
        """From `tf`, its braking gone and pushed at `a` (m/s^2; + closing, - backing away)."""
        if t <= tf:
            return self.gap(t)
        w = t - tf
        return self.gap(tf) - self.speed(tf) * w - 0.5 * a * w * w


# --- closing in ------------------------------------------------------------------------------------------------------

RV_V0, RV_TB, RV_SETTLE = 3.0, 1.6, 7.5        # the drift's speed, the first braking puff, stopped by
RV_FORK = 2.1                                  # (the drawn fork) glitch: braking too hard, it stops RV_SHORT farther off
RV_SHORT = 2.5
RV_AWAY = 1.0                                  # failure: pushed back at this (m/s^2): it turns and drifts away
RV_D = {"success": 8.0, "glitch": 8.0, "failure": 7.0}
RV_PUFFS = {"success": [1.6, 2.0, 2.4, 3.4, 4.6, 5.8], "glitch": [1.6, 2.0, 2.4], "failure": [1.6, 2.0, 2.6]}


def rv_gap(variant, t, stop):
    g = Glide(stop, RV_V0, RV_TB, RV_SETTLE)
    if variant == "glitch":
        return g.stop_at(t, RV_FORK, stop + RV_SHORT)
    if variant == "failure":
        return g.pushed(t, RV_FORK, -RV_AWAY)
    return g.gap(t)


# --- the LOKs' rendezvous ---------------------------------------------------------------------------------------------

LR_GLIDE = dict(v0=2.0, tb=1.4, settle=5.2)    # (its puff at 1.4 the braking's; the drift after 2.2 the builder's own)


def lr_gap(t, stop):
    return Glide(stop, **LR_GLIDE).gap(t)


# --- target approach --------------------------------------------------------------------------------------------------

TA_V0, TA_TB, TA_SETTLE, TA_FORK = 2.5, 0.2, 6.0, 1.9
TA_FAST, TA_BRAKE, TA_MIN = 2.0, 1.2, 3.5      # glitch: pushed at TA_FAST for 0.5 s, then braked at TA_BRAKE (no nearer than TA_MIN)
TA_SLIDE = 0.6                                 # failure: no braking, a jet stuck pushing it on (m/s^2)
TA_PUFFS = {"success": [(0.2, 1), (1.6, 1), (3.4, 1)], "glitch": [(0.2, 1), (2.4, 1)], "failure": [(0.2, 1), (2.4, -1)]}


def ta_gap(variant, t, stop):
    g = Glide(stop, TA_V0, TA_TB, TA_SETTLE)
    if variant == "success" or t <= TA_FORK:
        return g.gap(t)
    g1, v1 = g.gap(TA_FORK), g.speed(TA_FORK)
    if variant == "failure":
        return g.pushed(t, TA_FORK, TA_SLIDE)
    w = t - TA_FORK                                       # glitch: closing too fast, then a firm brake from 2.4 s
    if w <= 0.5:
        return g1 - v1 * w - 0.5 * TA_FAST * w * w
    g2, v2 = g1 - v1 * 0.5 - 0.5 * TA_FAST * 0.25, v1 + TA_FAST * 0.5
    b = (w - 0.5)
    tb = v2 / TA_BRAKE
    b = min(b, tb)
    return max(TA_MIN, g2 - v2 * b + 0.5 * TA_BRAKE * b * b)


# --- docking ----------------------------------------------------------------------------------------------------------

DK_GAP0, DK_CONTACT, DK_V1 = 3.0, 3.6, 0.3     # from 3 m, contact at 3.6 s at 0.3 m/s (slowing evenly from DK_V0)
DK_V0 = 2 * DK_GAP0 / DK_CONTACT - DK_V1
DK_LATCH = {"success": 3.8, "glitch": 5.2, "failure": None}
DK_BOUNCE, DK_BACK = 0.3, 1.6                  # glitch: off 0.3 m and back in over 1.6 s; failure: backs away
DK_PUFFS = {"success": [0.4], "glitch": [0.4, 4.3], "failure": [0.4, 4.0, 5.0]}


def dk_gap(variant, t, bounce=DK_BOUNCE):
    """The nose short of docked (m): in at a crawl, contact at DK_CONTACT."""
    if t <= DK_CONTACT:
        return DK_GAP0 - DK_V0 * t + (DK_V0 - DK_V1) / (2 * DK_CONTACT) * t * t
    w = t - DK_CONTACT
    if variant == "glitch":
        return bounce * math.sin(math.pi * min(1.0, w / DK_BACK))
    if variant == "failure":
        return 0.8 * smooth((w - 0.4) / 1.6) + 0.3 * max(0.0, w - 1.4)
    return 0.0


def dk_latched(variant, t):
    return DK_LATCH[variant] is not None and t >= DK_LATCH[variant]


DK_MOVES = {"success": [(2.0, 3.8), (2.05, 3.85)],
            "glitch": [(2.4, 4.3), (3.4, 5.2), (3.45, 5.25)],
            "failure": [(2.4, 4.0), (3.2, 5.0), (3.4, 5.2), (3.45, 5.25)]}


# --- the clips' timings -----------------------------------------------------------------------------------------------

def _moved(d, moves):
    def mv(x):
        for a, b in moves:
            if abs(x - a) < 0.011:
                return b
        return x
    d = dict(d)
    if "revealAt" in d:
        d["revealAt"] = mv(d["revealAt"])
    d["cues"] = sorted((dict(c, at=mv(c["at"])) for c in d.get("cues", [])), key=lambda c: c["at"])
    return d


def _rv(d, v):
    return dict(d, duration=RV_D[v])


def _ta(d, v):                                  # its braking puffs heard (the drawn had the first and the fork's only)
    have = {round(c["at"], 2) for c in d.get("cues", [])}
    heard = TA_PUFFS[v] + [p for p in TA_PUFFS["success"] if p[0] < TA_FORK and p not in TA_PUFFS[v]]   # (alike before
    #   the fork in every variant, ReplayClipsTest: the success's small puff at 1.6 heard in all three, user 2026-12-14)
    cues = list(d.get("cues", [])) + [dict(at=tp, sound="rcs-puff") for tp, _ in heard if round(tp, 2) not in have]
    return dict(d, cues=sorted(cues, key=lambda c: c["at"]))


def _dk(d, v):
    return _moved(d, DK_MOVES[v])


RETIME = {}
for _c in ("gemini-rendezvous-target-approach", "apollo-rendezvous-target-approach", "soyuz-rendezvous-target-approach",
           "soyuz-joint", "soyuz-lok-joint"):
    RETIME[_c] = _rv
for _c in ("gemini-target-approach", "soyuz-target-approach", "gemini-eor-tug-approach", "gemini-eor-tug-approach-empty",
           "transtage-target-approach"):
    RETIME[_c] = _ta
FLAG_LEAD = {"apollo-flag": 8.667}  # the flag clips that open on the ladder (da_moon.LADDER_SHOTS, then the slow walk's stop:
                                    # 260 frames in all): the story that much later


def _lead(sec):
    def shift(d, v):
        d = dict(d, duration=round(d["duration"] + sec, 3))
        if "revealAt" in d:
            d["revealAt"] = round(d["revealAt"] + sec, 3)
        d["cues"] = [dict(c, at=round(c["at"] + sec, 3)) for c in d.get("cues", [])]
        return d
    return shift


for _c, _s in FLAG_LEAD.items():
    RETIME[_c] = _lead(_s)
SLOWED = {"apollo-transposition": (2.0, {"success": (1.0, 3.2), "glitch": (1.0, 4.7), "failure": (1.0, 4.7)})}
# a stretch of a clip played slower (factor, {variant: (from, to)} in the drawn timing): the CSM's turn round (the user's,
# 2026-12-13: it whipped round): `slowed_new` maps a drawn time to the clip's, `slowed_story` a clip time back


def slowed_new(clip, v, x):
    k, w = SLOWED[clip][0], SLOWED[clip][1][v]
    return x if x <= w[0] else w[0] + k * (x - w[0]) if x <= w[1] else x + (k - 1) * (w[1] - w[0])


def slowed_story(clip, v, t):
    k, w = SLOWED[clip][0], SLOWED[clip][1][v]
    e = w[0] + k * (w[1] - w[0])
    return t if t <= w[0] else w[0] + (t - w[0]) / k if t <= e else t - (k - 1) * (w[1] - w[0])


def _slowed(clip):
    def stretch(d, v):
        m = lambda x: round(slowed_new(clip, v, x), 3)
        d = dict(d, duration=m(d["duration"]))
        if "revealAt" in d:
            d["revealAt"] = m(d["revealAt"])
        d["cues"] = [dict(c, at=m(c["at"])) for c in d.get("cues", [])]
        return d
    return stretch


SOFT_HELI = 1.0    # the soft landings' recovery helicopter shows from here (vostok_flight.build_soft), its rotors heard (the user's,
#                    2026-12-13: it swooped in from 2.433 s, the drawn cue)


def _heli(d, v):
    return dict(d, cues=sorted((dict(c, at=SOFT_HELI) if c["sound"] == "helicopter" else c for c in d.get("cues", [])),
                               key=lambda c: c["at"]))


for _c in ("soyuz-landing-and-recovery", "voskhod-landing-and-recovery", "lk-700-landing-and-recovery"):
    RETIME[_c] = _heli
for _c in SLOWED:
    RETIME[_c] = _slowed(_c)
for _c in ("gemini-docking", "soyuz-docking", "soyuz-lok-docking-lk", "soyuz-lok-docking-lk-moon", "apollo-docking-asc",
           "apollo-docking-asc-moon", "apollo-docking-sivb", "gemini-eor-tug-docking", "gemini-eor-tug-docking-empty",
           "transtage-docking", "langley-docking", "langley-docking-moon"):
    RETIME[_c] = _dk
