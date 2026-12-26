"""ZERA! GIFT: the snow village.   python tools/blender/arena/gift.py out_dir [quality 0..1]
Writes the pictures and models to a/ and prints their names (out_dir/gift.json); gift.html loads them by those names."""
import sys, os, json, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit; from kit import *
OUT = sys.argv[1]; Q = float(sys.argv[2]) if len(sys.argv) > 2 else 1; ONLY = sys.argv[3] if len(sys.argv) > 3 else ''; os.makedirs(OUT, exist_ok=True); sc = start(); tau = math.tau
AW, AH, RC = 12, 9, 4.2
YARD = [((0, 9), (0, 1)), ((-12.5, -.3), (-1, 0)), ((0, -9.5), (0, -1)), ((12.5, -.3), (1, 0))]; TH = [2.9, 4, 3.4, 4]; TEAM = ['#ff7a12', '#9a3df0', '#12c8e8', '#f0282e']
FENCE = [(-2.8, 8.2, 2.8, 8.2, 1), (-2.6, 4.2, -2.8, 9.1, 0), (2.6, 4.2, 2.8, 9.1, 0), (-2.6, -5, -2.8, -9.1, 0), (2.6, -5, 2.8, -9.1, 0), (-7.5, -3, -12.1, -3.2, 0), (-7.5, 2.4, -12.1, 2.6, 0), (7.5, -3, 12.1, -3.2, 0), (7.5, 2.4, 12.1, 2.6, 0)]
ROCKS = [(-4.1, -2.9, 1.0), (4.1, -2.9, 1.05), (-4.9, 3, 1.1), (4.9, 3, 1.1)]; ICE = [(-4.7, .1, 1.55), (4.7, .1, 1.55), (-6.6, 5.7, 1.75), (6.6, -5.8, 1.75)]; SMEN = [(-11.1, -8, .92), (11.1, -8, .92)]
sdf = lambda x, z: math.hypot(max(abs(x) - AW + RC, 0), max(abs(z) - AH + RC, 0)) + min(max(abs(x) - AW + RC, abs(z) - AH + RC), 0) - RC
N3 = lambda x, z, s, o=0: noise.noise(Vector((x * s + o, z * s - o, o * .37)))
clamp = lambda v, a=0, b=1: max(a, min(b, v))
def ice_k(x, z): return min(math.hypot((x - a) / 1.15, (z - b) / .92) / r * (1 + .07 * math.sin(3 * math.atan2(z - b, x - a) + a) + .035 * math.sin(7 * math.atan2(z - b, x - a))) for a, b, r in ICE)
def ground(x, z, fine=True):
    """height of the snow"""
    d = sdf(x, z) - .7 + N3(x, z, .22, 3) * .9; h = 0
    if d > 0: s = clamp((z - 4) / 6); h = min(7, d ** 1.2 * (.5 + .22 * N3(x, z, .16, 8)) * (1 - .82 * s))
    t = min(math.hypot(x - y[0][0], z - y[0][1]) for y in YARD); h *= clamp((t - 1.8) / 2.6); h *= clamp((math.hypot(x + 7.9, (z + 9.6) * 1.1) - 2.6) / 2.2); h *= clamp((math.hypot((x - 6.6) * .7, z + 9.2) - 1.7) / 2)
    for a, b, _ in SMEN: h *= clamp((math.hypot(x - a, z - b) - 1) / 1.6)
    if fine: h += (N3(x, z, .55, 1) * .1 + N3(x, z, 1.7, 5) * .035) * clamp((math.hypot(x, z) - 3.9) / .8) * clamp((ice_k(x, z) - .98) / .3)
    return h
# ---------------------------------------------------------------- paint
SN = '#f2f6ff'
mat('snow', SN, '#dfe9ff', 'snow', rough=.6, sub=.0); mat('ice', '#a4e2f8', '#58b4e4', 'ice', rough=.15); mat('frost', '#ffffff', '#e4f3ff', 'snow', scale=2)
mat('log', '#a5683a', '#6b3d1f', 'wood', snow=.3); mat('plank', '#b87a45', '#7c4a26', 'wood', snow=.55); mat('dark', '#5d3a24', '#3a2214', 'wood'); mat('crate', '#c98d4e', '#8d5a2c', 'wood', snow=.35); mat('teal', '#1fa3a0', '#127a7c', 'wood', snow=.35, rough=.5); mat('redwood', '#e23a34', '#b3201f', 'wood', snow=.35, rough=.5)
mat('stone', '#8d9dc4', '#6d7eb0', 'stone', snow=.02); mat('stone2', '#6f83b8', '#4a5c90', 'stone'); mat('chim', '#a5808a', '#6d5260', 'stone', snow=.4); mat('gold', '#ffc23a', '#e0951a', rough=.35, spec=.6); mat('iron', '#46506e', '#333b56', rough=.4)
mat('fir', '#1f9468', '#0f6350', 'cloth', scale=.4, snow=.62); mat('fir2', '#2fa875', '#167357', 'cloth', scale=.4, snow=.62); mat('white', '#ffffff', '#e8eefc'); mat('cane', '#ff3d43'); mat('cream', '#fff0d2', '#f1d9ae', 'cloth'); mat('wicker', '#c88a48', '#8a5526', 'wood', scale=2); mat('black', '#23212c'); mat('orange', '#ff8a1f')
mat('window', '#ffc45a', '#ff9c2e', glow=2.6); mat('lampglass', '#ffdf96', glow=3.2); mat('door', '#d93a2f', '#a8221d', 'wood'); mat('roof', '#8c4a34', '#5c2c22', 'wood')
for i, c in enumerate(TEAM): mat(f'team{i}', c, None, 'cloth', snow=0, rough=.55)
for i, c in enumerate(('#ff4d4d', '#ffd02e', '#3fe07c', '#3fbcff', '#ff7ad6')): mat(f'b{i}', c, glow=1.6)
for i, c in enumerate(('#e2343a', '#18a06a', '#2f7be8', '#f2b01e', '#8a45e0')): mat(f'gift{i}', c, None, 'cloth', rough=.45, snow=.2)

# ---------------------------------------------------------------- parts of the village
def cap(x, y, z, a, b, c, ry=0, group='static'): ball(M(x, y, z, ry=ry, s=(a, b, c)), 'snow', group, 2, .12, flat=-.35)
BULBS = []
def strand(p, q, sag, n, r=.075, off=0):
    """a string of fairy lights; the bulbs are drawn by the game so they can twinkle"""
    p, q = Vector(p), Vector(q); P = [p.lerp(q, i / 12) - Vector((0, 4 * sag * (i / 12) * (1 - i / 12), 0)) for i in range(13)]; tube(P, .016, 'black', n=4)
    for i in range(n): u = (i + .5) / n; v = p.lerp(q, u) - Vector((0, 4 * sag * u * (1 - u) + r * 1.2, 0)); BULBS.append((v, r, (i + off) % 5))
def fence(x0, z0, x1, z1, low):
    L = math.hypot(x1 - x0, z1 - z0); a = -math.atan2(z1 - z0, x1 - x0); n = max(2, round(L / 1.55)); H = .66 if low else 1.15; at = lambda u: (x0 + (x1 - x0) * u, z0 + (z1 - z0) * u)
    for i in range(n + 1):
        x, z = at(i / n); e = i in (0, n); h = H * (1.2 if e else 1); lathe(M(x, -.1, z, R.uniform(-.05, .05), a + R.uniform(0, 1), R.uniform(-.05, .05)), [(.15, 0), (.14, h * .5), (.135, h + .06), (.1, h + .1)], 'log', 9); cap(x, h + .02, z, .2, .15 if e else .12, .2)
        ball(M(x, .0, z, s=(.32, .12, .3)), 'snow', wob=.2)
    for i in range(n):
        x, z = at((i + .5) / n); l = L / n * 1.12
        for y in ([.36] if low else [.38, .78]):
            t = R.uniform(-.045, .045); box(M(x, y, z, 0, a + R.uniform(-.02, .02), t), (l, .17, .085), 'plank', .025, wob=.008)
            if y > .3 : ball(M(x, y + .09, z, 0, a, t, (l * .44, .055, .075)), 'snow', wob=.25)
        if not low or 1: (ax, az), (bx, bz) = at(i / n), at((i + 1) / n); o = (.0, .13); strand((ax, H * .95, az + .12), (bx, H * .95, bz + .12), .16, 4, off=i * 2)
for f in FENCE: fence(*f)

def crate(x, y, z, w, ry, a='crate', b='teal'):
    m = M(x, y, z, 0, ry); k = w * .13
    for s in range(4):
        q = m @ M(0, w / 2, 0, 0, s * tau / 4)
        for i in range(4): box(q @ M((i - 1.5) * w * .235, 0, w * .46), (w * .225, w * .92, w * .05), a, .02, wob=.004)
        for u in (-1, 1): box(q @ M(0, u * (w - k) / 2, w * .49), (w * 1.02, k, w * .08), b, .02); box(q @ M(u * (w - k) / 2, 0, w * .49), (k, w * .8, w * .078), b, .02)
        box(q @ M(0, 0, w * .485, 0, 0, .72), (w * 1.05, k * .8, w * .05), b, .015); 
        for u in (-1, 1):
            for v in (-1, 1): ball(q @ M(u * (w - k) / 2, v * (w - k) / 2, w * .535, s=(.035, .035, .02)), 'gold', sub=1)
    box(m @ M(0, w * .97, 0), (w, w * .06, w), a, .02)
def parcel(x, y, z, w, ry, c, h=.8, g='static', rib='gold'):
    m = M(x, y, z, 0, ry); box(m @ M(0, h * w * .47, 0), (w, h * w * .94, w), c, .04 * w, g, 2); box(m @ M(0, h * w * .95, 0), (w * 1.09, w * .2, w * 1.09), c, .04 * w, g, 2)
    for r in (0, tau / 4): box(m @ M(0, h * w * .47, 0, 0, r), (w * .2, h * w * .95, w * 1.025), rib, .012 * w, g); box(m @ M(0, h * w * .955, 0, 0, r), (w * .21, w * .215, w * 1.115), rib, .012 * w, g)
    bow(m @ M(0, h * w + w * .05, 0, s=w), rib, g)
def bow(m, c, g):
    for s in (-1, 1):
        P = [(s * (.02 + .3 * math.sin(t * math.pi) * (1 + .15 * math.sin(t * tau))), .03 + .2 * t * (1.15 - t) * 2.2 + .05 * math.sin(t * tau), .0 + .05 * math.cos(t * tau)) for t in [i / 9 for i in range(10)]]
        bm = bmesh.new(); rows = [[bm.verts.new((p[0], p[1], p[2] + w)) for w in (-.085, .085)] for p in P]
        for a, b in zip(rows, rows[1:]): bm.faces.new((a[0], a[1], b[1], b[0]))
        r = bmesh.ops.solidify(bm, geom=bm.faces[:], thickness=.035); put(bm, m, c, g, sharp=1); box(m @ M(s * .17, .02, .13, .25, s * .7), (.1, .025, .3), c, .01, g)
    ball(m @ M(0, .07, 0, s=(.075, .07, .08)), c, g, 2)
for i, (x, z, r) in enumerate(ROCKS):
    w = r * 1.42; t = (.25, -.25, -.2, .2)[i]; crate(x, 0, z, w, t); cap(x + w * .1, w * 1.0, z - w * .12, w * .46, .14, w * .4, t)
    parcel(x - w * .08, w * 1.02, z + .05, r * .74, R.uniform(.2, 1), f'gift{i}'); parcel(x + (r * .98 if x < 0 else -r * .98), 0, z + r * .62, r * .5, R.uniform(0, 1), f'gift{(i + 2) % 5}', rib='white')
    for k in range(5): a = k * 1.25 + i; ball(M(x + math.cos(a) * w * .66, .0, z + math.sin(a) * w * .66, s=(.42, .17, .36)), 'snow', wob=.25)

def fir(g, h, seed):
    """a plump fir: scalloped skirts, snow lies on every step"""
    R.seed(seed); lathe(M(), [(h * .062, -.1), (h * .05, h * .24)], 'dark', 8, g); T = 5
    for t in range(T):
        y = h * (.13 + t * .158); r = h * (.315 - t * .052); H = h * (.29 - t * .012); n = 11 - t; ph = R.uniform(0, 6)
        sc_ = lambda a, yy, y=y, H=H, n=n, ph=ph: 1 + .13 * abs(math.sin((a + ph) * n / 2)) * (1 - clamp((yy - y) / H)) ; tip = 0 if t == T - 1 else r * .2
        o = lathe(M(ry=ph), [(r * .62, y + h * .035), (r * .97, y - h * .012), (r, y + h * .008), (r * .74, y + H * .27), (r * .46, y + H * .58), (tip, y + H)], 'fir' if t % 2 else 'fir2', 22, g, f=sc_, cap=False, sharp=1.3)
        me = o.data
        for v in me.vertices:   # tips hang down
            q = math.hypot(v.co.x, v.co.y); a = math.atan2(v.co.x, -v.co.y); v.co.z -= h * .028 * (q / r) ** 2 * (1.2 - 2 * abs(math.sin((a) * n / 2)))
    ball(M(0, h * 1.03, 0, s=(h * .03, h * .05, h * .03)), 'snow', g, 1)
FIRS = [('fir0', 4.2, 1), ('fir1', 3.4, 5), ('fir2', 4.9, 9)]
for k, (g, h, s) in enumerate(FIRS): fir(g, h, s); [setattr(o, 'location', (60 + k * 12, 0, 0)) for o in PARTS[g]]     # baked beside the village on their own snow, then planted by the game
R.seed(11)
PLANT = [(-13.4, -6.4, 0, 1), (-15.6, -3.4, 1, 1), (13.4, -6.4, 0, .95), (15.8, -3.2, 2, .9), (-15.4, 4.4, 1, 1.1), (15.4, 4.8, 0, 1), (-11.2, -11.2, 2, .9), (11.2, -11.4, 2, .92), (4.4, -12.4, 1, 1), (-4.2, -12.6, 0, .95), (-17.5, .8, 2, 1), (17.6, 1, 1, 1.1)]
for _ in range(900):
    x, z = R.uniform(-25, 25), R.uniform(-21, 12.5); d = sdf(x, z)
    if len(PLANT) >= 34: break
    if d < 3.2 or (z > 6 and abs(x) < 13) or any(math.hypot(x - p[0], z - p[1]) < 2.9 for p in PLANT) or any(math.hypot(x - y[0][0], z - y[0][1]) < 4 for y in YARD) or math.hypot(x + 7.9, z + 10) < 4: continue
    PLANT.append((x, z, R.randrange(3), R.uniform(.72, 1.05)))
PLANT = [(x, ground(x, z, False) - .12, z, k, s) for x, z, k, s in PLANT]

def house(x, z, ry, W=3.7, D=2.7, H=1.75):
    """the post office: log walls, thick snow on the roof, warm windows"""
    m = M(x, 0, z, 0, ry); n = 7; r = H / n / 2 * 1.06
    for i in range(n):
        y = (i + .5) * H / n
        for s in (-1, 1): tube([(-W / 2 - .22, y, s * D / 2), (W / 2 + .22, y, s * D / 2)], r, 'log', m=m, n=9); tube([(s * W / 2, y + r * .5, -D / 2 - .2), (s * W / 2, y + r * .5, D / 2 + .2)], r, 'log', m=m, n=9)
    G = 1.35; box(m @ M(0, H * .5, 0), (W * .96, H, D * .96), 'dark', 0)
    for s in (-1, 1):                                                     # gables face left and right
        for i in range(6): u = (i + .5) / 6; box(m @ M(s * W / 2, H + G * u, 0), (.12, G / 6 * .96, (D + .1) * (1 - u) + .06), 'log', .02)
    L = math.hypot(D / 2 + .5, G + .1); an = math.atan2(G, D / 2)
    for s in (-1, 1):
        c = m @ M(0, H + G / 2 + .02, s * D * .25 + s * .16, s * an * .97); box(c, (W + .8, .1, L), 'roof', .03)
        bm = bmesh.new(); bmesh.ops.create_grid(bm, x_segments=16, y_segments=7, size=.5)     # the snow blanket, thicker and wavy at the eaves
        for v in bm.verts: u, w = v.co.x, v.co.y; v.co = Vector((u * (W + .72), .13 + .05 * noise.noise(Vector((u * 5, w * 5, s))) , w * L * 1.02 + (s * .07 * math.sin(u * 17 + s) if w * s > .4 else 0)))
        e = bmesh.ops.extrude_face_region(bm, geom=bm.faces[:]); 
        for v in e['geom']:
            if isinstance(v, bmesh.types.BMVert): v.co.y += .19
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); bmesh.ops.bevel(bm, geom=[q for q in bm.edges if len(q.link_faces) == 2 and q.calc_face_angle(0) > .9], offset=.07, segments=2, affect='EDGES'); put(bm, c, 'snow', sharp=1.4)
    tube([(-W / 2 - .36, H + G + .2, 0), (W / 2 + .36, H + G + .2, 0)], .17, 'snow', m=m)
    for i in range(13): u = (i + .5) / 13 - .5; l = R.uniform(.12, .34); lathe(m @ M(u * (W + .6), H - .16 - l, D / 2 + .56), [(0, 0), (.035, l * .6), (.055, l)], 'frost', 6)
    c = m @ M(-W * .28, H + .55, -D * .12); box(c @ M(0, .55, 0), (.62, 1.5, .62), 'chim', .05); box(c @ M(0, 1.32, 0), (.78, .16, .78), 'chim', .04); cap(*(c @ Vector((0, 1.42, 0))), .4, .17, .4)
    f = m @ M(0, 0, D / 2 + r * .7)
    box(f @ M(.1, .62, 0), (.98, 1.32, .12), 'dark', .03); box(f @ M(.1, .6, .06), (.78, 1.18, .08), 'door', .03); ball(f @ M(.36, .58, .13, s=.05), 'gold'); 
    for a in [i / 14 * tau for i in range(14)]: ball(f @ M(.1 + math.cos(a) * .2, .88 + math.sin(a) * .2, .13, s=.075), 'fir2', sub=1)
    ball(f @ M(.1, .7, .19, s=(.09, .06, .05)), 'cane')
    for wx in (-1.12, 1.24): 
        box(f @ M(wx, .92, .02), (.84, .84, .1), 'redwood', .03); box(f @ M(wx, .92, .05), (.66, .66, .08), 'window', .01); box(f @ M(wx, .92, .08), (.06, .7, .06), 'redwood', .01); box(f @ M(wx, .92, .08), (.7, .06, .06), 'redwood', .01); box(f @ M(wx, .46, .1), (.98, .09, .22), 'redwood', .02); ball(f @ M(wx, .53, .12, s=(.46, .07, .1)), 'snow', wob=.2)
    q = m @ M(0, H + .42, D / 2 + .62, -.12); box(q, (1.75, .74, .1), 'redwood', .04); box(q @ M(0, 0, .04), (1.55, .56, .08), 'cream', .02); box(q @ M(0, 0, .09), (.7, .42, .04), 'white', .02); 
    for s in (-1, 1): box(q @ M(s * .165, .07, .115, 0, 0, s * -.55), (.42, .035, .02), 'cane', .005)
    ball(q @ M(0, -.02, .13, s=(.075, .075, .03)), 'cane'); ball(q @ M(0, .4, 0, s=(.9, .1, .12)), 'snow', wob=.2)
    a, b = m @ Vector((-W / 2 - .35, H - .02, D / 2 + .66)), m @ Vector((W / 2 + .35, H - .02, D / 2 + .66)); mid = a.lerp(b, .5); strand(a, mid, .2, 7, .07); strand(mid, b, .2, 7, .07, 2)
    for wx in (-1.12, 1.24): v = f @ Vector((wx, .9, .6)); lamp(*v, '#ffb050', 60, .3)
    for u in (0, 1): box(f @ M(.1, .05 - u * .05, .3 + u * .34), (1.3, .14, .4), 'plank', .03)
house(-7.9, -10.3, .16)
def post(x, z, ry=0, h=2.3, p=150):
    """a lantern on a crook: the warm pools of light in the snow"""
    m = M(x, 0, z, 0, ry); lathe(m, [(.2, -.05), (.2, .12), (.11, .2), (.075, .4), (.065, h), (.1, h + .03), (.1, h + .09), (0, h + .12)], 'iron', 10); tube([(0, h - .1, 0), (.1, h + .14, 0), (.34, h + .2, 0), (.5, h + .06, 0), (.5, h - .05, 0)], .04, 'iron', m=m, n=6)
    q = m @ M(.5, h - .5, 0); lathe(q, [(.12, 0), (.16, .04), (.19, .34), (.15, .36)], 'lampglass', 6); lathe(q @ M(0, .34, 0), [(.25, 0), (.2, .06), (.07, .18), (0, .2)], 'iron', 6); lathe(q, [(.05, -.06), (.17, -.01), (.17, .03)], 'iron', 6)
    for i in range(6): a = i / 6 * tau; tube([(math.sin(a) * .165, .02, math.cos(a) * .165), (math.sin(a) * .2, .35, math.cos(a) * .2)], .014, 'iron', m=q, n=4)
    cap(*(q @ Vector((0, .44, 0))), .2, .1, .2); ball(M(x, .02, z, s=(.42, .15, .4)), 'snow', wob=.2); v = m @ Vector((.62, h - .42, .3)); lamp(*v, '#ffa850', p, .22)
post(-3.9, -8.2, 0); post(3.9, -8.2, math.pi); post(-12.6, 4.9, .3); post(12.6, 4.9, math.pi - .3); post(-12.7, -5.2, .2); post(12.7, -5.2, math.pi - .2); post(-3.8, 7.4, math.pi, 1.7, 110); post(3.8, 7.4, 0, 1.7, 110)

def cane(x, z, ry, h=1.7):
    P = [(0, y, 0) for y in np.linspace(-.1, h, 9)] + [(.3 - .3 * math.cos(a), h + .3 * math.sin(a), 0) for a in np.linspace(.3, math.pi + .15, 8)]; m = M(x, 0, z, 0, ry, .08); V = [Vector(p) for p in P]; L = len(V)
    dense = [V[int(t)].lerp(V[min(L - 1, int(t) + 1)], t % 1) for t in np.linspace(0, L - 1.001, 49)]
    for i in range(0, 48, 4): tube(dense[i:i + 5], .115, 'cane' if i // 4 % 2 else 'white', m=m, n=9)
    ball(M(x, 0, z, s=(.34, .14, .32)), 'snow', wob=.2)
for x, z, r in ((-3.4, -9.6, 0), (3.4, -9.6, math.pi), (-10.2, 6.3, .3), (10.2, 6.3, math.pi - .3)): cane(x, z, r)
def mailbox(x, z, ry):
    m = M(x, 0, z, 0, ry); box(m @ M(0, .5, 0), (.16, 1.05, .16), 'log', .03); b = m @ M(0, 1.28, 0); P = [(-.34, -.28), (.34, -.28), (.34, .08)] + [(math.cos(a) * .34, .08 + math.sin(a) * .3) for a in np.linspace(.3, math.pi - .3, 7)] + [(-.34, .08)]
    plate(b, P, .95, 'redwood', r=.03); plate(b @ M(0, 0, .49), [(u * .84, v * .84) for u, v in P], .05, 'dark', r=.01); box(b @ M(0, -.05, .54, -.15), (.46, .3, .06), 'white', .02); box(b @ M(.42, .22, -.1), (.05, .55, .07), 'gold', .01); box(b @ M(.42, .42, .06), (.05, .18, .3), 'gold', .01); cap(*(b @ Vector((0, .36, 0))), .36, .15, .5, ry)
mailbox(-4.95, -8.5, .1)
def sleigh(x, z, ry):
    m = M(x, 0, z, 0, ry)
    for s in (-1, 1):
        tube([(-1.35, .16, s * .5), (-.9, .08, s * .5), (.9, .08, s * .5), (1.35, .2, s * .5), (1.62, .52, s * .5), (1.5, .8, s * .5), (1.28, .74, s * .5)], .055, 'gold', m=m, n=7)
        for u in (-.7, 0, .7): tube([(u, .08, s * .5), (u * .92, .5, s * .42)], .04, 'gold', m=m, n=6)
        plate(m @ M(0, .42, s * .5), [(-1.25, .98), (-1.3, .5), (-1.1, .1), (-.7, 0), (.7, 0), (1.15, .16), (1.42, .6), (1.2, .52), (.9, .4), (.3, .36), (-.3, .5), (-.8, .86)], .1, 'redwood', r=.03)
        tube([(-1.27, 1.42, s * .5), (-.82, 1.3, s * .5), (-.3, .94, s * .5), (.3, .8, s * .5), (.9, .84, s * .5), (1.4, 1.03, s * .5)], .05, 'gold', m=m, n=6)
        plate(m @ M(-.3, .72, s * .56), star(.2, .09), .04, 'gold', r=.008)
    box(m @ M(-.1, .5, 0), (2, .1, 1), 'dark', .02); box(m @ M(-1.18, .95, 0, 0, 0, .12), (.1, 1, 1), 'redwood', .03); box(m @ M(1.16, .75, 0, 0, 0, -.4), (.1, .55, 1), 'redwood', .03); box(m @ M(-.8, .72, 0), (.6, .26, .9), 'cream', .1, seg=2)
    for i, (px, py, pz, w, c) in enumerate(((-.1, .55, .1, .62, 1), (.55, .55, -.12, .55, 2), (.18, 1.05, -.1, .46, 3), (.62, 1.0, .1, .36, 4))): v = m @ Vector((px, py, pz)); parcel(*v, w, ry + i * .5, f'gift{c}', rib='white' if i % 2 else 'gold')
sleigh(5.1, -9.5, .12)
for i, (x, y, z, w, c) in enumerate(((7.7, 0, -9.9, 1.15, 0), (8.95, 0, -9.7, .95, 3), (8.3, 0, -8.85, .75, 1), (7.85, .97, -9.95, .8, 2), (8.8, .82, -9.75, .62, 4), (7.2, 0, -8.95, .55, 4))): parcel(x, y, z, w, i * .4 - .3, f'gift{c}', rib=('gold', 'white', 'gold', 'white', 'gold', 'white')[i])
for x, z, r in ((-7.4, 3.6, .3), (7.6, -4.3, .27), (-3.5, 6.6, .24), (10.4, 5.2, .3), (-10.6, 5.6, .33), (2.35, -3.7, .2)):
    for k in range(3): ball(M(x + k * r * .9, r * .2, z + (k % 2) * r, ry=k, s=(r * (1 - k * .22), r * .72 * (1 - k * .2), r * .9 * (1 - k * .22))), 'stone', wob=.35)

# four post balloons; each is its own mesh because the winner's takes off
BB = [[] for _ in YARD]
for k, ((x, z), d) in enumerate(YARD):
    g = f'balloon{k}'; H = TH[k]; Rr = H * .31; cy = H * .69; c = M(x, 0, z); GN = 12
    prof = [(.2, -1.3), (.33, -1.18), (.56, -.95), (.82, -.6), (.97, -.2), (1, .12), (.93, .45), (.75, .74), (.45, .93), (.16, 1.0), (0, 1.01)]
    for gi in range(GN):      # puffy cloth panels
        bm = bmesh.new(); S = 4; rows = [[bm.verts.new((math.sin((gi + j / S) / GN * tau) * r * Rr * (1 + .05 * math.sin(j / S * math.pi)), cy + y * Rr, math.cos((gi + j / S) / GN * tau) * r * Rr * (1 + .05 * math.sin(j / S * math.pi)))) for j in range(S + 1)] for r, y in prof]
        for a, b in zip(rows, rows[1:]):
            for j in range(S): bm.faces.new((a[j], a[j + 1], b[j + 1], b[j]))
        bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-4); put(bm, c, f'team{k}' if gi % 2 else 'cream', g, sharp=2)
    ring_ = lambda r, y, t, m_: tube([(math.sin(i / 24 * tau) * r, y, math.cos(i / 24 * tau) * r) for i in range(24)], t, m_, g, 6, c, closed=True)
    ring_(Rr * 1.045, cy - .02 * Rr, .05, 'gold'); ring_(Rr * .24, cy - 1.27 * Rr, .045, 'gold'); ball(c @ M(0, cy + Rr * .9, 0, s=(Rr * .5, Rr * .17, Rr * .5)), 'snow', g, 2, .18, -.5)
    for i in range(6): a = i / 6 * tau; plate(c @ M(math.sin(a) * Rr * 1.02, cy + .3 * Rr, math.cos(a) * Rr * 1.02, -.32, a), star(Rr * .16, Rr * .075), .04, 'gold', g, .008)
    by = cy - Rr * 1.27; lathe(c, [(.36, .02), (.44, .3), (.5, .66), (.47, .68), (.4, .3), (0, .3)], 'wicker', 14, g, cap=False); ring_(.49, .68, .06, 'dark'); ring_(.42, .1, .045, 'dark'); parcel(x + .1, .32, z + .05, .42, .4, f'gift{(k + 1) % 5}', g=g, rib='white')
    for i in range(4): a = i / 4 * tau + tau / 8; tube([(math.sin(a) * .47, .68, math.cos(a) * .47), (math.sin(a) * Rr * .24, by, math.cos(a) * Rr * .24)], .025, 'dark', g, 5, c)
    plate(c @ M(0, H * 1.06 + .22, 0, -.35), star(.44, .2), .15, 'lampglass', g, .04)
    for i in range(0, GN, 2):
        for r, y in ((.7, -.78), (.985, .28), (.62, .84)): a = i / GN * tau; BB[k].append((Vector((x + math.sin(a) * (r * Rr + .06), cy + y * Rr, z + math.cos(a) * (r * Rr + .06))), .07, i // 2 % 5))
    lamp(x - d[0] * 1.7, 1.5, z - d[1] * 1.7 + (.6 if k % 2 else 0), '#ffb765', 60, .5)

# ---------------------------------------------------------------- ground
def snow_mesh(name, x0, x1, z0, z1, st, hole=None, fine=True, lift=0):
    nx, nz = round((x1 - x0) / st), round((z1 - z0) / st); V = [(x0 + (x1 - x0) * i / nx, z0 + (z1 - z0) * j / nz) for j in range(nz + 1) for i in range(nx + 1)]; F = []
    for j in range(nz):
        for i in range(nx):
            a = j * (nx + 1) + i; cx, cz = x0 + (i + .5) * (x1 - x0) / nx, z0 + (j + .5) * (z1 - z0) / nz
            if hole and hole[0] < cx < hole[1] and hole[2] < cz < hole[3]: continue
            F.append((a, a + nx + 1, a + nx + 2, a + 1))
    me = bpy.data.meshes.new(name); me.from_pydata([(x, -z, ground(x, z, fine) + lift) for x, z in V], [], F); me.shade_smooth(); o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); return o
IN = (-15, 15, -11.5, 11.5); BOX = (-32, 32, -27, 19)
def plaza():
    """the round stone square: rings of cut stones, a gold star, snow in the joints"""
    rows = [(1.62, 2.05, 14), (2.1, 2.6, 18), (2.65, 3.15, 22), (3.2, 3.85, 26)]
    for q, (r0, r1, n) in enumerate(rows):
        o = R.uniform(0, 1)
        for i in range(n):
            a0, a1 = (i + o + .05) / n * tau, (i + o + .95) / n * tau; P = [(math.sin(a) * r, math.cos(a) * r) for r, A in ((r0, (a0, (a0 + a1) / 2, a1)), (r1, (a1, (a0 + a1) / 2, a0))) for a in A]
            plate(M(0, -.05 + R.uniform(-.012, .015), .1, tau / 4, 0, 0), P, .16, 'stone2' if q == 1 or (q == 3 and i % 2) else 'stone', 'plaza', .035)
    for i in range(8): a = i / 8 * tau; plate(M(math.sin(a) * 2.88, .035, .1 + math.cos(a) * 2.88, -tau / 4, a), [(0, .75 if i % 2 == 0 else .5), (.17, 0), (0, -.3), (-.17, 0)], .05, 'gold', 'plaza', .02)
    for i in range(12): a = i / 12 * tau + .1; ball(M(math.sin(a) * 1.6, 0, .1 + math.cos(a) * 1.6, ry=a, s=(.3, R.uniform(.12, .2), .19)), 'stone', 'static', 2, .3)
plaza()
if not ONLY or ONLY == 'ground':
    pass
g = snow_mesh('snowhi', *BOX, .16); g.data.materials.append(MATS['snow'])
for i, (x, z, r) in enumerate(ICE):       # frozen puddles sunk a little into the snow
    n = 48; bm = bmesh.new(); P = []
    for j in range(n): a = j / n * tau; t = math.atan2(math.sin(a) * .92, math.cos(a) * 1.15); k = r / (1 + .07 * math.sin(3 * t + x) + .035 * math.sin(7 * t)); P.append((x + math.cos(a) * 1.15 * k, z + math.sin(a) * .92 * k))
    f = bm.faces.new([bm.verts.new((px, .0, pz)) for px, pz in P]); f.normal_update(); f.normal_flip() if f.normal.y < 0 else 0; put(bm, M(0, .035, 0), 'ice', 'plaza')
    for j in range(n):
        if R.random() < .8: px, pz = P[j]; ball(M(px, .01, pz, ry=R.uniform(0, 6), s=(R.uniform(.1, .22), R.uniform(.03, .07), R.uniform(.08, .15))), 'frost', 'plaza', 1, .3)
for q in range(90):         # tracks of earlier visitors
    pass
trails = [((-9, 4.6), (-3, 5)), ((9, 1.2), (5.6, -1.2)), ((-7, -6.5), (-1.5, -4.4)), ((8.6, 6), (3.6, 1.8))]
me = g.data; dents = []
for (x0, z0), (x1, z1) in trails:
    L = math.hypot(x1 - x0, z1 - z0); nx, nz = -(z1 - z0) / L, (x1 - x0) / L
    for i in range(int(L / .42)): u = i * .42 / L; s = .13 if i % 2 else -.13; w = .35 * math.sin(u * 5); dents.append((x0 + (x1 - x0) * u + nx * (s + w), z0 + (z1 - z0) * u + nz * (s + w), math.atan2(x1 - x0, z1 - z0)))
for v in me.vertices:
    x, z = v.co.x, -v.co.y
    if abs(x) < 12 and abs(z) < 9:
        for a, b, t in dents:
            if abs(x - a) < .3 and abs(z - b) < .3: c, s = math.cos(t), math.sin(t); p, q = (x - a) * c - (z - b) * s, (x - a) * s + (z - b) * c; v.co.z -= .07 * math.exp(-(p / .085) ** 2 - (q / .15) ** 2)
# the light: low warm sun from the front left, clear blue evening sky
sky('#3f86ee', '#a6c4ff', .8); sun((-13, 13, 8), '#ffdcae', 2.7, .05); lamp(0, .8, .1, '#38c8ff', 90, .9)
# planted firs only for the light and shadow they throw on the ground
SHADOWFIR = []
for g_, _, _ in FIRS: join(g_)
for x, y, z, k, s in PLANT:
    o = bpy.data.objects.new('pf', bpy.data.objects[f'fir{k}'].data); o.matrix_world = Matrix.Translation((x, -z, y)) @ Matrix.Scale(s, 4); sc.collection.objects.link(o); SHADOWFIR.append(o)
for k, (_, h, _) in enumerate(FIRS): bpy.ops.mesh.primitive_plane_add(size=9, location=(60 + k * 12, 0, 0)); bpy.context.object.data.materials.append(MATS['snow'])
st = join('static'); BAL = [join(f'balloon{k}') for k in range(4)]; pz = join('plaza'); res = {'plant': [[round(v, 2) for v in p] for p in PLANT]}; EXP = 1.0
if ONLY == 'view':      # a quick look from the game's camera
    c = bpy.data.cameras.new('v'); o = bpy.data.objects.new('v', c); sc.collection.objects.link(o); sc.camera = o; c.sensor_fit = 'VERTICAL'; c.angle = math.radians(46); o.location = (0, -(.45 + math.cos(.94) * 21.2), math.sin(.94) * 21.2); o.rotation_euler = (math.pi / 2 - .94, 0, 0)
    sc.render.resolution_x, sc.render.resolution_y = 1280, 720; sc.cycles.samples = 48; sc.cycles.use_denoising = True; sc.render.image_settings.file_format = 'OPEN_EXR'; sc.render.filepath = OUT + '/v.exr'; bpy.ops.render.render(write_still=True); i = bpy.data.images.load(OUT + '/v.exr'); Image.fromarray(film(kit._px(i), EXP)).save(OUT + '/view.png'); sys.exit()
def low(name, x0, x1, z0, z1, st, hole=None):
    """the mesh the game draws: flat where people walk (the picture carries the detail), hills outside"""
    o = snow_mesh(name, x0, x1, z0, z1, st, hole, False); u = o.data.uv_layers.new(name='UVMap')
    for l in o.data.loops: v = o.data.vertices[l.vertex_index].co; u.data[l.index].uv = ((v.x - x0) / (x1 - x0), 1 - (-v.y - z0) / (z1 - z0))
    return o
if ONLY in ('', 'ground'):
    hide = [st, *BAL, *SHADOWFIR, *[bpy.data.objects[f'fir{k}'] for k in range(3)]]
    res['in'] = store(film(kit.camera(*IN, int(2048 * Q), int(160 * Q) or 1, hide, OUT + '/in.exr'), EXP), q=84); res['outer'] = store(film(kit.camera(*BOX, int(1536 * Q), int(96 * Q) or 1, hide, OUT + '/outer.exr'), EXP), q=82)
    a = low('ground_in', *IN, 1.15); b = low('ground_out', *BOX, 1); 
    # the outer sheet has a hole exactly where the inner one lies
    bm = bmesh.new(); bm.from_mesh(b.data)
    for ax, val in ((0, IN[0]), (0, IN[1]), (1, -IN[2]), (1, -IN[3])): co = [0, 0, 0]; no = [0, 0, 0]; co[ax] = val; no[ax] = 1; bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=co, plane_no=no)
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if IN[0] < f.calc_center_median().x < IN[1] and IN[2] < -f.calc_center_median().y < IN[3]], context='FACES'); bm.to_mesh(b.data); bm.free()
    for o in (a, b): bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.triangulate(bm, faces=bm.faces[:]); bm.to_mesh(o.data); bm.free()
    export([a, b], OUT + '/ground.glb'); json.dump(res, open(OUT + '/ground.json', 'w'))
if ONLY in ('', 'props'):
    F = [bpy.data.objects[f'fir{k}'] for k in range(3)]; P = [st, *BAL, *F]
    for o in P: cull(o, -.02)
    px = bake(P, int(2048 * Q), int(140 * Q) or 1, weight=lambda n: .62 if n.startswith('fir') else 1); np.save(OUT + '/props.npy', px); res['props'] = store(film(tidy(px), EXP), q=86)
    for k, o in enumerate(F): o.data.transform(Matrix.Identity(4)); o.location = (0, 0, 0)
    for k, ((x, z), _) in enumerate(YARD): pass
    export(P, OUT + '/props.glb'); r3 = lambda v: round(v, 2)
    res['bulbs'] = [[r3(v.x), r3(v.y), r3(v.z), c] for v, r, c in BULBS]; res['balloon'] = [[[r3(v.x), r3(v.y), r3(v.z), c] for v, r, c in b] for b in BB]; json.dump(res, open(OUT + '/props.json', 'w'))
