/** Night: dusk, blue hour, moon and stars, street lamps with real pools of light, windows that go on and off, lamps in the water, light of cars; and the 24 h clock control.
 *
 * WIRING in main.ts
 *  1  import { night, dayClock, wantedHour } from "./night";
 *  2  after csm, hemi, envGround, leafAmb, scene.fog exist and before any material (before or after seasons(), either order works):
 *       const nite = night({ scene, camera, renderer, csm, hemi, sky: skyMat, envGround, leafAmb, small, time });
 *     night() wraps csm.setupMaterial like seasons() does; materials are told apart by m.name, so material() must set m.name = key before csm.setupMaterial (SEASONS asks for the same).
 *  3  setSun(h): day values first (sunDir, csm.lightDirection, light colours, exposure, fog, hemi, envGround colour, leafAmb ...), then nite.setSky(el, sunDir, h), which bends all of
 *     them towards night, and only then the environment map:  if (nite.due()) { envRT?.dispose(); envRT = pm.fromScene(...); scene.environment = envRT.texture; }
 *  4  load(): await nite.ready, then nite.place(pl) when place.json is in; far tiles: o.material = nite.far(o, mids, id === "land") in place of vcol.   openTile(): nite.tile(g) before scene.add(g).
 *  5  foliage(): multiply the "bl" glow by uNsun: s.uniforms.uNsun = nite.sun.
 *  6  last pass: composer.addPass(nite.grading(new ShaderPass({ ... as it is ... })));  it swaps the four numbers for a uniform and adds night vision and dither.
 *  7  tick(): nite.update(dt, camera) and, after movers.update, nite.addMoving(movers.lights()).
 *  8  dayClock({ get: () => hour, set: (h, q) => { nite.running = q; setSun(h); sp.set(1e9, 0, 0); }, el: (h) => S.sun(h).el }) builds the time label, 昼/夜 and the running clock next to the slider #sun.
 * Uniforms are called uN*. One hook, no recompiling: by day everything sits behind one uniform branch. One data texture holds the lamps of the whole campus:
 * a grid of 8 m cells with the lamps that reach each cell, the lamps, and for each lamp the distance to the nearest house in 128 directions, so light does not go through buildings. */
import * as THREE from "three";
import type { CSM } from "three/addons/csm/CSM.js";

type Shader = THREE.WebGLProgramParametersWithUniforms;
type Opt = { scene: THREE.Scene; camera: THREE.PerspectiveCamera; renderer: THREE.WebGLRenderer; csm: CSM; hemi: THREE.HemisphereLight; sky: THREE.ShaderMaterial; envGround: THREE.Mesh; leafAmb: { value: number }; small: boolean; time: { value: number } };
type PlaceIn = { props: Record<string, number[][]>; solids: number[][][] };
const defs = (m: THREE.Material) => ((m as unknown as { defines: Record<string, unknown> }).defines ??= {});
const RAD = Math.PI / 180, S40 = Math.sin(40 * RAD), C40 = Math.cos(40 * RAD), ss = THREE.MathUtils.smoothstep, lerp = THREE.MathUtils.lerp;

// ---------- the sky by height of the sun: linear colours for zenith, middle, horizon on the sun's side, horizon opposite ----------
type C3 = [number, number, number];
const SKY: [number, C3, C3, C3, C3, number][] = [ // el, zenith, middle, horizon to the sun, horizon away from it, exposure (0 = keep the day's)
  [6, [0.11, 0.2, 0.44], [0.34, 0.42, 0.56], [1.15, 0.74, 0.42], [0.62, 0.57, 0.6], 0],
  [1, [0.075, 0.14, 0.34], [0.22, 0.27, 0.42], [1.15, 0.54, 0.22], [0.38, 0.35, 0.45], 1.5],
  [-3, [0.034, 0.075, 0.225], [0.085, 0.13, 0.29], [0.74, 0.31, 0.14], [0.15, 0.18, 0.31], 1.62],
  [-6, [0.016, 0.04, 0.142], [0.034, 0.066, 0.19], [0.29, 0.145, 0.115], [0.062, 0.084, 0.175], 1.75],
  [-9.5, [0.0055, 0.012, 0.042], [0.0105, 0.019, 0.054], [0.060, 0.041, 0.054], [0.023, 0.027, 0.050], 1.9],
  [-13, [0.0033, 0.0068, 0.0235], [0.0062, 0.0105, 0.0295], [0.024, 0.0205, 0.0315], [0.0155, 0.0155, 0.0265], 2],
  [-18, [0.0024, 0.0043, 0.0132], [0.0047, 0.0068, 0.0168], [0.0165, 0.0142, 0.0178], [0.0155, 0.0136, 0.0176], 2],
];

// ---------- when windows are lit, by use of the building (0-8, see blender/night_data.py) ----------
const HOURS = [0, 1, 5, 6, 7, 8, 12, 17, 18, 19, 20.5, 22, 22.8, 23.2, 23.6, 24];
const LIT = [
  [0.1, 0.04, 0.02, 0.2, 0.3, 0.15, 0.15, 0.35, 0.5, 0.66, 0.7, 0.6, 0.42, 0.32, 0.2, 0.1], // homes
  [0.18, 0.05, 0.01, 0.08, 0.35, 0.3, 0.3, 0.5, 0.6, 0.7, 0.8, 0.86, 0.84, 0.3, 0.22, 0.18], // student flats
  [0.03, 0.02, 0.02, 0.04, 0.2, 0.6, 0.6, 0.72, 0.78, 0.88, 0.92, 0.86, 0.25, 0.08, 0.05, 0.03], // teaching, libraries
  [0.13, 0.08, 0.05, 0.05, 0.1, 0.4, 0.5, 0.6, 0.56, 0.5, 0.45, 0.36, 0.27, 0.21, 0.16, 0.13], // offices, labs
  [0.02, 0.02, 0.02, 0.02, 0.05, 0.1, 0.2, 0.2, 0.1, 0.05, 0.05, 0.04, 0.03, 0.02, 0.02, 0.02], // closed after hours
  [0.03, 0.02, 0.05, 0.5, 0.9, 0.7, 0.9, 0.95, 0.95, 0.9, 0.6, 0.28, 0.12, 0.06, 0.04, 0.03], // canteens, shops
  [0.03, 0.02, 0.02, 0.05, 0.2, 0.3, 0.3, 0.45, 0.65, 0.85, 0.85, 0.5, 0.15, 0.06, 0.04, 0.03], // halls, gyms
  [0.05, 0.04, 0.04, 0.08, 0.15, 0.15, 0.15, 0.25, 0.3, 0.3, 0.25, 0.16, 0.12, 0.09, 0.07, 0.05], // sheds
  [0.06, 0.04, 0.04, 0.05, 0.1, 0.2, 0.2, 0.45, 0.62, 0.6, 0.5, 0.35, 0.15, 0.1, 0.08, 0.06], // the old Chinese halls
];
const ROOM = [3.4, 3.5, 8.5, 5.2, 7, 14, 1e4, 4, 4.2]; // metres of front that share one switch

// ---------- lamps ----------
const WHITE: C3 = [0.9, 1, 0.93], SODIUM: C3 = [1, 0.56, 0.2], WARM: C3 = [1, 0.74, 0.43], NEUT: C3 = [1, 0.9, 0.74];
/** shape: 0 ball, 1 street lantern (light downwards and along the road), 2 shade (downwards), 3 bowl open to the top, 4 floodlight.  x,z of the light in the asset, power, reach, heads [x,z,rx,rz], halo */
type Kind = { t: number; x: number; z: number; p: number; r: number; c: C3; head: [number, number, number, number, number][]; halo: number };
const BALL5 = [0, 1, 2, 3].map((i): [number, number, number, number, number] => [0.53 * Math.cos((45 + 90 * i) * RAD), 4.425, 0.212, 0.2, 0.53 * Math.sin((45 + 90 * i) * RAD)]);
const CROOK: Kind = { t: 0, x: 0.705, z: 3.275, p: 11, r: 24, c: WHITE, head: [[0.705, 3.275, 0.208, 0.208, 0]], halo: 1.25 }, FIVE: Kind = { t: 0, x: 0, z: 4.55, p: 17, r: 22, c: WARM, head: [...BALL5, [0, 4.835, 0.212, 0.2, 0]], halo: 1.7 };
const ROAD: Kind = { t: 1, x: 1.75, z: 7.95, p: 62, r: 30, c: SODIUM, head: [[1.74, 7.99, 0.25, 0.05, 0]], halo: 1.5 };
const KIND: Record<string, Kind> = {
  lamp_crook: CROOK, lamp_five: FIVE, lamp_road: ROAD, bannerpole_purple: { ...CROOK, x: -0.705, head: [[-0.705, 3.275, 0.208, 0.208, 0]] }, bannerpole_red: { ...CROOK, x: -0.705, head: [[-0.705, 3.275, 0.208, 0.208, 0]] }, bannerpole_pink: FIVE, bannerpole_grey: FIVE, bannerpole_cyan: ROAD,
  lamp_sports: { t: 1, x: 0.8, z: 5.7, p: 34, r: 22, c: WHITE, head: [[0.8, 5.72, 0.2, 0.05, 0]], halo: 1.3 }, lamp_trumpet: { t: 3, x: 0, z: 4.1, p: 10, r: 16, c: NEUT, head: [[0, 4.0, 0.25, 0.035, 0]], halo: 1.2 }, lamp_bell: { t: 2, x: 0.62, z: 3.2, p: 10, r: 14, c: WARM, head: [[0.62, 3.225, 0.17, 0.03, 0]], halo: 0.9 },
  lamp_lawn: { t: 0, x: 0, z: 0.78, p: 0.7, r: 6, c: WARM, head: [], halo: 0.45 }, lamp_library: { t: 0, x: 0, z: 1.75, p: 2.6, r: 9, c: NEUT, head: [[0, 1.87, 0.18, 0.18, 0], ...[-30, 90, 210].map((a): [number, number, number, number, number] => [0.215 * Math.cos(a * RAD), 1.66, 0.118, 0.118, 0.215 * Math.sin(a * RAD)])], halo: 0.9 }, lamp_ground: { t: 0, x: 0, z: 0.12, p: 0.5, r: 5, c: NEUT, head: [[0, 0.012, 0.09, 0.006, 0]], halo: 0.25 },
};
/** the glazed tops of the brick pillars before 新清华学堂 (LANTERN_XY in blender/z_humanities.py); z of the landing + 5.75 */
const TOWER: Kind = { t: 0, x: 0, z: 0, p: 13, r: 22, c: NEUT, head: [[0, 0, 0.5, 0.78, 0]], halo: 1.9 }, TOWERS = [[341.9, -233.5], [342.4, -245.5], [342.9, -257.6], [343.4, -269.6], [353.7, -278.9], [365.6, -278.2], [377.4, -277.5], [389.3, -276.8]];
/** lights that are not lamp posts, from the night photos in research/night.md: x, y, z, aimed at x, y, z (null = all round), power, reach, colour */
const EXTRA: [number, number, number, C3 | null, number, number, C3][] = [
  [-5.2, -312.6, 0.3, [-2.6, -304, 5.6], 42, 24, [0.84, 0.96, 1]], [6.2, -312.6, 0.3, [3.6, -304, 5.6], 42, 24, [0.84, 0.96, 1]], // 二校门, white from the front
  ...[-129.5, -120.2, -110.8].map((x): (typeof EXTRA)[number] => [x, -62.6 + (x + 120) * 0.07, 3.35, null, 3.4, 9, [1, 0.7, 0.4]]), // 水木清华: the hall over the pond, warm under the eaves
  ...[-120.5, -114.2, -107.9].map((x): (typeof EXTRA)[number] => [x, -154.6 + (x + 114) * 0.06, 3.1, null, 3.2, 8.5, [1, 0.8, 0.56]]), // 工字厅: the gate porch
];

const LIB = `
uniform highp sampler2D uNt,uNm;uniform vec4 uNgo,uNk,uNmo;uniform vec3 uNgl;uniform float uNw;
float nH(vec2 p){p=fract(p*vec2(123.34,456.21));p+=dot(p,p+45.32);return fract(p.x*p.y);}
// light of one lamp on a surface. a: place, reach; b: colour, shape + direction / 2pi, +16 when houses stand near; id: column in the table
vec3 nOne(vec4 a,vec4 b,int id,vec3 P,vec3 N){
  vec3 d=a.xyz-P;float r2=dot(d,d),q=r2/(a.w*a.w);if(q>=1.)return vec3(0.);
  float f=1.-q*q;f*=f;float r=sqrt(r2);vec3 L=d/r;float n=max(0.,(dot(N,L)+uNw)/(1.+uNw));if(n<=0.)return vec3(0.);
  float occ=step(16.,b.w),w=b.w-16.*occ,t=floor(w);f*=n/(r2+.5);
  if(t==1.){float an=(w-t)*6.2832;vec2 h=d.xz/max(.3,length(d.xz));float ac=dot(h,vec2(cos(an),-sin(an)));f*=(smoothstep(.12,.42,L.y)*min(1./(L.y*L.y+.02),3.6)*(1.-.5*ac*ac)+.012);}
  else if(t==2.)f*=smoothstep(.05,.45,L.y);
  else if(t==3.)f*=mix(1.,.25,smoothstep(.72,.97,L.y));
  else if(t==4.){vec4 c=texelFetch(uNt,ivec2(id,int(uNgl.z)+2),0);f*=smoothstep(c.w,.93,dot(-L,c.xyz))*(1.-.9*smoothstep(.4,.9,N.y));}
  if(occ>.5&&f>.0004){float dd=length(d.xz),az=(atan(d.z,d.x)/6.2832+.5)*128.-.5,i0=floor(az),fr=az-i0;int i=int(mod(i0,128.)),j=int(mod(i0+1.,128.)),R=int(uNgl.z)+3;
    float e0=texelFetch(uNt,ivec2(id,R+(i>>2)),0)[i&3],e1=texelFetch(uNt,ivec2(id,R+(j>>2)),0)[j&3];vec2 v=smoothstep(vec2(1.1),vec2(-.1),vec2(dd)-vec2(e0,e1)-.9);f*=mix(v.x,v.y,fr);}
  return b.rgb*f;
}
vec3 nLamps(vec3 P,vec3 N){
  vec3 s=vec3(0.);vec2 g=(P.xz-uNgo.xy)/uNgo.z;ivec2 c=ivec2(floor(g));int W=int(uNgl.x),H=int(uNgl.y);
  if(c.x>=0&&c.y>=0&&c.x<W&&c.y<H)for(int l=0;l<3;l++){vec4 q=texelFetch(uNt,ivec2(c.x+l*W,c.y),0);
    for(int i=0;i<4;i++){int id=int(q[i])-1;if(id<0)return s*uNk.x;s+=nOne(texelFetch(uNt,ivec2(id,H),0),texelFetch(uNt,ivec2(id,H+1),0),id,P,N);}}
  return s*uNk.x;
}
// head and rear lamps that move: grid of 24 x 24 cells of 8 m round the camera, then two rows of lamps
vec3 nMoving(vec3 P,vec3 N){
  vec3 s=vec3(0.);ivec2 c=ivec2(floor((P.xz-uNmo.xy)/8.));if(c.x<0||c.y<0||c.x>23||c.y>23)return s;
  for(int l=0;l<2;l++){vec4 q=texelFetch(uNm,ivec2(c.x+l*24,c.y),0);for(int i=0;i<4;i++){int id=int(q[i])-1;if(id<0)return s*uNk.x;
    vec4 a=texelFetch(uNm,ivec2(id,24),0),b=texelFetch(uNm,ivec2(id,25),0);vec3 d=P-a.xyz;float r=length(d);vec3 L=d/max(r,.05);float n=max(0.,(-dot(N,L)+.08)/1.08),f=dot(normalize(L.xz+1e-4),b.xy),t=b.z;
    if(t==0.||t==2.){float R=t==0.?30.:10.;float u=max(0.,1.-r/R);f=pow(smoothstep(t==0.?.70:.78,1.,f),1.8)*smoothstep(.055,-.03,L.y)*u*u*smoothstep(.2,1.6,r);s+=(t==0.?vec3(1.,.93,.80)*1.9:vec3(.95,.97,1.)*.5)*f*mix(n,1.,.10)*(1.+2.5*step(.6,N.y)*smoothstep(1.,9.,r));}
    else{float u=max(0.,1.-r/(t==1.?4.5:2.2));s+=vec3(1.,.05,.03)*smoothstep(-.1,.8,f)*u*u*n*(t==1.?.55:.22);}}}
  return s*uNk.x;
}
#ifdef NWIN
varying vec4 vNw;varying float vNs;uniform float uNf[9];uniform vec3 uNz,uNmi;
vec3 nTint(float ty,float h){
  vec3 a=vec3(1.,.60,.29),b=vec3(1.,.77,.50),c=vec3(1.,.91,.74),d=vec3(.88,.96,1.);float w=ty==0.?.42:ty==1.?.10:ty==8.?1.:ty==7.?.4:ty==6.?.55:.05,m=ty==0.?.74:ty==1.?.36:ty==6.?.9:ty==2.?.30:.28,x=ty==0.?.96:ty==1.?.78:.88;
  return h<w?a:h<m?b:h<x?c:d;
}
// what one sees through a lit window: a plain room behind the pane, or a curtain
vec3 nWindow(vec3 P,vec3 Vd,vec3 N){
  if(vNw.z<=0.)return vec3(0.);float ty=floor(vNs+.001),sd=fract(vNs+.001);vec2 sz=vNw.zw,n=vec2(sz.x<7.5?1.:floor(sz.x/4.6+.6),sz.y<6.2?1.:floor(sz.y/4.4+.6));if(ty==6.)n.x=1.;
  vec2 c=clamp(vec2(vNw.x/sz.x+.5,vNw.y/sz.y),.0001,.9999)*n,id=floor(c),f=fract(c);sz/=n;float h=n.x*n.y>1.5&&ty!=6.?nH(vec2(sd*37.+id.x*.71,id.y*1.37+sd*11.)):sd,fr=uNf[int(ty)];
  float on=smoothstep(0.,.012,fr-h);if(on<=0.)return vec3(0.);
  float h2=nH(vec2(h*91.7,3.1)),h3=nH(vec2(h*57.3,8.7)),h4=nH(vec2(h*23.9+id.x,sz.x*.7+5.9));vec3 T=normalize(vec3(N.z,0.,-N.x)),col=nTint(ty,h2)*(.62+.6*h3);
  vec2 p=(f-vec2(.5,0.))*sz;float px=length(vec2(length(dFdx(vNw.xy)),length(dFdy(vNw.xy)))),det=1.-smoothstep(.18,.8,px);
  float cur=ty==0.?.52:ty==1.?.40:ty==2.?.10:ty==3.?.22:.06;float drawn=step(h4,cur),v;
  float D=ty==2.||ty==5.||ty==6.?8.5:4.6,wr=max(sz.x+1.4,ty==2.?8.:3.4),cl=sz.y+.32,fl=sz.y>2.3?-.12:-.88;
  vec3 d=vec3(dot(Vd,T),Vd.y,max(.02,-dot(Vd,N)));float tz=D/d.z,tv=(d.y>0.?cl-p.y:fl-p.y)/(abs(d.y)<1e-3?1e-3:d.y),tx=(sign(d.x)*wr*.5-p.x)/(abs(d.x)<1e-3?1e-3:d.x),t=min(tz,min(tv,tx));vec3 q=vec3(p,0.)+d*t;
  if(t==tv&&d.y>0.){float lx=abs(fract(q.z/2.3+h3)-.5)*2.3,lz=abs(fract(q.x/(ty==2.?2.6:3.6)+.5)-.5)*(ty==2.?2.6:3.6);v=.92+(ty==0.||ty==1.||ty==8.?2.2*smoothstep(.34,.22,length(vec2(lx,lz))):2.4*smoothstep(.12,.08,lx)*smoothstep(.75,.7,lz));}
  else if(t==tz){v=.66+.10*q.y/cl;float b=floor(q.x*1.3+h*9.);v*=mix(1.,.38+.4*nH(vec2(b,h)),step(q.y,.15+.9*nH(vec2(b,h2))));}
  else v=t==tv?.24:.52*(ty==1.&&q.y<1.4?.62:1.);
  v*=1./(1.+.035*t);
  float fold=.5+.10*sin(p.x*31.+3.*sin(p.x*7.+h*20.))+.05*sin(p.x*83.),op=h4<cur*.35?0.:.25*sz.x*nH(vec2(h4*7.,h)),dr=drawn*smoothstep(op-.02,op+.02,abs(p.x));
  vec3 cloth=mix(vec3(.92,.86,.74),nH(vec2(h4,h3))<.5?vec3(.60,.66,.86):vec3(.95,.62,.50),step(.6,h3)*.7);vec3 r=mix(col*v,col*cloth*fold*(.82+.25*p.y/sz.y),dr);
  // a slim dark side where an open curtain hangs
  r=mix(r,mix(col*.60,col*cloth*.46,drawn),1.-det);return r*on*uNk.y;
}
#endif
#ifdef NWAT
uniform vec4 uNr[NWATN];uniform vec3 uNrc[NWATN];uniform float uNti;
float nN(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(nH(i),nH(i+vec2(1,0)),f.x),mix(nH(i+vec2(0,1)),nH(i+vec2(1,1)),f.x),f.y);}
vec3 nGlint(vec3 P,vec3 Vd){
  vec2 w=vec2(nN(P.xz*vec2(2.1,2.6)+uNti*.35)-.5,nN(P.xz*vec2(2.4,1.9)-uNti*.3+7.)-.5)*.055+vec2(nN(P.xz*6.3+uNti*.8)-.5,nN(P.zx*7.1-uNti*.7)-.5)*.035;
  vec3 R=reflect(Vd,normalize(vec3(w.x,1.,w.y))),s=vec3(0.);float F=.03+.97*pow(1.-clamp(-Vd.y,0.,1.),5.);
  for(int i=0;i<NWATN;i++){vec4 a=uNr[i];if(a.w<=0.)continue;vec3 d=a.xyz-P;float r=length(d);d/=r;vec2 hr=normalize(R.xz),hd=normalize(d.xz);float dh=(hr.x*hd.y-hr.y*hd.x),dv=asin(clamp(R.y,-1.,1.))-asin(clamp(d.y,-1.,1.)),sg=.016+.24/r;if(dot(hr,hd)<=0.)continue;
    s+=uNrc[i]*a.w*exp(-dh*dh/(sg*sg)-dv*dv/.012)*(.016/sg);}
  return s*F*uNk.x;
}
#endif
uniform float uNe;
`;
const ADD = `if(uNk.x+uNk.y>0.){vec3 nVd=-vViewPosition*mat3(viewMatrix),nP=cameraPosition+nVd,nN_=inverseTransformDirection(normal,viewMatrix);nVd=normalize(nVd);
#ifdef NWIN
if(vNw.z<-.5){diffuseColor.rgb*=1.-.88*uNk.z;outgoingLight=mix(outgoingLight,mix(uNz,uNmi,.35)*(.05+.95*pow(1.-clamp(-nVd.y,0.,1.),5.)),uNk.z);}
#endif
if(uNk.z>0.){float nD=length(vViewPosition),nF=smoothstep(500.,2600.,nD)*uNk.z;outgoingLight=mix(outgoingLight,dot(outgoingLight,vec3(.25,.6,.15))*vec3(.62,.70,1.),nF*.8)*(1.-.72*smoothstep(900.,3200.,nD)*uNk.z);}
if(uNk.x>0.){vec3 e=nLamps(nP,nN_);if(uNmo.z>0.)e+=nMoving(nP,nN_);outgoingLight+=diffuseColor.rgb*(1.-.6*metalnessFactor)*e+diffuseColor.rgb*uNe*uNk.x*step(nP.y,13.)+(diffuseColor.rgb*vec3(.009,.0105,.013)+vec3(.0012,.0015,.0021))*uNk.z*(1.-smoothstep(120.,900.,length(vViewPosition)));}
#ifdef NWIN
outgoingLight+=nWindow(nP,nVd,nN_);
#endif
#ifdef NWAT
outgoingLight+=nGlint(nP,nVd);
#endif
}
#include <opaque_fragment>`;

/** window panes and curtains behind them whose names do not say glass: they are merged into the vertex-coloured meshes (vcsatin) and known by their colour */
const PANES = "zt_gl1 zt_gl2 zt_curt zt_curtb zt_curtw sw_gl1 sw_gl2 sw_teal sw_teal2 sw_blue sw_blue2 sw_lift sw_curt sn_gl1 sn_gl2 z_sem_blue es_sky2 es_blue es_blued zj_bluegl z_wing z_ribbon z_scr0 z_scr1 z_scr2 z_scr3 z_base z_stair z_blind z_crown z_bluegl nt_atrium nt_slit sp_teal sp_teal2 blind lat_pane jc_gpane gz_dark gz_curt zh_dg xt_curtain".split(" ");
const POOLS = ["gr_pool", "water"];

export function night(o: Opt) {
  const { scene, camera, csm, hemi, small } = o, k = { value: 0 }, NW = small ? 6 : 14;
  const blank = () => { const t = new THREE.DataTexture(new Float32Array(4), 1, 1, THREE.RGBAFormat, THREE.FloatType); t.needsUpdate = true; return t; };
  /** uNk: lamps, windows, least light in the dark, -.  uNgo: corner of the grid, cell.  uNgl: grid width, height, first lamp row.  uNmo: corner of the moving grid, on */
  const U = { uNt: { value: blank() }, uNm: { value: blank() }, uNk: { value: new THREE.Vector4() }, uNgo: { value: new THREE.Vector4(0, 0, 8, 0) }, uNgl: { value: new THREE.Vector3(0, 0, 0) }, uNmo: { value: new THREE.Vector4() }, uNf: { value: LIT.map(() => 0) }, uNr: { value: Array.from({ length: NW }, () => new THREE.Vector4()) }, uNrc: { value: Array.from({ length: NW }, () => new THREE.Vector3()) }, uNti: o.time, uNz: { value: new THREE.Vector3() }, uNmi: { value: new THREE.Vector3() } };
  const setup0 = csm.setupMaterial.bind(csm), isWin = (n: string) => /glass|glaz/.test(n) && !/^(lamp_glass|s_|sr_glasslit|zfit_can)/.test(n), isWat = (n: string) => /^(water|gr_pool)/.test(n);
  csm.setupMaterial = (m: THREE.Material) => {
    setup0(m); const base = m.onBeforeCompile, n = m.name, df = defs(m); if (isWin(n) || n === "vcsatin") df.NWIN = 1; if (isWat(n)) { df.NWAT = 1; df.NWATN = NW; }
    m.onBeforeCompile = function (s: Shader, r: THREE.WebGLRenderer) {
      base.call(m, s, r); const soft = m.alphaTest > 0 || m.name === "blade";
      Object.assign(s.uniforms, U, { uNw: { value: soft ? 0.55 : 0.1 }, uNe: { value: /^globe/.test(m.name) ? 4 : /^(lamp_glass|sr_glasslit)/.test(m.name) ? 1.6 : 0 } });
      s.vertexShader = s.vertexShader.replace("#include <common>", "#include <common>\n#ifdef NWIN\nattribute vec4 aNw;attribute float aNs;varying vec4 vNw;varying float vNs;\n#endif").replace("#include <begin_vertex>", "#include <begin_vertex>\n#ifdef NWIN\nvNw=aNw;vNs=aNs;\n#endif");
      s.fragmentShader = s.fragmentShader.replace("#include <common>", `#include <common>\n${LIB}`).replace("#include <opaque_fragment>", ADD);
    };
  };

  // ---------- sky ----------
  const c3 = () => ({ value: new THREE.Vector3() }), Y = { uNz: U.uNz, uNmi: U.uNmi, uNhs: c3(), uNha: c3(), uNmd: { value: new THREE.Vector3(0, -1, 0) }, uNsd: { value: new THREE.Vector3(0, 1, 0) }, uNx: { value: new THREE.Vector4() }, uNcc: c3(), uNcs: c3(), uNpx: { value: new THREE.Vector2(0.001, 1) } };
  Object.assign(o.sky.uniforms, Y);
  // uNx: how much of this sky, stars, moon, belt of Venus
  o.sky.fragmentShader = o.sky.fragmentShader.replace("void main(){", `uniform vec3 uNz,uNmi,uNhs,uNha,uNmd,uNsd,uNcc,uNcs;uniform vec4 uNx;uniform vec2 uNpx;
float nkH(vec2 p){p=fract(p*vec2(123.34,456.21));p+=dot(p,p+45.32);return fract(p.x*p.y);}
float nkN(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(nkH(i),nkH(i+vec2(1,0)),f.x),mix(nkH(i+vec2(0,1)),nkH(i+vec2(1,1)),f.x),f.y);}
float nkF(vec2 p){return nkN(p)*.5+nkN(p*2.1+3.1)*.27+nkN(p*4.3+7.)*.15+nkN(p*9.1)*.08;}
vec3 nkSky(vec3 d){
  float h=max(d.y,0.);vec2 dh=normalize(d.xz+1e-5),sh=normalize(uNsd.xz+1e-5);float sd=pow(clamp(dot(dh,sh)*.5+.5,0.,1.),2.2);
  vec3 hor=mix(uNha,uNhs,sd*(1.-.35*smoothstep(0.,.35,h))),s=mix(hor,uNmi,smoothstep(0.,.26,h));s=mix(s,uNz,smoothstep(.10,.92,h));
  s+=vec3(.34,.15,.19)*uNx.w*(1.-sd)*exp(-pow((h-.17)/.09,2.));
  float below=smoothstep(.02,-.045,d.y);
  // the moon, its glow, and a few stars
  float cm=dot(d,uNmd),cl=0.;vec2 q=d.xz/(h+.10)*vec2(.85,1.5);float n=nkF(q*.9+vec2(4.2,1.3)+.35*nkF(q*2.3));cl=smoothstep(.50,.76,n)*smoothstep(.03,.22,h);
  if(uNx.y>0.&&d.y>0.){vec3 a=abs(d);vec2 u=a.x>a.y&&a.x>a.z?vec2(d.y,d.z)/d.x+7.:a.y>a.z?vec2(d.x,d.z)/d.y+19.:vec2(d.x,d.y)/d.z+31.;u*=17.;vec2 i=floor(u),f=fract(u)-.5;float r=nkH(i),b=nkH(i+9.7);
    f-=(vec2(nkH(i+3.3),nkH(i+5.9))-.5)*.7;float e=length(f)/17.,w=max(uNpx.x*.85,.0006);if(r>.74)s+=mix(vec3(1.,.86,.7),vec3(.8,.9,1.),nkH(i+1.7))*(.02+.30*b*b*b*b*b)*exp(-e*e/(w*w))*uNx.y*smoothstep(.10,.5,h)*(1.-.9*cl);}
  s=mix(s,uNcc+uNcs*(pow(max(0.,dot(d,uNsd)),3.)*.8+.2*sd),cl*.62);
  if(uNx.z>0.){float R=.0082;s+=vec3(.55,.66,.92)*uNx.z*(.010*pow(max(cm,0.),40.)+.030*pow(max(cm,0.),900.)+.09*pow(max(cm,0.),9000.));
    vec3 X=normalize(cross(vec3(0.,1.,0.),uNmd)),Yy=cross(uNmd,X);vec2 m=vec2(dot(d,X),dot(d,Yy))/R;float mr=length(m);if(cm>0.&&mr<1.3){float z=sqrt(max(0.,1.-mr*mr));vec3 nn=normalize(X*m.x+Yy*m.y-uNmd*z);float li=smoothstep(-.06,.22,dot(nn,uNsd)),ma=smoothstep(.42,.66,nkF(m*1.5+2.));
      s=mix(s,vec3(1.,.95,.84)*(.95-.42*ma)*li*uNx.z*1.5+s,(1.-smoothstep(1.-uNpx.x/R*1.2,1.+uNpx.x/R*.4,mr))*(1.-.55*cl));}}
  return mix(s,hor*mix(.55,.35,uNpx.y),below);
}
void main(){`).replace("gl_FragColor=vec4(s,1.);", "if(uNx.x>0.){vec3 nk=nkSky(d);float sn=smoothstep(.99990,.99996,dot(d,uNsd))*smoothstep(-.012,.004,d.y);s=mix(s,nk+vec3(1.,.42,.12)*9.*sn,uNx.x);}gl_FragColor=vec4(s,1.);");
  o.sky.needsUpdate = true;

  // ---------- light by height of the sun ----------
  const grade = { value: new THREE.Vector4(0.62, 1.08, 1.28, 0.22) }, sun = { value: 1 }, moon = new THREE.Vector3(), tmp = new THREE.Vector3(), light = { dir: new THREE.Vector3(0, 1, 0), strength: 1 }, col = new THREE.Color();
  const at = (el: number) => { let i = 0; while (i < SKY.length - 2 && el < SKY[i + 1]![0]) i++; const a = SKY[i]!, b = SKY[i + 1]!, t = THREE.MathUtils.clamp((a[0] - el) / (a[0] - b[0]), 0, 1); return { a, b, t: t * t * (3 - 2 * t) * 0.5 + t * 0.5 }; };
  const mix3 = (v: THREE.Vector3, a: C3, b: C3, t: number) => v.set(lerp(a[0], b[0], t), lerp(a[1], b[1], t), lerp(a[2], b[2], t));
  /** falling snow is drawn without light: dim it with the dark */
  let snow: THREE.Points | undefined; const flakes = (v: number) => { snow ??= scene.getObjectByName("snowfall") as THREE.Points | undefined; const u = (snow?.material as THREE.ShaderMaterial | undefined)?.uniforms.uSfl; if (u) u.value = v; };
  let el0 = 30, hour = 15.6, fogOn = 0; const fogDay = new THREE.Color();
  /** the mist takes the colour of the horizon one looks at */
  function mist() { if (fogOn <= 0) return; const d = camera.getWorldDirection(tmp), l = Math.hypot(d.x, d.z) || 1, s = Y.uNsd.value, m = Math.hypot(s.x, s.z) || 1, t = Math.pow(Math.max(0, ((d.x * s.x + d.z * s.z) / l / m) * 0.5 + 0.5), 2.2); tmp.copy(Y.uNha.value).lerp(Y.uNhs.value, t).multiplyScalar(0.55); (scene.fog as THREE.FogExp2).color.copy(fogDay).lerp(col.setRGB(tmp.x, tmp.y, tmp.z), fogOn); }
  /** call after the day values are set; el in degrees, dir may point below the horizon, h is the clock (0-24) for the windows */
  function setSky(el: number, dir: THREE.Vector3, h = hour) {
    el0 = el; hour = h; k.value = 1 - ss(el, -7, 3); const { a, b, t } = at(el), day = ss(el, 2, 7), on = 1 - day;
    // the moon follows the sun by 160 degrees: nearly full, up all night
    const sd = S40 * dir.y - C40 * dir.z, H = Math.atan2(-dir.x, C40 * dir.y + S40 * dir.z) - 160 * RAD, dm = 7 * RAD; moon.set(-Math.cos(dm) * Math.sin(H), S40 * Math.sin(dm) + C40 * Math.cos(dm) * Math.cos(H), -(C40 * Math.sin(dm) - S40 * Math.cos(dm) * Math.cos(H))).normalize(); void sd;
    flakes(1.05 * lerp(1, 0.13, 1 - ss(el, -9, 5))); mix3(Y.uNz.value, a[1], b[1], t); mix3(Y.uNmi.value, a[2], b[2], t); mix3(Y.uNhs.value, a[3], b[3], t); mix3(Y.uNha.value, a[4], b[4], t); Y.uNsd.value.copy(dir); Y.uNmd.value.copy(moon);
    const mel = Math.asin(moon.y) / RAD, mk = (1 - ss(el, -9, -2)) * ss(mel, 2, 16); Y.uNx.value.set(on, 1 - ss(el, -13, -8), (0.12 + 0.88 * (1 - ss(el, -9, 0))) * ss(mel, -1, 3), ss(el, -6, -1.5) * (1 - ss(el, 0, 4)));
    // clouds: lit from below at dusk, faintly by the city at night
    const fire = ss(el, -7, -1) * (1 - 0.35 * ss(el, 1, 6)); Y.uNcc.value.copy(Y.uNmi.value).multiplyScalar(1.05).add(tmp.set(0.0052, 0.0042, 0.0046)); Y.uNcs.value.set(1.25, 0.42, 0.24).multiplyScalar(fire);
    if (on <= 0) { sun.value = 1; grade.value.set(0.62, 1.08, 1.28, 0.22); U.uNk.value.set(0, 0, 0, 0); light.dir.copy(dir); light.strength = 1; show(false); return; }
    // one set of directional lights: the sun is gone at -1.2 degrees, the moon comes in below -2
    const sf = ss(el, -1.2, 5), f = sun.value = sf; light.dir.copy(sf > 0 ? dir : moon); light.strength = sf > 0 ? sf : 0.3 * mk;
    if (sf <= 0) { csm.lightDirection.copy(moon).negate(); for (const l of csm.lights) { l.color.setRGB(0.6, 0.74, 1); l.intensity = 0.38 * mk; } } else for (const l of csm.lights) l.intensity *= f;
    const n = 1 - ss(el, -12, 1), blue = ss(el, -11, -3) * (1 - ss(el, -1, 6)); // n: how deep the night; blue: the glow of the sky after sunset
    hemi.intensity = lerp(hemi.intensity, lerp(0.95, 0.15, 1 - ss(el, -11, 3)), on); hemi.color.lerp(col.setRGB(0.42, 0.56, 1), on * (0.35 + 0.45 * n + 0.2 * blue)); hemi.groundColor.lerp(col.setRGB(0.2, 0.17, 0.15), on * 0.8);
    ((o.envGround.material as THREE.MeshBasicMaterial).color).multiplyScalar(lerp(1, lerp(0.5, 0.035, 1 - ss(el, -10, 3)), on)); o.leafAmb.value *= lerp(1, lerp(0.75, 0.07, 1 - ss(el, -10, 2)), on);
    const ex = o.renderer.toneMappingExposure; o.renderer.toneMappingExposure = lerp(ex, lerp(a[5] || ex, b[5] || ex, t), on);
    const fg = scene.fog as THREE.FogExp2; fogDay.copy(fg.color); fogOn = on; fg.density *= lerp(1, 1.15, on * n); mist();
    grade.value.set(lerp(0.62, 0.26, k.value), lerp(1.08, 1.0, k.value), lerp(1.28, 1.14, k.value), lerp(0.22, 0.3, k.value));
    let i = 0; while (i < HOURS.length - 2 && h > HOURS[i + 1]!) i++; const u = THREE.MathUtils.clamp((h - HOURS[i]!) / (HOURS[i + 1]! - HOURS[i]!), 0, 1), dusk = 1 - ss(el, -5, 6); LIT.forEach((L, j) => { U.uNf.value[j] = lerp(L[i]!, L[i + 1]!, u) * (0.25 + 0.75 * dusk); });
    const lamps = 1 - ss(el, -3.5, -0.5); U.uNk.value.set(lamps, 0.62 * dusk, 1 - ss(el, -9, -1), 0); show(lamps > 0); glow.value = lamps;
  }

  /** the last pass of main.ts: its four numbers become uniforms, dark places lose colour as they do for the eye, and a little dither keeps the night sky free of steps */
  function grading<P extends { material: THREE.Material }>(pass: P): P {
    const m = pass.material as THREE.ShaderMaterial, f = m.fragmentShader; m.uniforms.uNgr = grade; m.uniforms.uNkk = k;
    m.fragmentShader = f.replace("varying vec2 u;", "varying vec2 u;uniform vec4 uNgr;uniform float uNkk;").replace("(3.-2.*c),.62)", "(3.-2.*c),uNgr.x)").replace("vec3(1.08)", "vec3(uNgr.y)").replace("c,1.28)", "c,uNgr.z)").replace("dot(q,q)*.22", "dot(q,q)*uNgr.w")
      .replace("gl_FragColor=", "c=mix(c,vec3(l)*vec3(.84,.97,1.22),uNkk*.62*(1.-smoothstep(.02,.26,l)));c+=(fract(52.9829189*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715))))-.5)/255.;gl_FragColor=");
    if (!m.fragmentShader.includes("uNgr.x") || !m.fragmentShader.includes("uNkk*")) console.warn("night: the last pass has changed, check grading()"); m.needsUpdate = true; return pass;
  }

  // ---------- lamps of the whole campus ----------
  const glow = { value: 0 }, px = { value: 0.001 }; let heads: THREE.InstancedMesh | undefined, halos: THREE.Mesh | undefined, all: { p: THREE.Vector3; c: C3; p0: number }[] = [];
  const show = (v: boolean) => { if (heads) heads.visible = v; if (halos) halos.visible = v; if (city) city.visible = v; };
  function place(pl: PlaceIn) {
    const L: { x: number; z: number; y: number; r: number; c: C3; p: number; t: number; a: number; d?: THREE.Vector3; h: Kind | null; hl: number; s: number; ox: number; oz: number }[] = [];
    for (const [name, kd] of Object.entries(KIND)) for (const q of pl.props[name] ?? []) { const a = q[3]! * RAD, s = q[4]!; L.push({ x: q[0]! + Math.cos(a) * kd.x * s, z: -(q[1]! + Math.sin(a) * kd.x * s), y: q[2]! + kd.z * s, r: kd.r, c: kd.c, p: kd.p, t: kd.t, a, h: kd, hl: kd.halo, s, ox: q[0]!, oz: -q[1]! }); }
    for (const [x, y, z, to, p, r, c] of EXTRA) { const d = to ? new THREE.Vector3(to[0] - x, to[2] - z, -(to[1] - y)).normalize() : undefined; L.push({ x, z: -y, y: z, r, c, p, t: d ? 4 : 0, a: 0, d, h: null, hl: 0, s: 1, ox: x, oz: -y }); }
    for (const [x, y] of TOWERS) L.push({ x: x!, z: -y!, y: 7.17, r: TOWER.r, c: TOWER.c, p: TOWER.p, t: 0, a: 0, h: TOWER, hl: TOWER.halo, s: 1, ox: x!, oz: -y! });
    for (const [x, y, z, w] of doors) L.push({ x: x!, z: -y!, y: z!, r: 10, c: NEUT, p: 1.6 + 3.4 * Math.min(0.5, w!), t: 0, a: 0, h: null, hl: 0.45 + 0.8 * Math.min(0.5, w!), s: 1, ox: x!, oz: -y! }); // lamps at doors, part of the buildings
    const C = 8, n = L.length, x0 = Math.min(...L.map((l) => l.x - l.r)), z0 = Math.min(...L.map((l) => l.z - l.r)), W = Math.ceil((Math.max(...L.map((l) => l.x + l.r)) - x0) / C) + 1, H = Math.ceil((Math.max(...L.map((l) => l.z + l.r)) - z0) / C) + 1, tw = Math.max(W * 3, n), th = H + 3 + 32, D = new Float32Array(tw * th * 4);
    const cell: number[][] = Array.from({ length: W * H }, () => []);
    L.forEach((l, i) => { for (let a = Math.floor((l.x - l.r - x0) / C); a <= Math.floor((l.x + l.r - x0) / C); a++) for (let b = Math.floor((l.z - l.r - z0) / C); b <= Math.floor((l.z + l.r - z0) / C); b++) { const qx = THREE.MathUtils.clamp(l.x, x0 + a * C, x0 + a * C + C), qz = THREE.MathUtils.clamp(l.z, z0 + b * C, z0 + b * C + C); if ((qx - l.x) ** 2 + (qz - l.z) ** 2 < l.r * l.r) cell[b * W + a]!.push(i); } });
    let worst = 0; cell.forEach((q, j) => { worst = Math.max(worst, q.length); if (q.length > 12) { const cx = x0 + (j % W + 0.5) * C, cz = z0 + (Math.floor(j / W) + 0.5) * C, w = (i: number) => L[i]!.p / (1 + (L[i]!.x - cx) ** 2 + (L[i]!.z - cz) ** 2); q.sort((a, b) => w(b) - w(a)); q.length = 12; } q.forEach((i, m) => { D[(Math.floor(j / W) * tw + (j % W) + (m >> 2) * W) * 4 + (m & 3)] = i + 1; }); });
    // walls of houses as seen from each lamp
    const E = new Map<string, number[][]>(), P = pl.solids; P.forEach((q, pi) => { for (let i = 0, j = q.length - 1; i < q.length; j = i++) { const a = q[j]!, b = q[i]!, e = [a[0]!, -a[1]!, b[0]!, -b[1]!, pi]; for (let u = Math.floor(Math.min(e[0]!, e[2]!) / 32); u <= Math.floor(Math.max(e[0]!, e[2]!) / 32); u++) for (let v = Math.floor(Math.min(e[1]!, e[3]!) / 32); v <= Math.floor(Math.max(e[1]!, e[3]!) / 32); v++) { const key = `${u}|${v}`; (E.get(key) ?? E.set(key, []).get(key)!).push(e); } } });
    const within = (q: number[][], x: number, y: number) => { let c = false; for (let i = 0, j = q.length - 1; i < q.length; j = i++) { const a = q[i]!, b = q[j]!; if (a[1]! > y !== b[1]! > y && x < ((b[0]! - a[0]!) * (y - a[1]!)) / (b[1]! - a[1]!) + a[0]!) c = !c; } return c; };
    L.forEach((l, i) => {
      const seen = new Set<number[]>(), inn = new Map<number, boolean>(), dist = new Float32Array(128).fill(99); let any = false;
      if (l.t !== 4) for (let u = Math.floor((l.x - l.r) / 32); u <= Math.floor((l.x + l.r) / 32); u++) for (let v = Math.floor((l.z - l.r) / 32); v <= Math.floor((l.z + l.r) / 32); v++) for (const e of E.get(`${u}|${v}`) ?? []) {
        if (seen.has(e)) continue; seen.add(e); const pi = e[4]!; if (!inn.has(pi)) inn.set(pi, within(P[pi]!, l.x, -l.z)); if (inn.get(pi)) continue;
        const ax = e[0]! - l.x, az = e[1]! - l.z, bx = e[2]! - l.x, bz = e[3]! - l.z, ex = bx - ax, ez = bz - az, tt = THREE.MathUtils.clamp(-(ax * ex + az * ez) / (ex * ex + ez * ez || 1), 0, 1); if (Math.hypot(ax + ex * tt, az + ez * tt) > l.r) continue;
        // the shader looks from the surface to the lamp, so directions are turned round
        const a0 = Math.atan2(-az, -ax), a1 = Math.atan2(-bz, -bx); let da = a1 - a0; if (da > Math.PI) da -= 2 * Math.PI; if (da < -Math.PI) da += 2 * Math.PI; const m0 = Math.ceil(((da < 0 ? a1 : a0) / (2 * Math.PI) + 0.5) * 128 - 0.5), m1 = Math.floor((((da < 0 ? a1 : a0) + Math.abs(da)) / (2 * Math.PI) + 0.5) * 128 - 0.5);
        for (let m = m0; m <= m1; m++) { const an = ((m + 0.5) / 128 - 0.5) * 2 * Math.PI, dx = -Math.cos(an), dz = -Math.sin(an), den = dx * ez - dz * ex; if (Math.abs(den) < 1e-6) continue; const r = (ax * ez - az * ex) / den; if (r > 0 && r < dist[((m % 128) + 128) % 128]!) { dist[((m % 128) + 128) % 128] = r; any = true; } }
      }
      const put = (row: number, v: number[]) => D.set(v, ((H + row) * tw + i) * 4); let an = l.a / (2 * Math.PI); an -= Math.floor(an);
      put(0, [l.x, l.y, l.z, l.r]); put(1, [l.c[0] * l.p, l.c[1] * l.p, l.c[2] * l.p, l.t + Math.min(0.999, an) + (any ? 16 : 0)]); if (l.d) put(2, [l.d.x, l.d.y, l.d.z, 0.62]); for (let m = 0; m < 32; m++) put(3 + m, [...dist.subarray(m * 4, m * 4 + 4)]);
    });
    const tx = new THREE.DataTexture(D, tw, th, THREE.RGBAFormat, THREE.FloatType); tx.needsUpdate = true; U.uNt.value = tx; U.uNgo.value.set(x0, z0, C, 0); U.uNgl.value.set(W, H, H);
    // glowing heads and halos
    const hd: { m: THREE.Matrix4; c: C3 }[] = [], Q = new THREE.Quaternion();
    for (const l of L) if (l.h) for (const [hx, hz, rx, ry, hy] of l.h.head) { const ca = Math.cos(l.a), sa = Math.sin(l.a); hd.push({ m: new THREE.Matrix4().compose(new THREE.Vector3(l.ox + (ca * hx - sa * hy) * l.s, l.y - l.h.z * l.s + hz * l.s, l.oz - (sa * hx + ca * hy) * l.s), Q, new THREE.Vector3(rx * l.s, ry * l.s, rx * l.s)), c: l.c }); }
    const hm = new THREE.ShaderMaterial({ uniforms: { uNg: glow }, vertexShader: "varying vec3 c;varying vec3 n;varying vec3 e;void main(){c=instanceColor;vec4 w=instanceMatrix*vec4(position,1.);n=normalize(position);e=cameraPosition-w.xyz;gl_Position=projectionMatrix*viewMatrix*w;}", fragmentShader: "varying vec3 c;varying vec3 n;varying vec3 e;uniform float uNg;void main(){float f=max(0.,dot(normalize(n),normalize(e)));gl_FragColor=vec4(mix(c,vec3(1.),.35)*(2.2+3.2*f)*uNg,1.);}" });
    hm.defines = {}; heads = new THREE.InstancedMesh(new THREE.IcosahedronGeometry(1, 2), hm, hd.length); hd.forEach((q, i) => { heads!.setMatrixAt(i, q.m); heads!.setColorAt(i, col.setRGB(...q.c)); }); heads.frustumCulled = false; heads.userData.leaf = true; heads.visible = false; scene.add(heads);
    const g = new THREE.InstancedBufferGeometry(); g.setAttribute("position", new THREE.Float32BufferAttribute([-1, -1, 0, 1, -1, 0, 1, 1, 0, -1, 1, 0], 3)); g.setIndex([0, 1, 2, 0, 2, 3]); const hl = L.filter((l) => l.hl > 0), A = new Float32Array(hl.length * 4), B = new Float32Array(hl.length * 4);
    hl.forEach((l, i) => { A.set([l.x, l.y, l.z, l.hl], i * 4); B.set([...l.c, l.t], i * 4); }); g.setAttribute("iA", new THREE.InstancedBufferAttribute(A, 4)); g.setAttribute("iB", new THREE.InstancedBufferAttribute(B, 4)); g.instanceCount = hl.length;
    halos = new THREE.Mesh(g, new THREE.ShaderMaterial({ transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, uniforms: { uNg: glow, uNpx: px }, vertexShader: "attribute vec4 iA,iB;uniform float uNg,uNpx;varying vec2 q;varying vec3 c;varying float s;void main(){q=position.xy;vec4 p=viewMatrix*vec4(iA.xyz,1.);float d=-p.z,r=max(iA.w,d*uNpx*3.4);s=iA.w/r;p.xy+=q*r;p.z+=min(.6,d*.05);c=iB.rgb*uNg*exp(-d*.0005)*(.45+.55*smoothstep(4.,40.,d));if(iB.w==1.)c*=.75;gl_Position=projectionMatrix*p;}", fragmentShader: "varying vec2 q;varying vec3 c;varying float s;void main(){float r=length(q);if(r>1.)discard;float e=1.-r;float g=e*e*(.10+.55*e*e*e*e)+.9*(1.-s)*exp(-r*r*7.);gl_FragColor=vec4(c*g*e,1.);}" }));
    halos.frustumCulled = false; halos.userData.leaf = true; halos.visible = false; halos.renderOrder = 4; scene.add(halos); makeCity(x0, z0, x0 + W * C, z0 + H * C);
    all = L.filter((l) => l.t !== 4).map((l) => ({ p: new THREE.Vector3(l.x, l.y, l.z), c: l.c, p0: l.t === 1 ? 0.6 : 1 })); console.info("night: lamps", n, "grid", W, H, "most in a cell", worst); show(glow.value > 0); setNear();
  }
  /** the city round the campus: small lights along streets, seen from above and through gaps */
  let city: THREE.Points | undefined;
  function makeCity(x0: number, z0: number, x1: number, z1: number) {
    const n = small ? 5000 : 14000, P = new Float32Array(n * 3), K = new Float32Array(n * 3); let sd = 11; const r = () => (sd = (sd * 16807) % 2147483647) / 2147483647, cx = (x0 + x1) / 2, cz = (z0 + z1) / 2; let i = 0;
    while (i < n) { const a = r() * 6.2832, d = 900 + 3100 * Math.pow(r(), 0.8), road = r() < 0.45; let x = cx + Math.cos(a) * d, z = cz + Math.sin(a) * d; if (road) { if (r() < 0.5) x = Math.round(x / 260) * 260 + (r() < 0.5 ? 8 : -8); else z = Math.round(z / 320) * 320 + (r() < 0.5 ? 8 : -8); } if (x > x0 - 60 && x < x1 + 60 && z > z0 - 60 && z < z1 + 60) continue;
      P.set([x, road ? 9 : 4 + r() * r() * 46, z], i * 3); const c = road ? (r() < 0.6 ? SODIUM : WARM) : r() < 0.5 ? NEUT : r() < 0.6 ? WHITE : WARM, b = road ? 0.9 : 0.25 + 0.75 * r() * r(); K.set([c[0] * b, c[1] * b, c[2] * b], i * 3); i++; }
    const g = new THREE.BufferGeometry(); g.setAttribute("position", new THREE.BufferAttribute(P, 3)); g.setAttribute("aK", new THREE.BufferAttribute(K, 3));
    city = new THREE.Points(g, new THREE.ShaderMaterial({ transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, uniforms: { uNg: glow, uNpx: px }, vertexShader: "attribute vec3 aK;uniform float uNg,uNpx;varying vec3 c;void main(){vec4 p=viewMatrix*vec4(position,1.);float d=-p.z,s=5./(d*uNpx);gl_PointSize=clamp(s,2.2,6.);c=aK*uNg*exp(-d*.00034)*min(1.,.35+s/3.);gl_Position=projectionMatrix*p;}", fragmentShader: "varying vec3 c;void main(){float r=length(gl_PointCoord-.5)*2.;gl_FragColor=vec4(c*1.1*exp(-r*r*2.5)*step(r,1.),1.);}" }));
    city.frustumCulled = false; city.userData.leaf = true; city.visible = false; city.renderOrder = 4; scene.add(city);
  }
  /** lamps mirrored in the water: the nearest ones, the last fade in so that none pops */
  function setNear() {
    const p = camera.position, t = camera.getWorldDirection(tmp), cx = p.x + t.x * 22, cz = p.z + t.z * 22, D = all.map((l, i) => [(l.p.x - cx) ** 2 + (l.p.z - cz) ** 2, i] as const).sort((a, b) => a[0] - b[0]).slice(0, NW + 1); const far = Math.min(110, Math.sqrt(D[NW]?.[0] ?? 1));
    for (let i = 0; i < NW; i++) { const l = all[D[i]?.[1] ?? -1]; if (!l) { U.uNr.value[i]!.w = 0; continue; } U.uNr.value[i]!.set(l.p.x, l.p.y, l.p.z, 7 * l.p0 * (1 - ss(Math.sqrt(D[i]![0]), far * 0.7, far))); U.uNrc.value[i]!.set(...l.c); }
  }

  // ---------- windows: every pane learns its window's size, its place in it, and the switch it hangs on ----------
  let doors: number[][] = []; const bld = new Map<string, { u: number; q: number[]; id: number }[]>(); const ready = fetch("/public/c/night.json").then((r) => r.json()).then((j: { houses: number[][]; lamps: number[][] }) => { doors = j.lamps; j.houses.forEach((r, id) => { const q = r.slice(1); let x0 = 1e9, x1 = -1e9, y0 = 1e9, y1 = -1e9; for (let i = 0; i < q.length; i += 2) { x0 = Math.min(x0, q[i]!); x1 = Math.max(x1, q[i]!); y0 = Math.min(y0, q[i + 1]!); y1 = Math.max(y1, q[i + 1]!); } for (let i = Math.floor((x0 - 4) / 60); i <= Math.floor((x1 + 4) / 60); i++) for (let j = Math.floor((y0 - 4) / 60); j <= Math.floor((y1 + 4) / 60); j++) { const key = `${i}|${j}`; (bld.get(key) ?? bld.set(key, []).get(key)!).push({ u: r[0]!, q, id }); } }); }).catch((e) => console.warn("night.json", e));
  const house = (x: number, y: number) => { let best = 3.2, hit: { u: number; id: number } | null = null; for (const b of bld.get(`${Math.floor(x / 60)}|${Math.floor(y / 60)}`) ?? []) { const q = b.q; let c = false, d = 1e9; for (let i = 0, j = q.length - 2; i < q.length; j = i, i += 2) { const ax = q[j]!, ay = q[j + 1]!, bx = q[i]!, by = q[i + 1]!; if (by > y !== ay > y && x < ((ax - bx) * (y - by)) / (ay - by) + bx) c = !c; const ex = bx - ax, ey = by - ay, t = Math.max(0, Math.min(1, ((x - ax) * ex + (y - ay) * ey) / (ex * ex + ey * ey || 1))); d = Math.min(d, Math.hypot(ax + ex * t - x, ay + ey * t - y)); } if (c) return b; if (d < best) { best = d; hit = b; } } return hit; };
  const h1 = (a: number, b: number, c: number, d: number) => { let h = Math.imul(a | 0, 374761393) ^ Math.imul(b | 0, 668265263) ^ Math.imul(c | 0, 1274126177) ^ Math.imul(d | 0, 951274213); h = Math.imul(h ^ (h >>> 13), 1103515245); h = Math.imul(h ^ (h >>> 16), 69069); return (((h ^ (h >>> 15)) >>> 0) % 9973) / 9973; };
  /** parts: geometries in world axes, off: their place, only: which vertices are glass. All parts together, since one window may mix clear panes, curtained panes and tinted ones */
  function windows(parts: { g: THREE.BufferGeometry; only?: Uint8Array }[], off: THREE.Vector3) {
    type Pane = { u0: number; u1: number; y0: number; y1: number; flat: boolean; w: number; nx: number; nz: number; x: number; z: number }; const L: Pane[] = [];
    const P = parts.map(({ g, only }) => {
      const p = g.getAttribute("position"), nr = g.getAttribute("normal"), I = g.getIndex()!.array, n = p.count, par = new Int32Array(n), of = new Int32Array(n).fill(-1); for (let i = 0; i < n; i++) par[i] = i;
      const find = (i: number) => { while (par[i] !== i) { par[i] = par[par[i]!]!; i = par[i]!; } return i; };
      for (let t = 0; t < I.length; t += 3) { const a = I[t]!; if (only && !only[a]) continue; const r = find(a); par[find(I[t + 1]!)] = r; par[find(I[t + 2]!)] = find(r); }
      for (let i = 0; i < n; i++) { if (only && !only[i]) continue; const r = find(i); let k = of[r]!; const x = p.getX(i) + off.x, y = p.getY(i) + off.y, z = p.getZ(i) + off.z;
        if (k < 0) { const nx = nr.getX(r), nz = nr.getZ(r), l = Math.hypot(nx, nz); k = of[r] = L.length; L.push({ u0: 1e9, u1: -1e9, y0: 1e9, y1: -1e9, flat: l < 0.75, w: -1, nx: nx / (l || 1), nz: nz / (l || 1), x, z }); }
        of[i] = k; const e = L[k]!, u = x * e.nz - z * e.nx; if (u < e.u0) e.u0 = u; if (u > e.u1) e.u1 = u; if (y < e.y0) e.y0 = y; if (y > e.y1) e.y1 = y; }
      return { g, p, n, of };
    });
    const by = new Map<string, number[]>(); L.forEach((e, i) => { if (e.flat || e.u1 - e.u0 < 0.06 || e.y1 - e.y0 < 0.06) return; const key = `${Math.round((Math.atan2(e.nx, e.nz) / 6.283185 + 1) * 88) % 88}|${Math.round((e.x * e.nx + e.z * e.nz) / 0.4)}`; e.w = i; (by.get(key) ?? by.set(key, []).get(key)!).push(i); });
    const top = (i: number) => { while (L[i]!.w !== i) i = L[i]!.w = L[L[i]!.w]!.w; return i; };
    // panes of one window can lie a few centimetres apart or be tilted a little: look into the neighbouring planes and angles too
    for (const [key, q0] of by) { const [an, pl] = key.split("|"), q = q0.slice(); for (const [a, b] of [[0, 1], [1, -1], [1, 0], [1, 1]] as const) q.push(...(by.get(`${(+an! + a) % 88}|${+pl! + b}`) ?? [])); q.sort((a, b) => L[a]!.u0 - L[b]!.u0); for (let a = 0; a < q.length; a++) { const e = L[q[a]!]!; for (let b = a + 1; b < q.length; b++) { const f = L[q[b]!]!; if (f.u0 > e.u1 + 0.24) break; if (Math.abs(e.x * e.nx + e.z * e.nz - f.x * e.nx - f.z * e.nz) < 0.25 && f.y0 < e.y1 + 0.34 && f.y1 > e.y0 - 0.34) L[top(q[b]!)]!.w = top(q[a]!); } } }
    const box = new Map<number, [number, number, number, number, number]>(); L.forEach((e, i) => { if (e.w < 0) return; const t = top(i), b = box.get(t); if (!b) box.set(t, [e.u0, e.u1, e.y0, e.y1, 0]); else { b[0] = Math.min(b[0], e.u0); b[1] = Math.max(b[1], e.u1); b[2] = Math.min(b[2], e.y0); b[3] = Math.max(b[3], e.y1); } });
    for (const [t, b] of box) { const e = L[t]!, um = (b[0] + b[1]) / 2, d = e.x * e.nx + e.z * e.nz, x = um * e.nz + (d - 0.6) * e.nx, z = -um * e.nx + (d - 0.6) * e.nz, hs = house(x, -z), u = hs?.u ?? 7, fl = Math.floor(((b[2] + b[3]) / 2 - 0.3) / 3.35), an = Math.round((Math.atan2(e.nx, e.nz) / 6.283185 + 1) * 24 + 0.2) % 24; b[4] = u + 0.01 + 0.97 * h1(hs?.id ?? 4000 + Math.floor(x / 12) * 77 + Math.floor(z / 12), u === 6 ? 0 : fl, Math.floor(um / ROOM[u]!), u === 6 ? 0 : an); }
    for (const { g, p, n, of } of P) {
      const W = new Float32Array(n * 4), S = new Float32Array(n);
      for (let i = 0; i < n; i++) { const e = of[i]! < 0 ? null : L[of[i]!]!; if (!e || e.w < 0) continue; const b = box.get(top(e.w))!, w = b[1] - b[0], h = b[3] - b[2]; if (w < 0.2 || h < 0.2) continue; W[i * 4] = (p.getX(i) + off.x) * e.nz - (p.getZ(i) + off.z) * e.nx - (b[0] + b[1]) / 2; W[i * 4 + 1] = p.getY(i) + off.y - b[2]; W[i * 4 + 2] = w; W[i * 4 + 3] = h; S[i] = b[4]; }
      g.setAttribute("aNw", new THREE.BufferAttribute(W, 4)); g.setAttribute("aNs", new THREE.BufferAttribute(S, 1));
    }
  }
  let mids: Record<string, number[]> = {}, seen = new Map<number, number>();
  /** which vertices of a vertex-coloured mesh are glass (1) or open water (2) */
  function byColour(g: THREE.BufferGeometry) {
    const c = g.getAttribute("color"), N = c.count, only = new Uint8Array(N); let glass = 0, water = 0;
    for (let i = 0; i < N; i++) {
      const r = c.getX(i), q = c.getY(i), b = c.getZ(i), key = Math.round(r * 2000) * 4194304 + Math.round(q * 2000) * 2048 + Math.round(b * 2000); let v = seen.get(key);
      if (v === undefined) { const same = (m: number[] | undefined) => !!m && [r, q, b].every((x, j) => Math.abs(m[j]! - x) < 0.0015 + m[j]! * 0.006); v = POOLS.some((n) => same(mids[n])) ? 2 : same(mids.z_band_g) ? 0 : Object.entries(mids).some(([n, m]) => (PANES.includes(n) || (isWin(n) && m[0]! <= 0.6 && !(m[0]! > m[1]! * 1.2 && m[0]! > 0.02))) && same(m)) ? 1 : 0; seen.set(key, v); }
      only[i] = v; if (v === 1) glass++; else if (v === 2) water++;
    }
    return { only, glass, water };
  }
  /** a fine tile: call before it is added to the scene, after far() */
  function tile(g: THREE.Object3D) {
    g.updateMatrixWorld(true); const parts: { g: THREE.BufferGeometry; only?: Uint8Array }[] = [];
    g.traverse((q) => { const m = q as THREE.Mesh; if (!m.isMesh) return; const n = (m.material as THREE.Material).name; if (isWin(n)) parts.push({ g: m.geometry }); else if (n === "vcsatin" && m.geometry.getAttribute("color")) { const b = byColour(m.geometry); if (!b.glass) return; parts.push({ g: m.geometry, only: b.only.map((v) => (v === 1 ? 1 : 0)) }); } else return; tmp.setFromMatrixPosition(m.matrixWorld); });
    if (parts.length) windows(parts, tmp.clone());
  }
  let farMat: THREE.MeshStandardMaterial | undefined;
  /** a coarse tile or the land round it, one mesh with vertex colours: glass and water are known by their colour. Returns the material it needs */
  function far(m: THREE.Mesh, ids: Record<string, number[]>, land = false) {
    if (mids !== ids) { mids = ids; seen = new Map(); }
    if (!farMat) { farMat = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.78, envMapIntensity: 0.8, side: THREE.DoubleSide }); farMat.name = "vcol"; csm.setupMaterial(farMat); defs(farMat).NWIN = 1; }
    const { only, glass, water } = byColour(m.geometry), N = only.length; m.updateMatrixWorld(true); if (glass && !land) windows([{ g: m.geometry, only: only.map((v) => (v === 1 ? 1 : 0)) }], new THREE.Vector3().setFromMatrixPosition(m.matrixWorld));
    if (water) { let W = m.geometry.getAttribute("aNw") as THREE.BufferAttribute | undefined; if (!W) { W = new THREE.BufferAttribute(new Float32Array(N * 4), 4); m.geometry.setAttribute("aNw", W); m.geometry.setAttribute("aNs", new THREE.BufferAttribute(new Float32Array(N), 1)); } for (let i = 0; i < N; i++) if (only[i] === 2) W.setZ(i, -1); }
    return farMat;
  }

  // ---------- lamps that move ----------
  const mv = new Float32Array(96 * 26 * 4), mt = new THREE.DataTexture(mv, 96, 26, THREE.RGBAFormat, THREE.FloatType); U.uNm.value = mt;
  /** n lamps, six numbers each: x east, y north, z up, dirx, diry, type 0 car front 1 car rear 2 bicycle front 3 bicycle rear (movers.lights()) */
  function addMoving(l: { n: number; data: ArrayLike<number> }) {
    if (U.uNk.value.x <= 0 || !l.n) { U.uNmo.value.z = 0; return; } const x0 = Math.floor(camera.position.x / 8) * 8 - 96, z0 = Math.floor(camera.position.z / 8) * 8 - 96, D = l.data, cnt = new Uint8Array(576); mv.fill(0, 0, 96 * 24 * 4);
    for (let i = 0; i < Math.min(96, l.n); i++) { const j = i * 6, t = D[j + 5]!, R = t === 0 ? 30 : t === 2 ? 10 : t === 1 ? 4.5 : 2.2, dx = D[j + 3]!, dz = -D[j + 4]!, x = D[j]!, z = -D[j + 1]!, y = D[j + 2]!; mv.set([x, y, z, R], (24 * 96 + i) * 4); mv.set([dx, dz, t, 0], (25 * 96 + i) * 4);
      const cx = t % 2 ? x : x + dx * R * 0.5, cz = t % 2 ? z : z + dz * R * 0.5, r = t % 2 ? R : R * 0.56; for (let a = Math.max(0, Math.floor((cx - r - x0) / 8)); a <= Math.min(23, Math.floor((cx + r - x0) / 8)); a++) for (let b = Math.max(0, Math.floor((cz - r - z0) / 8)); b <= Math.min(23, Math.floor((cz + r - z0) / 8)); b++) { const m = cnt[b * 24 + a]!; if (m >= 8) continue; cnt[b * 24 + a] = m + 1; mv[(b * 96 + a + (m >> 2) * 24) * 4 + (m & 3)] = i + 1; } }
    U.uNmo.value.set(x0, z0, 1, 0); mt.needsUpdate = true;
  }

  // ---------- every frame ----------
  let fr = 0;
  function update(_dt: number, cam: THREE.Camera) { const c = cam as THREE.PerspectiveCamera, y = o.renderer.domElement.height || 1; px.value = 2 / ((c.projectionMatrix.elements[5] || 1) * y); Y.uNpx.value.set(px.value, 1 - ss(cam.position.y, 40, 160)); mist(); if (glow.value > 0 && fr++ % 5 === 0) setNear(); }
  /** the environment map is worth a new bake: always, but at most seven times a second while the clock runs */
  let last = 0, rush = false; const due = () => { const n = performance.now(); if (rush && n - last < 140) return false; last = n; return true; };
  return { k, sun, grading, light, ready, U, setSky, place, tile, far, addMoving, update, due, set running(v: boolean) { rush = v; }, get running() { return rush; }, get el() { return el0; }, moon };
}

/** time label, 昼/夜 and the running clock, next to the slider #sun. set(h) is called with 0-24; q: true while time is moving by itself */
export function dayClock(o: { get: () => number; set: (h: number, q: boolean) => void; el?: (h: number) => number }) {
  const sl = document.getElementById("sun") as HTMLInputElement, lab = sl.closest("label") as HTMLElement; sl.min = "0"; sl.max = "24"; sl.step = "0.05";
  const css = document.createElement("style"); css.textContent = `#clock{font-variant-numeric:tabular-nums;color:var(--ink);min-width:3.1em;text-align:right}#side .tm{flex:none;appearance:none;border:0;background:none;color:var(--dim);font:inherit;width:36px;height:36px;padding:0;border-radius:8px;cursor:pointer;display:grid;place-items:center}#side .tm:hover{color:var(--ink);background:#ffffff14}#side .tm[aria-pressed=true]{background:var(--ink);color:#1c1a17}#side .tm svg{width:14px;height:14px;fill:currentColor}#side .tms{display:flex;gap:2px;margin:0 -8px 0 -6px}@media(max-width:640px){#side label{gap:6px}#clock{min-width:2.9em}#side .tms{margin:0 -6px 0 0}}`; document.head.append(css);
  for (const n of [...lab.childNodes]) if (n !== sl) n.remove(); const out = document.createElement("output"); out.id = "clock"; out.htmlFor.add("sun"); lab.prepend(out);
  const box = document.createElement("div"); box.className = "tms"; const mk = (html: string, label: string) => { const b = document.createElement("button"); b.className = "tm"; b.innerHTML = html; b.setAttribute("aria-label", label); b.title = label; box.append(b); return b; };
  const PLAY = '<svg viewBox="0 0 14 14" aria-hidden="true"><path d="M3 1.5v11l9-5.5z"/></svg>', STOP = '<svg viewBox="0 0 14 14" aria-hidden="true"><path d="M2.5 2h3v10h-3zM8.5 2h3v10h-3z"/></svg>';
  const dn = mk("夜", "切换到夜晚"), run = mk(PLAY, "让时间流动"); lab.after(box);
  const norm = (h: number) => ((h % 24) + 24) % 24, byClock = (h: number) => h < 6 || h >= 18.6;
  function mark() { const h = norm(o.get()), m = Math.round(h * 60) % 1440, t = `${String(Math.floor(m / 60)).padStart(2, "0")}:${String(m % 60).padStart(2, "0")}`; out.textContent = t; sl.value = String(o.get() === 24 ? 24 : h); sl.setAttribute("aria-valuetext", t); const d = o.el ? o.el(h) < -2 : byClock(h), s = d ? "昼" : "夜"; if (dn.textContent !== s) { dn.textContent = s; const l = d ? "切换到白天" : "切换到夜晚"; dn.setAttribute("aria-label", l); dn.title = l; } }
  let raf = 0, going = false, prev = 0, shown = 0;
  const stop = () => { cancelAnimationFrame(raf); raf = 0; going = false; run.innerHTML = PLAY; run.setAttribute("aria-pressed", "false"); run.title = "让时间流动"; run.setAttribute("aria-label", run.title); };
  const put = (h: number, q: boolean) => { o.set(h, q); mark(); };
  dn.onclick = () => {
    stop(); const a = norm(o.get()), b = dn.textContent === "昼" ? 15.5 : 20.5, d = b - a;
    if (matchMedia("(prefers-reduced-motion: reduce)").matches) return put(b, false); const t0 = performance.now(), T = 2200, N = 60, cum = [0];
    // slower through dusk and dawn, where all the colour is
    for (let i = 0; i < N; i++) { const e = o.el ? o.el(norm(a + (d * (i + 0.5)) / N)) : 30; cum.push(cum[i]! + 1 + 5 * Math.exp(-(((e + 4) / 6) ** 2))); }
    const at = (e: number) => { const c = e * cum[N]!; let i = 0; while (i < N - 1 && cum[i + 1]! < c) i++; return a + (d * (i + (c - cum[i]!) / (cum[i + 1]! - cum[i]!))) / N; };
    const step = () => { const t = Math.min(1, (performance.now() - t0) / T), e = t < 0.5 ? 2 * t * t : 1 - (-2 * t + 2) ** 2 / 2; put(t === 1 ? b : norm(at(e)), t < 1); raf = t < 1 ? requestAnimationFrame(step) : 0; }; step();
  };
  run.onclick = () => {
    if (going) { stop(); put(norm(o.get()), false); return; } stop(); going = true; run.innerHTML = STOP; run.setAttribute("aria-pressed", "true"); run.title = "停住时间"; run.setAttribute("aria-label", run.title); prev = performance.now(); shown = 0; let h = norm(o.get());
    const step = () => { const n = performance.now(); h = norm(h + (Math.min(200, n - prev) / 1000) * 0.2); prev = n; if (n - shown > 45) { shown = n; put(h, true); } if (going) raf = requestAnimationFrame(step); }; step(); // 24 h in 120 s
  };
  sl.oninput = () => { stop(); const h = +sl.value; raf = requestAnimationFrame(() => put(h, false)); }; mark();
  return { mark, stop };
}
/** ?hour=20.5 or ?hour=20:30 */
export function wantedHour(d = 15.6) { const q = new URLSearchParams(location.search).get("hour"); if (!q) return d; const m = q.match(/^(\d{1,2})[:：](\d{2})$/), h = m ? +m[1]! + +m[2]! / 60 : +q; return Number.isFinite(h) && h >= 0 && h <= 24 ? h : d; }
