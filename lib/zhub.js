/* GAMEZERA hub look: floating-islands background, painted icons, wide desktop layout, trophies per game and the
   game of the day. Loaded after the hub, community and shop scripts; uses their globals (E, B, act, popup, hub ...). */
(function () { 'use strict';
const I = {'shopbg': 'a/1e6b56c56383.webp', 'trophy': 'a/e0946de8c749.webp', 'chest': 'a/a2d08c8a0fbe.webp', 'coins': 'a/b2d1b7d86c33.webp', 'gem': 'a/483d423f6031.webp', 'calendar': 'a/8337d444e6ab.webp', 'target': 'a/a834f4cb25c5.webp', 'ticket': 'a/c4b4ffe0740b.webp', 'gift': 'a/12438159a70b.webp', 'medal': 'a/788a8ae4c015.webp', 'bomb': 'a/88467f27bfab.webp', 'boot': 'a/3f8ab59b5c1a.webp', 'shield': 'a/534b917313da.webp', 'heart': 'a/0415156bc211.webp', 'crown': 'a/0cf6ffcaec2f.webp', 'magnet': 'a/9f62e32956ae.webp', 'parcel': 'a/ab655d321798.webp', 'snow': 'a/86aacb577d65.webp', 'bolt': 'a/6ae00c947808.webp', 'homebg': 'a/1cd18828006f.webp', 'homewide': 'a/fa7849b05bb4.webp', 'chat': 'a/5e65ccc7fa85.webp', 'mail': 'a/08b21f0158f7.webp', 'friends': 'a/c8d1a19dcb75.webp', 'gear': 'a/6231bdd4271b.webp', 'clock': 'a/2ecab115ace9.webp', 'lock': 'a/e6ede9a0d59c.webp', 'star': 'a/32f08e5fa50b.webp', 'flame': 'a/460034a4fa06.webp', 'dice': 'a/963c90088427.webp', 'coin': 'a/2e1d94c6886f.webp'};
const L = (tr, en, pt) => lang === 'tr' ? tr : lang === 'pt' ? pt : en, pic = (n, c) => `<img class="hi${c ? ' ' + c : ''}" alt="" src="${I[n]}">`;

/* ---------- painted icons replace the flat ones wherever the hub writes these emojis ---------- */
const PM = {'🏆': 'trophy', '🎁': 'gift', '🎯': 'target', '📅': 'calendar', '🏅': 'medal', '👑': 'crown', '💎': 'gem', '🎟️': 'ticket', '💣': 'bomb', '💥': 'bomb', '⚡': 'bolt', '☃️': 'snow', '🤝': 'heart', '🪙': 'coin', '🔒': 'lock', '⭐': 'star', '🔥': 'flame', '🎲': 'dice', '📨': 'mail', '⏱': 'clock', '📜': 'clock'};
const PR = new RegExp('(' + Object.keys(PM).join('|') + ')', 'gu'), emo0 = emojify;
emojify = function (root) { if (root) { const tw = document.createTreeWalker(root, NodeFilter.SHOW_TEXT), T = []; let n; while (n = tw.nextNode()) { PR.lastIndex = 0; if (PR.test(n.nodeValue) && !/^(TEXTAREA|SCRIPT|STYLE)$/.test(n.parentNode.nodeName)) T.push(n) }
    for (const x of T) { const f = document.createDocumentFragment(); for (const p of x.nodeValue.split(PR)) { if (!p) continue; if (PM[p]) { const im = document.createElement('img'); im.className = 'emj hi'; im.alt = ''; im.src = I[PM[p]]; f.appendChild(im) } else f.appendChild(document.createTextNode(p)) } x.parentNode.replaceChild(f, x) } }
  emo0(root) };

/* ---------- games: plays, wins, last played ---------- */
const GM = {}; for (const [a, card, logo, sub, col] of GLIST) GM[{playpuzz: 'puzzle'}[a] || a.slice(4)] = {a, card, logo, sub, col};
GM.party = {a: 'playparty', card: 'ptcard', logo: null, sub: 'ZERA! PARTY', col: '#ffd23f'};
const IDS = Object.keys(GM), MG = window.GZMG, idOf = a => IDS.find(k => GM[k].a === a);
const wins = id => (E.gw && E.gw[id]) || 0, allWins = () => Object.values(E.gw || {}).reduce((a, b) => a + b, 0), crowned = () => IDS.filter(k => wins(k) > 0).length;
const daily1 = () => { let h = 11; for (const c of today()) h = (h * 33 + c.charCodeAt(0)) >>> 0; return IDS[h % IDS.length] }, GD = 100;
addEventListener('gz-open', () => { const id = gOpen; if (!GM[id]) return; E.gp = E.gp || {}; E.gp[id] = (E.gp[id] || 0) + 1; E.gl = [id].concat((E.gl || []).filter(x => x !== id)).slice(0, 13); saveE() });
{ const m0 = window.ZG.mission; window.ZG.mission = (id, n, mx) => { m0(id, n, mx); const g = /win$/.test(id) && MG[id]; if (!g || !GM[g]) return; E.gw = E.gw || {}; E.gw[g] = (E.gw[g] || 0) + 1; if (g === daily1() && E.gd !== today()) { E.gd = today(); E.gdp = 1; E.gold += GD } saveE() } }
/* last matches: a game reports its gold (match over) and, if won, its win, in either order */
let mh = null, won = 0; const over = n => { const g = (E.gl || [])[0]; if (!g || !document.getElementById('blastf')) return; mh = {d: Date.now(), g, n: Math.max(0, n | 0), w: Date.now() - won < 4000 ? 1 : 0}; E.mh = [mh].concat(E.mh || []).slice(0, 30); saveE() };
{ const a0 = window.ZG.addGold, m1 = window.ZG.mission; window.ZG.addGold = n => { a0(n); over(n) }; window.ZG.mission = (id, n, mx) => { m1(id, n, mx); if (!/win$/.test(id)) return; won = Date.now(); if (mh && won - mh.d < 4000 && !mh.w) { mh.w = 1; E.mh[0] = mh; saveE() } } }
window.gzMatches = () => { const m = E.mh || []; if (!m.length) return ''; const loc = {pt: 'pt-BR', en: 'en-GB', tr: 'tr-TR'}[lang]; return `<div class="title2 sm">${L('Son maçlar', 'Last matches', 'Últimas partidas')}</div><div class="mhl">${m.slice(0, 15).filter(x => GM[x.g]).map(x => `<div class="mhr${x.w ? ' w' : ''}"><img alt="" src="${U2[GM[x.g].card].src}"><b>${x.g.toUpperCase()}</b><small>${new Date(x.d).toLocaleString(loc, {day: '2-digit', month: '2-digit', hour: '2-digit', minute: '2-digit'})}</small><span>${x.w ? pic('trophy') + L('Kazandın', 'Won', 'Venceu') : L('Bitti', 'Played', 'Jogou')}</span><i>+${x.n} 🪙</i></div>`).join('')}</div>` };
window.gzOrder = l => { const r = E.gl || [], p = x => { const i = r.indexOf(idOf(x[0])); return i < 0 ? 99 : i }; return l.map((x, i) => [x, i]).sort((a, b) => p(a[0]) - p(b[0]) || a[1] - b[1]).map(x => x[0]) };
window.gzWins = a => { const n = wins(idOf(a)); return n ? `<span class="gw">${pic('trophy')}${n}</span>` : '' };

/* ---------- pages ---------- */
const dayCard = () => { const id = daily1(), g = GM[id], got = E.gd === today(), nm = 'ZERA! ' + id.toUpperCase(); return `<div class="gday${got ? ' got' : ''}" data-a="${g.a}" style="--gc:${g.col}"><img class="gdi" alt="" src="${U2[g.card].src}"><div class="gdt"><small>${L('Günün oyunu', 'Game of the day', 'Jogo do dia')}</small><b>${nm}</b><span>${got ? '✓ ' + L('Ödülü aldın', 'Reward claimed', 'Prêmio recebido') : L('İlk galibiyete +' + GD, 'First win gives +' + GD, 'Primeira vitória dá +' + GD) + ' 🪙'}</span></div><button class="btn pri sm3" data-a="${g.a}">${t('play')}</button></div>` };
{ const h0 = B.home; B.home = function () { const s = h0.call(B), m = '<div class="sec"><b>⚡', i = s.indexOf(m); return i < 0 ? s + dayCard() : s.slice(0, i) + dayCard() + s.slice(i) } }
const two = (a, b, c) => `<div class="col">${a}</div><div class="col${c ? ' ' + c : ''}">${b}</div>`, cutAt = (s, m) => { const i = s.indexOf(m); return i < 0 ? [s, ''] : [s.slice(0, i), s.slice(i)] };
{ const m0 = B.missions; B.missions = function () { let i = 0; const s = m0.call(B).replace(/<span class="mi">[^<]*<\/span>/g, x => { const m = MS[i++], g = m && GM[MG[m.id]]; return g ? `<span class="mi"><img class="mga" alt="" src="${U2[g.card].src}"></span>` : x }), [a, b] = cutAt(s, '<div class="title2 sm">' + t('n_missions')); return two(a, b) } }
{ const s0 = B.shop; B.shop = function () { const s = s0.call(B), [a, b] = cutAt(s, '<div class="lg zt">'); return a ? two(a, b, 'grow') : s } }
{ const c0 = B.community; B.community = function () { const s = c0.call(B), [a, r] = cutAt(s, '<div class="sec">'), [b, room] = cutAt(r, '<div class="cmroom">'); return two(a + room, b) } }
const BP = ['ticket', 'target', 'medal', 'boot', 'shield', 'crown', 'bolt', 'calendar', 'trophy', 'chest', 'gem', 'parcel'];
const fav = () => { const p = E.gp || {}, k = Object.keys(p).filter(x => GM[x]).sort((a, b) => p[b] - p[a])[0]; return k ? `<img class="pfv" alt="ZERA! ${k.toUpperCase()}" src="${U2[GM[k].card].src}">` : '-' };
{ const p0 = B.profile; B.profile = function () { let s = p0.call(B); s = s.replace(/<div>([^<]*)<b>⛰<\/b><\/div>/, (x, l) => `<div>${L('Galibiyet', 'Wins', 'Vitórias')}<b>${allWins()}</b></div><div>${l}<b>${fav()}</b></div>`);
  const shelf = `<div class="title2 sm">${L('Kupa rafı', 'Trophy shelf', 'Estante de troféus')} (${crowned()}/${IDS.length})</div><div class="shelf">${['party'].concat(IDS.filter(k => k !== 'party')).map(k => { const g = GM[k], w = wins(k); return `<div class="shf${w ? '' : ' lk'}${k === 'party' ? ' top' : ''}" data-a="${g.a}" style="--gc:${g.col}"><img class="sga" alt="" loading="lazy" src="${U2[g.card].src}"><b>${k.toUpperCase()}</b><span>${pic('trophy')}${w}</span></div>` }).join('')}</div>`;
  let i = 0; s = s.replace(/(<div class="bd(?: lk)?"><span>)<img[^>]*bdi[^>]*>/g, (x, a) => a + pic(BP[i++] || 'medal', 'bdi'));   // painted badge pictures, in BGS order
  const [a, b] = cutAt(s, '<div class="title2 sm">'); return two(a, shelf + b) } }
for (const [k, a] of Object.entries({b_w1: ['İlk galibiyet', 'First win', '1ª vitória'], b_w25: ['25 galibiyet', '25 wins', '25 vitórias'], b_w100: ['100 galibiyet', '100 wins', '100 vitórias'], b_all: ['Her oyunda kupa', 'A cup in every game', 'Taça em cada jogo']})) { I18.tr[k] = a[0]; I18.en[k] = a[1]; I18.pt[k] = a[2] }
BGS.push(['🏆', () => allWins() >= 1, 'b_w1'], ['🏆', () => allWins() >= 25, 'b_w25'], ['🏆', () => allWins() >= 100, 'b_w100'], ['👑', () => crowned() === IDS.length, 'b_all']);
/* nickname, hero and ranking pages stand on the same background as the hub */
const show1 = show; show = function (h, c = '') { panel.dataset.tab = 'sub'; show1(h, c || (state === 'ui' ? 'page' : '')) };
const hub1 = hub, TO = ['home', 'games', 'community', 'missions', 'shop', 'profile']; let tab0 = 'home'; hub = function () { hub1(); panel.dataset.tab = tab; if (tab !== tab0) { panel.classList.add('slide'); if (TO.indexOf(tab) < TO.indexOf(tab0)) panel.classList.add('rev'); tab0 = tab } if (E.gdp && popEl.className !== 'on') { E.gdp = 0; saveE(); popup('🏆', L('Günün oyununu kazandın!', 'You won the game of the day!', 'Você venceu o jogo do dia!'), '+' + GD + ' 🪙', okb()); S('win_fanfare', .8) } };
{ const s0 = settingsP; settingsP = function () { s0(); cur = settingsP; panel.dataset.tab = 'settings' } }

/* ---------- loading screen: the game's own picture, how to win, real progress ---------- */
const TIP = {
  blast: [['Kurukafalı taşlar patlayacak yerleri gösterir.', 'Skull stones show where it will blow up.', 'As caveiras mostram onde vai explodir.'], ['Elendin mi? Kenardan bomba at, birini vurursan geri dön.', 'Knocked out? Throw bombs from the edge to get back in.', 'Eliminado? Jogue bombas da borda para voltar.']],
  wars: [['Rüzgâra bak, sonra gücü ayarla.', 'Check the wind first, then set the power.', 'Veja o vento antes de ajustar a força.'], ['Zemini oyup rakibi aşağı düşürebilirsin.', 'Dig the ground away and drop your rival.', 'Cave o chão e derrube o rival.']],
  gift: [['Altın hediye 3 puan ama seni yavaşlatır.', 'The golden gift is worth 3 but slows you down.', 'O presente dourado vale 3, mas deixa você lento.'], ['Rakibin bahçesine elin boş girersen hediye çalabilirsin.', 'Enter a rival yard empty-handed to steal a gift.', 'Entre no quintal rival de mãos vazias para roubar.']],
  paint: [['En çok alanı boyayan kazanır, köşeleri unutma.', 'Most paint wins, so do not forget the corners.', 'Quem pinta mais vence; não esqueça os cantos.'], ['Turboyla çarparsan rakibin döner.', 'Ram with turbo to spin your rival out.', 'Bata com turbo para rodar o rival.']],
  laser: [['İnce çizgi, ışının nereden geçeceğini gösterir.', 'The thin line shows where the beam will pass.', 'A linha fina mostra por onde o raio vai passar.'], ['Kırmızı ışının üstünden zıpla, mavi duvardan kaç.', 'Jump the red beam, get away from the blue wall.', 'Pule o raio vermelho e fuja da parede azul.']],
  bridge: [['İki kişi aynı köprüyü seçerse köprü çöker.', 'If two players pick the same bridge, it falls.', 'Se dois escolhem a mesma ponte, ela cai.'], ['Büyük ödülü herkes ister. Bazen küçüğü akıllıcadır.', 'Everyone wants the big prize. Small can be smart.', 'Todos querem o maior prêmio. Às vezes o menor é melhor.']],
  snow: [['Topun büyüdükçe ağırlaşır, daha sert çarparsın.', 'A bigger ball is heavier and hits harder.', 'Bola maior pesa mais e bate mais forte.'], ['Buz parça parça kopar, çatlayan yerden kaç.', 'The ice breaks off piece by piece, leave the cracks.', 'O gelo se solta em pedaços; saia das rachaduras.']],
  puzzle: [['Önce köşeleri ve kenarları yerleştir.', 'Place the corners and edges first.', 'Comece pelos cantos e pelas bordas.'], ['İki parçaya dokun, yerleri değişsin.', 'Tap two pieces to swap them.', 'Toque em duas peças para trocá-las.']],
  disco: [['Renk söylenince en yakın kareye koş.', 'When the colour is called, run to the closest tile.', 'Quando chamarem a cor, corra para o quadrado mais perto.'], ['Karenin ortasında dur, kenardakiler itilir.', 'Stand in the middle of the tile, edges get shoved.', 'Fique no meio do quadrado para não ser empurrado.']],
  tick: [['Bomba sende mi? En yakındakine koş.', 'Got the bomb? Run at the closest player.', 'Está com a bomba? Corra até o mais próximo.'], ['Atılmayı fitil kısalınca kullan.', 'Save your dash for a short fuse.', 'Guarde a investida para o fim do pavio.']],
  crown: [['Işıklı alanda taç iki kat puan verir.', 'The crown scores double in the floodlight.', 'Na área iluminada a coroa vale o dobro.'], ['Kralı yumrukla, tacı ilk sen kap.', 'Punch the king and be first to the crown.', 'Dê um soco no rei e pegue a coroa primeiro.']],
  lava: [['Düğmeyi basılı tutarsan daha uzağa zıplarsın.', 'Hold the button to jump further.', 'Segure o botão para pular mais longe.'], ['Altın merdane üstten geçer, sakın zıplama.', 'The golden pin passes overhead, do not jump.', 'O rolo dourado passa por cima, não pule.']],
  party: [['Eşyalarını sakla, son turda işe yarar.', 'Save your items, they matter in the last turns.', 'Guarde seus itens para as últimas rodadas.'], ['Mini oyunları kazanan tahtada öne geçer.', 'Win the mini games to get ahead on the board.', 'Vença os minijogos para avançar no tabuleiro.']],
  climb: [['Ne kadar hızlı koşarsan o kadar yükseğe zıplarsın.', 'The faster you run, the higher you jump.', 'Quanto mais rápido, mais alto você pula.'], ['Aynı anda iki kat zıpla, kombo başlasın.', 'Jump two floors at once to start a combo.', 'Pule dois andares de uma vez para o combo.']]};
gzLoad = function (on, logo) { let d = document.getElementById('gzld'); const id = gOpen;
  if (!on) { window.__gzProg = null; if (!d) return; clearInterval(d._t); d.querySelector('.lb i').style.transform = 'none'; setTimeout(() => { d.classList.add('out'); setTimeout(() => d.remove(), 380) }, 260); return }
  if (d) { clearInterval(d._t); d.remove() } d = document.createElement('div'); d.id = 'gzld'; const g = GM[id] || {card: 'cclimb', col: '#ff5fd8'}, src = U2[g.card].src, tp = TIP[id] && TIP[id][Math.random() * TIP[id].length | 0], lg = id !== 'party' && logo;
  d.style.setProperty('--gc', g.col); d.innerHTML = `<div class="lbg" style="background-image:url(${src})"></div><div class="lc"><div class="lp${id === 'party' ? ' w' : ''}"><img alt="" src="${src}">${lg ? `<img class="ll" alt="" src="${lg}">` : ''}</div>${tp ? `<p>${tp[lang === 'tr' ? 0 : lang === 'pt' ? 2 : 1]}</p>` : ''}<div class="lb"><i></i></div><b></b></div>`; document.body.appendChild(d);
  const bar = d.querySelector('.lb i'), lb = d.querySelector('b'), t0 = Date.now(), W1 = L('Yükleniyor', 'Loading', 'Carregando'), W2 = L('Bağlantı yavaş, sürüyor', 'Slow connection, still going', 'Conexão lenta, continuando'); let p = 0, goal = 4; window.__gzProg = v => { goal = Math.max(goal, 4 + v * 92) };
  d._t = setInterval(() => { p += (goal - p) * .2; bar.style.transform = `translateX(${p - 100}%)`; lb.textContent = (Date.now() - t0 > 15000 ? W2 : W1) + ' ' + Math.round(p) + '%' }, 90) };

/* ---------- background layer: stays in place while pages change, so only the page is painted again ---------- */
const bg = document.createElement('div'); bg.id = 'hubbg'; bg.innerHTML = Array.from({length: 9}, (_, i) => `<i style="left:${(i * 37 + 9) % 96}%;bottom:${20 + (i * 23) % 50}%;animation-delay:${-i * 1.7}s;animation-duration:${9 + i % 4 * 2}s;--s:${(3 + i % 3 * 1.6).toFixed(1)}"></i>`).join(''); stage.insertBefore(bg, panel);

const u = 'var(--u)', st = document.createElement('style'); st.textContent = `
#hubbg{display:none;position:absolute;inset:0;z-index:4;background:#1a0b33 url(${I.homebg}) center top/cover no-repeat;overflow:hidden;pointer-events:none}
#hubbg:has(+#panel.hub:not(.hide)),#hubbg:has(+#panel.page:not(.hide)){display:block}#panel#panel.page{background:none}#pop .pt{text-align:center}
#hubbg::after{content:"";position:absolute;inset:0;background:linear-gradient(#0c021f00 0,#0c021f55 45%,#0c021fb0 100%)}
#hubbg:has(+#panel:not([data-tab=home]))::after{background:linear-gradient(#0c021f66 0,#0c021fb8 30%,#0c021fd0 100%)}
#hubbg i{position:absolute;width:calc(${u}*var(--s));height:calc(${u}*var(--s));border-radius:50%;background:#ffd98a;box-shadow:0 0 calc(${u}*8) calc(${u}*2) #ffb54a99;opacity:0;animation:hbup 10s linear infinite;will-change:transform,opacity}
@keyframes hbup{0%{transform:translate(0,0);opacity:0}20%{opacity:.9}70%{opacity:.7}100%{transform:translate(calc(${u}*26),calc(${u}*-190));opacity:0}}
#panel#panel.hub{background:none!important}
#panel img.hi{height:1.45em!important;width:1.45em!important;object-fit:contain;margin:0 .1em!important;vertical-align:-.38em;filter:none!important}#pop img.hi{height:1.35em!important;width:auto!important;vertical-align:-.3em}
#panel .mi img.hi{height:calc(${u}*36)!important;width:calc(${u}*36)!important}#panel .zch img.hi{height:calc(${u}*46)!important;width:calc(${u}*46)!important;margin:0!important}
#panel .cell img.hi{height:calc(${u}*26)!important;width:calc(${u}*26)!important}
/* header */
#panel .hd .hn{background:linear-gradient(180deg,#5a2196,#2c0b58)!important;border:calc(${u}*2) solid #ff5fd8;border-radius:calc(${u}*14);box-shadow:inset 0 calc(${u}*2) 0 #ffffff26,0 calc(${u}*3) 0 #1a0436;padding:calc(${u}*4) calc(${u}*10) calc(${u}*6)!important;font:800 calc(${u}*14)/1.25 "Baloo 2",system-ui!important}
#panel .hd .hn .xb{height:calc(${u}*13)!important;margin-top:calc(${u}*2);background:#14042b!important;box-shadow:inset 0 0 0 calc(${u}*1) #ffffff2e}
#panel .hd .hn .xb i{border-radius:99px;background:linear-gradient(90deg,#ff3fd0,#ffd23f)}
#panel .hd .hn .xb span{left:0;right:0;text-align:center;font:800 calc(${u}*9.5)/calc(${u}*13) system-ui!important;text-shadow:0 1px 2px #000}
/* game of the day */
#panel .gday{position:relative;flex:none;width:100%;display:flex;align-items:center;gap:calc(${u}*10);padding:calc(${u}*7) calc(${u}*10) calc(${u}*7) calc(${u}*7);text-align:left;cursor:pointer;border-radius:calc(${u}*18);border:calc(${u}*2.5) solid var(--gc);background:linear-gradient(100deg,color-mix(in srgb,var(--gc) 42%,#2a1060),#2c0b58 70%);box-shadow:inset 0 calc(${u}*2) 0 #ffffff2e,0 calc(${u}*4) 0 #1a0436}
#panel .gday .gdi{height:calc(${u}*66);width:calc(${u}*66);object-fit:cover;border-radius:calc(${u}*13);margin:0;filter:none;flex:none}
#panel .gdt{flex:1;min-width:0;display:flex;flex-direction:column;gap:calc(${u}*1)}#panel .gdt small{font:800 calc(${u}*11)/1.2 system-ui;color:#ffe08a}#panel .gdt b{font:900 calc(${u}*18)/1.1 system-ui;color:#fff}#panel .gdt span{font:700 calc(${u}*12)/1.3 system-ui;color:#f3e6ff}#panel .gday.got .gdt span{color:#9dffb4}
#panel .gday .btn{width:auto!important;min-width:calc(${u}*78);padding:0 calc(${u}*12);height:calc(${u}*40);font-size:calc(${u}*15)}
/* wins on the tiles, trophy shelf */
.gt .gw{position:absolute;left:calc(${u}*6);top:calc(${u}*6);z-index:1;display:flex;align-items:center;background:#1a0733d9;border-radius:99px;padding:calc(${u}*2) calc(${u}*8) calc(${u}*2) calc(${u}*3);font:900 calc(${u}*12)/1 system-ui;color:#ffe08a}
#panel .gt .gw img.hi{height:calc(${u}*17)!important;width:calc(${u}*17)!important}
#panel .shelf{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:calc(${u}*7);width:100%;flex:none}
#panel .shf{position:relative;border-radius:calc(${u}*13);border:calc(${u}*2) solid var(--gc);background:#1f0a3d;overflow:hidden;cursor:pointer;padding-bottom:calc(${u}*5)}
#panel .shf .sga{display:block;width:100%;height:auto;aspect-ratio:1/.82;object-fit:cover;margin:0;filter:none}#panel .shf b{display:block;font:800 calc(${u}*10.5)/1 system-ui;margin:calc(${u}*5) 0 calc(${u}*3)}#panel .shf span{font:900 calc(${u}*13)/1 system-ui;color:#ffe08a}
#panel .shf.lk{border-color:#ffffff30}#panel .shf.lk .sga{filter:grayscale(.75) brightness(.6)}#panel .shf.lk span{opacity:.55}
#panel .shf.top{grid-column:1/-1}#panel .shf.top .sga{aspect-ratio:4.4/1;object-position:center 30%}
#panel .pfv{height:calc(${u}*30)!important;width:calc(${u}*30);object-fit:cover;border-radius:calc(${u}*8);margin:0 auto!important;display:block}
#panel[data-tab=profile] .stat{width:100%}#panel[data-tab=profile] .stat div{flex:1;padding:calc(${u}*6) calc(${u}*4);background:linear-gradient(180deg,#4b1a86,#2c0b58);border-color:#c552ff88}#panel[data-tab=profile] .stat b{font-size:calc(${u}*22);min-height:calc(${u}*30);display:grid;place-items:center}
#panel[data-tab=profile] .body>.col>.btn,#panel[data-tab=missions] .body>.col>.btn{flex:none;align-self:center}
#panel[data-tab=profile] .prow{background:linear-gradient(180deg,#4b1a86e6,#2c0b58e6);border:calc(${u}*2) solid #ffd23f;border-radius:calc(${u}*18);padding:calc(${u}*8) calc(${u}*12)}
#panel .mhl{width:100%;flex:none;display:flex;flex-direction:column;gap:calc(${u}*5)}#panel .mhr{display:flex;align-items:center;gap:calc(${u}*9);background:linear-gradient(180deg,#4b1a86f0,#2c0b58f0);border:calc(${u}*2) solid #c552ff66;border-radius:calc(${u}*13);padding:calc(${u}*4) calc(${u}*10) calc(${u}*4) calc(${u}*4);font:700 calc(${u}*12.5)/1.2 system-ui;text-align:left}#panel .mhr.w{border-color:#ffd23f}#panel .mhr img:first-child{height:calc(${u}*36);width:calc(${u}*36);object-fit:cover;border-radius:calc(${u}*9);margin:0;filter:none}#panel .mhr b{font:900 calc(${u}*13.5)/1 system-ui;min-width:calc(${u}*56)}#panel .mhr small{color:#d9c8f5;flex:1;font-size:calc(${u}*11.5)}#panel .mhr.w span{color:#ffe08a}#panel .mhr i{font-style:normal;color:#ffe08a}
#panel.hub[data-tab=settings]{overflow-y:auto}#panel.hub[data-tab=settings],#panel.hub[data-tab=settings] :not(input){touch-action:pan-y}#panel.hub[data-tab=settings]>*{flex:none}
#panel .zst{background:linear-gradient(#1a064000 55%,#1a064066),url(${I.shopbg}) center 40%/cover!important}
#gzld{position:fixed;inset:0;z-index:2147483600;background:#12062b;display:flex;align-items:center;justify-content:center;overflow:hidden;transition:opacity .35s;font-family:"Baloo 2",system-ui,sans-serif;color:#fff}#gzld.out{opacity:0;pointer-events:none}
#gzld .lbg{position:absolute;inset:-30px;background-size:cover;background-position:center;filter:blur(16px) brightness(.45) saturate(1.2)}
#gzld .lc{position:relative;display:flex;flex-direction:column;align-items:center;gap:min(16px,2.4vh);width:min(86vw,460px);animation:ldin .35s ease-out}@keyframes ldin{from{opacity:0;transform:scale(.94)}}
#gzld .lp{position:relative;width:min(66vw,42vh,300px);aspect-ratio:1;border-radius:24px;border:4px solid var(--gc);box-shadow:0 6px 0 color-mix(in srgb,var(--gc) 45%,#000),0 0 40px color-mix(in srgb,var(--gc) 55%,transparent);margin-bottom:min(30px,4vh)}#gzld .lp.w{width:min(84vw,70vh,440px);aspect-ratio:16/9;margin-bottom:6px}
#gzld .lp>img:first-child{width:100%;height:100%;object-fit:cover;border-radius:20px;display:block}#gzld .ll{position:absolute;left:50%;bottom:-13%;width:82%;max-height:50%;object-fit:contain;transform:translateX(-50%);filter:drop-shadow(0 5px 8px #000b);animation:ldlg 1.1s ease-in-out infinite alternate}@keyframes ldlg{to{transform:translateX(-50%) scale(1.05) rotate(-1.5deg)}}
#gzld p{margin:0;font-weight:700;font-size:16px;line-height:1.3;text-align:center;text-wrap:balance;text-shadow:0 2px 4px #000a}
#gzld .lb{width:100%;height:18px;border-radius:99px;background:#0d0322;border:3px solid #ffd23f;overflow:hidden}#gzld .lb i{display:block;height:100%;border-radius:99px;background:linear-gradient(90deg,#ff3fd0,#ff8a2a 55%,#ffd23f);transform:translateX(-100%);transition:transform .2s linear}#gzld b{font-weight:800;font-size:14px;opacity:.9}
/* pages slide in when the tab changes */
#panel.hub.slide .body{animation:hbin .26s cubic-bezier(.2,.9,.3,1)}#panel.hub.slide.rev .body{animation-name:hbinr}@keyframes hbin{from{opacity:0;transform:translateX(calc(${u}*34))}}@keyframes hbinr{from{opacity:0;transform:translateX(calc(${u}*-34))}}
/* mission rows and streak days on solid plates */
#panel .mrow{background:linear-gradient(180deg,#4b1a86f0,#2c0b58f0);border-color:#c552ff77}#panel .mrow.rdy{border-color:#ffd23f}#panel .cell{background:linear-gradient(180deg,#4b1a86f0,#2c0b58f0);border-color:#c552ff66}#panel .cell.lock{opacity:.8}#panel .cell.now{border-color:#ffd23f}
#panel .mi{flex:none;width:calc(${u}*46);text-align:center}#panel .mi img.mga{display:block;height:calc(${u}*46);width:calc(${u}*46);object-fit:cover;border-radius:calc(${u}*11);margin:0;filter:none}
#panel .cme{background:#2c0b58cc;border-radius:calc(${u}*14);padding:calc(${u}*10)}#panel .cmroom{background:linear-gradient(135deg,#1b2f7fe6,#10485ae6)}
.body>.col{display:contents}
/* wide screens */
@media (min-aspect-ratio:9/8){#app::before{content:"";position:absolute;inset:-40px;background:url(${I.homewide}) center 30%/cover;filter:blur(9px) brightness(.62)}html.gzwide #app::before{display:none}}
#panel.hub .gzlg{width:calc(${u}*262)!important}
html.gzwide #stage{width:100vw;height:100dvh;box-shadow:none}
#panel .bd img.hi.bdi{height:calc(${u}*34)!important;width:calc(${u}*34)!important}#panel .phero img.ph,#panel .gt img.ga{height:100%;width:100%;margin:0;filter:none}
html.gzwide #hubbg{background:#1a0b33 url(${I.homewide}) center 30%/cover no-repeat}
html.gzwide #panel.hub .hd{padding-right:calc(${u}*50)}html.gzwide #panel[data-tab=settings] .hd{padding-right:0}
html.gzwide #panel.hub{padding:calc(${u}*14) calc(${u}*20) calc(${u}*12);gap:calc(${u}*12)}
html.gzwide #panel.hub>*{max-width:calc(${u}*1060)}
html.gzwide #panel:not([data-tab=sub]) .hd{background:url(${GZLOGO}) center/auto 100% no-repeat;position:relative}
html.gzwide #panel .hd .hn{max-width:calc(${u}*220);margin-right:auto}html.gzwide #panel .hd .cur{flex-direction:row;gap:calc(${u}*8)}
html.gzwide #panel.hub .nav{max-width:calc(${u}*640)}
html.gzwide #panel .body{display:grid;grid-template-columns:repeat(12,minmax(0,1fr));grid-auto-rows:min-content;gap:calc(${u}*12);align-content:start}
html.gzwide #panel .body>*{grid-column:span 12}
html.gzwide #panel .body>.col{display:flex;flex-direction:column;align-items:center;gap:calc(${u}*9);grid-column:span 5;min-width:0}html.gzwide #panel .body>.col+.col{grid-column:span 7}
html.gzwide #panel .body>.col:first-child{position:sticky;top:0;align-self:start}
html.gzwide #panel[data-tab=home] .gzlg,html.gzwide #panel[data-tab=home] .sec:has(+.cmh){display:none}
html.gzwide #panel[data-tab=home] .phero{grid-column:1/8;grid-row:1/6;aspect-ratio:auto;height:100%;min-height:calc(${u}*262);order:1}
html.gzwide #panel[data-tab=home] .zrow,html.gzwide #panel[data-tab=home] .gday,html.gzwide #panel[data-tab=home] .box{grid-column:8/13;order:2}
html.gzwide #panel[data-tab=home] .sec{order:3}html.gzwide #panel[data-tab=home] .qrow{order:4;overflow:visible}
html.gzwide #panel .qrow .gt{flex:1 1 0;min-width:0}html.gzwide #panel .qrow .gt:nth-child(n+7){display:none}
html.gzwide #panel[data-tab=home] .cmh,html.gzwide #panel[data-tab=home] .card{grid-column:span 6;order:5;aspect-ratio:auto;height:calc(${u}*190)!important}
html.gzwide #panel[data-tab=games] .phero{aspect-ratio:auto;height:calc(${u}*210)}html.gzwide #panel .phero .ph{object-position:center 28%}
html.gzwide #panel .gtiles{grid-template-columns:repeat(6,minmax(0,1fr))}
html.gzwide #panel[data-tab=games] .card{grid-column:3/11}html.gzwide #panel[data-tab=games] .body>.btn{justify-self:center}
html.gzwide #panel[data-tab=shop] .zst{height:calc(${u}*400)}html.gzwide #panel .zg{grid-template-columns:repeat(5,minmax(0,1fr))}
html.gzwide #panel .shelf{grid-template-columns:repeat(6,minmax(0,1fr))}html.gzwide #panel .bds{grid-template-columns:repeat(6,1fr)}
html.gzwide #panel[data-tab=settings]>*{max-width:calc(${u}*520)}html.gzwide #panel[data-tab=settings] .hd{background:none}
@media (hover:hover){#panel .gt,#panel .gday,#panel .phero,#panel .zi,#panel .shf{transition:transform .15s,filter .15s}#panel .gt:hover,#panel .gday:hover,#panel .phero:hover,#panel .zi:hover,#panel .shf:hover{transform:translateY(calc(${u}*-3));filter:brightness(1.1)}}
@media (prefers-reduced-motion:reduce){#hubbg i,#gzld .ll,#gzld .lc,#panel.hub.slide .body{animation:none!important}}`; document.head.appendChild(st);
fit();
})();
