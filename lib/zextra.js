/* Small helpers shared by the three.js mini games: static scenery merged into a few draw calls,
   floating pickups, and a fast-forward button for a player who is already out. */
import * as THREE from './zthree.js';

/* Bake every still, opaque, lit mesh of the scene into one mesh per material. Anything under userData.dyn keeps moving on its own. */
export function mergeStatic(scene) {
  scene.updateMatrixWorld(true); const G = new Map();
  const walk = o => { if (!o.visible || o.userData.dyn) return;
    if (o.isMesh && !o.isSkinnedMesh && !o.isInstancedMesh && !Array.isArray(o.material) && o.material.isMeshStandardMaterial && !o.material.transparent && !o.geometry.attributes.color) { const k = o.material.uuid + (o.castShadow ? 1 : 0) + (o.receiveShadow ? 1 : 0); if (!G.has(k)) G.set(k, []); G.get(k).push(o) }
    for (const c of o.children) walk(c) };
  walk(scene); let n = 0;
  for (const L of G.values()) { if (L.length < 2) continue; let v = 0, ix = 0;
    for (const o of L) { v += o.geometry.attributes.position.count; ix += o.geometry.index ? o.geometry.index.count : o.geometry.attributes.position.count }
    const P = new Float32Array(v * 3), N = new Float32Array(v * 3), U = new Float32Array(v * 2), I = v > 65535 ? new Uint32Array(ix) : new Uint16Array(ix), a = new THREE.Vector3(), nm = new THREE.Matrix3(); let vo = 0, io = 0;
    for (const o of L) { const g = o.geometry, p = g.attributes.position, q = g.attributes.normal, u = g.attributes.uv, c = p.count, flip = o.matrixWorld.determinant() < 0; nm.getNormalMatrix(o.matrixWorld);
      for (let i = 0; i < c; i++) { a.fromBufferAttribute(p, i).applyMatrix4(o.matrixWorld).toArray(P, (vo + i) * 3); if (q) a.fromBufferAttribute(q, i).applyMatrix3(nm).normalize().toArray(N, (vo + i) * 3); if (u) { U[(vo + i) * 2] = u.getX(i); U[(vo + i) * 2 + 1] = u.getY(i) } }
      const m = g.index ? g.index.count : c; for (let i = 0; i < m; i += 3) for (let k = 0; k < 3; k++) { const s = i + (flip ? 2 - k : k); I[io++] = vo + (g.index ? g.index.getX(s) : s) } vo += c }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(P, 3)); g.setAttribute('normal', new THREE.BufferAttribute(N, 3)); g.setAttribute('uv', new THREE.BufferAttribute(U, 2)); g.setIndex(new THREE.BufferAttribute(I, 1));
    const m = new THREE.Mesh(g, L[0].material); m.castShadow = L[0].castShadow; m.receiveShadow = L[0].receiveShadow; scene.add(m); n += L.length - 1;
    for (const o of L) o.parent.remove(o) }
  return n }

/* Painted pickup icons (ChatGPT art). */
const IC = {hiz: 'a/75f3a2e7d268.webp', kalkan: 'a/2d9969c63f69.webp', sok: 'a/9f9557a53ac5.webp', buz: 'a/329634121662.webp', miknatis: 'a/0e75736e11c0.webp', kalp: 'a/a53601a96b5e.webp'};
const BT = {}; export function badge(k) { return BT[k] || (BT[k] = (() => { const t = new THREE.TextureLoader().load(IC[k]); t.colorSpace = THREE.SRGBColorSpace; return t })()) }
export const PCOLS = {hiz: '#ffb52e', kalkan: '#36c6ff', sok: '#ff5fc0', buz: '#8fe4ff', miknatis: '#b05cff', kalp: '#ff5a5a'};

/* Pickups: a bobbing badge over a glowing disc. free(x, z) says if a spot is allowed; got(p, kind) runs when somebody takes one. */
export class Pickups {
  constructor(W, {kinds, free, got, every = [3.5, 6], max = 2, r = 8, y = 0, FX}) { Object.assign(this, {W, kinds, free, got, every, max, r, y, FX}); this.L = []; this.t = 2.5; kinds.forEach(badge);
    for (let i = 0; i < max; i++) { const s = new THREE.Sprite(new THREE.SpriteMaterial({transparent: true, depthWrite: false})), d = new THREE.Mesh(new THREE.CircleGeometry(.62, 28), new THREE.MeshBasicMaterial({transparent: true, opacity: .4, depthWrite: false})); d.rotation.x = -Math.PI / 2; s.visible = d.visible = false; W.scene.add(s, d); this.L.push({s, d, on: 0, t: 0}) } }
  clear() { for (const u of this.L) { u.on = 0; u.s.visible = u.d.visible = false } this.t = 2.5 }
  live() { return this.L.filter(u => u.on) }
  out() { return this.L.map(u => u.on ? {x: u.x, z: u.z, k: u.k, t: u.t} : 0) }   // for an online match (lib/znplay.js)
  put(L) { this.t = 9; this.L.forEach((u, i) => { const d = L[i]; if (!d) { u.on = 0; return } if (!u.on || u.k !== d.k) { u.s.material.map = badge(d.k); u.s.material.needsUpdate = true; u.d.material.color.set(PCOLS[d.k]) } Object.assign(u, d, {on: 1}) }) }
  step(dt, ps, rnd) { this.t -= dt; if (this.t <= 0) { this.t = this.every[0] + Math.random() * (this.every[1] - this.every[0]); const u = this.L.find(u => !u.on); if (u) for (let n = 0; n < 20; n++) { const a = Math.random() * 6.283, r = Math.sqrt(Math.random()) * this.r, x = Math.cos(a) * r, z = Math.sin(a) * r; if (!this.free(x, z) || ps.some(p => p.alive && Math.hypot(p.x - x, p.z - z) < 2.4)) continue; Object.assign(u, {on: 1, t: 0, x, z, k: this.kinds[Math.random() * this.kinds.length | 0]}); u.s.material.map = badge(u.k); u.s.material.needsUpdate = true; u.d.material.color.set(PCOLS[u.k]); break } }
    for (const u of this.L) { if (!u.on) continue; u.t += dt; if (u.t > 9 || !this.free(u.x, u.z)) { u.on = 0; continue }
      for (const p of ps) if (p.alive && !(p.stun > 0) && Math.hypot(p.x - u.x, p.z - u.z) < 1.05) { u.on = 0; if (this.FX) this.FX.burst(this.W, u.x, this.y + .9, u.z, [PCOLS[u.k], '#ffffff'], 16, 4, {add: true, tex: 'star', s: .3}); this.got(p, u.k); break } } }
  drop(x, z, k) { const u = this.L.find(u => !u.on); if (!u) return; Object.assign(u, {on: 1, t: 0, x, z, k}); u.s.material.map = badge(k); u.s.material.needsUpdate = true; u.d.material.color.set(PCOLS[k]) }
  draw(t) { for (const u of this.L) { u.s.visible = u.d.visible = !!u.on && (u.t < 7 || Math.sin(u.t * 14) > -.3); if (!u.on) continue; const k = Math.min(1, u.t * 3.2), e = 1 + 2.2 * (k - 1) ** 3 + 1.2 * (k - 1) ** 2; u.s.scale.setScalar(1.18 * e); u.s.position.set(u.x, this.y + .95 + Math.sin(t * 3 + u.x) * .12, u.z); u.d.position.set(u.x, this.y + .035, u.z); u.d.scale.setScalar(1 + .12 * Math.sin(t * 5)); u.d.material.opacity = .34 + .12 * Math.sin(t * 5) } }
}

/* When the player is out the bots can take a while: one tap runs the rest three times faster. */
export function skipper(isOut) { const b = document.createElement('button'); b.id = 'zskip'; b.textContent = 'Hızlı izle ▶▶'; b.style.cssText = 'position:fixed;left:50%;bottom:max(env(safe-area-inset-bottom),clamp(22px,calc((100vh - 100vw)*9),calc(60vw - 60px)));transform:translateX(-50%);z-index:16;display:none;min-height:46px;padding:8px 24px;border-radius:23px;border:3px solid #fff;background:linear-gradient(#ffe066,#f39a1f);color:#4a2300;font:900 16px system-ui;box-shadow:0 5px 0 #a85a0a,0 10px 20px rgba(0,0,0,.4)'; document.body.appendChild(b); let on = 0; b.onclick = () => { on = 1; b.style.display = 'none' };
  return {reset() { on = 0; b.style.display = 'none' }, times() { const o = isOut(); if (!o) { if (b.style.display !== 'none') b.style.display = 'none'; return 1 } if (!on && b.style.display === 'none') b.style.display = ''; return on ? 3 : 1 }} }
