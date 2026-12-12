// ActEast explainer: the twelve 3D shots, back to back in one master (each shot has a 0.2 s pad before and after).
//   storm, street1        cyclone hits the coast: surge on the village, a flooded street
//   village, shore        a remote village right at the sea
//   palms                 the cyclone arrives
//   flood, street2, river the rescue: boat through the flooded street, people off a roof, to the cyclone shelter
//   cargo                 a container ship on the sea lane
//   port1, port2, cargo2  coast guard cutter, coordination between ships, escort of a merchant ship
import * as THREE from "three";
import { W, H, U, clamp, lerp, win, ease, easeIO, rng, hT, setWaves, waveY, makeSky, makeRain, makeWater, makeDebris, makeMist, Mirror, Shadow, Post, glowMat, Geo, litMat } from "./engine.js";
import { buildVillage, figure, pose, rescueBoat, floaters } from "./village.js";
import { cargoShip, cutter, patrolBoat, linkLine, pingRing } from "./ocean.js";
import { jet, heli } from "./air.js";

const PAD = .2;
const LIST = window.__SET === "v3" ? [["jet", 2.6], ["drill", 3.15]] : [["storm", 2.6], ["street1", 2.4], ["village", 2.1], ["shore", 2.1], ["palms", 3.9], ["flood", 4.2], ["street2", 3.4], ["river", 3.8], ["cargo", 2.8], ["port1", 2.9], ["port2", 2.9], ["cargo2", 3.0]];
const SLOTS = []; { let t = 0; for (const [name, d] of LIST) { SLOTS.push({ name, t0: t, dur: d }); t += d + 2 * PAD; } }
export const TOTAL = SLOTS[SLOTS.length - 1].t0 + SLOTS[SLOTS.length - 1].dur + 2 * PAD;

const canvas = document.getElementById("gl");
const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, preserveDrawingBuffer: true });
renderer.setSize(W, H, false); renderer.setPixelRatio(1); renderer.outputColorSpace = THREE.LinearSRGBColorSpace; renderer.autoClear = true;
const scene = new THREE.Scene(), camera = new THREE.PerspectiveCamera(50, W / H, .3, 3000);
const V = (x, y, z) => new THREE.Vector3(x, y, z);

// ---------------------------------------------------------------- weather / light presets (display colours)
const ENV = {
  storm: { zen: [.11, .145, .2], hor: [.3, .36, .4], cd: [.05, .07, .1], cl: [.38, .43, .47], ca: 1, cs: .06, sun: [-.35, .6, .7], sunC: [.4, .45, .5], sky: [.25, .3, .35], gnd: [.12, .115, .11],
    rim: [.22, .27, .31], fog: [.29, .35, .39], fogD: .0105, glow: [0, 0, 0], shal: [.36, .43, .38], deep: [.1, .2, .21], df: 2.4, spec: .35, emis: 1.15 },
  pre: { zen: [.16, .2, .27], hor: [.5, .52, .5], cd: [.1, .12, .16], cl: [.6, .6, .56], ca: 1, cs: .035, sun: [-.5, .5, .7], sunC: [.62, .58, .5], sky: [.3, .34, .39], gnd: [.15, .14, .12],
    rim: [.3, .3, .28], fog: [.42, .46, .47], fogD: .0042, glow: [.5, .4, .25], shal: [.3, .44, .42], deep: [.07, .2, .24], df: 2.6, spec: .6, emis: .9 },
  flood: { zen: [.26, .31, .37], hor: [.58, .6, .58], cd: [.2, .23, .27], cl: [.68, .69, .66], ca: 1, cs: .03, sun: [.5, .62, .6], sunC: [.56, .55, .5], sky: [.36, .4, .43], gnd: [.17, .155, .13],
    rim: [.3, .32, .33], fog: [.5, .55, .56], fogD: .0068, glow: [0, 0, 0], shal: [.52, .44, .3], deep: [.31, .29, .21], df: 1.3, spec: .5, emis: 1 },
  dawn: { zen: [.22, .27, .36], hor: [.8, .58, .4], cd: [.19, .2, .26], cl: [.86, .64, .46], ca: .9, cs: .025, sun: [-.72, .3, -.62], sunC: [.86, .64, .44], sky: [.36, .38, .43], gnd: [.18, .155, .13],
    rim: [.55, .38, .24], fog: [.56, .5, .46], fogD: .0058, glow: [.6, .34, .15], shal: [.5, .42, .3], deep: [.3, .27, .21], df: 1.3, spec: .8, emis: 1.15 },
  day: { ck: .2, zen: [.15, .36, .64], hor: [.66, .77, .84], cd: [.74, .79, .84], cl: [.94, .95, .94], ca: .8, cs: .012, sun: [.55, .5, .67], sunC: [.76, .7, .6], sky: [.3, .36, .44], gnd: [.15, .2, .25],
    rim: [.22, .27, .32], fog: [.62, .73, .81], fogD: .00135, glow: [.5, .42, .3], shal: [.08, .38, .45], deep: [.03, .2, .32], df: 2, spec: .7, emis: 0 },
};
function setEnv(e, k = {}) {
  const s = (u, c) => U[u].value.set(c[0], c[1], c[2]);
  s("uZenC", e.zen); s("uHorC", e.hor); s("uCloudD", e.cd); s("uCloudL", e.cl); s("uSunC", e.sunC); s("uSkyC", e.sky); s("uGndC", e.gnd); s("uRimC", e.rim); s("uFogC", e.fog); s("uSunGlow", e.glow); s("uShal", e.shal); s("uDeep", e.deep);
  U.uSun.value.set(...e.sun).normalize(); U.uCloudAmt.value = e.ca; U.uCloudSp.value = e.cs; U.uCloudK.value = e.ck || .38; U.uFogD.value = k.fogD || e.fogD; U.uDepthF.value = e.df; U.uSpec.value = e.spec; U.uEmis.value = e.emis;
}
const flash = (s, times) => { let f = 0; for (const t0 of times) { const d = s - t0; if (d >= 0) f += Math.exp(-d * 8) * (.55 + .45 * Math.sin(d * 75 + 1.2)) * (d < .5 ? 1 : 0); } return clamp(f, 0, 1.2); };
const shake = (s, a) => [(Math.sin(s * 7.3) + Math.sin(s * 12.1 + 1.3)) * a, (Math.sin(s * 9.1 + 2) + Math.sin(s * 14.3 + .7)) * a * .7, (Math.sin(s * 6.1 + 4) + Math.sin(s * 11.3)) * a * .5];
function cam(p, t, fov, roll = 0) { camera.position.set(p[0], p[1], p[2]); camera.up.set(Math.sin(roll), Math.cos(roll), 0); camera.fov = fov; camera.updateProjectionMatrix(); camera.lookAt(t[0], t[1], t[2]); }
const L3 = (a, b, x) => [lerp(a[0], b[0], x), lerp(a[1], b[1], x), lerp(a[2], b[2], x)];
const add3 = (a, b) => [a[0] + b[0], a[1] + b[1], a[2] + b[2]];

// ---------------------------------------------------------------- build
const sky = makeSky(); scene.add(sky);
const VW = new THREE.Group(), OW = new THREE.Group(); scene.add(VW, OW);
const { group: village, info } = buildVillage(); VW.add(village);
const waterV = makeWater(760, 250, 0, 20); VW.add(waterV);
const waterO = makeWater(1500, 440, 0, 0); OW.add(waterO);
const rain = makeRain(9000); scene.add(rain);
const debris = makeDebris(160); scene.add(debris);
const mist = makeMist(); scene.add(mist);
const mirror = new Mirror(renderer), shadow = new Shadow(renderer), post = new Post(renderer);
const R = rng(99);
let SH = null;                                                           // this frame's shadow setup: { c: centre, r: radius, k: strength }

// rescue boat and its crew
const boat = rescueBoat(); VW.add(boat);
const crew = {
  driver: figure({ seed: 3, vest: true, helmet: [.95, .8, .1], top: [.18, .22, .3], bot: [.14, .16, .22] }),
  bow: figure({ seed: 4, vest: true, helmet: [.95, .95, .9], top: [.18, .22, .3], bot: [.14, .16, .22] }),
  p: [figure({ seed: 11, top: [.82, .3, .32], skirt: true }), figure({ seed: 12, top: [.25, .5, .7] }), figure({ seed: 13, top: [.9, .75, .3], skirt: true }), figure({ seed: 14, top: [.4, .6, .4] })],
};
boat.add(crew.driver, crew.bow, ...crew.p);
// people on roofs, at the shelter, on the ladder
const people = []; for (let i = 0; i < 22; i++) { const f = figure({ seed: 40 + i, skirt: i % 3 === 0 }); f.visible = false; VW.add(f); people.push(f); }
const child = figure({ seed: 90, top: [.95, .8, .25] }); child.scale.setScalar(.62); VW.add(child);
const ladder = (() => { const g = new Geo(), n = 9, Ln = 3.9; for (const s of [-.24, .24]) g.box(s, Ln / 2, 0, .06, Ln, .06, [.62, .5, .3]); for (let i = 0; i < n; i++) g.box(0, .3 + i * .42, 0, .5, .05, .05, [.66, .54, .33]); return g.mesh(litMat()); })(); VW.add(ladder);
const floats = floaters(rng(8)); floats.forEach((m) => VW.add(m));
const FPOS = floats.map((m, i) => [lerp(-60, 30, R()), -36 + (R() - .5) * 6, R() * 6.28, R() * 6.28]);
const flatHouses = info.houses.filter((h) => h.roof === "flat"), HA = info.houses.find((h) => h.tag === "A"), HB = info.houses.find((h) => h.tag === "B");
// lightning bolts
const bolts = [0, 1].map((k) => {
  const Rb = rng(200 + k), pos = [], aA = [], seg = (a, b, w, al) => { const dx = b[0] - a[0], dy = b[1] - a[1], l = Math.hypot(dx, dy), nx = -dy / l * w, ny = dx / l * w; pos.push(a[0] - nx, a[1] - ny, 0, b[0] - nx, b[1] - ny, 0, b[0] + nx, b[1] + ny, 0, a[0] - nx, a[1] - ny, 0, b[0] + nx, b[1] + ny, 0, a[0] + nx, a[1] + ny, 0); for (let i = 0; i < 6; i++) aA.push(al); };
  const path = (p, len, w, depth) => { let a = p; const n = Math.round(len / 16); for (let i = 0; i < n; i++) { const b = [a[0] + (Rb() - .5) * 26, a[1] - 16 * (.7 + Rb() * .6)]; seg(a, b, w, 1); seg(a, b, w * 3.6, .1); if (depth < 2 && Rb() < .22) path(b, len * .35, w * .6, depth + 1); a = b; if (a[1] < 4) break; } };
  path([0, 250], 260, .62, 0);
  const g = new THREE.BufferGeometry(); g.setAttribute("position", new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute("aA", new THREE.Float32BufferAttribute(aA, 1));
  const m = new THREE.Mesh(g, glowMat([.85, .9, 1], 1)); m.frustumCulled = false; m.visible = false; scene.add(m); return m;
});
// ocean
const cargo = cargoShip(5), cargoB = cargoShip(9, { side: [.3, .1, .09], boot: [.1, .1, .12], funnel: [.2, .55, .6] });
const cutA = cutter({ a: [1, .55, .12], b: [.08, .2, .45], text: "COAST GUARD", num: "71" }), cutB = cutter({ a: [.8, .13, .13], b: [.08, .16, .34], text: "COAST GUARD", num: "4402" });
const rhib = patrolBoat();
OW.add(cargo, cargoB, cutA, cutB, rhib);
// v3: the jet, a third cutter and a coast guard helicopter for the joint drill
const jetM = jet(), heliM = heli(), cutC = cutter({ a: [.1, .35, .75], b: [.05, .12, .3], text: "COAST GUARD", num: "9701" });
OW.add(jetM, heliM, cutC);
const links = [linkLine(), linkLine(), linkLine()], pings = [pingRing(), pingRing(), pingRing(), pingRing(), pingRing(), pingRing()];
links.forEach((l) => OW.add(l)); pings.forEach((p) => OW.add(p));

// ---------------------------------------------------------------- helpers used by the shots
const WAKE = (i, x, z, a, hb, hl, pw) => { U.uWake.value[i].set(x, z, a, hb); U.uWakeL.value[i].set(hl, pw); };
function placeShip(o, x, z, a, t, k = 1) {                                // a: heading, (cos a, sin a) in x,z
  const hl = o.userData.hl, hb = o.userData.hb, dx = Math.cos(a), dz = Math.sin(a);
  const yb = waveY(x + dx * hl * .7, z + dz * hl * .7, t), ys = waveY(x - dx * hl * .7, z - dz * hl * .7, t), yp = waveY(x - dz * hb, z + dx * hb, t), yq = waveY(x + dz * hb, z - dx * hb, t);
  o.position.set(x, (yb + ys + yp + yq) / 4 * .5 * k, z);
  o.rotation.set(0, 0, 0); o.rotation.order = "YZX"; o.rotation.y = -a; o.rotation.z = Math.atan2(yb - ys, hl * 1.4) * .55 * k; o.rotation.x = Math.atan2(yp - yq, hb * 2) * .5 * k;
  if (o.userData.radar) o.userData.radar.rotation.y = t * 3.2;
}
function placeBoat(x, z, a, t, level, speed = 1) {
  boat.position.set(x, level - .12 + Math.sin(t * 2.3) * .03 + speed * .05, z);
  boat.rotation.set(0, 0, 0); boat.rotation.order = "YZX"; boat.rotation.y = -a; boat.rotation.z = .03 + speed * .07 + Math.sin(t * 2.9) * .015; boat.rotation.x = Math.sin(t * 2.1) * .03;
}
function seat(f, x, z, ry = Math.PI / 2) { f.position.set(x, -.3, z); f.rotation.set(0, ry, 0); pose.sit(f); }
function crewDefault(t, npass) {
  seat(crew.driver, -1.75, .25); crew.driver.userData.armR.rotation.set(-.3, 0, -1.1);
  crew.bow.position.set(1.15, .16, 0); crew.bow.rotation.set(0, Math.PI / 2, 0); pose.stand(crew.bow);
  const spots = [[-.75, -.28], [-.75, .3], [.2, -.3], [.2, .28]];
  crew.p.forEach((f, i) => { f.visible = i < npass; seat(f, spots[i][0], spots[i][1]); });
}
function floatDebris(t, level, on) { floats.forEach((m, i) => { m.visible = on; const p = FPOS[i]; m.position.set(p[0] + Math.sin(t * .3 + p[3]) * .4, level + .02 + Math.sin(t * 1.7 + p[3]) * .03, p[1]); m.rotation.set(Math.sin(t * 1.3 + p[3]) * .08, p[2] + t * .05, Math.sin(t * 1.1 + p[2]) * .08); }); }
function hidePeople() { people.forEach((f) => { f.visible = false; }); child.visible = false; ladder.visible = false; }
function roofCrowd(t, houses, n0 = 0) {
  let k = n0;
  houses.forEach((h, hi) => { const n = 2 + (hi % 2); for (let i = 0; i < n && k < people.length; i++, k++) {
    const f = people[k], fz = h.z - h.side * (h.d / 2 - .9), fx = h.x + (i - (n - 1) / 2) * 1.1 + (hi % 3 - 1) * .8;
    f.visible = true; f.position.set(fx, h.top, fz); f.rotation.set(0, h.side > 0 ? Math.PI : 0, 0); pose.stand(f); if ((i + hi) % 3 !== 2) pose.wave(f, t + k * 1.3, (i + hi) % 2 === 0);
  } });
  return k;
}
function villageBase(s, T, o) {
  VW.visible = true; OW.visible = false; U.uWorld.value = 0; setWaves("village");
  U.uLevel.value = o.level; U.uWind.value = o.wind; U.uWDir.value.set(-.42, -.91).normalize(); U.uWaveA.value = o.waveA == null ? 1 : o.waveA; U.uCaps.value = o.caps || 0;
  U.uRain.value = o.rain; U.uRainA.value = o.rainA || .32; U.uRainSl.value = o.slant == null ? .5 : o.slant; U.uRainSp.value = o.rsp || 24; U.uRainLen.value = o.rlen || 1.1; U.uDeb.value = o.deb || 0;
  U.uMirror.value = o.mirror ? 1 : 0; U.uFlash.value = (o.flash || 0) * .5; U.uToon.value = .5; U.uStreak.value = o.streak || 0; U.uMist.value = o.mist || 0; mist.visible = (o.mist || 0) > 0; U.uWet.value = o.wet || 0; U.uWall.value = o.wall || 0;
  SH = o.sh || null; post.comp.uniforms.bloom.value = o.bloom == null ? 1 : o.bloom;
  for (let i = 0; i < 4; i++) WAKE(i, 0, 0, 0, 0, 1, 0);
  boat.visible = false; hidePeople(); floatDebris(T, o.level, !!o.floats); rain.visible = o.rain > 0; debris.visible = (o.deb || 0) > 0; bolts.forEach((b) => { b.visible = false; });
}
function bolt(i, on, x, z) { const b = bolts[i]; b.visible = on; if (on) { b.position.set(x, 0, z); b.lookAt(camera.position.x, 0, camera.position.z); } }
function oceanBase(s, T) {
  VW.visible = false; OW.visible = true; U.uWorld.value = 1; setWaves("ocean"); setEnv(ENV.day);
  U.uLevel.value = 0; U.uWind.value = 0; U.uWaveA.value = 1; U.uCaps.value = .92; U.uRain.value = 0; U.uDeb.value = 0; U.uMirror.value = 0; U.uFlash.value = 0; U.uToon.value = .5;
  rain.visible = false; debris.visible = false; mist.visible = false; bolts.forEach((b) => { b.visible = false; }); U.uStreak.value = 0; U.uMist.value = 0; U.uWet.value = 0; U.uWall.value = 0; SH = null; post.comp.uniforms.bloom.value = .3;
  for (let i = 0; i < 4; i++) WAKE(i, 0, 0, 0, 0, 1, 0);
  [cargo, cargoB, cutA, cutB, rhib, jetM, heliM, cutC, ...links, ...pings].forEach((o) => { o.visible = false; });
}

// ---------------------------------------------------------------- the shots: s = seconds into the shot, T = master time
const SHOT = {
  storm(s, T) {                                                           // surge running up the beach into the first houses
    setEnv(ENV.storm); const fl = flash(s, [.75, 1.9]);
    villageBase(s, T, { level: lerp(.75, 1.62, easeIO(win(s, -.2, 2.8))), wind: 1, rain: 1, rainA: .3, slant: .85, rsp: 27, deb: 1, flash: fl, waveA: 1.6, caps: .5, streak: 1, mist: .9, wet: 1, wall: .7 });
    const k = easeIO(win(s, -.2, 2.8)), sh = shake(T, .05);
    cam(add3(L3([-46, 2.4, 19.5], [-43, 2.55, 19], k), sh), add3(L3([-12, 7.4, 4], [-10, 8, 3], k), sh), 62, Math.sin(T * 1.7) * .012);
    bolt(0, fl > .25 && s < 1.2, 110, -160);
  },
  street1(s, T) {                                                         // the flooded street after the landfall
    setEnv(ENV.storm, { fogD: .012 }); const fl = flash(s, [1.35]);
    villageBase(s, T, { level: 2.22, wind: .5, rain: .9, rainA: .26, slant: .4, deb: .25, flash: fl, mirror: true, floats: true, waveA: .5, mist: .45, wet: 1, streak: .25 });
    const k = easeIO(win(s, -.2, 2.6)), sh = shake(T, .018);
    cam(add3(L3([-52, 3.3, -35], [-46.5, 3.25, -35.5], k), sh), add3([0, 4.7, -36.3], sh), 58);
  },
  village(s, T) {                                                         // a remote village on the coast, the storm wall out at sea
    setEnv(ENV.pre); U.uFogC.value.set(.27, .32, .37); U.uFogD.value = .0036;
    villageBase(s, T, { level: 0, wind: .32, rain: 0, waveA: 1.1, caps: .95, wall: 1, sh: { c: [0, 0, -30], r: 150, k: .5 }, bloom: .8 });
    const k = win(s, -.2, 2.3);
    cam(L3([-58, 46, -116], [-50, 42, -108], k), L3([6, 9, 30], [7, 9, 32], k), 48);
  },
  shore(s, T) {                                                           // the houses are right at the sea
    setEnv(ENV.pre, { fogD: .006 });
    villageBase(s, T, { level: lerp(.1, .3, win(s, 0, 2.1)), wind: .5, rain: .25, rainA: .2, slant: .6, waveA: 1.25, caps: .72, wet: .35, streak: .3, sh: { c: [12, 0, 8], r: 70, k: .4 } });
    const k = easeIO(win(s, -.2, 2.3)), y = 1.5 + waveY(24, 33, T, 3) * .6;
    cam(L3([27, y + .6, 37], [23.5, y + .5, 33.5], k), L3([12, 3.8, -2], [12, 4.1, -2], k), 56, Math.sin(T * 1.3) * .01);
  },
  palms(s, T) {                                                           // the cyclone arrives
    setEnv(ENV.storm); const fl = flash(s, [.55, 2.25, 2.5]);
    villageBase(s, T, { level: lerp(.95, 1.5, easeIO(win(s, -.2, 4.1))), wind: lerp(.82, 1.06, easeIO(win(s, 0, 2))), rain: 1, rainA: .3, slant: .9, rsp: 28, deb: 1, flash: fl, waveA: 1.6, caps: .45, streak: 1, mist: 1, wet: 1, wall: .5 });
    const k = easeIO(win(s, -.2, 4.1)), sh = shake(T, .045);
    cam(add3(L3([13, 2.3, 16.5], [8.5, 2.5, 15.8], k), sh), add3(L3([-16, 8.6, 8.5], [-17, 9.4, 8], k), sh), 66, Math.sin(T * 1.9) * .015);
    bolt(0, fl > .2 && s < 1, -170, 60); bolt(1, fl > .2 && s > 2, -210, -40);
  },
  flood(s, T) {                                                           // the rescue boat through the flooded village, from the air
    setEnv(ENV.flood);
    const level = 2.25, bx = lerp(-44, -13, win(s, -.3, 4.5)), bz = -36 + Math.sin(s * .8) * .6;
    villageBase(s, T, { level, wind: .22, rain: .4, rainA: .18, slant: .25, mirror: true, floats: true, waveA: .4, wet: .8, sh: { c: [bx, 0, bz], r: 70, k: .45 } });
    boat.visible = true; placeBoat(bx, bz, .04, T, level, 1); crewDefault(T, 2); pose.wave(crew.bow, T * .5, false);
    WAKE(0, bx, bz, .04, .85, 2.4, 1);
    roofCrowd(T, flatHouses.filter((h) => Math.abs(h.x - bx) < 42 && Math.abs(h.z + 36) < 18).slice(0, 7));
    cam([bx - 5, 47, bz + 19], [bx + 5, 0, bz - 2], 44);
  },
  street2(s, T) {                                                         // people come down from a roof into the boat
    setEnv(ENV.flood, { fogD: .008 });
    const level = 2.25, h = HA, zf = h.z + h.d / 2, lx = h.x - .6, bx = lx - .9, bz = zf + 2.1;
    villageBase(s, T, { level, wind: .2, rain: .45, rainA: .2, slant: .22, mirror: true, floats: true, waveA: .35, wet: .8, sh: { c: [h.x, 0, h.z + 4], r: 40, k: .45 } });
    boat.visible = true; placeBoat(bx, bz, 0, T, level, 0); crewDefault(T, 1); WAKE(0, bx, bz, 0, .85, 2.4, .12);
    // ladder from the boat up to the parapet
    const top = h.top + .7, foot = [lx, level + .25, zf + 1.35], head = [lx, top, zf + .2], Ln = Math.hypot(head[1] - foot[1], head[2] - foot[2]);
    ladder.visible = true; ladder.position.set(...foot); ladder.rotation.set(-Math.atan2(foot[2] - head[2], head[1] - foot[1]), 0, 0); ladder.scale.set(1, Ln / 3.9, 1);
    const cl = people[0], k = lerp(.86, .2, easeIO(win(s, -.2, 3.3))), py = lerp(foot[1], head[1], k), pz = lerp(foot[2], head[2], k) + .2;
    cl.visible = true; cl.position.set(lx, py - .55, pz); cl.rotation.set(-.2, Math.PI, 0); pose.reach(cl, .82); const st = Math.sin(s * 5.5) * .35; cl.userData.legL && (cl.userData.legL.rotation.set(-.5 + st, 0, 0), cl.userData.legR.rotation.set(-.5 - st, 0, 0));
    // rescuer at the foot of the ladder reaching up, one more on the roof steadying it, mother and child waiting
    crew.bow.position.set(.95, .16, .32); crew.bow.rotation.set(0, Math.PI, 0); pose.reach(crew.bow, .78 + Math.sin(s * 2) * .05);
    const r2 = people[1]; r2.visible = true; r2.position.set(lx + .75, h.top, zf - .75); r2.rotation.set(.25, 2.6, 0); pose.reach(r2, .35);
    const m = people[3]; m.visible = true; m.position.set(lx - 1.5, h.top, zf - 1); m.rotation.set(0, .3, 0); pose.stand(m); m.userData.armR.rotation.set(0, 0, -.5);
    child.visible = true; child.position.set(lx - 1.05, h.top, zf - .85); child.rotation.set(0, .2, 0); pose.stand(child);
    const o2 = people[4]; o2.visible = true; o2.position.set(lx + 2.4, h.top, zf - 1.1); o2.rotation.set(0, -.2, 0); pose.wave(o2, T, false);
    const kc = easeIO(win(s, -.2, 3.6));
    cam(L3([h.x + 8.2, level + 1.45, zf + 7.4], [h.x + 7, level + 1.6, zf + 6.9], kc), L3([h.x - 1, level + 2.25, zf + .5], [h.x - 1.2, level + 2.4, zf + .5], kc), 46);
  },
  river(s, T) {                                                           // back alive: the boat reaches the cyclone shelter
    setEnv(ENV.dawn);
    const level = 2.2, k = ease(win(s, -.3, 4.3)), bx = lerp(6, -13.2, k), bz = lerp(-61.4, -62.4, k), a = Math.PI + .05, sp = 1 - k;
    villageBase(s, T, { level, wind: .16, rain: .14, rainA: .14, slant: .2, mirror: true, floats: false, waveA: .35, wet: .6, sh: { c: [-26, 0, -62], r: 64, k: .6 }, bloom: .7 });
    boat.visible = true; placeBoat(bx, bz, a, T, level, sp); crewDefault(T, 4); pose.wave(crew.bow, T * .6, false); WAKE(0, bx, bz, a, .85, 2.4, .2 + sp);
    // people at the shelter: on the walkway and at the water's edge
    const S = info.shelter, cs = Math.cos(S.ry), sn = Math.sin(S.ry), wp = (lx, ly, lz) => [S.x + lx * cs + lz * sn, S.y + ly, S.z - lx * sn + lz * cs];
    [[-6, 0], [-3.4, 1], [1.5, 0], [4.6, 1], [7.8, 0]].forEach(([lx, wv], i) => { const f = people[i]; f.visible = true; f.position.set(...wp(lx, 3.6, 5.6)); f.rotation.set(0, S.ry, 0); pose.stand(f); if (wv) pose.wave(f, T + i, i % 2 === 0); });
    [[-18.4, -60.4], [-19.2, -62.6], [-18.7, -64.4], [-21.4, -61.4]].forEach(([x, z], i) => { const f = people[6 + i]; f.visible = true; f.position.set(x, hT(x, z), z); f.rotation.set(0, Math.PI / 2 + (i - 1.5) * .2, 0); pose.stand(f); if (i !== 1) pose.wave(f, T * 1.1 + i, i === 0); else pose.reach(f, .45); });
    const kc = easeIO(win(s, -.2, 4));
    cam(L3([bx + 12.5, level + 2.6, bz + 2.6], [bx + 10.5, level + 4.4, bz + 3], kc), L3([-38, 6, -66], [-39, 6.8, -66.5], kc), 50);
  },
  cargo(s, T) {                                                           // the sea lane
    oceanBase(s, T); cargo.visible = true;
    const x = 9 * s, k = win(s, -.2, 3);
    placeShip(cargo, x, 0, 0, T, .7); WAKE(0, x, 0, 0, 10.5, 75, 1);
    cam(L3([x + 150, 78, 62], [x + 140, 72, 56], k), [x - 4, 4, -2], 38);
  },
  port1(s, T) {                                                           // a coast guard cutter at speed
    oceanBase(s, T); cutA.visible = true;
    const x = 12 * s, k = easeIO(win(s, -.2, 3.1));
    placeShip(cutA, x, 0, 0, T, 1); WAKE(0, x, 0, 0, 4.6, 31, 1.15);
    cam(L3([x + 94, 5.2, 27], [x + 86, 6.6, 23], k), L3([x + 12.5, 6.4, 0], [x + 11.5, 6.8, 0], k), 30, Math.sin(T * .9) * .012);
  },
  port2(s, T) {                                                           // coordination: three vessels, linked
    oceanBase(s, T); cutA.visible = cutB.visible = rhib.visible = true;
    const a = -Math.PI / 2, z = -8 * s, pa = [-25, 0, z + 30], pb = [25, 0, z + 4], pr = [0, 0, z - 50 - s * 5];
    placeShip(cutA, pa[0], pa[2], a, T, 1); placeShip(cutB, pb[0], pb[2], a, T, 1); placeShip(rhib, pr[0], pr[2], a, T, 1.6);
    WAKE(0, pa[0], pa[2], a, 4.6, 31, 1.1); WAKE(1, pb[0], pb[2], a, 4.6, 31, 1.1); WAKE(2, pr[0], pr[2], a, 1.5, 4.6, 1.3);
    cam([4, 215, z + 78], [0, 0, z - 6], 40);
    const A = V(pa[0], 15, pa[2] - 6), B = V(pb[0], 15, pb[2] - 6), Rr = V(pr[0], 4, pr[2]);
    [[A, B, .15], [A, Rr, .55], [B, Rr, .85]].forEach(([p, q, t0], i) => { links[i].visible = true; links[i].userData.set(p, q, ease(win(s, t0, t0 + .7)), T, camera, 0, .7); });
    [pa, pb, pr].forEach((p, i) => { for (let j = 0; j < 2; j++) { const m = pings[i * 2 + j], u = ((s * .8 + j * .5 + i * .23) % 1 + 1) % 1, r = lerp(8, i === 2 ? 22 : 40, u); m.visible = s > .1 + i * .35; m.position.set(p[0], 1.6, p[2]); m.scale.set(r, 1, r); m.material.uniforms.uO.value = (1 - u) * .5; } });
  },
  jet(s, T) {                                                             // v3 opening: the PM's jet over the sea, on its way to the summit
    oceanBase(s, T); jetM.visible = true; U.uSun.value.set(.35, .6, .72).normalize();
    const x = -60 + 40 * s, y = 95 + Math.sin(s * 1.3) * .5, k = easeIO(win(s, -.2, 2.8));
    jetM.position.set(x, y, 0); jetM.rotation.set(.05 + Math.sin(s * .9) * .015, 0, .01);
    cam(L3([x - 118, y + 44, 70], [x - 104, y + 36, 46], k), L3([x - 6, y - 8, 6], [x - 2, y - 7, 4], k), 38, .02);
  },
  drill(s, T) {                                                           // v3: joint exercise, cutters in formation with a helicopter overhead
    oceanBase(s, T); cutA.visible = cutC.visible = rhib.visible = heliM.visible = true;
    const x = 10 * s, k = easeIO(win(s, -.2, 3.3));
    placeShip(cutA, x, -26, 0, T, 1); placeShip(cutC, x - 62, -78, 0, T, 1); placeShip(rhib, x + 30 + s * 4, 8, 0, T, 1.6);
    WAKE(0, x, -26, 0, 4.6, 31, 1.1); WAKE(1, x - 62, -78, 0, 4.6, 31, 1.1); WAKE(2, x + 30 + s * 4, 8, 0, 1.5, 4.6, 1.3);
    heliM.position.set(x + 8 + s * 2, 34 + Math.sin(s * 1.6) * .6, 2); heliM.rotation.set(.04, 0, -.1); heliM.userData.rotor.rotation.y = T * 21; heliM.userData.tail.rotation.z = T * 40;
    cam(L3([x + 120, 62, 92], [x + 98, 48, 80], k), L3([x + 4, 10, 0], [x + 2, 12, 0], k), 40);
  },
  cargo2(s, T) {                                                          // seafarers' security: escorting a merchant ship
    oceanBase(s, T); cargoB.visible = cutA.visible = rhib.visible = true; U.uSun.value.set(-.5, .55, .66).normalize();
    const x = 9 * s, k = easeIO(win(s, -.2, 3.2));
    placeShip(cargoB, x + 122, -52, 0, T, .7); placeShip(cutA, x, 0, 0, T, 1); placeShip(rhib, x + 44 + s * 3, 22, 0, T, 1.6);
    WAKE(0, x + 122, -52, 0, 10.5, 75, 1); WAKE(1, x, 0, 0, 4.6, 31, 1.1); WAKE(2, x + 44 + s * 3, 22, 0, 1.5, 4.6, 1.3);
    cam(L3([x - 78, 30, 30], [x - 70, 26, 26], k), [x + 70, 9, -24], 38);
  },
};

// ---------------------------------------------------------------- render
function renderAt(T) {
  T = clamp(T, 0, TOTAL - 1e-4);
  let sl = SLOTS[SLOTS.length - 1]; for (const c of SLOTS) if (T < c.t0 + c.dur + 2 * PAD) { sl = c; break; }
  const s = T - sl.t0 - PAD;
  U.uT.value = T + 40;
  SHOT[sl.name](s, T + 40);
  camera.updateMatrixWorld();
  if (SH && SH.k > 0) { U.uShK.value = SH.k; shadow.render(scene, SH.c, SH.r, [sky, waterV, waterO, rain, debris, mist, info.decals, ...bolts, ...links, ...pings]); } else U.uShK.value = 0;
  if (U.uMirror.value > .5) mirror.render(scene, camera, U.uLevel.value, [waterV, rain, debris, mist, ...bolts]);
  post.render(scene, camera);
  window.__shot = sl.name;
}
window.__shots = { SLOTS, TOTAL, PAD, renderAt, info };
const q = new URLSearchParams(location.search);
renderAt(parseFloat(q.get("t") || "0"));
window.__hf = window.__hf || {}; window.__hf.buildReady = window.__hf.buildReady || {}; window.__hf.buildReady.scene = (document.fonts ? document.fonts.ready : Promise.resolve()).then(() => true);
window.addEventListener("hf-seek", (e) => renderAt(e.detail.time));
