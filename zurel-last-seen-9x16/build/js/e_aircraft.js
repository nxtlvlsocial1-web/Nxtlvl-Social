
// ---------------------------------------------------------------- a generic high-wing light aircraft (nose to -z), with nav lights,
// and an x-ray "ghost" copy that draws through the cloud in the outside shots. Lofted fuselage with a painted livery
// (windows, cheatlines, panel lines), aerofoil wings and tail with control-surface lines, twisted prop, faired gear.
const AC = new THREE.Group(); scene.add(AC);
const ACS = 1.6;                                     // wingspan about 1.4 units
AC.scale.setScalar(ACS);
AC.rotation.order = "YXZ";
const GHOST = new THREE.Group(); scene.add(GHOST);
GHOST.scale.setScalar(ACS); GHOST.rotation.order = "YXZ";
const GHOSTMAT = new THREE.MeshBasicMaterial({ color: 0x8EC5FF, transparent: true, opacity: 0, depthTest: false, depthWrite: false, toneMapped: false });
const GHOSTLINE = new THREE.LineBasicMaterial({ color: 0xDCEBFF, transparent: true, opacity: 0, depthTest: false, depthWrite: false, toneMapped: false });
let PROP, PROPDISC;
const NAVY = "#1C3352", SKYB = "#4C8FD6", WHITE = "#ECEFF2";
// a colour map and a matching roughness map drawn by the same function (mode "c" colour, "r" roughness)
function surfTex(w, h, draw) {
  const mk = (mode) => { const t = cvs(w, h, (g) => draw(g, w, h, mode)); t.flipY = false; t.anisotropy = 8; if (mode === "r") t.colorSpace = THREE.NoColorSpace; t.needsUpdate = true; return t; };
  return { map: mk("c"), roughnessMap: mk("r") };
}
const R = (r) => { const k = Math.round(r * 255); return `rgb(${k},${k},${k})`; };
{
  PARENT = AC;
  // ---- fuselage: superellipse sections through stations (z, half width, top, bottom), splined
  const ST = [[-.43, .034, .03, -.04], [-.41, .05, .045, -.055], [-.37, .06, .053, -.064], [-.31, .066, .058, -.07], [-.255, .067, .064, -.071],
    [-.2, .067, .083, -.071], [-.15, .067, .092, -.07], [-.06, .066, .092, -.067], [0, .062, .088, -.06], [.06, .054, .077, -.05],
    [.14, .044, .063, -.036], [.24, .032, .05, -.022], [.34, .021, .038, -.01], [.41, .013, .03, -.003], [.445, .006, .026, .002]];
  const fw = mono(ST.map((s) => [s[0], s[1]])), ft = mono(ST.map((s) => [s[0], s[2]])), fb = mono(ST.map((s) => [s[0], s[3]]));
  const Z0 = -.43, Z1 = .445, E = 2.7, NS = 56;
  const secPt = (z, a) => {
    const w = fw(z), yt = ft(z), yb = fb(z), ym = (yt + yb) / 2, c = Math.cos(a), s = Math.sin(a);
    const x = w * Math.sign(c) * Math.abs(c) ** (2 / E), y = s >= 0 ? ym + (yt - ym) * Math.abs(s) ** (2 / E) : ym - (ym - yb) * Math.abs(s) ** (2 / E);
    return v3(x, y, z);
  };
  const zs = []; for (let i = 0; i <= 72; i++) { const q = i / 72; zs.push(Z0 + (Z1 - Z0) * (.35 * (.5 - .5 * Math.cos(Math.PI * q)) + .65 * q)); }
  const rings = zs.map((z) => { const r = []; for (let j = 0; j < NS; j++) r.push(secPt(z, -Math.PI / 2 + 2 * Math.PI * j / NS)); return r; });
  // livery: u round the section (0 belly, .25 right side, .5 top, .75 left side), v along the length
  const vz = (z) => (z - Z0) / (Z1 - Z0);
  const uy = (z, y, side) => {                     // u where the section at z reaches height y on a side (+1 right, -1 left)
    const yt = ft(z), yb = fb(z), ym = (yt + yb) / 2;
    const q = y >= ym ? clamp((y - ym) / (yt - ym)) : -clamp((ym - y) / (ym - yb));
    const a = Math.sign(q) * Math.asin(Math.abs(q) ** (E / 2));
    return side > 0 ? (a + Math.PI / 2) / (2 * Math.PI) : (Math.PI - a + Math.PI / 2) / (2 * Math.PI);
  };
  const FT = surfTex(2048, 1024, (g, w, h, mode) => {
    const C = mode === "c";
    g.fillStyle = C ? WHITE : R(.3); g.fillRect(0, 0, w, h);
    const P = (u, v) => [u * w, v * h];
    const path = (pts) => { g.beginPath(); pts.forEach(([u, v], i) => { const [x, y] = P(u, v); i ? g.lineTo(x, y) : g.moveTo(x, y); }); g.closePath(); };
    const poly = (pts, fill) => { path(pts); g.fillStyle = fill; g.fill(); };
    const band = (side, y0f, y1f, za, zb, fill) => {           // a stripe between two height functions of z
      const a = [], b = [];
      for (let k = 0; k <= 60; k++) { const z = za + (zb - za) * k / 60; a.push([uy(z, y0f(z), side), vz(z)]); b.push([uy(z, y1f(z), side), vz(z)]); }
      poly([...a, ...b.reverse()], fill);
    };
    // belly in a light grey
    if (C) { g.fillStyle = "#C9D0D7"; g.fillRect(0, 0, .11 * w, h); g.fillRect(.89 * w, 0, .11 * w, h); }
    // anti-glare panel on top of the cowl
    poly([[.45, vz(-.405)], [.55, vz(-.405)], [.57, vz(-.26)], [.43, vz(-.26)]], C ? "#2A3442" : R(.75));
    // cheatlines: a navy band and a thin sky-blue line, rising toward the tail
    for (const s of [1, -1]) {
      const rise = (z) => .022 * ss(z, -.05, .44);
      band(s, (z) => -.012 + rise(z), (z) => .012 + rise(z), -.415, .44, C ? NAVY : R(.28));
      band(s, (z) => .017 + rise(z), (z) => .023 + rise(z), -.415, .44, C ? SKYB : R(.28));
      band(s, (z) => -.03 + rise(z) * .5, (z) => -.024 + rise(z) * .5, -.3, .3, C ? SKYB : R(.28));
    }
    // windows: windshield, door and rear side windows (dark glossy glass with a soft sky reflection)
    const glassFill = (y0, y1) => { if (!C) return R(.04); const gr = g.createLinearGradient(0, y0, 0, y1); gr.addColorStop(0, "#22344C"); gr.addColorStop(.5, "#0A1422"); gr.addColorStop(1, "#16243A"); return gr; };
    const ws = [];
    for (let k = 0; k <= 12; k++) { const z = -.252 + .064 * k / 12; ws.push([uy(z, .058, 1), vz(z)]); }
    for (let k = 12; k >= 0; k--) { const z = -.252 + .064 * k / 12; ws.push([uy(z, .058, -1), vz(z)]); }
    poly(ws, glassFill(vz(-.252) * h, vz(-.188) * h));
    for (const s of [1, -1]) {
      for (const [za, zb, yb0, yt0, yt1] of [[-.183, -.108, .03, .079, .081], [-.098, -.035, .034, .08, .072]]) {
        const pts = [];
        for (let k = 0; k <= 10; k++) { const z = za + (zb - za) * k / 10; pts.push([uy(z, lerp(yt0, yt1, k / 10), s), vz(z)]); }
        for (let k = 10; k >= 0; k--) { const z = za + (zb - za) * k / 10; pts.push([uy(z, yb0 + .004 * Math.sin(Math.PI * k / 10), s), vz(z)]); }
        poly(pts, glassFill(vz(za) * h, vz(zb) * h));
        if (C) { g.lineJoin = "round"; g.lineWidth = 3; g.strokeStyle = "#3A4656"; path(pts); g.stroke(); }
      }
    }
    // panel lines and rivet rows round the fuselage, and the door outlines
    g.lineWidth = 1.6;
    g.strokeStyle = C ? "rgba(40,50,62,.42)" : R(.55);
    for (const z of [-.37, -.305, -.255, .02, .1, .2, .31, .39]) { g.beginPath(); g.moveTo(0, vz(z) * h); g.lineTo(w, vz(z) * h); g.stroke(); }
    if (C) {
      g.fillStyle = "rgba(60,70,84,.28)";
      for (const z of [-.305, .02, .1, .2, .31]) for (let x = 0; x < w; x += 9) { g.beginPath(); g.arc(x, vz(z) * h + 5, 1.1, 0, 7); g.fill(); }
    }
    for (const s of [1, -1]) {
      path([[-.19, -.05], [-.19, .084], [-.1, .086], [-.1, -.05]].map(([z, y]) => [uy(z, y, s), vz(z)]));
      g.strokeStyle = C ? "rgba(40,50,62,.42)" : R(.55); g.stroke();
      if (C) {
        const [x, y] = P(uy(-.115, .01, s), vz(-.115)); g.fillStyle = "#6B7684"; g.fillRect(x - 6, y - 2, 12, 4);      // door handle
        for (let k = 0; k < 5; k++) { const z = -.345 + k * .01, [x2, y2] = P(uy(z, .015, s), vz(z)); g.fillStyle = "rgba(30,36,46,.6)"; g.fillRect(x2 - 14, y2 - 1.5, 28, 3); }  // cowl louvres
      }
    }
    // exhaust soot streak along the belly, right side
    if (C) { const gr = g.createLinearGradient(0, vz(-.3) * h, 0, vz(-.05) * h); gr.addColorStop(0, "rgba(70,72,78,.55)"); gr.addColorStop(1, "rgba(70,72,78,0)"); g.fillStyle = gr; g.fillRect(.13 * w, vz(-.3) * h, .05 * w, vz(-.05) * h - vz(-.3) * h); }
  });
  const fusMat = paint({ ...FT, roughness: 1 });
  mesh(loft(rings, { v: zs.map(vz), cap0: true, cap1: true }), fusMat);

  // ---- lifting surfaces: aerofoil rings along a span; the texture draws control surfaces at chord fractions mapped to u
  const NA = 16;
  const uAt = (s, upper) => { const k = Math.acos(1 - 2 * s) * NA / Math.PI; return upper ? (NA - k) / (2 * NA) : (NA + k) / (2 * NA); };
  function liftTex(o) {
    return surfTex(1024, 512, (g, w, h, mode) => {
      const C = mode === "c";
      g.fillStyle = C ? WHITE : R(.3); g.fillRect(0, 0, w, h);
      if (o.tip) { g.fillStyle = C ? NAVY : R(.28); g.fillRect(0, o.tip * h, w, h); g.fillStyle = C ? SKYB : R(.28); g.fillRect(0, (o.tip - .035) * h, w, .018 * h); }
      g.lineWidth = 2; g.strokeStyle = C ? "rgba(36,46,58,.55)" : R(.6);
      for (const [v0, v1, s] of o.surf) for (const up of [true, false]) {
        const u = uAt(s, up) * w, ue = up ? 0 : w;
        g.beginPath(); g.moveTo(u, v0 * h); g.lineTo(u, v1 * h); g.moveTo(u, v0 * h); g.lineTo(ue, v0 * h); g.moveTo(u, v1 * h); g.lineTo(ue, v1 * h); g.stroke();
      }
      g.strokeStyle = C ? "rgba(36,46,58,.16)" : R(.45); g.lineWidth = 1.2;
      for (let v = .08; v < 1; v += .085) { g.beginPath(); g.moveTo(0, v * h); g.lineTo(w, v * h); g.stroke(); }
      if (C && o.dots) { g.fillStyle = "rgba(50,60,72,.22)"; for (let v = .08; v < 1; v += .085) for (let x = 0; x < w; x += 8) { g.beginPath(); g.arc(x, v * h + 4, 1, 0, 7); g.fill(); } }
    });
  }
  // span stations: [span, chord, LE z, chord-line y, thickness scale]
  function surface(st, o, mat, side) {
    const af = aerofoil(o.t, o.camber || 0, NA);
    const rs = st.map(([sp, c, zle, y, tk]) => af.map(([s, t]) => o.vert ? v3(t * c * tk, sp, zle + s * c) : v3(side * sp, y + t * c * tk, zle + s * c)));
    const sp0 = st[0][0], sp1 = st[st.length - 1][0];
    return mesh(loft(rs, { v: st.map((r) => (r[0] - sp0) / (sp1 - sp0)), cap0: true, cap1: true, flip: side < 0 }), mat);
  }
  const wingMat = paint({ ...liftTex({ tip: .9, surf: [[.1, .58, .74], [.6, .9, .74]], dots: true }), roughness: 1 });
  const chord = (x) => x <= .3 ? .155 : lerp(.155, .105, (x - .3) / .255);
  const WST = [0, .06, .14, .22, .3, .36, .42, .48, .53, .555].map((x) => [x, chord(x), -.215 + (.155 - chord(x)) * .3, .1 + x * .045, 1]);
  WST.push([.567, .088, -.215 + .067 * .3 + .008, .1 + .567 * .045, .62], [.574, .052, -.215 + .067 * .3 + .026, .1 + .574 * .045, .22]);
  for (const s of [1, -1]) surface(WST, { t: .13, camber: .025 }, wingMat, s);
  const tailMat = paint({ ...liftTex({ tip: .82, surf: [[.06, .97, .66]] }), roughness: 1 });
  const stabC = [[0, .11], [.05, .106], [.12, .096], [.17, .085], [.195, .072], [.205, .056], [.211, .032]];
  const SST = stabC.map(([x, c], i) => [x, c, .335 + (.11 - c) * .4, .024, i < 5 ? 1 : i === 5 ? .6 : .25]);
  for (const s of [1, -1]) surface(SST, { t: .1 }, tailMat, s);
  const finMat = paint({ ...liftTex({ tip: .7, surf: [[.12, .96, .62]] }), roughness: 1 });
  const FST = [[.015, .155], [.05, .132], [.09, .112], [.13, .092], [.16, .076], [.173, .058], [.179, .034]].map(([y, c], i) => [y, c, .29 + (y - .015) / .164 * .095 + (i > 4 ? (.076 - c) * .5 : 0), 0, i < 5 ? 1 : i === 5 ? .6 : .22]);
  surface(FST, { t: .1, vert: true }, finMat, 1);

  // ---- struts, gear, details
  const dark = hmetal(0x2A3038, .38), steel = hmetal(0x9AA3AD, .25), rubber = hclay(0x121417, .85), black = hclay(0x0B0D10, .5);
  const whiteP = paint({ color: 0xECEFF2 });
  for (const s of [1, -1]) {
    strut(v3(s * .062, -.035, -.15), v3(s * .3, .104, -.172), .0045, whiteP);
    strut(v3(s * .2, .058, -.164), v3(s * .2, .1, -.166), .0022, whiteP);                         // jury strut
    strut(v3(s * .05, -.062, -.1), v3(s * .155, -.15, -.095), .0042, dark);                        // spring-steel gear leg
    const wh = new THREE.Group(); AC.add(wh); wh.position.set(s * .155, -.15, -.095);
    mesh(new THREE.TorusGeometry(.026, .0105, 14, 32), rubber, 0, 0, 0, { parent: wh, ry: Math.PI / 2 });
    mesh(new THREE.CylinderGeometry(.016, .016, .012, 24), steel, 0, 0, 0, { parent: wh, rz: Math.PI / 2 });
    const fair = mesh(new THREE.SphereGeometry(1, 28, 16), whiteP, 0, .01, .004, { parent: wh }); fair.scale.set(.0155, .0235, .056);
    cyl(.006, .006, .002, steel, s * .1, .112 + .1 * .045, -.15, 16);                               // fuel cap
  }
  strut(v3(0, -.055, -.375), v3(0, -.146, -.392), .0045, steel);
  cyl(.007, .007, .03, dark, 0, -.07, -.378, 14);                                                  // oleo sleeve
  const nw = new THREE.Group(); AC.add(nw); nw.position.set(0, -.15, -.394);
  mesh(new THREE.TorusGeometry(.02, .0085, 12, 28), rubber, 0, 0, 0, { parent: nw, ry: Math.PI / 2 });
  mesh(new THREE.CylinderGeometry(.012, .012, .01, 20), steel, 0, 0, 0, { parent: nw, rz: Math.PI / 2 });
  const nf = mesh(new THREE.SphereGeometry(1, 24, 14), whiteP, 0, .009, .002, { parent: nw }); nf.scale.set(.012, .019, .042);
  // cowl intakes, exhaust, antennas, pitot, landing light, nav-light lenses, beacon dome
  for (const s of [1, -1]) { const k = cyl(.009, .009, .004, black, s * .021, -.024, -.428, 20, { rx: Math.PI / 2 }); k.scale.set(1, 1, .65); }
  cyl(.0055, .0055, .03, steel, .03, -.07, -.3, 14, { rx: Math.PI / 2 - .35 });
  cyl(.0035, .0035, .031, black, .03, -.07, -.3, 12, { rx: Math.PI / 2 - .35 });
  rod(v3(0, .09, 0), v3(0, .165, .07), .0014, black);
  rbox(.003, .022, .03, black, 0, -.064, .05, .0012);
  rod(v3(-.42, .106, -.16), v3(-.42, .1, -.218), .0016, steel);
  const ll = mesh(new THREE.CircleGeometry(.008, 20), glow(0xFFF4E0), -.2, .1 + .2 * .045, -.2165, { ry: Math.PI }); ll.material.side = THREE.DoubleSide;
  for (const s of [1, -1]) { const d = mesh(new THREE.SphereGeometry(.007, 14, 10), hglass(s > 0 ? 0x1E5A34 : 0x5A1E1E), s * .576, .126, -.17); d.scale.set(.6, .7, 1.3); }
  mesh(new THREE.SphereGeometry(.007, 14, 10, 0, Math.PI * 2, 0, Math.PI / 2), hglass(0x5A1E1E), 0, .179, .42);
  // ---- spinner and propeller
  const sp = [[0, .07], [.01, .066], [.019, .058], [.026, .046], [.031, .03], [.034, .012], [.0345, 0]].map(([r, y]) => new THREE.Vector2(r, y));
  mesh(new THREE.LatheGeometry(sp, 40), paint({ color: 0xE8EBEF, roughness: .2 }), 0, -.005, -.432, { rx: -Math.PI / 2 });
  PROP = new THREE.Group(); AC.add(PROP); PROP.position.set(0, -.005, -.452);
  PARENT = PROP;
  const bladeMat = hclay(0x15171A, .45), tipMat = hclay(0xE8C547, .4);
  const BR = [[.028, .016, 42, .22], [.045, .03, 33, .16], [.07, .034, 25, .12], [.1, .032, 19, .1], [.13, .027, 15, .09], [.152, .022, 12.5, .085], [.16, .019, 12, .08], [.168, .014, 11, .075], [.173, .007, 10, .06]];
  const baf = aerofoil(.1, .03, 10);
  const bring = ([r, c, b, t], sg) => { const be = b * Math.PI / 180, cb = Math.cos(be), sb = Math.sin(be); return baf.map(([s, tt]) => { const X = (s - .35) * c, Y = (tt / .1) * t * c * .5; return v3(sg * (X * cb - Y * sb), sg * r, X * sb + Y * cb); }); };
  for (const sg of [1, -1]) {
    mesh(loft(BR.slice(0, 7).map((q) => bring(q, sg)), { cap0: true }), bladeMat);
    mesh(loft(BR.slice(6).map((q) => bring(q, sg)), { cap1: true }), tipMat);
  }
  const DT = cvs(256, 256, (g, w) => {
    const r = g.createRadialGradient(w / 2, w / 2, 0, w / 2, w / 2, w / 2);
    r.addColorStop(0, "rgba(160,170,182,0)"); r.addColorStop(.2, "rgba(160,170,182,.55)"); r.addColorStop(.85, "rgba(150,160,172,.4)");
    r.addColorStop(.9, "rgba(230,200,90,.35)"); r.addColorStop(.97, "rgba(230,200,90,.2)"); r.addColorStop(1, "rgba(230,200,90,0)");
    g.fillStyle = r; g.fillRect(0, 0, w, w);
  });
  PROPDISC = mesh(new THREE.CircleGeometry(.176, 48), new THREE.MeshBasicMaterial({ map: DT, transparent: true, opacity: .22, depthWrite: false, side: THREE.DoubleSide }), 0, 0, -.002);
  PARENT = AC;
  for (const m of [fusMat, wingMat, tailMat, finMat, bladeMat, tipMat, rubber, black]) m.side = THREE.DoubleSide;
  // the ghost: every part as a faint fill and its edges
  AC.updateMatrixWorld(true);
  AC.traverse((o) => {
    if (!o.isMesh || o === PROPDISC || o.material.isMeshBasicMaterial) return;
    const m = new THREE.Matrix4().copy(AC.matrixWorld).invert().multiply(o.matrixWorld);
    const g = o.geometry.clone().applyMatrix4(m);
    const f = new THREE.Mesh(g, GHOSTMAT); f.renderOrder = 900; GHOST.add(f);
    const e = new THREE.LineSegments(new THREE.EdgesGeometry(g, 24), GHOSTLINE); e.renderOrder = 901; GHOST.add(e);
  });
  PARENT = scene;
}
const ACMATS = [...new Set((() => { const a = []; AC.traverse((o) => { if (o.isMesh && o.material !== GHOSTMAT) a.push(o.material); }); return a; })())].filter((m) => !m.transparent);
for (const m of ACMATS) m.transparent = true;
// nav lights: red left tip, green right tip, white tail; a red beacon on the fin; white strobes on the tips; lens streaks
const NAV = {
  red: glowSprite(0xFF3B30, .2, AC), green: glowSprite(0x35FF7A, .2, AC), tail: glowSprite(0xFFFFFF, .14, AC),
  bcn: glowSprite(0xFF2A1F, .3, AC), sL: glowSprite(0xFFFFFF, .32, AC), sR: glowSprite(0xFFFFFF, .32, AC),
};
NAV.red.position.set(-.58, .126, -.17); NAV.green.position.set(.58, .126, -.17); NAV.tail.position.set(0, .026, .452);
NAV.bcn.position.set(0, .186, .42); NAV.sL.position.set(-.58, .127, -.15); NAV.sR.position.set(.58, .127, -.15);
const STK = { sL: streak(0xDDEBFF, .42, AC), sR: streak(0xDDEBFF, .42, AC), bcn: streak(0xFF5040, .26, AC), red: streak(0xFF5A50, .16, AC), green: streak(0x60FF90, .16, AC) };
for (const k in STK) STK[k].position.copy(NAV[k].position);
for (const k in NAV) NAV[k].renderOrder = 5;
for (const k in STK) STK[k].renderOrder = 6;

// pose the aircraft at path position u (bank from the turn rate), plus the ghost
const YAW = (u) => { const t = tanAt(u, V2); return Math.atan2(-t.x, -t.z); };
function placeAircraft(t, u, vis, ghostA, lightO) {
  const p = pathAt(u, V), tg = tanAt(u, new THREE.Vector3());
  AC.position.copy(p);
  const yaw = Math.atan2(-tg.x, -tg.z), pitch = Math.asin(clamp(tg.y, -1, 1));
  let dy = YAW(u + .006) - YAW(u - .006); if (dy > Math.PI) dy -= 2 * Math.PI; if (dy < -Math.PI) dy += 2 * Math.PI;
  const bank = clamp(dy / .012 * .055, -.85, .85);
  AC.rotation.set(pitch, yaw, bank);
  PROP.rotation.z = t * 61;
  PROPDISC.rotation.z = -t * 61 * .37;
  AC.visible = vis > .001;
  for (const m of ACMATS) m.opacity = vis;
  PROPDISC.material.opacity = .22 * vis;
  // lights fade inside the cloud (scatter), the beacon and strobes blink
  const o = lightO === undefined ? clamp(1 - occ(p) * 1.25) : lightO;
  const bl = (ph, per, w) => { const x = ((t + ph) % per) / per; return x < w ? 1 : 0; };
  NAV.red.material.opacity = NAV.green.material.opacity = NAV.tail.material.opacity = .95 * o * vis;
  NAV.bcn.material.opacity = bl(.1, 1.1, .12) * o * vis;
  const st = (bl(0, 1.4, .04) + bl(.12, 1.4, .04)) * o * vis;
  NAV.sL.material.opacity = NAV.sR.material.opacity = st;
  STK.sL.material.opacity = STK.sR.material.opacity = st * .9;
  STK.bcn.material.opacity = NAV.bcn.material.opacity * .7;
  STK.red.material.opacity = STK.green.material.opacity = .35 * o * vis;
  GHOST.position.copy(AC.position); GHOST.rotation.copy(AC.rotation);
  GHOST.visible = ghostA > .001;
  GHOSTMAT.opacity = .5 * ghostA; GHOSTLINE.opacity = .95 * ghostA;
  return o;
}
