// Shared 3D kit for the "six enemies" scenes. One world, three looks:
//   A = stylized animated-film (glossy physical materials, procedural textures)
//   B = cel-shaded toon (3-step MeshToonMaterial + inverted-hull ink outlines)
//   C = low-poly faceted (flatShading, low segment counts)
//   AC = the chosen blend: C world (faceted room and props) + A characters (glossy skin, smooth face rig)
// Everything here is deterministic: no clocks, seeded randomness only.
import * as THREE from "../vendor/three/three.module.min.js";
import { makeFace, legacyToV2 } from "./face2d.js";
export { THREE };
export const RED = 0xe3202b;

export function mulberry32(a) {
  return () => { a |= 0; a = (a + 0x6d2b79f5) | 0; let t = Math.imul(a ^ (a >>> 15), 1 | a); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
}
export function canvasTex(w, h, draw, srgb = true) {
  const c = document.createElement("canvas"); c.width = w; c.height = h; draw(c.getContext("2d"), w, h);
  const t = new THREE.CanvasTexture(c); if (srgb) t.colorSpace = THREE.SRGBColorSpace; t.wrapS = t.wrapT = THREE.RepeatWrapping; return t;
}
export const glowTexture = () => canvasTex(128, 128, (g) => {
  const gr = g.createRadialGradient(64, 64, 0, 64, 64, 64); gr.addColorStop(0, "rgba(255,255,255,1)"); gr.addColorStop(0.3, "rgba(255,255,255,.45)"); gr.addColorStop(1, "rgba(255,255,255,0)");
  g.fillStyle = gr; g.fillRect(0, 0, 128, 128); });

function rboxGeo(w, h, d, r) {
  r = Math.min(r, w / 2 - 0.002, h / 2 - 0.002, d / 2 - 0.002);
  const b = r * 0.6, sw = w - 2 * b, sh = h - 2 * b, c = Math.min(r, sw / 2 - 0.001, sh / 2 - 0.001);
  const s = new THREE.Shape(), x = -sw / 2, y = -sh / 2;
  s.moveTo(x + c, y); s.lineTo(x + sw - c, y); s.quadraticCurveTo(x + sw, y, x + sw, y + c);
  s.lineTo(x + sw, y + sh - c); s.quadraticCurveTo(x + sw, y + sh, x + sw - c, y + sh);
  s.lineTo(x + c, y + sh); s.quadraticCurveTo(x, y + sh, x, y + sh - c);
  s.lineTo(x, y + c); s.quadraticCurveTo(x, y, x + c, y);
  const g = new THREE.ExtrudeGeometry(s, { depth: d - 2 * b, bevelEnabled: true, bevelSize: b, bevelThickness: b, bevelSegments: 5, curveSegments: 8 });
  g.center(); return g;
}

export function makeKit(style) {
  const ac = style === "AC", film = style === "A", toon = style === "B", low = style === "C" || ac;
  const F = film || ac, LP = low && !ac; // F: film-quality character, LP: low-poly character
  const seg = (hi, lo) => (low ? lo : hi);
  const rnd = mulberry32(977);
  let grad = null;
  if (toon) { grad = new THREE.DataTexture(new Uint8Array([105, 105, 105, 255, 185, 185, 185, 255, 255, 255, 255, 255]), 3, 1, THREE.RGBAFormat);
    grad.minFilter = grad.magFilter = THREE.NearestFilter; grad.needsUpdate = true; }

  // ---- materials ----
  function mat(color, o = {}) { return matFor(film, color, o); }
  const cmat = (color, o = {}) => matFor(F, color, o); // character materials
  function matFor(phys, color, o) {
    if (phys) return new THREE.MeshPhysicalMaterial({ color, roughness: o.rough ?? 0.5, metalness: o.metal ?? 0, clearcoat: o.coat ?? 0.2, clearcoatRoughness: 0.45,
      sheen: o.sheen ?? 0, sheenRoughness: 0.5, sheenColor: new THREE.Color(o.sheenColor ?? 0xffffff), map: o.map ?? null, bumpMap: o.bump ?? null, bumpScale: o.bumpScale ?? 1,
      emissive: new THREE.Color(o.emissive ?? 0x000000), emissiveIntensity: o.emissiveIntensity ?? 1 });
    if (toon) return new THREE.MeshToonMaterial({ color, gradientMap: grad, emissive: new THREE.Color(o.emissive ?? 0x000000), emissiveIntensity: o.emissiveIntensity ?? 1 });
    return new THREE.MeshStandardMaterial({ color, roughness: o.rough ?? 0.7, metalness: o.metal ?? 0.05, flatShading: true, emissive: new THREE.Color(o.emissive ?? 0x000000), emissiveIntensity: o.emissiveIntensity ?? 1 });
  }
  const basic = (color, o = {}) => new THREE.MeshBasicMaterial({ color, toneMapped: false, ...o });
  const skinMat = (color) => F ? cmat(color, { rough: 0.42, coat: 0.12, sheen: 0.7, sheenColor: 0xff8f70, emissive: 0x7a2a14, emissiveIntensity: 0.22 }) : mat(color);
  const outlines = {};
  function outlineMat(th) {
    if (!outlines[th]) { const m = new THREE.MeshBasicMaterial({ color: 0x150c1a, side: THREE.BackSide, toneMapped: false });
      m.onBeforeCompile = (sh) => { sh.vertexShader = sh.vertexShader.replace("#include <begin_vertex>", "vec3 transformed = position + normalize(normal) * " + th.toFixed(4) + ";"); };
      m.customProgramCacheKey = () => "ink" + th; outlines[th] = m; }
    return outlines[th];
  }
  // ---- procedural textures (film look only) ----
  const tex = {};
  if (film) {
    tex.wood = canvasTex(256, 256, (g) => { g.fillStyle = "#ffffff"; g.fillRect(0, 0, 256, 256);
      for (let i = 0; i < 90; i++) { g.strokeStyle = "rgba(90,45,15," + (0.05 + rnd() * 0.16).toFixed(3) + ")"; g.lineWidth = 0.6 + rnd() * 2.2; const y = rnd() * 256, a = rnd() * 8; g.beginPath(); g.moveTo(0, y);
        g.bezierCurveTo(80, y + a, 170, y - a, 256, y); g.stroke(); } }); tex.wood.repeat.set(1.2, 1.2);
    tex.cloth = canvasTex(256, 256, (g) => { g.fillStyle = "#808080"; g.fillRect(0, 0, 256, 256);
      for (let i = 0; i < 60; i++) { const x = rnd() * 256, y = rnd() * 256, r = 14 + rnd() * 40, gr = g.createRadialGradient(x, y, 0, x, y, r), v = rnd() > 0.5 ? 255 : 0;
        gr.addColorStop(0, "rgba(" + v + "," + v + "," + v + ",.22)"); gr.addColorStop(1, "rgba(" + v + "," + v + "," + v + ",0)"); g.fillStyle = gr; g.fillRect(x - r, y - r, 2 * r, 2 * r); } }, false);
    tex.quilt = canvasTex(128, 128, (g) => { g.fillStyle = "#b0b0b0"; g.fillRect(0, 0, 128, 128); g.strokeStyle = "#303030"; g.lineWidth = 5; g.strokeRect(0, 0, 128, 128);
      const gr = g.createRadialGradient(64, 64, 4, 64, 64, 70); gr.addColorStop(0, "rgba(255,255,255,.6)"); gr.addColorStop(1, "rgba(255,255,255,0)"); g.fillStyle = gr; g.fillRect(0, 0, 128, 128); }, false); tex.quilt.repeat.set(3, 3);
  }
  // ---- geometry (segment counts follow the look) ----
  const makeGeo = (low, seg) => ({
    sphere: (r) => (low ? new THREE.IcosahedronGeometry(r, 1) : new THREE.SphereGeometry(r, 48, 32)),
    cap: (r, theta) => new THREE.SphereGeometry(r, seg(28, 8), seg(12, 4), 0, Math.PI * 2, 0, theta),
    capsule: (r, len) => new THREE.CapsuleGeometry(r, len, seg(12, 2), seg(28, 7)),
    cyl: (rt, rb, h, open = false) => new THREE.CylinderGeometry(rt, rb, h, seg(44, 8), 1, open),
    cone: (r, h) => new THREE.ConeGeometry(r, h, seg(28, 6)),
    torus: (R, t, arc = Math.PI * 2) => new THREE.TorusGeometry(R, t, seg(12, 4), seg(44, 10), arc),
    box: (w, h, d, r = 0.06) => (low ? new THREE.BoxGeometry(w, h, d) : rboxGeo(w, h, d, r)),
    disc: (r) => new THREE.CircleGeometry(r, seg(36, 8)),
  });
  const cg = ac ? makeGeo(false, (hi) => Math.max(hi, 12)) : makeGeo(low, seg), cseg = ac ? (hi) => hi : seg;
  // AC sets: boxes stay crisp, but every round shape is built with 48+ segments and shaded smooth, so no circle shows a polygon edge
  const rnd48 = makeGeo(false, (hi) => Math.max(hi, hi <= 12 ? 16 : 48)), smoothOf = new Map();
  const geo = ac ? Object.fromEntries(Object.keys(rnd48).map((k) => [k, k === "box" ? (w, h, d) => new THREE.BoxGeometry(w, h, d) : (...a) => { const g = rnd48[k](...a); g.userData.round = true; return g; }])) : cg;
  // add(): mesh + shadows + (toon) ink outline child
  function add(parent, g, m, x = 0, y = 0, z = 0, o = {}) {
    if (g.userData.round && m.flatShading) { let s = smoothOf.get(m); if (!s) { s = m.clone(); s.flatShading = false; smoothOf.set(m, s); } m = s; }
    const mesh = new THREE.Mesh(g, m); mesh.position.set(x, y, z);
    mesh.castShadow = o.shadow ?? true; mesh.receiveShadow = o.receive ?? true; parent.add(mesh);
    if (toon && (o.outline ?? true)) mesh.add(new THREE.Mesh(g, outlineMat(o.ink ?? 0.018)));
    return mesh;
  }
  const onFace = (obj, R, yaw, pitch, depth = 1) => { obj.position.set(R * depth * Math.sin(yaw) * Math.cos(pitch), R * depth * Math.sin(pitch), R * depth * Math.cos(yaw) * Math.cos(pitch));
    obj.rotation.order = "YXZ"; obj.rotation.set(-pitch, yaw, 0); return obj; };

  // ---- clothing (film characters): painted torso texture + small 3D details (collar, buttons, tie, hood, cuffs, soles) ----
  const hexCss = (c) => "#" + new THREE.Color(c).getHexString();
  const tint = (c, k) => { const col = new THREE.Color(c); return k < 0 ? col.multiplyScalar(1 + k) : col.lerp(new THREE.Color(0xffffff), k); };
  let weave = null;
  const weaveTex = () => weave || (weave = canvasTex(128, 128, (g) => { const r = mulberry32(5); g.fillStyle = "#808080"; g.fillRect(0, 0, 128, 128);
    for (let y = 0; y < 128; y += 8) for (let x = 0; x < 128; x += 8) { const v = 112 + Math.floor(r() * 32); g.fillStyle = "rgb(" + v + "," + v + "," + v + ")"; g.fillRect(x, y, 8, 8); } }, false));
  function clothMat(color, o = {}) { const b = weaveTex().clone(); b.needsUpdate = true; b.repeat.set(o.rep ?? 5, o.rep ?? 5);
    return new THREE.MeshPhysicalMaterial({ color: o.map ? 0xffffff : color, map: o.map ?? null, roughness: o.rough ?? 0.82, metalness: 0, clearcoat: 0, sheen: 1, sheenRoughness: 0.45,
      sheenColor: tint(o.sheen ?? color, 0.35), bumpMap: b, bumpScale: o.bump ?? 0.5, side: o.side ?? THREE.FrontSide }); }
  // 64 px repeating swatch: base colour + pattern { type: "stripes" | "hstripes" | "dots" | "stars" | "check", color, color2 }
  function swatch(base, p) { const c = document.createElement("canvas"); c.width = c.height = 64; const g = c.getContext("2d"); g.fillStyle = hexCss(base); g.fillRect(0, 0, 64, 64);
    if (p) { g.fillStyle = g.strokeStyle = hexCss(p.color);
      if (p.type === "stripes") { g.fillRect(4, 0, 9, 64); g.fillRect(36, 0, 9, 64); }
      else if (p.type === "hstripes") { g.fillRect(0, 6, 64, 12); g.fillRect(0, 38, 64, 12); }
      else if (p.type === "dots") { [[16, 16], [48, 48]].forEach(([x, y]) => { g.beginPath(); g.arc(x, y, 8, 0, 7); g.fill(); }); }
      else if (p.type === "stars") { const star = (x, y, r) => { g.beginPath(); for (let i = 0; i < 10; i++) { const a = (i / 10) * 6.2832 - 1.5708, q = i % 2 ? r * 0.45 : r; g[i ? "lineTo" : "moveTo"](x + Math.cos(a) * q, y + Math.sin(a) * q * 1.2); } g.closePath(); g.fill(); };
        star(16, 18, 10); g.fillStyle = hexCss(p.color2 ?? p.color); g.beginPath(); g.arc(48, 48, 9, 0, 7); g.fill(); g.fillStyle = hexCss(base); g.beginPath(); g.arc(52, 45, 8, 0, 7); g.fill(); }
      else if (p.type === "check") { g.globalAlpha = 0.55; g.fillRect(0, 0, 14, 64); g.fillRect(32, 0, 14, 64); g.fillRect(0, 0, 64, 14); g.fillRect(0, 32, 64, 14); g.globalAlpha = 1; g.fillStyle = hexCss(p.color2 ?? 0xffffff); g.fillRect(22, 0, 3, 64); g.fillRect(0, 22, 64, 3); } }
    return c; }
  // torso profile (capsule r 0.25, height 1.0, y -0.5 .. 0.5) as a lathe: u = 0.5 is the front (+Z), v runs bottom to top by arc length
  const BR = 0.25, ARC = Math.PI * BR + 0.5, vOf = (Y) => (Y < -0.25 ? BR * Math.acos(Math.min(1, (-0.25 - Y) / BR)) : Y <= 0.25 ? Math.PI * BR / 2 + Y + 0.25 : Math.PI * BR / 2 + 0.5 + BR * Math.asin(Math.min(1, (Y - 0.25) / BR))) / ARC;
  function torsoGeo() { const pts = []; for (let i = 0; i <= 44; i++) { const s = (i / 44) * ARC, q = Math.PI * BR / 2;
      if (s < q) { const a = s / BR; pts.push(new THREE.Vector2(Math.max(0.0005, BR * Math.sin(a)), -0.25 - BR * Math.cos(a))); }
      else if (s <= q + 0.5) pts.push(new THREE.Vector2(BR, -0.25 + s - q)); else { const a = (s - q - 0.5) / BR; pts.push(new THREE.Vector2(Math.max(0.0005, BR * Math.cos(a)), 0.25 + BR * Math.sin(a))); } }
    return new THREE.LatheGeometry(pts, 48, Math.PI, Math.PI * 2); }
  function torsoTex(of) { const N = 512, yc = (Y) => (1 - vOf(Y)) * N, X = (x) => N / 2 + x * (N / (2 * Math.PI * BR)); // x: arc distance from the front centre (world units)
    return canvasTex(N, N, (g) => { const top = hexCss(of.top), dark = "#" + tint(of.top, -0.28).getHexString(), lite = "#" + tint(of.top, 0.22).getHexString();
      g.fillStyle = g.createPattern(swatch(of.top, of.pattern), "repeat"); g.fillRect(0, 0, N, N);
      if (of.band) { g.fillStyle = hexCss(of.band); [[0.2, 0.06], [0.1, 0.03]].forEach(([y, h]) => g.fillRect(0, yc(y), N, yc(y - h) - yc(y))); } // chest bands
      if (of.vneck) { g.fillStyle = hexCss(of.vneck); g.beginPath(); g.moveTo(X(-0.17), yc(0.5)); g.lineTo(X(0.17), yc(0.5)); g.lineTo(X(0.16), yc(0.44)); g.lineTo(X(0), yc(0.2)); g.lineTo(X(-0.16), yc(0.44)); g.closePath(); g.fill();
        g.strokeStyle = dark; g.lineWidth = 7; g.beginPath(); g.moveTo(X(0.16), yc(0.44)); g.lineTo(X(0), yc(0.2)); g.lineTo(X(-0.16), yc(0.44)); g.stroke(); }
      if (of.placket) { g.fillStyle = hexCss(of.placket === true ? tint(of.top, 0.18).getHex() : of.placket); g.fillRect(X(-0.028), 0, X(0.028) - X(-0.028), yc(of.placketTo ?? -0.5));
        g.strokeStyle = dark; g.lineWidth = 2.5; [-0.028, 0.028].forEach((x) => { g.beginPath(); g.moveTo(X(x), 0); g.lineTo(X(x), yc(of.placketTo ?? -0.5)); g.stroke(); }); }
      if (of.pocket) { const x0 = X(0.07), x1 = X(0.19), y0 = yc(0.22), y1 = yc(0.08); g.fillStyle = lite; g.beginPath(); g.roundRect(x0, y0, x1 - x0, y1 - y0, [2, 2, 12, 12]); g.fill(); g.strokeStyle = dark; g.lineWidth = 3; g.stroke();
        g.fillStyle = hexCss(of.pocket === true ? tint(of.top, -0.2).getHex() : of.pocket); g.fillRect(x0, y0, x1 - x0, 7); }
      if (of.pouch) { g.fillStyle = dark; g.beginPath(); g.moveTo(X(-0.15), yc(0.0)); g.lineTo(X(0.15), yc(0.0)); g.lineTo(X(0.23), yc(-0.2)); g.lineTo(X(-0.23), yc(-0.2)); g.closePath(); g.fill(); }
      if (of.logo) { g.fillStyle = hexCss(of.logo); const cx = X(0), cy = yc(0.12); g.beginPath(); for (let i = 0; i < 10; i++) { const a = (i / 10) * 6.2832 - 1.5708, q = i % 2 ? 0.045 : 0.1; g[i ? "lineTo" : "moveTo"](cx + Math.cos(a) * q * 326, cy + Math.sin(a) * q * 398); } g.closePath(); g.fill(); }
      const hem = of.hem ?? -0.22; // below the hem: trousers (a long kurta or hoodie sets its own hem)
      if (hem > -0.5) { g.fillStyle = g.createPattern(swatch(of.pants, of.pantsPattern), "repeat"); g.fillRect(0, yc(hem), N, N - yc(hem));
        if (of.belt) { g.fillStyle = hexCss(of.belt); g.fillRect(0, yc(hem + 0.045), N, yc(hem) - yc(hem + 0.045)); g.fillStyle = "#f5c84a"; g.fillRect(X(-0.035), yc(hem + 0.055), X(0.035) - X(-0.035), yc(hem - 0.01) - yc(hem + 0.055)); }
        else { g.fillStyle = dark; g.fillRect(0, yc(hem) - 6, N, 8); } }
      const sh = g.createLinearGradient(0, yc(0.3), 0, N); sh.addColorStop(0, "rgba(20,10,50,0)"); sh.addColorStop(1, "rgba(20,10,50,.28)"); g.fillStyle = sh; g.fillRect(0, 0, N, N);
    }); }
  // Outfits: one per scene so the hero changes clothes; the palette stays vivid against the navy sets.
  const OUTFITS = {
    pyjama:  { top: 0xffc247, pattern: { type: "stars", color: 0xffffff, color2: 0x3b6cff }, placket: 0xffffff, buttons: 0xffffff, pocket: RED, collar: RED, wings: 0xffc247, cuff: RED, pants: 0xffc247, pantsPattern: { type: "stars", color: 0xffffff, color2: 0x3b6cff }, hem: -0.24, shoe: 0xffffff, sole: 0xe9e4f0 },
    office:  { top: 0x19c2c9, pattern: { type: "stripes", color: 0x7fe6ea }, placket: true, buttons: 0xffffff, pocket: true, collar: 0xffffff, wings: 0xffffff, tie: RED, sleeves: "rolled", cuff: 0xffffff, pants: 0xf0a63a, belt: 0x5a3320, shoe: 0x7a4426, sole: 0xfff3dc },
    hoodie:  { top: 0xff7a1a, pouch: true, hood: true, strings: 0xffffff, collar: 0xd95a00, cuff: 0xd95a00, hemRing: 0xd95a00, hem: -0.3, pants: 0x3f7df0, shoe: 0xffffff, sole: RED },
    polo:    { top: 0xffd21f, pattern: { type: "hstripes", color: 0x2f55d4 }, placket: 0xffffff, placketTo: 0.2, buttons: 0x2f55d4, collar: 0xffffff, wings: 0xffffff, sleeves: "short", cuff: 0x2f55d4, pants: 0x18a57d, belt: 0x23264a, shoe: 0xffffff, sole: 0x2f55d4 },
    kurta:   { top: 0xff4f93, pattern: { type: "dots", color: 0xffa9cb }, placket: 0xffd45e, placketTo: 0.02, buttons: 0xffd45e, collar: 0xffd45e, cuff: 0xffd45e, skirt: true, hem: -0.5, pants: 0xfff6e6, shoe: 0xffd45e, sole: 0x8a4b22 },
    tee:     { top: 0x8fe04a, band: 0xffffff, collar: 0xffffff, sleeves: "short", cuff: 0xffffff, hemRing: 0x6cc22e, hem: -0.28, pants: 0xb9a6ff, pantsStyle: "shorts", sock: 0xffffff, shoe: 0xff6a3d, sole: 0xffffff },
    vest:    { top: 0x8a4dff, pattern: { type: "check", color: 0x6a2fe0, color2: 0xffd45e }, vneck: 0xffffff, collar: 0xffffff, wings: 0xffffff, tie: RED, sleeveColor: 0xffffff, cuff: 0xe9e4f0, hemRing: 0x6a2fe0, hem: -0.26, pants: 0xf2b33a, shoe: 0x7a4426, sole: 0xfff3dc },
  };

  // ---- the recurring character: capsule body, big head with a face rig, two arm pivots. Stands along +Y, faces +Z. ----
  function makeArm(sleeveMat, handMat, len = 0.55, of = null, skin = null) {
    const pivot = new THREE.Group();
    if (of) add(pivot, cg.sphere(0.112), sleeveMat, 0, 0, 0); // rounded shoulder: the sleeve carries on over it and into the torso
    if (of && of.sleeves === "short") { add(pivot, cg.capsule(0.068, len - 0.16), skin, 0, len / 2 - 0.02, 0); add(pivot, cg.capsule(0.086, 0.1), sleeveMat, 0, 0.07, 0);
      add(pivot, cg.cyl(0.09, 0.09, 0.035), clothMat(of.cuff ?? of.top), 0, 0.185, 0); }
    else if (of && of.sleeves === "rolled") { add(pivot, cg.capsule(0.068, len - 0.16), skin, 0, len / 2 - 0.02, 0); add(pivot, cg.capsule(0.084, 0.2), sleeveMat, 0, 0.12, 0);
      add(pivot, cg.cyl(0.092, 0.092, 0.07), clothMat(of.cuff ?? of.top), 0, 0.29, 0); }
    else { add(pivot, cg.capsule(0.075, len - 0.16), sleeveMat, 0, len / 2 - 0.02, 0); if (of) add(pivot, cg.cyl(0.084, 0.084, 0.055), clothMat(of.cuff ?? tint(of.top, -0.25).getHex()), 0, len - 0.115, 0); }
    const hand = add(pivot, cg.sphere(0.1), handMat, 0, len, 0);
    return { pivot, hand, len };
  }
  function makeCharacter(o = {}) {
    // hair (film characters) is a matcap: it carries its own soft shading and takes no scene light, so the red rim never stains it
    const hairCap = (c) => new THREE.MeshMatcapMaterial({ matcap: canvasTex(256, 256, (g) => { g.fillStyle = hexCss(tint(c, -0.55)); g.fillRect(0, 0, 256, 256);
      const gr = g.createRadialGradient(104, 84, 6, 128, 128, 128); gr.addColorStop(0, hexCss(tint(c, 0.13))); gr.addColorStop(0.35, hexCss(c)); gr.addColorStop(1, hexCss(tint(c, -0.55))); g.fillStyle = gr; g.beginPath(); g.arc(128, 128, 128, 0, 7); g.fill(); }) });
    const R = o.R ?? 0.34, skin = skinMat(o.skin ?? 0xf2b48c), hairM = F ? hairCap(o.hair ?? 0x33201a) : cmat(o.hair ?? 0x3b2418, { rough: 0.35, coat: 0.5 });
    const of = F && o.outfit ? (typeof o.outfit === "string" ? OUTFITS[o.outfit] : o.outfit) : null;
    const pj = of ? clothMat(of.sleeveColor ?? of.top, { map: (() => { if (!of.pattern || of.sleeveColor) return null; const t = new THREE.CanvasTexture(swatch(of.top, of.pattern)); t.colorSpace = THREE.SRGBColorSpace; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(2, 2); return t; })(), sheen: of.sleeveColor ?? of.top })
      : cmat(o.pj ?? 0xf6e7c8, { rough: 0.8, sheen: 0.6 });
    const dark = basic(0x1a0f14), white = F ? cmat(0xffffff, { rough: 0.15, coat: 1 }) : basic(0xffffff);
    const group = new THREE.Group();
    if (of) {
      add(group, torsoGeo(), clothMat(of.top, { map: torsoTex(of), sheen: of.top }), 0, 0, 0);
      add(group, cg.torus(0.185, 0.036), clothMat(of.collar ?? of.top), 0, 0.475, 0).rotation.x = Math.PI / 2; // neckband
      if (of.wings) [-1, 1].forEach((s) => { const w = add(group, cg.sphere(0.1), clothMat(of.wings), s * 0.105, 0.425, 0.185); w.scale.set(1, 0.42, 0.55); w.rotation.set(0.75, 0, -s * 0.5); });
      if (of.buttons) (of.placketTo > 0 ? [0.33, 0.24] : [0.31, 0.17, 0.03, -0.11]).forEach((y) => { const z = y > 0.25 ? Math.sqrt(BR * BR - (y - 0.25) ** 2) : BR; add(group, cg.sphere(0.022), cmat(of.buttons, { rough: 0.3, coat: 0.8 }), of.tie ? 0.0 : 0, y, z + 0.004, { shadow: false }).visible = !of.tie; });
      if (of.tie) { const tm = clothMat(of.tie, { rough: 0.55 }); add(group, cg.box(0.075, 0.07, 0.04, 0.015), tm, 0, 0.385, 0.225).rotation.x = -0.45;
        const blade = add(group, new THREE.CylinderGeometry(0.03, 0.062, 0.32, 4, 1), tm, 0, 0.2, 0.262); blade.rotation.y = Math.PI / 4; blade.scale.set(1, 1, 0.3); blade.rotation.order = "YXZ";
        const tip = add(group, new THREE.ConeGeometry(0.062, 0.07, 4), tm, 0, 0.005, 0.262); tip.rotation.set(Math.PI, Math.PI / 4, 0); tip.scale.set(1, 1, 0.3); }
      if (of.hood) { const h = add(group, cg.sphere(0.2), clothMat(of.collar ?? of.top), 0, 0.455, -0.17); h.scale.set(1.12, 0.5, 0.8); } // the hood lies low behind the neck, narrower than the head
      if (of.strings) [-1, 1].forEach((s) => { add(group, cg.capsule(0.02, 0.12), cmat(of.strings, { rough: 0.6 }), s * 0.075, 0.3, 0.25, { shadow: false }); add(group, cg.sphere(0.028), cmat(of.strings, { rough: 0.6 }), s * 0.075, 0.21, 0.256, { shadow: false }); }); // chunky cords: hairline details strobe when the body moves
      if (of.hemRing) add(group, cg.torus(BR + 0.004, 0.026), clothMat(of.hemRing), 0, (of.hem ?? -0.22) + 0.02, 0).rotation.x = Math.PI / 2;
      if (of.skirt) add(group, new THREE.CylinderGeometry(BR + 0.004, 0.33, 0.44, 40, 1, true), clothMat(of.top, { map: (() => { const t = new THREE.CanvasTexture(swatch(of.top, of.pattern)); t.colorSpace = THREE.SRGBColorSpace; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(8, 2.4); return t; })(), side: THREE.DoubleSide }), 0, -0.42, 0);
    } else {
      add(group, cg.capsule(0.25, 0.5), pj, 0, 0, 0);
      add(group, cg.torus(0.2, 0.05), cmat(RED), 0, 0.47, 0).rotation.x = Math.PI / 2; // collar
    }
    const NECK = of ? 0.15 : 0; // dressed characters get a short neck: the head sits clear of the collar
    const head = new THREE.Group(); head.position.set(0, 0.5 + R * 0.6 + NECK, 0); group.add(head);
    if (of) add(group, cg.cyl(0.095, 0.105, 0.26), skin, 0, 0.53, 0);
    add(head, cg.sphere(R), skin, 0, 0, 0, { ink: 0.02 });
    [-1, 1].forEach((s) => add(head, cg.sphere(R * 0.2), skin, s * R * 0.97, -R * 0.02, 0).scale.set(0.5, 1, 0.8));
    // hair: tilted cap + fringe tufts
    const hair = new THREE.Group(); hair.rotation.x = -0.8; head.add(hair);
    // Film hair is ONE mesh: a shell that hugs the skull, with a symmetric hairline drawn as a smooth curve (high over the forehead,
    // down to the ears, low at the nape) and a soft swept-up quiff built into the same surface. Nothing is stacked on top.
    const hairGeo = () => { const NA = 96, NP = 28, pos = [], idx = [], qd = new THREE.Vector3(0, Math.cos(0.5), Math.sin(0.5));
      for (let a = 0; a <= NA; a++) { const phi = Math.PI + (a / NA) * Math.PI * 2, L = 0.8 + 1.2 * Math.pow(0.5 - 0.5 * Math.cos(phi), 1.15); // seam at the back
        for (let p = 0; p <= NP; p++) { const th = (L * p) / NP, d = new THREE.Vector3(Math.sin(th) * Math.sin(phi), Math.cos(th), Math.sin(th) * Math.cos(phi));
          const edge = Math.min(1, (L - th) / 0.4), lift = edge * edge * (3 - 2 * edge), q = Math.exp(-Math.pow(d.angleTo(qd), 2) / 0.2);
          const r = R * (1.018 + 0.07 * lift + 0.085 * q * lift); pos.push(d.x * r, d.y * r, d.z * r); } }
      for (let a = 0; a < NA; a++) for (let p = 0; p < NP; p++) { const i0 = a * (NP + 1) + p, i1 = i0 + NP + 1; idx.push(i0, i0 + 1, i1 + 1, i0, i1 + 1, i1); }
      const g = new THREE.BufferGeometry(); g.setAttribute("position", new THREE.Float32BufferAttribute(pos, 3)); g.setIndex(idx); g.computeVertexNormals(); return g; };
    if (F) { hair.rotation.x = 0; add(hair, hairGeo(), hairM, 0, 0, 0); }
    else add(hair, cg.cap(R * 1.07, 1.58), hairM, 0, 0, 0, { ink: 0.02 });
    if (F) { /* no tufts */ }
    else [[-0.5, 0.2], [0, 0.26], [0.5, 0.2], [0.26, 0.3], [-0.26, 0.3]].forEach(([yaw, len], i) => {
      const tuft = toon || LP ? add(head, cg.cone(R * 0.24, R * (0.55 + len)), hairM) : add(head, cg.sphere(R * 0.3), hairM);
      onFace(tuft, R, yaw, 1.02 - (i > 2 ? 0.16 : 0), 0.96); if (toon || LP) tuft.rotation.x += Math.PI * 0.55; else tuft.scale.set(1, 0.55, 0.8); });
    // face: AC/A characters use the hand-drawn canvas face (face2d.js); pass { face3d: true } for the old 3D rig
    let setFace, face2d = null;
    if (F && !o.face3d) {
      face2d = makeFace(R, { iris: o.irisPaint, brow: o.browPaint }); head.add(face2d.mesh); face2d.mesh.name = "face";
      add(head, cg.sphere(R * 0.075), skin, 0, -R * 0.17, R * 0.975, { outline: false, shadow: false });
      setFace = (e) => face2d.draw(e.v2 ? e : legacyToV2(e)); // { v2: true, ...face2d params } or the old 3D-rig params
    } else {
      // face
      const E = o.eye ?? (toon ? 0.33 : F ? 0.28 : 0.27), irisCol = o.iris ?? (toon ? 0x7a3cff : 0x6b3f22);
      const eyes = [-1, 1].map((s) => {
        const g = onFace(new THREE.Group(), R, s * (toon ? 0.43 : 0.4), 0.1, toon ? 0.83 : 0.86); head.add(g);
        const re = R * E;
        add(g, cg.sphere(re), white, 0, 0, 0, { outline: false, shadow: false });
        const iris = add(g, cg.cap(re * 1.015, toon ? 0.8 : 0.68).rotateX(Math.PI / 2), F ? cmat(irisCol, { rough: 0.2, coat: 1 }) : basic(irisCol), 0, 0, 0, { outline: false, shadow: false });
        const pupil = add(g, cg.cap(re * 1.03, toon ? 0.42 : 0.36).rotateX(Math.PI / 2), dark, 0, 0, 0, { outline: false, shadow: false });
        add(g, new THREE.SphereGeometry(re * 0.15, 10, 8), basic(0xffffff), re * 0.3, re * 0.34, re * 0.92, { outline: false, shadow: false });
        if (toon) add(g, new THREE.SphereGeometry(re * 0.08, 10, 8), basic(0xffffff), -re * 0.26, -re * 0.24, re * 0.97, { outline: false, shadow: false });
        const lid = new THREE.Group(); g.add(lid);
        add(lid, cg.cap(re * 1.1, Math.PI / 2), skin, 0, 0, 0, { outline: false, shadow: false });
        add(lid, cg.torus(re * 1.1, re * (toon ? 0.11 : 0.065)).rotateX(Math.PI / 2), dark, 0, 0, 0, { outline: false, shadow: false });
        return { g, lid, iris, pupil };
      });
      const brows = [-1, 1].map((s) => { const p = onFace(new THREE.Group(), R, s * 0.4, 0.6, 1.03); head.add(p);
        const b = add(p, LP ? new THREE.BoxGeometry(R * 0.4, R * 0.085, R * 0.06) : cg.capsule(R * 0.04, R * 0.32).rotateZ(Math.PI / 2), toon || LP ? dark : hairM, 0, 0, 0, { outline: false, shadow: false }); return { p, b, s }; });
      add(head, cg.sphere(R * (toon ? 0.055 : 0.1)), F ? skinMat(0xe89e78) : skin, 0, 0, 0, { outline: false }).position.copy(onFace(new THREE.Object3D(), R, 0, -0.14, 1.0).position);
      if (!LP) [-1, 1].forEach((s) => { const c = add(head, cg.disc(R * 0.14), basic(0xff7a8a, { transparent: true, opacity: toon ? 0.55 : 0.32, depthWrite: false }), 0, 0, 0, { outline: false, shadow: false }); onFace(c, R, s * 0.72, -0.28, 1.012); });
      const mouth = onFace(new THREE.Group(), R, 0, -0.52, 0.975); head.add(mouth);
      const mO = add(mouth, new THREE.SphereGeometry(R * 0.14, cseg(24, 8), cseg(16, 5)).scale(1, 1, 0.3), basic(0x4a1220), 0, 0, 0, { outline: false, shadow: false });
      const teeth = add(mouth, new THREE.BoxGeometry(R * 0.2, R * 0.07, R * 0.03), basic(0xffffff), 0, R * 0.045, R * 0.035, { outline: false, shadow: false });
      const mLine = add(mouth, cg.torus(R * 0.2, R * 0.04, Math.PI).rotateZ(Math.PI), dark, 0, R * 0.08, 0, { outline: false, shadow: false });
      const OPEN = -0.72, CLOSED = 1.12;
      // e: { eyeL, eyeR (0 open .. 1 closed), squeeze, wide, pupil, brow (-1 knit .. +1 raised), open, w, smile (-1..1), smirk, teeth }
      setFace = function (e) {
        const wide = e.wide ?? 0, pu = e.pupil ?? 1, sq = e.squeeze ?? 0;
        [e.eyeL, e.eyeR].forEach((c, i) => { eyes[i].lid.rotation.x = OPEN - 0.3 * wide + (CLOSED - OPEN + 0.3 * wide) * c;
          eyes[i].g.scale.set((1 + 0.08 * sq) * (1 + 0.14 * wide), (1 - 0.32 * sq) * (1 + 0.14 * wide), 1); eyes[i].iris.scale.set(pu, pu, 1); eyes[i].pupil.scale.set(pu, pu, 1); });
        brows.forEach(({ p, b, s }) => { b.rotation.z = -e.brow * s * (e.brow < 0 ? 0.5 : 0.18); b.position.y = R * (e.brow < 0 ? 0.09 * e.brow : 0.07 * e.brow); b.position.x = e.brow < 0 ? s * R * 0.05 * e.brow : 0; });
        mO.visible = e.open > 0.06; mO.scale.set(e.w, Math.max(0.05, e.open), 1);
        teeth.visible = mO.visible && (e.teeth ?? 0) > 0.5; teeth.scale.set(e.w, 1, 1); teeth.position.y = R * 0.14 * e.open - R * 0.035;
        mLine.visible = e.open < 0.2; const sm = Math.abs(e.smile) < 0.1 ? 0.1 : e.smile; mLine.scale.set(1, sm, 1); mLine.position.y = R * 0.08 * sm; mLine.rotation.z = (e.smirk ?? 0) * 0.28; mLine.position.x = (e.smirk ?? 0) * R * 0.05;
      };
    }
    if (o.hairStyle === "bob") { [-1, 1].forEach((s) => { const l = add(head, cg.sphere(R * 0.36), hairM, s * R * 0.86, -R * 0.2, -R * 0.12); l.scale.set(0.55, 1.5, 0.95); }); add(head, cg.sphere(R * 0.8), hairM, 0, -R * 0.15, -R * 0.42).scale.set(1.1, 1.1, 0.75); add(head, cg.sphere(R * 0.2), cmat(RED), R * 0.62, R * 0.72, R * 0.5).scale.set(1.3, 0.8, 0.6); }
    const armL = makeArm(pj, skin, 0.55, of, skin), armR = makeArm(pj, skin, 0.55, of, skin);
    const SX = of ? 0.305 : 0.27, SA = of ? 0.2 : 0.12; // dressed: the shoulders sit just outside the torso and the arms hang clear of it
    armL.pivot.position.set(-SX, 0.3, 0); armR.pivot.position.set(SX, 0.3, 0);
    armL.pivot.rotation.z = Math.PI - SA; armR.pivot.rotation.z = Math.PI + SA; group.add(armL.pivot, armR.pivot);
    // legs: pivot at the hip, leg hangs along -Y; feet reach y = -0.94 (stand the group at y 0.94)
    const legTex = of && of.pantsPattern ? (() => { const t = new THREE.CanvasTexture(swatch(of.pants, of.pantsPattern)); t.colorSpace = THREE.SRGBColorSpace; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(2, 2); return t; })() : null;
    const pants = of ? clothMat(of.pants, { map: legTex, sheen: of.pants }) : cmat(o.pants ?? 0x3d4f9c, { rough: 0.8, sheen: 0.5 }), shoeM = cmat((of && of.shoe) ?? o.shoe ?? 0xffffff, { rough: 0.4 });
    const legs = [-1, 1].map((s) => { const pivot = new THREE.Group(); pivot.position.set(s * 0.13, -0.4, 0); group.add(pivot);
      if (of && of.pantsStyle === "shorts") { add(pivot, cg.capsule(0.08, 0.3), skin, 0, -0.22, 0); add(pivot, cg.capsule(0.105, 0.1), pants, 0, -0.08, 0); add(pivot, cg.cyl(0.088, 0.088, 0.09), cmat(of.sock ?? 0xffffff, { rough: 0.8 }), 0, -0.37, 0); }
      else add(pivot, cg.capsule(0.09, 0.3), pants, 0, -0.22, 0);
      add(pivot, cg.sphere(0.11), shoeM, 0, -0.46, 0.05).scale.set(1, 0.7, 1.5);
      if (of) add(pivot, cg.sphere(0.11), cmat(of.sole ?? 0xffffff, { rough: 0.6 }), 0, -0.505, 0.05).scale.set(1.06, 0.28, 1.56);
      return { pivot }; });
    const skinBase = skin.color.clone(), flushCol = new THREE.Color(0xe2402f);
    const setFlush = (x) => skin.color.copy(skinBase).lerp(flushCol, x);
    const UPV = new THREE.Vector3(0, 1, 0), tmp = new THREE.Vector3();
    const aim = (limb, x, y, z) => limb.pivot.quaternion.setFromUnitVectors(UPV, tmp.set(x, y, z).normalize()); // point an arm along a direction (parent space)
    setFace({ eyeL: 0, eyeR: 0, squeeze: 0, brow: 0, open: 0, w: 1, smile: 0.6, smirk: 0, teeth: 0 });
    return { group, head, armL, armR, legL: legs[0], legR: legs[1], setFace, setFlush, aim, R, skin, face2d };
  }
  return { style, film, toon, low, ac, seg, mat, cmat, basic, skinMat, clothMat, tex, geo, cg, add, onFace, makeArm, makeCharacter, OUTFITS };
}
