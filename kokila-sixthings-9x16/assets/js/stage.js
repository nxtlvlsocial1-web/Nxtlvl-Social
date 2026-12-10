// Shared stage for the six enemy scenes (look "AC": faceted world + film-quality characters).
// Contract: the HTML registers ONE paused GSAP timeline and exposes window.__scene = { tl, S, dur }.
// A scene module calls makeStage(), builds its world, then st.run((t) => { ...pose from S and t... }).
// st.run renders on the HyperFrames `hf-seek` event only: no clocks, seeded randomness only.
import { THREE, RED, mulberry32, glowTexture, canvasTex, makeKit } from "./scene-kit.js";
export { THREE, RED, mulberry32, canvasTex };

export function makeStage(o = {}) {
  const { tl, S, dur } = window.__scene;
  const K = makeKit("AC"), W = 1080, H = 1056;
  const canvas = document.getElementById("scene3d");
  const renderer = new THREE.WebGLRenderer({ canvas, alpha: true, antialias: true, preserveDrawingBuffer: true });
  renderer.setPixelRatio(1); renderer.setSize(W, H, false); renderer.setClearColor(0x000000, 0);
  renderer.outputColorSpace = THREE.SRGBColorSpace; renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.toneMappingExposure = 1.15;
  renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap;
  const scene = new THREE.Scene(), camera = new THREE.PerspectiveCamera(30, W / H, 0.1, 80);
  // lights: A's warm key + C's neon rims
  const hemi = new THREE.HemisphereLight(0x7a86e0, 0x241a30, o.hemi ?? 1.35); scene.add(hemi);
  const key = new THREE.DirectionalLight(0xffd9b4, o.key ?? 2.9); key.position.set(3.6, 6.0, 4.6); key.target.position.set(0, 0.5, 0);
  key.castShadow = true; key.shadow.mapSize.set(2048, 2048); const sc = o.shadowSize ?? 4.5;
  Object.assign(key.shadow.camera, { left: -sc, right: sc, top: sc, bottom: -sc, near: 0.5, far: 24 }); key.shadow.bias = -0.0004; key.shadow.normalBias = 0.03; scene.add(key, key.target);
  const fill = new THREE.DirectionalLight(0xfff0e4, o.fill ?? 0.9); fill.position.set(0.5, 2.5, 8); scene.add(fill, fill.target); // soft front fill so faces never go muddy
  const rimB = new THREE.DirectionalLight(0x3aa0ff, 2.4); rimB.position.set(-3.6, 4.2, -3.0); scene.add(rimB, rimB.target);
  const rimR = new THREE.DirectionalLight(RED, 3.0); rimR.position.set(4.5, 2.5, -3.5); scene.add(rimR, rimR.target);
  const glowTex = glowTexture(), rnd = mulberry32(o.seed ?? 20261209);
  // floating shards
  const shards = Array.from({ length: o.shards ?? 46 }, (_, i) => { const m = new THREE.Mesh(new THREE.OctahedronGeometry(0.03 + rnd() * 0.05, 0), K.basic([RED, 0x3aa0ff, 0xffffff][i % 3], { transparent: true, opacity: 0.5 + rnd() * 0.4 }));
    const b = { m, x: -4 + rnd() * 8, y: rnd() * 4.6, z: -3 + rnd() * 5.5, ph: rnd() * 6.28, sp: 0.2 + rnd() * 0.5 }; if (Math.abs(b.x) < 2.2 && b.z > -1.5 && b.y < 2.2) b.z = -2 - rnd() * 1.5; scene.add(m); return b; });
  // helpers
  const clamp01 = (x) => Math.min(1, Math.max(0, x)), lerp = (a, b, x) => a + (b - a) * x, TAU = Math.PI * 2;
  const ease = (name) => gsap.parseEase(name);
  const v = new THREE.Vector3();
  function project(p) { v.copy(p).project(camera); return [(v.x * 0.5 + 0.5) * W, (1 - (v.y * 0.5 + 0.5)) * H]; }
  function place(el, p, dy = 0, opacity = 1, scale = 1, dx = 0) { const [x, y] = project(p); el.style.opacity = opacity.toFixed(3);
    el.style.transform = "translate(" + (x + dx).toFixed(2) + "px," + (y + dy).toFixed(2) + "px) scale(" + scale.toFixed(3) + ")"; }
  // text as a texture (fonts are loaded before build, see run()). Returns a plane mesh `w` world units wide.
  function textTex(text, t = {}) { const cw = t.cw ?? 512, ch = t.ch ?? 160;
    return canvasTex(cw, ch, (g) => { if (t.bg) { g.fillStyle = t.bg; const r = t.radius ?? 0; g.beginPath(); g.roundRect(0, 0, cw, ch, r); g.fill(); }
      g.font = t.font ?? ("italic 900 " + Math.round(ch * 0.62) + "px Mont"); g.textAlign = "center"; g.textBaseline = "middle"; g.fillStyle = t.color ?? "#fff";
      if (t.stroke) { g.lineWidth = t.strokeW ?? 10; g.strokeStyle = t.stroke; g.lineJoin = "round"; g.strokeText(text, cw / 2, ch * 0.54); }
      g.fillText(text, cw / 2, ch * 0.54); if (t.draw) t.draw(g, cw, ch); }); }
  function sign(text, w, t = {}) { const tex = textTex(text, t), cw = t.cw ?? 512, ch = t.ch ?? 160;
    const m = new THREE.Mesh(new THREE.PlaneGeometry(w, (w * ch) / cw), new THREE.MeshBasicMaterial({ map: tex, transparent: true, toneMapped: false, depthWrite: !!t.bg, side: t.side ?? THREE.FrontSide })); return m; }
  function glow(color = 0xffe2a0, size = 1, opacity = 0.7) { const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: glowTex, color, transparent: true, opacity, depthWrite: false, toneMapped: false, blending: THREE.AdditiveBlending })); s.scale.setScalar(size); return s; }
  function blobShadow(parent, size = 9, y = -0.9) { const m = new THREE.Mesh(new THREE.PlaneGeometry(size, size), new THREE.MeshBasicMaterial({ map: canvasTex(256, 256, (g) => { const gr = g.createRadialGradient(128, 128, 10, 128, 128, 128);
      gr.addColorStop(0, "rgba(0,0,0,.6)"); gr.addColorStop(1, "rgba(0,0,0,0)"); g.fillStyle = gr; g.fillRect(0, 0, 256, 256); }), transparent: true, depthWrite: false })); m.rotation.x = -Math.PI / 2; m.position.y = y; parent.add(m); return m; }
  // faceted island platform (top at y = 0) with optional back / left walls
  function island(w, d, t = {}) { const g = new THREE.Group(); scene.add(g);
    K.add(g, K.geo.box(w, 0.34, d), K.mat(t.floor ?? 0x3a3350), 0, -0.17, 0);
    if (t.back) K.add(g, K.geo.box(w, t.back, 0.22), K.mat(t.wall ?? 0x2c3158, { rough: 0.85 }), 0, t.back / 2 - 0.15, -d / 2 + 0.11, { shadow: false });
    if (t.left) K.add(g, K.geo.box(0.22, t.left, d), K.mat(t.wall ?? 0x2c3158, { rough: 0.85 }), -w / 2 + 0.11, t.left / 2 - 0.15, 0, { shadow: false });
    if (t.blob ?? true) blobShadow(g, Math.max(w, d) * 2); return g; }
  // camera bump: S.shake is a smooth 0 -> 1 -> 0 pulse on the timeline (one dip, no vibration)
  function setCam() { const ce = Math.cos(S.el), sh = -(S.shake || 0) * 0.014;
    camera.position.set(S.tx + S.dist * Math.sin(S.az) * ce, S.ty + sh + S.dist * Math.sin(S.el), S.tz + S.dist * Math.cos(S.az) * ce);
    camera.lookAt(S.tx, S.ty + sh, S.tz); camera.updateMatrixWorld(); }
  // run(frame): frame(t) poses the scene; called for every seek. Build waits for the fonts used by text textures.
  let frame = null, last = window.__hfThreeTime || 0;
  function renderAt(t) { last = t; if (!frame) return; t = Math.max(0, Math.min(dur, t || 0));
    if (Math.abs(tl.time() - t) > 1e-5) tl.time(t, true); S._t = t;
    shards.forEach((b) => { b.m.position.set(b.x + Math.sin(t * b.sp + b.ph) * 0.12, b.y + Math.sin(t * b.sp * 0.6 + b.ph * 2) * 0.2, b.z); b.m.rotation.set(t * b.sp + b.ph, t * b.sp * 1.3, 0); });
    setCam(); frame(t); renderer.render(scene, camera); }
  window.__three = { scene, camera }; // for the seek-order check (build/ tools snapshot the whole scene graph per frame)
  window.addEventListener("hf-seek", (e) => renderAt(e.detail.time));
  function run(build) { const ready = Promise.all([document.fonts.load('italic 900 64px "Mont"'), document.fonts.load('800 40px "Inter"')]).then(() => { frame = build(); renderAt(last); });
    window.__hf = window.__hf || {}; window.__hf.buildReady = window.__hf.buildReady || {}; window.__hf.buildReady["scene3d"] = ready; return ready; }
  // a calendar page that drops off: fr 0..1 within one flip. The page falls and fades, so every pixel it crosses changes smoothly.
  function dropPage(page, mat, fr, y0) { const f = clamp01(fr); page.position.y = y0 - 0.4 * f * f; page.rotation.set(-0.25 * f, 0, 0.12 * f); mat.opacity = clamp01(f / 0.15) * (1 - clamp01((f - 0.3) / 0.6)); page.visible = f > 0.001 && f < 0.999; }
  // a calendar flip without anything flying: `shade` (a dark see-through plane h tall whose bottom edge is at yb) covers the old page and is wiped away
  // from the top during the middle half of the flip (fr 0..1): covered for the first quarter, clean for the last quarter, so no part of the page
  // is ever in a state for a single frame. Only an edge moves.
  function flipShade(shade, fr, yb, h, on = true) { const k = on ? 1 - clamp01((clamp01(fr) - 0.25) / 0.5) : 0; shade.visible = k > 0.001; shade.scale.y = Math.max(0.001, k); shade.position.y = yb + (h * k) / 2; }
  return { dropPage, flipShade, THREE, K, W, H, tl, S, dur, renderer, scene, camera, canvas, hemi, key, rimB, rimR, glowTex, rnd, clamp01, lerp, TAU, ease, project, place, textTex, sign, glow, blobShadow, island, run };
}
