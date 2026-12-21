// Ely Tarot 2027 life-question reels: the 3D layer (three.js), a pure function of HyperFrames time.
// window.__CFG (written by build/make.py) names the episode, its hero card and the cue times (from the voiceover's word timings).
// Shared engine from elytarot-newyear5-9x16/ny5.js (sky, bokeh, card rig with the branded Ely back, bursts, post chain).
// Each reel: a cool, dim problem scene -> "Ely pulled one card for you": the branded card falls in, the sky warms ->
// the card flips to its face while the problem resolves behind it -> end card.
import * as THREE from "three";
import { EffectComposer } from "three/addons/postprocessing/EffectComposer.js";
import { RenderPass } from "three/addons/postprocessing/RenderPass.js";
import { UnrealBloomPass } from "three/addons/postprocessing/UnrealBloomPass.js";
import { OutputPass } from "three/addons/postprocessing/OutputPass.js";
import { RoundedBoxGeometry } from "three/addons/geometries/RoundedBoxGeometry.js";
import { RoomEnvironment } from "three/addons/environments/RoomEnvironment.js";

const CFG = window.__CFG;
const { W, H, T, ep } = CFG;

let seed = 2701;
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
const WARM = (t) => ss(T.pull - 0.2, T.card + 0.6, t); // 0 = the problem, 1 = the answer
const ENDK = (t) => ss(T.end - 0.1, T.end + 0.7, t);
// the hero card: falls in showing the branded Ely back on "Ely pulled one card for you", flips to its face on the card name
function heroPose(t, ho = {}) {
  const top = { x: 0.2, y: 3.3, z: 0.5, rx: -0.9, ry: PI, rz: PI * 1.6, s: 1.1, a: 1, glow: 0 };
  const hold = { x: 0, y: 0.18, z: 0.6, rx: 0, ry: PI, rz: 0, s: 1.3, a: 1, glow: 0, ...ho };
  let p;
  if (t < T.pull) p = { ...top, a: 0 };
  else if (t < T.pull + 1.4) p = mix(top, hold, eo((t - T.pull) / 1.4));
  else p = add(hold, { y: Math.sin(t * 1.3) * 0.025, rz: Math.sin(t * 0.9) * 0.02, rx: Math.sin(t * 0.7) * 0.04 });
  const k = ss(T.card - 0.2, T.card + 0.5, t);
  if (k > 0) { p = mix(p, add(HERO, float(t)), k); p.ry = lerp(PI, 0, eob((t - T.card + 0.15) / 0.6)) + float(t).ry * k; }
  if (t > T.end - 0.1) p = mix(p, ENDP, eo((t - T.end + 0.1) / 0.8));
  return p;
}
function heroDim(t) { return Math.max(0.22 * ss(T.card - 0.2, T.card + 0.6, t), 0.55 * ENDK(t)); }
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
// EPISODES. Each returns { names, build(), update(t), camera?(t) }
// =====================================================================================================
const EP = {};

// ---------- preg: a calendar flips month after month; then a soft mobile of moon and stars ----------
EP.preg = () => {
  const MONTHS = ["JAN", "FEB", "MAR", "APR", "MAY", "JUN", "JUL", "AUG", "SEP", "OCT", "NOV", "DEC"], NF = 8;
  let cal, card, mobile, mobGlow; const pages = [], bubs = [], stars = [];
  const pageTex = (m, struck) => canvasTex(512, 600, (x, w, h) => {
    x.fillStyle = "#f3ebe2"; x.fillRect(0, 0, w, h);
    const g = x.createLinearGradient(0, 0, w, 0); g.addColorStop(0, "#6a3aa8"); g.addColorStop(1, "#b8508e");
    x.fillStyle = g; x.fillRect(0, 0, w, 132);
    x.fillStyle = "#fff2dc"; x.font = '800 86px "Cinzel"'; x.textAlign = "center"; x.textBaseline = "middle"; x.fillText(m, w / 2, 72);
    x.font = '600 28px "Inter"'; x.fillStyle = "#8c7f99";
    for (let r = 0; r < 5; r++) for (let c = 0; c < 7; c++) { const d = r * 7 + c + 1; if (d <= 31) x.fillText(String(d), 52 + c * 68, 184 + r * 86); }
    x.strokeStyle = "#d9a640"; x.lineWidth = 6; x.beginPath(); x.arc(52 + 4 * 68, 184 + 2 * 86, 34, 0, PI * 2); x.stroke();
    if (struck) { x.strokeStyle = "rgba(150,120,170,.75)"; x.lineWidth = 10; x.lineCap = "round"; x.beginPath(); x.moveTo(110, 520); x.lineTo(410, 200); x.stroke(); }
  });
  const crescentTex = canvasTex(256, 256, (x, w, h) => {
    x.fillStyle = GOLD(x, 0, h); x.beginPath(); x.arc(128, 128, 96, 0, PI * 2); x.fill();
    x.globalCompositeOperation = "destination-out"; x.beginPath(); x.arc(168, 104, 84, 0, PI * 2); x.fill();
  });
  return {
    names: ["empress"],
    build() {
      cal = new THREE.Group(); scene.add(cal);
      const board = new THREE.Mesh(new THREE.BoxGeometry(1.62, 1.95, 0.06), std(0x2a1648, { roughness: 0.7 })); board.position.set(0, -0.02, -0.06); cal.add(board);
      for (let i = 0; i < 7; i++) { const r = new THREE.Mesh(new THREE.TorusGeometry(0.05, 0.013, 8, 20), goldMat); r.position.set(-0.6 + i * 0.2, 0.88, 0.0); r.rotation.y = PI / 2; cal.add(r); }
      for (let i = 0; i < 12; i++) {
        const pivot = new THREE.Group(); pivot.position.set(0, 0.86, 0.012 + (11 - i) * 0.003); cal.add(pivot);
        const plain = pageTex(MONTHS[i], false), struck = i < NF ? pageTex(MONTHS[i], true) : null;
        const mat = new THREE.MeshBasicMaterial({ map: plain, color: 0x9c94ae, side: THREE.DoubleSide, transparent: true });
        const m = new THREE.Mesh(new THREE.PlaneGeometry(1.5, 1.76), mat); m.position.y = -0.9; pivot.add(m);
        pages.push({ pivot, mat, plain, struck, f: 0.9 + i * 0.55 });
      }
      [["Any good news?", -0.62, 0.62], ["Khushkhabri kab?", 0.6, 0.3], ["Still waiting?", -0.64, -0.38], ["When, beta?", 0.66, -0.7]]
        .forEach(([txt, x, y], i) => { const b = bubble(txt, 0.22); b.position.set(x, y, 0.35); bubs.push({ b, a: T.c2 + 0.15 + i * 0.4 }); });
      // a soft cradle mobile: crescent moon and stars on gold threads
      mobile = new THREE.Group(); scene.add(mobile);
      const ring = new THREE.Mesh(new THREE.TorusGeometry(0.9, 0.012, 8, 80), goldMat); ring.rotation.x = PI / 2; ring.position.y = 0.95; mobile.add(ring);
      const starM = new THREE.MeshStandardMaterial({ color: 0xffe0a0, emissive: 0xffb040, emissiveIntensity: 1.2, metalness: 0.5, roughness: 0.3, transparent: true });
      for (let i = 0; i < 6; i++) {
        const a = (i / 6) * PI * 2, len = 0.35 + (i % 3) * 0.22, x = Math.cos(a) * 0.9, z = Math.sin(a) * 0.9;
        const th = new THREE.Mesh(new THREE.CylinderGeometry(0.003, 0.003, len, 4), std(0xf0d090, { emissive: 0x806020, emissiveIntensity: 0.6 })); th.position.set(x, 0.95 - len / 2, z); mobile.add(th);
        const s = i % 3 === 1 ? canvasPlane(0.34, 0.34, crescentTex, { side: THREE.DoubleSide }) : starMesh(0.11, 0.045, 0.03, starM);
        s.position.set(x, 0.95 - len - 0.12, z); mobile.add(s); stars.push(s);
      }
      mobGlow = sprite(0xffc890, 4.2, 0); mobGlow.position.set(0, 0.4, -0.3); mobile.add(mobGlow);
      card = makeCard("empress");
      burst(T.pull + 0.35, [0, -0.3, -1.2], 0xff9ccc, 36, 1.2);
      burst(T.card + 0.1, [HERO.x, HERO.y, HERO.z]);
    },
    camera(t) { const w = WARM(t); return { pos: [Math.sin(t * 0.3) * 0.06, 0.02, lerp(lerp(6.7, 6.0, ss(0, T.pull, t)), 6.2, w)], look: [0, 0, 0] }; },
    update(t) {
      const w = WARM(t);
      cal.position.set(0, lerp(-0.12, -0.6, w), lerp(-0.35, -2.8, eo(w))); cal.rotation.set(-0.05, 0.16 + Math.sin(t * 0.4) * 0.04, 0);
      pages.forEach((p, i) => {
        if (p.struck) p.mat.map = t > p.f - 0.4 ? p.struck : p.plain;
        const k = i < NF ? ss(p.f, p.f + 0.5, t) : 0;
        p.pivot.rotation.x = -k * PI * 0.7; p.mat.opacity = (i < NF ? 1 - ss(p.f + 0.12, p.f + 0.38, t) : 1) * (1 - ENDK(t));
        p.pivot.visible = p.mat.opacity > 0.01;
      });
      bubs.forEach(({ b, a }) => popBubble(b, t, a, T.pull - 0.1));
      const ek = ENDK(t); cal.visible = ek < 0.99; cal.scale.setScalar(1 - 0.999 * ek);
      mobile.visible = w > 0.01 && ek < 0.99; mobile.position.set(0, lerp(2.8, 0.15, eo(w)) + 3 * eo(ek), -1.6); mobile.rotation.y = t * 0.45;
      stars.forEach((s, i) => { s.rotation.y = -t * 0.45 + Math.sin(t + i) * 0.3; });
      mobGlow.material.opacity = 0.35 * w * (0.85 + 0.15 * Math.sin(t * 1.4));
      setCard(card, heroPose(t)); dimmer.material.opacity = heroDim(t);
    },
  };
};

// ---------- job: rejection letters rain down and pile up; then they swirl into the Wheel of Fortune ----------
EP.job = () => {
  const N = 48, envs = [];
  let wheel, wheelMats = [], card, pool;
  const STAMPS = ["REJECTED", "NO REPLY", "REJECTED", "", "ON HOLD", "REJECTED"];
  const envTex = (stamp) => canvasTex(512, 330, (x, w, h) => {
    x.fillStyle = "#ece3d6"; x.fillRect(0, 0, w, h);
    x.strokeStyle = "rgba(120,100,80,.45)"; x.lineWidth = 4; x.beginPath(); x.moveTo(0, 0); x.lineTo(w / 2, h * 0.55); x.lineTo(w, 0); x.stroke();
    x.fillStyle = "rgba(90,80,110,.45)"; for (let i = 0; i < 3; i++) x.fillRect(150, 214 + i * 28, 220 - i * 40, 10);
    if (stamp) { x.save(); x.translate(w * 0.6, h * 0.42); x.rotate(-0.22); x.strokeStyle = "#c42a4c"; x.fillStyle = "#c42a4c"; x.lineWidth = 8; x.strokeRect(-160, -44, 320, 88); x.font = '800 54px "Inter"'; x.textAlign = "center"; x.textBaseline = "middle"; x.fillText(stamp, 0, 4); x.restore(); }
  });
  return {
    names: ["wheel"],
    build() {
      const texs = STAMPS.map(envTex), plain = envTex(""), edge = new THREE.MeshBasicMaterial({ color: 0x8a8296 });
      const geo = new THREE.BoxGeometry(0.5, 0.32, 0.008);
      for (let i = 0; i < N; i++) {
        const fm = new THREE.MeshBasicMaterial({ map: texs[i % texs.length], color: 0x8c86a2, transparent: true }), bm = new THREE.MeshBasicMaterial({ map: plain, color: 0x8c86a2, transparent: true });
        const m = new THREE.Mesh(geo, [edge, edge, edge, edge, fm, bm]); scene.add(m);
        const u = i / N, rx = (rnd() - 0.5) * 2.3 * (1 - u * 0.45);
        const rest = [rx, -1.62 + 0.75 * u * (1 - Math.pow(rx / 1.3, 2)) + rnd() * 0.1, -0.4 + rnd() * 0.5 + u * 0.15];
        envs.push({ m, mats: [fm, bm], t0: 0.15 + i * 0.16, rest, rr: [-0.35 + rnd() * 0.3, (rnd() - 0.5) * 0.5, (rnd() - 0.5) * 1.3], x0: rest[0] + (rnd() - 0.5) * 0.8, spin: (rnd() - 0.5) * 7, ang: (i / N) * PI * 2 });
      }
      pool = sprite(0x8a6cff, 3.6, 0.0); pool.position.set(0, -1.6, -0.6); scene.add(pool);
      // the Wheel of Fortune
      wheel = new THREE.Group(); wheel.position.set(0, 0.18, -1.1); scene.add(wheel);
      const gm = () => { const m = new THREE.MeshStandardMaterial({ color: 0xffd27a, emissive: 0xffa030, emissiveIntensity: 0.9, metalness: 0.7, roughness: 0.3, transparent: true, opacity: 0 }); wheelMats.push(m); return m; };
      wheel.add(new THREE.Mesh(new THREE.TorusGeometry(1.38, 0.04, 12, 120), gm()));
      wheel.add(new THREE.Mesh(new THREE.TorusGeometry(1.2, 0.015, 8, 120), gm()));
      wheel.add(new THREE.Mesh(new THREE.TorusGeometry(0.22, 0.03, 10, 60), gm()));
      for (let i = 0; i < 8; i++) {
        const a = (i / 8) * PI * 2, sp = new THREE.Mesh(new THREE.CylinderGeometry(0.014, 0.014, 1.16, 6), gm());
        sp.position.set(Math.cos(a) * 0.8, Math.sin(a) * 0.8, 0); sp.rotation.z = a - PI / 2; wheel.add(sp);
        const b = new THREE.Mesh(new THREE.SphereGeometry(0.06, 16, 12), gm()); b.position.set(Math.cos(a + PI / 8) * 1.38, Math.sin(a + PI / 8) * 1.38, 0); wheel.add(b);
      }
      const wg = sprite(0xffc060, 4.4, 0); wg.position.z = -0.2; wheel.add(wg); wheel.userData.glow = wg;
      card = makeCard("wheel");
      burst(T.card + 0.1, [HERO.x, HERO.y, HERO.z]);
    },
    camera(t) { const w = WARM(t); return { pos: [Math.sin(t * 0.3) * 0.06, lerp(0.15, 0.05, w), lerp(lerp(6.8, 6.1, ss(0, T.pull, t)), 6.2, w)], look: [0, lerp(-0.35, 0, w), 0] }; },
    update(t) {
      const w = WARM(t), S = T.pull + 0.1;
      envs.forEach((e, i) => {
        const k = clamp((t - e.t0) / 0.85), kk = k * k;
        let x = lerp(e.x0, e.rest[0], k), y = lerp(1.25, e.rest[1], kk), z = e.rest[2];
        let rx = e.rr[0] + (1 - k) * 1.2, ry = e.rr[1], rz = e.rr[2] + (1 - k) * e.spin;
        // the answer: the pile lifts and swirls into a turning ring
        const s = eo(ss(S + i * 0.012, S + 1.2 + i * 0.012, t));
        if (s > 0) {
          const a = e.ang + t * 0.8, R = 1.38;
          const tx = Math.cos(a) * R, ty = 0.18 + Math.sin(a) * R, tz = -1.1;
          x = lerp(x, tx, s); y = lerp(y, ty, s); z = lerp(z, tz, s); rx = lerp(rx, 0, s); ry = lerp(ry, 0, s); rz = lerp(rz, a + PI / 2, s);
        }
        const o = clamp((t - e.t0) / 0.15) * (1 - ss(T.card - 0.1, T.card + 0.7, t));
        e.m.visible = o > 0.01; e.mats.forEach((m) => { m.opacity = o; });
        e.m.position.set(x, y, z); e.m.rotation.set(rx, ry, rz); e.m.scale.setScalar(1 - 0.35 * s);
      });
      pool.material.opacity = 0.18 * ss(0, 4, t) * (1 - w);
      const wk = ss(T.pull + 0.8, T.card + 0.5, t) * (1 - ENDK(t));
      wheelMats.forEach((m) => { m.opacity = wk; }); wheel.visible = wk > 0.01;
      wheel.rotation.z = -t * 0.45; wheel.scale.setScalar(0.85 + 0.15 * eo(wk)); wheel.userData.glow.material.opacity = 0.3 * wk;
      setCard(card, heroPose(t)); dimmer.material.opacity = heroDim(t) * 0.8;
    },
  };
};

// ---------- house: a house of cards (branded backs) builds, collapses on "rent going up"; then rebuilds and glows ----------
EP.house = () => {
  const SC = 0.55, ch = 1.08 * SC, th = 0.3, A = Math.cos(th) * ch, cards = [];
  let house, card, glow, win;
  return {
    names: ["emperor"],
    build() {
      house = new THREE.Group(); scene.add(house);
      const edge = new THREE.MeshBasicMaterial({ color: 0xb08a40 });
      const back = new THREE.MeshBasicMaterial({ map: backTexture, color: 0xa29ab4 });
      const homes = [], y0 = -1.38, gap = 0.012;
      const aframe = (cx, base) => {
        homes.push({ x: cx - Math.sin(th) * ch / 2, y: base + A / 2, z: 0, rx: 0, ry: 0, rz: -th });
        homes.push({ x: cx + Math.sin(th) * ch / 2, y: base + A / 2, z: 0, rx: 0, ry: 0, rz: th });
      };
      const flat = (cx, y) => homes.push({ x: cx, y: y + 0.006, z: 0, rx: PI / 2, ry: 0, rz: PI / 2 });
      const l1 = y0 + A + gap, l2 = l1 + A + gap;
      [-0.46, 0, 0.46].forEach((x) => aframe(x, y0)); [-0.23, 0.23].forEach((x) => flat(x, y0 + A));
      [-0.23, 0.23].forEach((x) => aframe(x, l1)); flat(0, l1 + A);
      aframe(0, l2);
      homes.forEach((h, j) => {
        const e2 = edge.clone(), b2 = back.clone(); e2.transparent = b2.transparent = true;
        const m = new THREE.Mesh(cardGeo, [e2, e2, e2, e2, b2, b2]); m.scale.setScalar(SC); house.add(m);
        const vx = (rnd() - 0.5) * 1.8, land = { x: h.x + vx, y: -1.7 + 0.01 * j, z: h.z + (rnd() - 0.2) * 0.9, rx: -PI / 2 + (rnd() - 0.5) * 0.3, ry: (rnd() - 0.5) * 1.2, rz: (rnd() - 0.5) * 2 };
        cards.push({ m, home: h, land, b: 0.3 + j * 0.13 });
      });
      win = sprite(0xffb860, 1.1, 0); win.position.set(0, y0 + 0.25, 0.05); house.add(win);
      glow = sprite(0xffc070, 3.4, 0); glow.position.set(0, y0 + 0.9, -0.2); house.add(glow);
      card = makeCard("emperor");
      burst(T.card + 0.1, [HERO.x, HERO.y, HERO.z]);
    },
    camera(t) { const w = WARM(t); return { pos: [Math.sin(t * 0.35) * 0.25 * (1 - w), lerp(0.1, 0, w), lerp(lerp(6.4, 5.9, ss(0, T.pull, t)), 6.2, w)], look: [0, lerp(-0.4, 0, w), 0] }; },
    update(t) {
      const w = WARM(t), C = T.c1 + 0.25, R = T.pull + 0.35, n = cards.length;
      cards.forEach((c, j) => {
        let p = { ...c.home };
        const bin = eo(clamp((t - c.b) / 0.35));
        p.y += (1 - bin) * 0.9; p.rz += (1 - bin) * 0.4;
        const kc = clamp((t - C - (n - 1 - j) * 0.035) / 0.8);
        if (kc > 0) { p = mix(p, c.land, kc * kc); p.rz += Math.sin(kc * PI) * 1.4; }
        const kr = eo(ss(R + j * 0.07, R + j * 0.07 + 0.75, t));
        if (kr > 0) { p = mix(p, c.home, kr); p.y += Math.sin(kr * PI) * 0.35; }
        c.m.visible = bin > 0.01; c.m.position.set(p.x, p.y, p.z); c.m.rotation.set(p.rx, p.ry, p.rz);
        c.m.material[0].opacity = c.m.material[4].opacity = bin * (1 - 0.6 * ss(T.card - 0.3, T.card + 0.8, t));
      });
      const lit = ss(R + n * 0.07, R + n * 0.07 + 0.6, t);
      win.material.opacity = 0.9 * lit * (0.85 + 0.15 * Math.sin(t * 3)); glow.material.opacity = 0.35 * lit;
      const back = ss(T.card - 0.3, T.card + 0.8, t);
      house.position.set(0, lerp(0.02, 0.55, back), lerp(-0.3, -1.9, back)); house.scale.setScalar(lerp(1.15, 1.0, back));
      house.rotation.y = Math.sin(t * 0.3) * 0.12;
      setCard(card, heroPose(t)); dimmer.material.opacity = heroDim(t) * 0.8;
    },
  };
};

// ---------- marry: two rings circle and never meet, "when?" all around; then they link on a red thread ----------
EP.marry = () => {
  let ringA, ringB, gem, threadA, threadB, threadMat, card, grp; const bubs = [];
  const C = new THREE.Vector3(0, -0.05, -0.2), L = new THREE.Vector3(0, -0.5, 0.25);
  return {
    names: ["lovers"],
    build() {
      grp = new THREE.Group(); scene.add(grp);
      ringA = new THREE.Mesh(new THREE.TorusGeometry(0.3, 0.05, 32, 100), goldMat); grp.add(ringA);
      ringB = new THREE.Mesh(new THREE.TorusGeometry(0.27, 0.045, 32, 100), std(0xf2b49c, { metalness: 0.9, roughness: 0.22 })); grp.add(ringB);
      gem = new THREE.Mesh(new THREE.OctahedronGeometry(0.075), new THREE.MeshPhysicalMaterial({ color: 0xffffff, metalness: 0, roughness: 0.02, clearcoat: 1, emissive: 0xb8a0ff, emissiveIntensity: 0.25 }));
      gem.position.y = 0.35; ringA.add(gem);
      threadMat = new THREE.MeshStandardMaterial({ color: 0xc8102e, emissive: 0xff3050, emissiveIntensity: 0.4, roughness: 0.5 });
      [["When is yours?", -0.8, 0.75], ["Shaadi kab?", 0.82, 0.55], ["Any rishta?", -0.88, -0.55], ["You're next!", 0.86, -0.75], ["Settle down na!", -0.7, 0.1]]
        .forEach(([txt, x, y], i) => { const b = bubble(txt, 0.21); b.position.set(x, y, 0.4); bubs.push({ b, a: 0.5 + i * 0.75 }); });
      card = makeCard("lovers");
      burst(T.card - 0.6, [0, -0.5, 0.3], 0xff8fb0, 34, 0.9);
      burst(T.card + 0.1, [HERO.x, HERO.y, HERO.z]);
    },
    update(t) {
      const w = WARM(t), j = eo(ss(T.pull + 0.3, T.card - 0.1, t));
      const phi = t * 0.9, off = new THREE.Vector3(Math.cos(phi) * 0.85, Math.sin(phi) * 0.32, Math.sin(phi) * 0.5);
      const cen = C.clone().lerp(L, j);
      const pA = cen.clone().add(off.clone().multiplyScalar(1 - j)).add(new THREE.Vector3(-0.13 * j, 0, 0));
      const pB = cen.clone().sub(off.clone().multiplyScalar(1 - j)).add(new THREE.Vector3(0.13 * j, 0, 0));
      ringA.position.copy(pA); ringB.position.copy(pB);
      ringA.rotation.set(0.3 + Math.sin(t) * 0.2 * (1 - j), t * 0.7 * (1 - j), 0);
      ringB.rotation.set(0.2, lerp(t * -0.8, PI / 2, j), 0.4 * (1 - j));
      // red thread: two loose ends that never meet -> one thread through both rings
      const mid = pA.clone().add(pB).multiplyScalar(0.5); mid.y -= lerp(0.55, 0.3, j);
      const gapV = pB.clone().sub(pA).normalize().multiplyScalar(0.16 * (1 - j));
      const mk = (a, b) => new THREE.TubeGeometry(new THREE.CatmullRomCurve3([a.clone().add(new THREE.Vector3(0, -0.28, 0)), a.clone().lerp(b, 0.5).add(new THREE.Vector3(0, -0.12, 0)), b]), 40, 0.009, 6);
      if (threadA) { threadA.geometry.dispose(); threadB.geometry.dispose(); }
      else { threadA = new THREE.Mesh(undefined, threadMat); threadB = new THREE.Mesh(undefined, threadMat); grp.add(threadA, threadB); }
      threadA.geometry = mk(pA, mid.clone().sub(gapV)); threadB.geometry = mk(pB, mid.clone().add(gapV));
      threadMat.emissiveIntensity = 0.4 + 1.4 * j;
      gem.rotation.y = t * 1.5;
      bubs.forEach(({ b, a }) => popBubble(b, t, a, T.pull - 0.1));
      const out = ss(T.card - 0.1, T.card + 0.6, t); grp.visible = out < 0.99;
      grp.position.copy(L).multiplyScalar(out); grp.scale.setScalar(1 - 0.999 * out);
      setCard(card, heroPose(t, { y: 0.62, s: 1.02 })); dimmer.material.opacity = heroDim(t) * 0.7;
    },
  };
};

// ---------- reunion: two little islands far apart over a dark sea; a bridge of light joins them as the sun rises ----------
EP.reunion = () => {
  let A, B, sea, seaGeo, bridge, bridgeGeo, sun, sunCore, card; const sb = [], bu = [];
  function island(scale) {
    const g = new THREE.Group();
    const rock = new THREE.Mesh(new THREE.ConeGeometry(0.62, 0.95, 7), std(0x352452, { roughness: 0.9, flatShading: true })); rock.rotation.x = PI; rock.position.y = -0.5; g.add(rock);
    g.add(new THREE.Mesh(new THREE.CylinderGeometry(0.64, 0.6, 0.08, 7), std(0x1f4d4c, { roughness: 0.9, flatShading: true })));
    const hs = new THREE.Mesh(new THREE.BoxGeometry(0.26, 0.2, 0.22), std(0xd8c8b0)); hs.position.set(0.05, 0.14, 0); g.add(hs);
    const roof = new THREE.Mesh(new THREE.ConeGeometry(0.22, 0.16, 4), std(0x7a3048)); roof.rotation.y = PI / 4; roof.position.set(0.05, 0.32, 0); g.add(roof);
    const winM = new THREE.MeshBasicMaterial({ color: 0xffc070 }); const wn = new THREE.Mesh(new THREE.PlaneGeometry(0.07, 0.07), winM); wn.position.set(0.05, 0.14, 0.111); g.add(wn);
    const wg = sprite(0xffb050, 0.6, 0.8); wg.position.set(0.05, 0.14, 0.15); g.add(wg);
    for (const [x, z, s] of [[-0.35, 0.1, 1], [-0.22, -0.25, 0.8], [0.4, -0.2, 0.7]]) { const tr = new THREE.Mesh(new THREE.ConeGeometry(0.08 * s, 0.28 * s, 6), std(0x2f6a4a)); tr.position.set(x, 0.18 * s, z); g.add(tr); }
    g.scale.setScalar(scale); scene.add(g);
    return { g, winM, wg };
  }
  return {
    names: ["sun"],
    build() {
      A = island(1); A.g.position.set(-1.05, -0.62, 0.2); A.g.rotation.y = 0.35;
      B = island(1); B.g.position.set(1.55, 0.3, -5.6); B.g.rotation.y = -0.4;
      // shimmering sea of points
      const P = [];
      for (let i = 0; i < 90; i++) for (let j = 0; j < 46; j++) { const x = -9 + i * 0.2 + (rnd() - 0.5) * 0.1, z = 2 - j * 0.3; P.push(x, -1.5, z); sb.push(rnd() * 6.28); }
      seaGeo = new THREE.BufferGeometry(); seaGeo.setAttribute("position", new THREE.Float32BufferAttribute(P, 3)); seaGeo.setAttribute("color", new THREE.Float32BufferAttribute(new Float32Array(P.length), 3));
      sea = new THREE.Points(seaGeo, new THREE.PointsMaterial({ map: dotTex, size: 0.06, vertexColors: true, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending })); scene.add(sea);
      // bridge of light: grows from both windows and meets in the middle
      const curve = new THREE.CatmullRomCurve3([new THREE.Vector3(-1.0, -0.48, 0.35), new THREE.Vector3(-0.2, 0.9, -1.6), new THREE.Vector3(1.0, 1.0, -4.0), new THREE.Vector3(1.6, 0.44, -5.45)]);
      const NB = 260, BP = [];
      for (let i = 0; i < NB; i++) { const u = i / (NB - 1), p = curve.getPoint(u); BP.push(p.x + (rnd() - 0.5) * 0.04, p.y + (rnd() - 0.5) * 0.04, p.z); bu.push([u, rnd() * 6.28]); }
      bridgeGeo = new THREE.BufferGeometry(); bridgeGeo.setAttribute("position", new THREE.Float32BufferAttribute(BP, 3)); bridgeGeo.setAttribute("color", new THREE.Float32BufferAttribute(new Float32Array(NB * 3), 3));
      bridge = new THREE.Points(bridgeGeo, new THREE.PointsMaterial({ map: dotTex, size: 0.11, vertexColors: true, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending })); scene.add(bridge);
      sun = sprite(0xff9a40, 9, 0); sunCore = sprite(0xffe0a0, 2.6, 0); scene.add(sun, sunCore);
      card = makeCard("sun");
      burst(T.card + 0.1, [HERO.x, HERO.y, HERO.z]);
    },
    camera(t) {
      const k = eo(ss(0.2, T.c3 + 0.6, t)), w = WARM(t);
      const a = { pos: [-0.95, -0.25, 3.0], look: [-1.0, -0.5, 0.2] }, b = { pos: [0.2, 0.15, 6.8], look: [0.15, -0.15, -1.2] }, c = { pos: [0, 0.05, 6.4], look: [0, 0, -0.5] };
      return { pos: lerp3(lerp3(a.pos, b.pos, k), c.pos, w), look: lerp3(lerp3(a.look, b.look, k), c.look, w) };
    },
    update(t) {
      const w = WARM(t);
      A.g.position.y = -0.62 + Math.sin(t * 0.8) * 0.03; B.g.position.y = 0.3 + Math.sin(t * 0.7 + 1) * 0.03;
      // "or just silence": the far window goes dark, and lights again with the answer
      const off = ss(T.c3, T.c3 + 0.5, t) * (1 - ss(T.pull + 0.4, T.pull + 1.2, t));
      B.wg.material.opacity = 0.8 * (1 - off); B.winM.color.setRGB(1 - off * 0.85, 0.75 * (1 - off * 0.85), 0.44 * (1 - off * 0.85));
      const c = seaGeo.attributes.color.array, warmSea = 0.4 * w;
      sb.forEach((ph, i) => { const k = 0.08 + 0.1 * (0.5 + 0.5 * Math.sin(t * 1.5 + ph)); c[i * 3] = k * (0.5 + warmSea * 2); c[i * 3 + 1] = k * (0.55 + warmSea); c[i * 3 + 2] = k * (1.2 - warmSea); });
      seaGeo.attributes.color.needsUpdate = true;
      const kb = ss(T.pull + 0.2, T.card + 0.2, t), bc = bridgeGeo.attributes.color.array;
      bu.forEach(([u, ph], i) => { const on = (u < kb / 2 ? 1 : 0) + (u > 1 - kb / 2 ? 1 : 0); const b = Math.min(1, on) * (0.7 + 0.3 * Math.sin(t * 6 + ph)); bc[i * 3] = b; bc[i * 3 + 1] = b * 0.78; bc[i * 3 + 2] = b * 0.42; });
      bridgeGeo.attributes.color.needsUpdate = true;
      sun.position.set(0.3, lerp(-3.2, 0.2, eo(w)), -14); sunCore.position.set(0.3, lerp(-3.2, 0.2, eo(w)), -13.8);
      sun.material.opacity = 0.75 * w; sunCore.material.opacity = 0.9 * w;
      setCard(card, heroPose(t)); dimmer.material.opacity = heroDim(t) * 0.7;
    },
  };
};

// ---------- pressure: "log kya kahenge" - questions crowd in around one small figure; a calm wave pushes them away ----------
EP.pressure = () => {
  const TXT = ["Marks?", "Salary kitni?", "Shaadi kab?", "Log kya kahenge?", "Government job?", "Settle down!", "Sharma ji's son...",
    "Package?", "Abroad kab?", "Doctor or engineer?", "Ghar kab?", "Beta, when?", "What will people say?", "Kya karoge?"];
  let fig, figMat, disc, wave, card; const bubs = [];
  return {
    names: ["strength"],
    build() {
      fig = new THREE.Group(); scene.add(fig);
      figMat = new THREE.MeshStandardMaterial({ color: 0x3a2a6a, roughness: 0.55, metalness: 0.1, emissive: 0xffa030, emissiveIntensity: 0 });
      const body = new THREE.Mesh(new THREE.CapsuleGeometry(0.15, 0.4, 8, 20), figMat); body.position.y = 0.36; fig.add(body);
      const head = new THREE.Mesh(new THREE.SphereGeometry(0.135, 32, 20), figMat); head.position.y = 0.82; fig.add(head);
      disc = new THREE.Mesh(new THREE.CylinderGeometry(0.5, 0.5, 0.025, 48), new THREE.MeshBasicMaterial({ color: 0x6a4ab0, transparent: true, opacity: 0.6 })); fig.add(disc);
      const halo = sprite(0xffb050, 2.6, 0); halo.position.set(0, 0.5, -0.1); fig.add(halo); fig.userData.halo = halo;
      TXT.forEach((txt, i) => { const b = bubble(txt, 0.2); bubs.push({ b, a: 0.25 + i * 0.5, th: (i / TXT.length) * PI * 2 * 3.7, sp: (0.22 + 0.12 * (i % 3)) * (i % 2 ? 1 : -1), yo: ((i * 0.37) % 1 - 0.5) * 1.6, r0: 1.05 + rnd() * 0.2 }); });
      wave = new THREE.Mesh(new THREE.RingGeometry(0.9, 1.0, 96), new THREE.MeshBasicMaterial({ color: 0xffc860, transparent: true, opacity: 0, depthWrite: false, blending: THREE.AdditiveBlending, side: THREE.DoubleSide })); scene.add(wave);
      card = makeCard("strength");
      burst(T.pull + 0.25, [0, -0.3, 0.2], 0xffd27a, 40, 1.4);
      burst(T.card + 0.1, [HERO.x, HERO.y, HERO.z]);
    },
    camera(t) { const w = WARM(t); return { pos: [Math.sin(t * 0.3) * 0.05, 0.05, lerp(lerp(6.6, 5.8, ss(0, T.pull, t)), 6.2, w)], look: [0, lerp(-0.15, 0, w), 0] }; },
    update(t) {
      const w = WARM(t), P = T.pull + 0.25, crowd = ss(0, T.pull, t), push = ss(P, P + 0.9, t);
      bubs.forEach((o) => {
        const r = lerp(o.r0, 0.72, crowd) * (1 + 4 * push), th = o.th + t * o.sp;
        o.b.position.set(Math.sin(th) * r * 0.78, -0.2 + o.yo * lerp(1, 0.7, crowd), 0.1 + Math.cos(th) * r * 0.55);
        popBubble(o.b, t, o.a, P + 0.35);
      });
      const hunch = crowd * (1 - push);
      const back = ss(T.card - 0.3, T.card + 0.8, t);
      fig.position.set(0, lerp(-0.95, -0.55, back), lerp(0.1, -2.0, back)); fig.scale.setScalar(1 - 0.12 * hunch); fig.rotation.x = 0.18 * hunch;
      figMat.emissiveIntensity = 0.9 * w; figMat.color.setRGB(lerp(0.23, 0.5, w), lerp(0.16, 0.35, w), lerp(0.42, 0.3, w));
      disc.material.color.setRGB(lerp(0.42, 1, w), lerp(0.29, 0.75, w), lerp(0.69, 0.35, w)); fig.userData.halo.material.opacity = 0.45 * w;
      const kw = clamp((t - P) / 1.1); wave.visible = kw > 0 && kw < 1; wave.position.set(0, -0.45, 0.2); wave.scale.setScalar(0.2 + kw * 4.5); wave.material.opacity = 0.8 * (1 - kw);
      setCard(card, heroPose(t)); dimmer.material.opacity = heroDim(t) * 0.8;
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
  await Promise.all([document.fonts.load('800 120px "Cinzel"'), document.fonts.load('italic 600 54px "Playfair"'), document.fonts.load('700 24px "Inter"'), document.fonts.load('600 28px "Inter"'), document.fonts.ready]);
  backTexture = makeBackTex(await loadImg("assets/img/logo.png").catch(() => null));
  await loadFronts(E.names);
  E.build();
  built = true;
  renderAt(window.__hfThreeTime || 0);
}
window.__hf = window.__hf || {};
window.__hf.buildReady = window.__hf.buildReady || {};
window.__hf.buildReady["ely-y27-3d"] = build();
window.addEventListener("hf-seek", (e) => { if (built) renderAt(e.detail.time); });
window.__elyRender = (t) => renderAt(t);
