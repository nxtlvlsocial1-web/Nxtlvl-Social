"""Render a piece the way its product photo shows it, side by side with the photo. python match.py name photo az el roll sc cx cy (from fit.py)"""
import sys, math, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy; from common import *
name, photo, az, el, roll, sc, cx, cy, out = sys.argv[1], sys.argv[2], *map(float, sys.argv[3:9]), sys.argv[9]
s = reset(768, 512, 24); load(name, gold())
w = s.world.node_tree.nodes["Background"]; w.inputs[0].default_value = (1, 1, 1, 1); w.inputs[1].default_value = .8
az, el = math.radians(az), math.radians(el)  # az: towards +x, el: towards -y, both off the face's normal
d = Vector((math.sin(az) * math.cos(el), -math.sin(el), math.cos(az) * math.cos(el)))
c = cam(d * 12, (0, 0, 0), 50); c.data.type = 'ORTHO'; c.data.ortho_scale = 192 / sc; dist = 12
z = d; up = Vector((0, 1, 0)); x = up.cross(z).normalized(); y = z.cross(x)
from mathutils import Matrix
r_ = math.radians(roll); x, y = x * math.cos(r_) + y * math.sin(r_), y * math.cos(r_) - x * math.sin(r_)
c.rotation_euler = Matrix((x, y, z)).transposed().to_euler(); c.location = d * 12 + x * ((96 - cx) / sc) + y * ((cy - 64) / sc)
def card(u, v, w_, sx, sy, col, em=0):
    """A studio card placed in camera space (right, up, toward camera)."""
    p = x * u + y * v + z * w_; bpy.ops.mesh.primitive_plane_add(size=1, location=p); o = bpy.context.object; o.scale = (sx, sy, 1)
    zz = (-p).normalized(); xx = y.cross(zz).normalized(); o.rotation_euler = Matrix((xx, zz.cross(xx), zz)).transposed().to_euler()
    o.visible_camera = False; m = bpy.data.materials.new("k"); m.use_nodes = True; bs = m.node_tree.nodes["Principled BSDF"]
    bs.inputs["Base Color"].default_value = (*col, 1); bs.inputs["Roughness"].default_value = 1; bs.inputs["Emission Color"].default_value = (*col, 1); bs.inputs["Emission Strength"].default_value = em; o.data.materials.append(m)


card(-4, 0, 1.0, .9, 9, (.01, .008, .006)); card(4.2, -.5, .6, 1.1, 9, (.01, .008, .006)); card(0, -4, .8, 9, .9, (.02, .015, .01))
s.render.film_transparent = True; s.view_settings.view_transform = "Standard"; s.render.filepath = out + "_r.png"; bpy.ops.render.render(write_still=True)
from PIL import Image, ImageChops
r = Image.open(out + "_r.png").convert("RGBA"); W = Image.new("RGBA", r.size, "white"); W.alpha_composite(r); r3 = W.convert("RGB")
p = Image.open(photo).convert("RGB").resize(r.size)
o = Image.new("RGB", (r.width * 3, r.height)); o.paste(p, (0, 0)); o.paste(r3, (r.width, 0)); o.paste(Image.blend(p, r3, .5), (r.width * 2, 0)); o.save(out + ".jpg", quality=90)
