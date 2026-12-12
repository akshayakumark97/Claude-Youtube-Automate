"""4x upscale of frozen art (characters, backgrounds) with Real-ESRGAN x4plus-anime (BSD-3).

Runs in .venv-seg (torch + spandrel):
    .venv-seg/bin/python studio/upscale.py IN.png OUT.png [--scale 4]

RGB goes through the network; alpha (if any) is upscaled with Lanczos, which keeps the
cut-out edge smooth. Close-ups magnify a character ~3.5x, so rigs use base_hd.png.
"""
import argparse
import os

import numpy as np
import torch
from PIL import Image
from spandrel import ModelLoader

MODEL = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                     "tools", "models", "RealESRGAN_x4plus_anime_6B.pth")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("src")
    ap.add_argument("dst")
    ap.add_argument("--scale", type=int, default=4)
    a = ap.parse_args()
    dev = "mps" if torch.backends.mps.is_available() else "cpu"
    model = ModelLoader().load_from_file(MODEL).to(dev).eval()
    im = Image.open(a.src)
    rgb = np.asarray(im.convert("RGB")).astype(np.float32) / 255
    t = torch.from_numpy(rgb).permute(2, 0, 1)[None].to(dev)
    tile, pad = 384, 16
    _, _, H, W = t.shape
    out = torch.zeros(1, 3, H * 4, W * 4)
    with torch.no_grad():
        for y in range(0, H, tile):
            for x in range(0, W, tile):
                y0, x0 = max(0, y - pad), max(0, x - pad)
                y1, x1 = min(H, y + tile + pad), min(W, x + tile + pad)
                o = model(t[:, :, y0:y1, x0:x1]).cpu()
                oy, ox = (y - y0) * 4, (x - x0) * 4
                h, w = min(tile, H - y) * 4, min(tile, W - x) * 4
                out[:, :, y * 4:y * 4 + h, x * 4:x * 4 + w] = o[:, :, oy:oy + h, ox:ox + w]
    res = (out[0].permute(1, 2, 0).clamp(0, 1).numpy() * 255).round().astype(np.uint8)
    up = Image.fromarray(res, "RGB")
    if a.scale != 4:
        up = up.resize((W * a.scale, H * a.scale), Image.LANCZOS)
    if im.mode == "RGBA":
        up.putalpha(im.getchannel("A").resize(up.size, Image.LANCZOS))
    up.save(a.dst)
    print(f"{a.src}: {W}x{H} → {up.width}x{up.height}")


if __name__ == "__main__":
    main()
