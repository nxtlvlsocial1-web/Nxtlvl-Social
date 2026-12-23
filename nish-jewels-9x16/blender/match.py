"""Render a piece the way its product photo shows it, side by side with the photo. python match.py name photo az el roll sc cx cy (from fit.py)"""
import sys, math, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy; from common import *
import json
name, photo, js, out = sys.argv[1:5]; J = json.load(open(js)); s = reset(1024, 683, 40); load(name, gold(.05))
az, el, roll, sc, cx, cy, c0 = J["az"], J["el"], J["roll"], J.get("sc", 286.4) / 8, J.get("cx", 692) / 8, J.get("cy", 427.2) / 8, J.get("c", (0, 0))
nd = s.world.node_tree.nodes; bg = nd["Background"]; bg.inputs[1].default_value = 1
az, el = math.radians(az), math.radians(el); d = Vector((math.sin(az) * math.cos(el), -math.sin(el), math.cos(az) * math.cos(el)))
c = cam(d * 12, (0, 0, 0), 50); c.data.type = "ORTHO"; c.data.ortho_scale = 192 / sc
z = d; up = Vector((0, 1, 0)); x = up.cross(z).normalized(); y = z.cross(x)
from mathutils import Matrix
r_ = math.radians(roll); x, y = x * math.cos(r_) + y * math.sin(r_), y * math.cos(r_) - x * math.sin(r_)
c.rotation_euler = Matrix((x, y, z)).transposed().to_euler(); c.location = d * 12 + x * ((96 - cx) / sc) + y * ((cy - 64) / sc) - Vector((c0[0], c0[1], 0))
# a product photographer's light tent: bright from upper left, falling off to brown on the right and below, thin black flags
L = s.world.node_tree.links; tc = nd.new("ShaderNodeTexCoord"); tot = None
def lin(vec, stops):
    """A colour ramp along one direction, in camera space."""
    dp = nd.new("ShaderNodeVectorMath"); dp.operation = "DOT_PRODUCT"; dp.inputs[1].default_value = vec; L.new(tc.outputs["Generated"], dp.inputs[0])
    m = nd.new("ShaderNodeMapRange"); m.inputs["From Min"].default_value = -1; L.new(dp.outputs["Value"], m.inputs[0]); r = nd.new("ShaderNodeValToRGB"); L.new(m.outputs[0], r.inputs[0]); e = r.color_ramp.elements
    e[0].position, e[1].position = stops[0][0], stops[-1][0]; e[0].color, e[1].color = ((v, v, v, 1) for v in (stops[0][1], stops[-1][1]))
    for p, v in stops[1:-1]:
        e.new(p).color = (v, v, v, 1)
    return r.outputs[0]
A = lin(x, [(0, .55), (.12, .8), (.30, 1), (.46, .85), (.62, .55), (.76, .12), (.84, .10), (.90, .7), (1, .8)])
B = lin(y, [(0, .7), (.14, .6), (.24, .22), (.36, .8), (.55, 1), (.8, .9), (1, .6)])
mu = nd.new("ShaderNodeMixRGB"); mu.blend_type = "MULTIPLY"; mu.inputs[0].default_value = 1; L.new(A, mu.inputs[1]); L.new(B, mu.inputs[2]); L.new(mu.outputs[0], bg.inputs[0])
s.render.film_transparent = True; s.view_settings.view_transform = "Standard"; s.render.filepath = out + "_r.png"; bpy.ops.render.render(write_still=True)
from PIL import Image, ImageChops
r = Image.open(out + "_r.png").convert("RGBA"); W = Image.new("RGBA", r.size, "white"); W.alpha_composite(r); r3 = W.convert("RGB")
p = Image.open(photo).convert("RGB").resize(r.size)
o = Image.new("RGB", (r.width * 3, r.height)); o.paste(p, (0, 0)); o.paste(r3, (r.width, 0)); o.paste(Image.blend(p, r3, .5), (r.width * 2, 0)); o.save(out + ".jpg", quality=90)
