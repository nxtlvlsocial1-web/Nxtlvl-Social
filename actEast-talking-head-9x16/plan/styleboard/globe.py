"""Style-board backdrop: a dark globe view of South and Southeast Asia from the public-domain Natural Earth II relief
raster (naturalearthdata.com, NE2_50M_SR_W). Orthographic projection, ocean recoloured to deep navy, land kept with its
relief. Also writes the screen positions of the places the board labels. Look-dev only, not a final frame.
/root/tts/.venv/bin/python -I plan/styleboard/globe.py cache/board/ne2/NE2_50M_SR_W/NE2_50M_SR_W.tif plan/styleboard
"""
import json
import os
import sys

import numpy as np
from PIL import Image

Image.MAX_IMAGE_PIXELS = None
W, H, R = 1080, 1920, 990.0
LAT0, LON0 = np.radians(13.0), np.radians(97.0)
PLACES = {"india": (22.5, 79), "delhi": (28.6, 77.2), "phil": (12.5, 122.5), "manila": (14.6, 121.0), "vietnam": (14.5, 108.2),
          "scs": (13.5, 114.5), "bob": (14, 88.5), "malacca": (3.2, 100.3), "china": (30, 108), "indo": (-2, 113.5)}


def fwd(lat, lon):
    la, lo = np.radians(lat), np.radians(lon)
    x = R * np.cos(la) * np.sin(lo - LON0)
    y = R * (np.cos(LAT0) * np.sin(la) - np.sin(LAT0) * np.cos(la) * np.cos(lo - LON0))
    return float(W / 2 + x), float(H / 2 - y)


def main(src, out):
    tex = np.asarray(Image.open(src).convert("RGB"), np.float32) / 255
    th, tw = tex.shape[:2]
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    x, y = (xx - W / 2) / R, (H / 2 - yy) / R
    rho = np.sqrt(x * x + y * y)
    inside = rho < 1
    c = np.arcsin(np.clip(rho, 0, 1))
    lat = np.arcsin(np.clip(np.cos(c) * np.sin(LAT0) + np.where(rho > 0, y * np.sin(c) * np.cos(LAT0) / np.maximum(rho, 1e-9), 0), -1, 1))
    lon = LON0 + np.arctan2(x * np.sin(c), rho * np.cos(LAT0) * np.cos(c) - y * np.sin(LAT0) * np.sin(c))
    u = ((np.degrees(lon) + 180) % 360) / 360 * (tw - 1)
    v = (90 - np.degrees(lat)) / 180 * (th - 1)
    u0, v0 = np.floor(u).astype(int), np.floor(v).astype(int)
    fu, fv = (u - u0)[..., None], (v - v0)[..., None]
    u1, v1 = np.minimum(u0 + 1, tw - 1), np.minimum(v0 + 1, th - 1)
    img = (tex[v0, u0] * (1 - fu) + tex[v0, u1] * fu) * (1 - fv) + (tex[v1, u0] * (1 - fu) + tex[v1, u1] * fu) * fv
    r, g, b = img[..., 0], img[..., 1], img[..., 2]
    lum = .3 * r + .59 * g + .11 * b
    water = np.clip(((b - r) - .06) / .08, 0, 1)[..., None]           # Natural Earth II water is the only blue
    ocean = np.stack([.020 + .10 * lum, .060 + .16 * lum, .130 + .26 * lum], -1)
    land = np.stack([lum * .62 + r * .30, lum * .60 + g * .30, lum * .50 + b * .22], -1) * .82
    land = (land - .5) * 1.18 + .47
    out_img = ocean * water + land * (1 - water)
    limb = np.clip(np.cos(c), 0, 1) ** .55
    out_img *= (.25 + .75 * limb)[..., None]
    glow = np.exp(-np.clip(rho - 1, 0, None) * 26)[..., None] * np.array([.10, .22, .42], np.float32)
    out_img = np.where(inside[..., None], out_img, glow * (rho >= 1)[..., None])
    Image.fromarray((np.clip(out_img, 0, 1) * 255).astype(np.uint8)).save(os.path.join(out, "globe.jpg"), quality=90)
    pos = {k: fwd(*v) for k, v in PLACES.items()}
    a, b_ = np.radians(PLACES["delhi"]), np.radians(PLACES["manila"])
    pa = np.array([np.cos(a[0]) * np.cos(a[1]), np.cos(a[0]) * np.sin(a[1]), np.sin(a[0])])
    pb = np.array([np.cos(b_[0]) * np.cos(b_[1]), np.cos(b_[0]) * np.sin(b_[1]), np.sin(b_[0])])
    arc = []
    for t in np.linspace(0, 1, 40):
        p = pa * (1 - t) + pb * t
        p /= np.linalg.norm(p)
        px, py = fwd(np.degrees(np.arcsin(p[2])), np.degrees(np.arctan2(p[1], p[0])))
        lift = np.sin(np.pi * t) * 70                                   # the flight path lifted off the surface
        arc.append([round(px, 1), round(py - lift, 1)])
    open(os.path.join(out, "globe.js"), "w").write("window.GLOBE = " + json.dumps({"pos": pos, "arc": arc}) + ";\n")
    print(pos)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
