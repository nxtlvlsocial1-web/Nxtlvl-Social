import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit; from kit import *; import drone as D
out, kind, view, w, spp = sys.argv[sys.argv.index("--") + 1:][:5]; w = int(w); kit.reset(w, int(w * 1.0), int(spp)); S = kit.S
d = D.build(kind, .5); bpy.context.view_layer.update(); D.droplets(d["root"])
def area(p, t, e, s, col): l = bpy.data.lights.new("a", "AREA"); l.energy = e; l.size = s; l.color = col; o = bpy.data.objects.new("a", l); S.collection.objects.link(o); o.location = p; o.rotation_euler = (V(t) - V(p)).to_track_quat("-Z", "Y").to_euler()
area((-1.2, 1.0, 1.1), (0, 0, 0), 60, .8, (.72, .85, 1)); area((-.9, -1.5, .7), (0, 0, 0), 34, .7, (.62, .78, 1)); area((1.6, .3, 1.3), (0, 0, 0), 9, 1.2, (.8, .9, 1))
views = dict(front=((1.05, .30, .10), (0, 0, -.01), 70), three=((.62, -.62, .34), (0, 0, -.01), 60), back=((-.62, -.52, .06), (-.02, 0, -.02), 60), nose=((.42, .13, .015), (.11, 0, -.02), 80), top=((.1, -.35, .75), (0, 0, 0), 60))
p, t, f = views[view]; c = bpy.data.cameras.new("c"); c.lens = f; c.dof.use_dof = True; c.dof.aperture_fstop = 5.6; c.dof.focus_distance = (V(p) - V(t)).length - .06; o = bpy.data.objects.new("c", c); S.collection.objects.link(o); o.location = p; o.rotation_euler = (V(t) - V(p)).to_track_quat("-Z", "Y").to_euler(); S.camera = o
S.render.filepath = out; bpy.ops.render.render(write_still=True)
