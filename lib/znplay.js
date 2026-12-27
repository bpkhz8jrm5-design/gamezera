/* GAMEZERA online match, the part inside a game (used by zcore.js; the connection itself is lib/znet.js in the hub).
   The host plays the real match: friends are players whose stick and buttons arrive over the line, empty places are bots.
   Every other device runs the same game too, so pictures and sounds are its own, but
   - the host's state of the match (everything plain inside M) is laid over it 20 times a second,
   - rivals only repeat the last stick the host saw,
   - your own runner answers at once and is pulled gently to where the host has it.
   A game joins in with `net: {...}` in its runner config:
     own   more fields of your own player that the device decides itself (timers of a button and the like)
     skip  names inside M (or a player) that stay local
     items the kit of lib/zitems.js, when the game uses one
     out() plain data kept outside M; in(x) takes it on the other side
     snap(p, d, e) for games where people do not move freely: puts your own player right after the host saw it e away from where it was here; true = it was moved over
     ref   a list of things outside M (pads of a floor) that M points at; each has its place in the list in .i
     pre(M, s, ps) called on the other side just before the state s is laid over the match: the place to play a big moment (a bang) that s already contains
     play  names of the states in which people run (default: play)
     after(M) called on the other side when a new state was laid over the match, hud(M) now and then to write the scores again
     lead(M, s) moves what a player has to time (rollers, beams) s seconds on, to where it is when the button reaches the host */
const G = (() => { try { return window.parent !== window && window.parent.GZNET || null } catch (e) { return null } })();
const PRE = '\u0001', SKIP = ['ps', 'av', 'lab', 'over'], PSKIP = ['bones', 'ai', 'bot', 'name', 'col', 'tint', 'i', 'labH', 'headUp', 'tw', 'hideLab', 'mood'];   // PSKIP: on a player only
const OWN = ['x', 'y', 'z', 'vx', 'vy', 'vz', 'yaw', 'ground', 'coy', 'want', 'buf', 'nk', 'dcd', 'jcd', 'pcd', 'hold'];
const plain = v => { if (v === null || typeof v !== 'object') return false; const p = Object.getPrototypeOf(v); return p === null || p.constructor && p.constructor.name === 'Object' };
const r3 = v => v === Infinity ? PRE + 'inf' : v === -Infinity ? PRE + '-inf' : v !== v ? PRE + 'nan' : Math.round(v * 1000) / 1000;

export function netplay(env) {   // env: {IN, emote, key(), onStart}
  const N = {on: false, host: false, seat: 0, seats: [], ready: new Set(), cur: null, inp: [], stale: 0, go: 0, sk: new Set(SKIP), pk: new Set(), own: new Set(OWN)};
  let cfg = {}, ctx = null, K = null, kn = 0, kt = 0, st = 0, sq = 0, tk = 0, lastT = -1, bases = new Map(), it = 0, iq = 0, cnt = {}, hist = [], evs = [], gone = false, tkn = 0;
  const M = () => ctx && ctx.M, PL = new Set(), byI = i => M().ps.find(p => p.i === i);
  N.G = G; { const r = G && G.room; if (r && r.game && r.game.seats.includes(r.me)) Object.assign(N, {on: true, host: r.host, seats: r.game.seats.slice(), names: r.game.names.map(n => String(n || '').replace(/[<>&"'`]/g, '').slice(0, 14)), seat: r.game.seats.indexOf(r.me), diff: r.game.diff}); if (N.on && window.ZWEAR && window.ZWEAR.seats) window.ZWEAR.seats(N.seat, r.game.looks) }
  /* ---------- plain data out ---------- */
  const enc = (v, d, no) => { switch (typeof v) { case 'number': return r3(v); case 'string': case 'boolean': return v; case 'object': break; default: return undefined }
    if (v === null) return null; if (PL.has(v)) return PRE + 'p' + v.i; if (cfg.ref && cfg.ref[v.i] === v) return PRE + 'r' + v.i; if (d > 5) return undefined;
    if (Array.isArray(v)) return v.map(x => { const e = enc(x, d + 1); return e === undefined ? null : e }); if (!plain(v)) return undefined;
    const o = {}; for (const k in v) { if (k[0] === '_' || N.sk.has(k) || no && no.has(k)) continue; const e = enc(v[k], d + 1); if (e !== undefined) o[k] = e } return o };
  /* ---------- and in: laid over what is there, so meshes and other local things on the same objects survive ---------- */
  const val = (s, old, d) => { if (typeof s === 'string' && s[0] === PRE) { const t = s.slice(1); return t[0] === 'p' ? byI(+t.slice(1)) : t[0] === 'r' ? cfg.ref[+t.slice(1)] : t === 'inf' ? Infinity : t === '-inf' ? -Infinity : NaN } if (s === null || typeof s !== 'object') return s;
    if (Array.isArray(s)) { const a = Array.isArray(old) ? old : []; a.length = s.length; for (let i = 0; i < s.length; i++) a[i] = val(s[i], a[i], d + 1); return a }
    const o = plain(old) && !PL.has(old) ? old : {}; lay(o, s, null, d); return o };
  const lay = (o, s, keep, d) => { for (const k in s) if (k[0] !== '_' && !(keep && keep.has(k))) o[k] = val(s[k], o[k], d + 1); for (const k in o) if (!(k in s) && k[0] !== '_' && !N.sk.has(k) && !(PL.has(o) && N.pk.has(k)) && !(keep && keep.has(k))) { const v = o[k]; if (v === null || typeof v !== 'object' && typeof v !== 'function' || PL.has(v)) delete o[k] } };
  /* only what changed since the last full picture: [new value], 0 = gone, {…} = look inside */
  const diff = (a, b) => { if (a === b) return undefined; if (a === null || b === null || typeof a !== 'object' || typeof b !== 'object' || Array.isArray(a) !== Array.isArray(b) || Array.isArray(a) && a.length !== b.length) return [b]; let o; for (const k in b) { const e = k in a ? diff(a[k], b[k]) : [b[k]]; if (e !== undefined) (o = o || {})[k] = e } for (const k in a) if (!(k in b)) (o = o || {})[k] = 0; return o };
  const patch = (a, e) => { if (e === undefined) return a; if (Array.isArray(e)) return e[0]; const o = Array.isArray(a) ? a.slice() : {...a}; for (const k in e) if (e[k] === 0) delete o[k]; else o[k] = patch(a[k], e[k]); return o };

  const shot = () => { const m = M(); PL.clear(); for (const p of m.ps) PL.add(p); const ps = []; for (const p of m.ps) ps[p.i] = enc0(p); const s = {m: enc(m, 0), p: ps}; if (cfg.items) s.i = enc(itOut(cfg.items), 0); if (cfg.out) s.x = enc(cfg.out(), 0); return s };
  const enc0 = p => { PL.delete(p); const e = enc(p, 0, N.pk); PL.add(p); return e };
  /* the pick-ups of lib/zitems.js: k, place and age; the pictures are made here */
  const itOut = I => I.list.map(t => ({k: t.k, x: t.x, y: t.y, z: t.z, t: t.t, l: t.life, s: t.size, h: t.h, f: t.fly})), itIn = (I, L) => { const free = I.list.slice(); for (const d of L) { const i = free.findIndex(t => t.k === d.k && Math.hypot(t.x - d.x, t.z - d.z) < .3); if (i >= 0) { const t = free.splice(i, 1)[0]; t.y = d.y; t.life = d.l } else { const t = I.add(d.k, d.x, d.y, d.z, {s: d.s, h: d.h, life: d.l, fly: d.f || null}); t.t = d.t; t.net = 1 } } for (const t of free) I.drop(t) };
  const lines = () => { const l = G.line; return !l || l.direct };

  /* whose hand moves this player now: 0 the computer, 1 a person (stick and buttons then belong to that person), 2 nobody here, it repeats p.nk */
  N.ctl = p => { N.cur = null; if (!N.on) return p.bot ? 0 : 1; if (!N.host) return p.i === N.seat ? 1 : 2; if (p.i === 0) return 1; const q = N.inp[p.i]; if (!q || !N.seats[p.i] || performance.now() - q.at > 1500) return 0;   /* silent for a moment: the computer plays on for them */ N.cur = q; return 1 };
  N.human = p => !p.bot || N.on && !!N.seats[p.i];
  /* the state from the host may take a pick-up back for a moment and the device plays it again: the same sound or word is heard once */
  const said = new Map(); N.again = (k, ms) => { if (!N.on || N.host) return false; const t = performance.now(), o = said.get(k); if (o && t - o < ms) return true; said.set(k, t); if (said.size > 80) for (const [a, b] of said) if (t - b > 1500) said.delete(a); return false };
  N.count = id => { cnt[id] = (cnt[id] || 0) + 1 };

  N.start = c => { ctx = c; cfg = c.net || {}; N.sk = new Set([...SKIP, ...(cfg.skip || [])]); N.pk = new Set([...PSKIP, ...(cfg.pskip || [])]); N.own = new Set([...OWN, ...(cfg.own || [])]); K = null; kt = st = it = 0; lastT = -1; bases.clear(); hist = []; evs = []; N.stale = 0; N.cur = null; const m = M(); if (!N.on || !m) return;
    for (const p of m.ps) { const real = N.seats[p.i]; if (p.i !== N.seat) { if (real) p.name = N.names[p.i]; if (p.lab) p.lab.textContent = p.name } else if (p.lab) { p.name = env.you(); p.lab.textContent = p.name }
      { const e = document.querySelector('#hp' + p.i + ' .nm'); if (e) e.textContent = p.name }   // the plate at the top
      if (N.host) { const pl = p.av.play; p.av.play = function (k, o) { if (o && o.force && M() && M().state !== 'end') evs.push([p.i, k, o]); return pl.call(this, k, o) } } }
    const at = m.ps.findIndex(p => p.i === N.seat); if (at > 0) m.ps.unshift(m.ps.splice(at, 1)[0]) };

  /* before the step: a guest that has not heard from the host for a moment stands still with it */
  N.before = dt => { N.cur = null; if (!N.on || N.host || !M() || M().over) return false; N.stale += dt; const w = N.stale > .7; env.wait(N.stale > 1.6); return w };
  N.after = dt => { if (!N.on || !M()) return; N.cur = null;
    if (!N.host) { if ((it -= dt) > 0) return; it = lines() ? .033 : .1; const p = M().ps[0], [x, y] = env.stick(); G.send({k: 'in', q: ++iq, x: r3(x), y: r3(y), c: cnt, h: {...env.IN.held}, g: N.go}, true); hist.push([iq, p.x, p.y, p.z]); if (hist.length > 90) hist.shift(); return }
    if (evs.length) { G.send({k: 'ev', e: evs, g: N.go}); evs = [] }
    if (M().over && !N.last) { N.last = 1 } else if (M().over) return; kt -= dt; if ((st -= dt) > 0 && !N.last) return; st = lines() ? .05 : .13; const s = shot(), q = N.inp.map(x => x ? x.q : 0); tk++;
    if (!K || kt <= 0 || M().over) { K = s; kn++; kt = 1; G.send({k: 'kf', n: kn, t: tk, d: s, q, g: N.go}) } else G.send({k: 'ss', n: kn, t: tk, d: diff(K, s), q, g: N.go}, true) };

  const take = (s, q) => { const m = M(); if (!m || m.over) return; PL.clear(); for (const p of m.ps) PL.add(p); N.stale = 0; const first = lastT < 0, live = cfg.play || ['play']; if (cfg.pre && !first) cfg.pre(m, s.m, s.p); lay(m, s.m, null, 0);
    for (const p of m.ps) { const d = s.p[p.i]; if (!d) continue; const ox = p.x, oy = p.y, oz = p.z, me = p.i === N.seat && cfg.predict !== false && !first && !(d.stun > 0) && d.alive !== false && live.includes(m.state) && !d.state;
      if (me) { lay(p, d, N.own, 0); let i = hist.findIndex(h => h[0] >= q[p.i]); if (i < 0) continue; hist.splice(0, i); const h = hist[0]; if (cfg.snap) { if (cfg.snap(p, d, Math.hypot(d.x - h[1], d.z - h[3]))) hist = []; continue } const ex = d.x - h[1], ey = d.y - h[2], ez = d.z - h[3], e = Math.hypot(ex, ez), k = e > 2.4 ? 1 : e > .05 ? .16 : 0, ky = Math.abs(ey) > 1.6 ? 1 : 0; p.x += ex * k; p.z += ez * k; p.y += ey * ky; for (const w of hist) { w[1] += ex * k; w[2] += ey * ky; w[3] += ez * k } if (k === 1) { p.vx = d.vx; p.vz = d.vz } if (ky) { p.vy = d.vy; p.ground = d.ground } }
      else { lay(p, d, null, 0); if (!first && Math.hypot(p.x - ox, p.z - oz) < 2.2 && Math.abs(p.y - oy) < 1.8) { const k = .4; p.x = ox + (p.x - ox) * k; p.z = oz + (p.z - oz) * k; if (!p.ground) p.y = oy + (p.y - oy) * .6 } if (p.i === N.seat) hist = [] } }
    if (cfg.items && s.i) itIn(cfg.items, s.i);
    if (cfg.in && s.x) cfg.in(s.x, (o, d) => lay(o, d, null, 0), v => val(v, null, 0)); if (cfg.after) cfg.after(m); if (cfg.lead) cfg.lead(m, Math.min(.25, ((G.line || {}).rtt || 0) / 1000 + .04)); if (cfg.hud && !(tkn++ % 5)) cfg.hud(m) };

  const mine = m => N.on && !gone && m.g === N.go;
  if (N.on) {
    const off = [
      G.on('in', (m, from) => { const i = N.seats.indexOf(from); if (!N.host || i < 1 || !mine(m)) return; const q = N.inp[i] || (N.inp[i] = {q: 0, x: 0, y: 0, c: {...m.c}, pressed: {}, held: {}}); if (m.q <= q.q) return; for (const id in m.c) if (m.c[id] > (q.c[id] || 0)) q.pressed[id] = 1; Object.assign(q, {q: m.q, at: performance.now(), x: Math.max(-1, Math.min(1, +m.x || 0)), y: Math.max(-1, Math.min(1, +m.y || 0)), c: m.c, held: m.h || {}}); const l = Math.hypot(q.x, q.y); if (l > 1) { q.x /= l; q.y /= l } }),
      G.on('kf', m => { if (N.host || !mine(m)) return; bases.set(m.n, m.d); for (const k of bases.keys()) if (k < m.n - 2) bases.delete(k); if (m.t > lastT) { take(m.d, m.q); lastT = m.t } }),
      G.on('ss', m => { if (N.host || !mine(m) || m.t <= lastT || !bases.has(m.n)) return; take(patch(bases.get(m.n), m.d), m.q); lastT = m.t }),
      G.on('ev', m => { if (N.host || !mine(m) || !M() || M().over) return; for (const [i, k, o] of m.e) { const p = byI(i); if (p && i !== N.seat && !(p.av.cur === k && p.av.busy())) p.av.play(k, o) } }),
      G.on('em', (m, from) => { const i = N.host ? N.seats.indexOf(from) : m.i; if (!M() || i < 0 || i === N.seat) return; if (N.host) G.send({k: 'em', i, e: m.e}); const p = byI(i); if (p) env.emote(p, m.e) }),
      G.on('rdy', (m, from) => { if (!N.host) return; N.ready.add(from); if (N.go) G.send({k: 'go', g: N.go}, false, from); else env.tryGo() }),
      G.on('go', m => { if (N.host || m.g === N.go) return; N.go = m.g; N.last = 0; env.go() }),
      G.on('left', id => { const i = N.seats.indexOf(id); if (i < 1) return; N.seats[i] = null; N.inp[i] = null; N.ready.delete(id); if (M()) env.left(N.names[i]); env.tryGo() })];
    N.begin = () => { N.go++; N.last = 0; N.inp = []; G.send({k: 'go', g: N.go}); env.go() };
    N.all = () => N.seats.every((s, i) => i === 0 || !s || N.ready.has(s));
    N.emote = k => G.send({k: 'em', i: N.seat, e: k});
    addEventListener('pagehide', () => { gone = true; off.forEach(f => f()) }); N.off = () => { gone = true; off.forEach(f => f()) } }
  return N }
