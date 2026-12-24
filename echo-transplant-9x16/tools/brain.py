"""Grows the brain: two half-domes, folds from a reaction-diffusion pattern run on the surface itself. -> assets/brain.npz (v, f, h: 0 in a groove, 1 on a ridge)"""
import numpy as np, scipy.sparse as sp, sys
def ico(n):
    p = (1 + 5 ** .5) / 2; V = np.array([[-1, p, 0], [1, p, 0], [-1, -p, 0], [1, -p, 0], [0, -1, p], [0, 1, p], [0, -1, -p], [0, 1, -p], [p, 0, -1], [p, 0, 1], [-p, 0, -1], [-p, 0, 1]], float); F = np.array([[0, 11, 5], [0, 5, 1], [0, 1, 7], [0, 7, 10], [0, 10, 11], [1, 5, 9], [5, 11, 4], [11, 10, 2], [10, 7, 6], [7, 1, 8], [3, 9, 4], [3, 4, 2], [3, 2, 6], [3, 6, 8], [3, 8, 9], [4, 9, 5], [2, 4, 11], [6, 2, 10], [8, 6, 7], [9, 8, 1]]); V /= np.linalg.norm(V[0])
    for _ in range(n):
        E = np.sort(np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]), 1); U, I = np.unique(E, axis=0, return_inverse=True); I = I.ravel(); m = V[U].mean(1); m /= np.linalg.norm(m, axis=1)[:, None]; k = len(F); a, b, c = I[:k] + len(V), I[k:2 * k] + len(V), I[2 * k:] + len(V); V = np.concatenate([V, m]); F = np.concatenate([np.stack([F[:, 0], a, c], 1), np.stack([F[:, 1], b, a], 1), np.stack([F[:, 2], c, b], 1), np.stack([a, b, c], 1)])
    return V, F
def nrm(V, F):
    n = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); N = np.zeros_like(V)
    for i in range(3): np.add.at(N, F[:, i], n)
    return N / np.linalg.norm(N, axis=1)[:, None]
def lap(F, n):
    E = np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]); A = sp.coo_matrix((np.ones(len(E) * 2), (np.r_[E[:, 0], E[:, 1]], np.r_[E[:, 1], E[:, 0]])), (n, n)).tocsr(); A.data[:] = 1; return sp.diags(1 / np.asarray(A.sum(1)).ravel()) @ A - sp.eye(n, format="csr")
def grow(L, n, seed, it, f=.037, k=.060, D=1.0):
    r = np.random.default_rng(seed); u = np.ones(n); v = np.zeros(n); v[r.random(n) < .12] = .5
    for _ in range(12): v = v + .5 * (L @ v)
    v = np.where(v > np.quantile(v, .72), .45, 0); u = 1 - v
    for _ in range(it): uv = u * v * v; u += D * (L @ u) - uv + f * (1 - u); v += .5 * D * (L @ v) + uv - (f + k) * v
    return v
P, H, Q, o = [], [], [], 0
S, F = ico(6); L = lap(F, len(S))
for side in (-1, 1):
    x, y, z = S.T; W = np.stack([.46 * np.sign(x) * abs(x) ** .92, .80 * y * (1 + .10 * y), .56 * z], 1); W[:, 0] = np.where(W[:, 0] * side < 0, W[:, 0] * .16, W[:, 0]); W[:, 2] = np.where(W[:, 2] < 0, W[:, 2] * .62, W[:, 2]) + .06 * (1 - y ** 2); W[:, 2] -= .10 * np.clip(-y - .5, 0, 1) - .02
    v = grow(L, len(S), 3 + side, 4200); h = np.clip((v - np.quantile(v, .08)) / (np.quantile(v, .9) - np.quantile(v, .08)), 0, 1); 
    for _ in range(2): h = h + .5 * (L @ h)
    W[:, 0] += side * .055; N = nrm(W, F); W += N * (.075 * (h ** .55) - .055)[:, None]
    P.append(W); H.append(h); Q.append(F + o); o += len(S)
S2, F2 = ico(5); L2 = lap(F2, len(S2)); w = S2 * [.40, .25, .19]; h = (.5 + .5 * np.sin(62 * w[:, 2] + 6 * w[:, 1] + 2 * np.sin(9 * w[:, 0]))) ** .7; w += nrm(w, F2) * (.028 * h)[:, None]; w += [0, .56, -.34]; P.append(w); H.append(h); Q.append(F2 + o)   # the small brain at the back
V, F, H = np.concatenate(P), np.concatenate(Q), np.concatenate(H); np.savez_compressed(sys.argv[1], v=V.astype(np.float32), f=F.astype(np.int32), h=H.astype(np.float32)); print(V.min(0), V.max(0), len(V), H.mean())
