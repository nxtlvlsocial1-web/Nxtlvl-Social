// Creator Reset Day 1: the 3D layer (three.js 0.180, local vendor copy).
// Deterministic: every frame is drawn from the reel time only (hf-seek / the GSAP timeline), never from a clock.
// Screen space: 1 world unit = 1 px on the 1080x1920 frame at z = 0; px(x, y) maps a frame pixel to world space.
// Times come from window.__T (written by build/generate.py), glyph outlines from window.__G (plan/glyphs.json).
import * as THREE from "three";
import { RoundedBoxGeometry } from "three/addons/RoundedBoxGeometry.js";
import { RoomEnvironment } from "three/addons/RoomEnvironment.js";
import { SVGLoader } from "three/addons/SVGLoader.js";

const T = window.__T, G = window.__G;
const W = 1080, H = 1920, D = 2600;
const PINK = "#FD0B68", LIME = "#CCFB79";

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
  r.setPixelRatio(1); r.setSize(w, h, false);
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
function makePadlock(bodyMat) {
  const g = new THREE.Group();
  const body = new THREE.Mesh(rbox(110, 90, 46, 16), bodyMat); g.add(body);
  const hole = new THREE.Mesh(new THREE.CylinderGeometry(9, 9, 6, 24), M.ink); hole.rotation.x = Math.PI / 2; hole.position.set(0, 8, 24); g.add(hole);
  const slot = new THREE.Mesh(rbox(8, 22, 6, 3), M.ink); slot.position.set(0, -6, 24); g.add(slot);
  const sh = new THREE.Group(); sh.position.set(-34, 40, 0);              // pivot on the left leg
  const arc = new THREE.Mesh(new THREE.TorusGeometry(34, 9, 16, 40, Math.PI), M.chrome); arc.position.set(34, 26, 0); sh.add(arc);
  for (const x of [0, 68]) { const leg = new THREE.Mesh(new THREE.CylinderGeometry(9, 9, 30, 20), M.chrome); leg.position.set(x, 11, 0); sh.add(leg); }
  g.add(sh);
  return { g, body, sh };
}

// ---------------------------------------------------------------- scene
const canvas = document.getElementById("gl3d");
const R = makeRenderer(canvas, W, H);
const scene = new THREE.Scene(); lightUp(scene, R);
const cam = camFor(W, H);
const groups = {};
function grp(name, x, y) { const g = new THREE.Group(); g.position.set(wx(x), wy(y), 0); scene.add(g); (groups[name] = groups[name] || []).push(g); return g; }

// hook: the glossy 5 (also the loop frame)
const five = grp("five", 540, 660);
five.add(new THREE.Mesh(glyphGeo("bebas", "5", 470, 150, 16), M.pink));
const fiveSh = shadow(420, 80); fiveSh.position.set(0, -265, -90); five.add(fiveSh);

// hook: five rule tiles; tile 5 carries a padlock
const tiles = [];
for (let i = 0; i < 5; i++) {
  const root = grp("tiles", 540 + (i - 2) * 126, 1330);
  const sh = shadow(150, 40); sh.position.set(0, -78, -30); root.add(sh);
  const g = new THREE.Group(); root.add(g);
  const boxMat = M.white.clone(), digMat = M.ink.clone();
  g.add(new THREE.Mesh(rbox(104, 120, 44, 18), boxMat));
  let lock = null;
  if (i < 4) { const d = new THREE.Mesh(glyphGeo("bebas", String(i + 1), 62, 8, 2), digMat); d.position.z = 27; g.add(d); }
  else { lock = makePadlock(M.ink); lock.g.scale.setScalar(0.5); lock.g.position.set(0, -6, 30); g.add(lock.g); }
  tiles.push({ root, g, sh, boxMat, digMat, lock });
}

// rule 1: floating 3D hashtags that shatter
const HASH = [[150, 694, 1.0], [935, 672, 1.1], [128, 1012, 0.9], [950, 990, 1.0], [180, 1410, 1.1], [850, 1450, 1.0], [404, 1446, 0.95], [636, 1478, 1.05]];
const HMAT = [M.pink, M.lime, M.ink, M.pink, M.lime, M.ink, M.pink, M.lime];
const hashes = HASH.map(([x, y, s], k) => {
  const root = grp("hash", x, y);
  const m = new THREE.Mesh(glyphGeo("poppins", "#", 92, 30, 5), HMAT[k]); m.scale.setScalar(s); root.add(m);
  const r = rng(11 + k * 7), shards = [];
  for (let j = 0; j < 12; j++) {
    const sm = new THREE.Mesh(new THREE.TetrahedronGeometry((9 + r() * 10) * s, 0), HMAT[k]); root.add(sm);
    const a = r() * Math.PI * 2, v = 360 + r() * 460;
    shards.push({ m: sm, vx: Math.cos(a) * v, vy: Math.sin(a) * v + 280, vz: (r() - 0.3) * 420, sx: r() * 14 - 7, sy: r() * 14 - 7 });
  }
  return { root, m, shards, s, ph: r() * 6 };
});

// rule 3: the original video and the re-upload, as 3D cards; a pit opens in the ground
const ground = new THREE.Plane(new THREE.Vector3(0, 1, 0), -wy(1238));   // keeps y >= ground
let _cardBody = null;
function cardBody() {                                   // 230 x 410 outer, 25 px corners like the face, 14 deep
  if (_cardBody) return _cardBody;
  const w = 226, h = 406, r = 23, s = new THREE.Shape();
  s.moveTo(-w / 2 + r, -h / 2); s.lineTo(w / 2 - r, -h / 2); s.quadraticCurveTo(w / 2, -h / 2, w / 2, -h / 2 + r);
  s.lineTo(w / 2, h / 2 - r); s.quadraticCurveTo(w / 2, h / 2, w / 2 - r, h / 2); s.lineTo(-w / 2 + r, h / 2);
  s.quadraticCurveTo(-w / 2, h / 2, -w / 2, h / 2 - r); s.lineTo(-w / 2, -h / 2 + r); s.quadraticCurveTo(-w / 2, -h / 2, -w / 2 + r, -h / 2);
  const geo = new THREE.ExtrudeGeometry(s, { depth: 14, bevelEnabled: true, bevelThickness: 2, bevelSize: 2, bevelSegments: 3, curveSegments: 16 });
  geo.center(); return (_cardBody = geo);
}
function videoCard(clip) {
  const { cv, ctx, tex } = canvasTex(460, 820);
  const edge = M.cardEdge.clone(), face = new THREE.MeshStandardMaterial({ map: tex, roughness: 0.42, metalness: 0, alphaTest: 0.5 });
  if (clip) { edge.clippingPlanes = [ground]; face.clippingPlanes = [ground]; }
  const g = new THREE.Group();
  g.add(new THREE.Mesh(cardBody(), edge));
  const f = new THREE.Mesh(new THREE.PlaneGeometry(230, 410), face); f.position.z = 9.2; g.add(f);
  return { g, cv, ctx, tex };
}
function drawCard(c, opts) {
  const { ctx } = c; ctx.clearRect(0, 0, 460, 820);
  rr(ctx, 2, 2, 456, 816, 50);
  const gr = ctx.createLinearGradient(80, 0, 380, 820);
  gr.addColorStop(0, "#6b74ff"); gr.addColorStop(0.55, "#b95cff"); gr.addColorStop(1, "#ff7a9a");
  ctx.fillStyle = gr; ctx.fill(); ctx.lineWidth = 6; ctx.strokeStyle = "rgba(255,255,255,.6)"; ctx.stroke();
  ctx.fillStyle = "rgba(255,255,255,.92)"; ctx.beginPath(); ctx.moveTo(196, 350); ctx.lineTo(300, 410); ctx.lineTo(196, 470); ctx.closePath(); ctx.fill();
  ctx.fillStyle = "#fff"; ctx.font = "700 40px Poppins"; ctx.textBaseline = "top"; ctx.fillText(opts.handle || "@someone_else", 34, opts.handleY);
  if (opts.badge > 0) {
    ctx.save(); ctx.translate(34 + 100, 34 + 28); ctx.scale(opts.badge, opts.badge); ctx.translate(-100, -28);
    rr(ctx, 0, 0, 200, 56, 28); ctx.fillStyle = "#101111"; ctx.fill();
    ctx.fillStyle = LIME; ctx.font = "700 30px Poppins"; ctx.textBaseline = "middle"; ctx.textAlign = "center"; ctx.fillText("ORIGINAL", 100, 30);
    ctx.restore(); ctx.textAlign = "left";
  }
  c.tex.needsUpdate = true;
}
const og = videoCard(false); grp("cards", 360, 995).add(og.g);
const ogSh = shadow(260, 50); og.g.parent.add(ogSh); ogSh.position.set(0, -238, -40);
const cp = videoCard(true); const cpRoot = grp("cards", 740, 995); cpRoot.add(cp.g);
drawCard(cp, { handleY: 36, badge: 0 });
const stamp = (() => {
  const { ctx, tex } = canvasTex(560, 172);
  rr(ctx, 8, 8, 544, 156, 26); ctx.fillStyle = "rgba(253,244,244,.92)"; ctx.fill(); ctx.lineWidth = 14; ctx.strokeStyle = PINK; ctx.stroke();
  ctx.fillStyle = PINK; ctx.font = "128px Bebas"; ctx.textAlign = "center"; ctx.textBaseline = "middle"; ctx.fillText("RE-UPLOAD", 280, 96);
  const m = new THREE.Mesh(new THREE.PlaneGeometry(262, 80), new THREE.MeshStandardMaterial({ map: tex, transparent: true, roughness: 0.5, clippingPlanes: [ground] }));
  m.position.set(-4, -70, 9); return m;
})();
cp.g.add(stamp);
const pit = new THREE.Mesh(new THREE.CircleGeometry(150, 64), M.hole); pit.renderOrder = -1;
grp("cards", 740, 1240).add(pit);

// rule 4: a 30-day calendar fills with original posts (a few pink re-uploads: "mostly"), then the buried card
// rises back out of the pit and a lime check badge lands on it: recommended again
function check(mat, s = 1) {
  const g = new THREE.Group();
  const a = new THREE.Mesh(rbox(10 * s, 28 * s, 7 * s, 2.5 * s), mat); a.position.set(-12 * s, -4 * s, 0); a.rotation.z = Math.PI / 4; g.add(a);
  const b = new THREE.Mesh(rbox(10 * s, 48 * s, 7 * s, 2.5 * s), mat); b.position.set(9 * s, 5 * s, 0); b.rotation.z = -0.68; g.add(b);
  return g;
}
function cross(mat, s = 1) {
  const g = new THREE.Group();
  for (const r of [Math.PI / 4, -Math.PI / 4]) { const m = new THREE.Mesh(rbox(9 * s, 40 * s, 7 * s, 2.5 * s), mat); m.rotation.z = r; g.add(m); }
  return g;
}
const calTile = gloss("#f7f1f1", { roughness: 0.4, clearcoat: 0.6 });
const cal = (() => {
  const root = grp("cal", 540, 1010), g = new THREE.Group(); root.add(g);
  const sh = shadow(660, 130); sh.position.set(0, -300, -70); root.add(sh);
  g.add(new THREE.Mesh(rbox(600, 540, 36, 34), M.white));
  const head = new THREE.Mesh(rbox(600, 124, 50, 34), M.pink); head.position.set(0, 214, 6); g.add(head);
  for (const x of [-180, 180]) {
    const ring = new THREE.Mesh(new THREE.TorusGeometry(28, 9, 18, 48), M.chrome); ring.position.set(x, 276, 4); ring.rotation.y = 1.15; g.add(ring);
  }
  const tl = [], BAD = new Set([8, 17, 25]);
  for (let n = 0; n < 30; n++) {
    const r = Math.floor(n / 6), c = n % 6, bad = BAD.has(n);
    const t = new THREE.Group(); t.position.set((c - 2.5) * 92, -57 + (2 - r) * 80, 20); g.add(t);
    const flip = new THREE.Group(); t.add(flip);
    const front = new THREE.Mesh(rbox(76, 66, 12, 5), calTile); front.position.z = 6; flip.add(front);
    const num = String(n + 1), dg = new THREE.Group();
    [...num].forEach((ch, i) => { const m = new THREE.Mesh(glyphGeo("bebas", ch, 30, 4, 1), M.ink); m.position.x = (i - (num.length - 1) / 2) * 16; dg.add(m); });
    dg.position.z = 14; flip.add(dg);
    const back = new THREE.Mesh(rbox(76, 66, 12, 5), bad ? M.pink : M.lime); back.position.z = -6; flip.add(back);
    const mark = bad ? cross(M.white, 0.8) : check(M.ink, 0.8); mark.position.z = -13; mark.rotation.x = Math.PI; flip.add(mark);
    tl.push({ t, flip });
  }
  return { root, g, sh, tl };
})();
const up = videoCard(true); const upRoot = grp("cal", 750, 1000); upRoot.add(up.g);
const upPit = new THREE.Mesh(new THREE.CircleGeometry(150, 64), M.hole); upPit.renderOrder = -1; grp("cal", 750, 1240).add(upPit);
const recBadge = (() => {
  const root = grp("cal", 862, 742), g = new THREE.Group(); root.position.z = 90; root.add(g);
  const disc = new THREE.Mesh(new THREE.CylinderGeometry(72, 72, 30, 64), M.lime); disc.rotation.x = Math.PI / 2; g.add(disc);
  const rim = new THREE.Mesh(new THREE.TorusGeometry(72, 6, 16, 64), M.white); g.add(rim);
  const ck = check(M.ink, 2.0); ck.position.set(-3, -2, 20); g.add(ck);
  return { root, g };
})();

// end card: RESET as glossy keycaps, a 3D comment bubble
const keys = [..."RESET"].map((ch, i) => {
  const root = grp("keys", 540 + (i - 2) * 128, 702), g = new THREE.Group(); root.add(g);
  g.add(new THREE.Mesh(rbox(116, 116, 52, 22), M.white));
  const l = new THREE.Mesh(glyphGeo("bebas", ch, 74, 10, 2.5), M.pink); l.position.z = 31; g.add(l);
  return { root, g };
});
const bubble = (() => {
  const root = grp("keys", 878, 548), g = new THREE.Group(); root.add(g);
  const s = new THREE.Shape(), w = 104, h = 84, r = 28;
  s.moveTo(-w / 2 + r, -h / 2); s.lineTo(-18, -h / 2); s.lineTo(-30, -h / 2 - 24); s.lineTo(-6, -h / 2);
  s.lineTo(w / 2 - r, -h / 2); s.quadraticCurveTo(w / 2, -h / 2, w / 2, -h / 2 + r); s.lineTo(w / 2, h / 2 - r);
  s.quadraticCurveTo(w / 2, h / 2, w / 2 - r, h / 2); s.lineTo(-w / 2 + r, h / 2); s.quadraticCurveTo(-w / 2, h / 2, -w / 2, h / 2 - r);
  s.lineTo(-w / 2, -h / 2 + r); s.quadraticCurveTo(-w / 2, -h / 2, -w / 2 + r, -h / 2);
  const geo = new THREE.ExtrudeGeometry(s, { depth: 26, bevelEnabled: true, bevelThickness: 6, bevelSize: 4, bevelSegments: 4, curveSegments: 12 }); geo.center();
  g.add(new THREE.Mesh(geo, M.ink));
  for (let k = -1; k <= 1; k++) { const d = new THREE.Mesh(new THREE.SphereGeometry(7, 20, 14), M.white); d.position.set(k * 24, 2, 18); g.add(d); }
  const badge = new THREE.Group(); badge.position.set(48, 40, 20); g.add(badge);
  const disc = new THREE.Mesh(new THREE.CylinderGeometry(24, 24, 12, 40), M.pink); disc.rotation.x = Math.PI / 2; badge.add(disc);
  const one = new THREE.Mesh(glyphGeo("poppins", "1", 24, 4, 1), M.white); one.position.z = 8; badge.add(one);
  return { root, g, badge };
})();

// ---------------------------------------------------------------- the rule 5 unlock (its own canvas, above the rule card)
const fxCanvas = document.getElementById("gl3dfx");
const FR = makeRenderer(fxCanvas, 640, 640);
const fx = new THREE.Scene(); lightUp(fx, FR);
const fxCam = camFor(640, 640);
const big = makePadlock(M.lime); big.g.scale.setScalar(1.55); fx.add(big.g);
big.g.position.set(0, -20, 0);

// ---------------------------------------------------------------- per-frame state
const show = (name, on) => groups[name].forEach((g) => (g.visible = on));
let lastT = -1, fxClear = false;
const camEl = document.getElementById("cam");
function render(t) {
  if (t === lastT) return; lastT = t;
  if (window.gsap && camEl) {
    const gx = gsap.getProperty(camEl, "x"), gy = gsap.getProperty(camEl, "y"), gs = gsap.getProperty(camEl, "scale");
    canvas.style.transform = `translate(${gx}px, ${gy}px) scale(${gs})`;
  }
  const vFive = t < T.S2 || t >= T.tlp - 0.01, vTiles = t < T.S2, vHash = t >= T.S2 && t < T.S3, vCards = t >= T.S4 && t < T.S5;
  const vCal = t >= T.S5 && t < T.S6, vKeys = t >= T.S7 && t < T.tlp;
  show("five", vFive); show("tiles", vTiles); show("hash", vHash); show("cards", vCards); show("cal", vCal); show("keys", vKeys);

  const out = (t1) => 1 - oCub(pr(t, t1 - 0.16, 0.16));            // scene exit
  if (vFive) {
    const g = groups.five[0];
    if (t < T.S2) {
      const sIn = lerp(1.12, 1, oExpo(pr(t, 0, 0.32)));
      const spin = 2 * Math.PI * ioCub(pr(t, T.t5 - 0.08, 0.55));
      g.rotation.y = 0.2 * Math.sin(Math.max(0, t - 0.3) * 1.7) * pr(t, 0.3, 0.6) + spin;
      g.rotation.x = 0.06 * Math.sin(t * 1.2) * pr(t, 0, 0.6);
      g.scale.setScalar((sIn + bump(t, T.t_changed, 0.07) + bump(t, T.t_five, 0.13) + bump(t, T.t5, 0.1)) * out(T.S2));
      g.position.y = wy(660) + 10 * Math.sin(t * 2.1) * pr(t, 0, 0.6);
    } else {                                                          // loop: ends exactly on the frame-0 pose
      const k = pr(t, T.tlp, T.DUR - T.tlp);
      g.rotation.y = lerp(0.9, 0, oCub(k)); g.rotation.x = 0;
      g.scale.setScalar(lerp(0.7, 1.12, oCub(k))); g.position.y = wy(660);
    }
  }
  if (vTiles) tiles.forEach((tl, i) => {
    const te = T.t_rules - 0.1 + 0.07 * i, k = pr(t, te, 0.45);
    tl.root.visible = t >= te;
    const dim = i < 4 ? oCub(pr(t, T.t_num, 0.25)) : 0;
    let y = lerp(-220, 0, oBack(k, 1.3)) + 6 * Math.sin((t - te) * 4 + i) * pr(t, te + 0.45, 0.3);
    let rx = lerp(1.4, 0, oBack(k, 1.2)) + 0.22 * dim, ry = 0.12 * Math.sin(t * 1.4 + i), rz = 0, s = 1 - 0.08 * dim;
    if (i === 4) {
      y += 46 * Math.sin(Math.PI * pr(t, T.t5, 0.36));
      ry += 2 * Math.PI * ioCub(pr(t, T.t5 - 0.02, 0.5));
      s += bump(t, T.t5, 0.14, 5);
      tl.boxMat.color.set(t >= T.t5 ? PINK : "#ffffff");
      tl.lock.body.material = t >= T.t5 ? M.lime : M.ink;
      tl.lock.g.rotation.z = rattle(t, T.t5 + 0.1, 0.4, 0.7) + rattle(t, T.t_kill, 0.25, 0.5);
    } else {
      tl.boxMat.color.set("#ffffff").lerp(new THREE.Color("#E6DCDC"), dim);
      tl.digMat.color.set("#1c1d21").lerp(new THREE.Color("#a59b9b"), dim);
    }
    tl.g.position.y = y; tl.g.rotation.set(rx, ry, rz); tl.g.scale.setScalar(s * out(T.S2));
    tl.sh.material.opacity = 0.9 * k * out(T.S2);
  });
  if (vHash) hashes.forEach((h, k) => {
    const te = T.S2 + 0.36 + 0.05 * k, ts = T.pops[k], dt = t - ts;
    const a = oBack(pr(t, te, 0.35), 2);
    h.m.visible = t < ts;
    h.m.rotation.set(0.25 * Math.sin(t * 1.1 + h.ph), 0.6 * Math.sin(t * 1.3 + h.ph) + 0.5, 0.2 * Math.sin(t * 0.9 + h.ph * 2));
    h.m.position.y = 10 * Math.sin(t * 2 + h.ph);
    h.m.scale.setScalar(h.s * a * (1 + 0.3 * pr(t, ts - 0.1, 0.1)));
    h.shards.forEach((s) => {
      const on = dt >= 0 && dt < 0.75; s.m.visible = on;
      if (on) { s.m.position.set(s.vx * dt, s.vy * dt - 760 * dt * dt, s.vz * dt); s.m.rotation.set(s.sx * dt, s.sy * dt, 0); s.m.scale.setScalar(1 - dt / 0.75); }
    });
  });
  if (vCards) {
    const o = out(T.S5);
    const ka = oBack(pr(t, T.S4 + 0.3, 0.38), 1.6);
    og.g.visible = t >= T.S4 + 0.3;
    og.g.scale.setScalar(lerp(0.75, 1, ka) * o * (1 + bump(t, T.t_people, 0.07)));
    og.g.rotation.set(0.05 * Math.sin(t * 1.2), lerp(-0.7, 0, ka) + 0.14 * Math.sin(t * 1.1), 0);
    og.g.position.y = 8 * Math.sin(t * 2.4);
    ogSh.material.opacity = ka * o;
    drawCard(og, { handleY: 132, badge: oBack(pr(t, T.S4 + 0.45, 0.3), 2.2) });
    // the copy flies over, spins, gets stamped, then drops into the pit
    const kf = oCub(pr(t, T.tru, 0.55)), kb = iCub(pr(t, T.tb, 0.5));
    cp.g.visible = t >= T.tru;
    cpRoot.position.x = wx(lerp(360, 740, kf));
    cpRoot.position.y = wy(995 - 160 * Math.sin(Math.PI * kf)) - 620 * kb;
    const wob = t > T.t_videos + 0.15 ? 0.07 * Math.sin((t - T.t_videos - 0.15) * 22) * Math.exp(-3 * (t - T.t_videos - 0.15)) : 0;
    cp.g.rotation.set(-0.55 * kb, 2 * Math.PI * kf, lerp(-0.18, 0.07, kf) + wob);
    cp.g.scale.setScalar(o);
    const ks = pr(t, T.t_videos - 0.05, 0.18);
    stamp.visible = t >= T.t_videos - 0.05;
    stamp.scale.setScalar(lerp(1.8, 1, iCub(ks))); stamp.rotation.z = lerp(-0.32, -0.16, ks);
    const kp = oBack(pr(t, T.tb - 0.1, 0.22), 1.6) * (1 - ioCub(pr(t, T.tb + 0.62, 0.2)));
    pit.visible = kp > 0.001; pit.scale.set(kp, 0.2 * kp, 1);
  }
  if (vCal) {
    const o = out(T.S6);
    const kin = oBack(pr(t, T.S5 + 0.15, 0.42), 1.5), km = ioCub(pr(t, T.t_gets - 0.05, 0.42));
    cal.root.position.set(wx(lerp(540, 318, km)), wy(lerp(1010, 930, km)) - 160 * (1 - kin), 0);
    cal.root.scale.setScalar(Math.max(0.001, lerp(0.6, 1, kin) * lerp(1, 0.6, km) * o * (1 + bump(t, T.t_rec + 0.1, 0.05))));
    cal.g.rotation.set(lerp(-0.9, 0.1, kin) + 0.03 * Math.sin(t * 1.3), lerp(0.5, 0, kin) + 0.12 * Math.sin(t * 0.9) + lerp(0, 0.28, km), 0);
    cal.sh.material.opacity = kin * o;
    const step = (T.t_flip1 - T.t_flip0 - 0.3) / 29;
    cal.tl.forEach((x, n) => {
      const k = ioCub(pr(t, T.t_flip0 + step * n, 0.3));
      x.flip.rotation.x = Math.PI * k; x.t.position.z = 20 + 46 * Math.sin(Math.PI * k);
    });
    const kp = oBack(pr(t, T.t_gets - 0.02, 0.22), 1.6) * (1 - ioCub(pr(t, T.t_gets + 0.8, 0.2)));
    upPit.visible = kp > 0.001; upPit.scale.set(Math.max(0.001, kp), Math.max(0.001, 0.2 * kp), 1);
    const kr = oBack(pr(t, T.t_gets + 0.08, 0.6), 1.2);
    upRoot.visible = t >= T.t_gets + 0.08;
    upRoot.position.y = wy(1000) - 640 * (1 - kr) + 8 * Math.sin(t * 2.4) * pr(t, T.t_gets + 0.7, 0.3);
    up.g.rotation.set(0.05 * Math.sin(t * 1.2), lerp(-0.9, 0, kr) + 0.14 * Math.sin(t * 1.1), lerp(0.12, 0, kr));
    up.g.scale.setScalar(Math.max(0.001, o * (1 + bump(t, T.t_again, 0.06))));
    const kb = oBack(pr(t, T.t_rec + 0.08, 0.42), 2.4);
    recBadge.root.visible = t >= T.t_rec + 0.08;
    recBadge.g.scale.setScalar(Math.max(0.001, kb * o * (1 + bump(t, T.t_again, 0.12))));
    recBadge.g.rotation.set(0.12 + 0.05 * Math.sin(t * 2), lerp(-3, 0, oCub(pr(t, T.t_rec + 0.08, 0.5))) + 0.3 * Math.sin(t * 1.5), 0.06 * Math.sin(t * 1.8));
  }
  if (vKeys) {
    const o = 1 - oCub(pr(t, T.tlp - 0.12, 0.1));
    keys.forEach((k, i) => {
      const te = T.t_rs + 0.06 * i, a = pr(t, te, 0.22), tw = T.t_rs + 0.45 + 0.05 * i;
      k.root.visible = t >= te;
      k.g.position.set(0, 26 * Math.sin(Math.PI * pr(t, tw, 0.3)) + 4 * Math.sin(t * 2.2 + i), lerp(320, 0, oCub(a)) - 20 * Math.sin(Math.PI * pr(t, te + 0.2, 0.14)));
      k.g.rotation.set(0.22 + 0.04 * Math.sin(t * 1.7 + i), 0.12 * Math.sin(t * 1.3 + i * 0.7), 0);
      k.g.scale.setScalar(lerp(1.4, 1, oBack(a, 2)) * o);
    });
    const kb = oBack(pr(t, T.t_rs + 0.5, 0.4), 2.4);
    bubble.root.visible = t >= T.t_rs + 0.5;
    bubble.g.position.y = lerp(-80, 0, kb) + 8 * Math.sin(t * 2.6);
    bubble.g.rotation.set(0.1, 0.35 * Math.sin(t * 1.4), 0.05 * Math.sin(t * 2));
    bubble.g.scale.setScalar(lerp(0.4, 1, kb) * o);
    bubble.badge.scale.setScalar(Math.max(0.001, oBack(pr(t, T.t_check - 0.2, 0.3), 2.5)));
  }
  if (vFive || vTiles || vHash || vCards || vCal || vKeys) R.render(scene, cam); else R.clear();

  // rule 5 unlock
  const vFx = t >= T.S6 - 0.08 && t < T.S6 + 0.62;
  if (vFx) {
    const kin = oBack(pr(t, T.S6 - 0.08, 0.2), 2), ko = iCub(pr(t, T.S6 + 0.42, 0.18)), ku = oBack(pr(t, T.S6 + 0.08, 0.26), 2.2);
    big.g.scale.setScalar(1.55 * kin * (1 - ko) * (1 + bump(t, T.S6 + 0.08, 0.12)));
    big.g.rotation.set(0.12, 0.35 * Math.sin(t * 2), rattle(t, T.S6 - 0.08, 0.3, 0.18, 60));
    big.g.position.y = -10 - 520 * ko; big.g.rotation.z += 1.2 * ko;
    big.sh.position.y = 40 + 46 * ku; big.sh.rotation.y = -2.3 * ku;
    FR.render(fx, fxCam); fxClear = false;
  } else if (!fxClear) { FR.clear(); fxClear = true; }
}

// ---------------------------------------------------------------- wiring
async function build() {
  await Promise.all([document.fonts.load("128px Bebas"), document.fonts.load("700 40px Poppins"), document.fonts.load("600 32px Poppins"),
  ]);
  drawCard(og, { handleY: 132, badge: 0 }); drawCard(cp, { handleY: 36, badge: 0 }); drawCard(up, { handleY: 132, badge: 1, handle: "@your_page" });
  R.compile(scene, cam); FR.compile(fx, fxCam);
  window.__render3d = (t) => { lastT = -1; render(t); };
  window.addEventListener("hf-seek", (e) => render(e.detail.time));
  const tl = window.__timelines && window.__timelines.main;
  if (tl) tl.eventCallback("onUpdate", () => render(tl.time()));
  lastT = -1; render(window.__hfThreeTime || (tl ? tl.time() : 0));
}
window.__hf = window.__hf || {}; window.__hf.buildReady = window.__hf.buildReady || {};
window.__hf.buildReady["three3d"] = build();
