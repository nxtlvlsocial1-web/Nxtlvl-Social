// v12 (client: dark animations, not light ones): glowing points on a near-black stage.
// v11 (owner: "make some good brain animations yourself, not reuse the previous ones"): an original procedural 3D brain,
// ~40k soft points in warm rose and peach on the cream stage. Everything is a pure function of time (window.__BRAIN_CFG
// holds the cue times from build/generate.py): it renders on every HyperFrames seek ("hf-seek") and on GSAP updates.
import * as THREE from "./vendor/three.module.min.js";

const C = window.__BRAIN_CFG;
const W = 1080, H = 1920;
const canvas = document.getElementById("brain3d");
const renderer = new THREE.WebGLRenderer({ canvas, alpha: true, antialias: true, preserveDrawingBuffer: true });
renderer.setPixelRatio(1);
renderer.setSize(W, H, false);
renderer.setClearColor(0x000000, 0);
const scene = new THREE.Scene();
const camera = new THREE.PerspectiveCamera(30, W / H, 0.1, 50);
camera.position.set(0, 0, 7.6);
const group = new THREE.Group();
group.position.set(0, 0.42, 0);
scene.add(group);

// ---------- deterministic randomness ----------
function rng(seed) {
  return function () {
    seed |= 0; seed = (seed + 0x6d2b79f5) | 0;
    let t = Math.imul(seed ^ (seed >>> 15), 1 | seed);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}
const R = rng(20261218);
const clamp = (x, a, b) => Math.min(b, Math.max(a, x));
const smooth = (a, b, x) => { const t = clamp((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t); };
const easeOut = (x) => 1 - Math.pow(1 - clamp(x, 0, 1), 3);
const easeInOut = (x) => { x = clamp(x, 0, 1); return x < .5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2; };
function sphereDir() {
  const u = R() * 2 - 1, th = R() * Math.PI * 2, s = Math.sqrt(1 - u * u);
  return [s * Math.cos(th), u, s * Math.sin(th)];
}
// gyri: the zero lines of a sum of sines wind like the folds of a cortex
const FD = [];
for (let k = 0; k < 7; k++) { const d = sphereDir(); FD.push([d[0], d[1], d[2], 7.5 + R() * 5.5, R() * 6.28]); }
function foldField(x, y, z) {
  let g = 0;
  for (const [a, b, c, f, p] of FD) g += Math.sin((a * x + b * y + c * z) * f + p);
  return g / FD.length;
}

// ---------- the brain's points ----------
const P = [], S = [], COL = [], RND = [], TYP = [];
const ROSE = [0.86, 0.36, 0.47], PEACH = [0.98, 0.66, 0.62], DEEP = [0.70, 0.22, 0.36], TAUPE = [0.72, 0.52, 0.50];
const mix3 = (a, b, t) => [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t];
function push(p, col, type) {
  P.push(p[0], p[1], p[2]);
  const d = sphereDir(), r = 2.2 + R() * 2.6;                     // where it flies in from
  S.push(p[0] + d[0] * r, p[1] + d[1] * r + 0.6, p[2] + d[2] * r);
  COL.push(col[0], col[1], col[2]);
  RND.push(R(), R(), R(), R());
  TYP.push(type);
}
// cerebrum: two hemispheres (local axes: x lateral, y up, z front)
for (let i = 0; i < 34000; i++) {
  const s = i % 2 ? 1 : -1;
  const d = sphereDir();
  let x = d[0] * 0.47, y = d[1] * 0.6, z = d[2] * 1.0;
  if (d[0] * s < 0) x *= 0.5;                                     // flat medial face along the midline
  if (y < 0) y *= 0.72;                                           // flatter underside
  x *= 1 - 0.13 * Math.max(0, -z);                                // narrower occipital pole
  y *= 1 - 0.18 * smooth(0.45, 1.0, z);                           // lower frontal pole
  const lat = Math.max(0, d[0] * s);
  y -= 0.24 * Math.exp(-Math.pow((z - 0.08) / 0.36, 2)) * smooth(0.0, -0.55, d[1]) * (0.4 + 0.6 * lat);   // temporal lobe
  x += 0.05 * Math.exp(-Math.pow((z - 0.08) / 0.36, 2)) * smooth(0.0, -0.55, d[1]) * lat;
  // the lateral sulcus: a groove above the temporal lobe
  const syl = Math.exp(-Math.pow((y + 0.08 - 0.22 * (z - 0.1)) / 0.045, 2)) * smooth(-0.4, 0.1, z) * smooth(0.75, 0.3, z) * lat;
  let px = s * 0.3 + x, py = y, pz = z;
  const g = foldField(px * 1.4, py * 1.4, pz * 1.4);
  const sulc = Math.exp(-Math.pow(g / 0.17, 2));
  const k = 1 - 0.05 * sulc - 0.06 * syl;
  px = s * 0.3 + x * k; py = y * k; pz = z * k;
  const shade = 0.5 + 0.5 * Math.tanh(g * 3);
  let col = mix3([1.0, 0.80, 0.74], ROSE, 0.2 + 0.35 * shade);
  col = mix3(col, DEEP, Math.max(sulc, syl));
  push([px, py, pz], col, 0);
}
// cerebellum, with fine folia
for (let i = 0; i < 4200; i++) {
  const d = sphereDir();
  const p = [d[0] * 0.6, -0.5 + d[1] * 0.24, -0.66 + d[2] * 0.33];
  if (p[1] > -0.36) p[1] = -0.36 - (p[1] + 0.36) * 0.2;
  const band = 0.5 + 0.5 * Math.sin(p[1] * 95 + p[2] * 22);
  push(p, mix3(PEACH, DEEP, 0.25 + 0.55 * band), 1);
}
// brain stem
for (let i = 0; i < 1700; i++) {
  const u = R(), a = R() * Math.PI * 2, r = 0.13 - 0.03 * u;
  push([Math.cos(a) * r, -0.42 - u * 0.62, -0.28 - u * 0.12 + Math.sin(a) * r * 0.8], mix3(TAUPE, ROSE, 0.35), 2);
}
// the amygdalae: two small almond-shaped cores deep in the temporal lobes, seen only when they light up
const AMY = [[-0.43, -0.33, 0.2], [0.43, -0.33, 0.2]];
for (let i = 0; i < 1400; i++) {
  const c = AMY[i % 2], d = sphereDir(), r = Math.cbrt(R()) * 0.11;
  push([c[0] + d[0] * r * 0.8, c[1] + d[1] * r * 0.8, c[2] + d[2] * r * 1.3], [1.0, 0.42, 0.42], 3);
}

const geo = new THREE.BufferGeometry();
geo.setAttribute("position", new THREE.Float32BufferAttribute(P, 3));
geo.setAttribute("aStart", new THREE.Float32BufferAttribute(S, 3));
geo.setAttribute("aColor", new THREE.Float32BufferAttribute(COL, 3));
geo.setAttribute("aRnd", new THREE.Float32BufferAttribute(RND, 4));
geo.setAttribute("aType", new THREE.Float32BufferAttribute(TYP, 1));
const U = {
  uTime: { value: 0 }, uAssemble: { value: 0 }, uAmy: { value: 0 }, uPulse: { value: 0 },
  uWave: { value: 0 }, uWaveOn: { value: 0 }, uPfc: { value: 0 }, uPfcOff: { value: 0 }, uSpark: { value: 1 },
  uA1: { value: new THREE.Vector3(...AMY[0]) }, uA2: { value: new THREE.Vector3(...AMY[1]) },
  uProj: { value: H / (2 * Math.tan((30 * Math.PI) / 360)) }, uBg: { value: new THREE.Color(0.02, 0.02, 0.025) },
};
const mat = new THREE.ShaderMaterial({
  uniforms: U, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending,   // dark stage: the points glow
  vertexShader: `
    attribute vec3 aStart; attribute vec3 aColor; attribute vec4 aRnd; attribute float aType;
    uniform float uTime, uAssemble, uAmy, uPulse, uWave, uWaveOn, uPfc, uPfcOff, uSpark, uProj;
    uniform vec3 uA1, uA2, uBg;
    varying vec3 vCol; varying float vA;
    void main() {
      float k = clamp((uAssemble - aRnd.x * 0.45) / 0.55, 0.0, 1.0);
      k = 1.0 - pow(1.0 - k, 3.0);
      vec3 p = mix(aStart, position, k);
      vec3 col = aColor;
      float size = 4.6 + 2.2 * aRnd.z;
      float a = 0.92;
      float dA = min(distance(position, uA1), distance(position, uA2));
      // the amygdala glows coral and pulses
      float amy = uAmy * exp(-dA * dA / 0.03) * (0.7 + 0.3 * uPulse);
      col = mix(col, vec3(1.0, 0.33, 0.36), clamp(amy * 1.4, 0.0, 1.0));
      size *= 1.0 + 1.1 * amy;
      if (aType > 2.5) { a = uAmy * (0.55 + 0.45 * uPulse) + uWaveOn * 0.4; size *= 1.5; }
      // cortisol: an amber wave rolls out from the amygdala through the whole brain
      float inside = smoothstep(uWave, uWave - 0.35, dA);
      float band = exp(-pow((dA - uWave) / 0.09, 2.0));
      col = mix(col, vec3(1.0, 0.70, 0.24), uWaveOn * clamp(0.62 * inside + 0.55 * band, 0.0, 1.0));
      size *= 1.0 + 0.9 * band * uWaveOn;
      // the prefrontal cortex: glows aqua, then dims to grey
      float w = smoothstep(0.38, 0.82, position.z) * smoothstep(-0.3, 0.1, position.y);
      col = mix(col, vec3(0.38, 0.84, 0.86), w * uPfc * (1.0 - uPfcOff) * 0.9);
      size *= 1.0 + 0.45 * w * uPfc * (1.0 - uPfcOff);
      col = mix(col, vec3(0.30, 0.29, 0.36), w * uPfcOff * 0.92);
      a *= 1.0 - 0.5 * w * uPfcOff;
      // gold sparks firing across the cortex
      float tw = pow(max(0.0, sin(uTime * (1.5 + 2.5 * aRnd.y) + aRnd.w * 40.0)), 28.0) * step(0.93, aRnd.z) * uSpark * (1.0 - w * uPfcOff);
      col = mix(col, vec3(1.0, 0.80, 0.32), tw);
      size *= 1.0 + 1.6 * tw;
      vec4 mv = modelViewMatrix * vec4(p, 1.0);
      float depth = smoothstep(7.25, 8.1, -mv.z);                  // far side: fades into the haze
      col = mix(col, uBg, depth * 0.7);
      a *= mix(1.0, 0.1, depth) * mix(0.0, 1.0, smoothstep(0.0, 0.25, k));
      vCol = col; vA = a * (0.46 - 0.22 * clamp(amy, 0.0, 1.0));
      gl_PointSize = size * 1.2 * 7.6 / -mv.z;
      gl_Position = projectionMatrix * mv;
    }`,
  fragmentShader: `
    varying vec3 vCol; varying float vA;
    void main() {
      float d = length(gl_PointCoord - 0.5);
      float a = smoothstep(0.5, 0.18, d) * vA;
      if (a < 0.01) discard;
      gl_FragColor = vec4(vCol, a);
    }`,
});
const brain = new THREE.Points(geo, mat);
group.add(brain);

// ---------- particles drawn on the CPU: the two threat streams, cortisol droplets ----------
function cpuPoints(n, color, size) {
  const g = new THREE.BufferGeometry();
  g.setAttribute("position", new THREE.Float32BufferAttribute(new Float32Array(n * 3), 3));
  g.setAttribute("alpha", new THREE.Float32BufferAttribute(new Float32Array(n), 1));
  const m = new THREE.ShaderMaterial({
    transparent: true, depthWrite: false, depthTest: false,
    uniforms: { uCol: { value: new THREE.Color(...color) }, uSize: { value: size } },
    vertexShader: `attribute float alpha; varying float vA; uniform float uSize;
      void main() { vA = alpha; vec4 mv = modelViewMatrix * vec4(position, 1.0); gl_PointSize = uSize * 7.6 / -mv.z; gl_Position = projectionMatrix * mv; }`,
    fragmentShader: `uniform vec3 uCol; varying float vA;
      void main() { float d = length(gl_PointCoord - 0.5); float a = smoothstep(0.5, 0.1, d) * vA; if (a < 0.01) discard;
        vec3 c = mix(vec3(1.0), uCol, smoothstep(0.0, 0.35, d)); gl_FragColor = vec4(c, a); }`,
  });
  const pts = new THREE.Points(g, m);
  scene.add(pts);
  return { g, n, rnd: Array.from({ length: n }, () => [R(), R(), R(), R()]) };
}
const streams = cpuPoints(2 * 260, [0.93, 0.32, 0.43], 26);
const drops = cpuPoints(90, [1.0, 0.62, 0.18], 30);

function screenToWorld(sx, sy, depthZ) {
  const v = new THREE.Vector3((sx / W) * 2 - 1, -(sy / H) * 2 + 1, 0.5).unproject(camera);
  const dir = v.sub(camera.position).normalize();
  const t = (depthZ - camera.position.z) / dir.z;
  return camera.position.clone().add(dir.multiplyScalar(t));
}
function project(v) {
  const p = v.clone().project(camera);
  return [(p.x + 1) / 2 * W, (1 - p.y) / 2 * H];
}
const bez = (a, b, c, d, u) => {
  const m = 1 - u;
  return a.clone().multiplyScalar(m * m * m).add(b.clone().multiplyScalar(3 * m * m * u)).add(c.clone().multiplyScalar(3 * m * u * u)).add(d.clone().multiplyScalar(u * u * u));
};
const env = (t, a, b, fi, fo) => smooth(a, a + fi, t) * (1 - smooth(b - fo, b, t));

function renderAt(t) {
  U.uTime.value = t;
  U.uAssemble.value = clamp((t - C.T1) / 1.7, 0, 1);
  const spin = 1.5 * (1 - easeOut((t - C.T1) / 2.0));
  group.rotation.set(0.12 + 0.04 * Math.sin(t * 0.3), -Math.PI / 2 + 0.14 + 0.12 * Math.sin(t * 0.42) + spin, 0);
  group.updateMatrixWorld(true);
  // the amygdala: lit on "threat system" and "danger", faded once the cortisol has flooded out
  const amyOn = Math.max(env(t, C.tAmy, C.E1 + 0.5, 0.5, 0.5), env(t, C.T2 - 0.1, C.tPfc, 0.4, 0.8));
  U.uAmy.value = amyOn * (t > C.tc + 1.2 ? 0.55 : 1);
  U.uPulse.value = 0.5 + 0.5 * Math.sin(t * (t > C.T2 ? 11 : 6.5));
  U.uWave.value = 2.3 * easeOut((t - C.tc) / 1.7);
  U.uWaveOn.value = env(t, C.tc, C.tcEnd + 0.6, 0.15, 0.6);
  U.uPfc.value = smooth(C.tPfc, C.tPfc + 0.5, t);
  U.uPfcOff.value = easeInOut((t - C.tOff) / 0.9);
  U.uSpark.value = 1;
  // the amygdala nearest the camera, and the front of the brain, in screen pixels (for the labels' leader lines)
  const a1 = group.localToWorld(new THREE.Vector3(...AMY[0])), a2 = group.localToWorld(new THREE.Vector3(...AMY[1]));
  const amyW = a1.z > a2.z ? a1 : a2;
  const pfcW = group.localToWorld(new THREE.Vector3(amyW === a1 ? -0.4 : 0.4, 0.12, 0.74));
  const sa = project(amyW), sp = project(pfcW);
  document.querySelectorAll("polyline[data-anchor]").forEach((pl) => {
    const s = pl.dataset.anchor === "amy" ? sa : sp, lx = +pl.dataset.lx, ly = +pl.dataset.ly;
    pl.setAttribute("points", `${s[0].toFixed(0)},${s[1].toFixed(0)} ${(s[0] + (lx - s[0]) * 0.35).toFixed(0)},${ly} ${lx},${ly}`);
  });
  // two streams (the tiger, a parent's disappointment) pour from their chips into the amygdala
  {
    const pos = streams.g.attributes.position.array, al = streams.g.attributes.alpha.array;
    const on = env(t, C.tDanger, C.tDangerEnd, 0.3, 0.3);
    for (let i = 0; i < streams.n; i++) {
      const s = i % 2, [r0, r1, r2, r3] = streams.rnd[i];
      const start = Math.max(0, t - (C.tDanger + 0.25 + s * 0.45));
      const u = (start * (0.55 + 0.25 * r1) + r0) % 1;
      const P0 = screenToWorld(C.chips[s][0], C.chips[s][1], amyW.z + 0.4);
      const P3 = amyW;
      const P1 = P0.clone().add(new THREE.Vector3(0.3 + s * 0.2, -0.5, 0)), P2 = P3.clone().add(new THREE.Vector3(-0.6, 0.9, 0.2));
      const q = bez(P0, P1, P2, P3, u).add(new THREE.Vector3((r2 - 0.5) * 0.06, (r3 - 0.5) * 0.06, 0));
      pos[i * 3] = q.x; pos[i * 3 + 1] = q.y; pos[i * 3 + 2] = q.z;
      al[i] = start > 0 ? on * Math.sin(Math.PI * u) * 0.95 : 0;
    }
    streams.g.attributes.position.needsUpdate = true; streams.g.attributes.alpha.needsUpdate = true;
  }
  // cortisol: amber droplets burst out of the amygdala and drift up through the head
  {
    const pos = drops.g.attributes.position.array, al = drops.g.attributes.alpha.array;
    const on = env(t, C.tc, C.tcEnd + 0.6, 0.1, 0.6);
    for (let i = 0; i < drops.n; i++) {
      const [r0, r1, r2, r3] = drops.rnd[i];
      const lt = t - C.tc - r0 * 0.7;
      const k = easeOut(lt / 1.6);
      const th = r1 * Math.PI * 2, ph = (r2 - 0.5) * 2.2, rad = 0.25 + 1.05 * r3;
      const q = amyW.clone().add(new THREE.Vector3(Math.cos(th) * Math.cos(ph) * rad * k, Math.sin(ph) * rad * k * 0.8 + 0.25 * k + 0.12 * Math.max(0, lt), Math.sin(th) * rad * k * 0.6));
      pos[i * 3] = q.x; pos[i * 3 + 1] = q.y; pos[i * 3 + 2] = q.z;
      al[i] = lt > 0 ? on * (0.85 - 0.3 * r3) : 0;
    }
    drops.g.attributes.position.needsUpdate = true; drops.g.attributes.alpha.needsUpdate = true;
  }
  renderer.render(scene, camera);
}

window.__brainRender = renderAt;
window.addEventListener("hf-seek", (e) => renderAt(e.detail.time));
renderAt(window.__hfThreeTime || 0);
if (window.__brainReady) window.__brainReady();
