"""A coastal city at night in the rain, seen from the air, with the glass network glowing under its streets and out to sea."""
from world import *
import world as W


def windows():
    m = P("bld", (.020, .022, .026), .32, spec=.5); b = bsdf(m); ge = N(m, "NewGeometry"); p = N(m, "SeparateXYZ"); L(m, ge.outputs["Position"], p.inputs[0]); n = N(m, "SeparateXYZ"); L(m, ge.outputs["True Normal"], n.inputs[0]); side = mt(m, "GREATER_THAN", mt(m, "ABSOLUTE", n.outputs[0]), .5); wall = mt(m, "LESS_THAN", mt(m, "ABSOLUTE", n.outputs[2]), .5)
    at = N(m, "Attribute", _attribute_name="seed"); sd = at.outputs["Fac"]; u = mt(m, "ADD", mt(m, "MULTIPLY", p.outputs[1], side), mt(m, "MULTIPLY", p.outputs[0], mt(m, "SUBTRACT", 1, side))); cw = mt(m, "ADD", 1.7, mt(m, "MULTIPLY", sd, 1.6)); U, V_ = mt(m, "DIVIDE", u, cw), mt(m, "DIVIDE", p.outputs[2], 3.5); fu, fv = mt(m, "FRACT", mt(m, "ADD", U, 5000)), mt(m, "FRACT", V_); inn = mt(m, "MULTIPLY", mt(m, "MULTIPLY", mt(m, "GREATER_THAN", fu, .12), mt(m, "LESS_THAN", fu, .88)), mt(m, "MULTIPLY", mt(m, "GREATER_THAN", fv, .22), mt(m, "LESS_THAN", fv, .84)))
    c = N(m, "CombineXYZ"); L(m, mt(m, "FLOOR", U), c.inputs[0]); L(m, mt(m, "FLOOR", V_), c.inputs[1]); L(m, mt(m, "ADD", mt(m, "MULTIPLY", sd, 917), side), c.inputs[2]); wn = N(m, "TexWhiteNoise"); L(m, c.outputs[0], wn.inputs["Vector"]); r = wn.outputs["Value"]; c2 = N(m, "CombineXYZ"); L(m, mt(m, "FLOOR", V_), c2.inputs[0]); L(m, mt(m, "MULTIPLY", sd, 511), c2.inputs[1]); wf = N(m, "TexWhiteNoise"); L(m, c2.outputs[0], wf.inputs["Vector"])
    lit = mt(m, "MAXIMUM", mt(m, "GREATER_THAN", r, mt(m, "ADD", .74, mt(m, "MULTIPLY", sd, .22))), mt(m, "MULTIPLY", mt(m, "GREATER_THAN", wf.outputs["Value"], .965), .8)); lv = mt(m, "MULTIPLY", mt(m, "MULTIPLY", lit, inn), .25); s3 = N(m, "SeparateColor"); L(m, wn.outputs["Color"], s3.inputs[0]); col = mix(m, mt(m, "GREATER_THAN", s3.outputs[1], .82), (.62, .80, 1.0), (1.0, .74, .46)); L(m, col, b.inputs["Emission Color"]); L(m, mt(m, "MULTIPLY", mt(m, "MULTIPLY", lv, wall), mt(m, "ADD", .8, mt(m, "MULTIPLY", s3.outputs[2], 7))), b.inputs["Emission Strength"]); L(m, mix(m, inn, (.045, .048, .052), (.008, .010, .014)), b.inputs["Base Color"]); L(m, mt(m, "SUBTRACT", .55, mt(m, "MULTIPLY", inn, .47)), b.inputs["Roughness"]); return m


BX, BY, ST = 92.0, 74.0, 17.0
def h_ave(c, j): return False
def city(nx=26, ny=64, x0=-150, seed=3):
    """Blocks run from the shore at x = x0 inland (+X); the sea lies towards -X."""
    r = random.Random(seed); V8 = []; F = []; S_ = []
    def b(x, y, z, sx, sy, sz, s):
        k = len(V8); V8.extend([(x + i * sx / 2, y + j * sy / 2, z + h * sz) for h in (0, 1) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]); F.extend([(k + q, k + (q + 1) % 4, k + 4 + (q + 1) % 4, k + 4 + q) for q in range(4)] + [(k + 4, k + 5, k + 6, k + 7)]); S_.extend([s] * 5)
    for i in range(nx):
        for j in range(-ny // 2, ny // 2):
            cx, cy = x0 + 40 + i * BX + BX / 2, j * BY + BY / 2; dt = math.exp(-(((cx - x0 - 520) / 420) ** 2 + (cy / 420) ** 2)); w, d = BX - ST, BY - ST
            for a in range(3):
                for c in range(2):
                    if r.random() < .05: continue
                    if j in (-1, 0) and h_ave(c, j): continue
                    sx, sy = w / 3 * r.uniform(.72, .96), d / 2 * r.uniform(.74, .96); h = 14 + 34 * r.random() ** 2 + dt * 250 * r.random() ** 2.4; x, y = cx - w / 2 + w / 3 * (a + .5), cy - d / 2 + d / 2 * (c + .5); s = r.random(); b(x, y, 0, sx, sy, h, s)
                    if h > 70: b(x, y, h, sx * .72, sy * .72, h * r.uniform(.12, .30), s); h *= 1.2
                    for _ in range(3): b(x + r.uniform(-.3, .3) * sx, y + r.uniform(-.3, .3) * sy, h if h < 70 else h, r.uniform(2, 6), r.uniform(2, 6), r.uniform(1.5, 5), s)
    o = big("city", np.array(V8), np.array(F), windows(), smooth=False); at = o.data.attributes.new("seed", "FLOAT", "FACE"); at.data.foreach_set("value", np.array(S_, np.float32))
    g = P("ground", (.010, .011, .013), .18, spec=.6); n = noi(g, N(g, "TexCoord").outputs["Object"], .08, 8, .6); L(g, rng(g, n, .35, .65, .16, .5), bsdf(g).inputs["Roughness"]); X1 = x0 + 40 + nx * BX + 400; mesh("ground", [(x0, -3000, 0), (X1, -3000, 0), (X1, 3000, 0), (x0, 3000, 0)], [(0, 1, 2, 3)], g)
    sea = P("sea", (.006, .014, .022), .16, spec=.7); co = N(sea, "TexCoord").outputs["Object"]; bump(sea, mt(sea, "ADD", mt(sea, "MULTIPLY", noi(sea, co, .028, 4, .55), 3.0), noi(sea, co, .13, 6, .62)), .75, 1.6); mesh("sea", [(x0 - 9000, -6000, -2), (x0, -6000, -2), (x0, 6000, -2), (x0 - 9000, 6000, -2)], [(0, 1, 2, 3)], sea); box((8, 6000, 5), P("quay", (.05, .052, .055), .6), (x0 - 4, 0, -1.6), bev=.3)
    pts = {"w": [], "r": [], "l": []}   # lamps and traffic on every street
    for i in range(nx + 1):
        x = x0 + 40 + i * BX - ST / 2 + ST / 2 - ST / 2
        for y in np.arange(-ny / 2 * BY, ny / 2 * BY, 27): pts["l"].append((x - 6, y, 8))
        for _ in range(90): y = r.uniform(-ny / 2 * BY, ny / 2 * BY); q = r.random() < .5; pts["w" if q else "r"].append((x + (2.5 if q else -2.5), y, .8))
    for j in range(-ny // 2, ny // 2 + 1):
        y = j * BY
        for x in np.arange(x0 + 20, x0 + nx * BX, 27): pts["l"].append((x, y - 6, 8))
        for _ in range(100): x = r.uniform(x0 + 10, x0 + nx * BX); q = r.random() < .5; pts["w" if q else "r"].append((x, y + (2.5 if q else -2.5), .8))
    for k, col, es, s in (("w", (.86, .93, 1), 260, (1.5, 1.5, .7)), ("r", (1, .12, .06), 60, (1.4, 1.4, .6)), ("l", (.80, .90, 1), 420, (.9, .9, .3))):
        p = np.array(pts[k]); c = np.array([(i, j, h) for h in (-1, 1) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]) * .5 * np.array(s); v = (p[:, None] + c[None]).reshape(-1, 3); f = np.array([(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7), (3, 2, 1, 0)]); big("pts" + k, v, (f[None] + np.arange(len(p))[:, None, None] * 8).reshape(-1, 4), glow("pt" + k, col, es), smooth=False)


def sea_y(x):
    """Where the undersea line runs: straight off the avenue, then in long easy bends."""
    d = max(0.0, -150 - x); return 62 * math.sin(d / 520) * min(1, d / 700) ** 1.5


def network(x0=-150, reach=1.0, es=70, seed=5):
    """Trunk line down the main avenue, branches into the side streets, and one line running out under the sea."""
    r = random.Random(seed); m = glow("net", (.10, .38, 1.0), es); y = 0.0; X = x0 + 26 * BX; tube([(X, y, 1.2), (x0 - 2, y, 2)], 2.0, m, smooth=False)
    for i in range(1, 25):
        x = x0 + 40 + i * BX - ST / 2; s = r.choice((-1, 1)); ln = BY * r.randint(2, 6)
        for q in (s, -s) if r.random() < .5 else (s,): tube([(x, y, 1.2), (x, y + q * ln, 1.2)], .9, m, smooth=False); x2 = x + r.choice((-1, 1)) * BX * r.randint(1, 3); tube([(x, y + q * ln, 1.2), (x2, y + q * ln, 1.2)], .7, m, smooth=False)
    tube([(x, sea_y(x), 1) for x in np.concatenate([np.arange(x0 - 2, -3000, -40), np.arange(-3000, -9000, -250)])], 1.7, glow("netsea", (.10, .38, 1.0), es * .11), smooth=False)
