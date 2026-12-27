/* GAMEZERA side-by-side match: for games where nobody touches anybody (ZERA! ROCK, ZERA! PUZZLE). Every device plays its own full game on its own clock
   and only tells the others how it is doing, so a slow line can never spoil the play. The host picks what is played and passes the news around.
   ZRACE({pick(d), go(late), news()}) -> null without a room, or the match: */
(function () { 'use strict';
const net = () => { try { return window.parent !== window && window.parent.GZNET || null } catch (e) { return null } };
/* the first-time "how to play" card of the hub is still up: the match waits for its reader */
const reading = () => { try { const d = window.parent.document.getElementById('gzld'); return !!d && !d.classList.contains('out') } catch (e) { return false } };
const num = v => Number.isFinite(+v) ? Math.max(0, Math.min(1e7, +v)) : 0;
window.ZRACE = hooks => { const N = net(), r = N && N.room; if (!r || !r.game || !r.game.seats.includes(r.me)) return null;
  const seats = r.game.seats.slice(), at = id => seats.indexOf(id), up = new Set(), gone = new Set(), off = [];
  let what = null, last = 0, went = 0, wait = 0, dirty = 0, end = false;
  const M = {host: r.host, seat: at(r.me), diff: r.game.diff, looks: r.game.looks, id: i => seats[i], names: r.game.names.map(n => String(n || '').replace(/[<>&"'`]/g, '').slice(0, 14)), g: 0, st: []};
  const on = (k, f) => off.push(N.on(k, (m, from) => { if (!end) f(m, from) }));
  /* messages of the game itself; f gets the message and the seat it came from */
  M.on = (k, f) => on(k, (m, from) => f(m, M.host ? at(from) : 0)); M.send = (m, fast, to) => { if (!end) N.send(m, fast, to) };
  /* who is still playing along: in the room, and not back in the lobby */
  M.here = i => { const q = N.room; return !!seats[i] && !gone.has(i) && !!q && q.list.some(p => p.id === seats[i]) };
  M.rows = () => seats.map((s, i) => ({i, name: M.names[i], me: i === M.seat, here: M.here(i), s: 0, c: 0, h: 0, ...M.st[i]})).filter(p => p.here || p.f);
  M.over = () => seats.every((s, i) => !M.here(i) || M.st[i] && M.st[i].f);
  M.waiting = () => seats.map((s, i) => M.here(i) && !up.has(i) ? M.names[i] : '').filter(Boolean).join(', ');
  const round = d => { M.g = d.g; M.st = []; what = d.d; hooks.pick(d.d) };
  const go = () => { if (went || !up.has(0)) return; clearTimeout(wait); went = performance.now(); N.send({k: 'rgo', g: M.g, e: 0}); hooks.go(0) };
  const check = () => { if (M.host && what && !went && up.has(0) && !M.waiting()) go() };
  const tell = () => { dirty = 0; N.send({k: 'rst', g: M.g, a: seats.map((s, i) => gone.has(i) ? 0 : M.st[i] || null)}) };
  /* host: this is what we play now */
  M.pick = d => { if (!M.host) return; up.clear(); went = 0; last = 0; clearTimeout(wait); wait = setTimeout(() => { up.add(0); go() }, 25000); const m = {k: 'rpick', g: M.g + 1, d}; N.send(m); round(m) };
  /* this device has loaded it */
  M.ready = () => { if (reading()) { const g = M.g; setTimeout(() => { if (!end && M.g === g) M.ready() }, 150); return } if (M.host) { up.add(0); check() } else N.send({k: 'rup', g: M.g}) };
  /* how am I doing: s points, c combo, h hit rate in percent, f finished */
  M.say = (s, c, h, f) => { M.st[M.seat] = {s: Math.round(s), c, h, f: f ? 1 : 0}; const t = performance.now(); if (!f && t - last < 220) return; last = t; if (M.host) tell(); else N.send({k: 'rst', g: M.g, me: M.st[M.seat]}, !f) };
  M.leave = () => { if (end) return; if (!M.host) N.send({k: 'rbye'}); end = true; clearTimeout(wait); off.forEach(f => f()); if (N.closed) N.closed() };
  if (M.host) {
    on('rhi', (m, from) => { const i = at(from); if (i < 1) return; gone.delete(i); if (what) N.send({k: 'rpick', g: M.g, d: what}, false, from) });
    on('rup', (m, from) => { const i = at(from); if (i < 1 || m.g !== M.g) return; up.add(i); if (went) N.send({k: 'rgo', g: M.g, e: (performance.now() - went) / 1000}, false, from); else { hooks.news(); check() } });
    on('rst', (m, from) => { const i = at(from), s = m.me; if (i < 1 || m.g !== M.g || !s) return; M.st[i] = {s: num(s.s), c: num(s.c), h: Math.min(100, num(s.h)), f: s.f ? 1 : 0}; hooks.news(); if (s.f) tell(); else if (!dirty && performance.now() - last > 400) dirty = setTimeout(tell, 220) });
    on('rbye', (m, from) => { gone.add(at(from)); tell(); hooks.news(); check() });
    on('left', id => { gone.add(at(id)); tell(); hooks.news(); check() });
  } else {
    on('rpick', m => { if (m.g !== M.g && m.d) round(m) });
    on('rgo', m => { if (m.g === M.g) hooks.go(num(m.e)) });
    on('rst', m => { if (m.g !== M.g || !Array.isArray(m.a)) return; m.a.slice(0, seats.length).forEach((s, i) => { if (s === 0) gone.add(i); else { gone.delete(i); if (s && i !== M.seat) M.st[i] = {s: num(s.s), c: num(s.c), h: Math.min(100, num(s.h)), f: s.f ? 1 : 0} } }); hooks.news() });
    const hi = () => { if (end || M.g) return; N.send({k: 'rhi'}); setTimeout(hi, 2500) }; setTimeout(hi, 0) }
  addEventListener('pagehide', () => { end = true; off.forEach(f => f()) });
  return M };
})();
