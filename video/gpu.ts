/** which graphics card the headless Chrome really draws with:  GL="--use-angle=gl-egl" bun video/gpu.ts */
import { open } from "./rig.ts";
const t = Date.now(), r = await open(Number(process.env.PORT ?? 5299), 1);
console.log(await r.eval(`(()=>{const g=renderer.getContext(),e=g.getExtension("WEBGL_debug_renderer_info");return g.getParameter(e.UNMASKED_RENDERER_WEBGL)})()`), `${Date.now() - t} ms`); r.close(); process.exit(0);
