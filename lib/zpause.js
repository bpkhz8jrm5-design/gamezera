/* pause window for the classic games (Snow, Bridge, Paint): the sleepy mascot, restart and "how to play", same look as the 3D games.
   ZPAUSE(restart): call once after the buttons #pgo and #pmenu are wired; restart() has to start a new match */
function ZPAUSE(restart) {
  const box = document.getElementById('pause'), card = box.querySelector('.card'), go = document.getElementById('pgo'), menu = document.getElementById('pmenu'), help = document.querySelector('.help');
  const css = document.createElement('style');
  css.textContent = `#pause{backdrop-filter:blur(5px)}#pause .card{position:relative;box-sizing:border-box;padding:62px 18px 18px;width:min(86vw,300px);display:flex;flex-direction:column;gap:9px;text-align:center;background:linear-gradient(#5a22a8,#34106e);border:3px solid #ffd23f;border-radius:22px;box-shadow:0 12px 34px #0009;animation:zpc .28s cubic-bezier(.2,1.5,.4,1)}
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
