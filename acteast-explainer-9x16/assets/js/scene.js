// ActEast explainer (9:16): the 3D globe. Everything is a pure function of time t (rendered on HyperFrames' hf-seek).
// Real data only: Natural Earth relief and borders (India's official map), NOAA IBTrACS storm tracks (window.GEO from
// build/bake.py). The nine-dash line and the sea lane are schematic and labelled as approximate where named.
//   3.5-15.6   flight India -> Philippines, the 11 ASEAN members rise one by one, India: member nahi
//   25-29.6    backdrop for the partnership seal        39.9-46.3  backdrop for the joint statement
//   46.3-56.6  Bay of Bengal, a cyclone, four real landfalls on the four states
//   59.4-69.5  Philippines + Vietnam, every named storm track that crossed them (2023-2026)
//   73.5-87.4  prediction cone, preparation, coastal villages, evacuation routes
//   105.4-138  the sea lane, ASEAN around it, China, the disputes, the claim line (then backdrop for the round table)
//   142-150.5  backdrop for the policy file             168.4-end  Act East: arcs from Delhi to every ASEAN capital
import * as THREE from "three";

THREE.ColorManagement.enabled = false;
const W = 1080, H = 1920;
const GEO = window.GEO, AE = window.AE || { gw: [[0, 1e9]], rise0: 6.0, riseStep: .58 };
const canvas = document.getElementById("gl");
const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, preserveDrawingBuffer: true });
renderer.setSize(W, H, false);
renderer.setPixelRatio(1);
renderer.outputColorSpace = THREE.LinearSRGBColorSpace;      // colours are written as display values, nothing converts them
renderer.setClearColor(0x040912, 1);
const scene = new THREE.Scene();
const camera = new THREE.PerspectiveCamera(30, W / H, .05, 200);

// ---------------------------------------------------------------- helpers
const D2R = Math.PI / 180;
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const win = (t, a, b) => clamp((t - a) / (b - a));
const ease = (x) => 1 - Math.pow(1 - clamp(x), 3);
const easeIO = (x) => { x = clamp(x); return x < .5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2; };
const lerp = (a, b, x) => a + (b - a) * x;
const seg = (t, a, b, fi = .45, fo = .3) => ease(win(t, a, a + fi)) * (1 - ease(win(t, b - fo, b)));
const P = (lat, lon, r = 1) => new THREE.Vector3(Math.cos(lat * D2R) * Math.sin(lon * D2R) * r, Math.sin(lat * D2R) * r, Math.cos(lat * D2R) * Math.cos(lon * D2R) * r);
const rgb = (hex) => new THREE.Vector3((hex >> 16 & 255) / 255, (hex >> 8 & 255) / 255, (hex & 255) / 255);
const SAFFRON = 0xffa23a, TEAL = 0x39d0c0, RED = 0xf0484b, CREAM = 0xf1e6d0, WHITE = 0xffffff;
const v3 = new THREE.Vector3(), v3b = new THREE.Vector3();

function gridGeo(lon0, lon1, lat0, lat1, nx, ny) {
  const pos = [], uv = [], idx = [];
  for (let j = 0; j <= ny; j++) for (let i = 0; i <= nx; i++) {
    const p = P(lerp(lat0, lat1, j / ny), lerp(lon0, lon1, i / nx));
    pos.push(p.x, p.y, p.z); uv.push(i / nx, j / ny);
  }
  for (let j = 0; j < ny; j++) for (let i = 0; i < nx; i++) {
    const a = j * (nx + 1) + i, b = a + 1, c = a + nx + 1, d = c + 1;
    idx.push(a, b, d, a, d, c);
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute("position", new THREE.Float32BufferAttribute(pos, 3));
  g.setAttribute("uv", new THREE.Float32BufferAttribute(uv, 2));
  g.setIndex(idx);
  return g;
}
// a path on the sphere through (lat, lon[, alt]) waypoints: n points, smoothed, each lifted to 1 + alt
function path(way, n, alt = .004, smooth = true) {
  const raw = way.map(([la, lo]) => P(la, lo));
  const cur = smooth ? new THREE.CatmullRomCurve3(raw, false, "centripetal") : null;
  const out = [];
  for (let i = 0; i < n; i++) {
    const u = i / (n - 1);
    let p;
    if (cur) p = cur.getPoint(u);
    else { const f = u * (raw.length - 1), k = Math.min(raw.length - 2, Math.floor(f)); p = raw[k].clone().lerp(raw[k + 1], f - k); }
    out.push(p.normalize().multiplyScalar(1 + (typeof alt === "function" ? alt(u) : alt)));
  }
  return out;
}
function ribbon(pts, width) {
  const n = pts.length, pos = new Float32Array(n * 6), aU = new Float32Array(n * 2), aS = new Float32Array(n * 2), idx = [];
  const len = [0];
  for (let i = 1; i < n; i++) len.push(len[i - 1] + pts[i].distanceTo(pts[i - 1]));
  const L = len[n - 1] || 1;
  for (let i = 0; i < n; i++) {
    const u = len[i] / L, w = (typeof width === "function" ? width(u) : width) / 2;
    const tan = v3.copy(pts[Math.min(n - 1, i + 1)]).sub(pts[Math.max(0, i - 1)]).normalize();
    const side = v3b.copy(pts[i]).normalize().cross(tan).normalize();
    pos.set([pts[i].x + side.x * w, pts[i].y + side.y * w, pts[i].z + side.z * w, pts[i].x - side.x * w, pts[i].y - side.y * w, pts[i].z - side.z * w], i * 6);
    aU[i * 2] = aU[i * 2 + 1] = u; aS[i * 2] = 1; aS[i * 2 + 1] = -1;
    if (i < n - 1) idx.push(i * 2, i * 2 + 1, i * 2 + 2, i * 2 + 1, i * 2 + 3, i * 2 + 2);
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute("position", new THREE.BufferAttribute(pos, 3));
  g.setAttribute("aU", new THREE.BufferAttribute(aU, 1));
  g.setAttribute("aS", new THREE.BufferAttribute(aS, 1));
  g.setIndex(idx);
  return { g, len, L, pts };
}
function lineMat(hex, add = false, soft = .5) {
  return new THREE.ShaderMaterial({
    transparent: true, depthWrite: false, side: THREE.DoubleSide, blending: add ? THREE.AdditiveBlending : THREE.NormalBlending,
    uniforms: { uCol: { value: rgb(hex) }, uHead: { value: 1 }, uTail: { value: 0 }, uA: { value: 1 }, uDash: { value: 0 }, uPh: { value: 0 }, uSoft: { value: soft }, uFill: { value: 1 }, uEdge: { value: 0 } },
    vertexShader: "attribute float aU; attribute float aS; varying float vU; varying float vS; void main(){ vU = aU; vS = aS; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.); }",
    fragmentShader: `uniform vec3 uCol; uniform float uHead, uTail, uA, uDash, uPh, uSoft, uFill, uEdge; varying float vU; varying float vS;
      void main(){ if (vU > uHead || vU < uTail) discard;
        float a = (1. - smoothstep(1. - uSoft, 1., abs(vS))) * uFill + smoothstep(1. - uEdge * 2., 1. - uEdge, abs(vS)) * step(.0001, uEdge);
        if (uDash > 0.) { float d = fract(vU * uDash - uPh); a *= smoothstep(0., .08, d) * (1. - smoothstep(.5, .58, d)); }
        a *= smoothstep(uTail, uTail + .015, vU);
        gl_FragColor = vec4(uCol, clamp(a, 0., 1.) * uA); }`,
  });
}
// a drawn line = a crisp core plus a wide soft additive glow; .set(head, alpha[, tail])
function line(pts, w, hex, glowHex = hex, glowW = 4.2, order = 30) {
  const core = ribbon(pts, w), glow = ribbon(pts, typeof w === "function" ? (u) => w(u) * glowW : w * glowW);
  const m1 = lineMat(hex, false, .45), m2 = lineMat(glowHex, true, 1);
  const a = new THREE.Mesh(core.g, m1), b = new THREE.Mesh(glow.g, m2);
  a.renderOrder = order + 1; b.renderOrder = order;
  a.frustumCulled = b.frustumCulled = false;
  scene.add(a, b);
  const o = {
    core: m1, glow: m2, len: core.len, L: core.L, pts,
    set(head, alpha, tail = 0, glowA = .42) { a.visible = b.visible = alpha > .003 && head > tail; m1.uniforms.uHead.value = m2.uniforms.uHead.value = head; m1.uniforms.uTail.value = m2.uniforms.uTail.value = tail; m1.uniforms.uA.value = alpha; m2.uniforms.uA.value = alpha * glowA; },
    at(u, out = new THREE.Vector3()) {
      const d = clamp(u) * core.L; let k = 1;
      while (k < core.len.length - 1 && core.len[k] < d) k++;
      const f = (d - core.len[k - 1]) / Math.max(1e-9, core.len[k] - core.len[k - 1]);
      return out.copy(pts[k - 1]).lerp(pts[k], clamp(f));
    },
    uOf(i) { return core.len[i] / core.L; },
  };
  o.set(0, 0);
  return o;
}
function canvasTex(draw, s = 128) {
  const c = document.createElement("canvas"); c.width = c.height = s;
  draw(c.getContext("2d"), s);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.NoColorSpace;
  return t;
}
const dotTex = canvasTex((g, s) => {
  const r = g.createRadialGradient(s / 2, s / 2, 0, s / 2, s / 2, s / 2);
  r.addColorStop(0, "rgba(255,255,255,1)"); r.addColorStop(.22, "rgba(255,255,255,1)"); r.addColorStop(.36, "rgba(255,255,255,.35)"); r.addColorStop(1, "rgba(255,255,255,0)");
  g.fillStyle = r; g.fillRect(0, 0, s, s);
});
function dot(hex, size) {
  const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: dotTex, color: hex, transparent: true, depthTest: false, depthWrite: false }));
  s.scale.setScalar(size); s.renderOrder = 60; s.visible = false; scene.add(s);
  return s;
}
const seen = (p) => p.dot(camera.position) > p.lengthSq() * 1.0 + .012;       // in front of the horizon
function place(s, p, a, size) { s.visible = a > .01 && seen(p); if (!s.visible) return; s.position.copy(p); s.material.opacity = a; if (size) s.scale.setScalar(size); }

// ---------------------------------------------------------------- globe
const globeFS = `uniform sampler2D tMap; uniform float uDim, uFeather; varying vec2 vUv; varying vec3 vN; varying vec3 vW;
  void main(){ vec3 c = texture2D(tMap, vUv).rgb;
    float ndv = clamp(dot(normalize(vN), normalize(cameraPosition - vW)), 0., 1.);
    c *= (.30 + .70 * pow(ndv, .55)) * (1. - uDim * .42);
    c += pow(1. - ndv, 3.0) * vec3(.10, .24, .46) * 1.25;
    float a = 1.; if (uFeather > 0.) { vec2 e = smoothstep(0., uFeather, vUv) * smoothstep(0., uFeather, 1. - vUv); a = e.x * e.y; }
    gl_FragColor = vec4(c, a); }`;
const globeVS = "uniform float uR; varying vec2 vUv; varying vec3 vN; varying vec3 vW; void main(){ vUv = uv; vN = normalize(position); vec4 w = modelMatrix * vec4(position * (1. + uR), 1.); vW = w.xyz; gl_Position = projectionMatrix * viewMatrix * w; }";
const uDim = { value: 0 };
const baseMat = new THREE.ShaderMaterial({ uniforms: { tMap: { value: null }, uDim, uFeather: { value: 0 }, uR: { value: 0 } }, vertexShader: globeVS, fragmentShader: globeFS });
const patchMat = new THREE.ShaderMaterial({ uniforms: { tMap: { value: null }, uDim, uFeather: { value: .035 }, uR: { value: .0004 } }, vertexShader: globeVS, fragmentShader: globeFS, transparent: true, depthWrite: false });
const [LON0, LON1, LAT0, LAT1] = GEO.patch;
const base = new THREE.Mesh(gridGeo(-180, 180, -90, 90, 192, 96), baseMat);
const patchGeo = gridGeo(LON0, LON1, LAT0, LAT1, 120, 76);
const patch = new THREE.Mesh(patchGeo, patchMat); patch.renderOrder = 2;
scene.add(base, patch);
// atmosphere: a back-facing shell that glows toward the limb
const atmo = new THREE.Mesh(new THREE.SphereGeometry(1.16, 96, 48), new THREE.ShaderMaterial({
  side: THREE.BackSide, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending,
  vertexShader: "varying vec3 vN; varying vec3 vW; void main(){ vN = normalize(normalMatrix * normal); vec4 mv = modelViewMatrix * vec4(position, 1.); vW = mv.xyz; gl_Position = projectionMatrix * mv; }",
  fragmentShader: "varying vec3 vN; varying vec3 vW; void main(){ float f = pow(clamp(dot(normalize(vN), normalize(vW)), 0., 1.), 5.5); gl_FragColor = vec4(vec3(.22, .48, .95) * f * 1.5, 1.); }",
}));
scene.add(atmo);
const starGeo = new THREE.BufferGeometry();
{ const p = []; let s = 7; const rnd = () => (s = (s * 16807) % 2147483647) / 2147483647;
  for (let i = 0; i < 700; i++) { const u = rnd() * 2 - 1, a = rnd() * Math.PI * 2, r = Math.sqrt(1 - u * u); p.push(r * Math.cos(a) * 90, u * 90, r * Math.sin(a) * 90); }
  starGeo.setAttribute("position", new THREE.Float32BufferAttribute(p, 3)); }
scene.add(new THREE.Points(starGeo, new THREE.PointsMaterial({ color: 0x9fb6d8, size: 1.6, sizeAttenuation: false, transparent: true, opacity: .55, depthWrite: false })));

// ---------------------------------------------------------------- countries that rise: stacked shells cut by an id map
const NID = 18, NSH = 8, HMAX = .0125;
const Hh = new Array(NID).fill(0), Hc = Array.from({ length: NID }, () => rgb(TEAL));
const shellFS = `uniform sampler2D tId; uniform sampler2D tMap; uniform float uH[${NID}]; uniform vec3 uC[${NID}]; uniform float uLo, uHi, uDim; varying vec2 vUv; varying vec3 vN; varying vec3 vW;
  int idAt(vec2 uv){ return int(texture2D(tId, uv).r * 31.875 + .5); }
  float hOf(int id){ float h = uH[id]; if (id >= 14) h = max(h, uH[12]); return h; }
  void main(){
    vec2 dx = dFdx(vUv), dy = dFdy(vUv);
    float cov = 0.; float hm = 0.; int idc = 0;
    for (int k = 0; k < 4; k++) {
      vec2 o = k == 0 ? vec2(.125, .375) : k == 1 ? vec2(-.375, .125) : k == 2 ? vec2(.375, -.125) : vec2(-.125, -.375);
      int id = idAt(vUv + dx * o.x + dy * o.y); float h = hOf(id);
      if (h > uLo) { cov += .25; if (h >= hm) { hm = h; idc = id; } }
    }
    if (cov < .01) discard;
    vec3 c = uC[idc]; if (idc >= 14 && uH[idc] <= uLo) c = uC[12];
    float top = step(hm, uHi + .0001);
    float rim = 0.;
    for (int k = 0; k < 4; k++) {
      vec2 o = k == 0 ? vec2(2.1, 0.) : k == 1 ? vec2(-2.1, 0.) : k == 2 ? vec2(0., 2.1) : vec2(0., -2.1);
      int id = idAt(vUv + dx * o.x + dy * o.y);
      if (hOf(id) <= uLo) rim = 1.; else if (id != idc) rim = max(rim, .45);
    }
    float ndv = clamp(dot(normalize(vN), normalize(cameraPosition - vW)), 0., 1.);
    float shade = .30 + .70 * pow(ndv, .55);
    vec3 relief = texture2D(tMap, vUv).rgb;
    float l = dot(relief, vec3(.3, .59, .11));
    vec3 cap = mix(relief * 1.1, c * (.55 + l * 1.05), .66) + rim * (c * .35 + .16);
    vec3 side = c * .36;
    gl_FragColor = vec4(mix(side, cap, top) * shade, cov); }`;
const shells = [];
for (let k = 0; k < NSH; k++) {
  const m = new THREE.ShaderMaterial({
    uniforms: { tId: { value: null }, tMap: { value: null }, uH: { value: Hh }, uC: { value: Hc }, uLo: { value: k / NSH }, uHi: { value: (k + 1) / NSH }, uDim, uR: { value: HMAX * (k + 1) / NSH } },
    vertexShader: globeVS, fragmentShader: shellFS, transparent: true, depthTest: false, depthWrite: false,
  });
  const s = new THREE.Mesh(patchGeo, m); s.renderOrder = 10 + k; s.visible = false; scene.add(s); shells.push(s);
}

// ---------------------------------------------------------------- a cyclone seen from orbit
const cycFS = `uniform float uRot, uA; varying vec2 vUv;
  float hash(vec2 p){ return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
  float noise(vec2 p){ vec2 i = floor(p), f = fract(p); f = f * f * (3. - 2. * f);
    return mix(mix(hash(i), hash(i + vec2(1., 0.)), f.x), mix(hash(i + vec2(0., 1.)), hash(i + vec2(1., 1.)), f.x), f.y); }
  void main(){ vec2 p = vUv * 2. - 1.; float r = length(p); if (r > 1.) discard;
    float a = atan(p.y, p.x), sw = a - uRot + log(r + .03) * 2.7;
    float arms = .5 + .5 * sin(sw * 2.);
    float n = noise(vec2(cos(sw), sin(sw)) * 2.6 + r * 7.) * .6 + noise(p * 9. + uRot * .15) * .4;
    float dens = smoothstep(.22, .95, arms * .72 + n * .5);
    float body = smoothstep(1., .28, r), core = smoothstep(.62, .12, r), eye = smoothstep(.035, .085, r);
    float al = clamp((dens * .85 + core * .6) * body, 0., 1.) * eye;
    vec3 col = mix(vec3(.70, .78, .90), vec3(1.), clamp(dens * .7 + core * .5, 0., 1.));
    gl_FragColor = vec4(col, al * uA); }`;
function cyclone() {
  const m = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), new THREE.ShaderMaterial({
    uniforms: { uRot: { value: 0 }, uA: { value: 0 } }, transparent: true, depthTest: false, depthWrite: false,
    vertexShader: "varying vec2 vUv; void main(){ vUv = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.); }", fragmentShader: cycFS,
  }));
  m.renderOrder = 50; m.visible = false; scene.add(m);
  m.put = (p, size, a, rot) => {
    m.visible = a > .01 && seen(p); if (!m.visible) return;
    m.position.copy(p).normalize().multiplyScalar(1.018); m.lookAt(v3.copy(m.position).multiplyScalar(2)); m.scale.setScalar(size);
    m.material.uniforms.uA.value = a; m.material.uniforms.uRot.value = rot;
  };
  return m;
}

// ---------------------------------------------------------------- the things that are drawn on the globe
const gc = (a, b, n, alt) => { const A = P(...a), B = P(...b), out = []; for (let i = 0; i < n; i++) { const u = i / (n - 1); out.push(A.clone().lerp(B, u).normalize().multiplyScalar(1 + alt(u))); } return out; };
const DELHI = [28.6, 77.2], MANILA = [14.6, 121.0];
// flight
const flight = line(gc(DELHI, MANILA, 90, (u) => .004 + Math.sin(Math.PI * u) * .075), .0075, SAFFRON, SAFFRON, 3.0, 34);
const flightSh = new THREE.Mesh(ribbon(gc(DELHI, MANILA, 90, () => .003), .012).g, lineMat(0x02060d, false, .8)); flightSh.renderOrder = 28; flightSh.visible = false; scene.add(flightSh);
// four real landfalls on India's east coast, each track up to just past its landfall
const HERO = ["ap", "tn", "od", "wb"].map((k) => {
  const h = GEO.hero[k], raw = h.p.slice(0, Math.min(h.p.length, h.land + 3)), pts = raw.filter((_, i) => i % 4 === 0 || i === raw.length - 1);
  return { k, h, ln: line(path(pts, 120, .006), .0048, WHITE, RED, 5, 36), cy: cyclone(), sid: { ap: 14, tn: 15, od: 16, wb: 17 }[k] };
});
const heroCy = cyclone();
// every named Western Pacific storm that crossed the Philippines or Vietnam
const WP = GEO.wp.filter((s) => s.p.length > 3).map((s) => ({ s, ln: line(path(s.p, Math.max(30, s.p.length * 3), .006), .0036, CREAM, RED, 4.5, 36), hd: dot(RED, .03) }));
// prediction: Dana's track, a cone that widens toward landfall
const DANA = GEO.hero.od, danaRaw = DANA.p.slice(0, DANA.land + 3);
const danaPts = path(danaRaw.filter((_, i) => i % 7 === 0 || i === danaRaw.length - 1), 140, .006);
const danaLn = line(danaPts, .004, WHITE, WHITE, 4, 36);
const coneFrom = 0.10;
const cone = new THREE.Mesh(ribbon(danaPts.map((p) => p.clone().multiplyScalar(.9985)), (u) => .004 + Math.max(0, u - coneFrom) * .105).g, lineMat(CREAM, false, .02));
cone.material.uniforms.uFill.value = .15; cone.material.uniforms.uEdge.value = .03; cone.renderOrder = 33; cone.visible = false; scene.add(cone);
const predCy = cyclone();
// coastal villages (Odisha coast) and the shelters inland of them
const VILL = [[19.27, 84.90], [19.58, 85.32], [19.80, 85.82], [19.90, 86.12], [20.05, 86.42], [20.28, 86.66], [20.55, 86.76], [20.80, 86.92], [21.20, 86.88], [21.50, 87.05]];
const SHEL = VILL.map(([la, lo], i) => [la + .30 + (i % 2) * .07, lo - .34 - (i % 3) * .05]);
const ROUTES = VILL.map((v, i) => line(path([v, [(v[0] + SHEL[i][0]) / 2 + .05, (v[1] + SHEL[i][1]) / 2 + .06], SHEL[i]], 24, .003), .0011, TEAL, TEAL, 3.2, 36));
const evacCy = cyclone();
// the sea lane: Indian Ocean -> Strait of Malacca -> South China Sea
const LANE_W = [[9, 58], [7.2, 68], [5.6, 80.4], [5.9, 90], [6.1, 95.0], [5.0, 98.2], [3.2, 100.6], [1.95, 102.5], [1.12, 103.75], [1.7, 104.9], [4.6, 107.3], [9.0, 110.9], [13.5, 113.7], [18.0, 116.3], [21.6, 118.9]];
const lanePts = path(LANE_W, 260, .0045);
const lane = line(lanePts, .0075, CREAM, SAFFRON, 4.6, 34);
const laneDash = new THREE.Mesh(ribbon(lanePts.map((p) => p.clone().multiplyScalar(1.0006)), .0034).g, lineMat(0x0b1626, false, .3));
laneDash.material.uniforms.uDash.value = 46; laneDash.renderOrder = 37; laneDash.visible = false; scene.add(laneDash);
const SHIPS = Array.from({ length: 13 }, () => dot(WHITE, .022));
const laneU = (lat, lon) => { const q = P(lat, lon, 1.0045); let b = 0, bd = 9; lanePts.forEach((p, i) => { const d = p.distanceTo(q); if (d < bd) { bd = d; b = i; } }); return lane.uOf(b); };
const U_MAL = laneU(5.0, 98.2), U_SCS = laneU(4.6, 107.3);
// China's claim line (nine dashes, approximate)
const CLAIM_W = [[16.0, 109.5], [12.0, 110.3], [7.5, 108.3], [4.6, 109.6], [3.5, 112.3], [7.3, 115.5], [10.5, 118.3], [15.0, 119.2], [18.5, 120.0], [21.0, 121.5]];
const claimPts = path(CLAIM_W, 200, .005);
const DASH_AT = [[16.0, 109.5], [12.0, 110.3], [7.5, 108.3], [3.5, 112.3], [7.3, 115.5], [10.5, 118.3], [15.0, 119.2], [18.5, 120.0], [21.0, 121.5]];
const claimU = (la, lo) => { const q = P(la, lo, 1.005); let b = 0, bd = 9; claimPts.forEach((p, i) => { const d = p.distanceTo(q); if (d < bd) { bd = d; b = i; } }); return b; };
const DASHES = DASH_AT.map(([la, lo]) => { const c = claimU(la, lo), a = Math.max(0, c - 9), b = Math.min(claimPts.length - 1, c + 9); return line(claimPts.slice(a, b + 1), .0085, RED, RED, 4.5, 38); });
const claimFill = (() => {
  const c = P(12, 114.2), pos = [], idx = [], R = 3;
  claimPts.forEach((b) => { for (let r = 0; r <= R; r++) { const p = c.clone().lerp(b.clone().normalize(), r / R).normalize().multiplyScalar(1.0035); pos.push(p.x, p.y, p.z); } });
  for (let i = 0; i < claimPts.length - 1; i++) for (let r = 0; r < R; r++) { const a = i * (R + 1) + r, b = a + 1, d = a + R + 1, e = d + 1; idx.push(a, b, e, a, e, d); }
  const g = new THREE.BufferGeometry(); g.setAttribute("position", new THREE.Float32BufferAttribute(pos, 3)); g.setIndex(idx);
  const m = new THREE.Mesh(g, new THREE.MeshBasicMaterial({ color: RED, transparent: true, opacity: 0, depthWrite: false, side: THREE.DoubleSide }));
  m.renderOrder = 32; m.visible = false; scene.add(m); return m;
})();
// Act East: Delhi to every ASEAN capital
const CAPS = [[19.75, 96.1], [13.75, 100.5], [17.97, 102.63], [21.03, 105.85], [11.55, 104.9], [3.14, 101.69], [1.35, 103.82], [-6.2, 106.85], [4.9, 114.94], [14.6, 121.0], [-8.56, 125.57]];
const ACT = CAPS.map((c) => { const d = P(...DELHI).angleTo(P(...c)); return line(gc(DELHI, c, 70, (u) => .004 + Math.sin(Math.PI * u) * d * .16), .0056, SAFFRON, SAFFRON, 4.0, 34); });
const ACTD = CAPS.map(() => dot(WHITE, .035));

// ---------------------------------------------------------------- labels (HTML, placed by projecting their anchor)
const LB = document.getElementById("gl-labels"), LAB = [];
function lab(o) {
  const el = document.createElement("div");
  el.className = "gl-l " + o.cls; if (o.col) el.style.color = o.col;
  const dx = o.dx || 0, dy = o.dy || 0;
  let h = "";
  if (o.ping) h += '<i class="rg"></i><i class="rg"></i>';
  if (o.cls.includes("lab") || o.cls.includes("tag") || o.ping || o.pt) h += '<i class="pt"></i>';
  if (dx || dy) { const L = Math.max(0, Math.hypot(dx, dy) - 8); h += `<i class="ld" style="width:${L.toFixed(1)}px;--a:${Math.atan2(dy, dx).toFixed(4)}rad"></i>`; }
  if (o.html) h += `<span class="tx" style="left:${dx}px;top:${dy}px;--tx:${o.al === "c" ? "-50%" : dx < 0 ? "-100%" : "0%"}">${o.html}</span>`;
  el.innerHTML = h; LB.appendChild(el);
  const L = { ...o, el, p: P(o.lat, o.lon, 1 + (o.alt || .004)), rg: [...el.querySelectorAll(".rg")], tx: el.querySelector(".tx") };
  LAB.push(L); return L;
}
const flag = (c) => `<img src="assets/img/flags/${c}.svg" alt="">`;
const R0 = AE.rise0, RS = AE.riseStep;
// the 11 members, in the order they rise: id, flag, name, label anchor, label offset
const ASEAN = [[7, "ph", "Philippines", 16.6, 121.3, 44, -22], [10, "vn", "Vietnam", 14.6, 108.7, 26, 8], [4, "la", "Laos", 19.6, 102.4, -18, -74],
  [2, "kh", "Cambodia", 12.2, 104.9, -40, 58], [9, "th", "Thailand", 15.6, 100.9, -84, 10], [6, "mm", "Myanmar", 21.2, 96.2, -46, 0],
  [5, "my", "Malaysia", 4.3, 102.0, -64, -6], [8, "sg", "Singapore", 1.33, 103.83, -70, 56], [1, "bn", "Brunei", 4.6, 114.7, 46, -58],
  [3, "id", "Indonesia", -1.6, 113.6, 40, 34], [11, "tl", "Timor-Leste", -8.8, 125.9, 16, -52]];
ASEAN.forEach(([id, fl, name, la, lo, dx, dy], i) => lab({ cls: "lab", col: "#fff", html: flag(fl) + name, lat: la, lon: lo, alt: .016, dx, dy, w: [[R0 + i * RS + .12, 13.45]] }));
lab({ cls: "lab", col: "#FFA23A", html: flag("in") + "India", lat: DELHI[0], lon: DELHI[1], dx: 30, dy: 44, ping: 1, w: [[3.55, 6.0]] });
lab({ cls: "lab", col: "#fff", html: flag("ph") + "Philippines", lat: MANILA[0], lon: MANILA[1], dx: -34, dy: -58, ping: 1, w: [[4.95, 6.0]] });
lab({ cls: "sea", html: "Bay of<br>Bengal", lat: 13.5, lon: 88.5, al: "c", w: [[3.9, 5.6]] });
lab({ cls: "sea", html: "South<br>China Sea", lat: 12.5, lon: 114, al: "c", w: [[4.5, 5.9]] });
lab({ cls: "stamp", html: "<small>India</small>Member nahi", lat: 21.5, lon: 79, alt: .012, al: "c", w: [[14.05, 15.75]] });
// Bay of Bengal
lab({ cls: "sea", html: "Bay of Bengal", lat: 18.6, lon: 89.6, al: "c", w: [[47.25, 52.6]] });
const STL = { ap: ["Andhra Pradesh", 16.3, 79.6, -34, 8], tn: ["Tamil Nadu", 11.2, 78.7, -34, 10], od: ["Odisha", 20.6, 84.6, -30, -16], wb: ["West Bengal", 23.4, 87.9, 30, -34] };
const STT = { ap: 52.3, tn: 52.98, od: 54.4, wb: 55.4 };
HERO.forEach((h) => {
  const [name, la, lo, dx, dy] = STL[h.k];
  lab({ cls: "lab", col: "#fff", html: name, lat: la, lon: lo, alt: .016, dx, dy, w: [[STT[h.k] + .5, 56.7]] });
  const mid = h.h.p[Math.max(0, h.h.land - (h.k === "tn" ? 16 : 9))];
  h.tag = lab({ cls: "tag", col: "#F0484B", html: `${h.h.n} <b>${h.h.y}</b>`, lat: mid[0], lon: mid[1], dx: { ap: 50, tn: 46, od: 54, wb: 50 }[h.k], dy: { ap: 30, tn: 44, od: 26, wb: -30 }[h.k], w: [[STT[h.k] + .15, 56.7]] });
});
// Philippines + Vietnam
lab({ cls: "lab big", col: "#fff", html: flag("ph") + "Philippines", lat: 17.2, lon: 121.4, alt: .016, dx: 2, dy: -70, w: [[62.66, 69.6]] });
lab({ cls: "lab big", col: "#fff", html: flag("vn") + "Vietnam", lat: 16.2, lon: 107.8, alt: .016, dx: -44, dy: -80, w: [[63.22, 69.6]] });
lab({ cls: "sea", html: "South<br>China Sea", lat: 11.5, lon: 114, al: "c", w: [[60.4, 64.0]] });
lab({ cls: "sea", html: "Philippine<br>Sea", lat: 15.5, lon: 127.6, al: "c", w: [[60.6, 64.0]] });
// prediction
lab({ cls: "sea", html: "Bay of Bengal", lat: 13.6, lon: 91.5, al: "c", w: [[73.7, 80.5]] });
lab({ cls: "lab", col: "#FFA23A", html: "Odisha", lat: 20.7, lon: 84.6, dx: -26, dy: -30, w: [[74.6, 80.5]] });
lab({ cls: "tag", col: "#F1E6D0", html: "Forecast cone", lat: 17.9, lon: 89.9, dx: 60, dy: -34, w: [[75.0, 80.5]] });
const landTag = lab({ cls: "tag hot", col: "#F0484B", html: "Landfall <b id='gl-eta'>T-72 hrs</b>", lat: DANA.p[DANA.land][0], lon: DANA.p[DANA.land][1], dx: -40, dy: 74, ping: 1, w: [[75.5, 80.5]] });
VILL.forEach(([la, lo], i) => lab({ cls: "vil", col: "#FFA23A", lat: la, lon: lo, ping: 1, pt: 1, w: [[79.0 + i * .1, 80.5], [81.0 + i * .11, 82.9], [85.0, 87.5]] }));
SHEL.forEach(([la, lo], i) => lab({ cls: "shel", col: "#39D0C0", lat: la, lon: lo, pt: 1, w: [[85.75 + i * .07, 87.5]] }));
lab({ cls: "tag", col: "#FFA23A", html: "Coastal villages", lat: VILL[3][0], lon: VILL[3][1], dx: 70, dy: 84, w: [[81.5, 82.9]] });
lab({ cls: "tag", col: "#39D0C0", html: "Cyclone shelters", lat: SHEL[6][0], lon: SHEL[6][1], dx: -60, dy: -64, w: [[86.0, 87.5]] });
lab({ cls: "sea", html: "Bay of Bengal", lat: 18.95, lon: 87.75, al: "c", w: [[81.2, 82.9]] });
// the sea lane, the claim
lab({ cls: "sea", html: "Indian<br>Ocean", lat: -1.5, lon: 82, al: "c", w: [[108.0, 113.4]] });
lab({ cls: "tag", col: "#F1E6D0", html: "Strait of Malacca", lat: 3.3, lon: 100.4, dx: -40, dy: 78, w: [[108.82, 113.4]] });
lab({ cls: "sea", html: "South<br>China Sea", lat: 14.0, lon: 114.6, al: "c", w: [[110.4, 113.4], [115.0, 122.0]] });
lab({ cls: "lab big", col: "#F0484B", html: flag("cn") + "China", lat: 32.5, lon: 120.3, alt: .016, dx: 22, dy: -22, w: [[121.06, 138]] });
lab({ cls: "lab", col: "#fff", html: flag("ph") + "Philippines", lat: 13.2, lon: 120.6, alt: .016, dx: 14, dy: -56, w: [[121.76, 138]] });
lab({ cls: "lab", col: "#fff", html: flag("vn") + "Vietnam", lat: 13.2, lon: 108.6, alt: .016, dx: -40, dy: 44, w: [[122.3, 138]] });
lab({ cls: "tag hot", col: "#F0484B", html: "Scarborough Shoal", lat: 15.15, lon: 117.75, dx: 24, dy: -46, ping: 1, w: [[122.4, 138]] });
lab({ cls: "tag hot", col: "#F0484B", html: "Paracel Islands", lat: 16.5, lon: 112.0, dx: -18, dy: -62, ping: 1, w: [[123.0, 138]] });
lab({ cls: "tag hot", col: "#F0484B", html: "Spratly Islands", lat: 10.0, lon: 114.3, dx: 30, dy: 50, ping: 1, w: [[123.6, 138]] });
lab({ cls: "tag", col: "#F0484B", html: "Claim line <i>approx.</i>", lat: 10.5, lon: 118.3, dx: 40, dy: -34, w: [[126.6, 138]] });
// Act East
const plane = document.createElement("div"); plane.className = "gl-plane";
plane.innerHTML = '<svg viewBox="-20 -20 40 40" width="54" height="54"><path d="M17 0 L-9 -11 L-5 -1.2 L-15 0 L-5 1.2 L-9 11 Z" fill="#fff"/></svg>';
LB.appendChild(plane);

// ---------------------------------------------------------------- camera: t, sub-camera lat/lon, distance, target lat/lon
const CAM = [[3.2, 21, 79, 2.9, 24, 79.5], [3.6, 21, 79, 2.9, 24, 79.5], [5.3, 14, 101, 3.7, 17, 101], [7.2, 2, 112.5, 4.75, 6, 112.5], [13.5, 2, 113, 4.62, 6, 113],
  [14.4, 8, 95, 5.0, 12.5, 95], [15.8, 8.5, 94.5, 4.9, 13, 94.5],
  [25.0, 8, 97, 5.4, 12, 97], [29.8, 8, 104, 5.2, 12, 104],
  [39.8, 16, 79, 3.7, 19, 79], [46.3, 14, 84, 3.3, 18, 84],
  [48.3, -7, 93.5, 1.78, 14.5, 88.8], [52.1, -5, 92.5, 1.74, 15.5, 87.6], [53.1, 11.5, 86.3, 2.8, 15.6, 84.3], [56.3, 12, 86, 2.68, 16, 84.3], [56.9, 15, 85, 1.6, 18, 84.5],
  [59.3, 8, 112, 3.9, 12, 112], [62.4, 9, 114, 3.5, 13, 114], [69.6, 10.5, 114.5, 3.15, 14, 114.5],
  [73.4, -1, 95, 1.95, 17.6, 88.4], [77.4, 1, 94.2, 1.9, 18.2, 87.9], [80.3, 2.5, 93.6, 1.86, 18.7, 87.5], [81.3, 16.9, 88.7, 1.40, 20.25, 86.2], [83.0, 17.1, 88.5, 1.385, 20.3, 86.2],
  [84.9, 17.5, 88.9, 1.39, 20.4, 86.1], [87.5, 18.0, 88.5, 1.36, 20.5, 86.0],
  [105.2, -2, 92, 4.4, 5, 94], [107.8, -1, 93, 4.3, 5.5, 95], [109.0, -1, 99, 3.5, 4, 100], [111.6, 2, 108, 3.6, 8, 108.5], [113.4, 3, 110, 3.5, 9, 110],
  [114.9, 2, 110, 4.15, 7, 110], [116.9, 2.5, 110, 4.05, 7.5, 110], [119.6, 5, 114, 3.0, 13, 114], [129.6, 6.5, 114.3, 2.82, 13.5, 114.3], [138.0, 7, 114.6, 2.75, 13.5, 114.6],
  [141.9, 8, 95, 4.7, 12, 95], [150.6, 8, 100, 4.5, 12, 100],
  [168.2, 10, 97, 3.5, 13, 97], [169.0, 10, 97, 3.5, 13, 97], [173.4, 9, 99, 6.6, 9, 99], [176, 9, 100, 6.8, 9, 100]];
const OY = 70;                                                 // the map sits a little above centre (captions live below)
function cam(t) {
  let i = 0; while (i < CAM.length - 2 && CAM[i + 1][0] <= t) i++;
  const a = CAM[i], b = CAM[i + 1], x = easeIO(win(t, a[0], b[0]));
  const k = (j) => lerp(a[j], b[j], x);
  const drift = Math.sin(t * .23) * .35, d = k(3) * (1 + Math.sin(t * .31) * .004);
  camera.position.copy(P(k(1), k(2) + drift, d));
  camera.up.set(0, 1, 0);
  camera.lookAt(P(k(4), k(5) + drift * .6));
  camera.setViewOffset(W, H, 0, OY, W, H);
  camera.updateMatrixWorld(true);
}

// ---------------------------------------------------------------- the schedule
const AID = ASEAN.map((a) => a[0]);
const up = (id, h) => { if (h > Hh[id]) Hh[id] = h; };
function heights(t) {
  Hh.fill(0);
  for (let i = 0; i < NID; i++) Hc[i].copy(rgb(i === 12 ? SAFFRON : i === 13 ? RED : i >= 14 ? RED : TEAL));
  if (t < 20) Hc[12].copy(rgb(CREAM));
  AID.forEach((id, i) => up(id, seg(t, R0 + i * RS, 15.8, .5, .3)));
  up(12, .5 * seg(t, 13.8, 15.8));
  AID.forEach((id) => up(id, .5 * seg(t, 25.2, 30.0)));
  up(12, .5 * seg(t, 25.2, 30.0));
  up(14, seg(t, STT.ap + .55, 56.9)); up(15, seg(t, STT.tn + .55, 56.9)); up(16, seg(t, STT.od + .5, 56.9)); up(17, seg(t, STT.wb + .4, 56.9));
  AID.forEach((id) => up(id, .2 * seg(t, 60.3, 69.7)));
  up(7, seg(t, 62.6, 69.7)); up(10, seg(t, 63.2, 69.7));
  if (t > 70 && t < 90) { Hc[16].copy(rgb(SAFFRON)); up(16, .3 * seg(t, 78.9, 80.8)); }
  const low = lerp(.8, .28, ease(win(t, 117.4, 119.2)));
  AID.forEach((id, i) => up(id, low * seg(t, 115.0 + i * .05, 138.2)));
  up(7, .85 * seg(t, 115.0, 138.2)); up(10, .85 * seg(t, 115.05, 138.2));
  up(13, seg(t, 121.0, 138.2, .6, .3));
  AID.forEach((id) => up(id, .4 * seg(t, 142.2, 150.8)));
  up(12, .6 * seg(t, 142.2, 150.8));
  up(12, seg(t, 168.6, 190, .6));
  AID.forEach((id, i) => up(id, .8 * seg(t, 168.9 + i * .06, 190)));
  const mx = Math.max(...Hh);
  uDim.value = Math.min(1, mx * 1.2);
  shells.forEach((s, k) => { s.visible = mx > k / NSH + .0005; });
}
const tmp = new THREE.Vector3(), tmp2 = new THREE.Vector3();
function drawn(t) {
  // flight
  const fp = easeIO(win(t, 3.65, 5.25)), fa = 1 - ease(win(t, 5.75, 6.25));
  flight.set(fp, t > 3.4 && t < 6.3 ? fa : 0);
  flightSh.visible = t > 3.6 && t < 6.3; flightSh.material.uniforms.uHead.value = fp; flightSh.material.uniforms.uA.value = .4 * fa;
  const pv = t > 3.62 && t < 5.7;
  plane.style.opacity = pv ? seg(t, 3.62, 5.7, .15, .3) : 0;
  if (pv) {
    flight.at(Math.min(.995, fp), tmp).project(camera); flight.at(Math.min(1, fp + .012), tmp2).project(camera);
    const x = (tmp.x * .5 + .5) * W, y = (-tmp.y * .5 + .5) * H;
    plane.style.transform = `translate(${x.toFixed(1)}px, ${y.toFixed(1)}px) rotate(${Math.atan2(-(tmp2.y - tmp.y) * H, (tmp2.x - tmp.x) * W).toFixed(4)}rad)`;
  }
  // the Bay of Bengal cyclone, then the four real tracks
  const ca = seg(t, 48.55, 52.7, .9, .5);
  if (ca > 0) { const u = easeIO(win(t, 49.6, 52.6)); heroCy.put(P(lerp(11.2, 15.4, u), lerp(90.6, 85.6, u)), lerp(.05, .082, ease(win(t, 48.55, 50.2))), ca, t * 1.5); } else heroCy.visible = false;
  HERO.forEach((h) => {
    const t0 = STT[h.k], p = ease(win(t, t0, t0 + .95)), a = seg(t, t0, 56.9, .15, .3);
    h.ln.set(p, a, 0, .5);
    const ua = a * (1 - ease(win(t, t0 + .9, t0 + 1.5)));
    if (ua > .01) h.cy.put(h.ln.at(p, tmp), .034, ua, t * 2.4 + t0); else h.cy.visible = false;
  });
  // Western Pacific tracks
  WP.forEach((w, i) => {
    const t0 = 64.05 + i * (3.3 / WP.length), p = ease(win(t, t0, t0 + 1.5)), a = seg(t, t0, 69.7, .12, .3);
    w.ln.set(p, a * .9, 0, .34);
    place(w.hd, w.ln.at(p, tmp), a * (p < .995 ? 1 : 0), .03);
  });
  // prediction and preparation
  const pa = seg(t, 73.5, 80.6, .4, .3);
  if (pa > 0) {
    const u = lerp(.12, .40, win(t, 73.5, 80.6));
    danaLn.set(1, pa * .55, u, .3); danaLn.core.uniforms.uDash.value = 34; danaLn.core.uniforms.uPh.value = t * .9;
    predCy.put(danaLn.at(u, tmp), .058, pa, t * 1.7);
    const cp = ease(win(t, 74.2, 75.7));
    cone.visible = cp > 0; cone.material.uniforms.uTail.value = u; cone.material.uniforms.uHead.value = lerp(u, 1, cp); cone.material.uniforms.uA.value = pa;
  } else { danaLn.set(0, 0); predCy.visible = false; cone.visible = false; }
  const eta = document.getElementById("gl-eta");
  if (eta && t > 75 && t < 81) { const h = "T-" + Math.round(lerp(72, 57, win(t, 75.6, 80.4))) + " hrs"; if (eta.textContent !== h) eta.textContent = h; }
  // evacuation
  const ea = seg(t, 84.9, 87.6, .3, .2);
  ROUTES.forEach((r, i) => r.set(ease(win(t, 85.35 + i * .07, 86.2 + i * .07)), ea, 0, .3));
  if (ea > 0) evacCy.put(P(lerp(19.3, 19.55, win(t, 84.9, 87.6)), lerp(88.55, 88.3, win(t, 84.9, 87.6))), .03, ea * .95, t * 1.9); else evacCy.visible = false;
  // the sea lane
  const la = seg(t, 107.85, 138.2, .2, .4) * lerp(1, .55, ease(win(t, 119, 121)));
  const lp = t < 108.85 ? lerp(0, U_MAL, win(t, 107.9, 108.85)) : t < 110.3 ? lerp(U_MAL, U_SCS, win(t, 108.85, 110.3)) : lerp(U_SCS, 1, ease(win(t, 110.3, 111.9)));
  lane.set(lp, la, 0, .5);
  laneDash.visible = la > .01; laneDash.material.uniforms.uHead.value = lp; laneDash.material.uniforms.uA.value = la * .85; laneDash.material.uniforms.uPh.value = t * 1.6;
  SHIPS.forEach((s, i) => { const u = (i / SHIPS.length + t * .028) % 1; place(s, lane.at(u, tmp), u < lp - .01 ? la : 0, .024); });
  // the claim line
  DASHES.forEach((d, i) => { const t0 = 125.35 + i * .25; d.set(ease(win(t, t0, t0 + .3)), seg(t, t0, 138.2, .1, .3) * (.86 + .14 * Math.sin(t * 5 + i)), 0, .6); });
  const fa2 = seg(t, 127.0, 138.2, .8, .3);
  claimFill.visible = fa2 > .01; claimFill.material.opacity = fa2 * .15;
  // Act East
  ACT.forEach((a, i) => { const t0 = 169.0 + i * .13, p = easeIO(win(t, t0, t0 + 1.1)); a.set(p, t > 168.9 ? 1 : 0, 0, .5); place(ACTD[i], P(CAPS[i][0], CAPS[i][1], 1.012), p > .97 ? 1 : 0, .034); });
}
function labels(t) {
  for (const L of LAB) {
    let p = 0;
    for (const [a, b] of L.w) p = Math.max(p, seg(t, a, b, .35, .22));
    const vis = p > .004 && seen(L.p);
    if (!vis) { if (L.on !== false) { L.el.style.opacity = 0; L.on = false; } continue; }
    L.on = true;
    tmp.copy(L.p).project(camera);
    L.el.style.opacity = 1;
    L.el.style.transform = `translate(${((tmp.x * .5 + .5) * W).toFixed(1)}px, ${((-tmp.y * .5 + .5) * H).toFixed(1)}px)`;
    L.el.style.setProperty("--p", p.toFixed(3));
    L.rg.forEach((r, i) => { const ph = (t * .85 + i * .5 + L.lat * .37) % 1; r.style.transform = `scale(${(.35 + ph * 1.5).toFixed(3)})`; r.style.opacity = ((1 - ph) * .85 * p).toFixed(3); });
  }
}
const shown = (t) => AE.gw.some(([a, b]) => t >= a - .05 && t <= b + .05);
function renderAt(t) {
  window.__hfThreeTime = t;
  if (!shown(t)) return;
  cam(t); heights(t); drawn(t); labels(t);
  renderer.render(scene, camera);
}

// ---------------------------------------------------------------- load, compile, first frame
const ready = (async () => {
  const L = new THREE.TextureLoader();
  const [tb, tp, ti] = await Promise.all([L.loadAsync("assets/img/globe_base.jpg"), L.loadAsync("assets/img/patch_rgb.jpg"), L.loadAsync("assets/img/patch_id.png")]);
  const an = Math.min(4, renderer.capabilities.getMaxAnisotropy());
  for (const x of [tb, tp]) { x.colorSpace = THREE.NoColorSpace; x.anisotropy = an; x.minFilter = THREE.LinearMipmapLinearFilter; x.generateMipmaps = true; x.needsUpdate = true; }
  tb.wrapS = THREE.RepeatWrapping;
  ti.colorSpace = THREE.NoColorSpace; ti.minFilter = ti.magFilter = THREE.NearestFilter; ti.generateMipmaps = false; ti.needsUpdate = true;
  baseMat.uniforms.tMap.value = tb; patchMat.uniforms.tMap.value = tp;
  shells.forEach((s) => { s.material.uniforms.tId.value = ti; s.material.uniforms.tMap.value = tp; });
  if (document.fonts && document.fonts.ready) await document.fonts.ready;
  await Promise.all([...LB.querySelectorAll("img")].map((im) => im.decode ? im.decode().catch(() => 0) : 0));
  cam(60); renderer.compile(scene, camera);
  renderAt(window.__hfThreeTime || window.__SEG_T0 || 0);
})();
window.__hf = window.__hf || {};
window.__hf.buildReady = window.__hf.buildReady || {};
window.__hf.buildReady["scene"] = ready;
window.addEventListener("hf-seek", (e) => renderAt(e.detail.time + (window.__SEG_T0 || 0)));   // seg_*.html pages start at __SEG_T0
