"""Download CC0 Poly Haven models (glTF, 1k textures) used to dress the streets -> assets/ph/models/<id>/"""
import json
import os
import urllib.request

IDS = ["fire_hydrant", "metal_trash_can", "utility_box_01", "utility_box_02", "exterior_aircon_unit",
       "water_manhole_cover", "modular_street_seating", "planter_box_01", "potted_plant_02", "trashbag",
       "tree_small_02", "concrete_road_barrier", "security_light", "modular_airduct_rectangular_01"]
HERE = os.path.dirname(os.path.abspath(__file__))
op = urllib.request.build_opener()
op.addheaders = [("User-Agent", "nxtlvl-asset-fetch/1.0")]
urllib.request.install_opener(op)
for i in IDS:
    d = os.path.join(HERE, "models", i)
    os.makedirs(d, exist_ok=True)
    f = json.load(urllib.request.urlopen(f"https://api.polyhaven.com/files/{i}"))
    g = f["gltf"]["1k"]["gltf"]
    urllib.request.urlretrieve(g["url"], os.path.join(d, os.path.basename(g["url"])))
    for rel, inc in g.get("include", {}).items():
        p = os.path.join(d, rel)
        os.makedirs(os.path.dirname(p), exist_ok=True)
        if not os.path.exists(p):
            urllib.request.urlretrieve(inc["url"], p)
    print(i, "ok", len(g.get("include", {})), "files")
