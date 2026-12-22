"""Median voiced pitch (F0) of a wav, by frame autocorrelation. A QA check: Claude cannot
listen, so voice gender/age is judged from numbers (male ~85–155 Hz, female ~165–255 Hz,
child ~250–400 Hz).

    .venv/bin/python3 -m studio.pitch a.wav [b.wav ...]
"""
import subprocess
import sys

import numpy as np

SR = 16000


def load(path):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-ac", "1", "-ar", str(SR),
                          "-f", "s16le", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.int16).astype(np.float64) / 32768


def f0(path, fmin=60, fmax=450):
    a = load(path)
    win, hop = int(0.04 * SR), int(0.01 * SR)
    lo, hi = SR // fmax, SR // fmin
    rms_all = np.sqrt(np.mean(a ** 2))
    out = []
    for i in range(0, len(a) - win, hop):
        x = a[i:i + win] - a[i:i + win].mean()
        if np.sqrt(np.mean(x ** 2)) < rms_all * 0.6:
            continue
        c = np.correlate(x, x, "full")[win - 1:]
        if c[0] <= 0:
            continue
        c = c / c[0]
        lag = lo + int(np.argmax(c[lo:hi]))
        if c[lag] > 0.5:
            out.append(SR / lag)
    return float(np.median(out)) if out else float("nan"), len(out)


if __name__ == "__main__":
    for p in sys.argv[1:]:
        hz, n = f0(p)
        print(f"{hz:6.1f} Hz  ({n} voiced frames)  {p}")
