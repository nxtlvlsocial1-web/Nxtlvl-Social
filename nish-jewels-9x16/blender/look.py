"""A piece seen the way its product photo shows it, beside the photo. python look.py fleur|papillon out.jpg [size samples]"""
import sys, os, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from common import *
from mathutils import Matrix
from PIL import Image
P = dict(soleil=dict(photo="soleil-radiance-hoops.jpg", size=(1254, 1254), px=150, c=(383, 762), el=96, parts=dict(soleil_sun="gold", soleil_hoop="gold", soleil_ring="gold", soleil_stones="crystal")),
         astra=dict(photo="the-astra-hoops.jpg", size=(1254, 1254), px=150, c=(342, 638), el=90, parts=dict(astra_gold="gold", astra_stones="crystal")),
         ocean=dict(photo="ocean-muse-studs.jpg", size=(1254, 1254), px=150, c=(330, 600), el=90, parts=dict(ocean_gold="gold", ocean_stones="crystal")),
         conch=dict(photo="gold-conch-shell-ring.jpg", size=(1448, 1086), px=300, c=(794, 498), el=99, parts=dict(conch_gold="gold")),
         papillon=dict(photo="papillon-studs.jpg", size=(1536, 1024), px=150, c=(461, 505), el=90, parts=dict(papillon_gold="gold", papillon_stones="crystal")),
         fleur=dict(photo="fleur-doree-ring.jpg", size=(1254, 1254), px=300, c=(645, 508), el=55, parts=dict(fleur_gold="gold", fleur_field_top="vein", fleur_field_right="vein", fleur_field_bottom="vein", fleur_field_left="vein", fleur_rim_top="gold", fleur_rim_right="gold", fleur_rim_bottom="gold", fleur_rim_left="gold", fleur_stone="crystal")))

WARM = (1.0, .705, .215)  # these pieces are a yellower gold tone than the two sculpted rings


def tent(s, x, y, k=1.0):
    """A product photographer's light tent, fixed to the camera: bright from the upper left, dark flags on the right and below."""
    nd = s.world.node_tree.nodes; L = s.world.node_tree.links; bg = nd["Background"]; bg.inputs[1].default_value = k; tc = nd.new("ShaderNodeTexCoord")
    def lin(vec, stops):
        dp = nd.new("ShaderNodeVectorMath"); dp.operation = "DOT_PRODUCT"; dp.inputs[1].default_value = vec; L.new(tc.outputs["Generated"], dp.inputs[0]); m = nd.new("ShaderNodeMapRange"); m.inputs["From Min"].default_value = -1; L.new(dp.outputs["Value"], m.inputs[0]); r = nd.new("ShaderNodeValToRGB"); L.new(m.outputs[0], r.inputs[0]); e = r.color_ramp.elements
        e[0].position, e[1].position = stops[0][0], stops[-1][0]; e[0].color, e[1].color = ((v, v, v, 1) for v in (stops[0][1], stops[-1][1]))
        for p, v in stops[1:-1]:
            e.new(p).color = (v, v, v, 1)
        return r.outputs[0]
    A = lin(x, [(0, .55), (.12, .8), (.30, 1), (.46, .85), (.62, .55), (.76, .12), (.84, .10), (.90, .7), (1, .8)]); B = lin(y, [(0, .7), (.14, .6), (.24, .22), (.36, .8), (.55, 1), (.8, .9), (1, .6)])
    mu = nd.new("ShaderNodeMixRGB"); mu.blend_type = "MULTIPLY"; mu.inputs[0].default_value = 1; L.new(A, mu.inputs[1]); L.new(B, mu.inputs[2]); L.new(mu.outputs[0], bg.inputs[0])


def mats():
    return dict(gold=gold(.05, WARM), vein=gold(.13, WARM), crystal=crystal())


def main():
    k, out = sys.argv[1:3]; q = P[k]; w = int(sys.argv[3]) if len(sys.argv) > 3 else 700; h = w * q["size"][1] // q["size"][0]; s = reset(w, h, int(sys.argv[4]) if len(sys.argv) > 4 else 32); M = mats()
    for n, m in q["parts"].items():
        load(n, M[m])
    e = math.radians(q["el"]); d = Vector((0, -math.cos(e), math.sin(e))); x = Vector((1, 0, 0)); y = d.cross(x); c = cam(d * 20, (0, 0, 0), 50); c.data.type = "ORTHO"; c.data.ortho_scale = max(q["size"]) / q["px"]
    c.rotation_euler = Matrix((x, y, d)).transposed().to_euler(); c.location = d * 20 + x * ((q["size"][0] / 2 - q["c"][0]) / q["px"]) + y * ((q["c"][1] - q["size"][1] / 2) / q["px"]); tent(s, x, y)
    s.cycles.transmission_bounces = 12; s.cycles.max_bounces = 14; s.render.film_transparent = True; s.view_settings.view_transform = "Standard"; s.render.filepath = out + "_r.png"; bpy.ops.render.render(write_still=True)
    r = Image.open(out + "_r.png").convert("RGBA"); W = Image.new("RGBA", r.size, "white"); W.alpha_composite(r); r = W.convert("RGB"); p = Image.open(os.path.join(HERE, "..", "refs", q["photo"])).convert("RGB").resize(r.size)
    o = Image.new("RGB", (w * 3, h)); o.paste(p, (0, 0)); o.paste(r, (w, 0)); o.paste(Image.blend(p, r, .5), (w * 2, 0)); o.save(out, quality=92)


if __name__ == "__main__":
    main()
