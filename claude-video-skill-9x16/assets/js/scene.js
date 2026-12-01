// NXTLVLSOCIAL.AI "This Claude skill makes unlimited videos" (9:16). The stage is a pure function of time t (HyperFrames
// hf-seek). Data from window.VS (build/generate.py): beat times, the reel stills (real frames from our own reels) and the
// phone's frame sequence (3 s of our plugins reel). Layout, all centred: headline band (HTML, y 320-500), the 3D stage
// (~y 520-1380), captions (HTML, y 1440).
//   hook      a glossy skill card "/hyperframes"; eight of our reels fan out behind it; an infinity badge
//   hard      a video editor's timeline fills with keyframe diamonds; a red HARD stamp slams down
//   500       the diamonds swarm into one pile under a 500+ counter
//   skill     the skill card flips back in: HyperFrames, free, 93k stars
//   ask       a chat window types the request; Script / Scenes / Captions / Render tick off; a phone plays our reel
//   no edit   an editing-app tile is struck out and shatters
//   CTA       the comment box (HTML) over the reels fan and the comet-star mark
import * as THREE from "three";
import { RoundedBoxGeometry } from "three/addons/geometries/RoundedBoxGeometry.js";
import { RoomEnvironment } from "three/addons/environments/RoomEnvironment.js";

const W = 1080, H = 1920, FY = -0.95;
const D = window.VS, T = D.T;
const INK = 0x140a2e, VIOLET = 0x6516c7, ORCHID = 0xa75bfc, PAPER = 0xf4f2f8, RED = 0xe5484d, GOLD = 0xffc23d, GREEN = 0x22b35e;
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
const rnd = (i, k = 1) => { const s = Math.sin(i * 127.1 + k * 311.7) * 43758.5453; return s - Math.floor(s); };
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
const plastic = (c, r = .35) => new THREE.MeshPhysicalMaterial({ color: c, roughness: r, clearcoat: .8, clearcoatRoughness: .2 });
function canvasTex(w, h, draw) { const c = document.createElement("canvas"); c.width = w; c.height = h; draw(c.getContext("2d"), w, h);
  const tx = new THREE.CanvasTexture(c); tx.colorSpace = THREE.SRGBColorSpace; tx.anisotropy = 8; return tx; }
const LATE = [];
function lateMap(mesh, fn) { mesh.material.map = fn(); LATE.push([mesh, fn]); return mesh; }
const m4 = new THREE.Matrix4(), q = new THREE.Quaternion(), sc = new THREE.Vector3();

// ---------------------------------------------------------------- floor
const gridTex = canvasTex(512, 512, (g) => { g.fillStyle = "#f4f2f8"; g.fillRect(0, 0, 512, 512);
  g.strokeStyle = "rgba(101,22,199,.16)"; g.lineWidth = 3; g.strokeRect(0, 0, 512, 512);
  g.strokeStyle = "rgba(101,22,199,.07)"; g.lineWidth = 2; for (let i = 128; i < 512; i += 128) { g.beginPath(); g.moveTo(i, 0); g.lineTo(i, 512); g.moveTo(0, i); g.lineTo(512, i); g.stroke(); } });
gridTex.wrapS = gridTex.wrapT = THREE.RepeatWrapping; gridTex.repeat.set(12, 12);
const floor = new THREE.Mesh(new THREE.PlaneGeometry(40, 40), new THREE.MeshBasicMaterial({ map: gridTex, toneMapped: false }));
floor.rotation.x = -Math.PI / 2; floor.position.y = FY; scene.add(floor);
const shadowTex = canvasTex(256, 256, (g) => { const r = g.createRadialGradient(128, 128, 10, 128, 128, 128); r.addColorStop(0, "rgba(40,20,90,.35)"); r.addColorStop(1, "rgba(40,20,90,0)"); g.fillStyle = r; g.fillRect(0, 0, 256, 256); });
const shadow = new THREE.Mesh(new THREE.PlaneGeometry(3.4, 1.3), new THREE.MeshBasicMaterial({ map: shadowTex, transparent: true, depthWrite: false })); shadow.rotation.x = -Math.PI / 2; shadow.position.y = FY + .005; scene.add(shadow);

// ---------------------------------------------------------------- the reels fan (our own reels' frames)
const NR = 8, reels = [];
for (let i = 0; i < NR; i++) { const g = new THREE.Group(); scene.add(g);
  g.add(new THREE.Mesh(new RoundedBoxGeometry(.62, 1.1, .04, 4, .05), plastic(0xffffff, .3)));
  const f = new THREE.Mesh(new THREE.PlaneGeometry(.58, 1.03), new THREE.MeshBasicMaterial({ toneMapped: false })); f.position.z = .022; g.add(f); g.userData.f = f; reels.push(g); }

// ---------------------------------------------------------------- the skill card
const skill = new THREE.Group(); scene.add(skill);
const skillIn = new THREE.Group(); skill.add(skillIn);
skillIn.add(new THREE.Mesh(new RoundedBoxGeometry(2.2, 1.05, .16, 6, .12), new THREE.MeshPhysicalMaterial({ color: VIOLET, roughness: .18, clearcoat: 1, clearcoatRoughness: .08, metalness: .1 })));
const skillFace = new THREE.Mesh(new THREE.PlaneGeometry(2.1, .95), new THREE.MeshBasicMaterial({ transparent: true, toneMapped: false })); skillFace.position.z = .085; skillIn.add(skillFace);
const skillBack = new THREE.Mesh(new THREE.PlaneGeometry(2.1, .95), new THREE.MeshBasicMaterial({ transparent: true, toneMapped: false })); skillBack.position.z = -.085; skillBack.rotation.y = Math.PI; skillIn.add(skillBack);
const drawSkill = (name, sub) => (g, w, h) => {
  g.fillStyle = "rgba(255,255,255,.18)"; g.beginPath(); g.roundRect(40, 34, 170, 46, 23); g.fill();
  g.fillStyle = "#fff"; g.font = "700 28px Inter"; g.fillText("Claude skill", 62, 66);
  g.font = "700 96px Mono"; g.fillText(name, 40, 220); g.globalAlpha = .8; g.font = "600 40px Inter"; g.fillText(sub, 44, 300); g.globalAlpha = 1;
};
lateMap(skillFace, () => canvasTex(1050, 475, drawSkill("unlimited", "videos, in any style")));
lateMap(skillBack, () => canvasTex(1050, 475, drawSkill("HyperFrames", "free · open source · by HeyGen")));
const badge = new THREE.Group(); scene.add(badge);
badge.add(new THREE.Mesh(new RoundedBoxGeometry(.78, .28, .08, 4, .14), plastic(GOLD, .25)));
const badgeFace = new THREE.Mesh(new THREE.PlaneGeometry(.74, .24), new THREE.MeshBasicMaterial({ transparent: true, toneMapped: false })); badgeFace.position.z = .045; badge.add(badgeFace);
lateMap(badgeFace, () => canvasTex(370, 120, (g, w, h) => { g.fillStyle = "#140a2e"; g.font = "800 58px Inter"; g.textAlign = "center"; g.textBaseline = "middle"; g.fillText("∞ unlimited", w / 2, h / 2 + 3); }));

// ---------------------------------------------------------------- the editor timeline and keyframes
const editor = new THREE.Group(); scene.add(editor);
editor.add(new THREE.Mesh(new RoundedBoxGeometry(2.7, 1.55, .12, 5, .09), plastic(0x120c22, .25)));
const tracksTex = canvasTex(1300, 720, (g) => { g.fillStyle = "#1a1330"; g.fillRect(0, 0, 1300, 720);
  g.fillStyle = "#2a2148"; g.fillRect(0, 0, 1300, 300); g.fillStyle = "#3a2d66"; g.fillRect(30, 30, 760, 240);
  const cs = ["#a75bfc", "#4cc9a6", "#f4a259", "#6516c7", "#ff6b9a", "#7dd3fc"];
  for (let r = 0; r < 6; r++) { g.fillStyle = "#231a3d"; g.fillRect(30, 330 + r * 62, 1240, 48); for (let k = 0; k < 4; k++) { g.fillStyle = cs[(r + k) % 6]; g.fillRect(40 + k * 300 + (r * 37 % 90), 336 + r * 62, 180 + (r * 53 % 80), 36); } } });
const tracks = new THREE.Mesh(new THREE.PlaneGeometry(2.6, 1.44), new THREE.MeshBasicMaterial({ map: tracksTex, toneMapped: false })); tracks.position.z = .062; editor.add(tracks);
const KN = 180;
const diaGeo = new THREE.OctahedronGeometry(.045, 0);
const keys = new THREE.InstancedMesh(diaGeo, new THREE.MeshPhysicalMaterial({ color: GOLD, metalness: .5, roughness: .25, clearcoat: 1 }), KN); scene.add(keys);
const stamp = new THREE.Group(); scene.add(stamp);
stamp.add(new THREE.Mesh(new RoundedBoxGeometry(1.5, .55, .1, 4, .06), plastic(RED, .3)));
const stampFace = new THREE.Mesh(new THREE.PlaneGeometry(1.42, .48), new THREE.MeshBasicMaterial({ transparent: true, toneMapped: false })); stampFace.position.z = .055; stamp.add(stampFace);
lateMap(stampFace, () => canvasTex(710, 240, (g, w, h) => { g.strokeStyle = "#fff"; g.lineWidth = 10; g.strokeRect(14, 14, w - 28, h - 28); g.fillStyle = "#fff"; g.font = "800 150px Mont"; g.textAlign = "center"; g.textBaseline = "middle"; g.fillText("HARD", w / 2, h / 2 + 8); }));

// ---------------------------------------------------------------- the chat window, the steps, the phone
const chat = new THREE.Group(); scene.add(chat);
chat.add(new THREE.Mesh(new RoundedBoxGeometry(2.5, .82, .1, 5, .1), plastic(0xffffff, .25)));
const chatFace = new THREE.Mesh(new THREE.PlaneGeometry(2.4, .74), new THREE.MeshBasicMaterial({ transparent: true, toneMapped: false })); chatFace.position.z = .055; chat.add(chatFace);
const PROMPT = "make a 3D reel about the 5 best Claude plugins";
const drawChat = (n) => canvasTex(1200, 370, (g) => { g.fillStyle = "#8a8299"; g.font = "700 34px Mono"; g.fillText("Claude", 40, 64);
  g.fillStyle = "#140a2e"; g.font = "700 44px Mono"; const s = PROMPT.slice(0, n); const a = s.slice(0, 26), b = s.slice(26);
  g.fillText(a, 40, 170); g.fillText(b + (n < PROMPT.length ? "|" : ""), 40, 240);
  g.fillStyle = "#6516c7"; g.beginPath(); g.roundRect(1090, 270, 74, 74, 20); g.fill(); g.fillStyle = "#fff"; g.font = "800 46px Inter"; g.fillText("↑", 1112, 324); });
let chatN = -1;
const steps = ["Script", "Scenes", "Captions", "Render"].map((s, i) => { const g = new THREE.Group(); scene.add(g);
  g.add(new THREE.Mesh(new RoundedBoxGeometry(1.05, .26, .07, 4, .08), plastic(0xffffff, .3)));
  const f = new THREE.Mesh(new THREE.PlaneGeometry(1.0, .22), new THREE.MeshBasicMaterial({ transparent: true, toneMapped: false })); f.position.z = .04; g.add(f);
  g.userData.draw = (on) => canvasTex(500, 110, (c) => { c.fillStyle = on ? "#22b35e" : "#e6e0f2"; c.beginPath(); c.arc(56, 55, 34, 0, 7); c.fill();
    if (on) { c.strokeStyle = "#fff"; c.lineWidth = 9; c.lineCap = c.lineJoin = "round"; c.beginPath(); c.moveTo(40, 56); c.lineTo(52, 68); c.lineTo(74, 42); c.stroke(); }
    c.fillStyle = "#140a2e"; c.font = "700 48px Inter"; c.fillText(s, 112, 72); });
  g.userData.f = f; g.userData.on = null; return g; });
const phone = new THREE.Group(); scene.add(phone);
phone.add(new THREE.Mesh(new RoundedBoxGeometry(.98, 1.82, .09, 6, .12), plastic(0x120c22, .2)));
const phoneScreen = new THREE.Mesh(new THREE.PlaneGeometry(.9, 1.6), new THREE.MeshBasicMaterial({ toneMapped: false })); phoneScreen.position.z = .047; phone.add(phoneScreen);
const seqTex = [];
// the editing app that gets struck out
const appTile = new THREE.Group(); scene.add(appTile);
const PN = 12, pieces = [];
for (let i = 0; i < PN; i++) { const m = new THREE.Mesh(new RoundedBoxGeometry(.42, .36, .06, 2, .03), plastic([0xffffff, 0xefe9fb, 0xe6dcff][i % 3], .3));
  m.userData.home = V(-.84 + (i % 4) * .56, .38 - Math.floor(i / 4) * .38, 0); appTile.add(m); pieces.push(m); }
const appFace = new THREE.Mesh(new THREE.PlaneGeometry(2.2, 1.1), new THREE.MeshBasicMaterial({ transparent: true, toneMapped: false })); appFace.position.z = .04; appTile.add(appFace);
lateMap(appFace, () => canvasTex(1100, 550, (g) => { g.fillStyle = "#140a2e"; g.font = "800 64px Inter"; g.fillText("Editing app", 60, 110);
  const cs = ["#a75bfc", "#4cc9a6", "#f4a259"]; for (let r = 0; r < 3; r++) for (let k = 0; k < 3; k++) { g.fillStyle = cs[(r + k) % 3]; g.fillRect(60 + k * 330 + r * 30, 200 + r * 100, 260, 60); } }));
const slash = new THREE.Mesh(new THREE.BoxGeometry(2.6, .12, .05), plastic(RED, .3)); slash.rotation.z = -.38; slash.position.z = .1; appTile.add(slash);
// CTA mark
const markG = new THREE.Group(); scene.add(markG);
markG.add(new THREE.Mesh(new RoundedBoxGeometry(.9, .9, .16, 6, .16), plastic(INK, .25)));
const markFace = new THREE.Mesh(new THREE.PlaneGeometry(.66, .66), new THREE.MeshBasicMaterial({ transparent: true, toneMapped: false })); markFace.position.z = .085; markG.add(markFace);

// ---------------------------------------------------------------- per frame
function renderAt(t) {
  const shake = Math.max(0, 1 - (t - T.itis) * 6) * (t >= T.itis ? 1 : 0) * .05;
  const camZ = 10.2 - easeIO(win(t, T.b4 - .2, T.b4 + .5)) * .3 + easeIO(win(t, T.b6 - .3, T.b6 + .4)) * .6, yaw = Math.sin(t * .31) * .05;
  camera.position.set(Math.sin(yaw) * camZ + Math.sin(t * 60) * shake, .55 + Math.sin(t * .23) * .05 + Math.cos(t * 53) * shake, Math.cos(yaw) * camZ); camera.lookAt(0, .25, 0); camera.updateMatrixWorld(true);

  // ------------------------------------------------ reels fan: hook, any style (shuffle), and behind the CTA
  const aF = Math.max(life(t, -1, T.b1), life(t, T.b6, 999));
  const spread = easeIO(win(t, .05, .7)) * (1 - easeIO(win(t, T.b1 - .5, T.b1))) + easeIO(win(t, T.b6, T.b6 + .7));
  const shuffle = easeIO(win(t, T.style - .2, T.style + .6));
  reels.forEach((g, i) => { g.visible = aF > .01; const k = (i - (NR - 1) / 2), a = k * .2 * spread + Math.sin(shuffle * Math.PI) * .25 * (i % 2 ? 1 : -1);
    g.position.set(Math.sin(a) * 2.2 * spread, .85 + Math.cos(a) * .4 * spread - .4 + (t >= T.b6 ? -1.05 : 0), -.4 - Math.abs(k) * .05);
    g.rotation.set(0, -a * .6, -a * .9); S(g, aF * (.8 + .2 * back(win(t, .05 + i * .04, .5 + i * .04))));
    const img = D.reels.length ? (i + (t > T.style ? NR : 0)) % D.reels.length : 0; if (reelTex[img] && g.userData.f.material.map !== reelTex[img]) { g.userData.f.material.map = reelTex[img]; g.userData.f.material.needsUpdate = true; } });

  // ------------------------------------------------ skill card: hook, then flips to HyperFrames
  const aS = Math.max(life(t, -1, T.b1), life(t, T.b3, T.b4 + .2));
  skill.visible = aS > .01; skill.position.set(0, (t < T.b3 ? .15 : .55) + Math.sin(t * 1.4) * .04, .5); S(skill, aS * back(win(t, 0, .4)) * (t < T.b3 ? 1 : back(win(t, T.b3, T.b3 + .5))));
  const flip = easeIO(win(t, T.hyper - .45, T.hyper + .15));
  skillIn.rotation.set(Math.sin(t * .9) * .05, (t >= T.b3 ? Math.PI * flip : 0) + Math.sin(t * .7) * .12, 0);
  const aB = life(t, T.unl - .1, T.b1) ; badge.visible = aB > .01; badge.position.set(.85, .78 + Math.sin(t * 2) * .04, .75); S(badge, back(win(t, T.unl - .1, T.unl + .3)) * aB); badge.rotation.set(0, Math.sin(t * 1.3) * .25, -.12);
  project(skill, V(0, -.78, 0), $("lblStars"), life(t, T.hyper + .3, T.b4 + .2));

  // ------------------------------------------------ editor + keyframes + HARD
  const aE = life(t, T.b1, T.b2 + .35);
  editor.visible = aE > .01; editor.position.set(0, .5, 0); S(editor, aE * back(win(t, T.b1, T.b1 + .5))); editor.rotation.set(-.12, Math.sin(t * .6) * .08, 0);
  const pile = easeIO(win(t, T.b2 + .1, T.b2 + 1.0));
  for (let i = 0; i < KN; i++) { const appear = win(t, T.b1 + .3 + (i / KN) * 2.0, T.b1 + .5 + (i / KN) * 2.0);
    const ex = (rnd(i) - .5) * 2.4, ey = .5 - .3 + (rnd(i, 2) - .5) * .9 + (i % 6) * -.08, ez = .1;
    const a = rnd(i, 3) * 6.283, r = Math.sqrt(rnd(i, 4)) * .55, h = (1 - r / .55) * .5;
    const px = lerp(ex, Math.cos(a) * r, pile), py = lerp(ey, FY + .05 + h * rnd(i, 5) + .03, pile), pz = lerp(ez, .6 + Math.sin(a) * r * .6, pile);
    const on = (t < T.b3 + .3) && appear > 0;
    m4.compose(V(px, py, pz), q.setFromEuler(new THREE.Euler(t * 2 + i, t * 3 + i, 0)), sc.setScalar(on ? back(appear) * (1 - win(t, T.b3, T.b3 + .3)) * 1.1 : 0)); keys.setMatrixAt(i, m4); }
  keys.instanceMatrix.needsUpdate = true;
  const aH = life(t, T.itis - .1, T.b2 + .2); stamp.visible = aH > .01; stamp.position.set(0, .55, .9); stamp.rotation.set(0, 0, -.14);
  S(stamp, aH * lerp(2.2, 1, ease(win(t, T.itis - .1, T.itis + .12))));
  project(null, V(0, .75, .3), $("lbl500"), life(t, T.b2 + .2, T.b3));

  // ------------------------------------------------ ask: chat, steps, phone
  const aC = life(t, T.b4, T.b5 + .1);
  chat.visible = aC > .01; chat.position.set(0, 1.1, .2); S(chat, aC * back(win(t, T.b4, T.b4 + .45))); chat.rotation.set(-.05, Math.sin(t * .7) * .06, 0);
  const n = Math.round(win(t, T.b4 + .2, T.ask + 1.0) * PROMPT.length);
  if (n !== chatN && chat.visible) { chatN = n; chatFace.material.map = drawChat(n); chatFace.material.needsUpdate = true; }
  const stepT = [T.s1, T.s2, T.s3, T.s4];
  steps.forEach((g, i) => { const a = life(t, T.whole - .3 + i * .08, T.b5 + .1); g.visible = a > .01;
    g.position.set(-.72, .35 - i * .34, .4); S(g, back(win(t, T.whole - .3 + i * .08, T.whole + .1 + i * .08)) * a);
    const on = t >= stepT[i]; if (on !== g.userData.on && g.visible) { g.userData.on = on; g.userData.f.material.map = g.userData.draw(on); g.userData.f.material.needsUpdate = true; } });
  const aP = Math.max(life(t, T.whole - .2, T.b6), 0);
  phone.visible = aP > .01; phone.position.set(.72, -.05, .35); S(phone, aP * back(win(t, T.whole - .2, T.whole + .3))); phone.rotation.set(-.05, -.25 + Math.sin(t * .8) * .06, 0);
  if (seqTex.length) { const fi = Math.floor(((t - T.whole) * 15) % seqTex.length + seqTex.length) % seqTex.length; phoneScreen.material.map = seqTex[fi]; phoneScreen.material.needsUpdate = true; }

  // ------------------------------------------------ no editing: struck out, then it shatters
  const aA = life(t, T.b5 - .1, T.chat + .9);
  appTile.visible = aA > .01; appTile.position.set(-.45, .95, .6); appTile.rotation.set(-.05, .1, 0); S(appTile, aA * back(win(t, T.b5 - .1, T.b5 + .3)) * .62);
  slash.scale.set(Math.max(.001, ease(win(t, T.b5 + .35, T.b5 + .6))), 1, 1);
  const boom = win(t, T.chat - .1, T.chat + .8);
  pieces.forEach((m, i) => { const h = m.userData.home; m.position.set(h.x + (rnd(i) - .5) * 4 * boom, h.y - boom * boom * 3 + (rnd(i, 2)) * 1.5 * boom, h.z + rnd(i, 3) * 2 * boom); m.rotation.set(boom * rnd(i) * 6, boom * rnd(i, 2) * 6, 0); });
  appFace.material.opacity = 1 - win(t, T.chat - .1, T.chat + .1); slash.visible = boom < .05;
  project(null, V(-.45, .2, .6), $("lblChat"), life(t, T.chat, T.b6));

  // ------------------------------------------------ CTA mark
  const aM = life(t, T.b6, 999); markG.visible = aM > .01; markG.position.set(0, -.55, .5); S(markG, back(win(t, T.kw + .2, T.kw + .7)) * aM); markG.rotation.y = Math.sin(t * 1.5) * .5;
  shadow.material.opacity = .8;
  renderer.render(scene, camera);
}

const loader = new THREE.TextureLoader();
const reelTex = [];
const ready = (async () => {
  try { await Promise.all(["700 40px Inter", "600 40px Inter", "800 40px Mont", "700 40px Mono", "800 40px Inter"].map((f) => document.fonts.load(f))); } catch (e) { /* fallback */ }
  for (const [m, fn] of LATE) { m.material.map = fn(); m.material.needsUpdate = true; }
  const imgs = await Promise.all(D.reels.map((s) => loader.loadAsync(s))); imgs.forEach((tx, i) => { tx.colorSpace = THREE.SRGBColorSpace; reelTex[i] = tx; });
  const seq = await Promise.all(D.seq.map((s) => loader.loadAsync(s))); seq.forEach((tx, i) => { tx.colorSpace = THREE.SRGBColorSpace; seqTex[i] = tx; });
  const mk = await loader.loadAsync("assets/img/logo-mark.svg"); mk.colorSpace = THREE.SRGBColorSpace; markFace.material.map = mk;
  steps.forEach((g) => { g.userData.f.material.map = g.userData.draw(false); });
  renderer.compile(scene, camera); renderAt(window.__hfThreeTime || 0);
})();
window.__hf = window.__hf || {}; window.__hf.buildReady = window.__hf.buildReady || {};
window.__hf.buildReady["scene"] = ready;
window.addEventListener("hf-seek", (e) => renderAt(e.detail.time));
