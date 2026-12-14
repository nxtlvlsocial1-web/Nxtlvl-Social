// ---------------------------------------------------------------- the bridge (v3 scenario): a riveted steel through-truss on tall
// piers, wet after a storm. The drone climbs from a pad beside it, flies along the bottom chord and holds under it to
// photograph one repair weld on a gusset plate. Clay steel on concrete piers, the same grey world as the drone.
const BRIDGE = new THREE.Group(); WORLD.add(BRIDGE);
const BR = { XN: -0.95, XF: -2.7, YB: 2.05, YT: 3.45, Z0: 11.7, P: 1.05, N: 12 };
const ZW = BR.Z0 - 10 * BR.P;                                            // the node with the weld (1.2)
const WELD = v3(BR.XN + .083, BR.YB - .1, ZW);                            // the weld seam on the outer gusset face
const HOLDP = v3(-.42, 1.78, ZW);                                         // where the drone holds to take the photo
const PAD = v3(-.12, 0, ZW + 3.9);                                         // the launch pad on the ground
const CLB = v3(PAD.x, HOLDP.y, PAD.z);                                     // top of the climb (waypoint 01)
const GND = .118;                                                          // drone centre height when it sits on the pad
// the doubler plate (welded repair) on the outer gusset at the weld node: no rivets under it
const DBL = { y0: BR.YB - .165, y1: BR.YB - .035, z0: ZW - .12, z1: ZW + .12 };
{
  const STEEL = clay(0x4F565E, { roughness: .3, metalness: .42 });       // wet after the storm: a low sheen
  const STEEL_D = clay(0x40464D, { roughness: .34, metalness: .38 });
  const CONC = clay(0x383D43, { roughness: .92 });
  const RIVET = metal(0xA0A7AE, .34);
  const up = v3(0, 1, 0), BX = (w, h, d) => new THREE.BoxGeometry(w, h, d);
  // a box (or an I-beam: two flanges and a web) laid from a to b; returns transformed geometries
  function beam(a, b, h, w, ib = true, roll = 0) {
    const d = b.clone().sub(a), len = d.length(), out = [];
    const parts = ib ? [[BX(w, len, h * .16), 0, 0, h / 2 - h * .08], [BX(w, len, h * .16), 0, 0, -h / 2 + h * .08], [BX(w * .16, len, h * .7), 0, 0, 0]]
      : [[BX(w, len, h), 0, 0, 0]];
    const q = new THREE.Quaternion().setFromUnitVectors(up, d.clone().normalize());
    const qr = new THREE.Quaternion().setFromAxisAngle(up, roll);
    const m = new THREE.Matrix4().compose(a.clone().add(b).multiplyScalar(.5), q.multiply(qr), v3(1, 1, 1));
    for (const [g, x, y, z] of parts) { g.translate(x, y, z); g.applyMatrix4(m); out.push(g); }
    return out;
  }
  const steel = [], dark = [], conc = [], rivets = [];
  const zs = Array.from({ length: BR.N + 1 }, (_, i) => BR.Z0 - i * BR.P), z1 = zs[zs.length - 1];
  for (const x of [BR.XN, BR.XF]) {
    const near = x === BR.XN;
    steel.push(...beam(v3(x, BR.YB, BR.Z0 + .1), v3(x, BR.YB, z1 - .1), .16, .12, true));      // bottom chord
    steel.push(...beam(v3(x, BR.YT, BR.Z0 + .1), v3(x, BR.YT, z1 - .1), .15, .13, true));      // top chord
    zs.forEach((z, i) => {
      steel.push(...beam(v3(x, BR.YB, z), v3(x, BR.YT, z), .1, .08, true));                  // verticals
      if (i < BR.N) {
        const toMid = i < BR.N / 2;                                                                          // Pratt diagonals lean to midspan
        const a = toMid ? v3(x, BR.YT, z) : v3(x, BR.YB, z), b = toMid ? v3(x, BR.YB, zs[i + 1]) : v3(x, BR.YT, zs[i + 1]);
        steel.push(...beam(a, b, .085, .07, true));
      }
      // gusset plates at every node, on both faces, with a rivet grid on the face the camera sees
      for (const y of [BR.YB, BR.YT]) {
        for (const s of [-1, 1]) dark.push(...beam(v3(x + s * .068, y - .17, z), v3(x + s * .068, y + .17, z), .34, .012, false));
        if (near) for (let r = -2; r <= 2; r++) for (let c = -2; c <= 2; c++) if (Math.abs(r) + Math.abs(c) > 0) {
          const ry = y + r * .058, rz = z + c * .058;
          if (Math.abs(z - ZW) < .01 && ry > DBL.y0 - .012 && ry < DBL.y1 + .012) continue;
          rivets.push(v3(x + .077, ry, rz));
        }
      }
    });
  }
  zs.forEach((z, i) => {
    steel.push(...beam(v3(BR.XN, BR.YB - .1, z), v3(BR.XF, BR.YB - .1, z), .14, .09, true, Math.PI / 2));                     // floor beams
    if (i % 2 === 0) steel.push(...beam(v3(BR.XN, BR.YT, z), v3(BR.XF, BR.YT, z), .09, .07, true, Math.PI / 2));          // top struts
    if (i < BR.N && i % 2 === 0) {                                                                            // top X bracing
      dark.push(...beam(v3(BR.XN, BR.YT + .02, z), v3(BR.XF, BR.YT + .02, zs[i + 2] ?? z1), .03, .03, false));
      dark.push(...beam(v3(BR.XF, BR.YT + .02, z), v3(BR.XN, BR.YT + .02, zs[i + 2] ?? z1), .03, .03, false));
    }
  });
  // deck slab, curb, railing posts and two rails on the near side
  conc.push(...beam(v3((BR.XN + BR.XF) / 2, BR.YB + .03, BR.Z0 + .2), v3((BR.XN + BR.XF) / 2, BR.YB + .03, z1 - .2), .12, BR.XN - BR.XF - .1, false));
  conc.push(...beam(v3(BR.XN - .14, BR.YB + .12, BR.Z0 + .2), v3(BR.XN - .14, BR.YB + .12, z1 - .2), .09, .1, false));
  for (let z = BR.Z0; z > z1; z -= .35) dark.push(...beam(v3(BR.XN - .14, BR.YB + .16, z), v3(BR.XN - .14, BR.YB + .62, z), .03, .03, false));
  for (const y of [.42, .6]) dark.push(...beam(v3(BR.XN - .14, BR.YB + y, BR.Z0), v3(BR.XN - .14, BR.YB + y, z1), .025, .04, false));
  // piers with caps and bearings
  for (const z of [BR.Z0 + .15, z1 - .15]) {
    conc.push(...beam(v3((BR.XN + BR.XF) / 2, 0, z), v3((BR.XN + BR.XF) / 2, BR.YB - .28, z), .5, 1.3, false));
    conc.push(...beam(v3((BR.XN + BR.XF) / 2, BR.YB - .28, z), v3((BR.XN + BR.XF) / 2, BR.YB - .2, z), .62, 2.25, false));
    for (const x of [BR.XN, BR.XF]) dark.push(...beam(v3(x, BR.YB - .2, z), v3(x, BR.YB - .1, z), .2, .2, false));
  }
  const add2 = (gs, m) => { const k = mesh(mergeGeometries(gs, false), m, 0, 0, 0, { parent: BRIDGE }); return k; };
  add2(steel, STEEL); add2(dark, STEEL_D); add2(conc, CONC);
  const rg = new THREE.SphereGeometry(.0105, 10, 6); rg.scale(.55, 1, 1);
  const RV = new THREE.InstancedMesh(rg, RIVET, rivets.length); RV.castShadow = false; RV.receiveShadow = true;
  rivets.forEach((p, i) => { M4.makeTranslation(p.x, p.y, p.z); RV.setMatrixAt(i, M4); }); BRIDGE.add(RV);
  // the weld: a doubler plate on the gusset with a rippled bead all round, a little brighter than the old steel
  const xs = BR.XN + .074;
  add2([BX(.008, DBL.y1 - DBL.y0, DBL.z1 - DBL.z0).translate(xs + .004, (DBL.y0 + DBL.y1) / 2, ZW)], STEEL_D);
  const BEAD = clay(0x7E868E, { roughness: .38, metalness: .55 });
  const loop = [[DBL.y0, DBL.z0], [DBL.y0, DBL.z1], [DBL.y1, DBL.z1], [DBL.y1, DBL.z0]], bead = [];
  for (let e = 0; e < 4; e++) {
    const [ya, za] = loop[e], [yb, zb] = loop[(e + 1) % 4], n = 60;
    for (let k = 0; k < n; k++) {
      const u = k / n, y = lerp(ya, yb, u), z = lerp(za, zb, u), r = .0042 + .0011 * Math.sin(k * 1.9);
      const g = new THREE.SphereGeometry(r, 8, 6); g.scale(.7, 1, 1); g.translate(xs + .006, y, z); bead.push(g);
    }
  }
  add2(bead, BEAD);
  // the bridge stays out of the shadow map so the drone under it keeps its key light
  BRIDGE.traverse((o) => { o.castShadow = false; });
}
