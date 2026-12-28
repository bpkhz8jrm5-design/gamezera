/* GAMEZERA mirrored match: online play for the games with their own engine (ZERA! SNOW, PAINT, WARS). The host's device plays the match for everybody;
   the others send what they do and draw what the host tells them. Rooms, loading and leaving come from lib/znrace.js.
   ZNMIR({diffs, set(diff), M(), drop(), begin(), first(d), lay(d), ev(e), snd: {name: fn}, act(seat, what, v), left(seat), load(d), mood()}) -> null without a room
     begin()   host: start a match          first(d)  guest: start it from the first full news (d.full)
     lay(d)    guest: how things stand now  ev(e)     guest: something just happened (e is what the host gave to say())
     act()     host: a guest did something  left(i)   host: a friend is gone, the computer plays on */
(function () { 'use strict';
const LT = (tr, en, pt) => { const l = window.GZI18N && GZI18N.lang; return l === 'en' ? en : l === 'pt' ? pt : tr }, $ = q => document.querySelector(q);
const css = document.createElement('style'); css.textContent = '.net #diffs,.net #start,.net #menu .help,.net.guest #again{display:none!important}#nw{display:none;font:800 17px/1.4 system-ui;text-align:center;color:#fff;text-shadow:0 2px 4px #000a}.net #nw{display:block}'; document.head.appendChild(css);
const r3 = v => typeof v === 'number' ? Math.round(v * 1000) / 1000 : v;
window.ZNMIR = o => {
  let X = null; const wait = t => { const e = $('#nw'); if (e) e.textContent = t || LT('Arkadaşların bekleniyor…', 'Waiting for your friends…', 'Aguardando seus amigos…') };
  const PN = window.ZRACE ? ZRACE({
    pick(d) { if (o.diffs[d.d]) o.set(d.d); $('#pause').classList.remove('on'); wait(); const g = PN.g; Promise.resolve(o.load && o.load(d)).then(() => { if (PN.g === g) PN.ready() }) },
    go() { X.inp = []; if (PN.host) o.begin(); else o.drop() },
    news() { if (!o.M()) wait(LT('Bekleniyor: ', 'Waiting for: ', 'Aguardando: ') + PN.waiting()); else if (PN.host && !o.M().over) for (const p of o.M().ps) if (p.bot && !p.cpu && !PN.here(p.i)) { p.cpu = true; o.left && o.left(p) } }}) : null;
  if (!PN) return null;
  const H = PN.host; let ev = [], q = 0, t = 0, was = '', full = 0, sg = 0, sq = 0, mt = 0, ms = '';
  X = {PN, host: H, guest: !H, seat: PN.seat, inp: [], rec: 0, LT, seats: [PN.seat, ...[0, 1, 2, 3].filter(i => i !== PN.seat)]};
  if (window.ZWEAR && ZWEAR.seats) ZWEAR.seats(PN.seat, PN.looks);
  const P = i => o.M().ps.find(p => p.i === i); X.at = P;
  X.ai = i => H && !PN.here(i); X.name = i => PN.names[i];
  /* a player's round picture: my own character, and the friends' ones in their colours */
  X.art = (k, ZG) => { if (k !== PN.seat) return ZHUE.pic(ZG.artBot(), k, u => { const e = $('#hp' + k + ' img'); if (e) e.src = u }); const i = new Image(); i.src = ZG.art('blaze'); return i };
  X.lobby = () => { o.drop(); PN.leave(); const z = window.parent.ZG; if (z && z.close) z.close() };
  X.again = () => PN.pick({d: PN.diff, m: o.mood ? o.mood() : 0});
  /* plain numbers and words out of the game's own objects; players become {$: seat}, everything that cannot travel is left out */
  X.pack = (v, skip) => { const ps = o.M().ps, go = v => { if (v == null || typeof v !== 'object') return typeof v === 'function' ? undefined : r3(v); if (ps.includes(v)) return {$: v.i}; if (Array.isArray(v)) return v.map(go); if (Object.getPrototypeOf(v) !== Object.prototype) return undefined; const r = {}; for (const k in v) if (!skip || !skip.includes(k)) { const x = go(v[k]); if (x !== undefined) r[k] = x } return r }; return go(v) };
  X.open = v => { if (!v || typeof v !== 'object') return v; if (v.$ != null) return P(v.$); if (Array.isArray(v)) return v.map(X.open); const r = {}; for (const k in v) r[k] = X.open(v[k]); return r };
  X.say = (...e) => { if (H && ev.length < 120) ev.push(e) };
  /* sounds made while the host works out the match are heard by everybody */
  X.snd = (k, a) => { if (H && X.rec && ev.length < 60) ev.push(['~', k, ...[...a].map(r3)]) };
  X.quiet = f => { const r = X.rec; X.rec = 0; f(); X.rec = r };
  /* host: once per frame. key: when it changes the news goes out at once and surely, with everything in it */
  X.tell = (dt, key, snap) => { if (!H) return; t -= dt; full -= dt; if (ev.length) { PN.send({k: 'be', g: PN.g, e: ev}); ev = [] } const sure = key !== was; if (!sure && t > 0) return; was = key; t = .06; const all = sure || full <= 0; if (all) full = 2.5; PN.send({k: 'bs', g: PN.g, q: ++q, d: snap(all)}, !sure) };
  /* guest: what I do; the stick goes about twenty times a second while it moves */
  X.act = (a, v = 0) => { if (!H) PN.send({k: 'bi', g: PN.g, a, v}) };
  X.move = (v, dt) => { mt -= dt; const n = JSON.stringify(v = v.map(r3)); if (mt > (n === ms ? 0 : .2)) return; mt = .25; ms = n; PN.send({k: 'bi', g: PN.g, a: 'm', v, n: ++q}, true) };
  /* host: the stick of a friend's device, let go when nothing was heard for a second */
  X.stick = p => { const i = X.inp[p.i]; return i && performance.now() - i.at < 1000 ? i.v : null };
  if (H) PN.on('bi', (m, i) => { const M = o.M(); if (!M || M.over || m.g !== PN.g || i < 1) return; const p = P(i); if (!p || p.cpu) return; if (m.a === 'm') { const c = X.inp[i]; if (!Array.isArray(m.v) || c && m.n <= c.n) return; X.inp[i] = {n: m.n, at: performance.now(), v: m.v.map(x => Number.isFinite(x) ? x : 0)} } else o.act(p, m.a, m.v) });
  else {
    PN.on('bs', m => { if (m.g !== PN.g || !m.d) return; if (sg !== m.g) { sg = m.g; sq = 0; if (o.M()) o.drop() } if (m.q <= sq) return; sq = m.q; const M = o.M(); if (!M) { if (m.d.full && !m.d.over) o.first(m.d) } else if (!M.over) o.lay(m.d) });
    PN.on('be', m => { const M = o.M(); if (m.g !== PN.g || !M || M.over || !Array.isArray(m.e)) return; for (const e of m.e) if (e[0] === '~') { const f = o.snd[e[1]]; if (f) f(...e.slice(2)) } else o.ev(e) }) }
  /* the buttons of the game: no menu, no pausing, and every way out leads back to the room */
  X.ready = () => { const b = document.body, back = LT('ODAYA DÖN', 'BACK TO THE ROOM', 'VOLTAR À SALA'); b.classList.add('net'); b.classList.toggle('guest', !H); const n = document.createElement('div'); n.id = 'nw'; const s = $('#start'); s.parentNode.insertBefore(n, s); wait();
    $('#back').textContent = '‹ ' + back; $('#tomenu').textContent = back; $('#pmenu').textContent = back; const c = $('#pause b'); if (c) c.textContent = LT('Maç sürüyor', 'The match goes on', 'A partida continua');
    $('#back').onclick = $('#tomenu').onclick = $('#pmenu').onclick = X.lobby; $('#again').onclick = X.again; if (H) { if (o.diffs[PN.diff]) o.set(PN.diff); X.again() } };
  return X };
})();
