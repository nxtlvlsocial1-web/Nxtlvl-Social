// Ely Tarot Christmas x6: the 3D layer (three.js), a pure function of HyperFrames time.
// window.__CFG (written by build/make.py) names the episode and its cue times (from the voiceover's word timings).
// Shared: night-violet sky, snow, bokeh, the tarot card rig (RWS cut-outs, Ely card back), sparkle bursts, the end pose.
// Episodes: ep1 three gifts, ep2 snow globe, ep3 advent door 24, ep4 sealed letter, ep5 wreath "pause on a card", ep6 candle.
import * as THREE from "three";
import { EffectComposer } from "three/addons/postprocessing/EffectComposer.js";
import { RenderPass } from "three/addons/postprocessing/RenderPass.js";
import { UnrealBloomPass } from "three/addons/postprocessing/UnrealBloomPass.js";
import { OutputPass } from "three/addons/postprocessing/OutputPass.js";
import { RoundedBoxGeometry } from "three/addons/geometries/RoundedBoxGeometry.js";
import { RoomEnvironment } from "three/addons/environments/RoomEnvironment.js";

const CFG = window.__CFG;
const { W, H, T, ep } = CFG;

let seed = 1225;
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
const composer = new EffectComposer(renderer);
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
function makeBackTex() {
  return canvasTex(512, 864, (x, w, h) => {
    const g = x.createLinearGradient(0, 0, w, h); g.addColorStop(0, "#2c0f5c"); g.addColorStop(0.55, "#1a0840"); g.addColorStop(1, "#13072e");
    x.fillStyle = g; x.fillRect(0, 0, w, h);
    x.strokeStyle = GOLD(x, 0, h); x.fillStyle = GOLD(x, 0, h);
    x.lineWidth = 9; x.strokeRect(16, 16, w - 32, h - 32); x.lineWidth = 3; x.strokeRect(34, 34, w - 68, h - 68);
    const cx = w / 2, cy = h / 2 - 16; x.lineWidth = 4;
    for (const r of [185, 160, 96]) { x.beginPath(); x.arc(cx, cy, r, 0, PI * 2); x.stroke(); }
    for (let i = 0; i < 12; i++) { const a = (i / 12) * PI * 2; x.beginPath(); x.moveTo(cx + Math.cos(a) * 96, cy + Math.sin(a) * 96); x.lineTo(cx + Math.cos(a) * 160, cy + Math.sin(a) * 160); x.stroke(); }
    starPath(x, cx, cy, 72, 29, 8); x.fill();
    for (const s of [-1, 1]) { x.beginPath(); x.arc(cx + s * 128, cy - 265, 27, 0, PI * 2); x.fill(); x.globalCompositeOperation = "destination-out"; x.beginPath(); x.arc(cx + s * 128 + s * 11, cy - 269, 24, 0, PI * 2); x.fill(); x.globalCompositeOperation = "source-over"; }
    x.textAlign = "center"; x.textBaseline = "middle"; x.font = '700 40px "Cinzel"'; x.fillText("ELY TAROT", cx, h - 118);
  });
}
const frontTex = (img) => canvasTex(512, 864, (x, w, h) => { x.fillStyle = GOLD(x, 0, h); x.fillRect(0, 0, w, h); x.drawImage(img, 9, 9, w - 18, h - 18); });
const loadImg = (src) => new Promise((res, rej) => { const im = new Image(); im.onload = () => res(im); im.onerror = rej; im.src = src; });
const FILES = { magician: "01-magician", empress: "03-empress", lovers: "06-lovers", strength: "08-strength", wheel: "10-wheel-of-fortune", star: "17-star", moon: "18-moon", sun: "19-sun", world: "21-world" };
const FRONT = {};
async function loadFronts(names) { await Promise.all(names.map(async (n) => { FRONT[n] = frontTex(await loadImg(`assets/cards/${FILES[n]}.png`)); })); }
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
const EP = {};

// ---------- ep1: three gifts ----------
EP.ep1 = () => {
  const COL = [0xa8163a, 0x0f6a44, 0x5a26a8];
  const names = ["sun", "empress", "magician"];
  const gifts = [], cards = [];
  const X = [-0.82, 0, 0.82];
  const giftTex = (hex) => canvasTex(256, 256, (x, w, h) => {
    x.fillStyle = "#" + hex.toString(16).padStart(6, "0"); x.fillRect(0, 0, w, h);
    x.fillStyle = "rgba(255,214,130,.55)";
    for (let i = 0; i < 5; i++) for (let j = 0; j < 5; j++) { starPath(x, 26 + i * 52 + (j % 2) * 26, 26 + j * 52, 9, 4, 5); x.fill(); }
  });
  function makeGift(col) {
    const g = new THREE.Group(), map = giftTex(col);
    const paper = std(0xffffff, { map, roughness: 0.5 });
    const body = new THREE.Mesh(new THREE.BoxGeometry(0.56, 0.46, 0.56), paper); g.add(body);
    for (const r of [[0.09, 0.465, 0.565], [0.565, 0.465, 0.09]]) g.add(new THREE.Mesh(new THREE.BoxGeometry(...r), goldMat));
    const lid = new THREE.Group(); lid.position.y = 0.28; g.add(lid);
    lid.add(new THREE.Mesh(new THREE.BoxGeometry(0.6, 0.11, 0.6), paper));
    for (const r of [[0.095, 0.115, 0.605], [0.605, 0.115, 0.095]]) lid.add(new THREE.Mesh(new THREE.BoxGeometry(...r), goldMat));
    for (const s of [-1, 1]) { const b = new THREE.Mesh(new THREE.TorusGeometry(0.085, 0.024, 10, 28), goldMat); b.position.set(s * 0.08, 0.11, 0); b.rotation.set(0, s * 0.5, s * 0.6); lid.add(b); }
    const knot = new THREE.Mesh(new THREE.SphereGeometry(0.04, 16, 12), goldMat); knot.position.y = 0.08; lid.add(knot);
    const inner = sprite(0xffcf80, 1.2, 0); inner.position.y = 0.3; g.add(inner);
    scene.add(g);
    return { g, lid, inner };
  }
  return {
    names,
    build() {
      COL.forEach((c, i) => gifts.push(makeGift(c)));
      names.forEach((n) => cards.push(makeCard(n)));
      const at = (k) => [X[k], 0.3, 0.6];
      [T.n1, T.n2, T.n3].forEach((t, k) => burst(t + 0.05, [HERO.x, HERO.y, HERO.z]));
      [T.g1, T.g2, T.g3].forEach((t, k) => burst(t + 0.45, [X[k], -1.0, 0.2], 0xffe0a0, 18, 0.6));
    },
    update(t) {
      const G = [T.g1, T.g2, T.g3], N = [T.n1, T.n2, T.n3], P = [T.p1, T.p2, T.p3];
      const down = ss(G[0] - 0.4, G[0] + 0.1, t) * (1 - ss(T.tell - 0.3, T.tell + 0.4, t));
      const yBase = lerp(-0.45, -1.55, down) + ss(T.tell - 0.3, T.tell + 0.4, t) * -0.17;
      const endK = ss(T.end - 0.1, T.end + 0.7, t);
      gifts.forEach((gf, k) => {
        const pulse = Math.exp(-Math.pow((t - P[k] - 0.12) / 0.16, 2));
        const shake = t > G[k] - 0.1 && t < G[k] + 0.4 ? Math.sin((t - G[k]) * 60) * 0.09 * (1 - (t - G[k] + 0.1) / 0.5) : 0;
        gf.g.position.set(X[k], yBase + Math.sin(t * 1.6 + k * 2) * 0.03 + pulse * 0.12, 0);
        gf.g.rotation.set(0.18, 0.55 + Math.sin(t * 0.5 + k) * 0.08, shake);
        gf.g.scale.setScalar((0.95 + pulse * 0.15) * (1 - endK * 0.999));
        const op = ss(G[k] + 0.3, G[k] + 0.9, t);
        gf.lid.position.set(op * 0.25 * (k - 1 || 0.6), 0.28 + op * 1.2, op * 0.3);
        gf.lid.rotation.set(op * 1.2, 0, op * (k === 0 ? 1.6 : -1.6));
        gf.lid.visible = op < 0.98;
        gf.inner.material.opacity = 0.9 * ss(G[k] + 0.3, G[k] + 0.6, t) * (0.8 + 0.2 * Math.sin(t * 5 + k));
      });
      cards.forEach((c, k) => {
        const g0 = G[k], n0 = N[k];
        const nextG = k < 2 ? G[k + 1] : T.tell;
        const box = { x: X[k], y: yBase + 0.1, z: 0.05, ry: PI, s: 0.55, a: 0, glow: 0 };
        const rise = { x: X[k], y: yBase + 0.95, z: 0.4, ry: PI + 0.3, rz: 0.1, s: 0.8, a: 1, glow: 0.4 };
        const hero = add(HERO, float(t));
        const slot = { x: X[k], y: yBase + 0.15, z: 0.05, ry: 0, s: 0.3, a: 0, glow: 0 };
        const row = { x: X[k] * 0.98, y: 0.45, z: 0.6, ry: 0, s: 0.92, a: 1, glow: 0.6 };
        const endp = { x: X[k] * 0.72, y: -0.15, z: 0.6, ry: 0, s: 0.66, a: 1, glow: 0.6 };
        let p;
        if (t < g0 + 0.35) p = box;
        else if (t < g0 + 0.9) p = mix(box, rise, eo((t - g0 - 0.35) / 0.55));
        else if (t < nextG - 0.25) { const k1 = ss(g0 + 0.9, n0 + 0.35, t); p = mix(rise, hero, k1); p.ry = lerp(PI + 0.3, 0, eob((t - n0 + 0.05) / 0.55)); }
        else if (t < T.tell - 0.2) p = mix(hero, slot, eo((t - nextG + 0.25) / 0.5));
        else p = mix(k < 2 ? slot : hero, row, eo((t - T.tell + 0.2) / 0.6));
        if (t > T.end - 0.1) p = mix(p, endp, eo((t - T.end + 0.1) / 0.8));
        setCard(c, p);
      });
      dimmer.material.opacity = 0.55 * endK;
    },
  };
};

// ---------- ep2: snow globe ----------
EP.ep2 = () => {
  const globe = new THREE.Group(); const R = 1.0;
  let card, inSnow, inGeo; const IN = 420, in0 = [];
  const orbs = [sprite(0xffd27a, 0.5, 0), sprite(0xff8ac8, 0.5, 0)];
  return {
    names: ["lovers"],
    build() {
      scene.add(globe);
      const glass = new THREE.ShaderMaterial({
        transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, uniforms: { uA: { value: 1 } },
        vertexShader: `varying vec3 vN; varying vec3 vV; void main(){ vec4 mv = modelViewMatrix * vec4(position,1.0); vN = normalize(normalMatrix * normal); vV = normalize(-mv.xyz); gl_Position = projectionMatrix * mv; }`,
        fragmentShader: `uniform float uA; varying vec3 vN; varying vec3 vV; void main(){ float f = pow(1.0 - abs(dot(vN, vV)), 2.4);
          vec3 c = mix(vec3(0.55,0.45,0.95), vec3(1.0,0.95,0.9), f) * (f * 0.75 + 0.02); gl_FragColor = vec4(c * uA, 1.0); }`,
      });
      globe.add(new THREE.Mesh(new THREE.SphereGeometry(R, 64, 48), glass));
      const hl = sprite(0xffffff, 0.5, 0.55); hl.scale.set(0.28, 0.5, 1); hl.position.set(-0.52, 0.5, 0.75); hl.material.rotation = 0.6; globe.add(hl);
      // base
      const base = new THREE.Mesh(new THREE.CylinderGeometry(0.82, 0.98, 0.42, 64), std(0x3a1a52, { roughness: 0.35, metalness: 0.3 }));
      base.position.y = -R * 0.86 - 0.12; globe.add(base);
      for (const [y, r] of [[-R * 0.86 + 0.08, 0.83], [-R * 0.86 - 0.32, 0.99]]) { const ring = new THREE.Mesh(new THREE.TorusGeometry(r, 0.03, 12, 80), goldMat); ring.rotation.x = PI / 2; ring.position.y = y; globe.add(ring); }
      // snowy ground inside + tiny tree of lights
      const ground = new THREE.Mesh(new THREE.SphereGeometry(0.84, 48, 16, 0, PI * 2, 0, PI / 2), std(0x8a80b4, { roughness: 1.0, envMapIntensity: 0.3 }));
      ground.scale.y = 0.22; ground.position.y = -0.5; globe.add(ground);
      const tree = new THREE.Group(); tree.position.set(0.48, -0.42, -0.18); globe.add(tree);
      tree.add(new THREE.Mesh(new THREE.ConeGeometry(0.17, 0.5, 18), std(0x0d4a32, { roughness: 0.7 })));
      for (let i = 0; i < 16; i++) { const k = i / 16, a = i * 2.4, r = 0.17 * (1 - k) + 0.01; const s = sprite(i % 2 ? 0xffd27a : 0xff9ad0, 0.09, 0.9); s.position.set(Math.cos(a) * r, -0.25 + k * 0.5, Math.sin(a) * r); tree.add(s); }
      const topStar = sprite(0xfff0c0, 0.22, 1); topStar.position.y = 0.27; tree.add(topStar);
      card = makeCard("lovers", scene);
      // swirling snow inside
      for (let i = 0; i < IN; i++) { const r = Math.sqrt(rnd()) * 0.8; in0.push([r, rnd() * 6.28, -0.4 + rnd() * 1.2, 0.8 + rnd() * 1.4, Math.sqrt(rnd()) * 0.78, rnd() * 6.28, rnd() * 0.9]); }
      inGeo = new THREE.BufferGeometry(); inGeo.setAttribute("position", new THREE.Float32BufferAttribute(new Float32Array(IN * 3), 3));
      inSnow = new THREE.Points(inGeo, new THREE.PointsMaterial({ map: dotTex, color: 0xffffff, size: 0.05, transparent: true, opacity: 0.95, depthWrite: false, blending: THREE.AdditiveBlending }));
      globe.add(inSnow);
      orbs.forEach((o) => scene.add(o));
      burst(T.lovers + 0.15, [HERO.x, HERO.y, HERO.z]);
      burst(T.send + 0.6, [HERO.x, HERO.y, 0.8], 0xffb0d8, 30, 1.2);
    },
    update(t) {
      const lift = ss(T.lovers - 0.3, T.lovers + 0.8, t), endK = ss(T.end - 0.1, T.end + 0.7, t);
      const wob = Math.exp(-t * 1.1) * Math.sin(t * 9) * 0.12;
      globe.position.set(0, lerp(-0.05, -1.55, lift) + Math.sin(t * 1.2) * 0.02, lerp(0, -0.6, lift));
      globe.rotation.set(0.12, Math.sin(t * 0.3) * 0.2, wob);
      globe.scale.setScalar(lerp(1, 0.85, lift) * (1 - endK * 0.999));
      // inner snow: swirl, then settle onto the ground from "watch the snow settle"
      const p = inGeo.attributes.position.array, spin = 1 - ss(T.settle, T.settle + 2.2, t) * 0.92;
      in0.forEach(([r, a, y, w, gr, ga, d], i) => {
        const settle = ss(T.settle + d * 1.2, T.settle + 0.8 + d * 1.8, t);
        const ang = a + w * t * (0.4 + spin);
        const sx = Math.cos(ang) * r, sz = Math.sin(ang) * r, sy = y + Math.sin(t * 2 + a) * 0.15 * spin;
        const gx = Math.cos(ga) * gr, gz = Math.sin(ga) * gr, gy = -0.5 + 0.18 * Math.sqrt(Math.max(0, 1 - (gr / 0.84) ** 2)) + 0.01;
        p[i * 3] = lerp(sx, gx, settle); p[i * 3 + 1] = lerp(sy, gy, settle); p[i * 3 + 2] = lerp(sz, gz, settle);
      });
      inGeo.attributes.position.needsUpdate = true;
      // the card: stands inside the globe (back out), rises, turns face up
      const inside = { x: -0.12, y: globe.position.y + 0.12 * (1 - lift), z: globe.position.z + 0.05, ry: PI - 0.25, s: 0.62 * globe.scale.x, a: 1, glow: 0.2 };
      const hero = add(HERO, float(t));
      let cp = mix(inside, hero, eo((t - T.lovers + 0.3) / 1.0));
      if (t > T.lovers - 0.3) cp.ry = lerp(PI - 0.25, 0, eob((t - T.lovers) / 0.7));
      cp.glow = lerp(0.2, 1, lift) + 0.3 * ss(T.send, T.send + 0.6, t) * (1 - ss(T.end, T.end + 0.6, t));
      if (t > T.end - 0.1) cp = mix(cp, ENDP, eo((t - T.end + 0.1) / 0.8));
      setCard(card, cp);
      // two lights orbit the card ("the door between you") and meet on "send"
      const oa = ss(T.door - 0.2, T.door + 0.6, t) * (1 - ss(T.end - 0.2, T.end + 0.2, t));
      const meet = ss(T.maybe, T.send + 0.6, t);
      orbs.forEach((o, i) => {
        const ang = t * 1.6 + i * PI, r = lerp(1.05, 0.0, meet);
        o.position.set(HERO.x + Math.cos(ang) * r, HERO.y + Math.sin(ang) * r * 0.55, HERO.z + 0.15 + Math.sin(ang) * 0.3);
        o.material.opacity = oa * (0.9 + 0.1 * Math.sin(t * 7 + i));
        o.scale.setScalar(0.45 + meet * 0.5);
      });
      dimmer.material.opacity = 0.5 * endK;
    },
  };
};

// ---------- ep3: advent calendar, door 24 ----------
EP.ep3 = () => {
  const wall = new THREE.Group(); const doors = []; let card, ringPts, ringGeo, halo24;
  const COLS = 4, ROWS = 6, DW = 0.6, DH = 0.52, GX = 0.1, GY = 0.1;
  const TW = COLS * DW + (COLS - 1) * GX, TH = ROWS * DH + (ROWS - 1) * GY;
  const ORDER = [7, 19, 3, 12, 22, 1, 15, 9, 5, 17, 24, 11, 13, 2, 20, 8, 18, 10, 4, 23, 6, 14, 21, 16];
  const D24 = ORDER.indexOf(24), d24x = -TW / 2 + (D24 % COLS) * (DW + GX) + DW / 2, d24y = TH / 2 - Math.floor(D24 / COLS) * (DH + GY) - DH / 2;
  const PAL = ["#8e1534", "#0f5a3c", "#4b2290", "#7a1f6b", "#1d3f8a"];
  const doorTex = (n) => canvasTex(300, 260, (x, w, h) => {
    const special = n === 24;
    x.fillStyle = special ? "#9c1530" : PAL[n % PAL.length]; x.fillRect(0, 0, w, h);
    x.fillStyle = special ? "rgba(255,214,130,.35)" : "rgba(255,255,255,.09)";
    for (let i = 0; i < 9; i++) { starPath(x, 30 + (i * 97) % 260, 30 + (i * 61) % 210, 12, 5, 6); x.fill(); }
    x.strokeStyle = GOLD(x, 0, h); x.lineWidth = 10; x.strokeRect(6, 6, w - 12, h - 12);
    x.textAlign = "center"; x.textBaseline = "middle"; x.font = `800 ${special ? 140 : 120}px "Cinzel"`;
    x.fillStyle = GOLD(x, 60, 200); x.fillText(String(n), w / 2, h / 2 + 8);
    x.fillStyle = "#c98a22"; x.beginPath(); x.arc(w - 40, h / 2, 9, 0, PI * 2); x.fill();
  });
  return {
    names: ["world"],
    build() {
      scene.add(wall);
      const wallTex = canvasTex(620, 860, (x, w, h) => {
        const g = x.createLinearGradient(0, 0, 0, h); g.addColorStop(0, "#2a0f55"); g.addColorStop(1, "#16073a"); x.fillStyle = g; x.fillRect(0, 0, w, h);
        x.fillStyle = "rgba(255,220,150,.08)"; for (let i = 0; i < 40; i++) { starPath(x, (i * 137) % w, (i * 89) % h, 10, 4, 6); x.fill(); }
        x.strokeStyle = GOLD(x, 0, h); x.lineWidth = 14; x.strokeRect(10, 10, w - 20, h - 20); x.lineWidth = 4; x.strokeRect(30, 30, w - 60, h - 60);
      });
      const panel = new THREE.Mesh(new THREE.BoxGeometry(TW + 0.5, TH + 0.6, 0.08), [std(0x24104a), std(0x24104a), std(0x24104a), std(0x24104a), std(0xb0b0b0, { map: wallTex, roughness: 0.8 }), std(0x24104a)]);
      panel.position.z = -0.08; wall.add(panel);
      ORDER.forEach((n, i) => {
        const x = -TW / 2 + (i % COLS) * (DW + GX) + DW / 2, y = TH / 2 - Math.floor(i / COLS) * (DH + GY) - DH / 2;
        const glow = new THREE.Mesh(new THREE.PlaneGeometry(DW * 0.92, DH * 0.9), new THREE.MeshBasicMaterial({ color: n === 24 ? 0xfff0c8 : 0x2a1236 }));
        glow.position.set(x, y, -0.035); wall.add(glow);
        if (n !== 24) { const sp = sprite([0xffc870, 0xff8ac8, 0xb48cff][n % 3], 0.32, 0.55); sp.position.set(x, y, -0.02); wall.add(sp); }
        else { const halo = sprite(0xffc870, 1.2, 0.3); halo.position.set(x, y, 0.06); wall.add(halo); halo24 = halo; }
        const pivot = new THREE.Group(); pivot.position.set(x - DW / 2, y, 0.0); wall.add(pivot);
        const m = new THREE.Mesh(new THREE.BoxGeometry(DW, DH, 0.03), [goldMat, goldMat, goldMat, goldMat, std(0xffffff, { map: doorTex(n), roughness: 0.55 }), std(0xf3e2c0)]);
        m.position.x = DW / 2; pivot.add(m);
        doors.push({ pivot, n, open: n === 24 ? 0 : -1.35 - rnd() * 0.5, glow });
      });
      card = makeCard("world");
      const N = 180, pts = [];
      for (let i = 0; i < N; i++) { const a = PI / 2 - (i / N) * PI * 2; pts.push(Math.cos(a) * 1.12, Math.sin(a) * 1.12, 0); }
      ringGeo = new THREE.BufferGeometry(); ringGeo.setAttribute("position", new THREE.Float32BufferAttribute(pts, 3)); ringGeo.setDrawRange(0, 0);
      ringPts = new THREE.Points(ringGeo, new THREE.PointsMaterial({ map: dotTex, color: 0xffd27a, size: 0.07, transparent: true, opacity: 1, depthWrite: false, blending: THREE.AdditiveBlending }));
      scene.add(ringPts);
      burst(T.world + 0.15, [HERO.x, HERO.y, HERO.z]);
      burst(T.counted + 0.3, [HERO.x, HERO.y, HERO.z], 0xffe0a0, 34, 1.4);
    },
    camera(t) {
      const push = ss(0.0, T.door24 + 0.2, t), back = ss(T.world - 0.2, T.world + 1.4, t);
      const near = [d24x, d24y, 2.6], far = [0, 0.45, 10.5], home = [0, 0, 6.2];
      const pA = far.map((v, i) => lerp(v, near[i], eo(push) * 0.9 + push * 0.1));
      const lA = [lerp(0, d24x, push), lerp(0.45, d24y, push), 0];
      return { pos: pA.map((v, i) => lerp(v, home[i], back)), look: lA.map((v, i) => lerp(v, [0, 0, 0][i], back)) };
    },
    update(t) {
      const open24 = eob((t - T.door24 - 0.35) / 0.7);
      doors.forEach((d) => { d.pivot.rotation.y = d.n === 24 ? -1.85 * open24 : d.open; });
      const d = doors.find((x) => x.n === 24);
      halo24.material.opacity = (0.25 + 0.12 * Math.sin(t * 5)) * (1 - ss(T.door24 + 0.3, T.door24 + 0.8, t));
      const endK = ss(T.end - 0.1, T.end + 0.7, t);
      wall.position.z = -0.6 * ss(T.world, T.world + 1.4, t);
      // card: hidden behind door 24, flies out, turns face up on "The World"
      const behind = { x: d24x, y: d24y, z: -0.05, ry: PI, s: 0.42, a: 0, glow: 0 };
      const out = { x: d24x * 0.7, y: d24y * 0.7 + 0.1, z: 0.45, ry: PI + 0.4, s: 0.55, a: 1, glow: 0.5 };
      const hero = add(HERO, float(t));
      let p;
      if (t < T.door24 + 0.6) p = behind;
      else if (t < T.world - 0.1) p = mix(behind, out, eo((t - T.door24 - 0.6) / 0.6));
      else { p = mix(out, hero, eo((t - T.world + 0.1) / 0.9)); p.ry = lerp(PI + 0.4, 0, eob((t - T.world) / 0.7)); }
      p.glow = (p.glow ?? 1) + 0.4 * ss(T.counted, T.counted + 0.5, t) * (1 - endK);
      if (t > T.end - 0.1) p = mix(p, ENDP, eo((t - T.end + 0.1) / 0.8));
      setCard(card, p);
      // a full circle of light draws round the card, closing on "it all counted"
      const draw = ss(T.circle - 0.1, T.counted + 0.4, t);
      ringGeo.setDrawRange(0, Math.floor(180 * draw));
      ringPts.position.set(card.g.position.x, card.g.position.y, card.g.position.z - 0.05);
      ringPts.rotation.z = -t * 0.15 + 0.0;
      ringPts.scale.setScalar(card.g.scale.x / 1.45 * (1 + 0.04 * Math.sin(t * 3)));
      ringPts.material.opacity = 1 - endK * 0.4;
      dimmer.material.opacity = 0.62 * ss(T.world - 0.2, T.world + 1.2, t) + 0.2 * endK;
    },
  };
};

// ---------- ep4: the sealed letter ----------
EP.ep4 = () => {
  const env = new THREE.Group(); let flapPivot, sealA, sealB, card, envBody;
  const EW = 1.8, EH = 1.2;
  return {
    names: ["strength"],
    build() {
      scene.add(env);
      const backTx = canvasTex(900, 600, (x, w, h) => {
        x.fillStyle = "#f6ead2"; x.fillRect(0, 0, w, h);
        for (let i = 0; i < 2500; i++) { x.fillStyle = `rgba(120,90,50,${(i % 7) * 0.006})`; x.fillRect((i * 7919) % w, (i * 104729) % h, 2, 2); }
        x.strokeStyle = "rgba(150,110,60,.35)"; x.lineWidth = 3;
        x.beginPath(); x.moveTo(0, h); x.lineTo(w * 0.5, h * 0.42); x.lineTo(w, h); x.stroke();
        x.beginPath(); x.moveTo(0, 0); x.lineTo(w * 0.44, h * 0.52); x.moveTo(w, 0); x.lineTo(w * 0.56, h * 0.52); x.stroke();
        x.strokeStyle = GOLD(x, 0, h); x.lineWidth = 8; x.strokeRect(10, 10, w - 20, h - 20);
        x.fillStyle = "#7a4a2a"; x.textAlign = "center"; x.font = 'italic 600 54px "Playfair"'; x.fillText("For you", w * 0.5, h * 0.86);
      });
      const ps = std(0x8a7c68, { roughness: 0.9, envMapIntensity: 0.4 });
      envBody = new THREE.Mesh(new THREE.BoxGeometry(EW, EH, 0.03), [ps, ps, ps, ps, std(0x9a8c78, { map: backTx, roughness: 0.9, envMapIntensity: 0.4 }), ps]);
      env.add(envBody);
      flapPivot = new THREE.Group(); flapPivot.position.set(0, EH / 2, 0.018); env.add(flapPivot);
      const sh = new THREE.Shape(); sh.moveTo(-EW / 2, 0); sh.lineTo(EW / 2, 0); sh.lineTo(0.1, -0.64); sh.quadraticCurveTo(0, -0.7, -0.1, -0.64); sh.closePath();
      const flap = new THREE.Mesh(new THREE.ShapeGeometry(sh), std(0x948670, { side: THREE.DoubleSide, roughness: 0.9, envMapIntensity: 0.4 }));
      flapPivot.add(flap);
      const edge = new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3([new THREE.Vector3(-EW / 2, 0, 0.002), new THREE.Vector3(-0.1, -0.64, 0.002), new THREE.Vector3(0, -0.68, 0.002), new THREE.Vector3(0.1, -0.64, 0.002), new THREE.Vector3(EW / 2, 0, 0.002)], false, "catmullrom", 0.02), 60, 0.006, 6), goldMat);
      flapPivot.add(edge);
      const sealTx = canvasTex(256, 256, (x, w, h) => {
        const g = x.createRadialGradient(110, 100, 10, 128, 128, 128); g.addColorStop(0, "#c8323f"); g.addColorStop(1, "#6e0f1f"); x.fillStyle = g; x.fillRect(0, 0, w, h);
        x.strokeStyle = "rgba(255,180,170,.45)"; x.lineWidth = 6; x.beginPath(); x.arc(128, 128, 92, 0, PI * 2); x.stroke();
        x.fillStyle = "rgba(255,200,180,.55)"; starPath(x, 128, 128, 62, 26, 8); x.fill();
      });
      const sealMats = [std(0x8e1b2a, { roughness: 0.35 }), std(0xffffff, { map: sealTx, roughness: 0.3 }), std(0x8e1b2a)];
      const half = (a0) => { const m = new THREE.Mesh(new THREE.CylinderGeometry(0.17, 0.18, 0.05, 40, 1, false, a0, PI), sealMats); m.rotation.x = PI / 2; m.position.set(0, -0.02, 0.05); env.add(m); return m; };
      sealA = half(0); sealB = half(PI);
      card = makeCard("strength", env);
      burst(T.strength + 0.15, [HERO.x, HERO.y, HERO.z]);
      burst(T.seal, [0, 0.0, 0.3], 0xff9a8a, 20, 0.7);
    },
    update(t) {
      const lift = ss(T.strength - 0.1, T.strength + 1.0, t), endK = ss(T.end - 0.1, T.end + 0.7, t);
      const arrive = eo(t / 1.0);
      env.position.set(0, lerp(-0.25, -1.75, lift) + Math.sin(t * 1.3) * 0.03 + (1 - arrive) * -0.6, lerp(0, -0.4, lift));
      env.rotation.set(-0.12 + (1 - arrive) * 0.5 + 0.35 * lift, Math.sin(t * 0.6) * 0.12, 0.04 * Math.sin(t * 0.8));
      env.scale.setScalar((1 - endK * 0.999) * lerp(1, 0.8, lift));
      // seal glows, cracks in two, the flap lifts, the card slides out
      const brk = ss(T.seal, T.seal + 0.5, t);
      const glowS = 1 + 0.08 * Math.sin(t * 6) * (1 - brk);
      sealA.scale.setScalar(glowS); sealB.scale.setScalar(glowS);
      sealA.position.set(brk * 0.9, -0.02 - brk * 0.5, 0.05 + brk * 0.4); sealA.rotation.set(PI / 2 + brk * 2, 0, -brk * 1.5);
      sealB.position.set(-brk * 0.9, -0.02 - brk * 0.45, 0.05 + brk * 0.4); sealB.rotation.set(PI / 2 - brk * 2, 0, brk * 1.5);
      sealA.visible = sealB.visible = brk < 0.99;
      flapPivot.rotation.x = -3.6 * eo((t - T.seal - 0.15) / 0.7);
      // card in local env coords until it leaves the envelope, then in world coords
      const inEnv = { x: 0, y: 0.0, z: -0.03, ry: PI, s: 0.95, a: 1, glow: 0 };
      const outEnv = { x: 0, y: 1.05, z: -0.03, ry: PI, s: 0.95, a: 1, glow: 0.3 };
      const slide = eo((t - T.seal - 0.55) / 0.6);
      if (t < T.strength - 0.05) { if (card.g.parent !== env) env.add(card.g); setCard(card, mix(inEnv, outEnv, slide)); }
      else {
        if (card.g.parent !== scene) scene.add(card.g);
        env.updateMatrixWorld();
        const v = new THREE.Vector3(0, 1.05, -0.03).applyMatrix4(env.matrixWorld);
        const from = { x: v.x, y: v.y, z: v.z, ry: PI, rx: env.rotation.x, s: 0.95 * env.scale.x, a: 1, glow: 0.3 };
        let p = mix(from, add(HERO, float(t)), eo((t - T.strength + 0.05) / 0.9));
        p.ry = lerp(PI, 0, eob((t - T.strength) / 0.7));
        p.glow = 1 + 0.3 * ss(T.braver, T.braver + 0.5, t) * (1 - endK);
        if (t > T.end - 0.1) p = mix(p, ENDP, eo((t - T.end + 0.1) / 0.8));
        setCard(card, p);
      }
      dimmer.material.opacity = 0.45 * endK;
    },
  };
};

// ---------- ep5: the wreath, pause on a card ----------
EP.ep5 = () => {
  const wreath = new THREE.Group(); const R = 1.18; let center; const row = []; const lights = [];
  const ORDER = ["star", "sun", "moon", "wheel"];
  return {
    names: ORDER,
    build() {
      scene.add(wreath); wreath.position.set(0, 0.05, -0.25);
      const needle = new THREE.ConeGeometry(0.03, 0.26, 5);
      const NN = 2400, im = new THREE.InstancedMesh(needle, std(0xffffff, { roughness: 0.85, envMapIntensity: 0.25 }), NN);
      const m4 = new THREE.Matrix4(), q = new THREE.Quaternion(), e = new THREE.Euler(), c = new THREE.Color();
      for (let i = 0; i < NN; i++) {
        const a = rnd() * PI * 2, rr = R + (rnd() - 0.5) * 0.34, z = (rnd() - 0.5) * 0.22;
        e.set(rnd() * PI, rnd() * PI, a + PI / 2 + (rnd() - 0.5) * 1.6); q.setFromEuler(e);
        m4.compose(new THREE.Vector3(Math.cos(a) * rr, Math.sin(a) * rr, z), q, new THREE.Vector3(1, 1, 1)); im.setMatrixAt(i, m4);
        c.setHSL(0.36 + rnd() * 0.06, 0.6, 0.045 + rnd() * 0.07); im.setColorAt(i, c);
      }
      wreath.add(im);
      for (let i = 0; i < 12; i++) {
        const a = (i / 12) * PI * 2 + 0.2, b = new THREE.Mesh(new THREE.SphereGeometry(0.075 + (i % 3) * 0.015, 24, 16), std([0xc4183c, 0xe0a845, 0x7a3ad0][i % 3], { metalness: 0.8, roughness: 0.18 }));
        b.position.set(Math.cos(a) * (R + 0.05 * ((i % 2) * 2 - 1)), Math.sin(a) * (R + 0.04), 0.14); wreath.add(b);
      }
      for (let i = 0; i < 48; i++) { const a = (i / 48) * PI * 2, s = sprite(i % 3 ? 0xffd27a : 0xffe8c0, 0.16, 0.9); s.position.set(Math.cos(a) * (R + Math.sin(i * 7.1) * 0.12), Math.sin(a) * (R + Math.sin(i * 7.1) * 0.12), 0.16); s.userData.ph = i * 1.7; wreath.add(s); lights.push(s); }
      const red = std(0xb3122f, { roughness: 0.4 });
      for (const s of [-1, 1]) { const loop = new THREE.Mesh(new THREE.TorusGeometry(0.15, 0.045, 12, 32), red); loop.position.set(s * 0.15, -R + 0.03, 0.2); loop.scale.set(1, 0.65, 0.6); loop.rotation.z = s * 0.35; wreath.add(loop);
        const tail = new THREE.Mesh(new THREE.BoxGeometry(0.09, 0.34, 0.02), red); tail.position.set(s * 0.1, -R - 0.2, 0.19); tail.rotation.z = s * 0.35; wreath.add(tail); }
      const knot = new THREE.Mesh(new THREE.SphereGeometry(0.07, 16, 12), red); knot.position.set(0, -R + 0.03, 0.24); wreath.add(knot);
      center = makeCard("star");
      ORDER.forEach((n) => row.push(makeCard(n)));
      ["star", "sun", "moon", "wheel"].forEach((n) => burst(T[n] + 0.3, [0, 0.05, 0.6], 0xffd27a, 18, 0.8));
    },
    update(t) {
      const endK = ss(T.end - 0.1, T.end + 0.7, t), cm = ss(T.comment - 0.2, T.comment + 0.5, t);
      wreath.rotation.set(0.1, Math.sin(t * 0.5) * 0.1, Math.sin(t * 0.4) * 0.05);
      wreath.scale.setScalar(0.78 * (1 - endK * 0.999));
      lights.forEach((s) => { s.material.opacity = 0.55 + 0.45 * Math.sin(t * 3 + s.userData.ph); });
      // before the reveals the face flickers through the four cards, faster and faster: pause on one
      const names = ["star", "sun", "moon", "wheel"];
      let idx;
      if (t < T.star - 0.25) {
        const tt = t < T.ready ? t : T.ready + (t - T.ready) * (0.42 / 0.11);
        idx = Math.floor(tt / 0.42) % 4;
        center.fm.map = FRONT[names[idx]];
        const ph = (tt / 0.42) % 1;
        setCard(center, { x: 0, y: 0.05, z: 0.35, ry: 0, s: 1.05 * (1 + 0.04 * Math.exp(-ph * 8)), a: 1, glow: 0.8 + 0.4 * Math.exp(-ph * 6) });
      } else {
        // one card at a time, a full turn on each name
        const cues = names.map((n) => T[n]);
        let k = 0; cues.forEach((c, i) => { if (t >= c - 0.25) k = i; });
        const turn = eo((t - cues[k] + 0.25) / 0.75);
        center.fm.map = FRONT[names[turn < 0.5 && k > 0 ? k - 1 : k]];
        const ry = (1 - turn) * PI * 2 * (k === 0 ? 0 : 1);
        const p = add({ x: 0, y: 0.05, z: 0.45, ry, s: lerp(1.05, 1.12, ss(T.star - 0.25, T.star + 0.5, t)), a: 1 - cm, glow: 1 }, float(t, 0.6));
        setCard(center, p);
      }
      // the comment row: all four, small, under their names
      row.forEach((c, i) => {
        const x = (i - 1.5) * 0.56, a = ss(T.comment - 0.2 + i * 0.08, T.comment + 0.3 + i * 0.08, t);
        let p = mix({ x: 0, y: 0.3, z: 0.5, ry: PI, s: 0.6, a: 0, glow: 0 }, { x, y: 0.45, z: 0.7, ry: 0, s: 0.7, a: 1, glow: 0.5 }, eo(a));
        p = add(p, { y: Math.sin(t * 1.4 + i) * 0.02 });
        if (t > T.end - 0.1) p = mix(p, { x: x * 0.85, y: -0.15, z: 0.6, ry: 0, s: 0.6, a: 1, glow: 0.5 }, eo((t - T.end + 0.1) / 0.8));
        setCard(c, p);
      });
      dimmer.material.opacity = 0.6 * cm + 0.2 * endK;
    },
  };
};

// ---------- ep6: a candle in the window ----------
EP.ep6 = () => {
  const room = new THREE.Group(); let flame, flameMat, glow, glow2, card, light, candle; const embers = [];
  const FX = 0, FY = -0.12, FZ = 0.1;
  return {
    names: ["star"],
    build() {
      scene.add(room);
      const wood = std(0x2c1830, { roughness: 0.6 });
      const bar = (w, h, x, y) => { const m = new THREE.Mesh(new THREE.BoxGeometry(w, h, 0.16), wood); m.position.set(x, y, -0.7); room.add(m); };
      bar(2.7, 0.16, 0, 1.75); bar(0.16, 3.6, -1.27, 0.03); bar(0.16, 3.6, 1.27, 0.03); bar(0.09, 3.4, 0, 0.03); bar(2.5, 0.09, 0, 0.35);
      const frost = canvasTex(512, 512, (x, w, h) => { const g = x.createRadialGradient(w / 2, h / 2, w * 0.3, w / 2, h / 2, w * 0.72); g.addColorStop(0, "rgba(255,255,255,0)"); g.addColorStop(1, "rgba(220,230,255,.55)"); x.fillStyle = g; x.fillRect(0, 0, w, h); });
      frost.colorSpace = THREE.NoColorSpace;
      for (const [x, y] of [[-0.63, 1.04], [0.63, 1.04], [-0.63, -0.7], [0.63, -0.7]]) { const f = new THREE.Mesh(new THREE.PlaneGeometry(1.18, 1.38), new THREE.MeshBasicMaterial({ map: frost, transparent: true, opacity: 0.35, depthWrite: false, blending: THREE.AdditiveBlending, color: 0x9fb4ff })); f.position.set(x, y, -0.75); room.add(f); }
      const sill = new THREE.Mesh(new THREE.BoxGeometry(3.0, 0.14, 0.9), std(0x3a2240, { roughness: 0.5 })); sill.position.set(0, -1.25, -0.2); room.add(sill);
      candle = new THREE.Mesh(new THREE.CylinderGeometry(0.16, 0.17, 0.95, 40), std(0xf4e7d2, { roughness: 0.6, emissive: 0xffa040, emissiveIntensity: 0 }));
      candle.position.set(FX, -0.705, FZ); room.add(candle);
      const dish = new THREE.Mesh(new THREE.CylinderGeometry(0.3, 0.26, 0.05, 40), goldMat); dish.position.set(FX, -1.155, FZ); room.add(dish);
      const wick = new THREE.Mesh(new THREE.CylinderGeometry(0.008, 0.008, 0.07, 8), std(0x1a1008)); wick.position.set(FX, -0.2, FZ); room.add(wick);
      for (let i = 0; i < 5; i++) { const s = (i % 2 ? 1 : -1), leaf = new THREE.Mesh(new THREE.SphereGeometry(0.11, 12, 8), std(0x0e4a30, { roughness: 0.5 })); leaf.scale.set(1.5, 0.35, 0.7); leaf.position.set(FX + s * (0.27 + i * 0.03), -1.11, FZ + 0.1 - i * 0.05); leaf.rotation.set(0.2, s * (0.4 + i * 0.3), 0); room.add(leaf); }
      for (const [x, z] of [[0.24, 0.24], [0.31, 0.16], [-0.3, 0.22]]) { const b = new THREE.Mesh(new THREE.SphereGeometry(0.035, 12, 8), std(0xc4183c, { roughness: 0.3 })); b.position.set(FX + x, -1.09, FZ + z); room.add(b); }
      flameMat = new THREE.ShaderMaterial({
        transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, uniforms: { uT: { value: 0 }, uA: { value: 0 } },
        vertexShader: `varying vec2 vU; void main(){ vU = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position,1.0); }`,
        fragmentShader: `uniform float uT, uA; varying vec2 vU; void main(){
          vec2 p = vU - vec2(0.5, 0.22); float sway = sin(uT*7.0)*0.03*vU.y + sin(uT*13.0)*0.015*vU.y; p.x -= sway;
          float w = mix(0.26, 0.02, pow(clamp(vU.y,0.0,1.0), 1.3)); float d = abs(p.x) / max(w, 0.001) + max(0.0, -p.y) * 4.0;
          float a = clamp(1.0 - d, 0.0, 1.0); a = pow(a, 1.4) * smoothstep(1.0, 0.6, vU.y);
          float core = clamp(1.0 - (abs(p.x)/(w*0.5) + abs(p.y-0.08)*5.0), 0.0, 1.0);
          vec3 c = mix(vec3(1.0,0.45,0.08), vec3(1.0,0.86,0.5), a) + vec3(0.6,0.75,1.0) * pow(core, 3.0) * 0.4;
          gl_FragColor = vec4(c * a * uA * 1.6, 1.0); }`,
      });
      flame = new THREE.Mesh(new THREE.PlaneGeometry(0.3, 0.62), flameMat); flame.position.set(FX, FY + 0.1, FZ + 0.02); room.add(flame);
      glow = sprite(0xffa040, 1.6, 0); glow.position.set(FX, FY, FZ + 0.05); room.add(glow);
      glow2 = sprite(0xffd080, 5.5, 0); glow2.position.set(FX, FY, FZ - 0.2); room.add(glow2);
      light = new THREE.PointLight(0xffb060, 0, 6, 1.6); light.position.set(FX, FY + 0.1, FZ + 0.3); room.add(light);
      for (let i = 0; i < 60; i++) { const s = sprite(i % 2 ? 0xffc060 : 0xffe0a0, 0.05 + rnd() * 0.05, 0); s.userData = { ph: rnd(), v: 0.25 + rnd() * 0.4, dx: (rnd() - 0.5) * 0.6, life: 1.6 + rnd() * 1.6 }; room.add(s); embers.push(s); }
      card = makeCard("star");
      burst(T.star + 0.6, [0, 0.6, 0.6], 0xffe0a0, 28, 1.1);
    },
    camera(t) {
      const k = ss(T.star - 0.3, T.star + 1.4, t);
      return { pos: [0, lerp(-0.2, 0.15, k), lerp(6.0, 6.2, k)], look: [0, lerp(-0.25, 0.3, k), 0] };
    },
    update(t) {
      const lit = ss(T.lightMe + 0.55, T.lightMe + 1.0, t), endK = ss(T.end - 0.1, T.end + 0.7, t);
      const flick = 1 + 0.06 * Math.sin(t * 11) + 0.04 * Math.sin(t * 23.7);
      flameMat.uniforms.uT.value = t; flameMat.uniforms.uA.value = lit * flick;
      flame.scale.set(1, lerp(0.3, 1, eob((t - T.lightMe - 0.55) / 0.5)) * flick, 1);
      glow.material.opacity = 0.75 * lit * flick; glow2.material.opacity = 0.22 * lit * flick;
      light.intensity = 4.5 * lit * flick;
      candle.material.emissiveIntensity = 0.12 * lit;
      sky.uniforms.uWarm.value = 0.75 * lit;
      key.intensity = lerp(0.6, 1.6, lit); key.color.setHex(lit > 0.5 ? 0xffd8a8 : 0xb8c8ff);
      embers.forEach((s) => {
        const u = s.userData, rate = lit * (0.4 + 0.6 * ss(T.star, T.star + 1, t));
        const k = ((t / u.life + u.ph) % 1);
        s.position.set(FX + u.dx * k + Math.sin(t * 2 + u.ph * 9) * 0.05, FY + 0.15 + k * u.v * 4, FZ + 0.1);
        s.material.opacity = rate * Math.sin(k * PI) * 0.9;
      });
      // the Star rises out of the flame's light
      const k = (t - T.star + 0.15) / 1.3;
      const from = { x: FX, y: FY + 0.1, z: FZ + 0.15, ry: -PI * 2, s: 0.08, a: 0, glow: 1 };
      const to = { x: 0, y: 0.6, z: 0.6, ry: 0, s: 1.3, a: 1, glow: 1.2 };
      let p = mix(from, to, eo(k)); p.a = clamp(k * 2.5);
      p = add(p, float(t, ss(T.star + 1, T.star + 2, t)));
      p.glow = 1.1 + 0.3 * ss(T.still, T.still + 0.6, t);
      if (t > T.end - 0.1) p = mix(p, { ...ENDP, y: 0.27, s: 0.9 }, eo((t - T.end + 0.1) / 0.8));
      setCard(card, p);
      room.position.y = -4.2 * endK;
      dimmer.material.opacity = 0.6 * endK;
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
  updBursts(t);
  const c = (E.camera || defaultCam)(t);
  camera.position.set(...c.pos); camera.lookAt(...c.look); camera.updateMatrixWorld();
  composer.render();
}
let built = false;
async function build() {
  await Promise.all([document.fonts.load('800 120px "Cinzel"'), document.fonts.load('italic 600 54px "Playfair"'), document.fonts.ready]);
  backTexture = makeBackTex();
  await loadFronts(E.names);
  E.build();
  built = true;
  renderAt(window.__hfThreeTime || 0);
}
window.__hf = window.__hf || {};
window.__hf.buildReady = window.__hf.buildReady || {};
window.__hf.buildReady["ely-xmas6-3d"] = build();
window.addEventListener("hf-seek", (e) => { if (built) renderAt(e.detail.time); });
window.__elyRender = (t) => renderAt(t);
