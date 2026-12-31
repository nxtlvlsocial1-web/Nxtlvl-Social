// Ely Tarot ₹21 offer, 39 s Meta ad (client's Hindi VO): a glossy 3D studio, a pure function of HyperFrames time.
// window.__CFG (build/make.py) holds the cue times K from the voiceover's word timings; window.__GLYPHS (build/glyphs.py) holds
// Baloo 2 ExtraBold outlines for the extruded prices. Look: lacquered pedestal on a clear-coated floor, spotlight with soft shadows,
// extruded gold / pearl numbers, ₹ coins, a phone with a live screen, an hourglass, diyas, marigold petals.
import * as THREE from "three";
import { EffectComposer } from "three/addons/postprocessing/EffectComposer.js";
import { RenderPass } from "three/addons/postprocessing/RenderPass.js";
import { UnrealBloomPass } from "three/addons/postprocessing/UnrealBloomPass.js";
import { OutputPass } from "three/addons/postprocessing/OutputPass.js";
import { RoundedBoxGeometry } from "three/addons/geometries/RoundedBoxGeometry.js";
import { RoomEnvironment } from "three/addons/environments/RoomEnvironment.js";

const CFG = window.__CFG, GLY = window.__GLYPHS;
const { W, H } = CFG, K = CFG.T;

let seed = 2731;
const rnd = () => ((seed = (seed * 16807) % 2147483647) / 2147483647);
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const lerp = (a, b, k) => a + (b - a) * k;
const ss = (a, b, t) => { const k = clamp((t - a) / (b - a)); return k * k * (3 - 2 * k); };
const eo = (k) => 1 - Math.pow(1 - clamp(k), 3);
const ei = (k) => Math.pow(clamp(k), 3);
const eob = (k, c = 1.7) => { k = clamp(k); return 1 + (c + 1) * Math.pow(k - 1, 3) + c * Math.pow(k - 1, 2); };
const win = (t, a, b, fi = 0.25, fo = 0.25) => clamp((t - a) / fi) * (1 - clamp((t - b) / fo)); // 0..1 inside [a, b]
const PI = Math.PI;
const HF = '"Baloo", "Inter", sans-serif';

// ---------- renderer ----------
const canvas = document.getElementById("gl");
const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, preserveDrawingBuffer: true });
renderer.setPixelRatio(1); renderer.setSize(W, H, false);
renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.toneMappingExposure = 1.05;
renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap;
const scene = new THREE.Scene();
const pmrem = new THREE.PMREMGenerator(renderer);
scene.environment = pmrem.fromScene(new RoomEnvironment(), 0.03).texture;
scene.environmentIntensity = 0.85;
const camera = new THREE.PerspectiveCamera(40, W / H, 0.05, 200);
const composer = new EffectComposer(renderer, new THREE.WebGLRenderTarget(W, H, { type: THREE.HalfFloatType, samples: 4 }));
composer.setPixelRatio(1); composer.setSize(W, H);
composer.addPass(new RenderPass(scene, camera));
const bloom = new UnrealBloomPass(new THREE.Vector2(W / 2, H / 2), 0.38, 0.5, 0.93);
composer.addPass(bloom); composer.addPass(new OutputPass());

const hemi = new THREE.HemisphereLight(0xd8c4ff, 0x2a0e2e, 0.55); scene.add(hemi);
const spot = new THREE.SpotLight(0xffe3b8, 140, 0, 0.42, 0.65, 2); spot.position.set(2.2, 6.2, 4.2); spot.target.position.set(0, 0.6, 0.2);
spot.castShadow = true; spot.shadow.mapSize.set(2048, 2048); spot.shadow.bias = -0.0004; spot.shadow.radius = 4; scene.add(spot, spot.target);
const rim = new THREE.DirectionalLight(0xff5fb0, 1.6); rim.position.set(-3.5, 2.8, -4); scene.add(rim);
const rim2 = new THREE.DirectionalLight(0x8f6bff, 1.2); rim2.position.set(3.5, 2.2, -3.5); scene.add(rim2);

// ---------- textures ----------
const canvasTex = (w, h, draw, srgb = true) => { const c = document.createElement("canvas"); c.width = w; c.height = h; draw(c.getContext("2d"), w, h); const t = new THREE.CanvasTexture(c); if (srgb) t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t; };
const glowTex = canvasTex(128, 128, (x) => { const g = x.createRadialGradient(64, 64, 0, 64, 64, 64); g.addColorStop(0, "rgba(255,255,255,1)"); g.addColorStop(0.25, "rgba(255,255,255,.5)"); g.addColorStop(1, "rgba(255,255,255,0)"); x.fillStyle = g; x.fillRect(0, 0, 128, 128); }, false);
function sprite(color, size, opacity = 0) {
  const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: glowTex, color, transparent: true, opacity, depthWrite: false, blending: THREE.AdditiveBlending }));
  s.scale.setScalar(size); return s;
}
const GOLD = (x, y0, y1) => { const g = x.createLinearGradient(0, y0, 0, y1); g.addColorStop(0, "#fff0b8"); g.addColorStop(0.45, "#f2c24f"); g.addColorStop(1, "#c98a22"); return g; };
const loadImg = (src) => new Promise((res, rej) => { const im = new Image(); im.onload = () => res(im); im.onerror = rej; im.src = src; });
function rr(x, X, Y, w, h, r) { x.beginPath(); x.roundRect(X, Y, w, h, r); }

// ---------- materials ----------
const phys = (o) => new THREE.MeshPhysicalMaterial(o);
const goldFace = phys({ color: 0xffc552, metalness: 1, roughness: 0.16, clearcoat: 1, clearcoatRoughness: 0.08 });
const goldSide = phys({ color: 0xd88d1f, metalness: 1, roughness: 0.3 });
const pearlFace = phys({ color: 0xb9bccb, metalness: 0.95, roughness: 0.22, clearcoat: 1, clearcoatRoughness: 0.06 });
const pearlSide = phys({ color: 0x6f6a86, metalness: 0.9, roughness: 0.35 });
const lacquer = phys({ color: 0x1b0b33, metalness: 0.2, roughness: 0.22, clearcoat: 1, clearcoatRoughness: 0.06 });
const red = new THREE.MeshStandardMaterial({ color: 0xff2d55, emissive: 0xff2d55, emissiveIntensity: 2.2, roughness: 0.3 });
const shadowCast = (o) => { o.traverse((m) => { if (m.isMesh) { m.castShadow = true; m.receiveShadow = true; } }); return o; };

// ---------- backdrop + floor ----------
const sky = new THREE.ShaderMaterial({
  side: THREE.BackSide, depthWrite: false,
  uniforms: { uCool: { value: 0 }, uFlash: { value: 0 } },
  vertexShader: "varying vec3 vD; void main(){ vD = normalize((modelMatrix*vec4(position,1.)).xyz); gl_Position = projectionMatrix*viewMatrix*modelMatrix*vec4(position,1.); }",
  fragmentShader: `uniform float uCool, uFlash; varying vec3 vD;
    void main(){ float y = vD.y;
      vec3 top = vec3(.035,.012,.09), mid = vec3(.20,.045,.33), hor = vec3(.62,.16,.30);
      vec3 c = mix(hor, mid, smoothstep(-.06,.22,y)); c = mix(c, top, smoothstep(.18,.75,y));
      float sp = pow(max(dot(vD, normalize(vec3(0.,.12,-1.))),0.), 14.); c += vec3(1.,.52,.32)*sp*.55;
      float l = dot(c, vec3(.33)); c = mix(c, vec3(.06,.09,.2)*(.5+2.*l), uCool*.8);
      c += vec3(1.,.8,.55)*uFlash*.35;
      gl_FragColor = vec4(c,1.); }`,
});
scene.add(new THREE.Mesh(new THREE.SphereGeometry(60, 48, 24), sky));
const floorAlpha = canvasTex(512, 512, (x) => { const g = x.createRadialGradient(256, 256, 40, 256, 256, 256); g.addColorStop(0, "#fff"); g.addColorStop(0.55, "#bbb"); g.addColorStop(1, "#000"); x.fillStyle = g; x.fillRect(0, 0, 512, 512); }, false);
const floor = new THREE.Mesh(new THREE.CircleGeometry(14, 96), phys({ color: 0x2a0f46, metalness: 0.15, roughness: 0.32, clearcoat: 0.9, clearcoatRoughness: 0.12, transparent: true, alphaMap: floorAlpha }));
floor.rotation.x = -PI / 2; floor.receiveShadow = true; scene.add(floor);
const floorGlow = new THREE.Mesh(new THREE.CircleGeometry(2.6, 64), new THREE.MeshBasicMaterial({ map: glowTex, color: 0xff9a5a, transparent: true, opacity: 0.35, blending: THREE.AdditiveBlending, depthWrite: false }));
floorGlow.rotation.x = -PI / 2; floorGlow.position.y = 0.004; scene.add(floorGlow);

// ---------- pedestal (turntable) ----------
const PT = 0.42; // pedestal top
const ped = new THREE.Group(); scene.add(ped);
{ const body = shadowCast(new THREE.Mesh(new THREE.CylinderGeometry(1.0, 1.06, PT, 96), lacquer)); body.position.y = PT / 2; ped.add(body); }
const pedTopTex = canvasTex(1024, 1024, (x, w, h) => {
  x.fillStyle = "#1f0c3a"; x.fillRect(0, 0, w, h); const c = w / 2; x.strokeStyle = "#e7b24a"; x.fillStyle = "#e7b24a";
  for (const [r, lw] of [[500, 10], [470, 3], [330, 3], [318, 1.5]]) { x.lineWidth = lw; x.beginPath(); x.arc(c, c, r, 0, PI * 2); x.stroke(); }
  for (let i = 0; i < 72; i++) { const a = (i / 72) * PI * 2, r0 = i % 6 ? 440 : 410; x.lineWidth = i % 6 ? 2 : 4; x.beginPath(); x.moveTo(c + Math.cos(a) * r0, c + Math.sin(a) * r0); x.lineTo(c + Math.cos(a) * 470, c + Math.sin(a) * 470); x.stroke(); }
  for (let i = 0; i < 12; i++) { const a = (i / 12) * PI * 2 + PI / 12; x.beginPath(); x.arc(c + Math.cos(a) * 385, c + Math.sin(a) * 385, 9, 0, PI * 2); x.fill(); }
});
const pedTop = new THREE.Mesh(new THREE.CircleGeometry(0.98, 96), phys({ map: pedTopTex, metalness: 0.4, roughness: 0.25, clearcoat: 1 }));
pedTop.rotation.x = -PI / 2; pedTop.position.y = PT + 0.002; pedTop.receiveShadow = true; ped.add(pedTop);
for (const [y, r] of [[PT, 1.0], [0.02, 1.06]]) { const ring = new THREE.Mesh(new THREE.TorusGeometry(r, 0.022, 12, 128), goldFace); ring.rotation.x = PI / 2; ring.position.y = y; ped.add(ring); }

// ---------- extruded text from font outlines ----------
const area = (p) => { let s = 0; for (let i = 0; i < p.length; i++) { const a = p[i], b = p[(i + 1) % p.length]; s += a[0] * b[1] - b[0] * a[1]; } return s / 2; };
const inside = (pt, poly) => { let c = false; for (let i = 0, j = poly.length - 1; i < poly.length; j = i++) { const [xi, yi] = poly[i], [xj, yj] = poly[j]; if ((yi > pt[1]) !== (yj > pt[1]) && pt[0] < ((xj - xi) * (pt[1] - yi)) / (yj - yi) + xi) c = !c; } return c; };
function makeText(str, size, face, side, depth = 0.16) {
  const d = GLY[str], grp = new THREE.Group(), glyphs = [];
  d.glyphs.forEach((g) => {
    const cs = g.contours; if (!cs.length) return;
    const big = cs.reduce((m, c) => (Math.abs(area(c)) > Math.abs(area(m)) ? c : m), cs[0]), outerSign = Math.sign(area(big));
    const outers = cs.filter((c) => Math.sign(area(c)) === outerSign), holes = cs.filter((c) => Math.sign(area(c)) !== outerSign);
    const shapes = outers.map((o) => { const s = new THREE.Shape(o.map(([x, y]) => new THREE.Vector2(x * size, y * size))); s.holes = holes.filter((h) => inside(h[0], o)).map((h) => new THREE.Path(h.map(([x, y]) => new THREE.Vector2(x * size, y * size)))); return s; });
    const geo = new THREE.ExtrudeGeometry(shapes, { depth, bevelEnabled: true, bevelThickness: depth * 0.14, bevelSize: size * 0.018, bevelSegments: 3, curveSegments: 1 });
    geo.computeBoundingBox(); const bb = geo.boundingBox, cx = (bb.min.x + bb.max.x) / 2, cy = (bb.min.y + bb.max.y) / 2;
    geo.translate(-cx, -cy, -depth / 2);
    const m = new THREE.Mesh(geo, [face, side]); m.castShadow = true;
    const holder = new THREE.Group(); holder.add(m); holder.userData.home = new THREE.Vector3(g.x * size + cx - (d.w * size) / 2, cy - (d.h * size) / 2, 0);
    holder.position.copy(holder.userData.home); grp.add(holder); glyphs.push(holder);
  });
  scene.add(grp);
  return { grp, glyphs, w: d.w * size, h: d.h * size };
}

// ---------- tarot cards (flat art on rounded boards) ----------
const CW = 0.64, CH = 1.08;
const cardGeo = new RoundedBoxGeometry(CW, CH, 0.014, 2, 0.006);
let backTex; const FRONT = {};
const FILES = { sun: "19-sun", star: "17-star", lovers: "06-lovers" };
function makeBackTex(logo) {
  return canvasTex(512, 864, (x, w, h) => {
    const g = x.createLinearGradient(0, 0, w, h); g.addColorStop(0, "#2c0f5c"); g.addColorStop(1, "#13072e"); x.fillStyle = g; x.fillRect(0, 0, w, h);
    const gold = GOLD(x, 0, h); x.strokeStyle = gold; x.lineWidth = 9; x.strokeRect(16, 16, w - 32, h - 32); x.lineWidth = 2.5; x.strokeRect(34, 34, w - 68, h - 68);
    const cx = w / 2, cy = 352;
    x.lineWidth = 2; x.beginPath(); x.arc(cx, cy, 178, 0, PI * 2); x.stroke();
    const dg = x.createRadialGradient(cx, cy - 30, 10, cx, cy, 152); dg.addColorStop(0, "#fffaf0"); dg.addColorStop(1, "#f6dcae"); x.fillStyle = dg; x.beginPath(); x.arc(cx, cy, 152, 0, PI * 2); x.fill();
    x.lineWidth = 6; x.beginPath(); x.arc(cx, cy, 152, 0, PI * 2); x.stroke();
    if (logo) x.drawImage(logo, cx - 124, cy - 124, 248, 248);
    x.fillStyle = gold; x.textAlign = "center"; x.textBaseline = "middle"; x.letterSpacing = "6px"; x.font = '800 58px "Cinzel"'; x.fillText("ELY TAROT", cx + 3, 612);
    x.letterSpacing = "2px"; x.font = '700 24px "Inter"'; x.fillStyle = "#f5c35a"; x.fillText("elytarot.com", cx + 1, 770);
  });
}
function makeCard(name) {
  const edge = new THREE.MeshBasicMaterial({ color: 0xd9a640, transparent: true });
  const fm = new THREE.MeshBasicMaterial({ map: FRONT[name], color: 0xf0f0f0, transparent: true });
  const bm = new THREE.MeshBasicMaterial({ map: backTex, color: 0xe8e8e8, transparent: true });
  const m = new THREE.Mesh(cardGeo, [edge, edge, edge, edge, fm, bm]); m.castShadow = true;
  const g = new THREE.Group(); g.add(m); scene.add(g); return { g, mats: [edge, fm, bm] };
}
function setCard(c, p) {
  c.g.visible = p.a > 0.003 && p.s > 0.002;
  c.g.position.set(p.x, p.y, p.z); c.g.rotation.set(p.rx || 0, p.ry || 0, p.rz || 0); c.g.scale.setScalar(p.s);
  c.mats.forEach((m) => { m.opacity = p.a; });
}

// ---------- coins ----------
const capTex = canvasTex(256, 256, (x, w, h) => {
  const g = x.createRadialGradient(110, 100, 10, 128, 128, 128); g.addColorStop(0, "#ffe9a8"); g.addColorStop(0.6, "#f2bd45"); g.addColorStop(1, "#b97a18");
  x.fillStyle = g; x.beginPath(); x.arc(128, 128, 128, 0, PI * 2); x.fill();
  x.strokeStyle = "rgba(140,85,10,.8)"; x.lineWidth = 8; x.beginPath(); x.arc(128, 128, 104, 0, PI * 2); x.stroke();
  x.fillStyle = "rgba(150,90,10,.9)"; x.font = `800 150px ${HF}`; x.textAlign = "center"; x.textBaseline = "middle"; x.fillText("₹", 128, 140);
  x.fillStyle = "rgba(255,245,200,.55)"; x.fillText("₹", 124, 134);
});
const capMat = phys({ map: capTex, metalness: 0.9, roughness: 0.25, clearcoat: 0.6 });
const coinGeo = new THREE.CylinderGeometry(0.13, 0.13, 0.03, 40);
const COINS = [];
function coin() { const m = new THREE.Mesh(coinGeo, [goldSide, capMat, capMat]); m.castShadow = true; m.visible = false; scene.add(m); return m; }
// rain: t0 + i*dt, falls from above, lands on the pedestal or the floor, then (optionally) is blasted away at tOut
function coinRain(t0, n, dt, tOut) {
  for (let i = 0; i < n; i++) {
    const a = rnd() * PI * 2, r = Math.sqrt(rnd()) * 1.45, x = Math.cos(a) * r, z = 0.15 + Math.sin(a) * r * 0.6;
    const onPed = Math.hypot(x, z) < 0.9, yl = (onPed ? PT : 0) + 0.016 + (i % 5) * 0.03;
    COINS.push({ m: coin(), kind: "rain", ts: t0 + i * dt, x, z, y0: 3.4 + rnd() * 1.2, yl, sp: [rnd() * 10 - 5, rnd() * 10 - 5], ry: rnd() * PI * 2, tOut, out: [x / (r + 0.2), z / (r + 0.2)] });
  }
}
// fountain: launched from the pedestal top, arcs out and falls to the floor
function coinFountain(t0, n, at = [0, PT + 0.2, 0.3]) {
  for (let i = 0; i < n; i++) {
    const a = rnd() * PI * 2, v = 1.4 + rnd() * 1.3;
    COINS.push({ m: coin(), kind: "fount", ts: t0 + rnd() * 0.12, at, v: [Math.cos(a) * v * 0.75, 3.2 + rnd() * 1.6, Math.abs(Math.sin(a)) * v * 0.6 + 0.3], sp: [rnd() * 14 - 7, rnd() * 14 - 7] });
  }
}
function updCoins(t) {
  COINS.forEach((c) => {
    const k = t - c.ts;
    if (c.kind === "rain") {
      const gone = c.tOut != null ? clamp((t - c.tOut) / 0.35) : 0;
      c.m.visible = k > 0 && gone < 1; if (!c.m.visible) return;
      const fall = Math.min(k, 99), tl = Math.sqrt((2 * (c.y0 - c.yl)) / 9.8);
      let y = fall < tl ? c.y0 - 0.5 * 9.8 * fall * fall : c.yl + Math.abs(Math.sin((fall - tl) * 14)) * 0.12 * Math.exp(-(fall - tl) * 7);
      const landed = clamp((fall - tl) / 0.25);
      c.m.position.set(c.x + c.out[0] * eo(gone) * 3, y + eo(gone) * 0.8, c.z + c.out[1] * eo(gone) * 2.5);
      c.m.rotation.set(lerp(c.sp[0] * fall, 0, landed), c.ry, lerp(c.sp[1] * fall, 0, landed));
      c.m.scale.setScalar(1 - gone);
    } else {
      c.m.visible = k > 0 && k < 1.6; if (!c.m.visible) return;
      const y = c.at[1] + c.v[1] * k - 4.9 * k * k;
      c.m.position.set(c.at[0] + c.v[0] * k, Math.max(0.02, y), c.at[2] + c.v[2] * k);
      c.m.rotation.set(c.sp[0] * k, 0, c.sp[1] * k); c.m.scale.setScalar(1 - clamp((k - 1.2) / 0.4));
    }
  });
}

// ---------- marigold petals ----------
const PETALS = [];
const petalGeo = new THREE.CircleGeometry(0.035, 8); petalGeo.scale(1, 0.62, 1);
const petalMats = [0xff9f1c, 0xffb703, 0xff7a1a, 0xffd166, 0xe0306e].map((c) => new THREE.MeshStandardMaterial({ color: c, emissive: c, emissiveIntensity: 0.25, roughness: 0.6, side: THREE.DoubleSide }));
function petals(t0, n, spread = 1.6) {
  for (let i = 0; i < n; i++) {
    const m = new THREE.Mesh(petalGeo, petalMats[i % petalMats.length]); m.visible = false; scene.add(m);
    PETALS.push({ m, t0: t0 + rnd() * 0.25, x: (rnd() - 0.5) * spread * 2, z: -0.2 + rnd() * 1.6, y0: 2.4 + rnd() * 1.2, vy: 0.9 + rnd() * 0.6, ph: rnd() * 6.28, sw: 0.2 + rnd() * 0.3, sp: 3 + rnd() * 5, up: 1.2 + rnd() * 1.6 });
  }
}
function updPetals(t) {
  PETALS.forEach((p) => {
    const k = t - p.t0; p.m.visible = k > 0 && k < 3.2; if (!p.m.visible) return;
    const pop = eo(k / 0.35); // burst up, then flutter down
    p.m.position.set(p.x * pop + Math.sin(k * 2 + p.ph) * p.sw, p.y0 * 0.55 + p.up * pop - p.vy * k * k * 0.35 - 0.25 * k, p.z);
    p.m.rotation.set(k * p.sp + p.ph, k * p.sp * 0.7, k * 2);
    p.m.scale.setScalar(1 - clamp((k - 2.6) / 0.6));
  });
}
// ---------- sparkle bursts ----------
const BURSTS = [];
function burst(t0, at, color = 0xffd27a, n = 26, spread = 1) {
  const grp = new THREE.Group(); scene.add(grp); const parts = [];
  for (let i = 0; i < n; i++) { const s = sprite(i % 3 ? color : 0xffffff, 0.1 + rnd() * 0.14, 0); grp.add(s); parts.push({ s, a: rnd() * PI * 2, v: (0.6 + rnd() * 1.2) * spread }); }
  BURSTS.push({ t0, at, grp, parts });
}
function updBursts(t) {
  BURSTS.forEach((b) => {
    const k = (t - b.t0) / 1.1; b.grp.visible = k > 0 && k < 1; if (!b.grp.visible) return;
    b.parts.forEach((p) => { const r = eo(k) * p.v; p.s.position.set(b.at[0] + Math.cos(p.a) * r, b.at[1] + Math.sin(p.a) * r * 0.9 - k * k * 0.3, b.at[2]); p.s.material.opacity = (1 - k) * 0.95; });
  });
}
// white shards when the ₹199 is knocked off
const SHARDS = [];
function shards(t0, at, n = 30) {
  const g = new THREE.Group(); scene.add(g); const parts = [];
  for (let i = 0; i < n; i++) {
    const m = new THREE.Mesh(new THREE.TetrahedronGeometry(0.03 + rnd() * 0.04), pearlFace); m.castShadow = true; g.add(m);
    const a = rnd() * PI * 2, v = 1.2 + rnd() * 1.8;
    parts.push({ m, d: [Math.cos(a) * v, 1.2 + rnd() * 2.2, 0.6 + rnd() * 1.4], spin: [rnd() * 12, rnd() * 12] });
  }
  SHARDS.push({ t0, at, g, parts });
}
function updShards(t) {
  SHARDS.forEach((s) => {
    const k = t - s.t0; s.g.visible = k > 0 && k < 1.3; if (!s.g.visible) return;
    s.parts.forEach((p) => { p.m.position.set(s.at[0] + p.d[0] * k, Math.max(0.03, s.at[1] + p.d[1] * k - 4.9 * k * k), s.at[2] + p.d[2] * k); p.m.rotation.set(p.spin[0] * k, p.spin[1] * k, 0); p.m.scale.setScalar(1 - k / 1.3); });
  });
}

// ---------- pills (LOVE LIFE, शादी, CAREER) ----------
function drawIcon(x, kind, cx, cy, s) {
  x.save(); x.translate(cx, cy); x.lineWidth = s * 0.16; x.lineCap = "round"; x.fillStyle = "#fff"; x.strokeStyle = "#fff";
  if (kind === "heart") { x.beginPath(); x.moveTo(0, s * 0.42); x.bezierCurveTo(-s * 0.95, -s * 0.1, -s * 0.45, -s * 0.85, 0, -s * 0.32); x.bezierCurveTo(s * 0.45, -s * 0.85, s * 0.95, -s * 0.1, 0, s * 0.42); x.fill(); }
  else if (kind === "rings") { x.beginPath(); x.arc(-s * 0.2, s * 0.08, s * 0.34, 0, PI * 2); x.stroke(); x.beginPath(); x.arc(s * 0.22, s * 0.08, s * 0.34, 0, PI * 2); x.stroke(); }
  else { rr(x, -s * 0.5, -s * 0.22, s, s * 0.68, s * 0.1); x.fill(); x.lineWidth = s * 0.12; rr(x, -s * 0.2, -s * 0.44, s * 0.4, s * 0.3, s * 0.08); x.stroke(); }
  x.restore();
}
function pill(label, icon, col) {
  const fs = 92, probe = document.createElement("canvas").getContext("2d"); probe.font = `800 ${fs}px ${HF}`;
  const tw = probe.measureText(label).width, cw = Math.ceil(tw + 220), ch = 170, h = 0.27, w = h * (cw / ch);
  const tex = canvasTex(cw, ch, (x) => { drawIcon(x, icon, 78, ch / 2, 70); x.fillStyle = "#fff"; x.font = `800 ${fs}px ${HF}`; x.textBaseline = "middle"; x.fillText(label, 140, ch / 2 + 8); });
  const body = phys({ color: col, metalness: 0.1, roughness: 0.25, clearcoat: 1, clearcoatRoughness: 0.05 });
  const g = new THREE.Group();
  g.add(shadowCast(new THREE.Mesh(new RoundedBoxGeometry(w, h, 0.1, 5, h / 2 - 0.005), body)));
  const lab = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ map: tex, transparent: true, depthWrite: false })); lab.position.z = 0.052; g.add(lab);
  scene.add(g); return { g, body, col: new THREE.Color(col), lab };
}

// ---------- phone with a live screen ----------
const SCW = 540, SCH = 1140;
const scCanvas = document.createElement("canvas"); scCanvas.width = SCW; scCanvas.height = SCH;
const scTex = new THREE.CanvasTexture(scCanvas); scTex.colorSpace = THREE.SRGBColorSpace; scTex.anisotropy = 8;
const phone = new THREE.Group(); scene.add(phone);
phone.add(shadowCast(new THREE.Mesh(new RoundedBoxGeometry(0.8, 1.64, 0.085, 6, 0.11), phys({ color: 0xc9a46a, metalness: 1, roughness: 0.28, clearcoat: 1 }))));
const glass = new THREE.Mesh(new RoundedBoxGeometry(0.76, 1.6, 0.02, 6, 0.1), phys({ color: 0x050308, metalness: 0.2, roughness: 0.05, clearcoat: 1 })); glass.position.z = 0.036; phone.add(glass);
const screen = new THREE.Mesh(new THREE.PlaneGeometry(0.7, 1.478), new THREE.MeshBasicMaterial({ map: scTex, toneMapped: false })); screen.position.z = 0.0475; phone.add(screen);
let LOGO, SUNIMG;
const SEG = new Intl.Segmenter("hi", { granularity: "grapheme" });
const typed = (s, k) => { const g = [...SEG.segment(s)].map((x) => x.segment); return g.slice(0, Math.round(g.length * clamp(k))).join(""); };
function wrapText(x, s, X, Y, maxW, lh) { const words = s.split(" "); let line = ""; for (const w of words) { const tl = line ? line + " " + w : w; if (x.measureText(tl).width > maxW && line) { x.fillText(line, X, Y); Y += lh; line = w; } else line = tl; } x.fillText(line, X, Y); return Y; }
function drawScreen(t) {
  const x = scCanvas.getContext("2d"), w = SCW, h = SCH;
  const g = x.createLinearGradient(0, 0, 0, h); g.addColorStop(0, "#2c0f5c"); g.addColorStop(1, "#13072e"); x.fillStyle = g; x.fillRect(0, 0, w, h);
  x.textAlign = "left"; x.textBaseline = "middle";
  // status + header
  x.fillStyle = "rgba(255,255,255,.75)"; x.font = '600 22px "Inter"'; x.fillText("9:41", 34, 34); x.textAlign = "right"; x.fillText("5G  100%", w - 34, 34); x.textAlign = "left";
  x.fillStyle = "#fff6e0"; x.beginPath(); x.arc(64, 100, 30, 0, PI * 2); x.fill(); if (LOGO) x.drawImage(LOGO, 40, 76, 48, 48);
  x.fillStyle = "#ffd77a"; x.font = '800 30px "Cinzel"'; x.fillText("ELY TAROT", 108, 92); x.fillStyle = "rgba(255,255,255,.6)"; x.font = '600 18px "Inter"'; x.fillText("elytarot.com/reading", 110, 120);
  x.fillStyle = "rgba(255,215,122,.25)"; x.fillRect(30, 150, w - 60, 2);
  if (t < K.cta - 0.2) {
    // ask -> reading
    x.fillStyle = "#fff"; x.font = `800 40px ${HF}`; x.fillText("अपना सवाल पूछें", 34, 210);
    const q = "2027 में मेरा करियर कैसा रहेगा?", qk = clamp((t - K.sawal - 0.15) / 1.1), sent = t > K.paaiye - 0.1;
    if (!sent) {
      rr(x, 30, 260, w - 60, 140, 26); x.fillStyle = "rgba(255,255,255,.1)"; x.fill(); x.strokeStyle = "rgba(255,215,122,.6)"; x.lineWidth = 2; x.stroke();
      x.fillStyle = "#fff"; x.font = `700 32px ${HF}`; const s = typed(q, qk); wrapText(x, s + (Math.floor(t * 3) % 2 ? "|" : ""), 54, 312, w - 110, 46);
      rr(x, w - 200, 430, 170, 64, 32); x.fillStyle = qk >= 1 ? "#f5c35a" : "rgba(245,195,90,.4)"; x.fill(); x.fillStyle = "#13072e"; x.font = `800 30px ${HF}`; x.textAlign = "center"; x.fillText("पूछें", w - 115, 464); x.textAlign = "left";
    } else {
      // question bubble (right), card reveal, meaning
      x.font = `700 28px ${HF}`; const bw = Math.min(w - 120, x.measureText(q).width + 50);
      rr(x, w - 30 - bw, 250, bw, 70, 26); x.fillStyle = "#f5c35a"; x.fill(); x.fillStyle = "#13072e"; x.fillText(q, w - 30 - bw + 25, 287);
      const fk = clamp((t - K.paaiye - 0.05) / 0.5), cwid = 230, chh = 390, cx = w / 2, cy = 560;
      x.save(); x.translate(cx, cy); x.scale(Math.abs(Math.cos(fk * PI)) * (1 + 0.05 * Math.sin(fk * PI)), 1);
      x.shadowColor = "rgba(255,200,110,.8)"; x.shadowBlur = 40 * fk; rr(x, -cwid / 2, -chh / 2, cwid, chh, 14); x.fillStyle = "#e7b24a"; x.fill(); x.shadowBlur = 0;
      if (fk > 0.5 && SUNIMG) x.drawImage(SUNIMG, -cwid / 2 + 8, -chh / 2 + 8, cwid - 16, chh - 16);
      else { rr(x, -cwid / 2 + 8, -chh / 2 + 8, cwid - 16, chh - 16, 10); x.fillStyle = "#2c0f5c"; x.fill(); if (LOGO) x.drawImage(LOGO, -60, -60, 120, 120); }
      x.restore();
      const mk = clamp((t - K.saaf) / 0.4);
      x.globalAlpha = mk; x.fillStyle = "#ffd77a"; x.font = '800 34px "Cinzel"'; x.textAlign = "center"; x.fillText("THE SUN", cx, 800);
      x.fillStyle = "#fff"; x.font = `700 30px ${HF}`; x.fillText("सफलता, नई ऊर्जा और", cx, 856); x.fillText("आगे बढ़ने का समय", cx, 900);
      x.globalAlpha = clamp((t - K.sateek) / 0.4); rr(x, 60, 950, w - 120, 64, 32); x.fillStyle = "rgba(255,255,255,.12)"; x.fill(); x.fillStyle = "#ffd77a"; x.font = `700 26px ${HF}`; x.fillText("पूरी रीडिंग पढ़ें", cx, 983);
      x.globalAlpha = 1; x.textAlign = "left";
    }
  } else {
    // booking screen
    const cx = w / 2; x.textAlign = "center";
    x.fillStyle = "#fff"; x.font = `800 44px ${HF}`; x.fillText("बेसिक टैरो रीडिंग", cx, 230);
    x.fillStyle = "rgba(255,255,255,.65)"; x.font = `600 26px ${HF}`; x.fillText("अपना सवाल पूछें, साफ़ जवाब पाएं", cx, 282);
    for (let i = -1; i <= 1; i++) { x.save(); x.translate(cx + i * 92, 470 + Math.abs(i) * 18); x.rotate(i * 0.2); rr(x, -70, -115, 140, 230, 10); x.fillStyle = "#e7b24a"; x.fill(); rr(x, -64, -109, 128, 218, 8); x.fillStyle = "#2c0f5c"; x.fill(); if (LOGO) x.drawImage(LOGO, -40, -40, 80, 80); x.restore(); }
    x.fillStyle = "rgba(255,255,255,.7)"; x.font = `800 46px ${HF}`; x.fillText("₹199", cx - 120, 700); x.strokeStyle = "#ff3d5a"; x.lineWidth = 6; x.beginPath(); x.moveTo(cx - 180, 712); x.lineTo(cx - 60, 688); x.stroke();
    const pk = 1 + 0.06 * Math.sin(t * 6); x.save(); x.translate(cx + 70, 700); x.scale(pk, pk); x.fillStyle = "#ffd77a"; x.font = `800 110px ${HF}`; x.fillText("₹21", 0, 0); x.restore();
    const tap = clamp((t - K.book + 0.05) / 0.5), press = t > K.book - 0.05 && t < K.book + 0.25;
    x.save(); x.translate(cx, 880); const bs = press ? 0.95 : 1 + 0.03 * Math.sin(t * 7); x.scale(bs, bs);
    rr(x, -210, -56, 420, 112, 56); const bg = x.createLinearGradient(-210, 0, 210, 0); bg.addColorStop(0, "#ffe39a"); bg.addColorStop(1, "#e08a2a"); x.fillStyle = bg; x.shadowColor = "rgba(245,170,60,.8)"; x.shadowBlur = 30; x.fill(); x.shadowBlur = 0;
    x.fillStyle = "#13072e"; x.font = `800 44px ${HF}`; x.fillText("रीडिंग बुक करें", 0, 4); x.restore();
    if (tap > 0 && tap < 1) { x.strokeStyle = `rgba(255,255,255,${1 - tap})`; x.lineWidth = 6; x.beginPath(); x.arc(cx + 40, 890, 20 + tap * 180, 0, PI * 2); x.stroke(); x.fillStyle = `rgba(255,255,255,${0.5 * (1 - tap)})`; x.beginPath(); x.arc(cx + 40, 890, 34, 0, PI * 2); x.fill(); }
    x.fillStyle = "rgba(255,255,255,.55)"; x.font = '600 22px "Inter"'; x.fillText("Limited-time offer", cx, 1000);
  }
  // screen glare
  const gl = x.createLinearGradient(0, 0, w, h); gl.addColorStop(0, "rgba(255,255,255,.07)"); gl.addColorStop(0.4, "rgba(255,255,255,0)"); x.fillStyle = gl; x.fillRect(0, 0, w, h);
  scTex.needsUpdate = true;
}

// ---------- hourglass ----------
const hg = new THREE.Group(); scene.add(hg);
{
  const prof = []; for (let i = 0; i <= 24; i++) { const v = i / 24, y = (v - 0.5) * 1.0; prof.push(new THREE.Vector2(0.045 + 0.24 * Math.pow(Math.abs(y) / 0.5, 0.8), y)); }
  hg.add(new THREE.Mesh(new THREE.LatheGeometry(prof, 48), phys({ color: 0x9a8cc0, metalness: 0, roughness: 0.08, clearcoat: 0.6, transparent: true, opacity: 0.16, side: THREE.DoubleSide, depthWrite: false })));
  for (const y of [-0.55, 0.55]) { const cap = shadowCast(new THREE.Mesh(new THREE.CylinderGeometry(0.36, 0.36, 0.07, 48), goldFace)); cap.position.y = y; hg.add(cap); }
  for (let i = 0; i < 3; i++) { const a = (i / 3) * PI * 2 + 0.5, p = new THREE.Mesh(new THREE.CylinderGeometry(0.018, 0.018, 1.1, 12), goldFace); p.position.set(Math.cos(a) * 0.31, 0, Math.sin(a) * 0.31); hg.add(shadowCast(p)); }
}
const sandMat = phys({ color: 0xffc552, metalness: 0.3, roughness: 0.5, emissive: 0x8a4a00, emissiveIntensity: 0.4 });
const sandTop = new THREE.Mesh(new THREE.ConeGeometry(0.22, 0.4, 32), sandMat); hg.add(sandTop);
const sandBot = new THREE.Mesh(new THREE.ConeGeometry(0.24, 0.3, 32), sandMat); hg.add(sandBot);
const stream = new THREE.Mesh(new THREE.CylinderGeometry(0.008, 0.008, 0.5, 8), sandMat); hg.add(stream);

// ---------- diyas ----------
const diyas = [];
for (const sx of [-0.72, 0.72]) {
  const g = new THREE.Group(); const prof = [new THREE.Vector2(0.001, 0), new THREE.Vector2(0.1, 0.005), new THREE.Vector2(0.15, 0.05), new THREE.Vector2(0.16, 0.08), new THREE.Vector2(0.13, 0.075), new THREE.Vector2(0.001, 0.03)];
  g.add(shadowCast(new THREE.Mesh(new THREE.LatheGeometry(prof, 32), phys({ color: 0xb5532a, roughness: 0.6, clearcoat: 0.3 }))));
  const f1 = sprite(0xffa640, 0.34, 0), f2 = sprite(0xfff1c0, 0.12, 0); f1.position.y = 0.16; f2.position.y = 0.13; g.add(f1, f2);
  g.position.set(sx, PT, 0.75); scene.add(g); diyas.push({ g, f1, f2, ph: sx * 3 });
}

// ---------- the Ely medallion ----------
let medal;
function makeMedal() {
  const tex = canvasTex(512, 512, (x, w, h) => {
    const c = w / 2, d = x.createRadialGradient(c, c - 40, 20, c, c, 256); d.addColorStop(0, "#fffaf0"); d.addColorStop(1, "#f2d6a2"); x.fillStyle = d; x.beginPath(); x.arc(c, c, 256, 0, PI * 2); x.fill();
    if (LOGO) x.drawImage(LOGO, c - 190, c - 190, 380, 380);
  });
  const m = new THREE.Mesh(new THREE.CylinderGeometry(0.42, 0.42, 0.07, 72), [goldSide, new THREE.MeshStandardMaterial({ map: tex, color: 0xcfc6b8, roughness: 0.55, metalness: 0 }), goldFace]);
  m.rotation.x = PI / 2; const g = new THREE.Group(); g.add(shadowCast(m));
  const ring = new THREE.Mesh(new THREE.TorusGeometry(0.43, 0.03, 16, 96), goldFace); g.add(ring);
  const halo = sprite(0xffc070, 2.0, 0); halo.position.z = -0.15; g.add(halo); g.userData.halo = halo;
  scene.add(g); return g;
}

// =====================================================================================================
// SCENE
// =====================================================================================================
let p199a, p21a, p199b, p21b, qm, pills = [], fan = [], slashA, slashB;
const HOMEP = (txt, y) => ({ x: 0, y: PT + 0.04 + txt.h / 2 + y, z: 0.45 });
function knock(txt, t, t0, dir = 1) { // glyphs blown off the pedestal
  txt.glyphs.forEach((g, i) => {
    const k = Math.max(0, t - t0 - i * 0.03), n = txt.glyphs.length, side = (i - (n - 1) / 2) / ((n - 1) / 2 || 1);
    g.position.set(g.userData.home.x + side * 1.6 * k * dir + 0.4 * k, g.userData.home.y + 3.0 * k - 6 * k * k, g.userData.home.z + 2.2 * k);
    g.rotation.set(-5 * k, side * 4 * k, side * -3 * k);
  });
}
function slam(txt, t, t0) { // drops from above, lands at t0, squash and settle
  const k = (t - t0 + 0.28) / 0.28, land = t - t0;
  const y = k < 1 ? lerp(3.4, 0, ei(k)) : 0, sq = land > 0 ? Math.exp(-land * 7) * Math.sin(land * 26) * 0.22 : 0;
  txt.grp.scale.set(1 + sq * 0.6, 1 - sq, 1 + sq * 0.6); return y;
}
function slashBar() { const m = new THREE.Mesh(new THREE.BoxGeometry(2.1, 0.075, 0.075), red); m.visible = false; scene.add(m); return m; }
function setSlash(m, t, t0, t1, at) {
  const k = eo((t - t0) / 0.22); m.visible = t > t0 && t < t1;
  m.scale.x = Math.max(0.001, k); m.position.set(at.x - 1.05 * (1 - k), at.y, at.z + 0.18); m.rotation.z = 0.18;
}

function build() {
  // hook: card fan + ₹199, knocked off, ₹21 slams
  [["sun", -1], ["star", 0], ["lovers", 1]].forEach(([n, i]) => fan.push({ c: makeCard(n), i }));
  p199a = makeText("₹199", 0.8, pearlFace, pearlSide); p21a = makeText("₹21", 1.02, goldFace, goldSide);
  p199b = makeText("₹199", 0.8, pearlFace, pearlSide); p21b = makeText("₹21", 1.02, goldFace, goldSide);
  slashA = slashBar(); slashB = slashBar();
  shards(K.sirf1 + 0.02, [0, PT + 0.35, 0.6]); shards(K.sirf2 + 0.02, [0, PT + 0.35, 0.6]);
  petals(K.p21a, 70); petals(K.p21b, 110, 2); petals(K.book, 60);
  coinFountain(K.p21a + 0.02, 10); coinFountain(K.p21b + 0.02, 22);
  burst(K.p21a, [0, PT + 0.5, 0.9], 0xffd27a, 34, 1.6); burst(K.p21b, [0, PT + 0.5, 0.9], 0xffd27a, 46, 2.0); burst(K.p21b + 0.08, [0, PT + 0.5, 0.9], 0xff6fae, 24, 1.4);
  // questions
  qm = makeText("?", 1.55, goldFace, goldSide, 0.22);
  pills = [pill("LOVE LIFE", "heart", 0xe0306e), pill("शादी", "rings", 0xe09a1a), pill("CAREER", "case", 0x7b4fd6)];
  pills[0].pos = [-0.4, 1.72, 0.75]; pills[1].pos = [0.48, 1.3, 0.8]; pills[2].pos = [-0.42, 0.9, 0.85]; pills[0].t = K.love; pills[1].t = K.shaadi; pills[2].t = K.career;
  // expensive: coin rain
  coinRain(K.aur, 60, 0.05, K.isliye);
  // solution
  medal = makeMedal();
  burst(K.ely + 0.15, [0, 1.15, 0.8], 0xffd27a, 30, 1.3); burst(K.basic, [0, 1.0, 0.6], 0xffd27a, 20, 1.6);
  burst(K.paaiye + 0.3, [0, 1.0, 1.3], 0xffd27a, 24, 1.0); burst(K.book, [0.05, 0.62, 1.2], 0xffd27a, 30, 1.2);
}

// camera: one shot per beat, whip between them
const SHOTS = [
  [0, (t) => ({ p: [0, 1.32, lerp(6.4, 5.8, ss(0, K.love, t))], l: [0, 0.86, 0] })],
  [K.love, (t) => { const a = lerp(-0.22, 0.22, ss(K.love, K.lekin, t)); return { p: [Math.sin(a) * 5.9, 1.45, Math.cos(a) * 5.9], l: [0, 1.05, 0] }; }],
  [K.lekin, (t) => ({ p: [0, lerp(2.2, 2.9, ss(K.lekin, K.isliye, t)), lerp(5.9, 5.6, ss(K.lekin, K.isliye, t))], l: [0, 0.6, 0] })],
  [K.isliye, (t) => ({ p: [Math.sin(t * 0.4) * 0.3, lerp(0.85, 1.0, ss(K.isliye, K.keemat, t)), 5.5], l: [0, 1.0, 0] })],
  [K.keemat, (t) => ({ p: [0, 1.3, lerp(6.0, 5.6, ss(K.keemat, K.sawal, t))], l: [0, 0.86, 0] })],
  [K.sawal, (t) => { const back = ss(K.ghar - 0.1, K.ghar + 0.7, t); return { p: [0, lerp(1.2, 1.4, back), lerp(4.95, 5.9, back)], l: [0, lerp(1.12, 1.02, back), 1.1] }; }],
  [K.offer, (t) => { const a = lerp(0.25, -0.1, ss(K.offer, K.cta, t)); return { p: [Math.sin(a) * 5.6, 1.3, Math.cos(a) * 5.6], l: [0, 0.95, 0] }; }],
  [K.cta, (t) => ({ p: [0, 1.25, lerp(5.8, 5.55, ss(K.cta, K.cta + 5, t))], l: [0, 1.05, 0.9] })],
];
function cam(t) {
  let i = 0; while (i + 1 < SHOTS.length && t >= SHOTS[i + 1][0]) i++;
  let c = SHOTS[i][1](t);
  const k = (t - SHOTS[i][0]) / 0.42;
  if (i > 0 && k < 1) { const pv = SHOTS[i - 1][1](t), e = eo(k); c = { p: c.p.map((v, j) => lerp(pv.p[j], v, e)), l: c.l.map((v, j) => lerp(pv.l[j], v, e)) }; }
  // impact shake
  let sh = 0; for (const tt of [K.p21a, K.p21b]) { const d = t - tt; if (d > 0 && d < 0.35) sh += Math.exp(-d * 12) * 0.05; }
  return { p: [c.p[0] + Math.sin(t * 90) * sh, c.p[1] + Math.cos(t * 77) * sh, c.p[2]], l: c.l };
}

function update(t) {
  // lights / mood
  const cool = ss(K.lekin - 0.1, K.lekin + 0.6, t) * (1 - ss(K.isliye - 0.05, K.isliye + 0.3, t));
  const flash = Math.max(0, 1 - Math.abs(t - K.isliye) / 0.35) + Math.max(0, 1 - Math.abs(t - K.p21a) / 0.3) * 0.6 + Math.max(0, 1 - Math.abs(t - K.p21b) / 0.3) * 0.8;
  sky.uniforms.uCool.value = cool; sky.uniforms.uFlash.value = flash;
  spot.intensity = lerp(140, 70, cool) + flash * 60; spot.color.setRGB(lerp(1, 0.75, cool), lerp(0.89, 0.85, cool), lerp(0.72, 1, cool));
  rim.intensity = lerp(1.6, 0.6, cool); floorGlow.material.opacity = lerp(0.35, 0.08, cool);
  pedTop.rotation.z = t * 0.35;

  // ---- card fan (hook) and again for the plan (solution / price)
  const fanA = win(t, -1, K.love - 0.15, 0.01, 0.35), fanB = win(t, K.basic - 0.2, K.sawal - 0.05, 0.6, 0.35);
  fan.forEach(({ c, i }) => {
    const spread = t < K.love ? 1 : eob((t - K.basic + 0.2) / 0.7);
    const faceUp = t > K.basic ? ss(K.basic + 0.2, K.basic + 0.8, t) : 0;
    const a = Math.max(fanA, fanB);
    setCard(c, { x: i * 0.46 * spread, y: PT + 0.72 + Math.abs(i) * -0.04 + Math.sin(t * 1.4 + i) * 0.015, z: -0.32 - Math.abs(i) * 0.05, rx: 0, ry: lerp(PI, 0, faceUp) + i * -0.12, rz: -i * 0.16 * spread, s: 0.86 * Math.max(0.001, a), a: Math.min(1, a * 1.5) });
  });

  // ---- hook prices
  { const home = HOMEP(p199a, 0); p199a.grp.visible = t < K.sirf1 + 1.3; p199a.grp.position.set(home.x, home.y, home.z); p199a.grp.rotation.y = Math.sin(t * 1.2) * 0.12;
    const settle = 1 + 0.06 * (1 - eo(t / 0.5)); p199a.grp.scale.setScalar(settle);
    if (t > K.sirf1) knock(p199a, t, K.sirf1); else p199a.glyphs.forEach((g) => { g.position.copy(g.userData.home); g.rotation.set(0, 0, 0); });
    setSlash(slashA, t, K.ab, K.sirf1 + 0.05, home); }
  { const home = HOMEP(p21a, 0), out = ss(K.love - 0.45, K.love - 0.05, t); p21a.grp.visible = t > K.p21a - 0.3 && out < 1;
    const y = slam(p21a, t, K.p21a); p21a.grp.position.set(home.x, home.y + y - out * 1.2, home.z); p21a.grp.rotation.y = Math.sin(t * 1.5) * 0.15 + out * 3;
    if (out > 0) p21a.grp.scale.setScalar(1 - out); }

  // ---- question mark + pills
  { const inK = eob((t - K.love + 0.1) / 0.5), sink = ss(K.lekin + 1.4, K.aur - 0.1, t); qm.grp.visible = t > K.love - 0.12 && sink < 1;
    qm.grp.position.set(0, PT + 0.05 + qm.h / 2 + 0.12 - sink * 1.4 + Math.sin(t * 2) * 0.03, 0.15); qm.grp.rotation.y = Math.sin(t * 1.4) * 0.55; qm.grp.scale.setScalar(Math.max(0.001, inK)); }
  pills.forEach((p, i) => {
    const k = eob((t - p.t + 0.05) / 0.4), drop = ss(K.lekin + 0.2, K.lekin + 1.2, t), gone = ss(K.lekin + 0.9, K.lekin + 1.4, t);
    p.g.visible = t > p.t - 0.06 && gone < 1;
    const [x, y, z] = p.pos, fy = lerp(y + Math.sin(t * 1.6 + i * 2) * 0.04, 0.16 + i * 0.02, eo(drop) * 1);
    p.g.position.set(x * lerp(1, 1.15, drop), Math.max(0.15, fy - (drop > 0.99 ? 0 : 0)), z + drop * 0.3);
    p.g.rotation.set(drop * 1.2, Math.sin(t * 1.1 + i) * 0.25 * (1 - drop), drop * (i - 1) * 0.6);
    p.g.scale.setScalar(Math.max(0.001, k) * (1 - gone));
    p.body.color.copy(p.col).lerp(new THREE.Color(0x4a4658), drop);
  });

  // ---- medallion (solution)
  { const up = eob((t - K.ely + 0.1) / 0.8), out = ss(K.keemat - 0.2, K.keemat + 0.35, t); medal.visible = t > K.ely - 0.1 && out < 1;
    medal.position.set(0, lerp(PT, 1.25, clamp(up)) + Math.sin(t * 1.5) * 0.02 - out * 0.4, 0.55 - out * 0.8);
    medal.rotation.y = (1 - eo((t - K.ely) / 1.4)) * PI * 4 + Math.sin(t) * 0.1; medal.scale.setScalar(Math.max(0.001, up) * (1 - out) * lerp(1, 0.82, ss(K.basic - 0.1, K.basic + 0.5, t)));
    medal.userData.halo.material.opacity = 0.22 * clamp(up) * (1 - out); }

  // ---- price again: ₹199 drops, slashed, knocked off, ₹21 slams
  { const home = HOMEP(p199b, 0); p199b.grp.visible = t > K.p199b - 0.3 && t < K.sirf2 + 1.3;
    const y = slam(p199b, t, K.p199b); p199b.grp.position.set(home.x, home.y + y, home.z); p199b.grp.rotation.y = Math.sin(t * 1.2) * 0.1;
    if (t > K.sirf2) knock(p199b, t, K.sirf2, -1); else p199b.glyphs.forEach((g) => { g.position.copy(g.userData.home); g.rotation.set(0, 0, 0); });
    setSlash(slashB, t, K.lekin2 + 0.1, K.sirf2 + 0.05, home); }
  { const home = HOMEP(p21b, 0), out = ss(K.sawal - 0.4, K.sawal + 0.1, t); p21b.grp.visible = t > K.p21b - 0.3 && out < 1;
    const y = slam(p21b, t, K.p21b); p21b.grp.position.set(home.x, home.y + y + out * 2.5, home.z); p21b.grp.rotation.y = Math.sin(t * 1.5) * 0.18;
    if (out > 0) p21b.grp.scale.setScalar(1 - out); }

  // ---- phone: ask -> answer -> (home) ... -> booking
  { const a1 = eob((t - K.sawal + 0.1) / 0.6), o1 = ss(K.offer - 0.15, K.offer + 0.35, t), a2 = eob((t - K.cta + 0.05) / 0.6);
    const inA = t < K.offer + 0.4, s = inA ? clamp(a1) * (1 - o1) : clamp(a2);
    phone.visible = (t > K.sawal - 0.12 && t < K.offer + 0.4) || t > K.cta - 0.08;
    const back = ss(K.ghar - 0.1, K.ghar + 0.7, t);
    if (inA) { phone.position.set(0, 1.13 + Math.sin(t * 1.4) * 0.015 - o1 * 1.6, lerp(1.1, 0.9, back)); phone.rotation.set(-0.04, Math.sin(t * 0.8) * 0.08 + (1 - clamp(a1)) * 1.2, 0); phone.scale.setScalar(Math.max(0.001, s) * lerp(0.78, 0.86, back)); }
    else { phone.position.set(0, 1.1 + Math.sin(t * 1.4) * 0.015, 0.9); phone.rotation.set(-0.04, Math.sin(t * 0.8) * 0.06 + (1 - clamp(a2)) * -1.2, 0); phone.scale.setScalar(Math.max(0.001, s) * 0.92); }
    if (phone.visible) drawScreen(t); }

  // ---- diyas ("ghar baithe") and through the CTA
  diyas.forEach((d) => { const a = win(t, K.ghar - 0.1, K.offer - 0.1, 0.4, 0.3) + win(t, K.cta + 0.3, 99, 0.5, 0.3); const k = eob((t - K.ghar + 0.1) / 0.5);
    d.g.visible = a > 0.01; d.g.scale.setScalar(Math.max(0.001, Math.min(a, t < K.offer ? k : 1)));
    const fl = 0.85 + 0.15 * Math.sin(t * 23 + d.ph) * Math.sin(t * 7 + d.ph); d.f1.material.opacity = 0.9 * a * fl; d.f2.material.opacity = a; d.f1.scale.setScalar(0.34 * fl); });

  // ---- hourglass ("seemit samay")
  { const a = eob((t - K.offer + 0.05) / 0.5), out = ss(K.cta - 0.3, K.cta + 0.1, t); hg.visible = t > K.offer - 0.1 && out < 1;
    const flip = eo((t - K.offer - 0.25) / 0.6), run = clamp((t - K.offer - 0.8) / 2.2);
    hg.position.set(0, PT + 0.62 + 0.04 + Math.sin(t * 1.3) * 0.02 + out * 1.5, 0.3); hg.rotation.set(0, t * 0.5, (1 - flip) * PI); hg.scale.setScalar(Math.max(0.001, clamp(a) * (1 - out)));
    sandTop.position.y = 0.26; sandTop.rotation.x = PI; sandTop.scale.setScalar(Math.max(0.001, 1 - run * 0.85));
    sandBot.position.y = -0.48 + 0.15 * run; sandBot.scale.setScalar(Math.max(0.001, 0.25 + run * 0.75)); stream.visible = flip > 0.95 && run < 1; }

  // ---- CTA: the card fan returns behind the phone
  updCoins(t); updPetals(t); updBursts(t); updShards(t);
  const c = cam(t); camera.position.set(...c.p); camera.lookAt(...c.l); camera.updateMatrixWorld();
  spot.target.position.set(0, 0.6, 0.3);
  composer.render();
}

let built = false;
async function init() {
  await Promise.all([document.fonts.load('800 120px "Cinzel"'), document.fonts.load('700 24px "Inter"'), document.fonts.load('800 80px "Baloo"', "शादी ₹21 करियर"), document.fonts.load('700 30px "Baloo"', "सवाल"), document.fonts.ready]);
  LOGO = await loadImg("assets/img/logo.png").catch(() => null);
  SUNIMG = await loadImg("assets/cards/19-sun.jpg").catch(() => null);
  backTex = makeBackTex(LOGO);
  await Promise.all(Object.entries(FILES).map(async ([n, f]) => { const im = await loadImg(`assets/cards/${f}.jpg`); FRONT[n] = canvasTex(512, 864, (x, w, h) => { x.fillStyle = GOLD(x, 0, h); x.fillRect(0, 0, w, h); x.drawImage(im, 9, 9, w - 18, h - 18); }); }));
  build();
  built = true;
  update(window.__hfThreeTime || 0);
}
window.__hf = window.__hf || {};
window.__hf.buildReady = window.__hf.buildReady || {};
window.__hf.buildReady["ely-offer21-studio"] = init();
window.addEventListener("hf-seek", (e) => { if (built) update(e.detail.time); });
