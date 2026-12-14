// Creator Reset Day 2: the 3D layer (three.js 0.180, local vendor copy). Gifts (hook + loop), Wrapped cards (results),
// WRAPPED keycaps + comment bubble (end card).
// Deterministic: every frame is drawn from the reel time only (hf-seek / the GSAP timeline), never from a clock.
// Screen space: 1 world unit = 1 px on the 1080x1920 frame at z = 0; wx/wy map frame pixels to world space.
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

// ---------------------------------------------------------------- gifts
const BW = 300, BH = 240, BY = -150;            // body width/depth, height, bottom y
function tagMesh(draw) {
  const { cv, ctx, tex } = canvasTex(240, 300);
  draw(ctx);
  const g = new THREE.Group();
  const s = new THREE.Shape(); const w = 120, h = 150, r = 18;
  s.moveTo(-w / 2 + r, -h / 2); s.lineTo(w / 2 - r, -h / 2); s.quadraticCurveTo(w / 2, -h / 2, w / 2, -h / 2 + r);
  s.lineTo(w / 2, h / 2 - 34); s.lineTo(0, h / 2); s.lineTo(-w / 2, h / 2 - 34); s.lineTo(-w / 2, -h / 2 + r); s.quadraticCurveTo(-w / 2, -h / 2, -w / 2 + r, -h / 2);
  const geo = new THREE.ExtrudeGeometry(s, { depth: 6, bevelEnabled: true, bevelThickness: 1.5, bevelSize: 1.5, bevelSegments: 2, curveSegments: 8 }); geo.center();
  g.add(new THREE.Mesh(geo, M.white));
  const f = new THREE.Mesh(new THREE.PlaneGeometry(120, 150), new THREE.MeshStandardMaterial({ map: tex, roughness: 0.5, transparent: true }));
  f.position.z = 5.2; g.add(f);
  const hole = new THREE.Mesh(new THREE.CylinderGeometry(7, 7, 10, 20), M.hole); hole.rotation.x = Math.PI / 2; hole.position.set(0, 52, 2); g.add(hole);
  return g;
}
function drawMusicTag(ctx) {        // a generic music tag (two notes), not any brand's mark
  rr(ctx, 0, 0, 240, 300, 36); ctx.fillStyle = "#ffffff"; ctx.fill();
  ctx.fillStyle = "#101111"; ctx.strokeStyle = "#101111"; ctx.lineWidth = 14; ctx.lineCap = "round";
  ctx.beginPath(); ctx.ellipse(82, 210, 26, 20, -0.4, 0, Math.PI * 2); ctx.fill();
  ctx.beginPath(); ctx.ellipse(168, 186, 26, 20, -0.4, 0, Math.PI * 2); ctx.fill();
  ctx.beginPath(); ctx.moveTo(104, 204); ctx.lineTo(104, 112); ctx.lineTo(190, 92); ctx.lineTo(190, 180); ctx.stroke();
  ctx.lineWidth = 20; ctx.beginPath(); ctx.moveTo(104, 120); ctx.lineTo(190, 100); ctx.stroke();
}
function drawReelTag(ctx) {         // our reel tag: the Wrapped gradient with a play button
  rr(ctx, 0, 0, 240, 300, 36);
  const g = ctx.createLinearGradient(0, 0, 240, 300);
  g.addColorStop(0, "#7B3FF2"); g.addColorStop(0.45, "#D93BE0"); g.addColorStop(0.75, "#FD0B68"); g.addColorStop(1, "#FF8A5C");
  ctx.fillStyle = g; ctx.fill();
  rr(ctx, 56, 104, 128, 128, 34); ctx.lineWidth = 12; ctx.strokeStyle = "#fff"; ctx.stroke();
  ctx.fillStyle = "#fff"; ctx.beginPath(); ctx.moveTo(106, 140); ctx.lineTo(148, 168); ctx.lineTo(106, 196); ctx.closePath(); ctx.fill();
}
function bow(mat) {
  const g = new THREE.Group();
  for (const s of [-1, 1]) {
    const loop = new THREE.Mesh(new THREE.TorusGeometry(40, 13, 18, 44), mat);
    loop.position.set(s * 40, 30, 0); loop.rotation.set(0, s * 0.5, s * 0.35); loop.scale.set(1, 0.75, 1); g.add(loop);
    const tail = new THREE.Mesh(rbox(26, 70, 8, 4), mat); tail.position.set(s * 26, -18, 46); tail.rotation.z = s * 0.5; g.add(tail);
  }
  const knot = new THREE.Mesh(new THREE.SphereGeometry(24, 24, 18), mat); knot.scale.set(1, 0.85, 0.9); knot.position.y = 10; g.add(knot);
  return g;
}
function ribbons(mat, hBody, yMid, wide) {
  const g = new THREE.Group();
  g.add(new THREE.Mesh(rbox(56, hBody, wide, 6), mat)); g.add(new THREE.Mesh(rbox(wide, hBody, 56, 6), mat));
  g.position.y = yMid; return g;
}
function makeGift(bodyMat, ribMat, drawTag, folding) {
  const root = grp("gift", 540, 720), g = new THREE.Group(); root.add(g);
  const sh = shadow(520, 120); sh.position.set(0, -200, -60); root.add(sh);
  const panels = [];
  if (!folding) { const b = new THREE.Mesh(rbox(BW, BH, BW, 18), bodyMat); b.position.y = BY + BH / 2; g.add(b); }
  else {
    const bottom = new THREE.Mesh(rbox(BW, 14, BW, 6), bodyMat); bottom.position.y = BY + 7; g.add(bottom);
    const P4 = [[[0, BY, BW / 2], "x", 1, rbox(BW, BH, 14, 6)], [[0, BY, -BW / 2], "x", -1, rbox(BW, BH, 14, 6)],
                [[-BW / 2, BY, 0], "z", 1, rbox(14, BH, BW, 6)], [[BW / 2, BY, 0], "z", -1, rbox(14, BH, BW, 6)]];
    for (const [p, ax, s, geo] of P4) {
      const pv = new THREE.Group(); pv.position.set(...p); g.add(pv);
      const m = new THREE.Mesh(geo, bodyMat); m.position.set(0, BH / 2, 0); pv.add(m);
      panels.push({ pv, ax, s });
    }
  }
  const lid = new THREE.Group(); g.add(lid);
  lid.add(new THREE.Mesh(rbox(BW + 26, 64, BW + 26, 16), bodyMat));
  const ribLid = ribbons(ribMat, 66, 0, BW + 30); lid.add(ribLid);
  const bw = bow(ribMat); bw.position.y = 44; lid.add(bw);
  lid.position.y = BY + BH + 22;
  const ribBody = ribbons(ribMat, BH + 2, BY + BH / 2, BW + 6); g.add(ribBody);
  const tag = tagMesh(drawTag); const tagPiv = new THREE.Group(); tagPiv.position.set(120, BY + BH + 30, BW / 2 + 30); tagPiv.add(tag); tag.position.y = -80; g.add(tagPiv);
  return { root, g, sh, panels, lid, ribLid, ribBody, bw, tagPiv };
}
const giftA = makeGift(M.white, M.ink, drawMusicTag, false);
const giftB = makeGift(M.pink, M.lime, drawReelTag, true);

// ---------------------------------------------------------------- Wrapped cards (results)
let _cardBody = null;
function cardBody() {
  if (_cardBody) return _cardBody;
  const w = 226, h = 406, r = 23, s = new THREE.Shape();
  s.moveTo(-w / 2 + r, -h / 2); s.lineTo(w / 2 - r, -h / 2); s.quadraticCurveTo(w / 2, -h / 2, w / 2, -h / 2 + r);
  s.lineTo(w / 2, h / 2 - r); s.quadraticCurveTo(w / 2, h / 2, w / 2 - r, h / 2); s.lineTo(-w / 2 + r, h / 2);
  s.quadraticCurveTo(-w / 2, h / 2, -w / 2, h / 2 - r); s.lineTo(-w / 2, -h / 2 + r); s.quadraticCurveTo(-w / 2, -h / 2, -w / 2 + r, -h / 2);
  const geo = new THREE.ExtrudeGeometry(s, { depth: 14, bevelEnabled: true, bevelThickness: 2, bevelSize: 2, bevelSegments: 3, curveSegments: 16 });
  geo.center(); return (_cardBody = geo);
}
const CARDS = [["BEST", "HOOK", "hook"], ["BEST", "TOPIC", "topic"], ["BIGGEST", "FLOP", "flop"]];
function drawWrap(ctx, [l1, l2, kind]) {
  ctx.clearRect(0, 0, 460, 820);
  rr(ctx, 2, 2, 456, 816, 50);
  const flop = kind === "flop";
  const g = ctx.createLinearGradient(40, 0, 420, 820);
  if (flop) { g.addColorStop(0, "#2d2e33"); g.addColorStop(0.6, "#3b2f39"); g.addColorStop(1, "#1c1d21"); }
  else { g.addColorStop(0, "#7B3FF2"); g.addColorStop(0.45, "#D93BE0"); g.addColorStop(0.75, "#FD0B68"); g.addColorStop(1, "#FF8A5C"); }
  ctx.fillStyle = g; ctx.fill();
  ctx.save(); ctx.clip();
  const r = rng(kind.length * 13);
  for (let k = 0; k < 5; k++) {                                       // soft blobs, our own shapes
    const x = r() * 460, y = 200 + r() * 620, rad = 90 + r() * 140;
    const bg = ctx.createRadialGradient(x, y, 0, x, y, rad);
    const c = flop ? (k % 2 ? "rgba(253,11,104,.35)" : "rgba(255,255,255,.10)") : (k % 2 ? "rgba(204,251,121,.45)" : "rgba(255,255,255,.28)");
    bg.addColorStop(0, c); bg.addColorStop(1, "rgba(255,255,255,0)"); ctx.fillStyle = bg; ctx.fillRect(0, 0, 460, 820);
  }
  ctx.restore();
  ctx.lineWidth = 6; ctx.strokeStyle = "rgba(255,255,255,.55)"; rr(ctx, 2, 2, 456, 816, 50); ctx.stroke();
  ctx.textAlign = "left"; ctx.textBaseline = "alphabetic";
  ctx.fillStyle = "rgba(255,255,255,.8)"; ctx.font = "70px Bebas"; ctx.fillText(l1, 38, 112);
  ctx.fillStyle = flop ? PINK : "#fff"; ctx.font = "150px Bebas"; ctx.fillText(l2, 34, 250);
  ctx.save(); ctx.translate(230, 520); ctx.lineCap = "round"; ctx.lineJoin = "round";
  if (kind === "hook") {                                              // a fishing hook
    ctx.strokeStyle = "#fff"; ctx.lineWidth = 26;
    ctx.beginPath(); ctx.arc(0, -150, 26, 0, Math.PI * 2); ctx.stroke();
    ctx.beginPath(); ctx.moveTo(0, -124); ctx.lineTo(0, 60); ctx.arc(-62, 60, 62, 0, Math.PI, false); ctx.lineTo(-124, 10); ctx.stroke();
    ctx.fillStyle = "#fff"; ctx.beginPath(); ctx.moveTo(-142, 30); ctx.lineTo(-124, -26); ctx.lineTo(-98, 22); ctx.closePath(); ctx.fill();
  } else if (kind === "topic") {                                      // a target
    for (const [rad, col] of [[150, "#fff"], [112, "rgba(255,255,255,0)"], [76, "#fff"], [40, LIME]]) {
      ctx.beginPath(); ctx.arc(0, -20, rad, 0, Math.PI * 2);
      if (col === "rgba(255,255,255,0)") { ctx.save(); ctx.globalCompositeOperation = "destination-out"; ctx.fill(); ctx.restore(); }
      else { ctx.fillStyle = col; ctx.fill(); }
    }
    ctx.globalCompositeOperation = "destination-over";
    ctx.globalCompositeOperation = "source-over";
  } else {                                                            // a falling line
    ctx.strokeStyle = PINK; ctx.lineWidth = 24;
    ctx.beginPath(); ctx.moveTo(-150, -150); ctx.lineTo(-60, -60); ctx.lineTo(-10, -110); ctx.lineTo(130, 90); ctx.stroke();
    ctx.fillStyle = PINK; ctx.beginPath(); ctx.moveTo(160, 130); ctx.lineTo(80, 110); ctx.lineTo(150, 40); ctx.closePath(); ctx.fill();
  }
  ctx.restore();
  ctx.fillStyle = "rgba(255,255,255,.85)"; ctx.font = "700 34px Poppins"; ctx.fillText("2026", 38, 770);
  ctx.textAlign = "right"; ctx.font = "600 24px Poppins"; ctx.fillText("WRAPPED", 422, 766); ctx.textAlign = "left";
}
const cards = CARDS.map((c, k) => {
  const x = [250, 540, 830][k];
  const root = grp("cards", x, 1060 + 205), g = new THREE.Group(); root.add(g); g.position.y = 205;
  const sh = shadow(300, 60); sh.position.set(0, -6, -40); root.add(sh);
  const { cv, ctx, tex } = canvasTex(460, 820);
  const face = new THREE.MeshStandardMaterial({ map: tex, roughness: 0.38, metalness: 0, alphaTest: 0.5 });
  const edge = gloss(c[2] === "flop" ? "#2d2e33" : "#B65BF0", { roughness: 0.35 });
  g.add(new THREE.Mesh(cardBody(), edge));
  const f = new THREE.Mesh(new THREE.PlaneGeometry(230, 410), face); f.position.z = 9.2; g.add(f);
  return { root, g, sh, ctx, tex, def: c };
});

// ---------------------------------------------------------------- end card: WRAPPED keycaps, a 3D comment bubble
const keys = [..."WRAPPED"].map((ch, i) => {
  const root = grp("keys", 540 + (i - 3) * 112, 702), g = new THREE.Group(); root.add(g);
  g.add(new THREE.Mesh(rbox(100, 100, 48, 20), M.white));
  const l = new THREE.Mesh(glyphGeo("bebas", ch, 64, 10, 2.5), M.pink); l.position.z = 29; g.add(l);
  return { root, g };
});
const bubble = (() => {
  const root = grp("keys", 900, 548), g = new THREE.Group(); root.add(g);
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

// ---------------------------------------------------------------- per-frame state
const show = (name, on) => groups[name].forEach((g) => (g.visible = on));
let lastT = -1;
const camEl = document.getElementById("cam");
function render(t) {
  if (t === lastT) return; lastT = t;
  if (window.gsap && camEl) {
    const gx = gsap.getProperty(camEl, "x"), gy = gsap.getProperty(camEl, "y"), gs = gsap.getProperty(camEl, "scale");
    canvas.style.transform = `translate(${gx}px, ${gy}px) scale(${gs})`;
  }
  const vGift = t < T.S2 || t >= T.tlp - 0.01, vCards = t >= T.S5 - 0.05 && t < T.S6, vKeys = t >= T.S7 && t < T.tlp;
  show("gift", vGift); show("cards", vCards); show("keys", vKeys);
  const out = (t1) => 1 - oCub(pr(t, t1 - 0.16, 0.16));

  if (vGift) {
    // theirs: on screen from frame one; swings away on "Instagram"; comes back for the loop
    const A = giftA;
    if (t < T.S2) {
      const sIn = lerp(1.12, 1, oExpo(pr(t, 0, 0.32))), ks = iCub(pr(t, T.t_ig - 0.08, 0.5));
      A.root.visible = ks < 1;
      A.root.position.set(wx(lerp(540, -320, ks)), wy(720 - 160 * Math.sin(Math.PI * ks * 0.8)), 0);
      A.g.rotation.set(0.32 + 0.04 * Math.sin(t * 1.3), 0.5 * Math.sin(Math.max(0, t - 0.3) * 1.6) * pr(t, 0.3, 0.6) - 1.2 * ks, 0.9 * ks);
      A.root.scale.setScalar(1.25 * (sIn + bump(t, T.t_gives, 0.06) + bump(t, T.t_wr, 0.12)));
      A.lid.position.y = BY + BH + 22 + 40 * Math.sin(Math.PI * pr(t, T.t_wr, 0.3));
      A.tagPiv.rotation.z = 0.15 * Math.sin(t * 3.1) * pr(t, 0, 0.5);
      A.sh.material.opacity = 1 - ks;
    } else {                                                          // loop: ends exactly on the frame-0 pose
      const k = pr(t, T.tlp, T.DUR - T.tlp);
      A.root.visible = true;
      A.root.position.set(wx(540), wy(720), 0);
      A.g.rotation.set(0.32, lerp(0.9, 0, oCub(k)), 0);
      A.root.scale.setScalar(1.25 * lerp(0.7, 1.12, oCub(k)));
      A.lid.position.y = BY + BH + 22; A.tagPiv.rotation.z = 0; A.sh.material.opacity = 1;
    }
    // yours: a flat box net folds itself into a gift on "build your own"
    const B = giftB, vb = t >= T.t_ig && t < T.S2;
    B.root.visible = vb;
    if (vb) {
      const kin = oBack(pr(t, T.t_ig, 0.35), 1.6), kf = ioCub(pr(t, T.t_build - 0.1, 0.75));
      B.root.scale.setScalar(Math.max(0.001, kin * lerp(0.85, 1.25, kf) * out(T.S2) * (1 + bump(t, T.t_own + 0.1, 0.1))));
      B.root.position.y = wy(lerp(800, 720, kf));
      B.g.rotation.set(lerp(1.05, 0.32, kf) + 0.03 * Math.sin(t * 1.5), lerp(0.6, -0.35, kf) + 0.2 * Math.sin(t * 1.2) + 2 * Math.PI * ioCub(pr(t, T.t_own + 0.05, 0.7)), 0);
      B.panels.forEach((p, i) => {
        const a = (Math.PI / 2) * (1 - oBack(pr(t, T.t_build - 0.05 + 0.12 * i, 0.32), 1.4));
        if (p.ax === "x") p.pv.rotation.x = p.s * a; else p.pv.rotation.z = p.s * a;
      });
      const kl = oBounce(pr(t, T.t_build + 0.5, 0.4));
      B.lid.visible = t >= T.t_build + 0.5; B.lid.position.y = BY + BH + 22 + 520 * (1 - kl);
      const kr = oCub(pr(t, T.t_own - 0.05, 0.3));
      B.ribBody.visible = B.ribLid.visible = kr > 0.001;
      B.ribBody.scale.set(1, Math.max(0.001, kr), 1); B.ribLid.scale.set(1, Math.max(0.001, kr), 1);
      const kb = oBack(pr(t, T.t_own + 0.1, 0.35), 2.6);
      B.bw.visible = kb > 0.001; B.bw.scale.setScalar(Math.max(0.001, kb));
      const kt = oBack(pr(t, T.t_own + 0.2, 0.4), 2);
      B.tagPiv.visible = kt > 0.001; B.tagPiv.scale.setScalar(Math.max(0.001, kt)); B.tagPiv.rotation.z = 0.25 * Math.sin((t - T.t_own) * 5) * Math.exp(-2 * Math.max(0, t - T.t_own - 0.2));
      B.sh.material.opacity = kin * out(T.S2);
    }
  }
  if (vCards) cards.forEach((c, k) => {
    const te = T.t_c[k], a = oBack(pr(t, te, 0.5), 1.4);
    c.root.visible = t >= te;
    let y = lerp(420, 0, oCub(pr(t, te, 0.4))) + 6 * Math.sin(t * 2.2 + k) * pr(t, te + 0.5, 0.3);
    let rx = 0.08 * Math.sin(t * 1.1 + k), ry = lerp(Math.PI * 1.5, 0, a) + 0.14 * Math.sin(t * 1.3 + k);
    if (k === 2) {                                                    // the flop flops over onto its back
      const kf = oBounce(pr(t, T.t_flop + 0.15, 0.6));
      rx = lerp(rx, -1.32, kf) + rattle(t, T.t_flop + 0.75, 0.05, 0.4, 30);
      ry = lerp(ry, 0.15, kf);
    } else y += 40 * Math.sin(Math.PI * pr(t, T.t_flop + 0.25, 0.3));   // the other two jump at the thud
    c.g.parent.position.y = wy(1265) + y;
    c.g.parent.rotation.x = rx; c.g.rotation.y = ry;
    c.root.scale.setScalar(Math.max(0.001, lerp(0.6, 1, a) * out(T.S6) * (1 + bump(t, te + 0.35, 0.06))));
    c.sh.material.opacity = pr(t, te + 0.2, 0.3) * out(T.S6);
  });
  if (vKeys) {
    const o = 1 - oCub(pr(t, T.tlp - 0.12, 0.1));
    keys.forEach((k, i) => {
      const te = T.t_wd + 0.06 * i, a = pr(t, te, 0.22), tw = T.t_wd + 0.45 + 0.05 * i;
      k.root.visible = t >= te;
      k.g.position.set(0, 26 * Math.sin(Math.PI * pr(t, tw, 0.3)) + 4 * Math.sin(t * 2.2 + i), lerp(320, 0, oCub(a)) - 20 * Math.sin(Math.PI * pr(t, te + 0.2, 0.14)));
      k.g.rotation.set(0.22 + 0.04 * Math.sin(t * 1.7 + i), 0.12 * Math.sin(t * 1.3 + i * 0.7), 0);
      k.g.scale.setScalar(lerp(1.4, 1, oBack(a, 2)) * o);
    });
    const kb = oBack(pr(t, T.t_wd + 0.5, 0.4), 2.4);
    bubble.root.visible = t >= T.t_wd + 0.5;
    bubble.g.position.y = lerp(-80, 0, kb) + 8 * Math.sin(t * 2.6);
    bubble.g.rotation.set(0.1, 0.35 * Math.sin(t * 1.4), 0.05 * Math.sin(t * 2));
    bubble.g.scale.setScalar(lerp(0.4, 1, kb) * o);
    bubble.badge.scale.setScalar(Math.max(0.001, oBack(pr(t, T.t_pr - 0.2, 0.3), 2.5)));
  }
  if (vGift || vCards || vKeys) R.render(scene, cam); else R.clear();
}

// ---------------------------------------------------------------- wiring
async function build() {
  await Promise.all([document.fonts.load("150px Bebas"), document.fonts.load("700 34px Poppins"), document.fonts.load("600 24px Poppins")]);
  cards.forEach((c) => { drawWrap(c.ctx, c.def); c.tex.needsUpdate = true; });
  R.compile(scene, cam);
  window.__render3d = (t) => { lastT = -1; render(t); };
  window.addEventListener("hf-seek", (e) => render(e.detail.time));
  const tl = window.__timelines && window.__timelines.main;
  if (tl) tl.eventCallback("onUpdate", () => render(tl.time()));
  lastT = -1; render(window.__hfThreeTime || (tl ? tl.time() : 0));
}
window.__hf = window.__hf || {}; window.__hf.buildReady = window.__hf.buildReady || {};
window.__hf.buildReady["three3d"] = build();
