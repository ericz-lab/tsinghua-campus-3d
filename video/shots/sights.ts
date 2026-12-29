import { SHOTS, fly } from "./cap.ts";
/** The page draws flakes only within 10 m.  For the two snow sights a second, deeper layer (6-34 m) hangs on the page's own snow; it shows only while one of these shots is aimed. */
const w = window as any;
export function deepSnow() {
  const q = w.scene.getObjectByName("snowfall"); if (!q || q.children.length) return; const T = w.THREE, B = 64, n = 90000, p = new Float32Array(n * 3); let s = 7; for (let i = 0; i < n * 3; i++) p[i] = ((s = (s * 48271) % 2147483647) / 2147483647) * B;
  const g = new T.BufferGeometry(); g.setAttribute("position", new T.BufferAttribute(p, 3));
  const m = new T.ShaderMaterial({ transparent: true, depthWrite: false, uniforms: { uSt: q.material.uniforms.uSt, uSfl: q.material.uniforms.uSfl, uOn: { value: 0 } }, vertexShader: `uniform float uSt;varying float vA;void main(){const float B=${B}.;vec3 p=position;p.y-=uSt*(1.0+.5*fract(position.x*7.));p.x+=uSt*.35+.4*sin(uSt*.8+position.z*3.);p.z+=.3*cos(uSt*.7+position.x*3.);p=mod(p-cameraPosition+B*.5,B)-B*.5+cameraPosition;vec4 q=viewMatrix*vec4(p,1.);gl_Position=projectionMatrix*q;float d=length(q.xyz);gl_PointSize=clamp(60.*(.6+fract(position.z*5.))/-q.z,1.8,10.);vA=smoothstep(5.,9.,d)*smoothstep(31.,20.,d);}`, fragmentShader: "varying float vA;uniform float uSfl,uOn;void main(){float r=length(gl_PointCoord-.5);gl_FragColor=vec4(vec3(uSfl),uOn*vA*.8*smoothstep(.5,.2,r));}" });
  const o = new T.Points(g, m); o.name = "snowfall_deep"; o.frustumCulled = false; o.userData.leaf = true; o.renderOrder = 5; o.onBeforeRender = () => { m.uniforms.uOn.value = w.__deep ? 1 : 0; m.uniformsNeedUpdate = true; }; o.onAfterRender = () => { w.__deep = false; }; q.add(o);
}
export const snowy = (f: ReturnType<typeof fly>) => (t: number) => { w.__deep = true; return f(t); };

SHOTS.snow_gate = { len: 6, season: "wi", snow: true, hour: 11, start: deepSnow, cam: snowy(fly([[0, [3.6, -326.6, 1.7], [0.7, -304, 4.5]], [6, [1.2, -318.8, 2.8], [0.4, -304, 4.9]]], 0, 50)) };
SHOTS.snow_pond = { len: 6, season: "wi", snow: true, hour: 15.6, start: deepSnow, cam: snowy(fly([[0, [-134, -26, 1.0], [-125, -58, 3.6]], [6, [-128, -39, 2.4], [-123.6, -58, 3.3]]], 0, 46)) };
SHOTS.sp_pond = { len: 6, season: "sp", hour: 15, cam: fly([[0, [-108.4, -10.3, 1.7], [-130, -58, 4.2]], [3, [-111.2, -17.4, 1.6], [-126.2, -58, 3.8]], [6, [-114, -24.5, 2.3], [-122.5, -58, 3.4]]], 0, 46) };
SHOTS.sp_library = { len: 6, season: "sp", hour: 15.5, cam: fly([[0, [53, 78, 1.6], [64, 113, 6.6]], [6, [51, 91.5, 5], [66, 113, 7.2]]], 0, 52) };
SHOTS.sp_sundial = { len: 6, season: "sp", hour: 15.5, cam: fly([[0, [17, -194.6, 2.3], [11.3, -170, 2.3]], [6, [5, -191.4, 2.9], [13.4, -170, 2.0]]], 0, 43) };
SHOTS.su_main = { len: 6, season: "su", hour: 14, far: 600, near: 1, cam: fly([[0, [690.6, -392, 9], [690.6, -235, 23]], [6, [690.6, -362, 36], [690.6, -235, 21]]], 0, 46) };
SHOTS.su_theatre = { len: 6, season: "su", hour: 16.5, far: 400, cam: fly([[0, [357, -284, 3], [424, -240, 9.5]], [6, [371, -254, 7], [427, -238, 10]]], 0, 52) };
SHOTS.su_canteen = { len: 6, season: "su", hour: 14.5, cam: fly([[0, [338, 843, 5], [361, 876, 11]], [3, [350.5, 838, 10.5], [361, 876, 11.5]], [6, [364, 836, 15.6], [361, 876, 12]]], 0, 54) };
SHOTS.au_hall = { len: 6, season: "au", hour: 15.2, cam: fly([[0, [35.5, -186.5, 1.8], [57, -158, 6]], [6, [42.6, -178, 4.8], [58.5, -158, 6.9]]], 0, 52) };
SHOTS.au_science = { len: 6, season: "au", hour: 13, far: 500, near: 1, fog: 3, cam: fly([[0, [-421, 236, 11], [-423, 165, 6]], [6, [-421, 230, 34], [-423, 184, 2]]], 0, 50) };
SHOTS.au_yifu = { len: 6, season: "au", hour: 10.5, cam: fly([[0, [-3, 151, 2.4], [-44, 144, 7]], [6, [-15, 145.5, 7], [-50, 143, 8]]], 0, 50) };
