/* pause window for the classic games (Snow, Bridge, Paint, Puzzle, Wars): the sleepy mascot, restart and "how to play", same look as the 3D games.
   ZPAUSE(restart): call once after the buttons #pgo and #pmenu are wired; restart() has to start a new match; how = selector of the help text, if it is not the first .help */
/* sharpness of the picture for this machine. ZQ.dpr(w, h) = points per pixel to use now; ZQ.tick(ms, resize) once per frame:
   two slow seconds in a row take one step down (ZQ.q 0..3), a step that does not help is taken back (a phone that saves power is held at 30), kept for two days so the next match starts smooth */
const ZQ = {hi: 0, fast: 0, q: 0, n: 0, sum: 0, bad: 0, was: 0, end: 0,
  dpr: (w, h) => Math.max(.75, Math.min(ZQ.hi ? 2.6 : 2, devicePixelRatio || 1, Math.max(1, Math.sqrt((ZQ.hi ? 3.6e6 : 2.6e6) / (w * h)))) * [1, .82, .68, .55][ZQ.q]),
  tick(ms, resize) { if (ms > 250 || window.__noq || ZQ.end) return; ZQ.sum += ms; if (++ZQ.n < 60) return; const a = ZQ.sum / ZQ.n; ZQ.n = ZQ.sum = 0; ZQ.bad = a > 23 ? ZQ.bad + 1 : 0;
    // a screen that keeps up 90 pictures a second and more has power to spare: the next match is drawn sharper, until a slow stretch takes that back
    if (!ZQ.q && !ZQ.hi && a < 11.5 && ++ZQ.fast === 8) try { localStorage['zq+'] = Date.now() } catch (e) {} if (ZQ.hi && a > 17.5) { ZQ.hi = 0; try { localStorage['zq+'] = -Date.now() } catch (e) {} return resize() }
    const set = q => { ZQ.q = q; ZQ.bad = 0; try { localStorage['zq:' + location.pathname] = ZQ.q + ' ' + Date.now() } catch (e) {} resize() };
    if (ZQ.was) { const w = ZQ.was; if (ZQ.bad === 0 || ZQ.bad > 1) { ZQ.was = 0; if (a > w * .92) { ZQ.end = 1; return set(ZQ.q - 1) } } }
    if (ZQ.bad > 1 && ZQ.q < 3) { ZQ.was = a; set(ZQ.q + 1) } }};
try { const [q, t] = (localStorage['zq:' + location.pathname] || '').split(' '); if (Date.now() - t < 1728e5) ZQ.q = Math.min(3, +q || 0); const h = +localStorage['zq+'] || 0; ZQ.hi = h > 0 && !ZQ.q ? 1 : 0; if (h < 0 && Date.now() + h < 2592e5) ZQ.fast = 99 } catch (e) {}
function ZPAUSE(restart, how) {
  const box = document.getElementById('pause'), card = box.querySelector('.card'), go = document.getElementById('pgo'), menu = document.getElementById('pmenu'), help = document.querySelector(how || '.help');
  const css = document.createElement('style');
  css.textContent = `#pause{backdrop-filter:blur(5px)}#pause .card{position:relative;box-sizing:border-box;padding:62px 18px 18px;width:min(86vw,300px);display:flex;flex-direction:column;gap:9px;text-align:center;background:linear-gradient(#5a22a8,#34106e);border:3px solid #ffd23f;border-radius:22px;box-shadow:0 12px 34px #0009;animation:zpc .28s cubic-bezier(.2,1.5,.4,1);max-height:none;overflow:visible}
#pause .btn2{background:rgba(120,60,205,.85);width:100%;margin:0;min-height:46px;box-sizing:border-box}#pause #pgo{background:linear-gradient(#ffe066,#ffb21f);color:#5a2500;border-color:#fff6d0}
#pause .pzz{position:absolute;top:-52px;left:50%;width:112px;height:112px;margin-left:-56px;filter:drop-shadow(0 5px 8px #0008);animation:zpz 2.4s ease-in-out infinite alternate}
#phelp{display:none;font-size:13px;line-height:1.45;text-align:left;max-height:44vh;overflow:auto;background:rgba(10,2,30,.45);border-radius:12px;padding:10px 12px}#pause.how #phelp{display:block}
@keyframes zpc{from{transform:scale(.8);opacity:0}}@keyframes zpz{to{transform:translateY(5px) rotate(4deg)}}
@media (max-height:430px){#pause .card{padding:12px 16px 12px 128px;display:grid;grid-template-columns:1fr 1fr;gap:8px;width:min(92vw,560px)}#pause .card>b,#phelp{grid-column:1/-1}#pause .pzz{top:50%;left:8px;margin:-56px 0 0}#pause .btn2{min-height:44px}#phelp{max-height:38vh}}
@media (prefers-reduced-motion:reduce){#pause .card,#pause .pzz{animation:none}}`;
  document.head.append(css);
  const pic = new Image(); pic.className = 'pzz'; pic.alt = ''; pic.loading = 'lazy'; pic.src = 'a/669ceca4600b.webp'; card.prepend(pic);
  const btn = (txt, f) => { const b = document.createElement('button'); b.className = 'btn2'; b.textContent = txt; b.onclick = f; card.insertBefore(b, menu); return b };
  btn('↻ Yeniden başla', () => { box.classList.remove('how'); restart() });
  if (help) { const h = document.createElement('div'); h.id = 'phelp'; btn('❓ Nasıl oynanır?', () => { h.innerHTML = help.innerHTML; box.classList.toggle('how') }); card.append(h) }
  for (const b of [go, menu]) b.addEventListener('click', () => box.classList.remove('how'));
}
