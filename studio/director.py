"""Direction toolkit: turns one scene window of the timeline into a baked scene.json for
blender/build_scene.py. Story-specific choreography lives in studio/recipes/<story>.py and
only calls the tools here; everything a recipe does not set gets sensible life by default
(breathing, sway, blinks, lip-sync, voice-driven head motion, captions).

Coordinates: world units; x across, y depth (camera looks +y), z up. Times are seconds
local to the scene window unless named `abs_`.
"""
import json
import math
import os

import numpy as np

from . import fxart, media
from .story import BASE_DIR, asset_dir

VFOV_TAN = 18 / 40           # half-height/distance at the default 40 mm lens
LENS = 40
FAR = 1000.0                 # x position that parks a hidden character out of shot
BG_PLACE = {"width": 7.43, "height": 13.0, "x": 0.3, "y": 6.0, "z": 2.6}
GRADES = {"dusk": [1.0, 0.9, 0.86], "asura-court": [1.0, 0.86, 0.84], "day": [1.0, 0.98, 0.94],
          "divine": [1.0, 0.95, 0.9], "night": [0.55, 0.66, 0.92]}


def ease(x):
    x = np.clip(x, 0.0, 1.0)
    return x * x * (3 - 2 * x)


def ease_out_back(x, s=1.6):
    x = np.clip(x, 0.0, 1.0) - 1
    return 1 + (s + 1) * x ** 3 + s * x ** 2


def rig_of(cid, story=None):
    d = asset_dir("characters", cid, story)
    return d, json.load(open(os.path.join(d, "rig.json")))


class Scene:
    def __init__(self, story, tl, narration, spec, sc_tl, w0, w1, root, out, seed=7):
        self.story, self.tl, self.spec = story, tl, spec
        self.fps = tl["fps"]
        self.w0, self.w1 = w0, w1
        self.f0 = int(round(w0 * self.fps))
        self.n = int(round(w1 * self.fps)) - self.f0
        self.T = (self.f0 + np.arange(self.n)) / self.fps - w0
        self.dur = w1 - w0
        self.out = out
        self.rng = np.random.default_rng(seed)
        self.cam = [None] * self.n
        self.chars, self.planes, self.screen, self.sfx = {}, [], [], []
        self.caption_events = []
        self.tint = GRADES.get(spec.get("grade"), [1, 1, 1])
        self.bg = None
        self.set_bg(spec.get("location"))
        os.makedirs(os.path.join(out, "lines"), exist_ok=True)
        self.lines = []
        for ln in sc_tl["lines"]:
            src = os.path.join(root, "lines", ln["id"] + ".wav")
            fx = (story["cast"].get(ln["speaker"]) or {}).get("fx")
            wav = media.tempo_line(src, os.path.join(out, "lines", ln["id"] + ".wav"),
                                   tl["tempo"], fx)
            text = narration[ln["id"]]["text"]
            s, e = ln["start"] - w0, ln["end"] - w0
            chunks = media.caption_chunks(text)
            wts = np.array([len(c) for c in chunks], float)
            bounds = s + np.concatenate([[0], np.cumsum(wts) / wts.sum()]) * (e - s)
            cues = media.visemes(wav)
            gaps = [s + (a + b) / 2 for a, b, v in cues if v == "X" and b - a > 0.08]
            for k in range(1, len(bounds) - 1):     # snap chunk joins to real pauses
                near = [g for g in gaps if abs(g - bounds[k]) < 0.6 and bounds[k - 1] < g < bounds[k + 1]]
                if near:
                    bounds[k] = min(near, key=lambda g: abs(g - bounds[k]))
            self.lines.append(dict(ln, wav=wav, s=s, e=e, text=text, chunks=chunks,
                                   bounds=bounds, cues=cues,
                                   env=media.envelope(wav, self.fps),
                                   pause=media.phrase_pause(wav)))

    # ------------------------------------------------------------------ time helpers
    def fr(self, t):
        """Local seconds → 0-based frame index (clamped)."""
        return int(np.clip(round(t * self.fps), 0, self.n))

    def _end(self, t1):
        """Exclusive 1-based end frame; 'until the end' always includes the last frame."""
        if t1 is None or t1 >= self.dur - 1e-6:
            return self.n + 1
        return self.fr(t1) + 1

    def span(self, t0, t1):
        return range(self.fr(t0), self.fr(t1))

    def chunk_time(self, line_idx, chunk_idx):
        return float(self.lines[line_idx]["bounds"][chunk_idx])

    # ------------------------------------------------------------------ background
    def set_bg(self, location, tint=None, **place):
        if not location or location == "black":
            self.bg = None
            return
        location = location.split("_to_")[0]          # a walk from A to B plays on A's plate
        d = asset_dir("backgrounds", location, self.story)
        img = os.path.join(d, "bg_hd.png")
        if not os.path.exists(img):
            img = os.path.join(d, "bg.png")
        self.bg = dict(BG_PLACE, image=img, **place)
        if tint:
            self.bg["tint"] = tint

    # ------------------------------------------------------------------ characters
    def char(self, cid, x, y=0.0, z=0.0, mirror=False, tint=None, blinks=True, key=None,
             shadow=True):
        """key: a second instance of the same rig in one scene (e.g. lit and silhouette)."""
        d, rig = rig_of(cid, self.story)
        cid = key or cid
        W, H = rig["size"]
        k = rig["height"] / H
        ry = rig["bones"]["root"]["head"][1]
        hb = rig["bones"]["head"]
        ph = self.rng.uniform(0, 6)
        c = dict(id=cid, dir=d, rig=rig, x=x, y=y, z=z, mirror=mirror, tint=tint, k=k, ry=ry,
                 h=rig["height"], w=W * k,
                 head_z=(ry - (hb["head"][1] + hb["tail"][1]) / 2) * k,
                 bones={"torso": {"scale": [[1.0, 1 + 0.007 * math.sin(2 * math.pi * t / 3.4 + ph)]
                                            for t in self.T]},
                        "head": {"rot": (1.2 * np.sin(2 * np.pi * self.T / 4.3 + ph)).tolist()}},
                 overlays={}, track={}, shadow=shadow)
        for o in rig["overlays"]:
            if o["name"].startswith("front_"):
                c["overlays"][o["name"]] = [[1, self.n + 1]]
        if blinks:
            bl, t = [], self.rng.uniform(0.4, 1.6)
            while t < self.dur:
                f = self.fr(t) + 1
                bl.append([f, f + 3])
                t += self.rng.uniform(2.2, 4.5)
            c["overlays"]["blink"] = bl
        self.chars[cid] = c
        return c

    def world(self, cid, px, py):
        """Design pixel of a character → world (x, z), ignoring animation."""
        c = self.chars[cid]
        rx = c["rig"]["bones"]["root"]["head"][0]
        sx = -1 if c["mirror"] else 1
        return c["x"] + sx * (px - rx) * c["k"], c["z"] + (c["ry"] - py) * c["k"]

    def track(self, cid, key, values, frames=None):
        c = self.chars[cid]
        arr = c["track"].setdefault(key, [c.get(key, 0.0) if key != "s" else 1.0] * self.n)
        idx = frames if frames is not None else range(self.n)
        for i, v in zip(idx, values):
            arr[i] = float(v)

    def visible(self, cid, t0, t1):
        """Show a character only in [t0, t1): parked far away otherwise."""
        c = self.chars[cid]
        arr = c["track"].setdefault("x", [c["x"]] * self.n)
        for i in range(self.n):
            if not (self.fr(t0) <= i < self.fr(t1)):
                arr[i] = FAR

    def bone(self, cid, name, values, frames=None, key="rot", add=False):
        b = self.chars[cid]["bones"].setdefault(name, {})
        arr = b.setdefault(key, [0.0] * self.n)
        idx = frames if frames is not None else range(self.n)
        for i, v in zip(idx, values):
            arr[i] = float(arr[i] + v if add else v)

    def overlay(self, cid, name, t0, t1):
        self.chars[cid]["overlays"].setdefault(name, []).append([self.fr(t0) + 1, self.fr(t1) + 1])

    def eyes_closed(self, cid, t0=0.0, t1=None):
        t1 = self.dur if t1 is None else t1
        c = self.chars[cid]
        c["overlays"]["blink"] = [b for b in c["overlays"].get("blink", [])
                                  if b[1] <= self.fr(t0) + 1 or b[0] >= self.fr(t1) + 1]
        self.overlay(cid, "blink", t0, t1)

    def mouth_loop(self, cid, t0, t1, shapes=("B", "C", "B", "A"), rate=6.0):
        """Silent chanting/laughing: cycle mouth shapes."""
        t = t0
        i = 0
        while t < t1:
            self.overlay(cid, f"mouth_{shapes[i % len(shapes)]}", t, min(t1, t + 1 / rate))
            t += 1 / rate
            i += 1

    def gesture_point(self, cid, t, side="l", amount=72, fore=18):
        arm, forearm = f"arm_{side}", f"fore_{side}"
        a, f_, lean = [], [], []
        for tt in self.T:
            x = (tt - t + 0.12) / 0.34
            anti = -6 * math.sin(math.pi * float(np.clip((tt - t + 0.22) / 0.12, 0, 1)))
            a.append(anti + amount * float(ease_out_back(x)))
            f_.append(fore * float(ease_out_back((tt - t + 0.05) / 0.34)))
            lean.append(-2.5 * float(ease(x)))
        self.bone(cid, arm, a)
        self.bone(cid, forearm, f_)
        self.bone(cid, "torso", lean)

    # ------------------------------------------------------------------ camera
    def frame_on(self, x, zc, vh, y_target, lens=LENS, tilt=0.0, roll=0.0):
        """Camera row [x, y, z, lens, tilt, roll]. Rows may carry a 7th value, a vertical
        lens shift (fraction of frame height, + shows more above): it reframes a level
        eye-height camera toward the sky without tilting it."""
        d = vh / 2 / (18 / lens)
        return [x, y_target - d, zc, lens, tilt, roll]

    def camera(self, t0, t1, fn):
        """fn(p) → camera row, p = 0..1 progress through [t0, t1)."""
        fs = self.span(t0, t1)
        L = max(len(fs) - 1, 1)
        for j, i in enumerate(fs):
            self.cam[i] = list(fn(j / L))

    def close_up(self, cid, t0, t1, frac=0.62, push=0.08, head_pos=0.38, lens=LENS):
        c = self.chars[cid]
        vh = frac * c["h"]
        z = c["head_z"] - (0.5 - head_pos) * vh

        def fn(p):
            return self.frame_on(c["x"], z, vh * (1.06 - push * float(ease(p))), c["y"], lens)
        self.camera(t0, t1, fn)

    def shake(self, t, dur=0.5, amp=0.03, roll=0.0, build=False):
        """Camera shake that decays over dur (build=True: rises instead, for tension).
        roll defaults to 0: the camera stays level (eye-level rule, 2026-12-17)."""
        for i in self.span(t, t + dur):
            if self.cam[i] is None:
                continue
            k = 1 - (self.T[i] - t) / dur
            if build:
                k = 0.25 + 0.75 * (1 - k)
            self.cam[i][0] += amp * k * self.rng.normal()
            self.cam[i][2] += amp * k * self.rng.normal()
            self.cam[i][5] += roll * k * self.rng.normal()

    # ------------------------------------------------------------------ planes & cards
    def plane(self, name, image, w, h, pos, t0=None, t1=None, track=None, blend="alpha",
              opacity=None, origin=(0.5, 0.5), tint=None, flat=False):
        """flat=True lays the plane on the ground (w across x, h along depth y): floors,
        contact and cast shadows."""
        p = dict(name=name, image=image, w=w, h=h, pos=list(pos), blend=blend, origin=list(origin))
        if flat:
            p["flat"] = True
        if t0 is not None:
            p["visible"] = [[self.fr(t0) + 1, self._end(t1)]]
        if track:
            p["track"] = {k: [float(v) for v in vals] for k, vals in track.items()}
        if opacity is not None:
            p["opacity"] = [float(v) for v in opacity]
        if tint:
            p["tint"] = tint
        self.planes.append(p)
        return p

    def screen_layer(self, name, image, w, h, cx=0.5, cy=0.5, t0=None, t1=None, track=None,
                     blend="alpha", opacity=None):
        s = dict(name=name, image=image, w=w, h=h, cx=cx, cy=cy, blend=blend)
        if t0 is not None:
            s["visible"] = [[self.fr(t0) + 1, self._end(t1)]]
        if track:
            s["track"] = {k: [float(v) for v in vals] for k, vals in track.items()}
        if opacity is not None:
            s["opacity"] = [float(v) for v in opacity]
        self.screen.append(s)

    def card(self, text, t0, t1, cy, key):
        path, hfrac = fxart.gold_card(text, f"card_{key}")
        from PIL import Image
        im = Image.open(path)
        w = im.width / 1080
        h = im.height / 1920
        pop = [float(0.85 + 0.15 * ease_out_back((tt - t0) / 0.25)) for tt in self.T]
        self.screen_layer(f"card_{key}", path, w, h, cy=cy, t0=t0, t1=t1, track={"s": pop})
        self.sfx_at("gold_shimmer", t0, -16)

    def signoff(self, t0, card_text=None, key="signoff"):
        """The channel's closing ritual (~2.2 s, identical in every language): the scene dims
        to indigo, the gold Wonderframe film frame closes in from beyond the edges, a temple
        bell rings, the gold W settles in the frame, then the next-episode card."""
        dim = fxart.flat("indigo_dim", (34, 16, 58, 255))
        self.screen_layer(f"{key}_dim", dim, 1.02, 1.02, t0=t0,
                          opacity=[float(0.82 * ease((tt - t0) / 0.7)) for tt in self.T])
        fw = 0.72                                          # frame width, fraction of the picture
        self.screen_layer(f"{key}_frame", fxart.signoff_frame(), fw, fw * 1080 / 1920, cy=0.46, t0=t0,
                          track={"s": [float(3.2 - 2.2 * ease((tt - t0) / 0.75)) for tt in self.T]},
                          opacity=[float(min(1, max(0, (tt - t0) / 0.25))) for tt in self.T])
        tw = t0 + 0.65
        self.screen_layer(f"{key}_w", fxart.signoff_mark(), fw * 0.8, fw * 0.8 * 1080 / 1920, cy=0.46, t0=tw,
                          track={"s": [float(0.6 + 0.4 * ease_out_back((tt - tw) / 0.35)) for tt in self.T]})
        self.sfx_at("temple_bell", tw, -12)
        if card_text:
            self.card(card_text, t0 + 1.1, self.dur, 0.72, f"{key}_card")

    def flash(self, t, hold=0.08, fade=0.45, name="flash"):
        img = fxart.flat("white")
        op = [float(1.0 if t <= tt < t + hold else max(0.0, 1 - (tt - t - hold) / fade)
                    if tt >= t + hold else 0.0) for tt in self.T]
        self.screen_layer(name, img, 1.02, 1.02, t0=t, t1=t + hold + fade, opacity=op)

    # ------------------------------------------------------------------ action kit
    # Limited animation (docs/ANIMATION_PIPELINE.md §5 "Action scenes"): key poses swapped on
    # cuts, sold by flash, streaks, speed lines, shake and impacts. Proven on
    # work/ai_test/arrow_shot (2026-12-17).

    def pose(self, name, image, x, height, t0, t1, y=0.0, z=0.0, mirror=False, figure_px=None):
        """A key-pose drawing of a frozen design (cut-out PNG), shown in [t0, t1) as one flat
        plane, feet on z. height = world height of the figure; figure_px = (top, bottom) image
        rows of the figure (default: the alpha bounding box). Returns a function mapping image
        pixels (px, py) to world (x, z), to aim streaks and glows at a bow tip or a fist."""
        from PIL import Image
        im = Image.open(image)
        W, H = im.size
        top, bot = figure_px or (lambda b: (b[1], b[3]))(im.getchannel("A").getbbox())
        k = height / (bot - top)
        sx = -1 if mirror else 1
        self.plane(name, image, sx * W * k, H * k, (x, y, z), t0=t0, t1=t1,
                   origin=(0.5, (H - bot) / H))
        return lambda px, py: (x + sx * (px / W - 0.5) * W * k, z + (bot - py) * k)

    def gather(self, name, pos, t0, t1, size=1.0, color=None):
        """Energy gathering at a point (an arrowhead, a palm): glow and turning rays grow
        through [t0, t1) with a flicker, then die in 3 frames."""
        glow = fxart.radial_glow(*(("glow_" + "_".join(f"{c:.2f}" for c in color), color) if color else ()))
        ry = fxart.rays()
        g = np.array([ease((tt - t0) / (t1 - t0)) if tt < t1 else max(0.0, 1 - (tt - t1) * self.fps / 3)
                      for tt in self.T], float)
        fl = 0.85 + 0.15 * np.sin(np.arange(self.n) * 1.9)
        sz = 0.15 + 0.85 * g
        x, y, z = pos
        self.plane(f"{name}_glow", glow, 1.5 * size, 1.5 * size, (x, y - 0.02, z), t0=t0, t1=t1 + 0.2,
                   blend="add", track={"s": sz}, opacity=g * fl)
        self.plane(f"{name}_rays", ry, 1.4 * size, 1.4 * size, (x, y - 0.03, z), t0=t0, t1=t1 + 0.2,
                   blend="add", track={"s": sz * 1.2, "rot": np.arange(self.n) * 6.0},
                   opacity=0.8 * g * fl)

    def streak(self, name, start, t, y=-0.04, travel=5.0, dur=0.25, length=3.0, thick=0.22,
               left=False):
        """A light streak leaving `start` (x, z) and travelling `travel` units sideways in
        dur seconds (a released arrow, a thrown weapon)."""
        x0, z = start
        sg = -1 if left else 1
        k = np.clip((self.T - t) / dur, 0, 1)
        self.plane(name, fxart.light_streak(), sg * length, thick, (x0, y, z), t0=t, t1=t + dur,
                   blend="add", origin=(1.0, 0.5),
                   track={"x": x0 + sg * (0.2 + travel * k), "s": 0.25 + 0.75 * k})

    def speed_lines(self, name, t0, t1, opacity=0.6):
        jit = [0.5 + ((i * 0.37) % 1 - 0.5) * 0.02 for i in range(self.n)]
        self.screen_layer(name, fxart.speed_lines(), 1.25, 1.25, t0=t0, t1=t1, blend="add",
                          track={"cx": jit}, opacity=[opacity] * self.n)

    def projectile(self, name, p0, p1, t0, t1, length=0.62, image=None, trail=True, glow=True):
        """Something flying from p0 to p1 (x, y, z) in [t0, t1): by default an arrow, with a
        trailing streak and a glow at its head. Pair it with a tracking camera."""
        img = image or fxart.arrow()
        k = np.clip((self.T - t0) / (t1 - t0), 0, 1)
        xs, ys, zs = [a + (b - a) * k for a, b in zip(p0, p1)]
        left = p1[0] < p0[0]
        sg = -1 if left else 1
        self.plane(name, img, sg * length, length / 16, p0, t0=t0, t1=t1, origin=(1.0, 0.5),
                   track={"x": xs, "y": ys, "z": zs})
        if trail:
            self.plane(f"{name}_trail", fxart.light_streak(), sg * length * 3.5, length * 0.68, p0,
                       t0=t0, t1=t1, blend="add", origin=(1.0, 0.5),
                       track={"x": xs - sg * length * 0.8, "y": ys + 0.01, "z": zs})
        if glow:
            self.plane(f"{name}_glow", fxart.radial_glow(), length * 1.45, length * 1.45, p0,
                       t0=t0, t1=t1, blend="add", track={"x": xs, "y": ys - 0.02, "z": zs},
                       opacity=0.9 + 0.1 * np.sin(np.arange(self.n) * 2.3))

    def impact(self, name, pos, t, size=1.0, debris=26, sound=True):
        """A hit at pos (x, y, z): light burst, turning rays, shock ring, dust cloud and a
        spray of debris on arcs. Keep hits on distant things (rock, ground, sky), never a
        body. Add self.flash(t) and self.shake(t, ...) beside it."""
        x, y, z = pos
        ki = np.clip(self.T - t, 0, None)
        on = self.T >= t
        bs = np.where(on, 0.3 + 6.0 * (1 - np.exp(-ki * 9)), 0.01) * size
        self.plane(f"{name}_burst", fxart.radial_glow(), 1, 1, (x, y - 0.5, z), t0=t, blend="add",
                   track={"s": bs}, opacity=np.where(on, np.clip(1 - ki * 0.55, 0, 1), 0))
        self.plane(f"{name}_rays", fxart.rays(), 1, 1, (x, y - 0.45, z), t0=t, blend="add",
                   track={"s": bs * 1.6, "rot": np.arange(self.n) * 2.0},
                   opacity=np.where(on, np.clip(0.9 - ki * 0.7, 0, 1), 0))
        ring = np.where(on, 0.5 + 9.0 * ki, 0.01) * size
        self.plane(f"{name}_ring", fxart.shock_ring(), 1, 0.35, (x, y - 0.4, z), t0=t, blend="add",
                   track={"s": ring}, opacity=np.where(on, np.clip(1 - ki * 1.6, 0, 1), 0))
        ds = np.where(on, 0.2 + 3.5 * (1 - np.exp(-ki * 2.2)), 0.01) * size
        self.plane(f"{name}_dust", fxart.dust_puff(), 1.6, 1, (x, y - 0.6, z), t0=t,
                   origin=(0.5, 0.1), track={"s": ds},
                   opacity=np.where(on, np.clip(ki * 3, 0, 1) * np.clip(1 - np.maximum(0, ki - 1.5) * 0.4, 0, 1), 0))
        chips = fxart.debris()
        for i in range(debris):
            a = self.rng.uniform(math.radians(20), math.radians(160))
            v = self.rng.uniform(2.5, 6.0) * size
            vx, vz = math.cos(a) * v, math.sin(a) * v
            self.plane(f"{name}_chip{i}", chips[i % len(chips)], 0.11 * size, 0.11 * size,
                       (x, y - 0.7, z), t0=t, t1=t + 1.2,
                       track={"x": x + vx * ki, "z": z + vz * ki - 4.9 * ki ** 2,
                              "rot": ki * self.rng.uniform(200, 500)})
        if sound:
            self.sfx_at("impact_heavy", t, -4)
            self.sfx_at("stone_crack", t, -9)

    def embers(self, name, n=90, box=((-3, 4), (-1.5, 6), (-0.5, 4.5)), rise=(0.15, 0.4),
               wind=0.0, size=0.07, t0=None):
        """Embers drifting up through the scene, scattered in a world box. wind = x drift in
        units/s: match it to what the banners and dust in the shot show."""
        img = fxart.ember()
        for i in range(n):
            x, y, z = (self.rng.uniform(*r) for r in box)
            v = self.rng.uniform(*rise)
            w = wind * self.rng.uniform(0.7, 1.3)
            self.plane(f"{name}{i}", img, size, size, (x, y, z), blend="add", t0=t0,
                       track={"z": z + v * self.T, "x": x + w * self.T})

    def sfx_at(self, name, t, gain_db=-8):
        self.sfx.append((self.w0 + t, name, gain_db))

    # ------------------------------------------------------------------ finalize
    def _speech(self):
        for l in self.lines:
            cid = l["speaker"]
            if cid not in self.chars:
                continue
            c = self.chars[cid]
            head = c["bones"]["head"]["rot"]
            for i, t in enumerate(self.T):
                k = int((t - l["s"]) * self.fps)
                if 0 <= k < len(l["env"]):
                    e = l["env"][k]
                    head[i] += -3.5 * e + 1.8 * e * math.sin(2 * math.pi * 1.4 * t)
            for s, e, v in l["cues"]:
                if v != "X":
                    self.overlay(cid, f"mouth_{v}", l["s"] + s, max(l["s"] + e, l["s"] + s + 1 / self.fps))

    def _captions(self, cy=0.74):
        ci = 0
        lang = self.tl.get("lang")
        for l in self.lines:
            k_line = int(l["id"].rsplit("_", 1)[1])
            spec_line = (self.spec.get("lines") or [{}] * (k_line + 1))[k_line]
            marks = media.highlight_marks(l["text"], (spec_line.get("highlight") or {}).get(lang))
            pos = 0
            for k, chunk in enumerate(l["chunks"]):
                n = len(chunk.split())
                p = os.path.join(self.out, f"cap_{ci:02d}.png")
                hfrac = media.render_caption(chunk, p, marks=marks[pos:pos + n])
                pos += n
                a = l["bounds"][k]
                b = l["bounds"][k + 1] + (0.25 if k == len(l["chunks"]) - 1 else 0)
                self.screen_layer(f"cap_{ci:02d}", p, 1.0, hfrac, cy=cy, t0=a, t1=min(b, self.dur))
                self.caption_events.append((self.w0 + a, self.w0 + min(b, self.dur), chunk))
                ci += 1

    def finalize(self, percent=100, only=None, captions=True, caption_cy=0.74):
        self._speech()
        if captions:
            self._captions(caption_cy)
        sh_img, vg_img = media.fx_art()
        self.screen.insert(0, {"name": "vignette", "image": vg_img, "w": 1.0, "h": 1.0})
        last = None
        for i in range(self.n):                       # any gap holds the previous framing
            if self.cam[i] is None:
                self.cam[i] = last or [0, -4, 1.2, LENS, 0, 0]
            last = self.cam[i]
        chars = []
        for cid, c in self.chars.items():
            ch = {"id": cid, "rig_dir": c["dir"], "x": c["x"], "y": c["y"], "z": c["z"],
                  "mirror": c["mirror"], "bones": c["bones"], "overlays": c["overlays"],
                  "track": c["track"] or None}
            if c["tint"]:
                ch["tint"] = c["tint"]
            elif c.get("shadow", True):
                ch["shadow"] = {"image": sh_img, "w": 0.55 if c["h"] > 1.5 else 0.7}
            chars.append(ch)
        sj = {"fps": self.fps, "size": self.tl["size"], "frames": self.n, "percent": percent,
              "samples": 16, "out": os.path.join(self.out, "frames", "f_"),
              "tint": self.tint, "background": self.bg, "planes": self.planes,
              "characters": chars, "camera": [[round(v, 5) for v in r] for r in self.cam],
              "screen": self.screen}
        if only:
            sj["only_frames"] = only
        return sj
