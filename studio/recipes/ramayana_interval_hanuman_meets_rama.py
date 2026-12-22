"""Choreography for stories/ramayana_interval_hanuman_meets_rama.yaml (Kishkindha 3).

Camera (user, 2026-12-17): normal eye-level cinematic framing only. No low, high,
worm's-eye or dutch angles: drama comes from lens choice, distance and slow push-ins.
Valmiki (the Ramayana's own narrator) is shown speaking the narrator line, then we cut to
the brothers.

Rama, Lakshmana, the ascetic (staff) and Hanuman (gada on the shoulder) carry long props
that cross a weight band: never rotate their torso bone, and Hanuman's head stays still
(long props must not be mesh-warped). Speakers are placed with key=<cast speaker> so
lip-sync lands on them: Valmiki as "narrator", the ascetic as "hanuman".

Beats are timed by fractions of a line snapped to caption-chunk boundaries (`at_frac`), so
one recipe serves hi, kn and te.
"""
import math

import numpy as np

from .. import fxart
from ..director import ease

HILL = "rishyamuka"
GOLD = (1.0, 0.82, 0.4)


def at_frac(sc, f, line=0):
    ln = sc.lines[line]
    t = ln["s"] + f * (ln["e"] - ln["s"])
    b = ln["bounds"]
    return float(min(b[1:-1], key=lambda x: abs(x - t))) if len(b) > 2 else float(t)


def big_bg(sc, f=1.5, anchor=0.35):
    from ..director import BG_PLACE
    H = BG_PLACE["height"]
    pivot = BG_PLACE["z"] - H / 2 + anchor * H
    sc.set_bg(HILL, width=BG_PLACE["width"] * f, height=H * f, z=pivot + (0.5 - anchor) * H * f)


def place(sc, cid, t0, t1, **vals):
    fs = list(sc.span(t0, t1))
    u = np.linspace(0, 1, max(len(fs), 1))
    for k, v in vals.items():
        sc.track(cid, k, v(u) if callable(v) else [v] * len(fs), fs)


def level(sc, x, z, y_char, vh, lens):
    """Eye-level camera: height z, no tilt, framing vh at depth y_char."""
    d = vh / 2 / (18 / lens)
    return [x, y_char - d, z, lens, 0.0, 0.0]


def eye_z(c):
    eyes = c["rig"]["face"]["eyes"]
    return (c["ry"] - sum(e["c"][1] for e in eyes) / len(eyes)) * c["k"]


def still_head(sc, cid):
    sc.bone(cid, "head", [0.0] * sc.n)


def walk(sc, cid, t0, t1, y0, y1, x0, x1, rate=1.7):
    """Walking towards the camera: depth and x glide, a small step bob."""
    place(sc, cid, t0, t1, y=lambda u: y0 + (y1 - y0) * u, x=lambda u: x0 + (x1 - x0) * u,
          z=lambda u: 0.035 * np.abs(np.sin(np.pi * rate * (t1 - t0) * u)))


# ------------------------------------------------------------------------- S01
def S01(sc):
    """Valmiki begins the telling (50 mm medium); cut to the brothers walking up the hill
    towards us (35 mm wide)."""
    big_bg(sc, 1.6)
    tc = at_frac(sc, 0.42)
    v = sc.char("valmiki", 0.0, 1.0, key="narrator")
    sc.visible("narrator", 0, tc)
    sc.char("rama", -0.3, 2.4)
    sc.char("lakshmana", 0.45, 2.9)
    for cid in ("rama", "lakshmana"):
        sc.visible(cid, tc, sc.dur)
    walk(sc, "rama", tc, sc.dur, 2.4, 1.8, -0.3, -0.25)
    walk(sc, "lakshmana", tc, sc.dur, 2.9, 2.3, 0.45, 0.4, rate=1.8)
    ev = eye_z(v)
    sc.camera(0, tc, lambda p: level(sc, 0.0, ev - 0.35, 1.0, 1.9 - 0.25 * ease(p), 50))
    sc.camera(tc, sc.dur, lambda p: level(sc, 0.05, 1.25, 1.9, 4.0 - 0.6 * ease(p), 35))
    sc.sfx_at("wind_fall", 0.0, -28)


# ------------------------------------------------------------------------- S02
def S02(sc):
    """The ascetic walks in and greets them: 40 mm medium-wide, slow push in."""
    big_bg(sc, 1.5)
    tin = 1.0
    h = sc.char("hanuman_ascetic", 0.55, 1.0, key="hanuman")
    place(sc, "hanuman", 0, tin, x=lambda u: 0.55 - 0.4 * ease(u),
          z=lambda u: 0.03 * np.abs(np.sin(np.pi * 2 * u)))
    place(sc, "hanuman", tin, sc.dur, x=0.15, z=0.0)
    ez = eye_z(h)
    sc.camera(0, sc.dur, lambda p: level(sc, 0.1 + 0.05 * ease(p), ez - 0.45, 1.0, 3.0 - 0.6 * ease(p), 40))


# ------------------------------------------------------------------------- S03
def S03(sc):
    """'I am Sugriva's minister… Hanuman': 70 mm close, a small humble bow of the head."""
    big_bg(sc, 1.5)
    h = sc.char("hanuman_ascetic", 0.0, 0.9, key="hanuman")
    ez = eye_z(h)
    sc.camera(0, sc.dur, lambda p: level(sc, 0.02, ez - 0.22, 0.9, 1.35 - 0.15 * ease(p), 70))
    tb = at_frac(sc, 0.5)
    sc.bone("hanuman", "head", [-5.0 * math.sin(math.pi * float(np.clip((t - tb) / 1.2, 0, 1))) for t in sc.T],
            add=True)


# ------------------------------------------------------------------------- S04
def S04(sc):
    """Rama turns to Lakshmana: 85 mm two-shot, slow push in on Rama."""
    big_bg(sc, 1.5)
    r = sc.char("rama", -0.25, 1.3)
    sc.char("lakshmana", 0.42, 1.55)
    ez = eye_z(r)
    t_turn = sc.lines[0]["s"] + 0.1
    t_back = at_frac(sc, 0.35)
    sc.bone("rama", "head", [-4.0 * float(ease((t - t_turn) / 0.4)) * (1 - float(ease((t - t_back) / 0.6)))
                             for t in sc.T], add=True)
    sc.camera(0, sc.dur, lambda p: level(sc, 0.0 - 0.05 * ease(p), ez - 0.38, 1.3, 2.4 - 0.4 * ease(p), 85))


# ------------------------------------------------------------------------- S05
def S05(sc):
    """The reveal: the ascetic's calm face (100 mm close-up); golden rays and a flash; his
    true form at eye level (50 mm medium), then black and the Interval card."""
    big_bg(sc, 1.6)
    t_swap, t_black = 1.0, 3.0
    a = sc.char("hanuman_ascetic", 0.0, 0.9)
    sc.visible("hanuman_ascetic", 0, t_swap)
    h = sc.char("hanuman", 0.0, 0.9)
    sc.visible("hanuman", t_swap, sc.dur)
    still_head(sc, "hanuman")
    ea, eh = eye_z(a), eye_z(h)
    sc.plane("rays", fxart.rays(), 2.2, 2.2, (0.0, 0.95, ea), 0.25, t_swap + 0.6, blend="add",
             track={"rot": [float(12 * t) for t in sc.T],
                    "s": [float(0.6 + 0.7 * ease(t / t_swap)) for t in sc.T]},
             opacity=[float(0.8 * ease((t - 0.25) / 0.6) * (1 - ease((t - t_swap) / 0.6))) for t in sc.T])
    sc.plane("swell", fxart.radial_glow("glow_gold", GOLD), 2.4, 2.4, (0.0, 0.85, ea), 0.3, t_black,
             blend="add",
             opacity=[float(0.6 * ease((t - 0.3) / 0.7) * (1 - ease((t - t_swap - 0.2) / 1.2))) for t in sc.T])
    sc.flash(t_swap - 0.04, hold=0.06, fade=0.5)
    sc.camera(0, t_swap, lambda p: level(sc, 0.0, ea - 0.05, 0.9, 0.95 - 0.2 * ease(p), 100))
    sc.camera(t_swap, sc.dur, lambda p: level(sc, 0.0, eh - 0.6, 0.9, 2.9 - 0.35 * ease(p), 50))
    sc.plane("halo", fxart.radial_glow("glow_gold", GOLD), 1.8, 1.8, (0.0, 0.95, eh), t_swap, t_black,
             blend="add", opacity=[0.25] * sc.n)
    sc.screen_layer("black", fxart.flat("black", (0, 0, 0, 255)), 1.02, 1.02, t0=t_black, t1=sc.dur)
    txt = (sc.spec.get("onscreen_text") or sc.story["onscreen_text"])[sc.tl["lang"]][0]
    sc.card(txt, t_black + 0.15, sc.dur, 0.5, "interval")
    sc.sfx_at("gold_shimmer", 0.2, -12)
    sc.sfx_at("low_boom_hit", t_swap, -9)
    sc.sfx_at("temple_bell", t_black + 0.15, -14)


RECIPES = {f"S{i:02d}": globals()[f"S{i:02d}"] for i in range(1, 6)}
