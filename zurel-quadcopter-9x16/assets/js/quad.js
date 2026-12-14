// ZUREL, "How a quadcopter works": a detailed matte-grey quadcopter (clay render, reference 1) on ZUREL's dark wireframe
// world with blue accents (reference 2 and zurelcontracting.com). Everything is a pure function of time t, drawn on
// hf-seek, so any frame renders the same on its own.
import * as THREE from "three";
import { RoundedBoxGeometry } from "three/addons/geometries/RoundedBoxGeometry.js";
import { EffectComposer } from "three/addons/postprocessing/EffectComposer.js";
import { RenderPass } from "three/addons/postprocessing/RenderPass.js";
import { GTAOPass } from "three/addons/postprocessing/GTAOPass.js";
import { UnrealBloomPass } from "three/addons/postprocessing/UnrealBloomPass.js";
import { OutputPass } from "three/addons/postprocessing/OutputPass.js";
import { ShaderPass } from "three/addons/postprocessing/ShaderPass.js";
import { RoomEnvironment } from "three/addons/environments/RoomEnvironment.js";
import { mergeGeometries } from "three/addons/utils/BufferGeometryUtils.js";

const C = window.CT;                     // cues: words, lines {id: [s, e]}, end
const DUR = C.end, LN = C.lines;
const Ls = (k) => LN[k][0], Le = (k) => LN[k][1];
const wordAt = (line, txt) => { for (const w of C.words) if (w.line === line && w.w.toLowerCase().replace(/[^a-z0-9]/g, "").startsWith(txt)) return w.s; return Ls(line); };
const W = 1080, H = 1920;

// ---------------------------------------------------------------- helpers
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const ramp = (t, a, b) => clamp((t - a) / (b - a));
const sm = (x) => x * x * (3 - 2 * x);
const smr = (x) => x * x * x * (x * (x * 6 - 15) + 10);           // smootherstep: softer starts and stops
const ss = (t, a, b) => smr(ramp(t, a, b));
const lerp = (a, b, x) => a + (b - a) * x;
const hash = (i) => { const s = Math.sin(i * 127.1 + 311.7) * 43758.5453; return s - Math.floor(s); };
const pulse = (t, a, w = .35) => Math.exp(-(((t - a) / w) ** 2));
const bump = (t, a, b, e = .35) => ss(t, a, a + e) * (1 - ss(t, b - e, b));
const V = new THREE.Vector3(), V2 = new THREE.Vector3(), V3 = new THREE.Vector3(), Q = new THREE.Quaternion(), M4 = new THREE.Matrix4(), EU = new THREE.Euler();
const v3 = (x, y, z) => new THREE.Vector3(x, y, z);
const BLUE = 0x73B7FF, BLUE_L = 0xA4CEFF, OFF = 0xF5F7FA, BG = 0x060708;
// eased key lists: [[t, {k: v}], ...] -> values at t (smootherstep between keys)
function kf(t, keys) {
  if (t <= keys[0][0]) return { ...keys[0][1] };
  for (let i = 0; i < keys.length - 1; i++) {
    const [a, p] = keys[i], [b, q] = keys[i + 1];
    if (t < b) { const u = smr(clamp((t - a) / Math.max(1e-4, b - a))); const r = {}; for (const k in p) r[k] = typeof p[k] === "number" && typeof q[k] === "number" ? lerp(p[k], q[k], u) : (u < .5 ? p[k] : q[k] ?? p[k]); for (const k in q) if (!(k in r)) r[k] = q[k]; return r; }
  }
  return { ...keys[keys.length - 1][1] };
}

// ---------------------------------------------------------------- renderer, scene, post (scene -> GTAO -> DOF -> bloom -> output -> grade)
const canvas = document.getElementById("gl");
const renderer = new THREE.WebGLRenderer({ canvas, antialias: false, powerPreference: "high-performance" });
renderer.setSize(W, H, false);
renderer.setPixelRatio(1);
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.toneMappingExposure = 1.0;
const scene = new THREE.Scene();
scene.background = new THREE.Color(BG);
const pmrem = new THREE.PMREMGenerator(renderer);
const ENV = pmrem.fromScene(new RoomEnvironment(), .04).texture;
scene.environment = ENV; scene.environmentIntensity = .55;
scene.fog = new THREE.Fog(BG, 6, 38);
const NEAR = .004, FAR = 200;
const camera = new THREE.PerspectiveCamera(40, W / H, NEAR, FAR);
scene.add(camera);

const composer = new EffectComposer(renderer, new THREE.WebGLRenderTarget(W, H, { type: THREE.HalfFloatType, samples: 4 }));
composer.setPixelRatio(1); composer.setSize(W, H);
composer.addPass(new RenderPass(scene, camera));
const gtao = new GTAOPass(scene, camera, W, H);
gtao.output = GTAOPass.OUTPUT.Default;
gtao.blendIntensity = 1.0;
gtao.updateGtaoMaterial({ radius: .06, distanceExponent: 1.4, thickness: 1.2, scale: 1.25, samples: 16, distanceFallOff: 1, screenSpaceRadius: false });
gtao.updatePdMaterial({ lumaPhi: 10, depthPhi: 2, normalPhi: 3, radius: 6, rings: 2, samples: 16 });
composer.addPass(gtao);
const VS = "varying vec2 vUv; void main(){ vUv = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.); }";
const cocPass = new ShaderPass({
  uniforms: { tDiffuse: { value: null }, tDepth: { value: null }, uF: { value: 1 }, uAp: { value: .02 }, cn: { value: NEAR }, cf: { value: FAR } },
  vertexShader: VS,
  fragmentShader: `uniform sampler2D tDiffuse, tDepth; uniform float uF, uAp, cn, cf; varying vec2 vUv;
    void main(){ vec4 c = texture2D(tDiffuse, vUv); float d = texture2D(tDepth, vUv).x; float z = cn * cf / (cf - d * (cf - cn));
      gl_FragColor = vec4(c.rgb, clamp(uAp * (z - uF) / z, -1., 1.)); }`,
});
cocPass.uniforms.tDepth.value = gtao.depthTexture;
composer.addPass(cocPass);
const dofPass = new ShaderPass({
  uniforms: { tDiffuse: { value: null }, uMaxR: { value: 16 }, uRes: { value: new THREE.Vector2(W, H) } },
  vertexShader: VS,
  fragmentShader: `uniform sampler2D tDiffuse; uniform float uMaxR; uniform vec2 uRes; varying vec2 vUv;
    void main(){
      vec4 c0 = texture2D(tDiffuse, vUv); float s0 = c0.a, r0 = abs(s0) * uMaxR;
      vec3 acc = c0.rgb; float ws = 1.;
      for (int i = 0; i < 36; i++) {
        float fi = float(i) + .5; float r = sqrt(fi / 36.) * uMaxR; float a = fi * 2.39996323;
        vec4 c = texture2D(tDiffuse, vUv + vec2(cos(a), sin(a)) * r / uRes);
        float rs = abs(c.a) * uMaxR; if (c.a > s0) rs = min(rs, r0);
        float w = smoothstep(r - 1.5, r + .5, rs); acc += c.rgb * w; ws += w;
      }
      gl_FragColor = vec4(acc / ws, 1.);
    }`,
});
composer.addPass(dofPass);
const bloom = new UnrealBloomPass(new THREE.Vector2(W, H), .32, .5, .9);
composer.addPass(bloom);
composer.addPass(new OutputPass());
const grade = new ShaderPass({
  uniforms: { tDiffuse: { value: null }, uTime: { value: 0 }, uVig: { value: .32 }, uFlash: { value: 0 }, uDark: { value: 0 }, uGrain: { value: .035 }, uTop: { value: 0 }, uLift: { value: .012 } },
  vertexShader: VS,
  fragmentShader: `uniform sampler2D tDiffuse; uniform float uTime, uVig, uFlash, uDark, uGrain, uTop, uLift; varying vec2 vUv;
    float h(vec2 p){ return fract(sin(dot(p, vec2(12.9898, 78.233))) * 43758.5453); }
    void main(){
      vec3 c = texture2D(tDiffuse, vUv).rgb;
      // clay grade: greys stay neutral-cool, only the blue accent keeps its colour
      float g = dot(c, vec3(.299, .587, .114));
      float mx = max(c.r, max(c.g, c.b)), mn = min(c.r, min(c.g, c.b)), sat = (mx - mn) / (mx + 1e-4);
      float blueK = smoothstep(.12, .3, sat) * step(c.r, c.b);
      c = mix(vec3(g) * vec3(.985, 1., 1.02), c, max(.25, blueK));
      c = c + uLift * vec3(.6, .8, 1.);
      vec2 q = vUv - .5; float r = dot(q, q);
      c *= 1. - r * uVig * 2.2;
      c *= 1. - uTop * smoothstep(.55, .95, vUv.y) * .6;       // a darker top band under the chapter titles
      vec2 px = vUv * vec2(1080., 1920.);
      c += (h(floor(px * .5) + fract(uTime * 7.13) * 97.) - .5) * uGrain;
      c = mix(c, vec3(.82, .9, 1.), uFlash);
      c *= 1. - uDark;
      gl_FragColor = vec4(max(c, 0.), 1.);
    }`,
});
composer.addPass(grade);

// ---------------------------------------------------------------- lights: a cool key with soft shadows, a blue rim, a low fill
const hemi = new THREE.HemisphereLight(0xD8E4F0, 0x0A0C0E, .55);
scene.add(hemi);
const key = new THREE.DirectionalLight(0xF2F5FA, 2.6);
key.castShadow = true;
key.shadow.mapSize.set(2048, 2048);
key.shadow.bias = -.0002; key.shadow.normalBias = .004;
Object.assign(key.shadow.camera, { left: -.6, right: .6, top: .6, bottom: -.6, near: .1, far: 12 });
scene.add(key, key.target);
const rim = new THREE.DirectionalLight(0x8EC5FF, 1.6);
scene.add(rim, rim.target);
const fill = new THREE.DirectionalLight(0xC8D2DE, .45);
scene.add(fill, fill.target);
const glowL = new THREE.PointLight(BLUE, 0, .5, 2);     // the board glow in the brain shot
scene.add(glowL);

// ---------------------------------------------------------------- materials and primitives
const clay = (c, o = {}) => new THREE.MeshStandardMaterial({ color: c, roughness: .62, metalness: 0, ...o });
const metal = (c, r = .32, o = {}) => new THREE.MeshStandardMaterial({ color: c, roughness: r, metalness: .9, ...o });
const glow = (c, o = {}) => new THREE.MeshBasicMaterial({ color: c, toneMapped: false, ...o });
let PARENT = scene;
const add = (m, cast = true, recv = true, parent) => { m.castShadow = cast; m.receiveShadow = recv; (parent || PARENT).add(m); return m; };
const mesh = (g, m, x = 0, y = 0, z = 0, o = {}) => { const k = add(new THREE.Mesh(g, m), o.cast ?? true, o.recv ?? true, o.parent); k.position.set(x, y, z); if (o.rx) k.rotation.x = o.rx; if (o.ry) k.rotation.y = o.ry; if (o.rz) k.rotation.z = o.rz; return k; };
const rbox = (w, h, d, m, x, y, z, r = .001, o = {}) => mesh(new RoundedBoxGeometry(w, h, d, 2, Math.min(r, w / 2.01, h / 2.01, d / 2.01)), m, x, y, z, o);
const cyl = (r1, r2, h, m, x, y, z, seg = 24, o = {}) => mesh(new THREE.CylinderGeometry(r1, r2, h, seg, 1, !!o.open), m, x, y, z, o);
// canvas textures (drawn after the fonts load)
const TEX = {};
const LATE = [];
function cvs(w, h, draw) { const c = document.createElement("canvas"); c.width = w; c.height = h; const g = c.getContext("2d"); draw(g, w, h); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t; }
const rr = (g, x, y, w, h, r) => { g.beginPath(); g.moveTo(x + r, y); g.arcTo(x + w, y, x + w, y + h, r); g.arcTo(x + w, y + h, x, y + h, r); g.arcTo(x, y + h, x, y, r); g.arcTo(x, y, x + w, y, r); g.closePath(); };
const lateMat = (key, base) => { LATE.push([base, key]); return base; };
// an extruded flat part from a rounded outline with holes (frame plates, arms)
function plateGeo(outline, holes, depth, bevel = .0006) {
  const s = new THREE.Shape(outline.map(([x, y]) => new THREE.Vector2(x, y)));
  for (const hl of holes) {
    const p = new THREE.Path();
    if (hl.r) p.absarc(hl.x, hl.y, hl.r, 0, Math.PI * 2, true);
    else { const [x, y, w, h, r] = hl.box; p.moveTo(x + r, y); p.lineTo(x + w - r, y); p.quadraticCurveTo(x + w, y, x + w, y + r); p.lineTo(x + w, y + h - r); p.quadraticCurveTo(x + w, y + h, x + w - r, y + h); p.lineTo(x + r, y + h); p.quadraticCurveTo(x, y + h, x, y + h - r); p.lineTo(x, y + r); p.quadraticCurveTo(x, y, x + r, y); }
    s.holes.push(p);
  }
  const g = new THREE.ExtrudeGeometry(s, { depth, bevelEnabled: true, bevelThickness: bevel, bevelSize: bevel, bevelSegments: 2, curveSegments: 18 });
  g.translate(0, 0, -depth / 2); g.rotateX(-Math.PI / 2);
  return g;
}
// a rounded-rectangle outline as points
function rrect(w, h, r, n = 6) {
  const pts = [], cs = [[w / 2 - r, h / 2 - r, 0], [-w / 2 + r, h / 2 - r, Math.PI / 2], [-w / 2 + r, -h / 2 + r, Math.PI], [w / 2 - r, -h / 2 + r, Math.PI * 1.5]];
  for (const [cx, cy, a0] of cs) for (let i = 0; i <= n; i++) { const a = a0 + i / n * Math.PI / 2; pts.push([cx + Math.cos(a) * r, cy + Math.sin(a) * r]); }
  return pts;
}

// keep the glowing overlays out of the ambient-occlusion buffer (they would darken themselves and what sits behind)
{
  const ov = gtao._overrideVisibility.bind(gtao);
  gtao._overrideVisibility = function () { ov(); const cache = this._visibilityCache; scene.traverse((o) => { if (o.userData.noAO && o.visible) { o.visible = false; cache.push(o); } }); };
}
const noAO = (o) => { o.userData.noAO = true; o.castShadow = false; o.receiveShadow = false; return o; };

// ---------------------------------------------------------------- the floor: a fine procedural grid (reference 2) that fades into the dark
const WORLD = new THREE.Group(); scene.add(WORLD);
const gridMat = new THREE.ShaderMaterial({
  transparent: true, depthWrite: false,
  uniforms: { uOff: { value: new THREE.Vector2() }, uA: { value: 1 }, uFar: { value: 14 } },
  vertexShader: `varying vec3 vW; void main(){ vec4 w = modelMatrix * vec4(position, 1.); vW = w.xyz; gl_Position = projectionMatrix * viewMatrix * w; }`,
  fragmentShader: `uniform vec2 uOff; uniform float uA, uFar; varying vec3 vW;
    float line(vec2 p, float s, float wd){ vec2 g = abs(fract(p / s - .5) - .5) * s; vec2 f = fwidth(p); vec2 l = 1. - smoothstep(f * wd * .5, f * wd * 1.5, g); return max(l.x, l.y); }
    void main(){
      vec2 p = vW.xz + uOff;
      float minor = line(p, .25, 1.), major = line(p, 1., 1.6);
      float d = length(vW.xz - cameraPosition.xz);
      float fade = 1. - smoothstep(uFar * .35, uFar, d);
      vec3 c = mix(vec3(.55, .62, .7) * minor * .3, vec3(.75, .85, 1.) * .5, major);
      float a = max(minor * .2, major * .4) * fade * uA;
      gl_FragColor = vec4(c, a);
    }`,
});
gridMat.extensions = { derivatives: true };
const floorY = 0;
const grid = noAO(new THREE.Mesh(new THREE.PlaneGeometry(80, 80), gridMat)); grid.rotation.x = -Math.PI / 2; grid.position.y = floorY + .001; WORLD.add(grid);
const shadowFloor = new THREE.Mesh(new THREE.PlaneGeometry(40, 40), new THREE.ShadowMaterial({ opacity: .42, color: 0x000000 }));
shadowFloor.rotation.x = -Math.PI / 2; shadowFloor.position.y = floorY; shadowFloor.receiveShadow = true; WORLD.add(shadowFloor);

// ---------------------------------------------------------------- the wireframe terrain from zurelcontracting.com: rolling hills drawn as fine white lines
const TERR = new THREE.Group(); WORLD.add(TERR);
{
  const N = 120, S = 70, pos = [];
  const hgt = (x, z) => {
    const r = Math.hypot(x, z), ring = smr(clamp((r - 6) / 10));
    return ring * (1.6 * Math.sin(x * .19 + 1.3) * Math.cos(z * .16 - .4) + .9 * Math.sin(x * .41 + z * .23) + .5 * Math.cos(z * .55 - x * .12) + 1.2) - .05;
  };
  const P = (i, j) => { const x = (i / N - .5) * S, z = (j / N - .5) * S; return [x, hgt(x, z), z]; };
  for (let i = 0; i <= N; i++) for (let j = 0; j < N; j++) { pos.push(...P(i, j), ...P(i, j + 1)); pos.push(...P(j, i), ...P(j + 1, i)); }
  const g = new THREE.BufferGeometry(); g.setAttribute("position", new THREE.Float32BufferAttribute(pos, 3));
  const m = new THREE.LineBasicMaterial({ color: 0xB9C4D0, transparent: true, opacity: .26, fog: true });
  TERR.add(new THREE.LineSegments(g, m)); TERR.userData.mat = m;
}

// ---------------------------------------------------------------- wind streaks (the hook): thin light lines that slide past the drone
const WIND = new THREE.Group(); scene.add(WIND);
const windMat = glow(0xCFE4FF, { transparent: true, opacity: .5, blending: THREE.AdditiveBlending, depthWrite: false });
const windG = new THREE.CylinderGeometry(.0007, .0007, 1, 5, 1, true); windG.rotateZ(Math.PI / 2);
const WIND_N = 46;
const windI = noAO(new THREE.InstancedMesh(windG, windMat, WIND_N)); windI.frustumCulled = false; WIND.add(windI);
function placeWind(t, amt, c) {        // amt 0..1; c: the drone centre the streaks pass
  WIND.visible = amt > .01; if (!WIND.visible) return;
  windMat.opacity = .35 * amt;
  for (let i = 0; i < WIND_N; i++) {
    const sp = 1.6 + hash(i * 3.1) * 1.4, ph = (t * sp / 3.2 + hash(i)) % 1, len = .25 + hash(i * 7.7) * .55;
    const x = c.x + 1.6 - ph * 3.2, y = c.y + (hash(i * 1.9) - .5) * .7, z = c.z + (hash(i * 5.3) - .45) * 1.1;
    const fade = Math.sin(ph * Math.PI);
    M4.compose(V.set(x, y, z), Q.identity(), V2.set(len * fade + .001, 1, 1)); windI.setMatrixAt(i, M4);
  }
  windI.instanceMatrix.needsUpdate = true;
}

// ---------------------------------------------------------------- the bridge (v3 scenario): a riveted steel through-truss on tall
// piers, wet after a storm. The drone climbs from a pad beside it, flies along the bottom chord and holds under it to
// photograph one repair weld on a gusset plate. Clay steel on concrete piers, the same grey world as the drone.
const BRIDGE = new THREE.Group(); WORLD.add(BRIDGE);
const BR = { XN: -0.95, XF: -2.7, YB: 2.05, YT: 3.45, Z0: 11.7, P: 1.05, N: 12 };
const ZW = BR.Z0 - 10 * BR.P;                                            // the node with the weld (1.2)
const WELD = v3(BR.XN + .083, BR.YB - .1, ZW);                            // the weld seam on the outer gusset face
const HOLDP = v3(-.42, 1.78, ZW);                                         // where the drone holds to take the photo
const PAD = v3(-.12, 0, ZW + 3.9);                                         // the launch pad on the ground
const CLB = v3(PAD.x, HOLDP.y, PAD.z);                                     // top of the climb (waypoint 01)
const GND = .118;                                                          // drone centre height when it sits on the pad
// the doubler plate (welded repair) on the outer gusset at the weld node: no rivets under it
const DBL = { y0: BR.YB - .165, y1: BR.YB - .035, z0: ZW - .12, z1: ZW + .12 };
{
  const STEEL = clay(0x4F565E, { roughness: .3, metalness: .42 });       // wet after the storm: a low sheen
  const STEEL_D = clay(0x40464D, { roughness: .34, metalness: .38 });
  const CONC = clay(0x383D43, { roughness: .92 });
  const RIVET = metal(0xA0A7AE, .34);
  const up = v3(0, 1, 0), BX = (w, h, d) => new THREE.BoxGeometry(w, h, d);
  // a box (or an I-beam: two flanges and a web) laid from a to b; returns transformed geometries
  function beam(a, b, h, w, ib = true, roll = 0) {
    const d = b.clone().sub(a), len = d.length(), out = [];
    const parts = ib ? [[BX(w, len, h * .16), 0, 0, h / 2 - h * .08], [BX(w, len, h * .16), 0, 0, -h / 2 + h * .08], [BX(w * .16, len, h * .7), 0, 0, 0]]
      : [[BX(w, len, h), 0, 0, 0]];
    const q = new THREE.Quaternion().setFromUnitVectors(up, d.clone().normalize());
    const qr = new THREE.Quaternion().setFromAxisAngle(up, roll);
    const m = new THREE.Matrix4().compose(a.clone().add(b).multiplyScalar(.5), q.multiply(qr), v3(1, 1, 1));
    for (const [g, x, y, z] of parts) { g.translate(x, y, z); g.applyMatrix4(m); out.push(g); }
    return out;
  }
  const steel = [], dark = [], conc = [], rivets = [];
  const zs = Array.from({ length: BR.N + 1 }, (_, i) => BR.Z0 - i * BR.P), z1 = zs[zs.length - 1];
  for (const x of [BR.XN, BR.XF]) {
    const near = x === BR.XN;
    steel.push(...beam(v3(x, BR.YB, BR.Z0 + .1), v3(x, BR.YB, z1 - .1), .16, .12, true));      // bottom chord
    steel.push(...beam(v3(x, BR.YT, BR.Z0 + .1), v3(x, BR.YT, z1 - .1), .15, .13, true));      // top chord
    zs.forEach((z, i) => {
      steel.push(...beam(v3(x, BR.YB, z), v3(x, BR.YT, z), .1, .08, true));                  // verticals
      if (i < BR.N) {
        const toMid = i < BR.N / 2;                                                                          // Pratt diagonals lean to midspan
        const a = toMid ? v3(x, BR.YT, z) : v3(x, BR.YB, z), b = toMid ? v3(x, BR.YB, zs[i + 1]) : v3(x, BR.YT, zs[i + 1]);
        steel.push(...beam(a, b, .085, .07, true));
      }
      // gusset plates at every node, on both faces, with a rivet grid on the face the camera sees
      for (const y of [BR.YB, BR.YT]) {
        for (const s of [-1, 1]) dark.push(...beam(v3(x + s * .068, y - .17, z), v3(x + s * .068, y + .17, z), .34, .012, false));
        if (near) for (let r = -2; r <= 2; r++) for (let c = -2; c <= 2; c++) if (Math.abs(r) + Math.abs(c) > 0) {
          const ry = y + r * .058, rz = z + c * .058;
          if (Math.abs(z - ZW) < .01 && ry > DBL.y0 - .012 && ry < DBL.y1 + .012) continue;
          rivets.push(v3(x + .077, ry, rz));
        }
      }
    });
  }
  zs.forEach((z, i) => {
    steel.push(...beam(v3(BR.XN, BR.YB - .1, z), v3(BR.XF, BR.YB - .1, z), .14, .09, true, Math.PI / 2));                     // floor beams
    if (i % 2 === 0) steel.push(...beam(v3(BR.XN, BR.YT, z), v3(BR.XF, BR.YT, z), .09, .07, true, Math.PI / 2));          // top struts
    if (i < BR.N && i % 2 === 0) {                                                                            // top X bracing
      dark.push(...beam(v3(BR.XN, BR.YT + .02, z), v3(BR.XF, BR.YT + .02, zs[i + 2] ?? z1), .03, .03, false));
      dark.push(...beam(v3(BR.XF, BR.YT + .02, z), v3(BR.XN, BR.YT + .02, zs[i + 2] ?? z1), .03, .03, false));
    }
  });
  // deck slab, curb, railing posts and two rails on the near side
  conc.push(...beam(v3((BR.XN + BR.XF) / 2, BR.YB + .03, BR.Z0 + .2), v3((BR.XN + BR.XF) / 2, BR.YB + .03, z1 - .2), .12, BR.XN - BR.XF - .1, false));
  conc.push(...beam(v3(BR.XN - .14, BR.YB + .12, BR.Z0 + .2), v3(BR.XN - .14, BR.YB + .12, z1 - .2), .09, .1, false));
  for (let z = BR.Z0; z > z1; z -= .35) dark.push(...beam(v3(BR.XN - .14, BR.YB + .16, z), v3(BR.XN - .14, BR.YB + .62, z), .03, .03, false));
  for (const y of [.42, .6]) dark.push(...beam(v3(BR.XN - .14, BR.YB + y, BR.Z0), v3(BR.XN - .14, BR.YB + y, z1), .025, .04, false));
  // piers with caps and bearings
  for (const z of [BR.Z0 + .15, z1 - .15]) {
    conc.push(...beam(v3((BR.XN + BR.XF) / 2, 0, z), v3((BR.XN + BR.XF) / 2, BR.YB - .28, z), .5, 1.3, false));
    conc.push(...beam(v3((BR.XN + BR.XF) / 2, BR.YB - .28, z), v3((BR.XN + BR.XF) / 2, BR.YB - .2, z), .62, 2.25, false));
    for (const x of [BR.XN, BR.XF]) dark.push(...beam(v3(x, BR.YB - .2, z), v3(x, BR.YB - .1, z), .2, .2, false));
  }
  const add2 = (gs, m) => { const k = mesh(mergeGeometries(gs, false), m, 0, 0, 0, { parent: BRIDGE }); return k; };
  add2(steel, STEEL); add2(dark, STEEL_D); add2(conc, CONC);
  const rg = new THREE.SphereGeometry(.0105, 10, 6); rg.scale(.55, 1, 1);
  const RV = new THREE.InstancedMesh(rg, RIVET, rivets.length); RV.castShadow = false; RV.receiveShadow = true;
  rivets.forEach((p, i) => { M4.makeTranslation(p.x, p.y, p.z); RV.setMatrixAt(i, M4); }); BRIDGE.add(RV);
  // the weld: a doubler plate on the gusset with a rippled bead all round, a little brighter than the old steel
  const xs = BR.XN + .074;
  add2([BX(.008, DBL.y1 - DBL.y0, DBL.z1 - DBL.z0).translate(xs + .004, (DBL.y0 + DBL.y1) / 2, ZW)], STEEL_D);
  const BEAD = clay(0x7E868E, { roughness: .38, metalness: .55 });
  const loop = [[DBL.y0, DBL.z0], [DBL.y0, DBL.z1], [DBL.y1, DBL.z1], [DBL.y1, DBL.z0]], bead = [];
  for (let e = 0; e < 4; e++) {
    const [ya, za] = loop[e], [yb, zb] = loop[(e + 1) % 4], n = 60;
    for (let k = 0; k < n; k++) {
      const u = k / n, y = lerp(ya, yb, u), z = lerp(za, zb, u), r = .0042 + .0011 * Math.sin(k * 1.9);
      const g = new THREE.SphereGeometry(r, 8, 6); g.scale(.7, 1, 1); g.translate(xs + .006, y, z); bead.push(g);
    }
  }
  add2(bead, BEAD);
  // the bridge stays out of the shadow map so the drone under it keeps its key light
  BRIDGE.traverse((o) => { o.castShadow = false; });
}

// ---------------------------------------------------------------- the quadcopter: a detailed mid-size X frame, modelled in metres
// motor order: 0 front-left (CW), 1 front-right (CCW), 2 rear-right (CW), 3 rear-left (CCW); nose is -Z
const DRONE = new THREE.Group(); DRONE.rotation.order = "YXZ"; scene.add(DRONE);
PARENT = DRONE;
// a 2x2 carbon twill: drawn once, used as a faint colour weave and a roughness map on the frame plates and arms
const CARBON = (() => {
  const draw = (lo, hi) => (g, w, h) => {
    const n = 16, c = w / n;
    for (let i = 0; i < n; i++) for (let j = 0; j < n; j++) {
      const horiz = Math.floor((i + j) / 2) % 2 === 0, x = i * c, y = j * c;
      const gr = horiz ? g.createLinearGradient(x, y, x, y + c) : g.createLinearGradient(x, y, x + c, y);
      gr.addColorStop(0, `rgb(${lo},${lo},${lo})`); gr.addColorStop(.5, `rgb(${hi},${hi},${hi})`); gr.addColorStop(1, `rgb(${lo},${lo},${lo})`);
      g.fillStyle = gr; g.fillRect(x, y, c, c);
      g.strokeStyle = `rgba(0,0,0,.18)`; g.lineWidth = 1;
      for (let k = 1; k < 4; k++) { g.beginPath(); if (horiz) { g.moveTo(x, y + k * c / 4); g.lineTo(x + c, y + k * c / 4); } else { g.moveTo(x + k * c / 4, y); g.lineTo(x + k * c / 4, y + c); } g.stroke(); }
    }
  };
  const mk = (lo, hi, rep) => { const t = cvs(256, 256, draw(lo, hi)); t.colorSpace = THREE.NoColorSpace; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(rep, rep); return t; };
  return { col: mk(196, 255, 42), rough: mk(120, 230, 42) };
})();
const MAT = {
  plate: clay(0x656B72, { roughness: .62, map: CARBON.col, roughnessMap: CARBON.rough }),
  arm: clay(0x535960, { roughness: .56, map: CARBON.col, roughnessMap: CARBON.rough }),
  board: clay(0x3A4148, { roughness: .55 }),
  chip: clay(0x1E2226, { roughness: .38 }),
  pin: metal(0xC2C7CC, .3),
  standoff: metal(0xA2A9B0, .3),
  bell: metal(0xB4BAC0, .26, { metalness: .7, side: THREE.DoubleSide }),
  bellDark: metal(0x5C636A, .34),
  wind: metal(0x9C8C7A, .36, { metalness: .55 }),
  prop: clay(0xAFB5BC, { roughness: .45 }),
  batt: clay(0x2E3338, { roughness: .55 }),
  strap: clay(0x23272B, { roughness: .85 }),
  wire: clay(0x2B2F34, { roughness: .5 }),
  skid: clay(0x5C626A, { roughness: .5 }),
  foam: clay(0x2A2E32, { roughness: .92 }),
  puck: clay(0xD6DADE, { roughness: .48 }),
  conn: clay(0xC9CCCF, { roughness: .6 }),
  glass: new THREE.MeshPhysicalMaterial({ color: 0x080B0E, roughness: .06, metalness: 0, clearcoat: 1, clearcoatRoughness: .04 }),
};
// merge many small indexed primitives into one mesh (chips' pins, windings, pads)
function bake(parts) {
  return mergeGeometries(parts.map(([g, x = 0, y = 0, z = 0, rx = 0, ry = 0, rz = 0]) => {
    const k = g.index ? g.clone() : g.clone(); k.applyMatrix4(new THREE.Matrix4().compose(v3(x, y, z), new THREE.Quaternion().setFromEuler(new THREE.Euler(rx, ry, rz)), v3(1, 1, 1))); return k;
  }), false);
}
const BOX = (w, h, d) => new THREE.BoxGeometry(w, h, d);
const circlePts = (r, n = 48, cx = 0, cy = 0) => Array.from({ length: n }, (_, i) => [cx + Math.cos(i / n * Math.PI * 2) * r, cy + Math.sin(i / n * Math.PI * 2) * r]);

// ---- plates: bottom plate (y 0), four arms sandwiched (y .0045), top plate on standoffs (y .035)
const R_ARM = .225, ARM_Y = .0045, ARM_T = .006, ARM_TOP = ARM_Y + ARM_T / 2;
const TOP_Y = .035, TOP_T = .0025, TOP_TOP = TOP_Y + TOP_T / 2;
{
  const holes = [{ box: [-.022, -.056, .044, .02, .006] }, { box: [-.022, .036, .044, .02, .006] }, { box: [-.008, -.024, .016, .048, .006] }];
  for (const [x, y] of [[.03, .03], [-.03, .03], [.03, -.03], [-.03, -.03]]) holes.push({ r: .0016, x, y });
  for (const [x, y] of [[.045, .02], [-.045, .02], [.045, -.02], [-.045, -.02], [.02, .058], [-.02, .058], [.02, -.058], [-.02, -.058]]) holes.push({ r: .0015, x, y });
  mesh(plateGeo(rrect(.12, .15, .014), holes, .003), MAT.plate, 0, 0, 0);
  const th = [{ box: [-.009, .014, .018, .012, .004] }];
  for (const s of [-1, 1]) for (const t of [-1, 1]) th.push({ r: .0016, x: s * .01525, y: t * .01525 });
  for (const [x, y] of [[-.034, -.044], [.034, -.044], [-.034, .044], [.034, .044]]) th.push({ r: .0062, x, y });
  for (const s of [-1, 1]) th.push({ box: [s > 0 ? .026 : -.04, -.012, .014, .024, .005] });
  mesh(plateGeo(rrect(.1, .13, .012), th, TOP_T), MAT.plate, 0, TOP_Y, 0);
  // standoffs and their screw heads
  const sh = [], hd = [];
  for (const [x, z] of [[.045, .02], [-.045, .02], [.045, -.02], [-.045, -.02], [.02, .058], [-.02, .058], [.02, -.058], [-.02, -.058]]) {
    sh.push([new THREE.CylinderGeometry(.0028, .0028, TOP_Y - .0015 - TOP_T / 2, 6), x, (TOP_Y - TOP_T / 2 + .0015) / 2, z]);
    hd.push([new THREE.CylinderGeometry(.0024, .0024, .0012, 16), x, TOP_TOP + .0006, z], [new THREE.CylinderGeometry(.0024, .0024, .0012, 16), x, -.0021, z]);
  }
  mesh(bake(sh), MAT.standoff); mesh(bake(hd), MAT.bellDark);
}
function armOutline() {
  const pts = [], w = .0135, pr = .0215, x0 = .016, aj = Math.asin(w / pr);
  pts.push([x0, -w]);
  for (let i = 0; i <= 36; i++) { const a = Math.PI + aj + i / 36 * (2 * Math.PI - 2 * aj); pts.push([R_ARM + pr * Math.cos(a), pr * Math.sin(a)]); }
  pts.push([x0, w]);
  return pts;
}
const ARM_PHI = [135, 45, -45, -135].map((d) => d * Math.PI / 180);
const DIRS = [-1, 1, -1, 1];                              // rotation sign: -1 CW, +1 CCW (seen from above)
const MP = ARM_PHI.map((f) => v3(R_ARM * Math.cos(f), ARM_TOP, -R_ARM * Math.sin(f)));
const along = (i, r, y = 0, off = 0) => { const f = ARM_PHI[i]; return v3(r * Math.cos(f) + off * Math.sin(f), y, -r * Math.sin(f) + off * Math.cos(f)); };
{
  const holes = [{ r: .0045, x: R_ARM, y: 0 }, { r: .0016, x: .028, y: 0 }, { r: .0016, x: .042, y: 0 }];
  for (const x of [.062, .101, .14]) holes.push({ box: [x, -.0058, .03, .0116, .0048] });
  for (let k = 0; k < 4; k++) { const a = Math.PI / 4 + k * Math.PI / 2; holes.push({ r: .0015, x: R_ARM + Math.cos(a) * .0095, y: Math.sin(a) * .0095 }); }
  const g = plateGeo(armOutline(), holes, ARM_T, .0008);
  for (let i = 0; i < 4; i++) mesh(g, MAT.arm, 0, ARM_Y, 0, { ry: ARM_PHI[i] });
}

// ---- ESC (4-in-1) between the plates, flight controller on top of the top plate
const ESC_Y = .0118, FC_Y = .0432;
const FC = new THREE.Group(); DRONE.add(FC);
{
  rbox(.036, .0016, .036, MAT.board, 0, ESC_Y, 0, .0012);
  const mos = [], pads = [];
  for (let k = 0; k < 8; k++) { const a = k / 8 * Math.PI * 2 + Math.PI / 8; mos.push([BOX(.0046, .0011, .0036), Math.cos(a) * .0105, ESC_Y + .0013, Math.sin(a) * .0105, 0, -a]); }
  mesh(bake(mos), MAT.chip);
  for (let i = 0; i < 4; i++) for (let w = -1; w <= 1; w++) { const p = along(i, .0215, ESC_Y + .0009, w * .0024); pads.push([BOX(.0022, .0004, .0028), p.x, p.y, p.z, 0, ARM_PHI[i]]); }
  mesh(bake(pads), MAT.pin);
  mesh(bake([[BOX(.0062, .001, .0062), 0, ESC_Y + .0013, 0]]), MAT.chip);
  // the big capacitor and the battery leads at the back
  const cap = cyl(.0047, .0047, .017, MAT.puck, .011, ESC_Y + .006, .03, 24, { rx: Math.PI / 2 });
  cyl(.0048, .0048, .0015, MAT.bellDark, .011, ESC_Y + .006, .0217, 24, { rx: Math.PI / 2 });
  for (const s of [-1, 1]) {
    const c = new THREE.CatmullRomCurve3([v3(s * .004, ESC_Y + .001, .017), v3(s * .004, ESC_Y + .002, .045), v3(s * .0045, .006, .066), v3(s * .0045, -.004, .076), v3(s * .0045, -.012, .07)]);
    mesh(new THREE.TubeGeometry(c, 40, .0017, 8), MAT.wire);
  }
  rbox(.017, .008, .011, MAT.conn, 0, -.0075, .078, .0012);
  // flight controller: board, MCU with pins, IMU, baro, crystal, connectors, USB, grommets
  PARENT = FC;
  rbox(.036, .0016, .036, MAT.board, 0, FC_Y, 0, .0012);
  const pinsG = [];
  for (let k = 0; k < 12; k++) {
    const o = -.0044 + k * .0008;
    pinsG.push([BOX(.0004, .0004, .0014), o, FC_Y + .001, .0058], [BOX(.0004, .0004, .0014), o, FC_Y + .001, -.0058 + .004]);
    pinsG.push([BOX(.0014, .0004, .0004), .0058, FC_Y + .001, o + .002], [BOX(.0014, .0004, .0004), -.0058, FC_Y + .001, o + .002]);
  }
  mesh(bake(pinsG), MAT.pin);
  rbox(.0104, .0013, .0104, MAT.chip, 0, FC_Y + .0014, .002, .0004);
  const IMU_P = v3(-.0085, FC_Y + .0012, -.0095);
  rbox(.0036, .0009, .0036, MAT.chip, IMU_P.x, IMU_P.y, IMU_P.z, .0003);
  rbox(.0026, .0008, .0021, MAT.chip, .009, FC_Y + .0012, -.0105, .0002);
  rbox(.0032, .0008, .0013, MAT.pin, -.0105, FC_Y + .0012, .0075, .0002);
  const smd = [];
  for (let k = 0; k < 18; k++) smd.push([BOX(.0011, .0005, .0006), (hash(k * 3.3) - .5) * .028, FC_Y + .001, (hash(k * 7.9) - .5) * .028]);
  mesh(bake(smd), MAT.bellDark);
  const cn = [];
  for (const [x, z, ry] of [[0, -.0155, 0], [.0155, .006, Math.PI / 2], [-.0155, .006, Math.PI / 2], [.008, .0155, 0]]) cn.push([BOX(.0075, .0038, .0032), x, FC_Y + .0027, z, 0, ry]);
  mesh(bake(cn), MAT.conn);
  rbox(.0085, .0028, .006, MAT.standoff, -.0128, FC_Y + .0022, -.001, .0006);
  const gr = [];
  for (const s of [-1, 1]) for (const t of [-1, 1]) { gr.push([new THREE.CylinderGeometry(.0028, .0028, FC_Y - TOP_TOP - .0008, 14), s * .01525, (FC_Y + TOP_TOP) / 2 - .0004, t * .01525]); gr.push([new THREE.CylinderGeometry(.0021, .0021, .0016, 6), s * .01525, FC_Y + .0016, t * .01525]); }
  mesh(bake(gr), MAT.foam);
  // the ribbon from the ESC up through the top plate slot to the FC
  for (let k = 0; k < 6; k++) {
    const x = -.0035 + k * .0014;
    const c = new THREE.CatmullRomCurve3([v3(x, ESC_Y + .001, -.0165), v3(x, ESC_Y + .006, -.021), v3(x, .028, -.021), v3(x, FC_Y - .002, -.019), v3(x, FC_Y + .0022, -.0162)]);
    mesh(new THREE.TubeGeometry(c, 24, .00055, 5), k % 2 ? MAT.wire : MAT.bellDark);
  }
  PARENT = DRONE;
  FC.userData.imu = IMU_P; FC.userData.mcu = v3(0, FC_Y + .0022, .002);
}
// motor wires: three per motor from the ESC pads along the arm; the middle one doubles as the pulse path
const WIREPATH = [];
for (let i = 0; i < 4; i++) {
  for (let w = -1; w <= 1; w++) {
    const o = w * .0024, rs = [[.0215, ESC_Y + .0011], [.03, ARM_TOP + .0022], [.05, ARM_TOP + .0012], [.12, ARM_TOP + .0012], [.185, ARM_TOP + .0012], [.2, ARM_TOP + .0026], [.207, ARM_TOP + .004]];
    const c = new THREE.CatmullRomCurve3(rs.map(([r, y]) => along(i, r, y, o)));
    mesh(new THREE.TubeGeometry(c, 60, .00095, 6), MAT.wire);
    if (w === 0) WIREPATH[i] = c;
  }
  for (const r of [.085, .15]) { const p = along(i, r, ARM_TOP + .0012); mesh(BOX(.0028, .0034, .0095), MAT.foam, p.x, p.y, p.z, { ry: ARM_PHI[i] }); }
}

// ---- battery under the bottom plate, with straps and a printed label
const BATT = new THREE.Group(); DRONE.add(BATT);
{
  PARENT = BATT;
  rbox(.052, .032, .126, MAT.batt, 0, -.0188, 0, .004);
  for (const z of [-.034, .034]) rbox(.0545, .0345, .013, MAT.strap, 0, -.0188, z, .003);
  for (const z of [-.034, .034]) rbox(.012, .002, .016, MAT.bellDark, 0, -.001, z, .0006);
  const lbl = new THREE.Mesh(new THREE.PlaneGeometry(.098, .024), lateMat("batt", new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: .6, transparent: true })));
  lbl.position.set(.0262, -.0188, 0); lbl.rotation.y = Math.PI / 2; BATT.add(lbl); lbl.receiveShadow = true;
  const lbl2 = lbl.clone(); lbl2.position.x = -.0262; lbl2.rotation.y = -Math.PI / 2; BATT.add(lbl2);
  PARENT = DRONE;
}

// ---- front camera between the plates, GPS mast at the back, receiver antennas
{
  const CAMG = new THREE.Group(); CAMG.position.set(0, .019, -.062); CAMG.rotation.x = .3; DRONE.add(CAMG); PARENT = CAMG;
  rbox(.019, .019, .016, MAT.chip, 0, 0, 0, .002);
  cyl(.0068, .0072, .009, MAT.bellDark, 0, 0, -.012, 28, { rx: Math.PI / 2 });
  cyl(.0074, .0074, .0016, MAT.standoff, 0, 0, -.0158, 28, { rx: Math.PI / 2 });
  cyl(.0052, .0052, .0008, MAT.glass, 0, 0, -.0166, 28, { rx: Math.PI / 2 });
  PARENT = DRONE;
  for (const s of [-1, 1]) rbox(.0016, .022, .03, MAT.plate, s * .0113, .019, -.058, .0006);
  cyl(.0045, .0055, .004, MAT.bellDark, 0, TOP_TOP + .002, .052, 20);
  cyl(.0024, .0024, .075, MAT.standoff, 0, TOP_TOP + .0395, .052, 14);
  cyl(.0035, .0035, .004, MAT.bellDark, 0, TOP_TOP + .016, .052, 14);
  const pk = cyl(.024, .024, .007, MAT.puck, 0, TOP_TOP + .08, .052, 48);
  const dome = mesh(new THREE.SphereGeometry(.024, 48, 12, 0, Math.PI * 2, 0, Math.PI / 2), MAT.puck, 0, TOP_TOP + .0835, .052); dome.scale.y = .22;
  const arrow = new THREE.Shape(); arrow.moveTo(0, .011); arrow.lineTo(.0065, -.004); arrow.lineTo(0, -.001); arrow.lineTo(-.0065, -.004); arrow.closePath();
  const ag = new THREE.ExtrudeGeometry(arrow, { depth: .0006, bevelEnabled: false }); ag.rotateX(-Math.PI / 2);
  mesh(ag, MAT.bellDark, 0, TOP_TOP + .0889, .052);
  for (const s of [-1, 1]) {
    const a = new THREE.CatmullRomCurve3([v3(s * .03, TOP_TOP, .058), v3(s * .036, TOP_TOP + .02, .07), v3(s * .052, TOP_TOP + .045, .09)]);
    mesh(new THREE.TubeGeometry(a, 20, .0011, 6), MAT.wire);
    const tip = mesh(new THREE.CylinderGeometry(.0017, .0017, .016, 10), MAT.puck, s * .049, TOP_TOP + .041, .087);
    tip.lookAt(DRONE.localToWorld(v3(s * .06, TOP_TOP + .056, .1))); tip.rotateX(Math.PI / 2);
    cyl(.0028, .0028, .007, MAT.bellDark, s * .03, TOP_TOP + .0035, .058, 12);
  }
}

// ---- landing gear: two skids on splayed legs
{
  const legs = [];
  for (const s of [-1, 1]) {
    for (const z of [-.04, .04]) {
      const c = new THREE.CatmullRomCurve3([v3(s * .045, -.003, z), v3(s * .062, -.05, z * 1.1), v3(s * .083, -.103, z * 1.2)]);
      mesh(new THREE.TubeGeometry(c, 20, .0034, 10), MAT.skid);
      rbox(.014, .006, .014, MAT.bellDark, s * .045, -.0045, z, .0012);
      legs.push([new THREE.CylinderGeometry(.0058, .0058, .012, 14), s * .083, -.104, z * 1.2, Math.PI / 2]);
    }
    cyl(.0042, .0042, .2, MAT.skid, s * .083, -.104, 0, 16, { rx: Math.PI / 2 });
    for (const z of [-.1, .1]) cyl(.0062, .0062, .012, MAT.foam, s * .083, -.104, z, 16, { rx: Math.PI / 2 });
  }
  mesh(bake(legs), MAT.bellDark);
}

// ---- propeller blade: a twisted, cambered airfoil lofted along the span (CCW; mirrored for CW)
function bladeGeo(mir) {
  const N = 30, K = 10, r0 = .006, r1 = .121, pos = [], idx = [], col = [];
  const prof = [];
  for (let k = 0; k < K; k++) prof.push((1 - Math.cos(Math.PI * k / (K - 1))) / 2);
  for (let i = 0; i < N; i++) {
    const t = i / (N - 1), r = lerp(r0, r1, t);
    let c = lerp(.013, .0245, smr(clamp(t / .3))) * (1 - .5 * smr(clamp((t - .35) / .6)));
    if (t > .86) c *= Math.sqrt(Math.max(.02, 1 - ((t - .86) / .14) ** 2));
    const th = Math.min(.68, Math.atan(.114 / (2 * Math.PI * Math.max(r, .02)))), tc = lerp(.15, .075, t), cam = .045;
    const d = [0, Math.sin(th), -Math.cos(th)], n = [0, Math.cos(th), Math.sin(th)];
    const sweep = .004 * t * t;
    const ring = [];
    for (let k = 0; k < K; k++) ring.push([prof[k], 1]);
    for (let k = K - 2; k >= 1; k--) ring.push([prof[k], -1]);
    for (const [u, sd] of ring) {
      const yt = 5 * tc * (.2969 * Math.sqrt(u) - .126 * u - .3516 * u * u + .2843 * u ** 3 - .1036 * u ** 4);
      const yc = cam * 4 * u * (1 - u);
      const a = (.3 - u) * c, b = (yc + sd * yt) * c;
      let z = a * d[2] + b * n[2] + sweep;
      pos.push(r, a * d[1] + b * n[1], mir ? -z : z);
      const tip = t > .8 && t < .87;                         // a painted tip band (blue), like real props
      col.push(...(tip ? [.42, .74, 1.2] : [1, 1, 1]));
    }
  }
  const L = 2 * K - 2;
  for (let i = 0; i < N - 1; i++) for (let j = 0; j < L; j++) {
    const a = i * L + j, b = i * L + (j + 1) % L, c = (i + 1) * L + j, e = (i + 1) * L + (j + 1) % L;
    if (mir) idx.push(a, b, c, b, e, c); else idx.push(a, c, b, b, c, e);
  }
  const g = new THREE.BufferGeometry(); g.setAttribute("position", new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute("color", new THREE.Float32BufferAttribute(col, 3)); g.setIndex(idx);
  const g2 = g.clone(); g2.rotateY(Math.PI);
  const m = mergeGeometries([g, g2]); m.computeVertexNormals(); return m;
}
const BLADE = [bladeGeo(false), bladeGeo(true)];      // [CCW, CW]
// a motion-blur disc: a faint film with a trail behind each blade (spread grows with speed)
const discMat = (dir) => new THREE.ShaderMaterial({
  transparent: true, depthWrite: false, side: THREE.DoubleSide,
  uniforms: { uA: { value: 0 }, uSpread: { value: .5 }, uDir: { value: dir }, uC: { value: new THREE.Color(0xD5DAE0) } },
  vertexShader: `varying vec2 vP; void main(){ vP = position.xz; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.); }`,
  fragmentShader: `uniform float uA, uSpread, uDir; uniform vec3 uC; varying vec2 vP;
    void main(){
      float r = length(vP); float th = atan(vP.y * uDir, vP.x);
      float d = mod(th + 6.2831853, 3.14159265);
      float trail = exp(-d / max(uSpread, .02));
      float rr = smoothstep(.009, .016, r) * (1. - smoothstep(.112, .121, r));
      float tip = smoothstep(.1, .116, r) * (1. - smoothstep(.116, .121, r));
      float a = (trail * .55 + .07 + tip * .12) * rr * uA;
      gl_FragColor = vec4(uC * (.8 + .4 * trail), a);
    }`,
});

// ---- motors with props
const MOT = [];
for (let i = 0; i < 4; i++) {
  const G = new THREE.Group(); G.position.copy(MP[i]); DRONE.add(G); PARENT = G;
  cyl(.0148, .0152, .0028, MAT.bellDark, 0, .0014, 0, 40);
  const wd = [];
  for (let k = 0; k < 12; k++) { const a = k / 12 * Math.PI * 2; wd.push([BOX(.0042, .0072, .0028), Math.cos(a) * .0098, .0068, Math.sin(a) * .0098, 0, -a]); }
  wd.push([new THREE.CylinderGeometry(.0068, .0068, .0074, 24), 0, .0067, 0]);
  mesh(bake(wd), MAT.wind);
  const bell = new THREE.Group(); G.add(bell); PARENT = bell;
  cyl(.0156, .0156, .0092, MAT.bell, 0, .0131, 0, 48, { open: true });
  const capHoles = []; for (let k = 0; k < 6; k++) { const a = k / 6 * Math.PI * 2; capHoles.push({ r: .0033, x: Math.cos(a) * .0094, y: Math.sin(a) * .0094 }); }
  mesh(plateGeo(circlePts(.0156, 48), capHoles, .0018, .0004), MAT.bell, 0, .0186, 0);
  for (const y of [.0092, .0172]) mesh(new THREE.TorusGeometry(.0157, .00045, 6, 48), MAT.bellDark, 0, y, 0, { rx: Math.PI / 2 });
  cyl(.0028, .0028, .009, MAT.standoff, 0, .0236, 0, 16);
  const prop = new THREE.Group(); prop.position.y = .0262; G.add(prop); PARENT = prop;
  cyl(.0086, .0086, .0066, MAT.prop, 0, 0, 0, 32);
  const bm = MAT.prop.clone(); bm.transparent = true; bm.vertexColors = true;
  const blades = mesh(BLADE[DIRS[i] > 0 ? 0 : 1], bm);
  cyl(.0043, .0043, .005, MAT.standoff, 0, .0055, 0, 6);
  mesh(new THREE.SphereGeometry(.003, 16, 8, 0, Math.PI * 2, 0, Math.PI / 2), MAT.standoff, 0, .008, 0);
  const disc = noAO(new THREE.Mesh(new THREE.RingGeometry(.008, .122, 96, 1).rotateX(-Math.PI / 2), discMat(DIRS[i])));
  disc.position.y = .0005; disc.renderOrder = 2; prop.add(disc);
  PARENT = G;
  // FX on the motor: an underglow ring and the arm LED (blue, driven per shot)
  const ringM = glow(BLUE, { transparent: true, opacity: 0, blending: THREE.AdditiveBlending, depthWrite: false });
  const ring = noAO(mesh(new THREE.TorusGeometry(.0205, .0009, 8, 64), ringM, 0, .0015, 0, { rx: Math.PI / 2 }));
  const discGlowM = glow(BLUE, { transparent: true, opacity: 0, blending: THREE.AdditiveBlending, depthWrite: false, side: THREE.DoubleSide });
  const discGlow = noAO(mesh(new THREE.RingGeometry(.118, .1235, 96).rotateX(-Math.PI / 2), discGlowM, 0, .027, 0));
  PARENT = DRONE;
  const ledM = glow(BLUE, { transparent: true, opacity: .0 });
  const lp = along(i, .17, ARM_Y - ARM_T / 2 - .0009);
  const led = noAO(mesh(BOX(.012, .0016, .0055), ledM, lp.x, lp.y, lp.z, { ry: ARM_PHI[i] }));
  MOT.push({ G, prop, blades, bm, disc, ring, ringM, discGlowM, ledM, dir: DIRS[i] });
}
PARENT = scene;

// drone pose and per-motor looks
const CG = v3(0, .005, 0);                      // centre of mass (local)
function poseDrone(p) {
  DRONE.position.set(p.x, p.y, p.z);
  DRONE.rotation.set(p.pitch || 0, p.yaw || 0, p.roll || 0, "YXZ");      // yaw last: pitch and roll stay in the body frame
  DRONE.updateMatrixWorld(true);
}
function lookMotor(i, angle, blur, glowK, ringK, ledK) {
  const m = MOT[i];
  m.prop.rotation.y = angle * m.dir;
  m.disc.material.uniforms.uA.value = clamp(blur);
  m.disc.material.uniforms.uSpread.value = .15 + 1.3 * clamp(blur);
  m.bm.opacity = 1 - .55 * clamp((blur - .55) / .45);
  m.bm.depthWrite = m.bm.opacity > .95;
  m.ringM.opacity = clamp(ringK); m.discGlowM.opacity = clamp(glowK) * .9;
  m.ledM.color.set(BLUE).multiplyScalar(.12 + .9 * clamp(ledK)); m.ledM.opacity = 1;
}

// ---------------------------------------------------------------- explainer FX: arrows, airflow, torque arcs, ghosts, signal pulses
const FXB = 0x3A96FF;   // a deeper blue for glowing FX: the tone mapper lifts it back to the brand blue
const fxMat = (c, k = 1, o = {}) => { const m = glow(c === BLUE || c === BLUE_L ? FXB : c, { transparent: true, opacity: 0, depthWrite: false, ...o }); m.color.multiplyScalar(Math.min(k, 1.05)); return m; };   // the output pass tone-maps: keep FX colours in range or they wash to white
const lineMat = (c, k = 1) => { const m = new THREE.LineBasicMaterial({ color: c === BLUE || c === BLUE_L ? FXB : c, transparent: true, opacity: 0, depthWrite: false, fog: false }); m.color.multiplyScalar(Math.min(k, 1.05)); return m; };

// ---- arrows: a shaft and a cone head along local +Y; len and alpha set per frame
function makeArrow(parent, c, r = .0032, head = .012, k = 1.7) {
  const g = new THREE.Group(); parent.add(g);
  const m = fxMat(c, k);
  const shaft = noAO(new THREE.Mesh(new THREE.CylinderGeometry(r, r, 1, 14, 1).translate(0, .5, 0), m)); g.add(shaft);
  const cone = noAO(new THREE.Mesh(new THREE.ConeGeometry(head, head * 2.4, 24).translate(0, head * 1.2, 0), m)); g.add(cone);
  g.userData = { m, shaft, cone, head };
  return g;
}
function setArrow(a, len, alpha, w = 1) {
  a.visible = alpha > .003 && len > .002;
  if (!a.visible) return;
  const { m, shaft, cone, head } = a.userData, hl = head * 2.4 * w;
  shaft.scale.set(w, Math.max(.0001, len - hl), w); cone.position.y = Math.max(0, len - hl); cone.scale.setScalar(w);
  m.opacity = clamp(alpha);
}
const THR = MOT.map((m) => { const a = makeArrow(m.G, BLUE); a.position.y = .045; return a; });
const WGT = makeArrow(scene, OFF, .0034, .013, 1.15); WGT.rotation.z = Math.PI;      // points down, placed at the CG each frame
const BIG = makeArrow(MOT[1].G, BLUE, .0042, .013, 1); BIG.position.y = .05;          // the single-motor thrust arrow (lift chapter)

// ---- airflow: streaks pulled down through each disc, contracting and swirling (instanced, one set per motor)
const FLOW_N = 42;
const flowG = new THREE.CylinderGeometry(.0005, .0005, 1, 5, 1, true);
const FLOW = MOT.map((m) => {
  const mt = fxMat(BLUE, 1, { blending: THREE.AdditiveBlending });
  const im = noAO(new THREE.InstancedMesh(flowG, mt, FLOW_N)); im.frustumCulled = false; m.G.add(im); return im;
});
function placeFlow(i, t, amt, speed = 1, reach = .42) {
  const im = FLOW[i]; im.visible = amt > .01; if (!im.visible) return;
  im.material.opacity = .6 * amt;
  const dir = MOT[i].dir;
  for (let k = 0; k < FLOW_N; k++) {
    const sp = (.55 + hash(k * 2.7) * .5) * speed;
    const ph = (t * sp * .9 + hash(k * 9.1 + i)) % 1;
    const r0 = .025 + Math.sqrt(hash(k * 4.3)) * .09, a0 = hash(k * 6.1) * Math.PI * 2;
    const r = r0 * (1 - .28 * smr(ph)), a = a0 + dir * ph * 1.4;
    const y = .02 - ph * reach;
    const len = (.025 + .05 * ph) * (.6 + .6 * speed) * Math.sin(Math.PI * Math.min(1, ph * 1.15));
    Q.setFromEuler(EU.set(.25 * dir * Math.sin(a), 0, .25 * dir * Math.cos(a)));
    M4.compose(V.set(Math.cos(a) * r, y, -Math.sin(a) * r), Q, V2.set(1, Math.max(.0001, len), 1));
    im.setMatrixAt(k, M4);
  }
  im.instanceMatrix.needsUpdate = true;
}

// ---- torque arcs: a tube arc with a head that draws on; CW blue, CCW white
const arcCurve = (R, a0, span, dir) => new THREE.CatmullRomCurve3(Array.from({ length: 49 }, (_, k) => { const a = a0 + dir * span * k / 48; return v3(Math.cos(a) * R, 0, -Math.sin(a) * R); }));
function makeArc(parent, R, a0, span, dir, c, r = .0022, k = 1.6) {
  const curve = arcCurve(R, a0, span, dir);
  const m = fxMat(c, k);
  const TS = 120, RS = 8;
  const tube = noAO(new THREE.Mesh(new THREE.TubeGeometry(curve, TS, r, RS, false), m));
  const head = noAO(new THREE.Mesh(new THREE.ConeGeometry(r * 3.4, r * 9, 18).translate(0, r * 4.5, 0), m));
  const g = new THREE.Group(); g.add(tube, head); parent.add(g);
  g.userData = { curve, m, tube, head, TS, RS };
  return g;
}
function setArc(a, prog, alpha) {
  a.visible = alpha > .003 && prog > .005; if (!a.visible) return;
  const { curve, m, tube, head, TS, RS } = a.userData;
  m.opacity = clamp(alpha);
  tube.geometry.setDrawRange(0, Math.floor(clamp(prog) * TS) * RS * 6);
  const u = clamp(prog);
  head.position.copy(curve.getPointAt(u));
  const tg = curve.getTangentAt(u); Q.setFromUnitVectors(V.set(0, 1, 0), tg); head.quaternion.copy(Q);
}
const ARC = MOT.map((m, i) => { const a = makeArc(m.G, .142, (i * 1.7) % 6.28, Math.PI * 1.45, m.dir, m.dir < 0 ? BLUE : OFF, .0021, m.dir < 0 ? 1.7 : 1.05); a.position.y = .034; return a; });
const BODYARC = makeArc(scene, .36, Math.PI * .15, Math.PI * 1.2, 1, OFF, .0034, 1.0);   // the body's reaction twist (CCW), placed at the drone

// ---- the "start position" ghost of the frame (twist demo) and the turn heading marks
const GHOST = new THREE.Group(); scene.add(GHOST);
{
  const pts = [];
  for (let i = 0; i < 4; i++) { pts.push(0, .006, 0, MP[i].x, .006, MP[i].z); const c = circlePts(.122, 48); for (let k = 0; k < 48; k++) { const [x1, z1] = c[k], [x2, z2] = c[(k + 1) % 48]; pts.push(MP[i].x + x1, .03, MP[i].z + z1, MP[i].x + x2, .03, MP[i].z + z2); } }
  const g = new THREE.BufferGeometry(); g.setAttribute("position", new THREE.Float32BufferAttribute(pts, 3));
  GHOST.add(new THREE.LineSegments(g, lineMat(OFF, .9)));
}
const HEADING = new THREE.Group(); scene.add(HEADING);   // a compass ring under the drone for the turn
{
  const pts = [], R = .34;
  for (let k = 0; k < 120; k++) { const a1 = k / 120 * Math.PI * 2, a2 = (k + 1) / 120 * Math.PI * 2; pts.push(Math.cos(a1) * R, 0, Math.sin(a1) * R, Math.cos(a2) * R, 0, Math.sin(a2) * R); }
  for (let k = 0; k < 72; k++) { const a = k / 72 * Math.PI * 2, l = k % 18 === 0 ? .04 : k % 6 === 0 ? .022 : .01; pts.push(Math.cos(a) * R, 0, Math.sin(a) * R, Math.cos(a) * (R - l), 0, Math.sin(a) * (R - l)); }
  const g = new THREE.BufferGeometry(); g.setAttribute("position", new THREE.Float32BufferAttribute(pts, 3));
  HEADING.add(new THREE.LineSegments(g, lineMat(OFF, .8)));
  const p2 = [0, 0, 0, 0, 0, -R * .92];
  const g2 = new THREE.BufferGeometry(); g2.setAttribute("position", new THREE.Float32BufferAttribute(p2, 3));
  const needle = new THREE.LineSegments(g2, lineMat(BLUE, 1.8)); HEADING.add(needle); HEADING.userData.needle = needle;
}

// ---- wing, rudder and flap ghosts (the "no wings" beat): blue wireframe outlines bolted to the drone, then gone
function outline(loops, c = BLUE, k = 1, r = .0011) {
  const grp = new THREE.Group(); DRONE.add(grp);
  const segs = [];
  for (const L of loops) for (let j = 0; j < L.length - 1; j++) {
    const a = v3(...L[j]), b = v3(...L[j + 1]), len = a.distanceTo(b);
    const g = new THREE.CylinderGeometry(r, r, len, 6, 1, true); g.translate(0, len / 2, 0);
    g.applyMatrix4(new THREE.Matrix4().compose(a, new THREE.Quaternion().setFromUnitVectors(v3(0, 1, 0), b.clone().sub(a).normalize()), v3(1, 1, 1)));
    segs.push(g);
  }
  grp.add(noAO(new THREE.Mesh(mergeGeometries(segs), fxMat(c, k))));
  // a faint fill for each closed loop (flat in its own plane)
  for (const L of loops) {
    if (L.length < 4 || L[0].join() !== L[L.length - 1].join()) continue;
    const P = L.slice(0, -1).map((p) => v3(...p));
    const n = P[1].clone().sub(P[0]).cross(P[2].clone().sub(P[0])).normalize();
    const ax = Math.abs(n.x) > .9 ? ["z", "y"] : ["x", "z"];
    const sh = new THREE.Shape(P.map((p) => new THREE.Vector2(p[ax[0]], p[ax[1]])));
    const g = new THREE.ShapeGeometry(sh); const pos = g.attributes.position;
    for (let i = 0; i < pos.count; i++) { const u = pos.getX(i), w = pos.getY(i); const q = P[0].clone(); q[ax[0]] = u; q[ax[1]] = w; pos.setXYZ(i, q.x, q.y, q.z); }
    const fm = fxMat(c, 1, { side: THREE.DoubleSide }); fm.userData.fill = true;
    grp.add(noAO(new THREE.Mesh(g, fm)));
  }
  return grp;
}
const GH_WING = outline([-1, 1].flatMap((s) => {
  const y = .02, root = [[s * .06, y, -.05], [s * .38, y, .0], [s * .38, y, .06], [s * .06, y, .07], [s * .06, y, -.05]];
  const ribs = [.14, .22, .3].map((x) => { const f = (x - .06) / .32; return [[s * x, y, -.05 + .05 * f], [s * x, y, .07 - .01 * f]]; });
  return [root, ...ribs, [[s * .06, y + .001, .01], [s * .38, y + .001, .03]]];
}));
const GH_RUDDER = outline([[[0, .035, .07], [0, .2, .2], [0, .2, .27], [0, .035, .24], [0, .035, .07]], [[0, .06, .21], [0, .19, .245]], [[0, .11, .14], [0, .11, .255]]]);
const GH_FLAP = outline([-1, 1].flatMap((s) => [[[s * .16, .021, .066], [s * .34, .021, .064], [s * .34, .021, .1], [s * .16, .021, .102], [s * .16, .021, .066]]]), BLUE_L, 2.2);
const GH_TAIL = outline([[[0, .03, .07], [0, .03, .3]], [[-.12, .03, .27], [.12, .03, .27], [.12, .03, .31], [-.12, .03, .31], [-.12, .03, .27]]], BLUE, 1.2);
const PROPRING = MOT.map((m) => { const c = circlePts(.123, 96).map(([x, z]) => [x, .028, z]); c.push(c[0]); const ls = new THREE.LineSegments(new THREE.BufferGeometry().setAttribute("position", new THREE.Float32BufferAttribute(c.flatMap((p, k) => k < c.length - 1 ? [...p, ...c[k + 1]] : []), 3)), lineMat(BLUE, 2)); m.G.add(ls); return ls; });

// ---- signal pulses: IMU -> MCU -> ribbon -> ESC -> each motor wire (beads with trails)
const PULSE_PATH = [];
{
  const imu = FC.userData.imu, mcu = FC.userData.mcu;
  for (let i = 0; i < 4; i++) {
    const w = WIREPATH[i].points;
    const pts = [v3(imu.x, imu.y + .0008, imu.z), v3(-.004, FC_Y + .0018, -.004), v3(mcu.x, mcu.y + .0006, mcu.z), v3(0, FC_Y + .0016, -.0125), v3(0, FC_Y + .002, -.0168), v3(0, FC_Y - .003, -.0195), v3(0, .028, -.021), v3(0, ESC_Y + .006, -.0205), v3(0, ESC_Y + .0014, -.012), v3(0, ESC_Y + .0012, 0).lerp(w[0], .6), ...w];
    PULSE_PATH.push(new THREE.CatmullRomCurve3(pts, false, "centripetal"));
  }
}
const BEAD_TRAIL = 9, BEAD_PER = 3;
const beadM = fxMat(BLUE_L, 2.6, { blending: THREE.AdditiveBlending });
const BEADS = noAO(new THREE.InstancedMesh(new THREE.SphereGeometry(.0016, 10, 8), beadM, 4 * BEAD_PER * BEAD_TRAIL)); BEADS.frustumCulled = false; DRONE.add(BEADS);
function placeBeads(t, amt, rate = 1.2) {
  BEADS.visible = amt > .01; if (!BEADS.visible) return;
  beadM.opacity = amt;
  let n = 0;
  for (let i = 0; i < 4; i++) for (let p = 0; p < BEAD_PER; p++) {
    const ph = (t * rate + p / BEAD_PER + i * .013) % 1;
    for (let k = 0; k < BEAD_TRAIL; k++) {
      const u = ph - k * .011;
      if (u < 0 || u > 1) { M4.makeScale(0, 0, 0); BEADS.setMatrixAt(n++, M4); continue; }
      const s = (1 - k / BEAD_TRAIL) * (1 - smr(clamp((u - .93) / .07)));
      M4.compose(PULSE_PATH[i].getPointAt(u), Q.identity(), V2.set(s, s, s)); BEADS.setMatrixAt(n++, M4);
    }
  }
  BEADS.instanceMatrix.needsUpdate = true;
}
// chip highlights: thin glowing frames around the IMU and the MCU
function chipFrame(c, w, y) {
  const g = new THREE.Group(); const m = fxMat(BLUE, 2.2);
  for (const [x, z, sx, sz] of [[0, -w / 2, w, .0004], [0, w / 2, w, .0004], [-w / 2, 0, .0004, w], [w / 2, 0, .0004, w]]) { const b = noAO(new THREE.Mesh(BOX(sx + .0004, .0003, sz + .0004), m)); b.position.set(x, 0, z); g.add(b); }
  g.position.set(c.x, y, c.z); FC.add(g); g.userData.m = m; return g;
}
const IMU_FR = chipFrame(FC.userData.imu, .0062, FC_Y + .0016);
const MCU_FR = chipFrame(FC.userData.mcu, .0138, FC_Y + .0024);
// the gyroscope gizmo: three axis rings over the IMU, they wobble with the drone
const GYRO = new THREE.Group(); FC.add(GYRO); GYRO.position.set(FC.userData.imu.x, FC_Y + .012, FC.userData.imu.z);
for (const [rx, rz] of [[0, 0], [Math.PI / 2, 0], [0, Math.PI / 2]]) {
  const c = circlePts(.0085, 72).map(([x, z]) => v3(x, 0, z).applyEuler(new THREE.Euler(rx, 0, rz)));
  const pts = []; for (let k = 0; k < 72; k++) pts.push(c[k].x, c[k].y, c[k].z, c[(k + 1) % 72].x, c[(k + 1) % 72].y, c[(k + 1) % 72].z);
  GYRO.add(new THREE.LineSegments(new THREE.BufferGeometry().setAttribute("position", new THREE.Float32BufferAttribute(pts, 3)), lineMat(BLUE, 2.2)));
}
const setLines = (o, a) => { o.visible = a > .003; o.traverse((c) => { if (c.material) c.material.opacity = clamp(a) * (c.material.userData.fill ? .14 : 1); }); };

// ---- dust motes: tiny specks hanging in the light around the drone; they drift in sim time (so they hang in slow
// motion) and read as soft bokeh in the macro shots
const MOTE_N = 560;
const moteM = glow(0xC9D6E4, { transparent: true, opacity: 0, blending: THREE.AdditiveBlending, depthWrite: false });
moteM.color.multiplyScalar(.8);
const MOTES = noAO(new THREE.InstancedMesh(new THREE.SphereGeometry(1, 8, 6), moteM, MOTE_N)); MOTES.frustumCulled = false; scene.add(MOTES);
const MOTE0 = Array.from({ length: MOTE_N }, (_, i) => [-.75 + hash(i * 1.31) * 2.4, .2 + hash(i * 2.17) * 2.3, ZW - 1.2 + hash(i * 3.71) * 7.4, .0007 + hash(i * 4.9) ** 3 * .0024, hash(i * 7.3) * 6.28]);
function placeMotes(st, amt) {
  MOTES.visible = amt > .01; if (!MOTES.visible) return;
  moteM.opacity = .6 * amt;
  const cp = camera.position;
  for (let i = 0; i < MOTE_N; i++) {
    const [x, y, z, s, ph] = MOTE0[i];
    V.set(x + .05 * Math.sin(st * .23 + ph) + .015 * Math.sin(st * .9 + ph * 3), y + .035 * Math.sin(st * .17 + ph * 1.7) - .003 * st, z + .05 * Math.cos(st * .19 + ph));
    const d = V.distanceTo(cp), k = s * clamp((d - .05) / .35) * (.75 + .25 * Math.sin(st * 2.1 + ph * 5));
    M4.compose(V, Q.identity(), V2.set(k, k, k)); MOTES.setMatrixAt(i, M4);
  }
  MOTES.instanceMatrix.needsUpdate = true;
}

// ---- the hold point (v2 story): a blue position-hold marker where the spec says the drone must stay, a dashed drop line
// to a ground cross, and a white drift line from the marker to the drone when a gust pushes it off
function tubes(segs, r, m) {
  const gs = segs.map(([a, b]) => {
    const len = a.distanceTo(b), g = new THREE.CylinderGeometry(r, r, len, 6, 1, true); g.translate(0, len / 2, 0);
    g.applyMatrix4(new THREE.Matrix4().compose(a, new THREE.Quaternion().setFromUnitVectors(v3(0, 1, 0), b.clone().sub(a).normalize()), v3(1, 1, 1)));
    return g;
  });
  return noAO(new THREE.Mesh(mergeGeometries(gs), m));
}
const HOLD = new THREE.Group(); scene.add(HOLD);
const holdM = fxMat(BLUE, 1.05), holdM2 = fxMat(BLUE, .8);
{
  const R = .36, segs = [], arc = (a0, a1, n = 10) => { for (let k = 0; k < n; k++) { const u0 = a0 + (a1 - a0) * k / n, u1 = a0 + (a1 - a0) * (k + 1) / n; segs.push([v3(Math.cos(u0) * R, 0, Math.sin(u0) * R), v3(Math.cos(u1) * R, 0, Math.sin(u1) * R)]); } };
  for (let q = 0; q < 4; q++) { const c = q * Math.PI / 2 + Math.PI / 4; arc(c - .5, c + .5); }          // four corner brackets of a ring
  for (let q = 0; q < 4; q++) { const a = q * Math.PI / 2; segs.push([v3(Math.cos(a) * (R + .03), 0, Math.sin(a) * (R + .03)), v3(Math.cos(a) * (R - .06), 0, Math.sin(a) * (R - .06))]); }
  segs.push([v3(-.035, 0, 0), v3(.035, 0, 0)], [v3(0, 0, -.035), v3(0, 0, .035)]);
  HOLD.add(tubes(segs, .0024, holdM));
  const H0 = HOLDP.y - .005, drop = []; for (let y = -.06; y > -H0 + .02; y -= .09) drop.push([v3(0, y, 0), v3(0, Math.max(-H0, y - .045), 0)]);
  drop.push([v3(-.14, -H0, 0), v3(.14, -H0, 0)], [v3(0, -H0, -.14), v3(0, -H0, .14)]);
  HOLD.add(tubes(drop, .0018, holdM2));
}
const DRIFT = noAO(new THREE.Mesh(new THREE.CylinderGeometry(.0026, .0026, 1, 6, 1, true).translate(0, .5, 0), fxMat(OFF, .95)));
scene.add(DRIFT);
const DRIFT_DOT = noAO(new THREE.Mesh(new THREE.SphereGeometry(.011, 16, 10), DRIFT.material)); scene.add(DRIFT_DOT);
function placeHold(p, d, a, da) {          // p: hold point, d: drone centre, a: marker alpha, da: drift line alpha
  HOLD.visible = a > .01; HOLD.position.copy(p); holdM.opacity = a; holdM2.opacity = a * .7;
  const len = p.distanceTo(d);
  DRIFT.visible = DRIFT_DOT.visible = da > .01 && len > .01;
  if (!DRIFT.visible) return;
  DRIFT.material.opacity = da; DRIFT.position.copy(p); DRIFT.scale.set(1, len, 1);
  DRIFT.quaternion.setFromUnitVectors(V.set(0, 1, 0), V2.copy(d).sub(p).normalize()); DRIFT_DOT.position.copy(d);
}

// ---------------------------------------------------------------- v3 scenario: the launch pad, the flight path with its two
// waypoints, the heading line off the nose, and water dripping off the wet steel
const PADG = new THREE.Group(); scene.add(PADG); PADG.position.copy(PAD);
{
  const slab = mesh(new RoundedBoxGeometry(.56, .012, .56, 2, .006), clay(0x24282D, { roughness: .8 }), 0, .006, 0, { parent: PADG });
  slab.castShadow = false;
  const ringM = fxMat(OFF, .6), segs = [], R = .19; ringM.opacity = .75;
  for (let k = 0; k < 48; k++) { const a0 = k / 48 * Math.PI * 2, a1 = (k + 1) / 48 * Math.PI * 2; segs.push([v3(Math.cos(a0) * R, .0135, Math.sin(a0) * R), v3(Math.cos(a1) * R, .0135, Math.sin(a1) * R)]); }
  segs.push([v3(-.07, .0135, 0), v3(.07, .0135, 0)], [v3(0, .0135, -.07), v3(0, .0135, .07)]);
  PADG.add(tubes(segs, .0032, ringM));
  const cs = [];                                                             // blue corner brackets
  for (const sx of [-1, 1]) for (const sz of [-1, 1]) { const c = v3(sx * .25, .0135, sz * .25); cs.push([c, v3(sx * .17, .0135, sz * .25)], [c, v3(sx * .25, .0135, sz * .17)]); }
  const cm = fxMat(BLUE, 1.05); cm.opacity = .9; PADG.add(tubes(cs, .0036, cm));
}
// the dashed flight path: up from the pad to waypoint 01, then along the bottom chord to the hold point (waypoint 02)
const PATHG = new THREE.Group(); scene.add(PATHG);
const pathM = fxMat(BLUE, .9), PATH_D = [];
{
  const legs = [[v3(PAD.x, .05, PAD.z), CLB], [CLB, HOLDP]];
  for (const [a, b] of legs) {
    const len = a.distanceTo(b), n = Math.floor(len / .085);
    for (let k = 0; k < n; k++) {
      const p0 = a.clone().lerp(b, k / n), p1 = a.clone().lerp(b, (k + .55) / n);
      const m = tubes([[p0, p1]], .0034, pathM); PATHG.add(m); PATH_D.push(m);
    }
  }
  for (const c of [CLB, HOLDP]) {                                            // waypoint diamonds
    const d = .055, P = [v3(d, 0, 0), v3(-d, 0, 0), v3(0, d * 1.3, 0), v3(0, -d * 1.3, 0), v3(0, 0, d), v3(0, 0, -d)];
    const e = [[0, 2], [0, 3], [1, 2], [1, 3], [4, 2], [4, 3], [5, 2], [5, 3], [0, 4], [4, 1], [1, 5], [5, 0]];
    const w = tubes(e.map(([i, j]) => [P[i].clone().add(c), P[j].clone().add(c)]), .0026, pathM); PATHG.add(w); w.userData.wp = true;
  }
}
function placePath(prog, a) {                    // prog: how much of the path is drawn (0..1), a: alpha
  PATHG.visible = a > .01; if (!PATHG.visible) return;
  pathM.opacity = .9 * a;
  const n = PATH_D.length;
  PATH_D.forEach((m, k) => { m.visible = k < prog * n; });
  PATHG.children.forEach((c) => { if (c.userData.wp) c.visible = prog > .98; });
}
// the heading line off the nose (drone-local, so it twists with the body): length 1, scaled to reach the target
const HDGL = new THREE.Group(); DRONE.add(HDGL);
{
  const segs = []; for (let z = -.14; z > -1; z -= .06) segs.push([v3(0, .004, z), v3(0, .004, Math.max(-1, z - .032))]);
  HDGL.add(tubes(segs, .0021, fxMat(BLUE, 1.0)));
}
function placeHdg(a, len) { HDGL.visible = a > .01; if (!HDGL.visible) return; HDGL.children[0].material.opacity = a; HDGL.scale.set(1, 1, len); }
// drips: water falling off the wet bottom chord (sim time, so they hang in the slow-motion hook)
const DRIP_N = 90;
const dripM = glow(0xD8E8FF, { transparent: true, opacity: 0, blending: THREE.AdditiveBlending, depthWrite: false });
const DRIPS = noAO(new THREE.InstancedMesh(new THREE.SphereGeometry(1, 8, 6), dripM, DRIP_N)); DRIPS.frustumCulled = false; scene.add(DRIPS);
const DRIP0 = Array.from({ length: DRIP_N }, (_, i) => [BR.XN + (hash(i * 3.3) < .7 ? .055 : -.055) + (hash(i * 9.1) - .5) * .02, ZW - 2.2 + hash(i * 1.7) * 7.5, 1.1 + hash(i * 5.9) * 1.6, hash(i * 2.3)]);
function placeDrips(st, amt) {
  DRIPS.visible = amt > .01; if (!DRIPS.visible) return;
  dripM.opacity = .55 * amt;
  const y0 = BR.YB - .085, g = 3.2;
  for (let i = 0; i < DRIP_N; i++) {
    const [x, z, per, ph] = DRIP0[i];
    const u = ((st / per + ph) % 1) * per, form = .45;
    let y = y0, sx = .0032, sy = .0042;
    if (u < form) { const f = u / form; sx = sy = .0034 * f + .0004; y = y0 - .002 * f; }
    else { const tf = u - form; y = y0 - .5 * g * tf * tf; const v = g * tf; sy = .0035 + Math.min(.05, v * .012); sx = .0026; if (y < .01) { sx = sy = 0; } }
    M4.compose(V.set(x, y, z), Q.identity(), V2.set(sx, sy, sx)); DRIPS.setMatrixAt(i, M4);
  }
  DRIPS.instanceMatrix.needsUpdate = true;
}

// ---------------------------------------------------------------- the film (v3 scenario): every state is a function of t, timed to
// the voiceover. After a storm the drone climbs from a pad beside a truss bridge, flies the bottom chord, turns to face one
// weld, rides out a gust and takes the photo.
const T = {
  s1: Ls("under") - .25, oneW: wordAt("hook", "one"), weld: wordAt("hook", "weld"),        // weld push-in -> under the bridge
  s2p: Ls("how") - .25, spin: wordAt("how", "drone") - .35,                                  // the drone on its pad spins up
  s2: Ls("req1") - .25, lift: wordAt("req1", "climb"), pushes: wordAt("push", "push"), double: wordAt("double", "double"), thrust: wordAt("double", "thrust"),
  s5: Ls("req2") - .3, twists: wordAt("req2", "steady"),
  cw: wordAt("cancel", "clockwise"), ccw: wordAt("cancel", "counter"), cancel: wordAt("twist", "cancel"),
  s7: Ls("req3") - .3, girder: wordAt("req3", "girder"), tilts: wordAt("tilt", "tilts") - .05,
  s8: Ls("back") - .25, dips: wordAt("back", "dips") - .08, carries: wordAt("back", "carries"), along: wordAt("back", "along"),
  s9: Ls("turn") - .3, speeds: wordAt("turn", "speed"), slows: wordAt("turn", "diagonal"), rotates: wordAt("turn", "turns"), face: wordAt("turn", "face"),
  s10: Ls("req4") - .3, gust: wordAt("req4", "gust"),                                       // the gust under the chord
  s11: wordAt("gyro", "feels") - .15,                                                       // cut into the flight controller
  wobble: wordAt("gyro", "wobble"), corrects: wordAt("gyro", "corrects"), motors: wordAt("gyro", "motors"), thousands: wordAt("gyro", "thousands"),
  vf: Ls("holds") - .3, holds: wordAt("holds", "holds"), shot: wordAt("holds", "shot"), sharp: wordAt("holds", "sharp"),   // the photo
  s12: Ls("four") - .3, one: wordAt("four", "one"),
  s13: Ls("zurel") - .35,
};
T.gyro = T.s11 + .3; T.ctrl = T.s11 + .1;
T.s4 = T.s5; T.weight = T.s5; T.hovers = T.s5;                                            // no hover beat
T.climb1 = T.s5 - .35;                                                                    // the climb ends at waypoint 01
T.go0 = T.tilts - .1; T.go1 = T.rotates - .3;                                             // the flight along the chord
const HOV = HOLDP;

// ---- slow motion: windows where the physical world (props, air, drips, dust, flight) runs slower than the voiceover.
// [start, ramp in, hold until, ramp out, speed]; the story beats stay on the voice, only the physics slows.
const SLOMO = [
  [-1, .01, 2.6, 1.2, .2],                                  // hook: the drips hang in the air, then fall
  [T.spin - .1, .3, T.s2 - .55, .45, .3],                   // the props spin up in slow motion
  [T.s8 + .85, .35, T.dips + .7, .55, .2],                  // forward flight: the nose dips in slow motion
  [T.gust - .4, .3, T.gust + 1.1, .6, .2],                   // the gust hits in slow motion, the recovery runs at real speed
  [T.s12 + .15, .45, T.s13 - .35, .45, .15],                // hero: four motors, one brain
];
function speedAt(t) { let s = 1; for (const [a, ri, b, ro, k] of SLOMO) { const w = ss(t, a, a + ri) * (1 - ss(t, b, b + ro)); s = Math.min(s, lerp(1, k, w)); } return s; }
const slowK = (t) => clamp((1 - speedAt(t)) / .8);
const HV = 5.6;                                   // hover prop speed on screen (rev/s; a "camera" speed, not the real rpm)

// ---- prop speed per motor (rev/s on screen) and the glows
function rate(i, t) {
  if (t < T.s2) return HV * ss(t, T.spin, T.spin + 1.5);                         // off on the pad, then the spin-up
  if (t < T.s4) return lerp(1.0, 2.0, ss(t, T.double, T.double + .7));            // lift: x2 on "double"
  if (t < T.cw) return i === 0 ? lerp(0, 3.2, ss(t, T.s5 + .1, T.s5 + .9)) : 0;   // one prop alone
  if (t < T.s7) {
    if (i === 0) return 3.2;
    if (i === 2) return lerp(0, 3.2, ss(t, T.cw, T.cw + .6));
    return lerp(0, 3.2, ss(t, T.ccw, T.ccw + .6));
  }
  if (t < T.s8) return HV;
  if (t < T.s9) return HV * (i >= 2 ? lerp(1, 1.35, ss(t, T.s8 + .2, T.s8 + 1)) : lerp(1, .85, ss(t, T.s8 + .2, T.s8 + 1)));
  if (t < T.s10) {
    const up = ss(t, T.speeds - .1, T.speeds + .6) * (1 - ss(t, T.rotates + 1.3, T.rotates + 2)), dn = ss(t, T.slows - .1, T.slows + .6) * (1 - ss(t, T.rotates + 1.3, T.rotates + 2));
    return HV * (i % 2 === 0 ? 1 + .38 * up : 1 - .3 * dn);
  }
  return HV;
}
const ANG_DT = 1 / 240, ANG = [[], [], [], []], SIM = [];
for (let i = 0; i < 4; i++) { let a = hash(i * 5.7) * 6.28; for (let k = 0; k <= Math.ceil(DUR / ANG_DT) + 2; k++) { ANG[i].push(a); a += rate(i, k * ANG_DT) * speedAt(k * ANG_DT) * Math.PI * 2 * ANG_DT; } }
{ let s = 0; for (let k = 0; k <= Math.ceil(DUR / ANG_DT) + 2; k++) { SIM.push(s); s += speedAt(k * ANG_DT) * ANG_DT; } }
const simT = (t) => { const f = Math.max(0, t) / ANG_DT, k = Math.min(SIM.length - 2, Math.floor(f)); return lerp(SIM[k], SIM[k + 1], f - k); };
const angleAt = (i, t) => { const f = t / ANG_DT, k = Math.min(ANG[i].length - 2, Math.floor(f)); return lerp(ANG[i][k], ANG[i][k + 1], f - k); };
const blurOf = (r) => clamp((r - .7) / 3.2);

// ---- the flight: climb, then along the chord, both eased in sim time (so slow motion slows the flight too)
const SL0 = simT(T.lift), SL1 = simT(T.climb1), SG0 = simT(T.go0), SG1 = simT(T.go1);
const TRAVEL = CLB.distanceTo(HOLDP), AMAX = 5.7735 * TRAVEL / ((SG1 - SG0) ** 2);
const travK = (st) => smr(clamp((st - SG0) / (SG1 - SG0)));

// ---- the drone's pose
function droneAt(t) {
  const st = simT(t), air = ss(t, T.lift - .05, T.lift + .6);
  const cy = smr(clamp((st - SL0) / (SL1 - SL0))), k = travK(st);
  const p = { x: lerp(CLB.x, HOLDP.x, k), y: lerp(GND, CLB.y, cy), z: lerp(CLB.z, HOLDP.z, k), yaw: 0, pitch: 0, roll: 0 };
  // wind and micro-corrections: tiny, always on once it flies (it holds still)
  const wn = air * .55;
  p.roll += wn * (.012 * Math.sin(st * 2.3) + .006 * Math.sin(st * 5.1 + 1));
  p.pitch += wn * (.008 * Math.sin(st * 1.7 + 2) + .004 * Math.sin(st * 4.3));
  p.y += wn * .006 * Math.sin(st * 1.3);
  p.x += wn * .004 * Math.sin(st * .9);
  // twist demo: the body turns against the one spinning prop, then the pairs cancel it
  if (t > T.s5 && t < T.s7) p.yaw = .55 * ss(t, T.s5 + .5, T.twists + 1.2) * (1 - ss(t, T.ccw + .2, T.cancel + .5));
  // forward flight: the pitch follows the acceleration (nose down to speed up, up to brake), plus the commanded tilt
  if (t > T.s7) {
    const h = .04, acc = TRAVEL * (travK(st + h) - 2 * travK(st) + travK(st - h)) / (h * h);
    p.pitch += -.24 * acc / AMAX - .06 * ss(t, T.tilts - .15, T.tilts + .4) * (1 - ss(t, T.dips, T.along));
  }
  // turn: yaw 90 degrees in place, to face the weld
  if (t > T.s9) p.yaw = Math.PI / 2 * ss(t, T.slows + .15, T.rotates + 1.1);
  // the gust (sim time, so the hit plays in slow motion): pushed toward the steel, leans back into it, pulled back onto the hold point
  if (t > T.s10 && t < T.s12) {
    const u = simT(t) - simT(T.gust);
    if (u > 0) {
      const kk = 2.1, push = u * kk * Math.exp(1 - u * kk);
      p.x -= .15 * push; p.y -= .022 * push;
      p.pitch += .2 * push + .06 * Math.sin(u * 11) * Math.exp(-u * 1.8);
      p.roll += .05 * Math.sin(u * 8 + 1) * Math.exp(-u * 1.6);
    }
  }
  // end: it backs away from the bridge and climbs out
  if (t > T.s13) { const u = t - T.s13; p.x += .2 * u * u; p.y += .13 * u * u; p.pitch += .07 * ss(t, T.s13, T.s13 + 1); }
  return p;
}

// ---- cameras: one function per shot -> {p: position, l: look-at, fov, f: focus distance, ap: aperture, ty: frame centre px}
const camKeys = (t, keys) => { const k = kf(t, keys); return { p: v3(k.x, k.y, k.z), l: v3(k.lx, k.ly, k.lz), fov: k.fov, ap: k.ap, ty: 960 }; };
const SHOTS = [
  [0, T.s1, (t, u, D) => camKeys(t, [     // hook: low and wide on the wet truss, a slow push in to one weld
    [0, { x: 1.55, y: .85, z: ZW - 2.9, lx: -.85, ly: 2.15, lz: ZW + .6, fov: 42, ap: .004 }],
    [T.oneW - .2, { x: .55, y: 1.42, z: ZW - 1.75, lx: -.86, ly: 2.0, lz: ZW + .15, fov: 35, ap: .008 }],
    [T.s1, { x: .4, y: 1.66, z: ZW - 1.55, lx: WELD.x, ly: WELD.y, lz: WELD.z, fov: 31, ap: .012 }],
  ])],
  [T.s1, T.s2p, (t, u, D) => {           // under the bridge: from behind the pad, the whole route draws in
    const k = smr(u);
    return { p: v3(lerp(.34, .3, k), lerp(.4, .48, k), PAD.z + lerp(2.3, 2.0, k)), l: v3(-.42, lerp(.82, .9, k), ZW + 1.9), fov: 50, ap: .003, ty: 1000 };
  }],
  [T.s2p, T.s2, (t, u, D) => {           // on the pad: low 3/4 front, push in while the props spin up
    const a = lerp(.78, .52, u), r = lerp(1.0, .8, smr(u));
    return { p: v3(D.x + Math.sin(a) * r, D.y + lerp(.09, .13, u), D.z - Math.cos(a) * r), l: v3(D.x, D.y + .01, D.z), fov: 36, ap: .01, ty: 1010 };
  }],
  [T.s2, T.s4, (t, u, D) => {            // climb: side view into one rotor, pull back as thrust grows (the world drops away)
    const m = DRONE.localToWorld(MP[1].clone());
    const k = kf(t, [[T.s2, { d: .44, h: .05, a: .55 }], [T.double, { d: .5, h: .06, a: .5 }], [T.thrust + .4, { d: .72, h: .08, a: .42 }], [T.s4, { d: .74, h: .08, a: .4 }]]);
    return { p: v3(m.x + Math.sin(k.a) * k.d, m.y + k.h, m.z - Math.cos(k.a) * k.d), l: v3(m.x, m.y + .02, m.z), fov: 36, ap: .02, ty: 1060 };
  }],
  [T.s4, T.s5, (t, u, D) => ({ p: v3(D.x + 2, D.y, D.z), l: D.clone(), fov: 34, ap: .004, ty: 960 })],   // (no hover beat)
  [T.s5, T.s7, (t, u, D) => {            // hold heading: high from the open side, the chord below on the left
    return { p: v3(D.x + lerp(.92, 1.0, u), D.y + lerp(2.28, 2.42, u), D.z + .32), l: v3(D.x, D.y, D.z - .04), fov: 34, ap: .003, ty: 930 };
  }],
  [T.s7, T.s8, (t, u, D) => {            // tilt: clean side profile against the truss
    return { p: v3(D.x + lerp(1.95, 1.8, u), D.y + .08, D.z + .05), l: v3(D.x, D.y + .02, D.z), fov: 32, ap: .004, ty: 950 };
  }],
  [T.s8, T.s9, (t, u, D) => {            // fly the girder: rear 3/4 chase, the chord slides by
    const a = lerp(2.25, 2.0, u);
    return { p: v3(D.x + Math.sin(a) * 1.75, D.y + .4, D.z - Math.cos(a) * 1.75), l: v3(D.x, D.y, D.z - .1), fov: 36, ap: .006, ty: 930 };
  }],
  [T.s9, T.s10, (t, u, D) => {           // turn to face the weld: high 3/4 from behind, the target beyond
    const l = D.clone().lerp(WELD, .35);
    return { p: v3(D.x + lerp(1.72, 1.52, u), D.y + lerp(.95, .84, u), D.z + lerp(1.32, 1.12, u)), l, fov: 38, ap: .004, ty: 880 };
  }],
  [T.s10, T.s11, (t, u, D) => {          // the gust: along the chord, locked on the hold point so the drift toward the steel reads
    const k = smr(u);
    return { p: v3(HOV.x + lerp(.42, .36, k), HOV.y + .1, HOV.z - lerp(1.65, 1.5, k)), l: v3(HOV.x - .2, HOV.y - .02, HOV.z + .1), fov: 38, ap: .005, ty: 980 };
  }],
  [T.s11, T.vf, (t, u, D) => {           // brain: dive onto the flight controller, orbit the IMU, then pull out along a motor wire
    const k = kf(t, [
      [T.s11, { x: .3, y: .26, z: -.44, lx: 0, ly: .04, lz: 0, fov: 36 }],
      [T.s11 + .9, { x: .07, y: .1, z: -.11, lx: -.002, ly: .043, lz: -.004, fov: 34 }],
      [T.wobble + .3, { x: -.02, y: .085, z: -.1, lx: -.007, ly: .043, lz: -.008, fov: 32 }],
      [T.corrects + .6, { x: -.08, y: .09, z: -.07, lx: -.004, ly: .042, lz: -.004, fov: 34 }],
      [T.thousands + .5, { x: -.3, y: .32, z: -.34, lx: -.06, ly: .02, lz: -.06, fov: 36 }],
      [T.vf, { x: -.5, y: .48, z: -.66, lx: 0, ly: 0, lz: 0, fov: 36 }],
    ]);
    const p = DRONE.localToWorld(v3(k.x, k.y, k.z)), l = DRONE.localToWorld(v3(k.lx, k.ly, k.lz));
    return { p, l, fov: k.fov, ap: .035, ty: 980 };
  }],
  [T.vf, T.s12, (t, u, D) => {           // the photo: through the drone's camera, settling, then the focus snaps onto the weld
    const p = DRONE.localToWorld(v3(0, .022, -.09)), sh = .006 * (1 - ss(t, T.vf, T.holds + .7));
    const l = v3(WELD.x, DBL.y1, ZW).add(v3(0, sh * Math.sin(t * 23), sh * Math.sin(t * 17 + 1) + .004));
    return { p, l, fov: 31, ap: .065, ty: 930, ff: lerp(.62, 1, ss(t, T.sharp - .3, T.sharp + .02)), vf: true };
  }],
  [T.s12, T.s13, (t, u, D) => {          // four motors, one brain: hero, slow orbit on the open side, the weld behind
    const a = lerp(1.3, 1.05, u), r = lerp(1.05, 1.2, u);
    return { p: v3(D.x + Math.sin(a) * r, D.y + .36, D.z - Math.cos(a) * r), l: v3(D.x - .05, D.y - .02, D.z), fov: 34, ap: lerp(.006, .013, slowK(t)), ty: 930 };
  }],
  [T.s13, DUR + 1, (t, u, D) => {        // end: low and wide; it backs away from the bridge and climbs out
    return { p: v3(HOV.x + 2.5, HOV.y - .5, HOV.z - 1.5), l: v3(HOV.x + .5, HOV.y + .45, HOV.z + .2), fov: 40, ap: .002, ty: 960 };
  }],
];
const SH = { GUST: 9, BRAIN: 10, VF: 11, HERO: 12, END: 13 };
function shotAt(t) { for (let i = SHOTS.length - 1; i >= 0; i--) if (t >= SHOTS[i][0]) return i; return 0; }

// ---- HTML labels pinned to 3D points (positions written each frame)
const LABELS = {};
document.querySelectorAll("[data-anchor]").forEach((el) => { LABELS[el.dataset.anchor] = el; });
function pin(id, worldP, a, dx = 0, dy = 0) {
  const el = LABELS[id]; if (!el) return;
  if (a < .01) { el.style.opacity = 0; return; }
  V.copy(worldP).project(camera);
  const x = (V.x * .5 + .5) * W, y = (-V.y * .5 + .5) * H;
  el.style.opacity = clamp(a).toFixed(3);
  el.style.transform = `translate(${(x + dx).toFixed(1)}px, ${(y + dy).toFixed(1)}px) translate(-50%, -50%)`;
}

// ---- one frame
function frame(t) {
  const P = droneAt(t); poseDrone(P);
  const D = DRONE.position;
  const si = shotAt(t), [s0, s1, fn] = SHOTS[si];
  const c = fn(t, clamp((t - s0) / (s1 - s0)), D);
  // polish: a short settle after each cut (the camera eases in), and a soft handheld drift
  const dist = c.p.distanceTo(c.l);
  if (si > 0 && si < SH.END && !c.vf) { const k = 1 - ss(t, s0, s0 + .55); c.p.sub(c.l).multiplyScalar(1 + .07 * k).add(c.l); }
  const hx = .6 * Math.sin(t * .73 + 1.1) + .4 * Math.sin(t * 1.37 + .3), hy = .6 * Math.sin(t * .61 + 2.2) + .4 * Math.sin(t * 1.13), hz = Math.sin(t * .53 + .7);
  const amp = (si === SH.BRAIN ? .0012 : c.vf ? 0 : .004) * dist;
  c.p.x += hx * amp; c.p.y += hy * amp; c.p.z += hz * amp * .6; c.l.x += hx * amp * .3; c.l.y += hy * amp * .3;
  camera.fov = c.fov; camera.position.copy(c.p); camera.up.set(0, 1, 0); camera.lookAt(c.l);
  camera.setViewOffset(W, H, 0, 960 - (c.ty ?? 960), W, H);
  camera.updateProjectionMatrix(); camera.updateMatrixWorld(true);
  // focus on the look-at point (the photo shot racks focus onto the weld)
  cocPass.uniforms.uF.value = c.p.distanceTo(c.l) * (c.ff || 1); cocPass.uniforms.uAp.value = c.ap;
  // lights follow the drone
  key.position.copy(D).add(V.set(-1.6, 3.2, 1.2)); key.target.position.copy(D);
  const rimA = si === SH.HERO ? lerp(-.55, .75, ss(t, T.s12, T.s13)) : 0;
  rim.position.copy(D).add(V.set(2.2, 1.0, -2.6).applyAxisAngle(V2.set(0, 1, 0), rimA)); rim.target.position.copy(D);
  rim.intensity = si === SH.HERO ? 2.3 : 1.6;
  fill.position.copy(D).add(V.set(2, -.6, 2)); fill.target.position.copy(D);

  // props
  for (let i = 0; i < 4; i++) {
    const r = rate(i, t);
    let glowK = 0, ringK = 0, ledK = t < T.spin ? .05 : .25;
    if (t > T.s8 && t < T.s9 && i >= 2) { glowK = ss(t, T.s8 + .1, T.s8 + .6); ringK = glowK; ledK = 1; }
    if (t > T.s9 && t < T.s10 && i % 2 === 0) { glowK = ss(t, T.speeds - .1, T.speeds + .4) * (1 - ss(t, T.rotates + 1.2, T.rotates + 1.8)); ringK = glowK; ledK = .25 + glowK; }
    if (t > T.motors - .4 && t < T.s13 + .6 && si !== SH.VF) { const g = ss(t, T.motors - .3 + i * .08, T.motors + .1 + i * .08) * (1 - ss(t, T.s13, T.s13 + .6)); ringK = Math.max(ringK, g); ledK = Math.max(ledK, .25 + g); glowK = Math.max(glowK, g * .6); }
    lookMotor(i, angleAt(i, t), blurOf(r * speedAt(t)), glowK, ringK, ledK);
  }

  // wind: on the bridge in the hook, behind the flight, and the gust
  const gustW = t > T.s10 && t < T.s11 ? ss(t, T.gust - .55, T.gust - .1) * (1 - ss(t, T.gust + 1.4, T.s11)) : 0;
  const wc = si <= 1 ? V3.set(-.2, 1.55, si === 0 ? ZW - .2 : ZW + 2.2) : D;
  placeWind(simT(t), (si === 0 ? .5 : si === 1 ? .85 : 0) + (t > T.s8 && t < T.s9 ? .7 * ss(t, T.carries - .4, T.carries + .3) : 0) + 1.5 * gustW, wc);

  // the scenario: the drips, the flight path (drawn under the bridge, then followed), the heading line, the hold point
  placeDrips(simT(t), (si === SH.BRAIN ? 0 : 1) * (1 - ss(t, T.s13, T.s13 + 1)));
  const pathA = si === 1 ? 1 : si >= 2 && si <= 8 ? (si === 3 ? .7 : .5) * (si === 8 ? 1 - ss(t, T.rotates - .2, T.rotates + .6) : 1) : 0;
  placePath(si === 1 ? ss(t, T.s1 + .35, Le("under") + .1) : 1, pathA);
  const hdgA = si === 5 ? ss(t, T.s5 + .2, T.s5 + .6) * (1 - ss(t, T.s7 - .35, T.s7)) * .95 : si === 8 ? ss(t, T.rotates, T.rotates + .5) * .95 : 0;
  placeHdg(hdgA, si === 8 ? Math.max(.2, D.distanceTo(WELD) - .06) : 1.2);
  const holdA = si === 8 ? .75 * ss(t, T.rotates + .2, T.face + .3) : si === SH.GUST ? .9 * ss(t, T.s10, T.s10 + .4) : 0;
  placeHold(HOV, D, holdA, si === SH.GUST ? .95 : 0);
  { const de = document.getElementById("v_drift"); if (de) { const v = Math.round(Math.hypot(D.x - HOV.x, D.z - HOV.z) * 100) + " CM"; if (de.textContent !== v) de.textContent = v; de.classList.toggle("on", t > T.gust + .2); } }

  // lift: airflow through the front-right rotor, the thrust arrow grows x4 on "four times the thrust"
  const liftOn = t > T.s2 - .1 && t < T.s4 + .1;
  for (let i = 0; i < 4; i++) {
    let amt = 0, sp = 1;
    if (liftOn && i === 1) { amt = ss(t, T.s2 + .1, T.pushes + .2); sp = lerp(.55, 1.15, ss(t, T.double, T.double + .7)); }
    if (t > T.s8 && t < T.s9 && i >= 2) { amt = .5 * ss(t, T.s8 + .2, T.s8 + .8); sp = 1.2; }
    placeFlow(i, simT(t), amt, sp, i === 1 && liftOn ? .5 : .36);
  }
  const big = ss(t, T.pushes - .1, T.pushes + .5), x4 = ss(t, T.thrust - .55, T.thrust + .35);
  setArrow(BIG, lerp(.035, .11, x4) * big, liftOn ? big : 0, lerp(.8, 1.1, x4));
  for (let i = 0; i < 4; i++) {
    let len = 0, a = 0;
    if (t > T.s7 && t < T.s9) { const f = t < T.s8 ? ss(t, T.tilts, T.tilts + .4) : 1; const fo = 1 - ss(t, T.s9 - .3, T.s9); a = f * fo * .95; len = (i >= 2 && t > T.s8 ? .19 : .13) * a; }
    setArrow(THR[i], len, a);
  }
  setArrow(WGT, 0, 0);

  // balance: the body arc and the start ghost (twist), then the paired arcs (cancel)
  const tw = t > T.s5 && t < T.s7;
  BODYARC.position.copy(D).add(V.set(0, .065, 0));
  setArc(BODYARC, ss(t, T.twists - .3, T.twists + .6), tw ? (1 - ss(t, T.cw - .2, T.cw + .2)) * .95 : 0);
  GHOST.position.copy(D); GHOST.rotation.y = 0;
  setLines(GHOST, tw ? .55 * ss(t, T.s5 + .5, T.s5 + 1) * (1 - ss(t, T.ccw + .4, T.cancel + .4)) : 0);
  for (let i = 0; i < 4; i++) {
    let p = 0, a = 0;
    if (tw) {
      if (i === 0) { p = ss(t, T.s5 + .3, T.s5 + 1.1); a = 1; }
      if (i === 2) { p = ss(t, T.cw - .1, T.cw + .6); a = 1; }
      if (i % 2 === 1) { p = ss(t, T.ccw - .1, T.ccw + .6); a = 1; }
      a *= 1 - ss(t, T.s7 - .35, T.s7);
    }
    ARC[i].rotation.y = -(t * 1.1) * MOT[i].dir * .25;
    setArc(ARC[i], p, a * .95);
  }
  for (const g of [GH_WING, GH_RUDDER, GH_TAIL, GH_FLAP]) setLines(g, 0);
  for (let i = 0; i < 4; i++) setLines(PROPRING[i], 0);

  // turn: the heading ring under the drone
  const tn = si === 8 ? ss(t, T.s9, T.s9 + .5) * (1 - ss(t, T.s10 - .3, T.s10)) : 0;
  HEADING.position.copy(D).add(V.set(0, -.15, 0)); HEADING.userData.needle.rotation.y = P.yaw;
  setLines(HEADING, tn * .9);

  // brain: chip frames, the gyro gizmo, pulses to the motors
  const br = si === SH.BRAIN;
  IMU_FR.userData.m.opacity = br ? ss(t, T.gyro - .3, T.gyro + .2) : 0;
  MCU_FR.userData.m.opacity = br ? ss(t, T.ctrl - .2, T.ctrl + .3) * (1 - ss(t, T.gyro, T.gyro + .5)) * .9 : 0;
  setLines(GYRO, br ? ss(t, T.gyro, T.gyro + .4) * (1 - ss(t, T.corrects + .6, T.corrects + 1.2)) : 0);
  GYRO.rotation.set(-P.pitch * 2, 0, -P.roll * 2);
  placeBeads(t, (br || si === SH.HERO) ? ss(t, T.corrects - .3, T.corrects + .3) * (1 - ss(t, T.s13, T.s13 + .5)) : 0, lerp(.8, 1.7, ss(t, T.corrects, T.thousands + .4)));
  glowL.position.copy(DRONE.localToWorld(v3(0, FC_Y + .02, 0))); glowL.intensity = br ? .02 * ss(t, T.ctrl - .2, T.ctrl + .3) : 0;

  // world, grade and the shutter flash on "sharp"
  TERR.children[0].material.opacity = .26 * (t > T.s13 ? 1 + .3 * ss(t, T.s13, T.s13 + 1) : 1);
  renderer.toneMappingExposure = si === SH.BRAIN ? .7 : 1;
  grade.uniforms.uTime.value = t;
  grade.uniforms.uVig.value = .32 + .14 * slowK(t) + (c.vf ? .12 : 0);
  placeMotes(simT(t), (c.vf ? .4 : 1) * (1 - ss(t, T.s13, T.s13 + 1)));
  grade.uniforms.uTop.value = .55;
  grade.uniforms.uDark.value = .6 * ss(t, T.s13 + .4, T.s13 + 1.4);
  grade.uniforms.uFlash.value = t > T.sharp ? .75 * Math.exp(-(t - T.sharp) * 9) : 0;

  // pinned labels
  const lbl = (id, p, a, dx, dy) => pin(id, p, a, dx, dy);
  for (let i = 0; i < 4; i++) {
    const a = tw ? (i === 0 ? ss(t, T.s5 + .6, T.s5 + 1) : i === 2 ? ss(t, T.cw, T.cw + .4) : ss(t, T.ccw, T.ccw + .4)) * (1 - ss(t, T.s7 - .35, T.s7)) : 0;
    lbl("rot" + i, DRONE.localToWorld(along(i, R_ARM + .07, .04)), a, i === 2 ? -235 : 0, i === 2 ? 75 : 0);   // the bottom label steps aside of the captions
  }
  lbl("imu", DRONE.localToWorld(FC.userData.imu.clone().add(V.set(0, .004, 0))), br ? ss(t, T.gyro, T.gyro + .3) * (1 - ss(t, T.thousands + .2, T.thousands + .6)) : 0, -150, -40);
  lbl("mcu", DRONE.localToWorld(FC.userData.mcu.clone().add(V.set(0, .004, 0))), br ? ss(t, T.ctrl, T.ctrl + .3) * (1 - ss(t, T.gyro - .1, T.gyro + .3)) : 0, 120, -70);
  const tgA = si === 0 ? ss(t, T.weld - .1, T.weld + .2) : si === 1 ? 1 - ss(t, T.s2p - .4, T.s2p) : si === 8 ? ss(t, T.face - .3, T.face + .1) * (1 - ss(t, T.s10 - .3, T.s10)) : 0;
  lbl("tgt", WELD, tgA);
  { const e = LABELS.tgt; if (e) e.classList.toggle("lock", si !== 0 || t > T.weld + .35); }
  lbl("lz", V3.copy(PAD).add(V.set(0, .02, 0)), si === 1 ? ss(t, T.s1 + .3, T.s1 + .7) * (1 - ss(t, T.s2p - .4, T.s2p)) : 0, 0, 46);
  lbl("wp2", HOV.clone().add(V.set(0, .09, 0)), si === 1 ? ss(t, Le("under") - .1, Le("under") + .3) * (1 - ss(t, T.s2p - .4, T.s2p)) : 0, 0, -40);
}

// ---------------------------------------------------------------- boot: textures after the fonts load, then render on every hf-seek
async function buildTextures() {
  try { await Promise.all(["600 40px 'IBM Plex Mono'", "500 40px 'IBM Plex Mono'", "700 40px 'Barlow Condensed'", "500 40px Barlow"].map((f) => document.fonts.load(f))); } catch (e) {}
  TEX.batt = cvs(1024, 252, (g, w, h) => {
    g.fillStyle = "#3A4047"; g.fillRect(0, 0, w, h);
    g.fillStyle = "#596069"; g.fillRect(0, 0, 18, h);
    g.font = "700 96px 'Barlow Condensed'"; g.fillStyle = "#D9DDE1"; g.fillText("LiPo 6S", 52, 118);
    g.font = "500 44px 'IBM Plex Mono'"; g.fillStyle = "#A9B0B7"; g.fillText("22.2V  5000mAh", 56, 192);
    g.font = "600 30px 'IBM Plex Mono'"; g.fillStyle = "#8FC4FF"; g.fillText("FLT-01", 760, 224);
    g.strokeStyle = "#A9B0B7"; g.lineWidth = 4; for (let k = 0; k < 6; k++) { g.strokeRect(640 + k * 58, 76, 44, 96); g.fillStyle = k < 5 ? "#A9B0B7" : "#3A4047"; g.fillRect(648 + k * 58, 84, 28, 80); }
  });
  for (const [m, k] of LATE) if (TEX[k]) { m.map = TEX[k]; m.needsUpdate = true; }
}
function renderAt(t) {
  t = clamp(t, 0, DUR);
  frame(t);
  composer.render();
}
const ready = (async () => {
  await buildTextures();
  scene.traverse((o) => { if (o.isMesh) o.frustumCulled = false; });
  renderer.compile(scene, camera);
  renderAt(window.__hfThreeTime || 0);
})();
window.__hf = window.__hf || {};
window.__hf.buildReady = window.__hf.buildReady || {};
window.__hf.buildReady["quad"] = ready;
window.addEventListener("hf-seek", (e) => renderAt(e.detail.time));
window.QUAD = { renderAt, camera, DRONE, T, frame };
