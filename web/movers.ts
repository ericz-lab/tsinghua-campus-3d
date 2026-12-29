/** Walking people, joggers, cyclists, cars and the campus bus: data from blender/movers.py (movers.json + movers.bin) and blender/routes.py (routes.json).
 *  One instanced draw per asset and level; the vertex shader blends the two nearest of 48 stored poses.  Every figure draws its own shadow, flattened along the sun onto the ground,
 *  only where the sun reaches (the shadow maps are not redrawn while the camera rests).  The composer's render target needs stencilBuffer: true, so that overlapping shadows darken once.
 *  setSun(dir, strength): direction to the sun (three axes, copied) and 0 no sun .. 1 full day.   setNight(k): 0 day .. 1 night, lamps.   setCold(k): 0 summer .. 1 winter, clothes.
 *  lights(): { n, data } with 6 numbers per moving lamp, refilled by update(): x east, y north, z up, dirx, diry (unit, the way the lamp shines, x east y north), type 0 car front (both lamps
 *  as one, in the middle) 1 car rear 2 bicycle front 3 bicycle rear; lamps within 90 m of the camera, unsorted, at most 96.
 *  update(dt, camera, who?, body?): body is the visitor on foot, board, skates or bicycle; nobody takes a step that ends in him.  open?(x, y, z): may somebody stepping aside stand there (walls, hedges).
 *  Standing still: places where people chat, look or take photos and the ways there come from web/visits_make.ts (visits.json), the motions from web/idle.ts.  Whoever has finished walks back into the
 *  stream; when a place has been empty for a while, somebody who happens to pass takes it.  seats: people on benches [x, y, z, rotation in degrees].
 *  Tested by web/movers_test.ts. */
import * as THREE from "three";
import type { CSM } from "three/addons/csm/CSM.js";
import { CLIP, makeClips, tuckArms, type ClipName } from "./idle.ts";

type Lod = { nv: number; ni: number; pos: number; nor: number; col: number; bid: number; bwt: number; idx: number; gidx?: number; gni?: number };
type V3 = [number, number, number];
type Asset = { name: string; kind: string; mpc: number; half: V3; h: number; lod: Lod[]; lamps?: [V3, V3]; share?: number; cold?: string; bin?: ArrayBuffer; k?: number };
type Pack = { frames: number; bones: number; mats: number; scale: number; assets: Asset[] };
type RouteIn = { p: number[]; n: number; v: number; k?: string[] };
type Kind = "walk" | "jog" | "ride" | "car" | "bus";
type Route = { x: Float64Array; y: Float64Array; z: Float64Array; c: Float64Array; /** how much the way turns left at each point, rad */ bend: Float32Array; n: number; len: number; v: number; kind: Kind; /** does not lead back to its start */ open?: boolean };
type Agent = {
  a: number; own: number; r: Route; s: number; i: number; v: number; cur: number; lat: number; lat0: number; aim: number; vl: number; yaw: number; yv: number; ph: number; seed: number; sc: number; mpc: number;
  x: number; y: number; z: number; dx: number; dy: number; tx: number; ty: number; roll: number; hl: number; hw: number; cap: number; stuck: number; free: number; wait: number; hold: number; bump: number; rev: number; want: number; halt: boolean; held: boolean; heavy: boolean; ride: boolean; mate?: Agent; kid?: Agent; lead?: Agent; off: number; on?: Visit;
};
type Role = "photo" | "pose" | "chat" | "look" | "phone" | "guide" | "guard" | "work" | "sit";
/** a place to stand: r the walk that passes, way from its s0 over the place (at metres along it) back to its s1; none: whoever is here stays */
type Spot = { x: number; y: number; z: number; dx: number; dy: number; role: Role; k?: string[]; r?: Route; way?: Route; s0: number; s1: number; at: number; grp: Group; who?: Agent };
type Group = { spots: Spot[]; /** they come and go together */ one: boolean; left: number; idle: number };
/** st 0 on the way there, 1 turning to the sight, 2 standing, 3 turning away, 4 on the way back; t of T seconds into a turn from heading h0 by dh and step ph0 by dp; cp the phase of the clip */
type Visit = { sp: Spot; st: number; t: number; T: number; h0: number; dh: number; ph0: number; dp: number; x0: number; y0: number; clip: ClipName; row: number; cp: number; dir: number; hold: number; stay: number };
/** The player: x east, y north, z of the feet; a circle of radius r swept over +-hl along the heading (dx, dy); v m/s along it. */
export type Body = { x: number; y: number; z: number; dx: number; dy: number; hl: number; r: number; v: number };
type Inst = { a: Float32Array; b: Float32Array; ia: THREE.InstancedBufferAttribute; ib: THREE.InstancedBufferAttribute };
type Slot = Inst & { geo: THREE.InstancedBufferGeometry; n: number; mesh: THREE.Mesh; shade: THREE.Mesh; glass?: THREE.Mesh };
export type Lights = { n: number; data: Float32Array };

/** how often each figure turns up, from the campus photo mix */
const SHARE: Record<string, number> = { person_walk_00: 13, person_walk_01: 11, person_walk_02: 11, person_walk_03: 2, person_walk_04: 5, person_walk_05: 7, person_walk_06: 2, person_walk_07: 2, person_walk_08: 8, person_walk_09: 9, person_walk_10: 2, person_walk_11: 0.5, person_walk_12: 1, person_walk_13: 2, person_walk_14: 2.5, person_walk_15: 6, push_bike_00: 1, push_bike_01: 1, trike_cargo_teal: 0.4, car_sedan_red: 0.5, car_sedan_blue: 0.6 };
/** the phase to stop at, again half a cycle later: feet side by side; a runner has no such pose, he stops with both feet on the ground */
const FEET: Partial<Record<Kind, number>> = { walk: 0.26, jog: 0.43 };
/** sunshades, straw hats and gowns stay at home when it is cold */
const COLD: Record<string, string> = { person_walk_03: "person_walk_01", person_walk_10: "person_walk_08", person_walk_07: "person_walk_15", person_walk_11: "person_walk_04", rider_03: "rider_05", rider_08: "rider_06" };
const CLOSE: Record<Kind, number> = { walk: 11, jog: 11, ride: 12, car: 28, bus: 32 }, NEAR: Record<Kind, number> = { walk: 45, jog: 45, ride: 55, car: 95, bus: 120 }, FAR: Record<Kind, number> = { walk: 200, jog: 200, ride: 220, car: 350, bus: 420 };
const coldOf = (a: Asset): string | undefined => a.cold ?? COLD[a.name];
const LAMPS = 96, BIKE_LIT = 0.34, HAND = 0.5, BODY = 0.28;   // parent to child; radius of everybody who is not a car

const SKIN = `
uniform highp sampler2D uM; attribute vec4 aP,aN,aC,aB,aW,iA,iB;
vec3 mvN;
vec3 mvPose(){
  float f=fract(iB.x)*float(FRAMES);int f0=int(f),f1=(f0+1)%FRAMES,row=int(iB.z);float t=f-float(f0);vec4 r0=vec4(0.),r1=r0,r2=r0;
  for(int i=0;i<4;i++){float w=aW[i];if(w<=0.)continue;int k=int(aB[i]+.5)*3,a=f0*BONES*3+k;
#ifdef MV_FAR
    r0+=w*texelFetch(uM,ivec2(a,row),0);r1+=w*texelFetch(uM,ivec2(a+1,row),0);r2+=w*texelFetch(uM,ivec2(a+2,row),0);
#else
    int b=f1*BONES*3+k;float u=w*(1.-t),v=w*t;
    r0+=u*texelFetch(uM,ivec2(a,row),0)+v*texelFetch(uM,ivec2(b,row),0);r1+=u*texelFetch(uM,ivec2(a+1,row),0)+v*texelFetch(uM,ivec2(b+1,row),0);r2+=u*texelFetch(uM,ivec2(a+2,row),0)+v*texelFetch(uM,ivec2(b+2,row),0);
#endif
  }
  vec4 p=vec4(aP.xyz*SCALE,1.);vec3 q=vec3(dot(r0,p),dot(r1,p),dot(r2,p))*iB.y,n=vec3(dot(r0.xyz,aN.xyz),dot(r1.xyz,aN.xyz),dot(r2.xyz,aN.xyz));
  float c=cos(iB.w),s=sin(iB.w);q=vec3(q.x*c+q.z*s,q.y,q.z*c-q.x*s);n=vec3(n.x*c+n.z*s,n.y,n.z*c-n.x*s);
  c=cos(iA.w);s=sin(iA.w);q.xy=vec2(q.x*c-q.y*s,q.x*s+q.y*c);n.xy=vec2(n.x*c-n.y*s,n.x*s+n.y*c);
  mvN=vec3(n.x,n.z,-n.y);return vec3(q.x,q.z,-q.y)+vec3(iA.x,iA.z,-iA.y);
}`;
/** clothes and lamps: the fourth position value of a vertex says what it is (blender/movers.py) */
const DRESS = `
uniform float uCold,uNight;varying vec3 vLamp;varying vec2 vRM;
float mvH(float k){return fract(sin(fract(iB.z)*917.3+k*12.9898)*43758.5453);}
vec3 mvColour(){
  vec3 c=aC.rgb*aC.rgb;int f=int(aP.w+.5);vLamp=vec3(0.);vRM=vec2(aC.a,max(0.,aN.w));if(f==0)return c;
  if(f==12){float p=mvH(6.),q=.9+.2*mvH(8.);vRM.y=p<.33?0.:.35;return q*(p<.33?vec3(.74,.75,.75):p<.55?vec3(.012,.013,.016):p<.68?vec3(.36,.38,.39):p<.80?vec3(.085,.095,.105):p<.87?vec3(.02,.055,.17):p<.92?vec3(.30,.018,.02):p<.955?vec3(.035,.085,.065):p<.98?vec3(.42,.35,.25):vec3(.20,.34,.40));}
  if(f>5){float on=smoothstep(.12+.25*mvH(7.),.2+.25*mvH(7.),uNight);if(f>7)on*=step(fract(iB.z),BIKE_LIT);vLamp=on*(f==6||f==8?vec3(9.,8.2,6.6):f==7?vec3(2.6,.05,.03):vec3(4.,.07,.04));return c;}
  float a=mvH(1.),b=mvH(2.),on=step(mvH(3.),uCold*1.001-.001);
  if(f==3&&mvH(4.)<.55)c=a<.3?vec3(.78,.78,.75):a<.42?vec3(.05,.055,.065):a<.54?vec3(.30,.42,.60):a<.64?vec3(.035,.06,.15):a<.74?vec3(.36,.37,.39):a<.82?vec3(.62,.50,.36):a<.90?vec3(.16,.26,.17):vec3(.52,.24,.24);
  if(f>3&&mvH(5.)<.5)c=b<.35?vec3(.022,.024,.03):b<.6?vec3(.05,.085,.17):b<.75?vec3(.17,.25,.38):b<.9?vec3(.40,.33,.22):vec3(.24,.25,.27);
  vec3 coat=a<.24?vec3(.018,.026,.062):a<.52?vec3(.014,.015,.018):a<.68?vec3(.13,.135,.145):a<.80?vec3(.32,.205,.105):a<.88?vec3(.15,.02,.025):a<.94?vec3(.055,.075,.05):vec3(.50,.48,.44);
  vec3 legs=b<.45?vec3(.016,.017,.021):b<.75?vec3(.028,.045,.095):b<.9?vec3(.09,.095,.105):vec3(.14,.105,.07);
  if(f==1||f==3)c=mix(c,coat,on);if(f==2||f==4)c=mix(c,legs,on);return c;
}`;

export async function movers(o: { scene: THREE.Scene; csm: CSM; sunDir: THREE.Vector3; base: string; small: boolean; /** how far figures are drawn, 1 = as far as the page does */ reach?: number; routes?: string; seats?: number[][]; /** may a body stand here (walls, hedges)?  asked before somebody steps out of his lane */ open?: (x: number, y: number, z: number) => boolean }): Promise<{ update(dt: number, camera: THREE.Camera, who?: THREE.Vector3, body?: Body): void; names: string[]; setCold(k: number): void; setNight(k: number): void; setSun(dir: THREE.Vector3, strength: number): void; lights(): Lights; count: number; agents: readonly Agent[]; groups: readonly Group[]; uSun: { value: THREE.Vector3 }; uDark: { value: number } }> {
  const get = async (f: string) => { const r = await fetch(o.base.replace(/\/?$/, "/") + f); if (!r.ok) throw new Error(`${f}: ${r.status}`); return r; };
  // the figures come in packs: movers_packs.json = [{ f: file, kinds?: which kinds are taken from it }]
  const names = await fetch(o.base.replace(/\/?$/, "/") + "movers_packs.json").then((r) => (r.ok ? (r.json() as Promise<{ f: string; kinds?: string[]; skip?: string[] }[]>) : [{ f: "movers" } as { f: string; kinds?: string[]; skip?: string[] }]));
  const packs = await Promise.all(names.map(async (p) => { const [m, b] = await Promise.all([get(p.f + ".json").then((r) => r.json() as Promise<Pack>), get(p.f + ".bin").then((r) => r.arrayBuffer())]); return { p, m, b }; }));
  const meta = packs[0]!.m, [plan] = await Promise.all([get(o.routes ?? "routes.json").then((r) => r.json() as Promise<Partial<Record<Kind, RouteIn[]>>>)]);
  const A: Asset[] = [], RW = meta.frames * meta.bones * 12, rows: Float32Array[] = [];
  for (const { p, m, b } of packs) { if (m.frames !== meta.frames || m.bones !== meta.bones) throw new Error(`${p.f}: other frames or bones`); m.assets.forEach((a, i) => { if ((p.kinds && !p.kinds.includes(a.kind)) || p.skip?.includes(a.name)) return; A.push({ ...a, bin: b, k: m.scale / meta.scale }); rows.push(new Float32Array(b, m.mats + i * RW * 4, RW)); }); }
  const id = new Map(A.map((a, i) => [a.name, i])), extra = async <T>(f: string) => { try { return (await (await get(f)).json()) as T; } catch { return undefined; } };
  const [visits, joints] = await Promise.all([extra<{ spots: (Omit<Spot, "r" | "way" | "grp" | "who"> & { g: number; r: number; p: number[] })[] }>("visits.json"), extra<unknown>("mv_joints.json")]);
  const WK = A.map((_, i) => i).filter((i) => A[i]!.kind === "walk"), clips = joints ? makeClips(WK.map((i) => A[i]!.name), WK.map((i) => rows[i]!), meta.frames, meta.bones, joints, FEET.walk!) : undefined, wk = new Map(WK.map((i, k) => [i, k]));
  /** the row of a motion for asset a, -1 if he cannot do it */
  const clipRow = (a: number, c: ClipName) => { const k = wk.get(a), q = k === undefined || !clips ? -1 : clips.row(k, c); return q < 0 ? -1 : A.length + q; }, NR = A.length + (clips?.rows.length ?? 0);
  const all = new Float32Array(RW * NR); rows.forEach((q, i) => all.set(q, i * RW)); clips?.rows.forEach((q, i) => all.set(q, (A.length + i) * RW));
  const tex = new THREE.DataTexture(all, meta.frames * meta.bones * 3, NR, THREE.RGBAFormat, THREE.FloatType) /* half floats round to 1 mm: figures shiver close up */; tex.needsUpdate = true;

  // ---------- agents ----------
  let rs = 7919; const rnd = () => { rs = (rs * 48271) % 2147483647; return rs / 2147483647; };
  /** 0..1 in steps that stay the same whatever row number is added: the clothes depend on it */
  const tint = () => (Math.floor(rnd() * 1004) + 10) / 1024;
  const walks: (Route | undefined)[] = [], seen = new Set<number>(), agents: Agent[] = [], winter = new Set(A.map((a) => a.cold).filter(Boolean)), list = (k: Kind) => A.map((_, i) => i).filter((i) => A[i]!.kind === k && !winter.has(A[i]!.name));
  for (const kind of ["walk", "jog", "ride", "car", "bus"] as Kind[]) for (const q of plan[kind] ?? []) {
    if (kind === "walk") walks.push(undefined); let P = q.p; const m0 = P.length / 3; if (m0 < 3) continue;
    if (Math.hypot(P[0]! - P[P.length - 3]!, P[1]! - P[P.length - 2]!) < 0.05) P = P.slice(0, -3);
    const n = P.length / 3, x = new Float64Array(n + 1), y = new Float64Array(n + 1), z = new Float64Array(n + 1), c = new Float64Array(n + 1);
    for (let i = 0; i <= n; i++) { const j = (i % n) * 3; x[i] = P[j]!; y[i] = P[j + 1]!; z[i] = P[j + 2]!; if (i) c[i] = c[i - 1]! + Math.hypot(x[i]! - x[i - 1]!, y[i]! - y[i - 1]!); }
    const bend = Float32Array.from({ length: n }, (_, i) => { const h = i || n, ax = x[h]! - x[h - 1]!, ay = y[h]! - y[h - 1]!, bx = x[i + 1]! - x[i]!, by = y[i + 1]! - y[i]!; return Math.atan2(ax * by - ay * bx, ax * bx + ay * by); }), r: Route = { x, y, z, c, bend, n, len: c[n]!, v: q.v, kind }; if (!(r.len > 4)) continue; if (kind === "walk") walks[walks.length - 1] = r;
    const named = (q.k ?? []).map((k) => id.get(k)).filter((i): i is number => i !== undefined), pool = (named.length ? named : list(kind)).filter((i) => A[i]!.name !== "w_child"); if (!pool.length) continue;
    const share = pool.map((i) => A[i]!.share ?? SHARE[A[i]!.name] ?? 1), sum = share.reduce((a, b) => a + b, 0), pick = () => { let t = rnd() * sum, i = 0; while (i < pool.length - 1 && (t -= share[i]!) > 0) i++; return pool[i]!; };
    const want = Math.max(1, Math.round(q.n * (o.small ? 0.5 : 1) * (kind === "car" ? 1.5 : 1))), groups: number[] = []; for (let k = want; k > 0; ) { const t = rnd(), g = Math.min(k, kind !== "walk" ? 1 : t < 0.55 ? 1 : t < 0.88 ? 2 : 3); groups.push(g); k -= g; }
    const gap = r.len / groups.length; let at = rnd() * r.len;
    for (const g of groups) {
      at += gap * (0.55 + 0.9 * rnd()); const v = q.v * (0.85 + 0.3 * rnd()), mid = g > 1 ? (rnd() - 0.5) * 0.25 : kind === "walk" || kind === "jog" ? (rnd() - 0.5) * 1.2 : kind === "ride" ? (rnd() - 0.5) * 0.7 : 0, used = new Set<number>(); let lead: Agent | undefined;
      for (let m = 0; m < g; m++) {
        let a = pick(); const news = rnd() < 0.5 ? pool.filter((i) => !seen.has(i)) : []; if (news.length) a = news[Math.floor(rnd() * news.length)]!; for (let t = 0; t < 6 && (used.has(a) || (g > 1 && A[a]!.name.startsWith("push"))); t++) a = pick(); used.add(a); seen.add(a);
        const s = (((at + (rnd() - 0.5) * 0.5) % r.len) + r.len) % r.len, big = kind === "car" || kind === "bus", lat = mid + (m - (g - 1) / 2) * 0.72, sc = big || kind === "ride" ? 1 : 0.965 + 0.07 * rnd();
        agents.push({ a, own: a, r, s, i: 0, v, cur: v, lat, lat0: lat, aim: lat, vl: 0, yaw: 0, yv: 0, ph: (rnd(), rnd()), seed: tint(), sc, mpc: A[a]!.mpc * sc, x: 0, y: 0, z: 0, dx: 0, dy: 0, tx: 1, ty: 0, roll: 0, hl: big ? A[a]!.half[1] : kind === "ride" ? 0.9 : 0.25, hw: big ? A[a]!.half[0] : 0.3, cap: kind === "ride" ? 0.6 : 0, stuck: 0, free: 0, wait: 0, hold: 0, bump: 0, rev: 0, want: v, halt: false, held: false, heavy: big, ride: kind === "ride", lead, off: 0 }); const me = agents[agents.length - 1]!; if (lead) me.off = ((me.s - lead.s + r.len * 1.5) % r.len) - r.len / 2; else lead = me;
        const kid = A[a]!.name === "w_parent" ? id.get("w_child") : undefined; if (kid !== undefined) { const p = agents[agents.length - 1]!; p.v = p.cur = Math.min(p.v, 1.05); p.sc = 1; p.mpc = A[a]!.mpc; p.kid = { ...p, a: kid, own: kid, lat: lat + HAND, lat0: lat + HAND, seed: tint(), mate: p }; agents.push(p.kid); }   // hand in hand, on the left
      }
    }
  }
  // ---------- people who stand or sit somewhere
  const groups: Group[] = [], still = (x: number, y: number, z: number, dx: number, dy: number): Route => ({ x: Float64Array.of(x - dx, x, x + dx), y: Float64Array.of(y - dy, y, y + dy), z: Float64Array.of(z, z, z), c: Float64Array.of(0, 1, 2), bend: new Float32Array(2), n: 2, len: 2, v: 1.2, kind: "walk", open: true });
  const open = (p: number[]): Route => { const n = p.length / 3, x = new Float64Array(n), y = new Float64Array(n), z = new Float64Array(n), c = new Float64Array(n), bend = new Float32Array(n - 1); for (let i = 0; i < n; i++) { x[i] = p[i * 3]!; y[i] = p[i * 3 + 1]!; z[i] = p[i * 3 + 2]!; if (i) c[i] = c[i - 1]! + Math.hypot(x[i]! - x[i - 1]!, y[i]! - y[i - 1]!); } for (let i = 1; i < n - 1; i++) { const ax = x[i]! - x[i - 1]!, ay = y[i]! - y[i - 1]!, bx = x[i + 1]! - x[i]!, by = y[i + 1]! - y[i]!; bend[i] = Math.atan2(ax * by - ay * bx, ax * bx + ay * by); } return { x, y, z, c, bend, n: n - 1, len: c[n - 1]!, v: 1.2, kind: "walk", open: true }; };
  const NEED: Record<Role, ClipName[]> = { photo: ["photo"], pose: ["pose"], chat: ["talk"], look: ["look"], phone: ["phone"], guide: ["talk"], guard: ["look"], work: ["look"], sit: ["sit", "sitphone"] }, able = (a: number, r: Role) => NEED[r].some((c) => clipRow(a, c) >= 0);
  const settle = (sp: Spot, a: number) => {
    const sc = 0.965 + 0.07 * rnd(), v = 1.05 + 0.3 * rnd(), way = sp.way ?? still(sp.x, sp.y, sp.z, sp.dx, sp.dy), lat = (rnd() - 0.5) * 1.1, h = Math.atan2(sp.dx, -sp.dy);
    const g: Agent = { a, own: a, r: way, s: sp.at, i: 0, v, cur: 0, lat: 0, lat0: lat, aim: 0, vl: 0, yaw: 0, yv: 0, ph: FEET.walk!, seed: tint(), sc, mpc: A[a]!.mpc * sc, x: sp.x, y: sp.y, z: sp.z, dx: sp.dx, dy: sp.dy, tx: sp.dx, ty: sp.dy, roll: 0, hl: 0.25, hw: 0.3, cap: 0, stuck: 0, free: 0, wait: 0, hold: 0, bump: 0, rev: 0, want: 0, halt: true, held: false, heavy: false, ride: false, off: 0 };
    g.on = { sp, st: 2, t: 0, T: 1, h0: h, dh: 0, ph0: 0, dp: 0, x0: sp.x, y0: sp.y, clip: "idle", row: -1, cp: rnd() * 0.5, dir: 1, hold: 4 * rnd(), stay: 0 }; sp.who = g; agents.push(g);
  };
  if (clips) {
    const pool = list("walk").filter((i) => !["w_child", "w_parent", "w_guard", "w_cleaner", "w_gardener", "w_grad_f", "w_grad_m"].includes(A[i]!.name)), one = (sp: Spot, not: Set<number>) => {
      const named = (sp.k ?? []).map((k) => id.get(k)).filter((i): i is number => i !== undefined && able(i, sp.role)), P = named.length ? named : pool.filter((i) => able(i, sp.role)), F = P.filter((i) => !not.has(i)), L = F.length ? F : P; if (!L.length) return; let t = rnd() * L.reduce((q, i) => q + (A[i]!.share ?? 1), 0), k = 0; while (k < L.length - 1 && (t -= A[L[k]!]!.share ?? 1) > 0) k++; not.add(L[k]!); settle(sp, L[k]!); };
    const by = new Map<number, Group>();
    for (const q of visits?.spots ?? []) { let grp = by.get(q.g); if (!grp) { grp = { spots: [], one: false, left: 0, idle: 0 }; by.set(q.g, grp); groups.push(grp); } const r = q.r >= 0 ? walks[q.r] : undefined; grp.spots.push({ ...q, r, way: r ? open(q.p) : undefined, grp, who: undefined }); }
    for (const q of [...groups]) { q.one = q.spots.length > 1 && q.spots.length <= 5 && q.spots.every((e) => e.way); q.left = 6 + 34 * rnd(); if (!q.one) { groups.splice(groups.indexOf(q), 1); for (const e of q.spots) { const g: Group = { spots: [e], one: false, left: 6 + 50 * rnd(), idle: 0 }; e.grp = g; groups.push(g); } } const not = new Set<number>(); for (const e of q.spots) one(e, not); }
    const not = new Set<number>(); for (const [x, y, z, rot] of o.seats ?? []) { const a = (rot! * Math.PI) / 180, sp = { x: x!, y: y!, z: z!, dx: Math.sin(a), dy: -Math.cos(a), role: "sit" as Role, s0: 0, s1: 0, at: 1, grp: { spots: [], one: false, left: 1e9, idle: 0 } }; if (not.size > 6) not.clear(); one(sp, not); }
  }
  const N = agents.length, far2 = o.reach ?? 1, scaled = (q: Record<Kind, number>) => Object.fromEntries(Object.entries(q).map(([k, v]) => [k, v * far2])) as Record<Kind, number>, near_ = scaled(NEAR), far_ = scaled(FAR), close_ = scaled(CLOSE);

  // ---------- drawing ----------
  const uCold = { value: 0 }, uNight = { value: 0 }, uM = { value: tex }, uSun = { value: o.sunDir.clone() }, uDark = { value: 0.6 }, uPx = { value: 0.001 }; let sunSet = false;
  const defs = { FRAMES: meta.frames, BONES: meta.bones, SCALE: meta.scale.toFixed(9), BIKE_LIT: BIKE_LIT.toFixed(3) };
  const lit = (far: boolean, pane = false) => {
    const m = new THREE.MeshStandardMaterial(pane ? { vertexColors: true, roughness: 0.04, envMapIntensity: 1.25, transparent: true, opacity: 0.42, depthWrite: false, side: THREE.DoubleSide } : { vertexColors: true, roughness: 0.78, envMapIntensity: 0.8 }); o.csm.setupMaterial(m); const csm0 = m.onBeforeCompile; Object.assign(((m as { defines?: object }).defines ??= {}), defs, far ? { MV_FAR: 1 } : {});
    m.onBeforeCompile = (s, r) => {
      csm0.call(m, s, r); Object.assign(s.uniforms, { uM, uCold, uNight });
      s.vertexShader = s.vertexShader.replace("#include <common>", `#include <common>${SKIN}${DRESS}`).replace("#include <color_vertex>", "vColor.rgb=mvColour();").replace("#include <beginnormal_vertex>", "vec3 mvP=mvPose();vec3 objectNormal=normalize(mvN);").replace("#include <begin_vertex>", "vec3 transformed=mvP;");
      s.fragmentShader = s.fragmentShader.replace("#include <common>", "#include <common>\nvarying vec3 vLamp;varying vec2 vRM;").replace("#include <roughnessmap_fragment>", "#include <roughnessmap_fragment>\nif(vRM.x>.003)roughnessFactor=vRM.x;").replace("#include <metalnessmap_fragment>", "#include <metalnessmap_fragment>\nmetalnessFactor=max(metalnessFactor,vRM.y);").replace("#include <emissivemap_fragment>", "totalEmissiveRadiance+=vLamp;");
    };
    m.customProgramCacheKey = () => "mover" + far + pane; return m;
  };
  const shadow = (far: boolean) => {
    const m = new THREE.ShadowMaterial({ transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -6, fog: false, side: THREE.DoubleSide });
    Object.assign(m, { stencilWrite: true, stencilRef: 1, stencilFunc: THREE.NotEqualStencilFunc, stencilZPass: THREE.ReplaceStencilOp }); (m as { defines?: object }).defines = { ...defs, ...(far ? { MV_FAR: 1 } : {}) };
    m.onBeforeCompile = (s) => {
      Object.assign(s.uniforms, { uM, uSun, uDark });
      s.vertexShader = s.vertexShader.replace("#include <common>", `#include <common>${SKIN}\nuniform vec3 uSun;varying float vFade;`).replace("#include <beginnormal_vertex>", "vec3 objectNormal=vec3(0.,1.,0.);")
        .replace("#include <begin_vertex>", "vec3 transformed=mvPose();transformed-=uSun*((transformed.y-iA.z)/max(uSun.y,.11));transformed.y=iA.z+.02;vFade=1.-smoothstep(120.,260.,distance(transformed,cameraPosition));");
      s.fragmentShader = s.fragmentShader.replace("#include <common>", "#include <common>\nuniform float uDark;varying float vFade;").replace(/gl_FragColor\s*=\s*vec4\([^;]*;/, "gl_FragColor=vec4(0.,0.,.012,uDark*vFade*getShadowMask());");
    };
    m.customProgramCacheKey = () => "moverShadow" + far; return m;
  };
  /** the occlusion pass draws normals: without the figures in it the shade of what stands behind them lies on them and flickers as they walk */
  const nrm = (far: boolean) => {
    const m = new THREE.MeshNormalMaterial({ blending: THREE.NoBlending }); (m as { defines?: object }).defines = { ...defs, ...(far ? { MV_FAR: 1 } : {}) }; (m as { allowOverride?: boolean }).allowOverride = false;
    m.onBeforeCompile = (s) => { s.uniforms.uM = uM; s.vertexShader = s.vertexShader.replace("#include <common>", `#include <common>${SKIN}`).replace("#include <beginnormal_vertex>", "vec3 mvP=mvPose();vec3 objectNormal=normalize(mvN);").replace("#include <begin_vertex>", "vec3 transformed=mvP;"); };
    m.customProgramCacheKey = () => "moverNormal" + far; return m;
  };
  const norms = [nrm(false), nrm(true)];
  const mats = [lit(false), lit(true)], pane = lit(false, true), shades = [shadow(false), shadow(true)], root = new THREE.Group(); root.name = "movers"; root.matrixAutoUpdate = false; o.scene.add(root);
  const inst = (g: THREE.BufferGeometry, n: number): Inst => { const a = new Float32Array(n * 4), b = new Float32Array(n * 4), ia = new THREE.InstancedBufferAttribute(a, 4), ib = new THREE.InstancedBufferAttribute(b, 4); for (const [k, q] of [["iA", ia], ["iB", ib]] as const) { q.setUsage(THREE.DynamicDrawUsage); g.setAttribute(k, q); } return { a, b, ia, ib }; };
  const send = (s: Inst, n: number) => { s.ia.clearUpdateRanges(); s.ia.addUpdateRange(0, n * 4); s.ia.needsUpdate = true; s.ib.clearUpdateRanges(); s.ib.addUpdateRange(0, n * 4); s.ib.needsUpdate = true; };
  if (joints) for (const i of WK) { const a = A[i]!; for (const l of a.lod.slice(0, 2)) tuckArms(a.name, joints, meta.scale * a.k!, new Int16Array(a.bin!, l.pos, l.nv * 4), new Uint8Array(a.bin!, l.col, l.nv * 4), new Uint8Array(a.bin!, l.bid, l.nv * 4), new Uint8Array(a.bin!, l.bwt, l.nv * 4)); }
  const mk = (g: THREE.BufferGeometry, m: THREE.Material, order: number) => { const q = new THREE.Mesh(g, m); q.frustumCulled = false; q.matrixAutoUpdate = false; q.castShadow = false; q.receiveShadow = true; q.visible = false; q.userData.leaf = true; q.renderOrder = order; root.add(q); return q; };
  const cap = new Array<number>(A.length).fill(0); for (const g of agents) { cap[g.a]!++; const c = coldOf(A[g.a]!), j = c ? id.get(c) : undefined; if (j !== undefined) cap[j]!++; }
  const slots = A.map((a, i) => cap[i] ? a.lod.map((l, lv): Slot => {
    const g = new THREE.InstancedBufferGeometry(), n = l.nv, bin = a.bin!, far = lv === a.lod.length - 1 ? 1 : 0, raw = new Int16Array(bin, l.pos, n * 4), pos = new THREE.BufferAttribute(a.k === 1 ? raw : Float32Array.from(raw, (v, q) => (q % 4 === 3 ? v : v * a.k!)), 4);
    g.setAttribute("position", pos); g.setAttribute("aP", pos); g.setAttribute("aN", new THREE.BufferAttribute(new Int8Array(bin, l.nor, n * 4), 4, true)); g.setAttribute("aC", new THREE.BufferAttribute(new Uint8Array(bin, l.col, n * 4), 4, true));
    g.setAttribute("aB", new THREE.BufferAttribute(new Uint8Array(bin, l.bid, n * 4), 4)); g.setAttribute("aW", new THREE.BufferAttribute(new Uint8Array(bin, l.bwt, n * 4), 4, true)); g.setIndex(new THREE.BufferAttribute(new Uint16Array(bin, l.idx, l.ni), 1));
    const mesh = mk(g, mats[far]!, 0); mesh.userData.normal = norms[far]; const I = inst(g, cap[i]!); let glass: THREE.Mesh | undefined;
    if (l.gni) { const gg = new THREE.InstancedBufferGeometry(); for (const [k, q] of Object.entries(g.attributes)) gg.setAttribute(k, q); gg.setIndex(new THREE.BufferAttribute(new Uint16Array(bin, l.gidx!, l.gni), 1)); glass = mk(gg, pane, 3); }
    return { ...I, geo: g, n: 0, mesh, shade: mk(g, shades[far]!, 2), glass };
  }) : null);
  const quad = () => { const g = new THREE.InstancedBufferGeometry(); g.setAttribute("position", new THREE.Float32BufferAttribute([-1, 0, 1, 1, 0, 1, 1, 0, -1, -1, 0, -1], 3)); g.setIndex([0, 1, 2, 0, 2, 3]); return g; };
  // a soft dark patch under feet and wheels, in sun and shade alike
  const bg = quad(), bi = inst(bg, N), blobs = mk(bg, new THREE.ShaderMaterial({ transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -1, polygonOffsetUnits: -4,
    vertexShader: "attribute vec4 iA,iB;varying vec2 q;varying float k;void main(){q=position.xz;vec2 p=vec2(position.x,-position.z)*iB.xy;float c=cos(iA.w),s=sin(iA.w);p=vec2(p.x*c-p.y*s,p.x*s+p.y*c);vec3 w=vec3(iA.x+p.x,iA.z+.015,-iA.y-p.y);k=iB.z*(1.-smoothstep(40.,130.,distance(w,cameraPosition)));gl_Position=projectionMatrix*viewMatrix*vec4(w,1.);}",
    fragmentShader: "varying vec2 q;varying float k;void main(){vec2 e=1.-smoothstep(vec2(.25),vec2(1.),abs(q));gl_FragColor=vec4(0.,0.,0.,k*e.x*e.y);}" }), 1);
  // glare round the lamps at night: iA = place, direction angle; iB = size, colour
  const gcap = agents.reduce((n, g) => n + (g.heavy ? 4 : g.ride && g.seed <= BIKE_LIT ? 2 : 0), 0) || 1, gg = quad(), gi = inst(gg, gcap), glare = mk(gg, new THREE.ShaderMaterial({ transparent: true, depthWrite: false, side: THREE.DoubleSide, blending: THREE.AdditiveBlending, uniforms: { uNight, uPx },
    vertexShader: `attribute vec4 iA,iB;uniform float uNight,uPx;varying vec2 q;varying vec3 c;void main(){q=position.xz;vec4 p=viewMatrix*vec4(iA.x,iA.z,-iA.y,1.);vec3 e=cameraPosition-vec3(iA.x,iA.z,-iA.y);float d=length(e),f=max(0.,dot(e/d,vec3(sin(iA.w),0.,cos(iA.w))));
float r=max(iB.x*(.5+.5*f),d*uPx*2.2);p.xy+=q*r;p.z+=min(.25,d*.1);c=iB.yzw*smoothstep(.0,.35,f)*(.35+.65*f*f*f)*smoothstep(.15,.5,uNight)*exp(-d*.0035);gl_Position=projectionMatrix*p;}`,
    fragmentShader: "varying vec2 q;varying vec3 c;void main(){float r=length(q),k=max(0.,1.-r);gl_FragColor=vec4(c*(k*k*.16+exp(-r*r*38.)),1.);}" }), 5);
  // phones in the hands of those who stand
  const PHONES = 40, TOP = (meta.frames - 1) / meta.frames, dev = new Float32Array(12), mA = new THREE.Matrix4(), mB = new THREE.Matrix4(), vS = new THREE.Vector3(), pm0 = new THREE.MeshStandardMaterial({ color: 0x0b0c0e, roughness: 0.25, metalness: 0.2 }); o.csm.setupMaterial(pm0);
  const phones = new THREE.InstancedMesh(new THREE.BoxGeometry(0.075, 0.008, 0.155), pm0, PHONES); phones.rotation.x = -Math.PI / 2; phones.updateMatrix(); phones.matrixAutoUpdate = false; phones.frustumCulled = false; phones.count = 0; phones.visible = false; phones.userData.leaf = true; root.add(phones);
  const lamps: Lights = { n: 0, data: new Float32Array(LAMPS * 6) };
  let ng = 0;
  function lamp(g: Agent, a: Asset, h: number, d2: number, rear: boolean) {
    const L = a.lamps![rear ? 1 : 0], sg = rear ? -1 : 1, two = L[0] > 0.25 ? 2 : 1, fx = g.dx, fy = g.dy;   // the model faces -y: its x axis is (-fy, fx)
    for (let k = 0; k < two; k++) { const u = k ? -L[0] : L[0], j = ng * 4; if (ng >= gcap) break; ng++; gi.a[j] = g.x - fy * u - fx * L[1]; gi.a[j + 1] = g.y + fx * u - fy * L[1]; gi.a[j + 2] = g.z + L[2]; gi.a[j + 3] = rear ? h + Math.PI : h; gi.b[j] = g.ride ? 0.2 : rear ? 0.3 : 0.55; gi.b[j + 1] = rear ? 1.5 : 3.4; gi.b[j + 2] = rear ? 0.04 : 3.0; gi.b[j + 3] = rear ? 0.02 : 2.3; }
    if (d2 < 8100 && lamps.n < LAMPS) { const j = lamps.n++ * 6, D = lamps.data; D[j] = g.x - fx * L[1]; D[j + 1] = g.y - fy * L[1]; D[j + 2] = g.z + L[2]; D[j + 3] = fx * sg; D[j + 4] = fy * sg; D[j + 5] = (g.ride ? 2 : 0) + (rear ? 1 : 0); }
  }

  // ---------- motion ----------
  const P = { x: 0, y: 0, z: 0 }, P1 = { ...P }, P2 = { ...P };
  /** point of the route at s; the agent's own index makes the search a step or two */
  const point = (g: Agent, s: number, q: typeof P) => { const r = g.r, c = r.c; s = r.open ? Math.max(0, Math.min(r.len, s)) : ((s % r.len) + r.len) % r.len; let i = g.i; while (c[i + 1]! < s) i++; while (c[i]! > s) i--; const t = (s - c[i]!) / (c[i + 1]! - c[i]! || 1); q.x = r.x[i]! + (r.x[i + 1]! - r.x[i]!) * t; q.y = r.y[i]! + (r.y[i + 1]! - r.y[i]!) * t; q.z = r.z[i]! + (r.z[i + 1]! - r.z[i]!) * t; return i; };
  const place = (g: Agent, dt: number) => {
    const e = g.heavy ? g.hl * 0.58 : g.ride ? 0.8 : 0.5; g.i = point(g, g.s, P); let hi = g.s + e, lo = g.s - e; const w = g.on; if (w && g.r === w.sp.way) { const c = w.sp.at; if (w.st < 4 && g.s <= c) hi = Math.min(hi, c); if (w.st === 4 && g.s >= c) lo = Math.max(lo, c); if (hi - lo < 0.05) { hi += 0.03; lo -= 0.03; } } point(g, hi, P1); point(g, lo, P2);   /* the way may turn sharply at the place itself */ let dx = P1.x - P2.x, dy = P1.y - P2.y; const l = Math.hypot(dx, dy) || 1; dx /= l; dy /= l; g.tx = dx; g.ty = dy;
    const mx = g.heavy || g.ride ? (P1.x + P2.x) / 2 : P.x, my = g.heavy || g.ride ? (P1.y + P2.y) / 2 : P.y; g.x = mx - dy * g.lat; g.y = my + dx * g.lat; g.z = P.z;
    if (g.yaw) { const c = Math.cos(g.yaw), n = Math.sin(g.yaw), hx = dx * c - dy * n; dy = dy * c + dx * n; dx = hx; }
    if (g.ride && dt > 0) { const w = Math.asin(Math.max(-1, Math.min(1, g.dx * dy - g.dy * dx))) / dt, to = Math.max(-0.22, Math.min(0.22, (w * g.cur) / 9.8)); g.roll += (to - g.roll) * Math.min(1, dt * 4); }
    g.dx = dx; g.dy = dy;
  };
  for (const g of agents) place(g, 0);
  const H = 4096, CELL = 8, head = new Int32Array(H), next = new Int32Array(N), hash = (i: number, j: number) => ((i * 73856093) ^ (j * 19349663)) & (H - 1);
  const eye = { x: 0, y: 0, z: 0, dx: 1, dy: 0, hl: 0, r: 0.3, vx: 0, vy: 0, on: false }, cars = agents.filter((g) => g.heavy);
  /** speed that keeps clear of whoever is in the corridor ahead */
  function ahead(g: Agent, reach: number, gap: number) {
    let v = g.v; g.held = false; const i0 = Math.floor((g.x + g.dx * (g.hl + reach * 0.5)) / CELL), j0 = Math.floor((g.y + g.dy * (g.hl + reach * 0.5)) / CELL);
    let hit = false; const test = (x: number, y: number, hl: number, hw: number, along: number) => { const ex = x - g.x, ey = y - g.y, f = ex * g.dx + ey * g.dy; hit = false; if (f <= 0) return; const d = f - g.hl - hl; hit = d <= reach && Math.abs(ey * g.dx - ex * g.dy) <= g.hw + hw + (g.heavy ? 0.25 : 0.08); if (!hit) return; v = Math.min(v, Math.max(0, Math.max(0, along) + (d - gap) * 0.9)); };
    for (let i = i0 - 1; i <= i0 + 1; i++) for (let j = j0 - 1; j <= j0 + 1; j++) for (let k = head[hash(i, j)]!; k >= 0; k = next[k]!) { const q = agents[k]!; if (q === g) continue; const dot = q.dx * g.dx + q.dy * g.dy; if (!g.heavy && q.heavy && dot < 0.5) continue; const e = Math.abs(dot); test(q.x, q.y, q.hl * e + q.hw * (1 - e), q.hw * e + q.hl * (1 - e), q.cur * dot); if (hit && q.held) g.held = true; }
    if (eye.on) { const e = Math.abs(eye.dx * g.dx + eye.dy * g.dy); test(eye.x, eye.y, eye.r + eye.hl * e, eye.r + 0.05 + eye.hl * Math.sqrt(Math.max(0, 1 - e * e)), eye.vx * g.dx + eye.vy * g.dy); if (hit) g.held = true; }
    if (g.heavy) {   // the road ahead bends: slow down for the bend, and look for the visitor and other cars along the bend too
      for (let d = 3; d <= 12; d += 3) {
        point(g, g.s + g.hl + d, P1); point(g, g.s + g.hl + d - 1.5, P2); const ux = P1.x - P2.x, uy = P1.y - P2.y, l = Math.hypot(ux, uy) || 1, turn = Math.acos(Math.max(-1, Math.min(1, (ux * g.dx + uy * g.dy) / l)));
        if (turn > 0.12) v = Math.min(v, Math.max(2, Math.sqrt((2.2 * (d + g.hl)) / turn))); const free = d - 1.5 - gap, w = g.hw + 0.7;
        if (eye.on && (eye.x - P1.x) ** 2 + (eye.y - P1.y) ** 2 < (w + 0.6 + eye.r + eye.hl) ** 2) { g.held = true; v = Math.min(v, Math.max(0, free * 0.9)); }
        if (d < 9) for (const q of cars) if (q !== g && q.dx * g.dx + q.dy * g.dy > 0.3 && (q.x - P1.x) ** 2 + (q.y - P1.y) ** 2 < 4) { g.held ||= q.held; v = Math.min(v, Math.max(0, q.cur + (free - q.hl) * 0.9)); }
      }
    }
    return v;
  }
  /** where a point lies beside g's route: f metres ahead along it, l to the left of it, (tx, ty) the direction of the route there */
  const Q = { f: 0, l: 0, tx: 1, ty: 0 };
  function beside(g: Agent, x: number, y: number, back: number, reach: number) {
    const r = g.r, c = r.c; let i = g.i, lap = 0, best = 1e9; while (c[i]! + lap > g.s - back) if (--i < 0) { i = r.n - 1; lap -= r.len; }
    for (let first = true; ; first = false) {
      const ax = r.x[i]!, ay = r.y[i]!, len = c[i + 1]! - c[i]! || 1, tx = (r.x[i + 1]! - ax) / len, ty = (r.y[i + 1]! - ay) / len, end = c[i + 1]! + lap >= g.s + reach; let u = (x - ax) * tx + (y - ay) * ty; const l = (y - ay) * tx - (x - ax) * ty; if (u < 0 && !first) u = 0; if (u > len && !end) u = len;
      const d = Math.hypot(x - ax - tx * u, y - ay - ty * u); if (d < best) { best = d; Q.f = c[i]! + u + lap - g.s; Q.l = l < 0 ? -d : d; Q.tx = tx; Q.ty = ty; }
      if (end) return; if (++i === r.n) { i = 0; lap += r.len; }
    }
  }
  // the bodies in the way of one agent: the offsets beside the route they take up (comfortable a..b, just not touching c..d), the way left to them, their speed along the route
  type Block = { a: number; b: number; c: number; d: number; gap: number; va: number; vb: number; near: number }; const blocks = Array.from({ length: 40 }, (): Block => ({ a: 0, b: 0, c: 0, d: 0, gap: 0, va: 0, vb: 0, near: 0 })); let count = 0;
  /** the pace a walker wants: on the way to a place he slows down so as to stop there */
  const goal = (g: Agent) => (g.on?.st === 0 ? Math.min(g.v, 0.16 + 1.15 * Math.max(0, g.on.sp.at - g.s)) : g.v);
  const turnBy = (a: number, b: number) => Math.atan2(Math.sin(b - a), Math.cos(b - a)), rowAt = (g: Agent, c: ClipName) => clipRow(g.a, c);
  /** the next thing somebody does who stands there */
  function next_(g: Agent, v: Visit) {
    const R = v.sp.role, t = rnd(), took = v.clip === "photo", L: ClipName[] = R === "photo" ? (took ? (t < 0.45 ? ["photo"] : t < 0.75 ? ["look"] : ["idle"]) : ["photo"]) : R === "pose" ? (v.clip === "pose" && t < 0.45 ? ["idle"] : ["pose"]) : R === "chat" ? (t < 0.55 ? ["talk"] : t < 0.8 ? ["idle"] : ["look"]) : R === "phone" ? (t < 0.7 ? ["phone"] : ["look"]) : R === "guide" ? (t < 0.75 ? ["talk"] : ["look"]) : R === "sit" ? (rowAt(g, "sitphone") >= 0 && g.seed < 0.55 ? (t < 0.75 ? ["sitphone"] : ["sit"]) : ["sit"]) : t < 0.5 ? ["look"] : t < 0.8 ? ["idle"] : R === "look" && t < 0.9 ? ["phone"] : ["idle"];
    let c = L[0]!; if (rowAt(g, c) < 0) c = R === "sit" ? (c === "sit" ? "sitphone" : "sit") : "idle"; v.clip = c; v.row = rowAt(g, c); v.cp = 0; v.dir = 1; v.hold = c === "photo" ? 1.5 + 4 * rnd() : c === "phone" || c === "sitphone" ? 6 + 14 * rnd() : c === "pose" ? 1 + 3 * rnd() : 0;
  }
  const clear = (x: number, y: number) => !eye.on || (eye.x - x) ** 2 + (eye.y - y) ** 2 > (eye.r + eye.hl + 0.45) ** 2;
  /** start a turn on the spot by small steps, ending with the feet together */
  const turn = (g: Agent, v: Visit, st: number, dh: number) => { v.st = st; v.t = 0; v.h0 = Math.atan2(g.dx, -g.dy); v.dh = dh; v.T = 0.45 + Math.abs(dh) / 2.1; v.ph0 = g.ph; const d = (((FEET.walk! - g.ph) % 1) + 1) % 1; v.dp = d < 0.12 && Math.abs(dh) > 0.4 ? d + 1 : d; if (v.dp > 0.02) v.T = Math.max(v.T, v.dp * 1.05); v.x0 = g.x; v.y0 = g.y; };
  /** somebody at his place: true while this is all he does */
  function stand(g: Agent, v: Visit, dt: number): boolean {
    const sp = v.sp; if (v.st === 0) { if (g.r !== sp.way || g.s < sp.at - 0.06) return false; g.s = sp.at; g.cur = g.want = g.vl = g.yaw = g.yv = 0; g.halt = true; turn(g, v, 1, turnBy(Math.atan2(g.dx, -g.dy), Math.atan2(sp.dx, -sp.dy))); }
    if (v.st === 4) return false; g.cur = 0; g.halt = true;
    if (v.st === 1 || v.st === 3) {
      v.t = Math.min(v.T, v.t + dt); const e = v.t / v.T, k = e * e * (3 - 2 * e), h = v.h0 + v.dh * k; g.dx = Math.sin(h); g.dy = -Math.cos(h); g.tx = g.dx; g.ty = g.dy; g.ph = v.ph0 + v.dp * k; g.ph -= Math.floor(g.ph);
      if (v.st === 1) { const x = v.x0 + (sp.x - v.x0) * k, y = v.y0 + (sp.y - v.y0) * k; if (clear(x, y)) { g.x = x; g.y = y; } g.z = sp.z; }
      if (e >= 1) { if (v.st === 1) { v.st = 2; v.stay = 0; v.clip = "idle"; next_(g, v); } else { v.st = 4; g.s = sp.at; g.i = 0; g.lat = g.aim = g.vl = 0; g.wait = g.hold = 0; } } return true;
    }
    v.stay += dt; if (v.row < 0) { const cp = v.cp, hold = v.hold; next_(g, v); v.cp = Math.min(cp, CLIP[v.clip].in); v.hold += hold; }
    const c = CLIP[v.clip]; let p = v.cp + (v.dir * dt) / c.sec; if (v.hold > 0) { if (p >= c.in) v.hold -= dt; if (p > c.out) { p = c.out; v.dir = -1; } else if (v.dir < 0 && p < c.in) { p = c.in; v.dir = 1; } } else v.dir = 1; v.cp = p;
    if (p >= 1) { v.cp = 0; if (sp.way && sp.grp.left <= 0) { point(g, sp.at + 0.5, P1); point(g, sp.at, P2); turn(g, v, 3, turnBy(Math.atan2(g.dx, -g.dy), Math.atan2(P1.x - P2.x, -(P1.y - P2.y)))); } else next_(g, v); }
    return true;
  }
  const find = (r: Route, s: number) => { let a = 0, b = r.n - 1; while (a < b) { const m = (a + b + 1) >> 1; if (r.c[m]! <= s) a = m; else b = m - 1; } return a; };
  const onto = (g: Agent, r: Route, s: number) => { g.r = r; g.s = Math.max(0, Math.min(r.len - 1e-4, s)); g.i = find(r, g.s); };
  /** who is called to a place leaves the stream where the way to it begins, and comes back into it at its end */
  function change(g: Agent, v: Visit) {
    const sp = v.sp; if (g.r === sp.r) { const d = (((g.s - sp.s0) % g.r.len) + g.r.len) % g.r.len; if (d < 1) { g.lat0 = g.lat0 * 0.35; onto(g, sp.way!, d); } else if (d < g.r.len - 75) { g.on = undefined; if (sp.who === g) sp.who = undefined; } return; }
    if (v.st === 4) { if (sp.who === g && g.s > sp.at + 0.8) sp.who = undefined; if (g.s > g.r.len - 0.9) { const left = g.r.len - g.s; g.on = undefined; if (sp.who === g) sp.who = undefined; const Q = sp.grp.spots, m = Q.length; g.lat0 = m > 1 ? Math.max(-0.75, Math.min(0.75, (Q.indexOf(sp) - (m - 1) / 2) * 0.62)) : Math.max(-0.6, Math.min(0.6, g.lat0 / 0.35));   /* side by side */ const R = sp.r!; onto(g, R, (((sp.s1 - left) % R.len) + R.len) % R.len); } }
    else if (g.wait > 9) { g.wait = 0; v.st = 4; }   // somebody bars the way: goes on without
  }
  let look = 0;
  /** once in a while: who has to go, which place is free, who comes by */
  function gather(dt: number) {
    for (const q of groups) { const S = q.spots, here = S.filter((e) => e.who?.on?.st === 2).length; if (here) { q.left -= here === S.length ? dt : dt * 0.35; q.idle = 2 + 14 * rnd(); } else if (S.every((e) => !e.who)) q.idle -= dt; }
    if ((look -= dt) > 0) return; look = 0.4;
    const want = groups.filter((q) => q.idle <= 0 && q.spots.every((e) => !e.who && e.way && e.r)); if (!want.length) return;
    for (const q of want) {
      const f = q.spots[0]!, R = f.r!, D: [number, Agent][] = []; for (const g of agents) { if (g.r !== R || g.on || g.mate || g.kid || g.heavy || g.ride || g.cur < 0.5) continue; const d = (((f.s0 - g.s) % R.len) + R.len) % R.len; if (d > 3 && d < 70 && d < R.len * 0.6) D.push([d, g]); } const L = D.sort((a, b) => a[0] - b[0]).map((e) => e[1]);
      if (L.length < q.spots.length) continue; const used = new Set<Agent>(), S = [...q.spots].sort((a, b) => NEED[b.role].length - NEED[a.role].length || (a.role === "photo" ? -1 : 1)), to = S.map((e) => { const g = L.find((g) => !used.has(g) && able(g.a, e.role)); if (g) used.add(g); return g; }); if (to.some((g) => !g)) continue;
      S.forEach((e, i) => { const g = to[i]!; e.who = g; g.on = { sp: e, st: 0, t: 0, T: 1, h0: 0, dh: 0, ph0: 0, dp: 0, x0: 0, y0: 0, clip: "idle", row: -1, cp: 0, dir: 1, hold: 0, stay: 0 }; }); const R1 = f.role; q.left = q.spots.some((e) => e.role === "photo") ? 14 + 20 * rnd() : R1 === "chat" ? 30 + 60 * rnd() : 20 + 40 * rnd(); q.idle = 2 + 14 * rnd();
    }
  }
  /** Walkers, joggers and cyclists.  Everybody in the way takes up a range of offsets beside the route; the agent aims at the nearest offset that is free and slows down while he is not yet clear.
   *  Ranges come from where the others stand or mean to go beside the route, never from the agent's own momentary place, and the offset chosen before is cheaper than a new one:
   *  otherwise people step aside, find the way free, step back and tremble. */
  function steer(g: Agent, dt: number) {
    const left = g.kid ? HAND : 0, far = g.cap + BODY, look = g.ride ? 11 : g.v > 2 ? 9 : 5.5, time = g.ride ? 3 : 3.6; let to = goal(g), rush = false, fast = false, big = false, touch = false; count = 0;
    const put = (f: number, l: number, va: number, vb: number, ha: number, hb: number, pad: number, me: boolean, goes = 0, pace = va) => {
      const gap = me && f < 0 && touch ? 0 : Math.abs(f) - ha - far, near = g.v - pace; let T = 0;
      if (gap > 0) { if (f < 0) { T = gap / -near; if (!me || near > -2.5 || T > 1.2) return; } else { if (near < 0.15) { if (Math.abs(l - g.lat) < hb + BODY) to = Math.min(to, Math.max(0, va + (gap - 0.4) * 0.9)); return; } T = gap / near; if (T > time) return; } }
      if (me) { fast = Math.hypot(eye.vx, eye.vy) > 3; rush = fast || T < 0.7; } if (count === blocks.length) return;
      const at = l + vb * T + Math.max(-0.6 * T, Math.min(0.6 * T, goes)), q = blocks[count++]!, w = hb + BODY; q.c = at - w - left - 0.05; q.d = at + w + 0.05; q.a = q.c + 0.05 - pad + Math.max(-0.4, Math.min(0, vb * 0.3)); q.b = q.d - 0.05 + pad + Math.min(0.4, Math.max(0, vb * 0.3)); q.gap = f < 0 ? 1e9 : Math.max(0, gap); q.va = va; q.vb = vb; q.near = gap;
    };
    if (eye.on) { const R = look + 2.2 * Math.hypot(eye.vx, eye.vy); if ((eye.x - g.x) ** 2 + (eye.y - g.y) ** 2 < R * R) { beside(g, eye.x, eye.y, R * 0.7, R); touch = Math.hypot(eye.x - g.x, eye.y - g.y) < eye.hl + eye.r + far + 0.35; const e = Math.abs(eye.dx * Q.tx + eye.dy * Q.ty); put(Q.f, Q.l, eye.vx * Q.tx + eye.vy * Q.ty, eye.vy * Q.tx - eye.vx * Q.ty, eye.r + eye.hl * e, eye.r + eye.hl * Math.sqrt(Math.max(0, 1 - e * e)), g.ride ? 0.4 : 0.3, true); } }
    const mine = count; if (mine) { blocks[0]!.a -= g.bump; blocks[0]!.b += g.bump; } else g.bump = 0;
    if (g.free <= 0) { const i0 = Math.floor((g.x + g.tx * 3) / CELL), j0 = Math.floor((g.y + g.ty * 3) / CELL);
      for (let i = i0 - 1; i <= i0 + 1; i++) for (let j = j0 - 1; j <= j0 + 1; j++) for (let k = head[hash(i, j)]!; k >= 0; k = next[k]!) {
        const q = agents[k]!; if (q === g || q.mate === g) continue; const ex = q.x - g.x, ey = q.y - g.y, up = ex * g.tx + ey * g.ty, dot = q.tx * g.tx + q.ty * g.ty; if (up < -1.5 - q.hl || up > look + q.hl || Math.abs(ey * g.tx - ex * g.ty) > 6 || Math.abs(q.z - g.z) > 1.2) continue;
        const long = q.heavy ? q.hl : q.cap + BODY, wide = q.heavy ? q.hw : BODY, e = Math.abs(dot), n = Math.sqrt(Math.max(0, 1 - e * e));
        if (e < 0.75 && (q.heavy ? q.cur > 0.25 : !(q.mate ?? q).halt)) {   // ways that cross: who would be there later lets the other one pass
          const D = g.tx * q.ty - g.ty * q.tx, u = (ex * q.ty - ey * q.tx) / D, w = (ex * g.ty - ey * g.tx) / D, su = (wide + BODY + 0.15) / Math.abs(D) + g.cap, sw = (long + BODY + 0.15) / Math.abs(D); if (u < 0 || w < -sw || w > 9) continue;
          const tq = w / q.v, tg = u / g.v, out = tq + sw / q.v; if (tg + (g.seed < q.seed ? 0.1 : -0.1) < tq || (u - su) / g.v > out) continue; to = Math.min(to, Math.max(0, u - su) / Math.max(out, 0.2)); continue;
        }
        if (q.r === g.r) { let f = q.s - g.s; if (f > g.r.len / 2) f -= g.r.len; else if (f < -g.r.len / 2) f += g.r.len; Q.f = f; Q.l = q.lat; } else { beside(g, q.x, q.y, 3, look + 3); }
        if (q.heavy) big = true; put(Q.f, Q.l, q.cur * dot, 0, long * e + wide * n, wide * e + long * n, q.r === g.r && (q.lead ?? q) === (g.lead ?? g) ? 0.02 : g.ride || q.ride ? 0.2 : 0.12, false, (q.aim - q.lat) * dot, dot > 0.5 && !q.halt ? Math.max(q.cur, q.v) * dot : q.cur * dot);
      } }
    // ---------- which offset
    let bend = 0; for (let c = g.r.c, i = g.i + 1, k = 0; k < 4; k++, i++) { const j = i % g.r.n, b = g.r.bend[j]!; if (Math.abs(b) > Math.abs(bend)) bend = b; if (j && c[j]! > g.s + 4) break; }   // the sharpest turn of the next metres: so far inside it that the way runs backwards nobody can go
    const home = g.lat0, inside = (c: number) => { for (let i = 0; i < count; i++) if (c > blocks[i]!.a + 1e-3 && c < blocks[i]!.b - 1e-3) return true; return false; }; let aim = home, none = false;
    if (inside(home)) {
      const room = g.wait > 1.2 ? (big ? 3.6 : 2.3) : fast ? 1.8 : g.ride ? 1.4 : 1.15; let best = 1e9; none = true; const keep = mine && (fast || blocks[0]!.near < 1) ? 1.5 : 0.6;
      for (let i = 0; i < count; i++) for (let k = 0; k < 2; k++) {
        const c = k ? blocks[i]!.b : blocks[i]!.a; if (Math.abs(c - home) > room + (Math.abs(c - g.aim) < 0.2 ? 0.4 : 0) || inside(c) || c * bend > 0.6) continue; let cost = Math.abs(c - home) + keep * Math.abs(c - g.aim) + (k ? 0.1 : 0) + Math.max(0, k ? blocks[i]!.vb : -blocks[i]!.vb);   // no difference: to the right; behind somebody who crosses, not before him
        for (let j = 0; j < count; j++) { const q = blocks[j]!, m = (q.c + q.d) / 2; if (q.near < 0.3 && m > Math.min(c, g.lat) && m < Math.max(c, g.lat)) cost += j < mine ? 9 : 3; }   // not through somebody who is beside him already
        if (cost < best && (!o.open || o.open(g.x + g.tx * 1.5 - g.ty * (c - g.lat), g.y + g.ty * 1.5 + g.tx * (c - g.lat), g.z))) { best = cost; aim = c; none = false; }
      }
      if (none) aim = g.aim;
    } else { g.wait = 0; if (mine && !inside(g.aim)) aim = g.aim; }   // stepped aside for the visitor: back in line when he is past
    g.hold -= dt; if (Math.abs(aim - g.aim) > 0.15) { let bad = false; for (let i = 0; i < count; i++) if (g.aim > blocks[i]!.c && g.aim < blocks[i]!.d) bad = true; if (g.hold > 0 && !bad) aim = g.aim; else g.hold = 0.8; }   // no change of mind twice in a second
    if (aim * bend > 0.6) aim = 0.6 / bend; g.aim = aim;
    // ---------- how fast
    let who = -1; const slip = g.ride ? 0.9 : 0.65;
    for (let i = 0; i < count; i++) { const q = blocks[i]!; if (g.lat <= q.c || g.lat >= q.d) continue; const round = !none && (aim >= q.d - 0.01 || aim <= q.c + 0.01), d = round ? (aim > g.lat ? q.d - g.lat : g.lat - q.c) : 1.6, v = Math.max(0, q.va + Math.max(0, q.gap - (round ? 0.08 : g.ride ? 0.9 : 0.5)) / (d / slip + 0.1)); if (v < to) { to = v; who = i; } }
    if (g.lead && g.lead.r === g.r && to === g.v) { let d = g.lead.s + g.off - g.s; if (Math.abs(d) < 12) to *= 1 + Math.max(-0.15, Math.min(0.25, d * 0.3)); }   // back to the others of the group
    g.want += (to - g.want) * Math.min(1, dt * (to < g.want ? 8 : 2.5)); to = g.want;
    g.halt = to < (g.halt ? 0.3 : 0.1); if (g.halt) { to = 0; g.wait += dt; if (who >= mine || who < 0) { g.stuck += dt; if (g.stuck > 4) { g.stuck = 0; g.free = 2.5; } } } else g.stuck = 0;
    // a walker comes to rest with the feet together: the braking is chosen so that the step ends there
    let brake = g.ride ? 3.5 : 3; if (g.halt && !g.ride && g.cur > 0.05) { const need = (g.cur * g.cur) / 7; let d = ((((FEET[g.r.kind] ?? 0.26) - g.ph) % 0.5) + 0.5) % 0.5 * g.mpc; if (d < need) d += 0.5 * g.mpc; const room = who >= 0 ? blocks[who]!.gap - 0.1 : 1; if (d < room) brake = (g.cur * g.cur) / (2 * d); }
    g.cur += Math.max(-brake * dt, Math.min((g.ride ? 1.1 : 1.4) * dt, to - g.cur));
    // ---------- sideways: a damped spring with bounded force; the body turns to where it goes
    const w = count ? 3 : 1.8, F = rush ? 5 : g.ride ? 1.6 : 1.7, top = rush ? 1.5 : g.ride ? 0.3 + 0.22 * g.cur : 0.4 + 0.3 * g.cur; g.vl += Math.max(-F, Math.min(F, w * w * (aim - g.lat) - 2 * w * g.vl)) * dt; g.vl = Math.max(-top, Math.min(top, g.vl));
    const yaw = Math.max(-0.9, Math.min(0.9, Math.atan2(g.vl, Math.max(g.cur, g.ride ? 1.2 : 0.6)))); g.yv += (Math.max(-2.2, Math.min(2.2, (yaw - g.yaw) * 5)) - g.yv) * Math.min(1, dt * 12); g.yaw += g.yv * dt;
  }
  /** how far the skin of g is from the player's (below 0: inside), and the way out for g */
  const out = { x: 0, y: 0 };
  function apart(g: Agent) {
    const { hl, r } = eye; let best = 1e9;
    if (g.heavy) { const n = hl ? 4 : 0; for (let i = -n; i <= n; i++) { const t = n ? (hl * i) / n : 0, ex = eye.x + eye.dx * t - g.x, ey = eye.y + eye.dy * t - g.y, u = Math.abs(ex * g.dx + ey * g.dy) - g.hl, w = Math.abs(ey * g.dx - ex * g.dy) - g.hw; best = Math.min(best, u > 0 && w > 0 ? Math.hypot(u, w) : Math.max(u, w)); } return best - r - 0.01; }
    const pair = (px: number, py: number, qx: number, qy: number) => { const x = px - qx, y = py - qy, d = Math.hypot(x, y); if (d < best) { best = d; if (d > 1e-4) { out.x = x / d; out.y = y / d; } else { out.x = -g.ty; out.y = g.tx; } } };
    const onto = (t: number, h: number) => Math.max(-h, Math.min(h, t)), c = g.cap;
    for (let kid = 0; kid <= (g.kid ? 1 : 0); kid++) {
      const x = g.x - g.ty * HAND * kid, y = g.y + g.tx * HAND * kid;
      for (let k = -1; k <= 1; k += c ? 2 : 3) { const px = x + g.dx * c * k, py = y + g.dy * c * k, t = onto((px - eye.x) * eye.dx + (py - eye.y) * eye.dy, hl); pair(px, py, eye.x + eye.dx * t, eye.y + eye.dy * t); }
      if (c) { for (let k = -1; k <= 1; k += hl ? 2 : 3) { const qx = eye.x + eye.dx * hl * k, qy = eye.y + eye.dy * hl * k, t = onto((qx - x) * g.dx + (qy - y) * g.dy, c); pair(x + g.dx * t, y + g.dy * t, qx, qy); }
        const D = g.dx * eye.dy - g.dy * eye.dx; if (hl && Math.abs(D) > 1e-3) { const ex = eye.x - x, ey = eye.y - y, u = (ex * eye.dy - ey * eye.dx) / D, w = (ex * g.dy - ey * g.dx) / D; if (Math.abs(u) < c && Math.abs(w) < hl) { best = 0; const n = Math.hypot(ex, ey); if (n > 0.02) { out.x = -ex / n; out.y = -ey / n; } else { out.x = -g.ty; out.y = g.tx; } } } }
    }
    return best - BODY - r - 0.01;
  }
  /** the step itself.  Nobody ends it nearer to the player than touching (breast to breast and no way out sideways: he steps back a little first, longer each time); whoever already stands in him goes apart from him at a walking pace */
  function move(g: Agent, dt: number, d2: number) {
    const { s, lat, x, y, z, dx, dy, tx, ty, i, roll } = g, go = (a: number, b: number) => { g.s += a; if (g.r.open) g.s = Math.max(0, Math.min(g.r.len, g.s)); else if (g.s >= g.r.len) g.s -= g.r.len; else if (g.s < 0) g.s += g.r.len; g.lat += b; };
    const back = () => { g.s = s; g.lat = lat; g.x = x; g.y = y; g.z = z; g.dx = dx; g.dy = dy; g.tx = tx; g.ty = ty; g.i = i; g.roll = roll; }; let ds = Math.max(0, g.cur) * dt, dl = g.vl * dt;
    // beside a bend the way is longer or shorter than on the route itself: the body keeps the pace, not its point on the route
    const pace = () => { if (g.heavy || d2 > 4900 || Math.abs(lat) < 0.4 || !(ds > 0)) return; go(ds, 0); place(g, 0); const k = ds / (Math.hypot(g.x - x, g.y - y) || ds); back(); ds *= Math.max(0.3, Math.min(1.6, k)); };
    let sign = 1; const by = Math.hypot(x - eye.x, y - eye.y); if (!eye.on || by > g.hl + eye.hl + 2) { pace(); go(ds, dl); place(g, dt); }
    else {
      const was = apart(g); if (was > -0.005 && was < 0.3 && !g.heavy) {   // the last hand's breadth: what goes towards him is braked softly, first what of it goes sideways
        const f = out.x * tx + out.y * ty, l = out.y * tx - out.x * ty; let over = -(g.cur * f + g.vl * l) - Math.sqrt((g.ride ? 80 : 24) * Math.max(0, was)); if (over > 0) { if (g.vl * l < 0) { const k = Math.min(Math.abs(g.vl), over / Math.abs(l)); g.vl -= Math.sign(g.vl) * k; over -= k * Math.abs(l); } if (f < 0) g.cur = Math.max(0, g.cur + Math.max(0, over) / f); } ds = g.cur * dt; dl = g.vl * dt;
      }
      const ok = () => { place(g, dt); const d = apart(g); return d >= 0 || d > was - 1e-5; };
      if (was < -0.005 && !g.heavy) { const v = Math.min(0.8, 0.1 - 5 * was) * dt; go((out.x * tx + out.y * ty) * v, (out.y * tx - out.x * ty) * v); g.cur = g.vl = 0; place(g, dt); }
      else if (g.rev > 0) { const v = 0.35 * Math.min(1, 4 * g.rev) * dt, l = out.y * tx - out.x * ty; g.rev -= dt; g.cur = g.vl = 0; go(-v, l * v); if (!ok()) { back(); go(0, Math.sign(l) * v); if (!ok()) { back(); g.rev = 0; } } sign = -1; }
      else { pace(); go(ds, dl); if (!ok()) { back(); go(0, dl); if (ok()) g.cur = 0; else { back(); go(ds, 0); if (g.cur > 0.01 && ok()) g.vl = 0; else { back(); g.cur = g.vl = 0; if (g.wait > 0.5 && !g.heavy && out.x * tx + out.y * ty < -0.1) g.rev = Math.min(2, 0.4 + g.wait / 8); place(g, dt); if (apart(g) < Math.min(0, was)) { back(); g.yaw = Math.atan2(tx * dy - ty * dx, tx * dx + ty * dy); g.yv = 0; } } } } }
    }
    const way = Math.hypot(g.x - x, g.y - y); if (g.want > 0.3 && way < 0.05 * dt && eye.on && by < 3) g.bump = Math.min(1.5, g.bump + 0.5 * dt);   // held up by his elbow, as it happens on the inside of a bend: go round wider
    g.ph += (sign * way) / g.mpc;
    if (g.halt && way < 0.002 && !g.ride && !g.heavy) { const d = ((((FEET[g.r.kind] ?? 0.26) - g.ph + 0.25) % 0.5) + 0.5) % 0.5 - 0.25; g.ph += Math.max(-0.6 * dt, Math.min(0.6 * dt, d)); }
    g.ph -= Math.floor(g.ph);
  }
  const fr = new THREE.Frustum(), pm = new THREE.Matrix4(), sph = new THREE.Sphere();
  function update(dt: number, camera: THREE.Camera, who?: THREE.Vector3, body?: Body) {
    dt = Math.min(dt, 0.1); const cp = camera.position, night = uNight.value > 0.12; const me = who ?? cp, soft = Math.min(1, dt * 8);
    if (body) { Object.assign(eye, body); eye.vx += (body.dx * body.v - eye.vx) * soft; eye.vy += (body.dy * body.v - eye.vy) * soft; } else { eye.x = me.x; eye.y = -me.z; eye.hl = eye.vx = eye.vy = 0; eye.r = 0.3; }
    head.fill(-1); for (let k = 0; k < N; k++) { const g = agents[k]!, h = hash(Math.floor(g.x / CELL), Math.floor(g.y / CELL)); next[k] = head[h]!; head[h] = k; }
    fr.setFromProjectionMatrix(pm.multiplyMatrices(camera.projectionMatrix, camera.matrixWorldInverse)); for (const s of slots) if (s) for (const l of s) l.n = 0; let nb = 0; ng = 0; lamps.n = 0; uPx.value = 1 / ((camera.projectionMatrix.elements[5] || 1) * 700);
    if (!sunSet) { uSun.value.copy(o.sunDir); const l = o.csm.lights[0]; if (l) { const e = l.intensity * Math.max(0.02, o.sunDir.y); uDark.value = Math.min(0.72, e / (e + 1.55)); } }
    if (groups.length) gather(dt); let np = 0;
    for (let k = 0; k < N; k++) {
      const g = agents[k]!, kind = g.r.kind, dz = cp.y - g.z, d2 = (g.x - eye.x) ** 2 + (g.y - eye.y) ** 2 + dz * dz; eye.on = body ? Math.abs(body.z - g.z) < 1.6 : who ? Math.abs(who.y - g.z) < 1.2 : dz > 0.8 && dz < 2.4; const m = g.mate;
      if (m) { g.s = m.s; g.cur = m.cur; g.vl = m.vl; g.yaw = m.yaw; g.lat = m.lat + HAND; g.aim = m.aim + HAND; g.halt = m.halt; g.ph = m.ph; place(g, dt); }
      else if (!(g.on && stand(g, g.on, dt))) {
        let to = goal(g); if (g.on) change(g, g.on);
        if (g.free > 0) g.free -= dt;
        if (g.heavy) {
          if (g.free <= 0) { to = ahead(g, 7, 1.3); if (to < 0.15) { g.stuck += dt; if (g.stuck > 6) { g.stuck = 0; if (!g.held) g.free = 2.5; } } else g.stuck = 0; }   // two that wait for each other: one goes first
          g.cur += Math.max(-4.5 * dt, Math.min(1.3 * dt, to - g.cur));
        } else if (d2 < (g.ride ? 40000 : 4900)) steer(g, dt); else { g.cur = g.want = to; g.vl = g.yaw = g.yv = 0; g.halt = false; if (g.on) g.lat += (g.lat0 - g.lat) * Math.min(1, dt); }
        move(g, dt, d2);
      }
      const a = A[g.a]!, h = Math.atan2(g.dx, -g.dy), full = a.lod.length > 2 ? 1 : 0, far = d2 > near_[kind] ** 2 ? full + 1 : full && d2 > close_[kind] ** 2 ? 1 : 0;
      if (night && a.lamps && (g.heavy || g.seed <= BIKE_LIT) && d2 < 640000) { lamp(g, a, h, d2, false); lamp(g, a, h, d2, true); }
      if (d2 > far_[kind] ** 2) continue; sph.center.set(g.x, g.z + 1, -g.y); sph.radius = (g.heavy ? g.hl + 1 : 1.3) + (far > full ? 1 : 3); if (!fr.intersectsSphere(sph)) continue;
      const s = slots[g.a]![far]!, j = s.n++ * 4; s.a[j] = g.x; s.a[j + 1] = g.y; s.a[j + 2] = g.z; s.a[j + 3] = h; const v = g.on?.st === 2 && g.on.row >= 0 ? g.on : undefined; s.b[j] = v ? v.cp * TOP : g.ph; s.b[j + 1] = g.sc; s.b[j + 2] = (v ? v.row : g.a) + g.seed;
      if (v && d2 < 3600 && np < PHONES && clips!.device(wk.get(g.a)!, v.clip, v.cp * TOP, dev)) { mA.set(dev[0]!, dev[1]!, dev[2]!, dev[3]!, dev[4]!, dev[5]!, dev[6]!, dev[7]!, dev[8]!, dev[9]!, dev[10]!, dev[11]!, 0, 0, 0, 1); phones.setMatrixAt(np++, mB.makeRotationZ(h).setPosition(g.x, g.y, g.z).scale(vS.setScalar(g.sc)).multiply(mA)); }
      s.b[j + 3] = g.roll;
      if (d2 < 16900) { const q = nb++ * 4; bi.a[q] = g.x; bi.a[q + 1] = g.y; bi.a[q + 2] = g.z; bi.a[q + 3] = h; bi.b[q] = g.heavy ? a.half[0] * 1.15 : g.ride ? 0.24 : 0.36; bi.b[q + 1] = g.heavy ? a.half[1] * 1.1 : g.ride ? 0.95 : 0.5; bi.b[q + 2] = g.heavy ? 0.62 : g.ride ? 0.3 : 0.36; }
    }
    phones.count = np; phones.visible = np > 0; if (np) phones.instanceMatrix.needsUpdate = true;
    const dark = uDark.value > 0.01; for (const s of slots) if (s) for (const l of s) { const on = l.n > 0; l.mesh.visible = on; l.shade.visible = on && dark; l.geo.instanceCount = l.n; if (l.glass) { l.glass.visible = on; (l.glass.geometry as THREE.InstancedBufferGeometry).instanceCount = l.n; } if (on) send(l, l.n); }
    blobs.visible = nb > 0; bg.instanceCount = nb; if (nb) send(bi, nb); glare.visible = ng > 0; gg.instanceCount = ng; if (ng) send(gi, ng);
  }
  return {
    update, count: N, agents, groups, names: A.map((a) => a.name), uSun, uDark, lights: () => lamps,
    setCold(k) { uCold.value = Math.max(0, Math.min(1, k * 2 - 1)); for (const g of agents) { const c = k > 0.5 ? coldOf(A[g.own]!) : undefined; g.a = (c && id.get(c)) || g.own; if (g.on?.sp.role === "sit" && !able(g.a, "sit")) g.a = g.own; if (g.on) g.on.row = -1; g.mpc = A[g.a]!.mpc * g.sc; } },
    setNight(k) { uNight.value = k; },
    setSun(dir, strength) { sunSet = true; uSun.value.copy(dir); const e = 4.1 * strength * Math.max(0, dir.y); uDark.value = Math.min(0.72, (e / (e + 1.55 * Math.max(0.35, strength))) * Math.min(1, strength * 4)); },
  };
}
