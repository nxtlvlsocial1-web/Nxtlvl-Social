"""Once every day (full frame 1080x1920, 3.9 s; L16 "Or better yet, use it once every day, even if you're calm.").
Layered pastel hills, soft as paper; the sun rises from behind them and the sky warms from lilac to gold, gold motes drift.
The week tracker sits over the sky at the top; the captions over the hills at 1310.
"""
import math
import os
import sys

import bmesh
import bpy

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib3d import args, camera, emission, fresh, glare, lerp, on_frame, principled, render, setup, smooth, sphere, world_gradient

A = args()
sc = setup(fresh(), A, 1080, 1920, 3.9)

bg, ramp = world_gradient(sc, [(0.0, (0.9, 0.6, 0.6)), (0.5, (1.0, 0.70, 0.50)), (0.58, (1.0, 0.62, 0.58)),
                               (0.72, (0.80, 0.56, 0.82)), (1.0, (0.36, 0.28, 0.84))], 1.0)
sc.view_settings.view_transform = "Standard"
sc.view_settings.look = "None"
EL = ramp.color_ramp.elements


def hills(name, y, amp, base, col, seed, width=80, nx=220, ny=6):
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    verts = []
    for j in range(ny):
        row = []
        for i in range(nx):
            x = -width / 2 + width * i / (nx - 1)
            z = base + amp * (0.55 * math.sin(x * 0.21 + seed) + 0.3 * math.sin(x * 0.47 + seed * 2.1) + 0.15 * math.sin(x * 1.1 + seed * 3.3))
            z -= j * 0.8
            row.append(bm.verts.new((x, y + j * 0.6, z)))
        verts.append(row)
    for j in range(ny - 1):
        for i in range(nx - 1):
            bm.faces.new((verts[j][i], verts[j][i + 1], verts[j + 1][i + 1], verts[j + 1][i]))
    # a skirt down to below the ground so nothing shows through
    bot = [bm.verts.new((v.co.x, v.co.y, -20)) for v in verts[0]]
    for i in range(nx - 1):
        bm.faces.new((bot[i], bot[i + 1], verts[0][i + 1], verts[0][i]))
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = True
    m, b = principled(name + "M", col, rough=0.8, sss=0.15)
    b.inputs["Subsurface Radius"].default_value = (1.0, 0.5, 0.4)
    me.materials.append(m)
    o = bpy.data.objects.new(name, me)
    sc.collection.objects.link(o)
    return o, b


LAYERS = [("H4", 60, 3.2, 2.6, (0.52, 0.40, 0.88), 1.0),
          ("H3", 42, 2.6, 1.2, (0.78, 0.40, 0.74), 2.3),
          ("H2", 28, 2.0, 0.2, (0.98, 0.46, 0.52), 4.1),
          ("H1", 16, 1.5, -1.2, (1.0, 0.58, 0.46), 5.7),
          ("H0", 8, 1.1, -2.6, (1.0, 0.70, 0.52), 7.2)]
hl = [hills(n, y, a, b, c, s) for n, y, a, b, c, s in LAYERS]

sun_m, sun_em = emission("Sun", (1.0, 0.86, 0.55), 6.0)
sun = sphere(sc, "Sun", 4.2, (0, 75, -2), sun_m, seg=64, ring=32)
sun.visible_shadow = False
halo_m, halo_em = emission("SunHalo", (1.0, 0.75, 0.45), 0.6)
halo = sphere(sc, "SunHalo", 8.5, (0, 95, -2), halo_m, seg=48, ring=24)
halo.visible_shadow = False
sl = bpy.data.lights.new("SunL", "SUN")
sl.energy, sl.color, sl.angle = 2.0, (1.0, 0.78, 0.58), 0.2
slo = bpy.data.objects.new("SunL", sl)
sc.collection.objects.link(slo)
fl = bpy.data.lights.new("Fill", "SUN")
fl.energy, fl.color, fl.angle = 1.6, (1.0, 0.80, 0.70), 0.5
flo = bpy.data.objects.new("Fill", fl)
sc.collection.objects.link(flo)
flo.rotation_euler = (math.radians(72), 0, math.radians(-20))

NM = 60
mote_m, mote_em = emission("Mote", (1.0, 0.85, 0.55), 6.0)
motes = []
proto = None
for k in range(NM):
    s = sphere(sc, f"m{k}", 0.05, (0, 0, 0), mote_m, seg=8, ring=6, mesh=proto)
    proto = s.data
    s.visible_shadow = False
    motes.append(s)
MP = [(((k * 0.7548776) % 1.0) * 2 - 1, (k * 0.5698403) % 1.0, ((k * 7919) % 89) / 89.0) for k in range(NM)]

cam = camera(sc, (0, -6, 1.2), (0, 60, 6.5), lens=30)
glare(sc, "BLOOM", size=8, threshold=2.5)


def frame(t):
    r = smooth(0.0, 3.9, t) * 0.75 + 0.25 * t / 3.9
    sun.location = (0, 75, lerp(-1.0, 9.5, r))
    halo.location = (0, 95, lerp(-1.0, 10.5, r))
    sun_em.inputs[1].default_value = lerp(4.0, 7.0, r)
    halo_em.inputs[1].default_value = lerp(0.8, 1.6, r)
    slo.rotation_euler = (math.radians(lerp(-88, -72, r)), 0, 0)
    sl.energy = lerp(0.8, 2.6, r)
    bg.inputs[1].default_value = lerp(0.8, 1.0, r)
    EL[1].color = (*lerp((0.96, 0.62, 0.56), (1.0, 0.74, 0.46), r), 1)
    EL[2].color = (*lerp((0.92, 0.58, 0.66), (1.0, 0.68, 0.52), r), 1)
    EL[3].color = (*lerp((0.70, 0.54, 0.86), (0.92, 0.62, 0.72), r), 1)
    for k, (fx, fh, fr) in enumerate(MP):
        y = 6 + 30 * fr
        motes[k].location = (fx * (3 + y * 0.45), y, -0.5 + ((fh * 9 + t * (0.4 + 0.5 * fr)) % 9.0) + y * 0.08)
        sc_ = (0.6 + 0.8 * fr) * (1 + 0.04 * y) * smooth(0.0, 0.6, t)
        motes[k].scale = (sc_, sc_, sc_)
    cam.location = (0.3 * math.sin(t * 0.4), lerp(-6.0, -3.5, t / 3.9), lerp(1.2, 1.5, t / 3.9))


on_frame(sc, frame)
render(sc)
