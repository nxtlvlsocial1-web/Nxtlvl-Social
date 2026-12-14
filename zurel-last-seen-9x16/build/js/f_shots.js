
// ---------------------------------------------------------------- the aircraft's progress along its path, u(t)
// The hook shows the end of the story (hidden in the cloud), the rewind runs it backwards, then it plays forward.
// Slow motion where the voice holds on a moment: the first sighting ("that instant") and the exit from the cloud.
let U_EDGE = .3, U_IN = .32, U_OUT = .62;
{
  let prev = 0;
  for (let u = .1; u <= .5; u += .0005) { const o = occ(pathAt(u)); if (o > .2 && prev <= .2) { U_EDGE = u; } if (o >= .95) { U_IN = u; break; } prev = o; }
  let hid = false;
  for (let u = U_IN; u <= .95; u += .0005) { const o = occ(pathAt(u)); if (o >= .95) hid = true; if (hid && o <= .12) { U_OUT = u; break; } }
}
const U_HOOK = lerp(U_IN, U_OUT, .74);
const T_RW1 = T.rew + 1.3;                         // the rewind is done
const S_PRE = [T.s0, ...[0, 1, 2, 3, 4].map((i) => lerp(T.s1, T.s5, i / 4)), T.s5 + (T.s5 - T.s1) / 4 + .05, T.s7];
const S_POST = [T.newS, T.ret, T.old, T.pointed + .3];
const UF = mono([
  [T_RW1, -.03], [T.s0, .055], [T.s0 + .6, .063], [T.more, .098], [T.s1, .104],
  [T.s7, U_EDGE - .004], [T.cloud + .15, U_IN],
  [T.there - .55, U_OUT - .016], [T.there + 1.1, U_OUT + .008], [T.newS, U_OUT + .035],
  [T.pointed + .4, U_OUT + .13], [DUR, Math.min(1, U_OUT + .27)],
]);
function uAt(t) {
  if (t < T.rew) return U_HOOK + .003 * t;
  if (t < T_RW1) return lerp(U_HOOK + .003 * T.rew, -.03, smr(ramp(t, T.rew, T_RW1)));
  return UF(t);
}
const SG = [...S_PRE.map((t) => ({ t, u: uAt(t), pre: true })), ...S_POST.map((t) => ({ t, u: uAt(t), pre: false }))];
for (const s of SG) s.p = pathAt(s.u);
const LAST = SG[S_PRE.length - 1];                 // the last sighting before the cloud
const NPRE = S_PRE.length;

// ---------------------------------------------------------------- shots
// pov: the observer's fixed sensor view (the display beats). Everything else is a cinematic outside shot:
// pull   close on the aircraft hidden in the cloud, pulling out to the wide x-ray view ("It isn't")
// rwc    rewind: a camera locked beside the aircraft as it flies backwards out of the cloud
// obs    "Watch from one spot": an arc around the sensor head that pushes into its lens (and into the pov)
// inst   slow motion: the first sighting's marker hangs where it was taken while the aircraft flies on
// trk    a tracking shot alongside the aircraft, sightings dropping behind it into a track
// cin    chase from behind as it flies into the cloud and is swallowed by it
// w3     wide side view: the line of sight broken by the cloud
// mist   inside the cloud: the aircraft still flying through the mist
// brk    slow motion from below the cloud base: it breaks out
// head   over the sensor head's shoulder, tracking the aircraft on the closing line
// w4     the final wide pull-back: what the sensor saw, and the part it never saw
const SH = [
  { a: 0, b: T.isnt - .05, k: "pov" },
  { a: T.isnt - .05, b: T.rew, k: "pull" },
  { a: T.rew, b: T.watch - .05, k: "rwc" },
  { a: T.watch - .05, b: T.pov, k: "obs" },
  { a: T.pov, b: T.inst0 - .15, k: "pov" },
  { a: T.inst0 - .15, b: T.notgo - .15, k: "inst" },
  { a: T.notgo - .15, b: T.more, k: "pov" },
  { a: T.more, b: T.moving - .15, k: "trk" },
  { a: T.moving - .15, b: T.s7 - 1.3, k: "pov" },
  { a: T.s7 - 1.3, b: T.stop - .1, k: "cin" },
  { a: T.stop - .1, b: T.wst, k: "pov" },
  { a: T.wst, b: T.doesnt - .2, k: "w3" },
  { a: T.doesnt - .2, b: T.every, k: "mist" },
  { a: T.every, b: T.there - .45, k: "pov" },
  { a: T.there - .45, b: T.newS - .1, k: "brk" },
  { a: T.newS - .1, b: T.land - .2, k: "pov" },
  { a: T.land - .2, b: T.land + 2.1, k: "head" },
  { a: T.land + 2.1, b: DUR + 1, k: "w4" },
];
const shotAt = (t) => SH.find((s) => t >= s.a && t < s.b) || SH[SH.length - 1];
const Y = v3(0, 1, 0);
const POVDIR = v3(0, Math.sin(POV.pitch), -Math.cos(POV.pitch));
function lookAt(cam, p, l, fov, vy = 0) {
  cam.position.copy(p); cam.fov = fov; cam.up.set(0, 1, 0); cam.lookAt(l);
  if (vy) cam.setViewOffset(W, H, 0, vy, W, H); else cam.clearViewOffset();      // vy > 0 lifts the subject above the captions
  cam.updateProjectionMatrix(); cam.updateMatrixWorld();
}
// a frame riding on the flight path at u: f along the flight (smoothed), e toward the observer (level), up
function basis(u) {
  const p = pathAt(u, new THREE.Vector3());
  const f = new THREE.Vector3();
  for (const d of [-.014, 0, .014]) f.add(tanAt(u + d, V2));
  f.normalize();
  const e = EYE.clone().sub(p).setY(0).normalize();
  return { p, f, e };
}
const at = (B, a, b, c) => B.p.clone().addScaledVector(B.f, a).addScaledVector(B.e, b).addScaledVector(Y, c);
const pullE = (t, s) => ss(t, s.a + .12, s.b - .1);
function placeCamera(t, s, u) {
  const x = ramp(t, s.a, s.b);
  if (s.k === "pov") {
    camera.clearViewOffset();
    camera.position.copy(EYE); camera.rotation.order = "YXZ"; camera.rotation.set(POV.pitch, POV.yaw, 0);
    camera.fov = POV.fov * (1 - .06 * smr(x)) + .2 * Math.sin(t * .35); camera.updateProjectionMatrix(); camera.updateMatrixWorld();
    return;
  }
  const B = basis(u);
  if (s.k === "pull") {
    const e = pullE(t, s);
    const c0 = at(B, 1.9, 2.5, .2), c1 = v3(lerp(17, 15.2, x), lerp(12.5, 13.3, x), lerp(-17, -20, x));
    lookAt(camera, c0.lerp(c1, e), B.p.clone().lerp(v3(-2.2, 14.6, -49), e), lerp(36, 46, e), lerp(230, 0, e));
  } else if (s.k === "rwc") {
    lookAt(camera, at(B, -.6, 3.6, .3), B.p, 40, 20);
  } else if (s.k === "obs") {
    const e = smr(x);
    lookAt(camera, v3(lerp(.5, .3, e), lerp(.44, .4, e), lerp(.98, .62, e)), v3(lerp(-.25, -.18, e), .24, -.6), lerp(44, 40, e));
  } else if (s.k === "inst") {
    const G0 = basis(SG[0].u), mid = SG[0].p.clone().lerp(pathAt(u), .5);
    lookAt(camera, at(G0, lerp(.2, .9, x), 6.2, lerp(-.9, -.6, x)), mid, 36, 170);
  } else if (s.k === "trk") {
    lookAt(camera, at(B, -1.6, 5.6, .25), at(B, -.6, 0, 0), 42, 150);
  } else if (s.k === "cin") {
    const k = ss(x, 0, 1);
    lookAt(camera, at(B, -lerp(3.6, 2.5, k), lerp(.9, .3, k), lerp(.8, .5, k)), at(B, 2, 0, .1), 46, 150);
  } else if (s.k === "w3") {
    const e = smr(x);
    lookAt(camera, v3(lerp(.92, 1.12, e), lerp(.4, .43, e), lerp(4.3, 4.75, e)), v3(-3.58, 4.23, -45), 56);
  } else if (s.k === "mist") {
    lookAt(camera, at(B, lerp(2.3, 1.7, x), 1.25, .3), B.p, 40, 140);
  } else if (s.k === "brk") {
    const PO = basis(U_OUT + .012);
    const l = pathAt(U_OUT - .02).lerp(AC.position.clone().copy(pathAt(u)), ss(t, T.there - .4, T.there + 1.4));
    lookAt(camera, at(PO, lerp(3.6, 3.3, x), 1.6, -1.9), l, 44, 80);
  } else if (s.k === "head") {
    const d = pathAt(u).sub(EYE).normalize(), sd = new THREE.Vector3().crossVectors(d, Y).normalize();
    const p = EYE.clone().addScaledVector(d, -lerp(.95, .8, x)).addScaledVector(sd, lerp(.17, .14, x)).addScaledVector(Y, .07);
    lookAt(camera, p, pathAt(u), lerp(40, 37, x), 200);
  } else if (s.k === "w4") {
    const e = smr(ramp(t, s.a, T.zurel + 1.5));
    lookAt(camera, v3(lerp(-.08, .3, e), lerp(.48, .7, e), lerp(4.5, 10, e)), v3(-.3, lerp(2.6, 2.2, e), -45), 56);
  }
}

// ---------------------------------------------------------------- 3D tracking marks for the outside shots: a glow where each sighting
// was taken, and a sight-line ray from the sensor's lens to the aircraft at each sighting
const MK = SG.map((g) => { const m = glowSprite(BLUE, .2, scene); m.position.copy(g.p); m.renderOrder = 6; m.material.opacity = 0; return m; });
const RAYM = new THREE.MeshBasicMaterial({ color: 0x9FD0FF, transparent: true, opacity: 0, blending: THREE.AdditiveBlending, depthWrite: false, toneMapped: false, fog: false });
const RAY = new THREE.Mesh(new THREE.CylinderGeometry(1, .12, 1, 10, 1, true), RAYM); scene.add(RAY); RAY.renderOrder = 7;
function setRay(a, b, op, rad) {
  const d = V.copy(b).sub(a), L = d.length();
  RAY.position.copy(a).addScaledVector(d, .5);
  RAY.quaternion.setFromUnitVectors(Y, d.normalize());
  RAY.scale.set(rad, L, rad);
  RAYM.opacity = op; RAY.visible = op > .002;
}

// ---------------------------------------------------------------- the sensor display: SVG drawn over the picture, projected from 3D
const SVG = document.getElementById("trk");
const P2 = (p) => { V2.copy(p).project(camera); return V2.z > 1 || V2.z < -1 ? null : [(V2.x + 1) * W / 2, (1 - V2.y) * H / 2]; };
const pxPerUnit = (p) => { const a = P2(p); const b = P2(V.copy(p).addScaledVector(new THREE.Vector3().setFromMatrixColumn(camera.matrixWorld, 0), 1)); return a && b ? Math.hypot(b[0] - a[0], b[1] - a[1]) : 0; };
const mixc = (a, b, k) => { const pa = [parseInt(a.slice(1, 3), 16), parseInt(a.slice(3, 5), 16), parseInt(a.slice(5, 7), 16)], pb = [parseInt(b.slice(1, 3), 16), parseInt(b.slice(3, 5), 16), parseInt(b.slice(5, 7), 16)]; return "rgb(" + pa.map((v, i) => Math.round(lerp(v, pb[i], k))).join(",") + ")"; };
const LB = {};
for (const e of document.querySelectorAll("[data-lab]")) LB[e.dataset.lab] = e;
function lab(id, pt, a, dx = 0, dy = 0, ax = -50, ay = -50) {
  const e = LB[id]; if (!e) return;
  a = pt && pt[0] > -40 && pt[0] < W + 40 && pt[1] > -40 && pt[1] < H + 40 ? clamp(a) : 0;
  const op = a.toFixed(3); if (e.style.opacity !== op) e.style.opacity = op;
  if (a > 0) {
    // keep the whole label on screen (60 px side margins)
    const w = e._w || (e._w = e.offsetWidth), h = e._h || (e._h = e.offsetHeight);
    const x = clamp(pt[0] + dx + ax / 100 * w, 60, W - 60 - w), y = clamp(pt[1] + dy + ay / 100 * h, 300, 1500);
    e.style.transform = `translate(${x.toFixed(1)}px, ${y.toFixed(1)}px)`;
  }
}
const setTxt = (id, v, cls) => { const e = document.getElementById(id); if (!e) return; if (e.textContent !== v) e.textContent = v; if (cls !== undefined && e.className !== cls) e.className = cls; };
const f1 = (x) => Math.max(0, x).toFixed(1);

function drawDisplay(t, s, u, acVis) {
  const pov = s.k === "pov", out = [];
  const B = "#73B7FF", G = "#8A9096";
  const endA = 1 - ss(t, T.zurel - .1, T.zurel + .5);
  // which sightings are on the screen
  const rewinding = t < T_RW1;
  const vis = SG.filter((g) => rewinding ? (g.pre && g.u <= u + 1e-4) : t >= g.t);
  const pre = vis.filter((g) => g.pre), post = vis.filter((g) => !g.pre);
  const gk = rewinding ? 1 : ss(t, T.grey, T.grey + .9);             // live blue -> grey
  const pc = mixc(B, G, gk);
  const pts = (arr) => arr.map((g) => P2(g.p)).filter(Boolean);
  const pp = pts(pre), qp = pts(post);
  const pl = (ps, c, w, dash = "", a = 1) => ps.length > 1 && out.push(`<polyline points="${ps.map((p) => p[0].toFixed(1) + "," + p[1].toFixed(1)).join(" ")}" fill="none" stroke="${c}" stroke-width="${w}" stroke-linecap="round" stroke-linejoin="round" ${dash ? `stroke-dasharray="${dash}"` : ""} opacity="${(a * endA).toFixed(3)}"/>`);
  const circ = (p, r, fill, stroke, sw, a = 1, dash = "") => p && out.push(`<circle cx="${p[0].toFixed(1)}" cy="${p[1].toFixed(1)}" r="${Math.max(0, r).toFixed(1)}" fill="${fill}" stroke="${stroke}" stroke-width="${sw}" ${dash ? `stroke-dasharray="${dash}"` : ""} opacity="${(a * endA).toFixed(3)}"/>`);
  const line = (a, b, c, w, dash = "", al = 1) => a && b && out.push(`<line x1="${a[0].toFixed(1)}" y1="${a[1].toFixed(1)}" x2="${b[0].toFixed(1)}" y2="${b[1].toFixed(1)}" stroke="${c}" stroke-width="${w}" stroke-linecap="round" ${dash ? `stroke-dasharray="${dash}"` : ""} opacity="${(al * endA).toFixed(3)}"/>`);
  // the not-seen part of the flight (the final outside view only)
  if (s.k === "w4") {
    const a = ss(t, s.a + .4, s.a + 1.2);
    const ps = []; for (let k = 0; k <= 60; k++) { const q = P2(pathAt(lerp(LAST.u, SG[NPRE].u, k / 60))); if (q) ps.push(q); }
    pl(ps, "#F5F7FA", 3, "4 12", .75 * a);
    lab("notseen", P2(pathAt(lerp(LAST.u, SG[NPRE].u, .42))), a * endA, 0, -38);
  } else lab("notseen", null, 0);
  // the old track: the grey trail, its direction arrow, the last-seen head
  pl(pp, pc, 5);
  pre.forEach((g, i) => { const p = P2(g.p); circ(p, i === pre.length - 1 ? 11 : 8, pc, "#0A0E14", 3); });
  const head = pre.length ? P2(pre[pre.length - 1].p) : null;
  // direction arrow off the head of the pre-cloud track
  let dirA = 0, oldA = 0;
  if (pre.length >= 3 && head) {
    const g1 = pre[pre.length - 1].p, g0 = pre[pre.length - 3].p;
    dirA = rewinding ? (t < T.rew ? 1 : 1 - ramp(t, T.rew, T.rew + .3)) : ss(t, T.moving - .1, T.moving + .4);
    oldA = rewinding ? 0 : ss(t, T.old - .1, T.old + .4);
    const L = (rewinding ? 4.5 : lerp(2.2, 4.5, ss(t, T.grey, T.grey + .9))) + 3.5 * oldA;
    const d = V.copy(g1).sub(g0).normalize();
    const tip = P2(V2.copy(g1).addScaledVector(d, L)), sp = P2(g1.clone().addScaledVector(d, .6));
    if (tip && sp) {
      line(sp, tip, oldA > 0 ? mixc(G, "#F5F7FA", oldA * .6) : pc, 4, "10 10", dirA);
      const ang = Math.atan2(tip[1] - sp[1], tip[0] - sp[0]);
      const ah = (k) => [tip[0] - 20 * Math.cos(ang + k), tip[1] - 20 * Math.sin(ang + k)];
      out.push(`<polyline points="${ah(.5).join(",")} ${tip.join(",")} ${ah(-.5).join(",")}" fill="none" stroke="${oldA > 0 ? mixc(G, "#F5F7FA", oldA * .6) : pc}" stroke-width="4" stroke-linecap="round" opacity="${(dirA * endA).toFixed(3)}"/>`);
      lab("dir", tip, dirA * (1 - ss(t, T.cloud - .2, T.cloud + .2)) * (rewinding ? 0 : 1) * endA, 0, -40);
      lab("old", tip, oldA * endA * (s.k === "pov" ? 1 : 0), 0, -40);
    }
  } else { lab("dir", null, 0); lab("old", null, 0); }
  // live head: a pulsing ring while sightings are coming in
  if (head && gk < 1 && !rewinding) circ(head, 20 + 6 * Math.sin(t * 6), "none", B, 2.5, (1 - gk) * .9);
  // the first sighting: "was here", then the fan of headings it cannot tell apart
  const p0 = pre.length ? P2(pre[0].p) : null;
  const wasA = bump(t, T.inst0 - .1, T.more + .3, .35) * (rewinding ? 0 : 1);
  lab("was", p0, wasA * (pov || s.k === "inst" ? 1 : 0), -34, 0, -100, -50);
  const fanA = bump(t, T.notgo - .1, T.more + .6, .4) * (pov ? 1 : 0);
  if (p0 && fanA > 0) {
    for (let k = 0; k < 11; k++) {
      const a = k / 11 * Math.PI * 2 + .3, r0 = 22, r1 = 22 + 120 * ss(t, T.notgo - .1 + k * .025, T.notgo + .5 + k * .025);
      line([p0[0] + r0 * Math.cos(a), p0[1] + r0 * Math.sin(a)], [p0[0] + r1 * Math.cos(a), p0[1] + r1 * Math.sin(a)], "#F5F7FA", 2.5, "6 8", fanA * .8);
    }
    lab("unk", p0, fanA, 0, -170);
  } else lab("unk", null, 0);
  // last seen tag on the grey head (the hook, then from "last seen" on)
  const lastA = rewinding ? (t < T.rew ? 1 : 1 - ramp(t, T.rew, T.rew + .25)) : ss(t, T.last - .1, T.last + .3) * (1 - ss(t, T.zurel - .3, T.zurel + .2));
  if (head && lastA > 0) circ(head, 18, "none", G, 2.5, lastA);
  lab("last", head, lastA * endA, 0, 48);
  // "here": brackets snap on the last-seen dot in the hook
  if (head && t < T.isnt) {
    const a = ss(t, T.here - .25, T.here + .05), r = lerp(70, 34, ss(t, T.here - .25, T.here + .1));
    for (const [sx, sy] of [[-1, -1], [1, -1], [-1, 1], [1, 1]]) {
      const c = [head[0] + sx * r, head[1] + sy * r];
      out.push(`<polyline points="${c[0]},${c[1] - sy * 16} ${c[0]},${c[1]} ${c[0] - sx * 16},${c[1]}" fill="none" stroke="#F5F7FA" stroke-width="4" opacity="${a.toFixed(3)}"/>`);
    }
  }
  // no sighting: a scan goes out at "the sightings stop" and finds nothing
  if (head && !rewinding) {
    const x = ramp(t, T.stop - .05, T.stop + .7);
    if (x > 0 && x < 1) circ(head, 16 + 90 * Math.sqrt(x), "none", "#F5F7FA", 3, (1 - x) * .9, "6 7");
    lab("nos", head, bump(t, T.stop, T.stop + 1.3, .2) * (pov ? 1 : 0), 0, -52);
  } else lab("nos", null, 0);
  // the uncertainty ring grows while there are no sightings
  const ringA = rewinding || !pov ? 0 : ss(t, T.every + .1, T.every + .5) * (1 - ss(t, T.newS - .1, T.newS + .5));
  if (ringA > 0 && head) {
    const R = lerp(.9, 5.5, ss(t, T.every + .15, T.there + .6)) * pxPerUnit(LAST.p);
    out.push(`<circle cx="${head[0].toFixed(1)}" cy="${head[1].toFixed(1)}" r="${R.toFixed(1)}" fill="rgba(245,247,250,.05)" stroke="#F5F7FA" stroke-width="3" stroke-dasharray="14 12" opacity="${(ringA * .85).toFixed(3)}"/>`);
    lab("ring", [head[0], Math.max(head[1] - R - 26, 480)], ringA, 0, 0);
  } else lab("ring", null, 0);
  // the new live track
  pl(qp, B, 5);
  post.forEach((g, i) => { const p = P2(g.p); circ(p, i === post.length - 1 ? 11 : 8, B, "#0A0E14", 3); });
  const qh = qp.length ? qp[qp.length - 1] : null;
  if (qh) circ(qh, 20 + 6 * Math.sin(t * 6), "none", B, 2.5, .9);
  lab("live", qh, ss(t, T.newS, T.newS + .25) * endA, 0, 48);
  // sighting pulses: a ring off the aircraft and brackets that snap on
  if (!rewinding) for (const g of SG) {
    const x = ramp(t, g.t - .05, g.t + .5);
    if (x <= 0 || x >= 1) continue;
    const p = P2(g.p); if (!p) continue;
    circ(p, 12 + 70 * Math.sqrt(x), "none", B, 3, (1 - x));
    const r = lerp(56, 30, ss(x, 0, .35)), a = x < .7 ? 1 : (1 - x) / .3;
    for (const [sx, sy] of [[-1, -1], [1, -1], [-1, 1], [1, 1]]) {
      const c = [p[0] + sx * r, p[1] + sy * r];
      out.push(`<polyline points="${c[0]},${c[1] - sy * 14} ${c[0]},${c[1]} ${c[0] - sx * 14},${c[1]}" fill="none" stroke="${B}" stroke-width="3.5" opacity="${a.toFixed(3)}"/>`);
    }
  }
  // outside views: the observer, the line of sight, the hidden aircraft
  const obsP = P2(v3(0, .32, 0));
  const acP = P2(AC.position);
  if (!pov) {
    const pw = s.k === "pull" ? ss(t, s.a + .75, s.a + 1.05) : 0;        // the pull-out has reached its wide view
    const ob = s.k === "obs" ? ss(t, s.a + .2, s.a + .5) : s.k === "w3" ? ss(t, s.a + .3, s.a + .6) : s.k === "w4" ? ss(t, s.a + .8, s.a + 1.3) * endA : 0;
    lab("obs", obsP, ob, s.k === "obs" ? 0 : 46, s.k === "obs" ? -170 : -40, s.k === "obs" ? -50 : 0, -50);
    // line of sight from the eye to the aircraft, broken where the cloud starts
    const losA = s.k === "w3" ? ss(t, s.a + .3, s.a + .7) : s.k === "w4" ? ss(t, s.a + 1, s.a + 1.6) * endA : 0;
    if (losA > 0) {
      const f = occEntry(AC.position);
      const e0 = P2(EYE), mid = P2(V.copy(AC.position).sub(EYE).multiplyScalar(Math.min(f, 1)).add(EYE));
      if (f < 1) {
        line(e0, mid, "#F5F7FA", 3, "", losA * .85);
        line(mid, acP, "#F5F7FA", 2, "3 10", losA * .45);
        if (mid) { out.push(`<path d="M${mid[0] - 13},${mid[1] - 13} L${mid[0] + 13},${mid[1] + 13} M${mid[0] + 13},${mid[1] - 13} L${mid[0] - 13},${mid[1] + 13}" stroke="#F5F7FA" stroke-width="4" opacity="${losA.toFixed(3)}"/>`); }
        lab("los", mid, losA * (s.k === "w3" ? 1 : 0), -28, 30, -100, 0);
      } else { line(e0, acP, B, 3, "", losA); lab("los", null, 0); }
    } else lab("los", null, 0);
    // x-ray marker on the hidden aircraft
    const xa = (s.k === "pull" ? pw : s.k === "w3" ? ss(t, s.a + .4, s.a + .8) : 0) * clamp((occ(AC.position) - .25) / .3);
    if (acP && xa > 0) { circ(acP, 30, "rgba(115,183,255,.12)", B, 3, xa, "7 6"); }
    lab("act", acP, pw, 0, -64);
    lab("still", acP, s.k === "mist" ? ss(t, T.doesnt - .15, T.doesnt + .15) : 0, 0, -110);
    lab("now", acP, s.k === "inst" ? ss(t, s.a + .7, s.a + 1.1) * (1 - ss(t, s.b - .3, s.b)) : 0, 0, -90);
    // the hook's gap: from the screen's dot to where the aircraft really is
    if (s.k === "pull" && head) line(head, acP, "#F5F7FA", 3, "8 10", pw);
  } else { lab("obs", null, 0); lab("los", null, 0); lab("act", null, 0); lab("still", null, 0); lab("now", null, 0); }
  SVG.innerHTML = out.join("");
  // HUD readouts
  let st, cls = "", n = vis.length, ago;
  const lastT = (() => { let x = null; for (const g of SG) if (t >= g.t && !rewinding) x = g.t; return x; })();
  if (t < T.rew) { st = "LAST SEEN"; cls = "grey"; n = NPRE; ago = 8.2 + t; }
  else if (rewinding || t < T.s0) { st = "SEARCHING"; n = rewinding ? pre.length : 0; ago = null; }
  else if (t < T.stop) { st = "LIVE"; cls = "on"; ago = t - lastT; }
  else if (t < T.newS) { st = t < T.last ? "NO UPDATE" : "LAST SEEN"; cls = "grey"; ago = t - LAST.t; }
  else { st = "LIVE"; cls = "on"; ago = t - lastT; }
  setTxt("v_st", st, cls);
  setTxt("v_n", String(n).padStart(2, "0"));
  setTxt("v_ago", ago === null ? "--" : f1(ago) + " S", cls === "grey" ? "grey" : "");
}

// ---------------------------------------------------------------- one frame at time t
const UI = { frame: document.getElementById("frame"), rew: document.getElementById("rew") };
// how strongly the cloud between the camera and the aircraft hides it, per outside shot (low = still seen in the mist)
const OCCK = { pull: .3, rwc: .45, obs: 1, inst: 1, trk: 1, cin: .8, mist: .22, brk: 2.6, head: 1 };
function frame(t) {
  const s = shotAt(t);
  const u = uAt(t);
  placeCamera(t, s, u);
  const pov = s.k === "pov";
  OBS.visible = !pov && camera.position.distanceTo(EYE) > .16;   // the observer view is shot from inside the sensor head
  SKY.position.copy(camera.position);
  SKY.material.uniforms.uTime.value = t;
  GRASS.value = t;
  // the cloud thins to an x-ray in the wide outside views
  const pe = s.k === "pull" ? pullE(t, s) : 0;
  const ck = s.k === "pull" ? lerp(1, .42, pe) : s.k === "w3" ? .5 : s.k === "w4" ? lerp(.55, .7, ss(t, T.land, T.land + 3)) : 1;
  placeCloud(t, ck);
  // the aircraft: hidden by the cloud as the observer (or the camera) sees it; a ghost shows it in the wide x-ray views
  const p = pathAt(u, new THREE.Vector3());
  const hidE = clamp((occ(p) - .25) / .4);
  let vis, lo;
  if (pov || s.k === "w3" || s.k === "w4") vis = 1 - clamp((occ(p) - .45) / .4);
  else {
    const oc = occ(p, camera.position) * (s.k === "pull" ? lerp(.3, 1, pe) : OCCK[s.k]);
    vis = 1 - clamp((oc - .45) / .4); lo = clamp(1 - oc * 1.25);
  }
  const ghostA = s.k === "w3" ? hidE : s.k === "w4" ? hidE * (1 - ss(t, T.zurel - .2, T.zurel + .4)) : s.k === "pull" ? hidE * ss(pe, .45, .85) : 0;
  placeAircraft(t, u, vis, ghostA, lo);
  // the sensor head points at its latest sighting (or straight ahead before the first); live on the aircraft at the end
  const tgt = s.k === "head" ? AC.position : (() => { let q = null; for (const g of SG) if (t >= g.t && t >= T_RW1) q = g.p; return q; })() || (t < T.rew ? LAST.p : scr(540, 760, 40));
  V.copy(tgt).sub(EYE);
  PAN.rotation.y = Math.atan2(-V.x, -V.z);
  TILT.rotation.x = Math.atan2(V.y, Math.hypot(V.x, V.z));
  OBS_LED.material.opacity = .5 + .5 * (Math.sin(t * 5) > 0 ? 1 : 0);
  for (const [sp, ph, a] of TOWN) sp.material.opacity = a * (.75 + .25 * Math.sin(t * 3 + ph));
  // 3D tracking marks (outside shots only; the pov has its own display)
  const rew = t < T_RW1, gk = ss(t, T.grey, T.grey + .9), endA = 1 - ss(t, T.zurel - .1, T.zurel + .5);
  const grey = new THREE.Color(0x8A9096), blue = new THREE.Color(BLUE);
  SG.forEach((g, i) => {
    const on = !pov && !rew && t >= g.t && s.k !== "obs";
    const m = MK[i];
    m.material.opacity = on ? (g.pre ? lerp(1, .5, gk) : 1) * endA : 0;
    m.material.color.copy(g.pre ? blue.clone().lerp(grey, gk) : blue);
    const k = 1 + 2.2 * Math.exp(-Math.max(0, t - g.t) * 5);
    m.scale.set(.2 * k, .2 * k, 1);
  });
  let rayA = 0, rayB = null, rad = .012;
  if (!pov && !rew && s.k !== "obs") for (const g of SG) { const x = ramp(t, g.t - .05, g.t + .5); if (x > 0 && x < 1) { rayA = Math.pow(1 - x, 1.5) * .9; rayB = g.p; } }
  if (s.k === "head") { rayA = (.5 + .08 * Math.sin(t * 9)) * ss(t, s.a + .15, s.a + .5); rayB = AC.position; rad = .008; }
  if (rayB) setRay(EYE, rayB, rayA, rad); else setRay(EYE, AC.position, 0, rad);
  // grade
  grade.uniforms.uTime.value = t;
  grade.uniforms.uRew.value = bump(t, T.rew - .05, T_RW1 + .05, .15);
  grade.uniforms.uScan.value = pov ? 1 : 0;
  grade.uniforms.uDark.value = .72 * ss(t, T.zurel - .2, T.zurel + .6);
  grade.uniforms.uFlash.value = .35 * Math.exp(-Math.max(0, t - T.newS) * 10) * (t >= T.newS ? 1 : 0);
  let mist = pov || s.k === "w3" || s.k === "w4" ? 0 : clamp(cloudDepth(camera.position) * 2.4) * .85;
  if (s.k === "mist") mist = Math.max(mist, .5);
  if (s.k === "cin") mist = Math.min(.62, Math.max(mist * .75, .45 * ss(t, s.b - 1.5, s.b)));
  if (s.k === "pull") mist *= 1 - pe;
  grade.uniforms.uMist.value = mist;
  grade.uniforms.uMistV.value.set(t * .07, -t * .42);
  // the sensor-view frame shows only in the observer view
  const fa = (pov ? 1 : 0) * (1 - ss(t, T.zurel - .3, T.zurel));
  if (UI.frame && UI.frame.style.opacity !== fa.toFixed(2)) UI.frame.style.opacity = fa.toFixed(2);
  drawDisplay(t, s, u);
}
