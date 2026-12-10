// Area 51 shorts: the 3D insert shots (desert highway, the gate, the base on the dry lake, UFO, sensors).
// Shared engine: helpers, the geometry builder, the stylised lit material (soft toon bands, rim light, fog), sky with
// stars, sun shadows, dust puffs and the bloom/grade pass. Everything is a pure function of time.
import * as THREE from "three";

THREE.ColorManagement.enabled = false;
export const W = 1080, H = 1920;
export const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
export const lerp = (a, b, x) => a + (b - a) * x;
export const win = (t, a, b) => clamp((t - a) / (b - a));
export const ease = (x) => 1 - Math.pow(1 - clamp(x), 3);
export const easeIO = (x) => { x = clamp(x); return x * x * (3 - 2 * x); };
export const sstep = (a, b, x) => { x = clamp((x - a) / (b - a)); return x * x * (3 - 2 * x); };
export function rng(seed) {
  let a = seed >>> 0;
  return () => { a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
}
export const hex = (h) => [(h >> 16 & 255) / 255, (h >> 8 & 255) / 255, (h & 255) / 255];
export const mul = (c, k) => [c[0] * k, c[1] * k, c[2] * k];
export const mix3 = (a, b, x) => [lerp(a[0], b[0], x), lerp(a[1], b[1], x), lerp(a[2], b[2], x)];
const V3 = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z);

// ---------------------------------------------------------------- shared uniforms (one object, every material points at it)
export const U = {
  uT: { value: 0 }, uWind: { value: 0 }, uWDir: { value: new THREE.Vector2(1, 0) },
  uSun: { value: V3(.4, .8, .3).normalize() }, uSunC: { value: V3(1, 1, 1) }, uSkyC: { value: V3() }, uGndC: { value: V3() },
  uRimC: { value: V3() }, uFogC: { value: V3() }, uFogD: { value: .01 }, uFlash: { value: 0 }, uLevel: { value: -99 },
  uClipY: { value: -999 }, uToon: { value: .55 }, uEmis: { value: 1 }, uFoamC: { value: V3(.9, .93, .92) },
  uZenC: { value: V3() }, uHorC: { value: V3() }, uCloudD: { value: V3() }, uCloudL: { value: V3() }, uCloudAmt: { value: 1 },
  uCloudSp: { value: .02 }, uSunGlow: { value: V3() }, uWorld: { value: 0 },
  uShal: { value: V3() }, uDeep: { value: V3() }, uDepthF: { value: 2 }, uWaveA: { value: 1 }, uRain: { value: 0 },
  uRefl: { value: null }, uReflM: { value: new THREE.Matrix4() }, uMirror: { value: 0 }, uSpec: { value: 1 }, uCaps: { value: 0 },
  uWv: { value: [new THREE.Vector4(), new THREE.Vector4(), new THREE.Vector4(), new THREE.Vector4()] },
  uWo: { value: [new THREE.Vector2(), new THREE.Vector2(), new THREE.Vector2(), new THREE.Vector2()] },
  uWake: { value: [new THREE.Vector4(), new THREE.Vector4(), new THREE.Vector4(), new THREE.Vector4()] },
  uWakeL: { value: [new THREE.Vector2(), new THREE.Vector2(), new THREE.Vector2(), new THREE.Vector2()] },
  uRainLen: { value: 1 }, uRainSp: { value: 22 }, uRainSl: { value: .5 }, uRainA: { value: .3 },
  uDeb: { value: 0 }, uStars: { value: 0 }, uHaze: { value: 0 }, uMoon: { value: V3(0, 1, 0) },
  uWet: { value: 0 }, uWall: { value: 0 }, uCloudK: { value: .38 },
  uShadow: { value: null }, uShM: { value: new THREE.Matrix4() }, uShK: { value: 0 }, uStreak: { value: 0 }, uMist: { value: 0 },
};

// value noise (JS side, for the terrain and scattering)
const _h = (x, y) => { const s = Math.sin(x * 127.1 + y * 311.7) * 43758.5453; return s - Math.floor(s); };
export function vn(x, y) { const i = Math.floor(x), j = Math.floor(y), fx = x - i, fy = y - j, u = fx * fx * (3 - 2 * fx), v = fy * fy * (3 - 2 * fy);
  return lerp(lerp(_h(i, j), _h(i + 1, j), u), lerp(_h(i, j + 1), _h(i + 1, j + 1), u), v); }
export function fbmJ(x, y, o = 4) { let a = .5, s = 0; for (let i = 0; i < o; i++) { s += a * vn(x, y); x = x * 2.03 + 17.1; y = y * 2.03 + 9.3; a *= .5; } return s; }
// the desert world: a flat valley, the dry lake bed (playa) with the base, a highway, a dirt road to the gate, hills, a ring of mountains
export const HWY_Z = 620, GATE_Z = 210, PLAYA = [0, -300, 760, 330], HILLS = [[92, 168, 15, 46], [-150, 300, 22, 80], [330, 330, 30, 110], [-380, 420, 34, 140], [210, 520, 16, 70]];
export const playaK = (x, z) => { const dx = (x - PLAYA[0]) / PLAYA[2], dz = (z - PLAYA[1]) / PLAYA[3]; return 1 - sstep(.78, 1.05, Math.sqrt(dx * dx + dz * dz)); };
export function hD(x, z) {
  const r = Math.hypot(x, z * .92);
  let h = (fbmJ(x * .006, z * .006, 3) - .47) * 3.4 + (vn(x * .05, z * .05) - .5) * .28;
  for (const [hx, hz, hh, hr] of HILLS) { const d2 = (x - hx) * (x - hx) + (z - hz) * (z - hz); h += hh * Math.exp(-d2 / (hr * hr)) * (.75 + .5 * vn(x * .03, z * .03)); }
  const m = sstep(640, 1300, r + (fbmJ(x * .0017 + 3, z * .0017 + 7, 3) - .5) * 420);
  const ridge = 1 - Math.abs(2 * fbmJ(x * .0031 + 11, z * .0031 + 5, 4) - 1);
  h += m * (40 + 250 * ridge * ridge + 60 * fbmJ(x * .009, z * .009, 3));
  const flat = Math.max(playaK(x, z), 1 - sstep(15, 36, Math.abs(z - HWY_Z)), (1 - sstep(12, 30, Math.abs(x))) * (1 - sstep(HWY_Z - 5, HWY_Z + 5, z)) * sstep(-330, -290, z), 1 - sstep(34, 74, Math.hypot(x, z - GATE_Z)));
  return h * (1 - flat);
}

const COMMON = /* glsl */`
uniform float uT, uWind, uFogD, uFlash, uLevel, uClipY, uToon, uEmis, uWorld, uWet, uWall, uStars, uHaze;
uniform vec2 uWDir;
uniform vec3 uSun, uSunC, uSkyC, uGndC, uRimC, uFogC, uFoamC, uZenC, uHorC, uSunGlow;
float hash21(vec2 p) { p = fract(p * vec2(123.34, 456.21)); p += dot(p, p + 45.32); return fract(p.x * p.y); }
float vnoise(vec2 p) { vec2 i = floor(p), f = fract(p); f = f * f * (3. - 2. * f);
  return mix(mix(hash21(i), hash21(i + vec2(1., 0.)), f.x), mix(hash21(i + vec2(0., 1.)), hash21(i + vec2(1., 1.)), f.x), f.y); }
float fbm(vec2 p) { float a = .5, s = 0.; for (int i = 0; i < 4; i++) { s += a * vnoise(p); p = p * 2.03 + vec2(17.1, 9.3); a *= .5; } return s; }
vec3 skyGrad(vec3 d) {
  vec3 c = mix(uHorC, uZenC, pow(max(d.y, 0.), .55));
  float s = max(dot(d, uSun), 0.);
  return c + uSunGlow * (pow(s, 6.) * .35 + pow(s, 90.) * 1.1);
}
uniform sampler2D uShadow; uniform mat4 uShM; uniform float uShK;
float shadowAt(vec3 wp, vec3 n) {
  if (uShK < .01) return 1.;
  vec4 sc = uShM * vec4(wp + n * .09, 1.); vec3 p = sc.xyz / sc.w;
  if (p.x < .003 || p.x > .997 || p.y < .003 || p.y > .997 || p.z > 1.) return 1.;
  float s = 0., px = 1. / 2048.;
  s += step(p.z - .0016, texture2D(uShadow, p.xy + vec2(-.6, -.3) * px).r);
  s += step(p.z - .0016, texture2D(uShadow, p.xy + vec2(.5, -.7) * px).r);
  s += step(p.z - .0016, texture2D(uShadow, p.xy + vec2(.7, .4) * px).r);
  s += step(p.z - .0016, texture2D(uShadow, p.xy + vec2(-.4, .8) * px).r);
  s += step(p.z - .0016, texture2D(uShadow, p.xy).r);
  return mix(1., s / 5., uShK);
}
float fogF(vec3 wp) { float d = length(cameraPosition - wp); return 1. - exp(-pow(d * uFogD, 1.35)); }
vec3 fogMix(vec3 c, vec3 wp) {
  float d = length(cameraPosition - wp);
  float f = 1. - exp(-pow(d * uFogD, 1.35));
  return mix(c, uFogC * (1. + uFlash * .8), f);
}
`;

// ---------------------------------------------------------------- lit material
const LIT_V = /* glsl */`
attribute vec3 aC; attribute vec4 aW; attribute vec2 aM;
varying vec3 vC, vN, vWP; varying vec2 vM, vUv;
${COMMON}
void main() {
  vec4 wp = modelMatrix * vec4(position, 1.);
  #ifdef WIND
  float ph = aW.z;
  float g = uWind * (.78 + .22 * sin(uT * 1.9 + ph) + .1 * sin(uT * 4.7 + ph * 2.3));
  wp.xz += uWDir * (aW.x + aW.y) * g;
  wp.y -= (aW.x * .3 + aW.y * .42) * g * g;
  float fl = aW.w * (.2 + uWind);
  wp.y += fl * sin(uT * 12. + ph * 5. + wp.x * 2.1 + wp.z * 1.7);
  wp.xz += vec2(-uWDir.y, uWDir.x) * fl * .7 * sin(uT * 8.3 + ph * 3. + wp.y * 2.6);
  #endif
  vWP = wp.xyz; vN = normalize(mat3(modelMatrix) * normal); vC = aC; vM = aM; vUv = uv;
  gl_Position = projectionMatrix * viewMatrix * wp;
}`;
const LIT_F = /* glsl */`
varying vec3 vC, vN, vWP; varying vec2 vM, vUv;
${COMMON}
#ifdef MAP
uniform sampler2D uMap;
#endif
void main() {
  if (vWP.y < uClipY) discard;
  vec3 n = normalize(vN); if (!gl_FrontFacing) n = -n;
  vec3 base = vC;
  #ifdef MAP
  vec4 tx = texture2D(uMap, vUv); base = mix(base, tx.rgb, tx.a);
  #endif
  float oa = 1.;
  #ifdef CUT
  oa = tx.a; if (oa < .05) discard; base = tx.rgb;
  #endif
  float gr = vnoise(vWP.xz * 1.9 + vWP.y * 2.7), st = vnoise(vec2(dot(vWP.xz, vec2(3.3, 2.9)), vWP.y * .4));
  float vert = 1. - smoothstep(.3, .7, abs(n.y));
  float gloss = vM.y;
  if (vM.x < -.5) {                                                       // the ground: -1 sand and gravel, -2 cracked lake bed, -3 asphalt
    float cd = length(cameraPosition - vWP), nr = smoothstep(260., 30., cd);
    float nz = vnoise(vWP.xz * .11), fine = vnoise(vWP.xz * 6.3);
    if (vM.x > -1.5) {
      base *= .92 + .16 * nz + .08 * (fine - .5) * nr;
      base *= 1. - .13 * smoothstep(.62, .8, vnoise(vWP.xz * 17.)) * smoothstep(90., 12., cd);    // gravel
      base *= 1. + .05 * sin(vWP.x * 2.3 + vnoise(vWP.xz * .4) * 9.) * nr * smoothstep(.2, .8, nz);   // wind ripples
    } else if (vM.x > -2.5) {
      vec2 p = vWP.xz * .34, ip = floor(p), fp = fract(p); float d1 = 9., d2 = 9.;
      for (int j = -1; j <= 1; j++) for (int i = -1; i <= 1; i++) { vec2 g = vec2(float(i), float(j)), o = vec2(hash21(ip + g), hash21(ip + g + 31.7)); float d = length(g + o - fp); if (d < d1) { d2 = d1; d1 = d; } else if (d < d2) d2 = d; }
      base *= 1. - .2 * smoothstep(.07, .0, d2 - d1) * smoothstep(420., 40., cd);
      base *= .94 + .1 * nz + .04 * fine * nr;
    } else base *= .9 + .2 * fine * nr + .06 * nz;
  } else base *= 1. + (-.1 + .15 * gr + vert * (.08 * st - .04)) * (uWorld > .5 ? .5 : 1.);
  float sh = shadowAt(vWP, n);
  float wrap = clamp(dot(n, uSun) * .5 + .5, 0., 1.);
  float band = smoothstep(.40, .47, wrap) * .5 + smoothstep(.70, .77, wrap) * .5;
  float lit = mix(wrap * wrap, band, uToon) * sh;
  vec3 amb = mix(uGndC, uSkyC, n.y * .5 + .5) * mix(.82, 1., sh);
  vec3 c = base * (amb + uSunC * lit * (1. + uFlash * 2.6));
  vec3 v = normalize(cameraPosition - vWP);
  float rim = pow(1. - max(dot(n, v), 0.), 3.);
  c += uRimC * rim * (.35 + .65 * max(n.y, 0.)) * (1. + uFlash * 2.);
  vec3 hv = normalize(uSun + v);
  c += uSunC * pow(max(dot(n, hv), 0.), 28.) * gloss * (1. + uFlash * 3.) * sh;
  vec3 rr = reflect(-v, n); rr.y = abs(rr.y);
  c += skyGrad(rr) * gloss * (.1 + .5 * rim) * .55 * (1. + uFlash * 1.5);
  float d = vWP.y - uLevel;
  c *= mix(.58, 1., smoothstep(0., .6, d));
  c = mix(c, uFoamC * (amb + uSunC * .6), smoothstep(.07, 0., abs(d - .03)) * (vM.x < -.5 ? .16 : .7));
  c += base * max(vM.x, 0.) * uEmis;
  gl_FragColor = vec4(fogMix(c, vWP), oa);
}`;
export function litMat(o = {}) {
  const defines = {}; if (o.wind) defines.WIND = 1; if (o.map) defines.MAP = 1; if (o.cut) defines.CUT = 1;
  const uniforms = Object.assign({}, U); if (o.map) uniforms.uMap = { value: o.map };
  const m = new THREE.ShaderMaterial({ uniforms, defines, vertexShader: LIT_V, fragmentShader: LIT_F, side: THREE.DoubleSide });
  if (o.cut) m.alphaToCoverage = true;
  if (o.offset) { m.polygonOffset = true; m.polygonOffsetFactor = -o.offset; m.polygonOffsetUnits = -o.offset * 2; }
  return m;
}
// unlit, additive (link lines, pings, lightning)
export function glowMat(color, opacity = 1) {
  return new THREE.ShaderMaterial({
    uniforms: { uC: { value: V3(...color) }, uO: { value: opacity } }, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, side: THREE.DoubleSide,
    vertexShader: `attribute float aA; varying float vA; void main(){ vA = aA; gl_Position = projectionMatrix * modelViewMatrix * vec4(position,1.); }`,
    fragmentShader: `uniform vec3 uC; uniform float uO; varying float vA; void main(){ gl_FragColor = vec4(uC * uO * vA, 1.); }`,
  });
}
export function canvasTex(w, h, draw) {
  const c = document.createElement("canvas"); c.width = w; c.height = h; draw(c.getContext("2d"), w, h);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.NoColorSpace; t.anisotropy = 4; t.generateMipmaps = true; t.minFilter = THREE.LinearMipmapLinearFilter;
  return t;
}

// ---------------------------------------------------------------- geometry builder (merged, vertex coloured, flat shaded by default)
const _a = V3(), _b = V3(), _c = V3(), _n = V3(), _m = new THREE.Matrix4(), _q = new THREE.Quaternion(), _e = new THREE.Euler();
export class Geo {
  constructor() { this.p = []; this.n = []; this.c = []; this.w = []; this.m = []; this.uv = []; this.M = new THREE.Matrix4(); this.stack = []; this.wind = [0, 0, 0, 0]; this.mat = [0, 0]; this.windFn = null; }
  push(m) { this.stack.push(this.M.clone()); this.M.multiply(m); return this; }
  pop() { this.M.copy(this.stack.pop()); return this; }
  at(x, y, z, ry = 0, rx = 0, rz = 0, s = 1) { _e.set(rx, ry, rz, "YXZ"); _q.setFromEuler(_e); return this.push(new THREE.Matrix4().compose(V3(x, y, z), _q, V3(s, s, s))); }
  // one vertex: local point, (optional) local normal, colour
  _v(pt, col, nrm, w, uv) {
    _a.set(pt[0], pt[1], pt[2]).applyMatrix4(this.M); this.p.push(_a.x, _a.y, _a.z);
    this.n.push(nrm.x, nrm.y, nrm.z); this.c.push(col[0], col[1], col[2]);
    const ww = w || (this.windFn ? this.windFn(pt, _a) : this.wind); this.w.push(ww[0], ww[1], ww[2], ww[3]);
    this.m.push(this.mat[0], this.mat[1]); this.uv.push(uv ? uv[0] : 0, uv ? uv[1] : 0);
  }
  tri(a, b, c, col, o = {}) {
    const cs = Array.isArray(col[0]) ? col : [col, col, col];
    let n = o.n;
    if (!n) { _a.set(...a).applyMatrix4(this.M); _b.set(...b).applyMatrix4(this.M); _c.set(...c).applyMatrix4(this.M); _n.copy(_b.sub(_a)).cross(_c.sub(_a)).normalize(); n = [_n.clone(), _n, _n]; n[1] = n[2] = n[0]; }
    const w = o.w || [], uv = o.uv || [];
    this._v(a, cs[0], n[0], w[0], uv[0]); this._v(b, cs[1], n[1], w[1], uv[1]); this._v(c, cs[2], n[2], w[2], uv[2]);
    return this;
  }
  quad(a, b, c, d, col, o = {}) {
    const cs = Array.isArray(col[0]) ? col : [col, col, col, col], w = o.w || [], uv = o.uv || [], n = o.n;
    this.tri(a, b, c, [cs[0], cs[1], cs[2]], { w: [w[0], w[1], w[2]], uv: [uv[0], uv[1], uv[2]], n: n && [n[0], n[1], n[2]] });
    this.tri(a, c, d, [cs[0], cs[2], cs[3]], { w: [w[0], w[2], w[3]], uv: [uv[0], uv[2], uv[3]], n: n && [n[0], n[2], n[3]] });
    return this;
  }
  // box centred at (cx, cy, cz). ao darkens the bottom edge, top/bot override colours
  box(cx, cy, cz, sx, sy, sz, col, o = {}) {
    const x0 = cx - sx / 2, x1 = cx + sx / 2, y0 = cy - sy / 2, y1 = cy + sy / 2, z0 = cz - sz / 2, z1 = cz + sz / 2;
    const lo = mul(col, 1 - (o.ao || 0)), hi = col, top = o.top || col, s = o.side ? mul(col, o.side) : null;
    const lo2 = s ? mul(s, 1 - (o.ao || 0)) : lo, hi2 = s || hi;
    this.quad([x0, y0, z1], [x1, y0, z1], [x1, y1, z1], [x0, y1, z1], [lo, lo, hi, hi]);       // +z
    this.quad([x1, y0, z0], [x0, y0, z0], [x0, y1, z0], [x1, y1, z0], [lo, lo, hi, hi]);       // -z
    this.quad([x1, y0, z1], [x1, y0, z0], [x1, y1, z0], [x1, y1, z1], [lo2, lo2, hi2, hi2]);   // +x
    this.quad([x0, y0, z0], [x0, y0, z1], [x0, y1, z1], [x0, y1, z0], [lo2, lo2, hi2, hi2]);   // -x
    if (!o.noTop) this.quad([x0, y1, z1], [x1, y1, z1], [x1, y1, z0], [x0, y1, z0], top);
    if (o.bottom) this.quad([x0, y0, z0], [x1, y0, z0], [x1, y0, z1], [x0, y0, z1], lo);
    return this;
  }
  // tapered cylinder from a to b (any direction)
  cyl(a, b, ra, rb, seg, col, o = {}) {
    const A = V3(...a), B = V3(...b), ax = B.clone().sub(A).normalize();
    const u = Math.abs(ax.y) > .95 ? V3(1, 0, 0) : V3(0, 1, 0); const e1 = u.clone().cross(ax).normalize(), e2 = ax.clone().cross(e1);
    const cb = o.col2 || col, ring = (C, r, i) => { const t = i / seg * Math.PI * 2, d = e1.clone().multiplyScalar(Math.cos(t)).add(e2.clone().multiplyScalar(Math.sin(t))); return [d, [C.x + d.x * r, C.y + d.y * r, C.z + d.z * r]]; };
    for (let i = 0; i < seg; i++) {
      const [d0, a0] = ring(A, ra, i), [d1, a1] = ring(A, ra, i + 1), [, b0] = ring(B, rb, i), [, b1] = ring(B, rb, i + 1);
      const nn = o.smooth ? [this._nw(d0), this._nw(d1), this._nw(d1), this._nw(d0)] : null;
      this.quad(a0, a1, b1, b0, [col, col, cb, cb], { n: nn });
      if (o.cap) this.tri([B.x, B.y, B.z], b0, b1, o.capCol || cb);
      if (o.cap2) this.tri([A.x, A.y, A.z], a1, a0, o.capCol || col);
    }
    return this;
  }
  _nw(d) { return d.clone().transformDirection(this.M); }
  // low-poly ball, optionally squashed (sy) and only the top part (from = 0..1 of the latitude range)
  ball(c, r, col, o = {}) {
    const ns = o.seg || 7, nr = o.rings || 5, sy = o.sy || 1, sz = o.sz || 1, f0 = o.from || 0, f1 = o.to == null ? 1 : o.to;
    const P = (i, j) => { const th = i / ns * Math.PI * 2, ph = lerp(f0, f1, j / nr) * Math.PI; return [c[0] + r * Math.sin(ph) * Math.cos(th), c[1] + r * sy * Math.cos(ph), c[2] + r * sz * Math.sin(ph) * Math.sin(th)]; };
    const N = (p) => this._nw(V3(p[0] - c[0], (p[1] - c[1]) / sy, (p[2] - c[2]) / sz).normalize());
    for (let j = 0; j < nr; j++) for (let i = 0; i < ns; i++) {
      const a = P(i, j), b = P(i + 1, j), d = P(i, j + 1), e = P(i + 1, j + 1), cc = o.col2 ? mix3(col, o.col2, j / nr) : col;
      this.quad(a, b, e, d, cc, { n: o.smooth ? [N(a), N(b), N(e), N(d)] : null });
    }
    return this;
  }
  // smooth tube along points with per-point radius
  tube(pts, rad, seg, col, o = {}) {
    const P = pts.map((p) => V3(...p)), rings = [];
    for (let i = 0; i < P.length; i++) {
      const t = (P[Math.min(i + 1, P.length - 1)].clone().sub(P[Math.max(i - 1, 0)])).normalize();
      const u = Math.abs(t.y) > .95 ? V3(1, 0, 0) : V3(0, 1, 0), e1 = u.clone().cross(t).normalize(), e2 = t.clone().cross(e1);
      const r = typeof rad === "function" ? rad(i / (P.length - 1)) : rad, ring = [];
      for (let k = 0; k <= seg; k++) { const a = k / seg * Math.PI * 2, d = e1.clone().multiplyScalar(Math.cos(a)).add(e2.clone().multiplyScalar(Math.sin(a) * (o.flat || 1))); ring.push([d, [P[i].x + d.x * r, P[i].y + d.y * r, P[i].z + d.z * r]]); }
      rings.push(ring);
    }
    for (let i = 0; i < P.length - 1; i++) for (let k = 0; k < seg; k++) {
      const a = rings[i][k], b = rings[i][k + 1], c = rings[i + 1][k + 1], d = rings[i + 1][k];
      const cc = typeof col === "function" ? col(i / (P.length - 1), k / seg) : col;
      this.quad(a[1], b[1], c[1], d[1], cc, { n: o.smooth === false ? null : [this._nw(a[0]), this._nw(b[0]), this._nw(c[0]), this._nw(d[0])] });
    }
    return this;
  }
  // loft through sections (arrays of points, same length each)
  loft(secs, colFn, o = {}) {
    for (let i = 0; i < secs.length - 1; i++) for (let k = 0; k < secs[i].length - 1; k++) {
      const a = secs[i][k], b = secs[i + 1][k], c = secs[i + 1][k + 1], d = secs[i][k + 1];
      const col = colFn(i, k), uv = o.uv ? [o.uv(i, k), o.uv(i + 1, k), o.uv(i + 1, k + 1), o.uv(i, k + 1)] : undefined;
      if (o.flip) this.quad(a, d, c, b, col, { uv: uv && [uv[0], uv[3], uv[2], uv[1]] }); else this.quad(a, b, c, d, col, { uv });
    }
    return this;
  }
  geometry() {
    const g = new THREE.BufferGeometry();
    g.setAttribute("position", new THREE.Float32BufferAttribute(this.p, 3)); g.setAttribute("normal", new THREE.Float32BufferAttribute(this.n, 3));
    g.setAttribute("aC", new THREE.Float32BufferAttribute(this.c, 3)); g.setAttribute("aW", new THREE.Float32BufferAttribute(this.w, 4));
    g.setAttribute("aM", new THREE.Float32BufferAttribute(this.m, 2)); g.setAttribute("uv", new THREE.Float32BufferAttribute(this.uv, 2));
    return g;
  }
  mesh(material) { const m = new THREE.Mesh(this.geometry(), material); m.frustumCulled = false; return m; }
}

// ---------------------------------------------------------------- sky dome
export function makeSky() {
  const mat = new THREE.ShaderMaterial({
    uniforms: Object.assign({}, U), side: THREE.BackSide, depthWrite: false, depthTest: false,
    vertexShader: `varying vec3 vD; void main(){ vD = position; gl_Position = projectionMatrix * viewMatrix * vec4(position + cameraPosition, 1.); }`,
    fragmentShader: /* glsl */`
      varying vec3 vD; uniform vec3 uCloudD, uCloudL, uMoon; uniform float uCloudAmt, uCloudSp, uCloudK;
      ${COMMON}
      void main() {
        vec3 d = normalize(vD);
        vec3 c = skyGrad(d);
        vec2 uv = d.xz / (max(d.y, 0.) + .22) * .9 + uWDir * uT * uCloudSp;
        float n = fbm(uv * 1.3), n2 = fbm(uv * 3.1 + vec2(uT * uCloudSp * 2., 4.));
        float cl = smoothstep(.53 - uCloudK * .5, .53 + uCloudK * .5, n + n2 * .28 - .1);
        float edge = smoothstep(.0, .5, cl) * (1. - smoothstep(.5, 1., cl));
        vec3 cc = mix(uCloudL, uCloudD, smoothstep(.2, .95, cl));
        c = mix(c, cc, cl * uCloudAmt * smoothstep(-.02, .12, d.y));
        c += uCloudL * edge * .12 * uCloudAmt * smoothstep(.2, .4, uCloudK);
        if (uStars > .01) {
          vec3 a = abs(d); vec2 su = a.y > a.x && a.y > a.z ? d.xz / a.y : (a.x > a.z ? d.zy / a.x : d.xy / a.z); float fc = a.y > a.x && a.y > a.z ? 1. : (a.x > a.z ? 2. : 3.);
          for (int k = 0; k < 2; k++) {
            vec2 g = su * (k == 0 ? 46. : 90.) + fc * 13.7, ig = floor(g), fg = fract(g) - .5; float h = hash21(ig + float(k) * 7.3);
            vec2 o = (vec2(hash21(ig + 1.7), hash21(ig + 5.1)) - .5) * .7; float r = length(fg - o);
            float tw = .7 + .3 * sin(uT * (2. + h * 5.) + h * 40.);
            c += vec3(.9, .95, 1.) * smoothstep(k == 0 ? .11 : .09, 0., r) * step(k == 0 ? .82 : .7, h) * tw * uStars * (k == 0 ? 1.5 : .7) * (1. - cl * uCloudAmt) * smoothstep(.0, .25, d.y);
          }
          float md = dot(d, normalize(uMoon)); c += vec3(.95, .96, .9) * (smoothstep(.9991, .9994, md) + pow(max(md, 0.), 900.) * .25) * uStars;
        }
        c += uFlash * vec3(.55, .62, .85) * (.35 + .9 * cl) * (.4 + .6 * smoothstep(.5, -.1, d.y));
        c = mix(uFogC * (1. + uFlash * .8), c, smoothstep(-.03, .16, d.y));
        gl_FragColor = vec4(c, 1.);
      }`,
  });
  const m = new THREE.Mesh(new THREE.SphereGeometry(10, 24, 12), mat); m.frustumCulled = false; m.renderOrder = -10; return m;
}

// ---------------------------------------------------------------- sun shadows (one orthographic depth map)
export class Shadow {
  constructor(renderer, size = 2048) {
    this.renderer = renderer;
    this.rt = new THREE.WebGLRenderTarget(size, size, { depthBuffer: true });
    this.rt.depthTexture = new THREE.DepthTexture(size, size); this.rt.depthTexture.type = THREE.UnsignedIntType;
    this.rt.depthTexture.minFilter = this.rt.depthTexture.magFilter = THREE.NearestFilter;
    this.cam = new THREE.OrthographicCamera(-1, 1, 1, -1, 1, 1200);
    this.mat = new THREE.ShaderMaterial({ uniforms: Object.assign({}, U), defines: { WIND: 1 }, vertexShader: LIT_V, fragmentShader: `void main(){ gl_FragColor = vec4(1.); }`, side: THREE.DoubleSide, colorWrite: false });
    this.bias = new THREE.Matrix4().set(.5, 0, 0, .5, 0, .5, 0, .5, 0, 0, .5, .5, 0, 0, 0, 1);
  }
  render(scene, center, radius, hide) {
    const c = this.cam, s = U.uSun.value;
    c.left = -radius; c.right = radius; c.top = radius; c.bottom = -radius; c.near = 1; c.far = 1400; c.updateProjectionMatrix();
    c.position.set(center[0] + s.x * 600, center[1] + s.y * 600, center[2] + s.z * 600); c.up.set(0, 1, 0); c.lookAt(center[0], center[1], center[2]); c.updateMatrixWorld();
    U.uShM.value.copy(this.bias).multiply(c.projectionMatrix).multiply(c.matrixWorldInverse);
    hide.forEach((o) => { o._v2 = o.visible; o.visible = false; });
    const k = U.uShK.value; U.uShK.value = 0; U.uShadow.value = null;
    scene.overrideMaterial = this.mat;
    this.renderer.setRenderTarget(this.rt); this.renderer.clear(); this.renderer.render(scene, c); this.renderer.setRenderTarget(null);
    scene.overrideMaterial = null;
    hide.forEach((o) => { o.visible = o._v2; });
    U.uShK.value = k; U.uShadow.value = this.rt.depthTexture;
  }
}

// ---------------------------------------------------------------- post: HDR target, bloom, grade
export class Post {
  constructor(renderer) {
    this.renderer = renderer;
    const mk = (w, h, o = {}) => new THREE.WebGLRenderTarget(w, h, Object.assign({ type: THREE.HalfFloatType, depthBuffer: false, minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter }, o));
    this.main = mk(W, H, { samples: 4, depthBuffer: true });
    this.h1 = mk(W / 2, H / 2); this.a = [mk(W / 4, H / 4), mk(W / 4, H / 4)]; this.b = [mk(W / 8, H / 8), mk(W / 8, H / 8)]; this.c = [mk(W / 16, H / 16), mk(W / 16, H / 16)];
    this.scene = new THREE.Scene(); this.cam = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1);
    this.quad = new THREE.Mesh(new THREE.PlaneGeometry(2, 2)); this.quad.frustumCulled = false; this.scene.add(this.quad);
    const vs = `varying vec2 vUv; void main(){ vUv = uv; gl_Position = vec4(position.xy, 0., 1.); }`;
    const M = (fs, u) => new THREE.ShaderMaterial({ uniforms: u, vertexShader: vs, fragmentShader: fs, depthTest: false, depthWrite: false });
    this.bright = M(`varying vec2 vUv; uniform sampler2D t; uniform float th; void main(){ vec3 c = texture2D(t, vUv).rgb; float l = max(c.r, max(c.g, c.b)); gl_FragColor = vec4(c * smoothstep(th, th + .35, l), 1.); }`, { t: { value: null }, th: { value: .82 } });
    this.blur = M(`varying vec2 vUv; uniform sampler2D t; uniform vec2 d; void main(){ vec3 c = texture2D(t, vUv).rgb * .227; c += (texture2D(t, vUv + d * 1.385).rgb + texture2D(t, vUv - d * 1.385).rgb) * .316; c += (texture2D(t, vUv + d * 3.231).rgb + texture2D(t, vUv - d * 3.231).rgb) * .0703; gl_FragColor = vec4(c, 1.); }`, { t: { value: null }, d: { value: new THREE.Vector2() } });
    this.comp = M(/* glsl */`varying vec2 vUv; uniform sampler2D t, b1, b2, b3; uniform float bloom, sat, con, lift; uniform vec3 tintS, tintH;
      void main(){
        vec3 c = texture2D(t, vUv).rgb;
        vec3 bl = texture2D(b1, vUv).rgb * .5 + texture2D(b2, vUv).rgb * .7 + texture2D(b3, vUv).rgb * .8;
        c += bl * bloom;
        c = mix(c, .8 + .2 * (1. - exp(-(c - .8) / .2)), step(.8, c));                 // soft shoulder
        float l = dot(c, vec3(.299, .587, .114));
        c = mix(vec3(l), c, sat);
        c = mix(c, c * c * (3. - 2. * c), con);
        c += tintS * (1. - smoothstep(0., .5, l)) + tintH * smoothstep(.5, 1., l);
        c = c * (1. - lift) + lift;
        gl_FragColor = vec4(clamp(c, 0., 1.), 1.);
      }`, { t: { value: null }, b1: { value: null }, b2: { value: null }, b3: { value: null }, bloom: { value: .9 }, sat: { value: 1.08 }, con: { value: .3 }, lift: { value: 0 }, tintS: { value: new THREE.Vector3(-.006, .004, .012) }, tintH: { value: new THREE.Vector3(.012, .004, -.01) } });
  }
  pass(mat, target) { this.quad.material = mat; this.renderer.setRenderTarget(target); this.renderer.render(this.scene, this.cam); }
  blurInto(src, pair, w, h) {
    this.blur.uniforms.t.value = src.texture; this.blur.uniforms.d.value.set(1 / w, 0); this.pass(this.blur, pair[0]);
    this.blur.uniforms.t.value = pair[0].texture; this.blur.uniforms.d.value.set(0, 1 / h); this.pass(this.blur, pair[1]);
  }
  render(scene, camera) {
    const r = this.renderer;
    r.setRenderTarget(this.main); r.clear(); r.render(scene, camera);
    this.bright.uniforms.t.value = this.main.texture; this.pass(this.bright, this.h1);
    this.blurInto(this.h1, this.a, W / 4, H / 4); this.blurInto(this.a[1], this.b, W / 8, H / 8); this.blurInto(this.b[1], this.c, W / 16, H / 16);
    const u = this.comp.uniforms; u.t.value = this.main.texture; u.b1.value = this.a[1].texture; u.b2.value = this.b[1].texture; u.b3.value = this.c[1].texture;
    this.pass(this.comp, null);
  }
}

// ---------------------------------------------------------------- contact shade decals (multiplied onto the ground)
export function decalMat() {
  return new THREE.ShaderMaterial({
    uniforms: Object.assign({}, U), transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -4,
    blending: THREE.CustomBlending, blendSrc: THREE.DstColorFactor, blendDst: THREE.ZeroFactor, blendEquation: THREE.AddEquation, side: THREE.DoubleSide,
    vertexShader: `attribute vec3 aC; varying vec3 vC, vWP; void main(){ vC = aC; vec4 wp = modelMatrix * vec4(position, 1.); vWP = wp.xyz; gl_Position = projectionMatrix * viewMatrix * wp; }`,
    fragmentShader: `varying vec3 vC, vWP; ${COMMON} void main(){ if (vWP.y < uClipY) discard; gl_FragColor = vec4(mix(vC, vec3(1.), fogF(vWP)), 1.); }`,
  });
}

// ---------------------------------------------------------------- additive glow shapes (lights, beams)
export function glowMesh(pos, aA, color, op = 1) {
  const g = new THREE.BufferGeometry(); g.setAttribute("position", new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute("aA", new THREE.Float32BufferAttribute(aA, 1));
  const m = new THREE.Mesh(g, glowMat(color, op)); m.frustumCulled = false; m.renderOrder = 30; return m;
}
export function glowDisc(r, color, op = 1, seg = 18) {                       // soft round light; turn it to the camera with .quaternion.copy(camera.quaternion)
  const p = [], a = [];
  for (let i = 0; i < seg; i++) { const t0 = i / seg * Math.PI * 2, t1 = (i + 1) / seg * Math.PI * 2;
    p.push(0, 0, 0, Math.cos(t0) * r * .35, Math.sin(t0) * r * .35, 0, Math.cos(t1) * r * .35, Math.sin(t1) * r * .35, 0); a.push(1, .28, .28);
    p.push(Math.cos(t0) * r * .35, Math.sin(t0) * r * .35, 0, Math.cos(t0) * r, Math.sin(t0) * r, 0, Math.cos(t1) * r, Math.sin(t1) * r, 0); a.push(.28, 0, 0);
    p.push(Math.cos(t0) * r * .35, Math.sin(t0) * r * .35, 0, Math.cos(t1) * r, Math.sin(t1) * r, 0, Math.cos(t1) * r * .35, Math.sin(t1) * r * .35, 0); a.push(.28, 0, .28); }
  return glowMesh(p, a, color, op);
}
export function beamCone(r0, r1, h, color, op = 1, seg = 36) {                // light cone hanging down from y = 0 to y = -h
  const p = [], a = [];
  for (let i = 0; i < seg; i++) { const t0 = i / seg * Math.PI * 2, t1 = (i + 1) / seg * Math.PI * 2, c0 = Math.cos(t0), s0 = Math.sin(t0), c1 = Math.cos(t1), s1 = Math.sin(t1);
    p.push(c0 * r0, 0, s0 * r0, c1 * r0, 0, s1 * r0, c1 * r1, -h, s1 * r1, c0 * r0, 0, s0 * r0, c1 * r1, -h, s1 * r1, c0 * r1, -h, s0 * r1); a.push(1, 1, .12, 1, .12, .12); }
  return glowMesh(p, a, color, op);
}

// ---------------------------------------------------------------- dust puffs: soft billboards placed every frame (pure function of time)
export class Puffs {
  constructor(n, color = [.8, .68, .5]) {
    this.n = n; const corner = [], idx = [];
    this.P = new Float32Array(n * 12); this.S = new Float32Array(n * 12);
    for (let i = 0; i < n; i++) { for (let k = 0; k < 4; k++) corner.push(k % 2 ? 1 : -1, k < 2 ? -1 : 1); idx.push(i * 4, i * 4 + 1, i * 4 + 2, i * 4 + 1, i * 4 + 3, i * 4 + 2); }
    const g = new THREE.BufferGeometry();
    g.setAttribute("position", new THREE.BufferAttribute(this.P, 3)); g.setAttribute("aS", new THREE.BufferAttribute(this.S, 3)); g.setAttribute("aK", new THREE.Float32BufferAttribute(corner, 2)); g.setIndex(idx);
    const mat = new THREE.ShaderMaterial({
      uniforms: Object.assign({ uDust: { value: new THREE.Vector3(...color) } }, U), transparent: true, depthWrite: false, side: THREE.DoubleSide,
      vertexShader: /* glsl */`
        attribute vec3 aS; attribute vec2 aK; varying vec2 vK; varying vec3 vS, vWP;
        void main() {
          vec3 p = position, toC = normalize(cameraPosition - p), right = normalize(cross(vec3(0., 1., 0.), toC)), up = cross(toC, right);
          p += (right * aK.x + up * aK.y) * aS.x; vK = aK; vS = aS; vWP = p;
          gl_Position = projectionMatrix * viewMatrix * vec4(p, 1.);
        }`,
      fragmentShader: /* glsl */`
        varying vec2 vK; varying vec3 vS, vWP; uniform vec3 uDust;
        ${COMMON}
        void main() {
          float r = length(vK), n = fbm(vK * 1.6 + vS.z * 31.);
          float a = smoothstep(1., .25, r + (n - .5) * .7) * vS.y;
          if (a < .004) discard;
          vec3 c = uDust * (uSkyC * 1.05 + uSunC * (.38 + .25 * n));
          gl_FragColor = vec4(fogMix(c, vWP), a);
        }`,
    });
    this.mesh = new THREE.Mesh(g, mat); this.mesh.frustumCulled = false; this.mesh.renderOrder = 15; this.k = 0;
  }
  begin() { this.k = 0; }
  add(x, y, z, size, alpha, seed = 0) { if (this.k >= this.n || alpha <= .003) return; for (let c = 0; c < 4; c++) { const o = (this.k * 4 + c) * 3; this.P[o] = x; this.P[o + 1] = y; this.P[o + 2] = z; this.S[o] = size; this.S[o + 1] = alpha; this.S[o + 2] = seed; } this.k++; }
  end() { for (let i = this.k * 12; i < this.n * 12; i++) this.S[i] = 0; this.mesh.geometry.attributes.position.needsUpdate = true; this.mesh.geometry.attributes.aS.needsUpdate = true; }
}
