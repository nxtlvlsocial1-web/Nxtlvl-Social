// ---------------------------------------------------------------- the film (v3 scenario): every state is a function of t, timed to
// the voiceover. After a storm the drone climbs from a pad beside a truss bridge, flies the bottom chord, turns to face one
// weld, rides out a gust and takes the photo.
const T = {
  s1: Ls("under") - .25, oneW: wordAt("hook", "one"), weld: wordAt("hook", "weld"),        // weld push-in -> under the bridge
  s2p: Ls("how") - .25, spin: wordAt("how", "drone") - .35,                                  // the drone on its pad spins up
  s2: Ls("req1") - .25, lift: wordAt("req1", "climb"), pushes: wordAt("push", "push"), double: wordAt("double", "double"), thrust: wordAt("double", "thrust"),
  s5: Ls("req2") - .3, twists: wordAt("req2", "steady"),
  cw: wordAt("cancel", "clockwise"), ccw: wordAt("cancel", "counter"), cancel: wordAt("twist", "cancel"),
  s7: Ls("req3") - .3, girder: wordAt("req3", "girder"), tilts: wordAt("tilt", "tilts") - .05,
  s8: Ls("back") - .25, dips: wordAt("back", "dips") - .08, carries: wordAt("back", "carries"), along: wordAt("back", "along"),
  s9: Ls("turn") - .3, speeds: wordAt("turn", "speed"), slows: wordAt("turn", "diagonal"), rotates: wordAt("turn", "turns"), face: wordAt("turn", "face"),
  s10: Ls("req4") - .3, gust: wordAt("req4", "gust"),                                       // the gust under the chord
  s11: wordAt("gyro", "feels") - .15,                                                       // cut into the flight controller
  wobble: wordAt("gyro", "wobble"), corrects: wordAt("gyro", "corrects"), motors: wordAt("gyro", "motors"), thousands: wordAt("gyro", "thousands"),
  vf: Ls("holds") - .3, holds: wordAt("holds", "holds"), shot: wordAt("holds", "shot"), sharp: wordAt("holds", "sharp"),   // the photo
  s12: Ls("four") - .3, one: wordAt("four", "one"),
  s13: Ls("zurel") - .35,
};
T.gyro = T.s11 + .3; T.ctrl = T.s11 + .1;
T.s4 = T.s5; T.weight = T.s5; T.hovers = T.s5;                                            // no hover beat
T.climb1 = T.s5 - .35;                                                                    // the climb ends at waypoint 01
T.go0 = T.tilts - .1; T.go1 = T.rotates - .3;                                             // the flight along the chord
const HOV = HOLDP;

// ---- slow motion: windows where the physical world (props, air, drips, dust, flight) runs slower than the voiceover.
// [start, ramp in, hold until, ramp out, speed]; the story beats stay on the voice, only the physics slows.
const SLOMO = [
  [-1, .01, 2.6, 1.2, .2],                                  // hook: the drips hang in the air, then fall
  [T.spin - .1, .3, T.s2 - .55, .45, .3],                   // the props spin up in slow motion
  [T.s8 + .85, .35, T.dips + .7, .55, .2],                  // forward flight: the nose dips in slow motion
  [T.gust - .4, .3, T.gust + 1.1, .6, .2],                   // the gust hits in slow motion, the recovery runs at real speed
  [T.s12 + .15, .45, T.s13 - .35, .45, .15],                // hero: four motors, one brain
];
function speedAt(t) { let s = 1; for (const [a, ri, b, ro, k] of SLOMO) { const w = ss(t, a, a + ri) * (1 - ss(t, b, b + ro)); s = Math.min(s, lerp(1, k, w)); } return s; }
const slowK = (t) => clamp((1 - speedAt(t)) / .8);
const HV = 5.6;                                   // hover prop speed on screen (rev/s; a "camera" speed, not the real rpm)

// ---- prop speed per motor (rev/s on screen) and the glows
function rate(i, t) {
  if (t < T.s2) return HV * ss(t, T.spin, T.spin + 1.5);                         // off on the pad, then the spin-up
  if (t < T.s4) return lerp(1.0, 2.0, ss(t, T.double, T.double + .7));            // lift: x2 on "double"
  if (t < T.cw) return i === 0 ? lerp(0, 3.2, ss(t, T.s5 + .1, T.s5 + .9)) : 0;   // one prop alone
  if (t < T.s7) {
    if (i === 0) return 3.2;
    if (i === 2) return lerp(0, 3.2, ss(t, T.cw, T.cw + .6));
    return lerp(0, 3.2, ss(t, T.ccw, T.ccw + .6));
  }
  if (t < T.s8) return HV;
  if (t < T.s9) return HV * (i >= 2 ? lerp(1, 1.35, ss(t, T.s8 + .2, T.s8 + 1)) : lerp(1, .85, ss(t, T.s8 + .2, T.s8 + 1)));
  if (t < T.s10) {
    const up = ss(t, T.speeds - .1, T.speeds + .6) * (1 - ss(t, T.rotates + 1.3, T.rotates + 2)), dn = ss(t, T.slows - .1, T.slows + .6) * (1 - ss(t, T.rotates + 1.3, T.rotates + 2));
    return HV * (i % 2 === 0 ? 1 + .38 * up : 1 - .3 * dn);
  }
  return HV;
}
const ANG_DT = 1 / 240, ANG = [[], [], [], []], SIM = [];
for (let i = 0; i < 4; i++) { let a = hash(i * 5.7) * 6.28; for (let k = 0; k <= Math.ceil(DUR / ANG_DT) + 2; k++) { ANG[i].push(a); a += rate(i, k * ANG_DT) * speedAt(k * ANG_DT) * Math.PI * 2 * ANG_DT; } }
{ let s = 0; for (let k = 0; k <= Math.ceil(DUR / ANG_DT) + 2; k++) { SIM.push(s); s += speedAt(k * ANG_DT) * ANG_DT; } }
const simT = (t) => { const f = Math.max(0, t) / ANG_DT, k = Math.min(SIM.length - 2, Math.floor(f)); return lerp(SIM[k], SIM[k + 1], f - k); };
const angleAt = (i, t) => { const f = t / ANG_DT, k = Math.min(ANG[i].length - 2, Math.floor(f)); return lerp(ANG[i][k], ANG[i][k + 1], f - k); };
const blurOf = (r) => clamp((r - .7) / 3.2);

// ---- the flight: climb, then along the chord, both eased in sim time (so slow motion slows the flight too)
const SL0 = simT(T.lift), SL1 = simT(T.climb1), SG0 = simT(T.go0), SG1 = simT(T.go1);
const TRAVEL = CLB.distanceTo(HOLDP), AMAX = 5.7735 * TRAVEL / ((SG1 - SG0) ** 2);
const travK = (st) => smr(clamp((st - SG0) / (SG1 - SG0)));

// ---- the drone's pose
function droneAt(t) {
  const st = simT(t), air = ss(t, T.lift - .05, T.lift + .6);
  const cy = smr(clamp((st - SL0) / (SL1 - SL0))), k = travK(st);
  const p = { x: lerp(CLB.x, HOLDP.x, k), y: lerp(GND, CLB.y, cy), z: lerp(CLB.z, HOLDP.z, k), yaw: 0, pitch: 0, roll: 0 };
  // wind and micro-corrections: tiny, always on once it flies (it holds still)
  const wn = air * .55;
  p.roll += wn * (.012 * Math.sin(st * 2.3) + .006 * Math.sin(st * 5.1 + 1));
  p.pitch += wn * (.008 * Math.sin(st * 1.7 + 2) + .004 * Math.sin(st * 4.3));
  p.y += wn * .006 * Math.sin(st * 1.3);
  p.x += wn * .004 * Math.sin(st * .9);
  // twist demo: the body turns against the one spinning prop, then the pairs cancel it
  if (t > T.s5 && t < T.s7) p.yaw = .55 * ss(t, T.s5 + .5, T.twists + 1.2) * (1 - ss(t, T.ccw + .2, T.cancel + .5));
  // forward flight: the pitch follows the acceleration (nose down to speed up, up to brake), plus the commanded tilt
  if (t > T.s7) {
    const h = .04, acc = TRAVEL * (travK(st + h) - 2 * travK(st) + travK(st - h)) / (h * h);
    p.pitch += -.24 * acc / AMAX - .06 * ss(t, T.tilts - .15, T.tilts + .4) * (1 - ss(t, T.dips, T.along));
  }
  // turn: yaw 90 degrees in place, to face the weld
  if (t > T.s9) p.yaw = Math.PI / 2 * ss(t, T.slows + .15, T.rotates + 1.1);
  // the gust (sim time, so the hit plays in slow motion): pushed toward the steel, leans back into it, pulled back onto the hold point
  if (t > T.s10 && t < T.s12) {
    const u = simT(t) - simT(T.gust);
    if (u > 0) {
      const kk = 2.1, push = u * kk * Math.exp(1 - u * kk);
      p.x -= .15 * push; p.y -= .022 * push;
      p.pitch += .2 * push + .06 * Math.sin(u * 11) * Math.exp(-u * 1.8);
      p.roll += .05 * Math.sin(u * 8 + 1) * Math.exp(-u * 1.6);
    }
  }
  // end: it backs away from the bridge and climbs out
  if (t > T.s13) { const u = t - T.s13; p.x += .2 * u * u; p.y += .13 * u * u; p.pitch += .07 * ss(t, T.s13, T.s13 + 1); }
  return p;
}

// ---- cameras: one function per shot -> {p: position, l: look-at, fov, f: focus distance, ap: aperture, ty: frame centre px}
const camKeys = (t, keys) => { const k = kf(t, keys); return { p: v3(k.x, k.y, k.z), l: v3(k.lx, k.ly, k.lz), fov: k.fov, ap: k.ap, ty: 960 }; };
const SHOTS = [
  [0, T.s1, (t, u, D) => camKeys(t, [     // hook: low and wide on the wet truss, a slow push in to one weld
    [0, { x: 1.55, y: .85, z: ZW - 2.9, lx: -.85, ly: 2.15, lz: ZW + .6, fov: 42, ap: .004 }],
    [T.oneW - .2, { x: .55, y: 1.42, z: ZW - 1.75, lx: -.86, ly: 2.0, lz: ZW + .15, fov: 35, ap: .008 }],
    [T.s1, { x: .4, y: 1.66, z: ZW - 1.55, lx: WELD.x, ly: WELD.y, lz: WELD.z, fov: 31, ap: .012 }],
  ])],
  [T.s1, T.s2p, (t, u, D) => {           // under the bridge: from behind the pad, the whole route draws in
    const k = smr(u);
    return { p: v3(lerp(.34, .3, k), lerp(.4, .48, k), PAD.z + lerp(2.3, 2.0, k)), l: v3(-.42, lerp(.82, .9, k), ZW + 1.9), fov: 50, ap: .003, ty: 1000 };
  }],
  [T.s2p, T.s2, (t, u, D) => {           // on the pad: low 3/4 front, push in while the props spin up
    const a = lerp(.78, .52, u), r = lerp(1.0, .8, smr(u));
    return { p: v3(D.x + Math.sin(a) * r, D.y + lerp(.09, .13, u), D.z - Math.cos(a) * r), l: v3(D.x, D.y + .01, D.z), fov: 36, ap: .01, ty: 1010 };
  }],
  [T.s2, T.s4, (t, u, D) => {            // climb: side view into one rotor, pull back as thrust grows (the world drops away)
    const m = DRONE.localToWorld(MP[1].clone());
    const k = kf(t, [[T.s2, { d: .44, h: .05, a: .55 }], [T.double, { d: .5, h: .06, a: .5 }], [T.thrust + .4, { d: .72, h: .08, a: .42 }], [T.s4, { d: .74, h: .08, a: .4 }]]);
    return { p: v3(m.x + Math.sin(k.a) * k.d, m.y + k.h, m.z - Math.cos(k.a) * k.d), l: v3(m.x, m.y + .02, m.z), fov: 36, ap: .02, ty: 1060 };
  }],
  [T.s4, T.s5, (t, u, D) => ({ p: v3(D.x + 2, D.y, D.z), l: D.clone(), fov: 34, ap: .004, ty: 960 })],   // (no hover beat)
  [T.s5, T.s7, (t, u, D) => {            // hold heading: high from the open side, the chord below on the left
    return { p: v3(D.x + lerp(.92, 1.0, u), D.y + lerp(2.28, 2.42, u), D.z + .32), l: v3(D.x, D.y, D.z - .04), fov: 34, ap: .003, ty: 930 };
  }],
  [T.s7, T.s8, (t, u, D) => {            // tilt: clean side profile against the truss
    return { p: v3(D.x + lerp(1.95, 1.8, u), D.y + .08, D.z + .05), l: v3(D.x, D.y + .02, D.z), fov: 32, ap: .004, ty: 950 };
  }],
  [T.s8, T.s9, (t, u, D) => {            // fly the girder: rear 3/4 chase, the chord slides by
    const a = lerp(2.25, 2.0, u);
    return { p: v3(D.x + Math.sin(a) * 1.75, D.y + .4, D.z - Math.cos(a) * 1.75), l: v3(D.x, D.y, D.z - .1), fov: 36, ap: .006, ty: 930 };
  }],
  [T.s9, T.s10, (t, u, D) => {           // turn to face the weld: high 3/4 from behind, the target beyond
    const l = D.clone().lerp(WELD, .35);
    return { p: v3(D.x + lerp(1.72, 1.52, u), D.y + lerp(.95, .84, u), D.z + lerp(1.32, 1.12, u)), l, fov: 38, ap: .004, ty: 880 };
  }],
  [T.s10, T.s11, (t, u, D) => {          // the gust: along the chord, locked on the hold point so the drift toward the steel reads
    const k = smr(u);
    return { p: v3(HOV.x + lerp(.42, .36, k), HOV.y + .1, HOV.z - lerp(1.65, 1.5, k)), l: v3(HOV.x - .2, HOV.y - .02, HOV.z + .1), fov: 38, ap: .005, ty: 980 };
  }],
  [T.s11, T.vf, (t, u, D) => {           // brain: dive onto the flight controller, orbit the IMU, then pull out along a motor wire
    const k = kf(t, [
      [T.s11, { x: .3, y: .26, z: -.44, lx: 0, ly: .04, lz: 0, fov: 36 }],
      [T.s11 + .9, { x: .07, y: .1, z: -.11, lx: -.002, ly: .043, lz: -.004, fov: 34 }],
      [T.wobble + .3, { x: -.02, y: .085, z: -.1, lx: -.007, ly: .043, lz: -.008, fov: 32 }],
      [T.corrects + .6, { x: -.08, y: .09, z: -.07, lx: -.004, ly: .042, lz: -.004, fov: 34 }],
      [T.thousands + .5, { x: -.3, y: .32, z: -.34, lx: -.06, ly: .02, lz: -.06, fov: 36 }],
      [T.vf, { x: -.5, y: .48, z: -.66, lx: 0, ly: 0, lz: 0, fov: 36 }],
    ]);
    const p = DRONE.localToWorld(v3(k.x, k.y, k.z)), l = DRONE.localToWorld(v3(k.lx, k.ly, k.lz));
    return { p, l, fov: k.fov, ap: .035, ty: 980 };
  }],
  [T.vf, T.s12, (t, u, D) => {           // the photo: through the drone's camera, settling, then the focus snaps onto the weld
    const p = DRONE.localToWorld(v3(0, .022, -.09)), sh = .006 * (1 - ss(t, T.vf, T.holds + .7));
    const l = v3(WELD.x, DBL.y1, ZW).add(v3(0, sh * Math.sin(t * 23), sh * Math.sin(t * 17 + 1) + .004));
    return { p, l, fov: 31, ap: .065, ty: 930, ff: lerp(.62, 1, ss(t, T.sharp - .3, T.sharp + .02)), vf: true };
  }],
  [T.s12, T.s13, (t, u, D) => {          // four motors, one brain: hero, slow orbit on the open side, the weld behind
    const a = lerp(1.3, 1.05, u), r = lerp(1.05, 1.2, u);
    return { p: v3(D.x + Math.sin(a) * r, D.y + .36, D.z - Math.cos(a) * r), l: v3(D.x - .05, D.y - .02, D.z), fov: 34, ap: lerp(.006, .013, slowK(t)), ty: 930 };
  }],
  [T.s13, DUR + 1, (t, u, D) => {        // end: low and wide; it backs away from the bridge and climbs out
    return { p: v3(HOV.x + 2.5, HOV.y - .5, HOV.z - 1.5), l: v3(HOV.x + .5, HOV.y + .45, HOV.z + .2), fov: 40, ap: .002, ty: 960 };
  }],
];
const SH = { GUST: 9, BRAIN: 10, VF: 11, HERO: 12, END: 13 };
function shotAt(t) { for (let i = SHOTS.length - 1; i >= 0; i--) if (t >= SHOTS[i][0]) return i; return 0; }

// ---- HTML labels pinned to 3D points (positions written each frame)
const LABELS = {};
document.querySelectorAll("[data-anchor]").forEach((el) => { LABELS[el.dataset.anchor] = el; });
function pin(id, worldP, a, dx = 0, dy = 0) {
  const el = LABELS[id]; if (!el) return;
  if (a < .01) { el.style.opacity = 0; return; }
  V.copy(worldP).project(camera);
  const x = (V.x * .5 + .5) * W, y = (-V.y * .5 + .5) * H;
  el.style.opacity = clamp(a).toFixed(3);
  el.style.transform = `translate(${(x + dx).toFixed(1)}px, ${(y + dy).toFixed(1)}px) translate(-50%, -50%)`;
}

// ---- one frame
function frame(t) {
  const P = droneAt(t); poseDrone(P);
  const D = DRONE.position;
  const si = shotAt(t), [s0, s1, fn] = SHOTS[si];
  const c = fn(t, clamp((t - s0) / (s1 - s0)), D);
  // polish: a short settle after each cut (the camera eases in), and a soft handheld drift
  const dist = c.p.distanceTo(c.l);
  if (si > 0 && si < SH.END && !c.vf) { const k = 1 - ss(t, s0, s0 + .55); c.p.sub(c.l).multiplyScalar(1 + .07 * k).add(c.l); }
  const hx = .6 * Math.sin(t * .73 + 1.1) + .4 * Math.sin(t * 1.37 + .3), hy = .6 * Math.sin(t * .61 + 2.2) + .4 * Math.sin(t * 1.13), hz = Math.sin(t * .53 + .7);
  const amp = (si === SH.BRAIN ? .0012 : c.vf ? 0 : .004) * dist;
  c.p.x += hx * amp; c.p.y += hy * amp; c.p.z += hz * amp * .6; c.l.x += hx * amp * .3; c.l.y += hy * amp * .3;
  camera.fov = c.fov; camera.position.copy(c.p); camera.up.set(0, 1, 0); camera.lookAt(c.l);
  camera.setViewOffset(W, H, 0, 960 - (c.ty ?? 960), W, H);
  camera.updateProjectionMatrix(); camera.updateMatrixWorld(true);
  // focus on the look-at point (the photo shot racks focus onto the weld)
  cocPass.uniforms.uF.value = c.p.distanceTo(c.l) * (c.ff || 1); cocPass.uniforms.uAp.value = c.ap;
  // lights follow the drone
  key.position.copy(D).add(V.set(-1.6, 3.2, 1.2)); key.target.position.copy(D);
  const rimA = si === SH.HERO ? lerp(-.55, .75, ss(t, T.s12, T.s13)) : 0;
  rim.position.copy(D).add(V.set(2.2, 1.0, -2.6).applyAxisAngle(V2.set(0, 1, 0), rimA)); rim.target.position.copy(D);
  rim.intensity = si === SH.HERO ? 2.3 : 1.6;
  fill.position.copy(D).add(V.set(2, -.6, 2)); fill.target.position.copy(D);

  // props
  for (let i = 0; i < 4; i++) {
    const r = rate(i, t);
    let glowK = 0, ringK = 0, ledK = t < T.spin ? .05 : .25;
    if (t > T.s8 && t < T.s9 && i >= 2) { glowK = ss(t, T.s8 + .1, T.s8 + .6); ringK = glowK; ledK = 1; }
    if (t > T.s9 && t < T.s10 && i % 2 === 0) { glowK = ss(t, T.speeds - .1, T.speeds + .4) * (1 - ss(t, T.rotates + 1.2, T.rotates + 1.8)); ringK = glowK; ledK = .25 + glowK; }
    if (t > T.motors - .4 && t < T.s13 + .6 && si !== SH.VF) { const g = ss(t, T.motors - .3 + i * .08, T.motors + .1 + i * .08) * (1 - ss(t, T.s13, T.s13 + .6)); ringK = Math.max(ringK, g); ledK = Math.max(ledK, .25 + g); glowK = Math.max(glowK, g * .6); }
    lookMotor(i, angleAt(i, t), blurOf(r * speedAt(t)), glowK, ringK, ledK);
  }

  // wind: on the bridge in the hook, behind the flight, and the gust
  const gustW = t > T.s10 && t < T.s11 ? ss(t, T.gust - .55, T.gust - .1) * (1 - ss(t, T.gust + 1.4, T.s11)) : 0;
  const wc = si <= 1 ? V3.set(-.2, 1.55, si === 0 ? ZW - .2 : ZW + 2.2) : D;
  placeWind(simT(t), (si === 0 ? .5 : si === 1 ? .85 : 0) + (t > T.s8 && t < T.s9 ? .7 * ss(t, T.carries - .4, T.carries + .3) : 0) + 1.5 * gustW, wc);

  // the scenario: the drips, the flight path (drawn under the bridge, then followed), the heading line, the hold point
  placeDrips(simT(t), (si === SH.BRAIN ? 0 : 1) * (1 - ss(t, T.s13, T.s13 + 1)));
  const pathA = si === 1 ? 1 : si >= 2 && si <= 8 ? (si === 3 ? .7 : .5) * (si === 8 ? 1 - ss(t, T.rotates - .2, T.rotates + .6) : 1) : 0;
  placePath(si === 1 ? ss(t, T.s1 + .35, Le("under") + .1) : 1, pathA);
  const hdgA = si === 5 ? ss(t, T.s5 + .2, T.s5 + .6) * (1 - ss(t, T.s7 - .35, T.s7)) * .95 : si === 8 ? ss(t, T.rotates, T.rotates + .5) * .95 : 0;
  placeHdg(hdgA, si === 8 ? Math.max(.2, D.distanceTo(WELD) - .06) : 1.2);
  const holdA = si === 8 ? .75 * ss(t, T.rotates + .2, T.face + .3) : si === SH.GUST ? .9 * ss(t, T.s10, T.s10 + .4) : 0;
  placeHold(HOV, D, holdA, si === SH.GUST ? .95 : 0);
  { const de = document.getElementById("v_drift"); if (de) { const v = Math.round(Math.hypot(D.x - HOV.x, D.z - HOV.z) * 100) + " CM"; if (de.textContent !== v) de.textContent = v; de.classList.toggle("on", t > T.gust + .2); } }

  // lift: airflow through the front-right rotor, the thrust arrow grows x4 on "four times the thrust"
  const liftOn = t > T.s2 - .1 && t < T.s4 + .1;
  for (let i = 0; i < 4; i++) {
    let amt = 0, sp = 1;
    if (liftOn && i === 1) { amt = ss(t, T.s2 + .1, T.pushes + .2); sp = lerp(.55, 1.15, ss(t, T.double, T.double + .7)); }
    if (t > T.s8 && t < T.s9 && i >= 2) { amt = .5 * ss(t, T.s8 + .2, T.s8 + .8); sp = 1.2; }
    placeFlow(i, simT(t), amt, sp, i === 1 && liftOn ? .5 : .36);
  }
  const big = ss(t, T.pushes - .1, T.pushes + .5), x4 = ss(t, T.thrust - .55, T.thrust + .35);
  setArrow(BIG, lerp(.035, .11, x4) * big, liftOn ? big : 0, lerp(.8, 1.1, x4));
  for (let i = 0; i < 4; i++) {
    let len = 0, a = 0;
    if (t > T.s7 && t < T.s9) { const f = t < T.s8 ? ss(t, T.tilts, T.tilts + .4) : 1; const fo = 1 - ss(t, T.s9 - .3, T.s9); a = f * fo * .95; len = (i >= 2 && t > T.s8 ? .19 : .13) * a; }
    setArrow(THR[i], len, a);
  }
  setArrow(WGT, 0, 0);

  // balance: the body arc and the start ghost (twist), then the paired arcs (cancel)
  const tw = t > T.s5 && t < T.s7;
  BODYARC.position.copy(D).add(V.set(0, .065, 0));
  setArc(BODYARC, ss(t, T.twists - .3, T.twists + .6), tw ? (1 - ss(t, T.cw - .2, T.cw + .2)) * .95 : 0);
  GHOST.position.copy(D); GHOST.rotation.y = 0;
  setLines(GHOST, tw ? .55 * ss(t, T.s5 + .5, T.s5 + 1) * (1 - ss(t, T.ccw + .4, T.cancel + .4)) : 0);
  for (let i = 0; i < 4; i++) {
    let p = 0, a = 0;
    if (tw) {
      if (i === 0) { p = ss(t, T.s5 + .3, T.s5 + 1.1); a = 1; }
      if (i === 2) { p = ss(t, T.cw - .1, T.cw + .6); a = 1; }
      if (i % 2 === 1) { p = ss(t, T.ccw - .1, T.ccw + .6); a = 1; }
      a *= 1 - ss(t, T.s7 - .35, T.s7);
    }
    ARC[i].rotation.y = -(t * 1.1) * MOT[i].dir * .25;
    setArc(ARC[i], p, a * .95);
  }
  for (const g of [GH_WING, GH_RUDDER, GH_TAIL, GH_FLAP]) setLines(g, 0);
  for (let i = 0; i < 4; i++) setLines(PROPRING[i], 0);

  // turn: the heading ring under the drone
  const tn = si === 8 ? ss(t, T.s9, T.s9 + .5) * (1 - ss(t, T.s10 - .3, T.s10)) : 0;
  HEADING.position.copy(D).add(V.set(0, -.15, 0)); HEADING.userData.needle.rotation.y = P.yaw;
  setLines(HEADING, tn * .9);

  // brain: chip frames, the gyro gizmo, pulses to the motors
  const br = si === SH.BRAIN;
  IMU_FR.userData.m.opacity = br ? ss(t, T.gyro - .3, T.gyro + .2) : 0;
  MCU_FR.userData.m.opacity = br ? ss(t, T.ctrl - .2, T.ctrl + .3) * (1 - ss(t, T.gyro, T.gyro + .5)) * .9 : 0;
  setLines(GYRO, br ? ss(t, T.gyro, T.gyro + .4) * (1 - ss(t, T.corrects + .6, T.corrects + 1.2)) : 0);
  GYRO.rotation.set(-P.pitch * 2, 0, -P.roll * 2);
  placeBeads(t, (br || si === SH.HERO) ? ss(t, T.corrects - .3, T.corrects + .3) * (1 - ss(t, T.s13, T.s13 + .5)) : 0, lerp(.8, 1.7, ss(t, T.corrects, T.thousands + .4)));
  glowL.position.copy(DRONE.localToWorld(v3(0, FC_Y + .02, 0))); glowL.intensity = br ? .02 * ss(t, T.ctrl - .2, T.ctrl + .3) : 0;

  // world, grade and the shutter flash on "sharp"
  TERR.children[0].material.opacity = .26 * (t > T.s13 ? 1 + .3 * ss(t, T.s13, T.s13 + 1) : 1);
  renderer.toneMappingExposure = si === SH.BRAIN ? .7 : 1;
  grade.uniforms.uTime.value = t;
  grade.uniforms.uVig.value = .32 + .14 * slowK(t) + (c.vf ? .12 : 0);
  placeMotes(simT(t), (c.vf ? .4 : 1) * (1 - ss(t, T.s13, T.s13 + 1)));
  grade.uniforms.uTop.value = .55;
  grade.uniforms.uDark.value = .6 * ss(t, T.s13 + .4, T.s13 + 1.4);
  grade.uniforms.uFlash.value = t > T.sharp ? .75 * Math.exp(-(t - T.sharp) * 9) : 0;

  // pinned labels
  const lbl = (id, p, a, dx, dy) => pin(id, p, a, dx, dy);
  for (let i = 0; i < 4; i++) {
    const a = tw ? (i === 0 ? ss(t, T.s5 + .6, T.s5 + 1) : i === 2 ? ss(t, T.cw, T.cw + .4) : ss(t, T.ccw, T.ccw + .4)) * (1 - ss(t, T.s7 - .35, T.s7)) : 0;
    lbl("rot" + i, DRONE.localToWorld(along(i, R_ARM + .07, .04)), a, i === 2 ? -235 : 0, i === 2 ? 75 : 0);   // the bottom label steps aside of the captions
  }
  lbl("imu", DRONE.localToWorld(FC.userData.imu.clone().add(V.set(0, .004, 0))), br ? ss(t, T.gyro, T.gyro + .3) * (1 - ss(t, T.thousands + .2, T.thousands + .6)) : 0, -150, -40);
  lbl("mcu", DRONE.localToWorld(FC.userData.mcu.clone().add(V.set(0, .004, 0))), br ? ss(t, T.ctrl, T.ctrl + .3) * (1 - ss(t, T.gyro - .1, T.gyro + .3)) : 0, 120, -70);
  const tgA = si === 0 ? ss(t, T.weld - .1, T.weld + .2) : si === 1 ? 1 - ss(t, T.s2p - .4, T.s2p) : si === 8 ? ss(t, T.face - .3, T.face + .1) * (1 - ss(t, T.s10 - .3, T.s10)) : 0;
  lbl("tgt", WELD, tgA);
  { const e = LABELS.tgt; if (e) e.classList.toggle("lock", si !== 0 || t > T.weld + .35); }
  lbl("lz", V3.copy(PAD).add(V.set(0, .02, 0)), si === 1 ? ss(t, T.s1 + .3, T.s1 + .7) * (1 - ss(t, T.s2p - .4, T.s2p)) : 0, 0, 46);
  lbl("wp2", HOV.clone().add(V.set(0, .09, 0)), si === 1 ? ss(t, Le("under") - .1, Le("under") + .3) * (1 - ss(t, T.s2p - .4, T.s2p)) : 0, 0, -40);
}
