import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit; from kit import *; import aircraft as A
a = sys.argv[sys.argv.index("--") + 1:]; out, spp, sc = a[0], int(a[1]), float(a[2]); kit.reset(int(1000 * sc), int(700 * sc), spp); S = kit.S; S.world.node_tree.nodes["Background"].inputs[0].default_value = (.35, .42, .5, 1); S.world.node_tree.nodes["Background"].inputs[1].default_value = .6
M = A.mothership(); sun = bpy.data.lights.new("s", "SUN"); sun.energy = 4; sun.angle = .02; o = bpy.data.objects.new("s", sun); S.collection.objects.link(o); o.rotation_euler = (.9, .25, .6)
cam = bpy.data.cameras.new("c"); co = bpy.data.objects.new("c", cam); S.collection.objects.link(co); S.camera = co
VW = {"q": ((17, 15, 7), (0, 0, .3), 40, 0), "side": ((1, 30, 2), (0, 0, .5), 50, 1), "bay": ((3.6, 5.2, -.2), (.2, .6, 0), 32, 1), "nose": ((12.5, 4.5, -1.6), (6, 0, -.2), 50, 0), "rear": ((-16, -12, 6), (-2, 0, .8), 42, 0), "wing": ((3.5, 5.5, 2.1), (-.5, 12, 1.4), 26, 0), "dr": ((1.6, 1.5, .5), (0, 0, 0), 55, 0)}
for k in a[3:]:
    p, t, f, op = VW[k]; M["open"](op); co.location = p; co.rotation_euler = (V(t) - V(p)).to_track_quat("-Z", "Y").to_euler(); cam.lens = f; d = None
    if k == "dr": M["root"].location = (0, 0, 60); d = A.drone(None)
    S.render.filepath = f"{out}/{k}.png"; bpy.ops.render.render(write_still=True)
