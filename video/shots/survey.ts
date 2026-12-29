/** every viewpoint the modellers gave the rooms, one per second: SHOTS=survey, shot "v_<room id>" */
import { SHOTS } from "./cap.ts";
const w = window as any, V = (t: number) => { const v = w.inn().room.d.views, q = v[Math.min(v.length - 1, Math.round(t))]; return { p: q[1], l: q[2], fov: (2 * Math.atan(Math.tan((q[3] * Math.PI) / 360) / 1.5) * 180) / Math.PI }; };
for (const r of w.rooms()) SHOTS["v_" + r.id] = { len: 8, hour: 14, room: r.id, cam: V };
