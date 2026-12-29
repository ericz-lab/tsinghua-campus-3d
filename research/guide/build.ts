/** Checked texts (research/guide/a_lawn.json ...), places.json and pics.json -> web/public/c/guide.json for the page, research/guide.md as the table of evidence.
 *  Stops when a source number points nowhere, a source is not used, or a place has no text.   bun research/guide/build.ts */
const D = import.meta.dir + "/", R = D + "../../", J = async (f: string) => JSON.parse(await Bun.file(f).text());
const P = await J(D + "places.json"), pics = (await Bun.file(D + "pics.json").exists()) ? await J(D + "pics.json") : {}, campus = await J(R + "data/campus.json"), T = new Map<string, any>(), bad: string[] = [];
for (const f of [...new Bun.Glob("[a-z]_*.json").scanSync(D)].sort()) for (const s of await J(D + f)) { if (T.has(s.id)) bad.push(`${s.id}: twice`); T.set(s.id, s); }
/** One way of setting figures: a space between Chinese and digits or Latin letters, but never inside a book title or a reference mark. */
const air = (s: string) => s.split(/(《[^》]*》|\{[^}]*\})/).map((q, i) => i % 2 ? q : q.replace(/([\u4e00-\u9fff])([A-Za-z0-9])/g, "$1 $2").replace(/([A-Za-z0-9%])([\u4e00-\u9fff])/g, "$1 $2")).join("");
const nums = (s: string) => [...s.matchAll(/\{([^}]*)\}/g)].flatMap((m) => m[1]!.split(",").map(Number)), out: any[] = [];
P.regions.forEach((r: any, region: number) => { for (const id of r.ids) {
  const s = T.get(id), p = P.places[id]; if (!p) { bad.push(`${id}: no place`); continue; } if (!s) { bad.push(`${id}: no text`); continue; }
  const used = new Set<number>([...[...s.body, s.look, ...s.timeline.map((q: any) => q.t), ...s.inscriptions.map((q: any) => q.note ?? "")].flatMap(nums), ...[...s.timeline, ...s.inscriptions].flatMap((q: any) => q.s)]);
  for (const n of used) if (!(n >= 1 && n <= s.sources.length)) bad.push(`${id}: source ${n} does not exist`); for (const c of s.claims) for (const n of c.s) if (!s.sources[n - 1]) bad.push(`${id}: claim with source ${n}`);
  s.sources.forEach((q: any, i: number) => { if (!used.has(i + 1)) bad.push(`${id}: source ${i + 1} not used in the text`); if (!/^https?:/.test(q.u)) bad.push(`${id}: source ${i + 1} has no address`); });
  const { claims, dropped, ...rest } = s, show = { ...rest, tag: air(s.tag), years: air(s.years), people: s.people && air(s.people), look: s.look && air(s.look), body: s.body.map(air), timeline: s.timeline.map((q: any) => ({ ...q, y: air(String(q.y ?? "")), t: air(q.t) })) }, foot = p.foot ? campus.buildings.find((b: any) => b.id === p.foot)?.outer[0].map((q: number[]) => q.map((v) => Math.round(v * 10) / 10)) : undefined; if (p.foot && !foot) bad.push(`${id}: no outline ${p.foot}`);
  const pp = (pics[id] ?? []).map((q: any) => q); out.push({ ...show, ...p, foot, region, pics: pp });
} });
for (const id of T.keys()) if (!P.places[id]) bad.push(`${id}: text without a place`);
const cell = (s: string) => String(s ?? "").replace(/\|/g, "／").replace(/\n/g, " / ");
let md = `# 景点讲解：每条事实的依据\n\n页面文字在 \`research/guide/*.json\`，由 \`bun research/guide/build.ts\` 合成 \`web/public/c/guide.json\` 和本文件。每条事实先由考证者打开来源写下，再由另一位核对者重新打开来源逐条反驳；没有通过的列在各条末尾“没有采用”。\n\n共 ${out.length} 处。\n`;
for (const o of out) { const s = T.get(o.id); md += `\n## ${s.name}\n\n| 事实 | 来源 | 网址 | 备注 |\n|---|---|---|---|\n`; for (const c of s.claims) md += `| ${cell(c.c)} | ${c.s.map((n: number) => cell(`${s.sources[n - 1]?.p}《${s.sources[n - 1]?.t}》`)).join("；")} | ${c.s.map((n: number) => s.sources[n - 1]?.u).join(" ")} | ${cell(c.note)} |\n`; if (s.dropped?.length) md += `\n没有采用：\n${s.dropped.map((d: string) => `- ${d}`).join("\n")}\n`; }
if (bad.length) { console.error(bad.join("\n")); if (!process.argv.includes("--force")) process.exit(1); }
await Bun.write(R + "web/public/c/guide.json", JSON.stringify({ regions: P.regions.map((r: any) => r.name), sights: out })); if (!process.argv.includes("--force")) await Bun.write(R + "research/guide.md", md);
console.log(`${out.length} sights, ${out.reduce((a, o) => a + T.get(o.id).claims.length, 0)} claims, ${out.reduce((a, o) => a + o.pics.length, 0)} pictures`);
