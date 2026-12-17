"""Choreography for stories/bhakta_prahlada_ep02.yaml (The Hunger for a Fight).

Cinematic camera (user, 2026-12-13): long lenses for loneliness and close-ups, wide lenses
from the floor for power, over-the-shoulder shots, a dutch tilt on the laugh, a scale reveal
for Varaha. Cut-outs face the camera, so an "over the shoulder" uses the near character as a
dark silhouette at the frame edge.

Beats are timed by fractions of a line snapped to caption-chunk boundaries (`at_frac`), so
one recipe serves hi, kn and te without per-language cue words.
"""
import math
import os

import numpy as np
from PIL import Image, ImageFilter

from .. import fxart
from ..director import ease, ease_out_back
from ..story import asset_dir

CITY = "vibhavari_city"
DEEP = "ocean_deep"
SURFACE = "ocean_surface_earth"
GOLD = (1.0, 0.82, 0.4)
SIL = [0.10, 0.11, 0.17]                 # foreground silhouette tint
GLOBE_PX = (60, 52, 132)                 # globe centre and diameter, Varaha design pixels


def at_frac(sc, f, line=0):
    """The caption-chunk boundary nearest to fraction f of a line (language-independent)."""
    ln = sc.lines[line]
    t = ln["s"] + f * (ln["e"] - ln["s"])
    b = ln["bounds"]
    return float(min(b[1:-1], key=lambda x: abs(x - t))) if len(b) > 2 else float(t)


def big_bg(sc, location, f=1.5, tint=None, anchor=0.0):
    """The background plate enlarged for wide and low lenses, about its bottom edge
    (anchor 0) or its centre (anchor 0.5)."""
    from ..director import BG_PLACE
    H = BG_PLACE["height"]
    pivot = BG_PLACE["z"] - H / 2 + anchor * H
    sc.set_bg(location, tint=tint, width=BG_PLACE["width"] * f, height=H * f,
              z=pivot + (0.5 - anchor) * H * f)


def seg(sc, t0, t1):
    fs = list(sc.span(t0, t1))
    u = np.linspace(0, 1, max(len(fs), 1))
    return fs, u


def place(sc, cid, t0, t1, **vals):
    fs, u = seg(sc, t0, t1)
    for k, v in vals.items():
        sc.track(cid, k, v(u) if callable(v) else [v] * len(fs), fs)


def look(sc, x, z_cam, z_look, y_char, vh, lens, roll=0.0):
    """Camera at height z_cam aimed at z_look on the plane y_char, framing vh there."""
    d = vh / 2 / (18 / lens)
    tilt = math.degrees(math.atan((z_look - z_cam) / d))
    return [x, y_char - d, z_cam, lens, tilt, roll]


def eye_z(c):
    eyes = c["rig"]["face"]["eyes"]
    return (c["ry"] - sum(e["c"][1] for e in eyes) / len(eyes)) * c["k"]


def bubbles(sc, name, x, y, z0, w=1.4, rise=0.25, op=0.55, t0=None, t1=None):
    sc.plane(name, fxart.bubbles(), w, w * 1400 / 600, (x, y, z0), t0, t1,
             track={"z": (z0 + rise * sc.T).tolist()}, opacity=[op] * sc.n)


def columns(sc, xs, y=-1.6, z=1.4, h=3.6):
    for i, x in enumerate(xs):
        sc.plane(f"fg_col_{i}", fxart.fg_column(), 0.42, h, (x, y, z))


def aura(sc, name, x, y, z, size, op=0.45, t0=None, t1=None, color=GOLD):
    sc.plane(name, fxart.radial_glow("glow_gold", color), size, size, (x, y, z),
             t0, t1, blend="add", opacity=[op] * sc.n)


def water_band(sc):
    """The lower water of the surface plate as a soft-topped foreground strip, so Varaha
    and the globe can sit *in* the sea."""
    src = os.path.join(asset_dir("backgrounds", SURFACE, sc.story), "bg.png")
    p = os.path.join(fxart.FX, f"water_band_{fxart._key(src)}.png")
    if not os.path.exists(p):
        im = Image.open(src).convert("RGBA")
        W, H = im.size
        band = im.crop((0, int(H * 0.66), W, H)).resize((W * 2, int(H * 0.34) * 2))
        a = np.ones((band.height, band.width))
        ramp = int(band.height * 0.18)
        a[:ramp] = np.linspace(0, 1, ramp)[:, None] ** 1.5
        band.putalpha(Image.fromarray((a * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(2)))
        os.makedirs(fxart.FX, exist_ok=True)
        band.save(p)
    return p


def varaha_globe(sc, cid, y_off=-0.06, t0=None, t1=None, extra_z=None):
    """The Earth on Varaha's tusk tip, following his position, scale and rise."""
    c = sc.chars[cid]
    k, rx, ry = c["k"], c["rig"]["bones"]["root"]["head"][0], c["ry"]
    sx = -1 if c["mirror"] else 1
    px, py, dia = GLOBE_PX
    X = c["track"].get("x", [c["x"]] * sc.n)
    Z = c["track"].get("z", [c["z"]] * sc.n)
    S = c["track"].get("s", [1.0] * sc.n)
    gx = [X[i] + sx * (px - rx) * k * S[i] for i in range(sc.n)]
    gz = [Z[i] + (ry - py) * k * S[i] + (extra_z[i] if extra_z else 0) for i in range(sc.n)]
    size = dia * k / 0.86
    sc.plane(f"{cid}_globe", fxart.earth_globe(), size, size, (gx[0], c["y"] + y_off, gz[0]), t0, t1,
             track={"x": gx, "z": gz, "s": S})
    return gx, gz


def mute_head(sc, cid):
    sc.bone(cid, "head", [0.0] * sc.n)


# ------------------------------------------------------------------------- S01
def S01(sc):
    """Hook: Varuna alone in his dim city, seen down a long lens between dark columns."""
    sc.set_bg(CITY, tint=sc.tint)
    v = sc.char("varuna", 0.0, 1.4)
    ez = eye_z(v)
    sc.camera(0, sc.dur, lambda p: look(sc, 0.22 - 0.3 * ease(p), 1.25, 1.25, 1.4,
                                        3.9 - 1.2 * ease(p), 85))
    columns(sc, [-0.62, 0.66], y=-2.4)
    bubbles(sc, "bub", 0.6, 1.0, 0.4, op=0.35)
    aura(sc, "v_glow", 0.0, 1.5, ez, 1.4, op=0.12, color=(0.6, 0.8, 1.0))
    sc.sfx_at("low_boom_hit", 0.05, -10)
    sc.sfx_at("underwater_rumble", 0.2, -22)


# ------------------------------------------------------------------------- S02
def S02(sc):
    """Hiranyaksha strides into the empty court of heaven: worm's-eye, wide lens."""
    big_bg(sc, "svarga_court_empty", 2.0)
    sc.char("hiranyaksha", 0.1, 0.5)
    ts = 1.9
    place(sc, "hiranyaksha", 0, ts, x=lambda u: -1.6 + 1.7 * ease(u),
          z=lambda u: 0.05 * np.abs(np.sin(np.pi * 3 * u)))
    place(sc, "hiranyaksha", ts, sc.dur, x=0.1, z=0.0)
    sc.bone("hiranyaksha", "torso", [2.5 * math.sin(2 * math.pi * 1.6 * t) * (t < ts) for t in sc.T], add=True)
    sc.camera(0, sc.dur, lambda p: look(sc, -0.15 + 0.2 * ease(p), 0.3, 1.55 + 0.3 * ease(p), 0.5,
                                        3.7 - 0.7 * ease(p), 26))
    for k, tt in enumerate((0.55, 1.15, ts - 0.05)):
        sc.sfx_at("impact_heavy", tt, -18 if k < 2 else -9)
    sc.shake(ts, 0.45, amp=0.035, roll=0.6)


# ------------------------------------------------------------------------- S03
def S03(sc):
    """The dive: from the surface down into Varuna's city, then the camera levels out."""
    big_bg(sc, CITY, 1.5, anchor=0.5)
    h = sc.char("hiranyaksha", 0.4, 0.8, shadow=False)
    H = h["h"]
    tl = 1.7                                                  # landing
    fs, u = seg(sc, 0, sc.dur)
    xs, zs, rs = [], [], []
    for t in sc.T:
        p = float(ease(t / tl))
        zc = 6.2 - (6.2 - H / 2) * p                         # body centre falls to standing height
        a = 180.0 * (1 - float(ease_out_back((t - tl + 0.35) / 0.5, 1.2)))
        xs.append(0.4 + 0.1 * math.sin(2 * t) + (H / 2) * math.sin(math.radians(a)))
        zs.append(zc - (H / 2) * math.cos(math.radians(a)))
        rs.append(a)
    sc.track("hiranyaksha", "x", xs)
    sc.track("hiranyaksha", "z", zs)
    sc.track("hiranyaksha", "rot", rs)
    bubbles(sc, "trail", 0.45, 0.7, 2.0, w=1.2, rise=1.4, op=0.7, t0=0, t1=tl + 1.2)
    sc.camera(0, tl, lambda p: look(sc, 0.35, 5.0 - 3.4 * ease(p), 4.6 - 3.4 * ease(p), 0.8,
                                    4.6, 28))
    sc.camera(tl, sc.dur, lambda p: look(sc, 0.35 - 0.25 * ease(p), 1.6 - 0.5 * ease(p), 1.2 + 0.4 * ease(p),
                                         0.8, 4.6 + 0.8 * ease(p), 28))
    sc.flash(0.02, hold=0.04, fade=0.35)
    sc.sfx_at("splash_dive", 0.0, -8)
    sc.sfx_at("underwater_rumble", 0.4, -14)
    sc.sfx_at("impact_heavy", tl, -14)


# ------------------------------------------------------------------------- S04
def S04(sc):
    """The challenge: over Hiranyaksha's dark shoulder with a snap zoom on Varuna, then his
    smirking mock bow from below."""
    sc.set_bg(CITY)
    tc = at_frac(sc, 0.45)
    sc.char("varuna", -0.25, 1.4)
    sc.visible("varuna", 0, tc)
    sc.char("hiranyaksha", 0.95, -1.0, mirror=True, tint=SIL, blinks=False, key="hk_fg")
    sc.visible("hk_fg", 0, tc)
    h = sc.char("hiranyaksha", 0.0, 0.6)
    sc.visible("hiranyaksha", tc, sc.dur)
    base = look(sc, 0.15, 1.3, 1.35, 1.4, 4.2, 30)
    tz = 0.25

    def snap(p):
        t = p * tc
        lens = 30 + 28 * float(ease((t - tz) / 0.22))
        r = list(base)
        r[3] = lens
        return r
    sc.camera(0, tc, snap)
    sc.sfx_at("whoosh", tz - 0.1, -16)
    ez = eye_z(h)
    sc.camera(tc, sc.dur, lambda p: look(sc, 0.0, ez - 0.55, ez - 0.05, 0.6, 1.5 - 0.2 * ease(p), 40))
    tb = tc + 0.35                                            # the mock bow
    sc.bone("hiranyaksha", "torso", [-9 * math.sin(math.pi * float(np.clip((t - tb) / 1.1, 0, 1))) for t in sc.T],
            add=True)


# ------------------------------------------------------------------------- S05
def S05(sc):
    """Varuna's eyes on a long lens: the anger, held back."""
    sc.set_bg(CITY)
    v = sc.char("varuna", 0.0, 1.0)
    ez = eye_z(v)
    sc.camera(0, sc.dur, lambda p: look(sc, 0.0, ez - 0.03, ez - 0.03, 1.0, 0.78 - 0.14 * ease(p), 100))
    th = at_frac(sc, 0.55)
    sc.eyes_closed("varuna", th, th + 0.7)
    sc.shake(0.1, th - 0.1, amp=0.004, roll=0.15)
    sc.sfx_at("low_boom_hit", 0.1, -14)


# ------------------------------------------------------------------------- S06
def S06(sc):
    """Varuna answers gently (over the asura's shoulder); on 'the Lord' we cut to the
    asura's face over Varuna's shoulder."""
    sc.set_bg(CITY)
    tc = at_frac(sc, 0.6)
    v = sc.char("varuna", -0.15, 1.2)
    sc.visible("varuna", 0, tc)
    sc.char("hiranyaksha", 0.95, -0.6, mirror=True, tint=SIL, blinks=False, key="hk_fg")
    sc.visible("hk_fg", 0, tc)
    ev = eye_z(v)
    sc.camera(0, tc, lambda p: look(sc, 0.05, ev - 0.2, ev - 0.15, 1.2, 1.55 - 0.15 * ease(p), 70))
    h = sc.char("hiranyaksha", 0.15, 1.2)
    sc.visible("hiranyaksha", tc, sc.dur)
    sc.char("varuna", -0.7, -0.6, tint=SIL, blinks=False, key="v_fg")
    sc.visible("v_fg", tc, sc.dur)
    eh = eye_z(h)
    sc.camera(tc, sc.dur, lambda p: look(sc, 0.0, eh - 0.25, eh - 0.15, 1.2, 1.7 - 0.2 * ease(p), 70))
    sc.bone("hiranyaksha", "head", [4 * float(ease((t - tc - 0.3) / 0.5)) for t in sc.T], add=True)
    sc.sfx_at("low_boom_hit", tc, -18)


# ------------------------------------------------------------------------- S07
def S07(sc):
    """He races through the deep: tracking shot, rocks rushing past, a slight dutch tilt."""
    sc.set_bg(DEEP)
    sc.char("hiranyaksha", -1.0, 0.6, shadow=False)
    place(sc, "hiranyaksha", 0, sc.dur, x=lambda u: -1.0 + 2.0 * u,
          z=lambda u: 0.35 + 0.06 * np.sin(2 * np.pi * 2.2 * u * sc.dur),
          rot=lambda u: -11 + 2 * np.sin(2 * np.pi * 1.1 * u * sc.dur))
    sc.camera(0, sc.dur, lambda p: look(sc, -0.55 + 1.2 * p, 1.3, 1.45, 0.6, 3.5, 35, roll=-5))
    for i, x in enumerate((-0.9, 0.2, 1.25)):
        sc.plane(f"rock_{i}", fxart.fg_column(), 0.55, 1.4, (x, -1.4, -0.25 + 0.3 * (i % 2)))
    sc.plane("trail", fxart.bubbles(), 1.2, 2.8, (0, 0.5, 1.3), track={
        "x": [-1.6 + 2.0 * t / sc.dur for t in sc.T], "z": (1.3 + 0.3 * sc.T).tolist()},
        opacity=[0.6] * sc.n)
    sc.sfx_at("whoosh", 0.05, -10)
    sc.sfx_at("underwater_rumble", 0.0, -14)


# ------------------------------------------------------------------------- S08
def S08(sc):
    """Scale reveal: the tiny asura from behind, and Varaha rising, the Earth on his tusk."""
    big_bg(sc, DEEP, 1.9)
    tr = 2.6
    S, Y = 3.4, 4.0
    v = sc.char("varaha", 4.3, Y, shadow=False)
    mute_head(sc, "varaha")
    place(sc, "varaha", 0, sc.dur, s=S,
          z=lambda u: -10.0 * (1 - ease(np.clip(u * sc.dur / tr, 0, 1))) - 0.6 + 0.03 * np.sin(2 * np.pi * u))
    gx, gz = varaha_globe(sc, "varaha", y_off=-0.1)
    sc.char("hiranyaksha", -0.75, 0.6, tint=SIL, blinks=False, key="hk_fg")
    place(sc, "hk_fg", 0, sc.dur, s=0.55)
    hx, hz = gx[-1] + 1.2, gz[-1] - 1.4
    aura(sc, "va_aura", hx, Y + 0.2, hz, 8.0, op=0.32)
    sc.plane("va_rays", fxart.rays(), 11.0, 11.0, (hx, Y + 0.3, hz), blend="add",
             track={"rot": (4 * sc.T).tolist()},
             opacity=[float(0.4 * ease((t - 0.8) / 1.5)) for t in sc.T])
    sc.camera(0, sc.dur, lambda p: look(sc, 0.15, 0.3 + 0.9 * ease(p), 1.4 + 2.2 * ease(p), 0.6,
                                        5.2 + 1.4 * ease(p), 30))
    sc.sfx_at("low_boom_hit", 0.1, -6)
    sc.sfx_at("gold_shimmer", tr - 0.4, -10)
    sc.shake(0.1, tr, amp=0.012, roll=0.3)


# ------------------------------------------------------------------------- S09
def S09(sc):
    """The laugh, on a tilting frame."""
    sc.set_bg(DEEP)
    h = sc.char("hiranyaksha", 0.0, 0.6)
    ez = eye_z(h)
    tl = at_frac(sc, 0.28)
    sc.bone("hiranyaksha", "torso", [5 * math.sin(math.pi * float(np.clip(t / tl, 0, 1)))
                                     * (0.6 + 0.4 * abs(math.sin(9 * t))) for t in sc.T], add=True)
    place(sc, "hiranyaksha", 0, tl, z=lambda u: 0.03 * np.abs(np.sin(np.pi * 6 * u)))
    sc.camera(0, sc.dur, lambda p: look(sc, 0.0, ez - 0.45, ez - 0.1, 0.6, 1.75 - 0.45 * ease(p), 50,
                                        roll=-10 * float(ease(p * 1.6))))
    tp = at_frac(sc, 0.8)
    sc.shake(tp, 0.4, amp=0.02, roll=0.6)
    sc.sfx_at("impact_heavy", tp, -16)


# ------------------------------------------------------------------------- S10
def S10(sc):
    """High and wide over the sea: the Lord sets the Earth gently on the water, then turns
    his gaze on the asura (off frame left), and the camera closes on his eye."""
    sc.set_bg(SURFACE)
    tset = at_frac(sc, 0.4)
    tturn = at_frac(sc, 0.65)
    y, s, zr = 2.4, 1.1, -0.6
    v = sc.char("varaha", 1.4, y, z=zr, shadow=False)
    place(sc, "varaha", 0, sc.dur, s=s)
    sc.bone("varaha", "head", [float(-7 * ease((t - tturn) / 0.45)) for t in sc.T])
    k, rx, ry = v["k"], v["rig"]["bones"]["root"]["head"][0], v["ry"]
    px, py, dia = GLOBE_PX
    x0, z0 = v["x"] + (px - rx) * k * s, zr + (ry - py) * k * s       # on the tusk
    x1, z1 = x0 - 0.35, 0.12                                          # floating on the sea
    gx, gz = [], []
    for t in sc.T:
        p = float(ease((t - 0.3) / max(tset - 0.3, 0.3)))
        gx.append(x0 + (x1 - x0) * p)
        gz.append(z0 + (z1 - z0) * p + (0.015 * math.sin(math.pi * (t - tset)) if t > tset else 0))
    size = dia * k * s / 0.86
    sc.plane("globe", fxart.earth_globe(), size, size, (x0, y - 0.03, z0), track={"x": gx, "z": gz})
    # the sea in front: Blender sorts see-through planes by origin, so the band's origin is
    # its top edge, nearer the camera than Varaha's feet
    band = water_band(sc)
    bw, bh = Image.open(band).size
    W, yb = 10.0, y - 0.7
    H = W * bh / bw
    sc.plane("water_band", band, W, H, (0.3, yb, -0.12 + 0.18 * H), origin=(0.5, 1.0))
    for i in range(3):
        t0 = tset + 0.3 * i
        sc.plane(f"ripple_{i}", fxart.ripple(), 1.0, 0.26, (x1 * 0.88, yb - 0.05, -0.1), t0, sc.dur,
                 blend="add", track={"s": [float(0.6 + 2.6 * ease((t - t0) / 2.2)) for t in sc.T]},
                 opacity=[float(0.75 * (1 - ease((t - t0) / 2.2))) for t in sc.T])
    aura(sc, "earth_glow", x1, y - 0.02, z1 + 0.1, 1.5, op=0.3, t0=tset, t1=sc.dur)
    ex, ez = sc.world("varaha", *v["rig"]["face"]["eyes"][0]["c"])
    ex, ez = v["x"] + (ex - v["x"]) * s, zr + (ez - zr) * s
    sc.camera(0, tturn, lambda p: look(sc, 0.3, 2.2 + 0.5 * ease(p), 0.6 + 0.1 * ease(p),
                                       y, 5.2 + 0.4 * ease(p), 28))
    c_end = look(sc, 0.3, 2.7, 0.7, y, 5.6, 28)
    sc.camera(tturn, sc.dur, lambda p: [c_end[i] + (look(sc, ex - 0.2, ez, ez - 0.25, y, 2.4, 40)[i] - c_end[i])
                                        * float(ease(p)) for i in range(6)])
    sc.sfx_at("water_lap", tset - 0.2, -10)
    sc.sfx_at("gold_shimmer", tset, -12)
    sc.sfx_at("low_boom_hit", tturn, -14)


# ------------------------------------------------------------------------- S11
def S11(sc):
    """The quiet end: Varuna small and still in his city at night; then the sign-off."""
    sc.set_bg(CITY, tint=sc.tint)
    sc.char("varuna", 0.0, 1.6)
    sc.camera(0, sc.dur, lambda p: look(sc, 0.1, 1.2, 1.5, 1.6, 5.6, 50))
    bubbles(sc, "bub", -0.5, 1.2, 0.2, op=0.3)
    txt = sc.spec["onscreen_text"][sc.tl["lang"]][0]
    sc.signoff(sc.lines[0]["e"] + 0.2, card_text=txt, key="ep02_signoff")


RECIPES = {f"S{i:02d}": globals()[f"S{i:02d}"] for i in range(1, 12)}
