// Creator Reset Day 2, concept A: the 3D layer (three.js 0.180, local vendor copy). The hook gift (it turns out empty),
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
const PINK = "#F343A2", LIME = "#CCFB79", HOT = "#E240C7";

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

// ---------------------------------------------------------------- the gift (theirs): on "Instagram doesn't" it is empty
const BW = 300, BH = 240, BY = -150;            // body width/depth, height, bottom y
function tagMesh(draw) {
  const { ctx, tex } = canvasTex(240, 300);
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
  g.userData = { ctx, tex }; return g;
}
function drawTagBase(ctx) { rr(ctx, 0, 0, 240, 300, 36); ctx.fillStyle = "#ffffff"; ctx.fill(); }
function drawSpotifyTag(ctx, img) { // the Spotify logo (owner-approved for this reel) on the gift tag
  drawTagBase(ctx); ctx.drawImage(img, 30, 60, 180, 180);
}
function drawMusicTag(ctx) {        // fallback: a generic music tag (two notes)
  rr(ctx, 0, 0, 240, 300, 36); ctx.fillStyle = "#ffffff"; ctx.fill();
  ctx.fillStyle = "#1A1020"; ctx.strokeStyle = "#1A1020"; ctx.lineWidth = 14; ctx.lineCap = "round";
  ctx.beginPath(); ctx.ellipse(82, 210, 26, 20, -0.4, 0, Math.PI * 2); ctx.fill();
  ctx.beginPath(); ctx.ellipse(168, 186, 26, 20, -0.4, 0, Math.PI * 2); ctx.fill();
  ctx.beginPath(); ctx.moveTo(104, 204); ctx.lineTo(104, 112); ctx.lineTo(190, 92); ctx.lineTo(190, 180); ctx.stroke();
  ctx.lineWidth = 20; ctx.beginPath(); ctx.moveTo(104, 120); ctx.lineTo(190, 100); ctx.stroke();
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
const gift = (() => {
  const root = grp("gift", 540, 720), g = new THREE.Group(); root.add(g);
  const sh = shadow(520, 120); sh.position.set(0, -200, -60); root.add(sh);
  const body = new THREE.Group(); g.add(body);
  const b = new THREE.Mesh(rbox(BW, BH, BW, 18), M.white); b.position.y = BY + BH / 2; body.add(b);
  const ribBody = ribbons(M.ink, BH + 2, BY + BH / 2, BW + 6); body.add(ribBody);
  // the opening you see once the lid is off: a dark well with a lip
  const well = new THREE.Mesh(new THREE.PlaneGeometry(BW - 36, BW - 36), new THREE.MeshBasicMaterial({ color: new THREE.Color("#2a2030") }));
  well.rotation.x = -Math.PI / 2; well.position.y = BY + BH + 1.5; body.add(well);
  const lid = new THREE.Group(); g.add(lid);
  lid.add(new THREE.Mesh(rbox(BW + 26, 64, BW + 26, 16), M.white));
  lid.add(ribbons(M.ink, 66, 0, BW + 30));
  const bw = bow(M.ink); bw.position.y = 44; lid.add(bw);
  lid.position.y = BY + BH + 22;
  const tag = tagMesh(drawTagBase); const tagPiv = new THREE.Group(); tagPiv.position.set(120, BY + BH + 30, BW / 2 + 30); tagPiv.add(tag); tag.position.y = -80; g.add(tagPiv);
  return { root, g, sh, body, well, lid, tagPiv, tag };
})();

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
  const vGift = t < T.t_so || t >= T.tlp - 0.01, vKeys = t >= T.S6 && t < T.tlp;
  show("gift", vGift); show("keys", vKeys);
  if (vGift) {
    const A = gift;
    if (t < T.tlp - 0.01) {
      const sIn = lerp(1.12, 1, oExpo(pr(t, 0, 0.32)));
      const kLid = pr(t, T.t_ig + 0.02, 0.5), kTilt = ioCub(pr(t, T.t_ig + 0.1, 0.45));
      const kDef = pr(t, T.t_dn + 0.05, 0.7), kOut = iCub(pr(t, T.t_so - 0.52, 0.42));
      A.root.position.set(wx(540), wy(720 + 620 * kOut), 0);
      A.g.rotation.set(lerp(0.32, 0.95, kTilt) + 0.04 * Math.sin(t * 1.3),
        0.5 * Math.sin(Math.max(0, t - 0.3) * 1.6) * pr(t, 0.3, 0.6) * (1 - kTilt) + 0.25 * kTilt, rattle(t, T.t_dn + 0.05, 0.06, 0.5, 34));
      A.root.scale.setScalar(Math.max(0.001, 1.25 * (sIn + bump(t, T.t_gives, 0.06) + bump(t, T.t_wr, 0.12)) * (1 - 0.6 * kOut)));
      // the lid pops off and flies away; the empty well shows
      A.lid.position.set(lerp(0, 380, oCub(kLid)), BY + BH + 22 + 40 * Math.sin(Math.PI * pr(t, T.t_wr, 0.3)) + 900 * oCub(kLid), 0);
      A.lid.rotation.set(-1.2 * kLid, 0, -2.2 * oCub(kLid));
      A.lid.visible = kLid < 0.98;
      A.well.visible = t > T.t_ig;
      // it deflates: squashes down and spreads, with a wobble
      const sq = oBack(kDef, 1.2), wob = 0.06 * Math.sin((t - T.t_dn) * 22) * Math.exp(-4 * Math.max(0, t - T.t_dn - 0.1)) * (kDef > 0 ? 1 : 0);
      A.body.scale.set(1 + 0.22 * sq + wob, Math.max(0.05, 1 - 0.55 * sq - wob), 1 + 0.22 * sq + wob);
      A.body.position.y = BY * 0.55 * sq;
      A.tagPiv.visible = kDef < 0.4;
      A.tagPiv.rotation.z = 0.15 * Math.sin(t * 3.1) * pr(t, 0, 0.5) + 0.8 * kTilt;
      A.sh.material.opacity = 1 - kOut;
    } else {                                                          // loop: ends exactly on the frame-0 pose
      const k = pr(t, T.tlp, T.DUR - T.tlp);
      A.root.position.set(wx(540), wy(720), 0);
      A.g.rotation.set(0.32, lerp(0.9, 0, oCub(k)), 0);
      A.root.scale.setScalar(1.25 * lerp(0.7, 1.12, oCub(k)));
      A.lid.position.set(0, BY + BH + 22, 0); A.lid.rotation.set(0, 0, 0); A.lid.visible = true; A.well.visible = false;
      A.body.scale.set(1, 1, 1); A.body.position.y = 0;
      A.tagPiv.visible = true; A.tagPiv.rotation.z = 0; A.sh.material.opacity = 1;
    }
  }
  if (vKeys) {
    const o = 1 - oCub(pr(t, T.tlp - 0.12, 0.1));
    keys.forEach((k, i) => {
      const te = T.t_wd + 0.06 * i, a = pr(t, te, 0.22), tw = T.t_wd + 0.45 + 0.05 * i;
      k.root.visible = t >= te;
      k.g.position.set(0, 26 * Math.sin(Math.PI * pr(t, tw, 0.3)) + 4 * Math.sin(t * 2.2 + i), lerp(320, 0, oCub(a)) - 20 * Math.sin(Math.PI * pr(t, te + 0.2, 0.14)));
      k.g.rotation.set(0.22 + 0.04 * Math.sin(t * 1.7 + i), 0.12 * Math.sin(t * 1.3 + i * 0.7), 0);
      k.g.scale.setScalar(Math.max(0.001, lerp(1.4, 1, oBack(a, 2)) * o));
    });
    const kb = oBack(pr(t, T.t_wd + 0.5, 0.4), 2.4);
    bubble.root.visible = t >= T.t_wd + 0.5;
    bubble.g.position.y = lerp(-80, 0, kb) + 8 * Math.sin(t * 2.6);
    bubble.g.rotation.set(0.1, 0.35 * Math.sin(t * 1.4), 0.05 * Math.sin(t * 2));
    bubble.g.scale.setScalar(Math.max(0.001, lerp(0.4, 1, kb) * o));
    bubble.badge.scale.setScalar(Math.max(0.001, oBack(pr(t, T.t_pr - 0.2, 0.3), 2.5)));
  }
  if (vGift || vKeys) R.render(scene, cam); else R.clear();
}

// ---------------------------------------------------------------- wiring
async function build() {
  await new Promise((res) => {
    const img = new Image(); img.onload = () => { drawSpotifyTag(gift.tag.userData.ctx, img); gift.tag.userData.tex.needsUpdate = true; res(); };
    img.onerror = () => { drawMusicTag(gift.tag.userData.ctx); gift.tag.userData.tex.needsUpdate = true; res(); }; img.src = "assets/img/spotify_disc.png";
  });
  R.compile(scene, cam);
  window.__render3d = (t) => { lastT = -1; render(t); };
  window.addEventListener("hf-seek", (e) => render(e.detail.time));
  const tl = window.__timelines && window.__timelines.main;
  if (tl) tl.eventCallback("onUpdate", () => render(tl.time()));
  lastT = -1; render(window.__hfThreeTime || (tl ? tl.time() : 0));
}
window.__hf = window.__hf || {}; window.__hf.buildReady = window.__hf.buildReady || {};
window.__hf.buildReady["three3d"] = build();
