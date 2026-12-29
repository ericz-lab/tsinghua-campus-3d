/** Frame-by-frame renderer for the campus page: its own server, its own headless Chrome on the real GPU, one saved picture per 1/fps.
 *  The page itself (web/) is not changed: a few lines of main.ts are replaced while it is built for the video (PATCH below).
 *    bun video/rig.ts serve [port]                         keeps page and browser up; then from another shell:
 *    curl 'localhost:PORT/sheet?shot=NAME&n=12&out=/abs/file.jpg'          n frames of a shot as a contact sheet (&from=&to= seconds, &cols=, &w=)
 *    curl 'localhost:PORT/render?shot=NAME&out=/abs/file.mp4'              the whole shot (&secs=2: only its first 2 s)
 *    curl -d 'js expression' localhost:PORT/eval                           runs in the page, answers JSON
 *    curl 'localhost:PORT/check?shot=NAME'                                 what the camera flies through or comes closer to than 1.2 m
 *  Shots live in shots/*.ts and are read again at every call (SHOTS=rides picks shots/rides.ts as the entry, default index). */
import { mkdirSync } from "node:fs";
import { resolve } from "node:path";
const DIR = import.meta.dir, WEB = resolve(process.env.WEB ?? DIR + "/../web") /* WEB=video/work/web: a frozen copy, so that nothing changes under a long render */, W = 1920, H = 1080;
export const FPS = 60;
const MAC = process.platform === "darwin", CHROME = process.env.CHROME ?? (MAC ? "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" : "/usr/bin/google-chrome");
/** how Chrome reaches the graphics card: Metal on the Mac; on Linux ANGLE's own choice can be tried with GL="--use-angle=gl-egl" */
const GL = (process.env.GL ?? (MAC ? "--use-angle=metal" : "--use-angle=vulkan --enable-features=Vulkan --disable-vulkan-surface")).split(" ");
const PATCH: Record<string, [string, string][]> = {
  "main.ts": [
    ["NEAR_T = small ? 90 : 190, NEAR = small ? 45 : 70", "NEAR_T = 330, NEAR = 125"], // fine tiles and trees further out than in the live page
    ["renderer.setPixelRatio(Math.min(devicePixelRatio, small ? 1.5 : 1.75));", "renderer.setPixelRatio(Number(new URLSearchParams(location.search).get('ss') ?? 1));"],
    ["shadowMapSize: small ? 1536 : 2048", "shadowMapSize: 4096"],
    ["function adapt(f: number) {", "function adapt(f: number) { return;"],
    ["if (frames % 6 === 0) { pickLod(); stream(); }", "pickLod(); stream();"],
    ["renderer.setAnimationLoop(tick);", ""],
    ["floor: floors(() => nearT)", "floor: ((window as any).FLOOR = floors(() => nearT))"],
    ["Object.assign(window, { S, tick,", "Object.assign(window, { READY: 1, pending: () => stream() + live, pickLod, nearT, farT, skyMat, skyU, composer, ao, nite, blocked, place, sunDir, resetShadows: () => sp.set(1e9, 0, 0), fovs, settled, S, tick,"],
  ],
  "play.ts": [ // a steady hand on the stick: AUTO = { gas 0..1 of the top speed, steer -1..1 (left is +), fast }
    ['let f = clamp(is("w", "arrowup") - stick.y, -1, 1); const st0 = clamp(is("a", "arrowleft") - is("d", "arrowright") - stick.x, -1, 1)', 'const AU = (window as any).AUTO; let f = clamp(is("w", "arrowup") - stick.y + (AU?.gas ?? 0), -1, 1); const st0 = clamp(is("a", "arrowleft") - is("d", "arrowright") - stick.x + (AU?.steer ?? 0), -1, 1)'],
    ['is("shift") ? M.fast', 'is("shift") || AU?.fast ? M.fast'],
  ],
};
async function build(entry: string) {
  const r = await Bun.build({ entrypoints: [entry], target: "browser", minify: false, plugins: [{ name: "video", setup(b) {
    b.onLoad({ filter: /web\/(main|play)\.ts$/ }, async (a) => { let s = await Bun.file(a.path).text(); for (const [x, y] of PATCH[a.path.split("/").pop()!]!) { if (s.split(x).length !== 2) throw new Error(a.path + " changed, patch no longer fits: " + x); s = s.replace(x, () => y); } return { contents: s, loader: "ts" }; });
  } }] });
  if (!r.success) throw new AggregateError(r.logs, "build"); return r.outputs[0]!.text();
}
export async function open(port: number, ss = 1) {
  const main = await build(WEB + "/main.ts"), html = (await Bun.file(WEB + "/index.html").text()).replace('src="./main.ts"', 'src="/main.js"').replace("<head>", `<head><script>{let s=20261223;Math.random=()=>{s=(s*48271)%2147483647;return s/2147483647}}</script>`);
  let sink: ((b: Uint8Array) => Promise<void>) | null = null;
  const server = Bun.serve({ port, hostname: "127.0.0.1", idleTimeout: 0, maxRequestBodySize: 1 << 28, async fetch(req) {
    const u = new URL(req.url), p = decodeURIComponent(u.pathname);
    if (p === "/") return new Response(html, { headers: { "content-type": "text/html" } });
    if (p === "/main.js") return new Response(main, { headers: { "content-type": "text/javascript" } });
    if (p === "/shots.js") return build(`${DIR}/shots/${process.env.SHOTS ?? "index"}.ts`).then((s) => new Response(s, { headers: { "content-type": "text/javascript", "cache-control": "no-store" } })).catch((e) => new Response(`throw new Error(${JSON.stringify(String(e.errors ?? e))})`, { headers: { "content-type": "text/javascript" } }));
    if (p === "/frame") { const b = new Uint8Array(await req.arrayBuffer()); await sink?.(b); return new Response("ok"); }
    if (p.startsWith("/public/") && !p.includes("..")) { const f = Bun.file(WEB + p); return (await f.exists()) ? new Response(f, { headers: { "cache-control": "no-store" } }) : new Response("not found", { status: 404 }); }
    try {
      const q = Object.fromEntries(u.searchParams);
      if (p === "/eval") return Response.json((await api.eval(await req.text())) ?? null);
      if (p === "/sheet") return Response.json(await api.sheet(q.shot!, q.out!, q));
      if (p === "/check") { await api.shots(); return Response.json(await api.eval(`CAP.check(${JSON.stringify(q.shot)},${q.step ?? 0.1})`)); }
      if (p === "/render") return Response.json(await api.render(q.shot!, q.out!, q.secs ? Number(q.secs) : undefined));
    } catch (e) { return new Response(String((e as Error).stack ?? e) + "\n", { status: 500 }); }
    return new Response("not found", { status: 404 });
  } });
  const prof = resolve(process.env.TMPDIR ?? "/tmp", `thu-video-${port}`); mkdirSync(prof, { recursive: true }); // must exist, or Chrome turns to the profile of whoever is logged in
  const chrome = Bun.spawn([CHROME, "--headless=new", "--remote-debugging-port=0", `--user-data-dir=${prof}`, `--window-size=${W},${H}`, "--force-device-scale-factor=1", ...GL, "--enable-gpu", "--ignore-gpu-blocklist", "--no-first-run", "--no-default-browser-check", "--disable-background-timer-throttling", "--disable-renderer-backgrounding", "--disable-backgrounding-occluded-windows", "--mute-audio", "--hide-scrollbars", "about:blank"], { stderr: "pipe", stdout: "ignore" });
  const rd = chrome.stderr.getReader(); let err = "", ws = ""; while (!ws) { const { value, done } = await rd.read(); if (done) throw new Error("Chrome did not start: " + err); err += new TextDecoder().decode(value); ws = err.match(/ws:\/\/\S+/)?.[0] ?? ""; }
  void (async () => { while (!(await rd.read()).done); })();
  const cport = new URL(ws).port, tab = (await (await fetch(`http://127.0.0.1:${cport}/json`)).json() as { type: string; webSocketDebuggerUrl: string }[]).find((t) => t.type === "page")!, so = new WebSocket(tab.webSocketDebuggerUrl); await new Promise((r) => (so.onopen = r));
  let id = 0; const wait = new Map<number, (v: any) => void>(), log: string[] = [];
  so.onmessage = (e) => { const m = JSON.parse(String(e.data)); if (m.id) { wait.get(m.id)?.(m); wait.delete(m.id); } else if (m.method === "Runtime.exceptionThrown") { const t = m.params.exceptionDetails; console.error("PAGE", t.exception?.description ?? t.text); } else if (m.method === "Runtime.consoleAPICalled") { const t = m.params.args.map((a: any) => a.value ?? a.description).join(" "); log.push(t); if (m.params.type === "error" || t.startsWith("#")) console.log("page:", t); } };
  const cdp = (method: string, params: object = {}) => new Promise<any>((r) => { wait.set(++id, r); so.send(JSON.stringify({ id, method, params })); });
  const api = {
    async eval(x: string): Promise<any> { const m = await cdp("Runtime.evaluate", { expression: `await (${x})`, awaitPromise: true, returnByValue: true, replMode: true }); const e = m.result?.exceptionDetails; if (e || m.error) throw new Error(e?.exception?.description ?? e?.text ?? m.error.message); return m.result.result.value; },
    shots: () => api.eval(`import("/shots.js?"+Date.now()).then(()=>Object.keys(SHOTS))`),
    async sheet(shot: string, out: string, o: Record<string, string> = {}) {
      await api.shots(); const n = Number(o.n ?? 12), cols = Number(o.cols ?? 4), w = Number(o.w ?? 640), args = ["-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", `${W}x${H}`, "-r", "1", "-i", "-", "-vf", `vflip,scale=${w}:-2:flags=area,tile=${cols}x${Math.ceil(n / cols)}`, "-frames:v", "1", "-q:v", "3", out];
      return feed(args, `CAP.sheet(${JSON.stringify(shot)},${n},${o.from ?? 0},${o.to ?? "undefined"})`);
    },
    async render(shot: string, out: string, secs?: number) {
      await api.shots(); return feed(["-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", `${W}x${H}`, "-r", String(FPS), "-i", "-", "-vf", "vflip,format=yuv420p", "-c:v", "libx264", "-threads", MAC ? "0" : "4", "-preset", "faster", "-crf", "17", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", out], `CAP.render(${JSON.stringify(shot)},${FPS},${secs})`);
    },
    close() { so.close(); chrome.kill(); server.stop(true); },
  };
  async function feed(args: string[], js: string) {
    const ff = Bun.spawn(["ffmpeg", ...args], { stdin: "pipe", stderr: "inherit" }); sink = async (b) => { ff.stdin.write(b); await ff.stdin.flush(); };
    try { return await api.eval(js); } finally { sink = null; ff.stdin.end(); await ff.exited; }
  }
  process.on("exit", () => chrome.kill()); for (const s of ["SIGINT", "SIGTERM"] as const) process.on(s, () => process.exit(0));
  await cdp("Runtime.enable"); await cdp("Page.enable"); await cdp("Emulation.setDeviceMetricsOverride", { width: W, height: H, deviceScaleFactor: 1, mobile: false }); await cdp("Page.navigate", { url: `http://127.0.0.1:${server.port}/?ss=${ss}` });
  const t = Date.now(); while (!(await api.eval("!!window.READY").catch(() => false))) { if (Date.now() - t > 120000) throw new Error("page did not load: " + log.join("\n")); await Bun.sleep(300); }
  return api;
}
if (import.meta.main && process.argv[2] === "serve") { const p = Number(process.argv[3] ?? 5291), t = Date.now(); await open(p, Number(process.argv[4] ?? 1)); console.log(`ready http://127.0.0.1:${p} after ${((Date.now() - t) / 1000).toFixed(1)} s`); }
