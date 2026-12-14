
// ---------------------------------------------------------------- the cloud bank: soft lit puffs inside a few ellipsoid lobes
// lobes: [screen x, screen y, distance, rx, ry, rz] (placed by where they sit in the observer view)
const LOBES = [
  [440, 640, 53, 5.6, 3.2, 5.2], [262, 602, 56, 4.2, 3.0, 4.6], [600, 702, 50, 3.0, 2.2, 3.4], [420, 520, 57, 4.4, 2.5, 4.0],
  [150, 700, 55, 3.2, 2.3, 3.2], [330, 782, 52, 4.2, 1.7, 3.6], [520, 455, 60, 3.0, 2.0, 3.0], [770, 575, 59, 2.1, 1.5, 2.2],
  [55, 575, 58, 2.6, 1.9, 2.6], [690, 620, 56, 2.4, 1.9, 2.6],
].map(([x, y, d, rx, ry, rz]) => ({ c: scr(x, y, d), r: v3(rx, ry, rz) }));
const CLOUD = new THREE.Group(); scene.add(CLOUD);
const PUFF = [];
let CY0 = 1e9, CY1 = -1e9, CX = 0;
for (const L of LOBES) { CY0 = Math.min(CY0, L.c.y - L.r.y); CY1 = Math.max(CY1, L.c.y + L.r.y); CX += L.c.x / LOBES.length; }
{
  // four puff textures: cauliflower billows (several round lumps, each lit from above and shaded underneath),
  // edges eroded by fbm, fine detail on top
  const PT = [0, 1, 2, 3].map((k) => cvs(256, 256, (g, w) => {
    const im = g.createImageData(w, w);
    const lumps = [];
    for (let i = 0; i < 8; i++) {
      const an = hash(k * 31 + i * 7.1) * Math.PI * 2, rr = .42 * Math.sqrt(hash(k * 13 + i * 3.3));
      lumps.push([Math.cos(an) * rr, Math.sin(an) * rr * .8 + .05, .26 + .2 * hash(k * 5 + i * 9.7)]);
    }
    lumps.push([0, .05, .5]);
    for (let y = 0; y < w; y++) for (let x = 0; x < w; x++) {
      const dx = (x - w / 2) / (w / 2), dy = (y - w / 2) / (w / 2);
      let dens = 0, top = 0;
      for (const [lx, ly, lr] of lumps) {
        const q = Math.hypot(dx - lx, dy - ly) / lr, wgt = Math.exp(-q * q * 2.4);
        dens += wgt; top += wgt * clamp(.5 - (dy - ly) / lr * .45);
      }
      top /= Math.max(dens, 1e-4);
      const n = fbm(x / 30 + k * 17.3, y / 30 + k * 5.1, 5), n2 = fbm(x / 11 + k * 3.7, y / 11 + 9, 3);
      const a = smr(clamp((dens * .9 + (n - .5) * .5 - .12) / .7)) * clamp(1.3 - Math.hypot(dx, dy) * 1.05);
      const sh = .64 + .28 * top + .1 * (n2 - .5) + .06 * (n - .5);
      const i = (y * w + x) * 4;
      im.data[i] = im.data[i + 1] = im.data[i + 2] = 255 * clamp(sh);
      im.data[i + 3] = 255 * clamp(a);
    }
    g.putImageData(im, 0, 0);
  }));
  const shadow = new THREE.Color(.1, .12, .19), lit = new THREE.Color(.6, .65, .78), warm = new THREE.Color(1, .6, .42), tmp = new THREE.Color();
  let n = 0;
  for (const L of LOBES) {
    const cnt = Math.round(10 + L.r.x * L.r.y * L.r.z * .45);
    for (let i = 0; i < cnt; i++, n++) {
      // a point inside the lobe, biased to its core
      let p;
      for (let tries = 0; tries < 20; tries++) {
        const q = v3(hash(n * 3.1 + tries) * 2 - 1, hash(n * 5.7 + tries) * 2 - 1, hash(n * 7.3 + tries) * 2 - 1);
        if (q.lengthSq() <= 1) { p = q.multiplyScalar(.8).multiply(L.r).add(L.c); break; }
      }
      if (!p) p = L.c.clone();
      const size = (1.9 + 2.6 * hash(n * 9.9)) * (.75 + .25 * Math.min(L.r.x, L.r.y) / 3);
      const light = .2 + .8 * smr(clamp((p.y - CY0) / (CY1 - CY0)));
      const west = clamp(.5 - (p.x - CX) / 14);
      tmp.copy(shadow).lerp(lit, light);
      tmp.r += warm.r * west * light * .3 + warm.r * (1 - light) * west * .08;
      tmp.g += warm.g * west * light * .3 + warm.g * (1 - light) * west * .08;
      tmp.b += warm.b * west * light * .3 + warm.b * (1 - light) * west * .08;
      // moonlit silver lining on the outer puffs, and the towns' sodium glow on the undersides
      const qe = clamp(Math.hypot((p.x - L.c.x) / L.r.x, (p.y - L.c.y) / L.r.y, (p.z - L.c.z) / L.r.z) / .8);
      tmp.r += .16 * qe * qe * light; tmp.g += .18 * qe * qe * light; tmp.b += .24 * qe * qe * light;
      const und = (1 - light) ** 2;
      tmp.r += .1 * und; tmp.g += .055 * und; tmp.b += .02 * und;
      const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: PT[n % 4], color: tmp.clone(), transparent: true, depthWrite: false, fog: true }));
      s.position.copy(p); s.scale.set(size, size, 1);
      s.material.rotation = hash(n * 4.2) * Math.PI * 2;
      CLOUD.add(s);
      PUFF.push({ s, a: .62 + .3 * hash(n * 6.1), rot: (hash(n * 8.3) - .5) * .05, size, ph: hash(n * 1.3) * 9, r0: s.material.rotation });
    }
  }
  // high thin layers far off, for depth
  for (let i = 0; i < 9; i++) {
    const p = scr(-200 + 1500 * hash(i * 2.7), 300 + 520 * hash(i * 3.9), 170 + 120 * hash(i * 5.5));
    const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: PT[i % 4], color: new THREE.Color(.36, .36, .48).lerp(warm, clamp(.5 - p.x / 220) * .4), transparent: true, depthWrite: false, fog: true }));
    s.position.copy(p); s.scale.set(45 + 40 * hash(i * 7.1), 5 + 4 * hash(i * 1.1), 1);
    CLOUD.add(s);
    PUFF.push({ s, a: .16 + .12 * hash(i * 4.4), rot: 0, size: 0, ph: 0, far: true });
  }
}
// how much of the cloud lies on the line from a to b (0 clear .. 1 hidden): chord length through each lobe
function occ(b, a = EYE) {
  let o = 0;
  for (const L of LOBES) {
    const ox = (a.x - L.c.x) / (L.r.x * .82), oy = (a.y - L.c.y) / (L.r.y * .82), oz = (a.z - L.c.z) / (L.r.z * .82);
    const dx = (b.x - a.x) / (L.r.x * .82), dy = (b.y - a.y) / (L.r.y * .82), dz = (b.z - a.z) / (L.r.z * .82);
    const A = dx * dx + dy * dy + dz * dz, B = 2 * (ox * dx + oy * dy + oz * dz), Cc = ox * ox + oy * oy + oz * oz - 1;
    const D = B * B - 4 * A * Cc; if (D <= 0) continue;
    const t0 = clamp((-B - Math.sqrt(D)) / (2 * A)), t1 = clamp((-B + Math.sqrt(D)) / (2 * A));
    o += (t1 - t0) * Math.sqrt(A);
  }
  return clamp(o * 1.4);
}
// where the line from a to b first enters the cloud (fraction 0..1 along it), or 1 if it never does
function occEntry(b, a = EYE) {
  let best = 1;
  for (const L of LOBES) {
    const ox = (a.x - L.c.x) / (L.r.x * .82), oy = (a.y - L.c.y) / (L.r.y * .82), oz = (a.z - L.c.z) / (L.r.z * .82);
    const dx = (b.x - a.x) / (L.r.x * .82), dy = (b.y - a.y) / (L.r.y * .82), dz = (b.z - a.z) / (L.r.z * .82);
    const A = dx * dx + dy * dy + dz * dz, B = 2 * (ox * dx + oy * dy + oz * dz), Cc = ox * ox + oy * oy + oz * oz - 1;
    const D = B * B - 4 * A * Cc; if (D <= 0) continue;
    const t0 = (-B - Math.sqrt(D)) / (2 * A);
    if (t0 >= 0 && t0 < best) best = t0;
  }
  return best;
}
function placeCloud(t, k) {
  // puffs right next to the camera fade out (the mist pass in the grade stands in for them), so a camera inside the
  // cloud still sees the aircraft a few metres away
  const cp = camera.position;
  for (const p of PUFF) {
    const near = p.far ? 1 : ss(p.s.position.distanceTo(cp) - p.size * .35, .5, 3.2);
    p.s.material.opacity = p.a * k * near;
    if (!p.far) { p.s.material.rotation = p.r0 + t * p.rot; const b = 1 + .025 * Math.sin(t * .5 + p.ph); p.s.scale.set(p.size * b, p.size * b, 1); }
  }
}
// how deep a point sits inside the cloud (0 outside .. 1 at a lobe's core)
function cloudDepth(c) {
  let d = 0;
  for (const L of LOBES) {
    const q = Math.hypot((c.x - L.c.x) / (L.r.x * .95), (c.y - L.c.y) / (L.r.y * .95), (c.z - L.c.z) / (L.r.z * .95));
    d = Math.max(d, 1 - q);
  }
  return clamp(d);
}
