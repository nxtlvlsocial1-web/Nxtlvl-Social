"""Shared helpers for the panic reel's Blender shots (blender/*.py). Every shot is a pure function of the frame:
a frame_change_pre handler sets all animated values, so any frame renders the same on its own.

Run a shot:  blender -b --factory-startup -P blender/<shot>.py -- --out DIR [--scale 1] [--engine CYCLES|EEVEE]
             [--samples 96] [--frames A-B] [--device OPTIX|CUDA|CPU]
Frames are written as DIR/f_0001.png ...; build/render3d.sh encodes them to assets/video/.
"""
import argparse
import math
import sys

import bpy
from mathutils import Color, Vector


def args():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--scale", type=float, default=1.0)
    ap.add_argument("--engine", default="CYCLES")
    ap.add_argument("--samples", type=int, default=96)
    ap.add_argument("--frames", default="")
    ap.add_argument("--device", default="CPU")
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    return ap.parse_args(argv)


def clamp(x, a=0.0, b=1.0):
    return min(b, max(a, x))


def smooth(a, b, x):
    t = clamp((x - a) / (b - a))
    return t * t * (3 - 2 * t)


def lerp(a, b, t):
    if isinstance(a, (tuple, list)):
        return tuple(x + (y - x) * t for x, y in zip(a, b))
    return a + (b - a) * t


def fresh():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    return bpy.context.scene


def setup(sc, a, w, h, seconds, fps=30):
    r = sc.render
    r.resolution_x, r.resolution_y = int(w * a.scale) // 2 * 2, int(h * a.scale) // 2 * 2
    r.resolution_percentage = 100
    r.fps = fps
    sc.frame_start, sc.frame_end = 1, int(round(seconds * fps))
    if a.frames:
        s, e = a.frames.split("-")
        sc.frame_start, sc.frame_end = int(s), int(e)
    r.image_settings.file_format = "PNG"
    r.image_settings.color_mode = "RGB"
    r.filepath = a.out.rstrip("/\\") + "/f_"
    r.use_persistent_data = True
    r.use_lock_interface = True                      # the handlers change data while Cycles renders
    sc.view_settings.view_transform = "AgX"
    sc.view_settings.look = "AgX - Medium High Contrast"
    if a.engine.upper().startswith("EEVEE"):
        r.engine = "BLENDER_EEVEE_NEXT" if "BLENDER_EEVEE_NEXT" in {e.identifier for e in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items} else "BLENDER_EEVEE"
        e = sc.eevee
        e.taa_render_samples = a.samples
        for k in ("use_raytracing", "use_shadows"):
            if hasattr(e, k):
                setattr(e, k, True)
    else:
        r.engine = "CYCLES"
        c = sc.cycles
        c.samples = a.samples
        c.use_denoising = True
        c.use_adaptive_sampling = True
        c.max_bounces = 4
        c.transmission_bounces = 4
        c.diffuse_bounces = 2
        c.glossy_bounces = 3
        c.use_auto_tile = False
        c.adaptive_threshold = 0.03
        c.caustics_reflective = c.caustics_refractive = False
        if a.device.upper() != "CPU":
            prefs = bpy.context.preferences.addons["cycles"].preferences
            prefs.compute_device_type = a.device.upper()
            prefs.get_devices()
            for d in prefs.devices:
                d.use = d.type != "CPU"
            c.device = "GPU"
            if a.device.upper() == "OPTIX":
                c.denoiser = "OPTIX"
        else:
            c.denoiser = "OPENIMAGEDENOISE"
    return sc


def world_color(sc, col, strength=1.0):
    w = bpy.data.worlds.new("W")
    sc.world = w
    w.use_nodes = True
    bg = w.node_tree.nodes["Background"]
    bg.inputs[0].default_value = (*col, 1)
    bg.inputs[1].default_value = strength
    return bg


def camera(sc, loc, look, lens=50, dof=None, fstop=2.8):
    cd = bpy.data.cameras.new("Cam")
    cd.lens = lens
    if dof:
        cd.dof.use_dof = True
        cd.dof.focus_distance = dof
        cd.dof.aperture_fstop = fstop
    cam = bpy.data.objects.new("Cam", cd)
    sc.collection.objects.link(cam)
    sc.camera = cam
    aim(cam, loc, look)
    return cam


def aim(obj, loc, look):
    obj.location = loc
    d = Vector(look) - Vector(loc)
    obj.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()


def area_light(sc, name, loc, look, power, size, col=(1, 1, 1)):
    ld = bpy.data.lights.new(name, "AREA")
    ld.energy = power
    ld.size = size
    ld.color = col
    o = bpy.data.objects.new(name, ld)
    sc.collection.objects.link(o)
    aim(o, loc, look)
    return o


def principled(name, base, rough=0.3, metal=0.0, coat=0.0, sss=0.0, trans=0.0, emit=None, emit_str=0.0, ior=1.45, alpha=1.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*base, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    b.inputs["IOR"].default_value = ior
    b.inputs["Coat Weight"].default_value = coat
    b.inputs["Subsurface Weight"].default_value = sss
    b.inputs["Transmission Weight"].default_value = trans
    b.inputs["Alpha"].default_value = alpha
    if emit:
        b.inputs["Emission Color"].default_value = (*emit, 1)
        b.inputs["Emission Strength"].default_value = emit_str
    if alpha < 1:
        m.blend_method = "BLEND" if hasattr(m, "blend_method") else None
    return m, b


def emission(name, col, strength):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs[0].default_value = (*col, 1)
    em.inputs[1].default_value = strength
    nt.links.new(em.outputs[0], out.inputs[0])
    return m, em


def link(sc, obj):
    sc.collection.objects.link(obj)
    return obj


def sphere(sc, name, r, loc, mat=None, seg=32, ring=16, smooth_=True, mesh=None):
    if mesh is None:
        import bmesh
        mesh = bpy.data.meshes.new(name)
        bm = bmesh.new()
        bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=ring, radius=r)
        bm.to_mesh(mesh)
        bm.free()
        if smooth_:
            for p in mesh.polygons:
                p.use_smooth = True
        if mat:
            mesh.materials.append(mat)
    o = bpy.data.objects.new(name, mesh)
    o.location = loc
    return link(sc, o)


def glare(sc, kind="BLOOM", size=7, threshold=0.8, mix=0.0):
    """compositor bloom on bright parts (EEVEE Next has no bloom of its own)"""
    sc.use_nodes = True
    nt = sc.node_tree
    nt.nodes.clear()
    rl = nt.nodes.new("CompositorNodeRLayers")
    g = nt.nodes.new("CompositorNodeGlare")
    kinds = {i.identifier for i in g.bl_rna.properties["glare_type"].enum_items}
    g.glare_type = kind if kind in kinds else "FOG_GLOW"
    for k, v in (("size", size), ("threshold", threshold), ("mix", mix), ("quality", "HIGH")):
        if hasattr(g, k):
            try:
                setattr(g, k, v)
            except Exception:
                pass
    comp = nt.nodes.new("CompositorNodeComposite")
    nt.links.new(rl.outputs["Image"], g.inputs["Image"])
    nt.links.new(g.outputs["Image"], comp.inputs["Image"])
    return g


def on_frame(sc, fn):
    def h(scene, *_):
        t = (scene.frame_current - 1) / scene.render.fps
        fn(t)
    bpy.app.handlers.frame_change_pre.append(h)
    fn((sc.frame_start - 1) / sc.render.fps)


def render(sc):
    bpy.ops.render.render(animation=True)


def noise1(x, seed=0.0):
    """smooth 1D value noise in [-1, 1]"""
    i = math.floor(x)
    f = x - i

    def h(n):
        return math.sin(n * 127.1 + seed * 311.7) * 43758.5453 % 1.0 * 2 - 1
    u = f * f * (3 - 2 * f)
    return h(i) * (1 - u) + h(i + 1) * u


def world_gradient(sc, stops, strength=1.0):
    """sky by view height: stops = [(pos 0..1 from straight down to straight up, (r, g, b)), ...]"""
    w = bpy.data.worlds.new("W")
    sc.world = w
    w.use_nodes = True
    nt = w.node_tree
    bg = nt.nodes["Background"]
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs["From Min"].default_value = -1.0
    mr.inputs["From Max"].default_value = 1.0
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    el = ramp.color_ramp.elements
    el[0].position, el[0].color = stops[0][0], (*stops[0][1], 1)
    el[1].position, el[1].color = stops[-1][0], (*stops[-1][1], 1)
    for p, c in stops[1:-1]:
        e = el.new(p)
        e.color = (*c, 1)
    nt.links.new(tc.outputs["Generated"], sep.inputs[0])
    nt.links.new(sep.outputs["Z"], mr.inputs["Value"])
    nt.links.new(mr.outputs["Result"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bg.inputs[0])
    bg.inputs[1].default_value = strength
    return bg, ramp


def box(sc, name, size, loc, mat=None, bevel=0.0):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    o = bpy.context.active_object
    o.name = name
    o.scale = size
    bpy.ops.object.transform_apply(scale=True)
    if bevel:
        m = o.modifiers.new("bev", "BEVEL")
        m.width = bevel
        m.segments = 3
    if mat:
        o.data.materials.append(mat)
    for p in o.data.polygons:
        p.use_smooth = True
    return o


def ghost(name, col, alpha, emit=0.0):
    """see-through tinted material (cheap: mix of transparent and glossy-diffuse)"""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    b = nt.nodes.new("ShaderNodeBsdfPrincipled")
    b.inputs["Base Color"].default_value = (*col, 1)
    b.inputs["Roughness"].default_value = 0.25
    b.inputs["Emission Color"].default_value = (*col, 1)
    b.inputs["Emission Strength"].default_value = emit
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    mix = nt.nodes.new("ShaderNodeMixShader")
    mix.inputs[0].default_value = alpha
    nt.links.new(tr.outputs[0], mix.inputs[1])
    nt.links.new(b.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs[0])
    return m, mix, b
