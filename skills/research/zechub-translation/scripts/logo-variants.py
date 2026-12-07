#!/usr/bin/env python3
"""Transparent theme variants of logo tiles (logo ink on one flat dark background).

usage: logo-variants.py light|dark tile.png [...]   -> tile-light.png / tile-dark.png

The ink is un-mixed from the tile background into alpha (border noise floor
removed, soft glows dropped, dim brand colours kept solid). light: neutral
text becomes near-black and brand colours are darkened to >=3:1 on white.
dark: colours are kept and any ink below 3:1 on the slate-800 card is lifted.
"""
import sys
import numpy as np
from PIL import Image

INK = np.array([24, 24, 27], float)  # zinc-900, text on the light theme
CARD_LUM = 0.0232                     # slate-800 #1e293b, the dark card


def lum(rgb):
    c = rgb / 255.0
    c = np.where(c <= 0.03928, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
    return 0.2126 * c[..., 0] + 0.7152 * c[..., 1] + 0.0722 * c[..., 2]


def unmix(a):
    bg = np.median(np.concatenate([a[0], a[-1], a[:, 0], a[:, -1]]), axis=0)
    diff = a - bg
    d = np.abs(diff).max(axis=2)
    border = np.concatenate([d[:4].ravel(), d[-4:].ravel(), d[:, :4].ravel(), d[:, -4:].ravel()])
    floor = max(12.0, np.percentile(border, 99) + 8)
    ref = np.percentile(d[d > floor], 90) if (d > floor).any() else 255
    alpha = np.clip((d - floor) / max(ref - floor, 1), 0, 1)
    alpha = np.clip((alpha - 0.25) / 0.75, 0, 1)  # drop glows/halos
    alpha = np.clip(alpha / 0.55, 0, 1)           # keep dimmer ink solid
    fg = np.clip(bg + diff / np.maximum(alpha, 1e-3)[..., None], 0, 255)
    return fg, alpha


def variant(path, mode):
    fg, alpha = unmix(np.asarray(Image.open(path).convert("RGB")).astype(float))
    if mode == "light":
        mx, mn = fg.max(2), fg.min(2)
        neutral = np.where(mx > 0, (mx - mn) / np.maximum(mx, 1), 0) < 0.25
        fg[neutral] = INK
        for _ in range(12):
            hot = ~neutral & (lum(fg) > 0.30)
            if not hot.any():
                break
            fg[hot] *= 0.88
    else:
        need = (CARD_LUM + 0.05) * 3 - 0.05
        for _ in range(20):
            dim = (alpha > 0) & (lum(fg) < need)
            if not dim.any():
                break
            fg[dim] += (255 - fg[dim]) * 0.12
    out = path.rsplit(".", 1)[0] + f"-{mode}.png"
    rgba = np.dstack([fg, alpha * 255]).round().astype(np.uint8)
    Image.fromarray(rgba, "RGBA").save(out, optimize=True)
    return out


if __name__ == "__main__":
    mode, files = sys.argv[1], sys.argv[2:]
    assert mode in ("light", "dark") and files, __doc__
    for f in files:
        print(variant(f, mode))
