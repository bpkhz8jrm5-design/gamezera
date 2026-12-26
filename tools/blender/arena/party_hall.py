"""ZERA! PARTY: the throne room of the last scene, one mesh with all its light in one picture.   python party_hall.py out_dir [quality] [view]"""
import sys, os, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit; from kit import *
OUT = sys.argv[1]; Q = float(sys.argv[2]) if len(sys.argv) > 2 else 1; os.makedirs(OUT, exist_ok=True); sc = start(); tau = math.tau; G = 'static'
mat('m0', '#f4e8d4', '#dccab0', 'stone', rough=.35, spec=.5); mat('m1', '#a98ac8', '#8a6cac', 'stone', rough=.35, spec=.5); mat('gold', '#f0b840', '#d08a20', rough=.4, glow=.03); mat('stone', '#ffeed2', '#d8c09a', 'stone'); mat('stone2', '#d9c29c', '#b0966e', 'stone')
mat('wall', '#7a56b0', '#5f4094', 'stone'); mat('wall2', '#63449a', '#4c3280', 'stone'); mat('dome', '#4a3a92', '#3a2c78', 'plain'); mat('red', '#b01c34', '#8c1228', 'cloth'); mat('blue', '#3f7be8', '#2c5cc0', 'cloth'); mat('velvet', '#b01c34', '#8c1228', 'cloth'); mat('fire', '#ffb850', glow=3); mat('coin', '#ffd050', '#e8a028', glow=.12); mat('ruby', '#ff4f6e', glow=.7); mat('ice', '#5fdcff', glow=.7); mat('white', '#fffaf0', '#efe6d8'); mat('green', '#5fb04a', '#3f8a3a')
GL = ['#ffd24a', '#ff7f4d', '#ff5fa2', '#9a70ff', '#4db8ff', '#5fe0a0']
for i, c in enumerate(GL): mat(f'g{i}', c, glow=.75)
mat('sunm', '#fff0a8', glow=1.3)
# floor of two marbles with golden diamonds, the carpet with its golden edges
for i in range(-12, 12):
    for j in range(-9, 13): box(M(i * 1.3 + .65, -.15, j * 1.3 + .65), (1.285, .3, 1.285), ('m0', 'm1')[(i + j) & 1], 0)
[plate(M(i * 1.3, .012, j * 1.3, -tau / 4), [(.19, 0), (0, .19), (-.19, 0), (0, -.19)], .02, 'gold', G, 0) for i in range(-11, 12) for j in range(-3, 12) if abs(i) > 1 and (i + j) % 2 == 0]
box(M(0, .02, 5.6), (2.9, .08, 21.4), 'red', .02); [box(M(q * 1.52, .03, 5.6), (.16, .1, 21.4), 'gold', .02) for q in (-1, 1)]; [plate(M(0, .068, 14 - i * 2.2, -tau / 4), [(a * .42, b * .42) for a, b in star(1, .4, 8)], .02, 'gold', G, 0) for i in range(9)]
ST = [(7.4, .34, -4.2), (6.6, .68, -4.9), (5.8, 1.02, -5.6), (5, 1.36, -6.3), (4.3, 1.7, -7)]
for w, y, z in ST:
    box(M(0, y / 2, (z - 12) / 2), (w * 2, y, z + 12), 'stone', .03); box(M(0, y - .05, z + .02), (w * 2 + .08, .11, .14), 'gold', .03, seg=2); box(M(0, y - .16, z + .06), (2.9, .36, .12), 'red', .03); box(M(0, y + .01, z - .36), (2.9, .04, .8), 'red', .01)
box(M(0, 1.72, -8.7), (2.9, .04, 3.2), 'red', .01)
# walls with niches between half columns, a cornice, a vault with golden ribs and stars
box(M(0, 6.5, -12.1), (31.6, 13, .5), 'wall', 0)
for q in (-1, 1): box(M(q * 15.7, 6.5, 3), (.5, 13, 31), 'wall', 0)
WL = [(M(x, 0, -11.85), 1) for x in (-13, -8.2, 8.2, 13)] + [(M(q * 15.45, 0, z, 0, -q * tau / 4), 1) for q in (-1, 1) for z in (-9.6, -4.5, 1.5, 7.5, 13.5)]
for m, _ in WL:
    arc = [(-1.5, 1.2), (1.5, 1.2), (1.5, 7)] + [(math.cos(a) * 1.5, 7 + math.sin(a) * 1.5) for a in np.linspace(.2, math.pi - .2, 9)] + [(-1.5, 7)]
    plate(m @ M(0, 0, .04), arc, .1, 'wall2', G, 0); tube([m @ Vector((x, y, .14)) for x, y in arc], .13, 'gold', G, 6, closed=True); plate(m @ M(0, 5.4, .16), [(a * .85, b * .85) for a, b in star(1, .55, 8)], .1, 'gold', G, .02); ball(m @ M(0, 5.4, .28, s=(.3, .3, .16)), 'ice' if m[0][3] * m[2][3] > 0 else 'ruby', G, 2)
for x in (-10.6, -5.2, 5.2, 10.6): lathe(M(x, 0, -11.9), [(.6, 0), (.6, .5), (.42, .7), (.38, 10.4), (.6, 10.9), (.6, 11.3)], 'stone', 12)
for q in (-1, 1): [lathe(M(q * 15.55, 0, z), [(.6, 0), (.6, .5), (.42, .7), (.38, 10.4), (.6, 10.9), (.6, 11.3)], 'stone', 12) for z in (-7, -1.5, 4.5, 10.5)]
box(M(0, .42, -11.75), (31, .84, .3), 'stone2', .04); box(M(0, .9, -11.72), (31, .14, .36), 'gold', .04); box(M(0, 11.4, -11.7), (31, .5, .6), 'stone', .06); box(M(0, 11.75, -11.66), (31, .16, .76), 'gold', .04)
for q in (-1, 1): box(M(q * 15.4, .42, 3), (.3, .84, 30), 'stone2', .04); box(M(q * 15.36, .9, 3), (.36, .14, 30), 'gold', .04); box(M(q * 15.35, 11.4, 3), (.6, .5, 30), 'stone', .06); box(M(q * 15.3, 11.75, 3), (.76, .16, 30), 'gold', .04)
bm = bmesh.new(); V = [[bm.verts.new((math.cos(a) * 15.6, 11.8 + math.sin(a) * 4.6, z)) for a in np.linspace(0, math.pi, 17)] for z in (-12, 0, 18)]; [bm.faces.new((a[i], a[i + 1], b[i + 1], b[i])) for a, b in zip(V, V[1:]) for i in range(16)]; put(bm, Matrix(), 'dome', G, sharp=2)
bm = bmesh.new(); bm.faces.new([bm.verts.new((math.cos(a) * 15.6, 11.8 + math.sin(a) * 4.6, -12)) for a in np.linspace(0, math.pi, 17)]); put(bm, Matrix(), 'dome', G)
for z in (-11.8, -7.5, -1.5, 4.5, 10.5): tube([(math.cos(a) * 15.4, 11.8 + math.sin(a) * 4.5, z) for a in np.linspace(0, math.pi, 17)], .22, 'gold', G, 6)
for i in range(46): a = R.uniform(.25, math.pi - .25); plate(M(math.cos(a) * 15.35, 11.8 + math.sin(a) * 4.45, R.uniform(-11, 12), tau / 4 + 0, 0, 0), [(p * .24, q * .24) for p, q in star()], .03, 'coin', G, 0)
# the great window: a rose of coloured glass
c = Vector((0, 7.6, -11.72)); pt = lambda t, r, z=0: c + Vector((math.cos(t) * r, math.sin(t) * r, z))
def pane(a0, a1, r0, r1, m, n=3):
    bm = bmesh.new(); T = np.linspace(a0, a1, n + 1); lo, hi = [bm.verts.new(pt(t, r0)) for t in T], [bm.verts.new(pt(t, r1)) for t in T]; [bm.faces.new((lo[i], hi[i], hi[i + 1], lo[i + 1])) for i in range(n)]; put(bm, Matrix(), m, G)
for i in range(12):
    a = i / 12 * tau; pane(a, a + tau / 12, .95, 2.35, f'g{i % 6}'); pane(a + tau / 24, a + tau / 8, 2.35, 3.7, f'g{(i + 3) % 6}'); tube([pt(a, .95, .08), pt(a, 2.35, .08)], .06, 'gold', G, 5); tube([pt(a + tau / 24, 2.35, .08), pt(a + tau / 24, 3.7, .08)], .06, 'gold', G, 5); ball(M(*pt(a + tau / 24, 3.02, .1), s=(.2, .2, .1)), 'sunm', G, 2)
pane(0, tau, .02, .95, 'sunm', 24)
for r, t in ((.95, .09), (2.35, .09), (3.78, .24), (4.2, .1)): tube([pt(i / 40 * tau, r, .1) for i in range(40)], t, 'gold' if r != 4.2 else 'stone', G, 7, closed=True)
[ball(M(*pt(i / 12 * tau, 3.98, .16), s=.14), 'ruby' if i % 2 else 'ice', G, 1) for i in range(12)]
# the throne: a carved golden frame, red velvet with buttons, lions' paws, a sun behind the head
T = M(0, 1.7, -9.4)
box(T @ M(0, .16, 0), (2.7, .32, 2.0), 'gold', .08, seg=2); box(T @ M(0, .6, 0), (2.3, .7, 1.7), 'gold', .06, seg=2); plate(T @ M(0, .56, .87), [(.75, -.2), (.75, .2), (-.75, .2), (-.75, -.2)], .05, 'velvet', G, .02); ball(T @ M(0, .56, .92, s=(.2, .2, .1)), 'ice', G, 2)
box(T @ M(0, 1.03, .06), (1.75, .2, 1.52), 'velvet', .09, seg=3)
bk = [(-1.25, .4), (1.25, .4), (1.2, 3.6)] + [(math.cos(a) * 1.2, 3.6 + math.sin(a) * 1.15) for a in np.linspace(.15, math.pi - .15, 11)] + [(-1.2, 3.6)]; plate(T @ M(0, 0, -.88), bk, .34, 'gold', G, .06); plate(T @ M(0, 0, -.68), [(x * .72, 1.1 + (y - .4) * .74) for x, y in bk], .12, 'velvet', G, .05); tube([T @ Vector((x * .76, 1.06 + (y - .4) * .76, -.62)) for x, y in bk], .06, 'coin', G, 6, closed=True)
[ball(T @ M((-.5 + i * .5) * (1 if j % 2 else .7), 1.65 + j * .52, -.6, s=(.07, .07, .05)), 'coin', G, 1) for j in range(5) for i in range(3)]
for i in range(15): a = (i - 7) / 7 * 1.75; r = 1.35; lathe(T @ M(math.sin(a) * r, 3.7 + math.cos(a) * r, -.9, 0, 0, -a), [(.12, 0), (.09, .3), (0, .95 if i % 2 == 0 else .6)], 'gold', 6); i % 2 or ball(T @ M(math.sin(a) * 2.38, 3.7 + math.cos(a) * 2.38, -.9, s=.1), ('ruby', 'ice')[i // 2 % 2], G, 1)
ball(T @ M(0, 4.42, -.62, s=(.27, .32, .16)), 'ruby', G, 2)
for q in (-1, 1):
    box(T @ M(q * 1.12, 1.2, 0), (.26, .56, 1.5), 'gold', .06, seg=2); box(T @ M(q * 1.12, 1.58, .04), (.36, .14, 1.55), 'velvet', .06, seg=2); lathe(T @ M(q * 1.12, 1.56, .88, 0, 0, tau / 4), [(.2, -.2), (.24, -.12), (.24, .12), (.2, .2)], 'gold', 14); ball(T @ M(q * 1.33, 1.56, .88, s=(.06, .12, .12)), 'ruby', G, 1); lathe(T @ M(q * 1.12, 0, .86), [(.24, 0), (.2, .14), (.13, .3), (.13, 1.2), (.2, 1.35)], 'gold', 12); lathe(T @ M(q * 1.4, .3, -.86), [(.22, 0), (.15, .2), (.15, 3.4), (.25, 3.55), (.25, 3.7), (.1, 3.8), (.2, 4.0), (.16, 4.2), (0, 4.6)], 'gold', 12); ball(T @ M(q * 1.4, 4.98, -.86, s=.14), 'ruby', G, 1)
# columns with banners, garlands between them
for q in (-1, 1):
    for z in (-7.5, -1.5, 4.5, 10.5):
        lathe(M(q * 10.4, 0, z), [(1.05, 0), (1.05, .3), (.95, .4), (.95, .6), (.78, .75)], 'gold', 20); lathe(M(q * 10.4, 0, z), [(.72, .7), (.72, 1.0), (.64, 9.4)], 'stone', 20, cap=False); lathe(M(q * 10.4, 0, z), [(.66, 9.3), (.74, 9.5), (.7, 9.7), (.8, 10.1), (1.12, 10.5), (1.12, 10.9), (.9, 11), (.9, 11.8)], 'gold', 20); [tube([(q * 10.4 + math.cos(a) * .68, 1, z + math.sin(a) * .68), (q * 10.4 + math.cos(a) * .62, 9.35, z + math.sin(a) * .62)], .05, 'stone2', G, 4) for a in np.arange(10) / 10 * tau]
        tube([(q * 10.4 + math.cos(a * 2.2) * .74, 1.2 + a, z + math.sin(a * 2.2) * .74) for a in np.linspace(0, 8, 30)], .06, 'green', G, 5); [ball(M(q * 10.4 + math.cos(a * 2.2) * .82, 1.2 + a, z + math.sin(a * 2.2) * .82, s=.12), 'white' if i % 2 else 'ruby', G, 1) for i, a in enumerate(np.linspace(.3, 7.8, 13))]
        cl = 'red' if z < -5 or z == 4.5 else 'blue'; x0 = q * 9.0; bm = bmesh.new(); n = 7; row = [[bm.verts.new((x0 - .95 + i / 6 * 1.9, 8.8 - k / n * (4.7 + (.8 if i == 3 else .4 if i in (2, 4) else 0) * (k == n)), z + .95 + .12 * math.sin(k * 1.1 + i * .9))) for i in range(7)] for k in range(n + 1)]; [bm.faces.new((row[k][i], row[k + 1][i], row[k + 1][i + 1], row[k][i + 1])) for k in range(n) for i in range(6)]; put(bm, Matrix(), cl, G, sharp=2)
        tube([(x0 - 1.15, 8.84, z + .95), (x0 + 1.15, 8.84, z + .95)], .08, 'gold', G, 7); tube([(x0 - .2, 8.84, z + .95), (q * 10.2, 9.6, z + .2)], .05, 'gold', G, 5); plate(M(x0, 6.5, z + 1.12), [(a * .5, b * .5) for a, b in star()], .07, 'gold', G, .02); tube([Vector(v.co) for v in [*row[-1]]] if 0 else [(x0 - .95 + i / 6 * 1.9, 4.1 - (.8 if i == 3 else .4 if i in (2, 4) else 0), z + 1.0 + .1 * math.sin(7.7 + i * .9)) for i in range(7)], .07, 'gold', G, 5)
    for a, b in ((-7.5, -1.5), (-1.5, 4.5), (4.5, 10.5)):
        L = [(q * 9.95, 9.1 - 1.3 * math.sin(t * math.pi), a + (b - a) * t) for t in np.linspace(.05, .95, 11)]; tube(L, .12, 'green', G, 6); [ball(M(x, y - .06, z, s=.15), ('ruby', 'white', 'coin')[i % 3], G, 1) for i, (x, y, z) in enumerate(L)]
# treasure: coins, chests' gold, cups, stones
def hoard(x, z, s, r):
    m = M(x, 0, z, 0, r, 0, s); ball(m @ M(0, -.1, 0, s=(1.55, 1.0, 1.4)), 'coin', G, 3, .08)
    for i in range(70): a = R.uniform(0, tau); d = R.uniform(.1, 2.1) ; y = max(.03, math.sqrt(max(0, 1 - (d / 1.52) ** 2)) * .98 - .08); lathe(m @ M(math.cos(a) * d, y, math.sin(a) * d * .92, R.uniform(-.5, .5), R.uniform(0, 6), R.uniform(-.5, .5)), [(.16, -.025), (.16, .025), (0, .03)], 'coin', 8)
    for a, d, c in ((.8, .75, 'ruby'), (2.2, .9, 'ice'), (3.9, .7, 'ruby'), (5.3, 1.0, 'ice'), (1.5, 1.3, 'ice')): ball(m @ M(math.cos(a) * d, .75 - d * .3, math.sin(a) * d, s=.17), c, G, 1)
    k = m @ M(.15, .75, .1, .15, 0, .2, .75); lathe(k, [(.34, 0), (.34, .12), (.12, .22), (.07, .4), (.2, .56), (.38, .8), (.44, 1.15), (.46, 1.24), (.38, 1.2), (0, .8)], 'gold', 16); [tube([k @ Vector(p) for p in ((q * .38, .72, 0), (q * .62, .76, 0), (q * .7, .94, 0), (q * .62, 1.12, 0), (q * .42, 1.14, 0))], .05, 'gold', G, 6) for q in (-1, 1)]
for v in ((-6.4, -5.4, 1, .4), (6.6, -5.7, 1.1, -.4), (-7.6, -8.4, 1.2, .4), (7.8, -8.6, 1.25, -.4)): hoard(*v)
for q in (-1, 1):
    for z in (-3.2, 6): lathe(M(q * 5.9, 0, z), [(.55, 0), (.5, .12), (.2, .3), (.1, .5), (.1, 1.2), (.17, 1.3), (.1, 1.4), (.1, 2.1), (.3, 2.3), (.5, 2.5), (.52, 2.7), (.44, 2.7), (.36, 2.55), (0, 2.5)], 'gold', 16); ball(M(q * 5.9, 2.62, z, s=(.36, .12, .36)), 'fire', G, 2); lamp(q * 5.9, 3.5, z, '#ff9040', 520, .35)
sky('#b9a8f0', '#6a4a80', .22); sun((8, 14, 11), '#ffdcb0', .01, .15); [setattr(o, 'visible_shadow', False) for o in sc.objects if 0]
lamp(0, 7.6, -10.2, '#ffd890', 700, 1.6); lamp(0, 9.5, 3, '#ffcf98', 750, 1.2); lamp(0, 5, 13, '#c8b0ff', 420, 2); lamp(0, 6.5, -5, '#ffe6c0', 420, .5)
[lamp(q * 13, 6, z, '#c890ff', 260, 1.5) for q in (-1, 1) for z in (-5, 3, 9)]
if len(sys.argv) > 3:
    from collections import defaultdict
    kit.look((0, 5.1, 9.2), (0, 2.6, -1), 38, OUT + '/v_hall', 960, 540, 1, 24); sys.argv[3] == 'only' and sys.exit()
st = join(G); kit.cull(st, -.2) if 0 else None
bm = bmesh.new(); bm.from_mesh(st.data); eye = [TO @ Vector(v) for v in ((0, 3, 12), (-3, 3, 2), (3, 3, 2), (0, 6, 6), (0, 4, -2), (4, 2, -1), (-4, 5, 0))]; bmesh.ops.delete(bm, geom=[f for f in bm.faces if all((e - f.calc_center_median()).dot(f.normal) < 0 for e in eye)], context='FACES'); bm.to_mesh(st.data); bm.free()
kit.thin(st, 27000)
px = bake([st], int(2048 * Q), int(44 * max(Q, .7))); store_ = store(film(tidy(px), 1.0, burn=.15), q=86); kit.binary({'hall': (st, (0, 0, 0))}, OUT + '/hall.bin'); json.dump({'hall': store_}, open(OUT + '/hall.json', 'w'))
