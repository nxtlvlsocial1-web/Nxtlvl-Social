// CUTS reel: the 3D layer (three.js, local vendor copy). The hero editing timeline (word clips with gaps between them),
// the lime blade that cuts the gaps out, the flying halves and shards, and the CUTS keycaps on the end card.
// Deterministic: every frame is drawn from the reel time only (hf-seek / the GSAP timeline), never from a clock.
// Screen space: 1 world unit = 1 px on the 1080x1920 frame at z = 0; wx/wy map frame pixels to world space.
import * as THREE from "three";
import { RoundedBoxGeometry } from "three/addons/RoundedBoxGeometry.js";
import { RoomEnvironment } from "three/addons/RoomEnvironment.js";
import { SVGLoader } from "three/addons/SVGLoader.js";

const T = window.__T, G = window.__G;
const W = 1080, H = 1920, D = 2600;
const FUCH = "#D8359A", LIME = "#D4F470", INK = "#0A140D", PAPER = "#F3F1EA";

const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const pr = (t, t0, d) => clamp((t - t0) / d);
const oBack = (x, s = 1.7) => { x = clamp(x); return 1 + (s + 1) * (x - 1) ** 3 + s * (x - 1) ** 2; };
const oCub = (x) => 1 - (1 - clamp(x)) ** 3;
const iCub = (x) => clamp(x) ** 3;
const ioCub = (x) => { x = clamp(x); return x < 0.5 ? 4 * x * x * x : 1 - (-2 * x + 2) ** 3 / 2; };
const oExpo = (x) => { x = clamp(x); return x >= 1 ? 1 : 1 - 2 ** (-10 * x); };
const lerp = (a, b, x) => a + (b - a) * x;
const bump = (t, t0, amp = 1, dec = 7) => { const x = t - t0; return x < 0 ? 0 : amp * Math.min(1, x / 0.05) * Math.exp(-dec * Math.max(0, x - 0.05)); };
const hash = (n) => { const s = Math.sin(n * 127.1 + 311.7) * 43758.5453; return s - Math.floor(s); };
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
  scene.environmentIntensity = 0.85;
  const key = new THREE.DirectionalLight(0xffffff, 2.3); key.position.set(-700, 1200, 1500); scene.add(key);
  const rim = new THREE.DirectionalLight(0xff7fc4, 1.6); rim.position.set(900, -300, 200); scene.add(rim);
  const lim = new THREE.DirectionalLight(0xe6ff9a, 0.9); lim.position.set(-900, -600, 400); scene.add(lim);
  scene.add(new THREE.HemisphereLight(0xffffff, 0x2a1a24, 0.6));
}
function camFor(w, h) {
  const c = new THREE.PerspectiveCamera(2 * Math.atan(h / 2 / D) * 180 / Math.PI, w / h, 10, 9000);
  c.position.set(0, 0, D); return c;
}
const gloss = (c, o = {}) => new THREE.MeshPhysicalMaterial({ color: new THREE.Color(c), roughness: 0.3, metalness: 0, clearcoat: 1, clearcoatRoughness: 0.08, ...o });
const M = {
  clip: gloss(PAPER, { roughness: 0.34, clearcoat: 0.8 }),
  blade: gloss(LIME, { roughness: 0.2, emissive: new THREE.Color(LIME), emissiveIntensity: 0.45 }),
  key: gloss("#ffffff", { roughness: 0.36, clearcoat: 0.8 }),
  fuch: gloss(FUCH, { roughness: 0.28 }), lime: gloss(LIME, { roughness: 0.3 }), white: gloss("#ffffff", { roughness: 0.4 }),
};
const GREY = new THREE.Color("#2B3A31"), FC = new THREE.Color(FUCH);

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
function rr(ctx, x, y, w, h, r) { ctx.beginPath(); ctx.roundRect(x, y, w, h, r); }
const glowTex = (() => {
  const { ctx, tex } = canvasTex(128, 512);
  const g = ctx.createRadialGradient(64, 256, 0, 64, 256, 250);
  g.addColorStop(0, "rgba(212,244,112,.95)"); g.addColorStop(0.3, "rgba(212,244,112,.35)"); g.addColorStop(1, "rgba(212,244,112,0)");
  ctx.fillStyle = g; ctx.fillRect(0, 0, 128, 512); return tex;
})();
const shadowTex = (() => {
  const { ctx, tex } = canvasTex(256, 256);
  const g = ctx.createRadialGradient(128, 128, 0, 128, 128, 128);
  g.addColorStop(0, "rgba(0,0,0,.55)"); g.addColorStop(0.55, "rgba(0,0,0,.18)"); g.addColorStop(1, "rgba(0,0,0,0)");
  ctx.fillStyle = g; ctx.fillRect(0, 0, 256, 256); return tex;
})();
const additive = (tex, w, h) => new THREE.Mesh(new THREE.PlaneGeometry(w, h),
  new THREE.MeshBasicMaterial({ map: tex, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, toneMapped: false }));

const canvas = document.getElementById("gl3d");
const R = makeRenderer(canvas, W, H);
const scene = new THREE.Scene(); lightUp(scene, R);
const cam = camFor(W, H);

// ---------------------------------------------------------------- the timeline
const CH = T.CH, CD = 58, GH = 160, GD = 42;
const WORDS = ["SO", "HERE'S", "THE", "TIP"];
const track = new THREE.Group(); scene.add(track);
const trackShadow = new THREE.Mesh(new THREE.PlaneGeometry(900, 120), new THREE.MeshBasicMaterial({ map: shadowTex, transparent: true, depthWrite: false, toneMapped: false }));
trackShadow.renderOrder = -2; scene.add(trackShadow);
function drawClip(ctx, w, word, seed) {
  const S = 2, cw = w * S, ch = (CH - 8) * S;
  ctx.clearRect(0, 0, cw, ch);
  ctx.fillStyle = PAPER; rr(ctx, 0, 0, cw, ch, 22); ctx.fill();
  let fs = 38;
  do { ctx.font = `800 ${fs * S}px Inter`; fs -= 1; } while (ctx.measureText(word).width > (w - 26) * S && fs > 18);
  ctx.fillStyle = INK; ctx.textBaseline = "top";
  ctx.fillText(word, 14 * S, 14 * S);
  ctx.fillStyle = "rgba(10,20,13,.85)";
  const n = Math.floor((w - 24) / 8);
  for (let k = 0; k < n; k++) {
    const h = (12 + 70 * Math.abs(Math.sin(k * 0.9 + seed)) * (0.5 + 0.5 * Math.sin(k / n * Math.PI))) * S;
    rr(ctx, (12 + k * 8) * S, 128 * S - h / 2, 4 * S, h, 2 * S); ctx.fill();
  }
  ctx.fillStyle = FUCH; rr(ctx, 0, ch - 6 * S, cw, 6 * S, 0); ctx.fill();
}
function drawGap(ctx, w, label) {
  const S = 2, cw = w * S, ch = (GH - 8) * S;
  ctx.clearRect(0, 0, cw, ch);
  ctx.save(); rr(ctx, 0, 0, cw, ch, 18); ctx.clip();
  ctx.strokeStyle = "rgba(255,255,255,.28)"; ctx.lineWidth = 5 * S;
  for (let k = -ch; k < cw + ch; k += 16 * S) { ctx.beginPath(); ctx.moveTo(k, ch); ctx.lineTo(k + ch, 0); ctx.stroke(); }
  ctx.restore();
  if (label) {
    ctx.save(); ctx.translate(cw / 2, ch / 2); ctx.rotate(-Math.PI / 2);
    ctx.fillStyle = "#fff"; ctx.font = `700 ${22 * S}px Mono`; ctx.textAlign = "center"; ctx.textBaseline = "middle";
    ctx.fillText(label, 0, 2 * S); ctx.restore();
  }
}
const ITEMS = [];
const order = ["g0", "c0", "g1", "c1", "g2", "c2", "g3", "c3"];
for (const k of order) {
  const isGap = k[0] === "g", i = +k[1];
  const w = isGap ? T.GW : T.CWS[i];
  const root = new THREE.Group(); track.add(root);
  const g = new THREE.Group(); root.add(g);
  const it = { k, isGap, i, w, root, g, faces: {} };
  if (!isGap) {
    g.add(new THREE.Mesh(rbox(w, CH, CD, 14), M.clip));
    const { ctx, tex, cv } = canvasTex(w * 2, (CH - 8) * 2);
    it.draw = () => { drawClip(ctx, w, WORDS[i], i * 1.7); tex.needsUpdate = true; };
    const f = new THREE.Mesh(new THREE.PlaneGeometry(w - 6, CH - 8), new THREE.MeshStandardMaterial({ map: tex, roughness: 0.42, transparent: true }));
    f.position.z = CD / 2 + 0.6; g.add(f);
  } else {
    it.mat = gloss("#2B3A31", { roughness: 0.4 });
    it.body = new THREE.Mesh(rbox(w, GH, GD, 12), it.mat); g.add(it.body);
    const labels = k === "g0" ? { BREATH: "BREATH", H: null } : { H: null, BREATH: "BREATH", UM: "UM", PAUSE: "PAUSE", RESTART: "RESTART" };
    for (const [name, lab] of Object.entries(labels)) {
      const { ctx, tex } = canvasTex(w * 2, (GH - 8) * 2);
      const f = new THREE.Mesh(new THREE.PlaneGeometry(w - 6, GH - 8), new THREE.MeshBasicMaterial({ map: tex, transparent: true, toneMapped: false }));
      f.position.z = GD / 2 + 0.6; g.add(f); f.visible = false;
      it.faces[name] = { f, draw: () => { drawGap(ctx, w, lab); tex.needsUpdate = true; } };
    }
    // the two halves that fly when it is cut, and shards
    it.halves = [-1, 1].map((s) => {
      const m = new THREE.Mesh(rbox(w / 2 - 3, GH, GD, 10), M.fuch); m.visible = false; track.add(m); return m;
    });
    it.shards = [...Array(7)].map((_, n) => {
      const m = new THREE.Mesh(new THREE.BoxGeometry(14, 14, 14), [M.lime, M.fuch, M.white][n % 3]); m.visible = false; track.add(m); return m;
    });
    // lime cut marks on both edges (from the blade sweep)
    it.marks = [-1, 1].map((s) => {
      const m = new THREE.Mesh(new THREE.BoxGeometry(6, GH + 30, GD + 8), M.blade); m.visible = false; root.add(m); m.position.x = s * (w / 2 + 1); return m;
    });
  }
  ITEMS.push(it);
}
const byK = Object.fromEntries(ITEMS.map((it) => [it.k, it]));
// seam glows at the joints between clips ("leave the words touching")
const seams = [0, 1, 2].map(() => { const m = additive(glowTex, 70, 320); m.visible = false; track.add(m); return m; });

// the blade: a slim lime bar with a glow
const blade = new THREE.Group(); scene.add(blade);
const bladeBar = new THREE.Mesh(rbox(16, 400, 16, 7), M.blade); blade.add(bladeBar);
const bladeGlow = additive(glowTex, 140, 560); bladeGlow.position.z = -10; blade.add(bladeGlow);

// ---------------------------------------------------------------- end card: CUTS keycaps
const KX = 172;
const keys = [..."CUTS"].map((ch, i) => {
  const root = new THREE.Group(); root.position.set(wx(540 + (i - 1.5) * KX), wy(846), 0); scene.add(root);
  const g = new THREE.Group(); root.add(g);
  g.add(new THREE.Mesh(rbox(150, 150, 64, 28), M.key));
  const l = new THREE.Mesh(glyphGeo("mono", ch, 74, 12, 2.5), M.fuch); l.position.z = 38; g.add(l);
  return { root, g };
});

// ---------------------------------------------------------------- per-frame state
const cutT = { g1: T.t_d1, g2: T.t_d2, g3: T.t_d3, g0: T.t_start + 0.06 };
function presence(t, loop) {
  const col = (tc) => 1 - ioCub(pr(t, tc + 0.12, 0.3));
  if (loop) return { g0: 0, g1: 1, g2: 1, g3: 1 };
  return { g0: t >= T.S7 ? col(cutT.g0) : 0, g1: col(cutT.g1), g2: col(cutT.g2), g3: col(cutT.g3) };
}
function layout(t, loop) {
  const p = presence(t, loop);
  let x = T.X0; const pos = {};
  for (const it of ITEMS) {
    const f = it.isGap ? p[it.k] : 1;
    pos[it.k] = { x: x + it.w * f / 2, f };
    x += (it.w + T.SP) * f;
  }
  return { pos, p };
}
function trackPose(t, loop) {
  if (loop) return { vis: true, y: T.TY1, dx: 0, s: lerp(0.7, 1, oBack(pr(t, T.tlp, 0.35), 2)) };
  if (t < T.S3) {
    const k2 = ioCub(pr(t, T.S2 - 0.05, 0.5));
    return { vis: t < T.S3 - 0.01, y: lerp(T.TY1, T.TY2, k2), dx: 0, s: lerp(1.1, 1, oExpo(pr(t, 0, 0.35))) * (1 - iCub(pr(t, T.S3 - 0.24, 0.22))) };
  }
  if (t >= T.S4 && t < T.S6) {
    return { vis: true, y: T.TY1 + lerp(260, 0, oCub(pr(t, T.S4, 0.45))), dx: 0, s: oBack(pr(t, T.S4, 0.4), 1.6) * (1 - iCub(pr(t, T.S6 - 0.24, 0.22))) };
  }
  if (t >= T.S7 && t < T.S8) {
    return { vis: true, y: T.TY1, dx: lerp(900, 0, oCub(pr(t, T.S7 + 0.05, 0.5))), s: 1 - iCub(pr(t, T.S8 - 0.24, 0.22)) };
  }
  return { vis: false };
}
function gapLabel(it, t, loop) {
  if (it.k === "g0") return "BREATH";
  if (loop || t < T.S2) return "H";
  if (it.k === "g1") return t >= T.t_br0 ? "BREATH" : "H";
  if (it.k === "g2") return t >= T.t_um0 ? "UM" : "H";
  return t >= T.S4 ? "RESTART" : t >= T.t_pa0 ? "PAUSE" : "H";
}
function gapActive(it, t) {   // S2: the gap being named lifts toward the camera
  const span = { g1: [T.t_br0, T.t_um0], g2: [T.t_um0, T.t_pa0], g3: [T.t_pa0, T.S3] }[it.k];
  if (!span || t < T.S2 || t >= T.S3) return 0;
  return oCub(pr(t, span[0] - 0.04, 0.22)) * (1 - oCub(pr(t, span[1] - 0.06, 0.2)));
}
function glitchOff(t, i) {
  const wins = [[T.S5 + 0.05, T.S5 + 0.35], [T.t_chop - 0.05, T.t_chop + 0.55]];
  for (const [a, b] of wins) if (t >= a && t < b) { const f = Math.floor(t * 15); return [(hash(f * 7 + i) - 0.5) * 34, (hash(f * 13 + i) - 0.5) * 18, (hash(f * 3 + i) - 0.5) * 0.16]; }
  return [0, 0, 0];
}

const show = (o, on) => (o.visible = on);
let lastT = -1;
const camEl = document.getElementById("cam");
function render(t) {
  if (t === lastT) return; lastT = t;
  if (window.gsap && camEl) {
    const gx = gsap.getProperty(camEl, "x"), gy = gsap.getProperty(camEl, "y");
    canvas.style.transform = `translate(${gx}px, ${gy}px)`;
  }
  const loop = t >= T.tlp - 0.01;
  const tt = loop ? 0 : t;                       // the loop shows the frame-0 state
  const pose = trackPose(t, loop);
  const vKeys = t >= T.S8 && !loop;
  track.visible = !!pose.vis; trackShadow.visible = !!pose.vis; blade.visible = false;
  keys.forEach((k) => (k.root.visible = vKeys));

  if (pose.vis) {
    const { pos } = layout(tt, loop);
    const s = Math.max(0.001, pose.s);
    track.position.set(pose.dx, wy(pose.y), 0);
    track.scale.setScalar(s);
    track.rotation.set(0.36 + 0.03 * Math.sin(t * 0.8), 0.07 * Math.sin(t * 0.55), 0);
    trackShadow.position.set(pose.dx, wy(pose.y + 150), -60); trackShadow.scale.set(s, s, 1);
    // pivot: the track's own centre, so the tilt and the scale read from the middle of the full-length track
    const cx = T.X0 + 398;
    const gapsLit = loop ? 0 : oCub(pr(tt, T.t_gaps - 0.02, 0.22));
    ITEMS.forEach((it, n) => {
      const P = pos[it.k];
      const [gx, gy, gr] = glitchOff(tt, n);
      it.root.position.set(P.x - cx + gx, gy, 0);
      it.g.rotation.set(0, 0, gr);
      it.g.position.set(0, 4 * Math.sin(t * 2 + n), 0);
      if (!it.isGap) return;
      const tc = cutT[it.k];
      const exists = (it.k === "g0") ? (tt >= T.S7 && tt < tc) : (tt < tc || loop);
      it.root.visible = exists;
      // colour: grey dead air until "gaps", then fuchsia (g0 is fuchsia from the start)
      const lit = it.k === "g0" ? 1 : gapsLit;
      it.mat.color.copy(GREY).lerp(FC, lit);
      const lab = gapLabel(it, tt, loop);
      for (const [name, f] of Object.entries(it.faces)) f.f.visible = name === lab;
      const act = gapActive(it, tt);
      const hop = loop ? 0 : 46 * Math.sin(Math.PI * pr(tt, T.t_gaps + 0.05 * (it.i - 1), 0.32));
      const g0pulse = it.k === "g0" ? 34 * Math.sin(Math.PI * pr(tt, T.t_first1 - 0.05, 0.32)) + 10 * Math.sin(t * 6) * (tt > T.t_first1 && tt < tc ? 1 : 0) : 0;
      it.g.position.set(0, hop + 18 * act + g0pulse, 50 * act);
      it.g.scale.setScalar(1 + 0.12 * act + bump(tt, T.t_gaps + 0.05 * (it.i - 1), 0.12));
      // cut marks: the blade sweep passes each gap at "cut them"
      const tm = T.t_cut0 + 0.06 + 0.32 * (P.x - T.X0) / 796;
      it.marks.forEach((m) => { m.visible = exists && it.k !== "g0" && tt >= tm && !loop; m.scale.y = oBack(pr(tt, tm, 0.2), 2.5) || 0.001; });
      // halves + shards after the cut
      const k = pr(tt, tc, 0.75), on = !loop && tt >= tc && k < 1;
      it.halves.forEach((h, j) => {
        const sgn = j ? 1 : -1;
        h.visible = on;
        if (!on) return;
        const e = oCub(k);
        h.position.set(P.x - cx + sgn * (it.w / 4 + 90 * e), 220 * e - 380 * k * k, 120 * e);
        h.rotation.set(-1.8 * e, sgn * 0.8 * e, sgn * 2.2 * e);
        h.scale.setScalar(Math.max(0.001, 1 - iCub(pr(tt, tc + 0.45, 0.3))));
      });
      it.shards.forEach((sh, j) => {
        sh.visible = on && k < 0.8;
        if (!sh.visible) return;
        const a = (j / 7) * Math.PI * 2 + 0.4, r = 140 + 80 * hash(j + it.i * 9), e = oExpo(k);
        sh.position.set(P.x - cx + Math.cos(a) * r * e, Math.sin(a) * r * e - 200 * k * k, 60 * e);
        sh.rotation.set(9 * k + j, 7 * k, 5 * k);
        sh.scale.setScalar(Math.max(0.001, 1 - k / 0.8));
      });
    });
    // seams flash lime when the words touch
    const clips = ["c0", "c1", "c2", "c3"].map((k) => pos[k]);
    seams.forEach((m, j) => {
      const a = clips[j], wA = T.CWS[j];
      const on = !loop && tt >= T.t_touch - 0.05 && tt < T.S5;
      m.visible = on;
      if (!on) return;
      m.position.set(a.x + wA / 2 + T.SP / 2 - cx, 0, 40);
      const b = bump(tt, T.t_touch + 0.08 * j, 1, 3.2);
      m.scale.set(0.6 + b * 0.8, 0.5 + b * 0.6, 1); m.material.opacity = Math.min(1, 0.25 + b);
    });
    // the blade: the sweep at "cut them", then a drop for every cut
    const drops = [["g1", cutT.g1], ["g2", cutT.g2], ["g3", cutT.g3], ["g0", cutT.g0]];
    const sw = pr(tt, T.t_cut0 - 0.06, 0.5);
    if (!loop && sw > 0 && sw < 1) {
      blade.visible = true;
      blade.position.set(pose.dx + lerp(-520, 520, ioCub(sw)), wy(pose.y) + 20 * Math.sin(sw * Math.PI), 120);
      blade.rotation.set(0, 0, lerp(0.5, -0.5, sw));
      blade.scale.setScalar(Math.min(1, sw * 6, (1 - sw) * 6));
    }
    for (const [gk, tc] of drops) {
      const k = pr(tt, tc - 0.14, 0.3);
      if (loop || k <= 0 || k >= 1) continue;
      blade.visible = true;
      const gx = pos[gk].x - cx;
      blade.position.set(pose.dx + gx, wy(pose.y) + lerp(360, -240, oCub(k / 0.5)), 120);
      blade.rotation.set(0, 0, 0.08);
      blade.scale.setScalar(Math.min(1, k * 8, (1 - k) * 4));
    }
  }

  if (vKeys) {
    keys.forEach((k, i) => {
      const te = T.t_cuts - 0.14 + 0.07 * i, a = pr(t, te, 0.24), tw = T.t_cuts + 0.45 + 0.05 * i;
      k.root.visible = t >= te;
      k.g.position.set(0, 26 * Math.sin(Math.PI * pr(t, tw, 0.3)) + 5 * Math.sin(t * 2.2 + i), lerp(340, 0, oCub(a)) - 24 * Math.sin(Math.PI * pr(t, te + 0.22, 0.14)));
      k.g.rotation.set(0.26 + 0.05 * Math.sin(t * 1.7 + i), 0.14 * Math.sin(t * 1.3 + i * 0.7), 0.03 * Math.sin(t * 1.1 + i));
      k.g.scale.setScalar(Math.max(0.001, lerp(1.5, 1, oBack(a, 2))));
    });
  }
  if (pose.vis || vKeys) R.render(scene, cam); else R.clear();
}

async function build() {
  await Promise.all([document.fonts.load("800 60px Inter"), document.fonts.load("700 38px Mono")]);
  ITEMS.forEach((it) => { if (it.draw) it.draw(); Object.values(it.faces).forEach((f) => f.draw()); });
  R.compile(scene, cam);
  window.__render3d = (t) => { lastT = -1; render(t); };
  window.addEventListener("hf-seek", (e) => render(e.detail.time));
  const tl = window.__timelines && window.__timelines.main;
  if (tl) tl.eventCallback("onUpdate", () => render(tl.time()));
  lastT = -1; render(window.__hfThreeTime || (tl ? tl.time() : 0));
}
window.__hf = window.__hf || {}; window.__hf.buildReady = window.__hf.buildReady || {};
window.__hf.buildReady["three3d"] = build();
