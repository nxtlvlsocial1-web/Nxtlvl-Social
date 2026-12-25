"""blender -b --python view.py -- OUT.png A.exr [gain]: a tone-mapped look at a plate"""
import bpy, sys, os
a = sys.argv[sys.argv.index("--") + 1:]; s = bpy.context.scene; s.view_settings.view_transform = "AgX"; s.view_settings.look = "AgX - Medium High Contrast"; s.view_settings.exposure = float(a[2]) if len(a) > 2 else 0; s.render.image_settings.file_format = "PNG"; i = bpy.data.images.load(os.path.abspath(a[1])); i.save_render(os.path.abspath(a[0]), scene=s); print("DONE", tuple(i.size))
