// ZUREL reel 2, "Last seen": a stationary observer on a hilltop at blue hour watches a light aircraft cross the sky and
// fly into a cloud bank. The sensor display (sighting dots, track, last-seen tag) is drawn over the picture in SVG,
// projected from 3D every frame. Everything is a pure function of time t, drawn on hf-seek, so any frame renders the
// same on its own.
import * as THREE from "three";
import { RoundedBoxGeometry } from "three/addons/geometries/RoundedBoxGeometry.js";
import { EffectComposer } from "three/addons/postprocessing/EffectComposer.js";
import { RenderPass } from "three/addons/postprocessing/RenderPass.js";
import { UnrealBloomPass } from "three/addons/postprocessing/UnrealBloomPass.js";
import { OutputPass } from "three/addons/postprocessing/OutputPass.js";
import { ShaderPass } from "three/addons/postprocessing/ShaderPass.js";

const C = window.CT;                     // cues: words, lines {id: [s, e]}, end, T (named times)
const DUR = C.end, T = C.T;
const W = 1080, H = 1920;

// ---------------------------------------------------------------- helpers
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const ramp = (t, a, b) => clamp((t - a) / (b - a));
const smr = (x) => x * x * x * (x * (x * 6 - 15) + 10);
const ss = (t, a, b) => smr(ramp(t, a, b));
const lerp = (a, b, x) => a + (b - a) * x;
const hash = (i) => { const s = Math.sin(i * 127.1 + 311.7) * 43758.5453; return s - Math.floor(s); };
const bump = (t, a, b, e = .35) => ss(t, a, a + e) * (1 - ss(t, b - e, b));
const v3 = (x, y, z) => new THREE.Vector3(x, y, z);
const V = new THREE.Vector3(), V2 = new THREE.Vector3();
const BLUE = 0x73B7FF;
// eased key lists: [[t, {k: v}], ...] -> values at t (smootherstep between keys)
function kf(t, keys) {
  if (t <= keys[0][0]) return { ...keys[0][1] };
  for (let i = 0; i < keys.length - 1; i++) {
    const [a, p] = keys[i], [b, q] = keys[i + 1];
    if (t < b) { const u = smr(clamp((t - a) / Math.max(1e-4, b - a))); const r = {}; for (const k in p) r[k] = typeof p[k] === "number" && typeof q[k] === "number" ? lerp(p[k], q[k], u) : (u < .5 ? p[k] : q[k] ?? p[k]); return r; }
  }
  return { ...keys[keys.length - 1][1] };
}
// monotone cubic (Fritsch-Carlson) through [[t, v], ...]: smooth speed, never runs backwards
function mono(keys) {
  const n = keys.length, x = keys.map((k) => k[0]), y = keys.map((k) => k[1]);
  const d = [], m = new Array(n).fill(0);
  for (let i = 0; i < n - 1; i++) d.push((y[i + 1] - y[i]) / (x[i + 1] - x[i]));
  m[0] = d[0]; m[n - 1] = d[n - 2];
  for (let i = 1; i < n - 1; i++) m[i] = d[i - 1] * d[i] <= 0 ? 0 : (d[i - 1] + d[i]) / 2;
  for (let i = 0; i < n - 1; i++) {
    if (d[i] === 0) { m[i] = m[i + 1] = 0; continue; }
    const a = m[i] / d[i], b = m[i + 1] / d[i], s = a * a + b * b;
    if (s > 9) { const k = 3 / Math.sqrt(s); m[i] = k * a * d[i]; m[i + 1] = k * b * d[i]; }
  }
  return (t) => {
    if (t <= x[0]) return y[0] + m[0] * (t - x[0]);
    if (t >= x[n - 1]) return y[n - 1] + m[n - 1] * (t - x[n - 1]);
    let i = 0; while (t > x[i + 1]) i++;
    const h = x[i + 1] - x[i], s = (t - x[i]) / h, s2 = s * s, s3 = s2 * s;
    return (2 * s3 - 3 * s2 + 1) * y[i] + (s3 - 2 * s2 + s) * h * m[i] + (-2 * s3 + 3 * s2) * y[i + 1] + (s3 - s2) * h * m[i + 1];
  };
}

// ---------------------------------------------------------------- renderer, scene, post (scene -> bloom -> output -> grade)
const canvas = document.getElementById("gl");
const renderer = new THREE.WebGLRenderer({ canvas, antialias: false, powerPreference: "high-performance" });
renderer.setSize(W, H, false);
renderer.setPixelRatio(1);
renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.toneMappingExposure = 1.05;
const scene = new THREE.Scene();
const HZ = new THREE.Color(0x24324A);               // horizon haze colour (fog)
scene.fog = new THREE.FogExp2(HZ, .0042);
const NEAR = .02, FAR = 1200;
const camera = new THREE.PerspectiveCamera(40, W / H, NEAR, FAR);
scene.add(camera);

const composer = new EffectComposer(renderer, new THREE.WebGLRenderTarget(W, H, { type: THREE.HalfFloatType, samples: 4 }));
composer.setPixelRatio(1); composer.setSize(W, H);
composer.addPass(new RenderPass(scene, camera));
const bloom = new UnrealBloomPass(new THREE.Vector2(W, H), .55, .55, .82);
composer.addPass(bloom);
composer.addPass(new OutputPass());
const VS = "varying vec2 vUv; void main(){ vUv = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.); }";
const grade = new ShaderPass({
  uniforms: { tDiffuse: { value: null }, uTime: { value: 0 }, uVig: { value: .3 }, uFlash: { value: 0 }, uDark: { value: 0 }, uGrain: { value: .03 }, uRew: { value: 0 }, uScan: { value: 0 }, uMist: { value: 0 }, uMistV: { value: new THREE.Vector2(0, 0) } },
  vertexShader: VS,
  fragmentShader: `uniform sampler2D tDiffuse; uniform float uTime, uVig, uFlash, uDark, uGrain, uRew, uScan, uMist; uniform vec2 uMistV; varying vec2 vUv;
    float h(vec2 p){ return fract(sin(dot(p, vec2(12.9898, 78.233))) * 43758.5453); }
    float vn(vec2 p){ vec2 i = floor(p), f = fract(p); f = f * f * (3. - 2. * f);
      return mix(mix(h(i), h(i + vec2(1., 0.)), f.x), mix(h(i + vec2(0., 1.)), h(i + vec2(1., 1.)), f.x), f.y); }
    float fb(vec2 p){ return .5 * vn(p) + .3 * vn(p * 2.1 + 3.7) + .2 * vn(p * 4.3 + 9.1); }
    void main(){
      vec2 uv = vUv;
      // rewind: tape-style line jitter, a rolling band and a chroma split
      float band = smoothstep(.0, .02, abs(fract(uv.y * 1.3 + uTime * 2.7) - .5) - .44);
      uv.x += uRew * ((h(vec2(floor(uv.y * 240.), floor(uTime * 30.))) - .5) * .012 + band * .02);
      vec3 c;
      c.r = texture2D(tDiffuse, uv + vec2(uRew * .006, 0.)).r;
      c.g = texture2D(tDiffuse, uv).g;
      c.b = texture2D(tDiffuse, uv - vec2(uRew * .006, 0.)).b;
      float g = dot(c, vec3(.299, .587, .114));
      c = mix(c, vec3(g) * vec3(.9, .97, 1.08), uRew * .55);
      c += uRew * band * .06;
      // cloud mist when the camera is inside or at the edge of the cloud: drifting soft wisps
      if (uMist > 0.) {
        vec2 mp = vec2(vUv.x * 2.2, vUv.y * 3.6) + uMistV;
        float n = fb(mp) * .65 + fb(mp * 2.3 - uMistV * 1.7) * .35;
        float m = clamp(uMist * (.45 + .85 * n), 0., .92);
        c = mix(c, vec3(.5, .55, .66) * (.78 + .38 * n), m);
      }
      // sensor-view scanlines (very faint), only in the observer's view
      c *= 1. - uScan * .045 * step(.5, fract(vUv.y * 960.));
      vec2 q = vUv - .5; float r = dot(q, q);
      c *= 1. - r * uVig * 2.2;
      vec2 px = vUv * vec2(1080., 1920.);
      c += (h(floor(px * .5) + fract(uTime * 7.13) * 97.) - .5) * uGrain;
      c = mix(c, vec3(.85, .92, 1.), uFlash);
      c *= 1. - uDark;
      gl_FragColor = vec4(max(c, 0.), 1.);
    }`,
});
composer.addPass(grade);

// ---------------------------------------------------------------- lights: blue-hour sky fill, a low warm afterglow from the west, a cool moon key
const hemi = new THREE.HemisphereLight(0x7088AE, 0x0A0D12, .75);
scene.add(hemi);
const glowSun = new THREE.DirectionalLight(0xFFB07A, 1.5);
glowSun.position.set(-100, 14, -30);
scene.add(glowSun, glowSun.target);
const moon = new THREE.DirectionalLight(0xA9C1E8, .55);
moon.position.set(40, 80, 30);
scene.add(moon, moon.target);

// ---------------------------------------------------------------- materials and primitives
const clay = (c, o = {}) => new THREE.MeshStandardMaterial({ color: c, roughness: .6, metalness: 0, ...o });
const metal = (c, r = .35, o = {}) => new THREE.MeshStandardMaterial({ color: c, roughness: r, metalness: .85, ...o });
const glow = (c, o = {}) => new THREE.MeshBasicMaterial({ color: c, toneMapped: false, ...o });
let PARENT = scene;
const add = (m, parent) => { (parent || PARENT).add(m); return m; };
const mesh = (g, m, x = 0, y = 0, z = 0, o = {}) => { const k = add(new THREE.Mesh(g, m), o.parent); k.position.set(x, y, z); if (o.rx) k.rotation.x = o.rx; if (o.ry) k.rotation.y = o.ry; if (o.rz) k.rotation.z = o.rz; return k; };
const rbox = (w, h, d, m, x, y, z, r = .002, o = {}) => mesh(new RoundedBoxGeometry(w, h, d, 2, Math.min(r, w / 2.01, h / 2.01, d / 2.01)), m, x, y, z, o);
const cyl = (r1, r2, h, m, x, y, z, seg = 16, o = {}) => mesh(new THREE.CylinderGeometry(r1, r2, h, seg, 1, !!o.open), m, x, y, z, o);
// a cylinder between two points
function rod(a, b, r, m, parent) {
  const d = V.copy(b).sub(a), L = d.length();
  const k = add(new THREE.Mesh(new THREE.CylinderGeometry(r, r, L, 10), m), parent);
  k.position.copy(a).addScaledVector(d, .5);
  k.quaternion.setFromUnitVectors(v3(0, 1, 0), d.normalize());
  return k;
}
function cvs(w, h, draw) { const c = document.createElement("canvas"); c.width = w; c.height = h; const g = c.getContext("2d"); draw(g, w, h); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t; }
// soft round glow for lights
const GLOWTEX = cvs(128, 128, (g, w) => {
  const r = g.createRadialGradient(w / 2, w / 2, 0, w / 2, w / 2, w / 2);
  r.addColorStop(0, "rgba(255,255,255,1)"); r.addColorStop(.12, "rgba(255,255,255,.85)"); r.addColorStop(.35, "rgba(255,255,255,.22)"); r.addColorStop(1, "rgba(255,255,255,0)");
  g.fillStyle = r; g.fillRect(0, 0, w, w);
});
function glowSprite(color, size, parent) {
  const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: GLOWTEX, color, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, toneMapped: false, fog: false }));
  s.scale.set(size, size, 1);
  add(s, parent);
  return s;
}
// value noise and fbm (for the terrain and cloud puffs)
function vnoise(x, y) {
  const xi = Math.floor(x), yi = Math.floor(y), xf = x - xi, yf = y - yi;
  const hh = (a, b) => hash(a * 157.31 + b * 311.7);
  const u = xf * xf * (3 - 2 * xf), v = yf * yf * (3 - 2 * yf);
  return lerp(lerp(hh(xi, yi), hh(xi + 1, yi), u), lerp(hh(xi, yi + 1), hh(xi + 1, yi + 1), u), v);
}
function fbm(x, y, o = 5) { let a = 0, s = .5, f = 1; for (let i = 0; i < o; i++) { a += s * vnoise(x * f, y * f); f *= 2.03; s *= .5; } return a; }
