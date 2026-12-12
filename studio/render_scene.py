"""Stages 4–9 for one scene: lip-sync → direction → captions → sound → Blender → encode.

    .venv/bin/python3 -m studio.render_scene stories/prahlada_narasimha.yaml --lang hi --scene S07

Output: work/anim/<story>/<lang>/scenes/<scene>/<scene>.mp4 (+ scene.json, frames/).

Direction rules (docs/ANIMATION_PIPELINE.md §5), all derived, none hand-keyed:
  * each line opens on a close-up of its speaker;
  * a gesture (pose: point/strike) lands on the speaker's phrase pause and cuts to the
    scene's main shot, with an impact hit and a short camera shake;
  * every shot carries a slow push-in; nobody is ever fully still (breath, sway, blinks);
  * the speaker's mouth follows Rhubarb visemes; head motion follows voice loudness.
"""
import argparse
import json
import math
import os
import subprocess

import numpy as np

from . import media
from . import story as story_mod

BLENDER = "/Applications/Blender.app/Contents/MacOS/Blender"
BASE = story_mod.BASE_DIR
VFOV_TAN = 18 / 40            # half-height / distance for the 40 mm, 36 mm-high sensor
LENS = 40


def ease(x):
    x = min(max(x, 0.0), 1.0)
    return x * x * (3 - 2 * x)


def ease_out_back(x, s=1.6):
    x = min(max(x, 0.0), 1.0) - 1
    return 1 + (s + 1) * x ** 3 + s * x ** 2


def rig_of(cid):
    d = os.path.join(BASE, "assets", "characters", cid)
    v = max(int(n[1:]) for n in os.listdir(d) if n[1:].isdigit())
    d = os.path.join(d, f"v{v}")
    return d, json.load(open(os.path.join(d, "rig.json")))


class Cast:
    def __init__(self, stage):
        self.c = {}
        for cid, pos in stage.items():
            d, rig = rig_of(cid)
            W, H = rig["size"]
            k = rig["height"] / H
            ry = rig["bones"]["root"]["head"][1]
            hb = rig["bones"]["head"]
            head_z = (ry - (hb["head"][1] + hb["tail"][1]) / 2) * k
            self.c[cid] = dict(dir=d, rig=rig, x=pos["x"], y=pos.get("y", 0.0),
                               h=rig["height"], w=W * k, head_z=head_z)

    def close_up(self, cid, push):
        c = self.c[cid]
        vh = 0.62 * c["h"]
        d = vh / 2 / VFOV_TAN * (1.06 - 0.08 * push)
        z = c["head_z"] - 0.12 * vh
        return (c["x"], c["y"] - d, z, LENS, 0.0, 0.0)

    def two_shot(self, push, low=True):
        xs = [v["x"] for v in self.c.values()]
        x0 = min(v["x"] - v["w"] * 0.45 for v in self.c.values())
        x1 = max(v["x"] + v["w"] * 0.45 for v in self.c.values())
        top = max(v["h"] for v in self.c.values())
        yc = np.mean([v["y"] for v in self.c.values()])
        vh = max(top * 1.18, (x1 - x0) * 16 / 9 * 1.12)
        d = vh / 2 / VFOV_TAN * (1.08 - 0.1 * push)
        cz = top * (0.3 if low else 0.5)
        zc = top * 0.55
        tilt = math.degrees(math.atan((zc - cz) / d))
        return ((x0 + x1) / 2, yc - d, cz, LENS, tilt, 0.0)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("story")
    ap.add_argument("--lang", required=True)
    ap.add_argument("--scene", required=True)
    ap.add_argument("--percent", type=int, default=100)
    ap.add_argument("--frames", help="comma list: render only these frames (preview)")
    args = ap.parse_args()

    st = story_mod.load(args.story)
    root = os.path.join(BASE, "work", "anim", st["id"], args.lang)
    tl = json.load(open(os.path.join(root, "timeline.json")))
    narration = json.load(open(os.path.join(root, "narration.json")))
    spec = next(s for s in st["scenes"] if s["id"] == args.scene)
    sc = next(s for s in tl["scenes"] if s["id"] == args.scene)
    fps = tl["fps"]
    out = os.path.join(root, "scenes", args.scene)
    os.makedirs(os.path.join(out, "frames"), exist_ok=True)
    os.makedirs(os.path.join(out, "lines"), exist_ok=True)

    t0 = sc["start"]
    tail = 0.35
    dur = sc["end"] - t0 + tail
    n = int(math.ceil(dur * fps))
    T = np.arange(n) / fps                                  # scene-local time per frame
    cast = Cast(spec["stage"])
    rng = np.random.default_rng(7)

    # ---- lines: tempo audio, visemes, loudness, pauses
    lines = []
    for ln in sc["lines"]:
        src = os.path.join(root, "lines", ln["id"] + ".wav")
        fx = (st["cast"].get(ln["speaker"]) or {}).get("fx")
        wav = media.tempo_line(src, os.path.join(out, "lines", ln["id"] + ".wav"),
                               tl["tempo"], fx)
        lines.append(dict(ln, wav=wav, s=ln["start"] - t0, e=ln["end"] - t0,
                          cues=media.visemes(wav), env=media.envelope(wav, fps),
                          pause=media.phrase_pause(wav),
                          text=narration[ln["id"]]["text"]))

    # ---- gestures
    gestures = []
    for act in spec.get("action", []):
        for cid, a in act.items():
            if a.get("pose") in ("point", "strike_fist"):
                own = [l for l in lines if l["speaker"] == cid]
                if own:
                    l = own[0]
                    t = l["s"] + (l["pause"] if l["pause"] else 0.45 * (l["e"] - l["s"]))
                else:
                    t = 0.4 * dur
                gestures.append((cid, a["pose"], t))

    # ---- shots
    main_type = (spec.get("shot") or {}).get("type", "two_shot")
    cuts = []                                              # (time, kind, subject)
    if lines:
        cuts.append((0.0, "close_up", lines[0]["speaker"]))
    else:
        cuts.append((0.0, main_type, None))
    for cid, pose, t in gestures:
        cuts.append((t - 0.25, main_type, None))   # show the anticipation + swing
    for l in lines[1:]:
        cuts.append((max(0.0, l["s"] - 0.15), "close_up", l["speaker"]))
    cuts.sort()
    merged = []
    for c in cuts:                                         # no shot under 0.8 s
        if merged and c[0] - merged[-1][0] < 0.8:
            merged[-1] = (merged[-1][0], c[1], c[2])
        else:
            merged.append(c)
    cuts = merged
    print("shots:", [(round(t, 2), k, s) for t, k, s in cuts])

    camera = []
    for i, t in enumerate(T):
        j = max(k for k in range(len(cuts)) if cuts[k][0] <= t)
        cs = cuts[j][0]
        ce = cuts[j + 1][0] if j + 1 < len(cuts) else dur
        push = ease((t - cs) / max(ce - cs, 1e-3))
        kind, subj = cuts[j][1], cuts[j][2]
        cam = list(cast.close_up(subj, push) if kind == "close_up"
                   else cast.two_shot(push, low="low" in kind))
        for cid, pose, gt in gestures:                     # shake on the gesture
            if 0 <= t - gt < 0.5:
                a = 0.012 * (1 - (t - gt) / 0.5) * cast.c[cid]["h"]
                cam[0] += a * rng.normal()
                cam[2] += a * rng.normal()
                cam[5] += 0.6 * (1 - (t - gt) / 0.5) * rng.normal()
        camera.append(cam)

    # ---- characters
    chars = []
    sh_img, vg_img = media.fx_art()
    for cid, c in cast.c.items():
        ph = rng.uniform(0, 6)
        bones = {}
        breath = [[1.0, 1 + 0.007 * math.sin(2 * math.pi * t / 3.4 + ph)] for t in T]
        bones["torso"] = {"scale": breath}
        head = np.array([1.2 * math.sin(2 * math.pi * t / 4.3 + ph) for t in T])
        mouth = {}
        for l in lines:
            if l["speaker"] != cid:
                continue
            for i, t in enumerate(T):
                k = int((t - l["s"]) * fps)
                if 0 <= k < len(l["env"]):
                    e = l["env"][k]
                    head[i] += -3.5 * e + 1.8 * e * math.sin(2 * math.pi * 1.4 * t)
            for s, e, v in l["cues"]:
                if v == "X":
                    continue
                a, b = int(round((l["s"] + s) * fps)) + 1, int(round((l["s"] + e) * fps)) + 1
                mouth.setdefault(f"mouth_{v}", []).append([a, max(b, a + 1)])
        bones["head"] = {"rot": head.round(3).tolist()}
        for gcid, pose, gt in gestures:
            if gcid != cid or "arm_l" not in c["rig"]["bones"]:
                continue
            arm, fore, lean = [], [], []
            for t in T:
                x = (t - gt + 0.12) / 0.34
                anti = -6 * math.sin(math.pi * min(max((t - gt + 0.22) / 0.12, 0), 1))
                arm.append(round(anti + 72 * ease_out_back(x), 3))
                fore.append(round(18 * ease_out_back((t - gt + 0.05) / 0.34), 3))
                lean.append(round(-2.5 * ease(x), 3))
            bones["arm_l"] = {"rot": arm}
            bones["fore_l"] = {"rot": fore}
            bones["torso"]["rot"] = lean
        # blinks: every 2.2–4.5 s, 3 frames
        blinks, t = [], rng.uniform(0.4, 1.6)
        while t < dur:
            f = int(t * fps) + 1
            blinks.append([f, f + 3])
            t += rng.uniform(2.2, 4.5)
        ov = dict(mouth, blink=blinks)
        for o in c["rig"]["overlays"]:
            if o["name"].startswith("front_"):
                ov[o["name"]] = [[1, n + 1]]
        chars.append({"id": cid, "rig_dir": c["dir"], "x": c["x"], "y": c["y"],
                      "bones": bones, "overlays": ov,
                      "shadow": {"image": sh_img, "w": 0.55 if c["h"] > 1.5 else 0.7}})

    # ---- captions (script text, never Whisper's), timed by character count
    screen = [{"name": "vignette", "image": vg_img, "w": 1.0, "h": 1.0}]
    ci = 0
    for l in lines:
        chunks = media.caption_chunks(l["text"])
        weights = np.array([len(c) for c in chunks], float)
        bounds = l["s"] + np.concatenate([[0], np.cumsum(weights) / weights.sum()]) * (l["e"] - l["s"])
        for k, chunk in enumerate(chunks):
            p = os.path.join(out, f"cap_{ci:02d}.png")
            hfrac = media.render_caption(chunk, p)
            a = int(bounds[k] * fps) + 1
            b = int((bounds[k + 1] + (0.25 if k == len(chunks) - 1 else 0)) * fps) + 1
            screen.append({"name": f"cap_{ci:02d}", "image": p, "w": 1.0, "h": hfrac,
                           "cy": 0.74, "visible": [[a, b]]})
            ci += 1

    bg_dir = os.path.join(BASE, "assets", "backgrounds", spec["location"], "v1")
    bg = os.path.join(bg_dir, "bg_hd.png") if os.path.exists(os.path.join(bg_dir, "bg_hd.png")) \
        else os.path.join(bg_dir, "bg.png")
    scene_json = {
        "fps": fps, "size": tl["size"], "frames": n, "percent": args.percent,
        "samples": 16, "out": os.path.join(out, "frames", "f_"),
        "tint": {"dusk": [1.0, 0.9, 0.86]}.get(spec.get("grade"), [1, 1, 1]),
        "background": {"image": bg, "width": 7.43, "height": 13.0, "x": 0.3, "y": 6, "z": 2.6},
        "characters": chars, "camera": [[round(v, 5) for v in c] for c in camera],
        "screen": screen,
    }
    if args.frames:
        scene_json["only_frames"] = [int(x) for x in args.frames.split(",")]
    sj = os.path.join(out, "scene.json")
    json.dump(scene_json, open(sj, "w"))

    # ---- sound: voice + drone bed + gesture hit
    mix = np.zeros(int(dur * media.SR) + media.SR)
    for l in lines:
        a, _ = media.read_wav(l["wav"])
        s = int(l["s"] * media.SR)
        mix[s:s + len(a)] += a
    bed = media.drone(dur) * 10 ** (-27 / 20)
    mix[:len(bed)] += bed
    for cid, pose, gt in gestures:
        hit = media.impact() * 10 ** (-9 / 20)
        s = int(max(gt - 0.02, 0) * media.SR)
        seg = mix[s:s + len(hit)]
        seg += hit[:len(seg)]
        w = media.whoosh() * 10 ** (-20 / 20)
        s2 = int(max(gt - 0.45, 0) * media.SR)
        mix[s2:s2 + len(w)] += w[:len(mix[s2:s2 + len(w)])]
    mix = mix[:int(dur * media.SR)]
    mix = mix / max(1e-9, np.abs(mix).max()) * 0.8
    wav = os.path.join(out, "mix.wav")
    media.write_wav(wav, mix)

    # ---- render + encode
    r = subprocess.run([BLENDER, "-b", "--factory-startup", "--python",
                        os.path.join(BASE, "blender", "build_scene.py"), "--", sj],
                       capture_output=True, text=True)
    if r.returncode or "Traceback" in r.stdout + r.stderr:
        raise SystemExit((r.stdout + r.stderr)[-3000:])
    if args.frames:
        print("preview frames in", os.path.join(out, "frames"))
        return
    mp4 = os.path.join(out, f"{args.scene}.mp4")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-framerate", str(fps),
                    "-i", os.path.join(out, "frames", "f_%04d.png"), "-i", wav,
                    "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-ar", "48000",
                    "-c:v", "h264_videotoolbox", "-b:v", "14M", "-pix_fmt", "yuv420p",
                    "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart",
                    mp4], check=True)
    print(f"{mp4}  ({n} frames, {dur:.2f}s)")


if __name__ == "__main__":
    main()
