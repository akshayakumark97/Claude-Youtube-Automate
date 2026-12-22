"""Stage 5a: build a character's face overlays from its frozen design.

    .venv/bin/python3 -m studio.rig_prep prahlada hiranyakashipu

Reads assets/characters/<id>/v<N>/character.json + base.png and writes, beside them:
  overlays/blink.png        both eyes closed (skin inpainted over the eye, lid line drawn)
  overlays/mouth_<V>.png    one per Rhubarb viseme A–H (X = the design's own mouth)
  overlays/front_<name>.png a layer that sits above the mouth (e.g. a moustache)
  rig.json                  character.json + overlay boxes, consumed by blender/build_scene.py

The base design is never edited: every change is an overlay on the head bone, so the
character stays the approved frozen rig (docs/CHARACTER_DESIGN_GUIDELINES.md).
"""
import json
import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from .story import BASE_DIR

SS = 4                       # supersampling for drawn shapes
VISEMES = "ABCDEFGH"


def char_dir(cid):
    root = os.path.join(BASE_DIR, "assets", "characters", cid)
    v = max(int(d[1:]) for d in os.listdir(root) if d.startswith("v") and d[1:].isdigit())
    return os.path.join(root, f"v{v}")


def hex_rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def harmonic_fill(rgb, mask, iters=600):
    """Fill mask pixels by solving Laplace's equation from the border (seamless skin)."""
    out = rgb.astype(np.float32).copy()
    m = mask.astype(bool)
    known = out[~m]
    out[m] = known.mean(axis=0) if known.size else 0
    for _ in range(iters):
        avg = (np.roll(out, 1, 0) + np.roll(out, -1, 0) +
               np.roll(out, 1, 1) + np.roll(out, -1, 1)) / 4
        out[m] = avg[m]
    return out


def ellipse_mask(shape, cx, cy, rx, ry):
    yy, xx = np.mgrid[0:shape[0], 0:shape[1]]
    return ((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2 <= 1


def patch(base, box, mask_fn, feather=2.0, dark=None, light=None, reach=None):
    """Inpainted skin patch over box: returns RGBA crop whose alpha is the feathered mask.
    dark: also refill pixels darker than this luma (e.g. a moustache touching the mouth),
    so the fill is drawn from skin only; the `front` layer restores the moustache on top."""
    x0, y0, x1, y1 = box
    pad = 6
    X0, Y0, X1, Y1 = x0 - pad, y0 - pad, x1 + pad, y1 + pad
    crop = np.asarray(base.crop((X0, Y0, X1, Y1)).convert("RGBA")).astype(np.float32)
    m = mask_fn(crop.shape[:2], X0, Y0)
    near = np.ones_like(m)
    if reach:                                # refill dark/light pixels only this close to the mouth
        grown = Image.fromarray((m * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(2 * int(reach) + 1))
        near = np.asarray(grown) > 0
    luma = crop[..., :3] @ np.array([0.299, 0.587, 0.114])
    if dark is not None:
        m = m | ((luma < dark) & near)
    if light is not None:                    # a white moustache: fill from skin only
        m = m | ((luma > light) & near)
    filled = harmonic_fill(crop[..., :3], m)
    alpha = Image.fromarray((m * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(feather))
    a = np.asarray(alpha).astype(np.float32)
    a = np.maximum(a, (m * 255))            # solid inside, soft only outward
    rgba = np.dstack([filled, a]).clip(0, 255).astype(np.uint8)
    return Image.fromarray(rgba, "RGBA"), (X0, Y0, X1, Y1)


def lens(cx, cy, a, h, n=40, top=0.35):
    pts = []
    for i in range(n + 1):
        t = -1 + 2 * i / n
        pts.append((cx + a * t, cy - h * top * math.sqrt(max(0, 1 - t * t))))
    for i in range(n, -1, -1):
        t = -1 + 2 * i / n
        pts.append((cx + a * t, cy + h * (1 - top) * math.sqrt(max(0, 1 - t * t)) ** 0.8))
    return pts


def draw_viseme(v, w, pal):
    """Mouth shape on a transparent canvas, centred; returns (image, half_size)."""
    half = int(w * 0.6) + 4
    size = 2 * half * SS
    im = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    c = size / 2
    W = w * SS
    line = hex_rgb(pal["line"]) + (255,)
    lw = max(2, int(0.055 * W))
    if v == "A":                                         # M B P: lips pressed
        d.line([(c - 0.34 * W, c), (c + 0.34 * W, c)], fill=line, width=int(lw * 1.4))
        return im.resize((2 * half, 2 * half), Image.LANCZOS), half
    dims = {"B": (0.30, 0.17), "C": (0.33, 0.32), "D": (0.37, 0.50), "E": (0.22, 0.40),
            "F": (0.14, 0.22), "G": (0.28, 0.16), "H": (0.31, 0.32)}[v]
    a, h = dims[0] * W, dims[1] * W
    shape = lens(c, c, a, h)
    d.polygon(shape, fill=hex_rgb(pal["inside"]) + (255,))
    inner = Image.new("L", im.size, 0)
    ImageDraw.Draw(inner).polygon(shape, fill=255)
    deco = Image.new("RGBA", im.size, (0, 0, 0, 0))
    dd = ImageDraw.Draw(deco)
    if v in "BCDG":                                      # upper teeth
        th = {"B": 0.55, "C": 0.28, "D": 0.20, "G": 0.62}[v] * h
        dd.rectangle([c - a, c - h, c + a, c - h * 0.35 + th], fill=hex_rgb(pal["teeth"]) + (255,))
    if v in "CDH":                                       # tongue
        ty = c + h * (0.15 if v == "H" else 0.38)
        dd.ellipse([c - a * 0.6, ty - h * 0.18, c + a * 0.6, ty + h * 0.55],
                   fill=hex_rgb(pal["tongue"]) + (255,))
    im.paste(deco, (0, 0), Image.composite(deco, Image.new("RGBA", im.size), inner).split()[3])
    d.line(shape + [shape[0]], fill=line, width=lw, joint="curve")
    return im.resize((2 * half, 2 * half), Image.LANCZOS), half


PAINTED_DIMS = {"A": (0.0, 0.0), "B": (0.30, 0.07), "C": (0.32, 0.13), "D": (0.34, 0.20),
                "E": (0.22, 0.16), "F": (0.15, 0.09), "G": (0.28, 0.06), "H": (0.30, 0.13)}


def painted_visemes(base, mo, skin, sbox, f, odir, overlays):
    """Mouths for detailed painted faces (mouth.style = "painted"): the design's own lips
    are kept and part when speaking. The upper lip stays, the lower lip drops by the
    viseme's opening, and a soft dark mouth (teeth / tongue hints, no outline) shows
    between them. A cartoon mouth pasted on a painted face reads as a sticker."""
    (ex0, ey0), (ex1, ey1) = mo["erase"]
    cx, cy = mo["c"]
    W = mo["w"]
    maxdy = int(max(d[1] for d in PAINTED_DIMS.values()) * W) + 2
    pad = int(3 * f)
    X0, Y0 = min(sbox[0], int(ex0) - pad), min(sbox[1], int(ey0) - pad)
    X1, Y1 = max(sbox[2], int(ex1) + pad), max(sbox[3], int(ey1) + pad + maxdy)
    orig = np.asarray(base.crop((X0, Y0, X1, Y1))).astype(np.float32)
    h, w = orig.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w]
    lips = ellipse_mask((h, w), (ex0 + ex1) / 2 - X0, (ey0 + ey1) / 2 - Y0,
                        (ex1 - ex0) / 2 + 1, (ey1 - ey0) / 2 + 1)
    lips = np.asarray(Image.fromarray((lips * 255).astype(np.uint8))
                      .filter(ImageFilter.GaussianBlur(1.2 * f))).astype(np.float32) / 255
    split = np.clip((cy - Y0 - yy) / (1.5 * f) + 0.5, 0, 1)       # 1 above the lip line
    up_a, lo_a = lips * split, lips * (1 - split)
    pal = mo.get("painted", {})
    inside = hex_rgb(pal.get("inside", "#2a100e"))
    teeth = hex_rgb(pal.get("teeth", "#e4d8c6"))
    tongue = hex_rgb(pal.get("tongue", "#8e443c"))

    def layer(rgb_src, a, dy):
        out = np.zeros((h, w, 4), np.float32)
        if dy:
            out[dy:, :, :3] = rgb_src[:-dy, :, :3]
            out[dy:, :, 3] = a[:-dy] * rgb_src[:-dy, :, 3] / 255 * 255
        else:
            out[..., :3] = rgb_src[..., :3]
            out[..., 3] = a * rgb_src[..., 3]
        return Image.fromarray(out.clip(0, 255).astype(np.uint8), "RGBA")

    for v in VISEMES:
        da, dh = PAINTED_DIMS[v]
        dy = int(round(dh * W))
        canvas = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        canvas.alpha_composite(skin, (sbox[0] - X0, sbox[1] - Y0))
        if dy > 0:
            a = da * W
            ocx, ocy = (cx - X0) * SS, (cy - Y0 + dy / 2) * SS
            hh = (dy / 2 + 1.2 * f) * SS
            big = Image.new("RGBA", (w * SS, h * SS), (0, 0, 0, 0))
            d = ImageDraw.Draw(big)
            box = [ocx - a * SS, ocy - hh, ocx + a * SS, ocy + hh]
            d.ellipse(box, fill=inside + (255,))
            inner = Image.new("L", big.size, 0)
            ImageDraw.Draw(inner).ellipse(box, fill=255)
            deco = Image.new("RGBA", big.size, (0, 0, 0, 0))
            dd = ImageDraw.Draw(deco)
            if v in "BCDGH":                                    # upper teeth edge
                dd.rectangle([box[0], box[1], box[2], ocy - hh + 0.55 * hh], fill=teeth + (225,))
            if v in "CDH":                                      # tongue low in the mouth
                dd.ellipse([ocx - a * SS * 0.55, ocy + 0.25 * hh, ocx + a * SS * 0.55, ocy + 1.6 * hh],
                           fill=tongue + (200,))
            big.paste(deco, (0, 0), Image.composite(deco, Image.new("RGBA", big.size), inner).split()[3])
            sm = big.resize((w, h), Image.LANCZOS).filter(ImageFilter.GaussianBlur(0.5 * f))
            canvas.alpha_composite(sm)
        canvas.alpha_composite(layer(orig, up_a, 0))
        canvas.alpha_composite(layer(orig, lo_a, dy))
        canvas.save(os.path.join(odir, f"mouth_{v}.png"))
        overlays.append({"name": f"mouth_{v}", "file": f"overlays/mouth_{v}.png",
                         "box": [X0, Y0, X1, Y1], "z": 1})


def scale_face(face, f):
    """Face landmarks are in design pixels; scale them to the texture actually used."""
    def sc(v, k):
        if k in ("lid_line", "mouth_palette", "name", "max_luma", "min_luma", "dark", "light"):
            return v
        if isinstance(v, dict):
            return {kk: sc(vv, kk) for kk, vv in v.items()}
        if isinstance(v, list):
            return [sc(x, k) for x in v]
        if isinstance(v, (int, float)):
            return int(round(v * f))
        return v
    return {k: sc(v, k) for k, v in face.items()}


def build(cid):
    cdir = char_dir(cid)
    spec = json.load(open(os.path.join(cdir, "character.json")))
    base = Image.open(os.path.join(cdir, spec["image"])).convert("RGBA")
    design_w = base.width
    hd = os.path.join(cdir, "base_hd.png")
    if os.path.exists(hd):                       # overlays must match the texture's resolution
        base = Image.open(hd).convert("RGBA")
    f = base.width / design_w
    face = scale_face(spec["face"], f)
    odir = os.path.join(cdir, "overlays")
    os.makedirs(odir, exist_ok=True)
    overlays = []

    # Blink: inpaint each eye, then draw a closed-lid line.
    eyes = face["eyes"]
    x0 = min(e["c"][0] - e["rx"] for e in eyes) - 4
    x1 = max(e["c"][0] + e["rx"] for e in eyes) + 4
    y0 = min(e["c"][1] - e["ry"] for e in eyes) - 4
    y1 = max(e["c"][1] + e["ry"] for e in eyes) + 4

    def eye_mask(shape, X0, Y0):
        m = np.zeros(shape, bool)
        for e in eyes:
            m |= ellipse_mask(shape, e["c"][0] - X0, e["c"][1] - Y0, e["rx"] + 4, e["ry"] + 4)
        return m
    blink, box = patch(base, (x0, y0, x1, y1), eye_mask, feather=2.5)
    if face.get("lid_fill"):
        # Brows touching the eyes poison an inpaint; fill each lid from a skin sample.
        arr = np.asarray(blink).copy()
        px = np.asarray(base.convert("RGB")).astype(np.float32)
        for e, (sx, sy) in zip(eyes, face["lid_fill"]):
            col = px[sy - 2:sy + 3, sx - 2:sx + 3].reshape(-1, 3).mean(0)
            m = ellipse_mask(arr.shape[:2], e["c"][0] - box[0], e["c"][1] - box[1],
                             e["rx"] + 3, e["ry"] + 3)
            arr[m, :3] = col
        blink = Image.fromarray(arr, "RGBA")
    big = Image.new("RGBA", (blink.width * SS, blink.height * SS), (0, 0, 0, 0))
    d = ImageDraw.Draw(big)
    for e in eyes:
        cx, cy = (e["c"][0] - box[0]) * SS, (e["c"][1] - box[1] + e["ry"] * 0.25) * SS
        rx, ry = e["rx"] * SS * 0.95, e["ry"] * SS * 0.45
        d.arc([cx - rx, cy - ry, cx + rx, cy + ry], 15, 165,
              fill=hex_rgb(face["lid_line"]) + (255,), width=max(3, int(e["ry"] * 0.16 * SS)))
    blink.alpha_composite(big.resize(blink.size, Image.LANCZOS))
    blink.save(os.path.join(odir, "blink.png"))
    overlays.append({"name": "blink", "file": "overlays/blink.png", "box": box, "z": 1})

    # Expressions: inpaint a region, draw a replacement (e.g. a calm closed muzzle).
    for name, ex in face.get("expressions", {}).items():
        (ex0, ey0), (ex1, ey1) = ex["erase"]

        def ex_mask(shape, X0, Y0, ex0=ex0, ey0=ey0, ex1=ex1, ey1=ey1):
            return ellipse_mask(shape, (ex0 + ex1) / 2 - X0, (ey0 + ey1) / 2 - Y0,
                                (ex1 - ex0) / 2, (ey1 - ey0) / 2)
        img, ebox = patch(base, (ex0, ey0, ex1, ey1), ex_mask, feather=3)
        if ex.get("fill"):                       # flat fill: inpainting smears dark mouths
            arr = np.asarray(img).copy()
            fx, fy = ex["fill"]
            col = np.asarray(base.convert("RGB")).astype(np.float32)[fy - 3:fy + 4, fx - 3:fx + 4]
            m = ex_mask(arr.shape[:2], ebox[0], ebox[1])
            arr[m, :3] = col.reshape(-1, 3).mean(0)
            img = Image.fromarray(arr, "RGBA")
        big = Image.new("RGBA", (img.width * SS, img.height * SS), (0, 0, 0, 0))
        d = ImageDraw.Draw(big)
        if ex["draw"] == "lion_closed":          # nose-to-lip line and a soft 'w' mouth
            cx = ((ex0 + ex1) / 2 - ebox[0]) * SS
            top = (ey0 - ebox[1]) * SS
            h = (ey1 - ey0) * SS
            w = (ex1 - ex0) * SS
            lw = max(3, int(w * 0.035))
            col = hex_rgb(ex["line"]) + (255,)
            d.line([(cx, top + 0.05 * h), (cx, top + 0.32 * h)], fill=col, width=lw)
            pts = [(cx - 0.34 * w, top + 0.22 * h), (cx - 0.17 * w, top + 0.38 * h),
                   (cx, top + 0.32 * h), (cx + 0.17 * w, top + 0.38 * h),
                   (cx + 0.34 * w, top + 0.22 * h)]
            d.line(pts, fill=col, width=lw, joint="curve")
        img.alpha_composite(big.resize(img.size, Image.LANCZOS))
        img.save(os.path.join(odir, f"expr_{name}.png"))
        overlays.append({"name": f"expr_{name}", "file": f"overlays/expr_{name}.png",
                         "box": list(ebox), "z": 1})

    # Mouths: inpaint the design's own mouth, draw each viseme on top.
    mo = face.get("mouth")
    if not mo:
        return finish(cid, cdir, spec, base, design_w, f, odir, overlays)
    (ex0, ey0), (ex1, ey1) = mo["erase"]

    def mouth_mask(shape, X0, Y0):
        return ellipse_mask(shape, (ex0 + ex1) / 2 - X0, (ey0 + ey1) / 2 - Y0,
                            (ex1 - ex0) / 2 + 2, (ey1 - ey0) / 2 + 2)
    skin, sbox = patch(base, (ex0, ey0, ex1, ey1), mouth_mask, dark=mo.get("dark"),
                       light=mo.get("light"), reach=mo.get("reach"))
    if mo.get("style") == "painted":
        painted_visemes(base, mo, skin, sbox, f, odir, overlays)
        return finish(cid, cdir, spec, base, design_w, f, odir, overlays)
    for v in VISEMES:
        shape, half = draw_viseme(v, mo["w"], face["mouth_palette"])
        cx, cy = mo["c"]
        X0 = min(sbox[0], cx - half)
        Y0 = min(sbox[1], cy - half)
        X1 = max(sbox[2], cx + half)
        Y1 = max(sbox[3], cy + half)
        canvas = Image.new("RGBA", (X1 - X0, Y1 - Y0), (0, 0, 0, 0))
        canvas.alpha_composite(skin, (sbox[0] - X0, sbox[1] - Y0))
        canvas.alpha_composite(shape, (cx - half - X0, cy - half - Y0))
        canvas.save(os.path.join(odir, f"mouth_{v}.png"))
        overlays.append({"name": f"mouth_{v}", "file": f"overlays/mouth_{v}.png",
                         "box": [X0, Y0, X1, Y1], "z": 1})

    return finish(cid, cdir, spec, base, design_w, f, odir, overlays)


def sudarshana(r_px):
    """Procedural Sudarshana chakra: gold disc, spokes, a ring of flame-tipped teeth."""
    S2 = 2 * r_px * SS
    im = Image.new("RGBA", (S2, S2), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    c = S2 / 2
    R = c * 0.98
    gold, deep, light = (232, 176, 52, 255), (150, 92, 20, 255), (255, 226, 120, 255)
    line = (90, 45, 10, 255)
    n = 24
    teeth = []
    for i in range(2 * n):
        a = math.pi * i / n
        rr = R if i % 2 == 0 else R * 0.74
        sk = 0.10 if i % 2 == 0 else 0
        teeth.append((c + rr * math.cos(a + sk), c + rr * math.sin(a + sk)))
    d.polygon(teeth, fill=(255, 140, 30, 255), outline=line, width=SS * 2)
    d.ellipse([c - R * 0.76, c - R * 0.76, c + R * 0.76, c + R * 0.76], fill=gold,
              outline=line, width=SS * 2)
    d.ellipse([c - R * 0.62, c - R * 0.62, c + R * 0.62, c + R * 0.62], fill=deep)
    for i in range(12):
        a = 2 * math.pi * i / 12
        d.line([(c + R * 0.16 * math.cos(a), c + R * 0.16 * math.sin(a)),
                (c + R * 0.6 * math.cos(a), c + R * 0.6 * math.sin(a))], fill=light,
               width=SS * 3)
    d.ellipse([c - R * 0.2, c - R * 0.2, c + R * 0.2, c + R * 0.2], fill=light,
              outline=line, width=SS * 2)
    d.ellipse([c - R * 0.07, c - R * 0.07, c + R * 0.07, c + R * 0.07], fill=(200, 30, 40, 255))
    return im.resize((2 * r_px, 2 * r_px), Image.LANCZOS)


def finish(cid, cdir, spec, base, design_w, f, odir, overlays):
    face = scale_face(spec["face"], f)
    # Front layer (moustache etc.): the design's own dark pixels, lifted above the mouth.
    fr = face.get("front")
    if fr:
        (fx0, fy0), (fx1, fy1) = fr["box"]
        crop = np.asarray(base.crop((fx0, fy0, fx1, fy1))).astype(np.float32)
        luma = crop[..., :3] @ np.array([0.299, 0.587, 0.114])
        if "min_luma" in fr:                     # a light moustache/beard (e.g. Varuna's white)
            a = np.clip((luma - fr["min_luma"] + 25) / 25, 0, 1) * (crop[..., 3] / 255)
        else:
            a = np.clip((fr["max_luma"] + 25 - luma) / 25, 0, 1) * (crop[..., 3] / 255)
        crop[..., 3] = a * 255
        Image.fromarray(crop.astype(np.uint8), "RGBA").save(
            os.path.join(odir, f"front_{fr['name']}.png"))
        overlays.append({"name": f"front_{fr['name']}", "file": f"overlays/front_{fr['name']}.png",
                         "box": [fx0, fy0, fx1, fy1], "z": 2})

    # Cut-out parts: limbs that move a lot become rigid layers on their own bone, and
    # leave a hole in the body texture (the body is drawn on top, hiding the joint).
    body = base.copy()
    for part in spec.get("parts", []):
        if part.get("procedural") == "sudarshana":
            cx, cy, r = part["erase"]["circle"]
            hole = np.asarray(body).copy()
            yy, xx = np.mgrid[0:hole.shape[0], 0:hole.shape[1]]
            keep = np.zeros(hole.shape[:2], bool)
            for (kx0, ky0), (kx1, ky1) in part["erase"]["keep_box"]:   # the holding hand
                keep |= (xx >= kx0 * f) & (xx <= kx1 * f) & (yy >= ky0 * f) & (yy <= ky1 * f)
            m = ((xx - cx * f) ** 2 + (yy - cy * f) ** 2 <= (r * f) ** 2) & ~keep
            if part["erase"].get("gold_above"):    # plate remnants beside the fingers
                rgb = hole[..., :3].astype(int)
                gold = (rgb[..., 0] > 150) & (rgb[..., 1] > 100) & (rgb[..., 2] < 120) & \
                       (rgb[..., 0] - rgb[..., 2] > 90)
                m |= gold & (yy < part["erase"]["gold_above"] * f) & \
                    ((xx - cx * f) ** 2 + (yy - cy * f) ** 2 <= ((r + 6) * f) ** 2)
            hole[m, 3] = 0
            body = Image.fromarray(hole, "RGBA")
            rp = int(part["r"] * f)
            sudarshana(rp).save(os.path.join(odir, f"part_{part['name']}.png"))
            pc = part["c"]
            overlays.append({"name": f"part_{part['name']}", "file": f"overlays/part_{part['name']}.png",
                             "box": [pc[0] * f - rp, pc[1] * f - rp, pc[0] * f + rp, pc[1] * f + rp],
                             "z": part.get("z", -1), "bone": part["bone"], "always": True})
            continue
        poly = [(x * f, y * f) for x, y in part["poly"]]
        m = Image.new("L", base.size, 0)
        ImageDraw.Draw(m).polygon(poly, fill=255)
        piece = Image.new("RGBA", base.size, (0, 0, 0, 0))
        piece.paste(base, (0, 0), Image.composite(base.getchannel("A"), m, m))
        piece.putalpha(Image.fromarray(np.minimum(np.asarray(base.getchannel("A")),
                                                  np.asarray(m))))
        if part.get("stub"):                     # hidden limb root behind a pad/sleeve
            (sx0, sy0), (sx1, sy1) = part["stub"]["box"]
            sx, sy = part["stub"]["sample"]
            col = tuple(int(c) for c in np.asarray(base.convert("RGB"))[int(sy * f), int(sx * f)])
            stub = Image.new("RGBA", base.size, (0, 0, 0, 0))
            ImageDraw.Draw(stub).rounded_rectangle(
                [sx0 * f, sy0 * f, sx1 * f, sy1 * f], radius=12 * f, fill=col + (255,))
            stub.alpha_composite(piece)
            piece = stub
        hole = np.asarray(body).copy()
        hole[np.asarray(m) > 0, 3] = 0
        body = Image.fromarray(hole, "RGBA")
        bb = piece.getbbox()
        piece.crop(bb).save(os.path.join(odir, f"part_{part['name']}.png"))
        overlays.append({"name": f"part_{part['name']}", "file": f"overlays/part_{part['name']}.png",
                         "box": list(bb), "z": part.get("z", -1), "bone": part["bone"],
                         "always": True})
    texture = "base_hd.png" if f != 1 else spec["image"]
    if spec.get("parts"):
        body.save(os.path.join(cdir, "body_hd.png"))
        texture = "body_hd.png"

    for o in overlays:                           # boxes back in design pixels
        o["box"] = [round(v / f, 3) for v in o["box"]]
    rig = dict(spec, size=[design_w, round(base.height / f)], texture_scale=f,
               texture=texture, overlays=overlays)
    json.dump(rig, open(os.path.join(cdir, "rig.json"), "w"), indent=1)
    print(f"{cid}: {len(overlays)} overlays → {cdir}")
    return cdir


if __name__ == "__main__":
    for c in sys.argv[1:]:
        build(c)
