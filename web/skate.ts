/** Inline skating through the campus.  First person by default, V shows the whole figure; tricks are on keys (see TRICKS and the chips built in panel()).
 *  Frame: three.js axes, the figure faces +z and its left is +x; `h` is the direction of travel (forward = sin h, cos h), `turn` how far the body is turned out of it.
 *  Every movement is a pose of 40 numbers; poses are mixed, then feet are planted by inverse kinematics.  Figure: web/public/c/skater.json + .bin (blender/skater.py). */
import * as THREE from "three";
import type { CSM } from "three/addons/csm/CSM.js";

type Joint = { name: string; parent: number; p: [number, number, number] };
type Part = { part: string; nv: number; ni: number; pos: number; nor: number; col: number; sid: number; swt: number; idx: number };
type Rows = Record<string, number[][]>;
type World = { trees: { k: string; x: number; y: number; s: number }[]; props: Rows; lawn: { o: number[][]; h: number[][][] }[] };
type Mover = { x: number; y: number; dx: number; dy: number; hl: number; hw: number; heavy: boolean };
export type SkateOptions = { scene: THREE.Scene; csm: CSM; camera: THREE.PerspectiveCamera; dom: HTMLElement; base: string; world: World; blocked: (x: number, z: number) => boolean; inside: (p: number[][], x: number, y: number) => boolean; agents: () => readonly Mover[]; uSun: { value: THREE.Vector3 }; uDark: { value: number }; floor: { step(x: number, z: number): void; at(x: number, z: number): { y: number[]; wet: number[] } }; hint: (s: string) => void; onExit: () => void };

const V3 = THREE.Vector3, Q4 = THREE.Quaternion, { clamp, lerp, damp, smoothstep, degToRad: rad } = THREE.MathUtils, TAU = Math.PI * 2;
// ---------- pose: 40 numbers, angles in degrees, lengths in metres ----------
const K = ["px", "py", "pz", "pr", "pw", "pl", "sr", "sw", "sl", "hr", "hw", "hl", "lx", "ly", "lz", "lw", "lp", "le", "rx", "ry", "rz", "rw", "rp", "re", "ls", "la", "lt", "lb", "rs", "ra", "rt", "rb", "gr", "gl", "lk", "rk"] as const;
type Key = (typeof K)[number]; type Pose = Record<Key, number>;
/** p pelvis: x y z shift, r pitch forward, w turn left, l lean left. s spine, h head likewise. l, r foot: x (from the middle, outward side signed) y lift z, w toes to the left, p toes up, e edge (top to the left).
 *  arms ls la lt lb: swing forward, raise sideways, twist, elbow.  gr gl: hand to its own skate 0..1.  lk rk: knee turned outward */
const REST: Pose = { px: 0, py: -0.07, pz: 0, pr: 10, pw: 0, pl: 0, sr: 10, sw: 0, sl: 0, hr: 0, hw: 0, hl: 0, lx: 0.1, ly: 0, lz: 0.02, lw: 4, lp: 0, le: 0, rx: -0.1, ry: 0, rz: -0.02, rw: -4, rp: 0, re: 0, ls: 12, la: 20, lt: 0, lb: 32, rs: 12, ra: 20, rt: 0, rb: 32, gr: 0, gl: 0, lk: 0, rk: 0 };
const pose = (o: Partial<Pose> = {}): Pose => ({ ...REST, ...o });
const mix = (a: Pose, b: Pose, t: number): Pose => { const o = {} as Pose; for (const k of K) o[k] = a[k] + (b[k] - a[k]) * t; return o; };
const ease = (t: number) => { t = clamp(t, 0, 1); return t * t * (3 - 2 * t); }, sin = Math.sin, cos = Math.cos;

type Ctx = { t: number; s: number; v: number; dir: 1 | -1; phase: number; effort: number; air: number };
type Trick = { key: string; name: string; cap?: number; turn?: number; drag?: number; pose: (c: Ctx) => Pose };
const CUP = 0.8, slope = (d: number) => (Math.atan(d) * 180) / Math.PI;
const TRICKS: Record<string, Trick> = {
  fish: { key: "1", name: "双鱼", cap: 2.3, pose: ({ s, dir }) => { const a = (s / CUP) * TAU, x = 0.075 + 0.085 * (1 + cos(a)), g = slope((-0.085 * sin(a) * TAU) / CUP) * 0.8 * dir; return pose({ py: -0.13 - 0.03 * cos(a), pr: 14, lx: x, rx: -x, lz: 0.05, rz: -0.05, lw: g, rw: -g, le: 10 * sin(a), re: -10 * sin(a), ls: 14, rs: 14, la: 42 + 5 * cos(a), ra: 42 + 5 * cos(a), lb: 40, rb: 40, sw: 4 * sin(a / 2) }); } },
  snake: { key: "2", name: "蛇形", cap: 2.8, pose: ({ s, dir }) => { const w = Math.PI / CUP, A = 0.17, zf = 0.24, f = (z: number) => A * sin((s + dir * z) * w), g = (z: number) => slope(A * w * cos((s + dir * z) * w)) * 0.75 * dir, b = sin(s * w), c = cos(s * w); return pose({ px: 0.05 * b, py: -0.17, pr: 14, pw: 16 * c * dir, sw: -20 * c * dir, lx: f(zf), rx: f(-zf), lz: zf, rz: -zf, lw: g(zf), rw: g(-zf), le: 14 * b, re: 14 * b, la: 52 - 14 * b, ra: 52 + 14 * b, ls: 14, rs: 14, lb: 28, rb: 28 }); } },
  cross: { key: "3", name: "交叉步", cap: 2.5, pose: ({ s, dir }) => { const w = Math.PI / CUP, A = 0.17, c = cos(s * w), g = slope(-A * w * sin(s * w)) * 0.75 * dir; return pose({ py: -0.15 - 0.03 * Math.abs(c), pr: 14, pw: -12 * c, sw: 16 * c, lx: A * c, rx: -A * c, lz: 0.17, rz: -0.17, lw: g, rw: -g, le: 12 * sin(s * w), re: -12 * sin(s * w), la: 48, ra: 48, ls: 14 - 20 * c, rs: 14 + 20 * c, lb: 34, rb: 34 }); } },
  eagle: { key: "5", name: "大一字", turn: 90, pose: ({ t }) => pose({ py: -0.2, pz: -0.05, pr: -6, sr: 6, lx: 0.44, rx: -0.44, lz: 0, rz: 0, lw: 84, rw: -84, lk: 62, rk: 62, ls: 0, rs: 0, la: 82 + 3 * sin(t * 2), ra: 82 - 3 * sin(t * 2), lb: 8, rb: 8, hw: -58 }) },
  duck: { key: "6", name: "坐火箭", pose: ({ t }) => pose({ px: 0.06, py: -0.6, pz: -0.24, pr: 28, sr: 34, hr: -30, lx: 0.06, lz: -0.02, lw: 0, rx: -0.09, rz: 0.72, ry: 0.13, rw: 0, rp: 14, ls: 78 + 2 * sin(t * 3), rs: 78, la: 8, ra: 8, lb: 12, rb: 12 }) },
  swallow: { key: "7", name: "燕式", pose: ({ t }) => pose({ px: 0.05, py: -0.03, pz: 0.02, pr: 66, sr: 8, hr: -46, lx: 0.045, lz: 0, lw: 0, rx: -0.1, ry: 0.96, rz: -1.05, rp: -72, ls: 2, rs: 2, la: 86 + 3 * sin(t * 2.3), ra: 86 - 3 * sin(t * 2.3), lb: 5, rb: 5 }) },
  wheel: { key: "8", name: "单轮滑", cap: 4, pose: ({ t }) => { const b = sin(t * 5.1) * 0.6 + sin(t * 3.3) * 0.4; return pose({ px: 0.05 + 0.012 * b, py: -0.1, pz: 0.05, pr: 16, sr: 12, lx: 0.04, lz: 0, lw: 0, lp: -26 + 2 * b, rx: -0.12, ry: 0.3, rz: 0.42, rp: 22, ls: 18 + 7 * b, rs: 18 - 7 * b, la: 74 + 8 * b, ra: 74 - 8 * b, lb: 14, rb: 14, sl: 3 * b }); } },
  spin: { key: "9", name: "原地旋转", drag: 1.6, pose: ({ t }) => { const k = ease((t - 0.35) / 0.7); return pose({ py: -0.06, pr: 4, sr: 2, lx: 0.09, rx: -0.09, lz: 0.09, rz: -0.09, lp: 16, rp: -16, lw: 8, rw: 8, ls: lerp(20, 42, k), rs: lerp(20, 42, k), la: lerp(82, 4, k), ra: lerp(82, 4, k), lb: lerp(10, 118, k), rb: lerp(10, 118, k), lt: -30 * k, rt: -30 * k }); } },
  tstop: { key: "S", name: "T 刹", pose: () => pose({ px: 0.05, py: -0.19, pz: 0.04, pr: 12, lx: 0.05, lz: 0.16, lw: 0, rx: -0.02, rz: -0.3, rw: -78, rk: 40, re: 12, ls: 26, rs: 6, la: 38, ra: 44, lb: 30, rb: 30 }) },
  slide: { key: "F", name: "急停", turn: 82, pose: () => pose({ px: 0.2, py: -0.36, pz: -0.05, pr: 20, pl: 6, sr: 16, sl: -8, lx: 0.2, lz: 0.05, lw: 6, le: 8, rx: -0.52, rz: 0.12, rw: 0, re: 30, ls: 30, rs: 34, la: 58, ra: 52, lb: 24, rb: 22, hw: -52 }) },
};
/** strokes of the normal stride; phase 0..1 holds a push of the left and one of the right leg */
function stride(c: Ctx): Pose {
  const e = c.effort, o = pose({ py: lerp(-0.08, -0.2, e), pr: lerp(9, 24, e), sr: lerp(8, 18, e), hr: lerp(0, -22, e) });
  const leg = (u: number) => { // 0 set down under the body, pushed out to the side and back, lifted, brought home
    u -= Math.floor(u); if (u < 0.52) { const k = u / 0.52, q = k * k * (3 - 2 * k) * 0.4 + k * k * 0.6; return { x: 0.045 + 0.4 * q, y: 0, z: 0.1 - 0.36 * q, w: 7 + 24 * q, e: 26 * q, p: 0 }; }
    const k = (u - 0.52) / 0.48, q = ease(k); return { x: 0.445 - 0.4 * q, y: 0.13 * sin(Math.PI * k), z: -0.26 + 0.36 * q - 0.12 * sin(Math.PI * k), w: 31 - 24 * q, e: 26 * (1 - q), p: -16 * sin(Math.PI * k) };
  };
  const L = leg(c.phase), R = leg(c.phase + 0.5), a = cos((c.phase - 0.27) * TAU), g = { x: 0.085, z: 0.1 };
  o.lx = lerp(g.x, L.x, e); o.rx = -lerp(g.x, R.x, e); o.lz = lerp(g.z, L.z, e); o.rz = lerp(-g.z, R.z, e); o.ly = L.y * e; o.ry = R.y * e; o.lw = lerp(2, L.w, e); o.rw = -lerp(2, R.w, e); o.le = -L.e * e; o.re = R.e * e; o.lp = L.p * e; o.rp = R.p * e;
  o.px = -0.1 * a * e; o.pl = -5 * a * e; o.pw = -7 * a * e; o.sw = 16 * a * e; o.sl = 4 * a * e; o.hw = -9 * a * e;
  o.ls = lerp(12, 8 + 46 * a, e); o.rs = lerp(12, 8 - 46 * a, e); o.la = lerp(21, 18, e); o.ra = lerp(21, 18, e); o.lb = lerp(30, 58 + 16 * a, e); o.rb = lerp(30, 58 - 16 * a, e); return o;
}
/** backwards: both feet draw lemons */
function backward(c: Ctx): Pose { const a = c.phase * TAU * 2, e = c.effort, x = 0.1 + 0.1 * e * (1 - cos(a)), g = slope(0.32 * e * sin(a)); return pose({ py: -0.14 - 0.05 * e, pr: 16, sr: 12, lx: x, rx: -x, lz: 0.04, rz: -0.04, lw: -g, rw: g, le: -8 * e * sin(a), re: 8 * e * sin(a), hw: 62, sw: 18, ls: 16, rs: 10, la: 34, ra: 40, lb: 30, rb: 30 }); }
function stand(t: number): Pose { const b = sin(t * 1.5); return pose({ py: -0.03 - 0.004 * b, pr: 4, sr: 5 + b * 0.6, lx: 0.11, rx: -0.11, lw: 14, rw: -14, lz: 0, rz: 0, ls: 6, rs: 6, la: 13 + b * 0.6, ra: 13 + b * 0.6, lb: 22, rb: 22 }); }
const AIR: Record<string, () => Pose> = {
  drop: () => pose({ py: -0.04, pr: 16, sr: 12, lx: 0.12, rx: -0.12, ly: 0.05, ry: 0.05, lz: 0.08, rz: -0.06, ls: 26, rs: 26, la: 50, ra: 50, lb: 36, rb: 36 }),
  jump: () => pose({ py: 0, pr: 20, sr: 12, lx: 0.12, rx: -0.12, ly: 0.2, ry: 0.2, lz: 0.06, rz: -0.02, lp: 4, rp: -6, ls: 34, rs: 34, la: 52, ra: 52, lb: 40, rb: 40 }),
  twist: () => pose({ py: 0, pr: 8, sr: 6, lx: 0.07, rx: -0.07, ly: 0.12, ry: 0.12, lz: 0.05, rz: -0.05, ls: 46, rs: 46, la: 6, ra: 6, lb: 105, rb: 105, lt: -30, rt: -30 }),
  grab: () => pose({ py: 0, pr: 36, sr: 34, hr: -34, lx: 0.12, rx: -0.13, ly: 0.44, ry: 0.5, lz: 0.16, rz: 0.12, lk: 14, rk: 14, ls: 20, la: 88, lb: 10, rs: 50, ra: 14, rb: 10, gr: 1 }),
  split: () => pose({ py: 0, pr: 30, sr: 26, hr: -26, lx: 0.68, rx: -0.68, ly: 0.52, ry: 0.52, lz: 0.22, rz: 0.22, lw: 30, rw: -30, lk: 40, rk: 40, ls: 46, rs: 46, la: 58, ra: 58, lb: 6, rb: 6 }),
};
const CROUCH = pose({ py: -0.34, pz: -0.08, pr: 34, sr: 22, hr: -28, lx: 0.13, rx: -0.13, lz: 0.03, rz: -0.03, ls: -34, rs: -34, la: 22, ra: 22, lb: 24, rb: 24 });

/** the figure: takes a pose, a place and a facing, sets the bones */
class Figure {
  bones: THREE.Bone[]; p: THREE.Vector3[]; id = new Map<string, number>(); W: THREE.Quaternion[]; P: THREE.Vector3[]; meshes: THREE.Mesh[] = []; shade: THREE.Mesh[] = []; hide: THREE.Mesh[] = []; uFloor = { value: 0 };
  L1: number; L2: number; A1: number; A2: number; ay: number; az: number; hipY: number; zf: number; zb: number; rw: number; abd: number; spin = [0, 0]; rate = [0, 0]; root = new THREE.Group();
  constructor(o: SkateOptions, J: Joint[], parts: Part[], norType: string | undefined, bin: ArrayBuffer) {
    J.forEach((j, i) => this.id.set(j.name, i)); this.p = J.map((j) => new V3(...j.p)); this.W = J.map(() => new Q4()); this.P = J.map((j) => new V3(...j.p)); this.bones = J.map(() => new THREE.Bone()); const inv = J.map((j) => new THREE.Matrix4().makeTranslation(-j.p[0], -j.p[1], -j.p[2]));
    const g = (n: string) => this.p[this.id.get(n)!]!; this.L1 = g("hipL").distanceTo(g("kneeL")); this.L2 = g("kneeL").distanceTo(g("ankleL")); this.A1 = g("shoulderL").distanceTo(g("elbowL")); this.A2 = g("elbowL").distanceTo(g("wristL"));
    this.ay = g("ankleL").y; this.az = g("ankleL").z; this.hipY = g("hipL").y; this.zf = g("wheelL1").z - this.az; this.zb = g("wheelL4").z - this.az; this.rw = Math.max(0.02, g("wheelL2").y); { const d = g("elbowL").clone().sub(g("shoulderL")); this.abd = Math.atan2(d.x, -d.y); }
    const sk = new THREE.Skeleton(this.bones, inv); this.root.name = "skater"; this.root.visible = false; this.root.add(...this.bones); o.scene.add(this.root);
    const mat = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 1, envMapIntensity: 0.85, side: THREE.DoubleSide }); o.csm.setupMaterial(mat); const c0 = mat.onBeforeCompile;
    mat.onBeforeCompile = (s, r) => { c0.call(mat, s, r); s.fragmentShader = s.fragmentShader.replace("#include <roughnessmap_fragment>", "#include <roughnessmap_fragment>\nroughnessFactor=max(.12,vColor.a);").replace("#include <color_fragment>", "diffuseColor.rgb*=vColor.rgb;"); }; mat.customProgramCacheKey = () => "skater";
    // its shadow, laid flat along the sun: the shadow maps are not redrawn every frame
    const sh = new THREE.ShadowMaterial({ transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -6, fog: false, side: THREE.DoubleSide }); Object.assign(sh, { stencilWrite: true, stencilRef: 1, stencilFunc: THREE.NotEqualStencilFunc, stencilZPass: THREE.ReplaceStencilOp });
    sh.onBeforeCompile = (s) => { Object.assign(s.uniforms, { uSun: o.uSun, uDark: o.uDark, uFloor: this.uFloor }); s.vertexShader = s.vertexShader.replace("#include <common>", "#include <common>\nuniform vec3 uSun;uniform float uFloor;").replace("#include <skinning_vertex>", "#include <skinning_vertex>\ntransformed-=uSun*((transformed.y-uFloor)/max(uSun.y,.11));transformed.y=uFloor+.022;"); s.fragmentShader = s.fragmentShader.replace("#include <common>", "#include <common>\nuniform float uDark;").replace(/gl_FragColor\s*=\s*vec4\([^;]*;/, "gl_FragColor=vec4(0.,0.,.012,uDark*getShadowMask());"); }; sh.customProgramCacheKey = () => "skaterShade";
    for (const q of parts) {
      const geo = new THREE.BufferGeometry(); geo.setAttribute("position", new THREE.BufferAttribute(new Float32Array(bin, q.pos, q.nv * 3), 3)); geo.setAttribute("normal", norType === "i8" ? new THREE.BufferAttribute(new Int8Array(bin, q.nor, q.nv * 4), 4, true) : new THREE.BufferAttribute(new Float32Array(bin, q.nor, q.nv * 3), 3));
      geo.setAttribute("color", new THREE.BufferAttribute(new Uint8Array(bin, q.col, q.nv * 4), 4, true)); geo.setAttribute("skinIndex", new THREE.BufferAttribute(new Uint8Array(bin, q.sid, q.nv * 4), 4)); geo.setAttribute("skinWeight", new THREE.BufferAttribute(new Uint8Array(bin, q.swt, q.nv * 4), 4, true)); geo.setIndex(new THREE.BufferAttribute(new Uint32Array(bin, q.idx, q.ni), 1));
      for (const m of [mat, sh] as THREE.Material[]) { const k = new THREE.SkinnedMesh(geo, m); k.bind(sk, new THREE.Matrix4()); k.frustumCulled = false; k.receiveShadow = true; k.castShadow = false; this.root.add(k); if (m === mat) { this.meshes.push(k); if (q.part === "head" || q.part === "helmet") this.hide.push(k); } else { k.renderOrder = 2; k.userData.leaf = true; this.shade.push(k); } }
    }
  }
  /** where a joint is now, in the world */
  at(n: string, out = new V3()) { return out.copy(this.bones[this.id.get(n)!]!.position); }
  private e = new THREE.Euler();
  private q(x: number, y: number, z: number, order: THREE.EulerOrder = "YXZ") { return new Q4().setFromEuler(this.e.set(rad(x), rad(y), rad(z), order)); }
  private set(n: string, W: THREE.Quaternion, at?: THREE.Vector3, J?: Joint[]) { const i = this.id.get(n)!; this.W[i]!.copy(W); if (at) this.P[i]!.copy(at); void J; }
  private child(n: string, par: string) { const i = this.id.get(n)!, j = this.id.get(par)!; return new V3().copy(this.p[i]!).sub(this.p[j]!).applyQuaternion(this.W[j]!).add(this.P[j]!); }
  /** rotation that brings a limb whose rest direction is `r` (with hinge axis x) to direction `d` with hinge `ax` */
  private aim(r: THREE.Vector3, d: THREE.Vector3, ax: THREE.Vector3) {
    const B = (y: THREE.Vector3, x: THREE.Vector3) => { const Y = y.clone().normalize().negate(), X = x.clone().addScaledVector(Y, -x.dot(Y)).normalize(); return new THREE.Matrix4().makeBasis(X, Y, new V3().crossVectors(X, Y)); };
    return new Q4().setFromRotationMatrix(B(d, ax).multiply(B(r, new V3(1, 0, 0)).transpose()));
  }
  apply(o: Pose, at: THREE.Vector3, face: number, dt: number, travel: number, v: number, lift: number) {
    const G = (n: string) => this.p[this.id.get(n)!]!, Rp = this.q(o.pr, o.pw, -o.pl), feet = [0, 1].map((i) => {
      const L = i === 0, x = L ? o.lx : o.rx, y = L ? o.ly : o.ry, z = L ? o.lz : o.rz, p = L ? o.lp : o.rp, w = L ? o.lw : o.rw, ed = L ? o.le : o.re, yaw = this.q(0, w, 0), pq = this.q(-p, 0, 0), piv = new V3(0, 0, p > 0 ? this.zb : this.zf); if (y > 0.05) piv.set(0, 0, 0);
      const a = new V3(0, this.ay, 0).applyQuaternion(this.q(0, 0, -ed)).sub(piv).applyQuaternion(pq).add(piv).applyQuaternion(yaw).add(new V3(x, y, z)); return { a, R: yaw.clone().multiply(pq).multiply(this.q(0, 0, -ed)), w, y };
    });
    // pelvis: bent as the pose says, lowered further where a leg would not reach
    const pel = G("pelvis"), hy = pel.y + o.py, C = new V3(o.px, hy, pel.z * 0 + o.pz), full = (this.L1 + this.L2) * 0.994;
    for (let k = 0; k < 3; k++) for (const i of [0, 1]) { const hip = G(i ? "hipR" : "hipL").clone().sub(pel).applyQuaternion(Rp).add(C), d = hip.clone().sub(feet[i]!.a); const h2 = d.x * d.x + d.z * d.z; if (d.lengthSq() > full * full) { if (h2 < full * full * 0.96) C.y -= d.y - Math.sqrt(full * full - h2); else C.y = Math.min(C.y, feet[i]!.a.y + full * 0.25); } }
    this.set("pelvis", Rp, C); const S1 = Rp.clone().multiply(this.q(o.sr * 0.5, o.sw * 0.5, -o.sl * 0.5)), S2 = S1.clone().multiply(this.q(o.sr * 0.5, o.sw * 0.5, -o.sl * 0.5));
    this.set("spine", S1, this.child("spine", "pelvis")); this.set("chest", S2, this.child("chest", "spine"));
    const look = this.q(clamp((o.pr + o.sr) * 0.3 + o.hr * 0.35, -30, 40), o.hw + (o.pw + o.sw) * 0.3, -(o.pl + o.sl) * 0.3); this.set("neck", S2.clone().slerp(look, 0.5), this.child("neck", "chest")); this.set("head", look, this.child("head", "neck"));
    [0, 1].forEach((i) => {
      const s = i ? "R" : "L", sg = i ? -1 : 1, f = feet[i]!, hip = this.child("hip" + s, "pelvis"), d = f.a.clone().sub(hip), n = clamp(d.length(), 0.12, full), D = d.clone().normalize(), out = (i ? o.rk : o.lk) * sg + f.w * 0.45 + o.pw * 0.5, pole = new V3(sin(rad(out)), 0, cos(rad(out))).addScaledVector(new V3(0, 1, 0), 0.25);
      if (Math.abs(D.dot(pole.clone().normalize())) > 0.9) pole.set(0.1 * sg, -1, 0.35).applyQuaternion(Rp); const ax = new V3().crossVectors(pole, D).normalize(), ca = clamp((this.L1 ** 2 + n * n - this.L2 ** 2) / (2 * this.L1 * n), -1, 1), T = D.clone().applyAxisAngle(ax, -Math.acos(ca)), kn = hip.clone().addScaledVector(T, this.L1), S = hip.clone().addScaledVector(D, n).sub(kn);
      this.set("hip" + s, this.aim(G("knee" + s).clone().sub(G("hip" + s)), T, ax), hip); this.set("knee" + s, this.aim(G("ankle" + s).clone().sub(G("knee" + s)), S, ax), kn); const an = hip.clone().addScaledVector(D, n); this.set("ankle" + s, f.R, an);
      // wheels: turned by the part of the way that runs along the skate, the rest is sliding
      const along = v * cos(rad(f.w) - travel), on = f.y + lift < 0.02; this.rate[i] = on ? along / this.rw : this.rate[i]! * Math.exp(-dt * 0.5); this.spin[i] = (this.spin[i]! + this.rate[i]! * dt) % TAU; const roll = f.R.clone().multiply(new Q4().setFromAxisAngle(new V3(1, 0, 0), this.spin[i]!)); for (let k = 1; k < 5; k++) this.set(`wheel${s}${k}`, roll, this.child(`wheel${s}${k}`, "ankle" + s));
      // arm
      const sw = i ? o.rs : o.ls, ab = i ? o.ra : o.la, tw = i ? o.rt : o.lt, el = i ? o.rb : o.lb, sh = this.child("shoulder" + s, "chest"), base = S2.clone().multiply(this.q(-sw, 0, 0)).multiply(this.q(0, 0, sg * ab)).multiply(this.q(0, tw * sg, 0)), un = new Q4().setFromAxisAngle(new V3(0, 0, 1), -sg * this.abd);
      let U = base.clone().multiply(un), F = base.clone().multiply(this.q(-el, 0, 0)).multiply(un); const g = i ? o.gr : o.gl;
      if (g > 0.01) { const to = an.clone().add(new V3(-0.075 * -sg, -0.03, 0.02).applyQuaternion(f.R)).sub(sh), m = clamp(to.length(), 0.1, (this.A1 + this.A2 + 0.02) * 0.995), Dn = to.clone().normalize(), po = new V3(sg * 0.6, 0.1, -0.8), xa = new V3().crossVectors(po, Dn).normalize().negate(), c = clamp((this.A1 ** 2 + m * m - this.A2 ** 2) / (2 * this.A1 * m), -1, 1), t1 = Dn.clone().applyAxisAngle(xa, Math.acos(c)), e1 = t1.clone().multiplyScalar(this.A1), t2 = Dn.clone().multiplyScalar(m).sub(e1); U = U.slerp(this.aim(G("elbow" + s).clone().sub(G("shoulder" + s)), t1, xa), g); F = F.slerp(this.aim(G("wrist" + s).clone().sub(G("elbow" + s)), t2, xa), g); }
      this.set("shoulder" + s, U, sh); this.set("elbow" + s, F, this.child("elbow" + s, "shoulder" + s)); this.set("wrist" + s, F, this.child("wrist" + s, "elbow" + s)); const tip = "handTip" + s; if (this.id.has(tip)) this.set(tip, F, this.child(tip, "wrist" + s));
    });
    const R = new Q4().setFromAxisAngle(new V3(0, 1, 0), face); this.bones.forEach((b, i) => { b.position.copy(this.P[i]!).applyQuaternion(R).add(at); b.quaternion.copy(R).multiply(this.W[i]!); }); this.root.updateMatrixWorld(true);
  }
}

export function skating(o: SkateOptions) {
  const at = new V3(), keys = new Set<string>(); let fig: Figure | undefined, on = false, full = false, base = 0, seen = 0, h = 0, v = 0, turn = 0, y = 0, vy = 0, charge = -1, air = "", airT = 0, airLen = 1, airTurn = 0, airFrom = 0, back = false, trick = "", tt = 0, way = 0, phase = 0, effort = 0, lean = 0, squash = 0, sv = 0, clock = 0, spinV = 0, wantGrass = 0;
  let from = pose(), k = 1, last = pose(), state = "", lx = 0, ly = 0, idle = 0, camH = 0, dist = 3.5, drag: { x: number; y: number; id: number } | null = null, stick = { x: 0, y: 0 }, steer = 0; const eye = new V3(), cam = new V3(), aimAt = new V3();

  // ---------- what stands in the way ----------
  const CELL = 4, grid = new Map<string, number[][]>(), put = (x: number, z: number, r: number, top: number) => { for (let i = Math.floor((x - r) / CELL); i <= Math.floor((x + r) / CELL); i++) for (let j = Math.floor((z - r) / CELL); j <= Math.floor((z + r) / CELL); j++) { const q = `${i}|${j}`; (grid.get(q) ?? grid.set(q, []).get(q)!).push([x, z, r, top]); } };
  for (const t of o.world.trees) if (!/^(lotus|reed|rose)/.test(t.k)) { const low = /^(hedge|shrub)/.test(t.k); put(t.x, -t.y, low ? 0.38 : /^(lilac|redbud|forsythia|bamboo)/.test(t.k) ? 0.5 : 0.24, low ? 0.6 : 9); }
  for (const [n, L] of Object.entries(o.world.props)) {
    if (/^(person_walk|rider|jog|push_bike|bridge|rail|seat_gift_rail|mon_plate|lamp_ground|flowerbed|pavilion|pergola)/.test(n)) continue; const big = /^(car_|ev_|campus_bus|truck)/.test(n), r = /^(lamp|bannerpole|sign|camera|flagpole|chain)/.test(n) ? 0.12 : /^(bin|bollard|person|sit|bike)/.test(n) ? 0.28 : /^mon_/.test(n) ? 0.9 : 0.45;
    for (const t of L) { if (Math.abs(t[2] ?? 0) > 1) continue; if (big) { const a = rad(t[3]!); for (const q of [-1.4, 0, 1.4]) put(t[0]! + sin(a) * q, -t[1]! + cos(a) * q, 0.85, 1.4); } else put(t[0]!, -t[1]!, r * (n.startsWith("mon_") ? 1 : 1), /^bollard|^seat|^sit/.test(n) ? 0.8 : 9); }
  }
  type Poly = { o: number[][]; h: number[][][] }; const area = (L: Poly[]) => { const g = new Map<string, Poly[]>(); for (const p of L) { const X = p.o.map((q) => q[0]!), Y = p.o.map((q) => q[1]!); for (let i = Math.floor(Math.min(...X) / 50); i <= Math.floor(Math.max(...X) / 50); i++) for (let j = Math.floor(Math.min(...Y) / 50); j <= Math.floor(Math.max(...Y) / 50); j++) { const q = `${i}|${j}`; (g.get(q) ?? g.set(q, []).get(q)!).push(p); } } return (x: number, z: number) => (g.get(`${Math.floor(x / 50)}|${Math.floor(-z / 50)}`) ?? []).some((p) => o.inside(p.o, x, -z) && !p.h.some((q) => o.inside(q, x, -z))); };
  const lawn = area(o.world.lawn);
  /** the level a foot at height `y` stands on, whether it is water, and whether something is in the way at knee to chest height */
  const under = (x: number, z: number, from: number, step = 0.24) => { const q = o.floor.at(x, z); let y = -99, wet = false, wall = false; for (let i = 0; i < q.y.length; i++) { const v = q.y[i]!; if (v <= from + step) { if (v > y) { y = v; wet = !!q.wet[i]; } } else if (v < from + 1.5) wall = true; } return { y: q.y.length && y > -90 ? y : q.y.length ? from : base, wet, wall, none: !q.y.length }; };
  const R0 = 0.24, hit = (x: number, z: number, up: number) => {
    if (o.blocked(x, z)) return true; const u = under(x, z, base + up); if (u.wet || u.wall || base + up - u.y > 1.35) return true; for (const q of grid.get(`${Math.floor(x / CELL)}|${Math.floor(z / CELL)}`) ?? []) if (up < q[3]! && (x - q[0]!) ** 2 + (z - q[1]!) ** 2 < (q[2]! + R0) ** 2) return true;
    if (up < 1.2) for (const g of o.agents()) if (g.heavy) { const ex = x - g.x, ey = -z - g.y; if (Math.abs(ex * g.dx + ey * g.dy) < g.hl + R0 && Math.abs(ey * g.dx - ex * g.dy) < g.hw + R0) return true; } return false;
  };

  // ---------- slalom cups ----------
  const cone = new THREE.LatheGeometry([[0.004, 0.078], [0.012, 0.076], [0.03, 0.012], [0.037, 0.01], [0.037, 0]].map((q) => new THREE.Vector2(q[0], q[1])), 18), cm = new THREE.MeshStandardMaterial({ roughness: 0.5, side: THREE.DoubleSide }); o.csm.setupMaterial(cm); const cups = new THREE.InstancedMesh(cone, cm, 20); cups.count = 0; cups.frustumCulled = false; cups.receiveShadow = true; o.scene.add(cups); let line: { x: number; z: number; h: number; n: number } | null = null;
  function layCups() {
    if (line && Math.hypot(line.x - at.x, line.z - at.z) < 30) { line = null; cups.count = 0; chips(); return; } const x0 = at.x + sin(h) * 5, z0 = at.z + cos(h) * 5; let n = 0; const M = new THREE.Matrix4(), c = [new THREE.Color(0xf26a1b), new THREE.Color(0xf4f1ea)];
    while (n < 20 && !hit(x0 + sin(h) * CUP * n, z0 + cos(h) * CUP * n, 0)) { cups.setMatrixAt(n, M.makeTranslation(x0 + sin(h) * CUP * n, under(x0 + sin(h) * CUP * n, z0 + cos(h) * CUP * n, base).y + 0.004, z0 + cos(h) * CUP * n)); cups.setColorAt(n, c[n % 2]!); n++; }
    if (n < 6) { o.hint("前面放不下一排桩，换个开阔的地方"); return; } line = { x: x0, z: z0, h, n }; cups.count = n; cups.instanceMatrix.needsUpdate = true; if (cups.instanceColor) cups.instanceColor.needsUpdate = true; o.hint("桩摆好了，滑过去按 1、2、3 绕桩"); chips();
  }

  // ---------- keys ----------
  const go = (n: string) => { if (state !== n) { state = n; from = last; k = 0; tt = 0; } };
  function start(n: string) { if (air || charge >= 0) return; const same = trick === n; if (n === "slide" && v < 1.2) { o.hint("先滑起来再急停"); return; } if (same) { trick = ""; } else { if (trick === "spin") settle(); trick = n; if (n === "spin") spinV = 0; } chips(); }
  const settle = () => { turn = ((turn % TAU) + TAU) % TAU; if (turn > Math.PI * 1.2) turn -= TAU; };
  function jump(kind: string, spin = 0) { if (air) { if (kind !== "jump" || spin) { air = kind; go("air:" + kind); if (spin) { airFrom = turn; airTurn = spin; airT = 0; airLen = Math.max(0.2, (vy + Math.sqrt(Math.max(0, vy * vy + 19.6 * y))) / 9.8); } } return; } if (trick === "spin") settle(); trick = ""; const c = clamp(charge >= 0 ? charge : 0.35, 0, 1); charge = -1; vy = lerp(2.5, 3.9, c) + (kind === "jump" ? 0 : 0.5); air = kind; airT = 0; airLen = (2 * vy) / 9.8; airFrom = turn; airTurn = spin; y = 0.001; go("air:" + kind); chips(); }
  function press(q: string) {
    if (q === "v") { full = !full; lx = ly = 0; camH = h; show(); chips(); o.hint(full ? "全身视角：拖动鼠标绕着看，滚轮拉远拉近" : "第一视角"); return; } if (q === "escape") { set(false); o.onExit(); return; }
    if (q === "h") { box.classList.toggle("shut"); return; } if (q === " ") { if (!air && charge < 0) { charge = 0; } return; } if (q === "q") return jump("twist", TAU); if (q === "e") return jump("twist", -TAU); if (q === "g") return jump("grab"); if (q === "b") return jump("split"); if (q === "c") return layCups(); if (q === "4") { if (air) return; back = !back; if (trick === "eagle" || trick === "slide") trick = ""; chips(); return; } if (q === "f") return start("slide");
    const t = Object.keys(TRICKS).find((n) => TRICKS[n]!.key === q); if (t) start(t);
  }
  const typing = (e: Event) => (e.target as HTMLElement).tagName === "INPUT" && (e.target as HTMLInputElement).type !== "range", name = (e: KeyboardEvent) => e.code === "Space" ? " " : /^Digit\d$/.test(e.code) ? e.code.slice(5) : /^Key[A-Z]$/.test(e.code) ? e.code.slice(3).toLowerCase() : e.key.toLowerCase();
  window.addEventListener("keydown", (e: KeyboardEvent) => { if (!on || typing(e) || e.metaKey || e.ctrlKey || e.altKey) return; const q = name(e); if (/^(w|a|s|d|arrow\w+|shift)$/.test(q)) keys.add(q); else if (/^([1-9 vqegbcfh]|escape)$/.test(q)) { if (!e.repeat) press(q); } else return; e.preventDefault(); e.stopImmediatePropagation(); }, true);
  window.addEventListener("keyup", (e: KeyboardEvent) => { const q = name(e); keys.delete(q); if (on && q === " " && charge >= 0) { jump("jump"); e.preventDefault(); } }, true); addEventListener("blur", () => { keys.clear(); charge = -1; });
  o.dom.addEventListener("pointerdown", (e) => { if (on) { drag = { x: e.clientX, y: e.clientY, id: e.pointerId }; o.dom.setPointerCapture(e.pointerId); } });
  o.dom.addEventListener("pointermove", (e) => { if (!on || !drag || e.pointerId !== drag.id) return; const dx = e.clientX - drag.x, dy = e.clientY - drag.y; if (e.pointerType === "touch" && drag.y > innerHeight * 0.55) { stick = { x: clamp(dx / 60, -1, 1), y: clamp(dy / 60, -1, 1) }; return; } lx -= dx * 0.0045; ly = clamp(ly + dy * 0.0035, full ? -0.25 : -1.15, full ? 1.1 : 1.3); if (!full) lx = clamp(lx, -2.6, 2.6); idle = 0; drag.x = e.clientX; drag.y = e.clientY; });
  o.dom.addEventListener("pointerup", () => { drag = null; stick = { x: 0, y: 0 }; }); o.dom.addEventListener("wheel", (e) => { if (on && full) dist = clamp(dist * (1 + e.deltaY * 0.001), 2.2, 11); }, { passive: true });

  // ---------- panel: every key is also a button ----------
  const box = document.createElement("div"); box.id = "skate"; box.hidden = true; document.body.append(box); const meter = document.createElement("b"), rows = document.createElement("div"); meter.setAttribute("aria-label", "速度"); box.append(meter, rows);
  const CH: [string, string, string, () => boolean][] = [["V", "v", "全身 / 第一视角", () => full], ["空格", " ", "跳（按住蓄力）", () => false], ["Q", "q", "左转体 360", () => false], ["E", "e", "右转体 360", () => false], ["G", "g", "抓鞋跳", () => false], ["B", "b", "分腿跳", () => false], ...(["fish", "snake", "cross"].map((n) => [TRICKS[n]!.key, TRICKS[n]!.key, TRICKS[n]!.name, () => trick === n]) as [string, string, string, () => boolean][]), ["4", "4", "倒滑", () => back], ...(["eagle", "duck", "swallow", "wheel", "spin"].map((n) => [TRICKS[n]!.key, TRICKS[n]!.key, TRICKS[n]!.name, () => trick === n]) as [string, string, string, () => boolean][]), ["F", "f", "急停", () => trick === "slide"], ["C", "c", "摆桩 / 收桩", () => !!line], ["H", "h", "收起这块面板", () => false], ["Esc", "escape", "退出轮滑", () => false]];
  const btn = CH.map(([kb, q, label]) => { const b = document.createElement("button"), i = document.createElement("kbd"); i.textContent = kb; b.append(i, label); b.onclick = () => { if (q === " ") { charge = 0.5; jump("jump"); } else press(q); b.blur(); }; rows.append(b); return b; });
  const chips = () => btn.forEach((b, i) => b.setAttribute("aria-pressed", String(CH[i]![3]())));
  const show = () => { if (!fig) return; fig.root.visible = on; for (const m of fig.hide) m.visible = full; };

  /** puts the skater somewhere: the nearest free paved spot */
  function place(x: number, z: number, head: number) { at.set(x, 0, z); h = head; base = seen = y = vy = v = turn = 0; air = trick = ""; if (hit(at.x, at.z, 0) || lawn(at.x, at.z)) search: for (let r = 1; r < 40; r += 1) for (let a = 0; a < 16; a++) { const X = at.x + r * sin((a / 16) * TAU), Z = at.z + r * cos((a / 16) * TAU); if (!hit(X, Z, 0) && !lawn(X, Z)) { at.set(X, 0, Z); break search; } } camH = h; lx = ly = 0; cam.set(0, 0, 0); chips(); }
  async function set(want: boolean, x?: number, z?: number, head?: number) {
    if (want === on) return; if (!want) { on = false; box.hidden = true; document.body.classList.remove("skating"); keys.clear(); if (fig) fig.root.visible = false; return; }
    if (!fig) { o.hint("正在载入轮滑的人物"); const g = async (f: string) => { const r = await fetch(o.base + f); if (!r.ok) throw new Error(`${f}: ${r.status}`); return r; }, [m, b] = await Promise.all([g("skater.json").then((r) => r.json() as Promise<{ joints: Joint[]; parts: Part[]; norType?: string }>), g("skater.bin").then((r) => r.arrayBuffer())]); fig = new Figure(o, m.joints, m.parts, m.norType, b); }
    place(x ?? 0, z ?? 0, head ?? 0);
    on = true; back = false; charge = -1; lx = ly = 0; lean = 0; last = from = stand(0); k = 1; state = ""; box.hidden = false; document.body.classList.add("skating"); show(); chips(); o.hint("W 蹬地加速，A D 转弯，S 刹车，按住 Shift 滑得更快；按 V 看全身"); o.dom.focus();
  }

  function update(dt: number) {
    if (!on || !fig) return; clock += dt; tt += dt; const is = (...q: string[]) => q.some((n) => keys.has(n)) ? 1 : 0, f = clamp(is("w", "arrowup") - stick.y, -1, 1), br = is("s", "arrowdown") || f < -0.4, st = clamp(is("a", "arrowleft") - is("d", "arrowright") - stick.x, -1, 1), T = TRICKS[trick]; steer = damp(steer, st, 7, dt);
    // ---------- speed and way ----------
    const grass = lawn(at.x, at.z) && !air, top = Math.min(T?.cap ?? 99, grass ? 1.5 : is("shift") ? 8.4 : back ? 3.8 : 4.8); let push = 0;
    if (air) airT += dt; else if (trick === "slide") { v = Math.max(0, v - 7.5 * dt); if (v < 0.05) { trick = ""; chips(); } } else if (br) { v = Math.max(0, v - 3.4 * dt); } else {
      if (f > 0.1 && !T?.drag && !/^(eagle|duck|swallow|wheel)$/.test(trick)) { push = v < top ? 1 : 0.5; if (v < top) v = Math.min(top, v + (grass ? 1.2 : lerp(2.5, 0.8, clamp(v / 8, 0, 1))) * f * dt); }
      if (v > top) v = Math.max(top, v - (grass ? 5 : 1.8) * dt); else if (!push) v = Math.max(0, v - (0.1 + 0.011 * v * v + (T?.drag ?? 0)) * dt); if (T && !T.drag && v < 0.9 && trick !== "eagle") v = Math.min(1.6, v + 2 * dt); }
    if (grass && v > 0.8 && clock - wantGrass > 12) { wantGrass = clock; o.hint("草地上滑不快，回到路面上再加速"); }
    const rate = air ? 0.25 : lerp(2.1, 0.85, clamp(v / 8, 0, 1)); let dh = steer * rate * dt;
    const slalom = line && /^(fish|snake|cross)$/.test(trick) ? line : null; let along = 0, inLine = false; if (slalom) { const ex = at.x - slalom.x, ez = at.z - slalom.z, fw = ex * sin(slalom.h) + ez * cos(slalom.h), side = ex * cos(slalom.h) - ez * sin(slalom.h), dd = Math.atan2(sin(slalom.h - h), cos(slalom.h - h)); inLine = fw > -3 && fw < slalom.n * CUP && Math.abs(side) < 1.2 && Math.abs(dd) < 0.6; if (inLine) { along = fw; dh += clamp(dd - clamp(side * 1.1, -0.5, 0.5), -1, 1) * 3.2 * dt; } }
    h += dh; lean = damp(lean, clamp((dh / Math.max(dt, 1e-3)) * v * 0.075, -0.36, 0.36), 6, dt); const step = v * dt; way += step;
    if (step > 0) { const dx = sin(h) * step, dz = cos(h) * step, free = !hit(at.x, at.z, y); if (!free || !hit(at.x + dx, at.z + dz, y)) { at.x += dx; at.z += dz; } else { // slide along what is in the way
      let done = false; for (const a of [0.35, -0.35, 0.75, -0.75, 1.2, -1.2]) { const X = at.x + sin(h + a) * step, Z = at.z + cos(h + a) * step; if (!hit(X, Z, y)) { at.x = X; at.z = Z; h += a * Math.min(1, dt * 9); v *= 1 - Math.min(0.9, Math.abs(a) * dt * 5); done = true; break; } } if (!done) { if (v > 2.5) sv -= 1.1; v = 0; } } }
    // ---------- the ground: kerbs and steps up are ridden, a drop of more than a kerb is flown ----------
    o.floor.step(at.x, at.z); { const u = under(at.x, at.z, base + y, air ? 0.12 : 0.24); if (!u.none) { const d = u.y - base; if (air) { base = u.y; y -= d; } else if (d < -0.26) { base = u.y; y = -d; vy = 0; air = "drop"; airT = 0; airTurn = 0; airLen = Math.sqrt(2 * y / 9.8) + 0.05; } else { if (d > 0.06) { v *= 0.93; sv -= 0.35; } base = u.y; } } } seen = air ? base : Math.abs(seen - base) > 1.5 ? base : damp(seen, base, 16, dt);
    // ---------- jump ----------
    if (charge >= 0) charge = Math.min(1, charge + dt * 1.6);
    if (air) { y += vy * dt - 4.9 * dt * dt; vy -= 9.8 * dt; if (airTurn) turn = airFrom + airTurn * ease(airT / (airLen * 0.94)); if (y <= 0) { y = 0; sv = Math.max(-2.6, vy * 0.62); vy = 0; air = ""; if (airTurn) { turn = airFrom; airTurn = 0; } } }
    sv += (-150 * squash - 17 * sv) * dt; squash += sv * dt;
    // ---------- which way the body faces ----------
    const dir: 1 | -1 = back ? -1 : 1; if (trick === "spin" && !air) { spinV = tt < 3.2 ? Math.min(9.5, spinV + 14 * dt) : Math.max(2.2, spinV - 7 * dt); turn += spinV * dt; if (tt > 3.2 && spinV < 4 && Math.abs(((turn + Math.PI) % TAU) - Math.PI - (back ? Math.PI : 0)) < 0.25) { settle(); trick = ""; chips(); } } else if (!air || !airTurn) { const want = (back ? Math.PI : 0) + (T?.turn && !br ? rad(T.turn) : 0); turn = damp(turn, want, 7, dt); }
    // ---------- pose ----------
    effort = damp(effort, push * (trick || charge >= 0 ? 0 : 1), 4, dt); phase = (phase + dt * lerp(0.35, back ? 0.95 : 0.62 + 0.045 * v, effort)) % 1; const c: Ctx = { t: tt, s: inLine ? along : way, v, dir, phase, effort, air: airT };
    let p: Pose; if (air) { go("air:" + air); p = AIR[air]!(); const out = ease((airT - airLen * 0.72) / (airLen * 0.28)); p = mix(p, pose({ py: -0.05, ly: 0.02, ry: 0.02, la: 45, ra: 45 }), out); } else if (charge >= 0) { go("crouch"); p = mix(v > 0.2 ? stride({ ...c, effort: 0 }) : stand(clock), CROUCH, 0.45 + 0.55 * charge); } else if (br && v > 0.35 && !trick) { go("tstop"); p = back ? backward({ ...c, effort: 0 }) : TRICKS.tstop!.pose(c); } else if (T) { go(trick); p = T.pose(c); } else if (v < 0.25 && effort < 0.1) { go("stand"); p = stand(clock); } else if (back) { go("back"); p = backward(c); } else { go("ride"); p = stride(c); }
    k = Math.min(1, k + dt / (air ? 0.16 : 0.34)); p = mix(from, p, ease(k)); last = { ...p };
    const L = lean * cos(turn), D = (lean * 180) / Math.PI * cos(turn); p.px += Math.tan(L) * 0.8; p.pl += D * 0.85; p.sl -= D * 0.3; p.le += D * 0.8; p.re += D * 0.8; if (!trick && !air) { p.lz += L * -0.45; p.rz += L * 0.45; p.py -= Math.abs(L) * 0.25; } p.py += squash; p.pr -= squash * 60;
    const gy = air ? base : seen; at.y = gy + y; fig.uFloor.value = gy; const where = new V3(at.x, gy + y, at.z); fig.apply(p, where, h + turn, dt, -turn, v, y); meter.textContent = `${Math.round(v * 3.6)} km/h`;
    // ---------- camera ----------
    idle += dt; if (!drag && idle > 0.9 && v > 0.6) { lx = damp(lx, 0, 2.2, dt); ly = damp(ly, 0, 2.2, dt); }
    const C = o.camera; if (full) {
      camH += Math.atan2(sin(h - camH), cos(h - camH)) * (1 - Math.exp(-dt * 3.2)); const a = camH + lx + Math.PI, e = 0.2 + ly, tx = at.x, ty = seen + 1.02 + y * 0.6, tz = at.z; let d = dist; for (let q = 0.6; q <= dist; q += 0.4) if (o.blocked(tx + sin(a) * q * cos(e), tz + cos(a) * q * cos(e))) { d = Math.max(0.9, q - 0.5); break; }
      const want = new V3(tx + sin(a) * d * cos(e), Math.max(seen + 0.3, ty + d * sin(e) + 0.25), tz + cos(a) * d * cos(e)); if (cam.lengthSq() === 0 || cam.distanceTo(want) > 12) cam.copy(want); else { cam.x += (want.x - cam.x) * (1 - Math.exp(-dt * 14)); cam.y += (want.y - cam.y) * (1 - Math.exp(-dt * 8)); cam.z += (want.z - cam.z) * (1 - Math.exp(-dt * 14)); } C.position.copy(cam); aimAt.set(tx, ty + 0.05, tz); C.lookAt(aimAt);
    } else {
      const hd = fig.at("head"), low = hd.y + 0.1; eye.x = lerp(eye.x, hd.x - at.x, 1 - Math.exp(-dt * 12)); eye.z = lerp(eye.z, hd.z - at.z, 1 - Math.exp(-dt * 12)); eye.y = eye.y ? lerp(eye.y, low, 1 - Math.exp(-dt * (air ? 30 : 12))) : low; const w = h + lx + Math.PI + (airTurn || trick === "spin" ? turn - (airTurn ? airFrom : 0) : 0); C.position.set(at.x + eye.x * 0.7 + sin(h) * 0.12, eye.y, at.z + eye.z * 0.7 + cos(h) * 0.12); C.rotation.set(-0.06 + ly * -1, w, lean * 0.45, "YXZ");
    }
  }
  return { set, place, update, press, get on() { return on; }, get full() { return full; }, at, get heading() { return h; }, get speed() { return v; }, debug: { look: (x: number, e = 0, d = dist) => { lx = x; ly = e; dist = d; idle = -1e9; }, pose: (n: string, t = 1, s = 0.3, face = 0) => { const c: Ctx = { t, s, v: 3, dir: 1, phase: s, effort: 1, air: 0 }; const p = n === "stride" ? stride(c) : n === "back" ? backward(c) : n === "stand" ? stand(t) : n === "crouch" ? CROUCH : AIR[n]?.() ?? TRICKS[n]!.pose(c); fig!.apply(p, new V3(at.x, AIR[n] ? 0.4 : 0, at.z), h + face, 0, 0, 0, 0); } } };
}
