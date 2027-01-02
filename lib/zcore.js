/* GAMEZERA 3D mini game core (three.js).
   Shared by disco.html, tick.html and crown.html.
   Gives each game: a lit 3D world with a sky, the animated Blaze model for every player,
   joystick + buttons + keyboard, bots helpers, music + sound effects, HUD, pause and results.
   Text is written in Turkish; gz-i18n.js translates it to English / Portuguese at runtime. */
import * as THREE from './zthree.js';
import {GLTFLoader, SkeletonUtils, MeshoptDecoder} from './zthree.js';
import {dress, animateCostumes, wearOutfit, danceClip, warmLook} from './zcostume.js?v=196';
import {netplay} from './znplay.js?v=3';
export {THREE};

export const $ = s => document.querySelector(s);
export const ZG = (() => { try { return window.parent !== window && window.parent.ZG || null } catch (e) { return null } })();
export const SET = () => { try { return (ZG && ZG.settings && ZG.settings()) || {} } catch (e) { return {} } };
export const PARTY = !!(ZG && ZG.prank);   // started from the ZERA! PARTY board: one short round
export const buzz = p => { try { if (SET().vib !== false) navigator.vibrate && navigator.vibrate(p) } catch (e) {} };
export const LO = () => SET().gfx === 'lo';
export const COLS = ['#ff4fae', '#36d6ff', '#ffd23f', '#7dff5a'];
export const rnd = (a, b) => a + Math.random() * (b - a);
export const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
/* round things look round, corners stay sharp: every corner of a triangle soup takes the mean normal of the faces that meet there within the crease angle (cosine) */
export function smooth(g, crease = .72) { const p = g.attributes.position.array, n = p.length / 3, F = new Float32Array(n), N = new Float32Array(n * 3), at = new Map(), next = new Int32Array(n).fill(-1);
  for (let i = 0; i < n; i += 3) { const a = i * 3, ux = p[a + 3] - p[a], uy = p[a + 4] - p[a + 1], uz = p[a + 5] - p[a + 2], vx = p[a + 6] - p[a], vy = p[a + 7] - p[a + 1], vz = p[a + 8] - p[a + 2], x = uy * vz - uz * vy, y = uz * vx - ux * vz, z = ux * vy - uy * vx, l = Math.hypot(x, y, z) || 1; F[i] = x / l; F[i + 1] = y / l; F[i + 2] = z / l }
  for (let i = 0; i < n; i++) { const a = i * 3, k = (Math.round(p[a] * 500) + 60000) * 1.44e10 + (Math.round(p[a + 1] * 500) + 60000) * 120000 + Math.round(p[a + 2] * 500) + 60000, h = at.get(k); if (h !== undefined) next[i] = h; at.set(k, i) }
  for (const head of at.values()) for (let i = head; i >= 0; i = next[i]) { const f = i - i % 3, x = F[f], y = F[f + 1], z = F[f + 2]; let X = 0, Y = 0, Z = 0; for (let j = head; j >= 0; j = next[j]) { const q = j - j % 3; if (F[q] * x + F[q + 1] * y + F[q + 2] * z > crease) { X += F[q]; Y += F[q + 1]; Z += F[q + 2] } } const l = Math.hypot(X, Y, Z) || 1; N[i * 3] = X / l; N[i * 3 + 1] = Y / l; N[i * 3 + 2] = Z / l }
  g.setAttribute('normal', new THREE.BufferAttribute(N, 3)); return g }
export const DIFF = {easy: {n: 'Kolay', react: .55, sp: .82, smart: .35, g: 1}, normal: {n: 'Normal', react: .32, sp: .93, smart: .65, g: 1.4}, hard: {n: 'Zor', react: .16, sp: 1, smart: .92, g: 1.9}};
export function store(prefix) { return {get(k, d) { try { const v = localStorage.getItem(prefix + k); return v == null ? d : JSON.parse(v) } catch (e) { return d } }, set(k, v) { try { localStorage.setItem(prefix + k, JSON.stringify(v)) } catch (e) {} }} }

/* ---------- shared asset files ---------- */
const GZ = new Map();
const HUBL = () => { try { return window.parent !== window && window.parent.GZL8 || null } catch (e) { return null } };   // the hub's downloader: retries + timeouts
export function gza(id) { if (!GZ.has(id)) GZ.set(id, (HUBL() ? HUBL().asset(id) : fetch('as/' + id + '.txt').then(r => { if (!r.ok) throw new Error('asset ' + id); return r.text() })).catch(e => { GZ.delete(id); throw e })); return GZ.get(id) }
export const gzaURL = async (id, mime = 'image/webp') => 'data:' + mime + ';base64,' + await gza(id);
const b64buf = s => { const b = atob(s), u = new Uint8Array(b.length); for (let i = 0; i < b.length; i++) u[i] = b.charCodeAt(i); return u.buffer };
const loader = new GLTFLoader(); loader.setMeshoptDecoder(MeshoptDecoder);
async function tryBuf(src) { let err; for (let n = 0; n < 4; n++) try { const r = await fetch(src); if (!r.ok) throw new Error(src + ' ' + r.status); return await r.arrayBuffer() } catch (e) { err = e; await new Promise(r => setTimeout(r, 500 * 2 ** n)) } throw err }
export async function loadGLB(src) { // 'as:<id>' (shared base64 file) or a URL to a .glb
  const buf = src.startsWith('as:') ? b64buf(await gza(src.slice(3))) : await tryBuf(src);
  return new Promise((res, rej) => loader.parse(buf, '', res, rej)) }
/* painted art (ChatGPT) for the arenas; a missing picture gives null and the game keeps its plain colours */
export const loadImg = src => new Promise(r => { const i = new Image(); i.onload = () => r(i); i.onerror = () => r(null); i.src = src });
export async function loadTex(src, o = {}) { const i = await loadImg(src); if (!i) return null; const t = new THREE.Texture(i); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; if (o.repeat) t.wrapS = t.wrapT = THREE.RepeatWrapping; t.needsUpdate = true; return t }
/* one cell of a 2 x 2 sheet (0 1 / 2 3) put on a geometry */
export function cell(g, k, pad = .012) { const u = g.attributes.uv; for (let i = 0; i < u.count; i++) u.setXY(i, (k % 2 + pad + u.getX(i) * (1 - 2 * pad)) / 2, (1 - (k >> 1) + pad + u.getY(i) * (1 - 2 * pad)) / 2); return g }
/* the series' own team pennants (orange, purple, turquoise, red) swaying in the wind: list of [x, y, z, height, turn, team] */
export const FLAGS = 'a/3e8c5a1f1468.webp', SHEET = 'a/b2339e02f408.webp';
export function flags(W, tex, list) { if (!tex) return; const m = new THREE.MeshBasicMaterial({map: tex, transparent: true, alphaTest: .35, side: THREE.DoubleSide, color: '#d8d2cc'}), L = list.map(([x, y, z, h, ry = 0, k = 0]) => { const o = new THREE.Mesh(cell(new THREE.PlaneGeometry(1, 1).translate(0, -.5, 0), k, 0), m); o.position.set(x, y, z); o.scale.setScalar(h); o.rotation.order = 'YXZ'; o.rotation.y = ry; W.scene.add(o); return o }); W.upd.push((dt, t) => L.forEach((o, i) => { o.rotation.x = .07 * Math.sin(t * 1.3 + i * 1.7); o.rotation.z = .05 * Math.sin(t * 1.9 + i) })) }
/* a toothed wheel, radius about 1, lying in the XY plane */
export function cogGeo(teeth = 12, th = .22, hole = .42) { const s = new THREE.Shape(), n = teeth * 4; for (let i = 0; i < n; i++) { const a = (i + .5) / n * Math.PI * 2, r = i % 4 < 2 ? 1 : .82; s[i ? 'lineTo' : 'moveTo'](Math.cos(a) * r, Math.sin(a) * r) } s.closePath(); for (let k = 0; k < 5; k++) { const h = new THREE.Path(), a0 = k / 5 * Math.PI * 2, w = .46; h.moveTo(Math.cos(a0 - w) * .7, Math.sin(a0 - w) * .7); h.absarc(0, 0, .7, a0 - w, a0 + w, false); h.absarc(0, 0, hole * .72, a0 + w * .8, a0 - w * .8, true); s.holes.push(h) } const g = new THREE.ExtrudeGeometry(s, {depth: th, bevelEnabled: false, curveSegments: 5}); g.translate(0, 0, -th / 2); return g }
export const BLAZE = 'as:4d563a7a0a5b';
export const UIA = {base: '46d7a7078373', knob: '50803e9db9bf', pause: 'b9cd392e7639'};

/* ---------- audio ---------- */
let AC = null, OUT = null, MUSB = null;
export function ensureAC() { try { if (!AC) { AC = new (window.AudioContext || window.webkitAudioContext)(); const c = AC.createDynamicsCompressor(); c.threshold.value = -14; c.ratio.value = 4; c.connect(AC.destination); OUT = AC.createGain(); OUT.gain.value = .9; OUT.connect(c) } if (AC.state !== 'running') AC.resume() } catch (e) {} return AC }
const sfxV = () => { const s = SET(); return s.sfx === false ? 0 : (s.vol != null ? Math.max(.15, Math.min(1, s.vol)) : 1) };
const musV = () => { const s = SET(); return s.music === false ? 0 : (s.mv != null ? Math.max(.15, Math.min(1, s.mv)) : 1) };
export function tone(f0, f1, d, v, type = 'sine', dl = 0) { if (!AC || !sfxV() || NET.again('t' + (f0 | 0) + (f1 | 0) + d + dl, 170)) return; const t = AC.currentTime + dl, o = AC.createOscillator(), g = AC.createGain(); o.type = type; o.frequency.setValueAtTime(f0, t); o.frequency.exponentialRampToValueAtTime(Math.max(20, f1), t + d); g.gain.setValueAtTime(v * sfxV(), t); g.gain.exponentialRampToValueAtTime(.001, t + d); o.connect(g); g.connect(OUT); o.start(t); o.stop(t + d + .02) }
let NB = null; const nbuf = () => { if (!NB) { const n = AC.sampleRate, b = AC.createBuffer(1, n, n), x = b.getChannelData(0); for (let i = 0; i < n; i++) x[i] = Math.random() * 2 - 1; NB = b } return NB };
export function noise(d, f0, f1, v, type = 'lowpass', dl = 0, dest) { if (!AC || (!dest && !sfxV()) || !dest && NET.again('n' + (f0 | 0) + (f1 | 0) + type + d, 170)) return; const t = AC.currentTime + dl, s = AC.createBufferSource(); s.buffer = nbuf(); const f = AC.createBiquadFilter(); f.type = type; f.frequency.setValueAtTime(f0, t); f.frequency.exponentialRampToValueAtTime(Math.max(30, f1), t + d); const g = AC.createGain(); g.gain.setValueAtTime(v * (dest ? 1 : sfxV()), t); g.gain.exponentialRampToValueAtTime(.001, t + d); s.connect(f); f.connect(g); g.connect(dest || OUT); s.start(t, Math.random() * .5); s.stop(t + d + .02) }
export const SFX = {
  beep: hi => tone(hi ? 1046 : 660, hi ? 1046 : 660, .16, .14, 'square'),
  jump: () => tone(380, 760, .16, .12, 'triangle'),
  land: () => noise(.12, 600, 120, .25),
  dash: () => noise(.28, 500, 3200, .25, 'bandpass'),
  bonk: () => { noise(.2, 900, 120, .4); tone(190, 70, .2, .3) },
  pick: () => { tone(660, 990, .12, .14, 'triangle'); tone(990, 1320, .14, .1, 'triangle', .07) },
  coin: () => { tone(988, 988, .07, .1, 'square'); tone(1319, 1319, .16, .1, 'square', .07) },
  fall: () => tone(700, 90, .9, .16, 'sawtooth'),
  crack: () => noise(.18, 2500, 400, .22, 'highpass'),
  boom: () => { noise(1.1, 1800, 40, .9); tone(120, 30, .8, .5, 'sine') },
  win: () => { for (const [f, d] of [[523, 0], [659, .12], [784, .24], [1046, .36]]) tone(f, f, .4, .13, 'triangle', d) },
  lose: () => { tone(494, 466, .25, .14, 'square'); tone(440, 415, .25, .14, 'square', .25); tone(392, 300, .6, .14, 'square', .5) },
  tick: hi => tone(hi ? 1800 : 1300, hi ? 1800 : 1300, .04, .1, 'square'),
  whoosh: () => noise(.45, 300, 2400, .18, 'bandpass'),
};
/* the place itself can be heard under the music: crowd, lava, wind, gears or hum. crowd(k) makes the audience roar */
let AMB = null; const AMBS = {
  crowd: {n: [['bandpass', 520, .8, .12], ['bandpass', 1150, 1.2, .05]], lfo: [.23, .35], ev: [.9, 2.6, () => Math.random() < .3 ? tone(rnd(1500, 1900), rnd(2300, 2900), .28, .018, 'sine') : noise(.5, rnd(500, 700), rnd(800, 1300), .05, 'bandpass')]},
  lava: {n: [['lowpass', 170, .7, .3], ['bandpass', 420, 2, .03]], lfo: [.11, .4], ev: [.12, .7, () => Math.random() < .6 ? tone(rnd(90, 170), rnd(230, 420), rnd(.07, .15), .055, 'sine') : noise(.03, 3800, 1500, .05, 'highpass')]},
  wind: {n: [['bandpass', 430, 3.2, .16], ['bandpass', 900, 5, .05]], lfo: [.09, .75], ev: [2.5, 6, () => { for (let i = 0; i < 3; i++) tone(2093 + i * 330, 2093 + i * 330, .5, .012, 'sine', i * .11) }]},
  gears: {n: [['lowpass', 210, 1, .15]], lfo: [.5, .3], ev: [.5, .5, () => { AMB.k = !AMB.k; tone(AMB.k ? 2300 : 1700, AMB.k ? 1500 : 1100, .03, .035, 'square'); noise(.05, 2600, 900, .05, 'bandpass') }]},
  hum: {n: [['bandpass', 118, 9, .5], ['bandpass', 236, 12, .22]], lfo: [.17, .4], ev: [2, 5, () => tone(rnd(900, 1500), rnd(300, 600), .9, .014, 'triangle')]}};
export function ambient(kind) { stopAmb(); const A = AMBS[kind]; if (!A || !ensureAC() || !sfxV()) return; const g = AC.createGain(), t = AC.currentTime, S = []; g.gain.value = .0001; g.gain.exponentialRampToValueAtTime(sfxV(), t + 1.5); g.connect(OUT);
  const nb = nbuf(); A.n.forEach(([type, f, q, v], i) => { const s = AC.createBufferSource(), fl = AC.createBiquadFilter(), a = AC.createGain(), l = AC.createOscillator(), la = AC.createGain(); s.buffer = nb; s.loop = true; s.playbackRate.value = 1 - i * .13; fl.type = type; fl.frequency.value = f; fl.Q.value = q; a.gain.value = v; l.frequency.value = A.lfo[0] * (1 + i * .37); la.gain.value = v * A.lfo[1]; l.connect(la); la.connect(a.gain); s.connect(fl); fl.connect(a); a.connect(g); s.start(); l.start(); S.push(s, l) });
  const me = AMB = {g, S, k: 0, to: 0}, next = () => { me.to = setTimeout(() => { if (AMB !== me) return; if (!document.hidden && AC.state === 'running') A.ev[2](); next() }, rnd(A.ev[0], A.ev[1]) * 1000) }; next() }
function stopAmb() { if (!AMB) return; const a = AMB; AMB = null; clearTimeout(a.to); try { a.g.gain.cancelScheduledValues(AC.currentTime); a.g.gain.setTargetAtTime(.0001, AC.currentTime, .15); setTimeout(() => { for (const s of a.S) try { s.stop() } catch (e) {} a.g.disconnect() }, 800) } catch (e) {} }
export function crowd(k = 1) { noise(.9 + k * .9, 480, 900, .3 + .4 * k, 'bandpass'); noise(.5 + k * .8, 1200, 1700, .12 + .14 * k, 'bandpass', .06); if (k > .7) for (let i = 0; i < 3; i++) tone(rnd(480, 620), rnd(700, 900), rnd(.35, .6), .012, 'sawtooth', rnd(0, .25)) }
/* A small arranger: drums, bass, chords and a lead. Each game passes its own style. */
const SC = {maj: [0, 2, 4, 5, 7, 9, 11], min: [0, 2, 3, 5, 7, 8, 10], dor: [0, 2, 3, 5, 7, 9, 10], mix: [0, 2, 4, 5, 7, 9, 10]};
let MUSB_RATE = 1; export const rush = k => { MUSB_RATE = k };   // the last seconds play faster
export function music(st) {
  stopTune(); MUSB_RATE = 1; if (!ensureAC() || !musV()) return;
  const B = 60 / st.bpm / 4, sc = SC[st.scale || 'maj'], root = st.root || 57, bus = AC.createGain(); bus.gain.value = .0001; bus.gain.exponentialRampToValueAtTime(.42 * musV(), AC.currentTime + 1.2); bus.connect(OUT);
  const dly = AC.createDelay(1), fb = AC.createGain(), dl = AC.createGain(); dly.delayTime.value = B * 3; fb.gain.value = .28; dl.gain.value = .22; dly.connect(fb); fb.connect(dly); dly.connect(dl); dl.connect(bus);
  const nt = (deg, oct = 0) => { const n = sc.length, o = Math.floor(deg / n), d = ((deg % n) + n) % n; return root + sc[d] + 12 * (o + oct) };
  const hz = m => 440 * 2 ** ((m - 69) / 12);
  const voice = (m, t, d, v, type, cut, out = bus, det = 0) => { const o = AC.createOscillator(), f = AC.createBiquadFilter(), g = AC.createGain(); o.type = type; o.frequency.value = hz(m); o.detune.value = det; f.type = 'lowpass'; f.frequency.setValueAtTime(cut, t); f.frequency.exponentialRampToValueAtTime(Math.max(200, cut * .35), t + d); g.gain.setValueAtTime(.0001, t); g.gain.exponentialRampToValueAtTime(v, t + .012); g.gain.exponentialRampToValueAtTime(.0001, t + d); o.connect(f); f.connect(g); g.connect(out); o.start(t); o.stop(t + d + .05) };
  const kick = t => { const o = AC.createOscillator(), g = AC.createGain(); o.frequency.setValueAtTime(150, t); o.frequency.exponentialRampToValueAtTime(42, t + .14); g.gain.setValueAtTime(.95, t); g.gain.exponentialRampToValueAtTime(.001, t + .32); o.connect(g); g.connect(bus); o.start(t); o.stop(t + .35) };
  const NBUF = nbuf(), hit = (t, d, f, v, type) => { const s = AC.createBufferSource(); s.buffer = NBUF; const fl = AC.createBiquadFilter(); fl.type = type; fl.frequency.value = f; const g = AC.createGain(); g.gain.setValueAtTime(v, t); g.gain.exponentialRampToValueAtTime(.001, t + d); s.connect(fl); fl.connect(g); g.connect(bus); s.start(t, Math.random() * .5); s.stop(t + d + .02) };
  const snare = t => { hit(t, .18, 1800, .5, 'bandpass'); const o = AC.createOscillator(), g = AC.createGain(); o.frequency.setValueAtTime(220, t); o.frequency.exponentialRampToValueAtTime(140, t + .08); g.gain.setValueAtTime(.3, t); g.gain.exponentialRampToValueAtTime(.001, t + .1); o.connect(g); g.connect(bus); o.start(t); o.stop(t + .12) };
  const clap = t => { for (let k = 0; k < 3; k++) hit(t + k * .011, .12, 1300, .35, 'bandpass') };
  const hat = (t, o) => hit(t, o ? .14 : .04, 8000, o ? .16 : .12, 'highpass');
  // melody: a seeded motif per section, answered on the second half
  let seed = st.seed || 7; const R = () => ((seed = (seed * 16807) % 2147483647) / 2147483647);
  const motif = () => { const m = []; let d = 4; for (let i = 0; i < 16; i++) { const on = (i % 4 === 0) || R() < (st.busy || .45); if (!on) { m.push(null); continue } d += [-2, -1, -1, 1, 1, 2, 0, 3, -3][Math.floor(R() * 9)]; d = Math.max(0, Math.min(9, d)); m.push(d) } return m };
  const SECS = [motif(), motif(), motif()], prog = st.prog || [0, 5, 3, 4];
  let step = 0, t0 = AC.currentTime + .15;
  const tick = () => { while (t0 < AC.currentTime + .3) { const bar = Math.floor(step / 16), s = step % 16, part = Math.floor(bar / 4) % 4, ch = prog[bar % prog.length], t = t0;
      const intro = bar < 2, brk = part === 3 && bar % 4 >= 2;
      // drums
      const dp = st.drums || 'four';
      if (!brk) { if (dp === 'four' ? s % 4 === 0 : dp === 'half' ? (s === 0 || s === 10) : (s === 0 || s === 6 || s === 8)) kick(t);
        if (!intro && (s === 4 || s === 12)) (st.clap ? clap : snare)(t);
        if (!intro) hat(t, st.offhat && s % 4 === 2) } else if (s % 2 === 0) hat(t, 0);
      if (bar % 4 === 3 && s >= 12 && !intro) snare(t);
      // bass
      if (s % (st.bassRate || 2) === 0 && !(brk && s > 7)) { const pat = st.bassPat || [0, 0, 7, 0, 0, 12, 7, 0]; const iv = pat[(s / (st.bassRate || 2)) % pat.length]; voice(nt(ch, -2) + (iv === 7 ? 7 : iv === 12 ? 12 : 0) * (iv ? 1 : 0), t, B * (st.bassRate || 2) * .9, .34, 'sawtooth', 900) }
      // chords (stab or pad)
      if (st.stabs ? (s === 2 || s === 6 || s === 10 || s === 14) && !intro : s === 0) { const d = st.stabs ? B * 1.4 : B * 15; for (const k of [0, 2, 4]) for (const det of [-9, 9]) voice(nt(ch + k, -1), t, d, st.stabs ? .07 : .045, 'sawtooth', st.stabs ? 2600 : 1500, bus, det) }
      // lead
      if (!intro && !brk) { const m = SECS[part % 3][s]; if (m != null && (bar % 2 === 0 || s < 12)) { const deg = m + (bar % 4 === 1 ? 2 : 0) - (bar % 4 === 2 ? 1 : 0); const g = AC.createGain(); g.connect(bus); g.connect(dly); voice(nt(deg, st.leadOct || 0), t, B * 1.8, .12, st.lead || 'square', 3800, g) } }
      // arpeggio sparkle
      if (st.arp && s % 2 === 1 && !intro) voice(nt(ch + [0, 2, 4, 7][(s >> 1) % 4], 1), t, B * .9, .035, 'triangle', 5000, dly);
      t0 += B / MUSB_RATE; step++ } };
  MUSB = {bus, iv: setInterval(tick, 40)}; tick() }
export function stopMusic() { stopAmb(); stopTune() }
function stopTune() { if (MUSB) { clearInterval(MUSB.iv); const b = MUSB.bus; try { b.gain.cancelScheduledValues(AC.currentTime); b.gain.setValueAtTime(b.gain.value, AC.currentTime); b.gain.exponentialRampToValueAtTime(.0001, AC.currentTime + .4); setTimeout(() => { try { b.disconnect() } catch (e) {} }, 500) } catch (e) {} MUSB = null } }
document.addEventListener('visibilitychange', () => { try { if (!AC) return; if (document.hidden) AC.suspend(); else AC.resume() } catch (e) {} });

/* ---------- DOM shell ---------- */
export function shell(cfg) {
  const lsP = store(cfg.key + ':');
  document.title = cfg.title;
  document.body.insertAdjacentHTML('beforeend', `
<canvas id="c3"></canvas><div id="lbl"></div><div id="flash"></div>
<div id="menu" class="scr on"><button id="back">‹ GAMEZERA</button><img class="mlogo" alt="${cfg.title}" src="${cfg.logo}">
<div class="row" id="diffs"></div><div class="row" id="chars"></div><div class="row" id="hues"></div><button class="go" id="start"><i class="zi zpl"></i><span>OYNA</span></button><div id="ld"></div><button class="chip hwb" id="hwb"><i class="zi zq"></i><span>Nasıl oynanır?</span></button></div>
<div id="hwo" class="ov"><div class="card hwc"><b style="font-size:22px">Nasıl oynanır?</b><div id="hwp"></div><div class="help">${cfg.help}</div><button class="go" id="hwx">TAMAM</button></div></div>
<div id="ui"><div id="hud"></div><button id="q" aria-label="Duraklat"></button><div id="joy"><div id="knob"></div></div><div id="btns"></div></div>
<div id="ban"><b id="bt"></b><small id="bs"></small></div>
<div id="pause" class="ov"><div class="card"><img class="pzz" alt="" loading="lazy" src="a/669ceca4600b.webp"><b style="font-size:22px">Duraklatıldı</b><button class="btn2" id="pgo"><i class="zi zpl"></i><span>Devam et</span></button><button class="btn2" id="prs"><i class="zi zre"></i><span>Yeniden başla</span></button><button class="btn2" id="phw"><i class="zi zq"></i><span>Nasıl oynanır?</span></button><button class="btn2" id="pmenu"><i class="zi zho"></i><span>Menü</span></button></div></div>
<div id="game" style="display:none"></div>
<div id="res" class="scr"><h2 id="rt">ŞAMPİYON!</h2><div class="pod" id="pod"></div><div class="gold" id="rg"></div><div class="row"><button class="go" id="again">TEKRAR OYNA</button><button class="go alt" id="tomenu">MENÜ</button></div></div>`);
  // rules open on their own card: the hub's three pictures when there are some, then the text
  // the how-to text, already in the player's language, becomes one short line per tip with the button names in gold
  const tips = () => { const h = $('#hwo .help'); if (!h || h.querySelector('i')) return; const L = h.textContent.trim().split(/(?<=[.!?])\s+/); if (L.length < 3) return; h.textContent = ''; h.classList.add('tips'); for (const s of L) { const r = document.createElement('i'); s.split(/(\p{Lu}{4,}(?:\s\p{Lu}{2,})*)/u).forEach((t, k) => { if (!t) return; const e = document.createElement(k % 2 ? 'b' : 'span'); e.textContent = t; r.append(e) }); h.append(r) } };
  $('#phw').onclick = () => $('#hwb').onclick();
  $('#hwb').onclick = () => { try { $('#hwp').innerHTML = (window.parent !== window && window.parent.gzHowRow && window.parent.gzHowRow()) || '' } catch (e) {} tips(); $('#hwo').classList.add('on') }; $('#hwx').onclick = () => $('#hwo').classList.remove('on');
  if (cfg.menuBg) document.getElementById('menu').style.setProperty("--mbg", `url("${new URL(cfg.menuBg, document.baseURI).href}")`);
  let diff = lsP.get('diff', 'normal'); if (!DIFF[diff]) diff = 'normal';
  const drawD = () => { $('#diffs').innerHTML = Object.keys(DIFF).map(k => `<button class="chip ${k === diff ? 'on' : ''}" data-d="${k}">${DIFF[k].n}</button>`).join('') }; drawD();
  // character + body color pickers (hidden while there is only one character)
  const drawC = () => { const L = myLook(); $('#chars').innerHTML = Object.keys(CHARS).length < 2 ? '' : Object.entries(CHARS).map(([k, c]) => `<button class="chip chc ${k === L.ch ? 'on' : ''}" data-c="${k}"><img alt="" src="${c.img}">${c.n}</button>`).join('');
    $('#hues').innerHTML = CHARS[L.ch].tint ? HUES.map(h => `<button class="hue ${Math.abs(h - L.hue) < .001 ? 'on' : ''}" data-h="${h}" aria-label="renk" style="background:${hueCss(h)}"></button>`).join('') : '' };
  drawC();
  $('#chars').onclick = e => { const b = e.target.closest('[data-c]'); if (b) { setLook('ch', b.dataset.c); drawC(); if (b.dataset.c !== 'blaze') charGLB(b.dataset.c).catch(() => {}) } };
  $('#hues').onclick = e => { const b = e.target.closest('[data-h]'); if (b) { setLook('hue', +b.dataset.h); drawC() } };
  $('#diffs').onclick = e => { const b = e.target.closest('[data-d]'); if (b) { diff = b.dataset.d; lsP.set('diff', diff); drawD() } };
  $('#btns').innerHTML = (cfg.buttons || []).map(b => `<div class="ab ${b.cls || b.id}${b.big ? ' big' : ''}" id="b_${b.id}"><i>${b.icon}</i>${b.label}<span class="cd"></span></div>`).join('');
  // skin the joystick and pause button with the shared game art
  gzaURL(UIA.base).then(u => $('#joy').style.setProperty('--jb', `url(${u})`)).catch(() => {});
  gzaURL(UIA.knob).then(u => $('#knob').style.setProperty('--jk', `url(${u})`)).catch(() => {});
  gzaURL(UIA.pause).then(u => { $('#q').style.setProperty('--pz', `url(${u})`); $('#q').style.border = '0'; $('#q').style.background = `url(${u}) center/contain no-repeat` }).catch(() => { $('#q').textContent = 'II' });
  const S = {diff: () => diff, D: () => DIFF[diff], ls: lsP};
  return S }
export function show(id) { for (const s of document.querySelectorAll('.scr')) s.classList.toggle('on', s.id === id); const g = id === 'game'; $('#ui').classList.toggle('on', g); $('#game').classList.toggle('on', g); $('#lbl').style.display = g ? '' : 'none'; if (!g) { gzNote.off(); $('#pause').classList.remove('on') } }
export function banner(t, sub = '', ms = 1400) { if (NET.again('b' + t, 1200)) return; gzNote(t, sub, ms, document.body.classList.contains('fin') ? 'end' : '') }   // lib/ztext.js
export function flash(a = .7) { const f = $('#flash'); f.style.transition = 'none'; f.style.opacity = a; requestAnimationFrame(() => { f.style.transition = 'opacity .35s'; f.style.opacity = 0 }) }

/* ---------- input ---------- */
export const IN = {x: 0, y: 0, pressed: {}, held: {}, K: {}};
export function initInput(btns, busy) {   // busy(): true while taps on the picture mean something else
  const joy = $('#joy'), knob = $('#knob');
  if (window.GZT && GZT.stick) GZT.stick({joy, knob, busy, start: ensureAC, move: (x, y) => { IN.x = x; IN.y = y }, end: () => { IN.x = IN.y = 0 }});
  for (const b of btns) { const el = $('#b_' + b.id); if (!el) continue;
    el.addEventListener('pointerdown', e => { e.preventDefault(); ensureAC(); IN.pressed[b.id] = 1; IN.held[b.id] = 1; el.classList.add('press') });
    const up = () => { IN.held[b.id] = 0; el.classList.remove('press') }; el.addEventListener('pointerup', up); el.addEventListener('pointercancel', up); el.addEventListener('pointerleave', up) }
  const keyMap = {}; for (const b of btns) for (const k of b.keys || []) keyMap[k] = b.id;
  addEventListener('keydown', e => { if (e.repeat) return; IN.K[e.code] = 1; const id = keyMap[e.code]; if (id) { IN.pressed[id] = 1; IN.held[id] = 1; e.preventDefault() } if (e.code === 'Escape' && window.__zpause) window.__zpause() });
  addEventListener('keyup', e => { IN.K[e.code] = 0; const id = keyMap[e.code]; if (id) IN.held[id] = 0 });
  addEventListener('blur', () => { IN.K = {}; IN.x = IN.y = 0 }) }
/* online (lib/znplay.js): ctl(p) says who moves this player: 0 the computer, 1 a person, 2 a friend's runner that only repeats p.nk. After ctl(p) stick(), took() and held() answer for that person */
export const NET = netplay({IN, stick: () => myStick(), emote: (p, k) => emote(p, k), you: () => ({tr: 'SEN', en: 'YOU', pt: 'VOCÊ'}[(window.GZI18N && GZI18N.lang) || 'tr'] || 'YOU'), wait: on => netWait(on), left: n => banner(n, {tr: 'oyundan çıktı', en: 'left the match', pt: 'saiu da partida'}[(window.GZI18N && GZI18N.lang) || 'tr'], 1500), go: () => NETGO.go(), tryGo: () => NETGO.tryGo()});
const NETGO = {go() {}, tryGo() {}};
export const ctl = p => NET.ctl(p), human = p => NET.human(p);   // human: this player or a friend, not a bot
export const held = id => NET.cur ? !!NET.cur.held[id] : !!IN.held[id];
export const seat = (M, i) => M.ps[i] && M.ps[i].i === i ? M.ps[i] : M.ps.find(p => p.i === i);   // M.ps[0] is always the player on this device, a seat number is not
let netW = null; function netWait(on) { if (!on && !netW) return; if (!netW) { netW = document.createElement('div'); netW.style.cssText = 'position:fixed;left:50%;top:42%;transform:translate(-50%,-50%);z-index:50;padding:12px 20px;border-radius:18px;background:rgba(18,8,46,.86);color:#fff;font:800 16px GZT,GZE,system-ui,sans-serif;text-align:center;pointer-events:none'; document.body.append(netW) } netW.style.display = on ? '' : 'none'; if (on) netW.textContent = {tr: 'Bağlantı bekleniyor…', en: 'Waiting for the connection…', pt: 'Aguardando a conexão…'}[(window.GZI18N && GZI18N.lang) || 'tr'] }
export function stick() { if (NET.cur) return [NET.cur.x, NET.cur.y]; return myStick() }
function myStick() { const K = IN.K; let x = IN.x + ((K.ArrowRight || K.KeyD) ? 1 : 0) - ((K.ArrowLeft || K.KeyA) ? 1 : 0), y = IN.y + ((K.ArrowDown || K.KeyS) ? 1 : 0) - ((K.ArrowUp || K.KeyW) ? 1 : 0); const l = Math.hypot(x, y); if (l > 1) { x /= l; y /= l } return [x, y] }
export function took(id) { const q = NET.cur; if (q) { const v = q.pressed[id]; q.pressed[id] = 0; return !!v } const v = IN.pressed[id]; IN.pressed[id] = 0; if (v && NET.on && !NET.host) NET.count(id); return !!v }
export function cooldown(id, k) { const e = $('#b_' + id + ' .cd'); if (e) e.style.transform = `scaleY(${clamp(k, 0, 1)})` }

/* ---------- 3D world ---------- */
const NOGEO = new THREE.BufferGeometry();   // left on a baked mesh that still carries children
const QS = store('zc3d:');   // the quality step this machine needed, remembered for three days
export const TOUCH = !!(window.matchMedia && matchMedia('(pointer: coarse)').matches);
/* sharpness of the picture: never more points than the screen has. Phones have small dense screens, so they get more points per
   inch but fewer in all. Each quality step below then takes a share of that. */
const STEP = [1, .85, .72, .72, .6], sharp = (q, hi) => Math.max(.6, Math.min(devicePixelRatio || 1, LO() ? 1 : TOUCH ? (hi ? 2.6 : 2) : hi ? 2 : 1.75, Math.sqrt((TOUCH ? 1.4e6 : 3.7e6) * (hi ? 1.65 : 1) / (innerWidth * innerHeight))) * STEP[q || 0]);
export class World {
  constructor(o = {}) {
    const lo = LO(), cv = $('#c3');
    this.r = new THREE.WebGLRenderer({canvas: cv, antialias: !lo, powerPreference: 'high-performance'});
    this.r.debug.checkShaderErrors = !!window.GZDEV;   // asking for the log makes the browser wait for each shader
    this.r.setPixelRatio(sharp(0)); this.r.outputColorSpace = THREE.SRGBColorSpace; this.r.toneMapping = THREE.ACESFilmicToneMapping; this.r.toneMappingExposure = o.exposure || 1.05;
    this.r.shadowMap.enabled = !lo; this.r.shadowMap.type = THREE.PCFShadowMap;
    this.scene = new THREE.Scene(); this.scene.background = new THREE.Color(o.bg || '#6a4fc0');
    if (o.fog) this.scene.fog = new THREE.Fog(o.fog[0], o.fog[1], o.fog[2]);
    this.cam = new THREE.PerspectiveCamera(o.fov || 46, 1, .3, 400);
    this.hemi = new THREE.HemisphereLight(o.sky || '#cfe6ff', o.ground || '#5a3a6a', o.hemiI || 1.15); this.scene.add(this.hemi); this.rimC = {value: new THREE.Color()};
    const sun = this.sun = new THREE.DirectionalLight(o.sunC || '#fff1d6', o.sunI || 2.4); sun.position.set(...(o.sunPos || [14, 26, 10])); sun.castShadow = !lo; const sz = o.shadowSize || 18;
    Object.assign(sun.shadow.camera, {left: -sz, right: sz, top: sz, bottom: -sz, near: 1, far: 90}); sun.shadow.mapSize.set(innerWidth > 900 ? 2048 : 1024, innerWidth > 900 ? 2048 : 1024); sun.shadow.bias = -.0006; sun.shadow.normalBias = .03; this.scene.add(sun); this.scene.add(sun.target);
    this.camT = new THREE.Vector3(); this.camP = new THREE.Vector3(...(o.camStart || [0, 18, 18])); this.camOff = new THREE.Vector3(...(o.camOff || [0, 15, 12])); this.shakeK = 0; this.tm = 0;
    this.resize(); addEventListener('resize', () => this.resize()); this.mixers = []; this.heads = []; this.upd = [];
    if (o.skyImg) this.setSky(o.skyImg, o.skyEnv !== false); else if (o.grad) this.gradSky(o.grad, o.skyEnv !== false);
  }
  // painted gradient sky dome with a soft sun glow, also used as the reflection environment
  gradSky([top, mid, bot, glow = '#fff3c4'], env) {
    const mat = new THREE.ShaderMaterial({side: THREE.BackSide, depthWrite: false, fog: false, uniforms: {t: {value: new THREE.Color(top)}, m: {value: new THREE.Color(mid)}, b: {value: new THREE.Color(bot)}, g: {value: new THREE.Color(glow)}, sd: {value: new THREE.Vector3(.45, .35, -.82).normalize()}},
      vertexShader: 'varying vec3 vd; void main(){ vd = normalize(position); vec4 p = modelViewMatrix * vec4(position, 1.); gl_Position = projectionMatrix * p; gl_Position.z = gl_Position.w * .99999; }',
      fragmentShader: 'uniform vec3 t, m, b, g, sd; varying vec3 vd; void main(){ float h = vd.y; vec3 c = h > 0. ? mix(m, t, pow(clamp(h, 0., 1.), .7)) : mix(m, b, pow(clamp(-h, 0., 1.), .5)); float s = max(dot(normalize(vd), sd), 0.); c += g * (pow(s, 24.) * .9 + pow(s, 4.) * .18); gl_FragColor = vec4(c, 1.);\n#include <colorspace_fragment>\n}'});
    const dome = new THREE.Mesh(new THREE.SphereGeometry(300, 32, 16), mat); dome.renderOrder = -10; dome.frustumCulled = false;
    if (env) { const sc = new THREE.Scene(); sc.add(dome.clone()); const pm = new THREE.PMREMGenerator(this.r); this.scene.environment = pm.fromScene(sc, .04).texture; this.scene.environmentIntensity = .6; pm.dispose() }
    this.scene.add(dome); this.dome = dome; this.scene.background = null;
    this.upd.push(() => dome.position.copy(this.cam.position)) }
  setSky(url, env) { new THREE.TextureLoader().load(url, t => { t.mapping = THREE.EquirectangularReflectionMapping; t.colorSpace = THREE.SRGBColorSpace; this.scene.background = t; if (env) { const pm = new THREE.PMREMGenerator(this.r); this.scene.environment = pm.fromEquirectangular(t).texture; this.scene.environmentIntensity = .55; pm.dispose() } }) }
  resize() { const w = innerWidth, h = innerHeight; this.r.setPixelRatio(sharp(this.q, this.hi)); this.r.setSize(w, h, false); this.cam.aspect = w / h; this.portrait = h > w; this.cam.fov = this.portrait ? 62 : 46; this.cam.updateProjectionMatrix(); this.W = w; this.H = h }
  /* a machine with power to spare gets a sharper picture and finer shadows. Behind the loading picture the finished arena is drawn and waited for; only when that
     takes a small part of a frame (at most 4.5 ms) is the step taken. The first slow second of a match takes it back for three days (pace) */
  spare() { const no = QS.get('nohi', 0); if (this.q || LO() || Date.now() - no < 2592e5) return; const gl = this.r.getContext(), px = new Uint8Array(4), one = () => { const t = performance.now(); this.r.shadowMap.needsUpdate = true; this.r.render(this.scene, this.cam); gl.readPixels(0, 0, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, px); return performance.now() - t };
    one(); if (one() > 7) return; const a = [one(), one(), one(), one(), one()].sort((x, y) => x - y); if (a[3] < 4.5) this.fine(1) }
  fine(on) { this.hi = on; const s = this.sun.shadow, n = on || innerWidth > 900 ? 2048 : 1024; if (s.mapSize.x !== n) { s.mapSize.set(n, n); if (s.map) { s.map.dispose(); s.map = null } this.sf = 0 } this.resize() }
  /* quality steps: 1 and 2 fewer points (shadows drawn every third frame), 3 no shadows or extra lamps, 4 fewer points still */
  tune(q) { const was = this.q || 0, lo = LO(); this.q = q; this.resize(); if (lo || was > 2 === q > 2) return;
    /* other lamps mean other shaders for every material: build them in the background first, a switch on the spot froze the match for half a second */
    const lamps = on => { this.sun.castShadow = on; this.scene.traverse(o => { if (o.isPointLight && o.userData.extra) o.visible = on }) }, on = q < 3, n = this.tn = (this.tn || 0) + 1, now = this.sun.castShadow, seen = new Set(), todo = [], pr = this.r.properties; let L = []; if (!CTX || !CTX.M) return lamps(on); if (now === on) return;   // the step before was still waiting for its shaders: it is called off, nothing has changed on the screen
    this.scene.traverseVisible(o => { const m = o.material; if (m && !seen.has(m) && !Array.isArray(m)) { seen.add(m); todo.push(o) } }); const t0 = performance.now(), late = () => performance.now() - t0 > 8000;
    const go = () => { if (n !== this.tn) return; const o = todo.pop();
      if (o && !late()) { if (o.parent) { const kids = o.children; o.children = []; lamps(on); try { this.r.compile(o, this.cam, this.scene); const g = pr.get(o.material).currentProgram; if (g) L.push(g) } catch (e) {} lamps(!on); o.children = kids } setTimeout(go, 30); return }
      L = L.filter(g => !g.isReady()); if (L.length && !late()) setTimeout(go, 40); else lamps(on) }; setTimeout(go, 40) }
  /* three.js throws a shader away with the last thing that used it, and builds it again for the next one: a hitch at every explosion. Here they stay */
  pin() { const L = this.r.info.programs; if (!L || L.length === this.pn) return; for (const p of L) if (!p.zpin) { p.zpin = 1; p.usedTimes++ } this.pn = L.length }
  /* called every frame of a match with the real frame time in ms. Below about 51 frames a second it takes a step down; after some
     calm seconds it tries the better step again, at most twice. If going down did not help (a screen locked to 30), it goes back. */
  pace(ms) { if (ms > 1000) return; this.pin(); if (this.pl) return; const P = this.pc || (this.pc = {n: -20, t: 0, ok: 0, bad: [0, 0, 0, 0, 0], a0: 0}); if (++P.n < 1) return; P.t += Math.min(ms, 120); if (P.n < 20 || P.t < 1200) return;
    const a = P.t / P.n, q = this.q || 0, to = n => { this.tune(n); P.n = -15; P.ok = 0; QS.set('q2', {q: n, t: Date.now()}) }; P.t = 0; P.n = 0;
    if (a > (q > 2 ? 30 : 19.5)) { P.ok = 0; if (this.hi) { this.fine(0); P.n = -15; QS.set('nohi', Date.now()); return } if (!P.a0) P.a0 = a; if (q > 2 && a > P.a0 * .92) { this.pl = 1; to(1); return } if (q < 4) { P.bad[q]++; to(q + 1) } }
    else if (a < 17.8 && q > 0 && P.bad[q - 1] < 2) { if (++P.ok > 6) { P.a0 = 0; to(q - 1) } } else P.ok = 0 }
  /* Join the scenery that never moves into one mesh per material, so a detailed arena costs a few draw calls.
     Call it once, right after the fixed scenery is built and before anything that moves, hides or fades is added.
     Whatever must stay separate: set userData.live = true on it (or on its parent). */
  bake(root = this.scene) { root.updateMatrixWorld(true); const by = new Map(), v = new THREE.Vector3(), nm = new THREE.Matrix3();
    const walk = o => { if (o.userData.live || !o.visible || o === this.dome) return; for (const c of o.children) walk(c);
      const g = o.geometry, m = o.material; if (!o.isMesh || o.isSkinnedMesh || o.isInstancedMesh || !g || Array.isArray(m) || m.isShaderMaterial || g.morphAttributes.position || !g.attributes.normal || g.drawRange.count !== Infinity) return;
      if (g.attributes.position.count > 6000 || (m.normalMap && g.attributes.tangent)) return;
      const k = [m.uuid, o.castShadow, o.receiveShadow, o.renderOrder, !!g.attributes.uv, !!g.attributes.color].join(); let l = by.get(k); if (!l) by.set(k, l = []); l.push(o) }; walk(root);
    let n = 0; for (const l of by.values()) { if (l.length < 3) continue; const f = l[0], uv = !!f.geometry.attributes.uv, col = !!f.geometry.attributes.color; let vc = 0, ic = 0; for (const o of l) { vc += o.geometry.attributes.position.count; ic += o.geometry.index ? o.geometry.index.count : o.geometry.attributes.position.count }
      const P = new Float32Array(vc * 3), N = new Float32Array(vc * 3), U = uv && new Float32Array(vc * 2), C = col && new Float32Array(vc * 3), I = vc > 65535 ? new Uint32Array(ic) : new Uint16Array(ic); let b = 0, q = 0;
      for (const o of l) { const g = o.geometry, a = g.attributes, c = a.position.count, flip = o.matrixWorld.determinant() < 0; nm.getNormalMatrix(o.matrixWorld);
        for (let i = 0; i < c; i++) { v.fromBufferAttribute(a.position, i).applyMatrix4(o.matrixWorld).toArray(P, (b + i) * 3); v.fromBufferAttribute(a.normal, i).applyMatrix3(nm).normalize().toArray(N, (b + i) * 3); if (uv) { U[(b + i) * 2] = a.uv.getX(i); U[(b + i) * 2 + 1] = a.uv.getY(i) } if (col) { C[(b + i) * 3] = a.color.getX(i); C[(b + i) * 3 + 1] = a.color.getY(i); C[(b + i) * 3 + 2] = a.color.getZ(i) } }
        const ix = g.index, t = ix ? ix.count : c; for (let i = 0; i < t; i += 3) { const x = [0, 1, 2].map(j => b + (ix ? ix.getX(i + j) : i + j)); if (flip) x.reverse(); I.set(x, q); q += 3 } b += c }
      const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(P, 3)); g.setAttribute('normal', new THREE.BufferAttribute(N, 3)); if (uv) g.setAttribute('uv', new THREE.BufferAttribute(U, 2)); if (col) g.setAttribute('color', new THREE.BufferAttribute(C, 3)); g.setIndex(new THREE.BufferAttribute(I, 1));
      const m = new THREE.Mesh(g, f.material); m.castShadow = f.castShadow; m.receiveShadow = f.receiveShadow; m.renderOrder = f.renderOrder; m.matrixAutoUpdate = false; m.userData.live = true; this.scene.add(m);
      for (const o of l) { n++; if (o.children.length) o.geometry = NOGEO; else o.removeFromParent() } }
    return n }
  shake(k) { this.shakeK = Math.max(this.shakeK, k) }
  follow(x, z, dt, k = 3, zoom = 1, y = 0) { this.camT.x += (x - this.camT.x) * Math.min(1, dt * k); this.camT.z += (z - this.camT.z) * Math.min(1, dt * k); this.camT.y += (y - this.camT.y) * Math.min(1, dt * k * .8); const off = this.camOff.clone().multiplyScalar(zoom * (this.portrait ? 1.28 : 1)); const want = this.camT.clone().add(off); this.camP.lerp(want, Math.min(1, dt * k)); this.cam.position.copy(this.camP); if (this.shakeK > 0) { this.cam.position.x += rnd(-1, 1) * this.shakeK * .35; this.cam.position.y += rnd(-1, 1) * this.shakeK * .35; this.shakeK = Math.max(0, this.shakeK - dt * 2.2) } this.cam.lookAt(this.camT.x, this.camT.y + .6, this.camT.z); this.sun.position.set(this.camT.x + 14, this.camT.y + 26, this.camT.z + 10); this.sun.target.position.set(this.camT.x, this.camT.y, this.camT.z) }
  proj(v) { const p = v.clone().project(this.cam); return [(p.x * .5 + .5) * this.W, (-p.y * .5 + .5) * this.H, p.z < 1] }
  render(dt) { this.tm += dt; for (const a of this.heads) { a.hd.quaternion.copy(a.hq); a.blend(dt) } for (const m of this.mixers) m.update(dt); for (const a of this.heads) glance(a, dt); if (this.stage) { this.stage.step(dt); FX.update(dt, this); flair(dt, this.stage.scene, this.stage.cam); this.r.render(this.stage.scene, this.stage.cam); return } for (const f of this.upd) f(dt, this.tm); FX.update(dt, this); const sm = this.r.shadowMap; sm.autoUpdate = false; this.sf = (this.sf || 0) + 1; sm.needsUpdate = this.sf < 3 || this.sf % (this.q ? 3 : 2) === 0;   // shadows cost about as much as the picture itself, nobody sees them skip a frame
     this.rimC.value.copy(this.hemi.color).multiplyScalar(.85 * Math.min(1.6, this.hemi.intensity));    flair(dt, this.scene, this.cam); this.r.render(this.scene, this.cam) }
}

/* ---------- models ---------- */
let BZ = null; export async function blaze() { if (!BZ) BZ = loadGLB(BLAZE).catch(e => { BZ = null; throw e }); return BZ }
/* Playable 3D characters. The id stays 'blaze' so saved profiles keep working; the model is
   Zera, the orange-haired boy, carrying Blaze's 20 animation clips (tools/rig/add_clips.py).
   Extra characters share that skeleton, ship only mesh + texture and load only when picked. */
export const CHARS = {
  blaze: {n: 'Zera', src: BLAZE, img: 'gzc/zera.jpg'},
};
export const HUES = [0, -.12, -.24, .55, .45, .3, .1]; // Pofi body colors (turns of hue from his orange)
const CG = {}; export function charGLB(id) { if (!CHARS[id] || id === 'blaze') return blaze(); return CG[id] || (CG[id] = loadGLB(CHARS[id].src).catch(e => { delete CG[id]; throw e })) }
const LOOK = store('zc3d:');
/* what the player wears: chosen character + body color, and the accessories equipped in the hub shop */
export function myLook() { let acc = []; try { acc = ((ZG && ZG.acc && ZG.acc()) || []).map(a => a.id) } catch (e) {}
  if (!acc.length) acc = LOOK.get('acc', []); const ch = LOOK.get('ch', 'blaze'); return {ch: CHARS[ch] ? ch : 'blaze', hue: LOOK.get('hue', 0), acc} }
export function setLook(k, v) { LOOK.set(k, v) }
/* swatch color: same hue rotation the body shader does, applied to Pofi's orange */
function hueCss(h) { const c = [.94, .62, .3], a = h * Math.PI * 2, k = 1 / Math.sqrt(3), d = (c[0] + c[1] + c[2]) * k, co = Math.cos(a), si = Math.sin(a);
  const cr = [k * (c[2] - c[1]), k * (c[0] - c[2]), k * (c[1] - c[0])]; return 'rgb(' + c.map((v, i) => Math.round(255 * Math.max(0, Math.min(1, v * co + cr[i] * si + k * d * (1 - co))))).join(',') + ')' }
let ME = null; // {gltf, acc, hue} for player 1, set before each round
async function prepMe() { const L = myLook(); let g = null; if (L.ch !== 'blaze') g = await charGLB(L.ch).catch(() => null); ME = {gltf: g, acc: L.acc, hue: g && CHARS[L.ch].tint ? L.hue : null} }
const AN = {idle: 'idle', run: 'run', walk: 'walk', jump: 'zıplama', dash: 'dash', hit: 'get hit', stun: 'stunned', dizzy: 'dizzy', fall: 'fall down + get up', win: 'victory', cheer: 'cheer', lose: 'kaybetme', sad: 'sad', push: 'push', throw: 'throw', taunt: 'taunt', wave: 'wave', pick: 'yerden alma', punch: 'jump punch', kazan: 'kazanma'};
const ONCE = new Set(['jump', 'dash', 'hit', 'fall', 'push', 'throw', 'pick', 'punch', 'wave']);
/* the dark spot under the feet: darkest between the shoes, gone at the rim */
function softDisc() { const R = [0, .16, .3, .44, .6], K = [1, .86, .5, .18, 0], n = 20, P = [], C = [], I = []; R.forEach((r, k) => { for (let i = 0; i < n; i++) { const a = i / n * Math.PI * 2; P.push(Math.cos(a) * r, Math.sin(a) * r, 0); C.push(1, 1, 1, K[k]); if (k) { const j = (i + 1) % n, b = (k - 1) * n, c = k * n; I.push(b + i, c + i, c + j, b + i, c + j, b + j) } } }); const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('color', new THREE.Float32BufferAttribute(C, 4)); g.setIndex(I); return g }
const AVG = {ring: new THREE.RingGeometry(.46, .62, 40), sh: softDisc(), cone: new THREE.ConeGeometry(.17, .3, 4), halo: new THREE.TorusGeometry(.3, .05, 8, 28)};   // shared by every player of every match
/* a soft edge of sky light around every player: lifts the characters off the floor and is strongest on dark clothes, which used to sink into dark floors. One shared colour per world, taken from its sky lamp. */
function rimLit(m, w) { if (!w.rimC || !(m.isMeshStandardMaterial || m.isMeshLambertMaterial || m.isMeshPhongMaterial || m.isMeshToonMaterial)) return m;
  m.onBeforeCompile = s => { s.uniforms.rimC = w.rimC; s.fragmentShader = 'uniform vec3 rimC;\n' + s.fragmentShader.replace('#include <opaque_fragment>', 'float rimK = 1. - saturate(dot(normal, isOrthographic ? vec3(0., 0., 1.) : normalize(vViewPosition))); rimK = smoothstep(.5, .95, rimK) * (.25 + .75 * saturate(normal.y * .6 + .5)); outgoingLight += rimC * rimK * (.75 - .55 * max(diffuseColor.r, max(diffuseColor.g, diffuseColor.b)));\n#include <opaque_fragment>') };
  m.customProgramCacheKey = () => 'rim'; return m }
/* polished metal for a few instructions per pixel: a made-up room (warm lamps above, dark horizon, a light floor) mirrored in the surface. Works on top of any lit material; `gold` keeps it to the yellowish vertex colours of a mixed mesh. */
export function metal(m, k = 1, gold = false) { const old = m.onBeforeCompile, key = m.customProgramCacheKey ? m.customProgramCacheKey.call(m) : '';
  m.onBeforeCompile = (s, r) => { if (old) old.call(m, s, r); s.fragmentShader = s.fragmentShader.replace('#include <opaque_fragment>', `{ vec3 mV = normalize(vViewPosition), mR = reflect(-mV, normal); float mh = mR.y * .85 + mR.x * .25, room = smoothstep(-.1, .28, mh) * .55 + smoothstep(.42, .5, mh) * (1. - smoothstep(.62, .74, mh)) * .9 + (1. - smoothstep(-.75, -.2, mh)) * .3, mk = ${k.toFixed(2)}${gold ? ' * smoothstep(.06, .2, diffuseColor.r - diffuseColor.b)' : ''}; outgoingLight = mix(outgoingLight, outgoingLight * (.5 + room * .9) + diffuseColor.rgb * room * .5 + vec3(1., .86, .62) * pow(saturate(dot(mR, vec3(-.36, .8, .48))), 26.) * .8, mk); }\n#include <opaque_fragment>`) };
  m.customProgramCacheKey = () => 'metal' + k + gold + key; m.needsUpdate = true; return m }
const OVC = {}, overClip = (c, on) => { const r = c.clone(); r.tracks = r.tracks.filter(t => on === 'h' || (/Hips\./.test(t.name) ? false : on === 'l' || /Spine|Arm|Hand|Neck|Head/.test(t.name))); return r };
/* heads are alive: they turn into the bend while running and look at the nearest rival while standing. Laid over the clip after it was played, so it works with all of them */
const GQ = new THREE.Quaternion(), GY = new THREE.Vector3(0, 1, 0), GX = new THREE.Vector3(1, 0, 0);
function glance(a, dt) { a.hq.copy(a.hd.quaternion); const k = Math.min(1, dt * 7); a.gy += ((a.look || 0) - a.gy) * k; a.gx += ((a.nod || 0) - a.gx) * k; if (Math.abs(a.gy) > .01) a.hd.quaternion.multiply(GQ.setFromAxisAngle(GY, a.gy)); if (Math.abs(a.gx) > .01) a.hd.quaternion.multiply(GQ.setFromAxisAngle(GX, a.gx)) }
function watch(p, sp) { const av = p.av, M = CTX && CTX.M; av.nod = 0; if (!M || !p.alive || p.stun > 0 || p.state || p.froz || p.pose || av.busy() && av.cur !== 'jump') { av.look = 0; return }
  const turn = a => Math.atan2(Math.sin(a - p.yaw), Math.cos(a - p.yaw)); if (p.ground === false) { av.nod = p.vy < -2 ? .3 : 0; av.look = 0; return }
  let q = null, bd = 49; for (const o of M.ps) { if (o === p || o.alive === false) continue; const d = (o.x - p.x) ** 2 + (o.z - p.z) ** 2; if (d < bd && d > .01) { bd = d; q = o } }
  const t = q ? turn(Math.atan2(q.x - p.x, q.z - p.z)) : 0; if (sp > 1.5) { av.look = clamp(turn(Math.atan2(p.vx, p.vz)) * .9 + (q && bd < 9 && Math.abs(t) < 1.5 ? t * .45 : 0), -.7, .7); return } av.look = q && Math.abs(t) < 2.1 ? clamp(t * .8, -.95, .95) : p._b && p._b.st > 1.4 ? Math.sin(av.world.tm * .8 + p.i * 1.7) * .55 : 0 }   // nobody near: look around
export class Avatar {
  constructor(world, gltf, col, me, o = {}) {
    const root = this.root = new THREE.Group(), m = this.model = SkeletonUtils.clone(gltf.scene);
    const box = new THREE.Box3().setFromObject(gltf.scene), h = box.max.y - box.min.y, k = 1.75 / h; m.scale.setScalar(this.mk = k); m.position.y = -box.min.y * k; m.position.x = -(box.min.x + box.max.x) / 2 * k; m.position.z = -(box.min.z + box.max.z) / 2 * k;
    m.traverse(o => { if (o.isMesh) { o.castShadow = true; o.receiveShadow = false; o.frustumCulled = false; if (o.material) { o.material = rimLit(o.material.clone(), world); o.material.envMapIntensity = .5 } } });
    root.add(m); world.scene.add(root); this.world = world; this.src = gltf.scene;
    this.mixer = new THREE.AnimationMixer(m); world.mixers.push(this.mixer); this.act = {}; this.gy = this.gx = 0; m.traverse(b => { if (b.isBone && /Head$/.test(b.name)) this.hd = b }); if (this.hd) { this.hq = this.hd.quaternion.clone(); world.heads.push(this) }
    // characters without their own clips borrow Blaze's: keep rotations + hip height only, so their own bone lengths stay
    const own = gltf.animations && gltf.animations.length, src = own ? gltf.animations : (o.clips || []);
    for (const [k, n] of Object.entries(AN)) { const c = src.find(a => a.name === n); if (!c) continue; const cl = c.clone(); // keep the hips in place: drop root translation on X/Z
      if (!own) cl.tracks = cl.tracks.filter(tr => /quaternion$/.test(tr.name) || /hips\.position$/i.test(tr.name));
      for (const tr of cl.tracks) if (/position$/.test(tr.name) && /hips/i.test(tr.name)) { const v = tr.values; for (let i = 0; i < v.length; i += 3) { v[i] = v[0]; v[i + 2] = v[2] } }
      const a = this.mixer.clipAction(cl); if (ONCE.has(k)) { a.setLoop(THREE.LoopOnce, 1); a.clampWhenFinished = true } this.act[k] = a }
    this.cur = null; this.play('idle');
    const LK = window.ZWEAR ? window.ZWEAR.look(o.k || 0) : {acc: []};   // outfit, accessories and victory dance from the wardrobe
    if (window.ZWEAR) { try { wearOutfit(m, o.k || 0, LK.fit); const D = window.ZWEAR.DANCES[LK.dance]; const dc = D && (D.clip ? null : danceClip(LK.dance, gltf.scene)), c = dc || (D && src.find(a => a.name === D.clip)); if (c && this.act.win) { if (dc) this.act.win = this.mixer.clipAction(dc.clone()); else { const q = Object.entries(AN).find(e => e[1] === D.clip); if (q && this.act[q[0]]) { const w = this.act[q[0]]; this.act.win = w; if (q[0] === 'wave') { w.setLoop(THREE.LoopRepeat, Infinity); w.clampWhenFinished = false } } } } } catch (e) { console.warn('wardrobe', e) } }
    let top = 1.75; this.cos = [];
    if (LK.acc && LK.acc.length) { this.mixer.stopAllAction(); m.traverse(b => { if (b.isSkinnedMesh) b.skeleton.pose() }); const d = dress(m, LK.acc); this.cur = null; this.play('idle'); this.cos = d.list; top = Math.max(top, d.top * k + m.position.y) }
    this.topY = top; const hy = Math.max(2.02, top + .22);
    const c = new THREE.Color(col);
    const ring = this.ring = new THREE.Mesh(AVG.ring, new THREE.MeshBasicMaterial({color: c, transparent: true, opacity: .9, depthWrite: false})); ring.rotation.x = -Math.PI / 2; ring.position.y = .04; ring.renderOrder = 2; root.add(ring);
    const sh = this.shadow = new THREE.Mesh(AVG.sh, new THREE.MeshBasicMaterial({color: 0, vertexColors: true, transparent: true, opacity: .5, depthWrite: false})); sh.rotation.x = -Math.PI / 2; sh.position.y = .02; root.add(sh);
    if (me && o.cone) { const cone = new THREE.Mesh(AVG.cone, new THREE.MeshBasicMaterial({color: '#ffd23f'})); cone.rotation.x = Math.PI; cone.position.y = hy + .23; root.add(cone); this.cone = cone }
    // a glossy team-colored bandana-like halo so players read apart at a glance
    const halo = new THREE.Mesh(AVG.halo, new THREE.MeshStandardMaterial({color: c, emissive: c, emissiveIntensity: .7, roughness: .3})); halo.rotation.x = Math.PI / 2; halo.position.y = hy; root.add(halo); this.halo = halo;
  }
  play(k, {fade = .18, speed = 1, force = false} = {}) { let a = this.act[k] || this.act.idle; if (!a) return; if (this.cur === k && !force) { a.timeScale = speed; return } const prev = this.cur && this.act[this.cur], ph = prev && (k === 'run' && this.cur === 'walk' ? .926 : k === 'walk' && this.cur === 'run' ? .074 : 0) /* the same foot stays in front from walk to run */, u = ph ? (prev.time / prev.getClip().duration + ph) % 1 : 0; if (!prev) this.mix = [];
    if (this.mix.some(m => m.a === a)) { const T = this.twin || (this.twin = {}); let b = T[k]; if (!b) { b = this.mixer.clipAction(a.getClip().clone()); b.setLoop(a.loop, a.repetitions); b.clampWhenFinished = a.clampWhenFinished } T[k] = a; this.act[k] = a = b; const i = this.mix.findIndex(m => m.a === b); if (i >= 0) this.mix.splice(i, 1) }   // the same move again: a second copy takes over, so the first one can fade out
    const w = this.mix.length ? 0 : 1; a.reset(); a.time = u * a.getClip().duration; a.timeScale = speed; a.setEffectiveWeight(w); a.play(); this.mix.push({a, w}); this.fade = fade; this.cur = k; this.onceT = ONCE.has(k) ? a.getClip().duration / speed : 0 }
  /* the newest move grows to full weight and all older ones shrink together: the sum stays 1, so quick changes never let the bare pose of the model shine through */
  blend(dt) { const L = this.mix, n = L.length - 1; if (n < 1) return; const m = L[n], w = Math.min(1, m.w + dt / this.fade), k = m.w < 1 ? (1 - w) / (1 - m.w) : 0; m.w = w; m.a.setEffectiveWeight(w); for (let i = 0; i < n; i++) { L[i].w *= k; L[i].a.setEffectiveWeight(L[i].w); if (L[i].w < .004) L[i].a.stop() } if (w >= 1) L.splice(0, n); else for (let i = n; i--;) if (L[i].w < .004) L.splice(i, 1) }
  tick(dt, t) { if (this.onceT > 0) this.onceT -= dt; if (this.cone) { this.cone.position.y = this.halo.position.y + .28 + Math.sin(t * 5) * .08; this.cone.rotation.y += dt * 3 } this.halo.rotation.z += dt * 1.5; if (this.cos.length) animateCostumes(this.cos, t, this.cur === 'run' ? 7 : this.cur === 'walk' ? 3 : 0) }
  /* lay one of the game moves of ZWEAR.POSES over the clip that is playing: only its bones, faded in and out. id null takes it off; at = 0..1 pins the loop to a clock of the game (the beat) */
  over(id, dt, at) { const O = this.ov || (this.ov = {}); if (id && !O[id]) { const D = window.ZWEAR && window.ZWEAR.POSES[id], c0 = D && danceClip(id, this.src); if (!c0) id = null; else { const c = OVC[id] || (OVC[id] = overClip(c0, D.on)), a = this.mixer.clipAction(c); O[id] = {a, w: 0} } }
    for (const k in O) { const o = O[k], on = k === id; if (!on && !o.w) continue; if (on && !o.w) o.a.reset().play(); o.w = clamp(o.w + (on ? dt : -dt) * 8, 0, 1); if (!o.w) { o.a.stop(); continue } const f = o.w * o.w * (3 - 2 * o.w) * .97; o.a.setEffectiveWeight(f / (1 - f)); if (on && at != null) { o.a.timeScale = 0; o.a.time = (at - Math.floor(at)) * o.a.getClip().duration } } }
  busy() { return this.onceT > 0 }
  dispose() { this.root.removeFromParent(); this.mixer.stopAllAction(); this.model.traverse(o => { if (o.isSkinnedMesh) o.skeleton.dispose() }); const i = this.world.mixers.indexOf(this.mixer); if (i >= 0) this.world.mixers.splice(i, 1); const h = this.world.heads.indexOf(this); if (h >= 0) this.world.heads.splice(h, 1) }
}
export function propFrom(gltf, height, {shadow = true, recv = false, center = true} = {}) {
  const g = new THREE.Group(), m = gltf.scene.clone(true), box = new THREE.Box3().setFromObject(m), k = height / (box.max.y - box.min.y);
  m.scale.setScalar(k); m.position.y = -box.min.y * k; if (center) { m.position.x = -(box.min.x + box.max.x) / 2 * k; m.position.z = -(box.min.z + box.max.z) / 2 * k }
  m.traverse(o => { if (o.isMesh) { o.castShadow = shadow; o.receiveShadow = recv } }); g.add(m); return g }

/* ---------- particles (camera-facing sprites) ---------- */
const TX = {}; function dotTex(kind) { if (TX[kind]) return TX[kind]; const c = document.createElement('canvas'); c.width = c.height = 64; const x = c.getContext('2d');
  if (kind === 'soft') { const g = x.createRadialGradient(32, 32, 2, 32, 32, 31); g.addColorStop(0, 'rgba(255,255,255,1)'); g.addColorStop(.4, 'rgba(255,255,255,.55)'); g.addColorStop(1, 'rgba(255,255,255,0)'); x.fillStyle = g; x.fillRect(0, 0, 64, 64) }
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return TX[kind] = t }
/* solid particles: every texel keeps the way its surface faces (rgb) and how thick it is there (a), so the shader can light it while it turns */
const LUMP = [[-.06, 0, .6], [-.52, -.22, .36], [.46, .02, .45], [-.24, .42, .44], [.3, .5, .28], [.22, -.5, .38], [-.2, -.56, .26]];
function solidTex(kind) { const k = 'n' + kind; if (TX[k]) return TX[k]; const N = 64, d = new Uint8Array(N * N * 4), A = Math.PI / 5;
  for (let j = 0; j < N; j++) for (let i = 0; i < N; i++) { const x = (i + .5) / N * 2 - 1, y = (j + .5) / N * 2 - 1; let nx = 0, ny = 0, nz = 1, a = 0;
    if (kind === 'puff') { let top = -1; for (const [cx, cy, r] of LUMP) { const dx = x - cx, dy = y - cy, h = r * r - dx * dx - dy * dy; if (h > 0 && Math.sqrt(h) > top) { top = Math.sqrt(h); nx = dx / r; ny = dy / r; nz = top / r } } a = Math.max(0, top) / .5 }
    else if (kind === 'star') { const l = Math.hypot(x, y); let q = Math.atan2(x, y); q -= Math.round(q / (2 * A)) * 2 * A; const s = q < 0 ? -1 : 1, px = Math.abs(l * Math.sin(q)), py = l * Math.cos(q), ex = .4 * Math.sin(A), ey = .4 * Math.cos(A) - .94, L = Math.hypot(ex, ey), e = (-px * -ey + (.94 - py) * ex) / L; a = Math.min(1, Math.max(0, e / .3 * 1.0)); const g = Math.atan2(x, y) - q, u = s * -ey / L, v = ex / L; nx = (u * Math.cos(g) + v * Math.sin(g)) * .72; ny = (v * Math.cos(g) - u * Math.sin(g)) * .72; nz = .69 }
    else a = Math.abs(x) < .5 && Math.abs(y) < .75 ? 1 : 0;
    const o = (j * N + i) * 4; d[o] = nx * 127 + 128; d[o + 1] = ny * 127 + 128; d[o + 2] = nz * 127 + 128; d[o + 3] = Math.min(1, a) * 255 }
  const t = new THREE.DataTexture(d, N, N); t.magFilter = THREE.LinearFilter; t.minFilter = THREE.LinearMipmapLinearFilter; t.generateMipmaps = true; t.needsUpdate = true; return TX[k] = t }
const SOLID = {puff: 1, star: 2, rect: 3};
/* Every particle of one look (texture + blending) is one instanced draw call. */
const PMAX = 900, FXB = {}, PC = {}, pcol = c => PC[c] || (PC[c] = new THREE.Color(c));
function fxBatch(world, tex, add) { const key = tex + (add ? '+' : ''); let b = FXB[key];
  if (!b) { const g = new THREE.InstancedBufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute([-.5, -.5, 0, .5, -.5, 0, .5, .5, 0, -.5, .5, 0], 3)); g.setIndex([0, 1, 2, 0, 2, 3]);
    const at = (n, k) => { const a = new THREE.InstancedBufferAttribute(new Float32Array(PMAX * k), k); a.setUsage(THREE.DynamicDrawUsage); g.setAttribute(n, a); return a }, P = at('ip', 4), C = at('ic', 4), R = at('ir', 1);
    const m = new THREE.ShaderMaterial({transparent: true, depthWrite: false, fog: true, blending: add ? THREE.AdditiveBlending : THREE.NormalBlending, uniforms: {...THREE.UniformsUtils.clone(THREE.UniformsLib.fog), map: {value: SOLID[tex] ? solidTex(tex) : dotTex(tex)}}, defines: {KIND: SOLID[tex] || 0},
      vertexShader: 'attribute vec4 ip, ic; attribute float ir; varying vec4 vc; varying vec2 vu; varying vec3 vr;\n#include <fog_pars_vertex>\nvoid main(){ vc = ic; vu = position.xy + .5; vec4 mvPosition = modelViewMatrix * vec4(ip.xyz, 1.); float c = cos(ir), s = sin(ir), f = 1.;\n#if KIND > 1\nf = cos(ir * 1.3); f = (f < 0. ? -1. : 1.) * max(abs(f), .2);\n#endif\nvr = vec3(c, s, f); mvPosition.xy += mat2(c, s, -s, c) * (position.xy * vec2(f, 1.)) * ip.w; gl_Position = projectionMatrix * mvPosition;\n#include <fog_vertex>\n}',
      fragmentShader: 'uniform sampler2D map; varying vec4 vc; varying vec2 vu; varying vec3 vr;\n#include <fog_pars_fragment>\nvoid main(){ vec4 q = texture2D(map, vu);\n#if KIND == 0\ngl_FragColor = q * vc;\n#else\nvec3 n = q.rgb * 2. - 1.;\n#if KIND > 1\nn = normalize(vec3(n.x * vr.z + n.z * sin(acos(clamp(vr.z, -1., 1.))), n.y, n.z * abs(vr.z)));\n#endif\nn.xy = mat2(vr.x, vr.y, -vr.y, vr.x) * n.xy; float d = dot(n, vec3(-.36, .8, .48));\n#if KIND == 1\nfloat a = smoothstep(0., .4, q.a - (1. - vc.a) * .55) * min(1., vc.a * 1.25); gl_FragColor = vec4(vc.rgb * mix(vec3(1.), vc.rgb, .3) * mix(vec3(.66, .68, .78), vec3(1.1), smoothstep(-.5, .8, d)), a);\n#else\nfloat a = smoothstep(.02, .14, q.a) * vc.a; gl_FragColor = vec4(vc.rgb * mix(vec3(1.), vc.rgb, .5) * (.62 + .55 * max(d, 0.)) + pow(max(d, 0.), 12.) * .5, a);\n#endif\n#endif\n#include <tonemapping_fragment>\n#include <colorspace_fragment>\n#include <fog_fragment>\n}'});
    const mesh = new THREE.Mesh(g, m); mesh.frustumCulled = false; mesh.renderOrder = add ? 7 : 6; b = FXB[key] = {g, mesh, P, C, R, n: 0} }
  if (b.mesh.parent !== world.scene) world.scene.add(b.mesh); return b }
export const FX = {list: [],
  /* make every particle look ready while loading, so the first explosion does not stutter */
  warm(world) { for (const t of ['soft', 'puff', 'star', 'rect']) for (const a of [0, 1]) fxBatch(world, t, a) },
  add(world, o) { if (this.list.length > (LO() ? 90 : PMAX - 1)) return; this.list.push({b: fxBatch(world, o.tex || 'soft', !!o.add), c: pcol(o.c || '#fff'), x: o.x, y: o.y, z: o.z, r: o.rot ?? (SOLID[o.tex] ? Math.random() * 6.28 : 0), vx: o.vx || 0, vy: o.vy || 0, vz: o.vz || 0, g: o.g ?? 9, t: 0, l: o.l || .8, s0: o.s || .3, s1: o.s1 ?? (o.s || .3), vr: o.vr ?? (o.tex === 'star' ? rnd(-7, 7) : o.tex === 'puff' ? rnd(-1, 1) : 0), a0: o.a ?? 1}) },
  burst(world, x, y, z, c, n = 16, sp = 5, o = {}) { for (let i = 0; i < n; i++) { const a = Math.random() * 6.283, u = Math.random(); this.add(world, {x, y, z, c: Array.isArray(c) ? c[i % c.length] : c, vx: Math.cos(a) * sp * (.4 + u), vz: Math.sin(a) * sp * (.4 + u), vy: rnd(2, 6) * (o.up || 1), s: o.s || .22, s1: o.s1 ?? .05, l: o.l || rnd(.5, 1), tex: o.tex || 'soft', add: o.add, g: o.g ?? 12}) } },
  puff(world, x, y, z, n = 6, c = '#ffffff') { for (let i = 0; i < n; i++) this.add(world, {x: x + rnd(-.3, .3), y: y + .15, z: z + rnd(-.3, .3), vx: rnd(-1, 1), vz: rnd(-1, 1), vy: rnd(.6, 1.6), g: 0, s: .35, s1: .9, l: .55, tex: 'puff', c, a: .8}) },
  confetti(world, x, y, z, n = 60) { for (let i = 0; i < n; i++) this.add(world, {x, y, z, c: COLS[i % 4], vx: rnd(-5, 5), vz: rnd(-5, 5), vy: rnd(6, 12), g: 9, s: .16, s1: .16, l: rnd(1.4, 2.4), tex: 'rect', vr: rnd(-8, 8)}) },
  update(dt) { this.list = this.list.filter(p => (p.t += dt) < p.l); for (const k in FXB) FXB[k].n = 0;
    for (const p of this.list) { p.vy -= p.g * dt; p.x += p.vx * dt; p.y += p.vy * dt; p.z += p.vz * dt; p.r += p.vr * dt; const k = p.t / p.l, b = p.b, i = b.n++; b.P.setXYZW(i, p.x, p.y, p.z, p.s0 + (p.s1 - p.s0) * k); b.C.setXYZW(i, p.c.r, p.c.g, p.c.b, p.a0 * (k > .6 ? (1 - k) / .4 : 1)); b.R.setX(i, p.r) }
    for (const k in FXB) { const b = FXB[k]; b.g.instanceCount = b.n; b.mesh.visible = b.n > 0; if (b.n) for (const a of [b.P, b.C, b.R]) { a.clearUpdateRanges(); a.addUpdateRange(0, b.n * a.itemSize); a.needsUpdate = true } } },
  clear() { this.list = []; for (const k in FXB) FXB[k].mesh.visible = false }};

/* ---------- effects from the shop (lib/zflair.js): trails, eliminations, victory shows ---------- */
const FLR = window.ZFLAIR; let FLD = null;
function flair(dt, scene, cam) { if (!FLR) return; if (!FLD) FLD = FLR.three(THREE); FLR.step(dt, CTX && CTX.M && CTX.M.flow || 0); FLD(scene, cam) }   // flow: the ground itself moves (LAVA)
/* a player goes out at this spot; by = who did it, when the game knows */
export function gone(p, by, k = 1, y = p.y || 0) { if (FLR) FLR.out(p, by, p.x, y, p.z, k) }

/* ---------- labels & pops ---------- */
export function label(p) { const e = document.createElement('div'); e.className = 'pl' + (p.bot ? '' : ' me'); e.style.setProperty('--c', p.col); e.textContent = p.name; $('#lbl').appendChild(e); p.lab = e }
/* a name that would slip behind the bar at the top (or off the screen) stands under its player instead */
let HUDR = [], HUDT = -9e9; const covered = (x, y, m) => { const now = performance.now(); if (now - HUDT > 1200) { HUDT = now; HUDR = [...document.querySelectorAll('#hud>*,#hud .hp')].map(e => e.getBoundingClientRect()).filter(r => r.width && r.width < innerWidth * .6 && r.top < innerHeight * .3) } return y < 17 + m || HUDR.some(r => x > r.left - 24 - m && x < r.right + 24 + m && y > r.top - m && y - 16 < r.bottom + m) };
export function placeLabel(world, p, h = 2.45) { if (!p.lab) return; if (p.labH && h === 2.45) h = p.labH; const py = p._pz != null && p.av ? p.av.root.position.y : p.y || 0, [x, y, ok] = world.proj(new THREE.Vector3(p.x, py + h, p.z));   // on the way out of the portal the figure is higher than the player
  p.lab.style.display = ok && !p.hideLab ? '' : 'none'; let a = y, b = '-100%'; if (ok && p.bot && (p._und = covered(x, y, p._und ? 7 : 0))) { a = world.proj(new THREE.Vector3(p.x, py, p.z))[1] + 9; b = '0' } p.lab.style.transform = `translate(${x}px,${a}px) translate(-50%,${b})` }
export function pop(world, x, y, z, txt, c = '#ffd23f') { const me = CTX && CTX.M && CTX.M.ps && CTX.M.ps[0]; if (me && Math.hypot(me.x - x, me.z - z) > 2.4 || NET.again('p' + txt, 500)) return;   // only what happens to you is worth a word
  const [sx, sy, ok] = world.proj(new THREE.Vector3(x, y, z)); if (!ok) return; const L = $('#lbl'), O = L.getElementsByClassName('pop'); if (O.length > 3) O[0].remove(); const e = document.createElement('div'); e.className = 'pop'; e.style.setProperty('--c', c); e.style.left = sx + 'px'; e.style.top = sy + 'px'; e.textContent = txt; $('#lbl').appendChild(e); setTimeout(() => e.remove(), 720) }
export function clearLabels() { $('#lbl').innerHTML = '' }

/* ---------- moods: a painted face in a bubble over a player's head ---------- */
const EMO = ['a/2700036d0134.webp', 'a/6889bfb0a761.webp'], EMK = ['laugh', 'angry', 'cry', 'love', 'cool', 'shock', 'sleep', 'tease', 'king'], emBg = (k, who) => { const i = Math.max(0, EMK.indexOf(k)); return `background-image:url(${EMO[who]});background-position:${i % 3 * 50}% ${(i / 3 | 0) * 50}%` };
export function emote(p, k, chance = 1) { if (!p || !p.lab || Math.random() > chance) return; const now = performance.now(); if (now - (p._em || -9e9) < 1300) return; p._em = now; if (p._b && p.ground !== false) p._b.v += 3.2; const o = p.lab.querySelector('.em'); if (o) o.remove(); const e = document.createElement('i'); e.className = 'em'; e.innerHTML = `<i style="${emBg(k, p.bot && p.i % 2 ? 1 : 0)}"></i>`; p.lab.appendChild(e); setTimeout(() => e.remove(), 1900) }
/* bots speak their mind by themselves, the player only when they want to */
export function mood(p, k, chance = .6) { if (p && p.bot) emote(p, k, chance) }
function emoteBar(ctx) { const b = document.createElement('button'); b.id = 'emb'; b.setAttribute('aria-label', 'emoji'); b.style.cssText = emBg('laugh', 0); const box = document.createElement('div'); box.id = 'ems'; const L = ['laugh', 'tease', 'angry', 'cry', 'love', 'cool']; box.innerHTML = L.map((k, i) => `<button data-k="${k}" style="${emBg(k, 0)}" aria-label="${k}"></button>`).join(''); $('#ui').append(b, box);
  const say = k => { box.classList.remove('on'); const M = ctx.M; if (!M || M.over || ctx.paused) return; const p = M.ps[0]; if (performance.now() - (p._em || -9e9) < 1300) return; emote(p, k); if (NET.on) NET.emote(k); tone(620, 940, .09, .08, 'triangle'); tone(940, 1240, .1, .06, 'triangle', .08);
    const o = M.ps.filter(q => q.bot && q.alive !== false && !NET.on); if (o.length && Math.random() < .65) { const q = o[Math.random() * o.length | 0], R = {laugh: ['angry', 'laugh'], tease: ['angry', 'tease'], angry: ['laugh', 'shock'], cry: ['laugh', 'love'], love: ['love', 'shock'], cool: ['cool', 'tease']}[k]; setTimeout(() => { if (ctx.M === M && !M.over) emote(q, R[Math.random() * 2 | 0]) }, rnd(500, 1300)) } };
  b.addEventListener('pointerdown', e => { e.preventDefault(); e.stopPropagation(); ensureAC(); box.classList.toggle('on') }); box.addEventListener('pointerdown', e => { const t = e.target.closest('[data-k]'); if (t) { e.preventDefault(); e.stopPropagation(); say(t.dataset.k) } });
  addEventListener('keydown', e => { if (!e.repeat && /^Digit[1-6]$/.test(e.code)) say(L[+e.code[5] - 1]) }) }

/* ---------- HUD ---------- */
/* small drawn icons for the score plates, so they look the same on every phone and computer */
const ICO = {'👑': ['#ffd23f', 'M2 18 1 6l6 5 5-8 5 8 6-5-1 12zM2 20h20v2H2z'], '🎁': ['#ff6a5a', 'M2 7h9v4H2zm11 0h9v4h-9zM3 13h8v9H3zm10 0h8v9h-8zM11 6C6 6 5 1 8 1c2 0 3 2 4 4 1-2 2-4 4-4 3 0 2 5-3 5z'], '⏱': ['#ffd23f', 'M9 0h6v3h-2v2a9 9 0 1 1-2 0V3H9zm2 9v6h5v-2h-3V9z']}, HEART = 'M12 21C5 15 1 12 1 7.500 1 4 4 2 7 2c2 0 4 1 5 3 1-2 3-3 5-3 3 0 6 2 6 5.500 0 4.500-4 7.500-11 13.500z', svg = (c, d) => `<svg class="zg" viewBox="0 0 24 24" aria-hidden="true"><path fill="${c}" d="${d}"/></svg>`;
const plate = (e, v) => { v = String(v); if (e._v === v) return; e._v = v; const m = v.match(/^(👑|🎁|⏱|♥|❤️|❤)\s*(.*)$/u); if (!m) { e.textContent = v; return } e.innerHTML = ICO[m[1]] ? svg(...ICO[m[1]]) : svg('#ff4d5e', HEART); e.append(m[2]) };
export function hearts(p, n, of, out) { const e = document.getElementById('hs' + p.i); if (e) { e._v = null; e.innerHTML = Array.from({length: of}, (_, i) => svg(i < n ? '#ff4d5e' : 'rgba(255,255,255,.2)', HEART)).join('') } const h = document.getElementById('hp' + p.i); if (h) h.classList.toggle('out', !!out) }
export function hud(ps, timer) { const art = artURL(); $('#hud').innerHTML = ps.map(p => `<div class="hp" style="--c:${p.col}" id="hp${p.i}">${art ? `<img alt="" src="${artURL(p)}">` : ''}<span><span class="nm">${p.name}</span><span class="sc" id="hs${p.i}">0</span></span></div>`).join('') + (timer ? `<div class="tm" id="tm"></div>` : ''); if (timer) plate($('#tm'), timer); setTimeout(() => faces(ps), ps.every(p => FACES[p.i]) ? 0 : 80) }   // after the game has put its own pictures there
/* painted props that stand in an arena: all cards of one n x n sheet become a single mesh. L = [[cell, x, y, z, height, turn, lean], ...] */
export function cards(W, map, n, L, color = '#ffffff') { if (!map) return null; const P = [], U = [], I = [], m = new THREE.Matrix4(), v = new THREE.Vector3(), e = new THREE.Euler(); for (const [k, x, y, z, h, a = 0, r = 0] of L) { const b = P.length / 3, cx = k % n, cy = n - 1 - (k / n | 0); m.makeRotationFromEuler(e.set(r, a, 0, 'YXZ')); for (const [i, j] of [[0, 0], [1, 0], [1, 1], [0, 1]]) { v.set((i - .5) * h, j * h, 0).applyMatrix4(m); P.push(v.x + x, v.y + y, v.z + z); U.push((cx + .004 + i * .992) / n, (cy + .004 + j * .992) / n) } I.push(b, b + 1, b + 2, b, b + 2, b + 3) }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(U, 2)); g.setIndex(I); const o = new THREE.Mesh(g, new THREE.MeshBasicMaterial({map, color, toneMapped: false, alphaTest: .5, side: THREE.DoubleSide})); o.userData.live = true; W.scene.add(o); return o }
/* the plates show the players as they really look in this match: every head is photographed once, lit like the podium. The looks stay the same while the game is open, so the pictures do too */
const FACES = [];
function shoot(w, av, i, col) { const r = w.r, S = Math.min(120, innerWidth, innerHeight), n = Math.round(S * r.getPixelRatio()), sc = new THREE.Scene(), cam = new THREE.OrthographicCamera(-.5, .5, .5, -.5, -20, 20), sm = r.shadowMap.autoUpdate, o = av.root, q = o.parent; stageLamps(sc);
  const P = o.position.clone(), R = o.rotation.clone(), K = o.scale.clone(), V = o.visible, hid = [av.ring, av.shadow, av.halo].filter(m => m && m.visible); for (const m of hid) m.visible = false; sc.background = new THREE.Color(col).multiplyScalar(.55); sc.add(o); o.visible = true; o.position.set(0, -(av.topY || 1.9) + .44, 0); o.rotation.set(0, i % 2 ? -.35 : .35, 0); o.scale.setScalar(1);
  try { r.shadowMap.autoUpdate = false; r.setViewport(0, 0, S, S); r.setScissor(0, 0, S, S); r.setScissorTest(true); r.render(sc, cam); const e = document.createElement('canvas'); e.width = e.height = 96; e.getContext('2d').drawImage(r.domElement, 0, r.domElement.height - n, n, n, 0, 0, 96, 96); FACES[i] = e.toDataURL() } catch (e) { console.warn(e) }
  if (q) q.add(o); o.position.copy(P); o.rotation.copy(R); o.scale.copy(K); o.visible = V; for (const m of hid) m.visible = true; r.setScissorTest(false); r.setViewport(0, 0, innerWidth, innerHeight); r.shadowMap.autoUpdate = sm }
function faces(ps, k = 0) { const c = CTX, w = c && c.W; if (!w || w.stage || !c.M && k || document.hidden) return; for (; k < ps.length; k++) { const p = ps[k], h = document.getElementById('hp' + p.i); if (!h) continue; if (!FACES[p.i]) { if (!c.M || c.M.ps !== ps || !p.av || !p.av.act || !p.av.root.parent) return; shoot(w, p.av, p.i, p.col); setTimeout(() => faces(ps, k), 60); return }
    const im = new Image(); im.alt = ''; im.src = FACES[p.i]; const old = h.querySelector('img'); if (old) old.replaceWith(im); else h.prepend(im) } }
/* a dress rehearsal nobody sees: the figures of the match are dressed, every shader is built, every picture and shape goes to the graphics card and everything is drawn once.
   It stops for a moment after each piece, so the loading bar keeps moving */
const rest = () => new Promise(r => setTimeout(r, 8));
async function rehearse(c, doors, prep, props) { const box = new THREE.Group(); if (props) { c.W.scene.add(box); try { props(box) } catch (e) { console.warn('props', e) } }   // props: what the game builds later, in the middle of a match (runner config); things put into the box are only shown to the graphics card
  const w = c.W, r = w.r, sc = w.scene, L = [], PH = new THREE.Scene(); stageLamps(PH); if (window.ZPORTAL) for (const k of ['swirl', 'rune', 'gold', 'glow', 'ring', 'beam']) { window.ZPORTAL.pic(k); await rest() } if (doors && doors.warm) doors.warm();
  for (let i = 0; i < 4; i++) { const me = i === NET.seat, g = me && ME && ME.gltf || c.GL; if (window.ZWEAR) await warmLook(window.ZWEAR.look(i).acc, rest); L.push(new Avatar(w, g, COLS[i], me, {clips: c.GL.animations, k: i})); L[i].root.position.x = i - 1.5; if (prep) prep(L[i], COLS[i]);   // prep: what the game itself changes on a figure (runner config)
    r.compile(L[i].root, w.cam, sc); r.compile(L[i].root, w.cam, PH); await rest() }   // the graphics card builds these while the next figure is painted
  // glowing groups get their colours with the first one that lights up, and that is another shader: build it now too
  { const white = new THREE.InstancedBufferAttribute(new Float32Array(3).fill(1), 3); sc.traverse(o => { if (o.isInstancedMesh && !o.instanceColor && o.material.transparent && !o.material.isShaderMaterial) { o.instanceColor = white; const n = o.count; try { r.compile(o, w.cam, sc) } catch (e) {} o.instanceColor = null; o.count = n } }) }
  await Promise.race([r.compileAsync(sc, w.cam), new Promise(q => setTimeout(q, 5000))]);
  const T = new Set(), was = []; sc.traverse(o => { for (const m of [].concat(o.material || [])) for (const k in m) if (m[k] && m[k].isTexture && !m[k].isRenderTargetTexture) T.add(m[k]); let lamp = false; o.traverse(q => { if (q.isLight) lamp = true }); if (!lamp) { was.push([o, o.visible, o.frustumCulled]); o.visible = true; o.frustumCulled = false } });
  try { let t0 = performance.now(); for (const t of T) { if (t.image) r.initTexture(t); if (performance.now() - t0 > 12) { for (const a of was) a[0].visible = a[1]; await rest(); for (const a of was) a[0].visible = true; t0 = performance.now() } }
    r.setScissor(0, 0, 8, 8); r.setScissorTest(true); r.shadowMap.needsUpdate = true; r.render(sc, w.cam) } finally { r.setScissorTest(false); for (const [o, v, f] of was) { o.visible = v; o.frustumCulled = f } }
  for (let i = 0; i < 4; i++) { shoot(w, L[i], i, COLS[i]); await rest() }
  w.pin(); box.removeFromParent(); for (const a of L) a.dispose(); r.clear(); await rest() }
export function hudSet(p, v, out) { const e = document.getElementById('hs' + p.i); if (e) plate(e, v); const h = document.getElementById('hp' + p.i); if (h) h.classList.toggle('out', !!out) }
export function hudLead(ps, key) { const mx = Math.max(...ps.map(p => p[key])); for (const p of ps) { const h = document.getElementById('hp' + p.i); if (h) h.classList.toggle('lead', mx > 0 && p[key] === mx) } }
export function hudTime(v, hot) { const e = $('#tm'); if (e) { plate(e, v); e.classList.toggle('hot', !!hot); MUSB_RATE = hot ? 1.14 : 1 } }
/* online, the picture of a player who came as one of the characters; '' otherwise */
const seatPic = p => { try { return NET.on && p && window.ZWEAR.CHARS[window.ZWEAR.look(p.i).ch].por || '' } catch (e) { return '' } };
export function artURL(p) { const s = seatPic(p); if (s) return new URL(s, document.baseURI).href; try { return p && p.bot && ZG && ZG.artBot ? ZG.artBot() : ZG && ZG.art ? ZG.art('blaze') : '' } catch (e) { return '' } }

/* ---------- players ---------- */
export function makePlayers(world, gltf, n = 4) { const ps = []; for (let i = 0; i < n; i++) { const p = {i, bot: i !== NET.seat, col: COLS[i], name: i === NET.seat ? 'SEN' : 'Bot ' + i, x: 0, y: 0, z: 0, vx: 0, vy: 0, vz: 0, yaw: 0, ground: true, alive: true, score: 0, ai: {t: 0}}; p.av = (!p.bot && ME) ? new Avatar(world, ME.gltf || gltf, p.col, true, {clips: gltf.animations, k: NET.on ? i : 0}) : new Avatar(world, gltf, p.col, !p.bot, {k: i}); if (p.av.topY > 1.8) p.labH = p.av.topY + .75; label(p); ps.push(p) } return ps }
/* Move a player toward the wanted direction with acceleration, gravity and a little turn smoothing. */
export function steer(p, ax, az, dt, top = 6, acc = 10) { const a = Math.min(1, dt * acc * (ax * p.vx + az * p.vz < 0 ? 1.7 : 1)); p.vx += (ax * top - p.vx) * a; p.vz += (az * top - p.vz) * a }
/* weight: the figure leans into its speed and its turns, stretches while it flies and squashes when it lands. Only the model's own transform moves, so it costs nothing to draw */
function body(p, av, sp, dt) { if (!(dt > 0)) return; const m = av.model, B = p._b || (p._b = {s: 0, v: 0, x: 0, z: 0, yaw: p.yaw, air: 0, y: p.y, vy: 0, k: av.mk}), up = p.ground === false, live = p.alive && !(p.stun > 0) && !p.froz, h = Math.min(dt, .033);
  let w = p.yaw - B.yaw; w = Math.atan2(Math.sin(w), Math.cos(w)) / Math.max(dt, .008); B.yaw = p.yaw; const vy = (p.y - B.y) / Math.max(dt, .008); B.y = p.y;
  if (!up && B.air > .16) B.v -= clamp(-B.vy * .42, 1.2, 4.6); if (up && B.air === 0 && vy > 1) B.v += 2.6; B.air = up ? B.air + dt : 0; if (up) B.vy = vy;
  B.v += (-B.s * 260 - B.v * 17) * h; B.s = clamp(B.s + B.v * h, -.26, .2); const e = Math.min(1, dt * 10), f = live && !up ? Math.min(1, sp / 6) : 0;
  // weight: pushing off throws the body forward, braking and hard turns pull it back
  const ax = (p.vx - (B.px ?? p.vx)) / Math.max(dt, .008), az = (p.vz - (B.pz ?? p.vz)) / Math.max(dt, .008); B.px = p.vx; B.pz = p.vz; B.a = (B.a || 0) + ((live && !up ? clamp((ax * Math.sin(p.yaw) + az * Math.cos(p.yaw)) * .011, -.3, .24) : 0) - (B.a || 0)) * Math.min(1, dt * 12);
  if (live && !up && !LO() && B.a < -.13 && (B.sk = (B.sk || 0) - dt) <= 0) { B.sk = .07; FX.add(av.world, {x: p.x + Math.sin(p.yaw) * .35, y: p.y + .1, z: p.z + Math.cos(p.yaw) * .35, vx: Math.sin(p.yaw) * 1.6, vz: Math.cos(p.yaw) * 1.6, vy: .5, g: 0, s: .2, s1: .6, l: .36, tex: 'puff', a: .6, c: '#ffffff'}) }
  // a blow squeezes the body and lets it ring, a throw, dash or punch (p._lg) puts the whole body behind it; in the air it tips with the climb and the fall
  if (av.cur !== B.c || p._lg) { const c = av.cur; if (c !== B.c && (live || c === 'hit' && p.alive)) { if (c === 'hit') { B.v -= 3.4; B.ht = 0; const q = Math.max(sp, 1); B.hx = p.vx / q; B.hz = p.vz / q } else if (c === 'dash' || c === 'throw') { B.a = .34; B.v += 1.2 } } if (p._lg) { B.a = .4; B.v += 1.6; p._lg = 0 } B.c = c }
  const air = up && live && av.cur === 'jump' ? clamp(-vy * .018, -.13, .17) + Math.min(.1, sp * .014) : 0;
  B.x += (f * .13 + B.a + air - B.x) * e; B.z += (clamp(-w * .035, -.2, .2) * f - B.z) * e;
  // struck: the body is thrown over toward where the blow sends it, whatever way it faces, and swings back
  let rx = B.x, rz = B.z; if (B.ht < 1.2) { B.ht += dt; const q = Math.min(1, B.ht * 16) * Math.exp(-B.ht * 4) * Math.cos(B.ht * 5.5) * .75, s = Math.sin(p.yaw), c = Math.cos(p.yaw); rx += (B.hx * s + B.hz * c) * q; rz -= (B.hx * c - B.hz * s) * q }
  // standing for a while: the weight goes from one leg to the other
  B.st = live && !up && sp < .4 ? (B.st || 0) + dt : 0; if (B.st > .8) rz += Math.sin(av.world.tm * 1.3 + p.i * 2) * .04 * Math.min(1, B.st - .8);
  m.scale.set(B.k * (1 - B.s * .55), B.k * (1 + B.s), B.k * (1 - B.s * .55)); m.rotation.x = rx; m.rotation.z = rz }
export function animate(p, dt, t) { const sp = Math.hypot(p.vx, p.vz); if (sp > .5) { const ty = Math.atan2(p.vx, p.vz); let d = ty - p.yaw; d = Math.atan2(Math.sin(d), Math.cos(d)); p.yaw += clamp(d * Math.min(1, dt * 14), -dt * 17, dt * 17) }   // half a turn takes a fifth of a second: the eye can follow it
  const av = p.av; av.root.position.set(p.x, p.y, p.z); av.root.rotation.y = p.yaw; av.tick(dt, t);
  body(p, av, sp, dt); watch(p, sp);
  { const M = CTX && CTX.M, ok = p.alive && !(p.stun > 0) && !p.state && !p.froz && p._pz == null, air = p.ground === false; if (air && !p._ov) p._oj = (p._oj || 0) + 1; p._ov = air; const free = !av.busy() || av.cur === 'jump';
    const id = !ok || !free ? null : air ? (p.airs && !p.pose ? p.airs[p._oj % p.airs.length] : p.pose || null) : p.pose || (M && M.state === 'count' && sp < .5 ? 'hazir' : null); av.over(id, dt, id && p.poseAt != null && id === p.pose ? p.poseAt : null) }   // the moves of this game
  const PZ = window.ZPORTAL, ent = !!PZ && p._pz != null; if (ent || p._rs) { const q = PZ.pose(p); if (!p._rs) p._rs = av.root.scale.x; av.root.scale.setScalar(p._rs * Math.max(.001, q.s)); av.root.position.y += q.y * 1.1 * p._rs; av.root.rotation.y += q.spin; av.root.visible = q.s > .02; p.hideLab = q.s < .6; if (!ent) p._rs = 0; else if (q.pop < 1) { av.play('jump', {speed: .95}); av.shadow.visible = av.ring.visible = false; return } }   // arriving through the portal
  if (dt > 0 && p.alive && !LO()) { const g = p.ground !== false; // dust from running feet, a ring of it on landing
    if (g && p._air > .25) for (let i = 0; i < 7; i++) { const a = i / 7 * 6.28; FX.add(av.world, {x: p.x + Math.cos(a) * .3, y: p.y + .12, z: p.z + Math.sin(a) * .3, vx: Math.cos(a) * 2.2, vz: Math.sin(a) * 2.2, vy: .4, g: 0, s: .3, s1: .75, l: .4, tex: 'puff', a: .6, c: '#ffffff'}) } p._air = g ? 0 : (p._air || 0) + dt;
    p._dd = g && sp > 3 ? (p._dd || 0) + sp * dt : 0; if (p._dd > .85) { p._dd = 0; FX.add(av.world, {x: p.x - p.vx / sp * .2, y: p.y + .1, z: p.z - p.vz / sp * .2, vx: -p.vx * .12, vz: -p.vz * .12, vy: .7, g: 0, s: .2, s1: .55, l: .38, tex: 'puff', a: .5, c: '#ffffff'}) } }
  if (FLR && dt > 0 && p.alive && p.ground !== false) FLR.run(p.i, p.x, p.y, p.z, p.vx - (CTX && CTX.M && CTX.M.flow || 0), p.vz, dt);
  av.shadow.visible = av.ring.visible = p.ground !== false && p.alive; if (p.state) { av.play(p.state); return }
  if (av.busy() && av.cur !== 'jump') return;
  // the feet cover 4.1 a second in the run clip and 1.2 in the walk clip: play them at the pace the body really moves, so nobody glides
  const s = p._as = (p._as || 0) + (sp - (p._as || 0)) * Math.min(1, dt * 14), run = av.cur === 'run' ? s > 1.7 : s > 2.1;
  if (!p.ground) av.play('jump', {speed: .95}); else if (run) av.play('run', {speed: clamp(s / 4.1, .72, 1.6)}); else if (s > .5) av.play('walk', {speed: clamp(s / 1.2, .8, 1.8)}); else av.play('idle') }
export function camRel(world, x, y) { // joystick up = away from the camera
  const f = new THREE.Vector3(); world.cam.getWorldDirection(f); f.y = 0; f.normalize(); const r = new THREE.Vector3(-f.z, 0, f.x); return [r.x * x - f.x * y, r.z * x - f.z * y] }

/* ---------- results ---------- */
const FACE = ['a/17e2fb4d91da.webp', 'a/6e2e6ed48f1b.webp', 'a/3dcaaea980ab.webp'];   // proud, winking, crying: first, second and third place
const FACE2 = ['a/0c7bf5cbfd48.webp', 'a/748dd1260502.webp', 'a/8dfcea302bb5.webp'];   // the same for every other bot
/* the winners' stage: the real 3D players stand and dance on a painted podium. The camera is flat and counts in screen
   pixels, so the feet can be placed exactly on the painting. Each entry: size, then foot x, foot y and plate y of 1st, 2nd, 3rd */
/* the three come onto the podium one after another, third place first: each drops in, squashes and starts to celebrate. A tap makes a figure hop and spin; whoever is sad cheers up */
const DROP = [.95, .5, .1], FALL = .42, CLIP3 = ['win', 'cheer', 'sad'];
let CTX = null; const STG = {w: ['a/2f06fe94e217.webp', 1000, 661, [499, 356, 424], [349, 413, 462], [650, 413, 462], 490], p: ['a/c15af2dd4841.webp', 525, 798, [262, 467, 532], [105, 530, 574], [420, 530, 574], 625]}, STT = {};
const stagePic = () => { const k = innerWidth > innerHeight ? 'w' : 'p'; return STT[k] || (STT[k] = loadTex(STG[k][0])) };
/* the podium has its own lamps, which means other shaders for every figure: build them during the match, one figure every quarter second, so the end does not hang */
const stageLamps = sc => { sc.add(new THREE.HemisphereLight('#ffe9ff', '#7a3a6a', 2.3)); for (const [k, n, x, y, z] of [['#fff0d0', 2.6, -.5, .9, 1], ['#b06cff', 1.6, 1, .3, -.6]]) { const l = new THREE.DirectionalLight(k, n); l.position.set(x, y, z); sc.add(l) } };
function warmStage() { const c = CTX, M = c && c.M; if (!M || !c.W || c.W.stage) return; const sc = new THREE.Scene(), cam = new THREE.OrthographicCamera(0, 1, 0, -1, -3000, 3000), L = [...M.ps.map(p => p.av && p.av.root), ...Object.values(FXB).map(b => b.mesh)].filter(Boolean); sc.background = new THREE.Color('#170833'); stageLamps(sc);
  const go = () => { const o = L.shift(); if (!o || CTX !== c || c.M !== M || c.W.stage || M.state === 'end') return; try { c.W.r.compile(o, cam, sc) } catch (e) {} setTimeout(go, 250) }; go() }
function stage(order, score) { const c = CTX, ps = order.slice(0, 3); if (!c || !c.W || !c.M || !ps.length || ps.some(p => !p.av || !p.av.act)) return false; for (const p of ps) p.av.look = p.av.nod = 0; const w = c.W, sc = new THREE.Scene(), cam = new THREE.OrthographicCamera(0, 1, 0, -1, -3000, 3000), fw = {scene: sc};
  sc.background = new THREE.Color('#170833'); stageLamps(sc);
  const pic = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), new THREE.MeshBasicMaterial({toneMapped: false, depthWrite: false})); pic.visible = false; pic.renderOrder = -9; sc.add(pic); const R = $('#res'), tags = [];
  const lay = () => { const W = innerWidth, H = innerHeight, k = W > H ? 'w' : 'p', g = STG[k], s = W > H ? Math.max(W / g[1], H / g[2]) : Math.max(W / 500, H * .62 / g[2]), iw = g[1] * s, ih = g[2] * s, top = H < 500 ? 34 : Math.min(120, H * .15), ox = W / 2 - g[3][0] * s, oy = W > H ? Math.max(H - ih, Math.min(0, H * (H < 500 ? .54 : .58) - g[3][1] * s)) : 0;
    if (st.k !== k) { st.k = k; stagePic().then(t => { if (t && st.k === k) { pic.material.map = t; pic.material.needsUpdate = true; pic.visible = true } }) }
    cam.right = W; cam.bottom = -H; cam.updateProjectionMatrix(); pic.scale.set(iw, ih, 1); pic.position.set(ox + iw / 2, -(oy + ih / 2), -1500);
    ps.forEach((p, i) => { const q = g[3 + i], r = p.av.root, h = Math.min((W > H ? 232 : 214) * s, q[1] * s + oy - top) * (i ? .84 : H < 500 ? .84 : 1); r.position.set(ox + q[0] * s, -(oy + q[1] * s), 0); r.scale.setScalar(h / 1.9); const e = tags[i]; if (e) { e.style.left = ox + q[0] * s + 'px'; e.style.top = oy + q[2] * s + 'px' } });
    R.style.setProperty('--fl', Math.round(Math.min(H, oy + g[6] * s)) + 'px') };
  if (FLR) FLR.clear(); const show = FLR && !ps[0].bot && FLR.id('win', 0);
  const F = ps.map((p, i) => ({t: -DROP[i], hop: 0, sq: 0, down: false, back: 0})), blob = ps.map(() => { const b = new THREE.Mesh(AVG.sh, new THREE.MeshBasicMaterial({color: 0, vertexColors: true, transparent: true, opacity: .45, depthWrite: false})); b.renderOrder = -5; sc.add(b); return b });
  const land = (p, i, u) => { F[i].sq = 1; const r = p.av.root; tone(210 - i * 30, 70, .14, .2, 'sine'); for (let j = 0; j < 6; j++) { const a = (j - 2.5) / 2.5; FX.add(fw, {x: r.position.x + a * u * .3, y: r.position.y + u * .05, z: 700, vx: a * u * 1.1, vy: u * rnd(.1, .35), g: 0, s: u * rnd(.12, .2), s1: u * rnd(.3, .5), l: rnd(.35, .55), tex: 'puff', c: '#fff', a: .75}) } };
  const act = (p, i, dt) => { const f = F[i], r = p.av.root, u = r.scale.x, y0 = r.position.y; let up = 0, spin = 0; f.t += dt;
    if (!f.down) { const k = clamp(f.t / FALL, 0, 1); r.visible = f.t > 0; up = (1 - k * k) * (innerHeight + y0 > 0 ? -y0 + u * .3 : u * 3); if (k >= 1) { f.down = true; up = 0; land(p, i, u); p.av.play(CLIP3[i], {force: true, fade: .16}) } }
    else if (f.hop > 0) { const k = 1 - (f.hop -= dt) / .55; if (k >= 1) { f.hop = 0; land(p, i, u) } else { up = Math.sin(k * Math.PI) * u * .55; spin = k * k * (3 - 2 * k) * 6.283 } }
    else if (f.back > 0 && (f.back -= dt) <= 0) p.av.play(CLIP3[i], {fade: .3});
    f.sq = Math.max(0, f.sq - dt * 2.6); const q = f.sq * f.sq * Math.cos((1 - f.sq) * 9) * .2; r.position.y = y0 + up; r.scale.set(u * (1 + q * .6), u * (1 - q), u * (1 + q * .6)); r.rotation.y = [0, .32, -.32][i] + spin;
    if (i && F[0].down) p.av.look = (st.t + i * .7) % 5 < 1.7 && !f.hop ? (i > 1 ? -.55 : .55) : 0;   // the others glance at the winner now and then
    const b = blob[i], k = 1 / (1 + up / u); b.visible = r.visible; b.position.set(r.position.x, y0 + u * .02, -600); b.scale.set(u * k, u * .24 * k, 1) };
  const st = {scene: sc, cam, t: 0, n: 0, tap(x, y) { let b = -1, bd = 1; ps.forEach((p, i) => { const r = p.av.root, u = r.scale.x, d = Math.abs(x - r.position.x) / (u * .6); if (F[i].down && !F[i].hop && d < bd && -y - r.position.y > -u * .2 && -y - r.position.y < u * 2.1) { bd = d; b = i } }); if (b < 0) return; F[b].hop = .55; tone(420 + b * 60, 840, .16, .1, 'triangle'); if (b === 2) { ps[b].av.play('cheer', {fade: .12}); F[b].back = 3 } },
    step(dt) { lay(); this.t += dt; this.n -= dt; ps.forEach((p, i) => act(p, i, dt)); if (show && F[0].down) { const r = ps[0].av.root; FLR.win(show, this.t - DROP[0] - FALL, dt, r.position.x, r.position.y, 0, r.scale.x) } if (this.n < 0 && this.t < 14) { this.n = LO() ? .2 : .07; const u = innerHeight / 14; FX.add(fw, {x: Math.random() * innerWidth, y: 10, z: 600, c: COLS[Math.random() * 4 | 0], vx: rnd(-1, 1) * u, vy: -rnd(2, 4) * u, g: 0, s: u * .3, s1: u * .3, l: 4.5, rot: rnd(0, 6), vr: rnd(-6, 6), tex: 'rect'}) } for (const p of ps) if (p.av.cos.length) animateCostumes(p.av.cos, this.t, 0) }};
  FX.clear(); ps.forEach((p, i) => { const a = p.av, r = a.root; for (const c of r.children) c.visible = c === a.model; sc.add(r); r.visible = a.model.visible = true; r.rotation.set(.1, [0, .32, -.32][i], 0); a.model.rotation.set(0, 0, 0); a.model.scale.setScalar(a.mk); a.play('jump', {force: true, fade: .01}); r.visible = false });
  $('#pod').innerHTML = ps.map((p, i) => `<div style="--c:${p.col}"><b>${['🥇', '🥈', '🥉'][i]}</b><span class="st">${p.name}<br>${score(p)}</span></div>`).join(''); tags.push(...$('#pod').children); return st }
export function results({order, title, sub, gold, scoreTxt, wins, game}) {
  stopMusic(); const me = order[0] && !order[0].bot; $('#res').classList.toggle('won', !!me);
  const g = Math.max(0, Math.round(gold || 0));
  try { if (ZG && ZG.prank) ZG.prank(order.map(p => p.i)) } catch (e) {}
  try { if (ZG && ZG.addGold) ZG.addGold(g); if (me && ZG && ZG.mission) ZG.mission(game + 'win', 1) } catch (e) {}
  $('#rt').textContent = title; const pod = [order[1], order[0], order[2]].filter(Boolean);
  $('#pod').innerHTML = pod.map(p => { const k = order.indexOf(p); return `<div style="--c:${p.col}"><b style="font-size:${k === 0 ? 34 : 24}px">${['🥇', '🥈', '🥉'][k]}</b><img class="face" alt="" src="${seatPic(p) || (p.bot && p.i % 2 ? FACE2 : FACE)[k]}" style="${k === 0 ? 'width:84px;height:84px' : ''}"><span class="st" style="height:${[70, 46, 32][k]}px">${p.name}<br>${scoreTxt(p)}</span></div>` }).join('');
  $('#rg').innerHTML = `+${g} 🪙${sub ? '<br><small style="font-size:14px;color:#fff;opacity:.85">' + sub + '</small>' : ''}${wins != null ? '<br><small style="font-size:13px;color:#fff;opacity:.8">Toplam galibiyet: ' + wins + '</small>' : ''}`;
  let sg = null; try { sg = stage(order, scoreTxt) } catch (e) { console.warn(e) } $('#res').classList.toggle('stage', !!sg); if (sg) CTX.W.stage = sg;
  /* the podium holds three: the fourth player gets a small card (TICK and DISCO show theirs with the awards of lib/zpodium.js) */
  { let q = document.getElementById('z4'); if (q) q.remove(); const p = order[3]; if (sg && p && !window.ZPOD) { q = document.createElement('div'); q.id = 'z4'; q.className = p.bot ? '' : 'me'; q.style.setProperty('--c', p.col); const add = (t, x) => { const e = document.createElement(t); e.textContent = x; q.append(e) }; add('i', '4'); const im = new Image(); im.alt = ''; im.src = FACES[p.i] || seatPic(p) || FACE[2]; q.append(im); add('b', p.name); add('em', scoreTxt(p)); $('#rt').after(q) } }
  show('res'); if (me) { SFX.win() } else SFX.lose() }

/* a hit you can feel: the picture holds its breath for a moment, and a white star bursts where it landed */
let HS = 0; export function impact(world, x, y, z, k = 1, c = '#ffffff') { HS = Math.max(HS, .05 + .05 * k); FX.add(world, {x, y, z, c, g: 0, s: .5, s1: 2.6 * k, l: .16, tex: 'star', add: true, rot: rnd(-.3, .3), vr: 0}); FX.add(world, {x, y, z, c: '#ffd98a', g: 0, s: .6, s1: 3.4 * k, l: .22, add: true, a: .7});
  for (let i = 0; i < 7; i++) { const a = i / 7 * 6.283 + rnd(-.2, .2); FX.add(world, {x, y, z, c: i % 2 ? c : '#ffe08a', vx: Math.cos(a) * 8 * k, vy: rnd(0, 5), vz: Math.sin(a) * 8 * k, g: 4, s: .3, s1: .04, l: .3, tex: 'star', add: true, vr: 9}) } }

/* ---------- shared game loop + menu wiring ----------
   cfg: {world: World options, scenery(W) async, onStart(ctx), step(dt), draw(dt), onEnd()}
   returns ctx {W, GL, M (set by game), paused} */
export function runner(cfg) {
  const ctx = CTX = {W: null, GL: null, M: null, paused: false};
  // while the player reads the menu, the character and the pictures are already on their way
  let PRE = null, BOOT = null, seen = false; const pre = () => PRE || (PRE = Promise.all([blaze(), cfg.preload ? cfg.preload(ctx) : null]).catch(e => { PRE = null; throw e }));
  /* the arena, the figures and their shaders are made ready behind the loading picture (index.html waits for __warm, a few seconds at most), so the match does not hang when it starts */
  const boot = () => BOOT || (BOOT = build().catch(e => { BOOT = null; ctx.W = null; throw e }));
  window.__warm = new Promise(r => setTimeout(r, 60)).then(boot).catch(e => console.warn('warm', e));
  async function build() {
    $('#ld').innerHTML = 'Yükleniyor… <i><b id="ldb"></b></i>';
    ctx.W = new World(cfg.world); $('#ldb').style.width = '25%';
    const [gl] = await pre(); ctx.GL = gl; $('#ldb').style.width = '75%';
    try { await cfg.scenery(ctx.W, ctx) } catch (e) { console.warn(e) } { const k = QS.get('q2', null); if (k && k.q && Date.now() - k.t < 2592e5) ctx.W.tune(Math.min(4, k.q)) } try { FX.warm(ctx.W); flair(0, ctx.W.scene, ctx.W.cam); ctx.W.r.compile(ctx.W.scene, ctx.W.cam) } catch (e) { console.warn(e) } $('#ldb') && ($('#ldb').style.width = '90%');
    const PZ = window.ZPORTAL, doors = PZ && PZ.three(THREE, ctx.W.scene); try { await prepMe(); await rehearse(ctx, doors, cfg.prep, cfg.props) } catch (e) { console.warn('rehearse', e) } try { ctx.W.spare() } catch (e) { console.warn('spare', e) } $('#ld').textContent = '';
    let last = performance.now(), SLO = 0; const loop = ts =>   /* SLO: the deciding moment plays in slow motion */ { requestAnimationFrame(loop); if (!seen) { last = ts; return } const raw = ts - last; let dt = Math.min(.033, raw / 1000); last = ts; if (HS > 0) { HS -= raw / 1000; dt *= .1 } if (SLO > 0) { SLO -= raw / 1000; dt *= SLO > .25 ? .28 : 1 - Math.max(0, SLO) * 2.88 } if (ctx.M && !ctx.paused && !document.hidden) ctx.W.pace(raw); { const f = !!(ctx.M && ctx.M.state === 'end'); if (f !== !!ctx.fin) { document.body.classList.toggle('fin', ctx.fin = f); if (f) { stagePic(); SLO = .85 } } if (ctx.M && ctx.M.state === 'round') stagePic() } if (!ctx.M || ctx.W.stage) { ctx.W.render(dt); return } if (!ctx.paused && !(PZ && PZ.step(dt)) && !NET.before(dt)) { cfg.step(dt); if (NET.on) NET.after(dt) } if (ctx.W.stage) { ctx.W.render(dt); return } { const st = ctx.M.state, q = st === 'play' ? (ctx.qt = (ctx.qt || 0) + dt) > 4 : (ctx.qt = 0); if (q !== !!ctx.quiet) document.body.classList.toggle('quiet', ctx.quiet = q) } if (doors) doors(p => [p.x, (p.y || 0) + .05, p.z, cfg.portalR || 1.1]); cfg.draw(dt) }; requestAnimationFrame(loop) }
  const end = () => { if (ctx.W) ctx.W.stage = null; if (ctx.M) { if (window.ZPORTAL) window.ZPORTAL.clear(); for (const p of ctx.M.ps) p.av.dispose(); ctx.M = null } clearLabels(); FX.clear(); if (FLR) FLR.clear(); stopMusic(); if (cfg.onEnd) cfg.onEnd() };
  const start = () => { if (!seen) { seen = true; setTimeout(stagePic, 9000); setTimeout(warmStage, 11000) } end(); cfg.onStart(ctx); NET.start(Object.assign(ctx, {net: cfg.net})); if (window.ZPORTAL && ctx.M) window.ZPORTAL.open(ctx.M.ps, {ac: AC, vol: sfxV()}) };
  $('#start').onclick = async () => { ensureAC(); $('#start').disabled = true; try { await boot(); await prepMe(); start() } catch (e) { console.error(e); $('#ld').textContent = 'Yüklenemedi, tekrar dene' } $('#start').disabled = false };
  $('#again').onclick = start; $('#res').addEventListener('pointerdown', e => { if (ctx.W && ctx.W.stage && !e.target.closest('button,a')) ctx.W.stage.tap(e.clientX, e.clientY) });
  $('#tomenu').onclick = () => { end(); show('menu') };
  if (NET.on) netRun(ctx, boot, start);
  $('#back').onclick = () => { stopMusic(); try { ZG && ZG.close ? ZG.close() : history.back() } catch (e) {} };
  const pause = () => { if (ctx.M && !ctx.M.over) { ctx.paused = !NET.on; $('#pause').classList.add('on') } }; window.__zpause = pause;
  emoteBar(ctx); $('#q').onclick = pause; $('#pgo').onclick = () => { ctx.paused = false; $('#pause').classList.remove('on') };
  $('#prs').onclick = () => { ctx.paused = false; $('#pause').classList.remove('on'); if (NET.on) NET.begin(); else start() };
  $('#pmenu').onclick = () => { ctx.paused = false; $('#pause').classList.remove('on'); end(); if (NET.on) $('#tomenu').onclick(); else show('menu') };
  document.addEventListener('visibilitychange', () => { if (document.hidden && !NET.on) pause() });
  // test hook: run the simulation without rendering
  window.__G = {ctx, sim(n) { for (let i = 0; i < n && ctx.M; i++) { if (!(window.ZPORTAL && window.ZPORTAL.step(1 / 30))) cfg.step(1 / 30); if (ctx.W) ctx.W.tm += 1 / 30 } return ctx.M && ctx.M.over }};
  return ctx }

/* an online match has no menu: every device loads the game, says it is ready, and the host starts all of them together */
const reading = () => { try { const d = window.parent.document.getElementById('gzld'); return !!d && !d.classList.contains('out') } catch (e) { return false } };   // the first-time "how to play" card of the hub is still up
function netRun(ctx, boot, start) { const T = a => a[{tr: 0, pt: 2}[(window.GZI18N && GZI18N.lang) || 'tr'] ?? 1], note = t => { const e = $('#ld'); if (e) e.textContent = t };
  document.body.classList.add('net'); { const st = document.createElement('style'); st.textContent = '.net #menu #diffs,.net #menu #chars,.net #menu #hues,.net #menu #start{display:none!important}.net #ld{font-size:17px}.net.guest #prs{display:none!important}.net.guest #again{opacity:.6;pointer-events:none}'; document.head.append(st); document.body.classList.toggle('guest', !NET.host) }
  let up = false, late = 0; const names = () => NET.seats.map((s, i) => s && i && !NET.ready.has(s) ? NET.names[i] : 0).filter(Boolean).join(', ');
  NETGO.go = () => { ensureAC(); start(); $('#again').textContent = NET.host ? T(['TEKRAR OYNA', 'PLAY AGAIN', 'JOGAR DE NOVO']) : T(['KURUCU BAŞLATACAK', 'THE HOST STARTS', 'O ANFITRIÃO INICIA']); $('#tomenu').textContent = T(['ODAYA DÖN', 'BACK TO THE ROOM', 'VOLTAR À SALA']) };
  NETGO.tryGo = () => { if (!NET.host || !up || NET.go) return; if (NET.all() || late) NET.begin(); else note(T(['Bekleniyor: ', 'Waiting for: ', 'Aguardando: ']) + names()) };
  $('#again').onclick = () => { if (NET.host) NET.begin() };
  const shut = () => { NET.off(); ctx.paused = true; stopMusic(); ZG.close(); if (NET.G.closed) NET.G.closed() };
  $('#tomenu').onclick = shut; setTimeout(() => { $('#back').onclick = shut }, 0);
  (async () => { for (;;) try { await boot(); await prepMe(); while (reading()) await new Promise(r => setTimeout(r, 150)); break } catch (e) { console.warn('net boot', e); await new Promise(r => setTimeout(r, 1500)) } up = true; if (NET.host) { NETGO.tryGo(); setTimeout(() => { late = 1; NETGO.tryGo() }, 25000) } else { note(T(['Hazırsın, maç başlıyor…', 'Ready, the match is about to start…', 'Pronto, a partida vai começar…'])); const say = () => { if (!NET.go && $('#ld')) { NET.G.send({k: 'rdy'}); setTimeout(say, 2500) } }; say() } })() }

/* shove/dash helper: short burst forward; returns true if it fired */
export function dash(p, sp = 15, cd = 1.1) { if (p.dcd > 0) { if (p.dcd < .22 && !p.bot && !(NET.on && !NET.host)) (NET.cur || IN).pressed.dash = 1; return false }   /* tapped a moment too early: it counts as soon as the button is ready */  const l = Math.hypot(p.vx, p.vz); let dx = l > .4 ? p.vx / l : Math.sin(p.yaw), dz = l > .4 ? p.vz / l : Math.cos(p.yaw); p.vx = dx * sp; p.vz = dz * sp; p.dcd = cd; p.dt = .28; p.av.play('dash', {speed: 1, force: true}); if (!p.bot) { SFX.dash(); buzz(20) } return true }
/* players push each other apart; a dashing player shoves hard. returns list of [attacker, victim] hits */
export function collide(ps, r = .9, shove = 11) { const hits = []; for (let i = 0; i < ps.length; i++) for (let j = i + 1; j < ps.length; j++) { const a = ps[i], b = ps[j]; if (!a.alive || !b.alive || Math.abs(a.y - b.y) > 1.2) continue; const dx = b.x - a.x, dz = b.z - a.z, d = Math.hypot(dx, dz); if (d > r || d < 1e-4) continue; const nx = dx / d, nz = dz / d, o = (r - d) / 2; a.x -= nx * o; a.z -= nz * o; b.x += nx * o; b.z += nz * o;
  const ad = a.dt > 0, bd = b.dt > 0; if (ad && !bd) { b.vx = nx * shove; b.vz = nz * shove; b.stun = .35; a.dt = 0; hits.push([a, b]) } else if (bd && !ad) { a.vx = -nx * shove; a.vz = -nz * shove; a.stun = .35; b.dt = 0; hits.push([b, a]) } else { const rv = (b.vx - a.vx) * nx + (b.vz - a.vz) * nz; if (rv < 0) { a.vx += nx * rv * .6; a.vz += nz * rv * .6; b.vx -= nx * rv * .6; b.vz -= nz * rv * .6 } } } return hits }
