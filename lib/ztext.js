/* One look for every line of text that shows up during play: a small see-through pill under the score row, one at a time,
   gone in about a second, never over the players.
     gzNote(title, sub, ms, kind)   kind: '' a note, 'count' 3 2 1 GO, 'end' the match is over (guessed when left out)
     gzNote.pic(src)               small round picture left of the words (lib/zevent.js uses it for its badges)
     gzNote.off()                   hide it now
     gzNote.top = 90                own distance from the top in px, when a game has no #hud
   Safe to call on every frame: the same words do not start again while they keep coming. The small second line explains a
   rule, so each one is shown the first two times only; a line that starts with '!' is always shown (without the '!').
   Canvas games draw floating words (+1, HIT) with gzNote.font(px): short, 15 px or less, 0.7 s. */
(function () { 'use strict';
if (window.gzNote) return;
/* the letters are fetched with the page: canvas words and the very first note would otherwise come in the phone's own font */
{ const f = document.createElement('style'); f.textContent = `@font-face{font-family:GZT;font-weight:600 800;font-display:swap;src:url(a/63a324521ea4.woff2) format('woff2');unicode-range:U+0100-02BA,U+1E00-1E9F,U+20A0-20C0}@font-face{font-family:GZT;font-weight:600 800;font-display:swap;src:url(a/ae196042c8b3.woff2) format('woff2');unicode-range:U+0000-00FF,U+0131,U+0152-0153,U+02BB-02BC,U+02C6,U+02DA,U+02DC,U+2000-206F}`; (document.head || document.documentElement).appendChild(f); try { for (const t of ['Bir', 'ğşİ']) document.fonts.load('800 16px GZT', t).catch(() => {}) } catch (e) {} }
const css = `
#gzn{position:fixed;left:50%;z-index:15;transform:translateX(-50%);display:flex;flex-wrap:wrap;align-items:baseline;justify-content:center;gap:0 7px;width:max-content;max-width:min(calc(100vw - 120px),430px);box-sizing:border-box;padding:4px 14px 3px;border-radius:15px;background:rgba(18,8,44,.62);color:#fff;font:700 13px/1.3 GZT,GZE,system-ui,sans-serif;text-align:center;pointer-events:none;opacity:0;transition:opacity .22s}
#gzn.on{opacity:1;animation:gznI .2s ease-out}#gzn b{font-weight:800;font-size:16px;color:#ffe27a}#gzn span:empty{display:none}
#gzn img{width:26px;height:26px;object-fit:contain;align-self:center;margin:-3px 0 -2px -4px}#gzn:not(:has(img[src])) img,#gzn img:not([src]),#gzn.count img{display:none}
#gzn.count{background:none;padding:0}#gzn.count b{font-size:46px;line-height:1;color:#fff;text-shadow:0 2px 0 #3a1670,0 0 10px #000a}#gzn.count span{display:none}
#gzn.end{padding:6px 20px 4px;background:rgba(18,8,44,.74)}#gzn.end b{font-size:26px;line-height:1.15}#gzn.end span{font-size:15px}
@media (orientation:landscape){#gzn{max-width:min(66vw,600px);padding:2px 12px 1px}#gzn:not(.end):not(.count) b{font-size:14px}#gzn:not(.end) span{font-size:12px}#gzn:not(.end) img{width:22px;height:22px}}@media (orientation:landscape) and (max-height:520px){#gzn.count b{font-size:32px}#gzn.count{margin-top:-10px}}@keyframes gznI{from{transform:translate(-50%,-8px)}}@media (prefers-reduced-motion:reduce){#gzn.on{animation:none}}
#gz3n{position:fixed;left:50%;z-index:15;width:min(27vh,34vw,170px);aspect-ratio:1;margin-left:calc(min(27vh,34vw,170px)/-2);pointer-events:none;animation:gz3n .82s both}#gz3n i{position:absolute;inset:0;background:url(a/69603723f93f.webp) 0 var(--y)/1200% 300% no-repeat;animation:gz3t .4s steps(11,end) both}@keyframes gz3t{from{background-position-x:0}to{background-position-x:100%}}@keyframes gz3n{0%{transform:scale(1.9);opacity:0}18%{opacity:1}38%{transform:scale(.9,.86)}52%{transform:scale(1.06)}64%,80%{transform:none;opacity:1}100%{transform:scale(1.4);opacity:0}}`;
/* 3, 2 and 1 are solid numbers that swing round and land: 12 pictures across, one row each. Until the picture is there the flat number shows */
const NUM = new Image(); setTimeout(() => { NUM.src = 'a/69603723f93f.webp' }, 300); let num = null;
const solid = k => { if (num) num.remove(); num = null; if (!k) return; const d = num = document.createElement('div'); d.id = 'gz3n'; d.style.cssText = `top:${under()}px;--y:${(3 - k) * 50}%`; d.innerHTML = '<i></i>'; document.body.appendChild(d); d.onanimationend = e => { if (e.target === d) { d.remove(); if (num === d) num = null } } };
/* 💎 ❓ 💥 💀 ❤ 👑 and their friends are our own 3D icons, a small picture font called GZE (tools/blender/arena/icons.py): put GZE in front of system-ui and keep writing the characters.
   A browser that cannot read picture fonts would show nothing, so one is drawn first, and without colour the font goes away and the phone's own emoji stay. */
const ICONS = 'a/f9eb78b623f4.woff2';
if (window.FontFace) { const f = new FontFace('GZE', `url(${ICONS})`, {unicodeRange: 'U+2753,U+2764,U+26A1,U+2705,U+23F1,U+2B50,U+1F300-1FAFF'}); f.load().then(() => { document.fonts.add(f); const c = document.createElement('canvas'), x = c.getContext('2d', {willReadFrequently: true}); c.width = c.height = 24; x.font = '20px GZE'; x.textBaseline = 'middle'; x.fillText('💎', 1, 13); const d = x.getImageData(0, 0, 24, 24).data; let n = 0; for (let i = 0; i < d.length; i += 4) if (d[i + 3] > 200 && d[i + 2] > d[i] + 40) n++; if (n < 40) document.fonts.delete(f) }).catch(() => {}) }
let el = null, tm = 0, key = '', last = 0, pic = '', picT = -1e4; const seen = {};
const build = () => { const s = document.createElement('style'); s.textContent = css; document.head.appendChild(s); el = document.createElement('div'); el.id = 'gzn'; el.setAttribute('role', 'status'); el.innerHTML = '<img alt=""><b></b><span></span>'; document.body.appendChild(el) };
const under = () => { if (gzNote.top) return gzNote.top; let y = 0; const h = document.getElementById('hud'); if (h) for (const c of h.children) { const r = c.getBoundingClientRect(); if (r.width && r.bottom < innerHeight * .4) y = Math.max(y, r.bottom) } return Math.max(y, 44) + 8 };
const gzNote = window.gzNote = function (t, sub, ms, kind) {
  t = String(t == null ? '' : t); sub = String(sub || ''); if (!t && !sub) return; const now = performance.now(), k = t + '|' + sub, same = k === key && now - last < 400; last = now; if (same) return; key = k; if (!el) build();
  kind = kind || (/^\d{1,2}$|^(HAZIR|BAŞLA!?)$/.test(t) ? 'count' : ms >= 2500 ? 'end' : '');
  if (kind === 'count' && /^[123]$/.test(t) && NUM.complete && NUM.naturalWidth) { gzNote.off(); return solid(+t) } solid(0);
  if (sub[0] === '!') sub = sub.slice(1); else if (sub && t && !kind) { let n = seen[sub]; if (n == null) { try { n = +localStorage.getItem('zn:' + sub) || 0 } catch (e) { n = 0 } } if (n > 1) sub = ''; else { seen[sub] = n + 1; try { localStorage.setItem('zn:' + sub, n + 1) } catch (e) {} } }
  const im = el.firstChild; if (now - picT < 700) im.src = pic; else im.removeAttribute('src'); el.children[1].textContent = t || sub; el.lastChild.textContent = t ? sub : ''; el.className = kind; el.style.top = under() + (kind === 'count' ? 14 : 0) + 'px'; void el.offsetWidth; el.classList.add('on');
  clearTimeout(tm); tm = setTimeout(gzNote.off, kind === 'end' ? Math.min(ms || 2600, 3000) : kind === 'count' ? 800 : sub ? 1700 : Math.min(ms || 1100, 1100)) };
gzNote.off = () => { clearTimeout(tm); solid(0); if (el) el.classList.remove('on') };
gzNote.pic = src => { pic = src; picT = performance.now(); if (el && el.classList.contains('on')) el.firstChild.src = src };
gzNote.font = px => `800 ${Math.round(px)}px GZT, GZE, system-ui`;
})();
