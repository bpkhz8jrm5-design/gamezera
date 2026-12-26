"""ZERA! PARTY: everything that moves on the island, painted into the corners of the meshes.   python party_actors.py out_dir"""
import sys, os, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit; from kit import *
OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True); sc = start(); tau = math.tau; sky('#ffffff', '#ffffff')
def P_(n, a, b, kind='plain', e=0, **k): m = mat(n, a, b, kind, **k); m['e'] = e
P_('gold', '#ffd04a', '#f0a428', e=.16); P_('wood', '#a5673a', '#7a4626', 'wood'); P_('wood2', '#7b4a2a', '#56321c', 'wood'); P_('wood3', '#d09356', '#a06a38', 'wood'); P_('stone', '#fff0d6', '#dcc6a0', 'stone'); P_('stone2', '#d6bf98', '#b09672', 'stone'); P_('dark', '#34365a', '#26284a'); P_('steel', '#a7b4e2', '#8391c4')
P_('ring', '#ffffff', '#ffffff', e=1); P_('face', '#70758a', '#5e6378', e=.85); P_('white', '#fffaf0', '#efe6d8', e=.05); P_('red', '#ea3a4a', '#c42338'); P_('aqua', '#27bfe0', '#1a9cc2'); P_('cloth', '#d22740', '#a81a30', 'cloth', e=.06); P_('glow', '#ffe58a', '#ffd050', e=1); P_('ruby', '#ff4f6e', '#e03458', e=.45); P_('ice', '#5fdcff', '#3fc0f0', e=.5); P_('fur', '#fffaf0', '#e8dfd2', e=.08); P_('rock', '#aaa0b0', '#7d7386', 'stone', scale=.8, snow=.45, snowc='#7cc04a')
S = lambda g, x, y, z, a, b, c, m, rx=0, ry=0, rz=0, sub=2: ball(M(x, y, z, rx, ry, rz, (a, b, c)), m, g, sub)
ring = lambda m, r, t, mt, g, n=20, k=5: tube([m @ Vector((math.sin(i / n * tau) * r, 0, math.cos(i / n * tau) * r)) for i in range(n)], t, mt, g, k, closed=True)
FR = lambda: M(rx=tau / 4)
def bulb(g, x, y, z, i, r=.09): S(g, x, y, z, r, r, r, ('b0', 'b1', 'b2', 'b3', 'b4')[i % 5], sub=1)
for i, c in enumerate(('#ff5a68', '#ffd84a', '#58dcff', '#86f57c', '#ff86e4')): P_(f'b{i}', c, c, e=1)
# a square of the road: a bevelled stone slab with a golden seam, a ring of light in the colour of the square, a dark face for its picture
g = 'tile'; t8 = M(ry=tau / 16); s = 1.13
lathe(t8, [(1.03 * s, -.62), (1.08 * s, -.5), (1.08 * s, -.32), (1.03 * s, -.27)], 'stone2', 8, g, cap=False, sharp=.3); lathe(t8, [(1.04 * s, -.27), (1.04 * s, -.22)], 'gold', 8, g, cap=False, sharp=.3); lathe(t8, [(1.05 * s, -.22), (1.06 * s, -.08), (.98 * s, 0), (.9 * s, .005)], 'stone', 8, g, cap=False, sharp=.3); lathe(t8, [(.9 * s, .005), (.885 * s, -.01)], 'gold', 8, g, cap=False, sharp=.3); lathe(t8, [(.885 * s, -.01), (.79 * s, -.02)], 'ring', 8, g, cap=False, sharp=.3); lathe(t8, [(.79 * s, -.02), (.76 * s, -.045), (0, -.045)], 'face', 8, g, cap=False, sharp=.3)
# the market stall
g = 'stall'; box(M(0, .42, 0), (2.1, .84, .9), 'wood', .03, g); [box(M(-.84 + i * .42, .42, .46), (.38, .74, .05), ('wood3', 'wood')[i % 2], .02, g) for i in range(5)]; box(M(0, .88, .04), (2.3, .1, 1.06), 'wood3', .03, g, 2)
for q in (-1, 1): [tube([(q * .98, 0, z), (q * .98, 2.35, z)], .06, 'wood2', g, 7) for z in (-.46, .46)]
for i in range(8):
    x = -1.26 + i * .36; c = 'white' if i % 2 else 'aqua'; pr = [(.92, 2.02), (.9, 2.14), (.45, 2.42), (-.1, 2.62), (-.72, 2.16)]; bm = bmesh.new(); a = [[bm.verts.new((x + e * .36, y, z)) for z, y in pr] for e in (0, 1)]; [bm.faces.new((a[0][k], a[1][k], a[1][k + 1], a[0][k + 1])) for k in range(4)]; bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); put(bm, Matrix(), c, g, sharp=1); plate(M(x + .18, 2.05, .93), [(math.cos(t) * .18, math.sin(t) * .17) for t in np.linspace(math.pi, tau, 6)], .03, c, g, 0)
for i in range(6): bulb(g, -1.1 + i * .44, 2.08, 1.0, i, .06)
for i, c in enumerate(('red', '#7be35a', 'gold', '#4dc8ff', '#ff8ad0')):
    x = -.84 + i * .42
    if i % 2: lathe(M(x, .93, .12), [(.06, 0), (.15, .05), (.16, .2), (.06, .32), (.06, .42), (.08, .44), (0, .44)], c, 10, g)
    else: box(M(x, 1.0, .12), (.36, .14, .5), 'wood2', .02, g); [S(g, x + a, 1.1 + b, .12 + d, .09, .09, .09, c, sub=1) for a, b, d in ((-.09, 0, .12), (.09, 0, .12), (0, .02, -.08), (0, .1, .05), (-.1, 0, -.1), (.1, 0, -.12))]
lathe(M(.55, 1.72, .1), [(.08, 0), (.14, .06), (.14, .28), (.06, .36)], 'glow', 8, g); plate(M(0, 2.7, .1), [(math.cos(a) * .3, math.sin(a) * .3) for a in np.linspace(0, tau, 14, False)], .1, 'gold', g, .03); plate(M(0, 2.7, .17), [(a * .17, b * .17) for a, b in star()], .05, 'red', g, .01)
# treasure chest: lower part, and the lid that turns around z at the origin
g = 'chestB'; box(M(0, .3, 0), (.84, .56, 1.28), 'wood', .03, g); [box(M(.43, .12 + i * .17, 0), (.03, .14, 1.2), ('wood3', 'wood')[i % 2], .01, g) for i in range(3)]
for z in (-.5, .5): box(M(0, .29, z), (.92, .62, .17), 'gold', .03, g, 2); [S(g, .47, y, z, .03, .035, .035, 'wood2', sub=1) for y in (.1, .3, .48)]
box(M(0, .03, 0), (.93, .1, 1.37), 'gold', .03, g, 2); [box(M(a * .42, .59, 0), (.1, .11, 1.36), 'gold', .02, g) for a in (-1, 1)]; [box(M(0, .59, a * .63), (.84, .11, .1), 'gold', .02, g) for a in (-1, 1)]; box(M(.47, .5, 0), (.08, .22, .28), 'gold', .03, g, 2); box(M(0, .57, 0), (.74, .06, 1.16), 'glow', 0, g)
for i in range(30): lathe(M(R.uniform(-.28, .28), .62 + R.uniform(0, .1), R.uniform(-.48, .48), R.uniform(-.8, .8), R.uniform(0, 6)), [(.1, -.018), (.1, .018), (0, .02)], 'gold' if i % 3 else 'glow', 8, g)
for i, c in enumerate(('ruby', 'ice', 'ruby', '#b07cff')): S(g, -.18 + (i % 2) * .34, .73, -.36 + i * .25, .1, .1, .1, c, sub=1)
g = 'chestL'; A = np.linspace(0, math.pi, 9); arc = lambda r, z, o=.44: [(o - math.cos(a) * r, math.sin(a) * r, z) for a in A]
def shell(r, z0, z1, m):
    bm = bmesh.new(); a, b = [bm.verts.new(p) for p in arc(r, z0)], [bm.verts.new(p) for p in arc(r, z1)]; [bm.faces.new((a[i], b[i], b[i + 1], a[i + 1])) for i in range(8)]; bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); put(bm, Matrix(), m, g, sharp=1)
    for z in (z0, z1): bm = bmesh.new(); bm.faces.new([bm.verts.new(p) for p in arc(r, z)]); put(bm, Matrix(), m if r > .44 else 'wood2', g)
shell(.43, -.64, .64, 'wood')
for z in (-.57, 0, .57): shell(.485, z - .09, z + .09, 'gold')
for a in (.55, 1.1, 1.57, 2.05, 2.6): tube([(.44 - math.cos(a) * .435, math.sin(a) * .435, -.62), (.44 - math.cos(a) * .435, math.sin(a) * .435, .62)], .016, 'wood2', g, 4)
box(M(.9, .04, 0), (.1, .1, 1.34), 'gold', .02, g); box(M(.94, -.04, 0), (.1, .34, .26), 'gold', .04, g, 2); S(g, 1.0, -.03, 0, .05, .09, .09, 'b4')
# the cannon looks along +x
g = 'cannon'; P_('pur', '#7a4ac0', '#5a30a0')
for q in (-1, 1):
    w = M(-.1, .45, q * .5, q * tau / 4); lathe(w, [(.34, -.07), (.47, -.07), (.47, .07), (.34, .07)], 'pur', 18, g, cap=False); ring(w, .46, .045, 'gold', g, 18); lathe(w, [(.13, -.1), (.13, .12), (.07, .16), (0, .16)], 'gold', 10, g); [box(w @ M(ry=i / 6 * tau) @ M(0, 0, .22), (.08, .08, .3), 'wood3', .01, g) for i in range(6)]
box(M(-.2, .42, 0), (1.25, .26, .66), 'wood', .04, g, 2); ax = M(-.7, .55, 0, 0, 0, -(tau / 4 - math.atan2(.95, 1.65))); lathe(ax, [(0, -.12), (.26, -.1), (.42, .1), (.43, .5), (.38, 1.3), (.36, 1.7), (.45, 1.74), (.48, 1.8), (.48, 1.98), (.43, 2.03), (.33, 2.03), (.31, 1.7), (0, 1.68)], 'red', 20, g); lathe(ax, [(.3, 1.99), (0, 1.9)], 'dark', 16, g)
for h, r in ((.42, .44), (.92, .415), (1.36, .39)): lathe(ax, [(r - .03, h - .07), (r + .02, h - .05), (r + .02, h + .05), (r - .03, h + .07)], 'gold', 20, g, cap=False)
ring(ax @ M(0, 1.89, 0), .47, .05, 'gold', g, 20); S(g, -.83, .42, 0, .14, .14, .14, 'gold'); plate(ax @ M(0, 1.12, .41, 0, 0, 0), [(a * .19, b * .19) for a, b in star()], .05, 'gold', g, .01)
# the big wheel and its cabins
g = 'wheel'; n = 24; P_('lilac', '#a98af8', '#8a68e0', e=.2)
for z in (-.35, .35):
    w = M(0, 0, z, tau / 4); ring(w, 3, .085, 'lilac', g, 36, 5); ring(w, 1.6, .045, 'steel', g, 24, 4); [tube([(0, 0, z), (math.cos(i / 12 * tau) * 3, math.sin(i / 12 * tau) * 3, z)], .04, 'steel', g, 4) for i in range(12)]
    for i in range(24): a = i / 24 * tau; bulb(g, math.cos(a) * 3.1, math.sin(a) * 3.1, z * 1.1, i, .11)
    for i in range(12): a = (i + .5) / 12 * tau; bulb(g, math.cos(a) * 1.6, math.sin(a) * 1.6, z * 1.15, i, .08)
for i in range(12): a = i / 12 * tau; tube([(math.cos(a) * 3, math.sin(a) * 3, -.35), (math.cos(a) * 3, math.sin(a) * 3, .35)], .05, 'gold', g, 4)
lathe(M(0, 0, 0, tau / 4), [(.3, -.55), (.34, -.5), (.34, .5), (.22, .56), (0, .56)], 'gold', 16, g); plate(M(0, 0, .6), [(a * .3, b * .3) for a, b in star()], .06, 'red', g, .01)
for i, c in enumerate(('#ff64be', '#4fd6ff', '#ffc845')):
    g = f'pod{i}'; tube([(0, .02, 0), (0, -.32, 0)], .035, 'steel', g, 5); lathe(M(0, -1.08, 0), [(.2, 0), (.38, .08), (.44, .2), (.44, .4), (.4, .4), (.36, .16), (0, .14)], c, 14, g); ring(M(0, -.68, 0), .44, .035, 'gold', g, 14); [tube([(math.sin(a) * .4, -.7, math.cos(a) * .4), (math.sin(a) * .4, -.38, math.cos(a) * .4)], .025, 'white', g, 4) for a in (.8, 2.4, 3.9, 5.5)]; lathe(M(0, -.42, 0), [(.54, 0), (.5, .08), (.3, .19), (0, .26)], c, 14, g); lathe(M(0, -.45, 0), [(.5, 0), (.54, .03)], 'white', 14, g, cap=False)
for i, (c, d) in enumerate((('#ff6072', '#ffd45a'), ('#8a68ff', '#6fdcff'))):
    g = f'bal{i}'; n = 20; P_('bc', c, c, e=.3); P_('bd', d, d, e=.3); P_('bw', '#fff4dc', '#fff4dc', e=.3); L = [(.34, 0), (.7, .5), (1.2, 1.15), (1.58, 1.95), (1.62, 2.6), (1.35, 3.25), (.8, 3.72), (0, 3.95)]
    for j in range(n):
        bm = bmesh.new(); v = [[bm.verts.new((math.sin((j + e) / n * tau) * r, 1.3 + y, math.cos((j + e) / n * tau) * r)) for r, y in L] for e in (0, 1)]
        for k in range(7): f = (v[0][k], v[1][k], v[1][k + 1], v[0][k + 1]); bm.faces.new(f)
        bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-4); put(bm, Matrix(), ('bc', 'bc', 'bw', 'bw')[j % 4], g, sharp=2)
    ring(M(0, 3.28, 0), 1.63, .05, 'bd', g, 24); ring(M(0, 1.32, 0), .36, .05, 'gold', g, 16); [S(g, math.sin(a) * 1.64, 3.1, math.cos(a) * 1.64, .16, .2, .1, 'bd', ry=a) for a in np.arange(8) / 8 * tau]
    lathe(M(), [(.36, 0), (.44, .1), (.46, .52), (.4, .52), (.36, .3), (0, .28)], 'wood3', 14, g); ring(M(0, .54, 0), .45, .055, 'wood', g, 14); [ring(M(0, y, 0), .455, .02, 'wood', g, 14, 4) for y in (.18, .34)]; [tube([(math.sin(a) * .42, .52, math.cos(a) * .42), (math.sin(a) * .35, 1.34, math.cos(a) * .35)], .02, 'wood2', g, 4) for a in (.8, 2.35, 3.9, 5.5)]; lathe(M(0, .85, 0), [(.08, 0), (.12, .12), (0, .34)], 'glow', 8, g)
g = 'boulder'; ball(M(), 'rock', g, 3, .1); [S(g, math.cos(i * 2.4) * math.sqrt(1 - v * v) * .86, v * .86, math.sin(i * 2.4) * math.sqrt(1 - v * v) * .86, .27, .24, .27, ('#6cb04a', '#8a8094', '#9a90a4')[i % 3], sub=1) for i, v in enumerate(1 - 2 * (j + .5) / 11 for j in range(11))]
g = 'blades'; lathe(M(0, 0, -.1, tau / 4), [(.26, 0), (.28, .1), (.2, .26), (0, .34)], 'gold', 14, g)
for i in range(4):
    m = M(rz=i * tau / 4); tube([m @ Vector((0, 0, 0)), m @ Vector((3.05, 0, 0))], .075, 'wood', g, 6)
    for j in range(5): box(m @ M(.68 + j * .54, .4, .02), (.05, .8, .05), 'wood3', .01, g)
    [box(m @ M(1.76, y, .02), (2.25, .05, .05), 'wood3', .01, g) for y in (.8, .42)]
    for j in range(4): plate(m @ M(.95 + j * .54, .42, -.02 + .03 * (j % 2)), [(-.27, -.34), (.27, -.34), (.27, .36), (-.27, .36)], .03, ('white', '#ffd2b0')[j % 2], g, 0)
g = 'sail'; bm = bmesh.new(); K = [(-.95, .12, .42), (-.7, .3, .32), (-.2, .4, .24), (.4, .36, .26), (.8, .18, .36), (1.02, .02, .48)]; rw = [[bm.verts.new((x, y0 - (1 - t) * (y0 + .3), q * w * t ** .5)) for q, t in ((-1, 1), (-1, .4), (1, 0), (1, .4), (1, 1))] for x, w, y0 in K]
for a, b in zip(rw, rw[1:]): [bm.faces.new((a[i], a[i + 1], b[i + 1], b[i])) for i in range(4)]
bm.faces.new(rw[0]); bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); put(bm, Matrix(), 'wood3', g, sharp=1); [tube([(x, y0, q * w) for x, w, y0 in K], .035, 'red', g, 5) for q in (-1, 1)]; bm = bmesh.new(); d = [[bm.verts.new((x, .2, q * w * .85)) for q in (-1, 1)] for x, w, _ in K]; [bm.faces.new((a[0], a[1], b[1], b[0])) for a, b in zip(d, d[1:])]; put(bm, Matrix(), 'wood', g); tube([(0, .1, 0), (0, 2.75, 0)], .05, 'wood2', g, 6)
def cloth(pts, m, n=5, belly=.16):
    a, b, c = map(Vector, pts); bm = bmesh.new(); v = {(i, j): bm.verts.new(a + (b - a) * (i / n) + (c - a) * (j / n) + Vector((0, 0, belly * math.sin(math.pi * min(1, (i + j) / n)) * (1 - i / n * .5)))) for i in range(n + 1) for j in range(n + 1 - i)}
    for i in range(n):
        for j in range(n - i): bm.faces.new((v[i, j], v[i + 1, j], v[i, j + 1])); (i + j < n - 1) and bm.faces.new((v[i + 1, j], v[i + 1, j + 1], v[i, j + 1]))
    put(bm, Matrix(), m, g, sharp=2)
cloth(((.06, .5, 0), (.06, 2.6, 0), (1.05, .55, 0)), 'white'); cloth(((-.06, .5, 0), (-.06, 2.3, 0), (-.85, .55, 0)), '#ff7f6a'); plate(M(.2, 2.72, 0), [(-.2, -.1), (.24, 0), (-.2, .1)], .03, 'gold', g, 0)
g = 'dolphin'; P_('dol', '#5f9be0', '#4a80cc'); P_('dolb', '#d4ecff', '#b4d8f8')
p = lambda u: (-1.5 + u * 3, math.sin(u * math.pi) * .5, 0); rr = lambda u: np.interp(u, [0, .12, .3, .5, .68, .8, .84, .93, 1], [.06, .15, .32, .42, .4, .3, .13, .09, .03]); tube([p(u) for u in np.linspace(0, 1, 15)], 1, 'dol', g, 12, taper=rr); tube([(p(u)[0], p(u)[1] - .1, 0) for u in np.linspace(.3, .97, 10)], 1, 'dolb', g, 10, taper=lambda u: rr(.3 + u * .67) * .86)
tube([(.1, .8, 0), (-.05, 1.05, 0), (-.32, 1.22, 0)], .15, 'dol', g, 6, taper=lambda u: 1.1 - u); [tube([(-1.4, .06, 0), (-1.62, .1, q * .25), (-1.95, .16, q * .52)], .1, 'dol', g, 6, taper=lambda u: 1.1 - u * .85) for q in (-1, 1)]
for q in (-1, 1): tube([(.5, .28, q * .3), (.3, .08, q * .55), (.1, -.06, q * .72)], .12, 'dol', g, 6, taper=lambda u: 1.1 - u * .9); S(g, .98, .38, q * .27, .05, .06, .04, 'dark', sub=1)
g = 'gull'; S(g, 0, 0, 0, .27, .13, .13, 'white'); S(g, .24, .06, 0, .1, .1, .1, 'white'); lathe(M(.32, .05, 0, 0, 0, -tau / 4), [(.035, 0), (0, .14)], '#ff9a2a', 6, g)
for q in (-1, 1):
    bm = bmesh.new(); r = [[bm.verts.new(v) for v in (((.13 - k * .02), y, q * z), (-.14 + k * .01, y, q * z))] for k, (y, z) in enumerate(((.03, .08), (.2, .34), (.26, .62), (.18, .92)))]; tip = bm.verts.new((-.08, .08, q * 1.18)); [bm.faces.new((a[0], a[1], b[1], b[0])) for a, b in zip(r, r[1:])]; bm.faces.new((r[-1][0], r[-1][1], tip)); put(bm, Matrix(), 'white', g, sharp=2); S(g, -.06, .12, q * 1.06, .08, .02, .14, 'dark', sub=1)
plate(M(-.3, 0, 0, tau / 4), [(.06, -.05), (-.14, -.1), (-.14, .1), (.06, .05)], .02, 'white', g, 0)
g = 'sheep'; P_('face2', '#5a4a62', '#463a50'); ball(M(0, .55, 0, s=(.38, .34, .46)), 'fur', g, 2)
for i in range(15): v = 1 - 2 * (i + .5) / 15; h = math.sqrt(1 - v * v); a = i * 2.4; S(g, math.cos(a) * h * .3, .56 + v * .26, math.sin(a) * h * .38, .21, .19, .21, 'fur')
S(g, 0, .68, .48, .17, .2, .2, 'face2'); [S(g, x, .88, .4, .12, .1, .12, 'fur', sub=1) for x in (-.1, 0, .1)]
for q in (-1, 1): S(g, q * .09, .73, .645, .05, .06, .03, '#ffffff', sub=1); S(g, q * .088, .73, .67, .025, .035, .02, 'dark', sub=1); S(g, q * .23, .72, .42, .11, .05, .06, 'face2', rz=-q * .4, sub=1); [lathe(M(q * .19, 0, z), [(.065, 0), (.06, .1), (.055, .32)], 'face2', 7, g) for z in (-.22, .22)]
g = 'duck'; S(g, 0, .13, -.02, .24, .19, .33, '#ffe066'); S(g, 0, .44, .2, .18, .18, .18, '#ffe466'); lathe(M(0, .4, .34, tau / 4), [(.09, 0), (.07, .08), (.09, .14), (0, .17)], '#ff8f2a', 8, g); lathe(M(0, .22, -.28, -.9), [(.1, 0), (0, .2)], '#ffd84a', 7, g)
for q in (-1, 1): S(g, q * .2, .17, -.04, .07, .12, .21, '#ffd23c', rz=-q * .2); S(g, q * .09, .5, .34, .03, .04, .025, 'dark', sub=1)
g = 'cup'; lathe(M(), [(.34, 0), (.36, .03), (.36, .12), (.3, .16)], '#c98a18', 18, g); lathe(M(), [(.3, .15), (.13, .24), (.07, .36), (.11, .43), (.07, .5), (.2, .58), (.37, .78), (.43, 1.05), (.44, 1.22), (.47, 1.25), (.46, 1.28), (.4, 1.26), (.36, .9), (0, .7)], 'gold', 20, g); ring(M(0, .98, 0), .435, .03, '#ffeaa0', g, 20); plate(M(0, 1.0, .43, -.1), [(a * .17, b * .17) for a, b in star()], .06, 'ruby', g, .01)
for q in (-1, 1): tube([(q * .38, .72, 0), (q * .6, .74, 0), (q * .7, .92, 0), (q * .66, 1.12, 0), (q * .43, 1.16, 0)], .05, 'gold', g, 7)
g = 'crown'; n = 24; bm = bmesh.new(); H = lambda i: .3 + .36 * max(0, 1 - abs((i % 4) - 2) / 2) ** 1.2 if i % 4 else .28; r = [[bm.verts.new((math.sin(i / n * tau) * q, y(i), math.cos(i / n * tau) * q)) for i in range(n)] for q, y in ((.5, lambda i: 0), (.55, H), (.5, lambda i: H(i) - .01), (.46, lambda i: 0))]
for a, b in zip(r, r[1:]): [bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i])) for i in range(n)]
bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); put(bm, Matrix(), 'gold', g, sharp=.8); ring(M(0, .03, 0), .52, .055, '#ffeaa0', g, 24); lathe(M(), [(.45, .02), (.4, .26), (.22, .4), (0, .44)], 'cloth', 18, g); 
for i in range(6): a = (i * 4 + 2) / n * tau; S(g, math.sin(a) * .56, .72, math.cos(a) * .56, .075, .075, .075, ('ruby', 'ice')[i % 2]); S(g, math.sin(a) * .545, .24, math.cos(a) * .545, .06, .08, .05, ('ice', 'ruby')[i % 2], ry=a, sub=1)
S(g, 0, .5, 0, .09, .09, .09, 'gold')
g = 'goblet'; lathe(M(0, -.24, 0), [(.13, 0), (.13, .02), (.04, .06), (.03, .12), (.055, .15), (.03, .19), (.1, .25), (.165, .36), (.175, .5), (.185, .56), (.16, .56), (.15, .46), (0, .46)], 'gold', 14, g); lathe(M(0, .235, 0), [(.155, 0), (0, .01)], '#c01848', 14, g); [S(g, math.cos(i * 1.257) * .172, .12, math.sin(i * 1.257) * .172, .028, .035, .028, ('ruby', 'ice')[i % 2], sub=1) for i in range(5)]
g = 'cape'; n = 16; RR, YY = [.32, .5, .68, .86, 1.0], [0, -.3, -.65, -1.0, -1.32]; bm = bmesh.new(); C = lambda k, i: (math.sin((-.5 + i / n) * 2.5) * RR[k] * (1 + .05 * math.cos(i * tau / 4) * k / 4), YY[k], -math.cos((-.5 + i / n) * 2.5) * RR[k] * (.62 if k else .8) * (1 + .07 * math.cos(i * tau / 4) * k / 4) + .04); v = [[bm.verts.new(C(k, i)) for i in range(n + 1)] for k in range(5)]; [bm.faces.new((v[k][i], v[k][i + 1], v[k + 1][i + 1], v[k + 1][i])) for k in range(4) for i in range(n)]; put(bm, Matrix(), 'cloth', g, sharp=2)
tube([C(4, i) for i in range(n + 1)], .09, 'fur', g, 7); [tube([C(k, e) for k in range(5)], .08, 'fur', g, 7) for e in (0, n)]; [S(g, *C(4, i), .03, .05, .1, 'dark', sub=1) for i in range(1, n, 2)]
for i in range(16): a = i / 16 * tau; S(g, math.cos(a) * .36, .02 - math.sin(a) * .05, math.sin(a) * .3, .13, .12, .13, 'fur'); i % 2 and S(g, math.cos(a) * .44, .07, math.sin(a) * .38, .035, .045, .035, 'dark', sub=1)
S(g, 0, -.06, .4, .1, .1, .05, 'gold'); S(g, 0, -.06, .44, .05, .05, .03, 'ruby', sub=1)
g = 'cloud'; P_('cl', '#98a2cc', '#8088b4', e=.1); [S(g, x, y, z, r, r * .82, r, 'cl') for x, y, z, r in ((0, 0, 0, .55), (-.55, -.08, 0, .4), (.55, -.06, .05, .42), (.22, .22, -.05, .4), (-.25, .18, .05, .38), (-.85, -.14, 0, .22), (.88, -.12, 0, .24), (0, -.05, .3, .36))]
# simpler twins (_f) for a camera that is far away: built by hand, because a simplifier turns wool into spikes, bands into rags and thin bars into slivers
bead = lambda g, x, y, z, r, c, h=1: lathe(M(x, y, z), [(0, -r * h), (r, 0), (0, r * h)], c, 4, g, sharp=3)
rod = lambda g, a, b, r, c: tube([a, b], r, c, g, 3)
g = 'cannon_f'; lathe(ax, [(0, -.12), (.3, -.08), (.42, .1), (.43, .5), (.36, 1.7), (.48, 1.8), (.48, 1.98), (.33, 2.03)], 'red', 12, g, cap=False); lathe(ax, [(.34, 2.0), (0, 1.9)], 'dark', 12, g); box(M(-.2, .42, 0), (1.25, .26, .66), 'wood', 0, g); S(g, -.83, .42, 0, .14, .14, .14, 'gold', sub=1); plate(ax @ M(0, 1.12, .41), [(a * .19, b * .19) for a, b in star()], .05, 'gold', g, 0)
for h, r in ((.42, .44), (.92, .415), (1.36, .39), (1.89, .48)): lathe(ax, [(r - .03, h - .08), (r + .035, h), (r - .03, h + .08)], 'gold', 12, g, cap=False, sharp=3)
for q in (-1, 1): w = M(-.1, .45, q * .5, q * tau / 4); lathe(w, [(.34, .07), (.34, -.07), (.47, -.07), (.47, .07), (.34, .07)], 'pur', 12, g, cap=False); lathe(w, [(.44, .07), (.49, 0), (.44, -.07)], 'gold', 12, g, cap=False, sharp=3); lathe(w, [(.13, -.08), (.13, .12), (0, .16)], 'gold', 8, g); [box(w @ M(ry=i / 6 * tau), (.08, .08, .72), 'wood3', 0, g) for i in range(3)]
g = 'wheel_f'; W3 = lambda i, n, r, z: (math.cos(i / n * tau) * r, math.sin(i / n * tau) * r, z)
for z in (-.35, .35): w = M(0, 0, z, tau / 4); ring(w, 3, .095, 'lilac', g, 24, 3); ring(w, 1.6, .055, 'steel', g, 16, 3); [rod(g, W3(i, 12, -3, z), W3(i, 12, 3, z), .05, 'steel') for i in range(6)]; [bead(g, *W3(i, 24, 3.1, z * 1.1), .13, f'b{i % 5}') for i in range(24)]; [bead(g, *W3(i + .5, 12, 1.6, z * 1.15), .1, f'b{i % 5}') for i in range(12)]
[rod(g, W3(i, 12, 3, -.35), W3(i, 12, 3, .35), .06, 'gold') for i in range(12)]; lathe(M(0, 0, 0, tau / 4), [(.32, -.55), (.34, .5), (.22, .56), (0, .56)], 'gold', 10, g); plate(M(0, 0, .6), [(a * .3, b * .3) for a, b in star()], .06, 'red', g, 0)
for i, c in enumerate(('#ff64be', '#4fd6ff', '#ffc845')): g = f'pod{i}_f'; rod(g, (0, .02, 0), (0, -.32, 0), .045, 'steel'); lathe(M(0, -1.08, 0), [(.2, 0), (.38, .08), (.44, .2), (.44, .4), (.36, .4), (0, .14)], c, 10, g); lathe(M(0, -.68, 0), [(.43, -.04), (.475, 0), (.42, .035)], 'gold', 10, g, cap=False, sharp=3); [rod(g, (math.sin(a) * .4, -.7, math.cos(a) * .4), (math.sin(a) * .4, -.38, math.cos(a) * .4), .035, 'white') for a in (.8, 2.4, 3.9, 5.5)]; lathe(M(0, -.42, 0), [(.54, 0), (.5, .08), (.3, .19), (0, .26)], c, 10, g)
for i, (c, d) in enumerate((('#ff6072', '#ffd45a'), ('#8a68ff', '#6fdcff'))):
    g = f'bal{i}_f'; n = 20; P_('bc', c, c, e=.3); P_('bd', d, d, e=.3); K = [L[k] for k in (0, 2, 3, 4, 5, 6, 7)]
    for j in range(0, n, 2):
        bm = bmesh.new(); v = [[bm.verts.new((math.sin((j + e) / n * tau) * r, 1.3 + y, math.cos((j + e) / n * tau) * r)) for r, y in K] for e in (0, 1, 2)]; [bm.faces.new((v[e][k], v[e + 1][k], v[e + 1][k + 1], v[e][k + 1])) for e in (0, 1) for k in range(6)]; bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-4); put(bm, Matrix(), ('bc', 'bw')[j // 2 % 2], g, sharp=2)
    ring(M(0, 3.28, 0), 1.63, .06, 'bd', g, 20, 3); ring(M(0, 1.32, 0), .36, .06, 'gold', g, 10, 3); [bead(g, math.sin(a) * 1.64, 3.1, math.cos(a) * 1.64, .15, 'bd', 1.3) for a in np.arange(8) / 8 * tau]; lathe(M(), [(.36, 0), (.45, .1), (.47, .52), (.38, .52), (0, .28)], 'wood3', 10, g); lathe(M(0, .54, 0), [(.45, -.05), (.51, 0), (.42, .05)], 'wood', 10, g, cap=False, sharp=3); [rod(g, (math.sin(a) * .42, .52, math.cos(a) * .42), (math.sin(a) * .35, 1.34, math.cos(a) * .35), .028, 'wood2') for a in (.8, 2.35, 3.9, 5.5)]; bead(g, 0, 1.0, 0, .12, 'glow', 1.4)
g = 'blades_f'; lathe(M(0, 0, -.1, tau / 4), [(.26, 0), (.28, .1), (.2, .26), (0, .34)], 'gold', 8, g)
for i in range(4): m = M(rz=i * tau / 4); tube([m @ Vector((0, 0, 0)), m @ Vector((3.05, 0, 0))], .075, 'wood', g, 4); [box(m @ M(.68 + j * .54, .4, .02), (.05, .8, .05), 'wood3', 0, g) for j in range(5)]; [box(m @ M(1.76, y, .02), (2.25, .05, .05), 'wood3', 0, g) for y in (.8, .42)]; [plate(m @ M(.95 + j * .54, .42, -.02 + .03 * (j % 2)), [(-.27, -.34), (.27, -.34), (.27, .36), (-.27, .36)], .03, ('white', '#ffd2b0')[j % 2], g, 0) for j in range(4)]
g = 'stall_f'; box(M(0, .42, 0), (2.1, .84, .9), 'wood', 0, g); [box(M(-.84 + i * .42, .42, .46), (.38, .74, .05), ('wood3', 'wood')[i % 2], 0, g) for i in range(5)]; box(M(0, .88, .04), (2.3, .1, 1.06), 'wood3', 0, g); [box(M(q * .98, 1.17, z), (.11, 2.34, .11), 'wood2', 0, g) for q in (-1, 1) for z in (-.46, .46)]
for i in range(8):
    x = -1.26 + i * .36; c = 'white' if i % 2 else 'aqua'; pr = [(.92, 2.02), (.9, 2.14), (.45, 2.42), (-.1, 2.62), (-.72, 2.16)]; bm = bmesh.new(); a = [[bm.verts.new((x + e * .36, y, z)) for z, y in pr] for e in (0, 1)]; [bm.faces.new((a[0][k], a[1][k], a[1][k + 1], a[0][k + 1])) for k in range(4)]; bm.faces.new([bm.verts.new((x + .18 + math.cos(t) * .18, 2.05 + math.sin(t) * .17, .93)) for t in np.linspace(math.pi, tau, 6)]); put(bm, Matrix(), c, g, sharp=1)
for i, c in enumerate(('red', '#7be35a', 'gold', '#4dc8ff', '#ff8ad0')):
    x = -.84 + i * .42
    if i % 2: lathe(M(x, .93, .12), [(.06, 0), (.16, .12), (.06, .32), (.07, .44)], c, 6, g)
    else: box(M(x, 1.0, .12), (.36, .14, .5), 'wood2', 0, g); [S(g, x + a, 1.1, .12 + d, .11, .1, .11, c, sub=1) for a, d in ((-.08, .11), (.08, .1), (0, -.09))]
lathe(M(0, 2.7, .1, tau / 4), [(.3, -.05), (.3, .05), (0, .05)], 'gold', 12, g); plate(M(0, 2.7, .17), [(a * .17, b * .17) for a, b in star()], .05, 'red', g, 0)
g = 'sheep_f'; lathe(M(0, .57, 0, s=(.47, .43, .57)), [(0, -.98), (.5, -.86), (.88, -.5), (1.0, 0), (.88, .5), (.5, .86), (0, .98)], 'fur', 16, g, f=lambda a, y: 1 + .05 * math.cos(a * 8 + (y > .2) * math.pi + (y < -.2) * math.pi), sharp=3)
S(g, 0, .68, .5, .17, .2, .19, 'face2'); S(g, 0, .88, .42, .2, .11, .14, 'fur', sub=1)
for q in (-1, 1): S(g, q * .23, .72, .45, .12, .055, .07, 'face2', rz=-q * .4, sub=1); [lathe(M(q * .2, 0, z), [(.075, 0), (.075, .3)], 'face2', 6, g) for z in (-.24, .24)]
g = 'duck_f'; S(g, 0, .14, -.02, .25, .19, .34, '#ffe066'); S(g, 0, .44, .2, .18, .18, .18, '#ffe466'); lathe(M(0, .4, .34, tau / 4), [(.1, 0), (.08, .1), (0, .17)], '#ff8f2a', 6, g); lathe(M(0, .22, -.28, -.9), [(.1, 0), (0, .2)], '#ffd84a', 5, g)
O = [join(k) for k in list(PARTS)]
def packed(objs, path):
    """place 16 bit, normal and paint 8 bit; the fourth paint value says how much a point shines by itself"""
    import struct; H = {}; D = bytearray()
    for o in objs:
        me = o.data; me.calc_loop_triangles(); n = len(me.loops); vi = np.empty(n, 'i'); me.loops.foreach_get('vertex_index', vi); co = np.empty(len(me.vertices) * 3, 'f'); me.vertices.foreach_get('co', co); T = lambda a: np.stack([a[:, 0], a[:, 2], -a[:, 1]], 1); p = T(co.reshape(-1, 3))[vi]; nr = np.empty(n * 3, 'f'); me.corner_normals.foreach_get('vector', nr); nr = T(nr.reshape(-1, 3)); c = np.empty(n * 4, 'f'); me.color_attributes['Color'].data.foreach_get('color', c); c = np.clip(c.reshape(-1, 4), 0, 1); c = np.where(c <= .0031308, c * 12.92, 1.055 * np.maximum(c, 1e-9) ** (1 / 2.4) - .055)
        lt = np.empty(len(me.polygons), 'i'); me.polygons.foreach_get('loop_total', lt); fm = np.empty(len(me.polygons), 'i'); me.polygons.foreach_get('material_index', fm); e = np.array([m.get('e', 0) for m in me.materials])[np.repeat(fm, lt)]
        lo, hi = p.min(0), p.max(0); q = np.concatenate([np.round((p - lo) / np.maximum(hi - lo, 1e-6) * 65535), np.round(nr * 24) / 24 * 127, np.round(c[:, :3] * 85) * 3, e[:, None] * 255], 1).round().astype('i'); V, inv = np.unique(q, axis=0, return_inverse=True); inv = inv.ravel(); tl = np.empty(len(me.loop_triangles) * 3, 'i'); me.loop_triangles.foreach_get('loops', tl); I = inv[tl]; _, f = np.unique(I, return_index=True); od = I[np.sort(f)]; bk = np.empty(len(V), 'i'); bk[od] = np.arange(len(od)); V = V[od]; I = bk[I]; assert len(V) < 65536
        while len(D) % 4: D.append(0)
        H[o.name] = [len(D), len(V), len(I), [round(float(v), 4) for v in lo], [round(float(v), 4) for v in hi]]; r = np.zeros(len(V), np.dtype([('p', '<u2', 4), ('n', 'i1', 4), ('c', 'u1', 4)])); r['p'][:, :3] = V[:, :3]; r['n'][:, :3] = V[:, 3:6]; r['c'] = V[:, 6:]; D += r.tobytes() + I.astype('<u2').tobytes()
    j = json.dumps(H, separators=(',', ':')).encode(); j += b' ' * (-len(j) % 4); pathlib.Path(path).write_bytes(struct.pack('<I', len(j)) + j + bytes(D)); print(path, len(D) >> 10, 'KB', {k: h[2] // 3 for k, h in H.items()})
for o in O: kit.shade(o, 24, .7)
for o in O[:]:      # flat shapes simplify well by themselves
    if k := {'tile': 84, 'chestB': 500}.get(o.name): q = o.copy(); q.data = o.data.copy(); q.name = o.name + '_f'; sc.collection.objects.link(q); kit.thin(q, k); O.append(q)
packed(O, OUT + '/actors.bin')
if len(sys.argv) > 2:
    for i, o in enumerate(O): o.location = TO @ Vector(((i % 8) * 4.2 - 15, 0 if i % 8 < 9 else 0, (i // 8) * 6 - 6)); 
    m = bpy.data.materials.new('v'); m.use_nodes = True; k = N(m); k.n.clear(); b = k.add('BsdfPrincipled', {'Base Color': k.add('Attribute', attribute_name='Color').outputs[0], 'Roughness': .7}); k.l.new(b.outputs[0], k.add('OutputMaterial').inputs[0])
    for o in O: o.data.materials.clear(); o.data.materials.append(m)
    sun((-.58, .7, .42), '#ffedc8', 3, .05); shine(True, True); kit.look((0, 17, 24), (0, .5, 0), 40, OUT + '/v_actors', 1600, 900, 1, 24)
