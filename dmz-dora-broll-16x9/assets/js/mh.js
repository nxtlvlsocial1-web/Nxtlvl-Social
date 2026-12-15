// Realistic human figures: the MakeHuman base mesh, its default skeleton and a few hair / clothes proxies (all CC0),
// packed by build/mh_pack.py into assets/mh/. Figures are posed in code, every frame, as a pure function of time.
//
// Conventions: "model space" is the figure's own space in decimetres, Y up, +Z forward, the figure's left at +X, with
// the pelvis at the origin. Every skeleton joint has an identity rest rotation, so a joint's local axes are the model
// axes until a parent turns. Poses are written as model-space directions (aim) or model-space orientations (orient).
import * as THREE from "three";

const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z);
const _q1 = new THREE.Quaternion(), _q2 = new THREE.Quaternion(), _q3 = new THREE.Quaternion();
const _v1 = V(), _v2 = V(), _v3 = V(), _v4 = V(), _v5 = V(), _e = new THREE.Euler();
const AX = V(1, 0, 0), AY = V(0, 1, 0), AZ = V(0, 0, 1);
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const sm = (x) => x * x * (3 - 2 * x);
const ss = (t, a, b) => sm(clamp((t - a) / (b - a)));
const lerp = (a, b, x) => a + (b - a) * x;
const fr = (x) => x - Math.floor(x);

export async function loadMH(base) {
  const [man, buf] = await Promise.all([fetch(base + "mh.json").then((r) => r.json()), fetch(base + "mh.bin").then((r) => r.arrayBuffer())]);
  const files = new Set(Object.values(man.skins));
  for (const p of Object.values(man.parts)) { if (p.d) files.add(p.d); if (p.n) files.add(p.n); }
  const loader = new THREE.TextureLoader(), tex = {};
  await Promise.all([...files].map(async (f) => {
    const t = await loader.loadAsync(base + "tex/" + f);
    t.colorSpace = /_n\./.test(f) ? THREE.NoColorSpace : THREE.SRGBColorSpace; t.anisotropy = 4; tex[f] = t;
  }));
  const f32 = (a) => new Float32Array(buf, a[0], a[1]), u16 = (a) => new Uint16Array(buf, a[0], a[1]);
  const GEO = new Map();
  const geo = (key, v) => {
    let g = GEO.get(key + "@" + v); if (g) return g;
    const p = man.parts[key], sh = p.shape[v]; if (!sh) throw new Error(`no ${key} for body ${v}`);
    g = new THREE.BufferGeometry();
    g.setAttribute("position", new THREE.BufferAttribute(f32(sh.pos), 3));
    g.setAttribute("normal", new THREE.BufferAttribute(f32(sh.nrm), 3));
    g.setAttribute("uv", new THREE.BufferAttribute(f32(p.uv), 2));
    g.setAttribute("skinIndex", new THREE.BufferAttribute(u16(p.si), 4));
    g.setAttribute("skinWeight", new THREE.BufferAttribute(f32(p.sw), 4));
    g.setIndex(new THREE.BufferAttribute(u16(p.idx), 1));
    g.boundingSphere = new THREE.Sphere(V(), 14);
    GEO.set(key + "@" + v, g); return g;
  };
  // the body with the faces a set of garments covers taken out
  const bodyGeo = (wear, v) => {
    const hid = wear.filter((k) => man.parts[k].del).sort(), key = "body@" + v + "|" + hid.join(",");
    let g = GEO.get(key); if (g) return g;
    const b = geo("body", v); if (!hid.length) return b;
    const mask = new Uint8Array(Math.ceil(man.nBase / 8));
    for (const k of hid) { const d = new Uint8Array(buf, man.parts[k].del[0], man.parts[k].del[1]); for (let i = 0; i < d.length; i++) mask[i] |= d[i]; }
    const orig = u16(man.parts.body.orig), idx = b.index.array, gone = (i) => { const o = orig[i]; return (mask[o >> 3] >> (o & 7)) & 1; }, out = [];
    for (let i = 0; i < idx.length; i += 3) if (!(gone(idx[i]) && gone(idx[i + 1]) && gone(idx[i + 2]))) out.push(idx[i], idx[i + 1], idx[i + 2]);
    g = new THREE.BufferGeometry();
    for (const a of ["position", "normal", "uv", "skinIndex", "skinWeight"]) g.setAttribute(a, b.getAttribute(a));
    g.setIndex(new THREE.BufferAttribute(new Uint16Array(out), 1)); g.boundingSphere = b.boundingSphere;
    GEO.set(key, g); return g;
  };
  // rest pose per body: model-space position of every joint ("name" is the pivot, "name|tail" the far end of that bone)
  for (const v of Object.values(man.variants)) {
    const rest = v.rest = {}, abs = [];
    man.bones.forEach((b, i) => { abs[i] = V(...v.pos[i]); if (b.p >= 0) abs[i].add(abs[b.p]); });
    man.bones.forEach((b, i) => { if (b.n.endsWith("____head")) rest[b.n.slice(0, -8)] = abs[i]; else rest[b.n + "|tail"] = abs[i]; });
  }
  return { man, tex, geo, bodyGeo };
}

const CHILD = { upperarm01: "lowerarm01", lowerarm01: "wrist", upperleg01: "lowerleg01", lowerleg01: "foot" };

export function makeHuman(MH, spec) {
  const { man } = MH, vk = spec.body || "am", vr = man.variants[vk], rest = vr.rest;
  const root = new THREE.Group(), rig = new THREE.Group(); root.add(rig);
  const k = (spec.height || vr.height * man.unit) / (vr.height * man.unit), s = man.unit * k;
  rig.scale.set(s * (spec.wide || 1), s, s * (spec.deep || spec.wide || 1)); rig.position.y = -vr.feetY * s;
  const bones = man.bones.map((b, i) => { const o = new THREE.Bone(); o.name = b.n; o.position.set(...vr.pos[i]); return o; });
  const j = {};
  man.bones.forEach((b, i) => { (b.p >= 0 ? bones[b.p] : rig).add(bones[i]); if (b.n.endsWith("____head")) j[b.n.slice(0, -8)] = bones[i]; });
  root.updateMatrixWorld(true);
  const skeleton = new THREE.Skeleton(bones), meshes = {};
  const part = (key, g, m, order = 0) => {
    const mesh = new THREE.SkinnedMesh(g, m); mesh.frustumCulled = false; mesh.castShadow = true; mesh.receiveShadow = true; mesh.renderOrder = order;
    rig.add(mesh); mesh.updateMatrixWorld(true); mesh.bind(skeleton, mesh.matrixWorld); meshes[key] = mesh; return mesh;
  };
  const wear = (spec.wear || []).map((w) => (typeof w === "string" ? { part: w } : w));
  const env = spec.env || null;
  part("body", MH.bodyGeo(wear.map((w) => w.part), vk), new THREE.MeshStandardMaterial({ map: MH.tex[man.skins[spec.skin || "young_asian_male"]], color: spec.skinTint || 0xffffff, roughness: .52, metalness: 0, envMap: env, envMapIntensity: .25 }));
  part("eyes", MH.geo("eyes", vk), new THREE.MeshStandardMaterial({ map: MH.tex[man.parts.eyes.d], roughness: .12, metalness: 0, envMap: env, envMapIntensity: .9 }));
  const thin = (key, color) => part(key, MH.geo(key, vk), new THREE.MeshStandardMaterial({ map: MH.tex[man.parts[key].d], color, roughness: .8, transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2 }), 2);
  thin(spec.brows || "brow1", spec.browColor || 0x1a1512); thin("lash", 0x0c0a09);
  meshes[spec.brows || "brow1"].castShadow = false; meshes.lash.castShadow = false;
  if (spec.hair) part("hair", MH.geo(spec.hair, vk), new THREE.MeshStandardMaterial({ map: MH.tex[man.parts[spec.hair].d], color: spec.hairColor || 0x4a4542, roughness: .62, metalness: 0, alphaTest: .3, alphaToCoverage: true, side: THREE.DoubleSide, envMap: env, envMapIntensity: .2 }), 1);
  for (const w of wear) {
    const p = man.parts[w.part];
    part(w.part, MH.geo(w.part, vk), new THREE.MeshStandardMaterial({ map: w.map || MH.tex[p.d], normalMap: p.n ? MH.tex[p.n] : null, color: w.color ?? 0xffffff, roughness: w.rough ?? .86, metalness: 0,
      alphaTest: p.alpha ? .5 : 0, side: p.alpha || w.double ? THREE.DoubleSide : THREE.FrontSide, envMap: env, envMapIntensity: .12 }));
  }

  // rest directions and lengths used by aim() and the two-bone solvers
  const dir = {}, len = {};
  for (const S of ["L", "R"]) {
    for (const a in CHILD) { const d = rest[`${CHILD[a]}.${S}`].clone().sub(rest[`${a}.${S}`]); len[`${a}.${S}`] = d.length(); dir[`${a}.${S}`] = d.normalize(); }
    for (let f = 1; f <= 5; f++) {
      const p = [1, 2, 3].map((n) => rest[`finger${f}-${n}.${S}`]); p.push(rest[`finger${f}-3.${S}|tail`]);
      const a = p[1].clone().sub(p[0]).cross(_v1.copy(p[2]).sub(p[1])).add(p[2].clone().sub(p[1]).cross(_v1.copy(p[3]).sub(p[2])));
      dir[`curl${f}.${S}`] = a.lengthSq() > 1e-8 ? a.normalize() : (dir[`curl${f - 1}.${S}`] || V(S === "L" ? 1 : -1, 0, 0));
    }
  }
  // rest hand frame: where the fingers point and which way the palm faces (the side the fingers curl towards)
  const handRest = {};
  for (const S of ["L", "R"]) {
    const d = rest[`finger3-1.${S}`].clone().sub(rest[`wrist.${S}`]).normalize(), n = dir[`curl3.${S}`].clone().cross(d).normalize();
    handRest[S] = { d, n, inv: new THREE.Quaternion().setFromRotationMatrix(new THREE.Matrix4().makeBasis(d, n, d.clone().cross(n))).invert() };
  }
  const posed = new Set();
  const H = { root, rig, j, meshes, spec, k, s, rest, dir, len, skeleton, handRest };
  const touch = (name) => { posed.add(name); return j[name]; };

  // model-space position / orientation of a bone under the current pose
  const xf = (bone, pos, quat) => { pos.set(0, 0, 0); quat.identity(); for (let b = bone; b && b.isBone; b = b.parent) { pos.applyQuaternion(b.quaternion).add(b.position); quat.premultiply(b.quaternion); } };
  H.pos = (name, out = V()) => { xf(j[name], out, _q3); return out; };
  H.reset = () => { for (const n of posed) j[n].quaternion.identity(); posed.clear(); j.root.position.set(0, 0, 0); };
  // turn a joint in its parent's frame (rest axes), Euler angles
  H.turn = (name, x = 0, y = 0, z = 0, order = "YXZ") => { touch(name).quaternion.setFromEuler(_e.set(x, y, z, order)); };
  // give a joint a model-space orientation (identity = as at rest, whatever the parents are doing)
  H.orient = (name, q) => { const b = touch(name); xf(b.parent, _v1, _q1); b.quaternion.copy(_q1.invert()).multiply(q); };
  // point the bone that starts at this joint along a model-space direction, with an optional roll about its own axis
  H.aim = (name, d, roll = 0) => {
    _q2.setFromUnitVectors(dir[name], _v2.copy(d).normalize());
    if (roll) _q2.multiply(_q3.setFromAxisAngle(dir[name], roll));
    const b = touch(name); xf(b.parent, _v1, _q1); b.quaternion.copy(_q1.invert()).multiply(_q2);
  };
  // two-bone reach: joint a (upper) and b (lower) so the end lands on a model-space target; hint = where the middle joint bends to
  const reach = (a, b, target, hint, endAt) => {
    const o = H.pos(a, _v3), L1 = len[a], L2 = len[b];
    const to = _v4.copy(target).sub(o), d = clamp(to.length(), .05, (L1 + L2) * .9985); to.normalize();
    const x = (L1 * L1 - L2 * L2 + d * d) / (2 * d), h = Math.sqrt(Math.max(L1 * L1 - x * x, 0));
    const bend = _v5.copy(hint).addScaledVector(to, -hint.dot(to)); if (bend.lengthSq() < 1e-6) bend.set(0, 0, 1); bend.normalize();
    const mid = V().copy(o).addScaledVector(to, x).addScaledVector(bend, h), end = V().copy(o).addScaledVector(to, d);
    H.aim(a, _v2.copy(mid).sub(o)); H.aim(b, V().copy(end).sub(mid));
    if (endAt) endAt.copy(end); return mid;
  };
  // leg: ankle to a model-space point, foot yaw (toe-out, +ve = outwards) and pitch (+ve = toes down)
  H.leg = (S, ankle, yaw = 0, pitch = 0, kneeOut = 0) => {
    const sg = S === "L" ? 1 : -1;
    reach(`upperleg01.${S}`, `lowerleg01.${S}`, ankle, _v1.set(sg * (kneeOut + .5 * yaw), 0, 1).normalize().clone());
    H.orient(`foot.${S}`, _q2.setFromEuler(_e.set(pitch, sg * yaw, 0, "YXZ")));
  };
  // arm: wrist to a model-space point; the elbow bends towards `hint` (default: down and back, a little outwards)
  H.hand = (S, wrist, hint) => { const sg = S === "L" ? 1 : -1; return reach(`upperarm01.${S}`, `lowerarm01.${S}`, wrist, hint || _v1.set(sg * .5, -1, -.6).clone()); };
  // arm by directions: upper arm and forearm as model-space directions
  H.arm = (S, up, fore, roll = 0) => { H.aim(`upperarm01.${S}`, up); H.aim(`lowerarm01.${S}`, fore, roll); };
  // hand: fingers along one model-space direction, palm facing another
  H.palm = (S, fingers, palm) => {
    const d = _v4.copy(fingers).normalize(), n = _v5.copy(palm).addScaledVector(d, -palm.dot(d)).normalize();
    const q = new THREE.Quaternion().setFromRotationMatrix(new THREE.Matrix4().makeBasis(d, n, V().copy(d).cross(n))).multiply(handRest[S].inv);
    H.orient(`wrist.${S}`, q);
  };
  // a world-space point in this figure's model space
  H.toModel = (v) => { root.updateMatrixWorld(true); return rig.worldToLocal(v); };
  // finger curl in radians per knuckle (thumb separately)
  H.fingers = (S, curl = .3, thumb = curl * .5, spread = 0) => {
    for (let f = 1; f <= 5; f++) for (let n = 1; n <= 3; n++) {
      const c = f === 1 ? thumb : curl * (n === 1 ? .9 : 1.1) * (1 + .08 * (f - 3));
      touch(`finger${f}-${n}.${S}`).quaternion.setFromAxisAngle(dir[`curl${f}.${S}`], c);
    }
  };
  // spine: lean (forward +), twist (to the figure's left +), side bend (to its left +), spread over the five spine joints
  H.spine = (lean = 0, twist = 0, side = 0) => { for (const [n, w] of [["spine05", .16], ["spine04", .2], ["spine03", .22], ["spine02", .22], ["spine01", .2]]) H.turn(n, lean * w, twist * w, -side * w); };
  // head and neck: yaw (to the figure's left +), pitch (down +), roll
  H.head = (yaw = 0, pitch = 0, roll = 0) => { for (const [n, w] of [["neck01", .2], ["neck02", .15], ["neck03", .15], ["head", .5]]) H.turn(n, pitch * w, yaw * w, roll * w); };
  H.eyes = (yaw = 0, pitch = 0) => { H.turn("eye.L", pitch, yaw, 0); H.turn("eye.R", pitch, yaw, 0); };
  H.pelvis = (x = 0, y = 0, z = 0, yaw = 0, roll = 0, pitch = 0) => { j.root.position.set(x, y, z); touch("root").quaternion.setFromEuler(_e.set(pitch, yaw, roll, "YXZ")); };
  H.place = (x, y, z, ry = 0) => { root.position.set(x, y, z); root.rotation.y = ry; };
  H.ankleY = rest["foot.L"].y;                       // ankle height in model space when the sole is on the ground
  H.hipX = rest["upperleg01.L"].x;
  return H;
}

// ---------------------------------------------------------------- stock poses
const hangArm = (H, S, swing = 0, o = {}) => {
  const sg = S === "L" ? 1 : -1, out = o.out ?? .1, flex = (o.flex ?? .2) + .3 * Math.max(0, swing) + .08 * Math.max(0, -swing);
  H.arm(S, _v4.set(sg * out, -Math.cos(swing), Math.sin(swing)).clone(), _v5.set(sg * (out - .05), -Math.cos(swing + flex), Math.sin(swing + flex)).clone());
  H.fingers(S, o.curl ?? .32, .12);
};

// Standing, weight mostly on one leg, breathing. o: { t, seed, lean, twist, look:[yaw,pitch], shift (-1..1), arms:false to pose them yourself }
export function stand(H, o = {}) {
  const t = o.t || 0, sd = o.seed || 0, br = Math.sin(t * 1.5 + sd * 3.1), sh = (o.shift ?? .5) + .08 * Math.sin(t * .5 + sd);
  H.reset();
  const off = o.off || [0, 0, 0];
  H.pelvis(.22 * sh + off[0], -.06 - .03 * Math.abs(sh) + (o.drop || 0) + off[1], off[2], .02 * Math.sin(t * .4 + sd * 2) + (o.turn || 0), -.035 * sh, 0);
  const w = o.width ?? .95, a = H.ankleY;
  H.leg("L", _v1.set(w + .05 * sh, a, H.rest["foot.L"].z + (o.footL || 0)).clone(), .16, 0, .06);
  H.leg("R", _v1.set(-w + .05 * sh, a, H.rest["foot.R"].z + (o.footR || 0)).clone(), .2, 0, .06);
  H.spine((o.lean ?? .03) + .006 * br, o.twist || 0, .05 * sh);
  const lk = o.look || [0, 0];
  H.head(lk[0] + .02 * Math.sin(t * .7 + sd * 5), lk[1] + .01 * br - (o.lean ?? .03) * .5, -.02 * sh);
  if (o.arms !== false) { hangArm(H, "L", .04 + .015 * br, o); hangArm(H, "R", .03 - .015 * br, o); }
}

// Walking. ph = cycle count (one cycle = two steps; the left heel lands at whole numbers).
// o: { cycle: metres covered per cycle, arm: swing scale, look:[yaw,pitch], lean, bounce, arms:false }
export function walk(H, ph, o = {}) {
  const DUTY = .62, cyc = (o.cycle || 1.15) / H.s, st = DUTY * cyc, a = H.ankleY, w = o.width ?? .82, zc = H.rest["foot.L"].z - .35;
  const c1 = Math.cos(2 * Math.PI * ph), s1 = Math.sin(2 * Math.PI * ph), c2 = Math.cos(4 * Math.PI * (ph - .04));
  H.reset();
  const b = o.bounce ?? 1, yawP = -.075 * c1 * b, rollP = .035 * s1 * b;
  H.pelvis(.2 * s1 * b, -.36 - .17 * c2 * b + (o.drop || 0), 0, yawP, rollP, .02);
  for (const S of ["L", "R"]) {
    const u = fr(ph + (S === "L" ? 0 : .5)), sg = S === "L" ? 1 : -1;
    let z, y, p;
    if (u < DUTY) { const q = u / DUTY; z = (.5 - q) * st; y = a + .75 * ss(q, .74, 1); p = -.26 * (1 - ss(q, 0, .14)) + .6 * ss(q, .72, 1); }
    else { const q = (u - DUTY) / (1 - DUTY), e = q - Math.sin(2 * Math.PI * q) / (2 * Math.PI) * .55; z = (-.5 + e) * st; y = a + .75 * (1 - ss(q, 0, .55)) + .95 * Math.sin(Math.PI * q) ** 1.3; p = .6 * (1 - ss(q, 0, .5)) - .26 * ss(q, .55, .95); }
    H.leg(S, _v1.set(sg * w, y, zc + z).clone(), .1, p, .03);
  }
  const tw = .11 * c1 * b + (o.twist || 0);
  H.spine((o.lean ?? .045), tw - yawP, .02 * s1 * b);
  const lk = o.look || [0, 0];
  H.head(lk[0] - tw * .8, lk[1] - (o.lean ?? .045) * .6, -rollP * .5);
  if (o.arms !== false) { const A = .34 * (o.arm ?? 1); hangArm(H, "L", -A * c1 + .05, o); hangArm(H, "R", A * c1 + .05, o); }
  else { if (o.armL !== false) hangArm(H, "L", -.34 * (o.arm ?? 1) * c1 + .05, o); if (o.armR !== false) hangArm(H, "R", .34 * (o.arm ?? 1) * c1 + .05, o); }
}
