// Ely Tarot real-footage reels: the 3D light layer (three.js), rendered from HyperFrames time. Configured per reel by
// window.__FX = { snow, ask, reveal, gift, end, total } (seconds; null to skip). Drawn on black, screen-blended over the
// footage: snow or soft light motes, gold dust, the golden spiral burst on "ask", a gold-line card that flips on "reveal",
// gift sparkles, and the spiral + three glowing cards on the end card. Pure function of t.
import * as THREE from "three";
import { EffectComposer } from "three/addons/postprocessing/EffectComposer.js";
import { RenderPass } from "three/addons/postprocessing/RenderPass.js";
import { UnrealBloomPass } from "three/addons/postprocessing/UnrealBloomPass.js";
import { OutputPass } from "three/addons/postprocessing/OutputPass.js";

const W = 1080, H = 1920;
const FX = window.__FX || {};
const T = { ask: FX.ask ?? 99, reveal: FX.reveal ?? 99, gift: FX.gift ?? 99, end: FX.end ?? 99, total: FX.total ?? 30 };
const SNOW = FX.snow !== false;
let seed = 2512;
const rnd = () => ((seed = (seed * 16807) % 2147483647) / 2147483647);
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const lerp = (a, b, k) => a + (b - a) * k;
const ss = (a, b, t) => { const k = clamp((t - a) / (b - a)); return k * k * (3 - 2 * k); };
const eo = (k) => 1 - Math.pow(1 - clamp(k), 3);
const backOut = (k, s = 1.7) => { k = clamp(k) - 1; return k * k * ((s + 1) * k + s) + 1; };

const canvas = document.getElementById("fx");
const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, preserveDrawingBuffer: true });
renderer.setPixelRatio(1); renderer.setSize(W, H, false); renderer.setClearColor(0x000000, 1);
const scene = new THREE.Scene();
const camera = new THREE.PerspectiveCamera(40, W / H, 0.05, 100);
camera.position.set(0, 0, 6);
const composer = new EffectComposer(renderer);
composer.setPixelRatio(1); composer.setSize(W, H);
composer.addPass(new RenderPass(scene, camera));
composer.addPass(new UnrealBloomPass(new THREE.Vector2(W / 2, H / 2), 0.8, 0.55, 0.25));
composer.addPass(new OutputPass());

const add = (hex, k = 1) => new THREE.MeshBasicMaterial({ color: new THREE.Color(hex).multiplyScalar(k), transparent: true, blending: THREE.AdditiveBlending, depthWrite: false });
const dotTex = (() => { const c = document.createElement("canvas"); c.width = c.height = 64; const x = c.getContext("2d"); const g = x.createRadialGradient(32, 32, 0, 32, 32, 32); g.addColorStop(0, "rgba(255,255,255,1)"); g.addColorStop(0.3, "rgba(255,255,255,.6)"); g.addColorStop(1, "rgba(255,255,255,0)"); x.fillStyle = g; x.fillRect(0, 0, 64, 64); return new THREE.CanvasTexture(c); })();
function sprite(hex, size, op = 1) {
  const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: dotTex, color: hex, transparent: true, opacity: op, blending: THREE.AdditiveBlending, depthWrite: false }));
  s.scale.setScalar(size); return s;
}

// ---------- snow (always) ----------
const SN = 700, snow0 = new Float32Array(SN * 4);
for (let i = 0; i < SN; i++) { snow0[i * 4] = (rnd() - 0.5) * 6; snow0[i * 4 + 1] = rnd() * 9; snow0[i * 4 + 2] = -3 + rnd() * 6; snow0[i * 4 + 3] = 0.35 + rnd() * 0.5; }
const snowGeo = new THREE.BufferGeometry(); snowGeo.setAttribute("position", new THREE.Float32BufferAttribute(new Float32Array(SN * 3), 3));
const snowMat = new THREE.PointsMaterial({ map: dotTex, size: SNOW ? 0.05 : 0.03, color: SNOW ? 0xcfd6ff : 0xd8c8ff, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, opacity: 0.55 });
scene.add(new THREE.Points(snowGeo, snowMat));
// ---------- rising gold dust ----------
const DN = 260, dust0 = new Float32Array(DN * 4);
for (let i = 0; i < DN; i++) { dust0[i * 4] = (rnd() - 0.5) * 5; dust0[i * 4 + 1] = rnd() * 8; dust0[i * 4 + 2] = -2 + rnd() * 4; dust0[i * 4 + 3] = 0.1 + rnd() * 0.25; }
const dustGeo = new THREE.BufferGeometry(); dustGeo.setAttribute("position", new THREE.Float32BufferAttribute(new Float32Array(DN * 3), 3));
const dustMat = new THREE.PointsMaterial({ map: dotTex, size: 0.045, color: 0xffc66a, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, opacity: 0.4 });
scene.add(new THREE.Points(dustGeo, dustMat));

// ---------- Ely spiral (burst on "Ask", again behind the end card) ----------
function spiralMesh(k) {
  const pts = []; const turns = 5, N = 500;
  for (let i = 0; i <= N; i++) { const u = i / N, a = u * turns * Math.PI * 2, r = 0.1 + u * 1.9; pts.push(new THREE.Vector3(Math.cos(a) * r, Math.sin(a) * r, 0)); }
  const g = new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), 1200, 0.012, 5, false);
  const cols = []; const pos = g.attributes.position; const A = new THREE.Color(0xffd27a), B = new THREE.Color(0xf06bb4), C = new THREE.Color(0xa678f0);
  for (let i = 0; i < pos.count; i++) { const r = Math.hypot(pos.getX(i), pos.getY(i)) / 2; const c = r < 0.5 ? A.clone().lerp(B, r * 2) : B.clone().lerp(C, (r - 0.5) * 2); cols.push(c.r * k, c.g * k, c.b * k); }
  g.setAttribute("color", new THREE.Float32BufferAttribute(cols, 3));
  return new THREE.Mesh(g, new THREE.MeshBasicMaterial({ vertexColors: true, transparent: true, blending: THREE.AdditiveBlending, depthWrite: false }));
}
const burstSpiral = spiralMesh(1.0); burstSpiral.position.set(0, -0.2, 0); scene.add(burstSpiral);
const rings = [0.7, 1.15, 1.6].map((r, i) => { const m = new THREE.Mesh(new THREE.TorusGeometry(r, 0.01, 6, 160), add([0xffd27a, 0xf06bb4, 0xa678f0][i], 1.0)); scene.add(m); return m; });
const flash = sprite(0xffe2a8, 1, 0); flash.position.set(0, -0.2, 0.5); scene.add(flash);
const spark = sprite(0xfff0c8, 0.35, 0); scene.add(spark);
const endSpiral = spiralMesh(0.75); endSpiral.position.set(0, 0.15, -1.2); scene.add(endSpiral);

// ---------- gift sparkles ----------
const gift = new THREE.Group();
const giftParts = [];
for (let k = 0; k < 60; k++) { const s = sprite(k % 3 ? 0xffd27a : 0xf06bb4, 0.05 + rnd() * 0.07, 0); gift.add(s); giftParts.push({ s, a: rnd() * Math.PI * 2, v: 0.4 + rnd() * 1.2, h: 0.8 + rnd() * 2.6 }); }
const giftGlow = sprite(0xffd8a0, 1, 0); gift.add(giftGlow);
gift.position.set(0.12, -0.15, 0.5); scene.add(gift);

// ---------- end card: glowing gold-line tarot cards ----------
const cards = [];
function cardTex(kind) {
  const w = 320, h = 540, c = document.createElement("canvas"); c.width = w; c.height = h; const x = c.getContext("2d");
  x.fillStyle = "#000"; x.fillRect(0, 0, w, h);
  x.strokeStyle = "#ffcf73"; x.fillStyle = "#ffcf73"; x.lineWidth = 6; x.strokeRect(12, 12, w - 24, h - 24); x.lineWidth = 2; x.strokeRect(26, 26, w - 52, h - 52);
  const cx = w / 2, cy = h / 2; x.lineWidth = 4;
  const star = (r1, r2, n, ox = 0, oy = 0) => { x.beginPath(); for (let i = 0; i < n * 2; i++) { const r = i % 2 ? r2 : r1, a = (i / (n * 2)) * Math.PI * 2 - Math.PI / 2; const px = cx + ox + Math.cos(a) * r, py = cy + oy + Math.sin(a) * r; i ? x.lineTo(px, py) : x.moveTo(px, py); } x.closePath(); };
  if (kind === 0) { star(80, 30, 8); x.stroke(); star(40, 16, 8); x.fill(); }
  if (kind === 1) { x.beginPath(); x.arc(cx, cy, 42, 0, Math.PI * 2); x.fill(); for (let i = 0; i < 16; i++) { const a = i / 16 * Math.PI * 2; x.beginPath(); x.moveTo(cx + Math.cos(a) * 58, cy + Math.sin(a) * 58); x.lineTo(cx + Math.cos(a) * (i % 2 ? 92 : 115), cy + Math.sin(a) * (i % 2 ? 92 : 115)); x.stroke(); } }
  if (kind === 2) { for (const r of [100, 80]) { x.beginPath(); x.arc(cx, cy, r, 0, Math.PI * 2); x.stroke(); } for (let i = 0; i < 8; i++) { const a = i / 8 * Math.PI * 2; x.beginPath(); x.moveTo(cx + Math.cos(a) * 26, cy + Math.sin(a) * 26); x.lineTo(cx + Math.cos(a) * 80, cy + Math.sin(a) * 80); x.stroke(); } x.beginPath(); x.arc(cx, cy, 24, 0, Math.PI * 2); x.fill(); }
  return new THREE.CanvasTexture(c);
}
for (let i = 0; i < 3; i++) {
  const m = new THREE.Mesh(new THREE.PlaneGeometry(0.62, 1.05), new THREE.MeshBasicMaterial({ map: cardTex(i), transparent: true, blending: THREE.AdditiveBlending, depthWrite: false, side: THREE.DoubleSide }));
  scene.add(m); cards.push(m);
}


// ---------- reveal: one big gold-line card flips ----------
const revealCard = new THREE.Group();
const revealFront = new THREE.Mesh(new THREE.PlaneGeometry(1.15, 1.95), new THREE.MeshBasicMaterial({ map: cardTex(0), transparent: true, blending: THREE.AdditiveBlending, depthWrite: false }));
const revealBack = new THREE.Mesh(new THREE.PlaneGeometry(1.15, 1.95), new THREE.MeshBasicMaterial({ map: cardTex(2), transparent: true, blending: THREE.AdditiveBlending, depthWrite: false }));
revealBack.rotation.y = Math.PI; revealCard.add(revealFront, revealBack);
const revealGlow = sprite(0xffd8a0, 1, 0); revealCard.add(revealGlow);
revealCard.position.set(0, -0.3, 0.5); scene.add(revealCard);

function renderAt(t) {
  const sp = snowGeo.attributes.position;
  for (let i = 0; i < SN; i++) { let y = (snow0[i * 4 + 1] - t * snow0[i * 4 + 3] * (SNOW ? 1 : 0.15)) % 9; if (y < 0) y += 9; sp.setXYZ(i, snow0[i * 4] + Math.sin(t * 0.8 + i) * 0.1, y - 4.5, snow0[i * 4 + 2]); }
  sp.needsUpdate = true;
  const dp = dustGeo.attributes.position;
  for (let i = 0; i < DN; i++) { let y = (dust0[i * 4 + 1] + t * dust0[i * 4 + 3]) % 8; dp.setXYZ(i, dust0[i * 4] + Math.sin(t * 0.6 + i) * 0.15, y - 4, dust0[i * 4 + 2]); }
  dp.needsUpdate = true;
  const lit = ss(T.ask, T.ask + 0.8, t);
  dustMat.opacity = 0.3 + 0.35 * lit; snowMat.opacity = (SNOW ? 0.55 : 0.28) * (1 - 0.3 * ss(T.end, T.end + 1, t));

  // spark falls, burst, spiral unwinds in 3D (tilted disc), then fades off before the tarot shots
  const sk = clamp((t - (T.ask - 0.5)) / 0.5);
  spark.visible = sk > 0 && sk < 1; spark.position.set(0, lerp(3.4, -0.2, sk * sk), 0.5); spark.material.opacity = 1;
  const b = clamp((t - T.ask) / 1.0);
  flash.material.opacity = b > 0 ? 0.9 * Math.pow(1 - b, 2) : 0; flash.scale.setScalar(0.5 + eo(b) * 7);
  const draw = ss(T.ask + 0.05, T.ask + 1.2, t), away = ss(T.ask + 1.3, T.ask + 1.8, t);
  burstSpiral.geometry.setDrawRange(0, Math.floor((burstSpiral.geometry.index.count / 3) * draw) * 3);
  burstSpiral.visible = draw > 0 && away < 1;
  burstSpiral.rotation.set(lerp(1.15, 0.5, eo(draw)), 0, -t * 0.5);
  burstSpiral.material.opacity = 1 - away; burstSpiral.scale.setScalar(0.8 + 0.3 * eo(draw) + away * 0.6);
  rings.forEach((r, i) => { const k = ss(T.ask + 0.2 + i * 0.12, T.ask + 0.9 + i * 0.12, t); r.visible = k > 0 && away < 1; r.scale.setScalar(Math.max(0.0001, eo(k) * (1 + away))); r.material.opacity = 0.7 * k * (1 - away); r.position.copy(burstSpiral.position); r.rotation.set(burstSpiral.rotation.x, 0, t * (0.3 + i * 0.1)); });

  // reveal card: rises in face down, flips on T.reveal, glows, then drifts away
  const rv = clamp((t - (T.reveal - 0.9)) / 0.6), fl = clamp((t - T.reveal) / 0.6), rg = ss(T.reveal + 0.75, T.reveal + 1.0, t);
  revealCard.visible = rv > 0 && rg < 1;
  revealCard.scale.setScalar(Math.max(0.0001, 0.78 * backOut(rv, 1.5) * (1 + 0.4 * rg)));
  revealCard.rotation.set(0, Math.PI * (1 - eo(fl)) + Math.sin(t * 1.2) * 0.06, Math.sin(t * 0.9) * 0.03);
  revealCard.position.y = -0.3 + Math.sin(fl * Math.PI) * 0.12;
  revealFront.material.opacity = revealBack.material.opacity = 1 - rg;
  revealGlow.material.opacity = 0.7 * Math.sin(clamp(fl * 1.4) * Math.PI) ; revealGlow.scale.setScalar(1 + 3 * eo(fl));
  // gift sparkles
  const g = clamp((t - T.gift) / 1.5);
  gift.visible = g > 0 && g < 1;
  giftGlow.material.opacity = 0.8 * Math.sin(g * Math.PI); giftGlow.scale.setScalar(0.6 + 1.6 * eo(g));
  giftParts.forEach((p) => { const r = eo(g) * p.v * 0.6; p.s.position.set(Math.cos(p.a + t) * r, eo(g) * p.h, Math.sin(p.a + t) * r * 0.5); p.s.material.opacity = (1 - g) * 0.95; });

  // end card
  const e = ss(T.end, T.end + 1.0, t);
  endSpiral.visible = e > 0; endSpiral.geometry.setDrawRange(0, Math.floor((endSpiral.geometry.index.count / 3) * ss(T.end, T.end + 1.4, t)) * 3);
  endSpiral.rotation.z = -t * 0.3; endSpiral.material.opacity = 0.75 * e;
  cards.forEach((c, i) => {
    c.visible = e > 0;
    const a = t * 0.55 + i * (Math.PI * 2 / 3);
    c.position.set(Math.cos(a) * 1.25, -0.35 + Math.sin(a * 1.3) * 0.1, Math.sin(a) * 0.8);
    c.rotation.set(0, -a + Math.PI / 2, Math.sin(t + i) * 0.08);
    c.scale.setScalar(Math.max(0.0001, 0.8 * backOut(clamp((t - T.end - 0.2 - i * 0.15) / 0.6), 1.6)));
    c.material.opacity = 0.95 * e;
  });
  camera.position.set(Math.sin(t * 0.2) * 0.15, Math.cos(t * 0.17) * 0.1, 6);
  camera.lookAt(0, 0, 0);
  composer.render();
}

let built = false;
async function build() { built = true; renderAt(window.__hfThreeTime || 0); }
window.__hf = window.__hf || {};
window.__hf.buildReady = window.__hf.buildReady || {};
window.__hf.buildReady["ely-realfx"] = build();
window.addEventListener("hf-seek", (e) => { if (built) renderAt(e.detail.time); });
window.__elyRender = (t) => renderAt(t); // local debugging only
