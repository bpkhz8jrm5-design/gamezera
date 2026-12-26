"""Things that stand around in the arenas of ZERA! WARS and ZERA! PAINT. Every prop is a function f(m) that builds itself with its foot at y = 0,
looking toward +z and about two units high; fit() puts one into the picture at a wanted height."""
import math, random
import bpy, bmesh
import numpy as np
from mathutils import Matrix, Vector
import kit
from kit import M, mat, put, box, lathe, ball, tube, plate, star, lamp
tau = math.tau; R = random.Random(11); GR = ['props']; U = R.uniform

def paints(snowy=0):
    """the paint pots; snowy = how much snow lies on roofs, trees and rocks"""
    W = dict(kind='wood', scale=1.2)
    for n, a, b in (('wood', '#b8713c', '#6a3c1e'), ('wood2', '#8f5229', '#4d2a14'), ('wood3', '#d9995a', '#93592c'), ('plank', '#c88246', '#7c4722'), ('redwood', '#c23a2a', '#7a1f1c')): mat(n, a, b, **W)
    for n, a, b in (('stone', '#b9ad9c', '#7d7268'), ('rock', '#c98a5c', '#8a5238'), ('nstone', '#8674b4', '#4d4080'), ('sand', '#e9bd82', '#b77f4c'), ('clay', '#d2683a', '#94402a'), ('clay2', '#a4442c', '#6d2a22'), ('basalt', '#5a4654', '#2e2230'), ('moon', '#b9bed8', '#7c80a8')): mat(n, a, b, 'stone')
    mat('iron', '#6b6f80', '#474a5a', rough=.38, spec=.6); mat('dark', '#2b2632'); mat('brass', '#ffc447', '#dc9226', rough=.28, spec=.8); mat('rope', '#d8a765', '#a3733c', 'cloth'); mat('white', '#fbf7f2', '#e6dfe2'); mat('cream', '#fff0d6', '#ecd2a4'); mat('black', '#17131a')
    for n, a, b in (('red', '#e23434', '#a81c2c'), ('orange', '#ff8a2a', '#d85c14'), ('yellow', '#ffcf3a', '#eda51e'), ('blue', '#3f86f0', '#2456b8'), ('teal', '#22b8b0', '#127a84'), ('purple', '#8a48d8', '#5c2ca4'), ('pink', '#ff7ab8', '#e24a92'), ('rose', '#ffb0d2', '#f58abc'), ('green', '#58b83c', '#2f8034'), ('mint', '#8ff0cc', '#58cfa8'), ('sky', '#7ed0ff', '#4aa4ec'), ('lilac', '#c99aff', '#a36cec')): mat(n, a, b, rough=.45, spec=.4)
    mat('leaf', '#5cc23a', '#2c8030', sub=.15); mat('leaf2', '#3a9a38', '#1c6430'); mat('leaf3', '#a4dc4a', '#5caa34'); mat('fall', '#ff9a32', '#d45a18'); mat('grass', '#86cf46', '#4a9834'); mat('cactus', '#5fb042', '#357c34'); mat('bone', '#fff0d0', '#dcbf92'); mat('hay', '#f6bf48', '#c8862a', 'cloth'); mat('gold', '#ffbe2c', '#ea8f16', rough=.25, spec=.9); mat('camel', '#eab068', '#c4843e'); mat('trunk', '#a86a38', '#6e4020', 'stone'); mat('ntrunk', '#6a4a84', '#3c2858', 'stone')
    mat('choco', '#7a4324', '#4e2816', rough=.3, spec=.6); mat('biscuit', '#eba958', '#bf7a34', 'cloth'); mat('waffle', '#eeb060', '#c07c36'); mat('icing', '#fff6fb', '#ffdcec', rough=.4); mat('gummy', '#ff9222', '#ff6a14', rough=.2, spec=.7, glow=.25, sub=.3); mat('cotton', '#ff9ed0', '#b9a6ff', 'snow', scale=.8); mat('cotton2', '#9ed4ff', '#c8a8ff', 'snow', scale=.8)
    mat('glass', '#ffc058', '#ff9a30', glow=1.25); mat('flame', '#ff6a10', '#f04a08', glow=1.05); mat('flame2', '#ffc02e', '#ffa01c', glow=1.3); mat('acid', '#8ae62e', '#5cc81c', glow=.45); mat('crystal', '#58e2ff', '#1fa8e8', 'ice', glow=.22, rough=.15, spec=.7, scale=2); mat('violet', '#c06aff', '#8a34e8', glow=.3, rough=.2)
    mat('snow', '#f7faff', '#dfe9fb', 'snow'); mat('pine', '#3c9a58', '#1d6644', snow=snowy * .7); mat('roof', '#d8392e', '#9a2022', 'wood', snow=snowy); mat('roof2', '#7a5ab4', '#4c3688', 'wood', snow=snowy)

# ---------------------------------------------------------------- small helpers
def B(m, x, y, z, a, b, c, mt, r=.03, rx=0, ry=0, rz=0, seg=2, wob=0): return box(m @ M(x, y, z, rx, ry, rz), (a, b, c), mt, r, GR[0], seg, wob)
def S(m, x, y, z, a, b, c, mt, rx=0, ry=0, rz=0, sub=3, wob=0): return ball(m @ M(x, y, z, rx, ry, rz, (a, b, c)), mt, GR[0], sub, wob)
def L(m, x, y, z, prof, mt, n=20, rx=0, ry=0, rz=0, f=None, cap=True): return lathe(m @ M(x, y, z, rx, ry, rz), prof, mt, n, GR[0], f, cap)
def T(m, pts, r, mt, n=8, taper=None, closed=False):
    s = sum(m.to_scale()) / 3; return tube([m @ Vector(p) for p in pts], r * s, mt, GR[0], n, taper=taper, closed=closed)
def ring(m, x, y, z, r, t, mt, rx=0, n=24, k=7, ry=0): q = m @ M(x, y, z, rx, ry); return T(q, [(math.sin(i / n * tau) * r, 0, math.cos(i / n * tau) * r) for i in range(n)], t, mt, k, closed=True)
def curve(P, n=14):
    """a soft line through points (Catmull-Rom)"""
    P = [Vector(p) for p in P]; Q = [P[0] * 2 - P[1]] + P + [P[-1] * 2 - P[-2]]; o = []
    for i in range(n + 1):
        t = i / n * (len(P) - 1); k = min(int(t), len(P) - 2); u = t - k; a, b, c, d = Q[k:k + 4]; o.append(.5 * ((2 * b) + (c - a) * u + (2 * a - 5 * b + 4 * c - d) * u * u + (3 * b - a - 3 * c + d) * u ** 3))
    return o
def sheet(m, rows, mt, thick=0):
    """a skin through rows of points"""
    bm = bmesh.new(); V = [[bm.verts.new(p) for p in r] for r in rows]
    for a, b in zip(V, V[1:]):
        for i in range(len(a) - 1): bm.faces.new([a[i], a[i + 1], b[i + 1], b[i]])
    if thick: bmesh.ops.solidify(bm, geom=bm.faces[:], thickness=thick)
    return put(bm, m, mt, GR[0], sharp=1.2)
def leaf(m, l, w, mt, bend=.5, fold=.25, n=7):
    """grows along +x from the origin, hangs down by bend"""
    r = [];
    for i in range(n + 1): u = i / n; k = w * math.sin(min(1, u * 1.15 + .06) * math.pi) ** .8 if i < n else .001; x = l * u; y = l * (.35 * u - bend * u * u); r.append([(x, y + fold * k, -k), (x, y, 0), (x, y + fold * k, k)])
    return sheet(m, r, mt)
def frond(m, l, mt, bend=.75, w=.34, n=15):
    P = [Vector((l * u * (1 - .12 * bend * u), l * (.42 * u - bend * u * u), 0)) for u in [i / n for i in range(n + 1)]]; T(m, P, .022, mt, 5, lambda u: 1.4 - u)
    bm = bmesh.new()
    for i in range(1, n + 1):
        d = (P[i] - P[i - 1]).normalized(); u = i / n; k = w * l * math.sin(min(1, u * .86 + .12) * math.pi) ** .7 + .03
        for s in (-1, 1): a, b = P[i - 1], P[i]; t = P[i] + d * k * .75 + Vector((0, -k * .38, s * k)); q = (a + t) / 2 + Vector((0, k * .13, 0)); v = [bm.verts.new(p) for p in (a, b, q + d * .05 * l, t, q - d * .02)]; bm.faces.new(v[::s])
    return put(bm, m, mt, GR[0], sharp=1.2)
def shrub(m, x, z, r, n=9, mts=('leaf', 'leaf2', 'leaf3'), up=.9):
    for i in range(n): a = i / n * tau + U(-.3, .3); leaf(m @ M(x, .02, z, 0, a, U(.3, up)), r * U(.8, 1.25), r * .24, mts[i % len(mts)], U(.35, .7))
def rocks(m, w, mt='stone', n=5, z=.25, h=.16, y=0):
    for i in range(n): u = (i + .5) / n - .5; s = U(.7, 1.3) * h; S(m, u * w + U(-.05, .05), y + s * .3, z + U(-.1, .15), s * 1.35, s, s * 1.1, mt, 0, U(0, 6), 0, 2, .3)
def lf(m, x, y, z, a, l, w, mt, tilt=1.15): return leaf(m @ M(x, y, z) @ M(rz=a) @ M(rx=tilt), l, w, mt, .2, .2, 5)          # a leaf that shows its face to the camera
def tuft(m, x, z, h=.3, n=7, mt='leaf'):
    for i in range(n): a = i / n * tau; leaf(m @ M(x, 0, z, 0, a, 1.0), h * U(.7, 1.1), h * .12, mt, .35, n=4)
def ivy(m, P, mts=('leaf', 'leaf2'), s=.11):
    for p in curve(P, 9): [lf(m, p.x + U(-.05, .05), p.y + U(-.05, .05), p.z + .02, U(-2.8, -.3), s * U(1.1, 1.7), s * .6, mts[R.random() < .4], U(.8, 1.4)) for _ in (0, 1)]
def fire(m, x, y, z, s, light=30):
    for k, (mt, q, dz) in enumerate((('flame', 1, 0), ('flame', .7, .12), ('flame2', .62, .22))):
        o = m @ M(x, y, z + dz * s, 0, k * 2.1, 0, s * q); lathe(o, [(.02, -.05), (.3, .08), (.42, .32), (.36, .62), (.2, .95), (.08, 1.25), (0, 1.5)], mt, 14, GR[0], lambda a, h: 1 + .22 * math.sin(a * 3 + h * 5 + k))
    for q in (-1, 1): lathe(m @ M(x + q * .26 * s, y + .1 * s, z, 0, 0, -q * .3, s * .55), [(.2, 0), (.3, .3), (.14, .8), (0, 1.2)], 'flame', 10, GR[0])
    if light: p = m @ Vector((x, y + .7 * s, z + .9 * s)); lamp(*p, '#ff9a40', light * (m.to_scale()[0]) ** 2, .2 * m.to_scale()[0])
def lantern(m, x, y, z, s, light=18, mt='iron'):
    L(m, x, y, z, [(.2 * s, 0), (.21 * s, .05 * s), (.16 * s, .08 * s)], mt, 12); L(m, x, y, z, [(.13 * s, .08 * s), (.17 * s, .25 * s), (.13 * s, .45 * s)], 'glass', 12); L(m, x, y, z, [(.2 * s, .45 * s), (.18 * s, .5 * s), (.06 * s, .62 * s), (0, .63 * s)], mt, 12)
    for i in range(4): a = i / 4 * tau + .78; T(m, [(x + math.sin(a) * .17 * s, y + .05 * s, z + math.cos(a) * .17 * s), (x + math.sin(a) * .19 * s, y + .27 * s, z + math.cos(a) * .19 * s), (x + math.sin(a) * .17 * s, y + .47 * s, z + math.cos(a) * .17 * s)], .016 * s, mt, 5)
    if light: k = m.to_scale()[0]; p = m @ Vector((x, y + .25 * s, z + .4 * s)); lamp(*p, '#ffb45a', light * k * k * s, .1 * k)

# ---------------------------------------------------------------- canyon
def crate(m, s=1):
    m = m @ M(s=s); B(m, 0, .5, 0, .92, .92, .92, 'plank', .02)
    for z in (-.47, .47):
        for q in (-.42, .42): B(m, q, .5, z, .16, 1, .1, 'wood', .02); B(m, 0, .5 + q, z, .7, .16, .1, 'wood', .02)
        for q in (-1, 1): B(m, 0, .5, z * (.97 + q * .015), .95, .13, .06, 'wood', .02, rz=q * .78)
    for x in (-.45, .45):
        for y in (.06, .94): S(m, x * .95, y * .95 + .02, .53, .035, .035, .03, 'iron', sub=1)
def barrel(m, mt='plank', hoop='iron'):
    L(m, 0, 0, 0, [(.36, 0), (.43, .25), (.46, .5), (.43, .75), (.36, 1), (.34, .95), (0, .95)], mt, 18); [ring(m, 0, y, 0, r, .025, hoop, n=18, k=5) for y, r in ((.12, .405), (.36, .462), (.66, .462), (.9, .405))]
def tank(m):
    for q in (-1, 1):
        for z in (-.5, .5): T(m, [(q * .78, 0, z * 1.3), (q * .58, 1.1, z)], .1, 'wood', 6)
        T(m, [(q * .74, .15, .62), (-q * .6, 1.0, .5)], .055, 'wood2', 6)
    B(m, 0, 1.08, 0, 1.6, .13, 1.4, 'wood2'); B(m, 0, .3, .62, 1.5, .1, .1, 'wood')
    L(m, 0, 1.14, 0, [(.66, 0), (.7, .1), (.68, .95), (0, .95)], 'plank', 28, f=lambda a, h: 1 + .012 * math.sin(a * 28)); [ring(m, 0, y, 0, .705, .03, 'iron', n=28) for y in (1.3, 1.62, 1.95)]
    L(m, 0, 2.06, 0, [(.86, 0), (.84, .06), (.1, .5), (0, .52)], 'redwood', 22); S(m, 0, 2.6, 0, .09, .1, .09, 'brass')
    T(m, curve([(.6, 1.9, .2), (.95, 1.95, .2), (1.02, 1.75, .2), (1.02, 1.0, .2)]), .06, 'iron', 8); L(m, 1.02, .9, .2, [(.1, 0), (.08, .14)], 'brass', 10); rocks(m, 1.9, 'rock', 6, .75, .15); tuft(m, -.85, .8, .35)
def cart(m):
    P = [(-1.0, 1.25), (1.0, 1.25), (.76, .42), (-.76, .42)]; plate(m @ M(0, 0, 0), P, 1.1, 'iron', GR[0], .04)
    for z in (-.56, .56):
        B(m, 0, 1.22, z, 2.12, .13, .1, 'dark'); [B(m, x, .83, z, .1, .82, .08, 'dark', rz=-x * .17) for x in (-.55, 0, .55)]
        for x in (-.48, .48): L(m, x, .27, z, [(.27, 0), (.27, .07), (.2, .1), (.1, .1), (.08, .16), (0, .16)], 'iron', 18, rx=tau / 4 if z > 0 else -tau / 4)
    for i in range(16): x = U(-.75, .75); S(m, x, 1.28 + (1 - abs(x)) * .28 * R.random(), U(-.1, .42), .23, .17, .2, 'gold', U(0, 3), U(0, 6), 0, 1)
    B(m, 0, .02, .5, 2.4, .06, .08, 'iron'); [B(m, x, -.02, .4, .2, .09, 1.1, 'wood2') for x in (-1, -.5, 0, .5, 1)]
def signpost(m, x, h, r=.11): B(m, x, h / 2, 0, r * 2, h, r * 2, 'wood', .03); B(m, x, h, 0, r * 2.7, .1, r * 2.7, 'iron', .02); B(m, x, .12, 0, r * 2.7, .24, r * 2.7, 'iron', .02)
def board(m):
    [signpost(m, x, 1.8) for x in (-.85, .85)]; B(m, 0, 1.68, 0, 2.1, .16, .18, 'wood'); B(m, 0, .42, 0, 2.0, .14, .16, 'wood'); B(m, 0, 1.05, -.03, 1.55, 1.1, .06, 'wood2'); B(m, 0, 1.03, .03, 1.2, .85, .03, 'cream', .01)
    for i in range(4): B(m, -.05 + U(-.06, .06), 1.28 - i * .16, .055, U(.55, .85), .045, .01, 'camel', 0)
    sheet(m, [[(x, 1.72 - .0 * x, .14), (x, 1.5 - .24 * math.cos(x * 1.55), .16 + .03 * math.sin(x * 9))] for x in np.linspace(-1, 1, 14)], 'red', .02); rocks(m, 2, 'rock', 6, .3, .13); ring(m, .85, .55, 0, .17, .05, 'rope')
def sign(m):
    signpost(m, -.8, 1.95); B(m, 0, 1.72, 0, 1.9, .17, .17, 'wood'); T(m, [(-.75, 1.2, 0), (-.3, 1.66, 0)], .06, 'wood2', 6); [T(m, [(x, 1.65, .02), (x, 1.32, .02)], .025, 'iron', 5) for x in (-.1, .72)]
    P = [(-.6, .3), (-.42, .42), (.42, .42), (.6, .3), (.6, -.3), (.42, -.42), (-.42, -.42), (-.6, -.3)]; plate(m @ M(.31, .92, .02), P, .14, 'brass', GR[0], .03); plate(m @ M(.31, .92, .06), [(x * .86, y * .82) for x, y in P], .14, 'wood', GR[0], .02); plate(m @ M(.31, .92, .15), [(x * .27, y * .27) for x, y in star()], .06, 'gold', GR[0], .01); rocks(m, 1.1, 'rock', 4, .25, .13); tuft(m, -.5, .3, .3)
def skull(m):
    rocks(m, 1.7, 'rock', 4, .1, .36); S(m, 0, .3, 0, .75, .32, .5, 'rock', sub=3, wob=.2); S(m, .02, 1.0, .25, .4, .36, .34, 'bone'); L(m, .0, .5, .48, [(.17, 0), (.2, .12), (.26, .5)], 'bone', 14, rx=-.25)
    for q in (-1, 1): S(m, q * .19, 1.0, .53, .1, .12, .08, 'black'); S(m, q * .07, .6, .68, .035, .07, .03, 'black', rz=q * .2); T(m, curve([(q * .3, 1.2, .2), (q * .72, 1.2, .2), (q * .92, 1.45, .22), (q * .85, 1.8, .26)]), .13, 'bone', 9, lambda u: 1.05 - u * .95); ring(m, q * .48, 1.21, .2, .12, .035, 'clay2', rx=0, n=12, ry=0)
    cactus(m @ M(-.75, .1, .3, s=.38), 1); tuft(m, .75, .4, .35); tuft(m, .1, .65, .25)
def klamp(m):
    signpost(m, -.35, 1.9); B(m, .1, 1.72, 0, 1.1, .16, .16, 'wood'); T(m, [(-.3, 1.3, 0), (.08, 1.66, 0)], .05, 'wood2', 6); T(m, [(.5, 1.66, 0), (.5, 1.42, 0)], .025, 'iron', 5); lantern(m, .5, .75, 0, 1.1); rocks(m, .9, 'rock', 4, .25, .14); ring(m, -.35, .85, 0, .16, .045, 'rope', n=14); ring(m, -.35, .78, 0, .16, .045, 'rope', n=14)
def bale(m, x, y, z, a=1.0, ry=0):
    q = m @ M(x, y + .33, z, 0, ry); B(q, 0, 0, 0, a, .64, .7, 'hay', .09, seg=3, wob=.015)
    for i in range(90): u, v = U(-.5, .5) * a, U(-.3, .3); w = R.random(); k = U(.08, .2); T(q, [(u, v if w < .7 else .32, .35 if w < .7 else U(-.3, .3)), (u + U(-k, k), (v if w < .7 else .34) + U(-.05, .06), (.38 if w < .7 else U(-.3, .3)))], .008, 'hay', 3)
    for s in (-.26, .26): [T(q, [(s * a, .33, -.35), (s * a, .335, .355), (s * a, -.33, .355)], .025, 'wood2', 5)]
def hay(m): bale(m, -.5, 0, 0, 1.02, .05); bale(m, .53, 0, 0, 1.0, -.08); bale(m, .02, .64, 0, 1.08, .12); rocks(m, 2, 'rock', 4, .5, .1); tuft(m, -1, .45, .25)
def wheel(m):
    q = m @ M(0, 1, 0); ring(q, 0, 0, 0, .86, .11, 'wood', tau / 4, 28, 6); ring(q, 0, 0, 0, .97, .035, 'iron', tau / 4, 28, 5); L(q, 0, 0, -.16, [(.2, 0), (.24, .06), (.24, .26), (.18, .32), (.08, .34), (0, .36)], 'iron', 16, rx=tau / 4)
    for i in range(8): a = i / 8 * tau; T(q, [(math.sin(a) * .18, math.cos(a) * .18, 0), (math.sin(a) * .82, math.cos(a) * .82, 0)], .06, 'wood3', 6)
    rocks(m, 1.5, 'rock', 5, .15, .16)
def mill(m):
    for q in (-1, 1):
        for z in (-1, 1): T(m, [(q * .62, 0, z * .4), (q * .18, 1.75, z * .15)], .07, 'wood', 6)
        T(m, [(q * .6, .1, .38), (-q * .4, .85, .27)], .04, 'wood2', 5); T(m, [(q * .42, .85, .27), (-q * .27, 1.45, .2)], .04, 'wood2', 5)
    for y, w in ((.85, .95), (1.45, .65), (.12, 1.3)): B(m, 0, y, .28 if y > .2 else .4, w, .09, .08, 'wood')
    c = m @ M(-.05, 2.15, .3); L(c, 0, 0, -.2, [(.16, 0), (.18, .1), (.18, .25), (.1, .3), (0, .32)], 'iron', 16, rx=tau / 4); T(m, [(0, 2.15, .1), (.95, 2.15, .1)], .05, 'wood2', 6); plate(m @ M(1.15, 2.15, .1), [(-.25, .1), (.25, .3), (.25, -.3), (-.25, -.1)], .05, 'redwood', GR[0], .01)
    for i in range(10): a = i / 10 * tau; q = c @ M(0, 0, 0, 0, 0, a); plate(q @ M(0, .52, .02, 0, .35), [(-.08, -.32), (.08, -.32), (.17, .32), (-.17, .32)], .04, 'cream' if i % 2 else 'redwood', GR[0], .01)
    rocks(m, 1.6, 'rock', 5, .55, .15); tuft(m, -.7, .6, .3)
def cactus(m, fl=0):
    rib = lambda a, h: 1 + .1 * math.cos(a * 9); D = lambda x, y, z, r, h, rz=0: L(m, x, y, z, [(r * .85, 0), (r, h * .3), (r, h * .75), (r * .8, h * .93), (r * .4, h), (0, h)], 'cactus', 36, rz=rz, f=rib); D(0, 0, 0, .3, 2.3)
    for q, y, h in ((-1, .85, .8), (1, 1.15, .65)): T(m, curve([(q * .2, y, 0), (q * .5, y, 0), (q * .66, y + .1, 0), (q * .7, y + .3, 0)]), .19, 'cactus', 12); D(q * .7, y + .2, 0, .19, h)
    for i in range(46): a = U(0, tau); y = U(.15, 2.1); x = math.sin(a) * .33; z = abs(math.cos(a)) * .33; T(m, [(x, y, z), (x * 1.22, y + .03, z * 1.22)], .008, 'cream', 3)
    if fl: [S(m, math.sin(i / 6 * tau) * .16, 2.36 + math.cos(i / 6 * tau) * .16, .1, .13, .13, .05, 'pink', sub=2) for i in range(6)]; S(m, 0, 2.36, .16, .09, .09, .06, 'yellow', sub=2)
    rocks(m, 1.0, 'rock', 4, .25, .13); tuft(m, .35, .3, .3); tuft(m, -.4, .25, .3)
def crane(m):
    """1.34 wide for every unit of height; the ring hangs at the right end, 66 % up"""
    for z in (-.3, .3): B(m, -.72, .95, z, .2, 1.9, .2, 'wood'); T(m, [(-1.2, .1, z), (-.75, 1.4, z)], .09, 'wood', 6); T(m, [(-.1, .1, z), (-.7, 1.4, z)], .09, 'wood', 6); B(m, -.68, .1, z, 1.35, .18, .2, 'wood2'); T(m, [(-.65, 1.05, z * .8), (.3, 1.62, z * .3)], .08, 'wood2', 6)
    B(m, .15, 1.72, 0, 2.3, .24, .28, 'wood'); [B(m, x, 1.72, 0, .2, .3, .34, 'iron') for x in (-.72, 1.18)]; [ring(m, .3 + i * .075, 1.72, 0, .2, .045, 'rope', n=12, k=6, ry=0, rx=0) for i in range(0)]
    for i in range(5): B(m, .3 + i * .08, 1.72, 0, .07, .3, .34, 'rope', .03)
    B(m, 1.13, 1.43, 0, .2, .4, .2, 'iron', .05); T(m, [(1.13, 1.3, 0), (1.13, 1.1, 0)], .03, 'iron', 6); ring(m, 1.13, 1.0, 0, .12, .04, 'brass', tau / 4, 18); barrel(m @ M(.25, 0, .15, s=.5)); rocks(m, 1.2, 'rock', 4, .5, .1)

# ---------------------------------------------------------------- desert
def base(m, w, mt='sand', h=.1): L(m @ M(s=(1, 1, .5)), 0, -.02, 0, [(w / 2, 0), (w / 2, h * .7), (w / 2 - .06, h), (0, h)], mt, 40, f=lambda a, y: 1 + .025 * math.sin(a * 7) + .02 * math.sin(a * 11))
def tent(m):
    base(m, 2.5); n = 16
    for i in range(n):
        a0, a1 = [(k / n) * tau for k in (i, i + 1)]; mt = 'red' if i % 2 else 'cream'; am = (a0 + a1) / 2; P = lambda a, r, y, b=0: (math.sin(a) * r * (1 + b), y, math.cos(a) * r * (1 + b)); prof = [(.02, 2.05), (.25, 1.72), (.6, 1.42), (1.02, 1.18)]
        sheet(m, [[P(a0, r, y), P(am, r, y, -.03), P(a1, r, y)] for r, y in prof], mt, .02); sheet(m, [[P(a0, 1.03, 1.18), P(am, 1.05, 1.18), P(a1, 1.03, 1.18)], [P(a0, 1.06, 1.05), P(am, 1.1, .96), P(a1, 1.06, 1.05)]], 'cream' if i % 2 else 'red', .02)
        if abs(math.atan2(math.sin(am), math.cos(am))) > .55: sheet(m, [[P(a0, .97, 1.16), P(am, .93, 1.16), P(a1, .97, 1.16)], [P(a0, 1.05, .05), P(am, 1.0, .05), P(a1, 1.05, .05)]], mt, .02)
    for q in (-1, 1): sheet(m, [[(q * .52, 1.12, .84), (q * .8, 1.12, .6)], [(q * .55, .7, .84), (q * .8, .7, .62)], [(q * .72, .4, .78), (q * .82, .4, .66)], [(q * .62, .06, .9), (q * .9, .06, .6)]], 'red', .03); lantern(m, q * 1.12, .62, .35, .6, 8, 'brass'); T(m, [(q * 1.12, 0, .35), (q * 1.12, 1.15, .35)], .03, 'wood2')
    L(m, 0, 2.02, 0, [(.08, 0), (.1, .06), (.05, .1), (.09, .18), (0, .34)], 'brass', 12); S(m, -.2, .22, .3, .32, .16, .22, 'red'); S(m, .22, .2, .35, .3, .14, .2, 'purple'); S(m, .05, .36, .2, .26, .13, .18, 'orange'); p = m @ Vector((0, .8, .5)); k = m.to_scale()[0]; lamp(*p, '#ffb060', 14 * k * k, .2 * k)
def jar(m, x, z, s, mt, bands=('cream', 'yellow'), ears=0):
    q = m @ M(x, 0, z, s=s); L(q, 0, 0, 0, [(.22, 0), (.34, .12), (.46, .42), (.42, .7), (.24, .9), (.2, 1.0), (.29, 1.08), (.28, 1.13), (.2, 1.1), (.17, .9)], mt, 26, cap=False)
    for i, (y, r) in enumerate(((.38, .46), (.62, .447))): ring(q, 0, y, 0, r, .022, bands[i % 2], n=26, k=5)
    for i in range(13): a = i / 13 * tau; S(q, math.sin(a) * .462, .5, math.cos(a) * .462, .045, .05, .015, bands[i % 2], ry=a, sub=1)
    if ears: [T(q, curve([(s_ * .24, .98, 0), (s_ * .5, 1.0, 0), (s_ * .46, .68, 0)]), .045, mt, 7) for s_ in (-1, 1)]
def jars(m): base(m, 2.1); jar(m @ M(0, .06), -.38, -.1, 1.45, 'clay', ears=1); jar(m @ M(0, .06), .55, 0, .98, 'clay2'); jar(m @ M(0, .06), .1, .42, .66, 'teal'); rocks(m, 1.8, 'sand', 3, .5, .1)
def sun(m):
    base(m, 2.3); B(m, 0, .22, 0, 1.9, .3, .7, 'sand', .05, wob=.02); B(m, 0, .48, 0, 1.6, .24, .55, 'sand', .05, wob=.02); L(m, 0, 1.18, -.14, [(.72, 0), (.74, .04), (.74, .26), (.7, .3), (0, .3)], 'sand', 36, rx=tau / 4)
    for i in range(13): a = -2.05 + i / 12 * 4.1; B(m, math.sin(a) * .85, 1.18 + math.cos(a) * .85, 0, .4, .27, .42, 'sand', .04, rz=-a, wob=.02)
    c = m @ M(0, 1.18, .18); L(c, 0, 0, 0, [(.24, 0), (.24, .05), (.18, .09), (0, .1)], 'gold', 24, rx=tau / 4); [plate(c @ M(0, 0, .03, 0, 0, i / 12 * tau), [(-.075, .28), (0, .56 if i % 2 else .46), (.075, .28)], .06, 'gold', GR[0], .01) for i in range(12)]; [B(m, q * .5, .48, .28, .26, .12, .05, 'teal') for q in (-1, 1)]; ivy(m, [(.95, .1, .4), (.85, .6, .35), (.95, 1.0, .25)]); tuft(m, -1.0, .35, .35)
def camel(m):
    base(m, 2.4); S(m, .12, .62, 0, .82, .46, .42, 'camel'); S(m, .15, .98, 0, .36, .34, .3, 'camel'); [S(m, x, .2, .3, .4, .14, .16, 'camel') for x in (-.4, .62)]; T(m, curve([(-.55, .6, .05), (-.85, .7, .1), (-.88, 1.05, .1), (-.78, 1.42, .1)]), .2, 'camel', 12, lambda u: 1.1 - .3 * u)
    S(m, -.86, 1.55, .1, .24, .22, .2, 'camel'); S(m, -1.08, 1.46, .12, .22, .15, .16, 'cream'); [S(m, -.7, 1.75, .1 + q * .14, .06, .12, .05, 'camel', rz=-.4) for q in (-1, 1)]; T(m, [(-.98, 1.6, .28), (-.92, 1.63, .29), (-.86, 1.6, .28)], .018, 'black'); T(m, curve([(-1.2, 1.4, .24), (-1.08, 1.34, .28), (-.97, 1.4, .27)]), .015, 'black'); ring(m, -.98, 1.5, .1, .2, .025, 'red', rx=.2, n=16)
    sheet(m, [[(x, .55 + .43 * math.sin(i / 10 * math.pi) * (1.05 if i else 1) + (.12 if 3 < i < 7 else 0), -.5 * math.cos(i / 10 * math.pi)) for i in range(11)] for x in (-.28, 0, .3, .6)], 'red', .04); B(m, .16, .62, .5, .3, .3, .03, 'gold', rz=.78); B(m, .16, .62, .52, .18, .18, .03, 'teal', rz=.78); [T(m, [(-.25 + i * .1, .55, .5), (-.25 + i * .1, .4, .52)], .018, 'yellow', 4) for i in range(9)]
    for y, mt, r in ((1.42, 'purple', .17), (1.7, 'teal', .13)): L(m, -.12, y, .05, [(r, 0), (r, .56)], mt, 14, rz=-tau / 4); [ring(m @ M(x, y, .05, 0, 0, tau / 4), 0, 0, 0, r, .02, 'gold', n=14, k=5) for x in (0, .3)]
def palm(m, base_=1, coco=1, mts=('leaf', 'leaf2', 'leaf3')):
    if base_: base(m, 1.7)
    P = curve([(-.05, 0, 0), (-.16, .55, 0), (-.08, 1.15, 0), (.18, 1.75, 0)], 12)
    for i in range(12): a, b = P[i], P[i + 1]; r = .21 - i * .0085; T(m, [a, b], r, 'trunk', 12, lambda u: 1.0 if u < .5 else 1.18); 
    for i in range(13): a = i / 13 * tau + U(-.12, .12); frond(m @ M(.2, 1.78, 0, 0, a, U(-.05, .25)), U(.95, 1.2), mts[i % 3], U(.72, .95))
    for i in range(5): a = i / 5 * tau; frond(m @ M(.2, 1.8, 0, 0, a + .4, .65), .8, mts[(i + 2) % 3], .8)
    if coco: [S(m, .2 + math.sin(a) * .15, 1.62, math.cos(a) * .15 + .05, .13, .13, .13, 'choco') for a in (-.9, .1, 1.1)]
    shrub(m, -.45, .25, .4, 7); shrub(m, .4, .3, .36, 7); rocks(m, 1.2, 'rock', 4, .35, .12)
def scact(m): base(m, 2.0); cactus(m @ M(-.12, .04, 0, s=(1.15, .82, 1.15)), 1); L(m, .68, .05, .3, [(.2, 0), (.34, .2), (.34, .42), (.2, .6), (0, .64)], 'cactus', 36, f=lambda a, h: 1 + .09 * math.cos(a * 11)); S(m, .68, .7, .3, .08, .06, .08, 'pink', sub=2)
def rugs(m):
    base(m, 2.3); [B(m, .0, y, 0, w, .3, .8, mt, .12, seg=3) for y, w, mt in ((.24, 1.8, 'purple'), (.54, 1.7, 'purple'))]; L(m, -.8, .98, .02, [(.24, 0), (.25, .03), (.25, 1.55), (.24, 1.58), (0, 1.58)], 'red', 20, rz=-tau / 4); [ring(m @ M(x, .98, .02, 0, 0, tau / 4), 0, 0, 0, .255, .02, 'gold', n=18, k=5) for x in (-.7, -.62, .6, .68)]
    for r in (.08, .15, .21): ring(m @ M(.79, .98, .02, 0, 0, tau / 4), 0, 0, 0, r, .02, 'cream', n=16, k=5)
    sheet(m, [[(x, .73, .1), (x, .73, .4), (x + .02, .6, .46), (x + .03, .18, .5)] for x in (.12, .45, .78)], 'teal', .04); B(m, .47, .45, .5, .26, .26, .03, 'gold', rz=.78, rx=-.05); [T(m, [(.14 + i * .08, .2, .51), (.14 + i * .08, .06, .54)], .02, 'yellow', 4) for i in range(9)]; [S(m, -.88, y, .42, .06, .1, .06, 'gold', sub=2) for y in (.24, .54)]
def pillar(m):
    base(m, 1.9); B(m, -.05, .2, 0, 1.05, .26, .8, 'sand', .05, wob=.02); L(m, -.05, .32, 0, [(.42, 0), (.42, .1), (.34, .18), (.32, .7), (.3, 1.1), (.32, 1.2)], 'sand', 40, f=lambda a, h: 1 - (.05 * abs(math.sin(a * 8)) if .2 < h < 1.12 else 0)); L(m, -.05, 1.42, 0, [(.34, 0), (.37, .05), (.37, .2), (.34, .25)], 'gold', 28); L(m, -.05, 1.66, 0, [(.36, 0), (.5, .15), (.5, .24), (0, .3)], 'sand', 9)
    B(m, -.05, 1.92, 0, 1.1, .14, .7, 'sand', .04, rz=-.05, wob=.03); B(m, .68, .18, .15, .42, .28, .4, 'sand', .05, rz=.25, wob=.03); rocks(m, 1.7, 'sand', 4, .5, .12); ivy(m, [(-.5, .1, .3), (-.4, .7, .28), (-.42, 1.35, .25)])
def sfire(m):
    base(m, 1.7)
    for q in (-1, 0, 1): T(m, curve([(q * .32, .62, .15 * (1 - abs(q))), (q * .5, .35, .3 * (1 - abs(q)) + .1), (q * .42, .06, .3 * (1 - abs(q)) + .1)]), .06, 'dark', 7)
    L(m, 0, .5, 0, [(.2, 0), (.5, .12), (.68, .34), (.72, .44), (.62, .42), (.4, .3), (0, .3)], 'dark', 28); ring(m, 0, .94, 0, .69, .05, 'brass', n=28); [plate(m @ M(math.sin(a) * .63, .76, math.cos(a) * .63, -.4, a), [(-.07, -.07), (.07, -.07), (0, .08)], .05, 'gold', GR[0], .01) for a in np.linspace(-1.2, 1.2, 7)]; [ring(m, q * .74, .75, .05, .13, .035, 'brass', tau / 4, 14, ry=.6 * q) for q in (-1, 1)]; fire(m, 0, .92, 0, .95, 40)

# ---------------------------------------------------------------- candy
def candybase(m, w): base(m, w, 'biscuit', .1)
def gum(m, x, y, z, r, mt): S(m, x, y, z, r, r * .82, r, mt)
CC = ('pink', 'yellow', 'mint', 'sky', 'lilac', 'orange')
def sprinkle(m, n, f, s=.055):
    for i in range(n): p, k = f(); T(m, [p - k * s, p + k * s], s * .33, CC[i % 6], 5)
def lolly(m, a='pink', b='cream', h=1.0):
    candybase(m, .95); T(m, [(0, .05, 0), (0, h, 0)], .055, 'white', 10); c = m @ M(0, h + .55, 0); L(c, 0, 0, -.1, [(.5, 0), (.6, .04), (.62, .1), (.6, .16), (.5, .2), (0, .22)], a, 40, rx=tau / 4)
    for k in range(6): T(c, [(math.cos(k / 6 * tau + u * 2.4) * u * .56, math.sin(k / 6 * tau + u * 2.4) * u * .56, .12 - .03 * u * u) for u in np.linspace(.06, 1, 12)], .055, (b, 'yellow', 'lilac')[k % 3], 6, lambda u: .35 + .75 * u)
    for q in (-1, 1): S(m, q * .19, h - .06, .09, .2, .12, .07, 'pink', rz=q * .35); T(m, [(q * .04, h - .1, .1), (q * .16, h - .34, .1)], .045, 'pink', 6)
    S(m, 0, h - .06, .13, .07, .07, .06, 'rose'); [gum(m, x, .15, z, .13, mt) for x, z, mt in ((-.28, .15, 'pink'), (.27, .2, 'sky'), (.05, .3, 'yellow'))]
def cane(m):
    candybase(m, 1.2); P = [Vector((-.2, .1 + i * .11, 0)) for i in range(12)] + [Vector((.14 - math.cos(a) * .34, 1.34 + math.sin(a) * .38, 0)) for a in np.linspace(0, math.pi * 1.12, 15)][1:]; T(m, P, .16, 'white', 14)
    for i in range(0, len(P) - 2, 2):                                             # stripes wind around the stick
        a, b = P[i], P[i + 1]; d = (P[min(len(P) - 1, i + 1)] - a).normalized(); nrm = Vector((-d.y, d.x, 0)); T(m, [a + d * .11 * (k / 14) * 1.2 + (nrm * math.cos(k / 14 * tau) + Vector((0, 0, 1)) * math.sin(k / 14 * tau)) * .145 for k in range(15)], .045, 'red', 6)
    L(m, -.15, .06, 0, [(.42, 0), (.44, .1), (.36, .22), (.2, .27), (0, .28)], 'choco', 22, f=lambda a, h: 1 + .06 * math.sin(a * 6)); L(m, -.15, .2, 0, [(.36, 0), (.33, .1), (.18, .17), (0, .18)], 'icing', 22, f=lambda a, h: 1 + .1 * math.sin(a * 5)); sprinkle(m, 9, lambda: (Vector((-.15 + U(-.25, .25), .37, U(.05, .25))), Vector((U(-1, 1), 0, U(-1, 1))).normalized()))
def cup(m, mt='pink'):
    candybase(m, 1.3); L(m, 0, .06, 0, [(.4, 0), (.62, .62), (0, .62)], 'biscuit', 60, f=lambda a, h: 1 + .045 * math.cos(a * 20)); S(m, 0, .72, 0, .66, .22, .66, 'choco'); L(m, 0, .74, 0, [(.7, 0), (.76, .1), (.7, .27), (.5, .42), (.3, .5), (0, .52)], mt, 44, f=lambda a, h: 1 + (.06 * math.sin(a * 8) if h < .15 else 0))
    [S(m, math.sin(a) * .68, .72, math.cos(a) * .68, .1, .14, .08, mt, ry=a) for a in [i / 9 * tau for i in range(9)]]; L(m, 0, 1.18, 0, [(.42, 0), (.44, .08), (.3, .2), (.28, .25), (.12, .36), (0, .4)], 'icing', 30, f=lambda a, h: 1 + .05 * math.sin(a * 6 + h * 8)); S(m, 0, 1.62, 0, .16, .16, .16, 'red'); T(m, curve([(0, 1.72, 0), (.06, 1.9, 0), (.2, 1.98, 0)]), .02, 'leaf2', 5)
    def f(): a = U(-1.3, 1.3); y = U(.88, 1.1); r = .8 - (y - .8) * .75; return Vector((math.sin(a) * r, y + .03, math.cos(a) * r)), Vector((math.cos(a), U(-.6, .6), 0)).normalized()
    sprinkle(m, 24, f)
def chut(m):
    candybase(m, 2.5); W, H = .82, .85; B(m, 0, H / 2 + .08, 0, W * 2, H, 1.3, 'biscuit', .04); plate(m @ M(0, H + .08, 0), [(-W, 0), (W, 0), (0, .85)], 1.3, 'biscuit', GR[0], .02)
    for q in (-1, 1):
        an = math.atan2(.85, W)
        for r_ in range(5):
            for k in range(5): u = (r_ + .5) / 5; S(m, q * (W + .2) * (1 - u) + q * .02, H + .02 + u * 1.08, -.62 + k * .34, .17, .08, .2, 'pink' if (r_ + k) % 2 else 'rose', rz=-q * an)
        T(m, [(q * (W + .24), H - .02, .74), (0, H + 1.12, .74)], .085, 'icing', 10); [gum(m, q * (W + .2) * (1 - u), H + .1 + u * 1.12, .8, .1, CC[i % 6]) for i, u in enumerate((.12, .4, .68))]
        T(m, [(q * W, .08, .68), (q * W, H + .05, .68)], .1, 'white', 10); [ring(m, q * W, .15 + i * .19, .68, .085, .04, 'red', rx=.35, n=12, k=5) for i in range(5)]; L(m, q * .5, .52, .66, [(.13, 0), (.13, .05), (0, .05)], CC[1 + (q > 0)], 16, rx=tau / 4)
    B(m, 0, .4, .665, .46, .68, .08, 'pink', 0); L(m, 0, .74, .615, [(.23, 0), (.23, .08), (0, .08)], 'pink', 20, rx=tau / 4); T(m, [(-.3, .08, .7), (-.3, .74, .7)] + [(math.cos(a) * -.3, .74 + math.sin(a) * .3, .7) for a in np.linspace(.2, math.pi - .2, 8)] + [(.3, .74, .7), (.3, .08, .7)], .05, 'icing', 8); S(m, .14, .42, .72, .035, .035, .035, 'gold'); L(m, 0, H + .42, .64, [(.15, 0), (.17, .04), (.15, .08), (0, .08)], 'glass', 18, rx=tau / 4); ring(m, 0, H + .42, .7, .17, .04, 'icing', tau / 4, 18); gum(m, 0, H + 1.22, .72, .14, 'mint'); [gum(m, x, .16, .75, .13, CC[i]) for i, x in enumerate((-1.02, .52, 1.0))]
def bear(m):
    candybase(m, 1.6); g = 'gummy'; S(m, 0, .62, 0, .5, .56, .4, g); S(m, 0, 1.36, 0, .46, .4, .36, g); S(m, 0, 1.26, .3, .2, .15, .14, g)
    for q in (-1, 1): S(m, q * .34, 1.7, 0, .16, .16, .12, g); S(m, q * .42, .82, .22, .19, .22, .2, g); S(m, q * .34, .28, .3, .22, .22, .22, g); S(m, q * .16, 1.44, .34, .045, .05, .03, 'choco')
    S(m, 0, 1.31, .44, .05, .035, .03, 'choco')
def choc(m):
    candybase(m, 2.2); L(m, 0, .06, 0, [(.62, 0), (.95, .5), (.99, .56), (.9, .55), (0, .5)], 'cream', 48); [T(m, [(math.sin(a) * .64, .09, math.cos(a) * .64), (math.sin(a) * .95, .53, math.cos(a) * .95)], .075, 'pink', 6) for a in np.linspace(-1.5, 1.5, 9)]; L(m, 0, .5, 0, [(.93, 0), (.9, .09), (0, .1)], 'choco', 40)
    for y, r, h in ((.58, .72, .42), (1.0, .5, .38), (1.38, .3, .34)): L(m, 0, y, 0, [(r * .5, 0), (r * .62, h * .35), (r * .98, h * .5), (r * 1.06, h * .78), (r, h), (0, h * 1.02)], 'choco', 40); [T(m, [(math.sin(a) * r * 1.03, y + h * .85, math.cos(a) * r * 1.03), (math.sin(a) * r * 1.07, y + h * .85 - l, math.cos(a) * r * 1.07)], .05, 'choco', 7) for a, l in [(i / 11 * tau, U(.12, .32)) for i in range(11)]]
    S(m, 0, 1.76, 0, .2, .09, .2, 'choco'); [L(m, x, .32, .85, [(0, 0), (.1, -.04 + .1), (.15, .2), (.1, .27), (0, .28)], 'red', 12) for x in (-.95, .92)]; [B(m, x, .2, .95, .24, .2, .22, 'white', .06, seg=3, ry=.4) for x in (-.3, .28)]
def maca(m):
    candybase(m, 1.4)
    for i, (mt, mc) in enumerate((('lilac', 'purple'), ('yellow', 'orange'), ('pink', 'rose'))):
        q = m @ M(U(-.05, .05), .1 + i * .55, 0, 0, 0, U(-.06, .06)); L(q, 0, 0, 0, [(.42, 0), (.6, .06), (.63, .16), (.6, .2)], mt, 32); L(q, 0, .19, 0, [(.56, 0), (.58, .06), (.56, .12)], 'icing', 32); L(q, 0, .3, 0, [(.6, 0), (.63, .05), (.6, .14), (.42, .21), (0, .24)], mt, 32); [S(q, math.sin(a) * .61, y, math.cos(a) * .61, .05, .035, .05, mt, sub=1) for y in (.19, .32) for a in [k / 22 * tau for k in range(22)]]
def ctree(m):
    base(m, 1.6, 'mint'); T(m, [(0, .05, 0), (0, 1.1, 0)], .13, 'white', 12); [ring(m, 0, .16 + i * .17, 0, .115, .045, 'pink', rx=.4, n=14, k=5) for i in range(6)]
    for x, y, z, r, k in ((-.55, 1.35, 0, .42, 0), (.55, 1.3, 0, .42, 1), (0, 1.25, .2, .45, 0), (-.3, 1.75, 0, .45, 0), (.35, 1.75, 0, .42, 1), (0, 2.05, 0, .38, 0), (.1, 1.55, .3, .4, 1), (-.3, 1.4, .3, .34, 0)): S(m, x, y, z, r, r * .86, r, 'cotton2' if k else 'cotton', wob=.12, sub=4)
    [gum(m, x, .14, z, .12, mt) for x, z, mt in ((-.5, .2, 'yellow'), (-.3, .32, 'sky'), (.4, .3, 'pink'), (.55, .15, 'lilac'))]
def cone(m):
    candybase(m, 1.1); L(m, 0, .08, 0, [(.24, 0), (.44, .85), (.52, .87), (.52, 1.02), (.46, 1.04), (0, 1.0)], 'waffle', 28); [T(m, [(math.sin(a + s * u * 1.0) * (.25 + .19 * u), .1 + .83 * u, math.cos(a + s * u * 1.0) * (.25 + .19 * u)) for u in np.linspace(0, 1, 6)], .018, 'biscuit', 4) for a in np.linspace(-1.8, 1.8, 9) for s in (-1, 1)]
    for i, (y, r, mt) in enumerate(((1.1, .44, 'icing'), (1.32, .38, 'pink'), (1.52, .28, 'icing'), (1.68, .18, 'pink'))): ring(m, 0, y, 0, r * .58, r * .5, mt, n=24, k=12)
    S(m, .02, 1.86, 0, .1, .16, .1, 'pink'); T(m, [(.2, 1.4, 0), (.42, 2.05, 0)], .07, 'biscuit', 10); sprinkle(m, 12, lambda: (lambda a, y: (Vector((math.sin(a) * (.62 - (y - 1.1) * .6), y, math.cos(a) * (.62 - (y - 1.1) * .6))), Vector((math.cos(a), .4, 0)).normalized()))(U(-1.2, 1.2), U(1.12, 1.6)))
def donut(m, mt='pink'):
    R_ = .42; ring(m, 0, .2, 0, R_, .2, 'biscuit', n=36, k=16); o = [(math.sin(i / 40 * tau) * R_, .235, math.cos(i / 40 * tau) * R_) for i in range(40)]; T(m, o, .2, mt, 16, closed=True); sprinkle(m, 22, lambda: (lambda a, d: (Vector((math.sin(a) * (R_ + d), .42 - abs(d) * .5, math.cos(a) * (R_ + d))), Vector((U(-1, 1), 0, U(-1, 1))).normalized()))(U(0, tau), U(-.13, .13)), .05)

# ---------------------------------------------------------------- jungle
def bloom(m, x, y, z, s, mt='pink', rx=.5, ry=0):
    q = m @ M(x, y, z, rx, ry, U(0, 1), s)
    for i in range(5): a = i / 5 * tau; S(q, math.sin(a) * .5, math.cos(a) * .5, .1, .4, .46, .08, mt, .35 * math.cos(a), -.35 * math.sin(a), -a, 2)
    S(q, 0, 0, .1, .2, .2, .08, 'red' if mt == 'pink' else 'orange', sub=2); T(q, [(0, 0, .1), (.05, .1, .6)], .05, 'yellow', 6); S(q, .05, .1, .62, .08, .08, .08, 'yellow', sub=2)
def bush(m):
    S(m, 0, .5, 0, .6, .5, .45, 'leaf2', wob=.2)
    for i in range(46): a = U(0, tau); r_ = U(.1, .7); lf(m, math.sin(a) * r_, .55 + math.cos(a) * r_ * .75, .5 - r_ * .45, tau / 4 - a + U(-.4, .4), U(.4, .6), U(.12, .17), ('leaf', 'leaf2', 'leaf3')[i % 3], U(.6, 1.3))
    for i in range(16): a = U(0, tau); e = U(.1, .8); leaf(m @ M(math.sin(a) * .2, .25, math.cos(a) * .15, 0, a, e), U(.75, 1.15), U(.17, .26), ('leaf', 'leaf2', 'leaf3')[i % 3], U(.35, .75))
    for x, y, z, s, mt in ((-.42, .75, .62, .27, 'pink'), (.3, .52, .75, .29, 'pink'), (0, 1.08, .4, .16, 'yellow'), (.62, .9, .42, .15, 'yellow'), (-.1, .32, .85, .14, 'yellow'), (-.75, .35, .5, .15, 'rose')): bloom(m, x, y, z, s, mt, -.15, x * .5)
    for k in range(5): leaf(m @ M(.45, 1.1 + k * .13, .3, 0, 0, .9 if k % 2 else 2.2), .3, .06, 'red', .1)
def torch(m):
    L(m, 0, 0, 0, [(.1, 0), (.12, .1), (.1, .3), (.13, 1.0), (.14, 1.35)], 'wood', 12); [ring(m, 0, y, 0, .135, .035, 'rope', n=14, k=5) for y in (.95, 1.02, 1.09)]; L(m, 0, 1.3, 0, [(.16, 0), (.26, .18), (.3, .5), (.34, .56), (.3, .62), (0, .55)], 'wood3', 18); [ring(m, 0, y, 0, r, .03, 'wood2', n=18, k=5) for y, r in ((1.46, .255), (1.78, .3))]; fire(m, 0, 1.85, 0, .68, 26)
def parrot(m):
    S(m, 0, .62, 0, .33, .5, .3, 'red', rz=-.25); S(m, .22, 1.22, .03, .33, .33, .3, 'red'); S(m, .36, 1.22, .2, .16, .2, .14, 'white'); S(m, .36, 1.26, .32, .05, .06, .03, 'black'); T(m, curve([(.5, 1.28, .05), (.72, 1.26, .05), (.74, 1.0, .05)]), .14, 'cream', 10, lambda u: 1.05 - .9 * u); S(m, .53, 1.05, .05, .1, .08, .08, 'dark')
    for i, mt in enumerate(('yellow', 'green', 'blue', 'blue')): S(m, -.1 - i * .1, .72 - i * .15, .26 - i * .02, .3 - i * .02, .13, .07, mt, rz=.75)
    for i, mt in enumerate(('red', 'blue', 'red')): S(m, -.42 - i * .07, .12 + i * .05, -.05 + i * .06, .4, .07, .06, mt, rz=.65)
    for x in (.02, .24): [T(m, [(x, .16, .12), (x + k * .09, .03, .22)], .03, 'orange', 5) for k in (-1, 0, 1)]
    for a in (-.3, 0, .3): S(m, .12 + a * .3, 1.56, 0, .05, .16, .05, 'red', rz=.4 - a)
def tiki(m):
    W = 'trunk'; q = lambda x, y, z, a, b, c, mt=W, r=.06, rz=0: B(m, x, y, z, a, b, c, mt, r, rz=rz); L(m, 0, 0, 0, [(.5, 0), (.52, .1), (.5, .5), (.48, .56), (.46, 1.9), (.5, 2.0), (.5, 2.2), (.44, 2.28), (0, 2.28)], W, 10); q(0, .28, .4, .9, .5, .3); q(0, 1.9, .38, .95, .22, .3, r=.05)
    for s in (-1, 1): q(s * .25, 1.62, .46, .42, .16, .2, rz=-s * .3); S(m, s * .22, 1.42, .47, .15, .09, .07, 'cream', rz=-s * .2); S(m, s * .2, 1.42, .53, .06, .06, .03, 'black'); q(s * .46, 1.25, .2, .16, .5, .3); q(s * .2, 1.98, .5, .12, .3, .08, 'wood3', .02, s * .5)
    q(0, 1.32, .55, .24, .42, .22, r=.08); q(0, .9, .44, .78, .42, .2, r=.08); B(m, 0, .9, .53, .62, .28, .06, 'black', .04); [B(m, x, y, .56, .11, .12, .06, 'cream', .02) for x in (-.24, -.12, 0, .12, .24) for y in (.98, .82)]; L(m, 0, .28, .5, [(.13, 0), (.13, .08), (0, .09)], 'wood3', 16, rx=tau / 4); [B(m, math.sin(a) * .2, .28 + math.cos(a) * .2, .56, .035, .1, .04, 'wood3', .01, rz=-a) for a in [i / 8 * tau for i in range(8)]]; rocks(m, 1.1, 'stone', 5, .45, .12); tuft(m, -.55, .4, .3); tuft(m, .55, .4, .26)

# ---------------------------------------------------------------- ice
def shard(m, x, z, h, r, rz=0, rx=0, mt='crystal', n=6): L(m, x, -.04, z, [(r * .8, 0), (r, h * .7), (0, h)], mt, n, rx=rx, rz=rz, ry=U(0, 1))
def ice(m):
    for x, z, h, r, rz in ((0, 0, 2.0, .34, 0), (-.42, .1, 1.35, .24, .28), (.45, .08, 1.45, .25, -.25), (-.72, .15, .85, .18, .5), (.78, .12, .9, .19, -.5), (.2, .34, .95, .2, -.12), (-.22, .36, .8, .18, .16), (.55, .4, .5, .13, -.4), (-.55, .42, .5, .13, .4)): shard(m, x, z, h, r, rz)
    S(m, 0, .02, .2, 1.0, .13, .5, 'snow', wob=.1); k = m.to_scale()[0]; p = m @ Vector((0, .7, 1)); lamp(*p, '#5fd8ff', 8 * k * k, .4 * k)
def snowman(m, hat='red'):
    S(m, 0, .5, 0, .6, .53, .55, 'snow', sub=4); S(m, 0, 1.32, 0, .44, .41, .41, 'snow', sub=4); ring(m, 0, .99, 0, .32, .12, 'red', n=22, k=10); B(m, .2, .72, .5, .2, .5, .09, 'red', .04, rx=-.12, rz=.1); [S(m, 0, y, z, .06, .06, .05, 'black', sub=2) for y, z in ((.72, .54), (.5, .59), (.28, .55))]
    for q in (-1, 1): S(m, q * .15, 1.42, .38, .055, .07, .04, 'black', sub=2); T(m, curve([(q * .45, .75, .1), (q * .8, .95, .12), (q * 1.0, 1.15, .1)]), .035, 'wood2', 6); [T(m, [(q * .85, 1.0, .11), (q * .85 + q * .1 + k * .12, 1.2, .14)], .022, 'wood2', 5) for k in (-1, .5)]; S(m, q * .27, 1.28, .33, .07, .05, .04, 'rose', sub=2)
    L(m, 0, 1.32, .38, [(.075, 0), (.05, .18), (0, .38)], 'orange', 10, rx=tau / 4 - .1); T(m, [(math.sin(a) * .2, 1.23 - math.cos(a) * .07, .39) for a in np.linspace(-.9, .9, 7)], .018, 'black', 5); ring(m, 0, 1.6, 0, .34, .1, 'cream', n=22, k=9); L(m, 0, 1.6, 0, [(.36, 0), (.34, .16), (.2, .33), (0, .38)], hat, 22); S(m, 0, 2.04, 0, .14, .14, .14, 'white', wob=.1); S(m, 0, .03, .1, .85, .08, .55, 'snow')
def pine(m):
    T(m, [(0, 0, 0), (0, .6, 0)], .14, 'trunk', 10)
    for k in range(5):
        y = .32 + k * .37; r = .84 - k * .15; n = 13 - k
        L(m, 0, y, 0, [(r * .55, .06), (r * .3, .32), (.05, .52)], 'pine', 12, cap=False)
        for i in range(n): a = i / n * tau + k * .3; q = m @ M(0, y + .2, 0, 0, a, -.42); S(q, r * .62, 0, 0, r * .42, .1, r * .24, 'pine', sub=3, wob=.12); S(q, r * .6, .07, 0, r * .33, .075, r * .17, 'snow', sub=3, wob=.15) if kit.MATS['pine'].get('snowy', 1) else 0
    L(m, 0, 2.05, 0, [(.2, 0), (.1, .22), (0, .4)], 'pine', 10); S(m, 0, 2.3, 0, .1, .16, .1, 'snow'); S(m, 0, .02, .1, .5, .07, .35, 'snow')
def cabin(m):
    W, H, D = .85, .8, 1.1; S(m, 0, .02, .2, 1.45, .1, .95, 'snow', wob=.06)
    for y in np.arange(.12, H + .1, .15): L(m, -W - .08, y, D / 2, [(.08, 0), (.08, 2 * W + .16)], 'wood3', 10, rz=-tau / 4); [L(m, q * W, y + .07, -D / 2 - .08, [(.08, 0), (.08, D + .16)], 'wood3', 10, rx=tau / 4) for q in (-1, 1)]
    B(m, 0, H / 2 + .05, 0, 2 * W, H, D, 'wood2', .02); plate(m @ M(0, H + .08, 0), [(-W, 0), (W, 0), (0, .72)], D, 'wood', GR[0], .02)
    for q in (-1, 1):
        a = math.atan2(.72, W); c = m @ M(q * (W + .22) / 2, H + .08 + .36 - .08, .05, 0, 0, -q * a); B(c, 0, .06, 0, 1.36, .1, D + .5, 'redwood', .03); S(c, 0, .16, 0, .7, .13, (D + .52) / 2, 'snow', wob=.05, sub=4); B(c, 0, .15, 0, 1.36, .13, D + .5, 'snow', .06, seg=3, wob=.02)
        B(m, q * .5, .5, D / 2 + .07, .36, .36, .06, 'glass', .02); [B(m, q * .5 + x, .5 + y, D / 2 + .11, w, h, .05, 'wood', .01) for x, y, w, h in ((0, 0, .04, .36), (0, 0, .36, .04), (-.2, 0, .06, .46), (.2, 0, .06, .46), (0, .21, .46, .06), (0, -.21, .46, .06))]; S(m, q * .5, .32, D / 2 + .12, .24, .05, .08, 'snow')
    B(m, 0, .38, D / 2 + .08, .4, .64, .07, 'redwood', .02); S(m, .12, .38, D / 2 + .13, .03, .03, .03, 'brass', sub=2); L(m, 0, H + .36, D / 2 + .0, [(.13, 0), (.13, .06), (0, .06)], 'glass', 16, rx=tau / 4); ring(m, 0, H + .36, D / 2 + .07, .14, .03, 'wood', tau / 4, 16)
    for i in range(5): B(m, .45 + U(-.01, .01), H + .35 + i * .13, -.1, .32, .12, .32, 'stone', .03, wob=.02)
    S(m, .45, H + 1.02, -.1, .22, .08, .22, 'snow'); [B(m, 0, .05 + i * .07, D / 2 + .42 - i * .13, .7, .08, .2, 'wood', .02) for i in range(2)]; [T(m, [(1.05 + k * .12, .05, D / 2 + .1), (1.1 + k * .12, .95, D / 2 - .05)], .035, 'red', 6) for k in (0, 1)]; lantern(m, -.27, .62, D / 2 + .16, .38, 10); k = m.to_scale()[0]; p = m @ Vector((0, .55, D / 2 + .7)); lamp(*p, '#ffb45a', 14 * k * k, .3 * k)
def flag(m, mt='red'):
    S(m, 0, .02, 0, .42, .16, .36, 'snow', wob=.1); T(m, [(0, 0, 0), (0, 1.85, 0)], .075, 'white', 12); [ring(m, 0, .2 + i * .22, 0, .055, .035, mt, rx=.45, n=12, k=5) for i in range(8)]; S(m, 0, 1.95, 0, .14, .14, .14, 'gold')
    sheet(m, [[(x, 1.75 - .02 * k, .05 * math.sin(x * 5)), (x, 1.48, .05 * math.sin(x * 5 + .4)), (x, 1.2 + .02 * k, .05 * math.sin(x * 5 + .8))] for k, x in enumerate(np.linspace(.07, 1.0, 9))] + [[(1.2, 1.7, 0), (1.02, 1.46, 0), (1.18, 1.26, 0)]], mt, .025)

# ---------------------------------------------------------------- night
def plinth(m, w=1.2, h=.55): B(m, 0, .12, 0, w * 1.15, .24, .9, 'nstone', .05, wob=.02); B(m, 0, .14 + h / 2, 0, w * .9, h - .1, .72, 'nstone', .05, wob=.02); B(m, 0, h + .1, 0, w * 1.02, .13, .82, 'nstone', .04); plate(m @ M(0, .12 + h / 2, .37), [(0, .12), (.12, 0), (0, -.12), (-.12, 0)], .05, 'moon', GR[0], .01); ivy(m, [(-w * .55, .1, .46), (-w * .5, h * .6, .44), (-w * .35, h + .15, .42)]); ivy(m, [(w * .5, .08, .48), (w * .42, h * .5, .44)])
def pump(m):
    B(m, 0, .08, .1, 1.0, .16, .7, 'nstone', .05, wob=.02); L(m, 0, .16, 0, [(.2, 0), (.5, .1), (.64, .38), (.6, .68), (.36, .86), (0, .84)], 'orange', 72, f=lambda a, h: 1 + .07 * abs(math.sin(a * 5)) - .04)
    L(m, 0, .98, 0, [(.5, 0), (.52, .06), (.3, .18), (.14, .3), (0, .32)], 'roof2', 20); ring(m, 0, 1.42, 0, .15, .045, 'dark', tau / 4, 18)
    for q in (-1, 1): plate(m @ M(q * .25, .68, .585, -.05, q * .35), [(math.cos(a) * .13, math.sin(a) * (.12 if a < math.pi else .03)) for a in np.linspace(0, tau, 14)[:-1]], .08, 'flame2', GR[0], 0); shrub(m, q * .6, .35, .42, 7)
    P = [(math.cos(a) * .36, .02 - math.sin(a) * .24) for a in np.linspace(0, math.pi, 13)]; plate(m @ M(0, .47, .62, .06), P + [(-.2, .06), (0, .02), (.2, .06)], .1, 'flame2', GR[0], 0); k = m.to_scale()[0]; p = m @ Vector((0, .6, 1.1)); lamp(*p, '#ff9a30', 14 * k * k, .2 * k)
def ntree(m):
    for P, r in (([(-.5, 0, .1), (-.15, .3, .1), (-.05, .8, 0), (.12, 1.2, 0), (.05, 1.6, 0)], .3), ([(.5, 0, .15), (.2, .3, .1), (.05, .8, 0), (.1, 1.2, 0)], .28), ([(0, 0, .4), (.02, .4, .2), (0, .9, .05)], .26), ([(.05, 1.0, 0), (-.4, 1.25, .1), (-.75, 1.2, .1), (-.95, 1.45, .1), (-.75, 1.65, .1)], .17), ([(.1, 1.2, 0), (.5, 1.4, .1), (.85, 1.3, .1), (1.05, 1.5, .1), (.9, 1.7, .1)], .16), ([(.05, 1.5, 0), (-.25, 1.85, 0), (-.55, 1.9, 0), (-.6, 2.1, 0)], .13), ([(.05, 1.55, 0), (.35, 1.9, 0), (.65, 1.85, 0), (.7, 2.1, 0)], .12)): T(m, curve(P, 16), r, 'ntrunk', 10, lambda u: 1.05 - .75 * u)
    S(m, .02, .62, .3, .17, .22, .06, 'glass'); ring(m, .02, .62, .3, .2, .04, 'ntrunk', tau / 4, 16)
    for x, y in ((-1.0, 1.7), (-.7, 1.85), (-1.05, 1.3), (-.55, 1.05), (1.1, 1.75), (.85, 1.95), (1.15, 1.35), (.65, 1.1), (-.65, 2.2), (.75, 2.2), (-.3, 2.0), (.3, 2.05), (0, 1.95)): [lf(m, x, y, .14, a + U(-.4, .4), U(.24, .36), .11, 'fall') for a in (.2, 1.3, 2.4, 3.6, 5)]
    for x, z, s in ((-.75, .4, .32), (-.98, .35, .2), (.75, .4, .22)): L(m, x, 0, z, [(.12 * s * 2, 0), (.1 * s * 2, s)], 'cream', 10); L(m, x, s * .85, z, [(s * .95, 0), (s * .8, s * .35), (s * .4, s * .6), (0, s * .66)], 'purple', 18)
    rocks(m, 1.6, 'nstone', 4, .5, .11); tuft(m, .4, .55, .3)
def ghost(m):
    plinth(m, 1.25, .5); q = m @ M(0, .66, 0); mt = 'moon'; L(q, 0, 0, 0, [(.42, 0), (.38, .2), (.36, .5), (.36, .85), (.28, 1.12), (.12, 1.26), (0, 1.29)], mt, 36, f=lambda a, h: 1 + (.12 * math.sin(a * 6) * (1 - h / .4) if h < .4 else 0))
    for s in (-1, 1): T(q, curve([(s * .25, .55, .05), (s * .55, .62, .1), (s * .72, .9, .1)]), .14, mt, 10, lambda u: 1.05 - .35 * u); S(q, s * .12, .98, .29, .05, .09, .04, 'dark')
    S(q, 0, .78, .345, .12, .09, .04, 'dark')
def gate(m):
    for q in (-1, 1): B(m, q * .78, .62, 0, .42, 1.24, .42, 'nstone', .04, wob=.02); B(m, q * .78, 1.28, 0, .56, .12, .56, 'nstone', .03); B(m, q * .78, .1, 0, .56, .2, .56, 'nstone', .03); lantern(m, q * .78, 1.34, 0, .85, 14, 'roof2'); ivy(m, [(q * .9, .1, .24), (q * .75, .55, .24), (q * .9, 1.1, .24)])
    [T(m, [(x, .1, 0), (x, 1.05 + .22 * math.cos(x * 2.4), 0)], .035, 'dark', 6) for x in np.linspace(-.48, .48, 6)]; [L(m, x, 1.02 + .22 * math.cos(x * 2.4), 0, [(.04, 0), (.08, .05), (0, .22)], 'dark', 6) for x in np.linspace(-.48, .48, 6)]; [B(m, 0, y, 0, 1.2, .06, .06, 'dark', .01) for y in (.3, .92)]; plate(m @ M(0, .62, .04), [(0, .2), (.13, 0), (0, -.2), (-.13, 0)], .06, 'violet', GR[0], .01); rocks(m, 1.8, 'nstone', 4, .35, .1)
def garg(m):
    plinth(m, 1.25, .5); q = m @ M(0, .66, 0); mt = 'nstone'; S(q, 0, .38, 0, .32, .38, .28, mt); S(q, 0, .9, .08, .33, .28, .28, mt); S(q, 0, .8, .3, .2, .12, .1, mt)
    for s in (-1, 1):
        S(q, s * .2, .12, .22, .15, .13, .2, mt); T(q, [(s * .24, .55, .12), (s * .2, .1, .3)], .08, mt, 8); L(q, s * .2, 1.08, .05, [(.1, 0), (.07, .16), (0, .34)], mt, 8, rz=-s * .35); S(q, s * .13, .96, .32, .06, .045, .03, 'flame2'); plate(q @ M(s * .1, .73, .39), [(-.025, 0), (.025, 0), (0, -.07)], .03, 'cream', GR[0], 0)
        W_ = [(0, 0), (.32, .48), (.72, .62), (.78, .3), (.68, .02), (.52, .1), (.42, -.12), (.28, .02), (.14, -.16)]; plate(q @ M(s * .2, .5, -.12, 0, 0 if s > 0 else math.pi), W_, .06, mt, GR[0], .02); [T(q, [(s * .2, .5, -.06), (s * (.2 + x), .5 + y, -.06)], .03, mt, 6) for x, y in ((.72, .62), (.68, .05), (.42, -.08))]
def cand(m):
    L(m, 0, 0, 0, [(.45, 0), (.46, .07), (.22, .15), (.1, .24), (.17, .36), (.08, .5), (.1, .85), (.2, .92), (.08, 1.0), (.07, 1.2)], 'brass', 20); plate(m @ M(0, .68, .1), [(0, .13), (.09, 0), (0, -.13), (-.09, 0)], .08, 'violet', GR[0], .02)
    for q in (-1, 0, 1):
        h = 1.2 if not q else 1.0
        if q: T(m, curve([(0, .55, 0), (q * .3, .5, 0), (q * .55, .68, 0), (q * .55, h, 0)]), .055, 'brass', 8)
        L(m, q * .55, h, 0, [(.08, 0), (.2, .06), (.19, .1), (.1, .1), (.1, .42), (0, .4)], 'cream', 14); L(m, q * .55, h, 0, [(.1, -.02), (.21, .05), (.2, .09)], 'brass', 14); L(m, q * .55, h + .44, 0, [(0, 0), (.075, .1), (.05, .22), (0, .34)], 'flame2', 10)
    k = m.to_scale()[0]; p = m @ Vector((0, 1.5, .5)); lamp(*p, '#ffb050', 14 * k * k, .2 * k)
def tower(m, w=.72):
    for r_ in range(9):
        n = 12
        for i in range(n): a = (i + (r_ % 2) * .5) / n * tau; B(m, math.sin(a) * w * .86, .11 + r_ * .22, math.cos(a) * w * .86, tau * w * .86 / n * .97, .205, .26, 'nstone', .03, ry=a, wob=.015)
    L(m, 0, 0, 0, [(w * .8, 0), (w * .8, 1.98)], 'nstone', 20); [B(m, math.sin(a) * w, 2.06, math.cos(a) * w, .36, .2, .34, 'nstone', .03, ry=a) for a in [i / 12 * tau for i in range(12)]]; [B(m, math.sin(a) * w, 2.28, math.cos(a) * w, .28, .28, .28, 'nstone', .03, ry=a) for a in [i / 6 * tau + .26 for i in range(6)]]
    B(m, -.12, 1.32, w * .97, .3, .42, .08, 'glass', .02); L(m, -.12, 1.53, w * .93, [(.15, 0), (.15, .08), (0, .08)], 'glass', 16, rx=tau / 4); T(m, [(-.31, 1.08, w * 1.0), (-.31, 1.53, w * 1.0)] + [(-.12 - math.cos(a) * .19, 1.53 + math.sin(a) * .19, w * 1.0) for a in np.linspace(.2, math.pi - .2, 7)] + [(.07, 1.53, w * 1.0), (.07, 1.08, w * 1.0)], .045, 'moon', 6); T(m, [(-.12, 1.1, w * 1.04), (-.12, 1.66, w * 1.04)], .015, 'dark', 4); T(m, [(-.27, 1.36, w * 1.04), (.03, 1.36, w * 1.04)], .015, 'dark', 4)
    for x, h in ((.78, .95), (1.05, .6)): [B(m, x, .11 + j * .22, .1, .36, .205, .5, 'nstone', .03, wob=.02) for j in range(int(h / .22) + 1)]
    plate(m @ M(.52, .62, .74), [(-.19, .36), (.19, .36), (.19, -.26), (0, -.42), (-.19, -.26)], .04, 'purple', GR[0], .01); B(m, .52, 1.0, .74, .5, .06, .06, 'brass', .02); plate(m @ M(.52, .66, .78), [(x * .13, y * .13) for x, y in star()], .03, 'gold', GR[0], 0); ivy(m, [(-.7, .1, .45), (-.6, .7, .55), (-.68, 1.4, .45), (-.5, 1.9, .6)]); ivy(m, [(.2, 1.9, .75), (.3, 1.6, .75)]); rocks(m, 2, 'nstone', 5, .8, .12); k = m.to_scale()[0]; p = m @ Vector((-.12, 1.35, w + .5)); lamp(*p, '#ffb050', 9 * k * k, .2 * k)
def pot(m):
    [B(m, x, .08, z, .4, .18, .3, 'nstone', .05, ry=U(-.4, .4), wob=.03) for x, z in ((-.5, .2), (.5, .2), (0, .45), (-.3, -.3), (.3, -.3))]; L(m, 0, .16, 0, [(.35, 0), (.72, .22), (.8, .55), (.66, .9), (.58, .98), (.72, 1.06), (.74, 1.14), (.6, 1.12), (.56, 1.0)], 'roof2', 36, cap=False); L(m, 0, 1.2, 0, [(.62, 0), (.5, .05), (0, .07)], 'acid', 28); [S(m, x, 1.3 + s * .3, z, s, s, s, 'acid') for x, z, s in ((-.25, .1, .14), (.2, .2, .17), (.05, -.1, .1))]; S(m, .08, 1.85, 0, .11, .11, .11, 'acid'); S(m, -.3, 1.68, .1, .07, .07, .07, 'acid')
    [T(m, [(x, 1.26, .64), (x * 1.08, 1.26 - l * .5, .73), (x * 1.1, 1.26 - l, .74)], .065, 'acid', 8) for x, l in ((-.2, .32), (-.05, .5), (.16, .26))]; [ring(m, q * .82, .75, .12, .15, .045, 'brass', tau / 4, 16, ry=q * .5) for q in (-1, 1)]
    P = [(0, .12), (.05, .06), (.16, .13), (.32, .1), (.26, -.02), (.18, -.0), (.1, -.09), (0, -.13)]; plate(m @ M(.12, .55, .8, .1), P + [(-x, y) for x, y in P[-2:0:-1]], .05, 'orange', GR[0], .01); k = m.to_scale()[0]; p = m @ Vector((0, 1.9, .5)); lamp(*p, '#a4ff4a', 14 * k * k, .3 * k); tuft(m, .85, .3, .35)
    L(m, -.8, 0, .4, [(.07, 0), (.06, .25)], 'cream', 10); L(m, -.8, .22, .4, [(.24, 0), (.2, .1), (.1, .17), (0, .19)], 'purple', 16)
def bat(m):
    P = [(0, 1.62), (.08, 1.56), (.14, 1.72), (.24, 1.5), (.5, 1.62), (.98, 1.5), (.9, 1.2), (.78, .98), (.62, 1.08), (.45, .88), (.26, .98), (.0, .78)]; Q = P + [(-x, y) for x, y in P[-2:0:-1]]; plate(m @ M(0, 0, 0), Q, .14, 'wood', GR[0], .03); plate(m @ M(0, .165, .06), [(x * .86, y * .86) for x, y in Q], .06, 'wood2', GR[0], .01); B(m, 0, .5, -.06, .2, 1.1, .16, 'wood', .03); [B(m, 0, y, .075, 1.25, .015, .02, 'dark', 0) for y in ()]; [S(m, x, 1.36, .12, .035, .035, .03, 'iron', sub=1) for x in (-.65, .65)]; rocks(m, 1.1, 'nstone', 5, .15, .15); [lf(m, .5, .12, .4, a, .4, .13, 'fall') for a in (.2, 1, 2.0)]; ivy(m, [(-.1, .1, .1), (0, .5, .1), (-.75, 1.5, .1)], s=.09)

# ---------------------------------------------------------------- harbour, space, volcano (PAINT)
def bucket(m, col='#ff8016', s=1, spill=1):
    m = m @ M(s=s); kit.mat(col, col, col, rough=.2, spec=.7) if col not in kit.MATS else 0; L(m, 0, 0, 0, [(.36, 0), (.38, .04), (.46, .8), (.49, .84), (.46, .88), (.43, .84), (.42, .78)], 'moon', 26, cap=False); L(m, 0, .76, 0, [(.44, 0), (.3, .02), (0, .03)], col, 26); ring(m, 0, .86, 0, .47, .03, 'iron', n=26); T(m, [(math.cos(a) * .5, .75 - math.sin(a) * .42 + .0, .1 + math.sin(a) * .36) for a in np.linspace(0, math.pi, 12)], .02, 'iron', 5)
    if spill: [T(m, [(math.sin(a) * .46, .86, math.cos(a) * .46), (math.sin(a) * .47, .84 - l, math.cos(a) * .47)], .07, col, 8) for a, l in ((-.7, .3), (-.35, .55), (0, .36), (.3, .22), (.62, .45))]; [S(m, math.sin(a) * .47, .84 - l, math.cos(a) * .47, .08, .1, .06, col) for a, l in ((-.7, .3), (-.35, .55), (0, .36), (.3, .22), (.62, .45))]
def tyre(m, r=.4, t=.15): ring(m, 0, t, 0, r - t, t, 'dark', n=28, k=12)
def coil(m, r=.35): [ring(m, 0, .06 + i * .08, 0, r - i * .03, .05, 'rope', n=22, k=7) for i in range(3)]
def lamppost(m, h=2.2, mt='iron', light=60):
    L(m, 0, 0, 0, [(.2, 0), (.2, .1), (.1, .2), (.06, .3), (.05, h)], mt, 12); T(m, curve([(0, h - .05, 0), (.1, h + .2, .05), (.4, h + .22, .1), (.52, h, .12)]), .045, mt, 8); lantern(m, .52, h - .62, .12, 1.05, light, mt)
def buoy(m):
    L(m, 0, 0, 0, [(.5, 0), (.62, .15), (.6, .4), (.36, .62), (.2, .7), (.16, 1.2), (0, 1.22)], 'orange', 24); [ring(m, 0, y, 0, r, .05, 'white', n=24) for y, r in ((.2, .61), (.66, .27))]; T(m, [(0, 1.2, 0), (0, 1.7, 0)], .03, 'iron'); sheet(m, [[(0, 1.7, 0), (0, 1.38, 0)], [(.25, 1.66, .05), (.25, 1.4, .05)], [(.5, 1.54, 0), (.5, 1.52, 0)]], 'red', .02); lantern(m, 0, 1.05, .0, .4, 0)
def dock(m, w, d, y=.1, legs=1):
    n = round(w / .42)
    for i in range(n): B(m, -w / 2 + (i + .5) * w / n, y, U(-.06, .06), w / n - .04, .14, d + U(-.2, .1), ('plank', 'wood3', 'plank')[i % 3], .03)
    for z in (-d * .36, d * .36): B(m, 0, y - .16, z, w, .16, .2, 'wood2')
    for x in (-w / 2 + .15, w / 2 - .15):
        for z in (-d / 2 + .15, d / 2 - .15): L(m, x, y - 1.3, z, [(.16, 0), (.16, 1.65), (.12, 1.7), (0, 1.7)], 'wood2', 12); ring(m, x, y + .16, z, .165, .035, 'rope', n=14, k=5)
def hexes(m, r=.55, n=9, w=1.6, mt='basalt', hmax=1.4):
    q = [(i, j) for i in range(-3, 4) for j in range(-3, 4)]; q = sorted(((r * 1.73 * (i + j / 2), r * 1.5 * j) for i, j in q), key=lambda p: p[0] ** 2 + p[1] ** 2)[:n]
    for x, z in q: h = max(.12, hmax * (1 - math.hypot(x, z) / (w * 1.6)) * U(.6, 1.15)); L(m, x, -.6, z, [(r * .97, 0), (r * .97, h + .52), (r * .88, h + .6), (0, h + .6)], mt, 6, ry=0)
def planet(m, x, y, z, r, a, b, rings=0, bands=1):
    k = kit.N(mt := bpy.data.materials.new('planet')) if 0 else None; n = f'pl{a}{b}'; kit.MATS.get(n) or mat(n, a, b, 'stone', scale=.22, rough=.8, glow=.12); S(m, x, y, z, r, r, r, n, sub=5, rz=.3)
    if rings: q = m @ M(x, y, z, .35, 0, -.32); [ring(q, 0, 0, 0, r * k_, r * w, mt_, n=72, k=4) for k_, w, mt_ in ((1.42, .05, 'cream'), (1.6, .07, 'orange'), (1.78, .04, 'rose'))]
def rocket(m):
    L(m, 0, .35, 0, [(.3, 0), (.42, .3), (.44, .8), (.34, 1.3), (.15, 1.65), (0, 1.8)], 'white', 28); L(m, 0, 1.6, 0, [(.365, -.02), (.2, .33), (.1, .5), (0, .58)], 'red', 28); L(m, 0, .2, 0, [(.26, 0), (.2, .16)], 'iron', 20); ring(m, 0, .7, 0, .435, .04, 'red', n=28); L(m, 0, 1.15, .36, [(.17, 0), (.18, .06), (.13, .07), (0, .08)], 'sky', 20, rx=tau / 4); ring(m, 0, 1.15, .42, .17, .04, 'brass', tau / 4, 20); [plate(m @ M(0, .3, 0, 0, a), [(.34, .5), (.8, .1), (.8, -.28), (.32, .05)], .09, 'red', GR[0], .03) for a in (0, math.pi, -math.pi / 2)]; fire(m @ M(0, .2, 0, math.pi), 0, 0, 0, .4, 0)
def satellite(m):
    B(m, 0, 0, 0, .6, .6, .6, 'brass', .06); [(B(m, q * 1.05, 0, 0, 1.2, .62, .05, 'blue', .02), [B(m, q * 1.05 + x, 0, .03, .03, .62, .03, 'moon', 0) for x in (-.36, 0, .36)], B(m, q * 1.05, 0, .03, 1.2, .03, .03, 'moon', 0)) for q in (-1, 1)]; L(m, 0, .32, 0, [(.05, 0), (.05, .2), (.4, .42), (.42, .46), (.1, .28), (0, .28)], 'white', 24); T(m, [(0, .5, 0), (0, .95, 0)], .025, 'iron'); S(m, 0, .97, 0, .06, .06, .06, 'red')
def volcano(m, s=1):
    m = m @ M(s=s); L(m, 0, -.2, 0, [(1.7, 0), (1.3, .5), (.8, 1.2), (.52, 1.75), (.46, 1.82), (.36, 1.72), (0, 1.62)], 'basalt', 26, f=lambda a, h: 1 + .07 * math.sin(a * 5 + h * 2) + .05 * math.sin(a * 11)); L(m, 0, 1.46, 0, [(.42, 0), (0, .06)], 'flame2', 18)
    for a, l in ((-.5, 1.0), (.35, 1.5), (1.5, .8), (-1.6, 1.2)): T(m, curve([(math.sin(a) * .4, 1.62, math.cos(a) * .4), (math.sin(a) * .62, 1.42, math.cos(a) * .62), (math.sin(a + .12) * (.62 + l * .3), 1.42 - l * .5, math.cos(a + .12) * (.62 + l * .32)), (math.sin(a) * (.62 + l * .7), 1.42 - l * .95, math.cos(a) * (.66 + l * .7))]), .12, 'flame', 8)

def size(fn, *a, **k):
    """how big a prop is: width, height, left edge"""
    keep, GR[0] = GR[0], 'probe'; st = R.getstate(); n0 = len(bpy.data.lights); fn(M(), *a, **k); lo = Vector((1e9,) * 3); hi = -lo
    for o in kit.PARTS.pop('probe'):
        for v in o.data.vertices: lo = Vector(map(min, lo, v.co)); hi = Vector(map(max, hi, v.co))
        bpy.data.objects.remove(o)
    for l in list(bpy.data.lights)[n0:]: bpy.data.lights.remove(l)
    GR[0] = keep; R.setstate(st); return hi.x - lo.x, hi.z, (hi.x + lo.x) / 2
SIZE = {}
def fit(fn, x, y, z, w, h, flip=False, ry=0):
    """stands at (x, y) and fills w times h as well as it can without being stretched much"""
    a, b, c = SIZE.get(fn.__name__) or SIZE.setdefault(fn.__name__, size(fn)); sx, sy = w / a, h / b; k = math.sqrt(sx * sy); sx, sy = min(max(sx, k * .93), k * 1.07), min(max(sy, k * .93), k * 1.07); fn(M(x - c * sx * (-1 if flip else 1), y, z, 0, ry, 0, (-sx if flip else sx, sy, k)))
