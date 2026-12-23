import bpy, glob, os
from mathutils import Vector
root = os.path.join(os.path.dirname(bpy.data.filepath) or os.getcwd(), "assets", "ph", "models")
for d in sorted(glob.glob(os.path.join(os.getcwd(), "assets", "ph", "models", "*"))):
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o)
    g = glob.glob(os.path.join(d, "*.gltf"))[0]
    bpy.ops.import_scene.gltf(filepath=g)
    obs = [o for o in bpy.data.objects if o.type == "MESH"]
    mn = Vector((1e9,)*3); mx = Vector((-1e9,)*3)
    tris = 0
    for o in obs:
        for c in o.bound_box:
            w = o.matrix_world @ Vector(c)
            mn = Vector(map(min, mn, w)); mx = Vector(map(max, mx, w))
        tris += sum(len(p.vertices) - 2 for p in o.data.polygons)
    print(f"PROP {os.path.basename(d)}: {len(obs)} meshes {tris} tris size {tuple(round(v,2) for v in (mx-mn))} min {tuple(round(v,2) for v in mn)} names {[o.name for o in obs][:6]}")
