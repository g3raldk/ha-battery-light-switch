"""Flame of the wax LED candle: three soft tongues that wind upwards, on a stem that clamps on the light sleeve.
z = 0 is the pool floor of the candle. The stem is one piece with a single slot; two ribs opposite each other, 90 degrees
from the slot, grip the tip of the sleeve. For printing it stands on an adhesion disc that snaps off (see disc)."""
import numpy as np, manifold3d as m3
from manifold3d import Manifold, CrossSection, Mesh
from scipy.interpolate import PchipInterpolator as PI

# --- visible flame: radius over the height above the pool floor
PROFILE = [(0, 5.2), (3, 5.35), (7, 5.95), (11, 6.2), (15, 5.95), (19, 5.2), (23, 4.2), (27, 3.1), (31, 1.9), (34, .95), (36, .35)]
F0 = PI(*np.array(PROFILE).T); TOP = 36.0
SL, R1 = 8.2, 4.42                                 # length of the stem, radius below the cone that rests on the pool floor
# --- stem
FREE, WALL, FOOT = 3.35, .92, 4.40                 # free bore, wall, outer radius of the foot (hole in the shell 4.65)
RIB = {1: 3.15, 2: 3.075, 3: 3.00}                 # radius at the ribs, 3 = 6.00 mm across: the one that held best
DISC_R, DISC_T = 11.0, .37                         # adhesion disc, 0.36 mm printed: first layer 0.2 + 2 x 0.08
GAP, TAB_W, TAB_T = .5, 1.2, .21                   # tabs only in the first layer, so they snap off

def box(x0, x1, y0, y1, z0, z1): return Manifold.cube((x1 - x0, y1 - y0, z1 - z0)).translate((x0, y0, z0))
def hull(*a): return Manifold.batch_hull(list(a))
def revolve(pts, seg=160):
    p = np.array(pts, float); x, y = p.T
    return CrossSection([p if np.dot(x, np.roll(y, -1)) > np.dot(y, np.roll(x, -1)) else p[::-1]]).revolve(seg)
def smooth(a, b, z): t = np.clip((z - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)

N = 128; PHI = np.linspace(0, 2 * np.pi, N, endpoint=False)
def tongues(z):
    """Section at height z: centre and outline. Three tongues that wind by a third of a turn."""
    t = z / 36; w = smooth(2.5, 9, z)
    r = 0.95 * F0(min(z, 36))
    m = 0.22 * w * t ** 0.7 * (1 - 0.6 * smooth(30, 36, z))
    turn = np.radians(130) * t; mod = 1 + m * np.cos(3 * (PHI - turn))
    return (0.6 * w * t ** 2, 0.0), np.stack([r * mod * np.cos(PHI), r * mod * np.sin(PHI)], -1)

def rings_to_solid(rings, z, bottom, tip):
    """Closed solid from rings of points (counter-clockwise) at heights z, a bottom centre and a tip."""
    V = [np.array(bottom)[None]] + [np.c_[r, np.full(len(r), h)] for r, h in zip(rings, z)] + [np.array(tip)[None]]
    V = np.concatenate(V).astype(np.float32); n = len(rings[0]); F = []
    k = np.arange(n); k1 = (k + 1) % n
    F.append(np.stack([np.zeros(n, int), 1 + k1, 1 + k], -1))
    for i in range(len(rings) - 1):
        a, b = 1 + i * n, 1 + (i + 1) * n
        F.append(np.stack([a + k, a + k1, b + k1], -1)); F.append(np.stack([a + k, b + k1, b + k], -1))
    a, t = 1 + (len(rings) - 1) * n, len(V) - 1
    F.append(np.stack([a + k, a + k1, np.full(n, t)], -1))
    return Manifold(Mesh(V, np.concatenate(F).astype(np.uint32)))

def resample(outline, centre):
    """Outline points at the angles PHI seen from the centre."""
    p = np.asarray(outline) - centre; ang = np.arctan2(p[:, 1], p[:, 0]); rad = np.hypot(*p.T)
    o = np.argsort(ang); ang, rad = ang[o], rad[o]
    ang = np.r_[ang[-1] - 2 * np.pi, ang, ang[0] + 2 * np.pi]; rad = np.r_[rad[-1], rad, rad[0]]
    r = np.interp(np.where(PHI > np.pi, PHI - 2 * np.pi, PHI), ang, rad)
    return np.c_[centre[0] + r * np.cos(PHI), centre[1] + r * np.sin(PHI)]

def body(wall, nz=260):
    """The hollow flame with its cone, down to a little below the pool floor."""
    zs = np.linspace(0.5, TOP - 0.15, nz); sec = [tongues(z) for z in zs]
    cen = np.array([s[0] for s in sec]); outer = [np.asarray(c) + p for c, p in sec]
    solid = rings_to_solid(outer, zs, (0, 0, 0.5), (*tongues(TOP)[0], TOP + 0.15))
    lean = np.hypot(*np.gradient(cen, zs, axis=0).T); rin, zin = [], []        # cavity: each section offset inwards by the wall
    for z, c, p, l in zip(zs, cen, outer, lean):
        if z < 2.2: continue
        cs = CrossSection([p]).offset(-wall * np.sqrt(1 + l * l), m3.JoinType.Round, 2.0, 24)
        if cs.area() < 0.35: break
        q = max(cs.to_polygons(), key=lambda a: CrossSection([a]).area())
        rin.append(resample(q, c)); zin.append(z)
    r0 = np.hypot(*(rin[0] - cen[np.searchsorted(zs, zin[0])]).T); zr = np.linspace(1.0, zin[0], 8)[:-1]    # widens from the bore
    rin = [np.c_[(3.4 + (r0 - 3.4) * (h - 1.0) / (zin[0] - 1.0)) * np.cos(PHI), (3.4 + (r0 - 3.4) * (h - 1.0) / (zin[0] - 1.0)) * np.sin(PHI)] for h in zr] + rin
    zin = np.r_[zr, zin]
    cavity = rings_to_solid(rin, zin, (0, 0, zin[0]), (*cen[np.searchsorted(zs, zin[-1])], zin[-1] + 0.6))
    G, W = 3.075, .92; lead = G + .2                                                                         # cut off below -2.4
    o = [(0, -SL), (G + W, -SL), (G + W, -6.2), (R1, -2.4), (R1, -.8), (float(F0(0)), 0.0), (float(F0(0.8)) - .03, 0.8), (0, 0.8)]
    i = [(0, -20), (lead, -20), (lead, -SL), (G, -SL + .5 + 1.5 * (lead - G - .2)), (G, -6.2), (R1 - W, -2.4), (R1 - W, -.3), (3.4, 1.0), (3.39, 1.15), (0, 1.15)]
    return ((revolve(o) + solid) - (revolve(i) + cavity)) ^ box(-30, 30, -30, 30, -2.4, 60)

TN = 360; TH = np.arange(TN) * 2 * np.pi / TN
def bore(z, th, g):
    free = np.interp(z, [-8.2, -7.8, -5.0, -2.4], [FREE + .1, FREE, FREE, 3.5])
    h = np.interp(z, [-8.0, -7.2, -5.6, -4.8], [0, 1, 1, 0]); d = np.abs(np.abs((th + np.pi) % (2 * np.pi) - np.pi) - np.pi / 2) * FREE
    return free - (FREE - g) * h * np.interp(d, [.5, 1.1], [1, 0])
def loft(f, zs): return rings_to_solid([np.c_[f(z) * np.cos(TH), f(z) * np.sin(TH)] for z in zs], zs, (0, 0, zs[0]), (0, 0, zs[-1]))
def stem(g):
    z = np.unique(np.r_[np.arange(-8.2, -2.31, .1), -2.3])
    out = lambda h: np.interp(h, [-8.2, -7.4, -6.8, -5.0, -2.4], [FOOT, FOOT, FREE + WALL, FREE + WALL, 4.42]) * np.ones(TN)
    return loft(out, z) - loft(lambda h: bore(h, TH, g), np.r_[-9.0, z, -2.2])

def flame(wall=.84, grip=3, disc=False):
    """wall: 0.84 or 0.45 mm. grip: 1 to 3, marked with as many notches. disc: with the adhesion disc for printing."""
    F = body(wall); F += stem(RIB[grip])
    F -= hull(box(0, 9, -.5, .5, -20, -2.4), box(0, 9, -.05, .05, -20, -1.0))       # the one slot, steep roof
    if disc:   # 0.5 mm away from the foot, held by eight tabs one layer thick; bore and slot stay open
        D = Manifold.cylinder(DISC_T, DISC_R, DISC_R, 128) - Manifold.cylinder(2, FOOT + GAP, FOOT + GAP, 128).translate((0, 0, -1))
        for a in range(8): D += box(FOOT - .3, FOOT + GAP + .3, -TAB_W / 2, TAB_W / 2, 0, TAB_T).rotate((0, 0, 22.5 + 45 * a))
        F += D.translate((0, 0, -SL))
    for j in range(grip): F -= box(4.42 - .35, 6, -.35, .35, -2.3, -1.2).rotate((0, 0, 180 + 25 * (j - (grip - 1) / 2)))
    return F
