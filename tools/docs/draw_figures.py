#!/usr/bin/env python3
"""Draws the schematic and the wiring drawing of the carrier board v7 and the chart of the candle presets
in German and English, as SVG and PNG.

  python3 tools/docs/draw_figures.py

Writes docs/de/schaltplan, anschluss and kerzen-presets, docs/schematic, wiring and candle-presets (.svg, .png).
The wiring drawing reads the board geometry from carrier/geometry.json (written by carrier/build.sh), the chart
of the candle presets reads the presets from firmware/battery_light_switch/base.yaml and simulates them with the
same steps as candle.h.
The PNG files are screenshots of the SVG in Chrome at twice the size (needs Playwright).
"""
import json
import pathlib
import random
import re

from playwright.sync_api import sync_playwright

ROOT = pathlib.Path(__file__).resolve().parent.parent.parent
CARRIER = ROOT / "carrier"
RED = "#d64541"
LANG = "de"


def T(de, en):
    """Text in the current language."""
    return de if LANG == "de" else en


# ---------------------------------------------------------------- schematic of the PCB


def gnd(x, y):
    return (f'<line x1="{x}" y1="{y}" x2="{x}" y2="{y+8}"/>'
            f'<line x1="{x-10}" y1="{y+8}" x2="{x+10}" y2="{y+8}"/>'
            f'<line x1="{x-6}" y1="{y+13}" x2="{x+6}" y2="{y+13}"/>'
            f'<line x1="{x-2}" y1="{y+18}" x2="{x+2}" y2="{y+18}"/>')


def cap_v(x, y):
    return (f'<line x1="{x-16}" y1="{y}" x2="{x+16}" y2="{y}" stroke-width="2.5"/>'
            f'<line x1="{x-16}" y1="{y+12}" x2="{x+16}" y2="{y+12}" stroke-width="2.5"/>')


def res_v(x, y0, y1):
    return f'<rect x="{x-7}" y="{y0}" width="14" height="{y1-y0}" fill="none" stroke-width="2"/>'


def pcb_svg():
    """Circuit diagram of the PCB v7."""
    L, E, TX, D, G = [], [], [], [], []
    t = lambda x, y, s, **k: TX.append(  # noqa: E731
        f'<text x="{x}" y="{y}"' + ''.join(f' {a.replace("_", "-")}="{b}"' for a, b in k.items()) + f'>{s}</text>')
    # J1
    jx1, jx2 = 860, 878
    P1, P2, P3, P4 = 70, 150, 267, 470
    E.append(f'<rect x="{jx1}" y="48" width="{jx2-jx1}" height="442" rx="3" fill="none" stroke-width="2"/>')
    for num, yy, lab in ((1, P1, T("Batterie +", "Battery +")), (2, P2, T("Leuchte +", "Light +")), (3, P3, T("Leuchte −", "Light −")), (4, P4, T("Batterie −", "Battery −"))):
        t(869, yy + 4, num, text_anchor="middle", font_size=11, font_weight=700)
        t(890, yy + 4, lab, font_size=12)
    t(869, 510, 'J1 <tspan font-weight="400">' + T("Klemme oder XH", "terminal or XH") + '</tspan>', text_anchor="middle", font_size=12,
      font_weight=700)
    # battery + rail
    L.append(f'<path d="M60,{P1} H{jx1}"/>')
    t(64, P1 - 8, T("Batterie + (nach S2), 2,0–6,4 V", "Battery + (after S2), 2.0–6.4 V"), font_size=12, opacity=0.75)
    # R5 between pins 1 and 2
    rx = 800
    D.append((rx, P1))
    L.append(f'<path d="M{rx},{P1} V92 M{rx},132 V{P2} H{jx1}"/>')
    E.append(res_v(rx, 92, 132))
    t(rx - 14, 106, "R5", text_anchor="end", font_weight=700)
    t(rx - 14, 121, T("Widerstand", "resistor"), text_anchor="end", font_size=11, opacity=0.75)
    t(rx - 14, 135, T("oder Brücke", "or bridge"), text_anchor="end", font_size=11, opacity=0.75)
    # divider R3/R4/C4 -> D1
    dx, cx4, vs = 110, 170, 268
    D.append((dx, P1))
    L.append(f'<path d="M{dx},{P1} V110 M{dx},160 V{vs} V300 M{dx},350 V372"/>')
    E.append(res_v(dx, 110, 160) + res_v(dx, 300, 350))
    G.append(gnd(dx, 372))
    t(dx + 14, 132, "R3", font_weight=700)
    t(dx + 14, 148, "2 MΩ", font_size=12, opacity=0.75)
    t(dx - 14, 322, "R4", text_anchor="end", font_weight=700)
    t(dx - 14, 338, "1 MΩ", font_size=12, opacity=0.75, text_anchor="end")
    D.append((dx, vs))
    L.append(f'<path d="M{dx},{vs} H{cx4} V300 M{cx4},312 V372"/>')
    E.append('<g stroke-width="2.5">' + cap_v(cx4, 300) + '</g>')
    G.append(gnd(cx4, 372))
    t(cx4 + 22, 304, "C4", font_weight=700)
    t(cx4 + 22, 320, "100 nF", font_size=12, opacity=0.75)
    D.append((cx4, vs))
    t(140, 412, T("Batteriemessung", "Battery measurement"), text_anchor="middle", font_size=12, opacity=0.75)
    # U2 with C2, C3
    c2x, ux0, ux1, uy0, uy1, c3x = 250, 300, 400, 122, 182, 450
    D.append((c2x, P1))
    L.append(f'<path d="M{c2x},{P1} V152 H{ux0} M{c2x},152 V196 M{c2x},208 V222"/>')
    D.append((c2x, 152))
    E.append('<g stroke-width="2.5">' + cap_v(c2x, 196) + '</g>')
    G.append(gnd(c2x, 222))
    t(c2x - 22, 206, "C2", text_anchor="end", font_weight=700)
    t(c2x - 22, 222, "10 µF", text_anchor="end", font_size=12, opacity=0.75)
    E.append(f'<rect x="{ux0}" y="{uy0}" width="{ux1-ux0}" height="{uy1-uy0}" rx="4" fill="none" stroke-width="2"/>')
    t(350, 146, "U2", text_anchor="middle", font_weight=700)
    t(350, 162, "HT7333-A", text_anchor="middle", font_size=11)
    t(350, 176, T("3,3-V-Regler", "3.3 V regulator"), text_anchor="middle", font_size=10, opacity=0.75)
    t(ux0 + 4, 140, "VIN", font_size=10, opacity=0.7)
    t(ux1 - 4, 140, "VOUT", font_size=10, opacity=0.7, text_anchor="end")
    L.append(f'<path d="M350,{uy1} V196"/>')
    G.append(gnd(350, 196))
    xv = 560
    L.append(f'<path d="M{ux1},152 H{xv} V236 M{c3x},152 V190 M{c3x},202 V216"/>')
    D.append((c3x, 152))
    E.append('<g stroke-width="2.5">' + cap_v(c3x, 190) + '</g>')
    G.append(gnd(c3x, 216))
    t(c3x + 22, 196, "C3", font_weight=700)
    t(c3x + 22, 212, "10 µF", font_size=12, opacity=0.75)
    t(xv + 8, 146, "+3V3", font_size=12, font_weight=600)
    # XIAO
    x0, x1, y0, y1 = 480, 640, 236, 400
    E.append(f'<rect x="{x0}" y="{y0}" width="{x1-x0}" height="{y1-y0}" rx="6" fill="none" stroke-width="2"/>')
    t(xv, y0 + 16, '3V3 <tspan font-size="10" opacity="0.7">(' + T("Pin", "pin") + ' 12)</tspan>', text_anchor="middle", font_size=12)
    L.append(f'<path d="M{cx4},{vs} H{x0}"/>')
    t(x0 + 6, vs + 4, 'D1 <tspan font-size="10" opacity="0.7">(' + T("Pin", "pin") + ' 2)</tspan>', font_size=12)
    t(xv, 316, "U1", text_anchor="middle", font_weight=700, font_size=14)
    t(xv, 333, "XIAO nRF52840", text_anchor="middle", font_size=12)
    t(xv, 352, "5V, BAT+, BAT−", text_anchor="middle", font_size=10, opacity=0.7)
    t(xv, 365, T("nicht beschalten", "not connected"), text_anchor="middle", font_size=10, opacity=0.7)
    L.append(f'<path d="M{xv},{y1} V414"/>')
    G.append(gnd(xv, 414))
    t(xv, y1 - 8, 'GND <tspan font-size="10" opacity="0.7">(' + T("Pin", "pin") + ' 13)</tspan>', text_anchor="middle", font_size=12)
    # Q1 and R6
    gy, gx = 290, 720
    t(x1 - 6, gy + 4, 'D0 <tspan font-size="10" opacity="0.7">(' + T("Pin", "pin") + ' 1)</tspan>', text_anchor="end", font_size=12)
    L.append(f'<path d="M{x1},{gy} H{gx}"/>')
    r6 = 676
    D.append((r6, gy))
    L.append(f'<path d="M{r6},{gy} V318 M{r6},358 V372"/>')
    E.append(res_v(r6, 318, 358))
    G.append(gnd(r6, 372))
    t(r6 + 12, 336, "R6", font_weight=700)
    t(r6 + 12, 351, "1 MΩ", font_size=11, opacity=0.75)
    E.append(f'<g stroke-width="2.5"><line x1="{gx}" y1="{gy-25}" x2="{gx}" y2="{gy+25}"/>'
             f'<line x1="{gx+10}" y1="{gy-31}" x2="{gx+10}" y2="{gy-15}"/>'
             f'<line x1="{gx+10}" y1="{gy-8}" x2="{gx+10}" y2="{gy+8}"/>'
             f'<line x1="{gx+10}" y1="{gy+15}" x2="{gx+10}" y2="{gy+31}"/></g>'
             f'<polygon points="{gx+12},{gy} {gx+23},{gy-6} {gx+23},{gy+6}" stroke="none"/>')
    L.append(f'<path d="M{gx+10},{gy-23} H{gx+40} V{P3} H{jx1}"/>')
    L.append(f'<path d="M{gx+10},{gy+23} H{gx+40} V372 M{gx+22},{gy} H{gx+40}"/>')
    D.append((gx + 40, gy + 23))
    G.append(gnd(gx + 40, 372))
    t(gx - 8, gy - 8, "G", font_size=11, text_anchor="end", opacity=0.7)
    t(gx + 46, gy - 30, "D", font_size=11, opacity=0.7)
    t(gx + 46, gy + 40, "S", font_size=11, opacity=0.7)
    t(gx + 52, gy + 4, "Q1", font_weight=700)
    t(gx + 52, gy + 20, "IRLML6244", font_size=12)
    # J1 pin 4 to GND
    L.append(f'<path d="M{jx1},{P4} H826"/>')
    G.append(gnd(826, P4))
    t(64, 500, T("Alle Masse-Symbole sind GND. Bestückt von JLCPCB: Q1, U2, C2–C4, R3, R4, R6.", "All ground symbols are GND. Assembled by JLCPCB: Q1, U2, C2–C4, R3, R4, R6."), font_size=11,
      opacity=0.75)
    dots = ''.join(f'<circle cx="{x}" cy="{y}" r="4"/>' for x, y in D)
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="40 30 930 490" role="img" '
            f'aria-label="{T("Schaltplan der Platine Battery Light Switch v7", "Schematic of the Battery Light Switch v7 board")}" '
            'font-family="system-ui, -apple-system, \'Segoe UI\', Roboto, sans-serif" font-size="13" '
            'fill="currentColor" stroke="currentColor" stroke-linecap="round" stroke-linejoin="round">\n'
            f'<g fill="none" stroke-width="2">{"".join(L)}<g stroke-width="2">{"".join(G)}</g></g>\n'
            f'<g>{"".join(E)}</g>\n<g stroke="none">{dots}</g>\n<g stroke="none">{"".join(TX)}</g>\n</svg>\n')


# ---------------------------------------------------------------- realistic wiring drawing of the PCB v7

_GEOM = None


def _geom():
    global _GEOM
    if _GEOM is None:
        _GEOM = json.loads((CARRIER / "geometry.json").read_text(encoding="utf-8"))
    return _GEOM


AS = 16.0                                  # pixels per mm for the PCB


def _X(x):
    return round(48 + x * AS, 1)


def _Y(y):
    return round(110 + y * AS, 1)


def _L(mm):
    return round(mm * AS, 1)


WIRES = {1: ("#d64541", ("Batterie + (nach S2)", "Battery + (after S2)")), 2: ("#e3a21a", ("Leuchte +", "Light +")),
         3: ("#2f6fd6", ("Leuchte −", "Light −")), 4: ("#222222", ("Batterie −", "Battery −"))}
FONT = "font-family=\"system-ui, -apple-system, 'Segoe UI', Roboto, sans-serif\""
INK = "#1f2328"


def _pad(ref, num):
    for p in _geom()["pads"]:
        if p[0] == ref and p[1] == num:
            return p[2], p[3]
    raise KeyError((ref, num))


def _gold(x, y, r_mm=0.85, square=False, hole=0.5):
    cx, cy, r = _X(x), _Y(y), _L(r_mm)
    if square:
        s = f'<rect x="{cx-r}" y="{cy-r}" width="{2*r}" height="{2*r}" rx="1.5" fill="url(#gold)" stroke="#a88424"/>'
    else:
        s = f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="url(#gold)" stroke="#a88424"/>'
    return s + f'<circle cx="{cx}" cy="{cy}" r="{_L(hole)}" fill="#15171a"/>'


def _blob(x, y, r_mm=0.75):
    return f'<circle cx="{_X(x)}" cy="{_Y(y)}" r="{_L(r_mm)}" fill="url(#sold)" stroke="#8d939b"/>'


def _bridge(a, b):
    (x1, y1), (x2, y2) = a, b
    p = f'x1="{_X(x1)}" y1="{_Y(y1)}" x2="{_X(x2)}" y2="{_Y(y2)}"'
    return (f'<line {p} stroke="#7f858d" stroke-width="7" stroke-linecap="round"/>'
            f'<line {p} stroke="#e3e6ea" stroke-width="3.5" stroke-linecap="round"/>'
            + _blob(x1, y1) + _blob(x2, y2))


def _marker(n, x, y):
    return (f'<circle cx="{x}" cy="{y}" r="10" fill="{INK}"/>'
            f'<text x="{x}" y="{y+4.5}" text-anchor="middle" font-size="12.5" font-weight="700" fill="#fff">{n}</text>')


def _text(x, y, t, size=13, weight=400, anchor="start", fill=INK, extra=""):
    return (f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" text-anchor="{anchor}" '
            f'fill="{fill}"{extra}>{t}</text>')


def _silk(t, x, y, size, bold=False, rot=0, anchor="middle"):
    fs = round(_L(size) / 0.72, 1)
    tr = f' transform="rotate({-rot} {_X(x)} {_Y(y)})"' if rot else ""
    return (f'<text x="{_X(x)}" y="{_Y(y) + fs * 0.36}" font-size="{fs}" font-weight="{700 if bold else 500}" '
            f'text-anchor="{anchor}" fill="#f1f3f1"{tr}>{t}</text>')


def wiring_svg():
    """Realistic drawing: PCB v7 assembled and connected to a light with 2, 3 or 4 cells."""
    g = _geom()
    o = []
    o.append('<defs>'
             '<radialGradient id="gold" cx="40%" cy="35%" r="70%"><stop offset="0" stop-color="#f3d77a"/>'
             '<stop offset="1" stop-color="#b8922c"/></radialGradient>'
             '<radialGradient id="sold" cx="38%" cy="32%" r="75%"><stop offset="0" stop-color="#ffffff"/>'
             '<stop offset="0.45" stop-color="#d9dde2"/><stop offset="1" stop-color="#9aa1a9"/></radialGradient>'
             '<linearGradient id="metal" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#e9ecef"/>'
             '<stop offset="1" stop-color="#a7adb5"/></linearGradient>'
             '<linearGradient id="cell" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#5a606a"/>'
             '<stop offset="0.5" stop-color="#3a3f47"/><stop offset="1" stop-color="#25292f"/></linearGradient>'
             '<linearGradient id="cellv" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#5a606a"/>'
             '<stop offset="0.5" stop-color="#3a3f47"/><stop offset="1" stop-color="#25292f"/></linearGradient>'
             '</defs>')
    o.append('<rect x="0" y="0" width="1080" height="684" rx="14" fill="#f6f6f3"/>')
    o.append(_text(24, 30, T("Platine v7 bestücken und anschließen: für 2, 3 oder 4 Zellen", "Board v7: assembly and wiring for 2, 3 or 4 cells"), 17, 700))

    # ---- carrier PCB with the tracks on the top side
    o.append(f'<rect x="{_X(-0.5)}" y="{_Y(0)}" width="{_L(29.5)}" height="{_L(21.2)}" rx="4" '
             'fill="#1c6b3b" stroke="#114d29" stroke-width="1.5"/>')
    for lay, x1, y1, x2, y2, w, net in g["tracks"]:
        if lay == "F.Cu":
            o.append(f'<line x1="{_X(x1)}" y1="{_Y(y1)}" x2="{_X(x2)}" y2="{_Y(y2)}" stroke="#2e8b51" '
                     f'stroke-width="{_L(w)}" stroke-linecap="round"/>')
    r5 = {k: _pad("R5", k) for k in "12"}
    j1 = {k: _pad("J1", k) for k in "1234"}
    for t, x, y, sz, rot, bold, lay, just in g["silk"]:      # pin legend of J1 above the terminal
        if lay == "F" and just == "L":
            o.append(_silk(t.replace("-", "−"), x, y, sz, bold, 0, "start"))
    o.append(_silk("J1", 20.3, 18.83, 0.9, True))
    o.append(_silk("R5", r5["1"][0] + 1.15, 13.1, 0.9, True, 90))
    o.append(_silk("Wires >", 23.8, 18.83, 0.7))
    o.append(_gold(*r5["1"], 0.8, hole=0.4))
    o.append(_gold(*r5["2"], 0.8, hole=0.4))
    o.append(_bridge(r5["1"], r5["2"]))                # R5 as wire bridge
    # J1: 4-pin screw terminal, wire entries to the right
    kx0, ky0, kx1, ky1 = 18.7, 6.44, 24.9, 17.06
    o.append(f'<rect x="{_X(kx0)}" y="{_Y(ky0)}" width="{_L(kx1 - kx0)}" height="{_L(ky1 - ky0)}" rx="2" '
             'fill="#62b562" stroke="#2f7d32" stroke-width="1.3"/>')
    o.append(f'<rect x="{_X(kx0)}" y="{_Y(ky0)}" width="{_L(1.2)}" height="{_L(ky1 - ky0)}" rx="2" fill="#4f9e50"/>')
    for i in range(1, 4):
        yy = (j1[str(i)][1] + j1[str(i + 1)][1]) / 2
        o.append(f'<line x1="{_X(kx0 + 1.2)}" y1="{_Y(yy)}" x2="{_X(kx1)}" y2="{_Y(yy)}" stroke="#3f8f41" stroke-width="2"/>')
    for k, (x, y) in j1.items():
        o.append(f'<rect x="{_X(kx1 - 0.9)}" y="{_Y(y - 0.75)}" width="{_L(0.9)}" height="{_L(1.5)}" fill="#1f3320"/>')
        o.append(f'<circle cx="{_X(x)}" cy="{_Y(y)}" r="{_L(0.95)}" fill="url(#metal)" stroke="#6f767e" stroke-width="1.2"/>')
        o.append(f'<line x1="{_X(x - 0.7)}" y1="{_Y(y)}" x2="{_X(x + 0.7)}" y2="{_Y(y)}" stroke="#4b5158" stroke-width="2.4" '
                 'stroke-linecap="round"/>')
        o.append(_text(_X(kx0 + 0.6), _Y(y) + 4.5, k, 11.5, 700, "middle", "#e9f5e9"))
    # ---- XIAO on pin headers
    o.append(f'<rect x="{_X(0)}" y="{_Y(0)}" width="{_L(17.78)}" height="{_L(20.96)}" rx="{_L(0.8)}" '
             'fill="#23272d" stroke="#0f1114" stroke-width="1.2"/>')
    o.append(f'<rect x="{_X(4.42)}" y="{_Y(-1.1)}" width="{_L(8.94)}" height="{_L(7.4)}" rx="{_L(1.3)}" '
             'fill="url(#metal)" stroke="#7d848d" stroke-width="1.2"/>')
    o.append(f'<rect x="{_X(5.4)}" y="{_Y(-0.6)}" width="{_L(6.98)}" height="{_L(1.4)}" rx="{_L(0.6)}" '
             'fill="#9aa1a9"/>')
    o.append(_text(_X(8.89), _Y(19.3) + 4, "XIAO nRF52840", 10.5, 600, "middle", "#e8eaed"))
    for i in range(7):
        for x in (1.27, 16.51):
            y = 2.92 + i * 2.54
            o.append(_blob(x, y, 0.8))
            o.append(f'<rect x="{_X(x) - 4}" y="{_Y(y) - 4}" width="8" height="8" fill="#9aa1a9"/>')
    o.append(_text(_X(2.5), _Y(2.92) + 4, "D0", 10, 700, "start", "#e8eaed"))
    o.append(_text(_X(2.5), _Y(5.46) + 4, "D1", 10, 700, "start", "#e8eaed"))
    # hidden under the XIAO: SMD parts assembled by JLCPCB
    hid = "#5b9bff"
    rects = ''.join(f'<rect x="{_X(x - w / 2)}" y="{_Y(y - h / 2)}" width="{_L(w)}" height="{_L(h)}" rx="1.2"/>'
                    for ref, num, x, y, w, h, net, kind in g["pads"] if kind == "smd")
    o.append(f'<g fill="none" stroke="#0b1220" stroke-opacity="0.55" stroke-width="3.6">{rects}</g>')
    o.append(f'<g fill="none" stroke="{hid}" stroke-width="1.6" stroke-dasharray="3.5 2.5">{rects}</g>')
    for ref, name, val, x, y, rot, lcsc, comment in g["parts"]:
        sx, sy = {"U2": (12.0, 4.2), "Q1": (11.45, 13.3), "C2": (7.7, 5.25), "C3": (12.55, 9.4),
                  "R3": (5.0, 1.2), "R4": (3.85, 7.3), "C4": (8.2, 7.3), "R6": (5.4, 17.0)}[ref]
        o.append(_text(_X(sx), _Y(sy) + 4, ref, 10.5, 700, "middle", hid,
                       ' stroke="#0b1220" stroke-width="3" stroke-opacity="0.6" paint-order="stroke"'))
    # ---- callouts for the PCB
    o.append(_marker(1, 60, 62))
    o.append(_text(75, 66, T("XIAO auf Stiftleisten,", "XIAO on pin headers,")))
    o.append(_text(75, 82, T("USB-Buchse nach oben", "USB socket at the top")))
    o.append(f'<line x1="62" y1="73" x2="{_X(1.0)}" y2="{_Y(0.6)}" stroke="{INK}"/>')
    o.append(_marker(2, 268, 62))
    o.append(_text(283, 66, T("Gestrichelt, unter dem XIAO: Regler, Messteiler, MOSFET", "Dashed, under the XIAO: regulator, divider, MOSFET")))
    o.append(_text(283, 82, T("lötet JLCPCB. Kein Draht, keine Brücke.", "are soldered by JLCPCB. No wire, no jumper."), 12, 400, "start", "#4b5563"))
    o.append(f'<line x1="266" y1="73" x2="{_X(12.0)}" y2="{_Y(2.35)}" stroke="{INK}"/>')
    o.append(_marker(3, 530, 186))
    o.append(_text(545, 190, T("R5: Brücke oder", "R5: bridge or"), 13, 700))
    o.append(_text(545, 206, T("Widerstand (unten)", "resistor (below)"), 12))
    o.append(f'<line x1="521" y1="190" x2="{_X(r5["1"][0]) + 4}" y2="{_Y(r5["1"][1]) - 13}" stroke="{INK}"/>')
    o.append(_marker(4, 372, 488))
    o.append(_text(387, 492, T("J1: Schraubklemme, Kabel von rechts", "J1: screw terminal, wires from the right")))
    o.append(_text(387, 508, T("oder JST-XH-Stiftleiste mit Buchse", "or JST-XH header with plug"), 12, 400, "start", "#4b5563"))
    o.append(f'<line x1="376" y1="479" x2="{_X(20.6)}" y2="{_Y(17.06)}" stroke="{INK}"/>')
    o.append(_text(24, 492, T("Gestrichelt: verdeckt unter dem XIAO", "Dashed: hidden under the XIAO"), 11.5, 400, "start", "#4b5563"))
    o.append(_text(24, 508, T("(nur die Lötflächen gezeichnet)", "(only the pads are drawn)"), 11.5, 400, "start", "#4b5563"))
    # box R5: wire bridge or series resistor
    o.append('<rect x="24" y="560" width="1042" height="110" rx="10" fill="#fff6dc" stroke="#e0c472" stroke-width="1.2"/>')
    o.append(_marker(3, 46, 582))
    o.append(_text(62, 587, T("Warum R5? Drahtbrücke oder Vorwiderstand", "Why R5? Wire bridge or series resistor"), 13.5, 700))
    pad = lambda x, y: (f'<circle cx="{x}" cy="{y}" r="6.5" fill="url(#gold)" stroke="#a88424"/>'  # noqa: E731
                        f'<circle cx="{x}" cy="{y}" r="3" fill="#15171a"/>')
    o.append(pad(44, 610) + pad(124, 610)
             + '<line x1="44" y1="610" x2="124" y2="610" stroke="#7f858d" stroke-width="5" stroke-linecap="round"/>'
             '<line x1="44" y1="610" x2="124" y2="610" stroke="#e3e6ea" stroke-width="2.5" stroke-linecap="round"/>')
    o.append(pad(44, 634) + pad(124, 634)
             + '<line x1="44" y1="634" x2="124" y2="634" stroke="#9aa1a9" stroke-width="2"/>'
             '<rect x="66" y="627" width="36" height="14" rx="5" fill="#d9c08a" stroke="#a88a52"/>'
             '<rect x="72" y="627" width="3" height="14" fill="#7a4a1d"/>'
             '<rect x="79" y="627" width="3" height="14" fill="#2e8b3a"/>'
             '<rect x="86" y="627" width="3" height="14" fill="#7a4a1d"/><rect x="95" y="627" width="2.5" height="14" fill="#c9a24a"/>')
    o.append(_text(144, 614, T("<tspan font-weight=\"700\">Drahtbrücke (Normalfall):</tspan> Die Leuchte behält ihre Elektronik "
                     "oder ihre Vorwiderstände, das Modul ersetzt nur den Schalter.",
                     "<tspan font-weight=\"700\">Wire bridge (normal case):</tspan> the light keeps its electronics "
                     "or its resistors, the module only replaces the switch."), 12.5))
    o.append(_text(144, 638, T("<tspan font-weight=\"700\">Vorwiderstand statt Brücke:</tspan> wenn nackte LEDs ohne eigenen "
                     "Vorwiderstand direkt an J1 hängen, etwa nach Ausbau der Originalelektronik.",
                     "<tspan font-weight=\"700\">Series resistor instead:</tspan> when bare LEDs without a resistor "
                     "hang directly on J1, for example after removing the original electronics."), 12.5))
    o.append(_text(1052, 587, T("R = (Batterie − LED-Spannung) / Strom, z. B. bei 3 Zellen (4,5 V − 3,0 V) / 10 mA = 150 Ω bei weißer LED", "R = (battery − LED voltage) ÷ current, e.g. with 3 cells (4.5 V − 3.0 V) ÷ 10 mA = 150 Ω for a white LED"), 11.5, 400, "end", "#4b5563"))
    o.append(_text(144, 659, T("Weder Brücke noch Widerstand: Die Leitung zur Lichterkette ist offen, die Leuchte bleibt dunkel.", "Neither bridge nor resistor: the line to the LEDs is open and the light stays dark."),
                   12, 400, "start", "#4b5563"))
    # wire colours
    o.append(_text(522, 384, T("Adern an J1", "Wires at J1"), 12, 700))
    for k, (c, lab) in WIRES.items():
        y = 384 + 17 * k
        o.append(f'<line x1="522" y1="{y - 4}" x2="540" y2="{y - 4}" stroke="{c}" stroke-width="4" stroke-linecap="round"/>')
        o.append(_text(545, y, f"{k} {T(*lab)}", 11.5))
    o.append(_text(522, 470, T("Farben nur zur Unterscheidung", "Colours for clarity only"), 10, 400, "start", "#6b7280"))

    # ---- the existing light
    o.append('<rect x="666" y="44" width="400" height="504" rx="12" fill="none" stroke="#9ca3af" '
             'stroke-width="1.3" stroke-dasharray="6 5"/>')
    o.append(_text(682, 68, T("Leuchte (vorhanden)", "Light (existing)"), 14, 700))
    sx2 = _X(25.3)
    ys = {k: _Y(y) for k, (x, y) in j1.items()}
    for k, y in ys.items():
        o.append(f'<line x1="{_X(24.2)}" y1="{y}" x2="{sx2}" y2="{y}" stroke="#c9ccd1" stroke-width="3" stroke-linecap="round"/>')
    o.append(_marker(6, 836, 112))
    o.append(_text(851, 116, T("S2 der Leuchte auf EIN", "S2 of the light at ON")))
    o.append('<rect x="842" y="146" width="10" height="8" fill="url(#metal)" stroke="#7d848d"/>'
             '<rect x="918" y="146" width="10" height="8" fill="url(#metal)" stroke="#7d848d"/>'
             '<rect x="850" y="136" width="70" height="28" rx="5" fill="#2a2d33" stroke="#111"/>'
             '<rect x="856" y="142" width="58" height="16" rx="3" fill="#15171a"/>'
             '<rect x="888" y="140" width="24" height="20" rx="3" fill="#eceef0" stroke="#9aa1a9"/>')
    o.append(_text(870, 154, T("AUS", "OFF"), 8.5, 700, "middle", "#9aa1a9"))
    o.append(_text(900, 176, T("EIN", "ON"), 10, 700, "middle", INK))
    o.append(_text(968, 270, T("Lichterkette", "LED string"), 13, 700, "middle"))
    o.append('<g fill="none" stroke="#b87333" stroke-width="2.2" stroke-linecap="round">'
             '<path d="M860,278 C878,278 884,292 902,292 H1034 C1046,292 1046,304 1034,304 H902 C884,304 878,318 860,318"/></g>')
    for x in (918, 948, 978, 1008):
        o.append(f'<circle cx="{x}" cy="298" r="12" fill="#ffe7a3" opacity="0.75"/>'
                 f'<circle cx="{x}" cy="298" r="5.5" fill="#ffcf4d" stroke="#d99a12"/>')
    o.append(_text(968, 328, T("(oder LED-Platine)", "(or LED board)"), 11, 400, "middle", "#6b7280"))
    o.append(_marker(5, 872, 214))
    o.append(_text(887, 218, T("Zuleitung nach S2", "Cut the lead after S2,"), 12.5))
    o.append(_text(887, 234, T("auftrennen, beide Adern", "both ends to J1"), 12.5))
    # battery holder: cells standing side by side, cell 1 on the right. Cells 1 and 2 solid,
    # cells 3 and 4 faded (optional). Ader 4 always goes to the minus of the last cell.
    cy0, cy1, pitch = 396, 492, 34
    cxs = [1013 - pitch * i for i in range(4)]
    fade = 0.38
    metal = lambda d, op=1.0: (f'<path d="{d}" fill="none" stroke="#c7ccd2" stroke-width="3" '  # noqa: E731
                               f'stroke-linejoin="round" opacity="{op}"/>')
    o.append(f'<rect x="{cxs[3] - 22}" y="382" width="{cxs[2] - cxs[3] + 40}" height="126" rx="6" fill="#1d1f23" '
             f'stroke="#000" stroke-dasharray="5 4" opacity="{fade}"/>')
    o.append(f'<rect x="{cxs[1] - 21}" y="382" width="{cxs[0] - cxs[1] + 42}" height="126" rx="6" fill="#1d1f23" '
             'stroke="#000"/>')
    for i, cx in enumerate(cxs):
        op = 1.0 if i < 2 else fade
        plus_top = i % 2 == 0
        g_ = [f'<rect x="{cx - 13}" y="{cy0}" width="26" height="{cy1 - cy0}" rx="5" fill="url(#cellv)"/>']
        gy = cy0 if plus_top else cy1 - 12
        g_.append(f'<rect x="{cx - 13}" y="{gy}" width="26" height="12" fill="#c9a24a"/>')
        ny = cy0 - 6 if plus_top else cy1
        g_.append(f'<rect x="{cx - 5}" y="{ny}" width="10" height="6" rx="1.5" fill="url(#metal)"/>')
        g_.append(_text(cx, (cy0 + 10) if plus_top else (cy1 - 3), "+", 12, 800, "middle", "#3a2e10"))
        g_.append(_text(cx, (cy1 - 4) if plus_top else (cy0 + 13), "−", 13, 800, "middle", "#e8eaed"))
        lab = T("AA 1,5 V", "AA 1.5 V") if i < 2 else "optional"
        g_.append(_text(cx + 4, (cy0 + cy1) / 2, lab, 10.5, 600, "middle", "#e8eaed",
                        f' transform="rotate(-90 {cx + 4} {(cy0 + cy1) / 2})"'))
        o.append(f'<g opacity="{op}">' + ''.join(g_) + '</g>')
    o.append(metal(f"M{cxs[0]},{cy1} V501 H{cxs[1]} V498"))                    # cell 1 minus to cell 2 plus
    o.append(metal(f"M{cxs[1]},{cy0} V387 H{cxs[2]} V390", fade))              # cell 2 minus to cell 3 plus
    o.append(metal(f"M{cxs[2]},{cy1} V501 H{cxs[3]} V498", fade))              # cell 3 minus to cell 4 plus
    lines = [(T("Batteriefach", "Battery holder"), 12.5, 700, INK),
             (T("2, 3 oder 4 × AA in Reihe", "2, 3 or 4 × AA in series"), 12, 400, INK),
             (T("(2,2–6,4 V)", "(2.2–6.4 V)"), 12, 400, INK),
             (T("Blass: Zelle 3 und 4 optional.", "Faded: cells 3 and 4 optional."), 11.5, 600, "#4b5563"),
             (T("Ader 1 über S2 an Plus der", "Wire 1 via S2 to plus of the"), 11.5, 400, "#4b5563"),
             (T("ersten Zelle, Ader 4 immer an", "first cell, wire 4 always to"), 11.5, 400, "#4b5563"),
             (T("Minus der letzten Zelle.", "minus of the last cell."), 11.5, 400, "#4b5563"),
             (T("Zellenzahl: cells in der YAML.", "Cell count: cells in the YAML."), 11.5, 400, "#4b5563")]
    for k, (t, sz, wt, col) in enumerate(lines):
        o.append(_text(684, 398 + 17 * k + (4 if k >= 3 else 0), t, sz, wt, "start", col))
    w = lambda d, c, sw=4: f'<path d="{d}" fill="none" stroke="{c}" stroke-width="{sw}" stroke-linejoin="round" stroke-linecap="round"/>'  # noqa: E731
    o.append(w(f"M{cxs[0]},{cy0 - 6} V362 H1062 V150 H928", RED, 3.4))
    o.append(w(f"M{sx2},{ys['1']} H780 V150 H842", WIRES[1][0]))
    o.append(w(f"M{sx2},{ys['2']} H860", WIRES[2][0]))
    o.append(w(f"M{sx2},{ys['3']} H860", WIRES[3][0]))
    o.append(w(f"M{sx2},{ys['4']} H790 V372 H{cxs[1]} V{cy0}", WIRES[4][0]))
    for x, y in ((842, 150), (928, 150), (860, ys['2']), (860, ys['3'])):
        o.append(f'<circle cx="{x}" cy="{y}" r="4.5" fill="url(#sold)" stroke="#8d939b"/>')
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1080 684" role="img" '
            f'aria-label="{T("Platine v7 bestücken und anschließen, 2 bis 4 Zellen", "Board v7: assembly and wiring, 2 to 4 cells")}" {FONT}>\n'
            + "\n".join(o) + "\n</svg>\n")


# ---------------------------------------------------------------- candle presets

FIRMWARE = ROOT / "firmware" / "battery_light_switch"


def candle_presets():
    """Name and values of the five presets, read from base.yaml and the names of the current language."""
    base = (FIRMWARE / "base.yaml").read_text(encoding="utf-8")
    names = (FIRMWARE / f"names_{LANG}.yaml").read_text(encoding="utf-8")
    found = re.findall(r"name: \$\{(name_effect_\w+)\}\s+update_interval: 30ms\s+lambda: '[^{]*\{([^}]*)\}\);'", base)
    presets = []
    for key, values in found:
        name = re.search(rf'{key}: "([^"]+)"', names).group(1)
        presets.append((name, [float(v.strip().rstrip("f")) for v in values.split(",")]))
    if len(presets) != 5:
        raise SystemExit(f"expected 5 presets in base.yaml, found {len(presets)}")
    return presets


def candle_simulate(values, seconds, seed):
    """Same steps as candle_level() in candle.h, every 30 ms. Returns the levels and the number of dips."""
    strength, jitter, speed, dip_chance, dip_depth = values
    rnd = random.Random(seed)
    cur = tgt = base = 0.7
    hold, levels, dips = 0.0, [], 0
    for _ in range(int(seconds / 0.03)):
        base = min(max(base + (rnd.random() - 0.5) * 0.02, 0.45), 0.85)
        hold -= speed
        if hold <= 0.0:
            tgt = min(max(base + (rnd.random() - 0.5) * 2.0 * strength, 0.08), 1.0)
            hold = 3 + rnd.randrange(6)
            if rnd.random() < dip_chance:
                cur *= 1.0 - dip_depth
                dips += 1
        cur += (tgt - cur) * jitter
        levels.append(cur * cur)
    return levels, dips


def candle_svg():
    """Five small charts: simulated brightness of each preset over 6 s, with the dips per minute."""
    W, top, lab, ph, gap, x0, x1 = 720, 58, 18, 44, 10, 12, 708
    presets = candle_presets()
    H = top + len(presets) * (lab + ph + gap) + 14
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" role="img" '
           'font-family="system-ui, -apple-system, \'Segoe UI\', Roboto, sans-serif">',
           f'<rect width="{W}" height="{H}" fill="#ffffff"/>',
           f'<text x="{x0}" y="22" font-size="18" font-weight="700" fill="#191919">'
           f'{T("Kerzen-Presets: simulierte Helligkeit über 6 s", "Candle presets: simulated brightness over 6 s")}</text>',
           f'<text x="{x0}" y="42" font-size="13" fill="#666666">'
           f'{T("Anteil des Lichts ohne Effekt; Simulation der Firmware", "Share of the light without an effect; simulation of the firmware")}</text>']
    for k, (name, values) in enumerate(presets):
        per_minute = round(candle_simulate(values, 600, 1)[1] / 10)
        levels = candle_simulate(values, 6, 7)[0]
        y0 = top + k * (lab + ph + gap)
        yp, yb = y0 + lab, y0 + lab + ph
        out.append(f'<text x="{x0}" y="{y0 + 13}" font-size="13" fill="#191919"><tspan font-weight="700">{name}</tspan>'
                   f'<tspan fill="#666666">   {T("rund", "about")} {per_minute} {T("Einbrüche je Minute", "dips per minute")}</tspan></text>')
        out.append(f'<line x1="{x0}" y1="{yp}" x2="{x1}" y2="{yp}" stroke="#eeeeee"/>')
        out.append(f'<line x1="{x0}" y1="{yb}" x2="{x1}" y2="{yb}" stroke="#cccccc"/>')
        pts = " ".join(f"{x0 + (x1 - x0) * i / (len(levels) - 1):.1f},{yb - ph * v:.1f}" for i, v in enumerate(levels))
        out.append(f'<polyline points="{pts}" fill="none" stroke="#f47230" stroke-width="2" stroke-linejoin="round"/>')
    ya = top + len(presets) * (lab + ph + gap) - gap + 13
    for s in range(7):
        x = x0 + (x1 - x0) * s / 6
        anchor = "start" if s == 0 else ("end" if s == 6 else "middle")
        out.append(f'<text x="{x:.1f}" y="{ya}" font-size="12" fill="#666666" text-anchor="{anchor}">{s} s</text>')
    return "\n".join(out) + "\n</svg>\n"


OUTPUT = {"de": (ROOT / "docs" / "de", "schaltplan", "anschluss", "kerzen-presets"),
          "en": (ROOT / "docs", "schematic", "wiring", "candle-presets")}


def png(svg_file, png_file, page):
    """Screenshot of the SVG at twice its size, white background."""
    vb = [float(v) for v in svg_file.read_text(encoding="utf-8").split('viewBox="', 1)[1].split('"', 1)[0].split()]
    w, h = int(vb[2]), int(vb[3])
    page.set_viewport_size({"width": w, "height": h})
    page.goto(svg_file.as_uri())
    page.wait_for_load_state("networkidle")
    page.screenshot(path=str(png_file), full_page=False)


def main():
    global LANG
    written = []
    for lang, (folder, schematic, wiring, candle) in OUTPUT.items():
        LANG = lang
        folder.mkdir(parents=True, exist_ok=True)
        (folder / f"{schematic}.svg").write_text(pcb_svg(), encoding="utf-8")
        (folder / f"{wiring}.svg").write_text(wiring_svg(), encoding="utf-8")
        (folder / f"{candle}.svg").write_text(candle_svg(), encoding="utf-8")
        written += [folder / f"{schematic}.svg", folder / f"{wiring}.svg", folder / f"{candle}.svg"]
    with sync_playwright() as pw:
        b = pw.chromium.launch(executable_path="/usr/bin/google-chrome" if pathlib.Path("/usr/bin/google-chrome").exists() else None)
        page = b.new_page(device_scale_factor=2)
        for svg in written:
            png(svg, svg.with_suffix(".png"), page)
        b.close()
    for f in written:
        print(f.relative_to(ROOT), "+ .png")


if __name__ == "__main__":
    main()
