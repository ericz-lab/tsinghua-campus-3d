import * as THREE from "three";
import { GLTFLoader } from "three/addons/loaders/GLTFLoader.js";
import { DRACOLoader } from "three/addons/loaders/DRACOLoader.js";
import { OrbitControls } from "three/addons/controls/OrbitControls.js";
import { CSM } from "three/addons/csm/CSM.js";
import { EffectComposer } from "three/addons/postprocessing/EffectComposer.js";
import { RenderPass } from "three/addons/postprocessing/RenderPass.js";
import { GTAOPass } from "three/addons/postprocessing/GTAOPass.js";
import { OutputPass } from "three/addons/postprocessing/OutputPass.js";
import { mergeGeometries } from "three/addons/utils/BufferGeometryUtils.js";
import { ShaderPass } from "three/addons/postprocessing/ShaderPass.js";
import { movers } from "./movers.ts";
import type { ModeName } from "./moves.ts";
import { interiors, type RoomRef } from "./interior.ts";
import { player } from "./play.ts";
import { floors } from "./floor.ts";
import { type Walls, walls } from "./walls.ts";
import { guide } from "./guide.ts";

import { seasons } from "./season";
import { night, dayClock, wantedHour } from "./night";

const $ = (id: string) => document.getElementById(id)!;
const V = (x: number, y: number, z: number) => new THREE.Vector3(x, z, -y); // Blender z-up -> three y-up
const small = Math.min(innerWidth, innerHeight) < 600;

// ---------- views: position, look-at (Blender metres), lens fov ----------
const VIEWS: Record<string, [THREE.Vector3, THREE.Vector3, number]> = {
  二校门: [V(0.8, -324, 1.65), V(0.5, -304, 4.9), 50],
  日晷: [V(16.4, -192, 1.65), V(9.5, -150, 3.6), 52],
  大礼堂: [V(-9, -62, 1.65), V(3, -18, 10.5), 52],
  清华学堂: [V(40.6, -176.8, 1.65), V(58, -158.5, 5.9), 58],
  老图书馆: [V(44.5, 86, 1.65), V(66, 113, 8.5), 55],
  水木清华: [V(-140.7, -21.1, 1.65), V(-128, -48, 3), 60],
  主楼: [V(676, -345, 1.65), V(688, -200, 20), 55],
  新清华学堂: [V(372, -290, 1.65), V(429, -235, 11), 58],
  六教: [V(520, -165, 1.7), V(477, -110, 10), 65],
  建华楼: [V(334.5, -386.8, 1.6), V(358.3, -400, 4.6), 60],
  清华路: [V(437, -306.5, 1.6), V(417, -308.6, 0.9), 62],
  紫荆公寓: [V(376, 846, 1.7), V(430, 890, 12), 62],
  艺术博物馆: [V(860, -300, 1.65), V(972, -201, 12), 55],
  同方部: [V(43.4, -105.1, 1.65), V(52, -110.1, 3.4), 50],
  机械馆: [V(73.3, -314.2, 1.65), V(72.2, -293.6, 6.2), 62],
  西阶梯教室: [V(-5.3, -48.3, 1.65), V(-35.2, -50.9, 4), 50],
  逸夫馆: [V(-0.7, 149, 2), V(-44.3, 146.6, 6.5), 55],
  观畴园: [V(-127.1, 329.5, 1.65), V(-153.4, 348.4, 9), 55],
  清芬园: [V(285.6, 171.7, 1.8), V(304, 196, 7), 60],
  听涛园: [V(216.2, 268, 1.65), V(216.4, 287, 3.6), 65],
  丁香园: [V(239.9, 491.7, 1.65), V(228.9, 501, 3), 55],
  桃李园: [V(188.8, 768.4, 1.85), V(165.1, 785.5, 8.6), 62],
  紫荆园: [V(362.3, 833.2, 1.65), V(360.8, 870.8, 10.9), 58],
  芝兰园: [V(738.5, 722.5, 1.7), V(763, 732, 6), 60],
  玉树园: [V(609, 872, 1.7), V(624, 893, 6.5), 62],
  理科楼: [V(-414.8, 214.2, 1.7), V(-450, 196, 3), 60],
  综合体育馆: [V(638.6, -7.9, 2), V(655.4, 49.7, 8), 62],
  蒙民伟楼: [V(-219, 34.1, 1.7), V(-235, 46.2, 4.5), 62],
  李兆基科技大楼: [V(520, -690, 1.7), V(470, -750, 14), 62],
  罗姆楼: [V(1052.7, 142.6, 1.7), V(1006.2, 179.1, 17), 66],
  西门: [V(-790, -424, 1.7), V(-767, -423.4, 4.6), 58],
  老校区鸟瞰: [V(-70, -265, 95), V(20, -60, 0), 45],
  全校鸟瞰: [V(150, -1500, 720), V(170, -100, 0), 45],
};

const renderer = new THREE.WebGLRenderer({ antialias: false, powerPreference: "high-performance" });
renderer.setPixelRatio(Math.min(devicePixelRatio, small ? 1.5 : 1.75));
renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.toneMapping = THREE.AgXToneMapping; renderer.toneMappingExposure = 1.0;
document.body.prepend(renderer.domElement); renderer.domElement.tabIndex = 0;
const scene = new THREE.Scene(), camera = new THREE.PerspectiveCamera(50, 1, 0.15, 5200);
scene.fog = new THREE.FogExp2(0xb9c6cf, 0.0002);

// ---------- sun, sky, shadows ----------
const NOISE = `float h21(vec2 p){p=fract(p*vec2(123.34,456.21));p+=dot(p,p+45.32);return fract(p.x*p.y);}float vn(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h21(i),h21(i+vec2(1,0)),f.x),mix(h21(i+vec2(0,1)),h21(i+vec2(1,1)),f.x),f.y);}float fbm(vec2 p){return vn(p)*.5+vn(p*2.1+3.1)*.27+vn(p*4.3+7.)*.15+vn(p*9.1)*.08;}`;
const skyU = { uS: { value: new THREE.Vector3(0, 1, 0) }, uLow: { value: 1 }, uGnd: { value: 1 } };
const skyMat = new THREE.ShaderMaterial({ side: THREE.BackSide, depthWrite: false, fog: false, uniforms: skyU, vertexShader: "varying vec3 vD;void main(){vD=position;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}", fragmentShader: `varying vec3 vD;uniform vec3 uS;uniform float uLow,uGnd;${NOISE}
void main(){vec3 d=normalize(vD);float h=max(d.y,0.),c=max(0.,dot(d,uS));
vec3 zen=mix(vec3(.13,.17,.34),vec3(.085,.215,.56),uLow),mid=mix(vec3(.55,.42,.40),vec3(.33,.56,.95),uLow),hor=mix(vec3(1.25,.62,.32),vec3(.86,1.0,1.16),uLow);
vec3 s=mix(hor,mid,smoothstep(0.,.24,h));s=mix(s,zen,smoothstep(.12,.95,h));
vec2 q=d.xz/(h+.10)*vec2(.85,1.5);float n=fbm(q*.9+vec2(4.2,1.3)+.35*fbm(q*2.3));float cl=smoothstep(.50,.74,n)*smoothstep(.03,.20,h);
s=mix(s,mix(vec3(1.25,.80,.62),vec3(1.55,1.58,1.62),uLow)*(1.-.22*smoothstep(.62,.85,n)),cl*.78);
s+=mix(vec3(1.4,.55,.2),vec3(1.,.9,.72),uLow)*(pow(c,6.)*.10+pow(c,90.)*.35)+vec3(1.,.93,.8)*30.*smoothstep(.99990,.99996,c);s=mix(s,vec3(.20,.21,.13),smoothstep(-.004,-.03,d.y)*uGnd);gl_FragColor=vec4(s,1.);}` });
const sky = new THREE.Mesh(new THREE.SphereGeometry(4800, 48, 24), skyMat); sky.frustumCulled = false; scene.add(sky);
const csm = new CSM({ maxFar: 260, cascades: small ? 2 : 4, mode: "practical", parent: scene, shadowMapSize: small ? 1536 : 2048, lightDirection: new THREE.Vector3(-1, -1, -1), camera, lightIntensity: 3.6, lightMargin: 160, shadowBias: -0.00012 } as never);
csm.fade = true;
const hemi = new THREE.HemisphereLight(0xdfe8f2, 0x8a806c, 0.95); scene.add(hemi);
const pm = new THREE.PMREMGenerator(renderer), envScene = new THREE.Scene(), envSky = new THREE.Mesh(sky.geometry, skyMat);
const envGround = new THREE.Mesh(new THREE.CircleGeometry(1500, 32).rotateX(-Math.PI / 2), new THREE.MeshBasicMaterial({ color: 0x4c4a3c })); envGround.position.y = -4; envScene.add(envSky, envGround);
const sunDir = new THREE.Vector3(); let envRT: THREE.WebGLRenderTarget | undefined;
let hour = wantedHour();
function setSun(h: number) {
  hour = h; const L = S.sun(h), low = L.low; sunDir.copy(L.dir); skyU.uS.value.copy(sunDir); csm.lightDirection.copy(sunDir).negate();
  for (const l of csm.lights) { l.color.copy(L.color); l.intensity = L.power; }
  skyU.uLow.value = low; renderer.toneMappingExposure = L.exposure; envGround.material.color.set(L.ground); hemi.color.set(L.hemi[0]); hemi.groundColor.set(L.hemi[1]);
  hemi.intensity = 0.95; scene.environmentIntensity = L.env; leafAmb.value = L.leafAmb;
  const f = scene.fog as THREE.FogExp2; f.color.copy(L.fog); f.density = L.fogDensity;
  nite.setSky(L.el, sunDir, h); mv?.setSun(nite.light.dir, nite.light.strength); mv?.setNight(nite.k.value);
  if (nite.due()) { envRT?.dispose(); envRT = pm.fromScene(envScene, 0, 1, 6000); scene.environment = envRT.texture; } // the sky sphere is 4800 m away
}

// ---------- materials ----------
const manager = new THREE.LoadingManager(); let busy = false, idle: (() => void) | null = null;
manager.onStart = () => { busy = true; };
manager.onProgress = (_u, n, t) => document.getElementById("bar")?.style.setProperty("--p", `${Math.round((n / t) * 100)}%`); // the loading screen may already be gone
manager.onLoad = () => { busy = false; idle?.(); };
/** resolves when every texture is in, or after 20 s so one stuck file cannot hold the page */
const settled = () => new Promise<void>((r) => { if (!busy) return r(); idle = r; setTimeout(r, 20000); });
const tl = new THREE.ImageLoader(manager), aniso = Math.min(12, renderer.capabilities.getMaxAnisotropy());
const TEX = new Set<string>(); let mean: Record<string, number[]> = {};
/** what a surface shows until its picture has arrived: its mean colour, flat, matt. An empty texture would be black */
function dot(r: number, g: number, b: number, a = 1) { const c = document.createElement("canvas"), x = c.getContext("2d")!; c.width = c.height = 1; x.fillStyle = `rgba(${r},${g},${b},${a})`; x.fillRect(0, 0, 1, 1); return c; }
const tex = (f: string, srgb = false) => { const q = /_n\./.test(f) ? [128, 128, 255] : /_r\./.test(f) ? [215, 215, 215] : mean[f.replace(/_c\..*/, "")], t = new THREE.Texture(q ? dot(q[0]!, q[1]!, q[2]!) : dot(0, 0, 0, 0)); t.needsUpdate = true;
  tl.load(`/public/tex/${f}`, (i) => { t.dispose(); t.image = i; t.needsUpdate = true; }); /* dispose: the picture has another size */ t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = aniso; if (srgb) t.colorSpace = THREE.SRGBColorSpace; t.flipY = false; return t; };
const time = { value: 0 }, leafAmb = { value: 0.34 }, mats = new Map<string, THREE.Material>();
const nite = night({ scene, camera, renderer, csm, hemi, sky: skyMat, envGround, leafAmb, small, time });
const S = seasons({ scene, csm, renderer, manager, sky: skyMat, small, time, changed: () => { setSun(hour); sp.set(1e9, 0, 0); mv?.setCold(cold()); clk.mark(); } });
/** CSM owns onBeforeCompile, so chain ours after it */
function hook(m: THREE.MeshStandardMaterial, fn: (s: THREE.WebGLProgramParametersWithUniforms) => void, key: string) {
  csm.setupMaterial(m); const a = m.onBeforeCompile; m.onBeforeCompile = (s, r) => { a.call(m, s, r); fn(s); }; m.customProgramCacheKey = () => key;
}
/** slow colour drift over walls and ground, so tiling does not show */
const weather = (amt: number) => (s: THREE.WebGLProgramParametersWithUniforms) => {
  s.vertexShader = s.vertexShader.replace("#include <common>", "#include <common>\nvarying vec3 vWp;").replace("#include <begin_vertex>", "#include <begin_vertex>\nvWp=(modelMatrix*vec4(transformed,1.)).xyz;");
  s.fragmentShader = s.fragmentShader.replace("#include <common>", `#include <common>\nvarying vec3 vWp;${NOISE}`).replace("#include <map_fragment>", `#include <map_fragment>\n{vec2 q=vec2(vWp.x+vWp.z*.83,vWp.y*.5+vWp.z*.4);float w=fbm(q*.45)*.65+fbm(q*2.3+9.)*.35;diffuseColor.rgb*=mix(1.,.55+.95*w,${amt.toFixed(2)});}`);
};
/** triangles wound against their own normals would be culled (a floor seen from above disappears): turn them round */
function faceRight(g: THREE.BufferGeometry) {
  const I = g.index, p = g.attributes.position, n = g.attributes.normal; if (!I || !p || !n) return;
  for (let i = 0; i < I.count; i += 3) {
    const a = I.getX(i), b = I.getX(i + 1), c = I.getX(i + 2), ax = p.getX(a), ay = p.getY(a), az = p.getZ(a), ux = p.getX(b) - ax, uy = p.getY(b) - ay, uz = p.getZ(b) - az, vx = p.getX(c) - ax, vy = p.getY(c) - ay, vz = p.getZ(c) - az;
    if ((uy * vz - uz * vy) * (n.getX(a) + n.getX(b) + n.getX(c)) + (uz * vx - ux * vz) * (n.getY(a) + n.getY(b) + n.getY(c)) + (ux * vy - uy * vx) * (n.getZ(a) + n.getZ(b) + n.getZ(c)) < 0) { I.setX(i + 1, c); I.setX(i + 2, b); }
  }
}
function material(name: string, src: THREE.Material): THREE.Material {
  const key = name.replace(/\.\d+$/, "").replace(/@(?!white).*/, ""), old = mats.get(key); if (old) return old;
  const s0 = src as THREE.MeshStandardMaterial; let m: THREE.MeshStandardMaterial; const pp = mids[key]; if (pp) { s0.color.setRGB(pp[0]!, pp[1]!, pp[2]!); s0.roughness = pp[3]!; s0.metalness = pp[4]!; }
  const base = key.replace(/@.*/, ""), white = key !== base;
  if (TEX.has(base)) {
    m = new THREE.MeshStandardMaterial({ map: tex(`${base}_c.jpg`, true), normalMap: tex(`${base}_n.jpg`), roughnessMap: tex(`${base}_r.jpg`), roughness: 1, normalScale: new THREE.Vector2(0.9, 0.9) });
    m.name = key; if (key === "grass") m.color.set(0xb4c690); if (white) m.color.setRGB(1.32, 1.33, 1.38);
    hook(m, weather(white ? 0.16 : key === "grass" || key === "soil" ? 0.5 : 0.55), "weather" + (white ? "w" : key === "grass"));
  } else {
    m = s0.clone(); m.name = key; m.envMapIntensity = 1;
    if (/^card_/.test(key)) { m = foliage(key); mats.set(key, m); return m; }
    if (/^ins_/.test(key)) { m.map = tex(`${key}.png`, true); m.color.set(0xffffff); m.alphaTest = 0.4; }
    if (key === "glass") { m.color.set(0x07090b); m.roughness = 0.06; m.metalness = 0; m.envMapIntensity = 1.5; }
    if (/water|gr_pool/.test(key)) { m.color.set(0x16221c); m.roughness = 0.08; m.envMapIntensity = 1.6; }
    if (key.startsWith("vc")) { m.vertexColors = true; m.color.set(0xffffff); m.roughness = key === "vcsatin" ? 0.3 : key === "vcmetal" ? 0.42 : 0.82; m.metalness = key === "vcmetal" ? 0.75 : 0; }
    if (/glass|glaz/.test(key) && key !== "glass") { m.roughness = Math.min(m.roughness, 0.12); m.envMapIntensity = 1.4; }
    if (key === "globe") { m.emissive.set(0xfff1cf); m.emissiveIntensity = 0.35; }
    csm.setupMaterial(m);
  }
  m.side = /^(grass|water)/.test(key) ? THREE.FrontSide : THREE.DoubleSide; if (/^(soil|g_)/.test(key)) m.shadowSide = THREE.BackSide; /* a face seen from behind must not be a hole */ mats.set(key, m); return m;
}

/** alpha-tested leaf cards: the crown's own soft normals on both sides, sun glowing through, cut-out kept stable in the distance */
function foliage(name: string, board = false) {
  const n = new THREE.MeshStandardMaterial({ roughness: 0.75, color: 0xffffff, vertexColors: !board, side: THREE.DoubleSide, alphaTest: 0.4, envMapIntensity: 0.9 });
  const k = name.replace(/\.\d+$/, "").replace(/^card_/, "leaf_"); S.leaf(n, k);
  hook(n, (s) => {
    if (!board) wind(".018*max(0.,position.y-2.)*.35")(s);
    s.uniforms.uSun = { value: sunDir }; s.uniforms.uAmb = leafAmb; s.uniforms.uNsun = nite.sun;
    s.fragmentShader = s.fragmentShader.replace("#include <common>", "#include <common>\nuniform vec3 uSun;uniform float uAmb,uNsun;")
      .replace("#include <alphatest_fragment>", "{vec2 px=vMapUv*vec2(textureSize(map,0));float lod=max(0.,.5*log2(max(dot(dFdx(px),dFdx(px)),dot(dFdy(px),dFdy(px)))));diffuseColor.a*=1.+lod*.28;}\n#include <alphatest_fragment>")
      .replace("#include <normal_fragment_begin>", "vec3 normal=normalize(vNormal);vec3 nonPerturbedNormal=normal;")
      .replace("#include <opaque_fragment>", `{vec3 vd=normalize(vViewPosition);float bl=uNsun*pow(max(0.,dot(-vd,normalize((viewMatrix*vec4(uSun,0.)).xyz))),3.);outgoingLight+=diffuseColor.rgb*(uAmb*vec3(.95,1.05,.85)+vec3(1.1,1.15,.5)*bl*${board ? ".2" : ".5"});}\n#include <opaque_fragment>`);
  }, board ? "board" : "leaf");
  return n;
}

// ---------- load ----------
type Tree = { k: string; x: number; y: number; s: number; r: number; v: number; z?: number };
type Poly = { o: [number, number][]; h: [number, number][][] };
type Place = { trees: Tree[]; lawn: Poly[]; plant: Poly[]; solids: number[][][]; props: Record<string, number[][]>; tiles: Record<string, [number, number, number, number]>; boards: Record<string, number> };
const draco = new DRACOLoader(manager).setDecoderPath("/public/draco/"), gl = new GLTFLoader(manager).setDRACOLoader(draco);
const inside = (p: number[][], x: number, y: number) => { let c = false; for (let i = 0, j = p.length - 1; i < p.length; j = i++) { const a = p[i]!, b = p[j]!; if (a[1]! > y !== b[1]! > y && x < ((b[0]! - a[0]!) * (y - a[1]!)) / (b[1]! - a[1]!) + a[0]!) c = !c; } return c; };
const wind = (amp: string) => (s: THREE.WebGLProgramParametersWithUniforms) => {
  s.uniforms.uT = time;
  s.vertexShader = s.vertexShader.replace("#include <common>", "#include <common>\nuniform float uT;").replace("#include <begin_vertex>", `#include <begin_vertex>
#ifdef USE_INSTANCING
{vec3 o=instanceMatrix[3].xyz;float k=${amp};transformed.x+=k*(sin(uT*1.1+o.x*.3+position.y*.35)+.5*sin(uT*2.7+position.x*1.7+o.z));transformed.z+=k*.7*sin(uT*1.4+o.z*.27+position.x*.6);}
#endif`);
};
const T = 200, NEAR_T = small ? 90 : 190, NEAR = small ? 45 : 70, up = new THREE.Vector3(0, 1, 0);
const vcol = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.78, envMapIntensity: 0.8, side: THREE.DoubleSide }); vcol.name = "vcol"; csm.setupMaterial(vcol);
const farT = new Map<string, THREE.Mesh>(), nearT = new Map<string, THREE.Group | "loading">(); let place: Place, mids: Record<string, number[]> = {};
/** walls people cannot walk through, in 60 m cells */
const wall = new Map<string, number[][][]>();
const blocked = (x: number, z: number) => (wall.get(`${Math.floor(x / 60)}|${Math.floor(-z / 60)}`) ?? []).some((p) => inside(p, x, -z));
/** outlines of the real buildings, railings, benches ... for the one who walks (web/walls_make.ts); without them the outlines above do */
let solid: Promise<Walls | undefined> = Promise.resolve(undefined);
let live = 0;
async function openTile(id: string) {
  nearT.set(id, "loading"); live++;
  try {
    const g = (await gl.loadAsync(`/public/c/n_${id}.glb`)).scene, [ix, iy] = id.split("_").map(Number) as [number, number]; g.position.copy(V((ix + 0.5) * T, (iy + 0.5) * T, 0));
    g.traverse((o) => { const m = o as THREE.Mesh; if (!m.isMesh) return; faceRight(m.geometry); const n = (m.material as THREE.Material).name.replace(/^X_/, ""); (m.material as THREE.Material).dispose(); m.material = material(n, new THREE.MeshStandardMaterial()); m.castShadow = !m.name.startsWith("G_"); m.receiveShadow = true; m.userData.leaf = /^card_/.test(n); });
    if (nearT.get(id) !== "loading") { free(g); return; }
    nearT.set(id, g); nite.tile(g); scene.add(g); const f = farT.get(id); if (f) f.visible = false; g.updateMatrixWorld(true); sp.set(1e9, 0, 0);
  } catch (e) { console.warn("tile", id, e); } finally { live--; }
}
const free = (g: THREE.Object3D) => g.traverse((o) => (o as THREE.Mesh).geometry?.dispose());
/** fine tiles around the camera, coarse ones elsewhere */
function stream() {
  const p = fly?.p1 ?? camera.position, h = Math.max(0, p.y - 25), want: [number, string][] = [];
  for (const id of Object.keys(place.tiles)) {
    // a tile holds whole buildings, so its box may reach over the 200 m grid
    const [x0, y0, x1, y1] = place.tiles[id]!, d = Math.hypot(Math.max(0, x0 - p.x, p.x - x1), Math.max(0, y0 + p.z, -p.z - y1), h), has = nearT.get(id);
    if (d < NEAR_T && !has) want.push([d, id]);
    else if (d > NEAR_T * 1.35 && has) { nearT.delete(id); if (has !== "loading") { scene.remove(has); free(has); } const f = farT.get(id); if (f) f.visible = true; }
  }
  want.sort((a, b) => a[0] - b[0]); for (const [, id] of want.slice(0, Math.max(0, 4 - live))) void openTile(id); return want.length;
}
/** coarse levels live in big cells; an instance hides while the small cell it belongs to shows the fine model (same test as pickLod) */
const eye = { value: new THREE.Vector3() };
const cut = (size: number, near: number, far = 1e9) => (s: THREE.WebGLProgramParametersWithUniforms) => {
  s.uniforms.uEye = eye; s.uniforms.uCut = { value: new THREE.Vector3(size, near, far) };
  s.vertexShader = s.vertexShader.replace("#include <common>", "#include <common>\nuniform vec3 uEye,uCut;").replace("#include <project_vertex>", `#ifdef USE_INSTANCING
{vec2 o=instanceMatrix[3].xz,cc=(floor(o/uCut.x)+.5)*uCut.x;float d=length(vec3(cc-uEye.xz,uEye.y))-uCut.x*.43;if(d<uCut.y||d>uCut.z)transformed=vec3(0.);}
#endif
#include <project_vertex>`);
};
const chain = (m: THREE.Material, fn: (s: THREE.WebGLProgramParametersWithUniforms) => void, key: string) => { const a = m.onBeforeCompile, k = m.customProgramCacheKey?.bind(m); m.onBeforeCompile = (s, r) => { a.call(m, s, r); fn(s); }; m.customProgramCacheKey = () => `${k?.() ?? ""}|${key}`; return m; };
/** instanced things in square cells, each cell with up to three levels */
type Cell = { x: number; z: number; r: number; lv: { d: number; o: THREE.Object3D[]; make: () => THREE.Object3D[] }[]; cur: number };
const cellsL: Cell[] = [];
function pickLod() {
  const p = camera.position, lift = Math.max(0, p.y - 12); eye.value.set(p.x, lift, p.z);
  for (const c of cellsL) {
    const d = Math.hypot(c.x - p.x, c.z - p.z, lift) - c.r; const n = c.lv.findIndex((l) => d < l.d); if (n === c.cur) continue;
    if (c.cur >= 0) for (const o of c.lv[c.cur]!.o) o.visible = false; if (n >= 0) { const l = c.lv[n]!; if (!l.o.length) { l.o = l.make(); for (const o of l.o) { o.matrixAutoUpdate = false; scene.add(o); } } for (const o of l.o) o.visible = true; } c.cur = n;
  }
}
function split<A>(L: A[], xy: (a: A) => [number, number], size: number) { const m = new Map<string, A[]>(); for (const a of L) { const [x, y] = xy(a), k = `${Math.floor(x / size)}|${Math.floor(y / size)}`; (m.get(k) ?? m.set(k, []).get(k)!).push(a); } return m; }
function instanced(g: THREE.BufferGeometry, m: THREE.Material, rows: { x: number; y: number; z: number; r: number; s: number; c?: THREE.Color }[], base: THREE.Matrix4 | null, cast: boolean, leaf: boolean, recv = true) {
  const im = new THREE.InstancedMesh(g, m, rows.length), M = new THREE.Matrix4(), Q = new THREE.Quaternion(), S = new THREE.Vector3();
  rows.forEach((t, i) => { M.compose(V(t.x, t.y, t.z), Q.setFromAxisAngle(up, (t.r * Math.PI) / 180), S.setScalar(t.s)); if (base) M.multiply(base); im.setMatrixAt(i, M); if (t.c) im.setColorAt(i, t.c); });
  im.castShadow = cast; im.receiveShadow = recv; im.userData.leaf = leaf; im.computeBoundingSphere(); return im;
}
async function load() {
  const J = (f: string) => fetch(`/public/c/${f}`).then((r) => r.json());
  const [names, avg] = await Promise.all([J("tex.json") as Promise<string[]>, J("texavg.json") as Promise<typeof mean>]); mean = avg; for (const n of names) TEX.add(n);
  const [far, trees, props, pl, mm] = await Promise.all([gl.loadAsync("/public/c/far.glb"), gl.loadAsync("/public/c/trees.glb"), gl.loadAsync("/public/c/props.glb"), J("place.json") as Promise<Place>, J("materials.json") as Promise<Record<string, number[]>>, S.ready]);
  S.place(pl); place = pl; solid = walls("/public/c/", pl.trees).catch((e) => { console.error(e); return undefined; }); mids = mm; await nite.ready; nite.place(pl); tour = guide({ scene, camera, dom: renderer.domElement, props: pl.props, views: VIEWS, go: (n, v) => go(n, false, v), walls: () => [...[...nearT.values()].filter((g) => g !== "loading"), ...[...farT.values()].filter((f) => f.visible)] });
  for (const q of pl.solids) { const xs = q.map((p) => p[0]!), ys = q.map((p) => p[1]!); for (let i = Math.floor(Math.min(...xs) / 60); i <= Math.floor(Math.max(...xs) / 60); i++) for (let j = Math.floor(Math.min(...ys) / 60); j <= Math.floor(Math.max(...ys) / 60); j++) { const k = `${i}|${j}`; (wall.get(k) ?? wall.set(k, []).get(k)!).push(q); } }
  far.scene.updateMatrixWorld(true);
  for (const o of [...far.scene.children] as THREE.Mesh[]) { const id = o.name.slice(2); o.material = nite.far(o, mm, id === "land"); o.receiveShadow = true; o.castShadow = id !== "land"; scene.add(o); farT.set(id, o); }
  // trees
  const variants = new Map<string, THREE.Object3D[]>(), bark = new Map<string, THREE.Material>();
  trees.scene.updateMatrixWorld(true); for (const c of [...trees.scene.children]) { const k = c.name.replace(/_\d+$/, ""); (variants.get(k) ?? variants.set(k, []).get(k)!).push(c); }
  const leafM = (n: string) => { let m = bark.get(n); if (!m) { if (/^card_/.test(n)) m = foliage(n); else { m = material(n, new THREE.MeshStandardMaterial()); } bark.set(n, m); } return m; };
  const tint = (t: Tree) => new THREE.Color().setHSL(0.22 + 0.03 * Math.sin(t.x * 7 + t.y), 0.12, 0.86 + 0.12 * Math.sin(t.y * 3.7));
  const bmat = new Map<string, THREE.Material>(), bgeo = new Map<string, THREE.BufferGeometry>();
  const board = (id: string) => {
    if (!bgeo.has(id)) {
      const h = pl.boards[id] ?? 10, g = new THREE.BufferGeometry(), P: number[] = [], U: number[] = [], N: number[] = [], I: number[] = [];
      for (let i = 0; i < 3; i++) { const a = (i * Math.PI) / 3, c = Math.cos(a) * h * 0.5, d = Math.sin(a) * h * 0.5, b = i * 4; for (const [sx, sy] of [[-1, 0], [1, 0], [1, 1], [-1, 1]] as const) { P.push(c * sx, sy * h - 0.1, d * sx); U.push((sx + 1) / 2, 1 - sy); const l = Math.hypot(0.55, sy * 0.9 + 0.25); N.push((c / h) * 1.1 * sx / l, (sy * 0.9 + 0.25) / l, (d / h) * 1.1 * sx / l); } I.push(b, b + 1, b + 2, b, b + 2, b + 3); }
      g.setAttribute("position", new THREE.Float32BufferAttribute(P, 3)); g.setAttribute("uv", new THREE.Float32BufferAttribute(U, 2)); g.setAttribute("normal", new THREE.Float32BufferAttribute(N, 3)); g.setIndex(I); bgeo.set(id, g); bmat.set(id, foliage(`board_${id}`, true));
    }
    return [bgeo.get(id)!, bmat.get(id)!] as const;
  };
  const kinds = new Map<string, Tree[]>(); for (const t of pl.trees) { const vs = variants.get(t.k); if (!vs) continue; const id = `${t.k}_${t.v % vs.length}`; (kinds.get(id) ?? kinds.set(id, []).get(id)!).push(t); }
  const mid = (k: string, size: number) => { const [i, j] = k.split("|").map(Number) as [number, number]; return { x: (i + 0.5) * size, z: (j + 0.5) * size, r: size * 0.43, cur: -1 }; };
  for (const [id, L] of kinds) {
    const root = variants.get(id.replace(/_\d+$/, ""))![+id.match(/\d+$/)![0]]!, lowly = (pl.boards[id] ?? 10) < 3.2, dn = lowly ? NEAR * 0.7 : NEAR;
    const rowsOf = (rows: Tree[]) => rows.map((t) => ({ ...t, z: t.z ?? 0.02, c: tint(t) }));
    for (const [k, rows] of split(L, (t) => [t.x, -t.y], 65)) {
      cellsL.push({ ...mid(k, 65), lv: [{ d: dn, o: [], make: () => { const R = rowsOf(rows), o: THREE.Object3D[] = []; root.traverse((q) => { const m = q as THREE.Mesh; if (!m.isMesh) return; const n = (m.material as THREE.Material).name.replace(/\.\d+$/, ""), lf = /^(card|leaf)/.test(n); o.push(instanced(m.geometry, leafM(n), lf ? R : R.map((r) => ({ ...r, c: undefined })), m.matrixWorld, true, lf)); }); return o; } }] });
    }
    if (id in pl.boards) { const [g, m] = board(id); chain(m, cut(65, dn, lowly ? 320 : 1e9), "cut"); for (const [k, rows] of split(L, (t) => [t.x, -t.y], 390)) cellsL.push({ ...mid(k, 390), lv: [{ d: lowly ? 320 : 1e9, o: [], make: () => [instanced(g, m, rowsOf(rows), null, !lowly, true, false)] }] }); }
  }
  // bicycles, people, lamps, cars ...
  const pg = new Map<string, THREE.BufferGeometry>(); props.scene.updateMatrixWorld(true); props.scene.traverse((o) => { const m = o as THREE.Mesh; if (m.isMesh) { let n = m.name; for (let q: THREE.Object3D | null = m; q && !/_L\d$|@\d$/.test(n); q = q.parent) n = q.name; pg.set(n.replace("@", "_L"), m.geometry.applyMatrix4(m.matrixWorld)); } });
  const coarse = new Map<number, THREE.Material>();
  const farM = (big: number) => { let m = coarse.get(big); if (!m) { m = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.78, envMapIntensity: 0.8 }); m.name = "vcol"; csm.setupMaterial(m); chain(m, cut(50, 38 * big, 190 * big), "cut"); coarse.set(big, m); } return m; };
  for (const [k, L] of Object.entries(pl.props)) {
    if (/^(person_walk|person_stand|sit_bench|rider|jog|push_bike)_/.test(k)) continue; // these move: web/movers.ts
    const g1 = pg.get(`${k}_L1`), g0 = pg.get(`${k}_L0`) ?? g1; if (!g1) { console.warn("no asset", k); continue; }
    S.figure(k, g1); S.figure(k, g0); g1.computeBoundingSphere(); const r = g1.boundingSphere!.radius, big = r > 2.6 ? 3 : r > 1.6 ? 1.6 : 1, R = (rows: number[][]) => rows.map((t) => ({ x: t[0]!, y: t[1]!, z: t[2]!, r: t[3]!, s: t[4]! }));
    for (const [c, rows] of split(L, (t) => [t[0]!, -t[1]!], 50)) cellsL.push({ ...mid(c, 50), lv: [{ d: 38 * big, o: [], make: () => [instanced(g1, vcol, R(rows), null, true, false)] }] });
    for (const [c, rows] of split(L, (t) => [t[0]!, -t[1]!], 250)) cellsL.push({ ...mid(c, 250), lv: [{ d: 190 * big, o: [], make: () => [instanced(g0!, farM(big), R(rows), null, big > 1, false)] }] });
  }
  grass(pl);
}
// ---------- grass: blades in a ring that follows the camera, masked by the lawn polygons ----------
let grassMesh: THREE.InstancedMesh | undefined, moveMask = (_x: number, _z: number) => {}; const gUni = { uC: { value: new THREE.Vector2() }, uO: { value: new THREE.Vector2(1e6, 0) }, uM: { value: null as THREE.Texture | null } };
function grass(p: Pick<Place, "plant" | "lawn">) {
  const N = 1024, W = 420, c = document.createElement("canvas"), g = c.getContext("2d")!; c.width = c.height = N;
  const box = (l: Poly[], col: string) => l.map((q) => { const xs = q.o.map((v) => v[0]), ys = q.o.map((v) => v[1]); return { q, col, x0: Math.min(...xs), x1: Math.max(...xs), y0: Math.min(...ys), y1: Math.max(...ys) }; });
  const all = [...box(p.plant, "#800000"), ...box(p.lawn, "#ff0000")], t = new THREE.CanvasTexture(c); t.flipY = false; gUni.uM.value = t;
  /** the mask is a 420 m window that jumps along with the camera */
  moveMask = (x, z) => {
    if (Math.hypot(x - gUni.uO.value.x, z - gUni.uO.value.y) < 120) return; gUni.uO.value.set(x, z); g.fillStyle = "#000"; g.fillRect(0, 0, N, N); const y = -z, H = W / 2;
    for (const { q, col, x0, x1, y0, y1 } of all) { if (x1 < x - H || x0 > x + H || y1 < y - H || y0 > y + H) continue; g.fillStyle = col; g.beginPath(); for (const r of [q.o, ...q.h]) { r.forEach(([a, b], i) => { const u = ((a - x + H) / W) * N, v = ((-b - z + H) / W) * N; i ? g.lineTo(u, v) : g.moveTo(u, v); }); g.closePath(); } g.fill("evenodd"); }
    t.needsUpdate = true;
  };
  const n = small ? 45000 : 150000, R = 24, geo = new THREE.BufferGeometry();
  geo.setAttribute("position", new THREE.Float32BufferAttribute([-0.006, 0, 0, 0.006, 0, 0, -0.004, 0.55, 0, 0.004, 0.55, 0, 0, 1, 0], 3)); geo.setIndex([0, 1, 2, 2, 1, 3, 2, 3, 4]); geo.setAttribute("normal", new THREE.Float32BufferAttribute(Array(5).fill([0, 1, 0]).flat(), 3));
  const m = new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: 0.8, side: THREE.DoubleSide }); m.name = "blade";
  hook(m, (s) => {
    Object.assign(s.uniforms, gUni, { uT: time });
    s.vertexShader = s.vertexShader.replace("#include <common>", `#include <common>\nuniform vec2 uC,uO;uniform sampler2D uM;uniform float uT;varying vec3 vG;${NOISE}`).replace("#include <begin_vertex>", `
vec2 o=instanceMatrix[3].xz;const float R=${R}.;vec2 w=mod(o-uC+R,2.*R)-R+uC;float d=distance(w,uC);
float mk=texture2D(uM,(w-uO+${W / 2}.)/${W}.).r;float lawn=step(.75,mk);float on=step(.25,mk);
float r1=h21(w*7.13),r2=h21(w*3.7+5.);float ht=mix(mix(.04,.10,r1),mix(.03,.062,r1),lawn)*on*(1.-smoothstep(R*.55,R*.98,d));
float a=r2*6.283;vec3 transformed=vec3(position.x*(1.+d*.09),position.y*ht,0.);transformed.xz=mat2(cos(a),sin(a),-sin(a),cos(a))*transformed.xz;
transformed.xz+=vec2(cos(a*3.),sin(a*3.))*ht*.55*position.y*position.y+position.y*position.y*.012*vec2(sin(uT*1.7+w.x),cos(uT*1.3+w.y));
transformed+=vec3(w.x-o.x,.06,w.y-o.y);if(ht<.004)transformed.y=-5.;
vG=mix(vec3(.075,.125,.022),vec3(.165,.245,.05),position.y)*(.72+.56*r1)*mix(.85,1.12,vn(w*.35));if(r2>.95)vG=mix(vG,vec3(.26,.25,.10),.6);`);
    s.fragmentShader = s.fragmentShader.replace("#include <common>", "#include <common>\nvarying vec3 vG;").replace("#include <map_fragment>", "diffuseColor.rgb=vG;").replace("#include <normal_fragment_begin>", "vec3 normal=normalize(vNormal);vec3 nonPerturbedNormal=normal;");
  }, "grass");
  grassMesh = new THREE.InstancedMesh(geo, m, n); const M = new THREE.Matrix4(); for (let i = 0; i < n; i++) grassMesh.setMatrixAt(i, M.makeTranslation(Math.random() * 2 * R, 0, Math.random() * 2 * R));
  grassMesh.frustumCulled = false; grassMesh.userData.leaf = true; grassMesh.receiveShadow = true; scene.add(grassMesh);
}

// ---------- moving around ----------
const orbit = new OrbitControls(camera, renderer.domElement); orbit.enableDamping = true; orbit.maxPolarAngle = 2.3; orbit.minDistance = 2; orbit.maxDistance = 1500; orbit.zoomToCursor = true;
let walking = false, yaw = 0, pitch = 0, fly: null | { p0: THREE.Vector3; p1: THREE.Vector3; q0: THREE.Vector3; q1: THREE.Vector3; f0: number; f1: number; t: number; d: number } = null;
const keys = new Set<string>(), EYE = 1.65; let hintT = 0;
const hint = (s: string) => { $("hint").textContent = s; $("hint").style.opacity = "1"; clearTimeout(hintT); hintT = window.setTimeout(() => ($("hint").style.opacity = "0"), 5200); };
function setWalk(on: boolean) {
  walking = on; orbit.enabled = !on;
  if (on) { const d = new THREE.Vector3(); camera.getWorldDirection(d); yaw = Math.atan2(-d.x, -d.z); pitch = Math.asin(d.y); if (camera.position.y > 4) { const t = orbit.target; camera.position.set(t.x, EYE, t.z); if (blocked(t.x, t.z)) camera.position.set(4, EYE, 120); } hint("W A S D 或方向键走动，按住 Shift 走快些，拖动鼠标转头"); renderer.domElement.focus(); }
  else { const d = new THREE.Vector3(); camera.getWorldDirection(d); orbit.target.copy(camera.position).addScaledVector(d, 25); orbit.target.y = Math.max(1, orbit.target.y); hint("拖动旋转，滚轮拉近，右键平移"); }
}
const mark = (n: string) => { for (const b of $("nav").children) { b.setAttribute("aria-pressed", String(b.textContent === n)); if (b.textContent === n) b.scrollIntoView({ inline: "center", block: "nearest" }); } };
function go(n: string, now = false, v = VIEWS[n]!) {
  if (skate?.on) { const d = v[1].clone().sub(v[0]); skate.place(v[0].x, v[0].z, Math.atan2(d.x, d.z)); mark(n); sp.set(1e9, 0, 0); return; } if (walking) setWalk(false);
  mark(n);
  const wide = camera.aspect < 1 ? Math.min(82, v[2] * 1.45) : v[2];
  if (now || camera.position.distanceTo(v[0]) > 380 || matchMedia("(prefers-reduced-motion: reduce)").matches) { camera.position.copy(v[0]); orbit.target.copy(v[1]); camera.fov = wide; camera.updateProjectionMatrix(); csm.updateFrustums(); sp.set(1e9, 0, 0); orbit.update(); return; }
  fly = { p0: camera.position.clone(), p1: v[0], q0: orbit.target.clone(), q1: v[1], f0: camera.fov, f1: wide, t: 0, d: 2.6 };
}
let skate: ReturnType<typeof player> | undefined, tour: ReturnType<typeof guide> | undefined;
// ---------- rooms behind the doors (web/interior.ts) ----------
let rooms: RoomRef[] = [], inn: ReturnType<typeof interiors> | undefined, cameFrom: RoomRef | undefined, wayBefore: ModeName | "" = "", nearDoor = "";
const fade = $("fade"), dark = (on: boolean, s = "") => { fade.textContent = s; fade.classList.toggle("on", on); return new Promise<void>((r) => setTimeout(r, on ? 260 : 0)); };
const swapScene = (s: THREE.Scene) => { view.scene = s; ao.scene = s; ao.blendIntensity = s === scene ? 0.85 : 0.5; };
function roomBar() {
  const at = inn?.room; $("rooms").replaceChildren(); document.body.classList.toggle("indoors", !!at); if (!at) return; const add = (n: string, f: () => void, on = false) => { const b = document.createElement("button"); b.textContent = n; if (on) b.setAttribute("aria-pressed", "true"); b.onclick = () => { b.blur(); f(); }; $("rooms").append(b); };
  add("出门", () => inn!.leave()); for (const r of rooms) if (r.group === cameFrom?.group && rooms.filter((q) => q.group === r.group).length > 1) add(r.name.replace(r.group, "").trim() || r.name, () => { if (r.id !== at.d.id) void enter(r); }, r.id === at.d.id); for (const v of at.d.views) add(v[0], () => inn!.see(v[0]));
}
async function enter(r: RoomRef) {
  if (!mv) return hint("正在载入行人和车辆，稍等一下"); inn ??= interiors({ renderer, camera, draco, csm, uSun: mv.uSun, uDark: mv.uDark, night: () => nite.k.value, hint, leave: outside }); const first = !inn.on; await dark(true, `正在进入${r.name}`);
  if (first) { wayBefore = skate?.on ? skate.mode : ""; if (skate?.on) await skate.set(false); fly = null; walking = false; orbit.enabled = false; }
  try { await inn.enter(r.id); cameFrom = r; const f = camera.aspect < 1 ? 82 : 66; camera.fov = f; camera.updateProjectionMatrix(); swapScene(inn.room!.scene); roomBar(); hint("W A S D 走动，拖动鼠标转头，V 看全身，Esc 出门"); } catch (e) { console.error(e); hint("室内没有载入成功"); if (!inn.on) outside(); }
  void dark(false);
}
/** back in front of the door */
function outside() {
  swapScene(scene); setSun(hour); roomBar(); const r = cameFrom; cameFrom = undefined; doorAsk(true); if (!r) { if (!wayBefore) offWay(); return; } const [x, y, h] = r.door, a = (h * Math.PI) / 180; camera.position.set(x, 1.65, -y); camera.lookAt(x + Math.sin(a), 1.65, -y - Math.cos(a)); fovs(62); sp.set(1e9, 0, 0); void onWay(wayBefore || "foot"); hint(`从${r.group}出来了`);
}
/** the button that leads in: shown near a door, and while looking at a building that has rooms */
let shown = 0; function doorAsk(force = false) {
  if (inn?.on) { if (!nearDoor && !force) return; nearDoor = ""; $("enter").replaceChildren(); return; }
  const p = skate?.on ? skate.at : camera.position, d = (r: RoomRef) => Math.hypot(r.door[0] - p.x, r.door[1] + p.z), R = skate?.on ? 9 : 75, best = rooms.filter((r) => d(r) < R).sort((a, b) => d(a) - d(b))[0], key = best ? best.group : ""; if (key === nearDoor && !force) return; nearDoor = key; shown++;
  $("enter").replaceChildren(...(best ? rooms.filter((r) => r.group === best.group) : []).map((r, i) => { const b = document.createElement("button"); b.textContent = (i ? "" : "进入 ") + r.name; if (!i) { const k = document.createElement("kbd"); k.textContent = "F"; b.append(k); } b.onclick = () => { b.blur(); void enter(r); }; return b; }));
}
window.addEventListener("keydown", (e) => { if (e.code !== "KeyF" || e.metaKey || e.ctrlKey || e.altKey || inn?.on || !nearDoor) return; const b = $("enter").querySelector("button"); if (b) { b.click(); e.preventDefault(); e.stopImmediatePropagation(); } }, true);
void fetch("/public/c/rooms.json").then((r) => r.json()).then((q) => { rooms = q; });
const WAYS: [string, ModeName | ""][] = [["环看", ""], ["步行", "foot"], ["轮滑", "skates"], ["自行车", "bike"], ["滑板", "board"]];
for (const [n, m] of WAYS) { const b = document.createElement("button"); b.textContent = n; b.dataset.way = m; b.onclick = () => { b.blur(); if (m) void onWay(m); else offWay(); }; $("ways").append(b); }
const ways = (m: string) => { for (const b of $("ways").children as Iterable<HTMLElement> & HTMLCollection) b.setAttribute("aria-pressed", String((b as HTMLElement).dataset.way === m)); }; ways("");
/** sets out where one stands or looks: on foot, on skates, by bicycle or skateboard */
async function onWay(m: ModeName) {
  if (!mv) return hint("正在载入行人和车辆，稍等一下"); const w = await solid; skate ??= player({ scene, csm, camera, dom: renderer.domElement, base: "/public/c/", world: place, blocked, inside, agents: () => mv!.agents, uSun: mv.uSun, uDark: mv.uDark, floor: floors(() => nearT), walls: w, hint, onExit: offWay, onMode: ways }); if (skate.on) { await skate.ride(m); return; }
  const d = new THREE.Vector3(); camera.getWorldDirection(d); const p = walking || camera.position.y < 4 ? camera.position : orbit.target; fly = null; walking = false; orbit.enabled = false;
  try { await skate.set(true, m, p.x, p.z, Math.atan2(d.x, d.z)); fovs(62); Object.assign(window, { skate }); } catch (e) { console.error(e); hint("人物没有载入成功，刷新页面再试"); offWay(); }
}
function offWay() { if (skate?.on) void skate.set(false); ways(""); setWalk(false); }
const fovs = (f: number) => { camera.fov = camera.aspect < 1 ? Math.min(82, f * 1.3) : f; camera.updateProjectionMatrix(); csm.updateFrustums(); sp.set(1e9, 0, 0); };
for (const n of Object.keys(VIEWS)) { const b = document.createElement("button"); b.textContent = n; b.onclick = () => go(n); $("nav").append(b); }
const clk = dayClock({ get: () => hour, set: (h, q) => { nite.running = q; setSun(h); sp.set(1e9, 0, 0); }, el: (h) => S.sun(h).el });
window.addEventListener("keydown", (e) => { if (skate?.on || inn?.on || (e.target as HTMLElement).tagName === "INPUT") return; const k = e.key.toLowerCase(); if (/^(w|a|s|d|arrow.*|shift)$/.test(k)) { if (k !== "shift") void onWay("foot"); e.preventDefault(); } });
window.addEventListener("keyup", (e) => keys.delete(e.key.toLowerCase())); addEventListener("blur", () => keys.clear());
let drag: { x: number; y: number; id: number } | null = null, stick = { x: 0, y: 0 };
renderer.domElement.addEventListener("pointerdown", (e) => { fly = null; if (walking) { drag = { x: e.clientX, y: e.clientY, id: e.pointerId }; renderer.domElement.setPointerCapture(e.pointerId); } });
renderer.domElement.addEventListener("pointermove", (e) => { if (!drag || e.pointerId !== drag.id) return; const dx = e.clientX - drag.x, dy = e.clientY - drag.y; if (e.pointerType === "touch" && drag.y > innerHeight * 0.6) { stick = { x: THREE.MathUtils.clamp(dx / 60, -1, 1), y: THREE.MathUtils.clamp(dy / 60, -1, 1) }; return; } yaw += dx * 0.0032; pitch = THREE.MathUtils.clamp(pitch + dy * 0.0032, -1.2, 1.35); drag.x = e.clientX; drag.y = e.clientY; });
renderer.domElement.addEventListener("pointerup", () => { drag = null; stick = { x: 0, y: 0 }; });
function walk(dt: number) {
  const on = (...k: string[]) => k.some((q) => keys.has(q)) ? 1 : 0;
  const f = on("w", "arrowup") - on("s", "arrowdown") - stick.y, r = on("d", "arrowright") - on("a", "arrowleft") + stick.x, sp = (keys.has("shift") ? 11 : 3.6) * dt;
  camera.rotation.set(pitch, yaw, 0, "YXZ");
  const dx = (-Math.sin(yaw) * f + Math.cos(yaw) * r) * sp, dz = (-Math.cos(yaw) * f - Math.sin(yaw) * r) * sp, p = camera.position;
  if (!blocked(p.x + dx * 3, p.z)) p.x += dx; if (!blocked(p.x, p.z + dz * 3)) p.z += dz;
  p.y += (EYE + 0.06 - p.y) * Math.min(1, dt * 6);
}

// ---------- frame ----------
const composer = new EffectComposer(renderer, new THREE.WebGLRenderTarget(1, 1, { type: THREE.HalfFloatType, samples: small ? 2 : 4, stencilBuffer: true }));
const view = new RenderPass(scene, camera); composer.addPass(view); const ao = new GTAOPass(scene, camera, 1, 1);
ao.updateGtaoMaterial({ radius: 0.9, distanceExponent: 1.4, thickness: 1.2, scale: 1.15, samples: 12 }); ao.updatePdMaterial({ lumaPhi: 10, depthPhi: 2, normalPhi: 3, radius: 5, rings: 2, samples: 12 }); ao.blendIntensity = 0.85;
{ const f = ao.setSize.bind(ao); ao.setSize = (w: number, h: number) => f(Math.round(w * 0.6), Math.round(h * 0.6)); }
if (!small) composer.addPass(ao); composer.addPass(new OutputPass());
// AgX is flat by design; give the picture the contrast and colour of the stills
composer.addPass(nite.grading(new ShaderPass({ uniforms: { tDiffuse: { value: null } }, vertexShader: "varying vec2 u;void main(){u=uv;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}", fragmentShader: "uniform sampler2D tDiffuse;varying vec2 u;void main(){vec3 c=texture2D(tDiffuse,u).rgb;c=mix(c,c*c*(3.-2.*c),.62);c=pow(c,vec3(1.08))*vec3(1.02,1.0,.975);float l=dot(c,vec3(.2126,.7152,.0722));c=mix(vec3(l),c,1.28);vec2 q=u-.5;c*=1.-dot(q,q)*.22;gl_FragColor=vec4(clamp(c,0.,1.),1.);}" })));
// leaf cards are cut out by alpha, which the occlusion pass cannot see: leave them out of it
const ov = ao as never as { _overrideVisibility(): void; _restoreVisibility(): void }, ov0 = ov._overrideVisibility.bind(ao), rv0 = ov._restoreVisibility.bind(ao), hid: THREE.Object3D[] = [];
const swapped: [THREE.Mesh, THREE.Material][] = [];
ov._overrideVisibility = () => { ov0(); scene.traverse((o) => { if (!o.visible || !o.userData.leaf) return; if (o.userData.normal) { const m = o as THREE.Mesh; swapped.push([m, m.material as THREE.Material]); m.material = o.userData.normal; } else { o.visible = false; hid.push(o); } }); };
ov._restoreVisibility = () => { rv0(); for (const o of hid) o.visible = true; hid.length = 0; for (const [m, a] of swapped) m.material = a; swapped.length = 0; };

function size() { const w = innerWidth, h = innerHeight; renderer.setSize(w, h); composer.setPixelRatio(renderer.getPixelRatio()); composer.setSize(w, h); camera.aspect = w / h; camera.updateProjectionMatrix(); csm.updateFrustums(); }
addEventListener("resize", size);
let slow = 0, lower = 0; function adapt(f: number) { slow = f > 8 && f < 40 ? slow + 1 : 0; /* below 8 the browser is throttling a hidden page */ const p = renderer.getPixelRatio(); if (slow >= 3 && p > 1) { slow = 0; lower = Math.max(1, p - 0.25); } }
const sp = new THREE.Vector3(1e9, 0, 0), sq = new THREE.Quaternion(); let sage = 0; renderer.shadowMap.autoUpdate = false;
function shadows(force = false) { sage++; const mv = sp.distanceTo(camera.position), tn = sq.angleTo(camera.quaternion); if (!force && sage < 240 && mv < 0.35 && tn < 0.03) return; if (!force && sage < 3) return; sage = 0; sp.copy(camera.position); sq.copy(camera.quaternion); csm.update(); renderer.shadowMap.needsUpdate = true; }
const cold = () => ({ su: 0, sp: 0.4, au: 0.4, wi: 1 })[S.now];
let mv: Awaited<ReturnType<typeof movers>> | undefined;
const clock = new THREE.Clock(); let frames = 0, acc = 0, t0 = performance.now();
let last = 0, even = 1 / 60;
function tick(now?: number) {
  // the display's own clock, evened out: a figure that moves by uneven steps seems to shake
  const own = clock.getDelta(), raw = now && last ? (now - last) / 1000 : own; last = now ?? 0; even += (Math.min(0.1, raw) - even) * (Math.abs(raw - even) > 0.025 ? 0.5 : 0.12); const dt = Math.min(0.066, even); time.value += dt;
  if (lower) { renderer.setPixelRatio(lower); lower = 0; size(); sp.set(1e9, 0, 0); } // a new size empties the canvas: only right before a frame is drawn, or an empty one flashes up
  if (inn?.on) { inn.update(dt); if (inn?.on) { nite.update(dt, camera); composer.render(dt); count(); return; } }
  if (frames % 10 === 0) doorAsk();
  if (fly) { fly.t = Math.min(1, fly.t + Math.min(0.2, raw) / fly.d); const e = fly.t < 0.5 ? 4 * fly.t ** 3 : 1 - (-2 * fly.t + 2) ** 3 / 2; camera.position.lerpVectors(fly.p0, fly.p1, e); camera.position.y += Math.sin(Math.PI * e) * Math.min(22, fly.p0.distanceTo(fly.p1) * 0.12); orbit.target.lerpVectors(fly.q0, fly.q1, e); camera.fov = fly.f0 + (fly.f1 - fly.f0) * e; camera.updateProjectionMatrix(); camera.lookAt(orbit.target); if (fly.t === 1) { fly = null; csm.updateFrustums(); sp.set(1e9, 0, 0); } }
  else if (skate?.on) skate.update(dt); else if (walking) walk(dt); else { orbit.update(); if (camera.position.y < 0.6) camera.position.y = 0.6; }
  gUni.uC.value.set(camera.position.x, camera.position.z); camera.updateMatrixWorld(); sky.position.copy(camera.position); skyU.uGnd.value = 1 - THREE.MathUtils.smoothstep(camera.position.y, 40, 160); moveMask(camera.position.x, camera.position.z); if (frames % 6 === 0) { pickLod(); stream(); } S.update(camera); shadows(); mv?.update(dt, camera, skate?.on ? skate.at : undefined, skate?.on ? skate.body : undefined); nite.update(dt, camera); if (mv) nite.addMoving(mv.lights()); tour?.update(dt); composer.render(dt); count();
}
function count() {
  frames++; acc = (performance.now() - t0) / 1000; if (acc > 1) { t0 = performance.now(); (window as never as { fps: number }).fps = frames / acc; if (!document.hidden && !fly) adapt(frames / acc); frames = acc = 0; }
}
size(); setSun(hour); S.control(); clk.mark();
const people = async () => { let w: Walls | undefined; void solid.then((q) => (w = q)); const p = { x: 0, z: 0, d: 0 }; mv = await movers({ scene, csm, sunDir, base: "/public/c/", small, seats: Object.entries(place.props).flatMap(([k, L]) => (k.startsWith("sit_bench_") ? L : [])), open: (x, y, z) => !w || !(w.touch(x, -y, 0.25, x, -y, z + 0.3, z + 1.5, p) || w.inside(x, -y, z + 0.3, z + 1.5, 2)) }); mv.setSun(nite.light.dir, nite.light.strength); mv.setNight(nite.k.value); mv.setCold(cold()); };
const late = "SITE" in window; // the public site shows the campus first; its people and cars come after (20 MB)
load().then(async () => { if (!late) await people(); go("日晷", true); pickLod(); for (let i = 0; i < 200 && (stream() || live); i++) await new Promise((r) => setTimeout(r, 100)); }).then(settled).then(() => { renderer.setAnimationLoop(tick); { const l = $("load"); let n = 0; const go1 = () => { if (++n < 4) return void requestAnimationFrame(go1); /* the first frames are slow */ l.addEventListener("transitionend", () => l.remove(), { once: true }); setTimeout(() => l.remove(), 4000); l.style.opacity = "0"; }; go1(); } hint("拖动旋转，滚轮拉近；点「步行」可以在校园里走"); Object.assign(window, { S, tick, THREE, scene, camera, orbit, go, setWalk, setSun, renderer, csm, mv, onWay, offWay, enter, rooms: () => rooms, inn: () => inn }); if (late) void people().then(() => Object.assign(window, { mv }), (e) => console.error(e)); })
  .catch((e) => { console.error(e); $("msg").textContent = "载入失败：" + e.message; });
