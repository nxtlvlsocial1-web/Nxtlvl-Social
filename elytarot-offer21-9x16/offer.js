// Ely Tarot ₹21 offer ads (Hindi, 9:16; episodes: short = 13 s cut of the client VO): the 3D layer (three.js), a pure function of HyperFrames time.
// window.__CFG (written by build/make.py) holds the cue times from the voiceover's word timings.
// Shared engine from elytarot-2027-9x16/y27.js (sky, snow, bokeh, card rig with the branded Ely back, gift box, bursts, fireworks, post chain).
import * as THREE from "three";
import { EffectComposer } from "three/addons/postprocessing/EffectComposer.js";
import { RenderPass } from "three/addons/postprocessing/RenderPass.js";
import { UnrealBloomPass } from "three/addons/postprocessing/UnrealBloomPass.js";
import { OutputPass } from "three/addons/postprocessing/OutputPass.js";
import { RoundedBoxGeometry } from "three/addons/geometries/RoundedBoxGeometry.js";
import { RoomEnvironment } from "three/addons/environments/RoomEnvironment.js";

const CFG = window.__CFG;
const { W, H, T, ep } = CFG;

let seed = 2412;
const rnd = () => ((seed = (seed * 16807) % 2147483647) / 2147483647);
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const lerp = (a, b, k) => a + (b - a) * k;
const ss = (a, b, t) => { const k = clamp((t - a) / (b - a)); return k * k * (3 - 2 * k); };
const eo = (k) => 1 - Math.pow(1 - clamp(k), 3);
const eob = (k) => { k = clamp(k); const c = 1.7; return 1 + (c + 1) * Math.pow(k - 1, 3) + c * Math.pow(k - 1, 2); }; // back.out
const PI = Math.PI;

// ---------- renderer ----------
const canvas = document.getElementById("gl");
const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, preserveDrawingBuffer: true });
renderer.setPixelRatio(1);
renderer.setSize(W, H, false);
renderer.toneMapping = THREE.NeutralToneMapping;
renderer.toneMappingExposure = 1.0;
renderer.setClearColor(0x000000, 1);
const scene = new THREE.Scene();
const pmrem = new THREE.PMREMGenerator(renderer);
scene.environment = pmrem.fromScene(new RoomEnvironment(), 0.04).texture;
scene.environmentIntensity = 0.55;
const camera = new THREE.PerspectiveCamera(40, W / H, 0.05, 140);
const composer = new EffectComposer(renderer, new THREE.WebGLRenderTarget(W, H, { type: THREE.HalfFloatType, samples: 4 }));
composer.setPixelRatio(1);
composer.setSize(W, H);
composer.addPass(new RenderPass(scene, camera));
const bloom = new UnrealBloomPass(new THREE.Vector2(W / 2, H / 2), 0.55, 0.5, 0.86);
composer.addPass(bloom);
composer.addPass(new OutputPass());

scene.add(new THREE.HemisphereLight(0xb9a0ff, 0x1a0a30, 0.9));
const key = new THREE.DirectionalLight(0xffe2b0, 2.2); key.position.set(2.5, 3.5, 5); scene.add(key);
const rim = new THREE.DirectionalLight(0xc08cff, 1.6); rim.position.set(-3, 1.5, -3); scene.add(rim);

// ---------- textures ----------
const canvasTex = (w, h, draw) => { const c = document.createElement("canvas"); c.width = w; c.height = h; draw(c.getContext("2d"), w, h); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t; };
const glowTex = canvasTex(128, 128, (x) => { const g = x.createRadialGradient(64, 64, 0, 64, 64, 64); g.addColorStop(0, "rgba(255,255,255,1)"); g.addColorStop(0.25, "rgba(255,255,255,.5)"); g.addColorStop(1, "rgba(255,255,255,0)"); x.fillStyle = g; x.fillRect(0, 0, 128, 128); });
glowTex.colorSpace = THREE.NoColorSpace;
const dotTex = canvasTex(32, 32, (x) => { const g = x.createRadialGradient(16, 16, 0, 16, 16, 16); g.addColorStop(0, "rgba(255,255,255,1)"); g.addColorStop(0.5, "rgba(255,255,255,.6)"); g.addColorStop(1, "rgba(255,255,255,0)"); x.fillStyle = g; x.fillRect(0, 0, 32, 32); });
dotTex.colorSpace = THREE.NoColorSpace;
function sprite(color, size, opacity = 0) {
  const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: glowTex, color, transparent: true, opacity, depthWrite: false, blending: THREE.AdditiveBlending }));
  s.scale.setScalar(size); return s;
}
const GOLD = (x, y0, y1) => { const g = x.createLinearGradient(0, y0, 0, y1); g.addColorStop(0, "#fff0b8"); g.addColorStop(0.45, "#f2c24f"); g.addColorStop(1, "#c98a22"); return g; };
function starPath(x, cx, cy, r1, r2, n) { x.beginPath(); for (let i = 0; i < n * 2; i++) { const r = i % 2 ? r2 : r1, a = (i / (n * 2)) * PI * 2 - PI / 2; i ? x.lineTo(cx + Math.cos(a) * r, cy + Math.sin(a) * r) : x.moveTo(cx + Math.cos(a) * r, cy + Math.sin(a) * r); } x.closePath(); }

// ---------- sky ----------
const sky = new THREE.ShaderMaterial({
  side: THREE.BackSide, depthWrite: false, uniforms: { uT: { value: 0 }, uWarm: { value: 0 }, uCool: { value: CFG.cool || 0 }, uDim: { value: 1 } },
  vertexShader: `varying vec3 vP; void main(){ vP = normalize(position); gl_Position = projectionMatrix * modelViewMatrix * vec4(position,1.0); }`,
  fragmentShader: `uniform float uT, uWarm, uCool, uDim; varying vec3 vP;
    float h(vec2 p){ return fract(sin(dot(p, vec2(127.1,311.7))) * 43758.5453); }
    float n(vec2 p){ vec2 i = floor(p), f = fract(p); f = f*f*(3.0-2.0*f); return mix(mix(h(i),h(i+vec2(1,0)),f.x), mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x), f.y); }
    float fbm(vec2 p){ float v = 0.0, a = 0.5; for (int i = 0; i < 5; i++){ v += a*n(p); p *= 2.03; a *= 0.5; } return v; }
    void main(){
      vec2 uv = vec2(vP.x * 1.3 + vP.z * 0.6, vP.y * 1.3) * 2.0;
      float c1 = fbm(uv + vec2(uT*0.015, 0.0)), c2 = fbm(uv*1.6 - vec2(0.0, uT*0.012) + 4.0);
      vec3 base = mix(vec3(0.03,0.012,0.075), vec3(0.012,0.02,0.07), uCool);
      vec3 col = base;
      col += mix(vec3(0.30,0.08,0.42), vec3(0.10,0.16,0.42), uCool) * pow(clamp(c1,0.0,1.0), 2.6) * 0.5;
      col += vec3(0.50,0.15,0.36) * pow(clamp(c2,0.0,1.0), 3.4) * 0.3 * (1.0 - uCool * 0.6);
      float core = pow(max(0.0, 1.0 - length(vP.xy - vec2(0.0, -0.05)) * 1.05), 3.0);
      col += mix(vec3(0.42,0.22,0.55), vec3(0.95,0.55,0.22), uWarm) * core * (0.25 + uWarm * 0.35);
      gl_FragColor = vec4(col * uDim, 1.0); }`,
});
scene.add(new THREE.Mesh(new THREE.SphereGeometry(70, 48, 24), sky));

// bokeh (distant fairy lights)
const bokeh = [];
for (let i = 0; i < 26; i++) {
  const s = sprite([0xffc870, 0xff7ab8, 0xb48cff, 0xffe0a8][i % 4], 0.5 + rnd() * 1.1, 0);
  s.position.set((rnd() - 0.5) * 16, (rnd() - 0.5) * 22, -12 - rnd() * 8); s.userData = { b: 0.1 + rnd() * 0.16, ph: rnd() * 6.28 }; scene.add(s); bokeh.push(s);
}
// snow (always on)
const SN = 900, snow0 = [];
for (let i = 0; i < SN; i++) snow0.push([(rnd() - 0.5) * 9, rnd() * 10, -4 + rnd() * 6.5, 0.22 + rnd() * 0.35, rnd() * 6.28, 0.2 + rnd() * 0.4]);
const snowGeo = new THREE.BufferGeometry(); snowGeo.setAttribute("position", new THREE.Float32BufferAttribute(new Float32Array(SN * 3), 3));
const snowMat = new THREE.PointsMaterial({ map: dotTex, color: 0xfff6ec, size: 0.055, transparent: true, opacity: 0.85, depthWrite: false, blending: THREE.AdditiveBlending });
scene.add(new THREE.Points(snowGeo, snowMat)); snowMat.visible = false; // no snow in these reels
function updSnow(t, speed = 1) {
  const p = snowGeo.attributes.position.array;
  snow0.forEach(([x, y, z, v, ph, sw], i) => {
    const yy = 5 - ((y + v * t * speed) % 10);
    p[i * 3] = x + Math.sin(t * 0.6 + ph) * sw; p[i * 3 + 1] = yy; p[i * 3 + 2] = z;
  });
  snowGeo.attributes.position.needsUpdate = true;
}
// dimmer between props and the hero card (end card, reveals)
const dimmer = new THREE.Mesh(new THREE.PlaneGeometry(30, 30), new THREE.MeshBasicMaterial({ color: 0x070214, transparent: true, opacity: 0, depthWrite: false }));
dimmer.position.z = CFG.dimZ ?? 0.45; scene.add(dimmer);

// ---------- cards ----------
const CW = 0.64, CH = 1.08, CD = 0.014;
const cardGeo = new RoundedBoxGeometry(CW, CH, CD, 2, 0.006);
let backTexture;
// Card back: Ely Tarot branding (client logo on a cream disc with a gold ring, wordmark, URL) on midnight violet with a gold frame.
// The fronts are unchanged.
function makeBackTex(logo) {
  return canvasTex(1024, 1728, (x, w, h) => {
    x.scale(2, 2); w = 512; h = 864;
    const cx = w / 2, cy = 352;
    const g = x.createLinearGradient(0, 0, w, h); g.addColorStop(0, "#2c0f5c"); g.addColorStop(0.55, "#1a0840"); g.addColorStop(1, "#13072e");
    x.fillStyle = g; x.fillRect(0, 0, w, h);
    const v = x.createRadialGradient(cx, cy, 20, cx, cy, 330); v.addColorStop(0, "rgba(120,60,200,.45)"); v.addColorStop(1, "rgba(120,60,200,0)");
    x.fillStyle = v; x.fillRect(0, 0, w, h);
    const gold = GOLD(x, 0, h);
    x.strokeStyle = gold; x.fillStyle = gold;
    x.lineWidth = 9; x.strokeRect(16, 16, w - 32, h - 32); x.lineWidth = 2.5; x.strokeRect(34, 34, w - 68, h - 68);
    for (const [sx, sy] of [[58, 58], [w - 58, 58], [58, h - 58], [w - 58, h - 58]]) { starPath(x, sx, sy, 13, 3.5, 4); x.fill(); }
    // starfield
    x.globalAlpha = 0.7; for (let i = 0; i < 46; i++) { const px = 50 + rnd() * (w - 100), py = 50 + rnd() * (h - 100); if (Math.hypot(px - cx, py - cy) < 200 || (py > 560 && py < 720)) continue; x.beginPath(); x.arc(px, py, 0.8 + rnd() * 1.6, 0, PI * 2); x.fill(); }
    x.globalAlpha = 1;
    // glow + rings around the logo disc
    const hg = x.createRadialGradient(cx, cy, 140, cx, cy, 215); hg.addColorStop(0, "rgba(255,200,110,.5)"); hg.addColorStop(1, "rgba(255,200,110,0)");
    x.fillStyle = hg; x.beginPath(); x.arc(cx, cy, 215, 0, PI * 2); x.fill();
    x.fillStyle = gold; x.lineWidth = 2; x.beginPath(); x.arc(cx, cy, 178, 0, PI * 2); x.stroke();
    x.lineWidth = 1; x.beginPath(); x.arc(cx, cy, 188, 0, PI * 2); x.stroke();
    for (let i = 0; i < 24; i++) { const a = (i / 24) * PI * 2; x.beginPath(); x.arc(cx + Math.cos(a) * 183, cy + Math.sin(a) * 183, i % 6 ? 2 : 4, 0, PI * 2); x.fill(); }
    for (let i = 0; i < 4; i++) { const a = (i / 4) * PI * 2 - PI / 2; starPath(x, cx + Math.cos(a) * 206, cy + Math.sin(a) * 206, 12, 3, 4); x.fill(); }
    const d = x.createRadialGradient(cx, cy - 30, 10, cx, cy, 152); d.addColorStop(0, "#fffaf0"); d.addColorStop(0.65, "#fff1dc"); d.addColorStop(1, "#f6dcae");
    x.fillStyle = d; x.beginPath(); x.arc(cx, cy, 152, 0, PI * 2); x.fill();
    x.strokeStyle = gold; x.lineWidth = 6; x.beginPath(); x.arc(cx, cy, 152, 0, PI * 2); x.stroke();
    if (logo) x.drawImage(logo, cx - 124, cy - 124, 248, 248);
    // wordmark, divider, URL
    x.fillStyle = gold; x.textAlign = "center"; x.textBaseline = "middle";
    x.letterSpacing = "6px"; x.font = '800 58px "Cinzel"'; x.fillText("ELY TAROT", cx + 3, 612);
    x.letterSpacing = "0px"; x.strokeStyle = gold; x.lineWidth = 1.5;
    for (const sgn of [-1, 1]) { x.beginPath(); x.moveTo(cx + sgn * 22, 660); x.lineTo(cx + sgn * 150, 660); x.stroke(); }
    x.save(); x.translate(cx, 660); x.rotate(PI / 4); x.fillRect(-6, -6, 12, 12); x.restore();
    x.font = 'italic 600 25px "Playfair"'; x.fillStyle = "#f8e3b0"; x.fillText("When you need divine guidance", cx, 704);
    x.font = '700 24px "Inter"'; x.fillStyle = "#f5c35a"; x.letterSpacing = "2px"; x.fillText("elytarot.com", cx + 1, 770); x.letterSpacing = "0px";
  });
}
const frontTex = (img) => canvasTex(1024, 1728, (x, w, h) => { x.fillStyle = GOLD(x, 0, h); x.fillRect(0, 0, w, h); x.drawImage(img, 18, 18, w - 36, h - 36); });
const loadImg = (src) => new Promise((res, rej) => { const im = new Image(); im.onload = () => res(im); im.onerror = rej; im.src = src; });
const FILES = { fool: "00-fool", magician: "01-magician", priestess: "02-high-priestess", empress: "03-empress", emperor: "04-emperor", hierophant: "05-hierophant",
  lovers: "06-lovers", chariot: "07-chariot", strength: "08-strength", hermit: "09-hermit", wheel: "10-wheel-of-fortune", justice: "11-justice", temperance: "14-temperance",
  star: "17-star", moon: "18-moon", sun: "19-sun", judgement: "20-judgement", world: "21-world" };
const FRONT = {};
async function loadFronts(names) { await Promise.all(names.map(async (n) => { FRONT[n] = frontTex(await loadImg(`assets/cards/${FILES[n]}.jpg`)); })); }
function makeCard(name, parent = scene) {
  const edge = new THREE.MeshBasicMaterial({ color: 0xd9a640, transparent: true });
  const fm = new THREE.MeshBasicMaterial({ map: FRONT[name], color: 0xf2f2f2, transparent: true });
  const bm = new THREE.MeshBasicMaterial({ map: backTexture, color: 0xe6e6e6, transparent: true });
  const g = new THREE.Group(); g.add(new THREE.Mesh(cardGeo, [edge, edge, edge, edge, fm, bm]));
  const halo = sprite(0xffc070, 2.3, 0); halo.position.z = -0.08; g.add(halo);
  parent.add(g);
  return { g, mats: [edge, fm, bm], halo, fm, name };
}
// pose = {x,y,z,rx,ry,rz,s,a,glow}; ry = 0 shows the face, PI the Ely back
function setCard(c, p) {
  const a = p.a ?? 1;
  c.g.visible = a > 0.003 && (p.s ?? 1) > 0.002;
  c.g.position.set(p.x ?? 0, p.y ?? 0, p.z ?? 0); c.g.rotation.set(p.rx ?? 0, p.ry ?? 0, p.rz ?? 0); c.g.scale.setScalar(p.s ?? 1);
  c.mats.forEach((m) => { m.opacity = a; });
  const faceUp = Math.pow(clamp(Math.cos(p.ry ?? 0) * 0.5 + 0.5), 3);
  c.halo.material.opacity = 0.5 * (p.glow ?? 0) * a * faceUp;
}
const mix = (A, B, k) => { const o = {}; for (const key of new Set([...Object.keys(A), ...Object.keys(B)])) o[key] = lerp(A[key] ?? (key === "s" || key === "a" ? 1 : 0), B[key] ?? (key === "s" || key === "a" ? 1 : 0), k); return o; };
const HERO = { x: 0, y: 0.12, z: 0.6, rx: 0, ry: 0, rz: 0, s: 1.45, a: 1, glow: 1 };
const ENDP = { x: 0, y: -0.15, z: 0.6, rx: 0, ry: 0, rz: 0, s: 0.95, a: 1, glow: 0.8 };
const float = (t, amp = 1) => ({ y: Math.sin(t * 1.3) * 0.025 * amp, rz: Math.sin(t * 0.9) * 0.02 * amp, ry: Math.sin(t * 0.7) * 0.06 * amp });
const add = (p, d) => { const o = { ...p }; for (const k in d) o[k] = (o[k] ?? 0) + d[k]; return o; };

// ---------- sparkle bursts ----------
const bursts = [];
function burst(t0, at, color = 0xffd27a, n = 26, spread = 1) {
  const grp = new THREE.Group(); scene.add(grp);
  const parts = [];
  for (let i = 0; i < n; i++) { const s = sprite(i % 3 ? color : 0xffffff, 0.1 + rnd() * 0.12, 0); grp.add(s); parts.push({ s, a: rnd() * PI * 2, v: (0.6 + rnd() * 1.2) * spread, b: rnd() }); }
  bursts.push({ t0, at, grp, parts });
}
function updBursts(t) {
  bursts.forEach((b) => {
    const k = (t - b.t0) / 1.2;
    b.grp.visible = k > 0 && k < 1;
    if (!b.grp.visible) return;
    b.parts.forEach((p) => { const r = eo(k) * p.v; p.s.position.set(b.at[0] + Math.cos(p.a) * r, b.at[1] + Math.sin(p.a) * r * 0.9 - k * k * 0.3, b.at[2] + 0.1); p.s.material.opacity = (1 - k) * 0.95; });
  });
}
// gold dust motes drifting near the subject
const DN = 160, dust0 = [];
for (let i = 0; i < DN; i++) dust0.push([(rnd() - 0.5) * 3.2, (rnd() - 0.5) * 4.4, -0.5 + rnd() * 1.6, 0.05 + rnd() * 0.12, rnd() * 6.28]);
const dustGeo = new THREE.BufferGeometry(); dustGeo.setAttribute("position", new THREE.Float32BufferAttribute(new Float32Array(DN * 3), 3));
const dustMat = new THREE.PointsMaterial({ map: dotTex, color: 0xffd27a, size: 0.04, transparent: true, opacity: 0.8, depthWrite: false, blending: THREE.AdditiveBlending });
scene.add(new THREE.Points(dustGeo, dustMat));
function updDust(t) {
  const p = dustGeo.attributes.position.array;
  dust0.forEach(([x, y, z, v, ph], i) => { p[i * 3] = x + Math.sin(t * 0.5 + ph) * 0.15; p[i * 3 + 1] = ((y + v * t + 2.2) % 4.4) - 2.2; p[i * 3 + 2] = z; });
  dustGeo.attributes.position.needsUpdate = true;
}

const std = (color, o = {}) => new THREE.MeshStandardMaterial({ color, roughness: 0.45, metalness: 0.1, ...o });
const goldMat = std(0xe0a845, { metalness: 0.85, roughness: 0.28 });

// =====================================================================================================
// EPISODES. Each returns { names: [...cards to load], build(), update(t) }
// =====================================================================================================

// ---------- new shared pieces: fireworks with trails, glass shards, star mesh, gift box ----------
const FWS = [];
// o: { t: burst time, at: [x,y,z], from: rocket start or null, rise, color, color2, n, v, life, size, gain, conv: { t, dur, to(i) } }
function firework(o) {
  const n = o.n ?? 200, N = n * 3;
  const geo = new THREE.BufferGeometry();
  geo.setAttribute("position", new THREE.Float32BufferAttribute(new Float32Array(N * 3), 3));
  geo.setAttribute("color", new THREE.Float32BufferAttribute(new Float32Array(N * 3), 3));
  const pts = new THREE.Points(geo, new THREE.PointsMaterial({ map: dotTex, size: o.size ?? 0.07, vertexColors: true, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending }));
  pts.frustumCulled = false; scene.add(pts);
  const dirs = [];
  for (let i = 0; i < n; i++) { const u = rnd() * 2 - 1, a = rnd() * PI * 2, r = Math.sqrt(1 - u * u), sp = (o.v ?? 2.2) * (0.82 + rnd() * 0.22); dirs.push([r * Math.cos(a) * sp, u * sp, r * Math.sin(a) * sp, rnd()]); }
  const rocket = o.from ? sprite(o.color, 0.22, 0) : null; if (rocket) scene.add(rocket);
  const f = { o, geo, pts, dirs, n, rocket, col: new THREE.Color(o.color), col2: new THREE.Color(o.color2 ?? 0xfff4dc) };
  FWS.push(f); return f;
}
function updFw(t) {
  FWS.forEach((f) => {
    const o = f.o, rise = o.rise ?? 0.75, life = o.life ?? 2.2, gain = o.gain ?? 1;
    if (f.rocket) {
      const k = (t - (o.t - rise)) / rise;
      f.rocket.visible = k > 0 && k < 1;
      if (f.rocket.visible) { const e = 1 - (1 - k) * (1 - k); f.rocket.position.set(lerp(o.from[0], o.at[0], e) + Math.sin(k * 20) * 0.01, lerp(o.from[1], o.at[1], e), lerp(o.from[2], o.at[2], e)); f.rocket.material.opacity = 0.9 * gain; }
    }
    const tau = t - o.t;
    f.pts.visible = tau > 0 && (o.conv ? t < o.conv.t + o.conv.dur + 0.45 : tau < life);
    if (!f.pts.visible) return;
    const P = f.geo.attributes.position.array, C = f.geo.attributes.color.array;
    const fade = o.conv ? 0.75 + 0.25 * Math.exp(-tau * 2) : Math.pow(clamp(1 - tau / life), 1.5);
    const flash = 1 + 2.2 * Math.exp(-tau * 7);
    const kc = o.conv ? ss(o.conv.t, o.conv.t + o.conv.dur, t) : 0;
    const out = o.conv ? 1 - clamp((t - o.conv.t - o.conv.dur) / 0.4) : 1;
    for (let i = 0; i < f.n; i++) {
      const d = f.dirs[i], tw = 0.7 + 0.3 * Math.sin(t * 31 + d[3] * 70), cc = d[3] < 0.22 ? f.col2 : f.col;
      const tgt = o.conv ? o.conv.to(i) : null;
      for (let s = 0; s < 3; s++) {
        const tt = Math.max(0, tau - s * 0.05), k = (1 - Math.exp(-tt * 2.6)) / 2.6;
        let x = o.at[0] + d[0] * k, y = o.at[1] + d[1] * k - 0.22 * tt * tt, z = o.at[2] + d[2] * k;
        let b = fade * gain * (s === 0 ? 1 : s === 1 ? 0.45 : 0.2) * tw * flash;
        if (tgt) { x = lerp(x, tgt[0], kc); y = lerp(y, tgt[1], kc); z = lerp(z, tgt[2], kc); b *= out * (s === 0 ? 1 : 1 - kc); }
        const j = (i * 3 + s) * 3;
        P[j] = x; P[j + 1] = y; P[j + 2] = z; C[j] = cc.r * b; C[j + 1] = cc.g * b; C[j + 2] = cc.b * b;
      }
    }
    f.geo.attributes.position.needsUpdate = true; f.geo.attributes.color.needsUpdate = true;
  });
}
// background fireworks: small, far, dim
function skyShow(times, seedX = 1) {
  const cols = [0xffc860, 0xff6fae, 0xa98bff, 0x7fe0ff, 0xfff0c0];
  times.forEach((t0, i) => {
    const x = (rnd() - 0.5) * 9, y = 1.0 + rnd() * 2.6, z = -9 - rnd() * 4;
    firework({ t: t0, at: [x, y, z], from: [x + (rnd() - 0.5) * 0.6, -4.5, z], rise: 1.0, color: cols[(i * 3 + seedX) % 5], n: 140, v: 1.6 + rnd() * 0.8, life: 2.0, size: 0.1, gain: 0.55 });
  });
}
const SHARDS = [];
function shards(t0, at, mat, n = 26) {
  const g = new THREE.Group(); scene.add(g); const parts = [];
  for (let i = 0; i < n; i++) {
    const m = new THREE.Mesh(new THREE.TetrahedronGeometry(0.025 + rnd() * 0.03), mat); g.add(m);
    const u = rnd() * 2 - 1, a = rnd() * PI * 2, r = Math.sqrt(1 - u * u), v = 0.9 + rnd() * 1.4;
    parts.push({ m, d: [r * Math.cos(a) * v, u * v + 0.6, Math.abs(r * Math.sin(a)) * v * 0.8], spin: [rnd() * 9, rnd() * 9] });
  }
  SHARDS.push({ t0, at, g, parts });
}
function updShards(t) {
  SHARDS.forEach((s) => {
    const k = t - s.t0; s.g.visible = k > 0 && k < 1.4; if (!s.g.visible) return;
    s.parts.forEach((p) => { p.m.position.set(s.at[0] + p.d[0] * k, s.at[1] + p.d[1] * k - 1.6 * k * k, s.at[2] + p.d[2] * k); p.m.rotation.set(p.spin[0] * k, p.spin[1] * k, 0); p.m.scale.setScalar(1 - k / 1.4); });
  });
}
function starMesh(r1, r2, depth, mat) {
  const sh = new THREE.Shape();
  for (let i = 0; i < 10; i++) { const r = i % 2 ? r2 : r1, a = (i / 10) * PI * 2 + PI / 2; i ? sh.lineTo(Math.cos(a) * r, Math.sin(a) * r) : sh.moveTo(Math.cos(a) * r, Math.sin(a) * r); }
  const g = new THREE.ExtrudeGeometry(sh, { depth, bevelEnabled: true, bevelThickness: 0.02, bevelSize: 0.02, bevelSegments: 2 }); g.center();
  return new THREE.Mesh(g, mat);
}
const giftTex = (hex) => canvasTex(256, 256, (x, w, h) => {
  x.fillStyle = "#" + hex.toString(16).padStart(6, "0"); x.fillRect(0, 0, w, h);
  x.fillStyle = "rgba(255,214,130,.5)";
  for (let i = 0; i < 5; i++) for (let j = 0; j < 5; j++) { starPath(x, 26 + i * 52 + (j % 2) * 26, 26 + j * 52, 9, 4, 5); x.fill(); }
});
function makeGift(col, size = 0.5) {
  const g = new THREE.Group(), paper = std(0xffffff, { map: giftTex(col), roughness: 0.5 }), w = size, hh = size * 0.82;
  g.add(new THREE.Mesh(new THREE.BoxGeometry(w, hh, w), paper));
  for (const r of [[w * 0.16, hh + 0.005, w + 0.005], [w + 0.005, hh + 0.005, w * 0.16]]) g.add(new THREE.Mesh(new THREE.BoxGeometry(...r), goldMat));
  const lid = new THREE.Group(); lid.position.y = hh / 2 + 0.05; g.add(lid);
  lid.add(new THREE.Mesh(new THREE.BoxGeometry(w * 1.07, w * 0.2, w * 1.07), paper));
  for (const r of [[w * 0.17, w * 0.205, w * 1.08], [w * 1.08, w * 0.205, w * 0.17]]) lid.add(new THREE.Mesh(new THREE.BoxGeometry(...r), goldMat));
  for (const s of [-1, 1]) { const b = new THREE.Mesh(new THREE.TorusGeometry(w * 0.15, w * 0.043, 10, 28), goldMat); b.position.set(s * w * 0.14, w * 0.2, 0); b.rotation.set(0, s * 0.5, s * 0.6); lid.add(b); }
  const inner = sprite(0xffcf80, w * 2.4, 0); inner.position.y = hh * 0.6; g.add(inner);
  return { g, lid, inner };
}
// three-card pick episodes share this path: hidden -> rise -> hero (flip) -> slot -> row -> end
function pickPath(t, k, a) {
  // a: { start, rise:{...}, from:{...}, slot:{...}, n0, next, tell, X }
  const hero = add(HERO, float(t));
  const row = { x: [-0.8, 0, 0.8][k], y: 0.45, z: 0.6, ry: 0, s: 0.92, a: 1, glow: 0.6 };
  const endp = { x: [-0.56, 0, 0.56][k], y: -0.15, z: 0.6, ry: 0, s: 0.66, a: 1, glow: 0.6 };
  let p;
  if (t < a.start) p = a.from;
  else if (t < a.start + 0.5) p = mix(a.from, a.rise, eo((t - a.start) / 0.5));
  else if (t < a.next - 0.25) { p = mix(a.rise, hero, ss(a.start + 0.5, a.n0 + 0.35, t)); p.ry = lerp(a.rise.ry, 0, eob((t - a.n0 + 0.05) / 0.55)); }
  else if (t < a.tell - 0.2) p = mix(hero, a.slot, eo((t - a.next + 0.25) / 0.5));
  else p = mix(k < 2 ? a.slot : hero, row, eo((t - a.tell + 0.2) / 0.6));
  if (t > T.end - 0.1) p = mix(p, endp, eo((t - T.end + 0.1) / 0.8));
  return p;
}
const canvasPlane = (w, h, tex, o = {}) => new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ map: tex, transparent: true, depthWrite: false, ...o }));

// =====================================================================================================
// EPISODES. Each returns { names: [...cards to load], build(), update(t), camera?(t) }
// =====================================================================================================

// =====================================================================================================
// Shared for the 2027 reels
// =====================================================================================================
// speech bubbles (sprites, always facing the camera)
function bubble(text, h = 0.24) {
  const fs = 64, pad = 46, probe = document.createElement("canvas").getContext("2d");
  probe.font = `700 ${fs}px "Inter"`;
  const w = Math.ceil(probe.measureText(text).width) + pad * 2, bh = fs + 70, hh = bh + 34;
  const tex = canvasTex(w, hh, (x) => {
    x.fillStyle = "#e6dcef"; x.beginPath(); x.roundRect(4, 4, w - 8, bh - 8, 44); x.fill();
    x.beginPath(); x.moveTo(w * 0.28, bh - 12); x.lineTo(w * 0.2, hh - 3); x.lineTo(w * 0.42, bh - 12); x.fill();
    x.fillStyle = "#2a1450"; x.font = `700 ${fs}px "Inter"`; x.textAlign = "center"; x.textBaseline = "middle"; x.fillText(text, w / 2, bh / 2 + 2);
  });
  const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: tex, transparent: true, depthWrite: false, opacity: 0 }));
  const sw = h * (w / hh); s.scale.set(sw, h, 1); s.userData.sc = [sw, h]; scene.add(s);
  return s;
}
function popBubble(s, t, a, b, extra = 1) { // in at a, out at b
  const k = eob((t - a) / 0.35), o = clamp((t - a) / 0.2) * (1 - clamp((t - b) / 0.3));
  s.visible = o > 0.01; s.material.opacity = o; const [w, h] = s.userData.sc; const sc = Math.max(0.001, k) * extra; s.scale.set(w * sc, h * sc, 1);
}
const lerp3 = (p, q, k) => p.map((v, i) => lerp(v, q[i], k));

// =====================================================================================================
// Christmas offer ad (Hindi VO, 51 s). Cue times K come from build/make.py (the voiceover's word timings).
// Hook: branded card in snow -> questions (love life, shaadi, career) around a big "?" -> cool problem: readings are expensive,
// price tags rain down -> "lekin is Christmas": tags blow away, a gift rises and opens, the Ely card comes out ->
// price reveal (HTML overlay, the card back inside the gift) -> the card rises and flips to The Sun ("saaf aur sateek jawab") ->
// "sirf Christmas tak": a 25 December calendar page -> CTA end card.
// =====================================================================================================
const K = T;
const WARM = ep === "short" ? () => 1 : (t) => Math.max(0.7 * ss(0, 0.6, t) * (1 - ss(K.prob - 0.3, K.prob + 0.7, t)), ss(K.lekin - 0.2, K.lekin + 1.2, t));
const HFONT = '"Baloo", "Inter", sans-serif';

function rr(x, X, Y, w, h, r) { x.beginPath(); x.roundRect(X, Y, w, h, r); }
function drawIcon(x, kind, cx, cy, s) {
  x.save(); x.translate(cx, cy); x.lineWidth = s * 0.16; x.lineCap = "round"; x.lineJoin = "round";
  if (kind === "heart") {
    x.fillStyle = "#e0306e"; x.beginPath(); x.moveTo(0, s * 0.42);
    x.bezierCurveTo(-s * 0.95, -s * 0.1, -s * 0.45, -s * 0.85, 0, -s * 0.32);
    x.bezierCurveTo(s * 0.45, -s * 0.85, s * 0.95, -s * 0.1, 0, s * 0.42); x.fill();
  } else if (kind === "rings") {
    x.strokeStyle = "#d69a2c"; x.beginPath(); x.arc(-s * 0.2, s * 0.08, s * 0.34, 0, PI * 2); x.stroke();
    x.strokeStyle = "#e0306e"; x.beginPath(); x.arc(s * 0.22, s * 0.08, s * 0.34, 0, PI * 2); x.stroke();
    x.fillStyle = "#7fd6ff"; x.beginPath(); x.moveTo(-s * 0.2, -s * 0.5); x.lineTo(-s * 0.08, -s * 0.34); x.lineTo(-s * 0.2, -s * 0.22); x.lineTo(-s * 0.32, -s * 0.34); x.closePath(); x.fill();
  } else {
    x.fillStyle = "#6a3fc0"; rr(x, -s * 0.5, -s * 0.22, s, s * 0.68, s * 0.1); x.fill();
    x.strokeStyle = "#6a3fc0"; x.lineWidth = s * 0.12; rr(x, -s * 0.2, -s * 0.44, s * 0.4, s * 0.3, s * 0.08); x.stroke();
    x.fillStyle = "#f5c35a"; x.fillRect(-s * 0.5, s * 0.02, s, s * 0.08);
  }
  x.restore();
}
// glossy label chip (sprite) with an icon
function chip(label, icon, h = 0.3) {
  const fs = 84, pad = 46, iw = 104, probe = document.createElement("canvas").getContext("2d");
  probe.font = `800 ${fs}px ${HFONT}`;
  const tw = Math.ceil(probe.measureText(label).width), w = tw + pad * 2 + iw, hh = fs + 76;
  const tex = canvasTex(w, hh, (x) => {
    const g = x.createLinearGradient(0, 0, 0, hh); g.addColorStop(0, "#fffaf0"); g.addColorStop(1, "#f1dcc0");
    x.fillStyle = g; rr(x, 6, 6, w - 12, hh - 12, (hh - 12) / 2); x.fill();
    x.strokeStyle = "#e3a93e"; x.lineWidth = 6; x.stroke();
    drawIcon(x, icon, pad + 34, hh / 2, 62);
    x.fillStyle = "#2a1450"; x.font = `800 ${fs}px ${HFONT}`; x.textBaseline = "middle"; x.fillText(label, pad + iw, hh / 2 + 6);
  });
  const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: tex, transparent: true, depthWrite: false, opacity: 0 }));
  const sw = h * (w / hh); s.scale.set(sw, h, 1); s.userData.sc = [sw, h]; scene.add(s);
  return s;
}
const qTex = canvasTex(512, 720, (x, w, h) => {
  x.font = '900 640px "Cinzel"'; x.textAlign = "center"; x.textBaseline = "middle";
  x.shadowColor = "rgba(255,190,90,.9)"; x.shadowBlur = 40; x.fillStyle = GOLD(x, 80, 660); x.fillText("?", w / 2, h / 2 + 30);
});
const PRICES = ["₹1,499", "₹999", "₹2,100", "₹799", "₹1,999", "₹1,200", "₹2,500", "₹899", "₹1,499", "₹3,000", "₹1,100", "₹999", "₹1,750", "₹2,100"];
const tagTex = (price) => canvasTex(400, 220, (x, w, h) => {
  x.fillStyle = "#fff3dc"; x.beginPath(); x.moveTo(70, 12); x.lineTo(w - 14, 12); x.lineTo(w - 14, h - 12); x.lineTo(70, h - 12); x.lineTo(12, h / 2); x.closePath(); x.fill();
  x.strokeStyle = "#c9a060"; x.lineWidth = 6; x.stroke();
  x.globalCompositeOperation = "destination-out"; x.beginPath(); x.arc(58, h / 2, 16, 0, PI * 2); x.fill(); x.globalCompositeOperation = "source-over";
  x.strokeStyle = "#c9a060"; x.lineWidth = 3; x.beginPath(); x.arc(58, h / 2, 19, 0, PI * 2); x.stroke();
  x.fillStyle = "#b3122e"; x.font = `800 96px ${HFONT}`; x.textAlign = "center"; x.textBaseline = "middle"; x.fillText(price, 238, 98);
  x.fillStyle = "#6a4a2a"; x.font = '700 26px "Inter"'; x.letterSpacing = "3px"; x.fillText("TAROT READING", 238, 168);
});
const calTex = canvasTex(800, 920, (x, w, h) => {
  x.fillStyle = "#fffaf2"; rr(x, 10, 10, w - 20, h - 20, 40); x.fill();
  x.fillStyle = "#b3122e"; x.save(); rr(x, 10, 10, w - 20, 230, 40); x.clip(); x.fillRect(10, 10, w - 20, 230); x.restore();
  x.fillStyle = "#fff4dc"; x.font = '800 92px "Cinzel"'; x.textAlign = "center"; x.textBaseline = "middle"; x.letterSpacing = "8px"; x.fillText("DECEMBER", w / 2 + 4, 128); x.letterSpacing = "0px";
  for (const sx of [180, w - 180]) { x.fillStyle = "#d8d0c4"; x.beginPath(); x.arc(sx, 18, 26, 0, PI * 2); x.fill(); x.fillStyle = "#8a7a66"; x.fillRect(sx - 9, -30, 18, 70); }
  x.fillStyle = "#2a1450"; x.font = `800 440px ${HFONT}`; x.fillText("25", w / 2, 560);
  x.fillStyle = "#c98a22"; x.font = '800 64px "Cinzel"'; x.letterSpacing = "6px"; x.fillText("CHRISTMAS", w / 2 + 3, 810); x.letterSpacing = "0px";
  // holly
  x.fillStyle = "#1f7a3a"; for (const [ax, rot] of [[640, -0.5], [700, 0.4]]) { x.save(); x.translate(ax, 300); x.rotate(rot); x.beginPath(); x.ellipse(0, 0, 58, 24, 0, 0, PI * 2); x.fill(); x.restore(); }
  x.fillStyle = "#d11a3a"; for (const [bx, by] of [[662, 316], [690, 302], [676, 330]]) { x.beginPath(); x.arc(bx, by, 15, 0, PI * 2); x.fill(); }
  x.strokeStyle = "#e3a93e"; x.lineWidth = 8; rr(x, 10, 10, w - 20, h - 20, 40); x.stroke();
});
const beamTex = canvasTex(64, 512, (x, w, h) => { const g = x.createLinearGradient(0, h, 0, 0); g.addColorStop(0, "rgba(255,220,150,1)"); g.addColorStop(1, "rgba(255,220,150,0)"); x.fillStyle = g; x.fillRect(0, 0, w, h); const g2 = x.createLinearGradient(0, 0, w, 0); g2.addColorStop(0, "rgba(0,0,0,1)"); g2.addColorStop(0.5, "rgba(0,0,0,0)"); g2.addColorStop(1, "rgba(0,0,0,1)"); x.globalCompositeOperation = "destination-out"; x.fillStyle = g2; x.fillRect(0, 0, w, h); });

const EP = {};
EP.offer = () => {
  let card, qm, qGlow, gift, beam, cal, calGrp; const chips = [], tags = [];
  return {
    names: ["sun"],
    build() {
      snowMat.visible = true;
      qGlow = sprite(0xffb050, 2.8, 0); qGlow.position.set(0, 0.1, -0.4); scene.add(qGlow);
      qm = canvasPlane(1.1, 1.55, qTex, { side: THREE.DoubleSide }); qm.position.set(0, 0.12, 0); scene.add(qm);
      [["LOVE LIFE", "heart", K.love, [-0.62, 0.66]], ["शादी", "rings", K.shaadi, [0.66, 0.22]], ["CAREER", "case", K.career, [-0.5, -0.5]]]
        .forEach(([l, ic, a, p], i) => { const s = chip(l, ic, 0.3); chips.push({ s, a, p, ph: i * 1.7 }); });
      PRICES.forEach((pr, i) => {
        const m = canvasPlane(0.62, 0.34, tagTex(pr), { side: THREE.DoubleSide, color: 0xa89e90 }); scene.add(m);
        tags.push({ m, ts: K.mehngi - 0.35 + i * 0.16, x0: (rnd() - 0.5) * 2.4, y0: 2.6 + rnd() * 0.8, xr: (rnd() - 0.5) * 2.0, yr: -1.3 + rnd() * 0.75, zr: -0.2 + rnd() * 0.5,
          rz0: (rnd() - 0.5) * 6, rzr: (rnd() - 0.5) * 0.9, rx: (rnd() - 0.5) * 0.8, wx: 3.5 + rnd() * 2.5, wy: 0.4 + rnd() * 1.2, wd: rnd() * 0.35 });
      });
      gift = makeGift(0xb3122e, 0.86); scene.add(gift.g);
      beam = canvasPlane(1.2, 4.2, beamTex, { blending: THREE.AdditiveBlending, opacity: 0 }); scene.add(beam);
      calGrp = new THREE.Group(); scene.add(calGrp);
      cal = new THREE.Mesh(new RoundedBoxGeometry(1.0, 1.15, 0.03, 2, 0.01), [std(0xe9dcc6), std(0xe9dcc6), std(0xe9dcc6), std(0xe9dcc6),
        new THREE.MeshBasicMaterial({ map: calTex, color: 0xf0f0f0 }), std(0xe9dcc6)]); calGrp.add(cal);
      const calHalo = sprite(0xffc070, 2.2, 0); calHalo.position.z = -0.1; calGrp.add(calHalo); calGrp.userData.halo = calHalo;
      card = makeCard("sun");
      burst(0.95, [0, 0.1, 0.8], 0xffd27a, 30, 1.1);
      burst(K.offer + 0.05, [0, -0.35, 0.5], 0xffd27a, 46, 1.5);
      shards(K.offer + 0.02, [0, -0.4, 0.4], goldMat, 30);
      burst(K.p21 + 0.02, [0, -0.1, 0.8], 0xffd27a, 50, 1.8);
      burst(K.p21 + 0.1, [0, -0.1, 0.8], 0xff6fae, 30, 1.3);
      firework({ t: K.p21 + 0.05, at: [-1.0, 1.25, -1.5], color: 0xffc860, n: 160, v: 1.7, life: 1.8, size: 0.08, gain: 0.8 });
      firework({ t: K.p21 + 0.3, at: [1.05, 1.05, -1.8], color: 0xff6fae, n: 160, v: 1.6, life: 1.8, size: 0.08, gain: 0.8 });
      firework({ t: K.jiha + 0.1, at: [0.2, 1.5, -2.5], color: 0xa98bff, n: 140, v: 1.5, life: 1.8, size: 0.08, gain: 0.6 });
      burst(K.saaf - 0.2, [HERO.x, HERO.y, HERO.z]);
      burst(K.book + 0.05, [0, -0.1, 0.8], 0xffd27a, 34, 1.3);
    },
    camera(t) {
      const w = WARM(t), push = ss(K.q, K.prob, t) * (1 - ss(K.lekin, K.lekin + 1, t));
      return { pos: [Math.sin(t * 0.3) * 0.08, 0.02, lerp(6.4, 5.9, push) + 0.2 * (1 - w)], look: [0, 0, 0] };
    },
    update(t) {
      const w = WARM(t);
      updSnow(t, 0.8); snowMat.opacity = lerp(0.3, 0.85, w);
      // ---- question mark + chips
      const qIn = eob((t - K.q + 0.1) / 0.6), cool = ss(K.prob - 0.2, K.prob + 0.8, t), gone = ss(K.lekin - 0.4, K.lekin + 0.3, t);
      qm.visible = t > K.q - 0.15 && gone < 1;
      qm.scale.setScalar(Math.max(0.001, qIn) * (1 - 0.25 * cool)); qm.rotation.y = Math.sin(t * 0.9) * 0.35;
      qm.position.set(0, lerp(0.12, 0.45, cool), lerp(0, -1.2, cool));
      qm.material.opacity = clamp((t - K.q + 0.1) / 0.25) * lerp(1, 0.45, cool) * (1 - gone);
      qm.material.color.setRGB(lerp(1, 0.6, cool), lerp(1, 0.7, cool), lerp(1, 1, cool));
      qGlow.material.opacity = 0.45 * clamp((t - K.q) / 0.4) * (1 - cool) * (1 - gone);
      chips.forEach((c) => {
        const k = eob((t - c.a) / 0.4), o = clamp((t - c.a) / 0.2) * (1 - gone) * lerp(1, 0.5, cool);
        c.s.visible = o > 0.01; c.s.material.opacity = o;
        const [sw, sh] = c.s.userData.sc, sc = Math.max(0.001, k); c.s.scale.set(sw * sc, sh * sc, 1);
        const drift = cool * (t - K.prob) * 0.12;
        c.s.position.set(c.p[0] * lerp(1, 1.25, cool) + Math.sin(t * 0.8 + c.ph) * 0.04, c.p[1] + Math.sin(t * 1.1 + c.ph) * 0.05 - drift, lerp(0.5, -0.4, cool));
        const g = lerp(1, 0.62, cool); c.s.material.color.setRGB(g, g, lerp(1, 0.8, cool));
      });
      // ---- price tags rain down, pile up, then the wind takes them
      tags.forEach((g) => {
        const k = clamp((t - g.ts) / 0.9);
        g.m.visible = t > g.ts && t < K.lekin + 1.6;
        if (!g.m.visible) return;
        const wk = eo(clamp((t - K.lekin - g.wd) / 1.0));
        g.m.position.set(lerp(g.x0, g.xr, eo(k)) + wk * g.wx, lerp(g.y0, g.yr, eob(k)) + wk * g.wy, g.zr + wk * 0.5);
        g.m.rotation.set(g.rx * (1 - k) + wk * 2, wk * 3, lerp(g.rz0, g.rzr, eo(k)) + wk * 4);
        g.m.material.opacity = clamp((t - g.ts) / 0.15) * (1 - clamp((t - K.lekin - 0.9) / 0.5));
      });
      // ---- gift box: rises on "Ely Tarot laaya hai", opens on "ek behad khaas offer", stays low through the price reveal
      const gUp = eob((t - K.lekin - 0.4) / 1.2);
      const gLow = ss(K.hamara - 0.1, K.hamara + 0.8, t), gOut = ss(K.reading + 0.3, K.reading + 1.3, t);
      gift.g.visible = t > K.lekin + 0.3 && gOut < 1;
      gift.g.position.set(0, lerp(-3.4, -0.72, gUp) - 0.8 * gLow - 2.2 * gOut, 0.3);
      gift.g.rotation.set(0.18, Math.sin(t * 0.6) * 0.4 + (1 - clamp(gUp)) * 2, 0);
      gift.g.scale.setScalar(1 - 0.12 * gLow);
      const pop = clamp((t - K.offer) / 0.9);
      gift.lid.position.set(eo(pop) * 0.5, 0.86 * 0.41 + 0.05 + eo(pop) * 1.9, eo(pop) * 0.6); gift.lid.rotation.set(-eo(pop) * 1.4, 0, eo(pop) * 0.8);
      gift.lid.visible = pop < 1;
      gift.inner.material.opacity = 0.95 * ss(K.offer - 0.05, K.offer + 0.3, t) * (1 - 0.3 * gLow);
      beam.position.set(0, gift.g.position.y + 2.0, 0.25);
      beam.material.opacity = 0.55 * ss(K.offer - 0.05, K.offer + 0.4, t) * (1 - ss(K.hamara, K.hamara + 0.8, t)) + 0.35 * ss(K.reading - 0.3, K.reading + 0.3, t) * (1 - ss(K.saaf, K.saaf + 1, t));
      // ---- the Ely card
      const gy = gift.g.position.y;
      const H0 = { x: 0, y: -0.02, z: 0.6, rx: 0, ry: PI + Math.sin(t * 1.1) * 0.35, rz: Math.sin(t * 0.9) * 0.03, s: 1.3, a: 1, glow: 0 };
      const top = { x: 0.15, y: 3.4, z: 0.5, rx: -0.9, ry: PI, rz: PI * 1.6, s: 1.1, a: 1, glow: 0 };
      const away = { x: 0, y: 2.9, z: -3, rx: 0.3, ry: PI, rz: 0.4, s: 0.6, a: 0, glow: 0 };
      const inGift = { x: 0, y: gy + 0.15, z: 0.3, rx: 0, ry: PI, rz: 0, s: 0.22, a: 0, glow: 0 };
      const G1 = { x: 0, y: 0.25 + Math.sin(t * 1.3) * 0.025, z: 0.5, rx: 0, ry: PI + Math.sin(t * 0.8) * 0.15, rz: Math.sin(t * 0.9) * 0.02, s: 0.95, a: 1, glow: 0 };
      const SIDE = { x: 0.56, y: 0.1 + Math.sin(t * 1.3) * 0.02, z: 0.25, rx: 0, ry: -0.12, rz: -0.07, s: 0.98, a: 1, glow: 0.7 };
      const ENDC = { x: 0, y: -0.06 + Math.sin(t * 1.3) * 0.02, z: 0.6, rx: 0, ry: Math.sin(t * 0.7) * 0.06, rz: Math.sin(t * 0.9) * 0.015, s: 0.9, a: 1, glow: 0.8 };
      let p;
      if (t < K.q - 0.2) p = mix(top, H0, eo(t / 1.0));
      else if (t < K.offer) p = mix(H0, away, eo((t - K.q + 0.2) / 0.7));
      else if (t < K.hamara - 0.05) p = mix(inGift, G1, eo((t - K.offer - 0.1) / 0.9));
      else if (t < K.reading - 0.15) p = mix(G1, inGift, eo((t - K.hamara + 0.05) / 0.6));
      else if (t < K.yaad) {
        const hero = add(HERO, float(t)); hero.ry = PI;
        p = mix({ ...inGift, a: 1, s: 0.4 }, hero, eo((t - K.reading + 0.15) / 1.0));
        const fk = (t - K.saaf + 0.4) / 0.6; p.ry = lerp(PI, float(t).ry, eob(fk)); p.glow = ss(K.saaf - 0.4, K.saaf + 0.3, t);
      } else if (t < K.cta - 0.1) { const hero = add(HERO, float(t)); hero.glow = 1; p = mix(hero, SIDE, eo((t - K.yaad) / 0.7)); }
      else p = mix(SIDE, ENDC, eo((t - K.cta + 0.1) / 0.8));
      setCard(card, p);
      // ---- calendar page: "sirf Christmas tak"
      const cIn = eob((t - K.tak0) / 0.7), cOut = eo((t - K.cta + 0.15) / 0.6);
      calGrp.visible = t > K.tak0 - 0.05 && cOut < 1;
      calGrp.position.set(-0.42 - 2.6 * cOut, -0.08 + Math.sin(t * 1.2) * 0.02, 0.85);
      calGrp.rotation.set(0, lerp(-PI / 2, 0.14, clamp(cIn)) - 0.8 * cOut, 0.05);
      calGrp.scale.setScalar(0.92 * Math.max(0.001, clamp(cIn * 1.2)));
      calGrp.userData.halo.material.opacity = 0.35 * clamp(cIn) * (1 - cOut);
      dimmer.material.opacity = 0;
    },
  };
};

// =====================================================================================================
// ₹21 offer, 13 s cut of the client's VO ("hamara ₹199 wala basic tarot reading plan ... sirf ₹21 mein" + "neeche diye link par
// click karein, apni ₹21 ki reading book karein"). The card (branded back) and ₹199 are on screen from frame 0; the card flips
// to The Sun as ₹21 lands, then settles into the end card.
// =====================================================================================================
EP.short = () => {
  let card;
  return {
    names: ["sun"],
    build() {
      snowMat.visible = false;
      card = makeCard("sun");
      burst(K.p199 - 0.05, [0, 0.5, 0.8], 0xffd27a, 26, 1.0);
      burst(K.p21 + 0.02, [0, -0.7, 0.8], 0xffd27a, 50, 1.8);
      burst(K.p21 + 0.1, [0, -0.7, 0.8], 0xff6fae, 30, 1.3);
      shards(K.p21, [0, -0.7, 0.6], goldMat, 26);
      firework({ t: K.p21 + 0.05, at: [-1.0, 1.35, -1.5], color: 0xffc860, n: 160, v: 1.7, life: 1.8, size: 0.08, gain: 0.8 });
      firework({ t: K.p21 + 0.3, at: [1.05, 1.15, -1.8], color: 0xff6fae, n: 160, v: 1.6, life: 1.8, size: 0.08, gain: 0.8 });
      burst(K.apni + 0.05, [0, -0.1, 0.8], 0xffd27a, 34, 1.3);
    },
    camera(t) { return { pos: [Math.sin(t * 0.3) * 0.06, 0.02, lerp(6.3, 6.05, ss(0, K.cta, t))], look: [0, 0, 0] }; },
    update(t) {
      const top = { x: 0, y: 0.45 + Math.sin(t * 1.3) * 0.02, z: 0.6, rx: 0, ry: PI + Math.sin(t * 0.9) * 0.22, rz: Math.sin(t * 0.8) * 0.03, s: 0.84 * (1 + 0.06 * (1 - eo(t / 0.6))), a: 1, glow: 0.35 };
      const endc = { x: 0, y: -0.06 + Math.sin(t * 1.3) * 0.02, z: 0.6, rx: 0, ry: Math.sin(t * 0.7) * 0.06, rz: Math.sin(t * 0.9) * 0.015, s: 0.9, a: 1, glow: 0.8 };
      const p = { ...top };
      p.ry = lerp(top.ry, Math.sin(t * 0.7) * 0.08, eob((t - K.p21 + 0.1) / 0.6));
      p.glow = lerp(0.35, 1, ss(K.p21 - 0.1, K.p21 + 0.4, t));
      setCard(card, t > K.cta - 0.1 ? mix(p, endc, eo((t - K.cta + 0.1) / 0.8)) : p);
      dimmer.material.opacity = 0;
    },
  };
};

// =====================================================================================================
const E = EP[ep]();
const defaultCam = () => ({ pos: [0, 0, 6.2], look: [0, 0, 0] });
function renderAt(t) {
  const w = WARM(t);
  sky.uniforms.uT.value = t; sky.uniforms.uCool.value = 1 - 0.9 * w; sky.uniforms.uWarm.value = 0.85 * w; sky.uniforms.uDim.value = 0.8 + 0.2 * w;
  key.color.setRGB(lerp(0.75, 1, w), lerp(0.8, 0.89, w), lerp(1, 0.69, w)); key.intensity = lerp(1.6, 2.2, w);
  bokeh.forEach((s) => { s.material.opacity = s.userData.b * (0.45 + 0.55 * w) * (0.75 + 0.25 * Math.sin(t * 0.8 + s.userData.ph)); });
  dustMat.opacity = 0.25 + 0.55 * w;
  updDust(t);
  E.update(t);
  updBursts(t); updFw(t); updShards(t);
  const c = (E.camera || defaultCam)(t);
  camera.position.set(...c.pos); camera.lookAt(...c.look); camera.updateMatrixWorld();
  composer.render();
}
let built = false;
async function build() {
  await Promise.all([document.fonts.load('800 120px "Cinzel"'), document.fonts.load('900 120px "Cinzel"'), document.fonts.load('italic 600 54px "Playfair"'), document.fonts.load('700 24px "Inter"'),
    document.fonts.load('800 80px "Baloo"'), document.fonts.load('800 80px "Baloo"', "शादी ₹21"), document.fonts.ready]);
  backTexture = makeBackTex(await loadImg("assets/img/logo.png").catch(() => null));
  await loadFronts(E.names);
  E.build();
  built = true;
  renderAt(window.__hfThreeTime || 0);
}
window.__hf = window.__hf || {};
window.__hf.buildReady = window.__hf.buildReady || {};
window.__hf.buildReady["ely-offer21-3d"] = build();
window.addEventListener("hf-seek", (e) => { if (built) renderAt(e.detail.time); });
window.__elyRender = (t) => renderAt(t);
