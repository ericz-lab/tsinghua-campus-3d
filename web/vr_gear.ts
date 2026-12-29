/** What is under the rider on the headset page: an electric unicycle and a round glass deck, both built here, and the bicycle of the campus page. */
import * as THREE from "three";
import { RoundedBoxGeometry } from "three/addons/geometries/RoundedBoxGeometry.js";
import { type Figure, type Pose, Rig, V3, about, clamp, pose } from "./figure.ts";
import { MODES, type Spots, strideLength } from "./moves.ts";
import type { Board, Kind } from "./vr_ride.ts";

const std = (color: number, roughness: number, metalness = 0, more: object = {}) => new THREE.MeshStandardMaterial({ color, roughness, metalness, ...more });
const mesh = (g: THREE.BufferGeometry, m: THREE.Material, x = 0, y = 0, z = 0) => { const q = new THREE.Mesh(g, m); q.position.set(x, y, z); q.receiveShadow = true; return q; };

/** metres; the way is +z, the wheel stands on y = 0 */
function unicycle() {
  const all = new THREE.Group(), wheel = new THREE.Group(), black = std(0x201d1b, 0.7), rubber = std(0x0d0d0e, 0.95), grey = std(0x3a3d41, 0.45, 0.6), violet = std(0x86307a, 0.42, 0.05), pad = std(0x222326, 0.9), r = 0.228;
  // the wheel between the shells, with a tread one can see turning
  const tyre = new THREE.TorusGeometry(r - 0.034, 0.034, 14, 48); tyre.rotateY(Math.PI / 2); wheel.add(mesh(tyre, rubber)); const rim = new THREE.CylinderGeometry(r - 0.06, r - 0.06, 0.05, 32); rim.rotateZ(Math.PI / 2); wheel.add(mesh(rim, grey));
  const lug = new THREE.BoxGeometry(0.046, 0.007, 0.012), lugs = new THREE.InstancedMesh(lug, rubber, 30), M = new THREE.Matrix4(); for (let i = 0; i < 30; i++) lugs.setMatrixAt(i, M.makeRotationX((i / 30) * Math.PI * 2).multiply(new THREE.Matrix4().makeTranslation(0, r + 0.001, 0))); wheel.add(lugs); wheel.position.y = r; all.add(wheel);
  // two shells: the outline from the side, narrower on top, drawn out to the side with a soft edge
  const s = new THREE.Shape(); s.moveTo(-0.2, 0.2); s.bezierCurveTo(-0.235, 0.33, -0.215, 0.5, -0.165, 0.6); s.bezierCurveTo(-0.14, 0.655, -0.1, 0.67, -0.05, 0.67); s.lineTo(0.05, 0.67); s.bezierCurveTo(0.1, 0.67, 0.14, 0.655, 0.165, 0.6); s.bezierCurveTo(0.215, 0.5, 0.235, 0.33, 0.2, 0.2); s.bezierCurveTo(0.13, 0.285, 0.06, 0.3, 0, 0.3); s.bezierCurveTo(-0.06, 0.3, -0.13, 0.285, -0.2, 0.2);
  for (const q of [-1, 1]) { const g = new THREE.ExtrudeGeometry(s, { depth: 0.032, bevelEnabled: true, bevelThickness: 0.014, bevelSize: 0.014, bevelSegments: 4, curveSegments: 18 }); g.rotateY(-Math.PI / 2); g.translate(q * 0.062 + 0.016, 0, 0); all.add(mesh(g, black)); all.add(mesh(new RoundedBoxGeometry(0.022, 0.2, 0.2, 4, 0.01), pad, q * 0.096, 0.5, 0.005)); all.add(mesh(new RoundedBoxGeometry(0.006, 0.012, 0.22, 2, 0.003), violet, q * 0.108, 0.5, 0.005)); }
  // the bridge on top with handle and battery gauge
  all.add(mesh(new RoundedBoxGeometry(0.1, 0.05, 0.27, 4, 0.018), black, 0, 0.655, 0)); all.add(mesh(new RoundedBoxGeometry(0.03, 0.018, 0.17, 4, 0.008), grey, 0, 0.722, 0)); for (const z of [-0.076, 0.076]) all.add(mesh(new RoundedBoxGeometry(0.026, 0.05, 0.018, 3, 0.006), grey, 0, 0.7, z));
  all.add(mesh(new RoundedBoxGeometry(0.07, 0.006, 0.02, 2, 0.003), new THREE.MeshBasicMaterial({ color: 0x9fe8b0 }), 0, 0.682, 0.112)); for (const q of [-1, 1]) all.add(mesh(new RoundedBoxGeometry(0.008, 0.006, 0.23, 2, 0.003), violet, q * 0.043, 0.68, 0));
  // light in front, red behind
  all.add(mesh(new RoundedBoxGeometry(0.07, 0.035, 0.02, 3, 0.008), new THREE.MeshBasicMaterial({ color: 0xfff6dc }), 0, 0.57, 0.187)); all.add(mesh(new RoundedBoxGeometry(0.07, 0.02, 0.02, 3, 0.006), new THREE.MeshBasicMaterial({ color: 0xc02018 }), 0, 0.57, -0.187));
  // where the feet stand: plates with grip dots and a coloured rim
  const dot = new THREE.CylinderGeometry(0.0035, 0.0045, 0.004, 6); for (const q of [-1, 1]) { all.add(mesh(new RoundedBoxGeometry(0.115, 0.02, 0.25, 4, 0.008), grey, q * 0.158, 0.145, 0)); all.add(mesh(new RoundedBoxGeometry(0.006, 0.024, 0.23, 2, 0.003), violet, q * 0.217, 0.146, 0)); all.add(mesh(new RoundedBoxGeometry(0.03, 0.06, 0.09, 3, 0.01), grey, q * 0.09, 0.17, 0)); const D = new THREE.InstancedMesh(dot, black, 28); let n = 0; for (let a = 0; a < 4; a++) for (let b = 0; b < 7; b++) D.setMatrixAt(n++, M.makeTranslation(q * (0.122 + a * 0.024), 0.157, -0.1 + b * 0.033)); all.add(D); }
  return { all, wheel, r };
}
/** a round deck to stand on in the air and on the guided way: something at rest near the feet helps against dizziness */
function round() {
  const all = new THREE.Group(), rim = new THREE.TorusGeometry(0.58, 0.022, 12, 72); rim.rotateX(Math.PI / 2); all.add(mesh(rim, std(0x86307a, 0.4, 0.05)));
  const face = new THREE.CylinderGeometry(0.575, 0.575, 0.012, 72); all.add(mesh(face, new THREE.MeshStandardMaterial({ color: 0x2b2830, roughness: 0.25, transparent: true, opacity: 0.55, depthWrite: false }))); const in_ = new THREE.TorusGeometry(0.3, 0.004, 6, 60); in_.rotateX(Math.PI / 2); all.add(mesh(in_, new THREE.MeshBasicMaterial({ color: 0xd9c4e4 }), 0, 0.008, 0));
  const way = new THREE.Shape(); way.moveTo(0, 0.52); way.lineTo(-0.045, 0.43); way.lineTo(0, 0.45); way.lineTo(0.045, 0.43); const w = new THREE.ShapeGeometry(way); w.rotateX(Math.PI / 2); all.add(mesh(w, new THREE.MeshBasicMaterial({ color: 0xd9c4e4, side: THREE.DoubleSide }), 0, 0.009, 0)); return all;
}

export function gears(scene: THREE.Scene, bike: Rig, sun: THREE.Vector3) {
  const v0 = () => new V3(), spots: Spots = { saddle: v0(), gripL: v0(), gripR: v0(), pedalL: v0(), pedalR: v0(), deck: 0.1, half: 0.4, stand: 0.95 };
  const uni = unicycle(), deck = round(), root = new THREE.Group(), Y = new THREE.Vector3(0, 1, 0), at = new THREE.Vector3(), q = new THREE.Quaternion(), turn = new THREE.Quaternion(), one = new THREE.Vector3(1, 1, 1); root.add(uni.all, deck); scene.add(root);
  // a soft shadow on the ground, drawn out away from the sun
  const c = document.createElement("canvas"); c.width = c.height = 64; const g = c.getContext("2d")!, f = g.createRadialGradient(32, 32, 2, 32, 32, 32); f.addColorStop(0, "rgba(0,0,0,.62)"); f.addColorStop(0.45, "rgba(0,0,0,.42)"); f.addColorStop(1, "rgba(0,0,0,0)"); g.fillStyle = f; g.fillRect(0, 0, 64, 64);
  const flat = new THREE.PlaneGeometry(1, 1); flat.rotateX(-Math.PI / 2); const shade = new THREE.Mesh(flat, new THREE.MeshBasicMaterial({ map: new THREE.CanvasTexture(c), transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -6, toneMapped: false })); shade.renderOrder = 2; scene.add(shade); const away = Math.atan2(-sun.x, -sun.z);
  let shown: Kind | undefined, tilt = 0, crank = 0, bar = 0;
  const run = (dt: number, b: Board) => {
    if (b.kind !== shown) { shown = b.kind; uni.all.visible = shown === "euc"; deck.visible = shown === "fly" || shown === "tour"; shade.visible = shown === "euc" || shown === "tour"; bike.show(shown === "bike"); }
    turn.setFromAxisAngle(Y, b.h); at.set(b.x, b.y, b.z); tilt += (Math.max(-0.16, Math.min(0.13, b.acc * 0.045)) - tilt) * (1 - Math.exp(-7 * dt));
    if (shown === "euc") { uni.wheel.rotation.x = (b.way / uni.r) % (Math.PI * 2); q.copy(turn).multiply(about(0, 0, 1, b.roll * 1.1)).multiply(about(1, 0, 0, tilt)); uni.all.matrixAutoUpdate = false; uni.all.matrix.compose(at, q, one); uni.all.matrixWorldNeedsUpdate = true; shade.scale.set(0.5, 1, 0.85); }
    else if (deck.visible) { deck.position.copy(at); deck.position.y += shown === "tour" ? 0.13 : 0; deck.quaternion.copy(turn).multiply(about(0, 0, 1, b.roll * 0.5)); shade.scale.set(1.3, 1, 1.3); }
    else if (shown === "bike") {
      const I = new THREE.Quaternion(), ax = bike.m.steerAxis ?? [0, 0.95, -0.31]; bar += ((b.v > 0.3 ? Math.atan((1.045 * b.w) / Math.max(b.v, 1.5)) : -b.lean * 0.3) * -1 - bar) * (1 - Math.exp(-8 * dt)); if (b.acc > 0.12) crank = (crank + (b.v * dt) / 5.2) % 1; const w = about(1, 0, 0, (b.way / 0.338) % (Math.PI * 2));
      bike.set("frame", I, bike.g("frame")); bike.hang("steer", "frame", about(ax[0]!, ax[1]!, ax[2]!, bar)); bike.hang("wheelF", "steer", w); bike.hang("wheelR", "frame", w); bike.hang("crank", "frame", about(1, 0, 0, crank * Math.PI * 2)); for (const s of ["L", "R"]) { bike.hang("pedal" + s, "crank"); bike.set("pedal" + s, I); } bike.hang("stand", "frame");
      const Q = bike.m.points!, w_ = (n: string, j: string) => bike.fixed(Q[n]!, j); spots.saddle.copy(w_("saddle", "frame")); spots.gripL.copy(w_("gripL", "steer")); spots.gripR.copy(w_("gripR", "steer")); spots.pedalL.copy(w_("pedalTopL", "pedalL")); spots.pedalR.copy(w_("pedalTopR", "pedalR"));
      bike.uFloor.value = b.y; bike.commit(at, q.copy(turn).multiply(about(0, 0, 1, b.roll * 0.8)));
    }
    if (shade.visible) { shade.position.set(b.x + Math.sin(away) * 0.16, b.y + 0.025, b.z + Math.cos(away) * 0.16); shade.rotation.y = shown === "euc" ? b.h : 0; }
  };
  return Object.assign(run, { spots, get crank() { return crank; } });
}
/** The rider's own body, as he sees it when he looks down: the figure of the campus page without its head (that throws only its shadow).
 *  Its head stays where the real one is, so it leans and squats with him; the feet stay on what he rides. */
export class Body {
  private fig?: Figure; private phase = 0; private t = 0; private v = 0; private kind?: Kind; /** height of the head above the ground he rides on */ head = 1.62;
  constructor(private gear: ReturnType<typeof gears>) {}
  wear(f: Figure) { this.fig?.show(false); this.fig = f; f.wear("shoes"); f.show(true, (n) => /^(body|head|hair|shoes)$/.test(n), (n) => n === "head" || n === "hair"); this.gear.spots.stand = f.stand; this.kind = undefined; }
  private pose(k: Kind): Pose {
    const c = { t: this.t, s: 0, v: this.v, dir: 1 as const, phase: this.phase, effort: 0, air: 0, u: 0, at: this.gear.spots }, b = Math.sin(this.t * 1.4);
    if (k === "bike") return { ...MODES.bike.ride({ ...c, v: 0, phase: this.gear.crank }), pr: 20, sr: 16, hr: -20 }; if (k === "walk") return MODES.foot.ride(c);
    if (k === "euc") { const y = 0.158; return pose({ py: y - 0.045 - 0.003 * b, pr: 3, sr: 3, lx: 0.165, rx: -0.165, ly: y, ry: y, lz: -0.03, rz: -0.03, lw: 3, rw: -3, ls: 10, rs: 10, la: 17 + b, ra: 17 + b, lb: 24, rb: 24, fl: 0.35, fr: 0.35 }); }
    const y = k === "tour" ? 0.137 : 0.008, a = k === "fly" ? 26 : 9; return pose({ py: y - 0.014 - 0.003 * b, pr: 1, sr: 2, lx: 0.115, rx: -0.115, ly: y, ry: y, lw: 8, rw: -8, ls: 4, rs: 4, la: a + 2 * b, ra: a - 2 * b, lb: 14, rb: 14, fl: 0.25, fr: 0.25 });
  }
  /** `head`: where the top of his neck is in the world; `hand`: his closed hand, if it steers */
  update(dt: number, b: Board, head: THREE.Vector3, hand?: THREE.Vector3) {
    const f = this.fig; if (!f) return; const k = b.kind, turn = about(0, 1, 0, b.h), at = new V3(b.x, b.y, b.z); this.t += dt; this.v += (b.v - this.v) * Math.min(1, dt * 8); if (k === "walk") this.phase = (this.phase + (b.v * dt) / strideLength(this.v)) % 1;
    if (k !== this.kind) { this.kind = k; const v = this.v; this.v = 0; f.apply(this.pose(k), at, turn); this.v = v; this.head = f.at("head").y - b.y; }
    const R = k === "bike" ? turn.clone().multiply(about(0, 0, 1, b.roll * 0.8)) : turn, back = R.clone().invert(), p = this.pose(k), want = head.clone().sub(at).applyQuaternion(back).add(new V3(0, 0, k === "bike" ? 0 : -0.085)) /* a little behind the eyes, so that one sees one's feet */, err = () => want.clone().sub(f.at("head").clone().sub(at).applyQuaternion(back));
    if (hand) { const h = hand.clone().sub(at).applyQuaternion(back); p.tr = 1; p.bx = clamp(h.x, -0.6, 0.3); p.by = clamp(h.y, 0.7, 1.9); p.bz = clamp(h.z - 0.1, 0.1, 0.6); p.fr = 0.7; }
    f.uFloor.value = b.kind === "fly" ? -50 : b.y; f.apply(p, at, R); let e = err(); const bike = k === "bike", tip = (v: number, a: number, z: number) => clamp(v * 58, -a, z); p.pr += tip(e.z, 14, 26); p.pl += tip(e.x, 16, 16); p.hr = 0; f.apply(p, at, R); e = err(); const s = bike ? 0.05 : 0.3; p.px += clamp(e.x, -s, s); p.pz += clamp(e.z, -s, s); p.py += clamp(e.y, bike ? -0.04 : -0.7, 0.04); f.apply(p, at, R);
  }
}
/** the highest thing on every 2 m, from the triangles of the buildings: flying keeps above it */
export function roofs(groups: THREE.Object3D[], box: [number, number, number, number]) {
  const S = 2, [x0, z0, x1, z1] = box, w = Math.ceil((x1 - x0) / S), h = Math.ceil((z1 - z0) / S), H = new Float32Array(w * h), a = new THREE.Vector3(), b = new THREE.Vector3(), c = new THREE.Vector3();
  const mark = (x: number, y: number, z: number) => { const i = Math.floor((x - x0) / S), j = Math.floor((z - z0) / S); if (i >= 0 && j >= 0 && i < w && j < h && y > H[j * w + i]!) H[j * w + i] = y; };
  for (const g of groups) { g.updateWorldMatrix(true, true); g.traverse((o) => { const m = o as THREE.Mesh; if (!m.isMesh) return; const p = m.geometry.attributes.position!, I = m.geometry.index, n = I ? I.count : p.count; for (let i = 0; i < n; i += 3) { const [A, B, C] = I ? [I.getX(i), I.getX(i + 1), I.getX(i + 2)] : [i, i + 1, i + 2]; a.fromBufferAttribute(p, A).applyMatrix4(m.matrixWorld); b.fromBufferAttribute(p, B).applyMatrix4(m.matrixWorld); c.fromBufferAttribute(p, C).applyMatrix4(m.matrixWorld); if (Math.max(a.y, b.y, c.y) < 6) continue; const k = Math.min(60, Math.max(1, Math.ceil(Math.max(Math.hypot(a.x - b.x, a.z - b.z), Math.hypot(b.x - c.x, b.z - c.z), Math.hypot(a.x - c.x, a.z - c.z)) / 1.4))); for (let u = 0; u <= k; u++) for (let v = 0; v <= k - u; v++) { const s = u / k, t = v / k, r = 1 - s - t; mark(a.x * r + b.x * s + c.x * t, a.y * r + b.y * s + c.y * t, a.z * r + b.z * s + c.z * t); } } }); }
  return (x: number, z: number) => { const i = Math.floor((x - x0) / S), j = Math.floor((z - z0) / S); let y = 0; for (let q = -1; q <= 1; q++) for (let p = -1; p <= 1; p++) { const e = i + p, f = j + q; if (e >= 0 && f >= 0 && e < w && f < h) y = Math.max(y, H[f * w + e]!); } return y; };
}
