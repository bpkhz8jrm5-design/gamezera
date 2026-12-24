/* Start screen of the older games (SNOW, BRIDGE, PAINT), same layout as the zcore games: the hero stays free,
   logo and buttons sit on the right half (sideways) or at the top and bottom (upright), the rules open in a card. */
addEventListener('DOMContentLoaded', function () {
  var m = document.getElementById('menu'), go = document.getElementById('start'), help = m && m.querySelector('.help'); if (!m || !go || !help) return;
  var css = document.createElement('style'), T = {SNOW: ['#0c2a66', '#3f9af0'], BRIDGE: ['#17402a', '#3fa05a'], PAINT: ['#3a1260', '#e0489a']}[(/ZERA!\s*(\w+)/.exec(document.title) || [])[1]] || ['#2a1060', '#7a3fe0'];
  css.textContent = '#menu #mlogo{width:min(70vw,400px,48vh)!important;filter:drop-shadow(0 8px 22px rgba(0,0,0,.5))!important}' +
    // the framed board behind logo and buttons, same as #menu:before in zcore.css; --th and --th2 are the colours of the game
    ':root{--th:' + T[0] + ';--th2:' + T[1] + '}@media (orientation:landscape){#menu.scr{--pw:min(42vw,560px);--pr:max(3vw,env(safe-area-inset-right));align-items:center;gap:clamp(8px,2.6vh,20px);padding-left:calc(100vw - var(--pw) - var(--pr) + 14px);padding-right:calc(var(--pr) + 14px);background:linear-gradient(90deg,transparent 42%,color-mix(in srgb,var(--th) 78%,transparent) 72%,var(--th) 90%),var(--mi) right 12vw var(--my,center)/max(100vw,178vh) auto no-repeat var(--th)}#menu #mlogo{width:min(34vw,420px,52vh)!important}' +
    '#menu:before{content:"";position:fixed;z-index:-1;right:var(--pr);top:max(4vh,14px);bottom:max(4vh,14px);width:var(--pw);border-radius:30px;border:3px solid #ffd23f;background:radial-gradient(ellipse at 50% 22%,color-mix(in srgb,var(--th2) 75%,transparent),transparent 62%),linear-gradient(color-mix(in srgb,var(--th) 72%,transparent),color-mix(in srgb,var(--th) 94%,#000));box-shadow:0 0 0 5px color-mix(in srgb,var(--th) 80%,#000),inset 0 0 0 2px rgba(255,255,255,.14),0 18px 50px rgba(0,0,0,.55)}}' +
    '@media (orientation:landscape) and (min-height:560px){#menu .chip{min-height:48px;font-size:18px;padding:8px 24px;border-radius:24px}#menu .go{min-height:72px!important;min-width:min(30vw,320px)!important;font-size:30px!important;border-radius:24px}}#menu .chip.on{background:linear-gradient(#ffe066,#ffb21f);color:#5a2500}' +
    '@media (orientation:portrait){#menu.scr{justify-content:flex-end;gap:14px;padding-bottom:max(7vh,env(safe-area-inset-bottom));background:linear-gradient(rgba(10,10,40,.12) 55%,rgba(10,10,40,.8)),var(--mi) center/cover no-repeat}#menu #mlogo{margin:max(58px,8vh) 0 auto}.mside #mlogo{width:min(60vw,46vh)!important;margin:auto 0 0!important}}' +
    '@media (orientation:portrait) and (min-width:600px){#menu #mlogo{width:300px!important;margin-top:16px}}' +
    '#hwb{border:2px solid #ffd23f;background:rgba(20,12,60,.72);color:#ffe9a8;border-radius:22px;min-height:44px;padding:6px 20px;font:800 15px system-ui}#hwo{z-index:9}#hwo .card{width:min(94vw,640px);max-height:94vh;overflow:auto}#hwo .card>*{flex:none}#hwo .help{max-width:none;font-size:15px;opacity:1}#hwp{width:100%}#hwp:empty{display:none}' +
    // the drawn icons of zcore.css
    '.zi{display:inline-block;width:1em;height:1em;margin-right:.4em;vertical-align:-.12em;background:currentColor;-webkit-mask:var(--i) center/contain no-repeat;mask:var(--i) center/contain no-repeat}' +
    '.zpl{--i:url("data:image/svg+xml,%3Csvg xmlns=\'http://www.w3.org/2000/svg\' viewBox=\'0 0 24 24\'%3E%3Cpath d=\'M5 3.500c0-1.500 1.500-2.300 2.800-1.500l13 8.300c1.200.8 1.200 2.600 0 3.400l-13 8.300C6.500 22.800 5 22 5 20.500z\'/%3E%3C/svg%3E")}' +
    '.zq{--i:url("data:image/svg+xml,%3Csvg xmlns=\'http://www.w3.org/2000/svg\' viewBox=\'0 0 24 24\'%3E%3Cpath fill-rule=\'evenodd\' d=\'M12 0a12 12 0 1 1 0 24 12 12 0 0 1 0-24zm-1.700 16.500v3h3.200v-3zM7 9h3.100c0-1.200.8-2 2-2s1.900.7 1.900 1.700c0 1-.6 1.500-1.600 2.300-1.300 1-2 1.900-2 3.900h3c0-1.200.6-1.700 1.700-2.600 1.200-1 2.100-2 2.100-3.800C17.200 5.900 15.100 4.300 12.200 4.300 9.200 4.300 7 6 7 9z\'/%3E%3C/svg%3E")}' +
    '.zre{--i:url("data:image/svg+xml,%3Csvg xmlns=\'http://www.w3.org/2000/svg\' viewBox=\'0 0 24 24\'%3E%3Cpath d=\'M12 2.500c2.600 0 5 1 6.800 2.700L21.500 2.500v8h-8l3-3A6.300 6.300 0 1 0 18 14h3.300A9.600 9.600 0 1 1 12 2.500z\'/%3E%3C/svg%3E")}' +
    '.zho{--i:url("data:image/svg+xml,%3Csvg xmlns=\'http://www.w3.org/2000/svg\' viewBox=\'0 0 24 24\'%3E%3Cpath d=\'M12 1.500 24 12h-3v10h-6.500v-7h-5v7H3V12H0z\'/%3E%3C/svg%3E")}' +
    '#menu .go{min-width:min(52vw,220px);min-height:56px;font-size:24px}@media (max-height:430px){#menu .go{min-height:46px;font-size:20px}}';
  document.head.appendChild(css);
  // the picture each game already picks for this screen shape
  var probe = function () { css.disabled = true; var u = (getComputedStyle(m).backgroundImage.match(/url\([^)]*\)/g) || []).pop(); css.disabled = false; if (u) m.style.setProperty('--mi', u) };
  probe(); addEventListener('resize', probe);
  var b = document.createElement('button'); b.id = 'hwb'; b.textContent = '❔ Nasıl oynanır?'; go.after(b);
  var o = document.createElement('div'); o.id = 'hwo'; o.className = 'ov'; o.innerHTML = '<div class="card"><b style="font-size:22px">Nasıl oynanır?</b><div id="hwp"></div><button class="go" id="hwx">TAMAM</button></div>'; document.body.appendChild(o);
  var card = o.firstChild, x = card.lastChild; card.insertBefore(help, x); var pw = m.querySelector('.pws'); if (pw) card.insertBefore(pw, x);
  // a sign in front of a button's text differs on every phone: draw it instead
  var ICO = {'▶': 'zpl', '⌂': 'zho', '↻': 'zre', '❓': 'zq', '❔': 'zq'};
  document.querySelectorAll('#start,#hwb,#pause .btn2').forEach(function (e) { var q = /^(\S+)\s+(.+)$/.exec(e.textContent.trim()); if (!q || !ICO[q[1]]) return; var i = document.createElement('i'), s = document.createElement('span'); i.className = 'zi ' + ICO[q[1]]; s.textContent = q[2]; e.replaceChildren(i, s) });
  b.onclick = function () { try { card.children[1].innerHTML = (window.parent !== window && window.parent.gzHowRow && window.parent.gzHowRow()) || '' } catch (e) {} o.classList.add('on') };
  x.onclick = function () { o.classList.remove('on') }; o.onclick = function (e) { if (e.target === o) o.classList.remove('on') }
});
