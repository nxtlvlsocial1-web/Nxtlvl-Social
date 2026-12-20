"""AI.NXTLVL "studio" reel: the hero scene, built entirely from code (Blender 4.5 LTS, Cycles).

Hero: the AI.NXTLVL four-point star as a faceted glass gem with a small hot core (the one bright spot).
World: the "ethereal" look sampled from the owner's reference: a violet ellipse of light falling off to midnight at every
edge (grain added in the edit), out-of-focus dust. Camera: 85 mm, f/2, focus on the star.

Laptop (RTX 3050, OptiX):
  blender.exe -b --factory-startup -P scene.py -- --gpu --still OUT.png --w 1080 --h 1920 --samples 256
"""
import argparse
import math
import sys

import bpy  # noqa: I001  (bpy must load before bmesh)
import bmesh
from mathutils import Vector

MIDNIGHT = "#07050f"
ICE = "#b4cfe2"  # the highlight ice blue sampled from the reference
GLOW_SX, GLOW_SY, GLOW_CY, GLOW_STRENGTH = 1.2, 2.7, 0.47, 1.0


def lin(hexc, a=1.0):
    h = hexc.lstrip("#")
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    c = [x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c]
    return (*c, a)


def args():
    p = argparse.ArgumentParser()
    p.add_argument("--still", default="")
    p.add_argument("--w", type=int, default=540)
    p.add_argument("--h", type=int, default=960)
    p.add_argument("--samples", type=int, default=96)
    p.add_argument("--gpu", action="store_true")
    p.add_argument("--save", default="")
    p.add_argument("--view", default="Standard")
    p.add_argument("--rot", type=float, default=-24.0, help="star turn in degrees for the still")
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    return p.parse_args(argv)


def star_mesh(name="Star", r=1.0, depth=0.38, n=160, p=3.3):
    """Faceted four-point star: an astroid-like outline (concave sides) fanned to a front and back apex."""
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    ring = []
    for i in range(n):
        t = 2 * math.pi * i / n
        c, s = math.cos(t), math.sin(t)
        ring.append(bm.verts.new((math.copysign(abs(c) ** p, c) * r, math.copysign(abs(s) ** p, s) * r, 0)))
    front = bm.verts.new((0, 0, depth))
    back = bm.verts.new((0, 0, -depth))
    for i in range(n):
        a, b = ring[i], ring[(i + 1) % n]
        bm.faces.new((a, b, front))
        bm.faces.new((b, a, back))
    bm.normal_update()
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(ob)
    for poly in me.polygons:
        poly.use_smooth = True
    bev = ob.modifiers.new("bevel", "BEVEL")
    bev.width = 0.012
    bev.segments = 3
    bev.limit_method = "ANGLE"
    bev.angle_limit = math.radians(25)
    return ob


def glass_mat():
    m = bpy.data.materials.new("StarGlass")
    m.use_nodes = True
    bsdf = m.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = lin("#dcd6ff")
    bsdf.inputs["Transmission Weight"].default_value = 1.0
    bsdf.inputs["Roughness"].default_value = 0.04
    bsdf.inputs["IOR"].default_value = 1.52
    if "Dispersion" in bsdf.inputs:
        bsdf.inputs["Dispersion"].default_value = 0.06
    return m


def emit_mat(name, hexc, strength):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = lin(hexc)
    em.inputs["Strength"].default_value = strength
    nt.links.new(em.outputs[0], out.inputs[0])
    return m


def gradient_backdrop():
    bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 9.0, 0), rotation=(math.radians(90), 0, 0))
    bd = bpy.context.object
    bd.name = "Backdrop"
    bd.scale = (5.2, 9.0, 1)
    m = bpy.data.materials.new("Ethereal")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    em = nt.nodes.new("ShaderNodeEmission")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (GLOW_SX, GLOW_SY, 0)
    mp.inputs["Location"].default_value = (-0.5 * GLOW_SX, -GLOW_CY * GLOW_SY, 0)
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 1.2
    noise.inputs["Distortion"].default_value = 0.8
    noise.inputs["Detail"].default_value = 2.0
    warp = nt.nodes.new("ShaderNodeVectorMath")
    warp.operation = "MULTIPLY_ADD"
    warp.inputs[1].default_value = (0.18, 0.18, 0)
    centre = nt.nodes.new("ShaderNodeVectorMath")
    centre.operation = "ADD"
    centre.inputs[1].default_value = (-0.09, -0.09, 0)
    sph = nt.nodes.new("ShaderNodeTexGradient")
    sph.gradient_type = "SPHERICAL"
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    cr = ramp.color_ramp
    cr.interpolation = "B_SPLINE"
    cr.elements[0].position = 0.0
    cr.elements[0].color = lin("#14102b")
    cr.elements[1].position = 1.0
    cr.elements[1].color = lin("#7048c4")
    for pos, col in ((0.08, "#191334"), (0.18, "#281d52"), (0.3, "#40298a"), (0.45, "#5836a2"), (0.62, "#643db7")):
        e = cr.elements.new(pos)
        e.color = lin(col)
    nt.links.new(tc.outputs["Generated"], mp.inputs["Vector"])
    nt.links.new(tc.outputs["Generated"], noise.inputs["Vector"])
    nt.links.new(noise.outputs["Color"], warp.inputs[0])
    nt.links.new(mp.outputs[0], warp.inputs[2])
    nt.links.new(warp.outputs[0], centre.inputs[0])
    nt.links.new(centre.outputs[0], sph.inputs["Vector"])
    nt.links.new(sph.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], em.inputs["Color"])
    em.inputs["Strength"].default_value = GLOW_STRENGTH
    nt.links.new(em.outputs[0], out.inputs[0])
    bd.data.materials.append(m)
    bd.visible_shadow = False
    return bd


def dust(seed=7, count=70):
    import random
    rnd = random.Random(seed)
    mats = [emit_mat("DustIce", ICE, 4.0), emit_mat("DustViolet", "#cbb8ff", 3.0)]
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=1)
    proto = bpy.context.object
    me = proto.data
    bpy.data.objects.remove(proto)
    for i in range(count):
        ob = bpy.data.objects.new(f"Dust{i}", me.copy())
        bpy.context.collection.objects.link(ob)
        y = rnd.uniform(-5.0, 6.0)
        spread = 1.2 + (y + 6) * 0.35
        ob.location = (rnd.uniform(-spread, spread), y, rnd.uniform(-spread * 1.6, spread * 1.6))
        s = rnd.uniform(0.004, 0.014)
        ob.scale = (s, s, s)
        ob.data.materials.append(mats[i % 2])
        ob.visible_shadow = False


def aim(ob, target):
    ob.rotation_euler = (Vector(target) - ob.location).to_track_quat("-Z", "Y").to_euler()


def build(a):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.samples = a.samples
    sc.cycles.use_denoising = True
    sc.cycles.max_bounces = 16
    sc.cycles.transmission_bounces = 16
    sc.render.resolution_x = a.w
    sc.render.resolution_y = a.h
    sc.view_settings.view_transform = a.view
    if a.gpu:
        prefs = bpy.context.preferences.addons["cycles"].preferences
        prefs.compute_device_type = "OPTIX"
        prefs.get_devices()
        for d in prefs.devices:
            d.use = d.type == "OPTIX"
            print("device", d.name, d.type, d.use, flush=True)
        sc.cycles.device = "GPU"
        sc.cycles.denoiser = "OPTIX"

    world = bpy.data.worlds.new("World")
    sc.world = world
    world.use_nodes = True
    world.node_tree.nodes["Background"].inputs["Color"].default_value = lin(MIDNIGHT)
    world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.2

    star = star_mesh()
    star.data.materials.append(glass_mat())
    star.rotation_euler = (math.radians(90), math.radians(a.rot), math.radians(8))
    star.location = (0, 0, 0.15)
    star.scale = (0.62, 0.62, 0.62)
    core = star_mesh("Core", r=0.16, depth=0.05)
    core.data.materials.append(emit_mat("CoreGlow", "#dceeff", 7.0))
    core.parent = star

    gradient_backdrop()
    dust()

    bpy.ops.object.light_add(type="SPOT", location=(-3.2, -2.2, 5.2))
    key = bpy.context.object
    key.name = "Key"
    key.data.energy = 3400
    key.data.color = lin(ICE)[:3]
    key.data.spot_size = math.radians(32)
    key.data.spot_blend = 0.6
    key.data.shadow_soft_size = 0.35
    aim(key, (0, 0, 0.15))
    bpy.ops.object.light_add(type="AREA", location=(2.8, 3.2, 1.4))
    rim = bpy.context.object
    rim.name = "Rim"
    rim.data.energy = 2600
    rim.data.size = 2.5
    rim.data.color = lin("#9a7cff")[:3]
    aim(rim, (0, 0, 0.15))
    bpy.ops.object.light_add(type="AREA", location=(0.5, -5, -1.0))
    fill = bpy.context.object
    fill.name = "Fill"
    fill.data.energy = 90
    fill.data.size = 4
    fill.data.color = lin("#b9a6ff")[:3]
    aim(fill, (0, 0, 0))

    bpy.ops.object.camera_add(location=(0, -7.4, 0.55))
    cam = bpy.context.object
    cam.name = "Camera"
    cam.rotation_euler = (math.radians(87.5), 0, 0)
    cam.data.lens = 85
    cam.data.sensor_width = 36
    cam.data.dof.use_dof = True
    cam.data.dof.focus_object = star
    cam.data.dof.aperture_fstop = 2.0
    sc.camera = cam

    sc.use_nodes = True
    ct = sc.node_tree
    rl = ct.nodes["Render Layers"]
    comp = ct.nodes["Composite"]
    gl = ct.nodes.new("CompositorNodeGlare")
    gl.glare_type = "BLOOM"
    gl.quality = "HIGH"
    if hasattr(gl, "threshold"):
        gl.threshold = 0.9
        gl.size = 7
    else:
        gl.inputs["Threshold"].default_value = 0.9
        gl.inputs["Size"].default_value = 0.6
    ct.links.new(rl.outputs["Image"], gl.inputs["Image"])
    ct.links.new(gl.outputs["Image"], comp.inputs["Image"])
    return sc


def main():
    a = args()
    sc = build(a)
    if a.save:
        bpy.ops.wm.save_as_mainfile(filepath=a.save)
    if a.still:
        sc.render.filepath = a.still
        bpy.ops.render.render(write_still=True)
        print("wrote", a.still, flush=True)


if __name__ == "__main__":
    main()
