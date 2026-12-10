// ActEast explainer: the 3D shots (storm village, flood rescue, ships). Shared engine: helpers, the geometry builder,
// the stylised lit material (soft toon bands, rim light, wet waterline, fog, wind), sky, rain and the water surface.
// Everything is a pure function of time; nothing keeps state between frames.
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
  uDeb: { value: 0 },
  uWet: { value: 0 }, uWall: { value: 0 }, uCloudK: { value: .38 },
  uShadow: { value: null }, uShM: { value: new THREE.Matrix4() }, uShK: { value: 0 }, uStreak: { value: 0 }, uMist: { value: 0 },
};

export const MOUND = [-40, -64];
// terrain of the village world: sea floor, beach, the village flat, the shelter mound. Same function in GLSL below.
export function hT(x, z) {
  const s = sstep(62, 4, z);
  let h = lerp(-3.2, 1.25, s);
  h += .22 * Math.sin(x * .071 + 1.3) * Math.sin(z * .093 + .4) * s;
  const mx = x - MOUND[0], mz = z - MOUND[1];
  h += 3.6 * Math.exp(-(mx * mx + mz * mz) / 420);
  return h;
}
// the four wave trains: [dirx, dirz, wavelength, amplitude, speed factor]
export const WAVES = {
  village: [[.15, -1, 31, .5, 1], [-.32, -.95, 19, .28, 1.1], [.6, -.8, 9.5, .11, 1.2], [-.7, -.7, 5.6, .05, 1.3]],
  ocean: [[.92, .38, 64, .95, 1], [.55, .83, 37, .5, 1.05], [.98, -.2, 21, .24, 1.15], [.2, .98, 14, .12, 1.3]],
};
export function setWaves(name) {
  WAVES.cur = WAVES[name];
  WAVES.cur.forEach((w, i) => {
    const l = Math.hypot(w[0], w[1]), k = 2 * Math.PI / w[2], om = Math.sqrt(9.81 * k) * w[4];
    U.uWv.value[i].set(w[0] / l, w[1] / l, k, w[3]);
    U.uWo.value[i].set(om, i * 1.7);
  });
}
// height of the water surface above the still level (same sum as the vertex shader)
export function waveY(x, z, t, depth = 99) {
  let y = 0;
  const A = U.uWaveA.value * (U.uWorld.value > .5 ? 1 : sstep(.1, 3, depth));
  for (let i = 0; i < 4; i++) { const w = U.uWv.value[i], o = U.uWo.value[i]; y += w.w * Math.sin((w.x * x + w.y * z) * w.z - o.x * t + o.y); }
  return y * A;
}

const COMMON = /* glsl */`
uniform float uT, uWind, uFogD, uFlash, uLevel, uClipY, uToon, uEmis, uWorld, uWet, uWall;
uniform vec2 uWDir;
uniform vec3 uSun, uSunC, uSkyC, uGndC, uRimC, uFogC, uFoamC, uZenC, uHorC, uSunGlow;
float hash21(vec2 p) { p = fract(p * vec2(123.34, 456.21)); p += dot(p, p + 45.32); return fract(p.x * p.y); }
float vnoise(vec2 p) { vec2 i = floor(p), f = fract(p); f = f * f * (3. - 2. * f);
  return mix(mix(hash21(i), hash21(i + vec2(1., 0.)), f.x), mix(hash21(i + vec2(0., 1.)), hash21(i + vec2(1., 1.)), f.x), f.y); }
float fbm(vec2 p) { float a = .5, s = 0.; for (int i = 0; i < 4; i++) { s += a * vnoise(p); p = p * 2.03 + vec2(17.1, 9.3); a *= .5; } return s; }
float hT(vec2 p) {
  float s = smoothstep(62., 4., p.y);
  float h = mix(-3.2, 1.25, s);
  h += .22 * sin(p.x * .071 + 1.3) * sin(p.y * .093 + .4) * s;
  vec2 m = p - vec2(-40., -64.);
  h += 3.6 * exp(-dot(m, m) / 420.);
  return h;
}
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
  // weathering: plaster mottling, rain streaks down the walls, grime near the ground
  float gr = vnoise(vWP.xz * 1.9 + vWP.y * 2.7), st = vnoise(vec2(dot(vWP.xz, vec2(3.3, 2.9)), vWP.y * .4));
  float vert = 1. - smoothstep(.3, .7, abs(n.y));
  float gk = uWorld > .5 ? .3 : 1.;
  base *= 1. + gk * (-.12 + .17 * gr + vert * (.1 * st - .05));
  if (uWorld < .5) base *= mix(.74, 1., smoothstep(-.1, 1.5, vWP.y - hT(vWP.xz)) * vert + (1. - vert));
  float gloss = vM.y, pud = 0.;
  if (vM.x < -.5) {                                                       // the ground: sand ripples, pebbles, puddles when it rains
    float sandy = smoothstep(-1., 9., vWP.z), rp = sin(vWP.z * 5.2 + vnoise(vWP.xz * .55) * 7.);
    base *= 1. + .055 * rp * sandy;
    base *= 1. - .16 * smoothstep(.74, .82, vnoise(vWP.xz * 8.3)) * (.4 + .6 * sandy);
    base *= .9 + .2 * vnoise(vWP.xz * 7.);
    pud = smoothstep(.5, .64, vnoise(vWP.xz * .31 + 7.)) * uWet * (1. - sandy * .7);
    base *= 1. - .3 * pud - .22 * uWet;
    gloss = max(gloss, pud + uWet * .3);
    n = normalize(mix(n, vec3(0., 1., 0.), pud));
  } else gloss = max(gloss, uWet * .22 * (1. - vert * .5));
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
  c = mix(c, skyGrad(rr) * (1. + uFlash * 2.), pud * (.22 + .6 * rim));
  float d = vWP.y - uLevel;
  c *= mix(.58, 1., smoothstep(0., .6, d));
  c = mix(c, uFoamC * (amb + uSunC * .6), smoothstep(.07, 0., abs(d - .03)) * (vM.x < -.5 ? .16 : .7));
  c += base * max(vM.x, 0.) * uEmis;
  gl_FragColor = vec4(fogMix(c, vWP), 1.);
}`;
export function litMat(o = {}) {
  const defines = {}; if (o.wind) defines.WIND = 1; if (o.map) defines.MAP = 1;
  const uniforms = Object.assign({}, U); if (o.map) uniforms.uMap = { value: o.map };
  return new THREE.ShaderMaterial({ uniforms, defines, vertexShader: LIT_V, fragmentShader: LIT_F, side: THREE.DoubleSide });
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
      varying vec3 vD; uniform vec3 uCloudD, uCloudL; uniform float uCloudAmt, uCloudSp, uCloudK;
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
        float wall = smoothstep(.5, .03, d.y) * smoothstep(-.35, .55, normalize(d.xz).y) * uWall;
        c = mix(c, uCloudD * (.75 + .5 * n2), wall * .9);
        c += uFlash * vec3(.55, .62, .85) * (.35 + .9 * cl) * (.4 + .6 * smoothstep(.5, -.1, d.y));
        c = mix(uFogC * (1. + uFlash * .8), c, smoothstep(-.03, .16, d.y));
        gl_FragColor = vec4(c, 1.);
      }`,
  });
  const m = new THREE.Mesh(new THREE.SphereGeometry(10, 24, 12), mat); m.frustumCulled = false; m.renderOrder = -10; return m;
}

// ---------------------------------------------------------------- rain: streaks in a box that follows the camera
export function makeRain(n = 9000) {
  const seed = [], corner = [], idx = [], R = rng(77);
  for (let i = 0; i < n; i++) {
    const s = [R(), R(), R()];
    for (let k = 0; k < 4; k++) { seed.push(...s); corner.push(k % 2 ? 1 : -1, k < 2 ? 0 : 1); }
    idx.push(i * 4, i * 4 + 1, i * 4 + 2, i * 4 + 1, i * 4 + 3, i * 4 + 2);
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute("position", new THREE.Float32BufferAttribute(seed, 3)); g.setAttribute("aK", new THREE.Float32BufferAttribute(corner, 2)); g.setIndex(idx);
  const mat = new THREE.ShaderMaterial({
    uniforms: Object.assign({}, U), transparent: true, depthWrite: false, side: THREE.DoubleSide,
    vertexShader: /* glsl */`
      attribute vec2 aK; varying float vA; uniform float uRain, uRainLen, uRainSp, uRainSl;
      uniform float uT; uniform vec2 uWDir;
      void main() {
        vec3 box = vec3(46., 34., 46.);
        vec3 vel = vec3(uWDir.x * uRainSl, -1., uWDir.y * uRainSl) * uRainSp;
        float sp = .8 + .4 * fract(position.x * 7.31 + position.z * 3.7);
        vec3 p = position * box + vel * uT * sp;
        p.x += sin(uT * 2.3 + position.y * 30.) * .25;
        p = mod(p - cameraPosition + box * .5, box) + cameraPosition - box * .5;
        vec3 dir = normalize(vel);
        vec3 toC = normalize(cameraPosition - p);
        vec3 side = normalize(cross(dir, toC));
        float dist = length(cameraPosition - p);
        float wd = max(.006, dist * .00075);
        p += dir * aK.y * uRainLen * sp + side * aK.x * wd;
        vA = step(fract(position.y * 91.7), uRain) * smoothstep(2.2, 6., dist) * (1. - smoothstep(18., 23., dist)) * (.45 + .55 * fract(position.z * 37.1));
        gl_Position = projectionMatrix * viewMatrix * vec4(p, 1.);
      }`,
    fragmentShader: `varying float vA; uniform float uRainA, uFlash; void main(){ if (vA < .01) discard; gl_FragColor = vec4(vec3(.72, .8, .88) * (1. + uFlash), vA * uRainA); }`,
  });
  const m = new THREE.Mesh(g, mat); m.frustumCulled = false; m.renderOrder = 20; return m;
}

// ---------------------------------------------------------------- water
export function makeWater(size, segs, cx = 0, cz = 0) {
  const g = new THREE.PlaneGeometry(size, size, segs, segs); g.rotateX(-Math.PI / 2); g.translate(cx, 0, cz);
  const mat = new THREE.ShaderMaterial({
    uniforms: Object.assign({}, U), transparent: true, depthWrite: true,
    vertexShader: /* glsl */`
      varying vec3 vWP, vN; varying vec4 vR; varying float vH;
      uniform vec4 uWv[4]; uniform vec2 uWo[4]; uniform float uWaveA; uniform mat4 uReflM;
      ${COMMON}
      void main() {
        vec3 p = position; p.y = uLevel;
        float dep = uWorld > .5 ? 99. : uLevel - hT(p.xz);
        float A = uWaveA * (uWorld > .5 ? 1. : smoothstep(.1, 3., dep));
        float y = 0.; vec2 gr = vec2(0.);
        for (int i = 0; i < 4; i++) { float ph = dot(uWv[i].xy, p.xz) * uWv[i].z - uWo[i].x * uT + uWo[i].y; y += uWv[i].w * sin(ph); gr += uWv[i].xy * (uWv[i].z * uWv[i].w * cos(ph)); }
        vH = y * A; p.y += vH;
        vN = normalize(vec3(-gr.x * A, 1., -gr.y * A));
        vWP = p; vR = uReflM * vec4(position.x, uLevel, position.z, 1.);
        gl_Position = projectionMatrix * viewMatrix * vec4(p, 1.);
      }`,
    fragmentShader: /* glsl */`
      varying vec3 vWP, vN; varying vec4 vR; varying float vH;
      uniform vec3 uShal, uDeep; uniform float uDepthF, uRain, uMirror, uSpec, uCaps, uWaveA, uStreak;
      uniform sampler2D uRefl; uniform vec4 uWake[4]; uniform vec2 uWakeL[4];
      ${COMMON}
      float rings(vec2 p, float t) {              // rain rings: one expanding ring per cell
        vec2 i = floor(p), f = fract(p) - .5; float h = hash21(i);
        float ph = fract(t * (.9 + h * .6) + h * 7.);
        vec2 o = (vec2(hash21(i + 3.1), hash21(i + 7.7)) - .5) * .5;
        float r = length(f - o);
        return smoothstep(.045, 0., abs(r - ph * .42)) * (1. - ph);
      }
      float lace(vec2 p) { p += (vec2(vnoise(p * .47 + 3.1), vnoise(p * .47 + 9.7)) - .5) * 2.4; p = mat2(.8, .6, -.6, .8) * p; float a = vnoise(p), b = vnoise(mat2(.6, .8, -.8, .6) * p * 2.3 + 5.3); return smoothstep(.5, .95, 1. - abs(2. * a - 1.)) * .75 + smoothstep(.55, .95, 1. - abs(2. * b - 1.)) * .5; }
      void main() {
        vec2 q = vWP.xz; float t = uT;
        float dep = uWorld > .5 ? 99. : uLevel + vH * .6 - hT(q);
        if (dep < -.02) discard;
        vec3 n = normalize(vN);
        float cd = length(cameraPosition - vWP);
        float k = (.35 + .65 * smoothstep(0., 2., dep)) * (1. - smoothstep(30., 240., cd) * .92);
        vec2 qa = q * .55 + vec2(t * .35, t * .22), qb = q * 1.7 + vec2(-t * .5, t * .41);
        n.x += k * ((vnoise(qa) - .5) * .22 + (vnoise(qb) - .5) * .12 + .02 * sin(q.x * 6.7 - q.y * 5.3 - t * 3.3));
        n.z += k * ((vnoise(qa + 31.7) - .5) * .22 + (vnoise(qb + 17.3) - .5) * .12 + .02 * sin(q.y * 7.1 + q.x * 4.3 + t * 2.9));
        float k2 = k * smoothstep(75., 4., cd); vec2 qc = mat2(.8, .6, -.6, .8) * q * 4.6 + vec2(t * .9, -t * .7);
        n.x += k2 * (vnoise(qc) - .5) * .13; n.z += k2 * (vnoise(qc + 23.1) - .5) * .13;
        float rn = 0.;
        if (uRain > .01) { rn = (rings(q * 3.3, t) + rings(q * 5.7 + 11.3, t * 1.2 + .4)) * smoothstep(55., 6., cd); n.xz += (rn - .2) * .1 * uRain; }
        n = normalize(n);
        vec3 v = normalize(cameraPosition - vWP);
        float fres = pow(1. - max(dot(n, v), 0.), 4.) * .82 + .07;
        vec3 refl;
        if (uMirror > .5) { vec2 uv = vR.xy / vR.w + n.xz * vec2(.05, .09); refl = texture2D(uRefl, clamp(uv, .002, .998)).rgb; }
        else { vec3 r = reflect(-v, n); r.y = abs(r.y); refl = skyGrad(r); }
        vec3 body = mix(uShal, uDeep, smoothstep(0., uDepthF, dep));
        body *= (uSkyC * 1.5 + uSunC * (.35 + .25 * clamp(dot(n, uSun), 0., 1.))) * (1. + uFlash * 1.2);
        body += uShal * .32 * smoothstep(-.2, 1.3, vH / max(uWaveA, .2)) * (uWorld > .5 ? 1. : .5);   // lighter crests
        float sh = shadowAt(vWP, vec3(0., 1., 0.)); body *= mix(.62, 1., sh);
        vec3 c = mix(body, refl, fres);
        vec3 hv = normalize(uSun + v);
        c += uSunC * uSpec * sh * (pow(max(dot(n, hv), 0.), 140.) * 1.6 + pow(max(dot(n, hv), 0.), 22.) * .12);
        // foam: shoreline, breaking bands, whitecaps, wakes
        float nz = vnoise(q * 1.1 + vec2(t * .35, -t * .2)), nz2 = vnoise(q * 3.7 - vec2(t * .5, t * .3));
        float foam = 0.;
        if (uWorld < .5) {
          foam += smoothstep(.34, .02, dep) * (.55 + .45 * nz2);
          float bands = pow(.5 + .5 * sin(dep * 4.2 + t * 1.7 + nz * 3.), 6.);
          foam += bands * smoothstep(1.7, .15, dep) * smoothstep(-.01, .1, dep) * (.4 + .6 * nz) * smoothstep(-4., 6., q.y) * clamp(uWaveA, 0., 1.);
        }
        foam += smoothstep(uCaps, uCaps + .5, vH / max(uWaveA, .01) + nz * .45 + nz2 * .3 - .45) * step(.001, uCaps) * 1.15;
        if (uStreak > .01) {                                              // wind-torn foam streaks
          vec2 wd = uWDir, wq = vec2(dot(q, wd), dot(q, vec2(-wd.y, wd.x)));
          float sk = vnoise(vec2(wq.x * .16 - t * 1.3, wq.y * 1.9)) * .6 + vnoise(vec2(wq.x * .4 - t * 2.2, wq.y * 4.4 + 3.)) * .5;
          foam += smoothstep(.55, .9, sk) * .7 * uStreak * smoothstep(.02, .5, dep);
        }
        float shade = 0.;
        for (int i = 0; i < 4; i++) {
          vec4 s = uWake[i]; if (s.w <= 0.) continue;
          vec2 d = q - s.xy; float ca = cos(s.z), sa = sin(s.z);
          vec2 l = vec2(d.x * ca + d.y * sa, -d.x * sa + d.y * ca);
          float hl = uWakeL[i].x, pw = uWakeL[i].y, ay = abs(l.y);
          float back = -(l.x + hl * .85), fb = hl - l.x;
          float wn = vnoise(vec2(l.x * .55, l.y * 1.4) / max(s.w * .22, .12) + vec2(t * 2., 0.));
          float lane = smoothstep(s.w * (1.15 + max(back, 0.) * .02), s.w * .25, ay) * smoothstep(-s.w * .8, s.w * .6, back) * exp(-max(back, 0.) / (hl * 3.2));
          foam += lane * (.5 + .8 * wn) * pw;
          float arm = abs(ay - s.w * .85 - max(fb, 0.) * .3);
          foam += smoothstep(s.w * .5 + fb * .025, 0., arm) * step(0., fb) * exp(-fb / (hl * 2.4)) * (.35 + .9 * wn) * pw;
          foam += smoothstep(s.w * 1.5, s.w * .7, ay) * smoothstep(hl * 1.08, hl * .8, l.x) * smoothstep(hl * .35, hl * .8, l.x) * (.3 + .6 * wn) * pw * .8;
          shade = max(shade, smoothstep(s.w * 2.4, s.w * .95, ay) * smoothstep(hl * 1.05, hl * .9, abs(l.x)));
        }
        c *= 1. - shade * .45;
        float fm = clamp(foam, 0., 1.4);
        float lc = max(lace(q * 1.15 + vec2(t * .25, -t * .18)), lace(q * 3.4 - vec2(t * .3, t * .22)) * .85 * smoothstep(40., 8., cd));
        foam = max(smoothstep(.95, 1.3, fm), lc * smoothstep(.12, .6, fm) * 1.1);
        vec3 fc = uFoamC * (uSkyC * 1.6 + uSunC * .75) * (1. + uFlash * 1.5);
        c = mix(c, fc, clamp(foam, 0., 1.) * .9);
        c += fc * rn * .2 * uRain;
        float a = smoothstep(-.02, .22, dep) * .97;
        gl_FragColor = vec4(fogMix(c, vWP), a);
      }`,
  });
  const m = new THREE.Mesh(g, mat); m.frustumCulled = false; m.renderOrder = 5; return m;
}

// ---------------------------------------------------------------- planar reflection of the water level
export class Mirror {
  constructor(renderer, w = 540, h = 960) {
    this.rt = new THREE.WebGLRenderTarget(w, h, { depthBuffer: true }); this.rt.texture.colorSpace = THREE.NoColorSpace;
    this.cam = new THREE.PerspectiveCamera(); this.renderer = renderer;
    this.bias = new THREE.Matrix4().set(.5, 0, 0, .5, 0, .5, 0, .5, 0, 0, .5, .5, 0, 0, 0, 1);
  }
  render(scene, camera, level, hide) {
    const c = this.cam, n = V3(0, 1, 0);
    camera.updateMatrixWorld();
    const cp = V3().setFromMatrixPosition(camera.matrixWorld), look = V3(0, 0, -1).transformDirection(camera.matrixWorld), up = V3(0, 1, 0).transformDirection(camera.matrixWorld);
    c.position.set(cp.x, 2 * level - cp.y, cp.z);
    c.up.copy(up.reflect(n));
    const tgt = cp.clone().add(look); tgt.y = 2 * level - tgt.y;
    c.fov = camera.fov; c.aspect = camera.aspect; c.near = camera.near; c.far = camera.far; c.updateProjectionMatrix();
    c.lookAt(tgt); c.updateMatrixWorld();
    U.uReflM.value.copy(this.bias).multiply(c.projectionMatrix).multiply(c.matrixWorldInverse);
    hide.forEach((o) => { o._v = o.visible; o.visible = false; });
    U.uClipY.value = level - .04;
    this.renderer.setRenderTarget(this.rt); this.renderer.clear(); this.renderer.render(scene, c); this.renderer.setRenderTarget(null);
    U.uClipY.value = -999;
    hide.forEach((o) => { o.visible = o._v; });
    U.uRefl.value = this.rt.texture;
  }
}

// ---------------------------------------------------------------- wind-borne debris: leaves and scraps tumbling past the camera
export function makeDebris(n = 140) {
  const seed = [], corner = [], idx = [], R = rng(31);
  for (let i = 0; i < n; i++) {
    const s = [R(), R(), R()];
    for (let k = 0; k < 4; k++) { seed.push(...s); corner.push(k % 2 ? 1 : -1, k < 2 ? -1 : 1); }
    idx.push(i * 4, i * 4 + 1, i * 4 + 2, i * 4 + 1, i * 4 + 3, i * 4 + 2);
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute("position", new THREE.Float32BufferAttribute(seed, 3)); g.setAttribute("aK", new THREE.Float32BufferAttribute(corner, 2)); g.setIndex(idx);
  const mat = new THREE.ShaderMaterial({
    uniforms: Object.assign({}, U), side: THREE.DoubleSide,
    vertexShader: /* glsl */`
      attribute vec2 aK; varying vec3 vC; varying vec3 vWP; varying float vOn; uniform float uDeb;
      ${COMMON}
      void main() {
        vec3 box = vec3(64., 15., 64.);
        float sp = .55 + .9 * fract(position.x * 5.3 + position.y * 2.1);
        vec3 vel = vec3(uWDir.x, 0., uWDir.y) * 19. * sp * (.3 + uWind);
        vec3 p = position * box + vel * uT;
        p.y += sin(uT * (2. + position.x * 3.) + position.z * 40.) * 1.3;
        p.xz = mod(p.xz - cameraPosition.xz + box.xz * .5, box.xz) + cameraPosition.xz - box.xz * .5;
        p.y = mod(p.y, box.y) + 1.2;
        float sz = .05 + .1 * fract(position.z * 17.3), ang = uT * (5. + position.x * 9.) + position.y * 40.;
        vec3 a = vec3(cos(ang), sin(ang), 0.), b = vec3(-sin(ang) * cos(ang * .7), cos(ang) * cos(ang * .7), sin(ang * .7));
        float dc = length(cameraPosition - p);
        p += (a * aK.x * 1.9 + b * aK.y * .45) * sz;
        vC = mix(vec3(.13, .24, .1), vec3(.3, .24, .16), step(.6, fract(position.y * 13.7)));
        vOn = step(fract(position.z * 57.3), uDeb) * step(7., dc); vWP = p;
        gl_Position = projectionMatrix * viewMatrix * vec4(p, 1.);
      }`,
    fragmentShader: `varying vec3 vC; varying vec3 vWP; varying float vOn; ${COMMON} void main(){ if (vOn < .5 || vWP.y < uClipY) discard; gl_FragColor = vec4(fogMix(vC * (uSkyC * 1.4 + uSunC * .6) * (1. + uFlash * 2.), vWP), 1.); }`,
  });
  const m = new THREE.Mesh(g, mat); m.frustumCulled = false; return m;
}

// ---------------------------------------------------------------- driving mist: big soft sheets that scud past with the wind
export function makeMist(n = 26) {
  const pos = [], seed = [], corner = [], idx = [], R = rng(55);
  for (let i = 0; i < n; i++) {
    const s = [R(), R(), R()];
    for (let k = 0; k < 4; k++) { pos.push(0, 0, 0); seed.push(...s); corner.push(k % 2 ? 1 : -1, k < 2 ? -1 : 1); }
    idx.push(i * 4, i * 4 + 1, i * 4 + 2, i * 4 + 1, i * 4 + 3, i * 4 + 2);
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute("position", new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute("aS", new THREE.Float32BufferAttribute(seed, 3)); g.setAttribute("aK", new THREE.Float32BufferAttribute(corner, 2)); g.setIndex(idx);
  const mat = new THREE.ShaderMaterial({
    uniforms: Object.assign({}, U), transparent: true, depthWrite: false, side: THREE.DoubleSide,
    vertexShader: /* glsl */`
      attribute vec3 aS; attribute vec2 aK; varying vec2 vK; varying float vA; varying vec3 vS;
      uniform float uT, uWind; uniform vec2 uWDir;
      void main() {
        vec3 box = vec3(90., 1., 90.);
        vec3 p = vec3(aS.x, 0., aS.z) * box + vec3(uWDir.x, 0., uWDir.y) * uT * (9. + 14. * uWind) * (.7 + .6 * aS.y);
        p.xz = mod(p.xz - cameraPosition.xz + box.xz * .5, box.xz) + cameraPosition.xz - box.xz * .5;
        p.y = 1.5 + aS.y * 5.;
        vec3 toC = cameraPosition - p; float dist = length(toC);
        vec3 right = normalize(cross(vec3(0., 1., 0.), toC));
        p += right * aK.x * (13. + 9. * aS.x) + vec3(0., 1., 0.) * aK.y * (4.5 + 3. * aS.z);
        vK = aK; vS = aS; vA = smoothstep(5., 16., dist) * (1. - smoothstep(34., 45., dist));
        gl_Position = projectionMatrix * viewMatrix * vec4(p, 1.);
      }`,
    fragmentShader: /* glsl */`
      varying vec2 vK; varying float vA; varying vec3 vS; uniform float uMist;
      ${COMMON}
      void main() {
        float e = (1. - smoothstep(.35, 1., abs(vK.x))) * (1. - smoothstep(.2, 1., abs(vK.y)));
        float n = fbm(vK * vec2(2.2, 1.1) + vS.xy * 20. + vec2(uT * .7, 0.));
        float a = e * smoothstep(.3, .75, n) * vA * uMist;
        if (a < .004) discard;
        gl_FragColor = vec4(uFogC * 1.25 * (1. + uFlash), a * .5);
      }`,
  });
  const m = new THREE.Mesh(g, mat); m.frustumCulled = false; m.renderOrder = 18; return m;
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
