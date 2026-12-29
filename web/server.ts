import index from "./index.html";
import vr from "./vr.html";
const pub = new URL("./public/", import.meta.url).pathname;
const file = async (req: Request) => {
  const p = decodeURIComponent(new URL(req.url).pathname).replace("/public/", "");
  if (p.includes("..")) return new Response("bad path", { status: 400 });
  const f = Bun.file(pub + p);
  return (await f.exists()) ? new Response(f) : new Response("not found", { status: 404 });
};
const s = Bun.serve({ port: Number(process.env.PORT ?? 5188), hostname: "127.0.0.1", routes: { "/": index, "/vr": vr, "/public/*": file }, development: !!process.env.DEV });
console.log(`http://localhost:${s.port}`);
