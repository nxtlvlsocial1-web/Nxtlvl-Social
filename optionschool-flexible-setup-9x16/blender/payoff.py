"""The Option School reels: the 3D payoff surface (hero shot), rendered with EEVEE for speed.

blender -b --factory-startup -P blender/payoff.py -- --out stills/hero.png [--t 0.0] [--samples 32]

The surface is a generic hedged tent: position value against the underlying's price (x) and days to expiry (y), so the
smooth hill at the back is today and the sharp tent at the front is expiry. Priced with a normal model, unitless, no
real strikes or prices. Green is above breakeven, red is below: the capped loss is always in the picture.
--t 0..1 pulls the price marker across the front edge.
"""
import argparse
import math
import sys
import time

import bpy
from mathutils import Vector

ap = argparse.ArgumentParser()
ap.add_argument("--out", default="//hero.png")
ap.add_argument("--t", type=float, default=0.62)
ap.add_argument("--samples", type=int, default=32)
a = ap.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])

K1, K2, K3 = -2.7, 0.35, 2.5
B = (K2 - K1) / (K3 - K2)
DEBIT, SCALE = 0.75, 0.95
X0, X1, Y1 = -4.0, 4.0, 5.2


def call(x, k, s):
    if s < 1e-4:
        return max(x - k, 0.0)
    d = (x - k) / s
    return (x - k) * 0.5 * (1 + math.erf(d / math.sqrt(2))) + s * math.exp(-d * d / 2) / math.sqrt(2 * math.pi)


def height(x, y):
    s = 1.55 * math.sqrt(max(y, 0.0) / Y1)
    return SCALE * (call(x, K1, s) - (1 + B) * call(x, K2, s) + B * call(x, K3, s) - DEBIT)


bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene


def link(o):
    sc.collection.objects.link(o)
    return o


def by_height(name, strength, alpha):
    """Red under breakeven, green over it, pale at the peak; emission plus a soft gloss."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    p = nt.nodes["Principled BSDF"]
    g = nt.nodes.new("ShaderNodeNewGeometry")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value = -0.8, 2.3
    cr = nt.nodes.new("ShaderNodeValToRGB")
    e = cr.color_ramp.elements
    e[0].position, e[0].color = 0.0, (1.0, 0.035, 0.05, 1)
    e[1].position, e[1].color = 1.0, (0.75, 1.0, 0.35, 1)
    for pos, c in ((0.24, (0.9, 0.05, 0.05, 1)), (0.29, (0.02, 0.55, 0.2, 1)), (0.7, (0.05, 0.95, 0.3, 1))):
        e.new(pos).color = c
    nt.links.new(g.outputs["Position"], sep.inputs[0])
    nt.links.new(sep.outputs["Z"], mr.inputs["Value"])
    nt.links.new(mr.outputs[0], cr.inputs[0])
    nt.links.new(cr.outputs[0], p.inputs["Base Color"])
    nt.links.new(cr.outputs[0], p.inputs["Emission Color"])
    p.inputs["Emission Strength"].default_value = strength
    p.inputs["Roughness"].default_value = 0.22
    p.inputs["Alpha"].default_value = alpha
    if alpha < 1:
        m.surface_render_method = "BLENDED"
    return m


def flat(name, col, emit=0.0, rough=0.3, metal=0.0, alpha=1.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    p = m.node_tree.nodes["Principled BSDF"]
    p.inputs["Base Color"].default_value = (*col, 1)
    p.inputs["Roughness"].default_value = rough
    p.inputs["Metallic"].default_value = metal
    p.inputs["Alpha"].default_value = alpha
    if emit:
        p.inputs["Emission Color"].default_value = (*col, 1)
        p.inputs["Emission Strength"].default_value = emit
    if alpha < 1:
        m.surface_render_method = "BLENDED"
    return m


def tube(name, pts, r, mat):
    c = bpy.data.curves.new(name, "CURVE")
    c.dimensions, c.bevel_depth, c.bevel_resolution, c.use_fill_caps = "3D", r, 3, True
    s = c.splines.new("POLY")
    s.points.add(len(pts) - 1)
    for i, v in enumerate(pts):
        s.points[i].co = (*v, 1)
    c.materials.append(mat)
    return link(bpy.data.objects.new(name, c))


# ---- the surface and its grid lines
nx, ny = 200, 90
xs = [X0 + (X1 - X0) * i / nx for i in range(nx + 1)]
ys = [Y1 * (j / ny) ** 1.5 for j in range(ny + 1)]
me = bpy.data.meshes.new("surface")
me.from_pydata([(x, y, height(x, y)) for y in ys for x in xs], [],
               [(j * (nx + 1) + i, j * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i)
                for j in range(ny) for i in range(nx)])
me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
me.materials.append(by_height("Surface", 0.22, 0.62))
link(bpy.data.objects.new("Surface", me))
lines, edge = by_height("Lines", 1.6, 1.0), by_height("Edge", 7.0, 1.0)
for i in range(0, 41):
    x = X0 + (X1 - X0) * i / 40
    tube(f"lx{i}", [(x, y, height(x, y) + .008) for y in ys], 0.0065, lines)
for j in range(1, 27):
    y = Y1 * j / 26
    tube(f"ly{j}", [(x, y, height(x, y) + .008) for x in xs], 0.0065, lines)
tube("expiry", [(x, 0, height(x, 0) + .01) for x in xs], 0.034, edge)

# ---- the front face under the expiry line, down to breakeven: profit fills up, loss fills down
fv, ff = [], []
for x in xs:
    fv += [(x, 0.0, 0.0), (x, 0.0, height(x, 0))]
for i in range(nx):
    ff.append((2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1))
fm = bpy.data.meshes.new("face")
fm.from_pydata(fv, [], ff)
fm.materials.append(by_height("Face", 0.5, 0.42))
link(bpy.data.objects.new("Face", fm))

# ---- breakeven: a dashed line on the front plane
white = flat("White", (0.85, 0.92, 1.0), 3.0)
n = 46
for i in range(n):
    x = X0 + (X1 - X0) * i / n
    tube(f"be{i}", [(x, -0.02, 0), (x + (X1 - X0) / n * .55, -0.02, 0)], 0.011, white)

# ---- the price marker on the expiry line
gold = flat("Gold", (1.0, 0.62, 0.04), 5.0)
px = X0 + 0.8 + (X1 - X0 - 1.6) * a.t
pz = height(px, 0)
bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=24, radius=0.15, location=(px, -0.03, pz + 0.02))
bpy.context.object.data.materials.append(gold)
bpy.ops.object.shade_smooth()
tube("marker", [(px, -0.03, -1.25), (px, -0.03, pz)], 0.013, gold)

# ---- floor: dark gloss with a fine grid
fl = flat("Floor", (0.004, 0.008, 0.022), 0, 0.16, 0.0)
bpy.ops.mesh.primitive_plane_add(size=80, location=(0, 10, -1.25))
bpy.context.object.data.materials.append(fl)
grid = flat("Grid", (0.03, 0.10, 0.32), 0.55)
for i in range(-14, 15):
    tube(f"gx{i}", [(i, -16, -1.245), (i, 22, -1.245)], 0.005, grid)
for j in range(-16, 23):
    tube(f"gy{j}", [(-14, j, -1.245), (14, j, -1.245)], 0.005, grid)

# ---- backdrop: a soft blue glow behind the hill, which also hides the floor's far edge
bm = bpy.data.materials.new("Glow")
bm.use_nodes = True
bn = bm.node_tree
bn.nodes.clear()
tc, vm, rmp, em, mo = (bn.nodes.new(k) for k in ("ShaderNodeTexCoord", "ShaderNodeVectorMath", "ShaderNodeValToRGB",
                                                "ShaderNodeEmission", "ShaderNodeOutputMaterial"))
vm.operation = "DISTANCE"
vm.inputs[1].default_value = (0.5, 0.42, 0.0)
q = rmp.color_ramp
q.interpolation = "EASE"
q.elements[0].position, q.elements[0].color = 0.0, (0.0025, 0.014, 0.062, 1)
q.elements[1].position, q.elements[1].color = 0.27, (0.0006, 0.0014, 0.005, 1)
bn.links.new(tc.outputs["UV"], vm.inputs[0])
bn.links.new(vm.outputs["Value"], rmp.inputs[0])
bn.links.new(rmp.outputs[0], em.inputs[0])
bn.links.new(em.outputs[0], mo.inputs[0])
bpy.ops.mesh.primitive_plane_add(size=60, location=(9, 24, 2), rotation=(math.pi / 2, 0, 0))
bpy.context.object.data.materials.append(bm)

# ---- light: cool rim behind, soft key above
for loc, size, power, col in (((-6, 9, 6), 6, 900, (0.25, 0.45, 1.0)), ((6, 9, 5), 6, 700, (0.1, 0.8, 0.7)),
                              ((0, -7, 8), 5, 260, (1.0, 0.95, 0.9))):
    L = bpy.data.lights.new("area", "AREA")
    L.size, L.energy, L.color, L.specular_factor = size, power, col, 0.0
    o = link(bpy.data.objects.new("area", L))
    o.location = loc
    o.rotation_euler = (Vector((0, 2, 0.5)) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
w = bpy.data.worlds.new("w")
sc.world = w
w.use_nodes = True
w.node_tree.nodes["Background"].inputs[0].default_value = (0.0025, 0.006, 0.02, 1)
w.node_tree.nodes["Background"].inputs[1].default_value = 1.0

# ---- camera
cd = bpy.data.cameras.new("cam")
cam = link(bpy.data.objects.new("cam", cd))
cam.location = (-5.6, -13.2, 5.2)
cam.rotation_euler = (Vector((0.0, 1.5, 0.35)) - cam.location).to_track_quat("-Z", "Y").to_euler()
cd.sensor_fit, cd.lens = "HORIZONTAL", 60
cd.dof.use_dof, cd.dof.focus_distance, cd.dof.aperture_fstop = True, (Vector((px, 0, pz)) - cam.location).length, 1.6
sc.camera = cam

# ---- render: EEVEE with ray-traced reflections, glow in the compositor
r = sc.render
r.engine = "BLENDER_EEVEE_NEXT"
sc.eevee.taa_render_samples = a.samples
sc.eevee.use_raytracing = True
r.resolution_x, r.resolution_y, r.resolution_percentage, r.fps = 1080, 1920, 100, 30
sc.view_settings.view_transform = "AgX"
sc.view_settings.look = "AgX - Medium High Contrast"
sc.use_nodes = True
nt = sc.node_tree
nt.nodes.clear()
rl, gl, co = nt.nodes.new("CompositorNodeRLayers"), nt.nodes.new("CompositorNodeGlare"), nt.nodes.new("CompositorNodeComposite")
gl.glare_type = "BLOOM"
gl.quality = "HIGH"
for k, v in (("Threshold", 0.9), ("Strength", 0.55), ("Size", 0.55)):
    if k in gl.inputs:
        gl.inputs[k].default_value = v
nt.links.new(rl.outputs[0], gl.inputs[0])
nt.links.new(gl.outputs[0], co.inputs[0])
r.image_settings.file_format = "PNG"
r.filepath = a.out
from bpy_extras.object_utils import world_to_camera_view as w2c  # noqa: E402
bpy.context.view_layer.update()
for nm, v in (("peak", (K2, 0, height(K2, 0))), ("lossL", (X0 + .6, 0, height(X0, 0))), ("lossR", (X1 - .7, 0, height(X1, 0))),
              ("marker", (px, 0, pz)), ("today", (K2 - .3, Y1, height(K2 - .3, Y1))), ("beR", (X1, 0, 0))):
    c = w2c(sc, cam, Vector(v))
    print("RENDERED pt", nm, round(c.x * 1080), round((1 - c.y) * 1920))
t0 = time.time()
bpy.ops.render.render(write_still=True)
print(f"RENDERED first {time.time() - t0:.1f}s")
t0 = time.time()
bpy.ops.render.render(write_still=True)
print(f"RENDERED second {time.time() - t0:.1f}s -> {a.out}")
