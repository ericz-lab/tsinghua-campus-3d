/** What a body cannot pass: outlines taken from the real geometry (web/walls_make.ts -> walls.bin) and the trunks of the trees (trunks.json).
 *  Every piece of outline is solid from `lo` to `top` (metres above the campus zero), free ground is on its left.  x and z are three.js axes everywhere here. */
export type Tree = { k: string; x: number; y: number; s: number; v?: number; z?: number };
/** the way out of the deepest thing: unit direction and depth */
export type Push = { x: number; z: number; d: number };
export type Walls = ReturnType<typeof make>;
const CELL = 4, MAGIC = 0x314c4157;

/** things in square cells, packed: for cell c the items at[c] .. at[c + 1] */
function pack(n: number, box: (i: number) => [number, number, number, number], over?: (i: number, x: number, z: number) => boolean) {
  let x0 = 1e9, z0 = 1e9, x1 = -1e9, z1 = -1e9; for (let i = 0; i < n; i++) { const b = box(i); x0 = Math.min(x0, b[0]); z0 = Math.min(z0, b[1]); x1 = Math.max(x1, b[2]); z1 = Math.max(z1, b[3]); }
  if (!n) x0 = z0 = x1 = z1 = 0; x0 = Math.floor(x0 / CELL); z0 = Math.floor(z0 / CELL); const w = Math.floor(x1 / CELL) - x0 + 1, h = Math.floor(z1 / CELL) - z0 + 1, at = new Int32Array(w * h + 1);
  const each = (i: number, f: (c: number) => void) => { const b = box(i), i0 = Math.floor(b[0] / CELL), i1 = Math.floor(b[2] / CELL), j0 = Math.floor(b[1] / CELL), j1 = Math.floor(b[3] / CELL), many = i1 > i0 && j1 > j0; for (let j = j0; j <= j1; j++) for (let k = i0; k <= i1; k++) if (!many || !over || over(i, (k + 0.5) * CELL, (j + 0.5) * CELL)) f((j - z0) * w + k - x0); };
  for (let i = 0; i < n; i++) each(i, (c) => at[c + 1]!++); for (let c = 0; c < w * h; c++) at[c + 1]! += at[c]!; const item = new Int32Array(at[w * h]!), fill = at.slice(); for (let i = 0; i < n; i++) each(i, (c) => (item[fill[c]!++] = i));
  const mark = new Int32Array(n); let turn = 0;
  /** every item whose cell touches the box, once */
  return (ax: number, az: number, bx: number, bz: number, f: (i: number) => void) => { turn++; const i0 = Math.max(0, Math.floor(ax / CELL) - x0), i1 = Math.min(w - 1, Math.floor(bx / CELL) - x0), j0 = Math.max(0, Math.floor(az / CELL) - z0), j1 = Math.min(h - 1, Math.floor(bz / CELL) - z0); for (let j = j0; j <= j1; j++) for (let k = i0; k <= i1; k++) for (let e = at[j * w + k]!, z = at[j * w + k + 1]!; e < z; e++) { const q = item[e]!; if (mark[q] !== turn) { mark[q] = turn; f(q); } } };
}

export function make(b: ArrayBuffer, trunks: Record<string, [number, number]>, trees: readonly Tree[]) {
  const [magic, nc, np] = new Int32Array(b, 0, 3) as unknown as [number, number, number]; if (magic !== MAGIC) throw new Error("walls.bin: not a walls file");
  let o = 16; const cx = new Int32Array(b, o, nc), cy = new Int32Array(b, (o += nc * 4), nc), cn = new Uint16Array(b, (o += nc * 4), nc); o += Math.ceil((nc * 2) / 4) * 4;
  const dx = new Int16Array(b, o, np), dy = new Int16Array(b, (o += np * 2), np), l = new Int16Array(b, (o += np * 2), np), t = new Int16Array(b, (o += np * 2), np), N = np - nc;
  const AX = new Float32Array(N), AZ = new Float32Array(N), BX = new Float32Array(N), BZ = new Float32Array(N), LO = new Float32Array(N), TOP = new Float32Array(N), small = new Uint8Array(N);
  let n = 0, p = 0; for (let c = 0; c < nc; c++) {
    let x = cx[c]!, y = cy[c]!, x0 = x, x1 = x, y0 = y, y1 = y; const first = n, sx = x, sy = y; p++; for (let k = 1; k < cn[c]!; k++, p++) { AX[n] = x / 100; AZ[n] = -y / 100; x += dx[p]!; y += dy[p]!; x0 = Math.min(x0, x); x1 = Math.max(x1, x); y0 = Math.min(y0, y); y1 = Math.max(y1, y); BX[n] = x / 100; BZ[n] = -y / 100; LO[n] = l[p - 1]! / 100; TOP[n] = t[p - 1]! / 100; n++; }
    if (x === sx && y === sy && Math.hypot(x1 - x0, y1 - y0) < 90) small.fill(1, first, n);   // posts, lamps, bins: the camera looks past them
  }
  const near = pack(N, (i) => [Math.min(AX[i]!, BX[i]!), Math.min(AZ[i]!, BZ[i]!), Math.max(AX[i]!, BX[i]!), Math.max(AZ[i]!, BZ[i]!)], (i, x, z) => { const ex = BX[i]! - AX[i]!, ez = BZ[i]! - AZ[i]!; return Math.abs(ex * (z - AZ[i]!) - ez * (x - AX[i]!)) <= Math.hypot(ex, ez) * CELL * 0.72; });
  const R: number[][] = []; for (const q of trees) { if (/^(lotus|reed)/.test(q.k)) continue; const k = trunks[`${q.k}_${q.v ?? 0}`] ?? trunks[`${q.k}_0`]; if (k && k[0] > 0) { const g = q.z ?? 0; R.push([q.x, -q.y, k[0] * q.s, g - 0.5, g + k[1] * q.s]); } }
  const round = pack(R.length, (i) => { const q = R[i]!; return [q[0]! - q[2]!, q[1]! - q[2]!, q[0]! + q[2]!, q[1]! + q[2]!]; });

  /** The deepest thing a circle is in between the heights lo and hi, or has gone through on the way from (rx, rz): the way back out, on the side it came from. */
  function touch(x: number, z: number, r: number, rx: number, rz: number, lo: number, hi: number, out: Push): boolean {
    out.d = 0; const x0 = Math.min(x, rx) - r, x1 = Math.max(x, rx) + r, z0 = Math.min(z, rz) - r, z1 = Math.max(z, rz) + r;
    near(x0, z0, x1, z1, (i) => {
      if (TOP[i]! <= lo || LO[i]! >= hi) return; const ax = AX[i]!, az = AZ[i]!, ex = BX[i]! - ax, ez = BZ[i]! - az, L2 = ex * ex + ez * ez; if (L2 < 1e-9) return;
      const s1 = ex * (z - az) - ez * (x - ax), s0 = ex * (rz - az) - ez * (rx - ax);
      if (s0 * s1 < 0) { const k = s0 / (s0 - s1), u = ((rx + (x - rx) * k - ax) * ex + (rz + (z - rz) * k - az) * ez) / L2; if (u >= 0 && u <= 1) { const L = Math.sqrt(L2), d = r + Math.abs(s1) / L, sg = Math.sign(s0); if (d > out.d) { out.d = d; out.x = (-ez / L) * sg; out.z = (ex / L) * sg; } return; } }
      const u = Math.max(0, Math.min(1, ((x - ax) * ex + (z - az) * ez) / L2)), qx = x - ax - ex * u, qz = z - az - ez * u, q = Math.hypot(qx, qz); if (q >= r || r - q <= out.d) return;
      out.d = r - q; if (q > 1e-4) { out.x = qx / q; out.z = qz / q; } else { const L = Math.sqrt(L2), sg = Math.sign(s0) || -1; out.x = (-ez / L) * sg; out.z = (ex / L) * sg; }
    });
    round(x0, z0, x1, z1, (i) => {
      const c = R[i]!; if (c[4]! <= lo || c[3]! >= hi) return; const w = r + c[2]!, qx = x - c[0]!, qz = z - c[1]!, q = Math.hypot(qx, qz); if (q >= w || w - q <= out.d) return;
      out.d = w - q; const ux = rx - c[0]!, uz = rz - c[1]!, u = Math.hypot(ux, uz); if (qx * ux + qz * uz > 0 && q > 1e-4) { out.x = qx / q; out.z = qz / q; } else if (u > 1e-4) { out.x = ux / u; out.z = uz / u; out.d = w + q; } else { out.x = 1; out.z = 0; }
    });
    return out.d > 0;
  }
  /** is the point behind the nearest outline (inside a house, a closed yard, a wall)?  Nothing within `reach`: false */
  function inside(x: number, z: number, lo: number, hi: number, reach = 60): boolean {
    for (let R = 4; ; R = Math.min(reach, R * 2.5)) {
      let best = 1e9, side = 0, off = 0; near(x - R, z - R, x + R, z + R, (i) => {
        if (TOP[i]! <= lo || LO[i]! >= hi) return; const ax = AX[i]!, az = AZ[i]!, ex = BX[i]! - ax, ez = BZ[i]! - az, L = Math.hypot(ex, ez) || 1, u = Math.max(0, Math.min(1, ((x - ax) * ex + (z - az) * ez) / (L * L))), q = Math.hypot(x - ax - ex * u, z - az - ez * u), s = (ex * (z - az) - ez * (x - ax)) / L;
        if (q < best - 1e-4 || (q < best + 1e-4 && Math.abs(s) > off)) { best = Math.min(best, q); off = Math.abs(s); side = s; }   // two pieces meet at the nearest corner: the one seen less edge-on decides
      });
      if (best <= R) return side > 1e-6; if (R >= reach) return false;   // left in (x, north) is right in (x, z)
    }
  }
  /** how far (0 .. 1) one sees from a to b before a wall; posts and other slim things do not count */
  function sight(ax: number, ay: number, az: number, bx: number, by: number, bz: number, pad = 0.15): number {
    let t = 1; const vx = bx - ax, vz = bz - az; near(Math.min(ax, bx), Math.min(az, bz), Math.max(ax, bx), Math.max(az, bz), (i) => {
      if (small[i]) return; const px = AX[i]!, pz = AZ[i]!, ex = BX[i]! - px, ez = BZ[i]! - pz, D = vx * ez - vz * ex; if (Math.abs(D) < 1e-9) return; const wx = px - ax, wz = pz - az, k = (wx * ez - wz * ex) / D, u = (wx * vz - wz * vx) / D; if (k < 0 || k >= t || u < 0 || u > 1) return;
      const y = ay + (by - ay) * k; if (y < TOP[i]! + pad && y > LO[i]! - pad) t = k;
    }); return t;
  }
  /** the ground people reach at a known place (doors, viewpoints), where there is more than one floor */
  const spots = (trunks as unknown as { _spots?: number[][] })._spots ?? [], level = (x: number, z: number) => spots.find((q) => Math.hypot(q[0]! - x, -q[1]! - z) < 0.6)?.[2];
  return { touch, inside, sight, level, count: N, rounds: R.length, seg: (i: number) => [AX[i]!, AZ[i]!, BX[i]!, BZ[i]!, LO[i]!, TOP[i]!] };
}

export async function walls(base: string, trees: readonly Tree[]): Promise<Walls> {
  const get = async (f: string) => { const r = await fetch(base + f); if (!r.ok) throw new Error(`${f}: ${r.status}`); return r; };
  const [b, t] = await Promise.all([get("walls.bin").then((r) => r.arrayBuffer()), get("trunks.json").then((r) => r.json() as Promise<Record<string, [number, number]>>).catch((e) => { console.warn(e); return {}; })]); return make(b, t, trees);
}
