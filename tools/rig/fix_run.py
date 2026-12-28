"""The run clip of Blaze (every character of every game uses it) had a leg that turned inside out for two frames of each stride:
the heel came up to the hip and the knee flipped to the back. This lays the legs of the clip anew: the foot keeps its path
(only it swings through below the hip, as far from it as a knee can bend), the knee always points to the front.

    python3 tools/rig/fix_run.py blaze.glb cikti.glb      # blaze.glb = as/<id>.txt, base64 decoded
"""
import sys, os, json, struct, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from glb import GLB, q2m, m2q
import numpy as np

G = GLB(sys.argv[1]); j = G.j; N = j['nodes']; P = 'mixamorig:'; BEND = math.radians(128); STEPS = 30
par = {c: i for i, n in enumerate(N) for c in n.get('children', [])}; idx = {n.get('name'): i for i, n in enumerate(N)}
an = next(a for a in j['animations'] if a['name'] == 'run')
T = {(c['target']['node'], c['target']['path']): (G.acc(an['samplers'][c['sampler']]['input']).ravel(), G.acc(an['samplers'][c['sampler']]['output']).astype(float)) for c in an['channels']}
unit = lambda v: v / np.linalg.norm(v)
def slerp(a, b, k):
    d = a @ b
    if d < 0: b, d = -b, -d
    if d > .9995: return unit(a + (b - a) * k)
    w = math.acos(d); return (math.sin((1 - k) * w) * a + math.sin(k * w) * b) / math.sin(w)
def at(track, t):
    x, v = track; i = int(np.clip(np.searchsorted(x, t, 'right') - 1, 0, max(0, len(x) - 2)))
    if len(x) < 2: return v[0]
    k = float(np.clip((t - x[i]) / (x[i + 1] - x[i]), 0, 1)); return slerp(v[i], v[i + 1], k) if v.shape[1] == 4 else v[i] + (v[i + 1] - v[i]) * k
def world(t, i, memo):
    if i not in memo:
        n = N[i]; g = lambda p, d: at(T[i, p], t) if (i, p) in T else np.array(n.get(p, d), float); M = np.eye(4); M[:3, :3] = q2m(g('rotation', [0, 0, 0, 1])) @ np.diag(g('scale', [1, 1, 1])); M[:3, 3] = g('translation', [0, 0, 0]); memo[i] = world(t, par[i], memo) @ M if i in par else M
    return memo[i]
rot = lambda M: M[:3, :3] / np.linalg.norm(M[:3, :3], axis=0)
D = max(v[0][-1] for v in T.values()); KEY = T[idx[P + 'LeftUpLeg'], 'rotation'][0]; grid = np.linspace(0, D, STEPS + 1)
def frame(d, side): x = unit(side - d * (side @ d)); return np.stack([d, x, np.cross(d, x)], 1)
new = {}
for sd in ('Left', 'Right'):
    up, lo, ft = (idx[P + sd + b] for b in ('UpLeg', 'Leg', 'Foot')); S = []
    for t in KEY: m = {}; S.append([world(float(t), i, m) for i in (up, lo, ft)] + [m])
    hips = lambda t, m: world(float(t), idx[P + 'Hips'], m)[:3, 3]; foot = np.array([s[2][:3, 3] - hips(t, s[3]) for t, s in zip(KEY, S)]); fq = [m2q(rot(s[2])) for s in S]; H0, K0, A0 = (S[5][k][:3, 3] for k in range(3)); L1, L2 = np.linalg.norm(K0 - H0), np.linalg.norm(A0 - K0); dmin = math.sqrt(L1 * L1 + L2 * L2 + 2 * L1 * L2 * math.cos(BEND))
    lat = lambda t, m: unit(world(float(t), idx[P + 'LeftUpLeg'], m)[:3, 3] - world(float(t), idx[P + 'RightUpLeg'], m)[:3, 3])
    # how the two bones sit around their own length, taken from the keys whose knee was right
    good = []
    for t, s in zip(KEY, S):
        H, K, A = (s[k][:3, 3] for k in range(3)); ax = unit(A - H); side = lat(t, s[3]); kv = K - H; kv = kv - ax * (kv @ ax)
        if np.linalg.norm(kv) > .02 and unit(kv) @ unit(np.cross(ax, side)) > .93: good.append((frame(unit(K - H), side).T @ rot(s[0]), frame(unit(A - K), side).T @ rot(s[1]), unit(kv) @ side))
    mean = lambda L: (lambda u: u[0] @ np.diag([1, 1, np.linalg.det(u[0] @ u[2])]) @ u[2])(np.linalg.svd(sum(L))); R1, R2 = mean([g[0] for g in good]), mean([g[1] for g in good]); splay = float(np.mean([g[2] for g in good]))
    n = len(KEY) - 1; Q = {up: [], lo: [], ft: []}
    for t in grid:
        i = min(n - 1, int(np.searchsorted(KEY, t + 1e-6, 'right') - 1)); k = (t - KEY[i]) / (KEY[i + 1] - KEY[i]); a, b, c, d = foot[(i - 1) % n], foot[i], foot[i + 1], foot[(i + 2 - 1) % n + 1]; A = .5 * (2 * b + (c - a) * k + (2 * a - 5 * b + 4 * c - d) * k * k + (3 * b - a - 3 * c + d) * k ** 3)
        m = {}; HM = world(float(t), up, m); H = HM[:3, 3]; A = A + hips(t, m); side = lat(t, m); v = A - H; u = min(1, max(0, v[2] / dmin + .3)); low = -math.sqrt(max(0, (dmin * (1 + .4 * u * u * (3 - 2 * u))) ** 2 - v[0] ** 2 - v[2] ** 2)); w = .008; e = min(v[1], low); v[1] = e - w * math.log(math.exp((e - v[1]) / w) + math.exp((e - low) / w)); l = np.linalg.norm(v); l = min(l, (L1 + L2) * .995); ax = unit(v); A = H + ax * l
        perp = unit(unit(np.cross(ax, side)) + side * splay); perp = unit(perp - ax * (perp @ ax)); c1 = (L1 * L1 + l * l - L2 * L2) / (2 * L1 * l); K = H + ax * L1 * c1 + perp * L1 * math.sqrt(max(0, 1 - c1 * c1))
        W1 = frame(unit(K - H), side) @ R1; W2 = frame(unit(A - K), side) @ R2; W3 = q2m(slerp(np.array(fq[i]), np.array(fq[i + 1]), k)); W0 = rot(world(float(t), par[up], m))
        for b, q in ((up, m2q(W0.T @ W1)), (lo, m2q(W1.T @ W2)), (ft, m2q(W2.T @ W3))): L = Q[b]; L.append(-q if L and L[-1] @ q < 0 else q)
    for b, L in Q.items(): L[-1] = L[0] if L[0] @ L[-1] > 0 else -L[0]; new[b] = np.array(L)
binb = bytearray(G.bin)
def acc(a, typ, mm=False):
    while len(binb) % 4: binb.append(0)
    a = np.ascontiguousarray(a, np.float32); j['bufferViews'].append({'buffer': 0, 'byteOffset': len(binb), 'byteLength': a.nbytes}); binb.extend(a.tobytes()); r = {'bufferView': len(j['bufferViews']) - 1, 'componentType': 5126, 'count': len(a), 'type': typ}
    if mm: r['min'] = [float(a.min())]; r['max'] = [float(a.max())]
    j['accessors'].append(r); return len(j['accessors']) - 1
ti = acc(grid, 'SCALAR', True)
for c in an['channels']:
    if c['target']['path'] == 'rotation' and c['target']['node'] in new: an['samplers'].append({'input': ti, 'output': acc(new[c['target']['node']], 'VEC4'), 'interpolation': 'LINEAR'}); c['sampler'] = len(an['samplers']) - 1
while len(binb) % 4: binb.append(0)
j['buffers'] = [{'byteLength': len(binb)}]; js = json.dumps(j, separators=(',', ':')).encode(); js += b' ' * (-len(js) % 4)
open(sys.argv[2], 'wb').write(struct.pack('<III', 0x46546C67, 2, 28 + len(js) + len(binb)) + struct.pack('<II', len(js), 0x4E4F534A) + js + struct.pack('<II', len(binb), 0x004E4942) + bytes(binb))
for b, q in new.items(): print(N[b]['name'], 'largest step', round(float(max(2 * math.degrees(math.acos(min(1, abs(q[i] @ q[i + 1])))) for i in range(STEPS)))), 'deg in', round(D / STEPS * 1000), 'ms')
