"""Jewellery bodies as signed distance fields, meshed with marching cubes. Normals come from the field itself, so
mirror gold reflects cleanly. Units: 1 = the ring face's radius. x right, y up the finger, z out of the face."""
import os, sys
import numpy as np
from skimage import measure
from scipy.ndimage import gaussian_filter, map_coordinates

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "meshes")


def smin(a, b, k):
    h = np.clip(.5 + .5 * (b - a) / k, 0, 1)
    return b + (a - b) * h - k * h * (1 - h)


def tube(P, pts, rad, sz=1.0):
    """Union of round cones along a path; sz squashes the section in z."""
    q = np.stack([P[0], P[1], P[2] / sz], 0); d = np.full(P[0].shape, 9., np.float32)
    c = pts.copy(); c[:, 2] /= sz
    for i in range(len(c) - 1):
        a, b = c[i], c[i + 1]; ab = b - a; l2 = float(ab @ ab) + 1e-12
        h = sum((q[j] - a[j]) * ab[j] for j in range(3)) / l2
        h = np.clip(h, 0, 1)
        e = np.sqrt(sum((q[j] - a[j] - h * ab[j]) ** 2 for j in range(3))) - (rad[i] + h * (rad[i + 1] - rad[i]))
        np.minimum(d, e, out=d)
    return d * min(1, sz)


def band(P, cz, R, a0, a1, w, t, y0, tip=.16, sgn=1):
    """A flat-oval band in the xz plane, from angle a0 to a1 off the top; w, t, y0 are functions of the angle."""
    x, y, z = P[0] * sgn, P[1], P[2] - cz
    a = np.arctan2(x, z); rho = np.hypot(x, z)
    ac = np.clip(a, a0, a1)
    end = np.sqrt(np.clip(1 - np.clip((ac - (a1 - tip)) / tip, 0, 1) ** 2, .0004, 1))
    W, T_ = w(ac) * end, t(ac) * (end ** .5)
    u, v = (rho - R) / T_, (y - y0(ac)) / W
    n = 2.5
    k = (np.abs(u) ** n + np.abs(v) ** n + 1e-9) ** (1 / n)
    d = (k - 1) * np.minimum(W, T_)
    off = np.abs(a - ac) * rho
    return np.sqrt(np.maximum(d, 0) ** 2 + off ** 2) + np.minimum(d, 0)


def grid(lo, hi, h):
    ax = [np.arange(lo[i], hi[i], h, dtype=np.float32) for i in range(3)]
    return ax, np.meshgrid(*ax, indexing="ij")


def wind(v, f, n):
    """True when the faces already point the way the field does."""
    g = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]])
    return (np.sum(g * n[f[:, 0]], 1) > 0).mean() > .5


def mesh(d, ax, h, name, soft=.022):
    d = gaussian_filter(np.clip(d, -.3, .3), soft / h)  # a polished casting has no hard seams
    v, f, _, _ = measure.marching_cubes(d, 0)
    g = np.gradient(d); n = np.stack([map_coordinates(c, v.T, order=1) for c in g], 1)
    n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-9
    v = v * h + np.array([a[0] for a in ax])
    os.makedirs(OUT, exist_ok=True)
    np.savez_compressed(os.path.join(OUT, name + ".npz"), v=v.astype(np.float32), f=(f if wind(v, f, n) else f[:, ::-1]).astype(np.int32), n=n.astype(np.float32))
    print(name, len(v), "verts")


# Fitted to the product photo by blender/fit.py
MUSE = dict(ys=1.167, bend=.117, cz=-.84, R=.973, ht=.39, ph=-13.8, w0=.624, w1=.17, t1=.082, gap=17.9, zs=.8, off=.005, gapr=.1, tk=.134)


def sculpt_muse_field(P, m):
    from scipy.interpolate import PchipInterpolator as PI
    bend = lambda x: -m["bend"] * x ** 2  # noqa: E731  the face follows the finger
    th = np.radians(np.array([48, 70, 100, 130, 155, 175, 192, 206, 216]) + m["ph"])
    r = np.array([.055, .06, .075, .10, .15, .22, .29, .34, .36]); r = .055 + (r - .055) * (m["ht"] - .055) / .305
    s = np.linspace(0, 1, len(th)); ss = np.linspace(0, 1, 60)
    T, R = PI(s, th)(ss), PI(s, r)(ss)
    Q = [P[0], P[1] / m["ys"], P[2]]  # the face is a tall oval

    def lobe(sg, grow, dz, sz):
        rho = 1 - R
        pts = np.stack([sg * rho * np.cos(T), sg * rho * np.sin(T), np.zeros_like(T)], 1)
        pts[:, 2] = bend(pts[:, 0]) + dz
        return tube(Q, pts, R + grow, sz)

    d = None
    for sg in (1, -1):
        L = smin(lobe(sg, -.012, .03, m["zs"] + .06), lobe(sg, .012, -.13, m["zs"] - .08), .035)
        d = L if d is None else np.minimum(d, L)
    lerp = lambda a, A, B: np.interp(a, A, B).astype(np.float32)  # noqa: E731
    A = np.radians([58, 75, 95, 120, 150, 168]); w0, w1 = m["w0"], m["w1"]
    for sg in (1, -1):
        b = band(P, m["cz"], m["R"], np.radians(56), np.radians(180 - (m["gapr"] if sg > 0 else m["gap"])),
                 lambda a: lerp(a, A, [w0, .5 * w0 + .5 * w1, .2 * w0 + .8 * w1, w1, w1, w1]),
                 lambda a: lerp(a, A, [m["tk"], .5 * (m["tk"] + m["t1"]) + .01, m["t1"] + .01, m["t1"], m["t1"], m["t1"]]),
                 lambda a: lerp(a, A, [-m["off"] * sg, -.6 * m["off"] * sg, 0, 0, 0, 0]), sgn=sg)
        d = smin(d, b, .10)
    return d


def sculpt_muse(h=.02, m=None):
    ax, P = grid((-1.25, -1.6, -2.1), (1.25, 1.6, .6), h)
    mesh(sculpt_muse_field(P, m or MUSE), ax, h, "sculpt_muse")


if __name__ == "__main__":
    h = float(sys.argv[2]) if len(sys.argv) > 2 else .02
    globals()[sys.argv[1]](h)
