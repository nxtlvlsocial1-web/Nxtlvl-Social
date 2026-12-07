// Ely Tarot Hindi "संकेत" reel: 3D layer (three.js) driven by HyperFrames time. Pure function of t.
// The 22 Major Arcana cut-outs (assets/cards) sit on a cosmic ring; hero cards fly out of it on the voice cues.
// The canvas is screen-blended over the footage: during footage shots only gold dust shows.
import * as THREE from "three";
import { EffectComposer } from "three/addons/postprocessing/EffectComposer.js";
import { RenderPass } from "three/addons/postprocessing/RenderPass.js";
import { UnrealBloomPass } from "three/addons/postprocessing/UnrealBloomPass.js";
import { OutputPass } from "three/addons/postprocessing/OutputPass.js";
import { RoundedBoxGeometry } from "three/addons/geometries/RoundedBoxGeometry.js";

const W = 1080, H = 1920;
// voice cues (silencedetect on assets/audio/vo/vo_raw.mp3, checked against a whisper transcript)
const T = {
  s3d: 17.6, beam: 18.9, sanket: 20.94, tarot: 23.82, madhyam: 27.07, ely: 29.65,
  jeevan: 33.67, rishte: 34.97, career: 36.18, bhavishya: 37.33, fan: 38.4,
  gyan: 39.82, samajh: 41.41, rahasya: 42.86, anubhav: 49.1, yaad: 50.94,
  jawab: 55.2, universe: 56.21, der: 57.86, phone: 61.1, choose: 62.42, pick: 63.6, dekhiye: 65.64,
  kismat: 69.33, samjhiye: 71.58, end: 81.5, total: 87.0,
};
// footage shots (the 3D world is hidden, only dust shows)
const FOOT = [[0, 17.6], [45.7, 49.1], [52.1, 55.2], [59.4, 61.1], [75.1, 81.5]];
const inFoot = (t) => FOOT.some(([a, b]) => t >= a && t < b);

let seed = 2207;
const rnd = () => ((seed = (seed * 16807) % 2147483647) / 2147483647);
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const lerp = (a, b, k) => a + (b - a) * k;
const ss = (a, b, t) => { const k = clamp((t - a) / (b - a)); return k * k * (3 - 2 * k); };
const eo = (k) => 1 - Math.pow(1 - clamp(k), 3);
const win = (a, b, t, fi = 0.4, fo = 0.4) => ss(a - fi, a, t) * (1 - ss(b, b + fo, t));
const wrapPi = (a) => { a = (a + Math.PI) % (Math.PI * 2); if (a < 0) a += Math.PI * 2; return a - Math.PI; };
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
renderer.toneMapping = THREE.NeutralToneMapping;
renderer.toneMappingExposure = 1.0;
renderer.setClearColor(0x000000, 1);
const scene = new THREE.Scene();
const camera = new THREE.PerspectiveCamera(40, W / H, 0.1, 120);
const composer = new EffectComposer(renderer);
composer.setPixelRatio(1);
composer.setSize(W, H);
composer.addPass(new RenderPass(scene, camera));
const bloom = new UnrealBloomPass(new THREE.Vector2(W / 2, H / 2), 0.6, 0.55, 0.9);
composer.addPass(bloom);
composer.addPass(new OutputPass());

// ---------- helpers ----------
const glowTex = (() => { const c = document.createElement("canvas"); c.width = c.height = 128; const x = c.getContext("2d"); const g = x.createRadialGradient(64, 64, 0, 64, 64, 64); g.addColorStop(0, "rgba(255,255,255,1)"); g.addColorStop(0.25, "rgba(255,255,255,.55)"); g.addColorStop(1, "rgba(255,255,255,0)"); x.fillStyle = g; x.fillRect(0, 0, 128, 128); return new THREE.CanvasTexture(c); })();
function sprite(color, size, opacity = 1) {
  const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: glowTex, color, transparent: true, opacity, depthWrite: false, blending: THREE.AdditiveBlending }));
  s.scale.setScalar(size); s.userData.base = opacity; return s;
}
const dotTex = (() => { const c = document.createElement("canvas"); c.width = c.height = 32; const x = c.getContext("2d"); const g = x.createRadialGradient(16, 16, 0, 16, 16, 16); g.addColorStop(0, "rgba(255,255,255,1)"); g.addColorStop(1, "rgba(255,255,255,0)"); x.fillStyle = g; x.fillRect(0, 0, 32, 32); return new THREE.CanvasTexture(c); })();

// ---------- cosmos background (hidden during footage) ----------
const world3d = new THREE.Group(); scene.add(world3d);
const bgMat = new THREE.ShaderMaterial({
  side: THREE.BackSide, depthWrite: false, transparent: true, uniforms: { uT: { value: 0 }, uA: { value: 1 } },
  vertexShader: `varying vec3 vP; void main(){ vP = normalize(position); gl_Position = projectionMatrix * modelViewMatrix * vec4(position,1.0); }`,
  fragmentShader: `uniform float uT; uniform float uA; varying vec3 vP;
    float h(vec2 p){ return fract(sin(dot(p, vec2(127.1,311.7))) * 43758.5453); }
    float n(vec2 p){ vec2 i = floor(p), f = fract(p); f = f*f*(3.0-2.0*f); return mix(mix(h(i),h(i+vec2(1,0)),f.x), mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x), f.y); }
    float fbm(vec2 p){ float v = 0.0, a = 0.5; for (int i = 0; i < 5; i++){ v += a*n(p); p *= 2.03; a *= 0.5; } return v; }
    void main(){
      vec2 uv = vec2(vP.x * 1.3 + vP.z * 0.6, vP.y * 1.3 + vP.z * 0.3) * 2.2;
      float c1 = fbm(uv + vec2(uT*0.02, 0.0)), c2 = fbm(uv*1.7 - vec2(0.0, uT*0.015) + 4.0);
      vec3 col = vec3(0.022,0.008,0.06);
      col += vec3(0.30,0.08,0.42) * pow(clamp(c1,0.0,1.0), 2.6) * 0.55;
      col += vec3(0.55,0.16,0.38) * pow(clamp(c2,0.0,1.0), 3.4) * 0.35;
      float core = pow(max(0.0, 1.0 - length(vP.xy - vec2(0.0, 0.05)) * 1.1), 3.0);
      col += vec3(0.45,0.22,0.55) * core * 0.28;
      gl_FragColor = vec4(col * uA, 1.0); }`,
});
world3d.add(new THREE.Mesh(new THREE.SphereGeometry(60, 48, 24), bgMat));
const starMat = new THREE.PointsMaterial({ map: dotTex, color: 0xfff1d6, size: 0.22, transparent: true, opacity: 0.9, depthWrite: false, blending: THREE.AdditiveBlending });
{
  const p = [];
  for (let i = 0; i < 1400; i++) { const th = rnd() * Math.PI * 2, u = rnd() * 2 - 1, r = Math.sqrt(1 - u * u), d = 20 + rnd() * 30; p.push(Math.cos(th) * r * d, u * d, Math.sin(th) * r * d); }
  const g = new THREE.BufferGeometry(); g.setAttribute("position", new THREE.Float32BufferAttribute(p, 3));
  world3d.add(new THREE.Points(g, starMat));
}
const nebula = [];
for (let i = 0; i < 10; i++) {
  const s = sprite([0x7a3ad0, 0xd0408f, 0x4a2ab0][i % 3], 9 + rnd() * 8, 0.07);
  s.position.set((rnd() - 0.5) * 22, (rnd() - 0.5) * 16, -14 - rnd() * 8); world3d.add(s); nebula.push(s);
}

// ---------- light beam from above ("ऊपरवाला") ----------
const beamMat = new THREE.ShaderMaterial({
  transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, uniforms: { uA: { value: 0 } },
  vertexShader: `varying vec2 vU; void main(){ vU = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position,1.0); }`,
  fragmentShader: `uniform float uA; varying vec2 vU; void main(){ float x = abs(vU.x - 0.5) * 2.0; float a = pow(1.0 - x, 3.0) * smoothstep(0.0, 0.35, vU.y);
    gl_FragColor = vec4(vec3(1.0, 0.82, 0.5) * a * uA, 1.0); }`,
});
const beam = new THREE.Mesh(new THREE.PlaneGeometry(1.6, 14), beamMat); beam.position.set(0, 7, -0.5); world3d.add(beam);
const orb = sprite(0xffd27a, 2.4, 0); orb.position.set(0, 0, 0); world3d.add(orb);
const orbCore = sprite(0xffffff, 0.8, 0); world3d.add(orbCore);

// ---------- galaxy spiral behind The World ("यूनिवर्स के पास") ----------
const GN = 2600;
const galaxy = new THREE.Group(); world3d.add(galaxy);
{
  const p = [], c = [];
  const ca = new THREE.Color(0xffd27a), cb = new THREE.Color(0xb38cff), cc = new THREE.Color(0xff7ac8);
  for (let i = 0; i < GN; i++) {
    const arm = i % 3, r = Math.pow(rnd(), 0.7) * 3.4, a = r * 1.9 + (arm / 3) * Math.PI * 2 + (rnd() - 0.5) * 0.5;
    p.push(Math.cos(a) * r, Math.sin(a) * r, (rnd() - 0.5) * 0.25);
    const col = r < 0.8 ? ca.clone() : (arm === 1 ? cc.clone() : cb.clone()).lerp(ca, rnd() * 0.3); c.push(col.r, col.g, col.b);
  }
  const g = new THREE.BufferGeometry(); g.setAttribute("position", new THREE.Float32BufferAttribute(p, 3)); g.setAttribute("color", new THREE.Float32BufferAttribute(c, 3));
  galaxy.add(new THREE.Points(g, new THREE.PointsMaterial({ map: dotTex, size: 0.07, vertexColors: true, transparent: true, opacity: 0, depthWrite: false, blending: THREE.AdditiveBlending })));
  const core = sprite(0xffcf80, 2.2, 0); galaxy.add(core);
}
galaxy.position.set(0, 0, -1.2);

// ---------- gold rings around the Wheel of Fortune ----------
const goldM = new THREE.MeshBasicMaterial({ color: 0xffc85a, transparent: true, opacity: 0, blending: THREE.AdditiveBlending, depthWrite: false });
const rings = [1.0, 1.25].map((r) => { const m = new THREE.Mesh(new THREE.TorusGeometry(r, 0.012, 8, 160), goldM); world3d.add(m); return m; });

// ---------- gold dust (always on, also over footage) ----------
const DN = 420;
const dust0 = new Float32Array(DN * 5);
for (let i = 0; i < DN; i++) { dust0[i * 5] = (rnd() - 0.5) * 7; dust0[i * 5 + 1] = rnd() * 12; dust0[i * 5 + 2] = -3 + rnd() * 5.5; dust0[i * 5 + 3] = 0.08 + rnd() * 0.22; dust0[i * 5 + 4] = rnd() * 6.28; }
const dustGeo = new THREE.BufferGeometry(); dustGeo.setAttribute("position", new THREE.Float32BufferAttribute(new Float32Array(DN * 3), 3));
const dustMat = new THREE.PointsMaterial({ map: dotTex, color: 0xffd27a, size: 0.05, transparent: true, opacity: 0.9, depthWrite: false, blending: THREE.AdditiveBlending });
const dust = new THREE.Points(dustGeo, dustMat); scene.add(dust);

// ---------- cards ----------
const NAMES = ["fool", "magician", "high-priestess", "empress", "emperor", "hierophant", "lovers", "chariot", "strength", "hermit", "wheel-of-fortune",
  "justice", "hanged-man", "death", "temperance", "devil", "tower", "star", "moon", "sun", "judgement", "world"];
const CW = 0.64, CH = 1.08, CD = 0.012;
const GOLD = (x, y0, y1) => { const g = x.createLinearGradient(0, y0, 0, y1); g.addColorStop(0, "#fff0b8"); g.addColorStop(0.45, "#f2c24f"); g.addColorStop(1, "#c98a22"); return g; };
function frontTex(img) {
  const w = 512, h = 864, c = document.createElement("canvas"); c.width = w; c.height = h; const x = c.getContext("2d");
  x.fillStyle = GOLD(x, 0, h); x.fillRect(0, 0, w, h);
  x.drawImage(img, 9, 9, w - 18, h - 18);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t;
}
function star(x, cx, cy, r1, r2, n) { x.beginPath(); for (let i = 0; i < n * 2; i++) { const r = i % 2 ? r2 : r1, a = (i / (n * 2)) * Math.PI * 2 - Math.PI / 2; i ? x.lineTo(cx + Math.cos(a) * r, cy + Math.sin(a) * r) : x.moveTo(cx + Math.cos(a) * r, cy + Math.sin(a) * r); } x.closePath(); }
function backTex() {
  const w = 512, h = 864, c = document.createElement("canvas"); c.width = w; c.height = h; const x = c.getContext("2d");
  const g = x.createLinearGradient(0, 0, w, h); g.addColorStop(0, "#2c0f5c"); g.addColorStop(0.55, "#1a0840"); g.addColorStop(1, "#13072e");
  x.fillStyle = g; x.fillRect(0, 0, w, h);
  x.strokeStyle = GOLD(x, 0, h); x.fillStyle = GOLD(x, 0, h);
  x.lineWidth = 9; x.strokeRect(16, 16, w - 32, h - 32); x.lineWidth = 3; x.strokeRect(34, 34, w - 68, h - 68);
  const cx = w / 2, cy = h / 2 - 16; x.lineWidth = 4;
  for (const r of [185, 160, 96]) { x.beginPath(); x.arc(cx, cy, r, 0, Math.PI * 2); x.stroke(); }
  for (let i = 0; i < 12; i++) { const a = (i / 12) * Math.PI * 2; x.beginPath(); x.moveTo(cx + Math.cos(a) * 96, cy + Math.sin(a) * 96); x.lineTo(cx + Math.cos(a) * 160, cy + Math.sin(a) * 160); x.stroke(); }
  star(x, cx, cy, 72, 29, 8); x.fill();
  for (const s of [-1, 1]) { x.beginPath(); x.arc(cx + s * 128, cy - 265, 27, 0, Math.PI * 2); x.fill(); x.globalCompositeOperation = "destination-out"; x.beginPath(); x.arc(cx + s * 128 + s * 11, cy - 269, 24, 0, Math.PI * 2); x.fill(); x.globalCompositeOperation = "source-over"; }
  x.textAlign = "center"; x.textBaseline = "middle"; x.font = '700 40px "Cinzel"'; x.fillText("ELY TAROT", cx, h - 118);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8;
  return t;
}
const loadImg = (src) => new Promise((res, rej) => { const im = new Image(); im.onload = () => res(im); im.onerror = rej; im.src = src; });
const cards = [];
const cardGeo = new RoundedBoxGeometry(CW, CH, CD, 2, 0.005);
async function buildCards() {
  const back = backTex();
  const imgs = await Promise.all(NAMES.map((n, i) => loadImg(`assets/cards/${String(i).padStart(2, "0")}-${n}.png`)));
  imgs.forEach((img, i) => {
    const edge = new THREE.MeshBasicMaterial({ color: 0xd9a640, transparent: true });
    const fm = new THREE.MeshBasicMaterial({ map: frontTex(img), color: 0xeeeeee, transparent: true });
    const bm = new THREE.MeshBasicMaterial({ map: back, color: 0xdddddd, transparent: true });
    const m = new THREE.Mesh(cardGeo, [edge, edge, edge, edge, fm, bm]);
    const g = new THREE.Group(); g.add(m);
    const halo = sprite(0xffc070, 2.0, 0); halo.position.z = -0.06; g.add(halo);
    world3d.add(g);
    cards.push({ g, mats: [edge, fm, bm], halo, i });
  });
}
const CARD = { magician: 1, priestess: 2, lovers: 6, chariot: 7, hermit: 9, wheel: 10, star: 17, moon: 18, sun: 19, world: 21 };

// ---------- ring (the 22 cards orbiting) ----------
const ringPos = track([[0, [0, 0, 0, 1, 2.7]], [29.3, [0, 0, 0, 1, 2.7]], [30.2, [0, 0.55, -4.2, 0.45, 2.7]], [45.6, [0, 0.55, -4.2, 0.45, 2.7]],
  [49.1, [0, 0, 0, 1, 2.9]], [51.6, [0, 0, 0, 1, 3.3]], [52.1, [0, 0, 0, 0, 3.3]]]); // x, y, z, alpha, radius
const ringSpin = (t) => 0.22 * t + 1.6 * ss(26.8, 29.4, t) + 4.5 * ss(49.1, 52.0, t);
function ringPose(i, t) {
  const [x0, y0, z0, alpha, R] = ringPos(t);
  const a = (i / 22) * Math.PI * 2 + ringSpin(t);
  // entry from the beam: each card drops out of the light at its own moment
  const te = T.beam + 0.25 + i * 0.16;
  const k = eo((t - te) / 0.9);
  const tilt = 0.32;
  let x = Math.sin(a) * R, z = Math.cos(a) * R, y = 0;
  const yT = z * Math.sin(-tilt) * 0.35 + y, zT = z * Math.cos(tilt);
  const px = lerp(0, x, k), py = lerp(4.5, yT, k), pz = lerp(-0.5, zT, k);
  return { x: x0 + px, y: y0 + py, z: z0 + pz, rx: -0.12, ry: a + (1 - k) * 3, rz: 0, s: lerp(0.3, 1, k) * (z0 < -1 ? 0.95 : 1), a: alpha * clamp((t - te) / 0.25) };
}

// ---------- hero moments ----------
// each event: card, from, to, pose(t) -> {x,y,z,rx,ry,rz,s}; weight eases in/out around [from, to]
const HERO = [];
const hero = (card, from, to, pose, fi = 0.55, fo = 0.45) => HERO.push({ card, from, to, pose, fi, fo });
const flipIn = (t0, d = 0.6) => (t) => Math.PI * (1 - eo((t - t0) / d)); // arrives face down, turns face up
// B: life areas, one card at a time centre stage, then a fan of four
const LIFE = [[CARD.sun, T.jeevan], [CARD.lovers, T.rishte], [CARD.chariot, T.career], [CARD.wheel, T.bhavishya]];
LIFE.forEach(([c, t0], k) => {
  const fx = (k - 1.5) * 0.47;
  hero(c, t0, T.gyan - 0.35, (t) => {
    const f = flipIn(t0 - 0.15)(t), toFan = ss(k < 3 ? LIFE[k + 1][1] - 0.1 : T.fan, (k < 3 ? LIFE[k + 1][1] : T.fan) + 0.45, t);
    const bob = Math.sin(t * 1.6 + k) * 0.02;
    return { x: lerp(0, fx, toFan), y: lerp(0.05, -0.05, toFan) + bob, z: lerp(1.15, 0.2 + k * 0.01, toFan), rx: 0, ry: f + lerp(Math.sin(t * 0.9) * 0.12, 0, toFan), rz: lerp(0, (1.5 - k) * 0.06, toFan), s: lerp(1.0, 0.62, toFan) };
  });
});
// C: knowledge, understanding, cosmic mysteries
[[CARD.priestess, T.gyan, -0.56], [CARD.hermit, T.samajh, 0], [CARD.star, T.rahasya, 0.56]].forEach(([c, t0, x]) => {
  hero(c, t0, 45.75, (t) => ({ x, y: 0.3 + Math.sin(t * 1.4 + x * 3) * 0.02, z: 0.45, rx: 0, ry: flipIn(t0 - 0.2)(t) + Math.sin(t * 0.8 + x) * 0.06, rz: 0, s: 0.72 + 0.07 * Math.exp(-Math.pow((t - t0 - 0.5) / 0.35, 2)) }), 0.5, 0.05);
});
// E: The World rises out of the galaxy
hero(CARD.world, T.jawab, 59.45, (t) => {
  const zoom = ss(T.der + 0.6, 59.4, t);
  return { x: 0, y: 0.05 + Math.sin(t * 1.2) * 0.02, z: lerp(lerp(-0.6, 0.9, eo((t - T.jawab) / 1.6)), 3.6, zoom), rx: 0, ry: flipIn(T.universe - 0.1, 0.7)(t) + Math.sin(t * 0.7) * 0.08, rz: 0, s: 1.05 };
}, 0.1, 0.02);
// F: three face-down cards, pick one, it turns into The Star
[[CARD.moon, -0.72], [CARD.star, 0], [CARD.sun, 0.72]].forEach(([c, x], k) => {
  const mid = k === 1;
  hero(c, T.phone, T.kismat - 0.15, (t) => {
    const enter = eo((t - T.phone - k * 0.12) / 0.7);
    const sel = mid ? ss(T.pick, T.pick + 0.6, t) : 0;
    const wig = t > T.choose && t < T.pick ? Math.sin(t * 8 + k * 2) * 0.035 : 0;
    const flip = mid ? Math.PI * (1 - eo((t - T.dekhiye) / 0.7)) : Math.PI;
    const big = mid ? ss(T.dekhiye + 0.3, T.dekhiye + 1.4, t) : 0;
    const away = mid ? 0 : ss(T.dekhiye, T.dekhiye + 0.8, t);
    return { x: lerp(x * 2.2, x, enter) * (1 + away * 2), y: 0.0 + sel * 0.12 + Math.sin(t * 1.5 + k) * 0.015, z: 0.35 + sel * 0.45 + big * 0.4 - away * 1.5, rx: 0, ry: flip + (mid ? Math.sin(t * 0.8) * 0.06 * big : 0), rz: wig, s: 0.82 };
  }, 0.05, 0.3);
});
// G: Wheel of Fortune spins ("किस्मत के पन्ने")
hero(CARD.wheel, T.kismat, 75.12, (t) => {
  const spin = (1 - eo((t - T.kismat) / 2.2)) * Math.PI * 6;
  return { x: 0, y: 0.05 + Math.sin(t * 1.3) * 0.02, z: lerp(0.4, 1.0, ss(T.kismat, T.samjhiye + 3, t)), rx: 0, ry: spin + Math.sin(t * 0.8) * 0.07, rz: 0, s: 1.0 };
}, 0.05, 0.02);
// end card: a fan of five behind the logo
[[CARD.moon, -2], [CARD.sun, -1], [CARD.star, 0], [CARD.world, 1], [CARD.magician, 2]].forEach(([c, k], j) => {
  hero(c, T.end, T.total + 1, (t) => {
    const e = eo((t - T.end - 0.2 - j * 0.08) / 0.9);
    return { x: k * 0.44 * e, y: 0.5 + Math.abs(k) * -0.06 * e + Math.sin(t * 1.2 + j) * 0.012, z: -0.2 - Math.abs(k) * 0.06, rx: 0, ry: 0, rz: -k * 0.13 * e, s: 0.78 };
  }, 0.05, 0.1);
});

// ---------- camera ----------
const CAM = [
  [17.6, [0, 0.5, 9.8], [0, 0.4, 0]], [18.9, [0, 0.3, 8.8], [0, 0.6, 0]], [23.0, [0, 0.9, 7.9], [0, 0.1, 0]], [29.35, [0, 1.6, 6.3], [0, 0, 0]],
  [30.1, [0, 0.25, 5.4], [0, 0.1, 0]], [39.5, [0, 0.25, 5.0], [0, 0.1, 0]], [40.2, [0, 0.3, 4.95], [0, 0.18, 0]], [45.7, [0, 0.3, 4.6], [0, 0.18, 0]],
  [49.1, [0, 0.6, 8.8], [0, 0, 0]], [51.0, [0, 2.2, 7.4], [0, 0, 0]], [52.1, [0, 3.6, 5.6], [0, 0, -0.5]],
  [55.2, [0, 0, 6.2], [0, 0, 0]], [58.0, [0, 0, 5.1], [0, 0, 0]], [59.4, [0, 0, 4.9], [0, 0, 0]],
  [61.1, [0, 0.2, 5.0], [0, 0.05, 0]], [65.5, [0, 0.2, 4.55], [0, 0.05, 0]], [69.2, [0, 0.2, 4.4], [0, 0.08, 0]],
  [69.33, [0, 0.15, 5.0], [0, 0.05, 0]], [75.1, [0, 0.15, 4.4], [0, 0.05, 0]],
  [81.5, [0, 0.5, 6.0], [0, 0.35, 0]], [87, [0, 0.5, 6.4], [0, 0.35, 0]],
];
const camPos = track(CAM.map(([t, p]) => [t, p]));
const camTgt = track(CAM.map(([t, , g]) => [t, g]));

// ---------- sparkle bursts ----------
const BURST_T = [T.jeevan, T.rishte, T.career, T.bhavishya, T.gyan, T.samajh, T.rahasya, T.universe, T.dekhiye + 0.25, T.samjhiye];
const BURST_AT = [[0, 0.05, 1.2], [0, 0.05, 1.2], [0, 0.05, 1.2], [0, 0.05, 1.2], [-0.56, 0.3, 0.5], [0, 0.3, 0.5], [0.56, 0.3, 0.5], [0, 0.05, 0.9], [0, 0.1, 1.2], [0, 0.05, 0.9]];
const bursts = BURST_T.map((t0, n) => {
  const grp = new THREE.Group(); const parts = [];
  for (let k = 0; k < 30; k++) { const s = sprite(k % 3 ? 0xffd27a : 0xff7ac8, 0.1 + rnd() * 0.12, 0); grp.add(s); parts.push({ s, a: rnd() * Math.PI * 2, v: 0.5 + rnd() * 1.0, b: rnd() - 0.5 }); }
  world3d.add(grp); return { grp, parts, t0, at: BURST_AT[n] };
});

const tmp = new THREE.Vector3();
const labels = Array.from(document.querySelectorAll("[data-card3d]"));

function renderAt(t) {
  const foot = inFoot(t);
  // dissolve from the Milky Way shot into the cosmos at 17.6
  const bgA = foot ? 0 : 1;
  world3d.visible = !foot;
  bgMat.uniforms.uT.value = t; bgMat.uniforms.uA.value = bgA;
  starMat.opacity = 0.85 * (0.85 + 0.15 * Math.sin(t * 2.0));
  nebula.forEach((s, i) => { s.material.opacity = s.userData.base * (0.8 + 0.2 * Math.sin(t * 0.5 + i)); });

  // beam + orb
  const bA = win(T.beam - 0.2, T.tarot - 0.8, t, 0.5, 1.2);
  beamMat.uniforms.uA.value = bA * 0.85;
  const oA = win(T.s3d + 0.2, T.tarot - 0.5, t, 0.8, 1.0);
  orb.material.opacity = oA * (0.55 + 0.25 * Math.sin(t * 3)); orbCore.material.opacity = oA * 0.9;
  orb.scale.setScalar(2.2 + Math.sin(t * 2.2) * 0.2 + ss(T.beam, T.beam + 0.6, t) * 1.2 * (1 - ss(T.beam + 0.6, T.sanket, t)));

  // galaxy
  const gA = win(T.jawab, 59.4, t, 0.05, 0.1);
  galaxy.children[0].material.opacity = 0.95 * gA * ss(T.jawab, T.jawab + 0.8, t);
  galaxy.children[1].material.opacity = 0.6 * gA;
  galaxy.rotation.z = -t * 0.35; galaxy.scale.setScalar(lerp(0.4, 1.0, eo((t - T.jawab) / 1.8)));

  // wheel rings
  const wA = win(T.kismat + 0.3, 75.1, t, 0.5, 0.05);
  goldM.opacity = 0.85 * wA;
  rings.forEach((r, i) => { r.position.set(0, 0.05, 0.95); r.rotation.set(Math.PI / 2 + Math.sin(t * 0.7 + i) * 0.5, t * (i ? -0.9 : 0.7), 0); r.scale.setScalar(1 + 0.04 * Math.sin(t * 2 + i)); });

  // dust (also over footage)
  const dp = dustGeo.attributes.position;
  for (let i = 0; i < DN; i++) {
    const x0 = dust0[i * 5], y0 = dust0[i * 5 + 1], z0 = dust0[i * 5 + 2], v = dust0[i * 5 + 3], ph = dust0[i * 5 + 4];
    let y = (y0 + t * v) % 12; y -= 6;
    dp.setXYZ(i, x0 + Math.sin(t * 0.6 + ph) * 0.18, y, z0);
  }
  dp.needsUpdate = true;
  dustMat.opacity = foot ? 0.75 : 0.9;

  // cards
  cards.forEach((c) => {
    const r = ringPose(c.i, t);
    let pose = r, w = 0, active = null;
    for (const e of HERO) {
      if (e.card !== c.i) continue;
      const ew = ss(e.from - e.fi, e.from, t) * (1 - ss(e.to, e.to + e.fo, t));
      if (ew > w) { w = ew; active = e; }
    }
    let a = r.a;
    if (active) {
      const h = active.pose(t);
      const k = eo(w);
      pose = { x: lerp(r.x, h.x, k), y: lerp(r.y, h.y, k), z: lerp(r.z, h.z, k), rx: lerp(r.rx, h.rx, k), ry: lerp(wrapPi(r.ry), h.ry, k), rz: lerp(r.rz, h.rz, k), s: lerp(r.s, h.s, k) };
      a = lerp(r.a, 1, clamp(w * 2));
    }
    c.g.visible = a > 0.003;
    c.g.position.set(pose.x, pose.y, pose.z); c.g.rotation.set(pose.rx, pose.ry, pose.rz); c.g.scale.setScalar(pose.s);
    c.mats.forEach((m) => { m.opacity = a; });
    const faceUp = Math.pow(clamp(Math.cos(pose.ry) * 0.5 + 0.5), 3);
    c.halo.material.opacity = 0.42 * w * a * faceUp;
    c.g.renderOrder = active ? 2 : 1;
  });

  // bursts
  bursts.forEach((b) => {
    const k = (t - b.t0 - 0.15) / 1.1;
    b.grp.visible = k > 0 && k < 1;
    if (!b.grp.visible) return;
    b.parts.forEach((p) => {
      const rr = eo(k) * p.v;
      p.s.position.set(b.at[0] + Math.cos(p.a) * rr * 0.8, b.at[1] + Math.sin(p.a) * rr + p.b * 0.15 - k * 0.15, b.at[2] + 0.15);
      p.s.material.opacity = (1 - k) * 0.95;
    });
  });

  const cp = camPos(t), ct = camTgt(t);
  camera.position.set(cp[0], cp[1], cp[2]);
  camera.lookAt(ct[0], ct[1], ct[2]);
  camera.updateMatrixWorld();

  // HTML labels pinned under 3D cards
  labels.forEach((el) => {
    const c = cards[+el.dataset.card3d]; if (!c) return;
    tmp.set(0, -CH / 2 - 0.1, 0); c.g.localToWorld(tmp); tmp.project(camera);
    el.style.left = `${((tmp.x + 1) / 2) * W}px`; el.style.top = `${((1 - tmp.y) / 2) * H}px`;
  });
  composer.render();
}

let built = false;
async function build() {
  await Promise.all([document.fonts.load('700 40px "Cinzel"'), document.fonts.ready]);
  await buildCards();
  built = true;
  renderAt(window.__hfThreeTime || 0);
}
window.__hf = window.__hf || {};
window.__hf.buildReady = window.__hf.buildReady || {};
window.__hf.buildReady["ely-hindi-3d"] = build();
window.addEventListener("hf-seek", (e) => { if (built) renderAt(e.detail.time); });
window.__elyRender = (t) => renderAt(t); // local debugging only
