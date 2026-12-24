"""The Gold Conch Shell Ring, from positions read off its product photo. python conch.py [grid]  -> meshes/conch_gold.npz
Units: 1 = 300 photo pixels. x right, y up the finger, z out of the shell. The finger runs along y."""
import sys, numpy as np
import sdf
K, X0, Y0 = 484., 1700., 480.  # the 1.613x enlargement the positions were read from
pt = lambda x, y, z=0.: np.array([(x - X0) / K, (Y0 - y) / K, z])  # noqa: E731
WHORLS = [((1712, 464), 306, 116, 8), ((1696, 646), 204, 74, 7), ((1684, 765), 131, 52, 7), ((1664, 851), 70, 46, 3)]  # centre, half width, half height, tilt
CONE = [(88, 0), (92, 16), (102, 25), (120, 32), (150, 46), (200, 76), (250, 113), (300, 160), (345, 220), (395, 266), (435, 286), (475, 280), (520, 230)]  # the pointed top: height on the photo, half width


def main(h=.0125):
    ax, P = sdf.grid((-1.35, -.95, -2.2), (.98, .9, .75), h); d = None
    for (x, y), a, b, t in WHORLS:  # each turn of the shell is a fat, slightly leaning ring of metal
        c = pt(x, y); t = np.radians(t); a, b = a / K, b / K; X, Y, Z = P[0] - c[0], P[1] - c[1], P[2]; u = X * np.cos(t) + Y * np.sin(t); v = -X * np.sin(t) + Y * np.cos(t) - .10 * Z
        r = np.hypot(u, Z / .84); e = np.hypot(np.maximum(r - (a - b), 0), v) - b; d = e if d is None else sdf.smin(d, e, .016)
    A, B = pt(1806, 88), pt(1712, 520); up = (A - B) / np.linalg.norm(A - B); v = (P[0] - A[0]) * -up[0] + (P[1] - A[1]) * -up[1]; u = (P[0] - A[0]) * up[1] - (P[1] - A[1]) * up[0]; c = np.array(CONE, float); w = np.interp(v, (c[:, 0] - 88) / K, c[:, 1] / K, left=0, right=0)
    e = np.maximum((np.hypot(u, P[2] / .84) - w) * .78, np.maximum(-v, v - 432 / K)); d = sdf.smin(d, e, .07)
    fold = P[1] - (.062 + .223 * (P[0] + .455) + .10 * (1 - ((P[0] - .03) / .49) ** 2)); d = d + .030 * np.exp(-(fold / .042) ** 2) - .012 * np.exp(-((fold + .10) / .07) ** 2)  # the soft fold that curls round the shoulder
    lerp = lambda a, A, B: np.interp(a, A, B).astype(np.float32)  # noqa: E731
    for sg, end in ((-1, 160), (1, 191)):  # the open band; its gap sits left of the middle, as in the photo
        A = np.radians([0, 60, 110, 165, 192]); B = sdf.band([P[0] + .20, P[1], P[2]], -.93, .985, 0, np.radians(end), lambda a: lerp(a, A, [.150, .145, .130, .112, .110]), lambda a: lerp(a, A, [.085, .085, .075, .055, .05]), lambda a: lerp(a, A, [-.05, -.05, -.05, -.05, -.05]), tip=.07, sgn=sg) if end <= 180 else over(P, A, lerp, end)
        d = sdf.smin(d, B, .03)
    sdf.mesh(d, ax, h, "conch_gold", soft=.013)


def over(P, A, lerp, end):
    """The right arm runs past the back; build it with its angle counted all the way round."""
    x, y, z = P[0] + .20, P[1] + .05, P[2] + .93; a = np.arctan2(x, z); a = np.where(a < -np.pi / 2, a + 2 * np.pi, a); rho = np.hypot(x, z); e = np.radians(end); ac = np.clip(a, 0, e); f = np.sqrt(np.clip(1 - np.clip((ac - (e - .07)) / .07, 0, 1) ** 2, .0004, 1)); W, T = lerp(ac, A, [.150, .145, .130, .112, .110]) * f, lerp(ac, A, [.085, .085, .075, .055, .05]) * f ** .5
    k = (np.abs((rho - .985) / T) ** 2.2 + np.abs(y / W) ** 2.2 + 1e-9) ** (1 / 2.2); d = (k - 1) * np.minimum(W, T); return np.sqrt(np.maximum(d, 0) ** 2 + (np.abs(a - ac) * rho) ** 2) + np.minimum(d, 0)


if __name__ == "__main__":
    main(float(sys.argv[1]) if len(sys.argv) > 1 else .0125)
