"""Wax LED candle for the HA Battery Light Switch: all printed parts (mm, z = 0 is the table). The flame is in flame.py.
Run `python3 model.py` to write the STL files into stl/. Needs numpy, scipy, scikit-image, trimesh, manifold3d.
Sizes marked NOMINAL are dealer or plan values of bought parts."""
import numpy as np, trimesh, manifold3d as m3, flame as flm
from manifold3d import Manifold, CrossSection, Mesh

# --- body
H, RO, WALL = 150.0, 41.0, 2.4   # H = highest point of the rim
RI = RO - WALL                    # lower part, carries deck and lid
THIN = 1.26                       # glowing walls: 3 lines of 0.42 mm
RT = RO - THIN
ZF = 123.5                        # pool floor
HOLE_R = 4.65                     # tube for flame stem and LED
LOW_R, ZS = 6.6, 113.2            # wider part of the tube around the body LED, ends at ZS
TUBE_R = 7.9
Z1, Z2 = 100.0, 114.5             # window of the hollow ring towards the body LED
S37 = np.tan(np.radians(37))
def bowl_under(r): return Z2 + (r - TUBE_R) * S37        # 37 deg slope = 53 deg overhang, hidden
# Glow profile: the wall grows towards the bottom, so the light fades out evenly (fitted with fit3.py)
GLOW_Z = [43.0, 48.0, 52.0, 56.0, 61.0, 67.0, 73.0, 80.0, 88.0, 96.0, 104.0, 112.0, 120.0, 140.0]
GLOW_T = [3.50, 3.50, 4.45, 7.35, 8.45, 7.40, 6.65, 5.00, 4.20, 3.60, 2.85, 2.05, 1.35, 1.35]
FLOOR = [(TUBE_R, Z1), (15.0, 92.5), (24.0, 73.0), (31.0, 58.7), (37.0, 50.4), (46.0, 41.4)]   # top of the light room floor (r, z)
UNDER = [(39.2, 46.0), (26.0, 59.2), (19.0, 70.5), (9.4, 93.2), (LOW_R, 96.0)]                 # its underside, 45 deg or steeper: prints without supports
# --- bought parts (NOMINAL)
HOLD = (57.0, 47.0, 15.0)         # battery holder 3 x AA, open; with cells 16.5 high (measured)
HOLD_Y = 16.0                     # its two countersunk 3.2 mm holes: 32 mm apart, across the cells, centred
CELL_D, CELL_L = 14.5, 50.5
PCB = (29.5, 21.2, 1.6)           # x, y, t from carrier/geometry.json
PCB_Z = 32.0                      # lower edge of the upright board
PCB_Y = 5.4                       # back face of the board
HDR, XIAO_T = 2.5, 1.0
# --- insert
DECK_Z, DECK_T, DECK_R = 21.0, 3.0, 36.5
SCREW_R = 32.0
TIP_R, TIP_Z = 3.25, 121.0       # printed 0.3 mm smaller in diameter (measured on the first print: 6.0 -> 5.7)
BODY_Z, BODY_Y = 101.0, 0.0       # seat of the body LED, centred
SLV_Z, SLV_R, SLV_W = 96.0, 5.7, .84   # light sleeve: shoulder on the tower, outer radius, wall
WIRE = [(2.5, 3.0), (-2.5, 3.0)]  # leads of the flame LED pass the body LED here
SEAT_GAP = 0.1

def cyl(r, z0, z1, x=0, y=0, r2=None, seg=96):
    return Manifold.cylinder(z1 - z0, r, r if r2 is None else r2, seg).translate((x, y, z0))
def box(x0, x1, y0, y1, z0, z1):
    return Manifold.cube((x1 - x0, y1 - y0, z1 - z0)).translate((x0, y0, z0))
def poly(pts):
    p = np.array(pts, float); x, y = p.T
    return CrossSection([p if np.dot(x, np.roll(y, -1)) > np.dot(y, np.roll(x, -1)) else p[::-1]])
def revolve(pts, seg=192):
    return poly(pts).revolve(seg)
def hull(*a): return Manifold.batch_hull(list(a))
def sector(r, a0, a1, z0, z1):
    t = np.radians(np.linspace(a0, a1, 24))
    p = [(0, 0)] + [(r * np.cos(x), r * np.sin(x)) for x in t]
    return CrossSection([np.array(p)]).extrude(z1 - z0).translate((0, 0, z0))

# ---------------------------------------------------------------- shell
import wax
def ring_cavity(base):
    """Light room: hollow ring around the LED. Its outer wall follows the wax surface with the thickness of GLOW_T."""
    from scipy.interpolate import PchipInterpolator as PI_
    th = np.linspace(-np.pi, np.pi, 720, endpoint=False); z0 = -4; zg = np.arange(base.shape[1]) + z0
    rw = RO + base - PI_(GLOW_Z, GLOW_T)(np.clip(zg, GLOW_Z[0], GLOW_Z[-1])); fr, fz = np.array(FLOOR).T
    rz = lambda z: np.array([np.interp(zz, zg, rw[i]) for i, zz in enumerate(np.broadcast_to(z, (720,)))])
    rt = rz(bowl_under(40.0)); rb = np.full(720, 35.5)
    for _ in range(12): rt = rz(bowl_under(rt)); rb = .5 * rb + .5 * rz(np.interp(rb, fr, fz))
    P = [(np.full(720, TUBE_R), np.full(720, Z1)), (np.full(720, TUBE_R), np.full(720, Z2))]
    zt, zb = bowl_under(rt), np.interp(rb, fr, fz)
    for t in np.linspace(0, 1, 60): z = zt + (zb - zt) * t; r = rz(z); r[...] = np.where(t == 0, rt, np.where(t == 1, rb, r)); P.append((r, z))
    for q in FLOOR[-2:0:-1]: P.append((np.full(720, q[0]), np.full(720, q[1])))
    P = P[::-1]; R = np.array([p[0] for p in P]).T; Z = np.array([p[1] for p in P]).T; n = R.shape[1]; nt = 720
    V = np.stack([R * np.cos(th)[:, None], R * np.sin(th)[:, None], Z], -1).reshape(-1, 3)
    i, j = np.meshgrid(np.arange(nt), np.arange(n), indexing="ij"); i2 = (i + 1) % nt; j2 = (j + 1) % n
    a, b, c, d = i * n + j, i2 * n + j, i2 * n + j2, i * n + j2
    F = np.concatenate([np.stack([a, b, c], -1).reshape(-1, 3), np.stack([a, c, d], -1).reshape(-1, 3)])
    M = Manifold(Mesh(V.astype(np.float32), F.astype(np.uint32)))
    return M if M.volume() > 0 else Manifold(Mesh(V.astype(np.float32), F[:, ::-1].astype(np.uint32)))
_C = {}
def shell_solid(variant):
    if variant not in _C: _C[variant] = wax.build(variant, ZF)
    return _C[variant]
def shell_mesh(variant):
    W, base = shell_solid(variant)
    W -= revolve([(0, -1), (RI, -1), (RI, 50), *UNDER, (LOW_R, ZS), (HOLE_R, ZS + LOW_R - HOLE_R), (HOLE_R, ZF - .9), (HOLE_R + 1.4, ZF + .5), (0, ZF + .5)], 360)
    foot = revolve([(RI - .01, -1), (RI + .6, -1), (RI + .6, 0), (RI, .6), (RI - .01, .6)]) + revolve([(39.9, -1), (60, -1), (60, .8), (41.6, .8), (40.8, 0), (39.9, 0)]) ^ cyl(60, -1, .8)
    return W - ring_cavity(base) - foot
def seat_z(r): return DECK_Z + DECK_T + (DECK_R - r)     # 45 deg cone seat between shell and deck
LUG = 8.0; TWIST = 19.0
def shell(variant="runs"):
    S = shell_mesh(variant); g = SEAT_GAP * 2 ** .5
    S += revolve([(RI + .5, seat_z(RI + .5) + g), (RI + .5, 28.5), (33.8, 28.5), (33.8, seat_z(33.8) + g)])
    boss = revolve([(RI + .5, seat_z(RI + .5) + g), (27, seat_z(27) + g), (27, 42), (RI + .5, 42)]) ^ box(-5.5, 5.5, 0, 60, 0, 60)
    boss = boss - cyl(1.3, 20, seat_z(SCREW_R) + 9.5, 0, SCREW_R, seg=32)   # pilot hole, 45 deg underside
    S += boss + boss.rotate((0, 0, 180))
    for k in range(4):                                   # four lugs of the lid bayonet, two with a snap ridge
        L = revolve([(RI + .4, 2.8), (36.8, 4.8), (36.8, 6.0), (RI + .4, 8.0)]) ^ sector(60, -LUG, LUG + 2.3, 0, 12)
        L += revolve([(RI + .4, 2.8), (36.8, 4.8), (36.8, 10.5), (RI + .4, 10.5)]) ^ sector(60, -LUG - 2.5, -LUG, 0, 12)  # end stop
        if k % 2 == 0:
            a_ = np.radians(8.55); L += cyl(.8, 4.4, 6.4, 37.05 * np.cos(a_), 37.05 * np.sin(a_), seg=32)
        S += L.rotate((0, 0, 90 * k))
    return S
# ---------------------------------------------------------------- flame (flame.py)
def flame(wall=.84, grip=3, disc=False):
    """Flame in its place: pushed from above over LED 1 and the sleeve tip, its cone rests on the pool floor."""
    return flm.flame(wall, grip, disc).translate((0, 0, ZF))
# ---------------------------------------------------------------- insert
def insert():
    z0, z1 = DECK_Z, DECK_Z + DECK_T
    D = cyl(DECK_R - .5, z0, z0 + .5, r2=DECK_R) + cyl(DECK_R, z0 + .5, z1)
    D += revolve([(DECK_R, z1 - .01), (33.9, seat_z(33.9)), (32.6, seat_z(33.9)), (32.6, z1 - .01)])
    pad = revolve([(DECK_R, z1 - .01), (27.2, seat_z(27.2)), (26, seat_z(27.2)), (22, z1 - .01)]) ^ box(-5.2, 5.2, 0, 60, 0, 60)
    D += pad + pad.rotate((0, 0, 180))
    for s in (1, -1): D -= cyl(1.75, 0, 60, 0, s * SCREW_R, seg=32)
    for s in (1, -1): D -= cyl(1.8, 0, 40, 0, s * HOLD_Y, seg=48)              # M3 x 8 countersunk for the battery holder, nut on top; printed about 3.4
    for a_ in (8.55, 188.55): D -= cyl(1.5, 0, 40, 37.2 * np.cos(np.radians(a_)), 37.2 * np.sin(np.radians(a_)), seg=32)   # lets the deck pass the snap ridges
    D -= cyl(3.2, 0, 23.0 + 5, 29.2, 0) + cyl(3.2, 0, 28, -29.2, 0)            # battery wires, either end
    x1 = PCB[1] / 2 + .2; px = 14.2; zt = PCB_Z + PCB[0] + 5
    M = box(-px, px, -2, 2, z1 - .5, zt)                                       # back plate
    M += hull(box(-px, px, -7, -2, z1 - .5, z1), box(-px, px, -2.1, -2, z1, z1 + 8))
    for s in (1, -1):
        a, b = sorted((s * (x1), s * px)); M += box(a, b, 2, 9.0, z1 - .5, zt)
        a, b = sorted((s * (x1 - 1.45), s * (x1 + .1))); M += box(a, b, 2, PCB_Y, z1 - .5, zt)
        a, b = sorted((s * (x1 - 1.25), s * (x1 + .1))); M += box(a, b, PCB_Y + PCB[2] + .4, 9.0, PCB_Z - 2.5, zt)
    M += hull(box(-x1 - .1, x1 + .1, 1.9, 8.2, PCB_Z - 2, PCB_Z), box(-x1 - .1, x1 + .1, 1.9, 2, PCB_Z - 8.3, PCB_Z))   # board rest
    M -= box(x1 - 1.6, 30, 7.15, 20, PCB_Z + 8.9 - 6.8, PCB_Z + 8.9 + 6.8)    # room for the USB plug
    M -= box(-30, 30, -5, 30, 0, z0)
    M -= cyl(1.3, 0, 8.6, seg=32).rotate((-90, 0, 0)).translate((x1 - .75, -.6, PCB_Z + PCB[0] + .3 + 1.6))           # locking screw
    T = hull(box(-px, px, -2, 2, zt - 1, zt), box(-5.5, 5.5, -5.5, 2.8, 86, SLV_Z - 2)) + hull(box(-5.5, 5.5, -5.5, 2.8, SLV_Z - 3, SLV_Z - 2), cyl(SLV_R, SLV_Z - .6, SLV_Z) ^ box(-9, 9, -9, 2.8, 90, 99))
    T += hull(box(-4.2, 4.2, -4, 2.8, SLV_Z - 1.7, SLV_Z - 1.6), cyl(4.75, SLV_Z - .1, SLV_Z)) + cyl(4.75, SLV_Z - .1, BODY_Z - .4) + cyl(4.75, BODY_Z - .4, BODY_Z, r2=4.35)                        # neck, carries the light sleeve
    for a_ in (90, 210, 330): T += cyl(.35, SLV_Z - .2, BODY_Z - .8, 4.6 * np.cos(np.radians(a_)), 4.6 * np.sin(np.radians(a_)), seg=16)   # crush ribs
    for x in (-1.27, 1.27): T -= cyl(.65, 90, BODY_Z + 1, x, BODY_Y, seg=24) + cyl(.65, BODY_Z - .6, BODY_Z + .01, x, BODY_Y, r2=1.05, seg=24)   # leads of the 3 mm LED
    for x, y in WIRE: T -= cyl(.95, 88, BODY_Z + 1, x, y, seg=24)                                             # grooves for the wires of the flame LED
    T -= hull(box(-3, 3, -.9, 9, 78, 92), box(-.4, .4, -.9, 9, 78, 95))                                       # solder window
    M += T
    M -= box(-2.6, 2.6, 1.0, 9, 66, 79)                                        # wire groove
    return D + M
SLV_FIT = {1: .06, 2: 0.0, 3: -.06}   # loose, normal, tight: marked with 1, 2 or 3 notches at the lower edge
def sleeve(fit=2, mark=False):
    """Thin white tube around the body LED: lights evenly all around, carries the flame LED on its tip and holds the flame.
    Bore fitted to the printed neck (9.2 mm, 9.4 mm over a rib): the tube bends slightly over the three ribs and grips."""
    d = SLV_FIT[fit]; z = SLV_Z + .05; ri = 4.82 + d; R = ri + .86; a, b = ri, ri - .07; zc = 111.5 + R - TIP_R
    o = [(a + .3, z), (R, z), (R, 111.5), (TIP_R, zc), (TIP_R, TIP_Z - .4), (TIP_R - .25, TIP_Z), (2.0, TIP_Z), (2.0, zc - .35), (ri, zc - .35 - (ri - 2.0)), (ri, 101.6), (b, 100.9), (b, 100.2), (a, z + .6)]
    S = revolve(o, 128)
    if mark:
        for k in range(fit): S -= box(0, 9, -.5, .5, 90, z + 1.2).rotate((0, 0, 270 + 40 * (k - (fit - 1) / 2)))
    return S
# ---------------------------------------------------------------- lid: bayonet with a wedge
# The shell has four lugs (section see shell(), -8..10.3 deg), end stops at -10.5..-8 deg,
# snap pins on lugs 0 and 2 at 8.55 deg. Each lid tab is a C that takes a lug; turning on, the C narrows,
# so the lug is clamped between hook and jaw. The tabs end before the battery holder corners (about 34 deg).
LUG_K = 2.0 / 2.2
def lug_top(r): return 6.0 + (r - 36.8) * LUG_K
def lug_bot(r): return 4.8 - (r - 36.8) * LUG_K
LID_TAB, LID_A0, LID_TURN = 19.5, -7.6, 20.0      # tab length, leading end when closed, turn from inserting to closed
LID_GRIP = {1: -.10, 2: -.20, 3: -.30}           # interference per side at the closed position, mm: light, medium, firm
def lid_open(u, final):
    """Opening of the C at u degrees behind the leading end: wide mouth, free run, then the wedge."""
    return float(np.interp(u, [-2, 0, 2.5, 6, 17.9, LID_TAB + 2], [1.2, 1.2, .55, .55, final, final - .12]))
def lid_tab(final):
    a0, a1 = LID_A0, LID_A0 + LID_TAB
    T = revolve([(34.6, 2.0), (38.3, 2.0), (38.3, 9.6), (34.6, 9.6)], 1440) ^ sector(60, a0, a1, 0, 12)
    T -= revolve([(35.9, 4.05), (37.6, 4.05), (37.6, 6.75), (35.9, 6.75)], 1440) ^ sector(60, a0 - 1, a1 + 1, 0, 12)   # room for the snap pins
    S = []
    for u in np.arange(-1.0, LID_TAB + 1.01, .25):
        d = lid_open(u, final); t = np.radians(a0 + u)
        sec = [(37.2, lug_bot(37.2) - d), (39.6, lug_bot(39.6) - d), (39.6, lug_top(39.6) + d), (37.2, lug_top(37.2) + d)]
        S.append(np.array([(r * np.cos(t), r * np.sin(t), z) for r, z in sec]))
    W = Manifold.batch_boolean([Manifold.hull_points(np.vstack(S[i:i + 2])) for i in range(len(S) - 1)], m3.OpType.Add)
    return T - W
def lid(grip=2, turn=0.0, mark=True):
    """Bottom lid: four long tabs that clamp on the lugs, a coin slot right through, arrow for the closing direction."""
    L = cyl(RI - .8, .6, 1.1, r2=RI - .3) + cyl(RI - .3, 1.1, 2.6)
    t = lid_tab(LID_GRIP[grip])
    for k in range(4): L += t.rotate((0, 0, 90 * k))
    L += hull(cyl(3.05, 2.0, 4.0, -12.05, 0, seg=40), cyl(3.05, 2.0, 4.0, 12.05, 0, seg=40))         # collar: the coin goes in 3.4 mm
    L -= hull(cyl(1.45, 0, 6, -12.05, 0, seg=32), cyl(1.45, 0, 6, 12.05, 0, seg=32))                  # coin slot, through
    if mark:   # engraved on the underside: arrow in the closing direction, 1 to 3 dots for the grip
        arc = revolve([(24.2, 0), (26.3, 0), (26.3, 1.1), (24.2, 1.1)], 360) ^ sector(40, 72, 118, -1, 2)
        a = np.radians([72, 72, 58]); r = [21.8, 28.7, 25.25]
        head = poly([(r[i] * np.cos(a[i]), r[i] * np.sin(a[i])) for i in range(3)]).extrude(1.1)
        L -= arc + head
        for k in range(grip):
            q = np.radians(250 + 6 * k); L -= cyl(.9, 0, 1.1, 25.25 * np.cos(q), 25.25 * np.sin(q), seg=24)
    return L.rotate((0, 0, turn))
# ---------------------------------------------------------------- bought parts
def parts():
    P = {}; zt = DECK_Z; zb = zt - HOLD[2]; a, b = HOLD[0] / 2, HOLD[1] / 2
    h = box(-a, a, -b, b, zb, zt) - box(-a + 2, a - 2, -b + 1.2, b - 1.2, zb - 1, zt - 2.0)
    P["holder"] = h
    cz = zt - 2.0 - CELL_D / 2
    P["cells"] = Manifold.batch_boolean([Manifold.cylinder(CELL_L, CELL_D / 2 , CELL_D / 2, 64, True).rotate((0, 90, 0)).translate((0, y, cz)) for y in (-15, 0, 15)], m3.OpType.Add)
    # board frame: board x -> z, board y -> x (USB edge y=0 at +x), board top -> +y
    bx = lambda x0, x1, y0, y1, h0, h1: box(PCB[1] / 2 - y1, PCB[1] / 2 - y0, PCB_Y + .15 + h0, PCB_Y + .15 + h1, PCB_Z + x0, PCB_Z + x1)
    t = PCB[2]; P["pcb"] = bx(0, PCB[0], 0, PCB[1], 0, t)
    pins = [(1.27, 2.92 + 2.54 * i) for i in range(7)] + [(16.51, 2.92 + 2.54 * i) for i in range(7)] + [(21.8, 7.97 + 2.52 * i) for i in range(4)] + [(27, 8), (27, 18.16)]
    P["joints"] = Manifold.batch_boolean([bx(x - .8, x + .8, y - .8, y + .8, -2.2, 0) for x, y in pins], m3.OpType.Add)
    P["headers"] = bx(.02, 2.52, 1.65, 19.43, t, t + HDR) + bx(15.26, 17.76, 1.65, 19.43, t, t + HDR)
    x0 = t + HDR; P["xiao"] = bx(0, 17.8, .04, 21.04, x0, x0 + XIAO_T)
    P["usb"] = bx(4.4, 13.4, -1.3, 6.0, x0 + XIAO_T, x0 + XIAO_T + 3.2)
    P["shield"] = bx(3.2, 14.6, 7.5, 17.5, x0 + XIAO_T, x0 + XIAO_T + 1.8)
    P["terminal"] = bx(18.4, 25.0, 6.6, 16.9, t, t + 8.6)
    P["resistor"] = bx(25.8, 28.2, 10, 16.2, t, t + 2.4)
    led = cyl(2.9, 0, 1) + cyl(2.5, 1, 6.1) + Manifold.sphere(2.5, 64).translate((0, 0, 6.1))
    P["led"] = led.translate((0, 0, TIP_Z)); P["led2"] = (cyl(1.9, 0, 1) + cyl(1.5, 1, 3.8) + Manifold.sphere(1.5, 48).translate((0, 0, 3.8))).translate((0, BODY_Y, BODY_Z))
    P["leads"] = Manifold.batch_boolean([box(x - .25, x + .25, -.25, .25, 112, TIP_Z) for x in (-1.27, 1.27)] + [box(x - .2, x + .2, -.2, .2, 84, BODY_Z) for x in (-1.27, 1.27)], m3.OpType.Add)
    scr = lambda L: cyl(1.5, 0, L, seg=32) + cyl(2.85, -2.0, 0, seg=32)
    P["screws"] = scr(16).translate((0, SCREW_R, DECK_Z)) + scr(16).translate((0, -SCREW_R, DECK_Z))
    nut = Manifold.cylinder(2.4, 3.18, 3.18, 6).translate((0, 0, DECK_Z + DECK_T))
    P["holder_screws"] = sum((q.translate((0, y, 0)) for y in (HOLD_Y, -HOLD_Y) for q in (cyl(1.5, DECK_Z - .3, DECK_Z + 6.3, seg=32), nut)), Manifold())
    P["r1"] = cyl(1.2, 70.8, 77.2, 4.4, 5.6, seg=32); P["r2"] = cyl(1.2, 70.8, 77.2, .8, 5.6, seg=32)     # series resistors 150 and 390 ohm
    P["lock"] = scr(10).rotate((90, 0, 0)).translate((PCB[1] / 2 - .6, 9.0, PCB_Z + PCB[0] + .3 + 1.6))
    return P
def to_tm(M):
    q = M.to_mesh(); return trimesh.Trimesh(np.asarray(q.vert_properties)[:, :3], np.asarray(q.tri_verts), process=False)
def row(parts, gap):
    """Several versions of one part next to each other."""
    n = len(parts); R = [M.translate((gap * (i - (n - 1) / 2), 0, 0)) for i, M in enumerate(parts)]
    return sum(R[1:], R[0])
def centred(M): b = M.bounding_box(); return M.translate((-(b[0] + b[3]) / 2, -(b[1] + b[4]) / 2, -b[2]))
def printable():
    """All parts in print position, lowest point on z = 0."""
    q = {"candle_shell": shell("runs").simplify(.015), "candle_insert": insert(),
         "candle_light_sleeve_3x": sum((sleeve(k, True).translate((22 * (k - 2), 0, 0)) for k in (1, 3)), sleeve(2, True)),
         "candle_lid_3x": row([lid(g) for g in (1, 2, 3)], 80),
         "candle_flame_tongues_thick_and_thin": row([centred(flm.flame(w, 3, True)) for w in (.84, .45)], 23)}
    return {n: M if "flame" in n else centred(M) for n, M in q.items()}
if __name__ == "__main__":
    import os; os.makedirs("stl", exist_ok=True)
    for n, M in printable().items():
        t = to_tm(M); t.merge_vertices(); t.export(f"stl/{n}.stl"); u = trimesh.load(f"stl/{n}.stl"); bb = np.ptp(u.bounds, axis=0)
        print(f"{n:36s} {M.status()} watertight {u.is_watertight} bodies {len(M.decompose())} {np.round(bb, 1)} mm, {M.volume() / 1000:.1f} cm3, {M.volume() / 1000 * 1.24:.0f} g, {len(u.faces)} triangles, {os.path.getsize(f'stl/{n}.stl') / 1e6:.1f} MB")
