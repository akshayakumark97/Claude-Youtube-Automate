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
    p = _path(name)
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
    p = _path(name)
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
