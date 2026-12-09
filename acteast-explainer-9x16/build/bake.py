"""Bake the globe's textures and data. Every source is public domain:
  Natural Earth II relief rasters (naciscdn.org): NE2_50M_SR_W (whole globe), NE2_HR_LC_SR_W_DR (regional close-up)
  Natural Earth vectors (github.com/nvkelso/natural-earth-vector): admin-0 countries in India's point of view
    (ne_10m_admin_0_countries_ind, so India's borders are the official Indian map) and 50m admin-1 (Indian states)
  NOAA IBTrACS storm tracks, last 3 years (ncei.noaa.gov)
Writes assets/img/globe_base.jpg, patch_rgb.jpg, patch_id.png and assets/data/geo.js (window.GEO).
  /root/tts/.venv/bin/python -I build/bake.py
"""
import csv
import json
import os
import zipfile

import numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import gaussian_filter

Image.MAX_IMAGE_PIXELS = None
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = os.path.join(ROOT, "cache", "data")
IMG = os.path.join(ROOT, "assets", "img")
os.makedirs(IMG, exist_ok=True)
os.makedirs(os.path.join(ROOT, "assets", "data"), exist_ok=True)

# the regional patch: 60 px per degree
LON0, LON1, LAT0, LAT1, PPD = 60, 150, -15, 40, 60
PW, PH = (LON1 - LON0) * PPD, (LAT1 - LAT0) * PPD
IDS = {"Brunei": 1, "Cambodia": 2, "Indonesia": 3, "Laos": 4, "Malaysia": 5, "Myanmar": 6, "Philippines": 7,
       "Singapore": 8, "Thailand": 9, "Vietnam": 10, "East Timor": 11, "India": 12, "China": 13}
STATES = {"Andhra Pradesh": 14, "Tamil Nadu": 15, "Odisha": 16, "West Bengal": 17}


def treat(tex, shelf=None):
    """Natural Earth II colours to the board's look: deep navy sea, olive land that keeps its relief."""
    r, g, b = tex[..., 0], tex[..., 1], tex[..., 2]
    lum = .3 * r + .59 * g + .11 * b
    water = np.clip(((b - r) - .06) / .08, 0, 1)[..., None]
    ocean = np.stack([.020 + .10 * lum, .060 + .16 * lum, .130 + .26 * lum], -1)
    if shelf is not None:                                     # a lighter shelf of water hugging every coast
        ocean = ocean + shelf[..., None] * np.array([.020, .075, .105], np.float32)
    land = np.stack([lum * .62 + r * .30, lum * .60 + g * .30, lum * .50 + b * .22], -1) * .82
    land = (land - .5) * 1.18 + .47
    return ocean * water + land * (1 - water), water[..., 0]


def rings(geom):
    polys = [geom["coordinates"]] if geom["type"] == "Polygon" else geom["coordinates"]
    for poly in polys:
        yield poly


def draw_lines(drw, feats, fx, fy, width, fill):
    for f in feats:
        for poly in rings(f["geometry"]):
            for ring in poly:
                pts = [(fx(x), fy(y)) for x, y in ring]
                seg = [pts[0]]
                for (x0, _), p in zip(pts, pts[1:]):
                    if abs(p[0] - x0) > 2000:                  # a ring that crosses the date line
                        if len(seg) > 1:
                            drw.line(seg, fill=fill, width=width)
                        seg = []
                    seg.append(p)
                if len(seg) > 1:
                    drw.line(seg, fill=fill, width=width)


def graticule(drw, fx, fy, w, h, step, width, fill):
    for lon in range(-180, 181, step):
        drw.line([(fx(lon), 0), (fx(lon), h)], fill=fill, width=width)
    for lat in range(-80, 81, step):
        drw.line([(0, fy(lat)), (w, fy(lat))], fill=fill, width=width)


def main():
    countries = json.load(open(os.path.join(D, "ne_countries_ind.geojson")))["features"]
    states = [f for f in json.load(open(os.path.join(D, "ne_states50.geojson")))["features"] if f["properties"].get("admin") == "India"]
    hr = os.path.join(D, "ne2_hr", "NE2_HR_LC_SR_W_DR.tif")
    if not os.path.exists(hr):
        zipfile.ZipFile(os.path.join(D, "ne2_hr.zip")).extract("NE2_HR_LC_SR_W_DR.tif", os.path.join(D, "ne2_hr"))
    src = Image.open(hr)
    sw, sh = src.size
    spd = sw / 360

    # ---------------------------------------------------------------- regional patch (5400 x 3300)
    box = (int((LON0 + 180) * spd), int((90 - LAT1) * spd), int((LON1 + 180) * spd), int((90 - LAT0) * spd))
    tex = np.asarray(src.crop(box).convert("RGB").resize((PW, PH), Image.LANCZOS), np.float32) / 255
    _, water = treat(tex)
    shelf = np.clip(gaussian_filter(1 - water, 26) * 2.2, 0, 1) * water
    rgb, water = treat(tex, shelf)
    S = 2                                                       # lines drawn at 2x and scaled down: smooth edges
    fx, fy = (lambda lon: (lon - LON0) * PPD * S), (lambda lat: (LAT1 - lat) * PPD * S)
    ov = Image.new("L", (PW * S, PH * S), 0)
    drw = ImageDraw.Draw(ov)
    graticule(drw, fx, fy, PW * S, PH * S, 10, 2, 46)
    draw_lines(drw, states, fx, fy, 3, 84)
    draw_lines(drw, countries, fx, fy, 5, 200)
    a = np.asarray(ov.resize((PW, PH), Image.LANCZOS), np.float32)[..., None] / 255
    rgb = rgb * (1 - a * .62) + np.array([.93, .90, .80], np.float32) * a * .62
    Image.fromarray((np.clip(rgb, 0, 1) * 255).astype(np.uint8)).save(os.path.join(IMG, "patch_rgb.jpg"), quality=90)

    ids = Image.new("L", (PW, PH), 0)
    drw = ImageDraw.Draw(ids)
    fx, fy = (lambda lon: (lon - LON0) * PPD), (lambda lat: (LAT1 - lat) * PPD)
    order = sorted(IDS, key=lambda n: {"China": 0, "India": 1}.get(n, 2))
    for name in order:
        for f in countries:
            if f["properties"]["ADMIN"] == name:
                for poly in rings(f["geometry"]):
                    drw.polygon([(fx(x), fy(y)) for x, y in poly[0]], fill=IDS[name] * 8)
    for f in states:
        if f["properties"]["name"] in STATES:
            for poly in rings(f["geometry"]):
                drw.polygon([(fx(x), fy(y)) for x, y in poly[0]], fill=STATES[f["properties"]["name"]] * 8)
    idm = np.asarray(ids).copy()
    idm[(water > .6) & (idm >= 14 * 8)] = 12 * 8                # (kept simple: states stay inside India's coast)
    Image.fromarray(idm).save(os.path.join(IMG, "patch_id.png"), optimize=True)
    idn = idm // 8

    # ---------------------------------------------------------------- whole globe (4096 x 2048)
    GW, GH = 4096, 2048
    base = np.asarray(src.resize((GW, GH), Image.LANCZOS).convert("RGB"), np.float32) / 255
    _, w0 = treat(base)
    sh0 = np.clip(gaussian_filter(1 - w0, 5) * 2.2, 0, 1) * w0
    g_rgb, _ = treat(base, sh0)
    fx2, fy2 = (lambda lon: (lon + 180) / 360 * GW * S), (lambda lat: (90 - lat) / 180 * GH * S)
    ov = Image.new("L", (GW * S, GH * S), 0)
    drw = ImageDraw.Draw(ov)
    graticule(drw, fx2, fy2, GW * S, GH * S, 10, 1, 60)
    draw_lines(drw, countries, fx2, fy2, 2, 190)
    a = np.asarray(ov.resize((GW, GH), Image.LANCZOS), np.float32)[..., None] / 255
    g_rgb = g_rgb * (1 - a * .55) + np.array([.93, .90, .80], np.float32) * a * .55
    Image.fromarray((np.clip(g_rgb, 0, 1) * 255).astype(np.uint8)).save(os.path.join(IMG, "globe_base.jpg"), quality=90)

    # ---------------------------------------------------------------- storm tracks (NOAA IBTrACS)
    def country_at(lat, lon):
        if not (LON0 <= lon < LON1 and LAT0 < lat <= LAT1):
            return 0
        return int(idn[min(PH - 1, int((LAT1 - lat) * PPD)), min(PW - 1, int((lon - LON0) * PPD))])

    tracks = {}
    rd = csv.reader(open(os.path.join(D, "ibtracs_last3.csv")))
    head = next(rd)
    next(rd)
    ci = {k: head.index(k) for k in ("SID", "SEASON", "BASIN", "NAME", "ISO_TIME", "LAT", "LON", "USA_WIND", "WMO_WIND")}
    for row in rd:
        try:
            lat, lon = float(row[ci["LAT"]]), float(row[ci["LON"]])
        except ValueError:
            continue
        wind = row[ci["USA_WIND"]].strip() or row[ci["WMO_WIND"]].strip()
        t = tracks.setdefault(row[ci["SID"]], {"name": row[ci["NAME"]], "season": int(row[ci["SEASON"]]), "basin": row[ci["BASIN"]], "pts": []})
        t["pts"].append((lat, lon % 360, int(wind) if wind.lstrip("-").isdigit() else 0, row[ci["ISO_TIME"]]))
    wp, hits, named_all = [], {7: set(), 10: set(), 12: set()}, {7: set(), 10: set(), 12: set()}
    for sid, t in tracks.items():
        over = {country_at(la, lo) for la, lo, _, _ in t["pts"]}
        over = {12 if c >= 14 else c for c in over}
        named = t["name"] not in ("UNNAMED", "NOT_NAMED", "")
        for c in (7, 10, 12):
            if c in over:
                named_all[c].add(sid)
                if named:
                    hits[c].add(sid)
        near = any(98 <= lo <= 135 and 4 <= la <= 26 for la, lo, _, _ in t["pts"])
        if named and near and (7 in over or 10 in over):
            pts = t["pts"][::2]
            wp.append({"n": t["name"].title(), "y": t["season"], "w": max(p[2] for p in t["pts"]),
                       "p": [[round(la, 2), round(lo, 2)] for la, lo, _, _ in pts if 95 <= lo <= 160]})
    hero = {}
    for key, name, season in (("ap", "MICHAUNG", 2023), ("tn", "FENGAL", 2024), ("od", "DANA", 2024), ("wb", "REMAL", 2024)):
        t = next(t for t in tracks.values() if t["name"] == name and t["season"] == season)
        hero[key] = {"n": name.title(), "y": season, "p": [[round(la, 2), round(lo, 2)] for la, lo, _, _ in t["pts"]],
                     "land": next((i for i, (la, lo, _, _) in enumerate(t["pts"]) if country_at(la, lo) >= 12), len(t["pts"]) - 1)}
    seasons = sorted({t["season"] for t in tracks.values()})
    stats = {"seasons": [seasons[0], seasons[-1]], "wp_drawn": len(wp),
             "named_over": {"philippines": len(hits[7]), "vietnam": len(hits[10]), "india": len(hits[12])},
             "all_over": {"philippines": len(named_all[7]), "vietnam": len(named_all[10]), "india": len(named_all[12])}}
    geo = {"patch": [LON0, LON1, LAT0, LAT1], "wp": wp, "hero": hero, "stats": stats}
    open(os.path.join(ROOT, "assets", "data", "geo.js"), "w").write("window.GEO = " + json.dumps(geo, separators=(",", ":")) + ";\n")
    json.dump(stats, open(os.path.join(ROOT, "plan", "storm_stats.json"), "w"), indent=1)
    print(stats)
    for k, v in hero.items():
        print(k, v["n"], v["y"], len(v["p"]), "landfall idx", v["land"], v["p"][v["land"]])
    print("named storms over the Philippines:", sorted(tracks[s]["name"] + str(tracks[s]["season"]) for s in hits[7]))
    print("named storms over Vietnam:", sorted(tracks[s]["name"] + str(tracks[s]["season"]) for s in hits[10]))
    print("named storms over India:", sorted(tracks[s]["name"] + str(tracks[s]["season"]) for s in hits[12]))


if __name__ == "__main__":
    main()
