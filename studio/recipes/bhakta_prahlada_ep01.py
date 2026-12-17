"""Choreography for stories/bhakta_prahlada_ep01.yaml (The Gatekeepers' Curse).

Only studio.director tools are used. Deviations from the spec until poses exist:
bowing/kneeling is a sink + forward lean of the standing rig; the four Kumaras are one
frozen rig instanced four times; Hiranyaksha is shown only as a dark silhouette (no rig
of his own yet), using the Hiranyakashipu rig mirrored.
"""
import math
import os

import numpy as np

from .. import fxart
from ..director import ease, ease_out_back
from ..story import BASE_DIR
from .prahlada_narasimha import bg_plane, place, spin, two_shot

GATE = "vaikuntha_seventh_gate"
STORM = "diti_hermitage_storm"
GOLD = (1.0, 0.82, 0.4)


def chunk_index(sc, word, line=0):
    """First caption chunk of a line that contains `word` (falls back to the middle)."""
    ch = sc.lines[line]["chunks"]
    for i, c in enumerate(ch):
        if word in c:
            return i
    return len(ch) // 2


# Cue words per language: the Hindi word a beat is timed on, and its Telugu counterpart.
CUES = {"जय": "జయుడు", "ज्ञान": "జ్ఞానం", "जाओ": "వెళ్ళండి", "शत्रु": "శత్రువులుగా",
        "लौट": "తిరిగి", "दिति": "దితి", "हिरण्याक्ष": "హిరణ్యాక్షుడు"}


def cue_at(sc, hi_word, fallback, line=0):
    """Chunk index of a beat's cue word in whichever language is being rendered."""
    text = sc.lines[line]["text"]
    for w in (hi_word, CUES.get(hi_word)):
        if w and w in text:
            return chunk_index(sc, w, line)
    return fallback


def eye_row(c):
    """Design-pixel row of a rig's eyes (206 on the v1 Hiranyakashipu)."""
    eyes = c["rig"]["face"]["eyes"]
    return sum(e["c"][1] for e in eyes) / len(eyes)


def guards(sc, sink=None, x=0.72, y=0.4):
    """Vijaya stage-left, Jaya stage-right: their staffs sit on the gate side."""
    sc.char("vijaya", -x, y)
    sc.char("jaya", x, y)
    if sink:
        t0, depth = sink
        for cid, lean in (("jaya", 1), ("vijaya", -1)):
            fs = list(sc.span(0, sc.dur))
            sc.track(cid, "z", [-depth * float(ease((sc.T[i] - t0) / 0.7)) for i in fs], fs)
            sc.bone(cid, "torso", [lean * -7 * float(ease((t - t0) / 0.7)) for t in sc.T], add=True)
            sc.bone(cid, "head", [-5 * float(ease((t - t0) / 0.7)) for t in sc.T], add=True)


def staffs_crossed(sc, t, angle=32):
    for cid, s in (("jaya", 1), ("vijaya", -1)):
        sc.bone(cid, "staff", [s * angle * float(ease_out_back((tt - t) / 0.28, 1.2)) for tt in sc.T])


def aura(sc, name, x, y, z, size, op=0.45, t0=None, t1=None):
    sc.plane(name, fxart.radial_glow("glow_gold", GOLD), size, size, (x, y, z),
             t0, t1, blend="add", opacity=[op] * sc.n)


# ------------------------------------------------------------------------- S01
def S01(sc):
    """Hiranyakashipu's face → gold flash → Jaya at the gate."""
    sc.bg = None
    tc = sc.chunk_time(0, 1)
    bg_plane(sc, "asura_throne_room", 0, tc, tint=[1, 0.86, 0.84])
    bg_plane(sc, GATE, tc, sc.dur)
    h = sc.char("hiranyakashipu", 0.0, 0.0)
    sc.visible("hiranyakashipu", 0, tc)
    eyes_z = (h["ry"] - eye_row(h)) * h["k"]
    sc.camera(0, tc, lambda p: sc.frame_on(0.0, eyes_z - 0.12, 1.05 - 0.2 * ease(p), 0.0))
    j = sc.char("jaya", 0.0, 0.0)
    sc.visible("jaya", tc, sc.dur)
    sc.close_up("jaya", tc, sc.dur, frac=0.5, push=0.1)
    sc.flash(tc - 0.05, hold=0.1, fade=0.5)
    aura(sc, "gate_glow", 0, 1.5, 1.4, 4.0, op=0.35, t0=tc, t1=sc.dur)
    sc.sfx_at("low_boom_hit", 0.02, -6)
    sc.sfx_at("gold_shimmer", tc - 0.1, -10)


# ------------------------------------------------------------------------- S02
def S02(sc):
    guards(sc)
    ts = sc.chunk_time(0, cue_at(sc, "जय", len(sc.lines[0]["chunks"]) - 1))
    sc.camera(0, ts, lambda p: sc.frame_on(0.0, 4.2 - 3.0 * ease(p), 5.5 - 2.3 * ease(p), 0.4))
    sc.camera(ts, sc.dur, lambda p: sc.frame_on(0.0, 1.15, 3.1 - 0.25 * ease(p), 0.4))
    aura(sc, "gate_glow", 0, 1.6, 1.6, 4.5, op=0.3)
    sc.sfx_at("gold_shimmer", 0.2, -16)


# ------------------------------------------------------------------------- S03
def S03(sc):
    """Four Kumaras walk to the gate; then a close-up of the eldest."""
    tsplit = sc.chunk_time(0, cue_at(sc, "ज्ञान", 2))
    xs = [-1.95, -1.4, -0.85, -0.3]
    for i, x0 in enumerate(xs):
        cid = f"kumara_{i}"
        sc.char("kumara", x0, 0.2 + 0.15 * (i % 2), key=cid)
        ph = i * 0.9
        fs = list(sc.span(0, tsplit))
        sc.track(cid, "x", [x0 + 0.55 * sc.T[f] / max(tsplit, 1e-3) * 1.6 for f in fs], fs)
        sc.track(cid, "z", [0.025 * abs(math.sin(math.pi * 2.0 * sc.T[f] + ph)) for f in fs], fs)
        sc.bone(cid, "torso", [1.5 * math.sin(2 * math.pi * 2.0 * t + ph) for t in sc.T], add=True)
        sc.visible(cid, 0, tsplit if i else sc.dur)
    sc.camera(0, tsplit, lambda p: sc.frame_on(-0.75 + 0.85 * p, 0.85, 3.0, 0.3))
    # the eldest, alone, for "great in wisdom… yet like five-year-olds"
    fs = list(sc.span(tsplit, sc.dur))
    sc.track("kumara_0", "x", [0.0] * len(fs), fs)
    sc.track("kumara_0", "z", [0.0] * len(fs), fs)
    sc.chars["kumara_0"]["x"] = 0.0          # framing follows where he has walked to
    sc.close_up("kumara_0", tsplit, sc.dur, frac=0.7, push=0.1)
    aura(sc, "k_aura", 0.0, 0.35, 0.6, 1.6, op=0.3, t0=tsplit, t1=sc.dur)
    sc.sfx_at("gold_shimmer", tsplit, -16)


# ------------------------------------------------------------------------- S04
def S04(sc):
    guards(sc)
    tx = 0.25
    staffs_crossed(sc, tx)
    sc.camera(0, 0.9, lambda p: two_shot(sc, ["vijaya", "jaya"], 0.3 + 0.7 * float(ease(p)), low=True))
    sc.shake(tx + 0.2, 0.45, amp=0.03, roll=0.6)
    sc.sfx_at("whoosh", tx - 0.1, -14)
    sc.sfx_at("impact_heavy", tx + 0.2, -8)
    sc.close_up("jaya", 0.9, sc.dur, frac=0.55, push=0.08)


# ------------------------------------------------------------------------- S05
def S05(sc):
    """The eldest Kumara's eyes flash: wind and light."""
    c = sc.char("kumara", 0.0, 0.0)
    tg = sc.chunk_time(0, cue_at(sc, "जाओ", 1))
    sc.close_up("kumara", 0, tg, frac=0.62, push=0.1)
    sc.camera(tg, sc.dur, lambda p: sc.frame_on(0.0, 0.62, 1.35 - 0.15 * ease(p), 0.0, tilt=3))
    if "arm_r" in c["rig"]["bones"]:                # v2 Kumara has no cut-out arm
        sc.bone("kumara", "arm_r", [float(-35 * ease((t - tg + 0.2) / 0.35)) for t in sc.T])
    glow, (x0, y0, x1, y1) = fxart.eye_glow(c["rig"], "eyes_kumara")
    gx, gz = sc.world("kumara", (x0 + x1) / 2, (y0 + y1) / 2)
    op = [0.0 if t < tg else float(min(1, (t - tg) / 0.25)) * (0.7 + 0.3 * math.sin(9 * t)) for t in sc.T]
    sc.plane("k_eyes", glow, (x1 - x0) * c["k"], (y1 - y0) * c["k"], (gx, -0.02, gz), blend="add", opacity=op)
    burst = [float(0.6 + 2.5 * ease((t - tg) / 0.6)) for t in sc.T]
    sc.plane("k_rays", fxart.rays(), 3.0, 3.0, (0.0, 0.6, 0.75), tg, sc.dur, blend="add",
             track={"s": burst, "rot": (10 * sc.T).tolist()}, opacity=[0.55] * sc.n)
    sc.flash(tg, hold=0.04, fade=0.35)
    sc.shake(tg, 1.2, amp=0.02, roll=0.5)
    sc.sfx_at("whoosh", tg - 0.2, -8)
    sc.sfx_at("low_boom_hit", tg, -6)


# ------------------------------------------------------------------------- S06
def S06(sc):
    guards(sc, sink=(0.15, 0.35))
    sc.camera(0, 1.3, lambda p: sc.frame_on(0.0, 1.6 - 0.5 * ease(p), 3.3, 0.4, tilt=-6 * float(ease(p))))
    sc.chars["vijaya"]["head_z"] -= 0.35     # framing follows the kneel
    sc.close_up("vijaya", 1.3, sc.dur, frac=0.55, push=0.06)
    sc.sfx_at("low_boom_hit", 0.3, -18)


# ------------------------------------------------------------------------- S07
def S07(sc):
    """Golden light: Vishnu with Lakshmi in the gate."""
    v = sc.char("vishnu", 0.15, 1.2)
    sc.char("lakshmi", -0.95, 1.35, blinks=False)
    if "chakra" in v["rig"]["bones"]:
        spin(sc, "vishnu", 0.3)
    ta = 0.35
    for cid in ("vishnu", "lakshmi"):
        place(sc, cid, 0, sc.dur, s=lambda u: 0.85 + 0.15 * ease(u * 3))
    sc.plane("v_rays", fxart.rays(), 6.0, 6.0, (0.0, 1.6, 1.4), blend="add",
             track={"rot": (5 * sc.T).tolist()}, opacity=[float(0.45 * ease((t - ta) / 0.6)) for t in sc.T])
    aura(sc, "v_aura", 0.15, 1.3, 1.3, 3.6, op=0.35)
    sc.flash(ta, hold=0.05, fade=0.45)
    sc.camera(0, sc.dur, lambda p: sc.frame_on(-0.35, 1.25, 3.3 - 0.35 * ease(p), 1.2))
    sc.sfx_at("shankha_soft", ta, -8)
    sc.sfx_at("gold_shimmer", ta + 0.3, -12)


# ------------------------------------------------------------------------- S08
def S08(sc):
    v = sc.char("vishnu", 0.0, 0.0)
    if "chakra" in v["rig"]["bones"]:
        spin(sc, "vishnu", 0.3)
    aura(sc, "v_aura", 0.0, 0.25, v["head_z"] - 0.2, 2.4, op=0.4)
    sc.close_up("vishnu", 0, sc.dur, frac=0.55, push=0.08)


# ------------------------------------------------------------------------- S09
def S09(sc):
    v = sc.char("vishnu", 0.0, 1.6)
    guards(sc, sink=(-1.0, 0.35), x=0.9, y=0.0)
    if "chakra" in v["rig"]["bones"]:
        spin(sc, "vishnu", 0.3)
    aura(sc, "v_aura", 0.0, 1.8, 1.4, 3.6, op=0.4)
    t1 = sc.chunk_time(0, cue_at(sc, "शत्रु", 1))
    t2 = sc.chunk_time(0, cue_at(sc, "लौट", 2))
    sc.close_up("vishnu", 0, t1, frac=0.5, push=0.05)
    sc.camera(t1, t2, lambda p: two_shot(sc, ["vijaya", "jaya"], float(ease(p)), low=False))
    sc.camera(t2, sc.dur, lambda p: sc.frame_on(0.0, 1.3, 3.0 + 0.9 * ease(p), 0.6))


# ------------------------------------------------------------------------- S10
def S10(sc):
    """Two streaks of light fall from Vaikuntha; storm over Diti's hermitage."""
    sc.bg = None
    tb = sc.chunk_time(0, cue_at(sc, "दिति", 1))
    tn = sc.chunk_time(0, cue_at(sc, "हिरण्याक्ष", 2))
    bg_plane(sc, GATE, 0, tb, tint=[0.55, 0.5, 0.6])
    streak = fxart.radial_glow("glow_white", (1.0, 0.95, 0.8))
    for i, x in enumerate((-0.35, 0.35)):
        sc.plane(f"streak_{i}", streak, 0.35, 1.6, (x, 0.0, 0.0), 0, tb, blend="add",
                 track={"z": [2.6 - 3.6 * float(ease(t / max(tb, 0.1))) + 0.2 * i for t in sc.T]},
                 opacity=[0.95] * sc.n)
    sc.camera(0, tb, lambda p: sc.frame_on(0.0, 1.6 - 1.0 * ease(p), 3.4, 0.0, tilt=-4))
    sc.sfx_at("whoosh", 0.1, -8)
    bg_plane(sc, STORM, tb, sc.dur)
    for i, (x, m) in enumerate(((-0.65, False), (0.65, True))):
        key = f"asura_{i}"
        h = sc.char("hiranyakashipu", x, 0.6, mirror=m, tint=[0.0, 0.0, 0.0], blinks=False, key=key)
        sc.visible(key, tb, sc.dur)
        place(sc, key, tb, sc.dur, z=lambda u: -0.9 * (1 - ease(u * 1.8)))
        glow, (x0, y0, x1, y1) = fxart.eye_glow(h["rig"], "eyes_hk")
        gx, gz = sc.world(key, (x0 + x1) / 2, (y0 + y1) / 2)
        fs = list(sc.span(tb, sc.dur))
        zt = sc.chars[key]["track"]["z"]
        op = [0.0 if t < tn else float(min(1, (t - tn) / 0.3)) for t in sc.T]
        sc.plane(f"a_eyes_{i}", glow, (x1 - x0) * h["k"], (y1 - y0) * h["k"], (gx, 0.58, gz),
                 blend="add", opacity=op, track={"z": [gz + zt[f] if f < len(zt) else gz for f in range(sc.n)]})
    sc.camera(tb, sc.dur, lambda p: sc.frame_on(0.0, 1.5, 4.4 - 0.8 * ease(p), 0.6))
    for k, tl in enumerate((tb + 0.1, tn - 0.15)):
        sc.flash(tl, hold=0.05, fade=0.25, name=f"lightning_{k}")
        sc.sfx_at("impact_heavy", tl, -10)
    sc.shake(tn, 0.5, amp=0.03, roll=0.6)


# ------------------------------------------------------------------------- S11
def S11(sc):
    c = sc.char("hiranyakashipu", 0.0, 0.0)
    eyes_z = (c["ry"] - eye_row(c)) * c["k"]
    sc.camera(0, sc.dur, lambda p: sc.frame_on(0.0, eyes_z - 0.1, 0.98 - 0.25 * ease(p), 0.0))
    t_open = 0.6
    sc.eyes_closed("hiranyakashipu", 0, t_open)
    glow, (x0, y0, x1, y1) = fxart.eye_glow(c["rig"], "eyes_hk")
    gx, gz = sc.world("hiranyakashipu", (x0 + x1) / 2, (y0 + y1) / 2)
    op = [0.0 if t < t_open else float(min(1, (t - t_open) / 0.35)) * (0.75 + 0.25 * math.sin(7 * t))
          for t in sc.T]
    sc.plane("eye_glow", glow, (x1 - x0) * c["k"], (y1 - y0) * c["k"], (gx, -0.02, gz),
             blend="add", opacity=op)
    sc.sfx_at("low_boom_hit", t_open, -10)
    txt = sc.spec["onscreen_text"][sc.tl["lang"]][0]
    sc.card(txt, sc.lines[0]["e"] - 0.2, sc.dur, 0.15, "ep01_next")


RECIPES = {f"S{i:02d}": globals()[f"S{i:02d}"] for i in range(1, 12)}
