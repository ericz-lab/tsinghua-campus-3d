/** The whole video with one command:  bun video/make.ts            renders what is missing in work/clips, then cuts
 *                                     bun video/make.ts --fresh    renders everything again
 *                                     bun video/make.ts --cut      only cuts (no renderer)
 *                                     bun video/make.ts --only flight,dusk   renders these again, then cuts
 *  --ss 1 renders without supersampling (about 3x faster, for a look).   Result: tsinghua-four-seasons.mp4, 1920x1080, 60 fps, 170 s. */
import { $ } from "bun";
import { mkdirSync } from "node:fs";
const DIR = import.meta.dir, W = `${DIR}/work`, OUT = process.argv.includes("--draft") ? `${W}/draft.mp4` : `${DIR}/tsinghua-four-seasons.mp4`, has = (f: string) => process.argv.includes(f), arg = (f: string) => (has(f) ? process.argv[process.argv.indexOf(f) + 1] : undefined);
/** clips drawn without supersampling (--ss 1) and with it are kept apart */
const CL = `${W}/${arg("--ss") === "1" || has("--draft") ? "rough" : "clips"}`; mkdirSync(CL, { recursive: true });
/** a piece of the picture: clip, second to start at, seconds shown; `join` = seconds of dissolve from the piece before (they overlap); `also` = other clips beside it, each cut to a strip round `x` (0..1 of its own width) */
type Piece = { clip: string; at?: number; dur: number; join?: number; x?: number; also?: { clip: string; at?: number; x?: number }[] };
const CUT: Piece[] = [
  { clip: "flight", dur: 42.5 },
  { clip: "turn_su", dur: 5.75 }, { clip: "turn_au", dur: 6.5, join: 1.5 }, { clip: "turn_wi", dur: 6.5, join: 1.5 }, { clip: "snow_gate", dur: 6, join: 1 }, { clip: "turn_sp", dur: 5.75, join: 1.5 },
  { clip: "skate_a", at: 0.5, dur: 5 }, { clip: "sp_pond", dur: 2.5 }, { clip: "skate_b", at: 0.5, dur: 5, also: [{ clip: "sp_library", at: 0.5 }] },
  { clip: "bike_a", at: 0.5, dur: 5 }, { clip: "su_main", at: 0.3, dur: 2.5 }, { clip: "bike_b", at: 1, dur: 5, also: [{ clip: "su_theatre", at: 0.3 }] },
  { clip: "board_a", at: 0.5, dur: 5 }, { clip: "au_hall", at: 1, dur: 2.5 }, { clip: "board_b", at: 0.5, dur: 5, also: [{ clip: "au_science" }] },
  { clip: "tri_skates", dur: 5, also: [{ clip: "tri_bike" }, { clip: "tri_board" }] },
  // ten rooms, 5 s each, the dissolves lie across the bar lines
  { clip: "in_libhall", dur: 5.375 }, ...["in_reading", "in_yifu", "in_atrium", "in_sijiao", "in_gym", "in_canteen", "in_museum", "in_theatre", "in_hall"].map((clip) => ({ clip, dur: 5.75, join: 0.75 })),
  { clip: "dusk", dur: 10.375, join: 0.75 },
];
/** [from, to, text] seconds of the finished video */
const NAMES: [number, number, string][] = [
  [1.2, 5.6, "!清华园"], [13.2, 16.4, "学堂路"], [22, 24.8, "清华路"], [29.6, 32.2, "二校门"], [37.2, 39.4, "大草坪"], [40, 42.3, "大礼堂"],
  [43.2, 46.6, "夏"], [48.2, 51.6, "秋"], [53.2, 56.8, "冬"], [58.6, 61.5, "二校门"], [63.4, 67.1, "春"],
  [72.7, 74.8, "水木清华"], [75.4, 79.6, ">老图书馆"], [85.2, 87.3, "主楼"], [87.9, 92.1, ">新清华学堂"], [97.7, 99.8, "清华学堂"], [100.4, 104.6, ">理科楼"],
  ...["老图书馆 · 中厅", "老图书馆 · 阅览室", "逸夫馆", "文科图书馆", "四教", "西体育馆", "听涛园", "艺术博物馆", "新清华学堂", "大礼堂"].map((t, i): [number, number, string] => [110.9 + 5 * i, 114.2 + 5 * i, t]),
];
const LEN = 170, total = CUT.reduce((s, p) => s + p.dur - (p.join ?? 0), 0); if (Math.abs(total - LEN) > 0.001) throw new Error(`the pieces make ${total} s, not ${LEN}`);

// ---------- render ----------
const need = [...new Set(CUT.flatMap((p) => [p.clip, ...(p.also ?? []).map((q) => q.clip)]))], only = arg("--only")?.split(","), todo: string[] = [];
for (const c of need) if (!has("--cut") && (has("--fresh") || only?.includes(c) || !(await Bun.file(`${CL}/${c}.mp4`).exists()))) todo.push(c);
todo.sort((a, b) => Number(a.startsWith("in_")) - Number(b.startsWith("in_"))); // the rooms last: no need to come out of them again
if (todo.length) {
  const { open } = await import("./rig.ts"), rig = await open(Number(process.env.PORT ?? 5290), Number(arg("--ss") ?? 2));
  try { for (const c of todo) { const t = Date.now(), tmp = `${CL}/${c}.part.mp4`; const r = await rig.render(c, tmp); await $`mv ${tmp} ${CL}/${c}.mp4`; console.log(c, JSON.stringify(r), `${((Date.now() - t) / 1000).toFixed(0)} s`); } } finally { rig.close(); }
}
if (has("--render")) process.exit(0);
// ---------- sound and names ----------
if (!(await Bun.file(`${W}/music.wav`).exists())) await $`python3 ${DIR}/music.py ${W}/music.wav`;
await $`python3 ${DIR}/titles.py ${W} ${NAMES.map(([, , t], i) => `name${i}=${t}`)}`;
// ---------- cut ----------
const input: string[] = [], g: string[] = []; let n = 0; const add = (...a: string[]) => { input.push(...a); return n++; };
CUT.forEach((p, i) => {
  const row = [{ clip: p.clip, at: p.at, x: p.x }, ...(p.also ?? [])], w = row.length === 1 ? 1920 : row.length === 2 ? 958 : 638, gap = 4;
  const one = row.map((q, j) => { const k = add("-ss", String(q.at ?? 0), "-t", String(p.dur), "-i", `${CL}/${q.clip}.mp4`), crop = w === 1920 ? "" : `,crop=${w}:1080:${Math.round(Math.max(0, Math.min(1920 - w, (q.x ?? 0.5) * 1920 - w / 2)))}:0${j < row.length - 1 ? `,pad=${w + gap}:1080:0:0:white` : ""}`; g.push(`[${k}:v]setpts=PTS-STARTPTS,fps=60,trim=duration=${p.dur},setsar=1${crop},settb=1/60[c${i}_${j}]`); return `[c${i}_${j}]`; });
  g.push(row.length === 1 ? `${one[0]}null[p${i}]` : `${one.join("")}hstack=inputs=${row.length},crop=1920:1080:0:0,settb=1/60[p${i}]`);
});
let cur = "[p0]", t = CUT[0]!.dur; const flat: string[] = [];
for (let i = 1; i < CUT.length; i++) { const p = CUT[i]!; if (p.join) { g.push(`${cur}[p${i}]xfade=transition=fade:duration=${p.join}:offset=${(t - p.join).toFixed(4)},settb=1/60[x${i}]`); cur = `[x${i}]`; t += p.dur - p.join; } else { flat.push(cur); cur = `[p${i}]`; t = p.dur; } }
flat.push(cur); g.push(`${flat.join("")}concat=n=${flat.length}:v=1:a=0,fade=t=in:st=0:d=0.9,fade=t=out:st=168.2:d=1.6[v0]`); let v = "[v0]";
NAMES.forEach(([a, b], i) => { const k = add("-loop", "1", "-framerate", "60", "-t", String(b - a), "-i", `${W}/name${i}.png`), f = Math.min(0.6, (b - a) / 4); g.push(`[${k}:v]format=rgba,fade=t=in:st=0:d=${f}:alpha=1,fade=t=out:st=${(b - a - f).toFixed(3)}:d=${f}:alpha=1,setpts=PTS+${a}/TB[t${i}]`, `${v}[t${i}]overlay=0:0:eof_action=pass[v${i + 1}]`); v = `[v${i + 1}]`; });
const au = add("-i", `${W}/music.wav`);
await $`ffmpeg -y -v error -stats ${input} -filter_complex ${g.join(";") + `;${v}format=yuv420p[out]`} -map [out] -map ${au}:a -t ${LEN} -r 60 -c:v libx264 -preset ${arg("--ss") === "1" || has("--draft") ? "veryfast" : "slow"} -crf 18 -maxrate 24M -bufsize 48M -profile:v high -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a aac -b:a 256k -movflags +faststart ${OUT}`;
console.log(await $`ffprobe -v error -show_entries format=duration,size:stream=codec_name,width,height,r_frame_rate -of compact ${OUT}`.text());
