"""v3: bake the 3D tabletop map's outlines. Natural Earth admin-0 in India's point of view (ne_countries_ind, so
India's borders are the official Indian map) and the four east-coast states from admin-1, simplified (Douglas-Peucker)
and projected to map units (1 unit = 1 degree of latitude). Writes world3d/assets/data/map3d.js (window.MAP3D).
  python3 build/bake_map3d.py
"""
import json
import math
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = os.path.join(ROOT, "cache", "data")
OUT = os.path.join(ROOT, "world3d", "assets", "data")
os.makedirs(OUT, exist_ok=True)

LON0, LAT0, KX = 105.0, 12.0, math.cos(math.radians(14))    # map origin and the east-west scale
BOX = (52, 158, -18, 50)                                    # lon0, lon1, lat0, lat1: what the map holds
ASEAN = ["BRN", "KHM", "IDN", "LAO", "MYS", "MMR", "PHL", "SGP", "THA", "VNM", "TLS"]
KEEP = ASEAN + ["IND", "CHN", "PAK", "NPL", "BTN", "BGD", "LKA", "TWN", "MNG", "PNG", "AUS", "JPN", "KOR", "PRK", "AFG", "IRN",
                "TJK", "KGZ", "KAZ", "UZB", "TKM", "OMN", "MDV", "SLB"]
STATES = {"Andhra Pradesh": "AP", "Tamil Nadu": "TN", "Odisha": "OD", "West Bengal": "WB"}
# capitals (lat, lon) for the flag poles
CAP = {"BRN": (4.89, 114.94), "KHM": (11.56, 104.92), "IDN": (-6.2, 106.85), "LAO": (17.97, 102.6), "MYS": (3.14, 101.69),
       "MMR": (19.76, 96.08), "PHL": (14.6, 120.98), "SGP": (1.35, 103.82), "THA": (13.75, 100.5), "VNM": (21.03, 105.85),
       "TLS": (-8.56, 125.57), "IND": (28.61, 77.21), "CHN": (39.9, 116.4)}


def proj(lon, lat):
    return round((lon - LON0) * KX, 3), round(lat - LAT0, 3)


def dp(pts, tol):
    if len(pts) < 4:
        return pts
    keep, stack = [0, len(pts) - 1], [(0, len(pts) - 1)]
    while stack:
        a, b = stack.pop()
        ax, ay = pts[a]
        bx, by = pts[b]
        dx, dy = bx - ax, by - ay
        L = math.hypot(dx, dy) or 1e-9
        best, bi = -1, -1
        for i in range(a + 1, b):
            px, py = pts[i]
            d = abs(dy * px - dx * py + bx * ay - by * ax) / L if L > 1e-9 else math.hypot(px - ax, py - ay)
            if d > best:
                best, bi = d, i
        if best > tol:
            keep.append(bi)
            stack += [(a, bi), (bi, b)]
    return [pts[i] for i in sorted(set(keep))]


def area(r):
    return .5 * sum(r[i][0] * r[(i + 1) % len(r)][1] - r[(i + 1) % len(r)][0] * r[i][1] for i in range(len(r)))


def polys(geom):
    return geom["coordinates"] if geom["type"] == "MultiPolygon" else [geom["coordinates"]]


def bake(geom, tol, min_area, keep_largest=True):
    out = []
    ps = polys(geom)
    big = max(range(len(ps)), key=lambda i: abs(area(ps[i][0])))
    for k, poly in enumerate(ps):
        lons = [p[0] for p in poly[0]]
        lats = [p[1] for p in poly[0]]
        if max(lons) < BOX[0] or min(lons) > BOX[1] or max(lats) < BOX[2] or min(lats) > BOX[3]:
            continue
        if abs(area(poly[0])) < min_area and not (keep_largest and k == big):
            continue
        rings = []
        for j, ring in enumerate(poly):
            r = dp([tuple(p[:2]) for p in ring[:-1]], tol)
            if len(r) < 3 or (j and abs(area(r)) < min_area * 2):
                continue
            rings.append([v for p in r for v in proj(*p)])
        if rings:
            out.append(rings)
    return out


countries = json.load(open(os.path.join(D, "ne_countries_ind.geojson")))["features"]
M = {"C": {}, "S": {}, "cap": {k: proj(lo, la) for k, (la, lo) in CAP.items()}, "origin": [LON0, LAT0, KX]}
for f in countries:
    a3 = f["properties"].get("ADM0_A3")
    if a3 not in KEEP or a3 in M["C"]:
        continue
    small = a3 in ("SGP", "BRN", "MDV", "TLS")
    M["C"][a3] = bake(f["geometry"], .035 if small else .07, .004 if small else .06)
states = json.load(open(os.path.join(D, "ne_states50.geojson")))["features"]
for f in states:
    n = f["properties"].get("name")
    if f["properties"].get("admin") == "India" and n in STATES:
        M["S"][STATES[n]] = bake(f["geometry"], .04, .05)
s = json.dumps(M, separators=(",", ":"))
open(os.path.join(OUT, "map3d.js"), "w").write("window.MAP3D = " + s + ";\n")
print("countries:", {k: sum(len(r) // 2 for p in v for r in p) for k, v in M["C"].items()})
print("states:", list(M["S"]), f"{len(s) / 1e3:.0f} kB")
