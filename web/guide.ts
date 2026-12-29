/** The visitor's guide: a label over each well-known sight, and the card with its history.
 *  Words, sources and places come from /public/c/guide.json (research/guide/build.ts makes it from the checked texts there).
 *  Whether a label is hidden by a wall or a tree is asked of the graphics card (occlusion query on one point per label), so nothing is read back and no ray is cast per frame. */
import * as THREE from "three";
import "./guide.css";

type Pic = { f: string; w: number; h: number; alt: string; cap: string; by: string; lic: string; u: string };
type Sight = {
  id: string; name: string; tag: string; years: string; people: string; body: string[]; look: string; region: number; pics: Pic[];
  timeline: { y: string; t: string; s: number[] }[]; inscriptions: { where: string; text: string; by?: string; note?: string; s: number[] }[]; sources: { t: string; p: string; u: string }[];
  tier: number; low?: number[]; top?: number[]; prop?: string; h?: number; out?: number; turn?: number; see?: string; view?: number[]; r?: number; foot?: number[][]; short?: string; lead?: boolean;
};
type Data = { regions: string[]; sights: Sight[] };
type View = [THREE.Vector3, THREE.Vector3, number];
type Opt = { scene: THREE.Scene; camera: THREE.PerspectiveCamera; dom: HTMLCanvasElement; props: Record<string, number[][]>; views: Record<string, View>; go: (name: string, view: View) => void; walls: () => THREE.Object3D[] };
type Mark = { d: Sight; low: THREE.Vector3; top: THREE.Vector3; at: THREE.Vector3; el: HTMLButtonElement; w: number; probe: THREE.Points; q: WebGLQuery | null; wait: boolean; drawn: boolean; seen: number; x: number; y: number; dist: number; near: number; state: "" | "dot" | "full" };

const V = (p: number[]) => new THREE.Vector3(p[0], p[2], -p[1]!); // Blender z-up -> three y-up
const RANGE = [[0, 0], [240, 2600], [130, 900], [62, 420]]; // metres a label of tier 1, 2, 3 is seen from: standing, flying
const esc = (s: string) => s.replace(/[&<>"]/g, (c) => `&#${c.charCodeAt(0)};`);
const safe = (u: string) => (/^https?:\/\//.test(u) ? esc(u) : "#");
const refs = (s: number[]) => (s.length ? `<sup>${s.map((n) => `<a href="#gs${n}" data-src="${n}" aria-label="来源 ${n}">${n}</a>`).join(" ")}</sup>` : "");
/** text with {1,3} marks -> html with small source numbers, which never begin a line */
const rich = (s: string) => esc(s).replace(/(.?[，。；：、！？”』」）]*)\{([\d,\s]+)\}([，。；：、！？”』」）]*)/gu, (_a, w: string, n: string, p: string) => `<span style="white-space:nowrap"${/[，。；：、！？]$/.test(w + p) ? ' class="stop"' : ""}>${w}${p}${refs(n.split(",").map(Number))}</span>`);

export function guide(o: Opt) {
  const gl = o.dom.getContext("webgl2") as WebGL2RenderingContext, layer = document.createElement("div"), bar = document.createElement("div"), panel = document.createElement("section"), body = document.body;
  layer.id = "sights"; layer.setAttribute("role", "group"); layer.setAttribute("aria-label", "景点标签"); bar.id = "gbar"; panel.id = "guide"; panel.hidden = true; panel.setAttribute("aria-label", "景点讲解");
  o.dom.after(layer); body.append(bar, panel);
  let data: Data = { regions: [], sights: [] }, marks: Mark[] = [], open: Sight | "list" | null = null, back: HTMLElement | null = null, n = 0, labels = true, boxes: DOMRect[] = [];
  try { labels = localStorage.getItem("guide.labels") !== "off"; } catch { /* private window */ }

  // ---------- the two buttons: all sights, labels on or off ----------
  const all = document.createElement("button"), sw = document.createElement("button"); all.textContent = "景点讲解"; sw.textContent = "标签"; bar.append(all, sw);
  const flags = () => { all.setAttribute("aria-expanded", String(open !== null)); sw.setAttribute("aria-pressed", String(labels)); sw.setAttribute("aria-label", "显示景点标签"); sw.title = labels ? "隐藏景点标签" : "显示景点标签"; layer.classList.toggle("off", !labels); };
  all.onclick = (e) => { if (open) close(); else show("list", e.detail === 0); if (e.detail) all.blur(); };
  sw.onclick = (e) => { labels = !labels; try { localStorage.setItem("guide.labels", labels ? "on" : "off"); } catch { /* private window */ } flags(); if (e.detail) sw.blur(); };
  const seat = () => bar.style.setProperty("--gx", `${Math.round(document.querySelector("h1")!.getBoundingClientRect().right + 18)}px`); seat(); addEventListener("resize", seat); void document.fonts?.ready.then(seat); flags();

  // ---------- the card ----------
  const btn = (c: string, t: string, f: (e: MouseEvent) => void, label = "") => { const b = document.createElement("button"); b.className = c; b.textContent = t; if (label) b.setAttribute("aria-label", label); b.onclick = f; return b; };
  const head = document.createElement("header"), where = document.createElement("span"), text = document.createElement("div"), feet = document.createElement("footer"); text.id = "gtext"; text.tabIndex = -1;
  const list = btn("", "全部", (e) => show("list", e.detail === 0), "全部景点"), grow = btn("grow", "展开", () => { grow.textContent = panel.classList.toggle("tall") ? "收起" : "展开"; });
  head.append(where, grow, list, btn("", "关闭", () => close())); const prev = btn("step", "", (e) => step(-1, e)), there = btn("there", "去这里", (e) => { if (open && open !== "list") visit(open); if (e.detail) there.blur(); }), next = btn("step", "", (e) => step(1, e)); feet.append(prev, there, next); panel.append(head, text, feet);
  const beside = (k: number) => { const L = data.sights, i = L.indexOf(open as Sight); return L[(i + k + L.length) % L.length]!; };
  const step = (k: number, e: MouseEvent) => { if (open && open !== "list") show(beside(k), e.detail === 0); };

  function card(d: Sight) {
    const L = data.sights, ins = (q: Sight["inscriptions"][number]) => {
      const lines = q.text.split("\n"), long = Math.max(...lines.map((l) => l.length)), han = /[\u4e00-\u9fff]/.test(q.text) && !/[A-Za-z]{2}/.test(q.text), up = han && long <= 24 && lines.length <= 6;
      return `<figure class="ins${up ? (long <= 7 ? " up short" : long > 12 && !q.text.includes("\n") ? " up fold" : " up") : long > 24 ? " long" : ""}"><blockquote>${esc(q.text)}</blockquote><figcaption>${[q.where, q.by].filter(Boolean).map((s) => esc(s!)).join("，")}${refs(q.s)}${q.note ? `<br>${rich(q.note)}` : ""}</figcaption></figure>`;
    };
    where.textContent = `${data.regions[d.region]}　${L.indexOf(d) + 1} / ${L.length}`; list.hidden = false; feet.hidden = false; feet.style.display = ""; prev.textContent = `‹ ${beside(-1).short ?? beside(-1).name}`; next.textContent = `${beside(1).short ?? beside(1).name} ›`; prev.setAttribute("aria-label", `上一处：${beside(-1).name}`); next.setAttribute("aria-label", `下一处：${beside(1).name}`);
    text.innerHTML = `<h2>${esc(d.name)}</h2><p class="tag">${esc(d.tag)}</p>${d.years || d.people ? `<dl>${d.years ? `<dt>年代</dt><dd>${esc(d.years)}</dd>` : ""}${d.people ? `<dt>人物</dt><dd>${esc(d.people)}</dd>` : ""}</dl>` : ""}`
      + d.pics.slice(0, 1).map(pic).join("") + `<div class="t">${d.body.map((p) => `<p>${rich(p)}</p>`).join("")}</div>${d.look ? `<div class="look"><h3>看这里</h3><p>${rich(d.look)}</p></div>` : ""}`
      + (d.inscriptions.length ? `<h3>题刻</h3><div class="inss">${d.inscriptions.map(ins).join("")}</div>` : "") + (d.timeline.length ? `<h3>年表</h3><ol class="line">${d.timeline.map((q) => `<li><b>${esc(q.y)}</b>${rich(q.t)}${refs(q.s)}</li>`).join("")}</ol>` : "") + d.pics.slice(1).map(pic).join("")
      + `<details id="gsrc"><summary>资料来源 ${d.sources.length} 种</summary><ol>${d.sources.map((q, i) => `<li id="gs${i + 1}"><a href="${safe(q.u)}" target="_blank" rel="noopener noreferrer">${esc(q.t)}</a><small>${esc(q.p)}</small></li>`).join("")}</ol></details>`;
  }
  const pic = (p: Pic) => `<figure class="ph${p.h > p.w ? " tall" : ""}"><img src="/public/c/guide/${esc(p.f)}" width="${p.w}" height="${p.h}" alt="${esc(p.alt)}" loading="lazy" decoding="async"><figcaption>${esc(p.cap)}　<a href="${safe(p.u)}" target="_blank" rel="noopener noreferrer">${esc(p.by)}，${esc(p.lic === "Public domain" ? "公有领域" : p.lic)}</a></figcaption></figure>`;
  function index(from?: Sight) {
    where.textContent = `全部景点　${data.sights.length} 处`; list.hidden = true; feet.style.display = "none";
    text.innerHTML = data.regions.map((r, i) => `<h3${i ? "" : ' class="top"'}>${esc(r)}</h3><ul class="all">${data.sights.filter((d) => d.region === i).map((d) => `<li><button data-id="${esc(d.id)}"${d === from ? ' aria-current="true"' : ""}><b>${esc(d.name)}<span>${esc((d.years.match(/\d{4}/) ?? [""])[0])}</span></b><small>${esc(d.tag)}</small></button></li>`).join("")}</ul>`).join("");
  }
  /** `focus`: opened from the keyboard, so the keyboard goes on inside the card */
  function show(d: Sight | "list", focus = false) {
    const was = open; if (!was) back = document.activeElement as HTMLElement; open = d; if (d === "list") index(was && was !== "list" ? was : undefined); else card(d);
    panel.hidden = false; body.classList.add("guiding"); text.scrollTop = 0; if (d === "list") text.querySelector("[aria-current]")?.scrollIntoView({ block: "center" }); for (const m of marks) m.el.setAttribute("aria-current", String(m.d === d)); flags(); measure(); n = 0; if (focus) text.focus();
  }
  function close() { if (!open) return; const inside = panel.contains(document.activeElement); open = null; panel.hidden = true; body.classList.remove("guiding"); for (const m of marks) m.el.setAttribute("aria-current", "false"); flags(); measure(); if (inside) (back?.isConnected && back !== body ? back : o.dom).focus(); }
  text.addEventListener("click", (e) => {
    const t = e.target as HTMLElement, id = t.closest<HTMLElement>("[data-id]")?.dataset.id, s = t.closest<HTMLElement>("[data-src]")?.dataset.src;
    if (id) { const d = data.sights.find((q) => q.id === id)!; show(d, e.detail === 0); visit(d); } else if (s) { e.preventDefault(); const D = text.querySelector("details")!, li = text.querySelector(`#gs${s}`)!; D.open = true; for (const q of D.querySelectorAll(".hit")) q.classList.remove("hit"); li.classList.add("hit"); li.scrollIntoView({ block: "center", behavior: matchMedia("(prefers-reduced-motion: reduce)").matches ? "auto" : "smooth" }); }
  });
  // before the player's own keys (web/play.ts), which take everything while one is walking
  window.addEventListener("keydown", (e) => {
    if (!open || e.metaKey || e.ctrlKey || e.altKey || body.classList.contains("indoors")) return;
    if (e.key === "Escape") { close(); e.preventDefault(); e.stopImmediatePropagation(); } else if (panel.contains(document.activeElement) && /^(Arrow.*|Page.*|Home|End| |Enter)$/.test(e.key)) e.stopImmediatePropagation();
  }, true);

  // ---------- places ----------
  function put(d: Sight): [THREE.Vector3, THREE.Vector3, View | undefined] {
    const row = d.prop ? o.props[d.prop]?.[0] : undefined, see = d.see ? o.views[d.see] : undefined; let view: View | undefined = see ?? (d.view ? [V(d.view), V(d.view.slice(3)), d.view[6]!] : undefined);
    if (row) { const [x, y, z, r] = row as [number, number, number, number], h = d.h ?? 3, p = V([x, y, z + h]); if (!view) { const a = ((r + (d.turn ?? 0)) * Math.PI) / 180, D = d.out ?? 9; view = [V([x + Math.sin(a) * D, y - Math.cos(a) * D, Math.max(0, z) + 1.65]), V([x, y, z + h * 0.45]), 52]; } return [p, p.clone(), view]; }
    return [V(d.low!), V(d.top ?? d.low!), view];
  }
  /** goes there; with the card open the gaze is turned a little, so that the sight stands in the part of the picture the card leaves free */
  function visit(d: Sight) {
    const v = put(d)[2]; if (!v) return; const [p, q, f] = v, look = q.clone().sub(p), r = panel.getBoundingClientRect(), W = innerWidth, H = innerHeight, k = document.querySelector("#skate")?.getBoundingClientRect(), keys = k && k.height > 90 && k.right < W * 0.4 ? k.right : 0; // the player's list of keys, top left
    if (open && r.width) { const t = Math.tan(THREE.MathUtils.degToRad((W < H ? Math.min(82, f * 1.45) : f) / 2)); if (r.width < W * 0.7) look.applyAxisAngle(new THREE.Vector3(0, 1, 0), -Math.atan(((W - r.left - keys) / W) * t * (W / H))); else look.applyAxisAngle(new THREE.Vector3(-look.z, 0, look.x).normalize(), -Math.atan((1 - Math.max(r.top, H * 0.42) / H) * t * 0.75)); }
    o.go(d.see ?? d.name, [p, p.clone().add(look), f]);
  }
  /** one invisible point per label; the card counts whether any of it passes the depth test */
  const dotG = new THREE.BufferGeometry().setAttribute("position", new THREE.Float32BufferAttribute([0, 0, 0], 3)), dotM = new THREE.PointsMaterial({ size: 9, sizeAttenuation: false, colorWrite: false, depthWrite: false, transparent: true, fog: false });
  function mark(d: Sight): Mark | null {
    if (!d.low && !o.props[d.prop ?? ""]?.length) { console.warn("guide: no place for", d.id); return null; }
    const [low, top] = put(d), el = document.createElement("button"), probe = new THREE.Points(dotG, dotM); el.className = "sight"; el.innerHTML = `<i></i><u></u><b>${esc(d.short ?? d.name)}</b>`; el.setAttribute("aria-label", `${d.name}，打开讲解`); el.onclick = (e) => { show(d, e.detail === 0); if (e.detail) o.dom.focus(); }; layer.append(el);
    const m: Mark = { d, low, top, at: low.clone(), el, w: 0, probe, q: gl.createQuery(), wait: false, drawn: false, seen: 0, x: 0, y: 0, dist: 0, near: 0, state: "" };
    probe.renderOrder = 9; probe.userData.leaf = true; probe.visible = false; let on = false;
    probe.onBeforeRender = () => { if (!m.wait && m.q) { gl.beginQuery(gl.ANY_SAMPLES_PASSED, m.q); on = true; } }; probe.onAfterRender = () => { if (on) { gl.endQuery(gl.ANY_SAMPLES_PASSED); on = false; m.wait = m.drawn = true; } }; o.scene.add(probe); return m;
  }
  const measure = () => { boxes = [...document.querySelectorAll("#side,#season,#nav,#gbar,#guide,#skate,#enter button,h1")].map((q) => q.getBoundingClientRect()).filter((r) => r.width > 0); };

  // ---------- every frame ----------
  const v4 = new THREE.Vector4(), m4 = new THREE.Matrix4();
  /** Close to a tall gate or hall its label would be above the screen: slide it down the same upright until it is back in view, but not below head height. Its probe then looks from 6 m nearer, in front of the wall. */
  function sink(m: Mark, lid: number) {
    const c = o.camera, e = m4.multiplyMatrices(c.projectionMatrix, c.matrixWorldInverse).elements; v4.set(m.at.x, m.at.y, m.at.z, 1).applyMatrix4(m4); const t = (lid * v4.w - v4.y) / (e[5]! - lid * e[7]!);
    if (!(t < 0) || m.at.y + t < 2.2) return 0; m.at.y += t; v.copy(m.at).project(c); return 6;
  }
  const v = new THREE.Vector3(), used: number[][] = [], order: Mark[] = [];
  function update(dt: number) {
    if (!labels || !marks.length) { for (const m of marks) m.probe.visible = false; return; }
    const c = o.camera, W = innerWidth, H = innerHeight, air = THREE.MathUtils.smoothstep(c.position.y, 9, 34), lid = 1 - (2 * (W < 641 ? 206 : 131)) / H;
    for (const m of marks) {
      m.at.lerpVectors(m.low, m.top, air); m.dist = m.at.distanceTo(c.position); const R = RANGE[m.d.tier]!; m.near = m.dist / THREE.MathUtils.lerp(R[0]!, R[1]!, air); v.copy(m.at).project(c); const pull = v.z < 1 && v.y > lid && m.dist < 75 ? sink(m, lid) : 0; const front = v.z < 1 && Math.abs(v.x) < 1.05 && Math.abs(v.y) < 1.05, inR = front && m.near < 1;
      if (m.wait && gl.getQueryParameter(m.q!, gl.QUERY_RESULT_AVAILABLE)) { m.wait = false; m.seen = THREE.MathUtils.clamp(m.seen + (gl.getQueryParameter(m.q!, gl.QUERY_RESULT) ? 1 : -1) * dt * 5, 0, 1); }
      if (m.dist < (m.d === open ? 60 : m.d.prop ? 13 : 0)) m.seen = 1; // in front of a statue, and at the sight being read about, the label stays, whatever branch hangs before it
      if (!inR) m.seen = 0; m.probe.visible = inR; if (inR) { m.probe.position.copy(m.at); if (pull) m.probe.position.lerp(c.position, Math.min(0.5, pull / m.dist)); m.probe.updateMatrixWorld(); m.x = (v.x + 1) * 0.5 * W; m.y = (1 - v.y) * 0.5 * H; }
      if (m.state || inR) { if (inR) m.el.style.transform = `translate3d(${m.x.toFixed(1)}px,${m.y.toFixed(1)}px,0)`; }
    }
    if (n++ % 8) return; if (n % 48 === 1) measure();
    // who gets room for the name: near and important first, those already shown keep their place
    order.length = used.length = 0; for (const r of boxes) used.push([r.left - 6, r.top - 6, r.right + 6, r.bottom + 6]);
    for (const m of marks) if (m.near < 1 && m.probe.visible && (m.state ? m.seen > 0.25 : m.seen > 0.7)) order.push(m); else set(m, "");
    const rank = (m: Mark) => m.near + (m.d.tier - 1) * 0.12 - (m.d.lead ? 0.2 : 0) - (m.state === "full" ? 0.12 : 0) - (m.d === open ? 9 : 0); order.sort((a, b) => rank(a) - rank(b)); let full = 0; const most = W < 700 ? 6 : 14;
    for (const m of order) {
      m.w ||= (m.el.lastElementChild as HTMLElement).offsetWidth; const a = m.w / 2 + 5, tag = [m.x - a, m.y - 56, m.x + a, m.y + 7], dot = [m.x - 13, m.y - 13, m.x + 13, m.y + 13], free = (b: number[]) => !used.some((q) => b[0]! < q[2]! && b[2]! > q[0]! && b[1]! < q[3]! && b[3]! > q[1]!);
      if (full < most && m.y > 58 && free(tag)) { used.push(tag); full++; set(m, "full"); } else if (free(dot)) { used.push(dot); set(m, "dot"); } else set(m, ""); m.el.style.setProperty("--a", (1 - 0.55 * THREE.MathUtils.smoothstep(m.near, 0.7, 1)).toFixed(2));
    }
  }
  const set = (m: Mark, s: Mark["state"]) => { if (m.state === s) return; m.state = s; m.el.className = s ? `sight ${s}` : "sight"; };

  // ---------- a click on the building or statue itself ----------
  let down: { x: number; y: number; t: number } | null = null; const ray = new THREE.Raycaster(), p2 = new THREE.Vector2();
  o.dom.addEventListener("pointerdown", (e) => { down = e.isPrimary && e.button === 0 ? { x: e.clientX, y: e.clientY, t: e.timeStamp } : null; });
  o.dom.addEventListener("pointerup", (e) => { const d = down; down = null; if (!d || !labels || body.classList.contains("indoors") || e.timeStamp - d.t > 350 || Math.hypot(e.clientX - d.x, e.clientY - d.y) > 5) return; const s = hit(e.clientX, e.clientY); if (s) show(s); });
  const within = (p: number[][], x: number, y: number) => { let c = false; for (let i = 0, j = p.length - 1; i < p.length; j = i++) { const a = p[i]!, b = p[j]!; if (a[1]! > y !== b[1]! > y && x < ((b[0]! - a[0]!) * (y - a[1]!)) / (b[1]! - a[1]!) + a[0]!) c = !c; } return c; };
  function hit(x: number, y: number): Sight | undefined {
    ray.setFromCamera(p2.set((x / innerWidth) * 2 - 1, 1 - (y / innerHeight) * 2), o.camera); ray.far = o.camera.position.y > 20 ? 1200 : 190; const h = ray.intersectObjects(o.walls(), true)[0], far = h?.distance ?? ray.far; let best: Sight | undefined, bd = far + 2.5;
    for (const m of marks) if (m.d.prop || m.d.r) { const r = m.d.r ?? Math.min(2.2, (m.d.h ?? 3) * 0.5), c = m.low.clone(); c.y -= (m.d.h ?? c.y) * 0.5; const t = c.clone().sub(ray.ray.origin).dot(ray.ray.direction); if (t > 0 && t < bd && ray.ray.distanceToPoint(c) < r) { bd = t; best = m.d; } }
    return best ?? (h ? marks.find((m) => m.d.foot && h.point.y > 0.4 && (within(m.d.foot, h.point.x, -h.point.z) || within(m.d.foot, h.point.x + ray.ray.direction.x * 1.5, -h.point.z - ray.ray.direction.z * 1.5)))?.d : undefined);
  }
  new MutationObserver(() => { if (body.classList.contains("indoors")) close(); }).observe(body, { attributeFilter: ["class"] });
  addEventListener("resize", () => { measure(); n = 0; });

  const ready = fetch("/public/c/guide.json").then((r) => { if (!r.ok) throw new Error(`guide.json ${r.status}`); return r.json() as Promise<Data>; }).then((d) => { data = d; marks = d.sights.map(mark).filter((m) => m !== null); measure(); }).catch((e) => { console.error(e); bar.hidden = true; });
  const api = { update, show: (id: string) => { const d = data.sights.find((q) => q.id === id); if (d) show(d); }, visit: (id: string) => { const d = data.sights.find((q) => q.id === id); if (d) visit(d); }, close, ready, marks: () => marks, hit }; Object.assign(window, { tour: api }); return api;
}
