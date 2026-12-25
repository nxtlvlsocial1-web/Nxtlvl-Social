"""blender -b --python view.py -- OUT.png EXPOSURE A.exr=gain[,r,g,b] ...: a tone-mapped look at a mix of plates"""
import bpy, sys, os, numpy as np
a = sys.argv[sys.argv.index("--") + 1:]; s = bpy.context.scene; s.view_settings.view_transform = "AgX"; s.view_settings.look = "AgX - Medium High Contrast"; s.view_settings.exposure = float(a[1]); s.render.image_settings.file_format = "PNG"; out = None
for q in a[2:]:
    f, g = q.split("="); g = [float(x) for x in g.split(",")]; g = (g * 3)[:3] if len(g) == 1 else [g[0] * k for k in g[1:]]; i = bpy.data.images.load(os.path.abspath(f)); w, h = i.size; x = np.empty(w * h * 4, np.float32); i.pixels.foreach_get(x); x = x.reshape(-1, 4) * np.array([*g, 1], np.float32); out = x if out is None else out + x
o = bpy.data.images.new("o", w, h, float_buffer=True); o.colorspace_settings.name = "Linear Rec.709"; out[:, 3] = 1; o.pixels.foreach_set(out.ravel()); o.update(); o.save_render(os.path.abspath(a[0]), scene=s); print("DONE", w, h)
