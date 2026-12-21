
// ================================================================ AFTERDARK TRUE FILES kit (joined after blocks.js): weather, nature, paper, maps
// Shared by every true file: rain that falls around the camera, toy clouds, blocky forests, water, paper props on a desk
// and a route line that draws itself across a map.

// ---------------------------------------------------------------- rain: thin streaks around the camera, slanted by the wind
const RAIN_N = 1500;
const rainM = new THREE.MeshBasicMaterial({ color: 0xc4d2ee, transparent: true, opacity: .3, depthWrite: false });
const RAIN = new THREE.InstancedMesh(new THREE.BoxGeometry(.012, .6, .012), rainM, RAIN_N);
RAIN.frustumCulled = false; RAIN.visible = false; scene.add(RAIN);
const RQ = new THREE.Quaternion(), RS = new THREE.Vector3(1, 1, 1);
function rain(k = 1, o = {}) {          // call after the camera is set. o.size: half-size of the box of rain; o.speed; o.wind (radians of slant)
  RAIN.visible = k > 0; if (!RAIN.visible) return;
  rainM.opacity = .2 * k; rainM.color.set(o.c ?? 0xc4d2ee);
  const sz = o.size ?? 6, sp = o.speed ?? 16, wind = o.wind ?? .22;
  camera.getWorldDirection(V2);
  const cx = camera.position.x + V2.x * sz * .9, cy = camera.position.y + V2.y * sz * .5, cz = camera.position.z + V2.z * sz * .9;
  RQ.setFromAxisAngle(ZAX, wind); RS.set(1, o.len ?? 1, 1);
  for (let i = 0; i < RAIN_N; i++) {
    const yy = (((hash(i + 3.3) * 2 * sz - NOW * sp) % (2 * sz)) + 2 * sz) % (2 * sz) - sz;
    PP.set(cx + (hash(i) - .5) * 2 * sz - yy * Math.tan(wind), cy + yy, cz + (hash(i + 7.7) - .5) * 2 * sz);
    const ddx = PP.x - camera.position.x, ddy = PP.y - camera.position.y, ddz = PP.z - camera.position.z;
    if (ddx * ddx + ddy * ddy + ddz * ddz < (o.near ?? 2.4) ** 2) PP.y -= 1e4;          // no streaks right at the lens
    M4.compose(PP, RQ, RS); RAIN.setMatrixAt(i, M4);
  }
  RAIN.instanceMatrix.needsUpdate = true;
}
const lightning = (t, at, k = 1) => (pulse(t, at, .05) + pulse(t, at + .16, .04) * .7) * k;   // a double flash

// ---------------------------------------------------------------- toy clouds: flat-shaded blobs in one instanced mesh
function cloudField(parent, n, X, Y, Z, size, color, seed = 1, o = {}) {
  const m = new THREE.MeshStandardMaterial({ color, roughness: 1, flatShading: true, transparent: !!o.alpha, opacity: o.alpha ?? 1 });
  const im = new THREE.InstancedMesh(new THREE.IcosahedronGeometry(1, 1), m, n * 5);
  let k = 0;
  for (let i = 0; i < n; i++) {
    const cx = lerp(X[0], X[1], hash(seed + i * 1.3)), cy = lerp(Y[0], Y[1], hash(seed + i * 2.1)), cz = lerp(Z[0], Z[1], hash(seed + i * 3.7));
    const s = size * (.6 + hash(seed + i * 5.1) * .8);
    for (let j = 0; j < 5; j++) {
      PP.set(cx + (j - 2) * s * .55 + (hash(i * 9 + j) - .5) * s * .4, cy + (hash(i * 11 + j) - .35) * s * .35, cz + (hash(i * 13 + j) - .5) * s * .6);
      const r = s * (.45 + hash(i * 17 + j) * .35) * (j === 2 ? 1.25 : 1);
      SC.set(r * 1.25, r * .7, r); Q.setFromAxisAngle(ZAX, (hash(i * 19 + j) - .5) * .3);
      M4.compose(PP, Q, SC); im.setMatrixAt(k++, M4);
    }
  }
  im.castShadow = false; im.receiveShadow = false; im.frustumCulled = false; parent.add(im);
  return im;
}

// ---------------------------------------------------------------- blocky pines (instanced): a trunk and three stacked tiers
function forest(parent, spots, o = {}) {      // spots: [[x, z, scale], ...]; o.gy(x, z) gives the ground height
  const n = spots.length, tiers = [[1.9, 1.1, 1.0], [1.45, .95, 1.85], [.95, .85, 2.6]];
  const trunk = new THREE.InstancedMesh(new THREE.BoxGeometry(.32, 1.1, .32), pm(o.trunk ?? 0x5a3e2c, { roughness: .9 }), n);
  const tier = tiers.map(() => new THREE.InstancedMesh(rbg(1, 1, 1, .12), pm(0xffffff, { roughness: .85 }), n));
  const col = new THREE.Color();
  spots.forEach(([x, z, s = 1], i) => {
    const y0 = o.gy ? o.gy(x, z) : 0, ry = hash(i * 3.1 + (o.seed ?? 0)) * 1.5;
    Q.setFromAxisAngle(new THREE.Vector3(0, 1, 0), ry);
    M4.compose(PP.set(x, y0 + .55 * s, z), Q, SC.set(s, s, s)); trunk.setMatrixAt(i, M4);
    col.set(o.leaf ?? 0x2f5a3a).offsetHSL((hash(i * 7.7) - .5) * .04, 0, (hash(i * 5.3) - .5) * .08);
    tiers.forEach(([w, h, y], j) => {
      M4.compose(PP.set(x, y0 + y * s, z), Q, SC.set(w * s, h * s, w * s)); tier[j].setMatrixAt(i, M4);
      tier[j].setColorAt(i, col.clone().offsetHSL(0, 0, j * .025));
    });
  });
  for (const m of [trunk, ...tier]) { m.castShadow = o.cast ?? true; m.receiveShadow = true; m.frustumCulled = false; parent.add(m); }
  return { trunk, tier };
}

// ---------------------------------------------------------------- water: a glossy plane whose ripple texture drifts
const rippleTex = pix(256, 256, (g, w, h) => {
  g.fillStyle = "#7c8a96"; g.fillRect(0, 0, w, h);
  for (let k = 0; k < 140; k++) { g.fillStyle = `rgba(235,242,250,${.12 + hash(k) * .25})`; const x = hash(k * 3) * w, y = hash(k * 5) * h; g.fillRect(x, y, 18 + hash(k * 7) * 50, 2); }
});
function waterB(parent, w, d, x, y, z, color = 0x3c4c5a, rep2 = [8, 8]) {
  const t = rep(rippleTex, ...rep2);
  const m = new THREE.MeshStandardMaterial({ color, map: t, roughness: .18, metalness: .25 });
  const o = plane(w, d, m, x, y, z, -Math.PI / 2, 0, parent); o.userData.tex = t; return o;
}
const flowWater = (o, t, vx = 0, vz = .04) => { o.userData.tex.offset.set(t * vx, t * vz); };

// ---------------------------------------------------------------- paper: off-white sheets with a little grain, drawn once
function paperTex(key, w, h, draw, o = {}) {
  return txt(`p|${key}`, w, h, (g) => {
    g.fillStyle = o.bg ?? "#efe7d4"; g.fillRect(0, 0, w, h);
    for (let k = 0; k < 900; k++) { g.fillStyle = `rgba(90,70,40,${hash(k) * .05})`; g.fillRect(hash(k * 3) * w, hash(k * 5) * h, 2 + hash(k * 7) * 3, 2); }
    if (o.fold) { g.fillStyle = "rgba(0,0,0,.05)"; g.fillRect(0, h / 2 - 1, w, 3); }
    draw(g, w, h);
    const vg = g.createRadialGradient(w / 2, h / 2, Math.min(w, h) * .3, w / 2, h / 2, Math.max(w, h) * .75); vg.addColorStop(0, "rgba(0,0,0,0)"); vg.addColorStop(1, "rgba(80,55,20,.18)");
    g.fillStyle = vg; g.fillRect(0, 0, w, h);
  });
}
function sheet(parent, w, h, tex, x, y, z, rz = 0, o = {}) {      // a sheet lying flat on a desk (or standing, with o.up)
  const m = new THREE.MeshStandardMaterial({ map: null, roughness: .8, color: 0xffffff, side: DS });
  LATE.push([m, tex]);
  const s = plane(w, h, m, x, y, z, o.up ? 0 : -Math.PI / 2, 0, parent); s.rotation.z = rz; s.castShadow = !!o.cast;
  if (o.up) s.rotation.set(o.rx ?? 0, o.ry ?? 0, rz);
  return s;
}
const LATEX = {};          // named canvas textures, built after the fonts load (TEXTURES fills it; sheet() looks them up by name)

// ---------------------------------------------------------------- a desk: a wooden top, a lamp and a dark room around it
const woodTex = pix(512, 512, (g, w, h) => {
  g.fillStyle = "#5a3a22"; g.fillRect(0, 0, w, h);
  for (let y = 0; y < h; y += 2) { g.fillStyle = `rgba(${30 + hash(y) * 40},${18 + hash(y * 3) * 20},8,${.25 + .25 * Math.sin(y * .09 + hash(Math.floor(y / 40)) * 6) ** 2})`; g.fillRect(0, y, w, 2); }
  for (let k = 0; k < 30; k++) { g.fillStyle = "rgba(20,10,4,.2)"; g.fillRect(0, hash(k) * h, w, 1); }
});
function deskB(parent, x, z, w = 14, d = 9) {
  const g = grp(parent, x, 0, z);
  plane(w, d, new THREE.MeshStandardMaterial({ map: rep(woodTex, 2, 1.4), roughness: .5 }), 0, 0, 0, -Math.PI / 2, 0, g);
  bx(w + .4, .5, d + .4, 0x3a2414, 0, -.26, 0, g);
  return g;
}

// ---------------------------------------------------------------- a route that draws itself across a map (instanced dashes)
function routeB(parent, pts, o = {}) {     // pts: [[x, z], ...] on a map lying at height y
  const y = o.y ?? .02, seg = [];
  for (let i = 0; i < pts.length - 1; i++) {
    const [ax, az] = pts[i], [bx2, bz] = pts[i + 1], L = Math.hypot(bx2 - ax, bz - az), n = Math.max(1, Math.round(L / (o.dash ?? .22)));
    for (let k = 0; k < n; k++) seg.push([lerp(ax, bx2, (k + .25) / n), lerp(az, bz, (k + .25) / n), Math.atan2(bx2 - ax, bz - az), L / n]);
  }
  const m = new THREE.MeshBasicMaterial({ color: o.c ?? 0xe8463c });
  const im = new THREE.InstancedMesh(new THREE.BoxGeometry(o.w ?? .07, .02, 1), m, seg.length);
  seg.forEach(([x, z, a, l], i) => { Q.setFromAxisAngle(new THREE.Vector3(0, 1, 0), a); M4.compose(PP.set(x, y, z), Q, SC.set(1, 1, l * .55)); im.setMatrixAt(i, M4); });
  im.frustumCulled = false; parent.add(im);
  const total = seg.length;
  return { im, seg, show: (k) => { im.count = Math.max(0, Math.min(total, Math.round(total * k))); }, at: (k) => { const s = seg[Math.max(0, Math.min(total - 1, Math.round((total - 1) * k)))]; return s; } };
}
