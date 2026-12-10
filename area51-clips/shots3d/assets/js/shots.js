// Area 51 shorts: the 3D insert shots, back to back in one master (each shot has a 0.2 s pad before and after).
// The list (name, seconds) comes from ../../plan/shots.json so the cut plan and the render stay in step.
import * as THREE from "three";
import { W, H, U, clamp, lerp, win, ease, easeIO, rng, sstep, makeSky, Shadow, Post, Geo, litMat, glowDisc, beamCone, Puffs, canvasTex, HWY_Z, GATE_Z } from "./engine.js";
import { gy, buildTerrain, buildRoads, buildPlants, buildGate, buildBase, hwySign, vehicle, ufo, alien, phone, font, shop, shelf, listenRoom } from "./world.js";

await document.fonts.load('800 40px "Barlow Condensed"');
const PAD = .2;
const LIST = window.__SHOT_LIST || (await (await fetch("shots.json")).json());
const SLOTS = []; { let t = 0; for (const [name, d, shot] of LIST) { SLOTS.push({ name, shot: shot || name, t0: t, dur: d }); t += d + 2 * PAD; } }
export const TOTAL = SLOTS[SLOTS.length - 1].t0 + SLOTS[SLOTS.length - 1].dur + 2 * PAD;

const canvas = document.getElementById("gl");
const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, preserveDrawingBuffer: true });
renderer.setSize(W, H, false); renderer.setPixelRatio(1); renderer.outputColorSpace = THREE.LinearSRGBColorSpace; renderer.autoClear = true;
const scene = new THREE.Scene(), camera = new THREE.PerspectiveCamera(50, W / H, .3, 6000);
const V = (x, y, z) => new THREE.Vector3(x, y, z);

// ---------------------------------------------------------------- light presets (display colours)
const ENV = {
  day: { zen: [.16, .38, .72], hor: [.74, .82, .88], cd: [.78, .8, .84], cl: [.97, .97, .95], ca: .55, cs: .006, ck: .22, sun: [.5, .72, .48], sunC: [.74, .68, .57], sky: [.3, .34, .42], gnd: [.26, .2, .14],
    rim: [.2, .22, .26], fog: [.74, .8, .86], fogD: .00062, glow: [.5, .44, .3], emis: 0, stars: 0 },
  gold: { zen: [.2, .3, .55], hor: [.98, .66, .38], cd: [.42, .3, .36], cl: [1, .7, .45], ca: .7, cs: .006, ck: .3, sun: [-.74, .2, -.62], sunC: [.86, .52, .27], sky: [.27, .27, .36], gnd: [.2, .14, .12],
    rim: [.6, .34, .17], fog: [.8, .56, .4], fogD: .00072, glow: [.75, .4, .16], emis: .5, stars: 0 },
  dusk: { zen: [.06, .09, .25], hor: [.62, .36, .34], cd: [.14, .12, .22], cl: [.6, .36, .36], ca: .6, cs: .006, ck: .3, sun: [-.76, .1, -.6], sunC: [.4, .32, .42], sky: [.2, .22, .34], gnd: [.1, .08, .1],
    rim: [.5, .3, .3], fog: [.36, .27, .36], fogD: .00085, glow: [.7, .3, .2], emis: 1.5, stars: .6 },
  night: { zen: [.012, .022, .07], hor: [.06, .1, .2], cd: [.03, .04, .08], cl: [.12, .15, .24], ca: .5, cs: .005, ck: .3, sun: [.4, .62, .5], sunC: [.24, .3, .46], sky: [.075, .1, .17], gnd: [.03, .035, .05],
    rim: [.14, .2, .32], fog: [.045, .07, .14], fogD: .0011, glow: [0, 0, 0], emis: 2.2, stars: 1 },
};
function setEnv(e, k = {}) {
  const s = (u, c) => U[u].value.set(c[0], c[1], c[2]);
  s("uZenC", e.zen); s("uHorC", e.hor); s("uCloudD", e.cd); s("uCloudL", e.cl); s("uSunC", e.sunC); s("uSkyC", e.sky); s("uGndC", e.gnd); s("uRimC", e.rim); s("uFogC", e.fog); s("uSunGlow", e.glow);
  U.uSun.value.set(...(k.sun || e.sun)).normalize(); U.uCloudAmt.value = e.ca; U.uCloudSp.value = e.cs; U.uCloudK.value = e.ck; U.uFogD.value = k.fogD || e.fogD; U.uEmis.value = e.emis; U.uStars.value = e.stars;
  U.uMoon.value.set(.4, .62, .5); U.uWorld.value = 1; U.uToon.value = .5;
  post.comp.uniforms.bloom.value = k.bloom == null ? .55 : k.bloom;
}
const shake = (s, a) => [(Math.sin(s * 7.3) + Math.sin(s * 12.1 + 1.3)) * a, (Math.sin(s * 9.1 + 2) + Math.sin(s * 14.3 + .7)) * a * .7, (Math.sin(s * 6.1 + 4) + Math.sin(s * 11.3)) * a * .5];
function cam(p, t, fov, roll = 0, near = .3) { camera.position.set(p[0], p[1], p[2]); camera.up.set(Math.sin(roll), Math.cos(roll), 0); camera.fov = fov; camera.near = near; camera.updateProjectionMatrix(); camera.lookAt(t[0], t[1], t[2]); }
const L3 = (a, b, x) => [lerp(a[0], b[0], x), lerp(a[1], b[1], x), lerp(a[2], b[2], x)];
const add3 = (a, b) => [a[0] + b[0], a[1] + b[1], a[2] + b[2]];

// ---------------------------------------------------------------- build
const sky = makeSky(); scene.add(sky);
const shadow = new Shadow(renderer), post = new Post(renderer);
const terrain = buildTerrain(); scene.add(terrain);
const roads = buildRoads(); roads.forEach((m) => scene.add(m));
scene.add(buildPlants());
const gate = buildGate(); scene.add(gate.group);
const base = buildBase(); scene.add(base.group);
const sign = hwySign(); sign.position.set(150, 0, HWY_Z + 8.5); sign.rotation.y = -Math.PI / 2; scene.add(sign);
const suv = vehicle({ col: [.15, .2, .31] }), truck = vehicle({ col: [.9, .9, .88], pickup: true, bar: true }), truck2 = vehicle({ col: [.9, .9, .88], pickup: true, bar: true }), jeep = vehicle({ col: [.26, .3, .22] });
scene.add(suv, truck, truck2, jeep);
const saucer = ufo(); scene.add(saucer);
const beam = beamCone(1.3, 7.5, 1, [.45, 1, .8], .5); scene.add(beam);
const grey = alien(); scene.add(grey);
const dust = new Puffs(150, [.84, .72, .54]), smoke = new Puffs(70, [.2, .2, .22]); scene.add(dust.mesh, smoke.mesh);
// point glows: beacons and lamps (reused per shot)
const glows = []; for (let i = 0; i < 90; i++) { const m = glowDisc(1, [1, 1, 1], 1); m.visible = false; scene.add(m); glows.push(m); }
let gk = 0;
function glow(x, y, z, r, c, o) { if (gk >= glows.length || o <= .004) return; const m = glows[gk++]; m.visible = true; m.position.set(x, y, z); m.scale.setScalar(r); m.material.uniforms.uC.value.set(c[0], c[1], c[2]); m.material.uniforms.uO.value = o; }
// flat ground marks (GPS dot, ping rings, beam pool)
const ringGeo = (r0, r1) => { const p = [], a = [], n = 48; for (let i = 0; i < n; i++) { const t0 = i / n * 6.2832, t1 = (i + 1) / n * 6.2832; p.push(Math.cos(t0) * r0, 0, Math.sin(t0) * r0, Math.cos(t0) * r1, 0, Math.sin(t0) * r1, Math.cos(t1) * r1, 0, Math.sin(t1) * r1, Math.cos(t0) * r0, 0, Math.sin(t0) * r0, Math.cos(t1) * r1, 0, Math.sin(t1) * r1, Math.cos(t1) * r0, 0, Math.sin(t1) * r0); a.push(1, 1, 1, 1, 1, 1); } return [p, a]; };
import { glowMesh } from "./engine.js";
const rings = []; for (let i = 0; i < 6; i++) { const [p, a] = ringGeo(.86, 1); const m = glowMesh(p, a, [.3, .6, 1], 1); m.visible = false; scene.add(m); rings.push(m); }
const discs = []; for (let i = 0; i < 3; i++) { const [p, a] = ringGeo(0, 1); const m = glowMesh(p, a, [.3, .6, 1], 1); m.visible = false; scene.add(m); discs.push(m); }
// labels that face the camera (canvas text)
function label(text, col = "#ffffff", bg = "rgba(8,12,20,.82)") {
  const tex = canvasTex(640, 150, (c, w, h) => { c.clearRect(0, 0, w, h); c.fillStyle = bg; c.beginPath(); c.roundRect(6, 14, w - 12, h - 28, 26); c.fill(); c.strokeStyle = col; c.lineWidth = 5; c.stroke(); c.fillStyle = col; c.textAlign = "center"; c.textBaseline = "middle"; font(c, 84); c.fillText(text, w / 2, h / 2 + 5, w - 60); });
  const g = new Geo(); g.mat = [1, 0]; g.quad([-3.2, -.75, 0], [3.2, -.75, 0], [3.2, .75, 0], [-3.2, .75, 0], [1, 1, 1], { uv: [[0, 0], [1, 0], [1, 1], [0, 1]] });
  const m = g.mesh(litMat({ map: tex, cut: true })); m.material.uniforms = Object.assign({}, m.material.uniforms, { uFogD: { value: 0 }, uEmis: { value: 1 }, uSunC: { value: V(0, 0, 0) }, uSkyC: { value: V(0, 0, 0) }, uGndC: { value: V(0, 0, 0) }, uRimC: { value: V(0, 0, 0) }, uShK: { value: 0 } });
  m.visible = false; m.renderOrder = 40; m.material.depthTest = false; scene.add(m); return m;
}
const LAB = { gps: label("GPS: STILL ON HIGHWAY", "#5fb0ff"), real: label("ACTUAL LOCATION", "#ffd23a") };
function showLabel(m, p, size, k = 1) { m.visible = k > .01; m.position.set(p[0], p[1], p[2]); m.quaternion.copy(camera.quaternion); m.scale.setScalar(size * (.6 + .4 * ease(k))); }
// the phone and its screens
const ph = phone((c, w, h, mode, s) => {
  c.fillStyle = "#0d1118"; c.fillRect(0, 0, w, h);
  c.textBaseline = "middle"; c.textAlign = "left"; c.fillStyle = "#e8edf5"; font(c, 34); c.fillText("9:41", 34, 44);
  const bars = (x, label2) => { for (let i = 0; i < 4; i++) { c.fillStyle = "#39414f"; c.fillRect(x + i * 13, 54 - i * 7, 9, 8 + i * 7); } c.strokeStyle = "#ff4d3d"; c.lineWidth = 5; c.beginPath(); c.moveTo(x - 4, 22); c.lineTo(x + 54, 62); c.stroke(); };
  bars(w - 190); bars(w - 118); c.fillStyle = "#39414f"; c.fillRect(w - 56, 32, 34, 22);
  if (mode === "sim") {
    c.textAlign = "center"; c.fillStyle = "#8a93a3"; font(c, 44); c.fillText("MOBILE NETWORK", w / 2, 190);
    [["SIM 1", 330], ["SIM 2", 640]].forEach(([n, y], i) => { const k = ease(win(s, .25 + i * .45, .7 + i * .45));
      c.fillStyle = "#161c27"; c.beginPath(); c.roundRect(40, y - 110, w - 80, 250, 30); c.fill(); c.strokeStyle = `rgba(255,77,61,${k})`; c.lineWidth = 6; c.stroke();
      c.textAlign = "left"; c.fillStyle = "#e8edf5"; font(c, 60); c.fillText(n, 80, y - 40);
      for (let b = 0; b < 5; b++) { c.fillStyle = "#39414f"; c.fillRect(w - 250 + b * 34, y - 6 - b * 16, 24, 26 + b * 16); }
      c.fillStyle = `rgba(255,77,61,${k})`; font(c, 76); c.fillText("NO SERVICE", 80, y + 70); });
    c.textAlign = "center"; c.fillStyle = "#8a93a3"; font(c, 40); c.fillText("Emergency calls only", w / 2, 900);
    const b = .5 + .5 * Math.sin(s * 7); c.fillStyle = `rgba(255,77,61,${.35 + .65 * b})`; c.beginPath(); c.arc(w / 2, 1010, 26, 0, 6.3); c.fill();
  } else if (mode === "noroute") {
    c.fillStyle = "#18222c"; c.fillRect(0, 90, w, h - 90);                                  // a map with nothing on it
    c.strokeStyle = "#22303d"; c.lineWidth = 3; for (let i = 0; i < 9; i++) { c.beginPath(); c.moveTo(0, 150 + i * 130 + (i % 2) * 30); c.lineTo(w, 110 + i * 130); c.stroke(); }
    c.strokeStyle = "#e9c65a"; c.lineWidth = 22; c.beginPath(); c.moveTo(-10, 1010); c.lineTo(w + 10, 930); c.stroke();          // the highway, far below
    c.fillStyle = "#101720"; c.beginPath(); c.roundRect(34, 112, w - 68, 96, 48); c.fill(); c.strokeStyle = "#3a4657"; c.lineWidth = 3; c.stroke();
    c.textAlign = "left"; c.fillStyle = "#e8edf5"; font(c, 54); c.fillText("AREA 51", 120, 164); c.strokeStyle = "#8a93a3"; c.lineWidth = 6; c.beginPath(); c.arc(78, 158, 17, 0, 6.3); c.stroke(); c.beginPath(); c.moveTo(90, 171); c.lineTo(102, 184); c.stroke();
    const k1 = ease(win(s, .2, .9)), px = 250, py = 960, dx = 420, dy = 420;
    c.strokeStyle = "#5fb0ff"; c.lineWidth = 12; c.setLineDash([24, 18]); c.beginPath(); c.moveTo(px, py); c.quadraticCurveTo(px + 20, py - 260 * k1, lerp(px, 330, k1), lerp(py, 690, k1)); c.stroke(); c.setLineDash([]);
    c.fillStyle = "#fff"; c.beginPath(); c.arc(px, py, 26, 0, 6.3); c.fill(); c.fillStyle = "#3b8cff"; c.beginPath(); c.arc(px, py, 19, 0, 6.3); c.fill();
    const k2 = ease(win(s, .9, 1.3)); c.fillStyle = `rgba(255,77,61,${k2})`; font(c, 110); c.textAlign = "center"; c.fillText("?", 340, 640);
    const pb = .5 + .5 * Math.sin(s * 5); c.fillStyle = `rgba(255,77,61,${.25 + .2 * pb})`; c.beginPath(); c.arc(dx, dy, 46 + pb * 14, 0, 6.3); c.fill();
    c.fillStyle = "#ff4d3d"; c.beginPath(); c.arc(dx, dy - 34, 34, 0, 6.3); c.fill(); c.beginPath(); c.moveTo(dx - 26, dy - 14); c.lineTo(dx, dy + 30); c.lineTo(dx + 26, dy - 14); c.fill(); c.fillStyle = "#18222c"; c.beginPath(); c.arc(dx, dy - 36, 13, 0, 6.3); c.fill();
    const k = ease(win(s, 1.1, 1.6));
    c.fillStyle = `rgba(16,23,32,${.96 * k})`; c.beginPath(); c.roundRect(34, 1040 + (1 - k) * 60, w - 68, 0, 28); c.fill();
    c.fillStyle = `rgba(190,40,30,${.94 * k})`; c.beginPath(); c.roundRect(34, 720 + (1 - k) * 60, w - 68, 180, 28); c.fill();
    c.textAlign = "center"; c.fillStyle = `rgba(255,255,255,${k})`; font(c, 80); c.fillText("NO ROUTE FOUND", w / 2, 786 + (1 - k) * 60); font(c, 40); c.fillText("This road is not on the map", w / 2, 860 + (1 - k) * 60);
  } else {
    c.fillStyle = "#18222c"; c.fillRect(0, 90, w, h - 90);                                  // the map
    c.strokeStyle = "#243240"; c.lineWidth = 3; for (let i = 0; i < 9; i++) { c.beginPath(); c.moveTo(0, 150 + i * 130 + (i % 2) * 30); c.lineTo(w, 110 + i * 130); c.stroke(); }
    c.strokeStyle = "#e9c65a"; c.lineWidth = 22; c.beginPath(); c.moveTo(-10, 330); c.lineTo(w + 10, 250); c.stroke();           // the highway
    c.strokeStyle = "#5c6672"; c.lineWidth = 10; c.setLineDash([22, 16]); c.beginPath(); c.moveTo(250, 310); c.quadraticCurveTo(290, 600, 210, 1000); c.stroke(); c.setLineDash([]);
    const px = 250, py = 310, pu = (s * .9) % 1;
    c.strokeStyle = `rgba(80,160,255,${1 - pu})`; c.lineWidth = 6; c.beginPath(); c.arc(px, py, 30 + pu * 90, 0, 6.3); c.stroke();
    c.fillStyle = "rgba(80,160,255,.25)"; c.beginPath(); c.arc(px, py, 62, 0, 6.3); c.fill(); c.fillStyle = "#fff"; c.beginPath(); c.arc(px, py, 27, 0, 6.3); c.fill(); c.fillStyle = "#3b8cff"; c.beginPath(); c.arc(px, py, 20, 0, 6.3); c.fill();
    const k = ease(win(s, .7, 1.2));
    c.fillStyle = `rgba(190,40,30,${.94 * k})`; c.beginPath(); c.roundRect(34, 800 + (1 - k) * 60, w - 68, 210, 28); c.fill();
    c.textAlign = "center"; c.fillStyle = `rgba(255,255,255,${k})`; font(c, 78); c.fillText("GPS SIGNAL LOST", w / 2, 870 + (1 - k) * 60); font(c, 40); c.fillText("Location not updating", w / 2, 955 + (1 - k) * 60);
  }
});
ph.visible = false; scene.add(ph);
const store = shop(); store.position.set(-70, 0, HWY_Z - 30); store.rotation.y = 0; scene.add(store);
const racks = shelf(); racks.position.set(0, -300, 0); racks.visible = false; scene.add(racks);
const room = listenRoom((c, w, h, s, T) => {
  c.fillStyle = "#05090d"; c.fillRect(0, 0, w, h);
  c.strokeStyle = "rgba(60,255,150,.14)"; c.lineWidth = 1; for (let x = 0; x < w; x += 60) { c.beginPath(); c.moveTo(x, 0); c.lineTo(x, h); c.stroke(); } for (let y = 0; y < h; y += 60) { c.beginPath(); c.moveTo(0, y); c.lineTo(w, y); c.stroke(); }
  c.textBaseline = "middle"; c.textAlign = "center"; c.fillStyle = "#58ff9c"; font(c, 84); c.fillText("AUDIO INTERCEPT", w / 2, 86);
  const bl = Math.sin(T * 6) > 0; c.fillStyle = bl ? "#ff4a3a" : "#5a1d18"; c.beginPath(); c.arc(w / 2 - 74, 176, 17, 0, 6.3); c.fill(); c.fillStyle = "#ff6a5a"; font(c, 56); c.fillText("LIVE", w / 2 + 16, 180);
  c.strokeStyle = "#58ff9c"; c.lineWidth = 6; c.beginPath();
  for (let x = 30; x < w - 30; x += 11) { const u = x * .03 + T * 5, a = (Math.sin(u) * .5 + Math.sin(u * 2.7 + 1) * .3 + Math.sin(u * 5.3 + 2) * .2) * (.35 + .65 * Math.pow(.5 + .5 * Math.sin(x * .009 - T * 2.2), 2)); c.moveTo(x, 400 - a * 150); c.lineTo(x, 400 + a * 150); }
  c.stroke();
  c.fillStyle = "#9fb4c4"; font(c, 54); c.fillText("LANGUAGE DETECTED", w / 2, 620); c.fillStyle = "#a8f0c0"; font(c, 120); c.fillText("HINDI", w / 2, 716);
  const k = clamp((s - .7) / 1.6); c.fillStyle = "#12202a"; c.fillRect(60, 820, w - 120, 86); c.fillStyle = k >= 1 ? "#2fbf6c" : "#c9a52e"; c.fillRect(60, 820, (w - 120) * k, 86);
  c.fillStyle = k >= 1 ? "#58ff9c" : "#ffd23a"; font(c, 74); c.fillText(k >= 1 ? "DECODED" : "DECODING " + Math.round(k * 100) + "%", w / 2, 960);
});
room.position.set(0, -200, 0); room.visible = false; scene.add(room);

// hero hangar for the night shot (open front, sliding doors, lit inside)
const hero = (() => {
  const grp = new THREE.Group(), g = new Geo(), Wd = 44, Dp = 40, Ht = 17, C = [.5, .52, .54];
  g.mat = [0, .25];
  g.box(-Wd / 2, Ht / 2, -Dp / 2, .6, Ht, Dp, C, { ao: .2 }); g.box(Wd / 2, Ht / 2, -Dp / 2, .6, Ht, Dp, C, { ao: .2 }); g.box(0, Ht / 2, -Dp, Wd, Ht, .6, C); g.box(0, Ht + .3, -Dp / 2, Wd + 1.2, .6, Dp + .6, [.4, .42, .44]);
  g.box(0, Ht - 1.4, 0, Wd, 2.8, .5, C);
  g.quad([-Wd / 2, .06, 0], [Wd / 2, .06, 0], [Wd / 2, .06, -Dp], [-Wd / 2, .06, -Dp], [.42, .42, .42]);
  g.mat = [1.1, .2]; for (let x = -15; x <= 15; x += 10) for (let z = -8; z > -Dp; z -= 11) g.box(x, Ht - .2, z, 3.4, .12, .6, [.8, 1, .9]);
  grp.add(g.mesh(litMat()));
  const doors = [-1, 1].map((s) => { const d = new Geo(); d.mat = [0, .3]; d.box(0, (Ht - 2.8) / 2, 0, Wd / 2, Ht - 2.8, .4, [.44, .46, .48], { ao: .15 }); for (let k = -2; k <= 2; k++) d.box(k * 4, (Ht - 2.8) / 2, .22, .16, Ht - 2.8, .05, [.3, .32, .34]); const m = d.mesh(litMat()); grp.add(m); return m; });
  grp.userData.doors = doors; grp.userData.dim = [Wd, Dp, Ht]; grp.visible = false; return grp;
})();
hero.position.set(0, 0, -150); scene.add(hero);
let SH = null;

// ---------------------------------------------------------------- per-frame reset and helpers
function reset() {
  gk = 0; glows.forEach((m) => { m.visible = false; }); rings.forEach((m) => { m.visible = false; }); discs.forEach((m) => { m.visible = false; });
  for (const k in LAB) LAB[k].visible = false;
  suv.visible = truck.visible = truck2.visible = jeep.visible = saucer.visible = beam.visible = grey.visible = ph.visible = hero.visible = racks.visible = room.visible = false;
  gate.leaf.position.x = 12.2; terrain.visible = true;
  dust.begin(); smoke.begin(); SH = null; gate.arm.rotation.z = 0; beam.rotation.set(0, 0, 0); beam.material.uniforms.uC.value.set(.45, 1, .8);
  base.dishes.forEach((m, i) => { m.rotation.y = U.uT.value * (.5 + i * .2); });
}
function place(v, x, z, ry, dist = 0, bob = 0) { v.visible = true; v.position.set(x, gy(x, z) + .02 + bob, z); v.rotation.set(0, ry, 0); v.userData.spin(dist); }
// dust trail behind a car that moves along pos(time)
function trail(pos, s, o = {}) {
  const n = o.n || 46, step = o.step || .075, R = rng(o.seed || 3);
  for (let i = 0; i < n; i++) { const fr = ((s / step) % 1), age = (i + fr) * step, r1 = R(), r2 = R(), r3 = R(); const p = pos(s - age);
    dust.add(p[0] + (r1 - .5) * 1.6 + age * (o.wx || .6), p[1] + .35 + age * (.7 + r2 * .8), p[2] + (r3 - .5) * 1.6, (o.size || 1) * (.9 + age * 2.6), (o.alpha || .55) * Math.exp(-age * 1.05) * sstep(0, .12, age), i + Math.floor(s / step) * 0); }
}
function beacons(list, T, k = 1) { for (const [x, y, z, type] of list) {
  if (type === 1) { const b = Math.pow(.5 + .5 * Math.sin(T * 3.4 + x), 6); glow(x, y, z, 1.1 + b * 2.4, [1, .12, .06], (.35 + b * 1.6) * k); }
  else if (type === 0) { const b = Math.sin(T * 5 + x) > .2 ? 1 : .15; glow(x, y, z, .35, [1, .1, .05], b * 1.2 * k); }
  else if (type === 2) glow(x, y + .3, z, 2.6 + 2.4 * U.uStars.value, [1, .82, .5], (.7 + .5 * U.uStars.value) * k);
  else glow(x, y, z, 7 + 9 * U.uStars.value, [1, .9, .7], (.55 + .5 * U.uStars.value) * k); } }
function faceCam() { for (let i = 0; i < gk; i++) glows[i].quaternion.copy(camera.quaternion); }

// ---------------------------------------------------------------- the shots: s = seconds into the shot, T = absolute time, D = shot length
const HW = HWY_Z + 1.8;
const SHOT = {
  hwy(s, T, D) {                                                          // the car alone on the desert highway, low tracking shot
    setEnv(ENV.day);
    const v = 26, x = -40 + v * s; place(suv, x, HW, 0, x);
    const k = easeIO(win(s, -.3, D + .3)), sh = shake(T, .012);
    cam(add3([x + lerp(17, 13.5, k), lerp(.9, 1.5, k), HW + lerp(5.2, 4.2, k)], sh), [x + .2, 1.05, HW - .2], 32);
    SH = { c: [x, 0, HW], r: 46, k: .62 };
  },
  hwyair(s, T, D) {                                                       // from above: one car, one road, nothing else
    setEnv(ENV.day, { fogD: .0005 });
    const v = 26, x = -160 + v * s; place(suv, x, HW, 0, x);
    const k = easeIO(win(s, -.4, D + .4));
    cam([x - 40 + k * 14, lerp(70, 105, k), HW + lerp(70, 96, k)], [x + 14, 0, HW - 30], 38, 0, 2);
    SH = { c: [x, 0, HW], r: 150, k: .6 };
  },
  dirt(s, T, D) {                                                         // off the highway: the dirt road, a long dust trail
    setEnv(ENV.gold);
    const v = 17, pos = (t) => { const z = 520 - v * t; return [Math.sin(z * .02) * .5, gy(0, z), z]; }, p = pos(s);
    place(suv, p[0], p[2], Math.PI / 2, v * s, Math.sin(T * 13) * .025); trail(pos, s, { wx: .9 });
    const k = easeIO(win(s, -.3, D + .3)), sh = shake(T, .02);
    cam(add3([lerp(-7, -5, k), lerp(1.3, 2.2, k), p[2] - lerp(17, 13, k)], sh), [p[0] + .5, 1.1, p[2] + 2], 36);
    SH = { c: [0, 0, p[2]], r: 50, k: .6 };
  },
  dirtair(s, T, D) {                                                      // high and wide: the car is a dot in an empty valley
    setEnv(ENV.gold, { fogD: .00055 });
    const v = 17, pos = (t) => { const z = 470 - v * t; return [0, gy(0, z), z]; }, p = pos(s);
    place(suv, p[0], p[2], Math.PI / 2, v * s); trail(pos, s, { n: 90, step: .11, size: 1.7, alpha: .6, wx: 1.6 });
    const k = easeIO(win(s, -.4, D + .4));
    cam([lerp(26, 16, k), lerp(34, 52, k), p[2] + lerp(70, 92, k)], [0, 0, p[2] - 60], 40, 0, 2);
    SH = { c: [0, 0, p[2] - 30], r: 150, k: .6 };
  },
  gpslost(s, T, D) {                                                      // the map dot is still on the highway; the car is far down the dirt road
    setEnv(ENV.day, { fogD: .0005 });
    const v = 15, pos = (t) => { const z = 395 - v * t; return [0, gy(0, z), z]; }, p = pos(s);
    place(suv, p[0], p[2], Math.PI / 2, v * s); trail(pos, s, { n: 80, step: .11, size: 1.5, alpha: .55, wx: 1.4 });
    const k = easeIO(win(s, -.3, D + .3));
    cam([lerp(-46, -34, k), lerp(150, 132, k), lerp(205, 222, k)], [0, 0, lerp(470, 462, k)], 40, 0, 2);
    const gx = -6, gz = HW, pu = (s * .8) % 1, on = ease(win(s, .15, .55));
    discs[0].visible = true; discs[0].position.set(gx, .5, gz); discs[0].scale.setScalar(9 * on); discs[0].material.uniforms.uC.value.set(.25, .55, 1); discs[0].material.uniforms.uO.value = 1.2;
    for (let i = 0; i < 2; i++) { const u = (pu + i * .5) % 1, m = rings[i]; m.visible = true; m.position.set(gx, .5, gz); m.scale.setScalar(lerp(11, 46, u) * on); m.material.uniforms.uO.value = (1 - u) * .9; m.material.uniforms.uC.value.set(.3, .6, 1); }
    showLabel(LAB.gps, [gx, 34, gz], 15, win(s, .25, .7));
    const on2 = win(s, .9, 1.35); rings[3].visible = on2 > 0; rings[3].position.set(p[0], .5, p[2]); rings[3].scale.setScalar(13 * ease(on2)); rings[3].material.uniforms.uC.value.set(1, .8, .2); rings[3].material.uniforms.uO.value = 1.3;
    showLabel(LAB.real, [p[0] - 2 - 7 * k, 20, p[2]], 6.9, on2);
    SH = { c: [0, 0, 480], r: 190, k: .6 };
  },
  gateclose(s, T, D) {                                                    // the gate slides shut and the red, yellow and green lamps come on
    setEnv(ENV.dusk, { bloom: 1.05 });
    const k = easeIO(win(s, -.4, D + .4)), cl = easeIO(win(s, .35, 1.55));
    gate.leaf.position.x = lerp(12.2, 0, cl);
    cam([lerp(.9, .3, k), lerp(1.5, 1.8, k), GATE_Z + lerp(31, 23, k)], [0, lerp(3.0, 2.8, k), GATE_Z], 44);
    gate.lamps.forEach((l, i) => { const on = win(s, 1.5 + i * .28, 1.62 + i * .28), fl = .75 + .25 * Math.sin(T * 14 + i * 2); glow(l[0], l[1], l[2] + .05, 1.5, l[3], 1.7 * on * fl); glow(l[0], l[1], l[2] + .05, .34, [1, 1, 1], 1.2 * on); });
    beacons(gate.lights, T); glow(14, 8.4, GATE_Z - 2.9, 5, [1, .93, .75], .8); glow(-11.5, 1.9, GATE_Z + 2.7, 2.4, [1, .8, .45], .35);
    place(truck, 92, 168, 2.2); beaconsBase(T, .7);
    SH = { c: [0, 0, GATE_Z + 6], r: 44, k: .5 };
  },
  cams(s, T, D) {                                                         // the fence line: camera after camera, each one wakes up
    setEnv(ENV.gold);
    const k = easeIO(win(s, -.3, D + .3));
    cam([lerp(7, 9.5, k), lerp(4.2, 4.9, k), GATE_Z + lerp(11, 9.5, k)], [70, 4.6, GATE_Z + 3.2], lerp(30, 26, k));
    gate.row.forEach((p, i) => { if (i % 2) return; const j = i / 2, on = win(s, .25 + j * .22, .32 + j * .22), fl = Math.sin(T * 9 + j) > -.5 ? 1 : .2; glow(p[0], p[1], p[2], .9, [1, .12, .06], 1.7 * on * fl); glow(p[0], p[1], p[2], .22, [1, .7, .6], 1.6 * on); });
    place(truck, 92, 168, 2.2);
    SH = { c: [45, 0, GATE_Z], r: 70, k: .62 };
  },
  shopair(s, T, D) {                                                      // one shop, one road, nothing else for miles
    setEnv(ENV.day, { fogD: .0005 });
    const k = easeIO(win(s, -.4, D + .4)), sx = store.position.x, sz = store.position.z;
    cam([sx + lerp(34, 60, k), lerp(16, 74, k), sz + lerp(52, 118, k)], [sx - 2, lerp(4, 0, k), sz - 10], 42, 0, 1);
    place(suv, sx + 9, sz + 9, -2.4);
    SH = { c: [sx, 0, sz], r: 90, k: .6 };
  },
  shop(s, T, D) {                                                         // the hut and its giant alien, low angle
    setEnv(ENV.gold);
    const k = easeIO(win(s, -.3, D + .3)), sx = store.position.x, sz = store.position.z;
    U.uSun.value.set(.55, .34, .7).normalize();
    cam([sx + lerp(3, 1.5, k), lerp(1.3, 1.7, k), sz + lerp(38, 31, k)], [sx - 1.6, lerp(4.6, 5.0, k), sz], 50);
    place(suv, sx + 6.5, sz + 12, -2.2);
    SH = { c: [sx, 0, sz], r: 46, k: .6 };
  },
  souvenir(s, T, D) {                                                     // the shelf: alien dolls nodding, a toy saucer turning
    setEnv(ENV.night, { bloom: .7 }); terrain.visible = false;
    racks.visible = true; const y0 = racks.position.y, k = easeIO(win(s, -.3, D + .3));
    U.uSkyC.value.set(.5, .46, .4); U.uGndC.value.set(.26, .22, .2); U.uSunC.value.set(.62, .56, .46); U.uSun.value.set(.35, .6, .72).normalize(); U.uFogD.value = 0; U.uEmis.value = 1; U.uStars.value = 0; U.uRimC.value.set(.2, .32, .26);
    racks.userData.dolls.forEach((a, i) => { a.userData.head.rotation.set(Math.sin(T * 5 + i * 1.3) * .13, Math.sin(T * 2.2 + i) * .25, Math.sin(T * 3.4 + i * 2) * .09); a.userData.arms[0].rotation.set(i === 1 ? -2.6 + Math.sin(T * 9) * .25 : 0, 0, i === 1 ? -.4 : 0); });
    racks.userData.toy.rotation.y = T * 1.4; racks.userData.toy.position.y = racks.userData.toyY + Math.sin(T * 2.5) * .03;
    cam([lerp(-.9, .7, k), y0 + lerp(1.5, 3.0, k), lerp(6.4, 5.9, k)], [lerp(-.15, .1, k), y0 + lerp(1.55, 2.95, k), 0], 40);
  },
  decode(s, T, D) {                                                       // inside: someone is listening, and the language is being decoded
    setEnv(ENV.night, { bloom: .75 }); terrain.visible = false;
    room.visible = true; room.userData.screen.userData.redraw(s, T); const y0 = room.position.y, k = easeIO(win(s, -.3, D + .3)), a = room.userData.alien;
    U.uSkyC.value.set(.05, .1, .09); U.uGndC.value.set(.02, .03, .03); U.uSunC.value.set(.1, .3, .22); U.uSun.value.set(0, .45, -1).normalize(); U.uFogD.value = 0; U.uEmis.value = 1; U.uStars.value = 0; U.uRimC.value.set(.12, .5, .34);
    a.userData.head.rotation.set(0, Math.sin(T * .9) * .12 + ease(win(s, D - 1.3, D - .7)) * 1.9, ease(win(s, .9, 1.4)) * .2 - ease(win(s, D - 1.3, D - .7)) * .2);
    a.userData.arms[0].rotation.set(-.9, 0, .1); a.userData.arms[1].rotation.set(-.9, 0, -.1);
    a.position.set(.5, 0, 1.7);
    cam([lerp(-.5, -.15, k), y0 + lerp(2.1, 2.0, k), lerp(5.2, 4.3, k)], [lerp(.1, .15, k), y0 + lerp(2.85, 2.75, k), -2.5], 46);
    glow(0, y0 + 3, -2.7, 7, [.3, 1, .6], .12);
  },
  phonegps(s, T, D) { phoneShot(s, T, D, "gps"); },
  phonesim(s, T, D) { phoneShot(s, T, D, "sim"); },
  phonemap(s, T, D) { phoneShot(s, T, D, "noroute"); },
  gate(s, T, D) {                                                         // the gate: signs, barrier, beacons, the fence running off both ways
    setEnv(ENV.dusk, { bloom: 1.1 });
    const k = easeIO(win(s, -.4, D + .4));
    cam([lerp(.5, .1, k), lerp(1.45, 1.75, k), GATE_Z + lerp(36, 25, k)], [0, lerp(2.9, 2.5, k), GATE_Z], 44);
    beacons(gate.lights, T); glow(14, 8.4, GATE_Z - 2.9, 5, [1, .93, .75], .8); glow(-11.5, 1.9, GATE_Z + 2.7, 2.4, [1, .8, .45], .35);
    place(truck, 92, 168, 2.2); beaconsBase(T, .7);
    SH = { c: [0, 0, GATE_Z + 6], r: 44, k: .5 };
  },
  gateday(s, T, D) {                                                      // same gate in daylight, slow rise over the fence towards the base
    setEnv(ENV.gold);
    const k = easeIO(win(s, -.4, D + .4));
    cam([lerp(-9, -4, k), lerp(1.2, 5.5, k), GATE_Z + lerp(30, 24, k)], [1, lerp(2.2, 1.6, k), GATE_Z - 6], 44);
    beacons(gate.lights, T, .8); place(truck, 92, 168, 2.2);
    SH = { c: [0, 0, GATE_Z + 6], r: 46, k: .62 };
  },
  watch(s, T, D) {                                                        // the white truck on the hill, watching
    setEnv(ENV.gold);
    const [hx, hy, hz] = gate.hill; place(truck, hx, hz, 2.3);
    const k = easeIO(win(s, -.3, D + .3)), sh = shake(T, .05);
    cam(add3([lerp(41, 44, k), 2.0, GATE_Z + 26], sh), [hx, hy + 1.6, hz], lerp(17, 11.5, k), 0, 1);
    beacons(gate.lights.slice(-1), T, 1.4); glow(hx - 1.6, hy + 2.0, hz + 1.3, .9, [1, .95, .8], .9 * (Math.sin(T * 9) > 0 ? 1 : .3));
    SH = { c: [hx, hy, hz], r: 40, k: .62 };
  },
  sensor(s, T, D) {                                                       // a camera mast close up: it turns and looks at you
    setEnv(ENV.gold);
    const [hx, hy, hz] = gate.hill, mx = hx + 5, mz = hz + 2, k = easeIO(win(s, -.3, D + .3));
    cam([mx + lerp(2.6, 1.7, k), hy + lerp(5.2, 5.9, k), mz + lerp(5.5, 4.2, k)], [mx, hy + 6.2, mz + .2], 40);
    place(truck, hx, hz, 2.3);
    const b = Math.sin(T * 6) > -.2 ? 1 : .1; glow(mx, hy + 6.4, mz + .58, .5, [1, .12, .06], 1.6 * b); glow(mx, hy + 6.4, mz + .58, .16, [1, .6, .5], 2 * b);
    SH = { c: [mx, hy, mz], r: 26, k: .62 };
  },
  baseair(s, T, D) {                                                      // the base from the air: hangars, the runway on the dry lake, mountains all round
    setEnv(ENV.day, { fogD: .0003 });
    const k = easeIO(win(s, -.5, D + .5)), a = lerp(.5, .2, k), r = lerp(640, 560, k);
    cam([Math.sin(a) * r, lerp(250, 200, k), base.BZ + 60 + Math.cos(a) * r], [20, 0, base.BZ + 40], 40, 0, 4);
    place(truck, -30, base.BZ + 96 - s * 0, 0); place(jeep, 60 + s * 9, base.BZ + 88, 0, s * 9);
    SH = { c: [0, 0, base.BZ + 60], r: 520, k: .55 };
  },
  basehide(s, T, D) {                                                     // pull back and up: the base disappears behind the ring of mountains
    setEnv(ENV.gold, { fogD: .0004 });
    const k = easeIO(win(s, -.2, D + .2));
    cam([lerp(160, 420, k), lerp(60, 520, k), lerp(140, 760, k)], [0, lerp(10, 40, k), base.BZ - 40], 42, 0, 4);
    beaconsBase(T, .5);
    SH = { c: [0, 0, base.BZ + 60], r: 520, k: .55 };
  },
  basenight(s, T, D) {                                                    // the base at night from the ridge: lights, a beacon sweep
    setEnv(ENV.night, { bloom: 1.25 });
    const k = easeIO(win(s, -.4, D + .4));
    cam([lerp(-380, -330, k), lerp(46, 58, k), base.BZ + lerp(330, 300, k)], [40, 4, base.BZ + 30], 30, 0, 3);
    beaconsBase(T, 1);
  },
  hangar(s, T, D) {                                                       // night: the hangar doors slide open on something that is not ours
    setEnv(ENV.night, { bloom: 1.35 });
    hero.visible = true; const [Wd, Dp, Ht] = hero.userData.dim, hz = hero.position.z, op = easeIO(win(s, .25, D - .5));
    hero.userData.doors.forEach((m, i) => { m.position.set((i ? 1 : -1) * (Wd / 4 + op * Wd / 2 * .93), 0, 0); });
    saucer.visible = true; saucer.position.set(0, 4.2 + Math.sin(T * 1.6) * .18, hz - 19); saucer.rotation.set(0, T * .5, 0); saucer.scale.setScalar(1.55);
    const k = easeIO(win(s, -.3, D + .3)), sh = shake(T, .012);
    cam(add3([lerp(-9, -5, k), lerp(1.3, 1.7, k), hz + lerp(74, 58, k)], sh), [0, lerp(9, 8, k), hz - 10], 56);
    glow(0, 4, hz - 19, 22, [.4, 1, .8], .3 * op); U.uEmis.value = 1.1;
    saucer.userData.lamps.forEach((p, i) => { const a = T * .5, c = Math.cos(a), sn = Math.sin(a), b = .5 + .5 * Math.sin(T * 6 - i * .52); glow((p[0] * c + p[2] * sn) * 1.55, 4.2 + p[1] * 1.55, hz - 19 + (-p[0] * sn + p[2] * c) * 1.55, .8 + b, [.7, 1, .8], .5 + b); });
    place(truck, -15, hz + 20, .5); place(jeep, 13, hz + 26, 2.6); glow(-12.9, .85, hz + 21.3, 1.6, [1, .95, .8], .8);
  },
  scan(s, T, D) {                                                         // inside the hangar: the saucer on stands, light rings sweeping over it
    setEnv(ENV.night, { bloom: 1.2 });
    hero.visible = true; const [Wd, Dp, Ht] = hero.userData.dim, hz = hero.position.z, sx = 0, sz = hz - 23, SC = .62;
    hero.userData.doors.forEach((m, i) => { m.position.set((i ? 1 : -1) * Wd / 4, 0, 0); });
    U.uSkyC.value.set(.16, .22, .24); U.uGndC.value.set(.06, .08, .09); U.uSunC.value.set(.34, .46, .44); U.uSun.value.set(.2, .9, .35).normalize(); U.uFogD.value = 0; U.uEmis.value = 1.1; U.uStars.value = 0;
    saucer.visible = true; saucer.position.set(sx, 3.4, sz); saucer.rotation.set(0, .4 + T * .25, 0); saucer.scale.setScalar(SC);
    for (let i = 0; i < 3; i++) { const u = ((s * .42 + i / 3) % 1), y = lerp(1.2, 6.2, u < .5 ? u * 2 : 2 - u * 2), m = rings[i]; m.visible = true; m.position.set(sx, y, sz); m.scale.setScalar(6.2 - Math.abs(y - 3.4) * .7); m.material.uniforms.uC.value.set(.3, 1, .7); m.material.uniforms.uO.value = .9; }
    for (let i = 0; i < 4; i++) { const a = i * 1.571 + .6, px = sx + Math.cos(a) * 9, pz = sz + Math.sin(a) * 8; glow(px, 6.5, pz, 2.6, [.8, .95, 1], .45); }
    saucer.userData.lamps.forEach((p, i) => { const a = .4 + T * .25, c = Math.cos(a), sn = Math.sin(a), b = (Math.floor(T * 6) % 12 === i) ? 1 : .15; glow(sx + (p[0] * c + p[2] * sn) * SC, 3.4 + p[1] * SC, sz + (-p[0] * sn + p[2] * c) * SC, .5, [.7, 1, .8], .4 + b); });
    const k = easeIO(win(s, -.3, D + .3)), a = lerp(-.45, .25, k), r = lerp(17, 15, k);
    cam([sx + Math.sin(a) * r, lerp(1.9, 3.0, k), sz + Math.cos(a) * r], [sx, 3.5, sz], 56);
  },
  alert(s, T, D) {                                                        // night: the truck on the hill, light bar flashing, a search light sweeping
    setEnv(ENV.night, { bloom: 1.3 });
    const [hx, hy, hz] = gate.hill; place(truck, hx, hz, 2.3);
    const k = easeIO(win(s, -.3, D + .3)), sh = shake(T, .04), fl = Math.sin(T * 11) > 0;
    cam(add3([lerp(41, 44, k), 2.0, GATE_Z + 26], sh), [hx, hy + 2.2, hz], lerp(16, 12.5, k), 0, 1);
    glow(hx - 1.5, hy + 2.0, hz + 1.2, 2.2, fl ? [1, .15, .08] : [.2, .4, 1], 1.5); glow(hx - 3.2, hy + .9, hz + 2.6, 1.8, [1, .95, .8], 1.1);
    beam.visible = true; beam.position.set(hx + 5, hy + 6.5, hz + 2); beam.scale.set(.5, 70, .5); beam.rotation.set(1.25 + Math.sin(T * .9) * .12, 0, Math.sin(T * .7) * .5 + .3); beam.material.uniforms.uO.value = .07; beam.material.uniforms.uC.value.set(1, .95, .8);
    beacons(gate.lights.slice(-1), T, 1.4);
    gate.row.forEach((p, i) => { if (i % 2 === 0) glow(p[0], p[1], p[2], .8, [1, .12, .06], Math.sin(T * 7 + i) > 0 ? 1.4 : .2); });
  },
  leave(s, T, D) {                                                        // the car turns back: tail lights and dust, the gate left behind
    setEnv(ENV.dusk, { bloom: 1.1 });
    const v = 11, pos = (t) => { const z = GATE_Z + 26 + v * Math.max(t, -2) + 1.2 * Math.max(t, 0) ** 1.6; return [Math.sin(z * .03) * .4, gy(0, z), z]; }, p = pos(s);
    place(suv, p[0], p[2], -Math.PI / 2, v * s, Math.sin(T * 12) * .02); trail(pos, s, { n: 40, step: .08, wx: .5, alpha: .4, seed: 9 });
    glow(p[0] - .7, .84, p[2] - 2.4, 1.3, [1, .12, .08], 1.2); glow(p[0] + .7, .84, p[2] - 2.4, 1.3, [1, .12, .08], 1.2);
    const k = easeIO(win(s, -.3, D + .3));
    cam([lerp(-2.6, -1.6, k), lerp(1.2, 2.2, k), GATE_Z + lerp(15, 12, k)], [p[0] * .5, 1.4, p[2] + 8], 40);
    beacons(gate.lights, T, .6);
    SH = { c: [0, 0, GATE_Z + 30], r: 50, k: .5 };
  },
  ufo(s, T, D) {                                                          // dusk: a saucer hangs over the dirt road, light pouring down
    setEnv(ENV.dusk, { bloom: 1.3 });
    const z0 = 330, hov = 15 + Math.sin(T * 1.3) * .5, drift = Math.sin(T * .6) * 1.2;
    saucer.visible = true; saucer.scale.setScalar(1); saucer.position.set(drift, hov, z0); saucer.rotation.set(Math.sin(T * .9) * .05, T * .8, Math.cos(T * .7) * .05);
    const on = ease(win(s, .35, .9));
    beam.visible = on > 0; beam.position.set(drift, hov - 1.2, z0); beam.scale.set(on, hov - 1.2, on); beam.material.uniforms.uO.value = .34 * on * (.9 + .1 * Math.sin(T * 23));
    discs[0].visible = on > 0; discs[0].position.set(drift, .25, z0); discs[0].scale.setScalar(7.3 * on); discs[0].material.uniforms.uC.value.set(.4, 1, .8); discs[0].material.uniforms.uO.value = .35 * on;
    for (let i = 0; i < 26; i++) { const a = i * 2.4 + T * 1.7, r = 4 + (i % 5) * 1.1, u = ((T * .35 + i * .13) % 1); dust.add(drift + Math.cos(a) * r, .4 + u * 5, z0 + Math.sin(a) * r, 1.2 + u * 1.6, .32 * on * (1 - u), i); }
    saucer.userData.lamps.forEach((p, i) => { const a = T * .8, c = Math.cos(a), sn = Math.sin(a), b = .5 + .5 * Math.sin(T * 7 - i * .52); glow(drift + p[0] * c + p[2] * sn, hov + p[1], z0 - p[0] * sn + p[2] * c, .7 + b * .8, [.7, 1, .8], .5 + b); });
    glow(drift, hov - 1.2, z0, 6, [.5, 1, .8], .8);
    place(suv, -.6, z0 + 27, Math.PI / 2); glow(-1.3, .8, z0 + 24.6, 1.2, [1, .95, .8], .9); glow(.1, .8, z0 + 24.6, 1.2, [1, .95, .8], .9);
    const k = easeIO(win(s, -.3, D + .3)), sh = shake(T, .02);
    cam(add3([lerp(-7, -4.5, k), lerp(1.1, 1.5, k), z0 + lerp(52, 44, k)], sh), [0, lerp(8.5, 9.5, k), z0], 46);
  },
  crash(s, T, D) {                                                        // a saucer down in the desert, smoking; trucks close in
    setEnv(ENV.dusk, { bloom: 1.25 });
    const cx = -46, cz = 372, cy = gy(cx, cz);
    saucer.visible = true; saucer.scale.setScalar(1); saucer.position.set(cx, cy + 1.0, cz); saucer.rotation.set(.34, .6, -.3);
    for (let i = 0; i < 34; i++) { const u = ((T * .22 + i / 34) % 1), R1 = Math.sin(i * 12.9) * .5, R2 = Math.cos(i * 7.3) * .5; smoke.add(cx + 2 + R1 * 3 + u * 5, cy + 2 + u * 22, cz + R2 * 3 - u * 3, 2.4 + u * 6.5, .5 * (1 - u) * sstep(0, .1, u), i); }
    const fl = .7 + .3 * Math.sin(T * 17) * Math.sin(T * 7.3); glow(cx + 2.5, cy + 1.6, cz + 1, 5.5 * fl, [1, .5, .15], .55); glow(cx - 3, cy + 1, cz + 3, 4, [.4, 1, .8], .35 + .25 * Math.sin(T * 5));
    saucer.userData.lamps.forEach((p, i) => { if (i % 3 === 0) glow(cx + p[0] * .9, cy + 1.3 + p[2] * .3, cz + p[2] * .9, .9, [.7, 1, .8], .4 + .6 * (Math.sin(T * 11 + i) > .3 ? 1 : 0)); });
    U.uEmis.value = .55;
    const d = 10 * s, t1 = [cx + 52 - d, cz - 26 + d * .22], t2 = [cx + 70 - d, cz - 34 + d * .2];
    place(truck, t1[0], t1[1], Math.PI - .22, d); place(truck2, t2[0], t2[1], Math.PI - .2, d);
    for (const t of [t1, t2]) { const y = gy(t[0], t[1]); glow(t[0] - 2.4, y + .8, t[1] + .5, 2.2, [1, .95, .8], 1); glow(t[0] - 2.4, y + .8, t[1] - .5, 2.2, [1, .95, .8], 1); glow(t[0] - .1, y + 1.9, t[1], 1.3, [1, .3, .1], Math.sin(T * 10 + t[0]) > 0 ? 1.2 : .1);
      for (let i = 0; i < 6; i++) dust.add(t[0] + 3 + i * 1.6, y + .6 + i * .3, t[1] - i * .3, 1.6 + i * .7, .3 * Math.exp(-i * .45), i); }
    const k = easeIO(win(s, -.3, D + .3)), sh = shake(T, .02);
    cam(add3([cx + lerp(-17, -13, k), cy + lerp(1.4, 2.3, k), cz + lerp(33, 27, k)], sh), [cx + 5, cy + 4.6, cz - 2], 46);
  },
  listen(s, T, D) {                                                       // the grey one, close: it tilts its head. it heard that
    setEnv(ENV.night, { bloom: 1.25 });
    const z0 = 300, hov = 9; saucer.visible = true; saucer.scale.setScalar(1); saucer.position.set(-9, hov, z0 - 16); saucer.rotation.set(0, T * .7, .08);
    beam.visible = true; beam.position.set(-9, hov - 1.2, z0 - 16); beam.scale.set(1, hov - 1.2, 1); beam.material.uniforms.uO.value = .22;
    glow(-9, hov - 1.2, z0 - 16, 6, [.5, 1, .8], .7);
    grey.visible = true; grey.position.set(.2, gy(.2, z0), z0); grey.rotation.set(0, .25, 0); grey.scale.setScalar(1.35);
    const tl = easeIO(win(s, .5, 1.1)) - easeIO(win(s, D - .9, D - .3)) * .5;
    grey.userData.head.rotation.set(-.05, -.3 + tl * .5, .28 * tl); grey.userData.arms[0].rotation.set(-2.5 * tl, 0, -.5 * tl); grey.userData.arms[1].rotation.set(0, 0, 0);
    glow(.6, 1.7, z0 + 1.6, 3.2, [.5, 1, .85], .22);
    const k = easeIO(win(s, -.3, D + .3)), sh = shake(T, .006);
    cam(add3([lerp(1.9, 1.5, k), lerp(1.5, 1.62, k), z0 + lerp(3.6, 2.7, k)], sh), [.15, 1.45, z0], 40);
    U.uSkyC.value.set(.13, .2, .22); U.uSunC.value.set(.3, .5, .46); U.uSun.value.set(-.6, .5, .6).normalize();
  },
};
function beaconsBase(T, k) { beacons(base.lights, T, k); }
function phoneShot(s, T, D, mode) {
  setEnv(ENV.gold);
  const z0 = 440, k = easeIO(win(s, -.3, D + .3)), cp = [3.5, 2.6, z0 + 6], dir = V(-.25, .0, -1).normalize();
  cam(cp, [cp[0] + dir.x * 10, cp[1] + dir.y * 10, cp[2] + dir.z * 10], 50);
  ph.visible = true; ph.userData.redraw(mode, s);
  const d = lerp(3.45, 3.1, k), rise = ease(win(s, 0, .5));
  ph.scale.setScalar(.23); ph.position.set(cp[0] + dir.x * d, cp[1] + dir.y * d - .06 - (1 - rise) * 2.4, cp[2] + dir.z * d);
  ph.lookAt(cp[0], cp[1], cp[2]); ph.rotateY(lerp(.42, .14, k)); ph.rotateX(-.06); ph.rotateZ(lerp(-.07, -.03, k));
  SH = { c: [0, 0, z0 - 10], r: 60, k: .6 };
  U.uEmis.value = 1.25;
}

// ---------------------------------------------------------------- render
function renderAt(T) {
  T = clamp(T, 0, TOTAL - 1e-4);
  let sl = SLOTS[SLOTS.length - 1]; for (const c of SLOTS) if (T < c.t0 + c.dur + 2 * PAD) { sl = c; break; }
  const s = T - sl.t0 - PAD;
  U.uT.value = T + 40;
  reset();
  SHOT[sl.shot](s, T + 40, sl.dur);
  dust.end(); smoke.end(); faceCam();
  camera.updateMatrixWorld();
  if (SH && SH.k > 0) { U.uShK.value = SH.k; shadow.render(scene, SH.c, SH.r, [sky, dust.mesh, smoke.mesh, beam, ...glows, ...rings, ...discs, ...Object.values(LAB), ...gate.noShadow]); } else U.uShK.value = 0;
  post.render(scene, camera);
  window.__shot = sl.name;
}
window.__shots = { SLOTS, TOTAL, PAD, renderAt };
const q = new URLSearchParams(location.search);
renderAt(parseFloat(q.get("t") || "0"));
window.__hf = window.__hf || {}; window.__hf.buildReady = window.__hf.buildReady || {}; window.__hf.buildReady.scene = (document.fonts ? document.fonts.ready : Promise.resolve()).then(() => true);
window.addEventListener("hf-seek", (e) => renderAt(e.detail.time));
