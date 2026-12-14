
// ---------------------------------------------------------------- the observer's fixed view, and points placed by where they sit in it
const POV = { fov: 40, pitch: 10.5 * Math.PI / 180, yaw: 0 };
const POVCAM = new THREE.PerspectiveCamera(POV.fov, W / H, NEAR, FAR);
POVCAM.position.copy(EYE); POVCAM.rotation.order = "YXZ"; POVCAM.rotation.set(POV.pitch, POV.yaw, 0);
POVCAM.updateMatrixWorld(); POVCAM.updateProjectionMatrix();
// screen pixel (sx, sy) in the observer view, at distance d from the eye -> world point
function scr(sx, sy, d) {
  const p = v3(sx / (W / 2) - 1, 1 - sy / (H / 2), .5).unproject(POVCAM);
  return p.sub(EYE).normalize().multiplyScalar(d).add(EYE);
}

// ---------------------------------------------------------------- the aircraft's flight: in from the lower right, up into the cloud bank,
// a hidden turn inside it, and out of its base heading down and toward the observer
const PATH = new THREE.CatmullRomCurve3([
  [1150, 1100, 44], [900, 990, 44], [760, 870, 45], [620, 760, 47], [470, 650, 51], [330, 600, 56], [245, 665, 57],
  [292, 780, 52], [360, 862, 45], [300, 950, 42], [220, 1030, 40], [120, 1120, 38],
].map(([x, y, d]) => scr(x, y, d)), false, "centripetal");
PATH.arcLengthDivisions = 2000;
const pathAt = (u, out = new THREE.Vector3()) => PATH.getPointAt(clamp(u, 0, 1), out);
const tanAt = (u, out = new THREE.Vector3()) => PATH.getTangentAt(clamp(u, 0, 1), out);
