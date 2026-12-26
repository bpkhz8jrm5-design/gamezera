"""Drops what no camera of PARTY can ever see from party.bin: undersides, faces inside walls and behind roofs.   python party_slim.py out_dir   (after party_island.py props, before party_put.py; keeps party_full.bin)
Every corner of every face, and big ones all over, is tried from many places where the game's camera can be; a face stays when one of them sees it, and so do its neighbours."""
import sys, os, json, math, random, shutil, struct, numpy as np; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy; from mathutils.bvhtree import BVHTree; from party_land import WP
OUT = sys.argv[1]; F, B = OUT + '/party.bin', OUT + '/party_full.bin'; R = random.Random(4); os.path.exists(B) or shutil.copy(F, B)
b = open(B, 'rb').read(); n = struct.unpack('<I', b[:4])[0]; H = json.loads(b[4:4 + n]); o0 = 4 + n; M = {}
for k, h in H.items():
    if k == 'plants': continue
    o, nv, ni, lo, hi = h; a = np.frombuffer(b, '<u2', nv * 5, o0 + o).reshape(-1, 5); g = np.frombuffer(b, 'u1', nv * 2, o0 + o + nv * 10).reshape(-1, 2); i = np.frombuffer(b, '<u2', ni, o0 + o + nv * 12).reshape(-1, 3).astype('i'); lo, hi = np.array(lo), np.array(hi); M[k] = [a, g, i, lo, hi, lo + a[:, :3] / 65535 * (hi - lo)]
# the whole island as one obstacle (trees and flowers are left out: they move with the squares of the map)
V, I, own, e = [], [], [], 0
for k, (a, g, i, lo, hi, p) in M.items():
    if k.startswith(('w_', 'land')): V.append(p); I.append(i + e); own += [(k, j) for j in range(len(i))]; e += len(p)
V, I = np.concatenate(V), np.concatenate(I); ray = BVHTree.FromPolygons([tuple(v) for v in V.tolist()], [tuple(t) for t in I.tolist()]).ray_cast
C = []
for w in WP:                                     # on every square: following a player, looking for the chest, winning
    for d, e_, y in ((10.5, .6, 0), (12.5, .5, R.uniform(-.25, .25)), (R.uniform(14, 22), R.uniform(.42, .66), R.uniform(-.35, .35))): C.append((w[0], w[1] + 1.3, w[2], d, e_, y))
for q in range(90): C.append((R.uniform(-32, 34), R.uniform(0, 1.5), R.uniform(-16, 15), R.uniform(24, 60), R.uniform(.38, .7), R.uniform(-.65, .65)))
for q in range(16): C.append((R.uniform(-28, 28), 0, -4, R.uniform(63, 120), .84, 0))
C = np.array([(x + math.sin(y) * math.cos(e_) * d, h + math.sin(e_) * d, z + math.cos(y) * math.cos(e_) * d) for x, h, z, d, e_, y in C]); P = V[I]; N = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]); mid = P.mean(1); seen = set(); hot = {}
for f, (k, j) in enumerate(own):
    if k[0] != 'w': continue
    D = C - mid[f]; L = np.linalg.norm(D, axis=1); ok = np.flatnonzero(D @ N[f] > 0); order = ok[np.argsort(L[ok])]; h = hot.setdefault(k, []); order = [c for c in h if D[c] @ N[f] > 0] + [c for c in order[:90]] + [c for c in order[90::4]]; done = False; m_ = min(14, 2 + int(max(np.linalg.norm(P[f][q] - P[f][q - 1]) for q in range(3)) / .22)); pts = [mid[f]] + [v * .9 + mid[f] * .1 for v in P[f]] + ([(P[f][0] * (u + .33) + P[f][1] * (v + .33) + P[f][2] * (m_ - 1 - u - v + .34)) / m_ for u in range(m_) for v in range(m_ - u)] if m_ > 2 else [])   # big faces are often half covered: tried every 20 cm
    for c in order:
        for p in pts:
            d = C[c] - p; l = np.linalg.norm(d); d = d / l
            if ray(tuple(p + d * .015), tuple(d), l)[0] is None: done = True; break
        if done:
            if c in h: h.remove(c)
            h.insert(0, c); del h[14:]; break
    if done: seen.add((k, j))
D = bytearray(); J = {k: v for k, v in H.items() if k == 'plants'}; n0 = n1 = 0
for k, (a, g, i, lo, hi, p) in M.items():
    if k[:2] == 'w_':
        key = np.round(p, 3); near = {tuple(key[v]) for j in range(len(i)) if (k, j) in seen for v in i[j]}; keep = [j for j in range(len(i)) if (k, j) in seen or sum(tuple(key[v]) in near for v in i[j]) == 3]; n0 += len(i); i = i[keep]; n1 += len(i)
        if not len(i): continue
        u, back = np.unique(i.ravel(), return_inverse=True); a, g, i = a[u], g[u], back.reshape(-1, 3)
    while len(D) % 4: D.append(0)
    J[k] = [len(D), len(a), i.size, H[k][3], H[k][4]]; D += a.astype('<u2').tobytes() + g.astype('u1').tobytes() + i.astype('<u2').tobytes()
j = json.dumps(J, separators=(',', ':')).encode(); j += b' ' * (-len(j) % 4); open(F, 'wb').write(struct.pack('<I', len(j)) + j + bytes(D)); print('things', n0, '->', n1, 'faces', len(D) >> 10, 'KB')
