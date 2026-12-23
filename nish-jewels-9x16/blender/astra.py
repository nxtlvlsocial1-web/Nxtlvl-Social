"""The Astra Hoop, from its product photo. python astra.py [detail]  -> meshes/astra_{gold,stones}.npz
Units: 1 = 150 photo pixels. The hoop's axle is x; its front faces z, y is up. Everything on the skin is placed by where the photo shows it."""
import sys, numpy as np
from scipy.ndimage import gaussian_filter, map_coordinates
from gem import *
CX, CY, U = 342., 638., 150.; RI, B, A = .86, .94, 1.04; T0, T1 = np.radians(-162), np.radians(136)
STARS = [(357, 612, 56, 0), (268, 452, 41, 12), (468, 532, 41, -20), (254, 722, 41, 8)]; MOON = (424, 787, 66)
STONES = [(353, 404), (402, 481), (237, 561), (449, 683), (298, 817), (450, 806), (308, 892), (263, 388)]
BACK = dict(stars=[(128, .15, 41, 30), (104, -.45, 38, 0), (-108, .42, 41, 15), (-138, -.25, 44, 0)], stones=[(112, .55), (-104, -.45), (-124, .05), (-150, .45), (120, -.62)])  # (angle, across): the side the photo doesn't show


def place(px, py):
    """Photo position -> angle round the hoop and place across it, on the domed front."""
    x = (px - CX) / U; r = RI + B * np.sqrt(max(0, 1 - (x / A) ** 2)); return np.arcsin(np.clip((CY - py) / U / r, -1, 1)), np.arccos(np.clip(-x / A, -1, 1))


def star(x, y, R, rot):
    """Signed distance to a five-pointed star, negative inside."""
    a = np.arctan2(x, y) + np.radians(rot); r = np.hypot(x, y); s = 2 * np.pi / 5; a = np.abs((a + s / 2) % s - s / 2); p = np.stack([r * np.sin(a), r * np.cos(a)], -1); tip = np.array([0, R]); inn = .51 * R * np.array([np.sin(s / 2), np.cos(s / 2)]); e = inn - tip; w = p - tip; h = np.clip((w @ e) / (e @ e), 0, 1); q = w - h[..., None] * e; return np.hypot(q[..., 0], q[..., 1]) * np.where(e[0] * w[..., 1] - e[1] * w[..., 0] > 0, 1, -1)


def main(k=1.0):
    nt, nf = int(1500 * k), int(380 * k); th = np.linspace(T0, T1, nt); ph = np.linspace(.02, np.pi - .02, nf); Th, Ph = np.meshgrid(th, ph, indexing="ij"); rng = np.random.default_rng(9)
    X0 = -A * np.cos(Ph); R0 = RI + B * np.sin(Ph) ** .9; arc = Th * (RI + B * .9)
    noise = lambda sa, sx, seed: (lambda g: map_coordinates(g, [(Th - T0) * 1.7 / sa + 8, (X0 + 1.2) / sx + 8], order=3, mode="wrap"))((lambda r: r.normal(0, 1, (int(9 / sa) + 40, int(2.6 / sx) + 40)))(np.random.default_rng(seed)))  # noqa: E731
    w = arc - .13 * X0 + .10 * np.sin(1.25 * X0 + .5) + .060 * noise(.60, 1.1, 1); h = np.zeros_like(w)
    for per, sh, am, tilt, gap in ((.142, 0, .082, 0, .74), (.33, .4, .098, .085, .36)):  # long twigs, and a few that cross over them
        q = (w + tilt * X0 + .018 * noise(.13, .42, 3 + int(per * 100))) / per + sh; c = np.floor(q); f = np.abs(2 * (q - c) - 1); L = np.random.default_rng(int(per * 1e4)); amp, wid = L.uniform(.72, 1, 400)[(c % 400).astype(int)], L.uniform(.85, 1.12, 400)[(c % 400).astype(int)] * gap
        knot = 1 + .10 * np.tanh(1.5 * noise(.045, .075, 5 + int(per * 100))); h = np.maximum(h, am * amp * np.clip(1 - (f / (wid * knot)) ** 2.6, 0, 1) ** .55 * (.93 + .07 * knot))
    h = h + .0022 * noise(.030, .05, 11); fade = np.clip(np.minimum(Ph, np.pi - Ph) / .32, 0, 1); h = h * (.15 + .85 * fade * fade * (3 - 2 * fade))
    def local(t, p):  # flat coordinates around a point on the skin
        r = RI + B * np.sin(p) ** .9; return (-A * np.cos(Ph) + A * np.cos(p)) * np.sqrt(1 + (B / A * np.cos(p) / max(.3, np.sin(p))) ** 2 * .8), (Th - t) * r
    S = [(*place(a, b), 1.12 * R / U, r) for a, b, R, r in STARS] + [(np.radians(a), np.arccos(-b), R / U, r) for a, b, R, r in BACK["stars"]]; step = lambda d, s: 1 / (1 + np.exp(np.clip(d / s, -30, 30)))  # noqa: E731
    for t, p, R, rot in S:
        x, y = local(t, p); near = np.hypot(x, y) < R * 1.4; d = np.full(x.shape, 9.); d[near] = star(x[near], y[near], R, rot); m = step(d, .0055); u = np.clip(-d / (.40 * R), 0, 1); h = h * (1 - m) + m * (.090 + .115 * (1 - (1 - u) ** 2))
    t, p = place(*MOON[:2]); x, y = local(t, p); R = MOON[2] / U; ro, ri = np.hypot(x, y), np.hypot(x - .185, y - .125); d = np.maximum(ro - R, .325 - ri); m = step(d, .0055); h = h * (1 - m) + m * (.075 + .10 * np.sqrt(np.clip(-d / .115, 0, 1) * (2 - np.clip(-d / .115, 0, 1))))
    Q = [place(*q) for q in STONES] + [(np.radians(a), np.arccos(-b)) for a, b in BACK["stones"]]
    for t, p in Q:
        x, y = local(t, p); r = np.hypot(x, y); m = step(r - .150, .006); lip = .080 * np.sqrt(np.clip(1 - ((r - .122) / .030) ** 2, 0, 1)); h = h * (1 - m) + m * np.where(r < .122, np.where(r < .098, -.06, lip), np.maximum(lip, .02))
    nx, nr = -np.cos(Ph) / A, np.sin(Ph) / B; ln = np.hypot(nx, nr); nx, nr = nx / ln, nr / ln; X, R_ = X0 + h * nx, R0 + h * nr
    # the ribbed inside, joined to the skin along both edges
    ni = max(60, nf // 4); s = np.linspace(0, 1, ni)[None, :]; e0, e1 = (X[:, -1:], R_[:, -1:]), (X[:, :1], R_[:, :1]); xi = e0[0] + (e1[0] - e0[0]) * s; bow = np.sin(np.pi * s); ri = e0[1] + (e1[1] - e0[1]) * s + bow ** .5 * .035 - .02 * np.exp(-((s * (1 - s)) / .03)) + .020 * np.clip(bow * 3 - .6, 0, 1) * np.abs(np.sin(arc[:, :1] / .10 * np.pi / 1.7 + 1.2 * xi)); XX, RR = np.concatenate([X, xi[:, 1:-1]], 1), np.concatenate([R_, ri[:, 1:-1]], 1); m_ = XX.shape[1]
    v = np.stack([XX, RR * np.sin(th)[:, None], RR * np.cos(th)[:, None]], 2); cap = []
    for i, sg in ((0, -1), (-1, 1)):  # softly rounded ends
        c = v[i].mean(0); dr = np.array([0, np.cos(th[i]), -np.sin(th[i])]) * sg; cap.append([c + (v[i] - c) * q + dr * z for q, z in ((.97, .035), (.90, .062), (.76, .078), (.4, .085), (.01, .087))])
    v = np.concatenate([np.stack(cap[0][::-1]), v, np.stack(cap[1])]); g = shade(v.reshape(-1, 3), quads(v.shape[0], m_, True), np.array([0, 0, 0.])); vv, ff, nn = g
    if np.sum(nn.reshape(v.shape)[nt // 2, nf // 2] * v[nt // 2, nf // 2]) < 0:
        ff, nn = ff[:, ::-1], -nn
    st = brilliant(.106, table=.55, crown=.30); stones = []
    for t, p in Q:
        a, b = -np.cos(p) / A, np.sin(p) / B; l = np.hypot(a, b); a, b = a / l, b / l; n = np.array([a, b * np.sin(t), b * np.cos(t)]); e1 = np.array([0, np.cos(t), -np.sin(t)]); e2 = np.cross(e1, n); r = RI + B * np.sin(p) ** .9; c = np.array([-A * np.cos(p), r * np.sin(t), r * np.cos(t)]); stones.append(move(st, c + n * .035, np.stack([e2, e1, n], 1)))
    i = nt - 1; c = np.array([0, (RI + .42) * np.sin(th[i]), (RI + .42) * np.cos(th[i])]); post = lathe([(1e-4, 0), (.055, 0), (.055, 1.18), (.044, 1.20), (.044, 1.23), (.058, 1.25), (.058, 1.42), (.045, 1.46), (1e-4, 1.47)], 36); R = np.array([[1, 0, 0], [0, 0, 1.], [0, -1, 0]]).T @ np.eye(3); R = np.stack([[1, 0, 0], [0, 1, 0], [0, 0, -1.]], 0)
    pv = post[0] @ R.T + c + [0, 0, -.05]; pn = post[2] @ R.T; save("astra_gold", join([(vv, ff, nn), (pv, post[1][:, ::-1], pn)])); save("astra_stones", join(stones))


if __name__ == "__main__":
    main(float(sys.argv[1]) if len(sys.argv) > 1 else 1.0)
