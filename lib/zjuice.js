/* GAMEZERA home screen, small rewards for the eye:
   - the wallet: coins and gems that were just won fly from the finger (or from the prize) into the wallet, which counts up; spending counts down
   - the tab icon hops when it is picked
   - depth: the background, the stage and the hero shift a little against each other when the phone is tilted (or the mouse moves)
   Everything moves with transform and opacity only, and nothing runs while a game is open. */
(function () { 'use strict';
const calm = matchMedia('(prefers-reduced-motion: reduce)').matches, SRC = {g: 'coin', m: 'gem'};
const hubOn = () => state === 'ui' && panel.classList.contains('hub') && !document.getElementById('blastf');

/* turning coins, gems and stars: strips of 12 pictures taken of the solid models (strip() in lib/zchest.js), so they cost no 3D at all. .gz3 with the strip as background plays them */
const SPIN = window.GZSPIN; { const st = document.createElement('style'); st.textContent = '.gz3{background-size:1200% 100%;background-repeat:no-repeat;animation:gz3 .8s steps(12) infinite}@keyframes gz3{from{background-position:0 0}to{background-position:109.0909% 0}}'; document.head.appendChild(st) }
setTimeout(() => { for (const k in SPIN) new Image().src = SPIN[k] }, 4000);
/* ---------- wallet ---------- */
let seen = {g: E.gold, m: E.gems}, tap = null, run = 0; const at = {};
addEventListener('pointerdown', e => { tap = {x: e.clientX, y: e.clientY, t: performance.now()} }, {capture: true, passive: true});
const pill = k => panel.querySelector(k === 'g' ? '.hd .pg' : '.hd .pm');
/* counts the number in the wallet from a to b in d ms, after wait ms */
function count(k, a, b, wait, d) { const id = at[k] = ++run, t0 = performance.now() + wait, el0 = pill(k); if (el0) el0.textContent = a;
  const f = n => { if (at[k] !== id) return; const el = pill(k); if (!el) return; const q = Math.max(0, Math.min(1, (n - t0) / d)); el.textContent = Math.round(a + (b - a) * (1 - (1 - q) ** 2)); if (q < 1) requestAnimationFrame(f); else el.textContent = k === 'g' ? E.gold : E.gems }; requestAnimationFrame(f) }
function fly(k, n, wait) { const el = pill(k); if (!el) return; const r = el.getBoundingClientRect(), tx = r.left + r.height * .5, ty = r.top + r.height / 2, pz = popEl.className && popEl.querySelector('.pi'), q = pz && pz.getBoundingClientRect(), fresh = !q && tap && performance.now() - tap.t < 900, x0 = q ? q.left + q.width / 2 : fresh ? tap.x : innerWidth / 2, y0 = q ? q.top + q.height / 2 : fresh ? tap.y : innerHeight * .45, s = Math.max(20, r.height * .95), c = Math.min(12, 4 + Math.round(Math.log2(1 + n)));
  for (let i = 0; i < c; i++) { const im = document.createElement('i'); im.className = 'gz3'; im.style.cssText = `background-image:url(${SPIN[k === 'g' ? 'c' : 'g']});animation-delay:-${i * 130}ms;position:fixed;left:${-s / 2}px;top:${-s / 2}px;width:${s}px;height:${s}px;object-fit:contain;pointer-events:none;z-index:2147482000;will-change:transform,opacity;opacity:0`; document.body.appendChild(im);
    const a = i / c * 6.283 + Math.random() * .6, R = 46 + Math.random() * 46, mx = x0 + Math.cos(a) * R, my = y0 + Math.sin(a) * R, T = (x, y, z, o) => ({transform: `translate(${x}px,${y}px) scale(${z}) rotate(${o * .2}deg)`}), an = im.animate([{...T(x0, y0, .3, 0), opacity: 0, easing: 'cubic-bezier(.1,.8,.3,1)'}, {...T(mx, my, 1.15, 90), opacity: 1, offset: .38, easing: 'cubic-bezier(.5,0,.9,.6)'}, {...T(tx, ty, .75, 300), opacity: 1}], {duration: 760, delay: wait + i * 45, fill: 'backwards'});
    an.onfinish = () => { im.remove(); const p = pill(k); if (p) GZT.pop(p, 1.12); if (i % 3 === 0) S('ui_tap', .35); if (i === 0 || i === c - 1) GZT.buzz('tap') }; an.oncancel = () => im.remove() } }
function wallet() { const w = {g: E.gold, m: E.gems}; if (!hubOn()) return; const on = popEl.className ? 500 : 60;
  for (const k of ['g', 'm']) { const a = seen[k], b = w[k]; if (a === b) continue; seen[k] = b; if (calm || document.hidden) continue; if (b > a) { count(k, a, b, on + 740, 520); fly(k, b - a, on) } else { count(k, a, b, 0, 420); const p = pill(k); if (p) p.animate({filter: ['brightness(1)', 'brightness(1.7)', 'brightness(1)']}, {duration: 420}) } } }
{ const h = hub; hub = function () { const r = h.apply(this, arguments); setTimeout(wallet, 0); return r } }

/* ---------- tabs ---------- */
panel.addEventListener('click', e => { const a = e.target.closest('.nav [data-v]'); if (!a || calm) return; const im = panel.querySelector(`.nav [data-v="${a.dataset.v}"] img`); if (im) im.animate({translate: ['0 0', '0 -34%', '0 0', '0 -9%', '0 0'], scale: ['1.1 .84', '.94 1.1', '1.12 .88', '1 1', '1 1']}, {duration: 460, easing: 'ease-out'}) });

/* ---------- depth ---------- */
if (!calm) { let gx = 0, gy = 0, x = 0, y = 0, b0 = null, on = false;
  const put = (s, k, base) => { const el = document.querySelector(s); if (el) el.style.translate = `calc(${base} + ${(x * k).toFixed(2)}px) ${(y * k * .6).toFixed(2)}px` };
  const step = () => { if (!hubOn() || tab !== 'home' || popEl.className) { on = false; return } x += (gx - x) * .12; y += (gy - y) * .12; put('#panel .lbz', 7, '-50%'); put('#zhm', 7, '-50%'); put('#panel .lbd', 3, '-50%'); put('#hubbg', -9, '0px'); if (Math.abs(gx - x) + Math.abs(gy - y) > .01) requestAnimationFrame(step); else on = false };
  const go = (a, b) => { gx = Math.max(-1, Math.min(1, a)); gy = Math.max(-1, Math.min(1, b)); if (!on && Math.abs(gx - x) + Math.abs(gy - y) > .03) { on = true; requestAnimationFrame(step) } };
  addEventListener('deviceorientation', e => { if (e.gamma == null) return; if (b0 == null) b0 = e.beta; b0 += (e.beta - b0) * .01; if (innerWidth > innerHeight) go((e.beta - b0) / 22, e.gamma / 40); else go(e.gamma / 22, (e.beta - b0) / 22) }, {passive: true});
  if (matchMedia('(hover:hover) and (pointer:fine)').matches) addEventListener('mousemove', e => go(1 - e.clientX / innerWidth * 2, 1 - e.clientY / innerHeight * 2), {passive: true}) }
})();
/* ---------- buying ---------- the price flies from the wallet to the hero, then light rays, a ring of stars and the word "Yours!" on the shop stage */
(function () { 'use strict'; if (matchMedia('(prefers-reduced-motion: reduce)').matches || !act.zbuy2) return;
  const add = (css, html = '', tag = 'i') => { const e = document.createElement(tag); e.setAttribute('aria-hidden', 'true'); e.style.cssText = 'position:fixed;pointer-events:none;z-index:2147482000;will-change:transform,opacity;' + css; e.innerHTML = html; document.body.appendChild(e); return e }, bye = (e, a) => { a.onfinish = a.oncancel = () => e.remove() };
  function party(gem) { const st = panel.querySelector('.zst'), w = panel.querySelector(gem ? '.hd .pm' : '.hd .pg'); if (!st) return; const r = st.getBoundingClientRect(), cx = r.left + r.width / 2, cy = r.top + r.height * .56, R = Math.min(r.width, r.height), s = R * .1;
    if (w) { const q = w.getBoundingClientRect(), x0 = q.left + q.height / 2, y0 = q.top + q.height / 2; for (let i = 0; i < 7; i++) { const e = add(`left:0;top:0;width:${s}px;height:${s}px;margin:${-s / 2}px`, `<img alt="" src="${GZPIC[gem ? 'gem' : 'coin']}" style="width:100%;height:100%;object-fit:contain">`); bye(e, e.animate([{transform: `translate(${x0}px,${y0}px) scale(.8)`, opacity: 1}, {transform: `translate(${(x0 + cx) / 2 - 30 + i * 9}px,${Math.max(y0, cy - R * .3) - i * 6}px) scale(1.15) rotate(180deg)`, opacity: 1, offset: .55}, {transform: `translate(${cx}px,${cy}px) scale(.3) rotate(360deg)`, opacity: 0}], {duration: 520, delay: i * 40, fill: 'backwards', easing: 'ease-in'})) } }
    const T = 480, D = R * 1.5, ray = add(`left:${cx - D / 2}px;top:${cy - D / 2}px;width:${D}px;height:${D}px;background:repeating-conic-gradient(#fff3a8 0 9deg,#fff3a800 13deg 26deg,#fff3a8 30deg);-webkit-mask:radial-gradient(#000 8%,#0000 68%);mask:radial-gradient(#000 8%,#0000 68%);mix-blend-mode:screen`);
    bye(ray, ray.animate([{transform: 'scale(.2)', opacity: 0}, {transform: 'scale(1) rotate(16deg)', opacity: .5, offset: .2}, {transform: 'scale(1) rotate(50deg)', opacity: .38, offset: .75}, {transform: 'scale(1.1) rotate(66deg)', opacity: 0}], {duration: 1700, delay: T, fill: 'backwards'}));
    for (let i = 0; i < 16; i++) { const a = i / 16 * 6.283, d = R * (.42 + (i % 3) * .1), z = s * (.7 + (i % 4) * .18), e = add(`left:${cx - z / 2}px;top:${cy - z / 2}px;width:${z}px;height:${z}px`, `<img alt="" src="${GZPIC.star}" style="width:100%;height:100%;object-fit:contain">`); bye(e, e.animate([{transform: 'scale(.2)', opacity: 0}, {transform: `translate(${Math.cos(a) * d}px,${Math.sin(a) * d * .8}px) scale(1.1) rotate(160deg)`, opacity: 1, offset: .45, easing: 'ease-in'}, {transform: `translate(${Math.cos(a) * d * 1.1}px,${Math.sin(a) * d * .8 + R * .22}px) scale(.5) rotate(300deg)`, opacity: 0}], {duration: 1150, delay: T + (i % 4) * 30, fill: 'backwards', easing: 'cubic-bezier(.1,.8,.3,1)'})) }
    const b = add(`left:${r.left}px;top:${r.top + r.height * .07}px;width:${r.width}px;text-align:center;font:900 ${R * .15}px/1 "Baloo 2",system-ui;font-style:normal;color:#ffe45c;-webkit-text-stroke:${R * .028}px #5a1290;paint-order:stroke fill;text-shadow:0 ${R * .014}px 0 #3a0a66`, L3('SENİN!', 'YOURS!', 'É SEU!')); bye(b, b.animate([{transform: 'scale(.2) rotate(-8deg)', opacity: 0}, {transform: 'scale(1.18) rotate(-4deg)', opacity: 1, offset: .14}, {transform: 'scale(1) rotate(-4deg)', opacity: 1, offset: .22}, {transform: 'scale(1) rotate(-4deg)', opacity: 1, offset: .82}, {transform: 'scale(.9) translateY(-20%) rotate(-4deg)', opacity: 0}], {duration: 1600, delay: T, fill: 'backwards', easing: 'ease-out'})); setTimeout(() => GZT.buzz('big'), T) }
  const z = act.zbuy2; act.zbuy2 = function () { const g = E.gold, m = E.gems, r = z.apply(this, arguments); if ((E.gold < g || E.gems < m) && !popEl.className) requestAnimationFrame(() => party(E.gems < m)); return r }
})();
/* what the last match earned, for the reward card in the games (lib/zreward.js) */
{ const g = window.ZG.addGold; window.ZG.addGold = n => { const a = {lv: E.lv, xp: E.xp / need(E.lv)}; g(n); window.ZG.last = {at: Date.now(), gold: Math.max(0, n | 0), a, b: {lv: E.lv, xp: E.xp / need(E.lv)}} } }
window.ZG.pics = {coin: GZPIC.coin, star: GZPIC.star, spin: window.GZSPIN};
/* opening a tab: its cards rise into place one after the other and every progress bar fills from the left. Only the cards that are on screen move. */
{ let was = tab; const h = hub, calm = matchMedia('(prefers-reduced-motion: reduce)').matches; hub = function () { const r = h.apply(this, arguments), go = tab !== was; was = tab; if (!go || calm || tab === 'home') return r;
    const b = panel.querySelector('.body'); if (!b) return r; const H = innerHeight; let L = [...b.children].flatMap(e => e.matches('.col,.gtiles') ? [...e.children] : e);   // columns and the game grid: their cards, not the box
    L = L.map(e => [e, e.getBoundingClientRect()]).filter(([, q]) => q.height > 0 && q.top < H).slice(0, 12);
    L.forEach(([e], i) => e.animate([{translate: '0 26px', opacity: 0}, {translate: '0 -3px', opacity: 1, offset: .7}, {translate: '0 0', opacity: 1}], {duration: 330, delay: i * 32, fill: 'backwards', easing: 'ease-out'}));
    for (const i of b.querySelectorAll('i[style*="width"]')) { const q = i.getBoundingClientRect(); if (q.width > 2 && q.top < H) { i.style.transformOrigin = '0 50%'; i.animate([{transform: 'scaleX(0)'}, {transform: 'scaleX(1)'}], {duration: 650, delay: 260, fill: 'backwards', easing: 'cubic-bezier(.2,.8,.3,1)'}) } } return r } }
