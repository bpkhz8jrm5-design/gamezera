"""ZERA! BLAST: the clock stones, crates, cogs, bomb, clock hand and wind-up mouse.   python blast_actors.py out_dir"""
import sys, os, math, json; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit; from kit import *
OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True); sc = start(); tau = math.tau
mat('stone', '#d2c6b6', '#a3968a', 'stone', scale=1.4); mat('side', '#8d827c', '#615a5c', 'stone'); mat('inlay', '#b9ada2', '#8a7f7c', 'stone', scale=2); mat('brass', '#ffc447', '#e09a28', rough=.3); mat('copper', '#ee8248', '#b8552c'); mat('iron', '#5e5a68', '#3c3a48'); mat('crate', '#d0603a', '#94361f', 'wood', scale=1.5); mat('frame', '#7e2f1e', '#521a12', 'wood', scale=1.5)
S = lambda g, x, y, z, a, b, d, m, rx=0, ry=0, rz=0, sub=3: ball(M(x, y, z, rx, ry, rz, (a, b, d)), m, g, sub)
def ring(m, r, t, mt, g, n=28, k=6): tube([m @ Vector((math.sin(i / n * tau) * r, 0, math.cos(i / n * tau) * r)) for i in range(n)], t, mt, g, k, closed=True)
# ---------------------------------------------------------------- a stone of the clock face: carved compass, brass ring, twelve hour marks
def stone(g='stone'):
    lathe(M(), [(1.15, -7), (.9, -3.4), (.82, -1.7), (.86, -.64)], 'side', 14, 'low', cap=False); lathe(M(), [(.98, -.62), (.98, -.22), (.9, -.16)], 'brass', 20, 'low', cap=False)
    lathe(M(), [(.93, -.2), (.985, -.14), (.985, -.05), (.94, 0), (.8, 0), (.79, -.015), (.73, -.015), (.72, 0), (0, 0)], 'stone', 20, g, sharp=.5); lathe(M(), [(.795, -.012), (.78, .012), (.74, .012), (.725, -.012)], 'brass', 20, g, cap=False)
    for i in range(12): a = i / 12 * tau; box(M(math.sin(a) * .62, .004, math.cos(a) * .62, 0, a), (.05 if i % 3 else .075, .014, .1 if i % 3 else .16), 'brass', 0, g)
    for i in range(8): a = (i + (0 if i < 4 else .5)) / 4 * tau; l = .46 if i < 4 else .28; plate(M(0, .004, 0, -tau / 4, a), [(-.075, .06), (0, l), (.075, .06), (0, 0)], .016, 'inlay', g, 0)
    lathe(M(), [(.09, 0), (.08, .02), (0, .025)], 'brass', 12, g)
def crate(g='crate'):
    box(M(0, .5, 0), (.9, .9, .9), 'crate', .02, g); h, b = .5, .15
    for a in (-1, 1):
        for c in (-1, 1): o = h - b / 2; box(M(a * o, .5, c * o), (b, 1, b), 'frame', .02, g); box(M(0, .5 + a * o, c * o), (1 - 2 * b, b, b), 'frame', .02, g); box(M(a * o, .5 + c * o, 0), (b, b, 1 - 2 * b), 'frame', .02, g)
    for x in (-1, 1):
        for y in (0, 1):
            for z in (-1, 1): box(M(x * .43, .07 + y * .86, z * .43), (.2, .2, .2), 'brass', 0, g)
    for m in (M(0, .97, 0, -tau / 4), M(0, .5, .47), M(0, .5, -.47, 0, tau / 2), M(.47, .5, 0, 0, tau / 4), M(-.47, .5, 0, 0, -tau / 4)):
        P = []; n = 8
        for i in range(n):
            for k, q in ((-.3, .74), (-.2, 1), (.2, 1), (.3, .74)): a = (i + k) / n * tau; P.append((math.sin(a) * .25 * q, math.cos(a) * .25 * q))
        plate(m, P, .07, 'brass', g, 0); lathe(m @ M(0, 0, .035, tau / 4), [(.1, 0), (.09, .025), (0, .025)], 'iron', 10, g)
stone(); crate(); T = [join('stone'), join('crate'), join('low')]; T[1].location.x = 60
for o in T: bpy.context.view_layer.objects.active = o; o.select_set(True)
bpy.ops.object.transform_apply(location=True); sky('#ffffff', '#c8c4d4', 1); sc.cycles.max_bounces = 3
# what lies inside the box or faces down is never seen
hidden = lambda f, n: f.normal.z < -.5 or (n == 'crate' and all(abs(v.co.x - 60) < .452 and abs(v.co.y) < .452 and abs(v.co.z - .5) < .452 for v in f.verts))
for o in T: bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.delete(bm, geom=[f for f in bm.faces if hidden(f, o.name)], context='FACES'); bm.to_mesh(o.data); bm.free()
px = kit.tidy(bake(T, 1024, 96, .003, weight=lambda n: {'stone': 1.5, 'low': .22}.get(n, 1)), .04); px = np.clip(px, 0, 1); px = np.where(px <= .0031308, px * 12.92, 1.055 * np.maximum(px, 1e-9) ** (1 / 2.4) - .055); json.dump({'blocks': store((px * 255 + .5).astype('u1'), q=86)}, open(OUT + '/blocks.json', 'w'))
for v in T[1].data.vertices: v.co.x -= 60
bpy.ops.object.select_all(action='DESELECT'); T[0].select_set(True); T[2].select_set(True); bpy.context.view_layer.objects.active = T[0]; bpy.ops.object.join(); T.pop()
for o in T: print(o.name, sum(len(p.vertices) - 2 for p in o.data.polygons))
export(T, OUT + '/blocks_n.glb'); [bpy.data.objects.remove(o) for o in T]
if len(sys.argv) > 2 and sys.argv[2] == 'blocks': sys.exit()
# ---------------------------------------------------------------- painted corner by corner, lit by the game
def cog(g, mt, hub, n):
    r, t = 1, .2
    for i in range(n): a = i / n * tau; box(M(math.sin(a) * .9, math.cos(a) * .9, 0, 0, 0, -a), (tau / n * .5, .24, t), mt, .03, g)
    lathe(M(rx=tau / 4), [(.58, -.12), (.6, -.14), (.66, -.14), (.68, -.1), (.78, -.1), (.8, -.14), (.85, -.12), (.85, .12), (.8, .14), (.78, .1), (.68, .1), (.66, .14), (.6, .14), (.58, .12), (.58, -.12)], mt, 40, g, cap=False)
    for i in range(6): a = i / 6 * tau; box(M(math.sin(a) * .38, math.cos(a) * .38, 0, 0, 0, -a), (.13, .5, .13), mt, .025, g); [S(g, math.sin(a + tau / 12) * .72, math.cos(a + tau / 12) * .72, s * .1, .04, .04, .03, hub, sub=1) for s in (-1, 1)]
    for s in (-1, 1): lathe(M(0, 0, 0, s * tau / 4), [(.27, 0), (.27, .12), (.22, .17), (.12, .17), (.12, .24), (0, .24)], hub, 18, g)
cog('cog', 'brass', 'copper', 14); cog('cog2', 'copper', 'brass', 12)
g = 'bomb'; S(g, 0, .44, 0, .45, .45, .45, '#2c2f3e', sub=4); lathe(M(0, .86, 0), [(.2, -.04), (.2, .04), (.15, .1), (.12, .12), (0, .1)], 'brass', 16, g); ring(M(0, .44, 0), .452, .045, 'brass', g); [S(g, math.cos(a) * .47, .44, math.sin(a) * .47, .055, .055, .055, 'copper', sub=2) for a in [i / 8 * tau for i in range(8)]]
tube([(0, .95, 0), (.01, 1.05, 0), (.06, 1.16, 0), (.16, 1.24, 0)], .038, '#e0c08a', g, 7); S(g, -.17, .68, .22, .1, .06, .06, '#8f97b8', rz=.6, sub=2); S(g, -.06, .78, .22, .035, .03, .03, '#c4cbe4', sub=2)
g = 'hand'; P = [(-1.6, .16), (-1.1, .42), (-.5, .3), (0, .5), (.5, .22), (5.6, .14), (6.3, .62), (7, .2), (9.2, 0)]; plate(M(rx=-tau / 4), P + [(x, -y) for x, y in P[-2::-1]], .24, 'brass', g, .06); lathe(M(0, -.05, 0), [(.72, 0), (.7, .3), (.6, .36), (.3, .36), (.26, .46), (0, .48)], 'copper', 20, g)
tube([(.9, .13, 0), (5.4, .13, 0)], .05, 'copper', g, 6); S(g, 6.3, .14, 0, .22, .08, .22, '#ff5a3c', sub=2)
g = 'mouse'; BR, CU, PK, BK = '#1fa6a0', 'copper', '#ff9a9a', '#17110c'; S(g, 0, .3, 0, .3, .28, .44, BR); S(g, 0, .32, .4, .2, .19, .26, BR); S(g, 0, .31, .67, .055, .05, .05, PK, sub=2); lathe(M(0, .3, -.05, tau / 4), [(.305, -.04), (.315, 0), (.305, .04)], 'brass', 24, g, cap=False)
for s in (-1, 1):
    S(g, s * .2, .56, .3, .16, .16, .05, 'copper', sub=2); S(g, s * .2, .56, .335, .1, .1, .03, PK, sub=2); S(g, s * .1, .4, .58, .042, .055, .03, BK, sub=2); S(g, s * .092, .42, .603, .015, .018, .012, '#ffffff', sub=1); lathe(M(s * .27, .13, -.05, 0, 0, -s * tau / 4), [(.13, -.03), (.13, .04), (.05, .06), (0, .06)], 'brass', 12, g)
    for k in (-1, 1): tube([(s * .05, .3, .62), (s * .28, .32 + k * .05, .6)], .008, '#f3e6d0', g, 4)
tube([(0, .25, -.42), (.06, .3, -.6), (-.05, .4, -.78), (.05, .5, -.92)], .035, 'copper', g, 6)
g = 'key'; lathe(M(), [(.035, 0), (.035, .24)], 'brass', 8, g); [ring(M(s * .13, .3, 0, tau / 4), .11, .04, 'brass', g, 16) for s in (-1, 1)]
O = [join(k) for k in ('cog', 'cog2', 'bomb', 'hand', 'mouse', 'key')]
for o in O: kit.shade(o, 40, .75); print(o.name, sum(len(p.vertices) - 2 for p in o.data.polygons))
export(O, OUT + '/actors.glb', colors=True)
