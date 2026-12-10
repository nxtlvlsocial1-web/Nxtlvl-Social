// Hand-drawn animated face: painted on a canvas every frame from plain state values, mapped on a shell over the head front.
// Deterministic: draw(e) is a pure function of e. Params (all optional):
//   eyes : openL, openR (0 shut .. 1 normal .. 1.35 wide), squint 0..1, happy 0..1 (shut eyes arc up instead of down),
//          gazeX, gazeY (-1..1), pupil (scale), sparkle 0..1, lidAng (-1 angry slant .. +1 sad slant; defaults from browAng)
//   brows: browAng (-1 angry V .. +1 worried inner-up), browH (-1 low .. +1 raised), browAsym (-1..1 raises one side)
//   mouth: open 0..1.3, width 0.4..1.7, curve (-1 frown .. +1 smile), asym (-1..1 smirk), teeth (0 none, 1 upper row, 2 gritted), tongue 0..1
//   extra: blush 0..1, sweat 0..1 (+ sweatY 0..1), vein 0..1, tear 0..1 (+ tearY 0..1)
import * as THREE from "../vendor/three/three.module.min.js";

const N = 512, YAW = 1.0, UP = 0.9, DOWN = 0.99; // angular size of the face shell: larger = bigger features on the head
const INK = "#1c1016";
export const FACE_NEUTRAL = { openL: 1, openR: 1, squint: 0, happy: 0, gazeX: 0, gazeY: 0, pupil: 1, sparkle: 0, browAng: 0, browH: 0, browAsym: 0,
  open: 0, width: 1, curve: 0.3, asym: 0, teeth: 0, tongue: 0, blush: 0.5, sweat: 0, sweatY: 0, vein: 0, tear: 0, tearY: 0 };
// old 3D-rig params -> new params (so scenes written for the 3D face keep working)
export function legacyToV2(e) {
  const wide = e.wide ?? 0, sq = e.squeeze ?? 0, b = e.brow ?? 0, op = (c) => (1 - c) * (1 + 0.32 * wide);
  return { openL: op(e.eyeL ?? 0), openR: op(e.eyeR ?? 0), squint: sq, pupil: e.pupil ?? 1, browAng: b < 0 ? b : b * 0.55, browH: b > 0 ? b * 0.8 : b * 0.3,
    open: e.open ?? 0, width: e.w ?? 1, curve: e.smile ?? 0, asym: e.smirk ?? 0, teeth: (e.teeth ?? 0) > 0.5 ? (b < -0.5 ? 2 : 1) : 0, tongue: (e.open ?? 0) > 0.7 ? 0.8 : 0 };
}
export function makeFace(R, o = {}) {
  const c = document.createElement("canvas"); c.width = c.height = N; const g = c.getContext("2d");
  const tex = new THREE.CanvasTexture(c); tex.colorSpace = THREE.SRGBColorSpace; tex.anisotropy = 4;
  const geo = new THREE.SphereGeometry(R * 1.012, 56, 40, Math.PI / 2 - YAW, 2 * YAW, Math.PI / 2 - UP, UP + DOWN);
  const mesh = new THREE.Mesh(geo, new THREE.MeshStandardMaterial({ map: tex, transparent: true, roughness: 0.5, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2 }));
  mesh.renderOrder = 2; mesh.castShadow = false; mesh.receiveShadow = false;
  const iris = o.iris ?? ["#3d2110", "#8a5426", "#d39a45"], browCol = o.brow ?? "#2e1a12", lineCol = o.line ?? "rgba(150,72,46,.6)";
  const CX = N / 2, EY = 224, EXO = 106, RX = 67, RY = 78, MY = 368;
  const cl = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));

  // One eye = ONE closed shape. The white is the path between the upper and the lower lid; iris, pupil and highlights are clipped to it;
  // the lash line is stroked exactly along the upper edge of that same path (outer corner -> inner corner, thinning towards the nose).
  // Closing the eye (half-lidded looks, blinks) lowers the upper edge itself until it lies on the lower lid, so the lid covers the iris
  // and the line never crosses it. Happy-shut eyes raise the lower lid instead (the line arcs up). No other strokes in or between the eyes.
  function eye(side, open, e) {
    const ex = CX + side * EXO, xi = ex - side * RX, xo = ex + side * RX, yi = EY + 8, yo = EY + 2;
    const la = e.lidAng ?? (e.browAng < 0 ? e.browAng * 0.75 : e.browAng * 0.45), sq = e.squint, o = cl(open, 0, 1.35);
    const f = cl(Math.min(o, 1) * (1 - (e.blink ?? 0))), happy = e.happy > 0.5;
    const hU = RY * Math.max(1, o) * (1 - 0.3 * sq), hL = RY * 0.82 * (0.3 + 0.7 * f) * (1 - 0.72 * sq);
    const tI = -la * hU * 0.75, tO = la * hU * 0.45; // la<0 (angry): inner side of the lid drops
    let aI = EY - hU * 1.3 + tI, aO = EY - hU * 1.3 + tO, yB = EY + 6 + hL * 1.3; // control heights: upper inner, upper outer, lower
    if (happy) { const top = EY - RY * 0.5; aI = Math.min(top, top + (aI - top) * f); aO = Math.min(top, top + (aO - top) * f); yB = aI + (yB - aI) * f; if (f < 1) aO = aI + (aO - aI) * f; }
    else { aI = yB + (aI - yB) * f; aO = yB + (aO - yB) * f; }
    const c1x = xi + side * RX * 0.4, c2x = xo - side * RX * 0.35, b1x = xo - side * RX * 0.3, b2x = xi + side * RX * 0.3, yBi = happy ? aI + (yB - aI) * 1 : yB, yBo = happy && f < 1 ? aO + (yB - aO) * 1 : yB;
    const top = (u) => { const v = 1 - u, x = v * v * v * xi + 3 * v * v * u * c1x + 3 * v * u * u * c2x + u * u * u * xo, y = v * v * v * yi + 3 * v * v * u * aI + 3 * v * u * u * aO + u * u * u * yo; return [x, y]; };
    if (f > 0.03) {
      g.save(); g.beginPath(); g.moveTo(xi, yi); g.bezierCurveTo(c1x, aI, c2x, aO, xo, yo); g.bezierCurveTo(b1x, yBo, b2x, yBi, xi, yi); g.closePath(); g.clip();
      const sg = g.createRadialGradient(ex, EY + 6, 8, ex, EY, RX * 1.25); sg.addColorStop(0, "#ffffff"); sg.addColorStop(0.7, "#fbf9fa"); sg.addColorStop(1, "#f1ebec"); g.fillStyle = sg; g.fillRect(ex - RX - 6, EY - RY * 2, RX * 2 + 12, RY * 4);
      const ix = ex + cl(e.gazeX, -1, 1) * 19, iy = EY + 5 - cl(e.gazeY, -1, 1) * 17, ir = 42, pr = 20 * e.pupil;
      const ig = g.createRadialGradient(ix, iy + ir * 0.45, 2, ix, iy, ir); ig.addColorStop(0, iris[2]); ig.addColorStop(0.62, iris[1]); ig.addColorStop(1, iris[0]);
      g.fillStyle = ig; g.beginPath(); g.arc(ix, iy, ir, 0, 7); g.fill(); g.strokeStyle = INK; g.lineWidth = 3.5; g.stroke();
      g.fillStyle = "#0d070a"; g.beginPath(); g.arc(ix, iy, pr, 0, 7); g.fill();
      g.fillStyle = "#fff"; g.beginPath(); g.arc(ix - 14, iy - 15, 11.5 + 3 * e.sparkle, 0, 7); g.fill(); g.beginPath(); g.arc(ix + 14, iy + 14, 5.5 + 3 * e.sparkle, 0, 7); g.fill();
      if (e.sparkle > 0.05) { g.globalAlpha = e.sparkle; g.beginPath(); g.arc(ix + 15, iy - 6, 3.5, 0, 7); g.fill(); g.globalAlpha = Math.max(0, e.sparkle - 0.5) * 2; g.fillStyle = "rgba(150,200,255,.55)"; g.fillRect(ex - RX, EY + hL * 0.45, RX * 2, RY); g.globalAlpha = 1; } // above 0.5 the eyes go watery
      const ty = top(0.5)[1], sh = g.createLinearGradient(0, ty, 0, ty + 26); sh.addColorStop(0, "rgba(40,20,60,.26)"); sh.addColorStop(1, "rgba(40,20,60,0)"); g.fillStyle = sh; g.fillRect(ex - RX - 6, EY - RY * 2, RX * 2 + 12, RY * 4); // soft lid shadow, follows the lid
      g.restore();
      g.strokeStyle = "rgba(150,72,46," + (0.34 * cl(f * 3)).toFixed(3) + ")"; g.lineWidth = 2; g.lineCap = "round"; g.beginPath(); g.moveTo(xo, yo); g.bezierCurveTo(b1x, yBo, b2x, yBi, xi, yi); g.stroke(); // faint lower edge of the white
    }
    // lash line: along the upper edge, 9 px at the outer side thinning to a fine point at the inner corner (a shut eye is one even line)
    g.strokeStyle = INK; g.lineCap = "round"; g.lineJoin = "round"; const SEG = 28, thin = 1.6 + 6.4 * (1 - f);
    for (let k = 0; k < SEG; k++) { const u0 = k / SEG, u1 = (k + 1) / SEG, um = cl(((u0 + u1) / 2 - 0.06) / 0.5), w = thin + (9 - thin) * um * um * (3 - 2 * um), p0 = top(u0), p1 = top(u1);
      g.lineWidth = w; g.beginPath(); g.moveTo(p0[0], p0[1]); g.lineTo(p1[0], p1[1]); g.stroke(); }
    // lash flicks at the outer corner
    const pf = top(0.8), up = happy ? -1 : -1 + 2 * cl(1 - f / 0.3);
    g.lineWidth = 6; g.beginPath(); g.moveTo(xo, yo); g.lineTo(xo + side * 15, yo + up * 11); g.stroke(); g.beginPath(); g.moveTo(pf[0], pf[1]); g.lineTo(pf[0] + side * 16, pf[1] + up * 11); g.stroke();
  }
  function brow(side, e) {
    const ex = CX + side * EXO, a = e.browAng, lift = e.browH + side * e.browAsym * 0.6;
    const by = EY - 110 - lift * 24 + Math.max(0, -a) * 18, L = 70;
    const ix = ex - side * L, iy = by - a * 26, ox = ex + side * L, oy = by + a * 13 + 8, mx = ex + side * 4, my = by - 16 - Math.max(0, a) * 4 + Math.max(0, -a) * 6;
    g.fillStyle = browCol; g.strokeStyle = browCol; g.lineWidth = 5; g.lineJoin = "round";
    g.beginPath(); g.moveTo(ix, iy - 15); g.quadraticCurveTo(mx, my - 13, ox, oy - 2); g.quadraticCurveTo(mx, my + 16, ix, iy + 15); g.closePath(); g.fill(); g.stroke();
  }
  function mouth(e) {
    const w = 60 * e.width, mx = CX + e.asym * 9, cy = MY - e.curve * 16, xL = mx - w, xR = mx + w, yL = cy + e.asym * 9, yR = cy - e.asym * 15, op = e.open;
    g.lineCap = "round"; g.lineJoin = "round";
    if (op < 0.06) { g.strokeStyle = INK; g.lineWidth = 10; g.beginPath(); g.moveTo(xL, yL); g.quadraticCurveTo(mx, MY + e.curve * 36, xR, yR); g.stroke();
      if (Math.abs(e.curve) > 0.35) { g.lineWidth = 5; [[xL, yL, -1], [xR, yR, 1]].forEach(([x, y, s]) => { g.beginPath(); g.moveTo(x - s * 3, y - 8 * Math.sign(e.curve)); g.quadraticCurveTo(x + s * 7, y, x + s * 2, y + 7 * Math.sign(e.curve)); g.stroke(); }); }
      return; }
    const yU = cy - op * 26 + Math.min(0, e.curve) * 10, yD = cy + op * 165 + e.curve * 28;
    const path = () => { g.beginPath(); g.moveTo(xL, yL); g.quadraticCurveTo(mx, yU, xR, yR); g.quadraticCurveTo(mx + e.asym * 10, yD, xL, yL); g.closePath(); };
    const top = (yL + yR) * 0.25 + yU * 0.5, bot = (yL + yR) * 0.25 + yD * 0.5;
    g.save(); path(); g.clip(); g.fillStyle = "#4a1120"; g.fillRect(xL - 10, top - 20, 2 * w + 20, bot - top + 60);
    if (e.tongue > 0.02) { const tg = g.createRadialGradient(mx, bot, 4, mx, bot, w); tg.addColorStop(0, "#ff96a2"); tg.addColorStop(1, "#e85f74"); g.fillStyle = tg; g.beginPath(); g.ellipse(mx, bot + 4, w * 0.72, (bot - top) * 0.5 * e.tongue, 0, 0, 7); g.fill();
      g.strokeStyle = "rgba(150,40,60,.5)"; g.lineWidth = 3; g.beginPath(); g.moveTo(mx, bot - (bot - top) * 0.3 * e.tongue); g.lineTo(mx, bot + 6); g.stroke(); }
    if (e.teeth > 1.4) { g.fillStyle = "#fbf8f4"; g.fillRect(xL - 10, top - 20, 2 * w + 20, bot - top + 60); g.strokeStyle = "#a99aa6"; g.lineWidth = 3.5;
      g.beginPath(); g.moveTo(xL, (top + bot) / 2 + 1); g.lineTo(xR, (top + bot) / 2 + 1); for (let x = mx - w + 9; x < mx + w; x += 19) { g.moveTo(x, top - 10); g.lineTo(x, bot + 10); } g.stroke(); }
    else if (e.teeth > 0.05) { const th = Math.min(26, (bot - top) * 0.42) * Math.min(1, e.teeth); g.fillStyle = "#fbf8f4"; g.beginPath(); g.roundRect(mx - w * 0.82, top - 14, w * 1.64, 16 + th, 9); g.fill(); }
    g.restore(); g.strokeStyle = INK; g.lineWidth = 7; path(); g.stroke();
    g.strokeStyle = lineCol; g.lineWidth = 4; g.beginPath(); g.moveTo(mx - w * 0.35, bot + 13); g.quadraticCurveTo(mx, bot + 19, mx + w * 0.35, bot + 13); g.stroke();
  }
  function drop(x, y, s, col = "#8fd3ff") { g.save(); g.translate(x, y); g.scale(s, s); const dg = g.createLinearGradient(0, -22, 0, 16); dg.addColorStop(0, "#e9f8ff"); dg.addColorStop(1, col); g.fillStyle = dg; g.strokeStyle = "rgba(40,110,180,.7)"; g.lineWidth = 2.5;
    g.beginPath(); g.moveTo(0, -24); g.bezierCurveTo(14, -4, 15, 16, 0, 16); g.bezierCurveTo(-15, 16, -14, -4, 0, -24); g.fill(); g.stroke(); g.fillStyle = "#fff"; g.beginPath(); g.ellipse(-4, 4, 3, 5, 0.3, 0, 7); g.fill(); g.restore(); }

  function draw(p) {
    const e = { ...FACE_NEUTRAL, ...p }; g.clearRect(0, 0, N, N);
    if (e.blush > 0.01) [-1, 1].forEach((s) => { const x = CX + s * 176, y = 318, bg = g.createRadialGradient(x, y, 2, x, y, 50); bg.addColorStop(0, "rgba(255,92,112," + (0.55 * e.blush).toFixed(3) + ")"); bg.addColorStop(1, "rgba(255,92,112,0)"); g.fillStyle = bg; g.fillRect(x - 52, y - 52, 104, 104); });
    g.strokeStyle = lineCol; g.lineWidth = 5; g.lineCap = "round"; g.beginPath(); g.moveTo(CX - 11, 300); g.quadraticCurveTo(CX + 1, 313, CX + 13, 298); g.stroke();
    eye(-1, e.openL, e); eye(1, e.openR, e);
    brow(-1, e); brow(1, e); mouth(e);
    if (e.sweat > 0.02) drop(CX + 196, 130 + e.sweatY * 150, 1.25 * e.sweat);
    if (e.tear > 0.02) drop(CX - EXO - 26, EY + 62 + e.tearY * 130, 1.05 * e.tear);
    if (e.vein > 0.02) { g.save(); g.translate(CX - 172, 128); g.scale(1.25, 1.25); g.scale(e.vein, e.vein); g.strokeStyle = "#e3202b"; g.lineWidth = 9; g.lineCap = "round";
      [[-1, -1], [1, -1], [1, 1], [-1, 1]].forEach(([sx, sy]) => { g.beginPath(); g.moveTo(sx * 7, sy * 26); g.quadraticCurveTo(sx * 8, sy * 8, sx * 26, sy * 7); g.stroke(); }); g.restore(); }
    tex.needsUpdate = true;
  }
  draw({});
  return { mesh, draw, canvas: c };
}

// Named expressions (v2 params). Blend with mixFace(a, b, k); scenes tween the blend weights on the timeline.
export const FACE = {
  neutral:   { curve: 0.25 },
  sleep:     { openL: 0, openR: 0, browH: 0.1, open: 0.22, width: 0.5, curve: 0, blush: 0.7 },
  grimace:   { openL: 0, openR: 0.5, squint: 0.85, browAng: -0.9, browAsym: 0.5, open: 0.5, width: 1.45, curve: -0.5, teeth: 2, gazeX: 0.6, blush: 0.3 },
  smirk:     { openL: 0, openR: 0, happy: 1, browAng: 0.1, browH: 0.5, browAsym: 0.4, curve: 0.9, asym: 1, width: 1.0, blush: 0.8 },
  content:   { openL: 0, openR: 0, happy: 1, browH: 0.3, curve: 0.85, width: 1.05, blush: 0.9 },
  frantic:   { openL: 1.25, openR: 1.25, pupil: 0.8, browAng: -0.45, browH: 0.5, open: 0.8, width: 1.2, curve: -0.15, teeth: 1, tongue: 0.6, sweat: 1, blush: 0.8 },
  exhausted: { openL: 0.38, openR: 0.38, gazeY: -0.5, browAng: 0.8, browH: -0.1, open: 0.5, width: 0.7, curve: -0.6, tongue: 0.7, sweat: 1, sweatY: 0.5, blush: 0.9 },
  hopeful:   { openL: 1.15, openR: 1.15, sparkle: 0.5, gazeY: 0.35, browH: 0.7, open: 0.55, width: 1.15, curve: 1, teeth: 1, tongue: 0.4, blush: 0.8 },
  fear:      { openL: 1.35, openR: 1.35, pupil: 0.5, browAng: 1, browH: 0.9, open: 0.55, width: 0.9, curve: -0.9, teeth: 2, blush: 0, sweat: 0.8 },
  sad:       { openL: 0.62, openR: 0.62, gazeY: -0.7, sparkle: 0.8, browAng: 1, browH: 0.2, curve: -1, width: 0.8, tear: 1, tearY: 0.3, blush: 0.4 },
  furious:   { openL: 0.9, openR: 0.9, squint: 0.35, pupil: 0.75, browAng: -1, browH: -0.4, open: 0.48, width: 1.5, curve: -0.7, teeth: 2, vein: 1, blush: 0 },
  shout:     { openL: 1.0, openR: 1.0, squint: 0.2, pupil: 0.7, browAng: -1, browH: -0.2, open: 1.0, width: 1.25, curve: -0.5, teeth: 1, tongue: 0.9, vein: 1, blush: 0 },
  shocked:   { openL: 1.35, openR: 1.35, pupil: 0.55, browAng: 0.35, browH: 1, open: 1.15, width: 0.8, curve: -0.2, teeth: 1, tongue: 0.6, blush: 0.2 },
  regret:    { openL: 1.1, openR: 1.1, pupil: 0.8, gazeY: 0.5, sparkle: 0.6, browAng: 1, browH: 0.5, open: 0.3, width: 0.7, curve: -0.9, blush: 0.3 },
  hurt:      { openL: 0.85, openR: 0.85, sparkle: 1, gazeY: -0.4, gazeX: -0.3, browAng: 1, browH: 0.4, open: 0.16, width: 0.6, curve: -1, tear: 0.9, blush: 0.6 },
  bored:     { openL: 0.42, openR: 0.42, gazeY: -0.6, lidAng: 0, browAng: 0.15, browH: -0.5, curve: -0.25, width: 0.75, asym: -0.3, blush: 0.3 },
  yawn:      { openL: 0, openR: 0, squint: 0.9, browAng: 0.6, browH: 0.8, open: 1.3, width: 0.95, curve: 0, teeth: 1, tongue: 1, tear: 0.6, blush: 0.6 },
  easy:      { openL: 0.6, openR: 0.6, lidAng: 0, browH: 0.6, browAsym: 0.3, curve: 1, asym: 0.35, width: 1.1, blush: 0.8 },
  blank:     { openL: 0.5, openR: 0.5, gazeY: -0.5, lidAng: 0, browH: -0.3, curve: -0.05, width: 0.55, blush: 0.2 },
};
const KEYS = Object.keys(FACE_NEUTRAL).concat("lidAng");
export function mixFace(a, b, k) { const o = { v2: true }, A = { ...FACE_NEUTRAL, ...a }, B = { ...FACE_NEUTRAL, ...b };
  if (A.lidAng === undefined) A.lidAng = A.browAng < 0 ? A.browAng * 0.75 : A.browAng * 0.45; if (B.lidAng === undefined) B.lidAng = B.browAng < 0 ? B.browAng * 0.75 : B.browAng * 0.45;
  KEYS.forEach((key) => { o[key] = A[key] + (B[key] - A[key]) * k; });
  o.happy = k < 0.5 ? A.happy : B.happy; o.teeth = Math.abs(A.teeth - B.teeth) < 0.01 ? A.teeth : (k < 0.5 ? A.teeth : B.teeth); return o; }

// Deterministic blinks. `when` is a list of blink start times (seconds) chosen per scene so no blink lands on a story beat,
// or a number that seeds a fixed pattern (one blink every 2.6 to 3.6 s). A blink lasts 0.3 s: the lids close over 3 frames,
// stay shut for 2 and open over 3, so no frame is a one-frame state. Returns 0 (open) .. 1 (shut): a pure function of t.
const BLINK = 0.3, sstep = (x) => { x = Math.min(1, Math.max(0, x)); return x * x * (3 - 2 * x); };
export function blinkAmount(t, when = 0) {
  let times = when;
  if (!Array.isArray(when)) { const gaps = [2.9, 3.5, 2.6, 3.3]; times = []; let tb = 0.75 + ((when * 0.37) % 1.1); for (let i = 0; i < 12; i++) { times.push(tb); tb += gaps[(i + when) % 4]; } }
  for (const tb of times) { const k = (t - tb) / BLINK; if (k > 0 && k < 1) return k < 0.36 ? sstep(k / 0.36) : k < 0.62 ? 1 : 1 - sstep((k - 0.62) / 0.38); }
  return 0;
}
// Apply a blink to an expression (only when the eyes are open enough to blink).
export function withBlink(e, t, when = 0) { e.blink = blinkAmount(t, when); return e; }
