"""AI.NXTLVL "studio" reel: the hero scene, built entirely from code (Blender 4.5 LTS, Cycles).

Hero: the AI.NXTLVL four-point star as a faceted glass gem with a small hot core (the one bright spot).
World: the "ethereal" gradient (ice blue -> violet -> midnight; the darkest colour anchors the blend, the lightest fades
out softly; grain added in the edit so it never bands), a thin volumetric haze for light shafts, out-of-focus dust.
Camera: 85 mm, f/2, focus on the star.

Look-dev (here, CPU):  python build/scene.py --still OUT.png --w 540 --h 960 --samples 96
Laptop (RTX 3050, OptiX): the same file with --gpu and full size; see blender/README.md.
"""
import argparse
import math
import sys

import bpy  # noqa: I001  (bpy must load before bmesh)
import bmesh
from mathutils import Vector

# brand + ethereal palette (linear values are computed from sRGB hex)
MIDNIGHT = "#07050f"
DEEP = "#10022c"
VIOLET = "#7f1bf8"
LAVENDER = "#b687f9"
ICE = "#cfe6ff"
STAR = "#7a2ffb"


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
    p.add_argument("--rot", type=float, default=-24.0, help="star turn in degrees for the still")
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
    return p.parse_args(argv)


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def star_mesh(name="Star", r=1.0, depth=0.38, n=160, p=3.3):
    """Faceted four-point star: an astroid-like outline (concave sides) fanned to a front and back apex."""
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    ring = []
    for i in range(n):
        t = 2 * math.pi * i / n
        c, s = math.cos(t), math.sin(t)
        x = math.copysign(abs(c) ** p, c) * r
        y = math.copysign(abs(s) ** p, s) * r
        ring.append(bm.verts.new((x, y, 0)))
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
    # facets: the four ridges from apex to tip stay sharp, the faces between them shade smooth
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
    bsdf.inputs["Base Color"].default_value = lin("#d6c2ff")
    bsdf.inputs["Transmission Weight"].default_value = 1.0
    bsdf.inputs["Roughness"].default_value = 0.04
    bsdf.inputs["IOR"].default_value = 1.52
    if "Dispersion" in bsdf.inputs:  # Cycles 4.2+: a touch of rainbow on the edges
        bsdf.inputs["Dispersion"].default_value = 0.06
    if "Thin Film Thickness" in bsdf.inputs:  # faint iridescent sheen, ethereal
        bsdf.inputs["Thin Film Thickness"].default_value = 380.0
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


def gradient_backdrop(cam_dist):
    """A large emissive card behind the star: midnight anchors the bottom, violet in the middle, ice blue fading
    softly at the top, with a slow noise warp so it reads as light in air, not a flat ramp."""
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
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 0.9
    noise.inputs["Distortion"].default_value = 0.6
    noise.inputs["Detail"].default_value = 3.0
    noise.inputs["Roughness"].default_value = 0.45
    mix = nt.nodes.new("ShaderNodeMath")
    mix.operation = "MULTIPLY_ADD"
    mix.inputs[1].default_value = 0.30
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    cr = ramp.color_ramp
    cr.interpolation = "B_SPLINE"
    cr.elements[0].position = 0.0
    cr.elements[0].color = lin(MIDNIGHT)
    cr.elements[1].position = 1.0
    cr.elements[1].color = lin(ICE)
    for pos, col in ((0.38, DEEP), (0.62, VIOLET), (0.82, LAVENDER)):
        e = cr.elements.new(pos)
        e.color = lin(col)
    # generated coords: y runs 0 (bottom) -> 1 (top) on the card
    nt.links.new(tc.outputs["Generated"], sep.inputs[0])
    nt.links.new(tc.outputs["Generated"], noise.inputs["Vector"])
    nt.links.new(noise.outputs["Fac"], mix.inputs[0])
    nt.links.new(sep.outputs["Y"], mix.inputs[2])
    nt.links.new(mix.outputs[0], ramp.inputs["Fac"])
    glow_map = nt.nodes.new("ShaderNodeMapping")
    glow_map.inputs["Location"].default_value = (-0.5, -0.52, 0)
    glow_map.inputs["Scale"].default_value = (1.9, 1.1, 1)
    glow = nt.nodes.new("ShaderNodeTexGradient")
    glow.gradient_type = "SPHERICAL"
    glow_pow = nt.nodes.new("ShaderNodeMath")
    glow_pow.operation = "POWER"
    glow_pow.inputs[1].default_value = 2.2
    add = nt.nodes.new("ShaderNodeMix")
    add.data_type = "RGBA"
    add.blend_type = "ADD"
    add.inputs["B"].default_value = lin(VIOLET)
    nt.links.new(tc.outputs["Generated"], glow_map.inputs["Vector"])
    nt.links.new(glow_map.outputs[0], glow.inputs["Vector"])
    nt.links.new(glow.outputs["Fac"], glow_pow.inputs[0])
    nt.links.new(glow_pow.outputs[0], add.inputs["Factor"])
    nt.links.new(ramp.outputs["Color"], add.inputs["A"])
    nt.links.new(add.outputs["Result"], em.inputs["Color"])
    em.inputs["Strength"].default_value = 1.0
    nt.links.new(em.outputs[0], out.inputs[0])
    bd.data.materials.append(m)
    bd.visible_shadow = False
    return bd


def haze():
    """Thin volumetric haze around the star so the key light draws visible shafts."""
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 1.5, 0))
    box = bpy.context.object
    box.name = "Haze"
    box.scale = (12, 14, 16)
    m = bpy.data.materials.new("Haze")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    vs = nt.nodes.new("ShaderNodeVolumePrincipled")
    vs.inputs["Density"].default_value = 0.006
    vs.inputs["Color"].default_value = lin("#d9ccff")
    vs.inputs["Anisotropy"].default_value = 0.55
    nt.links.new(vs.outputs[0], out.inputs["Volume"])
    box.data.materials.append(m)
    box.visible_shadow = False
    return box


def dust(seed=7, count=70):
    """Out-of-focus motes: tiny emissive spheres scattered in front of and behind the focus plane (bokeh)."""
    import random
    rnd = random.Random(seed)
    mats = [emit_mat("DustIce", ICE, 6.0), emit_mat("DustViolet", LAVENDER, 5.0)]
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=1)
    proto = bpy.context.object
    proto.name = "DustProto"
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


def build(a):
    reset()
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.samples = a.samples
    sc.cycles.use_denoising = True
    sc.cycles.max_bounces = 16
    sc.cycles.transmission_bounces = 16
    sc.cycles.volume_bounces = 1
    sc.cycles.volume_step_rate = 4.0
    sc.render.resolution_x = a.w
    sc.render.resolution_y = a.h
    sc.render.film_transparent = False
    sc.view_settings.view_transform = "AgX"
    sc.view_settings.look = "AgX - Medium High Contrast"
    if a.gpu:
        prefs = bpy.context.preferences.addons["cycles"].preferences
        prefs.compute_device_type = "OPTIX"
        prefs.get_devices()
        for d in prefs.devices:
            d.use = True
        sc.cycles.device = "GPU"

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
    # the one bright spot: a small hot core inside the glass
    core = star_mesh("Core", r=0.16, depth=0.05)
    core.data.materials.append(emit_mat("CoreGlow", "#efe6ff", 14.0))
    core.parent = star

    gradient_backdrop(8)
    haze()
    dust()

    # key: soft cool light high left, cutting through the haze
    bpy.ops.object.light_add(type="SPOT", location=(-3.2, -2.2, 5.2))
    key = bpy.context.object
    key.data.energy = 2600
    key.data.color = lin(ICE)[:3]
    key.data.spot_size = math.radians(32)
    key.data.spot_blend = 0.6
    key.data.shadow_soft_size = 0.35
    key.rotation_euler = (Vector((0, 0, 0.15)) - key.location).to_track_quat("-Z", "Y").to_euler()
    # rim: violet from behind right, outlines the facets
    bpy.ops.object.light_add(type="AREA", location=(2.8, 3.2, 1.4))
    rim = bpy.context.object
    rim.data.energy = 2600
    rim.data.size = 2.5
    rim.data.color = lin(VIOLET)[:3]
    rim.rotation_euler = (Vector((0, 0, 0.15)) - rim.location).to_track_quat("-Z", "Y").to_euler()
    # fill: very low, from the front, so the dark side never goes dead black
    bpy.ops.object.light_add(type="AREA", location=(0.5, -5, -1.0))
    fill = bpy.context.object
    fill.data.energy = 90
    fill.data.size = 4
    fill.data.color = lin("#b9a6ff")[:3]
    fill.rotation_euler = (Vector((0, 0, 0)) - fill.location).to_track_quat("-Z", "Y").to_euler()

    # camera: 85 mm, shallow focus on the star
    bpy.ops.object.camera_add(location=(0, -7.4, 0.55))
    cam = bpy.context.object
    cam.rotation_euler = (math.radians(87.5), 0, 0)
    cam.data.lens = 85
    cam.data.sensor_width = 36
    cam.data.dof.use_dof = True
    cam.data.dof.focus_object = star
    cam.data.dof.aperture_fstop = 2.0
    sc.camera = cam

    # compositor: soft bloom so the core and rim highlights breathe (grain is added in the edit, after scaling)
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
