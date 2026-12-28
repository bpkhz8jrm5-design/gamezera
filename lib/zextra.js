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

/* Models from Blender (tools/blender/arena/things.py ortak): the powers, the snake and the star of DISCO, the planets of TICK.
   thing(name) is a mesh that fills itself in when the file has arrived; things(name, n) many of them with a colour each. */
const THINGS = 'a/c706c91c1f08.bin';   // generated, see tools/blender/arena/things.py
const GEO = {}, WAIT = []; let asked = null;
const fetchThings = () => asked || (asked = fetch(THINGS).then(r => { if (!r.ok) throw new Error(THINGS + ' ' + r.status); return r.arrayBuffer() }).then(b => { const n = new Uint32Array(b, 0, 1)[0], H = JSON.parse(new TextDecoder().decode(new Uint8Array(b, 4, n))), o = 4 + n;
  for (const k in H) { const [at, v, i, lo, hi] = H[k], q = new Uint16Array(b, o + at, v * 8), n8 = new Int8Array(b, o + at, v * 16), u8 = new Uint8Array(b, o + at, v * 16), P = new Float32Array(v * 3), N = new Int8Array(v * 4), D = new Uint8Array(v * 4), G = new Uint8Array(v);
    for (let j = 0; j < v; j++) { for (let a = 0; a < 3; a++) P[j * 3 + a] = lo[a] + q[j * 8 + a] / 65535 * (hi[a] - lo[a]); G[j] = q[j * 8 + 3] >> 8; for (let a = 0; a < 4; a++) { N[j * 4 + a] = n8[j * 16 + 8 + a]; D[j * 4 + a] = u8[j * 16 + 12 + a] } }
    const g = GEO[k] = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(P, 3)); g.setAttribute('aN', new THREE.BufferAttribute(N, 4, true)); g.setAttribute('aC', new THREE.BufferAttribute(D, 4, true)); g.setAttribute('aG', new THREE.BufferAttribute(G, 1, true)); g.setIndex(new THREE.BufferAttribute(new Uint16Array(b.slice(o + at + v * 16, o + at + v * 16 + i * 2)), 1)) }
  for (const [m, k] of WAIT.splice(0)) m.geometry = GEO[k] }).catch(e => { asked = null; setTimeout(() => { if (WAIT.length) fetchThings() }, 4000); console.warn(e) }));
const TVS = `attribute vec4 aN;attribute vec4 aC;attribute float aG;varying vec3 vN;varying vec3 vV;varying vec4 vC;varying float vG;
void main(){mat4 m=modelMatrix;vec3 t=vec3(1.);
#ifdef USE_INSTANCING
m=m*instanceMatrix;
#endif
#ifdef USE_INSTANCING_COLOR
t=instanceColor;
#endif
vec4 w=m*vec4(position,1.);vN=mat3(m)*aN.xyz;vV=cameraPosition-w.xyz;vC=vec4(aC.rgb*mix(vec3(1.),t,max(aN.w,0.)),aC.a);vG=aG;gl_Position=projectionMatrix*viewMatrix*w;}`;
const TFS = `uniform vec3 key,sky,low;varying vec3 vN;varying vec3 vV;varying vec4 vC;varying float vG;
void main(){vec3 n=normalize(vN),v=normalize(vV),k=normalize(vec3(-.45,.8,.5)),r=reflect(-v,n);float d=smoothstep(-.35,.75,dot(n,k)),f=1.-max(dot(n,v),0.);
vec3 l=vC.rgb*mix(low,key,d);l+=(vC.rgb*.5+.15)*(smoothstep(.0,.35,r.y)*.35+smoothstep(.45,.55,r.y)*(1.-smoothstep(.7,.82,r.y))*.6)*vG*vG;l+=pow(max(dot(r,k),0.),34.)*vG*.9;l+=sky*f*f*f*.55;l=mix(l,vC.rgb*1.08,vC.a);
gl_FragColor=vec4(pow(clamp(l,0.,1.),vec3(2.2)),1.);
#include <colorspace_fragment>
}`;
const raw = h => new THREE.Color().setStyle(h, THREE.LinearSRGBColorSpace);   // the shader works with colours as they are written
let TM = null; const tmat = () => TM || (TM = new THREE.ShaderMaterial({vertexShader: TVS, fragmentShader: TFS, uniforms: {key: {value: raw('#fffaf0')}, sky: {value: raw('#bfe4ff')}, low: {value: raw('#7a74a8')}}, fog: false, toneMapped: false}));
const EMPTY = new THREE.BufferGeometry(); EMPTY.setAttribute('position', new THREE.BufferAttribute(new Float32Array(9), 3));
const fill = (m, k) => { m.frustumCulled = false; m.userData.dyn = 1; if (GEO[k]) m.geometry = GEO[k]; else { WAIT.push([m, k]); fetchThings() } return m };
export const thing = k => fill(new THREE.Mesh(EMPTY, tmat()), k), shape = (m, k) => { for (let i = WAIT.length; i--;) if (WAIT[i][0] === m) WAIT.splice(i, 1); return fill(m, k) };
export const things = (k, n) => { const m = new THREE.InstancedMesh(EMPTY, tmat(), n); m.instanceColor = new THREE.InstancedBufferAttribute(new Float32Array(n * 3).fill(1), 3); m.count = 0; return fill(m, k) };
export const tint = (m, i, h) => { const c = raw(h); m.instanceColor.setXYZ(i, c.r, c.g, c.b); m.instanceColor.needsUpdate = true };

/* A fireball of round puffs that swell, cool down to smoke and shrink away, with stones flying out of it. One mesh for the whole match. */
export class Blast {
  constructor(W, n = 72, stones = 14) { this.W = W; this.n = n; this.L = []; this.R = []; this.q = 0; this.a = 0;
    const g = new THREE.IcosahedronGeometry(1, 2); this.h = new THREE.InstancedBufferAttribute(new Float32Array(n), 1); g.setAttribute('aH', this.h);
    this.m = new THREE.InstancedMesh(g, new THREE.ShaderMaterial({fog: false, toneMapped: false, vertexShader: `attribute float aH;varying float vH;varying vec3 vN;varying vec3 vV;void main(){mat4 m=modelMatrix*instanceMatrix;vec4 w=m*vec4(position,1.);vH=aH;vN=normalize(mat3(m)*normal);vV=cameraPosition-w.xyz;gl_Position=projectionMatrix*viewMatrix*w;}`,
      fragmentShader: `varying float vH;varying vec3 vN;varying vec3 vV;void main(){vec3 n=normalize(vN);float f=max(dot(n,normalize(vV)),0.),h=clamp(vH+f*.42-.21+n.y*-.1,0.,1.);vec3 c=mix(vec3(.24,.19,.27),vec3(.55,.2,.2),smoothstep(.08,.26,h));c=mix(c,vec3(1.,.36,.1),smoothstep(.26,.42,h));c=mix(c,vec3(1.,.78,.2),smoothstep(.46,.66,h));c=mix(c,vec3(1.,.98,.82),smoothstep(.74,.95,h));c+=max(n.y,0.)*.1*(1.-vH);gl_FragColor=vec4(pow(min(c,1.),vec3(2.2)),1.);
#include <colorspace_fragment>
}`}), n); this.s = things('tas', stones); for (let i = 0; i < stones; i++) tint(this.s, i, '#ffffff'); this.m.count = 0; this.m.frustumCulled = false; this.m.userData.dyn = 1; this.o = new THREE.Object3D(); W.scene.add(this.m, this.s) }
  at(x, z, k = 1) { const R = Math.random; for (let i = 0; i < 34; i++) { const a = i * 2.4 + R(), u = Math.sqrt((i % 24 + .5) / 24), top = i > 23; this.L.push({x, y: .5, z, vx: Math.cos(a) * u * 9.5 * k * (top ? .3 : 1), vz: Math.sin(a) * u * 9.5 * k * (top ? .3 : 1), vy: (top ? 5 + (i - 24) * .9 : .6 + R() * 4 * (1.2 - u)) * k, r: (.3 + R() * .34 + (1 - u) * .2) * k, l: .5 + R() * .5, t: -R() * .06}) } if (this.L.length > this.n) this.L.splice(0, this.L.length - this.n);
    for (let i = 0; i < 7; i++) { const a = R() * 6.28, v = 3 + R() * 5; this.R.push({x, y: .6, z, vx: Math.cos(a) * v, vz: Math.sin(a) * v, vy: 5 + R() * 6, r: .1 + R() * .16, w: R() * 9, t: 0}) } if (this.R.length > this.s.instanceMatrix.count) this.R.splice(0, this.R.length - this.s.instanceMatrix.count) }
  step(dt) { if (!this.L.length && !this.R.length) { if (this.m.count || this.s.count) this.m.count = this.s.count = 0; return } const o = this.o, e = Math.exp(-dt * 4.2);
    this.L = this.L.filter(p => (p.t += dt) < p.l); this.R = this.R.filter(p => (p.t += dt) < 1.5); let i = 0;
    for (const p of this.L) { if (p.t < 0) continue; p.x += p.vx * dt; p.y += p.vy * dt; p.z += p.vz * dt; p.vx *= e; p.vz *= e; p.vy = p.vy * e + 1.2 * dt; const k = p.t / p.l, g = Math.min(1, k * 5), s = p.r * (.35 + .65 * g * (2 - g) + k * .5) * (k > .55 ? Math.max(.001, 1 - ((k - .55) / .45) ** 2) : 1); o.position.set(p.x, p.y, p.z); o.rotation.set(0, 0, 0); o.scale.setScalar(s); o.updateMatrix(); this.m.setMatrixAt(i, o.matrix); this.h.array[i++] = Math.max(0, 1.05 - k * 1.5) } this.m.count = i; i = 0;
    for (const p of this.R) { p.vy -= 20 * dt; p.x += p.vx * dt; p.y += p.vy * dt; p.z += p.vz * dt; if (p.y < p.r && p.vy < 0) { p.y = p.r; p.vy *= -.42; p.vx *= .6; p.vz *= .6 } o.position.set(p.x, p.y, p.z); o.rotation.set(p.w + p.t * 7, p.w, p.t * 5); o.scale.setScalar(p.r * Math.min(1, (1.5 - p.t) * 4)); o.updateMatrix(); this.s.setMatrixAt(i++, o.matrix) } this.s.count = i; this.m.instanceMatrix.needsUpdate = this.h.needsUpdate = this.s.instanceMatrix.needsUpdate = true }
}

export const PCOLS = {hiz: '#ffb52e', kalkan: '#36c6ff', sok: '#ff5fc0', buz: '#8fe4ff', miknatis: '#b05cff', kalp: '#ff5a5a'};

/* Pickups: a model that hovers and turns over a glowing disc. free(x, z) says if a spot is allowed; got(p, kind) runs when somebody takes one. */
export class Pickups {
  constructor(W, {kinds, free, got, every = [3.5, 6], max = 2, r = 8, y = 0, FX}) { Object.assign(this, {W, kinds, free, got, every, max, r, y, FX}); this.L = []; this.t = 2.5;
    for (let i = 0; i < max; i++) { const s = thing(kinds[i % kinds.length]), d = new THREE.Mesh(new THREE.CircleGeometry(.62, 28), new THREE.MeshBasicMaterial({transparent: true, opacity: .4, depthWrite: false})); d.rotation.x = -Math.PI / 2; s.visible = d.visible = false; W.scene.add(s, d); this.L.push({s, d, on: 0, t: 0}) } }
  clear() { for (const u of this.L) { u.on = 0; u.s.visible = u.d.visible = false } this.t = 2.5 }
  live() { return this.L.filter(u => u.on) }
  out() { return this.L.map(u => u.on ? {x: u.x, z: u.z, k: u.k, t: u.t} : 0) }   // for an online match (lib/znplay.js)
  put(L) { this.t = 9; this.L.forEach((u, i) => { const d = L[i]; if (!d) { u.on = 0; return } if (!u.on || u.k !== d.k) { shape(u.s, d.k); u.d.material.color.set(PCOLS[d.k]) } Object.assign(u, d, {on: 1}) }) }
  step(dt, ps, rnd) { this.t -= dt; if (this.t <= 0) { this.t = this.every[0] + Math.random() * (this.every[1] - this.every[0]); const u = this.L.find(u => !u.on); if (u) for (let n = 0; n < 20; n++) { const a = Math.random() * 6.283, r = Math.sqrt(Math.random()) * this.r, x = Math.cos(a) * r, z = Math.sin(a) * r; if (!this.free(x, z) || ps.some(p => p.alive && Math.hypot(p.x - x, p.z - z) < 2.4)) continue; Object.assign(u, {on: 1, t: 0, x, z, k: this.kinds[Math.random() * this.kinds.length | 0]}); shape(u.s, u.k); u.d.material.color.set(PCOLS[u.k]); break } }
    for (const u of this.L) { if (!u.on) continue; u.t += dt; if (u.t > 9 || !this.free(u.x, u.z)) { u.on = 0; continue }
      for (const p of ps) if (p.alive && !(p.stun > 0) && Math.hypot(p.x - u.x, p.z - u.z) < 1.05) { u.on = 0; if (this.FX) this.FX.burst(this.W, u.x, this.y + .9, u.z, [PCOLS[u.k], '#ffffff'], 16, 4, {add: true, tex: 'star', s: .3}); this.got(p, u.k); break } } }
  drop(x, z, k) { const u = this.L.find(u => !u.on); if (!u) return; Object.assign(u, {on: 1, t: 0, x, z, k}); shape(u.s, k); u.d.material.color.set(PCOLS[k]) }
  draw(t) { for (const u of this.L) { u.s.visible = u.d.visible = !!u.on && (u.t < 7 || Math.sin(u.t * 14) > -.3); if (!u.on) continue; const k = Math.min(1, u.t * 3.2), e = 1 + 2.2 * (k - 1) ** 3 + 1.2 * (k - 1) ** 2; u.s.scale.setScalar(.72 * e); u.s.position.set(u.x, this.y + .4 + Math.sin(t * 3 + u.x) * .1, u.z); u.s.rotation.set(-.12, Math.sin(t * 1.7 + u.x) * .85 + (1 - k) * 6, 0); u.d.position.set(u.x, this.y + .035, u.z); u.d.scale.setScalar(1 + .12 * Math.sin(t * 5)); u.d.material.opacity = .34 + .12 * Math.sin(t * 5) } }
}

/* When the player is out the bots can take a while: one tap runs the rest three times faster. The button takes the place of the stick and the dash button, which do nothing any more, so the board stays free.
   It waits a second, so that a last hurried dash does not press it. */
export function skipper(isOut) { const b = document.createElement('button'); b.id = 'zskip'; b.textContent = 'Hızlı izle ▶▶'; b.style.cssText = 'position:fixed;right:calc(env(safe-area-inset-right) + 18px);bottom:calc(env(safe-area-inset-bottom) + 26px);z-index:16;display:none;min-height:46px;padding:8px 24px;border-radius:23px;border:3px solid #fff;background:linear-gradient(#ffe066,#f39a1f);color:#4a2300;font:900 16px GZE,system-ui;box-shadow:0 5px 0 #a85a0a,0 10px 20px rgba(0,0,0,.4)'; document.body.appendChild(b); let on = 0, t0 = 0; b.onclick = () => { on = 1; b.style.display = 'none' };
  const st = document.createElement('style'); st.textContent = '#joy,#btns{transition:opacity .3s}body.zout #joy,body.zout #btns{opacity:0!important;pointer-events:none!important}'; document.head.appendChild(st); const out = o => document.body.classList.toggle('zout', o);
  return {reset() { on = t0 = 0; b.style.display = 'none'; out(false) }, times() { const o = isOut(); if (!o) { if (t0) { t0 = 0; out(false) } if (b.style.display !== 'none') b.style.display = 'none'; return 1 } if (!t0) { t0 = Date.now(); out(true) } if (!on && b.style.display === 'none' && Date.now() - t0 > 1000) b.style.display = ''; return on ? 3 : 1 }} }
