"""The six battlefields of ZERA! WARS:  python wars.py out_dir quality [kanyon orman buz col seker gece]
wars.json holds the layouts of the game (outlines, stairs, tunnels, bridges, decor); the game keeps working out what is solid from those outlines, these are only the pictures laid over them.
Two pictures per map, both 2400 x 1100 game units: f = the land with everything on it (see-through around it), b = the wall behind it that shows in tunnels and craters.
The camera looks from the front and a little from above; heights are stretched by KY so that y in the picture is exactly y in the game."""
import sys, json, math, random
import kit
from kit import *
import props
from props import B, S, L, T, ring, curve, fit, lantern, U
from scipy import ndimage as ndi
from shapely.geometry import Polygon, box as rect
from shapely.geometry.polygon import orient
from shapely.ops import unary_union
OUT, Q = sys.argv[1], float(sys.argv[2]); os.makedirs(OUT, exist_ok=True); LAY = json.load(open(os.path.dirname(os.path.abspath(__file__)) + '/wars.json')); RAT = LAY.pop('ratio')
K = 40; TH = math.radians(14); SN, CS = math.sin(TH), math.cos(TH); KY = 1 / CS; X = lambda x: x / K; Y = lambda y: -y / K * KY; tau = math.tau; BACK = -1.7
G = 3                                                                            # game units per vertex of the rock face
SKIN = dict(
    kanyon=dict(c=['#e08a4a', '#c8603a', '#f0ae68', '#a8482e', '#d87c44', '#eec07c'], crack='#6a2620', kind='strata', turf=('#ffd257', '#d98f24'), stair=('#f0c088', '#c4885a'), sky=('#bcd4ff', '#f0a88a', .8), sun=('#ffe2b4', 3.3), low='#5a1c3c', back='#6a3038'),
    col=dict(c=['#f0aa5c', '#d8803e', '#ffcb80', '#c46a38', '#eb9c50', '#f8d898'], crack='#7c3420', kind='strata', turf=('#ffdc8a', '#e0a24a'), stair=('#ffd898', '#d8985a'), sky=('#bcd8ff', '#f4b48c', .85), sun=('#ffe8b8', 3.4), low='#6a2040', back='#7c3c34'),
    orman=dict(c=['#b8a684', '#a08c6c', '#c8b894', '#8c7a60', '#ac9a78', '#7f8a5a'], crack='#3a3a22', kind='blocks', moss='#6a9a3a', turf=('#86c93e', '#3f8f2e'), stair=('#e0d2ac', '#a8967a'), sky=('#c4e4ff', '#a8c890', .85), sun=('#fff0c0', 3.2), low='#143c48', back='#3c4a40'),
    gece=dict(c=['#a490cc', '#8c7ab8', '#b8a8dc', '#7c6ca8', '#9886c4', '#7c84b4'], crack='#1e1240', kind='blocks', moss='#5c9a3c', turf=('#a8dc48', '#5a9632'), stair=('#c0aaec', '#8068b4'), sky=('#a4b0ff', '#8468bc', 1.0), sun=('#e8e0ff', 3.2), low='#180c50', back='#362a62'),
    buz=dict(c=['#a4d8fa', '#84c2f2', '#c4ecff', '#6cace8', '#94d0f8', '#b8e2ff'], crack='#2a68b8', kind='ice', turf=('#ffffff', '#d8e8fc'), stair=('#eef8ff', '#a8d0f2'), sky=('#c8e0ff', '#90b0ec', .9), sun=('#fff2dc', 2.9), low='#1c2c88', back='#3860a4'),
    seker=dict(c=['#ffc0dc', '#f0b468', '#8a4c2c', '#ffe0ee', '#f4c078', '#ff96c6'], crack='#7a3050', kind='cake', turf=('#fffaff', '#ffd8ee'), stair=('#ffe4f2', '#ff9ccc'), sky=('#ffe0f8', '#e8a8d8', .9), sun=('#fff0dc', 2.9), low='#6a1c60', back='#8c4470'))
def lum(h): return np.array(lin(h), 'f')

def region(D):
    """what is solid (as the game draws it), without the bridges"""
    P = [Polygon(p).buffer(0) for p in D['polys']]
    for x, y, r in D['stones']:
        q = lambda a, b, c: [((1 - t) ** 2 * a[0] + 2 * t * (1 - t) * b[0] + t * t * c[0], (1 - t) ** 2 * a[1] + 2 * t * (1 - t) * b[1] + t * t * c[1]) for t in np.linspace(0, 1, 9)]
        P.append(Polygon([(x - r, 1100), *q((x - r - 4, y + 30), (x - r, y + 4), (x - r * .3, y)), *q((x - r * .3, y), (x + r * .4, y - 3), (x + r * .9, y + 8)), (x + r + 4, y + 34), (x + r, 1100)]).buffer(0))
    back = unary_union(P); st = []
    for s in D['ST']:
        up = s['y1'] < s['y0']; n = s['n']
        for i in range(n): xa, xb = (s['x0'] + (s['x1'] - s['x0']) * (i + k) / n for k in (0, 1)); y = s['y0'] + (s['y1'] - s['y0']) * (i + 1 if up else i) / n; st.append((min(xa, xb), max(xa, xb), y))
    tun = [Polygon([(a, f), (a, t + 24), *[(a + 24 - 24 * math.cos(k), t + 24 - 24 * math.sin(k)) for k in np.linspace(0, tau / 4, 7)], *[(b - 24 + 24 * math.sin(k), t + 24 - 24 * math.cos(k)) for k in np.linspace(0, tau / 4, 7)], (b, t + 24), (b, f)]) for a, b, t, f in D['tunnels']]
    return unary_union([back] + [rect(a - 1, y, b + 1, y + 20) for a, b, y in st]).difference(unary_union(tun) if tun else Polygon()), back, st, tun
def raster(g, step):
    w, h = 2400 // step + 1, 1100 // step + 1; im = Image.new('L', (w, h)); d = __import__('PIL.ImageDraw', fromlist=['x']).Draw(im)
    for p in getattr(g, 'geoms', [g]):
        if p.geom_type != 'Polygon': continue
        d.polygon([(x / step, y / step) for x, y in p.exterior.coords], 1)
        for q in p.interiors: d.polygon([(x / step, y / step) for x, y in q.coords], 0)
    return np.array(im) > 0

# ---------------------------------------------------------------- rock
def nz(shape, s, seed, o=3):
    """soft noise, about 0 +- 1, s = size of the lumps in steps of 4 game units"""
    s = s * 4 / G; r = np.random.default_rng(seed); a = np.zeros(shape, 'f')
    for k in range(o): f = max(1, s / 2 ** k); g = r.standard_normal((int(shape[0] / f) + 4, int(shape[1] / f) + 4)); yy, xx = np.meshgrid(np.arange(shape[0]) / f + 1, np.arange(shape[1]) / f + 1, indexing='ij'); a += ndi.map_coordinates(g, [yy, xx], order=3).astype('f') / 1.8 ** k
    return a / 1.3
def cells(shape, sx, sy, seed, warp=.25):
    """stones (sx times sy steps of 4 game units): which one, distance to its edge (0..1) and the place inside it"""
    sx, sy = sx * 4 / G, sy * 4 / G
    from scipy.spatial import cKDTree
    r = np.random.default_rng(seed); H, W = shape; n = [(x + r.uniform(-.42, .42) + (.5 if j % 2 else 0), j + r.uniform(-.38, .38)) for j in range(-1, int(H / sy) + 3) for x in range(-1, int(W / sx) + 3)]; n = np.array(n); yy, xx = np.meshgrid(np.arange(H), np.arange(W), indexing='ij')
    q = np.stack([(xx + nz(shape, 14, seed + 1) * sx * warp * .5) / sx, (yy + nz(shape, 14, seed + 2) * sy * warp * .5) / sy], -1).reshape(-1, 2); d, i = cKDTree(n).query(q, k=2); d1, d2 = d[:, 0], d[:, 1]; e = (d2 ** 2 - d1 ** 2) / (2 * np.linalg.norm(n[i[:, 0]] - n[i[:, 1]], axis=1) + 1e-6)
    return i[:, 0].reshape(shape), np.clip(e / .5, 0, 1).reshape(shape).astype('f'), (q - n[i[:, 0]]).reshape(*shape, 2).astype('f'), len(n)
sm = lambda a, b, v: (lambda t: t * t * (3 - 2 * t))(np.clip((v - a) / (b - a), 0, 1))
def face(mask, kind, sk, seed):
    """depth and colour of the rock at every vertex"""
    H, W = mask.shape; C = np.stack([lum(c) for c in sk['c']]); r = np.random.default_rng(seed); yy = np.arange(H)[:, None] * G * np.ones((1, W)); xx = np.arange(W)[None] * G * np.ones((H, 1)); big = nz((H, W), 40, seed + 5); fine = nz((H, W), 5, seed + 6, 2)
    if kind == 'strata':
        v = yy + big * 13; edges = np.cumsum(r.uniform(20, 58, 60)) - 60; k = np.clip(np.searchsorted(edges, v.ravel()).reshape(H, W), 1, 59); lo, hi = edges[k - 1], edges[k]; t = (v - lo) / (hi - lo); idx, e, q, n = cells((H, W), 26, 12, seed); tx, ty = r.uniform(-.3, .3, (2, n)); dl = r.uniform(-.12, .16, 61)[k]; dc = r.uniform(-.09, .1, n)[idx]
        prof = np.minimum(sm(0, .16, t), sm(1, .7, t)); z = dl * prof + .13 * prof + (dc + .09 * sm(0, .16, e)) + (tx[idx] * q[..., 0] + ty[idx] * q[..., 1]) * sm(0, .3, e) + fine * .006; ci = r.integers(0, 6, 61)[k]; col = C[ci] * (1 + .1 * nz((H, W), 9, seed + 9)[..., None]) * r.uniform(.88, 1.12, n)[idx][..., None]; gap = np.maximum(1 - sm(0, .15, e), .75 * (1 - sm(0, .12, t)))
    elif kind == 'blocks':
        rh = 36; row = (yy // rh).astype(int); off = r.uniform(0, 60, 200)[row]; bw = r.uniform(58, 84, 200)[row]; cx = (xx + off) / bw; col_ = np.floor(cx).astype(int); u = (cx - col_) * bw; v = yy - row * rh; e = np.minimum(np.minimum(u, bw - u), np.minimum(v, rh - v)) + nz((H, W), 6, seed + 4) * 1.6; idx = (row * 71 + col_) % 997
        rb, eb, q, n = cells((H, W), 21, 16, seed); tx, ty = r.uniform(-.42, .42, (2, n)); low = sm(-.15, .35, big + (yy - 640) / 260)                                      # masonry above, grown rock below
        z1 = r.uniform(-.1, .12, 997)[idx] + .15 * sm(0, 7, e) + fine * .007; z2 = r.uniform(-.1, .16, n)[rb] + .18 * sm(0, .3, eb) + (tx[rb] * q[..., 0] + ty[rb] * q[..., 1]) * sm(0, .3, eb) + fine * .008; z = z1 * (1 - low) + z2 * low; c1 = C[r.integers(0, 6, 997)[idx]] * r.uniform(.86, 1.14, 997)[idx][..., None]; c2 = C[r.integers(0, 6, n)[rb]] * r.uniform(.8, 1.05, n)[rb][..., None]; col = c1 * (1 - low[..., None]) + c2 * low[..., None]
        gap = (1 - sm(1, 6, e)) * (1 - low) + (1 - sm(0, .17, eb)) * low; col = col * (1 + .09 * nz((H, W), 7, seed + 9)[..., None]); mo = sm(.15, .8, nz((H, W), 16, seed + 11) + gap * .7 - .5)[..., None] * .75; col = col * (1 - mo) + lum(sk['moss']) * (.75 + .3 * nz((H, W), 3, seed + 12, 1)[..., None]).clip(.4, 1.3) * mo; z = z + mo[..., 0] * .05
    elif kind == 'ice':
        idx, e, q, n = cells((H, W), 19, 46, seed, .2); tx, ty = r.uniform(-.42, .42, (2, n)); z = tx[idx] * q[..., 0] + ty[idx] * q[..., 1] + r.uniform(-.05, .16, n)[idx] + .05 * sm(0, .1, e); i2, e2, q2, n2 = cells((H, W), 9, 11, seed + 50, .1); z = z + r.uniform(-.09, .09, n2)[i2] * q2[..., 0] + r.uniform(-.09, .09, n2)[i2] * q2[..., 1]; col = C[r.integers(0, 6, n)[idx]] * r.uniform(.9, 1.1, n2)[i2][..., None]; gap = (1 - sm(0, .1, e)) * .6; w = sm(.5, 1.2, nz((H, W), 22, seed + 3))[..., None] * .4; col = col * (1 - w) + lum('#f4fbff') * w
    else:                                                                            # cake: sponge, cream, chocolate; cherries and sprinkles pressed in
        v = yy + 5 * np.sin(xx / 60 + seed) + big * 4; hs = [52, 17, 44, 13, 56, 17]; tot = sum(hs); w = v % tot; ed = np.cumsum([0] + hs); k = np.clip(np.searchsorted(ed, w.ravel(), 'right').reshape(H, W) - 1, 0, 5); t = (w - ed[k]) / np.array(hs)[k]; cream = np.isin(k, (1, 3, 5)); cc = np.stack([lum(c) for c in ('#f6c27c', '#fff2f8', '#8c4c2c', '#ffd0e6', '#ffa8d0', '#fff2f8')]); round_ = np.sqrt(np.clip(1 - (2 * t - 1) ** 2, 0, 1)); pores = sm(1.0, 1.7, nz((H, W), 3.2, seed + 8, 1))
        z = np.where(cream, .16 + .17 * round_ + .03 * np.sin(xx / 7), .04 + .05 * round_ - pores * .1 + fine * .015); col = cc[k] * np.where(cream, 1, 1 + .1 * nz((H, W), 6, seed + 9) - pores * .35)[..., None]; gap = np.where(cream, 0, .3 * (1 - sm(0, .12, np.minimum(t, 1 - t))))
    col, z, gap = ndi.gaussian_filter(col, (.8, .8, 0)), ndi.gaussian_filter(z, .8), ndi.gaussian_filter(gap, .8)
    col = col * (1 - gap[..., None] * .8) + lum(sk['crack']) * gap[..., None] * .8; return z - gap * .1, col.clip(0, 1.2)
def rockmat(name, rough, spec, bump):
    m = bpy.data.materials.new(name); m.use_nodes = True; k = kit.N(m); k.n.clear(); c = k.add('Attribute', attribute_name='Col').outputs['Color']; pos = k.add('NewGeometry').outputs['Position']; f = k.add('TexNoise', {'Vector': pos, 'Scale': 4.5, 'Detail': 9, 'Roughness': .6}).outputs[0]; v = k.add('CombineColor', {i: k.add('MapRange', {0: f, 1: .25, 2: .75, 3: .84, 4: 1.15}).outputs[0] for i in range(3)}).outputs[0]
    b = k.add('BsdfPrincipled', {'Base Color': k.mix(1.0, c, v, 'MULTIPLY'), 'Roughness': rough, 'Specular IOR Level': spec}); k.l.new(k.add('Bump', {'Height': f, 'Strength': bump, 'Distance': .06}).outputs[0], b.inputs['Normal']); k.l.new(b.outputs[0], k.add('OutputMaterial').inputs[0]); kit.MATS[name] = m
def wall(mask, z, col, z0, group):
    """the relief as one mesh"""
    H, W = mask.shape; q = mask[:-1, :-1] & mask[1:, :-1] & mask[:-1, 1:] & mask[1:, 1:]; j, i = np.nonzero(q); f = np.stack([j * W + i, (j + 1) * W + i, (j + 1) * W + i + 1, j * W + i + 1], -1); used, inv = np.unique(f, return_inverse=True); J, I_ = used // W, used % W
    co = np.stack([I_ * G / K, -(z.ravel()[used] + z0), -J * G / K * KY], -1).astype('f'); me = bpy.data.meshes.new(group); me.vertices.add(len(co)); me.vertices.foreach_set('co', co.ravel()); n = len(f); me.loops.add(n * 4); me.loops.foreach_set('vertex_index', inv.reshape(-1).astype('i')); me.polygons.add(n); me.polygons.foreach_set('loop_start', np.arange(n) * 4); me.polygons.foreach_set('loop_total', np.full(n, 4)); me.update()
    a = me.attributes.new('Col', 'FLOAT_COLOR', 'POINT'); a.data.foreach_set('color', np.concatenate([col.reshape(-1, 3)[used], np.ones((len(used), 1))], 1).astype('f').ravel()); me.shade_smooth(); me.materials.append(kit.MATS['face']); o = bpy.data.objects.new(group, me); kit.sc.collection.objects.link(o); kit.PARTS.setdefault(group, []).append(o); return o
def solid(g, z0, mt, group):
    """the exact outline: a flat front (under the relief) and the tops, sides, roofs and floors behind it"""
    for p in getattr(g, 'geoms', [g]):
        if p.geom_type != 'Polygon' or p.area < 30: continue
        p = orient(p); c = bpy.data.curves.new(group, 'CURVE'); c.dimensions = '2D'; c.fill_mode = 'FRONT'
        for r in [p.exterior, *p.interiors]:
            q = list(r.simplify(.2).coords)[:-1]; s = c.splines.new('POLY'); s.points.add(len(q) - 1); s.use_cyclic_u = True
            for a, (x, y) in zip(s.points, q): a.co = (X(x), Y(y), 0, 1)
            bm = bmesh.new(); v = [[bm.verts.new((X(x), Y(y), z)) for x, y in q] for z in (0, z0)]
            for i in range(len(q)): k = (i + 1) % len(q); bm.faces.new((v[0][i], v[0][k], v[1][k], v[1][i]))
            put(bm, M(), mt, group, smooth=False)
        o = bpy.data.objects.new(group, c); o.rotation_euler = (tau / 4, 0, 0); c.materials.append(kit.MATS[mt]); kit.sc.collection.objects.link(o); kit.PARTS.setdefault(group, []).append(o)

# ---------------------------------------------------------------- what grows and lies on the tops
def tops(D, m1, st):
    """open ground: runs of (x, y), found the way the game does it"""
    skip = np.zeros(2401, bool); ok = lambda a, b: slice(max(0, int(a)), max(0, int(b)) + 1)
    for s in D['ST']: skip[ok(min(s['x0'], s['x1']) - 1, max(s['x0'], s['x1']) + 1)] = 1
    for b in D['bridges']: skip[ok(b[0] + 4, b[1] - 4)] = 1
    runs, live = [], []
    for x in range(0, 2401, 4):
        ys = []
        if not skip[x]:
            c = m1[:, x]; e = np.nonzero(c[1:] & ~c[:-1])[0] + 1; e = [0] * bool(c[0]) + list(e); ys = [y for y in e if y > 2 and y < 1090 and not c[max(0, y - 130):max(0, y - 13)].any()]
        nl = []
        for y in ys:
            r = next((r for r in live if abs(r[-1][1] - y) < 18), None)
            if r: r.append((x, y)); live.remove(r)
            else: r = [(x, y)]; runs.append(r)
            nl.append(r)
        live = nl
    return [r for r in runs if len(r) > 2]
def turf(run, sk, kind):
    soft = kind in ('ice', 'cake'); x0, x1 = run[0][0], run[-1][0]; n = max(3, int((x1 - x0) / 3)); xs = np.linspace(x0 - 3, x1 + 3, n + 1); ys = ndi.gaussian_filter1d(np.interp(xs, *zip(*run)), 2); rr = np.random.default_rng(int(x0)); d = np.zeros(n + 1); p = xs[0]
    while p < xs[-1]: w = rr.uniform(16, 34) if kind == 'cake' else rr.uniform(9, 24) if soft else rr.uniform(7, 15); a = rr.uniform(.2, .75) if kind == 'cake' else rr.uniform(.22, .5) if soft else rr.uniform(.24, .46); t = (xs - p) / w; d = np.maximum(d, np.where((t >= 0) & (t <= 1), a * np.sqrt(np.clip(1 - (2 * t - 1) ** 2, 0, 1)), 0)); p += w * .86
    d = np.maximum(d, .16); f = .16 if soft else .07; rows = []; lump = np.interp(xs, np.linspace(xs[0], xs[-1], max(2, n // 9)), rr.uniform(-.02, .09 if soft else .03, max(2, n // 9)))
    for z, h, k in ((-1.3, .0, 0), (-1.2, f, 0), (-.5, f + .03, 0), (.1, f + .03, 0), (.32, f - .03, 0), (.43, f - .12, .05), (.46, .0, .45), (.44, .02, .8), (.36, .02, 1), (.1, .06, 1)): rows.append([(X(x), Y(y) + h + l * (k == 0) - dd * k, z) for x, y, l, dd in zip(xs, ys, lump, d)])
    props.sheet(M(), rows, 'turf')
    if soft: return
    bm = bmesh.new()                                                                 # blades: a standing row behind and in front, and some that hang over the edge
    for x in np.arange(x0, x1, 1.7):
        y = Y(np.interp(x, xs, ys)) + f
        for z, up in ((rr.uniform(-1.1, -.2), 1), (rr.uniform(.1, .4), 1), (.44, 0)):
            h, w = rr.uniform(.13, .32), rr.uniform(.025, .05); q = X(x + rr.uniform(-2, 2)); lean = rr.uniform(-.14, .14)
            if not up: h = -h * 1.5
            v = [bm.verts.new(c) for c in ((q - w, y - .03 - .08 * (not up), z), (q + w, y - .03 - .08 * (not up), z), (q + w * .6 + lean * .4, y + h * .55, z + .05), (q - w * .6 + lean * .4, y + h * .55, z + .05), (q + lean, y + h, z + .03))]; bm.faces.new(v[:4]); bm.faces.new([v[3], v[2], v[4]])
    put(bm, M(), 'blade', props.GR[0], sharp=1.5)
def stairs(st):
    for a, b, y in st: w = X(b - a); B(M(X((a + b) / 2), Y(y) - .26 * KY + .025, -.45), 0, 0, 0, w + .05, .52 * KY, 1.72, ('step', 'step2')[int(y / 12) % 2], .035); B(M(X((a + b) / 2), Y(y), 0), 0, -.045, .43, w + .09, .1, .1, 'step', .03)
def gems(m, c, s=1):
    """a fan of cut stones that grows out of the wall"""
    for a, h, r in ((-.95, .5, .13), (-.42, .78, .16), (.12, .95, .19), (.62, .7, .15), (1.1, .45, .12)): L(m @ M(a * .16 * s, -.2 * s, 0, .32, 0, -a, s), 0, 0, 0, [(r * .75, 0), (r, h * .68), (0, h)], c, 6, ry=U(0, 1), cap=False)
    [S(m, x * s, -.22 * s, .08, .17 * s, .13 * s, .14 * s, 'body', sub=2, wob=.25) for x in (-.22, .02, .25)]
def inlays(id, d, depth, runs):
    """things that sit in the rock or hang from it, away from edges and tunnels"""
    rr = np.random.default_rng(3); pts = []
    for _ in range(4000):
        x, y = rr.uniform(20, 2380), rr.uniform(200, 900)
        if d[int(y / G), int(x / G)] * K > 44 and all(math.hypot(x - a, (y - b) * 1.3) > 135 for a, b in pts): pts.append((x, y))
    for i, (x, y) in enumerate(pts):
        j, l = int(y / G), int(x / G); h0 = float(np.percentile(depth[j - 4:j + 5, l - 4:l + 5], 70)); m = M(X(x), Y(y), h0, 0, 0, U(-.25, .25)); k = i % 4
        if id in ('kanyon', 'col'):
            if k in (0, 2): c = ('crystal', 'violet', 'gem')[i % 3]; gems(m, c)
            elif i % 8 == 1: T(m, [(math.cos(a) * (.09 + a * .036), math.sin(a) * (.09 + a * .036), .05 + .06 * math.sin(a * 9)) for a in np.linspace(0, 13, 90)], .06, 'fossil', 7, lambda u: .5 + .9 * u)      # a fossil shell
            elif i % 8 == 3: [T(m @ M(0, 0, 0, 0, 0, q), [(-.42, 0, .05), (.42, 0,   .05)], .06, 'fossil', 7) or [S(m @ M(0, 0, 0, 0, 0, q), e * .45, f * .06, .05, .085, .08, .08, 'fossil') for e in (-1, 1) for f in (-1, 1)] for q in (.6, -.6)]
        elif id == 'orman':
            if k == 0: B(m, 0, 0, .04, 1.35, 1.35, .3, 'step2', .08, wob=.02); T(m, [(math.cos(a) * a * .062, math.sin(a) * a * .062, .22) for a in np.linspace(.8, 8.4, 50)], .07, 'step', 7)
            else: [props.lf(m, U(-.1, .1), U(-.1, .1), .12, a / 7 * tau + U(-.3, .3), U(.4, .75), .13, ('leaf', 'leaf2', 'leaf3')[a % 3], U(.7, 1.2)) for a in range(7)]
        elif id == 'gece':
            m = M(X(x), Y(y), h0 + .06)
            if k in (0, 2) and y < 700: h = .95; B(m, 0, h / 2, 0, .62, h, .3, 'win', .02); L(m @ M(0, h, 0, tau / 4), 0, -.15, 0, [(.31, 0), (.31, .3), (0, .3)], 'win', 24); T(m, [(-.36, 0, .14), (-.36, h, .14), *[(-.36 * math.cos(a), h + .36 * math.sin(a), .14) for a in np.linspace(.2, 2.94, 10)], (.36, h, .14), (.36, 0, .14)], .085, 'step', 7); B(m, 0, -.04, .1, 1.0, .16, .5, 'step', .04); T(m, [(0, 0, .17), (0, h + .3, .17)], .028, 'dark', 5); T(m, [(-.3, h * .55, .17), (.3, h * .55, .17)], .028, 'dark', 5); lamp(X(x), Y(y) + .6, 1.0, '#ffb050', 7, .25)
            else: gems(m, ('violet', 'crystal')[i % 2])
        elif id == 'buz':
            gems(m, 'crystal', 1.25) if k < 2 else None
        elif k == 0: S(m, 0, 0, .1, .34, .34, .3, 'red', sub=4); T(m, curve([(0, .3, .15), (.1, .6, .2), (.3, .75, .15)]), .03, 'green', 6)
        elif k == 1: S(m, 0, 0, .08, .4, .4, .24, ('teal', 'lilac', 'yellow')[i % 3], sub=4); T(m, [(math.cos(a) * a * .036, math.sin(a) * a * .036, .33 - a * .012) for a in np.linspace(.4, 9, 50)], .045, 'cream', 6)
        elif k == 2: [S(m, U(-.4, .4), U(-.3, .3), .08, .13, .13, .1, c, sub=3) for c in ('red', 'yellow', 'green', 'blue', 'orange', 'purple')]
        else: plate(m @ M(0, 0, .1), [(a * .42, b * .42) for a, b in star(1, .55)], .2, 'yellow', props.GR[0], .05)
    for r in runs:                                                                   # what hangs down over the rims
        for x, y in r[2:-2:7]:
            if id == 'orman' and rr.random() < .42: q = U(.8, 2.4); x_, y_ = X(x), Y(y) - .1; props.ivy(M(), [(x_, y_, .5), (x_ + U(-.1, .1), y_ - q * .5, .52), (x_ + U(-.2, .2), y_ - q, .5)], s=.15)
            if id == 'buz' and rr.random() < .8: h = U(.35, 1.0); L(M(X(x), Y(y) - .22, .36, math.pi), 0, 0, 0, [(.1, 0), (.07, h * .5), (0, h)], 'icicle', 8)
            if id == 'gece' and rr.random() < .22: q = U(.6, 1.6); x_, y_ = X(x), Y(y) - .1; props.ivy(M(), [(x_, y_, .5), (x_ + U(-.1, .1), y_ - q * .5, .52), (x_ + U(-.2, .2), y_ - q, .5)], s=.14)
def bridge(b, cold):
    x0, x1, y0, y1, sag = b[:5]; by = lambda x: y0 + (y1 - y0) * (x - x0) / (x1 - x0) + sag * math.sin(math.pi * (x - x0) / (x1 - x0)); top = lambda x: by(x) - 34 + 6 * math.sin(math.pi * (x - x0) / (x1 - x0)); n = round((x1 - x0) / 14); w = (x1 - x0) / n
    for i in range(n): x = x0 + w * (i + .5); a = -math.atan2(Y(by(x + 3)) * -1 + Y(by(x - 3)), X(6)); B(M(X(x), Y(by(x) + 5), -.4 + U(-.04, .04), 0, U(-.03, .03), a + U(-.02, .02)), 0, 0, 0, X(w) * .92, .25, 1.55 + U(-.08, .12), ('plank', 'wood', 'wood2', 'wood3')[R.randrange(4)], .035)
    for z in (-1.12, .32):
        P = [(X(x), Y(top(x)), z) for x in np.linspace(x0, x1, 30)]; T(M(), P, .055, 'rope', 7); T(M(), [(X(x), Y(by(x) + 11), z) for x in np.linspace(x0, x1, 30)], .05, 'rope', 6); [T(M(), [(X(x), Y(top(x)), z), (X(x), Y(by(x) + 9), z)], .03, 'rope', 5) for x in np.arange(x0 + 16, x1, 30)]
        for x in (x0 + 5, x1 - 5): m = M(X(x), Y(by(x)), z); B(m, 0, .5, 0, .24, 1.25, .24, 'wood2', .04); B(m, 0, 1.15, 0, .33, .1, .33, 'wood3', .03); ring(m, 0, .86, 0, .15, .05, 'rope')
def fence(x0, x1, y):
    for x in np.arange(x0, x1 + 1, 22): m = M(X(x), Y(y), .2); B(m, 0, .4, 0, .17, .84, .15, 'wood', .04); B(m, 0, .83, 0, .21, .06, .19, 'wood3', .02)
    for h in (.33, .64): B(M(X((x0 + x1) / 2), Y(y) + h, .3, 0, 0, U(-.02, .02)), 0, 0, 0, X(x1 - x0) + .35, .13, .07, 'wood3', .03)
def mine(x0, x1, t, f):
    c = X((x0 + x1) / 2); w = X(x1 - x0); [B(M(X(x), Y(f) + .05, -.55), 0, 0, 0, .24, .1, 1.1, 'wood2', .02) for x in np.arange(x0, x1 + 1, 18)]; [B(M(c, Y(f) + .13, z), 0, 0, 0, w, .08, .07, 'iron', .02) for z in (-.85, -.25)]
    for x in np.arange(x0, x1 + 1, 150):
        for z in (.12, -1.25): B(M(X(x), 0, z), 0, (Y(t) + Y(f)) / 2, 0, .3, Y(t) - Y(f), .26, 'wood', .05)
        [B(M(X(x) + q * .34, Y(t) - .62, .12, 0, 0, q * .8), 0, 0, 0, .14, .75, .16, 'wood3', .03) for q in (-1, 1)]
    B(M(c, Y(t) - .15, .16), 0, 0, 0, w + .4, .32, .3, 'wood3', .06); B(M(c, Y(t) - .15, -1.25), 0, 0, 0, w + .4, .3, .3, 'wood2', .06)
    for x in np.arange(x0 + 75, x1, 150): T(M(), [(X(x), Y(t) - .3, .1), (X(x), Y(t + 30) + .2, .1)], .025, 'iron', 5); lantern(M(X(x), Y(t + 30) - .22, .1), 0, 0, 0, .72, 0)
NAME = dict(k_tank='tank', d_cactus='cactus', k_skull='skull', k_cart='cart', k_lamp='klamp', k_hay='hay', k_wheel='wheel', k_board='board', k_sign='sign', k_mill='mill', j_palm='palm', j_bush='bush', j_torch='torch', j_tiki='tiki', j_parrot='parrot', i_hut='cabin', i_tree='pine', i_flag='flag', i_ice='ice', i_man='snowman', s_tent='tent', s_palm='palm', s_camel='camel', s_cact='scact', s_jars='jars', s_fire='sfire', s_sun='sun', s_rugs='rugs', s_pil='pillar', d_crate='crate',
            c_hut='chut', c_lol='lolly', c_cane='cane', c_tree='ctree', c_maca='maca', c_ice='cone', c_bear='bear', c_cup='cup', c_choc='choc', n_tower='tower', n_pump='pump', n_garg='garg', n_tree='ntree', n_bat='bat', n_gate='gate', n_cand='cand', n_ghost='ghost', n_pot='pot', d_crane='crane')

def shoot(group, out, spp):
    for g, L_ in kit.PARTS.items(): [setattr(o, 'hide_render', g not in group) for o in L_]
    c = bpy.data.cameras.new('c'); c.type = 'ORTHO'; c.ortho_scale = 60; c.clip_end = 200; o = bpy.data.objects.new('c', c); kit.sc.collection.objects.link(o); e = Vector((0, SN, CS)); o.location = TO @ (Vector((30, Y(550), 0)) + e * 60); o.rotation_euler = (TO @ e).to_track_quat('Z', 'Y').to_euler(); kit.sc.camera = o
    r = kit.sc.render; r.resolution_x = round(2400 * Q); r.resolution_y = round(1100 * Q); r.film_transparent = True; r.image_settings.file_format = 'OPEN_EXR'; r.image_settings.color_mode = 'RGBA'; cy = kit.sc.cycles; cy.samples = spp; cy.use_adaptive_sampling = True; cy.adaptive_threshold = .04; cy.use_denoising = True; r.filepath = out; bpy.ops.render.render(write_still=True)
    i = bpy.data.images.load(out); i.colorspace_settings.name = 'Non-Color'; a = kit._px(i).copy(); bpy.data.images.remove(i); return a
def grade(a, sk, exp, edge=0):
    """lower land sinks into the colour of the depths"""
    al = np.clip(a[..., 3:], 0, 1); c = a[..., :3] / np.maximum(al, .02); t = np.linspace(0, 1, a.shape[0])[:, None, None]; k = np.clip((t - .42) / .58, 0, 1) ** 1.2 * .5; c = c * (1 - k) + (c.mean(-1, keepdims=True) * .55 + .015) * lum(sk['low']) * 2.6 * k; return np.concatenate([film(c.astype('f'), exp), (al * 255 + .5).astype('u1')], -1)

def build(id):
    D, sk = LAY[id], SKIN[id]; kind = sk['kind']; kit.start(); props.SIZE.clear(); random.seed(5); R.seed(5); cold = id == 'buz'; props.paints(.9 if cold else 0); reg, back, st, tun = region(D); seed = sum(map(ord, id)); st += [(2400 - b, 2400 - a, y) for a, b, y in st if id == 'gece' and b < 700]; D['ST'] += [dict(s, x0=2400 - s['x0'], x1=2400 - s['x1']) for s in D['ST'] if id == 'gece' and s['x1'] < 700]
    rockmat('face', .22 if kind == 'ice' else .35 if kind == 'cake' else .8, .7 if kind == 'ice' else .3, .07 if kind == 'ice' else .3 if kind == 'cake' else .45); a, b = sk['turf']
    mat('body', sk['c'][0], sk['c'][1], 'stone'); mat('step', sk['stair'][0], sk['stair'][1], 'stone', scale=.6, snow=.5 if cold else 0); mat('step2', *[('#%02x%02x%02x' % tuple(int(int(h[i:i + 2], 16) * .9) for i in (1, 3, 5))) for h in sk['stair']], 'stone', scale=.6, snow=.5 if cold else 0); mat('turf', a, b, 'snow' if cold else 'plain', rough=.35 if kind == 'cake' else .8, spec=.5 if kind == 'cake' else .2, sub=.15 if kind in ('ice', 'cake') else 0); mat('blade', a, b, sub=.1)
    props.GR[0] = 'land'; m = raster(reg, G); d = ndi.distance_transform_edt(np.pad(m, ((8, 0), (0, 0)))[...])[8:] * G / K; z, col = face(m, kind, sk, seed); fade = sm(0, .55, d); depth = .02 + .34 * (1 - np.exp(-d / .45)) + ((z + .05) * 1.25 + (0 if kind == 'cake' else .1 * nz(m.shape, 26, seed + 30))) * fade; wall(m, depth, col, 0, 'land'); solid(reg, -1.35, 'body', 'land'); stairs(st); m1 = raster(reg, 1)
    mat('fossil', '#e8c490', '#c89a62', 'stone'); mat('gem', '#ff5a7a', '#d81f58', glow=.35, rough=.15, spec=.7); mat('win', '#ffc864', '#ff9c34', glow=1.15); mat('icicle', '#d4f0ff', '#8cc8f4', 'ice', rough=.12, spec=.7); runs = tops(D, m1, st); inlays(id, d, depth, runs)
    for r in runs: turf(r, sk, kind)
    [bridge(b, cold) for b in D['bridges']]; [fence(*f) for f in D['fences']]; [mine(*q) for q in D['mines']]
    for q in D['decor']: k, x, y, w, fl = (*q, False)[:5]; fit(getattr(props, NAME[k]), X(x), Y(y) + .03, -.35 + .1 * (hash((x, y)) % 3 - 1), X(w), X(w * RAT[k]) * KY, fl)
    if D['crane']: x, y, w = D['crane']; fit(props.crane, X(x), Y(y), -.5, X(w), X(w * RAT['d_crane']) * KY)
    lamps = [(x, t + 30) for a, b, t, f in D['mines'] for x in np.arange(a + 75, b, 150)] + [tuple(l) for l in D.get('lamps', [])]; warm = {'gece': '#b48cff', 'buz': '#7cd0ff', 'orman': '#ffb860'}.get(id, '#ffb060')
    for x, y in lamps:
        lamp(X(x), Y(y) - .1, .5, warm, 26, .2); lamp(X(x), Y(y) - .1, -.5, warm, 30, .2)
        if not D['mines']: T(M(), [(X(x), Y(y) + .75, -.5), (X(x), Y(y) + .3, -.5)], .025, 'iron', 5); lantern(M(X(x), Y(y) - .25, -.5), 0, 0, 0, .8, 0)
    mb = raster(back, G); d = ndi.distance_transform_edt(np.pad(mb, ((8, 0), (0, 0))))[8:] * G / K; z, col = face(mb, kind, sk, seed + 77); dk = lum(sk['back']); g = col.mean(-1, keepdims=True); wall(mb, .3 * (1 - np.exp(-d / .45)) + z * 1.3 * sm(0, .55, d), (col * .3 + g * dk * 1.5 + dk * .12), BACK, 'back')
    # the land catches light from the upper left; the wall behind only gets what is left
    sky(*sk['sky']); s = kit.sun((-.75, .95, .62), *sk['sun'], .1); a = shoot(('land',), OUT + f'/{id}_f.exr', round(10 + 16 * min(1, Q)))
    s.data.energy *= .3; bpy.context.scene.world.node_tree.nodes['Background'].inputs[1].default_value *= .62; w = shoot(('back',), OUT + f'/{id}_b.exr', round(8 + 10 * min(1, Q)))
    f, b = grade(a, sk, 1.05), grade(w, sk, 1.05); tm = raster(unary_union(tun), 1)[:1100, :2400] if tun else np.zeros((1100, 2400), bool)
    al = np.asarray(Image.fromarray(f[..., 3]).resize((600, 275), 2)).astype('f') / 255; sh = np.maximum(ndi.gaussian_filter(al, 3.2), .8 * ndi.gaussian_filter(ndi.shift(al, (3, 2)), 6)); up = lambda v: np.asarray(Image.fromarray((np.clip(v, 0, 1) * 255).astype('u1')).resize((b.shape[1], b.shape[0]), 3)).astype('f')[..., None] / 255
    # under the roof of a tunnel it is darker, and the land throws a soft shadow on the haze behind it
    if tun: e = ndi.distance_transform_edt(tm[::4, ::4]) / 10; b[..., :3] = b[..., :3] * (1 - .42 * up(np.where(tm[::4, ::4], 1 - np.clip(e, 0, 1), 0)))
    ab = b[..., 3:].astype('f') / 255; hz = up(sh * .42); ao = ab + hz * (1 - ab); b = np.concatenate([(b[..., :3] * ab + np.array([20, 6, 40]) * hz * (1 - ab)) / np.maximum(ao, .004), ao * 255], -1).clip(0, 255).astype('u1')
    Image.fromarray(f).save(OUT + f'/{id}_f.png', compress_level=1); Image.fromarray(b).save(OUT + f'/{id}_b.png', compress_level=1)
    if Q >= .9: json.dump({id + '_f': store(f, q=84), id + '_b': store(b, q=74)}, open(OUT + f'/{id}.json', 'w'))
for id in sys.argv[3:] or LAY: build(id)
