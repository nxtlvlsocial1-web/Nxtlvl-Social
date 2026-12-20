"""Concept clips for the 30 s cut of the AI.NXTLVL "studio" reel. Each decision gets its own subject, rendered twice:
"basic" (that decision switched off) and "directed". Same world as scene.py: the ethereal violet gradient, dust,
85 mm, Cycles + OptiX, Standard view, bloom.

  light   a dark glossy chess knight on a plinth. basic: flat front light. directed: dark set, the key rakes in,
          the violet rim traces the edges, then one bright glint in the eye.
  camera  a chrome sphere in the haze with dust. basic: wide, locked off, everything sharp. directed: 85 mm f/1.4,
          focus on a dust speck by the lens, rack to the sphere, then a slow dolly in.
  sound   a glass marble drops onto a glass floor and bounces to rest (one picture; the edit plays it silent, then
          with sound).

  blender.exe -b --factory-startup -P concepts.py -- --concept light --variant directed --gpu --w 1080 --h 1920
      --samples 128 --out DIR          (frames DIR/f_0000.png ...; resumes: existing frames are skipped)
  ... --stills 0.5,2.0,3.5             (look-dev stills instead of the clip)
"""
import argparse
import math
import os
import sys

import bpy  # noqa: I001
import bmesh
from mathutils import Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import scene as S  # noqa: E402

FPS = 40
LENGTH = {"light": 4.0, "camera": 3.6, "sound": 2.4}


def clamp01(x):
    return max(0.0, min(1.0, x))


def seg(t, a, b):
    return clamp01((t - a) / (b - a))


def e_io(x):
    x = clamp01(x)
    return 4 * x ** 3 if x < 0.5 else 1 - (-2 * x + 2) ** 3 / 2


def e_out(x):
    return 1 - (1 - clamp01(x)) ** 3


def lerp(a, b, x):
    return a + (b - a) * x


def aim(ob, target):
    ob.rotation_euler = (Vector(target) - ob.location).to_track_quat("-Z", "Y").to_euler()


def principled(name, base, rough, metal=0.0, coat=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = S.lin(base)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    if coat and "Coat Weight" in b.inputs:
        b.inputs["Coat Weight"].default_value = coat
        b.inputs["Coat Roughness"].default_value = 0.05
    return m


def link(ob):
    bpy.context.collection.objects.link(ob)
    return ob


def lathe(name, prof, steps=96):
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    rings = []
    for i in range(steps):
        a = 2 * math.pi * i / steps
        rings.append([bm.verts.new((r * math.cos(a), r * math.sin(a), z)) for r, z in prof])
    for i in range(steps):
        r0, r1 = rings[i], rings[(i + 1) % steps]
        for j in range(len(prof) - 1):
            bm.faces.new((r0[j], r1[j], r1[j + 1], r0[j + 1]))
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    bm.normal_update()
    bm.to_mesh(me)
    bm.free()
    ob = link(bpy.data.objects.new(name, me))
    for p in me.polygons:
        p.use_smooth = True
    return ob


def slab(name, pts, thick):
    """A side-view outline (x forward, z up) extruded along y, centred on y = 0, with rounded edges."""
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    vs = [bm.verts.new((x, -thick / 2, z)) for x, z in pts]
    f = bm.faces.new(vs)
    ext = bmesh.ops.extrude_face_region(bm, geom=[f])
    moved = [g for g in ext["geom"] if isinstance(g, bmesh.types.BMVert)]
    bmesh.ops.translate(bm, verts=moved, vec=(0, thick, 0))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me)
    bm.free()
    ob = link(bpy.data.objects.new(name, me))
    bev = ob.modifiers.new("bevel", "BEVEL")
    bev.width = 0.045
    bev.segments = 5
    bev.limit_method = "ANGLE"
    bev.angle_limit = math.radians(30)
    tri = ob.modifiers.new("tri", "TRIANGULATE")
    tri.quad_method = "BEAUTY"
    for p in me.polygons:
        p.use_smooth = True
    return ob


def sphere(name, r, loc, mat, sub=5):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=96, ring_count=48, radius=r, location=loc)
    ob = bpy.context.object
    ob.name = name
    ob.data.materials.append(mat)
    bpy.ops.object.shade_smooth()
    return ob


KNIGHT_HEAD = [(-0.32, 0.55), (-0.36, 0.85), (-0.40, 1.15), (-0.37, 1.45), (-0.27, 1.70), (-0.17, 1.86),
               (-0.11, 1.99), (-0.03, 1.87), (0.10, 1.84), (0.26, 1.74), (0.40, 1.56), (0.52, 1.38), (0.55, 1.27),
               (0.47, 1.20), (0.31, 1.22), (0.15, 1.17), (0.19, 1.01), (0.28, 0.80), (0.33, 0.55)]
KNIGHT_BASE = [(0.0, 0.0), (0.64, 0.0), (0.64, 0.09), (0.57, 0.13), (0.58, 0.19), (0.47, 0.25), (0.40, 0.35),
               (0.43, 0.41), (0.35, 0.47), (0.37, 0.56), (0.0, 0.56)]


class Clip:
    """Builds one concept and gives apply(t, frame) that sets and keys every animated value."""

    def __init__(self, a):
        self.a = a
        sa = argparse.Namespace(samples=a.samples, w=a.w, h=a.h, gpu=a.gpu, view="Standard", rot=0.0)
        self.sc = S.build(sa)
        D = bpy.data.objects
        for n in ("Core", "Star"):
            bpy.data.objects.remove(D[n], do_unlink=True)
        self.cam, self.key, self.rim, self.fill = D["Camera"], D["Key"], D["Rim"], D["Fill"]
        self.cam.data.dof.focus_object = None
        self.bd = bpy.data.materials["Ethereal"].node_tree.nodes["Emission"].inputs["Strength"]
        self.wbg = self.sc.world.node_tree.nodes["Background"].inputs["Strength"]
        bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 9.4, 0), rotation=(math.radians(90), 0, 0))
        far = bpy.context.object
        far.scale = (18, 22, 1)
        far.data.materials.append(S.emit_mat("FarMidnight", "#14102b", 1.0))
        far.visible_shadow = False
        self.keys = []  # (datablock, path)
        getattr(self, "build_" + a.concept)()

    def key_all(self, f):
        for idb, path in self.keys:
            idb.keyframe_insert(path, frame=f)

    def look(self, cam, look, focus_d, fstop, lens=85.0):
        self.cam.location = cam
        self.cam.rotation_euler = (Vector(look) - Vector(cam)).to_track_quat("-Z", "Y").to_euler()
        self.cam.data.lens = lens
        self.cam.data.dof.focus_distance = focus_d
        self.cam.data.dof.aperture_fstop = fstop

    def cam_keys(self):
        self.keys += [(self.cam, "location"), (self.cam, "rotation_euler"), (self.cam.data, "lens"),
                      (self.cam.data.dof, "focus_distance"), (self.cam.data.dof, "aperture_fstop")]

    # ------------------------------------------------------------ light: the knight
    def build_light(self):
        ink = principled("Obsidian", "#1b1233", 0.2, coat=0.8)
        base = lathe("KnightBase", KNIGHT_BASE)
        head = slab("KnightHead", KNIGHT_HEAD, 0.36)
        for ob in (base, head):
            ob.data.materials.append(ink)
        self.knight = bpy.data.objects.new("Knight", None)
        link(self.knight)
        base.parent = head.parent = self.knight
        eye_m = S.emit_mat("EyeGlow", "#dceeff", 0.0)
        self.eye_em = eye_m.node_tree.nodes["Emission"].inputs["Strength"]
        eye = sphere("Eye", 0.042, (0.21, -0.168, 1.62), eye_m)
        eye.parent = self.knight
        plinth = lathe("Plinth", [(0.0, -0.5), (0.95, -0.5), (0.95, -0.03), (0.92, 0.0), (0.0, 0.0)], 96)
        plinth.data.materials.append(principled("PlinthInk", "#120b24", 0.35, coat=0.5))
        self.knight.location = (0, 0, -0.05)
        self.key.location = (-3.6, -1.4, 3.9)
        aim(self.key, (0, 0, 1.2))
        self.key.data.spot_size = math.radians(40)
        self.rim.location = (2.6, 2.6, 2.4)
        aim(self.rim, (0, 0, 1.2))
        self.rim.data.color = S.lin("#a98bff")[:3]
        self.fill.location = (0.4, -6.0, 1.4)
        aim(self.fill, (0, 0, 1.0))
        self.look((0, -11.0, 1.15), (0, 0, 0.98), 11.0, 2.8)
        self.keys += [(self.knight, "rotation_euler"), (self.key.data, "energy"), (self.rim.data, "energy"),
                      (self.fill.data, "energy"), (self.fill.data, "size"), (self.eye_em, "default_value"),
                      (self.bd, "default_value"), (self.wbg, "default_value")]

    def apply_light(self, t):
        a = self.a
        self.knight.rotation_euler = (0, 0, math.radians(lerp(-34.0, -14.0, t / 4.0)))
        if a.variant == "basic":  # flat, frontal, everything evenly lit
            self.key.data.energy, self.rim.data.energy = 0.0, 0.0
            self.fill.data.energy, self.fill.data.size = 900.0, 7.0
            self.eye_em.default_value = 0.0
            self.bd.default_value, self.wbg.default_value = 1.0, 1.6
            return
        k = e_out(seg(t, a.key_at, a.key_at + 0.14))
        r = e_out(seg(t, a.rim_at, a.rim_at + 0.18))
        g = e_out(seg(t, a.glint_at, a.glint_at + 0.35))
        self.key.data.energy = 2600.0 * k
        self.rim.data.energy = 3200.0 * r
        self.fill.data.energy, self.fill.data.size = 18.0, 4.0
        self.eye_em.default_value = 30.0 * g + 12.0 * g * math.exp(-6 * max(0.0, t - a.glint_at - 0.35))
        self.bd.default_value = lerp(0.35, 1.0, max(0.55 * k, r))
        self.wbg.default_value = 0.2

    # ------------------------------------------------------------ camera: the chrome sphere
    def build_camera(self):
        bdp = bpy.data.objects["Backdrop"]
        bdp.scale = (12.0, 20.0, 1)
        self.fill.visible_glossy = False
        chrome = principled("Chrome", "#e4dcff", 0.05, metal=1.0)
        self.ball = sphere("Sphere", 0.55, (0, 0, 0.6), chrome)
        strip = S.emit_mat("Softbox", "#efe8ff", 6.0)
        for name, loc, sc in (("SoftL", (-3.2, -3.4, 1.6), (0.35, 3.0, 1)), ("SoftR", (3.4, -2.2, 2.4), (0.25, 2.2, 1)),
                              ("SoftTop", (0.0, -1.5, 4.5), (2.2, 0.4, 1))):
            bpy.ops.mesh.primitive_plane_add(size=1, location=loc)
            p = bpy.context.object
            p.name = name
            p.scale = sc
            aim(p, (0, 0, 0.6))
            p.rotation_euler.rotate_axis("X", math.radians(180))
            p.data.materials.append(strip)
            p.visible_camera = False
            p.visible_shadow = False
        mm = S.emit_mat("Speck", "#efe6ff", 7.0)
        self.speck = sphere("Speck", 0.006, (-0.13, -7.6, 0.86), mm)
        self.speck.visible_shadow = False
        for i, (pos, r) in enumerate((((0.22, -6.9, 0.42), 0.004), ((0.31, -5.8, 1.05), 0.005), ((-0.4, -4.9, 0.2), 0.006))):
            s = sphere(f"Speck{i}", r, pos, mm)
            s.visible_shadow = False
        self.key.location = (-3.2, -2.4, 4.6)
        aim(self.key, (0, 0, 0.6))
        self.rim.location = (2.8, 2.8, 1.6)
        aim(self.rim, (0, 0, 0.6))
        self.keys += [(self.ball, "location")]
        self.cam_keys()

    def apply_camera(self, t):
        a = self.a
        self.ball.location = (0, 0, 0.6 + 0.03 * math.sin(2 * math.pi * t / 3.2))
        if a.variant == "basic":  # wide, locked off, f/16: everything sharp
            self.look((0, -9.5, 0.7), (0, 0, 0.62), 9.5, 16.0, lens=50.0)
            return
        y = lerp(-9.0, -7.5, e_io(seg(t, a.dolly_at, a.dolly_at + 2.05)))
        cam = (0.0, y, 0.72)
        look = (0.0, 0.0, 0.6)
        fwd = (Vector(look) - Vector(cam)).normalized()
        d_speck = (self.speck.location - Vector(cam)).dot(fwd)
        d_ball = (Vector((0, 0, 0.6)) - Vector(cam)).dot(fwd)
        self.look(cam, look, lerp(d_speck, d_ball, e_io(seg(t, a.rack_at, a.rack_at + 0.65))), 1.4)

    # ------------------------------------------------------------ sound: the marble
    def build_sound(self):
        floor_m = principled("GlassFloor", "#0d0820", 0.06, coat=1.0)
        bpy.ops.mesh.primitive_plane_add(size=40, location=(0, 4, 0))
        bpy.context.object.data.materials.append(floor_m)
        self.marble = sphere("Marble", 0.18, (0, 0, 2.4), S.glass_mat())
        inner = S.emit_mat("MarbleCore", "#8b5cf6", 2.2)
        core = sphere("MarbleCore", 0.075, (0, 0, 0), inner)
        core.parent = self.marble
        core.location = (0, 0, 0)
        self.key.location = (-2.6, -2.2, 4.0)
        aim(self.key, (0, 0, 0.2))
        self.rim.location = (2.4, 2.6, 1.0)
        aim(self.rim, (0, 0, 0.2))
        self.fill.data.energy = 60.0
        self.look((0, -4.5, 0.50), (0, 0, 0.22), 4.5, 2.2)
        self.keys += [(self.marble, "location"), (self.marble, "rotation_euler")]

    def drop(self, t):
        """Height and roll of the marble: falls from above the frame, bounces with restitution 0.45, rests."""
        g, r, e, t0, h0 = 9.81, 0.18, 0.45, 0.25, 2.2
        if t < t0:
            return h0 + r, 0.0
        tc = t0 + math.sqrt(2 * h0 / g)
        if t < tc:
            u = t - t0
            return h0 + r - 0.5 * g * u * u, 0.0
        v = e * math.sqrt(2 * g * h0)
        start = tc
        while v > 0.25:
            dur = 2 * v / g
            if t < start + dur:
                u = t - start
                return r + v * u - 0.5 * g * u * u, t - tc
            start += dur
            v *= e
        return r, t - tc

    def impacts(self):
        g, e, t0, h0 = 9.81, 0.45, 0.25, 2.2
        out = [t0 + math.sqrt(2 * h0 / g)]
        v = e * math.sqrt(2 * g * h0)
        while v > 0.25:
            out.append(out[-1] + 2 * v / g)
            v *= e
        return out

    def apply_sound(self, t):
        z, since = self.drop(t)
        roll = 0.03 * (1 - math.exp(-1.6 * since)) if since > 0 else 0.0
        self.marble.location = (roll, 0, z)
        self.marble.rotation_euler = (0, roll / 0.18, 0)

    def apply(self, t, frame=None):
        getattr(self, "apply_" + self.a.concept)(t)
        if frame is not None:
            self.key_all(frame)


def args():
    p = argparse.ArgumentParser()
    p.add_argument("--concept", choices=list(LENGTH), required=True)
    p.add_argument("--variant", choices=["basic", "directed"], default="directed")
    p.add_argument("--gpu", action="store_true")
    p.add_argument("--w", type=int, default=540)
    p.add_argument("--h", type=int, default=960)
    p.add_argument("--samples", type=int, default=32)
    p.add_argument("--out", default="")
    p.add_argument("--stills", default="")
    p.add_argument("--key-at", dest="key_at", type=float, default=0.55)
    p.add_argument("--rim-at", dest="rim_at", type=float, default=1.65)
    p.add_argument("--glint-at", dest="glint_at", type=float, default=2.8)
    p.add_argument("--rack-at", dest="rack_at", type=float, default=0.75)
    p.add_argument("--dolly-at", dest="dolly_at", type=float, default=1.55)
    p.add_argument("--length", type=float, default=0.0, help="seconds; defaults to the concept's LENGTH")
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    a = p.parse_args(argv)
    a.length = a.length or LENGTH[a.concept]
    return a


def main():
    a = args()
    clip = Clip(a)
    sc = clip.sc
    sc.render.fps = FPS
    sc.render.image_settings.file_format = "PNG"
    sc.render.image_settings.color_depth = "8"
    out = os.path.abspath(a.out or f"{a.concept}_{a.variant}")
    os.makedirs(out, exist_ok=True)
    if a.concept == "sound":
        print("impacts", [round(x, 3) for x in clip.impacts()], flush=True)
    if a.stills:
        sc.render.use_motion_blur = False
        for tt in [float(x) for x in a.stills.split(",") if x.strip()]:
            clip.apply(tt)
            sc.render.filepath = os.path.join(out, f"still_{a.concept}_{a.variant}_{tt:05.2f}.png")
            bpy.ops.render.render(write_still=True)
            print("wrote", sc.render.filepath, flush=True)
        return
    bpy.context.preferences.edit.keyframe_new_interpolation_type = "LINEAR"
    n = int(round(a.length * FPS))
    for f in range(n):
        clip.apply(f / FPS, f)
    sc.render.use_motion_blur = True
    sc.render.motion_blur_shutter = 0.5
    if hasattr(sc.render, "motion_blur_position"):
        sc.render.motion_blur_position = "START"
    sc.frame_start, sc.frame_end = 0, n - 1
    sc.render.use_overwrite = False
    sc.render.use_placeholder = True
    sc.render.filepath = os.path.join(out, "f_")
    bpy.ops.render.render(animation=True)
    print("done", flush=True)


if __name__ == "__main__":
    main()
