/* GAMEZERA home screen, small rewards for the eye:
   - the wallet: coins and gems that were just won fly from the finger (or from the prize) into the wallet, which counts up; spending counts down
   - the tab icon hops when it is picked
   - depth: the background, the stage and the hero shift a little against each other when the phone is tilted (or the mouse moves)
   Everything moves with transform and opacity only, and nothing runs while a game is open. */
(function () { 'use strict';
const calm = matchMedia('(prefers-reduced-motion: reduce)').matches, SRC = {g: 'coin', m: 'gem'};
const hubOn = () => state === 'ui' && panel.classList.contains('hub') && !document.getElementById('blastf');

/* ---------- wallet ---------- */
let seen = {g: E.gold, m: E.gems}, tap = null, run = 0; const at = {};
addEventListener('pointerdown', e => { tap = {x: e.clientX, y: e.clientY, t: performance.now()} }, {capture: true, passive: true});
const pill = k => panel.querySelector(k === 'g' ? '.hd .pg' : '.hd .pm');
/* counts the number in the wallet from a to b in d ms, after wait ms */
function count(k, a, b, wait, d) { const id = at[k] = ++run, t0 = performance.now() + wait, el0 = pill(k); if (el0) el0.textContent = a;
  const f = n => { if (at[k] !== id) return; const el = pill(k); if (!el) return; const q = Math.max(0, Math.min(1, (n - t0) / d)); el.textContent = Math.round(a + (b - a) * (1 - (1 - q) ** 2)); if (q < 1) requestAnimationFrame(f); else el.textContent = k === 'g' ? E.gold : E.gems }; requestAnimationFrame(f) }
function fly(k, n, wait) { const el = pill(k); if (!el) return; const r = el.getBoundingClientRect(), tx = r.left + r.height * .5, ty = r.top + r.height / 2, pz = popEl.className && popEl.querySelector('.pi'), q = pz && pz.getBoundingClientRect(), fresh = !q && tap && performance.now() - tap.t < 900, x0 = q ? q.left + q.width / 2 : fresh ? tap.x : innerWidth / 2, y0 = q ? q.top + q.height / 2 : fresh ? tap.y : innerHeight * .45, s = Math.max(20, r.height * .95), c = Math.min(12, 4 + Math.round(Math.log2(1 + n)));
  for (let i = 0; i < c; i++) { const im = new Image(); im.alt = ''; im.src = GZPIC[SRC[k]]; im.style.cssText = `position:fixed;left:${-s / 2}px;top:${-s / 2}px;width:${s}px;height:${s}px;object-fit:contain;pointer-events:none;z-index:2147482000;will-change:transform,opacity;opacity:0`; document.body.appendChild(im);
    const a = i / c * 6.283 + Math.random() * .6, R = 46 + Math.random() * 46, mx = x0 + Math.cos(a) * R, my = y0 + Math.sin(a) * R, T = (x, y, z, o) => ({transform: `translate(${x}px,${y}px) scale(${z}) rotate(${o}deg)`}), an = im.animate([{...T(x0, y0, .3, 0), opacity: 0, easing: 'cubic-bezier(.1,.8,.3,1)'}, {...T(mx, my, 1.15, 90), opacity: 1, offset: .38, easing: 'cubic-bezier(.5,0,.9,.6)'}, {...T(tx, ty, .75, 300), opacity: 1}], {duration: 760, delay: wait + i * 45, fill: 'backwards'});
    an.onfinish = () => { im.remove(); const p = pill(k); if (p) GZT.pop(p, 1.12); if (i % 3 === 0) S('ui_tap', .35); if (i === 0 || i === c - 1) GZT.buzz('tap') }; an.oncancel = () => im.remove() } }
function wallet() { const w = {g: E.gold, m: E.gems}; if (!hubOn()) return; const on = popEl.className ? 500 : 60;
  for (const k of ['g', 'm']) { const a = seen[k], b = w[k]; if (a === b) continue; seen[k] = b; if (calm || document.hidden) continue; if (b > a) { count(k, a, b, on + 740, 520); fly(k, b - a, on) } else { count(k, a, b, 0, 420); const p = pill(k); if (p) p.animate({filter: ['brightness(1)', 'brightness(1.7)', 'brightness(1)']}, {duration: 420}) } } }
{ const h = hub; hub = function () { const r = h.apply(this, arguments); setTimeout(wallet, 0); return r } }

/* ---------- tabs ---------- */
panel.addEventListener('click', e => { const a = e.target.closest('.nav [data-v]'); if (!a || calm) return; const im = panel.querySelector(`.nav [data-v="${a.dataset.v}"] img`); if (im) im.animate({translate: ['0 0', '0 -34%', '0 0', '0 -9%', '0 0'], scale: ['1.1 .84', '.94 1.1', '1.12 .88', '1 1', '1 1']}, {duration: 460, easing: 'ease-out'}) });

/* ---------- depth ---------- */
if (!calm) { let gx = 0, gy = 0, x = 0, y = 0, b0 = null, on = false;
  const put = (s, k, base) => { const el = document.querySelector(s); if (el) el.style.translate = `calc(${base} + ${(x * k).toFixed(2)}px) ${(y * k * .6).toFixed(2)}px` };
  const step = () => { if (!hubOn() || tab !== 'home' || popEl.className) { on = false; return } x += (gx - x) * .12; y += (gy - y) * .12; put('#panel .lbz', 7, '-50%'); put('#panel .lbd', 3, '-50%'); put('#hubbg', -9, '0px'); if (Math.abs(gx - x) + Math.abs(gy - y) > .01) requestAnimationFrame(step); else on = false };
  const go = (a, b) => { gx = Math.max(-1, Math.min(1, a)); gy = Math.max(-1, Math.min(1, b)); if (!on && Math.abs(gx - x) + Math.abs(gy - y) > .03) { on = true; requestAnimationFrame(step) } };
  addEventListener('deviceorientation', e => { if (e.gamma == null) return; if (b0 == null) b0 = e.beta; b0 += (e.beta - b0) * .01; if (innerWidth > innerHeight) go((e.beta - b0) / 22, e.gamma / 40); else go(e.gamma / 22, (e.beta - b0) / 22) }, {passive: true});
  if (matchMedia('(hover:hover) and (pointer:fine)').matches) addEventListener('mousemove', e => go(1 - e.clientX / innerWidth * 2, 1 - e.clientY / innerHeight * 2), {passive: true}) }
})();
