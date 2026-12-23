"""Future, then present (full frame 1080x1920, 7.0 s; one clip spans L3: "When anxiety hits, your brain is nervous about the
future. This technique brings it back to the present moment.").
0-3.5 s: a white-and-gold clock floats on a lilac-peach stage, its hands racing forward; see-through ghost clocks peel off
it and drift up and away into the distance (the future). 3.5-5.5 s: the ghosts fly back and merge into it, the hands slow.
At "present" (5.5 s) the hands settle, a warm golden glow blooms behind it and gold motes rise: here, now.
The clock sits in the upper half: the flip card sits at y 1060 and the captions at 1310.
"""
import math
import os
import sys

import bpy

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib3d import (area_light, args, box, camera, emission, fresh, ghost, glare, lerp, on_frame, principled, render, setup,
                   smooth, sphere, world_gradient)

A = args()
sc = setup(fresh(), A, 1080, 1920, 7.0)
T_BACK0, T_NOW = 3.5, 5.5

# ---------- stage ----------
bg, ramp = world_gradient(sc, [(0.0, (0.98, 0.80, 0.70)), (0.5, (0.96, 0.78, 0.78)), (1.0, (0.62, 0.50, 0.92))], 0.45)
back_m, back_b = principled("Back", (0.62, 0.48, 0.88), rough=0.6)
bpy.ops.mesh.primitive_plane_add(size=60, location=(0, 14, 0), rotation=(math.pi / 2, 0, 0))
bpy.context.active_object.data.materials.append(back_m)
floor_m, _ = principled("Floor", (0.96, 0.64, 0.56), rough=0.16, coat=0.6)
bpy.ops.mesh.primitive_plane_add(size=60, location=(0, 0, -2.6))
bpy.context.active_object.data.materials.append(floor_m)

# ---------- the clock ----------
white, _ = principled("Ceramic", (0.96, 0.95, 0.97), rough=0.12, coat=1.0)
gold, gold_b = principled("Gold", (1.0, 0.72, 0.38), rough=0.18, metal=1.0)
navy, _ = principled("Hands", (0.16, 0.12, 0.30), rough=0.25, coat=0.6)
face_m, face_b = principled("Face", (1.0, 0.99, 0.97), rough=0.35, emit=(1.0, 0.86, 0.6), emit_str=0.0)

clock = bpy.data.objects.new("Clock", None)
sc.collection.objects.link(clock)


def parent(o):
    o.parent = clock
    return o


bpy.ops.mesh.primitive_cylinder_add(vertices=96, radius=1.0, depth=0.32, location=(0, 0.06, 0), rotation=(math.pi / 2, 0, 0))
body = parent(bpy.context.active_object)
body.data.materials.append(white)
bv = body.modifiers.new("bev", "BEVEL")
bv.width, bv.segments = 0.1, 4
for p in body.data.polygons:
    p.use_smooth = True
bpy.ops.mesh.primitive_torus_add(major_radius=1.0, minor_radius=0.075, major_segments=128, minor_segments=24, location=(0, -0.11, 0),
                                 rotation=(math.pi / 2, 0, 0))
rim = parent(bpy.context.active_object)
rim.data.materials.append(gold)
for p in rim.data.polygons:
    p.use_smooth = True
bpy.ops.mesh.primitive_cylinder_add(vertices=96, radius=0.9, depth=0.02, location=(0, -0.105, 0), rotation=(math.pi / 2, 0, 0))
face = parent(bpy.context.active_object)
face.data.materials.append(face_m)
for k in range(12):
    a = k * math.pi / 6
    big = k % 3 == 0
    tk = box(sc, f"tick{k}", (0.05 if big else 0.03, 0.03, 0.16 if big else 0.09), (0, 0, 0), gold, bevel=0.01)
    parent(tk)
    r = 0.74 if big else 0.77
    tk.location = (math.sin(a) * r, -0.13, math.cos(a) * r)
    tk.rotation_euler = (0, a, 0)


def hand(name, length, width):
    h = box(sc, name, (width, 0.025, length), (0, 0, length / 2 - 0.08), navy, bevel=0.012)
    bpy.ops.object.origin_set(type="ORIGIN_CURSOR")          # pivot at the centre of the clock
    piv = bpy.data.objects.new(name + "P", None)
    sc.collection.objects.link(piv)
    piv.parent = clock
    piv.location = (0, -0.15, 0)
    h.parent = piv
    return piv


bpy.context.scene.cursor.location = (0, 0, 0)
hour_p = hand("Hour", 0.48, 0.07)
min_p = hand("Minute", 0.70, 0.045)
cap = sphere(sc, "Cap", 0.075, (0, -0.19, 0), gold)
parent(cap)
# legs and bells, a classic alarm-clock silhouette
for s in (-1, 1):
    bl = sphere(sc, f"bell{s}", 0.32, (0.62 * s, 0.1, 1.02), gold, seg=48, ring=24)
    bl.scale = (1, 1, 0.55)
    bl.rotation_euler = (0, 0.55 * s, 0)
    parent(bl)
    lg = box(sc, f"leg{s}", (0.07, 0.07, 0.32), (0.62 * s, 0.1, -1.0), gold, bevel=0.02)
    lg.rotation_euler = (0, -0.5 * s, 0)
    parent(lg)

# ---------- glow of the present ----------
glow_m, glow_em = emission("Glow", (1.0, 0.78, 0.45), 0.0)
glow = sphere(sc, "Glow", 1.0, (0, 1.2, 0), glow_m, seg=48, ring=24)
glow.visible_shadow = False
halo_m, halo_mix, halo_b = ghost("Halo", (1.0, 0.82, 0.55), 0.0, emit=3.0)
bpy.ops.mesh.primitive_torus_add(major_radius=1.55, minor_radius=0.02, major_segments=128, minor_segments=12, location=(0, 0.4, 0),
                                 rotation=(math.pi / 2, 0, 0))
halo = bpy.context.active_object
halo.data.materials.append(halo_m)
halo.visible_shadow = False

# ---------- ghost clocks (the future) ----------
NG = 7
gm = []
ghosts = []
ghands = []
gdm = []
for k in range(NG):
    m, mix, b = ghost(f"G{k}", (0.55, 0.38, 0.95), 0.0, emit=0.55)
    gm.append(mix)
    bpy.ops.mesh.primitive_torus_add(major_radius=1.0, minor_radius=0.06, major_segments=96, minor_segments=12, rotation=(math.pi / 2, 0, 0))
    g = bpy.context.active_object
    g.data.materials.append(m)
    bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=0.92, depth=0.03, rotation=(math.pi / 2, 0, 0))
    d = bpy.context.active_object
    dm, dmix, _ = ghost(f"GD{k}", (0.70, 0.60, 0.98), 0.0, emit=0.1)
    d.data.materials.append(dm)
    gdm.append(dmix)
    d.parent = g
    d.location = (0, 0, 0)
    d.rotation_euler = (0, 0, 0)
    # a hand on each ghost, frozen at a later hour
    hd = box(sc, f"gh{k}", (0.05, 0.02, 0.6), (0, 0, 0), m)
    hd.parent = g
    hd.rotation_euler = (math.pi / 2, 0, 0)
    hd.location = (0, 0, 0)
    for o in (g, d, hd):
        o.visible_shadow = False
    ghosts.append(g)
    ghands.append(hd)

# ---------- motes ----------
NM = 70
mote_m, mote_em = emission("Mote", (1.0, 0.8, 0.5), 0.0)
motes = []
proto = None
for k in range(NM):
    s = sphere(sc, f"m{k}", 0.025, (0, 0, 0), mote_m, seg=8, ring=6, mesh=proto)
    proto = s.data
    s.visible_shadow = False
    motes.append(s)
MP = [((k * 2.399963) % (2 * math.pi), (k * 0.6180339) % 1.0, ((k * 7919) % 97) / 97.0) for k in range(NM)]

# ---------- light, camera ----------
key = area_light(sc, "Key", (-4, -6, 4), (0, 0, 0.6), 650, 3.0, (1.0, 0.95, 0.9))
rimL = area_light(sc, "Rim", (4.5, 3, 3), (0, 0, 0.6), 700, 2.0, (0.8, 0.65, 1.0))
fill = area_light(sc, "Fill", (3, -6, -1), (0, 0, 0.4), 120, 6.0, (1.0, 0.8, 0.75))
cam = camera(sc, (0, -9.5, 0.0), (0, 0, -0.44), lens=50, dof=9.4, fstop=4.0)
glare(sc, "BLOOM", size=8, threshold=2.0)
sc.view_settings.view_transform = "Standard"
sc.view_settings.look = "None"

CLOCK_Z = 0.7


def frame(t):
    back = smooth(T_BACK0, T_NOW, t)
    now = smooth(T_NOW - 0.15, T_NOW + 0.5, t)
    clock.location = (0, 0, CLOCK_Z + 0.06 * math.sin(t * 1.6))
    clock.rotation_euler = (0.06 * math.sin(t * 0.9), 0, lerp(-0.28, 0.0, smooth(0, T_NOW + 0.6, t)) + 0.05 * math.sin(t * 0.7))
    # hands: racing forward, slowing as the mind comes back, settled at "now"
    spin = 0.0
    dt = 1 / 60
    for k in range(int(t / dt)):
        tk = k * dt
        spin += lerp(5.0, 0.0, smooth(T_BACK0 - 0.3, T_NOW + 0.1, tk)) * dt
    min_p.rotation_euler = (0, spin * 2 * math.pi * 0.9 + 0.2, 0)
    hour_p.rotation_euler = (0, spin * 2 * math.pi * 0.9 / 12 + 4.3, 0)
    # ghosts: peel off one by one, drift into the distance; then come home
    for k, g in enumerate(ghosts):
        t0 = 0.25 + 0.38 * k
        out = smooth(t0, t0 + 1.6, t)
        d = out * (1 - smooth(T_BACK0 + 0.12 * (NG - 1 - k), T_NOW - 0.1, t))
        g.location = (lerp(0, 1.5 + 0.35 * k, d) * (1 if k % 2 else -1), lerp(-0.1, 2.5 + 1.6 * k, d), CLOCK_Z + lerp(0, 0.6 + 0.32 * k, d))
        g.rotation_euler = (math.pi / 2, 0, lerp(0, 0.35 * (1 if k % 2 else -1), d))
        ghands[k].rotation_euler = (math.pi / 2, 0, (k + 1) * 0.9 + t * 1.5 * d)
        gm[k].inputs[0].default_value = 0.75 * smooth(0.0, 0.25, d)
        gdm[k].inputs[0].default_value = 0.07 * smooth(0.0, 0.25, d)
    # the present: warm glow and halo behind the clock, the face lights, gold motes rise
    glow_em.inputs[1].default_value = 2.2 * now
    glow.scale = [lerp(0.3, 1.35, now) * (1 + 0.03 * math.sin(t * 3))] * 3
    glow.location = (0, 1.6, CLOCK_Z)
    halo_mix.inputs[0].default_value = 0.9 * now
    hs = lerp(0.6, 1.0, smooth(T_NOW - 0.1, T_NOW + 0.7, t)) + 0.04 * math.sin(t * 2.2)
    halo.scale = (hs, hs, hs)
    halo.location = (0, 0.4, CLOCK_Z)
    face_b.inputs["Emission Strength"].default_value = 0.1 * now
    mote_em.inputs[1].default_value = 9.0 * now
    for k, (a0, h0, r0) in enumerate(MP):
        rad = 1.6 + 1.6 * r0
        z = CLOCK_Z - 1.8 + ((h0 * 4.2 + (t - T_NOW) * (0.35 + 0.3 * r0)) % 4.6)
        motes[k].location = (math.cos(a0 + t * 0.2) * rad, 0.6 + math.sin(a0 + t * 0.2) * rad * 0.5, z)
        s = (0.6 + 0.9 * r0) * now
        motes[k].scale = (s, s, s)
    key.data.color = lerp((0.92, 0.9, 1.0), (1.0, 0.9, 0.78), now)
    cam.location = (0.2 * math.sin(t * 0.35), lerp(-9.5, -8.8, t / 7.0), 0.0)


on_frame(sc, frame)
render(sc)
