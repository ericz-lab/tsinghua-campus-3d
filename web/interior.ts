/** Rooms behind the doors: each is a scene of its own with baked light (blender/in_export.py), walked through with the same player.
 *  rooms.json: [{ id, name, group, door: [x, y, heading] }], door = where one stands outside in campus metres, heading in degrees clockwise from north, looking out. */
import * as THREE from "three";
import { GLTFLoader } from "three/addons/loaders/GLTFLoader.js";
import type { DRACOLoader } from "three/addons/loaders/DRACOLoader.js";
import type { CSM } from "three/addons/csm/CSM.js";
import { player } from "./play.ts";

export type RoomRef = { id: string; name: string; group: string; door: [number, number, number] };
type Data = { id: string; title: string; ev: number; spawn: number[]; exits: number[][]; views: [string, number[], number[], number][]; emit: Record<string, number[]>; nav: number[]; lamp: number; day: number; probe: number[][]; items: Record<string, number[][]>; mats: Record<string, number[]>; tex: string[]; signs: string[] };
type Opt = { renderer: THREE.WebGLRenderer; camera: THREE.PerspectiveCamera; draco: DRACOLoader; csm: CSM; uSun: { value: THREE.Vector3 }; uDark: { value: number }; night: () => number; hint: (s: string) => void; leave: () => void };
type Loaded = { d: Data; levels: (x: number, z: number) => number[]; scene: THREE.Scene; hemi: THREE.HemisphereLight; me: ReturnType<typeof player>; uA: { value: number }; uB: { value: number }; sky: (THREE.MeshBasicMaterial | THREE.MeshStandardMaterial)[]; lamps: [THREE.MeshBasicMaterial, THREE.Color][]; free: () => void };

const wall90 = (x: number, z: number, n: number[], g: Int16Array, out: number[]) => { const i = Math.floor((x - n[0]!) / n[2]!), j = Math.floor((-z - n[1]!) / n[2]!); out.length = 0; if (i < 0 || j < 0 || i >= n[3]! || j >= n[4]!) return false; for (let k = 0; k < 4; k++) { const v = g[(j * n[3]! + i) * 4 + k]!; if (v > -9000) out.push(v / 100); } return out.length > 0; };
const heading = (deg: number) => { const a = (deg * Math.PI) / 180; return Math.atan2(Math.sin(a), -Math.cos(a)); };

export function interiors(o: Opt) {
  const base = "/public/c/", gl = new GLTFLoader().setDRACOLoader(o.draco), tl = new THREE.TextureLoader(), aniso = Math.min(8, o.renderer.capabilities.getMaxAnisotropy()); let cur: Loaded | undefined, away = false, busy = false; const kept = { sun: new THREE.Vector3(), dark: 0 };
  const tex = (f: string, srgb = false, rep = true) => tl.loadAsync(f).then((t) => { t.flipY = false; if (rep) t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = aniso; if (srgb) t.colorSpace = THREE.SRGBColorSpace; return t; });
  async function open(id: string): Promise<Loaded> {
    const [d, g, nav] = await Promise.all([fetch(`${base}in_${id}.json`).then((r) => r.json()) as Promise<Data>, gl.loadAsync(`${base}in_${id}.glb`), fetch(`${base}in_${id}.nav`).then((r) => r.arrayBuffer()).then((b) => new Int16Array(b))]);
    const T: THREE.Texture[] = [], G: THREE.BufferGeometry[] = [], M: THREE.Material[] = [], keep = <A extends THREE.Texture>(t: A) => { T.push(t); return t; }, none = new THREE.DataTexture(new Uint8Array([0, 0, 0, 255]), 1, 1); none.needsUpdate = true; T.push(none);
    const [lampT, dayT, ...sets] = await Promise.all([d.lamp ? tex(`${base}in_${id}_lamp.webp`, false, false).then(keep) : none, d.day ? tex(`${base}in_${id}_day.webp`, false, false).then(keep) : none, ...d.tex.map(async (n) => [n, ...(await Promise.all([tex(`/public/tex/${n}_c.jpg`, true), tex(`/public/tex/${n}_n.jpg`), tex(`/public/tex/${n}_r.jpg`)])).map(keep)] as [string, THREE.Texture, THREE.Texture, THREE.Texture]), ...d.signs.map(async (n) => [n, keep(await tex(`/public/tex/${n}.png`, true, false))] as [string, THREE.Texture])]) as [THREE.Texture, THREE.Texture, ...[string, THREE.Texture, THREE.Texture?, THREE.Texture?][]];
    const maps = new Map(sets.map((q) => [q[0], q])), k = 2 ** d.ev, uA = { value: 1 }, uB = { value: 1 }, env = { value: null as THREE.Texture | null }, scene = new THREE.Scene(), sky: (THREE.MeshBasicMaterial | THREE.MeshStandardMaterial)[] = [], lamps: [THREE.MeshBasicMaterial, THREE.Color][] = []; scene.background = new THREE.Color(0x0a0908);
    /** baked light in place of the scene's own lights; `inst`: furniture, lit by the value measured above it */
    const lit = (m: THREE.MeshStandardMaterial, inst: boolean) => {
      m.onBeforeCompile = (s) => {
        Object.assign(s.uniforms, { uA, uB, uLa: { value: lampT }, uLb: { value: dayT }, uLk: { value: new THREE.Vector2(d.lamp, d.day).multiplyScalar(Math.PI * k) } });
        s.vertexShader = s.vertexShader.replace("#include <common>", `#include <common>\n${inst ? "attribute vec3 iA,iB;varying vec3 vA,vB;varying float vUp;" : "attribute vec2 uv1;varying vec2 vL;"}`).replace("#include <begin_vertex>", `#include <begin_vertex>\n${inst ? "vA=iA;vB=iB;vUp=normal.y;" : "vL=uv1;"}`);
        s.fragmentShader = s.fragmentShader.replace("#include <common>", `#include <common>\nuniform float uA,uB;uniform vec2 uLk;uniform sampler2D uLa,uLb;${inst ? "varying vec3 vA,vB;varying float vUp;" : "varying vec2 vL;"}`)
          .replace("#include <lights_fragment_maps>", `#include <lights_fragment_maps>\n{vec3 e=${inst ? `(vA*uA+vB*uB)*${(Math.PI * k).toFixed(4)}*(.72+.28*vUp)` : "pow(texture2D(uLa,vL).rgb,vec3(2.2))*(uLk.x*uA)+pow(texture2D(uLb,vL).rgb,vec3(2.2))*(uLk.y*uB)"};irradiance=e;iblIrradiance=vec3(0.);float l=dot(e,vec3(.33));radiance*=.25+.75*min(1.,l/${(0.9 * k).toFixed(3)});}`);
      }; m.customProgramCacheKey = () => `room|${inst}|${k}`; M.push(m); return m;
    };
    const made = new Map<string, THREE.Material>();
    const material = (n: string, inst: boolean): THREE.Material => {
      const key = `${n}|${inst}`, old = made.get(key); if (old) return old; const b = n.replace(/@.*/, ""), white = n.includes("@white"), e = d.emit[b], q = maps.get(b), p = d.mats[b]; let m: THREE.Material;
      if (e) { const c = new THREE.Color(e[0]!, e[1]!, e[2]!).multiplyScalar(Math.min(e[3]!, 24) * k), u = new THREE.MeshBasicMaterial({ color: c, side: THREE.DoubleSide }); if (b === "in_sky") { sky.push(u); u.userData.c = c.clone(); } else lamps.push([u, c.clone()]); M.push(u); m = u; }
      else {
        const s = new THREE.MeshStandardMaterial({ vertexColors: true, side: THREE.DoubleSide, roughness: 0.8, envMapIntensity: 1 });
        if (q && q[2]) { s.map = q[1]; s.normalMap = q[2]; s.roughnessMap = q[3]!; s.roughness = 1; if (white) s.color.setRGB(1.32, 1.33, 1.38); } else if (q) { s.map = q[1]; s.alphaTest = 0.4; }
        else if (b === "vcsatin") s.roughness = 0.3; else if (b === "vcmetal") { s.roughness = 0.38; s.metalness = 0.75; } else if (p) { s.color.setRGB(p[0]!, p[1]!, p[2]!); s.roughness = p[3]!; s.metalness = p[4]!; }
        if (b === "in_glass") { s.transparent = true; s.opacity = 0.16; s.depthWrite = false; }
        s.name = n; m = lit(s, inst); if (/^ins_.*_(trees|view\d?|leaves|skyline|out[ab]?)$/.test(b)) { sky.push(s); s.userData.c = s.color.clone(); s.userData.dim = 0.04; } /* pictures of the outside go dark with the evening */
      }
      made.set(key, m); return m;
    };
    const shell: THREE.Mesh[] = [], gl2 = new Set<THREE.Mesh>(); g.scene.updateMatrixWorld(true); g.scene.traverse((q) => { if ((q as THREE.Mesh).isMesh) shell.push(q as THREE.Mesh); });
    for (const q of shell) {
      let n = (q.material as THREE.Material).name.replace(/^X_/, "").replace(/\.\d+$/, ""), name = q.name; for (let r: THREE.Object3D | null = q; r && !/^(S|I_)/.test(name); r = r.parent) name = r.name; const geo = q.geometry; G.push(geo); geo.applyMatrix4(q.matrixWorld);
      const it = name.startsWith("I_") ? Object.keys(d.items).find((a) => name.replace(/[^\w]/g, "").startsWith(`I_${a}`.replace(/[^\w]/g, "") + n.replace(/[^\w]/g, ""))) : undefined;
      if (!name.startsWith("I_")) { const m = new THREE.Mesh(geo, material(n, false)); m.matrixAutoUpdate = false; if (n === "in_glass") { m.renderOrder = 2; gl2.add(m); m.userData.leaf = true; } scene.add(m); continue; }
      if (!it) { console.warn("room: furniture without places", name); continue; }
      const L = d.items[it]!; for (const part of cells(L)) {
        const G2 = geo.clone(), im = new THREE.InstancedMesh(G2, material(n, true), part.length), X = new THREE.Matrix4(), Q = new THREE.Quaternion(), S = new THREE.Vector3(), A = new Float32Array(part.length * 3), B = new Float32Array(part.length * 3); G.push(G2);
        part.forEach((v, i) => { X.compose(new THREE.Vector3(v[0]!, v[2]!, -v[1]!), Q.setFromAxisAngle(new THREE.Vector3(0, 1, 0), v[3]!), S.setScalar(v[4]!)); im.setMatrixAt(i, X); for (let c = 0; c < 3; c++) { A[i * 3 + c] = v[5 + c]!; B[i * 3 + c] = v[8 + c]!; } });
        G2.setAttribute("iA", new THREE.InstancedBufferAttribute(A, 3)); G2.setAttribute("iB", new THREE.InstancedBufferAttribute(B, 3)); im.computeBoundingSphere(); im.matrixAutoUpdate = false; if (n === "in_glass") { im.renderOrder = 2; im.userData.leaf = true; } scene.add(im);
      }
    }
    const hemi = new THREE.HemisphereLight(0xffffff, 0x777777, 1); scene.add(hemi);
    // reflections: the room seen from its middle
    const s = d.spawn, far = d.views[0]?.[2] ?? s, pm = new THREE.PMREMGenerator(o.renderer); const cen = new THREE.Vector3((s[0]! + far[0]!) / 2, s[2]! + 2.2, -(s[1]! + far[1]!) / 2), rt = pm.fromScene(scene, 0, 0.1, 300, { position: cen } as never); pm.dispose(); env.value = rt.texture; for (const m of M) if ((m as THREE.MeshStandardMaterial).isMeshStandardMaterial) { (m as THREE.MeshStandardMaterial).envMap = rt.texture; m.needsUpdate = true; }
    const buf: number[] = [], dry: number[] = [0, 0, 0, 0], me = player({ scene, csm: o.csm, camera: o.camera, dom: o.renderer.domElement, base, world: { trees: [], props: {}, lawn: [] }, blocked: (x, z) => { if (!wall90(x, z, d.nav, nav, buf)) return true; let v = -99; for (const q of buf) if (q > v && q <= me.at.y + 0.24) v = q; return Math.abs(Math.round(v * 100)) % 2 === 1; }, /* odd: furniture on a lower floor */ inside: () => false, agents: () => [], uSun: o.uSun, uDark: o.uDark, floor: { step: () => {}, at: (x, z) => { wall90(x, z, d.nav, nav, buf); return { y: buf, wet: dry }; } }, hint: o.hint, onExit: () => { if (cur?.me === me) leave(); } /* the figure of the room just left must not close the next one */, onMode: () => {}, footOnly: true });
    return { d, levels: (x, z) => { const L: number[] = []; wall90(x, z, d.nav, nav, L); return L.filter((v) => Math.abs(Math.round(v * 100)) % 2 === 0); }, scene, hemi, me, uA, uB, sky, lamps, free: () => { rt.dispose(); for (const q of [...T, ...G, ...M]) q.dispose(); } };
  }
  /** furniture in 12 m squares, so rows behind the back are not drawn */
  const cells = (L: number[][]) => { const m = new Map<string, number[][]>(); for (const v of L) { const q = `${Math.floor(v[0]! / 12)}|${Math.floor(v[1]! / 12)}`; (m.get(q) ?? m.set(q, []).get(q)!).push(v); } return [...m.values()]; };
  async function enter(id: string) {
    if (busy) return false; busy = true;
    try {
      const n = await open(id); if (cur) { void cur.me.set(false); cur.free(); } else { kept.sun.copy(o.uSun.value); kept.dark = o.uDark.value; } cur = n; away = false; const s = n.d.spawn; await n.me.set(true, "foot", s[0]!, -s[1]!, heading(s[3]!)); n.me.place(s[0]!, -s[1]!, heading(s[3]!), s[2]!); away = false; return true;
    } finally { busy = false; }
  }
  function leave() { if (!cur) return; const c = cur; cur = undefined; void c.me.set(false); c.free(); o.uSun.value.copy(kept.sun); o.uDark.value = kept.dark; o.leave(); }
  /** to one of the room's own viewpoints */
  function see(name: string) { const v = cur?.d.views.find((q) => q[0] === name); if (!v || !cur) return; const [x, y, z] = v[1] as [number, number, number], t = v[2]!;
    // the free spot nearest to the camera whose floor lies at standing height below it (the camera itself may float over a stair well or a table)
    let sx = x, sy = y, f = NaN, best = 1e9; const c = cur; for (let r = 0; r <= 24; r++) for (let k = 0, n = r ? 8 + r * 2 : 1; k < n; k++) { const a = (k / n) * 2 * Math.PI, px = x + r * 0.25 * Math.cos(a), py = y + r * 0.25 * Math.sin(a); for (const q of c.levels(px, -py)) { const e = r * 0.25 + 1.2 * Math.max(0, Math.abs(z - 1.6 - q) - 0.35) + (q > z - 0.5 ? 50 : 0); if (e < best - 1e-6) { best = e; sx = px; sy = py; f = q; } } }
    if (Number.isNaN(f)) return; away = false; /* a view may stand in the doorway */ cur.me.place(sx, -sy, Math.atan2(t[0]! - sx, -(t[1]! - sy)), f); cur.me.debug.look(0, Math.max(-0.9, Math.min(0.9, Math.atan2(f + 1.6 - t[2]!, Math.hypot(t[0]! - sx, t[1]! - sy)))), 3.5); }
  function update(dt: number) {
    if (!cur) return; const c = cur, day = 1 - Math.min(1, Math.max(0, o.night())); c.uB.value = day; for (const m of c.sky) m.color.copy(m.userData.c).multiplyScalar(day + (1 - day) * (m.userData.dim ?? 0.012)); o.renderer.toneMappingExposure = 1; /* the page opens the eye at night for the campus; a room has its lamps on */
    c.me.update(dt); const a = c.me.at; let best: number[] | undefined, bd = 1e9; for (const p of c.d.probe) { const e = (p[0]! - a.x) ** 2 + (p[1]! + a.z) ** 2 + 9 * (p[2]! - a.y) ** 2; if (e < bd) { bd = e; best = p; } }
    if (best) { const k = Math.PI * 2 ** c.d.ev, q = 1 - Math.exp(-dt * 6), t = new THREE.Color((best[3]! + best[6]! * day) * k, (best[4]! + best[7]! * day) * k, (best[5]! + best[8]! * day) * k); c.hemi.color.lerp(t, q); c.hemi.groundColor.copy(c.hemi.color).multiplyScalar(0.45); }
    o.uSun.value.set(0.12, 1, 0.08).normalize(); o.uDark.value = 0.35;
    const out = c.d.exits.some((e) => a.x >= e[0]! - 0.3 && a.x <= e[1]! + 0.3 && -a.z >= e[2]! - 0.3 && -a.z <= e[3]! + 0.3 && Math.abs(a.y - e[4]!) < 0.6); if (busy) return; if (!out) away = true; else if (away) leave();
  }
  return { enter, leave, see, update, get on() { return !!cur; }, get room() { return cur; } };
}
