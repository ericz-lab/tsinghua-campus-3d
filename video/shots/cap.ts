/** Steps the page by hand and sends the pictures out; helpers for camera paths and riders.  All of it runs in the page.
 *  Places are in Blender metres: x east, y north, z up (the page itself has x east, y up, z = -north). */
const w = window as any;
export type Cam = { p: number[]; l: number[]; fov?: number; roll?: number };
export type Over = number | ((t: number) => number);
export type Shot = {
  /** seconds */ len: number; season?: "sp" | "su" | "au" | "wi"; snow?: boolean; /** clock time */ hour?: Over; fov?: number;
  /** how far shadows reach, metres (260; more for views from high up) */ far?: Over; /** near plane, 0.15; 3 or more from high up, or far surfaces flicker */ near?: Over; /** brightness factor on the season's own */ expo?: Over;
  /** haze: factor on the season's own fog density */ fog?: Over;
  /** a rider: where the run starts and the way to keep to; the run-up in seconds happens before the first frame */ ride?: Ride;
  /** a room behind a door (rooms.json id): the camera is then in the room's own metres, x right, y inwards from the door, z up */ room?: string;
  /** before the first frame */ start?: () => Promise<void> | void;
  /** once per frame before the page steps; t in seconds */ frame?: (t: number, dt: number) => void;
  /** camera at time t.  With `ride`, r is the rider this very frame */ cam: (t: number, r: Rider) => Cam;
};
export type Rider = { x: number; y: number; z: number; /** compass: radians, 0 = north, clockwise */ head: number; /** the same, evened out for the camera */ way: number; v: number; mode: string; trick: string; air: string };
export type Ride = {
  mode: "skates" | "bike" | "board" | "foot"; who?: "m" | "f"; /** the way, Blender x,y; starts at the first point, looking at the second */ path: [number, number][];
  /** wanted speed m/s, a number or over time */ v: number | ((t: number) => number); fast?: boolean; /** seconds ridden before the first frame */ runup?: number;
  /** [second, key] as pressed in the page: "g", "q", "1" ...; " 0.6" = jump charged for that many seconds.  Counted from the first frame; negative = in the run-up */ keys?: [number, string][];
  /** at this second the rider stops pushing */ coast?: number;
};
export const SHOTS: Record<string, Shot> = (w.SHOTS = {});
const sleep = (ms: number) => new Promise((r) => setTimeout(r, ms));
const { THREE, camera, orbit, renderer, csm, S, scene } = w;
let shot: Shot | null = null, now = 0, buf: Uint8Array | null = null;
if (!w.__orbit) {
  w.__orbit = true; orbit.enabled = false; orbit.update = () => w.CAMSTEP?.(); const u0 = S.update; // shadows follow every frame, not every third
  S.update = (c: any) => { u0(c); csm.update(); renderer.shadowMap.needsUpdate = true; };
}
const V = (p: number[]) => new THREE.Vector3(p[0], p[2], -p[1]!);
const rider: Rider = { x: 0, y: 0, z: 0, head: 0, way: 0, v: 0, mode: "", trick: "", air: "" };
const turn = (a: number) => Math.atan2(Math.sin(a), Math.cos(a));
export function aim() {
  const c = shot?.cam?.(now, rider); if (!c) return; camera.position.copy(V(c.p)); camera.up.set(0, 1, 0); camera.lookAt(V(c.l)); if (c.roll) camera.rotateZ((-c.roll * Math.PI) / 180);
  const f = c.fov ?? shot!.fov ?? 45; if (Math.abs(camera.fov - f) > 1e-4) { camera.fov = f; camera.updateProjectionMatrix(); csm.updateFrustums(); } camera.updateMatrixWorld();
}
w.CAMSTEP = aim;
/** natural cubic spline through [t, value]: smooth speed and acceleration.  Rows may hold any count of numbers */
export function spline(k: [number, number[]][]): (t: number) => number[] {
  const n = k.length, T = k.map((q) => q[0]), dim = k[0]![1].length, M = Array.from({ length: dim }, (_, d) => {
    const y = k.map((q) => q[1][d]!), m = new Float64Array(n), c = new Float64Array(n), e = new Float64Array(n);
    for (let i = 1; i < n - 1; i++) { const a = T[i]! - T[i - 1]!, b = T[i + 1]! - T[i]!, r = 6 * ((y[i + 1]! - y[i]!) / b - (y[i]! - y[i - 1]!) / a), g = 2 * (a + b) - a * c[i - 1]!; c[i] = b / g; e[i] = (r - a * e[i - 1]!) / g; }
    for (let i = n - 2; i > 0; i--) m[i] = e[i]! - c[i]! * m[i + 1]!; return { y, m };
  });
  return (t) => { t = Math.max(T[0]!, Math.min(T[n - 1]!, t)); let i = 0; while (i < n - 2 && t > T[i + 1]!) i++; const h = T[i + 1]! - T[i]!, a = (T[i + 1]! - t) / h, b = 1 - a; return M.map(({ y, m }) => a * y[i]! + b * y[i + 1]! + (((a ** 3 - a) * m[i]! + (b ** 3 - b) * m[i + 1]!) * h * h) / 6); };
}
/** a flight: keys of [t, eye xyz, look-at xyz, fov?].  `bank` leans into the turns, degrees per (m/s2) */
export function fly(keys: [number, [number, number, number], [number, number, number], number?][], bank = 0, fov = 45): (t: number) => Cam {
  const f = spline(keys.map(([t, p, l, a]) => [t, [...p, ...l, a ?? fov]])), D = 0.15;
  return (t) => { const q = f(t), p = q.slice(0, 3), l = q.slice(3, 6); let roll = 0; if (bank) { const a = f(t - D), b = f(t + D), ax = (a[0]! + b[0]! - 2 * q[0]!) / D / D, ay = (a[1]! + b[1]! - 2 * q[1]!) / D / D, dx = l[0]! - p[0]!, dy = l[1]! - p[1]!, n = Math.hypot(dx, dy) || 1; roll = Math.max(-14, Math.min(14, (bank * (ax * dy - ay * dx)) / n)); } return { p, l, fov: q[6], roll }; };
}
/** camera that goes along with the rider: `az` degrees round the figure (0 = behind, 90 = at the rider's right, 180 = in front), `d` metres away, `h` metres above the ground, `up` height looked at, `lead` metres looked ahead */
export const beside = (o: { az: number; d: number; h: number; up?: number; lead?: number; fov?: number }) => (r: Rider): Cam => { const a = r.way + Math.PI + (-o.az * Math.PI) / 180, L = o.lead ?? 0; return { p: [r.x + Math.sin(a) * o.d, r.y + Math.cos(a) * o.d, r.z + o.h], l: [r.x + Math.sin(r.way) * L, r.y + Math.cos(r.way) * L, r.z + (o.up ?? 1)], fov: o.fov }; };
export const ease = (t: number, a = 0, b = 1) => { const x = Math.max(0, Math.min(1, (t - a) / (b - a))); return x * x * (3 - 2 * x); };
export const mix = (a: number, b: number, k: number) => a + (b - a) * k;

// ---------- the rider ----------
let seg = 0, held: [number, number][] = [], due: [number, string][] = [], lost = 0;
const press = (q: string, down: boolean) => dispatchEvent(new KeyboardEvent(down ? "keydown" : "keyup", { code: "Space", key: q, bubbles: true }));
function steer(R: Ride, t: number, dt: number) {
  const P = R.path, k = w.skate, x = k.at.x, y = -k.at.z, v = k.speed; const near = (i: number) => { const [ax, ay] = P[i]!, [bx, by] = P[i + 1]!, L = (bx - ax) ** 2 + (by - ay) ** 2, u = Math.max(0, Math.min(1, ((x - ax) * (bx - ax) + (y - ay) * (by - ay)) / L)); return [u, Math.hypot(ax + (bx - ax) * u - x, ay + (by - ay) * u - y)] as const; };
  while (seg < P.length - 2 && (near(seg)[0] >= 1 || near(seg + 1)[1] < near(seg)[1])) seg++; let [u, off] = near(seg), i = seg, left = 1.6 + v * 0.55; lost = Math.max(lost, off);
  let px = 0, py = 0; for (;;) { const [ax, ay] = P[i]!, [bx, by] = P[i + 1]!, L = Math.hypot(bx - ax, by - ay), r = L * (1 - u); if (left <= r || i === P.length - 2) { const q = u + left / L; px = ax + (bx - ax) * q; py = ay + (by - ay) * q; break; } left -= r; u = 0; i++; }
  const want = Math.atan2(px - x, -(py - y)), T = { skates: [4.8, 8.4], bike: [6.2, 11.5], board: [4.4, 7.6], foot: [1.8, 5.6] }[R.mode]!, sp = typeof R.v === "number" ? R.v : R.v(t);
  w.AUTO = { steer: Math.max(-1, Math.min(1, turn(want - k.heading) * 2.4)), gas: t >= (R.coast ?? 1e9) ? 0 : Math.min(1, sp / T[R.fast ? 1 : 0]!), fast: R.fast }; void dt;
  while (due.length && due[0]![0] <= t) { const [at, q] = due.shift()!; if (q[0] === " ") { press(" ", true); held.push([at + Number(q.slice(1) || 0.3), 0]); } else k.press(q); } while (held.length && held[0]![0] <= t) { held.shift(); press(" ", false); }
}
function look(dt: number) { const k = w.skate, s = k.debug.state(); rider.x = k.at.x; rider.y = -k.at.z; rider.z = s.base; rider.head = turn(Math.PI - k.heading); rider.way += turn(rider.head - rider.way) * (dt ? 1 - Math.exp(-dt * 3.5) : 1); rider.v = k.speed; rider.mode = s.mode; rider.trick = s.trick; rider.air = s.air; }
async function mountUp(R: Ride) {
  const [a, b] = [R.path[0]!, R.path[1]!], head = Math.atan2(b[0] - a[0], -(b[1] - a[1])); camera.position.set(a[0], 1.7, -a[1]); camera.lookAt(b[0], 1.7, -b[1]); camera.updateMatrixWorld(); w.pickLod(); await load();
  if (w.skate?.on) await w.skate.ride(R.mode); else await w.onWay(R.mode); const k = w.skate; if (!k.full) k.press("v"); if ((w.__who ??= "m") !== (R.who ?? "m")) { k.press("p"); w.__who = R.who ?? "m"; for (let i = 0; i < 400 && !k.debug.fig(); i++) await sleep(10); await sleep(600); }
  if (!k.__own) { k.__own = true; const u0 = k.update; k.update = (dt: number) => { u0(dt); look(dt); aim(); }; }
  for (let i = 0, n = 0; i < 6000 && n < 5; i++) { w.FLOOR.step(a[0], -a[1]); n = w.FLOOR.ready ? n + 1 : 0; if (i % 30 === 0) await sleep(0); }
  k.place(a[0], -a[1], head); seg = 0; lost = 0; held = []; due = [...(R.keys ?? [])].sort((p, q) => p[0] - q[0]); w.AUTO = null; k.update(1 / 60); look(0);
}

/** waits until every fine tile round the camera is in, and the ground under the rider is known */
export async function load() { for (let i = 0; i < 3000 && w.pending(); i++) await sleep(15); await w.settled(); if (shot?.ride && w.skate?.on) for (let i = 0; i < 4000 && !w.FLOOR.ready; i++) w.FLOOR.step(w.skate.at.x, w.skate.at.z); }
let clock = 0; const step = (dt: number) => { clock += dt * 1000; w.tick(clock); };
const SKYG: Record<string, number[]> = { sp: [0.22, 0.23, 0.13], su: [0.2, 0.21, 0.13], au: [0.21, 0.19, 0.12], wi: [0.62, 0.66, 0.74] };
/** into a room, or out of the last one.  The visitor's own figure is not wanted in the picture, and the camera is ours */
async function indoors(id?: string) {
  const at = w.inn?.();
  if (!id) { if (!at?.on) return; at.leave(); for (let i = 0; i < 1000 && !w.skate?.on; i++) await sleep(20); w.offWay(); return; }
  if (at?.room?.d.id !== id) { await w.enter(w.rooms().find((r: any) => r.id === id)); if (w.inn()?.room?.d.id !== id) throw new Error("the room did not open: " + id); }
  const n = w.inn(); if (!n.__own) { n.__own = true; const u0 = n.update; n.update = (dt: number) => { u0(dt); if (!n.on) return; n.room.scene.traverse((o: any) => { if (o.isSkinnedMesh) o.visible = false; }); w.CAMSTEP(); }; }
}
async function begin(s: Shot) {
  shot = null; await indoors(s.room); shot = s; now = 0; w.AUTO = null; if (w.skate?.on && !s.ride) w.offWay();
  if (S.now !== (s.season ?? "su")) await S.set(s.season ?? "su"); S.snowfall(!!s.snow); w.setSun(val(s.hour, 15.6)); fog0 = scene.fog.density; expo0 = renderer.toneMappingExposure; air(s); w.skyMat.uniforms.uSgc?.value.setRGB(...SKYG[s.season ?? "su"]!);
  if (s.ride) await mountUp(s.ride); await s.start?.(); const R = s.ride; if (R) { const n = Math.round((R.runup ?? 3) * 60); for (let i = 0; i < n; i++) { const t = (i - n) / 60; now = 0; steer(R, t, 1 / 60); w.skate.update(1 / 60); if (i % 10 === 0) { w.pickLod(); await load(); } } }
  if (s.room) { for (let i = 0; i < 30; i++) step(1 / 60); await sleep(300); return; } aim(); w.pickLod(); await load(); if (!R) for (let i = 0; i < 12; i++) { step(1 / 60); await load(); }
}
const pre = (s: Shot, t: number, dt: number) => { now = t; if (s.ride) steer(s.ride, t, dt); s.frame?.(t, dt); air(s); };
/** the picture, brought down to 1920x1080 on the graphics card (each pixel = the mean of 2x2 or more), so that far less has to be read back and sent */
let half: WebGLFramebuffer[] | null = null, sizes: number[][] = [];
function send() {
  const g = renderer.getContext() as WebGL2RenderingContext; if (g.isContextLost()) throw new Error("the graphics card dropped the page (out of memory?): pictures would be black"); const W = g.drawingBufferWidth, H = g.drawingBufferHeight; for (let e = 0; (e = g.getError()); ) if (!w.__glerr) { w.__glerr = e; console.log("# the page itself left a WebGL error: " + e); }
  if (!half) { half = []; for (let a = W, b = H; a > 1920; ) { a /= 2; b /= 2; const f = g.createFramebuffer()!, r = g.createRenderbuffer(); g.bindRenderbuffer(g.RENDERBUFFER, r); g.renderbufferStorage(g.RENDERBUFFER, g.RGBA8, a, b); g.bindFramebuffer(g.FRAMEBUFFER, f); g.framebufferRenderbuffer(g.FRAMEBUFFER, g.COLOR_ATTACHMENT0, g.RENDERBUFFER, r); half.push(f); sizes.push([a, b]); } g.bindRenderbuffer(g.RENDERBUFFER, null); }
  let from: WebGLFramebuffer | null = null, w0 = W, h0 = H; half.forEach((f, i) => { const [a, b] = sizes[i]!; g.bindFramebuffer(g.READ_FRAMEBUFFER, from); g.bindFramebuffer(g.DRAW_FRAMEBUFFER, f); g.disable(g.SCISSOR_TEST); g.blitFramebuffer(0, 0, w0, h0, 0, 0, a!, b!, g.COLOR_BUFFER_BIT, g.LINEAR); from = f; w0 = a!; h0 = b!; });
  buf ??= new Uint8Array(w0 * h0 * 4); g.bindFramebuffer(g.FRAMEBUFFER, from); g.readPixels(0, 0, w0, h0, g.RGBA, g.UNSIGNED_BYTE, buf); const e = g.getError(); if (e) throw new Error("reading the picture back: WebGL error " + e); g.bindFramebuffer(g.FRAMEBUFFER, null); renderer.resetState();
  return fetch("/frame", { method: "POST", body: buf });
}
let fog0 = 0, expo0 = 1; const val = (o: Over | undefined, d: number) => (typeof o === "function" ? o(now) : o ?? d);
/** what may change during a shot: shadows' reach, near plane, haze, brightness */
function air(s: Shot) {
  if (typeof s.hour === "function") { w.setSun(s.hour(now)); fog0 = scene.fog.density; expo0 = renderer.toneMappingExposure; }
  const far = val(s.far, 260), near = val(s.near, 0.15); if (Math.abs(csm.maxFar - far) > 0.5 || camera.near !== near) { csm.maxFar = far; camera.near = near; camera.updateProjectionMatrix(); csm.updateFrustums(); }
  scene.fog.density = fog0 * val(s.fog, 1); renderer.toneMappingExposure = expo0 * val(s.expo, 1);
}
const get = (n: string) => { const s = SHOTS[n]; if (!s) throw new Error("no shot " + n + "; there are " + Object.keys(SHOTS)); return s; };
w.CAP = {
  async render(name: string, fps: number, secs?: number) {
    const s = get(name), t0 = performance.now(); await begin(s); const n = Math.round((secs ?? s.len) * fps), t1 = performance.now(); let last: Promise<unknown> = Promise.resolve();
    for (let i = 0; i < n; i++) { pre(s, i / fps, 1 / fps); await last; step(1 / fps); last = send(); await load(); if (i % 300 === 299) console.log(`# ${name} ${i + 1}/${n}`); }
    await last; return { frames: n, setup: Math.round(t1 - t0), ms: +((performance.now() - t1) / n).toFixed(1), off: +lost.toFixed(2) };
  },
  /** n pictures spread over the shot; a ride is really ridden in between.  Answers the times, and for a ride where the rider is, how fast, what trick, and the greatest distance from the path */
  async sheet(name: string, n: number, from = 0, to?: number) {
    const s = get(name); await begin(s); const end = to ?? s.len, at = Array.from({ length: n }, (_, i) => Math.round((from + ((end - from) * i) / Math.max(1, n - 1)) * 60)), out: unknown[] = []; let i = 0;
    for (const f of at) { if (s.ride || s.frame) for (; i < f - 2; i++) { pre(s, i / 60, 1 / 60); w.skate?.on && w.skate.update(1 / 60); w.mv.update(1 / 60, camera, w.skate?.on ? w.skate.at : undefined); if (i % 10 === 0) { w.pickLod(); await load(); } } i = Math.max(i, f - 2); for (; i <= f; i++) { pre(s, i / 60, 1 / 60); step(1 / 60); if (i < f) await load(); else await send(); } out.push(s.ride ? [+(f / 60).toFixed(2), +rider.x.toFixed(1), +rider.y.toFixed(1), +rider.v.toFixed(1), rider.trick || rider.air] : +(f / 60).toFixed(2)); }
    return s.ride ? { rows: out, off: +lost.toFixed(2) } : out;
  },
  /** goes along the camera path and lists what is crossed (hit) or nearer than 1.2 m in the way of travel; leaves of trees are named too */
  async check(name: string, dt = 0.1) {
    const s = get(name); await begin(s); const ray = new THREE.Raycaster(), out: string[] = [], n = Math.round(s.len * 60), every = Math.max(1, Math.round(dt * 60)); let a: any = null;
    for (let i = 0; i <= n; i++) { pre(s, i / 60, 1 / 60); if (s.ride) w.skate.update(1 / 60); else aim(); if (i % every) continue; if (!s.room && i % (every * 5) === 0) { w.pickLod(); await load(); } const b = camera.position.clone(); if (a && a.distanceTo(b) > 1e-3) { const d = b.clone().sub(a), L = d.length(); for (const side of [0, 1, -1]) { const dir = d.clone().normalize(); if (side) dir.set(-dir.z * side, 0, dir.x * side).normalize(); ray.set(b.clone().sub(side ? new THREE.Vector3() : d), dir); ray.near = 0; ray.far = side ? 0.8 : L + 1.2; ray.camera = camera;
      const objs: any[] = []; (s.room ? w.inn().room.scene : scene).traverseVisible((o: any) => { if (!o.isMesh || o.material?.isShaderMaterial || /^(blade|fallen|board_.*)$/.test(o.material?.name ?? "") || o.geometry?.isInstancedBufferGeometry || o.isSkinnedMesh) return; const bs = o.boundingSphere ?? (o.geometry.boundingSphere || (o.geometry.computeBoundingSphere(), o.geometry.boundingSphere)); if (!bs) return; const c = bs.center.clone().applyMatrix4(o.matrixWorld); if (c.distanceTo(b) < bs.radius + L + 2) objs.push(o); });
      const h = ray.intersectObjects(objs, false)[0]; if (h) out.push(`${(i / 60).toFixed(2)}s ${side ? "beside" : h.distance <= L ? "HIT" : "ahead"} ${h.distance.toFixed(2)}m ${h.object.material.name} at ${h.point.x.toFixed(1)},${(-h.point.z).toFixed(1)},${h.point.y.toFixed(1)}`); } } a = b; if (i % 60 === 0) await sleep(0); }
    return out.slice(0, 60);
  },
};
