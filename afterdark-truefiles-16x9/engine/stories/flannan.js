// ================================================================ TRUE FILE 08: THE VANISHING KEEPERS (the Flannan Isles lighthouse, 1900)
// Sets, far apart in one world and shown one at a time: Eilean Mor at the origin (cliffs, the east and west landings, the
// lighthouse and its walled yard, the chapel ruin, the other Hunters around it), the ships and the 1995 platform placed per
// shot; the keepers' kitchen (x 400, z -3000), the lantern room (x 800, z -3000), the map desk (x 0, z -3000), the poet's
// study (x -800, z -3000) and the Breasclete pier (x -1500).

const PV = new THREE.Vector3(), RV = new THREE.Vector3(), UPV = new THREE.Vector3(0, 1, 0);
const F2 = (w, p) => (PORT ? p : w);
const HULL_M = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: .62, metalness: 0 });
function tone3(geo, cuts, cols) {
  const p = geo.attributes.position, c = new Float32Array(p.count * 3), C3 = cols.map((x) => new THREE.Color(x));
  for (let i = 0; i < p.count; i++) { let k = cuts.findIndex((q) => p.getY(i) > q); if (k < 0) k = cuts.length; c[i * 3] = C3[k].r; c[i * 3 + 1] = C3[k].g; c[i * 3 + 2] = C3[k].b; }
  geo.setAttribute("color", new THREE.BufferAttribute(c, 3)); return geo;
}
function rod(a, b, r, c, parent, cast = false) {
  const dx = b[0] - a[0], dy = b[1] - a[1], dz = b[2] - a[2], L = Math.hypot(dx, dy, dz);
  const o = new THREE.Mesh(GEO[`rod${r}`] ??= new THREE.CylinderGeometry(r, r, 1, 6), pm(c, { roughness: .8 })); o.scale.y = Math.max(.001, L);
  o.position.set((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, (a[2] + b[2]) / 2); o.quaternion.setFromUnitVectors(UPV, RV.set(dx, dy, dz).normalize());
  o.castShadow = cast; parent.add(o); return o;
}
function rodTo(o, a, b) {
  const dx = b[0] - a[0], dy = b[1] - a[1], dz = b[2] - a[2], L = Math.hypot(dx, dy, dz); o.scale.y = Math.max(.001, L);
  o.position.set((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, (a[2] + b[2]) / 2); o.quaternion.setFromUnitVectors(UPV, RV.set(dx, dy, dz).normalize());
}
const lateM = (key, o = {}) => { const m = new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: .8, ...o }); LATE.push([m, key]); return m; };
function sunGlow(dir, c, k = 1) { skyU.uGlowD.value.set(...dir); skyU.uGlowC.value.set(c); skyU.uGlow.value = k; }
function densify(pts, step) { const o = []; for (let i = 0; i < pts.length; i++) { const a = pts[i], b = pts[(i + 1) % pts.length], n = Math.max(1, Math.ceil(Math.hypot(b[0] - a[0], b[1] - a[1]) / step)); for (let k = 0; k < n; k++) o.push([lerp(a[0], b[0], k / n), lerp(a[1], b[1], k / n)]); } return o; }
const flameM = new THREE.MeshBasicMaterial({ color: 0xffb040, transparent: true, opacity: .9, depthWrite: false, blending: THREE.AdditiveBlending });
const flameM2 = new THREE.MeshBasicMaterial({ color: 0xff5a1a, transparent: true, opacity: .85, depthWrite: false, blending: THREE.AdditiveBlending });
const puffM = (c, o) => new THREE.MeshStandardMaterial({ color: c, roughness: 1, flatShading: true, transparent: true, opacity: o, depthWrite: false });

// ---------------------------------------------------------------- the sea: one wave mesh (shaded in facets), anchored per shot
const SEA_U = { uT: { value: 0 }, uAmp: { value: .6 }, uFoam: { value: .5 } };
const seaM = new THREE.MeshStandardMaterial({ color: 0x2a6a8c, roughness: .32, metalness: .08, flatShading: true });
seaM.onBeforeCompile = (s) => {
  Object.assign(s.uniforms, SEA_U);
  const WV = `float wv(vec2 p, float t){ return sin(p.x*.071 + t*.9)*.55 + sin(p.y*.083 - t*.7 + 1.3)*.45 + sin((p.x+p.y)*.19 + t*1.7)*.22 + sin((p.x-p.y*.6)*.37 - t*2.3)*.12 + sin(p.x*.61 + p.y*.53 + t*3.1)*.06; }`;
  s.vertexShader = "uniform float uT, uAmp; varying float vH;\n" + WV + "\n" + s.vertexShader.replace("#include <begin_vertex>",
    "#include <begin_vertex>\n vec4 wp0 = modelMatrix * vec4(position, 1.); float hh = wv(wp0.xz, uT); vH = hh / 1.4; transformed.z += hh * uAmp;");
  s.fragmentShader = "uniform float uFoam; varying float vH;\n" + s.fragmentShader.replace("#include <color_fragment>",
    "#include <color_fragment>\n diffuseColor.rgb = mix(diffuseColor.rgb * (.82 + .3 * vH), vec3(.86, .9, .93), smoothstep(.62, .95, vH) * uFoam);");
};
const seaGeo = new THREE.PlaneGeometry(2, 2, 210, 210);
{ const p = seaGeo.attributes.position, f = (v) => 1300 * (.12 * v + .88 * v * v * v); for (let i = 0; i < p.count; i++) p.setXY(i, f(p.getX(i)), f(p.getY(i))); }
const SEA_W = new THREE.Mesh(seaGeo, seaM); SEA_W.rotation.x = -Math.PI / 2; SEA_W.receiveShadow = true; SEA_W.frustumCulled = false; scene.add(SEA_W);
function seaOn(c, amp, ax, az, o = {}) { SEA_W.visible = true; seaM.color.set(c); SEA_U.uAmp.value = amp; SEA_U.uT.value = NOW * (o.speed ?? 1); SEA_U.uFoam.value = o.foam ?? .45; SEA_W.position.set(ax ?? camera.position.x, o.y ?? 0, az ?? camera.position.z); }
const SKYG = grp(WORLD);
const CL_DAY = cloudField(SKYG, 60, [-900, 900], [96, 130], [-900, 900], 16, 0xe8ecf0, 3);
const CL_GREY = cloudField(SKYG, 70, [-900, 900], [70, 105], [-900, 900], 19, 0x8a929c, 11);
const CL_STORM = cloudField(SKYG, 80, [-900, 900], [60, 95], [-900, 900], 22, 0x3a4048, 17);
const CL_DUSK = cloudField(SKYG, 60, [-900, 900], [80, 120], [-900, 900], 18, 0x7a5a6a, 23);
const CL_SETS = [CL_DAY, CL_GREY, CL_STORM, CL_DUSK];

// ---------------------------------------------------------------- Eilean Mor: a height field (grass on top, cliffs all round, two stair landings)
const IA = 62, IB = 40, TOPY = 30, LH = [10, -4], PLAT = 35.2;          // half-lengths, cliff-top height, the lighthouse spot, the yard's level
const angd = (a, b) => { let d = a - b; while (d > Math.PI) d -= 2 * Math.PI; while (d < -Math.PI) d += 2 * Math.PI; return d; };
function IH(x, z) {
  const qx = x / IA, qz = z / IB, th = Math.atan2(qz, qx);
  const n = 1 + .07 * Math.sin(3 * th + 1) + .05 * Math.sin(5 * th + 2) + .03 * Math.sin(9 * th + .5), q = Math.hypot(qx, qz) / n;
  const band = .07 + .55 * Math.exp(-((angd(th, -.05) / .13) ** 2)) + .45 * Math.exp(-((angd(th, -Math.PI + .075) / .12) ** 2));
  const top = TOPY + 6 * (1 - Math.min(1, q) ** 2) + .7 * Math.sin(x * .21 + 1) * Math.sin(z * .27) + .4 * Math.sin(x * .53 + z * .41);
  let y;
  if (q < 1) y = top; else if (q < 1 + band) { const k = (q - 1) / band; y = lerp(top, -8, band > .2 ? k : sm(k) * .7 + k * .3); } else y = -8;
  const dx = Math.max(0, Math.abs(x - LH[0] - 1) - 15), dz = Math.max(0, Math.abs(z - LH[1]) - 11), dd = Math.hypot(dx, dz);   // the level yard
  if (dd < 6) y = lerp(PLAT, y, sm(dd / 6));
  return y;
}
const ISLE = grp(WORLD);
{
  const g = new THREE.PlaneGeometry(250, 150, 250, 150); g.rotateX(-Math.PI / 2);
  const p = g.attributes.position, col = new Float32Array(p.count * 3), cc = new THREE.Color();
  for (let i = 0; i < p.count; i++) {
    const x = p.getX(i), z = p.getZ(i), y = IH(x, z); p.setY(i, y);
    const s = Math.abs(IH(x + .8, z) - IH(x - .8, z)) + Math.abs(IH(x, z + .8) - IH(x, z - .8));
    if (y < 1) cc.set(0x2e3030); else if (s > 2.2) cc.set(y > 14 ? 0x6e6c66 : 0x58565a); else cc.set(hash(i * .7) > .5 ? 0x5e8a46 : 0x557e40);
    if (s > 2.2 && hash(i * 1.3) > .7) cc.multiplyScalar(.86);
    col[i * 3] = cc.r; col[i * 3 + 1] = cc.g; col[i * 3 + 2] = cc.b;
  }
  g.setAttribute("color", new THREE.BufferAttribute(col, 3)); const g2 = g.toNonIndexed(); g2.computeVertexNormals();
  const m = new THREE.Mesh(g2, new THREE.MeshStandardMaterial({ vertexColors: true, roughness: .95, flatShading: true })); m.receiveShadow = m.castShadow = true; m.frustumCulled = false; ISLE.add(m);
}
function edgeX(z, dir, yv) { for (let k = 0; k < 1200; k++) { const x = dir * (120 - k * .1); if (IH(x, z) >= yv) return x; } return 0; }
// the east landing: a concrete pier at the water, steps and the tram rails up the slope, a track to the yard gate
const EZ = -2, EX0 = edgeX(EZ, 1, 2.2), EX1 = edgeX(EZ, 1, TOPY - .5);
const EPATH = []; for (let x = EX0 + .4; x >= EX1 - 1; x -= .55) EPATH.push([x, EZ]);
const STEPS = grp(ISLE);
{ const pier = rb(9, 3.2, 6, .1, 0x9a968c, EX0 + 3.6, .9, EZ - .6, STEPS); pier.castShadow = true; bx(2.4, .9, 1.2, 0x8a867c, EX0 + 6.4, 2.9, EZ - 2.9, STEPS);
  for (const [x] of EPATH) { const y = IH(x, EZ); bx(.6, .3, 1.8, 0xa8a49a, x, y + .08, EZ, STEPS); }
  for (let i = 0; i < EPATH.length - 1; i += 3) { const [x] = EPATH[i]; const y = IH(x, EZ); cyl(.05, .05, 1.0, 0x2a2a2a, x, y + .55, EZ + .95, 5, STEPS); }
  for (let i = 0; i + 3 < EPATH.length; i += 3) { const a = EPATH[i][0], b = EPATH[i + 3][0]; rod([a, IH(a, EZ) + 1.05, EZ + .95], [b, IH(b, EZ) + 1.05, EZ + .95], .04, 0x2a2a2a, STEPS); }
  for (const s of [-1, 1]) for (let i = 0; i + 1 < EPATH.length; i++) { const a = EPATH[i][0], b = EPATH[i + 1][0]; rod([a, IH(a, EZ - 1.7 + s * .4) + .12, EZ - 1.7 + s * .4], [b, IH(b, EZ - 1.7 + s * .4) + .12, EZ - 1.7 + s * .4], .05, 0x4a4440, STEPS); }
  for (let x = EX1 - 1; x > LH[0] + 15.8; x -= 1.2) bx(1.8, .08, 1.3, 0x9a9488, x, IH(x, EZ) + .03, EZ, STEPS, false);
}
// the west landing: steps down the far slope to a ledge with a crane, the cleft where the rope box was kept, iron railings
const WZ = -3, WX0 = edgeX(WZ, -1, 7), WX1 = edgeX(WZ, -1, TOPY - .5);
const WPATH = []; for (let x = WX1 + 1; x >= WX0 - .4; x -= .55) WPATH.push([x, WZ]);
const WEST = grp(ISLE);
const LEDGE_Y = 6.6, LEDGE = [WX0 - 3.4, WZ];
{ rb(8, 9, 7, .2, 0x8a867c, LEDGE[0], LEDGE_Y - 4.5, WZ, WEST);
  for (const [x] of WPATH) { const y = IH(x, WZ); if (y > LEDGE_Y - .2) bx(.6, .3, 1.7, 0xa8a49a, x, y + .08, WZ, WEST); }
  const CR = grp(WEST, LEDGE[0] - 1.6, LEDGE_Y, WZ - 2); rod([0, 0, 0], [0, 5.6, 0], .16, 0x3a3a3a, CR, true); rod([0, 4.8, 0], [-3.4, 6.2, 0], .12, 0x3a3a3a, CR, true); rod([-3.4, 6.2, 0], [-3.4, 3.2, 0], .025, 0x2a2018, CR);
}
const RAILS = [], RAILB = [];                      // the railings by the top of the west steps: straight, and bent (shown by the investigation)
for (let i = 0; i < 6; i++) { const x = WX1 + 4 - i * 1.4, y = IH(x, WZ + 1.2); RAILS.push(cyl(.05, .05, 1.1, 0x2a2a2a, x, y + .55, WZ + 1.2, 5, WEST));
  const b = rod([0, 0, 0], [.7 + hash(i) * .5, .45, (hash(i * 3) - .5) * .5], .05, 0x2a2a2a, WEST); b.position.set(x + .3, y + .25, WZ + 1.2); b.visible = false; RAILB.push(b); }
const RAILT = rod([WX1 + 4, IH(WX1 + 4, WZ + 1.2) + 1.1, WZ + 1.2], [WX1 - 3, IH(WX1 - 3, WZ + 1.2) + 1.1, WZ + 1.2], .04, 0x2a2a2a, WEST);
const CLEFT_P = (() => { for (let x = WX0; x < 0; x += .2) if (IH(x, WZ + 5) > 12.5) return [x - .2, 12.5, WZ + 5]; return [WX0 + 4, 12.5, WZ + 5]; })();
const CLEFT = grp(WEST, ...CLEFT_P); bx(1.6, 1.9, 1.6, 0x141414, -.2, .2, 0, CLEFT, false); bx(2.6, .4, 2.2, 0x58565a, -.3, -.9, 0, CLEFT);
const ROPEBOX = grp(CLEFT, -.6, -.4, 0); rb(1.2, .7, .9, .05, 0x7a5a36, 0, 0, 0, ROPEBOX); for (let i = 0; i < 3; i++) { const r = new THREE.Mesh(new THREE.TorusGeometry(.24, .07, 5, 10), pm(0xc8b890)); r.position.set(-.3 + i * .3, .4, 0); r.rotation.x = Math.PI / 2; ROPEBOX.add(r); }
const ROPES = grp(WEST); for (let i = 0; i < 8; i++) { const x = LEDGE[0] + (hash(i) - .5) * 5, z = WZ + (hash(i * 3) - .5) * 4; rod([x, LEDGE_Y + .05, z], [x + (hash(i * 5) - .5) * 3, LEDGE_Y + .05, z + (hash(i * 7) - .5) * 3], .06, 0xc8b890, ROPES); } ROPES.visible = false;
const BIGROCK = rb(2.6, 1.8, 2.2, .5, 0x6a6862, LEDGE[0] + 2, LEDGE_Y + .9, WZ + 2.2, WEST); BIGROCK.material = fm(0x6a6862);
const TURF = grp(WEST); for (let i = 0; i < 5; i++) { const x = WX1 + 2 + hash(i) * 4, z = WZ - 4 + hash(i * 3) * 3; const y = IH(x, z); const c = rb(1.4, .3, 1.0, .1, 0x3a2a1a, x, y + .05, z, TURF); c.rotation.y = hash(i * 9) * 3; } TURF.visible = false;

// ---------------------------------------------------------------- the lighthouse: a white tower, the lantern, the keepers' house, the walled yard
const LHX = LH[0], LHZ = LH[1], TOWER_H = 17;
const LIGHT = grp(ISLE, LHX, PLAT, LHZ);
{ cyl(2.0, 2.4, TOWER_H, 0xf2efe6, 0, TOWER_H / 2, 0, 18, LIGHT); for (const y of [4, 8.5, 13]) bx(.5, .9, .12, 0x2a2e34, 0, y, 2.22 - y * .022, LIGHT, false);
  cyl(2.6, 2.4, .35, 0x2a2e34, 0, TOWER_H + .1, 0, 18, LIGHT); for (let i = 0; i < 18; i++) { const a = i / 18 * Math.PI * 2; cyl(.03, .03, .9, 0x2a2e34, Math.cos(a) * 2.5, TOWER_H + .7, Math.sin(a) * 2.5, 4, LIGHT, false); }
  const ring = new THREE.Mesh(new THREE.TorusGeometry(2.5, .04, 4, 30), pm(0x2a2e34)); ring.rotation.x = Math.PI / 2; ring.position.y = TOWER_H + 1.15; LIGHT.add(ring);
  cyl(1.6, 1.6, .7, 0x2a2e34, 0, TOWER_H + .55, 0, 16, LIGHT);
  for (let i = 0; i < 12; i++) { const a = i / 12 * Math.PI * 2; bx(.08, 2.4, .08, 0x2a2e34, Math.cos(a) * 1.55, TOWER_H + 2.1, Math.sin(a) * 1.55, LIGHT, false); }
  const dome = new THREE.Mesh(new THREE.SphereGeometry(1.75, 16, 8, 0, 6.3, 0, 1.6), pm(0x3a3e44)); dome.position.y = TOWER_H + 3.3; LIGHT.add(dome); cyl(.12, .2, .8, 0x2a2e34, 0, TOWER_H + 5.2, 0, 8, LIGHT);
}
const LGLASS = new THREE.Mesh(new THREE.CylinderGeometry(1.52, 1.52, 2.4, 16, 1, true), new THREE.MeshStandardMaterial({ color: 0x9ab4c4, transparent: true, opacity: .35, roughness: .1, side: DS, depthWrite: false })); LGLASS.position.y = TOWER_H + 2.1; LIGHT.add(LGLASS);
const LAMPM = em(0xfff0c0, 0); const LCORE = new THREE.Mesh(new THREE.CylinderGeometry(.6, .6, 1.4, 10), LAMPM); LCORE.position.y = TOWER_H + 2.0; LIGHT.add(LCORE);
const BEAM = grp(LIGHT, 0, TOWER_H + 2.0, 0); const beamM = new THREE.MeshBasicMaterial({ color: 0xfff0c8, transparent: true, opacity: .16, depthWrite: false, blending: THREE.AdditiveBlending, side: DS, fog: false });
for (const s of [-1, 1]) { const c = new THREE.Mesh(new THREE.ConeGeometry(6, 140, 20, 1, true), beamM); c.rotation.z = s * Math.PI / 2; c.position.x = s * 70; BEAM.add(c); } BEAM.visible = false;
const HOUSE = grp(LIGHT, -9.5, 0, .5);
{ rb(13, 4.2, 7.4, .08, 0xf2efe6, 0, 2.1, 0, HOUSE); const roof = new THREE.Mesh(new THREE.CylinderGeometry(4.4, 4.4, 13.6, 3, 1), pm(0x4a4e56)); roof.rotation.z = Math.PI / 2; roof.scale.set(1, 1, .56); roof.position.y = 5.2; HOUSE.add(roof);
  for (const x of [-5.2, 5.2]) rb(1.0, 2.0, 1.2, .05, 0xe8e4da, x, 7.0, 0, HOUSE);
  for (const x of [-4.4, -1.4, 1.6]) for (const s of [-1, 1]) { const w = bx(1.1, 1.3, .08, 0x1e242c, x, 2.4, s * 3.72, HOUSE, false); w.userData.win = 1; }
}
const HWIN = []; HOUSE.traverse((m) => { if (m.userData.win) { m.material = em(0xffc070, 0); HWIN.push(m); } });
bx(1.2, 2.2, .02, 0x0a0a0a, 4.4, 1.1, 3.71, HOUSE, false); const HDOOR = grp(HOUSE, 4.4, 0, 3.72); bx(1.3, 2.3, .1, 0x2e4a3a, 0, 1.15, 0, HDOOR);
const YARD = grp(LIGHT); const GATE = grp(YARD, 15.5, 0, 2);
{ const wall = (x0, z0, x1, z1) => { const L = Math.hypot(x1 - x0, z1 - z0); const w = bx(L, 1.4, .5, 0xe8e4da, (x0 + x1) / 2, .7, (z0 + z1) / 2, YARD); w.rotation.y = -Math.atan2(z1 - z0, x1 - x0); bx(L + .1, .14, .66, 0xd0ccc2, (x0 + x1) / 2, 1.45, (z0 + z1) / 2, YARD).rotation.y = w.rotation.y; };
  wall(-17.5, -9, 15.5, -9); wall(-17.5, 10, -14, 10); wall(-11.4, 10, 15.5, 10); wall(-17.5, -9, -17.5, 10); wall(15.5, -9, 15.5, .6); wall(15.5, 3.4, 15.5, 10);
  for (const z of [.5, 3.5]) rb(.7, 2.0, .7, .05, 0xd8d4ca, 15.5, 1.0, z, YARD); for (const x of [-14.1, -11.3]) rb(.7, 2.0, .7, .05, 0xd8d4ca, x, 1.0, 10, YARD); }
const GL = grp(GATE, 0, 0, -1.3); bx(.1, 1.4, 1.3, 0x2e4a3a, 0, .8, .65, GL); const GR = grp(GATE, 0, 0, 1.3); bx(.1, 1.4, 1.3, 0x2e4a3a, 0, .8, -.65, GR);
const FLAGP = grp(LIGHT, 18.5, 0, -2.5); cyl(.08, .1, 9, 0xe8e4da, 0, 4.5, 0, 6, FLAGP); const FLAG = grp(FLAGP, 0, 8.3, 0); plane(2.0, 1.2, lateM("sigflag", { side: DS }), 1.0, 0, 0, 0, 0, FLAG).castShadow = false; FLAG.visible = false;
const LHW = (x, y, z) => [LHX + x, PLAT + y, LHZ + z];
// the chapel ruin, sheep, the other Hunters
const CHAPEL = grp(ISLE, -24, 0, 12); { const y = IH(-24, 12); CHAPEL.position.y = y; const st = fm(0x7a766c);
  for (const [w, d, x, z] of [[4.4, .6, 0, -1.6], [.6, 3.8, -1.9, 0], [.6, 3.8, 1.9, 0], [1.4, .6, -1.4, 1.6], [1.4, .6, 1.4, 1.6]]) { const b = new THREE.Mesh(new THREE.BoxGeometry(w, 2.2, d), st); b.position.set(x, 1.0, z); b.castShadow = b.receiveShadow = true; CHAPEL.add(b); } }
const SHEEP = []; for (let i = 0; i < 9; i++) { const g = grp(ISLE); rb(1.3, .8, .8, .3, 0xeeeae0, 0, .75, 0, g); rb(.4, .4, .5, .1, 0x2a2622, .75, .95, 0, g); for (const [x, z] of [[-.4, -.25], [.4, -.25], [-.4, .25], [.4, .25]]) bx(.14, .45, .14, 0x2a2622, x, .22, z, g);
  const x = -44 + hash(i) * 30, z = -14 + hash(i * 3) * 30; g.position.set(x, IH(x, z), z); g.rotation.y = hash(i * 7) * 6; g.userData.p = [x, z]; SHEEP.push(g); }
const HUNTERS = grp(WORLD); { const m = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: .95, flatShading: true });
  for (const [x, z, sx, sy, sz] of [[-170, 60, 34, 22, 24], [-120, -150, 26, 16, 20], [140, -120, 30, 20, 22], [210, 70, 22, 13, 16], [-240, -40, 18, 14, 14], [60, 190, 28, 15, 20]]) {
    const g = new THREE.IcosahedronGeometry(1, 2); { const p = g.attributes.position; for (let i = 0; i < p.count; i++) { const y = p.getY(i); p.setY(i, y > .2 ? .2 + (y - .2) * .5 + .45 : y); } }
    g.scale(sx, sy, sz); tone3(g, [sy * .55, 2], [0x557e40, 0x66645e, 0x3a3a38]); const o = new THREE.Mesh(g, m); o.position.set(x, -4, z); o.castShadow = true; HUNTERS.add(o); } }
// the surf round the foot of the cliffs
const SURF_N = 70, SURF = new THREE.InstancedMesh(GEO.ico1 ??= new THREE.IcosahedronGeometry(1, 1), new THREE.MeshStandardMaterial({ color: 0xf2f6f8, roughness: 1, transparent: true, opacity: .7, flatShading: true }), SURF_N); SURF.frustumCulled = false; ISLE.add(SURF);
const SURF_P = []; for (let i = 0; i < SURF_N; i++) { const a = i / SURF_N * Math.PI * 2; let r = 1.0; for (let k = 0; k < 60; k++) { if (IH(Math.cos(a) * IA * r, Math.sin(a) * IB * r) < -1) break; r += .01; } SURF_P.push([Math.cos(a) * IA * r, Math.sin(a) * IB * r]); }
const PQ = new THREE.Quaternion(), PP2 = new THREE.Vector3(), SC2 = new THREE.Vector3(), M42 = new THREE.Matrix4();
function surf(t, k = 1) { for (let i = 0; i < SURF_N; i++) { const ph = (t * .45 + hash(i * 3.1)) % 1, s = (.5 + 1.3 * Math.sin(ph * Math.PI)) * k * (.7 + .6 * hash(i * 1.7)), [x, z] = SURF_P[i];
  M42.compose(PP2.set(x, -.4 + ph * 1.6 * k, z), PQ.set(0, 0, 0, 1), SC2.set(s * 1.6, s * (.35 + ph * .5), s * 1.6)); SURF.setMatrixAt(i, M42); } SURF.instanceMatrix.needsUpdate = true; }
// spray thrown up the cliff (storm shots): puffs rising and fading
const SPRAY = [0, 1, 2, 3, 4, 5, 6, 7, 8, 9].map((i) => { const s = new THREE.Mesh(GEO.ico1, new THREE.MeshBasicMaterial({ color: 0xd4dce0, transparent: true, opacity: .5, depthWrite: false })); s.visible = false; WORLD.add(s); return s; });
function spray(t, pts, k = 1) { SPRAY.forEach((s, i) => { const [x, z] = pts[i % pts.length], ph = (t * .35 + hash(i * 7.7)) % 1; s.visible = true; s.position.set(x + (hash(i) - .5) * 10, 1 + ph * 9 * k, z + (hash(i * 3) - .5) * 9); s.scale.setScalar((.8 + ph * 3) * k); s.material.opacity = .5 * (1 - ph) ** 1.5; }); }

// ---------------------------------------------------------------- the steamers (bow +z): the relief ship Hesperus and the Archtor. Deck at y 2.52.
const hw = (z, y) => 3.7 * (1 - .92 * clamp((z - 3) / 13.4) ** 1.7) * (1 - .3 * clamp((-z - 5) / 9.4)) * (.46 + .54 * clamp((y + 1.7) / 4.2));
const DECK_Y = 2.52;
const plankTex = pix(256, 256, (g, w, h) => { g.fillStyle = "#b89a72"; g.fillRect(0, 0, w, h); for (let x = 0; x < w; x += 21) { g.fillStyle = `rgba(60,40,20,${.1 + hash(x) * .12})`; g.fillRect(x, 0, w / 12, h); g.fillStyle = "rgba(40,26,14,.55)"; g.fillRect(x, 0, 2, h); } for (let k = 0; k < 40; k++) { g.fillStyle = "rgba(40,26,14,.35)"; g.fillRect(hash(k) * w, hash(k * 3) * h, 2, 10); } });
const SMOKE_M = puffM(0x6a6a6e, .55);
function makeSteamer(o = {}) {
  const g = grp(WORLD), body = grp(g), C = o.col;
  const sh = new THREE.Shape(densify([[-14.3, 2.5], [-14.1, .7], [-12.8, -1.1], [-9.5, -1.7], [8, -1.7], [12.6, -.7], [15.2, 1.2], [16.5, 3.4], [15.1, 3.0], [13, 2.55], [0, 2.5], [-12, 2.5]], .8).map(([a, b]) => new THREE.Vector2(a, b)));
  const geo = new THREE.ExtrudeGeometry(sh, { depth: 2, steps: 5, bevelEnabled: false }); geo.translate(0, 0, -1);
  { const p = geo.attributes.position; for (let i = 0; i < p.count; i++) { const a = p.getX(i), b = p.getY(i), e = p.getZ(i); p.setXYZ(i, -e * hw(a, b), b, a); } geo.computeVertexNormals(); }
  tone3(geo, [.15], [C.hull, C.boot]);
  const hull = new THREE.Mesh(geo, HULL_M); hull.castShadow = hull.receiveShadow = true; body.add(hull);
  const deckM = new THREE.MeshStandardMaterial({ map: rep(plankTex, 1, 3), roughness: .8 });
  for (const [z0, z1] of [[-14, -10], [-10, -6], [-6, -2], [-2, 2], [2, 6], [6, 10], [10, 13.4]]) { const zc = (z0 + z1) / 2; const d = new THREE.Mesh(new THREE.BoxGeometry(2 * hw(zc, 2.5) - .25, .06, z1 - z0), deckM); d.position.set(0, DECK_Y, zc); d.receiveShadow = true; body.add(d); }
  for (const s of [-1, 1]) for (let z = -14; z < 14.8; z += 1.2) { const x0 = s * (hw(z, 2.5) - .07), x1 = s * (hw(z + 1.2, 2.5) - .07), a = Math.atan2(x1 - x0, 1.2);
    bx(.14, .7, 1.24, C.hull, (x0 + x1) / 2, 2.86, z + .6, body).rotation.y = a; bx(.24, .08, 1.26, C.rail, (x0 + x1) / 2, 3.24, z + .6, body).rotation.y = a; }
  bx(2 * hw(-14.2, 2.5) - .05, .7, .14, C.hull, 0, 2.86, -14.2, body);
  rb(5.0, 2.2, 4.4, .08, C.house, 0, DECK_Y + 1.1, 2.2, body); bx(6.4, .14, 3.4, C.rail, 0, DECK_Y + 2.27, 2.6, body);
  const WH = rb(2.8, 1.7, 2.0, .08, C.house, 0, DECK_Y + 3.15, 3.0, body);
  const win = []; for (const x of [-.8, 0, .8]) { const w = bx(.55, .5, .06, 0, x, DECK_Y + 3.4, 4.02, body, false); w.material = em(0xffd08a, 0); win.push(w); }
  for (const s of [-1, 1]) rod([s * 3.1, DECK_Y + 2.3, 1.0], [s * 3.1, DECK_Y + 3.3, 1.0], .04, C.rail, body);
  cyl(.95, .95, 5.6, C.funnel, 0, DECK_Y + 2.8, -2.4, 14, body); cyl(.97, .97, 1.0, C.ftop, 0, DECK_Y + 5.2, -2.4, 14, body);
  const WHIS = cyl(.12, .12, .55, 0xc8a040, 0, DECK_Y + 4.5, -1.35, 8, body);
  rb(4.0, 1.8, 5.4, .08, C.house, 0, DECK_Y + .9, -8.4, body);
  for (const s of [-1, 1]) { const lb = rb(1.1, .6, 3.6, .25, 0xf2efe6, s * 2.9, DECK_Y + 2.0, -5.2, body); lb.castShadow = true; for (const z of [-6.6, -3.8]) rod([s * 2.5, DECK_Y, z], [s * 3.0, DECK_Y + 2.8, z], .05, C.rail, body); }
  cyl(.16, .22, 15, 0x5a3a22, 0, DECK_Y + 7.5, 10, 8, body); cyl(.14, .2, 13, 0x5a3a22, 0, DECK_Y + 6.5, -11, 8, body);
  rod([0, DECK_Y + 14.5, 10], [0, 3.4, 16.2], .03, 0x2a2018, body); rod([0, DECK_Y + 14.5, 10], [0, DECK_Y + 12.5, -11], .03, 0x2a2018, body); rod([0, DECK_Y + 12.5, -11], [0, 3.3, -14.1], .03, 0x2a2018, body);
  for (const s of [-1, 1]) { rod([s * .2, DECK_Y + 13, 10], [s * hw(8, 2.5), 3.2, 8], .025, 0x2a2018, body); rod([s * .2, DECK_Y + 11, -11], [s * hw(-11, 2.5), 3.2, -11], .025, 0x2a2018, body); }
  const mlant = rb(.3, .4, .3, .06, 0, 0, DECK_Y + 11.2, 10.25, body, false); mlant.material = em(0xfff0c8, 0);
  const smoke = [0, 1, 2, 3, 4, 5, 6].map(() => { const s = new THREE.Mesh(GEO.ico1, SMOKE_M); s.frustumCulled = false; g.add(s); return s; });
  const steam = new THREE.Mesh(GEO.ico1, puffM(0xffffff, .8)); steam.visible = false; g.add(steam);
  g.visible = false; g.traverse((m) => { if (m.isMesh) m.frustumCulled = false; });
  return { g, body, win, mlant, smoke, steam, WHIS, WH };
}
const HESP = makeSteamer({ col: { hull: 0x1a1c20, boot: 0x8a2a22, rail: 0x8a6a48, house: 0xf0ece2, funnel: 0xc8a060, ftop: 0x1a1a1a } });
const ARCH = makeSteamer({ col: { hull: 0x22201e, boot: 0x6a2a22, rail: 0x6a5a48, house: 0x8a7a62, funnel: 0x1a1a1a, ftop: 0xa83a2a } });
const SHIPS = [HESP, ARCH];
function poseSteam(S, x, z, ry, t, o = {}) {
  const r = o.rock ?? 1; S.g.visible = true; S.g.position.set(x, (o.y ?? -.3) + Math.sin(t * .9 + x) * .16 * r, z); S.g.rotation.set(0, ry, 0);
  S.body.rotation.set(Math.sin(t * .7 + z) * .03 * r + (o.pitch ?? 0), 0, Math.sin(t * .55 + x) * .04 * r, "YXZ");
  const n = o.night ?? 0; S.win.forEach((w) => (w.material.emissiveIntensity = n * 2)); S.mlant.material.emissiveIntensity = n * 4;
  S.g.updateMatrixWorld(true);
  const fun = S.body.localToWorld(PV.set(0, DECK_Y + 5.8, -2.4)).clone(), wind = o.wind ?? [-1, 0];
  S.smoke.forEach((s, i) => { const ph = (t * .32 + i / S.smoke.length) % 1; s.visible = (o.smoke ?? 1) > 0; s.position.set(fun.x + wind[0] * ph * 14, fun.y + ph * 5, fun.z + wind[1] * ph * 14); S.g.worldToLocal(s.position); s.scale.setScalar((.5 + ph * 1.9) * (o.smoke ?? 1)); });
  S.steam.visible = !!o.steam; if (o.steam) { const w = S.body.localToWorld(PV.set(0, DECK_Y + 5.0, -1.3)).clone(); S.g.worldToLocal(w); S.steam.position.copy(w).add(new THREE.Vector3(0, o.steam * 1.4, 0)); S.steam.scale.set(.18 + o.steam * .3, .22 + o.steam * .5, .18 + o.steam * .3); S.steam.material.opacity = .55 * (1 - o.steam * .7); }
}
const SW = (S, x, y, z) => S.body.localToWorld(PV.set(x, y, z)).toArray();
function onDeck(F, S, lx, lz, lry, t, o = {}) { const p = SW(S, lx, (o.ly ?? DECK_Y) + .03, lz); standB(F, p[0], p[2], S.g.rotation.y + lry, t, { abs: true, y: p[1], ...o }); F.tilt.rotation.set(S.body.rotation.x, 0, S.body.rotation.z); }

// ---- the boat (bow +z)
const HULL_B = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: .62 });
const BOAT = (() => {
  const g = grp(WORLD), body = grp(g);
  const shp = [[-1.15, -3.3], [1.15, -3.3], [1.3, .8], [.6, 2.9], [0, 3.6], [-.6, 2.9], [-1.3, .8]];
  const hg = new THREE.ExtrudeGeometry(new THREE.Shape(shp.map(([a, b]) => new THREE.Vector2(a, b))), { depth: 1.0, bevelEnabled: true, bevelThickness: .12, bevelSize: .12, bevelSegments: 2 });
  hg.rotateX(Math.PI / 2); hg.translate(0, 1.0, 0); tone3(hg, [.55], [0xe8e2d2, 0x2a3a4a]); const h = new THREE.Mesh(hg, HULL_B); h.castShadow = h.receiveShadow = true; body.add(h);
  const ig = new THREE.ShapeGeometry(new THREE.Shape(shp.map(([a, b]) => new THREE.Vector2(a * .86, b * .9)))); ig.rotateX(Math.PI / 2); const inner = new THREE.Mesh(ig, pm(0x5a4026, { side: DS })); inner.position.y = 1.13; body.add(inner);
  for (const z of [-1.0, .7]) bx(2.3, .12, .45, 0x8a6a48, 0, 1.2, z, body);
  const crates = grp(body); for (let i = 0; i < 3; i++) rb(.8, .6, .7, .04, 0x9a7a4a, -.5 + i * .5, 1.45, -2.2 + (i % 2) * .4, crates);
  const oars = []; for (const z of [-.75, .95]) for (const s of [-1, 1]) { const p = grp(body, s * 1.32, 1.18, z); bx(4.2, .08, .1, 0xc8a878, s * 1.0, 0, 0, p, false); bx(.6, .04, .26, 0xc8a878, s * 2.9, 0, 0, p, false); p.userData.s = s; oars.push(p); }
  g.visible = false; return { g, body, oars, crates };
})();
function poseBoat(x, z, ry, t, o = {}) {
  BOAT.g.visible = true; BOAT.g.position.set(x, (o.y ?? -.35) + Math.sin(t * 1.4 + x) * .1 * (o.rock ?? 1), z); BOAT.g.rotation.set(0, ry, 0); BOAT.body.rotation.set(Math.sin(t * 1.1) * .04 * (o.rock ?? 1), 0, Math.sin(t * .9 + 1) * .05 * (o.rock ?? 1), "YXZ");
  const row = o.row ?? 1, ph = t * 2.4; BOAT.crates.visible = !!o.crates;
  BOAT.oars.forEach((p) => { const s = p.userData.s; p.rotation.set(0, s * (row ? Math.sin(ph) * .42 : .9), -s * (row ? .3 + .14 * Math.max(0, Math.cos(ph)) : .05), "YXZ"); p.visible = o.oars ?? true; });
  BOAT.g.updateMatrixWorld(true);
}
const BW = (x, y, z) => BOAT.body.localToWorld(PV.set(x, y, z)).toArray();
function inBoat(F, lx, lz, lry, t, o = {}) { const p = BW(lx, o.seat ? .58 : .3, lz), ry = BOAT.g.rotation.y + lry;
  if (o.seat) sitB(F, p[0], p[2], ry, p[1], { a: o.a, lean: o.lean ?? 0, hy: o.hy ?? 0, hp: o.hp ?? 0 }); else standB(F, p[0], p[2], ry, t, { abs: true, y: p[1], ...o });
  F.tilt.rotation.set(BOAT.body.rotation.x, 0, BOAT.body.rotation.z); }

// ---------------------------------------------------------------- people of 1900: the keepers, the relief crew, the superintendent; 1912
const SKIN = [0xf2c9a0, 0xe8b890, 0xd8a47c, 0xf0c8a4, 0xe0b088, 0xc89070];
const NAVY = 0x1c2434;
const capK = (F, c) => rb(HW + .08, .22, HD + .08, .1, c, 0, HH + .06, -.01, F.head);
const btns = (F) => { for (let i = 0; i < 4; i++) for (const s of [-1, 1]) bx(.06, .06, .03, 0xd8b04a, s * .13, TOR - .2 - i * .16, TD / 2 + .02, F.torso); };
const keeper = (hairC, skin, seed, o = {}) => { const F = makeBlock({ top: NAVY, sleeve: NAVY, pants: 0x161c28, skin, hair: "short", hairC, pcap: o.cap === false ? undefined : 0x141a26, shoe: 0x121212, seed, ...o.sp }); if (o.btn !== false) btns(F); return F; };
const DUCAT = keeper(0x5a4632, SKIN[1], 101);
const MARSH = keeper(0x2a1a10, SKIN[0], 103);
const MACA = keeper(0xa8582a, SKIN[3], 105);
const MACS = makeBlock({ top: 0xf2efe6, sleeve: 0xf2efe6, vest: 0x2a2a30, pants: 0x161c28, skin: SKIN[3], hair: "short", hairC: 0xa8582a, shoe: 0x121212, seed: 107 });
const MOORE = keeper(0x141010, SKIN[4], 109);
const HARVIE = makeBlock({ top: 0x1a1d26, coat: 0x1a1d26, shirt: 0xf2efe6, tie: 0x141418, pants: 0x1a1d26, skin: SKIN[1], hair: "short", hairC: 0x8a8a8a, pcap: 0x141a26, shoe: 0x121212, seed: 111 }); btns(HARVIE);
const MUIR = makeBlock({ top: 0x2a2a30, coat: 0x2a2a30, shirt: 0xf2efe6, tie: 0x5a1a1a, pants: 0x2a2a30, skin: SKIN[0], hair: "short", hairC: 0xa8a8a8, hat: 0x1a1a1a, shoe: 0x121212, seed: 113 });
const SAILS = [0, 1].map((i) => { const F = makeBlock({ top: [0x2a3a5a, 0x3a3a44][i], sleeve: [0x2a3a5a, 0x3a3a44][i], pants: 0x2a2a30, skin: SKIN[[2, 5][i]], hair: "short", hairC: [0x3a2a1a, 0x8a5a2a][i], shoe: 0x1a1412, seed: 115 + i }); capK(F, [0x6a2a2a, 0x2a4a3a][i]); return F; });
const ARCHO = makeBlock({ top: 0x1a1d26, coat: 0x1a1d26, shirt: 0xf2efe6, pants: 0x1a1d26, skin: SKIN[2], hair: "short", hairC: 0x2a1a10, pcap: 0x141a26, shoe: 0x121212, seed: 121 }); btns(ARCHO);
const ARCHL = makeBlock({ top: 0xd8a828, sleeve: 0xd8a828, coat: 0xd8a828, pants: 0x2a2a30, skin: SKIN[0], hair: "short", hairC: 0x6a4a2a, hat: 0xd8a828, shoe: 0x1a1412, seed: 123 });
const GIBSON = makeBlock({ top: 0x6a5a42, coat: 0x6a5a42, shirt: 0xf2efe6, tie: 0x2a3a5a, pants: 0x4a4234, skin: SKIN[3], hair: "short", hairC: 0x4a3222, shoe: 0x2a1e16, seed: 125 });
const KEEPERS = [DUCAT, MARSH, MACA];
const LANT = grp(WORLD); { rod([0, 0, 0], [0, -.25, 0], .02, 0x2a2018, LANT); const l = rb(.26, .34, .26, .07, 0, 0, -.42, 0, LANT, false); l.material = em(0xffc070, 3); } LANT.visible = false;
const SCOPE = grp(WORLD); cyl(.07, .1, .9, 0x6a5a3a, 0, 0, 0, 10, SCOPE).rotation.x = Math.PI / 2; cyl(.11, .11, .14, 0xc8a040, 0, 0, .44, 10, SCOPE).rotation.x = Math.PI / 2; SCOPE.visible = false;
const PEN = grp(WORLD); rod([0, 0, 0], [0, .05, .32], .015, 0x2a2018, PEN); PEN.visible = false;
const CRATE = grp(WORLD); rb(.9, .7, .7, .04, 0x9a7a4a, 0, 0, 0, CRATE); CRATE.visible = false;
const CRATES = [0, 1].map(() => { const g = grp(WORLD); rb(.9, .7, .7, .04, 0x9a7a4a, 0, 0, 0, g); g.visible = false; return g; });
function holdIn(F, obj, o = {}) { obj.visible = true; F.base.updateMatrixWorld(true); F.arm[o.arm ?? 1].localToWorld(PV.set(o.x ?? 0, o.y ?? -.75, o.z ?? .1)); obj.position.copy(PV); obj.rotation.set(o.rx ?? 0, F.base.rotation.y + (o.ry ?? 0), o.rz ?? 0, "YXZ"); }
const ROCKET = grp(WORLD); { const c = new THREE.Mesh(GEO.ico1, glow(0xff5a3a, 4)); c.scale.setScalar(1.3); ROCKET.add(c); }
const TRAIL = [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11].map(() => { const s = new THREE.Mesh(GEO.ico1, puffM(0xd8d0c8, .5)); s.visible = false; WORLD.add(s); return s; }); ROCKET.visible = false;

// ---------------------------------------------------------------- the keepers' kitchen (x 400, z -3000): the range, the clock, the table, the coat hooks by the door
const KX = 400, KZ = -3000, KIT = grp(WORLD, KX, 0, KZ);
roomB(KIT, 8, 7, 3.2, { floor: new THREE.MeshStandardMaterial({ map: rep(plankTex, 2, 2), roughness: .8, color: 0xc8b8a0 }), wall: pm(0xe8e2d2, { roughness: .95 }), ceil: pm(0xd8d2c4) });
for (let i = -3; i <= 3; i++) bx(8, .16, .2, 0x5a4a3a, 0, 3.1, i * 1.0, KIT);
{ rb(2.8, 1.6, .6, .04, 0xe0dacc, 0, 2.4, -3.2, KIT); rb(2.4, 1.3, .9, .05, 0x1e1e20, 0, .65, -3.0, KIT); bx(.9, .6, .1, 0x0a0806, 0, .55, -2.54, KIT, false); bx(2.6, .1, .5, 0x5a3a22, 0, 1.6, -3.2, KIT);
  cyl(.24, .28, .34, 0x2a2a2c, -.7, 1.47, -2.9, 10, KIT); rod([-.7, 1.6, -2.9], [-.45, 1.7, -2.65], .03, 0x2a2a2c, KIT); }
const ASH = bx(.7, .08, .3, 0x8a8a86, 0, .32, -2.72, KIT, false); const EMB = []; for (let i = 0; i < 4; i++) { const e = bx(.12, .06, .1, 0, -.25 + i * .17, .38, -2.7, KIT, false); e.material = em(0xff6a2a, 0); EMB.push(e); }
const CLOCK = grp(KIT, 0, 2.5, -2.88); cyl(.42, .42, .12, 0x5a3a22, 0, 0, 0, 24, CLOCK).rotation.x = Math.PI / 2; plane(.72, .72, lateM("clockface", { transparent: true }), 0, 0, .065, 0, 0, CLOCK).castShadow = false;
const TABLE = grp(KIT, 0, 0, .5); rb(2.6, .12, 1.5, .03, 0x8a6a48, 0, .95, 0, TABLE); for (const [x, z] of [[-1.15, -.6], [1.15, -.6], [-1.15, .6], [1.15, .6]]) bx(.12, .95, .12, 0x5a3a22, x, .47, z, TABLE);
function chairB(parent, x, z, ry) { const g = grp(parent, x, 0, z, ry); rb(.6, .08, .6, .02, 0x6a4a2a, 0, .55, 0, g); for (const [a, b] of [[-.25, -.25], [.25, -.25], [-.25, .25], [.25, .25]]) bx(.07, .55, .07, 0x4a2e18, a, .27, b, g); bx(.6, .7, .07, 0x6a4a2a, 0, .95, -.27, g); return g; }
const CHAIRS = [chairB(TABLE, -1.75, 0, Math.PI / 2), chairB(TABLE, 1.75, 0, -Math.PI / 2), chairB(TABLE, 0, 1.15, Math.PI)];
const DRESS = grp(KIT, -3.72, 0, -.6); rb(.5, 2.2, 2.4, .03, 0x6a4a2a, 0, 1.1, 0, DRESS); for (let r = 0; r < 2; r++) for (let i = 0; i < 4; i++) { const p = cyl(.22, .22, .03, 0xf2efe6, .05, 1.5 + r * .5, -.8 + i * .52, 14, DRESS); p.rotation.z = Math.PI / 2; }
{ plane(1.3, 1.1, new THREE.MeshBasicMaterial({ color: 0x6a7a84, fog: false }), 3.98, 1.85, .4, 0, -Math.PI / 2, KIT); bx(.1, 1.3, .12, 0xf2efe6, 3.93, 1.85, .4, KIT); bx(.1, .12, 1.5, 0xf2efe6, 3.93, 1.85, .4, KIT); bx(.25, .1, 1.5, 0xf2efe6, 3.88, 1.25, .4, KIT); }
const KWIN = [3.98, 1.85, .4];
const KDOOR = doorB(KIT, 2.4, 0, 3.47, Math.PI, 0x2e4a3a, { frame: 0xd8d2c4 });
const HOOKS = grp(KIT, -.4, 0, 3.42); for (let i = 0; i < 3; i++) { bx(.1, .1, .16, 0xc8a040, i * .75, 2.15, -.08, HOOKS); bx(.5, .08, .04, 0x5a3a22, i * .75, 2.15, .02, HOOKS); }
const OILS = grp(HOOKS, 1.5, 0, -.16); rb(.78, 1.25, .2, .07, 0xd8a828, 0, 1.45, 0, OILS); rb(.3, .55, .16, .05, 0xd8a828, -.42, 1.55, 0, OILS); rb(.3, .55, .16, .05, 0xd8a828, .42, 1.55, 0, OILS);
{ const hat = grp(OILS, 0, 2.18, -.08); cyl(.36, .4, .06, 0xc89820, 0, 0, 0, 14, hat); cyl(.2, .24, .2, 0xc89820, 0, .12, 0, 12, hat); hat.rotation.x = -1.3; }
const KLAMP = grp(TABLE, .6, 1.01, -.2); cyl(.14, .16, .12, 0x8a6a2a, 0, .06, 0, 10, KLAMP); const KGL = new THREE.Mesh(new THREE.CylinderGeometry(.08, .1, .34, 10, 1, true), em(0xffc070, 0, { transparent: true, opacity: .8, side: DS })); KGL.position.y = .3; KLAMP.add(KGL);
const SLATE = sheet(TABLE, .9, .62, "slate", -.55, 1.02, .1, -.12); const LOGB = sheet(TABLE, 1.2, .8, "logbook", .55, 1.02, .2, .1);
const MYTHK = grp(TABLE); { for (const [x, z] of [[-.85, -.1], [.85, -.05], [0, .4]]) { cyl(.26, .24, .04, 0xf4f0e6, x, 1.03, z, 14, MYTHK); rb(.18, .07, .12, .03, 0xa86a3a, x - .05, 1.08, z, MYTHK); for (let k = 0; k < 3; k++) rb(.08, .07, .08, .03, 0xe8d8a8, x + .1, 1.08, z - .08 + k * .07, MYTHK); } cyl(.08, .07, .14, 0xf4f0e6, .3, 1.1, -.4, 10, MYTHK); }
const FALLEN = chairB(KIT, -1.4, 1.9, .5); FALLEN.rotation.set(-1.5, .5, 0, "YXZ"); FALLEN.position.y = .32; FALLEN.visible = false;
const kit = (x, y, z) => [KX + x, y, KZ + z];

// ---------------------------------------------------------------- the lantern room (x 800, z -3000): the lens, glass all round, the sea below
const LRX = 800, LRZ = -3000, LROOM = grp(WORLD, LRX, 0, LRZ);
{ const fl = new THREE.Mesh(new THREE.CylinderGeometry(3.3, 3.3, .2, 24), pm(0x3a3e44)); fl.position.y = -.1; fl.receiveShadow = true; LROOM.add(fl);
  const par = new THREE.Mesh(new THREE.CylinderGeometry(3.3, 3.3, 1.1, 24, 1, true), pm(0xe8e2d2, { side: DS })); par.position.y = .55; LROOM.add(par);
  const gl = new THREE.Mesh(new THREE.CylinderGeometry(3.25, 3.25, 3.1, 24, 1, true), new THREE.MeshStandardMaterial({ color: 0xb8d0dc, transparent: true, opacity: .12, roughness: .05, side: DS, depthWrite: false })); gl.position.y = 2.65; LROOM.add(gl);
  for (let i = 0; i < 16; i++) { const a = i / 16 * Math.PI * 2; const b = bx(.09, 3.1, .09, 0x2a2e34, Math.cos(a) * 3.22, 2.65, Math.sin(a) * 3.22, LROOM, false); }
  for (const y of [1.1, 2.6, 4.2]) { const r = new THREE.Mesh(new THREE.TorusGeometry(3.24, .05, 4, 32), pm(0x2a2e34)); r.rotation.x = Math.PI / 2; r.position.y = y; LROOM.add(r); }
  const dome = new THREE.Mesh(new THREE.SphereGeometry(3.3, 24, 8, 0, 6.3, 0, 1.3), pm(0x3a3e44, { side: DS })); dome.position.y = 4.2; dome.scale.y = .6; LROOM.add(dome);
  cyl(.7, .9, 1.3, 0x2a4a3a, 0, .65, 0, 12, LROOM); }
const LENS = grp(LROOM, 0, 1.3, 0);
{ for (let i = 0; i < 15; i++) { const r = new THREE.Mesh(new THREE.TorusGeometry(1.0 - Math.abs(i - 7) * .035, .03, 4, 28), pm(0xc8a040, { metalness: .5, roughness: .35 })); r.rotation.x = Math.PI / 2; r.position.y = .1 + i * .15; LENS.add(r); }
  for (let i = 0; i < 8; i++) { const a = i / 8 * Math.PI * 2; bx(.07, 2.3, .07, 0xb8902a, Math.cos(a) * .99, 1.15, Math.sin(a) * .99, LENS, false); }
  const g = new THREE.Mesh(new THREE.CylinderGeometry(.96, .96, 2.2, 20, 1, true), new THREE.MeshStandardMaterial({ color: 0xc8e4ec, emissive: 0x8ab8c8, emissiveIntensity: .15, transparent: true, opacity: .4, roughness: .05, side: DS, depthWrite: false })); g.position.y = 1.15; LENS.add(g);
  cyl(.18, .2, .5, 0x8a6a2a, 0, .9, 0, 10, LENS); const wick = new THREE.Mesh(new THREE.CylinderGeometry(.08, .08, .1, 8), em(0xffc070, 0)); wick.position.y = 1.2; LENS.add(wick); LENS.userData.wick = wick;
  cyl(1.05, 1.05, .14, 0x2a2e34, 0, 2.45, 0, 20, LENS); }
const lrm = (x, y, z) => [LRX + x, y, LRZ + z];

// ---------------------------------------------------------------- the map desk (x 0, z -3000): north-west Scotland, the telegram
const DESK = deskB(WORLD, 0, -3000, 18, 11);
const MAPW = 2048, MAPH = 1536, MAPS = sheet(DESK, 13.6, 10.2, "scotmap", 0, .012, 0, 0);
const mxz = (lon, lat) => [((lon + 8.6) / 5.6 - .5) * 13.6, ((59.0 - lat) / 2.25 - .5) * 10.2];   // 8.6 W to 3.0 W, 59.0 N to 56.75 N
const FLP = mxz(-7.6, 58.28), LEWP = mxz(-6.75, 58.2), BRP = mxz(-6.79, 58.22);
const R_20 = routeB(DESK, [FLP, mxz(-6.95, 58.25)], { c: 0xb83a2a, w: .09, dash: .25 });
const RING = (c) => { const m = new THREE.Mesh(new THREE.RingGeometry(.42, .55, 40), new THREE.MeshBasicMaterial({ color: c, transparent: true })); m.rotation.x = -Math.PI / 2; DESK.add(m); m.visible = false; return m; };
const RING_F = RING(0xe8463c); RING_F.position.set(FLP[0], .04, FLP[1]);
const TOYL = grp(DESK, FLP[0], 0, FLP[1]); cyl(.12, .16, .9, 0xf2efe6, 0, .45, 0, 10, TOYL); cyl(.13, .13, .16, 0x2a2e34, 0, .98, 0, 10, TOYL); const TOYLM = new THREE.Mesh(new THREE.SphereGeometry(.09, 8, 6), em(0xfff0c0, 0)); TOYLM.position.y = .98; TOYL.add(TOYLM); TOYL.visible = false;
const TELE = sheet(DESK, 6.4, 4.4, "telegram", 0, .03, 0, .04, { cast: true });
const DESKLAMP = lampB(DESK, 6.8, 0, -3.6);

// ---------------------------------------------------------------- the poet's study (x -800, z -3000), 1912: a desk under a window, books, a fire, the poem
const SX = -800, SZ = -3000, STUDY = grp(WORLD, SX, 0, SZ);
roomB(STUDY, 7, 6, 3.2, { floor: new THREE.MeshStandardMaterial({ map: rep(plankTex, 2, 2), roughness: .8, color: 0x8a6a5a }), wall: pm(0x3a4a42, { roughness: .9 }), ceil: pm(0x2a2a22) });
rb(2.4, .12, 1.2, .03, 0x4a2e18, 0, .95, -2.2, STUDY); for (const [x, z] of [[-1.05, -2.7], [1.05, -2.7], [-1.05, -1.7], [1.05, -1.7]]) bx(.12, .95, .12, 0x3a2414, x, .47, z, STUDY);
rb(.7, .5, .6, .08, 0x5a2a2a, 0, .45, -1.1, STUDY); rb(.7, .9, .14, .06, 0x5a2a2a, 0, 1.1, -.8, STUDY);
windowB(STUDY, 0, 1.95, -2.98, 0, 1.4, 1.2);
const BOOKS = grp(STUDY, -3.38, 0, -.6); bx(.5, 2.6, 2.4, 0x3a2414, 0, 1.3, 0, BOOKS); for (let r = 0; r < 4; r++) for (let i = 0; i < 9; i++) bx(.36, .45 + hash(r * 9 + i) * .15, .2, [0x6a2a2a, 0x2a4a3a, 0x3a3a6a, 0x8a6a3a][(r + i) % 4], .05, .4 + r * .6, -1.0 + i * .24, BOOKS);
const FIREP = grp(STUDY, 3.35, 0, -.6); rb(.6, 1.5, 1.8, .04, 0x6a6a6a, 0, .75, 0, FIREP); bx(.4, .8, 1.0, 0x0a0806, -.12, .45, 0, FIREP); const FFL = []; for (let i = 0; i < 6; i++) { const c = new THREE.Mesh(new THREE.ConeGeometry(.12 + hash(i) * .08, .4 + hash(i * 3) * .3, 6), i % 3 ? flameM : flameM2); c.position.set(-.2, .25, (hash(i * 5) - .5) * .7); FIREP.add(c); FFL.push(c); }
const POEM = sheet(STUDY, .95, .7, "poem", .3, 1.02, -2.15, .1); const SLAMP = lampB(STUDY, -.85, .95, -2.5);
const stu = (x, y, z) => [SX + x, y, SZ + z];

// ---------------------------------------------------------------- the Breasclete pier on Lewis (x -1500): a stone pier, cottages along the shore
const QX = -1500, PIER = grp(WORLD, QX, 0, 0);
{ const st = fm(0x8a867c); const p = new THREE.Mesh(new THREE.BoxGeometry(6, 3, 34), st); p.position.set(0, .9, 4); p.castShadow = p.receiveShadow = true; PIER.add(p);
  const sh = new THREE.Mesh(new THREE.BoxGeometry(160, 6, 40), fm(0x5a7a44)); sh.position.set(0, 0, -30); sh.receiveShadow = true; PIER.add(sh);
  for (let i = 0; i < 7; i++) { const x = -34 + i * 11 + hash(i) * 3, h = new THREE.Group(); h.position.set(x, 3, -18 - hash(i * 3) * 4); PIER.add(h); rb(7, 3.2, 4.4, .06, 0xf0ece2, 0, 1.6, 0, h); const r = new THREE.Mesh(new THREE.CylinderGeometry(2.8, 2.8, 7.4, 3), pm(0x3a3e46)); r.rotation.z = Math.PI / 2; r.scale.set(1, 1, .62); r.position.y = 4.0; h.add(r);
    rb(.7, 1.4, .7, .05, 0xd8d4ca, 3.0, 5.2, 0, h); for (const wx of [-1.8, 1.8]) { const w = bx(.9, .8, .08, 0, wx, 1.8, 2.22, h, false); w.material = em(0xffc070, 1.2); } bx(.9, 1.8, .08, 0x2a4a5a, 0, .9, 2.22, h, false);
    if (i === 3) { const wr = new THREE.Mesh(new THREE.TorusGeometry(.28, .08, 5, 12), pm(0x2a5a2a)); wr.position.set(0, 1.5, 2.3); h.add(wr); bx(.12, .12, .04, 0xb83a2a, 0, 1.25, 2.34, h, false); } } }

// ---------------------------------------------------------------- the 1995 platform (x 3000) and a rogue wave; the reconstruction wave at the west landing; the sea serpent of legend
const RX = 3000, RIG = grp(WORLD, RX, 0, 0);
{ const st = pm(0xc8c4b8, { roughness: .6 }); for (const [x, z] of [[-12, -12], [12, -12], [-12, 12], [12, 12]]) { const l = new THREE.Mesh(new THREE.CylinderGeometry(2.2, 2.6, 50, 12), st); l.position.set(x, 5, z); l.castShadow = true; RIG.add(l); }
  bx(34, 4, 34, 0x8a8a84, 0, 31, 0, RIG); rb(14, 8, 12, .1, 0xd8d4c8, -8, 37, -6, RIG); rb(10, 6, 10, .1, 0xc84a2a, 8, 36, 8, RIG); cyl(5, 5, .4, 0x3a3a3a, 10, 33.3, -10, 16, RIG);
  for (const [x, z] of [[-2, -2], [4, -2], [-2, 4], [4, 4]]) rod([x, 33, z], [1, 58, 1], .25, 0xd84a2a, RIG, true);
  rod([-17, 34, 10], [-38, 48, 18], .5, 0x8a8a84, RIG, true); }
const RFLAME = grp(RIG, -38, 49, 18); for (let i = 0; i < 6; i++) { const c = new THREE.Mesh(new THREE.ConeGeometry(.9 + hash(i), 3 + hash(i * 3) * 2, 6), i % 2 ? flameM : flameM2); c.position.set((hash(i * 5) - .5), 1, (hash(i * 7) - .5)); RFLAME.add(c); }
const RLIGHTS = []; for (let i = 0; i < 10; i++) { const l = new THREE.Mesh(new THREE.SphereGeometry(.3, 6, 4), em(0xfff0c0, 3)); l.position.set(-16 + hash(i) * 32, 33.5 + hash(i * 3) * 8, 17.2); RIG.add(l); RLIGHTS.push(l); }
const WAVEG = (() => {        // a breaking wave: a cross-section in (z, y), extruded along x, foam on the crest
  const P = [[-30, -2], [-16, 2], [-8, 7], [-3, 13], [1, 19], [4, 23], [7, 25], [10, 24.4], [12, 22.4], [11.2, 20.4], [9, 19.6], [7.6, 17.6], [9, 13], [14, 6], [22, 1], [34, -2]];
  const sh = new THREE.Shape(densify(P.map(([z, y]) => [z, y]), 2).map(([z, y]) => new THREE.Vector2(z, y))); sh.closePath();
  const g = new THREE.ExtrudeGeometry(sh, { depth: 1, steps: 1, bevelEnabled: false }); g.rotateY(-Math.PI / 2); g.translate(.5, 0, 0);
  tone3(g, [20, 12, 4], [0xf2f6f8, 0x5a8a9a, 0x3a6a7a, 0x2a4a58]); return g.toNonIndexed(); })();
WAVEG.computeVertexNormals();
const WAVEM = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: .4, flatShading: true });
function makeWave(L) { const g = grp(WORLD); const m = new THREE.Mesh(WAVEG, WAVEM); m.scale.set(L, 1, 1); m.castShadow = true; m.frustumCulled = false; g.add(m);
  const foam = []; for (let i = 0; i < 18; i++) { const f = new THREE.Mesh(GEO.ico1, puffM(0xf4f8fa, .85)); f.position.set((hash(i) - .5) * L, 23 + hash(i * 3) * 3, 8 + hash(i * 5) * 4); f.scale.setScalar(2 + hash(i * 7) * 2.5); g.add(f); foam.push(f); }
  g.visible = false; g.userData.foam = foam; return g; }
const BIGW = makeWave(140);
const SERP = grp(WORLD); { const m = fm(0x3a5a3a); for (let i = 0; i < 4; i++) { const h = new THREE.Mesh(new THREE.TorusGeometry(2.6 - i * .3, .9 - i * .1, 6, 10, Math.PI), m); h.position.set(i * 6.5, 0, 0); h.castShadow = true; SERP.add(h); }
  const hd = grp(SERP, -4.5, 3.4, 0); rb(2.4, 1.6, 1.6, .4, 0x3a5a3a, 0, 0, 0, hd); rb(.6, 3.6, 1.1, .3, 0x3a5a3a, .7, -2.0, 0, hd); for (const s of [-1, 1]) { const e = new THREE.Mesh(new THREE.SphereGeometry(.22, 8, 6), em(0xfff0a0, 2)); e.position.set(-.9, .3, s * .55); hd.add(e); } SERP.userData.hd = hd; } SERP.visible = false;
const SETS = [KIT, LROOM, DESK, STUDY, PIER, RIG, ISLE, HUNTERS, SKYG];
const use = (...g) => g.forEach((s) => (s.visible = true));

// ---------------------------------------------------------------- the canvas textures (made after the fonts load)
function TEXTURES(T) {
  const SERIF = (s) => `${s}px ISerif, serif`, TYPE = (s) => `700 ${s}px JBMono, monospace`, HAND = (s) => `italic ${s}px ISerif, serif`;
  T.sigflag = pix(256, 160, (g, w, h) => { g.fillStyle = "#b8262a"; g.fillRect(0, 0, w, h); g.fillStyle = "#f4f2ec"; g.fillRect(0, 0, w / 2, h / 2); g.fillRect(w / 2, h / 2, w / 2, h / 2); });
  T.clockface = pix(512, 512, (g, w, h) => { g.clearRect(0, 0, w, h); g.fillStyle = "#f4efe0"; g.beginPath(); g.arc(256, 256, 236, 0, 7); g.fill(); g.strokeStyle = "#2a2018"; g.lineWidth = 10; g.stroke();
    g.fillStyle = "#1c1a18"; g.textAlign = "center"; g.textBaseline = "middle"; g.font = SERIF(54); ["XII", "III", "VI", "IX"].forEach((s, i) => { const a = i * Math.PI / 2 - Math.PI / 2; g.fillText(s, 256 + Math.cos(a) * 180, 256 + Math.sin(a) * 180); });
    for (let i = 0; i < 60; i++) { const a = i / 60 * Math.PI * 2, r0 = i % 5 ? 214 : 200; g.lineWidth = i % 5 ? 3 : 7; g.beginPath(); g.moveTo(256 + Math.cos(a) * r0, 256 + Math.sin(a) * r0); g.lineTo(256 + Math.cos(a) * 226, 256 + Math.sin(a) * 226); g.stroke(); }
    g.lineCap = "round"; const hand = (a, L, lw) => { g.lineWidth = lw; g.beginPath(); g.moveTo(256, 256); g.lineTo(256 + Math.cos(a - Math.PI / 2) * L, 256 + Math.sin(a - Math.PI / 2) * L); g.stroke(); };
    hand((8 + 42 / 60) / 12 * Math.PI * 2, 120, 16); hand(42 / 60 * Math.PI * 2, 180, 9); g.beginPath(); g.arc(256, 256, 14, 0, 7); g.fill(); });
  T.slate = pix(720, 500, (g, w, h) => { g.fillStyle = "#6a4a2a"; g.fillRect(0, 0, w, h); g.fillStyle = "#2a2e30"; g.fillRect(26, 26, w - 52, h - 52);
    g.fillStyle = "rgba(240,240,232,.88)"; g.font = HAND(44); g.fillText("Dec. 14th", 60, 100); g.font = HAND(36); g.fillText("wind W.", 80, 160);
    g.font = HAND(44); g.fillText("Dec. 15th   a.m.", 60, 250); g.strokeStyle = "rgba(240,240,232,.4)"; g.lineWidth = 3; for (let k = 0; k < 5; k++) { g.beginPath(); g.moveTo(80 + k * 100, 310 + hash(k) * 30); g.lineTo(150 + k * 100, 320 + hash(k * 3) * 30); g.stroke(); } });
  T.logbook = paperTex("logbook", 900, 600, (g, w, h) => { g.strokeStyle = "rgba(60,90,140,.35)"; g.lineWidth = 2; for (let y = 120; y < h; y += 44) { g.beginPath(); g.moveTo(20, y); g.lineTo(w - 20, y); g.stroke(); } g.fillStyle = "#8a1a14"; g.fillRect(w / 2 - 2, 0, 4, h);
    g.fillStyle = "#1c1a24"; g.font = SERIF(40); g.fillText("Flannan Isles  \u00b7  Log", 40, 76); g.font = HAND(28); ["Dec. 11", "Dec. 12", "Dec. 13"].forEach((s, i) => g.fillText(s, 40, 150 + i * 44));
    g.fillStyle = "rgba(28,26,36,.3)"; for (let i = 0; i < 3; i++) g.fillRect(150, 140 + i * 44, 240 + hash(i) * 100, 5); }, { bg: "#efe6d0" });
  T.telegram = paperTex("telegram", 1100, 760, (g, w, h) => { g.strokeStyle = "#8a3a2a"; g.lineWidth = 5; g.strokeRect(24, 24, w - 48, h - 48); g.fillStyle = "#8a3a2a"; g.textAlign = "center"; g.font = SERIF(66); g.fillText("TELEGRAM", w / 2, 108);
    g.fillRect(70, 132, w - 140, 3); g.textAlign = "left"; g.font = TYPE(28); g.fillText("26 DEC 1900      FROM: HESPERUS", 80, 182);
    g.fillStyle = "#1c1a18"; g.font = TYPE(38); ["A DREADFUL ACCIDENT HAS HAPPENED", "AT THE FLANNANS. THE THREE KEEPERS,", "DUCAT, MARSHALL AND THE OCCASIONAL", "HAVE DISAPPEARED FROM THE ISLAND."].forEach((s, i) => g.fillText(s, 80, 290 + i * 74));
    g.font = TYPE(32); g.fillText("-- HARVIE", w - 330, h - 90); }, { bg: "#efe2cc" });
  T.poem = paperTex("poem", 960, 700, (g, w, h) => { g.fillStyle = "rgba(0,0,0,.12)"; g.fillRect(w / 2 - 3, 0, 6, h); g.fillStyle = "#1c1a18"; g.textAlign = "center"; g.font = SERIF(54); g.fillText("FLANNAN ISLE", w * .27, 110); g.font = SERIF(26); g.fillText("1912", w * .27, 158);
    g.fillStyle = "rgba(28,26,36,.55)"; for (const x0 of [60, w / 2 + 50]) for (let y = (x0 < 100 ? 220 : 90); y < h - 50; y += 36) g.fillRect(x0, y, 220 + hash(y + x0) * 140, 6); }, { bg: "#f2ead6" });
  T.scotmap = paperTex("scotmap", MAPW, MAPH, (g, w, h) => {
    const X = (lon) => (lon + 8.6) / 5.6 * w, Y = (lat) => (59.0 - lat) / 2.25 * h;
    g.fillStyle = "#a8cfd8"; g.fillRect(0, 0, w, h); g.strokeStyle = "rgba(40,70,90,.18)"; g.lineWidth = 2; for (let lo = -8; lo <= -3; lo += 1) { g.beginPath(); g.moveTo(X(lo), 0); g.lineTo(X(lo), h); g.stroke(); } for (let la = 57; la <= 59; la += .5) { g.beginPath(); g.moveTo(0, Y(la)); g.lineTo(w, Y(la)); g.stroke(); }
    g.fillStyle = "#e6d8b0"; g.strokeStyle = "#6a5030"; g.lineWidth = 4; g.lineJoin = "round";
    const poly = (P) => { g.beginPath(); P.forEach(([lo, la], i) => (i ? g.lineTo(X(lo), Y(la)) : g.moveTo(X(lo), Y(la)))); g.closePath(); g.fill(); g.stroke(); };
    poly([[-6.26, 58.52], [-6.15, 58.38], [-6.2, 58.27], [-6.36, 58.2], [-6.25, 58.13], [-6.37, 58.0], [-6.62, 57.88], [-6.96, 57.72], [-7.12, 57.8], [-7.07, 57.95], [-6.98, 58.08], [-7.08, 58.2], [-6.85, 58.29], [-6.6, 58.39], [-6.4, 58.48]]);
    poly([[-7.5, 57.68], [-7.1, 57.72], [-7.05, 57.55], [-7.3, 57.5], [-7.52, 57.58]]);
    poly([[-7.45, 57.46], [-7.22, 57.45], [-7.22, 57.2], [-7.28, 57.0], [-7.42, 57.02], [-7.47, 57.25]]); poly([[-7.55, 56.98], [-7.4, 56.98], [-7.42, 56.92], [-7.55, 56.92]]);
    poly([[-6.3, 57.7], [-6.0, 57.5], [-5.7, 57.28], [-5.9, 57.05], [-6.1, 57.15], [-6.5, 57.3], [-6.75, 57.45], [-6.6, 57.55], [-6.4, 57.6]]);
    poly([[-5.0, 58.62], [-4.4, 58.55], [-3.8, 58.58], [-3.4, 58.64], [-3.0, 58.66], [-2.9, 58.66], [-2.9, 56.7], [-5.6, 56.7], [-5.75, 56.85], [-5.85, 57.0], [-5.65, 57.25], [-5.85, 57.45], [-5.75, 57.6], [-5.65, 57.85], [-5.3, 57.92], [-5.45, 58.08], [-5.25, 58.25], [-5.12, 58.4], [-5.05, 58.55]]);
    poly([[-3.35, 59.0], [-3.05, 59.0], [-3.0, 58.85], [-3.3, 58.86]]);
    for (const [lo, la, r] of [[-7.6, 58.29, 7], [-7.58, 58.26, 5], [-7.66, 58.27, 4], [-7.55, 58.31, 4]]) { g.beginPath(); g.ellipse(X(lo), Y(la), r * 1.4, r, 0, 0, 7); g.fill(); g.stroke(); }
    g.fillStyle = "#1c1a18"; g.textAlign = "center"; const lab = (s, lo, la, sz = 34) => { g.font = FONT(800, sz); g.fillText(s, X(lo), Y(la)); };
    lab("FLANNAN ISLES", -7.62, 58.1, 34); lab("ISLE OF LEWIS", -6.6, 58.3, 34); lab("HARRIS", -6.85, 57.88, 28); lab("SKYE", -6.2, 57.38, 34); lab("SCOTLAND", -4.3, 57.6, 64); lab("THE MINCH", -5.9, 58.05, 26);
    for (const [s, lo, la] of [["Stornoway", -6.39, 58.21]]) { g.beginPath(); g.arc(X(lo), Y(la), 8, 0, 7); g.fill(); g.font = SERIF(30); g.fillText(s, X(lo) + 10, Y(la) + 40); }
    g.fillStyle = "#2a5a6a"; g.font = FONT(800, 60); g.fillText("NORTH ATLANTIC", X(-7.9), Y(57.1)); g.fillStyle = "#8a1a14"; g.font = FONT(800, 30); g.fillText("TO LEITH", X(-3.7), Y(58.82));
    g.beginPath(); g.moveTo(X(-3.15), Y(58.8)); g.lineTo(X(-3.3), Y(58.76)); g.lineTo(X(-3.3), Y(58.84)); g.fill();
    g.fillStyle = "rgba(239,231,212,.92)"; g.fillRect(w - 620, h - 170, 580, 130); g.strokeStyle = "#1c1a18"; g.lineWidth = 4; g.strokeRect(w - 620, h - 170, 580, 130); g.fillStyle = "#1c1a18"; g.font = SERIF(54); g.fillText("North-west Scotland, 1900", w - 330, h - 88);
  });
}

// ---------------------------------------------------------------- looks
Object.assign(LOOKS, {
  grey: { fog: [0x9aa4ac, 140, 760], sky: [0x5a6672, 0x98a4ae, 0xa8b2ba], hemi: [0xdce4ea, 0x3a4440, 1.3], sun: [0xeceae6, 1.4, [-.4, .6, .5]], g: { uSat: .84, uCool: .06, uVig: .32, uGrain: .035 }, bloom: .3 },
  rough: { fog: [0x7a8690, 90, 520], sky: [0x3a4652, 0x7a8690, 0x8a949c], hemi: [0xc8d0d8, 0x2a3a42, 1.2], sun: [0xe0e4e8, 1.1, [-.3, .7, .4]], g: { uSat: .78, uCool: .1, uVig: .38, uGrain: .04 }, bloom: .3 },
  storm: { fog: [0x3a444c, 60, 360], sky: [0x161c22, 0x343e46, 0x46505a], hemi: [0x9aaab8, 0x1a2228, 1.05], sun: [0xb0c0d0, .7, [-.3, .7, .4]], g: { uSat: .7, uCool: .14, uVig: .45, uGrain: .05, uCon: .05 }, bloom: .35 },
  moon: { fog: [0x16222c, 60, 480], sky: [0x0a1018, 0x1a2a36, 0x2a3a46], stars: .5, hemi: [0x8aa8c8, 0x101820, 1.7], sun: [0xb8cce0, 1.6, [.4, .6, -.5]], g: { uSat: .75, uCool: .14, uVig: .45, uGrain: .045, uLift: .02 }, bloom: .6, bth: .6 },
  night: { fog: [0x101a20, 50, 420], sky: [0x04080c, 0x101c24, 0x1a2830], stars: .4, hemi: [0x7a98b0, 0x0a1014, 1.15], sun: [0xa8c0d8, .9, [.4, .7, -.4]], g: { uSat: .72, uCool: .16, uVig: .5, uGrain: .05, uCon: .05 }, bloom: .6, bth: .6 },
  dusk: { fog: [0xb88a7c, 120, 700], sky: [0x23305c, 0xe8946a, 0xa87a74], hemi: [0xf0c0a8, 0x2a2838, 1.05], sun: [0xff9a5a, 1.6, [-.92, .16, .25]], g: { uSat: 1.0, uWarm: .08, uVig: .38, uGrain: .03 }, bloom: .5, bth: .7 },
  fair: { fog: [0xc8d8e4, 220, 1100], sky: [0x3a7ac8, 0xa8cbe6, 0xd0e0ea], hemi: [0xf0f4ff, 0x4a6a5a, 1.2], sun: [0xfff2dc, 2.3, [-.5, .65, .4]], g: { uSat: 1.0, uVig: .24, uGrain: .025 }, bloom: .3 },
  kitchen: { fog: [0x1a1a1a, 16, 40], sky: null, hemi: [0xdce4ea, 0x4a4a44, 1.0], sun: [0xd8e4f0, .6, [.9, .4, .2]], g: { uSat: .86, uCool: .07, uVig: .42, uGrain: .04 }, bloom: .35 },
  lantern: { fog: [0x9aa4ac, 80, 520], sky: [0x5a6672, 0x98a4ae, 0xa8b2ba], hemi: [0xe8eef2, 0x4a4a44, 1.3], sun: [0xf0f0ec, 1.3, [-.5, .5, .5]], g: { uSat: .86, uCool: .05, uVig: .34, uGrain: .035 }, bloom: .45 },
  desk: { fog: [0x0a0806, 14, 60], sky: null, hemi: [0x8a7058, 0x140e0a, .5], sun: [0xffe0b8, .9, [-.3, 1, .4]], g: { uSat: .9, uWarm: .14, uVig: .5, uGrain: .04 }, bloom: .4 },
  study: { fog: [0x140e0a, 12, 40], sky: null, hemi: [0xffd8b0, 0x2a1a14, .65], sun: [0x8a9ab8, .3, [0, .5, -1]], g: { uSat: .95, uWarm: .12, uVig: .45, uGrain: .04 }, bloom: .5, bth: .65 },
  legend: { fog: [0x4a4a3a, 60, 330], sky: [0x2a2a22, 0x6a6a52, 0x7a7a62], hemi: [0xd8e0b8, 0x2a2a1a, 1.1], sun: [0xd8d0a8, .9, [-.3, .6, .5]], g: { uSat: .5, uSepia: .4, uVig: .55, uGrain: .06, uCon: .05 }, bloom: .5, bth: .6 },
  legendIn: { fog: [0x1a1a12, 14, 40], sky: null, hemi: [0xd8e0b8, 0x2a2a1a, .9], sun: [0xc8d8b0, .6, [.9, .4, .2]], g: { uSat: .5, uSepia: .4, uVig: .55, uGrain: .06, uCon: .05 }, bloom: .55, bth: .6 },
});
const SEA_C = { moon: 0x10222a, grey: 0x3a5260, rough: 0x2e4654, storm: 0x1e2e36, night: 0x0c1a1e, dusk: 0x3a4664, fair: 0x2a6a8c, legend: 0x3a4a3a, lantern: 0x3a5260 };
const lk = (k, o) => look({ ...LOOKS[k], ...o });

// ---------------------------------------------------------------- per-shot reset and helpers
function RESET() {
  baseReset();
  SETS.forEach((s) => (s.visible = false)); SHIPS.forEach((S) => { S.g.visible = false; S.steam.visible = false; }); BOAT.g.visible = false; SEA_W.visible = false; CL_SETS.forEach((c) => (c.visible = false));
  [LANT, SCOPE, PEN, CRATE, ...CRATES, ROCKET, MYTHK, FALLEN, RING_F, TOYL, BEAM, FLAG, ROPES, TURF, BIGW, SERP].forEach((o) => (o.visible = false)); TRAIL.forEach((s) => (s.visible = false)); SPRAY.forEach((s) => (s.visible = false));
  RAILS.forEach((r) => (r.visible = true)); RAILB.forEach((r) => (r.visible = false)); RAILT.visible = true; ROPEBOX.visible = true; BIGROCK.position.set(LEDGE[0] + 2, LEDGE_Y + .9, WZ + 2.2); BIGROCK.rotation.set(0, 0, 0);
  MAPS.visible = true; TELE.visible = false; R_20.show(0); OILS.visible = true; OILS.rotation.set(0, 0, 0); LIGHT.visible = true; SHEEP.forEach((s) => (s.visible = false)); CHAPEL.visible = true; SURF.visible = true;
  LAMPM.emissiveIntensity = 0; HWIN.forEach((w) => (w.material.emissiveIntensity = 0)); EMB.forEach((e) => (e.material.emissiveIntensity = 0)); KGL.material.emissiveIntensity = 0; LENS.userData.wick.material.emissiveIntensity = 0; TOYLM.material.emissiveIntensity = 0;
  swing(KDOOR, 0); GL.rotation.y = 0; GR.rotation.y = 0; hdoor(0); SERP.scale.setScalar(1); OILS.visible = true; CHAIRS.forEach((c) => (c.visible = true));
  moonG.visible = false; SHADOW_EXT = 14; grade.uniforms.uFlash.value = 0; skyU.uGlow.value = 0; RAIN.visible = false; RLIGHTS.forEach((l) => (l.visible = true));
}
function clouds(k) { if (k === "fair") CL_DAY.visible = true; if (k === "grey" || k === "rough" || k === "lantern") CL_GREY.visible = true; if (k === "storm" || k === "legend") CL_STORM.visible = true;
  if (k === "dusk") { CL_DUSK.visible = true; sunGlow([-.92, .1, .25], 0xffa060, 1.2); } if (k === "night") skyU.uStars.value = .4; }
function seaSet(k, o = {}) { use(SKYG); o.look ? look(o.look) : look(k); clouds(o.clouds ?? k); SHADOW_EXT = o.shadow ?? 60; seaOn(o.c ?? SEA_C[k], o.amp ?? .7, o.ax, o.az, { foam: o.foam ?? (k === "night" ? .15 : .45), speed: o.speed }); }
function isle(k, t, o = {}) { use(ISLE, HUNTERS); seaSet(k, { ax: 0, az: 0, shadow: 90, ...o }); GY = (x, z) => IH(x, z); surf(t, o.surf ?? 1); }
function moonAt(dir, s = 12) { moonG.visible = true; RV.set(...dir).normalize(); moonG.position.copy(camera.position).addScaledVector(RV, 400); moonG.lookAt(camera.position); moonG.scale.setScalar(s); }
function deskLight(x, z, k = 1) { look("desk"); lamp.position.set(x + 2.5, 9, z + 3); lamp.target.position.set(x, 0, z); lamp.color.set(0xffd8a8); lamp.angle = .55; lamp.penumbra = .7; lamp.distance = 30; lamp.decay = 1; lamp.intensity = 34 * k; }
const at = (F) => { F.base.updateMatrixWorld(true); return F.head.localToWorld(PV.set(0, HH / 2, 0)).toArray(); };
function keyOn(F, k, c = 0xfff0dc, d = 1.8, h = .3, side = 0, L = PL[2]) {
  const p = at(F); RV.copy(camera.position).sub(PV.set(...p)).setY(0).normalize(); const sx = -RV.z * side, sz = RV.x * side;
  pl(L, p[0] + (RV.x + sx) * d, p[1] + h, p[2] + (RV.z + sz) * d, k, c, 6);
}
function frame(p, tg, fov, t, sh, sx = 0, sy = 0) {
  const D = Math.hypot(tg[0] - p[0], tg[1] - p[1], tg[2] - p[2]); RV.set(tg[0] - p[0], tg[1] - p[1], tg[2] - p[2]).normalize();
  const R = new THREE.Vector3().crossVectors(RV, UPV).normalize(), U = new THREE.Vector3().crossVectors(R, RV), tv = Math.tan(fov * D2R / 2), th = tv * W / H;
  setCam(p, [tg[0] - R.x * sx * D * th - U.x * sy * D * tv, tg[1] - R.y * sx * D * th - U.y * sy * D * tv, tg[2] - R.z * sx * D * th - U.z * sy * D * tv], fov, t, sh);
}
const add3 = (a, b) => a.map((v, i) => v + b[i]);
const isl = (x, z, h = 0) => [x, IH(x, z) + h, z];
function kitchenSet(k = "kitchen", o = {}) { use(KIT); look(k); SHADOW_EXT = 8; pl(PL[0], ...kit(KWIN[0] - .6, KWIN[1], KWIN[2]), (o.win ?? 1) * 4.5, 0xc8d8e8, 10); }
function lightOn(k, t, spin = 1) { LAMPM.emissiveIntensity = 3.5 * k; BEAM.visible = k > .02; beamM.opacity = .1 * k; BEAM.rotation.y = t * .55 * spin; }
function flash(t, ats, k = 1) { let f = 0; for (const a of ats) f += lightning(t, a, k); grade.uniforms.uFlash.value = Math.min(.8, f * .6); hemi.intensity += f * 1.5; return f; }
const CHOP = [[-58, 20], [-40, 34], [-10, 40], [30, 36], [60, 18], [66, -20], [30, -38], [-20, -40], [-56, -18]].map(([x, z]) => [x * 1.12, z * 1.1]);

// ---------------------------------------------------------------- shot helpers
function hdoor(k) { const a = -1.3 * k; HDOOR.rotation.y = a; HDOOR.position.set(3.75 + .65 * Math.cos(a), 0, 3.72 - .65 * Math.sin(a)); }
const dsk = (x, y, z) => [x, y, -3000 + z];
const EXH = (x) => IH(x, EZ) + .22, WXH = (x) => IH(x, WZ) + .22;
const ISLC = [10, 40, -4];                                    // the lighthouse, for wide aims
function lantern(F, t, k = 4) { holdIn(F, LANT, { arm: 1, y: -.78, z: .25 }); LANT.rotation.set(0, 0, 0); const lp = LANT.localToWorld(PV.set(0, -.42, 0)).toArray(); pl(PL[1], ...lp, k * flick(t, 5, .15), 0xffb860, 9); }
function keeperFace(F, w = 0) { faceB(F, w ? { e: "open", b: "worry", m: w > 1 ? "o" : "flat" } : { e: "open", m: "smile" }); }
function waveAt(x, z, ry, t, o = {}) { BIGW.visible = true; BIGW.position.set(x, o.y ?? -2, z); BIGW.rotation.set(0, ry, 0); BIGW.scale.setScalar(o.s ?? 1); BIGW.scale.x *= (o.L ?? 140) / 140;
  BIGW.userData.foam.forEach((f, i) => { f.scale.setScalar((2 + hash(i * 7) * 2.5) * (1 + .15 * Math.sin(t * 3 + i))); }); }
function rocketAt(p0, p1, k) { ROCKET.visible = k > 0 && k < 1; const p = mix3(p0, p1, k); ROCKET.position.set(...p);
  TRAIL.forEach((s, i) => { const kk = k - i * .035; s.visible = kk > 0; if (kk <= 0) return; s.position.set(...mix3(p0, p1, kk)); s.scale.setScalar(.5 + i * .18); s.material.opacity = .5 * (1 - i / TRAIL.length); });
  if (ROCKET.visible) pl(PL[2], ...p, 30, 0xff6a3a, 60); }

// ---------------------------------------------------------------- the shots
const SHOTS = {
  // ---- cold open, 26 December 1900: the relief ship, the island, the climb, the stopped clock, the empty kitchen
  o_ship(u, d, t) {
    isle("rough", t, { amp: 1.0 }); const ry = -2.2, k = u / d;
    poseSteam(HESP, 175 + Math.sin(ry) * k * 9, 120 + Math.cos(ry) * k * 9, ry, t, { rock: 1.8, wind: [.4, .6], smoke: .55 });
    showB(HARVIE, true); onDeck(HARVIE, HESP, 2.3, 3.2, 0, t, { ly: DECK_Y + 2.34, hy: .1 }); keeperFace(HARVIE, 1);
    showB(MOORE, true); onDeck(MOORE, HESP, -1.4, 11, -.1, t, { a: [[.2, .1], [.3, .1]] }); keeperFace(MOORE, 1);
    const kc = sm(clamp(u / d)); setCam(SW(HESP, ...mix3([8.5, 7.5, -24], [6.5, 6.6, -20], kc)), SW(HESP, ...mix3([0, 4, 40], [0, 6, 50], kc)), 44, t, .05);
    const bw = SW(HESP, 0, 1, 16); spray(t, [[bw[0], bw[2]]], .25); keyOn(MOORE, 1.2, 0xe8eef2, 1.8, .4, 0);
  },
  o_island(u, d, t) {
    isle("rough", t, { amp: .9 }); poseSteam(HESP, 120, 70, -2.3, t, { rock: 1.4, wind: [.4, .6] });
    const k = sm(clamp(u / d)); setCam(mix3([205, 22, 128], [180, 26, 110], k), mix3([20, 36, -6], [16, 42, -6], k), 34, t, .02);
  },
  o_climb(u, d, t) {
    isle("rough", t); const k = clamp(u / d); showB(MOORE, true); walkTo(MOORE, [[91.5, EZ], [86.5, EZ]], k, t, { y: .22, amp: .45 }); MOORE.tilt.rotation.z = 0; keeperFace(MOORE, 1);
    const p = at(MOORE); frame([97.5, EXH(97.5) + 1.6, EZ - 2.2], add3(p, [-6, 1.2, .3]), 46, t, .01, -.05, -.05);
    keyOn(MOORE, 1.0, 0xe8eef2, 1.8, .4, .3);
  },
  o_clock(u, d, t) {
    kitchenSet("kitchen", { win: .9 }); const k = sm(clamp(u / d));
    setCam(kit(lerp(.35, .25, k), lerp(2.35, 2.42, k), lerp(-1.25, -1.6, k)), kit(0, 2.5, -2.88), 42, t, .002);
    pl(PL[1], ...kit(.4, 2.4, -1.6), 1.4, 0xd8e4f0, 4);
  },
  o_empty(u, d, t) {
    kitchenSet("kitchen"); swing(KDOOR, .95); showB(MOORE, true); standB(MOORE, KX + 2.2, KZ + 2.75, Math.PI + .35, t, { hy: Math.sin(t * .5) * .3 }); keeperFace(MOORE, 2);
    dolly([kit(-3.3, 2.3, -2.7), kit(1.2, 1.3, 2.0), 50], [kit(-2.8, 2.1, -2.0), kit(1.6, 1.4, 2.3), 46], u, d, t, .003);
    keyOn(MOORE, 1.3, 0xd8e4f0, 1.6, .3, 0); pl(PL[1], ...kit(2.4, 2.0, 4.6), 5, 0xc8d8e8, 8);
  },
  title(u, d, t) {
    isle("storm", t, { amp: 1.2, surf: 1.4 }); const a = lerp(.55, .85, sm(clamp(u / d)));
    setCam([Math.sin(a) * 215, 44, Math.cos(a) * 215], [8, 30, -4], 36, t, .01);
    spray(t, [[64, 12], [70, -8], [55, 26]], 1.3); flash(t, [t - u + d * .55]); rain(.8, { size: 9, wind: .35, speed: 20 });
  },
  // ---- 01 the island
  map_isles(u, d, t) {
    use(DESK); deskLight(0, -3000, 1.05); const k1 = ss(u, d * .45, d * .9); R_20.show(k1); RING_F.visible = true; RING_F.scale.setScalar(1 + .08 * Math.sin(t * 4)); TOYL.visible = true; TOYLM.material.emissiveIntensity = 2.5;
    const k = sm(clamp(u / d)); frame(dsk(lerp(-1.5, -3.2, k), lerp(12, 6.6, k), lerp(5.2, 2.6, k)), dsk(lerp(-1.5, -3.4, k), 0, lerp(.2, -1.7, k)), 44, t, .003, lerp(0, -.3, k), 0);
  },
  hunters(u, d, t) {
    isle("dusk", t, { amp: .5 }); SHEEP.forEach((s) => (s.visible = true));
    poseBoat(112 + u * 1.6, 12 + u * 1.2, .9, t, { row: 1, rock: .8 }); SAILS.forEach((F, i) => { showB(F, true); inBoat(F, 0, i ? -.75 : .95, 0, t, { seat: true, a: [[1.1 + Math.sin(t * 2.4) * .3, .2], [1.1 + Math.sin(t * 2.4) * .3, .2]] }); keeperFace(F); });
    const a = lerp(.95, 1.2, sm(clamp(u / d))); setCam([Math.sin(a) * 260, 95, Math.cos(a) * 260], [10, 10, 0], 38, t, .005);
  },
  lit(u, d, t) {
    isle("night", t, { amp: .5 }); lightOn(1, t); HWIN.forEach((w) => (w.material.emissiveIntensity = 1.6)); pl(PL[0], ...LHW(0, TOWER_H + 2, 0), 40, 0xfff0c8, 60);
    const k = sm(clamp(u / d)); setCam(mix3([88, 14, 82], [78, 18, 70], k), mix3([12, 46, -4], [10, 48, -4], k), 40, t, .005); moonAt([-.4, .5, -.7], 14);
  },
  rota(u, d, t) {
    isle("grey", t, { amp: .45 }); poseSteam(HESP, 142, -16, 0.15, t, { rock: .6 });
    poseBoat(104.5, 3.8, Math.PI / 2, t, { row: 0, crates: true, rock: .5 }); showB(SAILS[0], true); inBoat(SAILS[0], 0, -1.2, 0, t, { seat: true, a: [[.6, .2], [.6, .2]] }); keeperFace(SAILS[0]);
    showB(MOORE, true); standB(MOORE, 103.5, 1.6, Math.PI * .8, t, { y: 2.5, abs: true }); keeperFace(MOORE);
    const k = clamp(u / d); showB(DUCAT, true); walkTo(DUCAT, [[99.4, EZ], [95.5, EZ]], k, t, { y: .22, amp: .35 }); DUCAT.arm[0].rotation.x = -1.3; DUCAT.arm[1].rotation.x = -1.3; holdIn(DUCAT, CRATE, { arm: 0, x: .45, y: -.6, z: .5 }); keeperFace(DUCAT);
    showB(MARSH, true); standB(MARSH, 101.6, 0.6, -Math.PI / 2 + .3, t, { y: 2.5, abs: true, a: [[1.0, .15], [1.0, .15]] }); keeperFace(MARSH);
    CRATES.forEach((c, i) => { c.visible = true; c.position.set(102.4 + i * 1.0, 2.85, -2.2 + i * .2); c.rotation.y = i * .3; });
    const kc = sm(k); setCam(mix3([118, 8.5, 21], [114, 8, 18], kc), mix3([99, 5, -2], [98, 6, -2], kc), 40, t, .004);
    keyOn(DUCAT, 1.0, 0xe8eef2, 1.8, .4, 0); keyOn(MOORE, .9, 0xe8eef2, 1.8, .4, 0, PL[1]);
  },
  keepers(u, d, t) {
    isle("grey", t); const P = [[-1.7, 4.1, .2], [1.0, 4.5, 0], [3.7, 4.0, -.2]];
    KEEPERS.forEach((F, i) => { showB(F, true); const [x, z, ry] = P[i], p = LHW(x, 0, z); standB(F, p[0], p[2], ry, t + i, { hy: Math.sin(t * .4 + i) * .1 }); keeperFace(F); });
    const k = sm(clamp(u / d)); frame(LHW(lerp(-.2, 1.4, k), 2.4, lerp(11.6, 11.2, k)), LHW(1.0, 1.75, 4.2), 50, t, .003, -.3, -.02);
    keyOn(MARSH, 1.4, 0xf4f0e8, 2.2, .3, 0); keyOn(DUCAT, 1.0, 0xf4f0e8, 2.0, .3, 0, PL[1]); keyOn(MACA, 1.0, 0xf4f0e8, 2.0, .3, 0, PL[0]);
  },
  // ---- 02 the dark light
  archtor(u, d, t) {
    isle("moon", t, { amp: .55, clouds: "night" }); poseSteam(ARCH, -14 - u * 1.3, 160, -Math.PI / 2, t, { night: 1, rock: 1.0, wind: [.6, .2], smoke: .6 });
    showB(ARCHO, true); onDeck(ARCHO, ARCH, -2.6, 3.2, -Math.PI / 2, t, { ly: DECK_Y + 2.34, a: [[2.6, .2], [.3, .1]], hp: -.05 }); keeperFace(ARCHO, 1); holdIn(ARCHO, SCOPE, { arm: 0, y: -.62, z: .5, ry: 0 });
    const k = sm(clamp(u / d)); setCam(mix3([4, 6, 200], [0, 6.5, 194], k), mix3([-14, 9, 150], [-14, 10, 140], k), 42, t, .006); moonAt([.5, .35, -.8], 12);
    pl(PL[1], ...SW(ARCH, -2, DECK_Y + 4, 3), 6, 0xffd08a, 10);
  },
  dark(u, d, t) {
    isle("moon", t, { amp: .55, clouds: "night" }); poseSteam(ARCH, -14 - u * 1.3, 160, -Math.PI / 2, t, { night: 1, rock: 1.0, smoke: .5 });
    showB(ARCHL, true); onDeck(ARCHL, ARCH, -2.75, 6.5, -Math.PI / 2 + .25, t, { a: [[.5, .2], [1.2, .2]] }); keeperFace(ARCHL, 1);
    const k = sm(clamp(u / d)), p = at(ARCHL); setCam(add3(p, [.8, .55, lerp(2.6, 2.2, k)]), mix3([9, 42, -4], [10, 44, -4], k), lerp(40, 34, k), t, .006); keyOn(ARCHL, .8, 0xb8cce0, 1.6, .4, 0);
    moonAt([.5, .35, -.8], 12); pl(PL[1], ...SW(ARCH, -1.5, DECK_Y + 2.6, 7.5), 4, 0xffd08a, 7);
  },
  storm(u, d, t) {
    isle("storm", t, { amp: 1.5, surf: 1.6 }); const k = sm(clamp(u / d));
    setCam(mix3([150, 22, 112], [138, 24, 100], k), mix3([14, 26, -4], [12, 30, -4], k), 38, t, .06);
    spray(t, [[66, 14], [72, -10], [56, 28], [40, 34]], 1.5); flash(t, [t - u + d * .3, t - u + d * .75], 1.2); rain(1, { size: 9, wind: .45, speed: 22 });
  },
  harbour(u, d, t) {
    use(PIER, SKYG); look("rough"); clouds("storm"); SHADOW_EXT = 40; seaOn(SEA_C.storm, .9, QX, 40, { foam: .5 });
    poseSteam(HESP, QX + 9.5, 4, 0, t, { rock: .7, smoke: .4, wind: [.6, -.3] });
    showB(HARVIE, true); standB(HARVIE, QX + 1.6, 14, .25, t, { y: 2.4, abs: true, hy: Math.sin(t * .3) * .15 }); keeperFace(HARVIE, 1);
    showB(MOORE, true); standB(MOORE, QX - .9, 12.6, .1, t, { y: 2.4, abs: true }); keeperFace(MOORE, 1);
    const k = sm(clamp(u / d)); frame(mix3([QX + 2, 6.2, 32], [QX + 1.5, 6.0, 30], k), [QX + .4, 4.4, 12], 44, t, .02, -.18, 0);
    rain(1, { size: 8, wind: .4, speed: 20 }); keyOn(HARVIE, 1.2, 0xe8eef2, 1.8, .4, 0);
  },
  whistle(u, d, t) {
    isle("grey", t, { amp: .7 }); poseSteam(HESP, 150, 30, -2.0, t, { rock: .9, steam: (u > .6 && u < d * .7) ? clamp((u - .6) / 1.2) : 0, smoke: .35 });
    showB(HARVIE, true); onDeck(HARVIE, HESP, 2.4, 2.9, -.3, t, { ly: DECK_Y + 2.34, a: [[.3, .1], [u > .5 && u < d * .7 ? 2.8 : .3, .15]] }); keeperFace(HARVIE, 1);
    const k = sm(clamp(u / d)); setCam(SW(HESP, ...mix3([6.6, 6.6, -9.5], [6.3, 6.7, -8.8], k)), SW(HESP, ...mix3([-.5, 6.6, 6], [-.8, 7.0, 8], k)), 50, t, .006);
    keyOn(HARVIE, 1.3, 0xf4f0e8, 1.8, .4, 0);
  },
  rocket(u, d, t) {
    isle("grey", t, { amp: .7 }); poseSteam(HESP, 150, 30, -2.0, t, { rock: .9, smoke: .3 });
    const p0 = SW(HESP, 2.6, DECK_Y + 3.4, 3.2), p1 = [p0[0] - 30, p0[1] + 70, p0[2] - 22]; rocketAt(p0, p1, clamp(u / 2.2));
    showB(HARVIE, true); onDeck(HARVIE, HESP, 2.0, 2.4, -.6, t, { ly: DECK_Y + 2.34, hp: .45, a: [[.3, .1], [.6, .2]] }); keeperFace(HARVIE, 2);
    setCam([170, 7, 62], [138, 24, 14], 48, t, .006);
  },
  landing_empty(u, d, t) {
    isle("grey", t, { amp: .7 }); const k = sm(clamp(u / d));
    setCam(mix3([172, 12, 40], [160, 13, 34], k), mix3([86, 15, -3], [86, 16, -3], k), 34, t, .01);
  },
  // ---- 03 the empty lighthouse
  climb(u, d, t) {
    isle("grey", t); const k = clamp(u / d); showB(MOORE, true); walkTo(MOORE, [[84, EZ], [79, EZ]], k, t, { y: .22, amp: .45 }); keeperFace(MOORE, 1);
    const p = at(MOORE); setCam([p[0] + 6, p[1] + 3.5, 17], [p[0] - 4, p[1] + 3.5, -2], 44, t, .004);
  },
  gate(u, d, t) {
    isle("grey", t); const ko = ss(u, d * .4, d * .62); GL.rotation.y = -1.25 * ko; GR.rotation.y = 1.25 * ko;
    showB(MOORE, true); const k1 = clamp(u / (d * .38)), k2 = clamp((u - d * .62) / (d * .38));
    if (u < d * .38) walkTo(MOORE, [[33, -2.1], [27.4, -2.1]], k1, t, { amp: .4 });
    else if (u < d * .62) standB(MOORE, 27.4, -2.1, -Math.PI / 2, t, { a: [[.3, .1], [1.0 * ko, .15]] });
    else walkTo(MOORE, [[27.4, -2.1], [21, -1.6]], k2, t, { amp: .4 });
    keeperFace(MOORE, 1);
    const p = at(MOORE); setCam([p[0] - 6.2, p[1] + 1.7, -4.6], [p[0] + 2, p[1] + .5, -1.4], 46, t, .004); keyOn(MOORE, .9, 0xe8eef2, 1.6, .3, 0);
  },
  kitchen(u, d, t) {
    kitchenSet("kitchen", { win: .9 }); FALLEN.visible = true; showB(MOORE, true); standB(MOORE, KX + 2.0, KZ + 2.5, Math.PI + .5, t, { hp: -.3, a: [[.4, .1], [.2, .1]] }); keeperFace(MOORE, 1);
    dolly([kit(-2.6, 1.9, -2.3), kit(.9, 1.1, 1.8), 50], [kit(-2.3, 1.8, -2.0), kit(1.0, 1.15, 1.9), 46], u, d, t, .003);
    keyOn(MOORE, 1.1, 0xd8e4f0, 1.4, .3, 0); pl(PL[1], ...kit(-1.0, 1.6, -1.0), 1.4, 0xd8e4f0, 5);
  },
  lamp(u, d, t) {
    use(LROOM, SKYG); look("lantern"); clouds("grey"); SHADOW_EXT = 8; seaOn(SEA_C.lantern, .5, LRX, LRZ, { y: -50, foam: .3 });
    showB(MOORE, true); standB(MOORE, LRX + 1.9, LRZ + 1.3, -2.25, t, { hp: .1 }); keeperFace(MOORE, 1);
    LENS.rotation.y = .3; const k = sm(clamp(u / d)); setCam(lrm(lerp(-2.4, -2.0, k), 2.5, lerp(2.2, 1.8, k)), lrm(.4, 2.2, .1), 50, t, .003);
    keyOn(MOORE, 1.2, 0xf0f2f4, 1.5, .3, 0); pl(PL[1], ...lrm(0, 2.4, 0), 2.0, 0xfff0d0, 3);
  },
  hooks(u, d, t) {
    kitchenSet("kitchen"); const k = sm(clamp(u / d)); frame(kit(lerp(-.4, -.2, k), 1.8, lerp(.6, 1.0, k)), kit(.45, 1.75, 3.3), 46, t, .003, 0, 0);
    pl(PL[1], ...kit(.6, 2.4, 2.2), 2.4, 0xe8eef2, 5);
  },
  coat(u, d, t) {
    isle("storm", t, { amp: 1.3 }); hdoor(1); const k = clamp(u / d); showB(MACS, true);
    walkTo(MACS, [LHW(-5.1, 0, 4.4).filter((_, i) => i !== 1), LHW(-5.1, 0, 6.2).filter((_, i) => i !== 1), LHW(-2.6, 0, 7.6).filter((_, i) => i !== 1)], k, t, { amp: .55 }); faceB(MACS, { e: "open", b: "worry", m: "flat" });
    const p = at(MACS); setCam(LHW(-.6, 2.0, 8.8), add3(p, [-1.0, -.3, -.6]), 44, t, .02); rain(1, { size: 6, wind: .5, speed: 20 }); keyOn(MACS, 1.2, 0xd8e4f0, 1.6, .3, 0);
  },
  search(u, d, t) {
    isle("grey", t); const k = clamp(u / d);
    [MOORE, ...SAILS].forEach((F, i) => { showB(F, true); walkTo(F, [[-14 - i * 7, 12 + i * 2], [-24 - i * 7, 9 + i * 2]], k, t + i, { amp: .45, hy: Math.sin(t * 1.2 + i * 2) * .5 }); keeperFace(F, 1); });
    setCam(mix3([4, 42, 34], [0, 42, 30], sm(k)), [-26, 33, 8], 42, t, .006); keyOn(MOORE, 1.0, 0xe8eef2, 2, .4, 0);
  },
  telegram(u, d, t) {
    use(DESK); deskLight(0, -3000, 1.1); MAPS.visible = false; TELE.visible = true;
    const k = sm(clamp(u / d)); setCam(dsk(lerp(-1.6, 1.4, k), lerp(4.2, 3.6, k), lerp(1.6, 1.2, k)), dsk(lerp(-1.6, 1.3, k), 0, lerp(-.2, .1, k)), 48, t, .002);
  },
  // ---- 04 the west landing
  muirhead(u, d, t) {
    isle("grey", t); showB(MUIR, true); const pm2 = LHW(5.4, 0, 4.4); standB(MUIR, pm2[0], pm2[2], .8, t, { hp: -.2 + .15 * Math.sin(t * .4) }); faceB(MUIR, { e: "open", b: "n", m: "flat" });
    showB(MOORE, true); const pmo = LHW(7.4, 0, 5.6); standB(MOORE, pmo[0], pmo[2], -.5, t); keeperFace(MOORE, 1);
    const k = sm(clamp(u / d)); setCam(LHW(lerp(9.5, 8.8, k), 2.0, lerp(9.8, 9.2, k)), LHW(5.0, lerp(2.6, 3.6, k), 3.6), 46, t, .003);
    keyOn(MUIR, 1.3, 0xf4f0e8, 1.8, .3, 0); keyOn(MOORE, 1.0, 0xf4f0e8, 1.8, .3, 0, PL[1]);
  },
  slate(u, d, t) {
    kitchenSet("kitchen", { win: 1.1 }); KGL.material.emissiveIntensity = 0; const k = sm(clamp(u / d));
    frame(kit(lerp(.6, .3, k), lerp(2.6, 2.2, k), lerp(2.1, 1.7, k)), kit(lerp(-.4, -.45, k), 1.0, .62), 42, t, .002, -.26, 0);
    pl(PL[1], ...kit(0, 2.6, 1.2), 2.6, 0xe8eef2, 5);
  },
  west(u, d, t) {
    isle("grey", t); const k = clamp(u / d);
    [MUIR, MOORE].forEach((F, i) => { showB(F, true); walkTo(F, [[-30 + i * 1.6, -.5 + i * 1.2], [-44 + i * 1.6, -2 + i * 1.2]], k, t + i, { amp: .45 }); faceB(F, { e: "open", b: "worry", m: "flat" }); });
    setCam(mix3([-16, 39.5, 6], [-21, 39, 5], sm(k)), [-60, 28, -3], 44, t, .004);
  },
  crevice(u, d, t) {
    isle("grey", t, { amp: .8 }); ROPEBOX.visible = false; const k = sm(clamp(u / d));
    frame(mix3([-88, 13, 16], [-84, 13.5, 13], k), [-61.6, 12.4, 2], 40, t, .008, -.26, 0); pl(PL[1], -64, 13, 4, 3, 0xe8eef2, 6);
  },
  rails(u, d, t) {
    isle("grey", t); [1, 2, 3, 4].forEach((i) => { RAILS[i].visible = false; RAILB[i].visible = true; }); RAILT.visible = false; TURF.visible = true;
    BIGROCK.position.set(LEDGE[0] + 3.6, LEDGE_Y + .9, WZ - 1.2); BIGROCK.rotation.set(.3, .8, .2);
    showB(MUIR, true); standB(MUIR, -49.5, -.2, -1.2, t, { hp: -.3 }); faceB(MUIR, { e: "open", b: "worry", m: "flat" });
    const k = sm(clamp(u / d)); setCam(mix3([-50.2, 33.0, 6.8], [-50.8, 32.8, 6.2], k), mix3([-52.5, 30.9, -2], [-53.5, 30.4, -2.5], k), 46, t, .003);
    keyOn(MUIR, 1.0, 0xf4f0e8, 1.8, .3, 0);
  },
  wave(u, d, t) {
    isle("rough", t, { amp: 1.2, surf: 1.3 }); const k = clamp(u / d), hit = ss(u, d * .72, d * .9);
    waveAt(lerp(-185, -100, sm(k)), WZ, Math.PI / 2, t, { L: 80 }); ROPEBOX.visible = hit < .5; spray(t, [[LEDGE[0] + 2, WZ], [LEDGE[0] + 4, WZ + 6]], .3 + 1.4 * hit);
    setCam([-108, 24, 56], [lerp(-98, -84, k), lerp(8, 10, k), -3], 50, t, .01 + .04 * hit);
  },
  // ---- 05 the legend
  poem(u, d, t) {
    const sw = d * .5;
    if (u < sw) {
      use(STUDY); look("study"); SHADOW_EXT = 8; FFL.forEach((c, i) => { const f = .7 + .3 * Math.sin(t * (7 + i) + i * 2); c.scale.set(1, f, 1); });
      pl(PL[0], ...stu(3.0, .8, -.6), 5 * flick(t, 2, .2), 0xffa050, 9); pl(PL[1], ...stu(-.85, 1.8, -2.4), 4, 0xffd8a0, 6);
      showB(GIBSON, true); sitB(GIBSON, SX, SZ - 1.1, Math.PI, .7, { a: [[1.25 + Math.sin(t * 5) * .05, .1], [1.1, .15]], hp: .3, lean: .12 }); faceB(GIBSON, { e: "open", b: "n", m: "smile" });
      holdIn(GIBSON, PEN, { arm: 0, y: -.72, z: .15, rx: .6 });
      const p = at(GIBSON); frame(stu(1.6, 2.0, lerp(-2.7, -2.8, clamp(u / sw))), p, 50, t, .004, .2, -.15); keyOn(GIBSON, 2.2, 0xffd8a8, 1.5, .3, 0);
    } else {
      kitchenSet("legendIn", { win: .8 }); MYTHK.visible = true; FALLEN.visible = true; CHAIRS[2].visible = false; KGL.material.emissiveIntensity = 2;
      pl(PL[1], ...kit(.6, 1.6, .3), 3, 0xffc070, 5);
      dolly([kit(2.7, 2.1, 2.7), kit(-.4, .9, .5), 46], [kit(2.2, 1.8, 2.2), kit(-.4, .9, .6), 42], u - sw, d - sw, t, .003);
    }
  },
  legend(u, d, t) {
    isle("legend", t, { amp: .9 }); SERP.visible = true; SERP.scale.setScalar(4); SERP.position.set(95, -1.5 + Math.sin(t * .8) * .8, 58); SERP.rotation.y = -.5 + Math.sin(t * .3) * .1;
    poseSteam(ARCH, -40, 110, -.9, t, { smoke: 0, rock: .6 }); const k = sm(clamp(u / d));
    setCam(mix3([178, 20, 150], [168, 22, 140], k), [44, 22, 16], 40, t, .006);
  },
  // ---- 06 the last man
  run(u, d, t) {
    isle("rough", t, { amp: 1.1 }); hdoor(1); const k = clamp(u / d);
    const P = [[4.9, 1.3], [4.9, 3.0], [-2.7, 4.4], [-2.7, 7.6], [-15, 9], [-33, 4], [-50, -1.5]];
    showB(MACS, true); const w = walkTo(MACS, P, k, t, { run: true, amp: .6 }); faceB(MACS, { e: "wide", b: "worry", m: "o" });
    waveAt(-300 + k * 20, 10, Math.PI / 2, t, { s: 1.0 });
    const p = at(MACS); setCam(add3(p, [9, 3.8, 9]), add3(p, [-14, -1.4, -3]), 46, t, .02); keyOn(MACS, 1.2, 0xe8eef2, 1.8, .3, 0);
  },
  rig(u, d, t) {
    use(RIG, SKYG); look("rough"); clouds("rough"); SHADOW_EXT = 90; seaOn(SEA_C.rough, 1.3, RX, 0, { foam: .55 });
    RFLAME.children.forEach((c, i) => { const f = .7 + .3 * Math.sin(t * (6 + i) + i); c.scale.set(1, f, 1); }); const k = clamp(u / d);
    waveAt(RX, lerp(-150, -45, sm(k)), 0, t, { s: 1.0 });
    frame(mix3([RX + 92, 26, 118], [RX + 84, 27, 108], sm(k)), [RX - 4, 24, -10], 42, t, .008, -.24, 0);
  },
  auto(u, d, t) {
    isle("night", t, { amp: .45 }); skyU.uStars.value = .6; lightOn(1, t); pl(PL[0], ...LHW(0, TOWER_H + 2, 0), 40, 0xfff0c8, 60);
    const a = lerp(-.25, .05, sm(clamp(u / d))); setCam([10 + Math.sin(a) * 120, 60, -4 + Math.cos(a) * 120], [10, 44, -4], 40, t, .004); moonAt([-.4, .5, -.7], 14);
  },
  alone(u, d, t) {
    isle("dusk", t, { amp: .6 }); const k = sm(clamp(u / d));
    setCam(mix3([-92, 13, 12], [-112, 30, 34], k), mix3([-64, 15, -3], [-62, 18, -3], k), 42, t, .006);
  },
  end(u, d, t) {
    isle("night", t, { amp: .45 }); skyU.uStars.value = .7; lightOn(1, t); pl(PL[0], ...LHW(0, TOWER_H + 2, 0), 40, 0xfff0c8, 60);
    setCam([170 - u * .6, 30, 180], [10, 36, -4], 38, t, .004); moonAt([-.3, .45, -.8], 16);
  },
  thumbB(u, d, t) {
    isle("night", 3, { amp: 1.3, surf: 1.5, clouds: "storm" }); lightOn(1, 2.6); pl(PL[0], ...LHW(0, TOWER_H + 2, 0), 60, 0xfff0c8, 70);
    HWIN.forEach((w) => (w.material.emissiveIntensity = 1.6)); spray(3, [[64, 12], [70, -8], [55, 26], [44, 34]], 1.6);
    frame([112, 26, 104], [12, 38, -2], 40, 3, 0, -.24, -.04); flash(3, [3.02], .35); moonAt([-.3, .3, -.9], 10);
  },
  thumbC(u, d, t) {
    isle("storm", 3, { amp: 1.3, surf: 1.5, look: { ...LOOKS.storm, sun: [0xc8d8e8, 1.6, [.5, .5, .6]], hemi: [0xa8b8c8, 0x1a2228, 1.3] } }); lightOn(1, 2.2); pl(PL[0], ...LHW(0, TOWER_H + 2, 0), 60, 0xfff0c8, 70);
    HWIN.forEach((w) => (w.material.emissiveIntensity = 1.4)); spray(3, [[64, 12], [70, -8], [55, 26], [44, 34]], 1.6);
    frame([112, 26, 104], [12, 38, -2], 40, 3, 0, -.24, -.04); flash(3, [3.02], .5);
  },
  thumb(u, d, t) {
    isle("night", 3, { amp: 1.3, surf: 1.5, clouds: "storm" }); lightOn(1, 2.6); pl(PL[0], ...LHW(0, TOWER_H + 2, 0), 60, 0xfff0c8, 70);
    HWIN.forEach((w) => (w.material.emissiveIntensity = 1.6)); spray(3, [[64, 12], [70, -8], [55, 26], [44, 34]], 1.6);
    frame([112, 26, 104], [12, 38, -2], 40, 3, 0, -.24, -.04); flash(3, [3.02], .35); moonAt([-.3, .3, -.9], 10);
  },
  thumb(u, d, t) {
    isle("storm", 3, { amp: 1.3, surf: 1.5, look: { ...LOOKS.storm, sun: [0xc8d8e8, 1.6, [.5, .5, .6]], hemi: [0xa8b8c8, 0x1a2228, 1.3] } }); lightOn(1, 2.2); pl(PL[0], ...LHW(0, TOWER_H + 2, 0), 60, 0xfff0c8, 70);
    HWIN.forEach((w) => (w.material.emissiveIntensity = 1.4)); spray(3, [[64, 12], [70, -8], [55, 26], [44, 34]], 1.6);
    frame([92, 22, 84], [12, 40, -2], 40, 3, 0, -.24, -.04); flash(3, [3.02], .5);
  },
};
