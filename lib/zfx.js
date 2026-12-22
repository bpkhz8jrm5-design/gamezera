/* GAMEZERA stage effects for the WebGL games: floor light, spotlights, pulses, cloud shadows and running dust.
   ZFX.stage({gl, draw, tex, right}) -> effects object; draw = the game's drawTris(P, N, U, texture, mode, colour), right() = camera right vector. */
(function () { 'use strict';
const cvs = (w, h, f) => { const c = document.createElement('canvas'); c.width = w; c.height = h; f(c.getContext('2d'), w, h); return c };
const rgb = h => { const v = parseInt(h.slice(1), 16); return [(v >> 16) / 255, (v >> 8 & 255) / 255, (v & 255) / 255] };
function stage({gl, draw, tex, right}) {
  const T = {}, mk = (k, w, h, f) => () => T[k] || (T[k] = tex(cvs(w, h, f)));
  const soft = mk('soft', 128, 128, x => { const g = x.createRadialGradient(64, 64, 0, 64, 64, 64); g.addColorStop(0, 'rgba(255,255,255,1)'); g.addColorStop(.4, 'rgba(255,255,255,.42)'); g.addColorStop(1, 'rgba(255,255,255,0)'); x.fillStyle = g; x.fillRect(0, 0, 128, 128) });
  const ringT = mk('ring', 256, 256, x => { const g = x.createRadialGradient(128, 128, 70, 128, 128, 127); g.addColorStop(0, 'rgba(255,255,255,0)'); g.addColorStop(.72, 'rgba(255,255,255,.22)'); g.addColorStop(.9, 'rgba(255,255,255,1)'); g.addColorStop(.97, 'rgba(255,255,255,.25)'); g.addColorStop(1, 'rgba(255,255,255,0)'); x.fillStyle = g; x.fillRect(0, 0, 256, 256) });
  const coneT = mk('cone', 64, 128, x => { for (let i = 0; i < 128; i++) { const g = x.createLinearGradient(0, 0, 64, 0), a = (1 - i / 128) ** 1.4 * .9; g.addColorStop(0, 'rgba(255,255,255,0)'); g.addColorStop(.5, `rgba(255,255,255,${a})`); g.addColorStop(1, 'rgba(255,255,255,0)'); x.fillStyle = g; x.fillRect(0, i, 64, 1) } });
  const cloudT = mk('cloud', 256, 256, x => { const r = (i => () => ((i = (i * 16807) % 2147483647) / 2147483647))(21); for (let i = 0; i < 26; i++) { const a = r() * 6.28, d = r() * 70, px = 128 + Math.cos(a) * d, py = 128 + Math.sin(a) * d, q = 22 + r() * 34, g = x.createRadialGradient(px, py, 0, px, py, q); g.addColorStop(0, 'rgba(0,0,0,.34)'); g.addColorStop(1, 'rgba(0,0,0,0)'); x.fillStyle = g; x.fillRect(0, 0, 256, 256) } });
  const puffT = mk('puff', 128, 128, x => { for (const [a, b, r] of [[50, 70, 40], [80, 66, 38], [64, 48, 38]]) { const g = x.createRadialGradient(a, b, 2, a, b, r); g.addColorStop(0, 'rgba(255,255,255,.75)'); g.addColorStop(.6, 'rgba(255,255,255,.4)'); g.addColorStop(1, 'rgba(255,255,255,0)'); x.fillStyle = g; x.fillRect(0, 0, 128, 128) } });
  const N6 = new Array(18).fill(0).map((_, i) => i % 3 === 1 ? 1 : 0), U6 = [0, 0, 1, 0, 1, 1, 0, 0, 1, 1, 0, 1];
  const q = (a, b, c, d, tx, mode, col) => draw([...a, ...b, ...c, ...a, ...c, ...d], N6, U6, tx, mode, col);
  const flat = (tx, x, z, rx, rz, y, rot, mode, col) => { const c = Math.cos(rot), s = Math.sin(rot), p = (u, v) => [x + u * rx * c - v * rz * s, y, z + u * rx * s + v * rz * c]; q(p(-1, -1), p(1, -1), p(1, 1), p(-1, 1), tx, mode, col) };
  const D = [];   // dust
  const E = {
    add() { gl.depthMask(false); gl.blendFunc(gl.SRC_ALPHA, gl.ONE) }, over() { gl.depthMask(false); gl.blendFunc(gl.SRC_ALPHA, gl.ONE_MINUS_SRC_ALPHA) }, end() { gl.blendFunc(gl.SRC_ALPHA, gl.ONE_MINUS_SRC_ALPHA); gl.depthMask(true) },
    pool(x, z, r, col, a, y = .045) { flat(soft(), x, z, r, r, y, 0, 1, [col[0], col[1], col[2], a]) },
    ring(x, z, r, col, a, y = .05) { flat(ringT(), x, z, r, r, y, 0, 1, [col[0], col[1], col[2], a]) },
    streak(x, z, len, w, rot, col, a, y = .05) { flat(soft(), x, z, len, w, y, rot, 1, [col[0], col[1], col[2], a]) },
    cloud(x, z, r, rot, a, y = .05) { flat(cloudT(), x, z, r, r * .8, y, rot, 1, [.02, .05, .1, a]) },
    /* spotlight: from a lamp in the air to a pool on the floor */
    spot(lx, ly, lz, x, z, r, col, a) { const R = right(), k = [col[0], col[1], col[2], a]; q([lx - R[0] * .12, ly, lz - R[2] * .12], [lx + R[0] * .12, ly, lz + R[2] * .12], [x + R[0] * r, .06, z + R[2] * r], [x - R[0] * r, .06, z - R[2] * r], coneT(), 1, k); E.pool(x, z, r * 1.5, col, a * 1.1) },
    glint(x, y, z, r, a, col = [1, 1, 1]) { const R = right(); q([x - R[0] * r, y + r, z - R[2] * r], [x + R[0] * r, y + r, z + R[2] * r], [x + R[0] * r, y - r, z + R[2] * r], [x - R[0] * r, y - r, z - R[2] * r], soft(), 1, [col[0], col[1], col[2], a]) },
    /* little puffs behind running feet and a burst when a jump lands. ps need x, y, z(height), vx, vy */
    dust(ps, t, col, min = 2.4) { const dt = Math.min(.05, Math.max(0, t - (E.t0 || t))); E.t0 = t; const rn = (a, b) => a + Math.random() * (b - a);
      for (const p of ps) { const sp = Math.hypot(p.vx || 0, p.vy || 0), air = (p.z || 0) > .06; if (p.alive === 0) { p._air = 0; continue } if (p._air && !air) for (let i = 0; i < 9; i++) { const a = i / 9 * 6.28; D.push({x: p.x + Math.cos(a) * .25, y: .1, z: p.y + Math.sin(a) * .25, vx: Math.cos(a) * 2.6, vz: Math.sin(a) * 2.6, vy: .5, r: .16, g: .5, t: 0, l: .42}) } p._air = air;
        p._dd = (p._dd || 0) + (air || sp < min ? 0 : sp * dt); if (p._dd > .62) { p._dd = 0; p._df = -(p._df || 1); const nx = -p.vy / sp, nz = p.vx / sp; for (let i = 0; i < 2; i++) D.push({x: p.x - p.vx / sp * .2 + nx * .14 * p._df, y: .09, z: p.y - p.vy / sp * .2 + nz * .14 * p._df, vx: -p.vx * .1 + rn(-.4, .4), vz: -p.vy * .1 + rn(-.4, .4), vy: rn(.5, 1.1), r: .1, g: .55, t: 0, l: rn(.32, .5)}) } }
      const R = right(), B = [[], [], []]; for (let i = D.length - 1; i >= 0; i--) { const d = D[i]; d.t += dt; if (d.t >= d.l || D.length > 90 && i < 10) { D.splice(i, 1); continue } d.x += d.vx * dt; d.y += d.vy * dt; d.z += d.vz * dt; d.vx *= .93; d.vz *= .93; const k = d.t / d.l, r = d.r + d.g * k * .55, a = [d.x - R[0] * r, d.y + r, d.z - R[2] * r], b = [d.x + R[0] * r, d.y + r, d.z + R[2] * r], c = [d.x + R[0] * r, d.y - r * .7, d.z + R[2] * r], e = [d.x - R[0] * r, d.y - r * .7, d.z - R[2] * r]; B[Math.min(2, k * 3 | 0)].push(...a, ...b, ...c, ...a, ...c, ...e) }
      E.over(); B.forEach((P, i) => { if (!P.length) return; const n = P.length / 18, N = [], U = []; for (let k = 0; k < n; k++) { N.push(...N6); U.push(...U6) } draw(P, N, U, puffT(), 1, [col[0], col[1], col[2], [.75, .5, .22][i]]) }); E.end() }
  }; return E }
/* falling leaves for the 2D overlay */
function leaves(n, cols) { const L = Array.from({length: n}, () => ({x: Math.random(), y: Math.random(), s: .6 + Math.random() * .8, v: .02 + Math.random() * .035, a: Math.random() * 6, w: .6 + Math.random() * 1.4, c: cols[Math.random() * cols.length | 0]})); let t0 = 0;
  return (x, W, H, t) => { const dt = Math.min(.05, Math.max(0, t - t0)); t0 = t; for (const f of L) { f.y += f.v * dt * 2; f.x += (Math.sin(t * f.w + f.a) * .02 - .012) * dt * 2; if (f.y > 1.03) { f.y = -.03; f.x = Math.random() * 1.1 } if (f.x < -.03) f.x = 1.03; const r = 6 * f.s; x.save(); x.translate(f.x * W, f.y * H); x.rotate(f.a + t * f.w); x.scale(1, .35 + .65 * Math.abs(Math.cos(t * f.w * 1.3 + f.a))); x.fillStyle = f.c; x.beginPath(); x.moveTo(-r, 0); x.quadraticCurveTo(-r * .2, -r * .9, r, 0); x.quadraticCurveTo(-r * .2, r * .9, -r, 0); x.fill(); x.strokeStyle = 'rgba(90,30,0,.45)'; x.lineWidth = 1; x.beginPath(); x.moveTo(-r * 1.3, 0); x.lineTo(r * .7, 0); x.stroke(); x.restore() } } }
window.ZFX = {stage, leaves, rgb};
})();
