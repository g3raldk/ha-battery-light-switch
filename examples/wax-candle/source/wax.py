"""Wax-like outer form of the candle: height field with lumps, folds, sagged spots and runs, rounded as a volume."""
import numpy as np
from scipy.ndimage import gaussian_filter, map_coordinates
from skimage.measure import marching_cubes
from manifold3d import Manifold, Mesh
RO, H = 41.0, 150.0
RAW = {}                       # untouched mesh for pictures
TH = np.linspace(-np.pi, np.pi, 1440, endpoint=False); DEG = np.degrees(TH)
def wrap(a): return (a + 180) % 360 - 180
# sagged spots of the rim: angle, width left, width right, depth. Unequal distances, spread around the candle.
STYLE = {
    "calm": dict(seed=3, sag=[(-95, 15, 26, 4.6), (-20, 22, 12, 3.0), (62, 13, 20, 5.0), (150, 30, 16, 3.8)], lumps=13, lump_h=(.5, 2.0), runs=[]),
    "runs": dict(seed=8, sag=[(-112, 14, 22, 4.8), (-58, 9, 13, 3.4), (18, 18, 12, 4.4), (84, 20, 26, 3.4), (163, 12, 19, 5.2)], lumps=15, lump_h=(.5, 2.2),
                 runs=[(-109, 58, 3.6, 2.3), (-101, 27, 2.8, 1.8), (-57, 35, 3.0, 2.0), (16, 74, 3.4, 2.4), (24, 22, 3.6, 1.8), (80, 18, 4.2, 1.5), (165, 47, 3.8, 2.4), (173, 24, 2.6, 1.7), (-150, 15, 3.4, 1.4)]),
}
def field(shape, sig, seed, amp, wrap0=False):
    g = np.random.default_rng(seed).normal(size=shape); f = gaussian_filter(g, sig, mode=["wrap" if wrap0 else "reflect"] + ["reflect"] * (len(shape) - 1)); return amp * f / f.std()
def ring(sig_deg, seed, amp): return field((1440,), (sig_deg * 4,), seed, amp, True)
def rim(style):
    q = STYLE[style]; g = np.random.default_rng(q["seed"]); h = np.full(1440, 147.0)
    for a, wl, wr, d in q["sag"]:
        x = wrap(DEG - a); h -= d * np.exp(-np.abs(x / np.where(x < 0, wl, wr)) ** 2.4)
    a = 0.0
    for _ in range(q["lumps"]):                                  # lumps of very different size and distance
        a += 360 / q["lumps"] * g.uniform(.35, 1.75); x = wrap(DEG - a); w = g.uniform(3.5, 12); h += g.uniform(*q["lump_h"]) * g.choice([1, 1, -.6]) * np.exp(-np.abs(x / w) ** 2)
    h += ring(1.6, q["seed"] + 50, .16)
    c = np.array([np.exp(-1j * TH) @ h / 720]); h -= .8 * (c.real * np.cos(TH) + -c.imag * np.sin(TH))[...]      # take out the tilt: no side lower as a whole
    return np.minimum(h + (H - h.max()), H)
def build(style, ZF, dx=.5):
    q = STYLE[style]; s = q["seed"]
    ax = np.arange(-47, 47 + dx, dx); az = np.arange(-4, H + 4, dx); X, Y = np.meshgrid(ax, ax, indexing="ij")
    R = np.hypot(X, Y); A = np.arctan2(Y, X); ia = (A + np.pi) / (2 * np.pi) * 1440
    pick = lambda f: map_coordinates(f, [ia], order=1, mode="grid-wrap")
    h = pick(rim(style)); crest = pick(37.6 + ring(9, s + 1, .7) + ring(3, s + 2, .35)); foot = pick(13.5 + ring(22, s + 3, 1.6))
    steep = pick(1.0 + ring(12, s + 4, .16)); fold = pick(ring(2.6, s + 5, 1.0)); fold2 = pick(ring(6, s + 6, 1.0))
    t = np.clip((R - foot) / (crest - foot), 0, 1) ** steep; g_ = t * t * (3 - 2 * t)
    T = ZF + (h - ZF) * g_
    T += 4 * t * (1 - t) * (.45 * fold + .75 * fold2)            # folds running down into the bowl
    T += field(X.shape, (5 / dx, 5 / dx), s + 7, .30) * np.clip((R - 8) / 8, 0, 1) * (t < 1)
    T -= np.clip(R - crest, 0, None) ** 2 * .10                  # outer shoulder of the lip
    # outer wall: theta x z map
    zs = np.arange(-4, H + 4, 1.0); n2 = lambda sa, sz, sd, am: field((720, len(zs)), (sa, sz), sd, am, True)
    up = np.clip((zs - 70) / 70, 0, 1)
    W = .42 + n2(16, 16, s + 10, .26) + n2(7, 9, s + 11, .12) + up * n2(9, 14, s + 12, .20)
    W += .9 * np.exp(-((zs - 141) / 7.0) ** 2) * (1 + .5 * ring(10, s + 13, 1.0)[::2, None])   # bulge below the lip
    W = np.clip(W, 0, 2.2); base = W.copy(); d2 = DEG[::2, None]; hh = rim(style)[::2, None]
    for k, (a, L, w, th) in enumerate(q["runs"]):                # wax runs, starting at the sagged spots
        g = np.random.default_rng(100 * s + k); zt = np.interp(a, DEG, rim(style)); ze = zt - L; u = np.clip((zt - zs) / L, 0, 1)
        path = a + g.uniform(-4, 4) * u + 1.6 * np.sin(u * g.uniform(3, 7) + g.uniform(0, 6)) * u
        wid = w * (1 + .9 * np.exp(-(zt - zs) / 6).clip(0, 1.4) + .28 * np.sin(u * g.uniform(5, 11) + 1) * u + .35 * np.exp(-((zs - ze - 4) / 3.4) ** 2))
        thick = th * (.62 + .18 * np.sin(u * g.uniform(4, 9)) + .62 * np.exp(-((zs - ze - 4.2) / 3.6) ** 2)) * np.clip((zs - ze) / 4.5, 0, 1) ** .8
        arc = np.radians(wrap(d2 - path)) * RO; W = np.maximum(W, W * .6 + thick * np.sqrt(np.clip(1 - (arc / wid) ** 2, 0, 1)) + 0 * W)
    iz = (az - zs[0]); V = np.empty((len(ax), len(ax), len(az)), np.float32)
    for k, z in enumerate(az):
        w_ = map_coordinates(W[:, min(int(round(iz[k])), len(zs) - 1)], [ia / 2], order=1, mode="grid-wrap")
        V[:, :, k] = np.minimum(np.clip(T - z, -3, 3), np.clip(RO + w_ - R, -3, 3))
    V = gaussian_filter(V, (.9 / dx, .9 / dx, .9 / dx))
    V[:, :, 0] = -3; V[np.abs(V) < 1e-4] = 1e-4
    v, f, _, _ = marching_cubes(V, 0.0, spacing=(dx,) * 3); v += [ax[0], ax[0], az[0]]
    RAW[style] = (v.copy(), f.copy())
    for F_ in (f, f[:, ::-1]):
        q_ = Mesh(v.astype(np.float32), F_.astype(np.uint32)); q_.merge(); M = Manifold(q_)
        if M.volume() > 0: break
    M = M.trim_by_plane((0, 0, 1), 0.0)
    return M, base
if __name__ == "__main__":
    import time
    for st in STYLE:
        t = time.time(); h = rim(st); m = lambda n_: [h[(np.arange(n_) + s) % 1440].mean() for s in range(0, 1440, 8)]
        print(st, "rim %.1f to %.1f mean %.1f | any half %.1f to %.1f | any third %.1f to %.1f" % (h.min(), h.max(), h.mean(), min(m(720)), max(m(720)), min(m(480)), max(m(480))))
        M, b = build(st, 123.5); print(M.status(), round(M.volume() / 1000, 1), M.num_tri(), np.round(M.bounding_box(), 1), round(time.time() - t, 1), "s")
