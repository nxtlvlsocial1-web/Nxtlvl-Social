"""The Papillon Stud, from edges and stone positions read off its product photo. python papillon.py [grid]  -> meshes/papillon_{gold,stones}.npz
Units: 1 = 150 photo pixels. x right, y up, z out of the crystal face. Only the left half is traced; the butterfly is symmetrical."""
import sys, numpy as np
from scipy.interpolate import splprep, splev
from scipy.ndimage import distance_transform_edt, map_coordinates, gaussian_filter
from matplotlib.path import Path
import sdf; from gem import *
CX, CY, U = 461., 505., 150.
OUTER = [(461, 369.5), (435, 360), (410, 341), (385, 322.5), (360, 305), (335, 293), (315, 290), (290, 294), (267.5, 307.5), (252.5, 327.5), (245.5, 352.5), (246, 377.5), (251, 405), (259, 435), (269, 462.5), (282.5, 487.5), (300, 510), (311, 525), (314.5, 532.5), (307.5, 542.5), (292.5, 557.5), (281, 577.5), (276, 602.5), (276, 627.5), (280, 652.5), (289, 675), (302.5, 695), (320, 710), (342.5, 717.5), (365, 717.5), (390, 710), (412.5, 695), (432.5, 682.5), (447.5, 676), (461, 675)]
INNER = [(461, 391), (435, 384), (410, 362.5), (385, 342.5), (360, 327.5), (335, 319), (312.5, 316), (290, 322.5), (272.5, 337.5), (264, 360), (264.5, 385), (272.5, 412.5), (282.5, 442.5), (295, 472.5), (310, 495), (327.5, 512.5), (342, 523), (346.5, 531), (341, 541), (325, 556), (310, 575), (302, 597.5), (301, 622.5), (306, 647.5), (316, 670), (331, 685), (347.5, 691), (367.5, 692.5), (387.5, 689), (407.5, 680), (427.5, 667.5), (447.5, 656), (461, 652.5)]
STONES = [(304, 353), (356, 368), (304, 404.5), (358, 424), (403.5, 398.5), (319.5, 458), (411, 453), (366, 486), (432.5, 513), (384.5, 539), (435.5, 569), (347, 574), (389, 598), (338, 625), (437, 625), (386, 652), (461, 422), (461, 470.5)]
BEADS = [(336, 342), (286, 378), (324, 376), (389, 370.5), (340, 396.5), (370.5, 396), (327, 426), (298, 436.5), (437.5, 404.5), (390.5, 426), (425.5, 424.5), (443, 446), (352, 456), (376.5, 455), (332.5, 487), (399, 481.5), (432, 480), (411, 491, 6), (394.5, 509, 10), (361.5, 517.5), (417, 541), (356, 546, 6.5), (377.5, 568), (402, 567), (453, 541), (420, 595.5), (453, 595.5), (324, 595.5), (359, 602.5), (371, 622.5), (404.5, 625), (348, 656, 9.5), (363, 668), (419.5, 650.5), (461, 501), (461, 639)]
unit = lambda p: np.stack([(np.asarray(p, float)[:, 0] - CX) / U, (CY - np.asarray(p, float)[:, 1]) / U], 1)  # noqa: E731


def outline(half):
    h = unit(half); q = np.concatenate([h, (h * [-1, 1])[-2:0:-1]]); q = np.concatenate([q, q[:1]]); tck, _ = splprep(q.T, s=len(q) * .00004, per=1); return np.array(splev(np.linspace(0, 1, 1500), tck)).T


def inside(poly, ax, fine=.004):
    """Signed distance to the outline, positive inside, sampled on the x-y grid."""
    x = np.arange(ax[0][0], ax[0][-1] + fine, fine); y = np.arange(ax[1][0], ax[1][-1] + fine, fine); G = np.stack(np.meshgrid(x, y, indexing="ij"), -1); m = Path(poly).contains_points(G.reshape(-1, 2)).reshape(G.shape[:2])
    d = gaussian_filter((distance_transform_edt(m) - distance_transform_edt(~m)) * fine, 3); A, B = np.meshgrid(ax[0], ax[1], indexing="ij"); return map_coordinates(d, [(A - x[0]) / fine, (B - y[0]) / fine], order=1, mode="nearest")


def main(h=.013):
    ax, P = sdf.grid((-1.6, -1.6, -.5), (1.6, 1.6, .5), h); D, T, FLOOR = .36, .34, .175
    mir = lambda L: [(*unit([p[:2]])[0], *p[2:]) for p in L] + [(-unit([p[:2]])[0][0], unit([p[:2]])[0][1], *p[2:]) for p in L if abs(p[0] - CX) > 3]  # noqa: E731
    q, r = (inside(outline(o), ax)[:, :, None].astype(np.float32) for o in (OUTER, INNER)); z = P[2]
    body = np.where(q < D, np.hypot(np.maximum(D - q, 0), z * D / T) - D, np.abs(z) * D / T - D); pit = np.maximum(-r, FLOOR + .03 * np.clip(1 - r / .3, 0, 1) - z); d = -sdf.smin(-body, pit, .022)
    for x, y in mir(STONES):  # an open seat under every stone, so light comes back out of it
        d = np.maximum(d, -np.maximum(np.hypot(P[0] - x, P[1] - y) - .150, FLOOR - .15 - z))
    sdf.mesh(d, ax, h, "papillon_body", soft=.012); b = np.load(os.path.join(OUT, "papillon_body.npz")); os.remove(os.path.join(OUT, "papillon_body.npz")); gold = [(b["v"], b["f"], b["n"])]
    rng = np.random.default_rng(4); bead = ball(1, 26); st = brilliant(23.6 / U, table=.55, crown=.30); stones = []
    for x, y, *s in mir(BEADS):
        k = (s[0] if s else 8.2) / U; gold += [move((bead[0] * [k, k, k * 1.15], bead[1], bead[2]), (x, y, FLOOR + .095)), move(lathe([(k * .95, .10), (k * 1.05, 0), (k * 1.25, -.05)], 20), (x, y, FLOOR))]
    for x, y in mir(STONES):
        a = rng.uniform(0, 2 * np.pi); tx, ty = rng.normal(0, .035, 2); R = np.array([[np.cos(a), -np.sin(a), 0], [np.sin(a), np.cos(a), 0], [0, 0, 1]]); R = np.array([[1, 0, tx], [0, 1, ty], [-tx, -ty, 1]]) @ R; stones.append(move(st, (x, y, FLOOR + .06), R)); gold.append(move(lathe([(.150, .015), (.158, .045), (.168, .05), (.176, .03), (.18, -.03)], 36), (x, y, FLOOR)))  # each stone sits in its own bright ring
    gold.append(move(lathe([(1e-4, -2.35), (.035, -2.34), (.055, -2.30), (.055, -2.08), (.043, -2.05), (.043, -2.02), (.055, -1.99), (.055, -.42), (.075, -.36), (.13, -.31), (.14, -.25)], 40), (0, .1, 0)))
    save("papillon_gold", join(gold)); save("papillon_stones", join(stones))


if __name__ == "__main__":
    main(float(sys.argv[1]) if len(sys.argv) > 1 else .013)
