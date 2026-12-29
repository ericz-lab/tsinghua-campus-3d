window.T5 = {
  key(q, down = true) { const L = { shift: 'ShiftLeft' }; window.dispatchEvent(new KeyboardEvent(down ? 'keydown' : 'keyup', { code: L[q] ?? (q === ' ' ? 'Space' : /^\d$/.test(q) ? 'Digit' + q : 'Key' + q.toUpperCase()), key: q, bubbles: true })); },
  run(s) { for (let i = 0; i < Math.round(s * 60); i++) skate.update(1 / 60); },
  off() { for (const q of ['w', 'a', 's', 'd', 'shift']) this.key(q, false); },
  async sheet(shots, w = 320, h = 300, cols = 4, crop = 0.62) {
    const c = document.createElement('canvas'); c.width = w * cols; c.height = h * Math.ceil(shots.length / cols); const g = c.getContext('2d'); g.font = '15px sans-serif'; const log = [];
    for (let i = 0; i < shots.length; i++) { const label = await shots[i](); tick(); const s = renderer.domElement, H = s.height * crop, W = H * w / h; g.drawImage(s, (s.width - W) / 2, (s.height - H) / 2 + s.height * 0.02, W, H, (i % cols) * w, Math.floor(i / cols) * h, w, h); g.fillStyle = '#ff0'; g.fillText(label, (i % cols) * w + 6, Math.floor(i / cols) * h + 18); log.push(label); }
    document.getElementById('t5')?.remove(); c.id = 't5'; c.style.cssText = 'position:fixed;left:0;top:0;z-index:99;width:100vw'; document.body.append(c); return log;
  },
  /** tricks of a mode: [key, seconds, label?] ; air when the key is an air key */
  async tricks(mode, list, speed, look, d, opt = {}) {
    const L = list.map(([q, t, face]) => async () => { this.off(); if (skate.mode !== mode) await skate.ride(mode); go(opt.at ?? '大礼堂', true); this.run(0.3); if (speed) { this.key('w'); if (speed > 1) this.key('shift'); this.run(opt.up ?? 2); this.off(); } if (q) skate.press(q); this.run(Math.max(0, t - 0.25)); skate.debug.look(face ?? look, opt.e ?? -0.05, d); this.run(0.25); return `${q ?? ''} ${skate.debug.state().trick || skate.debug.state().state} ${t}s`; });
    return this.sheet(L, opt.w, opt.h, opt.cols, opt.crop);
  },
  async init(at = '大礼堂') { renderer.setAnimationLoop(null); go(at, true); await onWay('foot'); if (!skate.full) skate.press('v'); for (let i = 0; i < 40; i++) { tick(); await new Promise((r) => setTimeout(r, 60)); } return skate.debug.state(); }
};
/** near movers in a row: finds agents of the wanted names and looks at them */
T5.meet = async (names, d, w = 300, h = 300, cols = 4, side = 2.4, up = 1.15, crop = .9) => { const L = names.map((n) => async () => { const A = mv.names, g = mv.agents.find((q) => A[q.a] === n); if (!g) return n + ' none'; const e = Math.atan2(g.dx, -g.dy) + side, look = new THREE.Vector3(g.x, g.z + up, -g.y); camera.position.set(g.x + Math.sin(e + Math.PI) * 0 + (g.dx * Math.cos(side) - g.dy * Math.sin(side)) * -d, g.z + up + 0.35, -(g.y + (g.dy * Math.cos(side) + g.dx * Math.sin(side)) * -d)); camera.lookAt(look); orbit.target.copy(look); camera.updateMatrixWorld(); return n; }); return T5.sheet(L, w, h, cols, crop); };
/** place names (or [label, [camera x,y,z], [look x,y,z]] in Blender metres) as a contact sheet */
T5.views = (list, cols = 3, w = 400, h = 290) => T5.sheet(list.map((q) => async () => { const n = typeof q === 'string' ? q : q[0]; if (typeof q === 'string') go(q, true); else { camera.position.set(q[1][0], q[1][2], -q[1][1]); const l = new THREE.Vector3(q[2][0], q[2][2], -q[2][1]); camera.lookAt(l); orbit.target.copy(l); camera.updateMatrixWorld(); } for (let i = 0; i < 45; i++) { tick(); await new Promise((r) => setTimeout(r, 45)); } return n; }), w, h, cols, 1);
/** walks from a to b (Blender metres) on foot: heights on the way and where it ends */
T5.walk = async (n, a, b, s = 12) => { camera.position.set(a[0], 1.7, -a[1]); orbit.target.set(b[0], 1.7, -b[1]); if (skate.mode !== 'foot') await skate.ride('foot'); for (let i = 0; i < 25; i++) { tick(); await new Promise((r) => setTimeout(r, 40)); } skate.place(a[0], -a[1], Math.atan2(b[0] - a[0], -(b[1] - a[1]))); this.off?.(); T5.run(.3); for (let i = 0; i < 6; i++) { tick(); await new Promise((r) => setTimeout(r, 40)); } T5.key('w'); const Y = []; for (let k = 0; k < s * 2; k++) { T5.run(.5); if (k % 3 === 0) Y.push(+(skate.debug.state().at[1] + skate.debug.state().y).toFixed(2)); } T5.off(); const q = skate.debug.state().at; return n + ' y ' + Y.join(' ') + ' end ' + q[0].toFixed(1) + ',' + (-q[2]).toFixed(1) + ' to go ' + Math.hypot(q[0] - b[0], -q[2] - b[1]).toFixed(1); };
