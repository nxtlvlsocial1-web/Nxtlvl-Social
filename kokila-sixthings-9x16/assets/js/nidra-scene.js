// Enemy 01 "Nidra": bedroom scene in three looks (A film / B toon / C low-poly).
// Driven by the registered GSAP timeline: window.__nidra = { tl, S }. renderAt(t) is called from `hf-seek`.
import { THREE, RED, mulberry32, glowTexture, canvasTex, makeKit } from "./scene-kit.js";
import { FACE, mixFace } from "./face2d.js";

export function startNidra(style, opt = {}) {
  const { tl, S } = window.__scene || window.__nidra;
  const SHIFT = opt.shift ?? 0, DUR = opt.dur ?? 8; // SHIFT: seconds the composition starts after the 8 s test's time 0
  const K = makeKit(style), { geo, mat, basic, add } = K;
  const W = 1080, H = 1056;
  const canvas = document.getElementById("scene3d");
  const renderer = new THREE.WebGLRenderer({ canvas, alpha: true, antialias: true, preserveDrawingBuffer: true });
  renderer.setPixelRatio(1); renderer.setSize(W, H, false); renderer.setClearColor(0x000000, 0);
  renderer.outputColorSpace = THREE.SRGBColorSpace;
  renderer.toneMapping = K.toon ? THREE.NoToneMapping : THREE.ACESFilmicToneMapping;
  renderer.toneMappingExposure = K.low && !K.ac ? 1.25 : 1.15;
  renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap;
  const scene = new THREE.Scene();
  const camera = new THREE.PerspectiveCamera(30, W / H, 0.1, 80);

  // palette per look
  const P = {
    A: { wall: 0x6a4a7c, floor: 0x8a5a62, wood: 0xd9a06a, cream: 0xf7eedf, blanket: 0x4f74d9, pillow: 0xe6defa, rug: 0xf0dfd2, skin: 0xf2b48c, hair: 0x3b2418, pj: 0xfbe3b0, leaf: 0x58b08a, gold: 0xf2b53c, curtain: 0xc9485a },
    B: { wall: 0x7d5ad6, floor: 0xf08a5d, wood: 0xffb347, cream: 0xfff6e0, blanket: 0x2f6bff, pillow: 0xffffff, rug: 0xffe08a, skin: 0xffcfa6, hair: 0x231d4a, pj: 0xfff0a8, leaf: 0x2fc48d, gold: 0xffc928, curtain: 0xff5a6e },
    C: { wall: 0x2c3158, floor: 0x3a3350, wood: 0xb07a52, cream: 0xe9e4f0, blanket: 0x3d5fd0, pillow: 0xcfd6ff, rug: 0x514a78, skin: 0xf0b592, hair: 0x15142a, pj: 0xf0e3c2, leaf: 0x2f9c8a, gold: 0xf5b83d, curtain: 0x8a2a48 },
    AC: { wall: 0x2c3158, floor: 0x3a3350, wood: 0xb07a52, cream: 0xe9e4f0, blanket: 0x3d5fd0, pillow: 0xcfd6ff, rug: 0x514a78, skin: 0xf2b48c, hair: 0x3b2418, pj: 0xfbe3b0, leaf: 0x2f9c8a, gold: 0xf5b83d, curtain: 0x8a2a48 },
  }[style];
  const tx = K.tex;
  const mWall = mat(P.wall, { rough: 0.85, coat: 0 }), mFloor = mat(P.floor, { rough: 0.6, map: tx.wood }), mWood = mat(P.wood, { rough: 0.45, coat: 0.35, map: tx.wood }),
        mCream = mat(P.cream, { rough: 0.7 }), mRed = mat(RED, { rough: 0.35, coat: 0.6 }), mGold = mat(P.gold, { rough: 0.3, metal: 0.4, coat: 0.6 }), mDark = mat(0x2a1c30),
        mBlanket = mat(P.blanket, { rough: 0.85, sheen: 1, sheenColor: 0xa9c0ff, bump: tx.quilt, bumpScale: 0.6, coat: 0 }),
        mPillow = mat(P.pillow, { rough: 0.9, sheen: 0.8, bump: tx.cloth, bumpScale: 1.2, coat: 0 });

  /* ---------- lights ---------- */
  const L = {
    A: { hemi: [0x9d92e0, 0x3a2030, 0.85], key: [0xffd2a6, 2.6], rim: [0x7fa8ff, 2.6] },
    B: { hemi: [0xffffff, 0x8a78c8, 1.5], key: [0xffffff, 2.4], rim: [0xbcd0ff, 0.6] },
    C: { hemi: [0x4a5cb0, 0x100a18, 0.9], key: [0xe6ebff, 1.7], rim: [0x3aa0ff, 2.4] },
    AC: { hemi: [0x5a66c0, 0x140c1c, 0.95], key: [0xffd2a6, 2.3], rim: [0x3aa0ff, 2.4] },
  }[style];
  const hemi = new THREE.HemisphereLight(...L.hemi); scene.add(hemi);
  const key = new THREE.DirectionalLight(...L.key); key.position.set(3.6, 6.0, 4.6); key.target.position.set(0, 0.5, -0.6);
  key.castShadow = true; key.shadow.mapSize.set(2048, 2048); Object.assign(key.shadow.camera, { left: -4, right: 4, top: 4, bottom: -4, near: 0.5, far: 20 });
  key.shadow.bias = -0.0004; key.shadow.normalBias = 0.03; scene.add(key, key.target);
  const rim = new THREE.DirectionalLight(...L.rim); rim.position.set(-3.6, 4.2, -3.0); rim.target.position.set(0, 0.8, -0.6); scene.add(rim, rim.target);
  const moonSpill = new THREE.PointLight(0x9fc0ff, K.toon ? 0 : 5, 5, 1.6); moonSpill.position.set(-1.3, 1.9, -1.2); scene.add(moonSpill);
  if (K.low) { const r2 = new THREE.DirectionalLight(RED, 3.2); r2.position.set(4.5, 2.5, -3.5); r2.target.position.set(0, 0.8, -0.6); scene.add(r2, r2.target);
    const p2 = new THREE.PointLight(RED, 6, 4, 1.5); p2.position.set(1.9, 0.5, 0.6); scene.add(p2); }

  /* ---------- room ---------- */
  const room = new THREE.Group(); scene.add(room);
  add(room, geo.box(4.7, 0.34, 4.3, 0.14), mFloor, 0, -0.17, 0.05, { ink: 0.03 });
  add(room, geo.box(4.7, 2.9, 0.22, 0.1), mWall, 0, 1.3, -1.92, { shadow: false, ink: 0.03 });
  add(room, geo.box(0.22, 2.9, 4.3, 0.1), mWall, -2.24, 1.3, 0.05, { shadow: false, ink: 0.03 });
  add(room, geo.box(4.4, 0.14, 0.05, 0.02), mCream, 0.05, 0.07, -1.79, { shadow: false, outline: false }); // skirting
  add(room, geo.cyl(1.25, 1.25, 0.04), mat(P.rug, { rough: 0.95, sheen: 1, coat: 0 }), 0.45, 0.02, 0.45, { shadow: false });
  add(room, geo.torus(1.05, 0.025), mRed, 0.45, 0.045, 0.45, { shadow: false, outline: false }).rotation.x = Math.PI / 2;
  { const blob = new THREE.Mesh(new THREE.PlaneGeometry(9, 9), new THREE.MeshBasicMaterial({ map: canvasTex(256, 256, (g) => { const gr = g.createRadialGradient(128, 128, 10, 128, 128, 128);
      gr.addColorStop(0, "rgba(0,0,0,.6)"); gr.addColorStop(1, "rgba(0,0,0,0)"); g.fillStyle = gr; g.fillRect(0, 0, 256, 256); }), transparent: true, depthWrite: false }));
    blob.rotation.x = -Math.PI / 2; blob.position.set(0, -0.9, 0); room.add(blob); }
  // window (left part of the back wall, so the labels get clean wall on the right)
  const win = new THREE.Group(); win.position.set(-1.3, 2.0, -1.8); room.add(win);
  const paneMat = basic(0x1c2a66); win.add(new THREE.Mesh(new THREE.PlaneGeometry(1.0, 0.96), paneMat));
  const starMat = basic(0xffffff, { transparent: true });
  [[-0.38, 0.3], [-0.22, -0.1], [-0.05, 0.33], [0.1, -0.3], [-0.4, -0.3], [0.38, -0.15], [0.2, 0.02]].forEach(([x, y], i) => { const s = new THREE.Mesh(new THREE.CircleGeometry(0.014 + (i % 3) * 0.006, 8), starMat); s.position.set(x, y, 0.004); win.add(s); });
  const moon = new THREE.Mesh(new THREE.CircleGeometry(0.16, 40), basic(0xfff3c4)); moon.position.set(0.22, 0.2, 0.006); win.add(moon);
  const moonBite = new THREE.Mesh(new THREE.CircleGeometry(0.135, 40), paneMat); moonBite.position.set(0.085, 0.06, 0.002); moon.add(moonBite);
  const sun = new THREE.Mesh(new THREE.CircleGeometry(0.19, 40), basic(0xffd34d)); sun.position.set(-0.2, 0.1, 0.008); win.add(sun);
  add(win, geo.box(1.2, 0.1, 0.12, 0.04), mCream, 0, 0.53, 0.04); add(win, geo.box(1.32, 0.12, 0.2, 0.04), mCream, 0, -0.54, 0.07);
  add(win, geo.box(0.1, 1.1, 0.12, 0.04), mCream, -0.55, 0, 0.04); add(win, geo.box(0.1, 1.1, 0.12, 0.04), mCream, 0.55, 0, 0.04);
  add(win, geo.box(0.05, 1.0, 0.06, 0.02), mCream, 0, 0, 0.03, { outline: false }); add(win, geo.box(1.06, 0.05, 0.06, 0.02), mCream, 0, 0, 0.03, { outline: false });
  // curtains + rod
  const mCurtain = mat(P.curtain, { rough: 0.9, sheen: 1, sheenColor: 0xffb0b0, coat: 0 });
  add(win, geo.cyl(0.025, 0.025, 1.75).rotateZ(Math.PI / 2), mGold, 0, 0.72, 0.16);
  [-1, 1].forEach((s) => { for (let i = 0; i < 3; i++) add(win, geo.capsule(0.055, 1.25), mCurtain, s * (0.66 + i * 0.075), 0.02, 0.14 + (i % 2) * 0.03);
    add(win, geo.sphere(0.05), mGold, s * 0.9, 0.72, 0.16); });
  // bed
  const bed = new THREE.Group(); bed.position.set(-0.2, 0, -0.62); room.add(bed);
  add(bed, geo.box(1.62, 0.26, 2.26, 0.08), mWood, 0, 0.27, 0);
  [[-0.7, -1.0], [0.7, -1.0], [-0.7, 1.0], [0.7, 1.0]].forEach(([x, z]) => add(bed, geo.cyl(0.07, 0.06, 0.16), mWood, x, 0.08, z));
  add(bed, geo.box(1.7, 1.2, 0.16, 0.08), mWood, 0, 0.74, -1.12);
  add(bed, geo.box(1.4, 0.8, 0.05, 0.05), mat(P.curtain, { rough: 0.9, sheen: 1, coat: 0 }), 0, 0.86, -1.03, { outline: false }); // padded headboard panel
  add(bed, geo.box(1.5, 0.28, 2.1, 0.12), mCream, 0, 0.53, 0.02);
  const pillow = add(bed, geo.box(1.0, 0.3, 0.62, 0.14), mPillow, 0.38, 0.86, -0.78); pillow.rotation.x = 0.62;
  add(bed, geo.box(0.6, 0.2, 0.45, 0.09), mPillow, -0.4, 0.74, -0.72);
  add(bed, geo.box(1.58, 0.12, 0.9, 0.06), mBlanket, 0, 0.69, 0.64);
  const bump = add(bed, geo.capsule(0.275, 0.56), mBlanket, 0.38, 0.84, 0.56); bump.rotation.x = Math.PI / 2; bump.scale.set(1.35, 1, 1);
  const hem = add(bed, geo.cyl(0.285, 0.285, 0.15), mCream, 0.38, 0.84, 0.31); hem.rotation.x = Math.PI / 2; hem.scale.set(1.36, 1, 1);
  add(bed, geo.box(1.6, 0.13, 0.17, 0.05), mCream, 0, 0.7, 0.2);
  add(bed, geo.box(1.6, 0.05, 0.1, 0.02), mRed, 0, 0.752, 1.0, { outline: false });
  // the sleeper: lying on the back, head propped on the pillow so the face reads to camera
  const hero = K.makeCharacter({ skin: P.skin, hair: P.hair, pj: P.pj, outfit: K.ac ? "pyjama" : undefined });
  hero.legL.pivot.visible = hero.legR.pivot.visible = false; hero.group.rotation.x = -Math.PI / 2; hero.group.position.set(0.18, 0.84, -0.62); room.add(hero.group);
  const HEAD0 = new THREE.Vector3(0, 0.5 + hero.R * 0.55, 0.2); hero.head.position.copy(HEAD0);
  // arms are posed in world space: detach the pivots from the body group
  const SHOULDER = new THREE.Vector3(0.45, 0.95, -0.94), UP = new THREE.Vector3(0, 1, 0);
  room.add(hero.armR.pivot, hero.armL.pivot); hero.armR.pivot.position.copy(SHOULDER); hero.armR.pivot.rotation.set(0, 0, 0);
  if (K.ac) hero.armR.pivot.traverse((m) => { m.castShadow = false; }); // the swinging arm throws no thin shadow across the bedding
  hero.armL.pivot.position.set(-0.09, 0.95, -0.94); hero.armL.pivot.quaternion.setFromUnitVectors(UP, new THREE.Vector3(-0.35, 0.12, 0.93).normalize());
  const dRest = new THREE.Vector3(0.2, 0.2, 0.96).normalize(), dRaise = (K.ac ? new THREE.Vector3(0.68, 0.52, -0.22) : new THREE.Vector3(0.8, 0.75, -0.25)).normalize(); // final look: a lower wind-up, so the arm travels less per frame
  const ARM = hero.armR.len, dSlam0 = new THREE.Vector3(0.5, 0.2, -0.2).normalize(), SLAM = SHOULDER.clone().addScaledVector(dSlam0, ARM);
  // nightstand + alarm clock, placed so the natural-length arm lands on the clock top
  const CS = 0.8, standTop = SLAM.y - 0.105 - 0.76 * CS; // the palm (hand radius 0.1) lands on the hammer top, not inside it
  const stand = new THREE.Group(); stand.position.set(SLAM.x + 0.12, 0, SLAM.z - 0.12); room.add(stand);
  add(stand, geo.box(0.8, standTop, 0.62, 0.07), mWood, 0, standTop / 2, 0);
  add(stand, geo.box(0.6, standTop * 0.45, 0.04, 0.02), mat(P.wood, { rough: 0.6 }), 0, standTop * 0.55, 0.31, { outline: false }); add(stand, geo.sphere(0.035), mGold, 0, standTop * 0.55, 0.34, { outline: false });
  const phone = add(stand, geo.box(0.16, 0.02, 0.3, 0.008), mDark, 0.24, standTop + 0.012, 0.1, { outline: false }); phone.rotation.y = -0.3;
  const screen = new THREE.Mesh(new THREE.PlaneGeometry(0.13, 0.26), basic(0x3b6cff)); screen.rotation.x = -Math.PI / 2; screen.position.y = 0.012; phone.add(screen);
  const clock = new THREE.Group(); clock.position.set(-0.12, standTop, 0.12); clock.rotation.y = 0.22; clock.scale.setScalar(CS); stand.add(clock);
  const clockB = new THREE.Group(); clock.add(clockB);
  const cz = (g) => g.rotateX(Math.PI / 2);
  add(clockB, cz(geo.cyl(0.3, 0.3, 0.2)), mRed, 0, 0.35, 0, { ink: 0.025 });
  add(clockB, geo.torus(0.3, 0.035), mRed, 0, 0.35, 0.1, { outline: false });
  add(clockB, cz(geo.cyl(0.265, 0.265, 0.21)), mCream, 0, 0.35, 0.005, { outline: false });
  for (let i = 0; i < 12; i++) { const a = (i / 12) * Math.PI * 2, big = i % 3 === 0;
    add(clockB, new THREE.BoxGeometry(big ? 0.026 : 0.014, big ? 0.06 : 0.035, 0.01), basic(0x2a1c30), Math.sin(a) * 0.215, 0.35 + Math.cos(a) * 0.215, 0.112, { outline: false, shadow: false }).rotation.z = -a; }
  const handM = new THREE.Group(), handH = new THREE.Group(); handM.position.set(0, 0.35, 0.118); handH.position.set(0, 0.35, 0.116); clockB.add(handM, handH);
  add(handM, new THREE.BoxGeometry(0.026, 0.2, 0.012), basic(0x2a1c30), 0, 0.085, 0, { outline: false, shadow: false }); add(handH, new THREE.BoxGeometry(0.036, 0.13, 0.012), basic(0x2a1c30), 0, 0.05, 0, { outline: false, shadow: false });
  add(clockB, geo.sphere(0.03), mRed, 0, 0.35, 0.122, { outline: false, shadow: false });
  const bells = [-1, 1].map((s) => { const p = new THREE.Group(); p.position.set(s * 0.2, 0.61, 0); p.rotation.z = -s * 0.6; clockB.add(p);
    add(p, geo.cap(0.13, Math.PI / 2), mGold, 0, 0, 0); add(p, geo.cyl(0.02, 0.02, 0.06), mDark, 0, -0.02, 0, { outline: false }); return p; });
  const hammer = new THREE.Group(); hammer.position.set(0, 0.63, 0); clockB.add(hammer);
  add(hammer, geo.cyl(0.014, 0.014, 0.12), mDark, 0, 0.06, 0, { outline: false }); add(hammer, geo.sphere(0.04), mDark, 0, 0.13, 0, { outline: false });
  [-1, 1].forEach((s) => { add(clockB, geo.capsule(0.03, 0.1), mDark, s * 0.2, 0.05, 0, { outline: false }).rotation.z = s * 0.5; });
  const arcMat = [0, 1].map(() => basic(0xffffff, { transparent: true, opacity: 0 }));
  [-1, 1].forEach((s) => [0, 1].forEach((k) => { const a = new THREE.Mesh(new THREE.TorusGeometry(0.46 + k * 0.13, 0.018, 8, 24, 0.9), arcMat[k]);
    a.position.set(0, 0.42, 0.06); a.rotation.z = s > 0 ? 0.25 : Math.PI - 0.9 - 0.25; clock.add(a); }));
  // props: plant, slippers, books, floor lamp
  const plant = new THREE.Group(); plant.position.set(-1.62, 0, 0.95); room.add(plant);
  add(plant, geo.cyl(0.2, 0.15, 0.3), mCream, 0, 0.15, 0);
  [[0, 0.62, 0, 0, 0], [-0.16, 0.5, 0.05, 0.6, 0], [0.16, 0.48, -0.04, -0.6, 0.2], [0.02, 0.46, 0.15, 0, 0.7]].forEach(([x, y, z, rz, rx]) => { const l = add(plant, geo.sphere(0.15), mat(P.leaf, { rough: 0.4, coat: 0.5 }), x, y, z); l.scale.set(0.55, 1.25, 0.3); l.rotation.set(rx, 0, rz); });
  [1.0, 1.24].forEach((x) => { add(room, geo.box(0.15, 0.08, 0.32, 0.035), mRed, x, 0.06, -0.3).rotation.y = 0.2; });
  [[0x3f8fd6, 0.44, 0], [RED, 0.4, 0.25], [0xf2b53c, 0.36, -0.2]].forEach(([c, w, r], i) => { add(room, geo.box(w, 0.07, 0.3, 0.012), mat(c), -1.45, 0.035 + i * 0.07, -0.35).rotation.y = r; });
  const lamp = new THREE.Group(); lamp.position.set(1.85, 0, -1.45); room.add(lamp);
  add(lamp, geo.cyl(0.16, 0.18, 0.04), mDark, 0, 0.02, 0); add(lamp, geo.cyl(0.02, 0.02, 1.5), mDark, 0, 0.77, 0, { outline: false });
  add(lamp, geo.cyl(0.14, 0.26, 0.36, true), mat(0xffe2a8, { emissive: 0xffb45a, emissiveIntensity: 0.35, rough: 0.8 }), 0, 1.62, 0).material.side = THREE.DoubleSide;
  const lampGlow = new THREE.PointLight(0xffb56b, K.toon ? 0 : 2.2, 3.2, 1.6); lampGlow.position.set(1.8, 1.5, -1.3); scene.add(lampGlow);
  // depth: bokeh (A, B) or neon shards (C), seeded
  const glowTex = glowTexture(), rnd = mulberry32(20261209);
  const bokeh = Array.from({ length: K.low ? 0 : 18 }, () => { const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: glowTex, color: rnd() > 0.5 ? 0xff9fb6 : 0xb9a2ff, transparent: true, opacity: 0.1 + rnd() * 0.16, depthWrite: false, blending: THREE.AdditiveBlending }));
    const b = { s, x: -5 + rnd() * 10, y: -0.5 + rnd() * 5, z: -4.5 - rnd() * 3, ph: rnd() * 6.28, sp: 0.3 + rnd() * 0.5 }; s.scale.setScalar(0.6 + rnd() * 1.1); scene.add(s); return b; });
  const shards = Array.from({ length: K.low ? 46 : 0 }, (_, i) => { const m = new THREE.Mesh(new THREE.OctahedronGeometry(0.03 + rnd() * 0.05, 0), basic([RED, 0x3aa0ff, 0xffffff][i % 3], { transparent: true, opacity: 0.55 + rnd() * 0.4 }));
    const b = { m, x: -3.4 + rnd() * 6.8, y: rnd() * 4.2, z: -2.6 + rnd() * 5.2, ph: rnd() * 6.28, sp: 0.2 + rnd() * 0.5 }; if (Math.abs(b.x) < 2.1 && b.z > -1.7 && b.z < 2 && b.y < 1.6) b.y += 1.8; scene.add(m); return b; });
  // orbs
  const ORB_SRC = new THREE.Vector3(0.18, 1.2, -0.6);
  const ORBS = [
    { t0: 5.04, out: 6.62, hover: new THREE.Vector3(-0.05, 2.85, -0.6), side: -0.4, el: document.getElementById("ol0") },
    { t0: 5.46, out: 6.92, hover: new THREE.Vector3(1.3, 2.9, -0.6), side: 0.6, el: document.getElementById("ol1") },
    { t0: 6.14, out: 7.18, hover: new THREE.Vector3(0.55, 2.36, -0.3), side: 0.15, el: document.getElementById("ol2") },
  ].map((o) => { o.g = new THREE.Group(); scene.add(o.g);
    o.core = new THREE.Mesh(K.low ? new THREE.IcosahedronGeometry(0.17, 0) : new THREE.SphereGeometry(0.16, 32, 24), basic(0xffd45e, { transparent: true })); o.g.add(o.core);
    if (K.toon) { o.ink = new THREE.Mesh(new THREE.SphereGeometry(0.185, 32, 24), basic(0x150c1a, { side: THREE.BackSide })); o.g.add(o.ink); }
    o.glow = new THREE.Sprite(new THREE.SpriteMaterial({ map: glowTex, color: K.ac ? 0xffe2a0 : 0xffa726, transparent: true, depthWrite: false, toneMapped: false, blending: THREE.AdditiveBlending })); o.g.add(o.glow);
    o.light = new THREE.PointLight(K.ac ? 0xfff0d0 : 0xffc977, 0, K.ac ? 2.2 : 3.2, 1.6); o.g.add(o.light); return o; });
  const zEls = [0, 1, 2].map((i) => document.getElementById("z" + i));
  const fxSpeed = document.getElementById("fxspeed");
  if (K.toon && fxSpeed) { const r2 = mulberry32(42); let a = 0; const stops = [];
    while (a < 360) { const gap = 2 + r2() * 7, w = 0.5 + r2() * 1.6; stops.push("transparent " + a.toFixed(2) + "deg " + (a + gap).toFixed(2) + "deg", "#fff " + (a + gap).toFixed(2) + "deg " + (a + gap + w).toFixed(2) + "deg"); a += gap + w; }
    fxSpeed.style.background = "conic-gradient(" + stops.join(",") + ")"; }

  const eP2 = gsap.parseEase("power2.out"), eOut = gsap.parseEase("power3.out"), eIn = gsap.parseEase("power2.in"), eBack = gsap.parseEase("back.out(2.5)");
  const clamp01 = (x) => Math.min(1, Math.max(0, x));
  const cNight = new THREE.Color(0x1c2a66), cDay = new THREE.Color(0x8fd6ff), cRimN = new THREE.Color(L.rim[0]), cRimD = new THREE.Color(0xfff0c4), cSkyN = new THREE.Color(L.hemi[0]), cSkyD = new THREE.Color(0xdff0ff);
  const v = new THREE.Vector3(), v2 = new THREE.Vector3(), q = new THREE.Quaternion(), dSlam = new THREE.Vector3();
  function project(p) { v.copy(p).project(camera); return [(v.x * 0.5 + 0.5) * W, (1 - (v.y * 0.5 + 0.5)) * H]; }
  function place(el, p, dy, opacity, scale) { const [x, y] = project(p); el.style.opacity = opacity.toFixed(3);
    el.style.transform = "translate(" + x.toFixed(2) + "px," + (y + dy).toFixed(2) + "px) scale(" + scale.toFixed(3) + ")"; }

  const GRIM0 = { ...FACE.grimace, openR: 0, gazeX: 0 };
  function renderAt(t) {
    t = Math.max(0, Math.min(DUR, t || 0)); const tc = t;
    if (Math.abs(tl.time() - t) > 1e-5) tl.time(t, true); // S holds the state for exactly this frame
    t += SHIFT; // everything below runs on the original test clock
    const TAU = Math.PI * 2, shake = K.ac ? -S.impact * 0.014 : S.impact * Math.sin(t * 95) * 0.035; // AC: one smooth dip (S.impact is a 0 -> 1 -> 0 pulse)
    const RING = K.ac ? 2.2 : 15, RA = K.ac ? 0.46 : 1; // alarm wobble in Hz; slow enough in the final look to read as a wobble, never a strobe
    const ce = Math.cos(S.el);
    camera.position.set(S.tx + S.dist * Math.sin(S.az) * ce, S.ty + shake + S.dist * Math.sin(S.el), S.tz + S.dist * Math.cos(S.az) * ce);
    camera.lookAt(S.tx, S.ty + shake, S.tz); camera.updateMatrixWorld();
    // breathing + face
    const br = Math.sin((t * TAU) / 2.6);
    bump.scale.set(1.35, 1, 1 + br * 0.04); hem.scale.set(1.36, 1, 1 + br * 0.04);
    if (S.g1 !== undefined) { // canvas face: sleep -> grimace -> one eye peeks -> smirk -> sleep -> content (weights tweened on the timeline)
      let e = mixFace(FACE.sleep, GRIM0, S.g1); e = mixFace(e, FACE.grimace, S.pk); e = mixFace(e, FACE.smirk, S.g2); e = mixFace(e, FACE.sleep, S.g3); e = mixFace(e, FACE.content, S.g4);
      e.open *= 1 + 0.35 * br * S.snore; hero.setFace(e); const p = S.pop || 0; hero.head.scale.set(1 + 0.1 * p, 1 - 0.1 * p, 1 + 0.1 * p);
    } else hero.setFace({ eyeL: S.eyeL, eyeR: S.eyeR, squeeze: S.squeeze, brow: S.brow, open: S.mOpen * (1 + 0.3 * br * S.snore), w: S.mW, smile: S.smile, smirk: S.smirk, teeth: S.teeth });
    const hs = S.ring * Math.sin(t * TAU * RING);
    hero.head.position.set(HEAD0.x + hs * 0.008, HEAD0.y + S.sink * 0.03, HEAD0.z - S.sink * 0.05 + br * 0.006);
    hero.head.rotation.set(0.85 + S.sink * 0.1 - S.ring * 0.08, 0.32 + S.ring * 0.18 - S.sink * 0.1, S.sink * 0.14 + hs * 0.02);
    // alarm clock
    clockB.rotation.z = hs * 0.13 * RA + S.tilt; clockB.position.x = hs * 0.012 * RA;
    clockB.scale.set(1 / Math.sqrt(S.squash), S.squash, 1 / Math.sqrt(S.squash));
    bells[0].rotation.z = 0.6 + S.ring * Math.sin(t * TAU * RING * (K.ac ? 1 : 2)) * 0.12; bells[1].rotation.z = -0.6 + S.ring * Math.sin(t * TAU * RING * (K.ac ? 1 : 2) + 1.3) * 0.12;
    hammer.rotation.z = S.ring * Math.sin(t * TAU * RING * (K.ac ? 1 : 2)) * (K.ac ? 0.12 : 0.55);
    arcMat.forEach((m, k) => { m.opacity = S.ring * (0.55 + 0.45 * Math.sin(t * TAU * (K.ac ? 2.2 : 7.5) - k * 1.6)); });
    handM.rotation.z = -(0.58 + S.hand) * TAU; handH.rotation.z = -(2.9 / 12 + S.hand / 12) * TAU;
    // right arm: rest on the blanket -> raise -> slam (rotation only, natural length)
    dSlam.copy(SLAM); dSlam.y -= (1 - S.squash) * 0.45; dSlam.sub(SHOULDER).normalize();
    v2.copy(dRaise).lerp(dSlam, S.slam).normalize(); v.copy(dRest).lerp(v2, K.ac ? 0.55 * S.arm + 0.45 * (0.5 - 0.5 * Math.cos(Math.PI * S.arm)) : S.arm).normalize(); // final look: a soft start and stop with a lower top speed
    hero.armR.pivot.quaternion.setFromUnitVectors(UP, v);
    // sky cycle
    paneMat.color.copy(cNight).lerp(cDay, S.day); starMat.opacity = 1 - clamp01(S.day * 2.5);
    moon.scale.setScalar(Math.max(0.001, 1 - clamp01(S.day * 2))); moon.position.y = 0.2 - S.day * 0.5;
    sun.scale.setScalar(Math.max(0.001, clamp01(S.day * 1.6 - 0.2))); sun.position.set(-0.2 + S.day * 0.2, -0.35 + S.day * 0.5, 0.008);
    rim.color.copy(cRimN).lerp(cRimD, S.day); rim.intensity = L.rim[1] + S.day * 1.4;
    hemi.color.copy(cSkyN).lerp(cSkyD, S.day); hemi.intensity = L.hemi[2] * (1 + S.day * 0.9); key.intensity = L.key[1] + S.day * 0.9;
    if (!K.toon) { moonSpill.intensity = 5 + S.day * 7; moonSpill.color.copy(cRimN).lerp(cRimD, S.day); }
    bokeh.forEach((b) => b.s.position.set(b.x + Math.sin(t * b.sp + b.ph) * 0.25, b.y + t * 0.06 * b.sp, b.z));
    shards.forEach((b) => { b.m.position.set(b.x + Math.sin(t * b.sp + b.ph) * 0.12, b.y + Math.sin(t * b.sp * 0.6 + b.ph * 2) * 0.2, b.z); b.m.rotation.set(t * b.sp + b.ph, t * b.sp * 1.3, 0); });
    // orbs + labels
    ORBS.forEach((o) => {
      const u = t - o.t0;
      if (u < 0) { o.g.visible = false; o.el.style.opacity = "0"; return; }
      const lift = K.ac ? 0.5 - 0.5 * Math.cos(Math.PI * clamp01(u / 1.1)) : eOut(clamp01(u / 0.55)), w = clamp01((t - o.out) / 0.8), fly = eIn(w), pop = Math.max(0.001, K.ac ? 0.5 - 0.5 * Math.cos(Math.PI * clamp01(u / 0.4)) : eBack(clamp01(u / 0.3))); // final look: the orb grows in without an overshoot
      o.g.visible = true; o.g.position.lerpVectors(ORB_SRC, o.hover, lift);
      o.g.position.y += 0.06 * Math.sin(u * 3.2) * lift + u * 0.04 + fly * 2.9; o.g.position.x += o.side * (u * 0.05 + fly * 0.7);
      const dim = 1 - 0.75 * w, pulse = 1 + 0.06 * Math.sin(u * 9);
      o.core.scale.setScalar(pop * (1 - 0.25 * w)); o.core.material.opacity = 0.35 + 0.65 * dim; if (K.low) o.core.rotation.set(u * 1.3, u * 1.7, 0);
      if (o.ink) { o.ink.scale.setScalar(pop * (1 - 0.25 * w)); o.ink.visible = w < 0.5; }
      o.glow.scale.setScalar((K.toon ? 1.2 : K.ac ? 1.05 : 1.5) * pop * pulse * (0.6 + 0.4 * dim)); o.glow.material.opacity = (K.toon ? 0.7 : K.ac ? 0.6 : 0.95) * dim;
      o.light.intensity = (K.toon ? 0 : K.ac ? 0.7 : 2.2) * dim * pop;
      if (K.ac) { v2.copy(o.hover); v2.y += 0.06 * Math.sin(u * 3.2) + u * 0.04; v2.x += o.side * u * 0.05; // the label fades in where the orb will hover and fades out before the orb leaves: text never travels fast
        place(o.el, v2, 92, clamp01((u - 0.55) / 0.3) * (1 - clamp01(w / 0.2)), 1); }
      else place(o.el, o.g.position, 92, clamp01((u - 0.02) / 0.1) * (0.25 + 0.75 * dim) * (1 - clamp01((w - 0.75) / 0.25)), 0.6 + 0.4 * eBack(clamp01((u - 0.02) / 0.3)));
    });
    // Zzz from the head
    const ZP = K.ac ? 2.4 : 1.5; zEls.forEach((el, i) => { const c = (((t - 1.2 - i * ZP / 3) / ZP) % 1 + 1) % 1;
      v2.set(0.5 + c * 0.42 + Math.sin(c * 6.28 + i) * 0.05, 1.5 + c * 0.7, -1.3);
      const a = S.zz * Math.sin(Math.PI * Math.min(1, c * 1.05)) * (t > 1.2 + i * ZP / 3 ? 1 : 0);
      const zy = project(v2)[1], keep = opt.cardEnd && tc < opt.cardEnd + 0.1 ? clamp01((zy - 440) / 50) : 1; // keep the Zs off the card and its tile row
      place(el, v2, 0, clamp01(a * 1.4) * keep, 0.55 + c * 0.75 - i * 0.06); });
    // toon impact: speed lines from the clock + a two-frame inverted impact frame
    if (K.toon && fxSpeed) { v2.set(SLAM.x, SLAM.y - 0.2, SLAM.z); const [x, y] = project(v2);
      fxSpeed.style.opacity = S.impact.toFixed(3); fxSpeed.style.transform = "translate(" + x.toFixed(1) + "px," + y.toFixed(1) + "px) scale(" + (1.25 - 0.25 * S.impact).toFixed(3) + ") rotate(" + (Math.floor(t * 15) * 23) + "deg)";
      canvas.style.filter = S.inv > 0.5 ? "invert(1) grayscale(1) contrast(1.8)" : "none"; }
    renderer.render(scene, camera); window.__three = { scene, camera }; // for the seek-order check
  }
  window.addEventListener("hf-seek", (e) => renderAt(e.detail.time));
  renderAt(window.__hfThreeTime || 0);
}
