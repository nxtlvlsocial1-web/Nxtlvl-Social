// Story loop reel: the 3D layer (three.js 0.180, local vendor copy).
//   brain  the hook: a glowing wireframe brain that sparks pink
//   track  the infinity-loop road with four stations; the runner (Cree, a DOM image positioned from here) travels to each step;
//          station 4 gets a lock (DOM, positioned from here)
//   card   step 2: a face-down card with a pink "?"
//   keys   end card: LOOP keycaps
// Deterministic: every frame is drawn from the reel time only (hf-seek / the GSAP timeline), never from a clock.
// Screen space: 1 world unit = 1 px on the 1080x1920 frame at z = 0; wx/wy map frame pixels to world space.
// Times come from window.__T (written by build/generate.py), glyph outlines from window.__G (plan/glyphs.json).
import * as THREE from "three";
import { RoundedBoxGeometry } from "three/addons/RoundedBoxGeometry.js";
import { RoomEnvironment } from "three/addons/RoomEnvironment.js";
import { SVGLoader } from "three/addons/SVGLoader.js";

const T = window.__T, G = window.__G;
const W = 1080, H = 1920, D = 2600;
const PINK = new THREE.Color("#F343A2"), WHITE = new THREE.Color("#ffffff");

// ---------------------------------------------------------------- easing + helpers
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const pr = (t, t0, d) => clamp((t - t0) / d);
const oBack = (x, s = 1.7) => { x = clamp(x); return 1 + (s + 1) * (x - 1) ** 3 + s * (x - 1) ** 2; };
const oCub = (x) => 1 - (1 - clamp(x)) ** 3;
const iCub = (x) => clamp(x) ** 3;
const ioCub = (x) => { x = clamp(x); return x < 0.5 ? 4 * x * x * x : 1 - (-2 * x + 2) ** 3 / 2; };
const lerp = (a, b, x) => a + (b - a) * x;
const bump = (t, t0, amp = 1, dec = 7) => { const x = t - t0; return x < 0 ? 0 : amp * Math.min(1, x / 0.05) * Math.exp(-dec * Math.max(0, x - 0.05)); };
const rattle = (t, t0, amp, dur = 0.6, f = 42) => (t < t0 || t > t0 + dur) ? 0 : amp * Math.sin((t - t0) * f) * (1 - (t - t0) / dur);
const wx = (x) => x - 540, wy = (y) => 960 - y;
const PI = Math.PI;

// ---------------------------------------------------------------- renderer
const canvas = document.getElementById("gl3d");
const R = new THREE.WebGLRenderer({ canvas, alpha: true, antialias: true, preserveDrawingBuffer: true, powerPreference: "high-performance" });
R.setPixelRatio(Math.max(1, window.devicePixelRatio || 1)); R.setSize(W, H, false);
R.outputColorSpace = THREE.SRGBColorSpace; R.toneMapping = THREE.NeutralToneMapping; R.setClearColor(0x000000, 0);
const scene = new THREE.Scene();
{
  const pm = new THREE.PMREMGenerator(R);
  scene.environment = pm.fromScene(new RoomEnvironment(), 0.04).texture; scene.environmentIntensity = 0.8;
  const key = new THREE.DirectionalLight(0xffffff, 2.2); key.position.set(-700, 1100, 1500); scene.add(key);
  const rim = new THREE.DirectionalLight(0xff9ad6, 1.6); rim.position.set(900, 300, -300); scene.add(rim);
  scene.add(new THREE.HemisphereLight(0xffffff, 0x2a1020, 0.5));
}
const cam = new THREE.PerspectiveCamera(2 * Math.atan(H / 2 / D) * 180 / PI, W / H, 10, 9000); cam.position.set(0, 0, D);

// ---------------------------------------------------------------- materials, textures, geometry helpers
const basic = (c, o = {}) => new THREE.MeshBasicMaterial({ color: new THREE.Color(c), toneMapped: false, ...o });
const gloss = (c, o = {}) => new THREE.MeshPhysicalMaterial({ color: new THREE.Color(c), roughness: 0.3, clearcoat: 1, clearcoatRoughness: 0.08, ...o });
const M = { white: basic("#ffffff"), pink: basic("#F343A2"), dark: basic("#0b0a0d"), keyW: gloss("#ffffff", { roughness: 0.36 }), keyP: gloss("#F343A2"),
  cardBody: gloss("#151318", { roughness: 0.4, clearcoat: 0.6 }) };
function glowTex(r, g, b) {
  const cv = document.createElement("canvas"); cv.width = cv.height = 256; const ctx = cv.getContext("2d");
  const gr = ctx.createRadialGradient(128, 128, 0, 128, 128, 128);
  gr.addColorStop(0, `rgba(${r},${g},${b},.9)`); gr.addColorStop(0.35, `rgba(${r},${g},${b},.3)`); gr.addColorStop(1, `rgba(${r},${g},${b},0)`);
  ctx.fillStyle = gr; ctx.fillRect(0, 0, 256, 256);
  const tx = new THREE.CanvasTexture(cv); tx.colorSpace = THREE.SRGBColorSpace; return tx;
}
const GLOW_W = glowTex(255, 255, 255), GLOW_P = glowTex(245, 75, 168);
const halo = (tex, s, op = 1) => {
  const sp = new THREE.Sprite(new THREE.SpriteMaterial({ map: tex, transparent: true, opacity: op, depthWrite: false, blending: THREE.AdditiveBlending, toneMapped: false }));
  sp.scale.set(s, s, 1); return sp;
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
    depth, bevelEnabled: bevel > 0, bevelThickness: bevel, bevelSize: bevel * 0.6, bevelSegments: 3, curveSegments: 10 });
  geo.center(); geo.computeVertexNormals();
  return (geoCache[key] = geo);
}
const rbox = (w, h, d, r) => new RoundedBoxGeometry(w, h, d, 5, r);
function rrShape(w, h, r) {
  const s = new THREE.Shape(), x = -w / 2, y = -h / 2;
  s.moveTo(x + r, y); s.lineTo(x + w - r, y); s.quadraticCurveTo(x + w, y, x + w, y + r); s.lineTo(x + w, y + h - r);
  s.quadraticCurveTo(x + w, y + h, x + w - r, y + h); s.lineTo(x + r, y + h); s.quadraticCurveTo(x, y + h, x, y + h - r);
  s.lineTo(x, y + r); s.quadraticCurveTo(x, y, x + r, y); return s;
}
function frameGeo(w, h, r, t, d) {
  const s = rrShape(w, h, r), hole = rrShape(w - 2 * t, h - 2 * t, Math.max(2, r - t));
  s.holes.push(new THREE.Path(hole.getPoints(24)));
  const g = new THREE.ExtrudeGeometry(s, { depth: d, bevelEnabled: false, curveSegments: 12 }); g.translate(0, 0, -d / 2); return g;
}
const groups = {};
function grp(name, x, y) { const g = new THREE.Group(); g.position.set(wx(x), wy(y), 0); scene.add(g); groups[name] = g; return g; }
function screenOf(obj) {
  const v = new THREE.Vector3().setFromMatrixPosition(obj.matrixWorld).project(cam);
  return [(v.x + 1) / 2 * W, (1 - v.y) / 2 * H];
}

// ---------------------------------------------------------------- brain (hook)
const brain = (() => {
  const root = grp("brain", 540, 745), g = new THREE.Group(); root.add(g);
  function shaped(ws, hs) {
    const geo = new THREE.SphereGeometry(1, ws, hs), p = geo.attributes.position, v = new THREE.Vector3();
    for (let i = 0; i < p.count; i++) {
      v.fromBufferAttribute(p, i); const n = v.clone().normalize();
      let r = 1 + 0.075 * Math.sin(11 * n.x + 3 * Math.sin(7 * n.y)) * Math.cos(9 * n.y + 2 * n.z) + 0.045 * Math.sin(17 * n.z + 5 * n.x);
      r -= 0.2 * Math.exp(-((n.x / 0.09) ** 2)) * clamp((n.y + 0.4) * 2);        // the groove between the hemispheres
      v.copy(n).multiplyScalar(r); v.x *= 1.2; v.y *= n.y < -0.35 ? 0.78 : 0.95;
      p.setXYZ(i, v.x * 175, v.y * 175, v.z * 160);
    }
    geo.computeVertexNormals(); return geo;
  }
  const occ = new THREE.Mesh(shaped(80, 60), new THREE.MeshBasicMaterial({ color: 0x050406, polygonOffset: true, polygonOffsetFactor: 2, polygonOffsetUnits: 2 }));
  occ.scale.setScalar(0.985); g.add(occ);
  const wireMat = new THREE.LineBasicMaterial({ color: 0xffffff, transparent: true, opacity: 0.8, toneMapped: false });
  g.add(new THREE.LineSegments(new THREE.WireframeGeometry(shaped(44, 32)), wireMat));
  const glow = halo(GLOW_W, 760, 0.28); glow.position.z = -200; root.add(glow);
  const sparks = [];
  const rnd = ((s) => () => (s = (s * 9301 + 49297) % 233280) / 233280)(11);
  for (let i = 0; i < 22; i++) {
    const th = rnd() * PI * 2, ph = Math.acos(2 * rnd() - 1);
    const sp = new THREE.Group(); sp.position.set(Math.sin(ph) * Math.cos(th) * 205, Math.cos(ph) * 160, Math.sin(ph) * Math.sin(th) * 185);
    const dot = new THREE.Mesh(new THREE.SphereGeometry(6, 12, 8), M.pink); sp.add(dot);
    const h = halo(GLOW_P, 70, 1); sp.add(h); g.add(sp); sparks.push({ sp, ph: rnd() * 6, t0: rnd() });
  }
  return { root, g, wireMat, glow, sparks };
})();

// ---------------------------------------------------------------- the infinity track
const TILT = 0.95, TA = 345, TB = 2.0;
const lem = (th) => { const s = Math.sin(th), c = Math.cos(th), d = 1 + s * s; return new THREE.Vector3(TA * c / d, TA * TB * s * c / d, 8 * Math.sin(th)); };
const STH = [0.8 * PI, 1.25 * PI, 1.8 * PI, 2.25 * PI];
const track = (() => {
  const root = grp("track", 540, 880), g = new THREE.Group(); g.rotation.x = -TILT; root.add(g);
  const N = 720, Wd = 70, L = [], Rr = [], P = [];
  for (let i = 0; i < N; i++) {
    const th = (i / N) * PI * 2, p = lem(th), q = lem(th + 0.002), tg = q.clone().sub(p).normalize();
    const n = new THREE.Vector3(-tg.y, tg.x, 0);
    P.push(p); L.push(p.clone().addScaledVector(n, Wd / 2)); Rr.push(p.clone().addScaledVector(n, -Wd / 2));
  }
  const pos = [], idx = [];
  for (let i = 0; i < N; i++) { pos.push(L[i].x, L[i].y, L[i].z, Rr[i].x, Rr[i].y, Rr[i].z); const a = 2 * i, b = 2 * ((i + 1) % N); idx.push(a, b, a + 1, b, b + 1, a + 1); }
  const road = new THREE.BufferGeometry(); road.setAttribute("position", new THREE.Float32BufferAttribute(pos, 3)); road.setIndex(idx);
  g.add(new THREE.Mesh(road, new THREE.MeshBasicMaterial({ color: 0x0e0c11, side: THREE.DoubleSide })));
  const edgeGlow = new THREE.MeshBasicMaterial({ color: 0xffffff, transparent: true, opacity: 0.17, depthWrite: false, blending: THREE.AdditiveBlending, toneMapped: false });
  for (const side of [L, Rr]) {
    const curve = new THREE.CatmullRomCurve3(side.map((v) => v.clone().setZ(v.z + 1)), true);
    g.add(new THREE.Mesh(new THREE.TubeGeometry(curve, N, 2.8, 6, true), M.white));
    g.add(new THREE.Mesh(new THREE.TubeGeometry(curve, N / 2, 9, 6, true), edgeGlow));
  }
  const dash = new THREE.InstancedMesh(new THREE.BoxGeometry(16, 3.6, 1), basic("#ffffff", { transparent: true, opacity: 0.75 }), N / 12);
  const m4 = new THREE.Matrix4(), qq = new THREE.Quaternion(), one = new THREE.Vector3(1, 1, 1);
  for (let k = 0; k < N / 12; k++) {
    const i = k * 12, p = P[i], q = P[(i + 1) % N];
    qq.setFromAxisAngle(new THREE.Vector3(0, 0, 1), Math.atan2(q.y - p.y, q.x - p.x));
    m4.compose(p.clone().setZ(p.z + 1.5), qq, one); dash.setMatrixAt(k, m4);
  }
  g.add(dash);
  const stations = STH.map((th, i) => {
    const s = new THREE.Group(); s.position.copy(lem(th)).setZ(lem(th).z + 14); g.add(s);
    const up = new THREE.Group(); up.rotation.x = TILT; s.add(up);
    const lift = new THREE.Group(); lift.position.y = 34; up.add(lift);
    lift.add(new THREE.Mesh(new THREE.CircleGeometry(42, 48), M.dark));
    const ringMat = basic("#ffffff");
    lift.add(new THREE.Mesh(new THREE.TorusGeometry(42, 4.5, 12, 64), ringMat));
    const num = new THREE.Mesh(glyphGeo("bebas", String(i + 1), 46, 4, 0), basic("#ffffff")); num.position.z = 3; lift.add(num);
    const h = halo(GLOW_W, 200, 0.35); h.position.z = -4; lift.add(h);
    const pin = new THREE.Mesh(new THREE.CylinderGeometry(2.5, 2.5, 34, 8), M.white); pin.position.y = -17; up.add(pin);
    return { s, lift, ringMat, num, h };
  });
  const runner = new THREE.Group(); g.add(runner);
  const ball = new THREE.Mesh(new THREE.SphereGeometry(15, 20, 14), M.pink); ball.position.z = 16; runner.add(ball);
  const rh = halo(GLOW_P, 150, 1); rh.position.z = 16; runner.add(rh);
  return { root, g, stations, runner, ball };
})();
const runEl = document.getElementById("runC"), lockEl = document.getElementById("lk4");

// ---------------------------------------------------------------- step 2: the face-down card
const card = (() => {
  const root = grp("card", 540, 735), g = new THREE.Group(); root.add(g);
  g.add(new THREE.Mesh(rbox(232, 320, 14, 22), M.cardBody));
  for (const z of [1, -1]) {
    const f = new THREE.Mesh(frameGeo(206, 294, 16, 6, 3), M.white); f.position.z = 8.5 * z; g.add(f);
  }
  const q = new THREE.Mesh(glyphGeo("poppins", "?", 150, 6, 1), M.pink); q.position.z = 10; g.add(q);
  const q2 = new THREE.Mesh(glyphGeo("poppins", "?", 150, 6, 1), M.pink); q2.position.z = -10; q2.rotation.y = PI; g.add(q2);
  const h = halo(GLOW_P, 560, 0.55); h.position.z = -60; root.add(h);
  return { root, g, h };
})();

// ---------------------------------------------------------------- end card: LOOP keycaps
const keys = [..."LOOP"].map((ch, i) => {
  const root = grp("k" + i, 540 + (i - 1.5) * 168, 850), g = new THREE.Group(); root.add(g);
  g.add(new THREE.Mesh(rbox(146, 146, 66, 26), M.keyW));
  const l = new THREE.Mesh(glyphGeo("bebas", ch, 86, 12, 3), M.keyP); l.position.z = 38; g.add(l);
  const h = halo(GLOW_P, 300, 0.45); h.position.z = -60; root.add(h);
  return { root, g };
});

// ---------------------------------------------------------------- per-frame state
const ST = T.ST;
const WINS = [[T.T_D, T.T_S1], [ST[1] - 0.05, T.T_S2], [ST[2] - 0.05, T.T_S3], [ST[3] - 0.05, T.T_E]];
const stLocal = (i) => new THREE.Vector3().copy(lem(STH[i]));
function rootFor(lp, s, tx, ty) {        // root position that puts local point lp (in the tilted group) at screen (tx, ty)
  const v = lp.clone().applyAxisAngle(new THREE.Vector3(1, 0, 0), -TILT).multiplyScalar(s);
  return new THREE.Vector3(wx(tx) - v.x, wy(ty) - v.y, -v.z);
}
function trackState(t) {
  let w = -1; WINS.forEach((x, i) => { if (t >= x[0] && t < x[1]) w = i; });
  if (w < 0) return null;
  const kIn = oBack(pr(t, WINS[w][0], 0.38), 1.6), kOut = iCub(pr(t, WINS[w][1] - 0.16, 0.16));
  let zoom = 1, f = stLocal(0), th;
  if (w === 0) {
    zoom = ioCub(pr(t, ST[0], 0.5));
    th = lerp(0.58 * PI, STH[0], ioCub(pr(t, ST[0] + 0.05, 0.55)));
  } else {
    const k = ioCub(pr(t, ST[w], 0.6));
    f = stLocal(w - 1).lerp(stLocal(w), k);
    th = lerp(STH[w - 1], w === 3 ? STH[3] - 0.07 * PI : STH[w], ioCub(pr(t, ST[w] + 0.02, 0.6)));
    if (w === 3) {
      zoom = 1 - ioCub(pr(t, T.keeps - 0.1, 0.55));
      th += ioCub(pr(t, T.keeps, T.end - T.keeps + 0.2)) * 4 * PI;     // the re-hook: loop after loop
    }
  }
  return { w, kIn, kOut, zoom, f, th };
}
let lastT = -1;
const camEl = document.getElementById("cam");
function render(t) {
  if (t === lastT) return; lastT = t;
  if (window.gsap && camEl) {
    const gx = gsap.getProperty(camEl, "x"), gy = gsap.getProperty(camEl, "y");
    canvas.style.transform = `translate(${gx}px, ${gy}px)`;
  }
  let any = false;
  // brain
  const vB = t < T.T_B + 0.02;
  brain.root.visible = vB;
  if (vB) {
    any = true;
    const kOut = iCub(pr(t, T.T_B - 0.2, 0.2));
    brain.root.scale.setScalar(Math.max(0.001, (1 + bump(t, T.imp, 0.06) + bump(t, T.skip, 0.1)) * (1 - kOut)));
    brain.g.rotation.set(0.22 + 0.06 * Math.sin(t * 1.4), -0.5 + t * 0.55, 0.04 * Math.sin(t * 1.1));
    const hot = clamp(bump(t, T.imp, 1, 3) + bump(t, T.skip, 1, 2.5));
    brain.wireMat.color.copy(WHITE).lerp(PINK, hot * 0.85);
    brain.glow.material.opacity = 0.26 + 0.2 * hot;
    brain.sparks.forEach((s, i) => {
      const f = 0.5 + 0.5 * Math.sin(t * 5 + s.ph * 3);
      const burst = bump(t, T.imp + 0.04 * i * s.t0, 1.2, 4) + bump(t, T.skip + 0.03 * i, 1.4, 3);
      s.sp.scale.setScalar(Math.max(0.001, 0.25 + 0.5 * f * f * f + burst));
    });
  }
  // track
  const ts = trackState(t);
  track.root.visible = !!ts;
  if (ts) {
    any = true;
    const s = lerp(1.08, 1.16, ts.zoom) * Math.max(0.001, lerp(0.75, 1, ts.kIn) * (1 - ts.kOut));
    const pOver = rootFor(new THREE.Vector3(0, 0, 0), s, 540, 905), pFoc = rootFor(ts.f, s, 540, 905);
    track.root.position.copy(pOver.lerp(pFoc, ts.zoom * 0.35));
    track.root.scale.setScalar(s);
    track.g.rotation.z = 0.03 * Math.sin(t * 0.8);
    track.runner.position.copy(lem(ts.th)).setZ(lem(ts.th).z + 4);
    track.ball.scale.setScalar(1 + 0.25 * Math.sin(t * 9));
    track.stations.forEach((st, i) => {
      const tin = T.T_D + 0.25 + 0.12 * i, arr = ST[i] + 0.55;
      const on = t >= arr || (i === 3 && t >= T.four);
      st.lift.scale.setScalar(Math.max(0.001, oBack(pr(t, tin, 0.3), 2.4) * (1 + bump(t, arr, 0.35, 5))));
      st.ringMat.color.copy(on ? PINK : WHITE);
      st.h.material.map = on ? GLOW_P : GLOW_W; st.h.material.opacity = on ? 0.75 : 0.32;
      st.lift.rotation.y = rattle(t, T.four, 0.35, 0.6, 40) * (i === 3 ? 1 : 0);
    });
    scene.updateMatrixWorld();
    const [rx, ry] = screenOf(track.runner);
    const op = clamp(ts.kIn * 1.5) * (1 - ts.kOut);
    const flip = Math.cos(ts.th) * Math.sin(ts.th) < 0;
    runEl.style.transform = `translate(${rx - 95}px, ${ry - 178}px) scaleX(${flip ? -1 : 1})`;
    runEl.style.opacity = String(op);
    if (ts.w === 3) {
      const [lx, ly] = screenOf(track.stations[3].lift);
      const kl = oBack(pr(t, T.four - 0.05, 0.3), 2.6);
      lockEl.style.transform = `translate(${lx - 60}px, ${ly - 190}px) scale(${Math.max(0.001, kl)}) rotate(${rattle(t, T.four + 0.2, 14, 0.6, 38)}deg)`;
      lockEl.style.opacity = String(t >= T.four - 0.05 ? (1 - ts.kOut) : 0);
    } else lockEl.style.opacity = "0";
  } else { runEl.style.opacity = "0"; lockEl.style.opacity = "0"; }
  // card
  const vC = t >= T.T_S2 && t < ST[2];
  card.root.visible = vC;
  if (vC) {
    any = true;
    const kIn = oBack(pr(t, T.T_S2 + 0.05, 0.55), 1.6), kOut = iCub(pr(t, ST[2] - 0.2, 0.15));
    card.root.scale.setScalar(Math.max(0.001, kIn * (1 - kOut) * (1 + bump(t, T.q, 0.08))));
    card.g.rotation.set(0.12 + 0.06 * Math.sin(t * 1.6), lerp(-2 * PI, 0, oCub(pr(t, T.T_S2 + 0.05, 0.7))) + 0.35 * Math.sin(t * 1.2) + rattle(t, T.hold, 0.25, 0.7, 34),
      0.05 * Math.sin(t * 1.3));
    card.root.position.y = wy(735) + 12 * Math.sin(t * 2.2);
  }
  // keys
  const vK = t >= T.lp - 0.05 && t < T.T_PL;
  keys.forEach((k, i) => {
    k.root.visible = vK;
    if (!vK) return;
    const te = T.lp + 0.09 * i, a = pr(t, te, 0.24), o = 1 - iCub(pr(t, T.T_PL - 0.18, 0.16));
    k.root.visible = t >= te;
    k.g.position.set(0, 6 * Math.sin(t * 2.2 + i), lerp(340, 0, oCub(a)) - 24 * Math.sin(PI * pr(t, te + 0.22, 0.14)));
    k.g.rotation.set(0.28 + 0.04 * Math.sin(t * 1.7 + i), 0.14 * Math.sin(t * 1.3 + i * 0.7), 0);
    k.root.scale.setScalar(Math.max(0.001, lerp(1.4, 1, oBack(a, 2)) * o));
  });
  if (vK) any = true;
  if (any) R.render(scene, cam); else R.clear();
}

// ---------------------------------------------------------------- wiring
async function build() {
  R.compile(scene, cam);
  window.__render3d = (t) => { lastT = -1; render(t); };
  window.addEventListener("hf-seek", (e) => render(e.detail.time));
  const tl = window.__timelines && window.__timelines.main;
  if (tl) tl.eventCallback("onUpdate", () => render(tl.time()));
  lastT = -1; render(window.__hfThreeTime || (tl ? tl.time() : 0));
}
window.__hf = window.__hf || {}; window.__hf.buildReady = window.__hf.buildReady || {};
window.__hf.buildReady["three3d"] = build();
