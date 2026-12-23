"""Hook, top of the split (1080x860, 10.4 s): a glossy 3D heart racing in a panic, then calming.
0-4.8 s ("...technique I use to stop it"): it beats fast (2.6/s), deep rose-red light, a spiky racing heartbeat line,
jittery red sparks, a slight camera shake. 4.8-6.4 s it slows; from "60 seconds" on: a calm beat (1/s), the light turns
soft cream and peach, the line becomes a gentle wave in teal, the sparks settle into a slow gold drift.
"""
import math
import os
import sys

import bmesh
import bpy

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib3d import (args, area_light, camera, clamp, emission, fresh, glare, lerp, noise1, on_frame, principled, render,
                   setup, smooth, sphere, world_color)

A = args()
sc = setup(fresh(), A, 1080, 860, 10.6)
T_CALM0, T_CALM1 = 4.8, 6.4


def calm(t):
    return smooth(T_CALM0, T_CALM1, t)


def rate(t):
    return lerp(2.6, 1.0, calm(t))


def phase(t):                                   # beats so far: the integral of the rate
    n, dt, p = int(t / 0.01), 0.01, 0.0
    for k in range(n):
        p += rate(k * dt) * dt
    return p + rate(t) * (t - n * dt)


def lubdub(p):
    f = p % 1.0
    return math.exp(-((f - 0.06) / 0.05) ** 2) + 0.55 * math.exp(-((f - 0.26) / 0.06) ** 2)


# ---------- the heart: a sphere pushed out to the classic heart surface ----------
def f_heart(x, y, z):
    return (x * x + 2.25 * y * y + z * z - 1) ** 3 - x * x * z ** 3 - 0.1125 * y * y * z ** 3


me = bpy.data.meshes.new("Heart")
bm = bmesh.new()
bmesh.ops.create_uvsphere(bm, u_segments=160, v_segments=96, radius=1.0)
for v in bm.verts:
    d = v.co.normalized()
    lo, hi = 0.0, 1.8
    for _ in range(40):
        mid = (lo + hi) / 2
        if f_heart(*(d * mid)) < 0:
            lo = mid
        else:
            hi = mid
    v.co = d * lo
bm.to_mesh(me)
bm.free()
for p in me.polygons:
    p.use_smooth = True
heart_m, heart_b = principled("HeartMat", (0.85, 0.06, 0.12), rough=0.18, coat=1.0, sss=0.0, emit=(1.0, 0.1, 0.15), emit_str=0.0)
heart_b.inputs["Coat Roughness"].default_value = 0.05
heart_b.inputs["Subsurface Radius"].default_value = (1.0, 0.25, 0.2)
heart_b.inputs["Subsurface Scale"].default_value = 0.15
me.materials.append(heart_m)
heart = bpy.data.objects.new("Heart", me)
sc.collection.objects.link(heart)
sub = heart.modifiers.new("sub", "SUBSURF")
sub.levels = sub.render_levels = 1
heart.rotation_euler = (0, 0, 0)

# ---------- the heartbeat line behind it ----------
N = 260
cu = bpy.data.curves.new("ECG", "CURVE")
cu.dimensions = "3D"
cu.bevel_depth = 0.022
cu.bevel_resolution = 3
sp = cu.splines.new("POLY")
sp.points.add(N - 1)
ecg_m, ecg_em = emission("ECGMat", (1.0, 0.15, 0.2), 9.0)
cu.materials.append(ecg_m)
ecg = bpy.data.objects.new("ECG", cu)
sc.collection.objects.link(ecg)


def ecg_shape(u):                               # one beat of a heartbeat trace, u in [0, 1)
    return (0.10 * math.exp(-((u - 0.18) / 0.03) ** 2) - 0.12 * math.exp(-((u - 0.38) / 0.012) ** 2)
            + 0.95 * math.exp(-((u - 0.42) / 0.012) ** 2) - 0.25 * math.exp(-((u - 0.46) / 0.012) ** 2)
            + 0.22 * math.exp(-((u - 0.70) / 0.05) ** 2))


# ---------- sparks ----------
NS = 140
spark_m, spark_em = emission("SparkMat", (1.0, 0.2, 0.25), 14.0)
proto = None
sparks = []
for k in range(NS):
    s = sphere(sc, f"sp{k}", 0.022, (0, 0, 0), spark_m, seg=10, ring=6, mesh=proto)
    proto = s.data
    sparks.append(s)

# ---------- set, light, camera ----------
bg = world_color(sc, (0.30, 0.07, 0.09), 1.0)
floor_m, floor_b = principled("Floor", (0.9, 0.7, 0.66), rough=0.35)
bpy.ops.mesh.primitive_plane_add(size=40, location=(0, 0, -1.55))
floor = bpy.context.active_object
floor.data.materials.append(floor_m)
key = area_light(sc, "Key", (-3.2, -3.5, 3.0), (0, 0, 0.2), 900, 3.0)
rim = area_light(sc, "Rim", (3.0, 3.0, 2.2), (0, 0, 0.2), 1400, 2.5)
fill = area_light(sc, "Fill", (3.5, -3.0, -0.4), (0, 0, 0), 250, 4.0)
cam = camera(sc, (0, -7.4, 0.55), (0, 0, 0.05), lens=58, dof=7.3, fstop=4.0)
glare(sc, "BLOOM", size=7, threshold=0.9)

RED_BG, CALM_BG = (0.30, 0.07, 0.09), (1.0, 0.74, 0.62)
RED_FL, CALM_FL = (0.55, 0.20, 0.22), (0.98, 0.78, 0.68)
RED_E, CALM_E = (1.0, 0.12, 0.18), (0.20, 0.85, 0.80)
RED_S, CALM_S = (1.0, 0.18, 0.24), (1.0, 0.78, 0.38)
SPK = [(k * 2.399963 % (2 * math.pi), (k * 0.6180339) % 1.0, ((k * 7919) % 101) / 101.0) for k in range(NS)]


def frame(t):
    c = calm(t)
    b = lubdub(phase(t))
    s = 0.86 * (1 + 0.075 * b * lerp(1.0, 0.7, c))
    heart.scale = (s, s * 0.92, s)
    heart.location = (0, 0, 0.12)
    heart.rotation_euler = (0.08 * math.sin(t * 0.7), 0, 0.35 * math.sin(t * 0.45) + 0.2)
    heart_b.inputs["Base Color"].default_value = (*lerp((0.80, 0.04, 0.10), (0.92, 0.16, 0.26), c), 1)
    heart_b.inputs["Emission Color"].default_value = (*lerp((1.0, 0.08, 0.12), (1.0, 0.45, 0.45), c), 1)
    heart_b.inputs["Emission Strength"].default_value = (0.25 + 1.6 * b) * lerp(1.0, 0.2, c)
    bg.inputs[0].default_value = (*lerp(RED_BG, CALM_BG, c), 1)
    bg.inputs[1].default_value = lerp(0.6, 0.62, c)
    floor_b.inputs["Base Color"].default_value = (*lerp(RED_FL, CALM_FL, c), 1)
    key.data.color = lerp((1.0, 0.55, 0.55), (1.0, 0.93, 0.86), c)
    key.data.energy = lerp(700, 1000, c)
    rim.data.color = lerp((1.0, 0.25, 0.3), (0.55, 0.95, 0.92), c)
    # the trace scrolls left; panic: tall, crowded spikes; calm: a slow, low wave
    speed = lerp(3.2, 1.2, c)
    per = lerp(1.25, 2.4, c)
    pts = cu.splines[0].points
    for i in range(N):
        x = -4.6 + 9.2 * i / (N - 1)
        u = ((x + speed * t) / per) % 1.0
        z = lerp(ecg_shape(u) * 1.15, 0.12 * math.sin(2 * math.pi * u) + 0.25 * ecg_shape(u), c)
        z += 0.03 * noise1(x * 3 + t * 9, 3) * (1 - c)
        pts[i].co = (x, 1.8, 0.0 + z, 1)
    ecg_em.inputs[0].default_value = (*lerp(RED_E, CALM_E, c), 1)
    ecg_em.inputs[1].default_value = lerp(9.0, 5.0, c)
    # sparks: a jittery storm that settles into a slow, wide drift
    spark_em.inputs[0].default_value = (*lerp(RED_S, CALM_S, c), 1)
    spark_em.inputs[1].default_value = lerp(14.0, 8.0, c)
    for k, (a0, h0, r0) in enumerate(SPK):
        ang = a0 + t * lerp(1.9, 0.25, c) * (0.6 + r0)
        rad = lerp(1.25 + 0.9 * r0, 1.8 + 1.6 * r0, c)
        jit = (1 - c) * 0.09
        x = math.cos(ang) * rad + jit * noise1(t * 14 + k, 1)
        y = math.sin(ang) * rad * 0.6 + 0.4 + jit * noise1(t * 13 + k, 2)
        z = -1.0 + 2.6 * h0 + lerp(0.25 * math.sin(t * 4 + k), 0.18 * math.sin(t * 0.8 + k), c) + jit * noise1(t * 15 + k, 4)
        sparks[k].location = (x, y, z)
        sc_ = lerp(1.0, 0.8, c) * (0.6 + 0.8 * r0)
        sparks[k].scale = (sc_, sc_, sc_)
    # the camera: a slight shake in the panic, then a slow, steady push in
    sh = (1 - c) * 0.035
    cam.location = (sh * noise1(t * 11, 5), -7.4 + 0.35 * t / 10.4, 0.55 + sh * noise1(t * 12, 6))


on_frame(sc, frame)
render(sc)
