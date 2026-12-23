"""Animation for "Urban canyon": the ZUREL GT drives the avenue, the GPS signal falls from space, bounces tower to
tower and reaches the car late; 13 shots cut to the voiceover (voice/vo.mp3, word times in build/whisper_words.json).

    blender -b --factory-startup -P blender/urban.py -- --mode render --shot all --quality final --out plates/final
    blender -b --factory-startup -P blender/urban.py -- --mode frames --frames 40,400 --quality preview --out stills/a1
    blender -b --factory-startup -P blender/urban.py -- --mode tracks --out build/tracks.json

Frame f is film time f / FPS seconds.
"""
import json
import math
import os
from types import SimpleNamespace

import bmesh
import bpy
import numpy as np
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Matrix, Vector

FPS = 35
# (name, start s, end s): cut on the voice
SHOTS = [("S1", 0.00, 1.95), ("S2", 1.95, 3.70), ("S3", 3.70, 6.30), ("S4", 6.30, 9.00), ("S5", 9.00, 11.40),
         ("S6", 11.40, 15.20), ("S7", 15.20, 17.45), ("S8", 17.45, 18.90), ("S9", 18.90, 20.15),
         ("S10", 20.15, 22.30), ("S11", 22.30, 25.15), ("S12", 25.15, 28.00), ("S13", 28.00, 33.00)]
V = 14.0            # m/s
Y0 = 40.0
X0, X1 = 5.0, 1.67  # middle lane, then the lane change to the left lane ("feels every turn")
LC = (19.0, 20.3)
FIN_LIGHT_T = 10.28
# beam segments: (start s, arrive s) for sky->landmark, then the three bounces, then -> the car
BEAM_T = [(3.80, 5.74), (6.62, 6.98), (7.78, 8.10), (8.22, 8.48), (9.55, 10.28)]
BEAM_OFF = (15.6, 16.9)
BEAM_CLOSE = ("S5", "S7")   # shots beside the car: the last segment is slimmer and dimmer there, so it reads as a signal
BEAM_CLOSE_W, BEAM_CLOSE_E = 0.30, 0.35   # (radius and light, against the aerial shots)


def frame_of(t):
    return round(t * FPS)


def shot_frames():
    return [(n, frame_of(a), frame_of(b) - 1) for n, a, b in SHOTS]


def shot_of(f):
    for n, f0, f1 in shot_frames():
        if f0 <= f <= f1:
            return n, f0, f1
    return SHOTS[-1][0], 0, 0


def ss(a, b, x):
    t = min(1.0, max(0.0, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)


def ease(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3 - 2 * t)


def car_state(T):
    y = Y0 + V * T
    u = ss(LC[0], LC[1], T)
    t = min(1.0, max(0.0, (T - LC[0]) / (LC[1] - LC[0])))
    vx = (X1 - X0) * 6 * t * (1 - t) / (LC[1] - LC[0])
    x = X0 + (X1 - X0) * u
    yaw = math.atan2(-vx, V)
    return Vector((x, y, 0.0)), yaw


def car_mat(T):
    p, yaw = car_state(T)
    return Matrix.Translation(p) @ Matrix.Rotation(yaw, 4, "Z")


def on_car(T, local):
    return car_mat(T) @ Vector(local)


def shake(T, amp, f=1.0):
    return Vector((amp * (math.sin(T * 7.1 * f) * 0.6 + math.sin(T * 13.3 * f + 1.2) * 0.4),
                  amp * (math.sin(T * 5.3 * f + 2.0) * 0.5 + math.sin(T * 11.7 * f) * 0.3),
                  amp * (math.sin(T * 9.4 * f + 0.7) * 0.6 + math.sin(T * 17.9 * f + 0.3) * 0.3)))


# ------------------------------------------------------------------------------------------- cameras
def shot_state(U, name, T, lt, dur):
    """-> camera position, target, lens mm, f-stop, focus distance (None = target)."""
    u = ease(lt / dur)
    v = lt / dur
    cp_car, _ = car_state(T)
    gps = U.GPS_LOCAL[0]
    if name == "S1":     # aerial push down the avenue toward the landmark at sunset
        cp = Vector((-2.0, -140.0 + 70.0 * v, 150.0 - 22.0 * v)) + shake(T, 0.25, 0.4)
        return cp, Vector((6.0, 1100.0, 165.0 - 10 * v)), 24.0, 11.0, None
    if name == "S2":     # low on the roof: the GPS fin against the towers
        cp = on_car(T, (0.2 - 0.04 * u, gps.y - 0.6 + 0.1 * u, gps.z + 0.0)) + shake(T, 0.003, 2.0)
        tgt = on_car(T, (0.0, gps.y + 1.5, gps.z + 0.75))
        return cp, tgt, 20.0, 5.6, (on_car(T, (gps.x, gps.y, gps.z + 0.05)) - cp).length
    if name == "S3":     # looking up the landmark as the signal falls onto its crown
        cp = Vector((-6.0 + 2.0 * u, 1035.0 + 8.0 * u, 5.0 + 5.0 * u))
        return cp, Vector((40.0, 1135.0, 300.0 + 120.0 * u)), 16.0, 16.0, None
    if name == "S4":     # mid-canyon: whip with the beam, tower to tower, down toward the street
        cp = Vector((2.0, 770.0 - 260.0 * v, 150.0 - 85.0 * u)) + shake(T, 0.4, 0.8)
        B = U.BEAM_PTS
        k1 = ss(6.55, 7.05, T)
        k2 = ss(7.7, 8.15, T)
        k3 = ss(8.15, 8.55, T)
        tgt = B[1].lerp(B[2], k1).lerp(B[3], k2).lerp(B[4], k3)
        return cp, tgt, 20.0, 11.0, None
    if name == "S5":     # high behind the car: the last bounce reaches the roof, late
        cp = on_car(T, (-5.5 + 1.0 * u, -13.0 + 3.0 * u, 8.5 - 2.0 * u)) + shake(T, 0.03, 1.5)
        return cp, on_car(T, (0.0, 1.0, 0.9)), 30.0, 8.0, None
    if name == "S6":     # straight down: the map view (the GPS dot jumps in the overlay)
        cp = Vector((0.6 * cp_car.x, cp_car.y + 7.0, 150.0 - 45.0 * u))
        return cp, Vector((0.6 * cp_car.x, cp_car.y + 7.0, 0.0)), 24.0, 22.0, None
    if name == "S7":     # low ahead of the car, looking back: it stops trusting the sky
        cp = on_car(T, (3.4 - 0.6 * u, 8.6 - 1.4 * u, 0.55 + 0.15 * u)) + shake(T, 0.012, 2.0)
        return cp, on_car(T, (0.0, 0.2, 0.85)), 30.0, 4.0, None
    if name == "S8":     # the front wheel: counting rotations
        cp = on_car(T, (2.05, 1.55 + 1.05 - 0.3 * u, 0.5)) + shake(T, 0.004, 3.0)
        return cp, on_car(T, (0.9, 1.55, 0.4)), 45.0, 3.2, None
    if name == "S9":     # high rear three-quarter through the lane change: every turn
        cp = on_car(T, (-3.6, -9.5, 5.2)) + shake(T, 0.02, 2.0)
        return cp, on_car(T, (0.0, 1.5, 0.6)), 28.0, 8.0, None
    if name == "S10":    # the car's own front camera: what it sees
        cp = on_car(T, (0.0, 2.35, 1.12)) + shake(T, 0.006, 3.0)
        return cp, on_car(T, (0.0, 60.0, 4.0)), 22.0, 16.0, 30.0
    if name == "S11":    # orbit as the estimates drift, then hold
        a = math.radians(-20 - 95 * u)
        r = 7.5 - 1.5 * u
        cp = on_car(T, (r * math.cos(a), r * math.sin(a), 1.6 + 2.8 * u)) + shake(T, 0.01, 1.0)
        return cp, on_car(T, (0.0, 0.0, 0.75)), 30.0, 5.6, None
    if name == "S12":    # straight down again, higher: the dot holds, street by street
        cp = Vector((0.6 * cp_car.x, cp_car.y + 10.0, 95.0 + 85.0 * u))
        return cp, Vector((0.6 * cp_car.x, cp_car.y + 10.0, 0.0)), 24.0, 22.0, None
    if name == "S13":    # crane up and back from the car to the skyline
        k = ease(min(1.0, lt / 3.2)) ** 1.3
        a = on_car(T, (-1.6, -9.0, 2.2))
        cp = a.lerp(Vector((cp_car.x - 4.0, cp_car.y - 120.0, 95.0)), k) + shake(T, 0.02 + 0.2 * k, 0.6)
        ct = on_car(T, (0.0, 2.0, 1.0)).lerp(Vector((10.0, 1100.0, 170.0)), ease(min(1.0, lt / 2.6)) ** 1.5)
        lens = 30.0 - 6.0 * k
        return cp, ct, lens, 11.0, None
    raise KeyError(name)


def look_quat(d):
    """Camera rotation looking along d; world up, or +Y up the frame when looking nearly straight down."""
    d = d.normalized()
    hint = Vector((0, 0, 1)) if abs(d.z) < 0.97 else Vector((0, 1, 0))
    z = -d
    x = hint.cross(z).normalized()
    y = z.cross(x)
    m = Matrix((x, y, z)).transposed()
    return m.to_quaternion()


def animate_camera(U, cam):
    cam.rotation_mode = "QUATERNION"
    prevq = None
    for (name, a, b), (_, f0, f1) in zip(SHOTS, shot_frames()):
        dur = b - a
        # the extra key holds the shot past the end of the shutter (0.5), or the last frame smears toward the next camera
        for f in list(range(f0, f1 + 1)) + [f1 + 0.6]:
            T = f / FPS
            cp, ct, lens, fstop, fd = shot_state(U, name, T, T - a, dur)
            q = look_quat(ct - cp)
            if prevq is not None and f != f0 and q.dot(prevq) < 0:
                q.negate()
            prevq = q
            cam.location = cp
            cam.rotation_quaternion = q
            cam.keyframe_insert("location", frame=f)
            cam.keyframe_insert("rotation_quaternion", frame=f)
            cam.data.lens = lens
            cam.data.keyframe_insert("lens", frame=f)
            cam.data.dof.focus_distance = fd if fd else (ct - cp).length
            cam.data.dof.aperture_fstop = fstop
            cam.data.dof.keyframe_insert("focus_distance", frame=f)
            cam.data.dof.keyframe_insert("aperture_fstop", frame=f)


# ------------------------------------------------------------------------------------------- vehicle, traffic
def total_frames():
    return shot_frames()[-1][2] + 1


def animate_vehicle(U, veh, wheels):
    R = 0.40
    for f in list(range(0, total_frames() + 1)):
        T = f / FPS
        p, yaw = car_state(T)
        veh.location = p
        veh.rotation_euler = (0.0, 0.0, yaw)
        veh.keyframe_insert("location", frame=f)
        veh.keyframe_insert("rotation_euler", frame=f)
        for w in wheels:
            w.rotation_euler = (-(V * T) / R, 0.0, 0.0)
            w.keyframe_insert("rotation_euler", frame=f)


def animate_wheel_light(U):
    """A soft key beside the front wheel, on only for the close-up (S8): the street alone leaves the wheel almost black."""
    energy = float(os.environ.get("UC_WHEELKEY", "170"))
    lt = bpy.data.lights.new("WheelKey", "AREA")
    lt.shape = "RECTANGLE"
    lt.size, lt.size_y = 1.6, 0.7
    lt.color = (0.80, 0.90, 1.0)
    lo = bpy.data.objects.new("WheelKey", lt)
    bpy.context.scene.collection.objects.link(lo)
    lo.visible_camera = False
    lo.rotation_mode = "QUATERNION"
    _, f0, f1 = [s for s in shot_frames() if s[0] == "S8"][0]
    for f in range(f0 - 1, f1 + 2):
        T = f / FPS
        a, b = on_car(T, (2.7, 3.1, 1.7)), on_car(T, (0.95, 1.55, 0.35))
        lo.location = a
        lo.rotation_quaternion = (b - a).to_track_quat("-Z", "Y")
        lo.hide_render = not (f0 <= f <= f1)
        lt.energy = energy if f0 <= f <= f1 else 0.0
        for key in ("location", "rotation_quaternion", "hide_render"):
            lo.keyframe_insert(key, frame=f)
        lt.keyframe_insert("energy", frame=f)
    linear(lo)
    for fc in lt.animation_data.action.fcurves:
        for k in fc.keyframe_points:
            k.interpolation = "CONSTANT"


def linear(obj):
    ad = obj.animation_data
    if ad and ad.action:
        for fc in getattr(ad.action, "fcurves", []):
            for k in fc.keyframe_points:
                k.interpolation = "LINEAR"


def animate_traffic(U, cars):
    rng = np.random.default_rng(23)
    lanes = [(1, V), (2, V), (3, 0.93 * V), (-1, -12.0), (-2, -13.5), (-3, -11.0)]
    slots = []
    for lane, sp in lanes:
        y = -160.0 if sp > 0 else -60.0
        while y < (900.0 if sp > 0 else 1700.0):
            y += float(rng.uniform(16.0, 48.0))
            if lane in (1, 2) and abs(y - Y0) < 30.0:
                continue
            slots.append((lane, sp, y))
    rng.shuffle(slots)
    tend = total_frames() / FPS
    used = 0
    for e, (lane, sp, y) in zip(cars, slots):
        x = lane * 3.33 - math.copysign(1.66, lane)
        e.rotation_euler = (0, 0, 0.0 if sp > 0 else math.pi)
        e.location = (x, y, 0.0)
        e.keyframe_insert("location", frame=0)
        e.location = (x, y + sp * tend, 0.0)
        e.keyframe_insert("location", frame=total_frames())
        linear(e)
        used += 1
    for e in cars[used:]:
        e.hide_render = True
    print(f"traffic: {used} cars moving, {len(cars) - used} parked off")


# ------------------------------------------------------------------------------------------- the signal
def beam_points(U):
    pts = [Vector((-650.0, 2400.0, 3200.0)), Vector((U.LANDMARK[0], U.LANDMARK[2] + 10, 310.0))]
    for (s, y, z) in ((-1, 830.0, 175.0), (1, 600.0, 105.0), (-1, 420.0, 48.0)):
        xf = U.front_box(s, y, z)
        pts.append(Vector((xf if xf is not None else s * 16.0, y, z)))
    return pts


def unit_cyl(name, r, mat, coll):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=16, radius1=r, radius2=r, depth=1.0,
                          matrix=Matrix.Translation((0, 0, 0.5)))
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    me.materials.append(mat)
    o = bpy.data.objects.new(name, me)
    coll.objects.link(o)
    o.visible_shadow = False
    return o


def sphere(name, r, mat, coll):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=24, v_segments=12, radius=r)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    me.materials.append(mat)
    for p in me.polygons:
        p.use_smooth = True
    o = bpy.data.objects.new(name, me)
    coll.objects.link(o)
    o.visible_shadow = False
    return o


def animate_beam(U, coll):
    beam = U.emit("BeamA", (0.55, 0.85, 1.0, 1), 70.0)
    core = U.emit("BeamCore", (0.9, 0.97, 1.0, 1), 160.0)
    beam_c = U.emit("BeamCar", (0.55, 0.85, 1.0, 1), 70.0)
    core_c = U.emit("BeamCarCore", (0.9, 0.97, 1.0, 1), 160.0)
    car_mats = [(n.inputs["Strength"], n.inputs["Strength"].default_value) for m in (beam_c, core_c)
                for n in m.node_tree.nodes if n.type == "EMISSION"]
    assert len(car_mats) == 2, "one emission node in each of the car segment's materials"
    flare = U.emit("FlareA", (0.7, 0.9, 1.0, 1), 160.0)
    P = U.BEAM_PTS
    segs = []
    for i in range(5):
        r = 1.2 if i == 0 else (0.22 if i == 4 else 0.38)
        o = unit_cyl(f"BeamSeg{i}", r, beam_c if i == 4 else beam, coll)
        c = unit_cyl(f"BeamCore{i}", r * 0.35, core_c if i == 4 else core, coll)
        segs.append((o, c))
    head = sphere("BeamHead", 1.0, core, coll)
    flares = [sphere(f"Flare{i}", 1.0, flare, coll) for i in range(5)]
    lights = []
    for i in range(5):
        lt = bpy.data.lights.new(f"BounceL{i}", "POINT")
        lt.color = (0.6, 0.85, 1.0)
        lt.shadow_soft_size = 1.5 if i < 4 else 0.2
        lo = bpy.data.objects.new(f"BounceL{i}", lt)
        coll.objects.link(lo)
        lights.append(lo)
    for f in range(0, total_frames() + 1):
        T = f / FPS
        gps = on_car(T, U.GPS_LOCAL[0])
        ends = P[1:] + [gps]
        fade = 1.0 - ss(BEAM_OFF[0], BEAM_OFF[1], T)
        close = shot_of(min(f, total_frames() - 1))[0] in BEAM_CLOSE
        for sock, e in car_mats:
            sock.default_value = e * (BEAM_CLOSE_E if close else 1.0)
            sock.keyframe_insert("default_value", frame=f)
        tip = None
        for i, ((o, c), (t0, t1)) in enumerate(zip(segs, BEAM_T)):
            a, b = P[i], ends[i]
            k = ss(t0, t1, T) if i else min(1.0, max(0.0, (T - t0) / (t1 - t0))) ** 1.6
            if i:
                k = min(1.0, max(0.0, (T - t0) / (t1 - t0)))
            d = b - a
            L = d.length * k
            vis = k > 0.002 and fade > 0.01
            rot = d.normalized().to_track_quat("Z", "Y").to_euler()
            slim = BEAM_CLOSE_W if close and i == 4 else 1.0
            for ob, w in ((o, slim), (c, slim)):
                ob.location = a
                ob.rotation_euler = rot
                ob.scale = (fade * w, fade * w, max(L, 0.001))
                ob.hide_render = not vis
                ob.keyframe_insert("location", frame=f)
                ob.keyframe_insert("rotation_euler", frame=f)
                ob.keyframe_insert("scale", frame=f)
                ob.keyframe_insert("hide_render", frame=f)
            if 0.0 < k < 1.0:
                tip = (a + d * k, i)
            # impact flare: pops on arrival, settles, fades with the beam
            since = T - t1
            pop = 0.0 if since < 0 else (1.0 + 1.6 * math.exp(-since * 5.0))
            fr = flares[i]
            size = (3.2 if i == 0 else (0.18 if i == 4 else 1.4)) * pop * fade
            fr.location = b
            fr.scale = (size, size, size)
            fr.hide_render = size < 0.003
            for key in ("location", "scale", "hide_render"):
                fr.keyframe_insert(key, frame=f)
            lo = lights[i]
            lo.location = b + (Vector((0, 0, 0.35)) if i == 4 else Vector((0, 0, 0)))
            lo.data.energy = (2.0e5 if i == 0 else (80.0 if i == 4 else 3.0e4)) * pop * fade
            lo.keyframe_insert("location", frame=f)
            lo.data.keyframe_insert("energy", frame=f)
        if tip is None:
            head.hide_render = True
            head.location = P[0]
            hs = 0.001
        else:
            head.hide_render = False
            head.location = tip[0]
            hs = 2.4 if tip[1] == 0 else ((0.10 if close else 0.25) if tip[1] == 4 else 0.9)
        head.scale = (hs, hs, hs)
        for key in ("location", "scale", "hide_render"):
            head.keyframe_insert(key, frame=f)


# ------------------------------------------------------------------------------------------- tracks for overlays
def track_points(U):
    """Facade corners ahead of the car, for the camera-matching overlay in S10."""
    pts = []
    for (s, xf, y0, y1, z0, z1) in U.FRONT:
        if 300.0 < y0 < 760.0:
            for z in (8.0, 22.0, 40.0, 64.0):
                if z0 < z < z1:
                    pts.append(Vector((xf, y0, z)))
    return pts[:60]


def export_tracks(U, cam, out):
    sc = bpy.context.scene
    sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 1080, 1920, 100
    feats = track_points(U)
    wrong = {"street": Vector((-38.0, 300.0, 0.0)), "turn": Vector((34.0, 200.0, 0.0))}   # a side street ahead, one behind
    data = {"fps": FPS, "frames": total_frames(), "shots": {n: [a, b] for n, a, b in shot_frames()},
            "car": [], "fin": [], "wheel": [], "ground": [], "wrong_street": [], "wrong_turn": [], "feat": [],
            "px_per_m": [], "beam_hits": [[round(a, 3), round(b, 3)] for a, b in BEAM_T]}

    def scr(v):
        c = world_to_camera_view(sc, cam, v)
        return [round(c.x, 4), round(1.0 - c.y, 4), 1 if c.z > 0 else 0]
    for f in range(total_frames()):
        sc.frame_set(f)
        T = f / FPS
        p, _ = car_state(T)
        data["car"].append(scr(on_car(T, (0, 0, 0.8))))
        data["fin"].append(scr(on_car(T, U.GPS_LOCAL[0])))
        data["wheel"].append(scr(on_car(T, (0.98, 1.55, 0.40))))
        data["ground"].append(scr(on_car(T, (0, 0, 0.0))))
        data["wrong_street"].append(scr(wrong["street"]))
        data["wrong_turn"].append(scr(wrong["turn"]))
        a, b = world_to_camera_view(sc, cam, p), world_to_camera_view(sc, cam, p + Vector((10.0, 0, 0)))
        data["px_per_m"].append(round(abs(b.x - a.x) * 108.0, 3))
        if shot_of(f)[0] == "S10":
            data["feat"].append([scr(v) for v in feats])
        else:
            data["feat"].append([])
    with open(out, "w") as fh:
        json.dump(data, fh, separators=(",", ":"))
    print("tracks:", out, total_frames())


# ------------------------------------------------------------------------------------------- setup + render
def setup(G, W):
    U = SimpleNamespace(**G)
    U.BEAM_PTS = beam_points(U)
    G["BEAM_PTS"] = U.BEAM_PTS
    sc = bpy.context.scene
    sc.render.fps = FPS
    sc.frame_start, sc.frame_end = 0, total_frames() - 1
    animate_vehicle(U, W["veh"], W["wheels"])
    animate_traffic(U, W["traffic"])
    animate_beam(U, G["new_coll"]("BeamAnim"))
    animate_wheel_light(U)
    cam = bpy.data.objects.new("Cam", bpy.data.cameras.new("Cam"))
    sc.collection.objects.link(cam)
    cam.data.sensor_fit = "AUTO"
    cam.data.sensor_width = 36.0
    cam.data.clip_start = 0.03
    cam.data.clip_end = 20000.0
    cam.data.dof.use_dof = True
    cam.data.dof.aperture_blades = 7
    sc.camera = cam
    animate_camera(U, cam)
    try:
        sc.render.motion_blur_position = "START"
    except Exception:
        pass
    return U, cam


def render_shot(name, out, lim=None):
    _, f0, f1 = [s for s in shot_frames() if s[0] == name][0]
    if lim:
        f0, f1 = max(f0, lim[0]), min(f1, lim[1])
        if f0 > f1:
            return
    sc = bpy.context.scene
    sc.frame_start, sc.frame_end = f0, f1
    os.makedirs(out, exist_ok=True)
    sc.render.filepath = os.path.join(out, "f_####")
    sc.render.use_file_extension = True
    import time
    t = time.time()
    bpy.ops.render.render(animation=True)
    print(f"shot {name} frames {f0}-{f1} in {time.time() - t:.0f}s", flush=True)


def render_frames(frames, out):
    import time
    os.makedirs(out, exist_ok=True)
    sc = bpy.context.scene
    for f in frames:
        sc.frame_set(f)
        sc.render.filepath = os.path.join(out, f"f_{f:04d}.jpg")
        t = time.time()
        bpy.ops.render.render(write_still=True)
        print(f"frame {f} shot {shot_of(f)[0]} {time.time() - t:.1f}s", flush=True)
