/** The long flight, the circle through the seasons, the evening. */
import { type Cam, SHOTS, ease, fly, mix, spline } from "./cap.ts";
import { deepSnow, snowy } from "./sights.ts";
const w = window as any, { THREE, scene } = w;

// ---------- a few clouds for the first seconds: the camera sinks through them ----------
let puffs: any = null;
function clouds() {
  if (puffs) return puffs; const g = new THREE.PlaneGeometry(1, 1).rotateX(-Math.PI / 2), m = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, side: THREE.DoubleSide, uniforms: { uA: { value: 1 }, uT: { value: 0 } },
    vertexShader: "varying vec2 q;varying float k;varying float c;void main(){c=smoothstep(8.,150.,abs(cameraPosition.y-instanceMatrix[3].y));q=uv*2.-1.;vec4 p=instanceMatrix*vec4(position,1.);k=instanceMatrix[3].x*.013+instanceMatrix[3].z*.007;vec4 v=viewMatrix*p;gl_Position=projectionMatrix*v;}",
    fragmentShader: `varying vec2 q;varying float k;varying float c;uniform float uA,uT;float h(vec2 p){p=fract(p*vec2(123.34,456.21));p+=dot(p,p+45.32);return fract(p.x*p.y);}float n(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x),f.y);}float f(vec2 p){float s=0.,a=.5;for(int i=0;i<6;i++){s+=a*n(p);p=p*2.07+3.1;a*=.5;}return s;}
void main(){vec2 p=q*2.2+k+uT*.03;float d=f(p+.8*f(p*1.7+uT*.02)),e=1.-smoothstep(.25,1.,length(q));float a=smoothstep(.34,.80,d*(.45+.75*e))*e;gl_FragColor=vec4(mix(vec3(1.0,1.12,1.3),vec3(1.62,1.70,1.80),smoothstep(.35,.75,d)),a*c*uA*.9);}` });
  puffs = new THREE.InstancedMesh(g, m, 100); const M = new THREE.Matrix4(), Q = new THREE.Quaternion(), up = new THREE.Vector3(0, 1, 0); let s = 4; const r = () => (s = (s * 48271) % 2147483647) / 2147483647; let i = 0;
  const add = (x: number, y: number, z: number, a: number) => { if (i < 100) puffs.setMatrixAt(i++, M.compose(new THREE.Vector3(x, z, -y), Q.setFromAxisAngle(up, r() * 6.3), new THREE.Vector3(a, 1, a * (0.6 + 0.3 * r())))); };
  // round the edge of the campus, where the model ends, and a few thin ones in the way down
  for (let k = 0; k < 78; k++) { const a = (k / 78) * 6.283 + r() * 0.1, R = 1.02 + 0.42 * r(); add(130 + Math.cos(a) * 1180 * R, 60 + Math.sin(a) * 1180 * R, 200 + 280 * r(), 560 + 460 * r()); }
  add(-150, -900, 1010, 620); add(620, -760, 930, 560); add(300, -1180, 760, 420); add(-60, -520, 700, 380); add(560, -300, 620, 330);
  puffs.count = i; puffs.frustumCulled = false; puffs.userData.leaf = true; puffs.renderOrder = 9; scene.add(puffs); return puffs;
}
const sky = (a: number, t: number) => { const c = clouds(); c.visible = a > 0.01; c.material.uniforms.uA.value = a; c.material.uniforms.uT.value = t; };

// ---------- one flight, 42.5 s; the gate is passed at 32.5 ----------
const way = fly([
  [0, [150, -1500, 1480], [175, -90, 0], 36], [4, [225, -1290, 1090], [235, -200, 0], 38], [7.5, [316, -990, 480], [300, -430, 0], 43], [10, [352, -800, 118], [326, -540, 6], 50],
  [12.3, [341, -657, 17], [317, -480, 8], 58], [14, [330.5, -588, 7.5], [313, -430, 8], 62], [17, [315.3, -470, 6], [305, -310, 8], 63], [19, [308.6, -372, 6], [304, -290, 7], 62], [20.1, [305.8, -331, 5.8], [299, -298, 6.5], 62], [20.8, [304, -311.5, 5.3], [290, -284, 6], 62], [21.4, [301, -304.6, 5.1], [256, -299.5, 6], 62], [22.1, [287, -303.2, 5.2], [222, -303.6, 6], 62],
  [23.2, [255, -303.6, 5.5], [180, -303.6, 6.5], 62], [24.9, [192, -303.6, 5.5], [115, -303.8, 8], 61], [26.2, [136, -303.8, 9], [60, -306, 9], 58], [27.4, [87, -306, 18], [18, -308, 7], 56], [28.5, [52, -319, 21], [2, -304, 5], 54], [29.6, [24, -339, 17.5], [0.3, -304, 4.5], 54], [30.7, [5, -344, 9], [0.4, -302, 4.6], 55], [31.6, [0.9, -328, 4.5], [0.5, -288, 4.6], 58], [32.5, [0.5, -304, 3.2], [0.8, -260, 4.2], 62],
  [34, [-1.5, -277, 3.4], [2, -200, 5], 60], [35.6, [1.5, -236, 5], [4, -120, 6], 56], [37.4, [3.4, -176, 5.2], [3, -40, 9], 54], [39.2, [3, -112, 5.5], [2.5, -8, 13], 52], [40.8, [2.6, -68, 18], [2, 0, 17], 52], [42.5, [2, -42, 52], [1.5, 22, 14], 52],
], 0.3);
const high = (t: number) => way(t).p[2]!;
SHOTS.flight = { len: 42.5, hour: 16.2, cam: (t) => { const c = way(t); return { ...c, roll: c.roll! * ease(high(t), 60, 25) }; }, near: (t) => (high(t) > 60 ? 4 : 0.15), far: (t) => 260 + 3000 * ease(high(t), 60, 1300), fog: (t) => mix(1, 0.35, ease(high(t), 100, 700)), expo: (t) => mix(1.05, 1.32, ease(high(t), 60, 700)), frame: (t) => sky(1 - ease(high(t), 520, 260), t) };

// ---------- one circle over the old campus, flown once per season; each part begins 0.75 s early and ends 0.75 s late for the change ----------
const C = [12, -85], circle = (t: number): Cam => { const k = t / 25, a = ((222 - 88 * k) * Math.PI) / 180, R = 330 - 115 * k, h = 172 - 78 * k; return { p: [C[0]! + Math.sin(a) * R, C[1]! + Math.cos(a) * R, h], l: [C[0]! + 4, C[1]! - 4 + 6 * k, 0], fov: 42 }; };
const turn = (from: number, to: number) => { const a = Math.max(0, from - 0.75); return { len: to + 0.75 - a, cam: (t: number) => circle(a + t), near: 2, far: 800 }; };
SHOTS.turn_su = { ...turn(0, 5), hour: 16.4, fog: 1.6, expo: 1.18 };
SHOTS.turn_au = { ...turn(5, 10), season: "au", hour: 14.9, fog: 2.2, expo: 1.1 };
SHOTS.turn_wi = { ...turn(10, 15), start: deepSnow, cam: snowy(turn(10, 15).cam), season: "wi", hour: 14, snow: true, fog: 0.6, expo: 1.12 };
SHOTS.turn_sp = { ...turn(20, 25), season: "sp", hour: 15.8, fog: 1.5, expo: 1.14 };

// ---------- evening ----------
SHOTS.dusk = { len: 10.5, season: "su", hour: (t) => 19.45 + 0.09 * t, near: 0.5, far: 400, cam: fly([[0, [3, -92, 9], [2, 0, 11], 50], [5.2, [4, -165, 32], [3, -20, 8], 50], [10.5, [8, -330, 110], [6, 10, 0], 50]]) };
