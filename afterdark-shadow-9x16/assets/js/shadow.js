// The Shadow (AFTERDARK FILES No. 01): the 3D world. A storybook low-poly street (Maple Street) at dusk, in daylight
// and at night. The BOY casts no shadow; the town's shadows lie flat on the road, get up, play and dance on the roofs;
// he turns out to be one of them; at the end the real boy comes back and the shadow lies down at his feet again.
// Everything is a pure function of time t, drawn on HyperFrames' hf-seek; cue times come from window.CT
// (written by build/generate.py from the narration).
import * as THREE from "three";
import { RoundedBoxGeometry } from "three/addons/geometries/RoundedBoxGeometry.js";
import { EffectComposer } from "three/addons/postprocessing/EffectComposer.js";
import { UnrealBloomPass } from "three/addons/postprocessing/UnrealBloomPass.js";
import { OutputPass } from "three/addons/postprocessing/OutputPass.js";
import { ShaderPass } from "three/addons/postprocessing/ShaderPass.js";

const C = window.CT;
const W = 1080, H = 1920, DUR = C.end;
const PH = (i, j = 0) => C.P[i][j < 0 ? C.P[i].length + j : j];       // [start, end] of a narration phrase
const ps = (i, j = 0) => PH(i, j)[0], pe = (i, j = -1) => PH(i, j)[1];
const SHOTS = C.shots.map(([k, a], i) => ({ k, a, b: i + 1 < C.shots.length ? C.shots[i + 1][1] : DUR }));
const S = Object.fromEntries(SHOTS.map((s) => [s.k, s]));

// ---------------------------------------------------------------- helpers
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const ramp = (t, a, b) => clamp((t - a) / (b - a));
const sm = (x) => x * x * (3 - 2 * x);
const ss = (t, a, b) => sm(ramp(t, a, b));
const lerp = (a, b, x) => a + (b - a) * x;
const hash = (i) => { const s = Math.sin(i * 127.1 + 311.7) * 43758.5453; return s - Math.floor(s); };
const pulse = (t, a, w = .35) => Math.exp(-(((t - a) / w) ** 2));
const bump = (t, a, b, e = .35) => ss(t, a, a + e) * (1 - ss(t, b - e, b));
const eio = (x) => x < .5 ? 4 * x * x * x : 1 - (-2 * x + 2) ** 3 / 2;
const tmpC = new THREE.Color();
const V = new THREE.Vector3(), V2 = new THREE.Vector3(), PP = new THREE.Vector3(), Q = new THREE.Quaternion(), M4 = new THREE.Matrix4(), SC = new THREE.Vector3();
const face = (fx, fz, tx, tz) => Math.atan2(tx - fx, tz - fz);       // ry that turns a figure at f to look at t

// ---------------------------------------------------------------- renderer, scene, post (DOF -> bloom -> output -> grade)
const canvas = document.getElementById("gl");
const renderer = new THREE.WebGLRenderer({ canvas, antialias: false, powerPreference: "high-performance" });
renderer.setSize(W, H, false);
renderer.setPixelRatio(1);
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.toneMapping = THREE.NeutralToneMapping ?? THREE.ACESFilmicToneMapping;
const scene = new THREE.Scene();
scene.fog = new THREE.Fog(0x121733, 20, 90);
const NEAR = .05, FAR = 900;
const camera = new THREE.PerspectiveCamera(38, W / H, NEAR, FAR);
const sceneRT = new THREE.WebGLRenderTarget(W, H, { type: THREE.HalfFloatType, samples: 4 });
sceneRT.depthTexture = new THREE.DepthTexture(W, H);
sceneRT.depthTexture.type = THREE.UnsignedIntType;
const composer = new EffectComposer(renderer, new THREE.WebGLRenderTarget(W, H, { type: THREE.HalfFloatType }));
composer.setPixelRatio(1);
composer.setSize(W, H);
const VS = "varying vec2 vUv; void main(){ vUv = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.); }";
const cocPass = new ShaderPass({
  uniforms: { tScene: { value: null }, tDepth: { value: null }, uF: { value: 5 }, uAp: { value: .3 }, cn: { value: NEAR }, cf: { value: FAR } },
  vertexShader: VS,
  fragmentShader: `uniform sampler2D tScene, tDepth; uniform float uF, uAp, cn, cf; varying vec2 vUv;
    void main(){ vec4 c = texture2D(tScene, vUv); float d = texture2D(tDepth, vUv).x; float z = cn * cf / (cf - d * (cf - cn));
      gl_FragColor = vec4(c.rgb, clamp(uAp * (z - uF) / z, -1., 1.)); }`,
}, "tNone");
cocPass.uniforms.tScene.value = sceneRT.texture;
cocPass.uniforms.tDepth.value = sceneRT.depthTexture;
composer.addPass(cocPass);
const dofPass = new ShaderPass({
  uniforms: { tDiffuse: { value: null }, uMaxR: { value: 16 }, uRes: { value: new THREE.Vector2(W, H) } },
  vertexShader: VS,
  fragmentShader: `uniform sampler2D tDiffuse; uniform float uMaxR; uniform vec2 uRes; varying vec2 vUv;
    void main(){
      vec4 c0 = texture2D(tDiffuse, vUv); float s0 = c0.a, r0 = abs(s0) * uMaxR;
      vec3 acc = c0.rgb; float ws = 1.;
      for (int i = 0; i < 30; i++) {
        float fi = float(i) + .5; float r = sqrt(fi / 30.) * uMaxR; float a = fi * 2.39996323;
        vec4 c = texture2D(tDiffuse, vUv + vec2(cos(a), sin(a)) * r / uRes);
        float rs = abs(c.a) * uMaxR; if (c.a > s0) rs = min(rs, r0);
        float w = smoothstep(r - 1.5, r + .5, rs); acc += c.rgb * w; ws += w;
      }
      gl_FragColor = vec4(acc / ws, 1.);
    }`,
});
composer.addPass(dofPass);
const bloom = new UnrealBloomPass(new THREE.Vector2(W, H), .38, .55, .82);
composer.addPass(bloom);
composer.addPass(new OutputPass());
const grade = new ShaderPass({
  uniforms: { tDiffuse: { value: null }, uTime: { value: 0 }, uSat: { value: 1 }, uVig: { value: .3 }, uFlash: { value: 0 }, uCool: { value: 0 }, uWarm: { value: 0 },
    uCA: { value: 0 }, uCon: { value: 0 }, uSepia: { value: 0 }, uGrain: { value: .03 }, uLift: { value: 0 }, uDark: { value: 0 } },
  vertexShader: VS,
  fragmentShader: `uniform sampler2D tDiffuse; uniform float uTime, uSat, uVig, uFlash, uCool, uWarm, uCA, uCon, uSepia, uGrain, uLift, uDark; varying vec2 vUv;
    float h(vec2 p){ return fract(sin(dot(p, vec2(12.9898, 78.233))) * 43758.5453); }
    void main(){
      vec2 d = vec2(.5) - vUv;
      vec3 c = vec3(texture2D(tDiffuse, vUv + d * uCA).r, texture2D(tDiffuse, vUv).g, texture2D(tDiffuse, vUv - d * uCA).b);
      float g = dot(c, vec3(.299, .587, .114));
      c = mix(vec3(g), c, uSat);
      c = mix(c, c * vec3(.86, .96, 1.14), uCool);
      c = mix(c, c * vec3(1.08, 1.0, .88), uWarm);
      vec3 sep = vec3(g * 1.07 + .04, g * .93 + .02, g * .72);
      c = mix(c, sep, uSepia);
      c = (c - .5) * (1. + uCon) + .5;
      c += uLift * vec3(.02, .025, .05);
      vec2 q = vUv - .5; float r = dot(q * vec2(1., .8), q * vec2(1., .8));
      c *= 1. - r * uVig * 2.4;
      vec2 px = vUv * vec2(1080., 1920.);
      c += (h(floor(px * .5) + fract(uTime * 7.13) * 97.) - .5) * uGrain;
      c = mix(c, vec3(1., .98, .94), uFlash);
      c *= 1. - uDark;
      gl_FragColor = vec4(c, 1.);
    }`,
});
composer.addPass(grade);

// ---------------------------------------------------------------- lights
const hemi = new THREE.HemisphereLight(0x9a8cd0, 0x2b2236, .7);
scene.add(hemi);
const sun = new THREE.DirectionalLight(0xffb070, 3);
sun.castShadow = true;
sun.shadow.mapSize.set(2048, 2048);
sun.shadow.bias = -.0005;
sun.shadow.normalBias = .03;
scene.add(sun, sun.target);
const lamp = new THREE.SpotLight(0xffb357, 0, 16, .9, .55, 1.15);           // the hero streetlight (or mom's flashlight)
lamp.castShadow = true;
lamp.shadow.mapSize.set(2048, 2048);
lamp.shadow.bias = -.0006;
lamp.shadow.normalBias = .02;
lamp.shadow.camera.near = .2;
scene.add(lamp, lamp.target);
const fill = new THREE.PointLight(0xffe2c8, 0, 6, 1.4);                         // a soft key near the camera for faces
const rim = new THREE.PointLight(0x9fb4ff, 0, 8, 1.4);
const headL = new THREE.SpotLight(0xfff0d0, 0, 22, .45, .6, 1.1);             // the truck's headlights
scene.add(fill, rim, headL, headL.target);
const poolL = [0, 1, 2].map(() => { const l = new THREE.PointLight(0xffb357, 0, 9, 1.3); scene.add(l); return l; });

// ---------------------------------------------------------------- materials and builders
const fm = (c, o = {}) => new THREE.MeshStandardMaterial({ color: c, roughness: .82, metalness: 0, flatShading: true, ...o });
const glow = (c, k = 1, o = {}) => { const m = new THREE.MeshBasicMaterial({ color: c, ...o }); m.color.multiplyScalar(k); return m; };
const WORLD = new THREE.Group(); scene.add(WORLD);
const add = (m, cast = true, recv = true, parent = WORLD) => { m.castShadow = cast; m.receiveShadow = recv; parent.add(m); return m; };
const mesh = (geo, m, x, y, z, parent = WORLD, cast = true) => { const o = add(new THREE.Mesh(geo, m.isMaterial ? m : fm(m)), cast, true, parent); o.position.set(x, y, z); return o; };
const box = (w, h, d, c, x, y, z, parent, cast) => mesh(new THREE.BoxGeometry(w, h, d), c, x, y, z, parent, cast);
const rbox = (w, h, d, r, c, x, y, z, parent, cast) => mesh(new RoundedBoxGeometry(w, h, d, 2, r), c, x, y, z, parent, cast);
const cyl = (r1, r2, h, c, x, y, z, seg = 8, parent, cast) => mesh(new THREE.CylinderGeometry(r1, r2, h, seg), c, x, y, z, parent, cast);
const ico = (r, d, c, x, y, z, parent, cast) => mesh(new THREE.IcosahedronGeometry(r, d), c, x, y, z, parent, cast);
function pix(w, h, draw) {
  const c = document.createElement("canvas"); c.width = w; c.height = h;
  draw(c.getContext("2d"), w, h);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; return t;
}
const LATE = [];
const FONT = (w, s) => `${w} ${s}px Manrope, sans-serif`, MONO = (s) => `700 ${s}px JBMono, monospace`;

// ---------------------------------------------------------------- sky dome (gradient, sun or moon glow, stars), the moon
const skyU = { uTop: { value: new THREE.Color() }, uMid: { value: new THREE.Color() }, uBot: { value: new THREE.Color() }, uGlowC: { value: new THREE.Color() },
  uGlowD: { value: new THREE.Vector3(0, .2, 1) }, uGlow: { value: 0 }, uStars: { value: 0 }, uHz: { value: .35 } };
const sky = new THREE.Mesh(new THREE.SphereGeometry(500, 48, 24), new THREE.ShaderMaterial({
  uniforms: skyU, side: THREE.BackSide, depthWrite: false, fog: false,
  vertexShader: "varying vec3 vD; void main(){ vD = position; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.); }",
  fragmentShader: `uniform vec3 uTop, uMid, uBot, uGlowC, uGlowD; uniform float uGlow, uStars, uHz; varying vec3 vD;
    void main(){ vec3 d = normalize(vD); float h = d.y;
      vec3 c = h > 0. ? mix(uMid, uTop, smoothstep(0., uHz, h)) : mix(uMid, uBot, smoothstep(0., -.15, h));
      float g = max(0., dot(d, normalize(uGlowD)));
      c += uGlowC * (pow(g, 6.) * .55 + pow(g, 60.) * 1.4) * uGlow;
      vec3 q = d * 260.; vec3 id = floor(q); float r = fract(sin(dot(id, vec3(12.9898, 78.233, 37.719))) * 43758.5453);
      vec3 f = fract(q) - .5; float st = step(.9975, r) * smoothstep(.45, .05, length(f)) * smoothstep(.06, .35, h);
      c += st * uStars * (.5 + .9 * fract(r * 91.7));
      gl_FragColor = vec4(c, 1.); }`,
}));
sky.frustumCulled = false; sky.renderOrder = -10; scene.add(sky);
const moonG = new THREE.Group(); scene.add(moonG);
const moonTex = pix(256, 256, (g, w, h) => {
  const gr = g.createRadialGradient(w / 2, h / 2, 0, w / 2, h / 2, w / 2); gr.addColorStop(0, "#fffaf0"); gr.addColorStop(.9, "#efe3c4"); gr.addColorStop(1, "#d9cba8");
  g.fillStyle = gr; g.beginPath(); g.arc(w / 2, h / 2, w / 2 - 1, 0, Math.PI * 2); g.fill();
  g.fillStyle = "rgba(170,160,140,.35)"; for (const [x, y, r] of [[.38, .36, .1], [.6, .55, .14], [.45, .68, .07], [.66, .3, .06], [.3, .58, .05]]) { g.beginPath(); g.arc(x * w, y * h, r * w, 0, Math.PI * 2); g.fill(); }
});
const haloTex = pix(256, 256, (g, w, h) => { const gr = g.createRadialGradient(w / 2, h / 2, 0, w / 2, h / 2, w / 2); gr.addColorStop(0, "rgba(255,245,220,.55)"); gr.addColorStop(.25, "rgba(220,215,255,.22)"); gr.addColorStop(1, "rgba(120,130,255,0)"); g.fillStyle = gr; g.fillRect(0, 0, w, h); });
const moonDisc = new THREE.Mesh(new THREE.CircleGeometry(1, 48), new THREE.MeshBasicMaterial({ map: moonTex, fog: false, transparent: true, depthWrite: false }));
moonDisc.material.color.setScalar(1.25);
const moonHalo = new THREE.Mesh(new THREE.PlaneGeometry(5.2, 5.2), new THREE.MeshBasicMaterial({ map: haloTex, fog: false, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending }));
moonG.add(moonHalo, moonDisc); moonHalo.position.z = -.01;
moonG.renderOrder = -9; moonDisc.renderOrder = -8; moonHalo.renderOrder = -9;

// ---------------------------------------------------------------- the street: road, curbs, sidewalks, lawns, driveways
const asphalt = fm(0x3c3d4a, { roughness: .95 }), walkM = fm(0x8d8a93), curbM = fm(0xa5a2a8), lawnM = fm(0x4f7044), lineM = fm(0xd8c27a);
box(200, .05, 7, asphalt, 0, -.025, 0, WORLD, false);
for (let k = -40; k < 40; k++) box(1.4, .012, .14, lineM, k * 2.6, .006, 0, WORLD, false);
for (const sgn of [1, -1]) {
  box(200, .16, .14, curbM, 0, .08, sgn * 3.57, WORLD, false);
  for (let k = -50; k < 50; k++) box(1.94, .14, 1.96, walkM, k * 2 + 1, .07, sgn * 4.62, WORLD, false);
  box(200, .12, 1.4, lawnM, 0, .06, sgn * 6.3, WORLD, false);
  box(200, .1, 40, fm(0x3c5a36), 0, .05, sgn * 27, WORLD, false);
}
const snowM = new THREE.MeshStandardMaterial({ color: 0xb8c0dc, roughness: 1, transparent: true, opacity: 0, depthWrite: false });
const snow = mesh(new THREE.PlaneGeometry(30, 14), snowM, 4, .17, 2.5, WORLD, false); snow.rotation.x = -Math.PI / 2;

// ---------------------------------------------------------------- houses (north side faces the road at z = 7; south mirrored)
const WIN = [];          // { m, x, z, row }: window panes that light at night
const winOn = glow(0xffc879, 1.5), winOff = fm(0x2a3148, { roughness: .35 }), winDay = fm(0x9fb7cf, { roughness: .25 });
const HOUSE_C = [[0x8fa7c2, 0x4b3f5c], [0xd9c7a0, 0x7a3e3a], [0x9db59a, 0x3f4e66], [0xe0a98c, 0x4a4560], [0xb9a6cf, 0x3f3a52], [0xe7dcc4, 0x5a3b34], [0x88a3a8, 0x6a3f3a]];
const HW = 6.4, HD = 6, HWH = 3.4, HR = 1.8;
const HOUSES = [];
function house(x, side, ci, extra = false) {
  const g = new THREE.Group(); g.position.set(x, 0, side * (7 + HD / 2)); if (side < 0) g.rotation.y = Math.PI; WORLD.add(g);
  const [wc, rc0] = HOUSE_C[ci % HOUSE_C.length], rc = extra ? 0x9a6452 : rc0;
  const wallM = fm(wc), roofM = fm(rc), trimM = fm(0xf3ede0), doorM = fm([0x7a3e3a, 0x2f4a62, 0x3f5a3a, 0x8a6a2a][ci % 4]);
  box(HW, HWH, HD, wallM, 0, HWH / 2, 0, g);
  const slope = Math.atan2(HR, HD / 2), len = Math.hypot(HD / 2 + .35, HR + .2);
  for (const s of [-1, 1]) { const r = box(HW + .5, .18, len, roofM, 0, HWH + HR / 2 + .05, s * (HD / 4 + .08), g); r.rotation.x = s * slope; }
  box(HW + .55, .2, .26, fm(0x2a2433), 0, HWH + HR + .1, 0, g);                                                    // ridge cap
  const tri = new THREE.Shape(); tri.moveTo(-HD / 2, 0); tri.lineTo(HD / 2, 0); tri.lineTo(0, HR); tri.closePath();
  for (const s of [-1, 1]) { const gb = mesh(new THREE.ShapeGeometry(tri), wallM, s * (HW / 2 - .001), HWH, 0, g); gb.rotation.y = s * Math.PI / 2; gb.material.side = THREE.DoubleSide; }
  const fz = -HD / 2;                                                                                                  // the front wall (local)
  box(1.1, 2.1, .12, doorM, 0, 1.05, fz - .04, g); box(1.3, .12, .16, trimM, 0, 2.16, fz - .05, g);
  cyl(.04, .04, .02, 0xd9b45a, .38, 1.05, fz - .11, 8, g).rotation.x = Math.PI / 2;
  box(2.2, .16, .9, fm(0x9a948f), 0, .08, fz - .45, g); box(1.6, .16, .5, fm(0x9a948f), 0, .2, fz - .25, g);         // steps
  const wins = [[-2.0, 1.55, 0], [2.0, 1.55, 0], [0, HWH + .75, 1]];
  for (const [wx, wy, row] of wins) {
    const big = row === 0, ww = big ? 1.25 : .9, wh = big ? 1.2 : .8;
    box(ww + .2, wh + .2, .1, trimM, wx, wy, fz - .03, g);
    const pane = mesh(new THREE.PlaneGeometry(ww, wh), winOff, wx, wy, fz - .09, g, false); pane.rotation.y = Math.PI;
    box(.06, wh, .04, trimM, wx, wy, fz - .1, g); box(ww, .06, .04, trimM, wx, wy, fz - .1, g);
    WIN.push({ m: pane, x: x + (side < 0 ? -wx : wx), side, row, k: WIN.length });
  }
  box(.9, .12, .3, trimM, -2.0, .9, fz - .14, g); box(.9, .12, .3, trimM, 2.0, .9, fz - .14, g);                       // sills
  for (const s of [-1, 1]) { const b = ico(.32, 0, 0x3f6a3c, s * 2.0, .3, fz - .45, g); b.scale.set(1.4, .8, .8); }  // shrubs
  const H = { g, x, side, ridge: HWH + HR + .2 };
  if (extra) {                                                                                                         // the boy's house: chimney, antenna
    H.chim = box(.62, 1.6, .62, fm(0x8a4a3a), 2.75, HWH + HR * .62 + .3, -1.15, g);
    box(.74, .14, .74, fm(0x5a3a30), 2.75, HWH + HR * .62 + 1.12, -1.15, g);
    const ant = new THREE.Group(); ant.position.set(-2.75, HWH + HR + .2, 0); g.add(ant);
    cyl(.025, .025, 1.3, 0x3a3a44, 0, .65, 0, 6, ant); for (const [y, w] of [[1.05, .9], [.8, .7], [.55, .5]]) box(w, .03, .03, 0x3a3a44, 0, y, 0, ant);
  }
  HOUSES.push(H); return H;
}
const NX = [-27, -18, -9, 0, 9, 18, 27];
NX.forEach((x, i) => house(x, 1, i + 1, x === 0));
[-22.5, -13.5, -4.5, 4.5, 13.5, 22.5].forEach((x, i) => house(x, -1, i + 3));
const BOYHOUSE = HOUSES[3];

// lawn fences on a few houses, trees
const picket = fm(0xeee6d6);
for (const x0 of [-9, 18, -18]) for (let k = 0; k < 14; k++) { const px = x0 - 3.1 + k * .48; box(.1, .7, .06, picket, px, .45, 5.75, WORLD); }
for (const x0 of [-9, 18, -18]) for (const y of [.35, .62]) box(6.6, .07, .05, picket, x0, y, 5.73, WORLD);
function tree(x, z, s = 1, seed = 1) {
  const g = new THREE.Group(); g.position.set(x, 0, z); g.scale.setScalar(s); WORLD.add(g);
  cyl(.13, .18, 1.6, 0x5a4232, 0, .8, 0, 6, g);
  const leaf = fm([0x3f6a3c, 0x4f7a42, 0x5a7a3a][seed % 3]);
  for (const [dx, dy, dz, r] of [[0, 2.1, 0, .9], [.45, 1.7, .2, .62], [-.4, 1.75, -.15, .66], [.05, 2.7, .05, .6]]) ico(r, 1, leaf, dx, dy, dz, g);
  return g;
}
const TREES = [[-6.3, 6.4, 1.1], [3.6, 6.45, 1.0], [12.9, 6.4, 1.15], [-20.8, 6.4, 1.1], [21.2, 6.4, 1.0], [-4.0, -6.4, 1.1], [6.4, -6.4, 1.0], [14.6, -6.3, 1.1], [-15, -6.4, 1.0]];
TREES.forEach(([x, z, s], i) => tree(x, z, s, i));

// streetlights: post, arm and head over the curb; a soft light cone under each head at night
const lampPostM = fm(0x2c2f3a, { roughness: .6 }), lampHeadM = glow(0xffd08a, 1);
const coneM = new THREE.ShaderMaterial({
  uniforms: { uI: { value: 0 } }, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, side: THREE.DoubleSide,
  vertexShader: "varying vec2 vUv; varying float vF; void main(){ vUv = uv; vec4 wp = modelMatrix * vec4(position, 1.); vec3 n = normalize(mat3(modelMatrix) * normal); vF = abs(dot(n, normalize(cameraPosition - wp.xyz))); gl_Position = projectionMatrix * viewMatrix * wp; }",
  fragmentShader: "uniform float uI; varying vec2 vUv; varying float vF; void main(){ float a = pow(vUv.y, 1.8) * pow(vF, 1.6) * uI; gl_FragColor = vec4(vec3(1., .74, .42) * a, 1.); }",
});
const LAMPS = [];
function streetlamp(x, side) {
  const g = new THREE.Group(); g.position.set(x, 0, side * 4.95); if (side < 0) g.rotation.y = Math.PI; WORLD.add(g);
  cyl(.07, .1, 3.6, lampPostM, 0, 1.8, 0, 8, g); cyl(.16, .2, .3, lampPostM, 0, .15, 0, 8, g);
  const arm = box(.08, .08, .75, lampPostM, 0, 3.55, -.32, g);
  const head = rbox(.42, .16, .5, .05, lampPostM, 0, 3.47, -.62, g);
  const bulb = box(.3, .04, .36, lampHeadM, 0, 3.38, -.62, g, false);
  const cone = new THREE.Mesh(new THREE.CylinderGeometry(.16, 1.7, 3.3, 28, 1, true), coneM); cone.position.set(0, 3.38 - 1.65, -.62); g.add(cone);
  const L = { g, x, side, head: new THREE.Vector3(x, 3.36, side * (4.95 - .62)), bulb, cone };
  LAMPS.push(L); return L;
}
[-13.5, -4.5, 4.5, 13.5].forEach((x) => streetlamp(x, 1));
[-9, 0, 9].forEach((x) => streetlamp(x, -1));
const L0 = LAMPS[2];                                      // the hero lamp, by the boy's house (x 4.5)

// the MAPLE ST sign on the corner
const signG = new THREE.Group(); signG.position.set(7.6, 0, 3.95); WORLD.add(signG);
cyl(.045, .05, 2.9, 0x5a5f6a, 0, 1.45, 0, 8, signG);
const signM = new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: .5 });
LATE.push([signM, "sign"]);
const signEdge = fm(0x1f6a44);
for (const [w, y, ry] of [[1.5, 2.75, 0], [1.3, 3.1, Math.PI / 2]]) { const sg = add(new THREE.Mesh(new THREE.BoxGeometry(w, .32, .04), [signEdge, signEdge, signEdge, signEdge, signM, signM]), true, true, signG); sg.position.y = y; sg.rotation.y = ry; }

// the moving truck (faces +x; passenger door on +z)
const TRUCK = new THREE.Group(); WORLD.add(TRUCK);
rbox(1.5, 1.55, 2.05, .14, 0x2f5f8a, 2.05, 1.25, 0, TRUCK); rbox(1.2, .5, 2.0, .1, 0x2f5f8a, 2.35, .65, 0, TRUCK);
box(.06, .62, 1.8, fm(0x1a2230, { roughness: .2 }), 2.82, 1.55, 0, TRUCK);                                            // windshield
rbox(3.9, 2.35, 2.15, .08, 0xeeeae0, -.75, 1.62, 0, TRUCK); box(3.92, .3, 2.17, fm(0xe0803a), -.75, 1.15, 0, TRUCK);
box(5.6, .25, 1.7, fm(0x2a2a30), .2, .5, 0, TRUCK);
const WHEELS = [];
for (const wx of [2.05, -1.75]) for (const wz of [-1.0, 1.0]) { const w = cyl(.42, .42, .3, 0x1e1e24, wx, .42, wz, 14, TRUCK); w.rotation.x = Math.PI / 2; WHEELS.push(w); cyl(.2, .2, .32, 0x9a9aa4, wx, .42, wz, 10, TRUCK).rotation.x = Math.PI / 2; }
const hlM = glow(0xfff2d0, 2.2);
for (const z of [-.7, .7]) box(.06, .2, .32, hlM, 2.97, .8, z, TRUCK, false);
for (const z of [-.8, .8]) box(.06, .26, .2, glow(0xff3030, 1.6), -2.72, .9, z, TRUCK, false);
const doorG = new THREE.Group(); doorG.position.set(2.72, 1.12, 1.04); TRUCK.add(doorG);
box(1.05, 1.15, .06, fm(0x2f5f8a), -.52, 0, 0, doorG); box(.7, .45, .03, fm(0x1a2230, { roughness: .2 }), -.5, .3, .02, doorG);
const truckTexM = new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: .6, transparent: true });
LATE.push([truckTexM, "truckSide"]);
const truckSide = mesh(new THREE.PlaneGeometry(3.4, .9), truckTexM, -.75, 1.95, 1.08, TRUCK, false);

const hyd = new THREE.Group(); hyd.position.set(-8.22, .14, 4.4); WORLD.add(hyd);
cyl(.14, .16, .55, 0xc63d2f, 0, .28, 0, 10, hyd); ico(.15, 1, 0xc63d2f, 0, .58, 0, hyd); cyl(.06, .06, .36, 0xc63d2f, 0, .35, 0, 8, hyd).rotation.z = Math.PI / 2; cyl(.2, .2, .06, 0xb03328, 0, .04, 0, 10, hyd);
// a shadow ball, light rings that mark where a shadow should be, seasonal particles
const INK = new THREE.MeshBasicMaterial({ color: 0x0b0a17 });
const ball = mesh(new THREE.IcosahedronGeometry(.15, 2), INK, 0, 0, 0, WORLD, false);
const ringM = glow(0xffb547, 1.7, { transparent: true });
function makeRing() {
  const g = new THREE.Group(); WORLD.add(g);
  for (let k = 0; k < 28; k++) { const a = k / 28 * Math.PI * 2; const s = new THREE.Mesh(new THREE.BoxGeometry(.11, .015, .035), ringM); s.position.set(Math.cos(a), .02, Math.sin(a)); s.rotation.y = -a + Math.PI / 2; g.add(s); }
  const lm = new THREE.MeshBasicMaterial({ color: 0xffffff, transparent: true, depthWrite: false }); LATE.push([lm, "noShadow"]);
  const lab = new THREE.Mesh(new THREE.PlaneGeometry(1.0, .25), lm); lab.position.y = .45; g.add(lab);
  return { g, lab };
}
const RINGS = [makeRing(), makeRing()];
const PN = 220;
const partM = new THREE.InstancedMesh(new THREE.PlaneGeometry(.1, .07), new THREE.MeshBasicMaterial({ color: 0xffffff, side: THREE.DoubleSide }), PN);
partM.frustumCulled = false; WORLD.add(partM);
for (let k = 0; k < PN; k++) partM.setColorAt(k, tmpC.set(0xffffff));
const ZERO = new THREE.Matrix4().makeScale(0, 0, 0);

// ---------------------------------------------------------------- characters: soft low-poly chibi kids, and the ink shadow people
const HIP = .4;
const ZAX = new THREE.Vector3(0, 0, 1);
const onSphere = (m, dir, R, out = 0) => { const d = V.set(...dir).normalize(); m.position.copy(d).multiplyScalar(R + out); m.quaternion.setFromUnitVectors(ZAX, d); return m; };
const INKU = { uInkY: { value: -99 }, uInkC: { value: new THREE.Color(0x0b0a17) } };
function inkPatch(m) {           // the boy's materials: everything below world height uInkY turns to ink, with a glowing seam
  m.onBeforeCompile = (sh) => {
    sh.uniforms.uInkY = INKU.uInkY; sh.uniforms.uInkC = INKU.uInkC;
    sh.vertexShader = sh.vertexShader.replace("#include <common>", "#include <common>\nvarying float vWY;").replace("#include <project_vertex>", "#include <project_vertex>\nvWY = (modelMatrix * vec4(transformed, 1.)).y;");
    sh.fragmentShader = sh.fragmentShader.replace("#include <common>", "#include <common>\nvarying float vWY; uniform float uInkY; uniform vec3 uInkC;").replace("#include <dithering_fragment>",
      "#include <dithering_fragment>\nfloat inkF = smoothstep(uInkY + .015, uInkY - .015, vWY); float seam = exp(-pow((vWY - uInkY) / .022, 2.)) * step(-50., uInkY);\ngl_FragColor.rgb = mix(gl_FragColor.rgb, uInkC, inkF) + vec3(.8, .72, 1.) * seam * 2.2;");
  };
  m.customProgramCacheKey = () => "inkpatch";
  return m;
}
const EYE_W = glow(0xfdfbf2, 1.35), PUPIL = new THREE.MeshBasicMaterial({ color: 0x0b0a17 });
function makeKid(sp) {
  const base = new THREE.Group(); WORLD.add(base);                 // position + heading
  const squash = new THREE.Group(); base.add(squash);              // flattens onto the ground (lying as a shadow)
  const tilt = new THREE.Group(); squash.add(tilt);                // tips over around the feet
  const root = new THREE.Group(); tilt.add(root);
  const hips = new THREE.Group(); hips.position.y = HIP; root.add(hips);
  const parts = [], basics = [];
  const ink = !!sp.ink, cast = !!sp.cast;
  const M = (c) => ink ? INK : (sp.patch ? inkPatch(fm(c)) : fm(c));
  const P = (geo, m, parent, x, y, z) => { const o = new THREE.Mesh(geo, m); o.position.set(x, y, z); o.castShadow = cast; o.receiveShadow = !ink; parent.add(o); parts.push(o); return o; };
  const top = M(sp.top), pants = M(sp.pants), skin = M(sp.skin), hair = M(sp.hair), shoe = M(sp.shoe), dark = M(0x1a1520);
  P(new THREE.IcosahedronGeometry(.16, 1), pants, hips, 0, -.01, 0).scale.set(1.15, .55, .95);
  const torso = new THREE.Group(); hips.add(torso);
  P(new THREE.CylinderGeometry(.15, .2, .4, 8), top, torso, 0, .2, 0);
  if (!ink) { P(new THREE.BoxGeometry(.06, .34, .02), M(sp.inner), torso, 0, .2, .178).rotation.x = -.11; }
  P(new THREE.TorusGeometry(.12, .045, 6, 10), top, torso, 0, .39, 0).rotation.x = Math.PI / 2;
  if (sp.hood) { const hd = P(new THREE.TorusGeometry(.14, .06, 6, 10), top, torso, 0, .42, -.08); hd.rotation.x = Math.PI / 2 - .5; }
  const neck = new THREE.Group(); neck.position.y = .4; torso.add(neck);
  const head = new THREE.Group(); head.rotation.order = "YXZ"; neck.add(head);
  const R = .28;
  const fc = new THREE.Group(); fc.position.y = .25; head.add(fc);
  P(new THREE.IcosahedronGeometry(R, 3), skin, fc, 0, 0, 0);
  const eyes = [], hl = [], arcs = [], sEyes = [], sPup = [], sArc = [], faceBits = [];
  for (const s of [-1, 1]) {
    if (!ink) {
      const e = P(new THREE.SphereGeometry(.036, 10, 8), dark, fc, 0, 0, 0); onSphere(e, [s * .34, -.02, .94], R, -.005); e.scale.set(1, 1.2, .45); eyes.push(e);
      const h = P(new THREE.SphereGeometry(.011, 6, 4), new THREE.MeshBasicMaterial({ color: 0xffffff }), fc, 0, 0, 0); onSphere(h, [s * .34 + .045, .05, .94], R, .02); hl.push(h); basics.push(h);
      const arc = P(new THREE.TorusGeometry(.03, .008, 5, 12, Math.PI), dark, fc, 0, 0, 0); onSphere(arc, [s * .34, -.04, .94], R, .004); arcs.push(arc);
      const bl = P(new THREE.CircleGeometry(.05, 10), new THREE.MeshBasicMaterial({ color: 0xf29b9b, transparent: true, opacity: .55, depthWrite: false }), fc, 0, 0, 0); onSphere(bl, [s * .62, -.3, .73], R, .004); bl.scale.set(1.2, .75, 1); basics.push(bl);
      const brow = P(new THREE.CapsuleGeometry(.009, .05, 2, 6), hair, fc, 0, 0, 0); onSphere(brow, [s * .34, .38, .86], R, .01); brow.rotateZ(Math.PI / 2); faceBits.push(brow);
    }
    // the shadow eyes: soft white ovals with a dark pupil and a glint (hidden on a normal kid until he turns)
    const se = new THREE.Mesh(new THREE.CircleGeometry(.062, 20), EYE_W); onSphere(se, [s * .33, .0, .94], R, .006); se.scale.set(.85, 1.15, 1); fc.add(se); sEyes.push(se);
    const pu = new THREE.Mesh(new THREE.CircleGeometry(.03, 14), PUPIL); pu.position.set(0, -.008, .003); se.add(pu); sPup.push(pu);
    const gl = new THREE.Mesh(new THREE.CircleGeometry(.01, 8), EYE_W); gl.position.set(.012, .014, .002); pu.add(gl);
    const sa = new THREE.Mesh(new THREE.TorusGeometry(.04, .011, 5, 14, Math.PI), EYE_W); onSphere(sa, [s * .33, -.02, .94], R, .008); fc.add(sa); sArc.push(sa);
  }
  const mouthG = new THREE.Group(); fc.add(mouthG); onSphere(mouthG, [0, -.42, .9], R, -.002);
  const MO = {};
  if (!ink) {
    onSphere(P(new THREE.SphereGeometry(.014, 6, 4), M(sp.skinD), fc, 0, 0, 0), [0, -.2, .98], R, 0);
    const lipD = M(0x5a2a2a), red = sp.patch ? inkPatch(fm(0xd9605a)) : fm(0xd9605a);
    MO.smile = P(new THREE.TorusGeometry(.035, .008, 5, 12, Math.PI), lipD, mouthG, 0, .015, 0); MO.smile.rotation.z = Math.PI;
    MO.grin = new THREE.Group(); mouthG.add(MO.grin); P(new THREE.CircleGeometry(.045, 14, Math.PI, Math.PI), lipD, MO.grin, 0, .012, 0); P(new THREE.CircleGeometry(.028, 10, Math.PI, Math.PI), red, MO.grin, 0, -.006, .001);
    MO.o = P(new THREE.SphereGeometry(.022, 10, 8), lipD, mouthG, 0, 0, 0); MO.o.scale.set(.9, 1.15, .3);
    MO.flat = P(new THREE.CapsuleGeometry(.006, .04, 2, 6), lipD, mouthG, 0, 0, 0); MO.flat.rotation.z = Math.PI / 2;
    MO.sad = P(new THREE.TorusGeometry(.03, .008, 5, 12, Math.PI), lipD, mouthG, 0, -.012, 0);
  } else {
    MO.smile = new THREE.Mesh(new THREE.TorusGeometry(.032, .008, 5, 12, Math.PI), EYE_W); MO.smile.rotation.z = Math.PI; MO.smile.position.y = .02; mouthG.add(MO.smile);
  }
  // hair
  const cap = P(new THREE.SphereGeometry(R + .03, 12, 8, 0, Math.PI * 2, 0, 1.28), hair, fc, 0, 0, 0); cap.rotation.x = -.22;
  P(new THREE.IcosahedronGeometry(.3, 1), hair, fc, 0, -.1, -.1).scale.set(1.04, 1.12, .78);
  for (const s of [-1, 1]) { const lock = P(new THREE.IcosahedronGeometry(.12, 1), hair, fc, s * .255, -.12, .02); lock.scale.set(.45, 1.3, .75); }
  for (const [x, rz] of [[-.12, .35], [.0, 0], [.13, -.35]]) { const b = P(new THREE.IcosahedronGeometry(.1, 1), hair, fc, x, .19, .2); b.scale.set(1.05, .5, .55); b.rotation.z = rz; }
  if (sp.messy) for (const [x, y, z] of [[-.08, .29, .05], [.1, .3, -.02], [0, .27, -.14]]) { const t = P(new THREE.ConeGeometry(.06, .14, 5), hair, fc, x, y, z); t.rotation.set(-.4, 0, x * 3); }
  if (sp.long) { const back = P(new THREE.IcosahedronGeometry(.22, 1), hair, fc, 0, -.32, -.13); back.scale.set(1.25, 1.35, .55); }
  if (sp.bun) P(new THREE.IcosahedronGeometry(.1, 1), hair, fc, 0, .3, -.12);
  if (sp.pig) for (const s of [-1, 1]) P(new THREE.IcosahedronGeometry(.09, 1), hair, fc, s * .3, .12, -.08);
  if (sp.cap) { P(new THREE.SphereGeometry(R + .045, 12, 6, 0, Math.PI * 2, 0, 1.2), M(sp.capC ?? sp.hair), fc, 0, .02, 0); const br = P(new THREE.CylinderGeometry(.2, .2, .025, 12, 1, false, -Math.PI / 2, Math.PI), M(sp.capC ?? sp.hair), fc, 0, .1, .16); br.rotation.x = -.15; }
  // limbs
  const sh = [], el = [], hand = [], hp = [], kn = [];
  for (let k = 0; k < 2; k++) {
    const s = k ? 1 : -1;
    const a = new THREE.Group(); a.position.set(s * .185, .34, 0); torso.add(a); sh.push(a);
    P(new THREE.CylinderGeometry(.062, .056, .2, 6), top, a, 0, -.09, 0);
    const e = new THREE.Group(); e.position.y = -.19; a.add(e); el.push(e);
    P(new THREE.CylinderGeometry(.056, .05, .17, 6), top, e, 0, -.08, 0);
    hand.push(P(new THREE.IcosahedronGeometry(.05, 1), skin, e, 0, -.2, 0));
    const h = new THREE.Group(); h.position.set(s * .085, 0, 0); hips.add(h); hp.push(h);
    P(new THREE.CylinderGeometry(.068, .062, .2, 6), pants, h, 0, -.1, 0);
    const kk = new THREE.Group(); kk.position.y = -.2; h.add(kk); kn.push(kk);
    P(new THREE.CylinderGeometry(.058, .052, .16, 6), pants, kk, 0, -.08, 0);
    P(new THREE.IcosahedronGeometry(.07, 1), shoe, kk, 0, -.175, .035).scale.set(.95, .6, 1.4);
  }
  for (const o of [...sEyes, ...sArc, MO.smile]) o.visible = ink;
  base.traverse((o) => { if (o.isMesh) o.frustumCulled = false; });
  return { sp, base, squash, tilt, root, hips, torso, head, fc, sh, el, hand, hp, kn, eyes, hl, arcs, MO, sEyes, sPup, sArc, basics, faceBits, parts, ink, seed: sp.seed || 1, sc: sp.scale || 1 };
}
const gy = (z) => { const a = Math.abs(z); return a < 3.5 ? 0 : a < 5.62 ? .14 : a < 7 ? .12 : 0; };
const pose = (o = {}) => ({ x: 0, y: 0, z: 0, ry: 0, lean: 0, tw: 0, hy: 0, hp: 0, hr: 0, a: [[.06, .14, .2], [.06, .14, .2]], l: [[0, 0], [0, 0]], ...o });
function applyPose(P, p, flat = 0, flen = 1.35) {
  P.base.position.set(p.x, p.y + (p.abs ? 0 : gy(p.z)), p.z); P.base.rotation.y = p.ry; P.base.scale.setScalar(P.sc);
  const f = eio(clamp(flat));
  P.tilt.rotation.x = -Math.PI / 2 * f;
  P.squash.scale.set(1, lerp(1, .035, ss(flat, .25, 1)), lerp(1, flen, f));
  P.torso.rotation.set(p.lean, p.tw, 0);
  P.head.rotation.set(p.hp, p.hy, p.hr);
  for (let k = 0; k < 2; k++) {
    P.sh[k].rotation.set(-p.a[k][0], 0, (k ? 1 : -1) * p.a[k][1]);
    P.el[k].rotation.x = -p.a[k][2];
    P.hp[k].rotation.x = -p.l[k][0];
    P.kn[k].rotation.x = p.l[k][1];
  }
}
let NOW = 0;
const blinkAt = (seed, t) => { const p = 2.7 + hash(seed) * 1.8, u = (t + hash(seed * 3) * 7) % p; return u < .13 ? Math.sin(Math.PI * u / .13) : 0; };
function setFace(P, f = {}) {
  const shadowEyes = !!(P.ink || f.shadow);
  if (!P.ink) {
    let mouth = f.mouth || "smile";
    for (const k in P.MO) P.MO[k].visible = !f.shadow && k === mouth;
    P.faceBits.forEach((b) => (b.visible = true));
    const happy = f.eyes === "happy";
    P.arcs.forEach((a) => (a.visible = !f.shadow && happy));
    const close = happy ? 1 : Math.max(f.eyes === "closed" ? 1 : f.eyes === "half" ? .55 : 0, blinkAt(P.seed, NOW));
    const wide = f.eyes === "wide" ? 1.2 : 1;
    P.eyes.forEach((e) => { e.visible = !f.shadow && !happy; e.scale.set(wide, 1.2 * wide * (1 - close * .9) + .001, .45); });
    P.hl.forEach((h) => (h.visible = !f.shadow && close < .5 && !happy));
    for (const b of P.basics) if (!P.hl.includes(b)) b.visible = !f.shadow;
  } else {
    P.MO.smile.visible = !!f.smile;
  }
  const open = f.open ?? 1;                                          // shadow eyes: how far open (0 while lying flat)
  const happyS = shadowEyes && f.eyes === "happy";
  const cl = f.eyes === "closed" ? 1 : blinkAt(P.seed + 11, NOW);
  P.sEyes.forEach((e, i) => {
    const wink = f.wink && i === 1 ? f.wink : 0;
    e.visible = shadowEyes && !happyS && open > .02;
    e.scale.set(.85, Math.max(.02, 1.15 * open * (1 - .92 * Math.max(cl, wink))), 1);
  });
  P.sArc.forEach((a, i) => (a.visible = shadowEyes && (happyS || (f.wink && i === 1 && f.wink > .9)) && open > .5));
  const lx = f.look ? f.look[0] : 0, ly = f.look ? f.look[1] : 0;
  P.sPup.forEach((p) => p.position.set(lx * .018, ly * .02 - .008, .003));
}
const show = (P, v) => (P.base.visible = v);

// the cast: the BOY (no shadow, ever), the real boy at the end, three neighbour kids, six shadow people
const BOY_SP = { top: 0xf2b33d, inner: 0x2e2a38, pants: 0x2f3b5c, skin: 0xf2cfb0, skinD: 0xe2b292, hair: 0x5a3a28, shoe: 0xd9483b, hood: true, messy: true, seed: 3 };
const BOY = makeKid({ ...BOY_SP, patch: true });
const REAL = makeKid({ ...BOY_SP, seed: 6, scale: 1.12 });
const KIDS = [
  makeKid({ top: 0x5fa8d3, inner: 0xffffff, pants: 0x3a3550, skin: 0xc98e64, skinD: 0xb27650, hair: 0x1e1b18, shoe: 0xffffff, cap: true, capC: 0xd9483b, cast: true, seed: 5 }),
  makeKid({ top: 0xe86a8a, inner: 0xffffff, pants: 0x2e2a3a, skin: 0xf0c8a8, skinD: 0xddae8c, hair: 0xa0522d, shoe: 0xffffff, pig: true, cast: true, seed: 7 }),
  makeKid({ top: 0x6fbf73, inner: 0x2e2a38, pants: 0x3a5a8c, skin: 0x8e5e40, skinD: 0x784c32, hair: 0x1e1b18, shoe: 0x2e2a38, cast: true, seed: 9 }),
];
const SHD = [
  makeKid({ ink: true, scale: .78, pig: true, seed: 21 }),            // 0: the smallest (she waves, she points)
  makeKid({ ink: true, scale: 1.0, long: true, seed: 22 }),
  makeKid({ ink: true, scale: 1.08, cap: true, seed: 23 }),
  makeKid({ ink: true, scale: 1.16, seed: 24 }),
  makeKid({ ink: true, scale: .92, bun: true, seed: 25 }),
];
const SHADOWBOY = makeKid({ ...BOY_SP, ink: true, seed: 26 });       // the boy as he really is (flashback and the reunion)

// ---------------------------------------------------------------- motion helpers
const walkP = (ph, amp = .55, run = 0) => {
  const s = Math.sin(ph), c = Math.cos(ph);
  return { a: [[-s * amp * .9, .14, .3 + run * .9], [s * amp * .9, .14, .3 + run * .9]], l: [[s * amp, Math.max(0, -c) * amp * 1.3 + .05], [-s * amp, Math.max(0, c) * amp * 1.3 + .05]],
    lean: .04 + run * .16, bob: Math.abs(c) * .035 * (1 + run) };
};
const SIT = { l: [[1.15, .75], [1.15, .75]], a: [[.35, .12, .5], [.35, .12, .5]] };
const sitY = (surf) => surf + .07 - HIP;
function placeOnPath(P, pts, u, t, run = 0, extra = {}) {   // walk/run along a polyline, facing the motion
  const n = pts.length - 1, f = clamp(u) * n, i = Math.min(n - 1, Math.floor(f)), w = f - i;
  const x = lerp(pts[i][0], pts[i + 1][0], w), z = lerp(pts[i][1], pts[i + 1][1], w);
  const ry = face(pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1]);
  const wk = walkP(t * (run ? 15 : 9) + P.seed, run ? .85 : .55, run);
  applyPose(P, pose({ x, y: wk.bob, z, ry, lean: wk.lean, a: wk.a, l: wk.l, ...extra }));
  return { x, z, ry };
}

// ---------------------------------------------------------------- looks (sky, light, fog, grade per shot)
const LOOKS = {
  dusk: { top: 0x2a2a6a, mid: 0xf5966a, bot: 0x3a2a40, glowC: 0xffc070, glow: 1.5, stars: 0, hz: .35, fog: 0xc07a6a, fn: 30, ff: 140, hs: 0xa898e0, hg: 0x4a3240, hi: .6, sunC: 0xffb070, si: 4.2, lamps: .25, win: .5, moon: 0, warm: .25, cool: 0 },
  day: { top: 0x4f93dc, mid: 0xcfe7f7, bot: 0x8aa07a, glowC: 0xfff4d8, glow: .6, stars: 0, hz: .5, fog: 0xc6ddef, fn: 40, ff: 200, hs: 0xd8ecff, hg: 0x6b7a4a, hi: .7, sunC: 0xfff1d6, si: 4.4, lamps: 0, win: 0, moon: 0, warm: .08, cool: 0 },
  night: { top: 0x070c2a, mid: 0x2a3a7a, bot: 0x0b0e1c, glowC: 0x9fb0ff, glow: .7, stars: 1.2, hz: .55, fog: 0x1a2148, fn: 18, ff: 80, hs: 0x7080d0, hg: 0x1c1c34, hi: .95, sunC: 0xa8bcff, si: 1.1, lamps: 1, win: 1, moon: 1, warm: 0, cool: .12 },
};
LOOKS.flash = { ...LOOKS.day, si: 3.0, glow: .4 };

// ---------------------------------------------------------------- shots
// cam: [pos0, look0, pos1, look1, fov0, fov1]; eased across the shot. moon: [yaw, pitch] in degrees from the view axis.
// orb: [[tx,ty,tz], d, yaw, pitch] at the start and the end (yaw 0 = camera on the road side looking north, 90 = from +x);
// cam: [pos0, look0, pos1, look1]; fov: [f0, f1]. moon: [yaw, pitch] in degrees off the view axis, or null.
const CAMS = {
  hookW: { look: "dusk", orb: [[[.6, .85, .25], 8.2, -88, 11], [[.55, .82, .25], 7.4, -86, 10]], fov: [34, 33], sun: [1, .22, .1] },
  hookC: { look: "dusk", orb: [[[-.75, .3, .62], 4.6, -100, 31], [[-.75, .3, .62], 4.25, -102, 32]], fov: [32, 31], sun: [1, .22, .1] },
  sun: { look: "day", orb: [[[-8.75, .42, 4.6], 5.4, -14, 17], [[-8.75, .42, 4.6], 5.0, -12, 17]], fov: [34, 34], sun: [1, .72, -.3] },
  street: { look: "night", orb: [[[4.05, 1.7, 4.4], 5.5, 28, 4], [[4.05, 1.7, 4.4], 5.15, 26, 4]], fov: [40, 40], moon: [-8, 16] },
  flash: { look: "night", orb: [[[1.45, 1.05, 6.6], 4.4, -28, 4], [[1.45, 1.05, 6.6], 4.05, -26, 4]], fov: [36, 36], moon: null },
  nothing: { look: "night", orb: [[[4.1, 1.08, 4.4], 3.1, 8, -9], [[4.1, 1.1, 4.4], 2.8, 6, -9]], fov: [30, 30], moon: null },
  nightW: { look: "night", orb: [[[1.5, 4.2, 8], 19, -22, 9], [[1.2, 3.8, 8], 15.5, -18, 7]], fov: [40, 40], moon: [5, 11] },
  getup: { look: "night", orb: [[[4.55, .3, 2.0], 8.4, -40, 27], [[4.5, .5, 2.0], 6.2, -36, 16]], fov: [38, 38], moon: null },
  play: { look: "night", orb: [[[4.5, .45, 2.2], 6.8, 55, 24], [[4.5, .45, 2.2], 6.6, 70, 24]], fov: [40, 40], moon: null },
  roofs: { look: "night", orb: [[[.2, 5.9, 10], 12.5, -6, -15], [[.2, 6.0, 10], 11.6, -3, -16]], fov: [40, 40], moon: [3, 9] },
  see: { look: "night", cam: [[2.6, 1.45, 6.3], [4.55, .62, 1.3], [2.68, 1.42, 6.0], [4.55, .62, 1.3]], fov: [38, 36], moon: null },
  wave: { look: "night", cam: [[3.3, 1.08, 3.55], [3.92, .6, 1.85], [3.38, 1.02, 3.3], [3.92, .6, 1.85]], fov: [34, 34], moon: null },
  smile: { look: "night", orb: [[[3.0, 1.12, 4.7], 3.1, 22, -3], [[3.0, 1.14, 4.7], 2.8, 20, -3]], fov: [30, 30], moon: null },
  years: { look: "night", orb: [[[4.5, .4, 2.1], 9.0, -112, 37], [[4.5, .4, 2.1], 9.0, -80, 37]], fov: [40, 40], moon: null },
  ask: { look: "night", orb: [[[.6, 5.75, 10], 6.0, -12, -8], [[.6, 5.95, 10], 3.4, -8, -2]], fov: [38, 33], moon: [-4, 10] },
  quiet: { look: "night", orb: [[[.5, 5.8, 10], 4.4, -10, 0], [[.6, 5.85, 10], 3.9, -8, 2]], fov: [36, 36], moon: [-8, 6] },
  point: { look: "night", orb: [[[1.0, 5.2, 9.4], 4.9, 4, 34], [[.75, 4.95, 9.25], 5.6, 6, 52]], fov: [38, 40], moon: null },
  rule: { look: "night", orb: [[[.62, 5.85, 10], 3.1, -14, 2], [[.62, 5.88, 10], 2.8, -14, 2]], fov: [32, 32], moon: null },
  twist: { look: "night", orb: [[[.62, 5.95, 10], 2.9, -14, 2], [[.45, 5.75, 10], 7.0, -10, -6]], fov: [32, 40], moon: [-3, 9] },
  moved: { look: "flash", cam: [[7.6, 1.35, 3.3], [-6, .85, 1.9], [7.3, 1.32, 3.25], [-7, .85, 1.9]], fov: [38, 38], sun: [.6, 1.1, .5] },
  truck: { look: "night", cam: [[9.8, 1.1, 4.4], [2.5, 1.2, 1.9], [9.6, 1.1, 4.35], [3.2, 1.2, 1.9]], fov: [40, 38], moon: [10, 12] },
  out: { look: "night", cam: [[7.6, 1.4, 7.0], [5.4, .85, 3.4], [7.4, 1.35, 6.8], [5.5, .82, 3.6]], fov: [38, 36], moon: null },
  noshadow: { look: "night", cam: [[8.4, 2.6, .5], [5.95, .42, 4.95], [8.2, 2.45, .8], [5.95, .42, 4.95]], fov: [36, 34], moon: null },
  reunion: { look: "night", cam: [[8.3, 4.1, 1.0], [5.95, .35, 5.15], [8.1, 3.8, 1.35], [5.95, .4, 5.15]], fov: [38, 38], moon: null },
  outro: { look: "night", cam: [[4.25, 4.5, 2.55], [6.3, .1, 5.3], [4.15, 4.6, 2.65], [6.3, .15, 5.3]], fov: [36, 36], moon: null },
  end: { look: "night", cam: [[4.15, 4.6, 2.65], [6.3, .15, 5.3], [4.2, 8.6, -3.4], [2.4, 7.0, 14]], fov: [38, 44], moon: [4, 4] },
};

// where each shadow person plays at night (around the hero lamp's pool on the road)
const POOL = new THREE.Vector3(4.5, 0, 2.3);
const LAY = [[3.6, 1.6], [5.4, 1.4], [3.2, 2.9], [5.9, 2.8], [4.6, 1.0]];      // flat on the road around the pool
const SEE = [[3.9, 1.87], [4.87, 1.6], [4.63, .97], [5.47, .65], [4.42, -.08]];      // where they stand when they see him
const ROOF_Y = BOYHOUSE.ridge - .05, ROOF_Z = 10;
const SEATS = [[1.45, 0], [-.4, 3], [-1.3, 2], [2.35, 1], [-2.2, 4]];           // [x, shadow index] on the ridge; the boy sits at x .6
const BOYX = .6;
const shadowDir = (lx, lz, x, z) => { const dx = x - lx, dz = z - lz, l = Math.hypot(dx, dz) || 1; return [dx / l, dz / l]; };

function lyingShadow(P, x, z, lx, lz, k = 1.35) {   // a flat shadow cast by a light at (lx, lz): head pointing away
  const [dx, dz] = shadowDir(lx, lz, x, z);
  applyPose(P, pose({ x, z, ry: Math.atan2(-dx, -dz) }), 1, k);
}

// ---------------------------------------------------------------- render at time t
const CAMP = new THREE.Vector3(), CAML = new THREE.Vector3();
let SHOT = SHOTS[0];
const orbPos = ([tg, d, yaw, pitch], P, L) => {
  const y = THREE.MathUtils.degToRad(yaw), p = THREE.MathUtils.degToRad(pitch);
  L.set(...tg); P.set(tg[0] + d * Math.cos(p) * Math.sin(y), tg[1] + d * Math.sin(p), tg[2] - d * Math.cos(p) * Math.cos(y));
};
const CP0 = new THREE.Vector3(), CL0 = new THREE.Vector3(), CP1 = new THREE.Vector3(), CL1 = new THREE.Vector3();
function camAt(t) {
  const c = CAMS[SHOT.k], u = eio(ramp(t, SHOT.a, SHOT.b));
  if (c.orb) {        // interpolate the orbit parameters, not the positions, so the move arcs around the subject
    const [a, b] = c.orb, m = [[0, 1, 2].map((i) => lerp(a[0][i], b[0][i], u)), lerp(a[1], b[1], u), lerp(a[2], b[2], u), lerp(a[3], b[3], u)];
    orbPos(m, CAMP, CAML);
  } else {
    const [p0, l0, p1, l1] = c.cam;
    CAMP.set(lerp(p0[0], p1[0], u), lerp(p0[1], p1[1], u), lerp(p0[2], p1[2], u));
    CAML.set(lerp(l0[0], l1[0], u), lerp(l0[1], l1[1], u), lerp(l0[2], l1[2], u));
  }
  return lerp(c.fov[0], c.fov[1], u);
}

function setLook(name) {
  const Lk = LOOKS[name];
  skyU.uTop.value.set(Lk.top); skyU.uMid.value.set(Lk.mid); skyU.uBot.value.set(Lk.bot); skyU.uGlowC.value.set(Lk.glowC);
  skyU.uGlow.value = Lk.glow; skyU.uStars.value = Lk.stars; skyU.uHz.value = Lk.hz;
  scene.fog.color.set(Lk.fog); scene.fog.near = Lk.fn; scene.fog.far = Lk.ff;
  hemi.color.set(Lk.hs); hemi.groundColor.set(Lk.hg); hemi.intensity = Lk.hi;
  sun.color.set(Lk.sunC); sun.intensity = Lk.si;
  const lit = Lk.lamps;
  lampHeadM.color.set(0xffd08a).multiplyScalar(lit > .5 ? 2.4 : lit > 0 ? 1.1 : .5);
  coneM.uniforms.uI.value = lit > .5 ? .085 : 0;
  for (const w of WIN) w.m.material = name === "night" ? winOn : name === "dusk" ? (hash(w.k * 3.1) < .45 ? winOn : winOff) : winDay;
  moonG.visible = !!Lk.moon;
  return Lk;
}

const RIG = [BOY, REAL, ...KIDS, ...SHD, SHADOWBOY];
function renderAt(t) {
  NOW = t;
  let si = 0; while (si + 1 < SHOTS.length && t >= SHOTS[si + 1].a) si++;
  SHOT = SHOTS[si];
  const k = SHOT.k, cs = CAMS[k], u = ramp(t, SHOT.a, SHOT.b);
  const Lk = setLook(cs.look);
  for (const P of RIG) show(P, false);
  INKU.uInkY.value = -99;
  ball.visible = false; TRUCK.visible = false; L0.cone.visible = true; RINGS.forEach((r) => (r.g.visible = false));
  for (let i = 0; i < PN; i++) partM.setMatrixAt(i, ZERO);
  snowM.opacity = 0; doorG.rotation.y = 0;
  lamp.intensity = 0; headL.intensity = 0; fill.intensity = 0; rim.intensity = 0; poolL.forEach((l) => (l.intensity = 0));
  let lampAt = L0;                 // the hero light this shot (a streetlamp), or the flashlight
  const night = cs.look === "night";
  if (night) {
    lamp.color.set(0xffb357); lamp.angle = .95; lamp.penumbra = .55; lamp.distance = 16; lamp.decay = 1.1; lamp.intensity = 48;
    lamp.position.copy(L0.head); lamp.target.position.set(L0.x, 0, 3.0);
    [LAMPS[1], LAMPS[3], LAMPS[5]].forEach((L, i) => { poolL[i].position.copy(L.head).add(V.set(0, -.3, 0)); poolL[i].intensity = 12; });
  }
  let dirSun = cs.sun || (night ? [.25, 1.0, .85] : [.5, .3, -1]);
  let flatBoy = null;
  const fx = { flash: 0, dark: 0, sepia: 0, warm: Lk.warm, cool: Lk.cool, vig: .34, grain: .03, sat: 1.04, con: .05 };
  const ringAt = (i, x, y, z, r = .42, a = 0, label = true) => { const R = RINGS[i]; R.g.visible = a > .01; R.g.position.set(x, y, z); R.g.scale.setScalar(r * (1.25 - .25 * a)); R.g.rotation.set(0, t * .25, 0); ringM.opacity = a; R.lab.visible = label; R.lab.material.opacity = a; R.lab.scale.setScalar(1 / (r * (1.25 - .25 * a)) * .75); };
  const faceLabels = () => RINGS.forEach((R) => { if (!R.g.visible) return; R.g.updateMatrixWorld(true); R.g.getWorldQuaternion(Q).invert(); R.lab.quaternion.copy(Q).multiply(camera.quaternion); });

  // ---------------- camera
  const fov = camAt(t);
  camera.position.copy(CAMP);
  camera.position.x += Math.sin(t * .41) * .008; camera.position.y += Math.sin(t * .33 + 1) * .006;
  camera.fov = fov; camera.updateProjectionMatrix(); camera.lookAt(CAML); camera.updateMatrixWorld();

  // ---------------- per shot: the cast, props and light
  if (k === "hookW" || k === "hookC") {
    const spots = [[-.35, .62], [.55, -.65], [.95, .05], [1.6, -.35]];
    [BOY, ...KIDS].forEach((P, i) => {
      show(P, true);
      const [x, z] = spots[i];
      const look = face(x, z, CAMP.x, CAMP.z);
      const p = pose({ x, z, ry: look, hy: i === 3 ? .25 : 0, a: [[.05, .16, .25 + .1 * Math.sin(t * 2 + i)], [.05, .16, .25]] });
      if (P === BOY) {
        const down = k === "hookC" ? ss(t, ps(0, 1) - .1, ps(0, 1) + .4) : 0;
        p.hp = .5 * down; p.hy = .15 * down;
        applyPose(P, p); setFace(P, { mouth: down > .5 ? "sad" : "smile", eyes: down > .5 ? "half" : "open" });
      } else { applyPose(P, p); setFace(P, { mouth: i === 2 ? "grin" : "smile" }); }
    });
    if (k === "hookC") ringAt(0, -1.15, .02, .62, .4, ss(t, ps(0, 1) + .05, ps(0, 1) + .45));
    fill.intensity = 1.6; fill.position.copy(CAMP).lerp(V.set(.4, 1.2, .3), .55);
    rim.intensity = 0;
  } else if (k === "sun") {
    show(BOY, true);
    applyPose(BOY, pose({ x: -9, z: 4.65, ry: face(-9, 4.65, CAMP.x, CAMP.z) + .25, hp: .3, hy: -.35, a: [[.1, .2, .3], [.1, .2, .3]] }));
    setFace(BOY, { mouth: "flat", eyes: "open" });
    fill.intensity = .6; fill.position.copy(CAMP).add(V.set(.5, .5, 0));
  } else if (k === "street") {
    show(BOY, true);
    applyPose(BOY, pose({ x: 4.05, z: 4.4, ry: face(4.05, 4.4, 6.5, 1.4) * .5, hp: -.55 * ss(t, SHOT.a, SHOT.a + .5), a: [[.08, .18, .3], [.08, .18, .3]] }));
    setFace(BOY, { mouth: "o", eyes: "open" });
    fill.intensity = 1.2; fill.position.set(5.5, 1.6, 2.6);
  } else if (k === "flash") {
    show(BOY, true);
    applyPose(BOY, pose({ x: 1.45, z: 6.35, ry: face(1.45, 6.35, 2.8, 3.2), a: [[.9, .2, 1.6], [.05, .18, .3]], hp: -.05 }));     // shielding his eyes
    setFace(BOY, { mouth: "flat", eyes: "half" });
    lamp.color.set(0xfff4e0); lamp.angle = .26; lamp.penumbra = .5; lamp.distance = 12; lamp.decay = 1.0; lamp.intensity = 13;
    lamp.position.set(2.9, 1.15, 3.1); lamp.target.position.set(1.35, 1.05, 7.0); lampAt = null;
    fill.intensity = .6; fill.position.set(.5, 1.5, 4.5);
  } else if (k === "nothing") {
    show(BOY, true);
    applyPose(BOY, pose({ x: 4.1, z: 4.4, ry: face(4.1, 4.4, 4.25, 3.0), hp: .5, a: [[.05, .1, .15], [.05, .1, .15]], lean: .05 }));
    setFace(BOY, { mouth: "sad", eyes: "half" });
    fill.intensity = 1.0; fill.position.set(4.5, 1.6, 3.2);
  } else if (k === "nightW") {
    show(BOY, true);
    applyPose(BOY, pose({ x: .55, y: sitY(.28), z: 6.62, ry: Math.PI * 1.0, ...SIT, hp: -.1, abs: true }));
    setFace(BOY, { mouth: "smile", eyes: "open" });
    for (const w of WIN) { const off = ps(2) + .3 + hash(w.k * 7.7) * 1.7; if (t > off && !(w.x === 0 && w.row === 1)) w.m.material = winOff; }
    // flat shadows sliding across the road toward the lamp pool
    SHD.forEach((P, i) => { if (t < ps(2) + 1.2) return; show(P, true); const v = ss(t, ps(2) + 1.2 + i * .1, SHOT.b + .3); const [lx, lz] = LAY[i]; const x = lerp(lx - 9 + i * 1.5, lx, v), z = lz; lyingShadow(P, x, z, L0.x, 4.35, 1.6); setFace(P, { open: 0 }); });
  } else if (k === "getup") {
    SHD.forEach((P, i) => {
      show(P, true);
      const [x, z] = LAY[i], [dx, dz] = shadowDir(L0.x, 4.35, x, z);
      const r0 = ps(3, 0) + .05 + [0, .22, .38, .12, .3][i], rise = ss(t, r0, r0 + .65);
      const ry = Math.atan2(-dx, -dz);                            // lying: head away from the lamp; standing: facing the lamp side
      applyPose(P, pose({ x, z, ry: lerp(ry, face(x, z, 1.0, -1.6), ss(t, r0 + .45, r0 + 1.0)), a: [[.1, .3 + .4 * rise, .3], [.1, .3 + .4 * rise, .3]], hp: -.15 * rise }), 1 - rise, 1.6);
      setFace(P, { open: ss(t, r0 + .55, r0 + .8), look: [0, .2] });
    });
  } else if (k === "play") {
    SHD.forEach((P, i) => {
      show(P, true);
      const a = (t - SHOT.a) * 1.9 + i * Math.PI * 2 / 5, r = 1.55 + .25 * Math.sin(i * 2.1);
      const x = POOL.x + Math.sin(a) * r, z = POOL.z + Math.cos(a) * r * .8, ry = a + Math.PI / 2;
      const wk = walkP(t * 14 + i, .9, 1), jump = i === 2 ? Math.max(0, Math.sin((t - SHOT.a) * 6)) * .35 : 0;
      applyPose(P, pose({ x, y: wk.bob + jump, z, ry, lean: wk.lean, a: i === 4 ? [[-.4, 2.4, .2], [-.4, 2.4, .2]] : wk.a, l: wk.l }));
      setFace(P, { eyes: "happy", smile: true });
    });
    ball.visible = true; const bt = (t - SHOT.a) * 1.6;
    ball.position.set(POOL.x + Math.sin(bt * 2) * .7, .15 + Math.abs(Math.sin(bt * 5)) * .9, POOL.z + Math.cos(bt * 1.4) * .5);
  } else if (k === "roofs") {
    const spots = [[-1.35, 0], [-.45, 0], [.5, 0], [1.4, 0], [2.25, 0]];
    SHD.forEach((P, i) => {
      show(P, true);
      const [x] = spots[i], hb = Math.abs(Math.sin(t * 5.2 + i)) * .22, sw = Math.sin(t * 2.6 + i);
      applyPose(P, pose({ x, y: ROOF_Y + hb, z: ROOF_Z, ry: Math.PI + sw * .6, a: [[-.2, 2.3 + .4 * sw, .3], [-.2, 2.3 - .4 * sw, .3]], l: [[.3 * sw, .2], [-.3 * sw, .2]], hr: .2 * sw }));
      setFace(P, { eyes: "happy", smile: true });
    });
    rim.intensity = 0;
  } else if (k === "see" || k === "wave" || k === "smile") {
    show(BOY, k === "smile");
    const bx = 3.0, bz = 4.7;
    const smiling = k === "smile";
    applyPose(BOY, pose({ x: bx, z: bz, ry: k === "smile" ? face(bx, bz, 3.18, 3.62) : face(bx, bz, 4.6, 1.4), hp: .08, a: [[.08, .16, .25], [.08, .16, .25]] }));
    setFace(BOY, { mouth: smiling ? (t > SHOT.a + .25 ? "grin" : "o") : "o", eyes: smiling && t > SHOT.a + .4 ? "happy" : "wide" });
    SHD.forEach((P, i) => {
      show(P, true);
      const [x, z] = SEE[i];
      const turn = k === "see" ? ss(t, ps(4, 0) + .1 + i * .08, ps(4, 0) + .5 + i * .08) : 1;
      const wav = i === 0 && k !== "see" ? 1 : 0;
      const wv = Math.sin((t - ps(4, 1)) * 9);
      applyPose(P, pose({ x, z, ry: lerp(face(x, z, x + 1.5, z - 1), face(x, z, 2.7, 6.0), turn), hy: 0,
        a: wav ? [[.05, .18, .25], [.1, 2.5 + .25 * wv, .5 + .4 * wv]] : [[.05, .18, .25], [.05, .18, .25]] }));
      setFace(P, { open: 1, eyes: wav && t > ps(4, 1) + .4 ? "happy" : "open", look: [0, .1], smile: wav > 0 });
    });
    fill.intensity = k === "smile" ? 1.6 : .9; fill.position.copy(k === "smile" ? V.set(3.4, 1.4, 3.3) : V.set(3.2, 1.6, 3.6));
  } else if (k === "years") {
    const seasons = [[0xd9702a, 0xb84a2a, 0xe8a33a], [0xffffff, 0xeef2ff, 0xffffff], [0xf6b6c8, 0xffd6e2, 0xf0a0b8], [0xfff2a0, 0xd8ff8a, 0xfff6c0]];
    const sIdx = Math.min(3, Math.floor(u * 4)), su = u * 4 - sIdx;
    snowM.opacity = sIdx === 1 ? .55 * ss(su, 0, .35) : sIdx === 2 ? .55 * (1 - ss(su, 0, .3)) : 0;
    [BOY, ...SHD].forEach((P, i) => {
      show(P, true);
      const a = (t - SHOT.a) * 1.6 + i * Math.PI * 2 / 6, r = 1.7;
      const x = POOL.x + Math.sin(a) * r, z = POOL.z + Math.cos(a) * r * .85;
      const wk = walkP(t * 13 + i, .85, 1);
      applyPose(P, pose({ x, y: wk.bob, z, ry: a + Math.PI / 2, lean: wk.lean, a: wk.a, l: wk.l }));
      if (P === BOY) setFace(BOY, { mouth: "grin", eyes: "happy" }); else setFace(P, { eyes: "happy", smile: true });
    });
    for (let i = 0; i < PN; i++) {
      const cols = seasons[sIdx];
      const bx = POOL.x + (hash(i) - .5) * 14, bz = POOL.z + (hash(i * 3) - .5) * 10;
      let y, x = bx, z = bz, s = 1;
      if (sIdx === 3) { y = .4 + hash(i * 7) * 1.6 + Math.sin(t * 2 + i) * .2; x += Math.sin(t * .8 + i) * .3; s = .35; }
      else { const sp = sIdx === 1 ? .7 : 1.1; y = 3.6 - ((t * sp + hash(i * 5) * 3.6) % 3.6); x += Math.sin(t * 1.7 + i) * .4; s = sIdx === 1 ? .45 : .7; }
      Q.setFromEuler(new THREE.Euler(t * 3 + i, t * 2 + i * 2, 0)); M4.compose(PP.set(x, y, z), Q, SC.setScalar(s)); partM.setMatrixAt(i, M4);
      partM.setColorAt(i, tmpC.set(cols[i % 3]).multiplyScalar(sIdx === 3 ? 2.5 : 1));
    }
    partM.instanceColor.needsUpdate = true;
  } else if (k === "ask" || k === "quiet" || k === "point" || k === "rule" || k === "twist") {
    show(BOY, true);
    const askTurn = k === "ask" ? ss(t, ps(6, 1) - .2, ps(6, 1) + .3) : k === "quiet" ? 1 : k === "point" ? 1 - ss(t, ps(7, 1), ps(7, 1) + .5) : 0;
    const handsUp = k === "rule" ? ss(t, SHOT.a, SHOT.a + .5) : k === "twist" ? 1 - ss(t, ps(9, 1) - .3, ps(9, 1) + .3) : 0;
    const lookDown = k === "point" ? ss(t, ps(7, 1) + .2, ps(7, 1) + .8) : k === "rule" ? .55 : k === "twist" ? .45 * (1 - ss(t, ps(9, 1) - .2, ps(9, 1) + .3)) : 0;
    applyPose(BOY, pose({ x: BOYX, y: sitY(ROOF_Y), z: ROOF_Z, ry: Math.PI, ...SIT, hy: .55 * askTurn, hp: .45 * lookDown - .12 * (1 - lookDown) * (k === "twist" ? 1 : 0),
      a: handsUp > 0 ? [[lerp(.35, 1.15, handsUp), .12, lerp(.5, 1.25, handsUp)], [lerp(.35, 1.15, handsUp), .12, lerp(.5, 1.25, handsUp)]] : SIT.a }));
    let bf = { mouth: k === "ask" && t > ps(6, 1) ? "o" : k === "quiet" || k === "point" ? "flat" : k === "rule" ? "o" : "flat", eyes: k === "rule" ? "wide" : "open" };
    if (k === "twist") {
      const by = sitY(ROOF_Y) * 1 + 0;                       // world y of his feet is below the seat; ink climbs his whole body
      const inkY = lerp(ROOF_Y - .55, ROOF_Y + 1.25, ss(t, ps(9, 0) + .1, pe(9, 0) + .1));
      INKU.uInkY.value = t < ps(9, 1) - .05 ? inkY : 99;
      bf = { mouth: "flat", eyes: "open", shadow: t >= ps(9, 1) - .05 };
      if (bf.shadow) setFace(BOY, { ...bf, open: ss(t, ps(9, 1) - .05, ps(9, 1) + .25), look: [0, .1] }); else setFace(BOY, bf);
      void by;
    } else setFace(BOY, bf);
    SHD.forEach((P, i) => {
      const seat = SEATS.find((s) => s[1] === i); if (!seat) return;
      show(P, true);
      const x = seat[0];
      const toBoy = face(x, ROOF_Z, BOYX, ROOF_Z + .01);
      const lookAt = k === "ask" ? ss(t, ps(6, 1), ps(6, 1) + .4) : k === "quiet" || k === "point" ? 1 : k === "twist" ? 1 : .6;
      const point = i === 0 && (k === "point" ? ss(t, ps(7, 1) + .05, ps(7, 1) + .45) : 0);
      const sway = Math.sin(t * 1.4 + i) * .04 * (k === "quiet" || k === "point" ? 0 : 1);
      const side = toBoy > 0 ? -1 : 1;                              // facing the street, the boy's side is flipped
      applyPose(P, pose({ x, y: sitY(ROOF_Y), z: ROOF_Z, ry: Math.PI, ...SIT, hy: side * .7 * lookAt + sway, hp: point * .5,
        a: point ? [[SIT.a[0][0], .12, .5], [lerp(.35, .9, point), .1, lerp(.5, 0, point)]] : SIT.a }));
      const quietB = k === "quiet" ? blinkAt(i * 9 + 2, t * 1.7) : 0;
      setFace(P, { open: 1, eyes: quietB > .5 ? "closed" : "open", look: [side * .5 * lookAt, point ? -.8 : 0] });
    });
    if (k === "point") {                 // moonlight from the side: the chimney's shadow streaks past their feet; theirs are missing
      const slopeY = (z) => HWH + HR * (z - 7) / 3 + .24;
      ringAt(0, BOYX - .62, slopeY(9.35), 9.35, .32, ss(t, ps(7, 1) + .7, ps(7, 1) + 1.1), true);
      ringAt(1, 1.45 - .55, slopeY(9.45), 9.45, .26, ss(t, ps(7, 1) + .85, ps(7, 1) + 1.25), false);
      RINGS.forEach((R) => R.g.rotation.set(-.54, 0, 0));
    }
    dirSun = k === "point" ? [1, .62, -.12] : [.15, 1.0, .75];
    if (k === "point") sun.intensity = 2.6;
    fill.intensity = k === "ask" ? 1.0 : 1.5; fill.position.copy(V.set(.9, 6.3, 8.4));
    rim.intensity = 2; rim.position.set(.6, 6.6, 11.2);
    if (k === "twist") fx.flash = .55 * pulse(t, ps(9, 1) - .03, .07) * (t >= ps(9, 1) - .05 ? 1 : .25);
  } else if (k === "moved") {
    TRUCK.visible = true;
    const v = ss(t, SHOT.a - .6, SHOT.b + .4);
    TRUCK.position.set(lerp(1.0, -13, v), 0, 1.8); TRUCK.rotation.y = Math.PI;      // driving away (toward -x)
    WHEELS.forEach((w) => (w.rotation.y = -v * 30));
    show(SHADOWBOY, true);
    const wv = Math.sin((t - SHOT.a) * 6);
    applyPose(SHADOWBOY, pose({ x: 3.2, z: 2.6, ry: face(3.2, 2.6, -6, 1.8), a: [[.05, .16, .25], [.15, 2.4 + .3 * wv, .5 + .3 * wv]] }));
    setFace(SHADOWBOY, { open: 1, look: [.3, 0] });
    fx.sepia = .75; fx.grain = .085; fx.vig = .55; fx.sat = .8; fx.warm = .2;
  } else if (k === "truck" || k === "out" || k === "noshadow" || k === "reunion" || k === "outro" || k === "end") {
    TRUCK.visible = k !== "outro" && k !== "end"; TRUCK.rotation.y = 0;          // the movers drive off after the reunion
    const arrive = k === "truck" ? eio(ramp(t, SHOT.a - 1.2, ps(11, 0) + 1.6)) : 1;
    const tx = lerp(-12, 3.4, arrive);
    TRUCK.position.set(tx, 0, 1.75); WHEELS.forEach((w) => (w.rotation.y = -tx * 2.4));
    headL.intensity = 30; headL.position.set(tx + 3.0, .85, 1.75); headL.target.position.set(tx + 12, 0, 1.75);
    const doorOpen = k === "truck" ? 0 : k === "out" ? ss(t, SHOT.a + .05, SHOT.a + .5) : 1;
    doorG.rotation.y = 1.15 * doorOpen;
    // the real boy steps out of the cab onto the sidewalk, into the lamp's light; no shadow under him
    const B = [5.6, 4.8];
    if (k !== "truck") {
      show(REAL, true);
      if (k === "out") {
        const st = ss(t, SHOT.a + .25, SHOT.b - .15);
        const x = lerp(5.45, B[0], st), z = lerp(3.0, B[1], st), y = lerp(.45, 0, ss(t, SHOT.a + .25, SHOT.a + .6));
        const wk = walkP(t * 9, .45 * (st > 0 && st < 1 ? 1 : 0));
        applyPose(REAL, pose({ x, y: y + wk.bob, z, ry: lerp(face(5.45, 3.0, 5.6, 4.8), face(B[0], B[1], 7.4, 6.7), ss(t, SHOT.b - .5, SHOT.b)), a: wk.a, l: wk.l }));
        setFace(REAL, { mouth: "flat", eyes: "open" });
      } else if (k === "noshadow") {
        applyPose(REAL, pose({ x: B[0], z: B[1], ry: face(B[0], B[1], 6.5, 6.6), hp: .5 * ss(t, SHOT.a + .3, SHOT.a + .8), hy: .2 }));
        setFace(REAL, { mouth: "o", eyes: "open" });
        const [dx, dz] = shadowDir(L0.x, 4.35, B[0], B[1]);
        ringAt(0, B[0] + dx * .8, .17, B[1] + dz * .8, .36, ss(t, ps(11, 2) + .05, ps(11, 2) + .45));
      } else if (k === "reunion") {
        const [dx, dz] = shadowDir(L0.x, 4.35, B[0], B[1]);
        const run = ss(t, SHOT.a, SHOT.a + 1.0), meet = SHOT.a + 1.05, lie0 = SHOT.a + 2.05, lie1 = lie0 + 1.0;
        const turnR = ss(t, SHOT.a + .2, SHOT.a + .8);
        const hello = bump(t, meet, lie0 + .3, .25);
        const waveR = t > lie1 + .1 ? Math.sin((t - lie1) * 9) : 0;
        applyPose(REAL, pose({ x: B[0], z: B[1], ry: lerp(face(B[0], B[1], 9.0, 4.9), face(B[0], B[1], 7.3, .9), ss(t, lie1 - .3, lie1 + .2)), hy: .2 * hello,
          a: t > lie1 + .1 ? [[.05, .16, .25], [.1, 2.45 + .25 * waveR, .5 + .35 * waveR]] : [[.05, .16, .25], [.05, .16, .25]] }));
        setFace(REAL, { mouth: hello > .3 || t > lie1 ? "grin" : "o", eyes: t > lie1 ? "happy" : "open" });
        show(SHADOWBOY, true);
        if (t < lie0) {
          const from = [9.6, 4.9], to = [B[0] + dx * .55, B[1] + dz * .55];
          if (run < 1) placeOnPath(SHADOWBOY, [from, to], run, t, 1);
          else { const ry = face(to[0], to[1], B[0], B[1]); applyPose(SHADOWBOY, pose({ x: to[0], z: to[1], ry, a: [[.1, .25 + .5 * hello, .3], [.1, .25 + .5 * hello, .3]] })); }
          setFace(SHADOWBOY, { open: 1, eyes: hello > .5 ? "happy" : "open", smile: hello > .5 });
        } else {
          // he steps back against the boy's heels and lies down away from the lamp: the boy's shadow again
          const v = ss(t, lie0, lie1);
          const sx = lerp(B[0] + dx * .55, B[0] + dx * .12, ss(t, lie0, lie0 + .35)), sz = lerp(B[1] + dz * .55, B[1] + dz * .12, ss(t, lie0, lie0 + .35));
          const wv2 = t > lie1 + .35 ? Math.sin((t - lie1 - .35) * 9) : 0;
          applyPose(SHADOWBOY, pose({ x: sx, z: sz, ry: Math.atan2(-dx, -dz), a: t > lie1 + .35 ? [[.05, .16, .25], [.1, 2.45 + .25 * wv2, .5 + .35 * wv2]] : [[.05, .16, .25], [.05, .16, .25]] }), v, 1.5);
          setFace(SHADOWBOY, { open: 1 - ss(t, lie0 + .3, lie0 + .7) });
        }
      } else if (k === "outro" || k === "end") {
        const [dx0, dz0] = shadowDir(L0.x, 4.35, B[0], B[1]);
        const wv = ss(t, S.outro.a, S.outro.a + 1.6);
        const x = B[0], z = B[1]; void wv;
        applyPose(REAL, pose({ x, z, ry: face(B[0], B[1], 3.0, 7.2), hy: -.35, hp: -.1 }));
        setFace(REAL, { mouth: "smile", eyes: "open" });
        show(SHADOWBOY, true);
        const [dx, dz] = shadowDir(L0.x, 4.35, x, z);
        const sit = ss(t, ps(12, 0) + .5, ps(12, 0) + 1.3);                   // the shadow sits up and looks at us
        applyPose(SHADOWBOY, pose({ x: x + dx * .12, z: z + dz * .12, ry: Math.atan2(-dx, -dz), hp: -.3 * sit }), 1 - .42 * sit, 1.5);
        setFace(SHADOWBOY, { open: ss(t, ps(12, 0) + 1.0, ps(12, 0) + 1.3), look: [0, .6], wink: bump(t, ps(12, 1) + .15, ps(12, 1) + .75, .12) });
        void dx0; void dz0;
      }
    }
    fx.vig = .4;
    L0.cone.visible = k !== "outro" && k !== "end";
    fill.intensity = k === "noshadow" ? .3 : .8; fill.position.copy(CAMP).add(V.set(0, .5, 0));
    if (k === "noshadow") lamp.intensity = 34;
  }

  partM.instanceMatrix.needsUpdate = true;
  faceLabels();
  sky.position.copy(camera.position);
  // the moon: placed relative to the view so every shot frames it where it should be
  if (moonG.visible) {
    const m = cs.moon;
    if (m === null) moonG.visible = false;
    else {
      const [yaw, pitch] = m || [0, 18];
      V.subVectors(CAML, CAMP).normalize();
      const e = new THREE.Euler(THREE.MathUtils.degToRad(pitch), THREE.MathUtils.degToRad(-yaw), 0, "YXZ");
      const dir = V2.set(0, 0, -1).applyEuler(e).applyQuaternion(camera.quaternion);
      moonG.position.copy(camera.position).addScaledVector(dir, 300); moonG.lookAt(camera.position); moonG.scale.setScalar(15);
    }
  }
  // sun / moon light: shadows framed on the action
  V.set(...dirSun).normalize();
  sun.target.position.copy(CAML); sun.position.copy(CAML).addScaledVector(V, 30);
  skyU.uGlowD.value.copy(V);
  if (cs.look === "dusk") skyU.uGlowD.value.set(V.x, .08, V.z);
  const ext = clamp(CAMP.distanceTo(CAML) * 1.2, 6, 22);
  Object.assign(sun.shadow.camera, { left: -ext, right: ext, top: ext, bottom: -ext, near: 1, far: 80 });
  sun.shadow.camera.updateProjectionMatrix();

  // ---------------- grade
  let fl = 0; for (const s of SHOTS) if (s.a > 0) fl += .14 * Math.exp(-(((t - s.a) / .05) ** 2)) * (t >= s.a ? 1 : 0);
  grade.uniforms.uFlash.value = clamp(fl + fx.flash, 0, .8);
  grade.uniforms.uSat.value = fx.sat; grade.uniforms.uCool.value = fx.cool; grade.uniforms.uWarm.value = fx.warm;
  grade.uniforms.uSepia.value = fx.sepia; grade.uniforms.uGrain.value = fx.grain; grade.uniforms.uCon.value = fx.con;
  grade.uniforms.uVig.value = fx.vig; grade.uniforms.uCA.value = .0007; grade.uniforms.uTime.value = t;
  grade.uniforms.uDark.value = clamp(ss(t, DUR - .35, DUR) * .9 + (1 - ss(t, 0, .12)) * 0, 0, 1);
  const fd = camera.position.distanceTo(CAML);
  cocPass.uniforms.uF.value = fd;
  cocPass.uniforms.uAp.value = clamp(1.1 / fd, .06, .5);
  dofPass.uniforms.uMaxR.value = 18;
  bloom.strength = night ? .5 : .28;

  renderer.setRenderTarget(sceneRT); renderer.render(scene, camera); renderer.setRenderTarget(null);
  composer.render();
}

// ---------------------------------------------------------------- textures (after the fonts), then the first frame
function buildTextures() {
  const T = {};
  T.sign = pix(512, 110, (g, w, h) => { g.fillStyle = "#1f6a44"; g.fillRect(0, 0, w, h); g.strokeStyle = "#f4f1e6"; g.lineWidth = 6; g.strokeRect(8, 8, w - 16, h - 16); g.fillStyle = "#f4f1e6"; g.font = FONT(800, 64); g.textAlign = "center"; g.textBaseline = "middle"; g.fillText("MAPLE ST", w / 2, h / 2 + 3); });
  T.truckSide = pix(680, 180, (g, w, h) => { g.clearRect(0, 0, w, h); g.fillStyle = "#2f5f8a"; g.font = FONT(800, 92); g.textBaseline = "middle"; g.fillText("MOVING", 18, h / 2 + 4); g.fillStyle = "#e0803a"; g.beginPath(); g.arc(w - 70, h / 2, 46, 0, Math.PI * 2); g.fill(); });
  T.noShadow = pix(400, 100, (g, w, h) => { g.fillStyle = "rgba(11,14,28,.78)"; g.beginPath(); g.roundRect(4, 14, w - 8, h - 28, 30); g.fill(); g.fillStyle = "#ffb547"; g.font = MONO(40); g.textAlign = "center"; g.textBaseline = "middle"; g.fillText("NO SHADOW", w / 2, h / 2 + 2); });
  for (const [m, key] of LATE) { if (T[key]) { m.map = T[key]; m.needsUpdate = true; } }
}

const ready = (async () => {
  try { await Promise.all([document.fonts.load("800 40px Manrope"), document.fonts.load("700 30px JBMono")]); } catch (e) { /* fall back */ }
  buildTextures();
  scene.traverse((o) => { if (o.isMesh || o.isInstancedMesh) o.frustumCulled = false; });
  renderAt(window.__hfThreeTime || 0);
  await renderer.compileAsync(scene, camera);
})();
window.__hf = window.__hf || {};
window.__hf.buildReady = window.__hf.buildReady || {};
window.__hf.buildReady["shadow"] = ready;
window.addEventListener("hf-seek", (e) => renderAt(e.detail.time));
window.SHADOW_DEBUG = { renderAt, SHOTS };
