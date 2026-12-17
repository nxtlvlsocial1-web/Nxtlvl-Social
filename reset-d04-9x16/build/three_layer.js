// Creator Reset Day 4: the 3D layer (three.js 0.180, local vendor copy). The reel card that splits into a chain of three
// (hook + proof), and the SERIES keycaps + comment bubble (end card). Built on Day 2's layer.
// Deterministic: every frame is drawn from the reel time only (hf-seek / the GSAP timeline), never from a clock.
// Screen space: 1 world unit = 1 px on the 1080x1920 frame at z = 0; wx/wy map frame pixels to world space.
import * as THREE from "three";
import { RoundedBoxGeometry } from "three/addons/RoundedBoxGeometry.js";
import { RoomEnvironment } from "three/addons/RoomEnvironment.js";
import { SVGLoader } from "three/addons/SVGLoader.js";

const T = window.__T, G = window.__G;
const W = 1080, H = 1920, D = 2600;
const PINK = "#FD0B68", LIME = "#CCFB79";

const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const pr = (t, t0, d) => clamp((t - t0) / d);
const oBack = (x, s = 1.7) => { x = clamp(x); return 1 + (s + 1) * (x - 1) ** 3 + s * (x - 1) ** 2; };
const oCub = (x) => 1 - (1 - clamp(x)) ** 3;
const ioCub = (x) => { x = clamp(x); return x < 0.5 ? 4 * x * x * x : 1 - (-2 * x + 2) ** 3 / 2; };
const oExpo = (x) => { x = clamp(x); return x >= 1 ? 1 : 1 - 2 ** (-10 * x); };
const lerp = (a, b, x) => a + (b - a) * x;
const bump = (t, t0, amp = 1, dec = 7) => { const x = t - t0; return x < 0 ? 0 : amp * Math.min(1, x / 0.05) * Math.exp(-dec * Math.max(0, x - 0.05)); };
const rattle = (t, t0, amp, dur = 0.6, f = 42) => (t < t0 || t > t0 + dur) ? 0 : amp * Math.sin((t - t0) * f) * (1 - (t - t0) / dur);
const wx = (x) => x - 540, wy = (y) => 960 - y;

function makeRenderer(canvas, w, h) {
  const r = new THREE.WebGLRenderer({ canvas, alpha: true, antialias: true, preserveDrawingBuffer: true, powerPreference: "high-performance" });
  r.setPixelRatio(1); r.setSize(w, h, false);
  r.outputColorSpace = THREE.SRGBColorSpace;
  r.toneMapping = THREE.NeutralToneMapping; r.toneMappingExposure = 1.0;
  r.setClearColor(0x000000, 0);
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
const gloss = (c, o = {}) => new THREE.MeshPhysicalMaterial({ color: new THREE.Color(c), roughness: 0.3, metalness: 0, clearcoat: 1, clearcoatRoughness: 0.08, ...o });
const M = {
  pink: gloss(PINK), lime: gloss(LIME, { roughness: 0.32 }), white: gloss("#ffffff", { roughness: 0.38, clearcoat: 0.7 }),
  ink: gloss("#1c1d21", { roughness: 0.32 }), edge: gloss("#B65BF0", { roughness: 0.35 }),
};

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
  g.addColorStop(0, "rgba(60,20,35,.5)"); g.addColorStop(0.55, "rgba(60,20,35,.16)"); g.addColorStop(1, "rgba(60,20,35,0)");
  ctx.fillStyle = g; ctx.fillRect(0, 0, 256, 256); return tex;
})();
function shadow(w, h) {
  const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ map: shadowTex, transparent: true, depthWrite: false, toneMapped: false }));
  m.renderOrder = -2; return m;
}
function rr(ctx, x, y, w, h, r) { ctx.beginPath(); ctx.roundRect(x, y, w, h, r); }

const canvas = document.getElementById("gl3d");
const R = makeRenderer(canvas, W, H);
const scene = new THREE.Scene(); lightUp(scene, R);
const cam = camFor(W, H);
const groups = {};
function grp(name, x, y, parent = scene) { const g = new THREE.Group(); g.position.set(wx(x), wy(y), 0); parent.add(g); (groups[name] = groups[name] || []).push(g); return g; }

// ---------------------------------------------------------------- reel cards (hook + proof)
const CW = 226, CH = 406;
const cardGeo = (() => {
  const w = CW, h = CH, r = 26, s = new THREE.Shape();
  s.moveTo(-w / 2 + r, -h / 2); s.lineTo(w / 2 - r, -h / 2); s.quadraticCurveTo(w / 2, -h / 2, w / 2, -h / 2 + r);
  s.lineTo(w / 2, h / 2 - r); s.quadraticCurveTo(w / 2, h / 2, w / 2 - r, h / 2); s.lineTo(-w / 2 + r, h / 2);
  s.quadraticCurveTo(-w / 2, h / 2, -w / 2, h / 2 - r); s.lineTo(-w / 2, -h / 2 + r); s.quadraticCurveTo(-w / 2, -h / 2, -w / 2 + r, -h / 2);
  const geo = new THREE.ExtrudeGeometry(s, { depth: 16, bevelEnabled: true, bevelThickness: 3, bevelSize: 3, bevelSegments: 3, curveSegments: 16 });
  geo.center(); return geo;
})();
function drawCard(ctx, label) {
  ctx.clearRect(0, 0, 460, 820);
  rr(ctx, 2, 2, 456, 816, 54);
  const g = ctx.createLinearGradient(40, 0, 420, 820);
  g.addColorStop(0, "#7B3FF2"); g.addColorStop(0.45, "#D93BE0"); g.addColorStop(0.75, "#FD0B68"); g.addColorStop(1, "#FF8A5C");
  ctx.fillStyle = g; ctx.fill();
  ctx.save(); ctx.clip();
  for (const [x, y, rad, c] of [[90, 160, 220, "rgba(255,255,255,.28)"], [380, 560, 260, "rgba(204,251,121,.40)"], [150, 760, 200, "rgba(255,255,255,.18)"]]) {
    const bg = ctx.createRadialGradient(x, y, 0, x, y, rad); bg.addColorStop(0, c); bg.addColorStop(1, "rgba(255,255,255,0)");
    ctx.fillStyle = bg; ctx.fillRect(0, 0, 460, 820);
  }
  ctx.restore();
  ctx.lineWidth = 8; ctx.strokeStyle = "rgba(255,255,255,.7)"; rr(ctx, 4, 4, 452, 812, 52); ctx.stroke();
  ctx.fillStyle = "rgba(255,255,255,.95)";                    // play button
  rr(ctx, 150, 270, 160, 160, 46); ctx.lineWidth = 14; ctx.strokeStyle = "#fff"; ctx.stroke();
  ctx.beginPath(); ctx.moveTo(206, 312); ctx.lineTo(262, 350); ctx.lineTo(206, 388); ctx.closePath(); ctx.fill();
  ctx.fillStyle = "rgba(255,255,255,.55)";                    // a caption bar and the progress line
  rr(ctx, 40, 640, 260, 22, 11); ctx.fill(); rr(ctx, 40, 680, 190, 22, 11); ctx.fill();
  rr(ctx, 0, 790, 460, 12, 0); ctx.fill();
  if (label) {
    rr(ctx, 40, 40, 200, 74, 37); ctx.fillStyle = "#101111"; ctx.fill();
    ctx.fillStyle = LIME; ctx.font = "700 40px Poppins"; ctx.textAlign = "center"; ctx.textBaseline = "middle";
    ctx.fillText(label, 140, 79); ctx.textAlign = "left";
  }
}
const chain = grp("chain", 540, 720);
const XS = [-300, 0, 300];
const cards = [0, 1, 2].map((i) => {
  const root = new THREE.Group(); chain.add(root);
  const g = new THREE.Group(); root.add(g);
  g.add(new THREE.Mesh(cardGeo, M.edge));
  const mk = (label) => {
    const { ctx, tex } = canvasTex(460, 820);
    const m = new THREE.Mesh(new THREE.PlaneGeometry(CW, CH), new THREE.MeshStandardMaterial({ map: tex, roughness: 0.38, alphaTest: 0.5 }));
    m.position.z = 11.2; g.add(m); return { m, ctx, tex, label };
  };
  const plain = mk(null), lab = mk(`${i + 1}/3`);
  const sh = shadow(320, 70); sh.position.set(0, -CH / 2 - 26, -40); root.add(sh);
  return { root, g, plain, lab, sh };
});
function linkPair() {
  const g = new THREE.Group();
  const a = new THREE.Mesh(new THREE.TorusGeometry(30, 10, 20, 48), M.pink); a.scale.set(1.45, 0.85, 1); a.position.x = -24; g.add(a);
  const b = new THREE.Mesh(new THREE.TorusGeometry(30, 10, 20, 48), M.lime); b.scale.set(1.45, 0.85, 1); b.rotation.x = Math.PI / 2; b.position.x = 24; g.add(b);
  chain.add(g); return g;
}
const links = [linkPair(), linkPair()];
links[0].position.x = -150; links[1].position.x = 150;

// ---------------------------------------------------------------- end card: SERIES keycaps, a 3D comment bubble
const keys = [..."SERIES"].map((ch, i) => {
  const root = grp("keys", 540 + (i - 2.5) * 118, 707), g = new THREE.Group(); root.add(g);
  g.add(new THREE.Mesh(rbox(106, 106, 50, 22), M.white));
  const l = new THREE.Mesh(glyphGeo("bebas", ch, 66, 10, 2.5), M.pink); l.position.z = 30; g.add(l);
  return { root, g };
});
const bubble = (() => {
  const root = grp("keys", 940, 560), g = new THREE.Group(); root.add(g);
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
  const loop = t >= T.tlp - 0.01;
  const vChain = t < T.S3 || loop, vKeys = t >= T.S6 && !loop;
  show("chain", vChain); show("keys", vKeys);

  if (vChain && !loop) {
    // the chain: one card -> three, then it moves under the quote card and leaves at S3
    const kS2 = ioCub(pr(t, T.S2 - 0.05, 0.55));
    const out = 1 - oCub(pr(t, T.S3 - 0.2, 0.2));
    chain.position.set(0, wy(lerp(720, 1300, kS2)), 0);
    chain.scale.setScalar(Math.max(0.001, lerp(1, 0.55, kS2) * out));
    chain.rotation.set(0.06 * Math.sin(t * 0.9), 0.12 * Math.sin(t * 0.7) * (1 - kS2 * 0.6), 0);
    const ks = oBack(pr(t, T.t_one - 0.06, 0.5), 1.5);
    cards.forEach((c, i) => {
      const pre = t < T.t_one - 0.06;
      c.root.visible = i === 1 || !pre;
      // before the split the middle card is the one card, big and close; it hands over to the three at the split
      const sc = pre ? 1.3 * (lerp(1.1, 1, oExpo(pr(t, 0, 0.32))) + bump(t, T.t_st, 0.05) + bump(t, T.t_jd, 0.04)) : lerp(1.3, 0.92, ks);
      const x = pre ? 0 : lerp(0, XS[i], ks);
      const hop = 70 * Math.sin(Math.PI * pr(t, T.t_rk + 0.1 * i, 0.32)) + 40 * Math.sin(Math.PI * pr(t, T.t_sq + 0.3, 0.3));
      c.root.position.set(x, 6 * Math.sin(t * 2.1 + i) + hop, pre ? 0 : -20 * Math.abs(i - 1) * (1 - ks));
      c.root.scale.setScalar(Math.max(0.001, sc));
      c.g.rotation.set(0.05 * Math.sin(t * 1.3 + i), pre ? 0.28 * Math.sin(t * 1.4) : lerp(0, (i - 1) * -0.18, ks) + 0.1 * Math.sin(t * 1.2 + i) + 2 * Math.PI * ioCub(pr(t, T.t_one - 0.06, 0.55)) * (i === 1 ? 0 : 1), 0);
      c.plain.m.visible = pre; c.lab.m.visible = !pre;
      c.sh.material.opacity = 1 - kS2;
    });
    links.forEach((l, i) => {
      const te = i === 0 ? T.t_at : T.t_tm, a = oBack(pr(t, te - 0.04, 0.3), 2.4);
      l.visible = t >= te - 0.04;
      l.scale.setScalar(Math.max(0.001, a * (1 + bump(t, te + 0.25, 0.15))));
      l.rotation.set(rattle(t, te + 0.1, 0.4, 0.5), 0.4 * Math.sin(t * 2 + i) + rattle(t, te + 0.1, 0.5, 0.5, 30), rattle(t, te + 0.1, 0.3, 0.5, 36));
      l.position.y = 30 * Math.sin(Math.PI * pr(t, T.t_rk + 0.05 + 0.1 * i, 0.32));
    });
  } else if (loop) {
    // loop: the one card returns to its frame-0 pose
    const k = pr(t, T.tlp, T.DUR - T.tlp);
    chain.position.set(0, wy(720), 0); chain.scale.setScalar(1); chain.rotation.set(0.06 * Math.sin(t * 0.9), 0, 0);
    cards.forEach((c, i) => {
      c.root.visible = i === 1;
      c.root.position.set(0, 0, 0); c.root.scale.setScalar(1.3 * lerp(0.7, 1.1, oCub(k)));
      c.g.rotation.set(0, lerp(0.9, 0.28 * Math.sin(t * 1.4), oCub(k)), 0);
      c.plain.m.visible = true; c.lab.m.visible = false; c.sh.material.opacity = 1;
    });
    links.forEach((l) => (l.visible = false));
  }
  if (vKeys) {
    keys.forEach((k, i) => {
      const te = T.t_sr - 0.12 + 0.06 * i, a = pr(t, te, 0.22), tw = T.t_sr + 0.4 + 0.05 * i;
      k.root.visible = t >= te;
      k.g.position.set(0, 26 * Math.sin(Math.PI * pr(t, tw, 0.3)) + 4 * Math.sin(t * 2.2 + i), lerp(320, 0, oCub(a)) - 20 * Math.sin(Math.PI * pr(t, te + 0.2, 0.14)));
      k.g.rotation.set(0.22 + 0.04 * Math.sin(t * 1.7 + i), 0.12 * Math.sin(t * 1.3 + i * 0.7), 0);
      k.g.scale.setScalar(Math.max(0.001, lerp(1.4, 1, oBack(a, 2))));
    });
    const kb = oBack(pr(t, T.t_cm + 0.05, 0.4), 2.4);
    bubble.root.visible = t >= T.t_cm + 0.05;
    bubble.g.position.y = lerp(-80, 0, kb) + 8 * Math.sin(t * 2.6) + 30 * Math.sin(Math.PI * pr(t, T.t_sr + 0.4, 0.3));
    bubble.g.rotation.set(0.1, 0.35 * Math.sin(t * 1.4), 0.05 * Math.sin(t * 2));
    bubble.g.scale.setScalar(Math.max(0.001, lerp(0.4, 1, kb)));
    bubble.badge.scale.setScalar(Math.max(0.001, oBack(pr(t, T.t_sr + 0.3, 0.3), 2.5)));
  }
  if (vChain || vKeys) R.render(scene, cam); else R.clear();
}

async function build() {
  await Promise.all([document.fonts.load("700 40px Poppins"), document.fonts.load("150px Bebas")]);
  cards.forEach((c) => { for (const f of [c.plain, c.lab]) { drawCard(f.ctx, f.label); f.tex.needsUpdate = true; } });
  R.compile(scene, cam);
  window.__render3d = (t) => { lastT = -1; render(t); };
  window.addEventListener("hf-seek", (e) => render(e.detail.time));
  const tl = window.__timelines && window.__timelines.main;
  if (tl) tl.eventCallback("onUpdate", () => render(tl.time()));
  lastT = -1; render(window.__hfThreeTime || (tl ? tl.time() : 0));
}
window.__hf = window.__hf || {}; window.__hf.buildReady = window.__hf.buildReady || {};
window.__hf.buildReady["three3d"] = build();
