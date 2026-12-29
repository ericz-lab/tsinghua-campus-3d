/** bun web/build_site.ts  ->  out/site: the page as plain files for a static host (Cloudflare Pages: 25 MiB a file at most).
 *  Assets sit under /v/<hash>/ so they can be cached for good; a new build gets a new folder. PY = a python with numpy and pillow. */
import { $ } from "bun";
import { rm, rename, mkdir } from "node:fs/promises";
const root = new URL("..", import.meta.url).pathname, out = `${root}out/site`, py = process.env.PY ?? "python3";
await rm(out, { recursive: true, force: true }); await mkdir(`${out}/v/new`, { recursive: true });
const gz = JSON.parse(await $`${py} ${root}web/site_pack.py ${root}web/public ${out}/v/new ${root}out/site_cache`.text()) as string[];
const b = await Bun.build({ entrypoints: [`${root}web/index.html`, `${root}web/vr.html`], outdir: out, minify: true, publicPath: "/" });
if (!b.success) throw new AggregateError(b.logs);
const files = (await Array.fromAsync(new Bun.Glob("**/*").scan(`${out}/v/new`))).sort(), h = new Bun.CryptoHasher("sha1");
for (const f of files) h.update(f).update(await Bun.file(`${out}/v/new/${f}`).bytes());
const id = h.digest("hex").slice(0, 10), base = `/v/${id}/`; await rename(`${out}/v/new`, `${out}/v/${id}`);
// the page asks for /public/...; texture pictures are WebP here
const swap = (s: string) => s.replaceAll("/public/", base);
for (const f of files.filter((f) => /\.(json|html)$/.test(f))) { const p = `${out}/v/${id}/${f}`, s = await Bun.file(p).text(); if (s.includes("/public/")) await Bun.write(p, swap(s)); }
for (const a of b.outputs.filter((o) => /\.(js|css)$/.test(o.path))) {
  const s = await Bun.file(a.path).text(), n = s.split(".png").length - 1; if (s.includes("/public/vr/")) { if (n) throw new Error("the headset page names a .png"); await Bun.write(a.path, swap(s)); continue; } // its textures are WebP already
  if (a.path.endsWith(".js") && n !== 4) throw new Error(`expected 4 texture names with .png in the bundle, found ${n}: look at them before changing this`);
  await Bun.write(a.path, swap(s).replaceAll(".png", ".webp").replace(/(_[cnr])\.jpg/g, "$1.webp"));
}
// models and motion data are stored gzipped and unpacked in the page, because hosts do not compress these types
const shim = `<script>window.SITE=1;{const Z=new Set(${JSON.stringify(gz)}),B=${JSON.stringify(base)},f=window.fetch.bind(window);window.fetch=async(q,o)=>{const u=new URL(q instanceof Request?q.url:q,location.href),n=u.pathname.startsWith(B)?u.pathname.slice(B.length):"";if(!Z.has(n))return f(q,o);const r=await f(u.pathname+".gz",o);return r.ok?new Response(r.body.pipeThrough(new DecompressionStream("gzip")),{status:200}):r}}</script>`;
const page = swap(await Bun.file(`${out}/index.html`).text()).replace("<head>", () => "<head>" + shim).replace("<p>建筑轮廓", "<p>个人制作的非官方作品，与清华大学无隶属关系。建筑轮廓");
if (!page.includes("window.SITE=1") || !page.includes("非官方作品") || !page.includes("DecompressionStream")) throw new Error("index.html changed: the shim or the note did not go in");
await Bun.write(`${out}/index.html`, page);
const vr = swap(await Bun.file(`${out}/vr.html`).text()).replace("<head>", () => "<head>" + shim); if (!vr.includes("window.SITE=1")) throw new Error("vr.html: the shim did not go in"); await Bun.write(`${out}/vr.html`, vr);
await Bun.write(`${out}/_headers`, `/v/*\n  Cache-Control: public, max-age=31536000, immutable\n`);
const all = await Array.fromAsync(new Bun.Glob("**/*").scan(out)); let n = 0; for (const f of all) n += Bun.file(`${out}/${f}`).size;
console.log(`${all.length} files, ${(n / 1e6).toFixed(1)} MB, assets under ${base}`);
