"""Builds the shared hero model (Zera's head + the body every hero wears) and Zera's clothes in Blender.

    pip install bpy scikit-image scipy pillow
    python tools/blender/build_zera.py old.glb out_dir

old.glb = the previous model: its skeleton is kept bone for bone, so outfits, hats, dances and games keep working. The
unused finger tips become face and hair bones under the head: Eyes, Happy, BrowL, BrowR, Smile, Mouth, HairF, HairB. The thumb tips move the scarf: Tail1, Tail2.
Happy (closed laughing eyes) and Mouth (open laugh) rest inside the head at 1/40 size: scale the bone by 40 to show them.
Writes out_dir/zera_raw.glb (no animations yet: see animate_zera.py), zera.blend and wear.json (clothes for lib/zhero.js)."""
import sys, os, json, struct, io, math; sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.path.join(os.path.dirname(os.path.abspath(__file__)), '../rig')]
import bpy, numpy as np, shapes as S
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
from PIL import Image, ImageFilter
from glb import GLB, worlds
OLD, OUT = sys.argv[1], sys.argv[2]; os.makedirs(OUT, exist_ok=True); TEX = 1024; HIDE = 40
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
B = lambda v: np.stack([v[..., 0], -v[..., 2], v[..., 1]], -1)      # game space -> Blender
G = lambda v: np.stack([v[..., 0], v[..., 2], -v[..., 1]], -1)      # and back
srgb = lambda h: np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], float)

def solid(name, f, lo, hi, q, tris, smooth=6):
    """shape -> smoothed and reduced Blender mesh"""
    v, t = S.mesh(f, lo, hi, q); m = bpy.data.meshes.new(name); m.from_pydata(B(v).tolist(), [], t.tolist()); o = bpy.data.objects.new(name, m); sc.collection.objects.link(o)
    s = o.modifiers.new('s', 'LAPLACIANSMOOTH'); s.iterations = smooth; s.lambda_factor = .12; s.lambda_border = 0
    d = o.modifiers.new('d', 'DECIMATE'); d.ratio = min(1, tris / len(t)); d.use_collapse_triangulate = True
    dg = bpy.context.evaluated_depsgraph_get(); m2 = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); o.modifiers.clear(); o.data = m2; m2.shade_smooth(); print(f'{name}: {len(t)} -> {len(m2.polygons)}'); return o
def arrays(o):
    m = o.data; m.calc_loop_triangles(); P = np.empty(len(m.vertices) * 3, 'f'); m.vertices.foreach_get('co', P); N = np.empty(len(m.vertices) * 3, 'f'); m.vertices.foreach_get('normal', N); T = np.empty(len(m.loop_triangles) * 3, 'i'); m.loop_triangles.foreach_get('vertices', T)
    return G(P.reshape(-1, 3)), G(N.reshape(-1, 3)), T.reshape(-1, 3)

# ---------------------------------------------------------------- solids
body = solid('body', S.body(), (-.42, -.02, -.1), (.42, .61, .19), .0055, 3300, 4)
face_f = S.skull(); skull = solid('skull', face_f, (-.26, .57, -.22), (.26, 1.06, .23), .006, 1000)
# the scalp is hidden by the hair: drop it
hair_f = S.hair()
import bmesh
bm = bmesh.new(); bm.from_mesh(skull.data); cap = S.hair_cap(); bmesh.ops.delete(bm, geom=[f for f in bm.faces if all(cap(G(np.array([v.co]))) [0] < -.012 for v in f.verts)], context='FACES'); bm.to_mesh(skull.data); bm.free()
hair = solid('hair', hair_f, (-.34, .62, -.34), (.34, 1.2, .26), .0065, 2100, 3)

# ---------------------------------------------------------------- face: thin crisp pieces laid on the skin
def surf(x, y):
    z = np.full(np.broadcast(x, y).shape, .3); x, y = np.broadcast_to(x, z.shape), np.broadcast_to(y, z.shape)
    for _ in range(60): z = z - np.clip(face_f(np.stack([x, y, z], -1)), -.02, .02) * .8
    return z
SW = {}          # colour -> swatch number
class Decals:
    def __init__(s): s.P, s.T, s.C, s.B = [], [], [], []
    def put(s, P, T, col, bone): n = len(s.P); s.P += list(P); s.T += [[a + n for a in t] for t in T]; s.C += [SW.setdefault(col, len(SW))] * len(P); s.B += [bone] * len(P)
D = Decals()
def disc(cx, cy, rx, ry, off, col, bone, n=20, dome=0, tilt=0, power=2, flat=0):
    a = np.arange(n) / n * 2 * np.pi; sup = lambda v: np.sign(v) * np.abs(v) ** (2 / power); ux, uy = sup(np.cos(a)) * rx, sup(np.sin(a)) * ry; uy = np.where(uy < 0, uy * (1 - flat), uy)
    P = [[cx, cy, 0]] + [[cx + x * k * np.cos(tilt) - y * k * np.sin(tilt), cy + x * k * np.sin(tilt) + y * k * np.cos(tilt), 0] for k in (.55, 1) for x, y in zip(ux, uy)]; P = np.array(P); k = np.array([0] + [.55] * n + [1] * n); P[:, 2] = surf(P[:, 0], P[:, 1]) + off + dome * (1 - k ** 2)
    T = [[0, 1 + i, 1 + (i + 1) % n] for i in range(n)] + [t for i in range(n) for t in ([1 + i, 1 + n + i, 1 + n + (i + 1) % n], [1 + i, 1 + n + (i + 1) % n, 1 + (i + 1) % n])]; D.put(P, T, col, bone)
def band(pts, w, off, col, bone):
    """a stroke with tapered ends: pts (x, y), w = half width"""
    p = np.array(pts, float); n = len(p); d = np.gradient(p, axis=0); d /= np.linalg.norm(d, axis=1)[:, None]; nn = np.stack([-d[:, 1], d[:, 0]], 1); t = np.linspace(0, 1, n); W = w * (np.clip(np.sin(np.pi * t), 0, 1) ** .45 * .88 + .12)[:, None]; A, C = p + nn * W, p - nn * W
    P = np.concatenate([A, C]); P = np.concatenate([P, (surf(P[:, 0], P[:, 1]) + off)[:, None]], 1); D.put(P, [t for i in range(n - 1) for t in ([i, i + n, i + n + 1], [i, i + n + 1, i + 1])], col, bone)
LOOK = os.environ.get('EYES', 'duz'); EX, EY = {'duz': .062, 'boncuk': .076, 'kapak': .072}[LOOK], .772
for s in (1, -1):
    x = s * EX
    if LOOK == 'duz': disc(x, EY - .004, .0195, .046, .004, '#1d1420', 'Eyes', 22, .003, power=3)
    elif LOOK == 'boncuk': disc(x, EY - .004, .031, .0435, .004, '#1d1420', 'Eyes', 24, .004, power=2.1); disc(x + .0085, EY + .015, .0105, .0125, .0092, '#ffffff', 'Eyes', 14)
    else:
        disc(x, EY - .002, .0375, .046, .003, '#fffdf8', 'Eyes', 24, .003, power=2.1); disc(x - s * .004, EY - .005, .0275, .0365, .0068, '#4a2c1c', 'Eyes', 22); disc(x - s * .004, EY - .003, .0225, .031, .0078, '#1a121a', 'Eyes', 20); disc(x + .005, EY + .012, .0085, .0095, .0094, '#ffffff', 'Eyes', 12)
        a = np.linspace(.1, .9, 11) * np.pi; L = [(x + np.cos(t) * .0385, EY - .002 + np.sin(t) * .048) for t in a]; band(L, .0048, .0088, '#2a1a1e', 'Eyes')
    a = np.linspace(.03, .97, 11) * np.pi; band([(x + np.cos(t) * .046, EY - .022 + np.sin(t) * .04) for t in a], .0085, .004, '#241521', 'Happy')
    if LOOK == 'duz': continue
    b = [(x + s * u, .858 + v) for u, v in ((-.04, -.008), (-.024, .003), (-.004, .009), (.018, .008), (.04, -.005))]; band(b if s > 0 else b[::-1], .0092, .005, '#b4500f', 'BrowL' if s > 0 else 'BrowR')
u = np.linspace(-1, 1, 11); band([(-v * .037, .679 + .017 * v * v) for v in u], .0046, .0028, '#5a1f22', 'Smile'); 
for s in (1, -1): band([(s * .037 - .007, .7), (s * .037, .6975), (s * .037 + .007, .7)], .0035, .003, '#5a1f22', 'Smile')
# open laugh: a D lying on its back, teeth on top, tongue below
def half(cy, w, h, off, col, top=0, n=14):
    a = np.linspace(np.pi, 2 * np.pi, n); P = [(np.cos(t) * w, cy + np.sin(t) * h) for t in a]; q = np.linspace(1, -1, 7)[1:-1]; P += [(v * w, cy + top * (1 - v * v)) for v in q]; P = np.array([(0, cy - h * .35)] + P); n = len(P) - 1; P = np.concatenate([P, (surf(P[:, 0], P[:, 1]) + off)[:, None]], 1); D.put(P, [[0, 1 + i, 1 + (i + 1) % n] for i in range(n)], col, 'Mouth')
half(.7045, .054, .057, .003, '#5a1420', -.006); half(.7025, .046, .0165, .0052, '#ffffff', -.005); disc(0, .665, .027, .0125, .0048, '#f0606c', 'Mouth', 14)

# ---------------------------------------------------------------- bones
old = GLB(OLD); W0, par = worlds(old.j); nodes = old.j['nodes']; nm = lambda i: nodes[i].get('name', '').replace('mixamorig:', ''); ID = {nm(i): i for i in range(len(nodes))}; joints = old.j['skins'][0]['joints']
FACE = {'Eyes': (0, EY, .15), 'Happy': (0, EY, .05), 'BrowL': (EX, .858, .15), 'BrowR': (-EX, .858, .15), 'Smile': (0, .69, .15), 'Mouth': (0, .7, .05), 'HairF': (0, .97, .07), 'HairB': (0, .93, -.09), 'Tail1': (0, .565, -.055), 'Tail2': (-.045, .47, -.165)}; UNDER = {'Tail1': 'Spine2', 'Tail2': 'Tail1'}
SPARE = [a + 'Hand' + b + '4' for a in ('Left', 'Right') for b in ('Index', 'Middle', 'Ring', 'Pinky')] + ['LeftHandThumb4', 'RightHandThumb4']
WN = {}
for (n, pv), sp in zip(FACE.items(), SPARE):
    i = ID[sp]; nodes[par[i]]['children'].remove(i)
    if not nodes[par[i]]['children']: del nodes[par[i]]['children']
    M = np.eye(4); M[:3, 3] = pv; up = UNDER.get(n, 'Head'); H = WN.get(up, W0[ID[up]] if up in ID else None); WN[n] = M; L = np.linalg.inv(H) @ M; mm = Matrix(L.tolist()); t, r, s = mm.decompose()
    nodes[i] = {'name': 'mixamorig:' + n, 'translation': list(t), 'rotation': [r.x, r.y, r.z, r.w]}; nodes[ID[up]].setdefault('children', []).append(i); ID[n] = i
W1, _ = worlds(old.j); J = {nm(k): q for q, k in enumerate(joints)}
IBM = np.stack([np.linalg.inv(W1[i]).T for i in joints]).astype('f'); old_ibm = old.acc(old.j['skins'][0]['inverseBindMatrices']).reshape(-1, 4, 4)
keep = [q for q, k in enumerate(joints) if nm(k) not in FACE]; print('bind drift', np.abs(IBM[keep] - old_ibm[keep]).max()); IBM[keep] = old_ibm[keep]

# ---------------------------------------------------------------- weights
pr = old.j['meshes'][0]['primitives'][0]; oP, oT, oJ, oW = old.acc(pr['attributes']['POSITION']), old.acc(pr['indices']).reshape(-1, 3), old.acc(pr['attributes']['JOINTS_0']), old.acc(pr['attributes']['WEIGHTS_0'])
Wd = np.zeros((len(oP), 65)); np.add.at(Wd, (np.repeat(np.arange(len(oP)), 4), oJ.ravel()), oW.ravel()); lowT = oT[oP[oT][:, :, 1].max(1) < .62]; bvh = BVHTree.FromPolygons([Vector(p) for p in oP], lowT.tolist())
ss = lambda a, b, v: (lambda t: t * t * (3 - 2 * t))(np.clip((v - a) / (b - a), 0, 1))
def body_w(P):
    R = np.zeros((len(P), 65))
    for i, p in enumerate(P):
        q, _, f, _ = bvh.find_nearest(Vector(p)); a, b, c = (oP[k] for k in lowT[f]); v0, v1, v2 = b - a, c - a, np.array(q) - a; d00, d01, d11, d20, d21 = v0 @ v0, v0 @ v1, v1 @ v1, v2 @ v0, v2 @ v1; dn = d00 * d11 - d01 * d01 or 1; v = (d11 * d20 - d01 * d21) / dn; w = (d00 * d21 - d01 * d20) / dn
        R[i] = np.clip(np.array([1 - v - w, v, w]), 0, 1) @ Wd[lowT[f]]
        x = abs(p[0]); S0 = 'Left' if p[0] > 0 else 'Right'
        if x > .255 and p[1] > .45:       # hands: real fingers now
            h = ss(.262, .292, x); R[i] *= 1 - h; H = lambda n, k: R[i].__setitem__(J[S0 + 'Hand' + n], R[i][J[S0 + 'Hand' + n]] + h * k)
            for k, nme in enumerate(joints):
                if h > 0 and 'Hand' in nm(nme): R[i][k] = 0
            z = p[2]; th = ss(.045, .056, z) * (1 - ss(.338, .35, x) * (z < .062)) * ss(.292, .305, x) * (p[1] < .56); th = th if not (x > .333 and z < .064) else 0
            t1 = ss(.322, .338, x); t2 = ss(.35, .362, x); fing = 'Index' if z > .034 else 'Middle' if z > .0085 else 'Pinky'
            H('', (1 - th) * (1 - t1)); H(fing + '1', (1 - th) * t1 * (1 - t2)); H(fing + '2', (1 - th) * t1 * t2); H('Thumb1', th * (1 - ss(.315, .33, x))); H('Thumb2', th * ss(.315, .33, x))
    return R
# ---------------------------------------------------------------- one mesh: body, skin of the head, hair, face pieces
PARTS = []
for n, o in (('body', body), ('skull', skull), ('hair', hair)):
    P, N, T = arrays(o); PARTS.append((n, P, N, T))
R = []
Wb = body_w(PARTS[0][1]); T = PARTS[0][3]; E2 = np.concatenate([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]); E2 = np.concatenate([E2, E2[:, ::-1]])
for _ in range(3):           # neighbours move alike, so no finger gets a spike
    a = np.zeros_like(Wb); np.add.at(a, E2[:, 0], Wb[E2[:, 1]]); Wb = Wb * .5 + .5 * a / np.bincount(E2[:, 0], minlength=len(Wb))[:, None]
R.append(Wb); h = np.zeros((len(PARTS[1][1]), 65)); h[:, J['Head']] = 1; R.append(h)
P = PARTS[2][1]; cp = S.hair_cap()(P); h = np.zeros((len(P), 65)); loose = ss(.005, .1, cp) * .85; fr = ss(-.02, .06, P[:, 2]) * (1 - ss(1.0, 1.06, P[:, 1])); h[:, J['HairF']] = loose * fr * .8; h[:, J['HairB']] = loose * (1 - fr); h[:, J['Head']] = 1 - h.sum(1); R.append(h)

# UVs: Blender unwraps, the body gets twice the texels of the hair
ob = []
for n, o in (('body', body), ('skull', skull), ('hair', hair)):
    o.data.uv_layers.new(name='UV'); bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o; bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=math.radians({'body': 66, 'skull': 75, 'hair': 84}[n]), island_margin=.0, area_weight=.3); bpy.ops.object.mode_set(mode='OBJECT')
    me = o.data; k = {'body': 1.0, 'skull': .8, 'hair': .62}[n]; uv = np.empty(len(me.loops) * 2, 'f'); me.uv_layers[0].data.foreach_get('uv', uv); uv = uv.reshape(-1, 2)
    p, _, t = arrays(o); a3 = np.linalg.norm(np.cross(p[t[:, 1]] - p[t[:, 0]], p[t[:, 2]] - p[t[:, 0]]), axis=1).sum(); lt = np.array([l for q in me.loop_triangles for l in q.loops]).reshape(-1, 3); e1, e2 = uv[lt[:, 1]] - uv[lt[:, 0]], uv[lt[:, 2]] - uv[lt[:, 0]]; a2 = np.abs(e1[:, 0] * e2[:, 1] - e1[:, 1] * e2[:, 0]).sum(); me.uv_layers[0].data.foreach_set('uv', (uv * math.sqrt(a3 / a2) * k).ravel())
bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in (body, skull, hair)]; bpy.context.view_layer.objects.active = body; bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.pack_islands(rotate=True, scale=True, margin_method='FRACTION', margin=.007); bpy.ops.object.mode_set(mode='OBJECT')
MAIN = 1 - 40 / TEX        # the bottom strip of the picture holds the flat colours
VP, VN, VU, VW, VT, VK = [], [], [], [], [], []; base = 0
for k, ((n, P, N, T), o) in enumerate(zip(PARTS, (body, skull, hair))):
    me = o.data; uv = np.empty(len(me.loops) * 2, 'f'); me.uv_layers[0].data.foreach_get('uv', uv); uv = uv.reshape(-1, 2) * [1, MAIN]; uv[:, 1] = MAIN - uv[:, 1]; lt = [l for q in me.loop_triangles for l in q.loops]; lv = [me.loops[l].vertex_index for l in lt]; seen = {}; I = []
    for l, v in zip(lt, lv):
        key = (v, round(float(uv[l][0]), 5), round(float(uv[l][1]), 5))
        if key not in seen: seen[key] = base + len(seen); VP.append(P[v]); VN.append(N[v]); VU.append(uv[l]); VW.append(R[k][v]); VK.append(k)
        I.append(seen[key])
    base += len(seen); VT += I
SX = lambda c: ((c * 40 + 20) / TEX, 1 - 20 / TEX)
dP, dT = np.array(D.P), np.array(D.T)
cr = np.cross(dP[dT[:, 1]] - dP[dT[:, 0]], dP[dT[:, 2]] - dP[dT[:, 0]]); dT[cr[:, 2] < 0] = dT[cr[:, 2] < 0][:, [0, 2, 1]]   # all face the front
for p, c, b in zip(dP, D.C, D.B):
    e = 1e-3; g = np.array([face_f(np.array([p + d]))[0] - face_f(np.array([p - d]))[0] for d in np.eye(3) * e]); N = g / np.linalg.norm(g); 
    if b in ('Happy', 'Mouth'): p = np.array(FACE[b]) + (p - np.array(FACE[b])) / HIDE
    w = np.zeros(65); w[J[b]] = 1; VP.append(p); VN.append(N); VU.append(SX(c)); VW.append(w); VK.append(3)
VT += (dT + base).ravel().tolist(); VP, VN, VU, VW, VT, VK = np.array(VP, 'f'), np.array(VN, 'f'), np.array(VU, 'f'), np.array(VW), np.array(VT, 'u2').reshape(-1, 3), np.array(VK); print('vertices', len(VP), 'triangles', len(VT))

# ---------------------------------------------------------------- picture: colour by position, soft shadows from rays
# (rays from every point into Blender's own ray tree; the head throws no shadow on the body, because other heroes carry another head there)
rng = np.random.default_rng(3); RAY = rng.normal(size=(72, 3)); RAY /= np.linalg.norm(RAY, axis=1)[:, None]
def shade(P, N, far, solids):
    vs, ts, n = [], [], 0
    for p, t in solids: vs += [Vector(v) for v in p]; ts += (t + n).tolist(); n += len(p)
    tree = BVHTree.FromPolygons(vs, ts); out = np.empty(len(P))
    for i, (p, m) in enumerate(zip(P, N)):
        d = RAY + m * 1.02; d /= np.linalg.norm(d, axis=1)[:, None]; o = Vector(p + m * .0025); hit = 0
        for r in d:
            h = tree.ray_cast(o, Vector(r), far)[3]
            if h is not None: hit += 1 - (h / far) ** 1.5
        out[i] = 1 - hit / len(d)
    return out
q0, q1, q2 = PARTS; A0 = shade(q0[1], q0[2], .11, [(q0[1], q0[3])]); hd = [(q1[1], q1[3]), (q2[1], q2[3])]; A1 = shade(q1[1], q1[2], .1, hd); A2 = shade(q2[1], q2[2], .1, hd); VA = []
for A, (n, P, N, T), k in ((A0, q0, 0), (A1, q1, 1), (A2, q2, 2)):
    for _ in range(2):       # even out the noise between neighbours
        s_, c_ = A.copy(), np.ones(len(A))
        for a, b in ((0, 1), (1, 2), (2, 0)): np.add.at(s_, T[:, a], A[T[:, b]]); np.add.at(c_, T[:, a], 1); np.add.at(s_, T[:, b], A[T[:, a]]); np.add.at(c_, T[:, b], 1)
        A = s_ / c_
    look = {tuple(np.round(p, 6)): v for p, v in zip(P, A)}; VA += [look[tuple(np.round(p, 6))] for p in VP[VK == k].astype(P.dtype)]
VA = np.array(VA + [1.] * int((VK == 3).sum()))
sh = np.ones((TEX, TEX))
C = np.zeros((TEX, TEX, 3)); own = np.zeros((TEX, TEX), 'i1'); SKIN, BLUSH, HR, HD, HL = srgb('#ffc79a'), srgb('#ff8f78'), srgb('#ff7d14'), srgb('#e85f08'), srgb('#ffa02e')
bl = lambda a, b, t: a + (b - a) * np.clip(t, 0, 1)[:, None]
hc = S.hair_cap()
def colour(k, p):
    if k == 2:
        c = hc(p); an = np.arctan2(p[:, 0], p[:, 2] + .03); st = .5 + .5 * np.sin(an * 46 + p[:, 1] * 70 + 6 * np.sin(p[:, 1] * 23)); return bl(bl(bl(HR[None], HD, .45 * ss(.03, -.02, c)), HL, ss(.03, .13, c) * .85), HD, st * .1)
    c = np.repeat(SKIN[None], len(p), 0)
    if k == 1:
        for s in (1, -1): c = bl(c, BLUSH, .55 * ss(1.15, .2, np.hypot((p[:, 0] - s * .128) / .042, (p[:, 1] - .712) / .027)) * (p[:, 2] > .05)); c = bl(c, BLUSH, .4 * ss(1.2, .3, np.linalg.norm((p - [s * .214, .75, .012]) / [.03, .034, .03], axis=1)))
        c = bl(c, BLUSH, .3 * ss(1.4, .3, np.linalg.norm((p - [0, .72, .198]) / [.018, .015, .02], axis=1)))
    return c
for t in VT:
    k = VK[t[0]]
    if k == 3: continue
    q = VU[t] * TEX; x0, y0 = np.maximum(0, np.floor(q.min(0) - 4)).astype(int); x1, y1 = np.minimum([TEX - 1, TEX - 41], np.ceil(q.max(0) + 4)).astype(int); X, Y = np.meshgrid(np.arange(x0, x1 + 1), np.arange(y0, y1 + 1)); d = np.stack([X + .5, Y + .5], -1).reshape(-1, 2) - q[2]; M = np.stack([q[0] - q[2], q[1] - q[2]], 1); dt = np.linalg.det(M)
    if abs(dt) < 1e-7: continue
    w = d @ np.linalg.inv(M).T; w = np.concatenate([w, 1 - w.sum(1, keepdims=True)], 1); hgt = abs(dt) / np.array([np.linalg.norm(q[1] - q[2]), np.linalg.norm(q[0] - q[2]), np.linalg.norm(q[0] - q[1])]); px = (w * hgt).min(1); ins = px >= -.01; lvl = np.where(ins, 2, 1); yy, xx = Y.ravel(), X.ravel(); ok = (px > -4) & (own[yy, xx] < lvl)
    if not ok.any(): continue
    C[yy[ok], xx[ok]] = colour(k, np.clip(w[ok], -.3, 1.3) @ VP[t]); sh[yy[ok], xx[ok]] = np.clip(w[ok], 0, 1) @ VA[t] / np.clip(w[ok], 0, 1).sum(1); own[yy[ok], xx[ok]] = lvl[ok]
sh = .42 + .58 * np.clip(sh * 1.1, 0, 1); C *= np.stack([sh ** .7, sh, sh ** 1.08], -1)
C[own == 0] = SKIN
for h, i in SW.items(): C[TEX - 40:, i * 40:(i + 1) * 40] = srgb(h)
bio = io.BytesIO(); pic = Image.fromarray(np.clip(C, 0, 255).astype('u1')); pic.save(f'{OUT}/zera_tex.png'); pic.save(bio, 'WEBP', quality=88, method=6); print('picture', len(bio.getvalue()) >> 10, 'KB', 'swatches', len(SW))

# ---------------------------------------------------------------- write the GLB on the old skeleton
order = np.argsort(-VW, 1)[:, :4]; w4 = np.take_along_axis(VW, order, 1); w4[w4 < .02] = 0; w4 /= w4.sum(1, keepdims=True); order[w4 == 0] = 0
binb, views, accs = bytearray(), [], []
def view(b):
    while len(binb) % 4: binb.append(0)
    views.append({'buffer': 0, 'byteOffset': len(binb), 'byteLength': len(b)}); binb.extend(b); return len(views) - 1
def acc(a, typ, ct, mm=False):
    d = {'bufferView': view(np.ascontiguousarray(a).tobytes()), 'componentType': ct, 'count': len(a), 'type': typ}
    if mm: d['min'], d['max'] = a.min(0).tolist(), a.max(0).tolist()
    accs.append(d); return len(accs) - 1
at = {'POSITION': acc(VP, 'VEC3', 5126, True), 'NORMAL': acc(VN, 'VEC3', 5126), 'TEXCOORD_0': acc(VU, 'VEC2', 5126), 'JOINTS_0': acc(order.astype('u1'), 'VEC4', 5121), 'WEIGHTS_0': acc(w4.astype('f'), 'VEC4', 5126)}
pr = {'attributes': at, 'indices': acc(VT.reshape(-1), 'SCALAR', 5123), 'material': 0}; j = old.j; j['meshes'] = [{'name': 'zera_body', 'primitives': [pr]}]; j['skins'][0]['inverseBindMatrices'] = acc(IBM.reshape(-1, 16), 'MAT4', 5126); j['images'] = [{'mimeType': 'image/webp', 'bufferView': view(bio.getvalue())}]
j.pop('animations', None); j['accessors'], j['bufferViews'] = accs, views
def write(path):
    while len(binb) % 4: binb.append(0)
    j['buffers'] = [{'byteLength': len(binb)}]; js = json.dumps(j, separators=(',', ':')).encode(); js += b' ' * (-len(js) % 4)
    open(path, 'wb').write(struct.pack('<III', 0x46546C67, 2, 28 + len(js) + len(binb)) + struct.pack('<II', len(js), 0x4E4F534A) + js + struct.pack('<II', len(binb), 0x004E4942) + bytes(binb)); print(path, (28 + len(js) + len(binb)) >> 10, 'KB')
write(f'{OUT}/zera_raw.glb')

# ---------------------------------------------------------------- Zera's clothes: solid pieces stuck to one bone each, flat colours. '@' = the player's colour
K, OR, OD, WH, GR, YL, PK, PL = '#2b2632', '@', '@d', '#fff1dc', '#b9bccb', '#ffc928', '#ff4fb4', '#ff9ad6'
def lens(s):
    c = np.array([s * .088, 1.004, .168]); M = S.rot(-.62, s * .4, 0); return S.egg(c + M @ np.array([0, 0, .004]), (.059, .052, .013), -.62, s * .4, 0)
X = lambda s, a, b: (min(s * a, s * b), max(s * a, s * b))
def wear(part, name, f, lo, hi, q, tris, col, sm=2):
    P, N, T = arrays(solid(name, f, lo, hi, q, tris, sm)); WEAR.setdefault(part, []).append((P, N, T, col))
WEAR = {}
wear('goggles', 'strap', S.goggle_strap(), (-.27, .8, -.28), (.27, 1.06, .24), .006, 240, K); wear('goggles', 'frame', S.goggle_frame(), (-.2, .88, .04), (.2, 1.12, .27), .004, 560, K)
for s in (1, -1): wear('goggles', 'lens', lens(s), (s * .088 - .08, .9, .06), (s * .088 + .08, 1.1, .25), .005, 70, PK)
wear('scarf', 'scarf', S.scarf(), (-.14, .5, -.12), (.14, .64, .15), .0045, 380, OR); wear('tail', 'tail', S.scarf_tail(), (-.3, .25, -.36), (.2, .64, .0), .005, 240, OR)
wear('vest', 'star', S.star((0, .5, .1045), .033, .009, -.08), (-.05, .45, .08), (.05, .56, .14), .0028, 60, YL); wear('belt', 'belt', S.belt(), (-.15, .39, -.09), (.15, .46, .16), .0042, 150, K); wear('belt', 'buckle', S.buckle(), (-.05, .39, .09), (.05, .46, .16), .0028, 90, GR)
for s, n in ((1, 'Left'), (-1, 'Right')):
    x0, x1 = X(s, -.02, .16); wear('vest', 'vest', S.vest(s), (x0, .4, -.1), (x1, .62, .16), .0042, 280, K); x0, x1 = X(s, .2, .35); wear('cuff' + n, 'cuff', S.cuff(s), (x0, .47, -.06), (x1, .62, .1), .005, 100, K)
    x0, x1 = X(s, .01, .24); wear('shoe' + n, 'sole', S.shoe(s), (x0, -.02, -.11), (x1, .05, .21), .0045, 130, WH); wear('shoe' + n, 'cap', S.shoe_cap(s), (x0, -.02, .0), (x1, .13, .21), .0045, 130, OR); wear('shoe' + n, 'strap', S.shoe_strap(s, .035, .09, .012), (x0, 0, -.1), (x1, .14, .2), .0045, 100, WH); wear('shoe' + n, 'ankle', S.shoe_cuff(s), (x0, .05, -.08), (x1, .15, .12), .0045, 120, K)
BONE = {'goggles': 'Head', 'scarf': 'Neck', 'tail': 'Spine2', 'vest': 'Spine2', 'belt': 'Hips', 'cuffLeft': 'LeftForeArm', 'cuffRight': 'RightForeArm', 'shoeLeft': 'LeftFoot', 'shoeRight': 'RightFoot'}; EXTRA = {'goggles': {'crest': 1}, 'scarf': {'neck': 1}, 'tail': {'back': 1, 'skin': ['Spine2', 'Tail1', 'Tail2']}}
import base64
data = []
for part, L in WEAR.items():
    P, N, T = np.concatenate([q[0] for q in L]), np.concatenate([q[1] for q in L]), []; n = 0; cols = []
    for q in L: T.append(q[2] + n); n += len(q[0]); cols.append([q[3], len(q[2])])
    T = np.concatenate(T); raw = (P * 28000).round().astype('<i2').tobytes() + T.astype('<u2').tobytes() + (N * 127).round().astype('i1').tobytes()
    if part == 'tail':       # how much of each point follows the first and the second scarf bone
        a, b = np.array(FACE['Tail1']), np.array(FACE['Tail2']); u = (P - a) @ (b - a) / ((b - a) @ (b - a)); w2 = ss(.6, 1.3, u); w1 = ss(-.05, .45, u) * (1 - w2); raw += np.stack([(w1 * 255).round(), (w2 * 255).round()], 1).astype('u1').tobytes()
    data.append({'bone': BONE[part], **EXTRA.get(part, {}), 'n': len(P), 'cols': cols, 'd': base64.b64encode(raw).decode()}); print(part, len(T))
print('clothes', sum(c[1] for d in data for c in d['cols']), 'triangles'); json.dump(data, open(f'{OUT}/wear.json', 'w'), separators=(',', ':'))
bpy.ops.wm.save_as_mainfile(filepath=f'{OUT}/zera.blend')
