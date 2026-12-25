"""blender -b --python clouds.py -- : grows a few storm clouds into ../assets/clouds/*.vdb (our own, no licence needed)."""
import os, sys, numpy as np, openvdb as vdb
O = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "clouds"); os.makedirs(O, exist_ok=True)


def lattice(shape, cell, seed, kind):   # trilinear value noise, or billowy (inverted Worley) noise; float32 grid
    r = np.random.default_rng(seed); n = [int(np.ceil(s / cell)) + 2 for s in shape]; ax = [np.arange(s, dtype=np.float32) / cell for s in shape]
    if kind == "value":
        g = r.random([k + 1 for k in n]).astype(np.float32); i = [a.astype(int) for a in ax]; f = [(a - b) for a, b in zip(ax, i)]; f = [q * q * (3 - 2 * q) for q in f]; out = 0
        for dx in (0, 1):
            for dy in (0, 1):
                for dz in (0, 1): out = out + g[np.ix_(i[0] + dx, i[1] + dy, i[2] + dz)] * (f[0] if dx else 1 - f[0])[:, None, None] * (f[1] if dy else 1 - f[1])[None, :, None] * (f[2] if dz else 1 - f[2])[None, None, :]
        return out
    p = r.random([*[k + 2 for k in n], 3]).astype(np.float32); i = [a.astype(int) + 1 for a in ax]; f = [(a - b + 1) for a, b in zip(ax, i)]; best = np.full(shape, 9, np.float32)
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1):
            for dz in (-1, 0, 1):
                q = p[np.ix_(i[0] + dx, i[1] + dy, i[2] + dz)]; d = (q[..., 0] + dx - f[0][:, None, None]) ** 2 + (q[..., 1] + dy - f[1][None, :, None]) ** 2 + (q[..., 2] + dz - f[2][None, None, :]) ** 2; np.minimum(best, d, out=best)
    return 1 - np.sqrt(best)


def tiled(shape, cell, seed, n=160):   # periodic billowy noise, repeated over the grid
    m = max(2, round(n / cell)); c = n / m; r = np.random.default_rng(seed); p = r.random((m, m, m, 3)).astype(np.float32); a = np.arange(n, dtype=np.float32) / c; i = a.astype(int); f = a - i; best = np.full((n, n, n), 9, np.float32)
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1):
            for dz in (-1, 0, 1):
                q = p[np.ix_((i + dx) % m, (i + dy) % m, (i + dz) % m)]; np.minimum(best, (q[..., 0] + dx - f[:, None, None]) ** 2 + (q[..., 1] + dy - f[None, :, None]) ** 2 + (q[..., 2] + dz - f[None, None, :]) ** 2, out=best)
    t = 1 - np.sqrt(best); return np.tile(t, [-(-k // n) for k in shape])[:shape[0], :shape[1], :shape[2]]


def billow(shape, cell, seed, o=6, g=.56):
    out, a, t = 0, 1, 0
    for k in range(o): c = max(3.4, cell / 2.1 ** k); out = out + tiled(shape, c, seed + k, 160 if c < 26 else round(4 * c)) * a; t += a; a *= g
    return out / t


def cloud(name, shape, blobs, seed, dense=1.0, edge=.06, rough=.46, base=None):   # blobs: (x, y, z, r) in units of the longest side
    N = max(shape); X, Y, Z = [np.arange(s, dtype=np.float32) / N for s in shape]; wx, wy, wz = [(lattice(shape, N * .16, seed + 50 + i, "value") - .5) * .10 for i in range(3)]; f = np.full(shape, -1, np.float32)
    for x, y, z, r in blobs:
        d = 1 - np.sqrt((X[:, None, None] + wx - x) ** 2 + (Y[None, :, None] + wy - y) ** 2 + ((Z[None, None, :] + wz - z) * 1.12) ** 2) / r; k = .22; h = np.clip(.5 + .5 * (d - f) / k, 0, 1); f = f * (1 - h) + d * h + k * h * (1 - h)
    b = billow(shape, N * .13, seed); f = f + (b - .52) * rough * 2.1 - .06
    if base is not None: f = f - np.clip((base - Z[None, None, :] + wz * .6) / .05, 0, 3)
    w = [np.minimum(a, a[::-1]).reshape(s) for a, s in ((X, (-1, 1, 1)), (Y, (1, -1, 1)), (Z, (1, 1, -1)))]; w = np.minimum(np.minimum(w[0], w[1]), w[2]); f = f - np.clip(1 - w / .05, 0, 1) * 1.2; d = np.clip(f / edge, 0, 1); d = d * d * (3 - 2 * d) * (.55 + .45 * np.clip(f * 1.6, 0, 1)) * dense; d[d < .004] = 0; d *= 1 - .02 * np.random.default_rng(1).random(shape, dtype=np.float32)   # never quite constant: Cycles skips solid tiles
    g = vdb.FloatGrid(); g.copyFromArray(d.astype(np.float32), tolerance=.0); g.name = "density"; g.gridClass = vdb.GridClass.FOG_VOLUME; g.transform = vdb.createLinearTransform(voxelSize=1.0 / N); vdb.write(f"{O}/{name}.vdb", grids=[g]); print(name, shape, "filled", round(float((d > 0).mean()), 3), os.path.getsize(f"{O}/{name}.vdb") // 1000, "kB", flush=True)


def heap(seed, n, cx, cy, spread, z0, top, r0):   # cauliflower: big blobs low, smaller ones piled on top
    r = np.random.default_rng(seed); out = []
    for i in range(n): k = (i / n) ** .8; a = r.uniform(0, 2 * np.pi); q = spread * (1 - .72 * k) * np.sqrt(r.random()); out.append((cx + q * np.cos(a), cy + q * np.sin(a), z0 + (top - z0) * k * r.uniform(.75, 1.05), r0 * (1 - .55 * k) * r.uniform(.7, 1.15)))
    return out


if __name__ == "__main__":
    want = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    J = dict(tower=lambda: cloud("tower", (400, 400, 532), heap(3, 16, .375, .375, .19, .12, .52, .17) + [(.375 + .075 * np.cos(a * 2.4), .375 + .075 * np.sin(a * 2.4), .40 + a * .034, .150) for a in range(9)] + [(.375 + .15 * np.cos(a * 1.05) + .03, .375 + .13 * np.sin(a * 1.05), .74 + .03 * np.sin(a * 2.7), .135) for a in range(6)], 11, base=.06, edge=.10),
             heapA=lambda: cloud("heapA", (560, 438, 320), heap(5, 14, .34, .38, .17, .14, .42, .15) + heap(6, 14, .64, .40, .16, .12, .34, .13), 23, base=.05),
             heapB=lambda: cloud("heapB", (560, 496, 248), heap(8, 12, .30, .42, .16, .12, .30, .12) + heap(9, 12, .60, .46, .20, .10, .26, .13), 37, base=.04),
             deck=lambda: cloud("deck", (640, 640, 160), [(x, y, .085 + .02 * np.sin(x * 19 + y * 13), .10 + .035 * np.sin(x * 31 - y * 17)) for x in np.arange(.10, .95, .095) for y in np.arange(.10, .95, .095)], 41, rough=.74, edge=.17),
             wisp=lambda: cloud("wisp", (256, 200, 120), heap(12, 9, .5, .39, .26, .12, .33, .11), 53, dense=.35, edge=.5, rough=.8))
    for k in want or J: J[k]()
