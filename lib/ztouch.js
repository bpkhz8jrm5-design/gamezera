/* GAMEZERA touch feel, shared by the home screen and every game. It works by itself: every button sinks under the finger, springs back when it is let go,
   gives a short tick, and (in the games' menus) a soft click. Round buttons used during a match also send out a ring.
   GZT.buzz('tap' | 'hit' | 'good' | 'bad' | 'big')   vibration for a moment in the match; calls that come too close together are dropped
   GZT.pop(el, k = 1.2)                                a number or badge that just changed jumps once
   GZT.click(kind)                                     the menu click sound: 'tap', 'go' (main button), 'no' (locked)
   GZT.stick({joy, knob, start, move, end, busy})      the running stick of the games, see below
   The settings "vibration" and "sound" are respected. The animations use the scale property, so they never fight with a transform the element already has. */
(function () { 'use strict';
const HUB = !!document.getElementById('panel') || /index\.html$|\/$/.test(location.pathname) && location.protocol !== 'about:';
const get = k => { try { return JSON.parse(localStorage.getItem('zc:' + k)) } catch (e) { return null } };
const calm = matchMedia('(prefers-reduced-motion: reduce)').matches;

if (!calm) { const st = document.createElement('style'); st.textContent = '#menu.on #start{animation:gztb 1.7s ease-in-out infinite alternate}@keyframes gztb{from{scale:1}to{scale:1.045}}'; document.head.appendChild(st) }   // the play button of a game breathes

/* ---------- vibration ---------- */
const P = {tap: 9, press: 14, hit: 28, good: [12, 40, 18], bad: [34, 40, 34], big: [30, 40, 60]};
let last = 0, ios = null;
function buzz(kind = 'tap') { const n = performance.now(); if (n - last < (kind === 'big' ? 0 : 70) || get('vib') === false) return; last = n;
  try { if (navigator.vibrate) { navigator.vibrate(P[kind] || 9); return } } catch (e) {}
  if (!/iP(hone|od)/.test(navigator.userAgent)) return;   // iPhones have no vibrate(); flipping a switch control gives a light tick there
  try { if (!ios) { ios = document.createElement('label'); ios.setAttribute('aria-hidden', 'true'); ios.style.cssText = 'position:fixed;left:-99px;top:0;opacity:0;pointer-events:none'; ios.innerHTML = '<input type="checkbox" switch tabindex="-1">'; document.body.appendChild(ios) } ios.click() } catch (e) {} }

/* ---------- sound (menus of the games; the home screen has its own) ---------- */
let ac = null;
function click(kind = 'tap') { if (get('sfx') === false) return; const v = get('vol'), g0 = (v == null ? 1 : Math.max(0, Math.min(1, v))) * .16; if (!g0) return;
  try { ac = ac || new (window.AudioContext || window.webkitAudioContext)(); if (ac.state === 'suspended') ac.resume(); const t = ac.currentTime;
    const N = {tap: [[620, 380, .06, 1, 0]], go: [[520, 420, .07, 1, 0], [784, 784, .12, .8, .06], [1175, 1175, .2, .6, .12]], no: [[210, 150, .1, 1, 0], [170, 120, .12, .9, .09]]}[kind] || [];
    for (const [a, b, d, k, w] of N) { const o = ac.createOscillator(), g = ac.createGain(); o.type = kind === 'no' ? 'square' : 'triangle'; o.frequency.setValueAtTime(a, t + w); o.frequency.exponentialRampToValueAtTime(b, t + w + d); g.gain.setValueAtTime(g0 * k * (kind === 'no' ? .35 : 1), t + w); g.gain.exponentialRampToValueAtTime(.0008, t + w + d); o.connect(g).connect(ac.destination); o.start(t + w); o.stop(t + w + d + .02) } } catch (e) {} }

/* ---------- pressing ---------- */
const SEL = 'button,[data-a],[role=button],.btn,.go,.chip,.ab,#dash', PAD = '#btns .ab,#dash,#roll,.ab';   // PAD: buttons pressed during a match
const off = el => el.disabled || el.matches('.no,.locked,[aria-disabled=true]');
const rings = []; let ri = 0;
function ring(el, r) { let d = rings[ri % 3]; if (!d) { d = rings[ri % 3] = document.createElement('i'); d.setAttribute('aria-hidden', 'true'); d.style.cssText = 'position:fixed;left:0;top:0;width:100px;height:100px;margin:-50px;border-radius:50%;border:5px solid #fff;pointer-events:none;opacity:0;z-index:2147483000;will-change:transform,opacity' } ri++;
  if (!d.isConnected) document.body.appendChild(d); const at = `translate(${r.left + r.width / 2}px,${r.top + r.height / 2}px)`, k = r.width / 100;
  d.animate([{transform: `${at} scale(${k * .8})`, opacity: .75}, {transform: `${at} scale(${k * 1.45})`, opacity: 0}], {duration: 300, easing: 'cubic-bezier(.2,.7,.3,1)'}) }
const held = new Map();
function down(e) { const el = e.target.closest && e.target.closest(SEL); if (!el || held.has(e.pointerId) || el.id === 'joy') return; const pad = el.matches(PAD), no = off(el), r = el.getBoundingClientRect(); if (r.width > innerWidth * .97 && r.height > innerHeight * .6) return;   // a full-screen layer is not a button
  const s = Math.max(.88, 1 - 11 / Math.max(40, r.width, r.height));
  if (pad) { buzz('press'); if (!calm) ring(el, r) }
  if (calm) return; if (no) { el.animate({translate: ['0', '-5px', '5px', '-3px', '3px', '0']}, {duration: 260}); return }
  const a = el.animate({scale: [1, s], filter: ['brightness(1)', 'brightness(1.12)']}, {duration: 70, easing: 'ease-out', fill: 'forwards'}); held.set(e.pointerId, {el, a, s, x: e.clientX, y: e.clientY, t: performance.now()}) }
function up(e) { const h = held.get(e.pointerId); if (!h) return; held.delete(e.pointerId); const {el, a, s} = h, k = 1 - s, big = e.type !== 'pointercancel';
  const go = () => { a.cancel(); if (el.isConnected) el.animate({scale: big ? [s, 1 + k * .55, 1 - k * .22, 1] : [s, 1]}, {duration: big ? 280 : 120, easing: 'ease-out'}) }; setTimeout(go, Math.max(0, 70 - (performance.now() - h.t))) }
addEventListener('pointerdown', down, {capture: true, passive: true}); for (const n of ['pointerup', 'pointercancel']) addEventListener(n, up, {capture: true, passive: true});
addEventListener('pointermove', e => { const h = held.get(e.pointerId); if (h && Math.hypot(e.clientX - h.x, e.clientY - h.y) > 60) up({pointerId: e.pointerId, type: 'pointercancel'}) }, {capture: true, passive: true});
addEventListener('click', e => { const el = e.target.closest && e.target.closest(SEL); if (!el || el.matches(PAD)) return; const no = off(el); buzz(no ? 'bad' : 'tap'); if (!HUB) click(no ? 'no' : el.matches('.go,.y,#start,#again') ? 'go' : 'tap') }, {capture: true, passive: true});
const pop = (el, k = 1.2) => { if (el && el.animate && !calm) el.animate({scale: [1, k, .96, 1]}, {duration: 320, easing: 'ease-out'}) };

/* ---------- the stick ----------
   GZT.stick({joy, knob, start(), move(x, y), end()})   x and y from -1 to 1, already smoothed around the middle
   A finger that lands anywhere on the left of the game picture opens the stick right there, so nobody has to look for it. The base follows a thumb
   that slides too far, so turning back answers at once. Full speed comes after a short push. Touches on buttons, menus and cards are left alone.
   While <html> has the class "gzaim" (the player is picking something on the picture) only the drawn stick itself works. */
function stick({joy, knob, start, move, end, busy}) { let id = null, ox = 0, oy = 0, hx = 0, hy = 0, R = 50;
  const st = document.createElement('style'); st.textContent = '#joy{transition:translate .16s ease-out}#joy.held{transition:none;opacity:.7}'; document.head.appendChild(st);
  const shown = () => { if (!joy.getClientRects().length) return null; const c = getComputedStyle(joy); return c.visibility === 'hidden' || c.pointerEvents === 'none' || +c.opacity < .05 ? null : joy.getBoundingClientRect() };
  const zone = e => { const w = innerWidth, h = innerHeight; return h > w ? e.clientX < w * .58 && e.clientY > h * .45 : e.clientX < w * .45 && e.clientY > h * .22 };
  const put = (x, y) => { let dx = x - ox, dy = y - oy; const d = Math.hypot(dx, dy), far = R * 1.2; if (d > far) { ox += dx * (1 - far / d); oy += dy * (1 - far / d); dx = x - ox; dy = y - oy }
    const l = Math.hypot(dx, dy) || 1, k = Math.max(0, Math.min(1, (l - R * .14) / (R * .66))), v = Math.min(l, R); joy.style.translate = `${ox - hx}px ${oy - hy}px`; knob.style.transform = `translate(${dx / l * v}px,${dy / l * v}px)`; move(dx / l * k, dy / l * k) };
  const let_go = e => { if (id === null || e && e.pointerId !== id) return; id = null; joy.classList.remove('held'); joy.style.translate = ''; knob.style.transform = ''; end() };
  addEventListener('pointerdown', e => { const t = e.target; if (id !== null || !t || !t.closest || e.button > 0) return; const on = t.closest('#joy'); if (!on && (e.pointerType === 'mouse' || !zone(e) || !(t.tagName === 'CANVAS' || t === document.body || t === document.documentElement) || document.documentElement.classList.contains('gzaim') || busy && busy())) return;
    const b = shown(); if (!b) return; e.preventDefault(); id = e.pointerId; joy.getAnimations().forEach(a => a.finish()); const s = joy.getBoundingClientRect(); hx = s.left + s.width / 2; hy = s.top + s.height / 2; R = Math.max(38, Math.min(54, s.width * .36));
    if (e.pointerType === 'mouse') { ox = hx; oy = hy } else { ox = Math.max(34, e.clientX); oy = Math.min(innerHeight - 34, e.clientY) }   // at the very edge of the glass there must be room left to push outwards
    joy.classList.add('held'); try { joy.setPointerCapture(id) } catch (er) {} start && start(); put(e.clientX, e.clientY); dispatchEvent(new Event('gzstick')) });
  addEventListener('pointermove', e => { if (e.pointerId === id) put(e.clientX, e.clientY) }); addEventListener('pointerup', let_go); addEventListener('pointercancel', let_go); joy.addEventListener('lostpointercapture', let_go);
  addEventListener('blur', () => let_go()); addEventListener('resize', () => let_go()) }

/* ---------- action buttons catch a thumb that lands just beside them ---------- */
addEventListener('pointerdown', e => { if (!e.isTrusted || e.pointerType === 'mouse' || !e.target || !(e.target.tagName === 'CANVAS' || e.target === document.body || e.target === document.documentElement) || document.documentElement.classList.contains('gzaim')) return; let hit = null, best = 26;
  for (const el of document.querySelectorAll('#btns .ab,#dash')) { if (!el.getClientRects().length) continue; const c = getComputedStyle(el); if (c.visibility === 'hidden' || c.pointerEvents === 'none') continue; const r = el.getBoundingClientRect(), d = Math.hypot(e.clientX - r.left - r.width / 2, e.clientY - r.top - r.height / 2) - r.width / 2; if (d < best) { best = d; hit = el } }
  if (!hit) return; e.preventDefault(); e.stopImmediatePropagation(); try { hit.setPointerCapture(e.pointerId) } catch (er) {} hit.dispatchEvent(new PointerEvent('pointerdown', {bubbles: true, cancelable: true, pointerId: e.pointerId, pointerType: e.pointerType, clientX: e.clientX, clientY: e.clientY, isPrimary: e.isPrimary})) }, {capture: true});
window.GZT = {buzz, pop, click, stick};
})();
