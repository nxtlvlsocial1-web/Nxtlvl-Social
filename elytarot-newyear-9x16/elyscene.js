// Ely Tarot New Year 2026 pick-a-card: the 3D scene (three.js), rendered from HyperFrames time.
// Built from elytarot-xmas-9x16/elyscene.js: same velvet reading table and card choreography; New Year cards (The World,
// Ace of Cups, The Magician), falling gold confetti instead of snow, no tree, gifts or holly. Pure function of t.
import * as THREE from "three";
import { EffectComposer } from "three/addons/postprocessing/EffectComposer.js";
import { RenderPass } from "three/addons/postprocessing/RenderPass.js";
import { UnrealBloomPass } from "three/addons/postprocessing/UnrealBloomPass.js";
import { OutputPass } from "three/addons/postprocessing/OutputPass.js";
import { RoundedBoxGeometry } from "three/addons/geometries/RoundedBoxGeometry.js";
import { mergeGeometries } from "three/addons/utils/BufferGeometryUtils.js";

const W = 1080, H = 1920;
// key times on the voice track (plan/timings.json + word timings)
const T = { pick: 2.92, n1: 3.73, n2: 3.99, n3: 4.42, choose: 4.9, flip1: 6.85, flip2: 11.45, flip3: 16.35, cta: 21.0, end: 28.5 };

let seed = 1225;
const rnd = () => ((seed = (seed * 16807) % 2147483647) / 2147483647);
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const lerp = (a, b, k) => a + (b - a) * k;
const ss = (a, b, t) => { const k = clamp((t - a) / (b - a)); return k * k * (3 - 2 * k); };
const eo = (k) => 1 - Math.pow(1 - clamp(k), 3);
const backOut = (k, s = 1.7) => { k = clamp(k) - 1; return k * k * ((s + 1) * k + s) + 1; };
function track(keys) {
  return (t) => {
    if (t <= keys[0][0]) return keys[0][1];
    for (let i = 1; i < keys.length; i++) {
      if (t <= keys[i][0]) { const [t0, a] = keys[i - 1], [t1, b] = keys[i]; const k = ss(t0, t1, t); return a.map((x, j) => lerp(x, b[j], k)); }
    }
    return keys[keys.length - 1][1];
  };
}

// ---------- renderer ----------
const canvas = document.getElementById("gl");
const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, preserveDrawingBuffer: true });
renderer.setPixelRatio(1);
renderer.setSize(W, H, false);
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.05;
const scene = new THREE.Scene();
scene.fog = new THREE.Fog(0x13072e, 9, 26);
const camera = new THREE.PerspectiveCamera(40, W / H, 0.1, 100);
const composer = new EffectComposer(renderer);
composer.setPixelRatio(1);
composer.setSize(W, H);
composer.addPass(new RenderPass(scene, camera));
composer.addPass(new UnrealBloomPass(new THREE.Vector2(W / 2, H / 2), 0.55, 0.5, 0.88));
composer.addPass(new OutputPass());

// ---------- background: night gradient with stars ----------
const bg = new THREE.Mesh(new THREE.SphereGeometry(50, 32, 16), new THREE.ShaderMaterial({
  side: THREE.BackSide, depthWrite: false, fog: false,
  vertexShader: `varying vec3 vP; void main(){ vP = normalize(position); gl_Position = projectionMatrix * modelViewMatrix * vec4(position,1.0); }`,
  fragmentShader: `varying vec3 vP; void main(){ float y = vP.y; vec3 a = vec3(0.075,0.027,0.18); vec3 b = vec3(0.22,0.07,0.36); vec3 c = vec3(0.04,0.015,0.11);
    vec3 col = mix(b, a, smoothstep(-0.1, 0.5, y)); col = mix(col, c, smoothstep(0.5, 1.0, y));
    float glow = pow(max(0.0, 1.0 - length(vP.xy - vec2(0.0, 0.15)) * 1.2), 3.0); col += vec3(0.35,0.12,0.45) * glow * 0.5;
    gl_FragColor = vec4(col, 1.0); }`,
}));
scene.add(bg);
{
  const p = [];
  for (let i = 0; i < 500; i++) { const th = rnd() * Math.PI * 2, y = rnd(), r = Math.sqrt(1 - y * y); p.push(Math.cos(th) * r * 45, y * 45, Math.sin(th) * r * 45 - 5); }
  const g = new THREE.BufferGeometry(); g.setAttribute("position", new THREE.Float32BufferAttribute(p, 3));
  scene.add(new THREE.Points(g, new THREE.PointsMaterial({ color: 0xfff1d6, size: 2, sizeAttenuation: false, fog: false, transparent: true, opacity: 0.8 })));
}

// ---------- helpers ----------
function sprite(col, size, opacity = 1) {
  const c = document.createElement("canvas"); c.width = c.height = 128;
  const x = c.getContext("2d"); const g = x.createRadialGradient(64, 64, 0, 64, 64, 64);
  g.addColorStop(0, "rgba(255,255,255,1)"); g.addColorStop(0.22, col); g.addColorStop(1, "rgba(0,0,0,0)");
  x.fillStyle = g; x.fillRect(0, 0, 128, 128);
  const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: new THREE.CanvasTexture(c), transparent: true, opacity, depthWrite: false, blending: THREE.AdditiveBlending }));
  s.scale.setScalar(size); return s;
}
const std = (color, o = {}) => new THREE.MeshStandardMaterial({ color, roughness: 0.8, ...o });

// ---------- lights ----------
const hemi = new THREE.HemisphereLight(0x8a6ad0, 0x1a0830, 0.9);
scene.add(hemi);
const key = new THREE.SpotLight(0xffd9a8, 40, 14, 0.55, 0.6, 1.6);
key.position.set(1.5, 5.5, 3.5); key.target.position.set(0, 1.0, 0);
key.castShadow = true; key.shadow.mapSize.set(1024, 1024); key.shadow.bias = -0.0015;
scene.add(key, key.target);
const rim = new THREE.PointLight(0xff4fb8, 14, 9, 1.5); rim.position.set(-1.8, 2.8, -2.2); scene.add(rim);
const cardLight = new THREE.PointLight(0xffd27a, 0, 3.5, 1.6); scene.add(cardLight);

// ---------- table ----------
const table = new THREE.Group();
const cloth = new THREE.Mesh(new THREE.CylinderGeometry(2.3, 2.45, 0.12, 64), std(0x3b1263, { roughness: 0.95 }));
cloth.position.y = 0.69; cloth.receiveShadow = true;
const drape = new THREE.Mesh(new THREE.CylinderGeometry(2.45, 2.6, 0.7, 64, 1, true), std(0x2c0c4c, { roughness: 1, side: THREE.DoubleSide }));
drape.position.y = 0.3;
const trim = new THREE.Mesh(new THREE.TorusGeometry(2.36, 0.025, 8, 120), std(0xe2b04a, { metalness: 0.7, roughness: 0.3, emissive: 0x6a4a10, emissiveIntensity: 0.4 }));
trim.rotation.x = Math.PI / 2; trim.position.y = 0.755;
const ringIn = new THREE.Mesh(new THREE.TorusGeometry(1.25, 0.012, 6, 120), std(0xe2b04a, { metalness: 0.7, roughness: 0.3, emissive: 0x6a4a10, emissiveIntensity: 0.6 }));
ringIn.rotation.x = Math.PI / 2; ringIn.position.y = 0.752;
table.add(cloth, drape, trim, ringIn);
scene.add(table);
// candles
const flames = [];
function candle(x, z, h) {
  const g = new THREE.Group();
  const wax = new THREE.Mesh(new THREE.CylinderGeometry(0.07, 0.075, h, 16), std(0xfff1df, { roughness: 0.6, emissive: 0x3a1a00, emissiveIntensity: 0.2 }));
  wax.position.y = h / 2; wax.castShadow = true;
  const holder = new THREE.Mesh(new THREE.CylinderGeometry(0.12, 0.14, 0.04, 20), std(0xe2b04a, { metalness: 0.8, roughness: 0.3 }));
  const flame = new THREE.Mesh(new THREE.SphereGeometry(0.035, 10, 8), new THREE.MeshBasicMaterial({ color: 0xffd27a }));
  flame.scale.set(1, 2, 1); flame.position.y = h + 0.06;
  const glow = sprite("rgba(255,170,60,.85)", 0.55, 0.9); glow.position.y = h + 0.06;
  const light = new THREE.PointLight(0xffa850, 2.2, 3.2, 1.8); light.position.y = h + 0.12;
  g.add(holder, wax, flame, glow, light);
  g.position.set(x, 0.75, z);
  scene.add(g); flames.push({ flame, glow, light, ph: rnd() * 6 });
}
candle(-1.05, 0.55, 0.42); candle(-1.32, 0.15, 0.28); candle(1.12, 0.45, 0.36);
// scattered gold stars on the cloth
{
  const sh = new THREE.Shape();
  for (let i = 0; i < 10; i++) { const r = i % 2 ? 0.02 : 0.05, a = (i / 10) * Math.PI * 2 - Math.PI / 2; i ? sh.lineTo(Math.cos(a) * r, Math.sin(a) * r) : sh.moveTo(Math.cos(a) * r, Math.sin(a) * r); }
  const geo = new THREE.ShapeGeometry(sh);
  const m = std(0xffcc55, { metalness: 0.8, roughness: 0.25, emissive: 0x7a5010, emissiveIntensity: 0.6, side: THREE.DoubleSide });
  for (let i = 0; i < 26; i++) {
    const s = new THREE.Mesh(geo, m); const a = rnd() * Math.PI * 2, r = 0.5 + rnd() * 1.6;
    s.position.set(Math.cos(a) * r, 0.758, Math.sin(a) * r * 0.9 + 0.2); s.rotation.x = -Math.PI / 2; s.rotation.z = rnd() * 3; s.scale.setScalar(0.7 + rnd() * 0.8);
    scene.add(s);
  }
}
// holly sprigs
function holly(x, z, rot) {
  const g = new THREE.Group();
  const leafM = std(0x1f7a4a, { roughness: 0.5, side: THREE.DoubleSide });
  for (const s of [-1, 1]) { const l = new THREE.Mesh(new THREE.CircleGeometry(0.09, 7), leafM); l.scale.set(1, 0.42, 1); l.rotation.set(-Math.PI / 2, 0, s * 0.6); l.position.set(s * 0.08, 0.005, 0); g.add(l); }
  for (let i = 0; i < 3; i++) { const b = new THREE.Mesh(new THREE.SphereGeometry(0.028, 10, 8), std(0xd8202f, { roughness: 0.3, emissive: 0x500000, emissiveIntensity: 0.4 })); b.position.set((i - 1) * 0.03, 0.03, 0.02 * (i % 2)); g.add(b); }
  g.position.set(x, 0.76, z); g.rotation.y = rot; scene.add(g);
}
// (no holly in the New Year cut)

// ---------- Christmas tree + lights ----------
const tree = new THREE.Group();
const bulbs = [];
{
  const trunk = new THREE.Mesh(new THREE.CylinderGeometry(0.08, 0.12, 0.5, 8), std(0x4a2a1a)); trunk.position.y = 0.25; tree.add(trunk);
  for (let i = 0; i < 4; i++) {
    const c = new THREE.Mesh(new THREE.ConeGeometry(1.0 - i * 0.2, 1.0, 9), std(0x145a3a, { roughness: 0.9, flatShading: true }));
    c.position.y = 0.75 + i * 0.55; tree.add(c);
  }
  const top = new THREE.Mesh(new THREE.OctahedronGeometry(0.16, 0), new THREE.MeshBasicMaterial({ color: 0xffd25a }));
  top.position.y = 3.0; tree.add(top); const tg = sprite("rgba(255,200,80,.9)", 1.1); tg.position.y = 3.0; tree.add(tg);
  const cols = [0xff4f8b, 0xffc84a, 0x6ad8ff, 0xb37bff, 0xffffff];
  for (let i = 0; i < 46; i++) {
    const u = i / 46, y = 0.45 + u * 2.35, r = (1.0 - u * 0.85) * 0.95, a = i * 2.4;
    const b = new THREE.Mesh(new THREE.SphereGeometry(0.035, 8, 6), new THREE.MeshBasicMaterial({ color: cols[i % 5] }));
    b.position.set(Math.cos(a) * r, y, Math.sin(a) * r); tree.add(b); bulbs.push({ m: b, ph: rnd() * 6, c: new THREE.Color(cols[i % 5]) });
  }
  for (let i = 0; i < 12; i++) {
    const u = rnd(), y = 0.5 + u * 2.1, r = (1.0 - (y - 0.45) / 2.35 * 0.85) * 0.92, a = rnd() * 6.28;
    const o = new THREE.Mesh(new THREE.SphereGeometry(0.075, 14, 10), std([0xd8202f, 0xe2b04a, 0x9a4adf][i % 3], { metalness: 0.7, roughness: 0.25 }));
    o.position.set(Math.cos(a) * r, y, Math.sin(a) * r); tree.add(o);
  }
}
tree.position.set(-2.1, 0, -2.6); tree.scale.setScalar(1.15); tree.visible = false;
scene.add(tree);
// presents
function gift(x, z, s, col, rib) {
  const g = new THREE.Group();
  const box = new THREE.Mesh(new RoundedBoxGeometry(s, s * 0.8, s, 2, 0.02), std(col, { roughness: 0.5 })); box.position.y = s * 0.4; box.castShadow = true;
  const r1 = new THREE.Mesh(new THREE.BoxGeometry(s * 1.02, s * 0.82, s * 0.14), std(rib, { metalness: 0.5, roughness: 0.3 })); r1.position.y = s * 0.4;
  const r2 = r1.clone(); r2.rotation.y = Math.PI / 2;
  g.add(box, r1, r2); g.position.set(x, 0, z); scene.add(g);
}
// (no gifts in the New Year cut)
// background bokeh lights (string lights out of focus)
const bokeh = [];
{
  const cols = ["rgba(255,90,160,.8)", "rgba(255,200,90,.8)", "rgba(160,110,255,.8)", "rgba(120,220,255,.7)"];
  for (let i = 0; i < 34; i++) {
    const s = sprite(cols[i % 4], 0.35 + rnd() * 0.55, 0.55);
    s.position.set((rnd() - 0.5) * 9, 1.4 + rnd() * 4.5, -4.5 - rnd() * 3);
    scene.add(s); bokeh.push({ s, ph: rnd() * 6, base: s.material.opacity });
  }
}

// ---------- snow ----------
const SN = 900;
const snowGeo = new THREE.BufferGeometry();
const snow0 = new Float32Array(SN * 4);
for (let i = 0; i < SN; i++) { snow0[i * 4] = (rnd() - 0.5) * 9; snow0[i * 4 + 1] = rnd() * 6.5; snow0[i * 4 + 2] = -4 + rnd() * 7.5; snow0[i * 4 + 3] = 0.25 + rnd() * 0.35; }
snowGeo.setAttribute("position", new THREE.Float32BufferAttribute(new Float32Array(SN * 3), 3));
const snowTex = (() => { const c = document.createElement("canvas"); c.width = c.height = 32; const x = c.getContext("2d"); const g = x.createRadialGradient(16, 16, 0, 16, 16, 16); g.addColorStop(0, "rgba(255,255,255,1)"); g.addColorStop(1, "rgba(255,255,255,0)"); x.fillStyle = g; x.fillRect(0, 0, 32, 32); return new THREE.CanvasTexture(c); })();
const snow = new THREE.Points(snowGeo, new THREE.PointsMaterial({ map: snowTex, size: 0.055, transparent: true, depthWrite: false, opacity: 0.95, color: 0xffd27a, blending: THREE.AdditiveBlending })); // gold confetti
scene.add(snow);
// gold dust around the cards
const DN = 160;
const dustGeo = new THREE.BufferGeometry();
const dust0 = new Float32Array(DN * 4);
for (let i = 0; i < DN; i++) { dust0[i * 4] = rnd() * Math.PI * 2; dust0[i * 4 + 1] = 0.6 + rnd() * 1.6; dust0[i * 4 + 2] = 0.9 + rnd() * 1.6; dust0[i * 4 + 3] = 0.2 + rnd() * 0.5; }
dustGeo.setAttribute("position", new THREE.Float32BufferAttribute(new Float32Array(DN * 3), 3));
const dust = new THREE.Points(dustGeo, new THREE.PointsMaterial({ map: snowTex, size: 0.035, transparent: true, depthWrite: false, color: 0xffd27a, blending: THREE.AdditiveBlending }));
scene.add(dust);

// ---------- cards ----------
const CW = 0.64, CH = 1.08, CD = 0.014;
const GOLD = (x, y0, y1) => { const g = x.createLinearGradient(0, y0, 0, y1); g.addColorStop(0, "#fff0b8"); g.addColorStop(0.45, "#f2c24f"); g.addColorStop(1, "#c98a22"); return g; };
function cardBase(x, w, h) {
  const g = x.createLinearGradient(0, 0, w, h); g.addColorStop(0, "#2c0f5c"); g.addColorStop(0.55, "#1a0840"); g.addColorStop(1, "#13072e");
  x.fillStyle = g; x.fillRect(0, 0, w, h);
  x.strokeStyle = GOLD(x, 0, h); x.lineWidth = 10; x.strokeRect(22, 22, w - 44, h - 44);
  x.lineWidth = 3; x.strokeRect(42, 42, w - 84, h - 84);
  for (const [cx, cy] of [[42, 42], [w - 42, 42], [42, h - 42], [w - 42, h - 42]]) { x.beginPath(); x.arc(cx, cy, 9, 0, Math.PI * 2); x.fillStyle = "#f2c24f"; x.fill(); }
}
function star(x, cx, cy, r1, r2, n) { x.beginPath(); for (let i = 0; i < n * 2; i++) { const r = i % 2 ? r2 : r1, a = (i / (n * 2)) * Math.PI * 2 - Math.PI / 2; i ? x.lineTo(cx + Math.cos(a) * r, cy + Math.sin(a) * r) : x.moveTo(cx + Math.cos(a) * r, cy + Math.sin(a) * r); } x.closePath(); }
function cardFront(kind) {
  const w = 640, h = 1080, c = document.createElement("canvas"); c.width = w; c.height = h; const x = c.getContext("2d");
  cardBase(x, w, h);
  x.fillStyle = GOLD(x, 0, h); x.strokeStyle = GOLD(x, 0, h); x.textAlign = "center"; x.textBaseline = "middle";
  const roman = { star: "XXI", sun: "ACE", wheel: "I" }[kind];
  const name = { star: "THE WORLD", sun: "ACE OF CUPS", wheel: "THE MAGICIAN" }[kind];
  x.font = '700 64px "Cinzel"'; x.fillText(roman, w / 2, 118);
  x.font = `700 ${kind === "star" ? 62 : 52}px "Cinzel"`; x.fillText(name, w / 2, h - 118);
  const cx = w / 2, cy = h / 2 - 10;
  x.lineWidth = 6; x.lineJoin = "round"; x.lineCap = "round";
  if (kind === "star") {            // THE WORLD: laurel wreath around a star, four corner stars
    x.beginPath(); x.ellipse(cx, cy, 175, 260, 0, 0, Math.PI * 2); x.stroke();
    for (let i = 0; i < 26; i++) { const a = (i / 26) * Math.PI * 2, ex = cx + Math.cos(a) * 175, ey = cy + Math.sin(a) * 260; x.beginPath(); x.ellipse(ex, ey, 22, 9, a + Math.PI / 2 + 0.6, 0, Math.PI * 2); x.fill(); }
    star(x, cx, cy, 110, 42, 8); x.stroke(); star(x, cx, cy, 58, 22, 8); x.fill();
    for (const [sx, sy] of [[cx - 230, cy - 330], [cx + 230, cy - 330], [cx - 230, cy + 330], [cx + 230, cy + 330]]) { star(x, sx, sy, 26, 10, 5); x.fill(); }
  } else if (kind === "sun") {      // ACE OF CUPS: a chalice with five streams and a dove-star above
    x.beginPath(); x.moveTo(cx - 130, cy - 70); x.quadraticCurveTo(cx - 120, cy + 110, cx, cy + 120); x.quadraticCurveTo(cx + 120, cy + 110, cx + 130, cy - 70); x.closePath(); x.stroke();
    x.beginPath(); x.ellipse(cx, cy - 70, 130, 26, 0, 0, Math.PI * 2); x.stroke();
    x.beginPath(); x.moveTo(cx, cy + 120); x.lineTo(cx, cy + 230); x.stroke(); x.beginPath(); x.ellipse(cx, cy + 240, 90, 18, 0, 0, Math.PI * 2); x.fill();
    for (let i = -2; i <= 2; i++) { x.beginPath(); x.moveTo(cx + i * 40, cy - 60); x.bezierCurveTo(cx + i * 70, cy + 40, cx + i * 110, cy + 160, cx + i * 130, cy + 300); x.stroke(); }
    star(x, cx, cy - 210, 48, 18, 8); x.fill();
    for (let i = 0; i < 6; i++) { const a = -Math.PI / 2 + (i - 2.5) * 0.35; x.beginPath(); x.moveTo(cx + Math.cos(a) * 70, cy - 210 + Math.sin(a) * 70); x.lineTo(cx + Math.cos(a) * 120, cy - 210 + Math.sin(a) * 120); x.stroke(); }
  } else {                          // THE MAGICIAN: infinity sign above a raised wand, table with the four tools
    x.lineWidth = 9; x.beginPath(); for (let i = 0; i <= 80; i++) { const u = (i / 80) * Math.PI * 2, d = 1 + Math.sin(u) ** 2; const px = cx + 120 * Math.cos(u) / d, py = cy - 230 + 120 * Math.sin(u) * Math.cos(u) / d; i ? x.lineTo(px, py) : x.moveTo(px, py); } x.stroke(); x.lineWidth = 6;
    x.beginPath(); x.moveTo(cx, cy - 120); x.lineTo(cx, cy + 150); x.stroke(); star(x, cx, cy - 140, 30, 12, 6); x.fill();
    x.beginPath(); x.moveTo(cx - 220, cy + 190); x.lineTo(cx + 220, cy + 190); x.stroke();
    x.beginPath(); x.moveTo(cx - 170, cy + 180); x.quadraticCurveTo(cx - 170, cy + 120, cx - 130, cy + 120); x.quadraticCurveTo(cx - 90, cy + 120, cx - 90, cy + 180); x.stroke();
    x.beginPath(); x.arc(cx + 130, cy + 150, 32, 0, Math.PI * 2); x.stroke(); star(x, cx + 130, cy + 150, 18, 7, 5); x.fill();
    x.beginPath(); x.moveTo(cx - 40, cy + 185); x.lineTo(cx - 40, cy + 110); x.moveTo(cx + 40, cy + 185); x.lineTo(cx + 40, cy + 110); x.stroke();
    for (let i = 0; i < 5; i++) { x.beginPath(); x.arc(cx - 160 + i * 80, cy + 300, 22, 0, Math.PI * 2); x.stroke(); }
  }
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t;
}
function cardBack() {
  const w = 640, h = 1080, c = document.createElement("canvas"); c.width = w; c.height = h; const x = c.getContext("2d");
  cardBase(x, w, h);
  const cx = w / 2, cy = h / 2 - 20;
  x.strokeStyle = GOLD(x, 0, h); x.fillStyle = GOLD(x, 0, h); x.lineWidth = 4;
  for (const r of [230, 200, 120]) { x.beginPath(); x.arc(cx, cy, r, 0, Math.PI * 2); x.stroke(); }
  for (let i = 0; i < 12; i++) { const a = (i / 12) * Math.PI * 2; x.beginPath(); x.moveTo(cx + Math.cos(a) * 120, cy + Math.sin(a) * 120); x.lineTo(cx + Math.cos(a) * 200, cy + Math.sin(a) * 200); x.stroke(); }
  star(x, cx, cy, 90, 36, 8); x.fill();
  // crescent moons
  for (const s of [-1, 1]) { x.beginPath(); x.arc(cx + s * 160, cy - 330, 34, 0, Math.PI * 2); x.fill(); x.globalCompositeOperation = "destination-out"; x.beginPath(); x.arc(cx + s * 160 + s * 14, cy - 336, 30, 0, Math.PI * 2); x.fill(); x.globalCompositeOperation = "source-over"; }
  x.textAlign = "center"; x.textBaseline = "middle"; x.font = '700 50px "Cinzel"'; x.fillText("ELY TAROT", cx, h - 150);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t;
}
const cards = [];
function buildCards() {
  const back = cardBack();
  ["star", "sun", "wheel"].forEach((kind, i) => {
    const front = cardFront(kind);
    const edge = std(0xe2b04a, { metalness: 0.8, roughness: 0.3, emissive: 0x5a3a08, emissiveIntensity: 0.5 });
    const fm = new THREE.MeshStandardMaterial({ map: front, emissiveMap: front, emissive: 0xffffff, emissiveIntensity: 0.12, roughness: 0.6 });
    const bm = new THREE.MeshStandardMaterial({ map: back, emissiveMap: back, emissive: 0xffffff, emissiveIntensity: 0.2, roughness: 0.5 });
    const m = new THREE.Mesh(new RoundedBoxGeometry(CW, CH, CD, 2, 0.006), [edge, edge, edge, edge, fm, bm]);
    m.castShadow = true;
    const g = new THREE.Group(); g.add(m);
    const halo = sprite("rgba(255,190,90,.75)", 1.9, 0); halo.position.z = -0.05; g.add(halo);
    scene.add(g);
    cards.push({ g, m, fm, halo, i });
  });
}
// sparkle bursts at each flip
const bursts = [T.flip1, T.flip2, T.flip3].map((t0, i) => {
  const grp = new THREE.Group(); const parts = [];
  for (let k = 0; k < 26; k++) { const s = sprite(k % 3 ? "rgba(255,210,110,.9)" : "rgba(255,120,200,.9)", 0.12 + rnd() * 0.12, 0); grp.add(s); parts.push({ s, a: rnd() * Math.PI * 2, b: (rnd() - 0.5) * 1.2, v: 0.6 + rnd() * 1.1 }); }
  scene.add(grp); return { grp, parts, t0, i };
});

// ---------- choreography ----------
const SLOT = [-0.78, 0, 0.78];
const FLIP = [T.flip1, T.flip2, T.flip3];
function cardPose(i, t) {
  // start: a fanned stack; at "pick a card" they spread into a row, number pulses; then each flips and lifts
  const fan = 1 - ss(T.pick - 0.2, T.pick + 0.6, t);
  let x = lerp(SLOT[i], (i - 1) * 0.18, fan), y = 1.55 + Math.sin(t * 1.4 + i) * 0.035, z = lerp(0, (1 - i) * 0.04, fan);
  let rz = lerp(0, (1 - i) * -0.22, fan), ry = Math.PI, rx = -0.08;
  // number pulses
  const nT = [T.n1, T.n2, T.n3][i]; const pulse = Math.max(0, 1 - Math.abs(t - nT - 0.12) / 0.25);
  y += pulse * 0.12;
  // waiting wiggle (pick now)
  if (t > T.choose && t < FLIP[0] - 0.4) rz += Math.sin(t * 9 + i * 2) * 0.03;
  // flip
  const f = FLIP[i];
  const fk = clamp((t - f) / 0.55);
  const lift = Math.sin(fk * Math.PI) * 0.28;
  ry = Math.PI * (1 - eo(fk)) + (fk > 0 ? Math.sin(fk * Math.PI) * 0.0 : 0);
  y += lift; z += Math.sin(fk * Math.PI) * 0.35 + (t > f ? 0.25 * ss(f, f + 0.6, t) * (1 - ss(f + 3.3, f + 3.9, t)) : 0);
  const scl = 1 + 0.18 * ss(f, f + 0.6, t) * (1 - ss(f + 3.4, f + 4.0, t));
  // CTA: rise into a fan behind the logo
  const c = ss(T.cta, T.cta + 1.1, t);
  x = lerp(x, (i - 1) * 0.62, c); y = lerp(y, 2.6 + (i === 1 ? 0.06 : 0), c); z = lerp(z, -0.4 - (i === 1 ? 0 : 0.08), c);
  rz = lerp(rz, (1 - i) * 0.24, c); rx = lerp(rx, -0.05, c);
  return { x, y, z, rx, ry, rz, scl: scl * lerp(1, 0.92, c) };
}
const CAM = [
  [0.0, [0, 2.9, 6.6], [0, 1.6, 0]],
  [2.8, [0, 2.4, 5.6], [0, 1.65, 0]],
  [6.0, [0, 2.3, 5.3], [0, 1.65, 0]],
  [6.8, [SLOT[0] * 0.6, 2.05, 4.5], [SLOT[0] * 0.8, 1.64, 0]],
  [10.4, [SLOT[0] * 0.5, 2.05, 4.3], [SLOT[0] * 0.8, 1.64, 0]],
  [11.25, [0, 2.05, 4.5], [0, 1.64, 0]],
  [15.4, [0, 2.05, 4.3], [0, 1.64, 0]],
  [16.25, [SLOT[2] * 0.6, 2.05, 4.5], [SLOT[2] * 0.8, 1.64, 0]],
  [20.7, [SLOT[2] * 0.5, 2.05, 4.3], [SLOT[2] * 0.8, 1.64, 0]],
  [22.1, [0, 2.6, 6.4], [0, 2.15, 0]],
  [28.5, [0, 2.75, 6.9], [0, 2.2, 0]],
];
const camPos = track(CAM.map(([t, p]) => [t, p]));
const camTgt = track(CAM.map(([t, , g]) => [t, g]));
const tmp = new THREE.Vector3();
const labels = Array.from(document.querySelectorAll("[data-card]"));

function renderAt(t) {
  // candles flicker (deterministic)
  flames.forEach((f) => { const k = 0.85 + 0.15 * Math.sin(t * 13 + f.ph) * Math.sin(t * 7.3 + f.ph * 2); f.light.intensity = 2.2 * k; f.glow.material.opacity = 0.75 * k; f.flame.scale.set(1, 2 * k, 1); });
  bulbs.forEach((b) => { const k = 0.55 + 0.45 * (0.5 + 0.5 * Math.sin(t * 2.2 + b.ph)); b.m.material.color.copy(b.c).multiplyScalar(k * 1.6); });
  bokeh.forEach((b) => { b.s.material.opacity = b.base * (0.6 + 0.4 * Math.sin(t * 1.3 + b.ph)); });
  // snow
  const sp = snowGeo.attributes.position;
  for (let i = 0; i < SN; i++) {
    const x0 = snow0[i * 4], y0 = snow0[i * 4 + 1], z0 = snow0[i * 4 + 2], v = snow0[i * 4 + 3];
    let y = (y0 - t * v) % 6.5; if (y < 0) y += 6.5;
    sp.setXYZ(i, x0 + Math.sin(t * 0.8 + i) * 0.12, y, z0);
  }
  sp.needsUpdate = true;
  // gold dust orbiting the cards
  const dp = dustGeo.attributes.position;
  for (let i = 0; i < DN; i++) {
    const a = dust0[i * 4] + t * dust0[i * 4 + 3], r = dust0[i * 4 + 2], h = dust0[i * 4 + 1];
    dp.setXYZ(i, Math.cos(a) * r, 0.8 + h + Math.sin(t * 0.7 + i) * 0.05, Math.sin(a) * r * 0.6);
  }
  dp.needsUpdate = true;
  // cards
  let glowAt = null;
  cards.forEach((c) => {
    const p = cardPose(c.i, t);
    c.g.position.set(p.x, p.y, p.z); c.g.rotation.set(p.rx, p.ry, p.rz); c.g.scale.setScalar(p.scl);
    const f = FLIP[c.i];
    const lit = ss(f + 0.2, f + 0.6, t);
    c.halo.material.opacity = 0.55 * lit * (1 - 0.55 * ss(f + 3.4, f + 4.2, t)) + 0.35 * ss(T.cta, T.cta + 1, t);
    c.fm.emissiveIntensity = 0.12 + 0.1 * lit * (1 - ss(f + 3.4, f + 4.2, t));
    if (t > f && t < f + 4.2) glowAt = c.g.position;
  });
  if (glowAt) { cardLight.position.set(glowAt.x, glowAt.y + 0.8, glowAt.z + 0.9); cardLight.intensity = 1.2; } else cardLight.intensity = 0;
  // bursts
  bursts.forEach((b) => {
    const k = (t - b.t0 - 0.35) / 1.2;
    b.grp.visible = k > 0 && k < 1;
    if (!b.grp.visible) return;
    const c = cards[b.i].g.position;
    b.parts.forEach((p) => {
      const r = eo(k) * p.v;
      p.s.position.set(c.x + Math.cos(p.a) * r * 0.9, c.y + Math.sin(p.a) * r + p.b * 0.2 - k * 0.2, c.z + 0.2);
      p.s.material.opacity = (1 - k) * 0.95;
    });
  });
  const cp = camPos(t), ct = camTgt(t);
  camera.position.set(cp[0], cp[1], cp[2]);
  camera.lookAt(ct[0], ct[1], ct[2]);
  camera.updateMatrixWorld();
  // number labels under the cards
  labels.forEach((el) => {
    const c = cards[+el.dataset.card];
    tmp.copy(c.g.position); tmp.y -= 0.66; tmp.project(camera);
    el.style.left = `${((tmp.x + 1) / 2) * W}px`; el.style.top = `${((1 - tmp.y) / 2) * H}px`;
  });
  composer.render();
}

let built = false;
async function build() {
  await Promise.all([document.fonts.load('700 64px "Cinzel"'), document.fonts.ready]);
  buildCards();
  built = true;
  renderAt(window.__hfThreeTime || 0);
}
window.__hf = window.__hf || {};
window.__hf.buildReady = window.__hf.buildReady || {};
window.__hf.buildReady["ely-ny-3d"] = build();
window.addEventListener("hf-seek", (e) => { if (built) renderAt(e.detail.time); });
window.__elyRender = (t) => renderAt(t); // local debugging only
