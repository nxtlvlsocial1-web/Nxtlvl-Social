"""AI.NXTLVL "studio" reel: the animation. Every channel is computed per frame from the VO word timings
(plan/vo_words.json) and keyed linearly at 24 fps; hard cuts get a CONSTANT key so motion blur never smears across them.

Shots (seconds, from the VO):
  A 0.00  hero mid-turn, completes the turn and settles      ("Every ... flat shapes"; 3.40-5.06 is the 2D flat star)
  B 5.06  slow push-in, a decisive quarter turn on "Directed"
  C 10.46 wide truck, star low under the "four decisions" line
  D 15.54 Movement: wind-up 17.08, launch, overshoot 18.40, settle 19.68
  E 20.88 Light: flat fill, key on 22.32, rim on 23.40, core ignites 24.58
  F 26.06 Camera: f/1.4, focus on a dust mote, rack to the star 27.14, dolly in 28.94
  G 30.38 Sound: drop and impact 30.88, slow lift, heavy slam 33.36
  H 34.42 receipts: wide and calm under the HyperFrames panel
  I 41.56 finale: the star flies into the star spot of the nxtlvl wordmark (lands 43.90)
  J 44.46 hold for the CTA, core twinkles

Laptop (RTX 3050, OptiX):
  stills:  blender.exe -b --factory-startup -P anim.py -- --gpu --stills 0,9.6,17.6,18.4,22,25.2,26.5,28,30.9,33.4,38,43.2,45 --out DIR
  frames:  blender.exe -b --factory-startup -P anim.py -- --gpu --w 1080 --h 1920 --samples 160 --out DIR
"""
import argparse
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import bpy  # noqa: E402
from mathutils import Vector  # noqa: E402

import scene as S  # noqa: E402

FPS = 24
END = 48.0
BASE = 0.62  # the star's scale in the look-dev still
CUTS = [5.06, 10.46, 15.54, 20.88, 26.06, 30.38, 34.42]

# Wide camera for the receipts, finale and CTA; the finale lands the star on the wordmark's star.
CAM_W = (0.0, -10.5, 0.55)
LOOK_W = (0.0, 0.0, 0.55)
LOGO_PX = (797, 830)  # centre of the wordmark star on the 1080x1920 frame (wordmark 600 px wide at left 240, top 787)
LOGO_TIP_PX = 76  # its tip-to-tip size


# ---------------------------------------------------------------- easing
def clamp01(x):
    return max(0.0, min(1.0, x))


def seg(t, a, b):
    return clamp01((t - a) / (b - a))


def e_io(x):
    x = clamp01(x)
    return 4 * x ** 3 if x < 0.5 else 1 - (-2 * x + 2) ** 3 / 2


def e_out(x):
    x = clamp01(x)
    return 1 - (1 - x) ** 3


def e_in(x):
    x = clamp01(x)
    return x ** 3


def e_back(x, c=1.4):
    x = clamp01(x)
    return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2


def lerp(a, b, x):
    return a + (b - a) * x


def vlerp(a, b, x):
    return [lerp(p, q, x) for p, q in zip(a, b)]


def ring(u, k, w):
    """Damped ring after an event at u = 0 (1 at the event, dying out)."""
    return math.exp(-k * u) * math.cos(w * u) if u >= 0 else 0.0


def shake(u, amp, k=7.0, w=41.0):
    return amp * math.exp(-k * u) * math.sin(w * u) if u >= 0 else 0.0


def logo_target():
    depth = LOOK_W[1] - CAM_W[1]
    h = depth * 36.0 / 85.0  # sensor fit is the long (vertical) side
    w = h * 1080 / 1920
    x = CAM_W[0] + (LOGO_PX[0] / 1080 - 0.5) * w
    z = LOOK_W[2] + (0.5 - LOGO_PX[1] / 1920) * h
    s = (LOGO_TIP_PX / 1920 * h) / 2.0 / BASE
    return x, z, s


# ---------------------------------------------------------------- the shots
BASIC = False


def state(t):
    st = dict(x=0.0, y=0.0, z=0.15, s=1.0, sx=1.0, sz=1.0, turn=0.0, roll=-14.0,
              cam=[0.0, -7.4, 0.55], look=[0.0, 0.0, 0.25], fstop=2.0, focus=None,
              key=3400.0, rim=2600.0, fill=90.0, core=7.0, bd=1.0, mote=False,
              dust=[0.012 * math.sin(t * 0.31), 0.0, 0.015 * t])
    bob = 0.025 * math.sin(2 * math.pi * t / 3.6)

    if t < 5.06:  # A: hero completes its turn
        st["turn"] = lerp(-200.0, 8.0, e_back(seg(t, 0.0, 2.6), 1.1)) + 3.0 * max(0.0, t - 2.6)
        st["roll"] = lerp(-30.0, -18.0, e_out(seg(t, 0.0, 2.6)))
        st["z"] = 0.15 + bob
        st["cam"] = [0.0, lerp(-7.9, -7.3, e_io(seg(t, 0.0, 5.06))), 0.55]
    elif t < 10.46:  # B: push-in, quarter turn on "Directed"
        u = t - 5.06
        turn = 20.0 + 6.0 * u
        turn -= 7.0 * e_io(seg(t, 8.95, 9.3)) * (1 - seg(t, 9.3, 9.45))
        turn += 90.0 * e_back(seg(t, 9.3, 10.05), 1.2)
        st["turn"] = turn
        st["roll"] = lerp(-18.0, -9.0, e_io(seg(t, 5.06, 10.46)))
        st["z"] = 0.15 + bob
        st["cam"] = [0.0, lerp(-8.3, -6.9, e_io(seg(t, 5.06, 10.46))), lerp(0.35, 0.6, e_io(seg(t, 5.06, 10.46)))]
        st["look"] = [0.0, 0.0, 0.2]
    elif t < 15.54:  # C: wide truck, star low
        p = e_io(seg(t, 10.46, 15.54))
        st["turn"] = 150.0 + 8.0 * (t - 10.46)
        st["roll"] = -12.0
        st["z"] = -0.2 + bob
        st["cam"] = [lerp(-0.9, 0.9, p), -10.8, 0.9]
        st["look"] = [lerp(-0.25, 0.25, p), 0.0, 0.62]
    elif t < 20.88:  # D: Movement
        z0, z1 = -0.25, 0.32
        turn = 15.0 + 5.0 * (t - 15.54)
        roll = -10.0
        z = z0 + 0.6 * bob
        sx = sz = 1.0
        w = e_io(seg(t, 17.08, 17.85)) * (1 - seg(t, 17.85, 17.95))  # wind-up, released at launch
        z -= 0.16 * w
        sx += 0.14 * w
        sz -= 0.2 * w
        roll -= 14.0 * w
        turn -= 25.0 * e_io(seg(t, 17.08, 17.85))
        if t >= 17.85:
            p = e_out(seg(t, 17.85, 18.4))
            stretch = math.sin(math.pi * seg(t, 17.85, 18.25))
            z = lerp(z0 - 0.16, z1 + 0.32, p)
            sx, sz = 1 - 0.1 * stretch, 1 + 0.16 * stretch
            # the spin has its own, longer sine ease-out: full speed at the release, but the peak stays near 1050 deg/s
            # (about 26 deg per frame once the edit plays it 1.38x at 40 fps). The old cubic ease over 0.55 s peaked
            # near 2100 deg/s, ~72 deg per frame in the edit, which strobes on a four-pointed star.
            turn += 385.0 * math.sin(0.5 * math.pi * seg(t, 17.85, 18.65))
        if t >= 18.4:
            u = t - 18.4
            z = z1 + 0.32 * ring(u, 3.2, 7.5) + 0.6 * bob * seg(t, 18.4, 20.0)
            wob = 0.07 * math.exp(-4.0 * u) * math.sin(11.0 * u)
            sx, sz = 1 - 0.5 * wob, 1 + wob
            turn += 4.0 * u
        if BASIC:  # the decision switched off: constant-speed spin, a straight slide, no wind-up or settle
            turn = 15.0 + 70.0 * (t - 15.54)
            z = lerp(z0, z1, seg(t, 17.08, 18.4))
            roll, sx, sz = -10.0, 1.0, 1.0
        st.update(turn=turn, roll=roll, z=z, sx=sx, sz=sz)
        st["cam"] = [0.0, -7.6, 0.45]
        st["look"] = [0.0, 0.0, 0.25]
    elif t < 26.06:  # E: Light, built one source at a time
        on_key = e_out(seg(t, 22.32, 22.44))
        on_rim = e_out(seg(t, 23.40, 23.55))
        ign = e_out(seg(t, 24.58, 25.0))
        flash = math.exp(-((t - 25.0) / 0.14) ** 2)
        st["key"] = 3400.0 * on_key
        st["rim"] = 2600.0 * on_rim
        st["core"] = 7.0 * ign + 9.0 * flash
        st["fill"] = lerp(lerp(1100.0, 160.0, on_key), 90.0, ign)
        st["bd"] = lerp(lerp(0.3, 0.5, on_key), 1.0, e_io(seg(t, 24.58, 25.3)))
        st["turn"] = 150.0 + 9.0 * (t - 20.88)
        st["roll"] = -16.0
        st["z"] = 0.1 + bob
        st["cam"] = [0.3, -6.9, 0.5]
        st["look"] = [0.05, 0.0, 0.18]
    elif t < 30.38:  # F: Camera, rack focus then one dolly move
        st["fstop"] = 1.4
        st["mote"] = True
        st["turn"] = 40.0 + 6.0 * (t - 26.06)
        st["roll"] = -14.0
        st["z"] = 0.1 + bob
        st["cam"] = [0.0, lerp(-7.6, -6.2, e_io(seg(t, 28.94, 30.38))), 0.5]
        st["look"] = [0.0, 0.0, 0.22]
        st["focus"] = ("mote", e_io(seg(t, 27.14, 27.8)))
    elif t < 34.42:  # G: Sound, weight
        zr = -0.15
        turn = 25.0 + 3.0 * (t - 30.38)
        z, sx, sz = zr, 1.0, 1.0
        cz = 0.0
        if t < 30.88:  # the drop
            p = e_in(seg(t, 30.38, 30.88))
            z = lerp(2.6, zr, p)
            sz, sx = 1 + 0.15 * p, 1 - 0.07 * p
        else:
            d1 = ring(t - 30.88, 5.0, 12.0)
            sq = 0.25 * d1
            cz += shake(t - 30.88, 0.03)
            lift = e_io(seg(t, 31.8, 33.0))
            slam = e_in(seg(t, 33.15, 33.36))
            z = zr + 0.75 * lift * (1 - slam)
            if 31.8 <= t < 33.36:
                sq = 0.0
                sx, sz = 1 - 0.04 * slam, 1 + 0.12 * slam
            if t >= 33.36:
                sq = 0.34 * ring(t - 33.36, 4.5, 11.0)
                cz += shake(t - 33.36, 0.06)
                z = zr
            if not (31.8 <= t < 33.36):
                sz, sx = 1 - sq, 1 + 0.5 * sq
                z -= BASE * sq  # the bottom tip stays planted
        st.update(turn=turn, roll=-12.0, z=z, sx=sx, sz=sz)
        st["cam"] = [0.0, -7.8, 0.35 + cz]
        st["look"] = [0.0, 0.0, 0.15 + 0.6 * cz]
        jolt = shake(t - 30.88, 0.04, 5.0, 30.0) + shake(t - 33.36, 0.07, 5.0, 30.0)
        st["dust"][2] += jolt
    else:  # H, I, J on one wide camera
        tx, tz, ts = logo_target()
        st["cam"] = list(CAM_W)
        st["look"] = list(LOOK_W)
        def turn_h(tt):  # slow and mostly face-on under the receipts panel
            return 150.0 + 5.0 * (tt - 34.42)
        hold_z = 1.2
        if t < 42.6:  # H, and the gather on "One idea in"
            g = e_io(seg(t, 41.56, 42.6))
            st["turn"] = turn_h(t) - 20.0 * g
            st["roll"] = -12.0 + 4.0 * math.sin(t * 0.7)
            st["z"] = hold_z + bob + 0.12 * g
            st["y"] = 0.5 * g
            st["s"] = 1.0 - 0.06 * g
        else:  # I: swoop toward the lens, then dive into the wordmark's star spot; then J
            t0 = 42.6
            turn0 = turn_h(t0) - 20.0
            roll0 = -12.0 + 4.0 * math.sin(t0 * 0.7)
            # one and a half turns on a sine ease: at most ~17 deg a frame at 40 fps, so the spin stays smooth (the
            # four-point star repeats every 180 deg; the earlier two and a half turns strobed at ~52 deg a frame)
            target_turn = 360.0 * math.ceil(turn0 / 360.0) + 360.0
            p = e_io(seg(t, t0, 43.9))
            arc = math.sin(math.pi * p)
            st["x"] = lerp(0.0, tx, p) - 0.5 * arc
            st["y"] = lerp(0.5, 0.0, p) - 3.5 * arc
            st["z"] = lerp(hold_z + 0.12 + math.sin(2 * math.pi * t0 / 3.6) * 0.025, tz, p) + 0.25 * arc
            st["turn"] = lerp(turn0, target_turn, 0.5 - 0.5 * math.cos(math.pi * seg(t, t0, 43.9)))
            st["roll"] = lerp(roll0, 0.0, p)
            s = lerp(0.94, ts, e_in(p))
            if t >= 43.9:
                u = t - 43.9
                s = ts * (1 + 0.09 * math.exp(-6.0 * u) * math.sin(14.0 * u))
                st["turn"] = target_turn + 3.0 * math.exp(-5.0 * u) * math.sin(12.0 * u)
            st["s"] = s
            st["core"] = 7.0 + 14.0 * math.exp(-((t - 43.95) / 0.16) ** 2)
            if t >= 44.46:
                st["core"] += 1.6 * math.sin((t - 44.46) * 5.0) ** 2
    return st


# ---------------------------------------------------------------- rig
class Rig:
    def __init__(self, a):
        sa = argparse.Namespace(samples=a.samples, w=a.w, h=a.h, gpu=a.gpu, view="Standard", rot=0.0)
        self.sc = S.build(sa)
        D = bpy.data.objects
        self.star, self.cam = D["Star"], D["Camera"]
        self.key, self.rim, self.fill = D["Key"], D["Rim"], D["Fill"]
        self.core_em = bpy.data.materials["CoreGlow"].node_tree.nodes["Emission"].inputs["Strength"]
        self.bd_em = bpy.data.materials["Ethereal"].node_tree.nodes["Emission"].inputs["Strength"]
        col = self.sc.collection

        self.rig = D.new("Rig", None)
        self.spin = D.new("Spin", None)
        self.dustrig = D.new("DustRig", None)
        for ob in (self.rig, self.spin, self.dustrig):
            col.objects.link(ob)
        self.spin.parent = self.rig
        self.star.parent = self.spin
        self.star.location = (0, 0, 0)
        self.star.rotation_euler = (math.radians(90), 0, 0)
        self.star.scale = (1, 1, 1)
        for ob in D:
            if ob.name.startswith("Dust") and ob.type == "MESH":
                ob.parent = self.dustrig

        # foreground motes for the rack focus (shot F only); world positions sit in the shot-F frame
        mm = S.emit_mat("Mote", "#e6dcff", 6.0)
        self.motes = []
        # a far midnight card behind the gradient so the wide shots never see past its edge
        bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 9.4, 0), rotation=(math.radians(90), 0, 0))
        far = bpy.context.object
        far.name = "FarCard"
        far.scale = (18, 22, 1)
        far.data.materials.append(S.emit_mat("FarMidnight", "#14102b", 1.0))
        far.visible_shadow = False
        for i, (pos, r) in enumerate((((-0.09, -5.6, 0.62), 0.009), ((0.17, -6.2, 0.29), 0.003),
                                      ((0.13, -4.5, 0.78), 0.004), ((-0.21, -3.6, 0.08), 0.005))):
            bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=r, location=pos)
            m = bpy.context.object
            m.name = f"Mote{i}"
            m.data.materials.append(mm)
            m.visible_shadow = False
            self.motes.append(m)

        self.cam.data.dof.focus_object = None

    def apply(self, st, frame=None):
        r = self
        r.rig.location = (st["x"], st["y"], st["z"])
        k = BASE * st["s"]
        r.rig.scale = (k * st["sx"], k * st["sx"], k * st["sz"])
        r.spin.rotation_euler = (0.0, math.radians(st["roll"]), math.radians(st["turn"]))
        c = Vector(st["cam"])
        look = Vector(st["look"])
        r.cam.location = c
        r.cam.rotation_euler = (look - c).to_track_quat("-Z", "Y").to_euler()
        fwd = (look - c).normalized()
        star_d = (Vector((st["x"], st["y"], st["z"])) - c).dot(fwd)
        if st["focus"]:
            mote_d = (r.motes[0].location - c).dot(fwd)
            fd = lerp(mote_d, star_d, st["focus"][1])
        else:
            fd = star_d
        r.cam.data.dof.focus_distance = fd
        r.cam.data.dof.aperture_fstop = st["fstop"]
        r.key.data.energy = st["key"]
        r.rim.data.energy = st["rim"]
        r.fill.data.energy = st["fill"]
        r.core_em.default_value = st["core"]
        r.bd_em.default_value = st["bd"]
        for m in r.motes:
            m.hide_render = not st["mote"]
        r.dustrig.location = st["dust"]
        if frame is None:
            return
        f = frame
        r.rig.keyframe_insert("location", frame=f)
        r.rig.keyframe_insert("scale", frame=f)
        r.spin.keyframe_insert("rotation_euler", frame=f)
        r.cam.keyframe_insert("location", frame=f)
        r.cam.keyframe_insert("rotation_euler", frame=f)
        r.cam.data.dof.keyframe_insert("focus_distance", frame=f)
        r.cam.data.dof.keyframe_insert("aperture_fstop", frame=f)
        for lt in (r.key, r.rim, r.fill):
            lt.data.keyframe_insert("energy", frame=f)
        r.core_em.keyframe_insert("default_value", frame=f)
        r.bd_em.keyframe_insert("default_value", frame=f)
        for m in r.motes:
            m.keyframe_insert("hide_render", frame=f)
        r.dustrig.keyframe_insert("location", frame=f)

    def ids(self):
        return [self.rig, self.spin, self.cam, self.cam.data, self.key.data, self.rim.data, self.fill.data,
                bpy.data.materials["CoreGlow"].node_tree, bpy.data.materials["Ethereal"].node_tree,
                self.dustrig, *self.motes]


def fcurves(idb):
    ad = idb.animation_data
    if not ad or not ad.action:
        return []
    try:
        return list(ad.action.fcurves)
    except AttributeError:
        from bpy_extras import anim_utils
        cb = anim_utils.action_get_channelbag_for_slot(ad.action, ad.action_slot)
        return list(cb.fcurves) if cb else []


def bake(rig, f0, f1):
    bpy.context.preferences.edit.keyframe_new_interpolation_type = "LINEAR"
    for f in range(f0, f1 + 1):
        rig.apply(state(f / FPS), f)
    last = {math.ceil(c * FPS) - 1 for c in CUTS}
    n = 0
    for idb in rig.ids():
        for fc in fcurves(idb):
            for kp in fc.keyframe_points:
                if int(round(kp.co.x)) in last:
                    kp.interpolation = "CONSTANT"
                    n += 1
    print(f"baked frames {f0}-{f1}, {n} cut keys held", flush=True)


def args():
    p = argparse.ArgumentParser()
    p.add_argument("--gpu", action="store_true")
    p.add_argument("--w", type=int, default=540)
    p.add_argument("--h", type=int, default=960)
    p.add_argument("--samples", type=int, default=24)
    p.add_argument("--out", default="")
    p.add_argument("--stills", default="", help="comma-separated times in seconds; renders those moments only")
    p.add_argument("--start", type=float, default=0.0)
    p.add_argument("--end", type=float, default=END)
    p.add_argument("--step", type=int, default=1)
    p.add_argument("--save", default="")
    p.add_argument("--fps", type=int, default=24)
    p.add_argument("--basic", action="store_true", help="shot D with the movement decision switched off")
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    return p.parse_args(argv)


def main():
    global FPS, BASIC
    a = args()
    FPS = a.fps
    BASIC = a.basic  # all timing is in seconds, so any frame rate works
    rig = Rig(a)
    sc = rig.sc
    sc.render.fps = FPS
    sc.render.image_settings.file_format = "PNG"
    sc.render.image_settings.color_depth = "8"
    out = os.path.abspath(a.out or "frames")
    os.makedirs(out, exist_ok=True)

    if a.stills:
        sc.render.use_motion_blur = False
        for tt in [float(x) for x in a.stills.split(",") if x.strip()]:
            rig.apply(state(tt))
            sc.render.filepath = os.path.join(out, f"still_{tt:06.2f}.png")
            bpy.ops.render.render(write_still=True)
            print("wrote", sc.render.filepath, flush=True)
        return

    f0 = int(round(a.start * FPS))
    f1 = int(round(a.end * FPS)) - 1
    bake(rig, max(0, f0 - 1), max(int(END * FPS) - 1, f1 + 1))  # keyed through the last frame asked for, even past 48 s
    sc.render.use_motion_blur = True
    sc.render.motion_blur_shutter = 0.5
    if hasattr(sc.render, "motion_blur_position"):
        sc.render.motion_blur_position = "START"
    elif hasattr(sc.cycles, "motion_blur_position"):
        sc.cycles.motion_blur_position = "START"
    sc.frame_start, sc.frame_end, sc.frame_step = f0, f1, a.step
    sc.render.use_overwrite = False
    sc.render.use_placeholder = True
    sc.render.filepath = os.path.join(out, "f_")
    if a.save:
        bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(a.save))
    bpy.ops.render.render(animation=True)
    print("done", flush=True)


if __name__ == "__main__":
    main()
