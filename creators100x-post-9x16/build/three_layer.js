// POST reel ("Three things before you post"): the picture layer, drawn from the reel time only (deterministic).
//   #fog  low-res shader: the Space age gradient, a planet's horizon (black -> ultramarine -> aqua) that turns coral when something is OFF
//   #fxa  2D light behind the 3D: stars, beams, the flat reach line
//   #gl3d three.js: the "#" on its big switch, the three-switch console, hashtag tiles, the phone, the pasta bowl, the POST keys
//   #fxb  2D light in front: sparks, the laser, taps
// Screen space: 1 world unit = 1 px on the 1080x1920 frame at z = 0.
import * as THREE from "three";
import { RoundedBoxGeometry } from "three/addons/RoundedBoxGeometry.js";
import { SVGLoader } from "three/addons/SVGLoader.js";

const T = window.__T, G = window.__G, V = window.__V;
const W = 1080, H = 1920, D = 2600;
const BLK = "#04060F", ULT = "#2340FF", AQUA = "#35F0DC", PALE = "#D6FFF8", WHITE = "#F3F8FF", HOT = "#FF5A3C";
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const pr = (t, t0, d) => clamp((t - t0) / d);
const oBack = (x, s = 1.7) => { x = clamp(x); return 1 + (s + 1) * (x - 1) ** 3 + s * (x - 1) ** 2; };
const oCub = (x) => 1 - (1 - clamp(x)) ** 3;
const iCub = (x) => clamp(x) ** 3;
const ioCub = (x) => { x = clamp(x); return x < 0.5 ? 4 * x * x * x : 1 - (-2 * x + 2) ** 3 / 2; };
const lerp = (a, b, x) => a + (b - a) * x;
const bump = (t, t0, amp = 1, dec = 7) => { const x = t - t0; return x < 0 ? 0 : amp * Math.min(1, x / 0.05) * Math.exp(-dec * Math.max(0, x - 0.05)); };
const win = (t, a, b, fi = 0.2, fo = 0.2) => oCub(pr(t, a, fi)) * (1 - oCub(pr(t, b - fo, fo)));
const hash = (n) => { const s = Math.sin(n * 127.1 + 311.7) * 43758.5453; return s - Math.floor(s); };
const wx = (x) => x - 540, wy = (y) => 960 - y;
const samp = (arr, t) => { const f = clamp(t * 30, 0, arr.length - 1.001), i = Math.floor(f); return lerp(arr[i], arr[i + 1], f - i); };
const amp = (t) => samp(V.amp, t);
const hexA = (h, a) => { const n = parseInt(h.slice(1), 16); return `rgba(${n >> 16},${(n >> 8) & 255},${n & 255},${a})`; };
// ================================================================ sky
const fogCv = document.getElementById("fog");
const fogR = new THREE.WebGLRenderer({ canvas: fogCv, antialias: false, preserveDrawingBuffer: true });
fogR.setPixelRatio(1); fogR.setSize(270, 480, false); fogR.outputColorSpace = THREE.LinearSRGBColorSpace;
const fogS = new THREE.Scene(), fogC = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1);
const fogM = new THREE.ShaderMaterial({ depthTest: false, uniforms: { t: { value: 0 }, hz: { value: .2 }, sx: { value: 0 }, gl: { value: 1 }, hot: { value: 0 }, neb: { value: .5 } },
  vertexShader: "varying vec2 u; void main(){ u = uv; gl_Position = vec4(position.xy, 0., 1.); }",
  fragmentShader: `precision highp float; varying vec2 u; uniform float t, hz, sx, gl, hot, neb;
  float h(vec2 p){ return fract(sin(dot(p, vec2(127.1,311.7))) * 43758.5453); }
  float n(vec2 p){ vec2 i=floor(p), f=fract(p); f=f*f*(3.-2.*f); return mix(mix(h(i),h(i+vec2(1,0)),f.x), mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x), f.y); }
  float fb(vec2 p){ float a=.5, s=0.; for(int i=0;i<4;i++){ s+=a*n(p); p=p*2.03+vec2(3.1,1.7); a*=.45; } return s; }
  void main(){ vec2 p = vec2((u.x-.5)*.5625, u.y); float R=.62, d = length(p - vec2(0., hz-R)) - R;
    vec3 blk=vec3(.016,.024,.059), dp=vec3(.03,.07,.36), ult=mix(vec3(.10,.20,1.), vec3(.62,.06,.10), hot), aq=mix(vec3(.17,.94,.86), vec3(1.,.38,.20), hot), wh=mix(vec3(.86,1.,.98), vec3(1.,.86,.74), hot);
    float sun = exp(-pow((p.x-sx)*3.4,2.)), k = gl*(.45+.75*sun), a = max(d,0.);
    vec3 c = mix(blk, dp, exp(-a*2.6)*.75*gl);
    float f = fb(p*3.2+vec2(t*.03,-t*.02)); c += ult*.30*neb*smoothstep(.38,.8,f)*(1.-smoothstep(.55,1.05,u.y));
    c += ult*exp(-a*7.)*.62*k + aq*exp(-a*19.)*.62*k + wh*exp(-a*70.)*.85*k;
    float s = max(-d,0.); vec3 g = blk*.7 + ult*exp(-s*13.)*.55*k + aq*exp(-s*42.)*.7*k + ult*.10*fb(p*9.+vec2(t*.05,0.))*exp(-s*5.);
    c = mix(c, g, smoothstep(.0,-.004,d)); gl_FragColor = vec4(c, 1.); }` });
fogS.add(new THREE.Mesh(new THREE.PlaneGeometry(2, 2), fogM));
// [time, horizon height, sun x, glow, hot, nebula]
const MOOD = [[0, .21, 0, 1.05, 0, .6], [T.slam, .19, 0, .75, .85, .3], [T.t_three - .1, .21, .1, 1.05, 0, .8], [T.S2, .17, -.12, .85, .1, .6], [T.t_reach - .5, .17, -.05, .75, .5, .4], [T.t_five, .19, 0, 1, 0, .6],
  [T.S3, .2, .1, 1.05, 0, .8], [T.t_not, .18, 0, .75, .8, .4], [T.t_easy, .2, -.06, 1.1, 0, .8], [T.S4, .19, .12, 1, 0, .8], [T.S5, .2, -.12, 1.05, 0, .8], [T.S6, .17, 0, .7, .45, .4], [T.t_quick, .2, 0, 1.1, 0, .8], [T.S7, .2, 0, 1.1, 0, .8], [T.tlp, .21, 0, 1.05, 0, .6]];
function drawFog(t) {
  let i = 0; while (i + 1 < MOOD.length && t >= MOOD[i + 1][0]) i++;
  const a = MOOD[Math.max(0, i - 1)], b = MOOD[i], e = i ? ioCub(pr(t, b[0] - .02, i === 1 ? .12 : .45)) : 1, u = fogM.uniforms, m = b.map((v, k) => lerp(a[k], v, e));
  u.t.value = t * 1.6; u.hz.value = m[1]; u.sx.value = m[2] + .02 * Math.sin(t * .8); u.gl.value = m[3] + .08 * amp(t); u.hot.value = m[4]; u.neb.value = m[5]; fogR.render(fogS, fogC);
}
// ================================================================ three
const canvas = document.getElementById("gl3d");
const SS = window.devicePixelRatio > 1.5 ? 1.5 : 1;       // finals render at 2x: draw the 3D sharper too
const R = new THREE.WebGLRenderer({ canvas, alpha: true, antialias: true, preserveDrawingBuffer: true });
R.setPixelRatio(SS); R.setSize(W, H, false); R.outputColorSpace = THREE.SRGBColorSpace; R.toneMapping = THREE.NeutralToneMapping; R.setClearColor(0, 0);
const scene = new THREE.Scene();
(() => {      // the light studio: black space with one white key panel, ultramarine and aqua strips
  const env = new THREE.Scene(), g = new THREE.SphereGeometry(50, 32, 32), c = [], p = g.attributes.position;
  for (let i = 0; i < p.count; i++) { const y = p.getY(i) / 50, col = new THREE.Color("#0A1C7A").lerp(new THREE.Color("#0A1030"), clamp(y + .7)).lerp(new THREE.Color("#5F78D8"), clamp(y * 1.4 - .3)); c.push(col.r, col.g, col.b); }
  g.setAttribute("color", new THREE.Float32BufferAttribute(c, 3)); env.add(new THREE.Mesh(g, new THREE.MeshBasicMaterial({ vertexColors: true, side: THREE.BackSide })));
  const box = (x, y, z, w, h, col, k) => { const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ color: new THREE.Color(col).multiplyScalar(k), side: THREE.DoubleSide })); m.position.set(x, y, z); m.lookAt(0, 0, 0); env.add(m); };
  box(-22, 22, 22, 18, 20, WHITE, 7); box(28, 6, 16, 6, 34, AQUA, 5); box(0, -26, 16, 36, 7, AQUA, 3.5); box(-30, -4, 2, 6, 30, "#4D6BFF", 7); box(12, 28, -8, 26, 8, WHITE, 5);
  scene.environment = new THREE.PMREMGenerator(R).fromScene(env, 0.03).texture; scene.environmentIntensity = 0.95;
  const key = new THREE.DirectionalLight(0xffffff, 1.7); key.position.set(-600, 1100, 1500); scene.add(key);
  const rim = new THREE.DirectionalLight(0x35f0dc, 1.8); rim.position.set(900, -500, 300); scene.add(rim);
})();
const cam = new THREE.PerspectiveCamera(2 * Math.atan(H / 2 / D) * 180 / Math.PI, W / H, 10, 9000); cam.position.set(0, 0, D);
const mat = (c, o = {}) => new THREE.MeshPhysicalMaterial({ color: new THREE.Color(c), roughness: .22, metalness: .1, clearcoat: 1, clearcoatRoughness: .06, ...o });
const glow = (c, k = .8, o = {}) => mat(c, { emissive: new THREE.Color(c), emissiveIntensity: k, ...o });
const M = { shell: mat("#1B2A9E", { metalness: .35, roughness: .2 }), knob: mat("#F6FAFF", { metalness: .3, roughness: .14 }), ink: mat("#0E1C8C", { roughness: .25 }), cap: mat("#E4F0FF", { roughness: .26 }), body: mat("#C9D6FF", { metalness: .75, roughness: .18 }), num: glow(AQUA, .55), five: glow(AQUA, .7), card: mat("#DCE8FF", { roughness: .3 }) };
const geoCache = {};
function glyphGeo(font, ch, capPx, depth, bevel) {
  const key = [font, ch, capPx, depth].join("|"); if (geoCache[key]) return geoCache[key];
  const F = G[font], g = F.glyphs[ch], em = capPx / F.cap, sp = new THREE.ShapePath();
  for (const c of g.cmds) { if (c[0] === "M") sp.moveTo(c[1] * em, -c[2] * em); else if (c[0] === "L") sp.lineTo(c[1] * em, -c[2] * em);
    else if (c[0] === "Q") sp.quadraticCurveTo(c[1] * em, -c[2] * em, c[3] * em, -c[4] * em); else if (c[0] === "C") sp.bezierCurveTo(c[1] * em, -c[2] * em, c[3] * em, -c[4] * em, c[5] * em, -c[6] * em); }
  sp.userData = { style: { fillRule: "nonzero" } };
  const geo = new THREE.ExtrudeGeometry(SVGLoader.createShapes(sp), { depth, bevelEnabled: true, bevelThickness: bevel, bevelSize: bevel * 0.55, bevelSegments: 4, curveSegments: 12 });
  geo.translate(0, 0, -depth / 2); return (geoCache[key] = geo);
}
// a word of 3D glyphs, laid out with the font's own spacing and centred; each letter is its own mesh so it can land on its own
function word3d(font, text, capPx, mat, depth = 26) {
  const root = new THREE.Group(), em = capPx / G[font].cap; let x = 0; const L = [];
  for (const ch of text) { const g = G[font].glyphs[ch], m = new THREE.Mesh(glyphGeo(font, ch, capPx, depth, 5), mat), p = new THREE.Group(); m.position.set(-g.adv * em / 2, -capPx / 2, 0); p.add(m); p.position.x = x + g.adv * em / 2; p.userData.x = p.position.x; root.add(p); L.push(p); x += g.adv * em; }
  L.forEach((p) => { p.userData.x -= x / 2; p.position.x = p.userData.x; }); root.visible = false; scene.add(root); return { root, L };
}
const rbox = (w, h, d, r) => new RoundedBoxGeometry(w, h, d, 6, r);
function plate(w, h, d, r, b = 5) { const s = new THREE.Shape(), x = w / 2 - b, y = h / 2 - b, q = r - b; s.moveTo(-x + q, -y); s.lineTo(x - q, -y); s.absarc(x - q, -y + q, q, -Math.PI / 2, 0); s.lineTo(x, y - q); s.absarc(x - q, y - q, q, 0, Math.PI / 2); s.lineTo(-x + q, y); s.absarc(-x + q, y - q, q, Math.PI / 2, Math.PI); s.lineTo(-x, -y + q); s.absarc(-x + q, -y + q, q, Math.PI, Math.PI * 1.5);
  const g = new THREE.ExtrudeGeometry(s, { depth: d - 2 * b, bevelEnabled: true, bevelThickness: b, bevelSize: b, bevelSegments: 5, curveSegments: 20 }); g.translate(0, 0, -d / 2 + b); return g; }
function canvasTex(w, h) { const cv = document.createElement("canvas"); cv.width = w; cv.height = h; const tex = new THREE.CanvasTexture(cv); tex.colorSpace = THREE.SRGBColorSpace; tex.anisotropy = 8; return { cv, ctx: cv.getContext("2d"), tex }; }
const rr = (c, x, y, w, h, r) => { c.beginPath(); c.roundRect(x, y, w, h, r); };
// ---------------------------------------------------------------- a switch: shell, lit track, heavy white knob
const C_OFF = new THREE.Color("#27306B"), C_ON = new THREE.Color(AQUA), C_HOT = new THREE.Color(HOT);
function makeSwitch(w) {
  const h = w * .47, d = w * .16, g = new THREE.Group(), tr = glow(AQUA, 1), sh = new THREE.Mesh(plate(w, h, d, h / 2, w * .02), M.shell), track = new THREE.Mesh(plate(w * .9, h * .79, d * .4, h * .39, w * .012), tr); track.position.z = d * .42;
  const kn = new THREE.Group(), a = new THREE.Mesh(new THREE.CylinderGeometry(h * .345, h * .37, d * 1.1, 56), M.knob), b = new THREE.Mesh(new THREE.TorusGeometry(h * .345, d * .1, 14, 56), M.knob), dot = glow(AQUA, 1), c = new THREE.Mesh(new THREE.TorusGeometry(h * .17, h * .03, 12, 40), dot);
  a.rotation.x = Math.PI / 2; b.position.z = d * .55; c.position.z = d * .58; kn.add(a, b, c); kn.position.z = d * .95; g.add(sh, track, kn);
  g.userData.set = (on, hot = 0) => { const e = clamp(on, -.06, 1.06); kn.position.x = lerp(-1, 1, e) * (w / 2 - h / 2); kn.rotation.y = -.5 * Math.sin(Math.PI * clamp(on)); const q = clamp(on); tr.color.copy(C_OFF).lerp(C_HOT, hot).lerp(C_ON, q); tr.emissive.copy(tr.color); tr.emissiveIntensity = lerp(.2 + .4 * hot, .55, q); dot.color.copy(tr.color); dot.emissive.copy(tr.color); dot.emissiveIntensity = tr.emissiveIntensity; };
  scene.add(g); g.visible = false; return g;
}
const flip = (t, t0, d = .16) => oBack(pr(t, t0, d), 1.1);

// ---------------------------------------------------------------- S1: the "#", four glass bars on a switch, that breaks when it is switched off
const hs = makeSwitch(600), hash3 = new THREE.Group(), bits = new THREE.Group(); scene.add(hash3, bits); const hashM = glow(AQUA, .4, { roughness: .1, metalness: .25 }), BITS = [];
{ const LEN = 470, TH = 80, SL = -.17, off = 88;
  [[0, -off, 1], [0, off, 1], [1, -off, 0], [1, off, 0]].forEach(([hz, o, v], n) => {
    const L2 = hz ? LEN + 20 : LEN, m = new THREE.Mesh(new RoundedBoxGeometry(hz ? L2 : TH, hz ? TH : L2, TH, 5, 16), hashM); m.position.set(hz ? 0 : o, hz ? o : 0, hz ? 0 : 1); if (!hz) m.rotation.z = SL; hash3.add(m);
    for (let k = 0; k < 4; k++) { const s = (k + .5) / 4 - .5, len = L2 / 4, jag = 16 * (hash(n * 7 + k) - .5), geo = new RoundedBoxGeometry(hz ? len - 3 : TH, hz ? TH : len - 3, TH, 2, 7), b = new THREE.Mesh(geo, hashM); let x = hz ? s * L2 : o, y = hz ? o : s * L2; if (!hz) { const dy = y; x = o - Math.sin(SL) * dy; y = Math.cos(SL) * dy; b.rotation.z = SL; }
      const r = (q) => hash(n * 31 + k * 11 + q) - .5; b.userData = { x, y, rz: b.rotation.z, vx: x * 1.5 + 420 * r(1), vy: 260 + y * .9 + 380 * r(2), vz: 700 * (r(3) + .35), wx: 9 * r(4), wy: 9 * r(5), wz: 7 * r(6), jag }; bits.add(b); BITS.push(b); } }); }
function drawHook(t) {
  const loop = t >= T.tlp, tt = loop ? 0 : t, back = loop ? oBack(pr(t, T.tlp, .36), 1.15) : 1, out = loop ? 0 : iCub(pr(t, T.t_these - .12, .3)), vis = loop || t < T.t_three + .2; hs.visible = vis; hash3.visible = vis && tt < T.crack; bits.visible = vis && !loop && t >= T.crack; if (!vis) return;
  const on = 1 - oCub(pr(tt, T.slam, .1)), sk = loop ? 0 : bump(t, T.slam + .07, 1, 6), jx = 26 * sk * Math.sin(t * 90), jy = 20 * sk * Math.cos(t * 77), wind = Math.sin(Math.PI * pr(tt, T.slam - .16, .2)), sway = loop ? 0 : t;
  hs.position.set(jx, wy(1270) + jy - 900 * out - 1100 * (1 - back), 0); hs.rotation.set(-.42 + .05 * Math.sin(sway * 2), .16 * Math.sin(sway * 1.7) - .12 * sk, 0); hs.scale.setScalar(1.02 + .05 * wind); hs.userData.set(on, 1 - on);
  const L = new THREE.Color(AQUA).lerp(new THREE.Color("#3A4590"), 1 - on), fl = on > .5 ? 1 : .35 + .5 * (hash(Math.floor(t * 30)) > .55) * (1 - pr(t, T.slam + .05, .2)); hashM.color.copy(L); hashM.emissive.copy(L); hashM.emissiveIntensity = lerp(.12, .4, on) * fl + .22 * amp(tt) * on;
  const hy = wy(835) + 10 * Math.sin(sway * 2.2) - 34 * (1 - on) * oCub(pr(tt, T.slam, .2)); hash3.position.set(jx * .6, hy + 700 * (1 - back) * 1.2, 60); hash3.rotation.set(-.08 + .05 * Math.sin(sway * 1.9), -.38 + .5 * Math.sin(sway * 1.25) * (loop ? 0 : 1) + .1 * wind, .03 * Math.sin(sway * 2.1) + .08 * sk); hash3.scale.setScalar((1 + .025 * Math.sin(sway * 6)) * (loop ? Math.max(.001, back) : 1));
  if (bits.visible) { const a = t - T.crack; bits.position.set(0, wy(869), 60); bits.rotation.set(0, -.38 + .5 * Math.sin(T.crack * 1.25), 0); BITS.forEach((b) => { const u = b.userData; b.position.set(u.x * (1 + .04 * oCub(a * 8)) + u.vx * a, u.y + u.vy * a - 1900 * a * a, u.vz * a); b.rotation.set(u.wx * a, u.wy * a, u.rz + u.wz * a); }); }
}

// ---------------------------------------------------------------- the console: one glass panel, three switches
const ROW = [];
["CAPTION", "QUALITY", "POLL"].forEach((tx, i) => { const g = new THREE.Group(), p = new THREE.Mesh(plate(900, 220, 44, 58, 7), mat("#101C78", { metalness: .3, roughness: .24 })); g.add(p);
  const inner = new THREE.Mesh(plate(870, 190, 12, 46, 3), mat("#0A1250", { roughness: .3 })); inner.position.z = 20; g.add(inner);
  const nm = glow(AQUA, .3), em = 128 / G.sc.cap, n = new THREE.Mesh(glyphGeo("sc", String(i + 1), 128, 34, 5), nm); n.position.set(-350 - G.sc.glyphs[String(i + 1)].adv * em / 2, -64, 46); g.add(n);
  const c = canvasTex(760, 200); c.ctx.font = "800 118px Saira"; c.ctx.fillStyle = "#fff"; c.ctx.textBaseline = "middle"; const lab = new THREE.Mesh(new THREE.PlaneGeometry(380, 100), new THREE.MeshBasicMaterial({ map: c.tex, transparent: true, toneMapped: false })); lab.position.set(-70, 0, 29); g.add(lab);
  const s = makeSwitch(240); scene.remove(s); s.visible = true; s.position.set(290, 0, 40); g.add(s); g.visible = false; scene.add(g); ROW.push({ g, s, nm, c, tx, lab }); });
function rowState(t) { if (window.__allOn) return [1, 1, 1]; return [t >= T.f1 ? flip(t, T.f1) : 0, t >= T.f2 ? flip(t, T.f2) : 0, t >= T.f3 ? flip(t, T.f3) : 0]; }
const CY = [820, 960, 1150], CON = [[T.t_three - .16, T.S2 - .02, -1], [T.S3, T.t_write - .06, 0], [T.S4, T.t_settings - .22, 1], [T.S5, T.t_tap - .06, 2]];
function drawConsole(t) {
  const st = rowState(t), k = CON.findIndex(([a, b]) => t >= a && t < b), act = k < 0 ? null : CON[k];
  ROW.forEach((r, i) => { r.g.visible = !!act; if (!act) return; const [a, b, f] = act, q = pr(t, a + (f < 0 ? i * .1 : Math.abs(i - f) * .05), .42), e = oBack(q, 1.3), o = iCub(pr(t, b - .2, .2)), foc = f === i, hit = foc ? bump(t, [T.f1, T.f2, T.f3][i] + .1, 1, 7) : 0;
    const y = f < 0 ? 780 + i * 258 : CY[f] + (i - f) * 262, s = f < 0 ? 1 : foc ? .97 : .8;
    r.g.position.set((1 - oCub(q)) * (i % 2 ? 500 : -500) * (f < 0 ? 0 : 1) + 8 * Math.sin(t * 1.4 + i), wy(y) - (f < 0 ? 900 * (1 - oCub(q)) : 0) + 1500 * o * (foc || f < 0 ? 1 : i < f ? 1.2 : -1) + 6 * Math.sin(t * 1.9 + i * 1.3), (foc ? 60 : -140 * (f >= 0)) + 90 * hit); r.g.rotation.set(-.16 + .9 * (1 - oCub(q)) - .1 * hit, .10 * Math.sin(t * 1.1 + i * .5) + (f < 0 ? -.14 : .1), .015 * Math.sin(t * 1.6 + i)); r.g.scale.setScalar(Math.max(.001, e * s * (1 + .04 * hit)));
    r.s.userData.set(st[i]); r.nm.emissiveIntensity = lerp(.10, .8, clamp(st[i])); r.nm.color.set("#5568D8").lerp(C_ON, clamp(st[i])); r.nm.emissive.copy(r.nm.color); r.lab.material.opacity = foc || f < 0 || st[i] > .5 ? 1 : .55; });
}

// ---------------------------------------------------------------- S2: thirty hashtag tiles, then five
const TILE = []; { const gm = rbox(108, 100, 34, 22); for (let i = 0; i < 30; i++) { const g = new THREE.Group(), m = mat("#1D2FC0", { roughness: .2 }), h = glow("#8FB6FF", .35), b = new THREE.Mesh(gm, m), em = 58 / G.sc.cap, x = new THREE.Mesh(glyphGeo("sc", "#", 58, 9, 2.5), h); x.position.set(-G.sc.glyphs["#"].adv * em / 2, -29, 22); g.add(b, x); g.userData = { m, h, c: i % 6, r: Math.floor(i / 6) }; g.visible = false; scene.add(g); TILE.push(g); } }
const KEEP = [12, 13, 14, 15, 16];      // the row the laser leaves standing
let five;
function drawTiles(t) {
  const on = t >= T.S2 + .02 && t < T.S3 + .05; five.root.visible = false;
  TILE.forEach((g, i) => { g.visible = on; if (!on) return; const { m, h, c, r } = g.userData, a = T.S2 + .06 + (hash(i * 3.7) * .75), q = pr(t, a, .34), k = KEEP.indexOf(i), cut = t - (T.laser + .02 + c * .018), dead = k < 0 && cut > 0;
    let x = (c - 2.5) * 140, y = 960 + r * 128, z = 0, s = oBack(q, 1.6), rx = 0, ry = .1 * Math.sin(t * 1.5 + i), rz = 0; y -= 900 * (1 - oCub(q)); const wob = 5 * Math.sin(t * 2.2 + i * 1.7);
    if (dead) { x += cut * 560 * (hash(i) - .5); y += -180 * cut + 1900 * cut * cut; z = 420 * cut * (hash(i + 9) - .3); rx = 7 * cut * (hash(i + 2) - .5); rz = 6 * cut * (hash(i + 4) - .5); }
    if (k >= 0) { const j = ioCub(pr(t, T.t_five - .12 + k * .03, .4)), o = iCub(pr(t, T.S3 - .16, .2)); x = lerp(x, (k - 2) * 184, j); y = lerp(y, 1250, j) + 700 * o; s *= lerp(1, 1.42, j); z = 60 * j; }
    g.position.set(x, wy(y) + wob, z); g.rotation.set(rx, ry, rz); g.scale.setScalar(Math.max(.001, s)); const live = k >= 0 && t > T.t_five ? 1 : 0, dim = pr(t, T.t_reach, .3) * (1 - live); h.color.set("#8FB6FF").lerp(new THREE.Color(AQUA), live); h.emissive.copy(h.color); h.emissiveIntensity = .4 * (1 - .8 * dim) + .7 * live; m.color.set("#1D2FC0").lerp(new THREE.Color("#141C50"), dim); });
  if (t >= T.t_five - .1 && t < T.S3) { const q = pr(t, T.t_five - .1, .42), o = iCub(pr(t, T.S3 - .18, .18)); five.root.visible = true; five.root.position.set(0, wy(900) + 420 * (1 - oCub(q)) + 500 * o, 80); five.root.rotation.set(.05 * Math.sin(t * 2), -1.9 * (1 - oCub(q)) + .24 * Math.sin(t * 1.8), 0); five.root.scale.setScalar(Math.max(.001, oBack(q, 1.8))); }
}

// ---------------------------------------------------------------- the pasta: a real 3D bowl, also filmed once to make the reel's picture
const bowl = new THREE.Group(); { const pts = []; for (let i = 0; i <= 24; i++) { const a = i / 24 * Math.PI / 2; pts.push(new THREE.Vector2(60 + 150 * Math.sin(a), 128 * (1 - Math.cos(a)))); } pts.push(new THREE.Vector2(222, 134), new THREE.Vector2(218, 142), new THREE.Vector2(206, 138)); for (let i = 22; i >= 0; i--) { const a = i / 24 * Math.PI / 2; pts.push(new THREE.Vector2(50 + 148 * Math.sin(a), 12 + 122 * (1 - Math.cos(a)))); }
  bowl.add(new THREE.Mesh(new THREE.LatheGeometry(pts, 72), mat("#F2F7FF", { side: THREE.DoubleSide, roughness: .18 }))); const band = new THREE.Mesh(new THREE.TorusGeometry(217, 6, 12, 90), glow("#2F55FF", .35)); band.rotation.x = Math.PI / 2; band.position.y = 128; bowl.add(band);
  const nm = [mat("#FFD27A", { roughness: .4, clearcoat: .6 }), mat("#FFC45C", { roughness: .4, clearcoat: .6 }), mat("#FFE09C", { roughness: .4, clearcoat: .6 })];
  for (let i = 0; i < 46; i++) { const a0 = hash(i) * 6.28, r0 = 40 + 135 * Math.sqrt(hash(i + 40)), cx = 34 * (hash(i + 80) - .5), cz = 34 * (hash(i + 90) - .5), dir = i % 2 ? 1 : -1, tl = (hash(i + 7) - .5) * .7, P = []; for (let j = 0; j <= 14; j++) { const a = a0 + dir * j / 14 * (3.4 + 2 * hash(i + 3)), r = r0 * (1 - .22 * j / 14), hh = 128 + 74 * (1 - (r / 190) ** 2) + 13 * Math.sin(j * .9 + i) + r * tl * Math.sin(a) * .18; P.push(new THREE.Vector3(cx + r * Math.cos(a), hh, cz + r * Math.sin(a))); } bowl.add(new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(P), 48, 9.5, 8), nm[i % 3])); }
  const sauce = mat("#F0442A", { roughness: .22 }); [[0, 212, 0, 86, 30], [48, 200, 34, 52, 26], [-52, 200, 26, 50, 24], [10, 203, -50, 54, 24], [70, 186, -10, 34, 20], [-70, 186, -22, 36, 20]].forEach(([x, y, z, r, h]) => { const m = new THREE.Mesh(new THREE.SphereGeometry(1, 32, 20), sauce); m.position.set(x, y, z); m.scale.set(r, h, r * .9); bowl.add(m); });
  const leaf = new THREE.Shape(); leaf.moveTo(0, 0); leaf.bezierCurveTo(26, 14, 30, 50, 0, 84); leaf.bezierCurveTo(-30, 50, -26, 14, 0, 0); const lg = new THREE.ExtrudeGeometry(leaf, { depth: 3, bevelEnabled: true, bevelSize: 3, bevelThickness: 3, bevelSegments: 3 }), lm = mat("#2FBF5B", { roughness: .3 }); { const p = lg.attributes.position; for (let i = 0; i < p.count; i++) p.setZ(i, p.getZ(i) + .006 * p.getX(i) ** 2 - .0035 * (p.getY(i) - 42) ** 2); lg.computeVertexNormals(); }
  [[.2, 0], [2.3, .15], [4.3, -.1]].forEach(([a, k]) => { const m = new THREE.Mesh(lg, lm), g = new THREE.Group(); m.rotation.x = -1.15 + k; g.rotation.y = a; g.position.set(0, 244, 0); g.add(m); bowl.add(g); });
  bowl.children.forEach((c) => (c.position.y -= 120)); scene.add(bowl); bowl.visible = false; }
const PIC = [];      // three thumbnails: the pasta reel, and two example reels
function shootReels() {
  const vis = scene.children.map((o) => o.visible); scene.children.forEach((o) => { if (!o.isLight) o.visible = false; }); bowl.visible = true; bowl.position.set(0, -140, 0); bowl.rotation.set(.62, .4, 0); bowl.scale.setScalar(2.15); R.render(scene, cam);
  const base = (c0, c1, c2) => { const cv = document.createElement("canvas"); cv.width = 720; cv.height = 1280; const c = cv.getContext("2d"), g = c.createLinearGradient(0, 0, 0, 1280); g.addColorStop(0, c0); g.addColorStop(.6, c1); g.addColorStop(1, c2); c.fillStyle = g; c.fillRect(0, 0, 720, 1280); const q = c.createRadialGradient(360, 740, 40, 360, 740, 620); q.addColorStop(0, "rgba(255,255,255,.5)"); q.addColorStop(1, "rgba(255,255,255,0)"); c.fillStyle = q; c.fillRect(0, 0, 720, 1280); return [cv, c]; };
  const title = (c, a, b, col) => { c.textAlign = "center"; c.fillStyle = col; c.font = "800 158px Saira"; c.fillText(a, 360, 300); c.fillText(b, 360, 436); };
  { const [cv, c] = base("#FFB23E", "#FF7A3D", "#C92E3A"); c.fillStyle = "rgba(120,20,30,.35)"; c.beginPath(); c.ellipse(360, 1010, 300, 60, 0, 0, 7); c.fill(); title(c, "EASY", "PASTA", "#FFF7E4"); c.drawImage(canvas, 0, 0, canvas.width, canvas.height, 0, 90, 720, 1280); PIC.push(cv); }
  const prop = (build) => { bowl.visible = false; const g = new THREE.Group(); build(g); scene.add(g); g.rotation.set(.35, -.5, 0); g.position.set(0, -120, 0); R.render(scene, cam); scene.remove(g); };
  { const [cv, c] = base("#7DF5C4", "#19B79A", "#0B5E6B"); title(c, "PLANT", "RESCUE", "#F4FFF9"); prop((g) => { const pot = new THREE.Mesh(new THREE.CylinderGeometry(190, 140, 270, 48), mat("#FF8A5C")); pot.position.y = -160; const rim2 = new THREE.Mesh(new THREE.CylinderGeometry(212, 208, 60, 48), mat("#FF9A70")); rim2.position.y = -20; g.add(pot, rim2); for (let i = 0; i < 9; i++) { const m = new THREE.Mesh(lgLeaf(), mat(i % 2 ? "#1FA34C" : "#38C763")), h = new THREE.Group(); m.scale.setScalar(4.1 + 1.2 * hash(i)); m.rotation.x = .25 + .45 * hash(i + 5); h.rotation.y = i * .7; h.add(m); g.add(h); } }); c.drawImage(canvas, 0, 0, canvas.width, canvas.height, 0, 90, 720, 1280); PIC.push(cv); }
  { const [cv, c] = base("#B9C4FF", "#6B7BFF", "#2A2C9C"); title(c, "DESK", "RESET", "#FFFFFF"); prop((g) => { const top = new THREE.Mesh(rbox(720, 36, 330, 14), mat("#F1C48D")); top.position.y = -190; g.add(top); const sc = new THREE.Mesh(rbox(400, 250, 22, 14), mat("#1A2350")); sc.position.set(-40, 20, -70); const gl2 = new THREE.Mesh(new THREE.PlaneGeometry(372, 222), new THREE.MeshBasicMaterial({ color: "#5FF2E0" })); gl2.position.set(-40, 20, -58); const st = new THREE.Mesh(rbox(50, 90, 40, 8), M.body); st.position.set(-40, -140, -80); const mug = new THREE.Mesh(new THREE.CylinderGeometry(46, 42, 96, 36), mat("#FF6F61")); mug.position.set(230, -122, 60); g.add(sc, gl2, st, mug); }); c.drawImage(canvas, 0, 0, canvas.width, canvas.height, 0, 90, 720, 1280); PIC.push(cv); }
  scene.children.forEach((o, i) => (o.visible = vis[i])); bowl.visible = false;
}
let _lg; function lgLeaf() { if (_lg) return _lg; const s = new THREE.Shape(); s.moveTo(0, 0); s.bezierCurveTo(24, 14, 26, 52, 0, 90); s.bezierCurveTo(-26, 52, -24, 14, 0, 0); return (_lg = new THREE.ExtrudeGeometry(s, { depth: 2, bevelEnabled: true, bevelSize: 2, bevelThickness: 2, bevelSegments: 2 })); }

function picCard(w, h, src, o = {}) { const g = new THREE.Group(), pl = new THREE.Mesh(plate(w + 16, h + 16, 22, w * .1 + 8, 4), M.card), c = canvasTex(540, 960); rr(c.ctx, 0, 0, 540, 960, 54); c.ctx.clip(); if (o.filter) c.ctx.filter = o.filter; c.ctx.drawImage(src, 0, 0, 540, 960); const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ map: c.tex, transparent: true, toneMapped: false })); m.position.z = 11.8; g.add(pl, m); g.userData = { m, c }; g.visible = false; scene.add(g); return g; }

// ---------------------------------------------------------------- the phone
const SW = 400, SH = 866, S = 2, BD = 40, phone = new THREE.Group(); scene.add(phone);
phone.add(new THREE.Mesh(plate(SW + 30, SH + 32, BD, 63, 9), M.body));
[[-1, 200, 70], [-1, 290, 70], [1, 250, 120]].forEach(([s, y, h]) => { const b = new THREE.Mesh(rbox(8, h, 18, 4), M.body); b.position.set(s * (SW / 2 + 19), SH / 2 - y, 0); phone.add(b); });
const scr = canvasTex(SW * S, SH * S), screen = new THREE.Mesh(new THREE.PlaneGeometry(SW, SH), new THREE.MeshBasicMaterial({ map: scr.tex, transparent: true, toneMapped: false })); screen.position.z = BD / 2 + .6; phone.add(screen);
const hoopM = glow(AQUA, 1.1), hoop = new THREE.Group(); { const w = SW + 90, d = 120, r = 9, mk = (l, ax, x, z) => { const m = new THREE.Mesh(new THREE.CapsuleGeometry(r, l, 6, 14), hoopM); if (ax === "x") m.rotation.z = Math.PI / 2; else m.rotation.x = Math.PI / 2; m.position.set(x, 0, z); hoop.add(m); }; mk(w, "x", 0, d / 2); mk(w, "x", 0, -d / 2); mk(d, "z", w / 2, 0); mk(d, "z", -w / 2, 0); hoop.visible = false; phone.add(hoop); }
const POSE = [[0, .1, 540, 2700, .9, .5, -.6, 0], [T.t_settings - .2, .5, 540, 1022, 1.0, .02, .24, -.03], [T.t_media - .1, .45, 540, 1034, 1.03, .05, -.2, .03], [T.t_upload - .18, .45, 540, 1026, 1.0, .0, 6.283 + .2, .02], [T.S5 - .06, .26, 540, -900, .9, -.6, 6.9, .1],
  [T.S5 + .3, .1, 540, 2700, .9, .5, 5.7, 0], [T.t_tap - .14, .46, 540, 1022, 1.0, .03, 6.283 + .22, .03], [T.t_poll - .12, .5, 540, 945, .82, .1, 6.283 - .16, -.02], [T.S6 - .18, .3, 540, 2700, .8, .5, 5.8, 0]];
function phonePose(t) { let i = 0; while (i + 1 < POSE.length && t >= POSE[i + 1][0]) i++; const a = POSE[Math.max(0, i - 1)], b = POSE[i], e = i ? ioCub(pr(t, b[0], b[1])) : 1, v = b.map((q, k) => lerp(a[k], q, e)); return { x: v[2], y: v[3] + 9 * Math.sin(t * 1.5), s: v[4], rx: v[5] + .03 * Math.sin(t * 1.3), ry: v[6] + .08 * Math.sin(t * 1.05), rz: v[7] + .012 * Math.sin(t * 1.7) }; }
const row = (c, y, ico, tx, sub, hl) => { if (hl > 0) { c.fillStyle = `rgba(53,240,220,${.26 * hl})`; rr(c, 12, y - 34, 376, 68, 20); c.fill(); c.strokeStyle = `rgba(53,240,220,${hl})`; c.lineWidth = 3; c.stroke(); } c.fillStyle = hl > .3 ? "#0B7A70" : "#E9EDFB"; rr(c, 26, y - 22, 44, 44, 13); c.fill(); c.strokeStyle = hl > .3 ? "#fff" : "#4A5AA8"; c.lineWidth = 3.4; c.lineCap = c.lineJoin = "round"; c.beginPath(); ico(c, 48, y); c.stroke(); c.textAlign = "left"; c.fillStyle = "#0C1230"; c.font = "600 24px Inter"; c.fillText(tx, 88, y + 8); c.fillStyle = "#8A93B8"; c.beginPath(); c.lineWidth = 3; c.strokeStyle = "#A7AFCE"; c.moveTo(360, y - 8); c.lineTo(368, y); c.lineTo(360, y + 8); c.stroke(); };
const I = { user: (c, x, y) => { c.arc(x, y - 6, 6, 0, 7); c.moveTo(x - 11, y + 12); c.quadraticCurveTo(x, y - 2, x + 11, y + 12); }, bell: (c, x, y) => { c.moveTo(x - 10, y + 7); c.lineTo(x + 10, y + 7); c.moveTo(x - 8, y + 7); c.bezierCurveTo(x - 8, y - 16, x + 8, y - 16, x + 8, y + 7); }, lock: (c, x, y) => { c.rect(x - 9, y - 2, 18, 13); c.moveTo(x - 6, y - 2); c.bezierCurveTo(x - 6, y - 15, x + 6, y - 15, x + 6, y - 2); }, q: (c, x, y) => { c.rect(x - 12, y - 9, 24, 18); c.moveTo(x - 4, y - 4); c.lineTo(x + 5, y); c.lineTo(x - 4, y + 4); c.closePath(); }, star: (c, x, y) => { c.moveTo(x - 9, y + 11); c.lineTo(x - 9, y - 11); c.lineTo(x + 9, y - 11); c.lineTo(x + 9, y + 11); c.lineTo(x, y + 4); c.closePath(); }, globe: (c, x, y) => { c.arc(x, y, 11, 0, 7); c.moveTo(x - 11, y); c.lineTo(x + 11, y); }, pin: (c, x, y) => { c.moveTo(x, y + 12); c.bezierCurveTo(x - 16, y - 4, x - 8, y - 13, x, y - 13); c.bezierCurveTo(x + 8, y - 13, x + 16, y - 4, x, y + 12); }, poll: (c, x, y) => { c.moveTo(x - 10, y - 7); c.lineTo(x + 10, y - 7); c.moveTo(x - 10, y); c.lineTo(x + 2, y); c.moveTo(x - 10, y + 7); c.lineTo(x + 7, y + 7); } };
const lowres = document.createElement("canvas"); lowres.width = 30; lowres.height = 65;
function drawScreen(t) {
  const c = scr.ctx; c.setTransform(S, 0, 0, S, 0, 0); c.clearRect(0, 0, SW, SH); c.save(); rr(c, 0, 0, SW, SH, 48); c.clip(); c.fillStyle = "#FFFFFF"; c.fillRect(0, 0, SW, SH); c.textAlign = "center"; c.fillStyle = "#0C1230";
  const pic = PIC[0], cw = pic.height * SW / SH, sx = (pic.width - cw) / 2;
  if (t < T.S5 + .28) {
    const p2 = ioCub(pr(t, T.t_quality + .22, .3));
    if (p2 < 1) { c.save(); c.translate(-120 * p2, 0); c.font = "700 32px Inter"; c.fillText("Settings", 200, 104); const hl = oCub(pr(t, T.t_media - .02, .2)); [["Account", I.user], ["Notifications", I.bell], ["Privacy", I.lock], ["Saved", I.star], ["Media quality", I.q], ["Language", I.globe], ["Help", I.bell]].forEach(([tx, ic], i) => { const y = 176 + i * 88, q = oCub(pr(t, T.t_settings - .05 + i * .05, .3)); c.globalAlpha = q; c.save(); c.translate(60 * (1 - q), 0); row(c, y, ic, tx, "", i === 4 ? hl : 0); c.restore(); }); c.globalAlpha = 1; c.restore(); }
    if (p2 > 0) { c.save(); c.translate(400 * (1 - p2), 0); c.fillStyle = "#fff"; c.fillRect(0, 0, SW, SH); c.fillStyle = "#0C1230"; c.textAlign = "center"; c.font = "700 32px Inter"; c.fillText("Media quality", 200, 104); const on = oBack(pr(t, T.tog, .2), 1.2), q = clamp(on); c.fillStyle = "#F1F4FF"; rr(c, 14, 196, 372, 262, 34); c.fill(); c.strokeStyle = `rgba(20,190,175,${q})`; c.lineWidth = 5; c.stroke(); c.textAlign = "left"; c.fillStyle = "#0C1230"; c.font = "700 33px Inter"; c.fillText("Upload at", 40, 254); c.fillText("highest quality", 40, 296);
      const g = (a, b) => Math.round(lerp(a, b, q)); c.fillStyle = `rgb(${g(196, 14)},${g(204, 200)},${g(228, 184)})`; rr(c, 40, 334, 176, 88, 44); c.fill(); c.shadowColor = "rgba(10,20,80,.35)"; c.shadowBlur = 24; c.shadowOffsetY = 8; c.fillStyle = "#fff"; c.beginPath(); c.arc(lerp(84, 172, on), 378, 37, 0, 7); c.fill(); c.shadowColor = "transparent"; c.fillStyle = q > .5 ? "#0B7A70" : "#7B84A8"; c.font = "800 44px Saira"; c.fillText(q > .5 ? "ON" : "OFF", 240, 394); c.fillStyle = "#DDE3F8"; c.fillStyle = "#F1F4FF"; rr(c, 14, 482, 372, 170, 34); c.fill(); rr(c, 14, 676, 372, 120, 34); c.fill(); c.fillStyle = "#DDE3F8"; [[524, 250], [560, 180], [604, 96], [716, 280], [750, 200]].forEach(([y, w]) => { rr(c, 40, y, w, 20, 10); c.fill(); }); c.restore(); }
    const r = ioCub(pr(t, T.t_upload - .02, .22)); if (r > 0) { c.save(); c.beginPath(); c.arc(200, 433, 520 * r, 0, 7); c.clip(); const l = lowres.getContext("2d"); l.drawImage(pic, sx, 0, cw, pic.height, 0, 0, 30, 65); c.imageSmoothingEnabled = true; c.filter = "saturate(.7) brightness(.9)"; c.drawImage(lowres, 0, 0, SW, SH); c.filter = "none"; const sc = ioCub(pr(t, T.scan, .72)); c.beginPath(); c.rect(0, 0, SW, SH * sc); c.clip(); c.drawImage(pic, sx, 0, cw, pic.height, 0, 0, SW, SH); c.restore(); }
  } else {
    c.font = "700 32px Inter"; c.fillText("New reel", 200, 104); c.save(); rr(c, 122, 132, 156, 250, 22); c.clip(); c.drawImage(pic, 0, 0, 720, 1280, 115, 125, 170, 302); c.restore();
    const f = oCub(pr(t, T.t_cap3 - .02, .2)) * (1 - oCub(pr(t, T.t_add - .02, .2))), bl = Math.sin(t * 14) > 0; c.fillStyle = "#F1F4FF"; rr(c, 14, 404, 372, 112, 24); c.fill(); c.lineWidth = 5; c.strokeStyle = `rgba(20,190,175,${f})`; c.stroke(); c.textAlign = "left"; c.font = "600 26px Inter"; const ty = "Easy pasta for students".slice(0, Math.floor(pr(t, T.t_cap3 + .1, .4) * 23)); c.fillStyle = ty ? "#0C1230" : "#98A1C4"; c.fillText(ty || "Write a caption...", 34, 468); if (f > .5 && bl && ty) { c.fillRect(38 + c.measureText(ty).width, 444, 3, 32); }
    const hp = oCub(pr(t, T.t_add - .02, .2)); row(c, 566, I.poll, "Add a poll", "", hp); row(c, 644, I.user, "Tag people", "", 0); row(c, 722, I.pin, "Add location", "", 0); c.fillStyle = "#2340FF"; rr(c, 24, 774, 352, 58, 18); c.fill(); c.fillStyle = "#fff"; c.textAlign = "center"; c.font = "700 27px Inter"; c.fillText("Share", 200, 812);
  }
  c.fillStyle = "#05070F"; rr(c, 142, 16, 116, 30, 15); c.fill(); c.restore(); scr.tex.needsUpdate = true;
}

// ---------------------------------------------------------------- cards, keys, small switches
let hero, weak, good = [], keys = [], trio = [], lens;
function build3() {
  five = word3d("sc", "5", 330, M.five, 70); hero = picCard(410, 729, PIC[0]); weak = picCard(400, 711, PIC[0], { filter: "grayscale(1) blur(7px) brightness(.62)" }); good = [picCard(300, 533, PIC[1]), picCard(330, 587, PIC[0]), picCard(300, 533, PIC[2])];
  [..."POST"].forEach((ch) => { const g = new THREE.Group(), cap = new THREE.Mesh(rbox(206, 224, 90, 40), M.cap), em = 134 / G.sc.cap, m = new THREE.Mesh(glyphGeo("sc", ch, 134, 14, 4), M.ink); g.add(cap); m.position.set(-G.sc.glyphs[ch].adv * em / 2, -67, 53); g.add(m); const lt = new THREE.Mesh(plate(190, 200, 16, 40, 4), hoopM); lt.position.z = -52; lt.scale.setScalar(1.12); g.add(lt); g.visible = false; scene.add(g); keys.push(g); });
  trio = [makeSwitch(250), makeSwitch(250), makeSwitch(250)];
  lens = new THREE.Group(); lens.add(new THREE.Mesh(new THREE.TorusGeometry(74, 13, 18, 64), M.knob)); const gl = new THREE.Mesh(new THREE.CircleGeometry(72, 48), new THREE.MeshBasicMaterial({ color: AQUA, transparent: true, opacity: .16, depthWrite: false })); lens.add(gl); const hd = new THREE.Mesh(new THREE.CapsuleGeometry(15, 90, 8, 18), M.shell); hd.position.set(100, -100, 0); hd.rotation.z = Math.PI / 4; lens.add(hd); lens.visible = false; scene.add(lens);
  ROW.forEach((r) => { r.c.ctx.fillText(r.tx, 0, 104); r.c.tex.needsUpdate = true; });
}

// ================================================================ 2D light
const A = document.getElementById("fxa").getContext("2d"), B = document.getElementById("fxb").getContext("2d");
function glowPath(c, col, a, w, draw) { c.lineCap = c.lineJoin = "round"; [[w * 7, .10], [w * 3.2, .22], [w, .95]].forEach(([lw, k]) => { c.strokeStyle = hexA(col, a * k); c.lineWidth = lw; c.beginPath(); draw(c); c.stroke(); }); }
function blob(c, x, y, r, col, a) { const g = c.createRadialGradient(x, y, 0, x, y, r); g.addColorStop(0, hexA(col, a)); g.addColorStop(.4, hexA(col, a * .4)); g.addColorStop(1, hexA(col, 0)); c.fillStyle = g; c.fillRect(x - r, y - r, 2 * r, 2 * r); }
function beam(c, x0, y0, x1, y1, w0, w1, col, a) { const dx = x1 - x0, dy = y1 - y0, L = Math.hypot(dx, dy) || 1, nx = -dy / L, ny = dx / L; [[1.7, .16], [1, .30], [.42, .55]].forEach(([k, q]) => { const g = c.createLinearGradient(x0, y0, x1, y1); g.addColorStop(0, hexA(col, a * q)); g.addColorStop(1, hexA(col, a * q * .55)); c.fillStyle = g; c.beginPath(); c.moveTo(x0 + nx * w0 * k / 2, y0 + ny * w0 * k / 2); c.lineTo(x1 + nx * w1 * k / 2, y1 + ny * w1 * k / 2); c.lineTo(x1 - nx * w1 * k / 2, y1 - ny * w1 * k / 2); c.lineTo(x0 - nx * w0 * k / 2, y0 - ny * w0 * k / 2); c.fill(); }); }
function star(c, x, y, r, a, col = WHITE) { c.fillStyle = hexA(col, a); c.beginPath(); for (let i = 0; i < 8; i++) { const q = i * Math.PI / 4, k = i % 2 ? r * .16 : r; c.lineTo(x + k * Math.sin(q), y - k * Math.cos(q)); } c.fill(); }
function drawA(t) {
  A.clearRect(0, 0, W, H); A.globalCompositeOperation = "lighter"; const loop = t >= T.tlp, tt = loop ? 0 : t;
  for (let i = 0; i < 120; i++) { const x = (hash(i) * 1140 + tt * 7 * (1 + hash(i + 4) * 2)) % 1140 - 30, y = hash(i + 300) * 1480, r = .8 + 2.1 * hash(i + 77) ** 3, tw = .5 + .5 * Math.sin(tt * (1 + 2 * hash(i + 3)) + i); A.fillStyle = hexA(i % 7 ? WHITE : AQUA, .25 + .6 * tw * hash(i + 8)); A.beginPath(); A.arc(x, y, r, 0, 7); A.fill(); }
  const on1 = loop ? pr(t, T.tlp + .05, .3) : 1 - pr(t, T.slam, .06); if (t < T.t_three || loop) { blob(A, 540, 835, 640, AQUA, .42 * on1); blob(A, 540, 1270, 480, loop || on1 > .5 ? AQUA : HOT, .3 * (t < T.t_these + .1 || loop ? 1 : 0)); }
  const cn = CON.find(([a, b]) => t >= a && t < b); if (cn) { const k = win(t, cn[0], cn[1], .3, .2), f = cn[2]; blob(A, 540, f < 0 ? 1040 : CY[f], 760, "#3355FF", .55 * k); if (f >= 0) { const h = bump(t, [T.f1, T.f2, T.f3][f] + .08, 1, 2.4); blob(A, 800, CY[f], 640, AQUA, .75 * h); } }
  // S2: what thirty hashtags do to reach: nothing. The line runs flat
  const g = win(t, T.t_dont - .3, T.t_only - .05, .25, .18); if (g > .01) { const q = ioCub(pr(t, T.t_dont - .2, 1.1)), x1 = lerp(120, 960, q); glowPath(A, HOT, g, 7, (c) => { c.moveTo(120, 780); for (let x = 120; x <= x1; x += 12) c.lineTo(x, 780 - 5 * Math.sin(x * .05) * Math.exp(-(((x - 300) / 90) ** 2))); }); blob(A, x1, 780, 100, HOT, .9 * g); }
  if (t > T.t_five - .1 && t < T.S3) blob(A, 540, 900, 520, AQUA, .5 * win(t, T.t_five - .1, T.S3, .2, .2));
  // S3: matching words are joined by light
  if (t > T.t_easy - .1 && t < T.t_students + .75) T.MATCH.forEach(([s, xa, ya, xb, yb]) => { const q = oCub(pr(t, s - .02, .22)), o = 1 - oCub(pr(t, T.res - .04, .2)); if (q > 0 && o > 0) { beam(A, xa, ya, lerp(xa, xb, q), lerp(ya, yb, q), 26, 26, AQUA, .85 * o); blob(A, lerp(xa, xb, q), lerp(ya, yb, q), 90, AQUA, .8 * o); } });
  if (hero && hero.visible) blob(A, 540, 1130, 760, "#FF8A3D", .5); const P = phonePose(t); if (P.y > -300 && P.y < 1700) blob(A, P.x, P.y, 760, "#3355FF", .6);
  // S6: three lights on, and it still falls over
  const w = win(t, T.S6 + .1, T.t_weak + .7, .25, .3); if (w > .01) [-1, 0, 1].forEach((d) => beam(A, 540 + d * 300, 690, 540 + d * 90, 1330, 60, 210, AQUA, .42 * w));
  const gd = win(t, T.t_so - .05, T.S7, .3, .2); if (gd > .01) blob(A, 540, 1090, 760, AQUA, .5 * gd);
  const c7 = win(t, T.S7, T.tlp, .3, .2); if (c7 > .01) blob(A, 540, 740, 720, AQUA, (.32 + .3 * bump(t, T.t_post, 1, 3)) * c7);
}
const BURST = [[T.slam + .08, 330, 1270, 420, HOT], [T.crack, 540, 850, 520, AQUA], [T.f1 + .1, 840, 820, 260, AQUA], [T.f2 + .1, 840, 960, 260, AQUA], [T.f3 + .1, 840, 1150, 260, AQUA], [T.t_five, 540, 900, 420, AQUA], [T.res + .12, 540, 1000, 560, "#FFD27A"], [T.tog + .12, 540, 1000, 420, AQUA], [T.scan + .74, 540, 1000, 560, WHITE], [T.t_poll + .1, 540, 1040, 480, AQUA], [T.t_tap2 + .06, 540, 1052, 260, AQUA], [T.t_post + .15, 540, 740, 520, AQUA]];
function tapRing(t, t0, x, y, col = AQUA) { const a = t - t0; if (a < -.22 || a > .5) return; const p = oCub(pr(t, t0 - .22, .2)), o = 1 - pr(t, t0 + .12, .3); B.globalCompositeOperation = "source-over"; const r = lerp(74, 40, p) + 8 * bump(t, t0, 1, 9); B.fillStyle = hexA("#0A1250", .42 * o * p); B.beginPath(); B.arc(x, y, r, 0, 7); B.fill(); B.lineWidth = 7; B.strokeStyle = hexA(WHITE, o * p); B.stroke(); if (a > 0) { B.lineWidth = 9 * (1 - a / .5); B.strokeStyle = hexA(col, 1 - a / .5); B.beginPath(); B.arc(x, y, 44 + 150 * oCub(a / .5), 0, 7); B.stroke(); } }
function drawB(t) {
  B.clearRect(0, 0, W, H); B.globalCompositeOperation = "lighter";
  for (const [t0, x, y, r, col] of BURST) { const a = t - t0; if (a < 0 || a > .6) continue; const q = oCub(a / .6); for (let i = 0; i < 20; i++) { const an = i / 20 * 6.283 + hash(i + t0) * .5, d0 = r * q * (.55 + .6 * hash(i * 3 + t0)), l = 46 * (1 - q) + 6; B.strokeStyle = hexA(i % 3 ? col : WHITE, 1 - a / .6); B.lineWidth = 5 * (1 - q) + 1.5; B.lineCap = "round"; B.beginPath(); B.moveTo(x + d0 * Math.cos(an), y + d0 * Math.sin(an)); B.lineTo(x + (d0 + l) * Math.cos(an), y + (d0 + l) * Math.sin(an)); B.stroke(); } }
  const la = pr(t, T.laser - .06, .2), lf = pr(t, T.laser + .12, .22); if (la > 0 && lf < 1) [1152, 1280].forEach((y) => { glowPath(B, HOT, 1 - lf, 9, (c) => { c.moveTo(-20, y); c.lineTo(lerp(-20, 1100, la), y); }); blob(B, lerp(-20, 1100, la), y, 170, WHITE, 1 - lf); });
  tapRing(t, T.t_media + .12, ...onPhone(300, 528)); tapRing(t, T.tog, ...onPhone(150, 378)); tapRing(t, T.t_cap3, ...onPhone(290, 460)); tapRing(t, T.t_add + .1, ...onPhone(290, 566)); T.TAPS.forEach(([s, x, y]) => tapRing(t, s, x, y));
  const sc = win(t, T.scan - .05, T.scan + .76, .1, .1); if (sc > .01) { const P = phonePose(t), y = P.y + P.s * (-SH / 2 + SH * ioCub(pr(t, T.scan, .72))); B.globalCompositeOperation = "lighter"; const g = B.createLinearGradient(0, y - 130, 0, y); g.addColorStop(0, hexA(AQUA, 0)); g.addColorStop(1, hexA(AQUA, .42 * sc)); B.fillStyle = g; B.fillRect(P.x - 212 * P.s, y - 130, 424 * P.s, 130); }
  // S6: the stopwatch arc, one quick lap
  const k = win(t, T.t_quick - .12, T.t_so + .1, .12, .2); if (k > .01) { const q = ioCub(pr(t, T.t_quick - .06, .6)); glowPath(B, "#5570FF", .5 * k, 8, (c) => c.arc(540, 1130, 190, 0, 7)); glowPath(B, AQUA, k, 14, (c) => c.arc(540, 1130, 190, -Math.PI / 2, -Math.PI / 2 + 6.283 * Math.max(.002, q))); B.globalCompositeOperation = "source-over"; const a = -Math.PI / 2 + 6.283 * q; B.lineCap = "round"; B.strokeStyle = hexA(WHITE, k); B.lineWidth = 14; B.beginPath(); B.moveTo(540, 1130); B.lineTo(540 + 130 * Math.cos(a), 1130 + 130 * Math.sin(a)); B.stroke(); B.fillStyle = hexA(WHITE, k); B.beginPath(); B.arc(540, 1130, 18, 0, 7); B.fill(); rr(B, 512, 884, 56, 34, 10); B.fill(); }
}

const pv = new THREE.Vector3(); function onPhone(x, y) { phone.updateMatrixWorld(); pv.set(x - SW / 2, SH / 2 - y, BD / 2); phone.localToWorld(pv).project(cam); return [(pv.x + 1) * W / 2, (1 - pv.y) * H / 2]; }
let lastT = -1;
function render(t) {
  if (t === lastT) return; lastT = t; const loop = t >= T.tlp; drawFog(t); drawHook(t); drawConsole(t); drawTiles(t);
  const P = phonePose(t); phone.visible = P.y > -700 && P.y < 2500 && t > T.S4 && t < T.S6 + .3; if (phone.visible) { const hit = bump(t, T.tog + .08, 1, 7) + bump(t, T.t_poll, 1, 7); phone.position.set(wx(P.x), wy(P.y), 0); phone.rotation.set(P.rx, P.ry, P.rz); phone.scale.setScalar(P.s * (1 + .03 * hit)); drawScreen(t); const h = pr(t, T.scan, .72); hoop.visible = t > T.scan - .1 && h < 1; hoop.position.y = SH / 2 - SH * ioCub(h); }
  // S3: the search lens, then the result: the reel, with its bowl standing out of the picture
  const lq = win(t, T.t_write - .02, T.S4 - .02, .3, .2); lens.visible = lq > .02; if (lens.visible) { const hit = bump(t, T.t_search, 1, 5); lens.position.set(355, wy(660) + 8 * Math.sin(t * 2.4), 90 + 60 * hit); lens.rotation.set(.1 * Math.sin(t * 2), .5 * Math.sin(t * 1.6) + 5 * (1 - oCub(pr(t, T.t_write - .02, .5))), .05 * Math.sin(t * 3)); lens.scale.setScalar(Math.max(.001, .8 * lq * (1 + .3 * hit))); }
  const hq = pr(t, T.res, .4), ho = iCub(pr(t, T.S4 - .14, .18)); hero.visible = hq > 0 && ho < 1; bowl.visible = hero.visible; if (hero.visible) { const e = oBack(hq, 1.4), y = 1130 + 700 * (1 - oCub(hq)) - 1300 * ho; hero.position.set(0, wy(y), 0); hero.rotation.set(-.05 + .9 * (1 - oCub(hq)), -.2 + .14 * Math.sin(t * 2), .02); hero.scale.setScalar(Math.max(.001, .92 * e)); const b = oBack(pr(t, T.res + .1, .4), 1.7); bowl.position.set(0, wy(y + 150), 170); bowl.rotation.set(.5, t * .9, 0); bowl.scale.setScalar(Math.max(.001, 1.08 * b)); }
  // S6: switches on, weak reel falls over; then the quick 1-2-3
  const tv = win(t, T.S6 - .02, T.S7 + .02, .3, .2); trio.forEach((g, i) => { g.visible = tv > .02; if (!g.visible) return; const q = pr(t, T.S6 + i * .06, .36), re = t > T.t_but - .06, a = T.t_quick + .02 + i * .14, on = re ? (t < a ? 1 - oCub(pr(t, T.t_but - .06, .1)) : flip(t, a, .12)) : 1, hit = bump(t, a + .08, 1, 8) * (re ? 1 : 0); g.position.set((i - 1) * 306, wy(660) - 500 * (1 - oCub(q)) * -1 + 8 * Math.sin(t * 2 + i), 60 * hit); g.rotation.set(-.3 - .2 * hit, .1 * Math.sin(t * 1.5 + i), 0); g.scale.setScalar(Math.max(.001, oBack(q, 1.4) * tv * (1 + .1 * hit))); g.userData.set(on); });
  const wq = pr(t, T.S6 + .1, .4), wf = clamp((t - T.t_weak - .06) / .42), fall = wf * wf; weak.visible = wq > 0 && t < T.t_but + .05; if (weak.visible) { const b = Math.abs(Math.sin(Math.max(0, t - T.t_weak - .48) * 16)) * Math.exp(-Math.max(0, t - T.t_weak - .48) * 9) * .1 * (wf >= 1), a = -(1.38 * fall) + b, wob = Math.sin(t * 9) * .05 * (1 - fall) * pr(t, T.S6 + .4, .3), o = iCub(pr(t, T.t_but - .14, .18)), base = wy(1470); weak.rotation.set(a, .16 * (1 - fall), wob); weak.position.set(500 * wob * .3, base + 356 * Math.cos(a) - 900 * (1 - oCub(wq)) - 700 * o, 356 * Math.sin(a) + 20); weak.scale.setScalar(Math.max(.001, .98 * oCub(wq))); }
  good.forEach((g, i) => { const n = [1, 0, 2].indexOf(i), a = T.t_so - .02 + [.14, 0, .28][i] * .9, q = pr(t, a, .42), o = iCub(pr(t, T.S7 - .12, .2)); g.visible = q > 0 && o < 1; if (!g.visible) return; const d = i - 1, e = oBack(q, 1.3); g.position.set(d * lerp(0, 316, e), wy(1130 + 20 * Math.abs(d)) - 700 * (1 - oCub(q)) - 900 * o + 9 * Math.sin(t * 2 + i), 60 - 90 * Math.abs(d)); g.rotation.set(-1.1 * (1 - oCub(q)), -d * .3, -d * .05); g.scale.setScalar(Math.max(.001, oCub(q))); });
  keys.forEach((g, i) => { const a = T.S7 - .02 + i * .07, q = pr(t, a, .34), o = iCub(pr(t, T.tlp - .12, .16)); g.visible = q > 0 && o < 1; if (!g.visible) return; const wv = bump(t, T.t_post - .02 + i * .07, 1, 8); g.position.set((i - 1.5) * 238, wy(750) + 500 * (1 - oCub(q)) + 1000 * o + 6 * Math.sin(t * 2.2 + i) , 400 * (1 - oCub(q)) + 30 - 70 * wv); g.rotation.set(-.14 + .05 * Math.sin(t * 1.7 + i) - 1.5 * (1 - oCub(q)), .13 * Math.sin(t * 1.3 + i * .8), .025 * Math.sin(t + i)); g.scale.setScalar(Math.max(.001, oBack(q, 2))); });
  drawA(t); drawB(t); R.render(scene, cam);
}
async function build() {
  await Promise.all(["800 40px Saira", "700 20px Inter", "600 16px Inter"].map((f) => document.fonts.load(f)));
  const at = (id) => { let e = document.getElementById(id), x = e.offsetWidth / 2, y = e.offsetHeight / 2; while (e && e.id !== "root") { x += e.offsetLeft; y += e.offsetTop; e = e.offsetParent; } return [x, y]; };
  T.MATCH = T.MT.map((q, i) => { const a = at("cw" + i), b = at("sw" + i); return [q, a[0], a[1] - 34, b[0], b[1] + 34]; });
  shootReels(); build3(); [...scene.children].forEach((o) => { o.userData.v = o.visible; o.visible = true; }); R.compile(scene, cam); R.render(scene, cam); [...scene.children].forEach((o) => (o.visible = o.userData.v));
  window.__render3d = (t) => { lastT = -1; render(t); };
  window.addEventListener("hf-seek", (e) => render(e.detail.time));
  const tl = window.__timelines && window.__timelines.main; if (tl) tl.eventCallback("onUpdate", () => render(tl.time()));
  lastT = -1; render(window.__hfThreeTime || (tl ? tl.time() : 0));
}
window.__hf = window.__hf || {}; window.__hf.buildReady = window.__hf.buildReady || {};
window.__hf.buildReady["three3d"] = build();
