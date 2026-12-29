/** web/public/c/walls.bin: the outline of everything a body cannot enter, taken from the real geometry (fine tiles + standing props).  `bun web/walls_make.ts`
 *  Per 200 m chunk a 0.1 m height field (levels to stand on, solid spans); a flood from the movers' routes finds the ground people can reach over the whole campus;
 *  its rim, moved from the cell borders onto the faces themselves, becomes the chains.  Format: see `write`. */
import { createRequire } from "module";
import { readdirSync, renameSync } from "fs";
const C = `${import.meta.dir}/public/c/`, D = await (createRequire(import.meta.url)(`${import.meta.dir}/public/draco/draco_decoder.js`) as () => Promise<any>)();
/** what a body does: steps up STEP, jumps JUMP, drops DROP; solid between feet + KNEE and feet + HEAD */
export const STEP = 0.24, JUMP = 0.9, /** under a roof only this high: nobody jumps in through a window */ SILL = 0.36, DROP = 1.35, KNEE = 0.25, HEAD = 1.62, CELL = 0.1, SIZE = 2000, M = 8, W = SIZE + 2 * M;
export type Soup = { name: string; x0: number; y0: number; x1: number; y1: number; /** x east, y north, z up, metres */ P: Float32Array; I: Uint32Array; kind: string; prop: boolean; wet: boolean; ground: boolean };
/** foliage is not solid; ivy hangs on walls that are */
const LEAF = /^(card|leaf)|ivy|herb/, WET = /water|pool_w/i, MOVES = /^(person_walk|person_stand|rider|jog|push_bike)_/;

async function glb(f: string) { const b = new Uint8Array(await Bun.file(C + f).arrayBuffer()), v = new DataView(b.buffer), n = v.getUint32(12, true); return { b, j: JSON.parse(new TextDecoder().decode(b.subarray(20, 20 + n))), bin: 28 + n }; }
/** positions and triangles of one Draco primitive, in the file's own axes (y up) */
function decode(g: Awaited<ReturnType<typeof glb>>, p: any): [Float32Array, Uint32Array] {
  const e = p.extensions.KHR_draco_mesh_compression, bv = g.j.bufferViews[e.bufferView], dec = new D.Decoder(), buf = new D.DecoderBuffer(), m = new D.Mesh(); buf.Init(new Int8Array(g.b.buffer, g.bin + (bv.byteOffset ?? 0), bv.byteLength), bv.byteLength); if (!dec.DecodeBufferToMesh(buf, m).ok()) throw new Error("draco");
  const np = m.num_points(), nf = m.num_faces(), a = dec.GetAttributeByUniqueId(m, e.attributes.POSITION), nb = np * 12, q = D._malloc(nb); dec.GetAttributeDataArrayForAllPoints(m, a, D.DT_FLOAT32, nb, q); const P = new Float32Array(D.HEAPF32.buffer, q, np * 3).slice(); D._free(q);
  const ib = nf * 12, r = D._malloc(ib); dec.GetTrianglesUInt32Array(m, ib, r); const I = new Uint32Array(D.HEAPF32.buffer, r, nf * 3).slice(); D._free(r); for (const o of [m, buf, dec]) D.destroy(o); return [P, I];
}
/** small things as upright prisms over the convex hull of what stands between ankle and head: a row of bicycles becomes one block, a lamp its pole */
const PLAIN = /^(bike|bin|lamp|bannerpole|sign|bollard|camera|flagpole|person_stand|sit_|car|ev|campus_bus|truck|trike|table|planter|seat_granite_(ends|lid|slab)|seat_brick|seat_drum|seat_gift_[ab]|seat_planter|mon_plate)/;
function prism(P: Float32Array, I: Uint32Array): [Float32Array, Uint32Array] {
  const Q: number[][] = [], A = new Float64Array(24), B = new Float64Array(24); let hi = 0; for (let i = 1; i < P.length; i += 3) hi = Math.max(hi, P[i]!); const lo = Math.min(0.22, hi * 0.4);
  for (let q = 0; q < I.length; q += 3) { for (let e = 0; e < 3; e++) for (let h = 0; h < 3; h++) A[e * 3 + h] = P[I[q + e]! * 3 + h]!; let n = cut(A, 3, B, 1, lo, 1); n = cut(B, n, A, 1, 1.75, -1); for (let h = 0; h < n; h++) Q.push([A[h * 3]!, A[h * 3 + 2]!]); }
  if (Q.length < 3) return [P, I]; Q.sort((a, b) => a[0]! - b[0]! || a[1]! - b[1]!); const half = (L: number[][]) => { const H: number[][] = []; for (const p of L) { while (H.length > 1 && (H[H.length - 1]![0]! - H[H.length - 2]![0]!) * (p[1]! - H[H.length - 2]![1]!) - (H[H.length - 1]![1]! - H[H.length - 2]![1]!) * (p[0]! - H[H.length - 2]![0]!) <= 1e-6) H.pop(); H.push(p); } H.pop(); return H; };
  const H = [...half(Q), ...half(Q.reverse())]; for (;;) { let m = 0.045, w = -1; for (let i = 0; H.length > 4 && i < H.length; i++) { const a = H[(i + H.length - 1) % H.length]!, b = H[i]!, c = H[(i + 1) % H.length]!, l = Math.hypot(c[0]! - a[0]!, c[1]! - a[1]!), h = Math.abs((c[0]! - a[0]!) * (b[1]! - a[1]!) - (c[1]! - a[1]!) * (b[0]! - a[0]!)) / (l || 1); if (h < m) { m = h; w = i; } } if (w < 0) break; H.splice(w, 1); }
  const n = H.length, V = new Float32Array(n * 6), T: number[] = []; H.forEach((h, i) => { V.set([h[0]!, 0, h[1]!, h[0]!, hi, h[1]!], i * 6); const j = (i + 1) % n; T.push(i * 2, j * 2, j * 2 + 1, i * 2, j * 2 + 1, i * 2 + 1); if (i > 1) T.push(1, i * 2 - 1, i * 2 + 1); }); return [V, new Uint32Array(T)];
}
const box = (s: Soup) => { s.x0 = s.y0 = 1e9; s.x1 = s.y1 = -1e9; const P = s.P; for (let i = 0; i < P.length; i += 3) { const x = P[i]!, y = P[i + 1]!; if (x < s.x0) s.x0 = x; if (x > s.x1) s.x1 = x; if (y < s.y0) s.y0 = y; if (y > s.y1) s.y1 = y; } return s; };
type Tree = { k: string; x: number; y: number; s: number; r: number; v: number; z?: number };
/** trees.glb: round trunks go to trunks.json; hedges, which are long boxes, and the iron props of the old sophora join the solids */
export async function plants(trees: Tree[]) {
  const g = await glb("trees.glb"), S: Soup[] = [], R: Record<string, [number, number]> = {}, V = new Map<string, any[]>(), H = [0.3, 0.6, 0.9, 1.2], r3 = (v: number) => Math.round(v * 1000) / 1000, pick = (L: number[], f: number) => L.sort((a, b) => a - b)[Math.min(L.length - 1, Math.floor(L.length * f))] ?? 0;
  const read = (i: number) => { const a = g.j.accessors[i], w = g.j.bufferViews[a.bufferView], o = g.bin + (w.byteOffset ?? 0) + (a.byteOffset ?? 0), n = a.count * (a.type === "VEC3" ? 3 : 1); return a.componentType === 5126 ? new Float32Array(g.b.buffer.slice(o, o + n * 4)) : a.componentType === 5123 ? new Uint16Array(g.b.buffer.slice(o, o + n * 2)) : new Uint32Array(g.b.buffer.slice(o, o + n * 4)); };
  for (const nd of g.j.nodes) { const k = nd.name.replace(/_\d+$/, ""); (V.get(k) ?? V.set(k, []).get(k)!).push(nd); }
  for (const nd of g.j.nodes) {
    const bark = H.map(() => [] as number[]), leaf = H.map(() => [] as number[]); let top = 0, green = 0; const card: number[][] = [];
    for (const p of g.j.meshes[nd.mesh].primitives) {
      const m = g.j.materials[p.material].name, soft = LEAF.test(m), P = read(p.attributes.POSITION), I = read(p.indices); if (/iron/.test(m)) { place(nd.name, P as Float32Array, Uint32Array.from(I)); continue; } for (let i = 0; i < P.length; i += 3) if (soft) { green = Math.max(green, P[i + 1]!); card.push([P[i]!, P[i + 1]!, P[i + 2]!]); } else top = Math.max(top, P[i + 1]!);
      H.forEach((h, n) => { for (let q = 0; q < I.length; q += 3) for (let e = 0; e < 3; e++) { const a = I[q + e]! * 3, b = I[q + ((e + 1) % 3)]! * 3, u = P[a + 1]! - h, v = P[b + 1]! - h; if (u * v < 0) { const t = u / (u - v); (soft ? leaf : bark)[n]!.push(Math.hypot(P[a]! + (P[b]! - P[a]!) * t, P[a + 2]! + (P[b + 2]! - P[a + 2]!) * t)); } } });
    }
    if (/^hedge/.test(nd.name)) { const w = pick(card.map((c) => Math.abs(c[2]!)), 0.94), h = pick(card.map((c) => c[1]!), 0.95), V = new Float32Array([-1.02, 0, -w, 1.02, 0, -w, 1.02, 0, w, -1.02, 0, w, -1.02, h, -w, 1.02, h, -w, 1.02, h, w, -1.02, h, w]); place(nd.name, V, new Uint32Array([0, 1, 5, 0, 5, 4, 1, 2, 6, 1, 6, 5, 2, 3, 7, 2, 7, 6, 3, 0, 4, 3, 4, 7, 4, 5, 6, 4, 6, 7])); R[nd.name] = [0, r3(h)]; continue; }
    const bush = /^(lilac|redbud|forsythia|bamboo|juniper_low|juniper_spread|cypress|reed|rose|shrub_ball|lotus)/.test(nd.name), L = bush ? leaf.filter((l) => l.length > 9).slice(0, 3) : bark.filter((l) => l.length); // a bush: half of its leaves at knee to waist are farther out; a trunk: all round it
    R[nd.name] = [r3(pick(L.map((l) => pick(l, bush ? 0.5 : 0.9)), 0.5) || pick(bark.flat(), 0.5)), r3(bush ? green * 0.95 : top)];
  }
  function place(id: string, P: Float32Array, I: Uint32Array) { const k = id.replace(/_\d+$/, ""), v = +id.match(/\d+$/)![0], n = V.get(k)!.length; for (const t of trees) if (t.k === k && t.v % n === v) S.push(stand(P, I, [t.x, t.y, t.z ?? 0.02, t.r, t.s], id)); }
  return { S, R };
}
/** a copy of a model (y up) set down on the campus: x, y, z, degrees, scale */
function stand(q: Float32Array, I: Uint32Array, [x, y, z, r, s]: number[], name: string): Soup { const P = new Float32Array(q.length), c = Math.cos((r! * Math.PI) / 180) * s!, d = Math.sin((r! * Math.PI) / 180) * s!; for (let i = 0; i < q.length; i += 3) { const a = q[i]!, b = -q[i + 2]!; P[i] = x! + a * c - b * d; P[i + 1] = y! + a * d + b * c; P[i + 2] = z! + q[i + 1]! * s!; } return box({ name, x0: 0, y0: 0, x1: 0, y1: 0, P, I, kind: name, prop: true, wet: false, ground: false }); }
export async function world(place: { props: Record<string, number[][]>; trees: Tree[] }, simple = true) {
  const S: Soup[] = [];
  for (const f of readdirSync(C).filter((f) => /^n_-?\d+_-?\d+\.glb$/.test(f))) {
    const g = await glb(f), [ix, iy] = f.slice(2, -4).split("_").map(Number) as [number, number], ox = (ix + 0.5) * 200, oy = (iy + 0.5) * 200;
    for (const nd of g.j.nodes) for (const p of g.j.meshes[nd.mesh].primitives) {
      const kind = g.j.materials[p.material].name.replace(/^X_/, ""); if (LEAF.test(kind)) continue; const [q, I] = decode(g, p); for (let i = 0; i < q.length; i += 3) { const x = q[i]!, y = q[i + 1]!, z = q[i + 2]!; q[i] = x + ox; q[i + 1] = oy - z; q[i + 2] = y; }
      S.push(box({ name: f, x0: 0, y0: 0, x1: 0, y1: 0, P: q, I, kind, prop: false, wet: WET.test(kind), ground: nd.name.startsWith("G_") }));
    }
  }
  const g = await glb("props.glb");
  for (const [k, L] of Object.entries(place.props)) {
    if (MOVES.test(k) || !L.length) continue; const nd = g.j.nodes.find((n: any) => n.name === `${k}@1`); if (!nd) { console.warn("no asset", k); continue; } let [q, I] = decode(g, g.j.meshes[nd.mesh].primitives[0]); if (simple && PLAIN.test(k)) [q, I] = prism(q, I);
    for (const t of L) S.push(stand(q, I, t, k));
  }
  const t = await plants(place.trees); S.push(...t.S); return { S, trunks: t.R };
}

// ---------- the height field of one chunk ----------
/** a growing linked list: one entry per triangle and cell */
class Pool { next = new Int32Array(1 << 22); a = new Float32Array(1 << 22); b = new Float32Array(1 << 22); t = new Int32Array(1 << 22); n = 0; head = new Int32Array(W * W);
  clear() { this.n = 0; this.head.fill(-1); }
  add(c: number, a: number, b: number, t: number) { const n = this.n++; if (n === this.a.length) for (const k of ["next", "a", "b", "t"] as const) { const o = this[k], q = new (o.constructor as any)(o.length * 2); q.set(o); (this as any)[k] = q; } this.a[n] = a; this.b[n] = b; this.t[n] = t; this.next[n] = this.head[c]!; this.head[c] = n; } }
const grow = <A extends Float32Array | Int32Array | Uint8Array>(o: A, n: number): A => { if (o.length >= n) return o; const q = new (o.constructor as any)(Math.max(n, o.length * 2)) as A; q.set(o as any); return q; };
export class Field {
  /** corner of the chunk with its margin, metres */ X = 0; Y = 0;
  spans = new Pool(); flats = new Pool();
  /** highest ceiling over a cell */ roof = new Float32Array(W * W);
  /** corners of the chunk's triangles, local, and which soup each comes from */ T = new Float32Array(9 << 20); of = new Int32Array(1 << 20); nt = 0; soups: Soup[] = [];
  sp = new Int32Array(W * W + 1); lo = new Float32Array(1 << 22); hi = new Float32Array(1 << 22);
  lv = new Int32Array(W * W + 1); lz = new Float32Array(1 << 22);
  /** nodes: the levels one can stand on; `nb` the lowest level that leads up to it by small steps */ nd = new Int32Array(W * W + 1); nz = new Float32Array(1 << 22); nb = new Float32Array(1 << 22); fl = new Uint8Array(1 << 22); cell = new Int32Array(1 << 22); link = new Int32Array(1 << 24); nn = 0;
  build(S: Soup[], ix: number, iy: number) {
    this.X = ix * 200 - M * CELL; this.Y = iy * 200 - M * CELL; this.spans.clear(); this.flats.clear(); this.nt = 0; this.soups = S; this.roof.fill(-99); const L = W * CELL;
    S.forEach((s, k) => { if (s.x1 >= this.X && s.y1 >= this.Y && s.x0 <= this.X + L && s.y0 <= this.Y + L) this.put(s, k); }); if (!this.nt) return false; this.sort(); this.links(); return true;
  }
  private put(s: Soup, k: number) {
    const { P, I } = s, { X, Y } = this, L = W * CELL, A = new Float64Array(24), B = new Float64Array(24), K = new Float64Array(24);
    for (let q = 0; q < I.length; q += 3) {
      const a = I[q]! * 3, b = I[q + 1]! * 3, c = I[q + 2]! * 3, ax = P[a]! - X, bx = P[b]! - X, cx = P[c]! - X; if ((ax < 0 && bx < 0 && cx < 0) || (ax >= L && bx >= L && cx >= L)) continue;
      const ay = P[a + 1]! - Y, by = P[b + 1]! - Y, cy = P[c + 1]! - Y; if ((ay < 0 && by < 0 && cy < 0) || (ay >= L && by >= L && cy >= L)) continue;
      const az = P[a + 2]!, bz = P[b + 2]!, cz = P[c + 2]!, z0 = Math.min(az, bz, cz), z1 = Math.max(az, bz, cz); 
      const ux = bx - ax, uy = by - ay, uz = bz - az, vx = cx - ax, vy = cy - ay, vz = cz - az, nx = uy * vz - uz * vy, ny = uz * vx - ux * vz, nz = ux * vy - uy * vx, l = Math.hypot(nx, ny, nz); if (l < 1e-9) continue;
      const flat = Math.abs(nz) >= 0.7 * l, level = flat && !s.prop && z0 >= -5 && z1 <= 9; const high = flat && !level && !s.prop && z0 > 12; if (z0 > 32 && !high) continue; // a roof: only that it is there
      if (!high) { if (this.nt === this.of.length) { this.T = grow(this.T, this.T.length * 2); this.of = grow(this.of, this.of.length * 2); } const t = this.nt++; this.T.set([ax, ay, az, bx, by, bz, cx, cy, cz], t * 9); this.of[t] = k; } const t = this.nt - 1, to = level ? this.flats : this.spans;
      // rows, then cells: the triangle is cut by the strip and then by the square
      const j0 = Math.max(0, Math.floor(Math.min(ay, by, cy) / CELL)), j1 = Math.min(W - 1, Math.floor(Math.max(ay, by, cy) / CELL)), gx = level ? -nx / nz : 0, gy = level ? -ny / nz : 0;
      A[0] = ax; A[1] = ay; A[2] = az; A[3] = bx; A[4] = by; A[5] = bz; A[6] = cx; A[7] = cy; A[8] = cz;
      for (let j = j0; j <= j1; j++) {
        let n = 3, R = A; if (j1 > j0) { n = cut(A, 3, K, 1, j * CELL, 1); n = cut(K, n, B, 1, (j + 1) * CELL, -1); R = B; if (!n) continue; } let xa = 1e9, xb = -1e9, za = 1e9, zb = -1e9; for (let i = 0; i < n; i++) { const x = R[i * 3]!, z = R[i * 3 + 2]!; if (x < xa) xa = x; if (x > xb) xb = x; if (z < za) za = z; if (z > zb) zb = z; }
        const i0 = Math.max(0, Math.floor(xa / CELL)), i1 = Math.min(W - 1, Math.floor(xb / CELL)); if (i0 > i1) continue; if (high) { for (let i = i0; i <= i1; i++) this.roof[j * W + i] = 99; continue; }
        if (level) { const e = az + gy * ((j + 0.5) * CELL - ay); for (let i = i0; i <= i1; i++) { const z = e + gx * ((i + 0.5) * CELL - ax); to.add(j * W + i, z < za ? za : z > zb ? zb : z, s.wet ? 1 : 0, t); } }
        else if (flat && !s.prop) for (let i = i0; i <= i1; i++) { if (zb > this.roof[j * W + i]!) this.roof[j * W + i] = zb; to.add(j * W + i, za, zb, t); }
        else if (xa >= i0 * CELL && i0 === i1) to.add(j * W + i0, za, zb, t);
        else for (let i = i0; i <= i1; i++) { let m = cut(R, n, K, 0, i * CELL, 1); m = cut(K, m, B2, 0, (i + 1) * CELL, -1); if (!m) continue; let a = 1e9, b = -1e9; for (let h = 0; h < m; h++) { const z = B2[h * 3 + 2]!; if (z < a) a = z; if (z > b) b = z; } to.add(j * W + i, a, b, t); }
      }
    }
  }
  /** lists to sorted rows: merged spans, levels, and the nodes on them */
  private sort() {
    const { spans: s, flats: f } = this, a = new Float64Array(4096), b = new Float64Array(4096); let ns = 0, nl = 0, nn = 0;
    for (let c = 0; c < W * W; c++) {
      this.sp[c] = ns; this.lv[c] = nl; this.nd[c] = nn; let n = 0; for (let e = s.head[c]!; e >= 0 && n < 4095; e = s.next[e]!) { let i = n++; const v = s.a[e]!; while (i > 0 && a[i - 1]! > v) { a[i] = a[i - 1]!; b[i] = b[i - 1]!; i--; } a[i] = v; b[i] = s.b[e]!; }
      if (ns + n >= this.lo.length) { this.lo = grow(this.lo, ns + n + 1); this.hi = grow(this.hi, ns + n + 1); } const s0 = ns; for (let i = 0; i < n; i++) if (ns > s0 && a[i]! <= this.hi[ns - 1]! + 0.03) { if (b[i]! > this.hi[ns - 1]!) this.hi[ns - 1] = b[i]!; } else { this.lo[ns] = a[i]!; this.hi[ns++] = b[i]!; }
      n = 0; for (let e = f.head[c]!; e >= 0 && n < 4095; e = f.next[e]!) { let i = n++; const v = f.a[e]!; while (i > 0 && a[i - 1]! > v) { a[i] = a[i - 1]!; b[i] = b[i - 1]!; i--; } a[i] = v; b[i] = f.b[e]!; }
      if (nl + n >= this.lz.length) this.lz = grow(this.lz, nl + n + 1); if (nn + n >= this.nz.length) { for (const k of ["nz", "nb", "fl", "cell"] as const) (this as any)[k] = grow(this[k], nn + n + 1); this.link = grow(this.link, this.nz.length * 4); }
      let low = 1e9; for (let i = 0; i < n; i++) {
        const z = a[i]!; if (nl === this.lv[c] || z > this.lz[nl - 1]! + 0.01) this.lz[nl++] = z; if (low > 1e8) low = z; if (i + 1 < n && a[i + 1]! <= z + STEP) continue; let free = i + 1 >= n || a[i + 1]! > z + HEAD; for (let k = s0; k < ns && free; k++) if (this.hi[k]! > z + KNEE && this.lo[k]! < z + HEAD) free = false;
        this.nz[nn] = z; this.nb[nn] = low; this.fl[nn] = (free ? FREE : 0) | (b[i] ? WETF : 0) | (this.roof[c]! > z + HEAD || (n && a[n - 1]! > z + HEAD) ? COVER : 0); this.cell[nn++] = c; low = 1e9;
      }
    }
    this.sp[W * W] = ns; this.lv[W * W] = nl; this.nd[W * W] = this.nn = nn;
  }
  /** where a step to each side leads (E, N, W, S), -1 = nowhere */
  private links() {
    const { nd, nz, nb, fl, cell, link } = this, open = (k: number) => (fl[k]! & (FREE | WETF)) === FREE; for (let k = 0; k < this.nn; k++) {
      if (!open(k)) { link[k * 4] = link[k * 4 + 1] = link[k * 4 + 2] = link[k * 4 + 3] = -1; continue; } const c = cell[k]!, i = c % W, j = (c / W) | 0, z = nz[k]!;
      for (let d = 0; d < 4; d++) { let to = -1; if (d === 0 ? i < W - 1 : d === 1 ? j < W - 1 : d === 2 ? i > 0 : j > 0) { const n = c + STEPS[d]!; for (let q = nd[n + 1]! - 1; q >= nd[n]!; q--) { if (nb[q]! > z + STEP) { if (nz[q]! <= z + ((fl[q]! | fl[k]!) & COVER ? SILL : JUMP) && open(q)) to = q; continue; } if (open(q) && z - nz[q]! <= DROP) to = q; else if (fl[q]! & WETF) to = -1; break; } } link[k * 4 + d] = to; }
    }
    // a body is 0.52 m across: four cells each way
    for (let k = 0; k < this.nn; k++) { let ok = open(k); for (let d = 0; d < 4 && ok; d++) { const t = link[k * 4 + d]!; ok = t >= 0 && link[t * 4 + ((d + 1) & 3)]! >= 0; } if (ok) fl[k]! |= ROOMY; }
    for (let k = 0; k < this.nn; k++) if (fl[k]! & ROOMY) for (let d = 0; d < 4; d++) { const a = link[k * 4 + d]!, b = link[k * 4 + ((d + 1) & 3)]!; if (fl[a]! & ROOMY && fl[b]! & ROOMY && fl[link[a * 4 + ((d + 1) & 3)]!]! & ROOMY) { fl[k]! |= CORE; break; } }
  }
  /** connected pieces of the ground by steps and jumps either way, open ground and ground under a roof apart; `doors` counts the cells along which two pieces touch, `oneWay` the drops too high to jump back up */
  comp = new Int32Array(1 << 22); comps = 0;
  pieces(oneWay?: Set<number>, doors?: Map<number, number>, area?: number[]) {
    const n = this.nn, { fl, link, nz, cell } = this, up = (this.comp = grow(this.comp, n)); for (let k = 0; k < n; k++) up[k] = k; const root = (a: number) => { while (up[a] !== a) a = up[a] = up[up[a]!]!; return a; };
    for (let k = 0; k < n; k++) if (fl[k]! & CORE) for (let d = 0, a = root(k); d < 4; d++) { const t = link[k * 4 + d]!; if (t < 0 || up[t] === a || !(fl[t]! & CORE) || (fl[k]! ^ fl[t]!) & COVER || Math.abs(nz[k]! - nz[t]!) > (fl[k]! & COVER ? SILL : JUMP)) continue; const b = root(t); if (a < b) up[b] = a; else { up[a] = b; a = b; } }
    let m = 0; for (let k = 0; k < n; k++) up[k] = fl[k]! & CORE ? (up[k] === k ? m++ : up[up[k]!]!) : -1; // a root comes before its members, so `up` of the root is already a number
    this.comps = m; if (!oneWay || !doors || !area) return; for (let i = 0; i < m; i++) area[i] = 0;
    for (let k = 0; k < n; k++) if (fl[k]! & CORE) { const own = this.own(cell[k]!); if (own) area[up[k]!]! += CELL * CELL * (fl[k]! & COVER ? -1 : 1); for (let d = 0; d < 4; d++) { const t = link[k * 4 + d]!; if (t < 0 || !(fl[t]! & CORE) || up[k] === up[t]) continue; const q = up[k]! * 0x4000000 + up[t]!; if (Math.abs(nz[k]! - nz[t]!) > ((fl[k]! | fl[t]!) & COVER ? SILL : JUMP)) oneWay.add(q); else doors.set(q, (doors.get(q) ?? 0) + (own ? CELL : 0)); } }
  }
  /** not in the margin */
  own(c: number) { const i = c % W, j = (c / W) | 0; return i >= M && j >= M && i < M + SIZE && j < M + SIZE; }
  /** marks what the flood reached: the core and the rim a body's edge gets to */
  reach(ok: Uint8Array) {
    const { fl, link, comp, nn } = this; let now: number[] = []; for (let k = 0; k < nn; k++) if (fl[k]! & CORE && ok[comp[k]!]) fl[k]! |= REACH;
    const add = (t: number, to: number[]) => { if (t >= 0 && !(fl[t]! & REACH) && (!(fl[t]! & CORE) || ok[comp[t]!])) { fl[t]! |= REACH; to.push(t); } };
    for (let k = 0; k < nn; k++) if ((fl[k]! & (CORE | REACH)) === (CORE | REACH)) for (let d = 0; d < 4; d++) { const t = link[k * 4 + d]!; add(t, now); add(link[t * 4 + ((d + 1) & 3)]!, now); }
    for (let r = 0; r < 1; r++) { const next: number[] = []; for (const k of now) for (let d = 0; d < 4; d++) { const t = link[k * 4 + d]!; if (t >= 0 && Math.abs(this.nz[t]! - this.nz[k]!) <= STEP) add(t, next); } now = next; }
  }
  /** nodes of the cell under a point */
  at(x: number, y: number): number { const i = Math.floor((x - this.X) / CELL), j = Math.floor((y - this.Y) / CELL); return i < 0 || j < 0 || i >= W || j >= W ? -1 : j * W + i; }
}
export const FREE = 1, WETF = 2, CORE = 4, REACH = 8, /** something flat overhead */ COVER = 16, ROOMY = 32, STEPS = [1, W, -1, -W];
const B2 = new Float64Array(24);
/** cuts a convex polygon at axis k = v, keeps the side `s` */
function cut(A: Float64Array, n: number, O: Float64Array, k: number, v: number, s: number) {
  let m = 0; for (let i = 0; i < n; i++) { const a = i * 3, b = (i + 1 === n ? 0 : i + 1) * 3, p = (A[a + k]! - v) * s, q = (A[b + k]! - v) * s; if (p >= 0) { O[m] = A[a]!; O[m + 1] = A[a + 1]!; O[m + 2] = A[a + 2]!; m += 3; } if (p > 0 ? q < 0 : p < 0 && q > 0) { const t = p / (p - q); O[m] = A[a]! + (A[b]! - A[a]!) * t; O[m + 1] = A[a + 1]! + (A[b + 1]! - A[a + 1]!) * t; O[m + 2] = A[a + 2]! + (A[b + 2]! - A[a + 2]!) * t; O[m + k] = v; m += 3; } }
  return m / 3;
}

// ---------- the flood over the whole campus ----------
type Strip = { pos: ArrayLike<number>; z: ArrayLike<number>; c: ArrayLike<number> };
type Piece = { base: number; n: number; strips: [Strip, Strip, Strip, Strip]; one: Set<number>; doors: Map<number, number>; area: number[] };
/** a place where a player appears: door of a room or start of a view */
export type Spot = { n: string; x: number; y: number; z?: number; level?: number };
export type Routes = Record<string, { p: number[] }[]>;
export const chunks = (S: Soup[]) => { let x0 = 1e9, y0 = 1e9, x1 = -1e9, y1 = -1e9; for (const s of S) { x0 = Math.min(x0, s.x0); y0 = Math.min(y0, s.y0); x1 = Math.max(x1, s.x1); y1 = Math.max(y1, s.y1); } const L: [number, number][] = []; for (let j = Math.floor(y0 / 200); j <= Math.floor(y1 / 200); j++) for (let i = Math.floor(x0 / 200); i <= Math.floor(x1 / 200); i++) L.push([i, j]); return L; };
/** m2 of roofed floor per metre of mouth from which on it is a hollow model, no arcade */
export const ROOM = 40;
/** which pieces of each chunk the movers' ground leads to */
export function flood(F: Field, S: Soup[], L: [number, number][], routes: Routes, say = console.log, spots: Spot[] = []) {
  const held = new Map<Spot, [number, number][]>();
  const P = new Map<string, Piece>(), seeds: number[] = [], lost: [string, number, number, number, number][] = [], pts = new Map<string, [string, number, number, number, number][]>(); let base = 0;
  for (const [k, R] of Object.entries(routes)) R.forEach((r, q) => { for (let i = 0; i < r.p.length; i += 3) { const x = r.p[i]!, y = r.p[i + 1]!, id = `${Math.floor(x / 200)}|${Math.floor(y / 200)}`; (pts.get(id) ?? pts.set(id, []).get(id)!).push([k, q, x, y, r.p[i + 2]!]); } });
  for (const [ix, iy] of L) {
    if (!F.build(S, ix, iy)) continue; const one = new Set<number>(), doors = new Map<number, number>(), area: number[] = []; F.pieces(one, doors, area); const Q = [0, 1, 2, 3].map(() => ({ pos: [] as number[], z: [] as number[], c: [] as number[] })), put = (s: (typeof Q)[0], p: number, c: number) => { for (let k = F.nd[c]!; k < F.nd[c + 1]!; k++) if (F.comp[k]! >= 0) { s.pos.push(p); s.z.push(F.nz[k]!); s.c.push(F.comp[k]! + base); } };
    for (let p = M; p < M + SIZE; p++) { put(Q[0]!, p, p * W + M); put(Q[1]!, p, p * W + M + SIZE); put(Q[2]!, p, M * W + p); put(Q[3]!, p, (M + SIZE) * W + p); } const strips = Q.map((q) => ({ pos: Uint16Array.from(q.pos), z: Float32Array.from(q.z), c: Int32Array.from(q.c) })) as unknown as Piece["strips"]; P.set(`${ix}|${iy}`, { base, n: F.comps, strips, one, doors, area });
    for (const q of pts.get(`${ix}|${iy}`) ?? []) { const c = F.at(q[2], q[3]); let b = -1, e = 0.6; for (let k = F.nd[c]!; k < F.nd[c + 1]!; k++) if (F.comp[k]! >= 0 && Math.abs(F.nz[k]! - q[4]) < e) { e = Math.abs(F.nz[k]! - q[4]); b = k; } if (b < 0) lost.push(q); else seeds.push(F.comp[b]! + base); }
    for (const q of spots) if (Math.floor(q.x / 200) === ix && Math.floor(q.y / 200) === iy) { const c = F.at(q.x, q.y), H: [number, number][] = []; for (let k = F.nd[c]!; k < F.nd[c + 1]!; k++) if (F.comp[k]! >= 0) H.push([F.nz[k]!, F.comp[k]! + base]); held.set(q, H); }
    base += F.comps;
  }
  const up = new Int32Array(base).map((_, i) => i), root = (a: number) => { while (up[a] !== a) a = up[a] = up[up[a]!]!; return a; }, join = (a: Strip, b: Strip) => { let i = 0; for (let k = 0; k < b.pos.length; k++) { while (i < a.pos.length && (a.pos[i]! < b.pos[k]! || (a.pos[i] === b.pos[k] && a.z[i]! < b.z[k]! - 0.02))) i++; if (i < a.pos.length && a.pos[i] === b.pos[k] && Math.abs(a.z[i]! - b.z[k]!) <= 0.02) up[root(a.c[i]!)] = root(b.c[k]!); } };
  for (const [id, p] of P) { const [ix, iy] = id.split("|").map(Number) as [number, number], e = P.get(`${ix + 1}|${iy}`), n = P.get(`${ix}|${iy + 1}`); if (e) join(p.strips[1], e.strips[0]); if (n) join(p.strips[3], n.strips[2]); }
  // hollow houses and podiums: a large roofed floor that a hole in the model opens to the outside only by a narrow mouth is no room
  const down = new Map<number, number[]>(), area = new Float64Array(base), mouth = new Float64Array(base), used = new Set<number>(), way = (a: number, b: number) => (down.get(a) ?? down.set(a, []).get(a)!).push(b), pair = (p: Piece, q: number): [number, number] => [root(Math.floor(q / 0x4000000) + p.base), root((q % 0x4000000) + p.base)];
  for (const p of P.values()) p.area.forEach((a, i) => { area[root(p.base + i)]! += a; }); for (const s of seeds) used.add(root(s));
  for (const p of P.values()) { for (const q of p.one) way(...pair(p, q)); for (const [q, n] of p.doors) { const [a, b] = pair(p, q); way(a, b); if (area[a]! < 0 && area[b]! > 40) mouth[a]! += n; } }
  const shut = (r: number) => area[r]! < -4 && -area[r]! > ROOM * mouth[r]!;
  const ok = new Uint8Array(base), S0 = new Map<number, number>(); for (const s of seeds) { const r = root(s); S0.set(r, (S0.get(r) ?? 0) + 1); } say("pieces", base, "seeded", [...S0.values()].sort((a, b) => b - a).slice(0, 12).join(" "), "lost route points", lost.length);
  const st = [[...S0].sort((a, b) => b[1] - a[1])[0]![0]]; for (const r of st) ok[r] = 1; const hollow = new Set<number>(), spread = () => { while (st.length) for (const b of down.get(st.pop()!) ?? []) if (!ok[b]) { if (shut(b)) { hollow.add(b); continue; } ok[b] = 1; st.push(b); } }; spread();
  // a door that leads into a closed court opens that court; the door stands on the highest ground people reach there
  for (const [q, H] of held) { if (!H.some(([, c]) => ok[root(c)]) && H.length && q.z === undefined) { const r = root(H[0]![1]); say("only through a door:", q.n, `${area[r]!.toFixed(0)} m2`); ok[r] = 1; st.push(r); spread(); } for (const [z, c] of H) if (ok[root(c)] && (q.z === undefined || Math.abs(z - q.z) < 0.6)) q.level = Math.round(z * 100) / 100; }
  const wide = new Set<number>(), s2 = st.concat([...S0].sort((a, b) => b[1] - a[1])[0]![0]); while (s2.length) for (const b of down.get(s2.pop()!) ?? []) if (!wide.has(b)) { wide.add(b); s2.push(b); } const cut = [...wide].filter((r) => !ok[r] && area[r]! > 4); if (cut.length) say("open ground lost behind hollow houses:", cut.map((r) => `${r}:${area[r]!.toFixed(0)}`).join(" "));
  const roofed: { r: number; a: number; mouth: number; ok: boolean; route: boolean }[] = []; for (let r = 0; r < base; r++) if (root(r) === r && area[r]! < -4 && (ok[r] || hollow.has(r))) roofed.push({ r, a: -area[r]!, mouth: mouth[r]!, ok: !!ok[r], route: used.has(r) });
  const out = new Map<string, Uint8Array>(); for (const [id, p] of P) { const q = new Uint8Array(p.n); for (let i = 0; i < p.n; i++) q[i] = ok[root(p.base + i)]!; out.set(id, q); } return { ok: out, lost, roofed, cut, group: (id: string, comp: number) => { const p = P.get(id); return p ? root(p.base + comp) : -1; } };
}

// ---------- the rim of the reached ground ----------
/** one point per 0.1 m of rim: place, what stands there, and what kind of rim it is */
export type Rim = { x: number; y: number; lo: number; top: number; f: number; kind: number };
export const SOLID = 0, EDGE = 1, CRACK = 2;
const P0 = new Float64Array(36), P1 = new Float64Array(36);
export class Outline {
  constructor(public F: Field) {}
  /** is there a rim between node k and its side d */
  edge(k: number, d: number) { const F = this.F; if (!(F.fl[k]! & REACH)) return false; const t = F.link[k * 4 + d]!; return t < 0 || !(F.fl[t]! & REACH) || F.nz[t]! - F.nz[k]! > STEP; }
  private same(k: number, d: number) { const F = this.F, t = F.link[k * 4 + d]!; return t >= 0 && F.fl[t]! & REACH && Math.abs(F.nz[t]! - F.nz[k]!) <= STEP ? t : -1; }
  /** the rim goes on: free ground on the left, what blocks on the right */
  next(e: number) { const k = e >> 2, d = e & 3, h = (d + 1) & 3; if (this.edge(k, h)) return k * 4 + h; const a = this.same(k, h); if (a < 0) return -1; if (this.edge(a, d)) return a * 4 + d; const r = this.same(a, d); if (r < 0) return -1; const b = (d + 3) & 3; return this.edge(r, b) ? r * 4 + b : -1; }
  /** the solid in the cell beside node k: what stands between knee and head, and the real face, looked at from the free side */
  private vx: number[] = [];
  face(k: number, d: number): { ext: number; mid: number } | null {
    const F = this.F, c = F.cell[k]! + STEPS[d]!, i = c % W, j = (c / W) | 0, z = F.nz[k]!, ax = d & 1, s = d < 2 ? 1 : -1, x0 = i * CELL, y0 = j * CELL; let best = 1e9, m0 = 0, m1 = 0; this.vx.length = 0;
    for (const L of [F.spans, F.flats]) for (let e = L.head[c]!; e >= 0; e = L.next[e]!) {
      const flat = L === F.flats, za = L.a[e]!, zb = flat ? za : L.b[e]!; if (zb <= z + STEP || za >= z + HEAD) continue; const q = L.t[e]! * 9; for (let h = 0; h < 9; h++) P0[h] = F.T[q + h]!;
      let n = cut(P0, 3, P1, 0, x0, 1); n = cut(P1, n, P0, 0, x0 + CELL, -1); n = cut(P0, n, P1, 1, y0, 1); n = cut(P1, n, P0, 1, y0 + CELL, -1); n = cut(P0, n, P1, 2, z + STEP - 0.01, 1); n = cut(P1, n, P0, 2, z + HEAD, -1);
      for (let h = 0; h < n; h++) { const u = P0[h * 3 + ax]! * s, v = P0[h * 3 + 1 - ax]!; this.vx.push(P0[h * 3]!, P0[h * 3 + 1]!); if (u < best - 0.001) { best = u; m0 = m1 = v; } else if (u < best + 0.001) { if (v < m0) m0 = v; if (v > m1) m1 = v; } }
    }
    return best > 1e8 ? null : { ext: best * s, mid: (m0 + m1) / 2 };
  }
  /** height of what stands there: from lo to top without a gap a body could use */
  private stand(k: number, d: number): [number, number, number] {
    const F = this.F, z = F.nz[k]!, c = F.cell[k]!, i = c % W, j = (c / W) | 0; let lo = 1e9, top = -1e9; const s = c + STEPS[d]!;
    for (let q = F.sp[s]!; q < F.sp[s + 1]!; q++) if (F.hi[q]! > z + STEP && F.lo[q]! < z + HEAD) { lo = Math.min(lo, F.lo[q]!); top = Math.max(top, F.hi[q]!); } for (let q = F.lv[s]!; q < F.lv[s + 1]!; q++) { const v = F.lz[q]!; if (v > z + STEP && v < z + HEAD) { lo = Math.min(lo, v); top = Math.max(top, v); } }
    const t = F.link[k * 4 + d]!; if (top < -1e8) return t >= 0 && F.nz[t]! >= z - DROP ? [z, z, CRACK] : [z - 0.3, z + 3, EDGE];
    const up = (s: number, top: number, gap: number) => { for (let q = F.sp[s]!; q < F.sp[s + 1]!; q++) if (F.lo[q]! <= top + gap && F.hi[q]! > top) top = F.hi[q]!; return top; }; top = up(s, top, 0.3);
    // real height where a body that gets over it finds ground again; else nothing can be landed on, so it counts up to its roof
    const [di, dj] = [d === 0 ? 1 : d === 2 ? -1 : 0, d === 1 ? 1 : d === 3 ? -1 : 0], far = top > z + 1.3 ? 4 : 8; let ok = false, high = top, deck = 1e9;
    for (let h = 1; h <= far && !ok; h++) { const a = i + di * h, b = j + dj * h; if (a < 0 || b < 0 || a >= W || b >= W) break; const n = b * W + a; for (let q = F.nd[n]!; q < F.nd[n + 1]!; q++) if (F.fl[q]! & REACH && F.nz[q]! <= top + 0.15 && F.nz[q]! > z - 3) { ok = true; if (h <= 5 && F.nz[q]! > z + STEP) deck = Math.min(deck, F.nz[q]!); } if (h <= 5) high = up(n, high, 3.5); }
    // a lintel low enough to stop a head stops the whole body, also one whose feet are a step lower: never start higher than 1.2 m
    // nothing to land on behind it: no way over it from a step or a jump either, unless people walk higher up right here (stairs, terraces)
    let free = !ok; for (let b = Math.max(0, j - 8); b <= Math.min(W - 1, j + 8) && free; b += 2) for (let a = Math.max(0, i - 8); a <= Math.min(W - 1, i + 8) && free; a += 2) { const n = b * W + a; for (let q = F.nd[n]!; q < F.nd[n + 1]!; q++) if (F.fl[q]! & REACH && F.nz[q]! > z + 1) free = false; }
    return [Math.min(Math.max(lo, z - 0.3), z + 1.2), ok ? Math.min(top, deck) : Math.max(high, z + (free ? 5 : 2)), SOLID]; // where people walk on top, their own rim tells what stands there
  }
  point(e: number): Rim & { nx: number } {
    const F = this.F, k = e >> 2, d = e & 3, c = F.cell[k]!, i = c % W, j = (c / W) | 0, z = F.nz[k]!; const [lo, top, kind] = this.stand(k, d), a = kind === SOLID ? this.face(k, d) : null, edge = ((d & 1 ? j : i) + (d < 2 ? 1 : 0)) * CELL, u = a ? a.ext : edge, v = a ? a.mid : ((d & 1 ? i : j) + 0.5) * CELL;
    return { x: d & 1 ? v : u, y: d & 1 ? u : v, lo, top, f: z, kind, nx: u };
  }
  /** all rims of the chunk itself (the margin belongs to the neighbours) */
  *rims(): Generator<Rim[]> {
    const F = this.F, own = (k: number) => F.own(F.cell[k]!), E: number[] = []; for (let k = 0; k < F.nn; k++) if (F.fl[k]! & REACH && own(k)) for (let d = 0; d < 4; d++) if (this.edge(k, d)) E.push(k * 4 + d);
    const led = new Set<number>(), seen = new Set<number>(); for (const e of E) { const n = this.next(e); if (n >= 0) led.add(n); }
    const run = (e0: number) => {
      const R: Rim[] = []; let e = e0, last: (Rim & { nx: number }) | null = null, le = -1; for (;;) {
        const p = this.point(e); if (last) this.corner(R, last, le, p, e); R.push(p); if (seen.has(e) || !own(e >> 2)) break; seen.add(e); last = p; le = e; e = this.next(e); if (e < 0) break; } return R;
    };
    for (const e of E) if (!led.has(e) && !seen.has(e)) yield run(e); for (const e of E) if (!seen.has(e)) yield run(e);
  }
  /** the true corner between two faces, which lies between the points */
  private corner(R: Rim[], p: Rim & { nx: number }, pe: number, q: Rim & { nx: number }, qe: number) {
    const a = pe & 3, b = qe & 3; if (a === b || p.kind !== SOLID || q.kind !== SOLID) return; const x = a & 1 ? q.nx : p.nx, y = a & 1 ? p.nx : q.nx; if (((a + 1) & 3) !== b) { let near = 1; const V = this.vx; this.face(qe >> 2, b); for (let i = 0; i < V.length; i += 2) near = Math.min(near, Math.hypot(V[i]! - x, V[i + 1]! - y)); if (near > 0.02) return; }
    R.push({ ...p, x, y });
  }
}
/** heights as far as they matter to a body: a hand's breadth low down, a metre in a tall wall */
const tall = (r: Rim) => { const t = r.top - r.f; return t < 0.9 ? t : t < 2.5 ? 0.9 + (t - 0.9) / 2 : 1.7 + (t - 2.5) / 6.7; }, under = (r: Rim) => Math.max(0, Math.min(1.5, r.lo - r.f)) / 2;
/** fewer points: cut where the height changes, then straight within `tol` */
export function thin(R: Rim[], tol = 0.06): Rim[] {
  const n = R.length, keep = new Uint8Array(n); keep[0] = keep[n - 1] = 1; const runs: [number, number][] = []; let i0 = 0, a0 = 1e9, a1 = -1e9, b0 = 1e9, b1 = -1e9;
  for (let i = 0; i < n - 1; i++) { const t = tall(R[i]!), u = under(R[i]!); if (Math.max(a1, t) - Math.min(a0, t) > 0.15 || Math.max(b1, u) - Math.min(b0, u) > 0.15) { runs.push([i0, i]); i0 = i; a0 = a1 = t; b0 = b1 = u; } else { a0 = Math.min(a0, t); a1 = Math.max(a1, t); b0 = Math.min(b0, u); b1 = Math.max(b1, u); } } runs.push([i0, n - 1]);
  // a dip or a step of less than 0.2 m takes the height of what stands beside it; a post stays a post
  for (let k = 0; k < runs.length && runs.length > 1; k++) { const [a, b] = runs[k]!; if (Math.hypot(R[a]!.x - R[b]!.x, R[a]!.y - R[b]!.y) >= 0.2 || b - a > 3) continue; const p = runs[k - 1], q = runs[k + 1], t = tall(R[a]!), hp = p ? tall(R[p[1] - 1]!) : -1, hq = q ? tall(R[q[0]]!) : -1; if (t >= Math.max(hp, hq) && Math.min(hp, hq) >= 0) continue; const up = hp >= t && (hq < t || hp <= hq); const s = R[up ? p![1] - 1 : hq >= t ? q![0] : p ? p[1] - 1 : q![0]]!; for (let i = a; i < b; i++) R[i] = { ...R[i]!, top: Math.max(R[i]!.top, s.top), lo: Math.min(R[i]!.lo, s.lo) }; if (up && p) { p[1] = b; runs.splice(k--, 1); } else if (q) { q[0] = a; runs.splice(k--, 1); } }
  for (const [a] of runs) keep[a] = 1; const st: [number, number][] = runs.slice(); if (runs.length === 1 && n > 3 && Math.hypot(R[0]!.x - R[n - 1]!.x, R[0]!.y - R[n - 1]!.y) < 0.01) { let m = 1, d = 0; for (let i = 1; i < n; i++) { const e = Math.hypot(R[i]!.x - R[0]!.x, R[i]!.y - R[0]!.y); if (e > d) { d = e; m = i; } } keep[m] = 1; st.length = 0; st.push([0, m], [m, n - 1]); }
  while (st.length) {
    const [a, b] = st.pop()!; if (b - a < 2) continue; const p = R[a]!, q = R[b]!, dx = q.x - p.x, dy = q.y - p.y, l = dx * dx + dy * dy; let m = -1, d = tol; for (let i = a + 1; i < b; i++) { const r = R[i]!, u = l ? Math.max(0, Math.min(1, ((r.x - p.x) * dx + (r.y - p.y) * dy) / l)) : 0, e = Math.hypot(r.x - p.x - u * dx, r.y - p.y - u * dy); if (e > d) { d = e; m = i; } }
    if (m >= 0) { keep[m] = 1; st.push([a, m], [m, b]); }
  }
  const O: Rim[] = []; let from = 0; for (let i = 0; i < n; i++) { if (!keep[i]) continue; const r = { ...R[i]! }; if (O.length) { const o = O[O.length - 1]!; let lo = 1e9, top = -1e9; for (let k = from; k < i; k++) { lo = Math.min(lo, R[k]!.lo); top = Math.max(top, R[k]!.top); } o.lo = lo; o.top = top; } O.push(r); from = i; } return O;
}
/** a groove narrower than a body (between pilasters, bicycles, panes) is bridged: from point to point where the way in between runs on the solid side */
export function fill(R: Rim[], gap = 0.48): Rim[] {
  // a small pocket of ground shut in on all sides: a body never stands in it but walks over it, so each of its walls has to stay
  const n = R.length; let area = 0; for (let k = 0; k + 1 < n; k++) area += (R[k]!.x - R[0]!.x) * (R[k + 1]!.y - R[0]!.y) - (R[k + 1]!.x - R[0]!.x) * (R[k]!.y - R[0]!.y); area /= 2; const low = n > 3 && Math.hypot(R[0]!.x - R[n - 1]!.x, R[0]!.y - R[n - 1]!.y) < 0.15 && area > -0.03 && area < 10 ? 9 : 0.95;
  const O: Rim[] = []; let i = 0; while (i < n) {
    const p = R[i]!; O.push({ ...p }); let to = i + 1; if (p.kind !== EDGE) for (let j = Math.min(n - (i ? 1 : 2), i + 40); j > i + 2; j--) {
      const q = R[j]!, dx = q.x - p.x, dy = q.y - p.y, l = Math.hypot(dx, dy); if (l > gap || l < 0.02 || q.kind === EDGE || Math.abs(q.f - p.f) > STEP) continue; let deep = 0, ok = true, t0 = Math.min(p.top, q.top), t1 = Math.max(p.top, q.top); for (let k = i + 1; k < j && ok; k++) { const r = R[k]!, s = (dx * (r.y - p.y) - dy * (r.x - p.x)) / l; if (s > 0.02 || r.kind === EDGE || r.top < Math.min(p.top, q.top) - 0.2) ok = false; deep = Math.min(deep, s); t0 = Math.min(t0, r.top); t1 = Math.max(t1, r.top); }
      // a slot between a low step and a wall: who stands on the step walks over the slot, so the wall behind it has to stay
      if (t0 < p.f + low && t1 > t0 + 0.2) ok = false;
      if (ok && deep < -0.03) { to = j; O[O.length - 1]!.lo = Math.min(p.lo, q.lo); O[O.length - 1]!.top = Math.max(p.top, q.top); break; }
    } i = to;
  } return O;
}
/** a crack is as high as what stands beside it */
function heal(R: Rim[]) { for (let i = 0; i < R.length; i++) if (R[i]!.kind === CRACK) { let t = R[i]!.f + 2; for (let k = Math.max(0, i - 8); k < Math.min(R.length, i + 9); k++) if (R[k]!.kind === SOLID) t = Math.max(t, R[k]!.top); R[i]!.top = t; } return R; }

/** Int32 magic 0x314c4157, chains, points, 0; Int32 cx, cy; Uint16 points of each chain (padded to 4 bytes); Int16 dx, dy, lo, top.  Centimetres. */
export function write(L: { X: number; Y: number; R: Rim[] }[]) {
  const cm = (v: number) => Math.round(v * 100), clip = (v: number) => Math.max(-32000, Math.min(32000, cm(v))), Q: { x: number[]; y: number[]; lo: number[]; top: number[] }[] = [];
  for (const { X, Y, R } of L) { let q = { x: [] as number[], y: [] as number[], lo: [] as number[], top: [] as number[] }; const add = (r: Rim, x: number, y: number) => { q.x.push(x); q.y.push(y); q.lo.push(clip(r.lo)); q.top.push(clip(Math.min(r.top, 60))); };
    for (const r of R) { const x = cm(X + r.x), y = cm(Y + r.y), n = q.x.length; if (n && q.x[n - 1] === x && q.y[n - 1] === y) { q.lo[n - 1] = Math.min(q.lo[n - 1]!, clip(r.lo)); q.top[n - 1] = Math.max(q.top[n - 1]!, clip(r.top)); continue; } add(r, x, y); if (q.x.length === 60000) { Q.push(q); q = { x: [], y: [], lo: [], top: [] }; add(r, x, y); } } if (q.x.length > 1) Q.push(q); }
  const nc = Q.length, np = Q.reduce((a, q) => a + q.x.length, 0), h = 16 + nc * 8 + Math.ceil(nc / 2) * 4, b = new ArrayBuffer(h + np * 8), H = new Int32Array(b, 0, 4), cx = new Int32Array(b, 16, nc), cy = new Int32Array(b, 16 + nc * 4, nc), cn = new Uint16Array(b, 16 + nc * 8, nc), dx = new Int16Array(b, h, np), dy = new Int16Array(b, h + np * 2, np), lo = new Int16Array(b, h + np * 4, np), top = new Int16Array(b, h + np * 6, np); H.set([0x314c4157, nc, np, 0]); let k = 0;
  Q.forEach((q, i) => { cx[i] = q.x[0]!; cy[i] = q.y[0]!; cn[i] = q.x.length; q.x.forEach((x, n) => { if (n) { dx[k] = x - q.x[n - 1]!; dy[k] = q.y[n]! - q.y[n - 1]!; } lo[k] = q.lo[n]!; top[k++] = q.top[n]!; }); }); return new Uint8Array(b);
}
/** the 24 doors and the views that start at eye height */
export async function starts(): Promise<Spot[]> {
  const S: Spot[] = (await Bun.file(`${import.meta.dir}/../data/rooms_doors.json`).json()).map((d: any) => ({ n: d.id, x: d.door[0], y: d.door[1] })); for (const m of (await Bun.file(`${import.meta.dir}/main.ts`).text()).matchAll(/^\s+(\S+): \[V\((-?[\d.]+), (-?[\d.]+), (-?[\d.]+)\)/gm)) if (+m[4]! < 4) S.push({ n: m[1]!, x: +m[2]!, y: +m[3]!, z: +m[4]! - 1.65 }); return S;
}
if (import.meta.main) {
  const put = async (f: string, b: Uint8Array | string) => { await Bun.write(`${C}${f}.tmp`, b); renameSync(`${C}${f}.tmp`, C + f); }; // someone may be reading it
  const t0 = performance.now(), say = (...a: unknown[]) => console.log(`${((performance.now() - t0) / 1000).toFixed(0)} s`, ...a), place = await Bun.file(C + "place.json").json(), routes = (await Bun.file(C + "routes.json").json()) as Routes;
  const { S, trunks } = await world(place), F = new Field(), O = new Outline(F), L = chunks(S), out: { X: number; Y: number; R: Rim[] }[] = []; say(S.length, "things,", L.length, "chunks"); const spots = await starts(), { ok, lost } = flood(F, S, L, routes, say, spots); for (const q of spots) if (q.level === undefined) say("no ground at", q.n, q.x, q.y); await put("trunks.json", JSON.stringify({ ...trunks, _spots: spots.filter((q) => q.level !== undefined).map((q) => [q.x, q.y, q.level]) })); let raw = 0; const kinds = [0, 0, 0], kept = [0, 0, 0];
  for (const [ix, iy] of L) { if (!F.build(S, ix, iy)) continue; F.pieces(); F.reach(ok.get(`${ix}|${iy}`)!); for (const R of O.rims()) { raw += R.length; for (const r of R) kinds[r.kind]!++; const Q = thin(fill(heal(R))); for (const r of Q) kept[r.kind]!++; if (Q.length > 1) out.push({ X: F.X, Y: F.Y, R: Q }); } }
  const b = write(out); await put("walls.bin", b); say("rim points", raw, "solid/edge/crack", kinds.join(" "), "kept", kept.join(" "), "chains", out.length, "points", out.reduce((a, o) => a + o.R.length, 0), "bytes", b.length, "gz", Bun.gzipSync(b).length, "rss", Math.round(process.memoryUsage().rss / 1e6), "MB; lost", lost.length);
}
