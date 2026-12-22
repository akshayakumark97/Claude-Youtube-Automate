"""QA on a FINAL animated Short, run before the user ever sees it.

    .venv/bin/python3 -m studio.qa stories/<id>.yaml --lang hi

Checks the encoded mp4 (not scene stills):
  * size / fps / frame count / duration against the timeline, scene order against the spec
  * every spoken line: present and aligned (correlation of the mix with the line's own
    processed wav), loudness within ~2 dB of the others, not masked by music
  * a contact sheet, work/anim/<id>/<lang>/qa_sheet.jpg, for Claude to look at: the middle
    frame of every line, four mouth crops per speaking character, and each scene's first
    and last frame (catches broken rigs, torn props, wrong shots)
Exit code 1 if any automatic check fails. Claude cannot watch or listen, so this sheet plus
these numbers ARE the "play-through" (memory: feedback-animation-qa-before-showing).
"""
import argparse
import glob
import json
import os
import subprocess
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

from . import story as story_mod

SR = 8000


def pcm(path, ss=None, t=None):
    cmd = ["ffmpeg", "-v", "error"] + (["-ss", f"{ss:.3f}", "-t", f"{t:.3f}"] if ss is not None else [])
    cmd += ["-i", path, "-ac", "1", "-ar", str(SR), "-f", "s16le", "-"]
    return np.frombuffer(subprocess.run(cmd, capture_output=True).stdout, np.int16).astype(float)


def frame(mp4, t, tmp):
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{max(t, 0):.3f}", "-i", mp4,
                    "-frames:v", "1", tmp], check=True)
    return Image.open(tmp).convert("RGB")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("story")
    ap.add_argument("--lang", required=True)
    a = ap.parse_args()
    st = story_mod.for_lang(story_mod.load(a.story), a.lang)
    root = os.path.join(story_mod.BASE_DIR, "work", "anim", st["id"], a.lang)
    mp4 = os.path.join(story_mod.BASE_DIR, "output", f"anim_{st['id']}_{a.lang}.mp4")
    tl = json.load(open(os.path.join(root, "timeline.json")))
    fails = []

    pj = json.loads(subprocess.run(
        ["ffprobe", "-v", "error", "-count_frames", "-select_streams", "v:0", "-show_entries",
         "stream=nb_read_frames,width,height,r_frame_rate:format=duration", "-of", "json", mp4],
        capture_output=True, text=True).stdout)
    v, dur = pj["streams"][0], float(pj["format"]["duration"])
    print(f"video {v['width']}x{v['height']} {v['r_frame_rate']} fps, {v['nb_read_frames']} frames, "
          f"{dur:.2f}s (timeline {tl['duration']:.2f}s)")
    if [v["width"], v["height"]] != list(tl["size"]):
        fails.append("frame size")
    if abs(dur - tl["duration"]) > 0.5:
        fails.append("duration")
    if [s["id"] for s in tl["scenes"]] != [s["id"] for s in st["scenes"]]:
        fails.append("scene order")

    lines = [(s["id"], l) for s in tl["scenes"] for l in s["lines"]]
    levels = []
    for sid, l in lines:
        cands = sorted(glob.glob(os.path.join(root, "scenes", sid, "lines", l["id"] + "*.wav")))
        ref = pcm(cands[-1])
        mix = pcm(mp4, l["start"], len(ref) / SR)
        n = min(len(ref), len(mix))
        r = float(np.dot(mix[:n], ref[:n]) / np.sqrt(np.dot(mix[:n], mix[:n]) * np.dot(ref[:n], ref[:n]) + 1e-9))
        db = 20 * np.log10(np.sqrt(np.mean((mix[:n] / 32768) ** 2)) + 1e-9)
        levels.append(db)
        ok = r >= 0.75
        if not ok:
            fails.append(f"{l['id']} voice weak/masked/misaligned (corr {r:.2f})")
        print(f"  {l['id']:6s} {l['speaker']:14s} {l['start']:6.2f}-{l['end']:6.2f}  "
              f"{db:6.1f} dB  corr {r:.2f}  {'OK' if ok else 'FAIL'}")
    spread = max(levels) - min(levels) if levels else 0
    print(f"line loudness spread {spread:.1f} dB")
    if spread > 3.0:
        fails.append(f"line loudness spread {spread:.1f} dB")

    # contact sheet
    tmp = os.path.join(root, "_qa_frame.png")
    font = ImageFont.truetype("/System/Library/Fonts/Supplemental/Arial Bold.ttf", 15)
    tiles = []
    for sc in tl["scenes"]:
        tiles.append((f"{sc['id']} start", frame(mp4, sc["start"] + 0.05, tmp)))
        tiles.append((f"{sc['id']} end", frame(mp4, sc["end"] - 0.05, tmp)))
    for sid, l in lines:
        tiles.append((f"{l['id']} {l['speaker']}", frame(mp4, (l["start"] + l["end"]) / 2, tmp)))
    for sid, l in lines:
        if l["speaker"] == "narrator":
            continue
        for k in (0.2, 0.4, 0.6, 0.8):
            im = frame(mp4, l["start"] + k * (l["end"] - l["start"]), tmp)
            W, H = im.size
            tiles.append((f"{l['speaker']} mouth {k}", im.crop((int(W * .25), int(H * .3), int(W * .75), int(H * .72)))))
    cols, tw, th = 12, 150, 267
    rows = (len(tiles) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * (tw + 2), rows * (th + 20)), (20, 20, 20))
    d = ImageDraw.Draw(sheet)
    for i, (label, im) in enumerate(tiles):
        x, y = (i % cols) * (tw + 2), (i // cols) * (th + 20)
        sheet.paste(im.resize((tw, th)), (x, y + 18))
        d.text((x + 2, y + 1), label[:20], fill=(255, 214, 102), font=font)
    out = os.path.join(root, "qa_sheet.jpg")
    sheet.save(out, quality=82)
    os.remove(tmp)
    print("contact sheet:", out)
    print("FAILED: " + "; ".join(fails) if fails else "automatic checks: all passed (now look at the sheet)")
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
