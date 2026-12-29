/** What people do when they do not walk: rows of 48 poses in the format of movers.ts (22 bones x 3x4, rest -> posed), worked out at page load from the resting pose of every walker.
 *  Every pose is a set of turns laid over the resting pose: at weight nought it is that pose exactly, so walking -> clip -> walking does not jump.  Frame: faces -y, z up, metres, index 0 of a pair = the body's right = -x.
 *  The resting pose (phase 0.26) stands on the right leg with the left foot still 6 cm in the air behind it.  Every standing clip therefore begins by putting that foot down beside the other one and ends by lifting it again;
 *  between CLIP.in and CLIP.out both soles are on the ground, the pose at `in` equals the pose at `out`, and nothing moves there: hold it, run that part back and forth or round and round.
 *  sit and sitphone: a loop (frame 47 = frame 0), not the standing pose.  Origin on the ground below the hips, a seat 0.45 m high, as the old sit_bench_* figures.
 *  device(): the phone's own axes are x across (75 mm), y out of its screen (8 mm), z along (155 mm); the lens looks along -y.   Joints: blender/m_joints.py -> mv_joints.json.   Looked at and measured by web/idle_sheet.ts. */
export type ClipName = "idle" | "look" | "talk" | "phone" | "photo" | "pose" | "sit" | "sitphone";
export const CLIP: Record<ClipName, { sec: number; in: number; out: number }> = {
  idle: { sec: 12, in: 6 / 48, out: 42 / 48 }, look: { sec: 12, in: 5 / 48, out: 43 / 48 }, talk: { sec: 10, in: 8 / 48, out: 41 / 48 }, phone: { sec: 10, in: 10 / 48, out: 38 / 48 }, photo: { sec: 12, in: 11 / 48, out: 31 / 48 }, pose: { sec: 10, in: 9 / 48, out: 38 / 48 },
  sit: { sec: 14, in: 0, out: 47 / 48 }, sitphone: { sec: 14, in: 0, out: 47 / 48 },
};
export type Clips = { rows: Float32Array[]; row(a: number, c: ClipName): number; device(a: number, c: ClipName, phase: number, out: Float32Array): boolean };

type V = [number, number, number]; type Q = [number, number, number, number]; type Side = 0 | 1;
type Held = "cup" | "phone" | "bag" | "books" | "umbrella" | "strap" | "trolley" | "stick" | "child" | "parent" | "tablet" | "box" | "broom" | "rake" | "scroll";
type Skeleton = { j: V[]; hold: { R?: Held; L?: Held }; hand: { R: [V, V]; L: [V, V] }; hk: number; eye: V; front: number; skin: V; long: number; hip?: "R" | "L"; fix: number[] };
const LAST = 47, RAD = Math.PI / 180;

// ---------- vectors and turns ----------
const add = (a: V, b: V): V => [a[0] + b[0], a[1] + b[1], a[2] + b[2]], sub = (a: V, b: V): V => [a[0] - b[0], a[1] - b[1], a[2] - b[2]], mul = (a: V, k: number): V => [a[0] * k, a[1] * k, a[2] * k], dot = (a: V, b: V) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
const cross = (a: V, b: V): V => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]], len = (a: V) => Math.hypot(a[0], a[1], a[2]), unit = (a: V): V => mul(a, 1 / (len(a) || 1)), mix = (a: V, b: V, t: number): V => [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t];
const off = (v: V, u: V): V => sub(v, mul(u, dot(v, u)));   // the part of v square to u
const ONE: Q = [0, 0, 0, 1], inv = (q: Q): Q => [-q[0], -q[1], -q[2], q[3]];
const qm = (a: Q, b: Q): Q => [a[3] * b[0] + a[0] * b[3] + a[1] * b[2] - a[2] * b[1], a[3] * b[1] - a[0] * b[2] + a[1] * b[3] + a[2] * b[0], a[3] * b[2] + a[0] * b[1] - a[1] * b[0] + a[2] * b[3], a[3] * b[3] - a[0] * b[0] - a[1] * b[1] - a[2] * b[2]];
const turn = (q: Q, v: V): V => { const u: V = [q[0], q[1], q[2]], t = mul(cross(u, v), 2); return add(add(v, mul(t, q[3])), cross(u, t)); };
const about = (ax: V, deg: number): Q => { const h = deg * RAD / 2, s = Math.sin(h); return [ax[0] * s, ax[1] * s, ax[2] * s, Math.cos(h)]; };
/** yaw to the left, pitch forward, roll to the left, in degrees */
const euler = (yaw: number, pitch: number, roll: number): Q => qm(qm(about([0, 0, 1], yaw), about([1, 0, 0], pitch)), about([0, 1, 0], roll));
/** smallest turn that brings direction a to b */
const arc = (a: V, b: V): Q => { a = unit(a); b = unit(b); const c = cross(a, b), w = 1 + dot(a, b), l = Math.hypot(c[0], c[1], c[2], w) || 1; return [c[0] / l, c[1] / l, c[2] / l, w / l]; };
const slerp = (a: Q, b: Q, t: number): Q => {
  let d = a[0] * b[0] + a[1] * b[1] + a[2] * b[2] + a[3] * b[3]; const s = d < 0 ? -1 : 1; d *= s; let x = 1 - t, y = t; if (d < 0.9995) { const h = Math.acos(d), n = Math.sin(h); x = Math.sin((1 - t) * h) / n; y = Math.sin(t * h) / n; }
  y *= s; const q: Q = [a[0] * x + b[0] * y, a[1] * x + b[1] * y, a[2] * x + b[2] * y, a[3] * x + b[3] * y], l = Math.hypot(q[0], q[1], q[2], q[3]); return [q[0] / l, q[1] / l, q[2] / l, q[3] / l];
};
/** turn whose matrix has the columns x, y, z */
const frame = (x: V, y: V, z: V): Q => {
  const t = x[0] + y[1] + z[2]; let q: Q;
  if (t > 0) { const s = Math.sqrt(t + 1) * 2; q = [(y[2] - z[1]) / s, (z[0] - x[2]) / s, (x[1] - y[0]) / s, s / 4]; } else if (x[0] > y[1] && x[0] > z[2]) { const s = Math.sqrt(1 + x[0] - y[1] - z[2]) * 2; q = [s / 4, (y[0] + x[1]) / s, (z[0] + x[2]) / s, (y[2] - z[1]) / s]; }
  else if (y[1] > z[2]) { const s = Math.sqrt(1 + y[1] - x[0] - z[2]) * 2; q = [(y[0] + x[1]) / s, s / 4, (z[1] + y[2]) / s, (z[0] - x[2]) / s]; } else { const s = Math.sqrt(1 + z[2] - x[0] - y[1]) * 2; q = [(z[0] + x[2]) / s, (z[1] + y[2]) / s, s / 4, (x[1] - y[0]) / s]; }
  const l = Math.hypot(q[0], q[1], q[2], q[3]); return [q[0] / l, q[1] / l, q[2] / l, q[3] / l];
};
/** frame with z along d and x as near to `side` as it goes */
const along = (d: V, side: V): Q => { const z = unit(d), x = unit(off(side, z)); return frame(x, cross(z, x), z); };
/** the turn that brings the directions f0, n0 to f, n (f exactly) */
const pair = (f0: V, n0: V, f: V, n: V): Q => qm(along(f, n), inv(along(f0, n0)));
/** where the elbow or knee goes; the target is pulled in when it is out of reach */
const bend = (s: V, w: V, l1: number, l2: number, pole: V): [V, V] => { const d = sub(w, s), l = len(d), r = Math.min(l, (l1 + l2) * 0.9985), u = mul(d, 1 / l), a = (l1 * l1 - l2 * l2 + r * r) / (2 * r), h = Math.sqrt(Math.max(0, l1 * l1 - a * a)); return [add(add(s, mul(u, a)), mul(unit(off(pole, u)), h)), add(s, mul(u, r))]; };
/** value at time f of a track [frame, value, frame, value ...]; at rest at every key */
const track = (f: number, k: number[]): number => { let i = 0; while (i < k.length - 4 && f > k[i + 2]!) i += 2; const t = Math.max(0, Math.min(1, (f - k[i]!) / (k[i + 2]! - k[i]!))); return k[i + 1]! + (k[i + 3]! - k[i + 1]!) * t * t * t * (t * (6 * t - 15) + 10); };
/** n whole waves between frames a and b, nought (and still) outside */
const wave = (f: number, a: number, b: number, n: number) => { const t = (f - a) / (b - a); return t <= 0 || t >= 1 ? 0 : Math.sin(2 * Math.PI * n * t) * Math.min(1, 6 * t, 6 * (1 - t)); };

// ---------- one figure ----------
type Fig = {
  s: Skeleton; M: Float64Array; /** joints in the resting pose */ P: V[]; /** how each bone is turned there */ A: Q[]; k: number; /** length of the arm against a man of 1.72 m */ ka: number; ua: number; fa: number; th: number; sh: number; busy: [Held | undefined, Held | undefined]; free: Side[]; own: Side | -1; pin: [boolean, boolean]; back: boolean; v: number;
};
/** the body in one frame: turns are absolute and in degrees; head and chest yaw add up */
type Body = { /** 0 the resting pose .. 1 stands */ w: number; /** the left foot: 0 in the air .. 1 down */ foot: number; /** how far the shoulders are pulled up, right and left */ lift?: [number, number]; /** weight: -1 on the right leg .. 1 on the left */ on: number; drop?: number; yaw?: number; chest: V; head: V; seat?: { y: number; tilt: number; feet: [V, V] } };
type Ctx = { g: Fig; O: V; C: V; H: V; S: [V, V]; dp: Q; dc: Q; yaw: number; eye: V; /** place in front of the body: metres of a man of 1.72 m from the middle of the shoulders, turned with the chest */ at(x: number, y: number, z: number): V; dir(x: number, y: number, z: number): V; hip: [V, V]; knee: [V, V] };
/** turns of upper arm, forearm and hand, each against the one before */
type Arm = [Q, Q, Q]; type Pose = (c: Ctx, i: Side) => Arm;
const SG = [-1, 1] as const, HAND = ["R", "L"] as const;

const solve = (c: Ctx, i: Side, W: V, f: V | null, n: V, pole: V, twist = 0.5): Arm => {
  const { P, ua, fa } = c.g, S = c.S[i], [E, W1] = bend(S, W, ua, fa, pole), du = qm(arc(turn(c.dc, sub(P[13 + i]!, P[11 + i]!)), sub(E, S)), c.dc), v = unit(sub(W1, E)); let df = qm(arc(turn(du, sub(P[15 + i]!, P[13 + i]!)), v), du); if (!f) return [qm(inv(c.dc), du), qm(inv(du), df), ONE];
  const [f0, n0] = rest(c.g, i), dh = pair(f0, n0, unit(f), n), r = qm(dh, inv(df)); let a = 2 * Math.atan2(r[0] * v[0] + r[1] * v[1] + r[2] * v[2], r[3]); if (a > Math.PI) a -= 2 * Math.PI; if (a < -Math.PI) a += 2 * Math.PI;
  df = qm(about(v, (a / RAD) * twist), df); return [qm(inv(c.dc), du), qm(inv(du), df), qm(inv(df), dh)];   // the forearm takes half of the turn of the hand, or the wrist wrings
};
const rest = (g: Fig, i: Side): [V, V] => { const [f, n] = g.s.hand[HAND[i]!]; return [turn(g.A[15 + i]!, f), turn(g.A[15 + i]!, n)]; };
/** thumb side of a hand */
const thumb = (f: V, n: V, i: Side): V => mul(cross(n, f), SG[i]!);

// how a half closed hand holds a phone: it lies on the finger pads, turned 40 degrees out of the palm
const TILT = 40 * RAD, SKEW = 30 * RAD;
/** hand (wrist, fingers, palm) for a phone with middle p, long axis a, screen towards n, held round its long side.  low: the second hand, further down and behind the first */
const grasp = (p: V, a: V, n: V, i: Side, k: number, low = false): [V, V, V] => {
  const c = Math.cos(TILT), s = Math.sin(TILT), b = i ? cross(a, n) : cross(n, a), w = add(mul(b, Math.cos(SKEW)), mul(a, Math.sin(SKEW))), o: V = low ? [-0.098, -0.105, 0.024] : [-0.088, -0.068, 0.032];
  return [add(p, mul(add(add(mul(b, o[0]), mul(a, o[1])), mul(n, o[2])), k)), sub(mul(w, c), mul(n, s)), add(mul(w, s), mul(n, c))];
};
const still: Pose = () => [ONE, ONE, ONE];
/** the arm hangs, a little turned: forward, out, elbow (degrees) */
const hang = (fw: number, out: number, el: number): Pose => (c, i) => c.g.back ? round(c, i) : [qm(about([1, 0, 0], -fw), about([0, 1, 0], -SG[i]! * out)), about([1, 0, 0], -el), ONE];
/** to the trouser pocket, where phones come from */
const pocket: Pose = (c, i) => { const g = c.g, s = SG[i]!, k = g.k, bag = g.s.hip === HAND[i]; return solve(c, i, add(c.O, [s * (bag ? 0.23 * k : Math.max(0.205 * k, Math.abs(g.P[15 + i]![0]) - 0.01)), (bag ? -0.19 : 0.03) * k, (bag ? 0.1 : 0.055) * k]), [-s * 0.12, -0.42, -1], [-s, 0, 0], [s * 0.5, 1, 0]); };
/** wrist x outwards, y back, z up from the shoulders; the rest mirrored alike */
const put = (x: number, y: number, z: number, f: V, n: V, pole: V, gap = 0): Pose => (c, i) => { const s = SG[i]!, m = (v: V) => c.dir(v[0] * s, v[1], v[2]); return solve(c, i, c.at(x * s, gap ? Math.min(y, -(c.g.s.front + gap) / c.g.ka) : y, z), m(f), m(n), m(pole)); };
/** hold a phone at p (given for the right hand), long axis a, screen towards n */
const phoneAt = (p: V, a: V, n: V, own = false, low = false): Pose => (c, i) => {
  const s = low ? -SG[i]! : SG[i]!, P = c.at(-s * p[0], p[1], p[2]), N = unit(c.dir(-s * n[0], n[1], n[2])), A = unit(off(c.dir(-s * a[0], a[1], a[2]), N)), k = c.g.s.hk, pole = c.dir(SG[i]! * 0.4, 0.25, -1);
  if (own && i === c.g.own) return solve(c, i, add(add(P, mul(A, -0.108 * k)), mul(N, -0.026 * k)), A, N, pole);   // the phone modelled into the hand lies along its fingers
  const [W, f, m] = grasp(P, A, N, i, k, low); return solve(c, i, W, f, m, pole);
};
type Move = { body(f: number, g: Fig): Body; arms(g: Fig): [(f: number) => Arm | Pose2, (f: number) => Arm | Pose2]; dev?(g: Fig): { i: Side; a: number; b: number } | null };
type Pose2 = { a: Pose; b: Pose; t: number };
/** poses at given frames, eased in between */
const keys = (...k: [number, Pose][]) => (f: number): Pose2 => { let i = 0; while (i < k.length - 2 && f > k[i + 1]![0]) i++; const p = k[i]!, q = k[i + 1] ?? p, t = q === p ? 0 : track(f, [p[0], 0, q[0], 1]); return { a: p[1], b: q[1], t }; };
const none = keys([0, still]);

// ---------- the movements ----------
const stand = (f: number): { w: number; foot: number } => ({ w: track(f, [0, 0, 4, 1, 43, 1, LAST, 0]), foot: track(f, [0, 0, 3.4, 1, 43.6, 1, LAST, 0]) });
const main = (g: Fig, phone = false): Side => (phone && g.own >= 0 ? (g.own as Side) : (g.free.find((i) => g.s.hip !== HAND[i]) ?? g.free[0]!)), other = (g: Fig, i: Side): Side | -1 => g.free.find((j) => j !== i) ?? -1;
const lay = (g: Fig, m: (f: number) => Pose2, o: ((f: number) => Pose2) | null, phone = false): [(f: number) => Pose2, (f: number) => Pose2] => { const r: [(f: number) => Pose2, (f: number) => Pose2] = [none, none], i = main(g, phone), j = other(g, i); if (i !== undefined) r[i] = m; if (o && j >= 0) r[j as Side] = o; return r; };
/** somebody with his hands behind his back brings them round the side */
const from = (g: Fig, at: number): [number, Pose][] => (g.back ? [[0, still], [Math.max(at, 3.5), round]] : [[0, still]]), to = (g: Fig, at: number): [number, Pose][] => (g.back ? [[Math.min(at, 43.5), round], [LAST, still]] : [[LAST, still]]);
const round: Pose = put(0.27, 0.02, -0.5, [0, -0.15, -1], [-1, 0, 0], [0.4, 1, 0]);
const clasp = (i: number): Pose => put(0.055, -0.15, -0.36 - 0.012 * i, [-0.8, -0.12, -0.55], [-0.12, 1, -0.1], [1, 0.5, -0.5], 0.052 + 0.03 * i);

const READ: [V, V, V] = [[0.045, -0.29, -0.17], [0, -0.75, 0.66], [0.06, 0.66, 0.75]], CLIPS: Record<ClipName, Move> = {
  idle: {
    body: (f, g) => { const s = stand(f), on = track(f, [0, -1, 9, -1, 14, 0.9, 27, 0.9, 32, -0.8, 40, -0.8, 42, -1, 47, -1]), br = wave(f, 6, 42, 4), h = g.v % 2 ? 1 : -1; return { ...s, on, yaw: on * 2, chest: [on * -3, -0.5 - 0.9 * br, on * 2], head: [h * track(f, [6, 0, 10, 16, 16, 16, 20, -9, 29, -12, 33, 5, 38, 5, 42, 0]), track(f, [6, 2, 10, 0, 16, 3, 21, 9, 27, 6, 33, -2, 42, 2]) + br, on * -1.5] }; },
    arms: (g) => { if (g.back || g.free.length < 2 || g.v % 3 !== 1) { const a = keys([0, still], [6, still], [13, hang(3, 1, 5)], [26, hang(-2, 1, 2)], [33, hang(2, 0, 7)], [42, still], [47, still]), b = keys([0, still], [9, still], [15, hang(-2, 1, 3)], [28, hang(3, 0, 8)], [35, hang(0, 1, 2)], [42, still], [47, still]); return g.back ? [none, none] : [g.busy[0] ? none : a, g.busy[1] ? none : b]; } const p = (i: number) => keys([0, still], [6, clasp(i)], [42, clasp(i)], [47, still]); return [p(1), p(0)]; },
  },
  look: {
    body: (f) => { const s = stand(f), on = track(f, [5, -1, 10, -0.7, 16, 0.6, 28, 0.6, 34, -0.7, 43, -1]), t = track(f, [5, 0, 10, 1, 15, 1, 20.5, 0.15, 26, -0.1, 31.5, -1, 37, -1, 43, 0]), up = track(f, [5, 0, 10, 0.1, 15, 0.1, 20, 1, 27, 1, 32, 0.15, 37, 0.35, 43, 0]), br = wave(f, 5, 43, 4); return { ...s, on, yaw: t * 6, chest: [t * 17, -5 * up - 0.7 * br, on * 1.5], head: [t * 29, 1 - 25 * up, t * -3] }; },
    arms: (g) => { if (g.back) return [none, none]; const a = keys([0, still], [6, still], [12, hang(-4, 1, 4)], [21, hang(3, 2, 6)], [33, hang(5, 0, 8)], [43, still]), b = keys([0, still], [6, still], [12, hang(4, 0, 8)], [21, hang(2, 2, 5)], [33, hang(-4, 1, 4)], [43, still]); return [g.busy[0] ? none : a, g.busy[1] ? none : b]; },
  },
  talk: {
    body: (f, g) => { const s = stand(f), h = g.v % 2 ? 1 : -1, on = track(f, [0, -1, 12, -1, 20, 0.8, 32, 0.8, 41, -1, 47, -1]), nod = 5 * Math.max(0, wave(f, 25, 34, 2.5)) + 3 * Math.max(0, wave(f, 9, 21, 3)); return { ...s, on, yaw: 0, chest: [h * track(f, [8, 0, 12, 4, 18, -4, 24, 0, 41, 0]), track(f, [8, 0, 13, 1.5, 20, -1, 41, 0]) - 0.6 * wave(f, 8, 41, 3), on * 1.5], head: [h * track(f, [8, 0, 11.5, 7, 16, -5, 22, 3, 35, 6, 41, 0]), 1 + nod + track(f, [10, 0, 15, -3, 20, 0]), track(f, [22, 0, 26, h * 6, 34, h * 6, 40, 0])] }; },
    arms: (g) => {
      const low = put(0.15, -0.21, -0.29, [-0.42, -1, 0.02], [-0.8, 0.12, 0.45], [0.35, 0.8, -1], 0.10), b1 = put(0.16, -0.27, -0.215, [-0.3, -1, 0.2], [-0.55, 0.2, 0.8], [0.4, 0.7, -1], 0.13), b2 = put(0.19, -0.29, -0.265, [-0.18, -1, 0.08], [-0.4, 0.05, 0.9], [0.4, 0.7, -1], 0.13), open = put(0.27, -0.25, -0.235, [0.3, -1, 0.12], [-0.3, -0.05, 0.95], [0.5, 0.6, -1], 0.10);
      return lay(g, keys(...from(g, 3), [8, low], [11.5, b1], [13.5, b2], [16, b1], [19.5, open], [22, open], [27, low], [33, low], [36, b1], [38, b2], [41, low], ...to(g, 45)), g.busy[0] || g.busy[1] ? null : keys(...from(g, 3), [8, g.back ? round : hang(2, 0, 6)], [14, hang(4, 0, 10)], [19.5, open], [22, open], [28, hang(3, 0, 8)], [41, g.back ? round : hang(2, 0, 6)], ...to(g, 45)));
    },
  },
  phone: {
    body: (f, g) => { const s = stand(f), on = track(f, [0, -1, 14, -1, 20, 0.8, 31, 0.8, 36, -1, 47, -1]), d = track(f, [2, 0, 9, 1, 39, 1, 45, 0]), up = track(f, [18, 0, 21, 1, 25, 1, 28, 0]), h = g.v % 2 ? 1 : -1; return { ...s, on, yaw: on * 1.5, chest: [h * up * 5, d * 3 - 0.6 * wave(f, 9, 39, 3), on * 1.5], head: [h * up * 22, d * 30 - up * 27, 0] }; },
    arms: (g) => { const own = g.own >= 0, p = (x: number, z: number, r: number): Pose => phoneAt([READ[0][0] + x, READ[0][1], READ[0][2] + z], [READ[1][0] + r, READ[1][1], READ[1][2]], READ[2], own), a = p(0, 0, 0), b = p(0.004, 0.004, 0.03), c = p(-0.003, -0.006, -0.02), q = p(0.01, -0.03, 0.04); return lay(g, keys(...(own ? [[0, still]] as [number, Pose][] : [...from(g, 1.5), [g.back ? 5.5 : 3, pocket]] as [number, Pose][]), [9, a], [11, a], [13, b], [15, c], [17, b], [20.5, q], [25, q], [28, a], [30, b], [32, c], [34, b], [36, a], [39, a], ...(own ? [] : [[g.back ? 42 : 44, pocket]] as [number, Pose][]), ...to(g, 45.5)), null, true); },
    dev: (g) => (g.own >= 0 ? null : { i: main(g), a: g.back ? 5.5 : 3, b: g.back ? 42 : 44 }),
  },
  photo: {
    body: (f, g) => { const s = stand(f), on = track(f, [0, -1, 6, -0.4, 40, -0.4, 47, -1]), m = main(g, true), two = g.free.length > 1, up = track(f, [4, 0, 9, 1, 32, 1, 36, 0]), t = track(f, [11, 0, 16, 1, 22, -0.4, 26, 0]); return { ...s, on, yaw: t * 3, lift: [up * (two || m === 0 ? 1 : 0), up * (two || m === 1 ? 1 : 0)], drop: 0.004 * up, chest: [t * 5, -3 * up, 0], head: [0, track(f, [2, 0, 5, 14, 9, -4, 32, -4, 36.5, 27, 41, 27, 45.5, 0]), track(f, [11, 0, 15, 3, 24, 3, 28, 0])] }; },
    arms: (g) => {
      const own = g.own >= 0, two = g.free.length > 1, x = two ? 0 : 0.03, eye = (dx: number, dz: number, r = 0, dy = 0): Pose => (c, i) => { const e = sub(c.eye, c.at(0, 0, 0)); return phoneAt([x + dx, -0.29 - dy, (e[2] - 0.105) / c.g.ka + dz], [r, 0, 1], [0, 1, 0.06], own, two && i !== main(g))(c, i); };
      const a = eye(0, 0), b = eye(0.012, 0.018, 0.05), d = eye(-0.01, 0.006, -0.02, 0.02), tap = eye(-0.01, 0.002, -0.035, 0.015), low: Pose = (c, i) => phoneAt([x, -0.31, -0.14], [0, -0.6, 0.8], [0, 0.8, 0.6], own, two && i !== main(g))(c, i), k: [number, Pose][] = [[10, a], [12, a], [16, b], [21, d], [23, d], [24, tap], [25.5, d], [29, a], [32, a], [36.5, low], [40.5, low]];
      return lay(g, keys(...(own ? [[0, still]] as [number, Pose][] : [...from(g, 1.5), [g.back ? 5.5 : 3, pocket]] as [number, Pose][]), ...k, ...(own ? [] : [[g.back ? 42 : 44, pocket]] as [number, Pose][]), ...to(g, 45.5)), two ? keys(...from(g, 3.5), [4.5, g.back ? round : still], ...k, ...to(g, 44)) : null, true);
    },
    dev: (g) => (g.own >= 0 ? null : { i: main(g), a: g.back ? 5.5 : 3, b: g.back ? 42 : 44 }),
  },
  pose: {
    body: (f, g) => { const s = stand(f), m = main(g) ? 1 : -1, t = track(f, [3, 0, 8, 1, 18, 1, 23, -0.8, 30, -0.8, 36, 1, 39, 1, 44, 0]); return { ...s, lift: [m < 0 ? Math.max(0, t) : 0, m > 0 ? Math.max(0, t) : 0], on: track(f, [0, -1, 5, -1, 9, -m, 19, -m, 24, m, 30, m, 36, -m, 40, -m, 46, -1, 47, -1]), yaw: t * m * 4, chest: [t * m * 5, -2, t * m * -2], head: [t * -m * 3, -1, t * m * 9] }; },
    arms: (g) => {
      const hi = (r: number): Pose => put(0.27 + r * 0.04, -0.15, 0.115, [0.1 + r * 0.3, 0.3, 1], [-0.1, -1, 0.3], [0.75, 0.15, -1]), k: [number, Pose][] = [[9, hi(0)], [11, hi(0)], [13, hi(1)], [15, hi(-0.6)], [17, hi(1)], [18.5, hi(0)]], two = g.free.length > 1, mid = two ? clasp(1) : hang(3, 1, 8);
      return lay(g, keys(...from(g, 3), ...k, [25, mid], [29.5, mid], [36, hi(0)], [39, hi(0)], ...to(g, 45)), two ? keys(...from(g, 3), [8, g.back ? round : hang(0, 0, 4)], [19, g.back ? round : hang(0, 0, 4)], [25, clasp(0)], [29.5, clasp(0)], [36, g.back ? round : hang(0, 0, 4)], [39, g.back ? round : hang(0, 0, 4)], ...to(g, 45)) : null);
    },
  },
  sit: {
    body: (f, g) => { const h = g.v % 2 ? 1 : -1, t = h * track(f, [2, 0, 7, 1, 13, 1, 18, 0, 22, 0, 28, -1, 34, -1, 41, 0]), dn = track(f, [13, 0, 18, 1, 23, 1, 27, 0]), on = track(f, [8, 0, 14, 1, 30, 1, 37, 0]); return { w: 1, foot: 1, on: 0, yaw: 0, chest: [t * 9, 9 + 4 * on - 0.9 * wave(f, 0, 47, 5), on * 2 * h], head: [t * 28, 3 + 17 * dn, t * -2], seat: seat(g, -10 + 3 * on, on * h) }; },
    arms: (g) => { const p = (i: Side) => (g.busy[i] ? none : keys([0, lap(0, i)], [8, lap(0, i)], [15, lap(1, i)], [29, lap(1, i)], [38, lap(0, i)], [47, lap(0, i)])); return [p(0), p(1)]; },
  },
  sitphone: {
    body: (f, g) => { const h = g.v % 2 ? 1 : -1, up = track(f, [17, 0, 20, 1, 25, 1, 29, 0]); return { w: 1, foot: 1, on: 0, yaw: 0, chest: [h * up * 5, 14 - 3 * up - 0.8 * wave(f, 0, 47, 5), 0], head: [h * up * 22, 36 - up * 32, 0], seat: seat(g, -10, 0) }; },
    arms: (g) => { const own = g.own >= 0, p = (x: number, z: number, r: number): Pose => phoneAt([0.05 + x, -0.27, -0.27 + z], [r, -0.8, 0.6], [0.04, 0.6, 0.8], own), a = p(0, 0, 0), b = p(0.004, 0.004, 0.03), c = p(-0.003, -0.006, -0.02), q = p(0.005, -0.03, 0.05); return lay(g, keys([0, a], [3, b], [5, c], [8, b], [11, a], [13, c], [16, a], [20, q], [25, q], [29, a], [33, b], [36, c], [39, b], [43, a], [47, a]), keys([0, lap(0, 1)], [17, lap(0, 1)], [22, lap(1, 1)], [34, lap(1, 1)], [42, lap(0, 1)]), true); },
    dev: (g) => (g.own >= 0 ? null : { i: main(g), a: -1, b: 99 }),
  },
};
/** hands on the thighs, and a little further back */
const lap = (t: number, v: number): Pose => (c, i) => { const s = SG[i]!, k = c.g.k, d = sub(c.knee[i]!, c.hip[i]!), l = unit(d), up = unit(off([0, 0, 1], l)), W = add(add(c.hip[i]!, mul(d, 0.46 + 0.05 * v - 0.12 * t)), mul(up, 0.098 * k)); W[0] += s * (0.03 - 0.02 * t) * k; return solve(c, i, W, add(add(l, [-s * (0.35 + 0.25 * t), 0, 0]), mul(up, -0.10)), add(mul(up, -1), [-s * 0.1, 0, 0]), [s * 0.8, 0.7, -0.4]); };
const seat = (g: Fig, tilt: number, on: number): NonNullable<Body["seat"]> => { const k = g.k, y = 0.065 - (g.th + 0.03 * k), d = 0.03 * k; return { y: 0.065, tilt, feet: [[-0.115 * k, y + (g.v % 3 === 0 ? -0.05 : 0.02) * k, 0], [0.115 * k, y + (g.v % 3 === 1 ? -0.05 : 0.02) * k - d * 0, 0]] }; };

// ---------- who can do what ----------
/** trousers that bear a right angle at hip and knee, and nothing in the hands or at the hip that would go through the bench */
const SEATED = new Set(["w_m_day", "w_m_hoodie", "w_m_phone", "w_f_jeans", "w_f_hoodie", "w_int_m_beard", "w_int_m_south", "w_m_visitor", "w_m_big", "w_f_shorts", "c_m_puffer", "c_f_puffer", "c_int_tall", "c_int_afro"]);
const can = (name: string, g: Fig, c: ClipName): boolean => {
  const kid = g.busy.includes("parent"), hand = g.free.length > 0;
  if (c === "sit" || c === "sitphone") return SEATED.has(name) && (c === "sitphone" || g.own < 0); if (c === "idle" || c === "look" || c === "talk") return true; if (kid || name === "w_guard") return false;
  if (c === "phone") return hand || g.own >= 0; if (g.busy.includes("stick") || g.busy.includes("trolley")) return false; return hand && (c === "pose" || true);
};

function figure(name: string, s: Skeleton, row: Float32Array, frames: number, bones: number, feet: number): Fig {
  const x = (((feet % 1) + 1) % 1) * frames, f0 = Math.floor(x) % frames, f1 = (f0 + 1) % frames, t = x - Math.floor(x), M = new Float64Array(bones * 12), n = bones * 12; for (let i = 0; i < n; i++) M[i] = row[f0 * n + i]! * (1 - t) + row[f1 * n + i]! * t;
  const P = s.j.map((p, b): V => { const o = b * 12; return [0, 1, 2].map((r) => M[o + r * 4]! * p[0] + M[o + r * 4 + 1]! * p[1] + M[o + r * 4 + 2]! * p[2] + M[o + r * 4 + 3]!) as V; });
  const A = s.j.map((_, b): Q => { const o = b * 12, z = unit([M[o + 2]!, M[o + 6]!, M[o + 10]!]), y = unit(off([M[o + 1]!, M[o + 5]!, M[o + 9]!], z)); return frame(cross(y, z), y, z); });
  const d = (a: number, b: number) => len(sub(s.j[a]!, s.j[b]!)), ua = d(11, 13), fa = d(13, 15), busy: Fig["busy"] = [s.hold.R, s.hold.L], stay = new Set<Held | undefined>(["trolley", "stick", "child", "parent", "broom"]); let v = 7; for (const q of name) v = (v * 31 + q.charCodeAt(0)) % 9973;
  return { s, M, P, A, k: (s.j[0]![2] / 0.886 + d(11, 12) / 0.32) / 2, ka: (ua + fa) / 0.531, ua, fa, th: d(3, 5), sh: d(5, 7), busy, free: ([0, 1] as Side[]).filter((i) => !busy[i]), own: busy[0] === "phone" ? 0 : busy[1] === "phone" ? 1 : -1, pin: [stay.has(busy[0]), stay.has(busy[1])], back: name === "w_old_man", v };
}

export function makeClips(names: string[], rows: Float32Array[], frames: number, bones: number, joints: unknown, feet: number): Clips {
  const J = (joints as { figures: Record<string, Skeleton> }).figures, out: Float32Array[] = [], index = new Map<string, number>(), hold = new Map<string, { m: Float64Array; b: number; from: number; to: number }>();
  names.forEach((name, a) => {
    const s = J[name]; if (!s || frames !== 48 || bones !== 22) return; const g = figure(name, s, rows[a]!, frames, bones, feet);
    for (const c of Object.keys(CLIPS) as ClipName[]) {
      if (!can(name, g, c)) continue; const key = a + c, m = CLIPS[c], d = m.dev?.(g); index.set(key, out.length); out.push(make(g, m, c, frames, bones));
      if (d) { const [f, n] = s.hand[HAND[d.i]!], [W, f1, n1] = grasp([0, 0, 0], [0, 0, 1], [0, 1, 0], d.i, s.hk), q = pair(f1, n1, f, n), p = add(s.j[15 + d.i]!, turn(q, mul(W, -1))), x = turn(q, [1, 0, 0]), y = turn(q, [0, 1, 0]), z = turn(q, [0, 0, 1]); hold.set(key, { m: Float64Array.from([x[0], y[0], z[0], p[0], x[1], y[1], z[1], p[1], x[2], y[2], z[2], p[2]]), b: 15 + d.i, from: d.a / 48, to: d.b / 48 }); }
    }
  });
  return {
    rows: out, row: (a, c) => index.get(a + c) ?? -1,
    device(a, c, phase, o) {
      const h = hold.get(a + c); if (!h) return false; const p = phase - Math.floor(phase); if (p < h.from || p > h.to) return false;
      const r = out[index.get(a + c)!]!, x = p * frames, f0 = Math.floor(x) % frames, t = x - Math.floor(x), i = (f0 * bones + h.b) * 12, j = (((f0 + 1) % frames) * bones + h.b) * 12, m = h.m;
      for (let q = 0; q < 3; q++) { const e = (k: number) => r[i + q * 4 + k]! * (1 - t) + r[j + q * 4 + k]! * t, A = e(0), B = e(1), C = e(2); for (let k = 0; k < 4; k++) o[q * 4 + k] = A * m[k]! + B * m[4 + k]! + C * m[8 + k]! + (k === 3 ? e(3) : 0); } return true;
    },
  };
}

function make(g: Fig, m: Move, name: ClipName, frames: number, bones: number): Float32Array {
  const R = new Float32Array(frames * bones * 12), n = bones * 12, arms = m.arms(g), sits = name === "sit" || name === "sitphone";
  for (let f = 0; f < frames; f++) { if (!sits && (f === 0 || f === LAST)) R.set(g.M, f * n); else if (sits && f === LAST) R.copyWithin(f * n, 0, n); else pose(g, m.body(f, g), arms, f, R, f * n); }
  return R;
}
const soft = (...v: number[]) => 4 * Math.log(v.reduce((a, x) => a + Math.exp(x / 4), 0)), lean = (a: V, b: V) => Math.atan2(a[1] - b[1], a[2] - b[2]) / RAD;   // how far b lies in front of a, degrees
function pose(g: Fig, b: Body, arms: [(f: number) => Arm | Pose2, (f: number) => Arm | Pose2], f: number, R: Float32Array, at: number) {
  const { P, A, M, k } = g, w = b.w, D: Q[] = new Array(22).fill(ONE), T: V[] = P.slice(), X: V = [1, 0, 0], set = (i: number, d: Q, p: V) => { D[i] = d; T[i] = p; }, to = (i: number, q: Q) => qm(slerp(A[i]!, q, w), inv(A[i]!));
  // feet: the right one stays, the left one comes down beside it, mirrored
  const up = turn(A[1]!, [0, 0, 1]), stoop = Math.atan2(-up[1], up[2]) / RAD, yaw = b.yaw ?? 0, m7 = A[7]!, apart = (0.012 + 0.008 * (g.v % 3)) * k, step = ((g.v % 5) - 2) * 0.012 * k, flatL = qm(about([0, 0, 1], 3 + (g.v % 4)), [m7[0], -m7[1], -m7[2], m7[3]] as Q), ank: [V, V] = [P[7]!, mix(P[8]!, [-P[7]![0] + apart, P[7]![1] + step, P[7]![2]], b.foot)], fq: [Q, Q] = [m7, slerp(A[8]!, flatL, b.foot)], tq: [Q, Q] = [A[9]!, slerp(A[10]!, flatL, b.foot)];
  if (b.seat) for (const i of [0, 1] as Side[]) { ank[i] = [b.seat.feet[i][0], b.seat.feet[i][1], P[7]![2]]; fq[i] = tq[i] = i ? flatL : m7; }
  // pelvis
  let O: V, dp: Q; const seated = b.seat;
  if (seated) { O = [0, seated.y, 0.45 + 0.098 * k]; dp = qm(euler(yaw, seated.tilt, 0), inv(A[0]!)); } else {
    dp = to(0, euler(yaw, 1.5, b.on * -2.6)); O = mix(P[0]!, [(ank[0][0] + ank[1][0]) / 2 + b.on * 0.034 * k, P[0]![1] + (ank[1][1] - ank[0][1]) * 0.3, 0], w); const lim = 0.9982 * (g.th + g.sh); let z = 9;   // as high as the leg that carries allows, less a little ease
    for (const i of [0, 1] as Side[]) { const h = add(O, turn(dp, sub(P[3 + i]!, P[0]!))), a = ank[i]!; if (i === 0 || b.foot > 0.98) z = Math.min(z, a[2] - (h[2] - O[2]) + Math.sqrt(lim * lim - (h[0] - a[0]) ** 2 - (h[1] - a[1]) ** 2)); }
    O[2] = P[0]![2] + (z - ((b.drop ?? 0) + (stoop > 8 ? 0.012 : 0.0025)) * k - P[0]![2]) * w;
  }
  set(0, dp, O); const hip = [3, 4].map((i) => add(O, turn(dp, sub(P[i]!, P[0]!)))) as [V, V], knee: [V, V] = [P[5]!, P[6]!];
  for (const i of [0, 1] as Side[]) {
    const p0 = off(sub(P[5 + i]!, P[3 + i]!), unit(sub(P[7 + i]!, P[3 + i]!))), fw = turn(fq[i]!, [0, -1, 0]), [K, W] = bend(hip[i]!, ank[i]!, g.th, g.sh, seated ? [SG[i]! * 0.12, -0.6, 1] : mix(mul(unit(p0), 1 - w), mul([fw[0] * 0.7, fw[1], 0], w), 0.5)), side = turn(dp, turn(A[0]!, X)), s0 = turn(A[0]!, X); knee[i] = K;
    set(3 + i, qm(along(sub(K, hip[i]!), side), inv(along(sub(P[5 + i]!, P[3 + i]!), s0))), hip[i]!); set(5 + i, qm(along(sub(W, K), side), inv(along(sub(P[7 + i]!, P[5 + i]!), s0))), K); set(7 + i, qm(fq[i]!, inv(A[7 + i]!)), W); set(9 + i, qm(tq[i]!, inv(A[9 + i]!)), add(W, turn(D[7 + i]!, sub(P[9 + i]!, P[7 + i]!))));
  }
  // coat tails and skirts hang between the thighs (as poses() in m_walkers.py)
  const ang = (h: V[], q: V[], r: V[]) => [0, 1].map((i) => { const a = lean(h[i]!, q[i]!), c = g.s.long ? lean(h[i]!, r[i]!) : a; return [Math.max(a, c), Math.min(a, c)] as const; }), a0 = ang([P[3]!, P[4]!], [P[5]!, P[6]!], [P[7]!, P[8]!]), a1 = ang(hip, knee, ank);
  for (const i of [0, 1] as Side[]) for (const bk of [0, 1]) { const q = 18 + i + 2 * bk, v = (a: (readonly [number, number])[]) => (bk ? soft(-a[i]![1], -a[1 - i]![1] * 0.55, -4) : -soft(a[i]![0], a[1 - i]![0] * 0.55, -4)), y = about([0, 0, 1], yaw * w); if (!g.s.fix.includes(q)) set(q, seated ? (bk ? dp : D[3 + i]!) : qm(y, about(X, v(a1) - v(a0))), hip[i]!); }
  // trunk and head: the stoop of the figure stays, the swing of the step goes
  const dc = to(1, euler(b.chest[0], Math.max(0, stoop - 1.5) + b.chest[1], b.chest[2])), C = add(O, turn(dp, sub(P[1]!, P[0]!))), H = add(C, turn(dc, sub(P[2]!, P[1]!))), dh = to(2, euler(b.chest[0] + b.head[0], b.head[1], b.head[2])); set(1, dc, C); set(2, dh, H);
  // arms
  const S = [11, 12].map((i) => add(C, add(turn(dc, sub(P[i]!, P[1]!)), turn(dc, [0, -0.012 * k * (b.lift?.[i - 11] ?? 0), 0.026 * k * (b.lift?.[i - 11] ?? 0)])))) as [V, V], mid = add(C, turn(dc, sub(mix(P[11]!, P[12]!, 0.5), P[1]!))), yq = about([0, 0, 1], b.chest[0] * w), dir = (x: number, y: number, z: number): V => turn(yq, [x, y, z]);
  const c: Ctx = { g, O, C, H, S, dp, dc, yaw: b.chest[0], eye: add(H, turn(qm(dh, A[2]!), sub(g.s.eye, g.s.j[2]!))), at: (x, y, z) => add(mid, dir(x * g.ka, y * g.ka, z * g.ka)), dir, hip, knee };
  for (const i of [0, 1] as Side[]) {
    let q: Arm; if (g.pin[i]) q = solve(c, i, P[15 + i]!, null, X, sub(P[13 + i]!, mix(P[11 + i]!, P[15 + i]!, 0.5))); else { const e = arms[i]!(f); if (Array.isArray(e)) q = e; else { const p = e.a(c, i); if (e.t > 0) { const r = e.b(c, i); q = [slerp(p[0], r[0], e.t), slerp(p[1], r[1], e.t), slerp(p[2], r[2], e.t)]; } else q = p; } if (g.s.hip === HAND[i]) q = [qm(about([0, 1, 0], -SG[i]! * 5 * w), q[0]), q[1], q[2]]; }   // clear of the shoulder bag
    const du = qm(dc, q[0]), df = qm(du, q[1]), E = add(S[i]!, turn(du, sub(P[13 + i]!, P[11 + i]!))), W = add(E, turn(df, sub(P[15 + i]!, P[13 + i]!))); set(11 + i, du, S[i]!); set(13 + i, df, E); set(15 + i, g.pin[i] ? ONE : qm(df, q[2]), W);
    if (g.busy[i] === "bag") set(17, about([0, 0, 1], b.chest[0] * w), add(W, turn(D[15 + i]!, sub(P[17]!, P[15 + i]!))));
  }
  for (const i of g.s.fix) set(i, ONE, P[i]!);
  for (let i = 0; i < 22; i++) {
    const d = D[i]!, o = i * 12, p = P[i]!, t = T[i]!; for (let col = 0; col < 4; col++) { const v: V = [M[o + col]!, M[o + 4 + col]!, M[o + 8 + col]!], r = col < 3 ? turn(d, v) : add(turn(d, sub(v, p)), t); R[at + o + col] = r[0]; R[at + o + 4 + col] = r[1]; R[at + o + 8 + col] = r[2]; }
  }
}

/** Bare arms are modelled up into short sleeves.  An arm lifted for a photo pushes them through the cloth, whose inside keeps to the chest: let the bare arm begin just inside the sleeve's mouth.
 *  Once per level, before its attributes go to the card; the views are those of movers.ts (4 values a vertex) and pos is written to.  Returns how many vertices moved. */
export function tuckArms(name: string, joints: unknown, scale: number, pos: Int16Array, col: Uint8Array, bid: Uint8Array, bwt: Uint8Array): number {
  const s = (joints as { figures: Record<string, Skeleton> }).figures[name], nv = pos.length / 4; if (!s) return 0; const skin = unit(s.skin); let n = 0;
  const of = (v: number, b: number) => { let w = 0; for (let k = 0; k < 4; k++) if (bid[v * 4 + k] === b) w += bwt[v * 4 + k]!; return w / 255; }, tint = (v: number): V => unit([(col[v * 4]! / 255) ** 2, (col[v * 4 + 1]! / 255) ** 2, (col[v * 4 + 2]! / 255) ** 2]);
  for (const i of [0, 1]) {
    const S = s.j[11 + i]!, u = unit(sub(s.j[13 + i]!, S)), at = (v: number): V => sub([pos[v * 4]! * scale, pos[v * 4 + 1]! * scale, pos[v * 4 + 2]! * scale], S), bare: number[] = [], cloth: number[] = [];
    for (let v = 0; v < nv; v++) { const w = of(v, 11 + i); if (w + of(v, 13 + i) + of(v, 1) < 0.98 || w < 0.05) continue; const p = at(v), t = dot(p, u); if (t < 0.045 || len(off(p, u)) > 0.11) continue; if (dot(tint(v), skin) > 0.996 && of(v, 1) < 0.02) bare.push(v); else if (w + of(v, 13 + i) > 0.9) cloth.push(t); }
    if (cloth.length < 5 || bare.length < 3) continue; cloth.sort((a, b) => a - b); const end = cloth[Math.floor(cloth.length * 0.9)]! - 0.016;
    for (const v of bare) { const p = at(v), t = dot(p, u); if (t >= end) continue; const q = add(mul(u, end), mul(off(p, u), 0.8)); for (let c = 0; c < 3; c++) pos[v * 4 + c] = Math.round((q[c]! + S[c]!) / scale); n++; }
  }
  return n;
}
