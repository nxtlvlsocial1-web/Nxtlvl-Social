
// ---------------------------------------------------------------- sky: blue-hour gradient, afterglow low in the west, faint stars high up
const SUNDIR = v3(-1, -.03, -.25).normalize();
const SKY = new THREE.Mesh(new THREE.SphereGeometry(900, 48, 24), new THREE.ShaderMaterial({
  side: THREE.BackSide, depthWrite: false, fog: false,
  uniforms: { uSun: { value: SUNDIR }, uHz: { value: HZ }, uTime: { value: 0 }, uStar: { value: 1 } },
  vertexShader: "varying vec3 vD; void main(){ vD = normalize(position); gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.); }",
  fragmentShader: `uniform vec3 uSun, uHz; uniform float uTime, uStar; varying vec3 vD;
    float h(vec2 p){ return fract(sin(dot(p, vec2(12.9898, 78.233))) * 43758.5453); }
    void main(){
      vec3 d = normalize(vD); float e = d.y;
      vec3 zen = vec3(.012, .03, .075), mid = vec3(.045, .085, .17), hor = vec3(.15, .2, .3);
      vec3 c = mix(hor, mid, smoothstep(0., .22, e));
      c = mix(c, zen, smoothstep(.18, .85, e));
      float a = max(dot(normalize(d.xz), normalize(uSun.xz)), 0.);
      float ee = max(e, 0.);
      c += vec3(.8, .42, .24) * pow(a, 3.) * exp(-ee * 9.) * .75;
      c += vec3(1., .66, .42) * pow(a, 18.) * exp(-ee * 22.) * .55;
      c += vec3(.25, .18, .3) * exp(-ee * 5.) * .18;                 // a violet band above the haze
      // stars
      vec2 sp = vec2(atan(d.z, d.x), asin(clamp(e, -1., 1.))) * 260.;
      vec2 cell = floor(sp); vec2 f = fract(sp) - .5;
      float r = h(cell);
      float star = step(.9965, r) * smoothstep(.14, .5, e) * smoothstep(.09, 0., length(f)) * (.6 + .4 * sin(uTime * (2. + r * 9.) + r * 40.));
      c += vec3(.8, .88, 1.) * star * 1.6 * uStar;
      c = mix(c, uHz, smoothstep(.02, -.04, e));
      gl_FragColor = vec4(c, 1.);
    }`,
}));
SKY.renderOrder = -10;
scene.add(SKY);

// ---------------------------------------------------------------- terrain: the observer's hilltop, a valley, ridges on the horizon
function th(x, z) {
  const r = Math.hypot(x, z);
  const hill = -5.5 * (1 - Math.exp(-((r / 22) ** 2)));
  const ridge = (fbm(x * .008 + 3.1, z * .008 + 7.3, 5) * 2 - .75) * 15 * ss(r, 70, 230) + 5 * ss(r, 120, 420);
  const det = (fbm(x * .09, z * .09, 4) - .5) * 1.3 * ss(r, 2.5, 30);
  const knoll = (fbm(x * .7, z * .7, 3) - .5) * .05 * ss(r, .4, 2.5);
  return hill + ridge + det + knoll;
}
{
  const RINGS = 170, SEG = 240, pos = [], col = [], idx = [];
  const rOf = (i) => i === 0 ? 0 : .12 * Math.pow(1.051, i) - .1;
  for (let i = 0; i <= RINGS; i++) {
    const r = rOf(i);
    for (let j = 0; j < SEG; j++) {
      const a = j / SEG * Math.PI * 2, x = Math.cos(a) * r, z = Math.sin(a) * r, y = th(x, z);
      pos.push(x, y, z);
      const n = fbm(x * .3 + 9, z * .3 + 2, 3), k = clamp((n - .35) * 2.2);
      const c = new THREE.Color(0x0E1A1B).lerp(new THREE.Color(0x1C222B), k).multiplyScalar(.9 + .2 * hash(i * 977 + j));
      col.push(c.r, c.g, c.b);
    }
  }
  for (let i = 0; i < RINGS; i++) for (let j = 0; j < SEG; j++) {
    const a = i * SEG + j, b = i * SEG + (j + 1) % SEG, c = (i + 1) * SEG + j, d = (i + 1) * SEG + (j + 1) % SEG;
    idx.push(a, c, b, b, c, d);
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute("position", new THREE.Float32BufferAttribute(pos, 3));
  g.setAttribute("color", new THREE.Float32BufferAttribute(col, 3));
  g.setIndex(idx); g.computeVertexNormals();
  scene.add(new THREE.Mesh(g, new THREE.MeshStandardMaterial({ vertexColors: true, roughness: .96, metalness: 0 })));
}

// ---------------------------------------------------------------- town lights in the valley and on the far ridges (they twinkle in the haze)
const TOWN = [];
for (let i = 0; i < 90; i++) {
  const a = -Math.PI / 2 + (hash(i * 3.1) - .5) * 1.9, r = 60 + 260 * hash(i * 7.7) ** 1.4;
  const x = Math.cos(a) * r, z = Math.sin(a) * r;
  // clusters: snap some lights near a few village centres
  const s = glowSprite(hash(i * 5.3) > .8 ? 0xFFF1D8 : 0xFFB866, .5 + 1.4 * (r / 320), scene);
  s.position.set(x, th(x, z) + .25, z);
  s.material.fog = true;
  TOWN.push([s, hash(i * 11.9) * 40, .35 + .5 * hash(i * 2.2)]);
}

// ---------------------------------------------------------------- grass and rocks around the post (seen in the outside shots)
const GRASS = (() => {
  const N = 3200, blade = new THREE.BufferGeometry();
  blade.setAttribute("position", new THREE.Float32BufferAttribute([-.004, 0, 0, .004, 0, 0, 0, 1, 0], 3));
  blade.setAttribute("uv", new THREE.Float32BufferAttribute([0, 0, 1, 0, .5, 1], 2));
  blade.computeVertexNormals();
  const m = new THREE.MeshStandardMaterial({ color: 0x3A5048, roughness: .9, side: THREE.DoubleSide });
  const uT = { value: 0 };
  m.onBeforeCompile = (sh) => {
    sh.uniforms.uT = uT;
    sh.vertexShader = "uniform float uT;\n" + sh.vertexShader.replace("#include <begin_vertex>",
      "#include <begin_vertex>\n vec4 ip = instanceMatrix * vec4(0.,0.,0.,1.); float sw = sin(uT * 2.1 + ip.x * 9. + ip.z * 7.) * .5 + sin(uT * 3.7 + ip.x * 23.) * .25; transformed.x += sw * .35 * uv.y * uv.y; transformed.z += sw * .15 * uv.y;");
  };
  const im = new THREE.InstancedMesh(blade, m, N);
  const M = new THREE.Matrix4(), Q = new THREE.Quaternion(), S = new THREE.Vector3();
  for (let i = 0; i < N; i++) {
    const a = hash(i * 1.37) * Math.PI * 2, r = .5 + 7 * hash(i * 4.41) ** 1.3;
    const x = Math.cos(a) * r, z = Math.sin(a) * r, h = .02 + .035 * hash(i * 9.1);
    Q.setFromEuler(new THREE.Euler((hash(i * 2.9) - .5) * .5, hash(i * 6.6) * Math.PI, (hash(i * 3.3) - .5) * .5));
    M.compose(v3(x, th(x, z) - .003, z), Q, S.set(1, h, 1));
    im.setMatrixAt(i, M);
  }
  scene.add(im);
  return uT;
})();
for (let i = 0; i < 26; i++) {
  const a = hash(i * 8.8) * Math.PI * 2, r = .35 + 5 * hash(i * 1.9), x = Math.cos(a) * r, z = Math.sin(a) * r, s = .02 + .07 * hash(i * 4.4);
  const k = mesh(new THREE.DodecahedronGeometry(s, 0), clay(0x2A3038, { roughness: .95, flatShading: true }), x, th(x, z) + s * .2, z);
  k.scale.set(1, .55, 1.2); k.rotation.set(hash(i) * 3, hash(i * 2) * 3, 0);
}

// ---------------------------------------------------------------- the stationary observer: a sensor head on a pan-tilt mount, on a tripod
const OBS = new THREE.Group(); scene.add(OBS);
const EYE = v3(0, .3, 0);                              // the sensor's eye (the observer view is shot from here)
const PAN = new THREE.Group(), TILT = new THREE.Group();
let OBS_LED;
{
  PARENT = OBS;
  const dark = metal(0x3A4047, .45), matte = clay(0x262B31, { roughness: .8 }), white = clay(0xD6DADE, { roughness: .45 }), rubber = clay(0x15181B, { roughness: .9 });
  const top = v3(0, .165, 0);
  for (let k = 0; k < 3; k++) {
    const a = k / 3 * Math.PI * 2 + .4, f = v3(Math.cos(a) * .11, th(Math.cos(a) * .11, Math.sin(a) * .11), Math.sin(a) * .11);
    rod(top, f, .0042, dark);
    const mid = top.clone().lerp(f, .55);
    rod(mid, v3(0, .085, 0), .0022, dark);                      // spreader
    cyl(.007, .009, .008, rubber, f.x, f.y + .004, f.z);
  }
  cyl(.012, .012, .018, matte, 0, .165, 0);
  cyl(.0065, .0065, .1, dark, 0, .215, 0);                       // mast
  cyl(.017, .019, .012, matte, 0, .268, 0);                      // pan base
  OBS.add(PAN); PAN.position.set(0, .274, 0);
  PARENT = PAN;
  cyl(.02, .02, .006, dark, 0, 0, 0, 24);
  rbox(.008, .042, .022, dark, -.042, .022, 0, .003);           // yoke arms
  rbox(.008, .042, .022, dark, .042, .022, 0, .003);
  rbox(.092, .007, .024, dark, 0, .003, 0, .003);
  PAN.add(TILT); TILT.position.set(0, EYE.y - .274, 0);
  PARENT = TILT;
  rbox(.074, .046, .066, white, 0, 0, .004, .008);              // housing
  rbox(.078, .012, .07, matte, 0, .026, .002, .004);            // sun shield
  cyl(.017, .017, .02, matte, 0, 0, -.034, 28, { rx: Math.PI / 2 });          // lens barrel
  cyl(.0145, .0145, .002, new THREE.MeshStandardMaterial({ color: 0x0A1A2C, roughness: .05, metalness: .2, envMapIntensity: 1 }), 0, 0, -.0445, 28, { rx: Math.PI / 2 });
  cyl(.019, .017, .008, matte, 0, 0, -.046, 28, { rx: Math.PI / 2, open: true });
  rbox(.03, .02, .006, matte, .015, -.005, .038, .002);         // back panel
  OBS_LED = glowSprite(BLUE, .035, TILT); OBS_LED.position.set(-.022, .008, .039);
  mesh(new THREE.SphereGeometry(.0032, 10, 8), glow(BLUE), -.022, .008, .037);
  PARENT = OBS;
  // a field case on the ground, cabled to the mast
  rbox(.08, .045, .055, clay(0x3B4249, { roughness: .7 }), .16, th(.16, .07) + .022, .07, .006);
  rbox(.05, .006, .02, dark, .16, th(.16, .07) + .047, .07, .003);
  const cable = new THREE.CatmullRomCurve3([v3(.13, th(.13, .06) + .01, .06), v3(.07, th(.07, .03) + .002, .03), v3(.02, .02, .01), v3(.004, .12, 0), v3(.004, .2, 0)]);
  add(new THREE.Mesh(new THREE.TubeGeometry(cable, 30, .0022, 6), rubber));
  PARENT = scene;
}
