// Ely Tarot Christmas "Ask Ely" reel: glowing 3D scene (three.js), rendered from HyperFrames time.
// Built from elytarot-guidance-9x16/glowscene.js. Christmas additions: snowfall, a tree made of light beside her (it lights
// up on "Ask Ely Tarot"), a "clarity" star flare, and a glowing gift box that opens with light on "the gift of guidance".
// Pure function of t: seeded randomness, no clocks.
import * as THREE from "three";
import { EffectComposer } from "three/addons/postprocessing/EffectComposer.js";
import { RenderPass } from "three/addons/postprocessing/RenderPass.js";
import { UnrealBloomPass } from "three/addons/postprocessing/UnrealBloomPass.js";
import { OutputPass } from "three/addons/postprocessing/OutputPass.js";
import { RoundedBoxGeometry } from "three/addons/geometries/RoundedBoxGeometry.js";

const W = 1080, H = 1920;
// key times on the voice track (plan/timings.json + word timings)
const T = { problem: 3.2, alone: 6.8, ask: 10.4, created: 12.16, tarot: 13.5, wisdom: 14.2, practice: 99, brings: 15.2,
  insights: 16.5, divine: 17.6, closer: 18.7, clarity: 19.35, gift: 20.6, open: 22.0, flash: 23.35, cta: 23.45, tagline: 23.68, end: 29.5 };

let seed = 777;
const rnd = () => ((seed = (seed * 16807) % 2147483647) / 2147483647);
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const lerp = (a, b, k) => a + (b - a) * k;
const ss = (a, b, t) => { const k = clamp((t - a) / (b - a)); return k * k * (3 - 2 * k); };
const eo = (k) => 1 - Math.pow(1 - clamp(k), 3);
const backOut = (k, s = 1.7) => { k = clamp(k) - 1; return k * k * ((s + 1) * k + s) + 1; };
function track(keys) {
  return (t) => {
    if (t <= keys[0][0]) return keys[0][1];
    for (let i = 1; i < keys.length; i++) if (t <= keys[i][0]) { const [t0, a] = keys[i - 1], [t1, b] = keys[i]; const k = ss(t0, t1, t); return a.map((x, j) => lerp(x, b[j], k)); }
    return keys[keys.length - 1][1];
  };
}
const glow = (hex, i = 1) => new THREE.MeshBasicMaterial({ color: new THREE.Color(hex).multiplyScalar(i), transparent: true, blending: THREE.AdditiveBlending, depthWrite: false });
function sprite(col, size, opacity = 1) {
  const c = document.createElement("canvas"); c.width = c.height = 128; const x = c.getContext("2d");
  const g = x.createRadialGradient(64, 64, 0, 64, 64, 64); g.addColorStop(0, "rgba(255,255,255,1)"); g.addColorStop(0.2, col); g.addColorStop(1, "rgba(0,0,0,0)");
  x.fillStyle = g; x.fillRect(0, 0, 128, 128);
  const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: new THREE.CanvasTexture(c), transparent: true, opacity, depthWrite: false, blending: THREE.AdditiveBlending }));
  s.scale.setScalar(size); return s;
}

// ---------- renderer ----------
const canvas = document.getElementById("gl");
const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, preserveDrawingBuffer: true });
renderer.setPixelRatio(1); renderer.setSize(W, H, false);
renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.toneMappingExposure = 1.0;
const scene = new THREE.Scene();
const camera = new THREE.PerspectiveCamera(40, W / H, 0.05, 120);
const composer = new EffectComposer(renderer);
composer.setPixelRatio(1); composer.setSize(W, H);
composer.addPass(new RenderPass(scene, camera));
const bloom = new UnrealBloomPass(new THREE.Vector2(W / 2, H / 2), 0.6, 0.5, 0.74);
composer.addPass(bloom);
composer.addPass(new OutputPass());

// ---------- void: gradient, stars, nebula ----------
const bgU = { warm: { value: 0 } };
scene.add(new THREE.Mesh(new THREE.SphereGeometry(60, 32, 16), new THREE.ShaderMaterial({
  side: THREE.BackSide, depthWrite: false, uniforms: bgU,
  vertexShader: `varying vec3 vP; void main(){ vP = normalize(position); gl_Position = projectionMatrix * modelViewMatrix * vec4(position,1.0); }`,
  fragmentShader: `uniform float warm; varying vec3 vP; void main(){ float y = vP.y;
    vec3 cold = mix(vec3(0.02,0.02,0.06), vec3(0.07,0.03,0.16), smoothstep(-0.6, 0.3, -abs(y)));
    vec3 hot = mix(vec3(0.05,0.015,0.13), vec3(0.24,0.07,0.32), smoothstep(-0.7, 0.2, -abs(y - 0.05)));
    gl_FragColor = vec4(mix(cold, hot, warm), 1.0); }`,
})));
{
  const p = [], c = [];
  for (let i = 0; i < 1400; i++) {
    const th = rnd() * Math.PI * 2, ph = Math.acos(2 * rnd() - 1), r = 40 + rnd() * 15;
    p.push(Math.sin(ph) * Math.cos(th) * r, Math.cos(ph) * r, Math.sin(ph) * Math.sin(th) * r);
    const k = rnd(); c.push(1, 0.85 + k * 0.15, 0.75 + k * 0.25);
  }
  const g = new THREE.BufferGeometry(); g.setAttribute("position", new THREE.Float32BufferAttribute(p, 3)); g.setAttribute("color", new THREE.Float32BufferAttribute(c, 3));
  scene.add(new THREE.Points(g, new THREE.PointsMaterial({ size: 2.0, sizeAttenuation: false, vertexColors: true, transparent: true, opacity: 0.85 })));
}
const nebula = [];
[["rgba(140,70,255,.55)", -7, 4, -18, 16], ["rgba(240,90,180,.45)", 8, 7, -20, 18], ["rgba(90,60,200,.5)", 2, -5, -16, 14], ["rgba(255,170,80,.35)", -4, 10, -22, 14]].forEach(([col, x, y, z, s]) => {
  const sp = sprite(col, s, 0.0); sp.position.set(x, y, z); scene.add(sp); nebula.push(sp);
});

// ---------- the rock and the figure ----------
const rock = new THREE.Group();
{
  const geo = new THREE.DodecahedronGeometry(1, 1); const p = geo.attributes.position;
  for (let i = 0; i < p.count; i++) { const y = p.getY(i); p.setY(i, y > 0.2 ? 0.25 : y * 1.4); p.setX(i, p.getX(i) * (1.15 + Math.sin(i) * 0.05)); p.setZ(i, p.getZ(i) * (1.15 + Math.cos(i * 1.7) * 0.05)); }
  geo.computeVertexNormals();
  const m = new THREE.Mesh(geo, new THREE.MeshStandardMaterial({ color: 0x2a1840, roughness: 0.9, flatShading: true }));
  m.position.y = -0.25; rock.add(m);
}
const runeRing = new THREE.Mesh(new THREE.TorusGeometry(0.85, 0.012, 6, 120), glow(0xf5c35a, 1.2));
runeRing.rotation.x = Math.PI / 2; runeRing.position.y = 0.012; rock.add(runeRing);
const runeRing2 = new THREE.Mesh(new THREE.TorusGeometry(0.65, 0.008, 6, 100), glow(0xf06bb4, 1.2));
runeRing2.rotation.x = Math.PI / 2; runeRing2.position.y = 0.012; rock.add(runeRing2);
scene.add(rock);
const hemi = new THREE.HemisphereLight(0x7a6ad0, 0x10061e, 0.5); scene.add(hemi);
const keyL = new THREE.PointLight(0xffd59a, 0, 8, 1.6); keyL.position.set(0.6, 2.4, 1.6); scene.add(keyL);
const coldL = new THREE.PointLight(0x6a7aff, 6, 8, 1.6); coldL.position.set(-1.2, 2.0, 1.4); scene.add(coldL);

// glowing silhouette: dark body, fresnel rim light (cool violet while lost, gold/rose once guided)
const figU = { base: { value: new THREE.Color(0x120a26) }, rimA: { value: new THREE.Color(0x7a7aff) }, rimB: { value: new THREE.Color(0xb98aff) }, power: { value: 1.6 }, gain: { value: 0.9 } };
const figMat = new THREE.ShaderMaterial({
  uniforms: figU,
  vertexShader: `varying vec3 vN; varying vec3 vV; varying float vY; void main(){ vec4 wp = modelMatrix * vec4(position,1.0); vec4 mv = viewMatrix * wp; vN = normalize(normalMatrix * normal); vV = normalize(-mv.xyz); vY = wp.y; gl_Position = projectionMatrix * mv; }`,
  fragmentShader: `uniform vec3 base; uniform vec3 rimA; uniform vec3 rimB; uniform float power; uniform float gain; varying vec3 vN; varying vec3 vV; varying float vY;
    void main(){ float f = pow(clamp(1.0 - dot(vN, vV), 0.0, 1.0), power); vec3 rim = mix(rimA, rimB, clamp(vY * 0.9, 0.0, 1.0));
      gl_FragColor = vec4(base + rim * f * gain * 1.8 + rim * 0.08 * gain, 1.0); }`,
});
const figure = new THREE.Group();
const head = new THREE.Mesh(new THREE.SphereGeometry(0.13, 24, 16), figMat); head.position.y = 1.02;
const headPivot = new THREE.Group(); headPivot.position.y = 0.86; head.position.y = 0.16; headPivot.add(head);
const body = new THREE.Mesh(new THREE.CylinderGeometry(0.1, 0.24, 0.62, 18), figMat); body.position.y = 0.54;
const hair = new THREE.Mesh(new THREE.SphereGeometry(0.135, 20, 12, 0, Math.PI * 2, 0, Math.PI * 0.6), figMat); hair.rotation.x = -0.4; hair.position.y = 0.16; headPivot.add(hair);
const legs = [-0.06, 0.06].map((x) => { const l = new THREE.Mesh(new THREE.CylinderGeometry(0.04, 0.04, 0.26, 8), figMat); l.position.set(x, 0.13, 0); return l; });
const arms = [-1, 1].map((s) => {
  const piv = new THREE.Group(); piv.position.set(s * 0.11, 0.78, 0);
  const a = new THREE.Mesh(new THREE.CylinderGeometry(0.03, 0.028, 0.34, 8), figMat); a.position.y = -0.17; piv.add(a);
  figure.add(piv); return piv;
});
figure.add(headPivot, body, ...legs);
const aura = sprite("rgba(255,170,90,.7)", 1.7, 0); aura.position.y = 0.6; aura.position.z = -0.25; figure.add(aura);
scene.add(figure);

// ---------- confusion threads ----------
const threads = new THREE.Group();
const threadMats = [];
for (let k = 0; k < 8; k++) {
  const pts = [];
  for (let i = 0; i < 9; i++) { const a = rnd() * Math.PI * 2, r = 0.45 + rnd() * 1.05; pts.push(new THREE.Vector3(Math.cos(a) * r, 0.15 + rnd() * 1.9, Math.sin(a) * r)); }
  const m = glow([0x7a5ac8, 0x5a6ad8, 0x9a4ab8][k % 3], 0.9);
  threadMats.push(m);
  threads.add(new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts, true), 220, 0.008, 5, true), m));
}
scene.add(threads);

// ---------- Ely spiral (unwinds from the threads) ----------
const spiralGeo = (() => {
  const pts = []; const turns = 5.5, N = 600;
  for (let i = 0; i <= N; i++) { const u = i / N, a = u * turns * Math.PI * 2, r = 0.12 + u * 2.05; pts.push(new THREE.Vector3(Math.cos(a) * r, Math.sin(a) * r, 0)); }
  const g = new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), 1400, 0.014, 5, false);
  const cols = []; const pos = g.attributes.position; const cA = new THREE.Color(0xffd27a), cB = new THREE.Color(0xf06bb4), cC = new THREE.Color(0xa678f0);
  for (let i = 0; i < pos.count; i++) { const r = Math.hypot(pos.getX(i), pos.getY(i)) / 2.2; const c = r < 0.5 ? cA.clone().lerp(cB, r * 2) : cB.clone().lerp(cC, (r - 0.5) * 2); cols.push(c.r * 0.75, c.g * 0.75, c.b * 0.75); }
  g.setAttribute("color", new THREE.Float32BufferAttribute(cols, 3)); return g;
})();
const spiral = new THREE.Mesh(spiralGeo, new THREE.MeshBasicMaterial({ vertexColors: true, transparent: true, blending: THREE.AdditiveBlending, depthWrite: false }));
spiral.position.set(0, 1.0, -1.2);
scene.add(spiral);
const halos = [0.95, 1.3, 1.7].map((r, i) => { const m = new THREE.Mesh(new THREE.TorusGeometry(r, 0.008, 6, 160), glow([0xffd27a, 0xf06bb4, 0xa678f0][i], 0.8)); m.position.copy(spiral.position); m.position.z -= 0.05; scene.add(m); return m; });
const burst = sprite("rgba(255,215,140,.95)", 1, 0); burst.position.set(0, 1.0, 0.2); scene.add(burst);
const spark = sprite("rgba(255,230,170,1)", 0.5, 0); scene.add(spark);

// ---------- emblems: tarot cards, armillary sphere, lotus ----------
const GOLD = (x, y0, y1) => { const g = x.createLinearGradient(0, y0, 0, y1); g.addColorStop(0, "#fff0b8"); g.addColorStop(0.45, "#f2c24f"); g.addColorStop(1, "#c98a22"); return g; };
function starPath(x, cx, cy, r1, r2, n) { x.beginPath(); for (let i = 0; i < n * 2; i++) { const r = i % 2 ? r2 : r1, a = (i / (n * 2)) * Math.PI * 2 - Math.PI / 2; i ? x.lineTo(cx + Math.cos(a) * r, cy + Math.sin(a) * r) : x.moveTo(cx + Math.cos(a) * r, cy + Math.sin(a) * r); } x.closePath(); }
function cardTex(kind) {
  const w = 320, h = 540, c = document.createElement("canvas"); c.width = w; c.height = h; const x = c.getContext("2d");
  const g = x.createLinearGradient(0, 0, w, h); g.addColorStop(0, "#2c0f5c"); g.addColorStop(1, "#13072e"); x.fillStyle = g; x.fillRect(0, 0, w, h);
  x.strokeStyle = GOLD(x, 0, h); x.fillStyle = GOLD(x, 0, h); x.lineWidth = 6; x.strokeRect(12, 12, w - 24, h - 24); x.lineWidth = 2; x.strokeRect(24, 24, w - 48, h - 48);
  const cx = w / 2, cy = h / 2; x.lineWidth = 4;
  if (kind === 0) { starPath(x, cx, cy, 85, 32, 8); x.stroke(); starPath(x, cx, cy, 46, 18, 8); x.fill(); }
  if (kind === 1) { x.beginPath(); x.arc(cx, cy, 44, 0, Math.PI * 2); x.fill(); for (let i = 0; i < 16; i++) { const a = i / 16 * Math.PI * 2; x.beginPath(); x.moveTo(cx + Math.cos(a) * 60, cy + Math.sin(a) * 60); x.lineTo(cx + Math.cos(a) * (i % 2 ? 95 : 120), cy + Math.sin(a) * (i % 2 ? 95 : 120)); x.stroke(); } }
  if (kind === 2) { x.beginPath(); x.arc(cx, cy, 70, 0, Math.PI * 2); x.fill(); x.globalCompositeOperation = "destination-out"; x.beginPath(); x.arc(cx + 30, cy - 12, 62, 0, Math.PI * 2); x.fill(); x.globalCompositeOperation = "source-over"; starPath(x, cx + 50, cy - 70, 20, 8, 5); x.fill(); }
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t;
}
const emblems = [];
function buildEmblems() {
  // tarot: a fan of three cards
  const cards = new THREE.Group();
  for (let i = 0; i < 3; i++) {
    const tex = cardTex(i);
    const m = new THREE.Mesh(new RoundedBoxGeometry(0.32, 0.54, 0.008, 2, 0.004), [0, 0, 0, 0, 0, 0].map((_, f) => f === 4 ? new THREE.MeshBasicMaterial({ map: tex }) : new THREE.MeshBasicMaterial({ color: 0xc98a22 })));
    m.position.set((i - 1) * 0.2, 0, -Math.abs(i - 1) * 0.02); m.rotation.z = (1 - i) * 0.28; cards.add(m);
  }
  cards.add(Object.assign(sprite("rgba(245,195,90,.7)", 1.4, 0.7), {}));
  // universal wisdom: armillary sphere
  const arm = new THREE.Group();
  [0, 1, 2].forEach((i) => { const r = new THREE.Mesh(new THREE.TorusGeometry(0.28 - i * 0.02, 0.012, 8, 90), glow([0xffd27a, 0xf06bb4, 0xa678f0][i], 1.4)); r.rotation.set(i * 1.0, i * 0.6, 0); arm.add(r); });
  const core = new THREE.Mesh(new THREE.OctahedronGeometry(0.08, 0), glow(0xfff0c0, 1.6)); arm.add(core, sprite("rgba(200,150,255,.7)", 1.2, 0.7));
  arm.userData.rings = arm.children.slice(0, 3);
  // spiritual practices: a lotus
  const lotus = new THREE.Group();
  for (let l = 0; l < 2; l++) for (let i = 0; i < 8; i++) {
    const p = new THREE.Mesh(new THREE.SphereGeometry(0.1, 12, 8), glow(l ? 0xffb0d8 : 0xf06bb4, l ? 1.2 : 0.9));
    p.scale.set(0.42, 1.0, 0.18); const a = (i / 8) * Math.PI * 2 + l * 0.39;
    p.position.set(Math.cos(a) * (0.1 - l * 0.03), 0.06 + l * 0.02, Math.sin(a) * (0.1 - l * 0.03)); p.rotation.set(0, -a, 0); p.rotateX(0.9 - l * 0.35);
    lotus.add(p);
  }
  lotus.add(new THREE.Mesh(new THREE.SphereGeometry(0.04, 10, 8), glow(0xffe08a, 1.8)), sprite("rgba(255,120,200,.7)", 1.2, 0.7));
  [[cards, T.tarot, [-0.58, 1.55, 0.5]], [arm, T.wisdom, [0.58, 1.6, 0.5]]].forEach(([g, t0, p]) => {
    g.userData.t0 = t0; g.userData.home = new THREE.Vector3(...p); g.visible = false; scene.add(g); emblems.push(g);
  });
}

// ---------- divine beam ----------
const beam = new THREE.Mesh(new THREE.CylinderGeometry(0.35, 0.9, 9, 40, 1, true), new THREE.ShaderMaterial({
  transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, side: THREE.DoubleSide, uniforms: { amt: { value: 0 } },
  vertexShader: `varying vec2 vUv; void main(){ vUv = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position,1.0); }`,
  fragmentShader: `uniform float amt; varying vec2 vUv; void main(){ float a = smoothstep(0.0, 0.2, vUv.y) * (1.0 - smoothstep(0.3, 0.75, vUv.y)); gl_FragColor = vec4(vec3(1.0, 0.85, 0.55) * a * amt, a * amt * 0.6); }`,
}));
beam.position.set(0, 4.4, 0); scene.add(beam);
const RN = 220, rain0 = new Float32Array(RN * 3);
for (let i = 0; i < RN; i++) { rain0[i * 3] = (rnd() - 0.5) * 1.4; rain0[i * 3 + 1] = rnd() * 6; rain0[i * 3 + 2] = (rnd() - 0.5) * 1.4; }
const rainGeo = new THREE.BufferGeometry(); rainGeo.setAttribute("position", new THREE.Float32BufferAttribute(new Float32Array(RN * 3), 3));
const dotTex = (() => { const c = document.createElement("canvas"); c.width = c.height = 32; const x = c.getContext("2d"); const g = x.createRadialGradient(16, 16, 0, 16, 16, 16); g.addColorStop(0, "rgba(255,255,255,1)"); g.addColorStop(1, "rgba(255,255,255,0)"); x.fillStyle = g; x.fillRect(0, 0, 32, 32); return new THREE.CanvasTexture(c); })();
const rainMat = new THREE.PointsMaterial({ map: dotTex, size: 0.05, color: 0xffd27a, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, opacity: 0 });
scene.add(new THREE.Points(rainGeo, rainMat));
// ambient motes around her (always)
const MN = 260, mote0 = new Float32Array(MN * 4);
for (let i = 0; i < MN; i++) { mote0[i * 4] = rnd() * Math.PI * 2; mote0[i * 4 + 1] = rnd() * 3.2; mote0[i * 4 + 2] = 0.6 + rnd() * 3.2; mote0[i * 4 + 3] = 0.05 + rnd() * 0.25; }
const moteGeo = new THREE.BufferGeometry(); moteGeo.setAttribute("position", new THREE.Float32BufferAttribute(new Float32Array(MN * 3), 3));
const moteMat = new THREE.PointsMaterial({ map: dotTex, size: 0.035, color: 0xb9a8ff, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, opacity: 0.7 });
scene.add(new THREE.Points(moteGeo, moteMat));

// ---------- crystal ball ----------
const ball = new THREE.Group();
const ballMat = new THREE.ShaderMaterial({
  transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, uniforms: { t: { value: 0 }, amt: { value: 1 } },
  vertexShader: `varying vec3 vN; varying vec3 vV; varying vec3 vP; void main(){ vec4 mv = modelViewMatrix * vec4(position,1.0); vN = normalize(normalMatrix * normal); vV = normalize(-mv.xyz); vP = position; gl_Position = projectionMatrix * mv; }`,
  fragmentShader: `uniform float t; uniform float amt; varying vec3 vN; varying vec3 vV; varying vec3 vP;
    void main(){ float f = pow(clamp(1.0 - dot(vN, vV), 0.0, 1.0), 2.2);
      float swirl = 0.5 + 0.5 * sin(atan(vP.y, vP.x) * 3.0 + t * 2.0 + length(vP.xy) * 12.0);
      vec3 rim = mix(vec3(0.65,0.45,1.0), vec3(1.0,0.45,0.75), swirl);
      vec3 inner = vec3(1.0, 0.8, 0.5) * (0.15 + 0.25 * swirl) * (1.0 - f);
      gl_FragColor = vec4((rim * f * 0.9 + inner * 0.6) * amt, (f * 0.8 + 0.1) * amt); }`,
});
ball.add(new THREE.Mesh(new THREE.SphereGeometry(0.26, 48, 32), ballMat));
const ballCore = sprite("rgba(255,200,130,.85)", 0.35, 0.7); ball.add(ballCore);
const stand = new THREE.Mesh(new THREE.TorusGeometry(0.16, 0.025, 10, 40), new THREE.MeshStandardMaterial({ color: 0xe2b04a, metalness: 0.8, roughness: 0.3, emissive: 0x6a4a10, emissiveIntensity: 0.6 }));
stand.rotation.x = Math.PI / 2; stand.position.y = -0.25; ball.add(stand);
ball.position.set(0, 0.95, 0.75); ball.visible = false; scene.add(ball);


// ---------- Christmas: snow, a tree of light, a clarity star, a gift ----------
const SN = 1100, snow0 = new Float32Array(SN * 4);
for (let i = 0; i < SN; i++) { snow0[i * 4] = (rnd() - 0.5) * 12; snow0[i * 4 + 1] = rnd() * 10 - 2; snow0[i * 4 + 2] = -7 + rnd() * 11; snow0[i * 4 + 3] = 0.25 + rnd() * 0.4; }
const snowGeo = new THREE.BufferGeometry(); snowGeo.setAttribute("position", new THREE.Float32BufferAttribute(new Float32Array(SN * 3), 3));
const snowMat = new THREE.PointsMaterial({ map: dotTex, size: 0.05, color: 0xf2ecff, transparent: true, depthWrite: false, opacity: 0.85 });
scene.add(new THREE.Points(snowGeo, snowMat));
const tree = new THREE.Group();
const bulbs = [];
{
  const cols = [0xffd27a, 0xf06bb4, 0xa678f0, 0xfff3d6];
  for (let i = 0; i < 70; i++) {
    const u = i / 70, a = u * Math.PI * 2 * 6, r = (1 - u) * 0.42, y = u * 1.35;
    const m = new THREE.Mesh(new THREE.SphereGeometry(0.022, 8, 6), new THREE.MeshBasicMaterial({ color: cols[i % 4] }));
    m.position.set(Math.cos(a) * r, y, Math.sin(a) * r); tree.add(m); bulbs.push({ m, c: new THREE.Color(cols[i % 4]), ph: rnd() * 6 });
  }
  const garl = []; for (let i = 0; i <= 200; i++) { const u = i / 200, a = u * Math.PI * 2 * 6, r = (1 - u) * 0.42; garl.push(new THREE.Vector3(Math.cos(a) * r, u * 1.35, Math.sin(a) * r)); }
  tree.add(new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(garl), 400, 0.006, 4, false), glow(0xffd27a, 0.7)));
  const top = new THREE.Mesh(new THREE.OctahedronGeometry(0.07, 0), glow(0xfff0c0, 1.6)); top.position.y = 1.42; tree.add(top);
  const tg = sprite("rgba(255,210,120,.9)", 0.6, 0.9); tg.position.y = 1.42; tree.add(tg); tree.userData.top = tg;
}
tree.position.set(0.72, 0.02, -0.38);
scene.add(tree);
const flare = new THREE.Group();
const flareCore = sprite("rgba(255,240,200,1)", 1, 0); flare.add(flareCore);
const flareRays = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), new THREE.ShaderMaterial({ transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, uniforms: { amt: { value: 0 }, t: { value: 0 } },
  vertexShader: `varying vec2 vUv; void main(){ vUv = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position,1.0); }`,
  fragmentShader: `uniform float amt; uniform float t; varying vec2 vUv; void main(){ vec2 p = vUv - 0.5; float r = length(p); float a = atan(p.y, p.x);
    float rays = pow(abs(cos(a * 4.0 + t * 0.3)), 30.0) + 0.6 * pow(abs(cos(a * 4.0 + 0.785 + t * 0.3)), 60.0);
    float v = (rays * smoothstep(0.5, 0.0, r) + smoothstep(0.12, 0.0, r)) * amt; gl_FragColor = vec4(vec3(1.0, 0.86, 0.6) * v, v); }` }));
flare.add(flareRays); flare.position.set(0, 2.25, -0.3); scene.add(flare);
const gift = new THREE.Group();
const lid = new THREE.Group();
const giftLight = new THREE.PointLight(0xffd27a, 0, 3, 1.6);
const giftGlow = sprite("rgba(255,215,140,.95)", 1, 0);
const giftBeam = new THREE.Mesh(new THREE.CylinderGeometry(0.12, 0.3, 2.2, 32, 1, true), new THREE.ShaderMaterial({ transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, side: THREE.DoubleSide, uniforms: { amt: { value: 0 } },
  vertexShader: `varying vec2 vUv; void main(){ vUv = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position,1.0); }`,
  fragmentShader: `uniform float amt; varying vec2 vUv; void main(){ float a = (1.0 - vUv.y) * smoothstep(0.0, 0.08, vUv.y) ; gl_FragColor = vec4(vec3(1.0, 0.82, 0.5) * a * amt, a * amt * 0.7); }` }));
const giftSparks = [];
{
  const S = 0.34, boxM = new THREE.MeshStandardMaterial({ color: 0xa3164a, roughness: 0.35, metalness: 0.2, emissive: 0x3a0418, emissiveIntensity: 0.5 });
  const ribM = new THREE.MeshStandardMaterial({ color: 0xf5c35a, roughness: 0.25, metalness: 0.7, emissive: 0x6a4a10, emissiveIntensity: 0.6 });
  const box = new THREE.Mesh(new RoundedBoxGeometry(S, S * 0.8, S, 3, 0.02), boxM); box.position.y = S * 0.4;
  const r1 = new THREE.Mesh(new THREE.BoxGeometry(S * 1.01, S * 0.81, S * 0.14), ribM); r1.position.y = S * 0.4;
  const r2 = r1.clone(); r2.rotation.y = Math.PI / 2;
  const lidSlab = new THREE.Mesh(new RoundedBoxGeometry(S * 1.08, S * 0.18, S * 1.08, 3, 0.02), boxM);
  const lr1 = new THREE.Mesh(new THREE.BoxGeometry(S * 1.09, S * 0.19, S * 0.14), ribM); const lr2 = lr1.clone(); lr2.rotation.y = Math.PI / 2;
  const bowA = new THREE.Mesh(new THREE.TorusGeometry(0.05, 0.016, 8, 20), ribM); bowA.position.set(-0.04, 0.08, 0); bowA.rotation.set(0, Math.PI / 2, 0.6);
  const bowB = bowA.clone(); bowB.position.x = 0.04; bowB.rotation.z = -0.6;
  lid.add(lidSlab, lr1, lr2, bowA, bowB); lid.position.y = S * 0.8 + S * 0.09;
  giftGlow.position.y = S * 0.85; giftLight.position.y = S * 0.9; giftBeam.position.y = S * 0.8 + 1.1;
  gift.add(box, r1, r2, lid, giftGlow, giftLight, giftBeam);
  for (let k = 0; k < 40; k++) { const sp = sprite(k % 3 ? "rgba(255,215,120,.95)" : "rgba(240,120,200,.95)", 0.05 + rnd() * 0.06, 0); gift.add(sp); giftSparks.push({ sp, a: rnd() * Math.PI * 2, v: 0.4 + rnd() * 0.9, h: 0.6 + rnd() * 1.6 }); }
}
gift.position.set(0, 0.0, 0.85); gift.visible = false;
scene.add(gift);

// ---------- camera ----------
const CAM = [
  [0.0, [0.55, 1.45, 4.1], [0.15, 0.85, 0]],
  [2.7, [-0.6, 1.25, 3.5], [0.1, 0.85, 0]],
  [6.6, [-0.5, 1.3, 3.6], [0.1, 0.85, 0]],
  [10.1, [0.0, 3.4, 10.5], [0, 0.6, 0]],
  [10.4, [0.0, 3.3, 10.2], [0, 0.6, 0]],
  [11.5, [0.0, 1.45, 5.0], [0, 1.15, 0]],
  [12.2, [0.3, 1.5, 4.9], [0, 1.2, 0]],
  [15.2, [-0.4, 1.6, 4.7], [0, 1.25, 0]],
  [16.2, [0.0, 2.6, 5.6], [0, 1.6, 0]],
  [18.6, [0.0, 3.0, 5.4], [0, 1.8, 0]],
  [19.5, [0.0, 2.0, 5.6], [0, 2.0, 0]],
  [20.3, [0.0, 1.9, 5.4], [0, 1.9, 0]],
  [21.2, [0.0, 1.0, 3.9], [0, 0.6, 0.4]],
  [22.9, [0.0, 1.05, 3.6], [0, 0.62, 0.4]],
  [23.4, [0.0, 1.25, 9.2], [0, 0.7, 0]],
  [29.5, [0.0, 1.3, 8.4], [0, 0.7, 0]],
];
const camPos = track(CAM.map(([t, p]) => [t, p]));
const camTgt = track(CAM.map(([t, , g]) => [t, g]));
const tmp = new THREE.Vector3();
const labels = Array.from(document.querySelectorAll("[data-emblem]"));

function renderAt(t) {
  const lit = ss(T.ask - 0.05, T.ask + 0.6, t);               // world turns warm on "Ask Ely Tarot"
  const lonely = ss(T.alone, T.ask - 0.3, t) * (1 - lit);
  bgU.warm.value = lit;
  nebula.forEach((n, i) => { n.material.opacity = (0.12 + 0.55 * lit) * (0.85 + 0.15 * Math.sin(t * 0.6 + i)); n.position.x += 0; });
  bloom.strength = 0.6 + 0.2 * lit;
  // figure: cold and bowed, then warm and lifted
  figU.rimA.value.setRGB(lerp(0.42, 1.0, lit), lerp(0.42, 0.72, lit), lerp(1.0, 0.32, lit));
  figU.rimB.value.setRGB(lerp(0.62, 1.0, lit), lerp(0.48, 0.45, lit), lerp(1.0, 0.75, lit));
  figU.base.value.setRGB(lerp(0.06, 0.16, lit), lerp(0.04, 0.07, lit), lerp(0.14, 0.2, lit));
  figU.gain.value = lerp(0.75 - 0.3 * lonely, 1.25, lit);
  headPivot.rotation.x = lerp(0.42, -0.12, lit) + Math.sin(t * 0.9) * 0.02;
  arms[0].rotation.z = lerp(-0.12, -0.75, lit); arms[1].rotation.z = lerp(0.12, 0.75, lit);
  figure.position.y = 0.0 + lit * 0.04 + Math.sin(t * 1.2) * 0.01 * lit;
  aura.material.opacity = 0.5 * lit;
  keyL.intensity = 5 * lit; coldL.intensity = 6 * (1 - lit);
  runeRing.material.opacity = 0.25 + 0.75 * lit; runeRing2.material.opacity = 0.2 + 0.8 * lit;
  runeRing.rotation.z = t * 0.3; runeRing2.rotation.z = -t * 0.45;
  // threads: tangle tighter on "problem", fly apart on "Ask"
  const tight = ss(T.problem - 0.2, T.problem + 0.8, t);
  threads.rotation.y = t * 0.5 + tight * 0.6; threads.rotation.x = Math.sin(t * 0.7) * 0.12;
  const out = ss(T.ask, T.ask + 0.9, t);
  threads.scale.setScalar(lerp(1 - 0.18 * tight, 3.2, eo(out)));
  threadMats.forEach((m, i) => { m.opacity = (0.75 + 0.25 * Math.sin(t * 3 + i)) * (1 - out) * (1 - 0.3 * lonely); });
  threads.visible = out < 1;
  // spiral draws itself
  const draw = ss(T.ask + 0.1, T.ask + 1.6, t);
  spiral.geometry.setDrawRange(0, Math.floor((spiralGeo.index.count / 3) * draw) * 3);
  spiral.rotation.z = -t * 0.25; spiral.visible = draw > 0;
  spiral.scale.setScalar(0.72 + 0.02 * Math.sin(t * 2));
  halos.forEach((h, i) => { const k = ss(T.ask + 0.3 + i * 0.15, T.ask + 1.2 + i * 0.15, t); h.scale.setScalar(Math.max(0.0001, eo(k))); h.material.opacity = 0.45 * k; h.rotation.z = t * (0.2 + i * 0.1); });
  // spark falls into her, then the burst
  const sk = clamp((t - (T.ask - 0.55)) / 0.55);
  spark.visible = sk > 0 && sk < 1; spark.position.set(0, lerp(4.5, 1.0, sk * sk), 0.2); spark.material.opacity = 1;
  const b = clamp((t - T.ask) / 1.1);
  burst.material.opacity = b > 0 ? Math.pow(1 - b, 2) : 0; burst.scale.setScalar(0.5 + eo(b) * 9);
  // emblems orbit her
  emblems.forEach((g, i) => {
    const a = (t - g.userData.t0) / 0.6;
    g.visible = a > 0 && t < T.flash + 0.1;
    if (!g.visible) return;
    const h = g.userData.home;
    const leave = ss(T.brings, T.brings + 0.9, t);
    const ang = leave * 1.6 * (i === 1 ? -1 : 1);
    g.position.set(h.x * Math.cos(ang) - h.z * Math.sin(ang), h.y + Math.sin(t * 1.3 + i) * 0.05 + leave * 0.25, h.z * Math.cos(ang) + h.x * Math.sin(ang));
    g.scale.setScalar(Math.max(0.0001, 0.72 * backOut(a, 2) * (1 - leave)));
    g.rotation.y = i === 0 ? Math.sin(t * 0.8) * 0.4 : t * 0.6;
    if (g.userData.rings) g.userData.rings.forEach((r, j) => { r.rotation.y = t * (0.8 + j * 0.4); r.rotation.x = j + t * 0.3 * (j - 1); });
  });
  // divine beam and light rain
  const bm = ss(T.brings + 0.3, T.divine, t) * (1 - ss(T.closer + 0.6, T.closer + 1.3, t));
  beam.material.uniforms.amt.value = 0.3 * bm * (0.85 + 0.15 * Math.sin(t * 5));
  rainMat.opacity = 0.8 * bm;
  const rp = rainGeo.attributes.position;
  for (let i = 0; i < RN; i++) { let y = (rain0[i * 3 + 1] - t * 1.6) % 6; if (y < 0) y += 6; rp.setXYZ(i, rain0[i * 3] * (0.4 + y * 0.12), y, rain0[i * 3 + 2] * (0.4 + y * 0.12)); }
  rp.needsUpdate = true;
  const mp = moteGeo.attributes.position;
  for (let i = 0; i < MN; i++) { const a = mote0[i * 4] + t * mote0[i * 4 + 3]; mp.setXYZ(i, Math.cos(a) * mote0[i * 4 + 2], mote0[i * 4 + 1] + Math.sin(t * 0.5 + i) * 0.06, Math.sin(a) * mote0[i * 4 + 2]); }
  mp.needsUpdate = true;
  moteMat.color.setRGB(lerp(0.72, 1.0, lit), lerp(0.66, 0.82, lit), lerp(1.0, 0.5, lit));
  // crystal ball: appears for "closer than you think", camera dives in, white-gold flash
  const bk = ss(T.closer - 0.2, T.closer + 0.5, t);
  ball.visible = false;
  ball.scale.setScalar(Math.max(0.0001, backOut(bk, 1.6)));
  ball.position.y = 0.95 + Math.sin(t * 1.4) * 0.02;
  ballMat.uniforms.t.value = t; ballCore.material.opacity = 0.5 + 0.3 * ss(T.closer + 1, T.flash, t);
  ballCore.scale.setScalar(0.35 + 0.45 * ss(T.closer + 1.2, T.flash, t));
  // end card: figure glowing in front of the spiral, the three emblems circling again
  const c = ss(T.cta, T.cta + 1.0, t);
  if (t > T.flash) {
    emblems.forEach((g, i) => {
      g.visible = true; const a = t * 0.5 + i * (Math.PI * 2 / 3);
      g.position.set(Math.cos(a) * 0.95, 0.75 + Math.sin(a * 1.3) * 0.12, Math.sin(a) * 0.7);
      g.scale.setScalar(Math.max(0.0001, 0.55 * c)); g.rotation.y = t * 0.6;
    });
  }
  // snow
  const sp = snowGeo.attributes.position;
  for (let i = 0; i < SN; i++) { let y = (snow0[i * 4 + 1] + 2 - t * snow0[i * 4 + 3]) % 10; if (y < 0) y += 10; sp.setXYZ(i, snow0[i * 4] + Math.sin(t * 0.7 + i) * 0.12, y - 2, snow0[i * 4 + 2]); }
  sp.needsUpdate = true;
  // tree of light: faint twinkle while lost, full glow once guided
  bulbs.forEach((b) => { const k = (0.25 + 0.75 * lit) * (0.6 + 0.4 * Math.sin(t * 2.4 + b.ph)); b.m.material.color.copy(b.c).multiplyScalar(0.3 + 1.4 * k); });
  tree.userData.top.material.opacity = 0.25 + 0.7 * lit;
  // clarity: a star flare above her
  const fl = ss(T.clarity - 0.3, T.clarity + 0.3, t) * (1 - ss(T.gift - 0.2, T.gift + 0.5, t));
  flareCore.material.opacity = 0.65 * fl; flareCore.scale.setScalar(0.25 + 0.6 * fl); flareRays.material.uniforms.amt.value = fl * 0.55; flareRays.material.uniforms.t.value = t;
  flareRays.scale.setScalar(1.2 + 1.0 * fl); { const q = camPos(t); flareRays.lookAt(q[0], q[1], q[2]); }
  // the gift of guidance
  const gk = ss(T.gift - 0.1, T.gift + 0.5, t);
  gift.visible = gk > 0 && t < T.flash + 0.1;
  gift.scale.setScalar(Math.max(0.0001, 1.45 * backOut(gk, 1.8)));
  gift.rotation.y = 0.4 + Math.sin(t * 0.8) * 0.15;
  const op = ss(T.open, T.open + 0.6, t);
  lid.position.y = 0.34 * 0.8 + 0.34 * 0.09 + op * 0.32; lid.rotation.z = op * 0.55; lid.position.x = op * 0.12;
  giftLight.intensity = 2.5 * op; giftGlow.material.opacity = 0.6 * op * (0.85 + 0.15 * Math.sin(t * 6)); giftGlow.scale.setScalar(0.3 + 0.5 * op);
  giftBeam.material.uniforms.amt.value = 0.45 * op;
  giftSparks.forEach((g) => { const k = clamp((t - T.open - 0.1) / 1.4); const r = eo(k) * g.v * 0.35; g.sp.position.set(Math.cos(g.a + t) * r, 0.3 + eo(k) * g.h, Math.sin(g.a + t) * r); g.sp.material.opacity = k > 0 ? (1 - k) * 0.95 : 0; });
  const cp = camPos(t), ct = camTgt(t);
  camera.position.set(cp[0], cp[1], cp[2]); camera.lookAt(ct[0], ct[1], ct[2]); camera.updateMatrixWorld();
  labels.forEach((el) => {
    const g = emblems[+el.dataset.emblem];
    if (!g || !g.visible || t > T.brings + 0.8) { el.style.visibility = "hidden"; return; }
    tmp.copy(g.position); tmp.y -= 0.38; tmp.project(camera);
    el.style.visibility = "visible"; el.style.left = `${clamp(((tmp.x + 1) / 2) * W, 260, W - 260)}px`; el.style.top = `${((1 - tmp.y) / 2) * H}px`;
  });
  composer.render();
}

let built = false;
async function build() { await document.fonts.ready; buildEmblems(); built = true; renderAt(window.__hfThreeTime || 0); }
window.__hf = window.__hf || {};
window.__hf.buildReady = window.__hf.buildReady || {};
window.__hf.buildReady["ely-xmas-glow"] = build();
window.addEventListener("hf-seek", (e) => { if (built) renderAt(e.detail.time); });
window.__elyRender = (t) => renderAt(t); // local debugging only
