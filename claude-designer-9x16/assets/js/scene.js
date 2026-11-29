// NXTLVLSOCIAL.AI "Same prompt, same Claude, five skills" (9:16). The stage is a pure function of time t (HyperFrames
// hf-seek). Data from window.DS (build/generate.py): beat times, each window's page sequence (real screenshots of the two
// demo pages built from one identical prompt, demo/plain and demo/skills) with the boxes to frame, and the card texts.
// Layout, all centred: headline band (HTML, y 320-500), the 3D stage (~y 520-1360), captions (HTML, y 1440).
//   opening   a Claude Code terminal types the prompt; two browser windows slide out of it, side by side
//   no skills the plain window comes forward: the invented rating and review get red frames
//   Hallmark  the skills window comes forward: the order form and "price to come" get violet frames
//   Animate   a 3D copy of its button presses (0.97, 120 ms) beside the page's real easing curve
//   DNA       the page's five colours pop out as swatches; a card with the fonts and style words
//   Canvas    the poster (made by the canvas-design skill) swings in on a stand
//   HyperFrames a code window with this video's own composition and its render command
//   share     a carousel of everything; CTA the comet-star mark
import * as THREE from "three";
import { RoundedBoxGeometry } from "three/addons/geometries/RoundedBoxGeometry.js";
import { RoomEnvironment } from "three/addons/environments/RoomEnvironment.js";

const W = 1080, H = 1920, FY = -0.78;
const D = window.DS, T = D.T;
const INK = 0x140a2e, VIOLET = 0x6516c7, ORCHID = 0xa75bfc, PAPER = 0xf4f2f8, RED = 0xe5484d;
const canvas = document.getElementById("gl");
const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, preserveDrawingBuffer: true });
renderer.setSize(W, H, false); renderer.setPixelRatio(1);
renderer.outputColorSpace = THREE.SRGBColorSpace; renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.toneMappingExposure = 1.05;
const scene = new THREE.Scene(); scene.background = new THREE.Color(PAPER); scene.fog = new THREE.Fog(PAPER, 14, 30);
const camera = new THREE.PerspectiveCamera(30, W / H, .1, 100);
const pmrem = new THREE.PMREMGenerator(renderer);
scene.environment = pmrem.fromScene(new RoomEnvironment(), .04).texture; scene.environmentIntensity = .9;
scene.add(new THREE.HemisphereLight(0xffffff, 0xd9d0ee, 1.0));
const key = new THREE.DirectionalLight(0xffffff, 1.4); key.position.set(-3, 6, 7); scene.add(key);

// ---------------------------------------------------------------- helpers
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const win = (t, a, b) => clamp((t - a) / (b - a));
const ease = (x) => 1 - Math.pow(1 - clamp(x), 3);
const easeIO = (x) => { x = clamp(x); return x < .5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2; };
const back = (x) => { x = clamp(x); const c = 1.7; return 1 + (c + 1) * Math.pow(x - 1, 3) + c * Math.pow(x - 1, 2); };
const lerp = (a, b, x) => a + (b - a) * x;
const life = (t, a, b) => easeIO(win(t, a - .05, a + .4)) * (1 - easeIO(win(t, b - .3, b)));
const $ = (id) => document.getElementById(id);
const V = (x, y, z) => new THREE.Vector3(x, y, z);
const v3 = new THREE.Vector3();
const S = (g, s) => g.scale.setScalar(Math.max(.001, s));
function project(obj, local, el, a = null, s = 1) {
  if (!el) return;
  v3.copy(local); if (obj) obj.localToWorld(v3); v3.project(camera);
  el.style.transform = `translate(${(v3.x * .5 + .5) * W}px, ${(-v3.y * .5 + .5) * H}px) translate(-50%, -50%) scale(${Math.max(.001, s)})`;
  if (a !== null) el.style.opacity = clamp(a);
}
function keyed(t, keys, d = .6) {
  let p = keys[0][1].clone();
  for (let k = 1; k < keys.length; k++) { const u = easeIO(win(t, keys[k][0], keys[k][0] + d)); if (u <= 0) break; p.lerp(keys[k][1], u); }
  return p;
}
const plastic = (c, r = .35) => new THREE.MeshPhysicalMaterial({ color: c, roughness: r, clearcoat: .8, clearcoatRoughness: .2 });
function canvasTex(w, h, draw) { const c = document.createElement("canvas"); c.width = w; c.height = h; draw(c.getContext("2d"), w, h);
  const tx = new THREE.CanvasTexture(c); tx.colorSpace = THREE.SRGBColorSpace; tx.anisotropy = 8; return tx; }
const LATE = [];   // [mesh, () => texture]: drawn again once the web fonts are loaded
function lateMap(mesh, fn) { mesh.material.map = fn(); LATE.push([mesh, fn]); return mesh; }

// ---------------------------------------------------------------- the floor
const gridTex = canvasTex(512, 512, (g) => { g.fillStyle = "#f4f2f8"; g.fillRect(0, 0, 512, 512);
  g.strokeStyle = "rgba(101,22,199,.16)"; g.lineWidth = 3; g.strokeRect(0, 0, 512, 512);
  g.strokeStyle = "rgba(101,22,199,.07)"; g.lineWidth = 2; for (let i = 128; i < 512; i += 128) { g.beginPath(); g.moveTo(i, 0); g.lineTo(i, 512); g.moveTo(0, i); g.lineTo(512, i); g.stroke(); } });
gridTex.wrapS = gridTex.wrapT = THREE.RepeatWrapping; gridTex.repeat.set(12, 12);
const floor = new THREE.Mesh(new THREE.PlaneGeometry(40, 40), new THREE.MeshBasicMaterial({ map: gridTex, toneMapped: false }));
floor.rotation.x = -Math.PI / 2; floor.position.y = FY; scene.add(floor);
const shadowTex = canvasTex(256, 256, (g) => { const r = g.createRadialGradient(128, 128, 10, 128, 128, 128); r.addColorStop(0, "rgba(40,20,90,.35)"); r.addColorStop(1, "rgba(40,20,90,0)"); g.fillStyle = r; g.fillRect(0, 0, 256, 256); });
function shadow(w, d) { const m = new THREE.Mesh(new THREE.PlaneGeometry(w, d), new THREE.MeshBasicMaterial({ map: shadowTex, transparent: true, depthWrite: false }));
  m.rotation.x = -Math.PI / 2; m.position.y = FY + .005; scene.add(m); return m; }

// ---------------------------------------------------------------- browser windows
const WW = 2.6, WH = 2.12, BAR = .17, VWU = WW - .08, VHU = WH - BAR - .08, scrY = WH / 2 - BAR - .04 - VHU / 2;
function makeWindow(seq) {
  const o = { seq, tex: [], g: new THREE.Group() }; scene.add(o.g);
  o.g.add(new THREE.Mesh(new RoundedBoxGeometry(WW, WH, .1, 5, .07), plastic(0xffffff, .25)));
  const bar = new THREE.Mesh(new THREE.PlaneGeometry(WW - .02, BAR), new THREE.MeshBasicMaterial({ color: 0xefecf5, toneMapped: false })); bar.position.set(0, WH / 2 - BAR / 2 - .01, .052); o.g.add(bar);
  [0xff5f57, 0xfebc2e, 0x28c840].forEach((c, k) => { const d = new THREE.Mesh(new THREE.CircleGeometry(.028, 20), new THREE.MeshBasicMaterial({ color: c, toneMapped: false })); d.position.set(-WW / 2 + .1 + k * .085, WH / 2 - BAR / 2 - .01, .055); o.g.add(d); });
  o.url = new THREE.Mesh(new THREE.PlaneGeometry(1.9, .115), new THREE.MeshBasicMaterial({ transparent: true, toneMapped: false })); o.url.position.set(.18, WH / 2 - BAR / 2 - .01, .056); o.g.add(o.url);
  lateMap(o.url, () => canvasTex(1200, 72, (g, w, h) => { g.fillStyle = "#fff"; g.beginPath(); g.roundRect(0, 0, w, h, 18); g.fill(); g.fillStyle = "#5b5470"; g.font = "600 38px Inter"; g.textAlign = "center"; g.textBaseline = "middle"; g.fillText(seq[0].url, w / 2, h / 2 + 3); }));
  o.screens = [0, 1].map((k) => { const m = new THREE.Mesh(new THREE.PlaneGeometry(VWU, VHU), new THREE.MeshBasicMaterial({ transparent: true, toneMapped: false })); m.position.set(0, scrY, .053 + k * .001); o.g.add(m); return m; });
  o.frame = new THREE.Group(); o.frame.position.z = .056; o.g.add(o.frame);
  o.fM = new THREE.MeshBasicMaterial({ color: VIOLET, toneMapped: false, transparent: true });
  o.edges = [0, 1, 2, 3].map(() => { const m = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), o.fM); o.frame.add(m); return m; });
  o.handles = [0, 1, 2, 3].map(() => { const g = new THREE.Group(); g.add(new THREE.Mesh(new THREE.PlaneGeometry(.06, .06), o.fM)); const i = new THREE.Mesh(new THREE.PlaneGeometry(.036, .036), new THREE.MeshBasicMaterial({ color: 0xffffff, toneMapped: false })); i.position.z = .001; g.add(i); o.frame.add(g); return g; });
  o.shadow = shadow(3.6, 1.4);
  return o;
}
function crop(s, u) {
  const ar = VWU / VHU, Wd = s.w, Hd = s.h, c0 = { w: Wd, h: Wd / ar, x: 0, y: 0 };
  if (!s.box) return c0;
  const b = s.box, cw = clamp(Math.max(b.w / .8, Wd / 2.3), 0, Wd / 1.05), ch = cw / ar, cx = b.x + b.w / 2, cy = b.y + b.h / 2;
  const c1 = { w: cw, h: ch, x: clamp(cx - cw / 2, 0, Wd - cw), y: clamp(cy - ch / 2, 0, Hd - ch) };
  const a0 = { w: Wd * .98, h: Wd * .98 / ar }; a0.x = clamp(cx - a0.w / 2, 0, Wd - a0.w); a0.y = clamp(cy - a0.h / 2, 0, Hd - a0.h);
  const e = easeIO(u); return { w: lerp(a0.w, c1.w, e), h: lerp(a0.h, c1.h, e), x: lerp(a0.x, c1.x, e), y: lerp(a0.y, c1.y, e) };
}
function showPage(o, m, k, c, op) {
  const s = o.seq[k], tx = o.tex[k]; if (!tx) return;
  m.material.map = tx; m.material.opacity = op; m.visible = op > .01; m.material.needsUpdate = true;
  tx.repeat.set(c.w / s.w, c.h / s.h); tx.offset.set(c.x / s.w, 1 - (c.y + c.h) / s.h);
}
function updateWindow(o, t) {   // page, zoom and frame for time t
  let k = 0; for (let i = 0; i < o.seq.length; i++) if (t >= o.seq[i].t0) k = i;
  const s = o.seq[k], nx = (o.seq[k + 1] || { t0: 999 }).t0, zoomU = s.box ? win(t, s.t0 + .2, s.t0 + .85) : 0;
  const fadeU = k > 0 ? win(t, s.t0, s.t0 + .3) : 1;
  showPage(o, o.screens[1], k, crop(s, zoomU), fadeU);
  if (k > 0 && fadeU < 1) { const p = o.seq[k - 1]; showPage(o, o.screens[0], k - 1, crop(p, 1), 1); } else o.screens[0].visible = false;
  const fOn = s.t0 + .8, fa = s.box ? win(t, fOn, fOn + .25) * (1 - win(t, nx - .25, nx - .05)) : 0;
  o.frame.visible = fa > .01; o.fM.color.set(s.red ? RED : VIOLET); o.fM.opacity = fa;
  if (s.box) {
    const c = crop(s, 1), b = s.box, pad = 12;
    const X0 = clamp(-VWU / 2 + (b.x - pad - c.x) / c.w * VWU, -VWU / 2 + .03, VWU / 2 - .03), X1 = clamp(-VWU / 2 + (b.x + b.w + pad - c.x) / c.w * VWU, -VWU / 2 + .03, VWU / 2 - .03);
    const Y0 = clamp(scrY + VHU / 2 - (b.y - pad - c.y) / c.h * VHU, scrY - VHU / 2 + .03, scrY + VHU / 2 - .03), Y1 = clamp(scrY + VHU / 2 - (b.y + b.h + pad - c.y) / c.h * VHU, scrY - VHU / 2 + .03, scrY + VHU / 2 - .03);
    const sp = back(win(t, fOn, fOn + .3)), hw = (X1 - X0) / 2, hh = (Y0 - Y1) / 2, th = .012;
    o.frame.position.set((X0 + X1) / 2, (Y0 + Y1) / 2, .056); o.frame.scale.setScalar(.85 + .15 * sp);
    o.edges[0].position.set(0, hh, 0); o.edges[0].scale.set(hw * 2, th, 1); o.edges[1].position.set(0, -hh, 0); o.edges[1].scale.set(hw * 2, th, 1);
    o.edges[2].position.set(-hw, 0, 0); o.edges[2].scale.set(th, hh * 2, 1); o.edges[3].position.set(hw, 0, 0); o.edges[3].scale.set(th, hh * 2, 1);
    [[-hw, hh], [hw, hh], [-hw, -hh], [hw, -hh]].forEach(([x, y], i) => o.handles[i].position.set(x, y, .001));
    o.frameTop = o.g.localToWorld(V((X0 + X1) / 2, Y0 + .02, .06));
  }
  return { k, s, fa };
}
const wPlain = makeWindow(D.plain), wSkills = makeWindow(D.skills);

// ---------------------------------------------------------------- the Claude Code terminal (opening) and the code window (HyperFrames)
function termWindow(lines, w = 2.5, h = 1.3) {
  const g = new THREE.Group(); scene.add(g);
  g.add(new THREE.Mesh(new RoundedBoxGeometry(w, h, .12, 5, .09), plastic(0x0e0a1c, .25)));
  [0xff5f57, 0xfebc2e, 0x28c840].forEach((c, k) => { const d = new THREE.Mesh(new THREE.CircleGeometry(.03, 20), new THREE.MeshBasicMaterial({ color: c, toneMapped: false })); d.position.set(-w / 2 + .12 + k * .09, h / 2 - .1, .065); g.add(d); });
  const face = new THREE.Mesh(new THREE.PlaneGeometry(w - .16, h - .3), new THREE.MeshBasicMaterial({ transparent: true, toneMapped: false })); face.position.set(0, -.06, .062); g.add(face);
  g.userData.face = face; g.userData.lines = lines; g.userData.wh = [w, h]; return g;
}
function drawTerm(g, nChars) {   // lines: [{t: text, c: colour}], the last typed up to nChars
  const [w, h] = g.userData.wh, L = g.userData.lines;
  return canvasTex(Math.round((w - .16) * 500), Math.round((h - .3) * 500), (c, cw, ch) => {
    c.font = "700 44px Mono"; let y = 70, used = 0;
    for (const ln of L) { const s = ln.type ? ln.t.slice(0, Math.max(0, nChars - used)) : ln.t; if (ln.type) used += ln.t.length;
      c.fillStyle = ln.c; const words = s.split(" "); let line = "", x = 40;
      for (const wd of words) { const tst = line + wd + " "; if (c.measureText(tst).width > cw - 80 && line) { c.fillText(line, x, y); y += 60; line = wd + " "; } else line = tst; }
      c.fillText(line, x, y); y += 76; }
  });
}
const term = termWindow([{ t: "Claude Code", c: "#8a83a8" }, { t: "> Build a landing page for Kettlewick, a small-batch coffee subscription. One HTML file, no external images.", c: "#ffffff", type: true }]);
let termTyped = -1;
const code = termWindow(D.code, 2.5, 1.5);
let codeDrawn = false;

// ---------------------------------------------------------------- Animate: a 3D copy of the page's button, and its easing curve
const btn = new THREE.Group(); scene.add(btn);
btn.add(new THREE.Mesh(new RoundedBoxGeometry(1.5, .3, .12, 4, .02), plastic(0x2942ab, .3)));
const btnFace = new THREE.Mesh(new THREE.PlaneGeometry(1.44, .26), new THREE.MeshBasicMaterial({ transparent: true, toneMapped: false })); btnFace.position.z = .065; btn.add(btnFace);
lateMap(btnFace, () => canvasTex(720, 130, (g, w, h) => { g.fillStyle = "#fff"; g.font = "600 46px Inter"; g.textAlign = "center"; g.textBaseline = "middle"; g.fillText("Start the subscription", w / 2, h / 2 + 2); }));
const curveCard = new THREE.Group(); scene.add(curveCard);
curveCard.add(new THREE.Mesh(new RoundedBoxGeometry(1.5, 1.0, .06, 4, .05), plastic(0xffffff, .3)));
const curveFace = new THREE.Mesh(new THREE.PlaneGeometry(1.44, .94), new THREE.MeshBasicMaterial({ transparent: true, toneMapped: false })); curveFace.position.z = .035; curveCard.add(curveFace);
const bez = (u, p1, p2) => 3 * (1 - u) * (1 - u) * u * p1 + 3 * (1 - u) * u * u * p2 + u * u * u;   // cubic-bezier(0.16, 1, 0.3, 1)
const drawCurve = (prog) => canvasTex(720, 470, (g, w, h) => {
  g.fillStyle = "#140a2e"; g.font = "700 34px Mono"; g.fillText("cubic-bezier(0.16, 1, 0.3, 1)", 36, 56);
  g.strokeStyle = "rgba(20,10,46,.15)"; g.lineWidth = 3; g.strokeRect(60, 90, 600, 330);
  g.strokeStyle = "#6516c7"; g.lineWidth = 9; g.lineCap = "round"; g.beginPath();
  for (let i = 0; i <= 100 * prog; i++) { const u = i / 100, x = bez(u, .16, .3), y = bez(u, 1, 1); i ? g.lineTo(60 + x * 600, 420 - y * 330) : g.moveTo(60 + x * 600, 420 - y * 330); } g.stroke();
  g.fillStyle = "#5b5470"; g.font = "600 30px Inter"; g.fillText("press 120 ms · scale 0.97 · entrance 300 ms", 36, 458);
});
let curveP = -1;

// ---------------------------------------------------------------- Design DNA: five swatches and a card
const swatches = D.dna.colors.map((c) => { const g = new THREE.Group(); scene.add(g);
  g.add(new THREE.Mesh(new RoundedBoxGeometry(.42, .42, .08, 4, .06), plastic(new THREE.Color(c.hex), .3)));
  const lab = new THREE.Mesh(new THREE.PlaneGeometry(.42, .1), new THREE.MeshBasicMaterial({ transparent: true, toneMapped: false })); lab.position.set(0, -.3, 0); g.add(lab);
  lateMap(lab, () => canvasTex(300, 72, (x, w, h) => { x.fillStyle = "#140a2e"; x.font = "700 40px Mono"; x.textAlign = "center"; x.textBaseline = "middle"; x.fillText(c.hex, w / 2, h / 2); }));
  return g; });
const dnaCard = new THREE.Group(); scene.add(dnaCard);
dnaCard.add(new THREE.Mesh(new RoundedBoxGeometry(2.3, 1.0, .06, 4, .05), plastic(0xffffff, .3)));
const dnaFace = new THREE.Mesh(new THREE.PlaneGeometry(2.24, .94), new THREE.MeshBasicMaterial({ transparent: true, toneMapped: false })); dnaFace.position.z = .035; dnaCard.add(dnaFace);
lateMap(dnaFace, () => canvasTex(1120, 470, (g) => {
  g.fillStyle = "#6516c7"; g.font = "700 34px Mono"; g.fillText("design-dna.json", 44, 62);
  g.fillStyle = "#140a2e"; g.font = "700 46px Inter"; g.fillText("Headline: " + D.dna.head, 44, 150); g.fillText("Body: " + D.dna.body, 44, 222);
  g.fillStyle = "#5b5470"; g.font = "600 38px Inter"; g.fillText("Style: " + D.dna.style.join(", "), 44, 300); g.fillText("Motion: " + D.dna.motion, 44, 370);
}));

// ---------------------------------------------------------------- Canvas Design: the poster on a stand
const poster = new THREE.Group(); scene.add(poster);
poster.add(new THREE.Mesh(new RoundedBoxGeometry(1.32, 1.65, .06, 4, .02), plastic(0x2a1f18, .4)));
const posterFace = new THREE.Mesh(new THREE.PlaneGeometry(1.24, 1.55), new THREE.MeshBasicMaterial({ toneMapped: false })); posterFace.position.z = .035; poster.add(posterFace);
const posterShadow = shadow(2, .9);

// ---------------------------------------------------------------- share: a carousel of everything
const caro = new THREE.Group(); scene.add(caro);
const caroCards = [0, 1, 2, 3].map(() => { const g = new THREE.Group(); g.add(new THREE.Mesh(new RoundedBoxGeometry(1.1, .8, .05, 4, .04), plastic(0xffffff, .3)));
  const p = new THREE.Mesh(new THREE.PlaneGeometry(1.04, .74), new THREE.MeshBasicMaterial({ transparent: true, toneMapped: false })); p.position.z = .028; g.add(p); g.userData.p = p; caro.add(g); return g; });
// CTA: the comet-star mark
const markG = new THREE.Group(); scene.add(markG);
markG.add(new THREE.Mesh(new RoundedBoxGeometry(.9, .9, .16, 6, .16), plastic(INK, .25)));
const markFace = new THREE.Mesh(new THREE.PlaneGeometry(.66, .66), new THREE.MeshBasicMaterial({ transparent: true, toneMapped: false })); markFace.position.z = .085; markG.add(markFace);

// ---------------------------------------------------------------- per frame
function renderAt(t) {
  // camera
  const camZ = 10.2 + easeIO(win(t, T.b7 - .3, T.b7 + .4)) * 1.2 - easeIO(win(t, T.b1 + .1, T.b1 + .8)) * .2, yaw = Math.sin(t * .31) * .05;
  camera.position.set(Math.sin(yaw) * camZ, .55 + Math.sin(t * .23) * .05, Math.cos(yaw) * camZ); camera.lookAt(0, .25, 0); camera.updateMatrixWorld(true);

  // ------------------------------------------------ opening terminal
  const aT = 1 - easeIO(win(t, T.split - .1, T.split + .4));
  term.visible = aT > .01; term.position.set(0, .55 + (1 - back(win(t, 0, .45))) * -.3, .2); S(term, aT * (.85 + .15 * back(win(t, 0, .45)))); term.rotation.set(-.05, Math.sin(t * .8) * .06, 0);
  const n = 18 + Math.floor(win(t, 0, T.split - .35) * 87);   // frame 1 already shows the prompt starting
  if (n !== termTyped && term.visible) { termTyped = n; term.userData.face.material.map = drawTerm(term, n); term.userData.face.material.needsUpdate = true; }

  // ------------------------------------------------ the two windows: side by side, then each comes forward in turn
  const out = V(0, .9, -4);
  const plainK = [[-1, V(0, .5, -1)], [T.split, V(-.72, .5, 0)], [T.b1, V(0, .4, .2)], [T.b2, V(-2.4, .6, -2.5)], [T.b7, out]];
  const skillK = [[-1, V(0, .5, -1)], [T.split, V(.72, .5, 0)], [T.b1, V(2.4, .6, -2.5)], [T.b2, V(0, .4, .2)], [T.b3, V(0, .62, -.6)], [T.b5, V(-1.6, .55, -1.6)], [T.b6, V(-2.6, .6, -3)], [T.b7, out]];
  const sPlain = keyed(t, [[-1, V(.3, 0, 0)], [T.split, V(.55, 0, 0)], [T.b1, V(.92, 0, 0)], [T.b2, V(.5, 0, 0)]], .6).x;
  const sSkill = keyed(t, [[-1, V(.3, 0, 0)], [T.split, V(.55, 0, 0)], [T.b2, V(.92, 0, 0)], [T.b3, V(.78, 0, 0)], [T.b5, V(.6, 0, 0)]], .6).x;
  const show = win(t, T.split - .2, T.split + .3);
  for (const [o, K, sc, rot] of [[wPlain, plainK, sPlain, .26], [wSkills, skillK, sSkill, -.26]]) {
    const p = keyed(t, K, .65); o.g.position.copy(p).add(V(0, Math.sin(t * 1.1 + rot * 9) * .025, 0));
    const side = 1 - easeIO(win(t, T.b1 - .1, T.b1 + .5)) * (o === wPlain ? 1 : 0) - easeIO(win(t, T.b2 - .1, T.b2 + .5)) * (o === wSkills ? 1 : 0);
    o.g.rotation.set(-.04, rot * clamp(side) + Math.sin(t * .6) * .04, 0);
    const vis = show * (1 - win(t, T.b7 - .2, T.b7 + .2)); S(o.g, sc * back(show) * (vis > .01 ? 1 : 0)); o.g.visible = vis > .01;
    o.shadow.position.set(o.g.position.x, FY + .005, o.g.position.z + .2); o.shadow.material.opacity = vis * .8; o.shadow.scale.setScalar(Math.max(.1, sc));
  }
  const rp = updateWindow(wPlain, t), rs = updateWindow(wSkills, t);
  project(wPlain.g, V(0, WH / 2 + .14, 0), $("tagPlain"), show * (1 - win(t, T.b1 - .1, T.b1 + .2)));
  project(wSkills.g, V(0, WH / 2 + .14, 0), $("tagSkills"), show * (1 - win(t, T.b1 - .1, T.b1 + .2)));
  // stamps beside the frames
  project(null, V(0, FY + .1, 1.4), $("lblMade"), win(t, T.made - .1, T.made + .15) * (1 - win(t, T.fake - .2, T.fake)));
  project(null, V(0, FY + .1, 1.4), $("lblFake"), win(t, T.fake - .1, T.fake + .15) * (1 - win(t, T.b2 - .3, T.b2 - .1)));
  project(null, V(0, FY + .1, 1.4), $("lblFirst"), win(t, T.order - .1, T.order + .15) * (1 - win(t, T.nothing - .2, T.nothing)));
  project(null, V(0, FY + .1, 1.4), $("lblNothing"), win(t, T.nothing - .1, T.nothing + .15) * (1 - win(t, T.b3 - .3, T.b3 - .1)));

  // ------------------------------------------------ Animate
  const aA = life(t, T.b3, T.b4);
  btn.visible = aA > .01; curveCard.visible = aA > .01;
  const per = .9, ph = ((t - T.b3) % per + per) % per, press = ph < .12 ? ease(ph / .12) : ph < .3 ? 1 - ease((ph - .12) / .18) : 0;
  btn.position.set(0, FY + .3, 1.35); S(btn, aA * (1 - .03 * press)); btn.rotation.set(-.15, Math.sin(t) * .08, 0);
  curveCard.position.set(0, .42, .75); S(curveCard, back(win(t, T.b3 + .3, T.b3 + .75)) * aA); curveCard.rotation.set(-.06, Math.sin(t * .7) * .1, 0);
  const cp = Math.round(win(t, T.b3 + .5, T.b3 + 1.3) * 20) / 20;
  if (cp !== curveP && curveCard.visible) { curveP = cp; curveFace.material.map = drawCurve(cp); curveFace.material.needsUpdate = true; }
  project(null, V(0, FY + .1, 1.4), $("lblMove"), aA * win(t, T.press - .1, T.press + .15));

  // ------------------------------------------------ Design DNA
  const aD = life(t, T.b4, T.b5);
  swatches.forEach((g, i) => { const u = back(win(t, T.b4 + .25 + i * .1, T.b4 + .6 + i * .1)); g.visible = aD > .01;
    g.position.set(-1.0 + i * .5, FY + .36 + Math.sin(t * 2 + i) * .04, 1.3 - (1 - u) * .8); S(g, u * aD); g.rotation.y = Math.sin(t * 1.5 + i) * .25; });
  dnaCard.visible = aD > .01; dnaCard.position.set(0, .5, .8); S(dnaCard, back(win(t, T.style - .3, T.style + .2)) * aD); dnaCard.rotation.set(-.05, Math.sin(t * .6) * .06, 0);

  // ------------------------------------------------ Canvas Design poster
  const aP = life(t, T.b5, T.b6);
  poster.visible = aP > .01; posterShadow.visible = aP > .01;
  poster.position.set(.35, .42, .5); poster.rotation.set(-.03, lerp(1.4, -.18, easeIO(win(t, T.b5, T.b5 + .8))) + Math.sin(t * .8) * .05, 0); S(poster, aP);
  posterShadow.position.set(.35, FY + .005, .7); posterShadow.material.opacity = aP * .8;
  project(null, V(0, FY + .1, 1.4), $("lblPoster"), aP * win(t, T.poster - .2, T.poster + .1));

  // ------------------------------------------------ HyperFrames code window
  const aC = life(t, T.b6, T.b7);
  code.visible = aC > .01; code.position.set(0, .5, .3); S(code, back(win(t, T.b6, T.b6 + .5)) * aC); code.rotation.set(-.05, lerp(-.9, 0, easeIO(win(t, T.b6, T.b6 + .7))) + Math.sin(t * .8) * .05, 0);
  if (!codeDrawn && code.visible) { codeDrawn = true; code.userData.face.material.map = drawTerm(code, 999); code.userData.face.material.needsUpdate = true; }

  // ------------------------------------------------ share carousel and CTA mark
  const aS = life(t, T.b7, T.b8); caro.visible = aS > .01; caro.position.set(0, .45, 0); S(caro, back(win(t, T.b7, T.b7 + .6)) * aS * 1.3);
  caroCards.forEach((g, i) => { const a = i / 4 * Math.PI * 2 + t * .8; g.position.set(Math.sin(a) * 1.2, Math.sin(t + i) * .05, Math.cos(a) * .95); g.rotation.y = a; });
  const aM = life(t, T.b8, 999); markG.visible = aM > .01; markG.position.set(0, -.55, .5); S(markG, back(win(t, T.kw + .2, T.kw + .7)) * aM); markG.rotation.y = Math.sin(t * 1.5) * .5;
  renderer.render(scene, camera);
}

const loader = new THREE.TextureLoader();
const ready = (async () => {
  try { await Promise.all(["700 40px Inter", "600 40px Inter", "800 40px Mont", "700 40px Mono"].map((f) => document.fonts.load(f))); } catch (e) { /* fallback */ }
  for (const [m, fn] of LATE) { m.material.map = fn(); m.material.needsUpdate = true; }
  for (const o of [wPlain, wSkills]) { const imgs = await Promise.all(o.seq.map((s) => loader.loadAsync(s.src)));
    imgs.forEach((tx, i) => { tx.colorSpace = THREE.SRGBColorSpace; tx.anisotropy = 16; o.tex[i] = tx; }); }
  const pt = await loader.loadAsync(D.poster); pt.colorSpace = THREE.SRGBColorSpace; posterFace.material.map = pt; posterFace.material.needsUpdate = true;
  const caroSrc = [wPlain.tex[0], wSkills.tex[0], pt, null];
  caroCards.forEach((g, i) => { if (caroSrc[i]) { const c = caroSrc[i].clone(); c.needsUpdate = true; if (i < 2) { c.repeat.set(1, (2560 * .74 / 1.04) / 1600); c.offset.set(0, 1 - (2560 * .74 / 1.04) / 1600); } else { c.repeat.set(1, .59); c.offset.set(0, .25); } g.userData.p.material.map = c; }
    else g.userData.p.material.map = dnaFace.material.map; });
  const mk = await loader.loadAsync("assets/img/logo-mark.svg"); mk.colorSpace = THREE.SRGBColorSpace; markFace.material.map = mk;
  renderer.compile(scene, camera); renderAt(window.__hfThreeTime || 0);
})();
window.__hf = window.__hf || {}; window.__hf.buildReady = window.__hf.buildReady || {};
window.__hf.buildReady["scene"] = ready;
window.addEventListener("hf-seek", (e) => renderAt(e.detail.time));
