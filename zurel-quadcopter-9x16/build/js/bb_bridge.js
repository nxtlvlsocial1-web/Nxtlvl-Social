// ---------------------------------------------------------------- the bridge (v2 story): a riveted steel through-truss the drone
// holds beside. Clay steel on concrete piers, the same grey world as the drone. Seen only in the hook and the gust shots.
const BRIDGE = new THREE.Group(); WORLD.add(BRIDGE); BRIDGE.visible = false;
const BR = { XN: -0.95, XF: -2.7, YB: .9, YT: 2.3, Z0: 11.7, P: 1.05, N: 12 };
{
  const STEEL = clay(0x4F565E, { roughness: .5, metalness: .3 });
  const STEEL_D = clay(0x40464D, { roughness: .55, metalness: .25 });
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
        if (near) for (let r = -2; r <= 2; r++) for (let c = -2; c <= 2; c++) if (Math.abs(r) + Math.abs(c) > 0) rivets.push(v3(x + .077, y + r * .058, z + c * .058));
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
}
