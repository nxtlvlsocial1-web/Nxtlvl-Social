// LISTEN reel: the picture layer. Four canvases, all drawn from the reel time only (deterministic):
//   #fog  low-res shader: the Ethereal gradient (midnight -> violet -> ice blue) as drifting mist with soft light rays
//   #fxa  2D light behind the 3D: voice ribbons, the eye, beams
//   #gl3d three.js: a pearl phone that rings ("Your last reel is calling"), the voice as 23 glass bars, the iris made of the reel's 23 seconds,
//         glass serif timestamps, the prism, the film strip, the LISTEN keycaps
//   #fxb  2D light in front: dust, the seconds ruler, blades, focus brackets
// Screen space: 1 world unit = 1 px on the 1080x1920 frame at z = 0.
import * as THREE from "three";
import { RoundedBoxGeometry } from "three/addons/RoundedBoxGeometry.js";
import { SVGLoader } from "three/addons/SVGLoader.js";

const T = window.__T, G = window.__G, V = window.__V;
const W = 1080, H = 1920, D = 2600;
const MID = "#0B1026", VIO = "#6B4BC8", LAV = "#B9A6F2", ICE = "#CFE8FF", PEARL = "#F4F7FF", ROSE = "#FF8FC4";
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
const amp = (t) => samp(V.amp, t), wide = (t) => samp(V.wide, t);
const hexA = (h, a) => { const n = parseInt(h.slice(1), 16); return `rgba(${n >> 16},${(n >> 8) & 255},${n & 255},${a})`; };

// ================================================================ fog
const fogCv = document.getElementById("fog");
const fogR = new THREE.WebGLRenderer({ canvas: fogCv, antialias: false, preserveDrawingBuffer: true });
fogR.setPixelRatio(1); fogR.setSize(270, 480, false); fogR.outputColorSpace = THREE.LinearSRGBColorSpace;
const fogS = new THREE.Scene(), fogC = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1);
const fogM = new THREE.ShaderMaterial({ depthTest: false, uniforms: { t: { value: 0 }, L: { value: new THREE.Vector2(0.5, 0.45) }, ice: { value: 1 }, dark: { value: 0 }, ray: { value: 0.5 }, rose: { value: 0 } },
  vertexShader: "varying vec2 u; void main(){ u = uv; gl_Position = vec4(position.xy, 0., 1.); }",
  fragmentShader: `precision highp float; varying vec2 u; uniform float t, ice, dark, ray, rose; uniform vec2 L;
  float h(vec2 p){ return fract(sin(dot(p, vec2(127.1,311.7))) * 43758.5453); }
  float n(vec2 p){ vec2 i=floor(p), f=fract(p); f=f*f*(3.-2.*f); return mix(mix(h(i),h(i+vec2(1,0)),f.x), mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x), f.y); }
  float fb(vec2 p){ float a=.5, s=0.; for(int i=0;i<3;i++){ s+=a*n(p); p=p*2.03+vec2(3.1,1.7); a*=.42; } return s*1.12; }
  void main(){ vec2 p = vec2(u.x*.5625, u.y);
    vec2 q = vec2(fb(p*1.7+vec2(0.,t*.09)), fb(p*1.7+vec2(5.2,-t*.07)));
    float f = fb(p*1.35 + 1.25*q + vec2(t*.05, -t*.04));
    vec2 lp = vec2(L.x*.5625, L.y); float d = length((p-lp)*vec2(1.25,1.));
    float glow = exp(-d*d*7.5), halo = exp(-d*d*2.4);
    vec3 mid=vec3(.043,.063,.149), vio=vec3(.42,.294,.784), lav=vec3(.725,.651,.949), icec=vec3(.812,.91,1.), pearl=vec3(.957,.969,1.);
    float y = u.y + dark*.42 + (f-.42)*.52 + (q.x-.42)*.22;                          // the gradient itself, bent by the mist
    vec3 c = mix(mid, vec3(.16,.13,.46), smoothstep(.86,.60,y));
    c = mix(c, vio, smoothstep(.68,.40,y)*.96);
    c = mix(c, lav, smoothstep(.40,.17,y)*.92);
    c = mix(c, icec, smoothstep(.22,.03,y)*(.35+.65*ice));
    c = mix(c, vio*1.12, halo*.5*(1.-smoothstep(.42,.2,y)));
    c = mix(c, lav, clamp(glow*(.3+.9*f), 0., 1.)*.62);
    c = mix(c, icec, clamp(glow*glow*smoothstep(.2,.6,f)*1.25*ice, 0., 1.)*.8);
    c = mix(c, pearl, clamp(glow*glow*glow*smoothstep(.35,.7,f)*ice, 0., 1.)*.55);
    c = mix(c, vec3(.93,.50,.80), rose*halo*.5*(.35+f));
    vec2 r = p - vec2(.28+.05*sin(t*.2), 1.12); float a = atan(r.x, -r.y);
    float rays = smoothstep(.45,.95, n(vec2(a*9.+t*.12, 1.3)) * .65 + n(vec2(a*21.-t*.17, 7.)) * .45);
    c += rays * ray * vec3(.42,.56,.85) * smoothstep(1.15,.1,length(r)) * .55;
    c = mix(c, mid, smoothstep(.62,1.02,u.y)*.72);                      // the headline sits on midnight
    c *= 1. - dark*.22;
    gl_FragColor = vec4(c, 1.); }` });
fogS.add(new THREE.Mesh(new THREE.PlaneGeometry(2, 2), fogM));
// [time, light x, light y (0 bottom), ice, dark, rays, rose]
const MOOD = [[0, .5, .42, .95, 0, .75, 0], [T.S2, .5, .55, .8, .05, .6, .1], [T.S3, .5, .52, .55, .28, .5, 0], [T.S4, .5, .42, 1, 0, .9, 0], [T.t_z0, .5, .46, .9, .05, .6, 0],
  [T.t_z1, .42, .46, .9, .05, .6, 0], [T.S5, .55, .48, .45, .2, .4, .8], [T.t_split, .5, .55, .5, .22, .35, .7], [T.S6, .5, .5, .6, .2, .6, .3], [T.t_keep, .5, .5, 1, 0, 1, 0],
  [T.S7, .5, .56, .85, .08, .6, 0], [T.t_says, .5, .5, .7, .15, .5, 0], [T.t_sharp - .35, .5, .45, 1, 0, .9, 0], [T.S8, .5, .42, .95, .06, .7, 0], [T.tlp, .5, .42, .95, 0, .75, 0]];
function drawFog(t) {
  let i = 0; while (i + 1 < MOOD.length && t >= MOOD[i + 1][0]) i++;
  const a = MOOD[Math.max(0, i - 1)], b = MOOD[i], e = ioCub(pr(t, b[0] - 0.05, 0.6)), u = fogM.uniforms, m = b.map((v, k) => lerp(a[k], v, e));
  const pulse = 0.05 * amp(t);
  u.t.value = t * 1.6; u.L.value.set(m[1] + 0.03 * Math.sin(t * .7), m[2] + 0.02 * Math.cos(t * .9)); u.ice.value = m[3] + pulse; u.dark.value = m[4]; u.ray.value = m[5]; u.rose.value = m[6];
  fogR.render(fogS, fogC);
}

// ================================================================ three
const canvas = document.getElementById("gl3d");
const SS = window.devicePixelRatio > 1.5 ? 1.5 : 1;       // finals render at 2x: draw the 3D sharper too
const R = new THREE.WebGLRenderer({ canvas, alpha: true, antialias: true, preserveDrawingBuffer: true });
R.setPixelRatio(SS); R.setSize(W, H, false); R.outputColorSpace = THREE.SRGBColorSpace; R.toneMapping = THREE.NeutralToneMapping; R.setClearColor(0, 0);
const scene = new THREE.Scene();
(() => {      // the light studio: a midnight-to-ice sky with pearl, violet and rose soft boxes, so every edge picks up the palette
  const env = new THREE.Scene(), g = new THREE.SphereGeometry(50, 32, 32), c = [], p = g.attributes.position;
  for (let i = 0; i < p.count; i++) { const y = p.getY(i) / 50, col = new THREE.Color("#141A44").lerp(new THREE.Color("#8E78E0"), clamp(y * .5 + .5)).lerp(new THREE.Color("#DDEBFF"), clamp(y * 1.4 - .4)); c.push(col.r, col.g, col.b); }
  g.setAttribute("color", new THREE.Float32BufferAttribute(c, 3));
  env.add(new THREE.Mesh(g, new THREE.MeshBasicMaterial({ vertexColors: true, side: THREE.BackSide })));
  const box = (x, y, z, w, h, col, k) => { const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ color: new THREE.Color(col).multiplyScalar(k), side: THREE.DoubleSide })); m.position.set(x, y, z); m.lookAt(0, 0, 0); env.add(m); };
  box(-24, 18, 22, 16, 26, PEARL, 7); box(26, 6, 18, 8, 30, LAV, 5); box(0, -24, 16, 30, 8, ICE, 2.5); box(12, 26, -8, 24, 10, "#FFD9EE", 4); box(-30, -4, -4, 6, 30, "#8FB8FF", 5);
  scene.environment = new THREE.PMREMGenerator(R).fromScene(env, 0.03).texture; scene.environmentIntensity = 0.95;
  const key = new THREE.DirectionalLight(0xffffff, 1.5); key.position.set(-600, 1100, 1500); scene.add(key);
  const rim = new THREE.DirectionalLight(0xb9a6f2, 1.6); rim.position.set(900, -200, 300); scene.add(rim);
})();
const cam = new THREE.PerspectiveCamera(2 * Math.atan(H / 2 / D) * 180 / Math.PI, W / H, 10, 9000); cam.position.set(0, 0, D);
const pearlM = (c, o = {}) => new THREE.MeshPhysicalMaterial({ color: new THREE.Color(c), roughness: 0.2, metalness: 0.1, clearcoat: 1, clearcoatRoughness: 0.06, iridescence: 1, iridescenceIOR: 1.35, iridescenceThicknessRange: [180, 520], ...o });
const M = { body: pearlM("#FFFFFF", { metalness: 0.45, roughness: 0.14, envMapIntensity: 1.35 }), glyph: pearlM("#FFFFFF", { emissive: new THREE.Color("#CFE3FF"), emissiveIntensity: 0.78, roughness: 0.1 }), glyphR: pearlM("#FFD3E8", { emissive: new THREE.Color("#FF7FBE"), emissiveIntensity: 0.6 }),
  cap: pearlM("#D9E2FF", { roughness: 0.28 }), ink: pearlM("#3A2A8C", { roughness: 0.25, metalness: 0.2 }), card: pearlM("#E9EEFF", { roughness: 0.3 }),
  prism: pearlM("#DCEBFF", { transparent: true, opacity: 0.5, roughness: 0.05, side: THREE.DoubleSide, depthWrite: false }) };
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
const FR = [], FP = [];   // the reel Creedom checked: one still per second, and 10 fps playback
const play = (sec) => FP[Math.floor(clamp(sec, 0, 22.05) * 10 + 1e-6)];
const loadImg = (src) => new Promise((ok, no) => { const i = new Image(); i.onload = () => ok(i); i.onerror = no; i.src = src; });

// ---------------------------------------------------------------- the phone and its talking reel
const SW = 400, SH = 866, S = 2, BD = 40;
const phone = new THREE.Group(); scene.add(phone);
phone.add(new THREE.Mesh(plate(SW + 30, SH + 32, BD, 63, 9), M.body));
[[-1, 200, 70], [-1, 290, 70], [1, 250, 120]].forEach(([s, y, h]) => { const b = new THREE.Mesh(rbox(8, h, 18, 4), M.body); b.position.set(s * (SW / 2 + 19), SH / 2 - y, 0); phone.add(b); });
{ const isle = new THREE.Mesh(plate(170, 170, 22, 44, 5), M.body); isle.position.set(104, SH / 2 - 112, -BD / 2 - 6); phone.add(isle);      // the back, seen when it spins
  [[-38, 38], [-38, -38], [38, 0]].forEach(([x, y]) => { const l = new THREE.Mesh(new THREE.CylinderGeometry(30, 30, 14, 36), pearlM("#1A1650", { roughness: .05 })); l.rotation.x = Math.PI / 2; l.position.set(104 + x, SH / 2 - 112 + y, -BD / 2 - 18); phone.add(l); }); }
const scr = canvasTex(SW * S, SH * S);
const screen = new THREE.Mesh(new THREE.PlaneGeometry(SW, SH), new THREE.MeshBasicMaterial({ map: scr.tex, transparent: true, toneMapped: false })); screen.position.z = BD / 2 + 0.6; phone.add(screen);
const glare = (() => { const { ctx, tex } = canvasTex(256, 512), g = ctx.createLinearGradient(0, 0, 256, 512);
  g.addColorStop(0.4, "rgba(255,255,255,0)"); g.addColorStop(0.5, "rgba(255,255,255,.22)"); g.addColorStop(0.6, "rgba(255,255,255,0)"); ctx.fillStyle = g; ctx.fillRect(0, 0, 256, 512);
  const m = new THREE.Mesh(new THREE.PlaneGeometry(SW, SH), new THREE.MeshBasicMaterial({ map: tex, transparent: true, depthWrite: false })); m.position.z = BD / 2 + 1.4; phone.add(m); return m; })();

// the call: your last reel rings (S1), gets answered on "talk", rings again on "Then it", and stays on the line for the CTA
const ICO = { call: "M6.62 10.79c1.44 2.83 3.76 5.14 6.59 6.59l2.2-2.2c.27-.27.67-.36 1.02-.24 1.12.37 2.33.57 3.57.57.55 0 1 .45 1 1V20c0 .55-.45 1-1 1-9.39 0-17-7.61-17-17 0-.55.45-1 1-1h3.5c.55 0 1 .45 1 1 0 1.25.2 2.45.57 3.57.11.35.03.74-.25 1.02l-2.2 2.2z",
  mic: "M12 14c1.66 0 2.99-1.34 2.99-3L15 5c0-1.66-1.34-3-3-3S9 3.34 9 5v6c0 1.66 1.34 3 3 3zm5.3-3c0 3-2.54 5.1-5.3 5.1S6.7 14 6.7 11H5c0 3.41 2.72 6.23 6 6.72V21h2v-3.28c3.28-.48 6-3.3 6-6.72h-1.7z",
  spk: "M3 9v6h4l5 5V4L7 9H3zm13.5 3c0-1.77-1.02-3.29-2.5-4.03v8.05c1.48-.73 2.5-2.25 2.5-4.02zM14 3.23v2.06c2.89.86 5 3.54 5 6.71s-2.11 5.85-5 6.71v2.06c4.01-.91 7-4.49 7-8.77s-2.99-7.86-7-8.77z" };
Object.keys(ICO).forEach((k) => (ICO[k] = new Path2D(ICO[k])));      // Material Icons (Apache 2.0)
const MINT = "#3FD398", RED = "#FF5788";
let blurBg = null;
function button(c, x, y, r, col, ico, inkCol, rot = 0, sc = 1) {
  c.save(); c.translate(x, y); c.scale(sc, sc); c.fillStyle = col; c.beginPath(); c.arc(0, 0, r, 0, 7); c.fill(); const g = c.createLinearGradient(0, -r, 0, r); g.addColorStop(0, "rgba(255,255,255,.38)"); g.addColorStop(.5, "rgba(255,255,255,0)"); c.fillStyle = g; c.fill();
  c.rotate(rot); const k = r * .046; c.scale(k, k); c.translate(-12, -12); c.fillStyle = inkCol; c.fill(ICO[ico]); c.restore();
}
function callState(t) {      // on: 0 ringing .. 1 connected; t0: when this call was answered
  const tt = t >= T.tlp ? 0 : t, second = tt > T.S4 - .3 , t0 = second ? T.t_ans : T.t_talk;
  return { tt, second, t0, on: ioCub(pr(tt, t0 - .06, .34)), press: pr(tt, t0 - .2, .16) };
}
const ringing = (t) => (t >= T.tlp ? 0 : Math.max(win(t, .04, .46, .05, .08), win(t, .54, T.t_talk - .1, .05, .08), win(t, T.S4 + .16, T.t_ans - .06, .08, .06)));
function reelThumb(c, x, y, w, k, prog) {
  const h = w * 16 / 9, r0 = w * .12; c.save(); c.shadowColor = "rgba(11,10,50,.55)"; c.shadowBlur = 60; c.shadowOffsetY = 24; c.fillStyle = "#fff"; rr(c, x - w / 2 - 5, y - h / 2 - 5, w + 10, h + 10, r0 + 5); c.fill(); c.restore();
  c.save(); rr(c, x - w / 2, y - h / 2, w, h, r0); c.clip(); c.drawImage(play(k), x - w / 2, y - h / 2, w, h); c.fillStyle = "rgba(43,27,99,.28)"; c.fillRect(x - w / 2, y + h / 2 - 9, w, 9); c.fillStyle = VIO; c.fillRect(x - w / 2, y + h / 2 - 9, w * prog, 9); c.restore();
}
function callScreen(c, t) {
  const { tt, second, t0, on, press } = callState(t), X = 200;
  c.drawImage(blurBg, 0, 0, SW, SH); const g = c.createLinearGradient(0, 0, 60, SH); g.addColorStop(0, "rgba(58,40,150,.80)"); g.addColorStop(.5, "rgba(116,88,214,.62)"); g.addColorStop(1, "rgba(30,20,92,.88)"); c.fillStyle = g; c.fillRect(0, 0, SW, SH);
  c.textAlign = "center"; c.fillStyle = "#fff"; c.font = "700 50px Inter"; c.letterSpacing = "-1.6px"; c.fillText("Your last reel", X, 114); c.letterSpacing = "0px";
  const sub = second ? "Calling back" : "is calling", s2 = Math.max(0, Math.floor(tt - t0));
  if (on < 1) { c.globalAlpha = .92 * (1 - on); c.font = "500 33px Inter"; c.fillText(sub, X - 18, 158); const wd = c.measureText(sub).width / 2; for (let i = 0; i < 3; i++) { c.globalAlpha = (1 - on) * (.35 + .6 * (.5 + .5 * Math.sin(tt * 9 - i * 1.1 + 1.5))); c.beginPath(); c.arc(X - 18 + wd + 11 + i * 12, 153, 3.6, 0, 7); c.fill(); } }
  if (on > 0) { c.globalAlpha = on; c.font = "700 31px Mono"; c.fillText(`00:${String(s2).padStart(2, "0")}`, X, 158); } c.globalAlpha = 1;
  const w = lerp(212, 156, on), y = lerp(404, 334, on);
  for (let i = 0; i < 3; i++) { const q = (tt * .95 + i / 3 + .12) % 1, e = 8 + 30 * q; c.strokeStyle = `rgba(255,255,255,${(.62 * (1 - q) ** 1.4 * (1 - on)).toFixed(3)})`; c.lineWidth = 5 * (1 - q) + 1; rr(c, X - w / 2 - e, y - w * 8 / 9 - e, w + 2 * e, w * 16 / 9 + 2 * e, w * .12 + e); c.stroke(); }
  const f = (tt + .3) % 22; reelThumb(c, X, y, w, f, f / 22.5);
  if (on < 1) { c.globalAlpha = 1 - on; const pu = (tt * 1.5 + .2) % 1, sc = 1 - .14 * Math.sin(Math.PI * press) + .05 * Math.sin(tt * 9);
    if (!second) { button(c, 104, 700, 45, RED, "call", "#fff", Math.PI * .75); c.strokeStyle = hexA(MINT, .8 * (1 - pu)); c.lineWidth = 5; c.beginPath(); c.arc(296, 700, 45 + 30 * pu, 0, 7); c.stroke(); button(c, 296, 700, 45, MINT, "call", "#fff", 0, sc);
      c.fillStyle = "#fff"; c.font = "500 24px Inter"; c.fillText("Decline", 104, 782); c.fillText("Answer", 296, 782); }
    c.globalAlpha = 1; }
  const k = (second ? 1 : oBack(on, 1.4)) * (1 - win(tt, T.t_exactly - .15, T.S2 + .1, .25, .3)); if (k > .02) { const hot = second || tt > T.t_let; button(c, 86, 716, 40 * k, "rgba(255,255,255,.24)", "mic", "#fff"); button(c, 200, 716, 45 * k, RED, "call", "#fff", Math.PI * .75); button(c, 314, 716, 40 * k, hot ? "#fff" : "rgba(255,255,255,.24)", "spk", hot ? VIO : "#fff", 0, 1 + .16 * bump(tt, T.t_let, 1, 7)); }
  if (press > 0 && on < 1 && !second) { c.fillStyle = hexA("#DFFFF2", .5 * (1 - on)); c.beginPath(); c.arc(296, 700, 45 + 900 * iCub(pr(tt, t0 - .08, .3)), 0, 7); c.fill(); }
}
function drawScreen(t, mode, k = 0, blur = 0, fk = 0) {       // mode "call" | "frame"
  const c = scr.ctx; c.setTransform(S, 0, 0, S, 0, 0); c.clearRect(0, 0, SW, SH); c.save(); rr(c, 0, 0, SW, SH, 48); c.clip();
  if (mode === "call") callScreen(c, t);
  else {
    if (blur > .3) c.filter = `blur(${(blur * S).toFixed(1)}px)`;
    const im = play(k), cw = im.height * SW / SH; c.drawImage(im, (im.width - cw) / 2, 0, cw, im.height, 0, 0, SW, SH); c.filter = "none";
    const p = (k + fk) / 23; c.fillStyle = "rgba(255,255,255,.4)"; rr(c, 24, 826, 352, 6, 3); c.fill(); c.fillStyle = "#fff"; rr(c, 24, 826, Math.max(6, 352 * p), 6, 3); c.fill(); c.beginPath(); c.arc(24 + 352 * p, 829, 8, 0, 7); c.fill();      // the reel's progress line
  }
  c.fillStyle = "#0B0B16"; rr(c, 142, 16, 116, 30, 15); c.fill(); c.restore(); scr.tex.needsUpdate = true;
}
// ---------------------------------------------------------------- the voice: 23 glass bars, one per second of the reel, lifted off its progress line
const wave = new THREE.Group(); scene.add(wave); const BARS = [];
{ const cy = new THREE.CylinderGeometry(1, 1, 1, 24, 1, true), sp = new THREE.SphereGeometry(1, 24, 16);
  for (let i = 0; i < 23; i++) { const c = new THREE.Color(PEARL).lerp(new THREE.Color(i % 2 ? "#BBD6FF" : "#D6C6FF"), .42), m = pearlM("#FFFFFF", { roughness: .1 }); m.color.copy(c); m.emissive = c.clone(); m.emissiveIntensity = .5; const g = new THREE.Group(), a = new THREE.Mesh(cy, m), b = new THREE.Mesh(sp, m), d = new THREE.Mesh(sp, m); g.add(a, b, d); g.userData = { a, b, d, m, c }; wave.add(g); BARS.push(g); } }
const waveY = (P) => P.y + 127 * P.s;
function waveOn(t) { if (t >= T.tlp) return 1 - oCub(pr(t, T.tlp, .16)); return Math.max(win(t, T.t_talk - .04, T.t_gave - .02, .42, .2), win(t, T.t_ans - .04, T.t_z0 - .08, .36, .18), win(t, T.S8 + .12, T.tlp + 1, .4, .1)); }
function drawWave(t, P) {
  const on = waveOn(t); wave.visible = on > .07; if (!wave.visible) return; const n = clamp(P.s, .6, 1), hot = oBack(pr(t, T.t_second + .16, .3)) * (t < T.S2 ? 1 : 1 - pr(t, T.S2, .3)) * (t < T.S3 ? 1 : 0);
  wave.position.set(0, wy(waveY(P)), 96); wave.rotation.set(.05 * Math.sin(t * 1.2), .07 * Math.sin(t * .9), 0);
  BARS.forEach((g, i) => { const d = Math.abs(i - 11), live = Math.max(0, amp(Math.max(0, t - d * .026))), env = .30 + .70 * Math.cos(d / 11 * 1.25), v = live * env * (.62 + .38 * Math.sin(t * 13 + i * 2.3) * Math.cos(t * 7.1 - i * 1.1)), is16 = i === 16 ? hot : 0;
    const h = (14 + 270 * Math.pow(v, 1.15)) * on + 120 * is16, rad = 12.5 * (.35 + .65 * on) * (1 + .28 * is16), { a, b, d: e, m, c } = g.userData;
    g.position.set((110 + i * 39.1 - 540) * on * lerp(.88, 1, (n - .6) / .4), 5 * Math.sin(t * 2.4 + i * .5), 10 * Math.sin(t * 1.6 + i * .4)); a.scale.set(rad, Math.max(1, h), rad); b.scale.setScalar(rad); e.scale.setScalar(rad); b.position.y = h / 2; e.position.y = -h / 2;
    m.color.copy(c).lerp(new THREE.Color(ROSE), clamp(is16)); m.emissive.copy(m.color); m.emissiveIntensity = .6 + .4 * v + .5 * clamp(is16); });
}
// pose keyframes: [time, duration, x, y, scale, rx, ry, rz]
const POSE = [[0, .1, 540, 1062, 1.0, .02, -.26, .03], [T.t_exactly - .1, .7, 540, 1010, .9, .05, .22, -.03], [T.S2 - .05, .45, 540, 1062, 1.02, 0, -.2, .05], [T.t_gave - .1, .5, 540, 792, .43, .12, -.3 + 6.283, -.05],
  [T.S3 - .16, .3, 540, 905, .001, 0, 6.6, 0], [T.S4 - .1, .42, 540, 1062, 1.0, 0, 6.283 + .1, -.02], [T.t_z0 - .2, .45, 540, 985, .6, .03, 6.283 - .3, .02], [T.t_z1 - .2, .5, 540, 985, .6, .03, 12.566 + .28, -.02],
  [T.S5 - .15, .45, 540, 985, .6, .05, 18.85 - .22, .03], [T.t_split - .45, .4, 540, 880, .001, .4, 18.85, 0], [T.t_sharp - .55, .5, 540, 1030, .98, 0, 18.85 - .16, 0], [T.S8 - .12, .45, 540, 1075, .8, .03, 18.85 + .14, .02], [T.tlp, .42, 540, 1062, 1.0, .02, 18.85 - .26, .03]];
function phonePose(t) {
  let i = 0; while (i + 1 < POSE.length && t >= POSE[i + 1][0]) i++;
  const a = POSE[Math.max(0, i - 1)], b = POSE[i], e = i ? ioCub(pr(t, b[0], b[1])) : 1, v = b.map((q, k) => lerp(a[k], q, e));
  const live = t >= T.tlp ? 1 - e : clamp(t / .5);
  return { x: v[2], y: v[3] + live * 9 * Math.sin(t * 1.5), s: Math.max(.001, v[4]), rx: v[5] + live * .03 * Math.sin(t * 1.3), ry: v[6] + live * .09 * Math.sin(t * 1.05), rz: v[7] + live * .014 * Math.sin(t * 1.7) };
}

// ---------------------------------------------------------------- frame cards (real frames of the reel)
const frameTex = [];
function frameCard(w, h, i, z = 14) { const g = new THREE.Group(); g.add(new THREE.Mesh(plate(w + 12, h + 12, z, 22 * w / 270 + 7, 3), M.card)); const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ map: frameTex[i], transparent: true, toneMapped: false })); m.position.z = z / 2 + .7; g.add(m); g.userData.face = m; g.visible = false; scene.add(g); return g; }
let iris = [], pupil, strip = [], two = [], fan = [], prism, keys = [], ts0, ts1, ts2, score;
function buildObjects() {
  for (let i = 0; i < 23; i++) { const { ctx, tex } = canvasTex(270, 480); rr(ctx, 0, 0, 270, 480, 22); ctx.clip(); ctx.drawImage(FR[i], 0, 0, 270, 480); frameTex.push(tex); }
  for (let i = 0; i < 23; i++) { const g = frameCard(58, 103, i, 8); iris.push(g); }
  { const g = new THREE.Group(), c = canvasTex(512, 512); const m = new THREE.Mesh(new THREE.CircleGeometry(150, 64), new THREE.MeshBasicMaterial({ map: c.tex, transparent: true, toneMapped: false })); m.position.z = 30; g.add(m); g.add(new THREE.Mesh(new THREE.TorusGeometry(154, 9, 16, 72), M.glyph)); g.visible = false; scene.add(g); pupil = { g, c }; }
  for (let i = 11; i < 23; i++) { const g = frameCard(150, 267, i, 12); g.userData.i = i; strip.push(g); }
  two = [frameCard(200, 355, 21), frameCard(200, 355, 18)]; fan = [frameCard(196, 348, 12), frameCard(196, 348, 13)];
  const sh = new THREE.Shape(); sh.moveTo(0, 92); sh.lineTo(-98, -72); sh.lineTo(98, -72); sh.closePath();
  prism = new THREE.Mesh(new THREE.ExtrudeGeometry(sh, { depth: 90, bevelEnabled: true, bevelSize: 6, bevelThickness: 6, bevelSegments: 3 }), M.prism); prism.geometry.translate(0, 0, -45); prism.add(new THREE.LineSegments(new THREE.EdgesGeometry(prism.geometry, 25), new THREE.LineBasicMaterial({ color: "#FFFFFF", transparent: true, opacity: .95 }))); prism.visible = false; scene.add(prism);
  ts0 = word3d("rg", "0:00", 150, M.glyph); ts1 = word3d("rg", "0:11", 150, M.glyph); ts2 = word3d("rg", "0:16", 150, M.glyphR); score = word3d("rg", "4.4", 270, M.glyph, 40);
  [..."LISTEN"].forEach((ch, i) => { const g = new THREE.Group(), cap = new THREE.Mesh(rbox(126, 138, 56, 26), M.cap); g.add(cap); const em = 74 / G.rg.cap, m = new THREE.Mesh(glyphGeo("rg", ch, 74, 10, 3), M.ink); m.position.set(-G.rg.glyphs[ch].adv * em / 2, -37, 34); g.add(m); g.visible = false; scene.add(g); keys.push(g); });
}
function showWord(w, t, a, b, x, y, s = 1) {      // letters drop out of the mist one by one, then float
  const on = t >= a && t < b; w.root.visible = on; if (!on) return;
  const o = iCub(pr(t, b - .22, .22)); w.root.position.set(wx(x), wy(y) + 80 * o, 40); w.root.scale.setScalar(Math.max(.001, s * (1 - o))); w.root.rotation.set(.06 * Math.sin(t * 1.4), .16 * Math.sin(t * 1.1), 0);
  w.L.forEach((p, i) => { const q = pr(t, a + i * .06, .42), e = oBack(q, 1.9); p.position.set(p.userData.x, 190 * (1 - oCub(q)) + 4 * Math.sin(t * 2.4 + i), 420 * (1 - oCub(q))); p.rotation.set(-1.3 * (1 - oCub(q)), 1.6 * (1 - oCub(q)), 0); p.scale.setScalar(Math.max(.001, e)); });
}

// ================================================================ 2D light
const A = document.getElementById("fxa").getContext("2d"), B = document.getElementById("fxb").getContext("2d");
function glowPath(c, col, a, w, draw) { c.lineCap = c.lineJoin = "round"; [[w * 7, .10], [w * 3.2, .22], [w, .95]].forEach(([lw, k]) => { c.strokeStyle = hexA(col, a * k); c.lineWidth = lw; c.beginPath(); draw(c); c.stroke(); }); }
function blob(c, x, y, r, col, a) { const g = c.createRadialGradient(x, y, 0, x, y, r); g.addColorStop(0, hexA(col, a)); g.addColorStop(.4, hexA(col, a * .4)); g.addColorStop(1, hexA(col, 0)); c.fillStyle = g; c.fillRect(x - r, y - r, 2 * r, 2 * r); }
function ribbons(t, y0, k) {        // the voice, as silk: seven strands that swell with the words
  if (k < .02) return; const v = amp(t) * .75 + amp(t - .06) * .25;
  for (let i = 0; i < 7; i++) { const col = [ICE, LAV, "#8FB8FF", PEARL, "#E3A8E8", LAV, ICE][i], ph = i * .55, am = (26 + 150 * v) * (1 - Math.abs(i - 3) * .13);
    glowPath(A, col, k * (.34 + .5 * v) * (1 - Math.abs(i - 3) * .12), 3.2, (c) => { for (let x = -30; x <= 1110; x += 18) { const e = Math.pow(Math.sin(Math.PI * clamp((x + 30) / 1140)), .7), y = y0 + (i - 3) * 13 * e + am * (.45 + .55 * e) * Math.sin(x * .0085 + t * 5.2 + ph) * Math.cos(x * .0041 - t * 2.3 + ph * 1.7); x < -20 ? c.moveTo(x, y) : c.lineTo(x, y); } }); }
}
function voiceArcs(t, x, y, k) {     // rings of sound leaving the mouth on each word
  if (k < .02) return; for (const [s] of T.WORDS) { const a = t - s; if (a < 0 || a > .8) continue; const r = 210 + 620 * oCub(a / .8); [-1, 1].forEach((d) => glowPath(A, PEARL, k * .6 * (1 - a / .8) ** 1.5, 3.5, (c) => c.arc(x, y, r, d > 0 ? -.62 : Math.PI - .62, d > 0 ? .62 : Math.PI + .62))); }
}
function almond(c, x, y, w, h) { c.moveTo(x - w, y); c.bezierCurveTo(x - w * .5, y - h * 1.32, x + w * .5, y - h * 1.32, x + w, y); c.bezierCurveTo(x + w * .5, y + h * 1.32, x - w * .5, y + h * 1.32, x - w, y); }
function drawA(t) {
  A.clearRect(0, 0, W, H); A.globalCompositeOperation = "source-over"; const loop = t >= T.tlp;
  const face = loop ? 1 : Math.max(win(t, -1, T.t_gave, .1, .3), win(t, T.S4 - .05, T.t_z0 - .05, .25, .25), win(t, T.S8 + .1, T.tlp + 1, .4, .2)), P = phonePose(t);
  A.globalCompositeOperation = "lighter";
  if (P.s > .05) blob(A, P.x, P.y, 760 * Math.max(.6, P.s), LAV, .30 + .16 * amp(t));
  const wv = waveOn(t); ribbons(loop ? 0 : t, P.s > .5 ? waveY(P) : 1040, wv * .62); ribbons(t, 1010, .42 * (win(t, T.t_z0, T.S5, .3, .3)));
  voiceArcs(loop ? 0 : t, P.x, waveY(P), face * .8 * wv);
  const rg = ringing(t); if (rg > .01) for (let i = 0; i < 3; i++) { const q = (t * 2.1 + i / 3) % 1; [-1, 1].forEach((d) => glowPath(A, PEARL, rg * .8 * (1 - q), 5, (c) => c.arc(P.x, P.y, (300 + 230 * q) * P.s, d > 0 ? -.5 : Math.PI - .5, d > 0 ? .5 : Math.PI + .5))); }
  // S3: the eye
  const e = win(t, T.S3 - .12, T.S4 - .02, .35, .22);
  if (e > .01) { const bl = win(t, T.t_viewer, T.t_viewer + .34, .12, .16), hgt = 268 * oCub(pr(t, T.S3 - .1, .5)) * (1 - .97 * bl) + 3, y = 905; blob(A, 540, y, 640, ICE, .5 * e);
    A.globalCompositeOperation = "source-over"; A.fillStyle = hexA("#0B1026", .62 * e); A.beginPath(); almond(A, 540, y, 470, hgt); A.fill(); A.globalCompositeOperation = "lighter";
    glowPath(A, PEARL, e, 6, (c) => almond(c, 540, y, 470, hgt)); glowPath(A, LAV, e * .6, 3, (c) => { c.moveTo(90, y - hgt * .5 - 30); c.bezierCurveTo(320, y - hgt * 1.4 - 60, 760, y - hgt * 1.4 - 60, 990, y - hgt * .5 - 30); });
    for (let i = 0; i < 11; i++) { const u = .1 + .8 * i / 10, x = lerp(70, 1010, u), ly = y - hgt * .99 * Math.sin(Math.PI * u) - 6, d = (u - .5) * 2, ln = 46 + 26 * Math.abs(d); glowPath(A, PEARL, e * .9, 5, (c) => { c.moveTo(x, ly); c.quadraticCurveTo(x + d * ln * .4, ly - ln * .75, x + d * ln * 1.15, ly - ln); }); } }
  // S5: one beam of attention meets the prism and splits; S6: back to one
  const sp = win(t, T.t_split - .32, T.S6 + .05, .3, .2);
  if (sp > .01) { const d1 = oCub(pr(t, T.t_split - .3, .3)), d2 = oCub(pr(t, T.t_split + .02, .32)), lost = ioCub(pr(t, T.t_finish - .75, .7)), fl = .92 + .08 * Math.sin(t * 40);
    beam(A, 540, 520, 540, lerp(520, 735, d1), 22, 34, PEARL, .95 * sp); if (d2 > 0) { beam(A, 505, 785, lerp(505, 275, d2), lerp(785, 960, d2), 16, 130, ICE, sp * lerp(.85, .16 * fl, lost)); beam(A, 575, 785, lerp(575, 805, d2), lerp(785, 960, d2), 16, 150, ROSE, sp * lerp(.75, 1, lost)); }
    blob(A, 540, 765, 240, PEARL, .7 * sp); }
  const one = win(t, T.t_keep - .12, T.S7, .25, .2); if (one > .01) { beam(A, 540, 480, 540, 1150, 60, 330, PEARL, .8 * one); blob(A, 540, 960, 560, ICE, .6 * one); }
  // S7: the score ring
  const sr = win(t, T.S7, T.t_says + .08, .25, .25); if (sr > .01) { const q = .88 * ioCub(pr(t, T.S7 + .15, .95)); glowPath(A, LAV, .35 * sr, 6, (c) => c.arc(540, 800, 262, 0, 7)); glowPath(A, PEARL, sr, 10, (c) => c.arc(540, 800, 262, -Math.PI / 2, -Math.PI / 2 + 2 * Math.PI * Math.max(.002, q))); const a = -Math.PI / 2 + 2 * Math.PI * q; blob(A, 540 + 262 * Math.cos(a), 800 + 262 * Math.sin(a), 90, PEARL, .9 * sr); A.globalCompositeOperation = "source-over"; A.fillStyle = hexA(MID, .42 * sr); A.beginPath(); A.arc(540, 800, 250, 0, 7); A.fill(); A.globalCompositeOperation = "lighter"; }
}
function beam(c, x0, y0, x1, y1, w0, w1, col, a) { const dx = x1 - x0, dy = y1 - y0, L = Math.hypot(dx, dy) || 1, nx = -dy / L, ny = dx / L; [[1.7, .16], [1, .30], [.42, .55]].forEach(([k, q]) => { const g = c.createLinearGradient(x0, y0, x1, y1); g.addColorStop(0, hexA(col, a * q)); g.addColorStop(1, hexA(col, a * q * .55)); c.fillStyle = g; c.beginPath(); c.moveTo(x0 + nx * w0 * k / 2, y0 + ny * w0 * k / 2); c.lineTo(x1 + nx * w1 * k / 2, y1 + ny * w1 * k / 2); c.lineTo(x1 - nx * w1 * k / 2, y1 - ny * w1 * k / 2); c.lineTo(x0 - nx * w0 * k / 2, y0 - ny * w0 * k / 2); c.fill(); }); }
function star(c, x, y, r, a, col = PEARL) { c.fillStyle = hexA(col, a); c.beginPath(); for (let i = 0; i < 8; i++) { const q = i * Math.PI / 4, k = i % 2 ? r * .16 : r; c.lineTo(x + k * Math.sin(q), y - k * Math.cos(q)); } c.fill(); }
const BURST = [[T.t_talk, 540, 1060, 460], [T.t_second, 0, 1400, 170], [T.S4 + .35, 540, 1060, 520], [T.t_z0 + .2, 540, 612, 300], [T.t_z1 + .2, 540, 612, 300], [T.t_split, 540, 765, 260], [T.t_cut + .3, 540, 930, 420], [T.t_keep + .1, 540, 930, 420], [T.S7 + 1.05, 540, 800, 400], [T.t_sharp + .12, 540, 1030, 520], [T.t_listen + .2, 540, 650, 460]];
function drawB(t) {
  B.clearRect(0, 0, W, H); B.globalCompositeOperation = "lighter"; const loop = t >= T.tlp;
  for (let i = 0; i < 64; i++) { const sp = 14 + 34 * hash(i), y = 1900 - ((hash(i + 50) * 1900 + (loop ? 0 : t) * sp * 2) % 1900), x = hash(i + 9) * 1080 + 26 * Math.sin((loop ? 0 : t) * .8 + i), tw = .35 + .65 * Math.sin((loop ? 0 : t) * (1.5 + hash(i + 3) * 2) + i) ** 2; star(B, x, y, 5 + 9 * hash(i + 77), .55 * tw * (y < 560 ? .45 : 1)); }
  for (const [t0, x, y, r] of BURST) { const a = t - t0; if (a < 0 || a > .75 || !x) continue; const q = oCub(a / .75); for (let i = 0; i < 16; i++) { const an = i / 16 * 6.283 + hash(i + t0) * .5, d = r * (.35 + .65 * q) * (.7 + .5 * hash(i * 3 + t0)); star(B, x + d * Math.cos(an), y + d * Math.sin(an), 10 + 20 * hash(i + 5), .95 * (1 - a / .75)); } }
  // S1: the ruler of seconds, searching for the one to fix
  const ru = win(t, T.t_exactly - .15, T.S2 + .02, .3, .18);
  if (ru > .01) { const y = 1452, hit = pr(t, T.t_second - .05, .3), pos = lerp(1 + 20 * (.5 + .5 * Math.sin((t - T.t_exactly) * 4.6 - 1.4)), 16, ioCub(hit));
    B.globalCompositeOperation = "source-over"; const g = B.createLinearGradient(0, 1330, 0, 1540); g.addColorStop(0, "rgba(43,27,99,0)"); g.addColorStop(.5, `rgba(43,27,99,${.34 * ru})`); g.addColorStop(1, "rgba(43,27,99,0)"); B.fillStyle = g; B.fillRect(0, 1330, W, 210); B.globalCompositeOperation = "lighter";
    for (let i = 0; i < 23; i++) { const u = pr(t, T.t_exactly - .15 + i * .014, .25), x = 110 + i * 39.1, n = Math.exp(-((i - pos) ** 2) / 2.4), h = (34 + 62 * n) * oBack(u); B.fillStyle = hexA(i === 16 && hit > .8 ? ROSE : PEARL, ru * (.45 + .55 * n)); rr(B, x - 4, y - h, 8, h, 4); B.fill(); }
    const px = 110 + pos * 39.1; blob(B, px, y - 60, 130 + 90 * bump(t, T.t_second + .22, 1, 4), hit > .8 ? ROSE : ICE, .85 * ru); beam(B, px, 1290, px, y, 10, 26, hit > .8 ? ROSE : PEARL, .8 * ru);
    B.globalCompositeOperation = "source-over"; const lx = clamp(px, 170, 910); B.fillStyle = hexA(PEARL, ru); rr(B, lx - 74, 1236, 148, 62, 31); B.fill(); B.fillStyle = "#2B1B63"; B.font = "700 32px Mono"; B.textAlign = "center"; B.fillText(hit > .8 ? "0:??" : `0:${String(Math.round(pos)).padStart(2, "0")}`, lx, 1278); }
  // S6: the blades of light
  [[T.t_cut, -312], [T.t_cut + .24, 312]].forEach(([t0, dx]) => { const a = pr(t, t0 - .06, .12), f = pr(t, t0 + .06, .4); if (a > 0 && f < 1) { B.globalCompositeOperation = "lighter"; beam(B, 540 + dx + 60, 660, 540 + dx + lerp(60, -60, a), lerp(660, 1210, a), 5, 12 + 30 * (1 - f), PEARL, 1 - f); blob(B, 540 + dx, 930, 330, PEARL, .8 * (1 - f)); } });
  // S7: focus brackets close on the reel as it snaps sharp
  const fb = win(t, T.t_sharp - .4, T.S8 - .05, .2, .15); if (fb > .01) { const k = ioCub(pr(t, T.t_sharp - .2, .4)), w = lerp(320, 236, k), h = lerp(500, 462, k), y = 1030; B.globalCompositeOperation = "lighter"; [[-1, -1], [1, -1], [1, 1], [-1, 1]].forEach(([a, b]) => glowPath(B, k > .95 ? ICE : PEARL, fb, 7, (c) => { c.moveTo(540 + a * w, y + b * (h - 80)); c.lineTo(540 + a * w, y + b * h); c.lineTo(540 + a * (w - 80), y + b * h); })); }
  // white flash of mist on the cuts
}

let lastT = -1;
function render(t) {
  if (t === lastT) return; lastT = t; const loop = t >= T.tlp;
  drawFog(t); drawA(t); drawB(t);
  const P = phonePose(t); phone.visible = P.s > .02; if (!phone.visible) wave.visible = false;
  if (phone.visible) {
    const bz = ringing(t), hit = bump(t, T.t_talk, 1, 6) + bump(t, T.t_ans, 1, 6) + bump(t, T.t_sharp + .1, .8, 6);
    phone.position.set(wx(P.x) + 7 * bz * Math.sin(t * 71), wy(P.y) + 4 * bz * Math.sin(t * 83), 0); phone.rotation.set(P.rx, P.ry, P.rz + .034 * bz * Math.sin(t * 64)); drawWave(t, P); phone.scale.setScalar(P.s * (1 + .03 * hit)); glare.material.map.offset.x = -.38 * Math.sin(t * .7);
    if (loop || t < T.t_gave + .15 || (t > T.S4 - .2 && t < T.t_z0 + .02) || t >= T.S8 + .1) drawScreen(t, "call");
    else if (t < T.S3 + .1) drawScreen(t, "frame", (t - T.t_gave - .15) * 1.6);      // it turns round: this is the reel I gave it
    else if (t < T.t_z1 + .02) { const q = Math.min(2.9, .2 + (t - T.t_z0) * 1.05); drawScreen(t, "frame", q, 0, 0); }
    else if (t < T.S5 + .05) drawScreen(t, "frame", 11 + Math.min(4.6, (t - T.t_z1) * 1.25));
    else if (t < T.S6) drawScreen(t, "frame", 16.1 + Math.min(2.2, (t - T.S5) * 1.1));
    else drawScreen(t, "frame", 12.4 + (t > T.t_sharp ? (t - T.t_sharp) * 1.5 : 0), 15 * (1 - ioCub(pr(t, T.t_sharp - .15, .32))));
  }
  // the iris of seconds
  const ei = pr(t, T.S3 - .05, .6), eo = iCub(pr(t, T.S4 - .26, .24)), onI = ei > 0 && eo < 1, bl = win(t, T.t_viewer, T.t_viewer + .34, .12, .16);
  const sec = clamp((t - T.S3 - .25) / (T.S4 - .35 - T.S3 - .25) * 22, 0, 22), si = Math.floor(sec), sf = ioCub(clamp((sec - si) * 1.6));
  iris.forEach((g, i) => { g.visible = onI; if (!onI) return; const q = oBack(pr(t, T.S3 - .05 + i * .014, .4), 1.6), an = (i - si - sf) / 23 * 6.283, r = lerp(520, 214, q) + 340 * eo, near = Math.exp(-(((i - sec + 34.5) % 23 - 11.5) ** 2) / .9);
    g.position.set(r * Math.sin(an), wy(905) + r * Math.cos(an) * (1 - .96 * bl), 10 + 60 * near); g.rotation.set(0, .3 * Math.sin(t + i), -an); g.scale.set(Math.max(.001, q * (.8 + .34 * near) * (1 - eo)), Math.max(.001, q * (.8 + .34 * near) * (1 - eo) * (1 - .9 * bl)), 1); g.userData.face.material.opacity = 1; });
  pupil.g.visible = onI; if (onI) { const c = pupil.c.ctx, q = oBack(pr(t, T.S3, .45), 1.6) * (1 - eo); c.clearRect(0, 0, 512, 512); c.save(); c.beginPath(); c.arc(256, 256, 256, 0, 7); c.clip(); c.drawImage(FR[si], 0, 150, 540, 540, 0, 0, 512, 512);
    const g = c.createRadialGradient(256, 256, 130, 256, 256, 256); g.addColorStop(0, "rgba(43,27,99,0)"); g.addColorStop(1, "rgba(43,27,99,.75)"); c.fillStyle = g; c.fillRect(0, 0, 512, 512); c.fillStyle = "rgba(255,255,255,.5)"; c.beginPath(); c.ellipse(160, 120, 62, 34, -.6, 0, 7); c.fill(); c.restore(); pupil.c.tex.needsUpdate = true;
    pupil.g.position.set(7 * Math.sin(t * 3), wy(905), 60); pupil.g.scale.set(Math.max(.001, q * .84), Math.max(.001, q * .84 * (1 - .95 * bl)), 1); }
  showWord(ts0, t, T.t_z0 - .1, T.t_z1 - .16, 540, 622); showWord(ts1, t, T.t_z1 - .1, T.S5 - .12, 540, 622); showWord(ts2, t, T.t_z2 - .1, T.t_split - .3, 540, 622); showWord(score, t, T.S7 - .02, T.t_says + .02, 540, 800);
  // 0:11: the cards fly out of the reel
  fan.forEach((g, i) => { const d = i ? 1 : -1, q = pr(t, T.t_cards - .1 + i * .1, .5), o = iCub(pr(t, T.S5 - .35, .25)); g.visible = q > 0 && o < 1 && t < T.S5; if (!g.visible) return; const e = oBack(q, 1.5); g.position.set(d * lerp(0, 338, e), wy(985) + 14 * Math.sin(t * 2 + i), lerp(-60, 30, oCub(q))); g.rotation.set(0, -d * (.42 + 1.8 * (1 - oCub(q))), -d * .07); g.scale.setScalar(Math.max(.001, oCub(q) * (1 - o))); });
  // the split
  const s2 = pr(t, T.t_split - .35, .4), s2o = iCub(pr(t, T.S6 - .12, .2)); prism.visible = s2 > 0 && s2o < 1; if (prism.visible) { prism.position.set(0, wy(765), 0); prism.rotation.set(.16, .34 + .22 * Math.sin(t * .9) + 3 * (1 - oCub(s2)), 0); prism.scale.setScalar(Math.max(.001, oBack(s2) * .8 * (1 - s2o))); }
  two.forEach((g, i) => { const d = i ? 1 : -1, q = pr(t, T.t_split + .02 + i * .08, .45); g.visible = q > 0 && s2o < 1; if (!g.visible) return; const lost = i ? 0 : ioCub(pr(t, T.t_finish - .75, .7)), e = oBack(q, 1.4);
    g.position.set(d * lerp(60, 255, e), wy(1075) + (i ? 12 : -16) * lost + 9 * Math.sin(t * 1.8 + i * 2), 20 - 120 * lost); g.rotation.set(0, d * (-.26 - 1.2 * (1 - oCub(q))), d * .03 - .06 * lost); g.scale.setScalar(Math.max(.001, oCub(q) * (1 - s2o) * (i ? 1 + .05 * oCub(pr(t, T.t_finish - .75, .7)) : 1 - .1 * lost))); g.userData.face.material.color.setScalar(1 - .55 * lost); });
  // the film strip: four seconds come out, the ends join
  const f1 = pr(t, T.S6 - .05, .5), f2 = iCub(pr(t, T.S7 - .2, .2)), join = ioCub(pr(t, T.t_seconds - .02, .45)), drop = iCub(pr(t, T.t_cut + .42, .5)), lift = oCub(pr(t, T.S6 + .2, .3)), foc = ioCub(pr(t, T.t_keep, .5));
  strip.forEach((g, n) => { const i = g.userData.i, bad = i >= 15 && i < 19; g.visible = f1 > 0 && f2 < 1 && !(bad && drop >= 1); if (!g.visible) return; const PIT = 172;
    let x = (i - 16.5) * PIT + 900 * (1 - oCub(f1)); if (!bad) x += (i < 15 ? 1 : -1) * 2 * PIT * join; x += -foc * 1.5 * PIT; const isAsk = i === 20;
    const wob = 6 * Math.sin(t * 2 + n), z = -Math.abs(x) * .22 + (isAsk ? 120 * foc : 0);
    g.position.set(x + (bad ? 40 * (i - 16.5) * drop : 0), wy(930) + wob + (bad ? 34 * lift - 900 * drop : 0), z + (bad ? 40 * lift : 0)); g.rotation.set(bad ? -1.2 * drop : 0, -x * .0007, bad ? (i - 16.5) * .35 * drop : 0);
    g.scale.setScalar(Math.max(.001, (1 - f2) * (isAsk ? 1 + .42 * foc : 1 - .1 * foc))); const c = g.userData.face.material.color; if (bad) { c.set("#ffffff"); const u = g.userData; if (!u.hot) { u.hot = g.children[0].material = M.card.clone(); u.base = u.hot.color.clone(); u.veil = new THREE.Mesh(g.children[1].geometry, new THREE.MeshBasicMaterial({ color: "#FF5FA8", transparent: true, depthWrite: false, toneMapped: false })); u.veil.position.z = g.children[1].position.z + .8; g.add(u.veil); }
      u.hot.color.copy(u.base).lerp(new THREE.Color("#FF5FA8"), lift); u.hot.emissive.set("#FF4F9E"); u.hot.emissiveIntensity = .9 * lift; u.veil.material.opacity = .34 * lift; g.scale.multiplyScalar(1 + .05 * lift); } else c.setScalar(isAsk ? 1 : 1 - .45 * foc); });
  keys.forEach((g, i) => { const a = T.t_listen - .16 + i * .065, q = pr(t, a, .32); g.visible = q > 0 && !loop; if (!g.visible) return; const e = oBack(q, 2.2), wv = Math.sin(Math.PI * pr(t, T.t_listen + .75 + i * .06, .35)); g.position.set((i - 2.5) * 144, wy(640) + 300 * (1 - oCub(q)) * -1 + 26 * wv + 5 * Math.sin(t * 2.2 + i), 300 * (1 - oCub(q)) + 30); g.rotation.set(-.12 + .06 * Math.sin(t * 1.7 + i) - 1.4 * (1 - oCub(q)), .14 * Math.sin(t * 1.3 + i * .8), .03 * Math.sin(t + i)); g.scale.setScalar(Math.max(.001, e * .98)); });
  R.render(scene, cam);
}
async function build() {
  await Promise.all(["700 20px Inter", "500 16px Inter", "700 32px Mono"].map((f) => document.fonts.load(f)));
  FR.push(...(await Promise.all(Array.from({ length: 23 }, (_, i) => loadImg(`assets/img/fr${String(i).padStart(2, "0")}.jpg`)))));
  FP.push(...(await Promise.all(Array.from({ length: 225 }, (_, i) => loadImg(`assets/reel/p${String(i).padStart(3, "0")}.jpg`)))));
  { blurBg = document.createElement("canvas"); blurBg.width = 200; blurBg.height = 433; const c = blurBg.getContext("2d"); c.filter = "blur(16px)"; c.drawImage(FR[9], -30, -40, 260, 513); }
  buildObjects(); [...scene.children].forEach((o) => { o.userData.v = o.visible; o.visible = true; }); R.compile(scene, cam); R.render(scene, cam); [...scene.children].forEach((o) => (o.visible = o.userData.v));
  window.__render3d = (t) => { lastT = -1; render(t); };
  window.addEventListener("hf-seek", (e) => render(e.detail.time));
  const tl = window.__timelines && window.__timelines.main; if (tl) tl.eventCallback("onUpdate", () => render(tl.time()));
  lastT = -1; render(window.__hfThreeTime || (tl ? tl.time() : 0));
}
window.__hf = window.__hf || {}; window.__hf.buildReady = window.__hf.buildReady || {};
window.__hf.buildReady["three3d"] = build();
