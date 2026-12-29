/** The player's figure: a skinned mesh whose bones are set from a pose of plain numbers, feet and hands placed by inverse kinematics.
 *  Frame of the figure: metres, y up, it faces +z, its left is +x, soles on y = 0.  Files: hero_m / hero_f (blender/hero.py) or skater (blender/skater.py): .json + .bin. */
import * as THREE from "three";
import type { CSM } from "three/addons/csm/CSM.js";
export const V3 = THREE.Vector3, Q4 = THREE.Quaternion, TAU = Math.PI * 2, { clamp, lerp, damp, smoothstep, degToRad: rad } = THREE.MathUtils, sin = Math.sin, cos = Math.cos;
export const ease = (t: number) => { t = clamp(t, 0, 1); return t * t * (3 - 2 * t); };

// ---------- pose: plain numbers, so that any two can be mixed; angles in degrees, lengths in metres ----------
const K = ["px", "py", "pz", "pr", "pw", "pl", "sr", "sw", "sl", "hr", "hw", "hl", "lx", "ly", "lz", "lw", "lp", "le", "rx", "ry", "rz", "rw", "rp", "re", "ls", "la", "lt", "lb", "rs", "ra", "rt", "rb", "gr", "gl", "lk", "rk", "tl", "ax", "ay", "az", "tr", "bx", "by", "bz", "ho", "hg", "fl", "fr", "rt0", "rr0", "of", "qp", "qw", "qf", "qy", "qr"] as const;
export type Pose = Record<(typeof K)[number], number>;
/** p pelvis: x y z shift, r pitch forward, w turn left, l lean left. s spine, h head likewise. l, r foot: x (from the middle), y lift z, w toes to the left, p toes up, e edge (top to the left).
 *  arms ls la lt lb: swing forward, raise sideways, twist, elbow.  gr gl: hand to its own shoe 0..1.  lk rk: knee turned outward.
 *  tl ax ay az / tr bx by bz: weight and place of a wrist (left / right) given outright.  ho: hands lie on a handlebar, hg: palms flat on the ground.  fl fr: fingers closed 0..1.
 *  rt0 rr0: the whole figure tipped backward / to its left about its middle.  of: how far the body stands turned out of the way it goes.
 *  q: the bicycle or board under it: p front up, w turned left, f rolled about its long axis, y raised, r leaning left */
export const REST: Pose = { px: 0, py: -0.07, pz: 0, pr: 10, pw: 0, pl: 0, sr: 10, sw: 0, sl: 0, hr: 0, hw: 0, hl: 0, lx: 0.1, ly: 0, lz: 0.02, lw: 4, lp: 0, le: 0, rx: -0.1, ry: 0, rz: -0.02, rw: -4, rp: 0, re: 0, ls: 12, la: 20, lt: 0, lb: 32, rs: 12, ra: 20, rt: 0, rb: 32, gr: 0, gl: 0, lk: 0, rk: 0, tl: 0, ax: 0.3, ay: 1, az: 0.3, tr: 0, bx: -0.3, by: 1, bz: 0.3, ho: 0, hg: 0, fl: 0.25, fr: 0.25, rt0: 0, rr0: 0, of: 0, qp: 0, qw: 0, qf: 0, qy: 0, qr: 0 };
export const pose = (o: Partial<Pose> = {}): Pose => ({ ...REST, ...o });
export const mix = (a: Pose, b: Pose, t: number): Pose => { const o = {} as Pose; for (const k of K) o[k] = a[k] + (b[k] - a[k]) * t; if (a.tl < 0.02 && b.tl > 0) { o.ax = b.ax; o.ay = b.ay; o.az = b.az; } if (a.tr < 0.02 && b.tr > 0) { o.bx = b.bx; o.by = b.by; o.bz = b.bz; } if (b.tl < 0.02) { o.ax = a.ax; o.ay = a.ay; o.az = a.az; } if (b.tr < 0.02) { o.bx = a.bx; o.by = a.by; o.bz = a.bz; } return o; };

type Joint = { name: string; parent: number; p: [number, number, number]; half?: string };
type Part = { part: string; nv: number; ni: number; pos: number; nor: number; col: number; sid: number; swt: number; idx: number; met?: number };
export type Pack = { joints: Joint[]; parts: Part[]; norType?: string; sole?: Record<string, number>; steerAxis?: number[]; axes?: Record<string, [number, number, number]>; points?: Record<string, number[]> };
export type Light = { csm: CSM; uSun: { value: THREE.Vector3 }; uDark: { value: number } };
export async function loadPack(base: string, n: string): Promise<{ m: Pack; b: ArrayBuffer }> { const g = async (f: string) => { const r = await fetch(base + f); if (!r.ok) throw new Error(`${f}: ${r.status}`); return r; }; const [m, b] = await Promise.all([g(n + ".json").then((r) => r.json() as Promise<Pack>), g(n + ".bin").then((r) => r.arrayBuffer())]); return { m, b }; }

let mats: { solid: THREE.Material; shade: THREE.Material; uFloor: { value: number } } | undefined;
/** one material for figure and gear, and their shadow, laid flat along the sun: the shadow maps are not redrawn every frame */
function materials(o: Light) {
  if (mats) return mats; const uFloor = { value: 0 }, mat = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 1, envMapIntensity: 0.85, side: THREE.DoubleSide }); o.csm.setupMaterial(mat); const c0 = mat.onBeforeCompile;
  mat.onBeforeCompile = (s, r) => { c0.call(mat, s, r); s.vertexShader = s.vertexShader.replace("#include <common>", "#include <common>\nattribute float aMet;varying float vMet;").replace("#include <begin_vertex>", "#include <begin_vertex>\nvMet=aMet;"); s.fragmentShader = s.fragmentShader.replace("#include <common>", "#include <common>\nvarying float vMet;").replace("#include <roughnessmap_fragment>", "#include <roughnessmap_fragment>\nroughnessFactor=max(.06,vColor.a);").replace("#include <metalnessmap_fragment>", "float metalnessFactor=vMet;").replace("#include <color_fragment>", "diffuseColor.rgb*=vColor.rgb;"); }; mat.customProgramCacheKey = () => "player";
  const sh = new THREE.ShadowMaterial({ transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -6, fog: false, side: THREE.DoubleSide }); Object.assign(sh, { stencilWrite: true, stencilRef: 1, stencilFunc: THREE.NotEqualStencilFunc, stencilZPass: THREE.ReplaceStencilOp });
  sh.onBeforeCompile = (s) => { Object.assign(s.uniforms, { uSun: o.uSun, uDark: o.uDark, uFloor }); s.vertexShader = s.vertexShader.replace("#include <common>", "#include <common>\nuniform vec3 uSun;uniform float uFloor;").replace("#include <skinning_vertex>", "#include <skinning_vertex>\ntransformed-=uSun*((transformed.y-uFloor)/max(uSun.y,.11));transformed.y=uFloor+.022;"); s.fragmentShader = s.fragmentShader.replace("#include <common>", "#include <common>\nuniform float uDark;").replace(/gl_FragColor\s*=\s*vec4\([^;]*;/, "gl_FragColor=vec4(0.,0.,.012,uDark*getShadowMask());"); }; sh.customProgramCacheKey = () => "playerShade";
  return (mats = { solid: mat, shade: sh, uFloor });
}
/** joints and skinned parts of one file, in world space */
export class Rig {
  bones: THREE.Bone[]; p: THREE.Vector3[]; id = new Map<string, number>(); W: THREE.Quaternion[]; P: THREE.Vector3[]; root = new THREE.Group(); parts = new Map<string, THREE.Object3D[]>(); half: [number, number, number][] = []; uFloor: { value: number };
  constructor(scene: THREE.Scene, light: Light, public m: Pack, b: ArrayBuffer) {
    const J = m.joints, M = materials(light); this.uFloor = M.uFloor; J.forEach((j, i) => this.id.set(j.name, i)); this.p = J.map((j) => new V3(...j.p)); this.W = J.map(() => new Q4()); this.P = J.map((j) => new V3(...j.p)); this.bones = J.map(() => new THREE.Bone());
    J.forEach((j, i) => { if (j.half) this.half.push([i, j.parent, this.id.get(j.half)!]); }); const sk = new THREE.Skeleton(this.bones, J.map((j) => new THREE.Matrix4().makeTranslation(-j.p[0], -j.p[1], -j.p[2]))); this.root.visible = false; this.root.add(...this.bones); scene.add(this.root);
    for (const q of m.parts) {
      const g = new THREE.BufferGeometry(); g.setAttribute("position", new THREE.BufferAttribute(new Float32Array(b, q.pos, q.nv * 3), 3)); g.setAttribute("normal", m.norType === "i8" ? new THREE.BufferAttribute(new Int8Array(b, q.nor, q.nv * 4), 4, true) : new THREE.BufferAttribute(new Float32Array(b, q.nor, q.nv * 3), 3)); g.setAttribute("color", new THREE.BufferAttribute(new Uint8Array(b, q.col, q.nv * 4), 4, true));
      g.setAttribute("aMet", new THREE.BufferAttribute(q.met === undefined ? new Uint8Array(q.nv) : new Uint8Array(b, q.met, q.nv), 1, true)); g.setAttribute("skinIndex", new THREE.BufferAttribute(new Uint8Array(b, q.sid, q.nv * 4), 4)); g.setAttribute("skinWeight", new THREE.BufferAttribute(new Uint8Array(b, q.swt, q.nv * 4), 4, true)); g.setIndex(new THREE.BufferAttribute(new Uint32Array(b, q.idx, q.ni), 1));
      const L = [M.solid, M.shade].map((mt, i) => { const k = new THREE.SkinnedMesh(g, mt); k.bind(sk, new THREE.Matrix4()); k.frustumCulled = false; k.receiveShadow = true; k.castShadow = false; if (i) { k.renderOrder = 2; k.userData.leaf = true; } this.root.add(k); return k; }); this.parts.set(q.part, L);
    }
  }
  /** shows only some parts; `ghost`: parts of which only the shadow is seen */
  show(on: boolean, see: (part: string) => boolean = () => true, ghost: (part: string) => boolean = () => false) { this.root.visible = on; for (const [n, [a, b]] of this.parts) { a!.visible = see(n) && !ghost(n); b!.visible = see(n); } }
  g(n: string) { return this.p[this.id.get(n)!]!; }
  has(n: string) { return this.id.has(n); }
  set(n: string, W: THREE.Quaternion, at?: THREE.Vector3) { const i = this.id.get(n); if (i === undefined) return; this.W[i]!.copy(W); if (at) this.P[i]!.copy(at); }
  child(n: string, par: string) { const i = this.id.get(n)!, j = this.id.get(par)!; return new V3().copy(this.p[i]!).sub(this.p[j]!).applyQuaternion(this.W[j]!).add(this.P[j]!); }
  /** hangs a joint on its parent, turned by a rotation of its own */
  hang(n: string, par: string, local?: THREE.Quaternion) { if (!this.id.has(n)) return; const W = this.W[this.id.get(par)!]!; this.set(n, local ? W.clone().multiply(local) : W, this.child(n, par)); }
  /** any place fixed to a joint, in the figure's own frame */
  fixed(q: number[] | THREE.Vector3, j: string) { const i = this.id.get(j)!, v = Array.isArray(q) ? new V3(q[0], q[1], q[2]) : q.clone(); return v.sub(this.p[i]!).applyQuaternion(this.W[i]!).add(this.P[i]!); }
  commit(at: THREE.Vector3, R: THREE.Quaternion) { for (const [i, a, b] of this.half) { const w = this.W[a]!; this.W[i]!.copy(w).slerp(this.W[b]!, 0.5); this.P[i]!.copy(this.p[i]!).sub(this.p[a]!).applyQuaternion(w).add(this.P[a]!); } this.bones.forEach((b, i) => { b.position.copy(this.P[i]!).applyQuaternion(R).add(at); b.quaternion.copy(R).multiply(this.W[i]!); }); this.root.updateMatrixWorld(true); }
  at(n: string, out = new V3()) { return out.copy(this.bones[this.id.get(n)!]!.position); }
}
const eu = new THREE.Euler(); export const rot = (x: number, y: number, z: number, order: THREE.EulerOrder = "YXZ") => new Q4().setFromEuler(eu.set(rad(x), rad(y), rad(z), order)), about = (x: number, y: number, z: number, a: number) => new Q4().setFromAxisAngle(new V3(x, y, z).normalize(), a);
const basis = (y: THREE.Vector3, x: THREE.Vector3) => { const Y = y.clone().normalize().negate(), X = x.clone().addScaledVector(Y, -x.dot(Y)).normalize(); return new THREE.Matrix4().makeBasis(X, Y, new V3().crossVectors(X, Y)); };
/** rotation that brings a limb whose rest direction is `r` (hinge axis x) to direction `d` with hinge `ax` */
const aim = (r: THREE.Vector3, d: THREE.Vector3, ax: THREE.Vector3) => new Q4().setFromRotationMatrix(basis(d, ax).multiply(basis(r, new V3(1, 0, 0)).transpose()));

export type Shoes = "skates" | "shoes";
export class Figure extends Rig {
  L1: number; L2: number; A1: number; A2: number; abd: number; spin = [0, 0]; rate = [0, 0]; rw: number; shoes: Shoes = "skates";
  constructor(scene: THREE.Scene, light: Light, m: Pack, b: ArrayBuffer) { super(scene, light, m, b); const g = (n: string) => this.g(n); this.L1 = g("hipL").distanceTo(g("kneeL")); this.L2 = g("kneeL").distanceTo(g("ankleL")); this.A1 = g("shoulderL").distanceTo(g("elbowL")); this.A2 = g("elbowL").distanceTo(g("wristL")); this.rw = Math.max(0.02, g("wheelL2").y); const d = g("elbowL").clone().sub(g("shoulderL")); this.abd = Math.atan2(d.x, -d.y); }
  /** height of the figure's sole in its rest frame */
  get sole() { return this.m.sole?.[this.shoes] ?? 0; }
  get stand() { return this.g("pelvis").y - this.sole; }
  wear(s: Shoes) { this.shoes = s; }
  apply(o: Pose, at: THREE.Vector3, R: THREE.Quaternion, dt = 0, travel = 0, v = 0, lift = 0) {
    const G = (n: string) => this.g(n), sole = this.sole, ay = G("ankleL").y - sole, az = G("ankleL").z, skates = this.shoes === "skates", zf = skates ? G("wheelL1").z - az : this.has("toeL") ? G("toeL").z - az + 0.01 : 0.12, zb = skates ? G("wheelL4").z - az : -0.055;
    const Rp = rot(o.pr, o.pw, -o.pl), feet = [0, 1].map((i) => { const L = i === 0, x = L ? o.lx : o.rx, y = L ? o.ly : o.ry, z = L ? o.lz : o.rz, p = L ? o.lp : o.rp, w = L ? o.lw : o.rw, ed = L ? o.le : o.re, yaw = rot(0, w, 0), pq = rot(-p, 0, 0), E = rot(0, 0, -ed), piv = new V3(0, 0, p > 0 ? zb : zf); if (skates && y > 0.05) piv.set(0, 0, 0); return { a: new V3(0, ay, 0).applyQuaternion(E).sub(piv).applyQuaternion(pq).add(piv).applyQuaternion(yaw).add(new V3(x, y, z)), R: yaw.clone().multiply(pq).multiply(E), w, y, p }; });
    // pelvis: bent as the pose says, lowered further where a leg would not reach
    const pel = G("pelvis"), C = new V3(o.px, pel.y - sole + o.py, o.pz), full = (this.L1 + this.L2) * 0.994;
    for (let k = 0; k < 3; k++) for (const i of [0, 1]) { const hip = G(i ? "hipR" : "hipL").clone().sub(pel).applyQuaternion(Rp).add(C), d = hip.sub(feet[i]!.a), h2 = d.x * d.x + d.z * d.z; if (d.lengthSq() > full * full && d.y > 0) { if (h2 < full * full * 0.96) C.y -= d.y - Math.sqrt(full * full - h2); else C.y = Math.min(C.y, feet[i]!.a.y + full * 0.25); } }
    this.set("pelvis", Rp, C); const S1 = Rp.clone().multiply(rot(o.sr * 0.5, o.sw * 0.5, -o.sl * 0.5)), S2 = S1.clone().multiply(rot(o.sr * 0.5, o.sw * 0.5, -o.sl * 0.5)); this.set("spine", S1, this.child("spine", "pelvis")); this.set("chest", S2, this.child("chest", "spine"));
    const look = rot(clamp((o.pr + o.sr) * 0.3 + o.hr * 0.35, -60, 60), o.hw + (o.pw + o.sw) * 0.3, -(o.pl + o.sl) * 0.3 - o.hl); this.set("neck", S2.clone().slerp(look, 0.5), this.child("neck", "chest")); this.set("head", look, this.child("head", "neck"));
    [0, 1].forEach((i) => {
      const s = i ? "R" : "L", sg = i ? -1 : 1, f = feet[i]!, hip = this.child("hip" + s, "pelvis"), d = f.a.clone().sub(hip), n = clamp(d.length(), 0.12, full), D = d.clone().normalize(), out = (i ? o.rk : o.lk) * sg + f.w * 0.45 + o.pw * 0.5, pole = new V3(sin(rad(out)), 0.25, cos(rad(out)));
      if (Math.abs(D.dot(pole.clone().normalize())) > 0.9) pole.set(0.1 * sg, D.z > 0 ? 1 : -1, 0.35).applyQuaternion(Rp); const ax = new V3().crossVectors(pole, D).normalize(), ca = clamp((this.L1 ** 2 + n * n - this.L2 ** 2) / (2 * this.L1 * n), -1, 1), T = D.clone().applyAxisAngle(ax, -Math.acos(ca)), kn = hip.clone().addScaledVector(T, this.L1), S = hip.clone().addScaledVector(D, n).sub(kn);
      this.set("hip" + s, aim(G("knee" + s).clone().sub(G("hip" + s)), T, ax), hip); this.set("knee" + s, aim(G("ankle" + s).clone().sub(G("knee" + s)), S, ax), kn); const an = hip.clone().addScaledVector(D, n); this.set("ankle" + s, f.R, an);
      // the toes stay on the ground when the heel comes up
      this.hang("toe" + s, "ankle" + s, rot(!skates && f.p < 0 && f.y < 0.05 ? f.p * 0.8 : 0, 0, 0));
      // wheels: turned by the part of the way that runs along the skate, the rest is sliding
      const along = v * cos(rad(f.w) - travel), on = f.y + lift < 0.02; this.rate[i] = on ? along / this.rw : this.rate[i]! * Math.exp(-dt * 0.5); this.spin[i] = (this.spin[i]! + this.rate[i]! * dt) % TAU; const roll = about(1, 0, 0, this.spin[i]!); for (let k = 1; k < 5; k++) this.hang(`wheel${s}${k}`, "ankle" + s, roll);
      // ---------- arm ----------
      const sw = i ? o.rs : o.ls, ab = i ? o.ra : o.la, tw = i ? o.rt : o.lt, el = i ? o.rb : o.lb, w = i ? o.tr : o.tl, g = i ? o.gr : o.gl, up = clamp((Math.max(ab, Math.abs(sw) * 0.8) - 50) / 120, 0, 1) * (1 - w) + w * 0.15; let par = "chest"; if (this.has("clavicle" + s)) { par = "clavicle" + s; this.hang(par, "chest", rot(0, sg * clamp(-sw / 90, -1, 1) * 8 * (1 - w), sg * up * 24)); }
      const sh = this.child("shoulder" + s, par), base = S2.clone().multiply(rot(-sw, 0, 0)).multiply(rot(0, 0, sg * ab)).multiply(rot(0, tw * sg, 0)), un = about(0, 0, 1, -sg * this.abd); let U = base.clone().multiply(un), F = base.clone().multiply(rot(-el, 0, 0)).multiply(un), H: THREE.Quaternion | null = null;
      const reach = (to: THREE.Vector3, k: number, po: THREE.Vector3) => { to.sub(sh); const m = clamp(to.length(), 0.1, (this.A1 + this.A2) * 0.995), Dn = to.normalize(), xa = new V3().crossVectors(po, Dn).normalize().negate(), c = clamp((this.A1 ** 2 + m * m - this.A2 ** 2) / (2 * this.A1 * m), -1, 1), t1 = Dn.clone().applyAxisAngle(xa, Math.acos(c)), t2 = Dn.clone().multiplyScalar(m).addScaledVector(t1, -this.A1); U = U.slerp(aim(G("elbow" + s).clone().sub(G("shoulder" + s)), t1, xa), k); F = F.slerp(aim(G("wrist" + s).clone().sub(G("elbow" + s)), t2, xa), k); };
      if (g > 0.01) reach(an.clone().add(new V3(0.075 * sg, -0.03, 0.02).applyQuaternion(f.R)), g, new V3(sg * 0.6, 0.1, -0.8));
      if (w > 0.01) {
        reach(new V3(i ? o.bx : o.ax, i ? o.by : o.ay, i ? o.bz : o.az), w, new V3(sg * 0.75, -0.35, -0.55)); const d0 = this.has("fingers" + s) ? G("fingers" + s).clone().sub(G("wrist" + s)).normalize() : new V3(sg * sin(this.abd), -cos(this.abd), 0), n0 = new V3(-sg, 0, 0).addScaledVector(d0, sg * d0.x).normalize(), k = Math.max(o.ho, o.hg);
        if (k > 0.01) { const d1 = o.ho >= o.hg ? new V3(-sg * 0.12, -0.3, 0.94).normalize() : new V3(-sg * 0.15, 0, 1).normalize(), n1 = new V3(0, -1, 0).addScaledVector(d1, d1.y).normalize(); H = F.clone().slerp(new Q4().setFromRotationMatrix(new THREE.Matrix4().makeBasis(d1, n1, new V3().crossVectors(d1, n1)).multiply(new THREE.Matrix4().makeBasis(d0, n0, new V3().crossVectors(d0, n0)).transpose())), w * k); }
      }
      this.set("shoulder" + s, U, sh); this.set("elbow" + s, F, this.child("elbow" + s, "shoulder" + s)); this.set("wrist" + s, H ?? F, this.child("wrist" + s, "elbow" + s)); this.hang("handTip" + s, "wrist" + s); const c = i ? o.fr : o.fl; const bend = (n: string, by: string, a: number) => { const q = this.m.axes?.[n + s] ?? [0, 0, -sg]; this.hang(n + s, by + s, about(q[0]!, q[1]!, q[2]!, a)); }; bend("fingers", "wrist", c * 1.35); bend("fingers2", "fingers", c * 1.4); bend("thumb", "wrist", c * 0.6);
    });
    if (o.rt0 || o.rr0) { const q = rot(-o.rt0, 0, -o.rr0), mid = new V3(0, 0.95, 0); for (let i = 0; i < this.P.length; i++) { this.P[i]!.sub(mid).applyQuaternion(q).add(mid); this.W[i]!.premultiply(q); } }
    this.commit(at, R);
  }
}
