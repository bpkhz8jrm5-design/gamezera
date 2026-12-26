"""ZERA! PARTY: the kingdom island.   python tools/blender/arena/party.py out_dir [quality 0..1] [view|models|land|props]
The land and the place of every tree come from party_land.py / party_layout.json; nothing here moves a square or a house."""
import sys, os, json, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit; from kit import *; import party_land as PL; from party_land import D, WP, NM, land
OUT = sys.argv[1]; Q = float(sys.argv[2]) if len(sys.argv) > 2 else 1; ONLY = sys.argv[3] if len(sys.argv) > 3 else ''; os.makedirs(OUT, exist_ok=True); sc = start(); tau = math.tau; Y = lambda x, z: float(land(x, z))
W = 'world'; T = lambda m, p: tuple(m @ Vector(p))
def MT(name, *a, night=0, paint=0, **k): m = mat(name, *a, **k); m['glow'] = night; m['paint'] = paint; return m
MT('plaster', '#fff0d2', '#eed5a8', 'stone', scale=.6); MT('stone', '#f2e3c6', '#c9b28e', 'stone'); MT('stone2', '#d9c5a2', '#a8927a', 'stone'); MT('stone3', '#fff3dc', '#dcc8a6', 'stone'); MT('rock', '#b9b2c4', '#837c94', 'stone', scale=.6); MT('mossrock', '#aaa4b6', '#77708a', 'stone', scale=.6, snow=.55, snowc='#7cc04a'); MT('snowrock', '#b9b2c4', '#837c94', 'stone', scale=.6, snow=.7)
MT('wood', '#a5673a', '#6a3d20', 'wood'); MT('wood2', '#7b4a2a', '#4a2a18', 'wood'); MT('wood3', '#c98a50', '#8e5a30', 'wood'); MT('trunk', '#8d5f3e', '#5a3823', 'wood'); MT('bark', '#b98d5c', '#7f5836', 'wood', scale=2)
MT('gold', '#ffcf4a', '#e09a22', rough=.3, spec=.7); MT('dark', '#3a3c5c', '#25263c', rough=.5); MT('steel', '#aab6e0', '#7684b8', rough=.45); MT('water', '#7fdcf6', '#4cbfe8', rough=.2); MT('door', '#b9713a', '#7a4423', 'wood')
MT('pane', '#a8dcf6', '#7cc0ea', rough=.2, night=.95); MT('warm', '#ffdf94', '#ffbe55', glow=.35, night=1); MT('lampglass', '#ffe9a8', '#ffc862', glow=.8, night=1)
for n, a, b in (('red', '#e8584a', '#b83830'), ('blue', '#4f8ff0', '#2c5fc0'), ('orange', '#ffa43f', '#dd7524'), ('purple', '#9a63ee', '#6a3bc0'), ('pinkr', '#f25a96', '#c0336e')): MT('r_' + n, a, b, 'stone', scale=.8, rough=.6)
for n, a, b in (('white', '#fff6e4', '#ecd9ba'), ('pink', '#ff6faf', '#e04688'), ('violet', '#a06cf2', '#7a45d0'), ('crim', '#e0344a', '#b01e38'), ('aqua', '#3fc6e6', '#1f9cc4'), ('sun', '#ffd640', '#f2ae20'), ('sail', '#ff7f86', '#e2505e')): MT('c_' + n, a, b, 'cloth')
def leaf(name, light, mid, deep, scale=1, paint=1):
    """foliage: many small leaves drawn as cells, light above and deep between them"""
    m = MT(name, mid, deep, paint=paint); k = N(m); k.n.clear(); geo = k.add('NewGeometry'); pos = geo.outputs['Position']; up = k.add('SeparateXYZ', {0: geo.outputs['Normal']}).outputs[2]
    w = k.add('VectorMath', {0: pos, 1: k.add('VectorMath', {0: k.add('TexNoise', {'Vector': pos, 'Scale': 5 * scale, 'Detail': 2}).outputs[1], 'Scale': .22 / scale}, operation='SCALE').outputs[0]}, operation='ADD').outputs[0]
    v = k.add('TexVoronoi', {'Vector': w, 'Scale': 6.5 * scale}); d = v.outputs['Distance']; rnd = k.add('SeparateXYZ', {0: v.outputs['Color']}).outputs[0]; big = k.add('TexNoise', {'Vector': pos, 'Scale': 1.6 * scale, 'Detail': 2}).outputs[0]
    col = k.mix(k.ramp(k.math('ADD', k.math('MULTIPLY', rnd, .75), k.math('MULTIPLY', big, .6)), .35, .95), lin(mid), lin(light)); col = k.mix(k.ramp(d, .32, .62), col, lin(deep)); col = k.mix(k.ramp(up, .35, -.6), col, lin(deep))
    h = k.math('SUBTRACT', 1, d); n = k.add('Bump', {'Height': h, 'Strength': .9, 'Distance': .16 / scale}).outputs[0]
    b = k.add('BsdfPrincipled', {'Base Color': col, 'Roughness': .7, 'Specular IOR Level': .2, 'Normal': n}); k.l.new(b.outputs[0], k.add('OutputMaterial').inputs[0]); return m
leaf('l_tree', '#b4ec5c', '#6fc644', '#2f7f3a'); leaf('l_tree2', '#d4ee62', '#92cf42', '#478a34'); leaf('l_cherry', '#ffe0ee', '#ffa3cc', '#d85c9c'); leaf('l_cherry2', '#ffd0e6', '#ff8dc0', '#c84a92'); leaf('l_pine', '#7ed68a', '#2f9c62', '#115a45', 1.5); leaf('l_bush', '#a8e458', '#5cb844', '#2a7436', 1.4)
MT('frond', '#8fe05c', '#3fa845', 'wood', scale=.6, paint=1); MT('petal', '#ffffff', '#f0e4e4', paint=1); PT = N(MATS['petal']); _b = [n for n in PT.n if n.type == 'BSDF_PRINCIPLED'][0]; PT.l.new(PT.mix(1, _b.inputs['Base Color'].links[0].from_socket, PT.add('ObjectInfo').outputs['Color'], 'MULTIPLY'), _b.inputs['Base Color']); MT('stem', '#6fc04a', '#3f8a38'); MT('grass', '#86c94e', '#55a43c', paint=.5)

# ---------------------------------------------------------------- the land, seen from above
def ground_mesh():
    s = .4 if Q > .5 else .6; xs, zs = np.arange(-58, 58.01, s), np.arange(-40, 36.01, s); X, Z = np.meshgrid(xs, zs); H = land(X, Z); n, m = len(xs), len(zs); v = [TO @ Vector(p) for p in zip(X.ravel(), H.ravel(), Z.ravel())]; f = [(j * n + i, (j + 1) * n + i, (j + 1) * n + i + 1, j * n + i + 1) for j in range(m - 1) for i in range(n - 1)]
    me = bpy.data.meshes.new('land'); me.from_pydata(v, [], f); me.shade_smooth(); o = bpy.data.objects.new('land', me); sc.collection.objects.link(o); x, z = X.ravel(), Z.ravel()
    pk = np.min([np.hypot(x - u, z - w) / q for u, w, h, q in D['peak']], axis=0)
    for name, a in (('road', PL.road(x, z)), ('shore', PL.inland(x, z)), ('river', PL.river(x, z)), ('peak', pk), ('high', H.ravel())): t = me.attributes.new(name, 'FLOAT', 'POINT'); t.data.foreach_set('value', a.astype('f'))
    g = bpy.data.materials.new('land'); g.use_nodes = True; k = N(g); k.n.clear(); A = lambda n: k.add('Attribute', attribute_name=n).outputs['Fac']; geo = k.add('NewGeometry'); P = geo.outputs['Position']; up = k.add('SeparateXYZ', {0: geo.outputs['Normal']}).outputs[2]
    ns = lambda sc_, d=4, r=.55: k.add('TexNoise', {'Vector': P, 'Scale': sc_, 'Detail': d, 'Roughness': r}).outputs[0]; wob = lambda a, b, sc_=.9: k.math('ADD', a, k.math('MULTIPLY', k.math('SUBTRACT', ns(sc_, 5), .5), b)); C = lambda h: lin(h)
    n1, n2, n3 = ns(.12, 3), ns(.55, 4), ns(7, 5, .7); gr = k.mix(k.ramp(n1, .36, .64), C('#4fa83c'), C('#86cc48')); gr = k.mix(k.math('MULTIPLY', k.ramp(n2, .5, .72), .7), gr, C('#a9d957')); gr = k.mix(k.math('MULTIPLY', k.ramp(n3, .52, .7), .45), gr, C('#3a8d36'))
    vo = k.add('TexVoronoi', {'Vector': P, 'Scale': 2.6, 'Randomness': .9}); ed = k.add('TexVoronoi', {'Vector': P, 'Scale': 2.6, 'Randomness': .9}, feature='DISTANCE_TO_EDGE').outputs[0]; rc = k.add('SeparateXYZ', {0: vo.outputs['Color']}).outputs[0]
    dirt = k.mix(k.ramp(ns(1.5), .35, .65), C('#d8a868'), C('#eac68a')); slab = k.mix(rc, C('#f4deb0'), C('#dcbc8c')); path = k.mix(k.ramp(ed, .02, .07), C('#b98a54'), slab); path = k.mix(k.ramp(wob(A('road'), 1.8), 1.75, 1.35), dirt, path)   # flagstones in the middle, earth at the edge
    sand = k.mix(k.ramp(ns(.7), .35, .65), C('#fbe3aa'), C('#eecb88')); rip = k.add('TexWave', {'Vector': P, 'Scale': 1.1, 'Distortion': 6, 'Detail': 2, 'Detail Scale': .8}).outputs[0]; sand = k.mix(k.math('MULTIPLY', k.ramp(rip, .5, .9), .28), sand, C('#dcb270')); wet = C('#c8a568')
    rk = k.mix(k.ramp(ns(1.1, 8, .62), .3, .7), C('#8c8398'), C('#cfc6cc')); rk = k.mix(k.math('MULTIPLY', k.ramp(ns(.5, 6), .55, .7), .6), rk, C('#e8d8cc'))
    c = k.mix(k.ramp(wob(A('road'), 1.5), 2.6, 2.15), gr, path); c = k.mix(k.ramp(wob(A('shore'), 1.8, .6), 3.9, 3.0), c, sand); c = k.mix(k.ramp(wob(A('river'), .9), .75, .2), c, sand); c = k.mix(k.ramp(A('high'), .15, -.25), c, wet); c = k.mix(k.ramp(A('high'), -.6, -1.1), c, C('#b7b07c'))
    st = k.math('MULTIPLY', k.ramp(wob(up, .25), .84, .7), k.ramp(A('high'), .3, .7)); c = k.mix(st, c, rk); c = k.mix(k.ramp(wob(A('peak'), .5), .95, .72), c, rk); c = k.mix(k.math('MULTIPLY', k.ramp(wob(A('high'), 1.6), 7.0, 7.7), k.ramp(A('peak'), 1, .9)), c, C('#fbfdff'))
    h = k.math('ADD', k.math('MULTIPLY', n3, .5), k.math('MULTIPLY', k.ramp(ed, .02, .1), k.ramp(A('road'), 2.0, 1.4))); b = k.add('BsdfPrincipled', {'Base Color': c, 'Roughness': .85, 'Specular IOR Level': .15, 'Normal': k.add('Bump', {'Height': h, 'Strength': .5, 'Distance': .12}).outputs[0]}); k.l.new(b.outputs[0], k.add('OutputMaterial').inputs[0]); me.materials.append(g); return o
S = lambda x, y, z, a, b, c, m, g='static', rx=0, ry=0, rz=0, sub=2: ball(M(x, y, z, rx, ry, rz, (a, b, c)), m, g, sub)
def twin(o, x, y, z, s=1, ry=0): q = bpy.data.objects.new('twin', o.data); q.matrix_world = TO @ M(x, y, z, 0, ry, 0, s) @ TO.inverted(); sc.collection.objects.link(q); return q
def solo(o):
    """the mesh of a part, back at the origin as a thing of its own"""
    sc.collection.objects.unlink(o) if o.name in sc.collection.objects else 0; return o
def carpet():
    """what only the picture needs: blades, daisies, pebbles, shells, stepping stones, the red carpet"""
    G = []
    for v in range(4):
        for i in range(13): a, r = R.uniform(0, tau), R.uniform(0, .34); h = R.uniform(.16, .36); x, z = math.sin(a) * r, math.cos(a) * r; q = R.uniform(0, tau); w = .035; bm = bmesh.new(); V = [bm.verts.new(p) for p in ((x - math.cos(q) * w, -.03, z - math.sin(q) * w), (x + math.cos(q) * w, -.03, z + math.sin(q) * w), (x + math.sin(q) * h * .75, h, z + math.cos(q) * h * .75))]; bm.faces.new(V); put(bm, Matrix(), ('grass', 'l_bush', 'l_tree2')[i % 3], f'tuft{v}')
        G.append(solo(join(f'tuft{v}')))
    F = []
    for v, c in enumerate(('c_white', 'c_sun', 'c_pink', 'c_aqua', 'c_violet')):
        for i in range(5): a = i / 5 * tau; ball(M(math.sin(a) * .1, .2, math.cos(a) * .1, s=(.085, .03, .085)), c, f'fl{v}', 1)
        ball(M(0, .22, 0, s=(.06, .04, .06)), 'gold', f'fl{v}', 1); F.append(solo(join(f'fl{v}')))
    n = int(26000 * (1 if Q > .5 else .3)); rs = np.random.RandomState(3); x, z = rs.uniform(-54, 54, n), rs.uniform(-37, 33, n); y = land(x, z); ok = (PL.inland(x, z) > 3.8) & (PL.river(x, z) > 1) & (PL.road(x, z) > 2.35) & (y < 7.4) & (np.abs(land(x + .4, z) - y) < .42); pk = np.min([np.hypot(x - u, z - w) / q for u, w, h, q in D['peak']], axis=0); ok &= pk > .95
    for i in np.nonzero(ok)[0]: twin(G[i % 4] if i % 11 else F[(i // 11) % 5], x[i], y[i], z[i], rs.uniform(.7, 1.35), rs.uniform(0, 6))
    P = [solo(ball(M(s=(1, .6, 1)), m, 'tmp', 1, .3)) for m in ('stone', 'stone2', 'rock', 'mossrock')]; PARTS.pop('tmp')
    n = 5200; x, z = rs.uniform(-54, 54, n), rs.uniform(-38, 34, n); r, s, v = PL.road(x, z), PL.inland(x, z), PL.river(x, z); ok = ((np.abs(r - 2.3) < .3) & (s > 3)) | ((s > .4) & (s < 3.6) & (rs.rand(n) < .16)) | ((v > -.4) & (v < 1) & (s > 1))
    for i in np.nonzero(ok)[0]: twin(P[i % 4], x[i], Y(x[i], z[i]) + .02, z[i], rs.uniform(.06, .2) * (1.5 if v[i] < 1 else 1), i)
    for i in range(46):     # shells and starfish on the beach
        for _ in range(60):
            a = R.uniform(0, tau); q = R.uniform(28, 52); px, pz = math.cos(a) * q, math.sin(a) * q * .66 - 2
            if 1 < float(PL.inland(px, pz)) < 2.6: break
        if i % 2: plate(M(px, Y(px, pz) + .05, pz, -tau / 4, a), [(u * .3, w * .3) for u, w in star(1, .42)], .07, ('r_orange', 'c_pink')[i % 4 // 2], 'pic')
        else: lathe(M(px, Y(px, pz) + .02, pz, 0, a), [(.2, 0), (.16, .08), (0, .14)], 'c_white', 9, 'pic', f=lambda t, h: 1 + .18 * math.cos(t * 9))
    for i, q in enumerate(D['links']):      # stepping stones from square to square
        for j in q:
            if j > i and j < NM and i < NM:
                a, b = WP[i], WP[j]; l = math.hypot(b[0] - a[0], b[2] - a[2])
                if bridged(a, b): continue
                for k in np.linspace(.34, .66, 3): px, pz = mix_(a[0], b[0], k), mix_(a[2], b[2], k); lathe(M(px + R.uniform(-.1, .1), Y(px, pz) - .05, pz + R.uniform(-.1, .1), 0, R.uniform(0, 6)), [(.3, 0), (.29, .1), (.24, .14), (0, .15)], 'stone3', 9, 'pic', f=lambda t, h, r=R.uniform(0, 6): 1 + .12 * math.sin(t * 3 + r))
    hx, hz = D['hill']; z0 = D['k'][1] - 1.1; V = [(Y(hx, z0 - i * .3) + .05, z0 - i * .3) for i in range(18)]
    for (y0, a), (y1, b) in zip(V, V[1:]): box(M(hx, (y0 + y1) / 2, (a + b) / 2, math.atan2(y1 - y0, a - b)), (2.4, .1, math.hypot(b - a, y1 - y0) + .03), 'c_crim', .01, 'pic'); [box(M(hx + s * 1.1, (y0 + y1) / 2 + .02, (a + b) / 2, math.atan2(y1 - y0, a - b)), (.2, .12, math.hypot(b - a, y1 - y0) + .03), 'gold', .01, 'pic') for s in (-1, 1)]
mix_ = lambda a, b, k: a + (b - a) * k
def bridged(a, b): return any(Y(mix_(a[0], b[0], k), mix_(a[2], b[2], k)) < mix_(a[1], b[1], k) - .9 for k in (.15, .5, .85))

# ---------------------------------------------------------------- buildings, each in its place
def stones(pts, m0, g=W, s=(.42, .22, .16), mt=('stone3', 'stone2')):
    for i, p in enumerate(pts): box(m0 @ p, (s[0] * R.uniform(.7, 1.2), s[1] * R.uniform(.85, 1.15), s[2]), mt[i % 2], .04, g)
def window(m, w, h, g=W, sill=True, mt='pane', arch=False):
    box(m, (w, h, .1), mt, 0, g); [box(m @ M(s * w / 2, 0, .03), (.12, h + .12, .18), 'wood', .02, g) for s in (-1, 1)]; [box(m @ M(0, s * h / 2, .03), (w + .16, .12, .2), 'wood', .02, g) for s in (-1, 1)]; box(m @ M(0, 0, .04), (.05, h, .1), 'c_white', 0, g); box(m @ M(0, .04, .04), (w, .05, .1), 'c_white', 0, g)
    if sill:
        box(m @ M(0, -h / 2 - .16, .17), (w + .24, .22, .28), 'wood3', .03, g)
        for i in range(5): S_ = m @ M((i / 4 - .5) * w, -h / 2 + .02, .2, s=(.12, .1, .11)); ball(S_, ('c_crim', 'c_sun', 'c_pink', 'c_white', 'c_crim')[i], g, 1)
        for i in range(4): ball(m @ M((i / 3 - .5) * w * .8, -h / 2 - .06, .2, s=(.13, .08, .12)), 'l_bush', g, 1)
def cabin(x, z, ry, s, roof, y):
    g = W; m = M(x, y + .1, z, 0, ry, 0, s); a, b, h, rh = 1.7, 1.4, 1.95, 1.9; mr = {0xe2574c: 'r_red', 0x4a86e0: 'r_blue', 0xf0913a: 'r_orange', 0x8a5be0: 'r_purple'}[roof]
    box(m @ M(0, .06, 0), (3.7, 1.0, 3.1), 'stone2', .08, g, 2); box(m @ M(0, 1.1, 0), (3.34, 1.9, 2.74), 'plaster', .02, g); plate(m @ M(0, h, 0), [(-a, 0), (a, 0), (0, rh)], 2.74, 'plaster', g, 0)
    for i in range(16): q = i / 16; side = i % 4; u = R.uniform(-1.5, 1.5); stones([M(u, R.uniform(.12, .42), 1.55)] if side < 2 else [M((1.85 if side == 2 else -1.85), R.uniform(.12, .42), u * .8, 0, tau / 4)], m, g, (.5, .26, .14))
    for q in (-1, 1):
        for p in (-1, 1): box(m @ M(q * a, h / 2 + .2, p * b), (.24, h - .1, .24), 'wood', .04, g)
        box(m @ M(0, h, q * b), (3.7, .2, .22), 'wood', .03, g); box(m @ M(-.1, 1.2, q * b), (.16, 1.5, .16), 'wood', .02, g); box(m @ M(q * a, h, 0), (.2, .2, 2.9), 'wood', .03, g); [box(m @ M(q * .46, h + .5, p * b, 0, 0, q * .62), (.14, 1.2, .14), 'wood', .02, g) for p in (1,)]
    sl = math.atan2(rh, a); L = math.hypot(a, rh) + .55; n = 6
    for q in (-1, 1):
        for i in range(n):
            u = (i + .5) / n * L; c = 9
            for j in range(c): w = 3.75 / c; box(m @ M(q * math.cos(sl) * u, h + rh + .16 - math.sin(sl) * u, (j + .5) / c * 3.75 - 1.875, 0, 0, -q * (sl - .10)) @ M(0, R.uniform(-.015, .02), 0), (L / n * 1.22, .1, w * R.uniform(.9, .97)), mr, .025, g)
        for p in (-1, 1): box(m @ M(q * math.cos(sl) * L / 2, h + rh + .02 - math.sin(sl) * L / 2, p * 1.84, 0, 0, -q * sl), (L, .22, .12), 'wood3', .02, g)
    for i in range(8): box(m @ M(0, h + rh + .24, (i + .5) / 8 * 3.8 - 1.9, .1), (.34, .16, .5), mr, .05, g, 2)
    window(m @ M(-.86, 1.12, b), .74, .72, g); box(m @ M(.75, .95, b), (.92, 1.5, .16), 'wood2', .03, g); box(m @ M(.75, .93, b + .06), (.72, 1.36, .12), 'door', .03, g); [box(m @ M(.75, y_, b + .13), (.7, .07, .03), 'dark', .01, g) for y_ in (.55, 1.35)]; ball(m @ M(1.0, .93, b + .16, s=(.05,) * 3), 'gold', g, 1); box(m @ M(.75, .36, b + .38), (1.15, .2, .6), 'stone3', .05, g, 2); plate(m @ M(.75, 1.85, b + .3, .5), [(-.6, -.25), (.6, -.25), (.45, .25), (-.45, .25)], .08, mr, g); ball(m @ M(1.32, 1.5, b + .18, s=(.1, .13, .1)), 'lampglass', g, 2)
    for q in (-1, 1): window(m @ M(q * a, 1.12, 0, 0, q * tau / 4), .7, .66, g)
    box(m @ M(0, h + .72, b + .02), (.46, .46, .1), 'pane', 0, g); tube([m @ Vector((math.cos(i / 10 * tau) * .32, h + .72 + math.sin(i / 10 * tau) * .32, b + .06)) for i in range(10)], .06 * s, 'wood', g, 5, closed=True)
    box(m @ M(-.86, h + 1.35, -.45), (.52, 1.7, .52), 'stone2', .05, g, 2); box(m @ M(-.86, h + 2.22, -.45), (.68, .18, .68), 'stone3', .04, g); [box(m @ M(-.86 + R.uniform(-.12, .12), h + 1 + i * .3, -.18), (.26, .14, .06), 'stone3', .02, g) for i in range(4)]
    for i in range(4): xx = -1.5 + i * .38; ball(m @ M(xx, .3, 1.75, s=(.26, .24, .22)), 'l_bush', g, 1)
    ball(m @ M(1.55, .32, 1.72, s=(.28, .26, .24)), 'l_bush', g, 1)
def flag(m, h, c, g=W, l=.95):
    tube([m @ Vector((0, 0, 0)), m @ Vector((0, h, 0))], .045, 'gold', g, 5); n = 5; bm = bmesh.new(); r = [[bm.verts.new((i / n * l, h - .05 - y * .62 * (1 - i / n * .45) - .1 * i / n, .1 * math.sin(i * 1.5))) for i in range(n + 1)] for y in (0, 1)]
    for i in range(n): bm.faces.new((r[0][i], r[1][i], r[1][i + 1], r[0][i + 1]))
    put(bm, m, c, g)
def tower(x, z, y, r, h, roof, m0, n=20):
    m = m0 @ M(x, y, z); lathe(m, [(r * 1.22, -1.1), (r * 1.2, -.2), (r * 1.05, .15), (r, .5), (r * .95, h * .62), (r * .97, h + .3), (r * 1.2, h + .7), (r * 1.24, h + .8), (r * 1.24, h + 1.15), (r * 1.08, h + 1.18), (r * 1.06, h + .9)], 'stone', n, W); k = max(8, round(r * 9))
    for i in range(k): a = i / k * tau; box(m @ M(math.sin(a) * r * 1.15, h + 1.32, math.cos(a) * r * 1.15, 0, a), (r * 1.15 * tau / k * .55, .36, .24), 'stone3', .04, W)
    P = []
    for i in range(int(r * h * 7)): a = R.uniform(-1.5, 1.5); v = R.uniform(.25, h * .95); t = v / h; P.append(M(math.sin(a) * r * (1.0 - .05 * t), v, math.cos(a) * r * (1.0 - .05 * t), 0, a))
    stones(P, m, W, (.44, .24, .1)); c = (r * 1.3, r * 2.85); rr = [(1.24, 0), (1.27, .03), (.92, .26), (.62, .52), (.34, .77), (0, 1.02)]; lathe(m @ M(0, h + 1.02, 0), [(a * r, b * c[1]) for a, b in rr], roof, n, W, sharp=.9)
    for j, (a0, b0) in enumerate(((1.1, .13), (.79, .38), (.5, .63))): tube([m @ Vector((math.sin(i / n * tau) * r * a0, h + 1.02 + b0 * c[1], math.cos(i / n * tau) * r * a0)) for i in range(n)], .035 + r * .02, roof, W, 5, closed=True)
    top = m @ M(0, h + 1.02 + c[1], 0); ball(top @ M(s=(.15,) * 3), 'gold', W, 2); flag(top, 1.5, 'c_pink'); 
    for q in (.36, .68): p = m @ M(0, h * q, r * .97); plate(p, [(-.24, -.42), (.24, -.42), (.24, .2)] + [(math.cos(a) * .24, .2 + math.sin(a) * .24) for a in np.linspace(.4, math.pi - .4, 4)] + [(-.24, .2)], .2, 'stone3', W, .02); plate(p @ M(0, 0, .06), [(-.15, -.33), (.15, -.33), (.15, .2)] + [(math.cos(a) * .15, .2 + math.sin(a) * .15) for a in np.linspace(.4, math.pi - .4, 4)] + [(-.15, .2)], .14, 'warm', W, 0)
    return m
def banner(m, w, l, c): plate(m, [(-w / 2, 0), (w / 2, 0), (w / 2, -l * .8), (0, -l), (-w / 2, -l * .8)], .07, c, W, .02); box(m @ M(0, .03, 0), (w + .2, .1, .14), 'gold', .02, W); plate(m @ M(0, -l * .42, .06), [(a * w * .27, b * w * .27) for a, b in star()], .06, 'gold', W, .01)
def castle():
    x, z, y = D['castle']; m = M(x, y, z)
    def wall(a, b, h):
        dx, dz = b[0] - a[0], b[1] - a[1]; l = math.hypot(dx, dz); q = m @ M((a[0] + b[0]) / 2, 0, (a[1] + b[1]) / 2, 0, math.atan2(-dz, dx)); box(q @ M(0, h / 2 - .5, 0), (l, h + 1, .9), 'stone', .04, W); box(q @ M(0, h + .1, 0), (l, .24, 1.16), 'stone3', .05, W, 2); k = max(2, int(l / .8)); [box(q @ M((i + .5) / k * l - l / 2, h + .42, .3), (l / k * .55, .46, .34), 'stone3', .05, W) for i in range(k)]; stones([M(R.uniform(-l / 2 + .3, l / 2 - .3), R.uniform(.2, h - .3), .46) for _ in range(int(l * h * 1.6))], q, W, (.5, .26, .1))
    wall((-5.4, 2.6), (-1.6, 2.6), 2.5); wall((1.6, 2.6), (5.4, 2.6), 2.5); wall((-5.4, -3), (-5.4, 2.6), 2.5); wall((5.4, 2.6), (5.4, -3), 2.5)
    tower(-5.4, 2.6, 0, 1.15, 3.7, 'r_purple', m); tower(5.4, 2.6, 0, 1.15, 3.7, 'r_purple', m); tower(-1.75, 2.6, 0, .85, 3, 'r_blue', m, 16); tower(1.75, 2.6, 0, .85, 3, 'r_blue', m, 16); tower(-4, -2.4, 0, 1.35, 6.6, 'r_purple', m); tower(4, -2.4, 0, 1.35, 6.6, 'r_purple', m); tower(0, -3, 0, 1.6, 9.2, 'r_pinkr', m, 24)
    box(m @ M(0, 2.65, 2.6), (2.5, 1.2, .95), 'stone', .05, W, 2); [box(m @ M(i * .58, 3.42, 2.85), (.32, .4, .4), 'stone3', .04, W) for i in (-1.5, -.5, .5, 1.5)]
    A = [(math.cos(a) * .92, 1.2 + math.sin(a) * .95) for a in np.linspace(0, math.pi, 11)]; plate(m @ M(0, 0, 2.86), [(-.92, -.2)] + [(-u, v) for u, v in A] + [(.92, -.2)], .55, 'door', W, .02)
    for i in range(9): a = i / 8 * math.pi; box(m @ M(math.cos(a) * 1.08, 1.2 + math.sin(a) * 1.1, 3.0, 0, 0, a), (.34, .4, .5), 'stone3', .05, W)
    for q in (-1, 1): [box(m @ M(q * 1.08, .1 + j * .42, 3.0), (.34, .38, .5), 'stone3', .05, W) for j in range(3)]; ball(m @ M(q * .2, 1.0, 3.2, s=(.09,) * 3), 'gold', W, 2); banner(m @ M(q * 3.45, 2.3, 3.12), .8, 1.7, 'c_violet'); banner(m @ M(q * 2.35, 4.5, .72), .7, 1.7, 'c_crim'); ball(m @ M(q * 1.35, 1.5, 3.55, s=(.16, .22, .16)), 'lampglass', W, 2); tube([m @ Vector((q * 1.35, 1.5, 3.1)), m @ Vector((q * 1.35, 1.85, 3.35)), m @ Vector((q * 1.35, 1.72, 3.55))], .05, 'dark', W, 5)
    for j in (.45, 1.3): box(m @ M(0, j, 3.15), (1.7, .1, .05), 'gold', .01, W)
    box(m @ M(0, 2, -1.6), (7, 6, 4.4), 'stone', .06, W, 2); box(m @ M(0, 5.05, -1.6), (7.3, .26, 4.7), 'stone3', .06, W, 2); [box(m @ M(-3.2 + i * .915, 5.4, .55), (.52, .46, .36), 'stone3', .05, W) for i in range(8)]; stones([M(R.uniform(-3.2, 3.2), R.uniform(2.4, 4.8), .62) for _ in range(26)], m, W, (.5, .26, .1))
    for q in (-2.35, -.8, .8, 2.35):
        p = m @ M(q, 3.2, .62); f = lambda w, t: [(-w, -.72), (w, -.72), (w, .4)] + [(math.cos(a) * w, .4 + math.sin(a) * w) for a in np.linspace(.35, math.pi - .35, 5)] + [(-w, .4)]
        plate(p, f(.36, 0), .2, 'stone3', W, .02); plate(p @ M(0, 0, .07), f(.25, 0), .16, 'warm', W, 0); box(p @ M(0, .1, .16), (.05, 1.4, .04), 'wood', 0, W)
    bm = lathe(m @ M(0, 5.1, -1.6, 0, tau / 8), [(4.0, 0), (3.95, .12), (2.6, 1.5), (0, 3.4)], 'r_purple', 4, W, sharp=.3)
def mill():
    x, z, y = D['mill']; m = M(x, y, z, 0, -.25); lathe(m, [(2.05, -.6), (1.95, .3), (1.72, .5), (1.15, 4.0), (1.2, 4.2)], 'plaster', 22, W); lathe(m, [(2.1, -.6), (2.05, .35), (1.8, .5)], 'stone2', 22, W, cap=False); lathe(m @ M(0, 4.05, 0), [(1.5, 0), (1.54, .06), (1.2, .75), (.7, 1.5), (0, 2.05)], 'r_red', 22, W); [tube([m @ Vector((math.sin(i / 20 * tau) * r, 4.05 + h, math.cos(i / 20 * tau) * r)) for i in range(20)], .06, 'r_red', W, 5, closed=True) for r, h in ((1.36, .4), (.98, 1.1))]; ball(m @ M(0, 6.15, 0, s=(.16,) * 3), 'gold', W)
    box(m @ M(0, .65, 1.7), (1.0, 1.6, .3), 'wood2', .04, W); box(m @ M(0, .62, 1.8), (.78, 1.45, .2), 'door', .04, W); [window(m @ M(0, h, r, -.15), .5, .55, W, h < 3) for h, r in ((2.15, 1.45), (3.3, 1.3))]; tube([m @ Vector((0, 4.2, .8)), m @ Vector((0, 4.2, 1.85))], .17, 'wood2', W, 9)
    for i in range(5): stones([M(math.sin(a) * 2.02, R.uniform(-.1, .25), math.cos(a) * 2.02, 0, a) for a in (R.uniform(-1.4, 1.4), R.uniform(-1.4, 1.4))], m, W, (.5, .24, .14))
def fountain():
    x, z, y = D['fount']; m = M(x, y, z); lathe(m, [(2.25, -.3), (2.25, .12), (2.08, .2), (2.05, .5), (2.24, .58), (2.24, .74), (1.84, .74), (1.8, .4)], 'stone', 28, W, cap=False); lathe(m, [(1.86, .5), (0, .52)], 'water', 28, W, cap=False); lathe(m, [(.55, .4), (.42, .6), (.24, .8), (.22, 1.3), (.4, 1.5), (1.05, 1.72), (1.14, 1.9), (1.0, 1.92), (.95, 1.82)], 'stone3', 22, W, cap=False); lathe(m, [(1.0, 1.86), (0, 1.88)], 'water', 22, W, cap=False); lathe(m, [(.24, 1.8), (.14, 2.0), (.13, 2.4), (.42, 2.72), (.44, 2.8), (0, 2.76)], 'stone3', 16, W, cap=False); ball(m @ M(0, 3.0, 0, s=(.26,) * 3), 'gold', W, 2)
    for i in range(10): a = i / 10 * tau; box(m @ M(math.sin(a) * 2.13, .34, math.cos(a) * 2.13, 0, a), (.5, .26, .12), 'stone3', .04, W); ball(m @ M(math.sin(a) * 2.55, .1, math.cos(a) * 2.55, s=(.24, .22, .24)), 'l_bush', W, 1); ball(m @ M(math.sin(a + .15) * 2.6, .32, math.cos(a + .15) * 2.6, s=(.09,) * 3), ('c_pink', 'c_sun', 'c_crim')[i % 3], W, 1)
def ship():
    x, z = D['ship']; m = M(x, .25, z, 0, -.35); K = [(-3.7, .7, 1.55), (-3.1, 1.12, 1.1), (-2, 1.36, .78), (-.6, 1.45, .6), (.8, 1.38, .6), (2, 1.1, .74), (3, .66, 1.0), (3.95, .06, 1.5)]; bm = bmesh.new(); rows = []
    for px, w, y0 in K: rows.append([bm.verts.new((px, y0 - (1 - t) ** 1 * (y0 + .95), s * w * (t ** .45))) for s, t in ((-1, 1), (-1, .75), (-1, .45), (-1, .15), (1, 0), (1, .15), (1, .45), (1, .75), (1, 1))])
    for a, b in zip(rows, rows[1:]): [bm.faces.new((a[i], a[i + 1], b[i + 1], b[i])) for i in range(8)]
    bm.faces.new(rows[0][::-1]); bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); put(bm, m, 'wood', W); bm = bmesh.new(); r2 = [[bm.verts.new((px, .38, s * w * .82)) for s in (-1, 1)] for px, w, _ in K]; [bm.faces.new((a[0], a[1], b[1], b[0])) for a, b in zip(r2, r2[1:])]; put(bm, m, 'wood3', W)
    for s in (-1, 1): tube([m @ Vector((px, y0 + .03, s * w)) for px, w, y0 in K], .1, 'gold', W, 6); tube([m @ Vector((px, y0 * .45, s * w * 1.0)) for px, w, y0 in K[:-1]], .06, 'wood3', W, 5); [ball(m @ M(q, .28, s * 1.38, s=(.13, .13, .08)), 'dark', W, 2) for q in (-1.5, -.3, .9)]
    box(m @ M(-2.85, .95, 0), (1.35, 1.1, 1.8), 'wood3', .06, W, 2); box(m @ M(-2.85, 1.55, 0), (1.6, .14, 2.05), 'wood', .04, W); [window(m @ M(-2.15, 1.0, q, 0, tau / 4), .36, .36, W, False, 'warm') for q in (-.45, .45)]; window(m @ M(-2.85, 1.0, .92), .5, .4, W, False, 'warm'); tube([m @ Vector((3.6, 1.35, 0)), m @ Vector((5.2, 2.15, 0))], .1, 'wood2', W, 7); ball(m @ M(4.0, 1.35, 0, s=(.24,) * 3), 'gold', W, 2)
    for px, h in ((-1.4, 5.2), (1.3, 5.8)):
        tube([m @ Vector((px, .3, 0)), m @ Vector((px, h, 0))], .12, 'wood2', W, 8); lathe(m @ M(px, h - .55, 0), [(.16, 0), (.34, .12), (.36, .36), (.28, .36)], 'wood3', 12, W, cap=False)
        for y0, w, t in ((1.45, 1.75, 1.65), (3.35, 1.35, 1.3)):
            tube([m @ Vector((px + .08, y0 + t, -w)), m @ Vector((px + .08, y0 + t, w))], .07, 'wood2', W, 6); nn = 10
            for i in range(nn):
                bm = bmesh.new(); G = [[bm.verts.new((px + .14 + math.sin(k / 4 * math.pi) ** .8 * .62 * (1 - abs((i + e) / nn * 2 - 1) ** 3 * .7), y0 + k / 4 * t + (.12 * abs((i + e) / nn * 2 - 1) if k == 0 else 0), -w + (i + e) / nn * 2 * w)) for k in range(5)] for e in (0, 1)]; [bm.faces.new((G[0][k], G[0][k + 1], G[1][k + 1], G[1][k])) for k in range(4)]; put(bm, m, 'c_white' if i % 2 else 'c_sail', W)
        flag(m @ M(px, h, 0, 0, math.pi), .55, 'c_violet', W, .8)
    for a, b in (((-1.4, 5, 0), (-3.4, 1.7, .8)), ((1.3, 5.6, 0), (5.1, 2.15, 0)), ((-1.4, 5, 0), (1.3, 5.4, 0))): tube([m @ Vector(a), m @ Vector(b)], .025, 'wood2', W, 4)
def tent(x, z, y, c, ry):
    m = M(x, y, z, 0, ry, 0, .95); n = 16
    for i in range(n):
        a, b = i / n * tau, (i + 1) / n * tau; p = lambda t, r, h: (math.sin(t) * r, h, math.cos(t) * r); mt = 'c_white' if i // 1 % 2 else c
        for r0, h0, r1, h1 in ((1.55, -.15, 1.47, 1.5), (1.86, 1.42, 1.1, 1.95), (1.1, 1.95, .5, 2.5), (.5, 2.5, .08, 3.15)): bm = bmesh.new(); bm.faces.new([bm.verts.new(v) for v in (p(a, r0, h0), p(b, r0, h0), p(b, r1, h1), p(a, r1, h1))]); put(bm, m, mt, W, sharp=.2)
        u = (a + b) / 2; plate(m @ M(math.sin(u) * 1.86, 1.42, math.cos(u) * 1.86, 0, u), [(math.cos(t) * .37, math.sin(t) * .34) for t in np.linspace(math.pi, tau, 7)], .05, mt, W, 0); ball(m @ M(math.sin(a) * 1.88, 1.42, math.cos(a) * 1.88, s=(.08,) * 3), 'lampglass' if i % 2 else 'gold', W, 1)
    plate(m @ M(0, 0, 1.5, -.05), [(-.45, -.1), (.45, -.1), (.36, .8), (0, 1.32), (-.36, .8)], .06, 'warm', W, 0); [plate(m @ M(q * .5, 0, 1.56, -.05, q * .25), [(-.12, -.1), (.12, -.1), (-q * .2, 1.3)], .07, c, W, 0) for q in (-1, 1)]; ball(m @ M(0, 3.18, 0, s=(.13,) * 3), 'gold', W, 2); flag(m @ M(0, 3.15, 0), .75, c, W, .7)
def legs():
    x, z, y = D['wheel']; m = M(x, y, z, 0, -.18)
    for q in (-.6, .6):
        for s in (-1, 1): tube([m @ Vector((s * 1.95, -.3, q * 1.4)), m @ Vector((0, 3.75, q))], .13, 'steel', W, 8); ball(m @ M(s * 1.95, .1, q * 1.4, s=(.26, .2, .26)), 'gold', W, 2)
        tube([m @ Vector((-1.12, 1.4, q * 1.2)), m @ Vector((1.12, 1.4, q * 1.2))], .08, 'steel', W, 6); lathe(m @ M(0, 3.75, q * 1.02, tau / 4 if q > 0 else -tau / 4), [(.34, 0), (.34, .1), (.2, .16), (0, .16)], 'gold', 14, W)
    box(m @ M(0, -.02, 0), (4.8, .36, 2.6), 'wood3', .06, W, 2); box(m @ M(0, .2, 0), (4.4, .12, 2.2), 'c_violet', .04, W); [ball(m @ M(-2.2 + i * .55, .02, 1.34, s=(.08,) * 3), 'lampglass', W, 1) for i in range(9)]; box(m @ M(2.9, .5, .9), (.8, 1.1, .8), 'c_pink', .06, W, 2); lathe(m @ M(2.9, 1.05, .9), [(.66, 0), (.6, .08), (0, .55)], 'c_white', 10, W)
def lighthouse():
    m = M(-54, 0, 21); ball(m @ M(0, -.5, 0, s=(2.7, 1.45, 2.7)), 'mossrock', W, 3, .22); [ball(m @ M(math.sin(i * 1.3) * 2.6, -.4, math.cos(i * 1.3) * 2.4, s=(.8, .6, .7)), 'rock', W, 2, .25) for i in range(5)]
    for i in range(5): lathe(m @ M(0, .5 + i * .88, 0), [(1.02 - i * .09, 0), (.93 - i * .09, .88)], 'r_red' if i % 2 else 'plaster', 22, W, cap=False)
    lathe(m, [(.62, 4.8), (.86, 4.86), (.86, 5.0), (0, 5.0)], 'stone3', 22, W); tube([m @ Vector((math.sin(i / 16 * tau) * .8, 5.28, math.cos(i / 16 * tau) * .8)) for i in range(16)], .035, 'dark', W, 5, closed=True); [tube([m @ Vector((math.sin(i / 8 * tau) * .8, 5, math.cos(i / 8 * tau) * .8)), m @ Vector((math.sin(i / 8 * tau) * .8, 5.28, math.cos(i / 8 * tau) * .8))], .03, 'dark', W, 4) for i in range(8)]; lathe(m, [(.42, 5.0), (.42, 5.68)], 'lampglass', 14, W); lathe(m, [(.62, 5.66), (.64, 5.72), (.3, 6.1), (0, 6.4)], 'r_red', 20, W); ball(m @ M(0, 6.42, 0, s=(.1,) * 3), 'gold', W, 1); box(m @ M(0, 1.05, 1.0), (.55, 1.0, .2), 'door', .04, W); [window(m @ M(0, h, r), .28, .34, W, False, 'warm') for h, r in ((2.5, .8), (3.7, .69))]
def bridges():
    for i, q in enumerate(D['links']):
        for j in q:
            if j > i and j < NM and i < NM and bridged(WP[i], WP[j]):
                a, b = WP[i], WP[j]; l = math.hypot(b[0] - a[0], b[2] - a[2]); m = M((a[0] + b[0]) / 2, (a[1] + b[1]) / 2 - .86, (a[2] + b[2]) / 2, 0, math.atan2(b[0] - a[0], b[2] - a[2])); L = l + .5; n = max(3, round(L / .62)); box(m @ M(0, .25, 0), (3.2, .5, L), 'stone2', .04, W); [box(m @ M((k % 2 - .5) * .1 + (c - 1) * 1.06, .54, (e + .5) / n * L - L / 2), (1.02, .16, L / n * .93), ('stone', 'stone3')[(e + c) % 2], .05, W) for e in range(n) for c in range(3) for k in (e,)]
                for s in (-1, 1): box(m @ M(s * 1.62, .8, 0), (.32, .66, L), 'stone', .05, W, 2); box(m @ M(s * 1.62, 1.17, 0), (.46, .16, L), 'stone3', .05, W, 2); [box(m @ M(s * 1.79, .8, (e + .5) / n * L - L / 2), (.08, .34, L / n * .7), 'stone3', .03, W) for e in range(n)]; [(box(m @ M(s * 1.62, -.25, e * l * .48), (.62, 3.4, .58), 'stone2', .06, W, 2), box(m @ M(s * 1.62, 1.34, e * l * .48), (.7, .2, .66), 'stone3', .05, W), ball(m @ M(s * 1.62, 1.62, e * l * .48, s=(.22,) * 3), 'gold', W, 2)) for e in (-1, 1)]
    br = [D['fork']] + list(range(NM, len(WP))) + [D['join']]
    for i0, i1 in zip(br, br[1:]):
        a, b = WP[i0], WP[i1]; r = math.atan2(b[0] - a[0], b[2] - a[2]); l = math.hypot(b[0] - a[0], b[2] - a[2]); n = 9
        for k in range(n): t = (k + .5) / n; box(M(mix_(a[0], b[0], t), mix_(a[1], b[1], t) - .44, mix_(a[2], b[2], t), 0, r + R.uniform(-.03, .03), R.uniform(-.02, .02)), (2.75, .13, l / n * .86), ('wood', 'wood3')[k % 2], .03, W)
        nx, nz = math.cos(r), -math.sin(r)
        for s in (-1.35, 1.35):
            for h, sag in ((.95, .22), (.45, .16)): tube([(mix_(a[0], b[0], t) + s * nx, mix_(a[1], b[1], t) + h - sag * 4 * t * (1 - t), mix_(a[2], b[2], t) + s * nz) for t in np.linspace(0, 1, 6)], .055, 'bark', W, 5)
            tube([(b[0] + s * nx, b[1] - 1.0, b[2] + s * nz), (b[0] + s * nx, b[1] + 1.1, b[2] + s * nz)], .11, 'wood2', W, 8); ball(M(b[0] + s * nx, b[1] + 1.16, b[2] + s * nz, s=(.14,) * 3), 'gold', W, 2)
def harbour():
    for i in range(11):
        x, z = 20 + i * .53, 21.4 + i * .06; box(M(x, .82, z, 0, R.uniform(-.03, .03)), (.48, .14, 2.1), ('wood', 'wood3')[i % 2], .03, W)
        if not i % 3: [(tube([(x, -1.6, z + s), (x, 1.4, z + s)], .12, 'wood2', W, 8), lathe(M(x, 1.38, z + s), [(.15, 0), (.15, .08), (0, .1)], 'gold', 8, W)) for s in (-.95, .95)]
    for x, z, k in ((18.6, 20.4, 1), (18.4, 21.6, .8)):
        if float(PL.inland(x, z)) > 0:
            m = M(x, Y(x, z), z, 0, .3 * k, 0, .8 * k)
            for y, s, d in ((0, .95, 0), (.95, .66, .14)): box(m @ M(d, y + s / 2, d * .6, 0, d), (s, s, s), 'wood3', .03, W); [box(m @ M(d, y + s / 2 + q * s * .43, d * .6, 0, d), (s * 1.06, s * .14, s * 1.06), 'wood', .03, W) for q in (-1, 1)]
    m = M(19.6, Y(19.6, 19.4), 19.4, 0, 0, 0, .62); lathe(m, [(.5, 0), (.62, .5), (.62, .7), (.5, 1.2), (.44, 1.2), (.44, 1.1), (0, 1.1)], 'wood3', 14, W); [tube([m @ Vector((math.sin(i / 14 * tau) * r, h, math.cos(i / 14 * tau) * r)) for i in range(14)], .04, 'gold', W, 5, closed=True) for r, h in ((.59, .3), (.59, .9))]
def fences():
    for t in D['things']:
        if t[0] != 'fence': continue
        n = int(t[6]); m = M(t[1], t[2], t[3], 0, t[5])
        for i in range(n):
            box(m @ M(i * .7, .4, 0, 0, 0, R.uniform(-.05, .05)), (.17, .95, .15), 'wood3', .04, W, 2)
            if i < n - 1: [box(m @ M(i * .7 + .35, y, .02, 0, 0, R.uniform(-.05, .05)), (.72, .12, .08), 'wood', .02, W) for y in (.3, .6)]
def buildings():
    for c in D['cabs']: cabin(*c)
    castle(); mill(); fountain(); ship(); tent(*D['tents'][0], 'c_pink', 0); tent(*D['tents'][1], 'c_violet', .3); legs(); lighthouse(); bridges(); harbour(); fences()

# ---------------------------------------------------------------- things that stand in many places: modelled once, near and far
MODELS = {}
def crown(blobs, mt, g, tris, vox=.16):
    """one skin over a few balls of leaves"""
    for x, y, z, r in blobs: ball(M(x, y, z, s=(r, r * .9, r)), mt, 'tmp', 3, .07)
    o = join('tmp'); md = o.modifiers.new('r', 'REMESH'); md.mode = 'VOXEL'; md.voxel_size = vox * .5; md.use_smooth_shade = True; bpy.context.view_layer.objects.active = o; bpy.ops.object.modifier_apply(modifier='r'); s = Vector([R.uniform(0, 99) for _ in range(3)])
    for v in o.data.vertices: v.co += v.normal * (noise.noise(v.co * 3.2 + s) * .11 + noise.noise(v.co * 7 + s) * .04)
    d = o.modifiers.new('d', 'DECIMATE'); d.ratio = min(1, tris / len(o.data.polygons)); bpy.ops.object.modifier_apply(modifier='d'); o.data.shade_smooth(); o.data.materials.clear(); o.data.materials.append(MATS[mt]); PARTS.setdefault(g, []).append(o)
def tree(g, mt, k, far):
    B = [[(0, 2.45, 0, 1.12), (-.78, 2.0, .25, .82), (.8, 2.1, -.1, .86), (.15, 1.95, .75, .74), (.1, 3.2, -.05, .72)], [(0, 2.3, 0, 1.0), (.75, 2.45, .2, .76), (-.7, 2.6, 0, .8), (-.1, 1.95, .7, .7), (-.35, 3.25, .1, .7), (.4, 3.1, -.1, .6)]][k]; crown(B, mt, g, 130 if far else 480)
    tube([(0, -.15, 0), (.03, .7, 0), (-.04 + .1 * k, 1.5, 0)], .25, 'trunk', g, 5 if far else 8, taper=lambda u: 1.25 - u * .6)
    if not far: tube([(0, 1.0, 0), (.4, 1.6, .1)], .1, 'trunk', g, 5); [tube([(math.sin(a) * .12, .16, math.cos(a) * .12), (math.sin(a) * .5, -.12, math.cos(a) * .5)], .1, 'trunk', g, 5, taper=lambda u: 1.2 - u * .8) for a in (.4, 2.4, 4.6)]
def palm(g, k, far):
    l = (.85, .5)[k]; n = 4 if far else 9; P = [(l * u * u, 4 * u, 0) for u in np.linspace(-.02, 1, n)]; tube(P, .2, 'bark', g, 5 if far else 8, taper=lambda u: (1.35 - u * .75) * (1 + (.1 if round(u * (n - 1)) % 2 else -.04))); tx, ty = P[-1][0], P[-1][1]
    if not far: [ball(M(tx + math.sin(i * 2.1) * .2, ty - .12, math.cos(i * 2.1) * .2, s=(.16,) * 3), 'trunk', g, 1) for i in range(3)]
    for i in range(9 if not far else 7):
        a = i / (9 if not far else 7) * tau + R.uniform(-.15, .15); r = R.uniform(1.75, 2.15); q = 7 if not far else 3; up = R.uniform(.35, .75); bm = bmesh.new(); rib = []
        for j in range(q + 1): u = j / q; rib.append(Vector((math.sin(a) * r * u, math.sin(u * 2.2) * up - u * u * 1.15, math.cos(a) * r * u)))
        side = Vector((math.cos(a), 0, -math.sin(a)))
        for s in (-1, 1):
            for j in range(q):
                u = (j + .5) / q; w = .52 * math.sin(min(1, u * 1.15 + .12) * math.pi * .93) ** .7 if not far else .42 * math.sin((u * .8 + .15) * math.pi); f = rib[j + 1] - rib[j]; p0, p1 = bm.verts.new(rib[j]), bm.verts.new(rib[j + 1]); e0 = bm.verts.new(rib[j] + side * s * w * .92 + f * .55 - Vector((0, w * .45, 0)))
                if far: bm.faces.new((p0, p1, e0))
                else: e1 = bm.verts.new(rib[j + 1] + side * s * w * .5 + f * .45 - Vector((0, w * .22, 0))); bm.faces.new((p0, p1, e1)); bm.faces.new((p0, e1, e0))
        put(bm, M(tx, ty - .02, 0), 'frond', g, sharp=1.4)
def pine(g, k, far):
    lathe(M(), [(.24, -.15), (.18, .9)], 'trunk', 5 if far else 8, g, cap=False); n = 3 if far else 5; q = 8 if far else 14
    for i in range(n):
        u = i / n; y = .55 + u * 3.0; r = 1.25 * (1 - u * .82) * (1.05 if k else .95); h = 1.35 if far else 1.0; ph = R.uniform(0, 6); f = (lambda a, v, ph=ph: 1) if far else (lambda a, v, ph=ph: 1 + .13 * math.cos(a * 7 + ph) * (v < .1)); lathe(M(0, y, 0, R.uniform(-.04, .04), R.uniform(0, 6), R.uniform(-.04, .04)), [(r * .55, .06), (r, -.1), (r * .62, h * .42), (r * .2, h * .85), (0, h * 1.02)] if not far else [(r, -.05), (r * .45, h * .55), (0, h * 1.02)], 'l_pine', q, g, f=f, cap=False, sharp=1.3)
def bush(g, far): crown([(0, .42, 0, .55), (.45, .34, .1, .42), (-.42, .36, -.05, .44), (.05, .33, .4, .4)], 'l_bush', g, 60 if far else 200, .12); [ball(M(math.sin(i * 1.25) * .62, .5 + .2 * math.cos(i * 2.2), math.cos(i * 1.25) * .55, s=(.1,) * 3), ('c_pink', 'c_sun', 'c_white', 'c_crim')[i % 4], g, 1) for i in range(0 if far else 7)]
def rock(g, k, far): ball(M(0, .22, 0, s=(1, .72, .92) if k else (.95, .85, 1)), 'mossrock' if k else 'rock', g, 1 if far else 2, .34); [ball(M(.85, .05, .5, s=(.34, .28, .3)), 'rock', g, 1, .3) for _ in range(0 if far else 1)]
def tulip(g, far): tube([(0, -.03, 0), (.01, .32, 0)], .022, 'stem', g, 3); lathe(M(0, .27, 0), [(.03, 0), (.115, .07), (.12, .15), (.075, .24)], 'petal', 5, g, cap=False, f=lambda a, h: 1); plate(M(.07, .1, 0, .2, 0, -.5), [(-.03, -.1), (.03, -.1), (0, .16)], .012, 'stem', g, 0)
def daisy(g, far): tube([(0, -.03, 0), (0, .22, 0)], .02, 'stem', g, 3); lathe(M(0, .22, 0), [(.05, .035), (.17, .05), (0, 0)][:2], 'petal', 8, g, cap=False, f=lambda a, h: 1 + .25 * math.cos(a * 4)); ball(M(0, .25, 0, s=(.055, .04, .055)), 'gold', g, 1)
def tuft(g, far):
    for i in range(6): a = i * 1.05; h = .3 + .12 * (i % 3); x, z = math.sin(a) * .08, math.cos(a) * .08; bm = bmesh.new(); bm.faces.new([bm.verts.new(p) for p in ((x - .05, -.03, z), (x + .05, -.03, z), (x + math.sin(a) * .22, h, z + math.cos(a) * .2))]); put(bm, Matrix(), 'grass', g)
def lantern(g, far):
    n = 7 if far else 14; lathe(M(), [(.36, -.1), (.34, .14), (.24, .22), (.15, .5), (.1, .6)], 'stone2', n, g); tube([(0, .4, 0), (0, 2.72, 0)], .085, 'dark', g, 5 if far else 8); tube([(0, 2.3, 0), (.18, 2.62, 0), (.45, 2.74, 0), (.68, 2.62, 0)], .05, 'dark', g, 4 if far else 6); ball(M(0, 2.82, 0, s=(.13,) * 3), 'gold', g, 1 if far else 2)
    lathe(M(.68, 1.88, 0), [(.1, 0), (.2, .06), (.22, .1)], 'dark', n, g); lathe(M(.68, 1.98, 0), [(.18, 0), (.24, .36)], 'lampglass', n, g, cap=False); lathe(M(.68, 2.33, 0), [(.32, 0), (.26, .09), (.09, .2), (.05, .3)], 'dark', n, g)
KIND = {'tree0': lambda g, f: tree(g, 'l_tree', 0, f), 'tree1': lambda g, f: tree(g, 'l_tree2', 1, f), 'cherry0': lambda g, f: tree(g, 'l_cherry', 0, f), 'cherry1': lambda g, f: tree(g, 'l_cherry2', 1, f), 'palm0': lambda g, f: palm(g, 0, f), 'palm1': lambda g, f: palm(g, 1, f), 'pine0': lambda g, f: pine(g, 0, f), 'pine1': lambda g, f: pine(g, 1, f), 'bush0': bush, 'rock0': lambda g, f: rock(g, 0, f), 'rock1': lambda g, f: rock(g, 1, f), 'lantern0': lantern, 'tulip0': tulip, 'daisy0': daisy, 'tuft0': tuft}
SMALL = ('tulip0', 'daisy0', 'tuft0')
def models():
    i = 0
    for k, f in KIND.items():
        for far in (0, 1):
            if far and k in SMALL: continue
            name = k + ('_f' if far else ''); f(name, far); o = join(name); at = (200 + (i % 8) * 9, 0, -30 + i // 8 * 9); o.data.transform(TO @ Matrix.Translation(at) @ TO.inverted()); MODELS[name] = (o, at); i += 1
    bm = bmesh.new(); bm.faces.new([bm.verts.new(p) for p in ((180, -.02, 30), (290, -.02, 30), (290, -.02, -50), (180, -.02, -50))]); put(bm, Matrix(), '#6fae4a', 'mat'); return join('mat')
SIZE = {'tree': 3.95, 'cherry': 3.95, 'palm': 4.25, 'pine': 4.6, 'bush': 1, 'rock': 1, 'lantern': 1, 'flower': 1}
def plants():
    """where every copy stands: also written for the game"""
    P = {}; C = {}; rs = random.Random(5)
    for t in D['things']:
        k = t[0]
        if k == 'fence': continue
        n = C[k] = C.get(k, -1) + 1
        if k == 'flower': tl = abs(t[1] - D['tulip'][0]) < D['tulip'][2] + .3 and abs(t[3] - D['tulip'][1]) < D['tulip'][3] + .4 and t[4] > 1.7; name = 'tulip0' if tl else 'daisy0'; s = t[4] * (.82 if tl else .8); c = [round(min(1, v) * 255) for v in t[7]]; c = [255, 246, 214] if c[1] > c[0] and c[1] > c[2] else c
        else: name = k + str(n % 2 if k + '1' in KIND else 0); s = (t[6] / SIZE[k] if k != 'lantern' else 1) * t[4]; v = rs.uniform(.9, 1.08); c = [round(min(255, 235 * v * rs.uniform(.97, 1.03))) for _ in range(3)]
        P.setdefault(name, []).append([round(t[1], 2), round(t[2] - (0 if k != 'lantern' else 0), 2), round(t[3], 2), round(s, 3), round(t[5] if k == 'lantern' else 0, 2)] + c)
    rr = np.random.RandomState(9); x, z = rr.uniform(-52, 52, 1500), rr.uniform(-35, 32, 1500); ok = (PL.inland(x, z) > 4.6) & (PL.river(x, z) > 1.2) & (PL.road(x, z) > 2.3) & (land(x, z) < 6)
    P['tuft0'] = [[round(float(a), 2), round(Y(a, b), 2), round(float(b), 2), round(float(rr.uniform(.9, 1.5)), 2), 0, 225, 245, 215] for a, b in list(zip(x[ok], z[ok]))[:330]]; return P
gm = ground_mesh(); gm.hide_render = False
if ONLY in ('', 'view', 'land'): carpet()
pic = join('pic') if 'pic' in PARTS else None
buildings(); wo = join(W); mt_ = models(); PLANTS = plants(); hide = [wo]
for name, L in PLANTS.items():
    if name in ('tuft0',): continue
    for x, y, z, s, r, *c in L: q = twin(MODELS[name][0], 0, 0, 0); q.matrix_world = TO @ M(x, y, z, 0, r, 0, s) @ Matrix.Translation([-v for v in MODELS[name][1]]) @ TO.inverted(); hide.append(q) if name not in SMALL else 0; q.color = [v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4 for v in (a / 255 for a in c)] + [1]
tiles = []
for i, p in enumerate(WP): lathe(M(p[0], p[1], p[2], 0, 0), [(1.2 if i else 1.8, -.62), (1.08 if i else 1.6, 0), (0, 0)], 'stone', 8, 'tl')
tl = join('tl'); hide.append(tl); sea = None
sun((-.58, .7, .42), '#ffedc8', 3.1, .05); sky('#a9ccff', '#d8e4c8', 1.05); EXP = 1.0
if ONLY == 'view':
    for n, a in (('over', (0, 0, -3, 88, .78)), ('port', (10, 1.5, 14, 24, .6)), ('castle', (4, 3, -14, 26, .55)), ('village', (-30, 1.5, 5, 26, .55)), ('fair', (31, 2, 5, 26, .55))):
        if len(sys.argv) > 4 and n not in sys.argv[4]: continue
        x, y, z, d, el = a; dd = d / 2 / math.tan(.33); kit.look((x, y + math.sin(el) * dd, z + math.cos(el) * dd), (x, y, z), math.degrees(.66), OUT + '/v_' + n, 1280, 720, EXP, 20)
    sys.exit()
if ONLY == 'models': kit.look((232, 26, 44), (232, 0, -8), 42, OUT + '/v_models', 1600, 900, EXP, 32); sys.exit()
def two(f):
    shine(False, True); a = f(); shine(True, False); b = f(); shine(True, True); return a, b
def under(a, b):
    """the black feet of houses and squares get the colour of the ground beside them: whatever moves there takes its light from it"""
    from scipy import ndimage as nd
    k = nd.binary_dilation((a[..., :3] + b[..., :3]).max(-1) < .035, iterations=2); i = nd.distance_transform_edt(k, return_distances=False, return_indices=True); return a[i[0], i[1]], b[i[0], i[1]]
if ONLY in ('', 'land'):
    J = {}; mt_.hide_render = True
    for o, _ in MODELS.values(): o.hide_render = True
    for n, x0, x1 in (('landW', -57, 0), ('landE', 0, 57)): a, b = two(lambda: kit.camera(x0, x1, -39, 35, int(2048 * Q * 57 / 74), int(22 * max(Q, .4)), hide, OUT + f'/{n}.exr')); a, b = under(a, b); u = daylight(a, b, EXP, 1.0); z = int(2048 * Q) // 2 * 2; u = np.dstack([np.asarray(Image.fromarray(u[..., i]).resize((z, z), Image.LANCZOS)) for i in range(4)]); J[n] = store2(u, 80)
    json.dump(J, open(OUT + '/land.json', 'w')); mt_.hide_render = False
    for o, _ in MODELS.values(): o.hide_render = False
if ONLY in ('', 'props'):
    kit.VIEW[:] = [Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e))) for a in (-1.25, -.6, 0, .6, 1.25) for e in (.15, .6, 1.1)]; kit.cull(wo, -9); kit.thin(wo, 46000)
    for n, (o, _) in MODELS.items():
        if not n.startswith(('palm', 'tuft', 'tulip', 'daisy', 'lantern')): kit.cull(o, -9)
    objs = [wo] + [o for o, _ in MODELS.values()]; w = lambda n: 1 if n == W else .55 if n.endswith('_f') else 1.3 if n in SMALL else 1.15; z = int(2048 * Q); s = int(22 * max(Q, .4))
    shine(False, True); a = kit.bake(objs, z, s, weight=w); shine(True, False); b = kit.rebake(objs, z, s); shine(True, True); al = a[..., 3:]; A_, B_ = tidy(a), tidy(b); json.dump({'props': store2(daylight(A_, B_, EXP), 66)}, open(OUT + '/props.json', 'w'))
    # the land that the game draws: few triangles where it is flat, cut into squares of the map; its picture is laid on from above
    d = gm.modifiers.new('d', 'DECIMATE'); d.ratio = (13000 if Q > .5 else 13000) / (len(gm.data.polygons) * 2); gm.data.materials.clear(); bpy.context.view_layer.objects.active = gm; bpy.ops.object.modifier_apply(modifier='d'); CELL = 14.25; out = {}
    def cells(o, tag, uv=None):
        bm0 = bmesh.new(); bm0.from_mesh(o.data)
        for x in [i * CELL for i in range(-4, 5)]: bmesh.ops.bisect_plane(bm0, geom=bm0.verts[:] + bm0.edges[:] + bm0.faces[:], plane_co=(x, 0, 0), plane_no=(1, 0, 0)) if uv else 0
        B = {}
        for f in bm0.faces:
            if uv and max(v.co.z for v in f.verts) < -2.3: continue
            c = f.calc_center_median(); B.setdefault((math.floor(c.x / CELL), math.floor(-c.y / CELL)), []).append(f.index)
        bm0.faces.index_update(); me0 = bpy.data.meshes.new('c'); bm0.to_mesh(me0); bm0.free(); [me0.materials.append(m) for m in o.data.materials]
        B = {}; cc = np.empty(len(me0.polygons) * 3, 'f'); me0.polygons.foreach_get('center', cc); cc = cc.reshape(-1, 3)
        for i, c in enumerate(cc): B.setdefault((math.floor(c[0] / CELL), math.floor(-c[1] / CELL)), []).append(i)
        for (i, j), F in B.items():
            bm = bmesh.new(); bm.from_mesh(me0); keep = set(F); bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.index not in keep or uv and max(v.co.z for v in f.verts) < -2.3], context='FACES')
            if not bm.faces: bm.free(); continue
            me = bpy.data.meshes.new('c'); bm.to_mesh(me); bm.free(); [me.materials.append(m) for m in o.data.materials]
            if uv:
                e = i >= 0; L = me.uv_layers.new(name='UVMap') if not me.uv_layers else me.uv_layers[0]
                for lp in me.loops: v = me.vertices[lp.vertex_index].co; L.data[lp.index].uv = ((v.x + (0 if e else 57)) / 57, 1 - (-v.y + 39) / 74)
            q = bpy.data.objects.new('c', me); out[f'{tag}{"E" if uv and i >= 0 else "W" if uv else ""}_{i}_{j}'] = (q, (0, 0, 0))
    cells(gm, 'land', True); cells(wo, 'w'); out.update(MODELS); kit.binary(out, OUT + '/party.bin'); json.dump(PLANTS, open(OUT + '/plants.txt', 'w'), separators=(',', ':'))
