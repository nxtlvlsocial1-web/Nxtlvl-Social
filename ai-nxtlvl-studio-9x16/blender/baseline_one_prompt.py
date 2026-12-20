# BASELINE for the comparison (the left side of the opening slider). Written by a fresh Claude session from the one
# line "make a 3D animation of a glowing star", plus a format note so it could be rendered here (one Blender 4.5 script,
# 1080x1920, 40 fps, 3 s, Cycles, PNG frames to the folder after "--"). Unedited below this comment.
# Glowing star, Blender 4.5 / Cycles, 1080x1920, 40 fps, 3 s (120 frames), PNG frames.
# Usage: blender -b -P glowing_star.py -- /path/to/output_folder
import bpy
import bmesh
import math
import os
import random
import sys

# ---------------------------------------------------------------- arguments
argv = sys.argv
args = argv[argv.index("--") + 1:] if "--" in argv else []
if not args:
    raise SystemExit('Pass the output folder after "--", e.g. blender -b -P glowing_star.py -- ./frames')
OUT_DIR = os.path.abspath(args[0])
os.makedirs(OUT_DIR, exist_ok=True)

FPS = 40
SECONDS = 3
FRAMES = FPS * SECONDS  # 120
random.seed(7)

# ---------------------------------------------------------------- helpers
def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))

def smoothstep(e0, e1, x):
    t = clamp((x - e0) / (e1 - e0))
    return t * t * (3 - 2 * t)

def ease_out_cubic(t):
    t = clamp(t)
    return 1 - (1 - t) ** 3

def ease_out_back(t, s=1.9):
    t = clamp(t)
    return 1 + (s + 1) * (t - 1) ** 3 + s * (t - 1) ** 2

def set_opt(node, attr=None, value=None, sock=None, sock_value=None):
    """Set a node option as an RNA property or, if the option became a socket, as an input."""
    if attr is not None and hasattr(node, attr):
        try:
            setattr(node, attr, value)
            return True
        except Exception:
            pass
    if sock is not None:
        s = node.inputs.get(sock)
        if s is not None and hasattr(s, "default_value"):
            try:
                s.default_value = value if sock_value is None else sock_value
                return True
            except Exception:
                pass
    return False

# ---------------------------------------------------------------- clean scene
scene = bpy.context.scene
for coll in (bpy.data.objects, bpy.data.meshes, bpy.data.materials, bpy.data.lights,
             bpy.data.cameras, bpy.data.worlds):
    for block in list(coll):
        coll.remove(block, do_unlink=True)

bpy.context.preferences.edit.keyframe_new_interpolation_type = 'LINEAR'

# ---------------------------------------------------------------- render settings
scene.render.engine = 'CYCLES'
scene.render.resolution_x = 1080
scene.render.resolution_y = 1920
scene.render.resolution_percentage = 100
scene.render.fps = FPS
scene.render.fps_base = 1.0
scene.frame_start = 1
scene.frame_end = FRAMES
scene.render.film_transparent = False
scene.render.use_persistent_data = True
scene.render.use_motion_blur = True
scene.render.motion_blur_shutter = 0.5

scene.cycles.samples = 160
scene.cycles.use_adaptive_sampling = True
scene.cycles.adaptive_threshold = 0.02
scene.cycles.use_denoising = True
try:
    scene.cycles.denoiser = 'OPENIMAGEDENOISE'
except Exception:
    pass
scene.cycles.max_bounces = 6

def enable_gpu():
    try:
        prefs = bpy.context.preferences.addons['cycles'].preferences
    except Exception:
        return False
    for dev_type in ('OPTIX', 'CUDA', 'HIP', 'METAL', 'ONEAPI'):
        try:
            prefs.compute_device_type = dev_type
        except Exception:
            continue
        try:
            prefs.refresh_devices()
        except Exception:
            try:
                prefs.get_devices()
            except Exception:
                pass
        found = [d for d in prefs.devices if d.type == dev_type]
        if found:
            for d in prefs.devices:
                d.use = (d.type == dev_type)
            print(f"[star] Rendering on GPU ({dev_type}): {[d.name for d in found]}")
            return True
    return False

scene.cycles.device = 'GPU' if enable_gpu() else 'CPU'
if scene.cycles.device == 'CPU':
    print("[star] No GPU found, rendering on CPU")

scene.render.image_settings.file_format = 'PNG'
scene.render.image_settings.color_mode = 'RGB'
scene.render.image_settings.color_depth = '8'
scene.render.image_settings.compression = 15
scene.render.filepath = os.path.join(OUT_DIR, "star_")

try:
    scene.view_settings.view_transform = 'AgX'
    scene.view_settings.look = 'AgX - Punchy'
except Exception:
    pass
scene.view_settings.exposure = 0.0

# ---------------------------------------------------------------- world
world = bpy.data.worlds.new("NightWorld")
scene.world = world
world.use_nodes = True
bg = world.node_tree.nodes.get("Background")
bg.inputs["Color"].default_value = (0.006, 0.004, 0.018, 1.0)
bg.inputs["Strength"].default_value = 1.0

# ---------------------------------------------------------------- materials
def star_material():
    mat = bpy.data.materials.new("StarGlow")
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = (1.0, 0.62, 0.18, 1.0)
    bsdf.inputs["Metallic"].default_value = 0.6
    bsdf.inputs["Roughness"].default_value = 0.18
    bsdf.inputs["Emission Color"].default_value = (1.0, 0.68, 0.28, 1.0)

    lw = nt.nodes.new("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.35
    facing = nt.nodes.new("ShaderNodeMath")       # 1 - 0.6 * facing: brighter faces toward camera
    facing.operation = 'MULTIPLY_ADD'
    facing.inputs[1].default_value = -0.6
    facing.inputs[2].default_value = 1.0
    glow = nt.nodes.new("ShaderNodeValue")         # animated glow strength
    glow.name = "GlowStrength"
    glow.outputs[0].default_value = 10.0
    mult = nt.nodes.new("ShaderNodeMath")
    mult.operation = 'MULTIPLY'

    nt.links.new(lw.outputs["Facing"], facing.inputs[0])
    nt.links.new(facing.outputs[0], mult.inputs[0])
    nt.links.new(glow.outputs[0], mult.inputs[1])
    nt.links.new(mult.outputs[0], bsdf.inputs["Emission Strength"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat, glow

def emission_material(name, color, strength):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (*color, 1.0)
    em.inputs["Strength"].default_value = strength
    nt.links.new(em.outputs["Emission"], out.inputs["Surface"])
    return mat

STAR_MAT, GLOW_NODE = star_material()
SPARK_MAT = emission_material("Sparkle", (1.0, 0.85, 0.6), 35.0)
DUST_MAT = emission_material("FarDust", (0.6, 0.7, 1.0), 6.0)

# ---------------------------------------------------------------- star mesh
def make_star(name, points=5, r_out=1.0, r_in=0.42, depth=0.32):
    bm = bmesh.new()
    ring = []
    for i in range(points * 2):
        a = math.pi / 2 + i * math.pi / points
        rad = r_out if i % 2 == 0 else r_in
        ring.append(bm.verts.new((rad * math.cos(a), 0.0, rad * math.sin(a))))
    front = bm.verts.new((0.0, -depth, 0.0))   # faces the camera (-Y)
    back = bm.verts.new((0.0, depth, 0.0))
    n = len(ring)
    for i in range(n):
        a, b = ring[i], ring[(i + 1) % n]
        bm.faces.new((front, b, a))
        bm.faces.new((back, a, b))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    obj = bpy.data.objects.new(name, me)
    scene.collection.objects.link(obj)
    bev = obj.modifiers.new("Bevel", 'BEVEL')
    bev.width = 0.015
    bev.segments = 2
    bev.limit_method = 'ANGLE'
    obj.data.materials.append(STAR_MAT)
    return obj

star = make_star("GlowingStar")

# ---------------------------------------------------------------- sparkles + far dust
def make_sphere_mesh(name):
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1.0)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = True
    return me

spark_mesh = make_sphere_mesh("SparkMesh")
spark_mesh.materials.append(SPARK_MAT)
dust_mesh = make_sphere_mesh("DustMesh")
dust_mesh.materials.append(DUST_MAT)

sparkles = []
for i in range(36):
    obj = bpy.data.objects.new(f"Sparkle_{i:02d}", spark_mesh)
    scene.collection.objects.link(obj)
    sparkles.append({
        "obj": obj,
        "r": random.uniform(1.3, 2.4),
        "z0": random.uniform(-2.6, 2.6),
        "speed": random.uniform(0.6, 1.6) * random.choice((-1, 1)),
        "phase": random.uniform(0, 2 * math.pi),
        "size": random.uniform(0.018, 0.045),
        "tw_speed": random.uniform(3.0, 8.0),
        "tw_phase": random.uniform(0, 2 * math.pi),
        "rise": random.uniform(0.1, 0.35),
    })

for i in range(120):
    obj = bpy.data.objects.new(f"Dust_{i:03d}", dust_mesh)
    scene.collection.objects.link(obj)
    obj.location = (random.uniform(-7, 7), random.uniform(12, 25), random.uniform(-11, 11))
    s = random.uniform(0.03, 0.07)
    obj.scale = (s, s, s)

# ---------------------------------------------------------------- lights
target = bpy.data.objects.new("LookTarget", None)
scene.collection.objects.link(target)

def area_light(name, loc, energy, color, size):
    ld = bpy.data.lights.new(name, 'AREA')
    ld.energy = energy
    ld.color = color
    ld.size = size
    obj = bpy.data.objects.new(name, ld)
    obj.location = loc
    scene.collection.objects.link(obj)
    c = obj.constraints.new('TRACK_TO')
    c.target = target
    c.track_axis = 'TRACK_NEGATIVE_Z'
    c.up_axis = 'UP_Y'
    return obj

area_light("Key", (2.5, -5.0, 4.0), 300, (1.0, 0.95, 0.9), 3.0)
area_light("RimViolet", (-3.0, 3.0, 2.0), 600, (0.55, 0.3, 1.0), 2.0)
area_light("RimCyan", (3.0, 3.0, -2.0), 400, (0.3, 0.7, 1.0), 2.0)

# ---------------------------------------------------------------- camera
cam_data = bpy.data.cameras.new("Camera")
cam_data.lens = 50
cam_data.sensor_fit = 'AUTO'
cam_data.dof.use_dof = True
cam_data.dof.aperture_fstop = 2.0
cam = bpy.data.objects.new("Camera", cam_data)
cam.rotation_euler = (math.pi / 2, 0.0, 0.0)  # looks toward +Y
scene.collection.objects.link(cam)
scene.camera = cam

# ---------------------------------------------------------------- animation (keyed every frame)
for f in range(1, FRAMES + 1):
    t = (f - 1) / FPS

    # Star: pop-in with overshoot, spin-in, then gentle sway and float.
    s = max(ease_out_back(t / 0.7), 0.001)
    star.scale = (s, s, s)
    sway = 0.28 * math.sin(2 * math.pi * t / 3.0) * smoothstep(0.8, 1.8, t)
    spin = -1.5 * math.pi * (1 - ease_out_cubic(t / 1.6))
    star.rotation_euler = (0.12 * math.sin(2 * math.pi * t / 3.0), 0.0, spin + sway)
    star.location = (0.0, 0.0, 0.06 * math.sin(2 * math.pi * t / 1.5))
    star.keyframe_insert("scale", frame=f)
    star.keyframe_insert("rotation_euler", frame=f)
    star.keyframe_insert("location", frame=f)

    # Glow: flash on arrival, then a soft breathing pulse.
    flash = 14.0 * math.exp(-((t - 0.35) / 0.18) ** 2)
    breathe = 1.5 * math.sin(2 * math.pi * t * 1.333)
    GLOW_NODE.outputs[0].default_value = (9.0 + flash + breathe) * smoothstep(0.0, 0.3, t)
    GLOW_NODE.outputs[0].keyframe_insert("default_value", frame=f)

    # Sparkles: burst outward from the star, then orbit, rise and twinkle.
    emerge = ease_out_cubic((t - 0.15) / 0.9)
    appear = smoothstep(0.1, 0.3, t)
    for sp in sparkles:
        th = sp["phase"] + sp["speed"] * t
        x = sp["r"] * emerge * math.cos(th)
        y = sp["r"] * 0.9 * emerge * math.sin(th)
        z = sp["z0"] * emerge + sp["rise"] * t
        tw = 0.55 + 0.45 * math.sin(sp["tw_speed"] * t + sp["tw_phase"])
        sc = max(sp["size"] * appear * tw, 0.0005)
        o = sp["obj"]
        o.location = (x, y, z)
        o.scale = (sc, sc, sc)
        o.keyframe_insert("location", frame=f)
        o.keyframe_insert("scale", frame=f)

    # Camera: slow push-in, focus follows the star.
    dist = 9.6 - 1.0 * ease_out_cubic(t / SECONDS)
    cam.location = (0.0, -dist, 0.0)
    cam.keyframe_insert("location", frame=f)
    cam_data.dof.focus_distance = dist
    cam_data.dof.keyframe_insert("focus_distance", frame=f)

# ---------------------------------------------------------------- compositor glow
scene.use_nodes = True
scene.render.use_compositing = True
tree = scene.node_tree
tree.nodes.clear()
rl = tree.nodes.new("CompositorNodeRLayers")
comp = tree.nodes.new("CompositorNodeComposite")

bloom = tree.nodes.new("CompositorNodeGlare")
if not set_opt(bloom, "glare_type", 'BLOOM', "Type", 'Bloom'):
    set_opt(bloom, "glare_type", 'FOG_GLOW', "Type", 'Fog Glow')
set_opt(bloom, "quality", 'HIGH', "Quality", 'High')
set_opt(bloom, "threshold", 0.8, "Threshold")
set_opt(bloom, "size", 9, "Size", 1.0)
set_opt(bloom, "mix", 0.0, "Strength", 1.0)

streaks = tree.nodes.new("CompositorNodeGlare")
set_opt(streaks, "glare_type", 'STREAKS', "Type", 'Streaks')
set_opt(streaks, "quality", 'HIGH', "Quality", 'High')
set_opt(streaks, "threshold", 2.0, "Threshold")
set_opt(streaks, "streaks", 4, "Streaks")
set_opt(streaks, "angle_offset", 0.0, "Streaks Angle")
set_opt(streaks, "fade", 0.93, "Fade")
set_opt(streaks, "mix", -0.6, "Strength", 0.4)

tree.links.new(rl.outputs["Image"], bloom.inputs["Image"])
tree.links.new(bloom.outputs["Image"], streaks.inputs["Image"])
tree.links.new(streaks.outputs["Image"], comp.inputs["Image"])

# ---------------------------------------------------------------- render
print(f"[star] Rendering {FRAMES} frames at 1080x1920, {FPS} fps to {OUT_DIR}")
bpy.ops.render.render(animation=True)
print("[star] Done")
