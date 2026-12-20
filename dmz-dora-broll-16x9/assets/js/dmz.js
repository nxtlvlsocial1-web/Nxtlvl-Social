// DMZ / Dora Observatory B-roll, 16:9, one 5-second clip in three quick shots for a documentary: (1) a tour group
// led along the wire fence at night, (2) the group held at the checkpoint line by a soldier while the guide shows the
// permit, (3) visitors at the observatory telescopes looking across the border. Semi-realistic 3D figures (MakeHuman,
// see mh.js) under low-key lamp light. Everything is a pure function of time t, drawn on hf-seek.
import * as THREE from "three";
import { RoundedBoxGeometry } from "three/addons/geometries/RoundedBoxGeometry.js";
import { EffectComposer } from "three/addons/postprocessing/EffectComposer.js";
import { UnrealBloomPass } from "three/addons/postprocessing/UnrealBloomPass.js";
import { OutputPass } from "three/addons/postprocessing/OutputPass.js";
import { ShaderPass } from "three/addons/postprocessing/ShaderPass.js";
import { RoomEnvironment } from "three/addons/environments/RoomEnvironment.js";
import { loadMH, makeHuman, stand, walk } from "./mh.js";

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
const HAZE = new THREE.Color(0x18222E);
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
const bloom = new UnrealBloomPass(new THREE.Vector2(W, H), .22, .5, .95);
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

// ---------------------------------------------------------------- lights: night sky fill, two cool directionals, lamps
const hemi = new THREE.HemisphereLight(0x6F86A8, 0x15130F, .11);
scene.add(hemi);
const sun = new THREE.DirectionalLight(0x9DB4D6, .5);       // cool fill from the camera side
const rim = new THREE.DirectionalLight(0xA9C0E4, .8);       // cool back light
scene.add(sun, sun.target, rim, rim.target);
const key = new THREE.SpotLight(0xFFCF9A, 400, 60, .7, .6, 1.5);      // the lamp of each shot, the only shadow caster
key.castShadow = true; key.shadow.mapSize.set(2048, 2048); key.shadow.bias = -.0004; key.shadow.normalBias = .02;
const key2 = new THREE.SpotLight(0xFFCF9A, 0, 60, .7, .6, 1.5);
scene.add(key, key.target, key2, key2.target);
const aimSpot = (L, a) => { if (!a) { L.intensity = 0; return; } L.position.copy(a[0]); L.target.position.copy(a[1]); L.intensity = a[2]; L.angle = a[3] || .7; };
const aimDir = (L, at, d, i) => { L.target.position.copy(at); L.position.copy(at).addScaledVector(d, 40); L.intensity = i; };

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

// ---------------------------------------------------------------- the cast: semi-realistic figures (see mh.js)
const CAMO = ["#5C6642", "#3F4B30", "#7B704C", "#2C3424"];
const CAST = new THREE.Group(); scene.add(CAST);
const C = {};
let MH = null;
const GROUP = ["guide", "t1", "t2", "t3", "t4", "t5", "t6"];
function buildCast() {
  const mk = (k, spec) => { const h = makeHuman(MH, { env: ENV, ...spec }); CAST.add(h.root); C[k] = h; return h; };
  const camo = tex(512, 512, (g) => {
    px(g, "#4A5238", 0, 0, 512, 512);
    for (let k = 0; k < 2600; k++) { g.fillStyle = ["#2F3626", "#5E6646", "#6F6A4A", "#1F241A"][Math.floor(hash(k * 3.3) * 3.99)]; g.fillRect(Math.floor(hash(k * 5.1) * 86) * 6, Math.floor(hash(k * 7.7) * 86) * 6, Math.round((8 + hash(k * 1.7) * 30) / 6) * 6, Math.round((6 + hash(k * 2.9) * 18) / 6) * 6); }
  });
  mk("guide", { body: "am", skin: "young_asian_male", hair: "short02", wear: [{ part: "suit5", color: 0xC9C2B4 }, "shoes3"], height: 1.73 });
  mk("t1", { body: "cm", skin: "young_caucasian_male", hair: "short01", wear: [{ part: "suit3", color: 0xA9B4C0 }, "shoes6", "rucksack"], height: 1.81 });
  mk("t2", { body: "af", skin: "young_asian_female", hair: "ponytail01", hairColor: 0x3A3330, wear: [{ part: "coat", color: 0x8C7A66 }, "shoes1"], height: 1.6 });
  mk("t3", { body: "am", skin: "middleage_asian_male", hair: "short04", wear: ["suit1", "shoes1"], height: 1.69 });
  mk("t4", { body: "cf", skin: "young_caucasian_female", hair: "long01", wear: [{ part: "suit5", color: 0x9FA68F }, "shoes5"], height: 1.66 });
  mk("t5", { body: "cm", skin: "young_caucasian_male", brows: "brow2", wear: [{ part: "suit6", color: 0x6F6A60 }, "shoes1", "buckethat"], height: 1.77 });
  mk("t6", { body: "af", skin: "middleage_asian_female", hair: "bob02", wear: [{ part: "coat", color: 0x4E5A6E }, "shoes3"], height: 1.57 });
  const so = mk("sold", { body: "am", skin: "young_asian_male", hair: "short04", wear: [{ part: "suit1", map: camo }, "shoes3"], height: 1.77 });
  // the soldier's helmet, on the head joint (decimetres, the head pivots at the top of the neck)
  const hel = new THREE.Mesh(new THREE.SphereGeometry(1.3, 28, 14, 0, PI * 2, 0, PI * .55), gloss(0x101214, { roughness: .35 }));
  hel.position.set(0, 1.12, .08); hel.scale.set(.97, 1, 1.12); hel.rotation.x = -.1; hel.castShadow = true; so.j.head.add(hel);
  const band = new THREE.Mesh(new THREE.CylinderGeometry(1.285, 1.3, .2, 28, 1, true), mat(0xE8E6DE)); band.position.set(0, .28, 0); hel.add(band);
  // the permit in the guide's left hand
  const g = C.guide, hr = g.handRest.L, lat = hr.d.clone().cross(hr.n);
  const paper = new THREE.Mesh(new THREE.PlaneGeometry(1.5, 2.1), new THREE.MeshStandardMaterial({ roughness: .8, side: THREE.DoubleSide, map: tex(150, 210, (c) => {
    px(c, "#F3F0E6", 0, 0, 150, 210); px(c, "#2B4C8C", 12, 14, 126, 20); for (let k = 0; k < 9; k++) px(c, "#8D8A80", 14, 52 + k * 13, 60 + hash(k) * 60, 4);
    c.strokeStyle = "#B3261E"; c.lineWidth = 5; c.beginPath(); c.arc(108, 168, 22, 0, 7); c.stroke();
  }) }));
  paper.quaternion.setFromRotationMatrix(new THREE.Matrix4().makeBasis(lat, hr.d, hr.n));
  paper.position.copy(hr.d).multiplyScalar(1.35).addScaledVector(hr.n, .22); paper.castShadow = true; g.j["wrist.L"].add(paper); g.paper = paper;
}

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

// ================================================================= night dressing: lamps, dim signage, village lights
const LAMPS = {};
function lampPost(k, x, z, h, hx, hz) {
  const g = LAMPS[k] || (LAMPS[k] = new THREE.Group()); scene.add(g);
  const pole = new THREE.Mesh(new THREE.CylinderGeometry(.05, .07, h, 10), steelM); pole.position.set(x, h / 2, z); g.add(pole);
  const dx = hx - x, dz = hz - z, len = Math.hypot(dx, dz);
  const arm = new THREE.Mesh(new THREE.BoxGeometry(len + .1, .06, .06), steelM); arm.position.set((x + hx) / 2, h, (z + hz) / 2); arm.rotation.y = -Math.atan2(dz, dx); g.add(arm);
  const head = new THREE.Mesh(new THREE.BoxGeometry(.5, .1, .26), mat(0x2A2D33)); head.position.set(hx, h - .03, hz); head.rotation.y = arm.rotation.y; g.add(head);
  const glow = new THREE.Mesh(new THREE.BoxGeometry(.4, .03, .18), new THREE.MeshBasicMaterial({ color: new THREE.Color(7, 4.6, 2.4), fog: false })); glow.position.set(hx, h - .1, hz); glow.rotation.y = arm.rotation.y; g.add(glow);
}
function nightDress() {
  sky.material.color.setRGB(.075, .105, .15); for (const m of ridges.children) m.material.color.setRGB(.035, .05, .072);
  scene.traverse((o) => { if (o.isMesh && !o.isSkinnedMesh) for (const m of [].concat(o.material)) if (m.envMap) m.envMapIntensity *= .22; });
  SET.deck.traverse((o) => { if (o.isMesh && o.material.transparent && o.material.isMeshPhysicalMaterial) o.material.opacity = .05; });
  for (const [x, rz] of [[-1.2, .04], [3.6, -.03]]) mineSign(SET.walk, x, 1.0, 2.96, rz).rotation.y = PI;
  for (const n in SET) SET[n].traverse((o) => { if (o.isMesh && o.material.isMeshBasicMaterial && o.material.map) o.material.color.multiplyScalar(.16); });
  for (const h of teleHeads) h.parent.scale.y = .92;
  lampPost("walk", -2.0, -2.3, 5.7, -2.0, -1.5); lampPost("walk", -9.5, -2.3, 5.7, -9.5, -1.5); lampPost("walk", 5.5, -2.3, 5.7, 5.5, -1.5);
  lampPost("gate", -4.6, -.9, 5.5, -.5, -.9);
  lampPost("deck", -3.5, 6.6, 5.3, -3.5, 5.5);
  // lights in the village and a beacon on the flag tower
  const dot = new THREE.MeshBasicMaterial({ color: new THREE.Color(5, 3.4, 1.7), fog: false }), red = new THREE.MeshBasicMaterial({ color: new THREE.Color(6, .5, .3), fog: false });
  for (let k = 0; k < 22; k++) { const m = new THREE.Mesh(BOXG, dot); m.scale.set(1.1, .9, .4); m.position.set(VIL.x - 70 + hash(k * 2.3) * 150, VIL.y + 3 + hash(k * 4.1) * 13, VIL.z + 30 - Math.floor(hash(k * 6.7) * 3) * 26 + 8); SET.deck.add(m); }
  const b = new THREE.Mesh(BOXG, red); b.scale.setScalar(1.6); b.position.set(POLE.x, POLE.y + 78, POLE.z); SET.deck.add(b);
}

// ================================================================= the shots
const hideAll = () => { for (const k in C) C[k].root.visible = false; birds.visible = false; };
const show = (h, x, z, ry) => { h.root.visible = true; h.place(x, 0, z, ry); return h; };
// head yaw (figure's left +) that looks at a world point
const yawTo = (h, x, z, lim = 1.0) => { let a = Math.atan2(x - h.root.position.x, z - h.root.position.z) - h.root.rotation.y; a = Math.atan2(Math.sin(a), Math.cos(a)); return clamp(a, -lim, lim); };
const _eye = v3(0, 0, 0), _eye2 = v3(0, 0, 0);

// ---- shot 1: led along the wire fence at night, walking towards a low camera that backs away
const V_WALK = 1.0;
const OFF_A = [[0, .15], [-1.35, -.5], [-1.7, .62], [-3.0, -.35], [-3.3, .72], [-4.6, .1], [-5.0, -.62]];
function shotWalk(t) {
  const gx = -3.3 + V_WALK * t;
  GROUP.forEach((k, i) => {
    const h = show(C[k], gx + OFF_A[i][0], OFF_A[i][1], PI / 2), cyc = 1.1 * (.94 + .14 * hash(i * 3.1)) * (h.spec.height / 1.7);
    // the fence is on their right: a few of them look at the wire and the sign as they pass
    const lk = [0, [-.5, .25, -.7, 0, -.35, .3, -.6][i] * (.75 + .25 * Math.sin(t * 1.3 + i * 2)), 0][1];
    walk(h, (h.root.position.x + 30) / cyc + i * .37, { cycle: cyc, look: [lk, i === 2 ? .08 : .02], arm: .8 + .35 * hash(i * 7.7), lean: .04 + .02 * hash(i) });
    if (i === 0) h.paper.visible = false;
  });
  const p = v3(gx + 4.4 + .25 * t, 1.02 + .03 * t, 1.8), l = v3(gx - 1.1, 1.3, .1);
  return { p, l, fov: 35, focus: p.distanceTo(v3(gx, 1.4, .15)), ap: .3, fog: [7, 110], ridgeY: 0, vig: .55,
    key: [v3(-2.0, 5.6, -1.5), v3(-1.9, 0, .4), 200, .62], key2: [v3(-6.2, 5.6, -1.5), v3(-5.6, 0, .3), 190, .66],
    sun: [v3(.8, .45, .55), .3], rim: [v3(-.75, .5, -.45), .5], at: v3(gx - 2, 1, 0) };
}

// ---- shot 2: held at the line; the soldier's palm goes up, the guide holds out the permit
const STOPS = [[-1.05, -1.5], [-2.3, -1.95], [.95, -2.1], [-.1, -2.7], [-1.75, -3.0], [.75, -3.5], [-.9, -3.9]];
function shotGate(t) {
  barrier.rotation.z = 0;
  const sx = 1.02, sz = 2.0, e = t / 1.7;
  GROUP.forEach((k, i) => {
    const [x, z] = STOPS[i], h = show(C[k], x, z, (hash(i * 5.3) - .5) * .25);
    stand(h, { t, seed: i * 1.7, shift: i % 2 ? .65 : -.6, look: [yawTo(h, sx, sz + 1) * (i ? .85 : .5), i === 3 ? .06 : 0], lean: .03 + .02 * hash(i * 2.2) });
  });
  { // the guide: the left hand brings the permit up and out
    const g = C.guide, up = ss(t, .1, .95);
    g.paper.visible = true;
    g.hand("L", mix3(v3(2.3, -.9, .9), v3(1.7, 3.9, 3.7), up), v3(.7, -1, -.4));
    g.palm("L", mix3(v3(.1, -1, .25), v3(.05, .92, .4), up), mix3(v3(-1, 0, 0), v3(0, -.25, 1), up));
    g.fingers("L", .32 - .14 * up, .25);
  }
  { // the soldier, back to camera: weight set, the left palm raised to stop them
    const s = show(C.sold, sx, sz, PI - .12), up = ss(t, .05, .65), hold = 1 + .02 * Math.sin(t * 9) * (1 - up);
    stand(s, { t, seed: 9, shift: -.3, width: 1.25, look: [.08, 0], lean: .02 });
    s.hand("L", mix3(v3(2.4, -.9, .9), v3(1.6, 3.9 * hold, 4.3), up), v3(.9, -1, -.2));
    s.palm("L", mix3(v3(.1, -1, .25), v3(0, 1, .22), up), mix3(v3(-1, 0, 0), v3(0, -.12, 1), up));
    s.fingers("L", .32 * (1 - up) + .04, .1);
  }
  return { p: v3(.2, 1.62, 5.05 - .45 * sm(e)), l: v3(-.5, 1.3, -2.0), fov: 36, focus: 6.4 - .4 * sm(e), ap: .2, fog: [7, 90], ridgeY: 0, vig: .55,
    key: [v3(-.5, 5.2, .4), v3(-.7, .6, -2.6), 150, .62], key2: [v3(3.4, 4.2, 3.4), v3(1.0, 1, 1.4), 45, .6],
    sun: [v3(.25, .4, .9), .34], rim: [v3(-.5, .55, -.7), .22], at: v3(0, 1, -1) };
}

// ---- shot 3: the observatory deck; visitors bent to the telescopes, the far side of the border in the haze
const EYE_Y = 1.585;
function peer(h, x, t, seed) {
  show(h, x, TELZ + .8, PI);
  const o = { t, seed, shift: .25 * (seed % 2 ? 1 : -1), lean: .42, look: [.03 * Math.sin(t * .9 + seed), -.3], arms: false, width: 1.05, off: [0, 0, 0] };
  for (let pass = 0; pass < 3; pass++) {      // slide the hips until the eyes sit at the eyepiece
    stand(h, o); h.root.updateMatrixWorld(true);
    h.j["eye.L"].getWorldPosition(_eye); h.j["eye.R"].getWorldPosition(_eye2); _eye.add(_eye2).multiplyScalar(.5);
    o.off[1] += (EYE_Y - _eye.y) / h.s; o.off[2] += -((TELZ + .5) - _eye.z) / h.s;
  }
  stand(h, o);
  for (const S of ["L", "R"]) { const sg = S === "L" ? -1 : 1; h.hand(S, h.toModel(v3(x + sg * .27, 1.46, TELZ + .12)), v3(-sg * .8, -1, -.2)); h.fingers(S, .7, .3); }
}
function shotDeck(t) {
  const e = t / 1.6;
  peer(C.t6, TELX[1], t, 1); peer(C.t2, TELX[2], t, 2); peer(C.t1, TELX[3], t, 3); peer(C.t4, TELX[4], t, 4);
  { const h = show(C.guide, -5.0, -.9, PI + .5); stand(h, { t, seed: 6, shift: -.5, look: [.3, 0] }); h.paper.visible = false; }
  { const h = show(C.t5, 5.3, -1.6, PI - .3); stand(h, { t, seed: 7, shift: .4, look: [-.25, -.05] }); }
  { const h = show(C.sold, 7.6, .6, PI + .9); stand(h, { t, seed: 8, shift: -.2, width: 1.25, look: [.4, 0] }); }
  teleHeads.forEach((h, i) => { h.rotation.y = [.06, -.05, .04, -.03, .05, -.03][i] + .03 * Math.sin(t * .8 + i); });
  waveFlag(t);
  truck.position.set(-44 + 7.5 * t, 0, 70);
  return { p: v3(-1.5 + .3 * sm(e), 1.84, 4.0 - .7 * sm(e)), l: v3(1.3, 1.2, -6), fov: 40, focus: 5.8, ap: .2, fog: [70, 1700], ridgeY: -34, vig: .55,
    key: [v3(-3.5, 5.2, 5.5), v3(.8, .8, -2.2), 330, .6], key2: null,
    sun: [v3(.2, .7, -.5), .14], rim: [v3(.1, .35, -1), .3], at: v3(0, 1, -2) };
}
const SHOOT = { walk: shotWalk, gate: shotGate, deck: shotDeck };

function frame(t) {
  const k = t < S.gate[0] ? "walk" : t < S.deck[0] ? "gate" : "deck";
  for (const n in SET) SET[n].visible = n === k;
  hideAll();
  const r = SHOOT[k](t - S[k][0]);
  camera.position.copy(r.p); camera.fov = r.fov; camera.near = r.near || .05; camera.far = 7000;
  camera.updateProjectionMatrix(); camera.up.set(0, 1, 0); camera.lookAt(r.l);
  sky.position.copy(camera.position);
  ridges.position.y = r.ridgeY; ground.position.y = r.ridgeY - .6; patches.visible = k !== "deck";
  scene.fog.near = r.fog[0]; scene.fog.far = r.fog[1];
  aimSpot(key, r.key); aimSpot(key2, r.key2);
  aimDir(sun, r.at, r.sun[0].normalize(), r.sun[1]); aimDir(rim, r.at, r.rim[0].normalize(), r.rim[1]);
  for (const n in LAMPS) LAMPS[n].visible = n === k;
  scene.updateMatrixWorld(true);
  const cu = cocPass.uniforms; cu.uF.value = r.focus; cu.uAp.value = r.ap; cu.uAll.value = r.all || 0; cu.cn.value = camera.near; cu.cf.value = camera.far;
  const gu = grade.uniforms;
  gu.uTime.value = t; gu.uSat.value = .72; gu.uWarm.value = -.3; gu.uCon.value = .16; gu.uVig.value = r.vig; gu.uGrain.value = .04;
  gu.uDark.value = r.dark || 0; gu.uBino.value = 0; gu.uOpen.value = 1;
}
function renderAt(t) {
  if (!T.ready) return;
  frame(clamp(t, 0, S.end - 1e-4));
  renderer.setRenderTarget(sceneRT); renderer.render(scene, camera); renderer.setRenderTarget(null);
  composer.render();
}

const ready = (async () => {
  try { await Promise.all([document.fonts.load('700 40px "Noto Sans KR"', "도라전망대지뢰정지출입통제촬영금분단의끝통일시작디엠투어"), document.fonts.load('800 40px "Barlow Condensed"', "DORA"), document.fonts.load('700 40px "Barlow Condensed"', "DORA")]); } catch (e) {}
  MH = await loadMH(new URL("../mh/", import.meta.url).href);
  buildTextures();
  buildWorld();
  buildCast();
  buildWalk(); buildGate(); buildDeck();
  nightDress();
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
window.DMZ = { renderAt, ready, camera, SET, C, S, scene };
