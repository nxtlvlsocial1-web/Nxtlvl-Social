"""The Fleur Doree Ring, from edges traced on its product photo. python fleur.py [detail]   -> meshes/fleur_{gold,stone,field_*,rim_*}.npz
Units: 1 = 300 photo pixels. x right, y away from the viewer, z up out of the flower. The photo looks down at 55 degrees."""
import sys, numpy as np
from scipy.interpolate import splprep, splev, PchipInterpolator as PI
from scipy.ndimage import map_coordinates, gaussian_filter1d, gaussian_filter
from gem import *
E_, C0, PX = np.radians(55.), (645., 508.), 300.
PETALS = dict(
    top=[(612, 470), (585, 430), (563, 385), (557, 350), (557, 315), (564, 285), (580, 255), (600, 232), (632, 210), (650, 188), (675, 165), (700, 148), (735, 135), (790, 129), (830, 133), (860, 147), (885, 170), (898, 200), (899, 230), (890, 262), (880, 295), (880, 320), (880, 345), (868, 378), (845, 405), (815, 428), (770, 450), (730, 470), (685, 492)],
    right=[(690, 497), (730, 478), (780, 450), (830, 425), (880, 400), (915, 389), (955, 385), (995, 395), (1030, 420), (1070, 455), (1095, 490), (1106, 530), (1105, 565), (1092, 600), (1065, 625), (1010, 645), (950, 660), (880, 668), (820, 660), (770, 640), (745, 620), (720, 580), (690, 540)],
    bottom=[(612, 535), (590, 548), (540, 560), (480, 578), (420, 595), (380, 612), (360, 640), (354, 675), (360, 710), (367, 745), (375, 775), (400, 805), (440, 832), (490, 848), (540, 850), (600, 838), (640, 815), (670, 780), (705, 755), (728, 725), (742, 690), (743, 665), (733, 640), (712, 605), (690, 565), (670, 535)],
    left=[(610, 532), (580, 545), (530, 562), (470, 578), (410, 588), (350, 588), (300, 582), (250, 562), (205, 540), (180, 505), (162, 465), (148, 425), (145, 400), (155, 378), (180, 355), (213, 350), (245, 325), (290, 308), (340, 302), (400, 305), (450, 318), (500, 345), (545, 380), (575, 415), (600, 465)])
LIFT = dict(top=0, right=.035, bottom=-.01, left=.03)
cup = lambda r: .16 * (r / 1.5) ** 1.7  # noqa: E731  the petals open like a shallow bowl


def unproject(p, z):
    """Photo pixels to the flower, for points at height z."""
    p = np.asarray(p, float); return np.stack([(p[:, 0] - C0[0]) / PX, ((C0[1] - p[:, 1]) / PX - z * np.cos(E_)) / np.sin(E_)], 1)


def petal(key, seed, ns, nr):
    q = np.array(PETALS[key], float); z = np.zeros(len(q))
    for _ in range(12):
        xy = unproject(q, z); z = cup(np.hypot(*xy.T)) + LIFT[key] + .02
    tck, _ = splprep(xy.T, s=len(q) * .000012, k=3); u = np.linspace(0, 1, 4000); e = np.array(splev(u, tck)); L = np.r_[0, np.cumsum(np.hypot(*np.diff(e)))]; e = np.stack([np.interp(np.linspace(0, L[-1], ns), L, c) for c in e], 1)
    t = np.gradient(e, axis=0); t /= np.linalg.norm(t, axis=1, keepdims=True); N = np.stack([-t[:, 1], t[:, 0]], 1); N *= np.sign(np.sum(N * (e - e.mean(0)), 1).sum()); R = np.hypot(*e.T); W = .047 * np.clip(R / .35, .25, 1)
    inner = e - N * W[:, None]; rng = np.random.default_rng(seed); r = np.linspace(.05, 1, nr)
    # veins: long raised strands that run out from the centre, break up and fork, with a beaded grain on them
    U = np.arctan2(inner[:, 1], inner[:, 0]); U = np.unwrap(U); span = np.ptp(U)
    def strands(k, along, warp, sm):
        g = rng.standard_normal((int(k) + 8, along + 8)); g = gaussian_filter(g, (sm, .6)); g /= g.std(); a = (U - U.min()) / span * k + 2
        A, B = np.meshgrid(a, r * along + 2, indexing="ij"); wob = gaussian_filter(rng.standard_normal((ns, nr)), (ns / 60, nr / 14)); wob /= wob.std(); return map_coordinates(g, [A + warp * wob, B], order=3, mode="nearest")
    def ridges(k, along, warp):
        """Raised lines, each with its own height that rises and dies along the way."""
        w = gaussian_filter(rng.standard_normal((ns, nr)), (ns / 40, nr / 9)); w /= w.std(); fine = gaussian_filter(rng.standard_normal((ns, nr)), (1.5, nr / 70)); fine /= fine.std(); a = ((U - U.min()) / span * k)[:, None] + warp * w + .045 * fine; i = np.floor(a); f_ = a - i
        A = np.abs(rng.standard_normal((int(k) + 12, along + 6))) * .55 + .45; amp = map_coordinates(A, [np.clip(i + 5, 0, k + 11), np.broadcast_to(r * along + 2, a.shape) + (i * .618 % 1)], order=1, mode="nearest"); return np.sin(np.pi * f_) ** 1.3 * amp
    h = 1.0 * ridges(43, 6, .5) + .38 * ridges(88, 12, .7) + .05 * strands(150, 70, .4, .4); h = h - h.mean()
    fade = np.clip((r - .10) / .25, 0, 1) * np.clip((1 - r) / .035, 0, 1) ** .6; x = inner[:, None] * r[None, :, None]; rho = np.hypot(x[..., 0], x[..., 1])
    wav = .014 * np.sin(np.linspace(0, 5 * np.pi, ns) + seed)[:, None] * r ** 3; base = cup(rho) + LIFT[key] + wav; Z = base + .0135 * h * fade - .012 * np.clip((1 - r) / .05, 0, 1)
    field = shade(np.concatenate([x, Z[..., None]], 2).reshape(-1, 3), quads(ns, nr), out=np.array([0, 0, -9.]))
    # the polished rim: rolled over the edge, down the side and back under
    pf = np.array([(-.35, -.020), (0, -.012), (.12, .012), (.35, .034), (.62, .036), (.85, .020), (1, -.008), (1.02, -.035), (.96, -.062), (.75, -.074), (.3, -.076), (-1, -.076)]); s = np.linspace(0, len(pf) - 1, 46); d, dz = gaussian_filter1d(PI(np.arange(len(pf)), pf[:, 0])(s), 1.1), gaussian_filter1d(PI(np.arange(len(pf)), pf[:, 1])(s), 1.1)
    rim = np.concatenate([inner[:, None] + N[:, None] * (W[:, None] * d)[..., None], (base[:, -1:] + dz)[..., None]], 2); under = inner[:, None] * np.linspace(1, .05, 24)[None, 1:, None] - N[:, None] * (W[:, None, None]); under = np.concatenate([under, (cup(np.hypot(under[..., 0], under[..., 1])) + LIFT[key] - .076)[..., None]], 2)
    g = np.concatenate([rim, under], 1); v, f = g.reshape(-1, 3), quads(g.shape[0], g.shape[1]); k = g.shape[1] * (ns // 2) + 17; vv, ff, nn = shade(v, f)
    if nn[k, 2] < 0:
        ff, nn = ff[:, ::-1], -nn
    return field, (vv, ff, nn)


BAND = dict(R=1.262, h=1.61, psi=-6.5, w=.325, t=.225, x0=-.068, gap=(-12.0, 4.0), off=.06)


def band(m, na=900, nb=96):
    """An open, D-shaped band: rounded outside, nearly flat inside, soft round ends, a scooped groove up each shoulder."""
    a0, a1 = np.radians(m["gap"][1]), np.radians(360 + m["gap"][0]); c = .17; a = a0 + (a1 - a0) * (1 - np.cos(np.linspace(0, np.pi, na))) / 2; e = np.minimum(a - a0, a1 - a) * m["R"]; end = np.sqrt(np.clip(1 - np.clip(1 - e / c, 0, 1) ** 2, 1e-5, 1))
    b = np.arange(nb) * 2 * np.pi / nb; cs, sn = np.cos(b), np.sin(b); sup = lambda v, n: np.sign(v) * np.abs(v) ** (2 / n)  # noqa: E731
    Wd = m["w"] / 2 * (.03 + .97 * end)[:, None] * sup(cs, 2.5); T = m["t"] / 2 * (.08 + .92 * end)[:, None] * np.where(sn > 0, sup(sn, 2.1), sup(sn, 3.6) * .92)
    top = np.degrees(np.abs(a - np.pi)); depth = np.clip((66 - top) / 40, 0, 1)[:, None]; half = m["w"] / 2 * .62 * depth ** .7 + 1e-4; groove = np.clip(1 - (Wd / half) ** 2, 0, 1) * (sn > 0) * .075 * depth ** .5; T = T - groove
    rad = m["R"] - m["t"] / 2 + T; lat = Wd + m["off"] * np.cos(np.clip((a - a0) / (a1 - a0), 0, 1) * np.pi)[:, None] * -1
    A = a[:, None]; X, Z = rad * np.sin(A), -m["h"] - rad * np.cos(A); p = np.radians(m["psi"]); v = np.stack([m["x0"] + X * np.cos(p) - lat * np.sin(p), X * np.sin(p) + lat * np.cos(p), Z], 2)
    n = v.shape[0]; cap = np.stack([v[0].mean(0), v[-1].mean(0)]); q = np.concatenate([v.reshape(-1, 3), cap]); j = np.arange(nb); k = (j + 1) % nb; f = np.concatenate([quads(n, nb, wrap=True), np.stack([np.full(nb, n * nb), k, j], 1), np.stack([np.full(nb, n * nb + 1), (n - 1) * nb + j, (n - 1) * nb + k], 1)])
    g = np.cross(q[f[:, 1]] - q[f[:, 0]], q[f[:, 2]] - q[f[:, 0]]); mid = np.tile(np.stack([m["x0"] + (m["R"] - m["t"] / 2) * np.sin(a) * np.cos(p), (m["R"] - m["t"] / 2) * np.sin(a) * np.sin(p), -m["h"] - (m["R"] - m["t"] / 2) * np.cos(a)], 1)[:, None], (1, nb, 1)).reshape(-1, 3); sg = np.sum(g[:2 * (n - 1) * nb] * (q[f[:2 * (n - 1) * nb, 0]] - mid[f[:2 * (n - 1) * nb, 0]]))
    if sg < 0:
        f, g = f[:, ::-1], -g
    N = np.zeros_like(q)
    for i in range(3):
        np.add.at(N, f[:, i], g)
    return q, f, N / (np.linalg.norm(N, axis=1, keepdims=True) + 1e-12)


def main(k=1.0):
    F, R = zip(*[petal(key, i + 3, int(900 * k), int(420 * k)) for i, key in enumerate(("top", "right", "bottom", "left"))])
    for key, a, b in zip(("top", "right", "bottom", "left"), F, R):  # one by one, so the flower can open
        save("fleur_field_" + key, a); save("fleur_rim_" + key, b)
    H = .20; pr = unproject([(604, 435), (706, 441), (700, 517), (634, 537), (585, 506)], np.full(5, H)); parts = [band(BAND)]
    for x, y in pr:
        parts += [move(ball(.08), (x, y, H)), lathe([(.045, H), (.047, H - .06), (.06, .04), (.075, -.05)])]; parts[-1] = move(parts[-1], (x, y, 0))
    c = pr.mean(0); parts += [move(lathe([(.001, -.10), (.20, -.09), (.215, -.03), (.205, .03), (.19, .055), (.165, .05), (.15, .01), (.001, -.02)]), (*c, 0)), move(lathe([(.001, 0), (.24, -.02), (.27, -.07), (.25, -.14), (.21, -.22), (.20, -.30), (.23, -.40), (.001, -.42)]), (*c, -.02))]
    save("fleur_gold", join(parts)); save("fleur_stone", move(brilliant(.165), (*c, .135)))


if __name__ == "__main__":
    main(float(sys.argv[1]) if len(sys.argv) > 1 else 1.0)
