// AFTERDARK FILES long-form: Maple Street stills (16:9). Built from the 3D world of FILE 01 (The Shadow): A storybook low-poly street (Maple Street) at dusk, in daylight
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

const W = 2400, H = 1350;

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
const farLawnM = fm(0x3c5a36);
const asphalt = fm(0x3c3d4a, { roughness: .95 }), walkM = fm(0x8d8a93), curbM = fm(0xa5a2a8), lawnM = fm(0x4f7044), lineM = fm(0xd8c27a);
box(200, .05, 7, asphalt, 0, -.025, 0, WORLD, false);
for (let k = -40; k < 40; k++) box(1.4, .012, .14, lineM, k * 2.6, .006, 0, WORLD, false);
for (const sgn of [1, -1]) {
  box(200, .16, .14, curbM, 0, .08, sgn * 3.57, WORLD, false);
  for (let k = -50; k < 50; k++) box(1.94, .14, 1.96, walkM, k * 2 + 1, .07, sgn * 4.62, WORLD, false);
  box(200, .12, 1.4, lawnM, 0, .06, sgn * 6.3, WORLD, false);
  box(200, .1, 40, farLawnM, 0, .05, sgn * 27, WORLD, false);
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
  const H = { g, x, side, ridge: HWH + HR + .2, wallM, roofM, fz };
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
  g.userData.leaf = leaf; return g;
}
const TREES = [[-6.3, 6.4, 1.1], [3.6, 6.45, 1.0], [12.9, 6.4, 1.15], [-20.8, 6.4, 1.1], [21.2, 6.4, 1.0], [-4.0, -6.4, 1.1], [6.4, -6.4, 1.0], [14.6, -6.3, 1.1], [-15, -6.4, 1.0]];
const TREE_G = TREES.map(([x, z, s], i) => tree(x, z, s, i));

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
  const AD = sp.adult ? { t: 1.5, l: 1.95, a: 1.6, h: .8 } : { t: 1, l: 1, a: 1, h: 1 };
  const hips = new THREE.Group(); hips.position.y = HIP + (AD.l - 1) * .38; root.add(hips);
  const parts = [], basics = [];
  const ink = !!sp.ink, cast = !!sp.cast;
  const M = (c) => sp.mat ? sp.mat : ink ? INK : (sp.patch ? inkPatch(fm(c)) : fm(c));
  const P = (geo, m, parent, x, y, z) => { const o = new THREE.Mesh(geo, m); o.position.set(x, y, z); o.castShadow = cast; o.receiveShadow = !ink; parent.add(o); parts.push(o); return o; };
  const top = M(sp.top), pants = M(sp.pants), skin = M(sp.skin), hair = M(sp.hair), shoe = M(sp.shoe), dark = M(0x1a1520);
  P(new THREE.IcosahedronGeometry(.16, 1), pants, hips, 0, -.01, 0).scale.set(1.15, .55, .95);
  const torso = new THREE.Group(); hips.add(torso);
  P(new THREE.CylinderGeometry(.15, .2, .4 * AD.t, 8), top, torso, 0, .2 * AD.t, 0);
  if (!ink) { P(new THREE.BoxGeometry(.06, .34 * AD.t, .02), M(sp.inner), torso, 0, .2 * AD.t, .178).rotation.x = -.11; }
  P(new THREE.TorusGeometry(.12, .045, 6, 10), top, torso, 0, .4 * AD.t - .01, 0).rotation.x = Math.PI / 2;
  if (sp.hood) { const hd = P(new THREE.TorusGeometry(.14, .06, 6, 10), top, torso, 0, .42, -.08); hd.rotation.x = Math.PI / 2 - .5; }
  const neck = new THREE.Group(); neck.position.y = .4 * AD.t; neck.scale.setScalar(AD.h); torso.add(neck);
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
      const bl = P(new THREE.CircleGeometry(.05, 10), new THREE.MeshStandardMaterial({ color: 0xf29b9b, transparent: true, opacity: .55, depthWrite: false, roughness: .9 }), fc, 0, 0, 0); onSphere(bl, [s * .62, -.3, .73], R, .004); bl.scale.set(1.2, .75, 1); basics.push(bl);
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
  if (sp.cap) { P(new THREE.SphereGeometry(R + .045, 12, 6, 0, Math.PI * 2, 0, .82), M(sp.capC ?? sp.hair), fc, 0, .05, 0); const br = P(new THREE.CylinderGeometry(.2, .2, .025, 12, 1, false, -Math.PI / 2, Math.PI), M(sp.capC ?? sp.hair), fc, 0, .1, .16); br.rotation.x = -.15; }
  // limbs
  const sh = [], el = [], hand = [], hp = [], kn = [];
  for (let k = 0; k < 2; k++) {
    const s = k ? 1 : -1;
    const a = new THREE.Group(); a.position.set(s * .185, .4 * AD.t - .06, 0); torso.add(a); sh.push(a);
    P(new THREE.CylinderGeometry(.062, .056, .2 * AD.a, 6), top, a, 0, -.09 * AD.a, 0);
    const e = new THREE.Group(); e.position.y = -.19 * AD.a; a.add(e); el.push(e);
    P(new THREE.CylinderGeometry(.056, .05, .17 * AD.a, 6), top, e, 0, -.08 * AD.a, 0);
    hand.push(P(new THREE.IcosahedronGeometry(.05, 1), skin, e, 0, -.2 * AD.a, 0));
    const h = new THREE.Group(); h.position.set(s * .085, 0, 0); hips.add(h); hp.push(h);
    P(new THREE.CylinderGeometry(.068, .062, .2 * AD.l, 6), pants, h, 0, -.1 * AD.l, 0);
    const kk = new THREE.Group(); kk.position.y = -.2 * AD.l; h.add(kk); kn.push(kk);
    P(new THREE.CylinderGeometry(.058, .052, .16 * AD.l, 6), pants, kk, 0, -.08 * AD.l, 0);
    P(new THREE.IcosahedronGeometry(.07, 1), shoe, kk, 0, -.08 * AD.l - .095, .035).scale.set(.95, .6, 1.4);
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
