// ActEast v3: the 3D world. Two sets, both a pure function of film time t (seconds of the 174.1 s film):
//   MAP   a tabletop map of Asia on a blue grid: countries extruded from Natural Earth (India's official map), flags on
//         poles, ships on the sea lane, jets on arcs, a cyclone, real storm tracks (NOAA IBTrACS), a satellite, coastal
//         villages and shelters, the Act East arrow. Labels are red 3D pills that pop in over the scene.
//   HALL  the ASEAN-India summit: a ring table, twelve delegations with table flags, a flag row, the joint statement.
// Times outside the world's shots render black: the film shows its speaker or other 3D clips there.
import * as THREE from "three";
import { RoomEnvironment } from "three/addons/environments/RoomEnvironment.js";
import { RoundedBoxGeometry } from "three/addons/geometries/RoundedBoxGeometry.js";

// HyperFrames waits on this promise; the fonts load first so every canvas texture is drawn in Barlow Condensed
let _ready; window.__hf = window.__hf || {}; window.__hf.buildReady = window.__hf.buildReady || {}; window.__hf.buildReady.scene = new Promise((r) => { _ready = r; });
if (document.fonts) { await document.fonts.load('800 120px "Barlow Condensed"'); await document.fonts.load('600 60px "Barlow Condensed"'); await document.fonts.ready; }
const W = 1080, H = 1920, D2R = Math.PI / 180;
const M3 = window.MAP3D, GEO = window.GEO;
const [LON0, LAT0, KX] = M3.origin;
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const lerp = (a, b, x) => a + (b - a) * x;
const win = (t, a, b) => clamp((t - a) / (b - a));
const ease = (x) => 1 - Math.pow(1 - clamp(x), 3);
const easeIO = (x) => { x = clamp(x); return x < .5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2; };
const back = (x) => { x = clamp(x); const c1 = 1.9, c3 = c1 + 1; return 1 + c3 * Math.pow(x - 1, 3) + c1 * Math.pow(x - 1, 2); };
const seg = (t, a, b, fi = .35, fo = .25) => ease(win(t, a, a + fi)) * (1 - ease(win(t, b - fo, b)));
const G = (lat, lon, y = 0) => new THREE.Vector3((lon - LON0) * KX, y, -(lat - LAT0));
const C = (h) => new THREE.Color(h);
function rng(seed) { let a = seed >>> 0; return () => { a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }

// ---------------------------------------------------------------- renderer
const canvas = document.getElementById("gl");
const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, preserveDrawingBuffer: true });
renderer.setSize(W, H, false); renderer.setPixelRatio(1);
renderer.outputColorSpace = THREE.SRGBColorSpace; renderer.toneMapping = THREE.NeutralToneMapping; renderer.toneMappingExposure = 1.0;
renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap;
const scene = new THREE.Scene();
const camera = new THREE.PerspectiveCamera(34, W / H, .1, 900);
const pmrem = new THREE.PMREMGenerator(renderer);
scene.environment = pmrem.fromScene(new RoomEnvironment(), .04).texture;
const MAP = new THREE.Group(), HALL = new THREE.Group(), ARR = new THREE.Group(); scene.add(MAP, HALL, ARR);

const std = (col, o = {}) => new THREE.MeshStandardMaterial(Object.assign({ color: C(col), roughness: .55, metalness: 0 }, o));
const basic = (col, o = {}) => new THREE.MeshBasicMaterial(Object.assign({ color: C(col), toneMapped: false }, o));
function ctex(w, h, draw) {
  const c = document.createElement("canvas"); c.width = w; c.height = h; draw(c.getContext("2d"), w, h);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t;
}
function rrect(g, x, y, w, h, r) { g.beginPath(); g.moveTo(x + r, y); g.arcTo(x + w, y, x + w, y + h, r); g.arcTo(x + w, y + h, x, y + h, r); g.arcTo(x, y + h, x, y, r); g.arcTo(x, y, x + w, y, r); g.closePath(); }

// ================================================================= MAP
const SEA = 0x0a2a6a, SEA_LINE = "rgba(80,150,255,.42)", NEUTRAL = 0xd7dfea, NEUTRAL_S = 0x8193b0;
const TEAL = 0x16c2a3, TEAL_S = 0x0c7d6a, SAFF = 0xff9a2e, SAFF_S = 0xb5601a, RED = 0xe5322f, RED_S = 0x8f1c1a;
// sea floor: a blue grid, 1 unit cells, every fifth line brighter
const gridTex = ctex(512, 512, (g, w, h) => {
  g.fillStyle = "#0a2a6a"; g.fillRect(0, 0, w, h);
  for (let i = 0; i <= 5; i++) { const x = i * w / 5; g.strokeStyle = i % 5 === 0 ? "rgba(110,175,255,.62)" : SEA_LINE; g.lineWidth = i % 5 === 0 ? 5 : 2.2; g.beginPath(); g.moveTo(x, 0); g.lineTo(x, h); g.stroke(); g.beginPath(); g.moveTo(0, x); g.lineTo(w, x); g.stroke(); }
});
gridTex.wrapS = gridTex.wrapT = THREE.RepeatWrapping; gridTex.repeat.set(300 / 5, 240 / 5);
const floor = new THREE.Mesh(new THREE.PlaneGeometry(300, 240), std(0xffffff, { map: gridTex, roughness: .42, metalness: .05, envMapIntensity: .55 }));
floor.rotation.x = -Math.PI / 2; floor.position.set(0, -.01, -6); floor.receiveShadow = true; MAP.add(floor);
const sun = new THREE.DirectionalLight(0xfff3e2, 2.3); sun.castShadow = true; sun.shadow.mapSize.set(2048, 2048);
Object.assign(sun.shadow.camera, { left: -45, right: 45, top: 45, bottom: -45, near: 1, far: 260 }); sun.shadow.bias = -.0008; sun.shadow.normalBias = .03;
MAP.add(sun, sun.target);
const hemi = new THREE.HemisphereLight(0xbcd6ff, 0x0a1a3a, .9); MAP.add(hemi);
scene.fog = null;

// countries: one group each (slab scaled in y = its height), top + side materials, white border on top
const CN = {};
function ringPts(r) { const p = []; for (let i = 0; i < r.length; i += 2) p.push(new THREE.Vector2(r[i], r[i + 1])); return p; }
function slab(polys, top, side, lineOp = .85) {
  const shapes = [];
  for (const rings of polys) { const s = new THREE.Shape(ringPts(rings[0])); for (let k = 1; k < rings.length; k++) s.holes.push(new THREE.Path(ringPts(rings[k]))); shapes.push(s); }
  const geo = new THREE.ExtrudeGeometry(shapes, { depth: 1, bevelEnabled: false, curveSegments: 1 });
  geo.rotateX(-Math.PI / 2);
  const mt = std(top, { roughness: .5, envMapIntensity: .6 }), ms = std(side, { roughness: .6, envMapIntensity: .4 });
  const mesh = new THREE.Mesh(geo, [mt, ms]); mesh.castShadow = mesh.receiveShadow = true;
  const lp = [];
  for (const rings of polys) for (const r of rings) for (let i = 0; i < r.length; i += 2) { const j = (i + 2) % r.length; lp.push(r[i], 1.004, -r[i + 1], r[j], 1.004, -r[j + 1]); }
  const lg = new THREE.BufferGeometry(); lg.setAttribute("position", new THREE.Float32BufferAttribute(lp, 3));
  const line = new THREE.LineSegments(lg, new THREE.LineBasicMaterial({ color: 0xffffff, transparent: true, opacity: lineOp, toneMapped: false }));
  const grp = new THREE.Group(); grp.add(mesh, line);
  return { grp, mt, ms, line, mesh };
}
for (const [a3, polys] of Object.entries(M3.C)) { const s = slab(polys, NEUTRAL, NEUTRAL_S, .7); CN[a3] = s; MAP.add(s.grp); }
const ST = {};
for (const [k, polys] of Object.entries(M3.S)) { const s = slab(polys, RED, RED_S, .95); s.grp.visible = false; ST[k] = s; MAP.add(s.grp); }
const ASEAN = ["MMR", "THA", "LAO", "KHM", "VNM", "MYS", "SGP", "BRN", "IDN", "PHL", "TLS"];     // the order they rise in
const FLAGF = { MMR: "mm", THA: "th", LAO: "la", KHM: "kh", VNM: "vn", MYS: "my", SGP: "sg", BRN: "bn", IDN: "id", PHL: "ph", TLS: "tl", IND: "in", CHN: "cn" };

// flags on poles at the capitals (cloth waves; textures from the flag SVGs, loaded in ready())
const FLAGS = {};
function flagCloth(w = 1.5, h = 1) {
  const g = new THREE.PlaneGeometry(w, h, 16, 8); g.translate(w / 2, 0, 0);
  g.userData.base = Float32Array.from(g.attributes.position.array); return g;
}
function wave(g, t, k = 1, ph = 0) {
  const b = g.userData.base, p = g.attributes.position.array;
  for (let i = 0; i < p.length; i += 3) { const x = b[i], y = b[i + 1], u = x / 1.5; p[i] = x - .06 * u * k; p[i + 1] = y - .05 * u * u * k; p[i + 2] = Math.sin(x * 3.2 - t * 7 + ph + y * .8) * .13 * u * k + Math.sin(x * 6.1 - t * 11 + ph) * .03 * u * k; }
  g.attributes.position.needsUpdate = true; g.computeVertexNormals();
}
const poleMat = std(0xe8edf2, { metalness: .8, roughness: .25 }), knobMat = std(0xf2c14e, { metalness: .9, roughness: .3 });
function flagPole(code, scale = 1, cloth = [1.5, 1]) {
  const grp = new THREE.Group(), H_ = 3.2;
  const pole = new THREE.Mesh(new THREE.CylinderGeometry(.045, .06, H_, 10), poleMat); pole.position.y = H_ / 2; pole.castShadow = true;
  const knob = new THREE.Mesh(new THREE.SphereGeometry(.09, 12, 8), knobMat); knob.position.y = H_ + .05;
  const g = flagCloth(...cloth), m = new THREE.MeshStandardMaterial({ color: 0xffffff, side: THREE.DoubleSide, roughness: .75 });
  const cl = new THREE.Mesh(g, m); cl.position.set(.04, H_ - cloth[1] / 2 - .06, 0); cl.castShadow = true;
  const base = new THREE.Mesh(new THREE.CylinderGeometry(.22, .26, .1, 16), poleMat); base.position.y = .05;
  grp.add(pole, knob, cl, base); grp.scale.setScalar(scale); grp.userData = { cloth: cl, code, ph: Math.random() * 6 };
  return grp;
}
for (const a3 of [...ASEAN, "IND", "CHN"]) { const f = flagPole(FLAGF[a3]); f.visible = false; FLAGS[a3] = f; MAP.add(f); }

// ships: container ships and patrol ships, built from boxes (bow to +x), ~2 units long
const CONT = [0xc0392b, 0x2e6fb7, 0x1f9e89, 0xe67e22, 0x8e9aa6, 0xe8e2d0, 0x2f8f4e, 0xe0b62e, 0x6c3483].map((h) => std(h, { roughness: .6 }));
function hullShape(L, B) { const s = new THREE.Shape(); s.moveTo(-L / 2, -B / 2); s.lineTo(L * .28, -B / 2); s.quadraticCurveTo(L * .48, -B * .3, L / 2, 0); s.quadraticCurveTo(L * .48, B * .3, L * .28, B / 2); s.lineTo(-L / 2, B / 2); s.closePath(); return s; }
function hullMesh(L, B, h, col, y0 = 0) { const g = new THREE.ExtrudeGeometry(hullShape(L, B), { depth: h, bevelEnabled: false }); g.rotateX(-Math.PI / 2); const m = new THREE.Mesh(g, std(col, { roughness: .45, metalness: .2 })); m.position.y = y0; m.castShadow = true; return m; }
function containerShip(seed) {
  const R = rng(seed), grp = new THREE.Group(), L = 2.1, B = .42;
  grp.add(hullMesh(L, B, .07, 0x9b2a22, 0), hullMesh(L, B, .12, 0x15233a, .07));
  const box = new THREE.BoxGeometry(.16, .085, .19);
  for (let i = 0; i < 8; i++) for (let j = 0; j < 2; j++) for (let k = 0; k < 1 + Math.floor(R() * 3); k++) {
    const m = new THREE.Mesh(box, CONT[Math.floor(R() * CONT.length)]); m.position.set(-.62 + i * .17, .235 + k * .088, (j - .5) * .2); m.castShadow = true; grp.add(m);
  }
  const br = new THREE.Mesh(new RoundedBoxGeometry(.16, .3, .4, 2, .02), std(0xf3f4f6, { roughness: .4 })); br.position.set(-.86, .33, 0); br.castShadow = true;
  const win_ = new THREE.Mesh(new THREE.BoxGeometry(.165, .04, .41), std(0x1b2b3c, { roughness: .2, metalness: .6 })); win_.position.set(-.86, .43, 0);
  const fun = new THREE.Mesh(new THREE.CylinderGeometry(.05, .06, .16, 10), std(0xe0a224)); fun.position.set(-.96, .5, 0);
  grp.add(br, win_, fun); return grp;
}
function patrolShip(stripe) {
  const grp = new THREE.Group(), L = 1.7, B = .34;
  grp.add(hullMesh(L, B, .05, 0x2b2f36, 0), hullMesh(L, B, .12, 0xf2f4f6, .05));
  const s = new THREE.Mesh(new THREE.BoxGeometry(.5, .05, B * 1.02), std(stripe)); s.position.set(.25, .12, 0); grp.add(s);
  const sup = new THREE.Mesh(new RoundedBoxGeometry(.7, .2, .26, 2, .02), std(0xf2f4f6, { roughness: .4 })); sup.position.set(-.1, .27, 0); sup.castShadow = true;
  const brg = new THREE.Mesh(new RoundedBoxGeometry(.3, .14, .24, 2, .02), std(0xf2f4f6, { roughness: .4 })); brg.position.set(.05, .43, 0);
  const w = new THREE.Mesh(new THREE.BoxGeometry(.31, .04, .245), std(0x1b2b3c, { roughness: .2, metalness: .6 })); w.position.set(.05, .46, 0);
  const mast = new THREE.Mesh(new THREE.CylinderGeometry(.015, .02, .4, 6), std(0xdddddd)); mast.position.set(-.05, .65, 0);
  grp.add(sup, brg, w, mast); return grp;
}
const wakeTex = ctex(256, 64, (g, w, h) => { const gr = g.createLinearGradient(0, 0, w, 0); gr.addColorStop(0, "rgba(255,255,255,0)"); gr.addColorStop(.75, "rgba(220,240,255,.55)"); gr.addColorStop(1, "rgba(255,255,255,.95)"); g.fillStyle = gr; g.beginPath(); g.moveTo(0, 0); g.lineTo(w, h * .35); g.lineTo(w, h * .65); g.lineTo(0, h); g.closePath(); g.fill(); });
function wakeMesh(len = 3.2, wd = .8) { const m = new THREE.Mesh(new THREE.PlaneGeometry(len, wd), new THREE.MeshBasicMaterial({ map: wakeTex, transparent: true, depthWrite: false, toneMapped: false })); m.rotation.x = -Math.PI / 2; m.position.set(-len / 2 - .7, .012, 0); return m; }
// the sea lane: Indian Ocean -> Strait of Malacca -> South China Sea
const LANE_W = [[7.2, 68], [5.6, 80.4], [5.9, 90], [6.1, 95.0], [5.0, 98.2], [3.2, 100.6], [1.95, 102.5], [1.12, 103.75], [1.7, 104.9], [4.6, 107.3], [9.0, 110.9], [13.5, 113.7], [18.0, 116.3], [21.4, 118.6]];
const lane = new THREE.CatmullRomCurve3(LANE_W.map(([a, b]) => G(a, b, .03)), false, "centripetal");
const laneU = (lat, lon) => { const q = G(lat, lon, .03); let best = 0, bd = 1e9; for (let i = 0; i <= 400; i++) { const d = lane.getPoint(i / 400).distanceTo(q); if (d < bd) { bd = d; best = i / 400; } } return best; };
const U_MAL = laneU(3.2, 100.6), U_SCS = laneU(9.0, 110.9);
const laneTube = new THREE.Mesh(new THREE.TubeGeometry(lane, 400, .09, 8, false), basic(0xffc24a));
laneTube.position.y = .02; MAP.add(laneTube);
const laneN = laneTube.geometry.index.count;
const SHIPS = [0, 1, 2, 3, 4, 5].map((i) => { const s = containerShip(10 + i); s.add(wakeMesh()); s.visible = false; MAP.add(s); return s; });
const SHIP_U0 = [.05, .2, .36, .52, .7, .86];
function onLane(o, u, k = 1) { u = clamp(u, 0, .999); const p = lane.getPoint(u), q = lane.getPoint(Math.min(.9999, u + .002)); o.position.copy(p); o.position.y = .03; o.rotation.set(0, -Math.atan2(q.z - p.z, q.x - p.x), 0); o.scale.setScalar(k); }
// patrol ships for the dispute
const PAT = { ph: patrolShip(0x1f5fbf), vn: patrolShip(0x1f5fbf), cn1: patrolShip(0xd22c2c), cn2: patrolShip(0xd22c2c) };
Object.values(PAT).forEach((s) => { s.add(wakeMesh(2.4, .6)); s.visible = false; MAP.add(s); });
// coast guard ships for the recap / two-benefits shot
// jets on arcs (Delhi to the capitals)
function jet() {
  const grp = new THREE.Group(), white = std(0xf6f7f9, { roughness: .3, metalness: .3 });
  const body = new THREE.Mesh(new THREE.CapsuleGeometry(.11, 1.0, 6, 12), white); body.rotation.z = Math.PI / 2; body.castShadow = true;
  const wing = new THREE.Shape(); wing.moveTo(.1, 0); wing.lineTo(-.25, .85); wing.lineTo(-.42, .85); wing.lineTo(-.22, 0); wing.lineTo(-.42, -.85); wing.lineTo(-.25, -.85); wing.closePath();
  const wg = new THREE.ExtrudeGeometry(wing, { depth: .03, bevelEnabled: false }); wg.rotateX(-Math.PI / 2);
  const w = new THREE.Mesh(wg, white); w.castShadow = true;
  const tail = new THREE.Shape(); tail.moveTo(-.45, 0); tail.lineTo(-.68, .36); tail.lineTo(-.76, .36); tail.lineTo(-.66, 0); tail.closePath();
  const tg = new THREE.ExtrudeGeometry(tail, { depth: .02, bevelEnabled: false }); const tm = new THREE.Mesh(tg, std(0xff9933, { roughness: .4 })); tm.position.z = -.01;
  const hs = new THREE.Shape(); hs.moveTo(-.55, 0); hs.lineTo(-.72, .3); hs.lineTo(-.78, .3); hs.lineTo(-.7, 0); hs.lineTo(-.78, -.3); hs.lineTo(-.72, -.3); hs.closePath();
  const hg = new THREE.ExtrudeGeometry(hs, { depth: .02, bevelEnabled: false }); hg.rotateX(-Math.PI / 2);
  const eng = new THREE.CylinderGeometry(.05, .05, .2, 10); eng.rotateZ(Math.PI / 2);
  for (const z of [-.35, .35]) { const e = new THREE.Mesh(eng, std(0xb9c0c8, { metalness: .6, roughness: .3 })); e.position.set(-.05, -.05, z); grp.add(e); }
  grp.add(body, w, tm, new THREE.Mesh(hg, white));
  return grp;
}
const CAPS_TO = [["PHL", 14.6, 120.98], ["IDN", -6.2, 106.85], ["THA", 13.75, 100.5], ["VNM", 21.03, 105.85], ["MYS", 3.14, 101.69], ["SGP", 1.35, 103.82]];
const DELHI = [28.61, 77.21];
const ARCS = CAPS_TO.map(([, la, lo], i) => {
  const a = G(...DELHI, 1.2), b = G(la, lo, 1.2), m = a.clone().lerp(b, .5); m.y = 7 + i * .4;
  const curve = new THREE.QuadraticBezierCurve3(a, m, b);
  const tube = new THREE.Mesh(new THREE.TubeGeometry(curve, 80, .05, 6, false), basic(0xffffff, { transparent: true, opacity: .85 }));
  const j = jet(); j.visible = false; tube.visible = false; MAP.add(tube, j);
  return { curve, tube, j, n: tube.geometry.index.count };
});

// cyclone: three stacked spiral cloud discs (shader), a dark eye and a shadow on the sea
const CY_V = `varying vec2 vUv; void main(){ vUv = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position,1.); }`;
const CY_F = `uniform float uT, uA, uArms, uTw; varying vec2 vUv;
float h(vec2 p){ return fract(sin(dot(p, vec2(127.1,311.7))) * 43758.5453); }
float n(vec2 p){ vec2 i=floor(p), f=fract(p); f=f*f*(3.-2.*f); return mix(mix(h(i),h(i+vec2(1,0)),f.x), mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x), f.y); }
float fbm(vec2 p){ float s=0., a=.5; for(int i=0;i<5;i++){ s+=a*n(p); p*=2.03; a*=.5; } return s; }
void main(){ vec2 q = vUv*2.-1.; float r = length(q); if (r > 1.) discard; float a = atan(q.y,q.x);
  float sp = a*uArms + log(r+.02)*uTw + uT; float arms = .5+.5*sin(sp);
  float cl = fbm(vec2(cos(sp)*2.2+r*3., sin(sp)*2.2+r*2.) + uT*.15);
  float d = smoothstep(.05,.0,abs(r-.0)) ;
  float m = clamp(arms*.85 + cl*.75 - .45, 0., 1.) * smoothstep(1., .45, r) * smoothstep(.07, .2, r);
  float core = smoothstep(.32,.1,r) * smoothstep(.06,.14,r);
  m = max(m, core*.95);
  vec3 col = mix(vec3(.62,.68,.76), vec3(1.), clamp(cl*1.2 + arms*.3, 0., 1.));
  gl_FragColor = vec4(col, m*uA); }`;
function cyclone() {
  const grp = new THREE.Group(), discs = [];
  [[5.2, 1.6, 2, 5.5, 1], [3.9, 2.05, 2, 4.2, 1.35], [2.5, 2.45, 3, 3.2, 1.8]].forEach(([r, y, arms, tw, sp]) => {
    const m = new THREE.ShaderMaterial({ uniforms: { uT: { value: 0 }, uA: { value: 1 }, uArms: { value: arms }, uTw: { value: tw } }, vertexShader: CY_V, fragmentShader: CY_F, transparent: true, depthWrite: false });
    const d = new THREE.Mesh(new THREE.PlaneGeometry(2 * r, 2 * r), m); d.rotation.x = -Math.PI / 2; d.position.y = y; d.userData.sp = sp; grp.add(d); discs.push(d);
  });
  const shadow = new THREE.Mesh(new THREE.CircleGeometry(4.6, 48), new THREE.MeshBasicMaterial({ color: 0x000814, transparent: true, opacity: .32, depthWrite: false }));
  shadow.rotation.x = -Math.PI / 2; shadow.position.y = .03; grp.add(shadow);
  grp.userData = { discs, shadow }; grp.visible = false; MAP.add(grp);
  return grp;
}
function putCy(cy, p, s, a, t) {
  cy.visible = a > .01; if (!cy.visible) return;
  cy.position.copy(p); cy.scale.setScalar(s);
  cy.userData.discs.forEach((d) => { d.material.uniforms.uT.value = -t * 1.6 * d.userData.sp; d.material.uniforms.uA.value = a; d.rotation.z = t * .35 * d.userData.sp; });
  cy.userData.shadow.material.opacity = .32 * a;
}
const CY = cyclone(), CY2 = cyclone();

// storm tracks (NOAA IBTrACS): tubes, drawn over time
function track(pts, col, r = .07, y = 1.35) {
  const curve = new THREE.CatmullRomCurve3(pts.map(([a, b]) => G(a, b, y)), false, "centripetal");
  const m = new THREE.Mesh(new THREE.TubeGeometry(curve, Math.max(20, pts.length * 3), r, 6, false), basic(col, { transparent: true }));
  m.visible = false; MAP.add(m); return { m, n: m.geometry.index.count, curve };
}
const HERO = ["ap", "tn", "od", "wb"].map((k) => track(GEO.hero[k].p, 0xff4d3d, .09));
const WP = GEO.wp.map((w) => track(w.p, 0xff6a4d, .055, 1.25));
const drawTrack = (tr, p, a) => { tr.m.visible = a > .01 && p > .002; tr.m.geometry.setDrawRange(0, Math.floor(tr.n * clamp(p) / 6) * 6); tr.m.material.opacity = a; };

// satellite
const SAT = (() => {
  const grp = new THREE.Group();
  const gold = std(0xd8a833, { metalness: 1, roughness: .32 }), panelTex = ctex(256, 128, (g, w, h) => { g.fillStyle = "#16245e"; g.fillRect(0, 0, w, h); g.strokeStyle = "#5d7fd6"; g.lineWidth = 3; for (let x = 0; x <= w; x += 32) { g.beginPath(); g.moveTo(x, 0); g.lineTo(x, h); g.stroke(); } for (let y = 0; y <= h; y += 32) { g.beginPath(); g.moveTo(0, y); g.lineTo(w, y); g.stroke(); } });
  const body = new THREE.Mesh(new RoundedBoxGeometry(1.1, 1.1, 1.6, 3, .06), gold); body.castShadow = true;
  const pm = new THREE.MeshStandardMaterial({ map: panelTex, metalness: .6, roughness: .25 });
  for (const s of [-1, 1]) { const p = new THREE.Mesh(new THREE.BoxGeometry(3.4, .05, 1.1), pm); p.position.set(s * 2.45, 0, 0); p.castShadow = true; grp.add(p); const arm = new THREE.Mesh(new THREE.CylinderGeometry(.04, .04, .8, 8), std(0xcfd5dc, { metalness: .8, roughness: .3 })); arm.rotation.z = Math.PI / 2; arm.position.set(s * .75, 0, 0); grp.add(arm); }
  const dish = new THREE.Mesh(new THREE.SphereGeometry(.55, 24, 12, 0, Math.PI * 2, 0, Math.PI / 3.2), std(0xf2f2f2, { side: THREE.DoubleSide, roughness: .3, metalness: .3 })); dish.rotation.x = Math.PI; dish.position.y = -.95;
  const ant = new THREE.Mesh(new THREE.CylinderGeometry(.03, .03, .6, 6), std(0xdddddd)); ant.position.set(0, .7, .4);
  grp.add(body, dish, ant);
  const cone = new THREE.Mesh(new THREE.ConeGeometry(4.2, 1, 40, 1, true), new THREE.MeshBasicMaterial({ color: 0x6fe8ff, transparent: true, opacity: .18, side: THREE.DoubleSide, depthWrite: false, blending: THREE.AdditiveBlending, toneMapped: false }));
  cone.geometry.translate(0, -.5, 0);
  MAP.add(cone); grp.userData.cone = cone; grp.visible = false; cone.visible = false; MAP.add(grp);
  return grp;
})();

// coastal villages (Odisha, Andhra coast) and cyclone shelters inland, evacuation arrows
const VILL = [[19.27, 84.90], [19.80, 85.82], [20.28, 86.66], [20.80, 86.92], [21.50, 87.05], [16.45, 81.75], [17.05, 82.35], [17.7, 83.3], [18.3, 84.1], [15.9, 80.9]];
const SHEL = VILL.map(([la, lo], i) => [la + .55 + (i % 2) * .15, lo - .75 - (i % 3) * .1]);
const houseG = new THREE.BoxGeometry(.16, .12, .14), roofG = new THREE.ConeGeometry(.13, .1, 4); roofG.rotateY(Math.PI / 4);
const HOUSES = new THREE.InstancedMesh(houseG, std(0xf1e3c6), VILL.length * 7), ROOFS = new THREE.InstancedMesh(roofG, std(0xc0573a), VILL.length * 7);
HOUSES.castShadow = ROOFS.castShadow = true; MAP.add(HOUSES, ROOFS);
const HPOS = []; { const R = rng(5); VILL.forEach(([la, lo]) => { for (let k = 0; k < 7; k++) HPOS.push([la + (R() - .5) * .5, lo + (R() - .5) * .45 - .1, R() * 3]); }); }
const SHELTERS = SHEL.map(() => { const m = new THREE.Mesh(new THREE.SphereGeometry(.28, 20, 10, 0, Math.PI * 2, 0, Math.PI / 2), std(0xffffff, { roughness: .3 })); m.castShadow = true; m.visible = false; MAP.add(m); return m; });
const arrowShape = (() => { const s = new THREE.Shape(); s.moveTo(0, -.09); s.lineTo(.7, -.09); s.lineTo(.7, -.22); s.lineTo(1, 0); s.lineTo(.7, .22); s.lineTo(.7, .09); s.lineTo(0, .09); s.closePath(); return s; })();
const ARROWS = VILL.map(() => { const g = new THREE.ExtrudeGeometry(arrowShape, { depth: .06, bevelEnabled: false }); g.rotateX(-Math.PI / 2); const m = new THREE.Mesh(g, basic(0x2fe6b4)); m.visible = false; MAP.add(m); return m; });
// the Act East arrow
const ACT = (() => {
  const s = new THREE.Shape(); s.moveTo(0, -.55); s.lineTo(.84, -.55); s.lineTo(.84, -1.15); s.lineTo(1, 0); s.lineTo(.84, 1.15); s.lineTo(.84, .55); s.lineTo(0, .55); s.closePath();
  const g = new THREE.ExtrudeGeometry(s, { depth: .45, bevelEnabled: true, bevelSize: .06, bevelThickness: .06, bevelSegments: 2 }); g.rotateX(-Math.PI / 2);
  const m = new THREE.Mesh(g, std(0xff8a10, { roughness: .3, metalness: .05, emissive: C(0x7a3300) })); m.castShadow = true; m.visible = false; MAP.add(m); return m;
})();
// China's claim line: nine dashes (approximate), red bars
const DASH_AT = [[16.0, 109.5], [12.0, 110.3], [7.5, 108.3], [3.5, 112.3], [7.3, 115.5], [10.5, 118.3], [15.0, 119.2], [18.5, 120.0], [21.0, 121.5]];
const DASHES = DASH_AT.map(([la, lo], i) => {
  const nx = DASH_AT[Math.min(i + 1, 8)], pv = DASH_AT[Math.max(i - 1, 0)], a = G(...pv), b = G(...nx), ang = Math.atan2(b.z - a.z, b.x - a.x);
  const m = new THREE.Mesh(new RoundedBoxGeometry(1.3, .12, .2, 2, .05), std(RED, { emissive: C(0x550000), roughness: .4 }));
  m.position.copy(G(la, lo, .08)); m.rotation.y = -ang; m.castShadow = true; m.visible = false; MAP.add(m); return m;
});

// ================================================================= PILLS (3D labels: red, white text, pop in)
const PILLS = [];
function pillTex(text, style) {
  const fs = 150, padX = 70, hh = 232;
  const c0 = document.createElement("canvas").getContext("2d"); c0.font = `800 ${fs}px "Barlow Condensed"`;
  const tw = Math.ceil(c0.measureText(text).width + text.length * 4);
  const w = tw + padX * 2 + 24, h = hh + 40;
  const tex = ctex(w, h, (g) => {
    const bg = style === "white" ? ["#ffffff", "#e9edf2"] : style === "saff" ? ["#ffae4a", "#f08a1a"] : style === "teal" ? ["#27d3b4", "#10a58c"] : ["#f2403a", "#c81f1b"];
    g.shadowColor = "rgba(0,0,0,.45)"; g.shadowBlur = 22; g.shadowOffsetY = 10;
    const gr = g.createLinearGradient(0, 12, 0, hh); gr.addColorStop(0, bg[0]); gr.addColorStop(1, bg[1]);
    g.fillStyle = gr; rrect(g, 12, 8, w - 24, hh - 8, 46); g.fill();
    g.shadowColor = "transparent";
    g.lineWidth = 9; g.strokeStyle = style === "white" ? "#f2403a" : "rgba(255,255,255,.92)"; rrect(g, 20, 16, w - 40, hh - 24, 40); g.stroke();
    g.fillStyle = style === "white" ? "#d8231f" : "#ffffff"; g.font = `800 ${fs}px "Barlow Condensed"`; g.textBaseline = "middle"; g.textAlign = "center";
    if (g.letterSpacing !== undefined) g.letterSpacing = "4px";
    g.fillText(text, w / 2, hh / 2 + 6);
  });
  return { tex, aspect: w / h };
}
// p: {text, t0, t1, at: [lat, lon, y] or Vector3-fn, px: on-screen height, style, tilt}
function pill(o) {
  const { tex, aspect } = pillTex(o.text, o.style || "red");
  const m = new THREE.Mesh(new THREE.PlaneGeometry(aspect, 1), new THREE.MeshBasicMaterial({ map: tex, transparent: true, depthTest: false, depthWrite: false, toneMapped: false }));
  m.renderOrder = 100; m.visible = false; scene.add(m); o.m = m; o.px = (o.px || 92) * (o.world === "map" ? 1.22 : 1); o.tilt = o.tilt == null ? (PILLS.length % 2 ? -.12 : .1) : o.tilt; PILLS.push(o); return o;
}
const _v = new THREE.Vector3(), _q = new THREE.Quaternion(), _e = new THREE.Euler();
function pillsAt(t, world) {
  for (const o of PILLS) {
    const on = t >= o.t0 && t < o.t1 && o.world === world;
    o.m.visible = on; if (!on) continue;
    const pin = back(win(t, o.t0, o.t0 + .38)), pout = 1 - ease(win(t, o.t1 - .18, o.t1));
    const p = typeof o.at === "function" ? o.at(t) : Array.isArray(o.at) ? (o.world === "map" ? G(o.at[0], o.at[1], o.at[2] || 3) : new THREE.Vector3(...o.at)) : o.at;
    o.m.position.copy(p);
    const dist = camera.position.distanceTo(p), wh = 2 * dist * Math.tan(camera.fov * D2R / 2) * (o.px / H);
    o.m.scale.setScalar(Math.max(.001, wh * pin * pout));
    _e.set(.18 * (1 - pin) + Math.sin(t * 1.3 + o.t0) * .03, o.tilt + Math.sin(t * .9 + o.t0) * .04, o.tilt * .25);
    o.m.quaternion.copy(camera.quaternion).multiply(_q.setFromEuler(_e));
  }
}

// ================================================================= HALL
const hall = {}, TT = .78;                 // TT: table top height
(() => {
  const floorM = std(0x3a2416, { roughness: .28, metalness: .05 });
  const fl = new THREE.Mesh(new THREE.CircleGeometry(40, 64), floorM); fl.rotation.x = -Math.PI / 2; fl.receiveShadow = true; HALL.add(fl);
  const carpet = new THREE.Mesh(new THREE.CircleGeometry(8.2, 64), std(0x12275e, { roughness: .9 })); carpet.rotation.x = -Math.PI / 2; carpet.position.y = .005; carpet.receiveShadow = true; HALL.add(carpet);
  // back wall screen
  const scr = ctex(1600, 1000, (g, w, h) => {
    const gr = g.createLinearGradient(0, 0, w, h); gr.addColorStop(0, "#0b2a6a"); gr.addColorStop(1, "#143d8f"); g.fillStyle = gr; g.fillRect(0, 0, w, h);
    g.strokeStyle = "rgba(120,180,255,.25)"; g.lineWidth = 2; for (let i = 0; i < 40; i++) { g.beginPath(); g.arc(w * .82, h * 1.1, 120 + i * 38, Math.PI, Math.PI * 2); g.stroke(); }
    g.fillStyle = "#ffffff"; g.font = '800 250px "Barlow Condensed"'; const fsz = Math.min(250, 250 * (w * .84) / g.measureText("ASEAN–INDIA").width); g.font = `800 ${fsz}px "Barlow Condensed"`; g.textAlign = "center"; g.textBaseline = "middle"; g.fillText("ASEAN–INDIA", w / 2, h * .34); g.fillText("SUMMIT", w / 2, h * .62);
    g.fillStyle = "#ffb347"; g.fillRect(w / 2 - 220, h * .82, 440, 12);
  });
  const wall = new THREE.Mesh(new THREE.CylinderGeometry(19, 19, 10, 64, 1, true, -Math.PI * .28, Math.PI * .56), new THREE.MeshStandardMaterial({ color: 0x2a3445, side: THREE.BackSide, roughness: .8 }));
  wall.position.set(0, 5, 3); wall.rotation.y = Math.PI; HALL.add(wall);
  const screen = new THREE.Mesh(new THREE.PlaneGeometry(9.6, 6), new THREE.MeshBasicMaterial({ map: scr, toneMapped: false }));
  screen.position.set(0, 6.3, -14.6); HALL.add(screen);
  // ring table: wood top, white skirt, plants in the middle
  const ring = new THREE.Shape(); ring.absarc(0, 0, 5, 0, Math.PI * 2, false); const hole = new THREE.Path(); hole.absarc(0, 0, 3.6, 0, Math.PI * 2, true); ring.holes.push(hole);
  const tg = new THREE.ExtrudeGeometry(ring, { depth: .09, bevelEnabled: true, bevelSize: .03, bevelThickness: .03, curveSegments: 64 }); tg.rotateX(-Math.PI / 2);
  const top = new THREE.Mesh(tg, std(0x7a4a26, { roughness: .22, metalness: .05 })); top.position.y = TT - .09; top.castShadow = top.receiveShadow = true; HALL.add(top);
  for (const [r, s] of [[4.97, 1], [3.63, -1]]) { const sk = new THREE.Mesh(new THREE.CylinderGeometry(r, r, .74, 96, 1, true), std(0x1b3a7a, { side: s > 0 ? THREE.FrontSide : THREE.BackSide, roughness: .8 })); sk.scale.y = (TT - .12) / .74; sk.position.y = (TT - .12) / 2; HALL.add(sk); }
  const R = rng(3), leafs = [0x2e7a3a, 0x3a8c44, 0x276a33].map((c) => std(c, { roughness: .75 })), fl1 = std(0xf5b12e, { roughness: .55 }), fl2 = std(0xfdfdfb, { roughness: .55 }), fl3 = std(0xe8503a, { roughness: .55 });
  const hedge = new THREE.Mesh(new THREE.TorusGeometry(2.55, .5, 18, 96), leafs[1]); hedge.rotation.x = Math.PI / 2; hedge.scale.set(1, 1, .75); hedge.position.y = .36; hedge.castShadow = true; HALL.add(hedge);
  const bush = new THREE.IcosahedronGeometry(1, 2);
  for (let i = 0; i < 140; i++) { const a = R() * Math.PI * 2, r = 2.55 + (R() - .5) * .8, s_ = .16 + R() * .14, m = new THREE.Mesh(bush, leafs[i % 3]); m.scale.setScalar(s_); m.position.set(Math.cos(a) * r, .55 + R() * .2, Math.sin(a) * r); m.castShadow = true; HALL.add(m); }
  const fg_ = new THREE.SphereGeometry(1, 12, 8);
  for (let i = 0; i < 160; i++) { const a = R() * Math.PI * 2, r = 2.55 + (R() - .5) * .75, m = new THREE.Mesh(fg_, [fl1, fl2, fl3][i % 3]); m.scale.setScalar(.055 + R() * .03); m.position.set(Math.cos(a) * r, .72 + R() * .12, Math.sin(a) * r); HALL.add(m); }
  const pond = new THREE.Mesh(new THREE.CircleGeometry(2.05, 64), std(0x0b2350, { roughness: .08, metalness: .3 })); pond.rotation.x = -Math.PI / 2; pond.position.y = .02; HALL.add(pond);
  // lights
  const key = new THREE.SpotLight(0xffe2bd, 900, 60, .55, .5, 1.6); key.position.set(4, 18, 8); key.castShadow = true; key.shadow.mapSize.set(2048, 2048); key.shadow.bias = -.0005;
  const fill = new THREE.SpotLight(0xbcd2ff, 380, 60, .7, .7, 1.6); fill.position.set(-10, 14, -6);
  const amb = new THREE.HemisphereLight(0xfff1dd, 0x2a1a10, .55);
  HALL.add(key, key.target, fill, fill.target, amb);
  hall.key = key;
})();
// delegations: 12 seats round the ring; India at the front (seat 0, facing the back screen)
const SEATS = 12, SEAT_R = 5.42;
const NATIONS = [["IND", "INDIA"], ["PHL", "PHILIPPINES"], ["SGP", "SINGAPORE"], ["THA", "THAILAND"], ["TLS", "TIMOR-LESTE"], ["VNM", "VIET NAM"], ["BRN", "BRUNEI"], ["KHM", "CAMBODIA"], ["IDN", "INDONESIA"], ["LAO", "LAO PDR"], ["MYS", "MALAYSIA"], ["MMR", "MYANMAR"]];
const seatAng = (i) => Math.PI / 2 + i * Math.PI * 2 / SEATS;                    // seat 0 at +z (front)
const skinM = [0xc68a5e, 0xb97b52, 0xd9a47a, 0xa86b45, 0xe0b48c].map((c) => std(c, { roughness: .55 }));
function person(o) {
  // stylised seated figure, facing +z; seat top at y .48, table top at TT
  const g = new THREE.Group(), suit = std(o.suit, { roughness: .62 }), sk = skinM[o.skin % skinM.length];
  const legM = std(o.legs || o.suit, { roughness: .7 }), sleeveM = o.sleeve ? std(o.sleeve, { roughness: .7 }) : suit, hairM = std(o.hair, { roughness: .85 });
  const add = (m, x, y, z, par = g) => { m.position.set(x, y, z); m.castShadow = true; par.add(m); return m; };
  // torso: lathe profile (hips -> waist -> chest -> shoulders -> neck)
  const prof = [[.0, .5], [.19, .5], [.205, .56], [.19, .7], [.215, .86], [.235, .98], [.225, 1.06], [.17, 1.11], [.075, 1.14], [0, 1.145]].map(([r, y]) => new THREE.Vector2(r, y));
  const tg = new THREE.LatheGeometry(prof, 40); const torso = add(new THREE.Mesh(tg, suit), 0, 0, 0); torso.scale.z = .68;
  if (o.kurta) { // kurta collar band and the lower kurta peeking under the jacket
    const lk = new THREE.Mesh(new THREE.LatheGeometry([[.0, .47], [.215, .47], [.215, .6], [.0, .6]].map(([r, y]) => new THREE.Vector2(r, y)), 40), std(o.kurta, { roughness: .7 })); lk.scale.z = .7; g.add(lk);
  }
  // shirt V / tie or mandarin collar
  if (o.tie) { const v = new THREE.Mesh(new THREE.ConeGeometry(.07, .2, 3), std(0xf4f4f4)); v.rotation.x = Math.PI; v.scale.z = .25; add(v, 0, 1.03, .145); const tie = new THREE.Mesh(new RoundedBoxGeometry(.045, .2, .02, 2, .008), std(o.tie)); add(tie, 0, .96, .16); }
  if (o.kurta) { const col = new THREE.Mesh(new THREE.CylinderGeometry(.075, .085, .05, 24, 1, true), std(o.kurta, { side: THREE.DoubleSide })); add(col, 0, 1.15, 0);
    const btn = std(0xd9c27a, { metalness: .6, roughness: .3 }); for (let i = 0; i < 4; i++) add(new THREE.Mesh(new THREE.SphereGeometry(.011, 8, 6), btn), 0, 1.06 - i * .1, .162 - i * .004);
    const pk = new THREE.Mesh(new THREE.BoxGeometry(.08, .012, .01), std(0xf4efe0)); add(pk, -.1, .99, .158); }
  // neck, head, face
  add(new THREE.Mesh(new THREE.CylinderGeometry(.058, .066, .12, 16), sk), 0, 1.17, 0);
  const head = new THREE.Group(); head.position.set(0, 1.33, .01); g.add(head);
  const skull = new THREE.Mesh(new THREE.SphereGeometry(.142, 32, 24), sk); skull.scale.set(.9, 1.06, .97); add(skull, 0, 0, 0, head);
  const eyeM = std(0x1a1410, { roughness: .3 }), browM = std(o.brow || o.hair, { roughness: .9 });
  for (const s_ of [-1, 1]) {
    add(new THREE.Mesh(new THREE.SphereGeometry(.014, 12, 8), eyeM), s_ * .045, .02, .127, head);
    const br = new THREE.Mesh(new RoundedBoxGeometry(.05, .012, .014, 2, .005), browM); br.rotation.z = -s_ * .12; add(br, s_ * .047, .055, .124, head);
    const ear = new THREE.Mesh(new THREE.SphereGeometry(.03, 12, 8), sk); ear.scale.set(.5, 1, .8); add(ear, s_ * .128, .0, .0, head);
  }
  const nose = new THREE.Mesh(new THREE.SphereGeometry(.022, 12, 8), sk); nose.scale.set(.9, 1.1, 1); add(nose, 0, -.015, .138, head);
  // hair: cap pushed back to show a forehead
  const hair = new THREE.Mesh(new THREE.SphereGeometry(.152, 32, 16, 0, Math.PI * 2, 0, Math.PI * .5), hairM); hair.scale.set(.93, o.beard ? .8 : 1, 1.02); hair.rotation.x = o.beard ? -.72 : -.5; add(hair, 0, .015, -.01, head);
  if (o.beard) { const beardM = std(0xd9d6cf, { roughness: .95 }); // short white beard wrapping the jaw, plus moustache
    const bd = new THREE.Mesh(new THREE.SphereGeometry(.146, 32, 16, Math.PI / 2 - 1.25, 2.5, Math.PI * .62, Math.PI * .34), beardM); bd.scale.set(.92, 1.08, 1.0); add(bd, 0, 0, .008, head);
    const chin = new THREE.Mesh(new THREE.SphereGeometry(.09, 20, 14), beardM); chin.scale.set(1.15, .95, .8); add(chin, 0, -.088, .07, head);
    const mo = new THREE.Mesh(new THREE.CapsuleGeometry(.012, .055, 4, 8), beardM); mo.rotation.z = Math.PI / 2; add(mo, 0, -.047, .134, head);
  } else { const mouth = new THREE.Mesh(new RoundedBoxGeometry(.04, .008, .01, 2, .004), std(0x7a3a2a)); add(mouth, 0, -.055, .132, head); }
  // arms: shoulder ball, upper arm, forearm, hand
  const arm = (s_) => {
    const a = new THREE.Group(); a.position.set(s_ * .215, 1.06, 0);
    add(new THREE.Mesh(new THREE.SphereGeometry(.068, 16, 12), o.kurta ? sleeveM : suit), 0, 0, 0, a);
    add(new THREE.Mesh(new THREE.CapsuleGeometry(.058, .2, 4, 12), sleeveM), 0, -.14, 0, a);
    const lo = new THREE.Group(); lo.position.y = -.27;
    add(new THREE.Mesh(new THREE.CapsuleGeometry(.052, .19, 4, 12), sleeveM), 0, -.12, 0, lo);
    const hd = new THREE.Mesh(new THREE.SphereGeometry(.05, 14, 10), sk); hd.scale.set(.85, 1.1, .7); add(hd, 0, -.27, 0, lo);
    a.add(lo); a.userData.lo = lo; g.add(a); return a;
  };
  g.userData = { head, armL: arm(1), armR: arm(-1), hair };
  if (o.stand) {   // standing: lift the upper body, straight legs, no chair; a long kurta reaches the knees
    g.children.forEach((c) => { c.position.y += .42; });
    if (o.kurta) { const lk = new THREE.Mesh(new THREE.LatheGeometry([[0, .5], [.24, .5], [.215, .95], [0, .95]].map(([r, y]) => new THREE.Vector2(r, y)), 40), std(o.kurta, { roughness: .7 })); lk.scale.z = .72; lk.castShadow = true; g.add(lk); }
    for (const s_ of [-.1, .1]) {
      add(new THREE.Mesh(new THREE.CapsuleGeometry(.082, .34, 4, 12), legM), s_, .72, 0);
      add(new THREE.Mesh(new THREE.CapsuleGeometry(.068, .36, 4, 12), legM), s_, .3, 0);
      add(new THREE.Mesh(new RoundedBoxGeometry(.11, .07, .22, 2, .03), std(o.shoe || 0x15110e, { roughness: .35 })), s_, .035, .05);
    }
    return g;
  }
  // legs: thighs forward on the seat, shins down, shoes
  for (const s_ of [-.1, .1]) {
    const th = new THREE.Mesh(new THREE.CapsuleGeometry(.082, .34, 4, 12), legM); th.rotation.x = Math.PI / 2; add(th, s_, .56, .2);
    add(new THREE.Mesh(new THREE.CapsuleGeometry(.068, .36, 4, 12), legM), s_, .32, .43);
    add(new THREE.Mesh(new RoundedBoxGeometry(.11, .07, .22, 2, .03), std(o.shoe || 0x15110e, { roughness: .35 })), s_, .035, .48);
  }
  // chair
  const chair = new THREE.Group(), seatM = std(0x1a1a1f, { roughness: .4 });
  const back_ = new THREE.Mesh(new RoundedBoxGeometry(.56, .66, .09, 3, .04), seatM); back_.position.set(0, .88, -.27); back_.rotation.x = -.08; back_.castShadow = true;
  const sbox = new THREE.Mesh(new RoundedBoxGeometry(.58, .1, .52, 3, .04), seatM); sbox.position.set(0, .43, .02);
  const ped = new THREE.Mesh(new THREE.CylinderGeometry(.045, .045, .38, 10), std(0x8d939b, { metalness: .8, roughness: .3 })); ped.position.set(0, .2, .02);
  const foot = new THREE.Mesh(new THREE.CylinderGeometry(.3, .32, .04, 20), std(0x2a2c30, { metalness: .5, roughness: .4 })); foot.position.set(0, .02, .02);
  chair.add(back_, sbox, ped, foot); g.add(chair);
  return g;
}
const DELEG = NATIONS.map(([a3, name], i) => {
  const R = rng(40 + i);
  const india = a3 === "IND";
  const p = person(india ? { suit: 0x9a6a3a, sleeve: 0xf1ead8, kurta: 0xf1ead8, legs: 0xf1ead8, hair: 0xeeebe6, brow: 0xdedad2, beard: true, skin: 1, shoe: 0x3a2618 }
    : { suit: [0x1b2433, 0x23262c, 0x2e3a52, 0x3b3f46, 0x161a22][i % 5], tie: [0xb22a2a, 0x2a4fb2, 0x7a1f4f, 0x1f6a4a, 0xc49a2a][i % 5], hair: [0x141110, 0x221a14, 0x3a3a3a, 0x0e0c0b][i % 4], skin: i });
  const a = seatAng(i); p.position.set(Math.cos(a) * SEAT_R, 0, Math.sin(a) * SEAT_R); p.rotation.y = -a - Math.PI / 2;
  HALL.add(p);
  // table flag and name plate in front of the seat
  const tf = new THREE.Group(), stick = new THREE.Mesh(new THREE.CylinderGeometry(.012, .012, .55, 6), poleMat); stick.position.y = .27;
  const fg = flagCloth(.42, .28);
  const fm = new THREE.MeshStandardMaterial({ color: 0xffffff, side: THREE.DoubleSide, roughness: .7 }); const fcl = new THREE.Mesh(fg, fm); fcl.position.y = .42;
  const plateTex = ctex(512, 128, (g, w, h) => { g.fillStyle = "#f7f5ef"; g.fillRect(0, 0, w, h); g.fillStyle = "#13213f"; g.font = '800 64px "Barlow Condensed"'; g.textAlign = "center"; g.textBaseline = "middle"; g.fillText(name, w / 2, h / 2 + 3); });
  const plate = new THREE.Mesh(new THREE.BoxGeometry(.62, .16, .05), [std(0xf7f5ef), std(0xf7f5ef), std(0xf7f5ef), std(0xf7f5ef), new THREE.MeshStandardMaterial({ map: plateTex, roughness: .5 }), std(0xf7f5ef)]);
  plate.position.set(.5, .1, -.1); plate.rotation.x = -.25;
  tf.add(stick, fcl, plate); const ta = seatAng(i), tr = SEAT_R - .72; tf.position.set(Math.cos(ta) * tr + Math.cos(ta + 1.57) * .5, TT + .09, Math.sin(ta) * tr + Math.sin(ta + 1.57) * .5); tf.rotation.y = -ta - Math.PI / 2; HALL.add(tf);
  { // small table mic on the far side of the seat, leaning toward the speaker
    const mic = new THREE.Group(), mm = std(0x202020, { metalness: .6, roughness: .35 });
    const base = new THREE.Mesh(new THREE.CylinderGeometry(.05, .055, .02, 16), mm); base.position.y = .01;
    const st = new THREE.Mesh(new THREE.CylinderGeometry(.006, .006, .3, 6), mm); st.position.set(0, .14, .05); st.rotation.x = .35;
    const hd = new THREE.Mesh(new THREE.CapsuleGeometry(.012, .03, 4, 8), mm); hd.position.set(0, .28, .1); hd.rotation.x = .9;
    mic.add(base, st, hd); const mr = SEAT_R - .66;
    mic.position.set(Math.cos(ta) * mr + Math.cos(ta - 1.57) * .3, TT + .04, Math.sin(ta) * mr + Math.sin(ta - 1.57) * .3); mic.rotation.y = -ta + Math.PI / 2; HALL.add(mic);
  }
  return { a3, p, fm, fcl, tf, R };
});
// standing flag row behind (12 big flags on an arc)
const ROW = NATIONS.map(([a3], i) => { const f = flagPole(FLAGF[a3], 1.05, [1.5, 1]); const a = -Math.PI / 2 + (i - 5.5) * .085; f.position.set(Math.cos(a) * 15.2, 0, Math.sin(a) * 15.2 + 1); f.rotation.y = .35 - (i - 5.5) * .02; HALL.add(f); return f; });
// the joint statement on the table in front of India
const DOC = (() => {
  const tex = ctex(1024, 1400, (g, w, h) => {
    g.fillStyle = "#fbfaf6"; g.fillRect(0, 0, w, h); g.fillStyle = "#16243f"; g.textAlign = "center";
    g.font = '600 52px "Barlow Condensed"'; g.fillText("ASEAN – INDIA", w / 2, 140);
    g.font = '800 150px "Barlow Condensed"'; g.fillText("JOINT", w / 2, 330); g.fillText("STATEMENT", w / 2, 470);
    g.font = '600 56px "Barlow Condensed"'; g.fillText("on", w / 2, 570);
    g.fillStyle = "#c8201c"; g.font = '800 84px "Barlow Condensed"'; g.fillText("DISASTER MANAGEMENT", w / 2, 690); g.fillText("COOPERATION", w / 2, 790);
    g.fillStyle = "rgba(22,36,63,.28)"; for (let i = 0; i < 9; i++) g.fillRect(120, 880 + i * 44, (i % 3 === 2 ? 520 : 784), 16);
  });
  const m = new THREE.Mesh(new THREE.PlaneGeometry(.56, .766), new THREE.MeshStandardMaterial({ map: tex, roughness: .7 })); m.rotation.x = -Math.PI / 2;
  const stTex = ctex(512, 200, (g, w, h) => { g.strokeStyle = "#c8201c"; g.lineWidth = 16; rrect(g, 16, 16, w - 32, h - 32, 26); g.stroke(); g.fillStyle = "#c8201c"; g.font = '800 120px "Barlow Condensed"'; g.textAlign = "center"; g.textBaseline = "middle"; g.fillText("ADOPTED", w / 2, h / 2 + 6); });
  const st = new THREE.Mesh(new THREE.PlaneGeometry(.4, .156), new THREE.MeshBasicMaterial({ map: stTex, transparent: true, toneMapped: false })); st.rotation.x = -Math.PI / 2; st.position.set(.07, .004, .2); st.visible = false;
  const pen = new THREE.Mesh(new THREE.CylinderGeometry(.008, .008, .17, 8), std(0x0d0d0d, { metalness: .6, roughness: .25 })); pen.rotation.set(Math.PI / 2, 0, .6); pen.position.set(.33, .012, .1);
  const grp = new THREE.Group(); grp.add(m, st, pen); grp.position.set(0, TT + .095, 4.55); grp.rotation.y = Math.PI; HALL.add(grp); grp.userData.st = st; return grp;
})();

// ================================================================= ARRIVAL (the PM steps off the jet at the summit)
const ARRF = [];
const arr = (() => {
  const sunA = new THREE.DirectionalLight(0xfff0dc, 2.6); sunA.position.set(30, 40, 26); sunA.target.position.set(10, 0, 4); sunA.castShadow = true; sunA.shadow.mapSize.set(2048, 2048);
  Object.assign(sunA.shadow.camera, { left: -30, right: 30, top: 30, bottom: -30, near: 1, far: 120 }); sunA.shadow.bias = -.0006;
  ARR.add(sunA, sunA.target, new THREE.HemisphereLight(0xcfe4ff, 0x6b6157, 1.1));
  const tar = new THREE.Mesh(new THREE.PlaneGeometry(400, 400), std(0x6c727a, { roughness: .85 })); tar.rotation.x = -Math.PI / 2; tar.receiveShadow = true; ARR.add(tar);
  const line = new THREE.Mesh(new THREE.PlaneGeometry(200, .3), basic(0xf2c230)); line.rotation.x = -Math.PI / 2; line.position.set(0, .01, 9); ARR.add(line);
  // terminal and hills in the distance
  const term = new THREE.Mesh(new THREE.BoxGeometry(160, 14, 12), std(0xdfe4ea, { roughness: .6 })); term.position.set(10, 7, -70); ARR.add(term);
  const glass = new THREE.Mesh(new THREE.BoxGeometry(150, 5, .3), std(0x2b5d8a, { roughness: .1, metalness: .4 })); glass.position.set(10, 8, -63.9); ARR.add(glass);
  for (let i = 0; i < 7; i++) { const h = new THREE.Mesh(new THREE.SphereGeometry(40 + i * 6, 24, 12, 0, Math.PI * 2, 0, Math.PI / 2), std(0x5f8f6a, { roughness: 1 })); h.scale.y = .32; h.position.set(-160 + i * 60, 0, -150 - (i % 3) * 20); ARR.add(h); }
  // the jet: fuselage along x, door on the +z side
  const J = new THREE.Group(), white = std(0xf4f6f8, { roughness: .35 }), belly = std(0xc9ced5, { roughness: .4 }), navy = std(0x10245c, { roughness: .4 }), dark = std(0x0d1218, { roughness: .2, metalness: .3 });
  const R = 2.6, Lf = 46, fus = new THREE.Mesh(new THREE.CylinderGeometry(R, R, Lf, 48, 1, true), white); fus.rotation.z = Math.PI / 2; fus.castShadow = true; J.add(fus);
  const nose = new THREE.Mesh(new THREE.SphereGeometry(R, 40, 24, 0, Math.PI * 2, 0, Math.PI / 2), white); nose.rotation.z = -Math.PI / 2; nose.scale.y = 1.9; nose.position.x = Lf / 2; nose.castShadow = true; J.add(nose);
  const tailc = new THREE.Mesh(new THREE.ConeGeometry(R, 12, 48, 1, true), white); tailc.rotation.z = Math.PI / 2; tailc.position.set(-Lf / 2 - 6, .7, 0); tailc.scale.set(1, 1, 1); J.add(tailc);
  const cheat = new THREE.Mesh(new THREE.CylinderGeometry(R + .01, R + .01, Lf, 48, 1, true, Math.PI * .5 - .12, .1), navy); cheat.rotation.z = Math.PI / 2; J.add(cheat);
  const cheat2 = cheat.clone(); cheat2.rotation.x = Math.PI; J.add(cheat2);
  for (let i = 0; i < 30; i++) { const w = new THREE.Mesh(new RoundedBoxGeometry(.32, .46, .08, 2, .1), dark); w.position.set(-19 + i * 1.25, .55, R - .02); if (Math.abs(w.position.x - 15.2) > 1.2) J.add(w); }
  const wsh = new THREE.Mesh(new THREE.BoxGeometry(1.6, .5, 3.4), dark); wsh.position.set(Lf / 2 + 2.3, 1.15, 0); wsh.rotation.z = -.35; J.add(wsh);
  // open door with a lit interior, frame
  const door = new THREE.Mesh(new RoundedBoxGeometry(1.15, 2.0, .2, 3, .2), std(0x2a2017, { roughness: .9, emissive: C(0x3a2a18) })); door.position.set(15.2, .1, R - .04); J.add(door);
  const dfr = new THREE.Mesh(new RoundedBoxGeometry(1.35, 2.2, .12, 3, .25), std(0xbfc6cf, { metalness: .5, roughness: .3 })); dfr.position.set(15.2, .1, R - .1); J.add(dfr);
  // wing (behind, far side visible) and engine
  const wing = new THREE.Mesh(new THREE.BoxGeometry(12, .45, 34), white); wing.position.set(-2, -1.4, 0); wing.rotation.y = .38; wing.castShadow = true; J.add(wing);
  const eng = new THREE.Mesh(new THREE.CylinderGeometry(1.5, 1.3, 6, 32), std(0xdfe3e8, { roughness: .3, metalness: .2 })); eng.rotation.z = Math.PI / 2; eng.position.set(.5, -3.0, 9.5); eng.castShadow = true; J.add(eng);
  const engIn = new THREE.Mesh(new THREE.CircleGeometry(1.35, 32), dark); engIn.rotation.y = Math.PI / 2; engIn.position.set(3.51, -3.0, 9.5); J.add(engIn);
  // fin with the tricolour (saffron on top)
  const finS = new THREE.Shape(); finS.moveTo(0, 0); finS.lineTo(-7, 0); finS.lineTo(-10.5, 10); finS.lineTo(-6.8, 10); finS.closePath();
  const finM = new THREE.Mesh(new THREE.ExtrudeGeometry(finS, { depth: .4, bevelEnabled: false }), white); finM.position.set(-Lf / 2 + 3, 1.8, -.2); finM.castShadow = true; J.add(finM);
  [[3.0, 0xff9933], [1.9, 0xffffff], [.8, 0x138808]].forEach(([y, c]) => { for (const z of [.42, -.22]) { const b = new THREE.Mesh(new THREE.PlaneGeometry(4.3, 1.1), basic(c, { side: THREE.DoubleSide })); b.position.set(-Lf / 2 + 3 - 6.2 - (y - .8) * .36, 1.8 + 4 + y, z); b.rotation.y = z > 0 ? 0 : Math.PI; J.add(b); } });
  const gear = new THREE.Mesh(new THREE.CylinderGeometry(.6, .6, .5, 20), std(0x111111)); gear.rotation.x = Math.PI / 2; gear.position.set(19, -3.6, 0); J.add(gear);
  const strut = new THREE.Mesh(new THREE.CylinderGeometry(.12, .12, 1.6, 8), std(0x9aa0a8, { metalness: .7 })); strut.position.set(19, -2.6, 0); J.add(strut);
  J.position.set(0, 4.2, 0); ARR.add(J);
  // airstairs: platform at the door sill, steps down towards +z
  const S_ = new THREE.Group(), steel = std(0xe9ecef, { roughness: .4, metalness: .3 }), tread = std(0x3b3f45, { roughness: .8 });
  const sill = 4.2 + .1 - 1.0, n = 14, run = .42, rise = sill / n;
  const plat = new THREE.Mesh(new THREE.BoxGeometry(1.8, .12, 1.4), tread); plat.position.set(15.2, sill, R + .9); plat.castShadow = true; S_.add(plat);
  for (let i = 0; i < n; i++) { const st = new THREE.Mesh(new THREE.BoxGeometry(1.5, .08, run), tread); st.position.set(15.2, sill - (i + 1) * rise, R + 1.6 + i * run + run / 2); st.castShadow = true; S_.add(st); }
  for (const dx of [-.85, .85]) {
    const len = Math.hypot(n * run, sill), side = new THREE.Mesh(new THREE.BoxGeometry(.1, .5, len), steel); side.position.set(15.2 + dx, sill / 2 - .1, R + 1.6 + n * run / 2); side.rotation.x = Math.atan2(sill, n * run); side.castShadow = true; S_.add(side);
    const rail = new THREE.Mesh(new THREE.CylinderGeometry(.04, .04, len, 8), steel); rail.rotation.x = Math.PI / 2 + Math.atan2(sill, n * run); rail.position.set(15.2 + dx, sill / 2 + .9, R + 1.6 + n * run / 2); S_.add(rail);
    for (let k = 0; k < 4; k++) { const po = new THREE.Mesh(new THREE.CylinderGeometry(.035, .035, 1, 6), steel); po.position.set(15.2 + dx, sill - k * (sill / 4) + .45, R + 1.6 + k * (n * run / 4)); S_.add(po); }
  }
  const truck = new THREE.Mesh(new RoundedBoxGeometry(1.7, .9, 3.2, 3, .15), std(0xf2f2ee)); truck.position.set(15.2, .5, R + 1.6 + n * run * .35); truck.castShadow = true; S_.add(truck);
  ARR.add(S_);
  // red carpet from the stairs, the welcome line, two flags
  const carpet = new THREE.Mesh(new THREE.PlaneGeometry(1.6, 22), std(0xb5121b, { roughness: .9 })); carpet.rotation.x = -Math.PI / 2; carpet.position.set(15.2, .02, R + 1.6 + n * run + 11); carpet.receiveShadow = true; ARR.add(carpet);
  const party = [0, 1, 2, 3].map((i) => { const p = person({ stand: true, suit: [0x1b2433, 0x2e3a52, 0x23262c, 0x3b3f46][i], tie: [0xb22a2a, 0x2a4fb2, 0x1f6a4a, 0x7a1f4f][i], hair: [0x141110, 0x221a14, 0x3a3a3a, 0x0e0c0b][i], skin: i + 2 }); p.position.set(15.2 + (i % 2 ? 1.5 : -1.5), 0, R + 1.6 + n * run + 2 + (i >> 1) * 1.8); p.rotation.y = (i % 2 ? -1 : 1) * Math.PI / 2; p.scale.setScalar(1.6); ARR.add(p); return p; });
  for (const [a3, x] of [["IND", 10.6], ["PHL", 19.8]]) { const f = flagPole(FLAGF[a3], 1.7); f.position.set(x, 0, R + 1.6 + n * run + 6); ARR.add(f); ARRF.push(f); }
  // the PM at the top of the stairs (same figure as at the summit table)
  const pm = person({ stand: true, suit: 0x9a6a3a, sleeve: 0xf1ead8, kurta: 0xf1ead8, legs: 0xf1ead8, hair: 0xeeebe6, brow: 0xdedad2, beard: true, skin: 1, shoe: 0x3a2618 });
  pm.scale.setScalar(1.6); pm.position.set(15.2, sill + .06, R + .75); ARR.add(pm);
  return { pm, party, J };
})();

// ================================================================= camera paths
// map camera: [lat, lon, dist, pitch deg, yaw deg, fov]
function mapCam(c) {
  const T = G(c[0], c[1], 0), pr = c[3] * D2R, yr = (c[4] || 0) * D2R;
  camera.position.set(T.x + Math.sin(yr) * Math.cos(pr) * c[2], Math.sin(pr) * c[2], T.z + Math.cos(yr) * Math.cos(pr) * c[2]);
  camera.fov = c[5] || 34; camera.updateProjectionMatrix(); camera.up.set(0, 1, 0); camera.lookAt(T);
  sun.target.position.copy(T); sun.position.set(T.x - 30, 70, T.z + 35); sun.target.updateMatrixWorld();
  const s = clamp(c[2] * .55, 18, 60); Object.assign(sun.shadow.camera, { left: -s, right: s, top: s, bottom: -s }); sun.shadow.camera.updateProjectionMatrix();
}
function path(t, K) {
  if (t <= K[0][0]) return K[0][1];
  for (let i = 0; i < K.length - 1; i++) if (t < K[i + 1][0]) { const x = easeIO(win(t, K[i][0], K[i + 1][0])); return K[i][1].map((v, j) => lerp(v, K[i + 1][1][j], x)); }
  return K[K.length - 1][1];
}
// hall camera: position, target, fov
function hallCam(p, q, fov = 34) { camera.position.set(...p); camera.fov = fov; camera.updateProjectionMatrix(); camera.up.set(0, 1, 0); camera.lookAt(...q); }
const L3 = (a, b, x) => [lerp(a[0], b[0], x), lerp(a[1], b[1], x), lerp(a[2], b[2], x)];

// ================================================================= the film's world shots (absolute film time)
const RISE0 = 6.0, RSTEP = .58;
const S = [
  ["a_door", 2.6, 5.2], ["m_asean", 5.2, 15.45], ["m_money", 18.95, 25.1], ["h_partner", 25.1, 29.45], ["m_two", 32.8, 39.9], ["h_statement", 39.9, 46.3],
  ["m_bay", 46.3, 55.95], ["m_phvn", 60.4, 69.3], ["h_next", 69.3, 73.7], ["m_predict", 73.7, 78.8], ["m_prepare", 78.8, 82.3],
  ["m_evac", 85.95, 86.9], ["m_lane", 103.4, 112.85], ["m_scs", 115.65, 129.6], ["h_table", 129.6, 141.7], ["m_act", 141.7, 149.95], ["m_recap", 157.2, 168.45],
];
// pills (world shots only; the other stretches get their pills in the main page)
const P_ = (text, t0, t1, at, o = {}) => pill(Object.assign({ text, t0, t1, at, world: "map" }, o));
const PH_ = (text, t0, t1, at, o = {}) => pill(Object.assign({ text, t0, t1, at, world: "hall" }, o));
P_("ASEAN", 5.5, 8.0, [9, 110, 4.5], { px: 120 });
P_("ASSOCIATION OF SOUTHEAST ASIAN NATIONS", 8.0, 11.9, [11, 108, 5], { px: 62, style: "white" });
P_("11 NATIONS", 11.9, 13.55, [9, 110, 4.5], { px: 110 });
P_("INDIA", 13.75, 15.45, [23, 79, 4.2], { px: 104, style: "saff" });
P_("NOT A MEMBER", 14.3, 15.45, [19.5, 79, 3.2], { px: 84 });
P_("MEETINGS", 21.2, 23.3, [16, 100, 6.5], { px: 84, style: "white" });
P_("VISITS", 22.2, 23.3, [9, 110, 6.5], { px: 84, style: "white" });
P_("INDIA INVESTS TIME + MONEY", 23.3, 25.1, [14, 96, 7], { px: 86 });
PH_("COMPREHENSIVE STRATEGIC PARTNER", 26.4, 29.45, [0, 3.0, 4.6], { px: 70 });
PH_("INDIA + ASEAN · SINCE 2022", 28.2, 29.45, [0, 2.45, 4.6], { px: 62, style: "white" });
P_("01  INSIDE INDIA", 34.2, 36.6, [19, 84, 4.8], { px: 92, style: "saff" });
P_("02  WORLD STAGE", 36.3, 39.9, [13, 112, 4.8], { px: 92 });
PH_("PM MODI", 40.2, 42.9, [0, 1.64, 5.42], { px: 92, style: "saff" });
PH_("JOINT STATEMENT", 43.1, 46.3, [0, .92, 4.02], { px: 92 });
P_("BAY OF BENGAL", 46.5, 50.0, [12, 88, 3.4], { px: 100, style: "white" });
P_("CYCLONES", 48.4, 52.2, [16, 90, 5.4], { px: 104 });
P_("ANDHRA PRADESH", 52.3, 55.95, [16.2, 79.4, 3.4], { px: 74 });
P_("TAMIL NADU", 53.0, 55.95, [11.2, 78.6, 3.4], { px: 74 });
P_("ODISHA", 54.4, 55.95, [20.6, 84.4, 3.4], { px: 74 });
P_("WEST BENGAL", 55.3, 55.95, [23.6, 88.2, 3.4], { px: 74 });
P_("ASEAN NATIONS", 61.4, 62.5, [5, 108, 4.4], { px: 86, style: "teal" });
P_("PHILIPPINES", 62.3, 69.3, [13.5, 123.5, 4.2], { px: 82 });
P_("VIETNAM", 62.9, 69.3, [16.5, 106.3, 4.2], { px: 82 });
P_("MOST CYCLONES", 64.0, 66.4, [21, 114, 5.5], { px: 96, style: "white" });
P_("23 NAMED STORMS", 65.5, 69.3, [10.4, 123.5, 3.2], { px: 66, style: "white" });
P_("16 NAMED STORMS", 65.8, 69.3, [13.4, 106.5, 3.2], { px: 66, style: "white" });
P_("THEY KNOW HOW TO HANDLE THEM", 66.6, 69.3, [4.5, 114, 4.5], { px: 64 });
PH_("WHAT HAPPENS NEXT?", 71.7, 73.7, [0, 2.9, 0], { px: 96 });
P_("01  PREDICTION", 74.0, 78.8, [20.5, 92, 11.5], { px: 92 });
P_("EARLY WARNING", 75.6, 78.8, [13, 92, 3.2], { px: 74, style: "white" });
P_("02  PREPARATION", 78.9, 82.3, [21.5, 83, 4.4], { px: 92 });
P_("COASTAL VILLAGES", 80.9, 82.3, [18.2, 86.6, 2.6], { px: 70, style: "white" });
P_("EVACUATION", 86.0, 86.9, [19.6, 85.4, 2.8], { px: 86 });
P_("02  GEOPOLITICS", 103.6, 107.7, [16, 96, 7], { px: 100 });
P_("INDIAN OCEAN", 107.85, 109.7, [4.2, 84.5, 2.8], { px: 74, style: "white" });
P_("STRAIT OF MALACCA", 108.85, 110.7, [1.5, 99.6, 3.2], { px: 74, style: "white" });
P_("SOUTH CHINA SEA", 110.3, 112.85, [12, 113.6, 3.2], { px: 74, style: "white" });
P_("KEY TRADE ROUTE", 111.5, 112.85, [8, 100, 6.5], { px: 96 });
P_("ASEAN", 115.9, 118.3, [5, 112, 4.5], { px: 96, style: "teal" });
P_("CHINA", 120.0, 129.6, [27, 108, 4.6], { px: 100 });
P_("DISPUTES", 123.2, 125.3, [13.5, 116, 4.6], { px: 96, style: "white" });
P_("CHINA'S CLAIM", 125.4, 129.6, [14.5, 115.4, 4.6], { px: 92 });
P_("LINE IS APPROXIMATE", 126.2, 129.6, [11.6, 115.4, 3.3], { px: 50, style: "white" });
PH_("INDIA AT THE TABLE", 131.0, 134.0, [0, 1.66, 5.42], { px: 88, style: "saff" });
PH_("MIGHT", 134.1, 135.7, [0, 1.66, 5.42], { px: 104 });
PH_("INFLUENCE", 135.8, 137.5, [0, 1.66, 5.42], { px: 104 });
PH_("WHY THE SUMMIT MATTERS", 138.0, 141.7, [0, 4.4, -2], { px: 86 });
P_("ACT EAST POLICY", 143.6, 149.95, [21.5, 92, 5.2], { px: 100, style: "saff" });
P_("01  DISASTER MANAGEMENT · DONE", 145.4, 149.95, [16.5, 96, 4.2], { px: 62, style: "white" });
P_("02  MARITIME COOPERATION · PROPOSED", 147.5, 149.95, [12.8, 98, 4.2], { px: 62 });
P_("01  CYCLONE DATA + PREPARATION", 162.0, 164.5, [19.5, 90, 7.5], { px: 64, style: "saff" });
P_("02  INDO-PACIFIC PARTNERSHIP", 165.0, 168.45, [16, 113, 5.5], { px: 66 });

// ---------------------------------------------------------------- map state
function setSlab(s, h, top, side) { s.grp.scale.y = Math.max(.001, h); s.mt.color.copy(top); s.ms.color.copy(side); }
const cN = C(NEUTRAL), cNS = C(NEUTRAL_S), cT = C(TEAL), cTS = C(TEAL_S), cS = C(SAFF), cSS = C(SAFF_S), cR = C(RED), cRS = C(RED_S);
const mixc = (a, b, x) => a.clone().lerp(b, clamp(x));
const BASE_H = .28;
function aseanK(t, a3) { if (t < 15.6) { const i = ASEAN.indexOf(a3); return ease(win(t, RISE0 + i * RSTEP, RISE0 + i * RSTEP + .4)); } return 1; }
function mapState(t, shot) {
  const india = t < 13.6 ? 0 : ease(win(t, 13.7, 14.2)), china = shot === "m_scs" ? ease(win(t, 118.3, 119.1)) : 0;
  const phvn = shot === "m_phvn" ? ease(win(t, 62.2, 62.8)) : shot === "m_scs" ? ease(win(t, 121.6, 122.2)) : 0;
  const dimAsean = shot === "m_bay" || shot === "m_predict" || shot === "m_prepare" || shot === "m_evac" ? .35 : 0;
  for (const [a3, s] of Object.entries(CN)) {
    let h = BASE_H, top = cN, side = cNS;
    if (ASEAN.includes(a3)) {
      const k = aseanK(t, a3) * (1 - dimAsean), up = (a3 === "PHL" || a3 === "VNM") ? phvn : 0;
      h = BASE_H + .5 * k + .55 * up; top = mixc(cN, cT, k); side = mixc(cNS, cTS, k);
      if (shot === "m_phvn" && !(a3 === "PHL" || a3 === "VNM")) { top = mixc(top, cN, .45 * phvn); }
    } else if (a3 === "IND") { h = BASE_H + .7 * india; top = mixc(cN, cS, india); side = mixc(cNS, cSS, india); }
    else if (a3 === "CHN") { h = BASE_H + .55 * china; top = mixc(cN, cR, china); side = mixc(cNS, cRS, china); }
    setSlab(s, h, top, side);
  }
  // the four states, red, above India
  const ih = BASE_H + .7 * india, ST_T = { AP: 52.3, TN: 53.0, OD: 54.4, WB: 55.3 };
  for (const [k, s] of Object.entries(ST)) {
    const a = shot === "m_bay" ? ease(win(t, ST_T[k] + .1, ST_T[k] + .45)) : 0;
    s.grp.visible = a > .01; if (s.grp.visible) setSlab(s, ih + .3 * a + .002, cR, cRS);
  }
  // flags on capitals
  for (const [a3, f] of Object.entries(FLAGS)) {
    let a = 0;
    if (a3 === "IND") a = (shot === "m_asean" || shot === "m_money" || shot === "m_act" || shot === "m_recap") ? india : 0;
    else if (a3 === "CHN") a = shot === "m_scs" ? ease(win(t, 120.0, 120.4)) : 0;
    else if (shot === "m_asean") { const i = ASEAN.indexOf(a3); a = win(t, RISE0 + i * RSTEP + .15, RISE0 + i * RSTEP + .55); }
    else if (shot === "m_money" || shot === "m_recap") a = 1;
    else if (shot === "m_phvn") a = (a3 === "PHL" || a3 === "VNM") ? win(t, 62.2, 62.7) : 0;
    else if (shot === "m_scs") a = (a3 === "PHL" || a3 === "MYS" || a3 === "BRN" || a3 === "IDN") ? 1 : 0;
    f.visible = a > .01; if (!f.visible) continue;
    const c = M3.cap[a3], hgt = CN[a3].grp.scale.y;
    f.position.set(c[0], hgt, -c[1]); f.scale.setScalar(back(a) * 1.75); f.rotation.y = -.35;
    wave(f.userData.cloth.geometry, t, 1, f.userData.ph);
  }
}
function lanePlace(t, on) {
  SHIPS.forEach((s, i) => { s.visible = on; if (on) onLane(s, (SHIP_U0[i] + t * .006) % 1, 1.15); });
}

// ---------------------------------------------------------------- shots
function hideMapProps() {
  CY.visible = CY2.visible = false; HERO.forEach((h) => { h.m.visible = false; }); WP.forEach((w) => { w.m.visible = false; });
  SAT.visible = SAT.userData.cone.visible = false; HOUSES.visible = ROOFS.visible = false; SHELTERS.forEach((s) => { s.visible = false; }); ARROWS.forEach((a) => { a.visible = false; });
  ACT.visible = false; DASHES.forEach((d) => { d.visible = false; }); laneTube.visible = false; SHIPS.forEach((s) => { s.visible = false; });
  Object.values(PAT).forEach((p) => { p.visible = false; }); ARCS.forEach((a) => { a.j.visible = a.tube.visible = false; });
}
function villages(t, a, evac) {
  HOUSES.visible = ROOFS.visible = a > .01; if (!HOUSES.visible) return;
  const ih = CN.IND.grp.scale.y, m4 = new THREE.Matrix4(), q = new THREE.Quaternion(), sc = new THREE.Vector3();
  HPOS.forEach(([la, lo, r], i) => {
    const p = G(la, lo, ih), s = back(win(t * 1, 79.0 + (i % 9) * .08, 79.5 + (i % 9) * .08)) * a;
    q.setFromAxisAngle(new THREE.Vector3(0, 1, 0), r); sc.set(s, s, s);
    m4.compose(new THREE.Vector3(p.x, ih + .06 * s, p.z), q, sc); HOUSES.setMatrixAt(i, m4);
    m4.compose(new THREE.Vector3(p.x, ih + .17 * s, p.z), q, sc); ROOFS.setMatrixAt(i, m4);
  });
  HOUSES.instanceMatrix.needsUpdate = ROOFS.instanceMatrix.needsUpdate = true;
  SHEL.forEach((c, i) => { const m = SHELTERS[i]; m.visible = evac > .01; m.position.copy(G(c[0], c[1], ih)); m.scale.setScalar(back(evac)); });
  VILL.forEach((v, i) => {
    const m = ARROWS[i]; m.visible = evac > .01; if (!m.visible) return;
    const a_ = G(v[0], v[1], ih + .05), b = G(SHEL[i][0], SHEL[i][1], ih + .05), d = b.clone().sub(a_), L = d.length();
    const u = ((t * .9 + i * .13) % 1);
    m.position.copy(a_).addScaledVector(d, u * .7); m.rotation.y = -Math.atan2(d.z, d.x); m.scale.set(L * .32, 1, .9);
  });
}
const SHOT = {
  m_asean(t) {
    mapCam(path(t, [[5.2, [10, 108, 128, 62, 0, 33]], [13.4, [11, 106, 112, 56, -4, 33]], [14.6, [18, 92, 118, 56, -10, 33]], [15.45, [18.5, 90, 116, 56, -11, 33]]]));
  },
  m_money(t) {
    mapCam(path(t, [[18.95, [17, 92, 120, 52, -14, 33]], [25.1, [14, 97, 112, 50, -6, 33]]]));
    ARCS.forEach((a, i) => {
      const t0 = 19.15 + i * .55, p = easeIO(win(t, t0, t0 + 2.6));
      a.tube.visible = p > .01; a.tube.geometry.setDrawRange(0, Math.floor(a.n * p / 6) * 6);
      a.j.visible = p > .01 && p < .995; if (!a.j.visible) return;
      const pt = a.curve.getPoint(p), nx = a.curve.getPoint(Math.min(1, p + .01));
      a.j.position.copy(pt); a.j.lookAt(nx); a.j.rotateY(-Math.PI / 2); a.j.scale.setScalar(1.3);
    });
  },
  m_two(t) {
    mapCam(path(t, [[32.8, [17, 87, 88, 54, -8, 33]], [35.6, [16, 90, 92, 54, -6, 33]], [37.6, [12, 110, 96, 52, 4, 33]], [39.9, [12, 112, 92, 52, 6, 33]]]));
    putCy(CY, G(15.2, 88.5, 0), .85, seg(t, 32.8, 40.2, .4, .1), t);
    laneTube.visible = false; lanePlace(t, true);
  },
  m_bay(t) {
    mapCam(path(t, [[46.3, [12, 87, 70, 46, -6, 32]], [50.5, [14, 86, 66, 50, -10, 32]], [52.2, [17, 82, 74, 56, -14, 32]], [55.95, [18, 82, 70, 58, -16, 32]]]));
    const ca = ease(win(t, 47.6, 48.8)), u = easeIO(win(t, 49.6, 52.6));
    putCy(CY, G(lerp(11.2, 15.4, u), lerp(90.6, 85.6, u), 0), lerp(.35, 1, ease(win(t, 47.6, 50.2))), ca * (1 - .6 * ease(win(t, 52.4, 53.2))), t);
    const T0 = { ap: 52.3, tn: 53.0, od: 54.4, wb: 55.3 };
    ["ap", "tn", "od", "wb"].forEach((k, i) => drawTrack(HERO[i], ease(win(t, T0[k] - .9, T0[k] + .3)), 1));
  },
  m_phvn(t) {
    mapCam(path(t, [[60.4, [14, 105, 104, 54, -8, 33]], [63.5, [14, 114.5, 104, 54, 0, 33]], [69.3, [14, 116.5, 98, 56, 4, 33]]]));
    WP.forEach((w, i) => { const t0 = 63.9 + i * (3.0 / WP.length); drawTrack(w, ease(win(t, t0, t0 + 1.4)), .9); });
    putCy(CY2, G(17.5, 124, 0), .55, seg(t, 63.6, 69.6, .5, .1), t);
  },
  m_predict(t) {
    mapCam(path(t, [[73.7, [17, 89, 40, 22, -30, 38]], [76.2, [16.5, 89, 46, 30, -20, 38]], [78.8, [17, 87.5, 54, 40, -12, 36]]]));
    putCy(CY, G(14.6, 88.6, 0), 1, 1, t);
    SAT.visible = true; const sp = G(19.5, 91.5, 9.5 + Math.sin(t * .7) * .25); SAT.position.copy(sp); SAT.rotation.set(.25 + Math.sin(t * .4) * .05, t * .12 + .9, .15);
    const cone = SAT.userData.cone, tgt = G(14.6, 88.6, 0), d = tgt.clone().sub(sp); cone.visible = t > 74.2;
    cone.position.copy(sp); cone.scale.set(lerp(.2, 1, ease(win(t, 74.2, 75.0))), d.length() * ease(win(t, 74.2, 75.0)), lerp(.2, 1, ease(win(t, 74.2, 75.0))));
    cone.quaternion.setFromUnitVectors(new THREE.Vector3(0, -1, 0), d.clone().normalize()); cone.material.opacity = .14 + .05 * Math.sin(t * 6);
    drawTrack(HERO[2], ease(win(t, 75.5, 77.2)), 1);
  },
  m_prepare(t) {
    mapCam(path(t, [[78.8, [19.5, 84.5, 38, 40, -18, 36]], [82.3, [19.0, 85.8, 30, 34, -26, 36]]]));
    villages(t, 1, 0);
    putCy(CY, G(16.2, 89.4, 0), .75, .85, t);
  },
  m_evac(t) {
    mapCam(path(t, [[85.95, [19.4, 85.6, 28, 46, -14, 36]], [86.9, [19.4, 85.4, 26, 48, -12, 36]]]));
    villages(t + 10, 1, ease(win(t, 85.95, 86.3)));
    putCy(CY, G(17.6, 88.4, 0), .8, 1, t);
  },
  m_lane(t) {
    mapCam(path(t, [[103.4, [10, 99, 92, 64, -4, 34]], [106.4, [8, 100, 120, 58, 0, 34]], [107.8, [5, 90, 78, 46, -10, 34]], [108.85, [3, 99, 62, 44, -4, 34]],
      [110.3, [8, 108, 70, 46, 4, 34]], [112.85, [11, 108, 96, 50, 2, 34]]]));
    const lp = t < 108.85 ? lerp(0, U_MAL, win(t, 107.85, 108.85)) : t < 110.3 ? lerp(U_MAL, U_SCS, win(t, 108.85, 110.3)) : lerp(U_SCS, 1, ease(win(t, 110.3, 111.9)));
    laneTube.visible = lp > .002; laneTube.geometry.setDrawRange(0, Math.floor(laneN * lp / 6) * 6);
    SHIPS.forEach((s, i) => { const u = (SHIP_U0[i] + t * .006) % 1; s.visible = u < lp; if (s.visible) onLane(s, u, 1.15); });
  },
  m_scs(t) {
    mapCam(path(t, [[115.65, [10, 111, 86, 56, 0, 33]], [118.3, [16, 111, 104, 56, -4, 33]], [121.6, [15, 113, 74, 50, 2, 33]], [125.3, [13, 114, 72, 52, 0, 33]], [129.6, [13, 114.5, 80, 56, 2, 33]]]));
    laneTube.visible = true; laneTube.geometry.setDrawRange(0, laneN); lanePlace(t, true);
    const pa = ease(win(t, 121.7, 122.4));
    const place = (s, la, lo, ang, dx) => { s.visible = pa > .01; s.position.copy(G(la, lo, .03)); s.position.x += dx; s.rotation.y = ang; s.scale.setScalar(1.4 * back(pa)); };
    place(PAT.ph, 15.1, 119.0, Math.PI, -Math.sin(t * .5) * .2); place(PAT.cn1, 15.2, 116.9, 0, Math.sin(t * .5) * .2);
    place(PAT.vn, 16.6, 109.0, 0, Math.sin(t * .4) * .2); place(PAT.cn2, 16.4, 111.4, Math.PI, -Math.sin(t * .4) * .2);
    DASHES.forEach((d, i) => { const t0 = 125.35 + i * .22, a = back(win(t, t0, t0 + .35)); d.visible = a > .01; d.scale.set(a, a, a); });
  },
  m_act(t) {
    mapCam(path(t, [[141.7, [17, 88, 96, 58, -10, 33]], [149.95, [15, 96, 104, 56, -2, 33]]]));
    const a = ease(win(t, 143.6, 144.6)); ACT.visible = a > .01;
    const from = G(22, 80, 2.2), to = G(15.5, 104, 2.2), d = to.clone().sub(from);
    ACT.position.copy(from); ACT.rotation.y = -Math.atan2(d.z, d.x); ACT.scale.set(d.length() * a, 1.4, 2.0);
  },
  m_recap(t) {
    mapCam(path(t, [[157.2, [14, 98, 128, 60, -4, 33]], [161.3, [14, 98, 120, 58, -4, 33]], [162.6, [17, 89, 70, 48, -12, 33]], [164.5, [17, 90, 66, 48, -10, 33]], [165.9, [13, 112, 80, 50, 4, 33]], [168.45, [13, 112, 76, 50, 6, 33]]]));
    putCy(CY, G(15.4, 88.4, 0), .8, 1, t);
    laneTube.visible = true; laneTube.geometry.setDrawRange(0, laneN); lanePlace(t, true);
    SAT.visible = t > 161.3 && t < 165.5; if (SAT.visible) { const sp = G(19.5, 92.5, 9); SAT.position.copy(sp); SAT.rotation.set(.25, t * .12 + .9, .15); }
  },
  // ---------------- arrival
  a_door(t) {
    const k = easeIO(win(t, 2.6, 5.2));
    camera.position.set(...L3([16.6, 4.4, 31], [16.1, 4.6, 25.5], k)); camera.fov = 30; camera.updateProjectionMatrix(); camera.up.set(0, 1, 0); camera.lookAt(...L3([15.2, 4.2, 4], [15.2, 4.5, 3.6], k));
    const u = arr.pm.userData, w = win(t, 2.75, 3.15);
    u.armR.rotation.set(0, 0, lerp(-.15, -2.55, ease(w))); u.armR.userData.lo.rotation.set(0, 0, w > .5 ? -.25 + Math.sin(t * 9) * .35 : 0);
    u.armL.rotation.set(.1, 0, .12); u.armL.userData.lo.rotation.set(-.2, 0, 0); u.head.rotation.set(-.08, Math.sin(t * .8) * .15 - .1, 0);
    arr.party.forEach((p, i) => { const q = p.userData; q.armL.rotation.set(.05, 0, .1); q.armR.rotation.set(.05, 0, -.1); q.armL.userData.lo.rotation.set(-.3, 0, 0); q.armR.userData.lo.rotation.set(-.3, 0, 0); q.head.rotation.set(-.1, (i % 2 ? 1 : -1) * .9, 0); });
    ARRF.forEach((f, i) => wave(f.userData.cloth.geometry, t, 1, i));
  },
  // ---------------- hall
  h_partner(t) {
    const k = easeIO(win(t, 25.1, 29.45));
    hallCam(L3([0, 13, 19], [0, 7.5, 14], k), [0, .8, 0], 36);
    people(t, -1);
  },
  h_statement(t) {
    if (t < 42.9) { const k = easeIO(win(t, 39.9, 42.9)); hallCam(L3([-1.05, 1.55, 2.7], [-.5, 1.45, 3.2], k), [-.08, 1.13, 5.42], 30); }
    else { const k = easeIO(win(t, 42.9, 46.3)); hallCam(L3([.05, 2.45, 3.2], [.02, 2.2, 3.45], k), [-.03, .87, 4.5], 34); }
    people(t, 0);
    DOC.userData.st.visible = t > 43.12; const s = DOC.userData.st; if (s.visible) { const a = ease(win(t, 43.12, 43.32)); s.scale.setScalar(lerp(2.2, 1, a)); s.material.opacity = a; }
  },
  h_next(t) {
    const k = t * .06; hallCam([Math.sin(k) * 9, 15, Math.cos(k) * 9], [0, .6, 0], 40);
    people(t, -1); DOC.userData.st.visible = true;
  },
  h_table(t) {
    if (t < 137.6) { const k = easeIO(win(t, 129.6, 137.6)); const th = lerp(1.2, .25, k), r = lerp(4.5, 2.45, k); hallCam([-Math.sin(th) * r, lerp(3.2, 1.55, k), SEAT_R - Math.cos(th) * r], [0, lerp(.95, 1.12, k), SEAT_R], 32); }
    else { const k = easeIO(win(t, 137.6, 141.7)); hallCam(L3([0, 5, 15], [0, 11, 20], k), [0, 1.5, -2], 38); }
    people(t, t > 131 && t < 137.6 ? 0 : -1); DOC.userData.st.visible = true;
  },
};
function people(t, speaker) {
  DELEG.forEach((d, i) => {
    const u = d.p.userData, ph = i * 1.7;
    u.head.rotation.set(Math.sin(t * .6 + ph) * .05, Math.sin(t * .35 + ph) * .28, 0);
    u.armL.rotation.set(-.8, 0, .12); u.armR.rotation.set(-.8, 0, -.12); u.armL.userData.lo.rotation.set(-.95, 0, -.25); u.armR.userData.lo.rotation.set(-.95, 0, .25);
    if (i === speaker) {   // speaking: right hand up, open gesture, head turning to the room
      u.armR.rotation.set(-1.05 + Math.sin(t * 2.1) * .12, 0, -.32); u.armR.userData.lo.rotation.set(-1.35 + Math.sin(t * 2.9) * .22, 0, .1);
      u.armL.rotation.set(-.85, 0, .2); u.armL.userData.lo.rotation.set(-1.0 + Math.sin(t * 1.7 + 1) * .1, 0, -.2);
      u.head.rotation.set(Math.sin(t * 1.9) * .06 - .05, Math.sin(t * .7) * .3, 0);
    }
    wave(d.fcl.geometry, t * .25, .35, ph);
  });
  ROW.forEach((f, i) => wave(f.userData.cloth.geometry, t, .8, i));
}

// ---------------------------------------------------------------- render
const skyTex = ctex(16, 512, (g, w, h) => { const gr = g.createLinearGradient(0, 0, 0, h); gr.addColorStop(0, "#3d7fd1"); gr.addColorStop(.6, "#a9cdf0"); gr.addColorStop(1, "#e6f0f7"); g.fillStyle = gr; g.fillRect(0, 0, w, h); });
function shotAt(t) { for (const s of S) if (t >= s[1] - .02 && t < s[2] + .02) return s[0]; return null; }
function renderAt(t) {
  window.__hfThreeTime = t;
  const name = shotAt(t);
  if (!name) { renderer.setClearColor(0x000000, 1); renderer.clear(); window.__shot = "-"; return; }
  const isMap = name[0] === "m", isArr = name[0] === "a";
  MAP.visible = isMap; HALL.visible = name[0] === "h"; ARR.visible = isArr;
  scene.background = isMap ? C(0x061a44) : isArr ? skyTex : C(0x0d0f14);
  if (isMap) { hideMapProps(); mapState(t, name); }
  SHOT[name](t);
  camera.updateMatrixWorld();
  pillsAt(t, isMap ? "map" : isArr ? "arr" : "hall");
  renderer.render(scene, camera);
  window.__shot = name;
}

// ---------------------------------------------------------------- load flags, compile, first frame
function svgTex(src, w = 600, h = 400) {
  return new Promise((res) => {
    const im = new Image(); im.onload = () => { const t = ctex(w, h, (g) => g.drawImage(im, 0, 0, w, h)); res(t); }; im.onerror = () => res(null); im.src = src;
  });
}
const ready = (async () => {
  const codes = [...new Set(Object.values(FLAGF))], tex = {};
  await Promise.all(codes.map(async (c) => { tex[c] = await svgTex(`assets/img/flags/${c}.svg`); }));
  for (const f of [...Object.values(FLAGS), ...ROW, ...ARRF]) { const t = tex[f.userData.code]; if (t) { f.userData.cloth.material.map = t; f.userData.cloth.material.needsUpdate = true; } }
  DELEG.forEach((d) => { const t = tex[FLAGF[d.a3]]; if (t) { d.fm.map = t; d.fm.needsUpdate = true; } });
  renderer.compile(scene, camera);
  renderAt(window.__hfThreeTime || 0);
})();
window.__world = { renderAt, S, PILLS };
ready.then(() => _ready(true));
window.addEventListener("hf-seek", (e) => renderAt(e.detail.time));
