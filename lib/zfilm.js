/* The finished pictures of the heroes (see heroFilm in zshow.js) stay on the device: the next opening of a game cuts them from a few
   saved sheets instead of drawing every pose again. V is part of the key: raise it when a model, the clothes or the light change. */
const V = 1, DAYS = 21, PER = {own: 3, bot: 4}, NX = 8, NY = 2;
let db = null; const open = () => db || (db = new Promise((ok, no) => { const r = indexedDB.open('gzfilm', 1); r.onupgradeneeded = () => r.result.createObjectStore('f', {keyPath: 'id'}); r.onsuccess = () => ok(r.result); r.onerror = r.onblocked = () => no(r.error) }).catch(() => null));
const run = async (mode, f) => { const d = await open(); if (!d) return null; return new Promise(ok => { try { const t = d.transaction('f', mode), q = f(t.objectStore('f')); t.oncomplete = () => ok(q && q.result); t.onerror = t.onabort = () => ok(null) } catch (e) { ok(null) } }) };
const keyOf = (l, k, spec, tag) => [V, tag, k, l.ch, l.fit, l.acc, JSON.stringify(spec)].join('|'), pause = () => new Promise(r => setTimeout(r));
let list = null; const index = () => list || (list = run('readonly', s => s.getAllKeys()).then(a => a || []));
/* the looks the rivals of seat k wore lately in this game; enough of them means the next ones may come from here */
export async function kept(k, tag) { const a = await index(); return a.filter(i => { const p = i.split('|'); return +p[0] === V && p[1] === tag && +p[2] === k }) }
export async function lookOf(id) { const r = await run('readonly', s => s.get(id)); return r && Date.now() - r.t < DAYS * 864e5 ? r.look : null }
export async function load(l, k, spec, tag) {
  const id = keyOf(l, k, spec, tag); if (!(await index()).includes(id)) return null; const r = await run('readonly', s => s.get(id)); if (!r || Date.now() - r.t > DAYS * 864e5) return null;
  try { const fr = {}, all = []; for (const n in r.n) { fr[n] = []; for (let i = 0; i < r.n[n]; i++) { const c = document.createElement('canvas'); c.width = r.w; c.height = r.h; fr[n].push(c); all.push(c) } }
    const im = await Promise.all(r.sheets.map(b => createImageBitmap(b))); let t0 = performance.now(); for (let i = 0; i < all.length; i++) { const s = i % (NX * NY); all[i].getContext('2d').drawImage(im[i / (NX * NY) | 0], s % NX * r.w, (s / NX | 0) * r.h, r.w, r.h, 0, 0, r.w, r.h); if (performance.now() - t0 > 8) { await pause(); t0 = performance.now() } }
    im.forEach(b => b.close && b.close()); return {fw: r.fw, fh: r.fh, foot: r.foot, body: r.body, fr, hand: r.hand} } catch (e) { return null } }
/* film: what heroFilm gives back; sheets: promises of the pictures it copied off the graphics card, 8 x 2 poses each, in order */
export async function save(l, k, spec, tag, film, sheets) {
  const S = await Promise.all(sheets); if (S.some(b => !b)) return; const id = keyOf(l, k, spec, tag), n = {}; for (const a in film.fr) n[a] = film.fr[a].length; const f = film.fr[Object.keys(film.fr)[0]][0];
  const got = await run('readonly', s => s.getAll()) || [], same = got.filter(r => r.tag === tag && r.k === k && r.id !== id).sort((a, b) => b.t - a.t), old = got.filter(r => +r.id.split('|')[0] !== V).concat(same.slice((k ? PER.bot : PER.own) - 1));
  await run('readwrite', s => { old.forEach(r => s.delete(r.id)); return s.put({id, tag, k, t: Date.now(), look: {ch: l.ch, fit: l.fit, acc: l.acc, dance: l.dance}, n, w: f.width, h: f.height, fw: film.fw, fh: film.fh, foot: film.foot, body: film.body, hand: film.hand, sheets: S}) }); list = null }
