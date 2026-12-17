"""Small media helpers shared by the animation stages: tempo-matched line audio, Rhubarb
visemes, loudness envelopes, phrase pauses, captions, and procedural FX art/sound.

Captions reuse make_short.pick_font (per-script bold faces + libraqm shaping), so Indic
text is shaped exactly as in the cutter. Sounds made here are synthesised from scratch:
no third-party samples, nothing to license.
"""
import importlib.util
import json
import math
import os
import subprocess

import numpy as np
import wave
from PIL import Image, ImageDraw, ImageFilter, ImageFont

from .story import BASE_DIR

RHUBARB = os.path.join(BASE_DIR, "tools", "rhubarb-src", "build", "rhubarb", "rhubarb")
SR = 48000
FX_DIR = os.path.join(BASE_DIR, "assets", "fx")


def read_wav(path):
    """16-bit PCM wav → (float mono array, rate). Line audio is always made by tempo_line."""
    with wave.open(path) as w:
        assert w.getsampwidth() == 2, path
        a = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float64) / 32768
        return a.reshape(-1, w.getnchannels()).mean(axis=1), w.getframerate()


def write_wav(path, a, sr=SR):
    with wave.open(path, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(sr)
        w.writeframes((np.clip(a, -1, 1) * 32767).astype(np.int16).tobytes())


def _make_short():
    spec = importlib.util.spec_from_file_location(
        "make_short", os.path.join(BASE_DIR, "scripts", "make_short.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


# Character voice colour, applied after TTS (cast: {fx: <name>} in the story spec).
# "giant": octave-down layer for chest, low shelf for weight, presence for bite, soft
# saturation for grit, compression for power, a short stone-hall slap for size.
VOICE_FX = {
    # pitch (and formant) shifts on the finished line: Indic-Mio compresses a reference's
    # pitch toward the middle, so speakers are separated here, measured with studio/pitch.py
    "down2": "asetrate={sr}*0.8909,aresample={sr},atempo=1.1225",
    "down3": "asetrate={sr}*0.8409,aresample={sr},atempo=1.1892",
    "down4": "asetrate={sr}*0.7937,aresample={sr},atempo=1.2599",   # Ramayana narrator
    # Rama: two semitones down, then the gentle EQ so the drop doesn't turn bassy
    "down2_soft": ("asetrate={sr}*0.8909,aresample={sr},atempo=1.1225,"
                   "highpass=f=115,lowshelf=f=240:g=-4,equalizer=f=3200:t=q:w=1.2:g=2,"
                   "acompressor=threshold=-22dB:ratio=2:attack=20:release=200"),
    # gentle, unforced voice: trims the chest boom, a little air on top (Vishnu)
    "soft": "highpass=f=115,lowshelf=f=240:g=-4,equalizer=f=3200:t=q:w=1.2:g=2,"
            "acompressor=threshold=-22dB:ratio=2:attack=20:release=200",
    "giant": (
        "asplit=2[dry][s];"
        "[s]asetrate={sr}*0.5,aresample={sr},atempo=2.0,lowpass=f=500,volume=0.62[sub];"
        "[dry][sub]amix=inputs=2:normalize=0,"
        "lowshelf=f=180:g=13,equalizer=f=95:t=q:w=1.2:g=4,"     # weight + chest thump
        "equalizer=f=350:t=q:w=1.0:g=-3,"                       # keep the boost unmuddy
        "equalizer=f=2600:t=q:w=1.2:g=4,equalizer=f=4200:t=q:w=1.0:g=4,"  # consonants still cut through
        "asoftclip=type=tanh:threshold=0.6,"
        "acompressor=threshold=-20dB:ratio=4:attack=12:release=140:makeup=5,"
        "aecho=0.85:0.55:38|74:0.16|0.08,"
        "alimiter=limit=0.95"
    ),
}


def tempo_line(src, dst, tempo, fx=None):
    """Line audio at the timeline's tempo (+ optional voice FX), 48 kHz mono PCM."""
    if fx:
        dst = dst[:-4] + f".{fx}.wav"
    if os.path.exists(dst) and os.path.getmtime(dst) > os.path.getmtime(src) \
            and os.path.getmtime(dst) > os.path.getmtime(__file__):
        return dst
    chain = f"[0:a]atempo={tempo:.4f},aresample={SR},aformat=channel_layouts=mono"
    if fx:
        chain += "," + VOICE_FX[fx].format(sr=SR)
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", src, "-filter_complex", chain,
                    "-ac", "1", "-c:a", "pcm_s16le", dst], check=True)
    return dst


def band_share(wav, lo=60, hi=250):
    """Share of spectral energy between lo and hi Hz (QA for 'more bass')."""
    a, sr = read_wav(wav)
    p = np.abs(np.fft.rfft(a)) ** 2
    f = np.fft.rfftfreq(len(a), 1 / sr)
    return float(p[(f >= lo) & (f < hi)].sum() / p.sum())


def visemes(wav, text=None):
    """Rhubarb mouth cues [(start, end, shape)], cached beside the wav."""
    out = wav[:-4] + ".visemes.json"
    if not (os.path.exists(out) and os.path.getmtime(out) > os.path.getmtime(wav)):
        cmd = [RHUBARB, "-r", "phonetic", "-f", "json", "-q", "-o", out, wav]
        subprocess.run(cmd, check=True, capture_output=True)
    cues = json.load(open(out))["mouthCues"]
    return [(c["start"], c["end"], c["value"]) for c in cues]


def envelope(wav, fps):
    """Per-frame loudness 0..1 (smoothed RMS), for head motion and emphasis."""
    a, sr = read_wav(wav)
    hop = sr / fps
    n = int(math.ceil(len(a) / hop))
    rms = np.array([np.sqrt(np.mean(a[int(i * hop):int((i + 1) * hop)] ** 2) + 1e-12)
                    for i in range(n)])
    rms = np.convolve(rms, np.ones(3) / 3, mode="same")
    return rms / (rms.max() + 1e-9)


def phrase_pause(wav, lo=0.25, hi=0.8):
    """Middle of the longest quiet stretch inside the line (seconds), or None."""
    a, sr = read_wav(wav)
    hop = int(sr * 0.02)
    rms = np.array([np.sqrt(np.mean(a[i:i + hop] ** 2)) for i in range(0, len(a), hop)])
    quiet = rms < rms.max() * 0.06
    best, run, start = (0, None), 0, 0
    n = len(rms)
    for i in range(int(n * lo), int(n * hi)):
        if quiet[i]:
            if run == 0:
                start = i
            run += 1
            if run > best[0]:
                best = (run, start)
        else:
            run = 0
    if best[0] < 4:                                  # < 80 ms: no real pause
        return None
    return (best[1] + best[0] / 2) * 0.02


def caption_chunks(text, max_words=4):
    """Split on punctuation first, then at most max_words per chunk."""
    import re
    parts = [p.strip() for p in re.split(r"(?<=[,.।?!…])\s+", text) if p.strip()]
    chunks = []
    for p in parts:                               # balanced: 5 words → 3 + 2, not 4 + 1
        w = p.split()
        k = math.ceil(len(w) / max_words)
        size = math.ceil(len(w) / k)
        for i in range(0, len(w), size):
            chunks.extend(_fit_width(w[i:i + size]))
    return chunks


def _text_width(text, font_size=84):
    ms = _make_short()
    fp, idx = ms.pick_font(text)
    font = ImageFont.truetype(fp, font_size, index=idx)
    return ImageDraw.Draw(Image.new("RGB", (1, 1))).textlength(text, font=font)


def _fit_width(words, limit=0.9 * 1080):
    """Halve a chunk until each piece fits one caption line (Telugu words run long)."""
    if len(words) < 2 or _text_width(" ".join(words)) <= limit:
        return [" ".join(words)]
    h = math.ceil(len(words) / 2)
    return _fit_width(words[:h], limit) + _fit_width(words[h:], limit)


GOLD = (255, 200, 72, 255)          # the caption key word (storytelling rule 7)
CREAM = (255, 246, 222, 255)


def render_caption(text, path, width=1080, font_size=84, marks=None):
    """marks: one bool per space-separated word; marked words are drawn in gold. Words
    are drawn in runs split only at spaces, so Indic shaping inside a word is untouched."""
    ms = _make_short()
    font_path, idx = ms.pick_font(text)
    font = ImageFont.truetype(font_path, font_size, index=idx)
    while font_size > 56 and ImageDraw.Draw(Image.new("RGB", (1, 1))).textlength(
            text, font=font) > width * 0.92:            # one long word: shrink, never clip
        font_size -= 4
        font = ImageFont.truetype(font_path, font_size, index=idx)
    stroke = max(4, font_size // 12)
    h = int(font_size * 2.2)
    words = text.split()
    marks = list(marks or [False] * len(words))
    if len(marks) != len(words):
        marks = [False] * len(words)
    runs = []
    for w, m in zip(words, marks):
        if runs and runs[-1][1] == m:
            runs[-1][0].append(w)
        else:
            runs.append([[w], m])
    meas = ImageDraw.Draw(Image.new("RGB", (1, 1)))
    gap = meas.textlength(" ", font=font)
    widths = [meas.textlength(" ".join(r[0]), font=font) for r in runs]
    x = (width - (sum(widths) + gap * (len(runs) - 1))) / 2
    im = Image.new("RGBA", (width, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    shadow = Image.new("RGBA", im.size, (0, 0, 0, 0))
    sd = ImageDraw.Draw(shadow)
    for (ws, m), w in zip(runs, widths):
        t = " ".join(ws)
        sd.text((x + 4, h / 2 + 6), t, font=font, anchor="lm", fill=(0, 0, 0, 160),
                stroke_width=stroke, stroke_fill=(0, 0, 0, 160))
        d.text((x, h / 2), t, font=font, anchor="lm", fill=GOLD if m else CREAM,
               stroke_width=stroke, stroke_fill=(30, 12, 6, 255))
        x += w + gap
    out = Image.new("RGBA", im.size, (0, 0, 0, 0))
    out.alpha_composite(shadow.filter(ImageFilter.GaussianBlur(5)))
    out.alpha_composite(im)
    out.save(path)
    return h / 1920


def highlight_marks(text, phrase):
    """One bool per word of `text`: True on the first run of words containing `phrase`."""
    words = text.split()
    pw = (phrase or "").split()
    marks = [False] * len(words)
    for i in range(len(words) - len(pw) + 1 if pw else 0):
        if all(pw[j] in words[i + j] for j in range(len(pw))):
            for j in range(len(pw)):
                marks[i + j] = True
            break
    return marks


def fx_art():
    """Soft contact shadow and vignette, generated once."""
    os.makedirs(FX_DIR, exist_ok=True)
    sh = os.path.join(FX_DIR, "contact_shadow.png")
    if not os.path.exists(sh):
        im = Image.new("L", (512, 96), 0)
        ImageDraw.Draw(im).ellipse([40, 16, 472, 80], fill=150)
        im = im.filter(ImageFilter.GaussianBlur(14))
        rgba = Image.new("RGBA", im.size, (20, 8, 16, 0))
        rgba.putalpha(im)
        rgba.save(sh)
    vg = os.path.join(FX_DIR, "vignette.png")
    if not os.path.exists(vg):
        w, h = 540, 960
        yy, xx = np.mgrid[0:h, 0:w]
        r = np.sqrt(((xx - w / 2) / (w / 2)) ** 2 + ((yy - h * 0.45) / (h / 2)) ** 2)
        a = np.clip((r - 0.65) / 0.75, 0, 1) ** 1.6 * 200
        img = np.zeros((h, w, 4), np.uint8)
        img[..., 0], img[..., 1], img[..., 2] = 14, 4, 12
        img[..., 3] = a.astype(np.uint8)
        Image.fromarray(img, "RGBA").save(vg)
    return sh, vg


# ---- procedural sound -------------------------------------------------------------

def drone(seconds, root=73.42, seed=3):
    """Tanpura-like bed: Sa-Pa-Sa with slow beating partials and a gentle swell."""
    rng = np.random.default_rng(seed)
    t = np.arange(int(seconds * SR)) / SR
    out = np.zeros_like(t)
    for f0, g in [(root, 1.0), (root * 1.5, 0.55), (root * 2, 0.7), (root * 0.5, 0.5)]:
        for h in range(1, 9):
            det = 1 + rng.normal(0, 0.0012)
            amp = g * (0.9 ** h) * (0.75 + 0.25 * np.sin(2 * np.pi * (0.08 + 0.03 * h) * t
                                                          + rng.uniform(0, 6)))
            out += amp * np.sin(2 * np.pi * f0 * h * det * t + rng.uniform(0, 6))
    out *= np.minimum(1, t / 1.5) * np.minimum(1, (seconds - t) / 1.0).clip(0, 1)
    return out / (np.abs(out).max() + 1e-9)


def impact(seconds=2.2, seed=5):
    """Low cinematic hit: pitch-dropping sine thump + filtered noise tail."""
    rng = np.random.default_rng(seed)
    t = np.arange(int(seconds * SR)) / SR
    f = 38 + 70 * np.exp(-t * 9)
    thump = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 2.2)
    noise = rng.normal(0, 1, len(t))
    k = np.exp(-np.arange(400) / 60.0)
    noise = np.convolve(noise, k / k.sum(), mode="same") * np.exp(-t * 4) * 0.35
    out = thump + noise
    return out / (np.abs(out).max() + 1e-9)


def whoosh(seconds=0.5, seed=9):
    rng = np.random.default_rng(seed)
    t = np.arange(int(seconds * SR)) / SR
    n = rng.normal(0, 1, len(t))
    k = np.exp(-np.arange(120) / 20.0)
    n = np.convolve(n, k / k.sum(), mode="same")
    env = np.sin(np.pi * t / seconds) ** 2
    return n * env / (np.abs(n * env).max() + 1e-9)
