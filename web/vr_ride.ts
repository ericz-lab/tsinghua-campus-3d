/** What one rides on the headset page (unicycle, bicycle, on foot, in the air, guided): what the body or a stick does -> speed, way and place.  No drawing in here, so that tests can ride it without a headset.
 *  Axes of three.js: x east, y up, -z north.  Heading h: the way (sin h, 0, cos h). */
import type { Walls } from "./walls.ts";
const { sin, cos, max, min, abs, hypot, atan2, exp, PI } = Math, clamp = (v: number, a = -1, b = 1) => max(a, min(b, v)), soft = (a: number, b: number, k: number, dt: number) => a + (b - a) * (1 - exp(-k * dt));
/** 0 inside the dead zone, then straight up to 1 */
const over = (v: number, dead: number, full: number) => Math.sign(v) * clamp((abs(v) - dead) / (full - dead), 0, 1);

export type Vec = { x: number; y: number; z: number }; export type Quat = Vec & { w: number };
const turn = (q: Quat, v: Vec): Vec => { const tx = 2 * (q.y * v.z - q.z * v.y), ty = 2 * (q.z * v.x - q.x * v.z), tz = 2 * (q.x * v.y - q.y * v.x); return { x: v.x + q.w * tx + q.y * tz - q.z * ty, y: v.y + q.w * ty + q.z * tx - q.x * tz, z: v.z + q.w * tz + q.x * ty - q.y * tx }; };
/** the top of the neck: it stays where it is when the head turns to look round, the eyes do not */
export const neck = (p: Vec, q: Quat): Vec => { const o = turn(q, { x: 0, y: -0.075, z: 0.085 }); return { x: p.x + o.x, y: p.y + o.y, z: p.z + o.z }; };

/** The rider in the room, standing or sitting, face to the way: leaning forward goes, leaning back brakes, left and right steer.
 *  It is the place of the neck that counts, against where he was at first. */
export class Stance {
  /** where he stands, as the picture has it (glides to `at`), and the way of the picture in the room */
  n: Vec = { x: 0, y: 1.6, z: 0 }; a = PI; set = false; /** for the panel: right and forward, -1 .. 1 */ dot = { x: 0, y: 0 }; /** he wants to stand anew: squatted, or stepped away */ anew = false;
  private at: Vec = { x: 0, y: 1.6, z: 0 }; private sum = { x: 0, y: 0, z: 0, k: 0, t: 0 }; private going = false; private low = 0; private away = 0;
  begin() { this.sum = { x: 0, y: 0, z: 0, k: 0, t: 0 }; this.anew = this.going = false; this.low = this.away = 0; this.dot = { x: 0, y: 0 }; }
  /** the first sight of him: the way is where he looks */
  meet(p: Vec, q: Quat) { const f = turn(q, { x: 0, y: 0, z: -1 }); this.a = atan2(f.x, f.z); this.at = neck(p, q); this.n = { ...this.at }; this.set = true; }
  /** true once he has stood still for 0.7 s; where he stood is the middle from then on */
  settle(p: Vec, q: Quat, dt: number) {
    const c = neck(p, q), s = this.sum; if (s.k && hypot(c.x - s.x / s.k, c.z - s.z / s.k, c.y - s.y / s.k) > 0.025) this.sum = { x: c.x, y: c.y, z: c.z, k: 1, t: 0 }; else { s.x += c.x; s.y += c.y; s.z += c.z; s.k++; s.t += dt; } if (this.sum.t < 0.7) return false;
    const m = this.sum, f = turn(q, { x: 0, y: 0, z: -1 }), g = atan2(f.x, f.z), off = atan2(sin(g - this.a), cos(g - this.a)); this.at = { x: m.x / m.k, y: m.y / m.k, z: m.z / m.k }; if (abs(off) > 0.6) { this.a = g; this.n = { ...this.at }; } this.begin(); return true;
  }
  /** the picture follows a new standing place gently */
  follow(dt: number) { for (const k of ["x", "y", "z"] as const) this.n[k] = soft(this.n[k], this.at[k], 4, dt); }
  /** metres to the right of the way, along it, and up, from where he stood */
  local(c: Vec) { const dx = c.x - this.at.x, dz = c.z - this.at.z, s = sin(this.a), k = cos(this.a); return { side: -dx * k + dz * s, on: dx * s + dz * k, up: c.y - this.at.y }; }
  read(p: Vec, q: Quat, dt: number): Input {
    const c = neck(p, q), l = this.local(c), f = turn(q, { x: 0, y: 0, z: -1 }), nod = max(0, -f.y - 0.35) * 0.05; // looking down at the board brings the neck forward a little
    this.low = l.up < -0.3 || l.up > 0.28 ? this.low + dt : 0; this.away = hypot(l.side, l.on) > 0.42 ? this.away + dt : 0; if (this.low > 0.7 || this.away > 0.7) this.anew = true;
    if (this.away > 0 || l.up < -0.22) { this.going = false; this.dot = { x: 0, y: -1 }; return { lean: 0, crouch: 0, throttle: -0.7, held: false, stand: true, out: true }; }
    // goes from 4.5 cm on, stops again under 3: swaying does not start him, and he need not hold still
    const on = l.on - nod; this.going = on > (this.going ? 0.025 : 0.035); const go = this.going ? clamp(0.12 + 0.88 * over(on, 0.025, 0.1), 0, 1) : on < 0 ? over(on, 0.03, 0.085) : 0;
    const dead = 0.025 + 0.28 * max(0, abs(on) - 0.03), lean = over(l.side, dead, dead + 0.1); this.dot = { x: clamp(l.side / 0.125), y: clamp(on / 0.1) };
    // feet shuffle: the middle follows slowly, but only while he stands upright, never into a lean
    if (!go && !lean) { const k = 1 - exp(-dt / 6); this.at.x += (c.x - this.at.x) * k; this.at.z += (c.z - this.at.z) * k; }
    return { lean, crouch: 0, throttle: go, held: go > 0, stand: true };
  }
}
/** A stick in the air: where the fingers close is its middle, pushing forward goes, to the side steers, up and down is for flying. */
export class Stick {
  private from?: Vec; dot = { x: 0, y: 0 };
  /** `at`: the closed hand in the room, `a`: the way of the picture there */
  read(at: Vec | undefined, a: number): { lean: number; throttle: number; up: number } | undefined {
    if (!at) { this.from = undefined; return; } this.from ??= { ...at }; const dx = at.x - this.from.x, dz = at.z - this.from.z, s = sin(a), k = cos(a), side = -dx * k + dz * s, on = dx * s + dz * k, up = at.y - this.from.y;
    this.dot = { x: clamp(side / 0.08), y: clamp(on / 0.08) }; return { lean: over(side, 0.02, 0.09), throttle: over(on, 0.015, 0.08), up: over(up, 0.04, 0.12) };
  }
}
export type Input = { /** the speed stays when nothing is asked for, as on a real unicycle */ hold?: boolean; up?: number; /** he has left his place */ out?: boolean; /** right is + */ lean: number; crouch: number; throttle: number; held: boolean; /** ridden by the body: upright means stop, not roll on */ stand?: boolean };
export type Agentish = { cur?: number; x: number; y: number; z: number; dx: number; dy: number; hl: number; hw: number; heavy: boolean; ride: boolean };
export type World = { walls: Walls; /** ground levels at a point */ ground: (x: number, z: number) => { y: number[]; wet: number[] }; agents: () => readonly Agentish[]; lawn: (x: number, z: number) => boolean; /** the stretch that is modelled finely */ area: [number, number, number, number]; /** the highest thing within a few metres of a point, for flying */ roof: (x: number, z: number) => number; sky: [number, number, number, number] };
export const R = 0.27, STEP = 0.2;
/** fast: share of the chosen top speed; half: half its length; lat: sideways pull it may have, m/s2; hold: rolls on by itself */
export const KINDS = {
  euc: { name: "独轮车", fast: 1, half: 0.3, acc: 2.6, brake: 3.4, lat: 2.8, rate: 1.1, grass: 0.5, hold: true },
  bike: { name: "自行车", fast: 0.9, half: 0.55, acc: 1.8, brake: 3.2, lat: 2.4, rate: 0.9, grass: 0.5, hold: true },
  walk: { name: "步行", fast: 0.36, half: 0.12, acc: 2.4, brake: 3.5, lat: 2.4, rate: 1.1, grass: 1, hold: false },
  fly: { name: "飞行", fast: 1.2, half: 0.3, acc: 2.4, brake: 3.4, lat: 2.6, rate: 0.7, grass: 1, hold: true },
  tour: { name: "自动游览", fast: 0.6, half: 0.3, acc: 1.1, brake: 2.6, lat: 1.5, rate: 0.55, grass: 0.8, hold: false },
} as const; export type Kind = keyof typeof KINDS; export const ORDER = Object.keys(KINDS) as Kind[];
const LOW = 20, HIGH = 80;

export class Board {
  kind: Kind = "euc"; get k() { return KINDS[this.kind]; } /** the speed it rolls on with */ cruise = 0; /** height wanted in the air */ high = 26; private vy = 0; private stood = 0;
  x = 0; z = 0; y = 0; base = 0; h = PI; v = 0; w = 0; acc = 0; lean = 0; roll = 0; spin = 0; top = 15 / 3.6; /** which side is freer when something is ahead, -1 .. 1; a rider who leans himself decides alone */ help = 0; private side = 0; private ask = 0; note = ""; way = 0; blocked = 0; /** levels passed on the last 0.7 m: a kerb is ridden, a flight of steps is not */ private past: [number, number][] = []; private P = { x: 0, z: 0, d: 0 };
  constructor(public world: World) {}
  put(x: number, z: number, h: number, y = 0) { this.x = x; this.z = z; this.h = h; this.base = this.y = this.under(x, z, y, 0.5)?.y ?? y; this.v = this.w = this.acc = this.lean = this.roll = this.cruise = this.vy = 0; this.past = []; if (this.kind === "fly") this.kind = "euc"; }
  /** another way to go about, from where one is; out of the air it lands on the nearest free ground */
  change(to: Kind) {
    const was = this.kind; if (was === to) return; this.kind = to; this.cruise = 0; if (to === "fly") { this.high = 26; return; } if (was !== "fly") return; const W = this.world, [x0, z0, x1, z1] = W.area;
    for (let i = 0; i < 900; i++) { const q = i * 0.09, x = clamp(this.x + q * cos(i * 2.4), x0 + 1, x1 - 1), z = clamp(this.z + q * sin(i * 2.4), z0 + 1, z1 - 1), u = this.under(x, z, 0, 0.3); if (!u || u.wet || W.walls.touch(x, z, 0.6, x, z, 0.26, 1.8, this.P) || W.walls.inside(x, z, 0.3, 1.8)) continue; this.put(x, z, this.h, u.y); return; }
    this.put(-0.3, 311.5, PI, 0);
  }
  /** would level y be the second step of a flight? */
  private steps(y: number, way = this.way) { for (const [w, h] of this.past) if (way - w < 0.7 && abs(y - h) > 0.24) return true; return false; }
  /** the highest level a wheel gets onto from `from` */
  under(x: number, z: number, from: number, step = STEP) { const g = this.world.ground(x, z); let y = -99, wet = false; for (let i = 0; i < g.y.length; i++) if (g.y[i]! <= from + step && g.y[i]! > y) { y = g.y[i]!; wet = !!g.wet[i]; } return y > -90 ? { y, wet } : undefined; }
  /** metres of free way ahead, up to `reach`: walls and trees, water, edges, people */
  free(reach: number, off = 0) {
    const bend = off || this.v < 0.6 ? 0 : clamp(this.w / this.v, -0.35, 0.35) / 2; let s = sin(this.h + off), k = cos(this.h + off); const W = this.world, f = this.base; let d = reach, g0 = f; const lev: [number, number][] = [...this.past, [this.way, f]];
    for (let t = 0.35; t <= d; t += 0.35) { if (bend) { s = sin(this.h - bend * t); k = cos(this.h - bend * t); } const X = this.x + s * t, Z = this.z + k * t; if (W.walls.touch(X, Z, R * 0.92, X, Z, f + 0.26, f + 1.7, this.P)) { d = max(0, t - this.k.half - this.P.d); break; } const u = this.under(X, Z, g0); if (!u) continue; if (u.wet || u.y < g0 - 0.5 || lev.some(([w, h]) => this.way + t - w < 0.8 && abs(u.y - h) > 0.24)) { d = max(0, t - 0.75); break; } g0 = u.y; lev.push([this.way + t, g0]); }
    for (const g of W.agents()) for (const ahead of this.v > 1 && (g.cur ?? 0) > 0.2 ? [0, 0.5, 1] : [0]) { // where somebody is, and where he will be when the board gets there
      const far = ahead * (g.cur ?? 0) * min(1.6, hypot(g.x - this.x, -g.y - this.z) / max(this.v, 1)), ex = g.x + g.dx * far - this.x, ez = -(g.y + g.dy * far) - this.z, on = ex * s + ez * k; if (on < 0.1 || on > d + 1 || abs(g.z - f) > 1.5) continue; const c = abs(g.dx * s - g.dy * k), half = g.hl * c + g.hw * (1 - c), wide = g.hw * c + g.hl * (1 - c); if (abs(ex * k - ez * s) < wide + R + 0.12) d = min(d, max(0, on - half - this.k.half - 0.45)); }
    return d;
  }
  update(dt: number, i: Input) {
    dt = min(dt, 0.05); if (this.kind === "fly") return this.fly(dt, i); const K = this.k, W = this.world, [x0, z0, x1, z1] = W.area, grass = W.lawn(this.x, this.z), full = this.top * K.fast * (1 + 0.15 * i.crouch) * (grass ? K.grass : 1), most = max(min(full, 3.2), full * (1 - 0.5 * abs(this.lean))); // slower through a bend this.note = grass ? "草地上慢一点" : "";
    // ---------- speed: the body (or a key) says how fast, the motor starts and ends softly
    const aim = clamp((most * (i.stand ? i.throttle : 0.25 + 0.75 * i.throttle) - this.v) / 0.8), want = i.throttle > 0 ? aim * (!i.stand ? i.throttle * 1.7 : aim > 0 ? 0.6 + i.throttle : 1.2) : i.throttle < 0 ? i.throttle * K.brake : i.stand ? -1.4 * clamp(this.v / 0.5, 0.25, 1) : -(0.12 + 0.012 * this.v * this.v); let a = i.hold && K.hold ? this.rolls(i.throttle, most, dt) : want; if (this.v > most) a = min(a, -1.4 - 0.4 * (this.v - most));
    const reach = (this.v * this.v) / (2 * 2.2) + 0.9, d = this.v > 0.05 || i.throttle > 0 ? this.free(reach + 0.8) : 99, may = Math.sqrt(2 * 2.2 * max(0, d - 0.25)); if (this.v > may) { a = min(a, -min(6, (this.v - may) / max(dt, 0.02))); if (d < 1) this.note = "前面有东西，左右绕开"; }
    this.acc = soft(this.acc, a, a < this.acc && a < -1 ? 14 : 5, dt); this.v = max(0, min(this.v + this.acc * dt, max(this.v, d < 0.3 ? 0 : 99))); if (this.v < 0.03 && i.throttle <= 0) this.v = 0; if (!this.v) this.acc = max(0, this.acc);
    // ---------- way: leaning steers; never more sideways pull than a body likes, and on the spot the board is pivoted while the hand holds on
    if ((this.ask -= dt) <= 0) { this.ask = 0.1; const far = clamp(this.v * 1.3, 5, 12), on = i.throttle > 0 || this.v > 0.4 ? this.free(far) : far; if (on > far - 0.3) this.side = 0; else { let best = on + 0.4, to = this.side; for (const o of [0.22, 0.45, 0.75, 1.15, 1.6]) for (const g of this.side < 0 ? [-1, 1] : [1, -1]) { const q = this.free(far, -o * g) - o * 0.9 + (g === Math.sign(this.side) ? 0.7 : 0); if (q > best) { best = q; to = g * clamp(o * 1.9, 0.3, 1); } } this.side = to; } }
    this.help = soft(this.help, abs(i.lean) > 0.25 ? 0 : this.side, 5, dt); this.lean = soft(this.lean, clamp(i.lean + this.help), 9, dt); const v = this.v, rate = min(K.rate, v * 0.5, K.lat / max(v, 0.1)); const w = v > 0.35 ? this.lean * rate : i.held || abs(i.lean) > 0.7 ? this.lean * 0.6 : 0; this.w = soft(this.w, w, 8, dt); this.h -= this.w * dt; this.roll = soft(this.roll, clamp(this.lean * 0.16, -0.16, 0.16), 8, dt);
    // ---------- step
    const px = this.x, pz = this.z, s = sin(this.h), k = cos(this.h); this.x += s * v * dt; this.z += k * v * dt;
    for (const g of W.agents()) { if (g.hl > 0.6 || abs(g.z - this.base) > 1) continue; const ex = this.x - g.x, ez = this.z + g.y, q = hypot(ex, ez), r = 0.3 + R; if (q < r && q > 1e-3) { this.x += (ex / q) * (r - q); this.z += (ez / q) * (r - q); this.v = min(this.v, max(1, this.v - 6 * dt)); } } // brushing past somebody: aside, never through
    for (let n = 0; n < 4; n++) { let hit = false; for (const o of [this.k.half, 0, -this.k.half]) { const X = this.x + s * o, Z = this.z + k * o; if (W.walls.touch(X, Z, R, px + s * o, pz + k * o, this.base + 0.26, this.base + 1.7, this.P)) { this.x += this.P.x * this.P.d; this.z += this.P.z * this.P.d; hit = true; } } if (!hit) break; }
    if (this.x < x0 || this.x > x1 || this.z < z0 || this.z > z1) { this.x = clamp(this.x, x0, x1); this.z = clamp(this.z, z0, z1); this.note = "试玩范围到这里，转回去吧"; }
    const u = this.under(this.x, this.z, this.base); if (u?.wet || (u && (u.y < this.base - 0.5 || this.steps(u.y))) || W.walls.touch(this.x, this.z, R * 0.6, this.x, this.z, this.base + 0.26, this.base + 1.7, this.P)) { this.x = px; this.z = pz; this.v = 0; } else if (u) { this.base = u.y; if (!this.past.length || this.way - this.past.at(-1)![0] > 0.03) this.past.push([this.way, u.y]); while (this.past.length && this.way - this.past[0]![0] > 0.8) this.past.shift(); }
    const gone = hypot(this.x - px, this.z - pz); if (v > 0.2 && gone < v * dt * 0.5) this.v = min(this.v, gone / dt + 0.3); this.blocked = v > 0.1 && gone < v * dt * 0.3 ? this.blocked + dt : 0; this.way += gone; this.spin += gone / 0.0265;
    this.y = soft(this.y, this.base, 9, dt); // a kerb is a small slope for the eyes
  }
  /** speed as on a real unicycle: forward is faster, back is slower, and in between it rolls on */
  private rolls(t: number, most: number, dt: number) {
    if (t) { this.cruise = this.v; this.stood = 0; return t > 0 ? this.k.acc * (0.25 + 0.75 * t) * clamp((most - this.v) / 0.8, 0, 1) : t * this.k.brake; }
    this.stood = this.v < 0.3 ? this.stood + dt : 0; if (this.stood > 1.2 || this.cruise < 0.5) this.cruise = 0; const to = min(this.cruise, most); return this.cruise ? clamp((to - this.v) * 1.4, -1.2, 1) : -0.7;
  }
  /** in the air: over whatever stands there, never through it */
  private fly(dt: number, i: Input) {
    const K = this.k, W = this.world, [x0, z0, x1, z1] = W.sky, full = this.top * K.fast, most = full * (1 - 0.4 * abs(this.lean)); this.note = "";
    let a = i.hold ? this.rolls(i.throttle, most, dt) : i.throttle > 0 ? clamp((most * i.throttle - this.v) / 0.8) * K.acc : i.throttle < 0 ? i.throttle * K.brake : -1.4 * clamp(this.v / 0.5, 0.25, 1); if (this.v > most) a = min(a, -1.4);
    this.high = clamp(this.high + (i.up ?? 0) * 7 * dt, LOW, HIGH); let need = 0, soon = 0; for (let t = 0; t <= 4; t += 0.25) { const b = -this.w * t * 0.5, q = W.roof(this.x + sin(this.h + b) * (this.v * t + 1), this.z + cos(this.h + b) * (this.v * t + 1)) + 4; need = max(need, q); if (t <= 1.5) soon = max(soon, q); } const to = max(this.high, need);
    if (soon > this.base + 0.5) a = min(a, -K.brake * clamp((soon - this.base) / 4, 0.3, 1.6)); // not high enough yet: wait for it
    this.acc = soft(this.acc, a, 6, dt); this.v = max(0, this.v + this.acc * dt); if (this.v < 0.03 && i.throttle <= 0) this.v = 0; if (!this.v) this.acc = max(0, this.acc);
    this.vy = soft(this.vy, clamp((to - this.base) * 0.9, -3.5, 7), 3, dt); this.base = max(this.base + this.vy * dt, 0); this.y = this.base;
    this.lean = soft(this.lean, clamp(i.lean), 6, dt); const v = this.v, w = v > 0.35 ? this.lean * min(K.rate, v * 0.5, K.lat / max(v, 0.1)) : this.lean * 0.6; this.w = soft(this.w, w, 6, dt); this.h -= this.w * dt; this.roll = soft(this.roll, this.lean * 0.14, 6, dt); this.help = 0;
    const px = this.x, pz = this.z; let nx = px + sin(this.h) * v * dt, nz = pz + cos(this.h) * v * dt; if (W.roof(nx, nz) + 1.5 > this.base && W.roof(nx, nz) > W.roof(px, pz) - 0.5) { nx = px; nz = pz; this.v = min(this.v, 0.5); }
    this.x = clamp(nx, x0, x1); this.z = clamp(nz, z0, z1); if (this.x !== nx || this.z !== nz) { this.note = "飞到边上了，转回去吧"; this.v = min(this.v, 2); } this.way += hypot(this.x - px, this.z - pz);
  }
  /** how much of the view is closed against dizziness, 0..1 */
  get strain() { return clamp(abs(this.w) / 0.75 + max(0, abs(this.acc) - 0.7) * 0.22 + max(0, this.v - 3) * 0.035, 0, 1); }
}

/** The way for those who only want to look: from 二校门 along the lawn to 大礼堂 and back, over and over. */
const WAY: [number, number][] = [[0.8, 295], [0, 240], [-3, 205], [-21, 186], [-22.5, 150], [-25, 100], [-28, 66], [-22, 50], [0, 44]];
export class Guide {
  private n = 0; private d = 1; private rest = 0; private stuck = 0; stop = false;
  constructor(private b: Board) {}
  begin() { const b = this.b; let m = 1e9; WAY.forEach(([x, z], i) => { const q = hypot(x - b.x, z - b.z); if (q < m) { m = q; this.n = i; } }); this.stop = false; this.d = this.n === WAY.length - 1 ? -1 : 1; this.stuck = this.rest = 0; if (m > 14) { const [x, z] = WAY[this.n]!, [tx, tz] = WAY[this.n + this.d]!; b.put(x, z, atan2(tx - x, tz - z), 0); } }
  read(asked: number, dt: number): Input {
    const b = this.b; if (asked < -0.3) this.stop = true; else if (asked > 0.2) this.stop = false; if (this.stop) return { lean: 0, crouch: 0, throttle: -0.6, held: false, stand: true };
    let [x, z] = WAY[this.n]!; if (hypot(x - b.x, z - b.z) < 3.5) { if (!WAY[this.n + this.d]) this.d = -this.d; this.n += this.d; [x, z] = WAY[this.n]!; }
    let o = atan2(x - b.x, z - b.z) - b.h; o = atan2(sin(o), cos(o)); this.stuck = b.v < 0.15 ? this.stuck + dt : 0; if (this.stuck > 1.5) { this.rest = 3; this.stuck = 0; } this.rest -= dt;
    const lean = this.rest > 0 || abs(o) < 0.05 ? 0 : clamp(-o * 1.5); return { lean, crouch: 0, throttle: abs(o) > 1.2 ? 0.2 : 1 - 0.5 * abs(lean), held: true, stand: true };
  }
}
