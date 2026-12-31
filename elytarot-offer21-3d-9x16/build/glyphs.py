"""Exports flattened glyph outlines (Baloo 2 ExtraBold) for the strings the 3D layer extrudes: ₹199, ₹21, ?.
Output build/out/glyphs.json: {string: {"w": width, "h": cap height, "glyphs": [{"x": offset, "contours": [[[x, y], ...], ...]}]}}
in em units (1.0 = font size), y up.   python3 build/glyphs.py"""
import json, os
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont
from fontTools.pens.basePen import BasePen

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STRINGS = ["₹199", "₹21", "?"]


class Flat(BasePen):
    def __init__(self, gs, steps=8):
        super().__init__(gs); self.c, self.cur, self.steps = [], None, steps
    def _moveTo(self, p): self.cur = [p]; self.c.append(self.cur)
    def _lineTo(self, p): self.cur.append(p)
    def _qCurveToOne(self, p1, p2):
        p0 = self.cur[-1]
        for i in range(1, self.steps + 1):
            t = i / self.steps
            self.cur.append(((1-t)**2*p0[0] + 2*(1-t)*t*p1[0] + t*t*p2[0], (1-t)**2*p0[1] + 2*(1-t)*t*p1[1] + t*t*p2[1]))
    def _curveToOne(self, p1, p2, p3):
        p0 = self.cur[-1]
        for i in range(1, self.steps + 1):
            t = i / self.steps; u = 1 - t
            self.cur.append((u**3*p0[0] + 3*u*u*t*p1[0] + 3*u*t*t*p2[0] + t**3*p3[0], u**3*p0[1] + 3*u*u*t*p1[1] + 3*u*t*t*p2[1] + t**3*p3[1]))
    def _closePath(self): pass


f = instantiateVariableFont(TTFont(os.path.join(ROOT, "assets/fonts/Baloo2.ttf")), {"wght": 800})
upm, cmap, gs, hmtx = f["head"].unitsPerEm, f.getBestCmap(), f.getGlyphSet(), f["hmtx"]
cap = f["OS/2"].sCapHeight / upm if getattr(f["OS/2"], "sCapHeight", 0) else 0.7
out = {}
for s in STRINGS:
    x, glyphs = 0.0, []
    for ch in s:
        g = cmap[ord(ch)]
        pen = Flat(gs); gs[g].draw(pen)
        conts = [[[round(px / upm, 4), round(py / upm, 4)] for px, py in c] for c in pen.c if len(c) > 2]
        glyphs.append({"x": round(x, 4), "contours": conts})
        x += hmtx[g][0] / upm
    out[s] = {"w": round(x, 4), "h": round(cap, 4), "glyphs": glyphs}
os.makedirs(os.path.join(ROOT, "build/out"), exist_ok=True)
json.dump(out, open(os.path.join(ROOT, "build/out/glyphs.json"), "w"), separators=(",", ":"))
print({k: (v["w"], len(v["glyphs"]), sum(len(g["contours"]) for g in v["glyphs"])) for k, v in out.items()}, "cap", cap)
