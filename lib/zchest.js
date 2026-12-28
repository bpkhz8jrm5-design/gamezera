/* The prize chest of the hub as a solid model: it drops in, shakes, bursts open and throws coins and gems over the whole screen.
     const C = await chest();      builds everything aside, nothing is shown
     C.open(layer, at, {gem})      draws over `layer`, the chest standing where the element `at` is; stops by itself when the layer's content changes
     C.stop()                      gives the graphics memory back */
import * as THREE from './zthree.js';
import {shapes3d} from './zitem3d.js?v=2';
const GOLD = '#f7a81e', LITE = '#ffc947', PUR = '#8f2bc4', DEEP = '#5f1890', DARK = '#2e0d42';
const clamp = (v, a = 0, b = 1) => Math.max(a, Math.min(b, v)), HW = .78, HD = .5, H = .66;
function parts(S) { const {kit, jewel, ball, cyl} = S, box = (x, y, z) => new THREE.BoxGeometry(x, y, z), arch = (r, l) => new THREE.CylinderGeometry(r, r, l, 22, 1, false, 0, Math.PI).rotateZ(Math.PI / 2);
  const b = kit().add(box(HW * 2, H - .06, HD * 2), PUR, [0, H / 2, 0]).add(box(HW * 2 - .1, .02, HD * 2 - .1), DARK, [0, H - .03, 0]);
  for (const y of [.23, .43]) b.add(box(HW * 2 + .012, .022, HD * 2 + .012), DEEP, [0, y, 0]);
  for (const s of [-1, 1]) { b.add(box(HW * 2 + .14, .12, .13), GOLD, [0, H - .02, s * HD]).add(box(HW * 2 + .14, .13, .13), GOLD, [0, .065, s * HD]).add(box(.13, .12, HD * 2), GOLD, [s * HW, H - .02, 0]).add(box(.13, .13, HD * 2), GOLD, [s * HW, .065, 0]);
    for (const z of [-1, 1]) { b.add(box(.2, H, .2), GOLD, [s * (HW - .03), H / 2, z * (HD - .03)]).add(ball(.055, 10, 8), LITE, [s * (HW - .03), .12, z * (HD + .075)]).add(ball(.055, 10, 8), LITE, [s * (HW - .03), H - .08, z * (HD + .075)]) } }
  b.add(cyl(.21, .21, .1, 28), GOLD, [0, H - .08, HD + .08], [Math.PI / 2, 0, 0]).add(cyl(.155, .155, .02, 24), '#b8620c', [0, H - .08, HD + .135], [Math.PI / 2, 0, 0]).add(jewel(5, .14, .062, .06), '#ffd84a', [0, H - .08, HD + .14]);
  // the lid turns round its back edge: z = 0 is the hinge
  const l = kit().add(arch(HD, HW * 2), PUR, [0, .05, HD]);
  for (const a of [.55, 1.1, 1.65, 2.2, 2.65]) l.add(box(HW * 2 + .01, .022, .022), DEEP, [0, .05 + Math.sin(a) * HD, HD + Math.cos(a) * HD], [-a, 0, 0]);
  for (const x of [-HW, -.3, .3, HW]) { const w = Math.abs(x) > .5 ? .16 : .13; l.add(arch(HD + .06, w), GOLD, [x, .05, HD]); for (const a of [.45, 1.57, 2.69]) l.add(ball(.045, 10, 8), LITE, [x, .05 + Math.sin(a) * (HD + .06), HD + Math.cos(a) * (HD + .06)]) }
  for (const z of [0, HD * 2]) l.add(box(HW * 2 + .16, .11, .13), GOLD, [0, .055, z]); for (const s of [-1, 1]) l.add(box(.14, .11, HD * 2), GOLD, [s * HW, .055, HD]);
  const c = kit().add(cyl(.2, .2, .06, 26), GOLD, [], [Math.PI / 2, 0, 0]).both(new THREE.TorusGeometry(.17, .032, 8, 26), LITE, [0, 0, .03]).both(jewel(5, .115, .05, .035), '#ffd84a', [0, 0, .03]);
  const g = kit().add(new THREE.ConeGeometry(.23, .27, 8), '#ff3fa8', [0, -.1, 0], [Math.PI, 0, 0], 1, .01).add(cyl(.14, .23, .1, 8), '#ff8fd0', [0, .085, 0], [], 1, .01);
  return {b: b.done(), l: l.done(), c: c.done(), g: g.done(), s: kit().both(jewel(5, .2, .09, .09), '#ffd84a', [0, 0, 0]).done()} }
function glow() { const c = document.createElement('canvas'); c.width = c.height = 128; const x = c.getContext('2d'); x.translate(64, 64); const g = x.createRadialGradient(0, 0, 0, 0, 0, 64); g.addColorStop(0, 'rgba(255,240,180,.95)'); g.addColorStop(.35, 'rgba(255,200,80,.4)'); g.addColorStop(1, 'rgba(255,170,40,0)'); x.fillStyle = g; for (let i = 0; i < 12; i++) { const a = i / 12 * 6.283, w = i % 2 ? .07 : .15; x.beginPath(); x.moveTo(0, 0); x.arc(0, 0, 64, a - w, a + w); x.fill() } x.globalAlpha = .75; x.beginPath(); x.arc(0, 0, 40, 0, 7); x.fill(); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t }
export async function chest() {
  const cv = document.createElement('canvas'); cv.style.cssText = 'position:fixed;inset:0;width:100%;height:100%;pointer-events:none;z-index:4'; const R = new THREE.WebGLRenderer({canvas: cv, alpha: true, antialias: true}); R.debug.checkShaderErrors = false; R.outputColorSpace = THREE.SRGBColorSpace; R.toneMapping = THREE.NoToneMapping;
  const rest = () => new Promise(r => setTimeout(r, 8)), S = shapes3d(THREE), P = parts(S), mat = S.material(), sc = new THREE.Scene(), cam = new THREE.PerspectiveCamera(28, 1, 1, 30), box = new THREE.Group(), lid = new THREE.Group(); await rest();
  cam.position.z = 10; box.add(new THREE.Mesh(P.b, mat), lid); lid.position.set(0, H, -HD); lid.add(new THREE.Mesh(P.l, mat)); { const m = new THREE.Mesh(new THREE.PlaneGeometry(HW * 2, HD * 2), new THREE.MeshBasicMaterial({color: '#431459', toneMapped: false})); m.rotation.x = Math.PI / 2; m.position.set(0, .03, HD); lid.add(m) } sc.add(box);
  const heap = new THREE.InstancedMesh(P.c, mat, 26), NC = 34, NG = 9, NS = 9, fly = [[P.c, NC], [P.g, NG], [P.s, NS]].map(([g, n]) => { const m = new THREE.InstancedMesh(g, mat, n); m.frustumCulled = false; sc.add(m); return m }), O = new THREE.Object3D(), J = []; heap.frustumCulled = false; box.add(heap);
  for (let i = 0; i < 26; i++) { const a = i * 2.4, r = Math.sqrt(i / 26); O.position.set(Math.cos(a) * r * (HW - .22), H - .02 + (1 - r) * .2 + i % 3 * .02, Math.sin(a) * r * (HD - .2)); O.rotation.set(-1.57 + Math.sin(i * 5.1) * .55, Math.cos(i * 3.7) * .5, i); O.scale.setScalar(.95); O.updateMatrix(); heap.setMatrixAt(i, O.matrix) }
  const rays = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), new THREE.MeshBasicMaterial({map: glow(), transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, toneMapped: false})); rays.renderOrder = -1; sc.add(rays);
  const shade = new THREE.Mesh(new THREE.CircleGeometry(1, 32), new THREE.MeshBasicMaterial({color: '#12062e', transparent: true, opacity: .35})); shade.rotation.x = -Math.PI / 2; shade.position.y = -.01; shade.scale.set(1, .72, 1); box.add(shade);
  R.setSize(8, 8, false); try { await Promise.race([R.compileAsync(sc, cam), new Promise(r => setTimeout(r, 3000))]) } catch (e) {} R.render(sc, cam);
  let raf = 0, dead = false, W = 0, Hh = 0;
  const size = () => { W = innerWidth; Hh = innerHeight; R.setPixelRatio(Math.min(1.75, devicePixelRatio || 1)); R.setSize(W, Hh, false); cam.aspect = W / Hh; cam.updateProjectionMatrix() };
  const C = {cv, over: () => dead, open(layer, at, {gem = true, size: px = 150} = {}) { cancelAnimationFrame(raf); size(); layer.appendChild(cv); J.length = 0; let t = 0, last = 0, popped = false, k = 1;
      const BOOM = .95, spring = (x, f, d) => 1 - Math.exp(-d * x) * Math.cos(f * x);
      const burst = () => { popped = true; const L = [...Array(NC).fill(0), ...Array(NG).fill(1), ...Array(NS).fill(2)]; const at = [0, 0, 0]; L.forEach((m, i) => { const a = i * 2.4 + Math.random() * .5, r = .25 + Math.random() * 1.15; J.push({m, i: at[m]++, x: 0, y: .75 * k, z: .1, vx: Math.cos(a) * r * 1.15, vy: 3.1 + Math.random() * 2.6, vz: Math.sin(a) * r * .8 + .5, a: Math.random() * 6, b: Math.random() * 6, wa: 5 + Math.random() * 8, wb: 3 + Math.random() * 6, w: Math.random() * .22, s: (m === 1 ? .8 : .75) + Math.random() * .45, off: m === 1 && !gem}) }) };
      const frame = now => { if (dead) return; if (!at.isConnected || !cv.isConnected) { cv.remove(); return } raf = requestAnimationFrame(frame); const dt = Math.min(.04, last ? (now - last) / 1000 : .016); last = now; C.step(dt); R.render(sc, cam) };
      C.step = dt => { t += dt; if (innerWidth !== W || innerHeight !== Hh) size(); const q = at.getBoundingClientRect(), un = 2 * 10 * Math.tan(14 * Math.PI / 180) / Hh; k = px * un / 1.75;
        const X = (q.left + q.width / 2 - W / 2) * un, Y = (Hh / 2 - q.bottom) * un + .06 * k, fall = clamp(t / .28), land = spring(Math.max(0, t - .28), 22, 9), sq = t < .28 ? .08 : -.2 * (1 - land), sh = clamp((t - .42) / .1) * clamp((BOOM - t) / .05), o = t - BOOM, kick = o > 0 ? .22 * Math.exp(-5 * o) * Math.cos(16 * o) : -.12 * clamp((t - .75) / .2);
        box.position.set(X, Y + (1 - fall * fall) * 3.4 + Math.abs(Math.sin(t * 26)) * .07 * sh * k, 0); const s = k * (1 + .12 * clamp(o * 6) * Math.exp(-3 * Math.max(0, o))); box.scale.set(s * (1 - (sq + kick) * .5), s * (1 + sq + kick), s * (1 - (sq + kick) * .5));
        box.rotation.set(.34, -.42 + Math.sin(t * 34) * .07 * sh + (o > 0 ? Math.sin(o * .9) * .22 * clamp(o) : 0), Math.sin(t * 41) * .085 * sh); lid.rotation.x = o > 0 ? -1.75 * spring(o, 13, 5.5) : -.09 * sh * Math.abs(Math.sin(t * 26));
        rays.visible = t > .45; const g = o > 0 ? 1 : .35 * clamp((t - .45) / .4); rays.position.set(X, Y + .75 * k, -1.2); rays.scale.setScalar(k * (o > 0 ? 4 + 1.2 * Math.exp(-4 * o) + Math.sin(t * 2) * .12 : 1.9)); rays.rotation.z = t * .35; rays.material.opacity = g * .9;
        if (o > 0 && !popped) burst(); let live = 0; for (const p of J) { const h = o - p.w, m = fly[p.m]; if (h > 0) { p.x += p.vx * dt; p.y += p.vy * dt; p.z += p.vz * dt; p.vy -= 6.4 * dt; p.vx *= 1 - .3 * dt } const on = h > 0 && !p.off && Y + p.y > -4 ? clamp(h / .12) * p.s * k : 0; if (on) live++; O.position.set(X + p.x, Y + p.y, p.z); O.rotation.set(p.a + p.wa * o, p.b + p.wb * o, 0); O.scale.setScalar(on); O.updateMatrix(); m.setMatrixAt(p.i, O.matrix) }
        for (const m of fly) { m.visible = live > 0; m.instanceMatrix.needsUpdate = true } };
      C.draw = () => R.render(sc, cam); if (!C.hold) raf = requestAnimationFrame(frame) },
    stop() { dead = true; cancelAnimationFrame(raf); cv.remove(); try { R.dispose(); R.forceContextLoss() } catch (e) {} }};
  return C }
