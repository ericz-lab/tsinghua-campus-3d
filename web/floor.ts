/** The ground under one's feet: the faces of the loaded fine tiles that look up, in 1 m cells.  Built tile by tile while someone skates, a few milliseconds a frame. */
import * as THREE from "three";
type Grid = { x0: number; z0: number; w: number; h: number; tri: Float32Array; wet: Uint8Array; head: Int32Array; next: Int32Array; item: Int32Array };
const LO = -5, HI = 9;
function* build(g: THREE.Object3D): Generator<void, Grid> {
  const T: number[] = [], wet: number[] = [], a = new THREE.Vector3(), b = new THREE.Vector3(), c = new THREE.Vector3(), M: THREE.Mesh[] = []; let t0 = performance.now(); g.updateMatrixWorld(true); g.traverse((o) => { const m = o as THREE.Mesh; if (m.isMesh && !m.userData.leaf) M.push(m); });
  let x0 = 1e9, z0 = 1e9, x1 = -1e9, z1 = -1e9;
  for (const m of M) {
    const p = m.geometry.getAttribute("position"), I = m.geometry.index, n = I ? I.count : p.count, w = /water|pool_w/i.test((m.material as THREE.Material).name) ? 1 : 0, P = new Float32Array(p.count * 3);
    for (let i = 0; i < p.count; i++) { a.fromBufferAttribute(p, i).applyMatrix4(m.matrixWorld); P[i * 3] = a.x; P[i * 3 + 1] = a.y; P[i * 3 + 2] = a.z; if ((i & 4095) === 0 && performance.now() - t0 > 4) { yield; t0 = performance.now(); } }
    for (let i = 0; i < n; i += 3) {
      if ((i & 4095) === 0 && performance.now() - t0 > 4) { yield; t0 = performance.now(); } const A = (I ? I.getX(i) : i) * 3, B = (I ? I.getX(i + 1) : i + 1) * 3, C = (I ? I.getX(i + 2) : i + 2) * 3, ya = P[A + 1]!, yb = P[B + 1]!, yc = P[C + 1]!; if (Math.min(ya, yb, yc) < LO || Math.max(ya, yb, yc) > HI) continue;
      a.set(P[A]!, ya, P[A + 2]!); b.set(P[B]! - a.x, yb - ya, P[B + 2]! - a.z); c.set(P[C]! - a.x, yc - ya, P[C + 2]! - a.z); const nx = b.y * c.z - b.z * c.y, ny = b.z * c.x - b.x * c.z, nz = b.x * c.y - b.y * c.x, l = Math.hypot(nx, ny, nz); if (l < 1e-7 || Math.abs(ny) < 0.7 * l) continue; // steep faces are walls; which way it was wound does not matter here
      T.push(a.x, ya, a.z, P[B]!, yb, P[B + 2]!, P[C]!, yc, P[C + 2]!); wet.push(w); x0 = Math.min(x0, a.x, P[B]!, P[C]!); x1 = Math.max(x1, a.x, P[B]!, P[C]!); z0 = Math.min(z0, a.z, P[B + 2]!, P[C + 2]!); z1 = Math.max(z1, a.z, P[B + 2]!, P[C + 2]!);
    }
  }
  if (!wet.length) x0 = z0 = x1 = z1 = 0; x0 = Math.floor(x0); z0 = Math.floor(z0); const w = Math.ceil(x1 - x0) + 1, h = Math.ceil(z1 - z0) + 1, head = new Int32Array(w * h).fill(-1), next: number[] = [], item: number[] = [];
  for (let k = 0; k < wet.length; k++) {
    if ((k & 2047) === 0 && performance.now() - t0 > 4) { yield; t0 = performance.now(); } const q = T.slice(k * 9, k * 9 + 9), X = [q[0]! - x0, q[3]! - x0, q[6]! - x0], Z = [q[2]! - z0, q[5]! - z0, q[8]! - z0], i0 = Math.floor(Math.min(...X)), i1 = Math.floor(Math.max(...X)), j0 = Math.floor(Math.min(...Z)), j1 = Math.floor(Math.max(...Z)), big = (i1 - i0) * (j1 - j0) > 3, s = Math.sign((X[1]! - X[0]!) * (Z[2]! - Z[0]!) - (Z[1]! - Z[0]!) * (X[2]! - X[0]!)) || 1;
    for (let j = j0; j <= j1; j++) for (let i = i0; i <= i1; i++) {
      if (big) { let out = false; for (let e = 0; e < 3 && !out; e++) { const f = (e + 1) % 3, ex = X[f]! - X[e]!, ez = Z[f]! - Z[e]!; out = ((ex * (j + 0.5 - Z[e]!) - ez * (i + 0.5 - X[e]!)) * s) / (Math.hypot(ex, ez) || 1) < -0.72; } if (out) continue; }
      const u = j * w + i; next.push(head[u]!); item.push(k); head[u] = next.length - 1;
    }
  }
  return { x0, z0, w, h, tri: new Float32Array(T), wet: new Uint8Array(wet), head, next: new Int32Array(next), item: new Int32Array(item) };
}
export function floors(tiles: () => Iterable<[string, THREE.Object3D | "loading"]>) {
  const done = new Map<string, { g: THREE.Object3D; grid: Grid | null }>(); let job: { id: string; g: THREE.Object3D; it: Generator<void, Grid> } | null = null; const got: number[] = [], wets: number[] = [];
  return {
    /** once a frame: takes in new tiles, forgets those that are gone */
    step(x: number, z: number) {
      const now = new Map(tiles()); for (const [id, d] of done) if (now.get(id) !== d.g) done.delete(id); if (job && now.get(job.id) !== job.g) job = null;
      if (!job) { let best = 1e9; for (const [id, g] of now) if (g !== "loading" && !done.has(id)) { const d = Math.hypot(g.position.x - x, g.position.z - z); if (d < best) { best = d; job = { id, g, it: build(g) }; } } }
      if (job) { const r = job.it.next(); if (r.done) { done.set(job.id, { g: job.g, grid: r.value }); job = null; } }
    },
    get ready() { return !job && done.size > 0; },
    /** all levels at a point; `wet` tells which of them are water */
    at(x: number, z: number): { y: number[]; wet: number[] } {
      got.length = wets.length = 0;
      for (const { grid: g } of done.values()) {
        if (!g) continue; const i = Math.floor(x - g.x0), j = Math.floor(z - g.z0); if (i < 0 || j < 0 || i >= g.w || j >= g.h) continue; const T = g.tri;
        for (let e = g.head[j * g.w + i]!; e >= 0; e = g.next[e]!) { const k = g.item[e]! * 9, ax = T[k]!, az = T[k + 2]!, bx = T[k + 3]! - ax, bz = T[k + 5]! - az, cx = T[k + 6]! - ax, cz = T[k + 8]! - az, D = bx * cz - bz * cx; if (Math.abs(D) < 1e-9) continue; const px = x - ax, pz = z - az, u = (px * cz - pz * cx) / D, v = (bx * pz - bz * px) / D; if (u < -1e-3 || v < -1e-3 || u + v > 1.001) continue; got.push(T[k + 1]! + u * (T[k + 4]! - T[k + 1]!) + v * (T[k + 7]! - T[k + 1]!)); wets.push(g.wet[g.item[e]!]!); }
      }
      return { y: got, wet: wets };
    },
  };
}
