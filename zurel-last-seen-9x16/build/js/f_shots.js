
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
// POV: the observer's fixed view (it never moves; only a slow lens breathe). W1-W4: outside views.
const SH = [
  { a: 0, b: T.isnt - .05, k: "pov" },
  { a: T.isnt - .05, b: T.watch - .08, k: "w1" },
  { a: T.watch - .08, b: T.pov, k: "w2" },
  { a: T.pov, b: T.wst, k: "pov" },
  { a: T.wst, b: T.every, k: "w3" },
  { a: T.every, b: T.land, k: "pov" },
  { a: T.land, b: DUR + 1, k: "w4" },
];
const shotAt = (t) => SH.find((s) => t >= s.a && t < s.b) || SH[SH.length - 1];
const lookAt = (cam, p, l, fov) => { cam.position.copy(p); cam.fov = fov; cam.up.set(0, 1, 0); cam.lookAt(l); cam.updateProjectionMatrix(); cam.updateMatrixWorld(); };
function placeCamera(t, s) {
  const x = ramp(t, s.a, s.b);
  if (s.k === "pov") {
    camera.position.copy(EYE); camera.rotation.order = "YXZ"; camera.rotation.set(POV.pitch, POV.yaw, 0);
    camera.fov = POV.fov + .25 * Math.sin(t * .35); camera.updateProjectionMatrix(); camera.updateMatrixWorld();
    return;
  }
  if (s.k === "w1") {
    const e = smr(x);
    lookAt(camera, v3(lerp(17, 14.5, e), lerp(12.5, 13.6, e), lerp(-17, -21, e)), v3(-2.2, 14.6, -49), 46);
  } else if (s.k === "w2") {
    const e = smr(x);
    lookAt(camera, v3(lerp(.46, .4, e), lerp(.43, .42, e), lerp(.92, .8, e)), v3(-.25, .24, -.6), 44);
  } else if (s.k === "w3") {
    const e = smr(x);
    lookAt(camera, v3(lerp(.92, 1.12, e), lerp(.4, .43, e), lerp(4.3, 4.75, e)), v3(-3.58, 4.23, -45), 56);
  } else if (s.k === "w4") {
    const e = smr(ramp(t, s.a, T.zurel + 1.5));
    lookAt(camera, v3(lerp(-.08, .3, e), lerp(.48, .7, e), lerp(4.5, 10, e)), v3(-.3, lerp(2.6, 2.2, e), -45), 56);
  }
}

// ---------------------------------------------------------------- the sensor display: SVG drawn over the picture, projected from 3D
const SVG = document.getElementById("trk");
const P2 = (p) => { V2.copy(p).project(camera); return V2.z > 1 ? null : [(V2.x + 1) * W / 2, (1 - V2.y) * H / 2]; };
const pxPerUnit = (p) => { const a = P2(p); const b = P2(V.copy(p).addScaledVector(new THREE.Vector3().setFromMatrixColumn(camera.matrixWorld, 0), 1)); return a && b ? Math.hypot(b[0] - a[0], b[1] - a[1]) : 0; };
const mixc = (a, b, k) => { const pa = [parseInt(a.slice(1, 3), 16), parseInt(a.slice(3, 5), 16), parseInt(a.slice(5, 7), 16)], pb = [parseInt(b.slice(1, 3), 16), parseInt(b.slice(3, 5), 16), parseInt(b.slice(5, 7), 16)]; return "rgb(" + pa.map((v, i) => Math.round(lerp(v, pb[i], k))).join(",") + ")"; };
const LB = {};
for (const e of document.querySelectorAll("[data-lab]")) LB[e.dataset.lab] = e;
function lab(id, pt, a, dx = 0, dy = 0, ax = -50, ay = -50) {
  const e = LB[id]; if (!e) return;
  a = pt ? clamp(a) : 0;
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
    const a = ss(t, T.land + .6, T.land + 1.4);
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
  lab("was", p0, wasA * (pov ? 1 : 0), -34, 0, -100, -50);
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
  const ringA = rewinding ? 0 : ss(t, T.every + .1, T.every + .5) * (1 - ss(t, T.newS - .1, T.newS + .5));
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
    const ob = s.k === "w2" ? ss(t, s.a + .2, s.a + .5) : s.k === "w3" ? ss(t, s.a + .3, s.a + .6) : s.k === "w4" ? ss(t, s.a + .8, s.a + 1.3) * endA : 0;
    lab("obs", obsP, ob, s.k === "w2" ? 0 : 46, s.k === "w2" ? -170 : -40, s.k === "w2" ? -50 : 0, -50);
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
    const hidden = occ(AC.position) > .3;
    // x-ray marker on the hidden aircraft
    const xa = (s.k === "w1" ? 1 - ss(t, T.rew, T.rew + .3) : s.k === "w3" ? ss(t, s.a + .4, s.a + .8) : 0) * clamp((occ(AC.position) - .25) / .3);
    if (acP && xa > 0) { circ(acP, 30, "rgba(115,183,255,.12)", B, 3, xa, "7 6"); }
    lab("act", acP, s.k === "w1" ? ss(t, s.a + .15, s.a + .45) * (1 - ss(t, T.rew, T.rew + .3)) : 0, 0, -64);
    lab("still", acP, s.k === "w3" ? ss(t, T.doesnt - .2, T.doesnt + .2) * (hidden ? 1 : 0) : 0, 0, -64);
    // the hook's gap: from the screen's dot to where the aircraft really is
    if (s.k === "w1" && head) line(head, acP, "#F5F7FA", 3, "8 10", ss(t, s.a + .2, s.a + .5) * (1 - ss(t, T.rew, T.rew + .3)));
  } else { lab("obs", null, 0); lab("los", null, 0); lab("act", null, 0); lab("still", null, 0); }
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
function frame(t) {
  const s = shotAt(t);
  const u = uAt(t);
  placeCamera(t, s);
  OBS.visible = s.k !== "pov";                      // the observer view is shot from inside the sensor head
  SKY.position.copy(camera.position);
  SKY.material.uniforms.uTime.value = t;
  GRASS.value = t;
  // the cloud thins to an x-ray in the outside views
  const ck = { pov: 1, w1: .42, w2: 1, w3: .5, w4: lerp(.55, .7, ss(t, T.land, T.land + 3)) }[s.k];
  placeCloud(t, ck);
  // the aircraft, and its ghost in the outside views while hidden
  const hid = clamp((occ(pathAt(u)) - .25) / .4);
  const ghostA = s.k === "pov" || s.k === "w2" ? 0 : hid * (s.k === "w4" ? 1 - ss(t, T.zurel - .2, T.zurel + .4) : 1);
  placeAircraft(t, u, 1 - clamp((occ(pathAt(u)) - .45) / .4), ghostA);
  // the sensor head points at its latest sighting (or straight ahead before the first)
  const tgt = (() => { let p = null; for (const g of SG) if (t >= g.t && t >= T_RW1) p = g.p; return p; })() || (t < T.rew ? LAST.p : scr(540, 760, 40));
  V.copy(tgt).sub(EYE);
  PAN.rotation.y = Math.atan2(-V.x, -V.z);
  TILT.rotation.x = Math.atan2(V.y, Math.hypot(V.x, V.z));
  OBS_LED.material.opacity = .5 + .5 * (Math.sin(t * 5) > 0 ? 1 : 0);
  for (const [sp, ph, a] of TOWN) sp.material.opacity = a * (.75 + .25 * Math.sin(t * 3 + ph));
  // grade
  grade.uniforms.uTime.value = t;
  grade.uniforms.uRew.value = bump(t, T.rew - .05, T_RW1 + .05, .15);
  grade.uniforms.uScan.value = s.k === "pov" ? 1 : 0;
  grade.uniforms.uDark.value = .72 * ss(t, T.zurel - .2, T.zurel + .6);
  grade.uniforms.uFlash.value = .35 * Math.exp(-Math.max(0, t - T.newS) * 10) * (t >= T.newS ? 1 : 0);
  // the sensor-view frame shows only in the observer view
  const fa = (s.k === "pov" ? 1 : 0) * (1 - ss(t, T.zurel - .3, T.zurel));
  if (UI.frame && UI.frame.style.opacity !== fa.toFixed(2)) UI.frame.style.opacity = fa.toFixed(2);
  drawDisplay(t, s, u);
}
