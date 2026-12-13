// ---------------------------------------------------------------- the film: every state is a function of t, timed to the voiceover
const T = {
  spec: Ls("spec") - .25,                                                                  // cut: the wide bridge hook -> push-in
  s1: Ls("nowings") - .15, wings: wordAt("nowings", "wings") - .1, rudder: wordAt("nowings", "rudder") - .12, flaps: wordAt("nowings", "flaps") - .12, just: wordAt("nowings", "just"), props: wordAt("nowings", "propellers"),
  s2: Ls("req1") - .25, pushes: wordAt("push", "push"), double: wordAt("double", "double"), thrust: wordAt("double", "thrust"),
  s5: Ls("req2") - .3, twists: wordAt("req2", "spin"),
  cw: wordAt("cancel", "clockwise"), ccw: wordAt("cancel", "counter"), cancel: wordAt("twist", "cancel"),
  s7: Ls("req3") - .3, tilts: wordAt("tilt", "tilts") - .05,
  s8: Ls("back") - .25, dips: wordAt("back", "dips") - .08, push2: wordAt("back", "pushes"), ahead: wordAt("back", "ahead"),
  s9: Ls("turn") - .3, speeds: wordAt("turn", "speed"), slows: wordAt("turn", "diagonal"), rotates: wordAt("turn", "turns"),
  s10: Ls("req4") - .3, gust: wordAt("req4", "gust"),                                       // the gust: wide by the bridge
  s11: wordAt("gyro", "every") - .15,                                                       // cut into the flight controller
  gyro: wordAt("gyro", "every") + .15, wobble: wordAt("gyro", "wobble"), corrects: wordAt("gyro", "corrects"), motors: wordAt("gyro", "motors"), thousands: wordAt("gyro", "thousands"),
  s12: Ls("four") - .3, one: wordAt("four", "one"), every: wordAt("trace", "every"),
  s13: Ls("zurel") - .35,
};
T.s4 = T.s5; T.weight = T.s5; T.hovers = T.s5;                                            // v2 has no hover beat
T.ctrl = T.s11 + .1;
const HOV = v3(0, 1.45, 0);

// ---- slow motion: windows where the physical world (props, air, dust, micro-motion) runs slower than the voiceover.
// [start, ramp in, hold until, ramp out, speed]; the story beats stay on the voice, only the physics slows.
const SLOMO = [
  [-1, .01, 2.5, 1.0, .14],                                 // hook: opens in slow motion (blades visible), ramps to real speed
  [T.s8 + .85, .35, T.dips + .7, .55, .2],                  // forward flight: the nose dips in slow motion, the push snaps back
  [T.gust - .4, .3, T.gust + 1.1, .6, .2],                   // the gust hits in slow motion, the recovery runs at real speed
  [T.s12 + .15, .45, T.s13 - .35, .45, .15],                // hero: four motors, one brain
];
function speedAt(t) { let s = 1; for (const [a, ri, b, ro, k] of SLOMO) { const w = ss(t, a, a + ri) * (1 - ss(t, b, b + ro)); s = Math.min(s, lerp(1, k, w)); } return s; }
const slowK = (t) => clamp((1 - speedAt(t)) / .8);
const HV = 5.6;                                   // hover prop speed on screen (rev/s; a "camera" speed, not the real rpm)

// ---- prop speed per motor (rev/s on screen) and the glows
function rate(i, t) {
  if (t < T.s1) return HV;
  if (t < T.s2) return 1.25;                                                     // slow motion macro
  if (t < T.s4) return lerp(1.0, 2.0, ss(t, T.double, T.double + .7));            // lift: x2 on "double"
  if (t < T.s5) return lerp(2.6, HV, ss(t, T.s4, T.s4 + .6));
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

// ---- the drone's pose
function droneAt(t) {
  const p = { x: HOV.x, y: HOV.y, z: HOV.z, yaw: 0, pitch: 0, roll: 0 };
  // wind and micro-corrections: tiny, always on (it holds still)
  const wn = t < T.s1 ? 1 : .45, st = simT(t);
  p.roll += wn * (.012 * Math.sin(st * 2.3) + .006 * Math.sin(st * 5.1 + 1));
  p.pitch += wn * (.008 * Math.sin(st * 1.7 + 2) + .004 * Math.sin(st * 4.3));
  p.y += wn * .006 * Math.sin(st * 1.3);
  p.x += wn * .004 * Math.sin(st * .9);
  // hover: a small bob that settles on "it hovers"
  if (t > T.s4 && t < T.s5) p.y += .045 * Math.sin((t - T.s4) * 3.1) * (1 - ss(t, T.s4, T.hovers + .2)) * ss(t, T.s4, T.s4 + .3);
  // twist demo: the body turns against the one spinning prop, then the pairs cancel it
  if (t > T.s5 && t < T.s7) p.yaw = .55 * ss(t, T.s5 + .5, T.twists + 1.2) * (1 - ss(t, T.ccw + .2, T.cancel + .5));
  // forward flight: nose dips on "tilts", back motors push, glide ahead
  if (t > T.s7 && t < T.s9) {
    if (t < T.s8) p.pitch += -.2 * ss(t, T.tilts - .15, T.tilts + .45);
    else {
      p.pitch += -.26 * ss(t, T.dips - .2, T.dips + .5);
      const u = Math.max(0, t - T.push2 + .3);
      p.z -= .5 * u * u * .55 + .35 * Math.max(0, t - T.dips);
    }
  }
  // turn: yaw 90 degrees in place
  if (t > T.s9 && t < T.s10) p.yaw = Math.PI / 2 * ss(t, T.slows + .15, T.rotates + 1.1);
  if (t > T.s10 && t < T.s11) p.yaw = -.3;
  if (t > T.s11) p.yaw = Math.PI / 2 - .35;
  // the gust (sim time, so the hit plays in slow motion): pushed toward the bridge, rolled, then pulled back onto the hold point
  if (t > T.s10 && t < T.s12) {
    const u = simT(t) - simT(T.gust);
    if (u > 0) {
      const k = 2.1, push = u * k * Math.exp(1 - u * k);
      p.x -= .17 * push; p.y -= .025 * push;
      p.roll += .2 * push + .07 * Math.sin(u * 11) * Math.exp(-u * 1.8);
      p.pitch += .05 * Math.sin(u * 8 + 1) * Math.exp(-u * 1.6);
    }
  }
  // end: it climbs away
  if (t > T.s13) { const u = t - T.s13; p.y += .55 * u * u; p.z -= .45 * u; p.pitch += -.05 * ss(t, T.s13, T.s13 + 1); }
  return p;
}

// ---- cameras: one function per shot -> {p: position, l: look-at, fov, f: focus distance, ap: aperture, sy: frame shift px}
const SHOTS = [
  [0, T.spec, (t, u, D) => {             // hook, wide: the drone holds beside the truss in the wind, slow dolly in
    const k = smr(u);
    return { p: v3(HOV.x + lerp(1.3, 1.1, k), HOV.y + lerp(.36, .28, k), HOV.z - lerp(2.0, 1.75, k)), l: v3(HOV.x - .25, HOV.y + .08, HOV.z + .3), fov: 40, ap: .005, ty: 1010 };
  }],
  [T.spec, T.s1, (t, u, D) => {          // hook, close: low 3/4 front orbit from the open side, push in
    const a = lerp(.85, .66, u), r = lerp(1.45, 1.2, smr(u));
    return { p: v3(D.x + Math.sin(a) * r, D.y + lerp(.22, .26, u), D.z - Math.cos(a) * r), l: v3(D.x, D.y - .03, D.z), fov: 36, ap: .008, ty: 960 };
  }],
  [T.s1, T.s2, (t, u, D) => {            // macro moves: side along the arm, rear, wing trailing edge, then a rise to top 3/4
    const k = kf(t, [
      [T.s1, { x: -.5, y: .4, z: -.9, lx: 0, ly: 0, lz: 0, fov: 38 }],
      [T.rudder - .1, { x: -.66, y: .38, z: -.62, lx: 0, ly: .01, lz: .02, fov: 38 }],
      [T.rudder + .3, { x: -1.0, y: .26, z: .18, lx: 0, ly: .05, lz: .1, fov: 38 }],
      [T.flaps - .1, { x: -.95, y: .32, z: .38, lx: 0, ly: .04, lz: .1, fov: 38 }],
      [T.flaps + .3, { x: -.55, y: .62, z: .78, lx: 0, ly: 0, lz: .04, fov: 38 }],
      [T.just - .1, { x: -.45, y: .72, z: .7, lx: 0, ly: 0, lz: .02, fov: 38 }],
      [T.props + .5, { x: -.02, y: 1.22, z: .3, lx: 0, ly: 0, lz: 0, fov: 40 }],
      [T.s2, { x: -.02, y: 1.26, z: .3, lx: 0, ly: 0, lz: 0, fov: 40 }],
    ]);
    return { p: v3(D.x + k.x, D.y + k.y, D.z + k.z), l: v3(D.x + k.lx, D.y + k.ly, D.z + k.lz), fov: k.fov, ap: .012, ty: 930 };
  }],
  [T.s2, T.s4, (t, u, D) => {            // lift: side view into one rotor (front-right), pull back as thrust grows
    const m = DRONE.localToWorld(MP[1].clone());
    const k = kf(t, [[T.s2, { d: .44, h: .05, a: .55 }], [T.double, { d: .5, h: .06, a: .5 }], [T.thrust + .4, { d: .72, h: .08, a: .42 }], [T.s4, { d: .74, h: .08, a: .4 }]]);
    return { p: v3(m.x + Math.sin(k.a) * k.d, m.y + k.h, m.z - Math.cos(k.a) * k.d), l: v3(m.x, m.y + .02, m.z), fov: 36, ap: .02, ty: 1060 };
  }],
  [T.s4, T.s5, (t, u, D) => {            // hover: front 3/4 eye level, wide enough for the four arrows and the weight arrow
    const a = lerp(-.5, -.35, u);
    return { p: v3(D.x + Math.sin(a) * 2.2, D.y + .2, D.z - Math.cos(a) * 2.2), l: v3(D.x, D.y - .02, D.z), fov: 34, ap: .004, ty: 900 };
  }],
  [T.s5, T.s7, (t, u, D) => {            // balance: straight top view, slowly rising
    const h = lerp(2.15, 2.35, u);
    return { p: v3(D.x + .0, D.y + h, D.z + .28), l: v3(D.x, D.y, D.z + .02), fov: 34, ap: .003, ty: 990 };
  }],
  [T.s7, T.s8, (t, u, D) => {            // tilt: clean side profile
    return { p: v3(D.x + lerp(1.95, 1.8, u), D.y + .08, D.z + .05), l: v3(D.x, D.y + .02, D.z), fov: 32, ap: .004, ty: 950 };
  }],
  [T.s8, T.s9, (t, u, D) => {            // forward flight: rear 3/4 chase, the world slides by
    const a = lerp(2.25, 2.0, u);
    return { p: v3(D.x + Math.sin(a) * 1.75, D.y + .4, D.z - Math.cos(a) * 1.75), l: v3(D.x, D.y, D.z - .1), fov: 36, ap: .006, ty: 930 };
  }],
  [T.s9, T.s10, (t, u, D) => {           // turn: high 3/4 over the heading ring
    const a = lerp(-.25, .05, u);
    return { p: v3(D.x + Math.sin(a) * 1.3, D.y + 1.85, D.z + Math.cos(a) * 1.3), l: v3(D.x, D.y - .05, D.z), fov: 36, ap: .003, ty: 990 };
  }],
  [T.s10, T.s11, (t, u, D) => {          // the gust: wide from the front, locked on the hold point so the drift reads
    const k = smr(u);
    return { p: v3(HOV.x + lerp(.62, .52, k), HOV.y + .2, HOV.z - lerp(1.75, 1.6, k)), l: v3(HOV.x - .2, HOV.y - .02, HOV.z + .2), fov: 38, ap: .005, ty: 980 };
  }],
  [T.s11, T.s12, (t, u, D) => {          // brain: dive onto the flight controller, orbit the IMU, then pull out along a motor wire
    const k = kf(t, [
      [T.s11, { x: .3, y: .26, z: -.44, lx: 0, ly: .04, lz: 0, fov: 36 }],
      [T.s11 + .9, { x: .07, y: .1, z: -.11, lx: -.002, ly: .043, lz: -.004, fov: 34 }],
      [T.wobble + .3, { x: -.02, y: .085, z: -.1, lx: -.007, ly: .043, lz: -.008, fov: 32 }],
      [T.corrects + .6, { x: -.08, y: .09, z: -.07, lx: -.004, ly: .042, lz: -.004, fov: 34 }],
      [T.thousands + .5, { x: -.3, y: .32, z: -.34, lx: -.06, ly: .02, lz: -.06, fov: 36 }],
      [T.s12, { x: -.62, y: .55, z: -.82, lx: 0, ly: 0, lz: 0, fov: 36 }],
    ]);
    const p = DRONE.localToWorld(v3(k.x, k.y, k.z)), l = DRONE.localToWorld(v3(k.lx, k.ly, k.lz));
    return { p, l, fov: k.fov, ap: .035, ty: 980 };
  }],
  [T.s12, T.s13, (t, u, D) => {          // four motors, one brain: hero, slow orbit
    const a = lerp(-2.45, -2.3, u), r = lerp(1.05, 1.2, u);
    return { p: v3(D.x + Math.sin(a) * r, D.y + .38, D.z - Math.cos(a) * r), l: v3(D.x, D.y - .02, D.z), fov: 34, ap: lerp(.006, .013, slowK(t)), ty: 930 };
  }],
  [T.s13, DUR + 1, (t, u, D) => {        // end: low, wide; it climbs away over the terrain
    const b = v3(0, HOV.y, HOV.z);
    return { p: v3(b.x - .55, b.y - .15, b.z + 2.4), l: v3(b.x, b.y + .35, b.z - 1), fov: 40, ap: .002, ty: 960 };
  }],
];
const SH = { GUST: 9, BRAIN: 10, HERO: 11, END: 12 };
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
  if (si > 0 && si < SH.END) { const k = 1 - ss(t, s0, s0 + .55); c.p.sub(c.l).multiplyScalar(1 + .07 * k).add(c.l); }
  const hx = .6 * Math.sin(t * .73 + 1.1) + .4 * Math.sin(t * 1.37 + .3), hy = .6 * Math.sin(t * .61 + 2.2) + .4 * Math.sin(t * 1.13), hz = Math.sin(t * .53 + .7);
  const amp = (si === SH.BRAIN ? .0012 : .004) * dist;
  c.p.x += hx * amp; c.p.y += hy * amp; c.p.z += hz * amp * .6; c.l.x += hx * amp * .3; c.l.y += hy * amp * .3;
  camera.fov = c.fov; camera.position.copy(c.p); camera.up.set(0, 1, 0); camera.lookAt(c.l);
  camera.setViewOffset(W, H, 0, 960 - (c.ty ?? 960), W, H);
  camera.updateProjectionMatrix(); camera.updateMatrixWorld(true);
  // focus on the look-at point
  cocPass.uniforms.uF.value = c.p.distanceTo(c.l) * (c.ff || 1); cocPass.uniforms.uAp.value = c.ap;
  // lights follow the drone
  key.position.copy(D).add(V.set(-1.6, 3.2, 1.2)); key.target.position.copy(D);
  // the hero gets a slow light sweep across the metal
  const rimA = si === SH.HERO ? lerp(-.55, .75, ss(t, T.s12, T.s13)) : 0;
  rim.position.copy(D).add(V.set(2.2, 1.0, -2.6).applyAxisAngle(V2.set(0, 1, 0), rimA)); rim.target.position.copy(D);
  rim.intensity = si === SH.HERO ? 2.3 : 1.6;
  fill.position.copy(D).add(V.set(2, -.6, 2)); fill.target.position.copy(D);

  // props
  const blurBoost = si === 2 ? .0 : 0;
  for (let i = 0; i < 4; i++) {
    const r = rate(i, t);
    let glowK = 0, ringK = 0, ledK = .25;
    // "just four propellers": each disc rings up in turn
    const pr = ss(t, T.props - .5 + i * .14, T.props - .2 + i * .14) * (1 - ss(t, T.s2 - .4, T.s2));
    setLines(PROPRING[i], pr);
    if (t > T.s8 && t < T.s9 && i >= 2) { glowK = ss(t, T.s8 + .1, T.s8 + .6); ringK = glowK; ledK = 1; }
    if (t > T.s9 && t < T.s10 && i % 2 === 0) { glowK = ss(t, T.speeds - .1, T.speeds + .4) * (1 - ss(t, T.rotates + 1.2, T.rotates + 1.8)); ringK = glowK; ledK = .25 + glowK; }
    if (t > T.motors - .4 && t < T.s13 + .6) { const g = ss(t, T.motors - .3 + i * .08, T.motors + .1 + i * .08) * (1 - ss(t, T.s13, T.s13 + .6)); ringK = Math.max(ringK, g); ledK = Math.max(ledK, .25 + g); glowK = Math.max(glowK, g * .6); }
    lookMotor(i, angleAt(i, t), blurOf(r * speedAt(t)) + blurBoost, glowK, ringK, ledK);
  }

  // wind (hook) and the world
  const gustW = t > T.s10 && t < T.s11 ? ss(t, T.gust - .55, T.gust - .1) * (1 - ss(t, T.gust + 1.4, T.s11)) : 0;
  placeWind(simT(t), (1 - ss(t, T.s1 - .3, T.s1)) * .9 + (t > T.s8 && t < T.s9 ? .7 * ss(t, T.push2, T.push2 + .6) : 0) + 1.5 * gustW, D);

  // v2 story: the bridge, the hold point and the drift line (hook and gust shots), and the drift readout
  BRIDGE.visible = si <= 1 || si === SH.GUST;
  const holdA = si === 0 ? ss(t, .5, 1.2) * .85 : si === 1 ? .55 * (1 - ss(t, T.s1 - .5, T.s1)) : si === SH.GUST ? .9 * ss(t, T.s10, T.s10 + .4) : 0;
  placeHold(HOV, D, holdA, si === SH.GUST ? .95 : 0);
  { const de = document.getElementById("v_drift"); if (de) { const v = Math.round(Math.hypot(D.x - HOV.x, D.z - HOV.z) * 100) + " CM"; if (de.textContent !== v) de.textContent = v; de.classList.toggle("on", t > T.gust + .2); } }

  // ghosts on "no wings / no rudder / no flaps"
  const flick = (a, b) => { const on = ss(t, a, a + .22) * (1 - ss(t, b - .2, b)); return on * (.75 + .25 * Math.sin(t * 60)); };
  setLines(GH_WING, flick(T.wings, T.rudder + .05) + flick(T.flaps - .1, T.just - .05) * .35);
  setLines(GH_RUDDER, flick(T.rudder, T.flaps));
  setLines(GH_TAIL, flick(T.rudder, T.flaps) * .5);
  setLines(GH_FLAP, flick(T.flaps, T.just - .05));

  // lift: airflow through the front-right rotor, the thrust arrow grows x4 on "four times the thrust"
  const liftOn = t > T.s2 - .1 && t < T.s4 + .1;
  for (let i = 0; i < 4; i++) {
    let amt = 0, sp = 1;
    if (liftOn && i === 1) { amt = ss(t, T.s2 + .1, T.pushes + .2); sp = lerp(.55, 1.15, ss(t, T.double, T.double + .7)); }
    if (t > T.s4 && t < T.s5) { amt = .55 * ss(t, T.s4 + .2, T.s4 + .8); sp = 1; }
    if (t > T.s8 && t < T.s9 && i >= 2) { amt = .5 * ss(t, T.s8 + .2, T.s8 + .8); sp = 1.2; }
    placeFlow(i, simT(t), amt, sp, i === 1 && liftOn ? .5 : .36);
  }
  const big = ss(t, T.pushes - .1, T.pushes + .5), x4 = ss(t, T.thrust - .55, T.thrust + .35);
  setArrow(BIG, lerp(.035, .11, x4) * big, liftOn ? big : 0, lerp(.8, 1.1, x4));

  // hover: four thrust arrows up, the weight arrow down
  const hov = t > T.s4 && t < T.s5 ? ss(t, T.s4 + .1, T.s4 + .5) * (1 - ss(t, T.s5 - .3, T.s5)) : 0;
  const bal = ss(t, T.weight - .2, T.hovers + .1);
  for (let i = 0; i < 4; i++) {
    let len = lerp(.075, .095, bal) * hov, a = hov;
    if (t > T.s7 && t < T.s9) { const f = t < T.s8 ? ss(t, T.tilts, T.tilts + .4) : 1; const fo = t < T.s9 ? 1 - ss(t, T.s9 - .3, T.s9) : 0; a = f * fo * .95; len = (i >= 2 && t > T.s8 ? .19 : .13) * a; }
    setArrow(THR[i], len, a);
  }
  WGT.position.copy(DRONE.localToWorld(CG.clone())).add(V.set(0, -.06, 0));
  setArrow(WGT, .19 * hov, hov * ss(t, T.weight - .35, T.weight + .15), 1.2);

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

  // turn: the heading ring under the drone
  const tn = t > T.s9 - .1 && t < T.s10 ? ss(t, T.s9, T.s9 + .5) * (1 - ss(t, T.s10 - .3, T.s10)) : 0;
  HEADING.position.copy(D).add(V.set(0, -.15, 0)); HEADING.userData.needle.rotation.y = P.yaw;
  setLines(HEADING, tn * .9);

  // brain: chip frames, the gyro gizmo, pulses to the motors
  const br = t > T.s11 - .05 && t < T.s13 + .4;
  IMU_FR.userData.m.opacity = br ? ss(t, T.gyro - .3, T.gyro + .2) * (1 - ss(t, T.s13 - .2, T.s13 + .3)) : 0;
  MCU_FR.userData.m.opacity = br ? ss(t, T.ctrl - .2, T.ctrl + .3) * (1 - ss(t, T.gyro, T.gyro + .5)) * .9 : 0;
  setLines(GYRO, br ? ss(t, T.gyro, T.gyro + .4) * (1 - ss(t, T.corrects + .6, T.corrects + 1.2)) : 0);
  GYRO.rotation.set(-P.pitch * 2, 0, -P.roll * 2);
  placeBeads(t, br ? ss(t, T.corrects - .3, T.corrects + .3) * (1 - ss(t, T.s13, T.s13 + .5)) : 0, lerp(.8, 1.7, ss(t, T.corrects, T.thousands + .4)));
  glowL.position.copy(DRONE.localToWorld(v3(0, FC_Y + .02, 0))); glowL.intensity = br ? .02 * ss(t, T.ctrl - .2, T.ctrl + .3) * (1 - ss(t, T.s12, T.s13)) : 0;

  // world fades for the end card
  TERR.children[0].material.opacity = .26 * (t > T.s13 ? 1 + .3 * ss(t, T.s13, T.s13 + 1) : 1);
  renderer.toneMappingExposure = si === SH.BRAIN ? .7 : 1;
  grade.uniforms.uTime.value = t;
  grade.uniforms.uVig.value = .32 + .14 * slowK(t);                        // slow motion reads tighter
  placeMotes(simT(t), 1 - ss(t, T.s13, T.s13 + 1));
  grade.uniforms.uTop.value = .55;
  grade.uniforms.uDark.value = .35 * ss(t, T.s13 + .4, T.s13 + 1.4);
  grade.uniforms.uFlash.value = 0;

  // pinned labels
  const lbl = (id, p, a, dx, dy) => pin(id, p, a, dx, dy);
  for (let i = 0; i < 4; i++) {
    const a = tw ? (i === 0 ? ss(t, T.s5 + .6, T.s5 + 1) : i === 2 ? ss(t, T.cw, T.cw + .4) : ss(t, T.ccw, T.ccw + .4)) * (1 - ss(t, T.s7 - .35, T.s7)) : 0;
    lbl("rot" + i, DRONE.localToWorld(along(i, R_ARM + .07, .04)), a);
  }
  lbl("mg", WGT.position.clone().add(V.set(0, -.12, 0)), hov * ss(t, T.weight - .2, T.weight + .3), 170, 0);
  lbl("thr", DRONE.localToWorld(MP[1].clone().add(V.set(0, .2, 0))), 0);
  lbl("imu", DRONE.localToWorld(FC.userData.imu.clone().add(V.set(0, .004, 0))), br ? ss(t, T.gyro, T.gyro + .3) * (1 - ss(t, T.thousands + .2, T.thousands + .6)) : 0, -150, -40);
  lbl("mcu", DRONE.localToWorld(FC.userData.mcu.clone().add(V.set(0, .004, 0))), br ? ss(t, T.ctrl, T.ctrl + .3) * (1 - ss(t, T.gyro - .1, T.gyro + .3)) : 0, 120, -70);
}
