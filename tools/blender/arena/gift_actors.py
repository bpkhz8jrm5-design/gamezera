"""ZERA! GIFT: everything that moves (presents, snowmen, penguin postman, thief goblin, mail airship, avalanche ball).   python gift_actors.py out_dir
Lit by the game, so only their paint and the soft dark in the creases is stored (vertex colours)."""
import sys, os, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit; from kit import *
OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True); sc = start(); tau = math.tau
def c(h, kind='plain'):
    if h + kind not in kit.MATS: mat(h + kind, h, h, kind)
    return h + kind
WH, BK, OR, RD, GD, BL, WD, GR, GR2, TL, CR = map(c, ('#f6f9ff', '#1d1b26', '#ff8a1f', '#d8302f', '#ffc53a', '#2f62c4', '#7a4a28', '#74bd3c', '#559a2c', '#1c8f96', '#f8e8c8'))
S = lambda g, x, y, z, a, b, d, m, rz=0, rx=0, sub=2: ball(M(x, y, z, rx, 0, rz, (a, b, d)), m, g, sub)
def bow(m, col, g, s=1):
    for q in (-1, 1): lathe(m @ M(q * .02 * s, .02 * s, 0, 0, 0, -q * 1.15), [(.02 * s, 0), (.1 * s, .1 * s), (.125 * s, .22 * s), (.09 * s, .31 * s), (0, .33 * s)], col, 9, g, sharp=1.5); box(m @ M(q * .16 * s, -.02 * s, .15 * s, .15, q * .8), (.12 * s, .03 * s, .3 * s), col, .012, g)
    ball(m @ M(0, .06 * s, 0, s=.075 * s), col, g, 1)
for i, (a, b, d) in enumerate((('#22a565', '#ffd23f', '#ff3b3b'), ('#1597a0', '#ffe08a', '#ff4a3a'), ('#e02f3e', '#ffd23f', '#2fc268'), ('#ffb912', '#fff3c0', '#ff3b3b'))):
    g = f'gift{i}'; a, b, d = c(a + ''), c(b), c(d); m = M()
    box(m @ M(0, .38, 0), (1, .76, 1), a, .05, g, 2); box(m @ M(0, .84, 0), (1.12, .2, 1.12), a, .05, g, 2)
    for r in (0, tau / 4): box(m @ M(0, .38, 0, 0, r), (.21, .765, 1.03), b, .015, g); box(m @ M(0, .845, 0, 0, r), (.23, .215, 1.15), b, .015, g)
    bow(m @ M(0, .95, 0), d, g, 1.15)
# snowman postman: body and head apart, the head follows the players
g = 'manb'; S(g, 0, .6, 0, .84, .7, .8, WH, sub=3); S(g, 0, 1.52, 0, .61, .56, .58, WH, sub=3)
for y in (1.28, 1.6): S(g, 0, y, .565, .065, .065, .05, BK, sub=1)
for s in (-1, 1): tube([(s * .5, 1.6, .05), (s * .82, 1.72, .08), (s * 1.18, 1.95, .1)], .05, WD, g, 6, taper=lambda u: 1.1 - .4 * u); tube([(s * 1.02, 1.85, .09), (s * 1.08, 2.08, .16)], .03, WD, g, 5); ball(M(s * 1.2, 1.97, .1, s=(.14, .15, .14)), RD, g, 2)
tube([(math.sin(a) * .43, 1.98, math.cos(a) * .43) for a in [i / 18 * tau for i in range(18)]], .13, RD, g, 8, closed=True); box(M(.24, 1.68, .53, -.18, 0, .15), (.2, .58, .09), RD, .035, g); 
for k in range(3): box(M(.24 + .02 * k, 1.5 + k * .16, .575 - k * .02, -.18, 0, .15), (.205, .05, .06), CR, .015, g)
box(M(-.52, 1.05, .55, 0, -.55), (.6, .44, .22), WD, .05, g, 2); box(M(-.54, 1.16, .63, .1, -.55), (.62, .22, .14), OR, .04, g); ball(M(-.58, 1.08, .73, s=.05), GD, g, 1); tube([(-.2, 1.9, .42), (-.4, 1.5, .55), (-.74, 1.2, .42)], .03, WD, g, 5); box(M(-.62, 1.33, .52, 0, -.5, .2), (.3, .2, .03), CR, .008, g)
g = 'manh'; S(g, 0, .38, 0, .47, .44, .45, WH, sub=3)
for s in (-1, 1): S(g, s * .165, .47, .39, .062, .085, .045, BK); S(g, s * .15, .5, .43, .02, .025, .015, WH, sub=1); S(g, s * .29, .33, .34, .08, .05, .03, '#ff8a1f' if 0 else RD, sub=1)
lathe(M(0, .36, .4, tau / 4), [(.085, 0), (.075, .12), (.04, .32), (0, .46)], OR, 9, g, sharp=1.5)
for i in range(-2, 3): S(g, i * .085, .19 + abs(i) * .03, .41, .03, .03, .022, BK, sub=1)
lathe(M(0, .68, -.02), [(.36, 0), (.37, .08), (.47, .2), (.45, .27), (0, .31)], BL, 18, g, sharp=.9); lathe(M(0, .68, -.02), [(.375, -.01), (.385, .08)], GD, 18, g); S(g, 0, .69, .28, .33, .035, .22, BK, rx=.15); plate(M(0, .85, .43, -.12), star(.11, .05), .04, GD, g, .01)
# penguin postman
g = 'pen'; PB = c('#28345e'); S(g, 0, .72, 0, .54, .68, .48, PB, sub=3); S(g, 0, .66, .13, .44, .56, .39, WH, sub=3); S(g, 0, 1.43, .02, .42, .4, .4, PB, sub=3)
for s in (-1, 1): S(g, s * .15, 1.4, .19, .2, .22, .22, WH); S(g, s * .15, 1.47, .395, .055, .08, .035, BK); S(g, s * .135, 1.505, .425, .02, .025, .012, WH, sub=1); S(g, s * .27, 1.32, .33, .07, .045, .03, c('#ff9db0') if s < 0 else '#ff9db0', sub=1); S(g, s * .57, .78, 0, .1, .44, .23, PB, s * .55); S(g, s * .22, .08, .17, .21, .085, .3, OR)
lathe(M(0, 1.33, .36, tau / 4), [(.13, 0), (.1, .1), (.04, .23), (0, .26)], OR, 9, g, sharp=1.5); tube([(math.sin(a) * .37, 1.09, math.cos(a) * .36 + .02) for a in [i / 16 * tau for i in range(16)]], .09, RD, g, 7, closed=True); box(M(.17, .88, .47, -.1, 0, .2), (.17, .4, .07), RD, .03, g)
box(M(0, .86, -.5), (.74, .6, .3), c('#a8622e'), .08, g, 2); box(M(0, 1.02, -.62), (.78, .26, .12), OR, .04, g); ball(M(0, .9, -.69, s=.05), GD, g, 1); lathe(M(0, 1.74, -.02, -.08), [(.33, 0), (.34, .07), (.4, .16), (.38, .21), (0, .24)], RD, 16, g, sharp=.9); S(g, 0, 1.755, .28, .3, .03, .19, BK); plate(M(0, 1.87, .38, -.2), star(.09, .042), .03, GD, g, .008)
# thief goblin, his sack and a leg
g = 'gob'; S(g, 0, .62, 0, .42, .44, .38, c('#8a5430'), sub=3); S(g, 0, 1.18, .04, .47, .4, .42, GR, sub=3); tube([(math.sin(a) * .41, .5, math.cos(a) * .37) for a in [i / 16 * tau for i in range(16)]], .05, WD, g, 6, closed=True); box(M(0, .5, .38), (.16, .13, .05), GD, .02, g)
for s in (-1, 1):
    lathe(M(s * .34, 1.24, 0, 0, 0, -s * 1.3, (1, 1, .45)), [(.17, 0), (.15, .22), (.08, .5), (0, .74)], GR, 9, g, sharp=1.5); lathe(M(s * .42, 1.27, .04, 0, 0, -s * 1.3, (.6, .7, .4)), [(.15, 0), (.12, .25), (0, .6)], c('#e58a86') if s < 0 else '#e58a86', 7, g, sharp=1.5)
    S(g, s * .17, 1.27, .33, .14, .16, .11, WH); S(g, s * .155, 1.25, .425, .065, .08, .04, BK); S(g, s * .14, 1.28, .455, .02, .025, .012, WH, sub=1); box(M(s * .18, 1.44, .36, -.2, 0, s * .4), (.24, .05, .08), GR2, .02, g); S(g, s * .47, .74, .14, .13, .13, .13, GR); lathe(M(s * .13, 1.0, .4, 0, 0, 0), [(.035, -.0), (0, .11)], WH, 6, g)
S(g, 0, 1.13, .47, .09, .085, .14, GR2); tube([(-.2, 1.0, .4), (-.08, .95, .44), (.08, .95, .44), (.22, 1.03, .39)], .022, BK, g, 5); tube([(0, 1.45, 0), (0, 1.66, -.04), (.05, 1.88, -.14), (.17, 1.98, -.3), (.24, 1.86, -.42)], .4, RD, g, 12, taper=lambda u: 1 - .86 * u); tube([(math.sin(a) * .38, 1.46, math.cos(a) * .36) for a in [i / 16 * tau for i in range(16)]], .085, WH, g, 7, closed=True); S(g, .25, 1.82, -.44, .11, .11, .11, WH)
g = 'sack'; SK = c('#c08a48', kind='plain'); S(g, 0, 0, 0, .57, .6, .52, SK, sub=3); lathe(M(0, .5, .05), [(.24, 0), (.16, .1), (.27, .26), (.2, .25), (0, .14)], SK, 12, g, sharp=1.5); tube([(math.sin(a) * .18, .6, math.cos(a) * .18 + .05) for a in [i / 12 * tau for i in range(12)]], .045, RD, g, 6, closed=True); box(M(-.2, -.02, -.5, .1, 0, .3), (.3, .3, .06), OR, .03, g)
g = 'leg'; lathe(M(0, -.26, 0), [(.085, 0), (.1, .28)], GR2, 8, g); S(g, 0, -.24, .06, .13, .09, .2, WD); S(g, 0, -.2, .27, .055, .055, .055, GD, sub=1)
# the mail airship and its propeller
g = 'ship'; n = 24
for k in range(8):
    bm = bmesh.new(); rows = []
    for i in range(13): u = i / 12; x = -2.5 + 5 * u; r = 1.04 * max(0, 1 - abs(2 * u - 1) ** 2.4) ** .55; rows.append([bm.verts.new((x, 1.5 + math.cos((k + j / 4) / 8 * tau) * r * (1 + .04 * math.sin(j / 4 * math.pi)), math.sin((k + j / 4) / 8 * tau) * r * (1 + .04 * math.sin(j / 4 * math.pi)))) for j in range(5)])
    for a, b in zip(rows, rows[1:]):
        for j in range(4): bm.faces.new((a[j], b[j], b[j + 1], a[j + 1]))
    bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-4); bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    if bm.faces: f = bm.faces[len(bm.faces) // 2]; bm.normal_update(); q = f.calc_center_median() - Vector((0, 1.5, 0)); [x.normal_flip() for x in bm.faces] if f.normal.dot(q) < 0 else 0
    put(bm, M(), RD if k % 2 else CR, g, sharp=2)
for x in (-1.3, 0, 1.3): r = 1.04 * (1 - abs(x / 2.5) ** 2.4) ** .55 + .03; tube([(x, 1.5 + math.cos(a) * r, math.sin(a) * r) for a in [i / 24 * tau for i in range(24)]], .055, GD, g, 6, closed=True)
box(M(.1, .1, 0), (1.8, .52, .84), c('#b0703c'), .12, g, 2); box(M(.1, .4, 0), (1.95, .1, .98), GD, .035, g); S(g, 2.5, 1.5, 0, .14, .16, .16, GD)
for s in (-1, 1):
    for x in (-.5, .1, .7): lathe(M(x, .14, s * .42, s * tau / 4), [(.19, -.02), (.19, .03), (.13, .04)], GD, 12, g); lathe(M(x, .14, s * .43, s * tau / 4), [(.135, 0), (.12, .035)], c('#ffe79a') if s < 0 and x < 0 else '#ffe79a', 12, g)
    for x in (-.7, .9): tube([(x, .4, s * .4), (x, .72, s * .5)], .03, WD, g, 5)
    plate(M(-2.05, 1.5 + s * .72, 0, 0, 0, 0), [(.45, -.3 * s), (.1, .34 * s), (-.5, .38 * s), (-.42, -.3 * s)][::s], .09, TL, g); plate(M(-2.05, 1.5, s * .72, tau / 4 * s), [(.45, -.3), (.1, .34), (-.5, .38), (-.42, -.3)], .09, TL, g)
    box(M(.2, 1.5, s * 1.05, 0, 0 if s > 0 else math.pi), (.9, .56, .05), CR, .02, g); 
    for q in (-1, 1): box(M(.2 + q * .2, 1.58, s * 1.085, 0, 0, q * -.5), (.5, .045, .03), RD, .01, g)
g = 'prop'
for i in range(3): q = M(0, 0, 0, i * tau / 3); box(q @ M(0, .34, 0, 0, .5), (.05, .6, .17), GD, .025, g)
S(g, 0, 0, 0, .1, .1, .1, RD)
# the avalanche ball: packed snow with twigs and a hat it swallowed on the way
g = 'big'; bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=4, radius=1)
for v in bm.verts: p = v.co.copy(); v.co *= .97 + .09 * noise.noise(p * 1.7) + .05 * noise.noise(p * 4.5) + .06 * max(0, noise.noise(p * 2.6 + Vector((9, 0, 0))))
put(bm, M(), c('#ffffff', kind='snow'), g, sharp=2); tube([(.6, .6, .3), (.9, .85, .4), (1.0, 1.15, .35)], .045, WD, g, 5); tube([(-.7, -.5, .4), (-1.05, -.6, .65)], .045, WD, g, 5); lathe(M(-.35, .8, -.45, -.5, 0, .5), [(.42, 0), (.42, .05), (.27, .06), (.25, .42), (0, .43)], BK, 14, g, sharp=.6); lathe(M(-.35, .8, -.45, -.5, 0, .5), [(.275, .07), (.27, .16)], RD, 14, g)
O = [join(g) for g in list(PARTS)]
for o in O: kit.shade(o, 48, .75); print(o.name, sum(len(p.vertices) - 2 for p in o.data.polygons))
export(O, OUT + '/actors.glb', colors=True)
