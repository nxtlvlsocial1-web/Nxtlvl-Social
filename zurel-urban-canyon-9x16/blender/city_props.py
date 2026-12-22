"""Street-level realism for "Urban canyon": shopfront architecture (mullions, transoms, fascias, lit canopies) and CC0
Poly Haven props (assets/ph/models, fetched by assets/ph/fetch_models.py) placed as collection instances along the
avenue: street trees in grated pits, hydrants, bins, utility cabinets, planters, manholes, wall AC units, security
lights.

    city_props.build(coll, globals())       # from urban.py, after build_city and city_dressing
"""
import glob
import math
import os
from types import SimpleNamespace

import bpy
from mathutils import Vector

SKIP_WORDS = ("aged", "rust", "_lod1", "_lod2", "_lod3")


def load_prop(U, pid):
    """Import one model into its own (unlinked) collection, centred on x/y with its base at z = 0."""
    name = "P_" + pid
    if name in bpy.data.collections:
        return bpy.data.collections[name]
    files = glob.glob(os.path.join(U.PH, "models", pid, "*.gltf"))
    if not files:
        return None
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=files[0])
    new = [o for o in bpy.data.objects if o not in before]
    keep = []
    for o in new:
        if o.type == "MESH" and not any(w in o.name.lower() for w in SKIP_WORDS):
            mw = o.matrix_world.copy()
            o.parent = None
            o.matrix_world = mw
            keep.append(o)
    for o in new:
        if o not in keep:
            bpy.data.objects.remove(o)
    if not keep:
        return None
    pc = bpy.data.collections.new(name)
    lo, hi = Vector((1e9,) * 3), Vector((-1e9,) * 3)
    for o in keep:
        for c in o.users_collection:
            c.objects.unlink(o)
        pc.objects.link(o)
        for b in o.bound_box:
            w = o.matrix_world @ Vector(b)
            lo = Vector(map(min, lo, w))
            hi = Vector(map(max, hi, w))
    pc.instance_offset = ((lo.x + hi.x) / 2, (lo.y + hi.y) / 2, lo.z)
    pc["size"] = tuple(hi - lo)
    return pc


def inst(coll, pc, loc, rz=0.0, s=1.0):
    e = bpy.data.objects.new(pc.name + "_i", None)
    e.instance_type = "COLLECTION"
    e.instance_collection = pc
    e.location = loc
    e.rotation_euler = (0, 0, rz)
    e.scale = (s, s, s)
    coll.objects.link(e)
    return e


def near_crossing(U, y, margin):
    d = abs((y + U.PITCH / 2) % U.PITCH - U.PITCH / 2)
    return d < U.ST + U.ST_WALK + margin


def shopfronts(U, coll):
    """Real geometry on every ground-floor shop along the avenue."""
    frame = U.simple("ShopFrame", (0.03, 0.032, 0.035, 1), 0.35, metal=0.9, nscale=40.0)
    fascia = U.simple("Fascia", (0.018, 0.019, 0.021, 1), 0.4, metal=0.7, nscale=20.0)
    led = U.emit("CanopyLED", (1.0, 0.82, 0.62, 1), 18.0)
    soffit = U.emit("Soffit", (1.0, 0.86, 0.7, 1), 2.2)
    kick = U.simple("Kick", (0.09, 0.09, 0.095, 1), 0.6, nscale=30.0, nbump=0.2)
    acc = U.Acc([frame, fascia, led, soffit, kick])
    rng = U.rng
    for (side, xf, y0, y1, hp) in U.STORES:
        o = -side          # the shop faces -side in x
        def bx(d0, d1, ya, yb, za, zb, mat, top=None):
            xa, xb = sorted((xf + o * d0, xf + o * d1))
            acc.box(xa, xb, ya, yb, za, zb, mat, top or mat, 0.5, bottom=True)
        # mullions and transom
        n = max(2, int((y1 - y0) / float(rng.choice([2.4, 3.0, 3.6]))))
        for k in range(n + 1):
            y = y0 + 0.2 + k * (y1 - y0 - 0.4) / n
            bx(0.0, 0.1, y - 0.06, y + 0.06, 0.15, 4.2, "ShopFrame")
        bx(0.0, 0.08, y0 + 0.1, y1 - 0.1, 3.25, 3.36, "ShopFrame")
        bx(0.0, 0.06, y0 + 0.1, y1 - 0.1, 0.15, 0.48, "Kick")
        # fascia band over the glass
        bx(0.0, 0.28, y0, y1, 4.2, 5.35, "Fascia")
        bx(0.28, 0.3, y0 + 0.2, y1 - 0.2, 4.18, 4.24, "CanopyLED")
        # a lit canopy on about half of them
        if rng.random() < 0.55:
            dep = float(rng.uniform(1.2, 2.0))
            ya, yb = y0 + float(rng.uniform(0.5, 3)), y1 - float(rng.uniform(0.5, 3))
            if yb - ya > 3:
                bx(0.0, dep, ya, yb, 3.82, 3.98, "Fascia")
                bx(dep - 0.04, dep, ya, yb, 3.78, 3.83, "CanopyLED")
                bx(0.3, dep - 0.2, ya + 0.3, yb - 0.3, 3.80, 3.82, "Soffit")
    acc.build("Shopfronts", coll)


def build(coll, G):
    U = SimpleNamespace(**G)
    rng = U.rng
    shopfronts(U, coll)
    P = {k: load_prop(U, k) for k in ("tree_small_02", "fire_hydrant", "metal_trash_can", "utility_box_01",
                                       "utility_box_02", "exterior_aircon_unit", "water_manhole_cover",
                                       "planter_box_01", "potted_plant_02", "trashbag", "security_light")}
    grate = U.simple("TreeGrate", (0.02, 0.02, 0.021, 1), 0.45, metal=0.85, nscale=90.0, nbump=0.5)
    soil = U.simple("Soil", (0.03, 0.022, 0.016, 1), 0.9, nscale=40.0, nbump=0.8)
    pits = U.Acc([grate, soil])
    y0, y1 = U.NEAR_Y[0] - 60, U.NEAR_Y[1] + 120
    n = 0
    for s in (-1, 1):
        x_curb = s * (U.AVE + 1.35)
        # street trees between the streetlights, in grated pits
        for y in [float(v) for v in __import__("numpy").arange(y0 + 16, y1, 32.0)]:
            if near_crossing(U, y, 4) or P["tree_small_02"] is None or os.environ.get("UC_NOTREES"):
                continue
            yy = y + float(rng.uniform(-1.5, 1.5))
            pits.box(x_curb - 0.75, x_curb + 0.75, yy - 0.75, yy + 0.75, 0.15, 0.162, "TreeGrate", "TreeGrate", 0.5)
            pits.box(x_curb - 0.32, x_curb + 0.32, yy - 0.32, yy + 0.32, 0.162, 0.17, "Soil", "Soil", 0.5)
            inst(coll, P["tree_small_02"], (x_curb, yy, 0.16), float(rng.uniform(0, 6.28)), float(rng.uniform(1.25, 1.6)))
            n += 1
        # hydrants
        for y in [float(v) for v in __import__("numpy").arange(y0 + 7, y1, 77.0)]:
            if P["fire_hydrant"] and not near_crossing(U, y, 2):
                inst(coll, P["fire_hydrant"], (s * (U.AVE + 0.75), y, 0.15), float(rng.uniform(0, 6.28)), 0.9)
                n += 1
        # each crossing: bins, a utility cabinet, bags
        for gy in U.GY:
            if not (y0 < gy < y1):
                continue
            for dy in (-1, 1):
                yc = gy + dy * (U.ST + U.ST_WALK + 2.2)
                if P["metal_trash_can"] and rng.random() < 0.8:
                    inst(coll, P["metal_trash_can"], (s * (U.AVE + 1.0), yc, 0.15), (math.pi / 2) * s, 1.0)
                    if P["trashbag"] and rng.random() < 0.5:
                        inst(coll, P["trashbag"], (s * (U.AVE + 1.1), yc + 0.9, 0.15), float(rng.uniform(0, 6.28)), 1.0)
                    n += 1
                ub = P["utility_box_02"] if rng.random() < 0.5 else P["utility_box_01"]
                if ub and rng.random() < 0.7:
                    inst(coll, ub, (s * (U.AVE + U.AVE_WALK - 0.45), yc + dy * 3.0, 0.15), -s * math.pi / 2, 1.0)
                    n += 1
    # planters and plants at shop entrances, security lights on fascias, wall AC units on podium facades
    for (side, xf, ya, yb, hp) in U.STORES:
        o = -side
        for _ in range(int(rng.integers(0, 3))):
            y = float(rng.uniform(ya + 1, max(ya + 1 + 0.01, yb - 1)))
            pid = "potted_plant_02" if rng.random() < 0.6 else "planter_box_01"
            if P[pid]:
                inst(coll, P[pid], (xf + o * 0.6, y, 0.15), float(rng.uniform(0, 6.28)), float(rng.uniform(1.0, 1.4)))
                n += 1
        if P["security_light"] and rng.random() < 0.4:
            inst(coll, P["security_light"], (xf + o * 0.35, ya + 1.0, 5.6), -side * math.pi / 2, 1.0)
        if P["exterior_aircon_unit"] and hp > 9:
            for _ in range(int(rng.integers(1, 5))):
                z = float(rng.uniform(6.2, max(6.3, hp - 1.2)))
                y = float(rng.uniform(ya + 1.2, max(ya + 1.2 + 0.01, yb - 1.2)))
                inst(coll, P["exterior_aircon_unit"], (xf + o * 0.2, y, z), -side * math.pi / 2, 1.0)
                n += 1
    # manholes in the avenue
    if P["water_manhole_cover"]:
        for y in [float(v) for v in __import__("numpy").arange(y0, y1, 41.0)]:
            lane = int(rng.choice([-2, -1, 1, 2]))
            inst(coll, P["water_manhole_cover"], (lane * 3.33 - math.copysign(1.66, lane), y + float(rng.uniform(-6, 6)),
                                                  -0.062), float(rng.uniform(0, 6.28)), 1.15)
    pits.build("TreePits", coll)
    print(f"props: {n} placed, {len(U.STORES)} shopfronts")
