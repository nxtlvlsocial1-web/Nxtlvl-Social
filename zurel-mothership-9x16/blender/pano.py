"""blender -b --python pano.py -- LOOK LAYER [WIDTH SPP]: one 360 degree sky plate, seen from the aircraft. LAYER: sky, sun, fl1, fl2, depth. Writes ../assets/sky/LOOK_LAYER.exr"""
import sys, os, time; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit; from kit import *; import storm as T
a = sys.argv[sys.argv.index("--") + 1:]; look, layer = a[0], a[1]; W = int(a[2]) if len(a) > 2 else 8192; spp = int(a[3]) if len(a) > 3 else 40; O = os.path.abspath(os.path.join(AS, "sky")); os.makedirs(O, exist_ok=True)
kit.reset(W, W // 2, spp); S = kit.S; c = S.cycles; c.volume_bounces = 7; c.max_bounces = 8; c.volume_step_rate = 1; c.volume_max_steps = 256; c.use_light_tree = False; c.time_limit = float(os.environ.get('LIMIT', 5400)); c.adaptive_threshold = .02; S.view_settings.view_transform = "Raw"; S.view_settings.look = "None"; S.view_settings.exposure = 0; c.use_auto_tile = True; c.tile_size = 2048; c.denoising_use_gpu = False
LOOKS = dict(storm=dict(sun=(-.80, .50, .085), glow=2.0, amb=.62, seed=4, n=24, floor=-240, lid=True), dawn=dict(sun=(.62, .72, .16), glow=2.4, amb=1.5, seed=19, n=18, floor=-300, lid=False))
q = LOOKS[look]
if layer == "depth":   # a cloud that glows with its own distance: what comes out is how far away it is
    m = bpy.data.materials.new("d"); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); o = nt.nodes.new("ShaderNodeOutputMaterial"); v = nt.nodes.new("ShaderNodeVolumePrincipled"); at = nt.nodes.new("ShaderNodeAttribute"); at.attribute_name = "density"; k = nt.nodes.new("ShaderNodeMath"); k.operation = "MULTIPLY"; k.inputs[1].default_value = .2; nt.links.new(at.outputs["Fac"], k.inputs[0]); nt.links.new(k.outputs[0], v.inputs["Density"]); v.inputs["Density Attribute"].default_value = ""; v.inputs["Color"].default_value = (0, 0, 0, 1); g = nt.nodes.new("ShaderNodeNewGeometry"); l = nt.nodes.new("ShaderNodeVectorMath"); l.operation = "LENGTH"; nt.links.new(g.outputs["Position"], l.inputs[0]); e = nt.nodes.new("ShaderNodeMath"); e.operation = "MULTIPLY"; nt.links.new(l.outputs["Value"], e.inputs[0]); nt.links.new(k.outputs[0], e.inputs[1]); e2 = nt.nodes.new("ShaderNodeMath"); e2.operation = "MULTIPLY"; e2.inputs[1].default_value = .001; nt.links.new(e.outputs[0], e2.inputs[0]); nt.links.new(e2.outputs[0], v.inputs["Emission Strength"]); v.inputs["Emission Color"].default_value = (1, 1, 1, 1); nt.links.new(v.outputs[0], o.inputs["Volume"]); MC["cloudm"] = MC["lid"] = m
    S.world.node_tree.nodes["Background"].inputs[0].default_value = (4, 4, 4, 1); S.world.node_tree.nodes["Background"].inputs[1].default_value = 1; c.volume_bounces = 0; c.sample_clamp_direct = 0
elif layer == "mask":   # where the clouds are, without the ceiling: see ceiling.py
    S.render.film_transparent = True; S.world.node_tree.nodes["Background"].inputs[1].default_value = 0; c.volume_bounces = 0; q["lid"] = False
elif layer in ("sky", "sun"): T.sky(q["sun"], 1.0, 1.0, layer)
else:
    S.world.node_tree.nodes["Background"].inputs[1].default_value = 0
    for p, w, r in dict(fl1=[((-620, 400, 40), 9e7, 60), ((-900, 60, 120), 5e7, 60)], fl2=[((420, -520, -40), 7e7, 60), ((160, 60, -330), 2.2e7, 50)])[layer]: T.flash(p, w, r)
T.field(q["seed"], n=q["n"], floor=q["floor"], lid=q["lid"])
cam = bpy.data.cameras.new("c"); cam.type = "PANO"; cam.panorama_type = "EQUIRECTANGULAR"; cam.clip_end = 1e5; co = bpy.data.objects.new("c", cam); S.collection.objects.link(co); S.camera = co; co.rotation_euler = (pi / 2, 0, -pi / 2)   # +x in the middle of the plate
r = S.render; r.image_settings.file_format = "OPEN_EXR"; r.image_settings.color_mode = "RGBA" if layer == "mask" else "RGB"; r.image_settings.color_depth = "16"; r.image_settings.exr_codec = "DWAA"; r.filepath = f"{O}/{look}_{layer}.exr"; t = time.time(); bpy.ops.render.render(write_still=True)
im = bpy.data.images.load(r.filepath); print("DONE", look, layer, round(time.time() - t), "s", flush=True)
