/** What the player can do: poses over time for each way of getting about.  A trick is a function of its own clock (t), the way covered (s), the speed (v) and the stride (phase). */
import { type Pose, TAU, V3, clamp, cos, ease, lerp, mix, pose, rad, sin } from "./figure.ts";

/** where the parts of the bicycle and the board are, in the figure's frame, refreshed by play.ts before a pose is asked for */
export type Spots = { saddle: THREE_V; gripL: THREE_V; gripR: THREE_V; pedalL: THREE_V; pedalR: THREE_V; deck: number; half: number; stand: number };
type THREE_V = InstanceType<typeof V3>;
export type Ctx = { t: number; s: number; v: number; dir: 1 | -1; phase: number; effort: number; air: number; u: number; at: Spots };
/** cap: top speed while it lasts; turn: body turned out of the way; drag: extra slowing; len: ends by itself; still: only while standing; hold: speed is kept without pushing */
export type Trick = { key: string; name: string; cap?: number; turn?: number; drag?: number; len?: number; still?: boolean; coast?: boolean; brake?: number; min?: number; spin?: boolean; line?: boolean; pose: (c: Ctx) => Pose };
export type Air = (c: Ctx) => Pose;
export type Mode = {
  name: string; hint: string; shoes: "skates" | "shoes"; gear?: "bike" | "board"; helmet: boolean; top: number; fast: number; push: number; fastPush: number; roll: number; brake: number; grass: number; turn: (v: number) => number; lean: number; stop: string; jump: [number, number];
  tricks: Record<string, Trick>; air: Record<string, Air>; airKeys: Record<string, [string, string, number]>; crouch: (c: Ctx) => Pose; ride: (c: Ctx) => Pose; idle: (c: Ctx) => Pose; back?: (c: Ctx) => Pose; extra: [string, string, string][];
};
export const CUP = 0.8; const slope = (d: number) => (Math.atan(d) * 180) / Math.PI, wave = (t: number, a: number, b: number) => ease((t - a) / (b - a));

// ====================================================================== inline skates
const SKATE: Record<string, Trick> = {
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
for (const n of ["fish", "snake", "cross"]) SKATE[n]!.line = true; for (const n of ["eagle", "duck", "swallow", "wheel"]) SKATE[n]!.coast = true; SKATE.slide!.brake = 7.5; SKATE.slide!.min = 1.2; SKATE.slide!.coast = true; SKATE.spin!.spin = true;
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
const SKATE_AIR: Record<string, Air> = {
  drop: () => pose({ py: -0.04, pr: 16, sr: 12, lx: 0.12, rx: -0.12, ly: 0.05, ry: 0.05, lz: 0.08, rz: -0.06, ls: 26, rs: 26, la: 50, ra: 50, lb: 36, rb: 36 }),
  jump: () => pose({ py: 0, pr: 20, sr: 12, lx: 0.12, rx: -0.12, ly: 0.2, ry: 0.2, lz: 0.06, rz: -0.02, lp: 4, rp: -6, ls: 34, rs: 34, la: 52, ra: 52, lb: 40, rb: 40 }),
  twist: () => pose({ py: 0, pr: 8, sr: 6, lx: 0.07, rx: -0.07, ly: 0.12, ry: 0.12, lz: 0.05, rz: -0.05, ls: 46, rs: 46, la: 6, ra: 6, lb: 105, rb: 105, lt: -30, rt: -30 }),
  grab: () => pose({ py: 0, pr: 36, sr: 34, hr: -34, lx: 0.12, rx: -0.13, ly: 0.44, ry: 0.5, lz: 0.16, rz: 0.12, lk: 14, rk: 14, ls: 20, la: 88, lb: 10, rs: 50, ra: 14, rb: 10, gr: 1 }),
  split: () => pose({ py: 0, pr: 30, sr: 26, hr: -26, lx: 0.68, rx: -0.68, ly: 0.52, ry: 0.52, lz: 0.22, rz: 0.22, lw: 30, rw: -30, lk: 40, rk: 40, ls: 46, rs: 46, la: 58, ra: 58, lb: 6, rb: 6 }),
};
const SKATE_CROUCH = pose({ py: -0.34, pz: -0.08, pr: 34, sr: 22, hr: -28, lx: 0.13, rx: -0.13, lz: 0.03, rz: -0.03, ls: -34, rs: -34, la: 22, ra: 22, lb: 24, rb: 24 });


export const skates: Mode = {
  name: "轮滑", hint: "W 蹬地加速，A D 转弯，S 刹车，按住 Shift 滑得更快；按 V 看全身", shoes: "skates", helmet: true, top: 4.8, fast: 8.4, push: 2.5, fastPush: 0.8, roll: 0.1, brake: 3.4, grass: 1.5, turn: (v) => lerp(2.1, 0.85, clamp(v / 8, 0, 1)), lean: 0.075, stop: "tstop", jump: [2.5, 3.9],
  tricks: SKATE, air: SKATE_AIR, airKeys: { q: ["twist", "左转体 360", 1], e: ["twist", "右转体 360", -1], g: ["grab", "抓鞋跳", 0], b: ["split", "分腿跳", 0] }, crouch: () => SKATE_CROUCH, ride: stride, idle: (c) => stand(c.t), back: backward, extra: [["4", "4", "倒滑"], ["C", "c", "摆桩 / 收桩"]],
};

// ====================================================================== on foot
/** one step cycle: phase 0 = the left heel comes down.  `L` metres per cycle, `run` 0 walk .. 1 run */
function gait(c: Ctx, L: number, run: number): Pose {
  const D = lerp(0.61, 0.36, run), leg = (u: number) => { u -= Math.floor(u); const z0 = lerp(0.52, 0.42, run) * L * D, z1 = z0 - L * D; if (u < D) { const k = u / D; return { z: z0 - L * u, y: 0, p: lerp(lerp(19, 6, run) * (1 - ease(k / 0.22)), 0, k) - lerp(46, 52, run) * ease((k - lerp(0.58, 0.5, run)) / 0.42) }; } const k = (u - D) / (1 - D), q = ease(k); return { z: lerp(z1, z0, q), y: lerp(0.09, 0.34, run) * sin(Math.PI * Math.min(1, k * 1.15)) * (k < 0.87 ? 1 : 1) * Math.max(0, 1 - Math.max(0, k - 0.8) * 5), p: lerp(-46, lerp(19, 6, run), ease(k * 1.3)) }; };
  const A = leg(c.phase), B = leg(c.phase + 0.5), a = cos(c.phase * TAU), b = cos(c.phase * 2 * TAU + lerp(-0.35, 1.9, run)), arm = lerp(26, 44, run);
  return pose({ py: lerp(-0.035, -0.09, run) - lerp(0.018, 0.045, run) * b, px: 0.018 * sin(c.phase * TAU) * (1 - run), pr: lerp(3, 11, run), sr: lerp(3, 7, run), pw: -5 * a, sw: 11 * a, hw: -2 * a, hr: -4 * run, lx: lerp(0.075, 0.05, run), rx: -lerp(0.075, 0.05, run), ly: A.y, ry: B.y, lz: A.z, rz: B.z, lw: 6, rw: -6, lp: A.p, rp: B.p, ls: -arm * a + lerp(2, 6, run), rs: arm * a + lerp(2, 6, run), la: lerp(8, 14, run), ra: lerp(8, 14, run), lb: lerp(14 - 9 * a, 92, run), rb: lerp(14 + 9 * a, 92, run), lt: -14 * run, rt: -14 * run, fl: lerp(0.3, 0.75, run), fr: lerp(0.3, 0.75, run) });
}
const upright = (t: number): Pose => { const b = sin(t * 1.4); return pose({ py: -0.012 - 0.003 * b, px: 0.012 * sin(t * 0.5), pr: 1, sr: 2 + b * 0.5, lx: 0.1, rx: -0.1, lz: 0.02, rz: -0.02, lw: 9, rw: -9, ls: 2, rs: 2, la: 8, ra: 8, lb: 12, rb: 12, fl: 0.3, fr: 0.3, hw: 6 * sin(t * 0.33) }); };
const cross = (t: number): Partial<Pose> => ({ py: -0.83 - 0.003 * sin(t * 1.5), pz: -0.2, pr: -6, sr: 20, lx: -0.1, ly: 0.05, lz: 0.16, lw: 64, lk: 74, rx: 0.1, ry: 0.05, rz: 0.24, rw: -64, rk: 74, le: -24, re: 24 });
const FOOT: Record<string, Trick> = {
  wave: { key: "1", name: "挥手", len: 2.8, still: true, pose: ({ t }) => { const p = upright(t); return { ...p, ra: 128, rs: 24, rb: 58 + 24 * sin(t * 9), rt: -40, fr: 0.05, hr: -4, sl: -3 }; } },
  photo: { key: "2", name: "拍照", still: true, pose: ({ t, at }) => { const p = upright(t), y = at.stand + 0.55; return { ...p, py: -0.03, sr: 6, tl: 1, ax: 0.075, ay: y, az: 0.36, tr: 1, bx: -0.075, by: y, bz: 0.36, fl: 0.6, fr: 0.6, hr: 6 + 3 * sin(t * 0.8), hw: 10 * sin(t * 0.5) }; } },
  sit: { key: "3", name: "坐下", still: true, pose: ({ t }) => pose({ ...cross(t), ls: 34, rs: 34, la: 26, ra: 26, lb: 42, rb: 42, hw: 14 * sin(t * 0.4), hr: -6 }) },
  cheer: { key: "4", name: "欢呼", len: 2.4, still: true, pose: ({ t }) => { const j = Math.abs(sin(t * 5.2)), p = upright(t); return { ...p, py: -0.1 + 0.1 * j, ly: 0.16 * j, ry: 0.16 * j, lp: -18 * j, rp: -18 * j, la: 152 + 8 * sin(t * 10), ra: 152 - 8 * sin(t * 10), lb: 18, rb: 18, fl: 0.9, fr: 0.9, hr: -14 }; } },
  taichi: { key: "5", name: "打太极", still: true, pose: ({ t }) => { const a = t * 0.85, k = sin(a), w = cos(a); return pose({ px: 0.13 * k, py: -0.24, pr: 2, sr: 3, pw: 14 * k, sw: 12 * k, hw: 16 * k, lx: 0.33, rx: -0.33, lz: 0.04, rz: -0.04, lw: 14, rw: -14, lk: 16, rk: 16, tl: 1, ax: 0.18 + 0.26 * k, ay: 1.16 + 0.2 * w, az: 0.42 + 0.08 * w, tr: 1, bx: -0.18 + 0.26 * k, by: 1.16 - 0.2 * w, bz: 0.42 - 0.08 * w, fl: 0.12, fr: 0.12 }); } },
  pushup: { key: "6", name: "俯卧撑", still: true, pose: ({ t, at }) => { const k = 0.5 - 0.5 * cos(t * 3.4), l = at.stand * 1.17; return pose({ py: lerp(0.45, 0.22, k) - at.stand, pz: 0, pr: lerp(70, 84, k), sr: 2, hr: lerp(-30, -44, k), lx: 0.08, rx: -0.08, lz: -l, rz: -l, lw: 0, rw: 0, lp: -66, rp: -66, tl: 1, ax: 0.27, ay: 0.075, az: 0.5, tr: 1, bx: -0.27, by: 0.075, bz: 0.5, hg: 1, fl: 0, fr: 0 }); } },
  dance: { key: "7", name: "跳舞", still: true, pose: ({ t }) => { const b = t * TAU * 0.95, h = sin(b), q = sin(b * 2), s = sin(b / 2); return pose({ px: 0.1 * h, py: -0.12 - 0.05 * q, pl: -8 * h, sl: 12 * h, pw: 12 * s, sw: -18 * s, pr: 4, sr: 4, lx: 0.2, rx: -0.2, ly: Math.max(0, h) * 0.07, ry: Math.max(0, -h) * 0.07, lp: -20 * Math.max(0, h), rp: -20 * Math.max(0, -h), lw: 14, rw: -14, la: 40 + 58 * Math.max(0, s) + 12 * q, ra: 40 + 58 * Math.max(0, -s) - 12 * q, ls: 22 + 16 * h, rs: 22 - 16 * h, lb: 78 + 22 * q, rb: 78 - 22 * q, fl: 0.7, fr: 0.7, hl: 7 * h, hr: 4 * q }); } },
  bow: { key: "8", name: "鞠躬", len: 2.3, still: true, pose: ({ t }) => { const k = wave(t, 0.1, 0.8) * (1 - wave(t, 1.4, 2.1)); return { ...upright(t), pr: 1 + 34 * k, pz: -0.09 * k, sr: 2 + 14 * k, hr: 10 * k, lx: 0.06, rx: -0.06, ls: 2 + 22 * k, rs: 2 + 22 * k, la: 5, ra: 5 }; } },
};
const FOOT_AIR: Record<string, Air> = {
  drop: () => pose({ py: -0.05, pr: 8, sr: 8, ly: 0.05, ry: 0.02, lz: 0.12, rz: -0.1, lp: -10, rp: -24, ls: 24, rs: 24, la: 40, ra: 40, lb: 40, rb: 40 }),
  jump: ({ u }) => { const k = sin(Math.PI * u); return pose({ py: 0, pr: 8 + 8 * k, sr: 6 + 6 * k, ly: 0.05 + 0.2 * k, ry: 0.02 + 0.16 * k, lz: 0.1, rz: -0.06, lp: -22, rp: -30, ls: 56 * k, rs: 48 * k, la: 34, ra: 34, lb: 50, rb: 50, fl: 0.6, fr: 0.6 }); },
  twist: () => pose({ py: 0, pr: 2, sr: 2, lx: 0.05, rx: -0.05, ly: 0.05, ry: 0.05, lp: -30, rp: -30, ls: 44, rs: 44, la: 6, ra: 6, lb: 112, rb: 112, fl: 0.8, fr: 0.8 }),
  flip: ({ u }) => { const k = sin(Math.PI * clamp(u * 1.1, 0, 1)); return pose({ py: 0, rt0: 360 * ease((u - 0.04) / 0.88), pr: 8 + 38 * k, sr: 6 + 26 * k, hr: -10, ly: 0.02 + 0.42 * k, ry: 0.02 + 0.42 * k, lz: 0.02 + 0.24 * k, rz: 0.02 + 0.24 * k, lp: -20, rp: -20, ls: lerp(150, 60, ease(u * 4)), rs: lerp(150, 60, ease(u * 4)), la: 12, ra: 12, lb: 20 + 60 * k, rb: 20 + 60 * k, fl: 0.7, fr: 0.7 }); },
  star: ({ u }) => { const k = sin(Math.PI * u); return pose({ py: 0, pr: 4, sr: 2, lx: 0.1 + 0.42 * k, rx: -0.1 - 0.42 * k, ly: 0.02 + 0.14 * k, ry: 0.02 + 0.14 * k, lp: -34, rp: -34, lw: 22, rw: -22, la: 30 + 104 * k, ra: 30 + 104 * k, lb: 8, rb: 8, fl: 0.1, fr: 0.1 }); },
};
export const foot: Mode = {
  name: "步行", hint: "W A S D 走动，按住 Shift 跑，拖动鼠标转头；按 V 看全身", shoes: "shoes", helmet: false, top: 1.8, fast: 5.6, push: 9, fastPush: 7, roll: 12, brake: 14, grass: 99, turn: () => 3, lean: 0.02, stop: "", jump: [2.6, 3.6], tricks: FOOT, air: FOOT_AIR,
  airKeys: { q: ["twist", "左转体 360", 1], e: ["twist", "右转体 360", -1], g: ["flip", "后空翻", 0], b: ["star", "大字跳", 0] }, crouch: () => pose({ py: -0.24, pz: -0.06, pr: 26, sr: 16, hr: -20, ls: -44, rs: -44, la: 12, ra: 12, lb: 16, rb: 16 }),
  ride: (c) => { const run = ease((c.v - 2.3) / 1.6), L = lerp(1.12 + 0.24 * Math.min(c.v, 2.4), 1.4 + 0.3 * c.v, run); return mix(upright(c.t), gait(c, L, run), clamp(c.v / 0.5, 0, 1)); }, idle: (c) => upright(c.t), extra: [],
};
/** metres per step cycle, so that the foot on the ground stands still (play.ts moves the phase by it) */
export const strideLength = (v: number) => { const run = ease((v - 2.3) / 1.6); return lerp(1.12 + 0.24 * Math.min(v, 2.4), 1.4 + 0.3 * v, run); };

// ====================================================================== bicycle
/** in the saddle: hands on the grips, feet on the pedals.  up: out of the saddle 0..1, fwd: moved forward in metres, l r: hands and feet that stay on */
function saddle(c: Ctx, o: Partial<Pose> = {}, up = 0, fwd = 0, on = { l: 1, r: 1, fl: 1, fr: 1 }): Pose {
  const A = c.at, foot = (q: THREE_V) => ({ y: q.y, z: q.z - 0.115, x: q.x }), L = foot(A.pedalL), R = foot(A.pedalR), tip = (q: THREE_V) => -9 - 13 * clamp((q.z - 0.02) / 0.17, -1, 1) * -0.6 - 6 * clamp((q.y - 0.3) / 0.17, -1, 1);
  return pose({ px: A.saddle.x, py: A.saddle.y + 0.105 + 0.17 * up - A.stand, pz: A.saddle.z + 0.02 + 0.24 * up + fwd, pr: lerp(30, 40, up), sr: lerp(24, 20, up), hr: lerp(-34, -40, up), tl: on.l, ax: A.gripL.x, ay: A.gripL.y + 0.048, az: A.gripL.z - 0.078, tr: on.r, bx: A.gripR.x, by: A.gripR.y + 0.048, bz: A.gripR.z - 0.078, ho: 1, fl: on.l, fr: on.r, lk: 2, rk: 2, lw: 2, rw: -2, ...(on.fl ? { lx: L.x, ly: L.y, lz: L.z, lp: tip(A.pedalL) } : {}), ...(on.fr ? { rx: R.x, ry: R.y, rz: R.z, rp: tip(A.pedalR) } : {}), ...o });
}
const free = { l: 0, r: 0, fl: 1, fr: 1 };
const BIKE: Record<string, Trick> = {
  wheelie: { key: "1", name: "抬前轮", cap: 5, min: 2.2, pose: (c) => { const k = wave(c.t, 0, 0.5), b = sin(c.t * 4.3) * 0.6 + sin(c.t * 2.7) * 0.4; return saddle(c, { qp: 37 * k + 2.4 * b * k, pr: lerp(30, 6, k), sr: lerp(24, 16, k), hr: lerp(-34, 14, k), qr: 1.5 * b * k }); } },
  stand: { key: "2", name: "站立摇车", pose: (c) => { const a = sin(c.phase * TAU); return saddle(c, { qr: 9 * a, pl: -7 * a, sl: -4 * a }, 1); } },
  hands: { key: "3", name: "双撒把", min: 1.6, pose: (c) => { const b = sin(c.t * 1.7); return saddle(c, { pr: 6, sr: 4, hr: -4, la: 78 + 6 * b, ra: 78 - 6 * b, lb: 10, rb: 10, ls: 6, rs: 6, ho: 0, fl: 0.1, fr: 0.1, pl: 2 * b }, 0, 0, free); } },
  greet: { key: "4", name: "单手招呼", pose: (c) => saddle(c, { ra: 122, rs: 26, rb: 54 + 24 * sin(c.t * 8.5), rt: -36, fr: 0.05, pr: 20, hw: -16 }, 0, 0, { ...free, l: 1 }) },
  legs: { key: "5", name: "双腿放开", min: 1.6, coast: true, pose: (c) => saddle(c, { lx: 0.52, ly: 0.36 + 0.03 * sin(c.t * 5), lz: 0.34, lp: 10, rx: -0.52, ry: 0.36 - 0.03 * sin(c.t * 5), rz: 0.34, rp: 10, lk: 30, rk: 30, pr: 16 }, 0, 0, { l: 1, r: 1, fl: 0, fr: 0 }) },
  fly: { key: "6", name: "超人", min: 3, coast: true, pose: (c) => { const k = wave(c.t, 0, 0.5); return saddle(c, { py: c.at.saddle.y + lerp(0.1, 0.2, k) - c.at.stand, pz: c.at.saddle.z - 0.08 * k, pr: lerp(30, 86, k), sr: lerp(24, 4, k), hr: lerp(-34, -80, k), lx: 0.09, rx: -0.09, ly: lerp(0.3, 0.86, k), ry: lerp(0.3, 0.86, k), lz: lerp(0, -0.98, k), rz: lerp(0, -0.98, k), lp: -70 * k, rp: -70 * k }, 0, 0, { l: 1, r: 1, fl: 0, fr: 0 }); } },
  stoppie: { key: "7", name: "前轮点刹", min: 2.5, brake: 5.2, len: 1.5, coast: true, pose: (c) => { const k = wave(c.t, 0, 0.4) * (1 - wave(c.t, 0.95, 1.4)); return saddle(c, { qp: -33 * k, pr: 34, sr: 20 }, 0.8, -0.32 * k); } },
  track: { key: "8", name: "定车", drag: 5, coast: true, pose: (c) => { const b = sin(c.t * 3.1) * 0.6 + sin(c.t * 5.3) * 0.4; return saddle(c, { qr: 4 * b, pl: -7 * b, px: 0.03 * b }, 1); } },
  slide: { key: "F", name: "甩尾急停", min: 2, brake: 7, coast: true, pose: (c) => { const k = wave(c.t, 0, 0.3); return saddle(c, { qw: 62 * k, qr: 16 * k, pl: -8 * k, lx: lerp(0.12, c.at.saddle.x + 0.36, k), ly: lerp(0.3, 0, k), lz: lerp(0.05, c.at.saddle.z + 0.3, k), lw: 40 * k, lp: 4 * k, lk: 26, pw: 30 * k, hw: -30 * k }, 0.1, 0, { l: 1, r: 1, fl: 0, fr: 1 }); } },
};
const BIKE_AIR: Record<string, Air> = {
  drop: (c) => saddle(c, { qp: 4 }, 0.9, -0.05),
  jump: (c) => { const p = 26 * (1 - wave(c.u, 0.05, 0.45)) - 10 * wave(c.u, 0.3, 0.6) * (1 - wave(c.u, 0.75, 1)); return saddle(c, { qp: p, qy: 0.16 * sin(Math.PI * c.u) }, 0.7, -0.1); },
  twist: (c) => saddle(c, { qp: 12 * sin(Math.PI * c.u), qr: 8 * sin(Math.PI * c.u), qy: 0.12 * sin(Math.PI * c.u) }, 0.7, -0.1),
  table: (c) => { const k = sin(Math.PI * c.u); return saddle(c, { qr: 62 * k, qw: -18 * k, qy: 0.2 * k, pl: -44 * k, sl: -8 * k }, 0.8, -0.08); },
  nohand: (c) => { const k = sin(Math.PI * clamp(c.u, 0, 1)); return saddle(c, { qp: 14 * k, tl: 1 - k, tr: 1 - k, ho: 1 - k, la: 100, ra: 100, lb: 8, rb: 8, pr: 18, sr: 4, fl: 0.1, fr: 0.1 }, 0.5, -0.1); },
};
export const bike: Mode = {
  name: "自行车", hint: "W 蹬车，A D 转弯，S 刹车，按住 Shift 骑得更快，R 按铃；按 V 看全身", shoes: "shoes", gear: "bike", helmet: true, top: 6.2, fast: 11.5, push: 2.3, fastPush: 1.3, roll: 0.09, brake: 5, grass: 3.2, turn: (v) => Math.min(1.5, Math.max(0.35, v / 2.6)) * lerp(1, 0.42, clamp((v - 4) / 8, 0, 1)), lean: 0.102, stop: "", jump: [2.3, 3.5], tricks: BIKE, air: BIKE_AIR,
  airKeys: { q: ["twist", "左飞转 360", 1], e: ["twist", "右飞转 360", -1], g: ["nohand", "空中撒把", 0], b: ["table", "空中压车", 0] }, crouch: (c) => saddle(c, { py: c.at.saddle.y + 0.02 - c.at.stand + 0.1, qp: -2 }, 0.25, -0.02), ride: (c) => (c.v > 8 ? saddle(c, { pr: 42, sr: 26, hr: -44 }) : saddle(c)), idle: (c) => { const k = 1; return saddle(c, { lx: 0.27, ly: 0, lz: 0.05, lp: 0, lw: 8, lk: 8, qr: 9 * k, pr: 20 }, 0, 0, { l: 1, r: 1, fl: 0, fr: 1 }); }, extra: [["R", "r", "按铃"]],
};

// ====================================================================== skateboard
/** feet given on the board (x to the left of the way, z along it, heading of the toes from the way); of = how the body stands to it */
function plant(c: Ctx, of: number, L: [number, number, number], R: [number, number, number], o: Partial<Pose> = {}, off: { l?: number; r?: number } = {}): Pose {
  const a = rad(-of), t = (x: number, z: number) => [x * cos(a) + z * sin(a), -x * sin(a) + z * cos(a)] as const, qp = o.qp ?? 0, y = c.at.deck + (o.qy ?? 0), at = (z: number) => y + sin(rad(qp)) * z, l = t(L[0], L[1]), r = t(R[0], R[1]);
  // the toes point across the board and the middle of the foot stands on its centre line
  const mid = (w: number) => [sin(rad(w)) * 0.045, cos(rad(w)) * 0.045] as const, lw = L[2] - of, rw = R[2] - of, ml = off.l === undefined ? mid(lw) : [0, 0], mr = off.r === undefined ? mid(rw) : [0, 0];
  return pose({ of, lx: l[0] - ml[0]!, lz: l[1] - ml[1]!, ly: off.l ?? at(L[1]), lw, rx: r[0] - mr[0]!, rz: r[1] - mr[1]!, ry: off.r ?? at(R[1]), rw, py: c.at.deck - 0.1, pr: 8, sr: 8, hw: -of * 0.72, sw: -of * 0.16, la: 26, ra: 30, lb: 24, rb: 24, ls: 8, rs: 8, ...o });
}
const B = 0.21, deckRide = (c: Ctx, o: Partial<Pose> = {}) => plant(c, -86, [0, B, -68], [0, -B - 0.03, -92], o);
/** pushing: the right foot comes off the board, strides on the ground and steps back on */
function pushing(c: Ctx): Pose {
  const u = c.phase, e = c.effort, off = wave(u, 0, 0.2) * (1 - wave(u, 0.72, 0.95)), of = lerp(-86, -22, off * e), g = clamp((u - 0.2) / 0.36, 0, 1), back = wave(u, 0.56, 0.8), z = u < 0.2 ? lerp(-B - 0.03, 0.26, ease(u / 0.2)) : u < 0.56 ? lerp(0.26, -0.5, g) : lerp(-0.5, -B - 0.03, back), x = lerp(0, -0.2, off), y = u < 0.2 ? lerp(c.at.deck, 0, ease(u / 0.2)) + 0.05 * sin((Math.PI * u) / 0.2) : u < 0.56 ? 0 : lerp(0, c.at.deck, ease((u - 0.6) / 0.2)) + 0.12 * sin(Math.PI * clamp((u - 0.56) / 0.36, 0, 1));
  const w = deckRide(c), p = plant(c, of, [0, B, lerp(-68, -14, off)], [x, z, lerp(-92, -6, off)], { py: c.at.deck - 0.1 - 0.09 * off, pr: 8 + 16 * off, sr: 8 + 8 * off, hr: -14 * off, ls: 8 - 26 * off * (g - 0.4) * 2, rs: 8 + 30 * off * (g - 0.4) * 2, la: 24, ra: 24, lb: 34, rb: 34, rp: -26 * wave(u, 0.42, 0.56) * (1 - back) }, { r: y }); return mix(w, p, e);
}
const flat = (c: Ctx, o: Partial<Pose>, tuck: number, apart = 0): Pose => { const k = sin(Math.PI * c.u), p = deckRide(c, { qy: tuck * k, py: c.at.deck - 0.06, pr: 14, sr: 14, la: 58, ra: 58, lb: 20, rb: 20, ...o }); p.ly += apart * k; p.ry += apart * k; return p; };
const BOARD: Record<string, Trick> = {
  manual: { key: "5", name: "后轮平衡", cap: 5, min: 1.2, coast: true, pose: (c) => { const k = wave(c.t, 0, 0.3), b = sin(c.t * 4.7) * 0.6 + sin(c.t * 3.1) * 0.4; return deckRide(c, { qp: (13 + 1.6 * b) * k, py: c.at.deck - 0.13, px: -0.1 * k, la: 66 + 9 * b, ra: 66 - 9 * b, lb: 10, rb: 10, sl: 5 * k }); } },
  nose: { key: "6", name: "前轮平衡", cap: 5, min: 1.2, coast: true, pose: (c) => { const k = wave(c.t, 0, 0.3), b = sin(c.t * 4.7) * 0.6 + sin(c.t * 3.1) * 0.4; return deckRide(c, { qp: -(13 + 1.6 * b) * k, py: c.at.deck - 0.13, px: 0.12 * k, la: 66 + 9 * b, ra: 66 - 9 * b, lb: 10, rb: 10, sl: -5 * k }); } },
  low: { key: "7", name: "蹲滑摸地", coast: true, pose: (c) => { const k = wave(c.t, 0, 0.4); return deckRide(c, { py: c.at.deck - lerp(0.1, 0.52, k), pz: -0.12 * k, pr: 8 + 34 * k, sr: 8 + 26 * k, la: lerp(26, 80, k), rs: lerp(8, 66, k), ra: 8, rb: 8, fr: 0.1, lk: 16, rk: 16 }); } },
  sit: { key: "8", name: "坐板滑", coast: true, pose: (c) => { const y = c.at.deck; return pose({ of: 0, py: y + 0.1 - c.at.stand, pz: -0.18, pr: -14, sr: 24, hr: 4, lx: 0.1, rx: -0.1, ly: 0.12, ry: 0.12, lz: 0.56, rz: 0.56, lp: 24, rp: 24, tl: 1, ax: 0.17, ay: y + 0.05, az: -0.26, tr: 1, bx: -0.17, by: y + 0.05, bz: -0.26, hg: 1, fl: 0.2, fr: 0.2 }); } },
  spin: { key: "9", name: "原地转板", drag: 1.8, spin: true, pose: (c) => { const k = wave(c.t, 0, 0.35); return deckRide(c, { qp: 15 * k, py: c.at.deck - 0.12, px: -0.08 * k, la: lerp(80, 30, wave(c.t, 0.3, 1)), ra: lerp(80, 30, wave(c.t, 0.3, 1)), lb: 30, rb: 30 }); } },
  slide: { key: "F", name: "横板急停", min: 1.5, brake: 6, coast: true, pose: (c) => { const k = wave(c.t, 0, 0.28), a = -86 * k; const p = deckRide(c, { qw: a, py: c.at.deck - 0.3 * k - 0.08, pr: 12, pl: 0, la: 62, ra: 56, lb: 16, rb: 16 }); // the board and the rider turn across the way and lean back against it
    p.of = -86 + a; p.hw = 62 + 30 * k; p.pr = 8 - 16 * k; p.sr = 8 + 18 * k; p.pz = -0.16 * k; p.qf = 0; return p; } },
};
const BOARD_AIR: Record<string, Air> = {
  drop: (c) => flat(c, {}, 0.05),
  jump: (c) => { const q = 30 * (1 - wave(c.u, 0.12, 0.42)) * wave(c.u, 0, 0.06) - 4 * wave(c.u, 0.4, 0.6) * (1 - wave(c.u, 0.7, 1)); return flat(c, { qp: q }, 0.24); },
  twist: (c) => flat(c, { la: 34, ra: 34, lb: 60, rb: 60, qp: 12 * (1 - wave(c.u, 0.1, 0.4)) }, 0.22),
  kick: (c) => flat(c, { qp: 24 * (1 - wave(c.u, 0.1, 0.35)), qf: 360 * wave(c.u, 0.1, 0.72) }, 0.12, 0.26),
  heel: (c) => flat(c, { qp: 24 * (1 - wave(c.u, 0.1, 0.35)), qf: -360 * wave(c.u, 0.1, 0.72) }, 0.12, 0.26),
  shove: (c) => flat(c, { qp: 14 * (1 - wave(c.u, 0.1, 0.35)), qw: 180 * wave(c.u, 0.06, 0.7) }, 0.1, 0.24),
  tre: (c) => flat(c, { qp: 24 * (1 - wave(c.u, 0.1, 0.35)), qw: 360 * wave(c.u, 0.06, 0.76), qf: 360 * wave(c.u, 0.08, 0.76) }, 0.1, 0.3),
  grab: (c) => { const k = sin(Math.PI * clamp(c.u * 1.05, 0, 1)); return flat(c, { py: c.at.deck - 0.06, pr: 14 + 24 * k, sr: 14 + 22 * k, tr: k, bx: 0, by: c.at.deck + 0.44 * k - 0.02, bz: 0.16, fr: 0.8, la: 88, lb: 8, qr: 8 * k }, 0.44); },
  hippie: (c) => { const k = sin(Math.PI * c.u); return deckRide(c, { py: c.at.deck - 0.05, pr: 16 * k, la: 70, ra: 70 }); },
};
export const board: Mode = {
  name: "滑板", hint: "W 蹬地，A D 压板转弯，S 刹车，按住 Shift 滑得更快；按 V 看全身", shoes: "shoes", gear: "board", helmet: false, top: 4.4, fast: 7.6, push: 2.2, fastPush: 0.9, roll: 0.11, brake: 3, grass: 0.9, turn: (v) => lerp(1.5, 0.7, clamp(v / 7, 0, 1)), lean: 0.085, stop: "drag", jump: [2.4, 3.5], tricks: BOARD, air: BOARD_AIR,
  airKeys: { "1": ["kick", "尖翻", 0], "2": ["heel", "跟翻", 0], "3": ["shove", "豚跳转板", 0], "4": ["tre", "大乱", 0], q: ["twist", "左转体 360", 1], e: ["twist", "右转体 360", -1], g: ["grab", "空中抓板", 0], b: ["hippie", "人跳板过", 0] },
  crouch: (c) => deckRide(c, { py: c.at.deck - 0.3, pr: 24, sr: 20, la: 16, ra: 16, ls: 20, rs: 20 }), ride: pushing, idle: (c) => { const b = sin(c.t * 1.4); return deckRide(c, { py: c.at.deck - 0.05 - 0.003 * b, la: 12, ra: 12 }); }, extra: [],
};
/** foot brake of the board: the right foot drags on the ground */
export const drag = (c: Ctx): Pose => plant(c, -34, [0, B, -20], [-0.2, -0.08, -8], { py: c.at.deck - 0.2, pr: 2, sr: 10, la: 44, ra: 40 }, { r: 0 });
export const MODES = { foot, skates, bike, board } as const; export type ModeName = keyof typeof MODES;
