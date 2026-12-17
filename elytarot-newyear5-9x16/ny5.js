// Ely Tarot Christmas + New Year x5: the 3D layer (three.js), a pure function of HyperFrames time.
// window.__CFG (written by build/make.py) names the episode and its cue times (from the voiceover's word timings).
// Shared (from elytarot-xmas6-9x16/xmas6.js): sky, snow, bokeh, the tarot card rig, sparkle bursts, the end pose; new here:
// 4x multisampled post chain, 2x card art, fireworks with trails. Episodes: ny1 ornaments on a tree, ny2 midnight clock of
// twelve cards, ny3 tree of light + unopened gift, ny4 three fireworks over a city, ny5 sky lantern.
import * as THREE from "three";
import { EffectComposer } from "three/addons/postprocessing/EffectComposer.js";
import { RenderPass } from "three/addons/postprocessing/RenderPass.js";
import { UnrealBloomPass } from "three/addons/postprocessing/UnrealBloomPass.js";
import { OutputPass } from "three/addons/postprocessing/OutputPass.js";
import { RoundedBoxGeometry } from "three/addons/geometries/RoundedBoxGeometry.js";
import { RoomEnvironment } from "three/addons/environments/RoomEnvironment.js";

const CFG = window.__CFG;
const { W, H, T, ep } = CFG;

let seed = 2027;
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
scene.add(new THREE.Points(snowGeo, snowMat));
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
const EP = {};

// ---------- ny1: three glass ornaments on a tree ----------
EP.ny1 = () => {
  const names = ["priestess", "chariot", "hierophant"];
  const X = [-0.78, 0, 0.78], Y = [-0.22, 0.16, -0.22], Z = 0.3, R = 0.3;
  const COLS = [0xa8102e, 0xb98a22, 0x4426a0];
  const orns = [], cards = [];
  let tree, lights, star, starHalo; const lb = [];
  const numTex = (n) => canvasTex(1024, 512, (x, w, h) => {
    x.fillStyle = "#000"; x.fillRect(0, 0, w, h); x.fillStyle = "#fff";
    x.font = '800 210px "Cinzel"'; x.textAlign = "center"; x.textBaseline = "middle"; x.fillText(String(n), w * 0.25, h * 0.53);
    for (const yy of [0.24, 0.78]) { x.fillRect(0, h * yy, w, 5); for (let i = 0; i < 32; i++) { x.beginPath(); x.arc((i + 0.5) * w / 32, h * yy + 2, 6, 0, PI * 2); x.fill(); } }
  });
  function makeOrn(k) {
    const mat = new THREE.MeshPhysicalMaterial({ color: COLS[k], metalness: 0.35, roughness: 0.14, clearcoat: 1, clearcoatRoughness: 0.04, emissive: 0xffc860, emissiveMap: numTex(k + 1), emissiveIntensity: 1 });
    const pivot = new THREE.Group(); pivot.position.set(X[k], Y[k] + R + 3.1, Z); scene.add(pivot);
    const body = new THREE.Group(); body.position.y = -(R + 3.1); pivot.add(body);
    const ball = new THREE.Mesh(new THREE.SphereGeometry(R, 64, 40), mat); body.add(ball);
    const cap = new THREE.Mesh(new THREE.CylinderGeometry(0.06, 0.075, 0.09, 24), goldMat); cap.position.y = R + 0.02; body.add(cap);
    const loop = new THREE.Mesh(new THREE.TorusGeometry(0.035, 0.01, 8, 20), goldMat); loop.position.y = R + 0.1; body.add(loop);
    const glow = sprite(0xffc070, 1.5, 0); glow.position.z = -0.1; body.add(glow);
    const str = new THREE.Mesh(new THREE.CylinderGeometry(0.004, 0.004, 3, 6), std(0xf0d090, { emissive: 0x806020, emissiveIntensity: 0.6 })); str.position.y = -1.5; pivot.add(str);
    return { pivot, body, ball, mat, glow, str };
  }
  function makeTree() {
    tree = new THREE.Group(); tree.position.set(0, -0.6, -2.4); scene.add(tree);
    const H = 5.6, Rb = 2.1, y0 = -2.6;
    const core = new THREE.Mesh(new THREE.ConeGeometry(Rb * 0.9, H, 32, 1, true), std(0x03140c, { roughness: 0.95 })); core.position.y = y0 + H / 2; tree.add(core);
    const N = 4200, ng = new THREE.ConeGeometry(0.04, 0.26, 4); ng.translate(0, 0.13, 0);
    const im = new THREE.InstancedMesh(ng, std(0xffffff, { roughness: 0.65 }), N);
    const m = new THREE.Matrix4(), q = new THREE.Quaternion(), up = new THREE.Vector3(0, 1, 0), dir = new THREE.Vector3(), pos = new THREE.Vector3(), sc = new THREE.Vector3(), col = new THREE.Color();
    for (let i = 0; i < N; i++) {
      const h = Math.pow(rnd(), 0.8), a = rnd() * PI * 2, r = Rb * (1 - h) * (0.86 + rnd() * 0.16);
      pos.set(Math.cos(a) * r, y0 + h * H, Math.sin(a) * r);
      dir.set(Math.cos(a), -0.5 + rnd() * 0.3, Math.sin(a)).normalize(); q.setFromUnitVectors(up, dir);
      sc.setScalar((0.8 + rnd() * 0.6) * (1 - h * 0.45)); m.compose(pos, q, sc); im.setMatrixAt(i, m);
      col.setHSL(0.37 + rnd() * 0.05, 0.5, 0.1 + rnd() * 0.1); im.setColorAt(i, col);
    }
    tree.add(im);
    const L = 340, lp = new Float32Array(L * 3);
    const PAL = [[1, 0.78, 0.45], [1, 0.55, 0.75], [0.78, 0.66, 1], [1, 0.92, 0.7]];
    for (let i = 0; i < L; i++) { const h = i / L, a = h * PI * 2 * 9 + rnd() * 0.4, r = Rb * (1 - h) * 0.98 + 0.06; lp.set([Math.cos(a) * r, y0 + h * H * 0.96 + (rnd() - 0.5) * 0.12, Math.sin(a) * r], i * 3); lb.push([...PAL[i % 4], rnd() * 6.28, 1.2 + rnd() * 2.6]); }
    lights = new THREE.BufferGeometry(); lights.setAttribute("position", new THREE.Float32BufferAttribute(lp, 3)); lights.setAttribute("color", new THREE.Float32BufferAttribute(new Float32Array(L * 3), 3));
    tree.add(new THREE.Points(lights, new THREE.PointsMaterial({ map: dotTex, size: 0.15, vertexColors: true, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending })));
    star = starMesh(0.34, 0.14, 0.08, new THREE.MeshStandardMaterial({ color: 0xffd27a, emissive: 0xffb040, emissiveIntensity: 1.3, metalness: 0.6, roughness: 0.3 })); star.position.set(0, y0 + H + 0.12, 0); tree.add(star);
    starHalo = sprite(0xffd080, 2.4, 0.7); starHalo.position.set(0, y0 + H + 0.12, 0.15); tree.add(starHalo);
  }
  return {
    names,
    build() {
      makeTree();
      for (let k = 0; k < 3; k++) orns.push(makeOrn(k));
      names.forEach((n) => cards.push(makeCard(n)));
      [T.o1, T.o2, T.o3].forEach((t, k) => { shards(t + 0.45, [X[k], Y[k], Z], orns[k].mat, 30); burst(t + 0.45, [X[k], Y[k], Z + 0.1], 0xffe0a0, 26, 0.8); });
      [T.n1, T.n2, T.n3].forEach((t) => burst(t + 0.05, [HERO.x, HERO.y, HERO.z]));
    },
    camera(t) { const k = ss(0, 4, t); return { pos: [Math.sin(t * 0.25) * 0.08, 0.05, lerp(6.9, 6.2, eo(k))], look: [0, 0.05, 0] }; },
    update(t) {
      const c = lights.attributes.color.array;
      lb.forEach((b, i) => { const k = 0.3 + 1.5 * Math.pow(0.5 + 0.5 * Math.sin(t * b[4] + b[3]), 2); c[i * 3] = b[0] * k; c[i * 3 + 1] = b[1] * k; c[i * 3 + 2] = b[2] * k; });
      lights.attributes.color.needsUpdate = true;
      tree.rotation.y = t * 0.035; star.rotation.y = t * 0.7; starHalo.material.opacity = 0.55 + 0.15 * Math.sin(t * 2);
      const O = [T.o1, T.o2, T.o3], N = [T.n1, T.n2, T.n3], P = [T.p1, T.p2, T.p3];
      const endK = ss(T.end - 0.1, T.end + 0.7, t);
      orns.forEach((o, k) => {
        const pulse = Math.exp(-Math.pow((t - P[k] - 0.1) / 0.18, 2)), charge = ss(O[k] - 0.1, O[k] + 0.4, t);
        const shake = t > O[k] && t < O[k] + 0.45 ? Math.sin((t - O[k]) * 46) * 0.03 * (1 - (t - O[k]) / 0.45) : 0;
        o.pivot.rotation.z = Math.sin(t * 0.9 + k * 1.7) * 0.012 + shake; o.pivot.rotation.x = Math.sin(t * 0.7 + k) * 0.008;
        o.ball.rotation.y = Math.sin(t * 0.6 + k) * 0.22;
        const pop = ss(O[k] + 0.38, O[k] + 0.48, t);
        o.body.scale.setScalar((1 + pulse * 0.14 + charge * 0.12) * (1 - pop));
        o.body.visible = pop < 0.999; o.str.visible = pop < 0.999;
        o.mat.emissiveIntensity = 1 + pulse * 1.6 + charge * 3;
        o.glow.material.opacity = 0.22 + pulse * 0.5 + charge * 0.7;
      });
      cards.forEach((cd, k) => {
        const from = { x: X[k], y: Y[k], z: Z, ry: PI, s: 0.25, a: 0, glow: 0 };
        const rise = { x: X[k] * 0.55, y: Y[k] + 0.3, z: 0.5, ry: PI + 0.4, rz: 0.08, s: 0.85, a: 1, glow: 0.5 };
        const slot = { x: X[k], y: Y[k], z: Z, ry: 0, s: 0.4, a: 1, glow: 0.35 };
        setCard(cd, pickPath(t, k, { start: O[k] + 0.45, from, rise, slot, n0: N[k], next: k < 2 ? O[k + 1] : T.tell, tell: T.tell }));
      });
      const reveal = Math.max(...N.map((n, k) => ss(n - 0.3, n + 0.2, t) * (1 - ss((k < 2 ? O[k + 1] : T.tell) - 0.4, (k < 2 ? O[k + 1] : T.tell), t))));
      dimmer.material.opacity = Math.max(0.28 * reveal, 0.4 * ss(T.tell - 0.2, T.tell + 0.4, t), 0.6 * endK);
    },
  };
};

// ---------- ny2: a clock of twelve cards; at midnight the Fool turns ----------
EP.ny2 = () => {
  const NAMES = ["fool", "magician", "priestess", "empress", "emperor", "hierophant", "lovers", "chariot", "strength", "hermit", "wheel", "justice"];
  const CY = 0.12, RR = 0.86, clock = new THREE.Group(), cards = [];
  let face, rim, rimMat, hHand, mHand, sHand;
  const faceTex = () => canvasTex(1024, 1024, (x, w, h) => {
    const c = w / 2, g = x.createRadialGradient(c, c, 0, c, c, c); g.addColorStop(0, "#241650"); g.addColorStop(0.7, "#120a32"); g.addColorStop(1, "#07041a");
    x.fillStyle = g; x.beginPath(); x.arc(c, c, c, 0, PI * 2); x.fill();
    x.strokeStyle = GOLD(x, 0, h);
    for (let i = 0; i < 60; i++) { const a = (i / 60) * PI * 2, r0 = i % 5 ? 0.93 : 0.88; x.lineWidth = i % 5 ? 3 : 8; x.beginPath(); x.moveTo(c + Math.cos(a) * c * r0, c + Math.sin(a) * c * r0); x.lineTo(c + Math.cos(a) * c * 0.975, c + Math.sin(a) * c * 0.975); x.stroke(); }
    x.lineWidth = 3; x.globalAlpha = 0.5; for (const r of [0.42, 0.6]) { x.beginPath(); x.arc(c, c, c * r, 0, PI * 2); x.stroke(); }
    x.globalAlpha = 0.35; x.fillStyle = GOLD(x, 0, h); for (let i = 0; i < 8; i++) { starPath(x, c + Math.cos(i * PI / 4) * c * 0.51, c + Math.sin(i * PI / 4) * c * 0.51, 14, 6, 4); x.fill(); }
  });
  const handMat = std(0xf2c45a, { metalness: 0.9, roughness: 0.25, emissive: 0x6a4210, emissiveIntensity: 0.4, transparent: true });
  const hand = (w, l, z, mat = handMat) => { const g = new THREE.BoxGeometry(w, l, 0.02); g.translate(0, l / 2 - 0.08, 0); const m = new THREE.Mesh(g, mat); m.position.z = z; clock.add(m); return m; };
  const angle = (i) => PI / 2 - (i / 12) * PI * 2;
  return {
    names: NAMES,
    build() {
      clock.position.set(0, CY, 0); scene.add(clock);
      face = new THREE.Mesh(new THREE.CircleGeometry(1.12, 128), new THREE.MeshBasicMaterial({ map: faceTex(), transparent: true, opacity: 0.95, color: 0xb0a8d0 })); face.position.z = -0.06; clock.add(face);
      rimMat = std(0xe0a845, { metalness: 0.85, roughness: 0.28, emissive: 0xffa030, emissiveIntensity: 0, transparent: true });
      rim = new THREE.Mesh(new THREE.TorusGeometry(1.13, 0.035, 20, 200), rimMat); clock.add(rim);
      const rim2 = new THREE.Mesh(new THREE.TorusGeometry(1.22, 0.012, 10, 200), rimMat); clock.add(rim2);
      hHand = hand(0.06, 0.5, 0.1); mHand = hand(0.04, 0.8, 0.12);
      sHand = hand(0.014, 0.9, 0.14, std(0xff9a7a, { emissive: 0xff5030, emissiveIntensity: 0.8 }));
      const pin = new THREE.Mesh(new THREE.SphereGeometry(0.05, 20, 14), goldMat); pin.position.z = 0.16; clock.add(pin);
      NAMES.forEach((n) => cards.push(makeCard(n)));
      // fireworks at midnight, again on "2027", and over the end card
      const cols = [0xffc860, 0xff6fae, 0xa98bff, 0xfff0c0, 0x7fe0ff, 0xffa050];
      const shots = [[T.fool - 0.05, -1.6, 2.4], [T.fool + 0.35, 1.7, 2.9], [T.fool + 0.8, -0.4, 3.3], [T.fool + 1.3, 1.1, 1.6], [T.fool + 1.9, -1.9, 1.2],
        [T.page + 0.1, 0.2, 2.8], [T.page + 0.7, -1.5, 2.0], [T.page + 1.3, 1.6, 2.2], [T.end + 0.3, -1.3, 2.8], [T.end + 1.1, 1.4, 3.0]];
      shots.forEach(([t0, x, y], i) => firework({ t: t0, at: [x, y, -5], from: [x * 0.8, -5, -5], rise: 0.9, color: cols[i % 6], n: 240, v: 2.4, life: 2.3, size: 0.09 }));
      skyShow([T.fool + 2.6, T.fool + 3.4, T.fool + 4.6, T.begin + 3.0, T.save + 0.8, T.end + 2.2, T.end + 3.4], 2);
      burst(T.fool + 0.6, [HERO.x, HERO.y, HERO.z], 0xffe0a0, 34, 1.2);
    },
    camera(t) { return { pos: [Math.sin(t * 0.3) * 0.06, 0.1, lerp(7.6, 7.0, eo(ss(0, T.c3, t))) - 0.3 * ss(T.c3, T.fool, t)], look: [0, 0.1, 0] }; },
    update(t) {
      const f = t - T.fool, fl = Math.floor(f), tick = fl + eob(clamp((f - fl) / 0.14));
      const mins = 57 + 3 * Math.min(1, Math.max(0, (t - 0.0) / (T.fool - 0.0))) ;
      sHand.rotation.z = -(f < 0 ? tick : tick) / 60 * PI * 2;
      mHand.rotation.z = -(Math.min(mins, 60) / 60) * PI * 2 - Math.max(0, f) / 3600 * PI * 2;
      hHand.rotation.z = -((11 + Math.min(mins, 60) / 60) / 12) * PI * 2;
      const C = [T.c3, T.c2, T.c1], cnt = C.reduce((m, c) => Math.max(m, Math.exp(-Math.pow((t - c - 0.1) / 0.22, 2))), 0);
      rimMat.emissiveIntensity = 0.15 + cnt * 1.6 + 2.5 * Math.exp(-Math.pow((t - T.fool) / 0.3, 2));
      const gone = ss(T.fool + 0.2, T.fool + 1.3, t);
      clock.scale.setScalar(1 + gone * 0.5 + cnt * 0.02); clock.visible = gone < 0.999;
      face.material.opacity = 0.95 * (1 - gone); rimMat.opacity = 1 - gone; handMat.opacity = 1 - gone;
      clock.position.z = -gone * 1.5;
      const endK = ss(T.end - 0.1, T.end + 0.7, t);
      cards.forEach((cd, i) => {
        const a = angle(i), deal = eo((t - 0.25 - i * 0.07) / 0.5);
        const sweep = Math.exp(-Math.pow((t - T.twelve - 0.05 - i * 0.06) / 0.12, 2));
        const ring = { x: Math.cos(a) * RR * deal, y: CY + Math.sin(a) * RR * deal, z: 0.03, ry: PI, s: 0.36 * (0.3 + 0.7 * deal), a: clamp(deal * 3), glow: 0.6 * sweep + 0.5 * cnt };
        let p = ring;
        p = add(p, { y: Math.sin(t * 2 + i) * 0.006 + cnt * 0.015 * Math.sin(i * 2.3) });
        if (i === 0) {
          p = add(p, { glow: 0.8 * cnt, s: 0.04 * cnt });
          if (t > T.fool - 0.15) { const hero = add(HERO, float(t)); p = mix(p, hero, eo((t - T.fool + 0.15) / 0.9)); p.ry = lerp(PI, 0, eob((t - T.fool - 0.15) / 0.65)); p.glow = 1.2; }
          if (t > T.end - 0.1) p = mix(p, ENDP, eo((t - T.end + 0.1) / 0.8));
        } else if (t > T.fool) {
          const k = eo((t - T.fool) / 1.1), r = lerp(RR, 3.2, k);
          p = { x: Math.cos(a) * r, y: CY + Math.sin(a) * r, z: 0.03 - k * 1.5, ry: PI + k * 2.5, rz: k * (i % 2 ? 1 : -1), s: 0.36, a: 1 - k, glow: 0 };
        }
        setCard(cd, p);
      });
      sky.uniforms.uWarm.value = 0.35 * Math.exp(-Math.pow((t - T.fool - 0.3) / 0.6, 2));
      dimmer.material.opacity = 0.6 * endK;
    },
  };
};

// ---------- ny3: a tree made of light; one gift under it is still unopened ----------
EP.ny3 = () => {
  const tree = new THREE.Group(); let geo, gift, card, star, starHalo, pool; const base = [];
  const H = 3.5, Rb = 1.35, y0 = -1.5;
  return {
    names: ["temperance"],
    build() {
      tree.position.set(0, -0.12, -1.3); scene.add(tree);
      const P = [], C = [];
      const push = (x, y, z, c, ph, h) => { P.push(x, y, z); C.push(0, 0, 0); base.push([...c, ph, h]); };
      for (let s = 0; s < 3; s++) for (let j = 0; j < 760; j++) {
        const h = j / 760, a = h * PI * 2 * 7 + (s * PI * 2) / 3, r = Rb * (1 - h) + 0.02;
        push(Math.cos(a) * r + (rnd() - 0.5) * 0.02, y0 + h * H, Math.sin(a) * r + (rnd() - 0.5) * 0.02, s === 1 ? [1, 0.62, 0.8] : [1, 0.82, 0.5], rnd() * 6.28, h);
      }
      for (let j = 0; j < 1700; j++) {
        const h = 1 - Math.sqrt(rnd()), a = rnd() * PI * 2, r = Rb * (1 - h) * Math.sqrt(rnd());
        push(Math.cos(a) * r, y0 + h * H, Math.sin(a) * r, [[0.75, 0.62, 1], [1, 0.75, 0.5], [0.95, 0.9, 1]][j % 3].map((v) => v * 0.55), rnd() * 6.28, h);
      }
      geo = new THREE.BufferGeometry(); geo.setAttribute("position", new THREE.Float32BufferAttribute(P, 3)); geo.setAttribute("color", new THREE.Float32BufferAttribute(C, 3));
      tree.add(new THREE.Points(geo, new THREE.PointsMaterial({ map: dotTex, size: 0.06, vertexColors: true, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending })));
      star = starMesh(0.24, 0.1, 0.06, new THREE.MeshStandardMaterial({ color: 0xffe0a0, emissive: 0xffc060, emissiveIntensity: 1.6, metalness: 0.5, roughness: 0.3 })); star.position.set(0, y0 + H + 0.12, 0); tree.add(star);
      starHalo = sprite(0xffd890, 1.9, 0.75); starHalo.position.set(0, y0 + H + 0.12, 0.1); tree.add(starHalo);
      pool = new THREE.Mesh(new THREE.PlaneGeometry(4.2, 4.2), new THREE.MeshBasicMaterial({ map: glowTex, color: 0xffb870, transparent: true, opacity: 0.4, depthWrite: false, blending: THREE.AdditiveBlending }));
      pool.rotation.x = -PI / 2; pool.position.set(0, y0 - 0.02, 0); tree.add(pool);
      gift = makeGift(0x14605e, 0.46); gift.g.position.set(0, -1.38, 0.3); gift.g.rotation.set(0.12, -0.45, 0); scene.add(gift.g);
      card = makeCard("temperance");
      burst(T.temp + 0.25, [0, -1.0, 0.4], 0xffe0a0, 28, 0.8);
      burst(T.temp + 1.3, [HERO.x, HERO.y, HERO.z], 0xffe0a0, 30, 1.1);
    },
    camera(t) {
      const inK = eo(ss(0.3, T.temp - 0.2, t)), outK = eo(ss(T.temp + 0.2, T.temp + 1.8, t));
      const a = { pos: [0, 0.1, 7.4], look: [0, 0.15, 0] }, b = { pos: [0, -0.75, 4.6], look: [0, -1.0, 0] }, c = { pos: [0, 0, 6.2], look: [0, 0.05, 0] };
      const m = (p, q, k) => p.map((v, i) => lerp(v, q[i], k));
      return { pos: m(m(a.pos, b.pos, inK), c.pos, outK), look: m(m(a.look, b.look, inK), c.look, outK) };
    },
    update(t) {
      tree.rotation.y = t * 0.16;
      const breathe = ss(T.breathe - 0.2, T.breathe + 0.8, t) * (1 - ss(T.send + 0.5, T.send + 2, t));
      tree.scale.setScalar(1 + (0.012 + 0.03 * breathe) * Math.sin(t * 1.3));
      const wave = clamp((t - T.peace) / 2.4), waveOn = t > T.peace && t < T.peace + 2.8;
      const warm = 0.85 + 0.35 * ss(T.temp, T.temp + 1.5, t);
      const c = geo.attributes.color.array;
      base.forEach((b, i) => {
        let k = (0.55 + 0.45 * Math.sin(t * 2.1 + b[3])) * warm;
        if (waveOn) k += 1.6 * Math.exp(-Math.pow((b[4] - wave * 1.2 + 0.1) / 0.08, 2));
        c[i * 3] = b[0] * k; c[i * 3 + 1] = b[1] * k; c[i * 3 + 2] = b[2] * k;
      });
      geo.attributes.color.needsUpdate = true;
      star.rotation.y = t * 0.8; starHalo.material.opacity = 0.6 + 0.2 * Math.sin(t * 2.2) + 0.4 * (waveOn ? Math.exp(-Math.pow((wave - 0.92) / 0.06, 2)) : 0);
      pool.material.opacity = 0.32 + 0.12 * Math.sin(t * 1.3) + 0.2 * breathe;
      // the gift: waits, glows, opens on "Temperance"
      const open = ss(T.temp - 0.25, T.temp + 0.25, t), endK = ss(T.end - 0.1, T.end + 0.7, t);
      const wob = t < T.temp - 0.3 ? Math.exp(-Math.pow((t - T.yours - 0.2) / 0.2, 2)) * Math.sin(t * 40) * 0.05 : 0;
      gift.g.rotation.z = wob;
      gift.lid.position.set(open * 0.25, 0.24 + open * 0.9, open * 0.25); gift.lid.rotation.set(open * 1.1, 0, -open * 1.4); gift.lid.visible = open < 0.98;
      gift.inner.material.opacity = 0.25 + 0.2 * Math.sin(t * 3) + 0.8 * ss(T.temp - 0.4, T.temp, t);
      gift.g.scale.setScalar(1 - endK * 0.999);
      const from = { x: 0, y: -1.3, z: 0.3, ry: PI, s: 0.25, a: 0, glow: 0 }, rise = { x: 0, y: -0.45, z: 0.55, ry: PI + 0.35, s: 0.85, a: 1, glow: 0.6 };
      let p = from;
      if (t > T.temp) p = mix(from, rise, eo((t - T.temp) / 0.6));
      if (t > T.temp + 0.6) { p = mix(rise, add(HERO, float(t)), ss(T.temp + 0.6, T.temp + 1.5, t)); p.ry = lerp(PI + 0.35, 0, eob((t - T.temp - 0.7) / 0.6)); }
      p.a = clamp((t - T.temp) * 4);
      p.glow = 1 + 0.3 * breathe;
      if (t > T.end - 0.1) p = mix(p, ENDP, eo((t - T.end + 0.1) / 0.8));
      setCard(card, p);
      dimmer.material.opacity = Math.max(0.2 * ss(T.temp + 0.6, T.temp + 1.5, t), 0.55 * endK);
    },
  };
};

// ---------- ny4: three fireworks over a city, each bursts into a card ----------
EP.ny4 = () => {
  const names = ["emperor", "justice", "judgement"], cards = [], X = [-0.8, 0, 0.8];
  const COL = [[0xffc860, 0xfff2d0], [0xff6fae, 0xffe0f0], [0x9c84ff, 0xe8e0ff]];
  let city;
  const cityTex = () => canvasTex(2048, 1024, (x, w, h) => {
    x.clearRect(0, 0, w, h);
    let px = 0; const r = () => rnd();
    while (px < w) {
      const bw = 26 + r() * 60, bh = h * (0.16 + Math.pow(r(), 1.5) * 0.36), top = h - bh;
      const g = x.createLinearGradient(0, top, 0, h); g.addColorStop(0, "#150c33"); g.addColorStop(1, "#06030f");
      x.fillStyle = g; x.fillRect(px, top, bw - 4, bh);
      if (r() < 0.15) { x.fillRect(px + bw * 0.45, top - 30 - r() * 40, 3, 40 + r() * 40); }
      for (let wy = top + 8; wy < h - 6; wy += 11) for (let wx = px + 5; wx < px + bw - 8; wx += 8) if (r() < 0.28) { x.fillStyle = r() < 0.7 ? "rgba(255,196,120,.8)" : "rgba(255,240,210,.85)"; x.fillRect(wx, wy, 4, 5); }
      px += bw - 2;
    }
    const haze = x.createLinearGradient(0, h * 0.5, 0, h); haze.addColorStop(0, "rgba(120,60,160,0)"); haze.addColorStop(1, "rgba(120,60,160,.25)");
    x.globalCompositeOperation = "source-atop"; x.fillStyle = haze; x.fillRect(0, 0, w, h);
  });
  return {
    names,
    build() {
      city = canvasPlane(16, 8, cityTex()); city.position.set(0, -0.85, -4); scene.add(city);
      names.forEach((n) => cards.push(makeCard(n)));
      const F = [T.f1, T.f2, T.f3], N = [T.n1, T.n2, T.n3];
      F.forEach((f, k) => {
        const at = [X[k] * 0.55, 0.55, -0.4];
        const to = []; for (let i = 0; i < 300; i++) { const u = rnd(), v = rnd(), edge = rnd() < 0.55; let px = u - 0.5, py = v - 0.5;
          if (edge) { const s = Math.floor(rnd() * 4); if (s === 0) px = -0.5; else if (s === 1) px = 0.5; else if (s === 2) py = -0.5; else py = 0.5; }
          to.push([HERO.x + px * CW * HERO.s, HERO.y + py * CH * HERO.s, HERO.z + 0.02]); }
        firework({ t: f + 0.75, at, from: [X[k] * 1.2, -3.6, -0.6], rise: 0.8, color: COL[k][0], color2: COL[k][1], n: 300, v: 2.6, size: 0.075, conv: { t: N[k] - 0.6, dur: 0.55, to: (i) => to[i] } });
        burst(N[k] - 0.02, [HERO.x, HERO.y, HERO.z], COL[k][1], 30, 1.2);
      });
      skyShow([0.2, 1.1, 2.0, 3.0, 4.1, 5.2, 10.0, 15.6, 22.0, 23.6, 24.6, T.end + 0.6, T.end + 1.5, T.end + 2.6, T.end + 3.6], 0);
    },
    camera(t) { return { pos: [Math.sin(t * 0.2) * 0.1, 0.02, 6.4 - 0.2 * ss(0, 6, t)], look: [0, 0.1, 0] }; },
    update(t) {
      const F = [T.f1, T.f2, T.f3], N = [T.n1, T.n2, T.n3];
      city.position.x = Math.sin(t * 0.2) * -0.15;
      cards.forEach((cd, k) => {
        const next = k < 2 ? F[k + 1] : T.comment;
        const hero = add(HERO, float(t));
        const slot = { x: X[k], y: 0.45, z: 0.6, ry: 0, s: 0.3, a: 0, glow: 0 };
        const row = { x: X[k], y: 0.45, z: 0.6, ry: 0, s: 0.92, a: 1, glow: 0.6 };
        const endp = { x: [-0.56, 0, 0.56][k], y: -0.15, z: 0.6, ry: 0, s: 0.66, a: 1, glow: 0.6 };
        let p;
        if (t < N[k] - 0.1) p = { ...hero, a: 0 };
        else if (t < next - 0.25) { p = { ...hero }; const k1 = clamp((t - N[k] + 0.1) / 0.35); p.a = k1; p.ry = lerp(-0.5, 0, eo(k1)) + float(t).ry; p.s = HERO.s * lerp(0.94, 1, eo(k1)); p.glow = 1 + 1.5 * (1 - k1); }
        else if (t < T.comment - 0.2) p = mix(hero, slot, eo((t - next + 0.25) / 0.5));
        else p = mix(k < 2 ? slot : hero, row, eo((t - T.comment + 0.2) / 0.6));
        if (t > T.end - 0.1) p = mix(p, endp, eo((t - T.end + 0.1) / 0.8));
        setCard(cd, p);
      });
      const fl = FWS.reduce((m, f) => Math.max(m, f.o.gain === undefined ? Math.exp(-Math.max(0, t - f.o.t) * 3) * (t > f.o.t ? 1 : 0) : 0), 0);
      sky.uniforms.uWarm.value = 0.25 * fl;
      dimmer.material.opacity = 0.55 * ss(T.end - 0.1, T.end + 0.7, t);
    },
  };
};

// ---------- ny5: a sky lantern; let one thing go ----------
EP.ny5 = () => {
  const lan = new THREE.Group(); let lmat, glow, glow2, light, note, card, hills; const others = [], sparks = [];
  const hillTex = () => canvasTex(2048, 768, (x, w, h) => {
    x.clearRect(0, 0, w, h);
    for (const [y0, amp, col] of [[0.5, 0.12, "#140c30"], [0.66, 0.1, "#0a0620"]]) {
      x.fillStyle = col; x.beginPath(); x.moveTo(0, h);
      for (let i = 0; i <= 64; i++) { const u = i / 64; x.lineTo(u * w, h * (y0 - amp * (0.5 * Math.sin(u * 7.1 + y0 * 9) + 0.3 * Math.sin(u * 17.3) + 0.2 * Math.sin(u * 3.3)))); }
      x.lineTo(w, h); x.closePath(); x.fill();
    }
    x.fillStyle = "rgba(255,190,110,.8)"; for (let i = 0; i < 40; i++) { x.beginPath(); x.arc(rnd() * w, h * (0.8 + rnd() * 0.18), 2 + rnd() * 2, 0, PI * 2); x.fill(); }
  });
  const S = { x: 0, y: -0.12, z: 0.7 };
  return {
    names: ["hermit"],
    build() {
      hills = canvasPlane(18, 6.75, hillTex()); hills.position.set(0, -2.6, -4); scene.add(hills);
      lmat = new THREE.ShaderMaterial({
        side: THREE.DoubleSide, uniforms: { uLit: { value: 0.3 }, uT: { value: 0 } },
        vertexShader: `varying vec2 vU; varying vec3 vN; void main(){ vU = uv; vN = normalize(normalMatrix * normal); gl_Position = projectionMatrix * modelViewMatrix * vec4(position,1.0); }`,
        fragmentShader: `uniform float uLit, uT; varying vec2 vU; varying vec3 vN;
          float h(vec2 p){ return fract(sin(dot(p, vec2(41.3,289.1))) * 43758.5); }
          void main(){
            float rib = smoothstep(0.0, 0.06, abs(fract(vU.x * 10.0) - 0.5) * 2.0 - 0.0);
            float band = 1.0 - 0.25 * (1.0 - smoothstep(0.03, 0.1, vU.y));
            float fib = 0.9 + 0.1 * h(floor(vU * vec2(180.0, 120.0)));
            float hot = mix(1.6, 0.8, vU.y);
            float rim = pow(1.0 - abs(vN.z), 1.5);
            vec3 c = mix(vec3(0.95, 0.38, 0.08), vec3(1.0, 0.78, 0.42), (1.0 - vU.y) * 0.8 + 0.2 * rim);
            c *= hot * fib * mix(0.55, 1.0, rib) * band * (0.94 + 0.06 * sin(uT * 9.0));
            gl_FragColor = vec4(c * mix(0.22, 1.15, uLit), 1.0); }`,
      });
      const prof = [[0.2, -0.42], [0.25, -0.3], [0.31, -0.12], [0.345, 0.08], [0.36, 0.24], [0.335, 0.36], [0.27, 0.44], [0.16, 0.5], [0.02, 0.53]].map(([r, y]) => new THREE.Vector2(r, y));
      const shell = new THREE.Mesh(new THREE.LatheGeometry(prof, 64), lmat); lan.add(shell);
      const wire = new THREE.Mesh(new THREE.TorusGeometry(0.2, 0.008, 8, 64), std(0x3a2a20)); wire.rotation.x = PI / 2; wire.position.y = -0.42; lan.add(wire);
      for (const r of [0, PI / 2]) { const w2 = new THREE.Mesh(new THREE.CylinderGeometry(0.005, 0.005, 0.4, 6), std(0x3a2a20)); w2.rotation.set(0, r, PI / 2); w2.position.y = -0.42; lan.add(w2); }
      glow = sprite(0xffb050, 1.3, 0); glow.position.y = -0.3; lan.add(glow);
      glow2 = sprite(0xffa040, 4.5, 0); glow2.position.set(0, 0, -0.2); lan.add(glow2);
      light = new THREE.PointLight(0xffa050, 0, 5, 1.6); light.position.y = -0.2; lan.add(light);
      lan.position.set(S.x, S.y, S.z); scene.add(lan);
      note = canvasPlane(0.2, 0.26, canvasTex(256, 320, (x, w, h) => { x.fillStyle = "#fff4e0"; x.fillRect(0, 0, w, h); x.strokeStyle = "rgba(120,80,60,.5)"; x.lineWidth = 4; for (let i = 0; i < 6; i++) { x.beginPath(); x.moveTo(30, 60 + i * 40); x.lineTo(w - 30 - (i % 3) * 30, 60 + i * 40); x.stroke(); } }), { side: THREE.DoubleSide, color: 0xffe2c0 });
      scene.add(note);
      for (let i = 0; i < 70; i++) { const s = sprite(i % 3 ? 0xffa040 : 0xffc070, 0.25 + rnd() * 0.35, 0); s.userData = { x: (rnd() - 0.5) * 12, z: -3 - rnd() * 10, t0: T.rise - 2 + rnd() * 16 - (i < 14 ? 12 : 0), v: 0.25 + rnd() * 0.25, ph: rnd() * 6.28 }; scene.add(s); others.push(s); }
      for (let i = 0; i < 40; i++) { const s = sprite(0xffc070, 0.04 + rnd() * 0.04, 0); s.userData = { ph: rnd(), dx: (rnd() - 0.5) * 0.4, life: 1.2 + rnd() }; lan.add(s); sparks.push(s); }
      card = makeCard("hermit");
      burst(T.hermit + 0.9, [HERO.x, HERO.y, HERO.z], 0xffe0a0, 32, 1.2);
    },
    update(t) {
      const lit = ss(T.put + 0.7, T.put + 1.3, t), riseK = ss(T.rise, T.hermit + 0.2, t), endK = ss(T.end - 0.1, T.end + 0.7, t);
      lmat.uniforms.uT.value = t; lmat.uniforms.uLit.value = 0.45 + 0.55 * lit;
      const flick = 1 + 0.06 * Math.sin(t * 13) + 0.04 * Math.sin(t * 29);
      glow.material.opacity = (0.4 + 0.5 * lit) * flick; glow2.material.opacity = (0.1 + 0.18 * lit) * flick; light.intensity = 3.5 * lit * flick;
      // rise: slow lift, then up and away into the sky
      const e = riseK * riseK * (3 - 2 * riseK);
      lan.position.set(S.x + Math.sin(t * 0.7) * 0.03 + e * 0.15, S.y + Math.sin(t * 1.1) * 0.025 + e * 1.75 + ss(T.hermit, T.end, t) * 0.6, S.z - e * 6.5 - ss(T.hermit, T.end, t) * 3);
      lan.rotation.set(Math.sin(t * 0.8) * 0.04, t * 0.15, Math.sin(t * 0.6) * 0.05);
      hills.position.y = -2.6 - e * 1.4;
      const fadeL = 1 - ss(T.hermit + 0.2, T.hermit + 1.5, t);
      lan.visible = fadeL > 0.01; lan.scale.setScalar(fadeL);
      sparks.forEach((s) => { const u = s.userData, k = ((t / u.life + u.ph) % 1); s.position.set(u.dx * k, -0.44 - k * 0.5, 0); s.material.opacity = lit * Math.sin(k * PI) * 0.8; });
      // the note: floats up from below and goes into the lantern
      const nk = ss(T.put - 2.2, T.put + 0.9, t);
      note.visible = nk > 0 && nk < 0.99;
      note.position.set(lerp(0.75, S.x, eo(nk)), lerp(-1.6, S.y - 0.42, nk) + Math.sin(nk * PI) * 0.35, lerp(1.4, S.z, nk));
      note.rotation.set(-0.4 + nk * 1.2, Math.sin(t * 2) * 0.3, Math.sin(t * 1.5) * 0.4 + nk);
      note.scale.setScalar(1 - ss(0.85, 0.99, nk) * 0.9);
      note.material.opacity = 1 - ss(0.9, 0.99, nk);
      others.forEach((s) => { const u = s.userData, k = t - u.t0; s.visible = k > 0; if (!s.visible) return; s.position.set(u.x + Math.sin(k * 0.5 + u.ph) * 0.2, -3.5 + k * u.v * (1 + e), u.z); s.material.opacity = 0.55 * ss(0, 1, k) * (0.85 + 0.15 * Math.sin(t * 7 + u.ph)) * (1 - 0.5 * endK); });
      // the Hermit: the lantern's light comes back as the card (the Hermit holds a lantern)
      const ck = (t - T.hermit - 0.1) / 1.2;
      let p = mix({ x: lan.position.x, y: lan.position.y, z: lan.position.z, ry: -0.7, rz: 0.2, s: 0.05, a: 0, glow: 1.5 }, add(HERO, float(t, ss(T.hermit + 1.3, T.hermit + 2.3, t))), eo(ck));
      p.a = clamp(ck * 3); p.glow = 1.1 + 0.3 * Math.exp(-Math.pow((t - T.light - 0.3) / 0.5, 2));
      if (t > T.end - 0.1) p = mix(p, ENDP, eo((t - T.end + 0.1) / 0.8));
      setCard(card, p);
      sky.uniforms.uWarm.value = 0.5 * lit * (1 - 0.6 * riseK);
      dimmer.material.opacity = 0.55 * endK;
    },
  };
};

// =====================================================================================================
const E = EP[ep]();
const defaultCam = () => ({ pos: [0, 0, 6.2], look: [0, 0, 0] });
function renderAt(t) {
  sky.uniforms.uT.value = t;
  bokeh.forEach((s) => { s.material.opacity = s.userData.b * (0.75 + 0.25 * Math.sin(t * 0.8 + s.userData.ph)); });
  updSnow(t); updDust(t);
  E.update(t);
  updBursts(t); updFw(t); updShards(t);
  const c = (E.camera || defaultCam)(t);
  camera.position.set(...c.pos); camera.lookAt(...c.look); camera.updateMatrixWorld();
  composer.render();
}
let built = false;
async function build() {
  await Promise.all([document.fonts.load('800 120px "Cinzel"'), document.fonts.load('italic 600 54px "Playfair"'), document.fonts.load('700 24px "Inter"'), document.fonts.ready]);
  backTexture = makeBackTex(await loadImg("assets/img/logo.png").catch(() => null));
  await loadFronts(E.names);
  E.build();
  built = true;
  renderAt(window.__hfThreeTime || 0);
}
window.__hf = window.__hf || {};
window.__hf.buildReady = window.__hf.buildReady || {};
window.__hf.buildReady["ely-ny5-3d"] = build();
window.addEventListener("hf-seek", (e) => { if (built) renderAt(e.detail.time); });
window.__elyRender = (t) => renderAt(t);
