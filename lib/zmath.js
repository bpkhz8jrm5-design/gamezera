/* The two sums the classic WebGL games (SNOW, BRIDGE, PAINT, PARTY) do most: joining two matrices and bending a character's
   skin to its bones. Same results as the plain loops they replace, about twice as fast, and no garbage per bone. */
(function () { 'use strict';
const mm = (a, b) => { const o = new Float32Array(16), a0 = a[0], a1 = a[1], a2 = a[2], a3 = a[3], a4 = a[4], a5 = a[5], a6 = a[6], a7 = a[7], a8 = a[8], a9 = a[9], a10 = a[10], a11 = a[11], a12 = a[12], a13 = a[13], a14 = a[14], a15 = a[15];
  for (let i = 0; i < 16; i += 4) { const x = b[i], y = b[i + 1], z = b[i + 2], w = b[i + 3]; o[i] = a0 * x + a4 * y + a8 * z + a12 * w; o[i + 1] = a1 * x + a5 * y + a9 * z + a13 * w; o[i + 2] = a2 * x + a6 * y + a10 * z + a14 * w; o[i + 3] = a3 * x + a7 * y + a11 * z + a15 * w } return o };
let J = new Float32Array(12 * 64);   // bone matrices, 12 numbers each
/* per part, once: the strongest bones first, so most points stop after one or two */
function prep(pr) { const n = pr.P.length / 3, B = new Uint16Array(n * 4), V = new Float32Array(n * 4); for (let k = 0; k < n; k++) { const l = []; for (let q = 0; q < 4; q++) { const w = pr.W[k * 4 + q]; if (w > 0) l.push([w, pr.JN[k * 4 + q]]) } l.sort((x, y) => y[0] - x[0]); l.forEach(([w, j], q) => { V[k * 4 + q] = w; B[k * 4 + q] = j * 12 }) } return pr.zm = {B, V} }
function skin(M, pr, W, outP, outN) { const P = pr.P, N = pr.N, n = P.length / 3;
  if (pr.skin == null || !pr.JN) { const m = W[pr.node], m0 = m[0], m1 = m[1], m2 = m[2], m4 = m[4], m5 = m[5], m6 = m[6], m8 = m[8], m9 = m[9], m10 = m[10], m12 = m[12], m13 = m[13], m14 = m[14];
    for (let i = 0; i < n * 3; i += 3) { const x = P[i], y = P[i + 1], z = P[i + 2]; outP[i] = m0 * x + m4 * y + m8 * z + m12; outP[i + 1] = m1 * x + m5 * y + m9 * z + m13; outP[i + 2] = m2 * x + m6 * y + m10 * z + m14; if (N) { const a = N[i], b = N[i + 1], c = N[i + 2]; outN[i] = m0 * a + m4 * b + m8 * c; outN[i + 1] = m1 * a + m5 * b + m9 * c; outN[i + 2] = m2 * a + m6 * b + m10 * c } } return }
  const S = M.skins[pr.skin], jn = S.joints, I = S.ibm; if (J.length < jn.length * 12) J = new Float32Array(jn.length * 12);
  for (let k = 0; k < jn.length; k++) { const a = W[jn[k]], t = k * 12, s = k * 16; for (let c = 0; c < 4; c++) { const x = I ? I[s + c * 4] : c === 0 ? 1 : 0, y = I ? I[s + c * 4 + 1] : c === 1 ? 1 : 0, z = I ? I[s + c * 4 + 2] : c === 2 ? 1 : 0, w = c === 3 ? 1 : 0; J[t + c * 3] = a[0] * x + a[4] * y + a[8] * z + a[12] * w; J[t + c * 3 + 1] = a[1] * x + a[5] * y + a[9] * z + a[13] * w; J[t + c * 3 + 2] = a[2] * x + a[6] * y + a[10] * z + a[14] * w } }
  const {B, V} = pr.zm || prep(pr);
  for (let k = 0, i = 0, q = 0; k < n; k++, i += 3, q += 4) { const x = P[i], y = P[i + 1], z = P[i + 2]; let w = V[q], j = B[q], m0 = J[j] * w, m1 = J[j + 1] * w, m2 = J[j + 2] * w, m3 = J[j + 3] * w, m4 = J[j + 4] * w, m5 = J[j + 5] * w, m6 = J[j + 6] * w, m7 = J[j + 7] * w, m8 = J[j + 8] * w, m9 = J[j + 9] * w, m10 = J[j + 10] * w, m11 = J[j + 11] * w;
    for (let e = 1; e < 4 && (w = V[q + e]) > 0; e++) { j = B[q + e]; m0 += J[j] * w; m1 += J[j + 1] * w; m2 += J[j + 2] * w; m3 += J[j + 3] * w; m4 += J[j + 4] * w; m5 += J[j + 5] * w; m6 += J[j + 6] * w; m7 += J[j + 7] * w; m8 += J[j + 8] * w; m9 += J[j + 9] * w; m10 += J[j + 10] * w; m11 += J[j + 11] * w }
    outP[i] = m0 * x + m3 * y + m6 * z + m9; outP[i + 1] = m1 * x + m4 * y + m7 * z + m10; outP[i + 2] = m2 * x + m5 * y + m8 * z + m11; const a = N ? N[i] : 0, b = N ? N[i + 1] : 1, c = N ? N[i + 2] : 0; outN[i] = m0 * a + m3 * b + m6 * c; outN[i + 1] = m1 * a + m4 * b + m7 * c; outN[i + 2] = m2 * a + m5 * b + m8 * c } }
window.ZM = {mm, skin};
})();
