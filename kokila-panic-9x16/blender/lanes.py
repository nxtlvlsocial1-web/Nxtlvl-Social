"""Switch lanes (full frame 1080x1920, 3.8 s; L11 "So you're essentially forcing your brain to switch lanes.").
A glossy road of light at golden hour: two lanes run to the horizon, the left edged in coral (PANIC), the right in aqua
(SENSES). A coral orb speeds up the panic lane with a light trail; at "switch" (2.36 s) it arcs across into the aqua
lane, turns aqua and speeds on, the aqua lane lighting up. The camera rides low behind it.
"""
import math
import os
import sys

import bpy

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib3d import (args, camera, emission, fresh, glare, lerp, on_frame, principled, render, setup, smooth, sphere,
                   world_gradient)

A = args()
sc = setup(fresh(), A, 1080, 1920, 3.8)
T_SW = 2.36
LANE = 1.4                    # lane width; the panic lane centre is x = -0.7, the senses lane x = +0.7
CORAL, AQUA = (1.0, 0.36, 0.32), (0.25, 0.92, 0.86)

bg, ramp = world_gradient(sc, [(0.0, (0.60, 0.36, 0.40)), (0.495, (1.0, 0.55, 0.28)), (0.505, (1.0, 0.62, 0.30)),
                               (0.54, (1.0, 0.45, 0.42)), (0.64, (0.85, 0.30, 0.62)), (1.0, (0.30, 0.16, 0.70))], 0.85)
road_m, road_b = principled("Road", (0.14, 0.07, 0.20), rough=0.45)
bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 60, 0))
road = bpy.context.active_object
road.scale = (6.0, 140, 1)
road.data.materials.append(road_m)
ground_m, _ = principled("Ground", (0.42, 0.16, 0.36), rough=0.8)
for s in (-1, 1):
    bpy.ops.mesh.primitive_plane_add(size=1, location=(s * 53, 60, -0.01))
    g = bpy.context.active_object
    g.scale = (100, 140, 1)
    g.data.materials.append(ground_m)

# lane edges: glowing strips; dashes in the middle that stream past
coral_m, coral_em = emission("Coral", CORAL, 1.3)
aqua_m, aqua_em = emission("Aqua", AQUA, 1.0)
white_m, white_em = emission("Dash", (1.0, 0.92, 0.85), 3.0)


def strip(name, x, mat, w=0.06):
    bpy.ops.mesh.primitive_plane_add(size=1, location=(x, 60, 0.005))
    o = bpy.context.active_object
    o.name = name
    o.scale = (w, 140, 1)
    o.data.materials.append(mat)
    return o


strip("cL", -1.4, coral_m)
strip("cM", -0.04, coral_m, 0.04)
strip("aM", 0.04, aqua_m, 0.04)
strip("aR", 1.4, aqua_m)
dashes = []
for k in range(24):
    for x in (-0.7, 0.7):
        bpy.ops.mesh.primitive_plane_add(size=1, location=(x, 0, 0.004))
        d = bpy.context.active_object
        d.scale = (0.035, 0.9, 1)
        d.data.materials.append(coral_m if x < 0 else aqua_m)
        dashes.append((d, k, x))

# glowing posts along both sides, like lamps
for k in range(18):
    for s, m in ((-1, coral_m), (1, aqua_m)):
        o = sphere(sc, f"post{k}{s}", 0.07, (s * 2.2, 4 + k * 6.0, 0.45), m, seg=12, ring=8)
        o.visible_shadow = False

# the orb and its trail
orb_m, orb_em = emission("Orb", CORAL, 2.2)
orb = sphere(sc, "Orb", 0.2, (0, 0, 0.3), orb_m, seg=32, ring=16)
orb_l = bpy.data.lights.new("OrbL", "POINT")
orb_l.energy, orb_l.shadow_soft_size = 40, 0.2
orb_lo = bpy.data.objects.new("OrbL", orb_l)
sc.collection.objects.link(orb_lo)
NT = 40
cu = bpy.data.curves.new("Trail", "CURVE")
cu.dimensions = "3D"
cu.bevel_depth = 0.05
cu.bevel_resolution = 2
sp = cu.splines.new("POLY")
sp.points.add(NT - 1)
trail_m, trail_em = emission("Trail", CORAL, 1.3)
cu.materials.append(trail_m)
trail = bpy.data.objects.new("Trail", cu)
sc.collection.objects.link(trail)
taper = bpy.data.curves.new("Taper", "CURVE")
tsp = taper.splines.new("BEZIER")
tsp.bezier_points.add(1)
tsp.bezier_points[0].co = (0, 0.0, 0)
tsp.bezier_points[1].co = (1, 1.0, 0)
for p in tsp.bezier_points:
    p.handle_left_type = p.handle_right_type = "VECTOR"
tobj = bpy.data.objects.new("Taper", taper)
sc.collection.objects.link(tobj)
tobj.hide_render = True
cu.taper_object = tobj

sun_m, sun_em = emission("Sun", (1.0, 0.72, 0.36), 2.4)
sun = sphere(sc, "Sun", 16.0, (0, 220, 8), sun_m, seg=48, ring=24)
sun.visible_shadow = False
sl = bpy.data.lights.new('SunL', 'SUN')
sl.energy, sl.color, sl.angle = 0.0, (1.0, 0.72, 0.55), 0.1
slo = bpy.data.objects.new('SunL', sl)
sc.collection.objects.link(slo)
slo.rotation_euler = (math.radians(-80), 0, 0)
cam = camera(sc, (0, -4.0, 1.5), (0, 8, 0.3), lens=26)
glare(sc, "BLOOM", size=7, threshold=2.0)
sc.view_settings.view_transform = "Standard"
sc.view_settings.look = "None"

SPEED = 9.0


def orb_x(t):
    return lerp(-0.7, 0.7, smooth(T_SW - 0.05, T_SW + 0.55, t))


def orb_y(t):
    return SPEED * t


def frame(t):
    sw = smooth(T_SW - 0.05, T_SW + 0.55, t)
    x, y = orb_x(t), orb_y(t)
    z = 0.32 + 0.25 * math.sin(math.pi * sw)
    orb.location = (x, y, z)
    orb.scale = [1 + 0.08 * math.sin(t * 20)] * 3
    orb_lo.location = (x, y, z + 0.1)
    col = lerp(CORAL, AQUA, smooth(T_SW + 0.1, T_SW + 0.5, t))
    orb_em.inputs[0].default_value = (*col, 1)
    trail_em.inputs[0].default_value = (*col, 1)
    orb_l.color = col
    pts = cu.splines[0].points
    for i in range(NT):
        tt = max(0.0, t - 0.6 * i / (NT - 1))
        pts[i].co = (orb_x(tt), orb_y(tt), 0.32 + 0.25 * math.sin(math.pi * smooth(T_SW - 0.05, T_SW + 0.55, tt)) - 0.0, 1)
    # the panic lane dims after the switch; the senses lane brightens
    coral_em.inputs[1].default_value = lerp(1.3, 0.45, smooth(T_SW + 0.2, T_SW + 0.8, t))
    aqua_em.inputs[1].default_value = lerp(0.8, 2.2, smooth(T_SW + 0.2, T_SW + 0.8, t))
    for d, k, dx in dashes:
        d.location = (dx, ((k * 4.0 - SPEED * 0.35 * t) % 96.0) + y - 6.0, 0.004)
    cam.location = (lerp(-0.45, 0.45, smooth(T_SW, T_SW + 0.9, t)), y - 3.6, 1.35 + 0.04 * math.sin(t * 2))
    tgt = (lerp(-0.2, 0.2, smooth(T_SW, T_SW + 0.9, t)), y + 9.0, 0.15)
    from mathutils import Vector
    cam.rotation_euler = (Vector(tgt) - cam.location).to_track_quat("-Z", "Y").to_euler()
    sun.location = (0, y + 220, 8)


on_frame(sc, frame)
render(sc)
