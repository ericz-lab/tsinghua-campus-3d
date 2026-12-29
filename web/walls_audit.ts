/** Measures the collision data against the real geometry, over the whole campus: the old test (outlines `solids` + round props, no walls from the model) and web/public/c/walls.bin.
 *  `bun web/walls_audit.ts <old place.json> <out.md>`.  The real geometry is taken unsimplified, from the same height field walls_make.ts builds; the walls are read back from the file and tried by a walk that knows nothing of the field's flood. */
import { CELL, COVER, CORE, DROP, FREE, Field, HEAD, M, Outline, REACH, SIZE, SOLID, STEP, STEPS, W, WETF, chunks, flood, starts, world, type Routes } from "./walls_make.ts";
const C = `${import.meta.dir}/public/c/`, J = (f: string) => Bun.file(f).json(), place = await J(C + "place.json"), was = await J(process.argv.slice(2).filter((a) => !a.startsWith("--"))[0] ?? C + "place.json"), routes = (await J(C + "routes.json")) as Routes, campus = await J(`${import.meta.dir}/../data/campus.json`);
type Seg = { x: number; y: number; X: number; Y: number; lo: number; top: number };
export async function read(f = C + "walls.bin") {
  const b = await Bun.file(f).arrayBuffer(), [, nc, np] = new Int32Array(b, 0, 4) as unknown as [number, number, number], cx = new Int32Array(b, 16, nc), cy = new Int32Array(b, 16 + nc * 4, nc), cn = new Uint16Array(b, 16 + nc * 8, nc), h = 16 + nc * 8 + Math.ceil(nc / 2) * 4, a = (k: number) => new Int16Array(b, h + np * 2 * k, np), dx = a(0), dy = a(1), lo = a(2), top = a(3), S: Seg[] = []; let k = 0;
  for (let i = 0; i < nc; i++) { let x = cx[i]!, y = cy[i]!; for (let n = 0; n < cn[i]!; n++, k++) if (n) { const X = x + dx[k]!, Y = y + dy[k]!; S.push({ x: x / 100, y: y / 100, X: X / 100, Y: Y / 100, lo: lo[k - 1]! / 100, top: top[k - 1]! / 100 }); x = X; y = Y; } } return S;
}
const inside = (p: number[][], x: number, y: number) => { let c = false; for (let i = 0, j = p.length - 1; i < p.length; j = i++) { const a = p[i]!, b = p[j]!; if (a[1]! > y !== b[1]! > y && x < ((b[0]! - a[0]!) * (y - a[1]!)) / (b[1]! - a[1]!) + a[0]!) c = !c; } return c; };
const cells = <T>(size: number) => { const m = new Map<number, T[]>(); const id = (i: number, j: number) => (i + 5000) * 10000 + j + 5000; return { put(x0: number, y0: number, x1: number, y1: number, t: T) { for (let i = Math.floor(x0 / size); i <= Math.floor(x1 / size); i++) for (let j = Math.floor(y0 / size); j <= Math.floor(y1 / size); j++) { const k = id(i, j); (m.get(k) ?? m.set(k, []).get(k)!).push(t); } }, at: (x: number, y: number): T[] => m.get(id(Math.floor(x / size), Math.floor(y / size))) ?? [] }; };
const span = (p: number[][]) => [Math.min(...p.map((q) => q[0]!)), Math.min(...p.map((q) => q[1]!)), Math.max(...p.map((q) => q[0]!)), Math.max(...p.map((q) => q[1]!))] as const;
// ---------- the old test, as in the play.ts of before (without trees, which are no part of the tiles) ----------
const poly = cells<number[][]>(20), disc = cells<[number, number, number, number]>(4); for (const p of was.solids as number[][][]) poly.put(...span(p), p);
for (const [n, L] of Object.entries(was.props as Record<string, number[][]>)) {
  if (/^(person_walk|rider|jog|push_bike|bridge|rail|seat_gift_rail|mon_plate|lamp_ground|flowerbed|pavilion|pergola)/.test(n)) continue; const big = /^(car_|ev_|campus_bus|truck)/.test(n), r = /^(lamp|bannerpole|sign|camera|flagpole|chain)/.test(n) ? 0.12 : /^(bin|bollard|person|sit|bike)/.test(n) ? 0.28 : /^mon_/.test(n) ? 0.9 : 0.45, put = (x: number, y: number, r: number, t: number) => disc.put(x - r, y - r, x + r, y + r, [x, y, r, t]);
  for (const t of L) { if (Math.abs(t[2] ?? 0) > 1) continue; if (big) { const a = (t[3]! * Math.PI) / 180; for (const q of [-1.4, 0, 1.4]) put(t[0]! + Math.sin(a) * q, t[1]! - Math.cos(a) * q, 0.85, 1.4); } else put(t[0]!, t[1]!, r, /^bollard|^seat|^sit/.test(n) ? 0.8 : 9); }
}
const old = (x: number, y: number) => poly.at(x, y).some((p) => inside(p, x, y)) || disc.at(x, y).some((c) => (x - c[0]) ** 2 + (y - c[1]) ** 2 < c[2] ** 2);
/** distance to the nearest line of the old test, within 3 m */
const oldEdge = (x: number, y: number) => { let d = 3; const L = new Set<number[][]>(); for (const a of [-3, 0, 3]) for (const b of [-3, 0, 3]) for (const p of poly.at(x + a, y + b)) L.add(p); for (const p of L) for (let i = 0, j = p.length - 1; i < p.length; j = i++) d = Math.min(d, seg(x, y, p[j]![0]!, p[j]![1]!, p[i]![0]!, p[i]![1]!)); for (const a of [-2, 0, 2]) for (const b of [-2, 0, 2]) for (const c of disc.at(x + a, y + b)) d = Math.min(d, Math.abs(Math.hypot(x - c[0], y - c[1]) - c[2])); return d; };
function seg(x: number, y: number, a: number, b: number, c: number, d: number) { const dx = c - a, dy = d - b, u = Math.max(0, Math.min(1, ((x - a) * dx + (y - b) * dy) / (dx * dx + dy * dy || 1))); return Math.hypot(x - a - u * dx, y - b - u * dy); }
// ---------- names ----------
type House = { p: number[][]; name: string }; const house = cells<House>(20); for (const b of campus.buildings) for (const p of b.outer as number[][][]) { const [a, c, d, e] = span(p); house.put(a - 3, c - 3, d + 3, e + 3, { p, name: b.name ?? b.en ?? `#${b.id}` }); }
const named = (x: number, y: number) => { let n = "", d = 3; for (const h of house.at(x, y)) { if (inside(h.p, x, y)) return h.name; for (let i = 0, j = h.p.length - 1; i < h.p.length; j = i++) { const e = seg(x, y, h.p[j]![0]!, h.p[j]![1]!, h.p[i]![0]!, h.p[i]![1]!); if (e < d) { d = e; n = h.name; } } } return n; };
class Tally { m = new Map<string, { n: number; x: number; y: number; z: number }>(); n = 0; add(k: string, x: number, y: number, z: number, v: number) { this.n += v; const q = this.m.get(k) ?? { n: 0, x, y, z }; q.n += v; this.m.set(k, q); } list(n: number, u: string) { return [...this.m].sort((a, b) => b[1].n - a[1].n).slice(0, n).map(([k, q]) => `| ${k.replace(/@.*/, "")} | ${q.n.toFixed(1)} ${u} | ${q.x.toFixed(1)}, ${q.y.toFixed(1)} | ${q.z.toFixed(2)} |`).join("\n"); } }

/** `--lines`: only the check of the lines against the field they were made from */
const spots = await starts(), LINES = process.argv.includes("--lines"), { S } = await world(place, LINES), F = new Field(), O = new Outline(F), L = chunks(S), { ok } = flood(F, S, L, routes, console.log, spots), walls = await read(process.env.WALLS), near = cells<Seg>(4); for (const s of walls) near.put(Math.min(s.x, s.X), Math.min(s.y, s.Y), Math.max(s.x, s.X), Math.max(s.y, s.Y), s);
const seeds = new Map<string, [number, number, number][]>(); for (const R of Object.values(routes)) for (const r of R) for (let i = 0; i < r.p.length; i += 3) { const k = `${Math.floor(r.p[i]! / 200)}|${Math.floor(r.p[i + 1]! / 200)}`; (seeds.get(k) ?? seeds.set(k, []).get(k)!).push([r.p[i]!, r.p[i + 1]!, r.p[i + 2]!]); }
const T = { oldHole: new Tally(), oldAir: new Tally(), newHole: new Tally(), newAir: new Tally(), oldRim: new Tally(), newRim: new Tally(), ghost: new Tally(), gap: new Tally(), fall: new Tally() }, devO: number[] = [], devN: number[] = []; let rim = 0, freeArea = 0, lines = 0, closed = 0;
/** half width of the walking body: 0.2 m, narrower than the page's 0.3 m, so what holds it holds a player */
const BODY = 0.2, head0 = new Int32Array(W * W), from = new Int32Array(W * W);
/** open ground 1.2 m across: not a hole between the pipes of a bicycle, which lies inside the simple outline of walls.bin */
const wide = (c: number, z: number) => { for (let b = -6; b <= 6; b += 2) for (let a = -6; a <= 6; a += 2) { const n = c + b * W + a; if (n < 0 || n >= W * W) return false; let ok = false; for (let k = F.nd[n]!; k < F.nd[n + 1]!; k++) if (F.fl[k]! & REACH && Math.abs(F.nz[k]! - z) < 0.6) ok = true; if (!ok) return false; } return true; };
/** a real thing or edge within 0.35 m: there a body has no room anyway */
const near5 = (c: number, z: number) => { const i = c % W, j = (c / W) | 0; for (let b = -3; b <= 3; b++) for (let a = -3; a <= 3; a++) { if (i + a < 0 || j + b < 0 || i + a >= W || j + b >= W) continue; const n = c + b * W + a; let ok = false; for (let k = F.nd[n]!; k < F.nd[n + 1]!; k++) if (F.fl[k]! & REACH && Math.abs(F.nz[k]! - z) < 0.3) ok = true; if (!ok) return true; } return false; };
const seen = new Uint8Array(W * W), at = new Float32Array(W * W);
const ONLY = process.env.ONLY?.split(",");
for (const [ix, iy] of L) {
  if (ONLY && !ONLY.includes(`${ix}|${iy}`)) continue;
  if (!F.build(S, ix, iy)) continue; F.pieces(); F.reach(ok.get(`${ix}|${iy}`)!); const P = (c: number): [number, number] => [F.X + ((c % W) + 0.5) * CELL, F.Y + (((c / W) | 0) + 0.5) * CELL];
  const who = (c: number, f: number) => { for (const L of [F.spans, F.flats]) for (let e = L.head[c]!; e >= 0; e = L.next[e]!) { const s = F.soups[F.of[L.t[e]!]!]!, hi = L === F.flats ? L.a[e]! : L.b[e]!; if (s.prop && hi > f + STEP && L.a[e]! < f + HEAD) return s.name; } return ""; }, key = (c: number, f: number) => { const [x, y] = P(c), w = who(c, f), n = w || named(x, y); return w ? `${w}@${Math.round(x / 6)}|${Math.round(y / 6)}` : n || `ground@${Math.round(x / 15)}|${Math.round(y / 15)}`; };
  // 4. every 0.2 m of every line: does something bar the way there?  A straight walk of 0.3 m across it that the line stops and the field allows is a wall of air
  for (const s of walls) { const l = Math.hypot(s.X - s.x, s.Y - s.y), n = Math.max(1, Math.round(l / 0.2)), nx = -(s.Y - s.y) / (l || 1), ny = (s.X - s.x) / (l || 1); if (Math.max(s.x, s.X) < F.X || Math.min(s.x, s.X) > F.X + W * CELL || Math.max(s.y, s.Y) < F.Y || Math.min(s.y, s.Y) > F.Y + W * CELL) continue;
    for (let i = 0; i < n; i++) { const u = (i + 0.5) / n, x = s.x + (s.X - s.x) * u, y = s.y + (s.Y - s.y) * u; if (!F.own(Math.max(0, F.at(x, y)))) continue; lines += l / n; let bad = false, z = 0;
      for (const side of [1, -1]) { const a = F.at(x + nx * side * 0.16, y + ny * side * 0.16), b = F.at(x - nx * side * 0.16, y - ny * side * 0.16), di = (b % W) - (a % W), dj = ((b / W) | 0) - ((a / W) | 0); for (let k = F.nd[a]!; k < F.nd[a + 1]! && !bad; k++) { if (!(F.fl[k]! & REACH)) continue; const f = F.nz[k]!; if (s.top <= f + STEP + 0.02 || s.lo >= f + 1.6) continue;
        // step by step along both ways round
        for (const first of [0, 1]) { let q = k, I = di, J = dj, ok = true, turn = first; while ((I || J) && ok) { const d = (turn ? J : I) ? (turn ? (J > 0 ? 1 : 3) : I > 0 ? 0 : 2) : turn ? (I > 0 ? 0 : 2) : J > 0 ? 1 : 3; const t = F.link[q * 4 + d]!; if (t < 0 || !(F.fl[t]! & REACH) || F.nz[t]! - F.nz[q]! > STEP || F.nz[t]! < f - 0.5) { ok = false; break; } q = t; if (d === 0) I--; else if (d === 2) I++; else if (d === 1) J--; else J++; turn = 1 - turn; } if (ok) { bad = true; z = f; } } } }
      if (bad && process.env.GHOSTS) console.log("ghost", x.toFixed(2), y.toFixed(2), "z", z.toFixed(2), "line", s.x, s.y, s.X, s.Y, s.lo, s.top);
      if (bad) T.ghost.add(named(x, y) || `ground@${Math.round(x / 15)}|${Math.round(y / 15)}`, x, y, z, l / n); } }
  if (LINES) continue;
  // 1. a body of BODY m that starts on the routes and at the chunk's border and is stopped by the segments of walls.bin alone; its height comes from the levels of the field
  const X0 = F.X + CELL / 2, Y0 = F.Y + CELL / 2, done = new Set<Seg>(), list: Seg[] = [], who1: number[] = [], next: number[] = []; head0.fill(-1);
  for (let u = Math.floor(F.X / 4); u <= (F.X + W * CELL) / 4; u++) for (let v = Math.floor(F.Y / 4); v <= (F.Y + W * CELL) / 4; v++) for (const s of near.at(u * 4 + 1, v * 4 + 1)) { if (done.has(s)) continue; done.add(s); const id = list.push(s) - 1, g = (q: number, o: number) => (q - o) / CELL, R = BODY / CELL, lx = s.X - s.x, ly = s.Y - s.y, ll = lx * lx + ly * ly || 1;
    for (let j = Math.max(0, Math.ceil(g(Math.min(s.y, s.Y), Y0) - R)); j <= Math.min(W - 1, Math.floor(g(Math.max(s.y, s.Y), Y0) + R)); j++) {
      // only the stretch of the line near this row
      const y = Y0 + j * CELL; let a = s.x, b = s.X; if (Math.abs(ly) > 1e-6) { const p = Math.max(0, Math.min(1, (y - BODY - s.y) / ly)), q = Math.max(0, Math.min(1, (y + BODY - s.y) / ly)); a = s.x + lx * p; b = s.x + lx * q; }
      for (let i = Math.max(0, Math.ceil(g(Math.min(a, b), X0) - R)); i <= Math.min(W - 1, Math.floor(g(Math.max(a, b), X0) + R)); i++) { const x = X0 + i * CELL, t = Math.max(0, Math.min(1, ((x - s.x) * lx + (y - s.y) * ly) / ll)); if ((x - s.x - t * lx) ** 2 + (y - s.y - t * ly) ** 2 < BODY * BODY) { const c = j * W + i; who1.push(id); next.push(head0[c]!); head0[c] = who1.length - 1; } } } }
  const barred = (c: number, f: number) => { for (let e = head0[c]!; e >= 0; e = next[e]!) { const s = list[who1[e]!]!; if (s.top > f + STEP && s.lo < f + 1.6) return true; } return false; };
  seen.fill(0); const st: number[] = [], start = (c: number, z: number) => { if (c >= 0 && !seen[c]) for (let k = F.nd[c]!; k < F.nd[c + 1]!; k++) if ((F.fl[k]! & (REACH | CORE)) === (REACH | CORE) && Math.abs(F.nz[k]! - z) < 0.6 && !barred(c, F.nz[k]!)) { seen[c] = 1; from[c] = -1; at[c] = F.nz[k]!; st.push(c); return; } };
  for (const [x, y, z] of seeds.get(`${ix}|${iy}`) ?? []) start(F.at(x, y), z); for (const q of spots) if (q.level !== undefined) { const c = F.at(q.x, q.y); start(c, q.level); } for (let p = 0; p < W; p += 3) for (const c of [4 * W + p, p * W + 4, (W - 6) * W + p, p * W + W - 6]) for (let k = F.nd[c]!; k < F.nd[c + 1]!; k++) if ((F.fl[k]! & (REACH | CORE)) === (REACH | CORE)) start(c, F.nz[k]!);
  const walk = () => { while (st.length) { const c = st.pop()!, i = c % W, j = (c / W) | 0, f = at[c]!; for (let d = 0; d < 4; d++) { if (d === 0 ? i === W - 1 : d === 1 ? j === W - 1 : d === 2 ? !i : !j) continue; const n = c + STEPS[d]!; if (seen[n] || F.lv[n] === F.lv[n + 1]) continue; let z = -99; for (let q = F.lv[n]!; q < F.lv[n + 1]!; q++) if (F.lz[q]! <= f + STEP) z = F.lz[q]!; if (z < -90) z = f; if (barred(n, z) || (z < f - STEP && barred(n, f))) continue; if (z < f - 1.4) { const [x, y] = P(n); T.fall.add(named(x, y) || `ground@${Math.round(x / 5)}|${Math.round(y / 5)}`, x, y, f, CELL); } seen[n] = 1; from[n] = c; at[n] = z; st.push(n); } } }; walk();
  const shut = (c: number) => { for (let k = F.nd[c]!; k < F.nd[c + 1]!; k++) if (F.fl[k]! & REACH && Math.abs(F.nz[k]! - at[c]!) < 0.5) return false; return true; };
  const foot = seen.slice(); for (let j = M; j < M + SIZE; j += 3) for (let i = M; i < M + SIZE; i += 3) { const c = j * W + i; if (!seen[c]) for (let k = F.nd[c]!; k < F.nd[c + 1]!; k++) if ((F.fl[k]! & (REACH | CORE)) === (REACH | CORE) && !seen[c] && wide(c, F.nz[k]!)) { start(c, F.nz[k]!); walk(); } }
  const door = new Map<number, number>();
  // a floor on two levels (terrace over ground) is walked on one level only: such cells count as reached
  for (let j = M; j < M + SIZE; j++) for (let i = M; i < M + SIZE; i++) { const c = j * W + i; if (seen[c]) { if (shut(c) && shut(c - 1) && shut(c + 1) && shut(c - W) && shut(c + W)) { const [x, y] = P(c); T.newHole.add(key(c, at[c]!), x, y, at[c]!, CELL * CELL); let q = c, w: number[] = []; while (q >= 0 && !door.has(q) && shut(q)) { w.push(q); q = from[q]!; } const g = door.get(q) ?? q; if (process.env.TRACE && !door.has(q) && w.length > 4) console.log("way in", P(g < 0 ? c : g).map((v) => v.toFixed(2)).join(" "), w.reverse().slice(0, 400).filter((_, i) => i < 8 || i % 10 === 0).map((e) => `${P(e).map((v) => v.toFixed(1))}:${at[e]!.toFixed(2)}`).join(" ")); for (const e of w) door.set(e, g); if (g >= 0) { const [X, Y] = P(g); T.gap.add(`${ix}|${iy}|${g}`, X, Y, at[g]!, CELL * CELL); } } } if (!foot[c]) { let z = -99; for (let k = F.nd[c]!; k < F.nd[c + 1]!; k++) if ((F.fl[k]! & (REACH | CORE)) === (REACH | CORE)) z = F.nz[k]!; if (z > -90 && !(barred(c, z) && near5(c, z))) { const [x, y] = P(c); T.newAir.add(key(c, z), x, y, z, CELL * CELL); } } }
  // 2. every 0.1 m of real rim: is a body whose middle is 0.1 m inside stopped, and how far is the line from the face
  for (const R of O.rims()) for (let i = 0; i + 1 < R.length; i++) {
    const p = R[i]!, q = R[i + 1]!; if (p.kind !== SOLID || q.kind !== SOLID) continue; const dx = q.x - p.x, dy = q.y - p.y, l = Math.hypot(dx, dy); if (l < 1e-6) continue; rim += l; const x = F.X + (p.x + q.x) / 2, y = F.Y + (p.y + q.y) / 2, nx = dy / l, ny = -dx / l, X = x + nx * 0.1, Y = y + ny * 0.1, c = F.at(X, Y);
    if (!old(X, Y)) T.oldRim.add(key(c, p.f), x, y, p.f, l); if (c >= 0 && seen[c] && Math.abs(at[c]! - p.f) < 0.6) T.newRim.add(key(c, p.f), x, y, p.f, l); if (i % 7 === 0) { devO.push(oldEdge(x, y)); let d = 3; for (const o of [0, 1, 2, 3]) for (const s of near.at(x + (o & 1 ? 0.5 : -0.5), y + (o & 2 ? 0.5 : -0.5))) if (s.top > p.f + STEP && s.lo < p.f + 1.6) d = Math.min(d, seg(x, y, s.x, s.y, s.X, s.Y)); devN.push(d); }
  }
  // 3. old test, cell by cell: solid or closed and not blocked; reachable and blocked
  for (let j = M; j < M + SIZE; j++) for (let i = M; i < M + SIZE; i++) {
    const c = j * W + i, [x, y] = P(c); let r = -1; for (let k = F.nd[c]!; k < F.nd[c + 1]!; k++) if (F.fl[k]! & REACH) { r = k; break; } if (r >= 0) freeArea += CELL * CELL; if ((i | j) & 1) continue; const b = old(x, y); if (r >= 0 ? !b : b) continue; if (F.lv[c] === F.lv[c + 1] && F.sp[c] === F.sp[c + 1]) continue; if (r < 0) { let court = false; for (let k = F.nd[c]!; k < F.nd[c + 1]!; k++) if (F.fl[k]! & FREE && !(F.fl[k]! & COVER) && Math.abs(F.nz[k]!) < 1) court = true; if (court) { closed += 4 * CELL * CELL; continue; } } const wet = r < 0 && F.nd[c + 1]! > F.nd[c]! && F.fl[F.nd[c + 1]! - 1]! & WETF; if (wet) continue; const f = r >= 0 ? F.nz[r]! : 0; (r >= 0 ? T.oldAir : T.oldHole).add(key(c, f), x, y, f, 4 * CELL * CELL);
  }
}
const ghosts = `Lines ${(lines / 1000).toFixed(1)} km, of which bar the way where nothing stands: ${T.ghost.n.toFixed(1)} m in ${T.ghost.m.size} places\n\n| where | length | at x, y | level |\n|---|---|---|---|\n${T.ghost.list(20, "m")}`; if (LINES) { console.log(ghosts); process.exit(); }
const pc = (L: number[], f: number) => (L.sort((a, b) => a - b), L[Math.min(L.length - 1, Math.floor(L.length * f))] ?? 0).toFixed(3), part = (n: number) => `${n.toFixed(0)} m (${((100 * n) / rim).toFixed(2)} %)`, head = (u: string) => `| what | ${u} | at x, y | level |\n|---|---|---|---|\n`;
const md = `# Collision audit, ${new Date().toISOString().slice(0, 16)}

Real geometry = 252 fine tiles + standing props at 0.1 m, feet + 0.24 to + 1.62 m. Trees are not in these numbers. The body that tries walls.bin is 0.4 m wide. Ground outside the model and ${closed.toFixed(0)} m2 of open ground that is closed off all round (fenced yards, courts) are left out of the old test's holes. Reachable ground ${(freeArea / 1e6).toFixed(3)} km2, rim of real things seen from it ${(rim / 1000).toFixed(1)} km.

| | old test (outlines + circles) | walls.bin |
|---|---|---|
| rim of real things where a body's middle gets 0.1 m into it | ${part(T.oldRim.n)}, ${T.oldRim.m.size} places | ${part(T.newRim.n)}, ${T.newRim.m.size} places |
| ground that is solid or closed but not blocked | ${T.oldHole.n.toFixed(0)} m2, ${T.oldHole.m.size} places | ${T.newHole.n.toFixed(1)} m2, ${T.newHole.m.size} places |
| free ground that is blocked (walls.bin: not reached on foot, only with a jump or not at all) | ${T.oldAir.n.toFixed(0)} m2, ${T.oldAir.m.size} places | ${T.newAir.n.toFixed(1)} m2, ${T.newAir.m.size} places |
| distance of the line from the real face: median / 95 % / max (cut at 3 m) | ${pc(devO, 0.5)} / ${pc(devO, 0.95)} / ${pc(devO, 1)} m | ${pc(devN, 0.5)} / ${pc(devN, 0.95)} / ${pc(devN, 1)} m |

## Old: something stands, nothing blocks (biggest 40, area)
${head("area")}${T.oldHole.list(40, "m2")}

## Old: rim one can walk through (biggest 40)
${head("length")}${T.oldRim.list(40, "m")}

## Old: nothing stands, one is blocked (biggest 40)
${head("area")}${T.oldAir.list(40, "m2")}

## New: something stands or is closed, one gets in (biggest 40)
${head("area")}${T.newHole.list(40, "m2")}

## New: where one gets in (biggest 40, area behind it)
${head("area")}${T.gap.list(40, "m2")}

## New: falls of more than 1.4 m
${head("length")}${T.fall.list(40, "m")}

## New: rim one can walk through (biggest 40)
${head("length")}${T.newRim.list(40, "m")}

## New: walls of air
${ghosts}

## New: free ground one does not get to (biggest 40)
${head("area")}${T.newAir.list(40, "m2")}
`;
await Bun.write(process.argv[3] ?? "audit.md", md); console.log(md.slice(0, 1700));
