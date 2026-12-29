/** web/public/c/visits.json: where people stop on their walk (to chat, take photos, look round) and the way there from the walking routes and back.
 *  `bun web/visits_make.ts` writes the file and then checks it, `--check` only checks, `--draw <dir>` also draws the busy places from above (SVG).
 *  The places are the standing figures of place.json (person_stand_*, set out by blender/lay_props.py).  From each place a search spreads over a 0.2 m grid, kept clear of walls.bin,
 *  water and the other places, until it has met the routes; the best pair of points on one route is taken and the two ways to them are pulled straight and bent round.
 *  The statues themselves may still be in walls.bin: their outlines are taken out here first.  Everything is x east, y north, z up. */
import { world, type Soup } from "./walls_make.ts";
import { make, type Tree } from "./walls.ts";
type RouteIn = { p: number[]; n: number; v: number };
type Place = { props: Record<string, number[][]>; trees: Tree[]; lawn: { o: number[][]; h: number[][][] }[]; plant: { o: number[][]; h: number[][][] }[] };
type Role = "photo" | "pose" | "chat" | "look" | "phone" | "guide" | "guard" | "work";
export type Spot = { x: number; y: number; z: number; dx: number; dy: number; role: Role; g: number; k?: string[]; r: number; s0: number; s1: number; p: number[]; at: number };
/** a person to be placed: which statue he was, why he has no way */
type Who = Spot & { id: string; clear: number; /** how close he passes the others: less in a crowd */ by: number; why?: string; was: [number, number] };
type P3 = [number, number, number];
const C = `${import.meta.dir}/public/c/`, J = (f: string) => Bun.file(f).json(), args = process.argv.slice(2);
/** grid; room kept on the way, least room at a tight place, room the check wants; distance to the other places; how far one walks along the route before leaving it */
const G = 0.2, ROOM = 0.42, TIGHT = 0.31, BODY = 0.28, APART = 0.64, LEAD = 1.5, STEP = 0.24, KNEE = 0.25, HEAD = 1.6, FAR = 80, r2 = (v: number) => Math.round(v * 100) / 100 || 0;
const place = (await J(C + "place.json")) as Place, plan = (await J(C + "routes.json")) as Record<string, RouteIn[]>, deg = (ax: number, ay: number, bx: number, by: number) => (Math.abs(Math.atan2(ax * by - ay * bx, ax * bx + ay * by)) * 180) / Math.PI;

// ---------- the routes, with arc lengths as movers.ts has them ----------
export function route(q: RouteIn) {
  let P = q.p; if (Math.hypot(P[0]! - P[P.length - 3]!, P[1]! - P[P.length - 2]!) < 0.05) P = P.slice(0, -3); const n = P.length / 3, c = new Float64Array(n + 1), X = (i: number) => P[(i % n) * 3]!, Y = (i: number) => P[(i % n) * 3 + 1]!, Z = (i: number) => P[(i % n) * 3 + 2]!;
  for (let i = 1; i <= n; i++) c[i] = c[i - 1]! + Math.hypot(X(i) - X(i - 1), Y(i) - Y(i - 1)); const len = c[n]!;
  const at = (s: number): P3 => { s = ((s % len) + len) % len; let a = 0, b = n; while (b - a > 1) { const m = (a + b) >> 1; if (c[m]! <= s) a = m; else b = m; } const t = (s - c[a]!) / (c[a + 1]! - c[a]! || 1); return [X(a) + (X(a + 1) - X(a)) * t, Y(a) + (Y(a + 1) - Y(a)) * t, Z(a) + (Z(a + 1) - Z(a)) * t]; };
  /** the way it goes at s, taken over +-e as the page does */
  const dir = (s: number, e = 0.5): [number, number] => { const a = at(s - e), b = at(s + e), l = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1; return [(b[0] - a[0]) / l, (b[1] - a[1]) / l]; };
  return { at, dir, len, n };
}
const walk = plan.walk!.map(route), cars = [...(plan.car ?? []), ...(plan.bus ?? [])].map(route);

// ---------- ground and walls ----------
const stands = Object.entries(place.props).filter(([k]) => k.startsWith("person_stand")), mids = stands.flatMap(([, L]) => L.map((t) => [t[0]!, t[1]!] as const));
const { S } = await world({ props: Object.fromEntries(stands), trees: [] }), solid = await still(S.filter((s) => s.prop)), wanted = new Set<number>(), cell = (x: number, y: number) => (Math.floor(x) + 5000) * 10000 + Math.floor(y) + 5000;
for (const [x, y] of mids) for (let i = -FAR; i <= FAR; i++) for (let j = -FAR; j <= FAR; j++) wanted.add(cell(x + i, y + j));
/** the faces one can stand on, in 1 m cells (as web/floor.ts); what they are made of */
const SOFT = 1, WET = 2, TAR = 4, tri: number[] = [], made: number[] = [], under = new Map<number, number[]>();
for (const s of S) {
  if (s.prop) continue; const { P, I } = s, what = s.wet ? WET : /lawn|soil|litter|herb|sand/.test(s.kind) ? SOFT : /asphalt/.test(s.kind) ? TAR : 0;
  for (let q = 0; q < I.length; q += 3) {
    const a = I[q]! * 3, b = I[q + 1]! * 3, c = I[q + 2]! * 3, ax = P[a]!, ay = P[a + 1]!, az = P[a + 2]!, ux = P[b]! - ax, uy = P[b + 1]! - ay, uz = P[b + 2]! - az, vx = P[c]! - ax, vy = P[c + 1]! - ay, vz = P[c + 2]! - az; if (Math.min(az, az + uz, az + vz) < -5 || Math.max(az, az + uz, az + vz) > 9) continue;
    const nx = uy * vz - uz * vy, ny = uz * vx - ux * vz, nz = ux * vy - uy * vx, l = Math.hypot(nx, ny, nz); if (l < 1e-7 || Math.abs(nz) < 0.7 * l) continue; let k = -1;
    const i0 = Math.floor(Math.min(ax, ax + ux, ax + vx)), i1 = Math.floor(Math.max(ax, ax + ux, ax + vx)), j0 = Math.floor(Math.min(ay, ay + uy, ay + vy)), j1 = Math.floor(Math.max(ay, ay + uy, ay + vy)), sg = Math.sign(nz);
    for (let i = i0; i <= i1; i++) for (let j = j0; j <= j1; j++) {
      const id = cell(i, j); if (!wanted.has(id)) continue; const px = i + 0.5 - ax, py = j + 0.5 - ay, o = (ex: number, ey: number, qx: number, qy: number) => ((ex * qy - ey * qx) * sg) / (Math.hypot(ex, ey) || 1) < -0.72; if (o(ux, uy, px, py) || o(vx - ux, vy - uy, px - ux, py - uy) || o(-vx, -vy, px - vx, py - vy)) continue;
      if (k < 0) { k = made.length; tri.push(ax, ay, az, ux, uy, uz, vx, vy, vz); made.push(what); } const L = under.get(id); if (L) L.push(k); else under.set(id, [k]);
    }
  }
}
S.length = 0;
/** all levels at a point: height and make */
function levels(x: number, y: number): [number, number][] {
  const L: [number, number][] = []; for (const k of under.get(cell(x, y)) ?? []) { const o = k * 9, ux = tri[o + 3]!, uy = tri[o + 4]!, vx = tri[o + 6]!, vy = tri[o + 7]!, D = ux * vy - uy * vx; if (Math.abs(D) < 1e-9) continue; const px = x - tri[o]!, py = y - tri[o + 1]!, u = (px * vy - py * vx) / D, v = (ux * py - uy * px) / D; if (u > -1e-3 && v > -1e-3 && u + v < 1.001) L.push([tri[o + 2]! + u * tri[o + 5]! + v * tri[o + 8]!, made[k]!]); } return L;
}
/** the ground a foot at height z comes to here: the highest level it can step on, or a small step down */
const ground = (x: number, y: number, z: number): [number, number] | null => { let b: [number, number] | null = null; for (const q of levels(x, y)) if (q[0] <= z + STEP && q[0] > z - 0.6 && (!b || q[0] > b[0] + 1e-3 || (q[0] > b[0] - 1e-3 && q[1] & WET))) b = q; return b; };
/** walls.bin (or `--walls <file>`) without the outlines of the people who stood there for good; a file made without them stays as it is */
async function still(L: Soup[]) {
  const W = await Bun.file(args.includes("--walls") ? args[args.indexOf("--walls") + 1]! : C + "walls.bin").arrayBuffer(), cut: number[] = [], near = (x: number, y: number) => L.some((s) => x > s.x0 - 0.12 && x < s.x1 + 0.12 && y > s.y0 - 0.12 && y < s.y1 + 0.12 && hull(s, x, y) < 0.1);
  const [, nc, np] = new Int32Array(W, 0, 3) as unknown as [number, number, number], cx = new Int32Array(W, 16, nc), cy = new Int32Array(W, 16 + nc * 4, nc), cn = new Uint16Array(W, 16 + nc * 8, nc), h = 16 + nc * 8 + Math.ceil(nc / 2) * 4, [dx, dy, lo, top] = [0, 1, 2, 3].map((k) => new Int16Array(W, h + np * 2 * k, np)) as [Int16Array, Int16Array, Int16Array, Int16Array]; let p = 0;
  for (let c = 0; c < nc; c++) { let x = cx[c]!, y = cy[c]!; p++; for (let k = 1; k < cn[c]!; k++, p++) { const X = x + dx[p]!, Y = y + dy[p]!; if (Math.hypot(X - x, Y - y) < 150 && (near(x / 100, y / 100) || near(X / 100, Y / 100))) cut.push(p - 1); x = X; y = Y; } }
  if (cut.length > L.length * 3) for (const i of cut) lo[i] = top[i] = -30000; console.log(cut.length > L.length * 3 ? `${cut.length} pieces of outline of the statues left out` : "walls without statues"); return make(W, await J(C + "trunks.json"), place.trees);
}
/** distance to the upright prism of a statue (its lower corners are every other point, in order), 0 inside */
function hull(s: Soup, x: number, y: number) { let d = 1e9, out = 0, sg = 0; const n = s.P.length / 6; for (let i = 0; i < n; i++) { const a = i * 6, b = ((i + 1) % n) * 6, ax = s.P[a]!, ay = s.P[a + 1]!, ex = s.P[b]! - ax, ey = s.P[b + 1]! - ay, u = Math.max(0, Math.min(1, ((x - ax) * ex + (y - ay) * ey) / (ex * ex + ey * ey || 1))), c = Math.sign(ex * (y - ay) - ey * (x - ax)); d = Math.min(d, Math.hypot(x - ax - ex * u, y - ay - ey * u)); if (sg && c && c !== sg) out = 1; sg ||= c; } return out ? d : 0; }
const O = { x: 0, z: 0, d: 0 };
/** room round a body at (x, y) with its feet at z, up to `r`; O keeps the way out */
const room = (x: number, y: number, z: number, r = 0.75) => (solid.touch(x, -y, r, x, -y, z + KNEE, z + HEAD, O) ? r - O.d : r);

// ---------- what the ground costs ----------
type Area = { o: number[][]; h: number[][][] }; const inP = (p: number[][], x: number, y: number) => { let c = false; for (let i = 0, j = p.length - 1; i < p.length; j = i++) { const a = p[i]!, b = p[j]!; if (a[1]! > y !== b[1]! > y && x < ((b[0]! - a[0]!) * (y - a[1]!)) / (b[1]! - a[1]!) + a[0]!) c = !c; } return c; };
function areas(L: Area[]) { const m = new Map<number, Area[]>(), id = (i: number, j: number) => (i + 500) * 1000 + j + 500; for (const a of L) { const X = a.o.map((q) => q[0]!), Y = a.o.map((q) => q[1]!); for (let i = Math.floor(Math.min(...X) / 20); i <= Math.max(...X) / 20; i++) for (let j = Math.floor(Math.min(...Y) / 20); j <= Math.max(...Y) / 20; j++) (m.get(id(i, j)) ?? m.set(id(i, j), []).get(id(i, j))!).push(a); } return (x: number, y: number) => (m.get(id(Math.floor(x / 20), Math.floor(y / 20))) ?? []).some((a) => inP(a.o, x, y) && !a.h.some((h) => inP(h, x, y))); }
const lawn = areas(place.lawn), bed = areas(place.plant), lane = new Set<number>(); for (const c of cars) for (let s = 0; s < c.len; s += 0.4) { const [x, y] = c.at(s); for (let i = -2; i <= 2; i++) for (let j = -2; j <= 2; j++) if (i * i + j * j < 5) lane.add(cell(x + i, y + j)); }
const price = (x: number, y: number, kind: number) => (bed(x, y) ? 7 : kind & SOFT || lawn(x, y) ? 3 : lane.has(cell(x, y)) ? 2.5 : kind & TAR ? 1.1 : 1);
type Node = { x: number; y: number; z: number; room: number; cost: number; id: number }; const nodes = new Map<number, Node | null>();
/** the grid point (i, j) as reached from height z: null when there is no dry ground or no room */
function node(i: number, j: number, z: number): Node | null {
  const x = i * G, y = j * G, g = ground(x, y, z); if (!g || g[1] & WET) return null; const id = ((i + 20000) * 40000 + j + 20000) * 64 + Math.max(0, Math.min(63, Math.round((g[0] + 5) * 4.5))); let n = nodes.get(id); if (n === undefined) { const c = room(x, y, g[0]); n = c < TIGHT ? null : { x, y, z: g[0], room: c, cost: price(x, y, g[1]) * (c < 0.6 ? 1.4 : 1), id }; nodes.set(id, n); } return n;
}

// ---------- who stands where ----------
const all: Who[] = stands.flatMap(([k, L]) => L.map((t) => { const a = (t[3]! * Math.PI) / 180; return { x: t[0]!, y: t[1]!, z: t[2]!, dx: Math.sin(a), dy: -Math.cos(a), role: "look", g: -1, r: -1, s0: 0, s1: 0, p: [], at: 0, id: k.slice(-2), clear: 0, by: APART, was: [t[0]!, t[1]!] } as Who; }));
{ // roles and groups, read back from the way lay_props.py sets them out: tours, photos, pairs, then single people
  let g = 0; const is = (q: Who, L: string) => L.includes(q.id), to = (a: Who, b: Who) => { const d = Math.hypot(b.x - a.x, b.y - a.y) || 1; return { d, off: deg(a.dx, a.dy, (b.x - a.x) / d, (b.y - a.y) / d) }; };
  for (const q of all) { if (is(q, "05")) { q.role = "guard"; q.k = ["w_guard"]; q.g = g++; q.why = "guard on duty"; } if (is(q, "06")) { q.role = "work"; q.k = ["w_cleaner", "w_gardener"]; q.g = g++; q.why = "at work there"; } if (is(q, "07 11")) q.k = [is(q, "07") ? "w_grad_f" : "w_grad_m"]; if (is(q, "08")) { q.role = "guide"; q.g = g++; q.why = "guide with a party"; for (const b of all) if (b.g < 0) { const t = to(b, q); if (t.d < 5 && t.off < 35) { b.g = q.g; b.role = "look"; } } } }
  for (const ids of ["00 09", "02"]) for (const q of all) { if (q.g >= 0 || !is(q, ids)) continue; const L = all.filter((b) => { if (b.g >= 0 || b === q || !is(b, ids === "02" ? "10 04 07 11" : "03 04 10 07 11")) return false; const t = to(q, b), u = to(b, q); return t.d > 1.6 && t.d < 6.5 && t.off < 26 && u.off < 45; }); if (!L.length && ids === "02") continue; q.g = g++; q.role = "photo"; const first = L.sort((a, b) => to(q, a).d - to(q, b).d)[0]; for (const b of L) if (Math.hypot(b.x - first!.x, b.y - first!.y) < 2) { b.g = q.g; b.role = "pose"; } }
  for (const q of all) { if (q.g >= 0) continue; const b = all.filter((b) => b.g < 0 && b !== q && to(q, b).d < 1.9 && to(q, b).off < 45 && to(b, q).off < 45).sort((a, b) => to(q, a).d - to(q, b).d)[0]; if (b) { q.g = b.g = g++; q.role = b.role = "chat"; } }
  for (const q of all) { if (q.g >= 0) continue; const b = all.find((b) => b !== q && b.role === "pose" && Math.hypot(b.x - q.x, b.y - q.y) < 1.4 && deg(b.dx, b.dy, q.dx, q.dy) < 40); if (b && is(q, "03 04 10 07 11")) { q.g = b.g; q.role = "pose"; } else { q.g = g++; q.role = is(q, "07 11") ? "pose" : is(q, "01") ? "phone" : "look"; } }
}
/** a place that is blocked moves to the nearest free ground, a metre at most; its group turns towards it again */
function settle(q: Who) {
  let best = 1e9, bx = q.x, by = q.y, bz = q.z, c = -1; for (let i = -10; i <= 10; i++) for (let j = -10; j <= 10; j++) {
    const x = q.x + i * 0.1, y = q.y + j * 0.1, d = Math.hypot(i, j) * 0.1; if (d > 1.01) continue; const g = ground(x, y, q.z); if (!g || g[1] & WET) continue; const w = room(x, y, g[0]), e = d + (w < ROOM ? (ROOM - w) * 2 : 0); if (w < TIGHT + 0.02 || e >= best || solid.inside(x, -y, g[0] + KNEE, g[0] + HEAD, 3) || all.some((b) => b !== q && Math.hypot(b.x - x, b.y - y) < Math.min(0.62, Math.hypot(b.x - q.x, b.y - q.y) - 0.01))) continue; best = e; bx = x; by = y; bz = g[0]; c = w;
  }
  if (c < 0) { q.why = "no free ground within a metre"; return; } q.x = r2(bx); q.y = r2(by); q.z = bz; q.clear = c;
}

// ---------- the search ----------
/** a corridor nobody else walks through: from the one who takes the picture to those in it */
let views: [Who, Who][] = [];
type Found = { t: Map<number, number>; up: Map<number, Node | null>; /** where the way was 1.8 m from the place */ ring: Map<number, Node>; first: number; at: (x: number, y: number, z: number) => Node | null };
const apart = (q: Who, x: number, y: number, own: number) => { for (const b of all) if (b !== q && Math.abs(b.x - x) < APART && Math.abs(b.y - y) < APART) { const d = Math.hypot(b.x - x, b.y - y); if (d < Math.min(q.by, Math.hypot(b.x - q.x, b.y - q.y) - 0.03 + own * 0.2)) return false; } return true; };
const need = (q: Who, own: number) => (own < 1.2 ? Math.max(TIGHT, Math.min(ROOM, q.clear - 0.02 + own * 0.1)) : ROOM);
const crossing = (q: Who, x: number, y: number) => views.some(([a, b]) => { if (a.g === q.g && a !== q && b !== q) return false; const ex = b.x - a.x, ey = b.y - a.y, u = ((x - a.x) * ex + (y - a.y) * ey) / (ex * ex + ey * ey); return u > 0.05 && u < 0.95 && Math.abs((x - a.x) * ey - (y - a.y) * ex) / Math.hypot(ex, ey) < 0.35; });
const cost = (q: Who, n: Node) => n.cost * (crossing(q, n.x, n.y) ? 4 : 1);
const passable = (q: Who, n: Node) => { const own = Math.hypot(n.x - q.x, n.y - q.y); return n.room >= need(q, own) && apart(q, n.x, n.y, own); };
/** grid cells the routes pass, to know when the search has met one */
const met = new Set<number>(); for (const r of walk) if (r.len > 20) for (let s = 0; s < r.len; s += 0.3) { const [x, y] = r.at(s); met.add((Math.round(x / G) + 20000) * 40000 + Math.round(y / G) + 20000); }
function spread(q: Who): Found {
  const t = new Map<number, number>(), up = new Map<number, Node | null>(), ring = new Map<number, Node>(), done = new Set<number>(), H: [number, Node][] = []; let first = Infinity;
  const push = (v: number, n: Node) => { let i = H.push([v, n]) - 1; while (i) { const p = (i - 1) >> 1; if (H[p]![0] <= v) break; H[i] = H[p]!; i = p; } H[i] = [v, n]; }, pop = () => { const o = H[0]!, l = H.pop()!; if (H.length) { let i = 0; for (;;) { let c = i * 2 + 1; if (c >= H.length) break; if (c + 1 < H.length && H[c + 1]![0] < H[c]![0]) c++; if (H[c]![0] >= l[0]) break; H[i] = H[c]!; i = c; } H[i] = l; } return o; };
  const I = Math.round(q.x / G), K = Math.round(q.y / G); for (let i = I - 1; i <= I + 1; i++) for (let j = K - 1; j <= K + 1; j++) { const n = node(i, j, q.z + 0.05); if (n && n.room >= TIGHT) { const v = Math.hypot(n.x - q.x, n.y - q.y); t.set(n.id, v); up.set(n.id, null); push(v, n); } }
  while (H.length) {
    const [v, n] = pop(); if (done.has(n.id)) continue; done.add(n.id); if (v > first * 1.3 + 25 || v > 3 * FAR) break; const i = Math.round(n.x / G), j = Math.round(n.y / G); if (first === Infinity && met.has((i + 20000) * 40000 + j + 20000)) first = v;
    const p = up.get(n.id); if (p && ring.has(p.id)) ring.set(n.id, ring.get(p.id)!); else if (Math.hypot(n.x - q.x, n.y - q.y) >= 1.8) ring.set(n.id, n);
    for (let a = -1; a <= 1; a++) for (let b = -1; b <= 1; b++) { if (!a && !b) continue; const m = node(i + a, j + b, n.z); if (!m || done.has(m.id) || !passable(q, m)) continue; const w = v + G * Math.hypot(a, b) * 0.5 * (cost(q, n) + cost(q, m)); if (w < (t.get(m.id) ?? Infinity) - 1e-6) { t.set(m.id, w); up.set(m.id, n); push(w, m); } }
  }
  return { t, up, ring, first, at: (x, y, z) => { const n = node(Math.round(x / G), Math.round(y / G), z); return n && done.has(n.id) ? n : null; } };
}
/** steps along the search from a grid point back to the place */
const trail = (f: Found, n: Node) => { const L = [n]; for (let p = f.up.get(n.id); p; p = f.up.get(p.id)) L.push(p); return L; };

// ---------- from grid steps to a way on foot ----------
/** price of the straight line, Infinity if something is in it */
function straight(q: Who, a: Node, b: Node) { const l = Math.hypot(b.x - a.x, b.y - a.y), n = Math.ceil(l / 0.12); let z = a.z, v = 0; for (let i = 1; i <= n; i++) { const m = node(Math.round((a.x + ((b.x - a.x) * i) / n) / G), Math.round((a.y + ((b.y - a.y) * i) / n) / G), z); if (!m || !passable(q, m)) return Infinity; z = m.z; v += (cost(q, m) * l) / n; } return Math.abs(z - b.z) < 0.1 ? v : Infinity; }
/** the way from `lead` (points on the route, fixed) over the grid steps to the place, half a metre apart, corners rounded; `tight`: closer to walls and people where the full room makes it crooked */
function bend(q: Who, f: Found, lead: P3[], from: Node, tries: number, taut: number, tight: boolean): P3[] | null {
  const L = trail(f, from), K: Node[] = [L[0]!]; for (let i = 0; i < L.length - 1; ) { let j = Math.min(L.length - 1, i + 120); for (; j > i + 1; j = j > i + 12 ? j - 3 : j - 1) if (straight(q, L[i]!, L[j]!) <= (f.t.get(L[i]!.id)! - f.t.get(L[j]!.id)!) * 1.02 + 0.05) break; K.push(L[j]!); i = j; }
  const H = 0.5, e = lead[lead.length - 1]!, line: [number, number][] = [[e[0], e[1]], ...K.slice(1, -1).map((n) => [n.x, n.y] as [number, number]), [q.x, q.y]], X = lead.map((p) => p[0]), Y = lead.map((p) => p[1]), fix = lead.length; let tot = 0; for (let i = 1; i < line.length; i++) tot += Math.hypot(line[i]![0] - line[i - 1]![0], line[i]![1] - line[i - 1]![1]);
  const n = Math.max(2, Math.round(tot / H)); let k = 1, a = 0; for (let i = 1; i <= n; i++) { const s = (tot * i) / n; let l = Math.hypot(line[k]![0] - line[k - 1]![0], line[k]![1] - line[k - 1]![1]); while (k < line.length - 1 && a + l < s) { a += l; k++; l = Math.hypot(line[k]![0] - line[k - 1]![0], line[k]![1] - line[k - 1]![1]); } const u = l ? Math.min(1, (s - a) / l) : 1; X.push(line[k - 1]![0] + (line[k]![0] - line[k - 1]![0]) * u); Y.push(line[k - 1]![1] + (line[k]![1] - line[k - 1]![1]) * u); }
  const N = X.length - 1, zs = new Float64Array(N + 1); zs.fill(e[2]);
  const heights = () => { let z = lead[0]![2]; for (let i = 0; i <= N; i++) { if (i) for (let u = 0.5; u <= 1; u += 0.5) { const g = ground(X[i - 1]! + (X[i]! - X[i - 1]!) * u, Y[i - 1]! + (Y[i]! - Y[i - 1]!) * u, z); if (g) z = g[0]; } zs[i] = z; } };
  heights(); const E = (A: number[], i: number) => (i <= N ? A[i]! : 2 * A[N]! - A[2 * N - i]!); for (let it = 0; it < tries; it++) {
    // stiff like a rod (it leaves the route in its direction) and a little taut (no loops)
    for (const A of [X, Y]) for (let i = fix; i < N; i++) { const rod = (4 * (A[i - 1]! + E(A, i + 1)) - E(A, i + 2) - A[i - 2]!) / 6, rope = (A[i - 1]! + A[i + 1]!) / 2; A[i] = A[i]! + 0.9 * ((1 - taut) * rod + taut * rope - A[i]!); }
    if (it % 4 === 3 || it === tries - 1) for (let i = fix; i < N; i++) { const own = Math.hypot(X[i]! - q.x, Y[i]! - q.y), w = (tight ? TIGHT : need(q, own)) + 0.01; if (room(X[i]!, Y[i]!, zs[i]!, w) < w) { X[i] = X[i]! + O.x * O.d; Y[i] = Y[i]! - O.z * O.d; } for (const b of all) if (b !== q) { const ex = X[i]! - b.x, ey = Y[i]! - b.y, d = Math.hypot(ex, ey), m = Math.min(q.by, Math.hypot(b.x - q.x, b.y - q.y) - 0.03 + own * 0.2) - (tight ? q.by - 0.57 : 0); if (d < m && d > 0.01) { X[i] = b.x + (ex / d) * m; Y[i] = b.y + (ey / d) * m; } } }
    if (it % 16 === 15) heights();
  }
  heights(); const c = [0]; for (let i = 1; i <= N; i++) c.push(c[i - 1]! + Math.hypot(X[i]! - X[i - 1]!, Y[i]! - Y[i - 1]!)); const m = Math.max(4, Math.round(c[N]! / 0.5)), R: P3[] = []; for (let j = 0, i = 0; j <= m; j++) { const s = (c[N]! * j) / m; while (i < N - 1 && c[i + 1]! < s) i++; const u = Math.min(1, (s - c[i]!) / (c[i + 1]! - c[i]! || 1)), x = r2(X[i]! + (X[i + 1]! - X[i]!) * u), y = r2(Y[i]! + (Y[i + 1]! - Y[i]!) * u); let g: [number, number] | null = null; for (const l of levels(x, y)) if (!g || Math.abs(l[0] - zs[i]!) < Math.abs(g[0] - zs[i]!)) g = l; R.push([x, y, r2(g ? g[0] : zs[i]!)]); } R[m] = [q.x, q.y, r2(q.z)]; return R;
}
/** what is wrong with a way, "" if nothing; `end` the index of the place, where one may turn */
export function faults(q: { x: number; y: number }, L: P3[], end: number): string {
  let px = L[0]![0], py = L[0]![1]; for (let i = 0; i < L.length - 1; i++) {
    const a = L[i]!, b = L[i + 1]!, l = Math.hypot(b[0] - a[0], b[1] - a[1]), n = Math.max(1, Math.ceil(l / 0.1)); if (l < 0.02) return "points on one another"; if (i && i !== end) { const p = L[i - 1]!, t = deg(a[0] - p[0], a[1] - p[1], b[0] - a[0], b[1] - a[1]); if (t > 35) return `bend of ${t.toFixed(0)} deg at ${a[0]}, ${a[1]}`; }
    for (let k = 0; k <= n; k++) {
      const x = a[0] + ((b[0] - a[0]) * k) / n, y = a[1] + ((b[1] - a[1]) * k) / n, z = a[2] + ((b[2] - a[2]) * k) / n, at = `at ${x.toFixed(2)}, ${y.toFixed(2)}`; if (solid.touch(x, -y, BODY, px, -py, z + KNEE, z + HEAD, O)) return `${(BODY - O.d).toFixed(2)} m from something ${at}`;
      let d = 9, wet = false; for (const g of levels(x, y)) if (Math.abs(g[0] - z) < d - 1e-3) { d = Math.abs(g[0] - z); wet = (g[1] & WET) > 0; } if (d > 0.25) return `ground ${d > 8 ? "missing" : d.toFixed(2) + " m off"} ${at}`; if (wet) return `water ${at}`; for (const b of all) if ((b.x !== q.x || b.y !== q.y) && Math.hypot(b.x - x, b.y - y) < 0.5) return `${Math.hypot(b.x - x, b.y - y).toFixed(2)} m from another place ${at}`; px = x; py = y;
    }
  } return "";
}

// ---------- the pair of points on a route ----------
/** samples of the routes every half metre: straight there, with room, on the ground */
const DS = 0.5, okay = walk.map((r) => new Int8Array(Math.floor(r.len / DS)));
/** may one leave (or join) route r between s and s + LEAD?  Straight enough, and a body fits */
function lead(r: number, i: number): boolean {
  const L = okay[r]!, n = L.length; i = ((i % n) + n) % n; if (!L[i]) { const R = walk[r]!, s = i * DS; let ok = R.len > 20; const h = R.dir(s); for (let u = -0.5; u <= LEAD + 0.5 && ok; u += 0.25) { const d = R.dir(s + u, 0.13); ok = deg(h[0], h[1], d[0], d[1]) < 9; } for (let u = 0; u <= LEAD && ok; u += 0.1) { const [x, y, z] = R.at(s + u), g = ground(x, y, z + 0.05); ok = !!g && !(g[1] & WET) && Math.abs(g[0] - z) < 0.2 && room(x, y, z) >= TIGHT; } L[i] = ok ? 1 : -1; } return L[i] === 1;
}
/** price of leaving the route here (or coming back to it): the way itself and the turn */
function legs(f: Found, R: ReturnType<typeof route>, s: number, back: boolean): { v: number; n: Node; l: Node | undefined } | null {
  const [x, y, z] = R.at(s), n = f.at(x, y, z + 0.05); if (!n) return null; let m = n; for (let i = 0; i < 11; i++) m = f.up.get(m.id) ?? m; const h = R.dir(s, 0.2), k = back ? -1 : 1, ex = m.x - x, ey = m.y - y, e = Math.hypot(ex, ey), t = e < 0.5 ? 60 : deg(h[0] * k, h[1] * k, ex, ey); return { v: f.t.get(n.id)! + (e < 1.6 ? 6 : 2.2) * (Math.max(0, t - 45) / 40) ** 2, n, l: f.ring.get(n.id) };
}
type Pair = { v: number; r: number; i: number; d: number }; const GAP = 2;   // friends leave the route a metre after one another
function pairs(L: { q: Who; f: Found }[]): Pair[] {
  const out: Pair[] = [], reach = Math.max(...L.map((a) => (a.f.first * 1.3 + 25)));
  walk.forEach((R, r) => {
    if (R.len < 20) return; const n = okay[r]!.length, q0 = L[0]!.q, near: number[] = []; for (let i = 0; i < n; i++) { const [x, y] = R.at(i * DS); if (Math.hypot(x - q0.x, y - q0.y) < Math.min(reach, FAR) && lead(r, i)) near.push(i); } if (near.length < 2) return;
    const go = L.map(() => new Map<number, ReturnType<typeof legs>>()), come = L.map(() => new Map<number, ReturnType<typeof legs>>()), wrap = (i: number) => ((i % n) + n) % n, get = (M: typeof go, k: number, i: number, back: boolean) => { let v = M[k]!.get(i); if (v === undefined) { v = lead(r, i) ? legs(L[k]!.f, R, i * DS + (back ? 0 : LEAD), back) : null; M[k]!.set(i, v); } return v; };
    for (const i of near) {
      const A = L.map((_, k) => get(go, k, wrap(i + k * GAP), false)); if (A.some((a) => !a)) continue; const a0 = A.reduce((s, a) => s + a!.v, 0), best = new Map<number, Pair>();
      // `d`: from the point one leaves at to the point one joins at, in samples; the last LEAD metres run along the route
      for (let d = 8; d <= Math.min(140, n * 0.6); d++) { let v = a0 + d * DS * 0.1 * L.length; for (let k = 0; k < L.length && v < 1e8; k++) { const b = get(come, k, wrap(i + k * GAP + d - 3), true), a = A[k]!, q = L[k]!.q; if (!b) { v = 1e9; break; } v += b.v; if (a.l && b.l) { const t = deg(q.x - a.l.x, q.y - a.l.y, b.l.x - q.x, b.l.y - q.y); v += Math.max(0, t - 75) * 0.2; } } const o = best.get(d >> 2); if (v < 1e8 && (!o || v < o.v)) best.set(d >> 2, { v, r, i, d }); }
      out.push(...best.values());
    }
  }); return out.sort((a, b) => a.v - b.v);
}
/** both ways of one person for a pair of points; what is wrong, with the end it is wrong at: 0 going there, 1 coming back */
function ways(q: Who, f: Found, c: Pair, k: number): [string, number] | null {
  const R = walk[c.r]!, n = okay[c.r]!.length, s0 = r2(((c.i + k * GAP) % n) * DS), s1 = r2(((c.i + k * GAP + c.d) % n) * DS), al = (s: number, sg: number) => Array.from({ length: 4 }, (_, i) => R.at(s + sg * i * 0.5)), A = al(s0, 1), B = al(s1, -1), a = f.at(A[3]![0], A[3]![1], A[3]![2] + 0.05), b = f.at(B[3]![0], B[3]![1], B[3]![2] + 0.05); if (!a || !b) return ["no way on the grid", a ? 1 : 0];
  let bad = "", done: P3[][] = []; for (const [L, m] of [[A, a], [B, b]] as [P3[], Node][]) { let w: P3[] | null = null; for (const [tries, taut, tight] of [[80, 0.04, false], [300, 0.02, false], [80, 0.12, false], [80, 0.04, true], [300, 0.02, true], [16, 0.1, true]] as const) { w = bend(q, f, L, m, tries, taut, tight); bad = w ? faults(q, w, -1) : "none"; if (!bad) break; } if (bad || !w) return [bad, done.length]; done.push(w); }
  const [I, U] = done as [P3[], P3[]], P = [...I, ...U.reverse().slice(1)]; let at = 0, tot = 0; for (let i = 1; i < P.length; i++) { tot += Math.hypot(P[i]![0] - P[i - 1]![0], P[i]![1] - P[i - 1]![1]); if (i === I.length - 1) at = tot; } if (at > FAR || tot - at > FAR) return ["too far", at > FAR ? 0 : 1]; Object.assign(q, { r: c.r, s0, s1, p: P.flat(), at: r2(at) }); return null;
}

// ---------- making it ----------
async function build() {
  const t0 = performance.now(); for (const q of all) settle(q); for (const q of all) { const d = Math.hypot(q.x - q.was[0], q.y - q.was[1]); if (d < 0.1) continue; const m = q.role === "photo" ? all.find((b) => b.g === q.g && b.role === "pose") : q.role === "pose" ? all.find((b) => b.g === q.g && b.role === "photo") : q.role === "chat" ? all.find((b) => b.g === q.g && b !== q) : undefined; if (m) { const l = Math.hypot(m.x - q.x, m.y - q.y) || 1; q.dx = (m.x - q.x) / l; q.dy = (m.y - q.y) / l; } console.log(`moved ${d.toFixed(2)} m: ${q.role} ${q.was} -> ${q.x}, ${q.y}`); }
  views = all.filter((q) => q.role === "photo").flatMap((q) => all.filter((b) => b.g === q.g && b.role === "pose").map((b) => [q, b] as [Who, Who]));
  const groups = new Map<number, Who[]>(); for (const q of all) (groups.get(q.g) ?? groups.set(q.g, []).get(q.g)!).push(q);
  for (const L of groups.values()) {
    let left = L.filter((q) => !q.why).map((q) => { let f = spread(q); if (f.first === Infinity) { q.by = 0.57; f = spread(q); } return { q, f }; }).filter((a) => { if (a.f.first < Infinity) return true; a.q.why = a.f.t.size < 400 ? `shut in: only ${(a.f.t.size * G * G).toFixed(0)} m2 round the place` : "no route in reach"; return false; });
    // the one with the longest way leaves first; big parties come and go in threes
    left.sort((a, b) => a.f.first - b.f.first); const teams: (typeof left)[] = []; for (let i = 0; i < left.length; i += 3) teams.push(left.slice(i, i + 3));
    for (const T of teams) for (let team = T; team.length; ) {
      // an end that failed once is not tried again, nor the points beside it
      const no: [number, number, number][] = [], bad = new Map<Who, string>(); let ok = false, n = 0;
      for (const c of pairs(team)) { const len = okay[c.r]!.length, b = (c.i + c.d) % len; if (no.some(([r, i, end]) => r === c.r && Math.abs(i - (end ? b : c.i)) < 2)) continue; if (n++ > (team.length > 1 ? 24 : 80)) break; bad.clear(); for (let k = 0; k < team.length; k++) { const e = ways(team[k]!.q, team[k]!.f, c, k); if (e) { bad.set(team[k]!.q, e[0]); no.push([c.r, e[1] ? b : c.i, e[1]]); break; } } if (!bad.size) { ok = true; break; } }
      if (ok) break; const out = team.length > 1 ? team.find((a) => bad.has(a.q)) ?? team[team.length - 1]! : team[0]!, e = bad.get(out.q) ?? "no pair of points on a route"; for (const a of team) Object.assign(a.q, { r: -1, p: [], at: 0, s0: 0, s1: 0 });
      if (team.length > 1) { console.log(`goes alone: ${out.q.role} ${out.q.x}, ${out.q.y}: ${e}`); teams.push([out]); } else out.q.why = e; team = team.filter((a) => a !== out);
    }
  }
  const spots = all.map(({ x, y, z, dx, dy, role, g, k, r, s0, s1, p, at }) => ({ x, y, z: r2(z), dx: Math.round(dx * 1e3) / 1e3, dy: Math.round(dy * 1e3) / 1e3, role, g, ...(k ? { k } : {}), r, s0, s1, p, at })); await Bun.write(C + "visits.json", JSON.stringify({ spots })); console.log(`visits.json ${(Bun.file(C + "visits.json").size / 1024).toFixed(0)} KB in ${((performance.now() - t0) / 1000).toFixed(0)} s`);
  for (const q of all) if (q.r < 0) console.log(`stays: ${q.role} ${q.x}, ${q.y}: ${q.why}`);
}

// ---------- the check, from the file alone ----------
async function check() {
  const { spots } = (await J(C + "visits.json")) as { spots: Spot[] }, bad: string[] = [], n: Record<string, [number, number]> = {}, len: number[] = [], turn: number[] = [], hop: number[] = []; let gap = 0, ang = 0, soft = 0, met = 0, sum = 0;
  spots.forEach((q, i) => { const o = all[i]!; o.x = q.x; o.y = q.y; });
  for (const [i, q] of spots.entries()) {
    const name = `${q.role} ${q.x}, ${q.y}`, c = (n[q.role] ??= [0, 0]); c[0]++; spots.forEach((b, j) => { if (j > i && Math.hypot(b.x - q.x, b.y - q.y) < 0.5) bad.push(`${name}: only ${Math.hypot(b.x - q.x, b.y - q.y).toFixed(2)} m from ${b.role} ${b.x}, ${b.y}`); }); if (Math.abs(Math.hypot(q.dx, q.dy) - 1) > 0.01) bad.push(`${name}: no direction`); if (q.r < 0) { c[1]++; continue; }
    const P: P3[] = []; for (let k = 0; k < q.p.length; k += 3) P.push([q.p[k]!, q.p[k + 1]!, q.p[k + 2]!]); const e = P.findIndex((p) => Math.hypot(p[0] - q.x, p[1] - q.y) < 0.02), R = walk[q.r]!, m = P.length - 1; let s = 0, at = -1; for (let k = 0; k <= m; k++) { if (k) s += Math.hypot(P[k]![0] - P[k - 1]![0], P[k]![1] - P[k - 1]![1]); if (k === e) at = s; } if (e < 1 || Math.abs(at - q.at) > 0.05) bad.push(`${name}: the place is not at ${q.at}`);
    const f = faults(q, P, e); if (f) bad.push(`${name}: ${f}`); for (const [k, h, s] of [[0, 1, q.s0], [m, m - 1, q.s1]] as const) { const a = R.at(s), d = R.dir(s), g = Math.hypot(a[0] - P[k]![0], a[1] - P[k]![1]), w = k ? 1 : -1, t = deg(d[0], d[1], (P[k]![0] - P[h]![0]) * w, (P[k]![1] - P[h]![1]) * w); gap = Math.max(gap, g, Math.abs(a[2] - P[k]![2])); ang = Math.max(ang, t); if (g > 0.05 || t > 10 || Math.abs(a[2] - P[k]![2]) > 0.25) bad.push(`${name}: ${g.toFixed(2)} m and ${t.toFixed(0)} deg off the route at s ${s}`); }
    if (e > 0) turn.push(deg(P[e]![0] - P[e - 1]![0], P[e]![1] - P[e - 1]![1], P[e + 1]![0] - P[e]![0], P[e + 1]![1] - P[e]![1])); len.push(s); hop.push((q.s1 - q.s0 + R.len) % R.len);
    for (let k = 0; k < m; k++) { const l = Math.hypot(P[k + 1]![0] - P[k]![0], P[k + 1]![1] - P[k]![1]), g = ground(P[k]![0], P[k]![1], P[k]![2] + 0.05); sum += l; if ((g && g[1] & SOFT) || lawn(P[k]![0], P[k]![1])) soft += l; if (lane.has(cell(P[k]![0], P[k]![1]))) met += l; }
  }
  const mid = (L: number[]) => { L.sort((a, b) => a - b); return `median ${L[L.length >> 1]?.toFixed(1)}, most ${L[L.length - 1]?.toFixed(1)}`; }; console.log(`${spots.length} places; stay for good: ${Object.entries(n).map(([k, v]) => `${k} ${v[1]}/${v[0]}`).join(", ")}`); console.log(`ways ${len.length}: metres ${mid(len)}; turn at the place, deg: ${mid(turn)}, over 100: ${turn.filter((t) => t > 100).length}; s1 - s0, m: ${mid(hop)}`);
  console.log(`ends at most ${(gap * 100).toFixed(1)} cm and ${ang.toFixed(1)} deg off the route; ${((100 * soft) / sum).toFixed(0)}% on grass, ${((100 * met) / sum).toFixed(0)}% on carriageways`); console.log(bad.length ? `FAULTS ${bad.length}\n${bad.join("\n")}` : "no faults"); return bad.length;
}

/** seen from above, north up: outlines black, routes grey (an arrow every 5 m), carriageways red, grass green; every group has its own colour */
async function draw(dir: string) {
  const { spots } = (await J(C + "visits.json")) as { spots: Spot[] }; for (const [name, cx, cy, w, h] of [["ermen", 8, -308, 70, 44], ["sundial", 20, -185, 90, 60], ["auditorium", 0, -47, 60, 44], ["tour", 48, -170, 40, 28], ["westgate", -725, -425, 70, 44]] as [string, number, number, number, number][]) {
    const x0 = cx - w / 2, y1 = cy + h / 2, X = (x: number) => (x - x0).toFixed(2), Y = (y: number) => (y1 - y).toFixed(2), inb = (x: number, y: number) => Math.abs(x - cx) < w / 2 + 3 && Math.abs(y - cy) < h / 2 + 3, o: string[] = [], pl = (P: number[][], a: string) => o.push(`<polyline points="${P.map((p) => X(p[0]!) + "," + Y(p[1]!)).join(" ")}" ${a}/>`);
    for (let i = 0; i < w / 0.5; i++) for (let j = 0; j < h / 0.5; j++) { const x = x0 + (i + 0.5) / 2, y = y1 - (j + 0.5) / 2, g = levels(x, y).sort((a, b) => b[0] - a[0])[0], c = bed(x, y) ? "#9c9" : (g && g[1] & SOFT) || lawn(x, y) ? "#dfd" : g && g[1] & WET ? "#9cf" : lane.has(cell(x, y)) ? "#fdd" : ""; if (c) o.push(`<rect x="${i / 2}" y="${j / 2}" width=".52" height=".52" fill="${c}"/>`); }
    for (const R of walk) { let L: number[][] = []; for (let s = 0; s <= R.len + 0.4; s += 0.5) { const p = R.at(s); if (inb(p[0], p[1])) { L.push(p); if (Math.round(s * 2) % 10 === 0) { const d = R.dir(s); pl([[p[0] - d[0] * 0.5 - d[1] * 0.25, p[1] - d[1] * 0.5 + d[0] * 0.25], p, [p[0] - d[0] * 0.5 + d[1] * 0.25, p[1] - d[1] * 0.5 - d[0] * 0.25]], 'fill="none" stroke="#888" stroke-width=".08"'); } } else if (L.length) { pl(L, 'fill="none" stroke="#aaa" stroke-width=".08"'); L = []; } } if (L.length) pl(L, 'fill="none" stroke="#aaa" stroke-width=".08"'); }
    for (let i = 0; i < solid.count; i++) { const [a, b, c, d, , t] = solid.seg(i) as [number, number, number, number, number, number]; if (t > -99 && (inb(a, -b) || inb(c, -d))) pl([[a, -b], [c, -d]], 'stroke="#000" stroke-width=".07"'); } for (const t of place.trees) if (inb(t.x, t.y) && !/lotus|reed/.test(t.k)) o.push(`<circle cx="${X(t.x)}" cy="${Y(t.y)}" r=".2" fill="#383"/>`);
    for (const q of spots) { if (!inb(q.x, q.y)) continue; const c = `hsl(${(q.g * 137) % 360} 90% 40%)`, P: number[][] = []; for (let i = 0; i < q.p.length; i += 3) P.push([q.p[i]!, q.p[i + 1]!]); if (P.length) { pl(P, `fill="none" stroke="${c}" stroke-width=".13"`); for (const p of P) o.push(`<circle cx="${X(p[0]!)}" cy="${Y(p[1]!)}" r=".09" fill="${c}"/>`); o.push(`<circle cx="${X(P[0]![0]!)}" cy="${Y(P[0]![1]!)}" r=".25" fill="none" stroke="${c}" stroke-width=".1"/>`); } o.push(`<circle cx="${X(q.x)}" cy="${Y(q.y)}" r=".28" fill="${q.r < 0 ? "#000" : c}"/>`); pl([[q.x, q.y], [q.x + q.dx * 0.8, q.y + q.dy * 0.8]], `stroke="${c}" stroke-width=".18"`); o.push(`<text x="${(+X(q.x) + 0.35).toFixed(2)}" y="${(+Y(q.y) - 0.3).toFixed(2)}" font-size=".8" font-family="Arial" fill="#000">${q.role}</text>`); }
    await Bun.write(`${dir}/visits_${name}.svg`, `<svg xmlns="http://www.w3.org/2000/svg" width="1800" height="${Math.round((1800 * h) / w)}" viewBox="0 0 ${w} ${h}"><rect width="${w}" height="${h}" fill="#fff"/>${o.join("")}</svg>`); console.log(`${dir}/visits_${name}.svg`);
  }
}
if (!args.includes("--check")) await build(); const wrong = await check(); if (args.includes("--draw")) await draw(args[args.indexOf("--draw") + 1] ?? "."); process.exit(wrong ? 1 : 0);
