"""Choreography for stories/prahlada_narasimha.yaml, one function per scene.

Only studio.director tools are used here. Story deviations from the spec, until the
missing poses exist: kneel/sit/throne_sit are played standing; crowd asuras are painted
into the throne-room background; the killing is two black silhouettes (spec: dignity).
"""
import math

import numpy as np

from .. import fxart
from ..director import BG_PLACE, ease, ease_out_back
from ..story import BASE_DIR, asset_dir

import os

PROPS = os.path.join(BASE_DIR, "assets", "props")
PILLAR = (3.35, 5.85, 1.88)          # where the fist meets the painted sabha pillar (S08/S09)


def bg_plane(sc, location, t0, t1, tint=None):
    d = asset_dir("backgrounds", location, sc.story)     # the story's art version, not always v1
    img = os.path.join(d, "bg_hd.png")
    if not os.path.exists(img):
        img = os.path.join(d, "bg.png")
    sc.plane(f"bg_{location}_{int(t0 * 100)}", img, BG_PLACE["width"], BG_PLACE["height"],
             (BG_PLACE["x"], BG_PLACE["y"], BG_PLACE["z"]), t0, t1, tint=tint)


def place(sc, cid, t0, t1, **vals):
    fs = list(sc.span(t0, t1))
    for k, v in vals.items():
        seq = v(np.linspace(0, 1, len(fs))) if callable(v) else [v] * len(fs)
        sc.track(cid, k, seq, fs)


def spin(sc, cid, rate=0.6):
    sc.bone(cid, "chakra", (-360 * rate * sc.T).tolist())


# ------------------------------------------------------------------------- S01
def S01(sc):
    c = sc.char("hiranyakashipu", 0.0, 0.0)
    sc.bone("hiranyakashipu", "head", (0.4 * np.sin(2 * np.pi * sc.T / 5)).tolist())
    eyes_z = (c["ry"] - 206) * c["k"]
    sc.camera(0, sc.dur, lambda p: sc.frame_on(0.0, eyes_z - 0.1, 0.98 - 0.25 * ease(p), 0.0))
    t_open = 0.9
    sc.eyes_closed("hiranyakashipu", 0, t_open)
    glow, (x0, y0, x1, y1) = fxart.eye_glow(c["rig"], "eyes_hk")
    gx, gz = sc.world("hiranyakashipu", (x0 + x1) / 2, (y0 + y1) / 2)
    op = [0.0 if t < t_open else float(min(1, (t - t_open) / 0.35)) * (0.75 + 0.25 * math.sin(7 * t))
          for t in sc.T]
    sc.plane("eye_glow", glow, (x1 - x0) * c["k"], (y1 - y0) * c["k"], (gx, -0.02, gz),
             blend="add", opacity=op)
    sc.sfx_at("low_boom_hit", 0.02, -4)
    sc.sfx_at("low_boom_hit", t_open, -12)
    hi = sc.story["scenes"][0]["onscreen_text"]["hi"]
    sc.card(hi[0], sc.chunk_time(0, 1), sc.dur, 0.15, "s01a")
    sc.card(hi[1], sc.chunk_time(0, 3), sc.dur, 0.24, "s01b")


# ------------------------------------------------------------------------- S02
def S02(sc):
    sc.camera(0, sc.dur, lambda p: [0, -4, 1.2, 40, 0, 0])
    t0, t1 = 0.3, 1.5
    stages = [0.1, 0.2, 0.32, 0.45, 0.6, 0.75, 0.9, 1.0]
    for i, s in enumerate(stages):
        a = t0 + (t1 - t0) * i / len(stages)
        b = t0 + (t1 - t0) * (i + 1) / len(stages) if i < len(stages) - 1 else sc.dur
        sc.screen_layer(f"crack_{i}", fxart.crack(s), 0.333, 0.73, cy=0.42, t0=a, t1=b, blend="add")
    op = [float(0.35 * ease((t - t1) / 0.6)) for t in sc.T]
    sc.screen_layer("crack_rays", fxart.rays(), 0.9, 0.9 * 1080 / 1920, cy=0.42, blend="add",
                    opacity=op)
    sc.sfx_at("stone_crack", t0, -6)


# ------------------------------------------------------------------------- S03
def S03(sc):
    sc.char("hiranyakashipu", 0.0, 1.2)
    sc.camera(0, sc.dur, lambda p: sc.frame_on(0.0, 3.0 - 1.2 * ease(p), 3.8 - 0.6 * ease(p), 1.2))
    a, b = 0.4, sc.dur - 0.2
    laugh = [float(5 * math.sin(2 * np.pi * 4.2 * t) * ease((t - a) / 0.3) * ease((b - t) / 0.3) - 3)
             for t in sc.T]
    sc.bone("hiranyakashipu", "head", laugh, add=True)
    sc.mouth_loop("hiranyakashipu", a, b, ("D", "C", "D", "B"), rate=8.4)


# ------------------------------------------------------------------------- S04
def S04(sc):
    sc.char("prahlada", 0.0, 0.0)
    sc.camera(0, sc.dur, lambda p: sc.frame_on(-0.45 + 0.9 * p, 0.62, 1.5, 0.0))
    sc.eyes_closed("prahlada")
    sc.mouth_loop("prahlada", 0.3, sc.dur - 0.2, ("A", "B", "A", "C"), rate=3.5)
    sc.sfx_at("distant_bell", 0.4, -18)


# ------------------------------------------------------------------------- S05
def S05(sc):
    sc.char("prahlada", 0.0, 0.0)
    sc.close_up("prahlada", 0, sc.dur, frac=0.62, push=0.1)
    sc.eyes_closed("prahlada")


# ------------------------------------------------------------------------- S06
def S06(sc):
    t1, t2, t3, t4 = (sc.chunk_time(0, i) for i in (2, 3, 4, 5))   # ज़हर हाथी पहाड़ आग
    sc.bg = None
    # shot 0: the order
    bg_plane(sc, "asura_throne_room", 0, t1, tint=[1, 0.86, 0.84])
    sc.char("hiranyakashipu", 0.0, 0.0)
    sc.visible("hiranyakashipu", 0, t1)
    sc.camera(0, t1, lambda p: sc.frame_on(0.25, 1.75, 2.2 - 0.2 * ease(p), 0.0))
    sc.gesture_point("hiranyakashipu", 0.45 * t1)
    sc.sfx_at("impact_heavy", 0.45 * t1, -12)
    # shot 1: poison
    bg_plane(sc, "asura_throne_room", t1, t2, tint=[0.45, 0.4, 0.45])
    sc.plane("poison_glow", fxart.radial_glow("glow_green", (0.4, 1.0, 0.35)), 1.1, 1.1,
             (0, 0.05, 1.05), t1, t2, blend="add",
             opacity=[0.7 + 0.3 * math.sin(9 * t) for t in sc.T])
    sc.plane("poison_cup", os.path.join(PROPS, "poison_cup.png"), 0.62, 0.62, (0, 0, 1.0), t1, t2)
    sc.camera(t1, t2, lambda p: sc.frame_on(0, 1.0, 1.5 - 0.7 * float(ease_out_back(p * 4, 1.2)) * 0.8
                                                       - 0.1 * p, 0.0))
    sc.sfx_at("whoosh", t1 - 0.15, -10)
    # shot 2: elephants
    bg_plane(sc, "courtyard", t2, t3, tint=[1, 0.95, 0.9])
    sc.char("prahlada", 0.0, 0.4)
    sc.plane("elephant", os.path.join(PROPS, "elephant.png"), 2.4, 2.4, (0.1, 4.0, 0.0), t2, t3,
             origin=(0.5, 0.0), track={"y": [4.2 - 2.4 * float(ease((t - t2) / (t3 - t2)))
                                              for t in sc.T]})
    sc.camera(t2, t3, lambda p: sc.frame_on(0.0, 1.15, 2.9, 0.4, tilt=4))
    sc.shake(t2 + 0.15, t3 - t2 - 0.15, amp=0.025, roll=0.4)
    sc.sfx_at("elephant_trumpet", t2 + 0.05, -9)
    # shot 3: the cliff
    bg_plane(sc, "cliff_edge", t3, t4)
    place(sc, "prahlada", t3, t4, x=0.2, z=lambda u: 1.6 - 2.3 * u, rot=lambda u: 28 * u)
    aura = fxart.radial_glow("glow_gold", (1.0, 0.82, 0.4))
    sc.plane("aura_fall", aura, 1.6, 1.6, (0.2, 0.45, 2.1), t3, t4, blend="add",
             track={"x": [0.2] * sc.n, "z": [1.6 - 2.3 * float(ease((t - t3) / (t4 - t3))) + 0.5
                                           for t in sc.T]},
             opacity=[0.8] * sc.n)
    sc.camera(t3, t4, lambda p: sc.frame_on(0.1, 1.2 - 1.2 * p, 3.0, 0.0))
    sc.sfx_at("wind_fall", t3, -10)
    # shot 4: the fire, through to the end (line 2: he only smiled)
    bg_plane(sc, "pyre", t4, sc.dur)
    place(sc, "prahlada", t4, sc.dur, x=0.0, z=0.0, rot=0.0)
    flames = os.path.join(BASE_DIR, "assets", "props", "flames.png")
    flick = [1 + 0.05 * math.sin(2 * np.pi * 6.5 * t) + 0.03 * math.sin(2 * np.pi * 11 * t) for t in sc.T]
    for j, fx_ in enumerate((-0.62, 0.62)):             # flames beside him, never over him
        sc.plane(f"flames_{j}", flames, 0.8, 1.5, (fx_, 0.3, -0.1), t4, sc.dur, blend="add",
                 origin=(0.5, 0.0), track={"s": flick if j else flick[::-1]}, opacity=[0.7] * sc.n)
    sc.plane("aura_fire", aura, 1.5, 1.5, (0.0, 0.1, 0.6), t4, sc.dur, blend="add",
             opacity=[0.3] * sc.n)
    sc.camera(t4, sc.dur, lambda p: sc.frame_on(0.0, 0.55 + 0.2 * ease(p), 2.0 - 0.8 * ease(p), 0.0))
    sc.sfx_at("fire_roar", t4, -11)
    sc.visible("prahlada", t2, sc.dur)


# ------------------------------------------------------------------------- S07
def two_shot(sc, cids, push, low=True):
    cs = [sc.chars[c] for c in cids]
    x0 = min(c["x"] - c["w"] * 0.45 for c in cs)
    x1 = max(c["x"] + c["w"] * 0.45 for c in cs)
    top = max(c["h"] for c in cs)
    yc = float(np.mean([c["y"] for c in cs]))
    vh = max(top * 1.18, (x1 - x0) * 16 / 9 * 1.12) * (1.08 - 0.1 * push)
    d = vh / 2 / (18 / 40)
    cz = top * (0.3 if low else 0.5)
    tilt = math.degrees(math.atan((top * 0.55 - cz) / d))
    return [(x0 + x1) / 2, yc - d, cz, 40, tilt, 0]


def S07(sc):
    st = sc.spec["stage"]
    for cid, pos in st.items():
        sc.char(cid, pos["x"], pos.get("y", 0.0))
    l0, l1 = sc.lines
    g = l0["s"] + (l0["pause"] or 0.45 * (l0["e"] - l0["s"]))
    sc.close_up("hiranyakashipu", 0, g - 0.25)
    sc.camera(g - 0.25, l1["s"] - 0.15, lambda p: two_shot(sc, list(st), float(ease(p))))
    sc.close_up("prahlada", l1["s"] - 0.15, sc.dur)
    sc.gesture_point("hiranyakashipu", g)
    sc.shake(g, 0.5, amp=0.03, roll=0.6)
    sc.sfx_at("impact_heavy", g - 0.02, -9)
    sc.sfx_at("whoosh", g - 0.45, -20)


# ------------------------------------------------------------------------- S08
def S08(sc):
    sc.char("hiranyakashipu", 1.7, 3.5)
    ti = 0.55
    sc.camera(0, sc.dur, lambda p: sc.frame_on(0.2 + 1.7 * float(ease(min(1, p * sc.dur / 0.32))),
                                               1.6, 5.06, 3.5, lens=32))
    arm = [(-15 * float(ease(t / 0.3)) if t < 0.3 else
            -15 + 100 * float(ease((t - 0.3) / (ti - 0.3)))) if t < ti else 85.0 for t in sc.T]
    sc.bone("hiranyakashipu", "arm_l", arm)
    sc.bone("hiranyakashipu", "fore_l", [10.0 * float(ease((t - 0.3) / 0.25)) for t in sc.T])
    sc.bone("hiranyakashipu", "torso", [-4.0 * float(ease((t - 0.3) / 0.25)) for t in sc.T])
    sc.shake(ti, 0.6, amp=0.07, roll=1.2)
    sc.flash(ti, hold=0.04, fade=0.25)
    stages = [0.15, 0.3, 0.45, 0.6, 0.7]
    a0 = ti + 0.35
    for i, s in enumerate(stages):
        a = a0 + (sc.dur - a0) * i / len(stages)
        b = a0 + (sc.dur - a0) * (i + 1) / len(stages)
        sc.plane(f"crack8_{i}", fxart.crack(s), 0.64, 2.5, PILLAR, a, b, blend="add")
    sc.sfx_at("whoosh", 0.22, -12)
    sc.sfx_at("impact_heavy", ti, -2)
    sc.sfx_at("stone_crack_build", a0, -8)
    sc.sfx_at("lion_roar_massive", sc.dur - 0.45, -3)


# ------------------------------------------------------------------------- S09
def S09(sc):
    c = [sc.chunk_time(0, i) for i in range(8)]
    sc.bg = None
    # a: the pillar bursts
    bg_plane(sc, "sabha_hall_dusk", 0, c[1], tint=[1.0, 0.9, 0.86])
    tb = 0.35
    sc.plane("crack9", fxart.crack(1.0), 0.64, 2.5, PILLAR, 0, tb + 0.2, blend="add")
    burst = [float(0.2 + 3.5 * ease((t - tb) / 0.5)) for t in sc.T]
    sc.plane("burst", fxart.rays("rays_white", color=(1.0, 0.95, 0.8)), 3.0, 3.0,
             (PILLAR[0], PILLAR[1] - 0.05, PILLAR[2]), tb, c[1] + 0.05, blend="add",
             track={"s": burst, "rot": (8 * sc.T).tolist()})
    sc.flash(tb, hold=0.06, fade=0.35, name="flash_a")
    rng = np.random.default_rng(3)
    for i, img in enumerate(fxart.debris()):
        vx, vz, vy = rng.uniform(-2.5, 2.5), rng.uniform(1.0, 3.5), -rng.uniform(2.0, 5.0)
        tt = np.clip(sc.T - tb, 0, None)
        sc.plane(f"chip_{i}", img, 0.25, 0.25, PILLAR, tb, c[1], track={
            "x": (PILLAR[0] + vx * tt).tolist(), "y": (PILLAR[1] + vy * tt).tolist(),
            "z": (PILLAR[2] + vz * tt - 4.9 * tt ** 2).tolist(), "rot": (400 * tt * (i % 3 - 1)).tolist()})
    sc.camera(0, c[1], lambda p: sc.frame_on(1.9, 1.6, 5.06, 3.5, lens=32))
    sc.shake(tb, 0.9, amp=0.09, roll=1.5)
    sc.sfx_at("stone_crack", tb - 0.1, -4)
    sc.sfx_at("impact_heavy", tb, -3)
    # b: Narasimha appears
    sc.char("narasimha", 2.6, 3.0)
    spin(sc, "narasimha", 0.8)
    place(sc, "narasimha", c[1], c[4], x=2.6, y=3.0,
          s=lambda u: 0.75 + 0.25 * ease_out_back(u * 2.5), z=lambda u: -0.25 * (1 - ease(u * 2.5)))
    sc.plane("hero_rays", fxart.rays(), 4.2, 4.2, (2.6, 3.25, 2.3), c[1], c[4], blend="add",
             track={"rot": (6 * sc.T).tolist()}, opacity=[0.85] * sc.n)
    bg_plane(sc, "sabha_hall_dusk", c[1], c[4], tint=[0.75, 0.62, 0.62])
    sc.camera(c[1], c[2], lambda p: sc.frame_on(2.6, 1.3, 3.9 - 0.6 * ease(p), 3.0, lens=32, tilt=7))
    sc.flash(c[1], hold=0.03, fade=0.3, name="flash_b")
    sc.sfx_at("shankha_soft", c[1] + 0.2, -10)
    # c: neither man nor beast — pan from the lion's head to the man's body
    n = sc.chars["narasimha"]
    sc.camera(c[2], c[4], lambda p: sc.frame_on(2.6, n["head_z"] - 0.1 - 1.0 * ease(p), 1.35, 3.0))
    sc.visible("narasimha", c[1], c[4])
    # d: silhouettes at the threshold, at dusk; cut on the strike to light
    bg_plane(sc, "sabha_threshold_dusk", c[4], sc.dur)
    sc.char("narasimha", 0.3, 1.0, tint=[0, 0, 0], blinks=False, key="narasimha_sil")
    spin(sc, "narasimha_sil", 0.8)
    sc.visible("narasimha_sil", c[4], sc.dur)
    sc.char("hiranyakashipu", 1.45, 0.98, tint=[0, 0, 0], blinks=False)
    place(sc, "hiranyakashipu", c[4], sc.dur, x=1.45, z=1.18, rot=90, s=0.82)
    sc.visible("hiranyakashipu", c[4], sc.dur)
    sc.camera(c[4], sc.dur, lambda p: sc.frame_on(0.6, 1.9, 5.4 - 0.5 * ease(p), 1.0))
    cards = sc.story["scenes"][8]["onscreen_text"]["hi"]
    for i, txt in enumerate(cards):
        sc.card(txt, c[4 + i], sc.dur, 0.11 + 0.075 * i, f"s09_{i}")
    ts = c[7] + 0.35
    sc.bone("narasimha_sil", "low_r", [float(-70 * ease((t - ts + 0.35) / 0.3)) if t < ts else
                                   float(-70 + 95 * ease((t - ts) / 0.12)) for t in sc.T])
    sc.flash(ts + 0.1, hold=0.18, fade=0.9, name="flash_strike")
    sc.sfx_at("whoosh", ts - 0.25, -10)
    sc.sfx_at("impact_heavy", ts + 0.1, -4)


# ------------------------------------------------------------------------- S10
def S10(sc):
    sc.char("narasimha", 0.35, 0.5)
    sc.char("prahlada", -0.55, 0.5)
    spin(sc, "narasimha", 0.25)
    sc.overlay("narasimha", "expr_shanta_mouth", 0, sc.dur)
    sc.eyes_closed("prahlada")
    sc.bone("narasimha", "low_l", [float(-45 * ease((t - 0.3) / 0.9)) for t in sc.T])
    sc.plane("aura_n", fxart.radial_glow("glow_gold", (1.0, 0.82, 0.4)), 3.2, 3.2,
             (0.35, 0.65, 1.6), blend="add", opacity=[0.45] * sc.n)
    sc.camera(0, sc.dur, lambda p: sc.frame_on(-0.05, 1.55, 3.1 + 0.4 * ease(p), 0.5))
    sc.sfx_at("shankha_soft", 0.15, -14)
    sc.sfx_at("temple_bell", 1.2, -12)


# ------------------------------------------------------------------------- S11
def S11(sc):
    sc.camera(0, sc.dur, lambda p: sc.frame_on(0.3, 5.9, 5.6 - 1.0 * ease(p), 6.0))
    sc.sfx_at("gold_shimmer", 0.3, -14)


RECIPES = {f"S{i:02d}": globals()[f"S{i:02d}"] for i in range(1, 12)}
