"""The towers and rope bridges of ZERA! BRIDGE:  python bridge.py out_dir quality mood [look]
mood: 0 jungle by day, 1 sunset, 2 above the clouds, 3 volcano, 4 snowed-in jungle, 5 lantern night. Each mood is one model and one picture with all its light in it; the game loads only the one it shows.
Every stone is modelled, but walls and floors reach the phone as plain cylinders and discs: what the stones look like is photographed onto them.
Parts: wall (nothing falls on it), top (floors and rims, the game lets shadows fall there), br0..br3 (bridges, they can vanish), plank (one board of a falling bridge, along x)"""
import sys, json, math
import kit
from kit import *
import props
from props import S, T, ring, U
OUT, Q, N = sys.argv[1], float(sys.argv[2]), int(sys.argv[3]); os.makedirs(OUT, exist_ok=True); tau = math.tau
CR, TR = 2.5, 1.5; TOW = [(-6.9, -4.15), (6.9, -4.15), (-6.9, 4.15), (6.9, 4.15)]                              # the same numbers as in the game
ln = lambda p: math.hypot(*p); HEAD = [(x / ln((x, y)) * 2.62, y / ln((x, y)) * 2.62) for x, y in TOW]; FOOT = [(x - x / ln((x, y)) * 1.72, y - y / ln((x, y)) * 1.72) for x, y in TOW]; TORCH = [(x + x / ln((x, y)) * (TR - .12), y + y / ln((x, y)) * (TR - .12)) for x, y in TOW]
SK = [
    dict(w=('#d8b482', '#a67c4e', '#c69c68', '#8f6a42', '#e4c696', '#b48a58'), p=('#ecca92', '#c69a60', '#ddb67c', '#b08650', '#f6dcaa', '#d2a86c'), trim=('#e8c896', '#b48c58'), joint='#5a4630', sky=('#bfe2ff', '#8fb878', .95), sun=('#fff0cc', 3.4), fire=22, exp=1.0),
    dict(w=('#dca878', '#a8703e', '#ca9058', '#925f38', '#ecc08c', '#b87e4c'), p=('#f2c088', '#cc8c54', '#e2a86c', '#b87c48', '#fcd4a0', '#d89c60'), trim=('#f0bc84', '#b87c48'), joint='#5c3a30', sky=('#d8a8e0', '#c87890', .85), sun=('#ffc890', 3.6), fire=42, exp=1.0),
    dict(w=('#f0e4dc', '#c8b4bc', '#e4d4d0', '#b8a4b4', '#fbf2ea', '#d6c4c8'), p=('#fbeee0', '#e0c8c0', '#f0dccf', '#d2b8b8', '#fff8ee', '#e8d2c8'), trim=('#ffd060', '#e09828'), joint='#8a7088', sky=('#d4dcff', '#f4c8e0', .8), sun=('#fff0dc', 2.7), fire=16, exp=.96),
    dict(w=('#6e5860', '#40323c', '#5c4852', '#36282f', '#7c6468', '#4a3a44'), p=('#8c7276', '#5c484e', '#7a6066', '#4c3a42', '#9a8082', '#685258'), trim=('#8a6a62', '#4c3638'), joint='#ff6a10', sky=('#8a5a68', '#ff6a30', .75), sun=('#ffc8a0', 2.7), fire=40, exp=1.05),
    dict(w=('#a8b4c8', '#74829c', '#94a2ba', '#66748e', '#bcc8da', '#8492ac'), p=('#c4d0e2', '#92a2bc', '#b0bed4', '#8494ae', '#d8e2f0', '#9eaec6'), trim=('#c8d4e8', '#8c9cb8'), joint='#4c5c7c', sky=('#c8e0ff', '#a8c4ec', .95), sun=('#fff4e4', 2.7), fire=30, exp=.96),
    dict(w=('#9c86c0', '#66528e', '#8670ac', '#58467e', '#ae98d0', '#745e9c'), p=('#d4bedc', '#a48cb8', '#c4acd0', '#947ca8', '#e4d0e8', '#b49cc4'), trim=('#d0b8ec', '#8c74b4'), joint='#241644', sky=('#9498f4', '#9a5cc0', .85), sun=('#e4dcff', 2.5), fire=170, exp=1.14)][N]
kit.start(); props.paints(.9 if N == 4 else 0); R.seed(4); props.R.seed(4); rr = random.Random(8); VOL, SNOW, NIGHT, SKY_ = N == 3, N == 4, N == 5, N == 2; sn = .8 if SNOW else 0
for i in range(3): mat(f'w{i}', SK['w'][i * 2], SK['w'][i * 2 + 1], 'stone', scale=.8, snow=sn * .6); mat(f'p{i}', SK['p'][i * 2], SK['p'][i * 2 + 1], 'stone', scale=.7, rough=.65, snow=sn * .55)
mat('trim', *SK['trim'], 'stone' if not SKY_ else 'plain', scale=.8, rough=.3 if SKY_ else .6, spec=.8 if SKY_ else .3, snow=sn); mat('rim', SK['p'][4], SK['p'][1], 'stone', scale=.7, snow=sn * 1.1)
mat('key', SK['trim'][0] if SKY_ else SK['w'][3], None if not SKY_ else SK['trim'][1], 'plain', rough=.6); mat('joint', SK['joint'], SK['joint'] if VOL else None, glow=1.5 if VOL else 0); mat('jointp', '#ff8a20' if VOL else SK['joint'], '#c83a08' if VOL else None, glow=.9 if VOL else 0); mat('win', *(('#ffc864', '#ff9430') if N in (1, 5, 3) else ('#2a2030', '#1c1420')), glow=1.2 if N in (1, 5, 3) else 0); mat('icicle', '#d4f0ff', '#8cc8f4', 'ice', rough=.12, spec=.7); mat('ember', '#ff7a1c', '#e8480c', glow=1.2)
for n in ('plank', 'wood', 'wood2', 'wood3'): kit.MATS.pop(n)
sw = sn * .75; mat('plank', *(('#c88246', '#7c4722') if not NIGHT else ('#b87a58', '#6c4040')), 'wood', scale=1.2, snow=sw); mat('wood', *(('#b8713c', '#6a3c1e') if not NIGHT else ('#a06c50', '#5c3838')), 'wood', scale=1.2, snow=sw); mat('wood2', '#8f5229', '#4d2a14', 'wood', scale=1.2, snow=sw); mat('wood3', '#d9995a', '#93592c', 'wood', scale=1.2, snow=sw)

def G(g): props.GR[0] = g
def B(m, x, y, z, a, b, c, mt, r=.03, rx=0, ry=0, rz=0): return props.B(m, x, y, z, a, b, c, mt, r, rx, ry, rz, 1)
def at(cx, cz, a, r, y=0): return M(cx + math.cos(a) * r, y, cz + math.sin(a) * r, 0, tau / 4 - a)                     # on the rim, +z pointing outwards
def arcbox(cx, cz, r0, r1, a0, a1, y0, y1, mt, g, k=2, b=.022):
    """a stone cut to the curve of the tower"""
    bm = bmesh.new(); A = [a0 + (a1 - a0) * i / k for i in range(k + 1)]; P = [(r1, a) for a in A] + [(r0, a) for a in A[::-1]]; f = bm.faces.new([bm.verts.new((cx + math.cos(a) * r, y1, cz + math.sin(a) * r)) for r, a in P]); e = bmesh.ops.extrude_face_region(bm, geom=[f]); [setattr(v.co, 'y', y0) for v in e['geom'] if isinstance(v, bmesh.types.BMVert)]; bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    if b: bmesh.ops.bevel(bm, geom=[e for e in bm.edges if len(e.link_faces) == 2 and e.calc_face_angle() > .7], offset=b, segments=1, affect='EDGES')
    return put(bm, M(), mt, g)
def cyl(cx, cz, r, ys, n, g):
    bm = bmesh.new(); V = [[bm.verts.new((cx + math.cos(i / n * tau) * r, y, cz + math.sin(i / n * tau) * r)) for i in range(n)] for y in ys]
    for a, b in zip(V, V[1:]):
        for i in range(n): bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]))
    return put(bm, M(), 'w0', g, sharp=2)
def key(cx, cz, r, y, h, mt):
    """the Greek key around a tower"""
    n = round(r * tau / 1.02); w = tau / n
    for i in range(n): T(M(), [(cx + math.cos(a) * r, y + (.5 - v) * h, cz + math.sin(a) * r) for u, v in ((.03, .86), (.03, .14), (.8, .14), (.8, .72), (.28, .72), (.28, .38), (.58, .38), (.58, .54), (.42, .54)) for a in [(i + u) * w]] , .04, mt, 5)
def tower(cx, cz, r, gaps, band, wins, big):
    gw = .62 / r; hit = lambda a, k=1: any(abs(math.atan2(math.sin(a - g), math.cos(a - g))) < gw * k for g in gaps)
    # floor: rings of flagstones around a middle stone; the game lays a plain disc under this photograph
    rs = [.36, .92, 1.55, r - .28] if big else [.34, .78, r - .28]; J = .022; lathe(M(cx, -.12, cz), [(r - .05, 0), (r - .05, .08 if not VOL else .1), (0, .08 if not VOL else .1)], 'jointp', 48, 'hiT')
    if big: [plate(M(cx, -.03, cz, -tau / 4, 0), [(x * s, y * s) for x, y in star(1, .42, 8)], .07, mt, 'hiT', .015) for s, mt in ((.62, 'trim'),)]; rs[0] = .7; lathe(M(cx, -.06, cz), [(.68, 0), (.68, .045), (0, .045)], 'p1', 40, 'hiT'); L_ = lathe(M(cx, 0, cz), [(.17, 0), (.15, .02), (0, .025)], 'p2', 20, 'hiT')
    else: lathe(M(cx, -.1, cz), [(rs[0] - J, 0), (rs[0] - J, .095), (rs[0] - .05, .105), (0, .105)], 'p2', 28, 'hiT')
    for q, (a, b) in enumerate(zip(rs, rs[1:])):
        n = round((a + b) / 2 * tau / .78); o = rr.random()
        for i in range(n): h = rr.uniform(-.012, .012); arcbox(cx, cz, a + J, b - J, (i + o) / n * tau + J / b, (i + 1 + o) / n * tau - J / b, -.1, h, f'p{rr.randrange(3)}', 'hiT', 3)
    # rim stones, with an opening where the bridge lands; the ledge under them
    nb = round(r * tau / .7)
    for i in range(nb):
        a = (i + .5) / nb * tau
        if hit(a): arcbox(cx, cz, r - .29, r + .06, i / nb * tau + .01, (i + 1) / nb * tau - .01, -.2, .015, f'p{rr.randrange(3)}', 'top'); continue
        arcbox(cx, cz, r - .3 + rr.uniform(-.02, .02), r + .05, i / nb * tau + .014, (i + 1) / nb * tau - .014, -.1, .22 + rr.uniform(-.02, .06) + (.1 if SKY_ and i % 2 else 0), 'rim' if not SKY_ else ('trim', 'rim')[i % 2], 'top', 2, .035)
    lathe(M(cx, 0, cz), [(r - .02, -.34), (r + .1, -.3), (r + .13, -.12), (r + .1, -.04), (r - .1, -.02)], 'trim', 40 if big else 30, 'top', cap=False)
    # masonry
    y = -.3; row = 0; H = .44
    while y > -17:
        n = round(r * tau / .92); o = .5 * (row % 2) + rr.uniform(-.1, .1); b0 = band and band - .62 < y - H / 2 < band
        for i in range(n):
            am = (i + .5 + o) / n * tau
            if math.sin(am) < -.75 and math.cos(am) < .2: continue                   # never seen
            arcbox(cx, cz, r - .3, r + (.0 if b0 else rr.uniform(-.015, .05)), (i + o) / n * tau + .012 / r, (i + 1 + o) / n * tau - .012 / r, y - H + .02, y, f'w{rr.randrange(3)}', 'hiW', 3, .03)
        y -= H; row += 1
    cyl(cx, cz, r - .06, (0, -26), 40, 'hiW').data.materials[0] = kit.MATS['joint']
    if band: G('hiW'); lathe(M(cx, 0, cz), [(r + .02, band - .56), (r + .035, band - .56), (r + .035, band), (r + .02, band)], 'w2', 48, 'hiW', cap=False); key(cx, cz, r + .045, band - .28, .44, 'key'); [lathe(M(cx, y_, cz), [(r + .0, -.06), (r + .1, -.05), (r + .1, .05), (r + .0, .06)], 'trim', 40 if big else 28, 'wall', cap=False) for y_ in (band + .02, band - .58)]
    cyl(cx, cz, r + .03, (-.3, -2.2, -4.6), 28 if big else 22, 'loW'); cyl(cx, cz, r + .03, (-4.6, -9, -25), 28 if big else 22, 'loL')
    bm = bmesh.new(); n = 40 if big else 28; bm.faces.new([bm.verts.new((cx + math.cos(-i / n * tau) * (r - .26), 0, cz + math.sin(-i / n * tau) * (r - .26))) for i in range(n)]); put(bm, M(), 'p0', 'loT', smooth=False)
    # arched windows
    G('wall')
    for a, y, s in wins:
        m = at(cx, cz, a, r - .01, y) @ M(s=s); h = .62; plate(m @ M(0, 0, .035), [(-.24, -.5), (.24, -.5)] + [(.24 * math.cos(q), .2 + .24 * math.sin(q)) for q in np.linspace(0, tau / 2, 9)], .03, 'win', 'wall', 0)
        for q in range(7): b = (q + .5) / 7 * tau / 2; B(m @ M(math.cos(b) * .33, .2 + math.sin(b) * .33, .07, 0, 0, b - tau / 4), 0, 0, 0, .15, .19, .16, 'trim', .02)
        [B(m, q * .33, -.42 + j * .28, .07, .19, .25, .16, 'trim', .02) for q in (-1, 1) for j in range(2)]; B(m, 0, -.6, .1, .92, .14, .26, 'trim', .03)
        if N in (5, 1, 3): B(m, 0, -.1, .07, .04, .8, .03, 'dark', 0); B(m, 0, 0, .07, .46, .04, .03, 'dark', 0); p = m @ Vector((0, 0, .6)); lamp(*p, '#ffb050', 5, .15)
def lf2(m, x, a, l, w, mt, tilt):
    """a leaf of six corners, folded along its middle"""
    bm = bmesh.new(); v = [bm.verts.new(p) for p in ((0, 0, 0), (l * .28, .3 * w, w * .95), (l * .66, .2 * w, w * .8), (l, -.06 * l, 0), (l * .66, .2 * w, -w * .8), (l * .28, .3 * w, -w * .95))]; bm.faces.new(v[:4]); bm.faces.new((v[0], v[3], v[4], v[5])); return put(bm, m @ M(x, 0, .02) @ M(rz=a) @ M(rx=tilt), mt, 'wall', sharp=2)
def hang(cx, cz, r, seed, n, long):
    """what grows or hangs on the walls that the player sees"""
    q = random.Random(seed); G('wall')
    for i in range(n):
        a = q.uniform(-.35, tau / 4 + .75); y0 = -.12; l = q.uniform(1.2, long); w = lambda y, d=0: (cx + math.cos(a + d) * (r + .14 - min(.06, -y * .03)), y, cz + math.sin(a + d) * (r + .14 - min(.06, -y * .03)))
        if N in (0, 1, 2, 5):
            P = [w(y0 - l * u, .08 * math.sin(u * 5 + i)) for u in np.linspace(0, 1, 6)]; T(M(), P, .02, 'wood2' if N != 5 else 'ntrunk', 4)
            for u in np.linspace(.0, 1, int(l * 5.5)):
                k = u * 5; j = min(4, int(k)); p = Vector(P[j]).lerp(Vector(P[j + 1]), k - j); m = M(p.x, p.y, p.z, 0, tau / 4 - a + q.uniform(-.3, .3)); s = (1.25 - .5 * u) * (1.15 if u < .1 else 1)
                [lf2(m, q.uniform(-.1, .1) * s, -tau / 4 + e * q.uniform(.5, 1.3), .27 * s, .11 * s, (('leaf', 'leaf2', 'leaf3'), ('leaf2', 'leaf', 'fall'), ('leaf', 'mint', 'leaf3'), 0, 0, ('leaf2', 'teal', 'leaf'))[N][q.randrange(3)], q.uniform(.7, 1.3)) for e in (-1, 1)]
                if q.random() < (.16, .3, .5, 0, 0, .14)[N]: c = (('red', 'pink'), ('orange', 'red'), ('pink', 'rose'), 0, 0, ('violet', 'lilac'))[N][q.randrange(2)]; [plate(m @ M(0, 0, .1, 0, 0, k_ * .6), [(math.cos(b) * h_ * s_, math.sin(b) * h_ * s_) for b, h_ in [(z / 10 * tau, .13 if z % 2 else .07) for z in range(10)]], .02 + .03 * k_, c_, 'wall', 0) for k_, s_, c_ in ((0, 1, c), (1, .36, 'yellow'))]
        elif VOL and i % 2: T(M(), [w(y0 - l * u) for u in np.linspace(0, 1, 4)], .035, 'dark', 5); [ring(M(*w(y0 - l * u)) , 0, 0, 0, .075, .026, 'iron', tau / 4 if j % 2 else 0, 8, 4) for j, u in enumerate(np.linspace(0, 1, int(l * 7)))]; S(M(*w(y0 - l)), 0, -.05, 0, .13, .13, .13, 'iron', sub=2)
    if SNOW:
        for i in range(int(r * 15)): a = q.uniform(-1.2, tau / 4 + 1.2); h = q.uniform(.2, .75); lathe(M(cx + math.cos(a) * (r + .08), -.26, cz + math.sin(a) * (r + .08), math.pi), [(.055, 0), (.035, h * .5), (0, h)], 'icicle', 5, 'wall')
        for i in range(int(r * 7)): a = q.uniform(0, tau); G('top'); S(M(cx + math.cos(a) * (r - .1), .23, cz + math.sin(a) * (r - .1), 0, tau / 4 - a), 0, 0, 0, q.uniform(.25, .4), .08, .17, 'snow', sub=2)
    if NIGHT:
        for a in np.arange(-.2, 2.1, .52 if r > 2 else .8): G('wall'); m = at(cx, cz, a, r + .3, -.95 - .18 * math.sin(a * 5)); T(m, [(0, .75, -.2), (0, .75, 0), (0, .34, 0)], .016, 'dark', 4); c = ('glass', 'lred', 'lteal')[q.randrange(3)]; lathe(m @ M(0, -.2, 0), [(.07, 0), (.17, .1), (.2, .25), (.17, .4), (.07, .5)], c, 10, 'wall'); [lathe(m @ M(0, y, 0), [(.085, 0), (.085, .05), (0, .05)], 'dark', 8, 'wall') for y in (-.23, .28)]; p = m @ Vector((0, .05, .45)); lamp(*p, {'glass': '#ffb050', 'lred': '#ff6a5a', 'lteal': '#50e0d8'}[c], 3.2, .15)
    if VOL:
        for i in range(int(r * 4)): a = q.uniform(-.8, 2.3); G('wall'); m = at(cx, cz, a, r - .05, q.uniform(-7, -.9)); [lathe(m @ M(q.uniform(-.2, .2), 0, 0, tau / 4 - q.uniform(.5, 1.1), q.uniform(-.4, .4)), [(.13, 0), (.1, .25), (0, .55)], 'w1', 5, 'wall') for _ in range(3)]
if NIGHT: mat('lred', '#ff5a4a', '#e83a3a', glow=1.1); mat('lteal', '#3adcd0', '#1cb0b0', glow=1.0)

def rope_bridge(k):
    G(f'br{k}'); (hx, hz), (fx, fz) = HEAD[k], FOOT[k]; ll = math.hypot(fx - hx, fz - hz); ry = -math.atan2(fz - hz, fx - hx); sag = lambda u: -math.sin(u * math.pi) * .22; m0 = M(hx, 0, hz, 0, ry); n = 11                # along +x of m0
    for i in range(n): u = (i + .5) / n; B(m0, u * ll, -.06 + sag(u), rr.uniform(-.02, .02), ll / n - .05, .11, .94 + (i % 3) * .05, ('plank', 'wood', 'wood3', 'plank')[i % 4], .028, 0, rr.uniform(-.035, .035), -math.cos(u * math.pi) * .22 * math.pi / ll)
    for s in (-1, 1):
        T(m0, [(u * ll, .6 + sag(u) * 1.4, s * .5) for u in np.linspace(0, 1, 11)], .045, 'rope', 6); T(m0, [(u * ll, -.02 + sag(u), s * .44) for u in np.linspace(0, 1, 9)], .04, 'rope', 5)
        for i in range(1, 8): u = i / 8; T(m0, [(u * ll, .6 + sag(u) * 1.4, s * .5), (u * ll, -.02 + sag(u), s * .46)], .022, 'rope', 4)
        for e in (0, 1): m = m0 @ M(e * ll, 0, s * .5); B(m, 0, .3, 0, .22, 1.0, .22, 'wood', .035); B(m, 0, .82, 0, .3, .09, .3, 'wood3', .03); [ring(m, 0, y, 0, .14, .035, 'rope', n=10, k=5) for y in (.56, .64)]
        if SNOW: [S(m0, e * ll, .88, s * .5, .16, .07, .16, 'snow', sub=2) for e in (0, 1)]
def brazier(k):
    """the bowl the game's flame burns in"""
    x, z = TORCH[k]; G('wall'); m = M(x, 0, z, 0, .4); lathe(m, [(.13, 0), (.13, .06), (.06, .1), (.05, .72), (.1, .78)], 'iron', 10, 'wall'); lathe(m, [(.08, .76), (.2, .86), (.25, 1.0), (.2, 1.0), (.14, .93), (0, .93)], 'iron', 14, 'wall'); lathe(m, [(.17, .92), (.17, .95), (0, .97)], 'ember', 10, 'wall'); lamp(x * .97, 1.45, z * .97, '#ff9040', SK['fire'], .16)
F = tau / 4; tower(0, 0, CR, [math.atan2(z, x) for x, z in TOW], -.75, [(F - .32, -2.15, 1.1), (F + .32, -2.15, 1.1), (F, -3.9, 1.2), (F - .55, -5.6, 1), (F + .5, -6.1, 1), (.05, -2.4, 1.1), (-.1, -4.4, 1.1)], 1); hang(0, 0, CR, 2, 15, 4.6)
for k, (x, z) in enumerate(TOW): tower(x, z, TR, [math.atan2(-z, -x)], -.55, [(F + (.25 if x < 0 else -.25), -1.75, .8), (F + (-.35 if x < 0 else .35), -3.6, .8), (.1, -2.3, .8)], 0); hang(x, z, TR, 5 + k, 8, 3.2); brazier(k)
[rope_bridge(k) for k in range(4)]; G('plank'); pl = M(0, 30, 0); w = math.hypot(FOOT[0][0] - HEAD[0][0], FOOT[0][1] - HEAD[0][1]) / 9 - .06; B(pl, 0, 0, 0, w, .12, .9, 'plank', .03)
sky(*SK['sky']); kit.sun((-.5, .75, .45), *SK['sun'], .08); lows = [o for g in ('loW', 'loL', 'loT') for o in kit.PARTS[g]]
for o in lows: o.hide_render = True
if 'look' in sys.argv: e = .8; d = 21; kit.look((0, -.3 + math.sin(e) * d, math.cos(e) * d + .8), (0, -.3, .8), math.degrees(.62), OUT + f'/look{N}', int(1280 * Q), int(720 * Q), SK['exp'], 24); sys.exit()

# ---------------------------------------------------------------- to the phone
ob = {g: join(g) for g in list(kit.PARTS)}; kit.VIEW[:] = [Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e))) for c in (0, tau / 4) for a in (c - .75, c - .35, c, c + .35, c + .75) for e in (.45, .8, 1.15)]
for g in ('wall', 'top', 'br0', 'br1', 'br2', 'br3', 'loW', 'loL'): cull(ob[g], -99)
own = [ob[g] for g in ('wall', 'top', 'br0', 'br1', 'br2', 'br3', 'plank')]; low = [ob[g] for g in ('loW', 'loL', 'loT')]; high = [ob['hiW'], ob['hiT']]
for o in low: o.hide_render = False; o.visible_diffuse = o.visible_shadow = o.visible_glossy = o.visible_transmission = False
def bake2(size, spp):
    A = own + low; bpy.ops.object.select_all(action='DESELECT'); wt = {'loW': 1.0, 'loL': .42, 'loT': 1.5, 'wall': .8, 'plank': .8}
    for o in A:
        o.select_set(True); bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4 and o.name != 'loT']); bm.to_mesh(o.data); bm.free(); o.data.uv_layers.new(name='UVMap')
    bpy.context.view_layer.objects.active = A[0]; bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=1.1, island_margin=0, area_weight=0, correct_aspect=True, scale_to_bounds=False); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.average_islands_scale(); bpy.ops.object.mode_set(mode='OBJECT')
    for o in A: u = o.data.uv_layers[0].data; a = np.empty(len(u) * 2, 'f'); u.foreach_get('uv', a); a *= wt.get(o.name, 1); u.foreach_set('uv', a)
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.pack_islands(margin=.0011, rotate=True, scale=True, margin_method='FRACTION', shape_method='AABB'); bpy.ops.object.mode_set(mode='OBJECT')
    img = bpy.data.images.new('bake', size, size, float_buffer=True, alpha=True); img.generated_color = (0, 0, 0, 0)
    for m in {m for o in A for m in o.data.materials}: n = m.node_tree.nodes.new('ShaderNodeTexImage'); n.image = img; m.node_tree.nodes.active = n
    c = kit.sc.cycles; c.samples = spp; c.use_adaptive_sampling = False; c.use_denoising = False; b = kit.sc.render.bake; b.margin = 0; b.use_pass_glossy = b.use_pass_transmission = False; ps = {'EMIT', 'DIRECT', 'INDIRECT', 'COLOR', 'DIFFUSE'}; b.use_clear = True
    bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in own]; bpy.context.view_layer.objects.active = own[0]; bpy.ops.object.bake(type='COMBINED', pass_filter=ps); b.use_clear = False
    for o in low: bpy.ops.object.select_all(action='DESELECT'); [h.select_set(True) for h in high]; o.select_set(True); bpy.context.view_layer.objects.active = o; bpy.ops.object.bake(type='COMBINED', pass_filter=ps, use_selected_to_active=True, cage_extrusion=.14, max_ray_distance=.5, use_clear=False)
    a = kit._px(img).copy(); return a
print('tris', {o.name: sum(len(p.vertices) - 2 for p in o.data.polygons) for o in own + low})
px = bake2(2048 if Q >= .5 else 1024, int(80 * Q)); im = film(tidy(px, .05), SK['exp']); Image.fromarray(im).save(OUT + f'/t{N}.png')
def group(name, os_): bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in os_]; bpy.context.view_layer.objects.active = os_[0]; bpy.ops.object.join() if len(os_) > 1 else 0; os_[0].name = os_[0].data.name = name; return os_[0]
W = group('wall', [ob['wall'], ob['loW'], ob['loL']]); Tp = group('top', [ob['top'], ob['loT']]); P_ = ob['plank']; P_.data.transform(Matrix.Translation((0, 0, -30))); fin = [W, Tp, *[ob[f'br{k}'] for k in range(4)], P_]
def glb(objs, path):
    """a small model file of our own making: 16-bit places and picture coordinates, no normals (the light is in the picture)"""
    bin_ = b''; J = dict(asset=dict(version='2.0'), scene=0, scenes=[dict(nodes=[])], nodes=[], meshes=[], accessors=[], bufferViews=[]); tot = 0
    def add(a, typ, ct, norm=False, idx=False):
        nonlocal bin_; bin_ += b'\0' * (-len(bin_) % 4); J['bufferViews'].append(dict(buffer=0, byteOffset=len(bin_), byteLength=a.nbytes)); bin_ += a.tobytes(); J['accessors'].append(dict(bufferView=len(J['bufferViews']) - 1, componentType=ct, count=len(a), type=typ, normalized=norm)); return len(J['accessors']) - 1
    for o in objs:
        me = o.data; me.calc_loop_triangles(); n = len(me.loop_triangles); li = np.empty(n * 3, 'i'); me.loop_triangles.foreach_get('loops', li); lv = np.empty(len(me.loops), 'i'); me.loops.foreach_get('vertex_index', lv); co = np.empty(len(me.vertices) * 3, 'f'); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3)[:, [0, 2, 1]] * (1, 1, -1); uv = np.empty(len(me.loops) * 2, 'f'); me.uv_layers[0].data.foreach_get('uv', uv); uv = uv.reshape(-1, 2) * (1, -1) + (0, 1)
        lo, hi = co.min(0), co.max(0); p = np.round((co[lv[li]] - lo) / (hi - lo) * 65535).astype('u2'); t = np.round(np.clip(uv[li], 0, 1) * 65535).astype('u2'); v, inv = np.unique(np.concatenate([p, t], 1), axis=0, return_inverse=True); f = inv.reshape(-1, 3); f = f[(f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2]) & (f[:, 0] != f[:, 2])]; assert len(v) < 65536; tot += len(f)
        J['meshes'].append(dict(primitives=[dict(attributes=dict(POSITION=add(v[:, :3].astype('u2').copy(), 'VEC3', 5123, True), TEXCOORD_0=add(v[:, 3:].astype('u2').copy(), 'VEC2', 5123, True)), indices=add(f.astype('u2').ravel(), 'SCALAR', 5123))])); J['nodes'].append(dict(name=o.name, mesh=len(J['meshes']) - 1, translation=[float(q) for q in lo], scale=[float(q) for q in hi - lo])); J['scenes'][0]['nodes'].append(len(J['nodes']) - 1)
    bin_ += b'\0' * (-len(bin_) % 4); J['buffers'] = [dict(byteLength=len(bin_))]; j = json.dumps(J, separators=(',', ':')).encode(); j += b' ' * (-len(j) % 4); d = b'glTF' + np.array([2, 28 + len(j) + len(bin_), len(j), 0x4E4F534A], 'u4').tobytes() + j + np.array([len(bin_), 0x004E4942], 'u4').tobytes() + bin_; print(path, len(d) >> 10, 'KB', tot, 'tris'); return d
d = glb(fin, f'g{N}'); json.dump({f'g{N}': keep(d, 'glb'), f't{N}': store(im, q=86)} if Q >= .9 else {}, open(OUT + f'/b{N}.json', 'w')); open(OUT + f'/g{N}.pk.glb', 'wb').write(d)
