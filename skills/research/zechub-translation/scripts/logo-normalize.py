#!/usr/bin/env python3
"""Crop a logo from its artwork and scale it to a common letter height.

usage: logo-normalize.py SRC OUT X0 Y0 X1 Y1 REF_PX [SCALE]
  X0..Y1  logo bounding box in SRC (find it with a luminance-diff mask)
  REF_PX  height in SRC of a capital letter (or x-height for an all-lowercase
          wordmark); it becomes 28 px in a 104 px-high tile (shown at 52 px)
  SCALE   optional extra factor when Gianni asks for +/-N% on one logo
Pads with edge pixels (no seam) and 12 px each side.
"""
import sys
import numpy as np
from PIL import Image

CAP, H, PADX = 28, 104, 12

src, out, x0, y0, x1, y1, ref = sys.argv[1:8]
x0, y0, x1, y1, ref = map(int, (x0, y0, x1, y1, ref))
scale = float(sys.argv[8]) if len(sys.argv) > 8 else 1.0
im = Image.open(src).convert("RGB")
W, H0 = im.size
s = CAP * scale / ref
xa, xb = max(0, x0 - round(PADX / s)), min(W, x1 + round(PADX / s))
need, cy = H / s, (y0 + y1) / 2
c = im.crop((xa, max(0, round(cy - need / 2)), xb, min(H0, round(cy + need / 2))))
w, h = round(c.size[0] * s), min(H, round(c.size[1] * s))
c = c.resize((w, h), Image.LANCZOS)
a = np.asarray(c)
top = (H - h) // 2
a = np.pad(a, ((top, H - h - top), (0, 0), (0, 0)), mode="edge")
Image.fromarray(a).save(out, optimize=True)
print(out, a.shape[1], "x", a.shape[0])
