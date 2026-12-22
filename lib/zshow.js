/* The living Zera of the hub shop: outfits, accessories and dances on a turning 3D stage. */
import * as THREE from './zthree.js';
import {GLTFLoader, SkeletonUtils} from './zthree.js';
import {dress, animateCostumes, wearOutfit, danceClip} from './zcostume.js?v=188';
let GL = null; async function model() { if (!GL) GL = (async () => { const s = atob(await window.GZL8.asset('92e61591e812')), u = new Uint8Array(s.length); for (let i = 0; i < s.length; i++) u[i] = s.charCodeAt(i); return new Promise((a, b) => new GLTFLoader().parse(u.buffer, '', a, b)) })().catch(e => { GL = null; throw e }); return GL }
export async function stage(canvas, {alpha = true, dpr = Math.min(2, devicePixelRatio || 1), pedestal = true, fov = 26} = {}) {
  const G = await model(), R = new THREE.WebGLRenderer({canvas, alpha, antialias: true, preserveDrawingBuffer: !pedestal}); R.setPixelRatio(dpr); R.outputColorSpace = THREE.SRGBColorSpace; R.toneMapping = THREE.NoToneMapping;
  const S = new THREE.Scene(), cam = new THREE.PerspectiveCamera(fov, 1, .1, 30), root = new THREE.Group(); S.add(root);
  S.add(new THREE.HemisphereLight('#ffffff', '#8f86c8', 2.1)); const k = new THREE.DirectionalLight('#fff3dc', 1.9); k.position.set(1.5, 2.6, 3); S.add(k); const rim = new THREE.DirectionalLight('#7fb8ff', 1.5); rim.position.set(-2, 2, -3); S.add(rim);
  if (pedestal) { const p = new THREE.Mesh(new THREE.CylinderGeometry(.5, .56, .09, 48), new THREE.MeshStandardMaterial({color: '#4a2aa8', roughness: .35})); p.position.y = -.046; root.add(p); const r = new THREE.Mesh(new THREE.TorusGeometry(.51, .014, 8, 60), new THREE.MeshBasicMaterial({color: '#ffd23f'})); r.rotation.x = Math.PI / 2; r.position.y = -.002; root.add(r);
    const sh = new THREE.Mesh(new THREE.CircleGeometry(.24, 32), new THREE.MeshBasicMaterial({color: '#12062e', transparent: true, opacity: .4})); sh.rotation.x = -Math.PI / 2; sh.position.y = .002; root.add(sh) }
  const m = SkeletonUtils.clone(G.scene); m.traverse(o => { if (o.isMesh) { o.frustumCulled = false; o.material = o.material.clone(); o.material.roughness = .75; o.material.metalness = 0 } }); root.add(m);
  const mx = new THREE.AnimationMixer(m), clean = c => { c = c.clone(); for (const tr of c.tracks) if (/position$/.test(tr.name) && /hips/i.test(tr.name)) { const v = tr.values; for (let i = 0; i < v.length; i += 3) { v[i] = v[0]; v[i + 2] = v[2] } } return c };
  const acts = {}, act = id => { if (acts[id]) return acts[id]; const D = window.ZWEAR.DANCES[id] || window.ZWEAR.POSES[id]; const c = D && !D.clip ? danceClip(id, G.scene) : clean(G.animations.find(a => a.name === (D ? D.clip : id)) || G.animations.find(a => a.name === 'idle')); return acts[id] = mx.clipAction(c) };
  let cur = null, cos = [], acc = '', fit = '', back = 0, dead = false, last = 0, T = 0, yaw = 0, vy = 0, raf = 0, drag = null, away = 0, hold = 0; const play = (id, fade = .22) => { const a = act(id); if (a === cur) return; a.reset().setEffectiveWeight(1).fadeIn(fade).play(); if (cur) cur.fadeOut(fade); cur = a };
  play('idle', 0);
  const V = {canvas, m, mx, S, cam, R, root, act, set(L) { const fk = (L.k || 0) + L.fit; if (fk !== fit) { wearOutfit(m, L.k || 0, L.fit, pedestal ? 1024 : 512); fit = fk } const A = (L.acc || []).join(); if (A !== acc) { cos.forEach(o => o.removeFromParent()); const was = cur; mx.stopAllAction(); cur = null; m.traverse(o => { if (o.isSkinnedMesh) o.skeleton.pose() }); cos = dress(m, L.acc).list; acc = A; if (was) { was.reset().setEffectiveWeight(1).play(); cur = was } } },
    dance(id, once = true) { cur = cur || null; play(id); back = once ? T + Math.max(2.6, act(id).getClip().duration * (act(id).getClip().duration < 2.2 ? 2 : 1)) - .2 : 0 }, spin(a) { yaw = a; hold = 2.6 }, idle() { back = 0; play('idle') }, face(a) { yaw = a; vy = 0; root.rotation.y = a },
    size(w, h) { R.setSize(w, h, false); cam.aspect = w / h; const d = Math.max(1.6 / Math.tan(fov * Math.PI / 360) / 2, .98 / Math.tan(fov * Math.PI / 360) / 2 / cam.aspect); cam.position.set(0, .82, d); cam.lookAt(0, .68, 0); cam.updateProjectionMatrix() },
    step(dt) { T += dt; mx.update(dt); animateCostumes(cos, T, 1); if (back && T > back) V.idle() }, draw() { R.render(S, cam) },
    stop() { dead = true; cancelAnimationFrame(raf); try { R.dispose(); R.forceContextLoss() } catch (e) {} } };
  if (pedestal) { canvas.style.touchAction = 'pan-y'; canvas.addEventListener('pointerdown', e => { drag = e.clientX; try { canvas.setPointerCapture(e.pointerId) } catch (x) {} }); canvas.addEventListener('pointermove', e => { if (drag == null) return; vy = (e.clientX - drag) * .012; yaw += vy; drag = e.clientX }); const up = () => { drag = null }; canvas.addEventListener('pointerup', up); canvas.addEventListener('pointercancel', up);
    const loop = ts => { if (dead) return; raf = requestAnimationFrame(loop); if (!canvas.isConnected) { away += 1; if (away > 1800) V.stop(); return } away = 0; const dt = Math.min(.05, (ts - last) / 1000 || 0); last = ts; if (document.hidden || !canvas.clientWidth) return; const w = canvas.clientWidth, h = canvas.clientHeight; if (V.w !== w || V.h !== h) { V.w = w; V.h = h; V.size(w, h) }
      if (drag == null) { vy *= .92; yaw += vy; if (hold > 0) hold -= dt; else yaw += (Math.round(yaw / 6.28318) * 6.28318 - yaw) * Math.min(1, dt * .9) } root.rotation.y = yaw + Math.sin(T * .6) * .16; V.step(dt); V.draw() }; raf = requestAnimationFrame(loop) }
  return V }

/* BLAST draws its heroes as pictures: film them here from the 3D model, in what each player wears.
   Frames are 200x252 with room for hats; feet stand on y = 249. dirs: front, back, left, right */
const SHC = {};
export async function blastSheets(looks) { const FW = 200, FH = 252, c = document.createElement('canvas'), V = await stage(c, {pedestal: false, dpr: 1, fov: 10}), out = {fw: FW, hm: FH / 210, p: []};
  try { V.R.setSize(FW * 1.5, FH * 1.5, false); V.cam.aspect = FW / FH; const wh = FH / 193 * 1.118, d = wh / 2 / Math.tan(5 * Math.PI / 180), el = .2, cy = (249 - FH / 2) / FH * wh; V.cam.position.set(0, cy + Math.sin(el) * d, Math.cos(el) * d); V.cam.lookAt(0, cy, 0); V.cam.updateProjectionMatrix();
    const YAW = [0, Math.PI, -Math.PI / 2, Math.PI / 2], sheet = n => { const s = document.createElement('canvas'); s.width = FW * n; s.height = FH; s.naturalWidth = s.width; s.naturalHeight = FH; s.complete = true; return s };
    const put = (s, i, an, t, yaw) => { V.mx.stopAllAction(); V.act(an).reset().setEffectiveWeight(1).play(); V.mx.setTime(Math.max(.001, t)); V.face(yaw); V.draw(); s.getContext('2d').drawImage(c, i * FW, 0, FW, FH) };
    for (let k = 0; k < looks.length; k++) { const l = looks[k], key = k + '|' + l.fit + '|' + l.acc + '|' + l.dance; if (SHC[k] && SHC[k].key === key) { out.p.push(SHC[k]); continue }
      V.set({fit: l.fit, acc: l.acc, k}); const run = V.act('run').getClip().duration, dl = V.act(l.dance).getClip().duration, o = {key, walk: YAW.map(() => sheet(16)), drop: sheet(16), act: sheet(4), dance: sheet(16)};
      for (let q = 0; q < 4; q++) { for (let f = 0; f < 12; f++) put(o.walk[q], f, 'run', run * f / 12, YAW[q]); for (let f = 0; f < 4; f++) put(o.walk[q], 12 + f, 'idle', f * .5, YAW[q]); for (let f = 0; f < 4; f++) put(o.drop, q * 4 + f, 'yerden alma', [.04, .15, .25, .36][f], YAW[q]) }
      put(o.act, 0, 'yerden alma', .36, .9); put(o.act, 1, 'push', .28, .9); put(o.act, 2, 'fall down + get up', 1.3, .3); put(o.act, 3, 'alkis', .3, 0); for (let f = 0; f < 16; f++) put(o.dance, f, l.dance, dl * f / 16, .2); o.dl = dl;
      const w = document.createElement('canvas'); w.width = FW; w.height = FH; w.getContext('2d').drawImage(o.dance, FW * 4, 0, FW, FH, 0, 0, FW, FH); o.win = w.toDataURL('image/webp', .85); const h = document.createElement('canvas'); h.width = h.height = 120; h.getContext('2d').drawImage(o.walk[0], 12 * FW + 30, 30, 140, 140, 0, 0, 120, 120); o.face = h.toDataURL('image/webp', .85); SHC[k] = o; out.p.push(o); await new Promise(r => setTimeout(r)) } }
  finally { V.stop() } return out }

/* Side-view film of one hero for the picture games (CLIMB, WARS, ROCK).
   spec: {name: [clip, frames, yaw, from, to]} (from/to = part of the clip, 0..1). Returns {fw, fh, foot, body, fr: {name: [canvas]}, hand: {name: [[x, y]]}}:
   feet stand on y = foot, the hero is body px tall, hand = right hand in frame pixels */
const HF = new Map();
export async function heroFilm(l, k, spec, {scale = 1, props = [], tag = ''} = {}) { const key = [tag, k, l.fit, l.acc, scale].join('|'); if (HF.has(key)) return HF.get(key);
  const FW = 240, FH = 270, foot = 262, body = 193, c = document.createElement('canvas'), V = await stage(c, {pedestal: false, dpr: 1, fov: 10}), out = {fw: FW, fh: FH, foot, body, fr: {}, hand: {}};
  try { V.R.setSize(FW * scale, FH * scale, false); V.cam.aspect = FW / FH; const wh = FH / body * 1.118, d = wh / 2 / Math.tan(5 * Math.PI / 180), cy = (foot - FH / 2) / FH * wh, el = .06; V.cam.position.set(0, cy + Math.sin(el) * d, Math.cos(el) * d); V.cam.lookAt(0, cy, 0); V.cam.updateProjectionMatrix();
    V.set({fit: l.fit, acc: (l.acc || []).concat(props), k}); let hb = null; V.m.traverse(o => { if (o.isBone && /RightHand$/.test(o.name)) hb = o }); const v = new THREE.Vector3(); let t0 = performance.now();
    for (const n in spec) { const [an, N, yaw, a = 0, b = 1] = spec[n], D = V.act(an).getClip().duration; out.fr[n] = []; out.hand[n] = [];
      for (let i = 0; i < N; i++) { V.mx.stopAllAction(); V.act(an).reset().setEffectiveWeight(1).play(); V.mx.setTime(Math.max(.001, D * (a + (b - a) * i / N))); V.face(yaw); V.draw(); const s = document.createElement('canvas'); s.width = FW * scale; s.height = FH * scale; s.getContext('2d').drawImage(c, 0, 0); out.fr[n].push(s); if (hb) { hb.getWorldPosition(v).project(V.cam); out.hand[n].push([(v.x + 1) / 2 * FW, (1 - v.y) / 2 * FH]) } 
        if (performance.now() - t0 > 40) { await new Promise(r => setTimeout(r)); t0 = performance.now() } } } }
  finally { V.stop() } if (HF.size > 11) HF.delete(HF.keys().next().value); HF.set(key, out); return out }
