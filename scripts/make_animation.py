#!/usr/bin/env python3
"""Render an animated mythology Short from a story spec.

    .venv/bin/python3 scripts/make_animation.py stories/prahlada_narasimha.yaml --lang hi
    ... --analyze              timeline + per-scene plan, render nothing
    ... --scene S09            render one scene only (preview mp4 in its folder)
    ... --percent 50           half-resolution draft
    ... --frames 1,30,60       with --scene: render just these frames (stills)

Output: output/anim_<story>_<lang>.mp4 plus .srt, .title.txt, .description.txt,
.tags.txt and .thumb.jpg sidecars. Upload is separate and private
(scripts/upload_youtube.py), only when asked.
"""
import argparse
import importlib
import json
import os
import shutil
import subprocess
import sys

import numpy as np

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, BASE)

from studio import media, sound                      # noqa: E402
from studio import story as story_mod                # noqa: E402
from studio.director import Scene                    # noqa: E402

BLENDER = "/Applications/Blender.app/Contents/MacOS/Blender"
PY = os.path.join(BASE, ".venv", "bin", "python3")


def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode:
        sys.exit((r.stdout + r.stderr)[-3000:])
    return r.stdout


def windows(tl):
    """Scene i owns [start_i, start_{i+1}); the first starts at 0, the last ends at the end."""
    sc = tl["scenes"]
    out = []
    for i, s in enumerate(sc):
        w0 = 0.0 if i == 0 else s["start"]
        w1 = sc[i + 1]["start"] if i + 1 < len(sc) else tl["duration"]
        out.append((w0, w1))
    return out


def build_scene(st, tl, narration, root, sid, w0, w1, percent, only=None):
    spec = next(s for s in st["scenes"] if s["id"] == sid)
    sc_tl = next(s for s in tl["scenes"] if s["id"] == sid)
    out = os.path.join(root, "scenes", sid)
    os.makedirs(os.path.join(out, "frames"), exist_ok=True)
    sc = Scene(st, tl, narration, spec, sc_tl, w0, w1, root, out)
    recipes = importlib.import_module(f"studio.recipes.{st['id']}").RECIPES
    recipes[sid](sc)
    sj = sc.finalize(percent=percent, only=only, captions=bool(sc.lines))
    path = os.path.join(out, "scene.json")
    json.dump(sj, open(path, "w"))
    return sc, path, out


def render(path, out):
    for f in os.listdir(os.path.join(out, "frames")):
        os.remove(os.path.join(out, "frames", f))
    r = subprocess.run([BLENDER, "-b", "--factory-startup", "--python",
                        os.path.join(BASE, "blender", "build_scene.py"), "--", path],
                       capture_output=True, text=True)
    if r.returncode or "Traceback" in r.stdout + r.stderr:
        sys.exit((r.stdout + r.stderr)[-3000:])


def mix(st, tl, scenes, wins, total, root):
    """Voices + music cues (ducked under speech) + effects, on one 48 kHz bus."""
    SR = media.SR
    n = int(total * SR) + SR
    voice, music, fx = np.zeros(n), np.zeros(n), np.zeros(n)
    for sc in scenes:
        for l in sc.lines:
            a, _ = media.read_wav(l["wav"])
            act = a[np.abs(a) > 0.02 * (np.abs(a).max() + 1e-9)]      # speech, not silence
            a = a * (0.1 / (np.sqrt(np.mean(act ** 2)) + 1e-9))        # every line equally loud
            s = int((sc.w0 + l["s"]) * SR)
            voice[s:s + len(a)] += a[:n - s]
    start = {s["id"]: w for s, w in zip(tl["scenes"], wins)}
    for cue in st.get("music", []):
        a = start[cue["from"]][0]
        b = start[cue["to"]][1]
        legacy = st["id"] == "prahlada_narasimha"
        if legacy and cue["cue"] == "percussion_build_mridanga":   # dies on the pillar strike
            b = start["S08"][0] + 0.55
        if legacy and cue["cue"] == "divine_choir_shankha":        # enters with Narasimha
            s9 = next(x for x in scenes if x.spec["id"] == "S09")
            a = s9.w0 + s9.chunk_time(0, 1)
        sig = sound.MUSIC[cue["cue"]](b - a + 0.8)
        sig = sig * np.minimum(1, np.arange(len(sig)) / (0.25 * SR))
        fade = int(0.8 * SR)
        sig[-fade:] *= np.linspace(1, 0, fade)
        s = int(a * SR)
        music[s:s + len(sig)] += sig[:n - s] * 10 ** (cue["gain_db"] / 20)
    for sc in scenes:
        for t, name, g in sc.sfx:
            sig = sound.SFX[name]() * 10 ** (g / 20)
            s = int(t * SR)
            fx[s:s + len(sig)] += sig[:max(0, n - s)]
    # duck music 6 dB under narration (smoothed voice envelope)
    env = np.abs(voice)
    k = int(0.25 * SR)
    env = np.convolve(env, np.ones(k) / k, mode="same")
    duck = 1 - 0.5 * np.clip(env / (env.max() * 0.15 + 1e-9), 0, 1)
    voice_peak = np.abs(voice).max() + 1e-9
    bus = voice / voice_peak * 0.8 + music * duck * 0.8 * 3 + fx * 0.8
    bus = bus[:int(total * SR)]
    bus = np.tanh(bus * 0.9) / np.tanh(0.9)                # gentle safety clip
    path = os.path.join(root, "final_mix.wav")
    media.write_wav(path, bus / (np.abs(bus).max() + 1e-9) * 0.9)
    return path


def write_sidecars(st, lang, mp4, events):
    base = mp4[:-4]

    def ts(t):
        h, r = divmod(t, 3600)
        m, s = divmod(r, 60)
        return f"{int(h):02d}:{int(m):02d}:{int(s):02d},{int(round((s % 1) * 1000)):03d}"
    with open(base + ".srt", "w", encoding="utf-8") as f:
        for i, (a, b, text) in enumerate(events, 1):
            f.write(f"{i}\n{ts(a)} --> {ts(b)}\n{text}\n\n")
    pub = st["publish"]
    open(base + ".title.txt", "w", encoding="utf-8").write(pub["title"][lang] + "\n")
    notes = {"hi": "ध्यान दें: होलिका की कथा बाद की परंपरा है; यह भागवत और विष्णु पुराण में नहीं है, "
                   "इसलिए इस वीडियो में नहीं दिखाई गई।",
             "kn": "ಗಮನಿಸಿ: ಹೋಲಿಕಾ ಕಥೆ ನಂತರದ ಸಂಪ್ರದಾಯ; ಭಾಗವತ ಮತ್ತು ವಿಷ್ಣು ಪುರಾಣಗಳಲ್ಲಿ ಇಲ್ಲ, "
                   "ಆದ್ದರಿಂದ ಈ ವೀಡಿಯೊದಲ್ಲಿ ತೋರಿಸಿಲ್ಲ."}
    if st["id"] != "prahlada_narasimha":
        notes = {}
    parts = [st["title"][lang], pub.get("summary", {}).get(lang, ""), pub["comment_prompt"][lang],
             pub["description_footer"][lang], notes.get(lang, ""), pub.get("art_note", {}).get(lang, ""),
             pub.get("hashtags") or "#Shorts #" + st["title"]["en"].split()[0]]
    desc = "\n\n".join(x for x in parts if x)
    open(base + ".description.txt", "w", encoding="utf-8").write(desc + "\n")
    open(base + ".tags.txt", "w", encoding="utf-8").write(", ".join(pub["tags"]) + "\n")


def thumbnail(st, lang, frame_png, dest):
    from PIL import Image, ImageDraw, ImageFont
    ms = media._make_short()
    text = st["publish"]["thumbnail_text"][lang]
    im = Image.open(frame_png).convert("RGB")
    fp, idx = ms.pick_font(text)
    size = 118
    font = ImageFont.truetype(fp, size, index=idx)
    d = ImageDraw.Draw(im)
    while d.textlength(text, font=font) > im.width * 0.9 and size > 60:
        size -= 6
        font = ImageFont.truetype(fp, size, index=idx)
    d.text((im.width / 2, im.height * 0.16), text, font=font, anchor="mm",
           fill=(255, 214, 102), stroke_width=max(6, size // 10), stroke_fill=(20, 6, 2))
    im.save(dest, quality=92)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("story")
    ap.add_argument("--lang", required=True)
    ap.add_argument("--analyze", action="store_true")
    ap.add_argument("--scene")
    ap.add_argument("--percent", type=int, default=100)
    ap.add_argument("--frames")
    ap.add_argument("--remix", action="store_true",
                    help="audio/caption-only change: reuse the rendered frames, redo mix + encode")
    args = ap.parse_args()

    st = story_mod.for_lang(story_mod.load(args.story), args.lang)
    root = os.path.join(BASE, "work", "anim", st["id"], args.lang)
    print(run([PY, "-m", "studio.narrate", args.story, "--lang", args.lang]).splitlines()[-1])
    run([PY, "-m", "studio.timeline", args.story, "--lang", args.lang])
    tl = json.load(open(os.path.join(root, "timeline.json")))
    narration = json.load(open(os.path.join(root, "narration.json")))
    wins = windows(tl)
    ids = [s["id"] for s in tl["scenes"]]
    print(f"timeline {tl['duration']:.2f}s, {len(ids)} scenes, tempo {tl['tempo']}")

    todo = [args.scene] if args.scene else ids
    only = [int(x) for x in args.frames.split(",")] if args.frames else None
    scenes = []
    for sid in ids:
        w0, w1 = wins[ids.index(sid)]
        sc, path, out = build_scene(st, tl, narration, root, sid, w0, w1, args.percent,
                                    only if sid in todo else None)
        scenes.append(sc)
        print(f"  {sid}  {w0:6.2f} → {w1:6.2f}  {sc.n:4d} frames  "
              f"{len(sc.chars)} char  {len(sc.planes)} planes  {len(sc.sfx)} sfx")
        if args.analyze or args.remix or sid not in todo:
            continue
        render(path, out)
    if args.analyze:
        return
    if args.scene:
        sc = scenes[ids.index(args.scene)]
        if only:
            print("stills in", os.path.join(sc.out, "frames"))
            return
        wav = mix(st, tl, scenes, wins, tl["duration"], root)
        mp4 = os.path.join(sc.out, f"{args.scene}.mp4")
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-framerate", str(tl["fps"]),
                        "-i", os.path.join(sc.out, "frames", "f_%04d.png"),
                        "-ss", f"{sc.w0:.3f}", "-t", f"{sc.dur:.3f}", "-i", wav,
                        "-c:v", "h264_videotoolbox", "-b:v", "14M", "-pix_fmt", "yuv420p",
                        "-c:a", "aac", "-b:a", "192k", "-shortest", mp4], check=True)
        print(mp4)
        return

    # stitch every scene's frames into one sequence
    allf = os.path.join(root, "final_frames")
    shutil.rmtree(allf, ignore_errors=True)
    os.makedirs(allf)
    k = 0
    for sc in scenes:
        for i in range(1, sc.n + 1):
            k += 1
            os.symlink(os.path.join(sc.out, "frames", f"f_{i:04d}.png"),
                       os.path.join(allf, f"f_{k:05d}.png"))
    wav = mix(st, tl, scenes, wins, tl["duration"], root)
    os.makedirs(os.path.join(BASE, "output"), exist_ok=True)
    mp4 = os.path.join(BASE, "output", f"anim_{st['id']}_{args.lang}.mp4")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-framerate", str(tl["fps"]),
                    "-i", os.path.join(allf, "f_%05d.png"), "-i", wav,
                    "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-ar", "48000",
                    "-c:v", "h264_videotoolbox", "-b:v", "14M", "-pix_fmt", "yuv420p",
                    "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart",
                    mp4], check=True)
    events = [e for sc in scenes for e in sc.caption_events]
    write_sidecars(st, args.lang, mp4, events)
    ts_id = st["publish"].get("thumbnail_scene", "S09")
    s9 = scenes[ids.index(ts_id)] if ts_id in ids else scenes[-1]
    tf = s9.fr(s9.chunk_time(0, 2)) if s9.lines else s9.n // 2
    thumbnail(st, args.lang, os.path.join(s9.out, "frames", f"f_{tf:04d}.png"), mp4[:-4] + ".thumb.jpg")
    print(run(["ffprobe", "-v", "error", "-show_entries", "format=duration,size:stream=width,height",
               "-of", "compact", mp4]))
    print(mp4)


if __name__ == "__main__":
    main()
