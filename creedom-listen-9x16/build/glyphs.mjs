// Turns brand-font glyphs into path commands for the three.js layer (extruded 3D text).
// node build/glyphs.mjs  ->  plan/glyphs.json   (needs opentype.js; fonts are OFL)
import fs from "fs";
import path from "path";
import { createRequire } from "module";
const require = createRequire(process.env.OPENTYPE_FROM || import.meta.url);
const opentype = require("opentype.js");
const P = path.resolve(path.dirname(new URL(import.meta.url).pathname), "..");
const fonts = { it: "assets/fonts/instrument-serif-latin-400-italic.woff", rg: "assets/fonts/instrument-serif-latin-400-normal.woff" };
const want = { it: "0146:.LISTEN", rg: "0146:.LISTEN" };
const out = {};
for (const [k, file] of Object.entries(fonts)) {
  const f = opentype.loadSync(path.join(P, file));
  const cap = (f.tables.os2 && f.tables.os2.sCapHeight) || f.unitsPerEm * 0.7;
  out[k] = { cap: cap / f.unitsPerEm, glyphs: {} };
  for (const ch of new Set(want[k])) {
    const g = f.charToGlyph(ch);
    const p = g.getPath(0, 0, 1);            // 1 unit = 1 em, y down
    const bb = p.getBoundingBox();
    out[k].glyphs[ch] = { adv: g.advanceWidth / f.unitsPerEm, bb: [bb.x1, bb.y1, bb.x2, bb.y2].map(v => +v.toFixed(5)),
      cmds: p.commands.map(c => [c.type, ...["x1", "y1", "x2", "y2", "x", "y"].filter(q => q in c).map(q => +c[q].toFixed(5))]) };
  }
}
fs.writeFileSync(path.join(P, "plan/glyphs.json"), JSON.stringify(out));
console.log("glyphs:", Object.entries(out).map(([k, v]) => k + " " + Object.keys(v.glyphs).join("")).join(" | "));
