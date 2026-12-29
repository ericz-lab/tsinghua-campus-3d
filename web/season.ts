/** Four seasons: leaves, sun, sky, lawns, fallen leaves and petals, snow, winter clothes.
 *
 * WIRING in main.ts
 *  1  import { seasons } from "./season";
 *  2  after `const manager`, `time` and the sky, before any material:
 *       const S = seasons({ scene, csm, renderer, manager, sky: skyMat, small, time, changed: () => { setSun(hour); sp.set(1e9, 0, 0); } });
 *     seasons() wraps csm.setupMaterial, so every material that goes through it carries the same season code; what it does is chosen by the material's name.
 *     Other modules may wrap it before or after: this code only appends to three's #include lines and leaves them in place.
 *  3  names (they pick the behaviour): material(): `m.name = key` before hook()/csm.setupMaterial(); vcol and farM(): name "vcol"; grass(): name "blade". A material without a name is left alone.
 *  4  foliage(): S.leaf(n, k) in place of `n.map = tex(...)`; it also swaps the map later.
 *  5  setSun(h): everything comes from S.sun(h): real direction and elevation over 24 h (also below the horizon) and plain day values; night.ts blends them afterwards.
 *  6  load(): await S.ready next to the other fetches; S.place(pl) when place.json is in; S.figure(k, geometry) for people.
 *  7  tick(): S.update(camera).   end of start-up: S.control().
 * All colour changes are on diffuse and roughness, nothing glows: the ground works in the dark too. Uniforms are called uS*.
 */
import * as THREE from "three";
import type { CSM } from "three/addons/csm/CSM.js";

export type Season = "sp" | "su" | "au" | "wi";
type Shader = THREE.WebGLProgramParametersWithUniforms;
type Tree = { k: string; x: number; y: number; s: number };
type Poly = { o: [number, number][]; h: [number, number][][] };
type Opt = { scene: THREE.Scene; csm: CSM; renderer: THREE.WebGLRenderer; manager: THREE.LoadingManager; sky: THREE.ShaderMaterial; small: boolean; time: { value: number }; changed: () => void };

// ---------- the light of each season, latitude 40 N: mid April, mid July, early November, mid January ----------
type Light = { decl: number; noon: number; sun: number; dusk: number; power: number; env: number; expo: number; fog: number; dens: number; leaf: number; sky: [number, number, number]; cloud: number; haze: number; ground: [number, number, number]; env0: number; hemi: [number, number] };
const LIGHT: Record<Season, Light> = {
  sp: { decl: 9.7, noon: 12.24, sun: 0xfff0dc, dusk: 0xffa468, power: 0.95, env: 1.05, expo: 1.02, fog: 0xd0d8da, dens: 0.00023, leaf: 1.05, sky: [1.06, 1.02, 0.96], cloud: 0.55, haze: 0.34, ground: [0.2, 0.21, 0.13], env0: 0x4f4d3e, hemi: [0xe4e8ea, 0x8a806c] },
  su: { decl: 21.5, noon: 12.34, sun: 0xfff1dd, dusk: 0xff9a55, power: 1, env: 1, expo: 1, fog: 0xc6d6e2, dens: 0.0002, leaf: 1, sky: [1, 1, 1], cloud: 0.8, haze: 0.16, ground: [0.2, 0.21, 0.13], env0: 0x4c4a3c, hemi: [0xdfe8f2, 0x8a806c] },
  au: { decl: -15.7, noon: 11.97, sun: 0xffe2b8, dusk: 0xff9c58, power: 1.04, env: 1.12, expo: 1.08, fog: 0xc9d6e2, dens: 0.00012, leaf: 0.85, sky: [0.9, 0.97, 1.05], cloud: 0.3, haze: 0.04, ground: [0.21, 0.19, 0.12], env0: 0x57503a, hemi: [0xdde6f2, 0x94805c] },
  wi: { decl: -21.2, noon: 12.4, sun: 0xfff0dc, dusk: 0xffb07a, power: 0.95, env: 1.05, expo: 1.06, fog: 0xccd8e6, dens: 0.00014, leaf: 0.32, sky: [0.95, 0.99, 1.04], cloud: 0.22, haze: 0.1, ground: [0.62, 0.66, 0.74], env0: 0xaab0ba, hemi: [0xd6e4f6, 0xb8c0cc] },
};
const RAD = Math.PI / 180, COS40 = Math.cos(40 * RAD), SIN40 = Math.sin(40 * RAD);
/** where the sun really is on that day at clock time h (0-24), also below the horizon; el in degrees */
export function sunAt(s: Season, h: number) {
  const L = LIGHT[s], H = ((h - L.noon) * Math.PI) / 12, d = L.decl * RAD, y = SIN40 * Math.sin(d) + COS40 * Math.cos(d) * Math.cos(H);
  const dir = new THREE.Vector3(-Math.cos(d) * Math.sin(H), y, -(COS40 * Math.sin(d) - SIN40 * Math.cos(d) * Math.cos(H))).normalize(); // x east, y up, -z north
  return { dir, el: Math.asin(dir.y) / RAD };
}

// ---------- what falls: colour (sRGB) and how much, per species ----------
const FALL: Record<string, [string, number]> = {
  ginkgo: ["#e8b81e", 1], ginkgo_wash: ["#e8b81e", 1], plane: ["#a8702f", 0.75], poplar: ["#b8962e", 0.75], poplar_ca: ["#b8932f", 0.75], ash: ["#c79a28", 0.7], sophora: ["#a89a3c", 0.55], sophora_old: ["#a89a3c", 0.55], sophora_pendula: ["#a89a3c", 0.4],
  goldenrain: ["#bd7d24", 0.65], robinia: ["#a99c40", 0.5], elm: ["#ae8a30", 0.6], paulownia: ["#8a8040", 0.6], maple: ["#b8381c", 0.9], willow: ["#a39a3c", 0.35], willow_hk: ["#a39a3c", 0.35], crabapple: ["#99602a", 0.5], peach: ["#a0602a", 0.5], magnolia: ["#93692c", 0.6], redbud: ["#b58a2c", 0.5],
  horsechestnut: ["#96501f", 0.8], oak: ["#8f5a2a", 0.7], eucommia: ["#8f8638", 0.5], metasequoia: ["#96502c", 0.8], lilac: ["#857638", 0.3], forsythia: ["#857638", 0.25], rose: ["#7a5a2c", 0.2],
};
const PETAL: Record<string, [string, number]> = { crabapple: ["#fbe3ea", 0.75], peach: ["#f2a9c2", 0.7], magnolia: ["#f3e2e6", 0.5], redbud: ["#cf5aa0", 0.45], paulownia: ["#bfa3d6", 0.4], lilac: ["#c3a2da", 0.25], forsythia: ["#f2cc2a", 0.4] };
const EVERGREEN = /^(arborvitae|bamboo|cedar|hedge_box|hedge_juniper|juniper|lacebark|redpine|shrub_ball)/;

/** kind of surface by material name; the numbers are used in the shader below */
const KIND: [RegExp, number][] = [
  [/^blade$/, 8], [/^vcol$/, 9], [/^fallen$/, 10], [/ivy/, 15], [/^vc_herb$/, 16], [/water|gr_pool/, 5], [/^(grass|g_lawn)/, 1], [/^(soil|g_soil|g_litter|g_pebble|g_sand|g_slate_path)/, 2], [/^(asphalt|g_asphalt|g_paint|g_permeable)/, 3],
  [/^(g_brick|g_slab|g_concrete|g_granite|g_greybrick|g_tactile|paving|sidewalk|zl_pave)/, 4], [/^(g_court|g_track|g_turf)/, 12], [/^(bark|tpbark|twig|plant_bark)/, 14], [/^(iron|glass|globe|lamp)/, 13],
];
const kindOf = (n: string) => (n ? (KIND.find(([r]) => r.test(n))?.[1] ?? 0) : -1);

const LIB = `float seH(vec2 p){p=fract(p*vec2(123.34,456.21));p+=dot(p,p+45.32);return fract(p.x*p.y);}
float seN(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(seH(i),seH(i+vec2(1,0)),f.x),mix(seH(i+vec2(0,1)),seH(i+vec2(1,1)),f.x),f.y);}
uniform vec4 uSe,uSlr;uniform vec3 uStr,uSer;uniform sampler2D uSlit,uStop,uSedge;`;
// uSk: kind, holds snow, board, blossoms in spring (or loose ivy leaves). uSe: snow, autumn, spring, litter. uSlr: litter map origin, 1/size, leaf size. uStr / uSer: centre and size of the height map / the edge map
const FRAG = `
{float K=uSk.x;if(K>-.5&&K!=10.&&uSe.x+uSe.y+uSe.z>0.){ // summer costs nothing
vec3 gN=normalize(nonPerturbedNormal);float up=inverseTransformDirection(gN,viewMatrix).y;vec3 P=vSp;float px=length(fwidth(P.xz));float n1=seN(P.xz*1.3),n2=seN(P.xz*5.7+3.),lum=dot(diffuseColor.rgb,vec3(.25,.65,.10));
bool flat_=up>.75;if(K==0.&&P.y<.13&&flat_)K=4.;
bool lawn=K==1.||K==8.;if(K==9.&&flat_&&P.y<.6){float g=diffuseColor.g/(max(diffuseColor.r,diffuseColor.b)+.002);if(g>1.06&&g<4.)lawn=true;else if(P.y<.3){float mx=max(diffuseColor.r,max(diffuseColor.g,diffuseColor.b)),mn=min(diffuseColor.r,min(diffuseColor.g,diffuseColor.b));K=mx-mn>.35*mx+.02&&diffuseColor.b>diffuseColor.r?12.:lum<.17?3.:4.;}}
if(lawn){float b=seN(P.xz*.21)*.6+n1*.4;vec3 t=mix(uSla.rgb,uSlb.rgb,smoothstep(.35,.75,b));diffuseColor.rgb=mix(diffuseColor.rgb,lum*t,uSla.w);}
if(K==6.||K==7.||K==11.){
  float t=vStr;
  if(uSe.y>0.&&K==6.){diffuseColor.rgb=mix(diffuseColor.rgb,diffuseColor.rgb*vec3(.62,.93,.72),smoothstep(.70,1.,t)*.9);diffuseColor.rgb*=mix(vec3(1.),vec3(1.02,.82,.72),smoothstep(.30,0.,t)*.8);diffuseColor.rgb=mix(diffuseColor.rgb,vec3(lum),.10)*.90;}
  if(uSe.z>0.&&K==6.)diffuseColor.rgb=uSk.w>.5?diffuseColor.rgb*mix(vec3(.94,.92,.95),vec3(1.05,1.,1.02),t):mix(diffuseColor.rgb,vec3(lum),.12)*mix(vec3(.80,.90,.80),vec3(1.02,.98,.95),t);
  if(uSe.x>0.&&K==6.)diffuseColor.rgb=mix(diffuseColor.rgb,lum*vec3(1.02,.99,.98),.6)*.72;
  if(K==11.&&uSe.x+uSe.y>0.)diffuseColor.rgb*=vec3(.42,.34,.27);
  if(uSe.x>0.&&K==7.){diffuseColor.rgb=mix(diffuseColor.rgb,vec3(lum)*vec3(1.05,1.,.86),.38)*.88;}
}
if(K==16.){if(uSe.y>0.)diffuseColor.rgb=mix(diffuseColor.rgb,lum*vec3(1.9,1.45,.62),.65);if(uSe.x>0.)diffuseColor.rgb=lum*vec3(1.75,1.38,.88);}
if(K==15.){if(uSe.y>0.)diffuseColor.rgb=lum*mix(vec3(3.1,.55,.30),vec3(2.6,1.5,.4),n2);if(uSe.x>0.)diffuseColor.rgb=lum*vec3(1.5,1.25,1.05);}
// covered from above?
float cov=0.;{vec2 q=(P.xz-uStr.xy)/max(uStr.z,1.)+.5+(vec2(n2,n1)-.5)*.0008;if(uStr.z>0.&&all(greaterThan(q,vec2(.01)))&&all(lessThan(q,vec2(.99))))cov=smoothstep(.35,.9,texture2D(uStop,vec2(q.x,1.-q.y)).r-P.y);}
vec2 eq=(P.xz-uSer.xy)/uSer.z+.5;vec3 E=all(greaterThan(eq,vec2(0.)))&&all(lessThan(eq,vec2(1.)))?texture2D(uSedge,eq).rgb:vec3(.35,0.,0.);
// fallen leaves, petals
if(uSe.w>0.&&flat_&&P.y<1.3&&K!=5.&&K!=13.&&K!=8.){
  vec4 L=texture2D(uSlit,(P.xz-uSlr.xy)*uSlr.z);float d=L.a*(K==3.?.10+.75*E.r:K==4.?.42+.5*E.r:K==12.?.35:1.)*uSe.w*(1.-cov)*smoothstep(.10,.55,L.a*.9+n1*.45+(n2-.5)*.25);
  if(d>.004){float m=0.,sh=1.,far=smoothstep(.18,.75,px/uSlr.w);vec2 pp=P.xz;
    for(int i=0;i<4;i++){float fi=float(i);vec2 q=mat2(.8,.6,-.6,.8)*pp/(uSlr.w*(1.-.09*fi))+fi*7.7;pp=pp.yx;vec2 c=floor(q),f=fract(q)-.5;float h=seH(c+fi*3.1),h2=seH(c+17.3);f-=(vec2(h2,seH(c+5.1))-.5)*.34;float a=h2*6.283;f=mat2(cos(a),sin(a),-sin(a),cos(a))*f;if(h<d&&length(f*vec2(1.,1.5+h2*.5)-vec2(0.,f.x*f.x*1.2))<.33){m=1.;sh=.62+.62*seH(c+9.);}}
    float av=1.-pow(1.-.21*d,4.);m=mix(m,av,far);sh=mix(sh,.93,far);diffuseColor.rgb=mix(diffuseColor.rgb,L.rgb*sh,m);roughnessFactor=mix(roughnessFactor,.8,m);}
}
if(uSe.x>0.){
  float s=0.;vec3 sc=vec3(.80,.835,.895)*(.93+.09*n1);
  if(K==5.){float ck=smoothstep(.02,.0,abs(seN(P.xz*.35)-.5))*.5+smoothstep(.012,.0,abs(seN(P.xz*.9+7.)-.5))*.35;diffuseColor.rgb=mix(vec3(.36,.42,.46),vec3(.52,.57,.60),n1)*(1.+ck*.35);roughnessFactor=.34;metalnessFactor=0.;s=smoothstep(.42,.72,seN(P.xz*.16+2.)*.55+n1*.3+n2*.15);}
  else if(K==7.||K==6.||K==11.){
    #ifdef USE_MAP
    float q=seN(vMapUv*(uSk.z>.5?60.:9.)+vStr*40.);vec4 ab=uSk.z>.5?texture2D(map,vMapUv-vec2(0.,.016)):vec4(0.);s=K==7.?(uSk.z>.5?clamp(1.-ab.a+max(0.,lum-dot(ab.rgb,vec3(.25,.65,.10)))*14.,0.,1.)*(.25+.75*q)*.8:smoothstep(.60,.90,q*.55+up*.52)*.75):K==11.?.35*step(.55,q):smoothstep(.45,.95,up*.5+q*.55)*.22;
    #endif
  }
  else if(K==14.)s=smoothstep(.50,.80,up+(n2-.5)*.3)*.9;
  else{float st=smoothstep(.40,.72,up+(n2-.5)*.22+(n1-.5)*.12);s=st;
    if((K==3.||K==4.)&&P.y<.6){float w=K==3.?.0:.20;float g=E.r*1.05+w+(n1-.5)*.55+(n2-.5)*.28;s=st*smoothstep(.52,.80,g);s=max(s,st*.42*smoothstep(.70,.86,seN(P.xz*vec2(.55,.37))+(n2-.5)*.35)*(K==3.?.6:1.));
      float wet=1.-s;diffuseColor.rgb*=mix(1.,K==3.?.56:.70,wet);roughnessFactor=mix(roughnessFactor,K==3.?.33+.3*n1:.5,wet*.85);}
    else if(lawn||K==2.)s=st*smoothstep(.04,.22,n1*.6+n2*.4);
  }
  s*=uSk.y*uSe.x*(1.-cov);if(K==8.)s=0.;
  diffuseColor.rgb=mix(diffuseColor.rgb,sc,s);roughnessFactor=mix(roughnessFactor,.72,s);metalnessFactor*=1.-s;if(K!=6.&&K!=7.)normal=normalize(mix(normal,gN,s*.8));
}
}}`;
const ALPHA = `
float seA=-1.;if(uSk.x==15.&&uSk.w>.5&&uSe.x+uSe.y>0.&&seN(vec2(vSp.x+vSp.z,vSp.y)*7.)<(uSe.x>0.?.80:.34))discard; // Boston ivy drops its leaves
#ifdef USE_MAP
if(uSk.x==6.){
if(uSe.y>0.){float f=smoothstep(.45,0.,vStr)*.55+.06;if(seN(vMapUv*(uSk.z>.5?46.:21.)+vStr*31.)<f*.8)diffuseColor.a=0.;}
if(uSe.z>0.&&uSk.w<.5&&seN(vMapUv*(uSk.z>.5?52.:24.)+vStr*31.)<.40-.16*vStr)diffuseColor.a=0.;
if(uSe.x>0.){vec2 sx=vMapUv*vec2(textureSize(map,0));float l=max(0.,.5*log2(max(dot(dFdx(sx),dFdx(sx)),dot(dFdy(sx),dFdy(sx)))));seA=clamp(diffuseColor.a*(uSk.z>.5?1.45:1.05+.29*min(l,4.))+(seH(gl_FragCoord.xy*.37+vStr*9.)-.5)*.16*step(.6,l),0.,1.);if(seA<.07)discard;diffuseColor.a=1.;}
}
#endif
#include <alphatest_fragment>
if(seA>=0.)diffuseColor.a=seA;`;

export function seasons(o: Opt) {
  const { scene, csm, renderer, small } = o;
  let cur: Season = "su";
  // ---------- one hook for every material ----------
  const blank = new THREE.DataTexture(new Uint8Array(4), 1, 1); blank.needsUpdate = true;
  const U = { uSe: { value: new THREE.Vector4() }, uSlr: { value: new THREE.Vector4(0, 0, 1, 0.08) }, uStr: { value: new THREE.Vector3() }, uSer: { value: new THREE.Vector3(1e6, 0, 420) }, uSlit: { value: blank as THREE.Texture }, uStop: { value: blank as THREE.Texture }, uSedge: { value: blank as THREE.Texture }, uSla: { value: new THREE.Vector4() }, uSlb: { value: new THREE.Vector3() }, uSbl: { value: new THREE.Vector2(1, 1) } };
  const known = new WeakSet<THREE.Material>(), setup0 = csm.setupMaterial.bind(csm);
  csm.setupMaterial = (m: THREE.Material) => {
    setup0(m); known.add(m); const base = m.onBeforeCompile;
    m.onBeforeCompile = function (s: Shader, r: THREE.WebGLRenderer) {
      base.call(m, s, r); const lf = m.userData.leafKind as number | undefined, k = lf ?? kindOf(m.name);
      Object.assign(s.uniforms, U, { uSk: { value: new THREE.Vector4(k, k === 13 || k < 0 ? 0 : 1, m.userData.board ? 1 : 0, m.userData.bloom || m.name === "leaf_ivy" || m.name === "vc_ivy" ? 1 : 0) } });
      s.vertexShader = s.vertexShader.replace("#include <common>", "#include <common>\nvarying vec3 vSp;varying float vStr;uniform vec4 uSk;uniform vec2 uSbl;attribute float seF;")
        .replace("#include <project_vertex>", `{vec4 q=vec4(transformed,1.);vStr=0.;
#ifdef USE_INSTANCING
q=instanceMatrix*q;vec2 h=fract(instanceMatrix[3].xz*vec2(.1031,.1130)+.37);h+=dot(h,h.yx+3.33);vStr=fract((h.x+h.y)*h.x*7.7);
if(uSk.x==8.){transformed.y=.06+(transformed.y-.06)*uSbl.x;if(uSbl.y>=0.&&vStr>uSbl.y)transformed.y=-5.;}
if(uSk.x==11.&&uSbl.y<0.)transformed=vec3(0.);
#endif
vSp=(modelMatrix*q).xyz;if(seF>.5)vSp.y=-99.;}
#include <project_vertex>`);
      s.fragmentShader = s.fragmentShader.replace("#include <common>", `#include <common>\nvarying vec3 vSp;varying float vStr;uniform vec4 uSk,uSla;uniform vec3 uSlb;\n${LIB}`)
        .replace("#include <alphatest_fragment>", ALPHA).replace("#include <normal_fragment_maps>", `#include <normal_fragment_maps>\nif(vSp.y>-50.)${FRAG}`);
    };
  };
  // ---------- leaves ----------
  let names = new Set<string>();
  const ready = fetch("/public/c/season.json").then((r) => r.json()).then((l: string[]) => { names = new Set(l); }).catch(() => {});
  const fileOf = (k: string, s: Season) => (s === "su" || !names.has(k) ? `${k}.png` : `${k}_${s}.png`);
  const loader = (m?: THREE.LoadingManager) => { const l = new THREE.ImageBitmapLoader(m); l.setOptions({ premultiplyAlpha: "none", colorSpaceConversion: "none" }); return l; }, loud = loader(o.manager), quiet = loader(new THREE.LoadingManager());
  type Held = { t: THREE.Texture; done: Promise<void> }; const pics = new Map<string, Held>(), leaves = new Map<string, THREE.MeshStandardMaterial[]>();
  const aniso = Math.min(8, renderer.capabilities.getMaxAnisotropy());
  const clear = document.createElement("canvas"); clear.width = clear.height = 1; /* no leaves until the picture is there, not black ones */
  function pic(f: string, first: boolean): Held {
    let h = pics.get(f); if (h) return h;
    const t = new THREE.Texture(clear); t.needsUpdate = true; t.colorSpace = THREE.SRGBColorSpace; t.flipY = false; t.anisotropy = aniso; t.wrapS = t.wrapT = THREE.ClampToEdgeWrapping;
    h = { t, done: new Promise<void>((ok) => (first ? loud : quiet).load(`/public/tex/${f}`, (b) => { t.dispose(); t.image = b; t.needsUpdate = true; ok(); }, undefined, () => { console.warn("season picture", f); ok(); })) };
    pics.set(f, h); return h;
  }
  /** the map of a foliage material, now and after every change of season */
  function leaf(m: THREE.MeshStandardMaterial, k: string) {
    const sp = k.replace(/^(leaf|board)_/, ""); m.name = k; m.alphaToCoverage = true; m.userData.board = k.startsWith("board_"); m.userData.bloom = /^(crabapple|peach|magnolia|redbud|forsythia|lilac|paulownia|wisteria)/.test(sp); m.userData.leafKind = /^(lotus|reed)/.test(sp) ? 11 : EVERGREEN.test(sp) ? 7 : 6;
    m.map = pic(fileOf(k, cur), true).t; (leaves.get(k) ?? leaves.set(k, []).get(k)!).push(m);
  }
  // ---------- sky ----------
  const T = { uStint: { value: new THREE.Vector4(1, 1, 1, 0.78) }, uShaze: { value: 0 }, uSgc: { value: new THREE.Color() } }; Object.assign(o.sky.uniforms, T);
  o.sky.fragmentShader = o.sky.fragmentShader.replace("uniform vec3 uS;", "uniform vec3 uS;uniform vec4 uStint;uniform float uShaze;uniform vec3 uSgc;").replace("cl*.78", "cl*uStint.w").replace("s+=mix(vec3(1.4", "s*=uStint.rgb;s=mix(s,hor*vec3(.93,.92,.90),uShaze*(1.-.6*smoothstep(0.,.7,h)));\ns+=mix(vec3(1.4").replace("vec3(.20,.21,.13)", "uSgc"); o.sky.needsUpdate = true;
  /** sun and day values for clock time h (0-24) in the present season. Below about 4 degrees the values stay at their dusk end and night.ts takes over. */
  function sun(h: number) {
    const L = LIGHT[cur], { dir, el } = sunAt(cur, h), low = THREE.MathUtils.smoothstep(el, 1, 17);
    const grey = snowing && cur === "wi"; T.uStint.value.set(...L.sky, grey ? 0.9 : L.cloud); T.uShaze.value = grey ? 0.8 : L.haze; // snow falls from a covered sky T.uSgc.value.setRGB(...L.ground);
    return { dir, el, low, color: new THREE.Color(L.dusk).lerp(new THREE.Color(L.sun), low), power: (1.6 + 2.5 * low) * L.power * (grey ? 0.3 : 1), exposure: (1.02 + 0.75 * (1 - low)) * L.expo, env: (0.62 + 0.16 * low) * L.env * (grey ? 1.35 : 1), leafAmb: (0.14 + 0.24 * low) * L.leaf, ground: L.env0, hemi: L.hemi, fog: new THREE.Color(0xd9b796).lerp(new THREE.Color(L.fog), low), fogDensity: L.dens * (grey ? 6 : 1) };
  }
  // ---------- litter: one picture of the whole campus with the colour (rgb) and density (alpha) of what lies under the trees ----------
  let trees: Tree[] = [], boards: Record<string, number> = {}, polys: { q: Poly; x0: number; x1: number; y0: number; y1: number; lawn: boolean }[] = [];
  const LS = small ? 1024 : 2048, LW = 3000, LX = -1250, LZ = -1400, litC = document.createElement("canvas"), litT = new THREE.CanvasTexture(litC); litC.width = litC.height = LS; litT.flipY = false; litT.premultiplyAlpha = false; litT.colorSpace = THREE.SRGBColorSpace;
  function litter(tab: Record<string, [string, number]>) {
    const g = litC.getContext("2d")!; g.globalAlpha = 1; g.clearRect(0, 0, LS, LS); const px = LS / LW, spr = new Map<string, HTMLCanvasElement>();
    for (const [k, [col]] of Object.entries(tab)) { const c = document.createElement("canvas"), q = c.getContext("2d")!; c.width = c.height = 32; const r = q.createRadialGradient(16, 16, 0, 16, 16, 16); r.addColorStop(0, col); r.addColorStop(0.5, col + "d8"); r.addColorStop(0.75, col + "60"); r.addColorStop(1, col + "00"); q.fillStyle = r; q.fillRect(0, 0, 32, 32); spr.set(k, c); }
    for (const t of trees) { const e = tab[t.k]; if (!e) continue; const h = (boards[`${t.k}_0`] ?? 10) * t.s, r = Math.max(1.6, h * 0.5) * px, x = (t.x - LX) * px, z = (-t.y - LZ) * px, v = 0.65 + 0.35 * Math.abs(Math.sin(t.x * 3.1 + t.y * 1.7)); g.globalAlpha = e[1] * v; g.drawImage(spr.get(t.k)!, x - r, z - r, r * 2, r * 2); g.globalAlpha = e[1] * v * 0.16; g.drawImage(spr.get(t.k)!, x - r * 2, z - r * 2, r * 4, r * 4); }
    litT.needsUpdate = true; U.uSlit.value = litT; U.uSlr.value.set(LX, LZ, 1 / LW, U.uSlr.value.w);
  }
  // ---------- edges: where snow is heaped or leaves drift against (red), planted beds (green), under trees (blue); 420 m round the camera ----------
  const EN = small ? 768 : 1024, EW = 420, edgeC = document.createElement("canvas"), edgeT = new THREE.CanvasTexture(edgeC); edgeC.width = edgeC.height = EN; edgeT.flipY = false; edgeT.generateMipmaps = false; edgeT.minFilter = THREE.LinearFilter;
  function edges(x: number, z: number) {
    const g = edgeC.getContext("2d")!, k = EN / EW, H = EW / 2, y = -z; g.globalCompositeOperation = "source-over"; g.globalAlpha = 1; g.fillStyle = "#000"; g.fillRect(0, 0, EN, EN); g.lineJoin = "round";
    const near = polys.filter((p) => p.x1 > x - H && p.x0 < x + H && p.y1 > y - H && p.y0 < y + H), path = (all: boolean) => { g.beginPath(); for (const { q, lawn } of near) if (all || !lawn) for (const r of [q.o, ...q.h]) { r.forEach(([a, b], i) => { const u = (a - x + H) * k, v = (-b - z + H) * k; i ? g.lineTo(u, v) : g.moveTo(u, v); }); g.closePath(); } };
    path(true); for (const [w, c] of [[2.6, "#500000"], [1.5, "#880000"], [0.7, "#c00000"]] as const) { g.lineWidth = w * k; g.strokeStyle = c; g.stroke(); }
    g.fillStyle = "#ff0000"; g.fill("evenodd"); g.globalCompositeOperation = "lighter"; path(false); g.fillStyle = "#00ff00"; g.fill("evenodd");
    g.fillStyle = "#000090"; for (const t of trees) if (Math.abs(t.x - x) < H && Math.abs(t.y - y) < H) { const h = (boards[`${t.k}_0`] ?? 0) * t.s; if (h < 4) continue; g.beginPath(); g.arc((t.x - x + H) * k, (-t.y - z + H) * k, h * 0.36 * k, 0, 7); g.fill(); }
    edgeT.needsUpdate = true; U.uSedge.value = edgeT; U.uSer.value.set(x, z, EW);
  }
  // ---------- height of whatever is on top, 110 m round the camera: no snow and no leaves under a roof, and leaves lie on kerbs and steps ----------
  const TN = small ? 1024 : 2048, TW = 110, topRT = new THREE.WebGLRenderTarget(TN, TN, { type: THREE.HalfFloatType, format: THREE.RedFormat, generateMipmaps: false }), topCam = new THREE.OrthographicCamera(-TW / 2, TW / 2, TW / 2, -TW / 2, 1, 400);
  topCam.up.set(0, 0, -1); const topM = new THREE.ShaderMaterial({ side: THREE.DoubleSide, vertexShader: "varying float y;attribute float seF;void main(){vec4 p=vec4(position,1.);\n#ifdef USE_INSTANCING\np=instanceMatrix*p;\n#endif\np=modelMatrix*p;y=p.y;gl_Position=projectionMatrix*viewMatrix*p;if(seF>.5)gl_Position=vec4(9.,9.,9.,1.);}", fragmentShader: "varying float y;void main(){gl_FragColor=vec4(y,0.,0.,1.);}" });
  let topSig = -1, topWait = 0; const topAt = new THREE.Vector2(1e6, 0);
  const solid = (q: THREE.Object3D) => { const m = q as THREE.Mesh, t = m.material as THREE.Material; return m.isMesh && !!t && known.has(t) && !m.userData.leaf && !/^(blade|fallen)?$|^(bark|tpbark|twig)/.test(t.name) && !(m as never as THREE.SkinnedMesh).isSkinnedMesh; };
  function heights(cam: THREE.Camera) {
    if (cur === "su" || cam.position.y > 90) { U.uStr.value.z = 0; topSig = -1; return; }
    let sig = 0; for (const c of scene.children) if (c.visible) sig += c.id; const far = Math.hypot(cam.position.x - topAt.x, cam.position.z - topAt.y) > 22;
    if (topSig !== -1 && !far && (sig === topSig || topWait++ < 5)) return; topSig = sig; topWait = 0;
    const x = Math.round(cam.position.x), z = Math.round(cam.position.z), off: THREE.Object3D[] = [], hide = (q: THREE.Object3D) => { if (q.visible) { q.visible = false; off.push(q); } };
    for (const c of scene.children) { if (!c.visible || (c as THREE.Light).isLight) continue; if ((c as THREE.Group).isGroup) { let any = false; for (const q of c.children) if (solid(q)) any = true; else hide(q); if (!any) hide(c); } else if (!solid(c)) hide(c); }
    topCam.position.set(x, 300, z); topCam.lookAt(x, 0, z); topCam.updateMatrixWorld(); const sh = renderer.shadowMap.needsUpdate, bg = scene.background, rt = renderer.getRenderTarget(), cc = renderer.getClearColor(new THREE.Color()), ca = renderer.getClearAlpha(); renderer.shadowMap.needsUpdate = false;
    scene.overrideMaterial = topM; scene.background = null; renderer.setClearColor(0, 0); renderer.setRenderTarget(topRT); renderer.clear(); renderer.render(scene, topCam); renderer.setRenderTarget(rt); renderer.setClearColor(cc, ca); scene.overrideMaterial = null; scene.background = bg; renderer.shadowMap.needsUpdate = sh; for (const q of off) q.visible = true;
    topAt.set(x, z); U.uStop.value = topRT.texture; U.uStr.value.set(x, z, TW);
  }
  // ---------- loose leaves and petals round the camera ----------
  const LR = small ? 14 : 18, LN = small ? 9000 : 34000, uSc = { value: new THREE.Vector2() };
  const ring = (R: number) => `vec2 o=instanceMatrix[3].xz;const float R=${R.toFixed(1)};vec2 w=mod(o-uSc+R,2.*R)-R+uSc;float d=distance(w,uSc);float r1=seH(w*7.13),r2=seH(w*3.7+5.),r3=seH(w*1.9+2.);`;
  const TOPY = "float gy=.03;{vec2 q=(w-uStr.xy)/max(uStr.z,1.)+.5;if(uStr.z>0.&&all(greaterThan(q,vec2(0.)))&&all(lessThan(q,vec2(1.))))gy=texture2D(uStop,vec2(q.x,1.-q.y)).r;}";
  const extra = (m: THREE.Material, fn: (s: Shader) => void, key: string) => { csm.setupMaterial(m); const a = m.onBeforeCompile; m.onBeforeCompile = (s, r) => { a.call(m, s, r); s.uniforms.uSc = uSc; s.uniforms.uSt = o.time; fn(s); }; m.customProgramCacheKey = () => key; };
  const scatter = (g: THREE.BufferGeometry, m: THREE.Material, n: number, R: number) => { const im = new THREE.InstancedMesh(g, m, n), M = new THREE.Matrix4(); for (let i = 0; i < n; i++) im.setMatrixAt(i, M.makeTranslation(Math.random() * 2 * R, 0, Math.random() * 2 * R)); im.frustumCulled = false; im.receiveShadow = true; im.userData.leaf = true; im.visible = false; scene.add(im); return im; };
  let fallen: THREE.InstancedMesh | undefined, flowers: THREE.InstancedMesh | undefined, snow: THREE.Points | undefined;
  function makeFallen() {
    const g = new THREE.BufferGeometry(); g.setAttribute("position", new THREE.Float32BufferAttribute([-1, 0, -1, 0, 0, -1, 1, 0, -1, -1, 0, 1, 0, 0, 1, 1, 0, 1], 3)); g.setAttribute("normal", new THREE.Float32BufferAttribute(Array(6).fill([0, 1, 0]).flat(), 3)); g.setIndex([0, 3, 1, 1, 3, 4, 1, 4, 2, 2, 4, 5]);
    const m = new THREE.MeshStandardMaterial({ roughness: 0.75, side: THREE.DoubleSide, envMapIntensity: 0.9 }); m.name = "fallen";
    extra(m, (s) => {
      s.vertexShader = s.vertexShader.replace("#include <common>", `#include <common>\nuniform vec2 uSc;varying vec3 vL;varying vec2 vQ;varying float vShp;${LIB}`).replace("#include <begin_vertex>", `${ring(LR)}${TOPY}
vec4 L=texture2D(uSlit,(w-uSlr.xy)*uSlr.z);float on=step(r3,L.a*uSe.w*.95)*step(gy,1.2)*step(-.5,gy);float sz=(uSe.y>0.?mix(.024,.044,r1):mix(.007,.012,r1))*on*(1.-smoothstep(R*.7,R,d));
float a=r2*6.283,cu=(r1-.35)*.9;vec3 q=vec3(position.x,abs(position.x)*cu*.6+(position.z*.5+.5)*(r2-.4)*.5,position.z*.8);q.xz=mat2(cos(a),sin(a),-sin(a),cos(a))*q.xz;vec3 transformed=q*sz+vec3(w.x-o.x,max(gy,.0)+.008+.012*r1,w.y-o.y);if(sz<.002)transformed.y=-9.;
vL=L.rgb*(.7+.6*r2);if(uSe.y>0.&&r1>.8)vL*=vec3(.8,.66,.5);vQ=position.xz;vShp=r2;`);
      s.fragmentShader = s.fragmentShader.replace("#include <common>", "#include <common>\nvarying vec3 vL;varying vec2 vQ;varying float vShp;").replace("#include <map_fragment>", "{float a=atan(vQ.x,vQ.y+.35),r=length(vQ*vec2(1.05,.95));if(r>.72+.2*cos(a*(vShp>.5?5.:3.))*vShp)discard;}diffuseColor.rgb=vL*(1.-.25*smoothstep(.06,.0,abs(vQ.x)));");
    }, "fallen");
    return scatter(g, m, LN, LR);
  }
  // 二月兰, the purple cress that covers the beds under the old trees in April
  function makeFlowers() {
    const c = document.createElement("canvas"), g = c.getContext("2d")!; c.width = c.height = 256; let sd = 7; const r = () => (sd = (sd * 16807) % 2147483647) / 2147483647;
    for (let i = 0; i < 9; i++) { const x = 40 + r() * 176, h = 90 + r() * 120; g.strokeStyle = "#5f7d3a"; g.lineWidth = 3; g.beginPath(); g.moveTo(128 + (x - 128) * 0.5, 256); g.quadraticCurveTo(x, 200, x, 256 - h); g.stroke(); for (let j = 0; j < 4; j++) { g.fillStyle = ["#6d8f3e", "#587a34", "#7c9c48"][j % 3]!; g.beginPath(); g.ellipse(x + (r() - 0.5) * 40, 250 - r() * h * 0.55, 15 + r() * 8, 6 + r() * 3, r() * 3, 0, 7); g.fill(); } for (let j = 0; j < 5; j++) { const fx = x + (r() - 0.5) * 38, fy = 256 - h + (r() - 0.35) * 34, a0 = r() * 2; for (let p = 0; p < 4; p++) { g.fillStyle = ["#ab94d2", "#9c84c8", "#bfabe0"][(p + j) % 3]!; g.beginPath(); g.ellipse(fx + Math.cos(a0 + p * 1.57) * 7, fy + Math.sin(a0 + p * 1.57) * 7, 8.5, 6, a0 + p * 1.57, 0, 7); g.fill(); } g.fillStyle = "#e6d88a"; g.beginPath(); g.arc(fx, fy, 2.4, 0, 7); g.fill(); } }
    const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; const P: number[] = [], V: number[] = [], I: number[] = [];
    for (let i = 0; i < 2; i++) { const a = i * 1.57 + 0.3, x = Math.cos(a) * 0.17, z = Math.sin(a) * 0.17; P.push(-x, 0, -z, x, 0, z, x, 0.33, z, -x, 0.33, -z); V.push(0, 0, 1, 0, 1, 1, 0, 1); I.push(...[0, 1, 2, 0, 2, 3].map((q) => q + i * 4)); }
    const geo = new THREE.BufferGeometry(); geo.setAttribute("position", new THREE.Float32BufferAttribute(P, 3)); geo.setAttribute("uv", new THREE.Float32BufferAttribute(V, 2)); geo.setAttribute("normal", new THREE.Float32BufferAttribute(Array(8).fill([0, 1, 0]).flat(), 3)); geo.setIndex(I);
    const m = new THREE.MeshStandardMaterial({ map: t, alphaTest: 0.4, roughness: 0.8, side: THREE.DoubleSide }), R = small ? 22 : 34; m.name = "fallen";
    extra(m, (s) => {
      s.vertexShader = s.vertexShader.replace("#include <common>", `#include <common>\nuniform vec2 uSc;uniform float uSt;varying float vS;${LIB}`).replace("#include <begin_vertex>", `${ring(R)}${TOPY}
vec3 E=texture2D(uSedge,(w-uSer.xy)/uSer.z+.5).rgb;float on=step(.5,E.g)*step(.2,E.b)*step(gy,1.)*smoothstep(.50,.62,seN(w*.09)*.65+seN(w*.4)*.35+.04)*(1.-smoothstep(R*.75,R,d));float ht=on*mix(.55,1.1,r1);
float a=r2*6.283;vec3 q=position*vec3(1.,ht,1.);q.xz=mat2(cos(a),sin(a),-sin(a),cos(a))*q.xz;q.x+=position.y*.12*sin(uSt*1.3+w.x);vec3 transformed=q+vec3(w.x-o.x,max(gy,0.),w.y-o.y);if(ht<.12)transformed=vec3(0.,-9.,0.);vS=.8+.35*r1;`);
      s.fragmentShader = s.fragmentShader.replace("#include <common>", "#include <common>\nvarying float vS;").replace("#include <color_fragment>", "diffuseColor.rgb*=vS;diffuseColor.a*=1.25;").replace("#include <normal_fragment_begin>", "vec3 normal=normalize(vNormal);vec3 nonPerturbedNormal=normal;");
    }, "flowers");
    return scatter(geo, m, small ? 8000 : 27000, R);
  }
  // ---------- falling snow ----------
  function makeSnow() {
    const n = small ? 3500 : 9000, B = 20, p = new Float32Array(n * 3); for (let i = 0; i < n * 3; i++) p[i] = Math.random() * B;
    const g = new THREE.BufferGeometry(); g.setAttribute("position", new THREE.BufferAttribute(p, 3));
    const m = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, uniforms: { uSt: o.time, uSfl: { value: 1.05 } }, vertexShader: `uniform float uSt;varying float vA;void main(){const float B=${B}.;vec3 p=position;p.y-=uSt*(.9+.5*fract(position.x*7.));p.x+=uSt*.35+.4*sin(uSt*.8+position.z*3.);p.z+=.3*cos(uSt*.7+position.x*3.);p=mod(p-cameraPosition+B*.5,B)-B*.5+cameraPosition;vec4 q=viewMatrix*vec4(p,1.);gl_Position=projectionMatrix*q;gl_PointSize=clamp(${(small ? 26 : 34).toFixed(1)}*(.6+fract(position.z*5.))/-q.z,1.2,9.);vA=smoothstep(10.,6.,length(q.xyz))*smoothstep(.3,1.2,-q.z);}`, fragmentShader: "varying float vA;uniform float uSfl;void main(){float r=length(gl_PointCoord-.5);gl_FragColor=vec4(vec3(uSfl),vA*.85*smoothstep(.5,.2,r));}" });
    const q = new THREE.Points(g, m); q.name = "snowfall"; q.frustumCulled = false; q.userData.leaf = true; q.renderOrder = 5; scene.add(q); return q; // night may lower uSfl
  }
  let snowing = false; const snowfall = (on: boolean) => { snowing = on; if (on && !snow) snow = makeSnow(); if (snow) snow.visible = on && cur === "wi"; };
  // ---------- clothes: bare arms and legs of the standing and sitting figures get cloth in winter ----------
  const figs: { g: THREE.BufferGeometry; warm: THREE.BufferAttribute; cold: THREE.BufferAttribute }[] = [], COAT = [[0.03, 0.035, 0.05], [0.06, 0.05, 0.045], [0.1, 0.1, 0.11], [0.045, 0.06, 0.05], [0.14, 0.1, 0.07], [0.05, 0.03, 0.035]];
  function figure(name: string, g: THREE.BufferGeometry | undefined) {
    if (!g || !/^(person|sit|jog|rider|push_bike)/.test(name) || g.getAttribute("seF")) return; const c = g.getAttribute("color") as THREE.BufferAttribute, p = g.getAttribute("position"), n = p.count, K = new Float32Array(n * 3); g.setAttribute("seF", new THREE.BufferAttribute(new Uint8Array(n).fill(1), 1));
    let top = 0; for (let i = 0; i < n; i++) top = Math.max(top, p.getY(i)); let h = 0; for (const q of name) h = (h * 31 + q.charCodeAt(0)) >>> 0; const a = COAT[h % COAT.length]!, l = COAT[(h >>> 3) % 3]!;
    const head = top - (/^(rider|jog)/.test(name) ? 0.36 : 0.3) * (top < 1.4 ? 0.95 : 1);
    for (let i = 0; i < n; i++) { let r = c.getX(i), q = c.getY(i), b = c.getZ(i); const y = p.getY(i); if (y < head && y > 0.07 && r > 0.2 && r > q * 1.32 && q > b * 1.18 && r < q * 2.3) { const t = y > top * 0.5 ? a : l; [r, q, b] = t as [number, number, number]; } else if (y < head && y > top * 0.47 && !/^(rider|jog)/.test(name)) { const hi = Math.max(r, q, b), lo = Math.min(r, q, b), v = (r + q + b) / 3; if (v > 0.16 && hi - lo < hi * 0.45) [r, q, b] = a.map((e) => e * (0.8 + 0.6 * v)) as [number, number, number]; } K.set([r, q, b], i * 3); }
    const cold = new THREE.BufferAttribute(K, 3); figs.push({ g, warm: c, cold }); if (cur === "wi") g.setAttribute("color", cold);
  }
  // ---------- change of season ----------
  const LAWN: Record<Season, [number, number, number, number, number, number, number]> = { sp: [0.95, 1.22, 0.3, 1.12, 1.2, 0.36, 0.75], su: [1, 1, 1, 1, 1, 1, 0], au: [1.02, 1.12, 0.34, 1.34, 1.06, 0.42, 0.8], wi: [1.7, 1.32, 0.78, 1.95, 1.5, 0.92, 0.95] };
  let turn = 0;
  function look() {
    const w = cur === "wi", a = cur === "au", s = cur === "sp"; U.uSe.value.set(w ? 1 : 0, a ? 1 : 0, s ? 1 : 0, a ? 1 : s ? 0.42 : 0); U.uSlr.value.w = a ? 0.085 : 0.03;
    const l = LAWN[cur]; U.uSla.value.set(l[0], l[1], l[2], l[6]); U.uSlb.value.set(l[3], l[4], l[5]); U.uSbl.value.set(w ? 0.8 : s ? 0.9 : 1, w ? 0.05 : s ? -1 : 1); // height of the blades, share that shows; below 0: all of them, and no lotus (still under water in April)
    if (a || s) { litter(a ? FALL : PETAL); fallen ??= makeFallen(); } if (s) flowers ??= makeFlowers(); if (fallen) fallen.visible = a || s; if (flowers) flowers.visible = s; snowfall(snowing);
    for (const f of figs) f.g.setAttribute("color", w ? f.cold : f.warm); topSig = -1;
  }
  /** resolves when the new pictures are on the trees; the old ones stay until then; a later call wins over an earlier one */
  async function set(s: Season) {
    const me = ++turn; await ready; if (s === cur) return; const jobs = [...leaves.keys()].map((k) => ({ f: fileOf(k, s), old: fileOf(k, cur) })).filter((j) => j.f !== j.old);
    await Promise.all(jobs.map((j) => pic(j.f, false).done)); if (me !== turn) return;
    for (let i = 0; i < jobs.length; i++) { renderer.initTexture(pics.get(jobs[i]!.f)!.t); if (i % 6 === 5) await new Promise((r) => setTimeout(r)); if (me !== turn) return; } // uploads spread over frames
    cur = s; const keep = new Set<string>(); for (const [k, L] of leaves) { const f = fileOf(k, s), h = pic(f, false); keep.add(f); for (const m of L) m.map = h.t; }
    for (const [f, h] of pics) if (!keep.has(f)) { h.t.dispose(); (h.t.image as ImageBitmap | undefined)?.close?.(); pics.delete(f); }
    look(); o.changed(); mark(); try { localStorage.setItem("season", s); } catch { /* private window */ }
  }
  // ---------- control ----------
  const NAME: Record<Season, string> = { sp: "春", su: "夏", au: "秋", wi: "冬" };
  function mark() {
    for (const b of document.querySelectorAll<HTMLButtonElement>("#season button[data-s]")) b.setAttribute("aria-pressed", String(b.dataset.s === cur)); const f = document.getElementById("snowfall"); if (f) { f.hidden = cur !== "wi"; f.setAttribute("aria-pressed", String(snowing)); }
  }
  /** fills #season with the buttons */
  function control() {
    const box = document.getElementById("season"); if (!box) return; for (const s of Object.keys(NAME) as Season[]) { const b = document.createElement("button"); b.dataset.s = s; b.textContent = NAME[s]; b.setAttribute("aria-label", `${NAME[s]}季`); b.onclick = () => void set(s); box.append(b); }
    const f = document.createElement("button"); f.id = "snowfall"; f.textContent = "下雪"; f.onclick = () => { snowfall(!snowing); o.changed(); mark(); }; box.append(f); mark();
  }
  const wanted = (): Season => { let q = new URLSearchParams(location.search).get("season"); try { q ??= localStorage.getItem("season"); } catch { /* private window */ } const w = ({ spring: "sp", summer: "su", autumn: "au", winter: "wi", 春: "sp", 夏: "su", 秋: "au", 冬: "wi" } as Record<string, Season>)[q ?? ""] ?? q; return w === "sp" || w === "au" || w === "wi" ? w : "su"; };
  function place(p: { trees: Tree[]; boards: Record<string, number>; lawn: Poly[]; plant: Poly[] }) {
    trees = p.trees; boards = p.boards; const box = (l: Poly[], lawn: boolean) => l.map((q) => { const xs = q.o.map((v) => v[0]), ys = q.o.map((v) => v[1]); return { q, lawn, x0: Math.min(...xs) - 2, x1: Math.max(...xs) + 2, y0: Math.min(...ys) - 2, y1: Math.max(...ys) + 2 }; }); polys = [...box(p.plant, false), ...box(p.lawn, true)]; look();
  }
  let fr = 0;
  function update(camera: THREE.Camera) {
    const p = camera.position; uSc.value.set(p.x, p.z); if (fr++ % 6 || cur === "su") return;
    if (polys.length && Math.hypot(p.x - U.uSer.value.x, p.z - U.uSer.value.y) > 110) edges(p.x, p.z);
    heights(camera); const low = p.y < 40; if (fallen) fallen.visible = low && cur !== "wi"; if (flowers) flowers.visible = low && cur === "sp";
  }
  cur = wanted(); look();
  return { ready, leaf, sun, place, figure, set, update, control, snowfall, get now() { return cur; } };
}
