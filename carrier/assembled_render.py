#!/usr/bin/env python3
"""Draws the carrier board as JLCPCB delivers it: the SMD parts on the top side, pads tinned (lead-free HASL),
no XIAO, J1 or R5 yet. Input: images/board-top.png and geometry.json (both from build.sh).
Output: images/board-assembled.png. A drawing, not a photo; part sizes follow the package outlines."""
import json
import math
import pathlib

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

HERE = pathlib.Path(__file__).resolve().parent
S = 3                                   # supersampling
K = 1000 / 25.4                         # px per mm of the 1000 dpi render
OX, OY = 35.55, 16.30                   # board coordinates (mm) -> render pixels, fitted to the pads

base = Image.open(HERE / "images" / "board-top.png").convert("RGB")
arr = np.array(base).astype(int)
gold = (abs(arr[..., 0] - 212) < 14) & (abs(arr[..., 1] - 175) < 14) & (abs(arr[..., 2] - 55) < 14)
arr[gold] = (206, 208, 204)             # HASL: tinned, silver instead of gold
base = Image.fromarray(arr.astype(np.uint8)).resize((base.width * S, base.height * S), Image.LANCZOS)

g = json.loads((HERE / "geometry.json").read_text(encoding="utf-8"))
pads = {}
for ref, num, x, y, w, h, net, kind in g["pads"]:
    pads.setdefault(ref, {})[num] = (x, y, w, h)


def P(x, y):
    return ((OX + x * K) * S, (OY + y * K) * S)


def rect(cx, cy, w, h, rot=0):
    """Corners of a w x h rectangle around (cx, cy) in mm, rotated by rot degrees."""
    a = math.radians(rot)
    out = []
    for dx, dy in ((-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)):
        out.append(P(cx + dx * math.cos(a) - dy * math.sin(a), cy + dx * math.sin(a) + dy * math.cos(a)))
    return out


shadow = Image.new("L", base.size, 0)
sd = ImageDraw.Draw(shadow)
top = Image.new("RGBA", base.size, (0, 0, 0, 0))
d = ImageDraw.Draw(top)

SOLDER = (196, 198, 196, 255)
METAL = (214, 216, 214, 255)
BLACK = (34, 34, 36, 255)
BLACK_HI = (58, 58, 62, 255)
MLCC = (176, 142, 96, 255)
MLCC_HI = (196, 164, 116, 255)


def solder(ref):
    for x, y, w, h in pads[ref].values():
        d.rounded_rectangle([P(x - w / 2 * 0.92, y - h / 2 * 0.92), P(x + w / 2 * 0.92, y + h / 2 * 0.92)],
                            radius=0.15 * K * S, fill=SOLDER)


def chip(ref, length, width, body, hi):
    """0603/0805 chip part between its two pads: metal end caps and the body in between."""
    (x1, y1, *_), (x2, y2, *_) = pads[ref]["1"], pads[ref]["2"]
    cx, cy = (x1 + x2) / 2, (y1 + y2) / 2
    rot = math.degrees(math.atan2(y2 - y1, x2 - x1))
    sd.polygon(rect(cx + 0.12, cy + 0.15, length, width, rot), fill=110)
    d.polygon(rect(cx, cy, length, width, rot), fill=METAL)
    d.polygon(rect(cx, cy, length * 0.62, width, rot), fill=body)
    d.polygon(rect(cx, cy - width * 0.18, length * 0.62, width * 0.3, rot) if abs(rot) < 45
              else rect(cx - width * 0.18, cy, length * 0.62, width * 0.3, rot), fill=hi)


def lead(x0, y0, x1, y1, w):
    d.line([P(x0, y0), P(x1, y1)], fill=METAL, width=int(w * K * S))


# solder on all SMD pads first, then the parts
for ref in ("R3", "R4", "R6", "C2", "C3", "C4", "Q1", "U2"):
    solder(ref)

for ref in ("R3", "R4", "R6"):
    chip(ref, 1.6, 0.8, BLACK, BLACK_HI)
chip("C4", 1.6, 0.8, MLCC, MLCC_HI)
for ref in ("C2", "C3"):
    chip(ref, 2.0, 1.25, MLCC, MLCC_HI)

# Q1, SOT-23, rotated: gate and source at the bottom, drain at the top
qx, qy = 8.9, 13.3
for num in ("1", "2"):
    x, y, *_ = pads["Q1"][num]
    lead(x, qy + 0.5, x, y + 0.25, 0.42)
x, y, *_ = pads["Q1"]["3"]
lead(x, qy - 0.5, x, y - 0.25, 0.42)
sd.polygon(rect(qx + 0.15, qy + 0.2, 2.9, 1.3), fill=120)
d.polygon(rect(qx, qy, 2.9, 1.3), fill=BLACK)
d.polygon(rect(qx, qy - 0.3, 2.7, 0.35), fill=BLACK_HI)
d.ellipse([P(qx - 1.15, qy + 0.15), P(qx - 0.85, qy + 0.45)], fill=(70, 70, 74, 255))   # pin 1 mark

# U2, SOT-89-3: three leads at the bottom, the wide tab under the body and out at the top
ux, uy = 12.0, 4.6
for num, wl in (("1", 0.48), ("2", 0.58), ("3", 0.48)):
    x, y, *_ = pads["U2"][num]
    lead(x, uy + 1.2, x, 6.55 + 0.45, wl)
d.polygon(rect(ux, uy - 1.35, 1.75, 0.6), fill=METAL)
sd.polygon(rect(ux + 0.18, uy + 0.22, 4.5, 2.5), fill=130)
d.polygon(rect(ux, uy, 4.5, 2.5), fill=BLACK)
d.polygon(rect(ux, uy - 0.6, 4.3, 0.6), fill=BLACK_HI)

shadow = shadow.filter(ImageFilter.GaussianBlur(0.25 * K * S))
dark = Image.new("RGB", base.size, (0, 0, 0))
out = Image.composite(dark, base, shadow.point(lambda v: int(v * 0.55)))
out.paste(top, (0, 0), top)
out = out.resize((out.width // S, out.height // S), Image.LANCZOS)
out.save(HERE / "images" / "board-assembled.png")
print("board-assembled.png")
