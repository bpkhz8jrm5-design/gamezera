/* Start screen of the older games (SNOW, BRIDGE, PAINT), same layout as the zcore games: the hero stays free,
   logo and buttons sit on the right half (sideways) or at the top and bottom (upright), the rules open in a card. */
addEventListener('DOMContentLoaded', function () {
  var m = document.getElementById('menu'), go = document.getElementById('start'), help = m && m.querySelector('.help'); if (!m || !go || !help) return;
  var css = document.createElement('style');
  css.textContent = '#menu #mlogo{width:min(70vw,400px,48vh)!important;filter:drop-shadow(0 8px 22px rgba(0,0,0,.5))!important}' +
    '@media (orientation:landscape){#menu.scr{align-items:center;gap:clamp(8px,2.6vh,18px);padding-left:calc(50vw + 10px);padding-right:max(2vw,env(safe-area-inset-right));background:linear-gradient(90deg,rgba(10,10,40,.05) 40%,rgba(10,10,40,.72) 66%,#0a0d2c 88%),var(--mi) right 12vw var(--my,center)/max(100vw,178vh) auto no-repeat #0a0d2c}#menu #mlogo{width:min(36vw,440px,62vh)!important}}' +
    '@media (orientation:portrait){#menu.scr{justify-content:flex-end;gap:14px;padding-bottom:max(7vh,env(safe-area-inset-bottom));background:linear-gradient(rgba(10,10,40,.12) 55%,rgba(10,10,40,.8)),var(--mi) center/cover no-repeat}#menu #mlogo{margin:max(58px,8vh) 0 auto}.mside #mlogo{width:50vw!important;align-self:flex-end}}' +
    '#hwb{border:2px solid #ffd23f;background:rgba(20,12,60,.72);color:#ffe9a8;border-radius:22px;min-height:44px;padding:6px 20px;font:800 15px system-ui}#hwo{z-index:9}#hwo .card{width:min(94vw,640px);max-height:94vh;overflow:auto}#hwo .card>*{flex:none}#hwo .help{max-width:none;font-size:15px;opacity:1}#hwp{width:100%}#hwp:empty{display:none}' +
    '#menu .go{min-width:min(52vw,220px);min-height:56px;font-size:24px}@media (max-height:430px){#menu .go{min-height:46px;font-size:20px}}';
  document.head.appendChild(css);
  // the picture each game already picks for this screen shape
  var probe = function () { css.disabled = true; var u = (getComputedStyle(m).backgroundImage.match(/url\([^)]*\)/g) || []).pop(); css.disabled = false; if (u) m.style.setProperty('--mi', u) };
  probe(); addEventListener('resize', probe);
  var b = document.createElement('button'); b.id = 'hwb'; b.textContent = '❔ Nasıl oynanır?'; go.after(b);
  var o = document.createElement('div'); o.id = 'hwo'; o.className = 'ov'; o.innerHTML = '<div class="card"><b style="font-size:22px">Nasıl oynanır?</b><div id="hwp"></div><button class="go" id="hwx">TAMAM</button></div>'; document.body.appendChild(o);
  var card = o.firstChild, x = card.lastChild; card.insertBefore(help, x); var pw = m.querySelector('.pws'); if (pw) card.insertBefore(pw, x);
  b.onclick = function () { try { card.children[1].innerHTML = (window.parent !== window && window.parent.gzHowRow && window.parent.gzHowRow()) || '' } catch (e) {} o.classList.add('on') };
  x.onclick = function () { o.classList.remove('on') }; o.onclick = function (e) { if (e.target === o) o.classList.remove('on') }
});
