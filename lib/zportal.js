/* GAMEZERA portal entrance: every match opens with the players arriving through a swirling blue portal, then the match starts.
   ZPORTAL.open(ps, {ac, vol})  one portal per player, opening one after the other (ac = the game's AudioContext, vol 0..1, wait = seconds before the first one)
   ZPORTAL.step(dt)             call every simulated frame; true while players are still arriving (hold the match meanwhile)
   ZPORTAL.pose(p)              {r: portal size 0..1, s: player size 0..1, y: height of the hop 0..1, spin: extra turn, pop: 0..1 after coming out}
   ZPORTAL.mat(p, m, x, y, z)   the same pose applied to a column-major model matrix of a player standing at x,y,z
   Drawing: ZPORTAL.gl(...) for the WebGL games, ZPORTAL.three(...) for three.js, ZPORTAL.ground / air for 2D canvases.
   r in the drawing calls is the portal radius in the game's own units. */
(function () { 'use strict';
const TAU = Math.PI * 2, OUT = .42, HOP = .62, SHUT = 1.3, END = 1.7, GAP = .24;
const cl = (v, a = 0, b = 1) => Math.max(a, Math.min(b, v)), sm = (a, b, v) => { const k = cl((v - a) / (b - a)); return k * k * (3 - 2 * k) }, back = k => 1 + 2.4 * (k - 1) ** 3 + 1.4 * (k - 1) ** 2;
const ONE = {r: 0, s: 1, y: 0, spin: 0, pop: 1, u: 9};
let L = [], T = 0, hold = 0, snd = null;

/* ---------- timing ---------- */
function open(ps, {ac = null, vol = 1, wait = 0} = {}) { clear(); L = [...ps]; T = 0; hold = wait + (L.length - 1) * GAP + OUT + HOP + .12; snd = ac && vol > 0 ? {ac, vol} : null; L.forEach((p, i) => { p._pz = -i * GAP - wait }); hum() }
function clear() { for (const p of L) delete p._pz; L = []; hold = 0 }
function step(dt) { if (!L.length) return false; T += dt; let live = false;
  for (const p of L) { if (p._pz == null) continue; const a = p._pz; p._pz += dt; if (a < OUT && p._pz >= OUT) chime(L.indexOf(p)); if (p._pz > END) delete p._pz; else live = true }
  const h = T < hold; if (!live) L = []; return h }
const busy = () => L.length > 0 && T < hold, part = () => busy() ? T / hold : 1;   // part: how much of the arrival has passed, 0..1
function pose(p) { const u = p._pz; if (u == null) return ONE; const w = cl((u - OUT) / HOP), r = u <= 0 ? 0 : u < SHUT ? back(cl(u / .4)) : 1 - sm(SHUT, END, u);
  return {r, s: u < OUT ? 0 : back(cl((u - OUT) / .36)), y: Math.sin(Math.PI * w), spin: -TAU * (1 - w) ** 2, pop: w, u} }
function mat(p, m, x, y, z, lift = 1.1) { if (p._pz == null) return m; const q = pose(p), s = Math.max(1e-4, q.s), c = Math.cos(q.spin) * s, n = Math.sin(q.spin) * s, o = Array.from(m);
  for (let i = 0; i < 16; i += 4) { const w = m[i + 3], a = m[i] - x * w, b = m[i + 1] - y * w, d = m[i + 2] - z * w; o[i] = c * a + n * d + x * w; o[i + 1] = s * b + (y + q.y * lift) * w; o[i + 2] = -n * a + c * d + z * w } return o }

/* ---------- sound ---------- */
function osc(f0, f1, d, v, type, dl = 0) { const {ac, vol} = snd, t = ac.currentTime + dl, o = ac.createOscillator(), g = ac.createGain(); o.type = type; o.frequency.setValueAtTime(f0, t); o.frequency.exponentialRampToValueAtTime(f1, t + d); g.gain.setValueAtTime(.0001, t); g.gain.exponentialRampToValueAtTime(v * vol, t + d * .25); g.gain.exponentialRampToValueAtTime(.0001, t + d); o.connect(g); g.connect(ac.destination); o.start(t); o.stop(t + d + .02) }
function hum() { if (snd) try { osc(90, 260, .9, .16, 'sine'); osc(180, 540, .8, .05, 'triangle') } catch (e) {} }
function chime(i) { if (snd) try { const f = [523, 587, 659, 784][i % 4]; osc(f * .5, f * 1.5, .22, .12, 'triangle'); osc(f * 2, f * 2, .35, .05, 'sine', .06) } catch (e) {} }

/* ---------- pictures ---------- */
const PIC = {}, cvs = (w, h, f) => { const c = document.createElement('canvas'); c.width = w; c.height = h; f(c.getContext('2d'), w, h); return c };
const MAKE = {
  swirl: () => cvs(256, 256, (x, n) => { const im = x.createImageData(n, n), d = im.data, mix = (a, b, k) => a + (b - a) * k;
    for (let j = 0; j < n; j++) for (let i = 0; i < n; i++) { const px = (i + .5) / n * 2 - 1, py = (j + .5) / n * 2 - 1, r = Math.hypot(px, py), o = (j * n + i) * 4; if (r >= 1) continue; const a = Math.atan2(py, px);
      const tw = a + 3.4 * Math.log(r + .16), nz = .5 * Math.sin(a * 3 + r * 9) + .3 * Math.sin(tw * 5 + 1.3) + .2 * Math.sin(a * 7 - r * 14), R = .87 + .045 * Math.sin(a * 3 + .6) + .035 * Math.sin(a * 5 + 2) + .025 * Math.sin(a * 9);
      const arm = sm(.18, .95, .5 + .5 * Math.sin(tw * 2 + nz * .55)), thin = sm(.72, 1, .5 + .5 * Math.sin(tw * 4 + 1.1 + nz * .8)), core = Math.exp(-((r / .3) ** 2)), rim = sm(R - .2, R - .05, r);
      const lt = cl(arm * .62 + thin * .25 * (1 - r) + core * .9 + rim * .28 * (.6 + .4 * Math.sin(tw * 6))), wh = cl(core * 1.1 + arm * arm * .3 * (1 - r));
      d[o] = mix(mix(8, 92, lt), 255, wh); d[o + 1] = mix(mix(120, 236, lt), 255, wh); d[o + 2] = mix(mix(214, 255, lt), 255, wh); d[o + 3] = 255 * (1 - sm(R - .07, R + .04, r)) * mix(.9, 1, lt) }
    x.putImageData(im, 0, 0) }),
  /* brass clockwork ring with stars that turns around the portal */
  rune: () => cvs(256, 256, x => { x.translate(128, 128); const ring = (r, w, c) => { x.beginPath(); x.arc(0, 0, r, 0, TAU); x.lineWidth = w; x.strokeStyle = c; x.stroke() };
    x.shadowColor = 'rgba(255,190,60,.9)'; x.shadowBlur = 10; ring(108, 17, '#7a4212'); x.shadowBlur = 0;
    for (let i = 0; i < 24; i++) { x.save(); x.rotate(i / 24 * TAU); x.fillStyle = '#a8661f'; x.fillRect(-5, -124, 10, 11); x.fillStyle = '#ffd36b'; x.fillRect(-4, -124, 8, 3); x.restore() }
    ring(108, 13, '#d8942f'); ring(113, 2.5, '#ffe7a0'); ring(102, 2, '#8a4f16');
    for (let i = 0; i < 8; i++) { x.save(); x.rotate(i / 8 * TAU); x.translate(0, -108); x.beginPath(); for (let k = 0; k < 10; k++) { const a = k / 10 * TAU - Math.PI / 2, r = k % 2 ? 4 : 9.5; x.lineTo(Math.cos(a) * r, Math.sin(a) * r) } x.closePath(); x.fillStyle = i % 2 ? '#8ef0ff' : '#fff6c8'; x.shadowColor = i % 2 ? '#3fd8ff' : '#ffcf4a'; x.shadowBlur = 7; x.fill(); x.restore() } }),
  gold: () => cvs(64, 64, x => { const g = x.createRadialGradient(32, 32, 0, 32, 32, 32); g.addColorStop(0, 'rgba(255,250,215,1)'); g.addColorStop(.35, 'rgba(255,205,80,.75)'); g.addColorStop(1, 'rgba(255,150,30,0)'); x.fillStyle = g; x.fillRect(0, 0, 64, 64) }),
  glow: () => cvs(128, 128, x => { const g = x.createRadialGradient(64, 64, 0, 64, 64, 64); g.addColorStop(0, 'rgba(70,215,255,1)'); g.addColorStop(.4, 'rgba(40,180,255,.5)'); g.addColorStop(1, 'rgba(20,130,255,0)'); x.fillStyle = g; x.fillRect(0, 0, 128, 128) }),
  ring: () => cvs(128, 128, x => { const g = x.createRadialGradient(64, 64, 40, 64, 64, 64); g.addColorStop(0, 'rgba(120,235,255,0)'); g.addColorStop(.72, 'rgba(190,248,255,1)'); g.addColorStop(1, 'rgba(60,200,255,0)'); x.fillStyle = g; x.fillRect(0, 0, 128, 128) }),
  beam: () => cvs(64, 128, x => { for (let i = 0; i < 128; i++) { const g = x.createLinearGradient(0, 0, 64, 0), a = (i / 128) ** 1.5 * (1 - sm(.86, 1, i / 128)); g.addColorStop(0, 'rgba(70,215,255,0)'); g.addColorStop(.5, `rgba(170,244,255,${a})`); g.addColorStop(1, 'rgba(70,215,255,0)'); x.fillStyle = g; x.fillRect(0, i, 64, 1) } })};
const pic = k => PIC[k] || (PIC[k] = MAKE[k]());
const beamA = q => q.r > .01 ? cl((q.u - .15) / .25) * (1 - sm(.7, 1.25, q.u)) : 0;
/* sparks climbing out of the portal: [side, depth, height, size], all relative to its radius */
const sparks = (q, i, f) => { if (q.r > .05) for (let k = 0; k < 9; k++) { const h = (q.u * .85 + k * .377 + i * .2) % 1, a = k * 2.4 + q.u * 1.6; f(Math.cos(a) * (.35 + (k % 3) * .22), Math.sin(a) * (.35 + (k % 3) * .22), h * 2, .1 * (1 - h) * q.r) } };

/* golden sparks thrown out when the player lands: [side, depth, height, size], relative to the portal radius */
const NB = 8, burst = (q, i, f) => { const k = (q.u - OUT - HOP + .08) / .55; if (k <= 0 || k >= 1) return; for (let n = 0; n < NB; n++) { const a = n / NB * TAU + i, d = 1.7 * (1 - (1 - k) ** 2) * (n % 2 ? 1 : .75); f(Math.cos(a) * d, Math.sin(a) * d, .08 + Math.sin(Math.PI * Math.min(1, k * 1.15)) * (n % 2 ? .55 : .95), .17 * (1 - k)) } };
const RUNE = 1.42, runeA = q => cl(q.r * 1.2 - .1);   // the ring sits just outside the swirl

/* ---------- WebGL games ---------- draw = drawTris(P, N, U, texture, mode, colour) with mode 1 = unlit, tex(canvas) -> texture, right() = camera right vector, at(p) -> [x, y, z, r] */
function gl(g, draw, tex, right, at) { const X = {}, tx = k => X[k] || (X[k] = tex(pic(k))), N6 = Array.from({length: 18}, (_, i) => i % 3 === 1 ? 1 : 0), UV = [0, 1, 1, 1, 1, 0, 0, 1, 1, 0, 0, 0];
  const flat = (k, x, y, z, r, a, c) => { const C = Math.cos(a) * r, S = Math.sin(a) * r, A = [x - C + S, y, z - S - C], B = [x + C + S, y, z + S - C], D = [x + C - S, y, z + S + C], E = [x - C - S, y, z - S + C]; draw([...A, ...B, ...D, ...A, ...D, ...E], N6, [0, 0, 1, 0, 1, 1, 0, 0, 1, 1, 0, 1], tx(k), 1, c) };
  const bill = (k, x, y, z, w, h, c) => { const R = right(), A = [x - R[0] * w, y, z - R[2] * w], B = [x + R[0] * w, y, z + R[2] * w]; draw([...A, ...B, B[0], y + h, B[2], ...A, B[0], y + h, B[2], A[0], y + h, A[2]], N6, UV, tx(k), 1, c) };
  const add = () => g.blendFunc(g.SRC_ALPHA, g.ONE), over = () => g.blendFunc(g.SRC_ALPHA, g.ONE_MINUS_SRC_ALPHA);
  return {
    /* before the players are drawn */
    floor() { if (!L.length) return; g.depthMask(false); for (const p of L) { const q = pose(p); if (q.r < .01) continue; const [x, y, z, R] = at(p), r = R * q.r; over(); flat('glow', x, y, z, r * 2.1, 0, [1, 1, 1, .7]); flat('rune', x, y + .003, z, r * RUNE, T * .9, [1, 1, 1, runeA(q)]); flat('swirl', x, y + .006, z, r, -T * 2.1, [1, 1, 1, 1]); add(); flat('swirl', x, y + .012, z, r * .7, -T * 3.7, [1, 1, 1, .35]);
      if (q.pop > 0 && q.pop < 1) flat('ring', x, y + .018, z, R * (1 + 1.3 * q.pop), 0, [1, 1, 1, 1 - q.pop]) } over(); g.depthMask(true) },
    /* after the players are drawn */
    air() { if (!L.length) return; g.depthMask(false); add(); L.forEach((p, i) => { const q = pose(p); if (q.r < .01) return; const [x, y, z, r] = at(p), b = beamA(q); if (b > .01) bill('beam', x, y, z, r * .85 * q.r, r * 3.4, [1, 1, 1, .75 * b]); sparks(q, i, (a, d, h, s) => bill('glow', x + a * r, y + h * r, z + d * r, s * r, s * r * 2, [1.6, 1.4, 1.2, 1])); burst(q, i, (a, d, h, s) => bill('gold', x + a * r, y + h * r, z + d * r, s * r, s * r * 2, [1, 1, 1, 1])) }); over(); g.depthMask(true) }} }

/* ---------- three.js games ---------- returns update(at), to be called once per drawn frame */
function three(THREE, scene) { const X = {}, tx = k => { if (!X[k]) { X[k] = new THREE.CanvasTexture(pic(k)); X[k].colorSpace = THREE.SRGBColorSpace } return X[k] }, G = new Map(), geo = new THREE.PlaneGeometry(2, 2);
  // all sparks (and all gold stars) of all portals are one draw each: instanced squares that turn to the camera in the shader
  const cloud = k => { const mt = new THREE.MeshBasicMaterial({map: tx(k), transparent: true, depthWrite: false, toneMapped: false, fog: false, blending: THREE.AdditiveBlending}); mt.onBeforeCompile = s => { s.vertexShader = s.vertexShader.replace('#include <project_vertex>', 'vec4 mvPosition = modelViewMatrix * vec4(instanceMatrix[3].xyz, 1.); mvPosition.xy += position.xy * instanceMatrix[0][0]; gl_Position = projectionMatrix * mvPosition;') }; mt.customProgramCacheKey = () => 'zpcloud';
    const o = new THREE.InstancedMesh(new THREE.PlaneGeometry(1, 1), mt, 48); o.count = 0; o.frustumCulled = false; o.renderOrder = 8; scene.add(o); return o }, C = {}, mx = new THREE.Matrix4();
  const dot = (k, x, y, z, s) => { const o = C[k] || (C[k] = cloud(k)); if (o.count >= 48) return; mx.makeScale(s, s, s).setPosition(x, y, z); o.setMatrixAt(o.count++, mx); o.instanceMatrix.needsUpdate = true };
  const mk = p => { const g = new THREE.Group(), m = {g}; const opt = (k, add) => ({map: tx(k), transparent: true, depthWrite: false, toneMapped: false, fog: false, blending: add ? THREE.AdditiveBlending : THREE.NormalBlending});
    [['glow', 'glow', 0], ['rune', 'rune', 0], ['a', 'swirl', 0], ['b', 'swirl', 1], ['ring', 'ring', 1]].forEach(([n, k, add], i) => { const o = m[n] = new THREE.Mesh(geo, new THREE.MeshBasicMaterial(opt(k, add))); o.rotation.x = -Math.PI / 2; o.position.y = i * .006; o.renderOrder = 3 + i; g.add(o) });
    m.beam = new THREE.Sprite(new THREE.SpriteMaterial(opt('beam', 1))); m.beam.center.set(.5, 0); m.beam.renderOrder = 8; g.add(m.beam);
    scene.add(g); G.set(p, m); return m };
  const drop = (p, m) => { scene.remove(m.g); m.g.traverse(o => { if (o.material) o.material.dispose() }); G.delete(p) };
  const run = function (at) { for (const k in C) C[k].count = 0; for (const [p, m] of [...G]) if (p._pz == null) drop(p, m);
    L.forEach((p, i) => { if (p._pz == null) return; const m = G.get(p) || mk(p), q = pose(p), [x, y, z, R] = at(p), r = Math.max(1e-3, R * q.r); m.g.visible = q.r > .01; m.g.position.set(x, y, z);
      m.glow.scale.setScalar(r * 2.1); m.glow.material.opacity = .7; m.rune.scale.setScalar(r * RUNE); m.rune.rotation.z = -T * .9; m.rune.material.opacity = runeA(q); m.a.scale.setScalar(r); m.a.rotation.z = T * 2.1; m.b.scale.setScalar(r * .7); m.b.rotation.z = T * 3.7; m.b.material.opacity = .35; m.ring.scale.setScalar(R * (1 + 1.3 * q.pop)); m.ring.material.opacity = q.pop > 0 ? 1 - q.pop : 0;
      m.beam.scale.set(R * 1.7 * q.r + .001, R * 3.4, 1); m.beam.material.opacity = .75 * beamA(q); burst(q, i, (a, d, h, s) => dot('gold', x + a * R, y + h * R, z + d * R, Math.max(.001, s * R * 2))); sparks(q, i, (a, d, h, s) => dot('glow', x + a * R, y + h * R, z + d * R, Math.max(.001, s * R * 2))) });
    for (const k in C) C[k].visible = C[k].count > 0 };
  /* one portal that is never shown keeps the pictures and shaders ready */
  run.warm = () => { const m = mk({}); G.clear(); m.g.visible = false; for (const k of ['gold', 'glow']) (C[k] || (C[k] = cloud(k))).visible = false };
  return run }

/* ---------- 2D canvases ---------- x,y = the player's feet, sq = how flat the floor looks (1 = seen from above) */
function img(c, k, x, y, r, sq, a, al) { if (al <= .01 || r <= .1) return; c.save(); c.globalAlpha = Math.min(1, al); c.translate(x, y); c.scale(1, sq); if (a) c.rotate(a); c.drawImage(pic(k), -r, -r, r * 2, r * 2); c.restore() }
function ground(c, p, x, y, R, sq = .45) { if (p._pz == null) return; const q = pose(p), r = R * q.r; if (q.r < .01) return; c.save(); c.shadowColor = 'transparent'; img(c, 'glow', x, y, r * 2.1, sq, 0, .7); img(c, 'rune', x, y, r * RUNE, sq, T * .9, runeA(q)); img(c, 'swirl', x, y, r, sq, T * -2.1, 1); c.globalCompositeOperation = 'lighter'; img(c, 'swirl', x, y, r * .7, sq, T * -3.7, .35); if (q.pop > 0) img(c, 'ring', x, y, R * (1 + 1.3 * q.pop), sq, 0, 1 - q.pop); c.restore() }
function air(c, p, x, y, R, sq = .45) { if (p._pz == null) return; const q = pose(p), b = beamA(q), w = R * .85 * q.r, i = L.indexOf(p); if (q.r < .01) return; c.save(); c.shadowColor = 'transparent'; c.globalCompositeOperation = 'lighter'; if (b > .01) { c.globalAlpha = .75 * b; c.drawImage(pic('beam'), x - w, y - R * 3.4, w * 2, R * 3.4) } sparks(q, i, (a, d, h, s) => img(c, 'glow', x + a * R, y + d * R * sq - h * R, s * R * 1.6, 1, 0, 1)); burst(q, i, (a, d, h, s) => img(c, 'gold', x + a * R, y + d * R * sq - h * R, s * R * 1.3, 1, 0, 1)); c.restore() }
/* wrap a player's 2D drawing: enter2d scales and lifts it around the feet; draw only when it returns true, then ctx.restore(). turn = flip the picture once on the way (not for drawings with text on them) */
function enter2d(c, p, x, y, lift, turn) { const q = pose(p); if (q.s < .02) return false; c.save(); if (p._pz != null) { c.translate(x, y - q.y * lift); c.scale(q.s * (turn && Math.cos(q.spin) < 0 ? -1 : 1), q.s); c.translate(-x, -y) } return true }

window.ZPORTAL = {open, step, clear, busy, part, pose, mat, gl, three, ground, air, enter2d, pic};
})();
