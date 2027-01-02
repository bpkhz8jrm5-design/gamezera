/* GAMEZERA snow arena: a round ice cliff hanging in a blue snowy canyon, low-poly and built entirely in code (no model files).
   const S = ZSNOW.scene(gl);                   own small shader, own meshes
   S.begin(VP, cam)                             once per frame, before anything else here
   S.canyon(t)                                  cliffs, pines, giant drumsticks, team pennants, frozen fall
   S.art(img)                                   the painted picture on top of the ice
   S.platform(pcs, t)                           the ice pieces of this round (see ZSNOW.RIM for the shape of the edge)
   S.ball(m, tint) / S.shadow(m, vbo, ibo, n)   a snowball, and any indexed model's shadow on the ice
   Leaves its own program bound: the caller switches back to its own with gl.useProgram. */
(function () { 'use strict';
const TAU = Math.PI * 2, SUN = (v => { const l = Math.hypot(...v); return v.map(a => a / l) })([.62, .76, .2]);
const mix = (a, b, k) => a + (b - a) * k, cl = (v, a = 0, b = 1) => Math.max(a, Math.min(b, v)), mix3 = (a, b, k) => [mix(a[0], b[0], k), mix(a[1], b[1], k), mix(a[2], b[2], k)];
const hash = (x, y) => { const s = Math.sin(x * 127.1 + y * 311.7) * 43758.5453; return s - Math.floor(s) };
const seeded = s => () => (s = (s * 16807) % 2147483647) / 2147483647;
const noise = (x, y) => { const i = Math.floor(x), j = Math.floor(y), u = x - i, v = y - j, a = u * u * (3 - 2 * u), b = v * v * (3 - 2 * v); return mix(mix(hash(i, j), hash(i + 1, j), a), mix(hash(i, j + 1), hash(i + 1, j + 1), a), b) };

/* ---------- edge of the ice ----------
   A faceted, always convex outline of about radius r (clockwise, like the Voronoi cells). The physics and the picture share it. */
function rim(r) { const R = seeded(11), n = 17, a = []; for (let i = 0; i < n; i++) a.push((i + (R() - .5) * .55) / n * TAU);
  const c = a.map(t => [Math.cos(-t) * r * 1.02, Math.sin(-t) * r * 1.02]), o = []; c.forEach((p, i) => { const q = c[(i + 1) % n]; o.push(p, [(p[0] + q[0]) / 2, (p[1] + q[1]) / 2]) }); return o }
/* how far inside the edge a point is (negative = outside) */
function inside(o, x, y) { let d = 1e9; for (let i = 0; i < o.length; i += 2) { const a = o[i], b = o[(i + 2) % o.length], ex = b[0] - a[0], ey = b[1] - a[1]; d = Math.min(d, ((x - a[0]) * ey - (y - a[1]) * ex) / Math.hypot(ex, ey)) } return d }

/* ---------- mesh building: flat triangles with a colour, plus baked light in the 4th channel ---------- */
const C = {snow: [1.0, 1.08, 1.16], snow2: [.76, .92, 1.12], rock: [.47, .49, .74], rock2: [.36, .37, .62], gem: [.55, 1.5, 1.9], gem2: [.35, 1.05, 1.7], ice: [.47, .77, 1], ice2: [.62, .87, 1], pine: [.10, .40, .46], wood: [.36, .24, .22], wood2: [.47, .32, .26], red: [.86, .2, .24], coal: [.09, .11, .18], carrot: [1, .5, .16], lamp: [1.9, 1.35, .6], copper: [.86, .5, .28], drum: [.1, .5, .55], cream: [.95, .86, .7], stick: [.72, .47, .28], felt: [.93, .8, .62], gold: [1.05, .8, .35], team: [[1, .55, .12], [.58, .25, .92], [.12, .78, .82], [.92, .2, .22]]};
class Mesh { constructor() { this.P = []; this.N = []; this.C = [] }
  /* out: a point the face must look away from (keeps every normal right without caring about winding) */
  tri(a, b, c, col, out, lt) { let ux = b[0] - a[0], uy = b[1] - a[1], uz = b[2] - a[2], vx = c[0] - a[0], vy = c[1] - a[1], vz = c[2] - a[2], n = [uy * vz - uz * vy, uz * vx - ux * vz, ux * vy - uy * vx], l = Math.hypot(...n) || 1; n = n.map(v => v / l);
    if (out ? n[0] * (a[0] - out[0]) + n[1] * (a[1] - out[1]) + n[2] * (a[2] - out[2]) < 0 : n[1] < 0) n = n.map(v => -v); if (typeof col === 'function') col = col(n);
    const cs = Array.isArray(col[0]) ? col : [col, col, col]; [a, b, c].forEach((p, i) => { this.P.push(p[0], p[1], p[2]); this.N.push(...n); this.C.push(cs[i][0], cs[i][1], cs[i][2], lt ? lt[i] : 1) }) }
  quad(a, b, c, d, col, out) { this.tri(a, b, c, col, out); this.tri(a, c, d, col, out) }
  /* tapered beam from a to b */
  beam(a, b, w, col, w2 = w) { const d = [b[0] - a[0], b[1] - a[1], b[2] - a[2]], l = Math.hypot(...d) || 1, k = d.map(v => v / l), s = Math.abs(k[1]) > .9 ? [1, 0, 0] : [0, 1, 0]; let u = [k[1] * s[2] - k[2] * s[1], k[2] * s[0] - k[0] * s[2], k[0] * s[1] - k[1] * s[0]]; const m = Math.hypot(...u); u = u.map(v => v / m);
    const v = [k[1] * u[2] - k[2] * u[1], k[2] * u[0] - k[0] * u[2], k[0] * u[1] - k[1] * u[0]], at = (p, i, r) => { const x = i & 1 ? 1 : -1, y = i & 2 ? 1 : -1; return [0, 1, 2].map(j => p[j] + (u[j] * x + v[j] * y) * r) }, mid = [0, 1, 2].map(j => (a[j] + b[j]) / 2);
    for (const [i, j] of [[0, 1], [1, 3], [3, 2], [2, 0]]) this.quad(at(a, i, w), at(a, j, w), at(b, j, w2), at(b, i, w2), col, mid); this.quad(at(b, 0, w2), at(b, 1, w2), at(b, 3, w2), at(b, 2, w2), col, mid) }
  cone(x, y, z, r, h, n, col, turn = 0, r2 = 0) { const p = i => [x + Math.cos(turn + i / n * TAU) * r, y, z + Math.sin(turn + i / n * TAU) * r], q = i => [x + Math.cos(turn + i / n * TAU) * r2, y + h, z + Math.sin(turn + i / n * TAU) * r2], o = [x, y, z];
    for (let i = 0; i < n; i++) r2 ? this.quad(p(i), p(i + 1), q(i + 1), q(i), col, o) : this.tri(p(i), p(i + 1), [x, y + h, z], col, o) }
  /* lumpy low-poly ball */
  blob(x, y, z, rx, ry, rz, col, jag = .1, sub = 1) { for (const f of ico(sub)) { const v = f.map(p => { const j = 1 + (hash(p[0] * 3 + x, p[1] * 5 + p[2] * 7 + z) - .5) * 2 * jag; return [x + p[0] * rx * j, y + p[1] * ry * j, z + p[2] * rz * j] }); this.tri(v[0], v[1], v[2], col, [x, y, z]) } } }
const ICO = {}; function ico(s) { if (ICO[s]) return ICO[s]; const t = (1 + Math.sqrt(5)) / 2, nz = p => { const l = Math.hypot(...p); return p.map(v => v / l) };
  const v = [[-1, t, 0], [1, t, 0], [-1, -t, 0], [1, -t, 0], [0, -1, t], [0, 1, t], [0, -1, -t], [0, 1, -t], [t, 0, -1], [t, 0, 1], [-t, 0, -1], [-t, 0, 1]].map(nz);
  let F = [[0, 11, 5], [0, 5, 1], [0, 1, 7], [0, 7, 10], [0, 10, 11], [1, 5, 9], [5, 11, 4], [11, 10, 2], [10, 7, 6], [7, 1, 8], [3, 9, 4], [3, 4, 2], [3, 2, 6], [3, 6, 8], [3, 8, 9], [4, 9, 5], [2, 4, 11], [6, 2, 10], [8, 6, 7], [9, 8, 1]].map(f => f.map(i => v[i]));
  for (let k = 0; k < s; k++) F = F.flatMap(([a, b, c]) => { const m = (p, q) => nz([p[0] + q[0], p[1] + q[1], p[2] + q[2]]), d = m(a, b), e = m(b, c), g = m(c, a); return [[a, d, g], [d, b, e], [g, e, c], [d, e, g]] }); return ICO[s] = F }

/* ---------- canyon ---------- */
const STEP = [[-4, -17], [0, -16], [2.2, -9], [6.5, -7.8], [8.4, -2.4], [12, -1.4], [14.6, 4], [23, 5.5], [30, 13], [60, 16]];   // distance into the wall -> height: ledges and drops
const LEDGE = v => { for (let i = 1; i < STEP.length; i++) if (v < STEP[i][0]) { const [a, h] = STEP[i - 1], [b, k] = STEP[i]; return mix(h, k, cl((v - a) / (b - a))) } return 16 };
function ground(x, z) { const n = noise(x * .19 + 9, z * .19 + 4) - .5, m = noise(x * .47, z * .47) - .5;
  const side = (Math.abs(x) - 9.6) * 1.3 + Math.max(0, -z - 3) * .45, back = -z - 2.6, front = z - 12.5, v = Math.max(side, back, Math.min(front, 5)) + n * 3.4;
  return Math.min(LEDGE(v), z > 3 ? mix(7, -7, cl((z - 3) / 7)) : 99) + m * 1.1 }
const shade = (x, y, z) => { let l = 1; for (let k = 1; k < 20; k++) { const d = k * .95; if (ground(x + SUN[0] * d, z + SUN[2] * d) > y + SUN[1] * d + .35) { l = .3; break } }
  const d = (-1 - y) / SUN[1]; if (d > 0) l = Math.min(l, mix(.25, 1, cl((Math.hypot(x + SUN[0] * d, z + SUN[2] * d) - 7.2) / 1.6))); return l };
const pack = n => n[1] > .64 ? C.snow : n[1] > .44 ? C.snow2 : n[0] > .2 ? C.rock2 : C.rock;

function buildCanyon() { const m = new Mesh(), R = seeded(5), S = 2.1, X0 = -44, Z0 = -40, NX = 42, NZ = 33, V = [];
  for (let j = 0; j <= NZ; j++) for (let i = 0; i <= NX; i++) { const x = X0 + (i + (R() - .5) * .7) * S, z = Z0 + (j + (R() - .5) * .7) * S, y = ground(x, z); V.push({p: [x, y, z], l: shade(x, y, z)}) }
  for (let j = 0; j < NZ; j++) for (let i = 0; i < NX; i++) { const a = V[j * (NX + 1) + i], b = V[j * (NX + 1) + i + 1], c = V[(j + 1) * (NX + 1) + i + 1], d = V[(j + 1) * (NX + 1) + i], t = (u, v, w) => { const k = .94 + R() * .12; m.tri(u.p, v.p, w.p, n => pack(n).map(q => q * k), null, [u.l, v.l, w.l]) };
    if ((i + j) & 1) { t(a, b, c); t(a, c, d) } else { t(a, b, d); t(b, c, d) } }
  const lit = (x, y, z, f) => { const from = m.C.length; f(); const l = shade(x, y + .8, z); for (let i = from + 3; i < m.C.length; i += 4) m.C[i] = l };
  const flat = (x, z, r = .8) => Math.max(...[[r, 0], [-r, 0], [0, r], [0, -r]].map(([a, b]) => Math.abs(ground(x + a, z + b) - ground(x, z))));
  const pine = (x, z, h) => { const y = ground(x, z) - .25, tw = R() * 6, lx = (R() - .5) * .16 * h; lit(x, y, z, () => { m.beam([x, y, z], [x + lx * .3, y + h * .3, z], .07 * h, C.wood);
    for (let k = 0; k < 4; k++) { const b = y + h * (.16 + k * .2), r = h * (.33 - k * .066), q = h * .34, o = x + lx * (.2 + k * .22); m.cone(o, b, z, r, q * .42, 7, C.pine, tw + k, r * .66); m.cone(o, b + q * .3, z, r * .78, q * .78, 7, k & 1 ? C.snow : C.snow2, tw + k) } }) };
  const rock = (x, z, r) => { const y = ground(x, z); lit(x, y, z, () => m.blob(x, y + r * .2, z, r, r * .75, r * .9, n => n[1] > .45 ? C.snow : C.rock, .16)) };
  /* pines: a dense wood on the high corners, a few on the ledges */
  const T = []; for (let k = 0; k < 1500 && T.length < 105; k++) { const x = (R() - .5) * 62, z = -31 + R() * 45, y = ground(x, z); if (y < -9.5 || flat(x, z) > .95 || (Math.abs(x) < 4.5 && z < -8) || (x < -9 && z > 1 && x > -17) || (x > 9 && z > -1 && x < 17)) continue; if (y < 2 && R() < .62) continue;
    if (T.some(q => Math.hypot(q[0] - x, q[1] - z) < 1.7)) continue; T.push([x, z]); pine(x, z, 2.3 + R() * 2.1) }
  for (const [x, z, h] of [[-3.7, -11.2, 2.3], [-2.5, -12, 2.9], [-1, -11.4, 2.2], [3.6, -11.5, 2.6], [5.2, -11.9, 2.1]]) pine(x, z, h);
  for (let k = 0; k < 130; k++) { const x = (R() - .5) * 46, z = -22 + R() * 38, y = ground(x, z); if (y > -10 && flat(x, z) < 1.2 && Math.hypot(x, z) > 10.2) rock(x, z, .25 + R() ** 3 * 1.3) }
  for (const [x, z, r] of [[.6, -11.2, .7], [1.8, -11.5, .5], [2.6, -11, .4]]) rock(x, z, r);
  /* leaning fence and two lanterns on the ledge behind the ice */
  { const p = []; for (let i = 0; i < 6; i++) { const x = -10.6 + i * 1.05, z = -9.6 - i * .32, y = ground(x, z); p.push([x, y, z]); lit(x, y, z, () => m.beam([x, y - .3, z], [x + (R() - .5) * .3, y + 1 + R() * .3, z], .08, C.wood)) }
    for (let i = 0; i < 5; i++) if (i !== 3) for (const h of [.4, .8]) m.beam([p[i][0], p[i][1] + h, p[i][2]], [p[i + 1][0], p[i + 1][1] + h - (i === 2 ? .3 : 0), p[i + 1][2]], .045, C.wood2) }
  const LAMPS = []; for (const [x, z] of [[-4.9, -10.9], [6.7, -11], [-12.6, 8.2], [12.2, 6.8], [-11.4, -4.6], [12.4, -5.2], [-14.6, 1.6], [15.4, 1.2]]) { const y = ground(x, z); m.beam([x, y - .3, z], [x, y + 1.7, z], .07, C.wood); m.beam([x, y + 1.65, z], [x + .5, y + 1.65, z], .05, C.wood); m.beam([x + .45, y + 1.15, z], [x + .45, y + 1.5, z], .15, C.lamp); m.cone(x + .45, y + 1.5, z, .28, .2, 4, C.coal, .78); LAMPS.push([x + .45, y + 1.3, z]) }
  /* the ice is a giant's drum: its two sticks lie in the snow, and the four team pennants fly behind it */
  for (const [ax, az, bx, bz, r] of [[-17.5, 7.6, -10.6, 1.2, .42], [17.2, 6.8, 10.9, -.2, .42]]) { const a = [ax, ground(ax, az) + 1.6, az], b = [bx, ground(bx, bz) + 1.5, bz], at = k => [0, 1, 2].map(i => mix(a[i], b[i], k)); lit(bx, b[1], bz, () => { m.beam(a, at(.86), r * .8, C.stick, r); for (const k of [.12, .3, .72]) m.beam(at(k), at(k + .04), r * 1.15, C.copper); m.beam(at(.14), at(.3), r * .95, C.drum); m.blob(b[0], b[1], b[2], 1.35, 1.2, 1.3, n => n[1] > .75 ? C.snow : C.felt, .04, 2) }) }
  C.team.forEach((c, i) => { const x = [-9.4, -6.6, 8, 10.6][i], z = -10.6, y = ground(x, z), w = 1.25, t = y + 4.1; m.beam([x, y - .3, z], [x, t + .2, z], .09, C.wood); m.beam([x - .1, t, z], [x + w + .15, t, z], .06, C.copper); const o = [x, y, z - 9]; m.quad([x + .1, t, z], [x + .1 + w, t, z], [x + .1 + w, t - 2.1, z + .15], [x + .1, t - 2.1, z + .15], c, o); m.tri([x + .1, t - 2.1, z + .15], [x + .1 + w / 2, t - 2.1, z + .15], [x + .1, t - 2.7, z + .2], c, o); m.tri([x + .1 + w / 2, t - 2.1, z + .15], [x + .1 + w, t - 2.1, z + .15], [x + .1 + w, t - 2.7, z + .2], c, o); const cx = x + .1 + w / 2, cy = t - 1; m.quad([cx, cy + .4, z + .12], [cx + .3, cy, z + .14], [cx, cy - .4, z + .16], [cx - .3, cy, z + .14], C.gold, o) });
  /* frozen fall pouring off the back wall */
  const ICE = new Mesh(); for (let s = 0; s < 15; s++) { const x = -3.7 + s * .53, z1 = -10.8 - R() * 2.6, lift = .2 + R() * .55; let q = null; for (let z = -24; z <= z1 + 1; z += 1) { const last = z > z1, w = last ? .04 : .2 + R() * .3, o = x + (R() - .5) * .3, y = Math.max(ground(x, z), ground(x, z - .7)) + lift + (R() - .5) * .25, p = [[o - w, y - .25, z], [o, y + .12, z + .15], [o + w, y - .25, z]];
      if (q) for (let k = 0; k < 2; k++) { const c = [C.ice, C.ice2, C.snow2][Math.floor(R() * 3)]; ICE.quad(q[k], q[k + 1], p[k + 1], p[k], c, null) } q = p } }
  /* clusters of glowing crystal on the ledges */
  const gem = (x, z, s) => { const y = ground(x, z) - .3; for (let k = 0; k < 5; k++) { const a = k * 2.4 + x, d = k ? s * .5 : 0, h = s * (k ? .9 + R() * .7 : 2.3), bx = x + Math.cos(a) * d, bz = z + Math.sin(a) * d, tx = bx + Math.cos(a) * d * .7, tz = bz + Math.sin(a) * d * .7, w = s * (k ? .22 : .32), o = [bx, y + h * .4, bz];
    for (let i = 0; i < 5; i++) { const q = j => a + j / 5 * TAU, A = [bx + Math.cos(q(i)) * w, y, bz + Math.sin(q(i)) * w], B = [bx + Math.cos(q(i + 1)) * w, y, bz + Math.sin(q(i + 1)) * w], c = [tx + Math.cos(q(i)) * w, y + h * .75, tz + Math.sin(q(i)) * w], e = [tx + Math.cos(q(i + 1)) * w, y + h * .75, tz + Math.sin(q(i + 1)) * w], col = i & 1 ? C.gem : C.gem2; m.quad(A, B, e, c, col, o); m.tri(c, e, [tx, y + h * 1.08, tz], C.gem, o) } } };
  const GEMS = []; for (const [x, z, s] of [[-10.6, -7.4, .8], [11.2, -7.8, .75], [-13.2, -1.6, .9], [13.8, -2, .85], [-11.8, 4.6, .7], [12.6, 3.8, .7], [-3.1, -10.6, .5], [4.6, -10.9, .55], [-17, -6, 1.1], [18, -6.5, 1.1]]) { gem(x, z, s); GEMS.push([x, ground(x, z) + s, z]) }
  /* strings of team flags across the back */
  const string = (a, b, sag, n) => { let q = a; for (let i = 1; i <= n; i++) { const k = i / n, p = [mix(a[0], b[0], k), mix(a[1], b[1], k) - sag * 4 * k * (1 - k), mix(a[2], b[2], k)]; m.beam(q, p, .03, C.wood2); const h = [(q[0] + p[0]) / 2, (q[1] + p[1]) / 2 - .62, (q[2] + p[2]) / 2 + .06], at = f => q.map((v, j) => mix(v, p[j], f)); m.tri(at(.14), at(.86), h, C.team[i % 4].map(v => v * 1.15), [h[0], h[1], h[2] - 9]); q = p } };
  { const top = (x, z) => [x, ground(x, z) + 4.2, z]; string(top(-6.6, -10.6), top(8, -10.6), 1.1, 14); string(top(-9.4, -10.6), top(-15.5, -3.5), .8, 9); string(top(10.6, -10.6), top(16.5, -3.5), .8, 9); for (const [x, z] of [[-15.5, -3.5], [16.5, -3.5]]) { const p = top(x, z); m.beam([x, p[1] - 4.5, z], [x, p[1] + .1, z], .1, C.wood) } }
  /* light pools of the lanterns and the crystals, baked into the colours around them */
  for (let i = 0, j = 0; i < m.P.length; i += 3, j += 4) { for (const [L, c, r] of [[LAMPS, [.95, .42, .02], 4.2], [GEMS, [0, .28, .42], 3]]) for (const q of L) { const d = Math.hypot(m.P[i] - q[0], m.P[i + 1] - q[1], m.P[i + 2] - q[2]); if (d < r) { const k = (1 - d / r) ** 2; for (let e = 0; e < 3; e++) m.C[j + e] += c[e] * k } } }
  return {m, ICE, LAMPS} }

/* ---------- one ice piece: pale ice on top, a bright bevel at the rim, copper hoops and the painted drum body underneath ---------- */
function buildPiece(m, q, RE) { const p = q.poly, n = p.length, tone = .97 + hash(q.x, q.y) * .06, c = [q.cx, -1.5, q.cy];
  const top = v => { const k = cl(Math.hypot(v[0], v[1]) / RE); return mix3([.52, .84, 1.08], [.78, .97, 1.08], k ** 3).map(a => a * tone) }, rad = v => Math.hypot(v[0], v[1]) / RE;
  const onRim = (a, b) => inside(q.rim, (a[0] + b[0]) / 2, (a[1] + b[1]) / 2) < .02, J = (v, k) => hash(Math.round(v[0] * 50) + k * 17, Math.round(v[1] * 50));
  const low = v => { const k = Math.min(1, .7 / Math.max(.01, rad(v))); return [v[0] * k, -5.3 - J(v, 4) * .6, v[1] * k] };
  const skin = v => { const f = (k, y) => [v[0] * k, y, v[1] * k]; return [f(1, 0), f(1.035, -.16), f(1.03, -1.1), f(.985, -3.6), f(.88, -4.5), low(v)] };
  /* the outside wears the picture of the drum (see wall() below): red below 0 marks it, then the place along and down the picture. The light rounds it like one smooth barrel */
  const wrap = (A, B, u, w) => { for (let k = 0; k < A.length - 1; k++) for (const t of [[A[k], B[k], B[k + 1]], [A[k], B[k + 1], A[k + 1]]]) { const from = m.N.length; m.tri(...t, t.map(p => [-1, Math.hypot(p[0] - B[0][0], p[2] - B[0][2]) < Math.hypot(p[0] - A[0][0], p[2] - A[0][2]) ? w : u, Math.min(.985, -p[1] / 5.9)]), c); t.forEach((p, i) => { const l = Math.hypot(p[0], p[2]) || 1, y = k < 1 ? .75 : k < 3 ? .12 : -.35; m.N[from + i * 3] = p[0] / l; m.N[from + i * 3 + 1] = y; m.N[from + i * 3 + 2] = p[2] / l }) } };
  for (let i = 0; i < n; i++) { const a = p[i], b = p[(i + 1) % n]; if (Math.hypot(a[0] - b[0], a[1] - b[1]) < 1e-4) continue; m.tri([q.cx, 0, q.cy], [a[0], 0, a[1]], [b[0], 0, b[1]], [top([q.cx, q.cy]), top(a), top(b)], null);
    if (onRim(a, b)) { const u = Math.atan2(a[1], a[0]) / TAU + 1, w = Math.atan2(b[1], b[0]) / TAU + 1; wrap(skin(a), skin(b), u, u - w > .5 ? w + 1 : w - u > .5 ? w - 1 : w) }
    else { const A = low(a), B = low(b), y = -1.25; m.quad([a[0], 0, a[1]], [b[0], 0, b[1]], [b[0], y, b[1]], [a[0], y, a[1]], C.ice, c); m.quad([a[0], y, a[1]], [b[0], y, b[1]], B, A, C.rock, c) }
    m.tri(low(a), low(b), [q.cx * .8, -5.6, q.cy * .8], C.rock2, c) } }

/* ---------- drawing ---------- */
const VS = `attribute vec3 aP;attribute vec3 aN;attribute vec4 aC;uniform mat4 uVP,uM;varying vec3 vN,vW,vO;varying vec4 vC;void main(){vO=aP;vec4 w=uM*vec4(aP,1.);vW=w.xyz;vN=mat3(uM)*aN;vC=aC;gl_Position=uVP*w;}`;
/* uKind: 0 land and ice, 1 one flat colour (shadows), 2 snowball, 3 a snowball mirrored in the ice.
   The top of the ice (uArt > 0) is lit apart: picture, a second layer deeper in the ice, a sheen of sky that slides
   with the view, twinkling frost, scraped tracks (uTrk) and soft dark spots under the balls (uB: x, z, radius, height). */
const FS = `#ifdef GL_FRAGMENT_PRECISION_HIGH
precision highp float;
#else
precision mediump float;
#endif
uniform vec3 uCam,uSun,uMood;uniform vec4 uTint,uB[5];uniform float uKind,uGloss,uArt,uT;uniform sampler2D uTex,uTrk,uWall;varying vec3 vN,vW,vO;varying vec4 vC;
float hs(vec2 p){p=fract(p*vec2(.1031,.1030)+.07);p+=dot(p,p.yx+33.33);return fract((p.x+p.y)*p.x);}
void main(){if(uKind>.5&&uKind<1.5){gl_FragColor=uTint;return;}
vec3 n=normalize(vN),v=normalize(uCam-vW);
if(uKind>1.5){float w=dot(n,uSun)*.5+.5,up=.5+.5*n.y,fr=1.-max(dot(n,v),0.);
vec3 s=mix(vec3(.30,.46,.82),vec3(1.,.985,.95),smoothstep(.22,.86,w*.74+up*.26));
s+=vec3(.10,.22,.42)*(1.-smoothstep(.0,.55,abs(w-.42)))*.5;s*=vC.rgb*uTint.rgb;
s*=mix(.62,1.,smoothstep(-1.,-.15,n.y));s+=vec3(.55,.8,1.)*fr*fr*fr*.45*(.35+up);
vec2 g=vec2(atan(vO.z,vO.x)*9.,vO.y*15.);float k=hs(floor(g));vec2 q=fract(g)-.5;s+=step(.86,k)*smoothstep(.16,.0,length(q))*pow(.5+.5*sin(k*90.+dot(v,vec3(40.,31.,37.))+uT*2.),6.)*(.4+w);
if(uKind>2.5){vec3 h=uCam+(vW-uCam)*(uCam.y/(uCam.y-vW.y));if(dot(h.xz,h.xz)>uArt*uArt)discard;gl_FragColor=vec4(s*uMood*vec3(.62,.82,1.),.3*clamp(1.+vW.y*.42,0.,1.));return;}
gl_FragColor=vec4(s*uMood,1.);return;}
float d=max(dot(n,uSun),0.)*vC.a;vec3 L=mix(vec3(.17,.26,.46),vec3(.36,.52,.80),.5+.5*n.y)+vec3(.52,.47,.36)*d;
vec3 b=vC.r<-.5?texture2D(uWall,vC.gb).rgb*1.12:vC.rgb,ad=vec3(0.);
if(uArt>0.&&vO.y>-.01){vec2 u=vO.xz*uArt+.5;vec3 a=texture2D(uTex,u).rgb,a2=texture2D(uTex,(u-.5)*.9+.5-v.xz/v.y*.035).rgb;float lu=dot(a,vec3(.3,.5,.2));
float ic=smoothstep(.445,.425,length(u-.5));   /* the copper hoop of the drum keeps its own colour */
b=mix(a,a*.80+a2*a2*.36,ic)*mix(vec3(1.),b,.4)*1.12;
vec3 nn=normalize(n+vec3(a.r-a2.r,0.,a.g-a2.g)*.5),rr=reflect(-v,nn);float fr=pow(1.-max(dot(nn,v),0.),2.);
float ba=sin(rr.x*5.+rr.z*3.+vO.x*.22+uT*.35)*.5+.5,bb=sin(rr.z*7.-rr.x*2.+vO.z*.3-uT*.24)*.5+.5;
ad+=(vec3(.10,.62,.62)*ba*ba*ba+vec3(.46,.24,.85)*bb*bb*bb)*(.05+.6*fr);
ad+=vec3(1.,.95,.85)*pow(max(dot(rr,uSun),0.),60.)*.7;
vec2 g=vO.xz*5.;float k=hs(floor(g));vec2 q=fract(g)-.5-vec2(hs(floor(g)+7.),hs(floor(g)+3.))*.5+.25;ad+=step(.72,k)*smoothstep(.075,.0,length(q))*pow(.5+.5*sin(k*70.+uT*1.7+dot(v.xz,vec2(60.))),8.)*.9;ad*=.15+.85*ic;
vec4 tr=texture2D(uTrk,u);b=mix(b,vec3(.90,1.02,1.16),min(1.,tr.a*1.5)*.8);
float o=1.;for(int i=0;i<5;i++){vec4 z=uB[i];if(z.z>0.){float e=length(vO.xz-z.xy)/z.z;o*=1.-.62*smoothstep(1.25,.1,e)/(1.+z.w*2.);}}L*=o;ad*=o;}
vec3 c=b*uTint.rgb*L+ad;c+=max(b-1.2,0.)*1.5;c+=vec3(.55,.8,1.)*pow(1.-max(dot(n,v),0.),3.)*.16;c+=pow(max(dot(reflect(-uSun,n),v),0.),22.)*uGloss*vC.a;
float low=clamp((-3.5-vW.y)/15.,0.,1.),far=clamp((length(uCam-vW)-34.)/34.,0.,1.);c=mix(c,vec3(.27,.50,.80),low*.78);c=mix(c,vec3(.16,.33,.60),far*.75);gl_FragColor=vec4(c*uMood,1.);}`;
/* a round snowball: soft lumps, smooth light, as separate triangles like every other mesh here */
function snowball() { const V = [], F = [], g = (1 + Math.sqrt(5)) / 2, un = v => { const l = Math.hypot(...v); return v.map(a => a / l) };
  for (const v of [[-1, g, 0], [1, g, 0], [-1, -g, 0], [1, -g, 0], [0, -1, g], [0, 1, g], [0, -1, -g], [0, 1, -g], [g, 0, -1], [g, 0, 1], [-g, 0, -1], [-g, 0, 1]]) V.push(un(v));
  let T = [[0, 11, 5], [0, 5, 1], [0, 1, 7], [0, 7, 10], [0, 10, 11], [1, 5, 9], [5, 11, 4], [11, 10, 2], [10, 7, 6], [7, 1, 8], [3, 9, 4], [3, 4, 2], [3, 2, 6], [3, 6, 8], [3, 8, 9], [4, 9, 5], [2, 4, 11], [6, 2, 10], [8, 6, 7], [9, 8, 1]];
  for (let k = 0; k < 4; k++) { const mid = {}, m = (a, b) => { const q = a < b ? a + '_' + b : b + '_' + a; return mid[q] ??= V.push(un([0, 1, 2].map(i => V[a][i] + V[b][i]))) - 1 }; T = T.flatMap(([a, b, c]) => { const x = m(a, b), y = m(b, c), z = m(c, a); return [[a, x, z], [b, y, x], [c, z, y], [x, y, z]] }) }
  const n3 = (x, y, z) => (noise(x + 40, y + 40 + z * .7) + noise(y + 70, z + 50 + x * .7) + noise(z + 20, x + 60 + y * .7)) / 3, h = V.map(([x, y, z]) => (n3(x * 2.6, y * 2.6, z * 2.6) - .5) * .13 + (n3(x * 7, y * 7, z * 7) - .5) * .075), P = V.map((v, i) => v.map(a => a * (1.005 + h[i]))), N = V.map(() => [0, 0, 0]);
  for (const [a, b, c] of T) { const u = P[b].map((v, i) => v - P[a][i]), w = P[c].map((v, i) => v - P[a][i]), q = [u[1] * w[2] - u[2] * w[1], u[2] * w[0] - u[0] * w[2], u[0] * w[1] - u[1] * w[0]]; for (const i of [a, b, c]) for (let k = 0; k < 3; k++) N[i][k] += q[k] }
  const o = {P: [], N: [], C: []}; for (const t of T) for (const i of t) { const e = cl(.95 + h[i] * 1.7, .8, 1.08); o.P.push(...P[i]); o.N.push(...un(N[i])); o.C.push(e * .98, e, e * 1.03, 1) } return o }
const ID = new Float32Array([1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1]);
const mul = (a, b) => { const o = new Float32Array(16); for (let i = 0; i < 4; i++) for (let j = 0; j < 4; j++) o[i * 4 + j] = a[j] * b[i * 4] + a[4 + j] * b[i * 4 + 1] + a[8 + j] * b[i * 4 + 2] + a[12 + j] * b[i * 4 + 3]; return o };
let MOOD = [1, 1, 1];
function scene(gl) {
  const sh = (t, s) => { const o = gl.createShader(t); gl.shaderSource(o, s); gl.compileShader(o); if (!gl.getShaderParameter(o, gl.COMPILE_STATUS)) throw gl.getShaderInfoLog(o); return o };
  const pr = gl.createProgram(); gl.attachShader(pr, sh(gl.VERTEX_SHADER, VS)); gl.attachShader(pr, sh(gl.FRAGMENT_SHADER, FS)); ['aP', 'aN', 'aC'].forEach((k, i) => gl.bindAttribLocation(pr, i, k)); gl.linkProgram(pr);
  const U = {}; for (const k of ['uVP', 'uM', 'uCam', 'uSun', 'uMood', 'uTint', 'uKind', 'uGloss', 'uArt', 'uTex', 'uTrk', 'uWall', 'uT', 'uB']) U[k] = gl.getUniformLocation(pr, k);
  const up = (m, old) => { const o = old || {b: [gl.createBuffer(), gl.createBuffer(), gl.createBuffer()]}; [m.P, m.N, m.C].forEach((d, i) => { gl.bindBuffer(gl.ARRAY_BUFFER, o.b[i]); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array(d), gl.STATIC_DRAW) }); o.n = m.P.length / 3; return o };
  const use = o => o.b.forEach((b, i) => { gl.bindBuffer(gl.ARRAY_BUFFER, b); gl.enableVertexAttribArray(i); gl.vertexAttribPointer(i, i === 2 ? 4 : 3, gl.FLOAT, false, 0, 0) });
  const mat = (m, tint, gloss = 0) => { gl.uniformMatrix4fv(U.uM, false, m); gl.uniform4fv(U.uTint, tint); gl.uniform1f(U.uGloss, gloss) }, W1 = [1, 1, 1, 1];
  const K = buildCanyon(), land = up(K.m), fall = up(K.ICE);
  const bm = new Mesh(); bm.blob(0, 0, 0, 1, 1, 1, n => { const k = .84 + hash(n[0] * 9, n[1] * 9 + n[2] * 5) * .2; return [.99 * k, 1.1 * k, 1.16 * k] }, .025); const ball = up(bm), round = up(snowball());   // the simple one casts the shadow
  let plat = null, made = null, art = null, mirrors = false; const BL = new Float32Array(20);
  // tracks the balls scrape into the ice; they freeze over again in a few seconds
  const tc = document.createElement('canvas'); tc.width = tc.height = 256; const tx = tc.getContext('2d'), trk = gl.createTexture(); let trT = 0, trD = 1, trP = new Map();
  gl.activeTexture(gl.TEXTURE6); gl.bindTexture(gl.TEXTURE_2D, trk); for (const [k, v] of [[gl.TEXTURE_MIN_FILTER, gl.LINEAR], [gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE]]) gl.texParameteri(gl.TEXTURE_2D, k, v); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, tc); gl.activeTexture(gl.TEXTURE0);
  const side = gl.createTexture(); gl.activeTexture(gl.TEXTURE5); gl.bindTexture(gl.TEXTURE_2D, side); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGB, 1, 1, 0, gl.RGB, gl.UNSIGNED_BYTE, new Uint8Array([90, 140, 200])); gl.activeTexture(gl.TEXTURE0);
  const FLIP = new Float32Array([1, 0, 0, 0, 0, -1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1]), VPM = new Float32Array(16), full = up({P: [-1, -1, 0, 3, -1, 0, -1, 3, 0], N: [0, 1, 0, 0, 1, 0, 0, 1, 0], C: Array(12).fill(1)});
  const H = .035, SH = new Float32Array([1, 0, 0, 0, -SUN[0] / SUN[1], 0, -SUN[2] / SUN[1], 0, 0, 0, 1, 0, SUN[0] / SUN[1] * H, H, SUN[2] / SUN[1] * H, 1]);
  /* shadows only land where the ice still is (stencil 1) and never darken twice (stencil 2) */
  const dark = f => { gl.uniform1f(U.uKind, 1); gl.enable(gl.STENCIL_TEST); gl.stencilFunc(gl.EQUAL, 1, 255); gl.stencilOp(gl.KEEP, gl.KEEP, gl.INCR); gl.depthMask(false); f(); gl.depthMask(true); gl.disable(gl.STENCIL_TEST); gl.uniform1f(U.uKind, 0) }, INK = [.03, .12, .34, .5];
  const paint = k => { if (!art) return; gl.uniform1f(U.uArt, k); if (k) { gl.activeTexture(gl.TEXTURE7); gl.bindTexture(gl.TEXTURE_2D, art); gl.uniform1i(U.uTex, 7); gl.uniform1i(U.uTrk, 6); gl.uniform4fv(U.uB, BL); gl.activeTexture(gl.TEXTURE0) } };
  return {lamps: K.LAMPS, SUN, mood(v) { MOOD = v },
    art(img) { const flip = gl.getParameter(gl.UNPACK_FLIP_Y_WEBGL); gl.activeTexture(gl.TEXTURE7); art = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, art); gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL, false); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGB, gl.RGB, gl.UNSIGNED_BYTE, img); gl.generateMipmap(gl.TEXTURE_2D); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR_MIPMAP_LINEAR); gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL, flip); gl.activeTexture(gl.TEXTURE0) },
    /* the side of the drum rolled out: goes round once, 6 units high */
    wall(img) { const flip = gl.getParameter(gl.UNPACK_FLIP_Y_WEBGL); gl.activeTexture(gl.TEXTURE5); gl.bindTexture(gl.TEXTURE_2D, side); gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL, false); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGB, gl.RGB, gl.UNSIGNED_BYTE, img); gl.generateMipmap(gl.TEXTURE_2D); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR_MIPMAP_LINEAR); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE); gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL, flip); gl.activeTexture(gl.TEXTURE0) },
    begin(VP, cam, t = 0) { gl.useProgram(pr); gl.uniform1i(U.uWall, 5); gl.uniform1f(U.uT, t % 600); VPM.set(VP); gl.uniformMatrix4fv(U.uVP, false, VPM); gl.uniform3fv(U.uCam, cam); gl.uniform3fv(U.uSun, SUN); gl.uniform3fv(U.uMood, MOOD); gl.uniform1f(U.uKind, 0) },
    on() { gl.useProgram(pr) },
    canyon(t) { use(land); mat(ID, W1); gl.drawArrays(gl.TRIANGLES, 0, land.n); use(fall); const g = 1.05 + .06 * Math.sin(t * 1.3); mat(ID, [g, g, g, 1], .5); gl.drawArrays(gl.TRIANGLES, 0, fall.n) },
    /* move(q) -> matrix of a piece that is shaking or falling, null while it sits still */
    platform(pcs, RE, move) { if (made !== pcs) { made = pcs; const m = new Mesh(); for (const q of pcs) { q.at = m.P.length / 3; buildPiece(m, q, RE); q.len = m.P.length / 3 - q.at } plat = up(m, plat) }
      use(plat); if (mirrors) gl.blendFuncSeparate(gl.ONE_MINUS_DST_ALPHA, gl.DST_ALPHA, gl.ZERO, gl.ONE); paint(.474 / RE); /* the corners reach 1.02 RE and the painted disc ends at .489: stay inside it */ gl.enable(gl.STENCIL_TEST); gl.stencilFunc(gl.ALWAYS, 1, 255); gl.stencilOp(gl.KEEP, gl.KEEP, gl.REPLACE);
      let a = 0, n = 0; const flush = () => { if (n) { mat(ID, W1, .16); gl.drawArrays(gl.TRIANGLES, a, n) } n = 0 };
      for (const q of pcs) { if (q.st) { flush(); continue } if (!n) a = q.at; n += q.len } flush();
      for (const q of pcs) if (q.st === 1 || q.st === 2 && q.z > -17) { gl.stencilFunc(gl.ALWAYS, q.st === 2 ? 3 : 1, 255); /* 3: falling, takes no shadow */ const g = q.st === 1 ? 1 - .16 * (.5 + .5 * Math.sin(q.t * 26)) : 1; mat(move(q), [g, g, 1, 1], .16); gl.drawArrays(gl.TRIANGLES, q.at, q.len) }
      paint(0);
      if (mirrors) { /* the images left their strength in the alpha: ice becomes solid, holes empty again */ gl.colorMask(false, false, false, true); gl.disable(gl.BLEND); gl.disable(gl.DEPTH_TEST); gl.enable(gl.STENCIL_TEST); gl.stencilOp(gl.KEEP, gl.KEEP, gl.KEEP); use(full); gl.uniform1f(U.uKind, 1); gl.uniformMatrix4fv(U.uVP, false, ID); for (const a of [0, 1]) { gl.stencilFunc(a ? gl.NOTEQUAL : gl.EQUAL, 0, 255); gl.colorMask(!a, !a, !a, true); mat(ID, [0, 0, 0, a]); gl.drawArrays(gl.TRIANGLES, 0, 3) } gl.uniformMatrix4fv(U.uVP, false, VPM); gl.uniform1f(U.uKind, 0); gl.colorMask(true, true, true, true); gl.enable(gl.BLEND); gl.enable(gl.DEPTH_TEST); gl.blendFunc(gl.SRC_ALPHA, gl.ONE_MINUS_SRC_ALPHA) }
      gl.disable(gl.STENCIL_TEST) },
    /* balls on the ice this frame [{x, y, z (height), r, id}]: their tracks, dark spots and mirror images. Call before platform(); mir = draw the images */
    tracks(L, RE, dt, mir) { const k = .474 / RE * 256, X = v => v * k + 128; trT += dt; BL.fill(0);
      if (trT > .12) { trT = 0; tx.globalCompositeOperation = 'destination-out'; tx.fillStyle = 'rgba(0,0,0,.035)'; tx.fillRect(0, 0, 256, 256); tx.globalCompositeOperation = 'source-over'; trD = 1 }
      tx.lineCap = 'round'; const seen = new Map(); L.forEach((b, i) => { if (i < 5) BL.set([b.x, b.y, b.r, Math.max(0, b.z)], i * 4); if (b.z > .12) return; const o = trP.get(b.id), q = [b.x, b.y]; seen.set(b.id, q); if (!o) return; const l = Math.hypot(q[0] - o[0], q[1] - o[1]); if (l < .02) { seen.set(b.id, o); return } if (l > 2.5) return; for (const [w, a] of [[1.05, .12], [.5, .30]]) { tx.strokeStyle = `rgba(255,255,255,${a})`; tx.lineWidth = b.r * k * w; tx.beginPath(); tx.moveTo(X(o[0]), X(o[1])); tx.lineTo(X(q[0]), X(q[1])); tx.stroke() } trD = 1 }); trP = seen;
      if (trD) { trD = 0; gl.activeTexture(gl.TEXTURE6); gl.bindTexture(gl.TEXTURE_2D, trk); gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL, false); gl.texSubImage2D(gl.TEXTURE_2D, 0, 0, 0, gl.RGBA, gl.UNSIGNED_BYTE, tc); gl.activeTexture(gl.TEXTURE0) }
      mirrors = !!mir && L.length > 0; if (!mirrors) return; use(ball); gl.disable(gl.BLEND); gl.uniform1f(U.uKind, 3); gl.uniform1f(U.uArt, RE * .985);
      for (const b of L) if (b.z < 1.5) { mat(mul(FLIP, b.m), b.tint); gl.drawArrays(gl.TRIANGLES, 0, ball.n) } gl.uniform1f(U.uKind, 0); gl.uniform1f(U.uArt, 0); gl.enable(gl.BLEND) },
    clearTracks() { tx.clearRect(0, 0, 256, 256); trD = 1; trP = new Map() },
    ball(m, tint, shadow) { use(round); gl.uniform1f(U.uKind, 2); mat(m, tint); gl.drawArrays(gl.TRIANGLES, 0, round.n); gl.uniform1f(U.uKind, 0); use(ball); if (shadow) dark(() => { mat(mul(SH, m), INK); gl.drawArrays(gl.TRIANGLES, 0, ball.n) }) },
    shadow(m, vbo, ibo, n) { gl.bindBuffer(gl.ARRAY_BUFFER, vbo); gl.enableVertexAttribArray(0); gl.vertexAttribPointer(0, 3, gl.FLOAT, false, 0, 0); gl.disableVertexAttribArray(1); gl.disableVertexAttribArray(2); gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, ibo); dark(() => { mat(mul(SH, m), INK); gl.drawElements(gl.TRIANGLES, n, gl.UNSIGNED_SHORT, 0) }) }} }
window.ZSNOW = {scene, rim, inside, ground};
})();
