"""Hooded pedestrians for "Urban canyon": procedural people with real skeletons and walk cycles, instanced into a
crowd on both avenue sidewalks. Faces stay inside the hoods. Clothes, colours, builds, bags and walking speeds vary;
colours vary per person through the instance's random value, so every copy of a body reads as someone else.

    import people; people.build(new_coll("Crowd"), globals())      # from urban.py, after the props
"""
import math
from types import SimpleNamespace

import bmesh
import bpy
import numpy as np
from mathutils import Vector

BONES = ["root", "spine", "chest", "neck", "head", "thigh.R", "shin.R", "foot.R", "thigh.L", "shin.L", "foot.L",
         "upper.R", "fore.R", "upper.L", "fore.L"]
GI = {b: i for i, b in enumerate(BONES)}
SPEED = 1.32           # m/s, nominal walking speed
SIDEWALK_Z = 0.15


def ss(a, b, x):
    t = min(1.0, max(0.0, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)


def sgnpow(v, p):
    return math.copysign(abs(v) ** p, v)


# ------------------------------------------------------------------------------------------- mesh helpers
class Piece:
    def __init__(self, name, mats):
        self.name, self.mats = name, mats
        self.bm = bmesh.new()
        self.dl = self.bm.verts.layers.deform.verify()

    def vert(self, p, w):
        v = self.bm.verts.new(p)
        tot = sum(w.values()) or 1.0
        for k, val in w.items():
            if val > 1e-4:
                v[self.dl][GI[k]] = val / tot
        return v

    def loft(self, rings, weights, closed=True, cap0=False, cap1=False, mat=0, matf=None):
        vs = [[self.vert(p, weights[i] if isinstance(weights, list) else weights(p)) for p in r]
              for i, r in enumerate(rings)]
        n = len(rings[0])
        m = n if closed else n - 1
        for a, b in zip(vs[:-1], vs[1:]):
            for i in range(m):
                j = (i + 1) % n
                f = self.bm.faces.new((a[i], a[j], b[j], b[i]))
                f.smooth = True
                f.material_index = matf(f) if matf else mat
        for vv, cap in ((vs[0], cap0), (vs[-1], cap1)):
            if cap and closed:
                f = self.bm.faces.new(vv)
                f.smooth = True
                f.material_index = matf(f) if matf else mat
        return vs

    def obj(self, U, coll, arm, levels=2, solid=0.0):
        bmesh.ops.recalc_face_normals(self.bm, faces=self.bm.faces)
        if solid:
            bmesh.ops.solidify(self.bm, geom=list(self.bm.faces), thickness=solid)
        me = bpy.data.meshes.new(self.name)
        self.bm.to_mesh(me)
        self.bm.free()
        for m in self.mats:
            me.materials.append(m)
        o = bpy.data.objects.new(self.name, me)
        coll.objects.link(o)
        for b in BONES:
            o.vertex_groups.new(name=b)
        o.parent = arm
        PARTS.append(o)
        return o


PARTS = []


def ramp_colors(ramp, cols):
    """Constant ramp with len(cols) equal bands. Stops are added in ascending order, then coloured in order."""
    els = ramp.elements
    els[0].position = 0.0
    els[1].position = 1.0 / len(cols)
    for i in range(2, len(cols)):
        els.new(i / len(cols))
    for e, c in zip(sorted(els, key=lambda e: e.position), cols):
        e.color = (*c, 1.0)


def join_parts(arm):
    """One mesh per body (one random value per person), then the skeleton and smoothing."""
    vl = bpy.context.view_layer
    for o in vl.objects:
        o.select_set(False)
    for o in PARTS:
        o.select_set(True)
    vl.objects.active = PARTS[0]
    bpy.ops.object.join()
    body = PARTS[0]
    body.select_set(False)
    PARTS.clear()
    a = body.modifiers.new("Arm", "ARMATURE")
    a.object = arm
    sb = body.modifiers.new("Sub", "SUBSURF")
    sb.levels = 0
    sb.render_levels = 1
    return body


def ring(c, u, v, rx, ry, n, e=2.0, a0=0.0, a1=2 * math.pi, closed=True):
    pts = []
    cnt = n if closed else n + 1
    for i in range(cnt):
        t = a0 + (a1 - a0) * i / n
        pts.append(c + u * (rx * sgnpow(math.cos(t), 2.0 / e)) + v * (ry * sgnpow(math.sin(t), 2.0 / e)))
    return pts


def chain_samples(P, R, per=6):
    """Points along a polyline with radii, smoothed directions and the arc length s."""
    out = []
    s = 0.0
    for k in range(len(P) - 1):
        a, b = Vector(P[k]), Vector(P[k + 1])
        for i in range(per + (1 if k == len(P) - 2 else 0)):
            t = i / per
            p = a.lerp(b, t)
            d = (b - a).normalized()
            if i == 0 and k > 0:
                d = ((Vector(P[k]) - Vector(P[k - 1])).normalized() + d).normalized()
            r = (R[k][0] + (R[k + 1][0] - R[k][0]) * t, R[k][1] + (R[k + 1][1] - R[k][1]) * t)
            out.append((p, d, r, s + (b - a).length * t))
        s += (b - a).length
    return out


def frame_of_dir(d, ref=Vector((1, 0, 0))):
    u = (ref - d * ref.dot(d))
    if u.length < 1e-4:
        u = Vector((0, 1, 0)) - d * d.y
    u.normalize()
    return u, d.cross(u)


# ------------------------------------------------------------------------------------------- materials
def materials(U):
    def base(name):
        m, nt, out = U.new_mat(name)
        p = nt.nodes.new("ShaderNodeBsdfPrincipled")
        nt.links.new(p.outputs[0], out.inputs["Surface"])
        oi = nt.nodes.new("ShaderNodeObjectInfo")   # one mesh per body, so Random is one value per person
        tc = nt.nodes.new("ShaderNodeTexCoord")
        return m, nt, p, oi, tc

    def pal(nt, oi, mult, cols):
        f = U.mth(nt, "FRACT", U.mth(nt, "MULTIPLY", oi.outputs["Random"], mult))
        cr = nt.nodes.new("ShaderNodeValToRGB")
        cr.color_ramp.interpolation = "CONSTANT"
        ramp_colors(cr.color_ramp, cols)
        nt.links.new(f, cr.inputs["Fac"])
        return cr.outputs["Color"]

    def bumpn(nt, h, strength, dist):
        b = nt.nodes.new("ShaderNodeBump")
        b.inputs["Strength"].default_value = strength
        b.inputs["Distance"].default_value = dist
        nt.links.new(h, b.inputs["Height"])
        return b.outputs["Normal"]

    def fabric(name, mult, cols, rough=0.9, sheen=0.5, fine=900.0, wr=0.35, spec=0.3, twill=False, quilt=False):
        m, nt, p, oi, tc = base(name)
        col = pal(nt, oi, mult, cols)
        var = U.noise(nt, tc.outputs["Object"], 40.0, 4.0, 0.6)["Fac"]
        col = U.mixc(nt, U.mth(nt, "MULTIPLY_ADD", var, 0.5, -0.12), col, U.mixc(nt, 0.5, col, (0, 0, 0, 1)))
        nt.links.new(col, p.inputs["Base Color"])
        p.inputs["Roughness"].default_value = rough
        p.inputs["Sheen Weight"].default_value = sheen
        p.inputs["Sheen Roughness"].default_value = 0.45
        p.inputs["Specular IOR Level"].default_value = spec
        fine_n = U.noise(nt, tc.outputs["Object"], fine, 2.0, 0.5)["Fac"]
        wrink = U.noise(nt, U.scaled(nt, tc.outputs["Object"], 1.0), 11.0, 3.0, 0.62)["Fac"]
        sc = nt.nodes.new("ShaderNodeVectorMath")
        sc.operation = "MULTIPLY"
        sc.inputs[1].default_value = (1.0, 1.0, 0.22)
        nt.links.new(tc.outputs["Object"], sc.inputs[0])
        drape = U.noise(nt, sc.outputs[0], 9.0, 2.0, 0.55)["Fac"]       # long vertical folds
        h = U.mth(nt, "MULTIPLY_ADD", wrink, wr, U.mth(nt, "MULTIPLY", fine_n, 0.08))
        h = U.mth(nt, "MULTIPLY_ADD", drape, wr * 1.4, h)
        if twill:
            w = nt.nodes.new("ShaderNodeTexWave")
            w.inputs["Scale"].default_value = 260.0
            w.bands_direction = "DIAGONAL"
            nt.links.new(tc.outputs["Object"], w.inputs["Vector"])
            h = U.mth(nt, "MULTIPLY_ADD", w.outputs["Fac"], 0.06, h)
        nt.links.new(bumpn(nt, h, 0.75, 0.007), p.inputs["Normal"])
        return m

    M = SimpleNamespace()
    M.cotton = fabric("PplCotton", 1.0, [(0.012, 0.012, 0.013), (0.04, 0.04, 0.042), (0.13, 0.13, 0.13),
                                         (0.3, 0.3, 0.29), (0.02, 0.03, 0.07), (0.05, 0.055, 0.03),
                                         (0.14, 0.02, 0.03), (0.55, 0.52, 0.46), (0.25, 0.18, 0.11),
                                         (0.02, 0.06, 0.04), (0.08, 0.11, 0.16), (0.35, 0.1, 0.03),
                                         (0.52, 0.52, 0.5), (0.015, 0.015, 0.016), (0.2, 0.16, 0.2)])
    M.puffer = fabric("PplPuffer", 3.7, [(0.01, 0.01, 0.011), (0.02, 0.03, 0.02), (0.015, 0.02, 0.045),
                                          (0.35, 0.36, 0.37), (0.01, 0.01, 0.011), (0.3, 0.12, 0.02),
                                          (0.05, 0.05, 0.05)], rough=0.38, sheen=0.15, wr=0.25, spec=0.5)
    M.coat = fabric("PplCoat", 5.3, [(0.25, 0.16, 0.09), (0.03, 0.03, 0.032), (0.012, 0.012, 0.013),
                                      (0.02, 0.025, 0.045), (0.11, 0.1, 0.09), (0.06, 0.05, 0.035)],
                    rough=0.95, sheen=0.4, wr=0.25)
    M.pants = fabric("PplPants", 7.1, [(0.02, 0.03, 0.07), (0.01, 0.011, 0.012), (0.04, 0.045, 0.05),
                                        (0.06, 0.09, 0.16), (0.2, 0.16, 0.1), (0.15, 0.15, 0.15),
                                        (0.15, 0.2, 0.3), (0.06, 0.065, 0.04), (0.012, 0.012, 0.014),
                                        (0.3, 0.28, 0.25)], twill=True, sheen=0.3, wr=0.3)
    M.shoe = fabric("PplShoe", 11.3, [(0.75, 0.75, 0.74), (0.012, 0.012, 0.013), (0.3, 0.3, 0.3),
                                       (0.7, 0.68, 0.64), (0.012, 0.012, 0.013), (0.2, 0.05, 0.04)],
                    rough=0.6, sheen=0.1, wr=0.12, spec=0.4)
    M.sole = fabric("PplSole", 13.7, [(0.8, 0.79, 0.76), (0.02, 0.02, 0.02), (0.35, 0.2, 0.09)],
                    rough=0.7, sheen=0.0, wr=0.05)
    M.bag = fabric("PplBag", 17.9, [(0.012, 0.012, 0.013), (0.04, 0.04, 0.045), (0.03, 0.035, 0.025),
                                     (0.15, 0.15, 0.15)], rough=0.55, sheen=0.1, wr=0.2, spec=0.4)
    M.skin = U.simple("PplSkin", (0.075, 0.048, 0.036, 1), 0.6)
    M.dark = U.simple("PplDark", (0.008, 0.008, 0.009, 1), 0.4)
    M.string = U.simple("PplString", (0.22, 0.22, 0.21, 1), 0.8)
    M.screen = U.emit("PplScreen", (0.55, 0.75, 1.0, 1), 5.0)
    return M


# ------------------------------------------------------------------------------------------- the body
def variant_joints(v):
    H, sw, hw = v["H"], v["sw"], v["hw"]
    J = {"pelvis": Vector((0, 0, 0.97 * H)), "spine": Vector((0, 0, 1.07 * H)), "chest": Vector((0, 0, 1.25 * H)),
         "neck": Vector((0, -0.01, 1.45 * H)), "headb": Vector((0, -0.005, 1.55 * H)),
         "headc": Vector((0, 0.01, 1.62 * H)), "headt": Vector((0, 0.01, 1.76 * H))}
    for s, k in ((1, "R"), (-1, "L")):
        J["hip" + k] = Vector((s * 0.09 * hw, 0, 0.93 * H))
        J["knee" + k] = Vector((s * 0.095 * hw, 0.014, 0.51 * H))
        J["ankle" + k] = Vector((s * 0.1 * hw, -0.012, 0.085 * H))
        J["toe" + k] = Vector((s * 0.105 * hw, 0.165, 0.03))
        J["sho" + k] = Vector((s * 0.178 * sw, -0.012, 1.41 * H))
        pose = v["arms"] if not (v["arms"] == "phone1" and s < 0) else "pocket"
        if v["arms"] == "phone1" and s > 0:
            pose = "phone"
        if pose == "swing":
            J["elb" + k] = Vector((s * 0.212 * sw, -0.035, 1.13 * H))
            J["wri" + k] = Vector((s * 0.222 * sw, 0.0, 0.87 * H))
        elif pose == "pocket":
            J["elb" + k] = Vector((s * 0.215 * sw, -0.05, 1.14 * H))
            J["wri" + k] = Vector((s * 0.105, 0.105, 0.99 * H))
        else:   # holding a phone in front of the chest
            J["elb" + k] = Vector((s * 0.2 * sw, 0.0, 1.14 * H))
            J["wri" + k] = Vector((s * 0.07, 0.25, 1.17 * H))
        J["pose" + k] = pose
    return J


def torso_profile(v):
    """(z/H, rx, ry, yc) rings of the garment from hem to collar."""
    sw, hw = v["sw"], v["hw"]
    top = v["top"]
    prof = [(1.47, 0.07, 0.065, 0.0), (1.445, 0.13, 0.095, -0.01), (1.415, 0.185 * sw, 0.115, -0.012),
            (1.37, 0.198 * sw, 0.125, -0.008), (1.3, 0.195 * sw, 0.132, 0.0), (1.22, 0.185 * sw, 0.133, 0.006),
            (1.12, 0.17 * (sw + hw) / 2, 0.125, 0.004), (1.02, 0.168 * hw, 0.122, 0.0), (0.94, 0.175 * hw, 0.126, -0.004)]
    if top in ("hoodie", "puffer"):
        prof += [(0.86, 0.18 * hw, 0.13, -0.006), (0.83, 0.176 * hw, 0.127, -0.006), (0.8, 0.17 * hw, 0.122, -0.006)]
    else:   # long coat, flaring to the knee
        prof += [(0.86, 0.185 * hw, 0.135, -0.006), (0.72, 0.2 * hw, 0.15, -0.006), (0.58, 0.215 * hw, 0.165, -0.004),
                 (0.5, 0.22 * hw, 0.17, -0.004)]
    prof.reverse()
    if top == "puffer":   # quilted: bulge between stitch lines every 9 cm
        out = []
        for (z0, a0, b0, c0), (z1, a1, b1, c1) in zip(prof[:-1], prof[1:]):
            n = max(1, int((z1 - z0) / 0.018))
            for i in range(n):
                t = i / n
                z = z0 + (z1 - z0) * t
                q = abs(math.sin(math.pi * (z - 0.8) / 0.09)) if z < 1.43 else 0.0
                k = 1.0 + (0.11 + 0.05 * q if z < 1.43 else 0.06)
                out.append((z, (a0 + (a1 - a0) * t) * k + 0.004 * q, (b0 + (b1 - b0) * t) * k + 0.006 * q,
                            c0 + (c1 - c0) * t))
        out.append(prof[-1])
        prof = out
    return prof


def front_y(prof, H, z):
    zs = [p[0] * H for p in prof]
    i = max(0, min(len(prof) - 2, int(np.searchsorted(zs, z)) - 1))
    a, b = prof[i], prof[i + 1]
    t = min(1.0, max(0.0, (z - a[0] * H) / ((b[0] - a[0]) * H + 1e-6)))
    return (a[3] + (b[3] - a[3]) * t) + (a[2] + (b[2] - a[2]) * t)


def build_body(U, M, coll, arm, v, J):
    H = v["H"]
    X, Y = Vector((1, 0, 0)), Vector((0, 1, 0))
    topm = {"hoodie": M.cotton, "puffer": M.puffer, "coat": M.coat}[v["top"]]
    prof = torso_profile(v)

    # --- garment body
    def w_torso(p):
        z = p.z
        wr = 1 - ss(0.98 * H, 1.12 * H, z)
        wc = ss(1.15 * H, 1.3 * H, z)
        w = {"root": wr, "chest": wc, "spine": max(0.0, 1 - wr - wc), "neck": 0.6 * ss(1.44 * H, 1.475 * H, z)}
        if z < 0.9 * H:      # a long hem moves with the legs
            k = ss(0.9 * H, 0.55 * H, z) * 0.75
            side = abs(p.x) / (abs(p.x) + 0.05)
            for key in w:
                w[key] *= 1 - k
            w["thigh.R" if p.x > 0 else "thigh.L"] = k * (0.5 + 0.5 * side)
            w["thigh.L" if p.x > 0 else "thigh.R"] = k * (0.5 - 0.5 * side)
        return w
    pc = Piece("Garment", [topm])
    rings = [ring(Vector((0, yc, z * H)), X, Y, rx, ry, 30, e=2.3) for (z, rx, ry, yc) in prof]
    pc.loft(rings, w_torso, cap0=True)
    if v["top"] in ("hoodie", "puffer"):   # ribbed hem band
        pass
    pc.obj(U, coll, arm)

    # pocket, drawstrings, zip line
    det = Piece("Details", [topm, M.string, M.dark])
    if v["top"] == "hoodie":
        fy = front_y(prof, H, 0.93 * H)
        bm = det.bm
        res = bmesh.ops.create_cube(bm, size=1.0)
        for vv in res["verts"]:
            vv.co = Vector((vv.co.x * 0.25, vv.co.y * 0.016, vv.co.z * 0.15)) + Vector((0, fy + 0.002, 0.935 * H))
            vv[det.dl][GI["root"]] = 0.6
            vv[det.dl][GI["spine"]] = 0.4
        for f in res["faces"] if "faces" in res else []:
            f.smooth = True
    for s in (1, -1):
        if v["top"] == "coat":
            break
        a = Vector((s * 0.04, front_y(prof, H, 1.43 * H) + 0.01, 1.43 * H))
        b = Vector((s * 0.045, front_y(prof, H, 1.33 * H) + 0.012, 1.33 * H))
        rs = [ring(a.lerp(b, t), X, Y, 0.0045, 0.0045, 6) for t in (0, 0.5, 1)]
        det.loft(rs, lambda p: {"chest": 1.0}, cap0=True, cap1=True, mat=1)
    if v["top"] == "coat":   # front placket / zip line
        rs = [ring(Vector((0.0, front_y(prof, H, z * H) + 0.001, z * H)), X, Y, 0.012, 0.004, 6)
              for z in (0.52, 0.8, 1.0, 1.2, 1.4)]
        det.loft(rs, lambda p: w_torso(p), cap0=True, cap1=True, mat=2)
    det.obj(U, coll, arm, levels=1)

    # --- hood (open at the face, brim forward) and the head inside it
    hood_r = 1.08 if v["top"] == "puffer" else 1.0
    hp = [(1.415, 0.16, 0.13, -0.02, 0.62), (1.47, 0.13, 0.125, -0.015, 0.7), (1.53, 0.112, 0.122, -0.008, 0.85),
          (1.6, 0.106, 0.122, -0.004, 0.95), (1.665, 0.1, 0.118, -0.008, 0.92), (1.715, 0.085, 0.1, -0.018, 0.75),
          (1.75, 0.055, 0.075, -0.03, 0.5), (1.77, 0.02, 0.035, -0.045, 0.2)]
    hood = Piece("Hood", [topm])
    rings = []
    for (z, rx, ry, yc, a0) in hp:
        pts = []
        n = 22
        for i in range(n + 1):
            a = a0 + (2 * math.pi - 2 * a0) * i / n
            edge = 1 - ss(0.0, 0.3, min(a - a0, 2 * math.pi - a0 - a))
            p = Vector((rx * hood_r * math.sin(a) * (1 - 0.12 * edge), yc + ry * hood_r * math.cos(a) + 0.05 * edge,
                        z * H))
            pts.append(p)
        rings.append(pts)
    hood.loft(rings, lambda p: {"head": ss(1.47 * H, 1.56 * H, p.z), "chest": 1 - ss(1.47 * H, 1.56 * H, p.z)},
              closed=False)
    hood.obj(U, coll, arm, solid=0.014)
    head = Piece("Head", [M.skin, M.cotton if v.get("mask") else M.skin])
    hc = J["headc"]
    rs = []
    for k in range(9):
        e = -math.pi / 2 + math.pi * k / 8
        rs.append(ring(hc + Vector((0, 0, 0.11 * math.sin(e))), X, Y, 0.078 * math.cos(e) + 1e-3,
                       0.095 * math.cos(e) + 1e-3, 16))
    head.loft(rs, lambda p: {"head": 1.0}, cap0=True, cap1=True,
              matf=lambda f: 1 if f.calc_center_median().z < hc.z + 0.005 else 0)
    head.obj(U, coll, arm, levels=1)

    # --- legs and shoes
    for s, k in ((1, "R"), (-1, "L")):
        hip, knee, ank = J["hip" + k], J["knee" + k], J["ankle" + k]
        top_ = hip + Vector((0, 0, 0.06 * H))
        jog = v["pants"] == "jogger"
        P = [top_, hip, hip.lerp(knee, 0.4), knee, knee.lerp(ank, 0.45), ank + Vector((0, 0, 0.06)),
             ank + Vector((0, 0.005, 0.015))]
        hw = v["hw"]
        R = [(0.098 * hw, 0.1), (0.094 * hw, 0.098), (0.08, 0.082), (0.06, 0.062), (0.06, 0.063),
             (0.05 if not jog else 0.043, 0.052 if not jog else 0.045), (0.052 if not jog else 0.042,
                                                                          0.056 if not jog else 0.046)]
        rs = []
        ws = []
        for (p, d, r, sarc) in chain_samples(P, R, per=4):
            u, vv = frame_of_dir(d)
            rs.append(ring(p, u, vv, r[0], r[1], 16))
            z = p.z
            wt = ss(0.455 * H, 0.565 * H, z)
            wroot = ss(0.88 * H, 1.0 * H, z) * 0.85
            ws.append({"thigh." + k: wt * (1 - wroot), "shin." + k: (1 - wt) * (1 - wroot), "root": wroot})
        leg = Piece("Leg" + k, [M.pants])
        leg.loft(rs, ws, cap0=True)
        leg.obj(U, coll, arm)

        shoe = Piece("Shoe" + k, [M.shoe, M.sole])
        xa = ank.x
        prof_s = [(-0.07, 0.033, 0.042, 0.052), (-0.05, 0.041, 0.055, 0.057), (-0.01, 0.045, 0.052, 0.054),
                  (0.05, 0.049, 0.042, 0.044), (0.11, 0.047, 0.033, 0.034), (0.155, 0.04, 0.026, 0.027),
                  (0.18, 0.024, 0.018, 0.022)]
        rs = [ring(Vector((xa, y, zc)), X, Vector((0, 0, 1)), w, h, 16, e=3.2) for (y, w, h, zc) in prof_s]
        rs = [[Vector((p.x, p.y, p.z)) for p in r] for r in rs]
        foot_w = lambda p: ({"foot." + k: 1 - ss(0.06, 0.1, p.z) * (1 if p.y < 0.03 else 0),
                             "shin." + k: ss(0.06, 0.1, p.z) * (1 if p.y < 0.03 else 0)})
        shoe.loft([[q.copy() for q in r] for r in rs], foot_w, cap0=True, cap1=True,
                  matf=lambda f: 1 if f.calc_center_median().z < 0.017 else 0)
        shoe.obj(U, coll, arm, levels=1)

    # --- arms and hands
    for s, k in ((1, "R"), (-1, "L")):
        sh, el, wr = J["sho" + k], J["elb" + k], J["wri" + k]
        start = sh + Vector((-s * 0.04, 0, 0.02))
        puff = 1.12 if v["top"] == "puffer" else 1.0
        cuff = (wr - el).normalized()
        P = [start, sh, sh.lerp(el, 0.5), el, el.lerp(wr, 0.55), wr]
        R = [(0.07 * puff, 0.07 * puff), (0.068 * puff, 0.066 * puff), (0.058 * puff, 0.057 * puff),
             (0.055 * puff, 0.054 * puff), (0.05 * puff, 0.049 * puff), (0.046 * puff, 0.046 * puff)]
        samples = chain_samples(P, R, per=4)
        se = (sh - start).length + (el - sh).length
        rs, ws = [], []
        for (p, d, r, sarc) in samples:
            u, vv = frame_of_dir(d, Vector((0, 1, 0)))
            rs.append(ring(p, u, vv, r[0], r[1], 14))
            wf = ss(se - 0.04, se + 0.04, sarc)
            wc = 1 - ss(0.0, 0.09, sarc)
            ws.append({"fore." + k: wf, "upper." + k: (1 - wf) * (1 - wc), "chest": wc})
        sl = Piece("Sleeve" + k, [topm])
        sl.loft(rs, ws, cap0=True, cap1=True)
        sl.obj(U, coll, arm)
        if J["pose" + k] != "pocket":   # a hand (gloved or skin, in shadow)
            hand = Piece("Hand" + k, [M.skin])
            hc_ = wr + cuff * 0.06
            u, vv = frame_of_dir(cuff, Vector((0, 1, 0)))
            hr = [ring(wr + cuff * t, u, vv, 0.03 + 0.012 * math.sin(math.pi * t / 0.1), 0.02, 10)
                  for t in (0.0, 0.03, 0.06, 0.09, 0.1)]
            hand.loft(hr, lambda p: {"fore." + k: 1.0}, cap0=True, cap1=True)
            hand.obj(U, coll, arm, levels=1)
            if J["pose" + k] == "phone" and s > 0:
                ph = Piece("Phone", [M.dark, M.screen])
                c = hc_ + Vector((-s * 0.02, 0.0, 0.03))
                n_ = (J["headc"] - c).normalized()
                u2 = Vector((1, 0, 0))
                v2 = n_.cross(u2).normalized()
                u2 = v2.cross(n_).normalized()
                corners = [c + u2 * a * 0.036 + v2 * b * 0.074 for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
                back = [p - n_ * 0.008 for p in corners]
                vs = [ph.vert(p, {"fore." + k: 1.0}) for p in corners + back]
                f = ph.bm.faces.new(vs[:4])
                f.material_index = 1
                for i in range(4):
                    j = (i + 1) % 4
                    ph.bm.faces.new((vs[i + 4], vs[j + 4], vs[j], vs[i]))
                ph.bm.faces.new(list(reversed(vs[4:])))
                ph.obj(U, coll, arm, levels=0)

    # --- bags
    if v["bag"] == "backpack":
        bp = Piece("Backpack", [M.bag])
        by = -0.135 - 0.075
        zs = [1.0, 1.04, 1.12, 1.24, 1.34, 1.385]
        ws_ = [0.13, 0.145, 0.15, 0.15, 0.14, 0.09]
        rs = [ring(Vector((0, by + (0.0 if z < 1.35 else 0.01), z * H)), X, Y, w * v["sw"], 0.07 if z < 1.35 else 0.05,
                   16, e=3.5) for z, w in zip(zs, ws_)]
        bp.loft(rs, lambda p: {"chest": 0.8, "spine": 0.2}, cap0=True, cap1=True)
        for s in (1, -1):
            pts = [Vector((s * 0.1, -0.15, 1.36 * H)), Vector((s * 0.12, -0.03, 1.44 * H)),
                   Vector((s * 0.115, 0.1, 1.36 * H)), Vector((s * 0.105, 0.145, 1.2 * H)),
                   Vector((s * 0.12, 0.12, 1.06 * H))]
            sm = chain_samples(pts, [(0.024, 0.007)] * 5, per=3)
            rs = []
            for (p, d, r, sa) in sm:
                out = Vector((p.x, p.y, 0)).normalized() if p.z < 1.42 * H else Vector((0, 0, 1))
                u = d.cross(out).normalized()
                rs.append(ring(p + out * 0.006, u, out, r[0], r[1], 8))
            bp.loft(rs, lambda p: {"chest": 1.0}, cap0=True, cap1=True)
        bp.obj(U, coll, arm, levels=1)
    elif v["bag"] == "sling":
        sb = Piece("Sling", [M.bag])
        c = Vector((0.1, front_y(prof, H, 1.0 * H) + 0.05, 1.0 * H))
        rs = [ring(c + Vector((0, 0, dz)), X, Y, 0.11, 0.045, 14, e=3.0) for dz in (-0.07, -0.05, 0.05, 0.07)]
        rs[0] = [c + (p - c) * 0.85 + Vector((0, 0, -0.07)) * 0.15 for p in rs[0]]
        sb.loft(rs, lambda p: {"spine": 0.6, "root": 0.4}, cap0=True, cap1=True)
        zs = np.linspace(1.42, 1.06, 7)
        pts = [Vector((-0.13 + 0.22 * (1.42 - z) / 0.36, front_y(prof, H, z * H) + 0.012, z * H)) for z in zs]
        sm = chain_samples(pts, [(0.02, 0.005)] * len(pts), per=2)
        rs = [ring(p, *frame_of_dir(d, Vector((0, 1, 0))), r[0], r[1], 8) for (p, d, r, sa) in sm]
        sb.loft(rs, lambda p: {"chest": ss(1.05 * H, 1.25 * H, p.z), "spine": 1 - ss(1.05 * H, 1.25 * H, p.z)},
                cap0=True, cap1=True)
        sb.obj(U, coll, arm, levels=1)


# ------------------------------------------------------------------------------------------- skeleton + motion
def build_armature(coll, name, J):
    ad = bpy.data.armatures.new(name)
    ob = bpy.data.objects.new(name, ad)
    coll.objects.link(ob)
    vl = bpy.context.view_layer
    vl.objects.active = ob
    ob.select_set(True)
    bpy.ops.object.mode_set(mode="EDIT")
    eb = ad.edit_bones
    fwd, up = Vector((0, 1, 0)), Vector((0, 0, 1))

    def bone(n, h, t, parent, zax):
        b = eb.new(n)
        b.head, b.tail = h, t
        b.align_roll(zax)
        if parent:
            b.parent = eb[parent]
        return b
    bone("root", J["pelvis"], J["spine"], None, fwd)
    bone("spine", J["spine"], J["chest"], "root", fwd)
    bone("chest", J["chest"], J["neck"], "spine", fwd)
    bone("neck", J["neck"], J["headb"], "chest", fwd)
    bone("head", J["headb"], J["headt"], "neck", fwd)
    for k in ("R", "L"):
        bone("thigh." + k, J["hip" + k], J["knee" + k], "root", fwd)
        bone("shin." + k, J["knee" + k], J["ankle" + k], "thigh." + k, fwd)
        bone("foot." + k, J["ankle" + k], J["toe" + k], "shin." + k, up)
        bone("upper." + k, J["sho" + k], J["elb" + k], "chest", fwd)
        bone("fore." + k, J["elb" + k], J["wri" + k], "upper." + k, fwd)
    bpy.ops.object.mode_set(mode="OBJECT")
    ob.select_set(False)
    for pb in ob.pose.bones:
        pb.rotation_mode = "XYZ"
    return ob


FOOT_PITCH = [(0.0, -6.0), (math.pi / 2 - 0.25, 7.0), (math.pi / 2, 12.0), (math.pi / 2 + 0.35, 0.0), (math.pi, 0.0),
              (1.28 * math.pi, -3.0), (1.5 * math.pi, -32.0), (1.5 * math.pi + 0.55, -16.0), (2 * math.pi, -6.0)]


def gait(phi, A):
    """Hip flexion, knee flexion and ankle (relative) in degrees for one leg at phase phi (heel strike at pi/2)."""
    hip = A * math.sin(phi) - 3.0
    knee = 4.0 + 9.0 * max(0.0, math.sin(2 * (phi - math.pi / 2))) * (1 if math.pi / 2 < phi % (2 * math.pi) < math.pi else 0)
    knee += 62.0 * max(0.0, math.cos(phi + 0.18)) ** 1.35
    ph = phi % (2 * math.pi)
    pitch = float(np.interp(ph, [p[0] for p in FOOT_PITCH], [p[1] for p in FOOT_PITCH]))
    return hip, knee, pitch - (hip - knee)


def key_cycle(ob, frames, fn):
    """fn(f) -> {bone: (loc_y or None, rot xyz in degrees)}; keys every frame of one cycle, made to repeat."""
    for f in range(frames + 1):
        for b, (ly, rot) in fn(f).items():
            pb = ob.pose.bones[b]
            pb.rotation_euler = tuple(math.radians(r) for r in rot)
            pb.keyframe_insert("rotation_euler", frame=f)
            if ly is not None:
                pb.location = (0.0, ly, 0.0)
                pb.keyframe_insert("location", frame=f)
    for fc in fcurves(ob):
        fc.modifiers.new("CYCLES")


def fcurves(ob):
    ad = ob.animation_data
    if not ad or not ad.action:
        return []
    act = ad.action
    try:
        return list(act.fcurves)
    except Exception:
        pass
    out = []
    for layer in getattr(act, "layers", []):
        for st in layer.strips:
            cb = st.channelbag(ad.action_slot)
            if cb:
                out += list(cb.fcurves)
    return out


def animate_walk(ob, J, v, Pf, phase, FPS):
    H = v["H"]
    Lt = (J["hipR"] - J["kneeR"]).length
    Ls = (J["kneeR"] - J["ankleR"]).length
    stride = SPEED * Pf / FPS
    A = math.degrees(math.asin(min(0.6, stride / (4 * (Lt + Ls) * 0.98))))
    swing = v["arms"] == "swing"
    armA = A * (0.75 if v["top"] != "coat" else 0.6)

    def fn(f):
        phi = 2 * math.pi * (f / Pf + phase)
        legs = {}
        low = 9.0
        for k, ph in (("R", phi), ("L", phi + math.pi)):
            hip, knee, ank = gait(ph, A)
            legs[k] = (hip, knee, ank)
            h, kn = math.radians(hip), math.radians(knee)
            low = min(low, -(Lt * math.cos(h) + Ls * math.cos(h - kn)))
        drop = -(Lt + Ls) - low          # <= 0: lower the pelvis so the stance foot meets the ground
        out = {"root": (drop * 0.97 + 0.004, (1.5, 5.0 * math.sin(phi), 0.0)),
               "spine": (None, (2.0, -2.5 * math.sin(phi), 0.0)),
               "chest": (None, (1.0 + 0.6 * math.cos(2 * phi), -4.5 * math.sin(phi), 0.0)),
               "neck": (None, (-2.0, 1.5 * math.sin(phi), 0.0)),
               "head": (None, (-1.0 + 1.0 * math.cos(2 * phi), 1.5 * math.sin(phi), 0.0))}
        for k in ("R", "L"):
            hip, knee, ank = legs[k]
            out["thigh." + k] = (None, (hip, 0.0, 0.0))
            out["shin." + k] = (None, (-knee, 0.0, 0.0))
            out["foot." + k] = (None, (ank, 0.0, 0.0))
            lp = phi if k == "R" else phi + math.pi
            if J["pose" + k] == "swing":
                out["upper." + k] = (None, (-armA * math.sin(lp) + 2.0, 0.0, 0.0))
                out["fore." + k] = (None, (12.0 + 14.0 * max(0.0, -math.sin(lp)), 0.0, 0.0))
            else:
                out["upper." + k] = (None, (1.5 * math.sin(lp), 0.0, 0.0))
                out["fore." + k] = (None, (0.0, 0.0, 0.0))
        return out
    key_cycle(ob, Pf, fn)
    return SPEED


def animate_idle(ob, J, v, phase, FPS):
    Pf = int(4.2 * FPS)
    look = v["arms"] in ("phone", "phone1")

    def fn(f):
        t = 2 * math.pi * (f / Pf + phase)
        out = {"root": (0.003 * math.sin(2 * t), (0.0, 1.2 * math.sin(t), 0.8 * math.sin(t))),
               "chest": (None, (1.0 + 0.8 * math.sin(2 * t), 0.0, 0.0)),
               "head": (None, ((24.0 if look else 3.0) + 2.0 * math.sin(t + 1.0), 4.0 * math.sin(0.5 * t), 0.0))}
        out["neck"] = (None, ((10.0 if look else 0.0), 0.0, 0.0))
        for k in ("R", "L"):
            out["thigh." + k] = (None, (0.0, 0.0, 0.0))
            out["upper." + k] = (None, (0.5 * math.sin(t), 0.0, 0.0))
        return out
    key_cycle(ob, Pf, fn)


# ------------------------------------------------------------------------------------------- variants
def variant_list(rng):
    tops = ["hoodie", "hoodie", "puffer", "coat", "hoodie", "puffer", "coat", "hoodie"]
    bodies = [dict(H=1.0, sw=1.0, hw=1.0), dict(H=1.03, sw=1.1, hw=1.04), dict(H=0.98, sw=0.92, hw=0.95),
              dict(H=0.95, sw=0.86, hw=1.04)]
    walkers, standers = [], []
    for i in range(16):
        b = dict(bodies[i % 4])
        v = dict(b, top=tops[i % len(tops)], arms=["swing", "pocket", "swing", "swing"][(i * 3) % 4],
                 bag=["none", "backpack", "sling", "none", "backpack"][(i * 7) % 5],
                 pants=["jean", "jogger", "jean"][i % 3], mask=(i % 2 == 1))
        if v["top"] == "coat" and v["arms"] == "pocket":
            v["arms"] = "swing"
        walkers.append(v)
    for i in range(6):
        b = dict(bodies[(i + 1) % 4])
        standers.append(dict(b, top=tops[(i * 3) % len(tops)], arms=["phone1", "phone", "pocket"][i % 3],
                             bag=["none", "backpack", "sling"][(i * 2) % 3], pants=["jean", "jogger"][i % 2],
                             mask=False))
    return walkers, standers


def make_people(U, M, rng):
    stage = bpy.data.collections.new("PplStage")
    bpy.context.scene.collection.children.link(stage)
    walkers, standers = variant_list(rng)
    W, S = [], []
    FPS = U.FPS
    for i, v in enumerate(walkers):
        for ph in range(2):
            c = bpy.data.collections.new(f"Walker{i:02d}_{ph}")
            stage.children.link(c)
            J = variant_joints(v)
            arm = build_armature(c, f"WArm{i}_{ph}", J)
            build_body(U, M, c, arm, v, J)
            join_parts(arm)
            Pf = 35 + (i * 2 + ph * 3) % 5
            animate_walk(arm, J, v, Pf, 0.37 * ph + 0.13 * i, FPS)
            W.append(c)
    for i, v in enumerate(standers):
        c = bpy.data.collections.new(f"Stander{i:02d}")
        stage.children.link(c)
        J = variant_joints(v)
        arm = build_armature(c, f"SArm{i}", J)
        build_body(U, M, c, arm, v, J)
        join_parts(arm)
        animate_idle(arm, J, v, 0.21 * i, FPS)
        S.append(c)
    for c in W + S:
        stage.children.unlink(c)
    bpy.context.scene.collection.children.unlink(stage)
    return W, S


# ------------------------------------------------------------------------------------------- the crowd
def obstacles():
    out = []
    pc = bpy.data.collections.get("Props")
    if pc:
        for o in pc.objects:
            if o.instance_collection is not None and o.location.z < 1.0:
                out.append((o.location.x, o.location.y))
    return np.array(out) if out else np.zeros((0, 2))


def path_keys(U, x, y0, dirn, speed, tend):
    """Location keys (t, y, z) for a walker: stepping down onto side-street crosswalks and back up."""
    y1 = y0 + dirn * speed * tend
    lo, hi = min(y0, y1), max(y0, y1)
    ys = {y0, y1}
    for gy in U.GY:
        for e in (gy - U.ST - 0.35, gy - U.ST + 0.25, gy + U.ST - 0.25, gy + U.ST + 0.35):
            if lo < e < hi:
                ys.add(float(e))

    def zat(y):
        d = float(np.min(np.abs(U.GY - y)))
        return SIDEWALK_Z * ss(U.ST - 0.25, U.ST + 0.35, d)
    keys = sorted(((abs(yy - y0) / speed, yy, zat(yy)) for yy in ys))
    return keys


def place(coll, pc, loc, rz, s):
    e = bpy.data.objects.new("Ped", None)
    e.instance_type = "COLLECTION"
    e.instance_collection = pc
    e.location = loc
    e.rotation_euler = (0, 0, rz)
    e.scale = (s, s, s)
    coll.objects.link(e)
    return e


def build(coll, G):
    U = SimpleNamespace(**G)
    np.random.seed(5)
    import time
    t0 = time.time()
    rng = np.random.default_rng(31)
    M = materials(U)
    W, S = make_people(U, M, rng)
    t1 = time.time()
    FPS = U.FPS
    tend = 34.0
    Y0, Y1 = -150.0, 1150.0
    n_walk = 0
    lane_x = [(12.18, 12.71), (13.22, 13.75)]
    for side in (1, -1):
        for pair, (xa, xb) in enumerate(lane_x):
            dirn = (1 if pair == 1 else -1) * (1 if side > 0 else -1)
            speed = SPEED * float(rng.uniform(0.96, 1.04))
            y = Y0 - 30.0
            while y < Y1:
                y += 1.2 + float(rng.exponential(1.9))
                r = rng.random()
                xs = [xa] if r < 0.42 else ([xb] if r < 0.84 else [xa, xb])
                for xl in xs:
                    x = side * (xl + float(rng.uniform(-0.1, 0.1)))
                    yy = y + float(rng.uniform(-0.25, 0.25))
                    pc = W[int(rng.integers(len(W)))]
                    e = place(coll, pc, (x, yy, SIDEWALK_Z), 0.0 if dirn > 0 else math.pi,
                              float(rng.uniform(0.94, 1.06)))
                    keys = path_keys(U, x, yy, dirn, speed, tend)
                    for (t, ky, kz) in keys:
                        e.location = (x, ky, kz)
                        e.keyframe_insert("location", frame=t * FPS)
                    for fc in fcurves(e):
                        for kp in fc.keyframe_points:
                            kp.interpolation = "LINEAR"
                    n_walk += 1
    # people standing: waiting at corners, on phones at shop windows
    obs = obstacles()
    n_stand = 0

    def free(x, y, r=0.85):
        return len(obs) == 0 or float(np.min(np.hypot(obs[:, 0] - x, obs[:, 1] - y))) > r
    for gy in U.GY:
        if not (Y0 < gy < Y1):
            continue
        for side in (1, -1):
            for sy in (1, -1):
                for k in range(int(rng.integers(1, 4))):
                    x = side * float(rng.uniform(11.62, 11.72)) if k % 2 == 0 else side * float(rng.uniform(14.25, 14.45))
                    y = gy + sy * float(rng.uniform(U.ST + 0.7, U.ST + 3.2))
                    if not free(x, y):
                        continue
                    face = -sy * math.pi / 2 * 0 + (math.pi if sy > 0 else 0.0) + float(rng.uniform(-0.5, 0.5))
                    place(coll, S[int(rng.integers(len(S)))], (x, y, SIDEWALK_Z), face, float(rng.uniform(0.94, 1.05)))
                    n_stand += 1
    for side in (1, -1):
        y = Y0
        while y < Y1:
            y += float(rng.uniform(7.0, 16.0))
            if float(np.min(np.abs(U.GY - y))) < U.ST + 1.0:
                continue
            x = side * float(rng.uniform(14.25, 14.45))
            if not free(x, y):
                continue
            face = (math.pi / 2 if side > 0 else -math.pi / 2) + float(rng.uniform(-0.7, 0.7))
            if rng.random() < 0.35:
                face += math.pi
            place(coll, S[int(rng.integers(len(S)))], (x, y, SIDEWALK_Z), face, float(rng.uniform(0.94, 1.05)))
            n_stand += 1
    print(f"people: {len(W)} walker bodies, {len(S)} standing, built in {t1 - t0:.1f}s; "
          f"crowd {n_walk} walking + {n_stand} standing in {time.time() - t1:.1f}s")
