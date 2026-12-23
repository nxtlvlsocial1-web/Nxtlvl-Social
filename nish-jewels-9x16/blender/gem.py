"""Shared parts: a round brilliant-cut crystal, ball prongs, mesh joining and saving."""
import os, numpy as np
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "meshes")


def brilliant(r=1.0, table=.56, crown=.32, pav=.86, girdle=.05):
    """A 57-facet round brilliant, table up, girdle at z = 0. Flat facets: every face has its own corners."""
    c = lambda rad, n, off, z: np.stack([rad * np.cos((np.arange(n) + off) * 2 * np.pi / n), rad * np.sin((np.arange(n) + off) * 2 * np.pi / n), np.full(n, z)], 1)  # noqa: E731
    T = c(table, 8, 0, crown); S = c(.5 * (table + 1) * 1.02, 8, .5, crown * .52); G = c(1, 16, 0, girdle / 2); g = c(1, 16, 0, -girdle / 2); L = c(.26, 8, 0, -pav * .77); P = np.array([[0, 0, -pav]])
    tri = [(T[0], T[i], T[i + 1]) for i in range(1, 7)]
    for i in range(8):
        j = (i + 1) % 8; a, b, m = G[2 * i], G[(2 * i + 2) % 16], G[2 * i + 1]
        tri += [(T[i], S[i], T[j]), (S[i], T[i], a), (S[i], b, T[j]), (S[i], a, m), (S[i], m, b)]
        a, b, m = g[2 * i], g[(2 * i + 2) % 16], g[2 * i + 1]
        tri += [(a, L[i], m), (m, L[j], b), (m, L[i], L[j]), (L[i], P[0], L[j])]
    for i in range(16):
        j = (i + 1) % 16; tri += [(G[i], g[i], g[j]), (G[i], g[j], G[j])]
    v = np.array(tri).reshape(-1, 3) * r; f = np.arange(len(v)).reshape(-1, 3); n = np.cross(v[1::3] - v[::3], v[2::3] - v[::3]); ce = v.reshape(-1, 3, 3).mean(1)
    flip = np.sum(n * ce, 1) < 0; f[flip] = f[flip][:, ::-1]; n[flip] *= -1; n /= np.linalg.norm(n, axis=1, keepdims=True); return v, f, np.repeat(n, 3, 0)


def lathe(prof, n=48):
    """Turn a (radius, z) profile round the z axis."""
    p = np.asarray(prof, float); a = np.arange(n) * 2 * np.pi / n; v = np.stack([np.outer(p[:, 0], np.cos(a)), np.outer(p[:, 0], np.sin(a)), np.repeat(p[:, 1:2], n, 1)], 2).reshape(-1, 3)
    return shade(v, quads(len(p), n, wrap=True))


def ball(r, n=40):
    t = np.linspace(0, np.pi, n // 2 + 1); return lathe(np.stack([r * np.sin(t) + 1e-5, r * np.cos(t)], 1), n)


def quads(a, b, wrap=False):
    i, j = np.meshgrid(np.arange(a - 1), np.arange(b if wrap else b - 1), indexing="ij"); k = (j + 1) % b; p, q, r, s = i * b + j, i * b + k, (i + 1) * b + k, (i + 1) * b + j
    return np.concatenate([np.stack([p, q, r], -1).reshape(-1, 3), np.stack([p, r, s], -1).reshape(-1, 3)])


def shade(v, f, out=None):
    """Smooth normals, faces turned to agree with them (outward from `out`, by default the middle)."""
    g = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]); c = v[f].mean(1)
    if np.sum(g * (c - (v.mean(0) if out is None else out))) < 0:
        f = f[:, ::-1]; g = -g
    n = np.zeros_like(v)
    for k in range(3):
        np.add.at(n, f[:, k], g)
    return v, f, n / (np.linalg.norm(n, axis=1, keepdims=True) + 1e-12)


def move(m, t, R=None):
    v, f, n = m; return (v if R is None else v @ np.asarray(R).T) + np.asarray(t), f, n if R is None else n @ np.asarray(R).T


def join(ms):
    o = np.cumsum([0] + [len(m[0]) for m in ms]); return np.concatenate([m[0] for m in ms]), np.concatenate([m[1] + k for m, k in zip(ms, o)]), np.concatenate([m[2] for m in ms])


def save(name, m):
    os.makedirs(OUT, exist_ok=True); np.savez_compressed(os.path.join(OUT, name + ".npz"), v=m[0].astype(np.float32), f=m[1].astype(np.int32), n=m[2].astype(np.float32)); print(name, len(m[0]), "verts")
