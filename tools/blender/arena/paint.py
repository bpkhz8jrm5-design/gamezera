"""ZERA! PAINT: six floating decks, photographed with the game's own slanted camera so the picture lies exactly under the karts.
   python paint.py out_dir quality(0..1) [0..5 | 0m..5m (only the water mask) | sprites]      0 harbour, 1 candy, 2 ice, 3 neon, 4 space, 5 volcano"""
import sys, os, json, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit, props; from kit import *; from props import *
OUT = sys.argv[1]; Q = float(sys.argv[2]); os.makedirs(OUT, exist_ok=True); A = sys.argv[3]
TH = math.radians(50); SN, CSN = math.sin(TH), math.cos(TH)                       # the same angle as in paint.html
BND = [[2.8, .65], [13.2, .65], [14.15, 1.24], [15, 6.9], [13.98, 8.02], [2.02, 8.02], [1, 6.9], [1.85, 1.24]]; PADS = [[2.8, 1.55], [13.2, 1.55], [2.65, 7.1], [13.35, 7.1]]; COLS = ['#ff8016', '#00d4c3', '#942fea', '#ff2340']
U0, U1, V0, V1 = -3.2, 19.2, -1.2, 10.2; P2 = [Vector((u, v / SN)) for u, v in BND]; sc = start(); paints(1 if A == '2' else 0); props.GR[0] = 'static'; WL = -1.0; I = M()
def shoot(cu, cv, w, h, px, samples, out, clear=False):
    """w times h units of the picture around the point (cu, cv) of the floor"""
    c = bpy.data.cameras.new('c'); c.type = 'ORTHO'; c.ortho_scale = max(w, h); c.clip_end = 200; o = bpy.data.objects.new('c', c); sc.collection.objects.link(o); e = Vector((0, SN, CSN)); o.location = TO @ (Vector((cu, 0, cv / SN)) + e * 60); o.rotation_euler = (TO @ e).to_track_quat('Z', 'Y').to_euler(); sc.camera = o
    r = sc.render; r.resolution_x = px; r.resolution_y = round(px * h / w); r.film_transparent = clear; r.image_settings.file_format = 'OPEN_EXR'; r.image_settings.color_mode = 'RGBA'; sc.cycles.samples = samples; sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = .03; sc.cycles.use_denoising = True; r.filepath = out; bpy.ops.render.render(write_still=True)
    i = bpy.data.images.load(out); i.colorspace_settings.name = 'Non-Color'; a = kit._px(i).copy(); bpy.data.images.remove(i); return a
def inside(x, z, grow=0):
    return all((b.x - a.x) * (z - a.y) - (b.y - a.y) * (x - a.x) > -grow * (b - a).length for a, b in zip(P2, P2[1:] + P2[:1]))
def pool(name, deep, light, line, glow=0, scale=.55, w1=.05, rough=.12, amt=.8):
    """water, syrup or lava: two nets of light over a deep colour"""
    m = bpy.data.materials.new(name); m.use_nodes = True; k = kit.N(m); k.n.clear(); pos = k.add('NewGeometry').outputs['Position']; n0 = k.add('TexNoise', {'Vector': pos, 'Scale': .5, 'Detail': 4}); wp = k.add('VectorMath', {0: pos, 1: k.add('VectorMath', {0: n0.outputs[1], 'Scale': 1.6}, operation='SCALE').outputs[0]}, operation='ADD').outputs[0]
    e1 = k.add('TexVoronoi', {'Vector': wp, 'Scale': scale}, feature='DISTANCE_TO_EDGE').outputs[0]; e2 = k.add('TexVoronoi', {'Vector': wp, 'Scale': scale * 1.9}, feature='DISTANCE_TO_EDGE').outputs[0]; f1 = k.math('SUBTRACT', 1, k.ramp(e1, 0, w1)); f2 = k.math('SUBTRACT', 1, k.ramp(e2, 0, w1 * .8))
    c = k.mix(k.ramp(n0.outputs[0], .3, .7), lin(deep), lin(light)); c = k.mix(k.math('MULTIPLY', f2, amt * .45), c, lin(line)); c = k.mix(k.math('MULTIPLY', f1, amt), c, lin(line)); b = k.add('BsdfPrincipled', {'Base Color': c, 'Roughness': rough, 'Specular IOR Level': .6})
    h = k.add('TexNoise', {'Vector': wp, 'Scale': 2.2, 'Detail': 4}).outputs[0]; k.l.new(k.add('Bump', {'Height': h, 'Strength': .35, 'Distance': .12}).outputs[0], b.inputs['Normal'])
    if glow: k.l.new(c, b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = glow
    k.l.new(b.outputs[0], k.add('OutputMaterial').inputs[0]); kit.MATS[name] = m; box(M(8, WL - .1, 6), (60, .2, 50), name, 0, 'static')
def tiles(w, d, mts, gap=.03, h=.1, r=.03, shift=.5, wob=.004, seg=2, rnd=0, f=None):
    """the floor: rows of parts, only where the deck is"""
    z = P2[0].y - .1; j = 0
    while z < P2[4].y + .1:
        x = .6 - (j % 2) * w * shift - (U(0, w) if rnd else 0)
        while x < 15.4:
            l = w * (U(.75, 1.3) if rnd else 1)
            if any(inside(x + l * a, z + d * b, .02) for a in (0, .25, .5, .75, 1) for b in (0, .5, 1)): box(M(x + l / 2, -h / 2 + U(-wob, wob), z + d / 2), (l - gap, h, d - gap), mts[R.randrange(len(mts))] if not f else f(j, round(x / w)), r, 'floor', seg)
            x += l
        z += d; j += 1
def cut():
    """floor parts end at the rim"""
    for o in kit.PARTS['floor']:
        bm = bmesh.new(); bm.from_mesh(o.data)
        if any(not inside(v.co.x, -v.co.y) for v in bm.verts):
            for a, b in zip(P2, P2[1:] + P2[:1]): d = (b - a).normalized(); bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(a.x, -a.y, 0), plane_no=(d.y, d.x, 0), clear_outer=True)
        bm.to_mesh(o.data); bm.free()
def deck(side, beam, post, bolt, stripe=None, light=None, w=.3, h=.2, hexa=6):
    """body, rim with bolts and corner posts; stripe = two materials for the warning marks, light = lamps along the rim"""
    c = Vector((8, 5.6)); out = lambda p, k: p + (p - c).normalized() * k; Pt = [out(p, .1) for p in P2]; bm = bmesh.new(); f = bm.faces.new([bm.verts.new((p.x, -.12, p.y)) for p in Pt]); e = bmesh.ops.extrude_face_region(bm, geom=[f]); [setattr(v.co, 'y', -.95) for v in e['geom'] if isinstance(v, bmesh.types.BMVert)]; bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); put(bm, I, side, 'static')
    for i, (a, b) in enumerate(zip(P2, P2[1:] + P2[:1])):
        d = b - a; l = d.length; t = d / l; nrm = Vector((t.y, -t.x)); ry = -math.atan2(t.y, t.x); n = max(1, round(l / 1.7)); g = lambda s, o_, y: M(a.x + t.x * s + nrm.x * o_, y, a.y + t.y * s + nrm.y * o_, 0, ry)
        for j in range(n):
            s = (j + .5) / n * l; box(g(s, w / 2, 0), (l / n - .025, h * 2, w), beam, .045, 'static', 3, .004); box(g(s, w / 2 + .05, -.5), (l / n - .04, .5, w - .02), side, .04, 'static', 2, .01)
            for q in (-1, 1): ball(g(s + q * (l / n / 2 - .13), w / 2, h) @ M(s=(.045, .035, .045)), bolt, 'static', 2)
            if light: q = light[(i + j) % len(light)]; lathe(g(s, w / 2, h - .01), [(.085, 0), (.09, .03), (.07, .035)], post, 16, 'static'); ball(g(s, w / 2, h + .02) @ M(s=(.062, .045, .062)), q, 'static', 2)
        if stripe and l > 3:
            for u in (.24, .76): [box(g(u * l + (k - 4) * .16, w / 2, h - .004), (.09, .02, w * .92), stripe[k % 2], .004, 'static', 1) for k in range(9)]
    for i, p in enumerate(P2): q = out(p, w * .5); lathe(M(q.x, -.9, q.y, 0, .3), [(.24, 0), (.24, 1.12), (.2, 1.17), (0, 1.17)], post, hexa, 'static'); ball(M(q.x, .27, q.y, s=(.07, .05, .07)), bolt, 'static', 2)
def pads(metal, glow=.0):
    for (u, v), c in zip(PADS, COLS):
        n = 'pad' + c; mat(n, c, c, rough=.3, spec=.5, glow=glow); O = lambda w, h: [(-w + h * .5, -h), (w - h * .5, -h), (w, -h * .5), (w, h * .5), (w - h * .5, h), (-w + h * .5, h), (-w, h * .5), (-w, -h * .5)]; m = M(u, .012, v / SN, -tau / 4); plate(m, O(.52, .5), .05, metal, 'floor2', .015); plate(m @ M(z=.02), O(.44, .42), .04, n, 'floor2', .015); plate(m @ M(z=.035), O(.27, .25), .04, 'white', 'floor2', .01)
def flat(pts, mt, x=8, z=4.5 / SN, y=.004, h=.012, ry=0, r=0): return plate(M(x, y, z, -tau / 4, ry), pts, h, mt, 'floor2', r)
def hoop(r0, r1, mt, n=72, x=8, z=4.5 / SN):
    for i in range(n): a, b = i / n * tau, (i + 1.02) / n * tau; flat([(math.cos(a) * r0, math.sin(a) * r0), (math.cos(a) * r1, math.sin(a) * r1), (math.cos(b) * r1, math.sin(b) * r1), (math.cos(b) * r0, math.sin(b) * r0)], mt, x, z)
def at(fn, u, v, s=1, ry=0, y=WL, *a, **k): fn(M(u, y, (v + y * CSN) / SN, 0, ry, 0, s), *a, **k)          # the foot is seen at (u, v)
def stars(n, y0=-26, cols=('white', 'sky', 'rose')):
    for i in range(n): s = U(.012, .035) * (2 if i % 17 == 0 else 1); ball(M(U(U0 - 1, U1 + 1), y0, U(V0 - 1, V1 + 1) / SN + y0 * CSN / SN, s=s), 'st' + cols[i % 3], 'static', 1)

def harbour():
    mat('lw', '#f6d49e', '#dcae74', 'wood', scale=.8); mat('lw2', '#eec88e', '#cf9f66', 'wood', scale=.8); mat('lw3', '#fbdfb2', '#e6be88', 'wood', scale=.8); mat('ink', '#5f98a4', '#4c8492'); mat('ink2', '#eaa05c', '#d98a48'); mat('steel', '#c9b8a2', '#9b8a78', 'stone', rough=.5)
    pool('water', '#0a5a66', '#12808a', '#58d6cc', rough=.1, amt=.55); tiles(2.6, .62, ('lw', 'lw2', 'lw3', 'lw'), rnd=1, gap=.035)
    for z in np.arange(1.0, 10.4, .62): [ball(M(x, .0, z + q, s=(.025, .012, .025)), 'wood2', 'floor', 1) for x in np.arange(1.2 + (z * 1.7) % 1.1, 15, 1.9) for q in (-.17, .17) if inside(x, z + q, -.1)]
    hoop(1.62, 1.72, 'ink'); hoop(1.42, 1.46, 'ink')
    for i in range(8): a = i / 8 * tau; l = 1.38 if i % 2 == 0 else .92; [flat([(0, 0), (s * .17, .24), (0, l)][::s], 'ink' if (i % 2 == 0) == (s > 0) else 'ink2', ry=a, y=.006) for s in (-1, 1)]
    deck('wood2', 'steel', 'steel', 'iron', ('yellow', 'dark')); pads('steel')
    for u, v, r in ((3.6, 8.75, .42), (12.4, 8.75, .42), (.55, 3.6, .4), (15.55, 4.6, .4), (.2, 5.9, .36)): ring(M(u, -.45, (v - .45 * CSN) / SN, tau / 4 if v > 8 else 0, 0 if v > 8 else 0, 0 if v > 8 else tau / 4 - .5), 0, 0, 0, r * .8, .13, 'dark', n=24, k=10)
    D = WL + .75
    for u, v, w, d in ((-1.3, .9, 4.2, 2.6), (17.4, .8, 4.4, 2.6), (-1.5, 8.9, 4.4, 2.8), (17.6, 9.0, 4.2, 2.8)): at(dock, u, v, 1, 0, D - .1, w, d)
    for f, u, v, s, ry, *a in ((lamppost, .35, .3, 1, 0), (bucket, -.2, 1.35, .75, .3, COLS[0]), (bucket, -.85, 1.6, .7, 1, COLS[1]), (crate, -1.7, .7, .9, .3), (crate, -2.6, .9, .8, .8), (crate, -1.9, .1, .7, -.1), (coil, -1.8, 1.7, 1, 0), (barrel, -2.9, 1.8, .8, 0), (lamppost, 15.5, -.1, 1, 0), (barrel, 16.5, .3, .9, 0), (barrel, 17.1, .7, .8, 0), (crate, 18.1, .5, 1, .3), (bucket, 17.8, 1.7, .75, 0, COLS[2]), (tyre, 18.8, 1.6, 1, 0),
                           (lamppost, -.5, 8.0, 1, 0), (bucket, .15, 9.1, .8, .5, COLS[2]), (coil, -.7, 9.5, 1.2, 0), (crate, -1.8, 8.6, 1, -.3), (barrel, -2.7, 9.1, .9, 0), (crate, -2.6, 8.0, .8, .4), (lamppost, 16.3, 8.1, 1, 0), (bucket, 15.95, 9.2, .8, 0, COLS[3]), (tyre, 17.0, 9.5, 1.1, 0), (tyre, 17.0, 9.2, 1.0, 0), (crate, 18.0, 8.8, 1, .4), (barrel, 18.9, 9.2, .9, 0)): at(f, u, v, s, ry, D, *a)
    for u, v, ry, c in ((-1.7, 5.4, .3, 'red'), (17.8, 5.6, -.35, 'blue')):                     # rowing boats
        m = M(u, WL + .05, (v + WL * CSN) / SN, 0, ry + tau / 4 * 0, 0, 1.15); rows = [[(math.cos(a) * w * (1 if abs(t) < .02 else 1) , .34 * (abs(t) ** 2.4) + (.42 if k in (0, 8) else .42 * abs(math.cos(a)) ** 3), t * 1.35) for k, a in enumerate(np.linspace(0, math.pi, 9)) for w in (.62 * math.sqrt(max(.0004, 1 - abs(t) ** 2.6)),)] for t in np.linspace(-1, 1, 15)]; sheet(m, rows, c, .06); [T(m, [r_[k] for r_ in rows], .05, 'cream', 6) for k in (0, 8)]; [B(m, 0, .3, z, 1.05 - abs(z) * .3, .06, .26, 'plank') for z in (-.55, .1, .7)]; T(m, [(-.9, .5, .5), (.5, .46, -.5)], .035, 'wood3', 6)
    sky('#cfe6ff', '#4a7c8c', .75); kit.sun((-.45, .85, -.4), '#fff0d2', 2.5, .06); return 1.06
def candy():
    mat('w1', '#ffe9ef', '#ffd3e0', 'cloth'); mat('w2', '#fff4e4', '#ffe2c6', 'cloth'); mat('w3', '#ffdce8', '#ffc4d8', 'cloth'); mat('swirl', '#ff9dc2', '#ff86b2'); mat('bar', '#ffb6d4', '#f58fbd', rough=.35, spec=.5)
    pool('syrup', '#a01450', '#c42468', '#ff8ab8', rough=.08, amt=.45); tiles(1.4, 1.17, ('w1',), gap=.05, h=.14, r=.07, seg=3, f=lambda j, i: ('w1', 'w2', 'w3', 'w2')[(i + j * 2) % 4]); sp = [(U(1, 15), U(.8, 10.5)) for _ in range(150)]; [T(I, [(x, .002, z), (x + math.cos(a) * .1, .002, z + math.sin(a) * .1)], .016, CC[i % 6], 5) for i, (x, z) in enumerate(sp) for a in (U(0, 6),) if inside(x, z, -.15)]
    for k in range(10): o = [(math.cos(k * .6283 + q * 1.5) * q * 1.62, math.sin(k * .6283 + q * 1.5) * q * 1.62) for q in np.linspace(.02, 1, 14)]; p = [(math.cos((k + 1) * .6283 + q * 1.5) * q * 1.62, math.sin((k + 1) * .6283 + q * 1.5) * q * 1.62) for q in np.linspace(1, .02, 14)]; flat(o + p, 'swirl' if k % 2 else 'w2', y=.006)
    hoop(1.62, 1.75, 'swirl'); deck('choco', 'bar', 'white', 'yellow', ('red', 'white'), hexa=20); pads('icing')
    D = WL + .6
    for u, v, w, h in ((-1.2, 1.0, 2.6, 1.5), (17.3, .9, 2.7, 1.5), (-1.3, 9.0, 2.6, 1.5), (17.4, 9.1, 2.6, 1.6), (-2.4, 5, 1.3, .9), (18.4, 5, 1.3, .9)): m = M(u, WL - .2, (v + D * CSN) / SN, s=(w, 1, h)); L(m, 0, 0, 0, [(1, 0), (1, .6), (.97, .72), (.9, .78), (0, .8)], 'biscuit', 48, f=lambda a, y: 1 + .04 * math.sin(a * 9)); L(m, 0, .66, 0, [(1.0, 0), (.99, .12), (.92, .17), (0, .17)], 'icing', 60, f=lambda a, y: 1 + .035 * math.sin(a * 13) - .02)
    for f, u, v, s, ry, *a in ((chut, -1.8, 1.0, .95, .35), (lolly, .1, 1.1, .8, .1), (cup, -.45, 1.75, .6, 0, 'mint'), (cane, -3, 1.6, .8, 0), (donut, .55, .35, .8, 0), (cup, 16.0, 1.1, .72, 0), (ctree, 17.2, .6, .95, 0), (maca, 18.5, 1.2, .75, 0), (cane, 15.6, .2, .75, .3), (donut, 17, 1.8, .8, 0, 'mint'), (cone, -.2, 8.9, .8, 0), (choc, -1.8, 9.2, .85, 0), (donut, -.6, 9.8, .8, 0), (lolly, -2.9, 8.9, .9, 0, 'sky'), (lolly, .55, 9.4, .6, 0, 'mint'), (maca, 16.0, 9.2, .7, 0), (bear, 17.0, 9.3, .75, -.2), (cup, 18.2, 9.4, .8, 0), (cane, 17.9, 8.6, .8, 0), (donut, 15.6, 9.7, .75, 0, 'yellow'), (lolly, -2.3, 5.0, .85, .2, 'orange'), (cup, 18.4, 5.0, .8, 0, 'lilac')): at(f, u, v, s, ry, D + .16, *a)
    for i in range(16): u, v = (U(-3, .2) if i % 2 else U(15.8, 19)), U(2.6, 7.6); S(I, u, WL, (v + WL * CSN) / SN, .22, .12, .22, CC[i % 6])
    sky('#ffe6f6', '#b04a80', .85); kit.sun((-.45, .85, -.4), '#fff0dc', 2.2, .08); return 1.03
def iceland():
    mat('i1', '#e6f1fc', '#c4dcf4', 'ice', scale=.5, rough=.3); mat('i2', '#d8e8f8', '#b4d0ee', 'ice', scale=.6, rough=.3); mat('i3', '#f4f9ff', '#dbe9f8', 'snow'); mat('fl', '#7fb2e6', '#6aa0da'); mat('steel', '#b8cbe4', '#8aa4c8', 'stone', snow=.55, rough=.5); mat('side', '#6d8fc4', '#46669c', 'stone')
    pool('water', '#0a3c8c', '#1458b0', '#7cc8ff', rough=.08, amt=.5); tiles(2.4, .78, ('i1', 'i2', 'i3', 'i1'), rnd=1, gap=.03, h=.12, r=.03)
    for k in range(6):
        a = k * tau / 6; flat([(-.05, 0), (.05, 0), (.05, 1.5), (0, 1.62), (-.05, 1.5)], 'fl', ry=a, y=.006); [flat([(0, y), (s * q, y + q), (s * q, y + q + .13), (0, y + .13)][::s], 'fl', ry=a, y=.006) for y, q in ((.55, .28), (.98, .34)) for s in (-1, 1)]
    hoop(1.72, 1.8, 'fl'); deck('side', 'steel', 'steel', 'iron', ('blue', 'white')); pads('steel')
    for i in range(46): a = U(0, tau); i_ = R.randrange(8); p, q = P2[i_], P2[(i_ + 1) % 8]; u = R.random(); c = p.lerp(q, u); n = (q - p).normalized(); S(I, c.x + n.y * .16, .19, c.y - n.x * .16, U(.12, .4) if abs(n.x) > .9 else .16, .06, .15 if abs(n.x) > .9 else U(.15, .4), 'snow', wob=.12)
    for i in range(26): x = 1.6 + i * .5; S(I, x + U(-.1, .1), -.32, 10.98, .05, U(.12, .32), .05, 'crystal') if x < 14 else 0
    D = WL + .5
    for u, v, w, h in ((-1.3, 1.0, 2.7, 1.7), (17.3, 1.0, 2.7, 1.7), (-1.4, 9.0, 2.7, 1.6), (17.5, 9.0, 2.7, 1.6)): S(M(u, WL - .1, (v + D * CSN) / SN), 0, 0, 0, w, .62, h, 'snow', wob=.09, sub=5)
    for i in range(12): u, v = (U(-3, .1) if i % 2 else U(15.9, 19)), U(3, 7.2); L(M(u, WL - .05 + U(0, .06), (v + WL * CSN) / SN, 0, U(0, 6)), 0, 0, 0, [(U(.3, .6), 0), (.4, .14), (.36, .18), (0, .18)], 'i3', 7)
    for f, u, v, s, ry, *a in ((cabin, -1.9, 1.1, 1.05, .35), (pine, .0, .5, 1.0, 0), (pine, -3.1, .4, 1.1, 0), (crate, -.5, 1.8, .6, .3), (lamppost, .55, 1.0, .85, 0), (cabin, 17.6, .9, 1.05, -.35), (pine, 16.0, .4, 1.05, 0), (pine, 19, .5, 1.0, 0), (bucket, 16.2, 1.8, .6, 0, COLS[1]), (bucket, 16.8, 2.0, .6, 0, COLS[3]), (snowman, -.6, 9.2, .95, .3), (pine, -2.0, 8.5, 1.1, 0), (pine, -3.0, 9.2, 1, 0), (crate, .4, 9.7, .6, .4), (crate, -1.6, 9.7, .7, -.2), (ice, 16.1, 9.3, .75, 0), (pine, 17.2, 8.6, 1.1, 0), (pine, 18.7, 9.1, 1.1, 0), (snowman, 17.6, 9.7, .7, -.3, 'blue'), (ice, -2.2, 5, .7, 0), (ice, 18.2, 5.2, .75, 0)): at(f, u, v, s, ry, D, *a)
    sky('#d4e6ff', '#3a62a8', .8); kit.sun((-.45, .85, -.4), '#fff4e2', 2.0, .08); return 1.02
def neon():
    mat('n1', '#2b2d5e', '#22244e', rough=.35, spec=.5); mat('n2', '#33356c', '#292b5a', rough=.35, spec=.5); mat('hull', '#6a52b0', '#46367e', rough=.4, spec=.5); mat('cy', '#3adfff', '#3adfff', glow=1.1); mat('mg', '#ff4fd8', '#ff4fd8', glow=1.1); mat('vi', '#8a5cff', '#8a5cff', glow=1.0); mat('seam', '#3f6cff', '#7a4cff', glow=.55); mat('ye', '#ffd23f', '#ffd23f', glow=1); mat('tw', '#241a4e', '#181038', rough=.4, spec=.5)
    pool('water', '#0c0634', '#180c54', '#6a3cf0', rough=.06, amt=.5, glow=.15); box(M(8, -.14, 5.8), (13.7, .1, 9.4), 'seam', 0, 'floor'); tiles(1.6, 1.175, ('n1', 'n2', 'n1'), gap=.045, h=.1, r=.035, shift=0, seg=3)
    hoop(1.66, 1.75, 'cy'); S5 = star(1.42, .6); [flat([a, b, (b[0] * .9, b[1] * .9), (a[0] * .9, a[1] * .9)], 'mg', y=.006) for a, b in zip(S5, S5[1:] + S5[:1])]
    deck('tw', 'hull', 'hull', 'iron', ('yellow', 'dark'), ('cy', 'mg')); pads('hull', .25)
    for i, (a, b) in enumerate(zip(P2, P2[1:] + P2[:1])): d = (b - a).normalized(); n = Vector((d.y, -d.x)); m_ = ('cy' if (a.x + b.x) / 2 < 8 else 'mg') if i not in (0, 4) else None; k = 1 if m_ else 2; [T(I, [(a.lerp(b, j / k).x + n.x * .02, .13, a.lerp(b, j / k).y + n.y * .02), (a.lerp(b, (j + 1) / k).x + n.x * .02, .13, a.lerp(b, (j + 1) / k).y + n.y * .02)], .035, m_ or ('cy', 'mg')[(j == 0) == (i == 4)], 8) for j in range(k)]
    H = WL
    for side in (0, 1):
        for i in range(15):
            u = (U(-3.4, -.7) if side == 0 else U(16.7, 19.4)); v = i * .78 - .8; w, d, h = U(.7, 1.2), U(.6, 1.0), U(.5, 1.7); z = (v + H * CSN) / SN; B(I, u, H + h / 2, z, w, h, d, 'tw', .05); c = ('cy', 'mg', 'vi', 'ye')[i % 4]
            [B(I, u + (k - 1) * w * .28, H + .2 + j * .24, z + d / 2 + .01, w * .16, .11, .03, c if R.random() < .7 else 'n2', .01) for j in range(int((h - .1) / .24)) for k in range(3)]; ring(M(u, H + h + .02, z), 0, 0, 0, min(w, d) * .3, .03, c, n=20, k=5) if i % 3 else S(I, u, H + h + .12, z, .16, .16, .16, c)
    D = WL + .45
    for u, v in ((.1, .4), (15.9, .4), (.0, 9.1), (16.0, 9.1)): at(dock, u - (.3 if u < 8 else -.3), v, .8, 0, D - .1, 2.4, 2.0)
    for f, u, v, s, ry, *a in ((bucket, .2, 1.0, .7, 0, COLS[1]), (bucket, -.4, .8, .65, 0, COLS[3]), (bucket, 15.7, 1.0, .7, 0, COLS[2]), (crate, 16.4, .7, .7, .4), (bucket, .2, 9.4, .75, 0, COLS[0]), (coil, -.6, 9.5, .9, 0), (bucket, 15.8, 9.4, .75, 0, COLS[1]), (tyre, 16.5, 9.4, .9, 0)): at(f, u, v, s, ry, D, *a)
    for u, v, c in ((.45, .1, 'cy'), (15.55, .1, 'mg'), (.6, 8.9, 'mg'), (15.4, 8.9, 'cy')):       # neon palms
        m = M(u, D, (v + D * CSN) / SN); T(m, curve([(0, 0, 0), (.1, .7, 0), (0, 1.3, 0)]), .045, 'ye', 8); [T(m, curve([(0, 1.3, 0), (math.cos(a) * .3, 1.45, math.sin(a) * .3), (math.cos(a) * .6, 1.2, math.sin(a) * .6)]), .04, c, 7) for a in [i / 6 * tau + .3 for i in range(6)]]; lamp(u, D + 1.4, m.translation.z + .4, '#5fe0ff' if c == 'cy' else '#ff6ae0', 40, .3)
    for i in range(8): p = P2[i]; lamp(p.x + (8 - p.x) * .06, .5, p.y + (5.8 - p.y) * .08, '#58e4ff' if p.x < 8 else '#ff66dc', 34, .4)
    sky('#7a86ff', '#3a1a78', .62); kit.sun((-.45, .85, -.4), '#cdd4ff', 1.5, .1); lamp(8, 5, 5.8, '#aab4ff', 260, 2); return 1.12
def space():
    mat('p1', '#4d5da0', '#3d4b88', 'stone', scale=.4, rough=.4, spec=.5); mat('p2', '#5666ac', '#445392', 'stone', scale=.4, rough=.4, spec=.5); mat('hull', '#b9c3f0', '#8d98d4', rough=.35, spec=.6); mat('hd', '#39427c', '#2a3162', rough=.4); mat('cy', '#5fe0ff', '#5fe0ff', glow=1.1); mat('mg', '#ff7ae0', '#ff7ae0', glow=1.1); mat('or', '#ffb45f', '#ffb45f', glow=.9); [mat('st' + n, c, c, glow=3) for n, c in (('white', '#ffffff'), ('sky', '#a8dcff'), ('rose', '#ffc4ea'))]
    m = bpy.data.materials.new('deep'); m.use_nodes = True; k = kit.N(m); k.n.clear(); pos = k.add('NewGeometry').outputs['Position']; n1 = k.add('TexNoise', {'Vector': pos, 'Scale': .16, 'Detail': 7, 'Distortion': 1.4}).outputs[0]; n2 = k.add('TexNoise', {'Vector': k.add('VectorMath', {0: pos, 1: (40, 9, 3)}, operation='ADD').outputs[0], 'Scale': .13, 'Detail': 7, 'Distortion': 1}).outputs[0]
    c = k.mix(k.ramp(n1, .5, .78), lin('#070a28'), lin('#1f58b0')); c = k.mix(k.ramp(n2, .52, .78), c, lin('#7a2a9c')); k.l.new(k.add('Emission', {0: c, 1: 1}).outputs[0], k.add('OutputMaterial').inputs[0]); kit.MATS['deep'] = m; box(M(8, -30, -20), (90, .2, 90), 'deep', 0, 'static'); stars(420)
    tiles(2, 1.96, ('p1', 'p2', 'p1'), gap=.045, h=.12, r=.07, seg=3); [ball(M(x + a, .0, z + b, s=(.045, .02, .045)), 'hull', 'floor', 2) for j, z in enumerate(np.arange(P2[0].y - .1, 11, 1.96)) for x in np.arange(.6 - (j % 2), 15.4, 2) for a in (.2, 1.8) for b in (.2, 1.76) if inside(x + a, z + b, -.12)]
    hoop(1.0, 1.08, 'cy'); rg = [(math.cos(a) * 1.95 * math.cos(-.32) - math.sin(a) * .52 * math.sin(-.32), math.cos(a) * 1.95 * math.sin(.32) + math.sin(a) * .52) for a in np.linspace(-.42, 3.56, 50)]; [flat([a, b, (b[0] * .955, b[1] * .955 - .02), (a[0] * .955, a[1] * .955 - .02)], 'or', y=.007) for a, b in zip(rg, rg[1:])]
    deck('hd', 'hull', 'hull', 'iron', None, ('cy', 'mg'), hexa=8); pads('hull', .1); [box(M(x, -.65, 11.25), (1.0, .5, .5), 'hull', .12, 'static', 3) for x in (4.6, 8, 11.4)]; [lathe(M(x, -1.15, 11.3), [(.2, 0), (.34, .3)], 'cy', 20, 'static') for x in (4.6, 8, 11.4)]
    planet(I, -1.2, -5, 1.4 / SN - 5 * CSN / SN, 1.5, '#c8b8d8', '#8a7aa8'); planet(I, 17.6, -6, 2.0 / SN - 6 * CSN / SN, 1.75, '#ff9a5a', '#c24a78', 1); planet(I, -1.6, -8, 9.4 / SN - 8 * CSN / SN, 2.5, '#38c8d8', '#1c5aa8'); planet(I, 18.1, -4, 6.6 / SN - 4 * CSN / SN, .75, '#e0e4f4', '#98a0c4')
    for f, u, v, s, ry, *a in ((rocket, 16.6, 9.8, .95, -.5), (satellite, -1.9, 5.3, .85, .5)): at(f, u, v, s, ry, WL, *a)
    for i in range(22): u, v = (U(-3.2, .2) if i % 2 else U(15.9, 19.2)), U(-1, 10); s = U(.08, .3); S(I, u, -3, (v - 3 * CSN) / SN, s, s * .8, s, 'moon', 0, U(0, 6), wob=.35)
    sky('#b8c4ff', '#2a2a68', .6); kit.sun((-.45, .85, -.4), '#fff2e0', 2.3, .05); return 1.06
def lavaland():
    mat('b1', '#6d5866', '#54434f', 'stone', scale=.6); mat('b2', '#786272', '#5d4a58', 'stone', scale=.6); mat('b3', '#625060', '#4b3b48', 'stone', scale=.6); mat('rim', '#8a6c74', '#5e4650', 'stone'); mat('hot', '#ff8a2a', '#ff6414', glow=1.2); mat('hot2', '#ffbe4a', '#ff8a24', glow=1.0); mat('fl', '#c0683c', '#a8562f'); mat('fl2', '#dc8c4a', '#c87a3c')
    mat('crk', '#ff6a18', '#f04808', glow=.9)
    pool('lava', '#a81c06', '#ec4a0a', '#ffa834', glow=.8, scale=.42, w1=.11, rough=.5, amt=.85)
    for i in range(170):                                                              # cooled crust drifts on the lake
        u, v = U(-3.4, 19.4), U(-1.4, 10.4); s = U(.18, .62); lathe(M(u, WL - .03 + U(0, .05), (v + WL * CSN) / SN, 0, U(0, 6)), [(s, 0), (s * .96, .07), (s * .85, .1), (0, .1)], ('basalt', 'b3')[i % 2], R.choice((5, 6, 7)), 'static', f=lambda a, y: 1 + .16 * math.sin(a * 2 + s * 40))
    box(M(8, -.2, 5.8), (13.7, .1, 9.4), 'hot', 0, 'floor'); tiles(1.75, 1.2, ('b1', 'b2', 'b3', 'b1'), gap=.05, h=.16, r=.05, seg=2, wob=.006)
    for k in range(18):
        u, v, a = U(2, 14), U(1.3, 7.5), U(0, 6); P = [(u, .0, v / SN)]
        for i in range(8): b = a + (.65 if i % 2 else -.65) + U(-.3, .3); d = U(.08, .24); u += math.cos(b) * d; v += math.sin(b) * d * SN; P.append((u, .0, v / SN))
        if all(inside(p[0], p[2], -.2) for p in P): T(I, [(x, y - .022, z) for x, y, z in P], .05, 'dark', 5, lambda w: 1.1 - .7 * w); T(I, [(x, y - .002, z) for x, y, z in P], .02, 'crk', 5, lambda w: 1.3 - 1.1 * w)
    F = lambda k: [(x * k, y * k) for x, y in ((0, 1.7), (.3, .95), (.8, .45), (1.08, -.25), (.95, -.95), (.5, -1.3), (-.5, -1.3), (-.95, -.95), (-1.08, -.3), (-.85, .3), (-.55, .8), (-.35, .5))]; flat(F(.85), 'fl', y=.006, r=.0); flat([(x, y - .3) for x, y in F(.5)], 'fl2', y=.012); hoop(1.68, 1.78, 'fl')
    deck('basalt', 'rim', 'rim', 'dark', None, ('hot', 'hot2')); pads('rim')
    [T(I, [(a.lerp(b, .02).x, .06, a.lerp(b, .02).y), (a.lerp(b, .98).x, .06, a.lerp(b, .98).y)], .03, 'hot', 6) for a, b in zip(P2, P2[1:] + P2[:1])]
    for u, v, s, h in ((-.6, .7, .8, 1.6), (-2.5, 1.2, .9, 1.9), (16.8, .7, .8, 1.6), (18.6, 1.3, .9, 1.8), (-.9, 9.2, .8, 1.2), (-2.7, 8.6, .9, 1.8), (16.9, 9.3, .8, 1.2), (18.7, 8.7, .9, 1.8), (-2.8, 4.7, .6, 1.0), (18.9, 5.2, .6, 1.0)): at(hexes, u, v, s, 0, WL, .55, 11, 1.7, 'basalt', h)
    at(volcano, -1.4, 3.6, .62); at(volcano, 17.5, 3.9, .62)
    for u, v, s in ((.3, 1.3, .4), (15.7, 1.4, .4), (.2, 8.7, .4), (15.9, 8.9, .42)): at(sfire, u, v, s * 1.4, 0, WL + .35)
    for u, v in ((-1.5, 2.4), (17.5, 2.4), (-1.5, 6.8), (17.6, 6.9), (5, 9.6), (11, 9.6)): lamp(u, -.2, v / SN, '#ff7a30', 130, .8)
    sky('#ffc8a8', '#6a2a2c', .6); kit.sun((-.45, .85, -.4), '#ffe4c4', 2.2, .06); return 1.08
def sprites():
    """what stands on the decks (rows of four, 1.5 units a cell, foot at .5 / .68 of the cell) and the two mascots beside them"""
    r = .517; X = lambda c, w: c * 3 + 1.5; row = lambda i: i * 4.0; C4 = ('pink', 'choco', 'lilac', 'teal')
    for i in range(4):
        m = M(X(i, 0), 0, row(0)); L(m, 0, 0, 0, [(r * .6, 0), (r * .9, 0), (r, .07), (r, .2), (r * .97, .24), (r, .28), (r, .43), (r * .9, .5), (r * .66, .5), (r * .62, .4), (0, .38)], 'dark', 40); [B(m, math.sin(a) * r, .25, math.cos(a) * r, .1, .38, .06, 'dark', .02, ry=a) for a in [k / 22 * tau for k in range(22)]]; L(m, 0, .36, 0, [(r * .63, 0), (r * .62, .07), (r * .52, .11), (r * .3, .09), (r * .26, .13), (0, .15)], 'yellow', 32); [S(m, math.sin(a) * r * .43, .465, math.cos(a) * r * .43, .035, .02, .035, 'iron', sub=2) for a in [k / 6 * tau for k in range(6)]]
        donut(M(X(i, 0), 0, row(1), 0, i * 1.7, 0, (.84, .92, .84)), C4[i])
        c = ('red', 'blue', 'green', 'orange')[i]; m = M(X(i, 0), 0, row(2)); S(m, 0, .28, 0, r * .98, .33, r * .98, 'snow', sub=4); S(m, 0, .72, 0, .31, .28, .31, 'snow', sub=4); ring(m, 0, .56, 0, .25, .085, c, n=26, k=10); B(m, .18, .42, .37, .13, .3, .06, c, .03, rx=-.4, rz=.15); L(m, 0, .9, 0, [(.31, 0), (.32, .03), (.3, .055), (.2, .055), (.19, .3), (.17, .33), (0, .33)], 'dark', 28); ring(m, 0, .985, 0, .195, .03, c, n=24); [S(m, x, .8, .265, .036, .042, .03, 'black', sub=2) for x in (-.1, .1)]; [S(m, 0, y, .47 - (y - .3) * .5, .04, .04, .04, 'black', sub=2) for y in (.3, .43)]; L(m, 0, .73, .27, [(.055, 0), (.03, .13), (0, .24)], 'orange', 12, rx=1.4)
        a, b = (('nc', 'nm') if i % 2 else ('nm', 'nc')); m = M(X(i, 0), 0, row(3)); L(m, 0, 0, 0, [(r * .98, 0), (r, .05), (r * .9, .2), (r * .72, .3), (r * .72, .36), (0, .36)], 'hull', 40); ring(m, 0, .11, 0, r * .95, .05, a, n=40); ring(m, 0, .36, 0, r * .73, .055, b, n=36); L(m, 0, .36, 0, [(r * .6, 0), (r * .52, .1), (r * .32, .17), (0, .2)], 'purple', 32); plate(m @ M(0, .55, 0, -tau / 4 + .1), [(x * .19, y * .19) for x, y in star()], .06, 'ye', GR[0], .01)
        c1, c2, c3 = (('orange', 'cream', 'yellow'), ('sky', 'white', 'pink'), ('lilac', 'white', 'mint'), ('pink', 'rose', 'yellow'))[i]; m = M(X(i, 0), .46, row(4), -.22, 0, .38 if i % 2 else -.38); S(m, 0, 0, 0, .37, .37, .37, c1, sub=5); [L(m, 0, y, 0, [(math.sqrt(.376 ** 2 - y * y), 0), (math.sqrt(.376 ** 2 - (y + .07) ** 2), .07)], c2, 48, cap=False) for y in (-.1, .13)]; L(m, 0, 0, 0, [(.45, 0), (.47, .016), (.6, .016), (.62, 0), (.6, -.016), (.47, -.016), (.45, 0)], c3, 60, cap=False)
        m = M(X(i, 0), 0, row(5), 0, i * 1.9); L(m, 0, -.02, 0, [(r, 0), (r * .93, .12), (r * .72, .34), (r * .64, .5), (r * .56, .56), (r * .48, .5), (0, .46)], 'basalt', 14, f=lambda a, h: 1 + .05 * math.sin(a * 5 + i)); [S(m, math.sin(a) * r * .9, .05, math.cos(a) * r * .9, .12, .09, .1, 'basalt', wob=.3) for a in [k * .9 for k in range(7)]]; L(m, 0, .5, 0, [(r * .54, 0), (r * .36, .05), (0, .06)], 'flame2', 20)
        [T(m, curve([(math.sin(a) * r * .4, .55, math.cos(a) * r * .4), (math.sin(a) * r * .68, .48, math.cos(a) * r * .68), (math.sin(a + .15) * r * .8, .3, math.cos(a + .15) * r * .8), (math.sin(a) * r * .98, .06 + e, math.cos(a) * r * .98)]), .068, 'flame', 9) for a, e in ((.2, .0), (1.7, .16), (3.4, .05), (4.9, .18))]
    sky('#e4ecff', '#8a7c8c', .85); kit.sun((-.45, .85, -.4), '#fff0d8', 2.3, .08); W = 192; sheet_ = np.zeros((6 * W, 4 * W, 4), 'u1')
    # one long photograph, then cut into cells
    for j in range(6):
        a = shoot(6, row(j) * SN - .27, 12, 1.5, 8 * W, int(64 * Q) + 8, OUT + f'/s{j}.exr', True)
        for i in range(4): c = a[:, int(X(i, 0) / 12 * 8 * W) - W // 2:][:, :W]; al = np.clip(c[..., 3:], 0, 1); sheet_[j * W:(j + 1) * W, i * W:(i + 1) * W] = np.concatenate([film(c[..., :3] / np.maximum(al, .02), 1.06), (al * 255 + .5).astype('u1')], -1)
    JS = {'ob': store(sheet_, q=88)}; [o.select_set(False) for o in sc.objects]
    # mascots, seen from the front a little above
    for o in kit.PARTS.pop('static'): bpy.data.objects.remove(o)
    m = M(0, 0, 0, 0, .45); S(m, 0, .72, 0, .46, .56, .42, 'white', sub=4); S(m, 0, 1.52, .02, .36, .35, .34, 'white', sub=4); T(m, curve([(0, 1.5, .28), (0, 1.5, .58), (0, 1.36, .78)]), .13, 'yellow', 12, lambda u: 1.05 - .7 * u); T(m, curve([(0, 1.38, .3), (0, 1.34, .5), (0, 1.28, .6)]), .08, 'orange', 10, lambda u: 1 - .6 * u)
    for q in (-1, 1): S(m, q * .17, 1.62, .28, .1, .13, .07, 'white'); S(m, q * .17, 1.62, .34, .05, .075, .035, 'black'); S(m, q * .15, 1.65, .37, .018, .022, .01, 'cream'); S(m, q * .47, .78, -.02, .13, .42, .3, 'moon', rz=q * .25); T(m, [(q * .2, .25, .05), (q * .2, .05, .08)], .05, 'orange', 7); [S(m, q * .2 + k * .09, .04, .2, .055, .035, .16, 'orange', 0, k * .4) for k in (-1, 0, 1)]
    S(m, 0, 1.86, -.02, .36, .12, .34, 'purple', rz=.15); S(m, .05, 1.98, -.02, .05, .07, .05, 'purple'); ring(m, 0, 1.16, 0, .33, .09, 'purple', n=26, k=9); B(m, .22, .92, .42, .17, .42, .07, 'purple', .03, rx=-.1, rz=.2); [S(m, x, y, .4, .07, .06, .03, c) for x, y, c in ((-.1, .8, 'pink'), (.05, .55, 'yellow'), (-.18, .5, 'teal'))]; T(m, [(.5, .55, .32), (.66, 1.3, .36)], .035, 'wood3', 7); S(m, .69, 1.45, .37, .08, .16, .07, 'pink')
    buoy(M(4, 0, 0, 0, .3))
    for n, x, h in (('gull', 0, 2.3), ('buoy', 4, 2.0)): a = shoot(x, -h * CSN / 2 + .2, h * CSN * 1.05 + .5, h * CSN * 1.05 + .5, 256, 72, OUT + f'/{n}.exr', True); al = np.clip(a[..., 3:], 0, 1); JS[n] = store(np.concatenate([film(a[..., :3] / np.maximum(al, .02), 1.06), (al * 255 + .5).astype('u1')], -1), q=88)
    json.dump(JS, open(OUT + '/sprites.json', 'w'))
if A == 'sprites':
    mat('hull', '#5a489c', '#3c2f70', rough=.4, spec=.5); mat('nc', '#35e8ff', '#35e8ff', glow=1); mat('nm', '#ff4fd8', '#ff4fd8', glow=1); mat('ye', '#fff0a0', '#fff0a0', glow=1); sprites(); sys.exit()
n = int(A.strip('m')); E = (harbour, candy, iceland, neon, space, lavaland)[n](); cut(); w, h = U1 - U0, V1 - V0
def wet_mask():
    """where the water is seen, as a small soft picture: the game lets its light move only there"""
    W, H = 448, 228; dg = bpy.context.evaluated_depsgraph_get(); dg.update(); e = Vector((0, SN, CSN)); d = (TO @ -e).normalized(); al = np.zeros((H, W, 4), 'u1'); al[..., :3] = 255
    for j in range(H):
        for i in range(W): hit = sc.ray_cast(dg, TO @ (Vector((U0 + (i + .5) / W * w, 0, (V0 + (j + .5) / H * h) / SN)) + e * 60), d); al[j, i, 3] = 255 * (hit[0] and hit[4].data.materials[0].name in ('water', 'syrup', 'lava'))
    a = Image.fromarray(al); a.putalpha(a.getchannel('A').filter(__import__('PIL.ImageFilter', fromlist=['x']).GaussianBlur(1.2))); json.dump({f'm{n}': store(np.array(a), q=60)}, open(OUT + f'/m{n}.json', 'w'))
if n != 4 and (Q >= .9 or 'm' in A): wet_mask()
if 'm' in A: sys.exit()
a = shoot((U0 + U1) / 2, (V0 + V1) / 2, w, h, int(2560 * Q), int(12 + 24 * Q), OUT + f'/a{n}.exr'); im = film(a, E); Image.fromarray(im).save(OUT + f'/a{n}.png')
if Q >= .9: json.dump({f'a{n}': store(im, q=86)}, open(OUT + f'/a{n}.json', 'w'))
