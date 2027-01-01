// AI.NXTLVL faceless ad: one continuous 3D world, drawn from the time alone.
import * as THREE from "three";

const W = 1080, H = 1920, PI = Math.PI;
// ---- palettes, taken from the Nxtlvl design and skills book -----------------
const VIOLET_FOLD = ["#0D012E", "#2E017E", "#5F03D4", "#9A3EFB", "#C77CFA", "#E3AEFE", "#FBE9FD"];
const NEON_DUSK = ["#0A0039", "#1300CA", "#7D02FC", "#D901ED", "#FD219C", "#FE8985", "#FEC49D"];
const PINK_STATIC = ["#320010", "#840027", "#D60051", "#FC207D", "#FF66AE", "#FEA8DA", "#FEDFF1"];
const LIME_RUSH = ["#1C2001", "#445702", "#84A003", "#B2D900", "#DAFF03", "#EBFB73", "#FBFDCD"];
const BLUE_SHIFT = ["#020235", "#00118F", "#0039CF", "#009BEE", "#12D8F9", "#7EE9FC", "#C8F6FE"];
const rgb = (h) => { const n = parseInt(h.slice(1), 16); return new THREE.Vector3((n >> 16) / 255, ((n >> 8) & 255) / 255, (n & 255) / 255); };
const pal = (p) => p.map(rgb);

// ---- maths ------------------------------------------------------------------
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const lerp = (a, b, k) => a + (b - a) * k;
const seg = (t, a, b) => clamp((t - a) / (b - a));
const io = (k) => k * k * k * (k * (k * 6 - 15) + 10);
const out = (k) => 1 - Math.pow(1 - k, 3);
const out5 = (k) => 1 - Math.pow(1 - k, 5);
const inn = (k) => k * k * k;
const back = (k, s = 1.5) => 1 + (s + 1) * Math.pow(k - 1, 3) + s * Math.pow(k - 1, 2);
const hit = (t, a, d = 0.5) => (t < a ? 0 : Math.exp(-(t - a) / (d * 0.35)));
function keys(t, ks) { // [time, [values], ease]
  if (t <= ks[0][0]) return ks[0][1].slice();
  for (let i = 1; i < ks.length; i++) if (t <= ks[i][0]) {
    const k = (ks[i][2] || io)(seg(t, ks[i - 1][0], ks[i][0]));
    return ks[i][1].map((v, j) => lerp(ks[i - 1][1][j], v, k));
  }
  return ks[ks.length - 1][1].slice();
}
let sd = 7; const rnd = () => ((sd = (sd * 16807) % 2147483647) / 2147483647);

const PAL_GLSL = `
uniform vec3 uP[7];
vec3 ramp(float x){ x=clamp(x,0.,1.)*6.; int i=int(floor(x)); float f=fract(x); f=f*f*(3.-2.*f);
  if(i<=0) return mix(uP[0],uP[1],f); if(i==1) return mix(uP[1],uP[2],f); if(i==2) return mix(uP[2],uP[3],f);
  if(i==3) return mix(uP[3],uP[4],f); if(i==4) return mix(uP[4],uP[5],f); if(i==5) return mix(uP[5],uP[6],f); return uP[6]; }
float h21(vec2 p){ p=fract(p*vec2(123.34,456.21)); p+=dot(p,p+45.32); return fract(p.x*p.y); }
`;

// ---- renderer ---------------------------------------------------------------
const canvas = document.getElementById("gl");
const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, preserveDrawingBuffer: true });
renderer.setSize(W, H, false); renderer.setPixelRatio(1);
renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.toneMappingExposure = 1.1;
renderer.autoClear = false;
const scene = new THREE.Scene();
const camera = new THREE.PerspectiveCamera(32, W / H, 0.1, 80);

// studio reflections
{
  const env = new THREE.Scene(); env.background = new THREE.Color("#0a0420");
  const panel = (c, i, x, y, z, w, h) => { const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ color: new THREE.Color(c).multiplyScalar(i), side: 2 })); m.position.set(x, y, z); m.lookAt(0, 0, 0); env.add(m); };
  panel("#ffffff", 9, 0, 6, 2, 5, 1.6); panel("#9A3EFB", 7, -6, 1, 1, 2.2, 7); panel("#C77CFA", 6, 6, 0, 2, 1.6, 7);
  panel("#5F03D4", 5, 0, -5, 3, 8, 3); panel("#FBE9FD", 5, 3, 3, 6, 1.4, 3); panel("#FD219C", 2, -4, -3, 5, 2, 2);
  scene.environment = new THREE.PMREMGenerator(renderer).fromScene(env, 0.03).texture;
}
scene.add(new THREE.HemisphereLight("#cbb6ff", "#14052e", 0.9));
const key = new THREE.DirectionalLight("#ffffff", 2.2); key.position.set(3, 6, 7); scene.add(key);
const rim = new THREE.DirectionalLight("#9A3EFB", 3.2); rim.position.set(-5, 2, -5); scene.add(rim);

// ---- background: Violet Fold "Ribs" -----------------------------------------
const bgU = { uP: { value: pal(VIOLET_FOLD) }, uT: { value: 0 }, uGain: { value: 1 }, uSat: { value: 1 }, uC: { value: new THREE.Vector2(0.5, 0.5) }, uBloom: { value: 0 }, uCalm: { value: 0 }, uWave: { value: 0 } };
const bgScene = new THREE.Scene(), bgCam = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1);
bgScene.add(new THREE.Mesh(new THREE.PlaneGeometry(2, 2), new THREE.ShaderMaterial({
  uniforms: bgU, depthTest: false, depthWrite: false,
  vertexShader: `varying vec2 v; void main(){ v=uv; gl_Position=vec4(position.xy,0.,1.); }`,
  fragmentShader: PAL_GLSL + `
  varying vec2 v; uniform float uT,uGain,uSat,uBloom,uCalm,uWave; uniform vec2 uC;
  float wave(float x,float ph){ return .50+.12*sin(x*3.6+ph)+.055*sin(x*7.1-ph*1.7)+uWave; }
  void main(){
    float ph=uT*.62;
    float c=(v.x*1.0+(v.y*1.7778)*.36)*17.;           // slanted ribs
    float id=floor(c), f=c-id;
    float prof=sin(f*3.14159);                         // round face of each rib
    float off=(f-.5)*.13;                              // each rib bends the light
    float x=v.x+off*.9; float y=v.y+off*.55;
    float d1=y-wave(x,ph), d2=y-(wave(x+.35,ph*.8+1.9)-.25);
    float l=exp(-d1*d1*26.)*.95+exp(-d2*d2*34.)*.6;
    float smoothL=exp(-pow(v.y-wave(v.x,ph),2.)*16.)*.55+exp(-pow(v.y-(wave(v.x+.35,ph*.8+1.9)-.25),2.)*22.)*.35;
    l=mix(l*(.62+.5*prof),smoothL,uCalm); l=mix(l,smoothL*1.25,.28);
    float edge=smoothstep(.0,.10,f)*smoothstep(1.,.86,f); l*=mix(mix(.74,1.,edge),1.,uCalm);
    l*=uGain;
    vec2 q=(v-uC)*vec2(1.,1.7778); float r=length(q);
    l+=uBloom*(exp(-r*r*7.)*.75+exp(-r*3.2)*.25);
    // quiet areas for the words: top titles and bottom subtitles
    l*=mix(1.,.26,smoothstep(.60,.80,v.y)); l*=mix(1.,.17,smoothstep(.50,.285,v.y));
    vec3 col=ramp(l*.92); col=mix(vec3(.012,.006,.035),col,smoothstep(-.02,.16,l));
    float g=dot(col,vec3(.3,.55,.15)); col=mix(vec3(g*.82,g*.82,g*.9),col,uSat);
    col+=(h21(gl_FragCoord.xy+fract(uT)*71.)-.5)*.014;
    gl_FragColor=vec4(col,1.);
  }` })));

// ---- glow helpers -----------------------------------------------------------
function glowTex(stops) {
  const c = document.createElement("canvas"); c.width = c.height = 256; const g = c.getContext("2d");
  const r = g.createRadialGradient(128, 128, 0, 128, 128, 128); stops.forEach(([p, a]) => r.addColorStop(p, a));
  g.fillStyle = r; g.fillRect(0, 0, 256, 256); return new THREE.CanvasTexture(c);
}
const softTex = glowTex([[0, "rgba(255,255,255,1)"], [0.18, "rgba(255,255,255,.55)"], [0.45, "rgba(255,255,255,.16)"], [1, "rgba(255,255,255,0)"]]);
const glow = (color, op = 1, depthTest = true) => { const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: softTex, color, transparent: true, opacity: op, blending: THREE.AdditiveBlending, depthWrite: false, depthTest, toneMapped: false })); return s; };

// ---- the star: same outline as the logo's, as a polished pillow -------------
function starGeo(h = 0.3, N = 192, M = 22) {
  const pos = [], idx = [];
  const side = (s) => {
    const base = pos.length / 3; pos.push(0, 0, s * h);
    for (let j = 1; j <= M; j++) for (let i = 0; i < N; i++) {
      const a = (i / N) * 2 * PI, c = Math.cos(a), q = Math.sin(a), r = j / M;
      const x = Math.sign(c) * Math.pow(Math.abs(c), 3.9), y = Math.sign(q) * Math.pow(Math.abs(q), 3.9);
      pos.push(x * r, y * r, s * h * Math.pow(1 - r, 0.72) * (0.35 + 0.65 * (1 - r)));
    }
    const id = (j, i) => (j === 0 ? base : base + 1 + (j - 1) * N + (i % N));
    for (let j = 0; j < M; j++) for (let i = 0; i < N; i++) {
      const A = id(j, i), B = id(j + 1, i), C = id(j + 1, i + 1), D = id(j, i + 1);
      if (s > 0) { idx.push(A, B, C); if (j) idx.push(A, C, D); } else { idx.push(A, C, B); if (j) idx.push(A, D, C); }
    }
  };
  side(1); side(-1);
  const g = new THREE.BufferGeometry(); g.setAttribute("position", new THREE.Float32BufferAttribute(pos, 3)); g.setIndex(idx); g.computeVertexNormals(); return g;
}
const starMat = new THREE.MeshPhysicalMaterial({ color: "#7a2ffb", metalness: 0.25, roughness: 0.16, clearcoat: 1, clearcoatRoughness: 0.08, emissive: "#6a1cf5", emissiveIntensity: 0.85 });
const star = new THREE.Group(); const starMesh = new THREE.Mesh(starGeo(), starMat); star.add(starMesh);
const starGlow = glow("#8a3dff", 0.8), starCore = glow("#e9d2ff", 0.5); star.add(starGlow, starCore); scene.add(star);
const TR = 34, trail = Array.from({ length: TR }, () => { const s = glow("#a55bff", 0.3); scene.add(s); return s; });

// ---- dissolving props -------------------------------------------------------
function dissolve(mat, u) {
  mat.onBeforeCompile = (s) => {
    s.uniforms.uD = u;
    s.vertexShader = s.vertexShader.replace("#include <common>", "#include <common>\nvarying vec3 vO;").replace("#include <begin_vertex>", "#include <begin_vertex>\nvO=(modelMatrix*vec4(position,1.)).xyz;");
    s.fragmentShader = s.fragmentShader.replace("#include <common>", `#include <common>
      varying vec3 vO; uniform float uD;
      float hh(vec3 p){ p=fract(p*.3183+.1); p*=17.; return fract(p.x*p.y*p.z*(p.x+p.y+p.z)); }
      float nn(vec3 x){ vec3 i=floor(x),f=fract(x); f=f*f*(3.-2.*f);
        return mix(mix(mix(hh(i),hh(i+vec3(1,0,0)),f.x),mix(hh(i+vec3(0,1,0)),hh(i+vec3(1,1,0)),f.x),f.y),
                   mix(mix(hh(i+vec3(0,0,1)),hh(i+vec3(1,0,1)),f.x),mix(hh(i+vec3(0,1,1)),hh(i+vec3(1,1,1)),f.x),f.y),f.z); }`)
      .replace("#include <dithering_fragment>", `#include <dithering_fragment>
      float n=nn(vO*7.)*.65+nn(vO*17.)*.35; float e=n-uD*1.15+.06; if(uD>.001){ if(e<0.) discard;
        gl_FragColor.rgb=mix(vec3(.86,.62,1.)*1.3,gl_FragColor.rgb,smoothstep(0.,.12,e)); }`);
  };
  return mat;
}
const setG = new THREE.Group(); scene.add(setG);
const props = [];
function prop(build, hitAt, bb) {
  const g = new THREE.Group(), u = { value: 0 };
  const dark = dissolve(new THREE.MeshPhysicalMaterial({ color: "#2a2140", metalness: 0.75, roughness: 0.34, clearcoat: 0.5 }), u);
  const mid = dissolve(new THREE.MeshStandardMaterial({ color: "#6d5f96", metalness: 0.5, roughness: 0.4 }), u);
  const cloth = dissolve(new THREE.MeshStandardMaterial({ color: "#8b3bf6", metalness: 0, roughness: 0.75, side: 2 }), u);
  const lit = dissolve(new THREE.MeshStandardMaterial({ color: "#ffffff", emissive: "#f3e4ff", emissiveIntensity: 1.5 }), u);
  const glass = dissolve(new THREE.MeshPhysicalMaterial({ color: "#12082e", metalness: 0.2, roughness: 0.05, clearcoat: 1, emissive: "#3a0fa0", emissiveIntensity: 0.4 }), u);
  const add = (geo, m, x = 0, y = 0, z = 0, rx = 0, ry = 0, rz = 0) => { const o = new THREE.Mesh(geo, m); o.position.set(x, y, z); o.rotation.set(rx, ry, rz); g.add(o); return o; };
  const rod = (a, b, r, m) => { const A = new THREE.Vector3(...a), B = new THREE.Vector3(...b), d = B.clone().sub(A); const o = new THREE.Mesh(new THREE.CylinderGeometry(r, r, d.length(), 14), m); o.position.copy(A).addScaledVector(d, 0.5); o.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), d.normalize()); g.add(o); return o; };
  build({ add, rod, dark, mid, cloth, lit, glass, g });
  setG.add(g);
  // sparks left behind when it vanishes
  const n = 260, p0 = [], dir = []; for (let i = 0; i < n; i++) { p0.push([lerp(bb[0], bb[3], rnd()), lerp(bb[1], bb[4], rnd()), lerp(bb[2], bb[5], rnd())]); const a = rnd() * 2 * PI, e = rnd() * 2 - 0.6; dir.push([Math.cos(a) * (0.3 + rnd()), e, Math.sin(a) * (0.3 + rnd())]); }
  const pg = new THREE.BufferGeometry(); pg.setAttribute("position", new THREE.Float32BufferAttribute(new Float32Array(n * 3), 3));
  const pts = new THREE.Points(pg, new THREE.PointsMaterial({ map: softTex, color: "#c48bff", size: 0.1, transparent: true, blending: THREE.AdditiveBlending, depthWrite: false })); pts.frustumCulled = false; setG.add(pts);
  props.push({ g, u, hitAt, pts, p0, dir }); return g;
}
const RB = (w, h, d) => new THREE.BoxGeometry(w, h, d);
const FLOOR = -1.55;
// cinema camera on a tripod
prop(({ add, rod, dark, mid, glass, g }) => {
  add(RB(0.34, 0.36, 0.62), dark, 0, 0.5, 0); add(RB(0.36, 0.05, 0.5), mid, 0, 0.6, 0);
  add(RB(0.06, 0.05, 0.5), dark, 0, 0.82, 0); rod([0, 0.68, -0.18], [0, 0.82, -0.18], 0.02, dark); rod([0, 0.68, 0.18], [0, 0.82, 0.18], 0.02, dark);
  add(new THREE.CylinderGeometry(0.13, 0.15, 0.34, 32), mid, 0, 0.5, 0.47, PI / 2); add(new THREE.CylinderGeometry(0.165, 0.165, 0.07, 32), dark, 0, 0.5, 0.44, PI / 2); add(new THREE.CylinderGeometry(0.165, 0.165, 0.06, 32), dark, 0, 0.5, 0.58, PI / 2);
  add(new THREE.CylinderGeometry(0.12, 0.12, 0.02, 32), glass, 0, 0.5, 0.65, PI / 2); add(RB(0.5, 0.05, 0.14), dark, 0, 0.73, 0.68, -0.25); 
  add(RB(0.3, 0.2, 0.03), glass, -0.28, 0.66, -0.1, 0, 0.5); add(RB(0.26, 0.28, 0.16), dark, 0, 0.5, -0.38);
  add(new THREE.CylinderGeometry(0.1, 0.13, 0.14, 24), mid, 0, 0.25, 0); rod([0.05, 0.2, -0.1], [0.3, 0.0, -0.6], 0.018, mid);
  for (let i = 0; i < 3; i++) { const a = i * 2.094 + 0.5; rod([0, 0.2, 0], [Math.sin(a) * 0.48, FLOOR, Math.cos(a) * 0.48], 0.032, dark); rod([0, 0.18, 0], [Math.sin(a) * 0.26, FLOOR * 0.5, Math.cos(a) * 0.26], 0.046, mid); }
  g.position.set(-1.12, 0, 0.25); g.rotation.y = 0.85;
}, 0.62, [-1.5, FLOOR, -0.2, -0.7, 0.9, 0.7]);
// empty director's chair
prop(({ add, rod, dark, mid, cloth, g }) => {
  const w = 0.44, s = -0.72, a = -0.32, b = 0.32, d = 0.3;
  for (const z of [-d, d]) { rod([-w, FLOOR + 0.04, z], [w, s, z], 0.03, mid); rod([w, FLOOR + 0.04, z], [-w, s, z], 0.03, mid); }
  for (const x of [-w, w]) { rod([x, FLOOR + 0.03, -d - 0.05], [x, FLOOR + 0.03, d + 0.05], 0.035, mid); rod([x, s, -d], [x, s, d], 0.03, mid); rod([x, s, d], [x, a, d], 0.028, mid); rod([x, s, -d], [x, b, -d - 0.06], 0.028, mid); add(RB(0.09, 0.045, 0.72), mid, x, a, 0); }
  add(RB(w * 2, 0.03, d * 2), cloth, 0, s, 0); add(RB(w * 2 + 0.06, 0.34, 0.03), cloth, 0, b - 0.16, -d - 0.05, -0.08);
  g.position.set(0.02, 0, 0.35); g.rotation.y = -0.28;
}, 1.32, [-0.45, FLOOR, 0, 0.5, 0.35, 0.7]);
// softbox on a stand
let softLit;
prop(({ add, rod, dark, mid, lit, g }) => {
  rod([0, FLOOR, 0], [0, 0.95, 0], 0.028, mid); for (let i = 0; i < 3; i++) { const a = i * 2.094; rod([0, FLOOR + 0.35, 0], [Math.sin(a) * 0.42, FLOOR, Math.cos(a) * 0.42], 0.022, dark); }
  const h = new THREE.Group(); h.position.set(0, 1.05, 0); h.rotation.set(0.3, 0, 0); g.add(h);
  const c = new THREE.Mesh(new THREE.CylinderGeometry(0.58, 0.14, 0.42, 4, 1, true), dark); dark.side = 2; c.rotation.set(PI / 2, PI / 4, 0); h.add(c);
  const back = new THREE.Mesh(new THREE.CylinderGeometry(0.11, 0.11, 0.26, 20), mid); back.rotation.x = PI / 2; back.position.z = -0.3; h.add(back);
  const f = new THREE.Mesh(new THREE.PlaneGeometry(0.8, 0.8), lit); f.position.z = 0.205; h.add(f); softLit = lit;
  g.position.set(1.08, 0, -0.2); g.rotation.y = -0.62;
}, 2.08, [0.75, FLOOR, -0.5, 1.4, 1.4, 0.3]);
const softGlow = glow("#d9b8ff", 0.5); softGlow.position.set(0.98, 1.0, 0.1); softGlow.scale.setScalar(2.8); setG.add(softGlow);
// floor pool of light
const floorMat = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, uniforms: { uA: { value: 1 } }, vertexShader: `varying vec2 v; void main(){ v=uv-.5; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }`,
  fragmentShader: `varying vec2 v; uniform float uA; void main(){ float r=length(v)*2.; float a=smoothstep(1.,.15,r); vec3 c=mix(vec3(.05,.01,.14),vec3(.42,.16,.85),exp(-r*r*5.)); gl_FragColor=vec4(c,a*.92*uA); }` });
const floor = new THREE.Mesh(new THREE.PlaneGeometry(6.4, 6.4), floorMat); floor.rotation.x = -PI / 2; floor.position.y = FLOOR - 0.01; setG.add(floor);
const blobs = [[-1.12, 0.25, 1.2], [0.02, 0.35, 1.35], [1.08, -0.2, 1.0]].map(([x, z, s]) => { const m = new THREE.Mesh(new THREE.PlaneGeometry(s, s), new THREE.MeshBasicMaterial({ map: softTex, color: "#000", transparent: true, opacity: 0.75, depthWrite: false })); m.rotation.x = -PI / 2; m.position.set(x, FLOOR + 0.002, z); setG.add(m); return m; });

// ---- the clip on the phone (rendered live) ----------------------------------
const SW = 512, SH = 1120;
function cupGeo() { const p = [[0, 0], [0.3, 0], [0.34, 0.03], [0.42, 0.3], [0.48, 0.62], [0.5, 0.82], [0.485, 0.84], [0.465, 0.82], [0.44, 0.6], [0.38, 0.3], [0.3, 0.08], [0, 0.06]].map((a) => new THREE.Vector2(...a)); return new THREE.LatheGeometry(new THREE.SplineCurve(p).getPoints(80), 72); }
function cup(mat, cof) {
  const g = new THREE.Group(); g.add(new THREE.Mesh(cupGeo(), mat));
  const h = new THREE.Mesh(new THREE.TorusGeometry(0.19, 0.05, 20, 48, PI * 1.25), mat); h.position.set(0.5, 0.46, 0); h.rotation.z = -PI * 0.625; g.add(h);
  const c = new THREE.Mesh(new THREE.CircleGeometry(0.452, 64), cof); c.rotation.x = -PI / 2; c.position.y = 0.7; g.add(c);
  const s = new THREE.Mesh(new THREE.LatheGeometry([[0, 0], [0.4, 0], [0.74, 0.07], [0.76, 0.09], [0.73, 0.1], [0.4, 0.035], [0, 0.035]].map((a) => new THREE.Vector2(...a)), 72), mat); s.position.y = -0.04; g.add(s); return g;
}
const clipS = new THREE.Scene(); clipS.environment = scene.environment; clipS.environmentIntensity = 0.35;
clipS.add(new THREE.HemisphereLight("#ffffff", "#888888", 1.4)); const cl = new THREE.DirectionalLight("#ffffff", 1.9); cl.position.set(2.5, 4, 3); clipS.add(cl);
const plainM = (c, r = 0.55) => new THREE.MeshStandardMaterial({ color: c, roughness: r });
const clipCup = cup(plainM("#e9e6ea", 0.35), plainM("#3a2418", 0.2));
const clipBox = new THREE.Group(); { const b = new THREE.Mesh(RB(1.05, 0.8, 0.8), plainM("#a89a86", 0.9)); b.position.y = 0.4; b.rotation.y = 0.5; const s = new THREE.Mesh(RB(0.2, 0.81, 0.81), plainM("#c7bda9", 0.6)); s.position.y = 0.401; s.rotation.y = 0.5; clipBox.add(b, s); }
const clipPlant = new THREE.Group(); { const p = new THREE.Mesh(new THREE.CylinderGeometry(0.34, 0.25, 0.5, 40), plainM("#9a8f8a")); p.position.y = 0.25; clipPlant.add(p); for (let i = 0; i < 9; i++) { const l = new THREE.Mesh(new THREE.SphereGeometry(0.2, 20, 14), plainM("#6f8069")); const a = i * 2.4, r = 0.1 + (i % 3) * 0.1; l.scale.set(0.5, 1.7, 0.18); l.position.set(Math.cos(a) * r, 0.78 + (i % 4) * 0.09, Math.sin(a) * r); l.rotation.set(Math.sin(a) * 0.5, -a, -Math.cos(a) * 0.55); clipPlant.add(l); } }
const table = new THREE.Mesh(new THREE.PlaneGeometry(30, 30), plainM("#8f8a92", 0.9)); table.rotation.x = -PI / 2; table.position.y = -0.045;
const shade = new THREE.Mesh(new THREE.PlaneGeometry(2.6, 2.6), new THREE.MeshBasicMaterial({ map: softTex, color: "#000", transparent: true, opacity: 0.5, depthWrite: false })); shade.rotation.x = -PI / 2; shade.position.y = -0.04;
clipS.background = new THREE.Color("#a7a2ab"); clipS.fog = new THREE.Fog("#a7a2ab", 6, 14); clipS.add(clipCup, clipBox, clipPlant, table, shade);
const clipCam = new THREE.PerspectiveCamera(34, SW / SH, 0.1, 40);
const mkRT = () => new THREE.WebGLRenderTarget(SW, SH, { samples: 4, type: THREE.HalfFloatType });
const rtGood = mkRT(), rtCup = mkRT(), rtBox = mkRT(), rtPlant = mkRT();
function shootClip(rt, who, pos, look, roll = 0) {
  clipCup.visible = who === 0; clipBox.visible = who === 1; clipPlant.visible = who === 2;
  clipCam.position.set(...pos); clipCam.up.set(Math.sin(roll), Math.cos(roll), 0); clipCam.lookAt(...look);
  const tm = renderer.toneMapping; renderer.toneMapping = THREE.NoToneMapping; renderer.setRenderTarget(rt); renderer.clear(); renderer.render(clipS, clipCam); renderer.setRenderTarget(null); renderer.toneMapping = tm;
}

const gradeL = [new THREE.DirectionalLight("#FEC49D", 0), new THREE.DirectionalLight("#FD219C", 0), new THREE.DirectionalLight("#7D02FC", 0)]; gradeL[0].position.set(3, 3.2, 2.4); gradeL[1].position.set(-4, 1.2, 0.6); gradeL[2].position.set(0, 2, -4); clipS.add(...gradeL);
const dusk = (() => { const c = document.createElement("canvas"); c.width = 8; c.height = 512; const g = c.getContext("2d"), r = g.createLinearGradient(0, 0, 0, 512); [[0, "#0A0039"], [0.3, "#1300CA"], [0.47, "#7D02FC"], [0.6, "#D901ED"], [0.72, "#FD219C"], [1, "#FE8985"]].forEach(([p, k]) => r.addColorStop(p, k)); g.fillStyle = r; g.fillRect(0, 0, 8, 512); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t; })();
const flatBg = clipS.background, flatFog = clipS.fog, hemi0 = clipS.children.find((o) => o.isHemisphereLight), duskFog = new THREE.Fog("#a012e0", 4.2, 9);
function graded(on) { clipS.background = on ? dusk : flatBg; clipS.fog = on ? duskFog : flatFog; table.material.color.set(on ? "#3a0aa0" : "#8f8a92"); hemi0.intensity = on ? 0.5 : 1.4; hemi0.color.set(on ? "#b98cff" : "#ffffff"); hemi0.groundColor.set(on ? "#5a10c0" : "#888888"); cl.intensity = on ? 0 : 1.9; [5.2, 4.6, 4].forEach((v, i) => (gradeL[i].intensity = on ? v : 0)); }

// ---- phones -----------------------------------------------------------------
const PW = 1.62, PH = 3.4, SCW = 1.5, SCH = 3.28;
function rr(w, h, r) { const s = new THREE.Shape(), x = -w / 2, y = -h / 2; s.moveTo(x + r, y); s.lineTo(x + w - r, y); s.absarc(x + w - r, y + r, r, -PI / 2, 0); s.lineTo(x + w, y + h - r); s.absarc(x + w - r, y + h - r, r, 0, PI / 2); s.lineTo(x + r, y + h); s.absarc(x + r, y + h - r, r, PI / 2, PI); s.lineTo(x, y + r); s.absarc(x + r, y + r, r, PI, PI * 1.5); return s; }
const bodyGeo = new THREE.ExtrudeGeometry(rr(PW - 0.05, PH - 0.05, 0.23), { depth: 0.09, bevelEnabled: true, bevelSize: 0.03, bevelThickness: 0.03, bevelSegments: 5, curveSegments: 20 }); bodyGeo.translate(0, 0, -0.045);
const scrGeo = new THREE.ShapeGeometry(rr(SCW, SCH, 0.2), 20); { const p = scrGeo.attributes.position, uv = scrGeo.attributes.uv; for (let i = 0; i < p.count; i++) uv.setXY(i, p.getX(i) / SCW + 0.5, p.getY(i) / SCH + 0.5); }
const bodyMat = new THREE.MeshPhysicalMaterial({ color: "#1b1230", metalness: 0.9, roughness: 0.24, clearcoat: 1 });
const emblemGeo = starGeo(0.05, 96, 8), emblemMat = new THREE.MeshStandardMaterial({ color: "#8a3dff", metalness: 0.6, roughness: 0.3, emissive: "#5F03D4", emissiveIntensity: 0.7 });
const VS = `varying vec2 v; void main(){ v=uv; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }`;
const ring = new THREE.Group(); scene.add(ring);
const NP = 8, phones = [];
function mkPhone(screenMat) { const g = new THREE.Group(); g.add(new THREE.Mesh(bodyGeo, bodyMat)); const s = new THREE.Mesh(scrGeo, screenMat); s.position.z = 0.0765; g.add(s); const e = new THREE.Mesh(emblemGeo, emblemMat); e.position.set(0, 0.55, -0.078); e.scale.setScalar(0.26); g.add(e); ring.add(g); phones.push(g); return g; }
const cvs = (w, h) => { const c = document.createElement("canvas"); c.width = w; c.height = h; const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.NoColorSpace; t.generateMipmaps = false; t.minFilter = THREE.LinearFilter; return { c, g: c.getContext("2d"), t, w, h }; };
const ui = cvs(SW, SH);
const heroU = { uP: { value: pal(NEON_DUSK) }, tCup: { value: rtCup.texture }, tGood: { value: rtGood.texture }, tBox: { value: rtBox.texture }, tPlant: { value: rtPlant.texture }, tUI: { value: ui.t }, uS: { value: 0 }, uG: { value: 0 }, uT: { value: 0 }, uEmpty: { value: 0 }, uF: { value: 0 }, uDim: { value: 1 } };
mkPhone(new THREE.ShaderMaterial({ uniforms: heroU, vertexShader: VS, fragmentShader: PAL_GLSL + `
  varying vec2 v; uniform sampler2D tGood,tCup,tBox,tPlant,tUI; uniform float uS,uG,uT,uEmpty,uF,uDim;
  vec3 s(vec3 c){ return pow(clamp(c,0.,1.),vec3(1./2.2)); }
  void main(){
    float y=v.y-uS; float k=floor(y); vec2 p=vec2(v.x,y-k);            // feed: each clip one screen tall
    vec3 c; float n=mod(-k,4.); if(n<.5) c=s(texture2D(tBox,p).rgb); else if(n<1.5) c=s(texture2D(tPlant,p).rgb); else if(n<2.5) c=s(texture2D(tCup,p).rgb); else c=s(texture2D(tBox,vec2(1.-p.x,p.y)).rgb);
    float l=dot(c,vec3(.3,.59,.11)); vec3 dull=mix(vec3(l),c,.35)*.66+.07;
    float w=smoothstep(uG*1.5-.02,uG*1.5-.06,v.x*.55+(1.-v.y)*.9);
    vec3 good=s(texture2D(tGood,p).rgb);
    float r=length((v-vec2(.5,.40+.02*sin(uT*1.6)))*vec2(1.,2.1)); float bands=floor((1.05-r*1.02+.03*sin(uT*2.))*9.)/9.; vec3 stage=ramp(clamp(bands,0.,1.)*.86);
    good=mix(good,stage,uEmpty);
    c=mix(dull,good,uG<=0.?0.:w); float ed=uG>0.&&uG<1.?smoothstep(.07,0.,abs(v.x*.55+(1.-v.y)*.9-uG*1.5+.04)):0.; c+=ed*vec3(1.,.75,1.)*.8;
    vec4 u=texture2D(tUI,v); c=mix(c,u.rgb/max(u.a,.001),u.a); c+=uF; gl_FragColor=vec4(c*uDim,1.);
  }` }));
// four "how it is made" screens
const crew = ["Script", "Design", "Editing", "Animation"].map(() => cvs(400, 875));
crew.forEach((k) => mkPhone(new THREE.ShaderMaterial({ uniforms: { t: { value: k.t } }, vertexShader: VS, fragmentShader: `varying vec2 v; uniform sampler2D t; void main(){ gl_FragColor=vec4(texture2D(t,v).rgb,1.); }` })));
// three finished looks: stepped shapes from the book
const stepU = [[PINK_STATIC, 0], [LIME_RUSH, 1], [BLUE_SHIFT, 2]].map(([p, k]) => ({ uP: { value: pal(p) }, uK: { value: k }, uT: { value: 0 } }));
stepU.forEach((u) => mkPhone(new THREE.ShaderMaterial({ uniforms: u, vertexShader: VS, fragmentShader: PAL_GLSL + `
  varying vec2 v; uniform float uK,uT;
  float seg(vec2 p,vec2 a,vec2 b){ vec2 q=p-a,d=b-a; return length(q-d*clamp(dot(q,d)/dot(d,d),0.,1.)); }
  float heart(vec2 p){ p.x=abs(p.x); p.y+=.5; if(p.y+p.x>1.) return sqrt(dot(p-vec2(.25,.75),p-vec2(.25,.75)))-sqrt(2.)/4.; return sqrt(min(dot(p-vec2(0.,1.),p-vec2(0.,1.)),dot(p-.5*max(p.x+p.y,0.),p-.5*max(p.x+p.y,0.))))*sign(p.x-p.y); }
  void main(){ vec2 p=(v-.5)*vec2(1.,2.187); float b=1.+.10*sin(uT*3.1+uK*2.); p/=b; float d;
    if(uK<.5) d=heart(p*1.35)/1.35; else if(uK<1.5){ p.y-=.05*sin(uT*3.); d=min(seg(p,vec2(0.,-.34),vec2(0.,.32)),min(seg(p,vec2(0.,.34),vec2(-.24,.08)),seg(p,vec2(0.,.34),vec2(.24,.08))))-.07; }
    else { vec2 q=p; d=min(seg(q,vec2(-.16,-.26),vec2(-.16,.26)),min(seg(q,vec2(-.16,.26),vec2(.26,0.)),seg(q,vec2(.26,0.),vec2(-.16,-.26)))); float in1=step(-.16,q.x)*step(abs(q.y),(.26-q.x)*.62); d=mix(d,-.03,in1)-.05; }
    float x=.80-d*2.3; x=floor(clamp(x,0.,.999)*9.)/8.; gl_FragColor=vec4(ramp(x),1.); }` })));
const RR = 2.75;

// ---- the cup that leaves the screen -----------------------------------------
const hero = new THREE.Group(); scene.add(hero);
const heroCup = cup(new THREE.MeshPhysicalMaterial({ color: "#fbe9fd", roughness: 0.18, metalness: 0.02, clearcoat: 1, clearcoatRoughness: 0.06 }), new THREE.MeshPhysicalMaterial({ color: "#4a1a10", roughness: 0.08, clearcoat: 1 })); heroCup.position.y = -0.4; hero.add(heroCup);
const beanG = new THREE.SphereGeometry(0.1, 24, 18); { const p = beanG.attributes.position; for (let i = 0; i < p.count; i++) { let x = p.getX(i), y = p.getY(i), z = p.getZ(i); const gr = Math.exp(-(x * x) / 0.00022) * (z > 0 ? 0.03 : 0); p.setXYZ(i, x * 0.72, y * 1.1, (z - gr) * (z > 0 ? 0.5 : 0.75)); } beanG.computeVertexNormals(); }
const beanM = new THREE.MeshPhysicalMaterial({ color: "#7a3416", roughness: 0.35, clearcoat: 0.6 });
const beans = Array.from({ length: 11 }, (_, i) => { const m = new THREE.Mesh(beanG, beanM); hero.add(m); return { m, a: i * 2.39996, r: 0.72 + rnd() * 0.34, y: -0.55 + rnd() * 1.5, s: 0.75 + rnd() * 0.6, w: 0.5 + rnd() * 0.5 }; });
const flash = glow("#f1dcff", 0, false); scene.add(flash);
const ringW = new THREE.Mesh(new THREE.RingGeometry(0.988, 1, 160), new THREE.MeshBasicMaterial({ color: "#e3aefe", transparent: true, opacity: 0, blending: THREE.AdditiveBlending, depthWrite: false, side: 2, toneMapped: false })); scene.add(ringW);

// ---- 2D drawing for the screens ---------------------------------------------
const F = (w, s) => `${w} ${s}px "Bricolage"`;
function rrect(g, x, y, w, h, r) { g.beginPath(); g.roundRect(x, y, w, h, r); }
function drawUI(t) {
  const { g, w, h } = ui; g.clearRect(0, 0, w, h); if (t > 21) return;
  // reel buttons
  const a = 1 - seg(t, 8.95, 9.15); if (a > 0) { g.globalAlpha = 0.85 * a; g.strokeStyle = "#fff"; g.lineWidth = 5; g.lineJoin = g.lineCap = "round"; const x = 452; let y = 690;
    g.beginPath(); g.moveTo(x, y + 20); g.bezierCurveTo(x - 40, y - 8, x - 18, y - 34, x, y - 14); g.bezierCurveTo(x + 18, y - 34, x + 40, y - 8, x, y + 20); g.stroke(); y += 92;
    g.beginPath(); g.arc(x, y, 21, 0.9, 0.9 + PI * 1.8); g.lineTo(x + 16, y + 24); g.closePath(); g.stroke(); y += 92;
    g.beginPath(); g.moveTo(x - 22, y - 8); g.lineTo(x + 22, y - 20); g.lineTo(x + 2, y + 22); g.lineTo(x - 4, y + 2); g.closePath(); g.stroke(); g.globalAlpha = 1; }
  // progress bar: the clip gets watched to the end
  if (t > 7) { const k = clamp((t - 7) / 6.6); g.fillStyle = "rgba(255,255,255,.28)"; rrect(g, 46, 1050, 420, 9, 5); g.fill(); g.fillStyle = "#fff"; rrect(g, 46, 1050, Math.max(9, 420 * k), 9, 5); g.fill(); g.beginPath(); g.arc(46 + 420 * k, 1054.5, 11 + 9 * hit(t, 13.6), 0, 7); g.fill(); }
  // caption on the clip
  const cap = (s, t0, t1, y, font, col) => { const k = out5(seg(t, t0, t0 + 0.34)), o = 1 - seg(t, t1 - 0.12, t1); if (t < t0 || o <= 0) return; g.save(); g.globalAlpha = clamp(k * 1.6) * o; g.translate(w / 2, y + (1 - k) * 60); g.scale(0.86 + 0.14 * k, 0.86 + 0.14 * k); g.font = font; g.fillStyle = col; g.textAlign = "center"; g.fillText(s, 0, 0); g.restore(); };
  cap("Slow", 10.0, 12.0, 236, F(800, 128), "#fff"); cap("morning?", 10.16, 12.0, 340, 'italic 400 118px "SerifI"', "#FEC49D");
  cap("Wake up.", 12.0, 30, 268, F(800, 112), "#fff");
  // a viewer's touch
  const sw = [[4.15, 4.5], [4.9, 5.25], [6.35, 7.0]]; for (const [p, q] of sw) if (t > p - 0.16 && t < q + 0.1) { const k = io(seg(t, p, q)), last = q === 7.0, dy = last ? 300 : 560; g.globalAlpha = Math.min(seg(t, p - 0.16, p), 1 - seg(t, q - 0.02, q + 0.1)) * 0.75; g.fillStyle = "#fff"; g.beginPath(); g.arc(300, 860 - dy * k, 38, 0, 7); g.fill(); g.globalAlpha *= 0.35; g.beginPath(); g.arc(300, 860 - dy * k, 62, 0, 7); g.fill(); g.globalAlpha = 1; }
  g.globalAlpha = 1;
}
const LAV = "#C77CFA", INK = "#0D012E";
function head(g, s, col) { g.fillStyle = col; g.textAlign = "left"; g.font = F(800, 74); g.letterSpacing = "-2px"; g.fillText(s, 34, 138); g.letterSpacing = "0px"; }
function drawCrew(t) {
  let k, g;
  { // Script: lines being written
    ({ g } = crew[0]); k = t - 14.1; g.fillStyle = "#FBE9FD"; g.fillRect(0, 0, 400, 875); head(g, "Script", INK); const L = [300, 250, 320, 0, 280, 330, 210, 0, 310, 180]; let n = clamp(k / 2.2) * 2050, y = 220;
    L.forEach((len, i) => { if (len) { const d = clamp(n, 0, len); n -= len; if (d > 0) { g.fillStyle = i === 0 || i === 4 ? "#7D02FC" : "#bda2dc"; rrect(g, 34, y, Math.max(20, d), 24, 12); g.fill(); if (n <= 0) { g.fillStyle = "#FD219C"; g.fillRect(34 + d + 8, y - 8, 6, 40); } } } y += len ? 54 : 34; }); }
  { // Design: shapes find their grid
    ({ g } = crew[1]); k = t - 14.9; const m = (d) => out5(seg(k, d, d + 0.6)); g.fillStyle = INK; g.fillRect(0, 0, 400, 875); head(g, "Design", "#fff");
    ["#FD219C", "#FE8985", "#FEC49D", "#9A3EFB"].forEach((c, i) => { const q = m(i * 0.09); g.fillStyle = c; const x = 34 + (i % 2) * 172, y = 210 + Math.floor(i / 2) * 172; g.save(); g.translate(x + 80 + (1 - q) * (i % 2 ? 160 : -160), y + 80 + (1 - q) * 90); g.rotate((1 - q) * 1.2); if (i === 0) { g.beginPath(); g.arc(0, 0, 78, 0, 7); } else if (i === 1) rrect(g, -78, -78, 156, 156, 34); else if (i === 2) { g.beginPath(); g.arc(-78, 78, 156, -PI / 2, 0); g.lineTo(-78, 78); } else { g.beginPath(); for (let j = 0; j <= 64; j++) { const a = j / 64 * 2 * PI, cc = Math.cos(a), ss = Math.sin(a); g.lineTo(Math.sign(cc) * Math.pow(Math.abs(cc), 3.4) * 86, Math.sign(ss) * Math.pow(Math.abs(ss), 3.4) * 86); } } g.fill(); g.restore(); });
    const q = m(0.35); g.globalAlpha = q; g.fillStyle = "#fff"; g.font = F(800, 150); g.fillText("Aa", 30, 730 + (1 - q) * 40); g.font = 'italic 400 150px "SerifI"'; g.fillStyle = LAV; g.fillText("Aa", 216, 730 + (1 - q) * 40); g.globalAlpha = 1; }
  { // Editing: clips on a timeline
    ({ g } = crew[2]); k = t - 15.7; g.fillStyle = "#12072b"; g.fillRect(0, 0, 400, 875); head(g, "Editing", "#fff"); g.fillStyle = "#1f0f45"; rrect(g, 34, 200, 332, 232, 24); g.fill(); const sh = Math.floor(Math.max(0, k) * 2.5) % 4; g.fillStyle = ["#FD219C", "#7D02FC", "#FE8985", "#009BEE"][sh]; rrect(g, 34, 200, 332, 232, 24); g.fill(); g.fillStyle = "#fff"; g.beginPath(); g.moveTo(176, 276); g.lineTo(176, 356); g.lineTo(244, 316); g.fill();
    const rows = [[["#FD219C", 0, 120], ["#7D02FC", 128, 90], ["#FE8985", 226, 106]], [["#C77CFA", 40, 150], ["#C77CFA", 198, 100]], [["#2FFAD1", 0, 332]]];
    rows.forEach((r, i) => r.forEach(([c, x, w], j) => { const q = out5(seg(k, 0.06 * (i * 2 + j), 0.06 * (i * 2 + j) + 0.45)); if (q <= 0) return; g.globalAlpha = clamp(q * 2); g.fillStyle = c; if (i < 2) { rrect(g, 34 + x + (1 - q) * 120, 484 + i * 92, w, 76, 14); g.fill(); } else for (let b = 0; b < 33; b++) { const h = 12 + 46 * Math.abs(Math.sin(b * 1.7) * Math.cos(b * 0.6)); g.fillRect(34 + b * 10.1, 706 - h / 2 * q, 6, h * q); } })); g.globalAlpha = 1;
    const px = 34 + 332 * ((Math.max(0, k) * 0.28) % 1); g.fillStyle = "#fff"; g.fillRect(px - 2.5, 466, 5, 290); g.beginPath(); g.arc(px, 466, 11, 0, 7); g.fill(); }
  { // Animation: a ball on its curve
    ({ g } = crew[3]); k = Math.max(0, t - 16.4); const gr = g.createLinearGradient(0, 0, 0, 875); ["#1300CA", "#7D02FC", "#D901ED", "#FD219C"].forEach((c, i) => gr.addColorStop(i / 3, c)); g.fillStyle = gr; g.fillRect(0, 0, 400, 875); head(g, "Animation", "#fff"); const Y = 740, per = 0.62, p = (k % (per * 3)) / per, path = (q) => { const b = Math.floor(q), f = q - b, A = [330, 230, 140][b % 3]; return [60 + (q / 3) * 290, Y - 4 * A * f * (1 - f)]; };
    g.strokeStyle = "rgba(255,255,255,.5)"; g.lineWidth = 4; g.setLineDash([4, 14]); g.lineCap = "round"; g.beginPath(); for (let q = 0; q < 2.999; q += 0.03) g.lineTo(...path(q)); g.stroke(); g.setLineDash([]);
    for (let q = 0; q < 3; q += 0.5) { const [x, y] = path(q); g.save(); g.translate(x, y); g.rotate(PI / 4); g.fillStyle = "#fff"; g.fillRect(-7, -7, 14, 14); g.restore(); }
    for (let i = 5; i >= 0; i--) { const q = p - i * 0.07; if (q < 0) continue; const [x, y] = path(q), f = q % 1, sq = Math.exp(-Math.min(f, 1 - f) * 16); g.globalAlpha = i ? 0.22 - i * 0.03 : 1; g.fillStyle = i ? "#FEC49D" : "#fff"; g.beginPath(); g.ellipse(x, y - 34 + sq * 10, 36 * (1 + 0.3 * sq), 36 * (1 - 0.3 * sq), 0, 0, 7); g.fill(); } g.globalAlpha = 1; }
  crew.forEach((c) => (c.t.needsUpdate = true));
}

// ---- choreography -----------------------------------------------------------
const ENDCAM = 12, upp = (2 * ENDCAM * Math.tan((16 * PI) / 180)) / H; // world units per pixel on the end card
const LOGO = { x: 540 - 350, y: 740, k: 700 / 790 };                    // must match #logo in index.html
const LX = (LOGO.x + 734 * LOGO.k - W / 2) * upp, LY = (H / 2 - (LOGO.y + 59 * LOGO.k)) * upp, LS = 57.5 * LOGO.k * upp;
function starAt(t) {
  if (t < 3.9) return keys(t, [[0, [0.42, 0.98, 1.6, 0.34]], [0.62, [-1.05, 0.55, 0.9, 0.32], io], [1.32, [0.05, -0.35, 1.1, 0.34]], [2.08, [1.0, 1.0, 0.7, 0.36]], [2.5, [0, 0.1, 1.2, 0.62], out], [2.95, [0, 0.16, 1.2, 0.66]], [3.9, [1.22, 1.95, 0.4, 0.3]]]);
  if (t < 7.0) { const b = Math.sin((t - 3.9) * 2.2) * 0.07; const a = keys(t, [[3.9, [1.22, 1.95, 0.4, 0.3]], [6.2, [1.12, 1.9, 0.5, 0.26]], [6.72, [0.92, 1.66, 1.9, 0.36], out], [7.0, [0, 0.05, 0.25, 0.2], inn]]); a[1] += b * (1 - seg(t, 6, 6.3)); return a; }
  const orb = (t) => { const a = (t - 7) * PI * 0.92 - 0.4; return [1.2 * Math.cos(a), 0.15 + 1.35 * Math.sin(a * 0.5 + 0.4), 1.15 * Math.sin(a) + 0.1, 0.19]; };
  if (t < 13.8) { const o = orb(t), k = out(seg(t, 7.1, 7.5)); return [o[0] * k, o[1] * k, lerp(0.3, o[2], k), o[3] * k]; }
  const o = orb(13.8);
  return keys(t, [[13.8, o], [14.12, [0.6, 2.05, 0.9, 0.2], out], [14.5, [0.95, 1.98, 0.5, 0.2]], [17.1, [-0.9, 1.95, 0.3, 0.22]], [18.2, [0, 1.25, -RR, 0.78]], [20.0, [0, 1.3, -RR, 0.84]], [20.85, [0, 0.35, 0, 1.5], io], [21.55, [LX, LY, 0, LS], io]]);
}
function camAt(t) {
  return keys(t, [[0, [1.25, 0.75, 11.9, 0, -0.1]], [2.1, [-0.55, 0.35, 10.9, 0, -0.05]], [3.1, [0, 0.1, 11.2, 0, -0.08]], [4.4, [0.35, 0.05, 11.6, 0, -0.12]], [7.0, [-0.35, -0.05, 10.9, 0, -0.1]], [8.9, [-1.3, 0.3, 11.8, 0, -0.1]], [11.0, [1.2, 0.2, 12.0, 0, -0.1]], [13.7, [1.9, 0.7, 12.1, 0, -0.1]], [14.5, [0, 0.35, 12.6, 0, -0.1]], [17.1, [0, 0.35, 12.9, 0, -0.1]], [18.5, [0, 6.6, 20.8, 0, 0.24]], [20.0, [0, 7.1, 21.2, 0, 0.24]], [21.0, [0, 0, ENDCAM, 0, 0]]]);
}
const V = new THREE.Vector3();
window.__renderAt = function renderAt(t) {
  t = clamp(t, 0, 25);
  // camera, with small kicks on the hits
  const c = camAt(t), up = 0.36 * (1 - io(seg(t, 20.0, 21.0))), wide = io(seg(t, 17.1, 18.5)) * (1 - io(seg(t, 20, 21)));
  const kick = hit(t, 7.0, 0.5) * 0.35 + hit(t, 8, 0.3) * 0.1 + hit(t, 9, 0.3) * 0.1 + hit(t, 11, 0.35) * 0.16 + hit(t, 20.85, 0.4) * 0.2;
  camera.position.set(c[0], c[1] - up, c[2] - kick); camera.up.set(0, 1, 0); camera.lookAt(c[3], c[4] - up, -RR * wide); camera.updateMatrixWorld();

  // background follows the story: bright set, lights out, dull feed, then colour returns
  const gain = keys(t, [[0, [0.72]], [2.05, [0.72]], [2.3, [0.1], out], [3.0, [0.14]], [3.8, [0.5]], [6.9, [0.42]], [7.05, [0.62], out], [9.0, [0.62]], [9.6, [0.95], out], [11.0, [0.95]], [11.3, [1.08], out], [17, [0.98]], [18.4, [0.9]], [20.6, [1.0]], [21.4, [0.62]], [25, [0.66]]])[0];
  bgU.uT.value = t; bgU.uGain.value = gain; bgU.uSat.value = keys(t, [[3.0, [1]], [3.8, [0.12]], [6.95, [0.08]], [7.2, [0.5]], [9.0, [0.5]], [9.7, [1], out]])[0];
  bgU.uCalm.value = io(seg(t, 20.5, 21.6)) * 0.55; bgU.uWave.value = -0.12 * io(seg(t, 20.5, 21.6));
  const s = starAt(t); V.set(s[0], s[1], s[2]).project(camera); bgU.uC.value.set(V.x * 0.5 + 0.5, V.y * 0.5 + 0.5);
  bgU.uBloom.value = (t < 3.4 ? 0.28 + 0.3 * seg(t, 2.1, 2.5) * (1 - seg(t, 2.95, 3.4)) : 0) + hit(t, 7, 0.9) * 0.9 + wide * 0.35 + hit(t, 20.85, 1.0) * 0.7;

  // film set
  setG.visible = t < 3.3;
  props.forEach((p, i) => { const k = seg(t, p.hitAt - 0.02, p.hitAt + 0.42); p.u.value = k; p.g.visible = k < 1; blobs[i].material.opacity = 0.75 * (1 - k); p.pts.visible = t > p.hitAt && t < p.hitAt + 1.25; if (p.pts.visible) { const a = p.pts.geometry.attributes.position, e = t - p.hitAt, m = out(clamp(e / 1.25)); for (let j = 0; j < p.p0.length; j++) { const q = p.p0[j], d = p.dir[j]; a.setXYZ(j, q[0] + d[0] * m * 0.9, q[1] + d[1] * m * 0.9 + m * 0.25, q[2] + d[2] * m * 0.9); } a.needsUpdate = true; p.pts.material.opacity = 0.95 * (1 - m) * seg(e, 0, 0.08); } });
  const lightOn = 1 - seg(t, 2.06, 2.16); softGlow.material.opacity = 0.5 * lightOn; softLit.emissiveIntensity = 1.5 * lightOn; floorMat.uniforms.uA.value = (0.25 + 0.75 * lightOn) * (1 - seg(t, 2.8, 3.25));

  rim.intensity = lerp(3.2, 0.5, seg(t, 13.5, 14)); bodyMat.envMapIntensity = lerp(1, 0.22, seg(t, 13.5, 14));

  // phone ring
  const rise = out5(seg(t, 3.0, 3.85)), turn = keys(t, [[13.95, [0]], [14.5, [1]], [14.85, [1]], [15.3, [2]], [15.65, [2]], [16.1, [3]], [16.35, [3]], [16.85, [4]], [17.15, [4]], [20.9, [7.6], (k) => k * k * (1.6 - 0.6 * k)]])[0];
  const fold = io(seg(t, 20.0, 20.85)), openR = out5(seg(t, 13.9, 14.6));
  ring.visible = t > 2.95 && t < 20.86; ring.position.set(0, (1 - rise) * -5.2, -RR); ring.rotation.y = -turn * ((2 * PI) / NP) - fold * 2.2;
  phones.forEach((p, i) => { const a = (i * 2 * PI) / NP, R = lerp(RR, 0.1, fold); p.position.set(Math.sin(a) * R, 0, Math.cos(a) * R); p.rotation.set(0, a, 0); let sc = 1; if (i > 0) { sc = out(seg(t, 13.75 + Math.min(i, NP - i) * 0.06, 14.35 + Math.min(i, NP - i) * 0.06)); p.position.multiplyScalar(lerp(0.55, 1, sc)); p.visible = sc > 0.01; } sc *= lerp(0.94, 0.02, fold); p.scale.setScalar(Math.max(0.001, sc)); p.position.y = wide * 0.16 * Math.sin(t * 1.5 + i * 1.6); });
  if (t < 14.2) { const p = phones[0], k = 1 - io(seg(t, 13.5, 14.1)); p.rotation.y += (0.32 * Math.sin((t - 3) * 0.75) + (1 - rise) * 1.3) * k; p.rotation.x = (-0.05 - 0.28 * hit(t, 7, 0.9) - 0.14 * out(seg(t, 11, 11.5))) * k; p.rotation.z = 0.035 * Math.sin(t * 0.9) * k; }

  if (ring.visible) {
    heroU.uT.value = t; heroU.uS.value = t < 7 ? keys(t, [[4.15, [0]], [4.5, [1]], [4.9, [1]], [5.25, [2]], [6.35, [2]], [7.0, [2.42]]])[0] : lerp(2.42, 2, back(seg(t, 7.0, 7.28), 2));
    heroU.uG.value = out(seg(t, 9.0, 9.55)); heroU.uEmpty.value = seg(t, 10.96, 11.06); heroU.uF.value = hit(t, 7, 0.28) * 0.8 + (hit(t, 8, 0.12) + hit(t, 8.5, 0.12)) * 0.4 + hit(t, 11, 0.2) * 0.45;
    const cupOn = t < 11.1; if (cupOn) { clipCup.rotation.y = 0.5 + (t > 9 ? (t - 9) * 0.5 : 0);
      if (t < 8) shootClip(rtCup, 0, [0, 1.25, 5.2], [0, 0.42, 0]); else if (t < 8.5) shootClip(rtCup, 0, [-0.9 + (t - 8) * 0.4, 0.5, 2.5], [0.05, 0.5, 0], 0.12); else if (t < 9) shootClip(rtCup, 0, [0.5, 3.0 - (t - 8.5) * 0.5, 1.9], [0, 0.45, 0], -0.2); else { const q = [0, 0.95 + (t - 9) * 0.06, 4.9 - (t - 9) * 0.3]; if (t < 9.7) shootClip(rtCup, 0, q, [0, 0.72, 0]); graded(true); shootClip(rtGood, 0, q, [0, 0.72, 0]); graded(false); } }
    drawUI(t); ui.t.needsUpdate = true; if (t > 13.7) drawCrew(t); stepU.forEach((u) => (u.uT.value = t));
  }

  // the cup leaves the phone
  const pop = seg(t, 10.98, 11.75), leave = io(seg(t, 13.55, 14.1)); hero.visible = t > 10.98 && leave < 1;
  if (hero.visible) { const k = back(pop, 1.7), q = k * (1 - leave); hero.position.set(0, lerp(-0.45, -0.3, out(pop)) + Math.sin(t * 2.2) * 0.035, lerp(0.05, 0.98, out(pop)) * (1 - leave)); hero.scale.setScalar(Math.max(0.001, lerp(0.35, 1.02, k) * (1 - leave))); heroCup.rotation.set(0.3, 0.5 + (t - 9) * 0.5 + out5(pop) * 2 * PI + hit(t, 12, 1) * -0.4, -0.16 + 0.05 * Math.sin(t * 1.7));
    beans.forEach((b, i) => { const e = out5(seg(t, 11.0 + i * 0.012, 11.9)), a = b.a + (t - 11) * b.w * 1.5; b.m.position.set(Math.cos(a) * b.r * e, lerp(0.1, b.y, e) + Math.sin(t * 1.8 + i) * 0.05, Math.sin(a) * b.r * e * 0.75 + 0.1); b.m.rotation.set(t * b.w * 2 + i, t * 1.3 + i, i); b.m.scale.setScalar(b.s * e * (q > 0 ? 1 : 0)); }); }

  // star, glow and trail
  const end = io(seg(t, 20.9, 21.55)), flat = end; star.position.set(s[0], s[1], s[2]); star.scale.setScalar(Math.max(0.0001, s[3]) * (1 + 0.1 * hit(t, 21.55, 0.5)));
  const spin = t < 20 ? t * 2.4 : lerp(48, Math.round((48 + 4 * PI) / (2 * PI)) * 2 * PI, io(seg(t, 20, 21.55)));
  starMesh.rotation.set(0, wide > 0.02 && t < 20 ? spin * 0.7 : spin, 0.12 * Math.sin(t * 2) * (1 - flat)); if (t >= 20) starMesh.rotation.y = spin + (wide > 0.02 ? 0 : 0);
  if (t >= 21.55) starMesh.rotation.y = 0.5 * Math.sin((t - 21.55) * 1.6) * Math.min(1, (t - 21.55));
  starMesh.scale.set(1, 1, 1); star.visible = s[3] > 0.005;
  starGlow.scale.setScalar(5.2); starGlow.material.opacity = (0.62 + 0.1 * Math.sin(t * 5)) * lerp(1, 0.75, flat); starCore.scale.setScalar(1.7); starCore.material.opacity = 0.4 * (1 - flat * 0.5);
  trail.forEach((m, i) => { const tt = t - (i + 1) * 0.014, q = starAt(Math.max(0, tt)), dx = Math.hypot(q[0] - s[0], q[1] - s[1], q[2] - s[2]), f = 1 - i / TR; m.visible = (t < 7 || tt > 7.12) && dx > 0.03 && t < 21.6; m.position.set(q[0], q[1], q[2]); m.scale.setScalar(Math.max(0.01, s[3] * 1.25 * f + 0.03)); m.material.opacity = 0.34 * f * clamp(dx * 2); });

  // flashes
  const fl = [[7.0, 0, 0.05, 0.4, 7], [11.0, 0, -0.2, 0.3, 4.5], [20.85, 0, 0.35, 0.2, 9]].map(([a, x, y, z, k]) => [hit(t, a, 0.7), x, y, z, k]).sort((a, b) => b[0] - a[0])[0];
  flash.visible = fl[0] > 0.01; flash.position.set(fl[1], fl[2], fl[3]); flash.scale.setScalar(fl[4]); flash.material.opacity = fl[0] * 0.95;
  const rw = t >= 20.85 ? [seg(t, 20.85, 21.75), 0.35, 4.6] : t >= 13.6 ? [seg(t, 13.6, 14.2), -0.1, 2.6] : [seg(t, 7.0, 7.7), 0.05, 3.6]; ringW.visible = rw[0] > 0 && rw[0] < 1; ringW.position.set(0, rw[1], 0.3); ringW.quaternion.copy(camera.quaternion); ringW.scale.setScalar(0.2 + rw[2] * out(rw[0])); ringW.material.opacity = 0.8 * (1 - rw[0]);

  renderer.setRenderTarget(null); renderer.clear(); const tm = renderer.toneMapping; renderer.toneMapping = THREE.NoToneMapping; renderer.render(bgScene, bgCam); renderer.toneMapping = tm; renderer.clearDepth(); renderer.render(scene, camera);
};

window.__hf = window.__hf || {}; window.__hf.buildReady = window.__hf.buildReady || {};
window.__hf.buildReady.ad = (async () => {
  await Promise.all([document.fonts.load(F(800, 74), "Script"), document.fonts.load('italic 400 80px "SerifI"', "morning")]);
  shootClip(rtBox, 1, [0, 1.3, 5.2], [0, 0.4, 0]); shootClip(rtPlant, 2, [0, 1.2, 5.4], [0, 0.6, 0]);
  renderer.compile(scene, camera); window.__renderAt(window.__hfThreeTime || 0); window.__ready = true;
})();
window.addEventListener("hf-seek", (e) => window.__renderAt(e.detail.time));
