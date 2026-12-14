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


// ---------------------------------------------------------------- sky: blue-hour gradient, afterglow low in the west, faint stars high up
const SUNDIR = v3(-1, -.03, -.25).normalize();
const SKY = new THREE.Mesh(new THREE.SphereGeometry(900, 48, 24), new THREE.ShaderMaterial({
  side: THREE.BackSide, depthWrite: false, fog: false,
  uniforms: { uSun: { value: SUNDIR }, uHz: { value: HZ }, uTime: { value: 0 }, uStar: { value: 1 } },
  vertexShader: "varying vec3 vD; void main(){ vD = normalize(position); gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.); }",
  fragmentShader: `uniform vec3 uSun, uHz; uniform float uTime, uStar; varying vec3 vD;
    float h(vec2 p){ return fract(sin(dot(p, vec2(12.9898, 78.233))) * 43758.5453); }
    void main(){
      vec3 d = normalize(vD); float e = d.y;
      vec3 zen = vec3(.012, .03, .075), mid = vec3(.045, .085, .17), hor = vec3(.15, .2, .3);
      vec3 c = mix(hor, mid, smoothstep(0., .22, e));
      c = mix(c, zen, smoothstep(.18, .85, e));
      float a = max(dot(normalize(d.xz), normalize(uSun.xz)), 0.);
      float ee = max(e, 0.);
      c += vec3(.8, .42, .24) * pow(a, 3.) * exp(-ee * 9.) * .75;
      c += vec3(1., .66, .42) * pow(a, 18.) * exp(-ee * 22.) * .55;
      c += vec3(.25, .18, .3) * exp(-ee * 5.) * .18;                 // a violet band above the haze
      // stars
      vec2 sp = vec2(atan(d.z, d.x), asin(clamp(e, -1., 1.))) * 260.;
      vec2 cell = floor(sp); vec2 f = fract(sp) - .5;
      float r = h(cell);
      float star = step(.9965, r) * smoothstep(.14, .5, e) * smoothstep(.09, 0., length(f)) * (.6 + .4 * sin(uTime * (2. + r * 9.) + r * 40.));
      c += vec3(.8, .88, 1.) * star * 1.6 * uStar;
      c = mix(c, uHz, smoothstep(.02, -.04, e));
      gl_FragColor = vec4(c, 1.);
    }`,
}));
SKY.renderOrder = -10;
scene.add(SKY);

// the valley's towns (x, z, radius, brightness); the observer looks down the valley toward -z
const TOWNS = [{ x: -6, z: -74, r: 13, k: 1 }, { x: 24, z: -128, r: 18, k: 1.1 }, { x: -42, z: -168, r: 22, k: 1 }, { x: 9, z: -47, r: 5, k: .7 },
  { x: 62, z: -92, r: 12, k: .9 }, { x: -72, z: -62, r: 11, k: .8 }, { x: 70, z: -215, r: 20, k: .8 }, { x: -110, z: -250, r: 24, k: .7 },
  { x: -34, z: -34, r: 5, k: .6 }, { x: 36, z: -30, r: 5, k: .6 }, { x: -52, z: 4, r: 6, k: .5 }, { x: 48, z: 12, r: 5, k: .5 }];
// ---------------------------------------------------------------- terrain: the observer's hilltop, a valley, ridges on the horizon
function th(x, z) {
  const r = Math.hypot(x, z);
  const hill = -5.5 * (1 - Math.exp(-((r / 22) ** 2)));
  const ridge = (fbm(x * .008 + 3.1, z * .008 + 7.3, 5) * 2 - .75) * 15 * ss(r, 70, 230) + 5 * ss(r, 120, 420);
  const det = (fbm(x * .09, z * .09, 4) - .5) * 1.3 * ss(r, 2.5, 30);
  const knoll = (fbm(x * .7, z * .7, 3) - .5) * .05 * ss(r, .4, 2.5);
  return hill + ridge + det + knoll;
}
{
  const RINGS = 170, SEG = 240, pos = [], col = [], idx = [];
  const rOf = (i) => i === 0 ? 0 : .12 * Math.pow(1.051, i) - .1;
  for (let i = 0; i <= RINGS; i++) {
    const r = rOf(i);
    for (let j = 0; j < SEG; j++) {
      const a = j / SEG * Math.PI * 2, x = Math.cos(a) * r, z = Math.sin(a) * r, y = th(x, z);
      pos.push(x, y, z);
      const n = fbm(x * .3 + 9, z * .3 + 2, 3), k = clamp((n - .35) * 2.2);
      const c = new THREE.Color(0x0E1A1B).lerp(new THREE.Color(0x1C222B), k).multiplyScalar(.9 + .2 * hash(i * 977 + j));
      col.push(c.r, c.g, c.b);
    }
  }
  for (let i = 0; i < RINGS; i++) for (let j = 0; j < SEG; j++) {
    const a = i * SEG + j, b = i * SEG + (j + 1) % SEG, c = (i + 1) * SEG + j, d = (i + 1) * SEG + (j + 1) % SEG;
    idx.push(a, c, b, b, c, d);
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute("position", new THREE.Float32BufferAttribute(pos, 3));
  g.setAttribute("color", new THREE.Float32BufferAttribute(col, 3));
  g.setIndex(idx); g.computeVertexNormals();
  const tm = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: .96, metalness: 0 });
  tm.onBeforeCompile = (sh) => {
    sh.uniforms.uTowns = { value: TOWNS.map((c) => new THREE.Vector4(c.x, c.z, c.r, c.k)) };
    sh.vertexShader = "varying vec3 vWP;\n" + sh.vertexShader.replace("#include <begin_vertex>", "#include <begin_vertex>\n vWP = (modelMatrix * vec4(transformed, 1.)).xyz;");
    sh.fragmentShader = `varying vec3 vWP; uniform vec4 uTowns[${TOWNS.length}];
      float th1(vec2 p){ return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
      float tn(vec2 p){ vec2 i = floor(p), f = fract(p); f = f * f * (3. - 2. * f);
        return mix(mix(th1(i), th1(i + vec2(1., 0.)), f.x), mix(th1(i + vec2(0., 1.)), th1(i + vec2(1., 1.)), f.x), f.y); }
      float tf(vec2 p){ return .5 * tn(p) + .27 * tn(p * 2.03 + 5.1) + .15 * tn(p * 4.1 + 1.7) + .08 * tn(p * 8.3 + 9.2); }
      ` + sh.fragmentShader.replace("#include <color_fragment>", `#include <color_fragment>
      {
        vec2 p = vWP.xz; float r = length(p);
        // patchwork fields in the valley, hedgerows between them, furrows inside
        vec2 q = mat2(.866, -.5, .5, .866) * p + vec2(tf(p * .02) * 9.);
        vec2 cs = vec2(15., 9.5), cl = floor(q / cs), f = fract(q / cs);
        float hc = th1(cl);
        vec3 fc = mix(vec3(.052, .078, .062), vec3(.095, .098, .074), hc);
        if (hc > .72) fc = vec3(.078, .082, .098);                         // bare, ploughed
        if (hc < .16) fc = vec3(.11, .115, .1);                            // pale stubble
        float ed = min(min(f.x, 1. - f.x), min(f.y, 1. - f.y));
        fc *= mix(.42, 1., smoothstep(.0, .05, ed));
        fc *= .9 + .1 * sin((hc > .5 ? q.x : q.y) * 4.2);
        float fm = smoothstep(14., 30., r) * (1. - smoothstep(260., 380., r));
        // woods: dark, lumpy patches
        float w = tf(p * .028 + 3.);
        vec3 wc = vec3(.03, .045, .04) * (.75 + .5 * tn(p * .9));
        fc = mix(fc, wc, smoothstep(.56, .62, w));
        diffuseColor.rgb = mix(diffuseColor.rgb, fc * 2.3, fm);
        // the observer's hill: rough moonlit pasture, tussocks and bare patches, paths worn into it
        float hn = tf(p * 1.7), hb = tf(p * .23 + 7.);
        vec3 hl = mix(vec3(.055, .075, .07), vec3(.12, .13, .12), hn) * (.75 + .5 * hb);
        hl = mix(hl, vec3(.13, .125, .115), smoothstep(.62, .7, tf(p * .5 + 2.)) * .7);
        diffuseColor.rgb = mix(diffuseColor.rgb, hl * 2.5, 1. - smoothstep(16., 30., r));
      }`).replace("#include <emissivemap_fragment>", `#include <emissivemap_fragment>
      {
        // the towns light the ground around them (sodium orange), fading with distance from their centres
        for (int i = 0; i < ${TOWNS.length}; i++) {
          vec2 d = vWP.xz - uTowns[i].xy; float k = exp(-dot(d, d) / (uTowns[i].z * uTowns[i].z));
          totalEmissiveRadiance += vec3(1., .55, .22) * k * .055 * uTowns[i].w;
        }
        // moonlit grass on the observer's hilltop, so the crest under the camera is not a black slab
        float rr = length(vWP.xz);
        totalEmissiveRadiance += vec3(.045, .06, .075) * (.6 + .8 * tf(vWP.xz * 3.1)) * (1. - smoothstep(1.5, 9., rr));
      }`);
  };
  scene.add(new THREE.Mesh(g, tm));
}

// ---------------------------------------------------------------- the night valley: street grids and windows, a highway with moving cars,
// a river holding the sky, low mist, red warning lights on the far ridges
const TOWN = [];                                       // (kept for the old twinkle loop; the lights below twinkle in their shader)
const gy = (x, z) => th(x, z);
const LIGHTS = (() => {
  const P = [], C = [], S = [], F = [];
  const add = (x, y, z, c, s, ph) => { P.push(x, y, z); C.push(c.r, c.g, c.b); S.push(s); F.push(ph); };
  const sod = new THREE.Color(1, .62, .28), whi = new THREE.Color(1, .92, .78), win = new THREE.Color(1, .78, .45), led = new THREE.Color(.75, .85, 1);
  let n = 0;
  // towns: a rotated street grid, lamps along the streets, warm windows in between
  TOWNS.forEach((T0, ti) => {
    const rot = hash(ti * 9.1) * Math.PI, cr = Math.cos(rot), sr = Math.sin(rot), st = 3.2 + 1.4 * hash(ti * 3.3);
    const span = Math.ceil(T0.r * 1.6 / st);
    for (let i = -span; i <= span; i++) for (let j = -span; j <= span; j++) {
      for (let k = 0; k < 3; k++, n++) {
        const lx = i * st + (k === 1 ? st * .5 : 0), lz = j * st + (k === 2 ? st * .5 : 0);
        const dx = lx * cr - lz * sr, dz = lx * sr + lz * cr, d = Math.hypot(dx, dz) / T0.r;
        if (hash(n * 1.7 + ti) > Math.exp(-d * d * 1.6) * 1.15) continue;
        const x = T0.x + dx + (hash(n * 3.9) - .5) * .6, z = T0.z + dz + (hash(n * 5.1) - .5) * .6;
        const c = d < .35 && hash(n * 2.3) > .6 ? whi : hash(n * 7.7) > .85 ? led : sod;
        add(x, gy(x, z) + .25, z, c, .2 + .1 * hash(n * 4.4), hash(n * 6.6));
        // windows: dimmer and smaller, scattered between the lamps
        if (hash(n * 8.8) > .35) { const wx = x + (hash(n * 1.1) - .5) * st * .8, wz = z + (hash(n * 2.2) - .5) * st * .8; add(wx, gy(wx, wz) + .12, wz, win, .09, hash(n * 9.9) * 3 + 5); }
      }
    }
  });
  // houses dotted down the hill's lower slopes, all the way round
  for (let i = 0; i < 260; i++) {
    const a = hash(i * 21.7) * Math.PI * 2, r = 34 + 30 * hash(i * 23.9), x = Math.cos(a) * r, z = Math.sin(a) * r;
    add(x, gy(x, z) + .15, z, hash(i * 2.1) > .4 ? win : sod, .1 + .06 * hash(i * 3.3), hash(i * 4.9) * 3);
  }
  // farms: lone yard lights across the fields
  for (let i = 0; i < 700; i++) {
    const a = -Math.PI / 2 + (hash(i * 13.1) - .5) * (i < 300 ? 2.2 : 5.5), r = (i < 300 ? 32 : 20) + 300 * hash(i * 17.3) ** 1.5, x = Math.cos(a) * r, z = Math.sin(a) * r;
    add(x, gy(x, z) + .2, z, hash(i * 3.7) > .5 ? sod : whi, .16 + .08 * hash(i), hash(i * 5.5) * 3);
  }
  return { P, C, S, F };
})();
// roads (x, z control points): a highway down the valley and a county road; lamps every few units
const ROADS = [
  [[-150, -30], [-90, -48], [-40, -64], [-6, -74], [26, -96], [24, -128], [38, -175], [70, -215], [110, -280]],
  [[-6, -74], [-14, -108], [-42, -168], [-75, -215], [-110, -250]],
  [[9, -47], [-2, -60], [-6, -74]],
  [[24, -128], [62, -92], [110, -70]],
].map((pts) => new THREE.CatmullRomCurve3(pts.map(([x, z]) => v3(x, 0, z)), false, "centripetal"));
for (const R of ROADS) {
  const L = R.getLength();
  for (let d = 0; d < L; d += 2.6) {
    const p = R.getPointAt(d / L);
    const side = (Math.floor(d / 2.6) % 2 ? 1 : -1) * .5, tg = R.getTangentAt(d / L);
    const x = p.x - tg.z * side, z = p.z + tg.x * side;
    LIGHTS.P.push(x, gy(x, z) + .3, z); LIGHTS.C.push(1, .6, .26); LIGHTS.S.push(.17); LIGHTS.F.push(hash(d));
  }
}
const NCAR = 70;
const LMAT = new THREE.ShaderMaterial({
  transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, toneMapped: false,
  uniforms: { uT: { value: 0 }, uScale: { value: 2600 } },
  vertexShader: `attribute float aS, aF; attribute vec3 aC; uniform float uT, uScale; varying vec3 vC; varying float vA;
    void main(){ vec4 mv = modelViewMatrix * vec4(position, 1.); gl_Position = projectionMatrix * mv;
      float d = max(-mv.z, .1), px = aS * uScale / d; gl_PointSize = clamp(px, 1.7, 14.);
      float tw = aF > 4.5 ? step(.25, fract(aF * 3.1)) : .82 + .18 * sin(uT * (1.3 + aF * 2.) + aF * 37.);
      vA = tw * exp(-d * .0032) * clamp(px / 1.7, .3, 1.); vC = aC; }`,
  fragmentShader: `varying vec3 vC; varying float vA;
    void main(){ float r = length(gl_PointCoord - .5) * 2.; float a = exp(-r * r * 5.) + .35 * exp(-r * r * 1.2) * step(r, 1.);
      gl_FragColor = vec4(vC * a * vA * 1.6, 1.); }`,
});
const LGEO = new THREE.BufferGeometry();
{
  const n0 = LIGHTS.S.length, n = n0 + NCAR;
  const P = new Float32Array(n * 3), C = new Float32Array(n * 3), S = new Float32Array(n), F = new Float32Array(n);
  P.set(LIGHTS.P); C.set(LIGHTS.C); S.set(LIGHTS.S); F.set(LIGHTS.F);
  for (let i = 0; i < NCAR; i++) {
    const head = i % 2 === 0;                       // one way you see headlights, the other way taillights
    C.set(head ? [1, .97, .9] : [1, .16, .1], (n0 + i) * 3); S[n0 + i] = head ? .26 : .2; F[n0 + i] = 2 + hash(i);
  }
  LGEO.setAttribute("position", new THREE.BufferAttribute(P, 3));
  LGEO.setAttribute("aC", new THREE.BufferAttribute(C, 3));
  LGEO.setAttribute("aS", new THREE.BufferAttribute(S, 1));
  LGEO.setAttribute("aF", new THREE.BufferAttribute(F, 1));
  LGEO.userData.n0 = n0;
}
const VALLEY = new THREE.Points(LGEO, LMAT); VALLEY.renderOrder = 3; scene.add(VALLEY);
// the river: a ribbon on the valley floor that holds the sky (a cold sheen with the west's afterglow) and a few glints
const RIVER = (() => {
  const R = new THREE.CatmullRomCurve3([[-190, -120], [-120, -104], [-70, -98], [-34, -116], [4, -108], [44, -140], [90, -150], [160, -132]].map(([x, z]) => v3(x, 0, z)), false, "centripetal");
  const N = 260, pos = [], uv = [], idx = [];
  for (let i = 0; i <= N; i++) {
    const u = i / N, p = R.getPointAt(u), tg = R.getTangentAt(u), w = 2.2 + 1.6 * Math.sin(u * 17) ** 2;
    for (const sd of [-1, 1]) { const x = p.x - tg.z * w * sd, z = p.z + tg.x * w * sd; pos.push(x, gy(x, z) + .35, z); uv.push(u * 60, sd * .5 + .5); }
    if (i < N) { const a = i * 2; idx.push(a, a + 2, a + 1, a + 1, a + 2, a + 3); }
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute("position", new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute("uv", new THREE.Float32BufferAttribute(uv, 2)); g.setIndex(idx);
  const m = new THREE.ShaderMaterial({
    transparent: true, depthWrite: false, fog: false, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -8,
    uniforms: { uT: { value: 0 } },
    vertexShader: "varying vec2 vU; varying vec3 vW; void main(){ vU = uv; vec4 w = modelMatrix * vec4(position, 1.); vW = w.xyz; gl_Position = projectionMatrix * viewMatrix * w; }",
    fragmentShader: `uniform float uT; varying vec2 vU; varying vec3 vW;
      float h(vec2 p){ return fract(sin(dot(p, vec2(12.9898, 78.233))) * 43758.5453); }
      void main(){
        float edge = smoothstep(0., .25, vU.y) * smoothstep(1., .75, vU.y);
        float west = smoothstep(60., -160., vW.x);
        vec3 c = mix(vec3(.16, .21, .32), vec3(.5, .33, .26), west * .55);
        float rip = .75 + .25 * sin(vU.x * 9. + uT * 1.6 + sin(vU.x * 2.3) * 2.) * sin(vU.y * 13. - uT * .9);
        float gl = step(.985, h(floor(vec2(vU.x * 8., vU.y * 6.) + floor(uT * 3.)))) * .9;
        float d = length(vW - cameraPosition);
        gl_FragColor = vec4(c * rip + vec3(1., .85, .7) * gl, edge * .85 * exp(-d * .0028));
      }`,
  });
  const k = new THREE.Mesh(g, m); k.renderOrder = 2; scene.add(k);
  return m;
})();
// low mist lying in the valley: big soft sheets just above the floor, lit warm over the towns
const MIST = (() => {
  const tx = cvs(512, 512, (g, w) => {
    const im = g.createImageData(w, w);
    for (let y = 0; y < w; y++) for (let x = 0; x < w; x++) {
      const dx = x / w - .5, dy = y / w - .5, rr = Math.hypot(dx, dy) * 2;
      const n = fbm(x / 70, y / 70, 5), a = clamp(1 - rr) ** 1.5 * clamp((n - .3) * 1.8);
      const i = (y * w + x) * 4; im.data[i] = im.data[i + 1] = im.data[i + 2] = 255; im.data[i + 3] = 255 * a;
    }
    g.putImageData(im, 0, 0);
  });
  const out = [];
  [[-20, -90, 150, -3.8, .34], [30, -150, 200, -2.8, .3], [-70, -190, 220, -1.8, .26], [10, -60, 90, -4.6, .22], [80, -240, 240, -.5, .22]].forEach(([x, z, sz, y, a], i) => {
    const m = new THREE.MeshBasicMaterial({ map: tx, color: i % 2 ? 0x46506A : 0x5A5568, transparent: true, opacity: a, depthWrite: false, fog: true });
    const k = new THREE.Mesh(new THREE.PlaneGeometry(sz, sz * .6), m);
    k.rotation.set(-Math.PI / 2, 0, hash(i * 4.1) * 3); k.position.set(x, y, z); k.renderOrder = 4;
    scene.add(k); out.push(k);
  });
  return out;
})();
// red warning lights on masts along the far ridges (aviation obstruction lights), blinking slowly
const MASTS = [[-30, -300], [55, -330], [-95, -360], [120, -290], [5, -390]].map(([x, z], i) => {
  const s = glowSprite(0xFF2A1F, 3.2, scene); s.position.set(x, gy(x, z) + 5, z); s.material.fog = false; return [s, i * .37];
});
// per frame: cars along the roads, twinkle, the point size scale, the river, the mast blink
function placeWorld(t) {
  LMAT.uniforms.uT.value = t;
  LMAT.uniforms.uScale.value = H / (2 * Math.tan(camera.fov * Math.PI / 360));
  RIVER.uniforms.uT.value = t;
  const P = LGEO.attributes.position, n0 = LGEO.userData.n0;
  for (let i = 0; i < NCAR; i++) {
    const R = ROADS[i % 3 === 2 ? 1 : 0], L = R.getLength(), dir = i % 2 === 0 ? 1 : -1;
    const u = ((hash(i * 7.3) + dir * t * (3 + 1.5 * hash(i * 2.9)) / L) % 1 + 1) % 1;
    const p = R.getPointAt(u, V), tg = R.getTangentAt(u, V2), off = dir * .9;
    const x = p.x - tg.z * off, z = p.z + tg.x * off;
    P.setXYZ(n0 + i, x, gy(x, z) + .35, z);
  }
  P.needsUpdate = true;
  for (const [s, ph] of MASTS) s.material.opacity = ((t * .8 + ph) % 1) < .45 ? .95 : .08;
}

// ---------------------------------------------------------------- grass and rocks around the post (seen in the outside shots)
const GRASS = (() => {
  const N = 3200, blade = new THREE.BufferGeometry();
  blade.setAttribute("position", new THREE.Float32BufferAttribute([-.004, 0, 0, .004, 0, 0, 0, 1, 0], 3));
  blade.setAttribute("uv", new THREE.Float32BufferAttribute([0, 0, 1, 0, .5, 1], 2));
  blade.computeVertexNormals();
  const m = new THREE.MeshStandardMaterial({ color: 0x4A6058, emissive: 0x16222A, roughness: .9, side: THREE.DoubleSide });
  const uT = { value: 0 };
  m.onBeforeCompile = (sh) => {
    sh.uniforms.uT = uT;
    sh.vertexShader = "uniform float uT;\n" + sh.vertexShader.replace("#include <begin_vertex>",
      "#include <begin_vertex>\n vec4 ip = instanceMatrix * vec4(0.,0.,0.,1.); float sw = sin(uT * 2.1 + ip.x * 9. + ip.z * 7.) * .5 + sin(uT * 3.7 + ip.x * 23.) * .25; transformed.x += sw * .35 * uv.y * uv.y; transformed.z += sw * .15 * uv.y;");
  };
  const im = new THREE.InstancedMesh(blade, m, N);
  const M = new THREE.Matrix4(), Q = new THREE.Quaternion(), S = new THREE.Vector3();
  for (let i = 0; i < N; i++) {
    const a = hash(i * 1.37) * Math.PI * 2, r = .5 + 7 * hash(i * 4.41) ** 1.3;
    const x = Math.cos(a) * r, z = Math.sin(a) * r, h = .02 + .035 * hash(i * 9.1);
    Q.setFromEuler(new THREE.Euler((hash(i * 2.9) - .5) * .5, hash(i * 6.6) * Math.PI, (hash(i * 3.3) - .5) * .5));
    M.compose(v3(x, th(x, z) - .003, z), Q, S.set(1, h, 1));
    im.setMatrixAt(i, M);
  }
  scene.add(im);
  return uT;
})();
for (let i = 0; i < 26; i++) {
  const a = hash(i * 8.8) * Math.PI * 2, r = .35 + 5 * hash(i * 1.9), x = Math.cos(a) * r, z = Math.sin(a) * r, s = .02 + .07 * hash(i * 4.4);
  const k = mesh(new THREE.DodecahedronGeometry(s, 0), clay(0x56606B, { roughness: .9, flatShading: true }), x, th(x, z) + s * .2, z);
  k.scale.set(1, .55, 1.2); k.rotation.set(hash(i) * 3, hash(i * 2) * 3, 0);
}

// ---------------------------------------------------------------- the stationary observer: a sensor head on a pan-tilt mount, on a tripod
const OBS = new THREE.Group(); scene.add(OBS);
const EYE = v3(0, .3, 0);                              // the sensor's eye (the observer view is shot from here)
const PAN = new THREE.Group(), TILT = new THREE.Group();
let OBS_LED;
{
  PARENT = OBS;
  const dark = metal(0x3A4047, .45), matte = clay(0x262B31, { roughness: .8 }), white = clay(0xD6DADE, { roughness: .45 }), rubber = clay(0x15181B, { roughness: .9 });
  const top = v3(0, .165, 0);
  for (let k = 0; k < 3; k++) {
    const a = k / 3 * Math.PI * 2 + .4, f = v3(Math.cos(a) * .11, th(Math.cos(a) * .11, Math.sin(a) * .11), Math.sin(a) * .11);
    rod(top, f, .0042, dark);
    const mid = top.clone().lerp(f, .55);
    rod(mid, v3(0, .085, 0), .0022, dark);                      // spreader
    cyl(.007, .009, .008, rubber, f.x, f.y + .004, f.z);
  }
  cyl(.012, .012, .018, matte, 0, .165, 0);
  cyl(.0065, .0065, .1, dark, 0, .215, 0);                       // mast
  cyl(.017, .019, .012, matte, 0, .268, 0);                      // pan base
  OBS.add(PAN); PAN.position.set(0, .274, 0);
  PARENT = PAN;
  cyl(.02, .02, .006, dark, 0, 0, 0, 24);
  rbox(.008, .042, .022, dark, -.042, .022, 0, .003);           // yoke arms
  rbox(.008, .042, .022, dark, .042, .022, 0, .003);
  rbox(.092, .007, .024, dark, 0, .003, 0, .003);
  PAN.add(TILT); TILT.position.set(0, EYE.y - .274, 0);
  PARENT = TILT;
  rbox(.074, .046, .066, white, 0, 0, .004, .008);              // housing
  rbox(.078, .012, .07, matte, 0, .026, .002, .004);            // sun shield
  cyl(.017, .017, .02, matte, 0, 0, -.034, 28, { rx: Math.PI / 2 });          // lens barrel
  cyl(.0145, .0145, .002, new THREE.MeshStandardMaterial({ color: 0x0A1A2C, roughness: .05, metalness: .2, envMapIntensity: 1 }), 0, 0, -.0445, 28, { rx: Math.PI / 2 });
  cyl(.019, .017, .008, matte, 0, 0, -.046, 28, { rx: Math.PI / 2, open: true });
  rbox(.03, .02, .006, matte, .015, -.005, .038, .002);         // back panel
  OBS_LED = glowSprite(BLUE, .035, TILT); OBS_LED.position.set(-.022, .008, .039);
  mesh(new THREE.SphereGeometry(.0032, 10, 8), glow(BLUE), -.022, .008, .037);
  PARENT = OBS;
  // a field case on the ground, cabled to the mast
  rbox(.08, .045, .055, clay(0x3B4249, { roughness: .7 }), .16, th(.16, .07) + .022, .07, .006);
  rbox(.05, .006, .02, dark, .16, th(.16, .07) + .047, .07, .003);
  const cable = new THREE.CatmullRomCurve3([v3(.13, th(.13, .06) + .01, .06), v3(.07, th(.07, .03) + .002, .03), v3(.02, .02, .01), v3(.004, .12, 0), v3(.004, .2, 0)]);
  add(new THREE.Mesh(new THREE.TubeGeometry(cable, 30, .0022, 6), rubber));
  PARENT = scene;
}


// ---------------------------------------------------------------- the observer's fixed view, and points placed by where they sit in it
const POV = { fov: 40, pitch: 10.5 * Math.PI / 180, yaw: 0 };
const POVCAM = new THREE.PerspectiveCamera(POV.fov, W / H, NEAR, FAR);
POVCAM.position.copy(EYE); POVCAM.rotation.order = "YXZ"; POVCAM.rotation.set(POV.pitch, POV.yaw, 0);
POVCAM.updateMatrixWorld(); POVCAM.updateProjectionMatrix();
// screen pixel (sx, sy) in the observer view, at distance d from the eye -> world point
function scr(sx, sy, d) {
  const p = v3(sx / (W / 2) - 1, 1 - sy / (H / 2), .5).unproject(POVCAM);
  return p.sub(EYE).normalize().multiplyScalar(d).add(EYE);
}

// ---------------------------------------------------------------- the aircraft's flight: in from the lower right, up into the cloud bank,
// a hidden turn inside it, and out of its base heading down and toward the observer
const PATH = new THREE.CatmullRomCurve3([
  [1150, 1100, 44], [900, 990, 44], [760, 870, 45], [620, 760, 47], [470, 650, 51], [330, 600, 56], [245, 665, 57],
  [292, 780, 52], [360, 862, 45], [300, 950, 42], [220, 1030, 40], [120, 1120, 38],
].map(([x, y, d]) => scr(x, y, d)), false, "centripetal");
PATH.arcLengthDivisions = 2000;
const pathAt = (u, out = new THREE.Vector3()) => PATH.getPointAt(clamp(u, 0, 1), out);
const tanAt = (u, out = new THREE.Vector3()) => PATH.getTangentAt(clamp(u, 0, 1), out);


// ---------------------------------------------------------------- the cloud bank: soft lit puffs inside a few ellipsoid lobes
// lobes: [screen x, screen y, distance, rx, ry, rz] (placed by where they sit in the observer view)
const LOBES = [
  [440, 640, 53, 5.6, 3.2, 5.2], [262, 602, 56, 4.2, 3.0, 4.6], [600, 702, 50, 3.0, 2.2, 3.4], [420, 520, 57, 4.4, 2.5, 4.0],
  [150, 700, 55, 3.2, 2.3, 3.2], [330, 782, 52, 4.2, 1.7, 3.6], [520, 455, 60, 3.0, 2.0, 3.0], [770, 575, 59, 2.1, 1.5, 2.2],
  [55, 575, 58, 2.6, 1.9, 2.6], [690, 620, 56, 2.4, 1.9, 2.6],
].map(([x, y, d, rx, ry, rz]) => ({ c: scr(x, y, d), r: v3(rx, ry, rz) }));
const CLOUD = new THREE.Group(); scene.add(CLOUD);
const PUFF = [];
let CY0 = 1e9, CY1 = -1e9, CX = 0;
for (const L of LOBES) { CY0 = Math.min(CY0, L.c.y - L.r.y); CY1 = Math.max(CY1, L.c.y + L.r.y); CX += L.c.x / LOBES.length; }
{
  // four puff textures: a soft round falloff broken up by fbm, with a little internal shading
  const PT = [0, 1, 2, 3].map((k) => cvs(256, 256, (g, w) => {
    const im = g.createImageData(w, w);
    for (let y = 0; y < w; y++) for (let x = 0; x < w; x++) {
      const dx = (x - w / 2) / (w / 2), dy = (y - w / 2) / (w / 2), r = Math.hypot(dx, dy);
      const n = fbm(x / 38 + k * 17.3, y / 38 + k * 5.1, 5), n2 = fbm(x / 13 + k * 3.7, y / 13 + 9, 3);
      const a = clamp(1 - smr(clamp(r * (1.05 + (n - .5) * .9))), 0, 1) * clamp(.35 + n * 1.1) ;
      const sh = .78 + .22 * n2 - .12 * dy;                          // slightly darker toward the bottom of each puff
      const i = (y * w + x) * 4;
      im.data[i] = im.data[i + 1] = im.data[i + 2] = 255 * clamp(sh);
      im.data[i + 3] = 255 * a;
    }
    g.putImageData(im, 0, 0);
  }));
  const shadow = new THREE.Color(.13, .16, .23), lit = new THREE.Color(.6, .64, .76), warm = new THREE.Color(1, .6, .42), tmp = new THREE.Color();
  let n = 0;
  for (const L of LOBES) {
    const cnt = Math.round(10 + L.r.x * L.r.y * L.r.z * .45);
    for (let i = 0; i < cnt; i++, n++) {
      // a point inside the lobe, biased to its core
      let p;
      for (let tries = 0; tries < 20; tries++) {
        const q = v3(hash(n * 3.1 + tries) * 2 - 1, hash(n * 5.7 + tries) * 2 - 1, hash(n * 7.3 + tries) * 2 - 1);
        if (q.lengthSq() <= 1) { p = q.multiplyScalar(.8).multiply(L.r).add(L.c); break; }
      }
      if (!p) p = L.c.clone();
      const size = (1.9 + 2.6 * hash(n * 9.9)) * (.75 + .25 * Math.min(L.r.x, L.r.y) / 3);
      const light = .2 + .8 * smr(clamp((p.y - CY0) / (CY1 - CY0)));
      const west = clamp(.5 - (p.x - CX) / 14);
      tmp.copy(shadow).lerp(lit, light);
      tmp.r += warm.r * west * light * .36 + warm.r * (1 - light) * west * .1;
      tmp.g += warm.g * west * light * .36 + warm.g * (1 - light) * west * .1;
      tmp.b += warm.b * west * light * .36 + warm.b * (1 - light) * west * .1;
      const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: PT[n % 4], color: tmp.clone(), transparent: true, depthWrite: false, fog: true }));
      s.position.copy(p); s.scale.set(size, size, 1);
      s.material.rotation = hash(n * 4.2) * Math.PI * 2;
      CLOUD.add(s);
      PUFF.push({ s, a: .62 + .3 * hash(n * 6.1), rot: (hash(n * 8.3) - .5) * .05, size, ph: hash(n * 1.3) * 9, r0: s.material.rotation });
    }
  }
  // high thin layers far off, for depth
  for (let i = 0; i < 9; i++) {
    const p = scr(-200 + 1500 * hash(i * 2.7), 300 + 520 * hash(i * 3.9), 170 + 120 * hash(i * 5.5));
    const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: PT[i % 4], color: new THREE.Color(.36, .36, .48).lerp(warm, clamp(.5 - p.x / 220) * .4), transparent: true, depthWrite: false, fog: true }));
    s.position.copy(p); s.scale.set(45 + 40 * hash(i * 7.1), 5 + 4 * hash(i * 1.1), 1);
    CLOUD.add(s);
    PUFF.push({ s, a: .16 + .12 * hash(i * 4.4), rot: 0, size: 0, ph: 0, far: true });
  }
}
// how much of the cloud lies on the line from a to b (0 clear .. 1 hidden): chord length through each lobe
function occ(b, a = EYE) {
  let o = 0;
  for (const L of LOBES) {
    const ox = (a.x - L.c.x) / (L.r.x * .82), oy = (a.y - L.c.y) / (L.r.y * .82), oz = (a.z - L.c.z) / (L.r.z * .82);
    const dx = (b.x - a.x) / (L.r.x * .82), dy = (b.y - a.y) / (L.r.y * .82), dz = (b.z - a.z) / (L.r.z * .82);
    const A = dx * dx + dy * dy + dz * dz, B = 2 * (ox * dx + oy * dy + oz * dz), Cc = ox * ox + oy * oy + oz * oz - 1;
    const D = B * B - 4 * A * Cc; if (D <= 0) continue;
    const t0 = clamp((-B - Math.sqrt(D)) / (2 * A)), t1 = clamp((-B + Math.sqrt(D)) / (2 * A));
    o += (t1 - t0) * Math.sqrt(A);
  }
  return clamp(o * 1.4);
}
// where the line from a to b first enters the cloud (fraction 0..1 along it), or 1 if it never does
function occEntry(b, a = EYE) {
  let best = 1;
  for (const L of LOBES) {
    const ox = (a.x - L.c.x) / (L.r.x * .82), oy = (a.y - L.c.y) / (L.r.y * .82), oz = (a.z - L.c.z) / (L.r.z * .82);
    const dx = (b.x - a.x) / (L.r.x * .82), dy = (b.y - a.y) / (L.r.y * .82), dz = (b.z - a.z) / (L.r.z * .82);
    const A = dx * dx + dy * dy + dz * dz, B = 2 * (ox * dx + oy * dy + oz * dz), Cc = ox * ox + oy * oy + oz * oz - 1;
    const D = B * B - 4 * A * Cc; if (D <= 0) continue;
    const t0 = (-B - Math.sqrt(D)) / (2 * A);
    if (t0 >= 0 && t0 < best) best = t0;
  }
  return best;
}
function placeCloud(t, k) {
  // puffs right next to the camera fade out (the mist pass in the grade stands in for them), so a camera inside the
  // cloud still sees the aircraft a few metres away
  const cp = camera.position;
  for (const p of PUFF) {
    const near = p.far ? 1 : ss(p.s.position.distanceTo(cp) - p.size * .35, .5, 3.2);
    p.s.material.opacity = p.a * k * near;
    if (!p.far) { p.s.material.rotation = p.r0 + t * p.rot; const b = 1 + .025 * Math.sin(t * .5 + p.ph); p.s.scale.set(p.size * b, p.size * b, 1); }
  }
}
// how deep a point sits inside the cloud (0 outside .. 1 at a lobe's core)
function cloudDepth(c) {
  let d = 0;
  for (const L of LOBES) {
    const q = Math.hypot((c.x - L.c.x) / (L.r.x * .95), (c.y - L.c.y) / (L.r.y * .95), (c.z - L.c.z) / (L.r.z * .95));
    d = Math.max(d, 1 - q);
  }
  return clamp(d);
}


// ---------------------------------------------------------------- a generic high-wing light aircraft (nose to -z), with nav lights,
// and an x-ray "ghost" copy that draws through the cloud in the outside shots
const AC = new THREE.Group(); scene.add(AC);
const ACS = 1.6;                                     // wingspan about 1.4 units
AC.scale.setScalar(ACS);
AC.rotation.order = "YXZ";
const GHOST = new THREE.Group(); scene.add(GHOST);
GHOST.scale.setScalar(ACS); GHOST.rotation.order = "YXZ";
const GHOSTMAT = new THREE.MeshBasicMaterial({ color: 0x8EC5FF, transparent: true, opacity: 0, depthTest: false, depthWrite: false, toneMapped: false });
const GHOSTLINE = new THREE.LineBasicMaterial({ color: 0xDCEBFF, transparent: true, opacity: 0, depthTest: false, depthWrite: false, toneMapped: false });
let PROP;
{
  PARENT = AC;
  const body = clay(0xD9DDE2, { roughness: .42 }), stripe = clay(0x51606F, { roughness: .5 }), dark = clay(0x22272D, { roughness: .6 });
  const glass = new THREE.MeshStandardMaterial({ color: 0x0B1626, roughness: .08, metalness: .3 });
  const prof = [[0, .43], [.03, .425], [.05, .4], [.062, .33], [.067, .22], [.066, .08], [.06, -.06], [.045, -.2], [.027, -.34], [.014, -.42], [0, -.435]].map(([r, y]) => new THREE.Vector2(r, y));
  const fus = mesh(new THREE.LatheGeometry(prof, 24), body, 0, 0, 0, { rx: -Math.PI / 2 });
  fus.scale.set(1, 1, 1.12);                                         // a little taller than wide
  const band = mesh(new THREE.LatheGeometry(prof.slice(3, 9).map((p) => new THREE.Vector2(p.x * 1.012, p.y)), 24, Math.PI * .38, Math.PI * .24), stripe, 0, 0, 0, { rx: -Math.PI / 2 });
  band.scale.set(1, 1, 1.12);
  const can = mesh(new THREE.SphereGeometry(1, 20, 12), glass, 0, .045, -.17); can.scale.set(.052, .036, .11);
  // high wing, two halves with a little dihedral
  for (const s of [-1, 1]) {
    const w = rbox(.56, .014, .15, body, s * .285, .072, -.12, .006); w.rotation.z = s * .045;
    rbox(.06, .016, .152, stripe, s * .53, .084, -.12, .006).rotation.z = s * .045;     // tip caps
    rod(v3(s * .055, -.025, -.1), v3(s * .27, .066, -.115), .006, dark);              // struts
    // main gear
    rod(v3(s * .04, -.05, -.06), v3(s * .13, -.13, -.06), .006, dark);
    mesh(new THREE.CylinderGeometry(.028, .028, .02, 14), dark, s * .135, -.135, -.06, { rz: Math.PI / 2 });
  }
  rod(v3(0, -.04, -.33), v3(0, -.12, -.34), .005, dark);
  mesh(new THREE.CylinderGeometry(.022, .022, .016, 14), dark, 0, -.125, -.34, { rz: Math.PI / 2 });
  rbox(.4, .01, .09, body, 0, .012, .37, .004);                      // tailplane
  const fin = rbox(.012, .14, .11, body, 0, .085, .385, .004); fin.rotation.x = -.38;
  rbox(.014, .05, .06, stripe, 0, .14, .42, .004).rotation.x = -.38;
  mesh(new THREE.ConeGeometry(.026, .055, 16), dark, 0, 0, -.455, { rx: -Math.PI / 2 });   // spinner
  PROP = new THREE.Group(); AC.add(PROP); PROP.position.set(0, 0, -.44);
  PARENT = PROP;
  rbox(.32, .022, .006, dark, 0, 0, 0, .003);
  const disc = mesh(new THREE.CircleGeometry(.17, 32), new THREE.MeshBasicMaterial({ color: 0x9AA4B0, transparent: true, opacity: .12, depthWrite: false, side: THREE.DoubleSide }), 0, 0, -.004);
  PARENT = AC;
  // the ghost: every part as a faint fill and its edges
  AC.updateMatrixWorld(true);
  AC.traverse((o) => {
    if (!o.isMesh || o === disc) return;
    const m = new THREE.Matrix4().copy(AC.matrixWorld).invert().multiply(o.matrixWorld);
    const g = o.geometry.clone().applyMatrix4(m);
    const f = new THREE.Mesh(g, GHOSTMAT); f.renderOrder = 900; GHOST.add(f);
    const e = new THREE.LineSegments(new THREE.EdgesGeometry(g, 28), GHOSTLINE); e.renderOrder = 901; GHOST.add(e);
  });
  PARENT = scene;
}
const ACMATS = [...new Set((() => { const a = []; AC.traverse((o) => { if (o.isMesh && o.material !== GHOSTMAT) a.push(o.material); }); return a; })())].filter((m) => !m.transparent);
for (const m of ACMATS) m.transparent = true;
// nav lights: red left tip, green right tip, white tail; a red beacon on the fin; white strobes on the tips
const NAV = {
  red: glowSprite(0xFF3B30, .22, AC), green: glowSprite(0x35FF7A, .22, AC), tail: glowSprite(0xFFFFFF, .16, AC),
  bcn: glowSprite(0xFF2A1F, .3, AC), sL: glowSprite(0xFFFFFF, .42, AC), sR: glowSprite(0xFFFFFF, .42, AC),
};
NAV.red.position.set(-.565, .09, -.12); NAV.green.position.set(.565, .09, -.12); NAV.tail.position.set(0, .02, .44);
NAV.bcn.position.set(0, .165, .44); NAV.sL.position.set(-.565, .09, -.1); NAV.sR.position.set(.565, .09, -.1);
for (const k in NAV) NAV[k].renderOrder = 5;

// pose the aircraft at path position u (bank from the turn rate), plus the ghost
const YAW = (u) => { const t = tanAt(u, V2); return Math.atan2(-t.x, -t.z); };
function placeAircraft(t, u, vis, ghostA, lightO) {
  const p = pathAt(u, V), tg = tanAt(u, new THREE.Vector3());
  AC.position.copy(p);
  const yaw = Math.atan2(-tg.x, -tg.z), pitch = Math.asin(clamp(tg.y, -1, 1));
  let dy = YAW(u + .006) - YAW(u - .006); if (dy > Math.PI) dy -= 2 * Math.PI; if (dy < -Math.PI) dy += 2 * Math.PI;
  const bank = clamp(dy / .012 * .055, -.85, .85);
  AC.rotation.set(pitch, yaw, bank);
  PROP.rotation.z = t * 61;
  AC.visible = vis > .001;
  for (const m of ACMATS) m.opacity = vis;
  // lights fade inside the cloud (scatter), the beacon and strobes blink
  const o = lightO === undefined ? clamp(1 - occ(p) * 1.25) : lightO;
  const bl = (ph, per, w) => { const x = ((t + ph) % per) / per; return x < w ? 1 : 0; };
  NAV.red.material.opacity = NAV.green.material.opacity = NAV.tail.material.opacity = .95 * o * vis;
  NAV.bcn.material.opacity = bl(.1, 1.1, .12) * o * vis;
  const st = (bl(0, 1.4, .04) + bl(.12, 1.4, .04)) * o * vis;
  NAV.sL.material.opacity = NAV.sR.material.opacity = st;
  GHOST.position.copy(AC.position); GHOST.rotation.copy(AC.rotation);
  GHOST.visible = ghostA > .001;
  GHOSTMAT.opacity = .5 * ghostA; GHOSTLINE.opacity = .95 * ghostA;
  return o;
}


// ---------------------------------------------------------------- the aircraft's progress along its path, u(t)
// The hook shows the end of the story (hidden in the cloud), the rewind runs it backwards, then it plays forward.
// Slow motion where the voice holds on a moment: the first sighting ("that instant") and the exit from the cloud.
let U_EDGE = .3, U_IN = .32, U_OUT = .62;
{
  let prev = 0;
  for (let u = .1; u <= .5; u += .0005) { const o = occ(pathAt(u)); if (o > .2 && prev <= .2) { U_EDGE = u; } if (o >= .95) { U_IN = u; break; } prev = o; }
  let hid = false;
  for (let u = U_IN; u <= .95; u += .0005) { const o = occ(pathAt(u)); if (o >= .95) hid = true; if (hid && o <= .12) { U_OUT = u; break; } }
}
const U_HOOK = lerp(U_IN, U_OUT, .74);
const T_RW1 = T.rew + 1.3;                         // the rewind is done
const S_PRE = [T.s0, ...[0, 1, 2, 3, 4].map((i) => lerp(T.s1, T.s5, i / 4)), T.s5 + (T.s5 - T.s1) / 4 + .05, T.s7];
const S_POST = [T.newS, T.ret, T.old, T.pointed + .3];
const UF = mono([
  [T_RW1, -.03], [T.s0, .055], [T.s0 + .6, .063], [T.more, .098], [T.s1, .104],
  [T.s7, U_EDGE - .004], [T.cloud + .15, U_IN],
  [T.there - .55, U_OUT - .016], [T.there + 1.1, U_OUT + .008], [T.newS, U_OUT + .035],
  [T.pointed + .4, U_OUT + .13], [DUR, Math.min(1, U_OUT + .27)],
]);
function uAt(t) {
  if (t < T.rew) return U_HOOK + .003 * t;
  if (t < T_RW1) return lerp(U_HOOK + .003 * T.rew, -.03, smr(ramp(t, T.rew, T_RW1)));
  return UF(t);
}
const SG = [...S_PRE.map((t) => ({ t, u: uAt(t), pre: true })), ...S_POST.map((t) => ({ t, u: uAt(t), pre: false }))];
for (const s of SG) s.p = pathAt(s.u);
const LAST = SG[S_PRE.length - 1];                 // the last sighting before the cloud
const NPRE = S_PRE.length;

// ---------------------------------------------------------------- shots
// pov: the observer's fixed sensor view (the display beats). Everything else is a cinematic outside shot:
// pull   close on the aircraft hidden in the cloud, pulling out to the wide x-ray view ("It isn't")
// rwc    rewind: a camera locked beside the aircraft as it flies backwards out of the cloud
// obs    "Watch from one spot": an arc around the sensor head that pushes into its lens (and into the pov)
// inst   slow motion: the first sighting's marker hangs where it was taken while the aircraft flies on
// trk    a tracking shot alongside the aircraft, sightings dropping behind it into a track
// cin    chase from behind as it flies into the cloud and is swallowed by it
// w3     wide side view: the line of sight broken by the cloud
// mist   inside the cloud: the aircraft still flying through the mist
// brk    slow motion from below the cloud base: it breaks out
// head   over the sensor head's shoulder, tracking the aircraft on the closing line
// w4     the final wide pull-back: what the sensor saw, and the part it never saw
const SH = [
  { a: 0, b: T.isnt - .05, k: "pov" },
  { a: T.isnt - .05, b: T.rew, k: "pull" },
  { a: T.rew, b: T.watch - .05, k: "rwc" },
  { a: T.watch - .05, b: T.pov, k: "obs" },
  { a: T.pov, b: T.inst0 - .15, k: "pov" },
  { a: T.inst0 - .15, b: T.notgo - .15, k: "inst" },
  { a: T.notgo - .15, b: T.more, k: "pov" },
  { a: T.more, b: T.moving - .15, k: "trk" },
  { a: T.moving - .15, b: T.s7 - 1.3, k: "pov" },
  { a: T.s7 - 1.3, b: T.stop - .1, k: "cin" },
  { a: T.stop - .1, b: T.wst, k: "pov" },
  { a: T.wst, b: T.doesnt - .2, k: "w3" },
  { a: T.doesnt - .2, b: T.every, k: "mist" },
  { a: T.every, b: T.there - .45, k: "pov" },
  { a: T.there - .45, b: T.newS - .1, k: "brk" },
  { a: T.newS - .1, b: T.land - .2, k: "pov" },
  { a: T.land - .2, b: T.land + 2.1, k: "head" },
  { a: T.land + 2.1, b: DUR + 1, k: "w4" },
];
const shotAt = (t) => SH.find((s) => t >= s.a && t < s.b) || SH[SH.length - 1];
const Y = v3(0, 1, 0);
const POVDIR = v3(0, Math.sin(POV.pitch), -Math.cos(POV.pitch));
function lookAt(cam, p, l, fov, vy = 0) {
  cam.position.copy(p); cam.fov = fov; cam.up.set(0, 1, 0); cam.lookAt(l);
  if (vy) cam.setViewOffset(W, H, 0, vy, W, H); else cam.clearViewOffset();      // vy > 0 lifts the subject above the captions
  cam.updateProjectionMatrix(); cam.updateMatrixWorld();
}
// a frame riding on the flight path at u: f along the flight (smoothed), e toward the observer (level), up
function basis(u) {
  const p = pathAt(u, new THREE.Vector3());
  const f = new THREE.Vector3();
  for (const d of [-.014, 0, .014]) f.add(tanAt(u + d, V2));
  f.normalize();
  const e = EYE.clone().sub(p).setY(0).normalize();
  return { p, f, e };
}
const at = (B, a, b, c) => B.p.clone().addScaledVector(B.f, a).addScaledVector(B.e, b).addScaledVector(Y, c);
const pullE = (t, s) => ss(t, s.a + .12, s.b - .1);
function placeCamera(t, s, u) {
  const x = ramp(t, s.a, s.b);
  if (s.k === "pov") {
    camera.clearViewOffset();
    camera.position.copy(EYE); camera.rotation.order = "YXZ"; camera.rotation.set(POV.pitch, POV.yaw, 0);
    camera.fov = POV.fov * (1 - .06 * smr(x)) + .2 * Math.sin(t * .35); camera.updateProjectionMatrix(); camera.updateMatrixWorld();
    return;
  }
  const B = basis(u);
  if (s.k === "pull") {
    const e = pullE(t, s);
    const c0 = at(B, 1.9, 2.5, .2), c1 = v3(lerp(17, 15.2, x), lerp(12.5, 13.3, x), lerp(-17, -20, x));
    lookAt(camera, c0.lerp(c1, e), B.p.clone().lerp(v3(-2.2, 14.6, -49), e), lerp(36, 46, e), lerp(230, 0, e));
  } else if (s.k === "rwc") {
    lookAt(camera, at(B, -.6, 3.6, .3), B.p, 40, 20);
  } else if (s.k === "obs") {
    const e = smr(x);
    lookAt(camera, v3(lerp(.5, .3, e), lerp(.44, .4, e), lerp(.98, .62, e)), v3(lerp(-.25, -.18, e), .24, -.6), lerp(44, 40, e));
  } else if (s.k === "inst") {
    const G0 = basis(SG[0].u), mid = SG[0].p.clone().lerp(pathAt(u), .5);
    lookAt(camera, at(G0, lerp(.2, .9, x), 6.2, lerp(-.9, -.6, x)), mid, 36, 170);
  } else if (s.k === "trk") {
    lookAt(camera, at(B, -1.6, 5.6, .25), at(B, -.6, 0, 0), 42, 150);
  } else if (s.k === "cin") {
    const k = ss(x, 0, 1);
    lookAt(camera, at(B, -lerp(3.6, 2.5, k), lerp(.9, .3, k), lerp(.8, .5, k)), at(B, 2, 0, .1), 46, 150);
  } else if (s.k === "w3") {
    const e = smr(x);
    lookAt(camera, v3(lerp(.92, 1.12, e), lerp(.4, .43, e), lerp(4.3, 4.75, e)), v3(-3.58, 4.23, -45), 56);
  } else if (s.k === "mist") {
    lookAt(camera, at(B, lerp(2.3, 1.7, x), 1.25, .3), B.p, 40, 140);
  } else if (s.k === "brk") {
    const PO = basis(U_OUT + .012);
    const l = pathAt(U_OUT - .02).lerp(AC.position.clone().copy(pathAt(u)), ss(t, T.there - .4, T.there + 1.4));
    lookAt(camera, at(PO, lerp(3.6, 3.3, x), 1.6, -1.9), l, 44, 80);
  } else if (s.k === "head") {
    const d = pathAt(u).sub(EYE).normalize(), sd = new THREE.Vector3().crossVectors(d, Y).normalize();
    const p = EYE.clone().addScaledVector(d, -lerp(.95, .8, x)).addScaledVector(sd, lerp(.17, .14, x)).addScaledVector(Y, .07);
    lookAt(camera, p, pathAt(u), lerp(40, 37, x), 200);
  } else if (s.k === "w4") {
    const e = smr(ramp(t, s.a, T.zurel + 1.5));
    lookAt(camera, v3(lerp(-.08, .3, e), lerp(.48, .7, e), lerp(4.5, 10, e)), v3(-.3, lerp(2.6, 2.2, e), -45), 56);
  }
}

// ---------------------------------------------------------------- 3D tracking marks for the outside shots: a glow where each sighting
// was taken, and a sight-line ray from the sensor's lens to the aircraft at each sighting
const MK = SG.map((g) => { const m = glowSprite(BLUE, .2, scene); m.position.copy(g.p); m.renderOrder = 6; m.material.opacity = 0; return m; });
const RAYM = new THREE.MeshBasicMaterial({ color: 0x9FD0FF, transparent: true, opacity: 0, blending: THREE.AdditiveBlending, depthWrite: false, toneMapped: false, fog: false });
const RAY = new THREE.Mesh(new THREE.CylinderGeometry(1, .12, 1, 10, 1, true), RAYM); scene.add(RAY); RAY.renderOrder = 7;
function setRay(a, b, op, rad) {
  const d = V.copy(b).sub(a), L = d.length();
  RAY.position.copy(a).addScaledVector(d, .5);
  RAY.quaternion.setFromUnitVectors(Y, d.normalize());
  RAY.scale.set(rad, L, rad);
  RAYM.opacity = op; RAY.visible = op > .002;
}

// ---------------------------------------------------------------- the sensor display: SVG drawn over the picture, projected from 3D
const SVG = document.getElementById("trk");
const P2 = (p) => { V2.copy(p).project(camera); return V2.z > 1 || V2.z < -1 ? null : [(V2.x + 1) * W / 2, (1 - V2.y) * H / 2]; };
const pxPerUnit = (p) => { const a = P2(p); const b = P2(V.copy(p).addScaledVector(new THREE.Vector3().setFromMatrixColumn(camera.matrixWorld, 0), 1)); return a && b ? Math.hypot(b[0] - a[0], b[1] - a[1]) : 0; };
const mixc = (a, b, k) => { const pa = [parseInt(a.slice(1, 3), 16), parseInt(a.slice(3, 5), 16), parseInt(a.slice(5, 7), 16)], pb = [parseInt(b.slice(1, 3), 16), parseInt(b.slice(3, 5), 16), parseInt(b.slice(5, 7), 16)]; return "rgb(" + pa.map((v, i) => Math.round(lerp(v, pb[i], k))).join(",") + ")"; };
const LB = {};
for (const e of document.querySelectorAll("[data-lab]")) LB[e.dataset.lab] = e;
function lab(id, pt, a, dx = 0, dy = 0, ax = -50, ay = -50) {
  const e = LB[id]; if (!e) return;
  a = pt && pt[0] > -40 && pt[0] < W + 40 && pt[1] > -40 && pt[1] < H + 40 ? clamp(a) : 0;
  const op = a.toFixed(3); if (e.style.opacity !== op) e.style.opacity = op;
  if (a > 0) {
    // keep the whole label on screen (60 px side margins)
    const w = e._w || (e._w = e.offsetWidth), h = e._h || (e._h = e.offsetHeight);
    const x = clamp(pt[0] + dx + ax / 100 * w, 60, W - 60 - w), y = clamp(pt[1] + dy + ay / 100 * h, 300, 1500);
    e.style.transform = `translate(${x.toFixed(1)}px, ${y.toFixed(1)}px)`;
  }
}
const setTxt = (id, v, cls) => { const e = document.getElementById(id); if (!e) return; if (e.textContent !== v) e.textContent = v; if (cls !== undefined && e.className !== cls) e.className = cls; };
const f1 = (x) => Math.max(0, x).toFixed(1);

function drawDisplay(t, s, u, acVis) {
  const pov = s.k === "pov", out = [];
  const B = "#73B7FF", G = "#8A9096";
  const endA = 1 - ss(t, T.zurel - .1, T.zurel + .5);
  // which sightings are on the screen
  const rewinding = t < T_RW1;
  const vis = SG.filter((g) => rewinding ? (g.pre && g.u <= u + 1e-4) : t >= g.t);
  const pre = vis.filter((g) => g.pre), post = vis.filter((g) => !g.pre);
  const gk = rewinding ? 1 : ss(t, T.grey, T.grey + .9);             // live blue -> grey
  const pc = mixc(B, G, gk);
  const pts = (arr) => arr.map((g) => P2(g.p)).filter(Boolean);
  const pp = pts(pre), qp = pts(post);
  const pl = (ps, c, w, dash = "", a = 1) => ps.length > 1 && out.push(`<polyline points="${ps.map((p) => p[0].toFixed(1) + "," + p[1].toFixed(1)).join(" ")}" fill="none" stroke="${c}" stroke-width="${w}" stroke-linecap="round" stroke-linejoin="round" ${dash ? `stroke-dasharray="${dash}"` : ""} opacity="${(a * endA).toFixed(3)}"/>`);
  const circ = (p, r, fill, stroke, sw, a = 1, dash = "") => p && out.push(`<circle cx="${p[0].toFixed(1)}" cy="${p[1].toFixed(1)}" r="${Math.max(0, r).toFixed(1)}" fill="${fill}" stroke="${stroke}" stroke-width="${sw}" ${dash ? `stroke-dasharray="${dash}"` : ""} opacity="${(a * endA).toFixed(3)}"/>`);
  const line = (a, b, c, w, dash = "", al = 1) => a && b && out.push(`<line x1="${a[0].toFixed(1)}" y1="${a[1].toFixed(1)}" x2="${b[0].toFixed(1)}" y2="${b[1].toFixed(1)}" stroke="${c}" stroke-width="${w}" stroke-linecap="round" ${dash ? `stroke-dasharray="${dash}"` : ""} opacity="${(al * endA).toFixed(3)}"/>`);
  // the not-seen part of the flight (the final outside view only)
  if (s.k === "w4") {
    const a = ss(t, s.a + .4, s.a + 1.2);
    const ps = []; for (let k = 0; k <= 60; k++) { const q = P2(pathAt(lerp(LAST.u, SG[NPRE].u, k / 60))); if (q) ps.push(q); }
    pl(ps, "#F5F7FA", 3, "4 12", .75 * a);
    lab("notseen", P2(pathAt(lerp(LAST.u, SG[NPRE].u, .42))), a * endA, 0, -38);
  } else lab("notseen", null, 0);
  // the old track: the grey trail, its direction arrow, the last-seen head
  pl(pp, pc, 5);
  pre.forEach((g, i) => { const p = P2(g.p); circ(p, i === pre.length - 1 ? 11 : 8, pc, "#0A0E14", 3); });
  const head = pre.length ? P2(pre[pre.length - 1].p) : null;
  // direction arrow off the head of the pre-cloud track
  let dirA = 0, oldA = 0;
  if (pre.length >= 3 && head) {
    const g1 = pre[pre.length - 1].p, g0 = pre[pre.length - 3].p;
    dirA = rewinding ? (t < T.rew ? 1 : 1 - ramp(t, T.rew, T.rew + .3)) : ss(t, T.moving - .1, T.moving + .4);
    oldA = rewinding ? 0 : ss(t, T.old - .1, T.old + .4);
    const L = (rewinding ? 4.5 : lerp(2.2, 4.5, ss(t, T.grey, T.grey + .9))) + 3.5 * oldA;
    const d = V.copy(g1).sub(g0).normalize();
    const tip = P2(V2.copy(g1).addScaledVector(d, L)), sp = P2(g1.clone().addScaledVector(d, .6));
    if (tip && sp) {
      line(sp, tip, oldA > 0 ? mixc(G, "#F5F7FA", oldA * .6) : pc, 4, "10 10", dirA);
      const ang = Math.atan2(tip[1] - sp[1], tip[0] - sp[0]);
      const ah = (k) => [tip[0] - 20 * Math.cos(ang + k), tip[1] - 20 * Math.sin(ang + k)];
      out.push(`<polyline points="${ah(.5).join(",")} ${tip.join(",")} ${ah(-.5).join(",")}" fill="none" stroke="${oldA > 0 ? mixc(G, "#F5F7FA", oldA * .6) : pc}" stroke-width="4" stroke-linecap="round" opacity="${(dirA * endA).toFixed(3)}"/>`);
      lab("dir", tip, dirA * (1 - ss(t, T.cloud - .2, T.cloud + .2)) * (rewinding ? 0 : 1) * endA, 0, -40);
      lab("old", tip, oldA * endA * (s.k === "pov" ? 1 : 0), 0, -40);
    }
  } else { lab("dir", null, 0); lab("old", null, 0); }
  // live head: a pulsing ring while sightings are coming in
  if (head && gk < 1 && !rewinding) circ(head, 20 + 6 * Math.sin(t * 6), "none", B, 2.5, (1 - gk) * .9);
  // the first sighting: "was here", then the fan of headings it cannot tell apart
  const p0 = pre.length ? P2(pre[0].p) : null;
  const wasA = bump(t, T.inst0 - .1, T.more + .3, .35) * (rewinding ? 0 : 1);
  lab("was", p0, wasA * (pov || s.k === "inst" ? 1 : 0), -34, 0, -100, -50);
  const fanA = bump(t, T.notgo - .1, T.more + .6, .4) * (pov ? 1 : 0);
  if (p0 && fanA > 0) {
    for (let k = 0; k < 11; k++) {
      const a = k / 11 * Math.PI * 2 + .3, r0 = 22, r1 = 22 + 120 * ss(t, T.notgo - .1 + k * .025, T.notgo + .5 + k * .025);
      line([p0[0] + r0 * Math.cos(a), p0[1] + r0 * Math.sin(a)], [p0[0] + r1 * Math.cos(a), p0[1] + r1 * Math.sin(a)], "#F5F7FA", 2.5, "6 8", fanA * .8);
    }
    lab("unk", p0, fanA, 0, -170);
  } else lab("unk", null, 0);
  // last seen tag on the grey head (the hook, then from "last seen" on)
  const lastA = rewinding ? (t < T.rew ? 1 : 1 - ramp(t, T.rew, T.rew + .25)) : ss(t, T.last - .1, T.last + .3) * (1 - ss(t, T.zurel - .3, T.zurel + .2));
  if (head && lastA > 0) circ(head, 18, "none", G, 2.5, lastA);
  lab("last", head, lastA * endA, 0, 48);
  // "here": brackets snap on the last-seen dot in the hook
  if (head && t < T.isnt) {
    const a = ss(t, T.here - .25, T.here + .05), r = lerp(70, 34, ss(t, T.here - .25, T.here + .1));
    for (const [sx, sy] of [[-1, -1], [1, -1], [-1, 1], [1, 1]]) {
      const c = [head[0] + sx * r, head[1] + sy * r];
      out.push(`<polyline points="${c[0]},${c[1] - sy * 16} ${c[0]},${c[1]} ${c[0] - sx * 16},${c[1]}" fill="none" stroke="#F5F7FA" stroke-width="4" opacity="${a.toFixed(3)}"/>`);
    }
  }
  // no sighting: a scan goes out at "the sightings stop" and finds nothing
  if (head && !rewinding) {
    const x = ramp(t, T.stop - .05, T.stop + .7);
    if (x > 0 && x < 1) circ(head, 16 + 90 * Math.sqrt(x), "none", "#F5F7FA", 3, (1 - x) * .9, "6 7");
    lab("nos", head, bump(t, T.stop, T.stop + 1.3, .2) * (pov ? 1 : 0), 0, -52);
  } else lab("nos", null, 0);
  // the uncertainty ring grows while there are no sightings
  const ringA = rewinding || !pov ? 0 : ss(t, T.every + .1, T.every + .5) * (1 - ss(t, T.newS - .1, T.newS + .5));
  if (ringA > 0 && head) {
    const R = lerp(.9, 5.5, ss(t, T.every + .15, T.there + .6)) * pxPerUnit(LAST.p);
    out.push(`<circle cx="${head[0].toFixed(1)}" cy="${head[1].toFixed(1)}" r="${R.toFixed(1)}" fill="rgba(245,247,250,.05)" stroke="#F5F7FA" stroke-width="3" stroke-dasharray="14 12" opacity="${(ringA * .85).toFixed(3)}"/>`);
    lab("ring", [head[0], Math.max(head[1] - R - 26, 480)], ringA, 0, 0);
  } else lab("ring", null, 0);
  // the new live track
  pl(qp, B, 5);
  post.forEach((g, i) => { const p = P2(g.p); circ(p, i === post.length - 1 ? 11 : 8, B, "#0A0E14", 3); });
  const qh = qp.length ? qp[qp.length - 1] : null;
  if (qh) circ(qh, 20 + 6 * Math.sin(t * 6), "none", B, 2.5, .9);
  lab("live", qh, ss(t, T.newS, T.newS + .25) * endA, 0, 48);
  // sighting pulses: a ring off the aircraft and brackets that snap on
  if (!rewinding) for (const g of SG) {
    const x = ramp(t, g.t - .05, g.t + .5);
    if (x <= 0 || x >= 1) continue;
    const p = P2(g.p); if (!p) continue;
    circ(p, 12 + 70 * Math.sqrt(x), "none", B, 3, (1 - x));
    const r = lerp(56, 30, ss(x, 0, .35)), a = x < .7 ? 1 : (1 - x) / .3;
    for (const [sx, sy] of [[-1, -1], [1, -1], [-1, 1], [1, 1]]) {
      const c = [p[0] + sx * r, p[1] + sy * r];
      out.push(`<polyline points="${c[0]},${c[1] - sy * 14} ${c[0]},${c[1]} ${c[0] - sx * 14},${c[1]}" fill="none" stroke="${B}" stroke-width="3.5" opacity="${a.toFixed(3)}"/>`);
    }
  }
  // outside views: the observer, the line of sight, the hidden aircraft
  const obsP = P2(v3(0, .32, 0));
  const acP = P2(AC.position);
  if (!pov) {
    const pw = s.k === "pull" ? ss(t, s.a + .75, s.a + 1.05) : 0;        // the pull-out has reached its wide view
    const ob = s.k === "obs" ? ss(t, s.a + .2, s.a + .5) : s.k === "w3" ? ss(t, s.a + .3, s.a + .6) : s.k === "w4" ? ss(t, s.a + .8, s.a + 1.3) * endA : 0;
    lab("obs", obsP, ob, s.k === "obs" ? 0 : 46, s.k === "obs" ? -170 : -40, s.k === "obs" ? -50 : 0, -50);
    // line of sight from the eye to the aircraft, broken where the cloud starts
    const losA = s.k === "w3" ? ss(t, s.a + .3, s.a + .7) : s.k === "w4" ? ss(t, s.a + 1, s.a + 1.6) * endA : 0;
    if (losA > 0) {
      const f = occEntry(AC.position);
      const e0 = P2(EYE), mid = P2(V.copy(AC.position).sub(EYE).multiplyScalar(Math.min(f, 1)).add(EYE));
      if (f < 1) {
        line(e0, mid, "#F5F7FA", 3, "", losA * .85);
        line(mid, acP, "#F5F7FA", 2, "3 10", losA * .45);
        if (mid) { out.push(`<path d="M${mid[0] - 13},${mid[1] - 13} L${mid[0] + 13},${mid[1] + 13} M${mid[0] + 13},${mid[1] - 13} L${mid[0] - 13},${mid[1] + 13}" stroke="#F5F7FA" stroke-width="4" opacity="${losA.toFixed(3)}"/>`); }
        lab("los", mid, losA * (s.k === "w3" ? 1 : 0), -28, 30, -100, 0);
      } else { line(e0, acP, B, 3, "", losA); lab("los", null, 0); }
    } else lab("los", null, 0);
    // x-ray marker on the hidden aircraft
    const xa = (s.k === "pull" ? pw : s.k === "w3" ? ss(t, s.a + .4, s.a + .8) : 0) * clamp((occ(AC.position) - .25) / .3);
    if (acP && xa > 0) { circ(acP, 30, "rgba(115,183,255,.12)", B, 3, xa, "7 6"); }
    lab("act", acP, pw, 0, -64);
    lab("still", acP, s.k === "mist" ? ss(t, T.doesnt - .15, T.doesnt + .15) : 0, 0, -110);
    lab("now", acP, s.k === "inst" ? ss(t, s.a + .7, s.a + 1.1) * (1 - ss(t, s.b - .3, s.b)) : 0, 0, -90);
    // the hook's gap: from the screen's dot to where the aircraft really is
    if (s.k === "pull" && head) line(head, acP, "#F5F7FA", 3, "8 10", pw);
  } else { lab("obs", null, 0); lab("los", null, 0); lab("act", null, 0); lab("still", null, 0); lab("now", null, 0); }
  SVG.innerHTML = out.join("");
  // HUD readouts
  let st, cls = "", n = vis.length, ago;
  const lastT = (() => { let x = null; for (const g of SG) if (t >= g.t && !rewinding) x = g.t; return x; })();
  if (t < T.rew) { st = "LAST SEEN"; cls = "grey"; n = NPRE; ago = 8.2 + t; }
  else if (rewinding || t < T.s0) { st = "SEARCHING"; n = rewinding ? pre.length : 0; ago = null; }
  else if (t < T.stop) { st = "LIVE"; cls = "on"; ago = t - lastT; }
  else if (t < T.newS) { st = t < T.last ? "NO UPDATE" : "LAST SEEN"; cls = "grey"; ago = t - LAST.t; }
  else { st = "LIVE"; cls = "on"; ago = t - lastT; }
  setTxt("v_st", st, cls);
  setTxt("v_n", String(n).padStart(2, "0"));
  setTxt("v_ago", ago === null ? "--" : f1(ago) + " S", cls === "grey" ? "grey" : "");
}

// ---------------------------------------------------------------- one frame at time t
const UI = { frame: document.getElementById("frame"), rew: document.getElementById("rew") };
// how strongly the cloud between the camera and the aircraft hides it, per outside shot (low = still seen in the mist)
const OCCK = { pull: .3, rwc: .45, obs: 1, inst: 1, trk: 1, cin: .8, mist: .22, brk: 2.6, head: 1 };
function frame(t) {
  const s = shotAt(t);
  const u = uAt(t);
  placeCamera(t, s, u);
  const pov = s.k === "pov";
  OBS.visible = !pov && camera.position.distanceTo(EYE) > .16;   // the observer view is shot from inside the sensor head
  SKY.position.copy(camera.position);
  SKY.material.uniforms.uTime.value = t;
  GRASS.value = t;
  // the cloud thins to an x-ray in the wide outside views
  const pe = s.k === "pull" ? pullE(t, s) : 0;
  const ck = s.k === "pull" ? lerp(1, .42, pe) : s.k === "w3" ? .5 : s.k === "w4" ? lerp(.55, .7, ss(t, T.land, T.land + 3)) : 1;
  placeCloud(t, ck);
  // the aircraft: hidden by the cloud as the observer (or the camera) sees it; a ghost shows it in the wide x-ray views
  const p = pathAt(u, new THREE.Vector3());
  const hidE = clamp((occ(p) - .25) / .4);
  let vis, lo;
  if (pov || s.k === "w3" || s.k === "w4") vis = 1 - clamp((occ(p) - .45) / .4);
  else {
    const oc = occ(p, camera.position) * (s.k === "pull" ? lerp(.3, 1, pe) : OCCK[s.k]);
    vis = 1 - clamp((oc - .45) / .4); lo = clamp(1 - oc * 1.25);
  }
  const ghostA = s.k === "w3" ? hidE : s.k === "w4" ? hidE * (1 - ss(t, T.zurel - .2, T.zurel + .4)) : s.k === "pull" ? hidE * ss(pe, .45, .85) : 0;
  placeAircraft(t, u, vis, ghostA, lo);
  // the sensor head points at its latest sighting (or straight ahead before the first); live on the aircraft at the end
  const tgt = s.k === "head" ? AC.position : (() => { let q = null; for (const g of SG) if (t >= g.t && t >= T_RW1) q = g.p; return q; })() || (t < T.rew ? LAST.p : scr(540, 760, 40));
  V.copy(tgt).sub(EYE);
  PAN.rotation.y = Math.atan2(-V.x, -V.z);
  TILT.rotation.x = Math.atan2(V.y, Math.hypot(V.x, V.z));
  OBS_LED.material.opacity = .5 + .5 * (Math.sin(t * 5) > 0 ? 1 : 0);
  placeWorld(t);
  // 3D tracking marks (outside shots only; the pov has its own display)
  const rew = t < T_RW1, gk = ss(t, T.grey, T.grey + .9), endA = 1 - ss(t, T.zurel - .1, T.zurel + .5);
  const grey = new THREE.Color(0x8A9096), blue = new THREE.Color(BLUE);
  SG.forEach((g, i) => {
    const on = !pov && !rew && t >= g.t && s.k !== "obs";
    const m = MK[i];
    m.material.opacity = on ? (g.pre ? lerp(1, .5, gk) : 1) * endA : 0;
    m.material.color.copy(g.pre ? blue.clone().lerp(grey, gk) : blue);
    const k = 1 + 2.2 * Math.exp(-Math.max(0, t - g.t) * 5);
    m.scale.set(.2 * k, .2 * k, 1);
  });
  let rayA = 0, rayB = null, rad = .012;
  if (!pov && !rew && s.k !== "obs") for (const g of SG) { const x = ramp(t, g.t - .05, g.t + .5); if (x > 0 && x < 1) { rayA = Math.pow(1 - x, 1.5) * .9; rayB = g.p; } }
  if (s.k === "head") { rayA = (.5 + .08 * Math.sin(t * 9)) * ss(t, s.a + .15, s.a + .5); rayB = AC.position; rad = .008; }
  if (rayB) setRay(EYE, rayB, rayA, rad); else setRay(EYE, AC.position, 0, rad);
  // grade
  grade.uniforms.uTime.value = t;
  grade.uniforms.uRew.value = bump(t, T.rew - .05, T_RW1 + .05, .15);
  grade.uniforms.uScan.value = pov ? 1 : 0;
  grade.uniforms.uDark.value = .72 * ss(t, T.zurel - .2, T.zurel + .6);
  grade.uniforms.uFlash.value = .35 * Math.exp(-Math.max(0, t - T.newS) * 10) * (t >= T.newS ? 1 : 0);
  let mist = pov || s.k === "w3" || s.k === "w4" ? 0 : clamp(cloudDepth(camera.position) * 2.4) * .85;
  if (s.k === "mist") mist = Math.max(mist, .5);
  if (s.k === "cin") mist = Math.min(.62, Math.max(mist * .75, .45 * ss(t, s.b - 1.5, s.b)));
  if (s.k === "pull") mist *= 1 - pe;
  grade.uniforms.uMist.value = mist;
  grade.uniforms.uMistV.value.set(t * .07, -t * .42);
  // the sensor-view frame shows only in the observer view
  const fa = (pov ? 1 : 0) * (1 - ss(t, T.zurel - .3, T.zurel));
  if (UI.frame && UI.frame.style.opacity !== fa.toFixed(2)) UI.frame.style.opacity = fa.toFixed(2);
  drawDisplay(t, s, u);
}


// ---------------------------------------------------------------- boot: render on every hf-seek
function renderAt(t) {
  t = clamp(t, 0, DUR);
  frame(t);
  composer.render();
}
const ready = (async () => {
  try { await Promise.all(["500 24px 'IBM Plex Mono'", "700 40px 'Barlow Condensed'"].map((f) => document.fonts.load(f))); } catch (e) {}
  scene.traverse((o) => { if (o.isMesh || o.isSprite || o.isLine) o.frustumCulled = false; });
  renderer.compile(scene, camera);
  renderAt(window.__hfThreeTime || 0);
})();
window.__hf = window.__hf || {};
window.__hf.buildReady = window.__hf.buildReady || {};
window.__hf.buildReady["seen"] = ready;
window.addEventListener("hf-seek", (e) => renderAt(e.detail.time));
window.SEEN = { renderAt, camera, AC, frame, uAt, SG, U: () => ({ U_EDGE, U_IN, U_OUT }), scr, occ };
