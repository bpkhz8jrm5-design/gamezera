/* GAMEZERA asset loader: downloads a game's files with real progress, retries slow or broken
   connections, and hands pictures/sounds to the game as blob URLs (far less memory than inlining them). */
(function () { 'use strict';
const wait = ms => new Promise(r => setTimeout(r, ms)), TXT = new Map(), URLS = new Map();
/* one file: gives up on a connection that is silent for 12 s and tries again (5 tries) */
async function get(url, onPart, opt) {
  let err; for (let n = 0; n < 5; n++) { const ac = new AbortController(); let tm = 0; const kick = () => { clearTimeout(tm); tm = setTimeout(() => ac.abort(), 12000) };
    try { kick(); const r = await fetch(url, {...opt, signal: ac.signal}); if (!r.ok) { const e = new Error(url + ' ' + r.status); e.fatal = r.status === 404; throw e }
      if (!r.body || !r.body.getReader) { const s = await r.text(); clearTimeout(tm); return s }
      const rd = r.body.getReader(), parts = [], len = +r.headers.get('content-length') || 0; let got = 0;
      for (;;) { const {done, value} = await rd.read(); if (done) break; kick(); parts.push(value); got += value.length; if (onPart && len) onPart(Math.min(.95, got / len)) }
      clearTimeout(tm); return await new Blob(parts).text() }
    catch (e) { clearTimeout(tm); err = e; if (e.fatal) break; if (navigator.onLine === false) await Promise.race([wait(8000), new Promise(r => addEventListener('online', r, {once: true}))]); else await wait(400 * 2 ** n) } }
  throw err }
function asset(k, onPart) { if (!TXT.has(k)) TXT.set(k, get('as/' + k + '.txt', onPart).catch(e => { TXT.delete(k); throw e })); return TXT.get(k) }
function blobUrl(mime, b64) { const s = atob(b64), u = new Uint8Array(s.length); for (let i = 0; i < s.length; i++) u[i] = s.charCodeAt(i); return URL.createObjectURL(new Blob([u], {type: mime})) }
const RD = /data:([\w\/+.-]+);base64,@@GZA:([0-9a-f]+)@@/g, RB = /@@GZA:([0-9a-f]+)@@/g;
/* fill a game's @@GZA:id@@ marks; prog(0..1) */
const FP = window.GZFP = {};   // blob URL -> fingerprint, so gz-i18n.js still recognises pictures with words on them
async function hydrate(t, prog) {
  const media = new Map(); for (const m of t.matchAll(RD)) media.set(m[2], m[1]);
  const ids = [...new Set([...t.matchAll(RB)].map(m => m[1]))], part = {}, B64 = {}; let i = 0;
  const upd = () => { if (prog) { let s = 0; for (const k of ids) s += part[k] || 0; prog(s / Math.max(1, ids.length)) } };
  const work = async () => { while (i < ids.length) { const k = ids[i++]; if (URLS.has(k)) { part[k] = 1; continue }
    const s = await asset(k, p => { part[k] = p; upd() }); if (media.has(k)) { const u = blobUrl(media.get(k), s); URLS.set(k, u); FP[u] = ('data:' + media.get(k) + ';base64,').length + s.length + ':' + s.slice(-48, -8); TXT.delete(k) } else B64[k] = s; part[k] = 1; upd() } };
  await Promise.all(Array.from({length: 8}, work));
  t = t.replace(RD, (_, m, k) => URLS.get(k));
  for (const m of new Set([...t.matchAll(RB)].map(m => m[1]))) if (!B64[m]) B64[m] = await asset(m);
  return t.replace(RB, (_, k) => B64[k]) }
window.GZL8 = {get, asset, hydrate};
window.gzHyd = t => hydrate(t, window.__gzProg);
})();
