
// ================================================================ AFTERDARK BLOCKS: the shared blocky kit
// Chunky toy figures built from rounded blocks (no knees, no elbows), faces drawn on a decal so they stay simple and
// friendly, glossy plastic sets, night looks, cameras, and a security-camera feed (a second camera rendered into a
// texture and shown on a screen, so a figure can exist only "on camera").
const D2R = Math.PI / 180, DS = THREE.DoubleSide;
const W3 = new THREE.Vector3();
const GEO = {};
const rbg = (w, h, d, r) => GEO[`${w}|${h}|${d}|${r}`] ??= new RoundedBoxGeometry(w, h, d, 3, Math.min(r, w / 2 - .001, h / 2 - .001, d / 2 - .001));
const MAT = {};
const pm = (c, o = {}) => { if (c && c.isMaterial) return c; const k = c + JSON.stringify(o); return MAT[k] ??= new THREE.MeshStandardMaterial({ color: c, roughness: .42, metalness: 0, ...o }); };
const rb = (w, h, d, r, c, x, y, z, parent = WORLD, cast = true) => { const o = new THREE.Mesh(rbg(w, h, d, r), pm(c)); o.position.set(x, y, z); o.castShadow = cast; o.receiveShadow = true; parent.add(o); return o; };
const bx = (w, h, d, c, x, y, z, parent = WORLD, cast = true) => { const o = new THREE.Mesh(GEO[`b${w}|${h}|${d}`] ??= new THREE.BoxGeometry(w, h, d), pm(c)); o.position.set(x, y, z); o.castShadow = cast; o.receiveShadow = true; parent.add(o); return o; };
const em = (c, k = 1, o = {}) => new THREE.MeshStandardMaterial({ color: 0x000000, emissive: c, emissiveIntensity: k, roughness: .6, ...o });
const grp = (parent = WORLD, x = 0, y = 0, z = 0, ry = 0) => { const g = new THREE.Group(); g.position.set(x, y, z); g.rotation.y = ry; parent.add(g); return g; };

// ---------------------------------------------------------------- faces: eyes | brows | mouth | look, drawn once per combination
const FACE_C = {};
function faceTex(key) {
  if (FACE_C[key]) return FACE_C[key];
  const [e, b, m, lk] = key.split("|"); const L = +lk || 0;
  return (FACE_C[key] = pix(256, 256, (g) => {
    const ink = "#1b1722";
    const ell = (x, y, rx, ry) => { g.beginPath(); g.ellipse(x, y, rx, ry, 0, 0, Math.PI * 2); };
    g.lineCap = "round"; g.lineJoin = "round";
    g.fillStyle = "rgba(238,112,124,.30)"; for (const s of [-1, 1]) { ell(128 + s * 72, 170, 21, 12); g.fill(); }
    for (const s of [-1, 1]) {
      const x = 128 + s * 44 + L * 8, y = 120;
      if (e === "closed") { g.strokeStyle = ink; g.lineWidth = 8; g.beginPath(); g.arc(x, y - 8, 15, .2 * Math.PI, .8 * Math.PI); g.stroke(); }
      else if (e === "happy") { g.strokeStyle = ink; g.lineWidth = 8; g.beginPath(); g.arc(x, y + 8, 15, 1.2 * Math.PI, 1.8 * Math.PI); g.stroke(); }
      else if (e === "wide") { g.fillStyle = "#fbf8f0"; ell(x, y, 21, 26); g.fill(); g.strokeStyle = ink; g.lineWidth = 3; g.stroke(); g.fillStyle = ink; ell(x + L * 5, y + 3, 11, 14); g.fill(); g.fillStyle = "#fff"; ell(x + L * 5 + 4, y - 3, 4.5, 4.5); g.fill(); }
      else { g.fillStyle = ink; ell(x, y, 14, 21); g.fill(); g.fillStyle = "#fff"; ell(x + 4, y - 8, 5.5, 6.5); g.fill(); }
      g.strokeStyle = ink; g.lineWidth = 7; g.beginPath();
      const bx0 = 128 + s * 44;
      if (b === "worry") { g.moveTo(bx0 - s * 15, 72); g.lineTo(bx0 + s * 15, 82); }
      else if (b === "up") { g.moveTo(bx0 - 14, 72); g.quadraticCurveTo(bx0, 64, bx0 + 14, 72); }
      else if (b === "down") { g.moveTo(bx0 - s * 15, 86); g.lineTo(bx0 + s * 15, 79); }
      else { g.moveTo(bx0 - 14, 84); g.quadraticCurveTo(bx0, 78, bx0 + 14, 84); }
      g.stroke();
    }
    g.fillStyle = ink; g.strokeStyle = ink; g.lineWidth = 8;
    if (m === "smile") { g.beginPath(); g.arc(128, 166, 22, .22 * Math.PI, .78 * Math.PI); g.stroke(); }
    else if (m === "grin") { g.beginPath(); g.arc(128, 168, 24, 0, Math.PI); g.closePath(); g.fill(); g.fillStyle = "#e0626c"; g.beginPath(); g.arc(128, 182, 11, Math.PI, 0); g.fill(); }
    else if (m === "flat") { g.beginPath(); g.moveTo(116, 186); g.lineTo(140, 186); g.stroke(); }
    else if (m === "o") { ell(128, 188, 10, 13); g.fill(); }
    else if (m === "O") { ell(128, 190, 16, 21); g.fill(); g.fillStyle = "#c95560"; ell(128, 200, 9, 7); g.fill(); }
    else if (m === "wavy") { g.lineWidth = 6; g.beginPath(); g.moveTo(112, 188); g.quadraticCurveTo(120, 180, 128, 188); g.quadraticCurveTo(136, 196, 144, 188); g.stroke(); }
    else if (m === "talk") { g.beginPath(); g.ellipse(128, 182, 16, 11, 0, 0, Math.PI * 2); g.fill(); g.fillStyle = "#c95560"; ell(128, 188, 8, 4); g.fill(); }
  }));
}

// ---------------------------------------------------------------- the figure
const LEG = .8, TOR = .86, TW = .92, TD = .46, AW = .37, HW = .66, HH = .62, HD = .6;
const FIG = [];
function makeBlock(sp = {}) {
  const base = grp(WORLD), tilt = grp(base), body = grp(tilt);
  const cast = sp.cast !== false;
  const P = (w, h, d, r, c, parent, x, y, z) => { const o = rb(w, h, d, r, c, x, y, z, parent, cast); o.frustumCulled = false; return o; };
  const hips = grp(body, 0, LEG, 0);
  const torso = grp(hips);
  const top = sp.top ?? 0x3f8fd8, pants = sp.pants ?? 0x3b4256, skin = sp.skin ?? 0xf2c9a0, shoe = sp.shoe ?? 0x2a2a30;
  P(TW, TOR, TD, .07, top, torso, 0, TOR / 2, 0);
  if (sp.hood) {                                           // a hoodie: pocket, strings, the hood (down on the shoulders, or up)
    P(.62, .22, .04, .02, sp.hoodC ?? top, torso, 0, .2, TD / 2 + .01);
    for (const s of [-1, 1]) P(.035, .26, .03, .012, 0xf4f1ea, torso, s * .1, TOR - .17, TD / 2 + .015);
    if (!sp.hoodUp) P(.74, .26, .3, .1, sp.hoodC ?? top, torso, 0, TOR + .04, -.17);
  }
  if (sp.vest) { P(TW + .03, TOR - .12, .06, .03, sp.vest, torso, 0, TOR / 2 - .04, TD / 2 + .005); P(.22, .1, .02, .01, 0xf6f3ea, torso, -.22, TOR - .28, TD / 2 + .04); }
  if (sp.stripe) P(TW + .01, .1, TD + .01, .02, sp.stripe, torso, 0, TOR * .55, 0);
  if (sp.shirt) P(.34, TOR - .16, .03, .012, sp.shirt, torso, 0, TOR / 2 + .08, TD / 2 + .004);          // a suit: the shirt front, a tie, lapels
  if (sp.tie) { P(.11, .08, .035, .015, sp.tie, torso, 0, TOR - .1, TD / 2 + .022); P(.09, TOR * .55, .03, .012, sp.tie, torso, 0, TOR * .5, TD / 2 + .02); }
  if (sp.lapel) for (const s of [-1, 1]) P(.13, TOR * .5, .03, .012, sp.lapel, torso, s * .21, TOR * .66, TD / 2 + .014).rotation.z = s * .3;
  if (sp.badge) P(.12, .07, .02, .01, sp.badge, torso, -.26, TOR - .24, TD / 2 + .015);
  if (sp.coat) P(TW + .06, TOR + .62, TD + .06, .06, sp.coat, torso, 0, TOR / 2 - .31, 0);
  if (sp.dress) P(TW + .06, .34, TD + .08, .06, sp.dress, torso, 0, -.08, 0);
  const neck = grp(torso, 0, TOR + .02, 0);
  const head = grp(neck); head.rotation.order = "YXZ";
  const hm = P(HW, HH, HD, .12, skin, head, 0, HH / 2, 0);
  const faceMat = new THREE.MeshStandardMaterial({ map: faceTex("open|n|smile|0"), transparent: true, depthWrite: false, roughness: .55, polygonOffset: true, polygonOffsetFactor: -2 });
  const fcp = new THREE.Mesh(GEO.face ??= new THREE.PlaneGeometry(.58, .58), faceMat); fcp.position.set(0, HH / 2, HD / 2 + .003); fcp.frustumCulled = false; head.add(fcp);
  const hc = pm(sp.hairC ?? 0x3a2618, { roughness: .78 }), hs = sp.hair ?? "short";
  if (hs !== "none" && !sp.hoodUp) {
    P(HW + .06, .17, HD + .06, .07, hc, head, 0, HH + .02, -.005);                     // the cap of hair
    P(HW + .06, HH * .62, .16, .06, hc, head, 0, HH * .62, -HD / 2 - .03);             // the back
    if (hs === "short" || hs === "bun") P(HW + .04, .12, .14, .05, hc, head, .04, HH - .02, HD / 2 - .02).rotation.z = -.08;   // a fringe, above the brows
    if (hs === "long") { P(HW + .1, HH + .34, .17, .07, hc, head, 0, HH * .3, -HD / 2 - .04); for (const s of [-1, 1]) P(.11, HH + .1, .5, .05, hc, head, s * (HW / 2 + .045), HH * .42, -.04); P(HW + .04, .12, .14, .05, hc, head, 0, HH - .03, HD / 2 - .03); }
    if (hs === "bun") P(.3, .26, .28, .1, hc, head, 0, HH + .16, -.16);
  }
  if (sp.hoodUp) { P(HW + .14, HH + .14, HD + .1, .14, sp.hoodC ?? top, head, 0, HH / 2 + .05, -.06); }
  if (sp.hat) { P(.92, .05, .9, .02, sp.hat, head, 0, HH + .03, 0); P(HW + .02, .28, HD + .02, .06, sp.hat, head, 0, HH + .18, 0); }
  if (sp.pcap) { P(HW + .12, .15, HD + .12, .06, sp.pcap, head, 0, HH + .1, -.01); P(HW + .02, .05, .26, .02, 0x141418, head, 0, HH + .03, HD / 2 + .08); P(.14, .07, .02, .01, 0xe2be55, head, 0, HH + .1, HD / 2 + .07); }   // a pilot's peaked cap
  if (sp.pill) { P(.42, .15, .34, .07, sp.pill, head, .08, HH + .14, .02).rotation.z = -.12; }             // a flight attendant's little hat
  const arm = [], leg = [];
  for (let k = 0; k < 2; k++) {
    const s = k ? 1 : -1;
    const a = grp(torso, s * (TW / 2 + AW / 2 + .012), TOR - .1, 0); arm.push(a);
    P(AW, .5, AW + .02, .06, sp.sleeve ?? (sp.coat ?? top), a, 0, -.15, 0);
    P(AW - .02, .32, AW, .07, skin, a, 0, -.55, 0);
    const l = grp(hips, s * .235, 0, 0); leg.push(l);
    P(.44, LEG - .12, .44, .06, pants, l, 0, -(LEG - .12) / 2 + .02, 0);
    P(.46, .17, .52, .06, shoe, l, 0, -LEG + .085, .03);
    if (sp.slippers) P(.22, .14, .14, .06, 0xffd2e4, l, 0, -LEG + .17, .22);
  }
  const F = { sp, base, tilt, body, hips, torso, neck, head, faceMat, arm, leg, seed: sp.seed ?? FIG.length + 1, sc: sp.scale ?? 1, face: "" };
  FIG.push(F);
  return F;
}

const poseB = (o = {}) => ({ x: 0, y: 0, z: 0, ry: 0, lean: 0, tw: 0, hy: 0, hp: 0, hr: 0, a: [[0, .04], [0, .04]], l: [0, 0], ...o });
function applyB(F, p) {
  F.base.position.set(p.x, p.y + (p.abs ? 0 : GY(p.x, p.z)), p.z); F.base.rotation.y = p.ry; F.base.scale.setScalar(F.sc);
  F.torso.rotation.set(p.lean, p.tw, 0); F.head.rotation.set(p.hp, p.hy, p.hr);
  for (let k = 0; k < 2; k++) { F.arm[k].rotation.set(-p.a[k][0], 0, (k ? 1 : -1) * p.a[k][1]); F.leg[k].rotation.x = -p.l[k]; }
}
const blinkB = (seed, t) => { const p = 2.9 + hash(seed) * 2.1, u = (t + hash(seed * 3) * 7) % p; return u < .14; };
function faceB(F, f = {}) {           // e: open | wide | closed | happy, b: n | up | worry | down, m: smile | grin | flat | o | O | wavy | talk, look: -1..1
  let e = f.e || "open";
  if ((e === "open" || e === "wide") && !f.noBlink && blinkB(F.seed, NOW)) e = "closed";
  let m = f.m || "smile";
  if (f.talk) m = Math.sin(NOW * 19 + F.seed) > -.1 ? "talk" : (f.m || "flat");
  const k = `${e}|${f.b || "n"}|${m}|${Math.round(f.look || 0)}`;
  if (k !== F.face) { F.faceMat.map = faceTex(k); F.faceMat.needsUpdate = true; F.face = k; }
}
const showB = (F, v) => (F.base.visible = v);
const walkB = (ph, amp = .55, run = 0) => {
  const s = Math.sin(ph), A = amp * (1 + run * .7);
  return { a: [[-s * A, .05 + run * .08], [s * A, .05 + run * .08]], l: [s * amp * (1 + run * .5), -s * amp * (1 + run * .5)], lean: .03 + run * .2, bob: Math.abs(Math.cos(ph)) * .05 * (1 + run) };
};
function walkTo(F, pts, u, t, o = {}) {        // walk (or run) along a polyline at fraction u, facing the way it goes
  const n = pts.length - 1, f = clamp(u) * n, i = Math.min(n - 1, Math.floor(f)), w = f - i;
  const x = lerp(pts[i][0], pts[i + 1][0], w), z = lerp(pts[i][1], pts[i + 1][1], w);
  const ry = o.ry ?? face(pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1]);
  const moving = u > 0 && u < 1;
  const wk = walkB(t * (o.run ? 13 : 8.5) + F.seed, moving ? (o.amp ?? .5) : 0, o.run ? 1 : 0);
  applyB(F, poseB({ x, y: (o.y ?? 0) + wk.bob, z, ry, lean: wk.lean, a: wk.a, l: wk.l, hy: o.hy ?? 0, hp: o.hp ?? 0 }));
  return { x, z, ry };
}
function standB(F, x, z, ry, t, o = {}) {      // standing, breathing a little
  const br = Math.sin(t * 2.1 + F.seed) * .5 + .5;
  applyB(F, poseB({ x, z, ry, y: o.y ?? 0, lean: o.lean ?? 0, hy: o.hy ?? 0, hp: o.hp ?? 0, hr: o.hr ?? 0, abs: o.abs,
    a: o.a ?? [[.04 + br * .03, .06 + br * .02], [.04 + br * .03, .06 + br * .02]], l: o.l ?? [0, 0] }));
  F.body.position.y = br * .012;
}
function sitB(F, x, z, ry, seat, o = {}) {      // sitting on a seat of height `seat`: legs straight out, the blocky way
  applyB(F, poseB({ x, z, ry, y: seat + .22 - LEG, abs: true, lean: o.lean ?? -.05, hy: o.hy ?? 0, hp: o.hp ?? 0, a: o.a ?? [[.5, .06], [.5, .06]], l: [Math.PI / 2, Math.PI / 2] }));
}

// ---------------------------------------------------------------- canvas textures (lazy, after the fonts load)
const TXC = {};
function txt(key, w, h, draw) { return TXC[key] ??= pix(w, h, draw); }
function signTex(text, o = {}) {
  return txt(`s|${text}|${JSON.stringify(o)}`, o.w ?? 512, o.h ?? 256, (g, w, h) => {
    if (o.bg) { g.fillStyle = o.bg; g.fillRect(0, 0, w, h); }
    g.fillStyle = o.fg ?? "#fff"; g.textAlign = "center"; g.textBaseline = "middle";
    g.font = o.font ?? FONT(800, o.size ?? 150);
    if (o.glow) { g.shadowColor = o.glow; g.shadowBlur = 24; }
    const ls = String(text).split("\n"); ls.forEach((l, i) => g.fillText(l, w / 2, h / 2 + (i - (ls.length - 1) / 2) * (o.size ?? 150) * 1.05));
  });
}
function setMap(m, tex) { if (m.map !== tex) { m.map = tex; m.needsUpdate = true; } }
function setEm(m, tex) { if (m.emissiveMap !== tex) { m.emissiveMap = tex; m.needsUpdate = true; } }

// ---------------------------------------------------------------- a phone and its message screen
const PHONE = grp(WORLD);
const phoneScr = new THREE.MeshStandardMaterial({ color: 0x000000, emissive: 0xffffff, emissiveIntensity: 1.15, roughness: 1 });
rb(.62, 1.24, .08, .07, 0x1c1c22, 0, 0, 0, PHONE);
{ const s = new THREE.Mesh(new THREE.PlaneGeometry(.56, 1.16), phoneScr); s.position.z = .041; PHONE.add(s); }
PHONE.traverse((o) => (o.frustumCulled = false)); PHONE.visible = false;
function chatTex(contact, msgs, o = {}) {     // msgs: [[text, mine?], ...]; o.typing shows dots; o.time shows the clock
  return txt(`c|${contact}|${JSON.stringify(msgs)}|${JSON.stringify(o)}`, 540, 1120, (g, w, h) => {
    const gr = g.createLinearGradient(0, 0, 0, h); gr.addColorStop(0, "#15161e"); gr.addColorStop(1, "#0d0e14"); g.fillStyle = gr; g.fillRect(0, 0, w, h);
    g.fillStyle = "#c9ccd8"; g.font = FONT(700, 28); g.textAlign = "center"; g.fillText(o.time ?? "3:12", w / 2, 50);
    g.fillStyle = "#2a2c38"; g.fillRect(0, 74, w, 140);
    g.fillStyle = o.avatar ?? "#8a7ae0"; g.beginPath(); g.arc(w / 2, 124, 34, 0, 7); g.fill();
    g.fillStyle = "#fff"; g.font = FONT(800, 34); g.fillText(contact[0], w / 2, 136);
    g.fillStyle = "#e8eaf2"; g.font = FONT(700, 30); g.fillText(contact, w / 2, 196);
    let y = 270; g.textAlign = "left";
    for (const [t0, mine] of msgs) {
      g.font = FONT(700, 40); const words = t0.split(" "), ls = []; let cur = "";
      for (const wd of words) { const tt = cur ? cur + " " + wd : wd; if (g.measureText(tt).width > 360) { ls.push(cur); cur = wd; } else cur = tt; }
      ls.push(cur);
      const bw = Math.max(...ls.map((l) => g.measureText(l).width)) + 48, bh = ls.length * 50 + 30, x = mine ? w - 24 - bw : 24;
      g.fillStyle = mine ? "#3f7cf0" : "#30323f"; g.beginPath(); g.roundRect(x, y, bw, bh, 26); g.fill();
      g.fillStyle = "#fff"; ls.forEach((l, i) => g.fillText(l, x + 24, y + 54 + i * 50));
      y += bh + 22;
    }
    if (o.typing) { g.fillStyle = "#30323f"; g.beginPath(); g.roundRect(24, y, 120, 64, 30); g.fill(); g.fillStyle = "#9a9cac"; for (let i = 0; i < 3; i++) { g.beginPath(); g.arc(54 + i * 30, y + 32, 9, 0, 7); g.fill(); } }
  });
}

// ---------------------------------------------------------------- security-camera feed: a second camera into a texture, shown with scanlines
const FEED_W = 512, FEED_H = 384;
const feedRT = new THREE.WebGLRenderTarget(FEED_W, FEED_H, { type: THREE.UnsignedByteType });
const feedCam = new THREE.PerspectiveCamera(70, FEED_W / FEED_H, .05, 120);
const feedU = { tFeed: { value: feedRT.texture }, uT: { value: 0 }, uOn: { value: 1 }, uStatic: { value: 0 }, uTint: { value: new THREE.Color(0xbfe8c8) } };
const feedMat = new THREE.ShaderMaterial({
  uniforms: feedU, vertexShader: "varying vec2 vUv; void main(){ vUv = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.); }",
  fragmentShader: `uniform sampler2D tFeed; uniform float uT, uOn, uStatic; uniform vec3 uTint; varying vec2 vUv;
    float h(vec2 p){ return fract(sin(dot(p, vec2(12.9898, 78.233))) * 43758.5453); }
    void main(){
      vec2 uv = vUv; uv.x += (h(vec2(floor(uv.y * 90.), floor(uT * 24.))) - .5) * .004;
      vec3 c = texture2D(tFeed, uv).rgb; float g = dot(c, vec3(.3, .59, .11));
      g = pow(g, .8) * 1.25 + .03;
      float sl = .82 + .18 * sin(uv.y * 384. * 3.14159);
      float n = h(uv * 512. + floor(uT * 24.) * 3.1);
      vec3 col = uTint * g * sl + (n - .5) * .09;
      col = mix(col, vec3(n), uStatic);
      vec2 q = uv - .5; col *= 1. - dot(q, q) * 1.3;
      gl_FragColor = vec4(col * uOn, 1.);
    }`,
});
function renderFeed(prepare, restore) {            // call at the end of a shot: draws the feed camera's view into feedRT
  prepare && prepare();
  scene.updateMatrixWorld(true);
  const fogWas = scene.fog; renderer.setRenderTarget(feedRT); renderer.render(scene, feedCam); renderer.setRenderTarget(null); scene.fog = fogWas;
  restore && restore();
}
function feedStamp(text) { return txt(`f|${text}`, 512, 64, (g, w, h) => { g.fillStyle = "rgba(220,255,230,.9)"; g.font = MONO(28); g.textBaseline = "middle"; g.fillText(text, 30, h / 2); g.fillStyle = "#ff4040"; g.beginPath(); g.arc(w - 30, h / 2, 10, 0, 7); g.fill(); }); }

// ---------------------------------------------------------------- props shared by the stories
function doorB(parent, x, y, z, ry, c, o = {}) {      // a door that swings (open 0..1) on its left hinge, with a frame and a knob
  const g = grp(parent, x, y, z, ry);
  const fc = o.frame ?? 0xf1ece0;
  bx(.14, 2.6, .22, fc, -.68, 1.3, 0, g); bx(.14, 2.6, .22, fc, .68, 1.3, 0, g); bx(1.5, .14, .22, fc, 0, 2.62, 0, g);
  const hinge = grp(g, -.6, 0, 0);
  const leaf = rb(1.2, 2.5, .1, .03, c, .6, 1.25, 0, hinge);
  rb(.9, .9, .03, .02, o.panel ?? c, .6, 1.75, .055, hinge, false); rb(.9, .9, .03, .02, o.panel ?? c, .6, .7, .055, hinge, false);
  const knob = rb(.1, .1, .12, .04, 0xd8b45a, 1.06, 1.15, .1, hinge);
  g.userData = { hinge, leaf, knob };
  return g;
}
const swing = (d, k) => (d.userData.hinge.rotation.y = -k * 1.6);
function lampB(parent, x, y, z, c = 0xf2e6c8) {         // a table lamp: base, stem, a glowing shade
  const g = grp(parent, x, y, z);
  rb(.3, .08, .3, .03, 0x6a5a4a, 0, .04, 0, g); bx(.05, .4, .05, 0x6a5a4a, 0, .28, 0, g);
  const shade = new THREE.Mesh(new THREE.CylinderGeometry(.16, .26, .3, 16, 1, true), new THREE.MeshStandardMaterial({ color: c, emissive: 0xffc070, emissiveIntensity: 1.2, side: DS, roughness: .8 }));
  shade.position.y = .55; g.add(shade); g.userData.shade = shade;
  return g;
}
function windowB(parent, x, y, z, ry, w = 1.6, h = 1.5, o = {}) {   // a night window: a glowing sky panel, a moon, a frame and a sill
  const g = grp(parent, x, y, z, ry);
  const sk = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ map: nightSky, fog: false })); sk.position.z = -.06; g.add(sk);
  const fc = o.frame ?? 0xf4f0e6;
  bx(w + .2, .12, .14, fc, 0, h / 2 + .06, 0, g); bx(w + .3, .1, .3, fc, 0, -h / 2 - .05, .08, g);
  bx(.12, h, .14, fc, -w / 2 - .04, 0, 0, g); bx(.12, h, .14, fc, w / 2 + .04, 0, 0, g); bx(.06, h, .08, fc, 0, 0, 0, g); bx(w, .06, .08, fc, 0, 0, 0, g);
  return g;
}
const nightSky = pix(512, 512, (g, w, h) => {
  const gr = g.createLinearGradient(0, 0, 0, h); gr.addColorStop(0, "#0b1030"); gr.addColorStop(1, "#2a3570"); g.fillStyle = gr; g.fillRect(0, 0, w, h);
  for (let k = 0; k < 90; k++) { g.fillStyle = `rgba(255,255,255,${.3 + hash(k) * .6})`; g.fillRect(hash(k * 3) * w, hash(k * 7) * h * .7, 2, 2); }
  g.fillStyle = "#fff6dc"; g.shadowColor = "#fff2c0"; g.shadowBlur = 40; g.beginPath(); g.arc(w * .7, h * .28, 46, 0, 7); g.fill(); g.shadowBlur = 0;
  g.fillStyle = "#151a3a"; for (let x = 0; x < w; x += 70) { const bh = 80 + hash(x) * 130; g.fillRect(x, h - bh, 64, bh); g.fillStyle = "#ffd27a"; for (let k = 0; k < 6; k++) if (hash(x + k) > .5) g.fillRect(x + 10 + (k % 2) * 26, h - bh + 20 + Math.floor(k / 2) * 34, 14, 16); g.fillStyle = "#151a3a"; }
});
function stripesTex(a, b, n = 8, horiz = false) { return pix(256, 256, (g, w, h) => { g.fillStyle = a; g.fillRect(0, 0, w, h); g.fillStyle = b; for (let i = 0; i < n; i++) horiz ? g.fillRect(0, i * h / n, w, h / n / 2) : g.fillRect(i * w / n, 0, w / n / 2, h); }); }
function checkTex(a, b, n = 8) { return pix(256, 256, (g, w, h) => { for (let i = 0; i < n; i++) for (let j = 0; j < n; j++) { g.fillStyle = (i + j) % 2 ? a : b; g.fillRect(i * w / n, j * h / n, w / n, h / n); } }); }
const rep = (t, x, y) => { const c = t.clone(); c.wrapS = c.wrapT = THREE.RepeatWrapping; c.repeat.set(x, y); c.needsUpdate = true; return c; };
function plane(w, h, mat, x, y, z, rx, ry, parent = WORLD) { const o = new THREE.Mesh(new THREE.PlaneGeometry(w, h), mat); o.position.set(x, y, z); o.rotation.set(rx, ry, 0); o.receiveShadow = true; parent.add(o); return o; }
function roomB(parent, w, d, h, o) {          // floor, ceiling and four walls of a room centred on the group's origin
  const r = { floor: plane(w, d, o.floor, 0, 0, 0, -Math.PI / 2, 0, parent), ceil: plane(w, d, o.ceil ?? pm(0xe8e4dc), 0, h, 0, Math.PI / 2, 0, parent) };
  r.n = plane(w, h, o.wall, 0, h / 2, -d / 2, 0, 0, parent); r.s = plane(w, h, o.wall, 0, h / 2, d / 2, 0, Math.PI, parent);
  r.w = plane(d, h, o.wall, -w / 2, h / 2, 0, 0, Math.PI / 2, parent); r.e = plane(d, h, o.wall, w / 2, h / 2, 0, 0, -Math.PI / 2, parent);
  return r;
}

// ---------------------------------------------------------------- extra practical lights (zeroed each shot)
const PL = [0, 1, 2].map(() => { const l = new THREE.PointLight(0xffc070, 0, 8, 1.3); scene.add(l); return l; });
const pl = (l, x, y, z, k, c = 0xffc070, dist = 8) => { l.position.set(x, y, z); l.intensity = k; l.color.set(c); l.distance = dist; };
const flick = (t, seed = 1, depth = .85) => { const n = hash(Math.floor(t * 14) + seed * 17); return n < .12 ? 1 - depth : n < .18 ? 1 - depth * .5 : 1; };

// ---------------------------------------------------------------- looks
const LOOKS = {};
const G0 = { uSat: 1, uVig: .3, uFlash: 0, uCool: 0, uWarm: 0, uCA: .0005, uCon: 0, uSepia: 0, uGrain: .03, uLift: 0, uDark: 0 };
let SUNDIR = new THREE.Vector3(0, 1, 0);
function look(k) {
  const L = typeof k === "string" ? LOOKS[k] : k;
  scene.fog.color.set(L.fog[0]); scene.fog.near = L.fog[1]; scene.fog.far = L.fog[2];
  sky.visible = !!L.sky;
  if (L.sky) { skyU.uTop.value.set(L.sky[0]); skyU.uMid.value.set(L.sky[1]); skyU.uBot.value.set(L.sky[2]); skyU.uGlow.value = 0; skyU.uStars.value = L.stars || 0; skyU.uHz.value = .4; }
  hemi.color.set(L.hemi[0]); hemi.groundColor.set(L.hemi[1]); hemi.intensity = L.hemi[2];
  sun.color.set(L.sun[0]); sun.intensity = L.sun[1]; SUNDIR.set(...L.sun[2]).normalize();
  for (const k2 in G0) grade.uniforms[k2].value = G0[k2];
  for (const k2 in L.g) grade.uniforms[k2].value = L.g[k2];
  bloom.strength = L.bloom ?? .42; bloom.threshold = L.bth ?? .78;
}

// ---------------------------------------------------------------- cameras
const mix3 = (a, b, k) => a.map((v, i) => lerp(v, b[i], k));
function orbit(tg, dist, yaw, pitch) { const y = yaw * D2R, p = pitch * D2R; return [tg[0] + dist * Math.sin(y) * Math.cos(p), tg[1] + dist * Math.sin(p), tg[2] + dist * Math.cos(y) * Math.cos(p)]; }
const CAMT = new THREE.Vector3();
function setCam(p, tg, fov = 38, t = 0, sh = 0) {
  const s = sh ? [Math.sin(t * 1.7) * .6 + Math.sin(t * 4.3 + 1) * .25, Math.sin(t * 2.1 + 2) * .5 + Math.sin(t * 5.1) * .2, Math.sin(t * 1.3 + 4) * .5].map((v) => v * sh) : [0, 0, 0];
  camera.fov = fov; camera.updateProjectionMatrix();
  camera.position.set(p[0] + s[0], p[1] + s[1], p[2] + s[2]);
  CAMT.set(tg[0] + s[0] * .4, tg[1] + s[1] * .4, tg[2] + s[2] * .4); camera.lookAt(CAMT);
}
function dolly(A, B, u, d, t, sh = 0, e = sm) { const k = e(clamp(u / d)); setCam(mix3(A[0], B[0], k), mix3(A[1], B[1], k), lerp(A[2] ?? 38, B[2] ?? A[2] ?? 38, k), t, sh); }
function faceLight(F, k = 2.2, off = [0, 2.0, 1.6]) {         // a soft key on a face, from the camera side
  F.base.getWorldPosition(W3); V.copy(camera.position).sub(W3).setY(0).normalize();
  fill.position.set(W3.x + V.x * off[2], W3.y + off[1], W3.z + V.z * off[2]); fill.intensity = k; fill.distance = 6;
}
function camShake(t, a, b, amt) { return bump(t, a, b, .05) * amt; }
let SHADOW_EXT = 12;
function baseReset() {
  FIG.forEach((F) => { showB(F, false); F.tilt.rotation.set(0, 0, 0); F.body.position.set(0, 0, 0); F.base.scale.setScalar(F.sc); if (F.base.parent !== WORLD) WORLD.add(F.base); faceB(F, {}); });
  fill.intensity = 0; rim.intensity = 0; lamp.intensity = 0; headL.intensity = 0; poolL.forEach((l) => (l.intensity = 0)); PL.forEach((l) => (l.intensity = 0));
  moonG.visible = false; SHADOW_EXT = 12; GY = () => 0; PHONE.visible = false; PHONE.parent !== WORLD && WORLD.add(PHONE);
  feedU.uStatic.value = 0; feedU.uOn.value = 1; feedU.uT.value = NOW;
}
