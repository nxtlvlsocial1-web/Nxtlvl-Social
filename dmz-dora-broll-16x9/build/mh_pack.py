#!/usr/bin/env python3
"""Pack MakeHuman figures for the DMZ B-roll.

Reads the MakeHuman base mesh, default skeleton and a handful of proxies (hair, clothes, eyes) that were already
converted to three.js JSON (npm package `makehuman-data`, built from MakeHuman 1.1 data), and writes one compact
binary (`mh.bin`), a manifest (`mh.json`) and the textures into `assets/mh/`.

MakeHuman's bundled assets are released under CC0 1.0 by the MakeHuman project (see assets/mh/CREDITS.md).

Four adult bodies are baked (MakeHuman's own macro targets): am / af = East Asian man / woman, cm / cf = European
man / woman. For each, the skeleton joints are re-derived from the body and every proxy is re-fitted to it.

Usage:  python3 -I build/mh_pack.py <makehuman-data> assets/mh      (the package root, holding public/ and src/)
"""
import json
import os
import sys

import numpy as np
from PIL import Image

PKG, OUT = sys.argv[1], sys.argv[2]
SRC = os.path.join(PKG, "public", "data")
os.makedirs(os.path.join(OUT, "tex"), exist_ok=True)

SKINS = ["young_asian_male", "young_asian_female", "middleage_asian_male", "middleage_asian_female",
         "young_caucasian_male", "young_caucasian_female"]
VARIANTS = {"am": "asian-male-young", "af": "asian-female-young", "cm": "caucasian-male-young", "cf": "caucasian-female-young"}
MALE = {"short01", "short02", "short03", "short04", "suit1", "suit2", "suit3", "suit6", "formal"}
FEMALE = {"bob01", "bob02", "ponytail01", "long01", "fsuit1", "coat"}
PROXIES = {
    "eyes": ("eyes/Low-Poly", "textures/brown_eye.png"),
    "brow1": ("eyebrows/eyebrow001", None),
    "brow2": ("eyebrows/eyebrow006", None),
    "lash": ("eyelashes/Eyelashes01", None),
    "short01": ("hair/short01", None),
    "short02": ("hair/short02", None),
    "short03": ("hair/short03", None),
    "short04": ("hair/short04", None),
    "bob01": ("hair/bob01", None),
    "bob02": ("hair/bob02", None),
    "ponytail01": ("hair/ponytail01", None),
    "long01": ("hair/long01", None),
    "suit1": ("clothes/male_casualsuit01", None),
    "suit2": ("clothes/male_casualsuit02", None),
    "suit3": ("clothes/male_casualsuit03", None),
    "suit5": ("clothes/male_casualsuit05", None),
    "suit6": ("clothes/male_casualsuit06", None),
    "formal": ("clothes/male_elegantsuit01", None),
    "fsuit1": ("clothes/female_casualsuit01", None),
    "coat": ("clothes/Coat", None),
    "shoes1": ("clothes/shoes01", None),
    "shoes3": ("clothes/shoes03", None),
    "shoes5": ("clothes/shoes05", None),
    "shoes6": ("clothes/shoes06", None),
    "buckethat": ("clothes/Fishing_Hat_01", None),
    "rucksack": ("clothes/Rucksack1", None),
}

blob = bytearray()


def put(arr):
    while len(blob) % 4:
        blob.append(0)
    off = len(blob)
    blob.extend(np.ascontiguousarray(arr).tobytes())
    return [off, int(arr.size)]


def parse_faces(f):
    """three.js JSON format 3 face stream -> list of (vertex ids, material, uv ids)."""
    out, i, n = [], 0, len(f)
    while i < n:
        t = f[i]; i += 1
        nv = 4 if t & 1 else 3
        v = f[i:i + nv]; i += nv
        m = 0
        if t & 2: m = f[i]; i += 1
        if t & 4: i += 1
        uv = None
        if t & 8: uv = f[i:i + nv]; i += nv
        if t & 16: i += 1
        if t & 32: i += nv
        if t & 64: i += 1
        if t & 128: i += nv
        out.append((v, m, uv))
    return out


def texture(src, dst, ao=None):
    im = Image.open(src)
    if im.mode in ("RGBA", "LA", "P"):
        im = im.convert("RGBA")
        if np.asarray(im)[..., 3].min() < 250:
            im.save(dst + ".png", optimize=True)
            return os.path.basename(dst) + ".png", True
        im = im.convert("RGB")
    im = im.convert("RGB")
    if ao and os.path.exists(ao):
        a = np.asarray(Image.open(ao).convert("L").resize(im.size), dtype=np.float32) / 255.0
        im = Image.fromarray((np.asarray(im, dtype=np.float32) * (0.35 + 0.65 * a[..., None])).clip(0, 255).astype(np.uint8))
    im.save(dst + ".jpg", quality=90)
    return os.path.basename(dst) + ".jpg", False


def topo(d, keep_material=None):
    """Split a mesh at UV seams once; shapes for each body are filled in later."""
    UV = np.array(d["uvs"][0], dtype=np.float32).reshape(-1, 2)
    k = d["influencesPerVertex"]
    si = np.array(d["skinIndices"], dtype=np.int64).reshape(-1, k)
    sw = np.array(d["skinWeights"], dtype=np.float32).reshape(-1, k)
    if k < 4:
        si = np.pad(si, ((0, 0), (0, 4 - k)))
        sw = np.pad(sw, ((0, 0), (0, 4 - k)))
    sw = sw / np.maximum(sw.sum(1, keepdims=True), 1e-6)
    faces = [f for f in parse_faces(d["faces"]) if keep_material is None or f[1] == keep_material]
    corner, orig, uvo, tris = {}, [], [], []
    for v, _, uv in faces:
        ids = []
        for j, vi in enumerate(v):
            key = (vi, uv[j] if uv else -1)
            if key not in corner:
                corner[key] = len(orig)
                orig.append(vi)
                uvo.append(UV[uv[j]] if uv else (0, 0))
            ids.append(corner[key])
        tris.append((ids[0], ids[1], ids[2]))
        if len(ids) == 4:
            tris.append((ids[0], ids[2], ids[3]))
    orig = np.array(orig)
    assert len(orig) < 65536
    quads = np.array([f[0] for f in faces if len(f[0]) == 4], dtype=np.int64).reshape(-1, 4)
    tri3 = np.array([f[0] for f in faces if len(f[0]) == 3], dtype=np.int64).reshape(-1, 3)
    part = {"v": int(len(orig)), "i": int(len(tris) * 3), "uv": put(np.array(uvo, dtype=np.float32)),
            "si": put(si[orig].astype(np.uint16)), "sw": put(sw[orig].astype(np.float32)), "idx": put(np.array(tris, dtype=np.uint16)), "shape": {}}
    return part, orig, quads, tri3


def shape(V, orig, quads, tri3):
    """Positions and smooth normals (computed on the unsplit topology, so UV seams stay smooth)."""
    N = np.zeros_like(V)
    if len(quads):
        n = np.cross(V[quads[:, 2]] - V[quads[:, 0]], V[quads[:, 3]] - V[quads[:, 1]])
        for c in range(4):
            np.add.at(N, quads[:, c], n)
    if len(tri3):
        n = np.cross(V[tri3[:, 1]] - V[tri3[:, 0]], V[tri3[:, 2]] - V[tri3[:, 0]])
        for c in range(3):
            np.add.at(N, tri3[:, c], n)
    N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9)
    return {"pos": put(V[orig].astype(np.float32)), "nrm": put(N[orig].astype(np.float32))}


base = json.load(open(os.path.join(SRC, "models/human_full_size.json")))
names = [b["name"] for b in base["bones"]]
parents = [b["parent"] for b in base["bones"]]
V0 = np.array(base["vertices"], dtype=np.float64).reshape(-1, 3)
tkeys = sorted(json.load(open(os.path.join(PKG, "src/json/targets/target-list.json")))["targets"].keys())
TG = np.memmap(os.path.join(SRC, "targets/targets.bin"), dtype=np.int16, mode="r").reshape(len(tkeys), -1)
jidx = base["metadata"]["joint_pos_idxs"]

man = {"unit": 0.1, "bones": [{"n": n, "p": p} for n, p in zip(names, parents)], "nBase": int(len(V0)), "parts": {}, "skins": {}, "variants": {}}
body, borig, bq, bt = topo(base, keep_material=0)
body["orig"] = put(borig.astype(np.uint16))
man["parts"]["body"] = body

for s in SKINS:
    j = json.load(open(os.path.join(SRC, "skins", s, s + ".json")))
    man["skins"][s] = texture(os.path.join(SRC, "skins", s, j["mapDiffuse"]), os.path.join(OUT, "tex", "skin_" + s))[0]

prox = {}
for key, (path, tex) in PROXIES.items():
    name = path.split("/")[-1]
    d = json.load(open(os.path.join(SRC, "proxies", path, name + ".json")))
    assert [b["name"] for b in d["bones"]] == names, key
    part, orig, q, t = topo(d)
    m = d["materials"][0]
    root = os.path.join(SRC, "proxies", path)
    ao = os.path.join(root, m["mapAO"]) if m.get("mapAO") else None
    part["d"], part["alpha"] = texture(os.path.join(root, tex or m["mapDiffuse"]), os.path.join(OUT, "tex", key + "_d"), ao)
    if m.get("mapNormal"):
        part["n"] = texture(os.path.join(root, m["mapNormal"]), os.path.join(OUT, "tex", key + "_n"))[0]
    dv = np.array(d["metadata"].get("deleteVerts", []), dtype=bool)
    if dv.any():
        part["del"] = put(np.packbits(dv, bitorder="little"))
    man["parts"][key] = part
    prox[key] = (orig, q, t, np.array(d["ref_vIdxs"]), np.array(d["weights"])[:, :, None], np.array(d["offsets"]))

for vk, target in VARIANTS.items():
    V = V0 + TG[tkeys.index("data/targets/macrodetails/" + target + ".target")].reshape(-1, 3).astype(np.float64) * 1e-3
    # joints: each bone's head / tail sits at the centre of a small helper cube on the body
    absp = []
    for i, n in enumerate(names):
        bone = n[:-8] if n.endswith("____head") else n
        absp.append(V[jidx[bone + ("____head" if n.endswith("____head") else "____tail")]].mean(0))
    absp = np.array(absp)
    origin = absp[0].copy()
    V = V - origin
    absp = absp - origin
    rel = [absp[i] - (absp[p] if p >= 0 else 0) for i, p in enumerate(parents)]
    bodyv = V[borig]
    var = {"pos": [[round(float(x), 5) for x in r] for r in rel], "feetY": float(bodyv[:, 1].min()), "height": float(bodyv[:, 1].max() - bodyv[:, 1].min())}
    body["shape"][vk] = shape(V, borig, bq, bt)
    male = vk.endswith("m")
    for key, (orig, q, t, ref, w, off) in prox.items():
        if (key in MALE and not male) or (key in FEMALE and male):
            continue
        P = (V[ref] * w).sum(1) + off
        man["parts"][key]["shape"][vk] = shape(P, orig, q, t)
    man["variants"][vk] = var
    print(vk, "height", round(var["height"], 2), "feetY", round(var["feetY"], 2))

open(os.path.join(OUT, "mh.bin"), "wb").write(blob)
json.dump(man, open(os.path.join(OUT, "mh.json"), "w"), separators=(",", ":"))
print("parts", len(man["parts"]), "bin", len(blob) // 1024, "KB")
