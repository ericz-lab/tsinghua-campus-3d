/** The player: walks, skates, rides a bicycle or a skateboard through the campus, seen from the eyes or from outside.  Movement, collisions, keys, camera; the poses are in moves.ts, the figure in figure.ts. */
import * as THREE from "three";
import type { CSM } from "three/addons/csm/CSM.js";
import { Figure, type Pose, Q4, Rig, TAU, V3, about, clamp, cos, damp, ease, lerp, loadPack, mix, pose, rad, rot, sin } from "./figure.ts";
import type { Push, Walls } from "./walls.ts";
import { CUP, type Ctx, type Mode, MODES, type ModeName, type Spots, type Trick, drag as footBrake, strideLength } from "./moves.ts";

type Rows = Record<string, number[][]>;
type World = { trees: { k: string; x: number; y: number; s: number }[]; props: Rows; lawn: { o: number[][]; h: number[][][] }[] };
type Mover = { x: number; y: number; z?: number; dx: number; dy: number; hl: number; hw: number; heavy: boolean; ride?: boolean };
/** the player as the others see it: a circle swept over +-hl along the heading; x east, y north, z height of the feet */
export type Body = { x: number; y: number; z: number; dx: number; dy: number; hl: number; r: number; v: number };
export type PlayOptions = { scene: THREE.Scene; csm: CSM; camera: THREE.PerspectiveCamera; dom: HTMLElement; base: string; world: World; blocked: (x: number, z: number) => boolean; inside: (p: number[][], x: number, y: number) => boolean; agents: () => readonly Mover[]; uSun: { value: THREE.Vector3 }; uDark: { value: number }; floor: { step(x: number, z: number): void; at(x: number, z: number): { y: number[]; wet: number[] } }; hint: (s: string) => void; onExit: () => void; onMode: (m: ModeName) => void; /** indoors: walking only */ footOnly?: boolean; /** outlines of the real geometry; without them `blocked` and the floor levels stop the player */ walls?: Walls };

export function player(o: PlayOptions) {
  const at = new V3(), keys = new Set<string>(), people = new Map<string, Figure>(), gears = new Map<string, Rig>(); let fig: Figure | undefined, gear: Rig | undefined, who = "m", mode: ModeName = "foot", M: Mode = MODES.foot, on = false, full = false, base = 0, seen = 0, h = 0, v = 0, turn = 0, y = 0, vy = 0, charge = -1, air = "", airT = 0, airLen = 1, airTurn = 0, airFrom = 0, back = false, trick = "", tt = 0, way = 0, phase = 0, effort = 0, lean = 0, tilt = 0, squash = 0, sv = 0, clock = 0, spinV = 0, wantGrass = 0, bar = 0, crank = 0, wheel = 0, mh = 0;
  type Live = (c: Ctx) => Pose; let from: Pose = pose(), k = 1, last = pose(), state = "", now: Live | null = null, before: Live | null = null, tb = 0, lx = 0, ly = 0, idle = 0, camH = 0, dist = 3.5, drag: { x: number; y: number; id: number } | null = null, stick = { x: 0, y: 0 }, steer = 0, ghost = false; const eye = new V3(), cam = new V3(), aimAt = new V3(), v0 = () => new V3();
  const spots: Spots = { saddle: v0(), gripL: v0(), gripR: v0(), pedalL: v0(), pedalR: v0(), deck: 0.1, half: 0.4, stand: 0.95 };

  // ---------- what stands in the way ----------
  const CELL = 4, grid = new Map<string, number[][]>(), put = (x: number, z: number, r: number, top: number) => { for (let i = Math.floor((x - r) / CELL); i <= Math.floor((x + r) / CELL); i++) for (let j = Math.floor((z - r) / CELL); j <= Math.floor((z + r) / CELL); j++) { const q = `${i}|${j}`; (grid.get(q) ?? grid.set(q, []).get(q)!).push([x, z, r, top]); } };
  const wl = o.walls; if (!wl) for (const t of o.world.trees) if (!/^(lotus|reed|rose)/.test(t.k)) { const low = /^(hedge|shrub)/.test(t.k); put(t.x, -t.y, low ? 0.38 : /^(lilac|redbud|forsythia|bamboo)/.test(t.k) ? 0.5 : 0.24, low ? 0.6 : 9); }
  if (!wl) for (const [n, L] of Object.entries(o.world.props)) {
    if (/^(person_walk|rider|jog|push_bike|bridge|rail|seat_gift_rail|mon_plate|lamp_ground|flowerbed|pavilion|pergola)/.test(n)) continue; const big = /^(car_|ev_|campus_bus|truck)/.test(n), r = /^(lamp|bannerpole|sign|camera|flagpole|chain)/.test(n) ? 0.12 : /^(bin|bollard|person|sit|bike)/.test(n) ? 0.28 : /^mon_/.test(n) ? 0.9 : 0.45;
    for (const t of L) { if (Math.abs(t[2] ?? 0) > 1) continue; if (big) { const a = rad(t[3]!); for (const q of [-1.4, 0, 1.4]) put(t[0]! + sin(a) * q, -t[1]! + cos(a) * q, 0.85, 1.4); } else put(t[0]!, -t[1]!, r * (n.startsWith("mon_") ? 1 : 1), /^bollard|^seat|^sit/.test(n) ? 0.8 : 9); }
  }
  type Poly = { o: number[][]; h: number[][][] }; const area = (L: Poly[]) => { const g = new Map<string, Poly[]>(); for (const p of L) { const X = p.o.map((q) => q[0]!), Y = p.o.map((q) => q[1]!); for (let i = Math.floor(Math.min(...X) / 50); i <= Math.floor(Math.max(...X) / 50); i++) for (let j = Math.floor(Math.min(...Y) / 50); j <= Math.floor(Math.max(...Y) / 50); j++) { const q = `${i}|${j}`; (g.get(q) ?? g.set(q, []).get(q)!).push(p); } } return (x: number, z: number) => (g.get(`${Math.floor(x / 50)}|${Math.floor(-z / 50)}`) ?? []).some((p) => o.inside(p.o, x, -z) && !p.h.some((q) => o.inside(q, x, -z))); };
  const lawn = area(o.world.lawn);
  /** the level a foot at height `y` stands on, whether it is water, and whether something is in the way at knee to chest height */
  const under = (x: number, z: number, from: number, step = 0.24) => { const q = o.floor.at(x, z); let y = -99, wet = false, wall = false; for (let i = 0; i < q.y.length; i++) { const v = q.y[i]!; if (v <= from + step) { if (v > y) { y = v; wet = !!q.wet[i]; } } else if (v < from + 1.5) wall = true; } return { y: q.y.length && y > -90 ? y : q.y.length ? from : base, wet, wall, none: !q.y.length }; };
  const R0 = 0.24, hit = (x: number, z: number, up: number) => {
    if (wl) { const f = base + up; near(x, z, 1, f); return bump(x, z, 0.3, x, z, f) || under(x, z, f).wet; }
    if (o.blocked(x, z)) return true; const u = under(x, z, base + up); if (u.wet || u.wall || base + up - u.y > 1.35) return true; for (const q of grid.get(`${Math.floor(x / CELL)}|${Math.floor(z / CELL)}`) ?? []) if (up < q[3]! && (x - q[0]!) ** 2 + (z - q[1]!) ** 2 < (q[2]! + R0) ** 2) return true;
    if (up < 1.2) for (const g of o.agents()) if (g.heavy) { const ex = x - g.x, ey = -z - g.y; if (Math.abs(ex * g.dx + ey * g.dy) < g.hl + R0 && Math.abs(ey * g.dx - ex * g.dy) < g.hw + R0) return true; } return false;
  };

  // ---------- the body among walls and people ----------
  /** circles along the heading and their radius: a rider is as long as the bicycle */
  const LONG: Record<ModeName, [number[], number]> = { foot: [[0], 0.26], skates: [[0], 0.3], board: [[0, 0.3, -0.3], 0.26], bike: [[0, 0.6, -0.6], 0.27] }, WALK_R = 0.28, RIDE_L = 0.6, SUB = 0.05;
  const push: Push = { x: 0, z: 0, d: 0 }, P = { x: 0, z: 0, nx: 0, nz: 0, d: 0, who: false }; let close: { g: Mover; r: number }[] = [], body0 = 0, still = false, slack: number[] = [0, 0, 0], /** ends of the bicycle that hang over an edge it has just come down from: they follow, nothing throws them out */ over = [false, false, false], met = false;
  /** people, bicycles and cars within reach on this level */
  const near = (x: number, z: number, reach: number, f: number) => { close = []; for (const g of o.agents()) if (Math.abs(g.x - x) < reach + g.hl + 1 && Math.abs(-z - g.y) < reach + g.hl + 1 && f < (g.z ?? 0) + (g.heavy ? 1.4 : 1.6) && f > (g.z ?? 0) - 1.6) close.push({ g, r: 0 }); };
  /** distance from a point to somebody's outline (negative inside), and the way out */
  const gap = (g: Mover, x: number, z: number, out: Push) => {
    const ex = x - g.x, ey = -z - g.y, a = ex * g.dx + ey * g.dy, s = ey * g.dx - ex * g.dy; let ux: number, uy: number, d: number;   // a along, s to the left
    if (g.heavy) { const A = Math.abs(a) - g.hl, S = Math.abs(s) - g.hw, sa = Math.sign(a) || 1, ss = Math.sign(s) || 1; if (A > 0 && S > 0) { d = Math.hypot(A, S); ux = (sa * A) / d; uy = (ss * S) / d; } else if (A > S) { d = A; ux = sa; uy = 0; } else { d = S; ux = 0; uy = ss; } }
    else { const l = g.ride ? RIDE_L : 0, q = a - clamp(a, -l, l), n = Math.hypot(q, s); d = n - WALK_R; if (n > 1e-4) { ux = q / n; uy = s / n; } else { ux = 0; uy = 1; } }
    out.d = d; out.x = ux * g.dx - uy * g.dy; out.z = -(ux * g.dy + uy * g.dx); return d;
  };
  const other: Push = { x: 0, z: 0, d: 0 };
  /** the deepest thing a circle is in, coming from (rx, rz), with the feet at f: the way out in `push` */
  function bump(x: number, z: number, r: number, rx: number, rz: number, f: number) {
    met = false; wl!.touch(x, z, r, rx, rz, f + 0.24, f + 1.6, push); for (const q of close) { const d = r - q.r - gap(q.g, x, z, other); if (d > push.d) { push.d = d; push.x = other.x; push.z = other.z; met = true; } } return push.d > 0;
  }
  /** moves the body out of everything it would be in at (x, z); false when there is no room there */
  function fits(x: number, z: number, rx: number, rz: number, a: number, f: number) {
    const [L, r] = LONG[mode], s = sin(a), c = cos(a); P.x = x; P.z = z; P.d = 0; for (let n = 0; n < 9; n++) {
      let any = false; for (let i = 0; i < L.length; i++) { const l = L[i]!, q = Math.max(0.06, r - slack[i]!); if (over[i] || !bump(P.x + s * l, P.z + c * l, q, l ? P.x : rx, l ? P.z : rz, f) || push.d < 1e-4) continue; if (n === 8) return push.d < 0.012; any = true; if (push.d > P.d) { P.d = push.d; P.nx = push.x; P.nz = push.z; P.who = met; } P.x += push.x * (push.d + 5e-4); P.z += push.z * (push.d + 5e-4); } if (!any) return true; }
    return false;
  }
  /** One frame of travel along `way` in steps shorter than any wall is thick.  What the body is in already (somebody walked up, the bicycle turned round, a landing) lets go of it slowly instead of throwing it out.
   *  Returns the length really covered; what was met is left in `struck`. */
  /** What one slides along.  The push towards it comes back over half a second after the last touch: a body that turns lets go for single frames, and going back in at once would make it shiver */
  const HOLD = 0.6, grip = { nx: 0, nz: 0, t: 0, /** how fast the wheels turn along a wall, rad/s: with inertia, or they shiver between the two walls of a corner */ w: 0 }, held = () => { const k = clamp(grip.t / HOLD, 0, 1); return k * k * (3 - 2 * k); };
  const struck = { nx: 0, nz: 0, on: false, who: false };
  let went = [0, 0];
  function travel(dt: number, step: number, dir: number, a: number) {
    const f = base + y, [L, r] = LONG[mode], s = sin(a), c = cos(a), let_ = (air ? 5 : 1.4) * dt + Math.abs(Math.atan2(sin(a - body0), cos(a - body0))) * 0.6; body0 = a; near(at.x, at.z, step + 1.2, f); slack = [0, 0, 0]; let ox = 0, oz = 0;
    for (let i = 0; i < L.length; i++) { const l = L[i]!, x = at.x + s * l, z = at.z + c * l; wl!.touch(x, z, r, at.x, at.z, f + 0.24, f + 1.6, push); slack[i] = Math.max(0, push.d - let_); over[i] = l !== 0 && push.d > r + 0.02 && slack[i]! > 0; if (over[i]) { const e = Math.min(let_, push.d); ox += push.x * e; oz += push.z * e; } }
    for (const q of close) { let d = 0; for (const l of L) d = Math.max(d, r - gap(q.g, at.x + s * l, at.z + c * l, other)); q.r = Math.min(r + WALK_R - 0.05, Math.max(0, d - let_)); }
    const x0 = at.x, z0 = at.z, dx = sin(dir), dz = cos(dir), n = Math.max(1, Math.ceil(step / SUB)); struck.on = false; if ((ox || oz) && fits(at.x + ox, at.z + oz, at.x, at.z, a, f)) { at.x = P.x; at.z = P.z; } for (let k = 0; k < n; k++) { const ok = fits(at.x + (dx * step) / n, at.z + (dz * step) / n, at.x, at.z, a, f); if (P.d > 1e-3) { struck.on = true; struck.nx = P.nx; struck.nz = P.nz; struck.who = P.who; } if (!ok || under(P.x, P.z, f).wet) { struck.on = true; if (P.d <= 1e-3) { struck.nx = -dx; struck.nz = -dz; struck.who = false; } break; } at.x = P.x; at.z = P.z; }
    const g = Math.hypot(at.x - x0, at.z - z0), mx = at.x - x0, mz = at.z - z0, back = mx * went[0]! + mz * went[1]! < -0.3 * g * Math.hypot(went[0]!, went[1]!) && g < 0.012; went = [mx, mz];   // to and fro by millimetres between two things: not a step at all
    if (struck.on && back && !air && !slack.some((q) => q > 0) && !close.some((q) => q.r > 0)) { at.x = x0; at.z = z0; return 0; }
    if (struck.on && g < (still ? 0.3 : 0.13) * dt && g < (still ? 0.6 : 0.4) * step && !air && !slack.some((q) => q > 0) && !close.some((q) => q.r > 0)) { at.x = x0; at.z = z0; still = true; return 0; }   // wedged in: stands still instead of trembling between two things
    still = false; return g;
  }
  /** How fast one may still go towards what is ahead: a rider sees it and brakes hard at the last moment instead of running into it */
  function brakeFor(dir: number, speed: number) {
    const dx = sin(dir), dz = cos(dir), [L, r] = LONG[mode], nose = Math.max(...L) + r, f = base + y, reach = (speed * speed) / 26 + 0.4; let top = 99; near(at.x + (dx * reach) / 2, at.z + (dz * reach) / 2, reach / 2 + 1.5, f);
    for (const { g } of close) { const ex = g.x - at.x, ez = -g.y - at.z, a = ex * dx + ez * dz, s = Math.abs(ex * dz - ez * dx), dot = g.dx * dx - g.dy * dz, half = g.heavy || g.ride ? Math.abs(dot) * g.hl + (1 - Math.abs(dot)) * g.hw : WALK_R, wide = g.heavy || g.ride ? Math.abs(dot) * g.hw + (1 - Math.abs(dot)) * g.hl : WALK_R; if (a < 0 || s > wide + r - 0.04) continue; top = Math.min(top, Math.max(0, dot * ((g as { cur?: number }).cur ?? 0)) + Math.sqrt(26 * Math.max(0, a - half - nose - 0.12))); }
    const h1 = f + 0.9, k = wl!.sight(at.x, h1, at.z, at.x + dx * (reach + nose), h1, at.z + dz * (reach + nose), 0); if (k < 1) { wl!.touch(at.x + dx * (reach + nose) * k, at.z + dz * (reach + nose) * k, 0.12, at.x, at.z, h1, h1 + 0.1, push); if (push.x * dx + push.z * dz < -0.8) top = Math.min(top, Math.sqrt(32 * Math.max(0, k * (reach + nose) - nose))); }
    return top;
  }

  // ---------- slalom cups ----------
  const cone = new THREE.LatheGeometry([[0.004, 0.078], [0.012, 0.076], [0.03, 0.012], [0.037, 0.01], [0.037, 0]].map((q) => new THREE.Vector2(q[0], q[1])), 18), cm = new THREE.MeshStandardMaterial({ roughness: 0.5, side: THREE.DoubleSide }); o.csm.setupMaterial(cm); const cups = new THREE.InstancedMesh(cone, cm, 20); cups.count = 0; cups.frustumCulled = false; cups.receiveShadow = true; o.scene.add(cups); let line: { x: number; z: number; h: number; n: number } | null = null;
  function layCups() {
    if (line && Math.hypot(line.x - at.x, line.z - at.z) < 30) { line = null; cups.count = 0; chips(); return; } const x0 = at.x + sin(h) * 5, z0 = at.z + cos(h) * 5; let n = 0; const M = new THREE.Matrix4(), c = [new THREE.Color(0xf26a1b), new THREE.Color(0xf4f1ea)];
    while (n < 20 && !hit(x0 + sin(h) * CUP * n, z0 + cos(h) * CUP * n, 0)) { cups.setMatrixAt(n, M.makeTranslation(x0 + sin(h) * CUP * n, under(x0 + sin(h) * CUP * n, z0 + cos(h) * CUP * n, base).y + 0.004, z0 + cos(h) * CUP * n)); cups.setColorAt(n, c[n % 2]!); n++; }
    if (n < 6) { o.hint("前面放不下一排桩，换个开阔的地方"); return; } line = { x: x0, z: z0, h, n }; cups.count = n; cups.instanceMatrix.needsUpdate = true; if (cups.instanceColor) cups.instanceColor.needsUpdate = true; o.hint("桩摆好了，轮滑按 1、2、3 绕桩"); chips();
  }

  // ---------- keys ----------
  const go = (n: string, f: Live) => { if (state !== n) { state = n; before = k >= 1 ? now : null; tb = tt; from = last; k = 0; tt = 0; } now = f; };
  const settle = () => { turn = ((turn % TAU) + TAU) % TAU; if (turn > Math.PI * 1.2) turn -= TAU; }, spinning = () => !!M.tricks[trick]?.spin;
  function start(n: string) {
    const T = M.tricks[n]!; if (air || charge >= 0) return; if (trick === n) { if (T.spin) settle(); trick = ""; chips(); return; } if (T.min && v < T.min) { o.hint(`先${mode === "bike" ? "骑" : "滑"}起来，再做${T.name}`); return; }
    if (spinning()) settle(); trick = n; tt = 0; if (state === n) state = ""; if (T.spin) spinV = 0; chips();
  }
  function jump(kind: string, spin = 0) { if (air) { if (kind !== "jump" || spin) { air = kind; if (spin) { airFrom = turn; airTurn = spin; airT = 0; airLen = Math.max(0.2, (vy + Math.sqrt(Math.max(0, vy * vy + 19.6 * y))) / 9.8); } } return; } if (spinning()) settle(); trick = ""; const c = clamp(charge >= 0 ? charge : 0.35, 0, 1); charge = -1; vy = lerp(M.jump[0], M.jump[1], c) + (kind === "jump" ? 0 : 0.55); air = kind; airT = 0; airLen = (2 * vy) / 9.8; airFrom = turn; airTurn = spin; y = 0.001; chips(); }
  let sound: AudioContext | undefined;
  function bell() { sound ??= new AudioContext(); const t = sound.currentTime; for (const d of [0, 0.16]) for (const [f, g] of [[2350, 0.09], [3525, 0.05], [5640, 0.02]] as const) { const q = sound.createOscillator(), a = sound.createGain(); q.frequency.value = f; a.gain.setValueAtTime(0, t + d); a.gain.linearRampToValueAtTime(g, t + d + 0.004); a.gain.exponentialRampToValueAtTime(0.0001, t + d + 0.7); q.connect(a).connect(sound.destination); q.start(t + d); q.stop(t + d + 0.75); } }
  const ORDER: ModeName[] = ["foot", "skates", "bike", "board"];
  function press(q: string) {
    if (q === "v") { full = !full; lx = ly = 0; camH = h; show(); chips(); o.hint(full ? "全身视角：拖动鼠标绕着看，滚轮拉远拉近" : "第一视角"); return; } if (q === "escape") { void set(false); o.onExit(); return; }
    if (q === "h") { box.classList.toggle("shut"); return; } if (q === "m") { if (!o.footOnly) void ride(ORDER[(ORDER.indexOf(mode) + 1) % 4]!); return; } if (q === "p") { void swap(); return; } if (q === " ") { if (!air && charge < 0) charge = 0; return; }
    const A = M.airKeys[q]; if (A) return jump(A[0], A[2] * TAU); if (q === "r" && mode === "bike") return bell(); if (q === "c" && mode === "skates") return layCups(); if (q === "4" && M.back) { if (air) return; back = !back; if (trick === "eagle" || trick === "slide") trick = ""; chips(); return; }
    const t = Object.keys(M.tricks).find((n) => M.tricks[n]!.key.toLowerCase() === q && n !== "tstop"); if (t) start(t);
  }
  const typing = (e: Event) => (e.target as HTMLElement).tagName === "INPUT" && (e.target as HTMLInputElement).type !== "range", name = (e: KeyboardEvent) => e.code === "Space" ? " " : /^Digit\d$/.test(e.code) ? e.code.slice(5) : /^Key[A-Z]$/.test(e.code) ? e.code.slice(3).toLowerCase() : e.key.toLowerCase();
  window.addEventListener("keydown", (e: KeyboardEvent) => { if (!on || typing(e) || e.metaKey || e.ctrlKey || e.altKey) return; const q = name(e); if (/^(w|a|s|d|arrow\w+|shift)$/.test(q)) keys.add(q); else if (/^([1-9 vqegbcfhmpr]|escape)$/.test(q)) { if (!e.repeat) press(q); } else return; e.preventDefault(); e.stopImmediatePropagation(); }, true);
  window.addEventListener("keyup", (e: KeyboardEvent) => { const q = name(e); keys.delete(q); if (on && q === " " && charge >= 0) { jump("jump"); e.preventDefault(); } }, true); addEventListener("blur", () => { keys.clear(); charge = -1; });
  o.dom.addEventListener("pointerdown", (e) => { if (on) { drag = { x: e.clientX, y: e.clientY, id: e.pointerId }; o.dom.setPointerCapture(e.pointerId); } });
  o.dom.addEventListener("pointermove", (e) => { if (!on || !drag || e.pointerId !== drag.id) return; const dx = e.clientX - drag.x, dy = e.clientY - drag.y; if (e.pointerType === "touch" && drag.y > innerHeight * 0.55) { stick = { x: clamp(dx / 60, -1, 1), y: clamp(dy / 60, -1, 1) }; return; } if (mode === "foot") camH -= dx * 0.0045; else lx -= dx * 0.0045; ly = clamp(ly + dy * 0.0035, full ? -0.25 : -1.15, full ? 1.1 : 1.3); if (!full) lx = clamp(lx, -2.6, 2.6); idle = 0; drag.x = e.clientX; drag.y = e.clientY; });
  o.dom.addEventListener("pointerup", () => { drag = null; stick = { x: 0, y: 0 }; }); o.dom.addEventListener("wheel", (e) => { if (on && full) dist = clamp(dist * (1 + e.deltaY * 0.001), 1.6, 11); }, { passive: true });

  // ---------- panel: the four ways of getting about, and every key as a button ----------
  const box = document.createElement("div"); box.id = "skate"; box.hidden = true; document.body.append(box); const meter = document.createElement("b"), rows = document.createElement("div"); meter.setAttribute("aria-label", "速度"); box.append(meter, rows);
  let btn: [HTMLButtonElement, () => boolean][] = [];
  function panel() {
    const T = M.tricks, A = M.airKeys, up = (q: string) => q.toUpperCase(), L: [string, string, string, () => boolean][] = [["V", "v", "全身 / 第一视角", () => full], ["空格", " ", "跳（按住蓄力）", () => false], ...Object.entries(A).map(([q, a]): [string, string, string, () => boolean] => [up(q), q, a[1], () => air === a[0]]), ...M.extra.map((q): [string, string, string, () => boolean] => [...q, () => (q[1] === "4" ? back : q[1] === "c" ? !!line : false)]), ...Object.entries(T).filter(([n]) => n !== "tstop").map(([n, t]): [string, string, string, () => boolean] => [t.key, t.key.toLowerCase(), t.name, () => trick === n]), ["P", "p", "换人物", () => false], ...(o.footOnly ? [] : [["M", "m", "换一种方式", () => false] as [string, string, string, () => boolean]]), ["H", "h", "收起这块面板", () => false], ["Esc", "escape", "退出", () => false]];
    btn = L.map(([kb, q, label, is]) => { const b = document.createElement("button"), i = document.createElement("kbd"); i.textContent = kb; b.append(i, label); b.onclick = () => { if (q === " ") { charge = 0.5; jump("jump"); } else press(q); b.blur(); }; return [b, is]; }); rows.replaceChildren(...btn.map((q) => q[0]));
  }
  const chips = () => { for (const [b, is] of btn) b.setAttribute("aria-pressed", String(is())); };
  function show() {
    for (const f of people.values()) if (f !== fig) f.show(false); for (const g of gears.values()) if (g !== gear) g.show(false); if (!fig) return; fig.wear(M.shoes); spots.stand = fig.stand;
    const helm = M.helmet && fig.parts.has("helmet"), wear = (n: string) => n === "helmet" ? helm : n === "hair" ? !helm : n === "hair_helmet" ? helm : n === "skates" ? M.shoes === "skates" : n === "shoes" ? M.shoes === "shoes" : true; fig.show(on && !(ghost && full), wear, (n) => !full && /^(head|hair|hair_helmet|helmet)$/.test(n)); gear?.show(on);
  }
  const light = { csm: o.csm, uSun: o.uSun, uDark: o.uDark };
  async function person(n: string) { let f = people.get(n); if (!f) { const { m, b } = await loadPack(o.base, "go_hero_" + n); f = people.get(n) ?? new Figure(o.scene, light, m, b); people.set(n, f); } return f; }
  async function thing(n: string) { let g = gears.get(n); if (!g) { const { m, b } = await loadPack(o.base, "go_" + n); g = gears.get(n) ?? new Rig(o.scene, light, m, b); gears.set(n, g); } return g; }
  async function swap() { const n = who === "m" ? "f" : "m"; try { fig = await person(n); who = n; show(); } catch (e) { console.error(e); o.hint("另一个人物没有载入成功"); } }
  /** changes the way of getting about, on the spot */
  async function ride(n: ModeName) {
    let g: Rig | undefined; try { const q = MODES[n].gear; if (q) g = await thing(q); } catch (e) { console.error(e); o.hint(`${MODES[n].name}没有载入成功`); return; }
    mode = n; M = MODES[n]; gear = g; back = false; trick = air = ""; charge = -1; y = vy = turn = lean = tilt = 0; v = Math.min(v, M.fast); state = ""; before = now = null; k = 1; last = from = M.idle(ctx()); room(); camH = full && n === "foot" ? camH + lx : h; lx = 0; panel(); show(); chips(); o.hint(M.hint); o.onMode(n);
  }

  /** a bicycle is longer than a walker: turned to where it fits, or put where it does */
  function room() { if (!wl || !on) return; const f = base + y; near(at.x, at.z, 1.5, f); slack = [0, 0, 0]; over.fill(false); for (let i = 0; i < 24; i++) { const a = h + ((i % 2 ? 1 : -1) * Math.ceil(i / 2) * TAU) / 24; if (fits(at.x, at.z, at.x, at.z, a, f) && P.d < 0.02) { h = mh = body0 = a; return; } } body0 = h; }
  /** Way out of a slot too narrow to turn or walk in (a gutter one has dropped into): the places passed last, and the climb back to one of them */
  const trail: number[][] = [], out = { t: 0, jam: 0, n: 0, a: [0, 0, 0], b: [0, 0, 0] };
  /** in how many of 12 directions one gets a metre away */
  const free = (x: number, z: number, f: number) => { let n = 0; slack = [0, 0, 0]; over.fill(false); near(x, z, 1.5, f); for (let i = 0; i < 12; i++) { const a = h + (i * TAU) / 12, dx = sin(a) * 0.15, dz = cos(a) * 0.15; let X = x, Z = z, k = 0; while (k < 8 && fits(X + dx, Z + dz, X, Z, a, f) && Math.hypot(P.x - X, P.z - Z) > 0.03) { X = P.x; Z = P.z; k++; } if (Math.hypot(X - x, Z - z) > 0.9) n++; } return n; };
  function jammed(dt: number, tries: boolean, gone: number) {
    if (air || trick) { out.jam = 0; return; } const l = trail[trail.length - 1]; if (!l || Math.hypot(l[0]! - at.x, l[1]! - at.z) > 0.5) { out.n = 0; trail.push([at.x, at.z, base]); if (trail.length > 24) trail.shift(); }
    if (!tries || gone > 0.1 * dt) { out.jam = Math.max(0, out.jam - dt * 3); return; } if ((out.jam += dt) < 0.8) return; out.jam = 0; if (free(at.x, at.z, base) > (++out.n > 2 ? 2 : 0)) return;   // at a wall or in a corner one turns round; in a gutter also after a while
    for (let i = trail.length - 1; i >= 0; i--) { const q = trail[i]!; if (Math.hypot(q[0]! - at.x, q[1]! - at.z) > 0.15 && Math.hypot(q[0]! - at.x, q[1]! - at.z) < 8 && free(q[0]!, q[1]!, q[2]!) > 5) { out.a = [at.x, at.z, base]; out.b = q; out.t = 1e-6; trail.length = i + 1; return; } }
  }
  /** puts the player somewhere: the nearest free paved spot */
  let fresh = false, level0 = 0, from0 = [0, 0]; const taken = (x: number, z: number) => hit(x, z, 0) || (!!wl && (under(x, z, base).wall || (wl.level(x, z) === undefined && wl.inside(x, z, base + 0.24, base + 1.6)))) || lawn(x, z) || (wl ? under(x, z, 0.2, 0.5).y < -0.35 : under(x, z, level0 + 0.2, 0.5).y < level0 - 0.35);
  function place(x: number, z: number, head: number, level = wl?.level(x, z) ?? 0) { at.set(x, wl ? 0 : level /* a room has floors above one another */, z); h = mh = body0 = head; grip.t = out.t = out.jam = trail.length = 0; base = seen = level0 = level; from0 = [x, z]; y = vy = v = turn = 0; air = trick = ""; settleDown(); fresh = true; camH = h; lx = ly = 0; cam.set(0, 0, 0); chips(); }
  /** the ground is only known once the tiles have been read: looked at again then */
  function settleDown() {
    if (!wl) return search(taken); at.x = from0[0]!; at.z = from0[1]!;
    /** free on one of the levels there, the nearest to the one asked for: a door may open on a terrace */
    const bad = (x: number, z: number) => { const L = o.floor.at(x, z).y.filter((q) => q > level0 - 0.35 && q < level0 + 2.4).sort((a, b) => Math.abs(a - level0) - Math.abs(b - level0)); for (const b of L.length ? L : [level0]) { if (o.floor.at(x, z).y.some((q) => q > b + 0.24 && q < b + 2.2)) continue; base = b; if (!taken(x, z)) return false; } base = level0; return true; };
    search(bad); seen = base;
  }
  function search(taken: (x: number, z: number) => boolean) { if (taken(at.x, at.z)) for (let r = 1; r < 60; r += 1) for (let a = 0; a < 24; a++) { const b = h + ((a % 2 ? 1 : -1) * Math.ceil(a / 2) * TAU) / 24, X = at.x + r * sin(b), Z = at.z + r * cos(b); if (!taken(X, Z)) { at.set(X, wl ? 0 : level0, Z); cam.set(0, 0, 0); return; } } }
  async function set(want: boolean, n: ModeName = mode, x?: number, z?: number, head?: number) {
    if (!want) { on = false; phone.visible = false; box.hidden = true; document.body.classList.remove("skating"); keys.clear(); fig?.show(false); gear?.show(false); return; }
    if (!fig) { o.hint("正在载入人物"); fig = await person(who); } if (!on) { place(x ?? 0, z ?? 0, head ?? 0); keys.clear(); } on = true; await ride(n); box.hidden = false; document.body.classList.add("skating"); o.dom.focus();
  }
  const me: Body = { x: 0, y: 0, z: 0, dx: 0, dy: 1, hl: 0, r: 0.26, v: 0 };
  const ctx = (): Ctx => ({ t: tt, s: way, v, dir: back ? -1 : 1, phase, effort, air: airT, u: air ? clamp(airT / Math.max(airLen, 0.1), 0, 1) : 0, at: spots });

  // ---------- a phone to take pictures with ----------
  const phone = new THREE.Group(); { const m = (c: number, r: number, e = 0) => { const q = new THREE.MeshStandardMaterial({ color: c, roughness: r, metalness: 0.2, emissive: e }); o.csm.setupMaterial(q); return q; }, add = (w: number, hh: number, d: number, z: number, q: THREE.Material, x = 0, yy = 0) => { const b = new THREE.Mesh(new THREE.BoxGeometry(w, hh, d), q); b.position.set(x, yy, z); phone.add(b); }; add(0.156, 0.074, 0.008, 0, m(0x2a2c33, 0.3)); add(0.15, 0.068, 0.001, -0.0045, m(0x101418, 0.12, 0x24384a)); add(0.036, 0.036, 0.003, 0.005, m(0x17181c, 0.2), 0.05, 0.012); phone.visible = false; o.scene.add(phone); }
  // ---------- bicycle and board under the figure ----------
  const gq = new Q4(), gp = new V3();
  /** sets the parts of the bicycle or board for a pose, in the figure's frame, and notes where saddle, grips and pedals are */
  function mount(p: Pose, dt: number) {
    if (!gear) return; const g = gear, I = new Q4(), bike = mode === "bike"; if (bike) {
      const ax = g.m.steerAxis ?? [0, 0.95, -0.31], ty = lerp(9, -4, clamp(v / 3, 0, 1)); g.set("frame", I, g.g("frame")); g.hang("steer", "frame", about(ax[0]!, ax[1]!, ax[2]!, bar)); const w = about(1, 0, 0, wheel); g.hang("wheelF", "steer", w); g.hang("wheelR", "frame", w); g.hang("crank", "frame", about(1, 0, 0, crank * TAU));
      for (const s of ["L", "R"]) { g.hang("pedal" + s, "crank"); g.set("pedal" + s, rot(-clamp(s === "L" ? p.lp : p.rp, -25, 25) * (p.fl + p.fr > 0.1 ? 0.6 : 0), 0, 0)); } g.hang("stand", "frame"); void ty; void dt;
    } else { const T = p.qr + (lean * 180) / Math.PI * 0; g.set("deck", I, g.g("deck")); const d = clamp((lean * 180) / Math.PI * 0.5 + T * 0.5, -9, 9), un = about(0, 0, 1, rad(d)); g.hang("truckF", "deck", un); g.hang("truckR", "deck", un); for (const [n, t] of [["wheelFL", "truckF"], ["wheelFR", "truckF"], ["wheelRL", "truckR"], ["wheelRR", "truckR"]] as const) g.hang(n, t, about(1, 0, 0, wheel)); }
    const yaw = rot(0, p.qw, 0), pit = rot(-p.qp, 0, 0), roll = rot(0, 0, -p.qr - (bike ? 0 : clamp((lean * 180) / Math.PI * 0.4, -7, 7))), piv = p.qp > 0 ? (bike ? g.g("wheelR") : g.g("wheelRL")) : bike ? g.g("wheelF") : g.g("wheelFL"), c = new V3(0, piv.y, piv.z); if (air) c.set(0, bike ? 0.5 : g.g("deck").y, 0);
    gq.copy(yaw).multiply(pit).multiply(roll); gp.copy(c).applyQuaternion(gq).negate().add(new V3(c.x, c.y, c.z).applyQuaternion(yaw)); if (p.qf) { const f = rot(0, 0, -p.qf), q = g.g("deck") ?? new V3(); gp.add(q.clone().sub(q.clone().applyQuaternion(f)).applyQuaternion(gq)); gq.multiply(f); } gp.y += p.qy - (air === "hippie" ? y : 0);
    if (bike && g.m.points) { const P = g.m.points, w = (n: string, j: string) => g.fixed(P[n]!, j).applyQuaternion(gq).add(gp); spots.saddle.copy(w("saddle", "frame")); spots.gripL.copy(w("gripL", "steer")); spots.gripR.copy(w("gripR", "steer")); spots.pedalL.copy(w("pedalTopL", "pedalL")); spots.pedalR.copy(w("pedalTopR", "pedalR")); }
    else if (!bike) spots.deck = g.g("deck").y;
  }

  function update(dt: number) {
    if (!on || !fig) return; clock += dt; tt += dt; tb += dt; const is = (...q: string[]) => q.some((n) => keys.has(n)) ? 1 : 0, onFoot = mode === "foot"; let f = clamp(is("w", "arrowup") - stick.y, -1, 1); const st0 = clamp(is("a", "arrowleft") - is("d", "arrowright") - stick.x, -1, 1), dn = is("s", "arrowdown") || f < -0.4; let st = st0, br = !onFoot && dn;
    // ---------- on foot one goes where one looks, the keys turn that way ----------
    let moving = false; if (onFoot) { const fx = st0, fz = clamp(f - is("s", "arrowdown"), -1, 1); moving = Math.hypot(fx, fz) > 0.15; if (moving) { const want = camH + Math.atan2(fx, fz); mh = want; if (full && Math.abs(fx) > 0.3 && fz >= 0) camH += fx * 0.9 * dt; } f = moving ? Math.min(1, Math.hypot(fx, fz)) : 0; st = 0; const to = full ? mh : camH, d = Math.atan2(sin(to - h), cos(to - h)); if (full ? moving : moving || Math.abs(d) > 0.6) h += d * (1 - Math.exp(-dt * (air ? 3 : 11))); if (trick && moving && M.tricks[trick]!.still) { trick = ""; chips(); } }
    steer = damp(steer, st, 7, dt); let T: Trick | undefined = M.tricks[trick]; if (T?.len && tt > T.len && state === trick) { trick = ""; T = undefined; chips(); }
    // ---------- speed and way ----------
    const grass = !onFoot && lawn(at.x, at.z) && !air, top = Math.min(T?.cap ?? 99, grass ? M.grass : is("shift") ? M.fast : back ? 3.8 : M.top); let push = 0;
    if (air) airT += dt; else if (T?.still) v = Math.max(0, v - 8 * dt); else if (T?.brake) { v = Math.max(0, v - T.brake * dt); if (v < 0.05) { trick = ""; chips(); } } else if (br) { v = Math.max(0, v - M.brake * dt); } else {
      if (f > 0.1 && !T?.drag && !T?.coast) { push = v < top ? 1 : 0.5; if (v < top * f) v = Math.min(top, v + (grass ? 1.2 : lerp(M.push, M.fastPush, clamp(v / 8, 0, 1))) * f * dt); }
      if (v > top) v = Math.max(top, v - (grass ? 5 : onFoot ? 9 : 1.8) * dt); else if (!push) v = Math.max(0, v - (M.roll + 0.011 * v * v + (T?.drag ?? 0)) * dt); if (T && mode === "skates" && !T.drag && v < 0.9 && trick !== "eagle") v = Math.min(1.6, v + 2 * dt); }
    if (T?.min && !T.brake && v < T.min * 0.45) { trick = ""; T = undefined; chips(); }
    if (grass && mode !== "bike" && v > 0.8 && clock - wantGrass > 12) { wantGrass = clock; o.hint("草地上滑不快，回到路面上再加速"); }
    const rate = air ? 0.25 : M.turn(v); let dh = steer * rate * dt * (mode === "bike" && v < 0.3 ? 0.8 : 1);
    const slalom = line && T?.line ? line : null; let along = 0, inLine = false; if (slalom) { const ex = at.x - slalom.x, ez = at.z - slalom.z, fw = ex * sin(slalom.h) + ez * cos(slalom.h), side = ex * cos(slalom.h) - ez * sin(slalom.h), dd = Math.atan2(sin(slalom.h - h), cos(slalom.h - h)); inLine = fw > -3 && fw < slalom.n * CUP && Math.abs(side) < 1.2 && Math.abs(dd) < 0.6; if (inLine) { along = fw; dh += clamp(dd - clamp(side * 1.1, -0.5, 0.5), -1, 1) * 3.2 * dt; } }
    if (!onFoot) { h += dh; mh = h; } lean = damp(lean, onFoot ? 0 : clamp((dh / Math.max(dt, 1e-3)) * v * M.lean, -0.42, 0.42), 6, dt); bar = damp(bar, v < 1 ? steer * 0.5 : clamp((dh / Math.max(dt, 1e-3)) * 1.05 / v, -0.5, 0.5), 10, dt); const step = v * dt; way += step;
    const nose = mode === "bike" ? 0.62 : 0, wall = (X: number, Z: number, a: number) => hit(X, Z, y) || (nose > 0 && o.blocked(X + sin(a) * nose, Z + cos(a) * nose));
    if (wl && !onFoot && !air && v > 2) v = Math.min(v, Math.max(brakeFor(mh, v), v - 16 * dt));
    let gone = v * dt; if (wl && out.t > 0) {   // climbing out: over the edge in a short arc
      const T0 = 0.35 + 0.15 * Math.hypot(out.b[0]! - out.a[0]!, out.b[1]! - out.a[1]!); out.t = Math.min(T0, out.t + dt); const k = ease(out.t / T0); at.x = lerp(out.a[0]!, out.b[0]!, k); at.z = lerp(out.a[1]!, out.b[1]!, k); base = lerp(out.a[2]!, out.b[2]!, Math.min(1, k * 1.6)); v = 0; gone = 0; if (out.t >= T0) { out.t = 0; base = out.b[2]!; grip.t = 0; room(); }
    } else if (wl) {
      const a0 = h + (LONG[mode][0].length > 1 ? turn + rad(last.qw ?? 0) : 0), a = airTurn && air ? a0 + clamp(Math.atan2(sin(a0 - body0), cos(a0 - body0)), -0.3, 0.3) : a0 /* where a spin will have it by the end of the frame */, back_ = br && v < 0.05 && mode === "bike" && !trick; let dir = mh, len = step; const dx = sin(mh), dz = cos(mh);
      grip.t = Math.max(0, grip.t - dt); const into = grip.t > 0 ? clamp(-(dx * grip.nx + dz * grip.nz), 0, 1) * held() : 0; if (into > 0 && !back_) { const ex = dx + grip.nx * into * 0.94, ez = dz + grip.nz * into * 0.94, e = Math.hypot(ex, ez); if (into < 0.97) { dir = Math.atan2(ex, ez); len = step * e; } }
      gone = travel(dt, back_ ? 0.7 * dt : len, back_ ? mh + Math.PI : dir, a);   // a bicycle is walked back from a wall
      jammed(dt, (step > 0 && push > 0) || !!back_, gone);
      if (struck.on) { const q = grip.t > 0 ? 0.5 : 1, nx = lerp(grip.nx, struck.nx, q), nz = lerp(grip.nz, struck.nz, q), l = Math.hypot(nx, nz) || 1; grip.nx = nx / l; grip.nz = nz / l; grip.t = HOLD; }
      if (grip.t > 0 && !back_ && step > 0 && dx * grip.nx + dz * grip.nz < 0) {
        const k = clamp(-(dx * grip.nx + dz * grip.nz), 0, 1) * held(), real = gone / Math.max(dt, 1e-3); if (onFoot) { if (struck.on) v = Math.min(v, Math.max(0.15, real * 2.5)); } else {
          if (struck.on && v * k > 2.2) sv -= Math.min(1.5, v * k * 0.28); if (struck.on) v = Math.min(v, real + 0.02); if (k > 0.02 && !air && (k < 0.9 || (push && k < 0.995))) { const to = Math.atan2(dx + grip.nx * k, dz + grip.nz * k), d = Math.atan2(sin(to - h), cos(to - h)); const most = k < 0.9 ? Math.min(4, 0.7 + v * 1.4) : 0.7; grip.w = damp(grip.w, clamp(d * 8, -most, most), 7, dt); h += clamp(grip.w * dt, -Math.abs(d), Math.abs(d)); mh = h; } else grip.w = 0; }
      }
    } else {
    if (br && v < 0.05 && nose) { const X = at.x - sin(h) * 0.7 * dt, Z = at.z - cos(h) * 0.7 * dt; if (!hit(X, Z, y)) { at.x = X; at.z = Z; } }   // a bicycle is walked back from a wall
    if (step > 0) { const dx = sin(mh) * step, dz = cos(mh) * step, free = !hit(at.x, at.z, y); if (!free || !wall(at.x + dx, at.z + dz, mh)) { at.x += dx; at.z += dz; } else { // slide along what is in the way
      let done = false; for (const a of [0.35, -0.35, 0.75, -0.75, 1.2, -1.2]) { const X = at.x + sin(mh + a) * step, Z = at.z + cos(mh + a) * step; if (!wall(X, Z, mh + a)) { at.x = X; at.z = Z; if (!onFoot) h += a * Math.min(1, dt * 9); v *= 1 - Math.min(0.9, Math.abs(a) * dt * 5); done = true; break; } } if (!done) { if (v > 2.5 && !onFoot) sv -= 1.1; v = 0; } } } }
    // ---------- the ground: kerbs and steps up are ridden, a drop of more than a kerb is flown ----------
    o.floor.step(at.x, at.z); if (fresh && o.floor.at(at.x, at.z).y.length) { fresh = false; base = seen = level0; settleDown(); } { const u = under(at.x, at.z, base + y, air ? 0.12 : 0.24); if (!u.none && !out.t) { const d = u.y - base; if (air) { base = u.y; y -= d; } else if (d < -0.26) { base = u.y; y = -d; vy = 0; air = "drop"; airT = 0; airTurn = 0; airLen = Math.sqrt(2 * y / 9.8) + 0.05; } else { if (d > 0.06 && !onFoot) { v *= 0.93; sv -= 0.35; } base = u.y; } } } seen = air ? base : Math.abs(seen - base) > 1.5 ? base : clamp(damp(seen, base, onFoot ? 12 : 16, dt), base - 0.17, base + 0.22);
    if (gear) { const L = mode === "bike" ? 0.53 : 0.24, A = under(at.x + sin(h) * L, at.z + cos(h) * L, base, 0.24), B = under(at.x - sin(h) * L, at.z - cos(h) * L, base, 0.24); tilt = damp(tilt, air || A.none || B.none || Math.abs(A.y - B.y) > 0.6 ? 0 : Math.atan2(A.y - B.y, 2 * L), 12, dt); }
    // ---------- jump ----------
    if (charge >= 0) charge = Math.min(1, charge + dt * 1.6);
    if (air) { y += vy * dt - 4.9 * dt * dt; vy -= 9.8 * dt; if (airTurn) turn = airFrom + airTurn * ease(airT / (airLen * 0.94)); if (y <= 0) { y = 0; sv = Math.max(-2.6, vy * 0.62); vy = 0; air = ""; chips(); if (airTurn) { turn = airFrom; airTurn = 0; } } }
    sv += (-150 * squash - 17 * sv) * dt; squash += sv * dt;
    // ---------- which way the body faces ----------
    if (T?.spin && !air) { spinV = tt < 3.2 ? Math.min(9.5, spinV + 14 * dt) : Math.max(2.2, spinV - 7 * dt); turn += spinV * dt; if (tt > 3.2 && spinV < 4 && Math.abs(((turn + Math.PI) % TAU) - Math.PI - (back ? Math.PI : 0)) < 0.25) { settle(); trick = ""; chips(); } } else if (!air || !airTurn) { const want = (back ? Math.PI : 0) + (T?.turn && !br ? rad(T.turn) : 0); turn = damp(turn, want, 7, dt); }
    // ---------- strides, strokes and cranks ----------
    effort = damp(effort, push * (trick && mode !== "bike" || charge >= 0 ? 0 : 1), mode === "board" ? 7 : 4, dt);
    if (onFoot) phase = (phase + (Math.min(step, gone) * (full ? 1 : Math.max(0.55, Math.abs(cos(mh - h))) * (cos(mh - h) < -0.3 ? -1 : 1))) / strideLength(v) + 1) % 1;
    else if (mode === "bike") { if (push && !air) phase = (phase + (step + 0.25 * dt) / clamp(v * 0.86, 3.4, 8)) % 1; else { const to = Math.round(phase * 2) / 2; phase = damp(phase, to, 6, dt) % 1; } crank = phase; }
    else if (mode === "board") { if (push || phase > 0.02) phase += dt * (push ? 0.72 : 1.1); if (phase >= 1) phase = push ? phase - 1 : 0; } else phase = (phase + dt * lerp(0.35, back ? 0.95 : 0.62 + 0.045 * v, effort)) % 1;
    if (gear) { const r = mode === "bike" ? gear.g("wheelR").y : gear.g("wheelRL").y; wheel = (wheel + (air ? v * 0.6 * dt : step) / Math.max(r, 0.01)) % TAU; }
    // ---------- pose ----------
    const pick = (): [string, Live] => {
      if (air) return ["air:" + air, (c) => { const q = (M.air[air || "jump"] ?? M.air.jump!)({ ...c, u: air ? clamp(airT / Math.max(airLen, 0.1), 0, 1) : 1 }); if (mode === "bike" || mode === "board") return q; return mix(q, pose({ py: -0.05, ly: 0.02, ry: 0.02, la: 45, ra: 45, lb: onFoot ? 20 : 32, rb: onFoot ? 20 : 32 }), onFoot && air === "flip" ? 0 : ease((airT - airLen * 0.72) / (airLen * 0.28))); }];
      if (charge >= 0) return ["crouch", (c) => mix(v > 0.2 ? M.ride({ ...c, effort: 0 }) : M.idle(c), M.crouch(c), 0.45 + 0.55 * Math.max(0, charge))]; if (br && v > 0.35 && !trick && M.stop) return ["stop", (c) => (back ? M.back!({ ...c, effort: 0 }) : mode === "board" ? footBrake(c) : M.tricks.tstop!.pose(c))];
      if (T) { const q = T; return [trick, (c) => q.pose(c)]; } if (v < (onFoot ? 0.06 : 0.25) && effort < 0.1) return ["stand", M.idle]; if (back) return ["back", M.back!]; return ["ride", M.ride]; };
    const [n, fn] = pick(); go(n, fn); k = Math.min(1, k + dt / (air ? 0.16 : onFoot ? 0.26 : 0.34)); let p = last; const c = { ...ctx(), s: inLine ? along : way }, soft = state === "stand" || state === "ride" ? clock : tt;
    for (let i = 0; i < (gear ? 2 : 1); i++) { mount(p, dt); c.t = soft; p = fn(c); if (k < 1) p = mix(before ? before({ ...c, t: tb }) : from, p, ease(k)); } last = { ...p };
    const D = (lean * 180) / Math.PI; if (mode === "skates") { const L = lean * cos(turn), E = D * cos(turn); p.px += Math.tan(L) * 0.8; p.pl += E * 0.85; p.sl -= E * 0.3; p.le += E * 0.8; p.re += E * 0.8; if (!trick && !air) { p.lz += L * -0.45; p.rz += L * 0.45; p.py -= Math.abs(L) * 0.25; } }
    if (mode !== "bike") { p.py += squash; p.pr -= squash * 60; } else p.sr -= squash * 70;
    if (!full && onFoot) p.hr = p.hw = 0; const gy = air ? base : seen; at.y = gy + y; fig.uFloor.value = gy; const W = at.clone(); W.y = gy + y; const face = rot((-tilt * 180) / Math.PI, ((h + turn) * 180) / Math.PI, 0); if (gear) { const pv = mode === "bike" ? 0 : spots.deck; face.multiply(rot(0, 0, -D)); if (pv) W.add(new V3(0, pv, 0)).sub(new V3(0, pv, 0).applyQuaternion(face)); }
    const body = face.clone().multiply(rot(0, p.of, 0)); fig.apply(p, W, body, dt, mode === "skates" ? -turn : 0, v, y);
    if (gear) { mount(p, dt); gear.commit(W.clone().add(gp.clone().applyQuaternion(face)), face.clone().multiply(gq)); } phone.visible = trick === "photo" && k > 0.6 && fig.has("wristL"); if (phone.visible) { const a = fig.at("wristL"), b = fig.at("wristR"); phone.position.copy(a).add(b).multiplyScalar(0.5).add(new V3(0, 0.025, 0.09).applyQuaternion(body)); phone.quaternion.copy(body); } meter.textContent = `${Math.round(v * 3.6)} km/h`;
    // ---------- camera ----------
    idle += dt; if (!onFoot && !drag && idle > 0.9 && v > 0.6) { lx = damp(lx, 0, 2.2, dt); ly = damp(ly, 0, 2.2, dt); }
    const C = o.camera; if (full) {
      if (!onFoot) camH += Math.atan2(sin(h - camH), cos(h - camH)) * (1 - Math.exp(-dt * 3.2)); const a = camH + lx + Math.PI, e = 0.2 + ly, far = dist * (mode === "bike" ? 1.2 : 1), tx = at.x, ty = seen + 1.02 + y * 0.6, tz = at.z; let d = far; if (wl) d = see(tx, ty + 0.2, tz, tx + sin(a) * far * cos(e), Math.max(seen + 0.3, ty + far * sin(e) + 0.25), tz + cos(a) * far * cos(e)) * far; else for (let q = 0.6; q <= far; q += 0.4) if (o.blocked(tx + sin(a) * q * cos(e), tz + cos(a) * q * cos(e))) { d = Math.max(0.9, q - 0.5); break; }
      const want = new V3(tx + sin(a) * d * cos(e), Math.max(seen + 0.3, ty + d * sin(e) + 0.25), tz + cos(a) * d * cos(e)); if (cam.lengthSq() === 0 || cam.distanceTo(want) > 12) cam.copy(want); else { cam.x += (want.x - cam.x) * (1 - Math.exp(-dt * 14)); cam.y += (want.y - cam.y) * (1 - Math.exp(-dt * 8)); cam.z += (want.z - cam.z) * (1 - Math.exp(-dt * 14)); } if (wl) clear(cam, tx, ty + 0.2, tz); C.position.copy(cam); aimAt.set(tx, ty + 0.05, tz); C.lookAt(aimAt);
    } else {
      const hd = fig.at("head"), view = onFoot ? camH : h, low = hd.y + 0.1, q = 1 - Math.exp(-dt * 12), out = mode === "bike" ? 0.05 : 0.12; eye.x = lerp(eye.x, hd.x - at.x, q); eye.z = lerp(eye.z, hd.z - at.z, q); eye.y = eye.y ? lerp(eye.y, low, 1 - Math.exp(-dt * (air ? 30 : 12))) : low; const hold = mode === "bike" ? 1 : 0.7, w = view + lx + Math.PI + (airTurn || T?.spin ? turn - (airTurn ? airFrom : 0) : 0); C.position.set(at.x + eye.x * hold + sin(view) * out, eye.y, at.z + eye.z * hold + cos(view) * out); if (wl) keepOff(C.position, at.x, at.z, 0.25); C.rotation.set((mode === "bike" ? -0.2 : -0.06) - ly, w, lean * 0.45, "YXZ");
    }
  }
  // ---------- the camera keeps out of walls, roofs and people ----------
  /** share of the way from the chest to the camera's place that is free, less a hand's breadth */
  function see(ax: number, ay: number, az: number, bx: number, by: number, bz: number) {
    const L = Math.hypot(bx - ax, by - ay, bz - az); let t = wl!.sight(ax, ay, az, bx, by, bz); const n = Math.ceil(L / 0.2); let y0 = ay;
    for (let i = 3; i <= n; i++) { const k = i / n; if (k >= t) break; const yy = ay + (by - ay) * k, q = o.floor.at(ax + (bx - ax) * k, az + (bz - az) * k).y; if (q.some((v) => (v > Math.min(y0, yy) - 0.2 && v < Math.max(y0, yy) + 0.2))) { t = k; break; } y0 = yy; }   // canopies, eaves, stairs
    return t < 1 ? Math.max(0.12, t - 0.32 / Math.max(L, 0.4)) : 1;
  }
  function keepOff(c: THREE.Vector3, rx: number, rz: number, r: number) {
    for (const g of o.agents()) { if (Math.abs(g.x - c.x) > 5 || Math.abs(g.y + c.z) > 5 || c.y > (g.z ?? 0) + 2.1 || c.y < (g.z ?? 0)) continue; const d = (g.heavy ? 0.26 : 0.08) - gap(g, c.x, c.z, other); if (d > 0) { c.x += other.x * d; c.z += other.z * d; } }
    for (let i = 0; i < 4; i++) { if (!wl!.touch(c.x, c.z, r, rx, rz, c.y - 0.2, c.y + 0.2, push)) return; c.x += push.x * push.d; c.z += push.z * push.d; } }
  function clear(c: THREE.Vector3, ax: number, ay: number, az: number) {
    keepOff(c, ax, az, 0.26);
    const t = see(ax, ay, az, c.x, c.y, c.z); if (t < 1) { c.x = ax + (c.x - ax) * t; c.y = ay + (c.y - ay) * t; c.z = az + (c.z - az) * t; } keepOff(c, ax, az, 0.26);
    const d = Math.hypot(c.x - ax, c.y - ay, c.z - az), hide = d < (ghost ? 0.85 : 0.7); if (hide !== ghost) { ghost = hide; show(); }
  }
  /** for pictures and tests: holds the figure in one pose */
  const debug = { look: (x: number, e = 0, d = dist) => { if (mode === "foot") camH = h + x; else lx = x; ly = e; dist = d; idle = -1e9; }, state: () => ({ mode, trick, air, state, v, y, h, struck: struck.on,  phase, at: at.toArray(), base, tilt, lean }), fig: () => fig, gear: () => gear, walls: wl, jam: () => [out.jam, free(at.x, at.z, base), trail.length, push.d] };
  return { set, place, update, press, ride, swap, get on() { return on; }, get mode() { return mode; }, get full() { return full; }, at, get heading() { return h; }, /** what the others must keep out of */ get body() { const [L, r] = LONG[mode], a = h + (L.length > 1 ? turn : 0); me.x = at.x; me.y = -at.z; me.z = base + y; me.dx = sin(a); me.dy = -cos(a); me.hl = L.length > 1 ? L[1]! : 0; me.r = r; me.v = v; return me; }, get speed() { return v; }, debug };
}
