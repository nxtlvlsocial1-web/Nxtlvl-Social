import os, math, numpy as np, bpy
from mathutils import Vector
HERE = os.path.dirname(os.path.abspath(__file__))


def reset(w, h, samples):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene; s.render.engine = "CYCLES"; s.render.resolution_x, s.render.resolution_y = w, h
    s.cycles.samples = samples; s.cycles.use_denoising = True; s.render.image_settings.file_format = "PNG"
    try:
        s.cycles.denoiser = "OPENIMAGEDENOISE"
    except TypeError:
        pass
    try:  # the graphics card, when there is one
        pr = bpy.context.preferences.addons["cycles"].preferences; pr.compute_device_type = "OPTIX"; pr.get_devices()
        for d in pr.devices:
            d.use = d.type == "OPTIX"
        if any(d.use for d in pr.devices):
            s.cycles.device = "GPU"; s.cycles.denoiser = "OPENIMAGEDENOISE"; s.cycles.denoising_use_gpu = True; print("rendering on the GPU")
    except Exception as e:
        print("rendering on the CPU:", e)
    s.world = bpy.data.worlds.new("w"); s.world.use_nodes = True
    return s


def load(name, mat, scale=1.0):
    z = np.load(os.path.join(HERE, "meshes", name + ".npz")); me = bpy.data.meshes.new(name)
    me.from_pydata((z["v"] * scale).tolist(), [], z["f"].tolist()); me.update()
    me.polygons.foreach_set("use_smooth", np.ones(len(me.polygons), bool)); me.normals_split_custom_set_from_vertices(z["n"].tolist())
    o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o); me.materials.append(mat); return o


def gold(rough=.07, tone=(1.0, .65, .20)):
    m = bpy.data.materials.new("gold"); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*tone, 1); b.inputs["Metallic"].default_value = 1; b.inputs["Roughness"].default_value = rough
    return m


def cam(loc, to, lens, roll=0, focus=None, f=4):
    c = bpy.data.cameras.new("c"); o = bpy.data.objects.new("c", c); bpy.context.collection.objects.link(o)
    o.location = loc; q = (Vector(to) - Vector(loc)).to_track_quat("-Z", "Y"); o.rotation_euler = q.to_euler()
    o.rotation_euler.rotate_axis("Z", roll); c.lens = lens; bpy.context.scene.camera = o
    if focus is not None:
        c.dof.use_dof = True; c.dof.focus_distance = focus; c.dof.aperture_fstop = f
    return o


def area(loc, to, size, power, color=(1, 1, 1), sy=None, spread=None):
    l = bpy.data.lights.new("a", "AREA"); l.energy = power; l.color = color; l.size = size
    if sy:
        l.shape = "RECTANGLE"; l.size_y = sy
    if spread:
        l.spread = spread
    o = bpy.data.objects.new("a", l); bpy.context.collection.objects.link(o); o.location = loc
    o.rotation_euler = (Vector(to) - Vector(loc)).to_track_quat("-Z", "Y").to_euler(); return o


def crystal(ior=2.0):
    """Clear cubic crystal."""
    m = bpy.data.materials.new("crystal"); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (1, 1, 1, 1); b.inputs["Roughness"].default_value = 0; b.inputs["IOR"].default_value = ior; b.inputs["Transmission Weight"].default_value = 1
    return m
