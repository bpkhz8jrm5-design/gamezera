/* The four GAMEZERA riders: Zera keeps his orange, the bots get purple, turquoise and red hair + suit trim.
   Shared by GIFT, LASER, PARTY, BLAST and PUZZLE (SNOW and PAINT carry their own copy with their own outfits). */
(function () { 'use strict';
const COLS = ['#ff8a1f', '#b05cff', '#2fe6ff', '#ff4848'], HUES = [0, 250, 157, -26];
/* hue-shift only the saturated orange (hair, trim), never the peach skin; returns a canvas that can stand in for an Image */
function recolor(src, deg) { const w = src.naturalWidth || src.width, h = src.naturalHeight || src.height, c = document.createElement('canvas'); c.width = w; c.height = h; c.naturalWidth = w; c.naturalHeight = h; c.complete = true;
  const x = c.getContext('2d', {willReadFrequently: true}); x.drawImage(src, 0, 0, w, h); if (!deg) return c;
  const d = x.getImageData(0, 0, w, h), a = d.data;
  for (let i = 0; i < a.length; i += 4) { if (!a[i + 3]) continue; const r = a[i] / 255, g = a[i + 1] / 255, b = a[i + 2] / 255, mx = Math.max(r, g, b), mn = Math.min(r, g, b), ch = mx - mn; if (mx < .25 || ch / mx < .62) continue;
    let H = mx === r ? ((g - b) / ch) % 6 : mx === g ? (b - r) / ch + 2 : (r - g) / ch + 4; H *= 60; if (H < 0) H += 360; if (H < 8 || H > 48) continue;
    H = (H + deg + 720) % 360; const s = ch / mx, f = H / 60, q = n => { const k = (n + f) % 6; return mx - mx * s * Math.max(0, Math.min(k, 4 - k, 1)) };
    a[i] = q(5) * 255; a[i + 1] = q(3) * 255; a[i + 2] = q(1) * 255 }
  x.putImageData(d, 0, 0); return c }
/* picture for player k; done(url) fires when the recoloured version is ready */
const urls = {};
function pic(src, k, done) { const i = new Image(), key = k + src.length + src.slice(-60); if (!HUES[k]) { i.src = src; return i } if (urls[key]) { i.src = urls[key]; return i }
  const o = new Image(); o.onload = () => { try { i.src = urls[key] = recolor(o, HUES[k]).toDataURL(); if (done) done(i.src) } catch (e) {} }; o.src = src; i.src = src; return i }
/* sprite sheet for player k: the original until it has loaded, then a cached recoloured canvas */
const sheets = new WeakMap();
function sheet(im, k) { if (!HUES[k] || !im || !im.complete || !im.naturalWidth) return im; let m = sheets.get(im); if (!m) sheets.set(im, m = []); if (!m[k]) { try { m[k] = recolor(im, HUES[k]) } catch (e) { m[k] = im } } return m[k] }
/* Zera's tracksuit, painted in UV space from the rest pose (hands, head and shoes stay). cols = [suit, stripe, sole] */
function suit(md, cv, cols) { const {prs, mn, mx} = md, H = mx[1] - mn[1], cx = (mn[0] + mx[0]) / 2, hw = (mx[0] - mn[0]) / 2, S = cv.width, x = cv.getContext('2d'), out = [[], [], []];
  for (const b of prs) { const U = b.pr.U; if (!U) continue; const P = b.oP, N = b.oN, I = b.pr.I || Array.from({length: P.length / 3}, (_, k) => k);
    for (let k = 0; k < I.length; k += 3) { const i = I[k], j = I[k + 1], l = I[k + 2], yn = ((P[i * 3 + 1] + P[j * 3 + 1] + P[l * 3 + 1]) / 3 - mn[1]) / H, xa = Math.abs((P[i * 3] + P[j * 3] + P[l * 3]) / 3 - cx) / hw; if (yn > .55 || xa > .76) continue;
      const nx = Math.abs(N[i * 3] + N[j * 3] + N[l * 3]) / 3; out[yn < .028 ? 2 : yn < .075 || (nx > .82 && yn < .5) ? 1 : 0].push([U[i * 2], U[i * 2 + 1], U[j * 2], U[j * 2 + 1], U[l * 2], U[l * 2 + 1]]) } }
  x.lineJoin = 'round'; out.forEach((tris, pass) => { x.fillStyle = x.strokeStyle = cols[pass]; x.lineWidth = pass ? 1.2 : 2.5; for (const q of tris) { x.beginPath(); x.moveTo(q[0] * S, q[1] * S); x.lineTo(q[2] * S, q[3] * S); x.lineTo(q[4] * S, q[5] * S); x.closePath(); x.fill(); x.stroke() } }) }
window.ZHUE = {COLS, HUES, recolor, pic, sheet, suit};
})();
