// Creator Reset Day 2, concept B: the 3D layer (three.js 0.180, local vendor copy). The hook record (Spotify mark on the
// front, Creedom on the back) with orbiting rings, the 3D "2026", count-ups, peak-month bars, the most played reel card,
// and the WRAPPED keycaps + comment bubble on the end card.
// Deterministic: every frame is drawn from the reel time only (hf-seek / the GSAP timeline), never from a clock.
// Screen space: 1 world unit = 1 px on the 1080x1920 frame at z = 0; wx/wy map frame pixels to world space.
// Times come from window.__T (written by build/generate.py), glyph outlines from window.__G (plan/glyphs.json).
import * as THREE from "three";
import { RoundedBoxGeometry } from "three/addons/RoundedBoxGeometry.js";
import { RoomEnvironment } from "three/addons/RoomEnvironment.js";
import { SVGLoader } from "three/addons/SVGLoader.js";

const T = window.__T, G = window.__G;
const W = 1080, H = 1920, D = 2600;
const PINK = "#F343A2", LIME = "#CCFB79";

// ---------------------------------------------------------------- easing + helpers
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const pr = (t, t0, d) => clamp((t - t0) / d);
const oBack = (x, s = 1.7) => { x = clamp(x); return 1 + (s + 1) * (x - 1) ** 3 + s * (x - 1) ** 2; };
const oCub = (x) => 1 - (1 - clamp(x)) ** 3;
const iCub = (x) => clamp(x) ** 3;
const ioCub = (x) => { x = clamp(x); return x < 0.5 ? 4 * x * x * x : 1 - (-2 * x + 2) ** 3 / 2; };
const oExpo = (x) => { x = clamp(x); return x >= 1 ? 1 : 1 - 2 ** (-10 * x); };
const lerp = (a, b, x) => a + (b - a) * x;
const bump = (t, t0, amp = 1, dec = 7) => { const x = t - t0; return x < 0 ? 0 : amp * Math.min(1, x / 0.05) * Math.exp(-dec * Math.max(0, x - 0.05)); };
const rattle = (t, t0, amp, dur = 0.6, f = 42) => (t < t0 || t > t0 + dur) ? 0 : amp * Math.sin((t - t0) * f) * (1 - (t - t0) / dur);
const wx = (x) => x - 540, wy = (y) => 960 - y;
function rng(seed) { let s = (seed * 9301 + 49297) % 233280 || 7; return () => (s = (s * 9301 + 49297) % 233280) / 233280; }

// ---------------------------------------------------------------- renderers
function makeRenderer(canvas, w, h) {
  const r = new THREE.WebGLRenderer({ canvas, alpha: true, antialias: true, preserveDrawingBuffer: true, powerPreference: "high-performance" });
  r.setPixelRatio(Math.max(1, window.devicePixelRatio || 1)); r.setSize(w, h, false);   // sharp 3D when the final renders at 2x
  r.outputColorSpace = THREE.SRGBColorSpace;
  r.toneMapping = THREE.NeutralToneMapping; r.toneMappingExposure = 1.0;
  r.localClippingEnabled = true; r.setClearColor(0x000000, 0);
  return r;
}
function lightUp(scene, renderer) {
  const pm = new THREE.PMREMGenerator(renderer);
  scene.environment = pm.fromScene(new RoomEnvironment(), 0.04).texture;
  scene.environmentIntensity = 0.9;
  const key = new THREE.DirectionalLight(0xffffff, 2.4); key.position.set(-700, 1100, 1500); scene.add(key);
  const rim = new THREE.DirectionalLight(0xffe0ee, 1.1); rim.position.set(900, 200, -300); scene.add(rim);
  scene.add(new THREE.HemisphereLight(0xffffff, 0xf2d3df, 0.7));
}
function camFor(w, h) {
  const c = new THREE.PerspectiveCamera(2 * Math.atan(h / 2 / D) * 180 / Math.PI, w / h, 10, 9000);
  c.position.set(0, 0, D); return c;
}

// ---------------------------------------------------------------- materials
const gloss = (c, o = {}) => new THREE.MeshPhysicalMaterial({ color: new THREE.Color(c), roughness: 0.3, metalness: 0, clearcoat: 1, clearcoatRoughness: 0.08, ...o });
const M = {
  pink: gloss(PINK, { roughness: 0.3 }),
  lime: gloss(LIME, { roughness: 0.32 }),
  white: gloss("#ffffff", { roughness: 0.38, clearcoat: 0.7 }),
  ink: gloss("#1c1d21", { roughness: 0.32 }),
  chrome: new THREE.MeshPhysicalMaterial({ color: new THREE.Color("#f4f4f7"), metalness: 1, roughness: 0.14 }),
  graphite: gloss("#2d2e33", { metalness: 0.6, roughness: 0.34, clearcoat: 0.5 }),
  cardEdge: gloss("#9b78ff", { roughness: 0.35 }),
  hole: new THREE.MeshBasicMaterial({ color: new THREE.Color("#141416"), depthWrite: false }),
};

// ---------------------------------------------------------------- geometry builders
const geoCache = {};
function glyphGeo(font, ch, capPx, depth, bevel) {
  const key = [font, ch, capPx, depth, bevel].join("|");
  if (geoCache[key]) return geoCache[key];
  const F = G[font], g = F.glyphs[ch], em = capPx / F.cap;
  const sp = new THREE.ShapePath();
  for (const c of g.cmds) {
    if (c[0] === "M") sp.moveTo(c[1] * em, -c[2] * em);
    else if (c[0] === "L") sp.lineTo(c[1] * em, -c[2] * em);
    else if (c[0] === "Q") sp.quadraticCurveTo(c[1] * em, -c[2] * em, c[3] * em, -c[4] * em);
    else if (c[0] === "C") sp.bezierCurveTo(c[1] * em, -c[2] * em, c[3] * em, -c[4] * em, c[5] * em, -c[6] * em);
  }
  sp.userData = { style: { fillRule: "nonzero" } };
  const geo = new THREE.ExtrudeGeometry(SVGLoader.createShapes(sp), {
    depth, bevelEnabled: bevel > 0, bevelThickness: bevel, bevelSize: bevel * 0.6, bevelSegments: 4, curveSegments: 10 });
  geo.center(); geo.computeVertexNormals();
  return (geoCache[key] = geo);
}
const rbox = (w, h, d, r) => new RoundedBoxGeometry(w, h, d, 5, r);
function canvasTex(w, h) {
  const cv = document.createElement("canvas"); cv.width = w; cv.height = h;
  const tex = new THREE.CanvasTexture(cv); tex.colorSpace = THREE.SRGBColorSpace; tex.anisotropy = 4;
  return { cv, ctx: cv.getContext("2d"), tex };
}
const shadowTex = (() => {
  const { ctx, tex } = canvasTex(256, 256);
  const g = ctx.createRadialGradient(128, 128, 0, 128, 128, 128);
  g.addColorStop(0, "rgba(60,20,35,.55)"); g.addColorStop(0.55, "rgba(60,20,35,.18)"); g.addColorStop(1, "rgba(60,20,35,0)");
  ctx.fillStyle = g; ctx.fillRect(0, 0, 256, 256); return tex;
})();
function shadow(w, h) {
  const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ map: shadowTex, transparent: true, depthWrite: false, toneMapped: false }));
  m.renderOrder = -2; return m;
}
function rr(ctx, x, y, w, h, r) { ctx.beginPath(); ctx.roundRect(x, y, w, h, r); }

// ---------------------------------------------------------------- scene
const canvas = document.getElementById("gl3d");
const R = makeRenderer(canvas, W, H);
const scene = new THREE.Scene(); lightUp(scene, R);
const cam = camFor(W, H);
const groups = {};
function grp(name, x, y) { const g = new THREE.Group(); g.position.set(wx(x), wy(y), 0); scene.add(g); (groups[name] = groups[name] || []).push(g); return g; }
const oBounce = (x) => { x = clamp(x); const n = 7.5625, d = 2.75;
  if (x < 1 / d) return n * x * x; if (x < 2 / d) return n * (x -= 1.5 / d) * x + 0.75;
  if (x < 2.5 / d) return n * (x -= 2.25 / d) * x + 0.9375; return n * (x -= 2.625 / d) * x + 0.984375; };

// ---------------------------------------------------------------- concept B colours + materials
const C = { green: "#1ED760", lime: "#CCFB79", violet: "#9B5CFF", pink: "#F343A2", mag: "#E240C7", coral: "#E16972",
  peach: "#E38569", soft: "#FFC6E0", grey: "#5b5560", ink: "#1b161d" };
const col = (h) => new THREE.Color(h);
Object.assign(M, {
  green: gloss(C.green), cpink: gloss(C.pink), peach: gloss(C.peach), violet: gloss(C.violet), soft: gloss(C.soft, { roughness: 0.35 }),
  lime2: gloss(C.lime), bar: gloss("#efe6f3", { roughness: 0.4 }), barPk: gloss("#efe6f3", { roughness: 0.3 }),
});
const loadImg = (src) => new Promise((ok) => { const i = new Image(); i.onload = () => ok(i); i.onerror = () => ok(null); i.src = src; });

// ---------------------------------------------------------------- hook: a glossy record (Spotify mark on the front, Creedom on the back)
const DR = 230;
const disc = (() => {
  const root = grp("disc", 540, 690), g = new THREE.Group(); root.add(g);
  const side = gloss(C.green, { roughness: 0.28 });
  const body = new THREE.Mesh(new THREE.CylinderGeometry(DR, DR, 56, 120, 1, true), side); body.rotation.x = Math.PI / 2; g.add(body);
  const rim = [28, -28].map((z) => { const m = new THREE.Mesh(new THREE.TorusGeometry(DR - 2, 5, 16, 120), side); m.position.z = z; g.add(m); return m; });
  const front = canvasTex(1024, 1024), back = canvasTex(1024, 1024);
  const fMat = new THREE.MeshPhysicalMaterial({ map: front.tex, roughness: 0.35, clearcoat: 1, clearcoatRoughness: 0.1 });
  const bMat = new THREE.MeshPhysicalMaterial({ map: back.tex, roughness: 0.35, clearcoat: 1, clearcoatRoughness: 0.1 });
  const f = new THREE.Mesh(new THREE.CircleGeometry(DR - 1, 120), fMat); f.position.z = 28.5; g.add(f);
  const b = new THREE.Mesh(new THREE.CircleGeometry(DR - 1, 120), bMat); b.position.z = -28.5; b.rotation.y = Math.PI; g.add(b);
  const ringMats = [gloss(C.green, { metalness: 0.4, roughness: 0.2 }), gloss(C.lime), gloss(C.violet)];
  const rings = [[300, 0.9, 0.2], [345, 1.25, -0.5], [390, 1.05, 0.9]].map(([r, rx, rz], k) => {
    const piv = new THREE.Group(); piv.rotation.set(rx, 0, rz); root.add(piv);
    const m = new THREE.Mesh(new THREE.TorusGeometry(r, 7 - k, 18, 160), ringMats[k]); piv.add(m);
    const bead = new THREE.Mesh(new THREE.SphereGeometry(16 - 2 * k, 24, 16), ringMats[(k + 1) % 3]); piv.add(bead);
    return { piv, m, bead, r };
  });
  return { root, g, side, fMat, bMat, front, back, rings, ringMats };
})();
function drawDiscFaces(spot, logo) {
  const { ctx: a } = disc.front, { ctx: b } = disc.back;
  a.fillStyle = "#191414"; a.fillRect(0, 0, 1024, 1024);
  if (spot) a.drawImage(spot, 0, 0, 1024, 1024);
  const gr = b.createLinearGradient(0, 0, 1024, 1024);
  gr.addColorStop(0, C.mag); gr.addColorStop(0.55, C.coral); gr.addColorStop(1, C.peach);
  b.fillStyle = gr; b.fillRect(0, 0, 1024, 1024);
  b.strokeStyle = "rgba(40,10,30,.16)"; b.lineWidth = 3;
  for (let r = 250; r < 512; r += 18) { b.beginPath(); b.arc(512, 512, r, 0, 2 * Math.PI); b.stroke(); }
  b.fillStyle = "#fff"; b.beginPath(); b.arc(512, 512, 215, 0, 2 * Math.PI); b.fill();
  if (logo) { const w = 340, h = w * logo.height / logo.width; b.drawImage(logo, 512 - w / 2, 512 - h / 2, w, h); }
  disc.front.tex.needsUpdate = disc.back.tex.needsUpdate = true;
}
function discPose(tt, k) {          // tt: time on the record's own clock (0 = frame 0); k: { drain, flip }
  const D = disc;
  D.g.rotation.set(0.32 + 0.05 * Math.sin(tt * 1.3), 0.22 * Math.sin(tt * 1.1) + Math.PI * k.flip, 0);
  D.rings.forEach((r, i) => {
    const a = tt * (1.4 + 0.35 * i) + i * 2.1;
    r.m.rotation.z = a; r.bead.position.set(Math.cos(a) * r.r, Math.sin(a) * r.r, 0);
    r.piv.rotation.y = 0.3 * Math.sin(tt * 0.8 + i);
  });
}

// ---------------------------------------------------------------- 2026 (bursts out of the sent message, flies at the camera)
function word3d(name, str, cap, depth, mats, x, y) {
  const root = grp(name, x, y), g = new THREE.Group(); root.add(g);
  const F = G.ub, em = cap / F.cap, adv = [...str].map((ch) => F.glyphs[ch].adv * em), tot = adv.reduce((a, b) => a + b, 0);
  let cx = -tot / 2;
  const ms = [...str].map((ch, i) => {
    const m = new THREE.Mesh(glyphGeo("ub", ch, cap, depth, depth * 0.18), mats[i % mats.length]);
    m.position.x = cx + adv[i] / 2; cx += adv[i]; g.add(m); return m;
  });
  return { root, g, ms };
}
const y2026 = word3d("y2026", "2026", 150, 46, [M.lime2, M.cpink, M.peach, M.violet], 540, 560);

// ---------------------------------------------------------------- count-ups: fixed slots, the visible digit per slot changes
function counter(name, x, y, cap, final, mat, haloCols) {
  const root = grp(name, x, y), g = new THREE.Group(); root.add(g);
  const F = G.ub, em = cap / F.cap, adv = [...final].map((ch) => F.glyphs[ch].adv * em + cap * 0.09), tot = adv.reduce((a, b) => a + b, 0);
  let cx = -tot / 2;
  const slots = [...final].map((ch, i) => {
    const set = {}, px = cx + adv[i] / 2; cx += adv[i];
    for (const c of new Set(["0123456789".includes(ch) ? "0123456789" : ch].join(""))) {
      const bb = F.glyphs[c].bb, dy = -((bb[1] + bb[3]) / 2 + F.cap / 2) * em;   // glyphGeo centres each glyph: put it back on the baseline
      const m = new THREE.Mesh(glyphGeo("ub", c, cap, cap * 0.38, cap * 0.07), mat); m.position.set(px, dy, 0); m.visible = false; g.add(m); set[c] = m;
    }
    return set;
  });
  const halo = haloCols.map((hc, k) => {
    const piv = new THREE.Group(); piv.rotation.set(1.25 + 0.15 * k, 0.2 * k - 0.1, 0); root.add(piv);
    const m = new THREE.Mesh(new THREE.TorusGeometry(tot * 0.52 + 36 * k, 6, 16, 160), gloss(hc, { metalness: 0.3, roughness: 0.2 })); piv.add(m);
    return piv;
  });
  const set = (str) => slots.forEach((s, i) => {
    const ch = str[i - (slots.length - str.length)];
    for (const c in s) s[c].visible = c === ch;
  });
  return { root, g, set, halo };
}
const fmtInt = (v) => Math.round(v).toLocaleString("en-US");
const cnt1 = counter("c1", 540, 830, 112, "15,000", M.lime2, [C.lime, C.green]);
const cnt2 = counter("c2", 540, 830, 112, "2,100", M.cpink, [C.pink, C.violet]);
const cnt4 = counter("c4", 770, 760, 86, "4.8K", M.peach, []);

// ---------------------------------------------------------------- peak month bars
const bars = (() => {
  const root = grp("bars", 540, 1230), g = new THREE.Group(); root.add(g);
  const hs = [0.42, 1, 0.32].map((k) => k * 560);
  const list = hs.map((h, i) => {
    const piv = new THREE.Group(); piv.position.x = (i - 1) * 240; g.add(piv);
    const m = new THREE.Mesh(rbox(170, h, 120, 18), i === 1 ? M.barPk : M.bar); m.position.y = h / 2; piv.add(m);
    return piv;
  });
  return { root, g, list };
})();

// ---------------------------------------------------------------- most played reel: a 3D reel card
const reel = (() => {
  const root = grp("reel", 360, 820), g = new THREE.Group(); root.add(g);
  g.add(new THREE.Mesh(rbox(300, 533, 26, 30), M.ink));
  const t = canvasTex(600, 1066);
  const face = new THREE.Mesh(new THREE.PlaneGeometry(284, 517), new THREE.MeshPhysicalMaterial({ map: t.tex, roughness: 0.4, clearcoat: 1, clearcoatRoughness: 0.12 }));
  face.position.z = 13.6; g.add(face);
  return { root, g, t };
})();
function drawReel() {
  const { ctx } = reel.t;
  const gr = ctx.createLinearGradient(0, 0, 600, 1066);
  gr.addColorStop(0, C.peach); gr.addColorStop(0.5, C.mag); gr.addColorStop(1, C.violet);
  rr(ctx, 0, 0, 600, 1066, 50); ctx.fillStyle = gr; ctx.fill();
  const g2 = ctx.createRadialGradient(420, 300, 10, 420, 300, 520);
  g2.addColorStop(0, "rgba(255,255,255,.45)"); g2.addColorStop(1, "rgba(255,255,255,0)"); ctx.fillStyle = g2; ctx.fillRect(0, 0, 600, 1066);
  ctx.fillStyle = "rgba(255,255,255,.95)"; ctx.beginPath(); ctx.arc(300, 533, 90, 0, 2 * Math.PI); ctx.fill();
  ctx.fillStyle = C.mag; ctx.beginPath(); ctx.moveTo(272, 483); ctx.lineTo(272, 583); ctx.lineTo(352, 533); ctx.closePath(); ctx.fill();
  rr(ctx, 40, 44, 300, 64, 32); ctx.fillStyle = C.lime; ctx.fill();
  ctx.fillStyle = "#120E14"; ctx.font = "700 30px Poppins"; ctx.textBaseline = "middle"; ctx.fillText("MOST PLAYED", 66, 78);
  ctx.fillStyle = "rgba(18,14,20,.35)"; rr(ctx, 40, 900, 380, 26, 13); ctx.fill(); rr(ctx, 40, 950, 240, 26, 13); ctx.fill();
  reel.t.tex.needsUpdate = true;
}

// ---------------------------------------------------------------- end card: WRAPPED keycaps + a 3D comment bubble
const keys = [..."WRAPPED"].map((ch, i) => {
  const root = grp("keys", 540 + (i - 3) * 108, 432), g = new THREE.Group(); root.add(g);
  g.add(new THREE.Mesh(rbox(96, 96, 44, 18), M.white));
  const l = new THREE.Mesh(glyphGeo("ub", ch, 40, 10, 2.2), M.cpink); l.position.z = 27; g.add(l);
  return { root, g };
});
const bubble = (() => {
  const root = grp("keys", 862, 300), g = new THREE.Group(); root.add(g);
  const s = new THREE.Shape(), w = 104, h = 84, r = 28;
  s.moveTo(-w / 2 + r, -h / 2); s.lineTo(-18, -h / 2); s.lineTo(-30, -h / 2 - 24); s.lineTo(-6, -h / 2);
  s.lineTo(w / 2 - r, -h / 2); s.quadraticCurveTo(w / 2, -h / 2, w / 2, -h / 2 + r); s.lineTo(w / 2, h / 2 - r);
  s.quadraticCurveTo(w / 2, h / 2, w / 2 - r, h / 2); s.lineTo(-w / 2 + r, h / 2); s.quadraticCurveTo(-w / 2, h / 2, -w / 2, h / 2 - r);
  s.lineTo(-w / 2, -h / 2 + r); s.quadraticCurveTo(-w / 2, -h / 2, -w / 2 + r, -h / 2);
  const geo = new THREE.ExtrudeGeometry(s, { depth: 26, bevelEnabled: true, bevelThickness: 6, bevelSize: 4, bevelSegments: 4, curveSegments: 12 }); geo.center();
  g.add(new THREE.Mesh(geo, M.white));
  for (let k = -1; k <= 1; k++) { const d = new THREE.Mesh(new THREE.SphereGeometry(7, 20, 14), M.ink); d.position.set(k * 24, 2, 18); g.add(d); }
  const badge = new THREE.Group(); badge.position.set(48, 40, 20); g.add(badge);
  const dsk = new THREE.Mesh(new THREE.CylinderGeometry(24, 24, 12, 40), M.cpink); dsk.rotation.x = Math.PI / 2; badge.add(dsk);
  const one = new THREE.Mesh(glyphGeo("poppins", "1", 24, 4, 1), M.white); one.position.z = 8; badge.add(one);
  return { root, g, badge };
})();

// ---------------------------------------------------------------- per-frame state
const show = (name, on) => groups[name].forEach((g) => (g.visible = on));
const S = (o, v) => o.scale.setScalar(Math.max(0.001, v));
let lastT = -1;
const camEl = document.getElementById("cam");
const cGreen = col(C.green), cGrey = col("#3c383f"), cPink = col(C.pink), cWhite = col("#ffffff"), cDim = col("#4a4a4a");
const RC0 = [C.green, C.lime, C.violet].map(col), RC1 = [C.pink, C.peach, C.soft].map(col);
function render(t) {
  if (t === lastT) return; lastT = t;
  if (window.gsap && camEl) {
    const gx = gsap.getProperty(camEl, "x"), gy = gsap.getProperty(camEl, "y"), gs = gsap.getProperty(camEl, "scale");
    canvas.style.transform = `translate(${gx}px, ${gy}px) scale(${gs})`;
  }
  const out = (t1, d = 0.14) => 1 - oCub(pr(t, t1 - d, d));
  const vDisc = t < T.S2 || t >= T.tlp - 0.02, vY = t >= T.t_snd && t < T.S3 + 0.12;
  const v1 = t >= T.C1 && t < T.C2, v2 = t >= T.C2 && t < T.C3, vB = t >= T.C3 && t < T.C4, v4 = t >= T.C4 && t < T.S5;
  const vK = t >= T.t_wd && t < T.tlp;
  show("disc", vDisc); show("y2026", vY); show("c1", v1); show("c2", v2); show("bars", vB); show("c4", v4); show("reel", v4); show("keys", vK);

  if (vDisc) {
    const D = disc;
    if (t < T.S2) {
      const spin = 0.3 * Math.sin(t * 2.4) * (1 - oCub(pr(t, T.t_dn - 0.12, 0.5))) + rattle(t, T.t_dn + 0.05, 0.14, 0.35, 50);
      const kd = oCub(pr(t, T.t_dn - 0.05, 0.4)), kf = oBack(pr(t, T.t_cr - 0.05, 0.6), 1.5), kc = clamp(kf);
      const km = oCub(pr(t, T.t_ig - 0.08, 0.4)), kr = ioCub(pr(t, T.t_cr - 0.1, 0.5));
      let px = 540, py = 690, sc = 1 + bump(t, T.t_gives, 0.05) + bump(t, T.t_wr, 0.12);
      px = lerp(px, 300, km); py = lerp(py, 440, km); sc = lerp(sc, 0.5, km);
      px = lerp(px, 540, kr); py = lerp(py, 560, kr); sc = lerp(sc, 0.8, kr) + bump(t, T.t_cr + 0.4, 0.08);
      D.root.position.set(wx(px), wy(py), 0); S(D.root, sc * out(T.S2, 0.18));
      discPose(t, { flip: kf }); D.g.rotation.z = -spin;
      D.fMat.color.copy(cWhite).lerp(cDim, kd * (1 - kc));
      D.side.color.copy(cGreen).lerp(cGrey, kd).lerp(cPink, kc);
      const kring = (1 - kd) + kd * kc;
      D.rings.forEach((r, i) => { S(r.piv, Math.max(0.001, kring)); D.ringMats[i].color.copy(RC0[i]).lerp(RC1[i], kc); });
    } else {                                    // loop: the record comes back and lands exactly on its frame-0 pose
      const tt = t - T.DUR, k = oBack(pr(t, T.tlp, 0.34), 1.6);
      D.root.position.set(wx(540), wy(690), 0); S(D.root, lerp(0.2, 1, k));
      discPose(tt, { flip: 0 }); D.g.rotation.z = -0.3 * Math.sin(tt * 2.4);
      D.fMat.color.copy(cWhite); D.side.color.copy(cGreen);
      D.rings.forEach((r, i) => { S(r.piv, 1); D.ringMats[i].color.copy(RC0[i]); });
    }
  }
  if (vY) {
    const k = oBack(pr(t, T.t_snd + 0.04, 0.3), 2), kz = iCub(pr(t, T.S3 - 0.2, 0.3));
    y2026.root.position.set(wx(540), wy(lerp(760, 560, oCub(pr(t, T.t_snd + 0.02, 0.3)))), lerp(0, 2350, kz));
    S(y2026.root, lerp(0.2, 1, k));
    y2026.g.rotation.set(0.15 + 0.06 * Math.sin(t * 2), 0.35 * Math.sin(t * 1.6) * (1 - kz), 0);
    y2026.ms.forEach((m, i) => { m.position.y = 18 * Math.sin(t * 5 + i * 0.9) * (1 - kz); m.rotation.y = 2 * Math.PI * oCub(pr(t, T.t_snd + 0.02 + 0.05 * i, 0.4)); });
  }
  const runCounter = (c, t0, tEnd, str) => {
    const k = oBack(pr(t, t0 - 0.12, 0.4), 1.8);
    S(c.root, lerp(0.4, 1, k) * out(tEnd) * (1 + bump(t, t0 + T.CNT, 0.1)));
    c.g.rotation.set(0.12 + 0.05 * Math.sin(t * 1.7), 0.28 * Math.sin(t * 1.2), 0);
    c.g.position.z = 60 * Math.sin(t * 1.4);
    c.halo.forEach((p, i) => { p.rotation.z = t * (0.8 + 0.4 * i); S(p, oCub(pr(t, t0, 0.5)) * (1 + 0.05 * Math.sin(t * 3 + i))); });
    c.set(str);
  };
  if (v1) runCounter(cnt1, T.t_c1, T.C2, fmtInt(15000 * oCub(pr(t, T.t_c1, T.CNT))));
  if (v2) runCounter(cnt2, T.t_c2, T.C3, fmtInt(2100 * oCub(pr(t, T.t_c2, T.CNT))));
  if (v4) {
    runCounter(cnt4, T.t_c4, T.S5, (4.8 * oCub(pr(t, T.t_c4, T.CNT))).toFixed(1) + "K");
    const k = oBack(pr(t, T.C4, 0.5), 1.4);
    reel.root.position.set(wx(lerp(-200, 360, oCub(pr(t, T.C4, 0.45)))), wy(820), 0);
    S(reel.root, out(T.S5) * (1 + bump(t, T.t_c4 + 0.1, 0.06)));
    reel.g.rotation.set(0.08 + 0.05 * Math.sin(t * 1.5), lerp(-Math.PI, 0.18, k) + 0.12 * Math.sin(t * 1.2), lerp(0.4, -0.06, k));
    reel.g.position.y = 10 * Math.sin(t * 2.2);
  }
  if (vB) {
    S(bars.root, out(T.C4));
    bars.g.rotation.set(0.2, 0.32 * Math.sin(t * 0.9) - 0.1, 0);
    bars.list.forEach((p, i) => p.scale.set(1, Math.max(0.001, oBack(pr(t, T.C3 + 0.12 + 0.1 * i, 0.45), 1.5)), 1));
    const kp = oCub(pr(t, T.t_pk + 0.1, 0.25));
    M.barPk.color.copy(col("#efe6f3")).lerp(col(C.lime), kp);
    bars.list[1].position.y = 30 * Math.sin(Math.PI * pr(t, T.t_pk + 0.1, 0.3));
  }
  if (vK) {
    const o = out(T.tlp - 0.02, 0.12);
    keys.forEach((k, i) => {
      const te = T.t_wd + 0.06 * i, a = pr(t, te, 0.22), tw = T.t_wd + 0.45 + 0.05 * i;
      k.root.visible = t >= te;
      k.g.position.set(0, 26 * Math.sin(Math.PI * pr(t, tw, 0.3)) + 4 * Math.sin(t * 2.2 + i), lerp(320, 0, oCub(a)) - 20 * Math.sin(Math.PI * pr(t, te + 0.2, 0.14)));
      k.g.rotation.set(0.22 + 0.04 * Math.sin(t * 1.7 + i), 0.12 * Math.sin(t * 1.3 + i * 0.7), 0);
      S(k.g, lerp(1.4, 1, oBack(a, 2)) * o);
    });
    const kb = oBack(pr(t, T.t_wd + 0.5, 0.4), 2.4);
    bubble.root.visible = t >= T.t_wd + 0.5;
    bubble.g.position.y = lerp(-80, 0, kb) + 8 * Math.sin(t * 2.6);
    bubble.g.rotation.set(0.1, 0.35 * Math.sin(t * 1.4), 0.05 * Math.sin(t * 2));
    S(bubble.g, lerp(0.4, 1, kb) * o);
    S(bubble.badge, oBack(pr(t, T.t_lk2 - 0.2, 0.3), 2.5));
  }
  if (vDisc || vY || v1 || v2 || vB || v4 || vK) R.render(scene, cam); else R.clear();
}

// ---------------------------------------------------------------- wiring
async function build() {
  const [spot, logo] = await Promise.all([loadImg("assets/img/spotify_mark.png"), loadImg("assets/img/creedom_logo.png"),
    document.fonts.load("700 30px Poppins"), document.fonts.load("800 40px UB")]);
  drawDiscFaces(spot, logo); drawReel();
  R.compile(scene, cam);
  window.__render3d = (t) => { lastT = -1; render(t); };
  window.addEventListener("hf-seek", (e) => render(e.detail.time));
  const tl = window.__timelines && window.__timelines.main;
  if (tl) tl.eventCallback("onUpdate", () => render(tl.time()));
  lastT = -1; render(window.__hfThreeTime || (tl ? tl.time() : 0));
}
window.__hf = window.__hf || {}; window.__hf.buildReady = window.__hf.buildReady || {};
window.__hf.buildReady["three3d"] = build();
