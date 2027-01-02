"""ZERA! SNOW, BRIDGE and PAINT: the things and animals of the event rounds as real models, painted into the corners of the meshes.
    python things.py out_dir [snow bridge paint rock ortak] [view]      # writes a/<hash>.bin and the THINGS line of <game>.html (ortak = the powers and things TICK and DISCO share, written to lib/zextra.js); view = a picture of them all instead
lib/zthings.js draws them. Every model stands with its foot at y = 0 (or turns around its origin where a comment says so) and looks toward +z."""
import sys, os, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import re, kit; from kit import *
OUT = sys.argv[1]; WANT = [a for a in sys.argv[2:] if a != 'view'] or ['snow', 'bridge', 'paint']; SEE = 'view' in sys.argv; os.makedirs(OUT, exist_ok=True); tau = math.tau; g = ''; KEEP = {}
def P_(n, a, b=None, kind='plain', e=0, gl=.35, p=0, **k):
    """e = shines by itself, gl = gloss, p = takes the colour the game asks for (paint it white)"""
    m = mat(n, a, b or a, kind, **k); m['e'] = e; m['gl'] = gl; m['p'] = p; return m
def pots():
    for n, a, b, k in (('gold', '#ffcf3a', '#f5a81e', .9), ('gold2', '#ffe27a', '#ffcf4a', .8), ('steel', '#c3cde8', '#93a0c6', .8), ('dark', '#3a3f5e', '#292d48', .5), ('white', '#ffffff', '#eef1fa', .35), ('red', '#ff4356', '#dc2440', .7), ('blue', '#36a4ff', '#1f7be6', .7), ('sky', '#7fdcff', '#4fc0f6', .6), ('teal', '#1fc4b2', '#0f968e', .5), ('pink', '#ff5cb4', '#e83c98', .7), ('purple', '#9a56f0', '#7436d0', .55), ('orange', '#ff9a30', '#f07a18', .55), ('green', '#5cc83e', '#36a034', .5), ('green2', '#3ea838', '#24803a', .45), ('lime', '#b8ec5a', '#8fd23c', .4), ('yellow', '#ffd83a', '#ffc21e', .5), ('black', '#1c1a2c', '#12101e', .95), ('cream', '#fff0c8', '#f4d99c', .4), ('skin', '#f6b98a', '#e79c6c', .3), ('fur', '#8a5230', '#6a3a20', .15), ('blush', '#ff9ab8', '#ff86aa', .3)): P_(n, a, b, gl=k)
    P_('wood', '#c98a48', '#8a5426', 'wood', gl=.2); P_('snow', '#ffffff', '#dbe8ff', 'snow', gl=.15); P_('stone', '#8f86b4', '#6a6090', 'stone', gl=.2); P_('rub', '#3b3a48', '#2a2936', gl=.35); P_('cloth', '#e8304a', '#c01c38', 'cloth', gl=.15)
    P_('gemc', '#35d6ff', '#1e9df0', e=.28, gl=1); P_('gemp', '#ff5cc0', '#e03aa0', e=.25, gl=1); P_('gemy', '#ffe04a', '#ffb81e', e=.25, gl=1); P_('gemcd', '#1c86e8', '#1262c4', e=.2, gl=1); P_('gempd', '#d82a92', '#b01a78', e=.2, gl=1); P_('gemyd', '#f59a12', '#dc7c08', e=.2, gl=1); P_('gemcl', '#c4f6ff', e=.7, gl=1); P_('gempl', '#ffc4e8', e=.7, gl=1); P_('gemyl', '#fff6c0', e=.7, gl=1); P_('tintl', '#ffffff', p=.35, e=.8, gl=1); P_('hot', '#ff8a1e', '#ff5a10', e=.9); P_('hot2', '#fff07a', '#ffd23c', e=1); P_('ice', '#8fdcff', '#3fb0f2', gl=1, e=.25); P_('ice2', '#ffffff', '#dff6ff', gl=.8, e=.35); P_('glow', '#ffffff', e=1); P_('basalt', '#54414e', '#38293a', 'stone', gl=.2)
    P_('tint', '#ffffff', '#f2f2f2', p=1, gl=.75); P_('tint2', '#c4c4c4', '#b0b0b0', p=1, gl=.5); P_('tintm', '#ffffff', '#ffffff', p=1, gl=.12); P_('tintg', '#ffffff', p=1, e=1)
S = lambda x, y, z, a, b, c, m, rx=0, ry=0, rz=0, sub=3, at=None: ball((at or Matrix()) @ M(x, y, z, rx, ry, rz, (a, b, c)), m, g, sub)
L = lambda prof, m, n=24, at=None, **k: lathe(at or Matrix(), prof, m, n, g, **k)
T = lambda pts, r, m, n=8, at=None, **k: tube([(at or Matrix()) @ Vector(p) for p in pts], r, m, g, n, **k)
X = lambda x, y, z, a, b, c, m, r=.04, rx=0, ry=0, rz=0, seg=2, at=None: box((at or Matrix()) @ M(x, y, z, rx, ry, rz), (a, b, c), m, r, g, seg)
ring = lambda m, r, t, mt, n=24, k=7: tube([m @ Vector((math.sin(i / n * tau) * r, 0, math.cos(i / n * tau) * r)) for i in range(n)], t, mt, g, k, closed=True)
Pl = lambda m, pts, d, mt, r=.03: plate(m, pts, d, mt, g, r)
def gem_star(m, r, d, mt, k=.46):
    """a puffy star: five ridges run to a raised middle on both sides"""
    bm = bmesh.new(); O = [bm.verts.new((math.sin(i / 10 * tau) * r * (k if i % 2 else 1), math.cos(i / 10 * tau) * r * (k if i % 2 else 1), 0)) for i in range(10)]; F = bm.verts.new((0, 0, d)); B = bm.verts.new((0, 0, -d)); [bm.faces.new((O[(i + 1) % 10], O[i], F)) for i in range(10)]; [bm.faces.new((O[i], O[(i + 1) % 10], B)) for i in range(10)]
    bmesh.ops.bevel(bm, geom=[e for e in bm.edges if e.calc_face_angle(0) > .9], offset=r * .07, segments=2, affect='EDGES'); bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); return put(bm, m, mt, g, sharp=.35)
def cut(m, k, a, b, c):
    """a cut stone: facets of two shades, so it sparkles while it turns, and a bright table on top"""
    ang = lambda i: i / 8 * tau; tb = [(math.sin(ang(i)) * .5 * k, .62 * k, math.cos(ang(i)) * .5 * k) for i in range(8)]; gd = [(math.sin(ang(i + .5)) * .9 * k, .24 * k, math.cos(ang(i + .5)) * .9 * k) for i in range(8)]; low = (0, -.95 * k, 0); N = range(8)
    A = [(tb[i], tb[(i + 1) % 8], gd[i]) for i in N] + [(gd[i], gd[(i + 1) % 8], low) for i in N[::2]]; B = [(gd[i - 1], gd[i], tb[i]) for i in N] + [(gd[i], gd[(i + 1) % 8], low) for i in N[1::2]]
    for F, mt in ((A, a), (B, b), ([tb], c)):
        bm = bmesh.new(); [bm.faces.new([bm.verts.new(v) for v in f]) for f in F]; bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-4); bm.normal_update()
        for f in bm.faces[:]:
            if f.normal.dot(f.calc_center_median() - Vector((0, .1 * k, 0))) < 0: f.normal_flip()
        put(bm, m, mt, g, sharp=.01)
def made(name, tris):
    """the parts drawn so far become one model of at most so many triangles"""
    o = join(g); o.name = name; n = sum(len(p.vertices) - 2 for p in o.data.polygons)
    if n > tris: kit.thin(o, tris)
    KEEP[name] = o; return o
def eye(x, y, z, r, at=None, look=(0, 0), white=1):
    if white: S(x, y, z + r * .2, r, r * 1.15, r * .7, 'white', sub=2, at=at)
    S(x + look[0] * r, y + look[1] * r, z + r * .7, r * .58, r * .7, r * .4, 'black', sub=2, at=at); S(x + look[0] * r - r * .2, y + look[1] * r + r * .3, z + r * 1.06, r * .18, r * .18, r * .1, 'glow', sub=1, at=at)
def smile(x, y, z, w, d, t, mt, at=None, bend=.0): T([(x + math.sin(a) * w, y - math.cos(a) * d + d, z - abs(a) ** 2 * bend) for a in np.linspace(-1.25, 1.25, 7)], t, mt, 5, at)

# ------------------------------------------------------------ what more than one game uses: the powers
def shoe():
    U = [(-.52, 0), (-.5, -.16), (.5, -.16), (.6, -.06), (.62, .1), (.45, .22), (.12, .34), (.02, .74), (-.44, .74), (-.5, .3)]; Pl(M(.02, .3, 0), U, .42, 'orange', .1); Pl(M(.02, .13, 0), [(-.56, -.08), (.6, -.08), (.68, .02), (.62, .08), (-.56, .08)], .5, 'cream', .04); S(.44, .33, 0, .22, .17, .235, 'cream'); ring(M(-.19, 1.05, 0, 0, 0, -.02, (1, 1, .82)), .24, .07, 'red', 18, 7); X(-.17, .72, 0, .52, .16, .47, 'red', .05); gem_star(M(.06, .72, .25), .1, .05, 'gold')
    for i in range(3): T([(.13 + i * .11, .62 - i * .09, z) for z in (-.17, 0, .17)], .032, 'white', 6)
    for q in (-1, 1):
        for i, (a, l) in enumerate(((2.0, .72), (2.3, .6), (2.62, .44))): S(-.34 + math.cos(a) * l * .5, .62 - i * .11 + math.sin(a) * l * .5, q * (.27 + i * .015), l * .55, .1, .045, 'white', rz=a, ry=0)
def shield():
    O = [(0, .98), (.2, .88), (.62, .8), (.68, .72), (.66, .3), (.5, -.2), (0, -.62)]; O += [(-x, y) for x, y in O[1:-1][::-1]]; k = M(0, .62, 0); Pl(k, O, .2, 'gold', .06); Pl(k @ M(0, .02, .1, s=(.79, .79, 1)), O, .1, 'teal', .03); gem_star(k @ M(0, .2, .17), .4, .13, 'gold2', .3); [S(x, y, .11, .055, .055, .04, 'gold2', sub=1, at=k) for x, y in ((-.55, .7), (.55, .7), (0, .87), (-.5, .05), (.5, .05), (0, -.48))]; Pl(k @ M(0, .02, -.1, s=(.79, .79, 1)), O, .06, 'teal', .02)
def gear():
    n = 8; O = [(math.cos((i + d) / n * tau) * r, math.sin((i + d) / n * tau) * r) for i in range(n) for d, r in ((-.24, .66), (-.17, .84), (.17, .84), (.24, .66))]; k = M(0, .84, 0); Pl(k, O, .24, 'gold', .04); [L([(.5, 0), (.5, .05), (0, .05)], 'dark', 28, k @ M(0, 0, q * .115, q * tau / 4), cap=False) for q in (-1, 1)]
    B = [(.16, .58), (-.34, -.08), (-.05, -.08), (-.2, -.6), (.36, .14), (.06, .14), (.3, .58)]; [Pl(k @ M(0, 0, q * .2), B, .16, 'gold2', .04) for q in (-1, 1)]; [S(math.cos(i / 8 * tau) * .59, math.sin(i / 8 * tau) * .59, .13, .05, .05, .035, 'cream', sub=1, at=k) for i in range(8)]
def crown():
    n = 60; H = lambda i: .62 + .5 * abs(((i / n * 5) % 1) - .5) * 2; bm = bmesh.new(); f = [[bm.verts.new((math.sin(i / n * tau) * r * (1 + .16 * (y(i) - .3)), y(i), math.cos(i / n * tau) * r * (1 + .16 * (y(i) - .3)))) for i in range(n)] for r, y in ((.66, lambda i: .1), (.66, lambda i: H(i)), (.58, lambda i: H(i) - .02), (.58, lambda i: .1))]
    [bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i])) for a, b in zip(f, f[1:] + f[:1]) for i in range(n)]; bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); put(bm, Matrix(), 'gold', g, sharp=.8)
    ring(M(0, .1, 0), .66, .085, 'gold2', 30, 8); L([(.675, .17), (.69, .3), (.68, .34)], 'sky', 30, cap=False); ring(M(0, .38, 0), .69, .035, 'gold2', 30, 6); S(0, .42, 0, .56, .38, .56, 'cloth')
    for i in range(5):
        a = i / 5 * tau; d = lambda r: (math.sin(a) * r, math.cos(a) * r); x, z = d(.79); S(x, 1.22, z, .12, .12, .12, 'white'); b = a + tau / 10; S(math.sin(b) * .72, .6, math.cos(b) * .72, .09, .14, .07, 'pink', ry=b, sub=2); S(math.sin(a) * .73, .25, math.cos(a) * .73, .07, .07, .05, 'pink', ry=a, sub=1)
def ball_snow(): ball(Matrix(), 'snow', g, 4, .085); [S(math.cos(i * 2.4) * math.sqrt(1 - v * v) * .84, v * .84, math.sin(i * 2.4) * math.sqrt(1 - v * v) * .84, .26, .26, .26, 'snow', sub=2) for i, v in ((i, 1 - (i + .5) / 6) for i in range(12))]     # turns around its middle

def bubble(): S(0, 0, 0, 1, 1, 1, 'tint', sub=4); made(g, 900)      # turns around its middle

def balloon_():
    global g
    g = 'ballo'
    for j in range(12):
        bm = bmesh.new(); A = np.linspace(j / 12 * tau, (j + 1) / 12 * tau, 4); P = [(.2, .7), (.46, 1.0), (.84, 1.5), (.95, 1.95), (.84, 2.36), (.55, 2.66), (.02, 2.8)]; v = [[bm.verts.new((math.sin(a) * r * (1 + .05 * math.sin(k / 3 * math.pi)), y, math.cos(a) * r * (1 + .05 * math.sin(k / 3 * math.pi)))) for r, y in P] for k, a in enumerate(A)]; [bm.faces.new((p[i], q[i], q[i + 1], p[i + 1])) for p, q in zip(v, v[1:]) for i in range(len(P) - 1)]; put(bm, Matrix(), 'white' if j % 2 else 'tint', g, sharp=2)
    ring(M(0, 1.72, 0), .95, .07, 'gold', 24, 6); L([(.22, .62), (.24, .74)], 'gold', 14); X(0, .2, 0, .42, .36, .42, 'wood', .06); ring(M(0, .38, 0, 0, tau / 8, 0), .27, .05, 'gold', 4, 6); [T([(x * .19, .38, z * .19), (x * .17, .68, z * .17)], .015, 'dark', 4) for x in (-1, 1) for z in (-1, 1)]; made(g, 1500)
def wild_():
    """who lives in the distance of the SNOW places: whale, its tail, seal, ice floe, yeti and its waving arm (turns around the shoulder)"""
    global g
    for n, a, b in (('wblue', '#3f86e8', '#2a62c8'), ('wbelly', '#e8f4ff', '#bcd8f6'), ('seal', '#97a3bb', '#74819c'), ('sealb', '#dbe2ee', '#c0cbdc'), ('skin', '#5fb8ff', '#3f94f0'), ('horn', '#ffb04a', '#d97f24'), ('blush', '#ff9ad0', None), ('mouth', '#4a1f58', None)): P_(n, a, b, gl=.4)
    P_('fur', '#f4f8ff', '#c3d2fa', 'snow', gl=.05)
    from scipy.interpolate import PchipInterpolator as I
    g = 'whale'; u = np.linspace(0, 1, 34); rr = lambda t: float(np.interp(t, [0, .01, .03, .06, .1, .16, .23, .32, .42, .52, .62, .72, .82, .9, 1], [.02, .26, .46, .65, .83, .98, 1.08, 1.13, 1.1, 1.0, .84, .63, .4, .24, .12])); p = lambda t: (-2.3 + t * 4.3, .1 - .1 * math.sin(t * 3) + max(0, t - .6) ** 2 * 5.2, 0); T([p(t) for t in u], 1, 'wblue', 28, taper=rr)
    T([(p(t)[0] - .05, p(t)[1] - .24 - .02 * math.sin(t * 9), 0) for t in np.linspace(.004, .62, 24)], 1, 'wbelly', 20, taper=lambda t: rr(t * .62) * (.93 if t < .75 else .93 - (t - .75) * 2.2)); t = p(1)
    for q in (-1, 1): S(-1.42, .24, q * .98, .13, .15, .1, 'black', sub=2); S(-1.45, .29, q * 1.07, .045, .045, .045, 'glow', sub=1); S(-1.08, 0, q * 1.03, .17, .1, .05, 'blush', sub=2); S(-.1, -.62, q * .95, .62, .12, .32, 'wblue', q * .5, 0, -.7); S(t[0] + .28, t[1] + .26, q * .34, .62, .1, .3, 'wblue', 0, q * .7, .75)
    made(g, 1600)
    g = 'tail'; T([(0, y, 0) for y in np.linspace(-1.4, .78, 10)], 1, 'wblue', 18, taper=lambda t: .36 - .16 * math.sin(t * math.pi / 2)); S(0, .72, 0, .22, .24, .15, 'wblue')
    for q in (-1, 1):
        bm = bmesh.new(); rows = []
        for i in range(11): t = i / 10; c = Vector((q * t * 1.62, .45 + .62 * math.sin(t * 1.9) - .1 * t, -.1 * t)); w = .5 * (1 - t) ** .55 * (1 - .15 * t) + .02; rows.append([bm.verts.new(c + Vector((q * math.cos(a) * .1 * w, math.sin(a) * w, math.cos(a) * .13 * (1 - t * .75)))) for a in np.arange(12) / 12 * tau])
        [bm.faces.new((a[j], a[(j + 1) % 12], b[(j + 1) % 12], b[j])) for a, b in zip(rows, rows[1:]) for j in range(12)]; bm.faces.new(rows[-1]); bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); put(bm, Matrix(), 'wblue', g, sharp=3)
    made(g, 600)
    g = 'seal'; X_ = I(range(7), np.array([(-1.75, .16), (-1.3, .24), (-.7, .42), (0, .6), (.52, .95), (.78, 1.4), (.92, 1.78)])); T([(*X_(t), 0) for t in np.linspace(0, 6, 20)], 1, 'seal', 18, taper=lambda t: float(np.interp(t, [0, .15, .45, .65, .85, 1], [.1, .24, .52, .56, .4, .36]))); T([(X_(t)[0] + .13, X_(t)[1] - .07, .06) for t in np.linspace(2.6, 5.4, 10)], 1, 'sealb', 16, taper=lambda t: .2 + .33 * math.sin(.35 + t * 2.3)); S(1.0, 1.92, 0, .44, .42, .43, 'seal'); f = M(1.0, 1.92, 0, 0, .75)
    S(0, -.03, .47, .075, .055, .06, 'black', sub=2, at=f)
    for q in (-1, 1): S(q * .1, -.12, .38, .15, .12, .12, 'sealb', sub=2, at=f); S(q * .2, .08, .355, .075, .09, .055, 'black', sub=2, at=f); S(q * .18 - .015, .12, .405, .024, .024, .024, 'glow', sub=1, at=f); S(-1.95, .2, q * .2, .4, .08, .18, 'seal', 0, q * .5, .2, sub=2)
    S(.5, .24, .52, .5, .1, .24, 'seal', .3, .5, -.35); S(.7, .22, -.5, .45, .1, .22, 'seal', -.3, -.4, -.2); h = M(.95, 2.24, 0, -.1, 0, -.2); L([(.36, 0), (.33, .18), (.2, .48), (.05, .66), (0, .68)], 'red', 20, h); ring(h @ M(0, .02, 0), .36, .085, 'white', 18, 7); S(.1, .74, 0, .12, .12, .12, 'white', sub=2, at=h); made(g, 1500)
    g = 'floe'; O = [(math.cos(a) * 2.45 * (1 + .1 * math.sin(a * 3 + 1)), math.sin(a) * 1.5 * (1 + .1 * math.cos(a * 2))) for a in np.arange(9) / 9 * tau]; Pl(M(-.1, -.2, 0, tau / 4), O, .4, 'ice', .07); Pl(M(-.1, .02, 0, tau / 4), [(x * .98, y * .98) for x, y in O], .1, 'snow', .05); made(g, 400)
    def tufts(m, r, n, k0):
        for i in range(n): v = 1 - 2 * (i + .5) / n; h = math.sqrt(1 - v * v); a = i * 2.39996; d = Vector((math.cos(a) * h, v, math.sin(a) * h)); q = Vector((d.x * r[0], d.y * r[1], d.z * r[2])); z = Vector((d.x, d.y - .9, d.z)).normalized(); k = k0 * kit.R.uniform(.8, 1.2); L([(k * .6, -k * .2), (k * .42, k * .55), (0, k * 1.18)], 'fur', 5, m @ Matrix.Translation(q * .97) @ z.to_track_quat('Y', 'Z').to_matrix().to_4x4(), cap=False, sharp=3)
    g = 'yeti'; S(0, 1.5, 0, 1.0, 1.32, .85, 'fur'); tufts(M(0, 1.5, 0), (1.0, 1.32, .85), 230, .29); S(0, 1.95, .52, .62, .62, .5, 'skin'); S(0, 1.75, .97, .3, .13, .1, 'mouth', sub=2)
    for q in (-1, 1):
        S(q * .25, 2.1, .95, .18, .2, .12, 'white', sub=2); S(q * .23, 2.08, 1.05, .09, .1, .05, 'black', sub=2); S(q * .2, 2.13, 1.095, .032, .032, .032, 'glow', sub=1); L([(.05, 0), (0, .12)], 'white', 6, M(q * .13, 1.86, 1.06, math.pi)); S(q * .42, 1.84, .93, .1, .06, .04, 'blush', 0, q * .5, sub=2)
        T([(q * (.5 + t * .55), 2.62 + t * .42 + t * t * .35, .05) for t in np.linspace(0, 1, 7)], .2, 'horn', 10, taper=lambda t: 1.05 - t * .97); S(q * .42, .1, .28, .4, .17, .5, 'skin', sub=2)
    T([(math.sin(a) * 1.02, 1.17 + .05 * math.cos(a), math.cos(a) * .9 + .02) for a in np.arange(26) / 26 * tau], .16, 'pink', 8, closed=True); k = M(.5, .86, .9, -.12, .3, .15); X(0, 0, 0, .36, .66, .12, 'pink', .05, at=k); X(0, -.1, .02, .38, .12, .12, 'white', .03, at=k); m = M(-.95, 1.3, .15, 0, 0, -.22); S(0, -.35, 0, .27, .6, .27, 'fur', at=m); tufts(m @ M(0, -.33, 0), (.27, .6, .27), 40, .22); S(0, -1.0, .05, .2, .22, .2, 'skin', sub=2, at=m); made(g, 5200)
    g = 'yetiA'; m = M(0, .6, 0); S(0, 0, 0, .27, .72, .27, 'fur', at=m); tufts(m @ M(rz=math.pi), (.26, .7, .26), 54, .2); S(0, .86, .02, .22, .24, .18, 'skin', sub=2, at=m); [S(x, 1.12 - abs(x) * .3, .02, .07, .19, .08, 'skin', 0, 0, -x * .8, sub=2, at=m) for x in (-.15, 0, .15)]; S(.24, .86, .04, .06, .14, .07, 'skin', 0, 0, -.9, sub=2, at=m); made(g, 1100)
# ------------------------------------------------------------ the three games
def snow():
    global g
    g = 'bumpB'; L([(1.0, -.05), (1.02, .06), (.86, .2), (.6, .27)], 'snow', 22, f=lambda a, h: 1 + .06 * math.sin(a * 5), cap=False); L([(.56, .1), (.52, .4), (.6, .62)], 'gold', 20, cap=False); [T([(math.sin(a) * .57, .15, math.cos(a) * .57), (math.sin(a) * .58, .6, math.cos(a) * .58)], .05, 'wood', 6) for a in np.arange(12) / 12 * tau]; made(g, 700)
    g = 'bumpT'; L([(.55, .05), (.92, 0), (1.03, .08), (1.04, .17), (.98, .3), (.8, .47), (.5, .6), (.2, .66), (0, .67)], 'red', 40, cap=False, sharp=1.2); ring(M(0, .1, 0), 1.03, .075, 'white', 36, 8); [S(math.sin(a) * 1.08, .1, math.cos(a) * 1.08, .1, .1, .1, 'gold2', sub=2) for a in np.arange(12) / 12 * tau]; gem_star(M(0, .62, 0, -tau / 4), .52, .15, 'white'); made(g, 1500)
    g = 'crown'; crown(); made(g, 1700)
    g = 'star'; gem_star(M(0, 0, 0), 1, .34, 'gold', .5); [gem_star(M(0, 0, q * .12), .62, .3, 'gold2', .5) for q in (-1, 1)]; made(g, 700)                # turns around its middle
    g = 'buz'; k = M(0, .75, 0)
    for i in range(6):
        q = k @ M(rz=i / 6 * tau); T([(0, 0, 0), (0, .78, 0)], .085, 'ice', 8, q); S(0, .8, 0, .12, .12, .12, 'ice2', sub=2, at=q); [T([(0, y, 0), (e * l, y + l * .75, 0)], .06, 'ice', 6, q) for e in (-1, 1) for y, l in ((.36, .27), (.58, .16))]
    S(0, 0, 0, .2, .2, .16, 'ice2', at=k); made(g, 1300)
    g = 'dev'; ball_snow(); [o.data.transform(TO @ M(0, .74, 0, s=.72) @ TO.inverted()) for o in PARTS[g]]; [Pl(M(0, .78, q * .8), [(0, .46), (.4, .02), (.16, .02), (.16, -.4), (-.16, -.4), (-.16, .02), (-.4, .02)], .16, 'blue', .04) for q in (-1, 1)]; made(g, 1500)
    g = 'hiz'; shoe(); made(g, 1500); g = 'kalkan'; shield(); made(g, 1100); g = 'sok'; gear(); made(g, 1300)
    g = 'iceb'; X(0, 1, 0, 2, 2, 2, 'ice', .14, seg=2); [X(x, y, z, a, b, c, 'ice2', .05, rx=r, ry=r * 2) for x, y, z, a, b, c, r in ((.5, 1.2, .3, .9, .1, .06, .5), (-.3, .6, .5, .08, .9, .06, .4), (.1, 1.5, -.3, .7, .06, .5, .3))]; made(g, 300)
    g = 'icec'; L([(.98, 1.9), (1.0, 2.0), (.86, 2.1), (.45, 2.16), (0, 2.18)], 'snow', 20, f=lambda a, h: 1.0 + .08 * math.cos(a * 4) + .05 * math.sin(a * 7), cap=False); [L([(.2 * s, 0), (.13 * s, .3 * s), (0, .55 * s)], 'ice2', 5, M(x, 0, z, 0, x * 3, -x * .3)) for x, z, s in ((-1.1, .9, 1), (1.15, .8, 1.2), (.6, 1.2, .8), (-1.1, -.9, 1), (1.1, -.9, .9))]; made(g, 500)
    g = 'geyC'; L([(.62, 0), (.44, .12), (.34, .3), (.3, .6), (.33, .85), (.42, 1)], 'sky', 22, f=lambda a, h: 1 + .12 * math.sin(a * 5 + h * 5), cap=False); [T([(math.sin(a + h * .9) * (.33 + .25 * max(0, .25 - h)), h, math.cos(a + h * .9) * (.33 + .25 * max(0, .25 - h))) for h in np.linspace(.04, .98, 9)], .055, 'glow', 5) for a in np.arange(5) / 5 * tau]; made(g, 900)
    g = 'geyF'; [S(math.sin(a) * r, y, math.cos(a) * r, s, s * .85, s, 'glow' if i % 3 else 'ice2', sub=2) for i, (a, r, y, s) in enumerate([(i * 1.05, .42, .08, .3) for i in range(6)] + [(i * 1.57 + .4, .22, .34, .3) for i in range(4)] + [(0, 0, .55, .3)])]; made(g, 800)
    g = 'sball'; ball_snow(); made(g, 1100)
    g = 'bub'; bubble()
    g = 'peng'; L([(0, .02), (.42, .03), (.66, .16), (.78, .45), (.77, .8), (.66, 1.12), (.58, 1.3), (.6, 1.5), (.55, 1.74), (.36, 1.95), (.14, 2.03), (0, 2.04)], 'dark', 24, cap=False, sharp=3); S(0, .62, .3, .6, .56, .56, 'white'); [S(q * .2, 1.52, .26, .28, .27, .36, 'white') for q in (-1, 1)]
    for q in (-1, 1): T([(q * .2 + math.cos(a) * .1, 1.53 + math.sin(a) * .1, .6 + .02 * math.sin(a)) for a in np.linspace(.15, math.pi - .15, 7)], .034, 'black', 6); S(q * .31, .07, .5, .24, .1, .34, 'orange', ry=q * .35, sub=2); S(q * .38, 1.38, .49, .08, .055, .03, 'blush', ry=q * .5, sub=1)
    L([(.15, 0), (.13, .08), (.06, .2), (0, .25)], 'orange', 12, M(0, 1.42, .54, tau / 4 + .08)); ring(M(0, 1.17, .02, s=(1.1, 1, 1)), .58, .115, 'cloth', 24, 8); X(.34, .86, .68, .28, .6, .09, 'cloth', .04, -.22, .35, .12); made(g, 1800)
    g = 'pengW'; S(0, -.38, 0, .13, .46, .27, 'dark'); made(g, 160)          # hangs from the shoulder
    balloon_(); wild_()
    g = 'puck'; L([(1.0, .06), (1.06, .14), (1.06, .42), (1.0, .52)], 'dark', 40, cap=False); ring(M(0, .52, 0), .94, .075, 'tint', 40, 7); L([(.9, .5), (.86, .55), (0, .55)], 'blue', 40, cap=False); ring(M(0, .56, 0), .66, .03, 'gold2', 36, 5); [ring(M(0, .28, 0), 1.06, .05, 'tint', 40, 6)]
    for i in range(6): q = M(0, .57, 0, tau / 4) @ M(rz=i / 6 * tau); T([(0, 0, 0), (0, .52, 0)], .05, 'white', 6, q); [T([(0, .3, 0), (e * .16, .44, 0)], .042, 'white', 5, q) for e in (-1, 1)]
    made(g, 1500)
def monkey_():
    global g
    g = 'monk'; S(0, .52, 0, .42, .5, .36, 'fur'); S(0, .5, .15, .3, .36, .26, 'skin'); S(0, 1.32, 0, .5, .46, .44, 'fur'); S(0, 1.22, .22, .38, .3, .27, 'skin'); [S(q * .15, 1.42, .25, .2, .2, .2, 'skin') for q in (-1, 1)]; [T([(q * .16 + math.cos(a) * .085, 1.45 + math.sin(a) * .07, .45) for a in np.linspace(.2, math.pi - .2, 7)], .03, 'black', 6) for q in (-1, 1)]
    S(0, 1.17, .435, .17, .12, .07, 'black'); S(0, 1.115, .465, .1, .05, .05, 'red', sub=2); X(0, 1.255, .47, .2, .05, .05, 'white', .02); S(0, 1.33, .475, .05, .035, .03, 'fur', sub=1)
    for q in (-1, 1): S(q * .52, 1.34, 0, .19, .2, .08, 'fur', ry=q * .3); S(q * .54, 1.34, .05, .13, .14, .06, 'skin', ry=q * .3, sub=2); T([(q * .22, .28, .1), (q * .46, .22, .3), (q * .4, .12, .52)], .13, 'fur', 9); S(q * .4, .14, .62, .16, .2, .1, 'skin'); [S(q * .4 + d, .3, .66, .05, .06, .05, 'skin', sub=1) for d in (-.1, 0, .1)]
    T([(-.3, .82, .1), (-.55, .6, .25), (-.3, .42, .42)], .1, 'fur', 9); S(-.24, .4, .46, .12, .12, .1, 'skin', sub=2); T([(.1, .25, -.3), (.5, .2, -.5), (.78, .45, -.5), (.72, .78, -.45), (.52, .72, -.42)], .06, 'fur', 8); [S(x, y, 0, .09, .15, .08, 'fur', rz=r, sub=2) for x, y, r in ((0, 1.82, 0), (-.1, 1.78, .5), (.1, 1.78, -.5))]; made(g, 2600)
    g = 'monkA'; T([(0, 0, 0), (.26, -.12, .1), (.34, .16, .24)], .1, 'fur', 9); S(.35, .22, .26, .12, .12, .11, 'skin', sub=2); T([(.35, .16, .3), (.35, .42, .33), (.44, .66, .33)], .075, 'cream', 8, taper=lambda u: 1.1 - .5 * u); [S(.35 + math.cos(a) * .13, .3, .3 + math.sin(a) * .13, .15, .035, .08, 'yellow', ry=-a, rz=-.7, sub=2) for a in (0, 2.1, 4.2)]; made(g, 600)          # the arm with the banana turns around the shoulder
def bridge():
    global g
    # the crocodile looks toward +x; its skull turns around z at the back of the jaw (the origin of crocH)
    g = 'crocB'; T([(-.62, -1.3, 0), (-.6, -.6, 0), (-.42, -.08, 0), (-.1, .02, 0)], .52, 'green', 14, taper=lambda u: 1.15 - .28 * u); T([(-.34, -1.25, 0), (-.22, -.6, 0), (.05, -.16, 0)], .4, 'lime', 12, taper=lambda u: 1.05 - .25 * u); S(.62, -.12, 0, .98, .17, .42, 'lime'); S(.62, -.03, 0, .86, .13, .33, 'pink'); S(.5, .04, 0, .6, .07, .2, 'red', sub=2)
    [L([(.065, 0), (0, .2)], 'white', 6, M(.2 + i * .22, .0, q * (.36 - max(0, i - 2) ** 2 * .05), 0, 0, 0)) for i in range(6) for q in (-1, 1)]; [L([(.17, 0), (0, .34)], 'green2', 5, M(-1.1 - .03 * i + (i == 3) * .16, -1.0 + i * .36, 0, 0, 0, 1.1 - i * .28)) for i in range(4)]; made(g, 1700)
    g = 'crocH'; S(.05, .2, 0, .5, .36, .5, 'green'); S(.85, .14, 0, .86, .19, .4, 'green'); S(1.55, .2, 0, .26, .2, .32, 'green'); [S(1.62, .37, q * .15, .09, .07, .08, 'green2', sub=2) for q in (-1, 1)]; [S(1.67, .4, q * .15, .04, .035, .04, 'black', sub=1) for q in (-1, 1)]; S(.75, .0, 0, .85, .06, .33, 'pink')
    for q in (-1, 1): S(.12, .55, q * .27, .25, .27, .22, 'green'); S(.2, .6, q * .36, .18, .2, .15, 'yellow'); S(.27, .61, q * .44, .06, .15, .07, 'black', sub=2); S(.33, .69, q * .46, .03, .04, .03, 'glow', sub=1); T([(-.06, .82, q * .33), (.2, .86, q * .4), (.42, .72, q * .4)], .055, 'green2', 6)
    [L([(.07, 0), (0, .24)], 'white', 6, M(.3 + i * .22, .04, q * (.37 - max(0, i - 4) ** 2 * .06), math.pi)) for i in range(7) for q in (-1, 1)]; [S(.5 + i * .27, .31 - i * .02, q * .12, .09, .05, .07, 'green2', sub=1) for i in range(4) for q in (-1, 1)]; [L([(.15, 0), (0, .28)], 'green2', 5, M(-.16 - i * .22, .52 - i * .14, 0, 0, 0, .5 + i * .35)) for i in range(2)]; made(g, 1900)
    g = 'foam'; [S(math.sin(a) * (1 + .07 * math.sin(a * 5)), 0, math.cos(a) * (1 + .07 * math.cos(a * 4)), .19 + .05 * math.sin(a * 7), .13, .19, 'glow', sub=2) for a in np.arange(18) / 18 * tau]; made(g, 1600)
    monkey_()
    g = 'ham'; k = M(0, 1.5, 0); X(0, 0, 0, 1.25, .78, .78, 'dark', .12, at=k); [X(q * .56, 0, 0, .26, .92, .92, 'gold', .08, at=k) for q in (-1, 1)]; [gem_star(k @ M(0, 0, q * .4), .32, .12, 'gold2') for q in (-1, 1)]; T([(0, -1.5, 0), (0, -.35, 0)], .15, 'purple', 10, k); [ring(k @ M(0, -1.2 + i * .2, 0, .25), .155, .03, 'steel', 12, 5) for i in range(4)]; L([(.2, 0), (.22, .1), (.2, .24)], 'gold', 14, k @ M(0, -1.6, 0)); L([(.24, 0), (.24, .16)], 'gold', 14, k @ M(0, -.56, 0)); made(g, 1300)      # turns around the end of its handle
    g = 'gem'; cut(M(), 1, 'tint', 'tint2', 'tintl'); made(g, 200)
    g = 'rockg'; ball(M(s=(.88, .84, .8)), 'stone', g, 2, .16); [T([(q * .5, .32, .62), (q * .1, .12, .8)], .075, 'dark', 6) for q in (-1, 1)]; [S(q * .28, .02, .7, .14, .14, .1, 'hot2', sub=2) for q in (-1, 1)]; [S(q * .25, .01, .79, .055, .07, .04, 'black', sub=1) for q in (-1, 1)]; T([(math.sin(a) * .28, -.42 + math.cos(a) * .12, .7) for a in np.linspace(-1.2, 1.2, 6)], .05, 'dark', 6); made(g, 700)
    g = 'glove'; S(.12, 0, 0, .62, .56, .46, 'red'); S(-.02, -.2, .32, .36, .2, .2, 'red', rz=.2); S(.2, .28, .1, .46, .32, .4, 'red'); L([(.36, 0), (.4, .06), (.38, .42), (.3, .44)], 'white', 18, M(-.42, -.02, 0, 0, 0, tau / 4)); ring(M(-.62, -.02, 0, 0, 0, tau / 4), .39, .045, 'blue', 18, 6); made(g, 1100)
    # the prizes on the small towers
    g = 'pile'; [L([(.19, 0), (.2, .02), (.2, .06), (.19, .08), (.14, .08), (.13, .065), (0, .065)], 'gold' if i % 3 else 'gold2', 14, M(x, y, z, a, i, b), cap=False) for i, (x, y, z, a, b) in enumerate([(math.sin(i * 1.05) * .36, .0 + j * .085, math.cos(i * 1.05) * .36, .06 * math.sin(i * 5 + j), .06 * math.cos(i * 3 + j)) for i in range(6) for j in range(2 + i % 2)] + [(math.sin(i * 1.57) * .16, .24 + i * .05, math.cos(i * 1.57) * .16, .3, .3 * (i % 2 * 2 - 1)) for i in range(4)] + [(0, .62, .02, tau / 4 - .1, .1), (.62, .02, .3, .1, .1), (-.6, .02, .34, -.1, .2)])]; made(g, 1500)
    g = 'gems'; [cut(M(x, y, z, rx, .2, rz), k, c, c + 'd', c + 'l') for x, y, z, k, c, rx, rz in ((0, .72, 0, .62, 'gemc', .12, 0), (-.52, .3, .16, .34, 'gemp', .2, .5), (.5, .28, .2, .32, 'gemy', .25, -.5))]; made(g, 300)
    g = 'chest'; X(0, .3, 0, 1.25, .56, .82, 'wood', .05); [X(x, .3, 0, .16, .61, .88, 'gold', .03) for x in (-.5, .5)]; [X(0, y, 0, 1.33, .1, .9, 'gold', .03) for y in (.05, .57)]; [X(0, .19 + i * .17, .415, .82, .015, .02, 'dark', .004) for i in range(2)]; X(0, .5, .45, .26, .24, .08, 'gold2', .03); S(0, .49, .5, .045, .06, .03, 'dark', sub=1); X(0, .56, 0, 1.12, .06, .7, 'gold2', .01)
    [L([(.11, -.02), (.11, .02), (0, .02)], 'gold2' if i % 2 else 'gold', 9, M(math.sin(i * 2.4) * .06 * i ** .8, .64 + .02 * (i % 3), math.cos(i * 2.4) * .035 * i ** .8, .5 * math.sin(i), i, .5 * math.cos(i * 2))) for i in range(14)]; [S(x, .7, z, .09, .09, .09, c, sub=1) for x, z, c in ((-.3, .1, 'gemp'), (.2, .15, 'gemc'), (.38, -.1, 'gemy'))]; made(g, 1300)
    g = 'chestL'; n = 9; A = np.linspace(0, math.pi, n); arc = lambda r_, x: [(x, math.sin(a) * r_, .41 - math.cos(a) * r_) for a in A]       # the lid turns around x at its back edge
    bm = bmesh.new(); v = [[bm.verts.new(p) for p in arc(.41, x)] for x in (-.62, .62)]; [bm.faces.new((v[0][i], v[1][i], v[1][i + 1], v[0][i + 1])) for i in range(n - 1)]; [bm.faces.new(q) for q in v]; bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); put(bm, Matrix(), 'wood', g, sharp=.9); [T([(x, y, z) for x, y, z in arc(.43, x)], .075, 'gold', 7) for x in (-.5, .5)]; X(0, .02, .82, 1.33, .1, .1, 'gold', .03); X(0, .05, .87, .24, .2, .07, 'gold2', .03); made(g, 500)
    g = 'mbox'; X(0, .52, 0, .98, .98, .98, 'purple', .09, seg=3); [X(x * .47, .52 + y * .47, 0, .13, .13, 1.0, 'gold', .04) for x in (-1, 1) for y in (-1, 1)]; [X(0, .52 + y * .47, z * .47, 1.0, .13, .13, 'gold', .04) for z in (-1, 1) for y in (-1, 1)]; [X(x * .47, .52, z * .47, .13, 1.0, .13, 'gold', .04) for x in (-1, 1) for z in (-1, 1)]
    for a in range(4): q = M(0, .52, 0, 0, a * tau / 4); T([(-.17, .15, .5), (-.12, .27, .51), (.02, .32, .51), (.16, .24, .51), (.15, .1, .51), (.02, .0, .51), (.0, -.12, .51)], .055, 'gold2', 7, q); S(0, -.27, .5, .065, .065, .05, 'gold2', sub=1, at=q)
    q = M(0, .52, 0, -tau / 4); T([(-.17, .15, .5), (-.12, .27, .51), (.02, .32, .51), (.16, .24, .51), (.15, .1, .51), (.02, .0, .51), (.0, -.12, .51)], .055, 'gold2', 7, q); S(0, -.27, .5, .065, .065, .05, 'gold2', sub=1, at=q)
    made(g, 1500)
    g = 'magn'; A = np.linspace(0, math.pi, 11); T([(-.42, .1, 0), (-.42, .4, 0)] + [(-math.cos(a) * .42, .5 + math.sin(a) * .42, 0) for a in A] + [(.42, .4, 0), (.42, .1, 0)], .17, 'red', 12); [L([(.175, 0), (.18, .02), (.18, .26), (.17, .28)], 'white', 14, M(x, -.12, 0)) for x in (-.42, .42)]; gem_star(M(0, .92, .17), .16, .07, 'gold2'); [Pl(M(x, -.36, 0), [(.02, .16), (-.1, -.02), (0, -.02), (-.04, -.2), (.1, .02), (0, .02)], .05, 'hot2', .008) for x in (-.42, .42)]; made(g, 800)
    balloon_()
    g = 'isle'; L([(0, -1.35), (.16, -1.1), (.5, -.62), (.95, -.2), (1.25, -.02), (1.28, .05)], 'stone', 16, f=lambda a, h: 1 + .1 * math.sin(a * 5 + h * 4), cap=False, sharp=.3); L([(1.3, .0), (1.34, .08), (1.18, .17), (0, .24)], 'green', 24, f=lambda a, h: 1 + .06 * math.sin(a * 5), cap=False); [S(math.sin(a) * 1.28, .0, math.cos(a) * 1.28, .12, .2, .1, 'green2', sub=1) for a in np.arange(16) / 16 * tau]
    L([(.27, .2), (.25, 1.0)], 'cream', 16, M(-.35, 0, 0)); L([(.4, .96), (.36, 1.02), (0, 1.55)], 'red', 16, M(-.35, 0, 0)); X(-.35, .4, .26, .17, .3, .05, 'purple', .03); S(-.35, .78, .25, .07, .07, .04, 'gold2', sub=1); T([(-.35, 1.5, 0), (-.35, 1.8, 0)], .02, 'dark', 5); Pl(M(-.22, 1.72, 0), [(-.12, .08), (.14, 0), (-.12, -.08)], .03, 'gold', .005)
    T([(.55, .2, -.1), (.55, .62, -.1)], .06, 'wood', 7); [S(.55 + x, .85 + y, -.1 + z, r, r, r, 'pink', sub=2) for x, y, z, r in ((0, .1, 0, .3), (-.22, -.06, .05, .2), (.22, -.04, .05, .21))]; T([(.35, .23, .6), (.42, .2, 1.15), (.43, -.1, 1.33), (.43, -.95, 1.36)], .13, 'ice2', 7, taper=lambda u: 1 + .3 * u); [S(x, .26, z, .1, .1, .1, c, sub=1) for x, z, c in ((-.8, .5, 'pink'), (-.05, .7, 'gold2'), (.9, .45, 'pink'))]; made(g, 2200)
    g = 'ship'; S(0, 0, 0, 1.45, .55, .55, 'cream'); [L([(r * .565, x - .13), (r * .575, x), (r * .565, x + .13)], 'pink', 28, M(rz=-tau / 4), cap=False) for x, r in ((-.62, .905), (.62, .905))]; [gem_star(M(0, .03, q * .55), .27, .07, 'white') for q in (-1, 1)]; [Pl(M(-1.3, 0, 0, a), [(.18, .1), (-.42, .62), (-.38, .06)], .05, 'pink', .01) for a in (0, tau / 4, tau / 2, tau * .75)]
    L([(.02, 0), (.26, .05), (.32, .3), (.27, .32)], 'wood', 16, M(.02, -1.05, 0, 0, 0, 0, (1.6, 1, .8))); [S(-.3 + i * .21, -.86, q * .25, .055, .055, .03, 'glow', sub=1) for i in range(4) for q in (-1, 1)]; [T([(x, -.76, z), (x * 1.1, -.45, z)], .015, 'dark', 4) for x in (-.4, .44) for z in (-.16, .16)]; made(g, 1700)
    g = 'lant'; L([(.34, 0), (.42, .3), (.46, .68), (.36, .92), (.14, 1.0), (0, 1.01)], 'tintg', 14, f=lambda a, h: 1 + .05 * math.cos(a * 7), cap=False); ring(M(0, .02, 0), .35, .035, 'gold', 16, 5); L([(.2, .04), (.1, .28), (0, .34)], 'hot2', 8); made(g, 420)
def paint():
    global g
    crown_ = lambda: crown()
    g = 'crown'; crown_(); made(g, 900); g = 'turbo'; shoe(); made(g, 1000); g = 'shield'; shield(); made(g, 800); g = 'shock'; gear(); made(g, 1200)
    RB = ('#ff5a4a', '#ff9a2e', '#ffd83a', '#5fe06a', '#3ad0ff', '#7a7cff', '#c86aff')
    for c in RB + ('#ff4fb0',): P_(c, c, gl=.8)
    g = 'bub'; bubble()
    g = 'flood'; L([(.5, 0), (.6, .06), (.68, .95), (.6, .96)], 'steel', 26, cap=False); [ring(M(0, y, 0), r, .035, 'steel', 26, 6) for y, r in ((.04, .56), (.95, .68), (.3, .615))]; L([(.6, .9), (.4, .97), (0, .99)], '#ff4fb0', 26, cap=False)
    for i, c in enumerate(('#ff4fb0', '#ffd83a', '#3ad0ff', '#ff4fb0', '#7a7cff', '#5fe06a')): a = i / 6 * tau; S(math.sin(a) * .34, .97, math.cos(a) * .34, .26, .07, .26, c, sub=2); l = .35 + .22 * (i % 3); T([(math.sin(a) * r, y, math.cos(a) * r) for r, y in ((.5, .99), (.69, .97), (.72, .8), (.7 - .02 * i, .95 - l))], .11, c, 8, taper=lambda u: .8 + .4 * u); S(math.sin(a) * .7, .94 - l, math.cos(a) * .7, .14, .16, .1, c, ry=a, sub=2)
    made(g, 1300)
    g = 'bomb'; S(0, .72, 0, .66, .68, .66, 'blue', sub=4); L([(.665, .0), (.6, .3), (.4, .55), (.14, .7), (0, .7)], '#ff4fb0', 36, M(0, .74, 0), f=lambda a, h: 1.02, cap=False); [T([(math.sin(a) * .66, .8, math.cos(a) * .66), (math.sin(a) * .675, .74 - l, math.cos(a) * .675)], .13, '#ff4fb0', 8) for a, l in ((i / 8 * tau, (.1, .32, .02, .22)[i % 4]) for i in range(8))]; L([(.12, 0), (.1, .1), (.24, .24), (.2, .28), (0, .2)], '#ff4fb0', 14, M(0, 1.36, 0)); ring(M(0, 1.42, 0), .12, .05, 'gold', 14, 6); S(-.28, 1.02, .52, .12, .16, .06, 'glow', rx=-.5, ry=-.45, rz=-.5, sub=2); made(g, 1100)      # a paint balloon
    g = 'wide'; L([(.3, -.62), (.32, -.56), (.32, .56), (.3, .62), (0, .62)], '#ff4fb0', 24, M(0, 1.05, 0, 0, 0, tau / 4)); [S(-.45 + i * .3, .74 - (i % 2) * .1, .12, .1, .16, .1, '#ff4fb0', sub=2) for i in range(4)]; T([(.66, 1.05, 0), (.84, 1.05, 0), (.84, .72, 0), (0, .62, -.1), (0, .4, -.1)], .055, 'steel', 8); T([(0, .45, -.1), (0, -.1, -.1)], .13, 'purple', 10); [L([(.16, 0), (.16, .12)], 'gold', 14, M(0, y, -.1)) for y in (-.16, .38)]; made(g, 1000)
    g = 'drone'; S(0, .78, 0, .5, .4, .46, 'yellow'); S(0, .78, .34, .27, .27, .18, 'dark'); S(0, .78, .44, .19, .19, .12, 'sky'); S(-.06, .85, .545, .05, .05, .03, 'glow', sub=1); L([(.24, 0), (.27, .1), (.27, .42)], 'tint', 16, M(0, .04, 0)); L([(.07, -.14), (.14, 0)], 'steel', 10, M(0, .06, 0)); [(T([(x * .3, .95, z * .28), (x * .74, 1.1, z * .6)], .055, 'dark', 6), L([(.1, 0), (.11, .16), (.05, .2)], 'steel', 10, M(x * .74, 1.05, z * .6))) for x in (-1, 1) for z in (-1, 1)]; made(g, 1200)
    g = 'rotor'; [X(q * .2, 0, 0, .38, .025, .1, 'steel', .01, rx=q * .25) for q in (-1, 1)]; S(0, .02, 0, .06, .05, .06, 'gold', sub=1); made(g, 120)
    g = 'brush'; k = M(0, 0, 0); T([(0, 1.15, 0), (0, 1.5, 0), (0, 2.3, 0)], .15, 'gold', 12, k, taper=lambda u: .8 + .5 * u); S(0, 2.32, 0, .2, .17, .16, 'gold2'); X(0, .98, 0, .92, .4, .4, 'steel', .06); [X(0, y, 0, .95, .05, .43, 'gold2', .02) for y in (.84, 1.12)]; [S(-.36 + i * .12, .42 - .07 * math.sin(i * 2.2), 0, .125, .5, .24, c) for i, c in enumerate(RB)]; made(g, 1200)
    g = 'duck'; S(0, .36, -.05, .4, .32, .48, 'tint'); S(0, .84, .2, .29, .28, .28, 'tint'); L([(.17, 0), (.02, .32)], 'tint', 8, M(0, .5, -.42, -1.0)); S(0, .79, .5, .17, .055, .17, 'orange', sub=2); S(0, .75, .46, .13, .04, .13, 'red', sub=1); S(0, .26, .12, .3, .2, .32, 'cream'); T([(0, 1.08, .2), (-.03, 1.2, .16), (.02, 1.26, .1)], .03, 'tint', 5)
    for q in (-1, 1): S(q * .16, .93, .41, .062, .085, .05, 'black', sub=2, ry=q * .5); S(q * .15 - .015, .965, .452, .022, .026, .014, 'glow', sub=1); S(q * .17, .02, .12, .13, .04, .19, 'orange', sub=2); S(q * .24, .78, .4, .05, .035, .03, 'blush', sub=1)
    made(g, 1200); g = 'duckW'; S(0, -.02, -.12, .06, .17, .3, 'tint2'); made(g, 140)      # turns around the shoulder
    g = 'targ'; k = M(0, .95, 0); L([(.95, 0), (1.0, .1), (.95, .2), (.8, .22)], 'pink', 40, k @ M(0, 0, -.12, tau / 4), f=lambda a, h: 1 + .06 * math.sin(a * 6)); L([(.95, .0), (0, .0)], 'pink', 30, k @ M(0, 0, -.1, tau / 4, math.pi), cap=False); [L([(r, 0), (r - .02, .03), (0, .03)], c, 32, k @ M(0, 0, .1 + i * .025, tau / 4), cap=False) for i, (r, c) in enumerate(((.78, 'white'), (.6, 'red'), (.42, 'white'), (.24, 'red')))]; T([(0, 0, .2), (.42, .5, .85)], .04, 'yellow', 8, k); [Pl(k @ M(.42, .5, .85) @ Vector((.42, .5, .65)).to_track_quat('Y', 'Z').to_matrix().to_4x4() @ M(ry=a), [(0, -.12), (.2, .04), (.2, .34), (0, .18)], .03, 'sky', .005) for a in (0, tau / 3, tau * 2 / 3)]; made(g, 1100)
    g = 'robo'; L([(.62, .06), (.9, .12), (.98, .3), (.92, .46)], 'blue', 34); L([(.92, .44), (.95, .52), (.86, .86), (.6, 1.12), (.28, 1.24), (0, 1.26)], 'white', 34, cap=False, sharp=3); ring(M(0, .46, 0), .94, .05, 'sky', 34, 6); S(0, .8, .42, .64, .34, .5, 'black'); [S(q * .25, .84, .87, .1, .14, .06, 'eyeg', ) for q in (-1, 1)]; smile(0, .64, .88, .13, .08, .025, 'eyeg', bend=.02); [S(q * .42, .68, .77, .07, .045, .04, 'blush', sub=1) for q in (-1, 1)]; T([(0, 1.2, 0), (0, 1.55, 0)], .035, 'steel', 7); S(0, 1.62, 0, .12, .12, .12, 'red'); made(g, 1500)
    g = 'robB'; S(0, .07, 0, .14, .07, .14, 'red', sub=2); [T([(math.sin(a) * .08, .08, math.cos(a) * .08), (math.sin(a + .25) * .42, .02, math.cos(a + .25) * .42)], .03, 'yellow', 5) for a in np.arange(9) / 9 * tau]; made(g, 330)       # a turning brush
    g = 'fire'; ball(M(0, 0, 0, s=.5), 'basalt', g, 3, .12); [T([Vector((math.sin(a + t * s) * math.cos(t), math.sin(t), math.cos(a + t * s) * math.cos(t))) * .5 for t in np.linspace(-1.2, 1.2, 9)], .045, 'hot2', 5) for a, s in ((0, .5), (1.4, -.6), (2.6, .7), (3.9, -.4), (5.1, .6))]; made(g, 900)
    g = 'flame'; L([(.0, -.6), (.42, -.42), (.6, -.05), (.52, .4), (.34, .9), (.16, 1.4), (0, 1.9)], 'hot', 20, f=lambda a, h: 1 + .16 * math.sin(a * 5 + h * 2.4) * max(0, h), cap=False); made(g, 420)
    g = 'flame2'; L([(.0, -.5), (.34, -.3), (.42, .1), (.3, .6), (.14, 1.1), (0, 1.5)], 'hot2', 14, f=lambda a, h: 1 + .16 * math.sin(a * 5 + h * 3) * max(0, h), cap=False); made(g, 320)
    g = 'gull'; S(0, .82, 0, .42, .56, .4, 'white'); S(0, 1.5, .02, .36, .37, .35, 'white'); L([(.12, 0), (.1, .16), (.05, .36), (0, .44)], 'yellow', 12, M(0, 1.42, .3, tau / 4 + .2)); [eye(q * .17, 1.57, .3, .115, look=(0, 0)) for q in (-1, 1)]; L([(.3, 0), (.42, .08), (.4, .2), (.2, .28), (0, .3)], 'purple', 22, M(.04, 1.72, -.02, -.12, 0, -.22)); S(.12, 2.03, -.06, .05, .06, .05, 'purple', sub=1); ring(M(0, 1.2, .02, .1), .33, .1, 'purple', 20, 7); X(-.2, 1.0, .4, .16, .34, .07, 'purple', .03, -.1, -.3, -.1)
    [(T([(q * .16, .34, .04), (q * .17, .06, .06)], .05, 'orange', 6), [T([(q * .17, .05, .02), (q * .17 + d, .03, .3)], .045, 'orange', 5) for d in (-.12, 0, .12)]) for q in (-1, 1)]; [S(x, y, .37, .06, .05, .03, c, sub=1) for x, y, c in ((.12, .75, '#ff4fb0'), (-.12, .62, '#3ad0ff'), (.05, .55, '#ffd83a'))]; made(g, 1400)
    g = 'gullW'; S(.1, -.32, 0, .12, .42, .24, 'steel'); S(.13, -.6, -.04, .08, .26, .17, 'dark', sub=2); made(g, 260)        # hangs from the shoulder, right side
    g = 'gullB'; T([(0, -.25, 0), (0, .3, 0)], .03, 'wood', 6); S(0, .36, 0, .06, .1, .06, '#ff4fb0', sub=2); made(g, 90)
    g = 'buoy'; L([(.4, -.3), (.7, 0), (.72, .16), (.6, .3), (.3, .42), (.22, .75), (.2, 1.05), (.0, 1.06)], 'orange', 22, cap=False); ring(M(0, .08, 0), .72, .07, 'white', 24, 7); L([(.265, .62), (.24, .8)], 'white', 18, cap=False); T([(0, 1.0, 0), (0, 1.5, 0)], .03, 'dark', 6); Pl(M(.2, 1.38, 0), [(-.2, .13), (.24, 0), (-.2, -.13)], .03, 'red', .005); S(0, 1.52, 0, .07, .07, .07, 'hot2', sub=1); made(g, 700)
    g = 'bigb'; S(0, 0, 0, 1, 1, 1, 'tint', sub=4); G_ = 1.618; [L([(.33, .0), (.3, .05), (0, .075)], 'white', 14, Matrix.Translation(Vector(p).normalized() * .955) @ Vector(p).to_track_quat('Y', 'Z').to_matrix().to_4x4(), cap=False) for a in (-1, 1) for b in (-G_, G_) for p in ((0, a, b), (a, b, 0), (b, 0, a))]; made(g, 1700)      # turns around its middle
    g = 'sball'; ball_snow(); made(g, 1100); g = 'star'; gem_star(M(), 1, .34, 'gold', .5); made(g, 700)
    g = 'blob'; S(0, 0, 0, 1, 1, 1, 'tint', sub=3); S(-.32, .5, .72, .2, .14, .08, 'glow', sub=1, rx=-.5); made(g, 260)
    g = 'pop'; k = M(0, .0, 0); L([(.42, 0), (.36, .08), (.1, .12)], 'white', 20); T([(0, .08, 0), (0, 1.0, 0)], .07, 'white', 9); T([(math.sin(t * 9) * .075, .1 + t * .8, math.cos(t * 9) * .075) for t in np.linspace(0, 1, 26)], .025, 'pink', 5); made(g, 700)
    g = 'popT'; [S(0, 0, 0, .56, .56, .28, 'white')]; [T([(math.cos(a + t * 2.0) * t * .53, math.sin(a + t * 2.0) * t * .53, q * .27 * math.sqrt(max(.02, 1 - t * t * .95))) for t in np.linspace(.06, 1, 11)], .085, 'tint', 7, taper=lambda u: .5 + .75 * u) for a in np.arange(5) / 5 * tau for q in (-1, 1)]; made(g, 1200)
    g = 'gateR'; ring(Matrix(), 1, .1, 'tint', 40, 8); [S(math.sin(a), .06, math.cos(a), .15, .1, .15, 'glow', sub=1) for a in np.arange(8) / 8 * tau]; made(g, 800)
    # what stands on the decks: .75 in radius
    g = 'ob0'; O = [(math.cos((i + d) / 22 * tau) * r, math.sin((i + d) / 22 * tau) * r) for i in range(22) for d, r in ((-.3, .72), (-.22, .77), (.22, .77), (.3, .72))]; Pl(M(0, .28, 0, tau / 4), O, .5, 'rub', .02); [ring(M(0, y, 0), .57, .1, 'rub', 26, 7) for y in (.08, .5)]; [L([(.44, 0), (.4, .03), (.2, .05), (.17, .1), (0, .11)], 'yellow', 22, M(0, .5, 0), cap=False)]; [S(math.sin(a) * .31, .55, math.cos(a) * .31, .04, .03, .04, 'dark', sub=1) for a in np.arange(6) / 6 * tau]; made(g, 1000)
    g = 'ob1'; ring(M(0, .24, 0, s=(1, .95, 1)), .47, .27, 'wood', 28, 12); ring(M(0, .31, 0), .47, .265, 'tint', 32, 12); [X(math.sin(a) * r, .31 + .275 * math.cos((r - .47) / .27 * 1.2), math.cos(a) * r, .1, .035, .035, ('white', 'yellow', 'sky', 'red')[i % 4], .01, ry=i * 1.9, seg=1) for i, (a, r) in enumerate((i * 2.4, .38 + .09 * (i % 4)) for i in range(18))]; made(g, 1000)
    g = 'ob2'; S(0, .4, 0, .72, .48, .68, 'snow'); S(0, 1.0, .02, .42, .38, .4, 'snow'); L([(.4, 0), (.41, .06), (.27, .07), (.25, .4), (0, .41)], 'dark', 22, M(0, 1.26, -.03, -.1)); ring(M(0, 1.36, -.04, -.1), .28, .05, 'tint', 20, 6); ring(M(0, .78, .02), .4, .1, 'tint', 22, 7); X(.2, .58, .56, .16, .32, .08, 'tint', .03, -.45, .2, .15); [S(q * .15, 1.07, .38, .045, .055, .035, 'black', sub=1) for q in (-1, 1)]; L([(.07, 0), (0, .3)], 'orange', 8, M(0, .98, .4, tau / 4)); [S(0, y, z, .04, .04, .03, 'black', sub=1) for y, z in ((.55, .64), (.36, .67))]; made(g, 1100)
    g = 'ob3'; L([(.72, 0), (.74, .08), (.6, .2), (.46, .4)], 'purple', 32, cap=False); ring(M(0, .07, 0), .72, .055, 'tintg', 34, 6); ring(M(0, .4, 0), .46, .08, 'glowc', 30, 7); S(0, .4, 0, .42, .22, .42, 'purple'); gem_star(M(0, .62, 0, -tau / 4), .22, .06, 'white'); made(g, 1000)
    g = 'ob4'; S(0, .45, 0, .5, .46, .5, 'tint'); L([(.503, -.06), (.51, 0), (.503, .06)], 'white', 30, M(0, .45, 0, .15, 0, -.3), cap=False); L([(.62, -.02), (.85, -.02), (.87, 0), (.85, .02), (.62, .02), (.6, 0), (.62, -.02)], 'gold2', 36, M(0, .45, 0, .15, 0, -.3), cap=False); made(g, 1100)
    g = 'ob5'; L([(.78, 0), (.7, .3), (.5, .72), (.4, .78)], 'basalt', 13, f=lambda a, h: 1 + .1 * math.sin(a * 5) + .05 * math.cos(a * 3 + h * 6), cap=False, sharp=.3); L([(.42, .74), (.3, .7), (0, .72)], 'hot2', 14, cap=False); [T([(math.sin(a) * r, y, math.cos(a) * r) for r, y in ((.36, .8), (.52, .74), (.66, .42), (.74, .14))], .085, 'hot', 7) for a in np.arange(5) / 5 * tau]; [ball(M(math.sin(a) * .74, .06, math.cos(a) * .74, s=.14), 'basalt', g, 1, .2) for a in np.arange(7) / 7 * tau + .4]; made(g, 1000)

def packed(objs, path):
    """place and gloss 16 bit, normal and tint 8 bit, paint and glow 8 bit: 16 bytes a corner"""
    import struct; H = {}; D = bytearray()
    for o in objs:
        me = o.data; me.calc_loop_triangles(); n = len(me.loops); T_ = lambda a: np.stack([a[:, 0], a[:, 2], -a[:, 1]], 1); vi = np.empty(n, 'i'); me.loops.foreach_get('vertex_index', vi); co = np.empty(len(me.vertices) * 3, 'f'); me.vertices.foreach_get('co', co); p = T_(co.reshape(-1, 3))[vi]; nr = np.empty(n * 3, 'f'); me.corner_normals.foreach_get('vector', nr); nr = T_(nr.reshape(-1, 3))
        c = np.empty(n * 4, 'f'); me.color_attributes['Color'].data.foreach_get('color', c); c = np.clip(c.reshape(-1, 4), 0, 1); c = np.where(c <= .0031308, c * 12.92, 1.055 * np.maximum(c, 1e-9) ** (1 / 2.4) - .055); lt = np.empty(len(me.polygons), 'i'); me.polygons.foreach_get('loop_total', lt); fm = np.empty(len(me.polygons), 'i'); me.polygons.foreach_get('material_index', fm); W = np.array([[m.get('gl', .3), m.get('p', 0), m.get('e', 0)] for m in me.materials])[np.repeat(fm, lt)]
        lo, hi = p.min(0), p.max(0); q = np.concatenate([np.round((p - lo) / np.maximum(hi - lo, 1e-6) * 65535), W[:, :1] * 65535, np.round(nr * 24) / 24 * 127, W[:, 1:2] * 127, np.round(c[:, :3] * 64) / 64 * 255, W[:, 2:] * 255], 1).round().astype('i'); V, inv = np.unique(q, axis=0, return_inverse=True); inv = inv.ravel(); tl = np.empty(len(me.loop_triangles) * 3, 'i'); me.loop_triangles.foreach_get('loops', tl); I = inv[tl]; _, f = np.unique(I, return_index=True); od = I[np.sort(f)]; bk = np.empty(len(V), 'i'); bk[od] = np.arange(len(od)); V = V[od]; I = bk[I]; assert len(V) < 65536
        r = np.zeros(len(V), np.dtype([('p', '<u2', 4), ('n', 'i1', 4), ('c', 'u1', 4)])); r['p'] = V[:, :4]; r['n'] = V[:, 4:8]; r['c'] = V[:, 8:]
        while len(D) % 4: D.append(0)
        H[o.name.split('.')[0].strip('_')] = [len(D), len(V), len(I), [round(float(v), 3) for v in lo], [round(float(v), 3) for v in hi]]; D += r.tobytes() + I.astype('<u2').tobytes()
    j = json.dumps(H, separators=(',', ':')).encode(); j += b' ' * (-len(j) % 4); d = struct.pack('<I', len(j)) + j + bytes(D); print(path, len(d) >> 10, 'KB', {k: h[2] // 3 for k, h in H.items()}); return d
# ------------------------------------------------------------ ROCK: metres, a player is 1.75 tall, the deck lies at y = 0, the crowd stands at z > 1 (lib/zrock.js)
def truss(a, b, w=.22, n=8, mt='steel', r=.022):
    a, b = Vector(a), Vector(b); d = (b - a).normalized(); u = d.cross(Vector((0, 0, 1)) if abs(d.z) < .9 else Vector((1, 0, 0))).normalized() * w / 2; v = d.cross(u).normalized() * w / 2; K = [u + v, u - v, -u - v, v - u]
    for k in K: T([a + k, b + k], r, mt, 6)
    for i in range(n):
        p, q = a.lerp(b, i / n), a.lerp(b, (i + 1) / n)
        for j in range(4): T([p + K[j], q + K[(j + 1) % 4]], r * .6, mt, 4); T([q + K[j], q + K[(j + 1) % 4]], r * .6, mt, 4)
def cab(x, y, z, w, h, d, n=1, m='rub', ry=0):
    """a loudspeaker box with its cones"""
    k = M(x, y + h / 2, z, 0, ry); X(0, 0, 0, w, h, d, m, .03, at=k); X(0, 0, d / 2, w * .9, h * .92, .02, 'dark', .01, at=k); c = h * .92 / n
    for i in range(n): q = k @ M(0, (i - (n - 1) / 2) * c, d / 2 + .012, tau / 4); R0 = min(w * .42, c * .44); ring(q, R0, .014, 'steel', 22, 5); L([(R0, .0), (R0 * .45, -.05), (0, -.05)], 'black', 22, q @ M(0, .012, 0, tau / 2), cap=False); S(0, .0, 0, R0 * .4, R0 * .16, R0 * .4, 'steel', sub=2, at=q)
def fan(name, hair, arms, prop=None, skin='skin', h=1):
    """one of the crowd, seen from behind: it looks toward the stage (-z). Built like the players: a big round head, soft locks, mittens"""
    global g; g = name; k = M(0, 0, 0, 0, tau / 2, 0, h)
    L([(.15, .3), (.2, .8), (.225, 1.08), (.2, 1.24), (.09, 1.32), (0, 1.33)], 'tintm', 14, k, f=lambda a, y: 1 - .2 * abs(math.cos(a)))
    hd = 'hairb' if hair == 'sapka' else 'tint'; S(0, 1.56, .03, .245, .23, .235, skin, sub=2, at=k); [S(q * .245, 1.54, .02, .05, .06, .035, skin, sub=1, at=k) for q in (-1, 1)]
    lock = lambda x, y, z, rx, rz, r, l: L([(r, -.05), (r * 1.02, l * .1), (r * .93, l * .3), (r * .74, l * .52), (r * .48, l * .74), (r * .2, l * .92), (0, l)], hd, 11, k @ M(x, y, z, rx, 0, rz))
    S(0, 1.6, -.03, .272, .262, .262, hd, sub=3, at=k)
    if hair == 'uzun':
        S(0, 1.34, -.14, .2, .26, .11, hd, sub=2, at=k); [S(q * .17, 1.36, -.08, .09, .22, .1, hd, sub=2, at=k) for q in (-1, 1)]
    elif hair == 'dik':
        for a in np.arange(7) / 7 * tau: lock(math.sin(a) * .15, 1.74, math.cos(a) * .15 - .03, math.cos(a) * .85, -math.sin(a) * .85, .1, .24)
        lock(0, 1.82, -.03, -.2, 0, .11, .24)
        for a in (-1.1, 0, 1.1): lock(math.sin(a) * .19, 1.55, -.05 - math.cos(a) * .19, -1.75, -math.sin(a) * 1.2, .1, .2)
    elif hair == 'sapka':
        S(0, 1.66, -.02, .287, .235, .28, 'tint', sub=3, at=k); L([(.29, -.01), (.31, .012), (.29, .035), (0, .04)], 'tint', 20, k @ M(0, 1.66, .15, -.12)); S(0, 1.9, -.02, .035, .02, .035, 'tint', sub=1, at=k); S(0, 1.44, -.1, .2, .12, .16, hd, sub=2, at=k)
    else: [S(q * .22, 1.79, -.04, .125, .13, .12, hd, sub=2, at=k) for q in (-1, 1)]; [ring(k @ M(q * .18, 1.72, -.04, 0, 0, -q * .8), .075, .02, 'cream', 10, 4) for q in (-1, 1)]
    for q, (ex, ey, hx, hy, z) in zip((-1, 1), arms):
        ex += .05; hx += .08; T([(q * .17, 1.2, 0), (q * (ex - .04), (1.2 + ey) / 2 - .03, .04), (q * ex, ey, .06)], .068, 'tintm', 8, k); S(q * ex, ey, .06, .07, .07, .07, 'tintm', sub=1, at=k); T([(q * ex, ey, .06), (q * hx, hy, z)], .05, skin, 8, k, taper=None)
        h = k @ M(q * hx, hy + .05, z, 0, 0, -q * .12); fist = prop in ('telefon', 'isik') and (q > 0 or prop == 'isik') or hy < 1.3; S(0, .015, 0, .072, .07, .05, skin, sub=2, at=h)
        if not fist:
            for i, (a, l) in enumerate(((.42, .1), (.13, .125), (-.14, .12), (-.44, .095))):
                if prop == 'boynuz' and i in (1, 2): S((i - 1.5) * .034, .07, -.02, .027, .036, .034, skin, sub=1, at=h); continue
                x = (i - 1.5) * -.03; T([(x, .03, 0), (x - math.sin(a) * l, .03 + math.cos(a) * l, 0)], .022, skin, 6, h); S(x - math.sin(a) * l, .03 + math.cos(a) * l, 0, .022, .022, .022, skin, sub=1, at=h)
            T([(q * -.045, .0, 0), (q * -.11, .05, 0)], .024, skin, 6, h); S(q * -.11, .05, 0, .024, .024, .024, skin, sub=1, at=h)
        if prop == 'telefon' and q > 0: X(0, .12, .02, .12, .21, .025, 'black', .02, at=h); X(0, .12, .0, .1, .18, .016, 'ekran', .006, at=h)
        if prop == 'isik': T([(0, -.03, 0), (q * .1, .42, 0)], .024, 'tintg', 8, h); S(q * .1, .42, 0, .024, .024, .024, 'tintg', sub=1, at=h)
    made(name, 2300)
def rock():
    global g
    for n, a, b, k in (('jean', '#33406e', '#232c50', .1), ('hairb', '#4a2a1c', '#33190f', .3), ('hairo', '#e8b45a', '#b87f30', .3), ('hairk', '#2a2340', '#1b1530', .3), ('skin2', '#a8693f', '#8a5230', .3), ('floor', '#5b4390', '#40306c', .55), ('floor2', '#4d3880', '#372860', .55), ('lacq', '#2a1c4a', '#1c1236', .7), ('tex', '#f4d9a0', '#d8b06c', .1), ('pine', '#2f7a5a', '#1c5a44', .1), ('canvas', '#ffffff', '#f0e6ff', .1)): P_(n, a, b, gl=k)
    P_('pinkg', '#ff3fd0', e=1); P_('cyang', '#2fe6ff', e=1); P_('goldg', '#ffd76a', e=1); P_('ekran', '#cfeaff', e=1); P_('wing', '#ffdf8a', e=1); P_('hill1', '#3b2c74', '#2a1f58', gl=0); P_('hill2', '#54408f', '#3b2c74', gl=0)
    # the deck: planks, a glowing lip, panels down to the ground, steps, the barrier of the crowd
    g = 'deck'
    for i in range(20):
        for j in range(5): X(-4.41 + i * .464, -.05, .45 - j * .95, .456, .1, .94, 'floor' if (i + j) % 2 else 'floor2', .012, seg=1)
    X(0, -.09, 1.0, 9.5, .2, .16, 'dark', .04); X(0, -.07, 1.085, 9.3, .05, .03, 'pinkg', .01); X(0, -.15, 1.085, 9.3, .03, .03, 'cyang', .01); X(0, -1.05, .93, 9.3, 1.75, .1, 'lacq', .02)
    for i in range(10):
        x = -4.18 + i * .93; X(x, -.62, 1.0, .82, .62, .07, 'dark', .05); X(x, -.62, 1.04, .7, .5, .03, 'rub', .04)
        if i % 2: gem_star(M(x, -.62, 1.07), .2, .05, 'goldg')
        else: [T([(x + math.cos(a) * r, -.62 + math.sin(a) * r, 1.07) for a in np.linspace(0, tau, 19)], .012, ('pinkg', 'cyang')[(i // 2 + j) % 2], 5) for j, r in enumerate((.1, .2))]
        X(x, -1.35, 1.0, .82, .6, .05, 'floor2', .04)
    for q in (-1, 1):
        [X(q * (4.95 + j * .28), -.28 - j * .32, -.2, .3, .3, 1.5, 'lacq', .03) for j in range(5)]; T([(q * 4.8, .75, .5), (q * 4.8, .75, -1.0)], .03, 'gold', 8); [T([(q * 4.8, -.05, z), (q * 4.8, .75, z)], .025, 'gold', 7) for z in (.5, -.25, -1.0)]
    for i in range(12): x = -5.5 + i; T([(x - .46, -1.9, 1.75), (x - .46, -.88, 1.75), (x + .46, -.88, 1.75), (x + .46, -1.9, 1.75)], .028, 'steel', 6); [T([(x + e * .18, -1.8, 1.75), (x + e * .18, -.88, 1.75)], .014, 'steel', 4) for e in (-2, -1, 0, 1, 2)]
    made(g, 9000)
    # the bow of the stage with its lamps, the towers of loudspeakers, cloths at the sides
    g = 'arch'; H0 = 3.5
    for q in (-1, 1):
        truss((q * 3.55, 0, -2.6), (q * 3.55, H0, -2.6), .3, 9); X(q * 3.55, .06, -2.6, .62, .12, .62, 'rub', .03); X(q * 3.55, H0 + .02, -2.6, .42, .42, .42, 'steel', .04)
        truss((q * 3.55, H0, -2.6), (q * 1.8, H0 + .62, -2.6), .28, 5); [X(q * 3.9, 1.75 - .02 * i, -2.75 - i * .1, .5 + i * .1, 3.4, .05, 'purple' if i % 2 else 'pink', .02) for i in range(1)]
        for i in range(6): a = i * .07; cab(q * 4.5, 3.05 - i * .37, -1.55 - i * i * .012, .84, .34, .5, 1, 'rub'); X(q * 4.5, 3.05 - i * .37 + .17, -1.28 - i * i * .012, .2, .03, .03, 'goldg', .008)
        T([(q * 4.5, 3.42, -1.6), (q * 4.5, 4.2, -1.8), (q * 3.55, H0 + .3, -2.6)], .035, 'steel', 6); cab(q * 4.45, 0, -1.35, .95, .8, .6, 1); cab(q * 4.45, .8, -1.35, .95, .42, .6, 2)
        T([(q * 3.2, H0 - .02, -2.42), (q * 2.6, H0 - .3 + .2, -2.4), (q * 1.8, H0 + .3, -2.4)], .012, 'black', 4)
    truss((-1.8, H0 + .62, -2.6), (1.8, H0 + .62, -2.6), .28, 9)
    # the sign: a star with wings of bulbs
    gem_star(M(0, H0 + .72, -2.32), .62, .16, 'gold', .5); gem_star(M(0, H0 + .72, -2.2), .42, .16, 'pinkg', .5)
    for q in (-1, 1):
        for i in range(3): T([(q * (.5 + i * .02), H0 + .62 + i * .16 - .1, -2.3), (q * (1.0 + i * .06), H0 + .72 + i * .2 - .1, -2.3), (q * (1.55 - i * .12), H0 + .92 + i * .2 - .1, -2.3)], .045, 'gold', 7)
        for i in range(9): S(q * (.62 + i * .11), H0 + .36 + .012 * i, -2.34, .032, .032, .032, 'wing', sub=1)
    made(g, 15000)
    g = 'ledf'; [X(q * 2.9, 1.78, -3.0, .16, 3.0, .2, 'dark', .04) for q in (-1, 1)]; [X(0, 1.78 + q * 1.5, -3.0, 5.96, .16, .2, 'dark', .04) for q in (-1, 1)]; [S(-2.9 + i * .29, 1.78 + q * 1.5, -2.88, .03, .03, .03, 'goldg' if i % 2 else 'pinkg', sub=1) for i in range(21) for q in (-1, 1)]; [S(q * 2.9, .4 + i * .28, -2.88, .03, .03, .03, 'goldg' if i % 2 else 'cyang', sub=1) for i in range(11) for q in (-1, 1)]; made(g, 2600)
    # what stands around on the deck
    g = 'amps'
    for q in (-1, 1):
        cab(q * 2.7, 0, -2.35, .78, .72, .4, 1, 'rub', -q * .16); cab(q * 2.7, .74, -2.35, .78, .62, .38, 2, 'rub', -q * .16); X(q * 2.7, 1.48, -2.36, .78, .24, .34, 'orange' if q < 0 else 'purple', .03, ry=-q * .16); [S(q * 2.7 + (i - 2.5) * .1, 1.48, -2.17 - (i - 2.5) * .016 * -q, .024, .024, .024, 'goldg' if i % 3 else 'cyang', sub=1) for i in range(6)]
        for x in (1.55, 2.75): k = M(q * x, 0, .62, 0, tau / 2 + q * .1); Pl(k @ M(0, 0, 0, 0, tau / 4), [(-.24, 0), (.24, 0), (.24, .12), (-.06, .34), (-.24, .34)], .6, 'rub', .03); X(0, .235, .1, .5, .02, .3, 'dark', .008, rx=.63, at=k)
        X(q * 3.75, .22, -.4, .62, .44, .5, 'rub', .04, ry=q * .3); X(q * 3.75, .22, -.4, .65, .05, .53, 'steel', .015, ry=q * .3); X(q * 3.7, .55, -.42, .44, .24, .38, 'dark', .03, ry=-q * .2)
        T([(q * 2.6, .015, -2.0), (q * 2.2, .015, -1.4), (q * 2.6, .015, -.8), (q * 2.1, .015, -.2), (q * 1.6, .015, .45)], .013, 'black', 5)
    made(g, 5200)
    g = 'mik'; L([(.17, 0), (.17, .02), (.03, .04), (.012, .06), (.012, 1.02), (0, 1.02)], 'steel', 16); T([(0, 1.0, 0), (0, 1.12, .1)], .011, 'steel', 6); L([(.028, 0), (.034, .1), (.05, .12), (.05, .17), (.03, .2), (0, .205)], 'dark', 12, M(0, 1.1, .09, .7)); made(g, 340)
    g = 'riser'; L([(1.12, 0), (1.18, .03), (1.18, .2), (1.12, .23), (0, .23)], 'lacq', 40); ring(M(0, .12, 0), 1.185, .03, 'cyang', 40, 6); L([(.95, .232), (0, .236)], 'red', 36, cap=False); ring(M(0, .236, 0), .95, .02, 'gold', 40, 5); made(g, 900)
    g = 'kafa0'; X(0, -.03, 0, .2, .07, .2, 'rub', .02); [X(q * .115, -.17, 0, .03, .26, .09, 'rub', .012) for q in (-1, 1)]; made(g, 200)        # a moving lamp: the yoke hangs from y = 0 ...
    g = 'kafa1'; L([(.05, .13), (.085, .1), (.09, -.02), (.1, -.12), (.095, -.135)], 'dark', 14, cap=True); L([(.088, -.136), (0, -.138)], 'tintg', 14, cap=False); [ring(M(0, y, 0), .092, .008, 'steel', 14, 4) for y in (.0, -.11)]; made(g, 320)        # ... and its head turns around this origin, shining down
    # the crowd
    FANS = [('uzun', ((.33, 1.5, .27, 1.95, -.02), (.34, 1.52, .3, 2.0, .04))), ('dik', ((.3, 1.1, .26, .9, .16), (.33, 1.55, .26, 2.02, .05)), 'boynuz'), ('sapka', ((.3, 1.08, .2, 1.2, .24), (.33, 1.42, .22, 1.78, .16)), 'telefon', 'skin2'), ('uzun', ((.36, 1.46, .4, 1.86, .02), (.36, 1.46, .4, 1.86, .02)), 'isik'), ('topuz', ((.3, 1.1, .24, .92, .16), (.31, 1.56, .22, 2.0, .1)), 'yumruk', 'skin2')]
    for i, a in enumerate(FANS): fan(f'fan{i}', *a); fan(f'fan{i}u', *a); kit.thin(KEEP[f'fan{i}u'], 620)     # u: the same one far away
    # the fair behind the stage
    g = 'dolap0'
    for z in (-.7, .7): [T([(q * 2.6, 0, z * 1.5), (0, 5.2, z)], .13, 'purple', 8) for q in (-1, 1)]; T([(-1.3, 2.6, z * 1.25), (1.3, 2.6, z * 1.25)], .07, 'gold', 6)
    X(0, .15, 0, 6.2, .3, 3.2, 'lacq', .06); made(g, 700)
    g = 'dolap1'
    for z in (-.55, .55):
        [T([(math.cos(a) * r, math.sin(a) * r, z) for a in np.linspace(0, tau, 41)], .07, 'pink' if r > 4 else 'gold', 6) for r in (4.4, 2.4)]
        for i in range(12): a = i / 12 * tau; T([(0, 0, z), (math.cos(a) * 4.4, math.sin(a) * 4.4, z)], .045, 'white', 5)
        for i in range(36): a = i / 36 * tau; S(math.cos(a) * 4.55, math.sin(a) * 4.55, z, .1, .1, .1, ('goldg', 'pinkg', 'cyang')[i % 3], sub=1)
    S(0, 0, 0, .55, .55, .9, 'gold', sub=2); gem_star(M(0, 0, .75), .9, .22, 'goldg'); made(g, 5200)
    g = 'kabin'; L([(.1, -1.15), (.5, -1.1), (.58, -.9), (.58, -.62)], 'tint', 12, cap=True); [T([(math.cos(a) * .52, -.62, math.sin(a) * .52), (math.cos(a) * .44, -.18, math.sin(a) * .44)], .03, 'white', 4) for a in (0, tau / 4, tau / 2, tau * .75)]; L([(.68, -.2), (.4, .02), (0, .14)], 'tint', 12); made(g, 220)
    g = 'cadir'; n = 12
    for i in range(n): a, b = i / n * tau, (i + 1) / n * tau; m = 'canvas' if i % 2 else 'tint'; Q = [(math.cos(u) * r, y, math.sin(u) * r) for u in (a, b) for r, y in ((2.0, 0), (2.1, 1.7), (.25, 3.5))]; bm = bmesh.new(); V = [bm.verts.new(v) for v in Q]; bm.faces.new((V[0], V[1], V[4], V[3])); bm.faces.new((V[1], V[2], V[5], V[4])); bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); put(bm, M(), m, g, sharp=.2)
    ring(M(0, 1.7, 0), 2.13, .07, 'gold', 24, 5); [S(math.cos(a) * 2.2, 1.6, math.sin(a) * 2.2, .07, .07, .07, 'goldg', sub=1) for a in np.arange(12) / 12 * tau]; T([(0, 3.4, 0), (0, 4.2, 0)], .04, 'gold', 5); Pl(M(.36, 3.98, 0), [(-.34, .2), (.36, 0), (-.34, -.2)], .03, 'pinkg', .005); made(g, 700)
    g = 'agac'; L([(.14, 0), (.1, .6)], 'wood', 7); [L([(.95 - i * .24, .5 + i * .62), (.25 - i * .05, 1.35 + i * .62), (0, 1.5 + i * .62)], 'pine', 9, f=lambda a, y: 1 + .1 * math.sin(a * 4.5)) for i in range(3)]; made(g, 200)
    g = 'tepe'
    for j, (m, h0, z0) in enumerate((('hill1', 4.2, -34), ('hill2', 6.4, -44))):
        n = 34; bm = bmesh.new(); A = [bm.verts.new((-46 + i * 92 / n, -4, z0)) for i in range(n + 1)]; B = [bm.verts.new((-46 + i * 92 / n, h0 * (.45 + .3 * math.sin(i * .9 + j * 2) + .22 * math.sin(i * 2.3 + j) + .12 * math.sin(i * 4.1)), z0 - 3)) for i in range(n + 1)]
        for i in range(n): bm.faces.new((A[i], A[i + 1], B[i + 1], B[i]))
        put(bm, M(), m, g, sharp=.3)
    made(g, 400)
    # the notes and the buttons they fly to
    g = 'nota'; L([(.36, 0), (.42, .03), (.42, .1), (.35, .13), (.3, .12)], 'tint2', 28); ring(M(0, .12, 0), .37, .03, 'white', 28, 6); cut(M(0, .24, 0, 0, .39, 0, (1, .8, 1)), .37, 'tint', 'tint2', 'tintl'); made(g, 560)
    g = 'notas'; L([(.36, 0), (.42, .03), (.42, .1), (.35, .13), (0, .13)], 'tint2', 28); ring(M(0, .12, 0), .37, .032, 'goldg', 28, 6); gem_star(M(0, .4, 0, -.62), .42, .15, 'gold', .5); gem_star(M(0, .4, 0, -.62), .27, .2, 'gold2', .5); made(g, 760)
    g = 'dugme0'; ring(M(0, .07, 0), .44, .06, 'tint', 40, 8); ring(M(0, .03, 0), .48, .03, 'dark', 40, 6); L([(.4, .0), (.4, .02), (0, .02)], 'black', 32); made(g, 1500)
    g = 'dugme1'; L([(.33, 0), (.335, .05), (.28, .085), (0, .1)], 'tint2', 30); ring(M(0, .07, 0), .25, .018, 'tintg', 28, 5); made(g, 700)
    # the instruments of the band (tools/blender/band.py), in the hero's own metres
    import subprocess, tempfile; f = os.path.join(tempfile.gettempdir(), 'band.glb'); subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'band.py'), f], check=True, stdout=subprocess.DEVNULL); bpy.ops.import_scene.gltf(filepath=f)
    for n, t in (('davul', 5200), ('klavye', 2200), ('bas', 1500), ('gitar', 1500), ('baget', 60)):
        O = [o for o in sc.objects if o.type == 'MESH' and o.parent and o.parent.name == n]; P = []
        for o in O:
            for i, m in enumerate(o.data.materials):
                b = m.node_tree.nodes['Principled BSDF']; c = tuple(round(v, 3) for v in b.inputs['Base Color'].default_value[:3]); me = b.inputs['Metallic'].default_value; k = f'b{c}{me > .5}'
                if k not in MATS: hx = '#' + ''.join(f'{round(255 * (v * 12.92 if v <= .0031308 else 1.055 * v ** (1 / 2.4) - .055)):02x}' for v in c); P_(k, hx, gl=1 if me > .5 else .5)
                o.data.materials[i] = MATS[k]
            w = o.matrix_world.copy(); o.parent = None; o.matrix_world = w
        bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in O]; bpy.context.view_layer.objects.active = O[0]; bpy.ops.object.join(); o = bpy.context.view_layer.objects.active; bpy.ops.object.transform_apply(location=True, rotation=True, scale=True); o.name = n + '_'; kit.thin(o, t); KEEP[n] = o
# ------------------------------------------------------------ TICK and DISCO share one file (lib/zextra.js draws it)
def ortak():
    global g
    for n, f in (('hiz', shoe), ('kalkan', shield), ('sok', gear)): g = n; f(); made(g, 1700)
    # the star of the musical chairs, around its middle
    g = 'yildiz'; ring(M(0, 0, 0, tau / 4), 1, .1, 'gold', 40, 8); ring(M(0, 0, 0, tau / 4), .86, .035, 'gold2', 40, 6); gem_star(M(0, 0, 0), .84, .3, 'gold', .5); gem_star(M(0, 0, 0), .52, .34, 'gold2', .5); [gem_star(M(x, y, .1), r, .08, 'glow', .3) for x, y, r in ((.8, .72, .24), (-.86, -.55, .19))]; made(g, 1700)
    # the snake of the disco: its head turns around the neck and looks toward +z; dark glasses, headphones, a crown of scales
    g = 'yilanb'; S(0, .1, .12, .74, .6, .8, 'green'); S(0, -.06, .62, .6, .36, .56, 'lime'); S(0, .34, .0, .62, .5, .62, 'lime'); S(0, -.26, .5, .56, .2, .62, 'cream')
    [S(q * .17, .06, 1.13, .045, .035, .03, 'green2', sub=1) for q in (-1, 1)]; [Pl(M(q * .24, -.27, 1.04, .15), [(-.05, .06), (.05, .06), (0, -.15)], .05, 'white', .01) for q in (-1, 1)]; smile(0, -.16, 1.17, .4, .07, .028, 'green2', bend=.3)
    X(0, .3, .72, 1.14, .09, .1, 'black', .03); [Pl(M(q * .33, .22, .76, -.12, q * .22), [(-.27, .13), (.27, .13), (.24, -.1), (.1, -.2), (-.1, -.2), (-.24, -.1)], .12, 'black', .04) for q in (-1, 1)]; [Pl(M(q * .33, .24, .835, -.12, q * .22), [(-.17, .06), (-.02, .06), (-.1, -.09)], .02, 'gemcl', .004) for q in (-1, 1)]; [T([(q * .56, .3, .72), (q * .74, .28, .1)], .04, 'black', 6) for q in (-1, 1)]
    T([(math.sin(a) * .86, .18 + math.cos(a) * .82, -.04) for a in np.linspace(-tau / 4, tau / 4, 15)], .075, 'pink', 8); [(L([(.34, -.1), (.36, 0), (.3, .1), (0, .13)], 'pink', 20, M(q * .8, .12, 0, 0, 0, -q * tau / 4)), L([(.24, 0), (.22, .16), (0, .17)], 'gemp', 18, M(q * .84, .12, 0, 0, 0, -q * tau / 4)), ring(M(q * .76, .12, 0, 0, 0, tau / 4), .3, .07, 'dark', 20, 6)) for q in (-1, 1)]
    [cut(M(x, .82 - abs(x) * .3, .34 - i * .02, .5), .13 + (i == 0) * .05, 'gemy', 'gemyd', 'gemyl') for i, x in ((0, 0), (1, .27), (1, -.27))]; made(g, 5200)
    g = 'yiland'; T([(0, 0, 0), (0, .03, .3), (0, 0, .5)], .045, 'red', 6); [T([(0, 0, .48), (q * .1, .02, .68)], .032, 'red', 6) for q in (-1, 1)]; made(g, 160)
    g = 'yilang'; S(0, 0, 0, 1, .92, 1, 'tint'); [gem_star(M(math.sin(a) * .62, .7, math.cos(a) * .62, a and .75 * math.cos(a), 0, -.75 * math.sin(a)), .2, .06, 'gold2') for a in (tau / 4, -tau / 4)]; S(0, .8, 0, .46, .2, .46, 'gemyl', sub=2); made(g, 760)
    # what floats around the moon base
    g = 'halkali'; S(0, 0, 0, 1, 1, 1, 'orange', sub=4)
    for y, h, m in ((.62, .09, 'cream'), (.3, .13, 'gold2'), (-.05, .07, 'cream'), (-.36, .14, 'pink'), (-.7, .1, 'gold2')): r = lambda v: math.sqrt(max(0, 1 - v * v)) * 1.012; L([(r(y - h), y - h), (r(y - h / 2), y - h / 2), (r(y), y), (r(y + h / 2), y + h / 2), (r(y + h), y + h)], m, 40, cap=False)
    [L([(a, -.012), (b, -.012), (b, .012), (a, .012), (a, -.012)], m, 56, cap=False) for a, b, m in ((1.32, 1.5, 'gold'), (1.53, 1.78, 'cream'), (1.8, 1.92, 'pink'))]; made(g, 3600)
    g = 'mavi'; S(0, 0, 0, 1, 1, 1, 'blue', sub=4); r = kit.R
    for la, lo, n in ((.5, .3, 9), (-.2, 1.3, 8), (.2, 2.7, 10), (-.6, 3.7, 7), (.45, 4.6, 9), (-.35, 5.5, 8)):
        for i in range(n): a, b = la + r.uniform(-.28, .28), lo + r.uniform(-.38, .38); k = r.uniform(.14, .27); d = Vector((math.cos(a) * math.sin(b), math.sin(a), math.cos(a) * math.cos(b))); S(*(d * .97), k * 1.15, .07, k * 1.15, 'green' if i % 3 else 'lime', math.acos(d.y), math.atan2(d.x, d.z), sub=2)
    for la, lo in ((.1, .7), (.75, 1.9), (-.45, 2.6), (.3, 3.9), (-.1, 5.1), (-.8, 4.6)): T([(math.cos(la + .05 * math.sin(i)) * math.sin(lo + i * .1) * 1.06, math.sin(la + .05 * math.sin(i)) * 1.06, math.cos(la) * math.cos(lo + i * .1) * 1.06) for i in range(7)], .05, 'white', 7)
    [S(0, q * .95, 0, .34, .1, .34, 'snow', sub=2) for q in (-1, 1)]; made(g, 4200)
    g = 'tas'; ball(Matrix(), 'stone', g, 3, .3); [L([(.2, 0), (.24, .05), (.17, .06), (.1, .02), (0, .01)], 'rock2' if 'rock2' in MATS else 'stone', 12, M(*(Vector(v).normalized() * .93), math.atan2(math.hypot(v[0], v[2]), v[1]), math.atan2(v[0], v[2]))) for v in ((.3, .8, .5), (-.7, .2, .6), (.6, -.4, -.5))]; made(g, 420)
for game in [w for w in WANT if w != "-"]:      # "-" = only the helpers above, for icons.py
    sc = start(); KEEP.clear(); kit.R.seed(5); sky('#ffffff', '#ffffff'); pots(); P_('eyeg', '#6ff6ff', e=1); P_('glowc', '#38e6ff', e=1); {'snow': snow, 'bridge': bridge, 'paint': paint, 'rock': rock, 'ortak': ortak}[game](); O = list(KEEP.values())
    for o in O: kit.shade(o, 20, .7, .8)
    d = packed(O, game); pathlib.Path(f'{OUT}/{game}.bin').write_bytes(d)
    if SEE:
        n = 8; rows = -(-len(O) // n)
        for i, o in enumerate(O): h = max(o.dimensions); o.scale = (2.0 / h,) * 3; c = sum((Vector(b) for b in o.bound_box), Vector()) / 8; o.location = TO @ Vector(((i % n - (n - 1) / 2) * 2.3, 0, (i // n - (rows - 1) / 2) * 2.6)) - c * (2.0 / h) + TO @ Vector((0, 1, 0)); o.visible_diffuse = False
        m = bpy.data.materials.new('v'); m.use_nodes = True; k = N(m); k.n.clear(); b = k.add('BsdfPrincipled', {'Base Color': k.add('Attribute', attribute_name='Color').outputs[0], 'Roughness': .45}); k.l.new(b.outputs[0], k.add('OutputMaterial').inputs[0])
        for o in O: o.data.materials.clear(); o.data.materials.append(m)
        sc.world.node_tree.nodes['Background'].inputs[1].default_value = .55; sun((-.5, .75, .6), '#fff2d8', 2.6, .1); kit.look((0, 11, 19), (0, .6, 0), 33 if rows > 3 else 27, f'{OUT}/v_{game}', 1600, 900, 1, 16); continue
    root = pathlib.Path(__file__).resolve().parents[3]; name = f'a/{hashlib.sha1(d).hexdigest()[:12]}.bin'; p = root / ('lib/zextra.js' if game == 'ortak' else f'{game}.html'); s = p.read_text(encoding='utf-8'); old = re.search(r"^const THINGS = '(.*?)';.*$", s, re.M)
    if not old: raise SystemExit(f"put a line const THINGS = ''; in {p.name} first")
    if old[1] and old[1] != name: (root / old[1]).unlink(missing_ok=True)
    (root / name).write_bytes(d); p.write_text(s[:old.start()] + f"const THINGS = '{name}';   // generated, see tools/blender/arena/things.py" + s[old.end():], encoding='utf-8')
