"""Procedural score and sound effects for the animated Shorts (synthesised: no samples,
nothing to license). 48 kHz mono float arrays, peak-normalised to 1.0.

Music cues are named in the story spec (`music:`); effects by `sfx:` names. These are
honest placeholders in sound quality: a licensed library (e.g. YouTube Audio Library,
free for YouTube use) can replace any cue later without touching the pipeline.
"""
import numpy as np

from .media import SR, drone, impact, whoosh

SA = 146.83                      # D3: the drone's Sa; all cues share it so they blend


def _t(sec):
    return np.arange(int(sec * SR)) / SR


def _norm(x):
    return x / (np.abs(x).max() + 1e-9)


def _env(n, a, r):
    e = np.ones(n)
    ai, ri = int(a * SR), int(r * SR)
    if ai:
        e[:ai] = np.linspace(0, 1, ai)
    if ri:
        e[-ri:] *= np.linspace(1, 0, ri)
    return e


def _lowpass(x, k):
    kern = np.exp(-np.arange(k * 6) / k)
    return np.convolve(x, kern / kern.sum(), mode="same")


def _place(buf, x, at):
    s = int(at * SR)
    if s >= len(buf):
        return
    e = min(len(buf), s + len(x))
    buf[s:e] += x[:e - s]


# ---------------------------------------------------------------- percussion

def mridanga_hit(kind="tha", seed=0):
    rng = np.random.default_rng(seed)
    t = _t(0.6)
    if kind == "dhi":                       # low resonant bass (left head)
        f = 95 * (1 + 0.6 * np.exp(-t * 30))
        x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 6)
    elif kind == "ta":                      # bright ringing right head
        x = sum(np.sin(2 * np.pi * SA * 2 * m * t) * np.exp(-t * (9 + 4 * m)) / m
                for m in (1, 1.5, 2.0, 2.98))
    else:                                   # 'tha' damped slap
        x = rng.normal(0, 1, len(t)) * np.exp(-t * 60) + \
            np.sin(2 * np.pi * 220 * t) * np.exp(-t * 25)
    x[:30] *= np.linspace(0, 1, 30)
    return _norm(x)


def percussion_build(sec, seed=2):
    """Mridanga-like pattern that accelerates and swells towards the end."""
    out = np.zeros(int(sec * SR) + SR)
    t, i = 0.0, 0
    pattern = ["dhi", "tha", "ta", "tha", "dhi", "ta", "tha", "ta"]
    while t < sec:
        prog = t / sec
        step = 0.42 - 0.28 * prog                     # 8th notes speeding up
        g = 0.35 + 0.65 * prog
        _place(out, mridanga_hit(pattern[i % 8], seed + i) * g, t)
        t += step
        i += 1
    bed = drone(sec, root=SA / 2) * 0.35
    out[:len(bed)] += bed
    return _norm(out[:int(sec * SR)])


# ---------------------------------------------------------------- tonal cues

def _saw(f, t, partials=14):
    return sum(np.sin(2 * np.pi * f * k * t) / k for k in range(1, partials))


def choir(sec, seed=3):
    """Divine 'aah' pad on Sa-Ga-Pa-Sa' with slow swell (formant-filtered saws)."""
    rng = np.random.default_rng(seed)
    t = _t(sec)
    x = np.zeros_like(t)
    for f in (SA, SA * 5 / 4, SA * 3 / 2, SA * 2):
        for v in range(3):
            det = 1 + rng.normal(0, 0.004)
            vib = 1 + 0.004 * np.sin(2 * np.pi * (4.8 + rng.uniform(-.5, .5)) * t + rng.uniform(0, 6))
            x += _saw(f * det * vib, t, 10)
    # crude formant: emphasise ~700 Hz and ~1100 Hz by band-limiting
    lo = _lowpass(x, 6)
    x = lo - _lowpass(lo, 60) * 0.8
    return _norm(x * _env(len(t), 1.6, 1.2))


def shankha(sec=2.4):
    """Conch blow: breathy brassy tone rising into pitch, slow vibrato."""
    t = _t(sec)
    f = SA * 2 * (1 - 0.06 * np.exp(-t * 3)) * (1 + 0.006 * np.sin(2 * np.pi * 5 * t))
    ph = 2 * np.pi * np.cumsum(f) / SR
    x = sum(np.sin(k * ph) / (k ** 0.9) for k in range(1, 12))
    noise = np.random.default_rng(1).normal(0, 1, len(t))
    x = x + _lowpass(noise, 3) * 0.6
    return _norm(x * _env(len(t), 0.5, 0.8))


def flute(sec, seed=4):
    """Bansuri-like phrase in Bhupali (Sa Re Ga Pa Dha), breathy sine with vibrato."""
    rng = np.random.default_rng(seed)
    scale = [1, 9 / 8, 5 / 4, 3 / 2, 5 / 3, 2]
    phrase = [3, 4, 3, 2, 1, 2, 0, 0]
    out = np.zeros(int(sec * SR) + SR)
    dur = sec / len(phrase)
    for i, deg in enumerate(phrase):
        t = _t(dur * 1.15)
        f = SA * 2 * scale[deg] * (1 + 0.005 * np.sin(2 * np.pi * 5.2 * t))
        ph = 2 * np.pi * np.cumsum(f) / SR
        x = np.sin(ph) + 0.12 * np.sin(2 * ph) + 0.04 * np.sin(3 * ph)
        x += _lowpass(rng.normal(0, 1, len(t)), 2) * 0.08
        _place(out, x * _env(len(t), 0.08, 0.25), i * dur)
    return _norm(out[:int(sec * SR)] * _env(int(sec * SR), 0.3, 0.8))


MUSIC = {
    "dread_drone_tanpura": lambda s: drone(s, root=SA / 2),
    "percussion_build_mridanga": percussion_build,
    "divine_choir_shankha": choir,
    "soft_flute_resolve": flute,
}


# ---------------------------------------------------------------- effects

def bell(sec=3.0):
    t = _t(sec)
    x = sum(np.sin(2 * np.pi * SA * 4 * m * t) * np.exp(-t * (1.2 + m)) / (1 + i)
            for i, m in enumerate((1, 2.0, 2.76, 5.4, 8.9)))
    return _norm(x)


def shimmer(sec=1.4, seed=6):
    rng = np.random.default_rng(seed)
    t = _t(sec)
    x = np.zeros_like(t)
    for _ in range(24):
        on = rng.uniform(0, sec * 0.6)
        f = rng.uniform(2200, 6500)
        x += np.sin(2 * np.pi * f * t) * np.exp(-np.clip(t - on, 0, None) * 9) * (t > on)
    return _norm(x)


def stone_crack(sec=1.2, seed=7):
    rng = np.random.default_rng(seed)
    t = _t(sec)
    x = np.zeros_like(t)
    for k in range(10):
        at = rng.uniform(0, sec * 0.5)
        burst = rng.normal(0, 1, int(0.04 * SR)) * np.exp(-np.arange(int(0.04 * SR)) / 300)
        _place(x, burst * rng.uniform(0.5, 1), at)
    x += _lowpass(rng.normal(0, 1, len(t)), 30) * np.exp(-t * 3) * 3
    return _norm(x)


def fire(sec=3.0, seed=9):
    rng = np.random.default_rng(seed)
    t = _t(sec)
    x = _lowpass(rng.normal(0, 1, len(t)), 12) * 4
    for _ in range(int(sec * 14)):
        _place(x, rng.normal(0, 1, 200) * np.exp(-np.arange(200) / 30) * rng.uniform(.3, 1),
               rng.uniform(0, sec))
    return _norm(x * _env(len(t), 0.3, 0.6))


def trumpet(sec=1.3):
    """Elephant trumpet: nasal sawtooth glide with rough vibrato."""
    t = _t(sec)
    f = 420 + 260 * np.sin(np.pi * np.clip(t / sec, 0, 1)) + 25 * np.sin(2 * np.pi * 23 * t)
    ph = 2 * np.pi * np.cumsum(f) / SR
    x = sum(np.sin(k * ph) / k for k in range(1, 18))
    x = x - _lowpass(x, 40)                       # remove body: nasal
    return _norm(x * _env(len(t), 0.06, 0.4))


def wind(sec=2.0, seed=10):
    rng = np.random.default_rng(seed)
    t = _t(sec)
    x = _lowpass(rng.normal(0, 1, len(t)), 5)
    return _norm(x * np.sin(np.pi * t / sec) ** 2)


def roar(sec=2.6, seed=11):
    """Lion roar: low pitched growl with noisy breath and a big swell (cartoon-plausible)."""
    rng = np.random.default_rng(seed)
    t = _t(sec)
    f = 95 + 45 * np.sin(np.pi * np.clip(t / sec, 0, 1)) + 8 * rng.normal(0, 1, len(t)).cumsum() / SR
    ph = 2 * np.pi * np.cumsum(f) / SR
    x = sum(np.sin(k * ph) / k ** 0.7 for k in range(1, 30))
    am = 0.6 + 0.4 * np.abs(np.sin(2 * np.pi * 21 * t))   # growl flutter
    breath = _lowpass(rng.normal(0, 1, len(t)), 4) * 1.5
    x = np.tanh((x * am + breath) * 1.6)
    return _norm(x * _env(len(t), 0.25, 0.9))


def splash(sec=1.6, seed=12):
    """A body plunging into water: a bright noise burst, then a bubbling tail."""
    rng = np.random.default_rng(seed)
    t = _t(sec)
    n = rng.normal(0, 1, len(t))
    hit = (n - _lowpass(n, 6)) * np.exp(-t / 0.12)
    body = _lowpass(n, 18) * 3 * np.exp(-t / 0.45)
    bub = np.zeros(len(t))
    for _ in range(26):
        at = rng.uniform(0.08, sec * 0.8)
        f = rng.uniform(380, 1300)
        d = _t(0.07)
        _place(bub, np.sin(2 * np.pi * f * d * (1 + 2.5 * d)) * np.exp(-d / 0.022) * rng.uniform(0.2, 0.6), at)
    return _norm((hit + body + bub) * _env(len(t), 0.003, 0.3))


def underwater_rumble(sec=2.5, seed=13):
    rng = np.random.default_rng(seed)
    t = _t(sec)
    x = _lowpass(rng.normal(0, 1, len(t)), 140) + 0.4 * np.sin(2 * np.pi * 41 * t)
    return _norm(x * (0.7 + 0.3 * np.sin(2 * np.pi * 0.7 * t)) * _env(len(t), 0.5, 0.9))


def water_lap(sec=2.4, seed=14):
    rng = np.random.default_rng(seed)
    t = _t(sec)
    x = _lowpass(rng.normal(0, 1, len(t)), 30)
    am = sum(np.clip(np.sin(2 * np.pi * (t - o) / 1.1), 0, 1) ** 3 for o in (0.0, 0.45))
    return _norm(x * am * _env(len(t), 0.2, 0.6))


def bow_creak(sec=1.5, seed=4):
    """Bowstring under tension: a rough low tone rising in pitch and loudness."""
    t = _t(sec)
    f = 70 + 90 * (t / sec) ** 1.5
    ph = 2 * np.pi * np.cumsum(f) / SR
    x = np.sign(np.sin(ph)) * 0.3 + np.sin(2 * ph)
    x *= (t / sec) ** 1.2 * (1 + 0.3 * np.random.default_rng(seed).normal(0, 1, len(t)))
    return _norm(x)


def bow_twang(sec=0.9):
    t = _t(sec)
    return _norm(sum(np.sin(2 * np.pi * 180 * k * t) * np.exp(-t * (6 + 3 * k)) / k
                     for k in (1, 2, 3, 4.1)))


SFX = {
    "low_boom_hit": impact, "impact_heavy": impact, "whoosh": whoosh,
    "gold_shimmer": shimmer, "stone_crack": stone_crack, "stone_crack_build": lambda: stone_crack(2.0),
    "fire_roar": fire, "elephant_trumpet": trumpet, "wind_fall": wind,
    "lion_roar_massive": roar, "temple_bell": bell, "distant_bell": bell,
    "shankha_soft": shankha, "splash_dive": splash, "underwater_rumble": underwater_rumble,
    "water_lap": water_lap, "bow_creak": bow_creak, "bow_twang": bow_twang,
    "arrow_whoosh": lambda: whoosh(0.5, seed=2),
}
