// Shared 3D kit for the "six enemies" scenes. One world, three looks:
//   A = stylized animated-film (glossy physical materials, procedural textures)
//   B = cel-shaded toon (3-step MeshToonMaterial + inverted-hull ink outlines)
//   C = low-poly faceted (flatShading, low segment counts)
// Everything here is deterministic: no clocks, seeded randomness only.
import * as THREE from "../vendor/three/three.module.min.js";
export { THREE };
export const RED = 0xe3202b;

export function mulberry32(a) {
  return () => { a |= 0; a = (a + 0x6d2b79f5) | 0; let t = Math.imul(a ^ (a >>> 15), 1 | a); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
}
export function canvasTex(w, h, draw, srgb = true) {
  const c = document.createElement("canvas"); c.width = w; c.height = h; draw(c.getContext("2d"), w, h);
  const t = new THREE.CanvasTexture(c); if (srgb) t.colorSpace = THREE.SRGBColorSpace; t.wrapS = t.wrapT = THREE.RepeatWrapping; return t;
}
export const glowTexture = () => canvasTex(128, 128, (g) => {
  const gr = g.createRadialGradient(64, 64, 0, 64, 64, 64); gr.addColorStop(0, "rgba(255,255,255,1)"); gr.addColorStop(0.3, "rgba(255,255,255,.45)"); gr.addColorStop(1, "rgba(255,255,255,0)");
  g.fillStyle = gr; g.fillRect(0, 0, 128, 128); });

function rboxGeo(w, h, d, r) {
  r = Math.min(r, w / 2 - 0.002, h / 2 - 0.002, d / 2 - 0.002);
  const b = r * 0.6, sw = w - 2 * b, sh = h - 2 * b, c = Math.min(r, sw / 2 - 0.001, sh / 2 - 0.001);
  const s = new THREE.Shape(), x = -sw / 2, y = -sh / 2;
  s.moveTo(x + c, y); s.lineTo(x + sw - c, y); s.quadraticCurveTo(x + sw, y, x + sw, y + c);
  s.lineTo(x + sw, y + sh - c); s.quadraticCurveTo(x + sw, y + sh, x + sw - c, y + sh);
  s.lineTo(x + c, y + sh); s.quadraticCurveTo(x, y + sh, x, y + sh - c);
  s.lineTo(x, y + c); s.quadraticCurveTo(x, y, x + c, y);
  const g = new THREE.ExtrudeGeometry(s, { depth: d - 2 * b, bevelEnabled: true, bevelSize: b, bevelThickness: b, bevelSegments: 5, curveSegments: 8 });
  g.center(); return g;
}

export function makeKit(style) {
  const film = style === "A", toon = style === "B", low = style === "C";
  const seg = (hi, lo) => (low ? lo : hi);
  const rnd = mulberry32(977);
  let grad = null;
  if (toon) { grad = new THREE.DataTexture(new Uint8Array([105, 105, 105, 255, 185, 185, 185, 255, 255, 255, 255, 255]), 3, 1, THREE.RGBAFormat);
    grad.minFilter = grad.magFilter = THREE.NearestFilter; grad.needsUpdate = true; }

  // ---- materials ----
  function mat(color, o = {}) {
    if (film) return new THREE.MeshPhysicalMaterial({ color, roughness: o.rough ?? 0.5, metalness: o.metal ?? 0, clearcoat: o.coat ?? 0.2, clearcoatRoughness: 0.45,
      sheen: o.sheen ?? 0, sheenRoughness: 0.5, sheenColor: new THREE.Color(o.sheenColor ?? 0xffffff), map: o.map ?? null, bumpMap: o.bump ?? null, bumpScale: o.bumpScale ?? 1,
      emissive: new THREE.Color(o.emissive ?? 0x000000), emissiveIntensity: o.emissiveIntensity ?? 1 });
    if (toon) return new THREE.MeshToonMaterial({ color, gradientMap: grad, emissive: new THREE.Color(o.emissive ?? 0x000000), emissiveIntensity: o.emissiveIntensity ?? 1 });
    return new THREE.MeshStandardMaterial({ color, roughness: o.rough ?? 0.7, metalness: o.metal ?? 0.05, flatShading: true, emissive: new THREE.Color(o.emissive ?? 0x000000), emissiveIntensity: o.emissiveIntensity ?? 1 });
  }
  const basic = (color, o = {}) => new THREE.MeshBasicMaterial({ color, toneMapped: false, ...o });
  const skinMat = (color) => film ? mat(color, { rough: 0.42, coat: 0.12, sheen: 0.7, sheenColor: 0xff8f70, emissive: 0x7a2a14, emissiveIntensity: 0.22 }) : mat(color);
  const outlines = {};
  function outlineMat(th) {
    if (!outlines[th]) { const m = new THREE.MeshBasicMaterial({ color: 0x150c1a, side: THREE.BackSide, toneMapped: false });
      m.onBeforeCompile = (sh) => { sh.vertexShader = sh.vertexShader.replace("#include <begin_vertex>", "vec3 transformed = position + normalize(normal) * " + th.toFixed(4) + ";"); };
      m.customProgramCacheKey = () => "ink" + th; outlines[th] = m; }
    return outlines[th];
  }
  // ---- procedural textures (film look only) ----
  const tex = {};
  if (film) {
    tex.wood = canvasTex(256, 256, (g) => { g.fillStyle = "#ffffff"; g.fillRect(0, 0, 256, 256);
      for (let i = 0; i < 90; i++) { g.strokeStyle = "rgba(90,45,15," + (0.05 + rnd() * 0.16).toFixed(3) + ")"; g.lineWidth = 0.6 + rnd() * 2.2; const y = rnd() * 256, a = rnd() * 8; g.beginPath(); g.moveTo(0, y);
        g.bezierCurveTo(80, y + a, 170, y - a, 256, y); g.stroke(); } }); tex.wood.repeat.set(1.2, 1.2);
    tex.cloth = canvasTex(256, 256, (g) => { g.fillStyle = "#808080"; g.fillRect(0, 0, 256, 256);
      for (let i = 0; i < 60; i++) { const x = rnd() * 256, y = rnd() * 256, r = 14 + rnd() * 40, gr = g.createRadialGradient(x, y, 0, x, y, r), v = rnd() > 0.5 ? 255 : 0;
        gr.addColorStop(0, "rgba(" + v + "," + v + "," + v + ",.22)"); gr.addColorStop(1, "rgba(" + v + "," + v + "," + v + ",0)"); g.fillStyle = gr; g.fillRect(x - r, y - r, 2 * r, 2 * r); } }, false);
    tex.quilt = canvasTex(128, 128, (g) => { g.fillStyle = "#b0b0b0"; g.fillRect(0, 0, 128, 128); g.strokeStyle = "#303030"; g.lineWidth = 5; g.strokeRect(0, 0, 128, 128);
      const gr = g.createRadialGradient(64, 64, 4, 64, 64, 70); gr.addColorStop(0, "rgba(255,255,255,.6)"); gr.addColorStop(1, "rgba(255,255,255,0)"); g.fillStyle = gr; g.fillRect(0, 0, 128, 128); }, false); tex.quilt.repeat.set(3, 3);
  }
  // ---- geometry (segment counts follow the look) ----
  const geo = {
    sphere: (r) => (low ? new THREE.IcosahedronGeometry(r, 1) : new THREE.SphereGeometry(r, 40, 28)),
    cap: (r, theta) => new THREE.SphereGeometry(r, seg(28, 8), seg(12, 4), 0, Math.PI * 2, 0, theta),
    capsule: (r, len) => new THREE.CapsuleGeometry(r, len, seg(12, 2), seg(28, 7)),
    cyl: (rt, rb, h, open = false) => new THREE.CylinderGeometry(rt, rb, h, seg(44, 8), 1, open),
    cone: (r, h) => new THREE.ConeGeometry(r, h, seg(28, 6)),
    torus: (R, t, arc = Math.PI * 2) => new THREE.TorusGeometry(R, t, seg(12, 4), seg(44, 10), arc),
    box: (w, h, d, r = 0.06) => (low ? new THREE.BoxGeometry(w, h, d) : rboxGeo(w, h, d, r)),
    disc: (r) => new THREE.CircleGeometry(r, seg(36, 8)),
  };
  // add(): mesh + shadows + (toon) ink outline child
  function add(parent, g, m, x = 0, y = 0, z = 0, o = {}) {
    const mesh = new THREE.Mesh(g, m); mesh.position.set(x, y, z);
    mesh.castShadow = o.shadow ?? true; mesh.receiveShadow = o.receive ?? true; parent.add(mesh);
    if (toon && (o.outline ?? true)) mesh.add(new THREE.Mesh(g, outlineMat(o.ink ?? 0.018)));
    return mesh;
  }
  const onFace = (obj, R, yaw, pitch, depth = 1) => { obj.position.set(R * depth * Math.sin(yaw) * Math.cos(pitch), R * depth * Math.sin(pitch), R * depth * Math.cos(yaw) * Math.cos(pitch));
    obj.rotation.order = "YXZ"; obj.rotation.set(-pitch, yaw, 0); return obj; };

  // ---- the recurring character: capsule body, big head with a face rig, two arm pivots. Stands along +Y, faces +Z. ----
  function makeArm(sleeveMat, handMat, len = 0.55) {
    const pivot = new THREE.Group();
    add(pivot, geo.capsule(0.075, len - 0.16), sleeveMat, 0, len / 2 - 0.02, 0);
    const hand = add(pivot, geo.sphere(0.1), handMat, 0, len, 0);
    return { pivot, hand, len };
  }
  function makeCharacter(o = {}) {
    const R = o.R ?? 0.34, skin = skinMat(o.skin ?? 0xf2b48c), pj = mat(o.pj ?? 0xf6e7c8, { rough: 0.8, sheen: 0.6 }), hairM = mat(o.hair ?? 0x3b2418, { rough: 0.35, coat: 0.5 });
    const dark = basic(0x1a0f14), white = film ? mat(0xffffff, { rough: 0.15, coat: 1 }) : basic(0xffffff);
    const group = new THREE.Group();
    add(group, geo.capsule(0.25, 0.5), pj, 0, 0, 0);
    add(group, geo.torus(0.2, 0.05), mat(RED), 0, 0.47, 0).rotation.x = Math.PI / 2; // collar
    const head = new THREE.Group(); head.position.set(0, 0.5 + R * 0.6, 0); group.add(head);
    add(head, geo.sphere(R), skin, 0, 0, 0, { ink: 0.02 });
    [-1, 1].forEach((s) => add(head, geo.sphere(R * 0.2), skin, s * R * 0.97, -R * 0.02, 0).scale.set(0.5, 1, 0.8));
    // hair: tilted cap + fringe tufts
    const hair = new THREE.Group(); hair.rotation.x = -0.8; head.add(hair);
    add(hair, geo.cap(R * 1.07, 1.58), hairM, 0, 0, 0, { ink: 0.02 });
    [[-0.5, 0.2], [0, 0.26], [0.5, 0.2], [0.26, 0.3], [-0.26, 0.3]].forEach(([yaw, len], i) => {
      const tuft = toon || low ? add(head, geo.cone(R * 0.24, R * (0.55 + len)), hairM) : add(head, geo.sphere(R * 0.3), hairM);
      onFace(tuft, R, yaw, 0.92 - (i > 2 ? 0.2 : 0), 0.96); if (toon || low) tuft.rotation.x += Math.PI * 0.55; else tuft.scale.set(1, 0.55, 0.8); });
    // face
    const E = o.eye ?? (toon ? 0.33 : film ? 0.28 : 0.27), irisCol = o.iris ?? (toon ? 0x7a3cff : 0x6b3f22);
    const eyes = [-1, 1].map((s) => {
      const g = onFace(new THREE.Group(), R, s * (toon ? 0.43 : 0.4), 0.1, toon ? 0.83 : 0.86); head.add(g);
      const re = R * E;
      add(g, geo.sphere(re), white, 0, 0, 0, { outline: false, shadow: false });
      add(g, geo.cap(re * 1.015, toon ? 0.8 : 0.68).rotateX(Math.PI / 2), film ? mat(irisCol, { rough: 0.2, coat: 1 }) : basic(irisCol), 0, 0, 0, { outline: false, shadow: false });
      add(g, geo.cap(re * 1.03, toon ? 0.42 : 0.36).rotateX(Math.PI / 2), dark, 0, 0, 0, { outline: false, shadow: false });
      add(g, new THREE.SphereGeometry(re * 0.15, 10, 8), basic(0xffffff), re * 0.3, re * 0.34, re * 0.92, { outline: false, shadow: false });
      if (toon) add(g, new THREE.SphereGeometry(re * 0.08, 10, 8), basic(0xffffff), -re * 0.26, -re * 0.24, re * 0.97, { outline: false, shadow: false });
      const lid = new THREE.Group(); g.add(lid);
      add(lid, geo.cap(re * 1.1, Math.PI / 2), skin, 0, 0, 0, { outline: false, shadow: false });
      add(lid, geo.torus(re * 1.1, re * (toon ? 0.11 : 0.085)).rotateX(Math.PI / 2), dark, 0, 0, 0, { outline: false, shadow: false });
      return { g, lid };
    });
    const brows = [-1, 1].map((s) => { const p = onFace(new THREE.Group(), R, s * 0.4, 0.52, 1.03); head.add(p);
      const b = add(p, low ? new THREE.BoxGeometry(R * 0.4, R * 0.085, R * 0.06) : geo.capsule(R * 0.04, R * 0.32).rotateZ(Math.PI / 2), toon || low ? dark : hairM, 0, 0, 0, { outline: false, shadow: false }); return { p, b, s }; });
    add(head, geo.sphere(R * (toon ? 0.055 : 0.1)), film ? skinMat(0xe89e78) : skin, 0, 0, 0, { outline: false }).position.copy(onFace(new THREE.Object3D(), R, 0, -0.14, 1.0).position);
    if (!low) [-1, 1].forEach((s) => { const c = add(head, geo.disc(R * 0.14), basic(0xff7a8a, { transparent: true, opacity: toon ? 0.55 : 0.32, depthWrite: false }), 0, 0, 0, { outline: false, shadow: false }); onFace(c, R, s * 0.72, -0.28, 1.012); });
    const mouth = onFace(new THREE.Group(), R, 0, -0.52, 0.975); head.add(mouth);
    const mO = add(mouth, new THREE.SphereGeometry(R * 0.14, seg(24, 8), seg(16, 5)).scale(1, 1, 0.3), basic(0x4a1220), 0, 0, 0, { outline: false, shadow: false });
    const teeth = add(mouth, new THREE.BoxGeometry(R * 0.2, R * 0.07, R * 0.03), basic(0xffffff), 0, R * 0.045, R * 0.035, { outline: false, shadow: false });
    const mLine = add(mouth, geo.torus(R * 0.2, R * 0.04, Math.PI).rotateZ(Math.PI), dark, 0, R * 0.08, 0, { outline: false, shadow: false });
    const OPEN = -0.35, CLOSED = 1.12;
    // e: { eyeL, eyeR (0 open .. 1 closed), squeeze, brow (-1 knit .. +1 raised), open, w, smile (-1..1), smirk, teeth }
    function setFace(e) {
      [e.eyeL, e.eyeR].forEach((c, i) => { eyes[i].lid.rotation.x = OPEN + (CLOSED - OPEN) * c; eyes[i].g.scale.set(1 + 0.08 * e.squeeze, 1 - 0.32 * e.squeeze, 1); });
      brows.forEach(({ p, b, s }) => { b.rotation.z = -e.brow * s * (e.brow < 0 ? 0.5 : 0.18); b.position.y = R * (e.brow < 0 ? 0.09 * e.brow : 0.07 * e.brow); b.position.x = e.brow < 0 ? s * R * 0.05 * e.brow : 0; });
      mO.visible = e.open > 0.06; mO.scale.set(e.w, Math.max(0.05, e.open), 1);
      teeth.visible = mO.visible && e.teeth > 0.5; teeth.scale.set(e.w, 1, 1); teeth.position.y = R * 0.14 * e.open - R * 0.035;
      mLine.visible = e.open < 0.2; const sm = Math.abs(e.smile) < 0.1 ? 0.1 : e.smile; mLine.scale.set(1, sm, 1); mLine.position.y = R * 0.08 * sm; mLine.rotation.z = e.smirk * 0.28; mLine.position.x = e.smirk * R * 0.05;
    }
    const armL = makeArm(pj, skin), armR = makeArm(pj, skin);
    armL.pivot.position.set(-0.27, 0.3, 0); armR.pivot.position.set(0.27, 0.3, 0);
    armL.pivot.rotation.z = Math.PI - 0.12; armR.pivot.rotation.z = Math.PI + 0.12; group.add(armL.pivot, armR.pivot);
    setFace({ eyeL: 0, eyeR: 0, squeeze: 0, brow: 0, open: 0, w: 1, smile: 0.6, smirk: 0, teeth: 0 });
    return { group, head, armL, armR, setFace, R, skin };
  }
  return { style, film, toon, low, seg, mat, basic, skinMat, tex, geo, add, onFace, makeArm, makeCharacter };
}
