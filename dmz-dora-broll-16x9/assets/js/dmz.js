// DMZ / Dora Observatory B-roll, 16:9. Three stylised 3D shots for a documentary: (1) a tour group led along the
// wire fence, (2) the group held at the checkpoint line until the barrier lifts, (3) the observatory deck, then the
// view through a telescope of the village and flag tower across the border. Blocky figures with pixel faces (the house
// character rig). Everything is a pure function of time t, drawn on hf-seek, so any frame renders the same.
import * as THREE from "three";
import { RoundedBoxGeometry } from "three/addons/geometries/RoundedBoxGeometry.js";
import { EffectComposer } from "three/addons/postprocessing/EffectComposer.js";
import { UnrealBloomPass } from "three/addons/postprocessing/UnrealBloomPass.js";
import { OutputPass } from "three/addons/postprocessing/OutputPass.js";
import { ShaderPass } from "three/addons/postprocessing/ShaderPass.js";
import { RoomEnvironment } from "three/addons/environments/RoomEnvironment.js";

const S = window.SH;
const W = 1920, H = 1080, PI = Math.PI;

// ---------------------------------------------------------------- helpers
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const ramp = (t, a, b) => clamp((t - a) / (b - a));
const sm = (x) => x * x * (3 - 2 * x);
const ss = (t, a, b) => sm(ramp(t, a, b));
const lerp = (a, b, x) => a + (b - a) * x;
const hash = (i) => { const s = Math.sin(i * 127.1 + 311.7) * 43758.5453; return s - Math.floor(s); };
const bump = (t, a, b, e = .35) => ss(t, a, a + e) * (1 - ss(t, b - e, b));
const v3 = (x, y, z) => new THREE.Vector3(x, y, z);
const mix3 = (a, b, u) => a.clone().lerp(b, u);
const tmpC = new THREE.Color(), BLACK = new THREE.Color(0), WHITE = new THREE.Color(0xffffff);
const shc = (c, f) => { tmpC.set(c); tmpC.lerp(f < 0 ? BLACK : WHITE, Math.abs(f)); return "#" + tmpC.getHexString(); };

// ---------------------------------------------------------------- renderer, scene, post (DOF -> bloom -> output -> grade)
const canvas = document.getElementById("gl");
const renderer = new THREE.WebGLRenderer({ canvas, antialias: false, powerPreference: "high-performance" });
renderer.setSize(W, H, false);
renderer.setPixelRatio(1);
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.toneMappingExposure = 1.0;
const scene = new THREE.Scene();
const pmrem = new THREE.PMREMGenerator(renderer);
const ENV = pmrem.fromScene(new RoomEnvironment(), .04).texture;
const HAZE = new THREE.Color(0xC9D8E2);
scene.fog = new THREE.Fog(HAZE, 60, 900);
const camera = new THREE.PerspectiveCamera(40, W / H, .05, 7000);
scene.add(camera);
const sceneRT = new THREE.WebGLRenderTarget(W, H, { type: THREE.HalfFloatType, samples: 4 });
sceneRT.depthTexture = new THREE.DepthTexture(W, H);
sceneRT.depthTexture.type = THREE.UnsignedIntType;
const composer = new EffectComposer(renderer, new THREE.WebGLRenderTarget(W, H, { type: THREE.HalfFloatType }));
composer.setPixelRatio(1);
composer.setSize(W, H);
const VS = "varying vec2 vUv; void main(){ vUv = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.); }";
const cocPass = new ShaderPass({
  uniforms: { tScene: { value: null }, tDepth: { value: null }, uF: { value: 5 }, uAp: { value: .3 }, uAll: { value: 0 }, cn: { value: .05 }, cf: { value: 7000 } },
  vertexShader: VS,
  fragmentShader: `uniform sampler2D tScene, tDepth; uniform float uF, uAp, uAll, cn, cf; varying vec2 vUv;
    void main(){ vec4 c = texture2D(tScene, vUv); float d = texture2D(tDepth, vUv).x; float z = cn * cf / (cf - d * (cf - cn));
      gl_FragColor = vec4(c.rgb, uAll > 0. ? uAll : clamp(uAp * (z - uF) / z, -1., 1.)); }`,
}, "tNone");
cocPass.uniforms.tScene.value = sceneRT.texture;
cocPass.uniforms.tDepth.value = sceneRT.depthTexture;
composer.addPass(cocPass);
const dofPass = new ShaderPass({
  uniforms: { tDiffuse: { value: null }, uMaxR: { value: 17 }, uRes: { value: new THREE.Vector2(W, H) } },
  vertexShader: VS,
  fragmentShader: `uniform sampler2D tDiffuse; uniform float uMaxR; uniform vec2 uRes; varying vec2 vUv;
    void main(){
      vec4 c0 = texture2D(tDiffuse, vUv); float s0 = c0.a, r0 = abs(s0) * uMaxR;
      vec3 acc = c0.rgb; float ws = 1.;
      for (int i = 0; i < 36; i++) {
        float fi = float(i) + .5; float r = sqrt(fi / 36.) * uMaxR; float a = fi * 2.39996323;
        vec4 c = texture2D(tDiffuse, vUv + vec2(cos(a), sin(a)) * r / uRes);
        float rs = abs(c.a) * uMaxR; if (c.a > s0) rs = min(rs, r0); if (s0 < 0.) rs = max(rs, r0);
        float w = smoothstep(r - 1.5, r + .5, rs); acc += c.rgb * w; ws += w;
      }
      gl_FragColor = vec4(acc / ws, 1.);
    }`,
});
composer.addPass(dofPass);
const bloom = new UnrealBloomPass(new THREE.Vector2(W, H), .1, .5, .9);
composer.addPass(bloom);
composer.addPass(new OutputPass());
// grade: saturation, warmth, contrast, vignette, grain, and the two-circle telescope mask for the last shot
const grade = new ShaderPass({
  uniforms: { tDiffuse: { value: null }, uTime: { value: 0 }, uSat: { value: 1 }, uVig: { value: .22 }, uWarm: { value: 0 }, uCon: { value: 0 },
    uDark: { value: 0 }, uGrain: { value: .03 }, uBino: { value: 0 }, uOpen: { value: 1 } },
  vertexShader: VS,
  fragmentShader: `uniform sampler2D tDiffuse; uniform float uTime, uSat, uVig, uWarm, uCon, uDark, uGrain, uBino, uOpen; varying vec2 vUv;
    float h(vec2 p){ return fract(sin(dot(p, vec2(12.9898, 78.233))) * 43758.5453); }
    void main(){
      vec2 q = vUv - .5;
      vec3 c = texture2D(tDiffuse, vUv).rgb;
      if (uBino > .5) { vec2 d = q * .0028; c = vec3(texture2D(tDiffuse, vUv - d).r, c.g, texture2D(tDiffuse, vUv + d).b); }
      float g = dot(c, vec3(.299, .587, .114));
      c = mix(vec3(g), c, uSat);
      c = mix(c, c * vec3(1.07, 1.0, .9), uWarm);
      c = (c - .5) * (1. + uCon) + .5;
      c *= 1. - dot(q, q) * uVig * 2.2;
      vec2 px = vUv * vec2(1920., 1080.);
      c += (h(floor(px * .5) + fract(uTime * 7.13) * 97.) - .5) * uGrain;
      if (uBino > .5) {
        vec2 p = q * vec2(1920. / 1080., 1.);
        float d = min(length(p - vec2(.31, 0.)), length(p + vec2(.31, 0.)));
        float R = .468 * uOpen;
        float m = 1. - smoothstep(R - .014, R + .003, d);
        c *= 1. - smoothstep(R - .2, R, d) * .5;
        c += vec3(.03, .06, .1) * smoothstep(R - .045, R - .006, d);
        c *= m;
      }
      c *= 1. - uDark;
      gl_FragColor = vec4(max(c, 0.), 1.);
    }`,
});
composer.addPass(grade);

// ---------------------------------------------------------------- lights (one shadow-casting sun)
const hemi = new THREE.HemisphereLight(0xCFE2FF, 0x9A8F6C, 1.05);
scene.add(hemi);
const sun = new THREE.DirectionalLight(0xFFE4BC, 3.3);
sun.castShadow = true;
sun.shadow.mapSize.set(4096, 4096);
sun.shadow.bias = -.0004;
sun.shadow.normalBias = .03;
scene.add(sun, sun.target);
const SUND = v3(.58, .52, .62).normalize();
function sunAt(x, y, z, ext, dist = 80) {
  sun.target.position.set(x, y, z);
  sun.position.set(x + SUND.x * dist, y + SUND.y * dist, z + SUND.z * dist);
  Object.assign(sun.shadow.camera, { left: -ext, right: ext, top: ext, bottom: -ext, near: 1, far: dist * 2.2 });
  sun.shadow.camera.updateProjectionMatrix();
}

// ---------------------------------------------------------------- materials, primitives, textures
const mat = (c, o = {}) => new THREE.MeshStandardMaterial({ color: c, roughness: .88, metalness: 0, ...o });
const metal = (c, r = .4) => new THREE.MeshStandardMaterial({ color: c, roughness: r, metalness: .85, envMap: ENV, envMapIntensity: .9 });
const gloss = (c, o = {}) => new THREE.MeshPhysicalMaterial({ color: c, roughness: .25, clearcoat: .6, clearcoatRoughness: .2, envMap: ENV, envMapIntensity: .6, ...o });
let PARENT = scene;
const add = (m, cast = true, recv = true, parent) => { m.castShadow = cast; m.receiveShadow = recv; (parent || PARENT).add(m); return m; };
const MATC = new Map();
const cm = (c) => { if (c && (c.isMaterial || Array.isArray(c))) return c; let m = MATC.get(c); if (!m) { m = mat(c); MATC.set(c, m); } return m; };
const BOXG = new THREE.BoxGeometry(1, 1, 1);
const box = (w, h, d, c, x, y, z, o = {}) => {
  const g = o.round ? new RoundedBoxGeometry(w, h, d, 2, Math.min(o.round, w / 2, h / 2, d / 2)) : (Array.isArray(c) || o.uv ? new THREE.BoxGeometry(w, h, d) : BOXG);
  const m = add(new THREE.Mesh(g, cm(c)), o.cast ?? true, o.recv ?? true, o.parent);
  if (g === BOXG) m.scale.set(w, h, d);
  m.position.set(x, y, z); if (o.ry) m.rotation.y = o.ry; if (o.rx) m.rotation.x = o.rx; if (o.rz) m.rotation.z = o.rz;
  return m;
};
const cyl = (r1, r2, h, c, x, y, z, seg = 16, o = {}) => { const m = add(new THREE.Mesh(new THREE.CylinderGeometry(r1, r2, h, seg), cm(c)), o.cast ?? true, true, o.parent); m.position.set(x, y, z); if (o.rx) m.rotation.x = o.rx; if (o.rz) m.rotation.z = o.rz; return m; };
function pix(w, h, draw, nearest = true) {
  const c = document.createElement("canvas"); c.width = w; c.height = h;
  const g = c.getContext("2d"); g.imageSmoothingEnabled = false; draw(g, w, h);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8;
  if (nearest) t.magFilter = THREE.NearestFilter;
  return t;
}
const tex = (w, h, draw) => pix(w, h, draw, false);
const px = (g, c, x, y, w = 1, h = 1) => { g.fillStyle = c; g.fillRect(x, y, w, h); };
const rr = (g, x, y, w, h, r) => { g.beginPath(); g.moveTo(x + r, y); g.arcTo(x + w, y, x + w, y + h, r); g.arcTo(x + w, y + h, x, y + h, r); g.arcTo(x, y + h, x, y, r); g.arcTo(x, y, x + w, y, r); g.closePath(); };
const rep = (t, x, y) => { const c = t.clone(); c.wrapS = c.wrapT = THREE.RepeatWrapping; c.repeat.set(x, y); c.needsUpdate = true; return c; };
const KR = (px2) => `700 ${px2}px "Noto Sans KR", sans-serif`;
const EN = (px2, wt = 800) => `${wt} ${px2}px "Barlow Condensed", sans-serif`;
const noiseTex = (base, n, amp, sz = 128, big = 0) => tex(sz, sz, (g) => {
  px(g, base, 0, 0, sz, sz);
  for (let k = 0; k < big; k++) { const x = hash(k * 3.1 + n) * sz, y = hash(k * 5.7 + n) * sz, r = 8 + hash(k * 7.9 + n) * 22; const gr = g.createRadialGradient(x, y, 0, x, y, r); const dk = hash(k * 9.3 + n) > .5; gr.addColorStop(0, dk ? "rgba(0,0,0,.10)" : "rgba(255,255,200,.10)"); gr.addColorStop(1, "rgba(0,0,0,0)"); g.fillStyle = gr; g.fillRect(0, 0, sz, sz); }
  for (let i = 0; i < sz; i++) for (let j = 0; j < sz; j++) { const h = hash(i * 31.7 + j * 7.3 + n); if (h > .62) { g.fillStyle = `rgba(${h > .82 ? "255,255,220" : "0,0,0"},${amp})`; g.fillRect(i, j, 1, 1); } }
});
function flat(w, d, m, x, y, z, parent) { const p = add(new THREE.Mesh(new THREE.PlaneGeometry(w, d), m), false, true, parent); p.rotation.x = -PI / 2; p.position.set(x, y, z); return p; }
function board(w, h, m, x, y, z, ry = 0, parent) { const p = add(new THREE.Mesh(new THREE.PlaneGeometry(w, h), m), false, false, parent); p.position.set(x, y, z); p.rotation.y = ry; return p; }
const SET = {};
const mkSet = (k) => { const g = new THREE.Group(); g.visible = false; scene.add(g); SET[k] = g; PARENT = g; return g; };

// ---------------------------------------------------------------- characters: blocky figures with pixel faces (the house rig)
const HIP = .82;
// pixel art, 24 x 24: fringe rows 0-4, brows row 8, eyes rows 10-12 at x 6 and 16, nose 13-14, mouth 16-18
function drawFace(g, sp, eyes, mouth, brows) {
  const Sk = sp.skin, Hc = sp.hair, D = "#1E1B18", Mo = "#5A2A22", Rd = "#C8483A", Wt = "#FFFDF8";
  px(g, Sk, 0, 0, 24, 24);
  if (sp.style === "cap") { px(g, sp.cap, 0, 0, 24, 5); px(g, shc(sp.cap, -.3), 0, 4, 24, 1); px(g, Hc, 0, 5, 2, 4); px(g, Hc, 22, 5, 2, 4); }
  else {
    px(g, Hc, 0, 0, 24, 4);
    if (sp.style === "short") { px(g, Hc, 0, 4, 3, 3); px(g, Hc, 21, 4, 3, 3); px(g, Hc, 4, 4, 7, 1); px(g, Hc, 14, 4, 4, 1); }
    if (sp.style === "long" || sp.style === "bun") { px(g, Hc, 0, 4, 24, 1); px(g, Hc, 0, 5, 9, 1); px(g, Hc, 15, 5, 9, 1); px(g, Hc, 0, 6, 3, 10); px(g, Hc, 21, 6, 3, 10); }
    if (sp.style === "bob") { px(g, Hc, 0, 4, 24, 2); px(g, Hc, 0, 6, 3, 11); px(g, Hc, 21, 6, 3, 11); }
    if (sp.style === "puff") { px(g, Hc, 0, 4, 2, 5); px(g, Hc, 22, 4, 2, 5); px(g, Hc, 5, 4, 14, 1); }
  }
  px(g, shc(Sk, -.1), 11, 13, 2, 2);
  if (!sp.beard) { px(g, "#EC9A86", 4, 15, 2, 1); px(g, "#EC9A86", 18, 15, 2, 1); }
  if (sp.beard) { const B = sp.beard; px(g, B, 3, 17, 18, 7); px(g, B, 2, 12, 2, 9); px(g, B, 20, 12, 2, 9); px(g, B, 7, 15, 10, 1); px(g, Sk, 9, 16, 6, 2); }
  const eye = (ex, kind) => {
    if (kind === "open") { px(g, D, ex, 10, 2, 3); px(g, Wt, ex, 10, 1, 1); }
    else if (kind === "closed") px(g, D, ex - 1, 11, 4, 1);
    else if (kind === "happy") { px(g, D, ex - 1, 11, 1, 1); px(g, D, ex, 10, 2, 1); px(g, D, ex + 2, 11, 1, 1); }
    else if (kind === "wide") { px(g, Wt, ex - 1, 10, 4, 3); px(g, D, ex, 10, 2, 2); px(g, Wt, ex, 10, 1, 1); }
    else if (kind === "side") { px(g, D, ex + 1, 10, 2, 3); px(g, Wt, ex + 1, 10, 1, 1); }
    if (sp.lash && kind !== "closed" && kind !== "happy") px(g, D, ex + (ex < 12 ? -1 : 2), 9, 1, 1);
  };
  eye(6, eyes); eye(16, eyes);
  const Bc = sp.brow || Hc;
  if (brows === "flat") { px(g, Bc, 5, 8, 4, 1); px(g, Bc, 15, 8, 4, 1); }
  if (brows === "up") { px(g, Bc, 5, 7, 4, 1); px(g, Bc, 15, 7, 4, 1); }
  if (brows === "worry") { px(g, Bc, 5, 8, 2, 1); px(g, Bc, 7, 7, 2, 1); px(g, Bc, 15, 7, 2, 1); px(g, Bc, 17, 8, 2, 1); }
  if (mouth === "smile") { px(g, Mo, 10, 17, 4, 1); px(g, Mo, 9, 16, 1, 1); px(g, Mo, 14, 16, 1, 1); }
  if (mouth === "grin") { px(g, Mo, 9, 16, 6, 2); px(g, Wt, 10, 16, 4, 1); px(g, Mo, 8, 15, 1, 1); px(g, Mo, 15, 15, 1, 1); }
  if (mouth === "talk") { px(g, Mo, 10, 16, 4, 2); px(g, Rd, 11, 17, 2, 1); }
  if (mouth === "o") { px(g, Mo, 11, 16, 2, 1); px(g, Mo, 10, 17, 1, 1); px(g, Mo, 13, 17, 1, 1); px(g, Mo, 11, 18, 2, 1); px(g, Rd, 11, 17, 2, 1); }
  if (mouth === "flat") px(g, Mo, 10, 17, 4, 1);
  if (sp.glasses) {
    const G = sp.glasses;
    for (const x0 of [4, 14]) { px(g, G, x0, 9, 6, 1); px(g, G, x0, 13, 6, 1); px(g, G, x0, 9, 1, 5); px(g, G, x0 + 5, 9, 1, 5); }
    px(g, G, 10, 10, 4, 1); px(g, G, 0, 10, 4, 1); px(g, G, 20, 10, 4, 1);
  }
}
const FACES = new Map(), CHM = new Map();
function faceTex(sp, eyes, mouth, brows) {
  const k = sp.id + "|" + eyes + "|" + mouth + "|" + brows;
  let t = FACES.get(k);
  if (!t) { t = pix(24, 24, (g) => drawFace(g, sp, eyes, mouth, brows)); t.generateMipmaps = false; t.minFilter = THREE.LinearFilter; FACES.set(k, t); }
  return t;
}
const headSide = (sp) => pix(24, 24, (g) => {
  px(g, sp.skin, 0, 0, 24, 24);
  const long = sp.style === "long" || sp.style === "bun" || sp.style === "bob";
  if (sp.style === "cap") { px(g, sp.cap, 0, 0, 24, 5); px(g, sp.hair, 0, 5, 24, 2); }
  else px(g, sp.hair, 0, 0, 24, long ? 16 : 7);
  px(g, shc(sp.skin, -.12), 10, 10, 3, 4);
  if (sp.beard) px(g, sp.beard, 0, 14, 24, 10);
  if (sp.glasses) px(g, sp.glasses, 0, 10, 24, 1);
});
const headBack = (sp) => pix(24, 24, (g) => { px(g, sp.skin, 0, 0, 24, 24); if (sp.style === "cap") { px(g, sp.cap, 0, 0, 24, 8); px(g, sp.hair, 0, 8, 24, sp.lash ? 12 : 6); } else px(g, sp.hair, 0, 0, 24, sp.style === "short" || sp.style === "puff" ? 18 : 24); });
const CAMO = ["#5C6642", "#3F4B30", "#7B704C", "#2C3424"];
const camoAt = (i, j, n = 0) => CAMO[Math.floor(hash(Math.floor(i / 2) * 13.7 + Math.floor(j / 2) * 3.9 + n) * 3.99)];
function torsoTex(sp, back) {
  return pix(16, 20, (g) => {
    const T = sp.top, Dk = shc(T, -.22), Lt = shc(T, .25);
    px(g, T, 0, 0, 16, 20);
    if (sp.topStyle === "hoodie") { px(g, Dk, 0, 0, 16, 2); px(g, Dk, 0, 18, 16, 2); if (back) px(g, Dk, 3, 1, 10, 5); else { px(g, "#FFFDF8", 6, 2, 1, 6); px(g, "#FFFDF8", 9, 2, 1, 6); px(g, Dk, 3, 12, 10, 5); px(g, T, 4, 13, 8, 3); } }
    if (sp.topStyle === "jacket" && !back) { px(g, "#FFFDF8", 6, 0, 4, 12); px(g, "#FFFDF8", 7, 12, 2, 2); px(g, Dk, 5, 0, 1, 12); px(g, Dk, 10, 0, 1, 12); px(g, "#F2B33D", 7, 14, 2, 1); px(g, "#F2B33D", 7, 17, 2, 1); }
    if (sp.topStyle === "tee") { if (!back) { px(g, Dk, 5, 0, 6, 1); px(g, Dk, 6, 1, 4, 1); px(g, Lt, 9, 5, 3, 3); } px(g, Dk, 0, 19, 16, 1); }
    if (sp.topStyle === "cardigan" && !back) { px(g, Dk, 7, 0, 2, 20); for (let k = 0; k < 4; k++) px(g, "#FFFDF8", 7, 4 + k * 4, 1, 1); px(g, "#FFFDF8", 6, 0, 4, 2); }
    if (sp.topStyle === "camo") { for (let i = 0; i < 16; i++) for (let j = 0; j < 20; j++) px(g, camoAt(i, j, back ? 5 : 0), i, j); px(g, "#2A2A22", 0, 17, 16, 2); if (!back) { px(g, "#C9B36A", 7, 17, 2, 2); px(g, "#3F4B30", 2, 4, 4, 3); px(g, "#3F4B30", 10, 4, 4, 3); } }
    if (sp.lanyard && !back) { px(g, "#1E1B18", 6, 0, 1, 9); px(g, "#1E1B18", 9, 0, 1, 9); px(g, "#FFFDF8", 6, 9, 4, 5); px(g, "#3A6FD0", 6, 9, 4, 1); }
  });
}
function makeChar(sp, parent) {
  const M = (c, map = null) => { const k = map ? null : "c" + c; if (k && CHM.has(k)) return CHM.get(k); const m = new THREE.MeshStandardMaterial({ color: map ? 0xffffff : c, map, roughness: .85 }); if (k) CHM.set(k, m); return m; };
  const root = new THREE.Group(); parent.add(root); root.scale.setScalar(sp.s || 1);
  const hips = new THREE.Group(); hips.position.y = HIP; root.add(hips);
  const mk = (geo, m, par, x, y, z) => { const o = new THREE.Mesh(geo, m); o.position.set(x, y, z); o.castShadow = true; o.receiveShadow = true; par.add(o); return o; };
  const Bx = (w, h, d) => new THREE.BoxGeometry(w, h, d);
  const topM = M(sp.top), pantsM = M(sp.pants), skinM = M(sp.skin), shoeM = M(sp.shoe), hairM = M(sp.hair);
  const torso = new THREE.Group(); hips.add(torso);
  mk(Bx(.56, .62, .3), [topM, topM, topM, topM, M(0xffffff, torsoTex(sp, false)), M(0xffffff, torsoTex(sp, true))], torso, 0, .31, 0);
  mk(Bx(.55, .14, .29), pantsM, hips, 0, -.04, 0);
  if (sp.topStyle === "hoodie") mk(Bx(.42, .14, .12), M(shc(sp.top, -.15)), torso, 0, .58, -.18);
  mk(Bx(.22, .08, .2), skinM, torso, 0, .64, 0);
  if (sp.pack) { mk(Bx(.44, .5, .2), M(sp.pack), torso, 0, .33, -.25); mk(Bx(.3, .2, .06), M(shc(sp.pack, -.25)), torso, 0, .24, -.37); for (const s of [-1, 1]) mk(Bx(.07, .5, .33), M(shc(sp.pack, -.3)), torso, s * .2, .36, -.01); }
  if (sp.cam) { mk(Bx(.2, .14, .1), M("#26282C"), torso, 0, .27, .2); mk(Bx(.09, .09, .06), M("#101114"), torso, 0, .27, .27); mk(Bx(.36, .03, .32), M("#101114"), torso, 0, .6, 0); }
  const neck = new THREE.Group(); neck.position.y = .66; torso.add(neck);
  const head = new THREE.Group(); head.rotation.order = "YXZ"; neck.add(head);
  const faceM = M(0xffffff, faceTex(sp, "open", "smile", "flat"));
  const sideM = M(0xffffff, headSide(sp));
  const capC = sp.style === "cap" ? sp.cap : sp.hair;
  mk(Bx(.52, .52, .52), [sideM, sideM, M(capC), skinM, faceM, M(0xffffff, headBack(sp))], head, 0, .26, 0);
  if (sp.style === "cap") { mk(Bx(.56, .17, .56), M(capC), head, 0, .5, 0); mk(Bx(.5, .04, .24), M(shc(sp.cap, -.15)), head, 0, .425, .36).castShadow = false; }
  else {
    mk(Bx(.56, .13, .56), hairM, head, 0, .475, 0);
    if (sp.style === "short") mk(Bx(.22, .07, .2), hairM, head, .07, .57, .06);
    if (sp.style === "long" || sp.style === "bun") { mk(Bx(.58, .7, .08), hairM, head, 0, .18, -.3); for (const s of [-1, 1]) mk(Bx(.06, .5, .24), hairM, head, s * .29, .22, -.12); }
    if (sp.style === "bun") mk(Bx(.22, .2, .22), hairM, head, 0, .63, -.1);
    if (sp.style === "bob") { for (const s of [-1, 1]) mk(Bx(.06, .36, .44), hairM, head, s * .29, .3, -.03); mk(Bx(.58, .4, .08), hairM, head, 0, .3, -.3); }
    if (sp.style === "puff") mk(Bx(.44, .3, .4), hairM, head, 0, .66, -.04);
  }
  const sh = [], el = [], hand = [], hip = [], knee = [];
  for (let k = 0; k < 2; k++) {
    const s = k ? 1 : -1;
    const a = new THREE.Group(); a.position.set(s * .37, .56, 0); torso.add(a); sh.push(a);
    mk(Bx(.17, .32, .18), topM, a, 0, -.13, 0);
    if (sp.band && k === 0) { mk(Bx(.19, .13, .2), M("#16171A"), a, 0, -.14, 0); mk(Bx(.012, .07, .1), M("#F4F1EA"), a, -.1, -.14, 0); }
    const e = new THREE.Group(); e.position.y = -.29; a.add(e); el.push(e);
    mk(Bx(.16, .27, .17), sp.topStyle === "tee" ? skinM : topM, e, 0, -.13, 0);
    hand.push(mk(Bx(.15, .13, .16), skinM, e, 0, -.32, 0));
    const h = new THREE.Group(); h.position.set(s * .135, 0, 0); hips.add(h); hip.push(h);
    mk(Bx(.23, .42, .25), pantsM, h, 0, -.19, 0);
    const kn = new THREE.Group(); kn.position.y = -.4; h.add(kn); knee.push(kn);
    mk(Bx(.22, .34, .24), pantsM, kn, 0, -.17, 0);
    mk(Bx(.24, .09, .32), shoeM, kn, 0, -.37, .04);
  }
  const P = { sp, root, hips, torso, head, sh, el, hand, hip, knee, faceM, seed: hash(sp.id.length * 7.3 + sp.id.charCodeAt(sp.id.length - 1)) * 10 };
  if (sp.flag) {            // the guide's pole and pennant, held along the right forearm
    const pole = new THREE.Mesh(new THREE.CylinderGeometry(.013, .013, 1.5, 8), metal(0xD9DCE0, .35)); pole.position.set(0, -1.0, .06); pole.castShadow = true; el[1].add(pole);
    const pg = new THREE.BufferGeometry(); pg.setAttribute("position", new THREE.Float32BufferAttribute([0, -.02, 0, 0, -.36, 0, 0, -.19, .56], 3)); pg.computeVertexNormals();
    const pen = new THREE.Group(); pen.position.set(0, -1.38, .06); el[1].add(pen);
    const pm = new THREE.Mesh(pg, new THREE.MeshStandardMaterial({ color: 0xF6C52E, roughness: .7, side: THREE.DoubleSide })); pm.castShadow = true; pen.add(pm);
    P.pen = pen;
  }
  if (sp.permit) { const pp = mk(Bx(.2, .27, .012), M("#FBFAF5"), el[0], 0, -.44, .06); P.permit = pp; mk(Bx(.14, .03, .014), M("#3A6FD0"), el[0], 0, -.36, .06).visible = true; }
  if (sp.phone) mk(Bx(.1, .19, .016), M("#15161A"), el[1], 0, -.44, .07);
  return P;
}
const pose = (o = {}) => ({ x: 0, y: 0, z: 0, ry: 0, lean: 0, tw: 0, hy: 0, hp: 0, hr: 0, a: [[.07, .08, .15], [.07, .08, .15]], l: [[0, 0], [0, 0]], ...o });
function applyPose(P, p) {
  P.root.position.set(p.x, p.y, p.z); P.root.rotation.y = p.ry;
  P.torso.rotation.set(p.lean, p.tw, 0);
  P.head.rotation.set(p.hp, p.hy, p.hr);
  for (let k = 0; k < 2; k++) {
    P.sh[k].rotation.set(-p.a[k][0], 0, (k ? 1 : -1) * p.a[k][1]);
    P.el[k].rotation.x = -p.a[k][2];
    P.hip[k].rotation.x = -p.l[k][0];
    P.knee[k].rotation.x = p.l[k][1];
  }
}
const blinkAt = (seed, t) => { const p = 2.8 + hash(seed) * 1.7, u = (t + hash(seed * 3) * 7) % p; return u < .13; };
let NOW = 0;
function setFace(P, f) {
  let eyes = f.eyes || "open";
  if ((eyes === "open" || eyes === "side") && blinkAt(P.seed, NOW)) eyes = "closed";
  let mouth = f.mouth || "smile";
  if (f.talk) { const ph = Math.floor(NOW * 8.5 + P.seed) % 3; mouth = ph === 0 ? (f.mouth || "smile") : (ph === 1 ? "talk" : "o"); }
  const tx = faceTex(P.sp, eyes, mouth, f.brows || "flat");
  if (P.faceM.map !== tx) { P.faceM.map = tx; P.faceM.needsUpdate = true; }
}
function walk(p, ph, amp = 1) {
  const s = Math.sin(ph), c = Math.cos(ph);
  return { ...p, y: p.y + .035 * Math.abs(c) * amp, l: [[.42 * s * amp, (.35 + .3 * Math.max(0, -c)) * amp * (s < 0 ? 1 : .3)], [-.42 * s * amp, (.35 + .3 * Math.max(0, c)) * amp * (s > 0 ? 1 : .3)]],
    a: [[lerp(p.a[0][0], -.38 * s, amp), .1, lerp(p.a[0][2], .25, amp)], [lerp(p.a[1][0], .38 * s, amp), .1, lerp(p.a[1][2], .25, amp)]] };
}
const idle = (p, t, seed) => ({ ...p, lean: p.lean + .012 * Math.sin(t * 1.3 + seed), hr: p.hr + .025 * Math.sin(t * .9 + seed * 2), hy: p.hy + .04 * Math.sin(t * .6 + seed) });
function placeChar(P, vis, p, f) { P.root.visible = !!vis; if (!vis) return; applyPose(P, p); setFace(P, f || {}); }
const FLAGARM = [.95, .12, PI - .95];
const STRIDE = 4.9;      // walk-cycle radians per metre

// the cast: a guide, seven visitors, a soldier, three villagers far away
const CAST = new THREE.Group(); scene.add(CAST);
const SPEC = {
  guide: { id: "guide", skin: "#F0C49C", hair: "#1E1B18", style: "cap", cap: "#F4F1EA", lash: true, top: "#D9483B", topStyle: "hoodie", pants: "#2E3A55", shoe: "#FFFDF8", lanyard: true, flag: true, permit: true, s: .96 },
  t1: { id: "t1", skin: "#B57D58", hair: "#1E1B18", style: "short", top: "#23345E", topStyle: "hoodie", pants: "#6B665E", shoe: "#FFFDF8", pack: "#E8735A", cam: true, s: 1 },
  t2: { id: "t2", skin: "#F3CBA5", hair: "#B88A4A", style: "long", lash: true, top: "#EFE6D6", topStyle: "cardigan", pants: "#8FB6E0", shoe: "#7A2E2E", pack: "#2F6F5E", s: .94 },
  t3: { id: "t3", skin: "#8E5E40", hair: "#1E1B18", style: "puff", lash: true, top: "#F2B33D", topStyle: "tee", pants: "#2E3A55", shoe: "#1E1B18", phone: true, s: .97 },
  t4: { id: "t4", skin: "#E2AE86", hair: "#D8D4CC", style: "cap", cap: "#3A5A8C", glasses: "#1E1B18", top: "#4E6B4A", topStyle: "jacket", pants: "#C9B79A", shoe: "#3A2618", s: .98 },
  t5: { id: "t5", skin: "#C68E68", hair: "#3B2A1E", style: "bun", lash: true, top: "#7E5BB0", topStyle: "tee", pants: "#3A3A3A", shoe: "#FFFDF8", pack: "#F2B33D", s: .93 },
  t6: { id: "t6", skin: "#F0C49C", hair: "#8A4A2A", style: "short", beard: "#8A4A2A", top: "#2F6F5E", topStyle: "hoodie", pants: "#C9B79A", shoe: "#3A2618", cam: true, s: 1.03 },
  t7: { id: "t7", skin: "#A8714C", hair: "#1E1B18", style: "bob", lash: true, top: "#5B7FC4", topStyle: "cardigan", pants: "#26282C", shoe: "#E8735A", s: .92 },
  sold: { id: "sold", skin: "#E2AE86", hair: "#1E1B18", style: "cap", cap: "#4B5535", top: "#5C6642", topStyle: "camo", pants: "#525B3B", shoe: "#1A1B1E", band: true, s: 1.03 },
  v1: { id: "v1", skin: "#E2AE86", hair: "#1E1B18", style: "short", top: "#4A5A6A", topStyle: "tee", pants: "#3A3A3A", shoe: "#1E1B18", s: 1 },
  v2: { id: "v2", skin: "#F0C49C", hair: "#1E1B18", style: "bob", lash: true, top: "#8A8F72", topStyle: "cardigan", pants: "#2E3A55", shoe: "#1E1B18", s: .95 },
  v3: { id: "v3", skin: "#E2AE86", hair: "#1E1B18", style: "cap", cap: "#5C6642", top: "#6B6F4E", topStyle: "tee", pants: "#4A4A40", shoe: "#1E1B18", s: 1 },
};
const C = {};
const GROUP = ["guide", "t1", "t2", "t3", "t4", "t5", "t6", "t7"];

// ---------------------------------------------------------------- sky, far ridges, ground (shared by all shots)
let sky, ridges, ground, patches, birds;
const periodic = (a, s) => .5 + .5 * (Math.sin(3 * a + s) * .46 + Math.sin(7 * a + 2.1 * s) * .27 + Math.sin(13 * a + .7 * s) * .16 + Math.sin(29 * a + 1.3 * s) * .08 + Math.sin(53 * a + 2.9 * s) * .03);
function ridgeRing(R, h0, h1, col, seed, base) {
  const N = 420, pos = [], colr = [], idx = [];
  const top = new THREE.Color(col), bot = new THREE.Color(base);
  for (let i = 0; i <= N; i++) {
    const a = i / N * PI * 2, h = h0 + (h1 - h0) * periodic(a, seed);
    pos.push(R * Math.cos(a), -60, R * Math.sin(a), R * Math.cos(a), h, R * Math.sin(a));
    colr.push(bot.r, bot.g, bot.b, top.r, top.g, top.b);
    if (i < N) { const k = i * 2; idx.push(k, k + 1, k + 2, k + 1, k + 3, k + 2); }
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute("position", new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute("color", new THREE.Float32BufferAttribute(colr, 3)); g.setIndex(idx);
  const m = new THREE.Mesh(g, new THREE.MeshBasicMaterial({ vertexColors: true, fog: false, side: THREE.DoubleSide }));
  ridges.add(m); return m;
}
function buildWorld() {
  PARENT = scene;
  sky = new THREE.Mesh(new THREE.SphereGeometry(5200, 48, 24), new THREE.MeshBasicMaterial({ side: THREE.BackSide, fog: false, depthWrite: false, map: tex(2048, 1024, (g, w, h) => {
    const gr = g.createLinearGradient(0, 0, 0, h * .5);
    gr.addColorStop(0, "#2C6CC4"); gr.addColorStop(.55, "#4688DA"); gr.addColorStop(.8, "#6EA8E6"); gr.addColorStop(.92, "#A3CBEE"); gr.addColorStop(1, "#DDE9F0");
    g.fillStyle = gr; g.fillRect(0, 0, w, h * .5); g.fillStyle = "#DDE9F0"; g.fillRect(0, h * .5, w, h * .5);
    for (let k = 0; k < 90; k++) {          // soft cumulus bands above the horizon
      const cx = hash(k * 3.7) * w, cy = h * (.33 + hash(k * 5.1) * .14), n = 5 + Math.floor(hash(k * 2.3) * 6);
      for (let j = 0; j < n; j++) {
        const x = cx + (hash(k * 11 + j) - .5) * 190, y = cy + (hash(k * 13 + j * 3) - .5) * 20, r = 26 + hash(k * 17 + j * 7) * 46;
        for (const dx of [-w, 0, w]) { const rg = g.createRadialGradient(x + dx, y, 0, x + dx, y, r); rg.addColorStop(0, "rgba(255,255,255,.4)"); rg.addColorStop(1, "rgba(255,255,255,0)"); g.save(); g.translate(0, y); g.scale(1, .42); g.translate(0, -y); g.fillStyle = rg; g.fillRect(x + dx - r, y - r, r * 2, r * 2); g.restore(); }
      }
    }
  }) }));
  sky.renderOrder = -10; scene.add(sky);
  ridges = new THREE.Group(); scene.add(ridges);
  ridgeRing(2600, 190, 430, "#A7BDD0", 1.7, "#C6D6E1");
  ridgeRing(1900, 120, 300, "#8FA9BE", 4.1, "#BFD1DC");
  ridgeRing(1300, 70, 190, "#7E9C93", 8.3, "#B4C8CC");
  ridgeRing(860, 30, 120, "#6E8F6E", 12.9, "#A9BEB0");
  ground = flat(7000, 7000, new THREE.MeshStandardMaterial({ map: rep(noiseTex("#71864E", 1, .06, 128, 26), 700, 700), roughness: .95 }), 0, 0, 0, scene);
  { // large dry and dark patches, as vertex colours on a finer plane around the action
    const g = new THREE.PlaneGeometry(560, 560, 280, 280), pos = g.attributes.position, col = new Float32Array(pos.count * 3);
    const vn = (x, y) => { const ix = Math.floor(x), iy = Math.floor(y), fx = sm(x - ix), fy = sm(y - iy), h2 = (a, b) => hash(a * 157.31 + b * 311.7); return lerp(lerp(h2(ix, iy), h2(ix + 1, iy), fx), lerp(h2(ix, iy + 1), h2(ix + 1, iy + 1), fx), fy); };
    for (let i = 0; i < pos.count; i++) {
      const x = pos.getX(i), y = pos.getY(i), n = .6 * vn(x / 17 + 40, y / 17 + 40) + .4 * vn(x / 6 + 90, y / 6 + 90);
      const dry = ss(n, .52, .78), dark = ss(n, .46, .2), edge = 1 - ss(Math.max(Math.abs(x), Math.abs(y)), 200, 280);
      col[i * 3] = lerp(1, lerp(1, 1.42, dry) * lerp(1, .78, dark), edge); col[i * 3 + 1] = lerp(1, lerp(1, 1.2, dry) * lerp(1, .86, dark), edge); col[i * 3 + 2] = lerp(1, lerp(1, .8, dry) * lerp(1, .78, dark), edge);
    }
    g.setAttribute("color", new THREE.BufferAttribute(col, 3));
    patches = add(new THREE.Mesh(g, new THREE.MeshStandardMaterial({ map: rep(noiseTex("#71864E", 1, .06, 128, 26), 56, 56), roughness: .95, vertexColors: true })), false, true, scene);
    patches.rotation.x = -PI / 2; patches.position.set(0, 0, -40); ground.position.y = -.3;
  }
  // a small flock, placed per shot
  birds = new THREE.Group(); scene.add(birds);
  const bm = new THREE.MeshBasicMaterial({ color: 0x2A2E33, side: THREE.DoubleSide, fog: false });
  for (let i = 0; i < 7; i++) {
    const b = new THREE.Group();
    for (const s of [-1, 1]) { const g = new THREE.BufferGeometry(); g.setAttribute("position", new THREE.Float32BufferAttribute([0, 0, -.12, 0, 0, .12, s * .62, 0, .05], 3)); const w = new THREE.Mesh(g, bm); b.add(w); }
    birds.add(b);
  }
}
function flock(t, ox, oy, oz, vx, vz, sc, spread = 1) {
  birds.visible = true;
  birds.children.forEach((b, i) => {
    const row = Math.ceil(i / 2), side = i % 2 ? 1 : -1;
    b.position.set(ox + vx * t - row * 1.6 * sc * spread * Math.sign(vx || 1) + hash(i * 3.3) * sc, oy + Math.sin(t * 1.3 + i) * .4 * sc + row * .35 * sc, oz + vz * t + side * row * 1.5 * sc * spread);
    b.scale.setScalar(sc); b.rotation.y = Math.atan2(vx, vz);
    const f = Math.sin(t * 9 + i * 1.9) * .7;
    b.children[0].rotation.z = f; b.children[1].rotation.z = -f;
  });
}

// ---------------------------------------------------------------- shared props
let chainM, wireM, steelM, asphT, concT, mineM;
class Helix extends THREE.Curve {
  constructor(L, r, pitch) { super(); this.L = L; this.r = r; this.n = L / pitch; }
  getPoint(u, target = new THREE.Vector3()) { const a = u * this.n * PI * 2, r = this.r * (1 + .12 * Math.sin(a * .137)); return target.set(u * this.L, r * Math.cos(a), r * Math.sin(a)); }
}
// a chain-link fence along local +x, with barbed strands and a concertina coil on top
function fence(L, parent, o = {}) {
  const g = new THREE.Group(); parent.add(g);
  const hgt = 2.6;
  for (let x = 0; x <= L + .01; x += 3) { cyl(.05, .05, hgt + .25, steelM, x, (hgt + .25) / 2, 0, 10, { parent: g }); box(.05, .46, .05, steelM, x, hgt + .32, .14, { parent: g, rx: .62 }); }
  for (const y of [.08, hgt]) box(L, .045, .045, steelM, L / 2, y, 0, { parent: g });
  const m = chainM.clone(); m.map = rep(chainM.map, L / .17, hgt / .17);
  const p = add(new THREE.Mesh(new THREE.PlaneGeometry(L, hgt), m), false, false, g); p.position.set(L / 2, hgt / 2, 0);
  for (const [y, z] of [[hgt + .2, .1], [hgt + .34, .19], [hgt + .48, .28]]) box(L, .012, .012, wireM, L / 2, y, z, { parent: g, cast: false });
  if (!o.noCoil) { const coil = add(new THREE.Mesh(new THREE.TubeGeometry(new Helix(L, .26, .34), Math.round(L / .34 * 22), .0115, 5, false), wireM), true, false, g); coil.position.set(0, hgt + .36, -.06); }
  return g;
}
function mineSign(parent, x, y, z, rz = 0) {
  const s = board(.66, .62, mineM, x, y, z, 0, parent); s.rotation.z = rz; s.castShadow = true; return s;
}
function tree(x, y, z, s, kind, parent, seed = 0) {
  const g = new THREE.Group(); g.position.set(x, y, z); g.scale.setScalar(s); g.rotation.y = hash(seed * 7.7) * 6; parent.add(g);
  cyl(.11, .15, 1.5, "#5A4634", 0, .75, 0, 7, { parent: g });
  if (kind === 0) { const c = ["#3D6638", "#487541", "#55803F", "#487541", "#3D6638", "#B58A30", "#C46E2E", "#A8842E", "#9C4E2C"][Math.floor(hash(seed * 3.1) * 8.99)]; for (const [yy, r, xx, zz] of [[2.2, 1.25, 0, 0], [2.9, .95, .45, .2], [2.6, .9, -.5, -.3], [3.4, .7, -.05, .1]]) { const b = add(new THREE.Mesh(new THREE.IcosahedronGeometry(r, 1), cm(c)), true, true, g); b.position.set(xx, yy, zz); b.material.flatShading = true; } }
  else { const c = ["#2F5236", "#35593A"][Math.floor(hash(seed * 5.3) * 1.99)]; for (const [yy, r, h] of [[1.9, 1.15, 1.7], [2.9, .9, 1.5], [3.8, .6, 1.3]]) { const b = add(new THREE.Mesh(new THREE.ConeGeometry(r, h, 8), cm(c)), true, true, g); b.position.y = yy; b.material.flatShading = true; } }
  return g;
}
// low bushes and grass clumps, instanced; skip(x, z) keeps roads clear
function bushes(parent, n, x0, x1, z0, z1, skip, seed = 0) {
  const inst = new THREE.InstancedMesh(new THREE.IcosahedronGeometry(1, 0), new THREE.MeshStandardMaterial({ roughness: .95, flatShading: true }), n), dm = new THREE.Object3D(), col = new THREE.Color();
  for (let k = 0; k < n; k++) {
    let x = lerp(x0, x1, hash(k * 1.37 + seed)), z = lerp(z0, z1, hash(k * 2.91 + seed)), s = .14 + hash(k * 4.7 + seed) * .34;
    if (skip(x, z)) s = 0;
    dm.position.set(x, s * .45, z); dm.scale.set(s * 1.25, s * .8, s * 1.1); dm.rotation.set(0, hash(k * 6.3) * 6, 0); dm.updateMatrix(); inst.setMatrixAt(k, dm.matrix);
    col.set(["#55783F", "#63843F", "#5E7C42", "#8E8A48", "#476A3A", "#6C7E44"][Math.floor(hash(k * 8.1 + seed) * 5.99)]); inst.setColorAt(k, col);
  }
  inst.castShadow = true; inst.receiveShadow = true; parent.add(inst); return inst;
}
// camera path through keys [t, [px,py,pz], [lx,ly,lz]]: Catmull-Rom in space, with the timing smoothed across the keys
function camSpline(keys) {
  const n = keys.length - 1, ts = keys.map((k) => k[0]);
  const P = new THREE.CatmullRomCurve3(keys.map((k) => v3(...k[1])), false, "centripetal"), L = new THREE.CatmullRomCurve3(keys.map((k) => v3(...k[2])), false, "centripetal");
  const g = (t) => { if (t <= ts[0]) return (t - ts[0]) / (ts[1] - ts[0]) / n; if (t >= ts[n]) return 1 + (t - ts[n]) / (ts[n] - ts[n - 1]) / n; let i = 0; while (t > ts[i + 1]) i++; return (i + (t - ts[i]) / (ts[i + 1] - ts[i])) / n; };
  return (t) => { let u = 0; for (let j = -5; j <= 5; j++) u += g(t + j * .09); u = clamp(u / 11); return { p: P.getPoint(u), l: L.getPoint(u) }; };
}
function booth(parent, x, z, ry = 0) {
  const g = new THREE.Group(); g.position.set(x, 0, z); g.rotation.y = ry; parent.add(g);
  box(1.7, 2.3, 1.7, "#E6E2D6", 0, 1.15, 0, { parent: g });
  box(1.72, .5, 1.72, "#566042", 0, .25, 0, { parent: g });
  box(2.1, .12, 2.1, "#3F4A33", 0, 2.37, 0, { parent: g });
  box(1.1, .8, .04, gloss(0x1C2A36), 0, 1.55, .86, { parent: g }); box(.04, .8, 1.1, gloss(0x1C2A36), -.86, 1.55, 0, { parent: g }); box(.04, .8, 1.1, gloss(0x1C2A36), .86, 1.55, 0, { parent: g });
  return g;
}
function bus(parent, x, z, ry, sideM, frontM) {
  const g = new THREE.Group(); g.position.set(x, 0, z); g.rotation.y = ry; parent.add(g);
  const bodyM = mat("#F2F1EC", { roughness: .5 }), dark = gloss(0x16212C);
  box(10.4, 2.75, 2.5, [frontM, frontM, bodyM, bodyM, sideM, sideM], 0, 1.85, 0, { parent: g });
  box(10.44, .14, 2.54, "#2D5FA8", 0, .6, 0, { parent: g }); box(10.2, .1, 2.3, bodyM, 0, 3.27, 0, { parent: g });
  box(.06, 1.25, 2.1, dark, 5.21, 2.3, 0, { parent: g });
  for (const wx of [-3.4, 3.3]) for (const wz of [-1.2, 1.2]) { const w = cyl(.5, .5, .32, "#1B1C1F", wx, .5, wz, 18, { parent: g, rx: PI / 2 }); const hub = cyl(.24, .24, .34, "#B9BCC0", wx, .5, wz, 12, { parent: g, rx: PI / 2 }); }
  return g;
}

// ---------------------------------------------------------------- texture set (drawn after the fonts load)
const T = {};
function buildTextures() {
  asphT = noiseTex("#55585C", 3, .08, 128, 10); concT = tex(128, 128, (g) => { px(g, "#BDB9AE", 0, 0, 128, 128); for (let i = 0; i < 2; i++) for (let j = 0; j < 2; j++) { g.fillStyle = hash(i * 5 + j * 3) > .5 ? "rgba(255,255,255,.05)" : "rgba(0,0,0,.05)"; g.fillRect(i * 64, j * 64, 64, 64); } for (let k = 0; k < 2; k++) { px(g, "#9F9A8F", k * 64, 0, 2, 128); px(g, "#9F9A8F", 0, k * 64, 128, 2); } for (let i = 0; i < 900; i++) { g.fillStyle = `rgba(0,0,0,${hash(i * 3.3) * .06})`; g.fillRect(hash(i) * 128, hash(i * 1.7) * 128, 2, 2); } });
  steelM = metal(0x9AA1A8, .5); wireM = metal(0xB4BAC0, .42);
  chainM = new THREE.MeshStandardMaterial({ map: tex(64, 64, (g) => { g.clearRect(0, 0, 64, 64); g.strokeStyle = "#AEB4BA"; g.lineWidth = 3.8; g.lineCap = "square"; for (const o of [-64, 0, 64]) { g.beginPath(); g.moveTo(o, 0); g.lineTo(o + 64, 64); g.stroke(); g.beginPath(); g.moveTo(o + 64, 0); g.lineTo(o, 64); g.stroke(); } }), roughness: .5, metalness: .6, side: THREE.DoubleSide, alphaToCoverage: true, alphaTest: .08, envMap: ENV, envMapIntensity: .5 });
  mineM = new THREE.MeshStandardMaterial({ map: tex(256, 240, (g) => { g.clearRect(0, 0, 256, 240); g.beginPath(); g.moveTo(6, 8); g.lineTo(250, 8); g.lineTo(128, 234); g.closePath(); g.fillStyle = "#C61F1C"; g.fill(); g.lineJoin = "round"; g.lineWidth = 9; g.strokeStyle = "#F7F3E8"; g.stroke(); g.fillStyle = "#FFF7D6"; g.textAlign = "center"; g.textBaseline = "middle"; g.font = KR(56); g.fillText("지뢰", 128, 66); g.font = EN(44); g.fillText("MINE", 128, 124); }), roughness: .6, side: THREE.DoubleSide, alphaTest: .5 });
  T.camo = tex(128, 128, (g) => { px(g, CAMO[0], 0, 0, 128, 128); for (let k = 0; k < 70; k++) { g.fillStyle = CAMO[1 + Math.floor(hash(k * 3.3) * 2.99)]; g.beginPath(); g.ellipse(hash(k * 1.3) * 128, hash(k * 2.9) * 128, 6 + hash(k * 4.1) * 16, 4 + hash(k * 6.7) * 9, hash(k * 8.3) * 3, 0, 7); g.fill(); } });
  T.brown = tex(640, 220, (g) => { rr(g, 4, 4, 632, 212, 18); g.fillStyle = "#6A3F22"; g.fill(); g.lineWidth = 7; g.strokeStyle = "#F7F3E8"; g.stroke(); g.fillStyle = "#F7F3E8"; g.textBaseline = "middle"; g.font = KR(78); g.fillText("도라전망대", 34, 76); g.font = EN(58); g.fillText("DORA OBSERVATORY", 36, 160); g.beginPath(); g.moveTo(596, 40); g.lineTo(596, 110); g.lineTo(574, 88); g.lineTo(520, 142); g.lineTo(494, 116); g.lineTo(548, 62); g.lineTo(526, 40); g.closePath(); g.fill(); });
  T.obs = tex(1280, 180, (g) => { px(g, "#1F3352", 0, 0, 1280, 180); g.fillStyle = "#F7F3E8"; g.textBaseline = "middle"; g.font = KR(98); g.fillText("도라전망대", 44, 94); g.font = EN(96); g.fillText("DORA OBSERVATORY", 560, 96); });
  T.slogan = tex(1280, 150, (g) => { g.clearRect(0, 0, 1280, 150); g.fillStyle = "#F7F3E8"; g.textAlign = "center"; g.textBaseline = "middle"; g.font = KR(74); g.fillText("분단의 끝, 통일의 시작", 640, 52); g.font = EN(40, 700); g.fillText("END OF SEPARATION, BEGINNING OF UNIFICATION", 640, 120); });
  T.restricted = tex(512, 300, (g) => { rr(g, 5, 5, 502, 290, 14); g.fillStyle = "#FBFAF5"; g.fill(); g.lineWidth = 12; g.strokeStyle = "#C61F1C"; g.stroke(); g.textAlign = "center"; g.textBaseline = "middle"; g.fillStyle = "#C61F1C"; g.font = KR(100); g.fillText("출입통제", 256, 108); g.fillStyle = "#16171A"; g.font = EN(66); g.fillText("RESTRICTED AREA", 256, 218); });
  T.nophoto = tex(512, 300, (g) => { rr(g, 5, 5, 502, 290, 14); g.fillStyle = "#FBFAF5"; g.fill(); g.lineWidth = 12; g.strokeStyle = "#C61F1C"; g.stroke(); g.fillStyle = "#16171A"; rr(g, 46, 92, 124, 84, 12); g.fill(); g.fillRect(82, 74, 50, 22); g.fillStyle = "#FBFAF5"; g.beginPath(); g.arc(108, 134, 26, 0, 7); g.fill(); g.fillStyle = "#16171A"; g.beginPath(); g.arc(108, 134, 15, 0, 7); g.fill(); g.strokeStyle = "#C61F1C"; g.lineWidth = 13; g.beginPath(); g.arc(108, 130, 78, 0, 7); g.stroke(); g.beginPath(); g.moveTo(53, 75); g.lineTo(163, 185); g.stroke(); g.textAlign = "left"; g.textBaseline = "middle"; g.fillStyle = "#C61F1C"; g.font = KR(74); g.fillText("촬영금지", 212, 104); g.fillStyle = "#16171A"; g.font = EN(44); g.fillText("NO PHOTOGRAPHY", 214, 178); g.font = EN(30, 700); g.fillText("BEYOND THIS LINE", 214, 222); });
  T.stopDisc = tex(256, 256, (g) => { g.clearRect(0, 0, 256, 256); g.fillStyle = "#F7F3E8"; g.beginPath(); g.arc(128, 128, 126, 0, 7); g.fill(); g.fillStyle = "#C61F1C"; g.beginPath(); g.arc(128, 128, 112, 0, 7); g.fill(); g.fillStyle = "#F7F3E8"; g.textAlign = "center"; g.textBaseline = "middle"; g.font = KR(92); g.fillText("정지", 128, 100); g.font = EN(60); g.fillText("STOP", 128, 176); });
  T.stencil = tex(1024, 256, (g) => { g.clearRect(0, 0, 1024, 256); g.fillStyle = "#F4C62E"; g.textAlign = "center"; g.textBaseline = "middle"; g.font = EN(236); g.fillText("STOP", 290, 138); g.font = KR(186); g.fillText("정지", 770, 126); g.globalCompositeOperation = "destination-out"; for (let i = 0; i < 2600; i++) { g.fillStyle = `rgba(0,0,0,${.25 + hash(i * 2.1) * .5})`; g.fillRect(hash(i * 1.1) * 1024, hash(i * 3.7) * 256, 2 + hash(i * 5.3) * 5, 2 + hash(i * 7.9) * 3); } });
  T.photoline = tex(1024, 140, (g) => { g.clearRect(0, 0, 1024, 140); g.fillStyle = "#F4C62E"; g.textAlign = "center"; g.textBaseline = "middle"; g.font = EN(118); g.fillText("PHOTO LINE", 300, 76); g.font = KR(98); g.fillText("포토라인", 780, 70); g.globalCompositeOperation = "destination-out"; for (let i = 0; i < 1500; i++) { g.fillStyle = `rgba(0,0,0,${.25 + hash(i * 2.1) * .5})`; g.fillRect(hash(i * 1.1) * 1024, hash(i * 3.7) * 140, 2 + hash(i * 5.3) * 5, 2 + hash(i * 7.9) * 3); } });
  T.stripes = tex(512, 32, (g) => { for (let k = 0; k < 8; k++) px(g, k % 2 ? "#F7F3E8" : "#D12A22", k * 64, 0, 64, 32); });
  T.hazard = tex(64, 64, (g) => { px(g, "#F4C62E", 0, 0, 64, 64); g.fillStyle = "#16171A"; for (let k = -2; k < 4; k++) { g.beginPath(); g.moveTo(k * 32, 0); g.lineTo(k * 32 + 16, 0); g.lineTo(k * 32 + 48, 64); g.lineTo(k * 32 + 32, 64); g.closePath(); g.fill(); } });
  T.busSide = tex(1024, 280, (g) => { px(g, "#F2F1EC", 0, 0, 1024, 280); px(g, "#2D5FA8", 0, 196, 1024, 30); px(g, "#F0B429", 0, 226, 1024, 8); g.fillStyle = "#18232E"; for (let k = 0; k < 7; k++) { rr(g, 40 + k * 138, 34, 122, 92, 10); g.fill(); } g.fillStyle = "#2D5FA8"; g.textBaseline = "middle"; g.font = EN(50); g.fillText("DMZ TOUR", 52, 164); g.font = KR(34); g.fillText("디엠지 투어", 270, 164); });
  T.busFront = tex(128, 128, (g) => { px(g, "#F2F1EC", 0, 0, 128, 128); px(g, "#2D5FA8", 0, 90, 128, 14); });
  T.tile = rep(concT, 1, 1);
  T.lattice = tex(64, 64, (g) => { g.clearRect(0, 0, 64, 64); g.strokeStyle = "#E3E6E8"; g.lineWidth = 7; g.strokeRect(2, 0, 60, 64); g.lineWidth = 4; g.beginPath(); g.moveTo(4, 2); g.lineTo(60, 62); g.moveTo(60, 2); g.lineTo(4, 62); g.stroke(); g.lineWidth = 4; g.beginPath(); g.moveTo(0, 62); g.lineTo(64, 62); g.stroke(); });
  T.dprk = tex(512, 256, (g) => { px(g, "#ED1C27", 0, 0, 512, 256); px(g, "#024FA2", 0, 0, 512, 43); px(g, "#024FA2", 0, 213, 512, 43); px(g, "#FFFFFF", 0, 43, 512, 7); px(g, "#FFFFFF", 0, 206, 512, 7); g.fillStyle = "#FFFFFF"; g.beginPath(); g.arc(170, 128, 52, 0, 7); g.fill(); g.fillStyle = "#ED1C27"; g.beginPath(); for (let k = 0; k < 10; k++) { const a = -PI / 2 + k * PI / 5, r = k % 2 ? 19.5 : 51; g.lineTo(170 + Math.cos(a) * r, 128 + Math.sin(a) * r); } g.closePath(); g.fill(); });
}
const winTex = (wall, trim) => tex(64, 64, (g) => { px(g, wall, 0, 0, 64, 64); px(g, shc(wall, -.1), 0, 58, 64, 6); px(g, trim, 14, 12, 36, 34); px(g, "#3A4A58", 17, 15, 30, 28); px(g, "#56697A", 17, 15, 14, 28); px(g, trim, 31, 15, 2, 28); });

// ================================================================= SHOT 1: along the fence
let A, B, D;
const HILL = { cx: 34, cy: -2.5, cz: -56, sx: 48, sy: 14.5, sz: 31 };
const hillY = (x, z, Hh = HILL, floor = 0) => { const q = 1 - ((x - Hh.cx) / Hh.sx) ** 2 - ((z - Hh.cz) / Hh.sz) ** 2; return q > 0 ? Math.max(floor, Hh.cy + Hh.sy * Math.sqrt(q)) : floor; };
function buildWalk() {
  A = mkSet("walk");
  flat(160, 3.7, new THREE.MeshStandardMaterial({ map: rep(asphT, 60, 1.4), roughness: .9 }), 0, .012, 0);
  for (const z of [-1.7, 1.7]) box(160, .012, .1, "#E3DFD2", 0, .02, z, { cast: false });
  flat(160, 1.5, new THREE.MeshStandardMaterial({ map: rep(noiseTex("#9C9682", 7, .09), 80, 1), roughness: .95 }), 0, .008, 2.55);
  const f = fence(110, A); f.position.set(-55, 0, 3.05);
  for (const [x, rz] of [[-8.75, .05], [-.6, -.04], [8.2, .03], [16.4, -.05], [-17.5, .02]]) mineSign(A, x, .98, 3.11, rz);
  // the hill and the observatory on it
  const hill = add(new THREE.Mesh(new THREE.SphereGeometry(1, 56, 28), new THREE.MeshStandardMaterial({ map: rep(noiseTex("#5F7F45", 11, .07, 128, 20), 30, 16), roughness: .95 })), false, true);
  hill.scale.set(HILL.sx, HILL.sy, HILL.sz); hill.position.set(HILL.cx, HILL.cy, HILL.cz);
  const ob = new THREE.Group(); ob.position.set(34, 11.4, -56); A.add(ob);
  box(27, 4.6, 11, new THREE.MeshStandardMaterial({ map: rep(T.camo, 7, 1.3), roughness: .9 }), 0, 2.3, 0, { parent: ob, uv: true });
  box(25.6, 2.5, 11.3, gloss(0x24384C), 0, 5.75, 0, { parent: ob });
  for (let k = 0; k < 9; k++) box(.22, 2.5, 11.4, "#D9D5C9", -12.8 + k * 3.2, 5.75, 0, { parent: ob });
  box(29, .5, 13, "#E0DCCF", 0, 7.25, 0, { parent: ob }); box(29, .3, 13, "#E0DCCF", 0, 4.5, 0, { parent: ob });
  for (let k = 0; k < 15; k++) box(.07, 1.05, .07, steelM, -14 + k * 2, 8.0, 6.3, { parent: ob, cast: false });
  box(28.2, .07, .07, steelM, 0, 8.52, 6.3, { parent: ob, cast: false });
  for (let k = 0; k < 6; k++) { box(.1, 1.1, .1, "#2A2D33", -10 + k * 4, 8.05, 5.6, { parent: ob }); box(.42, .3, .5, "#2D5FA8", -10 + k * 4, 8.7, 5.6, { parent: ob }); }
  board(14, 1.97, new THREE.MeshBasicMaterial({ map: T.obs, toneMapped: true }), 0, 2.5, 5.56, 0, ob);
  board(15.5, 1.82, new THREE.MeshBasicMaterial({ map: T.slogan, transparent: true }), 0, 5.75, 5.72, 0, ob);
  // roadside: the booth, the brown sign, the tour bus, a watchtower
  booth(A, 9.4, -5.6);
  const sg = new THREE.Group(); sg.position.set(14.4, 0, -5.9); A.add(sg);
  for (const x of [-1.5, 1.5]) cyl(.06, .06, 3.3, steelM, x, 1.65, 0, 8, { parent: sg });
  box(3.9, 1.34, .06, "#4A2C18", 0, 2.6, -.01, { parent: sg }); board(3.9, 1.34, new THREE.MeshStandardMaterial({ map: T.brown, roughness: .6 }), 0, 2.6, .03, 0, sg);
  bus(A, -19, -5.8, 0, new THREE.MeshStandardMaterial({ map: T.busSide, roughness: .45 }), new THREE.MeshStandardMaterial({ map: T.busFront, roughness: .45 }));
  const wt = new THREE.Group(); wt.position.set(-34, 0, -30); A.add(wt);
  for (const [x, z] of [[-1.3, -1.3], [1.3, -1.3], [-1.3, 1.3], [1.3, 1.3]]) box(.18, 9, .18, "#565B50", x, 4.5, z, { parent: wt });
  for (let k = 0; k < 3; k++) { box(2.8, .1, .1, "#565B50", 0, 2 + k * 2.5, 1.3, { parent: wt }); box(.1, .1, 2.8, "#565B50", 1.3, 2 + k * 2.5, 0, { parent: wt }); }
  box(3.6, 2.3, 3.6, new THREE.MeshStandardMaterial({ map: rep(T.camo, 1.5, 1), roughness: .9 }), 0, 10.2, 0, { parent: wt, uv: true }); box(3.64, .7, 3.64, gloss(0x1C2A36), 0, 10.5, 0, { parent: wt }); box(4.3, .18, 4.3, "#3F4A33", 0, 11.45, 0, { parent: wt });
  // trees: a belt behind the road, the hill flanks, a few on the camera side
  let n = 0;
  for (let k = 0; k < 150; k++) {
    const x = -75 + hash(k * 1.31) * 170, z = -8 - hash(k * 2.77) * 95;
    if (Math.abs(x - 34) < 17 && Math.abs(z + 56) < 9) continue;
    if (x > 2 && x < 20 && z > -9) continue;
    if (Math.abs(x + 19) < 8 && z > -10) continue;
    // keep the sight line from the end of the shot to the observatory sign open
    { const ax = -12, az = 2.4, bx = 34, bz = -50.4, dx = bx - ax, dz = bz - az, u = clamp(((x - ax) * dx + (z - az) * dz) / (dx * dx + dz * dz));
      if (Math.hypot(x - ax - dx * u, z - az - dz * u) < 7.5 + 3 * u) continue; }
    tree(x, hillY(x, z) - .1, z, 1.1 + hash(k * 4.1) * 1.3, hash(k * 6.3) > .45 ? 1 : 0, A, n++);
  }
  for (let k = 0; k < 14; k++) tree(-50 + k * 8.2 + hash(k * 9.1) * 4, 0, 13 + hash(k * 3.9) * 12, 1.4 + hash(k * 2.2), k % 2, A, 400 + k);
  bushes(A, 520, -45, 45, -24, 12, (x, z) => (z > -2.6 && z < 3.6) || hillY(x, z) > .05 || (Math.abs(x - 9.4) < 1.6 && Math.abs(z + 5.6) < 1.6) || (Math.abs(x + 19) < 6.4 && Math.abs(z + 5.8) < 2), 3);
}

// ================================================================= SHOT 2: the checkpoint line
const STOPS = [[.15, -1.75], [-1.2, -1.6], [1.25, -2.15], [-.45, -2.9], [-2.05, -2.75], [1.0, -3.45], [-1.25, -4.05], [.15, -4.45]];
let barrier, discM;
function buildGate() {
  B = mkSet("gate");
  flat(7.6, 110, new THREE.MeshStandardMaterial({ map: rep(asphT, 3, 44), roughness: .9 }), 0, .012, -42);
  for (const x of [-3.6, 3.6]) box(.1, .012, 110, "#E3DFD2", x, .02, -42, { cast: false });
  for (let k = 0; k < 16; k++) box(.12, .012, 2.2, "#E3DFD2", 0, .02, -8 - k * 6, { cast: false });
  box(7.4, .014, .26, new THREE.MeshStandardMaterial({ color: 0xF4C62E, roughness: .7 }), 0, .022, .2, { cast: false });
  const st = flat(3.9, .98, new THREE.MeshStandardMaterial({ map: T.stencil, transparent: true, roughness: .8, polygonOffset: true, polygonOffsetFactor: -2 }), -.9, .026, -.62);
  for (const s of [-1, 1]) { const f = fence(82, B); f.position.set(s * 5.3, 0, 8); f.rotation.y = PI / 2; if (s > 0) f.scale.z = -1; }
  for (const [x, z, rz] of [[-5.24, -4.5, .04], [-5.24, -13, -.05], [5.24, -8.5, .03]]) { const m = mineSign(B, x, 1.0, z, rz); m.rotation.y = x < 0 ? PI / 2 : -PI / 2; }
  booth(B, 4.3, 1.7, -PI / 2);
  // barrier: post on the right, arm pivots up
  const hz = new THREE.MeshStandardMaterial({ map: rep(T.hazard, 1, 3), roughness: .7 });
  box(.34, 1.18, .34, hz, 3.35, .59, .62, { uv: true });
  box(.3, .5, .3, hz, -3.35, .25, .62, { uv: true }); box(.12, .5, .12, steelM, -3.35, .75, .62); box(.3, .06, .2, steelM, -3.35, 1.0, .62);
  barrier = new THREE.Group(); barrier.position.set(3.35, 1.1, .62); B.add(barrier);
  const arm = box(6.9, .13, .1, new THREE.MeshStandardMaterial({ map: rep(T.stripes, 1.6, 1), roughness: .6 }), -3.25, 0, 0, { parent: barrier, uv: true });
  box(.7, .34, .3, "#2A2D33", .45, 0, 0, { parent: barrier });
  discM = new THREE.MeshStandardMaterial({ map: T.stopDisc, roughness: .55, alphaTest: .5, side: THREE.DoubleSide });
  board(.78, .78, discM, -3.3, -.02, .07, 0, barrier).castShadow = true;
  // signs on the left
  const sg = new THREE.Group(); sg.position.set(-4.35, 0, .9); sg.rotation.y = .2; B.add(sg);
  cyl(.055, .055, 3.3, steelM, 0, 1.65, 0, 8, { parent: sg });
  box(1.5, .88, .05, "#8E1512", 0, 2.75, -.01, { parent: sg }); board(1.5, .88, new THREE.MeshStandardMaterial({ map: T.restricted, roughness: .6 }), 0, 2.75, .03, 0, sg);
  box(1.5, .88, .05, "#8E1512", 0, 1.78, -.01, { parent: sg }); board(1.5, .88, new THREE.MeshStandardMaterial({ map: T.nophoto, roughness: .6 }), 0, 1.78, .03, 0, sg);
  bus(B, -1.9, -31, PI / 2 + .12, new THREE.MeshStandardMaterial({ map: T.busSide, roughness: .45 }), new THREE.MeshStandardMaterial({ map: T.busFront, roughness: .45 }));
  let n = 700;
  for (let k = 0; k < 110; k++) {
    const s = hash(k * 1.9) > .5 ? 1 : -1, x = s * (8 + hash(k * 3.3) * 55), z = 6 - hash(k * 5.7) * 110;
    tree(x, 0, z, 1.2 + hash(k * 4.4) * 1.4, hash(k * 6.9) > .5 ? 1 : 0, B, n++);
  }
  for (let k = 0; k < 9; k++) tree(-9 + k * 2.4 + hash(k * 8.8), 0, -62 - hash(k * 2.1) * 8, 1.8 + hash(k * 3.1), k % 2, B, 900 + k);
  bushes(B, 420, -26, 26, -48, 9, (x, z) => Math.abs(x) < 5.9, 9);
}

// ================================================================= SHOT 3: the deck and the view across
const VIL = v3(18, -34, -480), POLE = v3(52, -34, -468), TELZ = -2.5, TELX = [-6, -3.6, -1.2, 1.2, 3.6, 6];
const DHILL = { cx: 0, cy: -46, cz: 22, sx: 170, sy: 45.2, sz: 64 };
let flagMesh, flagBase, truck, teleHeads = [];
function telescope(parent, x, z) {
  const g = new THREE.Group(); g.position.set(x, 0, z); parent.add(g);
  cyl(.24, .28, .07, "#2A2D33", 0, .035, 0, 20, { parent: g });
  cyl(.075, .095, 1.36, metal(0x8E959C, .35), 0, .72, 0, 16, { parent: g });
  const hd = new THREE.Group(); hd.position.y = 1.4; g.add(hd);
  box(.1, .26, .16, "#2A2D33", 0, .1, 0, { parent: hd });
  const body = box(.5, .32, .64, gloss(0x2D5FA8), 0, .3, 0, { parent: hd, round: .09 });
  box(.52, .05, .3, "#F0B429", 0, .3, -.06, { parent: hd });
  for (const s of [-1, 1]) {
    const e = cyl(.052, .06, .1, "#16171A", s * .1, .32, .36, 16, { parent: hd, rx: PI / 2 });
    cyl(.04, .04, .012, gloss(0x05070A, { roughness: .08 }), s * .1, .32, .412, 16, { parent: hd, rx: PI / 2 });
    cyl(.085, .075, .08, "#16171A", s * .12, .3, -.35, 18, { parent: hd, rx: PI / 2 });
    cyl(.066, .066, .012, gloss(0x1B3550, { roughness: .05 }), s * .12, .3, -.392, 18, { parent: hd, rx: PI / 2 });
    box(.03, .05, .16, "#16171A", s * .28, .2, .12, { parent: hd });
  }
  box(.18, .2, .1, metal(0xB9BCC0, .3), 0, 1.02, .12, { parent: g });
  teleHeads.push(hd);
  return g;
}
function taperPanel(wb, wt, h, rows) {
  const pos = [], uv = [], idx = [];
  for (let r = 0; r <= rows; r++) { const u = r / rows, w = lerp(wb, wt, u) / 2; pos.push(-w, u * h, 0, w, u * h, 0); uv.push(0, u * rows, 1, u * rows); if (r < rows) { const k = r * 2; idx.push(k, k + 1, k + 2, k + 1, k + 3, k + 2); } }
  const g = new THREE.BufferGeometry(); g.setAttribute("position", new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute("uv", new THREE.Float32BufferAttribute(uv, 2)); g.setIndex(idx); g.computeVertexNormals(); return g;
}
function buildDeck() {
  D = mkSet("deck");
  // the deck
  box(34, .5, 13, "#A9A59A", 0, -.25, 2.6, { cast: false });
  flat(34, 13, new THREE.MeshStandardMaterial({ map: rep(concT, 17, 6.5), roughness: .85 }), 0, .004, 2.6);
  box(34, .16, .5, "#8E8A80", 0, .08, -3.65);
  for (let k = 0; k <= 17; k++) box(.07, 1.14, .07, metal(0x7E858C, .4), -17 + k * 2, .57, -3.62);
  box(34.2, .07, .11, metal(0x9AA1A8, .35), 0, 1.16, -3.62);
  const glass = new THREE.MeshPhysicalMaterial({ color: 0xBFDCEB, roughness: .05, metalness: 0, transparent: true, opacity: .16, envMap: ENV, envMapIntensity: .9, depthWrite: false });
  for (let k = 0; k < 17; k++) add(new THREE.Mesh(new THREE.PlaneGeometry(1.86, .92), glass), false, false).position.set(-16 + k * 2, .6, -3.62);
  for (const x of TELX) telescope(D, x, TELZ);
  // the hill dropping away under the deck, with tree tops
  const hill = add(new THREE.Mesh(new THREE.SphereGeometry(1, 56, 28), new THREE.MeshStandardMaterial({ map: rep(noiseTex("#58783F", 21, .07, 128, 20), 60, 40), roughness: .95 })), false, true);
  hill.scale.set(DHILL.sx, DHILL.sy, DHILL.sz); hill.position.set(DHILL.cx, DHILL.cy, DHILL.cz);
  let n = 1200;
  for (let k = 0; k < 190; k++) {
    const x = -150 + hash(k * 1.7) * 300, z = -19 - hash(k * 3.1) * 62, y = hillY(x, z, DHILL, -34);
    tree(x, y - .3, z, 1.15 + hash(k * 5.5) * .75, hash(k * 7.7) > .5 ? 1 : 0, D, n++);
  }
  box(34, 6, .7, "#9C988D", 0, -3.4, -3.5, { cast: false });
  // the yellow photo line across the deck
  box(31, .012, .17, new THREE.MeshStandardMaterial({ color: 0xF4C62E, roughness: .7 }), 0, .012, 2.15, { cast: false });
  flat(4.6, .62, new THREE.MeshStandardMaterial({ map: T.photoline, transparent: true, roughness: .8, polygonOffset: true, polygonOffsetFactor: -2 }), -2.2, .014, 2.72);
  // the plain: one painted map, north at the top (x -900..900, z -1700..100)
  const MW = 1800, mapx = (x) => (x + 900) / MW * 2048, mapz = (z) => (z + 1700) / MW * 2048, mm = 2048 / MW;
  const vista = tex(2048, 2048, (g) => {
    const gr = g.createLinearGradient(0, 0, 0, 2048);
    gr.addColorStop(0, "#8C9560"); gr.addColorStop(mapz(-620) / 2048, "#959B5C"); gr.addColorStop(mapz(-400) / 2048, "#6E8650"); gr.addColorStop(mapz(-300) / 2048, "#4F6F3F"); gr.addColorStop(mapz(-170) / 2048, "#58783F"); gr.addColorStop(mapz(-140) / 2048, "#7A9A52"); gr.addColorStop(1, "#7A9A52");
    g.fillStyle = gr; g.fillRect(0, 0, 2048, 2048);
    // wild belt: scrub blotches
    for (let k = 0; k < 900; k++) { const x = hash(k * 1.3) * 2048, z = -150 - hash(k * 2.9) * 260, r = (6 + hash(k * 4.3) * 20) * mm; const c = ["rgba(48,78,46,.34)", "rgba(92,108,60,.3)", "rgba(110,98,62,.22)", "rgba(38,66,40,.3)"][Math.floor(hash(k * 6.1) * 3.99)]; const rg = g.createRadialGradient(x, mapz(z), 0, x, mapz(z), r); rg.addColorStop(0, c); rg.addColorStop(1, "rgba(0,0,0,0)"); g.fillStyle = rg; g.fillRect(x - r, mapz(z) - r, r * 2, r * 2); }
    // fields south of the fence line and around the village
    const fields = (cnt, z0, z1, pal, seed, smin, smax) => { for (let k = 0; k < cnt; k++) { const x = -900 + hash(k * 1.9 + seed) * 1800, z = lerp(z0, z1, hash(k * 3.7 + seed)), w = lerp(smin, smax, hash(k * 5.3 + seed)), d = lerp(smin * .6, smax * .6, hash(k * 7.1 + seed)); g.save(); g.translate(mapx(x), mapz(z)); g.rotate((hash(k * 9.7 + seed) - .5) * .28); g.fillStyle = pal[Math.floor(hash(k * 11.3 + seed) * pal.length * .999)]; g.fillRect(-w / 2 * mm, -d / 2 * mm, w * mm, d * mm); g.strokeStyle = "rgba(60,70,40,.35)"; g.lineWidth = 1.2; g.strokeRect(-w / 2 * mm, -d / 2 * mm, w * mm, d * mm); g.restore(); } };
    fields(520, -142, 100, ["#8DAA55", "#A7B85F", "#C3BE72", "#7F9E4E", "#B3A768", "#6F9450", "#9DB45A"], 0, 26, 64);
    fields(620, -1100, -405, ["#B9A76A", "#A89658", "#8F9A55", "#C4B57A", "#9C8E5A", "#A9A866", "#7F8C50"], 40, 20, 52);
    // the river and its sand banks through the wild belt
    const river = (lw, col) => { g.strokeStyle = col; g.lineWidth = lw * mm; g.lineCap = "round"; g.lineJoin = "round"; g.beginPath(); for (let x = -920; x <= 920; x += 20) { const z = -262 + 34 * Math.sin(x * .011 + 1) + 16 * Math.sin(x * .027); if (x === -920) g.moveTo(mapx(x), mapz(z)); else g.lineTo(mapx(x), mapz(z)); } g.stroke(); };
    river(40, "#CFC59A"); river(24, "#86A9C2"); river(12, "#9DBDD2");
    // patrol road along the southern fence, village ground and roads
    g.strokeStyle = "#C9BE98"; g.lineWidth = 3.4; g.beginPath(); g.moveTo(0, mapz(-146)); g.lineTo(2048, mapz(-146)); g.stroke();
    const vg = g.createRadialGradient(mapx(VIL.x + 8), mapz(VIL.z + 4), 20, mapx(VIL.x + 8), mapz(VIL.z + 4), 150 * mm); vg.addColorStop(0, "rgba(196,184,146,.95)"); vg.addColorStop(.6, "rgba(190,178,140,.75)"); vg.addColorStop(1, "rgba(190,178,140,0)"); g.fillStyle = vg; g.fillRect(mapx(VIL.x - 170), mapz(VIL.z - 150), 340 * mm, 300 * mm);
    g.strokeStyle = "#D6CCA8"; g.lineWidth = 5; for (const [x0, z0, x1, z1] of [[VIL.x - 400, VIL.z + 34, VIL.x + 420, VIL.z + 30], [VIL.x + 6, VIL.z + 34, VIL.x + 40, VIL.z - 400], [VIL.x - 80, VIL.z + 34, VIL.x - 190, VIL.z + 180]]) { g.beginPath(); g.moveTo(mapx(x0), mapz(z0)); g.lineTo(mapx(x1), mapz(z1)); g.stroke(); }
    for (let i = 0; i < 26000; i++) { g.fillStyle = `rgba(${hash(i * 1.7) > .5 ? "255,255,220" : "0,0,0"},${hash(i * 2.3) * .06})`; g.fillRect(hash(i * 3.1) * 2048, hash(i * 4.9) * 2048, 2, 2); }
  });
  vista.anisotropy = 16;
  const plain = flat(MW, MW, new THREE.MeshStandardMaterial({ map: vista, roughness: .95 }), 0, -34, -800);
  // the southern fence line with guard posts, far below
  box(1700, 3, .3, "#B4B8B4", 0, -32.5, -150, { cast: false });
  for (let k = 0; k < 9; k++) { const x = -640 + k * 160; box(5, 3.4, 5, "#E4E2D8", x, -32.3, -144); box(6, .5, 6, "#4E5A43", x, -30.4, -144); box(.5, 7, .5, "#6A6F66", x + 4, -30.5, -144, { cast: false }); }
  // scattered trees on the plain (instanced)
  const blobG = new THREE.IcosahedronGeometry(1, 1), blobM = new THREE.MeshStandardMaterial({ roughness: .95, flatShading: true });
  const CNT = 2200, inst = new THREE.InstancedMesh(blobG, blobM, CNT), dm = new THREE.Object3D(), col = new THREE.Color();
  for (let k = 0; k < CNT; k++) {
    let x = -880 + hash(k * 1.11) * 1760, z = -90 - hash(k * 2.23) * 1000;
    if (hash(k * 9.9) > .45) z = -150 - hash(k * 2.23) * 250;          // denser in the wild belt
    if (Math.abs(x - VIL.x - 14) < 135 && z > VIL.z - 62 && z < VIL.z + 190) { x = VIL.x + (hash(k * 5.1) - .5) * 260; z = VIL.z - 50 - hash(k * 6.2) * 40; }
    const s = 2.3 + hash(k * 3.37) * 2.6;
    dm.position.set(x, -34 + s * .8, z); dm.scale.set(s, s * (.85 + hash(k * 4.4) * .5), s); dm.rotation.y = hash(k * 7.7) * 6; dm.updateMatrix(); inst.setMatrixAt(k, dm.matrix);
    col.set(["#3F6B3A", "#4C7A41", "#55803F", "#35593A", "#5F8646", "#4C7A41", "#A8872F", "#B96A2C"][Math.floor(hash(k * 8.8) * 7.99)]); inst.setColorAt(k, col);
  }
  inst.castShadow = true; inst.receiveShadow = true; D.add(inst);
  // hills behind the village
  for (const [x, y, z, sx, sy, sz, c] of [[-190, -52, -690, 300, 96, 120, "#58744A"], [230, -50, -730, 330, 108, 130, "#5E7A4E"], [20, -56, -860, 420, 140, 150, "#69845A"]]) { const h = add(new THREE.Mesh(new THREE.SphereGeometry(1, 40, 20), new THREE.MeshStandardMaterial({ map: rep(noiseTex(c, 31 + x, .08, 128, 24), 26, 12), roughness: 1 })), false, true); h.scale.set(sx, sy, sz); h.position.set(x, y, z); }
  // the village: three rows of pale blocks with blue roofs
  const VG = new THREE.Group(); VG.position.copy(VIL); D.add(VG);
  const WALLS = ["#C2D6E6", "#E9E6DC", "#CADBC6", "#E6D3C4", "#D8DEE6", "#EDE3C8"], ROOFS = ["#48709C", "#48709C", "#557CA6", "#8E5642", "#3F658F"];
  let bi = 0;
  for (let r = 0; r < 3; r++) for (let k = 0; k < 6; k++) {
    const i = bi++;
    const w = 15 + hash(i * 2.1) * 9, fl = 2 + r + Math.floor(hash(i * 3.3) * 2), hgt = fl * 3.3, d = 9 + hash(i * 4.7) * 3;
    const x = -66 + k * 23.5 + (r % 2) * 9 + (hash(i * 5.9) - .5) * 6, z = 20 - r * 26 + (hash(i * 7.3) - .5) * 5;
    if (r === 0 && k === 5) continue;
    const wall = WALLS[i % WALLS.length], wt2 = winTex(wall, shc(wall, .3));
    const fm = new THREE.MeshStandardMaterial({ map: rep(wt2, Math.round(w / 3.4), fl), roughness: .9 }), sidem = new THREE.MeshStandardMaterial({ map: rep(wt2, Math.round(d / 3.4), fl), roughness: .9 }), rm = cm(shc(wall, -.12));
    box(w, hgt, d, [sidem, sidem, rm, rm, fm, fm], x, hgt / 2, z, { parent: VG, uv: true });
    const roof = add(new THREE.Mesh(new THREE.ConeGeometry(Math.SQRT1_2, 1, 4), cm(ROOFS[i % ROOFS.length])), true, true, VG);
    roof.rotation.y = PI / 4; roof.scale.set(w + 1.6, 2.6 + hash(i * 8.1) * 1.4, d + 1.6); roof.position.set(x, hgt + roof.scale.y / 2, z);
    box(w + 1.8, .3, d + 1.8, shc(wall, -.08), x, hgt + .05, z, { parent: VG });
  }
  // a hall at the centre front, a low wall, power poles
  box(30, 9, 12, "#EFEBDD", 6, 4.5, 48, { parent: VG }); for (let k = 0; k < 7; k++) box(1.1, 8.2, 1.1, "#F7F4EA", -8 + k * 4.7, 4.1, 54.5, { parent: VG }); box(33, 1.3, 15, "#D8D2BE", 6, 9.6, 49, { parent: VG });
  const hr = add(new THREE.Mesh(new THREE.ConeGeometry(Math.SQRT1_2, 1, 4), cm("#48709C")), true, true, VG); hr.rotation.y = PI / 4; hr.scale.set(34, 4.2, 16); hr.position.set(6, 12.3, 49);
  truck = new THREE.Group(); VG.add(truck);
  box(2.3, 2.3, 2.5, "#3E6E7A", 2.3, 1.75, 0, { parent: truck }); box(.1, .9, 2.1, gloss(0x16212C), 3.47, 2.2, 0, { parent: truck }); box(4.6, .3, 2.5, "#5A5F46", -1.3, .95, 0, { parent: truck });
  for (const z of [-1.2, 1.2]) box(4.6, 1.0, .12, "#6B7052", -1.3, 1.6, z, { parent: truck }); box(.12, 1.0, 2.5, "#6B7052", -3.55, 1.6, 0, { parent: truck });
  for (const wx of [-2.4, 2.2]) for (const wz of [-1.15, 1.15]) cyl(.55, .55, .36, "#1B1C1F", wx, .55, wz, 14, { parent: truck, rx: PI / 2 });
  for (let k = 0; k < 26; k++) { const x = -86 + hash(k * 1.9) * 176, z = 30 + hash(k * 3.7) * 26; if (Math.abs(x - 6) < 22 && z > 36) continue; tree(x, 0, z, 1.6 + hash(k * 5.1) * 1.2, hash(k * 7.9) > .6 ? 1 : 0, VG, 2000 + k); }
  // the flag tower: a tapering lattice with the flag at the top
  const TW = new THREE.Group(); TW.position.copy(POLE); D.add(TW);
  const latM = new THREE.MeshStandardMaterial({ map: T.lattice, roughness: .6, metalness: .3, side: THREE.DoubleSide, alphaTest: .35, alphaToCoverage: true });
  T.lattice.wrapS = T.lattice.wrapT = THREE.RepeatWrapping;
  const TH = 64;
  const panelG = taperPanel(11, 2, TH, 16), leanIn = Math.atan2(4.5, TH);
  for (let k = 0; k < 4; k++) { const p = add(new THREE.Mesh(panelG, latM), false, false, TW), a = k * PI / 2; p.rotation.order = "YXZ"; p.rotation.y = a; p.rotation.x = -leanIn; p.position.set(Math.sin(a) * 5.5, 0, Math.cos(a) * 5.5); }
  box(3.2, .5, 3.2, "#D9DDE0", 0, TH, 0, { parent: TW }); cyl(.28, .34, 12, "#E3E6E8", 0, TH + 6, 0, 10, { parent: TW });
  flagBase = v3(POLE.x + .4, POLE.y + TH + 1.6, POLE.z);
  const fg = new THREE.PlaneGeometry(17, 9.6, 34, 10); fg.translate(8.5, 4.8, 0);
  flagMesh = add(new THREE.Mesh(fg, new THREE.MeshStandardMaterial({ map: T.dprk, roughness: .75, side: THREE.DoubleSide })), true, false, D);
  flagMesh.position.copy(flagBase); flagMesh.userData.base = fg.attributes.position.array.slice();
}
function waveFlag(t) {
  const p = flagMesh.geometry.attributes.position, b = flagMesh.userData.base;
  for (let i = 0; i < p.count; i++) { const x = b[i * 3], y = b[i * 3 + 1], k = x / 17; p.setXYZ(i, x - k * k * .5, y - k * k * .55 + Math.sin(x * .5 - t * 3.6) * .22 * k, Math.sin(x * .62 - t * 4.3 + y * .22) * (.18 + 1.05 * k) + Math.sin(x * 1.5 - t * 6.4) * .22 * k); }
  p.needsUpdate = true; flagMesh.geometry.computeVertexNormals();
}

// ================================================================= the shots
const face = (eyes, mouth, brows, talk) => ({ eyes, mouth, brows, talk });
const stand = (o = {}) => pose(o);
const hideAll = () => { for (const k in C) C[k].root.visible = false; birds.visible = false; };

// ---- shot 1: led single-file along the fence; the camera starts behind the wire and rises over it
const CAM_A = camSpline([[0, [-9.3, 1.22, 6.25], [-6.6, 1.35, 0]], [1.8, [-7.5, 1.34, 6.15], [-4.4, 1.35, 0]], [3.3, [-7.6, 4.1, 4.8], [-1.8, 1.4, -1.2]], [4.6, [-10.2, 4.0, 2.9], [1.5, 2.3, -5.5]], [6.0, [-13, 3.6, 2.2], [3.4, 2.7, -6.6]]]);
const OFF_A = [[0, 0], [-1.4, -.5], [-1.7, .55], [-2.95, -.55], [-3.2, .5], [-4.45, -.35], [-4.75, .65], [-6.0, .1]];
function shotWalk(t) {
  const gx = -6.0 + 1.25 * t;
  GROUP.forEach((k, i) => {
    const x = gx + OFF_A[i][0], z = OFF_A[i][1];
    let p = walk(stand({ x, z, ry: PI / 2 }), x * STRIDE + i * 1.9, 1);
    let f = face("open", "smile", "flat");
    if (i === 0) { p.a[1] = FLAGARM.slice(); p.hy = -.62 * bump(t, .15, 2.5, .5) - .5 * bump(t, 2.9, 5.2, .7); f = face("open", "smile", "up", t > .3 && t < 5); }
    if (i === 1) { p.hy = -.95 * bump(t, .4, 3.4, .6) + .7 * ss(t, 3.6, 4.6); f = face(t < 3.3 ? "wide" : "open", t < 3.3 ? "o" : "smile", "up"); }
    if (i === 2) { p.hy = -.95 * (1 - ss(t, 1.9, 2.7)) + .6 * ss(t, 3.2, 4.2); f = t < 2.3 ? face("wide", "o", "up") : face("open", "smile", "up"); }
    if (i === 3) { p.hy = -.7 * bump(t, 2.2, 5.6, .6); p.a[1] = [1.5, .2, 1.1]; }
    if (i === 4) { p.hy = -1.0 * bump(t, -.4, 2.7, .6) + .45 * ss(t, 3.4, 4.4); f = face("open", t < 2.4 ? "o" : "smile", "up"); }
    if (i === 5) { p.hy = .8 * bump(t, 1, 4.4, .7); f = face("happy", "grin", "up"); }
    if (i === 6) { p.hy = -.6 * bump(t, 3, 6.5, .7); }
    if (i === 7) { p.hy = .55; f = face("open", "o", "flat"); }
    placeChar(C[k], true, p, f);
  });
  if (C.guide.pen) C.guide.pen.rotation.y = .15 * Math.sin(t * 7);
  // the soldier at the booth, watching them pass
  const sx = 7.7, sz = -4.7;
  placeChar(C.sold, true, idle(stand({ x: sx, z: sz, ry: 0, hy: clamp(Math.atan2(gx - 1.5 - sx, -sz), -1.15, 1.15), a: [[-.25, .12, .3], [-.25, .12, .3]] }), t, 3), face("open", "flat", "flat"));
  flock(t, 44, 30, -70, -6.5, .6, 1.5);
  const { p, l } = CAM_A(t), up = ss(t, 1.7, 5.1);
  const sign = v3(-8.75, .98, 3.11), grp = v3(gx - 2.6, 1.3, 0);
  const rack = ss(t, .8, 1.7);
  sunAt(gx + 1, 0, -1, 21);
  return { p, l, fov: lerp(36, 46, up), focus: lerp(p.distanceTo(sign), p.distanceTo(grp), rack), ap: lerp(.52, .2, up), fog: [70, 900], ridgeY: 0, vig: .24 };
}

// ---- shot 2: held at the line; the permit is checked, the barrier lifts, they are waved through
const GATE_CUT = 1.4;
const smoothGo = (x, tau = .35) => x <= 0 ? 0 : x - tau * (1 - Math.exp(-x / tau));
function shotGate(t) {
  const lift = ss(t, 3.55, 4.5), th = 1.36 * (lift + .045 * Math.sin(lift * PI) * (1 - lift) * 3 + .02 * Math.exp(-Math.max(0, t - 4.5) * 5) * Math.sin((t - 4.5) * 16) * (t > 4.5 ? 1 : 0));
  barrier.rotation.z = -th;
  GROUP.forEach((k, i) => {
    const [sx, sz] = STOPS[i];
    const ta = .8 + .1 * i, d0 = 1.9 + .12 * i, u = clamp(t / ta), arr = 1 - (1 - u) * (1 - u);
    const tg = 4.2 + .12 * i + (i > 3 ? .1 : 0), go = 1.38 * smoothGo(t - tg);
    let z = sz - d0 * (1 - arr) + go, amp = Math.max(clamp((1 - u) * 2.5), clamp(go * 3)), ph = (d0 * arr + go) * STRIDE + i * 2.1;
    let hy = 0, hp = 0;
    let f = face("open", "flat", "worry");
    if (i === 1) {          // the eager one: toes up to the line, then steps straight back
      const over = .8 * (ss(t, 1.5, 2.0) - ss(t, 2.25, 2.8));
      z += over; ph += over * STRIDE; amp = Math.max(amp, bump(t, 1.5, 2.8, .2));
      f = t > 1.95 && t < 3.1 ? face("wide", "o", "up") : face("open", "flat", "worry");
    }
    const wait = t > ta && t < 3.5;
    if (wait && i > 1) { hy = (1.5 - sx) * .16 * ss(t, ta, ta + .5); }
    if (t > 3.5) { const lk = bump(t, 3.55, 4.9, .35); hp = -.3 * lk; hy = (2.6 - sx) * .1 * lk; f = t > 4.1 ? face(i % 3 === 0 ? "happy" : "open", i % 2 ? "grin" : "smile", "up") : face("wide", "o", "up"); }
    let p = walk(stand({ x: sx, z, ry: 0, hy, hp }), ph, amp);
    if (i === 0) {          // the guide: flag up in one hand, the permit held out in the other
      p.a[1] = FLAGARM.slice();
      const show = bump(t, 2.4, 3.8, .5);
      p.a[0] = [lerp(p.a[0][0], 1.28, show), lerp(.1, .22, show), lerp(p.a[0][2], .55, show)];
      f = t < 3.5 ? face("open", "smile", "up", t > 2.3 && t < 3.4) : face("happy", "grin", "up");
    }
    if (i === 3 && t > 4.5) p.a[1] = [1.6, .15, .9];
    placeChar(C[k], true, t < 3.5 || i === 0 ? idle(p, t, i) : p, f);
  });
  C.guide.permit.visible = true;
  if (C.guide.pen) C.guide.pen.rotation.y = -1.15 + .14 * Math.sin(t * 6.5);
  // the soldier: palm up, reads the permit, nods, steps aside
  const down = ss(t, 3.25, 3.7), aside = ss(t, 3.5, 4.6), halt = bump(t, 1.75, 2.6, .25);
  const nod = .22 * bump(t, 3.0, 3.5, .16) + .12 * bump(t, 2.6, 3.05, .2);
  let sp = stand({ x: lerp(1.9, 2.25, aside), z: lerp(1.6, 1.0, aside), ry: PI + .75 * aside, hp: nod, hy: .12 * bump(t, 2.3, 3.4, .4) + .22 * halt - .5 * aside,
    a: [[.06, .09, .2], [lerp(1.32, .1, down) + .12 * halt + .35 * bump(t, 4.5, 6.2, .4), .06 + .5 * bump(t, 4.5, 6.2, .4), lerp(1.28, .2, down) - .45 * halt]] });
  if (aside > 0 && aside < 1) sp = walk(sp, aside * 1.0 * STRIDE, .6 * Math.sin(aside * PI));
  placeChar(C.sold, true, idle(sp, t, 5), face("open", t > 3.2 ? "smile" : "flat", "flat"));
  sunAt(0, 0, -1, 15);
  if (t < GATE_CUT)       // angle A: low on the asphalt, boots arriving at the line
    return { p: v3(-2.75 + .3 * t, .2 + .03 * t, 1.95), l: v3(-1.05, .78 + .05 * t, -1.0), fov: 40, focus: 3.1, ap: .55, fog: [70, 900], ridgeY: 0, vig: .24 };
  // angle B: over the soldier's shoulder, slowly easing back as the barrier lifts
  const e = (t - GATE_CUT) / (S.gate[1] - S.gate[0] - GATE_CUT), pb = e * (2 - e) * .55 + sm(e) * .45;
  return { p: v3(.3, 1.66 + .12 * pb, 5.7 + 1.6 * pb), l: v3(.5, 1.3, -1.6), fov: 34, focus: 7.3 + 1.4 * pb - 1.3 * ss(t, 4.4, 6.2), ap: .28, fog: [70, 900], ridgeY: 0, vig: .24 };
}

// ---- shot 3: the deck and its row of telescopes, then the view through one
const peer = (x, t, seed) => idle(pose({ x, z: TELZ + .96, ry: PI, lean: .27, hp: -.12, hy: .05 * Math.sin(t * .8 + seed), a: [[1.12, .2, .92], [1.12, .2, .92]] }), t, seed);
function shotDeck(t) {
  const TP = S.pov, pov = t >= TP, tau = t - TP;
  // on the deck (hidden once we are looking through the lens)
  const on = !pov;
  placeChar(C.t4, on, peer(TELX[0], t, 1), face("open", "smile", "up"));
  placeChar(C.t2, on, peer(TELX[1], t, 2), face("open", "o", "up"));
  placeChar(C.t1, on, peer(TELX[3], t, 3), face("open", "o", "up"));
  placeChar(C.t5, on, peer(TELX[5], t, 4), face("open", "smile", "up"));
  placeChar(C.t6, on, idle(stand({ x: -1.75, z: -1.55, ry: PI - .25, a: [[.07, .08, .15], [1.42, .08, .08]], hy: .1 }), t, 6), face("open", "smile", "up", true));
  placeChar(C.t7, on, idle(stand({ x: -.55, z: -1.3, ry: PI + .2, hy: .25, a: [[.5, .1, 1.6], [.07, .08, .15]] }), t, 7), face("wide", "o", "up"));
  placeChar(C.t3, on, idle(stand({ x: 5.0, z: -.3, ry: PI + .15, a: [[.07, .08, .15], [1.72, .1, .5]] }), t, 8), face("happy", "grin", "up"));
  placeChar(C.guide, on, idle(stand({ x: -8.4, z: .7, ry: PI / 2 + .9, a: [[1.3, .3, .25], FLAGARM.slice()], hy: -.3 }), t, 9), face("open", "smile", "up", true));
  C.guide.permit.visible = false;
  if (C.guide.pen) C.guide.pen.rotation.y = .6 + .15 * Math.sin(t * 6);
  placeChar(C.sold, on, idle(stand({ x: 9.6, z: 1.6, ry: -PI / 2 - .3, a: [[-.25, .12, .3], [-.25, .12, .3]], hy: .25 * Math.sin(t * .5) }), t, 5), face("open", "flat", "flat"));
  teleHeads.forEach((h, i) => { h.rotation.y = [.06, -.05, .3, .04, -.08, -.03][i] + (i === 0 || i === 1 || i === 3 || i === 5 ? .05 * Math.sin(t * .8 + [1, 2, 0, 3, 0, 4][i]) : 0); });
  waveFlag(t);
  // villagers, far away, only resolved through the lens
  truck.position.set(-44 + 7.5 * Math.max(0, t - S.pov + .6), 0, 70);
  [C.v1, C.v2, C.v3].forEach((P, i) => { const dir = i === 1 ? -1 : 1, x = VIL.x + [-30, 24, -8][i] + dir * 1.15 * t, z = VIL.z + [61, 59, 63][i]; placeChar(P, true, walk(stand({ x, y: VIL.y, z, ry: dir * PI / 2 }), x * STRIDE, 1), face("open", "smile", "flat")); });
  if (!pov) {
    const x = t / TP, u = lerp(x, x * x, .55);
    const P0 = v3(-6.8, 2.4, 7.4), P1 = v3(4.9, 2.05, 5.2), P2 = v3(TELX[4], 1.725, TELZ + .64);
    const p = P0.clone().multiplyScalar((1 - u) * (1 - u)).add(P1.clone().multiplyScalar(2 * u * (1 - u))).add(P2.clone().multiplyScalar(u * u));
    const l = mix3(v3(-1.2, 1.2, -4), v3(TELX[4], 1.722, TELZ - .4), ss(u, .2, .97));
    flock(t, -30, 6, -90, 7, 0, 1.6);
    sunAt(0, 0, 0, 16);
    return { p, l, fov: 40, focus: lerp(p.distanceTo(v3(1.2, 1.5, TELZ + .7)), .22, ss(u, .62, 1)), ap: .32, fog: [90, 1900], ridgeY: -34, vig: .24, dark: ss(t, TP - .26, TP - .02) };
  }
  const pan = ss(tau, .25, 2.45), tilt = ss(tau, 1.75, 3.75);
  const sw = (a, b, c) => Math.sin(tau * a + c) * b;
  const l = v3(lerp(VIL.x - 40, VIL.x + 20, pan) + (POLE.x + 8.9 - VIL.x - 20) * tilt + sw(2.1, .5, 0) + sw(3.9, .22, 1), lerp(-27.5, -26, pan) + (POLE.y + 70.4 + 26) * tilt + sw(1.7, .4, 2) + sw(4.3, .16, 0), -474);
  flock(tau, VIL.x + 150, 22, -400, -15, 0, 2.4, 1.4);
  sunAt(VIL.x + 10, VIL.y, VIL.z + 20, 125, 260);
  return { p: v3(TELX[4], 1.72, TELZ - .5), l, fov: lerp(6.6, 5.2, ss(tau, .3, 3.9)), focus: 480, ap: 0, all: .95 * (1 - ss(tau, .1, .95)) + .3 * bump(tau, 1.9, 2.75, .3), near: 60, fog: [220, 3000], ridgeY: -34, vig: .1, bino: 1, open: ss(tau, 0, .5), dark: 0 };
}
const SHOOT = { walk: shotWalk, gate: shotGate, deck: shotDeck };

function frame(t) {
  NOW = t;
  const k = t < S.gate[0] ? "walk" : t < S.deck[0] ? "gate" : "deck";
  for (const n in SET) SET[n].visible = n === k;
  hideAll();
  if (C.guide.permit) C.guide.permit.visible = false;
  const r = SHOOT[k](t - S[k][0]);
  camera.position.copy(r.p); camera.fov = r.fov; camera.near = r.near || .05; camera.far = 7000;
  camera.updateProjectionMatrix(); camera.up.set(0, 1, 0); camera.lookAt(r.l);
  sky.position.copy(camera.position);
  ridges.position.y = r.ridgeY; ground.position.y = r.ridgeY - .6; patches.visible = k !== "deck";
  scene.fog.near = r.fog[0]; scene.fog.far = r.fog[1];
  scene.updateMatrixWorld(true);
  const cu = cocPass.uniforms; cu.uF.value = r.focus; cu.uAp.value = r.ap; cu.uAll.value = r.all || 0; cu.cn.value = camera.near; cu.cf.value = camera.far;
  const gu = grade.uniforms;
  gu.uTime.value = t; gu.uSat.value = 1.08; gu.uWarm.value = .05; gu.uCon.value = .05; gu.uVig.value = r.vig; gu.uGrain.value = .028;
  gu.uDark.value = r.dark || 0; gu.uBino.value = r.bino || 0; gu.uOpen.value = r.open ?? 1;
}
function renderAt(t) {
  if (!T.ready) return;
  frame(clamp(t, 0, S.end - 1e-4));
  renderer.setRenderTarget(sceneRT); renderer.render(scene, camera); renderer.setRenderTarget(null);
  composer.render();
}

const ready = (async () => {
  try { await Promise.all([document.fonts.load('700 40px "Noto Sans KR"', "도라전망대지뢰정지출입통제촬영금분단의끝통일시작디엠투어"), document.fonts.load('800 40px "Barlow Condensed"', "DORA"), document.fonts.load('700 40px "Barlow Condensed"', "DORA")]); } catch (e) {}
  buildTextures();
  buildWorld();
  for (const k in SPEC) C[k] = makeChar(SPEC[k], CAST);
  buildWalk(); buildGate(); buildDeck();
  PARENT = scene;
  scene.traverse((o) => { if (o.isMesh) o.frustumCulled = false; });
  T.ready = true;
  for (const n in SET) SET[n].visible = true;
  frame(0); renderer.compile(scene, camera);
  renderAt(window.__hfThreeTime || 0);
})();
window.__hf = window.__hf || {};
window.__hf.buildReady = window.__hf.buildReady || {};
window.__hf.buildReady["dmz"] = ready;
window.addEventListener("hf-seek", (e) => renderAt(e.detail.time));
window.DMZ = { renderAt, ready, camera, SET, C, S };
