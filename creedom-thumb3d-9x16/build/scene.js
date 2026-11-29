// Creedom "The Thumb Test" 3D: a pixel-rendered three.js world, a pure function of time.
// generate.py inlines this after `const C = {...}` (beats, downbeats, timings). The GSAP timeline calls
// window.__render3(t) through a setter tween on every seek; HyperFrames waits on window.__hf.buildReady.scene3d.
import * as THREE from "./assets/vendor/three.module.min.js";

const RW = 360, RH = 640;                                   // rendered small, shown at 1080x1920 with hard pixels
const canvas = document.getElementById("gl3d");
const renderer = new THREE.WebGLRenderer({ canvas, antialias: false, preserveDrawingBuffer: true });
renderer.setPixelRatio(1);
renderer.setSize(RW, RH, false);
renderer.outputColorSpace = THREE.SRGBColorSpace;

const scene = new THREE.Scene();
const camera = new THREE.PerspectiveCamera(50, RW / RH, 0.05, 400);

// ---------------- time kit ----------------
const B = C.beats, D = C.downs;
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const lerp = (a, b, k) => a + (b - a) * k;
const E = {
  lin: (x) => x, out: (x) => 1 - Math.pow(1 - x, 3), in: (x) => x * x * x,
  io: (x) => (x < 0.5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2),
  sm: (x) => x * x * (3 - 2 * x),
  back: (x) => { const c = 1.9; return 1 + (c + 1) * Math.pow(x - 1, 3) + c * Math.pow(x - 1, 2); },
};
const pr = (t, t0, d, e = "out") => E[e](clamp((t - t0) / d));
function kf(t, keys) {
  if (t <= keys[0][0]) return keys[0][1];
  for (let i = 1; i < keys.length; i++) {
    const [t1, v1, e = "io"] = keys[i];
    if (t <= t1) {
      const [t0, v0] = keys[i - 1];
      const k = E[e]((t - t0) / Math.max(1e-6, t1 - t0));
      return Array.isArray(v0) ? v0.map((a, j) => lerp(a, v1[j], k)) : lerp(v0, v1, k);
    }
  }
  return keys[keys.length - 1][1];
}
function beatK(t) { let k = -1; for (let i = 0; i < B.length; i++) if (B[i] <= t + 1e-6) k = i; return k; }
function phase(t) { const k = beatK(t); if (k < 0) return [k, clamp(t / B[0])]; const n = k + 1 < B.length ? B[k + 1] : B[k] + 0.58; return [k, clamp((t - B[k]) / (n - B[k]))]; }
function hit(t, tau = 0.12) { const k = beatK(t); if (k < 0) return 0; const amp = (k - 3) % 4 === 0 ? 1 : 0.6; return amp * Math.exp(-(t - B[k]) / tau); }
function hop(t, h) { const [, p] = phase(t); return 4 * p * (1 - p) * h; }
function stepsSince(t, k0, nmax = 1e9) { const [k, p] = phase(t); if (k < k0) return 0; return Math.min(nmax, k - k0 + E.sm(p)); }
const bt = (bar, b) => B[3 + 4 * bar + b];
const kidx = (bar, b) => 3 + 4 * bar + b;
function rng(seed) { return () => { seed |= 0; seed = (seed + 0x6d2b79f5) | 0; let x = Math.imul(seed ^ (seed >>> 15), 1 | seed); x = (x + Math.imul(x ^ (x >>> 7), 61 | x)) ^ x; return ((x ^ (x >>> 14)) >>> 0) / 4294967296; }; }

// ---------------- palette, materials, textures ----------------
const COL = { night: 0x1d1030, purple: 0x3a1f55, pink: 0xf343a2, lpink: 0xff8ccc, blush: 0xffc6e0, yel: 0xffd84a, red: 0xeb3c46, white: 0xfff6fb, skin: 0xf2b48c, skin2: 0xd68c6a, ink: 0x1a1020, orange: 0xffaa3c };
const at = (m, x, y, z) => { m.position.set(x, y, z); return m; };
const lam = (c, o = {}) => new THREE.MeshLambertMaterial({ color: c, flatShading: true, ...o });
const basic = (c, o = {}) => new THREE.MeshBasicMaterial({ color: c, ...o });
function ctex(w, h, draw) {
  const cv = document.createElement("canvas"); cv.width = w; cv.height = h;
  const g = cv.getContext("2d"); g.imageSmoothingEnabled = false;
  const tex = new THREE.CanvasTexture(cv);
  tex.magFilter = THREE.NearestFilter; tex.minFilter = THREE.NearestFilter; tex.generateMipmaps = false; tex.colorSpace = THREE.SRGBColorSpace;
  const o = { cv, g, tex, draw, key: null, redraw(k, ...a) { if (k === this.key) return; this.key = k; g.clearRect(0, 0, w, h); draw(g, ...a); tex.needsUpdate = true; } };
  return o;
}
const PIX = "Pix";
function ptext(g, s, x, y, size, col, align = "center", shadow = "#1a1020") {
  g.font = `${size}px ${PIX}`; g.textAlign = align; g.textBaseline = "top";
  if (shadow) { g.fillStyle = shadow; g.fillText(s, x + Math.max(2, size / 8), y + Math.max(2, size / 8)); }
  g.fillStyle = col; g.fillText(s, x, y);
}

// ---------------- lights ----------------
scene.add(new THREE.HemisphereLight(0xffc6ea, 0x2a1440, 1.1));
const sun = new THREE.DirectionalLight(0xffffff, 1.2); sun.position.set(4, 8, 6); scene.add(sun);
const screenGlow = new THREE.PointLight(0xff6ab8, 3, 6, 1.5); scene.add(screenGlow);

// ---------------- sky ----------------
const skyTex = ctex(16, 256, (g) => { const gr = g.createLinearGradient(0, 0, 0, 256); gr.addColorStop(0, "#0e0820"); gr.addColorStop(0.55, "#2a1448"); gr.addColorStop(0.75, "#5a2470"); gr.addColorStop(1, "#ff6ab0"); g.fillStyle = gr; g.fillRect(0, 0, 16, 256); });
skyTex.redraw(1);
const sky = new THREE.Mesh(new THREE.SphereGeometry(300, 24, 16), new THREE.MeshBasicMaterial({ map: skyTex.tex, side: THREE.BackSide, fog: false }));
scene.add(sky);
const starGeo = new THREE.BufferGeometry(); { const r = rng(5), a = []; for (let i = 0; i < 500; i++) { const th = r() * Math.PI * 2, ph = r() * 0.45 * Math.PI; a.push(Math.cos(th) * Math.cos(ph) * 250, Math.sin(ph) * 250 + 10, Math.sin(th) * Math.cos(ph) * 250); } starGeo.setAttribute("position", new THREE.Float32BufferAttribute(a, 3)); }
const stars = new THREE.Points(starGeo, new THREE.PointsMaterial({ color: 0xffe6f4, size: 2, sizeAttenuation: false, fog: false })); scene.add(stars);

// =============================================================== ROOM (desk, phone, thumb)
const room = new THREE.Group(); scene.add(room);
room.add(at(new THREE.Mesh(new THREE.BoxGeometry(7, 0.2, 4), lam(0x4a2a5a)), 0, -0.1, 0));
const wallTex = ctex(64, 64, (g) => { g.fillStyle = "#24123a"; g.fillRect(0, 0, 64, 64); g.fillStyle = "#2c1746"; for (let y = 0; y < 64; y += 8) for (let x = (y / 8) % 2 * 8; x < 64; x += 16) g.fillRect(x, y, 8, 8); });
wallTex.redraw(1); wallTex.tex.wrapS = wallTex.tex.wrapT = THREE.RepeatWrapping; wallTex.tex.repeat.set(6, 4);
room.add(at(new THREE.Mesh(new THREE.PlaneGeometry(14, 9), basic(0xffffff, { map: wallTex.tex })), 0, 3, -2.2));
// a pixel window with the night sky
const winTex = ctex(48, 40, (g) => { g.fillStyle = "#0e0820"; g.fillRect(0, 0, 48, 40); const r = rng(9); g.fillStyle = "#ffe6f4"; for (let i = 0; i < 26; i++) g.fillRect(Math.floor(r() * 46), Math.floor(r() * 38), 1, 1); g.fillStyle = "#ffd84a"; g.fillRect(34, 6, 6, 6); g.fillStyle = "#6a3a7a"; g.fillRect(0, 19, 48, 2); g.fillRect(23, 0, 2, 40); });
winTex.redraw(1);
room.add(at(new THREE.Mesh(new THREE.PlaneGeometry(2.4, 2), basic(0xffffff, { map: winTex.tex })), -2.6, 3, -2.18));
// phone
const phone = new THREE.Group(); room.add(phone);
phone.add(new THREE.Mesh(new THREE.BoxGeometry(0.95, 1.85, 0.09), lam(0x15121c)));
const screenTex = ctex(90, 176, (g, mode) => {
  if (mode === "logo") { g.fillStyle = "#fdf1f6"; g.fillRect(0, 0, 90, 176); return; }
  for (let y = 0; y < 176; y++) { const b = Math.floor((y / 176) * 6) / 6; g.fillStyle = `rgb(${255},${Math.round(140 - 73 * b)},${Math.round(80 + 82 * b)})`; g.fillRect(0, y, 90, 1); }
  g.fillStyle = "#15121c"; g.fillRect(34, 4, 22, 5);
  g.fillStyle = "#fff6fb"; g.fillRect(12, 64, 66, 16); ptext(g, "WAIT FOR IT", 45, 69, 6, "#1a1020", "center", null);
  for (let k = 0; k < 3; k++) g.fillRect(76, 100 + k * 12, 7, 7);
  g.fillRect(8, 150, 34, 3); g.fillStyle = "#ffc6e0"; g.fillRect(8, 157, 54, 2);
});
const screen = new THREE.Mesh(new THREE.PlaneGeometry(0.86, 1.68), basic(0xffffff, { map: screenTex.tex }));
screen.position.z = 0.047; phone.add(screen);
const logoImg = new Image(); logoImg.src = "assets/img/logo_creedom.png";
phone.position.set(-0.3, 0.925, 0);
// thumb with a face
const thumb = new THREE.Group(); room.add(thumb);
const thumbBody = new THREE.Mesh(new THREE.CapsuleGeometry(0.3, 0.75, 6, 16), lam(COL.skin, { flatShading: false, emissive: 0x3a1a10 })); thumbBody.position.y = 0.68; thumb.add(thumbBody);
const nail = new THREE.Mesh(new THREE.SphereGeometry(0.2, 14, 10), lam(0xffdcc8, { flatShading: false, emissive: 0x3a2a20 })); nail.scale.set(1, 0.75, 0.45); nail.position.set(0, 1.12, 0.17); thumb.add(nail);
const faceTex = ctex(32, 24, (g, mood) => {
  g.fillStyle = "#fff6fb"; g.fillRect(5, 6, 8, 9); g.fillRect(19, 6, 8, 9);
  const lx = mood === "look" ? 2 : 0;
  g.fillStyle = "#1a1020"; g.fillRect(8 + lx, 9, 4, 5); g.fillRect(22 + lx, 9, 4, 5);
  g.fillStyle = "#d68c6a"; g.fillRect(4, 3, 8, 1); g.fillRect(20, 3, 8, 1); g.fillRect(4, 4, 2, 1); g.fillRect(26, 4, 2, 1);
  g.fillRect(13, 19, 6, 2);
});
const face = new THREE.Mesh(new THREE.PlaneGeometry(0.5, 0.375), basic(0xffffff, { map: faceTex.tex, transparent: true }));
face.position.set(0, 0.72, 0.305); thumb.add(face);
const sweat = new THREE.Mesh(new THREE.SphereGeometry(0.05, 6, 5), lam(0x8cc8ff)); sweat.position.set(0.27, 0.95, 0.2); thumb.add(sweat);
thumb.position.set(0.62, 0, 0.45);
// floating dust in the room
const dustGeo = new THREE.BufferGeometry(); { const r = rng(2), a = []; for (let i = 0; i < 60; i++) a.push((r() - 0.5) * 5, r() * 3, (r() - 0.5) * 2.5); dustGeo.setAttribute("position", new THREE.Float32BufferAttribute(a, 3)); }
const dust = new THREE.Points(dustGeo, new THREE.PointsMaterial({ color: 0xffb8e0, size: 2, sizeAttenuation: false })); room.add(dust);

// =============================================================== WORLD (inside the reel)
const world = new THREE.Group(); scene.add(world);
const gridTex = ctex(32, 32, (g) => { g.fillStyle = "#24123a"; g.fillRect(0, 0, 32, 32); g.fillStyle = "#6a2a7a"; g.fillRect(0, 0, 32, 1); g.fillRect(0, 0, 1, 32); });
gridTex.redraw(1); gridTex.tex.wrapS = gridTex.tex.wrapT = THREE.RepeatWrapping; gridTex.tex.repeat.set(80, 80);
const ground = new THREE.Mesh(new THREE.PlaneGeometry(240, 240), basic(0xffffff, { map: gridTex.tex })); ground.rotation.x = -Math.PI / 2; ground.position.z = -60; world.add(ground);
const roadTex = ctex(16, 32, (g) => { g.fillStyle = "#3a2050"; g.fillRect(0, 0, 16, 32); g.fillStyle = "#47285f"; g.fillRect(0, 0, 16, 16); g.fillStyle = "#ffd84a"; g.fillRect(7, 4, 2, 8); });
roadTex.redraw(1); roadTex.tex.wrapS = roadTex.tex.wrapT = THREE.RepeatWrapping; roadTex.tex.repeat.set(1, 40);
const road = new THREE.Mesh(new THREE.PlaneGeometry(4.4, 120), basic(0xffffff, { map: roadTex.tex })); road.rotation.x = -Math.PI / 2; road.position.set(0, 0.01, -54); world.add(road);
// distant mountains
{ const r = rng(4); for (let i = 0; i < 26; i++) { const h = 6 + r() * 14; const m = new THREE.Mesh(new THREE.ConeGeometry(4 + r() * 6, h, 4), lam(i % 2 ? 0x3a1f55 : 0x4a2466)); const side = i % 2 ? 1 : -1; m.position.set(side * (14 + r() * 30), h / 2 - 0.5, -30 - r() * 70); m.rotation.y = r() * 3; world.add(m); } }
// gates: one per second of the reel
const GS = 6;                                                  // world units between gates
const gates = [];
for (let k = 1; k <= 12; k++) {
  const g = new THREE.Group();
  const mat = basic(COL.pink);
  const pl = new THREE.Mesh(new THREE.BoxGeometry(0.32, 3.3, 0.32), mat); pl.position.set(-2.45, 1.65, 0); g.add(pl);
  const pr_ = pl.clone(); pr_.position.x = 2.45; g.add(pr_);
  const top = new THREE.Mesh(new THREE.BoxGeometry(5.2, 0.9, 0.32), mat); top.position.y = 3.3; g.add(top);
  const lt = ctex(64, 20, (gg, col) => { gg.fillStyle = "#1a1020"; gg.fillRect(0, 0, 64, 20); gg.strokeStyle = col; gg.lineWidth = 2; gg.strokeRect(1, 1, 62, 18); ptext(gg, `0:${String(k).padStart(2, "0")}`, 32, 5, 10, col, "center", null); });
  lt.redraw("#ffc6e0", "#ffc6e0");
  const label = new THREE.Mesh(new THREE.PlaneGeometry(2.2, 0.69), basic(0xffffff, { map: lt.tex })); label.position.set(0, 3.3, 0.17); g.add(label);
  g.position.z = -GS * k; world.add(g);
  gates.push({ g, mat, lt, label });
}
// lamps along the road, lights pulse on the beat
const lamps = [];
for (let i = 0; i < 26; i++) for (const side of [-1, 1]) {
  const pole = new THREE.Mesh(new THREE.BoxGeometry(0.12, 1.6, 0.12), lam(0x5a3a70)); pole.position.set(side * 3.1, 0.8, -1.5 - i * 3); world.add(pole);
  const head = new THREE.Mesh(new THREE.BoxGeometry(0.3, 0.22, 0.3), basic(COL.yel)); head.position.set(side * 3.1, 1.7, -1.5 - i * 3); world.add(head);
  lamps.push({ head, i, side });
}
// viewers: voxel people walking into the reel
const VCOL = [0x5aaaff, COL.pink, COL.yel, 0x78e696, 0xb478ff, COL.orange, 0x5adcdc, COL.lpink];
const vFace = ctex(16, 16, (g, mood) => { g.fillStyle = "#fad6b4"; g.fillRect(0, 0, 16, 16); g.fillStyle = "#1a1020"; if (mood === "sad") { g.fillRect(3, 5, 3, 1); g.fillRect(10, 5, 3, 1); g.fillRect(5, 11, 6, 1); g.fillRect(4, 12, 1, 1); g.fillRect(11, 12, 1, 1); } else { g.fillRect(4, 5, 2, 3); g.fillRect(10, 5, 2, 3); g.fillRect(6, 11, 4, 1); } });
vFace.redraw("sad", "sad");
const viewers = VCOL.map((c, i) => {
  const g = new THREE.Group();
  const body = new THREE.Mesh(new THREE.BoxGeometry(0.5, 0.6, 0.36), lam(c)); body.position.y = 0.55; g.add(body);
  const head = new THREE.Mesh(new THREE.BoxGeometry(0.46, 0.46, 0.46), [lam(0xfad6b4), lam(0xfad6b4), lam(0xfad6b4), lam(0xfad6b4), basic(0xffffff, { map: vFace.tex }), lam(0x5a3a2a)]);
  head.position.y = 1.1; g.add(head);
  const legL = new THREE.Mesh(new THREE.BoxGeometry(0.16, 0.26, 0.16), lam(COL.ink)); legL.position.set(-0.12, 0.13, 0); g.add(legL);
  const legR = legL.clone(); legR.position.x = 0.12; g.add(legR);
  world.add(g);
  return { g, legL, legR, lane: i % 4, row: Math.floor(i / 4) };
});
const KEEP = new Set([1, 6]);
// puffs when a viewer leaves
const puffs = [];
for (let i = 0; i < 6; i++) { const grp = new THREE.Group(); for (let q = 0; q < 8; q++) { const m = new THREE.Mesh(new THREE.BoxGeometry(0.16, 0.16, 0.16), basic(COL.white)); grp.add(m); } world.add(grp); puffs.push(grp); }
// retention graph: a glowing ridge that drops off a cliff at 0:02
function heightAt(z) { const s = -z / GS; if (s < 1.3) return 5.2; if (s < 2.1) return lerp(5.2, 1.1, E.io((s - 1.3) / 0.8)); return Math.max(0.6, 1.1 - (s - 2.1) * 0.06); }
const ridgeTex = ctex(16, 16, (g) => { g.fillStyle = "#c83a8c"; g.fillRect(0, 0, 16, 16); g.fillStyle = "#e45aa8"; g.fillRect(0, 0, 16, 1); g.fillRect(0, 0, 1, 16); });
ridgeTex.redraw(1); ridgeTex.tex.wrapS = ridgeTex.tex.wrapT = THREE.RepeatWrapping;
const ridge = (() => {
  const N = 90, pos = [], uv = [], idx = [];
  for (let i = 0; i <= N; i++) { const z = 2 - i * 0.5, h = heightAt(z); pos.push(-6.5, 0, z, -6.5, h, z); uv.push(i * 0.5, 0, i * 0.5, h); }
  for (let i = 0; i < N; i++) { const a = i * 2; idx.push(a, a + 2, a + 1, a + 1, a + 2, a + 3); }
  const geo = new THREE.BufferGeometry(); geo.setAttribute("position", new THREE.Float32BufferAttribute(pos, 3)); geo.setAttribute("uv", new THREE.Float32BufferAttribute(uv, 2)); geo.setIndex(idx);
  const m = new THREE.Mesh(geo, basic(0xffffff, { map: ridgeTex.tex, side: THREE.DoubleSide, transparent: true, opacity: 0.92 }));
  const lp = []; for (let i = 0; i <= N; i++) { const z = 2 - i * 0.5; lp.push(-6.5, heightAt(z) + 0.03, z); }
  const lg = new THREE.BufferGeometry(); lg.setAttribute("position", new THREE.Float32BufferAttribute(lp, 3));
  const line = new THREE.Line(lg, new THREE.LineBasicMaterial({ color: COL.yel }));
  const grp = new THREE.Group(); grp.add(m); grp.add(line); world.add(grp); return grp;
})();
const qTex = ctex(32, 40, (g) => { ptext(g, "?", 16, 2, 34, "#ffd84a", "center", "#1a1020"); }); qTex.redraw(1);
const qmark = new THREE.Mesh(new THREE.PlaneGeometry(3.2, 4), basic(0xffffff, { map: qTex.tex, transparent: true })); qmark.position.set(-6.0, 3.4, -GS * 2.3); world.add(qmark);
const whereTex = ctex(64, 20, (g) => { g.fillStyle = "#1a1020"; g.fillRect(0, 0, 64, 20); ptext(g, "WHERE", 32, 5, 10, "#ffd84a", "center", null); }); whereTex.redraw(1);
const whereSign = new THREE.Mesh(new THREE.PlaneGeometry(2.6, 0.8), basic(0xffffff, { map: whereTex.tex })); whereSign.position.set(-6.5, 6.3, -GS * 1.7); world.add(whereSign);
// Cree, Creedom's mascot, in 3D: built to the model sheet (bean body, no neck, wider at the bottom; eyes 31% down,
// 23% of his width each, centres 36% apart; pale-pink eye rims, big glossy pupils, two catchlights; small open beak)
function creeFace(happy) {
  return ctex(1024, 512, (g) => {
    const U = 1024, cx = U / 2;                                   // the face sits at u = 0.5 (front)
    const eyeY = 512 * 0.31, sep = 0.118 * U / 2, er = 0.047 * U;
    // blush
    g.fillStyle = "rgba(255,170,210,0.75)";
    for (const sx of [-1, 1]) { g.beginPath(); g.ellipse(cx + sx * (sep + er * 0.9), eyeY + er * 1.55, er * 0.75, er * 0.42, 0, 0, Math.PI * 2); g.fill(); }
    for (const sx of [-1, 1]) {
      const x = cx + sx * sep;
      if (happy) {                                                // happy ^^ eyes
        g.strokeStyle = "#1a0f14"; g.lineWidth = er * 0.32; g.lineCap = "round";
        g.beginPath(); g.arc(x, eyeY + er * 0.35, er * 0.8, Math.PI * 1.12, Math.PI * 1.88); g.stroke();
      } else {
        g.fillStyle = "#f6d8e6"; g.beginPath(); g.ellipse(x, eyeY, er * 1.12, er * 1.18, 0, 0, Math.PI * 2); g.fill();   // pale-pink rim
        g.fillStyle = "#ffffff"; g.beginPath(); g.ellipse(x, eyeY, er, er * 1.06, 0, 0, Math.PI * 2); g.fill();
        g.fillStyle = "#0b0b0b"; g.beginPath(); g.ellipse(x + sx * er * 0.08, eyeY + er * 0.06, er * 0.74, er * 0.8, 0, 0, Math.PI * 2); g.fill();
        g.fillStyle = "#ffffff"; g.beginPath(); g.arc(x + er * 0.28, eyeY - er * 0.3, er * 0.27, 0, Math.PI * 2); g.fill();   // big catchlight, upper right
        g.beginPath(); g.arc(x - er * 0.26, eyeY + er * 0.36, er * 0.12, 0, Math.PI * 2); g.fill();                         // small, lower left
      }
    }
    // beak: small rounded yellow-orange, open in a smile, red inside
    const by = eyeY + er * 1.05, bw = er * 0.9;
    g.fillStyle = "#F2A516"; g.beginPath(); g.moveTo(cx - bw, by); g.quadraticCurveTo(cx, by - bw * 0.55, cx + bw, by); g.quadraticCurveTo(cx, by + bw * 0.25, cx - bw, by); g.fill();
    g.fillStyle = "#FFC21A"; g.beginPath(); g.moveTo(cx - bw * 0.92, by - 2); g.quadraticCurveTo(cx, by - bw * 0.48, cx + bw * 0.92, by - 2); g.quadraticCurveTo(cx, by + bw * 0.12, cx - bw * 0.92, by - 2); g.fill();
    g.fillStyle = "#D81F3C"; g.beginPath(); g.moveTo(cx - bw * 0.6, by + 2); g.quadraticCurveTo(cx, by + bw * 0.95, cx + bw * 0.6, by + 2); g.closePath(); g.fill();
    g.fillStyle = "#FFC21A"; g.beginPath(); g.moveTo(cx - bw * 0.62, by + 2); g.quadraticCurveTo(cx, by + bw * 1.15, cx + bw * 0.62, by + 2); g.quadraticCurveTo(cx, by + bw * 0.98, cx - bw * 0.62, by + 2); g.fill();
  });
}
const CREE_OPEN = creeFace(false), CREE_HAPPY = creeFace(true);
// egg / bean profile: widest about two-thirds down, round top, flat-ish bottom
const creeProfile = []; for (let i = 0; i <= 24; i++) { const a = -Math.PI / 2 + (i / 24) * Math.PI; const y = Math.sin(a); const k = y < -0.2 ? 1.0 : 1 - 0.13 * (y + 0.2); creeProfile.push(new THREE.Vector2(Math.max(0.001, Math.cos(a) * 0.74 * k), (y + 1) * 0.72)); }
const creeBodyGeo = new THREE.LatheGeometry(creeProfile, 40, -Math.PI, Math.PI * 2);
const creeMat = () => new THREE.MeshLambertMaterial({ color: 0xF343A2, emissive: 0x6a0d40 });
function makeCree() {
  const g = new THREE.Group();
  const body = new THREE.Mesh(creeBodyGeo, creeMat()); body.position.y = -0.72; g.add(body);
  const faceMat = new THREE.MeshBasicMaterial({ map: CREE_OPEN.tex, transparent: true, alphaTest: 0.02 });
  const face = new THREE.Mesh(creeBodyGeo, faceMat); face.scale.setScalar(1.006); face.position.y = -0.72 * 1.006; g.add(face);
  for (const sx of [-1, 1]) {
    const pivot = new THREE.Group(); pivot.position.set(sx * 0.66, -0.12, 0.02); pivot.name = sx < 0 ? "wl" : "wr"; g.add(pivot);
    const wing = new THREE.Mesh(new THREE.SphereGeometry(0.2, 14, 10), creeMat()); wing.scale.set(0.62, 1.15, 0.7); wing.position.set(sx * 0.08, -0.12, 0); pivot.add(wing);
    const foot = new THREE.Mesh(new THREE.SphereGeometry(0.2, 14, 10), new THREE.MeshLambertMaterial({ color: 0xFFC21A, emissive: 0x5a3a00 })); foot.scale.set(1.15, 0.55, 1.55); foot.position.set(sx * 0.27, -0.72, 0.16); g.add(foot);
  }
  g.userData = { faceMat };
  return g;
}
const cree = makeCree(); world.add(cree);
const creeEnd = makeCree(); room.add(creeEnd); creeEnd.scale.setScalar(0.55);
function creeExpress(c, t, waveArm = false) {
  const k = beatK(t), e = hit(t);
  c.userData.faceMat.map = (k % 4 === 2 || (k % 8 === 5)) ? CREE_HAPPY.tex : CREE_OPEN.tex;
  const wl = c.getObjectByName("wl"), wr = c.getObjectByName("wr");
  const fl = Math.sin(t * 16) * 0.35;
  wl.rotation.z = -0.25 - fl * 0.5; wr.rotation.z = waveArm ? 2.0 + Math.sin(t * 12) * 0.4 : 0.25 + fl * 0.5;
  wr.children[0].position.set(waveArm ? 0.16 : 0.08, waveArm ? -0.2 : -0.12, waveArm ? 0.1 : 0);
}
const beam = new THREE.Mesh(new THREE.ConeGeometry(1.4, 1, 16, 1, true), basic(COL.pink, { transparent: true, opacity: 0.35, side: THREE.DoubleSide, depthWrite: false }));
beam.geometry.translate(0, -0.5, 0); beam.geometry.rotateX(-Math.PI / 2); world.add(beam);
// the flag card on 0:02, then the fix
const cardTex = ctex(160, 100, (g, mode) => {
  const fix = mode === "fix";
  g.fillStyle = fix ? "#fdf1f6" : "#2a0e1a"; g.fillRect(0, 0, 160, 100);
  g.fillStyle = fix ? "#F343A2" : "#eb3c46"; g.fillRect(0, 0, 160, 6); g.fillRect(0, 94, 160, 6); g.fillRect(0, 0, 6, 100); g.fillRect(154, 0, 6, 100);
  if (!fix) { ptext(g, "0:02", 80, 16, 16, "#ffd84a"); ptext(g, "WEAK HOOK", 80, 42, 10, "#ffffff"); ptext(g, "the payoff", 80, 62, 8, "#ffc6e0", "center", null); ptext(g, "comes too late", 80, 76, 8, "#ffc6e0", "center", null); }
  else { ptext(g, "FIX:", 80, 16, 12, "#F343A2", "center", null); ptext(g, "SHOW THE", 80, 40, 10, "#1a1020", "center", null); ptext(g, "RESULT FIRST", 80, 58, 10, "#1a1020", "center", null); ptext(g, "before you post", 80, 80, 7, "#8a3a72", "center", null); }
});
const card = new THREE.Mesh(new THREE.PlaneGeometry(2.3, 1.44), basic(0xffffff, { map: cardTex.tex, transparent: true, depthTest: false })); card.renderOrder = 10; world.add(card);
// sparkles on the fixed gate
const sparkGeo = new THREE.BufferGeometry(); { const r = rng(8), a = []; for (let i = 0; i < 70; i++) a.push((r() - 0.5) * 6, r() * 4.2, -GS * 2 + (r() - 0.5) * 0.8); sparkGeo.setAttribute("position", new THREE.Float32BufferAttribute(a, 3)); }
const sparks = new THREE.Points(sparkGeo, new THREE.PointsMaterial({ color: COL.yel, size: 3, sizeAttenuation: false, transparent: true })); world.add(sparks);
// the score panel
const scoreTex = ctex(140, 90, (g, v) => {
  g.fillStyle = "#fdf1f6"; g.fillRect(0, 0, 140, 90); g.fillStyle = "#F343A2"; g.fillRect(0, 0, 140, 5); g.fillRect(0, 85, 140, 5); g.fillRect(0, 0, 5, 90); g.fillRect(135, 0, 5, 90);
  ptext(g, "HOOK SCORE", 70, 12, 8, "#8a3a72", "center", null);
  ptext(g, v, 62, 28, 24, "#1a1020", "center", null); ptext(g, "/5", 112, 40, 10, "#b48aa8", "center", null);
  g.fillStyle = "#1a1020"; g.fillRect(40, 68, 60, 14); ptext(g, "EXAMPLE", 70, 71, 7, "#ffc6e0", "center", null);
});
const scorePanel = new THREE.Mesh(new THREE.PlaneGeometry(3.2, 2.06), basic(0xffffff, { map: scoreTex.tex, transparent: true, depthTest: false })); scorePanel.renderOrder = 10; world.add(scorePanel);

// =============================================================== POSES (all functions of t)
const S1 = bt(1, 2);                         // fly into the phone ends here: the world appears
const RUN1 = kidx(2, 0), RUN2 = kidx(8, 2), DROPK = [kidx(3, 0), kidx(3, 1), kidx(3, 2), kidx(3, 3)];
const inWorld = (t) => t >= S1 && t < D[11];

function crowdPose(t) {
  const run2 = t >= bt(8, 2);
  let lead = 0;
  viewers.forEach((v, i) => {
    const x = -1.35 + v.lane * 0.9 + (v.row % 2) * 0.25;
    let z, y = 0, rotY = Math.PI, vis = true, sc = 1;
    if (t < D[2]) { z = 2.5 + v.row * 1.1; }                 // waiting at the start
    else if (!run2) {
      const s = stepsSince(t, RUN1, 4);                         // 4 beats to reach the 0:02 gate
      z = 2.5 + v.row * 1.1 - s * ((GS * 2 + 2.5 - 0.6) / 4);
      y = s < 4 ? hop(t, 0.35) : hop(t, 0.08);
      if (!KEEP.has(i)) {
        const kd = DROPK[v.lane];
        const [k] = phase(t);
        if (k >= kd) {
          const ft = t - B[kd];
          rotY = 0;                                               // turns round to face us (sad face)
          z += ft * 7; y = Math.abs(Math.sin(ft * 9)) * 0.4; sc = Math.max(0, 1 - ft / 0.7);
          if (ft > 0.7) vis = false;
        }
      }
      if (t >= D[8] && !KEEP.has(i)) vis = false;
    } else {
      const s = stepsSince(t, RUN2);
      z = 2.5 + v.row * 1.1 - s * 3.4; y = hop(t, 0.35);
      if (i === 0) lead = z;
    }
    v.g.visible = vis; v.g.position.set(x, y, z); v.g.rotation.y = rotY; v.g.scale.setScalar(sc * (1 + 0.08 * hit(t)));
    const [, p] = phase(t); const sw = Math.sin(p * Math.PI) * 0.12;
    v.legL.position.y = 0.13 + (beatK(t) % 2 ? sw : 0); v.legR.position.y = 0.13 + (beatK(t) % 2 ? 0 : sw);
  });
  // puffs at the beat each leaver goes
  puffs.forEach((pf, j) => {
    const kd = DROPK[j % 4]; const ft = t - B[kd];
    pf.visible = !run2 && ft >= 0 && ft < 0.35;
    if (pf.visible) { const x = -1.35 + (j % 4) * 0.9, z = -GS * 2 + 0.6 + (j > 3 ? 1.1 : 0); pf.children.forEach((m, q) => { const a = (q / 8) * Math.PI * 2, r = 0.2 + ft * 3.2; m.position.set(x + Math.cos(a) * r, 0.9 + Math.sin(a) * r, z); m.scale.setScalar(1 - ft / 0.35); }); }
  });
  return lead;
}

function worldPose(t) {
  const e = hit(t), k = beatK(t);
  lamps.forEach((l) => { const on = (l.i + (l.side > 0 ? 1 : 0) + Math.max(0, k)) % 2 === 0; const b = on ? 0.35 + 0.65 * e : 0.25; l.head.material.color.setRGB(1 * b + 0.15, 0.85 * b + 0.1, 0.3 * b); });
  gates.forEach((gt, i) => {
    const pulse = 1 + 0.06 * e;
    gt.g.scale.set(pulse, pulse, 1);
    let c = COL.pink;
    if (i === 1 && t >= bt(6, 3) && t < D[8]) c = (k % 2 ? COL.red : 0xff5a64);
    if (i === 1 && t >= D[8]) c = COL.yel;
    if (t >= D[6] && t < D[7] && i === clamp(k - kidx(6, 0), 0, 3)) c = COL.white;
    gt.mat.color.set(c);
    gt.lt.redraw(i === 1 && t >= bt(6, 3) ? (t >= D[8] ? "y" : "r") : "p", i === 1 && t >= bt(6, 3) ? (t >= D[8] ? "#ffd84a" : "#eb3c46") : "#ffc6e0");
  });
  // retention ridge rises, ? pops
  const rise = pr(t, D[4] - 0.1, 0.7, "back");
  ridge.visible = t >= D[4] - 0.1; ridge.scale.y = Math.max(0.001, rise * (1 + 0.03 * e));
  whereSign.visible = t >= bt(4, 2) && t < D[5]; whereSign.scale.setScalar(pr(t, bt(4, 2), 0.25, "back"));
  qmark.visible = t >= D[5] && t < D[6] + 0.3; qmark.scale.setScalar(pr(t, D[5], 0.3, "back") * (1 + 0.1 * e)); qmark.position.y = 3.4 + hop(t, 0.3);
  // Cree flies in, then scans one gate per beat
  cree.visible = t >= D[6] - 0.3 && t < D[11];
  if (cree.visible) {
    let cx = 2.6, cy = 2.4, cz = -3.2;
    if (t < D[6]) { const f = pr(t, D[6] - 0.3, 0.3, "out"); cx = lerp(8, 2.6, f); cy = lerp(9, 2.4, f); }
    if (t >= D[9]) { cx = 3.3; cz = -4 + Math.min(0, (crowdLead - 2.5) * 0.9); cy = 2.6; }
    cy += hop(t, 0.35);
    cree.position.set(cx, cy, cz);
    cree.rotation.y = t < D[7] ? -0.35 : -0.25;
    const sq = 0.1 * e; cree.scale.set(1 + sq, 1 - sq, 1 + sq);
    creeExpress(cree, t);
  }
  const scanning = t >= D[6] && t < D[7];
  beam.visible = scanning;
  if (scanning) {
    const [kk, p] = phase(t);
    const tf = clamp(kk - kidx(6, 0) + E.sm(p), 0, 3.4);
    const target = new THREE.Vector3(0, 1.4, -GS * (1 + tf));
    beam.position.copy(cree.position); beam.lookAt(target);
    beam.scale.set(1, 1, cree.position.distanceTo(target));
    beam.material.opacity = 0.25 + 0.2 * e;
  }
  // flag card -> fix card
  card.visible = t >= bt(7, 2) && t < D[9];
  if (card.visible) {
    cardTex.redraw(t >= bt(8, 0) + 0.3 ? "fix" : "flag", t >= bt(8, 0) + 0.3 ? "fix" : "flag");
    const s = pr(t, bt(7, 2), 0.3, "back") * (t >= bt(8, 0) + 0.3 ? pr(t, bt(8, 0) + 0.3, 0.25, "back") : 1);
    card.scale.setScalar(Math.max(0.001, s) * (1 + 0.04 * e));
    card.position.set(0.2, 2.1 + hop(t, 0.08), -GS * 2 + 0.4);
    card.quaternion.copy(camera.quaternion);
  }
  sparks.visible = t >= D[8] && t < D[11];
  if (sparks.visible) { sparks.material.opacity = 0.5 + 0.5 * Math.sin(t * 14); sparks.position.y = (t * 0.6) % 1; }
  scorePanel.visible = t >= D[10] - 0.1 && t < D[11];
  if (scorePanel.visible) {
    const v = (4.2 * pr(t, D[10], 0.9, "out")).toFixed(1);
    scoreTex.redraw(v, v);
    scorePanel.scale.setScalar(pr(t, D[10] - 0.1, 0.3, "back") * (1 + 0.04 * e));
    scorePanel.position.set(0, 3.6 + hop(t, 0.1), crowdLead - 1.0);
    scorePanel.quaternion.copy(camera.quaternion);
  }
  // other billboards face the camera
  [qmark, whereSign].forEach((b) => b.quaternion.copy(camera.quaternion));
}

let crowdLead = 0;
function roomPose(t) {
  const e = hit(t), k = beatK(t);
  const end = t >= D[11];
  screenTex.redraw(end ? "logo" : "reel", end ? "logo" : "reel");
  if (end && logoImg.complete && screenTex.key === "logo" && !screenTex.logoDone) {
    const g = screenTex.g; g.fillStyle = "#fdf1f6"; g.fillRect(0, 0, 90, 176);
    g.imageSmoothingEnabled = true; g.drawImage(logoImg, 6, 70, 78, 78 * logoImg.height / logoImg.width); g.imageSmoothingEnabled = false;
    ptext(g, "TEST YOUR", 45, 110, 6, "#1a1020", "center", null); ptext(g, "REEL", 45, 120, 6, "#F343A2", "center", null);
    screenTex.tex.needsUpdate = true; screenTex.logoDone = true;
  }
  if (!end) screenTex.logoDone = false;
  phone.scale.set(1 + 0.02 * e, 1 - 0.02 * e, 1);
  screenGlow.position.set(-0.3, 1, 0.8); screenGlow.intensity = 2.2 + 2.5 * e;
  // the thumb: idle bob, squash on every beat, leans in toward the screen on the beats of bar 1-2
  let lean = 0;
  if (t >= D[0] && t < S1) { const [, p] = phase(t); lean = Math.sin(clamp(p * 2) * Math.PI) * (k % 2 === 0 ? 0.32 : 0.12); }
  thumb.visible = !end;
  thumb.position.set(0.62 - lean, hop(t, 0.12), 0.45);
  thumb.rotation.z = lean * 0.6;
  const sq = 0.08 * e; thumbBody.scale.set(1 + sq, 1 - sq, 1 + sq);
  faceTex.redraw(t >= D[1] && k % 2 === 0 ? "look" : "n", t >= D[1] && k % 2 === 0 ? "look" : "n");
  sweat.visible = t >= D[1]; sweat.position.y = 0.95 - ((t * 0.8) % 0.5);
  dust.rotation.y = t * 0.05; dust.position.y = Math.sin(t * 0.7) * 0.05;
  creeEnd.visible = end;
  if (end) { const sq = 0.1 * e; creeEnd.position.set(0.4, 0.42 + hop(t, 0.18), 0.45); creeEnd.rotation.y = -0.35; creeEnd.scale.set(0.55 * (1 + sq), 0.55 * (1 - sq), 0.55 * (1 + sq)); creeExpress(creeEnd, t, true); }
}

// camera: one continuous move per section, pushing in on whatever just arrived; FOV punches on the beat
function poseCamera(t) {
  let pos, look, fov = 50;
  if (t < S1) {
    pos = kf(t, [[0, [0.2, 1.25, 4.6]], [D[0], [0.35, 1.2, 3.3], "sm"], [D[1], [0.8, 1.15, 1.75], "io"], [D[1] + 0.35, [0.15, 1.05, 1.6], "io"], [S1, [-0.3, 0.93, 0.18], "in"]]);
    look = kf(t, [[0, [0.1, 1.0, 0]], [D[0], [0.3, 1.0, 0]], [D[1], [0.62, 0.95, 0.45], "io"], [D[1] + 0.35, [-0.3, 0.93, 0], "io"], [S1, [-0.3, 0.93, 0], "in"]]);
    fov = kf(t, [[0, 50], [D[1] + 0.35, 46], [S1, 30, "in"]]);
  } else if (t < D[11]) {
    const L = crowdLead;
    const keys = [
      [S1, [0, 14, 10]], [D[2], [0, 3.2, 7.5], "out"],                                      // fly in over the gates, settle behind the crowd
      [D[3] - 0.05, [0.2, 2.0, -5.5], "io"],                                                 // follow the crowd toward 0:02
      [bt(3, 1), [1.6, 2.4, -6.8], "io"], [D[4] - 0.05, [1.4, 2.3, -7.2], "sm"],           // zoom on gate 0:02 as they leave
      [bt(4, 1), [6.2, 4.6, -3.5], "io"], [D[5] - 0.05, [5.6, 4.4, -5], "sm"],             // swing to the side: the ridge rises
      [bt(5, 1), [3.6, 6.4, -1.5], "io"], [D[6] - 0.05, [2.6, 6.6, -3.2], "sm"],           // push toward the cliff, the ?
      [bt(6, 0) + 0.15, [1.4, 3.1, 1.6], "io"], [D[7] - 0.05, [1.8, 3.6, 0.4], "sm"],      // Cree arrives, then follow the beam
      [D[7] + 0.4, [0, 9.5, 5], "out"], [bt(7, 2), [0, 9.0, 4.5], "sm"],                   // 0: pull back high
      [bt(7, 3), [0.4, 2.9, -6.5], "io"], [D[9] - 0.05, [0.3, 2.9, -6.8], "sm"],           // zoom onto the flag card, hold through the fix
    ];
    if (t < D[9]) { pos = kf(t, keys); }
    else {                                                                                  // follow the march, then rise above it
      const follow = [0.4, 2.3, L + 5.2], rise = [0.4, 5.6, L + 7.5];
      pos = kf(t, [[D[9], [0.3, 2.9, -6.8]], [D[9] + 0.5, follow, "io"], [D[10] - 0.05, follow, "lin"], [D[10] + 0.5, rise, "io"], [D[11], rise, "lin"]]);
      if (t > D[9] + 0.5) pos = (t < D[10] - 0.05) ? follow : (t < D[10] + 0.5 ? kf(t, [[D[10] - 0.05, follow], [D[10] + 0.5, rise, "io"]]) : rise);
    }
    const lk = [
      [S1, [0, 0, -18]], [D[2], [0, 1, -6]], [D[3] - 0.05, [0, 1.1, -12]],
      [bt(3, 1), [0, 1.4, -12]], [D[4] - 0.05, [0, 1.4, -12]],
      [bt(4, 1), [-6.5, 2.6, -11]], [D[5] - 0.05, [-6.5, 2.4, -12]],
      [bt(5, 1), [-6.2, 2.6, -13]], [D[6] - 0.05, [-6.2, 2.9, -13]],
      [bt(6, 0) + 0.15, [2.4, 3.2, -3.2]], [D[7] - 0.05, [0, 2.4, -15]],
      [D[7] + 0.4, [0, 0, -12]], [bt(7, 2), [0, 0, -12]],
      [bt(7, 3), [0.2, 2.5, -12]], [D[9] - 0.05, [0.2, 2.5, -12]],
    ];
    look = t < D[9] ? kf(t, lk) : (t < D[10] ? [0, 1.2, L - 6] : [0, 3.4, L - 6]);
    if (t >= D[9] && t < D[9] + 0.5) look = kf(t, [[D[9], [0.2, 2.5, -12]], [D[9] + 0.5, [0, 1.2, L - 6], "io"]]);
    fov = 50;
  } else {
    pos = kf(t, [[D[11], [-0.3, 0.95, 0.5]], [D[11] + 0.9, [0.2, 1.3, 3.6], "out"], [C.dur, [0.2, 1.35, 3.9], "lin"]]);
    look = [0.05, 0.85, 0];
    fov = 50;
  }
  const e = hit(t);
  camera.fov = fov - 2.2 * e;
  const [k] = phase(t);
  const sh = (k - 3) % 4 === 0 ? e * 0.03 : 0;
  camera.position.set(pos[0] + sh, pos[1] + sh * 0.6, pos[2]);
  camera.lookAt(look[0], look[1], look[2]);
  camera.updateProjectionMatrix();
}

let ready = false;
function renderAt(t) {
  if (!ready) return;
  t = Math.max(0, Math.min(t, C.dur));
  const w = inWorld(t);
  room.visible = !w; world.visible = w;
  scene.fog = w ? new THREE.Fog(0x2a1448, 18, 75) : null;
  if (w) crowdLead = crowdPose(t);
  poseCamera(t);
  if (w) worldPose(t); else roomPose(t);
  stars.rotation.y = t * 0.01;
  renderer.render(scene, camera);
}
window.__render3 = renderAt;
window.addEventListener("hf-seek", (e) => renderAt(e.detail.time));

(async () => {
  await document.fonts.load(`10px ${PIX}`);
  await document.fonts.ready;
  if (!logoImg.complete) await new Promise((r) => { logoImg.onload = r; logoImg.onerror = r; });
  // redraw every text texture now that the pixel font is in
  [screenTex, faceTex, vFace, qTex, whereTex, cardTex, scoreTex].forEach((o) => { o.key = null; });
  CREE_OPEN.redraw(1); CREE_HAPPY.redraw(1);
  gates.forEach((g) => { g.lt.key = null; });
  screenTex.redraw("reel", "reel"); faceTex.redraw("n", "n"); vFace.redraw("sad", "sad"); qTex.redraw(1); whereTex.redraw(1);
  ready = true;
  renderer.compile(scene, camera);
  const tl = window.__timelines && window.__timelines.main;
  renderAt(tl ? tl.time() : 0);
  window.__sceneReady && window.__sceneReady();
})();
