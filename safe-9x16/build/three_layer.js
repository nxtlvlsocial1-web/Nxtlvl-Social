// SAFE reel: the 3D layer (three.js, local vendor copy). The hero is a glossy phone whose screen is a canvas redrawn
// every frame: a reel with the Instagram-style overlay (username, caption, audio line, like / comment / share column),
// a subtitle that gets covered, the danger zones (bottom third, right side, top) and the safe zone. A butter 3D frame
// lands on the safe zone, a glass template sheet lays over the edit, and the SAFE keycaps close the reel.
// Deterministic: every frame is drawn from the reel time only (hf-seek / the GSAP timeline), never from a clock.
// Screen space: 1 world unit = 1 px on the 1080x1920 frame at z = 0; wx/wy map frame pixels to world space.
import * as THREE from "three";
import { RoundedBoxGeometry } from "three/addons/RoundedBoxGeometry.js";
import { RoomEnvironment } from "three/addons/RoomEnvironment.js";
import { SVGLoader } from "three/addons/SVGLoader.js";

const T = window.__T, G = window.__G;
const W = 1080, H = 1920, D = 2600;
const FRAME_DIM = new THREE.Color("#3A2A2C");
const RASP = "#D7265E", BUTTER = "#F6E7A1", EGG = "#1C0A1F", CREAM = "#FFF7E6", INK = "#14070F";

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

function makeRenderer(canvas, w, h) {
  const r = new THREE.WebGLRenderer({ canvas, alpha: true, antialias: true, preserveDrawingBuffer: true, powerPreference: "high-performance" });
  r.setPixelRatio(1); r.setSize(w, h, false);
  r.outputColorSpace = THREE.SRGBColorSpace;
  r.toneMapping = THREE.NeutralToneMapping; r.toneMappingExposure = 1.0;
  r.setClearColor(0x000000, 0);
  return r;
}
function lightUp(scene, renderer) {
  const pm = new THREE.PMREMGenerator(renderer);
  scene.environment = pm.fromScene(new RoomEnvironment(), 0.04).texture;
  scene.environmentIntensity = 0.9;
  const key = new THREE.DirectionalLight(0xffffff, 2.2); key.position.set(-700, 1200, 1500); scene.add(key);
  const rim = new THREE.DirectionalLight(0xff5a8c, 2.0); rim.position.set(900, -300, 200); scene.add(rim);
  const warm = new THREE.DirectionalLight(0xffe9a8, 1.1); warm.position.set(-900, -600, 400); scene.add(warm);
  scene.add(new THREE.HemisphereLight(0xffffff, 0x2a0f24, 0.6));
}
const cam = new THREE.PerspectiveCamera(2 * Math.atan(H / 2 / D) * 180 / Math.PI, W / H, 10, 9000); cam.position.set(0, 0, D);
const gloss = (c, o = {}) => new THREE.MeshPhysicalMaterial({ color: new THREE.Color(c), roughness: 0.3, metalness: 0, clearcoat: 1, clearcoatRoughness: 0.08, ...o });
const M = {
  body: gloss("#17101A", { roughness: 0.22, metalness: 0.35, clearcoat: 1 }),
  rimM: gloss(RASP, { roughness: 0.3, metalness: 0.2 }),
  frame: gloss(BUTTER, { roughness: 0.22, emissive: new THREE.Color(BUTTER), emissiveIntensity: 0.35 }),
  key: gloss(CREAM, { roughness: 0.36, clearcoat: 0.8 }),
  rasp: gloss(RASP, { roughness: 0.28 }),
};

const geoCache = {};
function glyphGeo(font, ch, capPx, depth, bevel) {
  const key = [font, ch, capPx, depth, bevel].join("|");
  if (geoCache[key]) return geoCache[key];
  const F = G[font], g = F.glyphs[ch], em = capPx / F.cap;
  const sp = new THREE.ShapePath();
  for (const c of g.cmds) {
    if (c[0] === "M") sp.moveTo(c[1] * em, -c[2] * em);
    else if (c[0] === "L") sp.lineTo(c[1] * em, -c[2] * em);
    else if (c[0] === "Q") sp.quadraticCurveTo(c[1] * em, -c[2] * em, c[3] * em, -c[4] * em);
    else if (c[0] === "C") sp.bezierCurveTo(c[1] * em, -c[2] * em, c[3] * em, -c[4] * em, c[5] * em, -c[6] * em);
  }
  sp.userData = { style: { fillRule: "nonzero" } };
  const geo = new THREE.ExtrudeGeometry(SVGLoader.createShapes(sp), {
    depth, bevelEnabled: bevel > 0, bevelThickness: bevel, bevelSize: bevel * 0.6, bevelSegments: 4, curveSegments: 10 });
  geo.center(); geo.computeVertexNormals();
  return (geoCache[key] = geo);
}
const rbox = (w, h, d, r) => new RoundedBoxGeometry(w, h, d, 6, r);
function canvasTex(w, h) {
  const cv = document.createElement("canvas"); cv.width = w; cv.height = h;
  const tex = new THREE.CanvasTexture(cv); tex.colorSpace = THREE.SRGBColorSpace; tex.anisotropy = 8;
  return { cv, ctx: cv.getContext("2d"), tex };
}
function rr(ctx, x, y, w, h, r) { ctx.beginPath(); ctx.roundRect(x, y, w, h, r); }
const shadowTex = (() => {
  const { ctx, tex } = canvasTex(256, 256);
  const g = ctx.createRadialGradient(128, 128, 0, 128, 128, 128);
  g.addColorStop(0, "rgba(0,0,0,.6)"); g.addColorStop(0.55, "rgba(0,0,0,.2)"); g.addColorStop(1, "rgba(0,0,0,0)");
  ctx.fillStyle = g; ctx.fillRect(0, 0, 256, 256); return tex;
})();

const canvas = document.getElementById("gl3d");
const R = makeRenderer(canvas, W, H);
const scene = new THREE.Scene(); lightUp(scene, R);

// ---------------------------------------------------------------- the phone
const SW = T.SW, SH = T.SH, S = 2;          // screen size in px; canvas drawn at 2x
const BW = SW + 30, BH = SH + 34, BD = 40;
const phone = new THREE.Group(); scene.add(phone);
const pg = new THREE.Group(); phone.add(pg);
pg.add(new THREE.Mesh(rbox(BW, BH, BD, 62), M.body));
const rimRing = new THREE.Mesh(rbox(BW + 6, BH + 6, BD - 14, 64), M.rimM); pg.add(rimRing);
[[-1, 200], [-1, 290], [1, 250]].forEach(([s, y]) => {   // side buttons
  const b = new THREE.Mesh(rbox(8, y === 250 ? 120 : 70, 18, 4), M.rimM); b.position.set(s * (BW / 2 + 4), BH / 2 - y, 0); pg.add(b);
});
const scr = canvasTex(SW * S, SH * S);
const screen = new THREE.Mesh(new THREE.PlaneGeometry(SW, SH), new THREE.MeshBasicMaterial({ map: scr.tex, transparent: true, toneMapped: false }));
screen.position.z = BD / 2 + 0.6; pg.add(screen);
const glare = (() => {      // a soft diagonal reflection over the glass
  const { ctx, tex } = canvasTex(256, 512);
  const g = ctx.createLinearGradient(0, 0, 256, 512);
  g.addColorStop(0, "rgba(255,255,255,0)"); g.addColorStop(0.42, "rgba(255,255,255,0)"); g.addColorStop(0.5, "rgba(255,255,255,.10)");
  g.addColorStop(0.6, "rgba(255,255,255,0)"); g.addColorStop(1, "rgba(255,255,255,0)");
  ctx.fillStyle = g; ctx.fillRect(0, 0, 256, 512);
  const m = new THREE.Mesh(new THREE.PlaneGeometry(SW, SH), new THREE.MeshBasicMaterial({ map: tex, transparent: true, depthWrite: false, toneMapped: false }));
  m.position.z = BD / 2 + 1.4; return m;
})();
pg.add(glare);
const phShadow = new THREE.Mesh(new THREE.PlaneGeometry(760, 260), new THREE.MeshBasicMaterial({ map: shadowTex, transparent: true, depthWrite: false, toneMapped: false }));
phShadow.renderOrder = -2; scene.add(phShadow);

// screen layout (px inside the screen): mirrors generate.py
const L = T.L;   // {safe:[x,y,w,h], third:y, right:x, top:y, user:[x,y], cap:[x,y], aud:[x,y], icons:[[x,y],...]}

// the 3D safe-zone frame: a butter ring that lands on the safe zone
const [sx, sy, sw, sh] = L.safe;
const frameShape = new THREE.Shape(); frameShape.moveTo(-sw / 2 - 12, -sh / 2 - 12);
const fr = (s, x, y, w, h, r) => { s.moveTo(x + r, y); s.lineTo(x + w - r, y); s.quadraticCurveTo(x + w, y, x + w, y + r); s.lineTo(x + w, y + h - r);
  s.quadraticCurveTo(x + w, y + h, x + w - r, y + h); s.lineTo(x + r, y + h); s.quadraticCurveTo(x, y + h, x, y + h - r); s.lineTo(x, y + r); s.quadraticCurveTo(x, y, x + r, y); };
const outer = new THREE.Shape(); fr(outer, -sw / 2 - 11, -sh / 2 - 11, sw + 22, sh + 22, 26);
const hole = new THREE.Path(); fr(hole, -sw / 2 + 1, -sh / 2 + 1, sw - 2, sh - 2, 16); outer.holes.push(hole);
const sFrame = new THREE.Mesh(new THREE.ExtrudeGeometry(outer, { depth: 10, bevelEnabled: true, bevelThickness: 3, bevelSize: 2, bevelSegments: 3, curveSegments: 8 }), M.frame);
sFrame.geometry.translate(0, 0, -5);
const sFrameRoot = new THREE.Group(); sFrameRoot.add(sFrame); pg.add(sFrameRoot);
const SFX = sx + sw / 2 - SW / 2, SFY = SH / 2 - (sy + sh / 2);

// the 3D check (safe) and cross (hidden) of the hook
const bar = (w, h, mat) => new THREE.Mesh(rbox(w, h, 24, w / 2 - 1), mat);
const check = new THREE.Group(); pg.add(check);
{ const a = bar(28, 66, M.frame); a.position.set(-26, -6, 0); a.rotation.z = 0.72; const b = bar(28, 110, M.frame); b.position.set(14, 9, 0); b.rotation.z = -0.70; check.add(a, b); }
const cross = new THREE.Group(); pg.add(cross);
{ const a = bar(30, 124, M.rasp); a.rotation.z = 0.785; const b = bar(30, 124, M.rasp); b.rotation.z = -0.785; cross.add(a, b); }

// the glass template sheet
const tpl = canvasTex(SW * S, SH * S);
function drawTemplate() {
  const c = tpl.ctx; c.save(); c.scale(S, S); c.clearRect(0, 0, SW, SH);
  rr(c, 0, 0, SW, SH, 44); c.clip();
  c.fillStyle = "rgba(255,247,230,.07)"; c.fillRect(0, 0, SW, SH);
  const hatch = (x, y, w, h) => {
    c.save(); c.beginPath(); c.rect(x, y, w, h); c.clip();
    c.fillStyle = "rgba(215,38,94,.30)"; c.fillRect(x, y, w, h);
    c.strokeStyle = "rgba(215,38,94,.75)"; c.lineWidth = 3;
    for (let k = -SH; k < SW + SH; k += 16) { c.beginPath(); c.moveTo(k, y + h); c.lineTo(k + h, y); c.stroke(); }
    c.restore();
  };
  hatch(0, 0, SW, L.top); hatch(L.right, L.top, SW - L.right, L.third - L.top); hatch(0, L.third, SW, SH - L.third);
  c.strokeStyle = BUTTER; c.lineWidth = 5; c.setLineDash([16, 10]); rr(c, sx, sy, sw, sh, 18); c.stroke(); c.setLineDash([]);
  c.fillStyle = BUTTER; c.font = "700 17px Mono"; c.textBaseline = "top"; c.fillText("SAFE ZONE", sx + 14, sy + 14);
  c.fillStyle = "rgba(255,247,230,.9)"; c.fillText("TEMPLATE 1080x1920", 18, SH - 34);
  c.strokeStyle = "rgba(255,247,230,.9)"; c.lineWidth = 3; rr(c, 1.5, 1.5, SW - 3, SH - 3, 44); c.stroke();
  c.restore(); tpl.tex.needsUpdate = true;
}
const sheet = new THREE.Group(); pg.add(sheet);
const sheetFace = new THREE.Mesh(new THREE.PlaneGeometry(SW, SH), new THREE.MeshBasicMaterial({ map: tpl.tex, transparent: true, depthWrite: false, toneMapped: false }));
sheet.add(sheetFace);

// ---------------------------------------------------------------- end card: SAFE keycaps
const KX = 172;
const keys = [..."SAFE"].map((ch, i) => {
  const root = new THREE.Group(); root.position.set(wx(540 + (i - 1.5) * KX), wy(846), 0); scene.add(root);
  const g = new THREE.Group(); root.add(g);
  g.add(new THREE.Mesh(rbox(150, 150, 64, 28), M.key));
  const l = new THREE.Mesh(glyphGeo("mono", ch, 74, 12, 2.5), M.rasp); l.position.z = 38; g.add(l);
  return { root, g };
});

// ---------------------------------------------------------------- the screen, drawn from the reel time
function icon(c, kind, x, y, s, col) {
  c.save(); c.translate(x, y); c.scale(s, s); c.strokeStyle = col; c.fillStyle = col; c.lineWidth = 2.6; c.lineJoin = "round"; c.lineCap = "round";
  if (kind === "heart") {
    c.beginPath(); c.moveTo(0, 9); c.bezierCurveTo(-16, -1, -14, -15, -6, -14); c.bezierCurveTo(-2, -14, 0, -10, 0, -8);
    c.bezierCurveTo(0, -10, 2, -14, 6, -14); c.bezierCurveTo(14, -15, 16, -1, 0, 9); c.stroke();
  } else if (kind === "bubble") {
    c.beginPath(); c.arc(0, -2, 12, 0.9, Math.PI * 2 + 0.55); c.lineTo(12, 11); c.closePath(); c.stroke();
  } else if (kind === "plane") {
    c.beginPath(); c.moveTo(-13, -10); c.lineTo(13, -10); c.lineTo(-2, 13); c.lineTo(-3, -1); c.closePath(); c.moveTo(-3, -1); c.lineTo(13, -10); c.stroke();
  } else if (kind === "dots") {
    [-8, 0, 8].forEach((d) => { c.beginPath(); c.arc(d, 0, 2.4, 0, 7); c.fill(); });
  } else if (kind === "cam") {
    rr(c, -13, -9, 26, 19, 5); c.stroke(); c.beginPath(); c.arc(0, 0.5, 5, 0, 7); c.stroke();
  }
  c.restore();
}
function subtitle(c, cx, y, a, scale = 1, glow = 0, fl = 0) {
  if (a <= 0) return;
  c.save(); c.globalAlpha = a; c.translate(cx, y); c.scale(scale, scale);
  c.font = "800 44px Inter"; c.textAlign = "center"; c.textBaseline = "middle"; c.lineJoin = "round";
  if (glow) { c.shadowColor = fl > 0.5 ? `rgba(255,255,255,${Math.min(1, glow)})` : `rgba(246,231,161,${0.9 * Math.min(1.2, glow)})`; c.shadowBlur = fl > 0.5 ? 34 : 26; }
  // glow pass first, then a crisp ink outline and the fill on top, so the halo never muddies the outline
  [["THE BEST", -24], ["PART", 24]].forEach(([s, dy]) => { c.lineWidth = 13; c.strokeStyle = INK; c.strokeText(s, 0, dy); });
  c.shadowColor = "rgba(0,0,0,0)"; c.shadowBlur = 0;
  [["THE BEST", -24], ["PART", 24]].forEach(([s, dy]) => { c.lineWidth = 13; c.strokeStyle = INK; c.strokeText(s, 0, dy); c.fillStyle = fl > 0.5 ? "#FFFFFF" : BUTTER; c.fillText(s, 0, dy); });
  c.restore();
}
function ringAt(c, x, y, w, h, k, col = BUTTER) {
  if (k <= 0) return;
  c.save(); c.globalAlpha = k; c.strokeStyle = col; c.lineWidth = 3.5; rr(c, x, y, w, h, 12); c.stroke(); c.restore();
}
function zone(c, x, y, w, h, a, label, vertical = false) {
  if (a <= 0) return;
  c.save(); c.beginPath(); c.rect(x, y, w, h); c.clip();
  c.fillStyle = `rgba(215,38,94,${0.42 * a})`; c.fillRect(x, y, w, h);
  c.strokeStyle = `rgba(255,120,160,${0.55 * a})`; c.lineWidth = 3;
  for (let k = -SH; k < SW + SH; k += 18) { c.beginPath(); c.moveTo(k, y + h); c.lineTo(k + h, y); c.stroke(); }
  c.restore();
  if (label) {
    c.save(); c.globalAlpha = a; c.fillStyle = CREAM; c.font = "700 15px Mono"; c.textBaseline = "middle";
    const tw = c.measureText(label).width + 18;
    if (vertical) { c.translate(x + w / 2, y + h / 2 - 60); c.rotate(-Math.PI / 2); c.fillStyle = RASP; rr(c, -tw / 2, -13, tw, 26, 6); c.fill(); c.fillStyle = CREAM; c.textAlign = "center"; c.fillText(label, 0, 1); }
    else { c.fillStyle = RASP; rr(c, x + 12, y + 10, tw, 26, 6); c.fill(); c.fillStyle = CREAM; c.fillText(label, x + 21, y + 24); }
    c.restore();
  }
}
// the creator in the reel: an original cartoon avatar who talks with the voice, reacts to the hits and waves hello
const speaking = (t) => (T.WORDS || []).some(([a, b]) => t >= a - 0.02 && t <= b + 0.02);
function avatar(c, t, loop) {
  // full-body chibi (head about a third of her height): long dark hair, round clear glasses, big lashed eyes,
  // freckles and blush, taupe tee, wide black jeans, necklace, small shoulder bag, white sneakers
  const sway = 3 * Math.sin(t * 1.6), bob = 2.5 * Math.sin(t * 3.2);
  const cx = 200 + sway, HY = 200 + bob, ys = HY + 112, yw = ys + 138, yb = yw + 262;
  const surp = loop ? 0 : Math.max(win(t, T.t_hidden, T.t_hidden + 1.1, 0.06, 0.25), win(t, T.t_covers - 0.05, T.t_covers + 1.0, 0.06, 0.25));
  const happy = loop ? 0 : Math.max(win(t, T.t_sz, T.t_sz + 0.9, 0.08, 0.2), win(t, T.t_safe, T.t_safe + 1.0, 0.08, 0.2), win(t, T.t_middle, T.t_middle + 0.8, 0.08, 0.2), win(t, T.t_safeK, T.t_safeK + 1.2, 0.08, 0.2));
  const talk = speaking(t) && surp < 0.5 ? 0.45 + 0.55 * Math.abs(Math.sin(t * 19)) * Math.abs(Math.sin(t * 7.3 + 1)) : 0;
  const blink = ((t % 3.1) > 2.98) ? 0.1 : 1;
  const wv = loop ? 0 : Math.max(win(t, 0, 1.15, 0.12, 0.25), win(t, T.S9 - 0.4, T.S9 + 0.2, 0.12, 0.2));
  const SKIN = "#F2C7A5", SKIN_D = "#DDA383", HAIR = "#3A2418", HAIR_L = "#5E3D2A", TEE = "#8F8175", TEE_D = "#776A5F",
    JEAN = "#2B2729", JEAN_D = "#171415", EYE = "#2A1810";
  c.save(); c.lineCap = "round"; c.lineJoin = "round";
  const E = (x, y, rx, ry, col) => { c.fillStyle = col; c.beginPath(); c.ellipse(x, y, rx, ry, 0, 0, Math.PI * 2); c.fill(); };
  // long hair behind her
  c.fillStyle = HAIR;
  c.beginPath(); c.moveTo(cx - 96, HY - 10);
  c.bezierCurveTo(cx - 104, HY - 100, cx + 104, HY - 100, cx + 96, HY - 10);
  c.bezierCurveTo(cx + 112, HY + 120, cx + 124, HY + 250, cx + 116, HY + 330);
  c.quadraticCurveTo(cx + 60, HY + 344, cx, HY + 336); c.quadraticCurveTo(cx - 60, HY + 344, cx - 116, HY + 330);
  c.bezierCurveTo(cx - 124, HY + 250, cx - 112, HY + 120, cx - 96, HY - 10); c.fill();
  c.strokeStyle = HAIR_L; c.lineWidth = 2;
  [-104, -92, 92, 104].forEach((dx) => { c.beginPath(); c.moveTo(cx + dx * 0.95, HY + 60); c.quadraticCurveTo(cx + dx * 1.08, HY + 200, cx + dx * 1.04, HY + 320); c.stroke(); });
  // arms (hands tucked behind her), the waving arm is drawn later
  c.strokeStyle = SKIN; c.lineWidth = 21;
  c.beginPath(); c.moveTo(cx + 92, ys + 58); c.quadraticCurveTo(cx + 96, ys + 110, cx + 80, ys + 150); c.stroke();
  if (wv < 0.01) { c.beginPath(); c.moveTo(cx - 92, ys + 58); c.quadraticCurveTo(cx - 96, ys + 110, cx - 80, ys + 150); c.stroke(); }
  // wide black jeans and sneakers
  c.fillStyle = JEAN;
  c.beginPath(); c.moveTo(cx - 66, yw); c.lineTo(cx + 66, yw); c.lineTo(cx + 88, yb); c.lineTo(cx + 8, yb); c.lineTo(cx + 2, yw + 96);
  c.lineTo(cx - 2, yw + 96); c.lineTo(cx - 8, yb); c.lineTo(cx - 88, yb); c.closePath(); c.fill();
  c.strokeStyle = JEAN_D; c.lineWidth = 2.5;
  c.beginPath(); c.moveTo(cx - 64, yw + 14); c.lineTo(cx + 64, yw + 14); c.moveTo(cx, yw + 14); c.lineTo(cx, yw + 90);
  c.moveTo(cx - 40, yw + 70); c.quadraticCurveTo(cx - 52, yw + 170, cx - 50, yb - 10); c.moveTo(cx + 40, yw + 70); c.quadraticCurveTo(cx + 52, yw + 170, cx + 50, yb - 10);
  c.moveTo(cx - 56, yw + 18); c.quadraticCurveTo(cx - 44, yw + 40, cx - 26, yw + 22); c.moveTo(cx + 56, yw + 18); c.quadraticCurveTo(cx + 44, yw + 40, cx + 26, yw + 22); c.stroke();
  [-1, 1].forEach((sd) => { E(cx + sd * 50, yb + 6, 38, 15, "#FBF6EE"); c.fillStyle = "#D9D0C4"; c.fillRect(cx + sd * 50 - 36, yb + 9, 72, 5); });
  // tee
  const tg = c.createLinearGradient(0, ys, 0, yw + 14); tg.addColorStop(0, TEE); tg.addColorStop(1, TEE_D);
  c.fillStyle = tg;
  c.beginPath(); c.moveTo(cx - 30, ys - 6); c.quadraticCurveTo(cx, ys + 14, cx + 30, ys - 6);
  c.lineTo(cx + 74, ys); c.quadraticCurveTo(cx + 96, ys + 6, cx + 110, ys + 60); c.lineTo(cx + 82, ys + 72);
  c.lineTo(cx + 78, yw + 12); c.quadraticCurveTo(cx, yw + 20, cx - 78, yw + 12); c.lineTo(cx - 82, ys + 72);
  c.lineTo(cx - 110, ys + 60); c.quadraticCurveTo(cx - 96, ys + 6, cx - 74, ys); c.closePath(); c.fill();
  c.strokeStyle = TEE_D; c.lineWidth = 2; c.beginPath(); c.moveTo(cx - 80, ys + 66); c.lineTo(cx - 76, ys + 20); c.moveTo(cx + 80, ys + 66); c.lineTo(cx + 76, ys + 20); c.stroke();
  // neck and necklace
  c.fillStyle = SKIN_D; c.fillRect(cx - 17, HY + 76, 34, 40); E(cx, ys - 4, 30, 9, SKIN);
  c.strokeStyle = "#E0B866"; c.lineWidth = 1.6; c.beginPath(); c.moveTo(cx - 26, ys - 4); c.quadraticCurveTo(cx, ys + 40, cx + 26, ys - 4); c.stroke();
  E(cx, ys + 20, 4, 5, "#E0B866");
  // shoulder bag on her left
  c.strokeStyle = JEAN_D; c.lineWidth = 4; c.beginPath(); c.moveTo(cx + 60, ys - 2); c.quadraticCurveTo(cx + 84, ys + 70, cx + 96, ys + 128); c.stroke();
  c.save(); c.translate(cx + 100, ys + 158); c.rotate(-0.12); c.fillStyle = "#1E1A1C"; rr(c, -18, -34, 36, 68, 16); c.fill();
  c.strokeStyle = "#3A3436"; c.lineWidth = 2; c.beginPath(); c.moveTo(-12, -14); c.lineTo(12, -14); c.stroke(); c.restore();
  // waving arm (her right): hello at the start and on the CTA
  if (wv >= 0.01) {
    const ang = -0.2 + 0.3 * Math.sin(t * 13);
    c.save(); c.translate(cx - 94, ys + 34); c.rotate(-ang);
    c.strokeStyle = SKIN; c.lineWidth = 21; c.beginPath(); c.moveTo(0, 0); c.lineTo(-22, -70 * wv); c.stroke();
    E(-24, -88 * wv, 15, 16, SKIN);
    [-10, -3, 4, 11].forEach((fx, k) => E(-24 + fx, -104 * wv + (k === 0 || k === 3 ? 4 : 0), 4, 8, SKIN));
    c.restore();
    c.fillStyle = TEE; c.beginPath(); c.moveTo(cx - 74, ys); c.quadraticCurveTo(cx - 100, ys + 2, cx - 112, ys + 30); c.lineTo(cx - 86, ys + 50); c.closePath(); c.fill();
  }
  // ears, earring, head
  [-1, 1].forEach((sd) => { E(cx + sd * 86, HY + 20, 13, 17, SKIN); E(cx + sd * 87, HY + 21, 6, 9, SKIN_D); });
  c.strokeStyle = "#D7D2D6"; c.lineWidth = 2.2; c.beginPath(); c.arc(cx - 88, HY + 40, 6, 0, 7); c.stroke();
  E(cx, HY + 4, 88, 88, SKIN);
  // hair in front: a side part, the fringe swept across, a long strand falling over her left shoulder
  c.fillStyle = HAIR;
  c.beginPath(); c.moveTo(cx - 90, HY + 14);
  c.bezierCurveTo(cx - 100, HY - 80, cx - 40, HY - 104, cx + 14, HY - 100);
  c.bezierCurveTo(cx + 74, HY - 98, cx + 104, HY - 58, cx + 92, HY + 20);
  c.quadraticCurveTo(cx + 76, HY - 36, cx + 34, HY - 52);
  c.quadraticCurveTo(cx - 30, HY - 62, cx - 78, HY - 8);
  c.quadraticCurveTo(cx - 86, HY - 4, cx - 90, HY + 14); c.fill();
  c.beginPath(); c.moveTo(cx + 66, HY - 52); c.bezierCurveTo(cx + 96, HY - 10, cx + 94, HY + 90, cx + 104, HY + 200);
  c.lineTo(cx + 120, HY + 300); c.lineTo(cx + 92, HY + 296); c.bezierCurveTo(cx + 84, HY + 200, cx + 84, HY + 80, cx + 60, HY - 30); c.closePath(); c.fill();
  c.strokeStyle = HAIR_L; c.lineWidth = 2.2;
  [[-60, -54, 0, -92], [-20, -64, 40, -90], [30, -62, 70, -70], [80, 0, 100, 180]].forEach(([a, b, d, e]) => { c.beginPath(); c.moveTo(cx + a, HY + b); c.quadraticCurveTo(cx + (a + d) / 2, HY + Math.min(b, e) - 12, cx + d, HY + e); c.stroke(); });
  // brows
  const by = HY - 40 - 8 * surp;
  c.strokeStyle = "#3A2418"; c.lineWidth = 3.5;
  [-1, 1].forEach((sd) => { c.beginPath(); c.moveTo(cx + sd * 22, by + 4 - 2 * happy); c.quadraticCurveTo(cx + sd * 40, by - 4, cx + sd * 58, by + 2); c.stroke(); });
  // eyes: big dark irises with lashes
  [-1, 1].forEach((sd) => {
    const ex = cx + sd * 40, ey = HY + 14;
    if (happy > 0.5 && surp < 0.5) {
      c.strokeStyle = EYE; c.lineWidth = 4.5; c.beginPath(); c.arc(ex, ey + 8, 16, Math.PI * 1.12, Math.PI * 1.88); c.stroke();
      c.lineWidth = 2.5; [0, 1, 2].forEach((k) => { const a = Math.PI * (1.12 + 0.12 * k) * (sd < 0 ? 1 : 1); const px = ex + sd * (-16 + k * 4) * (sd < 0 ? 1 : -1); c.beginPath(); c.moveTo(ex - sd * 0 + Math.cos(Math.PI * (sd < 0 ? 1.15 + 0.08 * k : 1.85 - 0.08 * k)) * 16, ey + 8 + Math.sin(Math.PI * 1.15) * 16 - k * 2); c.lineTo(ex + sd * (17 + k * 2), ey - 4 - k * 4); c.stroke(); });
      return;
    }
    const k = 1 + 0.12 * surp, ry = 24 * k * blink;
    E(ex, ey, 22 * k, ry, "#FFFFFF");
    if (blink > 0.5) {
      E(ex + sd * 1, ey + 1, 19 * k - 3 * surp, 21 * k - 3 * surp, EYE);
      E(ex + sd * 1, ey + 3, 9, 10, "#120A06");
      E(ex + 7, ey - 8, 6, 6, "#FFFFFF"); E(ex - 6, ey + 9, 3, 3, "#FFFFFF");
    }
    c.strokeStyle = EYE; c.lineWidth = 4.5; c.beginPath(); c.ellipse(ex, ey, 22 * k + 1, ry + 1, 0, Math.PI * 1.05, Math.PI * 1.95); c.stroke();
    c.lineWidth = 2.2; [0, 1, 2].forEach((q) => { const a = sd > 0 ? -0.35 + q * 0.28 : Math.PI + 0.35 - q * 0.28;
      const x0 = ex + Math.cos(a) * (22 * k), y0 = ey - Math.abs(Math.sin(a)) * ry * 0.6 - 2;
      c.beginPath(); c.moveTo(x0, y0); c.lineTo(x0 + sd * 7, y0 - 6 + q * 2); c.stroke(); });
  });
  // blush and freckles
  [-1, 1].forEach((sd) => { E(cx + sd * 50, HY + 50, 21, 11, "rgba(232,96,116,.33)");
    c.fillStyle = "rgba(170,90,70,.55)"; [[-8, -2], [0, 3], [8, -1], [-3, 7]].forEach(([fx, fy]) => { c.beginPath(); c.arc(cx + sd * 50 + fx, HY + 48 + fy, 1.3, 0, 7); c.fill(); }); });
  // nose and mouth
  c.strokeStyle = SKIN_D; c.lineWidth = 2; c.beginPath(); c.moveTo(cx - 3, HY + 46); c.quadraticCurveTo(cx, HY + 49, cx + 3, HY + 46); c.stroke();
  const my = HY + 62;
  if (surp > 0.5) E(cx, my + 2, 7, 9, "#6A2030");
  else if (talk > 0) { const h = 2.5 + 7 * talk; E(cx, my, 9 + 2 * happy, h, "#6A2030"); E(cx, my + h * 0.45, 5, h * 0.4, "#E07A8E"); }
  else { c.strokeStyle = "#8A3A3A"; c.lineWidth = 2.6; c.beginPath(); c.moveTo(cx - 9 - 3 * happy, my - 2); c.quadraticCurveTo(cx, my + 7 + 4 * happy, cx + 9 + 3 * happy, my - 2); c.stroke(); }
  // round clear glasses
  c.strokeStyle = "rgba(220,212,214,.95)"; c.lineWidth = 3.5; c.fillStyle = "rgba(255,255,255,.07)";
  [-1, 1].forEach((sd) => { c.beginPath(); c.ellipse(cx + sd * 42, HY + 14, 39, 35, 0, 0, Math.PI * 2); c.fill(); c.stroke(); });
  c.beginPath(); c.moveTo(cx - 4, HY + 8); c.quadraticCurveTo(cx, HY + 2, cx + 4, HY + 8); c.stroke();
  c.beginPath(); c.moveTo(cx - 80, HY + 6); c.lineTo(cx - 88, HY + 4); c.moveTo(cx + 80, HY + 6); c.lineTo(cx + 88, HY + 4); c.stroke();
  c.strokeStyle = "rgba(255,255,255,.55)"; c.lineWidth = 2.5;
  [-1, 1].forEach((sd) => { c.beginPath(); c.arc(cx + sd * 42, HY + 14, 30, Math.PI * 1.2, Math.PI * 1.45); c.stroke(); });
  c.restore();
}
function drawScreen(t, loop) {
  const c = scr.ctx; c.save(); c.scale(S, S); c.clearRect(0, 0, SW, SH);
  rr(c, 0, 0, SW, SH, 44); c.clip();
  // the video: a creator in front of a warm backdrop
  const bg = c.createLinearGradient(0, 0, SW * 0.3, SH);
  bg.addColorStop(0, "#5A2350"); bg.addColorStop(0.55, "#3A1236"); bg.addColorStop(1, "#1A0818");
  c.fillStyle = bg; c.fillRect(0, 0, SW, SH);
  const glowG = c.createRadialGradient(250, 300, 10, 250, 300, 300); glowG.addColorStop(0, "rgba(246,231,161,.55)"); glowG.addColorStop(1, "rgba(246,231,161,0)");
  c.fillStyle = glowG; c.fillRect(0, 0, SW, SH);
  avatar(c, t, loop);
  // the subtitle
  const sub = T.SUB;   // times
  let sA = 0, sX = 200, sY = L.subY, sS = 1, sG = 0, sF = 0;
  // "outside it": the text that leaves the zone gets the focus: it blinks, a spotlight dims the rest, a ring follows it
  const hl = loop ? 0 : win(t, T.t_outside - 0.05, T.S2 - 0.15, 0.12, 0.2);
  const land = T.t_outside + 0.3;
  if (t < T.S2) {   // hook: inside the safe zone, glowing; "outside it": it slides out into the bottom
    sA = 1 - oCub(pr(t, T.S2 - 0.1, 0.2));
    const o = oBack(pr(t, T.t_outside - 0.05, 0.42), 1.3);
    sX = lerp(sx + sw / 2, 200, o); sY = lerp(sy + sh / 2, L.subY, o); sS = lerp(0.92, 1, o);
    sG = (0.55 + 0.45 * Math.sin(t * 6)) * (1 - o) + bump(t, T.t_sz, 0.8, 4);
    if (hl > 0) {
      const blinking = t >= T.t_outside - 0.05 && t < land + 0.75;
      sF = blinking ? (Math.sin((t - T.t_outside) * Math.PI * 2 * 6) > 0 ? 1 : 0) : 0;
      sG = Math.max(sG, hl * (0.85 + 0.35 * Math.sin(t * 9)) + bump(t, land, 0.5, 4));
      sS *= 1 + 0.1 * bump(t, land, 0.45, 5);
    }
  } else if (t >= T.t_text - 0.08 && t < T.S9) {
    sA = oCub(pr(t, T.t_text - 0.08, 0.15));
    sY = lerp(L.subY - 260, L.subY, oBack(pr(t, T.t_text - 0.08, 0.35), 1.4));
    const m = ioCub(pr(t, T.t_middle - 0.12, 0.45));
    sX = lerp(200, sx + sw / 2, m); sY = lerp(sY, sy + sh / 2, m); sS = lerp(1, 0.92, m);
    sG = m * (1 - pr(t, T.t_middle + 0.4, 0.8)) + bump(t, T.t_middle + 0.33, 0.6, 3);
  }
  if (!(hl > 0 && t < T.S2)) subtitle(c, sX, sY, sA, sS, sG);
  // danger zones and the safe zone (fade once the template carries them)
  const tplOn = oCub(pr(t, T.t_template, 0.35));
  const zFade = loop ? 0 : 1 - tplOn;
  const solid = oCub(pr(t, T.t_safe - 0.05, 0.3));
  const hz = t < T.S2 ? (0.55 + bump(t, T.t_sz, 0.8, 3) + 0.5 * oCub(pr(t, T.t_hidden, 0.2))) * (1 - oCub(pr(t, T.S2 - 0.15, 0.25))) : 0;
  const zb = Math.max(hz, (loop ? 0 : oCub(pr(t, T.t_bottom - 0.05, 0.25))) * zFade * (1 + 0.5 * solid + bump(t, T.t_third, 0.6, 3)));
  const zr = Math.max(hz, (loop ? 0 : oCub(pr(t, T.t_right - 0.05, 0.25))) * zFade * (1 + 0.5 * solid + bump(t, T.t_edge, 0.6, 3)));
  const zt = Math.max(hz, (loop ? 0 : Math.max(solid * 0.0, oCub(pr(t, T.t_top - 0.08, 0.25)))) * zFade * (1 + 0.5 * solid + bump(t, T.t_top, 0.6, 3)));
  zone(c, 0, L.third, SW, SH - L.third, Math.min(1.4, zb), "BOTTOM THIRD");
  zone(c, L.right, L.top, SW - L.right, L.third - L.top, Math.min(1.4, zr), "RIGHT SIDE", true);
  zone(c, 0, 0, SW, L.top, Math.min(1.4, zt), "TOP");
  // the bottom-third line pushes up on "above the bottom third"
  const ln = loop ? 0 : win(t, T.t_above - 0.05, T.S8, 0.2, 0.25) * zFade;
  if (ln > 0) {
    c.save(); c.globalAlpha = ln; c.strokeStyle = BUTTER; c.lineWidth = 4; c.setLineDash([12, 8]);
    c.beginPath(); c.moveTo(10, L.third); c.lineTo(SW - 10, L.third); c.stroke(); c.setLineDash([]);
    const up = 10 * Math.sin(Math.PI * 2 * pr(t, T.t_above, 0.6));
    c.fillStyle = BUTTER; c.beginPath(); c.moveTo(60, L.third - 40 - up); c.lineTo(44, L.third - 16 - up); c.lineTo(76, L.third - 16 - up); c.fill();
    c.restore();
  }
  // the safe zone fill
  const sa = Math.max(t < T.S2 ? 1 - oCub(pr(t, T.S2 - 0.15, 0.25)) : 0, loop ? 0 : solid * (1 - oCub(pr(t, T.t_lay, 0.3))));
  if (sa > 0) {
    c.save(); c.globalAlpha = sa; c.fillStyle = "rgba(246,231,161,.13)"; rr(c, sx, sy, sw, sh, 18); c.fill();
    c.fillStyle = BUTTER; c.font = "700 17px Mono"; c.textBaseline = "top"; c.fillText("SAFE ZONE", sx + 14, sy + 14); c.restore();
  }
  // hook spotlight: dim everything but the escaping text, then draw the text on top of the zones
  if (hl > 0 && t < T.S2) {
    c.save(); c.globalAlpha = 0.55 * hl; c.fillStyle = "#0B030C";
    c.beginPath(); c.rect(0, 0, SW, SH); rr(c, sX - 135, sY - 64, 270, 128, 22); c.fill("evenodd"); c.restore();
    subtitle(c, sX, sY, sA, sS, sG, sF);
  }
  // the Instagram-style overlay: scrim, top bar, right column, username / caption / audio
  const ui = loop ? 0 : oCub(pr(t, T.t_insta - 0.06, 0.16));
  if (ui > 0) {
    c.save(); c.globalAlpha = ui; c.translate(0, (1 - ui) * 24);
    const sc = c.createLinearGradient(0, SH * 0.55, 0, SH); sc.addColorStop(0, "rgba(0,0,0,0)"); sc.addColorStop(0.55, "rgba(0,0,0,.45)"); sc.addColorStop(1, "rgba(0,0,0,.75)");
    c.fillStyle = sc; c.fillRect(0, SH * 0.55, SW, SH * 0.45);
    const flash = bump(t, T.t_covers, 0.6, 4) + bump(t, T.t_hidden, 0.5, 5);
    const wc = `rgba(255,255,255,${Math.min(1, 0.94 + flash)})`;
    c.fillStyle = wc; c.font = "800 25px Inter"; c.textBaseline = "middle"; c.fillText("Reels", 22, 50);
    icon(c, "cam", SW - 34, 50, 1, wc);
    const IC = [["heart", "12.4K"], ["bubble", "318"], ["plane", "92"], ["dots", ""]];
    const icT = [T.t_like, T.t_comm, T.t_share, 99];
    L.icons.forEach(([x, y], k) => {
      const b = bump(t, icT[k], 0.45, 5);
      icon(c, IC[k][0], x, y, 1.18 + b, wc);
      if (IC[k][1]) { c.fillStyle = wc; c.font = "600 13px Inter"; c.textAlign = "center"; c.fillText(IC[k][1], x, y + 27); c.textAlign = "left"; }
      ringAt(c, x - 30, y - 26, 60, 66, win(t, icT[k] - 0.05, icT[k] + 0.75, 0.12, 0.25));
      const tagA = win(t, icT[k] - 0.05, T.S5, 0.15, 0.2);
      if (tagA > 0 && k < 3) {
        const lab = ["LIKE", "COMMENT", "SHARE"][k];
        c.save(); c.globalAlpha = tagA; c.font = "700 15px Mono"; const tw = c.measureText(lab).width + 16;
        c.fillStyle = BUTTER; rr(c, x - 40 - tw, y - 13, tw, 26, 6); c.fill(); c.fillStyle = INK; c.textBaseline = "middle"; c.fillText(lab, x - 32 - tw, y + 1); c.restore();
      }
    });
    // audio thumb
    c.fillStyle = "#F6E7A1"; rr(c, L.icons[0][0] - 14, SH - 58, 28, 28, 7); c.fill();
    const [ux, uy] = L.user, [cx_, cy_] = L.cap, [ax, ay] = L.aud;
    c.fillStyle = "#E9B9C9"; c.beginPath(); c.arc(ux + 16, uy, 16, 0, 7); c.fill();
    c.fillStyle = wc; c.font = "700 19px Inter"; c.fillText("yourname", ux + 42, uy + 1);
    c.strokeStyle = wc; c.lineWidth = 1.6; rr(c, ux + 142, uy - 14, 64, 28, 8); c.stroke(); c.font = "600 14px Inter"; c.fillText("Follow", ux + 152, uy + 1);
    c.font = "500 16px Inter"; c.fillText("This is the tip nobody tells you... more", cx_, cy_);
    c.font = "500 15px Inter"; c.fillText("\u266B yourname \u00B7 Original audio", ax, ay);
    ringAt(c, ux - 8, uy - 22, 222, 44, win(t, T.t_user - 0.05, T.t_capt - 0.06, 0.12, 0.15));
    ringAt(c, cx_ - 8, cy_ - 18, 318, 36, win(t, T.t_capt - 0.05, T.t_audio - 0.06, 0.12, 0.15));
    ringAt(c, ax - 8, ay - 17, 240, 34, win(t, T.t_audio - 0.05, T.S3 + 0.1, 0.12, 0.2));
    c.restore();
  }
  // focus ring on the escaping text (butter, turns raspberry on "hides it") with a shockwave as it lands
  if (hl > 0 && t < T.S2) {
    const hid = oCub(pr(t, T.t_hidden, 0.15));
    const col = hid > 0.5 ? RASP : BUTTER;
    const pulse = 1 + 0.04 * Math.sin(t * 10);
    c.save(); c.translate(sX, sY); c.scale(pulse, pulse);
    c.globalAlpha = hl; c.strokeStyle = col; c.lineWidth = 5; c.setLineDash([18, 10]); c.lineDashOffset = -t * 60;
    rr(c, -130, -60, 260, 120, 20); c.stroke(); c.setLineDash([]);
    const sw_ = pr(t, land, 0.55);
    if (sw_ > 0 && sw_ < 1) { c.globalAlpha = hl * (1 - sw_); c.lineWidth = 4; const g = 1 + 0.45 * oCub(sw_); rr(c, -130 * g, -60 * g, 260 * g, 120 * g, 20 * g); c.stroke(); }
    // tag above the ring
    const lab = "YOUR TEXT";
    c.globalAlpha = hl; c.font = "800 21px Mono"; c.textBaseline = "middle"; c.textAlign = "center";
    const tw = c.measureText(lab).width + 24, ty = -90 - 4 * Math.abs(Math.sin(t * 7));
    c.fillStyle = col; rr(c, -tw / 2, ty - 17, tw, 34, 8); c.fill();
    c.beginPath(); c.moveTo(-9, ty + 17); c.lineTo(9, ty + 17); c.lineTo(0, ty + 28); c.fill();
    c.fillStyle = hid > 0.5 ? CREAM : INK; c.fillText(lab, 0, ty + 1);
    c.restore();
  }
  // dynamic island
  c.fillStyle = "#000"; rr(c, SW / 2 - 52, 12, 104, 30, 15); c.fill();
  c.restore(); scr.tex.needsUpdate = true;
}

// ---------------------------------------------------------------- per-frame state
function phonePose(t, loop) {
  const hook = { x: 540, y: T.PY + 60, ry: -0.34, rx: 0.13, rz: 0.03, s: 1 };
  const side = { x: T.PX, y: T.PY, ry: 0.0, rx: 0.0, rz: 0, s: 1 };
  const desk = { x: 540, y: T.PY + 10, ry: 0.0, rx: -0.42, rz: 0, s: 0.96 };
  const front = { x: 540, y: T.PY, ry: 0.0, rx: 0.0, rz: 0, s: 1 };
  const mix = (a, b, k) => Object.fromEntries(Object.keys(a).map((q) => [q, lerp(a[q], b[q], k)]));
  const hookAt = (t) => {   // lively: springs in from a turn, keeps drifting, punches on "safe zone" and "hides"
    const sp = oBack(pr(t, 0, 0.8), 1.5);
    return { ...hook, ry: lerp(-0.62, -0.34, sp) + 0.12 * pr(t, 0.8, T.S2), rx: hook.rx + 0.05 * Math.sin(t * 2.2), rz: hook.rz - 0.04 * Math.sin(t * 1.7),
      s: lerp(1.0, 0.97, oCub(pr(t, 0, 0.6))) + 0.035 * bump(t, T.t_sz, 1, 4) };
  };
  if (loop) return mix({ ...hookAt(0), s: 0.8 }, hookAt(0), oBack(pr(t, T.tlp, 0.35), 2));
  if (t < T.S2) return hookAt(t);
  if (t < T.S8) {
    let p = mix(hook, side, ioCub(pr(t, T.S2 - 0.02, 0.55)));
    p.ry += 0.03 * Math.sin(t * 0.9); p.rx += 0.02 * Math.sin(t * 0.7);
    return p;
  }
  if (t < T.S9) {
    let p = mix(side, desk, ioCub(pr(t, T.S8 - 0.05, 0.6)));
    p = mix(p, front, ioCub(pr(t, T.t_export - 0.25, 0.45)));
    return p;
  }
  const k = iCub(pr(t, T.S9 - 0.08, 0.32));
  return { ...front, y: T.PY + 500 * k, s: Math.max(0.001, 1 - k), rx: 0.5 * k };
}

// ---------------------------------------------------------------- cinematic zoom: the camera pushes into each zone as it is named
const FOC = { safe: [L.safe[0] + L.safe[2] / 2, L.safe[1] + L.safe[3] / 2], bottom: [SW / 2, (L.third + SH) / 2],
  icons: [L.icons[0][0], (L.icons[0][1] + L.icons[3][1]) / 2], right: [(L.right + SW) / 2, (L.top + L.third) / 2], top: [SW / 2, L.top / 2 + 10] };
// [start, focus | null, zoom, push duration, min left edge (clear of the side cards), min top edge (clear of the headline)]
const SHOTS = [
  [0, null, 1, 0.1],
  [T.t_sz - 0.14, "safe", 1.3, 0.6, 0, 660],
  [T.t_outside - 0.12, "bottom", 1.42, 0.5, 0, 540],
  [T.t_hidden - 0.04, null, 1, 0.32],
  [T.t_bottom - 0.22, "bottom", 1.38, 0.65, 480, 610],
  [T.S4 - 0.08, "icons", 1.32, 0.6, 480, 610],
  [T.t_right - 0.16, "right", 1.45, 0.5, 480, 610],
  [T.S5 - 0.24, null, 1, 0.3],
  [T.t_safe - 0.28, "safe", 1.27, 0.65, 0, 660],
  [T.t_middle - 0.28, "safe", 1.27, 0.5, 480, 660],
  [T.t_third - 0.46, "bottom", 1.38, 0.55, 480, 620],
  [T.t_edge - 0.42, "right", 1.42, 0.55, 480, 620],
  [T.t_top - 0.3, "top", 1.32, 0.55, 480, 620],
  [T.S8 - 0.32, null, 1, 0.45],
];
const eCine = (x) => { x = clamp(x); return x < 0.5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2; };
function shotPose(P, sh, t) {
  const [t0, f, k0, , minL = 0, minT = 0] = sh;
  if (!f) return P;
  const k = k0 * (1 + 0.03 * clamp((t - t0) / 2.5));   // keeps creeping in while it holds
  const c = Math.cos(P.ry), [fx, fy] = FOC[f];
  const Fx = P.x + (fx - SW / 2) * P.s * c, Fy = P.y + (fy - SH / 2) * P.s;
  const s = P.s * k;
  let x = Fx + k * (P.x - Fx), y = Fy + k * (P.y - Fy);
  x = Math.max(x, minL + (SW / 2) * s * c); y = Math.max(y, minT + (SH / 2) * s);
  return { ...P, x, y, s };
}
function zoomPose(P, t) {
  let i = 0; while (i + 1 < SHOTS.length && t >= SHOTS[i + 1][0]) i++;
  const cur = shotPose(P, SHOTS[i], t);
  if (i === 0) return cur;
  const prev = shotPose(P, SHOTS[i - 1], t), e = eCine(pr(t, SHOTS[i][0], SHOTS[i][3]));
  return { ...P, x: lerp(prev.x, cur.x, e), y: lerp(prev.y, cur.y, e), s: lerp(prev.s, cur.s, e) };
}
const zfol = document.getElementById("zfol");   // DOM marks that sit on the phone (the BOTTOM 1/3 bracket) follow the zoom

let lastT = -1;
const camEl = document.getElementById("cam");
function render(t) {
  if (t === lastT) return; lastT = t;
  if (window.gsap && camEl) {
    const gx = gsap.getProperty(camEl, "x"), gy = gsap.getProperty(camEl, "y");
    canvas.style.transform = `translate(${gx}px, ${gy}px)`;
  }
  const loop = t >= T.tlp - 0.01;
  const P0 = phonePose(t, loop);
  const P = loop ? P0 : zoomPose(P0, t);
  if (zfol) { const k = P0.s > 0.002 ? P.s / P0.s : 1; zfol.style.transform = `translate(${P.x - k * P0.x}px, ${P.y - k * P0.y}px) scale(${k})`; }
  const vPhone = P.s > 0.002;
  phone.visible = vPhone; phShadow.visible = vPhone;
  if (vPhone) {
    const hit = loop ? 0 : bump(t, T.t_hidden, 1, 6) + bump(t, T.t_covers, 1.2, 6);
    phone.position.set(wx(P.x) + 7 * Math.sin(hit * 9), wy(P.y) + 4 * Math.sin(t * 1.3), 0);
    phone.scale.setScalar(P.s * (1 + 0.025 * hit));
    phone.rotation.set(P.rx, P.ry, P.rz);
    phShadow.position.set(wx(P.x), wy(P.y + SH / 2 + 30), -80); phShadow.scale.set(P.s, P.s, 1);
    const tt = loop ? 0 : t;
    drawScreen(tt, false);
    glare.position.x = t < T.S2 ? lerp(-330, 330, ioCub(pr(t, 0.1, 0.9))) : lerp(-120, 120, (Math.sin(t * 0.5) + 1) / 2);
    M.frame.emissiveIntensity = 0.35 + 0.12 * Math.sin(t * 5) + 0.6 * bump(tt, T.t_sz, 1, 3);
    { const hlF = loop ? 0 : win(t, T.t_outside - 0.05, T.S2 - 0.15, 0.12, 0.2);   // the frame steps back while the escaping text has the focus
      M.frame.emissiveIntensity *= 1 - 0.95 * hlF; M.frame.color.set(BUTTER).lerp(FRAME_DIM, 0.85 * hlF); M.frame.envMapIntensity = 1 - 0.7 * hlF; }
    // hook: the check on "safe zone", the cross on "hides it"
    const ck = pr(tt, T.t_sz + 0.05, 0.4), ckOut = pr(tt, T.t_outside + 0.05, 0.25);
    check.visible = ck > 0 && ckOut < 1;
    if (check.visible) {
      check.position.set(sx + sw - SW / 2 - 8, SH / 2 - sy + 6, BD / 2 + 80 + 10 * Math.sin(t * 4));
      check.rotation.set(0.2 * Math.sin(t * 3), lerp(Math.PI, 0, oCub(ck)), 0.1 * Math.sin(t * 2.4));
      check.scale.setScalar(Math.max(0.001, oBack(ck, 2.2) * (1 - iCub(ckOut)) * 0.9));
    }
    const cx = pr(tt, T.t_hidden + 0.04, 0.35), cxOut = pr(tt, T.S2 - 0.2, 0.2);
    cross.visible = cx > 0 && cxOut < 1;
    if (cross.visible) {
      cross.position.set(110, SH / 2 - L.subY + 10, BD / 2 + 90 + 8 * Math.sin(t * 5));
      cross.rotation.set(0.25 * Math.sin(t * 3.2), lerp(-Math.PI, 0, oCub(cx)), 0);
      cross.scale.setScalar(Math.max(0.001, oBack(cx, 2.4) * (1 - iCub(cxOut)) * 0.85));
    }
    // the 3D safe frame: lands on "safe zone", lifts off when the template comes in
    let fin, fout;   // hook: on from frame 0 (settling in), lifts off when the reel opens; later: lands on "safe zone"
    if (tt < T.S2 + 0.5) { fin = 0.7 + 0.3 * pr(tt, 0, 0.4); fout = pr(tt, T.S2 - 0.15, 0.45); }
    else { fin = pr(tt, T.t_safe - 0.12, 0.5); fout = pr(tt, T.t_lay - 0.1, 0.4); }
    const fon = fin > 0 && fout < 1;
    sFrameRoot.visible = fon;
    if (fon) {
      const e = oBack(fin, 1.5), mid = bump(tt, T.t_middle + 0.3, 1, 4) + bump(tt, T.t_sz, 1.6, 4);
      sFrameRoot.position.set(SFX, SFY + 260 * (1 - oCub(fin)) + 200 * iCub(fout), BD / 2 + 8 + 620 * (1 - oCub(fin)) + 500 * iCub(fout));
      sFrameRoot.rotation.set(0.9 * (1 - oCub(fin)) - 0.5 * iCub(fout), -0.5 * (1 - oCub(fin)), 0.3 * (1 - oCub(fin)) + 0.2 * iCub(fout));
      sFrameRoot.scale.setScalar(Math.max(0.001, (0.7 + 0.3 * e) * (1 + 0.05 * mid) * (1 - iCub(fout))));
    }
    // the template sheet lays over the edit
    const ti = loop ? 0 : pr(t, T.t_lay - 0.05, 0.75), to_ = pr(t, T.S9 - 0.2, 0.2);
    sheet.visible = ti > 0 && to_ < 1;
    if (sheet.visible) {
      const e = ioCub(ti);
      sheet.position.set(lerp(-160, 0, e), lerp(620, 0, e), lerp(520, BD / 2 + 6, e) + 14 * bump(t, T.t_template + 0.2, 1, 5));
      sheet.rotation.set(lerp(-0.7, 0, e), lerp(0.5, 0, e), lerp(-0.35, 0, e));
      sheetFace.material.opacity = Math.min(1, ti * 3) * (1 - to_);
    }
  }
  const vKeys = t >= T.S9 && !loop;
  keys.forEach((k) => (k.root.visible = vKeys));
  if (vKeys) {
    keys.forEach((k, i) => {
      const te = T.t_safeK - 0.14 + 0.07 * i, a = pr(t, te, 0.24), tw = T.t_safeK + 0.45 + 0.05 * i;
      k.root.visible = t >= te;
      k.g.position.set(0, 26 * Math.sin(Math.PI * pr(t, tw, 0.3)) + 5 * Math.sin(t * 2.2 + i), lerp(340, 0, oCub(a)) - 24 * Math.sin(Math.PI * pr(t, te + 0.22, 0.14)));
      k.g.rotation.set(0.26 + 0.05 * Math.sin(t * 1.7 + i), 0.14 * Math.sin(t * 1.3 + i * 0.7), 0.03 * Math.sin(t * 1.1 + i));
      k.g.scale.setScalar(Math.max(0.001, lerp(1.5, 1, oBack(a, 2))));
    });
  }
  if (vPhone || vKeys) R.render(scene, cam); else R.clear();
}

async function build() {
  await Promise.all([document.fonts.load("800 44px Inter"), document.fonts.load("700 19px Inter"), document.fonts.load("600 14px Inter"),
    document.fonts.load("500 16px Inter"), document.fonts.load("700 17px Mono")]);
  drawTemplate();
  R.compile(scene, cam);
  window.__render3d = (t) => { lastT = -1; render(t); };
  window.addEventListener("hf-seek", (e) => render(e.detail.time));
  const tl = window.__timelines && window.__timelines.main;
  if (tl) tl.eventCallback("onUpdate", () => render(tl.time()));
  lastT = -1; render(window.__hfThreeTime || (tl ? tl.time() : 0));
}
window.__hf = window.__hf || {}; window.__hf.buildReady = window.__hf.buildReady || {};
window.__hf.buildReady["three3d"] = build();
