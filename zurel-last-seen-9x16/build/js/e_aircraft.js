
// ---------------------------------------------------------------- a generic high-wing light aircraft (nose to -z), with nav lights,
// and an x-ray "ghost" copy that draws through the cloud in the outside shots
const AC = new THREE.Group(); scene.add(AC);
const ACS = 1.6;                                     // wingspan about 1.4 units
AC.scale.setScalar(ACS);
AC.rotation.order = "YXZ";
const GHOST = new THREE.Group(); scene.add(GHOST);
GHOST.scale.setScalar(ACS); GHOST.rotation.order = "YXZ";
const GHOSTMAT = new THREE.MeshBasicMaterial({ color: 0x8EC5FF, transparent: true, opacity: 0, depthTest: false, depthWrite: false, toneMapped: false });
const GHOSTLINE = new THREE.LineBasicMaterial({ color: 0xDCEBFF, transparent: true, opacity: 0, depthTest: false, depthWrite: false, toneMapped: false });
let PROP;
{
  PARENT = AC;
  const body = clay(0xD9DDE2, { roughness: .42 }), stripe = clay(0x51606F, { roughness: .5 }), dark = clay(0x22272D, { roughness: .6 });
  const glass = new THREE.MeshStandardMaterial({ color: 0x0B1626, roughness: .08, metalness: .3 });
  const prof = [[0, .43], [.03, .425], [.05, .4], [.062, .33], [.067, .22], [.066, .08], [.06, -.06], [.045, -.2], [.027, -.34], [.014, -.42], [0, -.435]].map(([r, y]) => new THREE.Vector2(r, y));
  const fus = mesh(new THREE.LatheGeometry(prof, 24), body, 0, 0, 0, { rx: -Math.PI / 2 });
  fus.scale.set(1, 1, 1.12);                                         // a little taller than wide
  const band = mesh(new THREE.LatheGeometry(prof.slice(3, 9).map((p) => new THREE.Vector2(p.x * 1.012, p.y)), 24, Math.PI * .38, Math.PI * .24), stripe, 0, 0, 0, { rx: -Math.PI / 2 });
  band.scale.set(1, 1, 1.12);
  const can = mesh(new THREE.SphereGeometry(1, 20, 12), glass, 0, .045, -.17); can.scale.set(.052, .036, .11);
  // high wing, two halves with a little dihedral
  for (const s of [-1, 1]) {
    const w = rbox(.56, .014, .15, body, s * .285, .072, -.12, .006); w.rotation.z = s * .045;
    rbox(.06, .016, .152, stripe, s * .53, .084, -.12, .006).rotation.z = s * .045;     // tip caps
    rod(v3(s * .055, -.025, -.1), v3(s * .27, .066, -.115), .006, dark);              // struts
    // main gear
    rod(v3(s * .04, -.05, -.06), v3(s * .13, -.13, -.06), .006, dark);
    mesh(new THREE.CylinderGeometry(.028, .028, .02, 14), dark, s * .135, -.135, -.06, { rz: Math.PI / 2 });
  }
  rod(v3(0, -.04, -.33), v3(0, -.12, -.34), .005, dark);
  mesh(new THREE.CylinderGeometry(.022, .022, .016, 14), dark, 0, -.125, -.34, { rz: Math.PI / 2 });
  rbox(.4, .01, .09, body, 0, .012, .37, .004);                      // tailplane
  const fin = rbox(.012, .14, .11, body, 0, .085, .385, .004); fin.rotation.x = -.38;
  rbox(.014, .05, .06, stripe, 0, .14, .42, .004).rotation.x = -.38;
  mesh(new THREE.ConeGeometry(.026, .055, 16), dark, 0, 0, -.455, { rx: -Math.PI / 2 });   // spinner
  PROP = new THREE.Group(); AC.add(PROP); PROP.position.set(0, 0, -.44);
  PARENT = PROP;
  rbox(.32, .022, .006, dark, 0, 0, 0, .003);
  const disc = mesh(new THREE.CircleGeometry(.17, 32), new THREE.MeshBasicMaterial({ color: 0x9AA4B0, transparent: true, opacity: .12, depthWrite: false, side: THREE.DoubleSide }), 0, 0, -.004);
  PARENT = AC;
  // the ghost: every part as a faint fill and its edges
  AC.updateMatrixWorld(true);
  AC.traverse((o) => {
    if (!o.isMesh || o === disc) return;
    const m = new THREE.Matrix4().copy(AC.matrixWorld).invert().multiply(o.matrixWorld);
    const g = o.geometry.clone().applyMatrix4(m);
    const f = new THREE.Mesh(g, GHOSTMAT); f.renderOrder = 900; GHOST.add(f);
    const e = new THREE.LineSegments(new THREE.EdgesGeometry(g, 28), GHOSTLINE); e.renderOrder = 901; GHOST.add(e);
  });
  PARENT = scene;
}
const ACMATS = [...new Set((() => { const a = []; AC.traverse((o) => { if (o.isMesh && o.material !== GHOSTMAT) a.push(o.material); }); return a; })())].filter((m) => !m.transparent);
for (const m of ACMATS) m.transparent = true;
// nav lights: red left tip, green right tip, white tail; a red beacon on the fin; white strobes on the tips
const NAV = {
  red: glowSprite(0xFF3B30, .22, AC), green: glowSprite(0x35FF7A, .22, AC), tail: glowSprite(0xFFFFFF, .16, AC),
  bcn: glowSprite(0xFF2A1F, .3, AC), sL: glowSprite(0xFFFFFF, .42, AC), sR: glowSprite(0xFFFFFF, .42, AC),
};
NAV.red.position.set(-.565, .09, -.12); NAV.green.position.set(.565, .09, -.12); NAV.tail.position.set(0, .02, .44);
NAV.bcn.position.set(0, .165, .44); NAV.sL.position.set(-.565, .09, -.1); NAV.sR.position.set(.565, .09, -.1);
for (const k in NAV) NAV[k].renderOrder = 5;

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
  AC.visible = vis > .001;
  for (const m of ACMATS) m.opacity = vis;
  // lights fade inside the cloud (scatter), the beacon and strobes blink
  const o = lightO === undefined ? clamp(1 - occ(p) * 1.25) : lightO;
  const bl = (ph, per, w) => { const x = ((t + ph) % per) / per; return x < w ? 1 : 0; };
  NAV.red.material.opacity = NAV.green.material.opacity = NAV.tail.material.opacity = .95 * o * vis;
  NAV.bcn.material.opacity = bl(.1, 1.1, .12) * o * vis;
  const st = (bl(0, 1.4, .04) + bl(.12, 1.4, .04)) * o * vis;
  NAV.sL.material.opacity = NAV.sR.material.opacity = st;
  GHOST.position.copy(AC.position); GHOST.rotation.copy(AC.rotation);
  GHOST.visible = ghostA > .001;
  GHOSTMAT.opacity = .5 * ghostA; GHOSTLINE.opacity = .95 * ghostA;
  return o;
}
