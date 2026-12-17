"""Procedural effect art (drawn in code, nothing to license). Cached in work/anim/_fx/.

Every function returns a PNG path. Glows and rays are meant for blend="add" planes:
they are drawn as colour on black with alpha = brightness.
"""
import math
import os

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

from .story import BASE_DIR

FX = os.path.join(BASE_DIR, "work", "anim", "_fx")


def _key(obj):
    import hashlib
    import json
    return hashlib.sha1(json.dumps(obj, ensure_ascii=False).encode()).hexdigest()[:8]


def _path(name):
    os.makedirs(FX, exist_ok=True)
    return os.path.join(FX, name + ".png")


def _save_glow(rgb, alpha, path):
    """rgb: HxWx3 float 0..1, alpha: HxW 0..1 → straight-alpha RGBA."""
    a = np.clip(alpha, 0, 1)
    img = np.dstack([np.clip(rgb, 0, 1), a]) * 255
    Image.fromarray(img.astype(np.uint8), "RGBA").save(path)
    return path


def radial_glow(name="glow_gold", color=(1.0, 0.78, 0.35), size=512, falloff=2.2):
    p = _path(name)
    if os.path.exists(p):
        return p
    yy, xx = np.mgrid[0:size, 0:size] / (size / 2) - 1
    r = np.sqrt(xx ** 2 + yy ** 2)
    a = np.clip(1 - r, 0, 1) ** falloff
    rgb = np.ones((size, size, 3)) * np.array(color)
    return _save_glow(rgb, a, p)


def rays(name="rays_gold", n=28, color=(1.0, 0.85, 0.5), size=1024, seed=1):
    """Sunburst: n soft spokes fading out from the centre."""
    p = _path(name)
    if os.path.exists(p):
        return p
    rng = np.random.default_rng(seed)
    yy, xx = np.mgrid[0:size, 0:size] / (size / 2) - 1
    r = np.sqrt(xx ** 2 + yy ** 2)
    th = np.arctan2(yy, xx)
    a = np.zeros_like(r)
    for i in range(n):
        c = 2 * math.pi * i / n + rng.uniform(-0.05, 0.05)
        w = rng.uniform(0.03, 0.09)
        d = np.angle(np.exp(1j * (th - c)))
        a += np.exp(-(d / w) ** 2) * rng.uniform(0.5, 1.0)
    a = np.clip(a, 0, 1) * np.clip(1 - r, 0, 1) ** 1.3 + np.clip(1 - r * 2.2, 0, 1) ** 2
    rgb = np.ones((size, size, 3)) * np.array(color)
    return _save_glow(rgb, np.clip(a, 0, 1), p)


def crack(stage, name="crack", w=360, h=1400, seed=4):
    """A vertical lightning-like crack of light, grown to `stage` (0..1). Stages share a seed,
    so successive stages extend the same crack."""
    p = _path(f"{name}_{int(stage * 100):03d}")
    if os.path.exists(p):
        return p
    rng = np.random.default_rng(seed)
    pts = [(w / 2, h / 2)]
    up, down = [(w / 2, h / 2)], [(w / 2, h / 2)]
    for seg in range(26):
        for path, sgn in ((up, -1), (down, 1)):
            x, y = path[-1]
            path.append((np.clip(x + rng.normal(0, 18), 30, w - 30), y + sgn * h / 52))
    branches = []
    for path in (up, down):
        for k in range(4, len(path), 6):
            x, y = path[k]
            br = [(x, y)]
            for _ in range(5):
                bx, by = br[-1]
                br.append((bx + rng.choice([-1, 1]) * rng.uniform(8, 22), by + rng.normal(0, 14)))
            branches.append((k / len(path), br))
    n_main = max(2, int(len(up) * stage))
    big = Image.new("L", (w, h), 0)
    d = ImageDraw.Draw(big)
    d.line(up[:n_main], fill=255, width=6, joint="curve")
    d.line(down[:n_main], fill=255, width=6, joint="curve")
    for t, br in branches:
        if t < stage:
            d.line(br, fill=200, width=3, joint="curve")
    core = np.asarray(big).astype(float) / 255
    halo = np.asarray(big.filter(ImageFilter.GaussianBlur(16))).astype(float) / 255 * 2.5
    a = np.clip(core + halo, 0, 1)
    rgb = np.dstack([np.ones_like(a), 0.85 + 0.15 * core, 0.45 + 0.55 * core])
    return _save_glow(rgb, a, p)


def debris(name="debris", n=14, size=96, seed=8):
    """n small stone chips, returned as separate PNG paths."""
    rng = np.random.default_rng(seed)
    out = []
    for i in range(n):
        p = _path(f"{name}_{i:02d}")
        out.append(p)
        if os.path.exists(p):
            continue
        im = Image.new("RGBA", (size, size), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        k = rng.integers(5, 8)
        pts = []
        for j in range(k):
            a = 2 * math.pi * j / k + rng.uniform(-0.3, 0.3)
            r = size * rng.uniform(0.22, 0.45)
            pts.append((size / 2 + r * math.cos(a), size / 2 + r * math.sin(a)))
        shade = int(rng.uniform(70, 120))
        d.polygon(pts, fill=(shade + 30, shade + 10, shade + 25, 255), outline=(30, 15, 20, 255),
                  width=4)
        im.save(p)
    return out


def flat(name, rgba=(255, 255, 255, 255), size=(64, 64)):
    p = _path(name)
    if not os.path.exists(p):
        Image.new("RGBA", size, rgba).save(p)
    return p


def eye_glow(rig, name):
    """Gold glow over each eye of a rig, as one plane-sized image in design pixels.
    Returns (path, box)."""
    eyes = rig["face"]["eyes"]
    pad = 40
    x0 = min(e["c"][0] - e["rx"] for e in eyes) - pad
    x1 = max(e["c"][0] + e["rx"] for e in eyes) + pad
    y0 = min(e["c"][1] - e["ry"] for e in eyes) - pad
    y1 = max(e["c"][1] + e["ry"] for e in eyes) + pad
    p = _path(f"{name}_{_key(eyes)}")              # v1 and v2 rigs have different eyes
    if not os.path.exists(p):
        s = 4
        W, H = (x1 - x0) * s, (y1 - y0) * s
        yy, xx = np.mgrid[0:H, 0:W] / s
        a = np.zeros((H, W))
        for e in eyes:
            cx, cy = e["c"][0] - x0, e["c"][1] - y0
            r = np.sqrt(((xx - cx) / (e["rx"] * 1.6)) ** 2 + ((yy - cy) / (e["ry"] * 2.2)) ** 2)
            a += np.clip(1 - r, 0, 1) ** 1.5
        rgb = np.dstack([np.ones_like(a), 0.8 * np.ones_like(a), 0.3 + 0.5 * np.clip(a, 0, 1)])
        _save_glow(rgb, np.clip(a, 0, 1), p)
    return p, [x0, y0, x1, y1]


def gold_card(text, name, font_size=96, width=1000):
    """Gold-lettered card on a dark translucent lozenge (onscreen boon text)."""
    p = _path(f"{name}_{_key([text, font_size, width])}")    # one per language
    if os.path.exists(p):
        return p, None
    from . import media
    ms = media._make_short()
    tick = text.endswith("✓")                      # no font carries ✓ with Devanagari: draw it
    text = text.rstrip("✓ ").strip()
    fp, idx = ms.pick_font(text)
    font = ImageFont.truetype(fp, font_size, index=idx)
    pad = font_size // 2
    tw = int(ImageDraw.Draw(Image.new("RGB", (1, 1))).textlength(text, font=font))
    tk = int(font_size * 0.9) if tick else 0
    W, H = min(width, tw + tk + 3 * pad), int(font_size * 1.9)
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([4, 4, W - 4, H - 4], radius=H // 2, fill=(30, 8, 6, 190),
                        outline=(232, 176, 52, 255), width=5)
    cx = (W - tk) / 2
    d.text((cx, H / 2), text, font=font, anchor="mm", fill=(255, 214, 102, 255),
           stroke_width=3, stroke_fill=(90, 40, 0, 255))
    if tick:
        x0, s_ = cx + tw / 2 + pad * 0.6, tk * 0.8
        pts = [(x0, H / 2), (x0 + s_ * 0.35, H / 2 + s_ * 0.32), (x0 + s_, H / 2 - s_ * 0.42)]
        d.line(pts, fill=(90, 40, 0, 255), width=int(font_size * 0.2), joint="curve")
        d.line(pts, fill=(120, 230, 120, 255), width=int(font_size * 0.12), joint="curve")
    im.save(p)
    return p, H / 1920


GOLD_RGB = (255, 204, 92)
INK = (44, 14, 30)


def signoff_frame(name="signoff_frame", size=1000):
    """The Wonderframe film frame: a gold rounded outline with sprocket holes, transparent
    inside (drawn here, not copied from the logo file, so it stays crisp at any scale)."""
    p = _path(f"{name}_{size}")
    if os.path.exists(p):
        return p
    s = 2
    W = size * s
    im = Image.new("RGBA", (W, W), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    m, lw = int(W * 0.06), int(W * 0.035)
    d.rounded_rectangle([m, m, W - m, W - m], radius=int(W * 0.09), outline=GOLD_RGB + (255,), width=lw)
    hw, hh = int(W * 0.065), int(W * 0.045)
    for k in range(5):
        cx = m + (W - 2 * m) * (k + 0.5) / 5
        for cy in (m + lw + hh * 0.9, W - m - lw - hh * 0.9):
            d.rounded_rectangle([cx - hw / 2, cy - hh / 2, cx + hw / 2, cy + hh / 2],
                                radius=hh // 4, fill=GOLD_RGB + (255,))
    im.resize((size, size), Image.LANCZOS).save(p)
    return p


def signoff_mark(name="signoff_w", size=1000):
    """The gold W with a dark ink stroke, centred, transparent around it."""
    p = _path(f"{name}_{size}")
    if os.path.exists(p):
        return p
    s = 2
    W = size * s
    im = Image.new("RGBA", (W, W), (0, 0, 0, 0))
    font = ImageFont.truetype("/System/Library/Fonts/Supplemental/Arial Rounded Bold.ttf", int(W * 0.62))
    ImageDraw.Draw(im).text((W / 2, W / 2), "W", font=font, anchor="mm", fill=GOLD_RGB + (255,),
                            stroke_width=int(W * 0.03), stroke_fill=INK + (255,))
    im.resize((size, size), Image.LANCZOS).save(p)
    return p


def earth_globe(name="earth_globe", size=800, seed=21):
    """The Earth as a small painted globe (Ep 2: carried on Varaha's tusks): ocean blue
    with green-brown land, a soft terminator, a warm rim and a gold sacred glow."""
    p = _path(name)
    if os.path.exists(p):
        return p
    rng = np.random.default_rng(seed)
    S = size
    yy, xx = (np.mgrid[0:S, 0:S] + 0.5) / (S / 2) - 1
    r = np.sqrt(xx ** 2 + yy ** 2)
    inside = r < 0.86
    z = np.sqrt(np.clip(0.86 ** 2 - r ** 2, 0, None)) / 0.86
    # land: low-frequency noise on the sphere, thresholded
    land = np.zeros((S, S))
    for _ in range(9):
        cx, cy, rr = rng.uniform(-0.7, 0.7), rng.uniform(-0.7, 0.7), rng.uniform(0.12, 0.32)
        land += np.exp(-(((xx - cx) ** 2 + (yy - cy) ** 2) / rr ** 2) * 2.2)
    land = Image.fromarray((np.clip(land, 0, 1.5) / 1.5 * 255).astype(np.uint8)).filter(
        ImageFilter.GaussianBlur(S / 60))
    land = np.asarray(land) / 255.0 > 0.33
    ocean = np.array([0.16, 0.42, 0.66])
    green = np.array([0.36, 0.56, 0.30])
    rgb = np.where(land[..., None], green, ocean) * np.ones((S, S, 3))
    light = np.clip(0.35 + 0.75 * (z * 0.8 - xx * 0.25 - yy * 0.35), 0.25, 1.15)
    rgb = rgb * light[..., None]
    rim = np.clip((r - 0.74) / 0.12, 0, 1) * inside
    rgb = rgb * (1 - 0.35 * rim[..., None]) + np.array([1.0, 0.85, 0.55]) * 0.35 * rim[..., None]
    glow = np.clip(1 - (r - 0.86) / 0.14, 0, 1) * (r >= 0.86)
    alpha = np.where(inside, 1.0, glow ** 2 * 0.7)
    rgb = np.where(inside[..., None], rgb, np.array([1.0, 0.82, 0.45]))
    img = Image.fromarray((np.dstack([np.clip(rgb, 0, 1), alpha]) * 255).astype(np.uint8), "RGBA")
    ink = ImageDraw.Draw(img)
    c, rad = S / 2, 0.86 * S / 2
    ink.ellipse([c - rad, c - rad, c + rad, c + rad], outline=(30, 26, 40, 255), width=max(3, S // 160))
    img.save(p)
    return p


def ripple(name="ripple_ring", size=512):
    """One flat elliptical ripple ring (for blend="add" planes, scaled up and faded)."""
    p = _path(name)
    if os.path.exists(p):
        return p
    yy, xx = np.mgrid[0:size, 0:size] / (size / 2) - 1
    r = np.sqrt(xx ** 2 + yy ** 2)
    a = np.exp(-((r - 0.85) / 0.05) ** 2)
    return _save_glow(np.ones((size, size, 3)) * np.array([0.85, 0.95, 1.0]), a, p)


def fg_column(name="fg_column", w=300, h=1600, rgb=(8, 14, 30)):
    """A soft dark foreground column silhouette, for parallax framing."""
    p = _path(name)
    if os.path.exists(p):
        return p
    a = np.zeros((h, w))
    xx = np.arange(w) / w
    a[:] = np.clip(1 - np.abs(xx - 0.5) / 0.38, 0, 1) ** 0.4
    img = Image.fromarray((a * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(w / 14))
    out = Image.new("RGBA", (w, h), rgb + (0,))
    out.putalpha(img)
    out.save(p)
    return p


def bubbles(name="bubbles", w=600, h=1400, n=40, seed=31):
    p = _path(name)
    if os.path.exists(p):
        return p
    rng = np.random.default_rng(seed)
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    for _ in range(n):
        x, y, r = rng.uniform(0, w), rng.uniform(0, h), rng.uniform(4, 18)
        d.ellipse([x - r, y - r, x + r, y + r], outline=(220, 245, 255, 200), width=max(2, int(r / 5)))
        d.ellipse([x - r * 0.5, y - r * 0.6, x - r * 0.1, y - r * 0.2], fill=(255, 255, 255, 180))
    img.save(p)
    return p


# ---------------------------------------------------------------- action effects (2026-12-17)
# Limited-animation action kit (docs/ANIMATION_PIPELINE.md §5 "Action scenes"). Every texture
# fades to zero alpha at all of its edges: a hard edge shows as a box once scaled up.

def light_streak(name="light_streak", color=(1.0, 0.88, 0.6), w=1024, h=128):
    """Horizontal energy streak, hot head on the RIGHT, tapering to nothing at both ends
    (blend="add"; mirror the plane for leftward travel)."""
    p = _path(name)
    if os.path.exists(p):
        return p
    x = np.linspace(0, 1, w)[None, :]
    y = np.linspace(-1, 1, h)[:, None]
    taper = x ** 1.6 * np.clip((1 - x) / 0.08, 0, 1) ** 0.7
    edge = np.clip(1 - np.abs(y), 0, 1) ** 2
    core = np.exp(-(y / 0.12) ** 2) * taper
    halo = np.exp(-(y / 0.35) ** 2) * taper * 0.5 * edge
    rgb = np.dstack([np.ones((h, w)), color[1] + (1 - color[1]) * core, color[2] + (1 - color[2]) * core])
    return _save_glow(rgb, np.clip(core + halo, 0, 1), p)


def speed_lines(name="speed_lines", n=150, w=1080, h=1920, seed=3):
    """Full-frame horizontal speed lines with a mostly clear band through the middle
    (screen layer, blend="add")."""
    p = _path(name)
    if os.path.exists(p):
        return p
    rng = np.random.default_rng(seed)
    im = Image.new("L", (w, h), 0)
    d = ImageDraw.Draw(im)
    for _ in range(n):
        yy = rng.uniform(0, h)
        if 0.36 * h < yy < 0.64 * h and rng.random() < 0.85:
            continue
        x0 = rng.uniform(-0.3 * w, 0.85 * w)
        d.line([(x0, yy), (x0 + rng.uniform(0.23, 0.85) * w, yy)], fill=int(rng.uniform(120, 255)),
               width=int(rng.uniform(1, 5)))
    a = np.asarray(im.filter(ImageFilter.GaussianBlur(1.2))).astype(float) / 255
    return _save_glow(np.ones((h, w, 3)) * np.array([1.0, 0.94, 0.84]), a, p)


def shock_ring(name="shock_ring", color=(1.0, 0.89, 0.67), size=1024):
    """Impact shock ring: a bright rim with a soft inner wash (blend="add"; squash it
    vertically when it lies on the ground)."""
    p = _path(name)
    if os.path.exists(p):
        return p
    yy, xx = np.mgrid[0:size, 0:size] / (size / 2) - 1
    r = np.sqrt(xx ** 2 + yy ** 2)
    a = np.exp(-((r - 0.82) / 0.06) ** 2) + 0.35 * np.exp(-((r - 0.7) / 0.15) ** 2)
    return _save_glow(np.ones((size, size, 3)) * np.array(color), np.clip(a, 0, 1) * (r < 1), p)


def dust_puff(name="dust_puff", color=(0.77, 0.59, 0.43), size=512, seed=3):
    """Soft billowy dust cloud, lit from above, fading to zero alpha at every edge."""
    p = _path(name)
    if os.path.exists(p):
        return p
    rng = np.random.default_rng(seed)
    yy, xx = np.mgrid[-1:1:size * 1j, -1:1:size * 1j]
    blob = np.zeros((size, size))
    for _ in range(40):
        cx, cy, rad = rng.normal(0, 0.28), rng.uniform(-0.5, 0.4), rng.uniform(0.12, 0.3)
        blob += np.exp(-((xx - cx) ** 2 + (yy - cy) ** 2) / (2 * rad ** 2))
    blob /= blob.max()
    fall = np.clip(1 - np.hypot(xx, yy * 1.1), 0, 1) ** 0.8
    lit = (0.75 + 0.35 * (1 - (yy + 1) / 2))[..., None]
    rgb = np.clip(np.ones((size, size, 3)) * np.array(color) * lit, 0, 1)
    return _save_glow(rgb, np.clip(blob * 1.2, 0, 1) * fall * 0.86, p)


def arrow(name="arrow", w=1024, h=64):
    """A plain arrow pointing RIGHT: fletching, wooden shaft, gold head. 16:1 aspect."""
    p = _path(name)
    if os.path.exists(p):
        return p
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rectangle((90, 29, 930, 35), fill=(122, 74, 38, 255))
    d.rectangle((90, 29, 930, 30), fill=(168, 112, 62, 255))
    d.polygon([(930, 14), (1020, 32), (930, 50), (948, 32)], fill=(222, 172, 70, 255))
    d.line([(930, 14), (1020, 32)], fill=(255, 226, 140, 255), width=2)
    d.polygon([(10, 4), (120, 30), (150, 30), (60, 4)], fill=(238, 232, 218, 255))
    d.polygon([(10, 60), (120, 34), (150, 34), (60, 60)], fill=(238, 232, 218, 255))
    d.rectangle((150, 28, 175, 36), fill=(205, 160, 60, 255))
    im.save(p)
    return p


def ember(name="ember", color=(1.0, 0.63, 0.27)):
    return radial_glow(name, color=color, size=64, falloff=3.0)
