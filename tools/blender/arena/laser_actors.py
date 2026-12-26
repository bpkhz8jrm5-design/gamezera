"""ZERA! LASER: telescopes, crystals, the drifting visitors, saucer, meteor, star and the star wheel.   python laser_actors.py out_dir"""
import sys, os, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit; from kit import *
OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True); sc = start(); tau = math.tau
GD, PALE, NAVY, TEAL, DK, WH, CO = '#ffc04a', '#ffe7a4', '#2b62a0', '#2fa6a6', '#223448', '#fff6ea', '#e08a4a'
S = lambda g, x, y, z, a, b, d, m, rx=0, ry=0, rz=0, sub=3: ball(M(x, y, z, rx, ry, rz, (a, b, d)), m, g, sub)
X = lambda x, y=.04, z=0: M(x, y, z, 0, 0, -tau / 4)        # turned so that a lathe runs along +x
def ring(g, m, r, t, mt, n=24, k=6): tube([m @ Vector((math.sin(i / n * tau) * r, 0, math.cos(i / n * tau) * r)) for i in range(n)], t, mt, g, k, closed=True)
# a big brass telescope that looks along +x
g = 'tele'; lathe(X(0), [(0, -.84), (.13, -.82), (.13, -.74), (.1, -.7), (.13, -.62), (.15, -.58)], GD, 24, g); lathe(X(0), [(.15, -.58), (.23, -.2)], NAVY, 28, g, cap=False); lathe(X(0), [(.26, -.22), (.28, -.2), (.28, .04), (.26, .06)], TEAL, 28, g, cap=False); lathe(X(0), [(.26, .04), (.24, .48)], NAVY, 28, g, cap=False); lathe(X(0), [(.27, .48), (.35, .99)], TEAL, 28, g, cap=False); lathe(X(0), [(.36, .98), (.4, 1.0), (.42, 1.1), (.4, 1.15), (.34, 1.14), (.33, 1.06), (0, 1.02)], GD, 28, g)
for x, r, t in ((-.58, .165, .035), (-.2, .25, .04), (.05, .28, .04), (.48, .285, .045), (.72, .315, .03), (.98, .37, .035)): ring(g, X(x), r, t, GD)
for i in range(10): a = i / 10 * tau; S(g, .27, .04 + math.sin(a) * .255, math.cos(a) * .255, .035, .035, .035, PALE, sub=1)
for m in (-1, 1): box(M(-.05, -.04, m * .36), (.32, .5, .08), CO, .03, g, 2); lathe(M(-.05, .06, m * .38, m * tau / 4), [(.18, 0), (.18, .06), (.1, .09), (.06, .13), (0, .13)], GD, 18, g)
lathe(M(-.05, -.42, 0), [(.34, 0), (.32, .1), (.2, .24)], DK, 20, g); lathe(X(0, .43), [(0, -.36), (.08, -.35), (.06, -.26), (.065, .24), (.1, .28), (.1, .38), (.07, .38), (0, .34)], GD, 14, g); [box(M(x, .34, 0), (.06, .14, .07), CO, .01, g) for x in (-.12, .16)]
# the great rings (radius 15.2) with beads
g = 'gring'; lathe(M(), [(14.98, -.12), (15.1, -.24), (15.32, -.24), (15.44, -.12), (15.44, .12), (15.32, .24), (15.1, .24), (14.98, .12), (14.98, -.12)], GD, 120, g, cap=False)
for i in range(8): a = i / 8 * tau; S(g, math.cos(a) * 15.2, 0, math.sin(a) * 15.2, .56, .56, .56, PALE if i % 2 else TEAL); 
for i in range(48): a = (i + .5) / 48 * tau; box(M(math.sin(a) * 15.2, 0, math.cos(a) * 15.2, 0, a), (.12, .56, .1), CO, .02, g)
# crystals: white, the game gives them their colour
def cry(g, x, y, z, r, l, a=0, b=0): m = M(x, y, z, a, 0, b); lathe(m, [(0, -l * .5), (r * .8, -l * .3), (r, l * .22), (r * .55, l * .42), (0, l * .5)], WH, 6, g, sharp=.1, f=lambda q, h: 1 + .12 * math.sin(q * 3 + l))
cry('cry1', 0, 0, 0, .5, 3); g = 'cry2'; [cry(g, *p) for p in ((0, .5, 0, .42, 2.3, 0, 0), (.42, .2, .1, .28, 1.5, .1, -.5), (-.4, .15, .16, .3, 1.6, .15, .55), (.05, .1, -.42, .24, 1.2, -.55, .1), (.1, .1, .42, .2, 1.1, .6, -.1))]; ball(M(0, -.55, 0, s=(.75, .5, .7)), '#5a5478', g, 3, wob=.25)
smile = lambda g, x, y, z, w, m=DK, r=.022, up=1: tube([(x + math.cos(a) * w, y + up * math.sin(a) * w * .7, z) for a in np.linspace(.25, math.pi - .25, 6)], r, m, g, 5)
# an alien on its crystal island
g = 'isle'; ball(M(0, -.9, 0, s=(1.7, .9, 1.4)), '#6a5a8a', g, 4, wob=.18, flat=-1); ball(M(0, -.32, 0, s=(1.6, .3, 1.3)), '#5fc06a', g, 3, wob=.1); 
for x, z, r, l, b, c in ((-1.0, .1, .22, 1.3, .3, '#6fe0ff'), (-.7, -.5, .3, 1.8, .15, '#8fd0ff'), (1.0, -.2, .25, 1.5, -.3, '#5fe8e0'), (.8, .45, .16, .9, -.4, '#a0e8ff'), (-1.2, .5, .14, .8, .5, '#7fe0ff')): lathe(M(x, -.3 + l * .35, z, 0, 0, b), [(r * .9, -l * .4), (r, l * .2), (r * .5, l * .42), (0, l * .5)], c, 6, g, sharp=.1)
S(g, 0, .55, .1, .42, .5, .36, '#f2f0ff'); S(g, 0, .55, .36, .2, .2, .14, GD); S(g, 0, 1.38, .1, .56, .52, .5, '#8ee04a')
for s in (-1, 1): S(g, s * .22, 1.42, .52, .15, .2, .1, DK); S(g, s * .19, 1.49, .61, .045, .055, .03, WH, sub=1); tube([(s * .22, 1.8, .1), (s * .32, 2.1, .1)], .045, '#8ee04a', g, 6); S(g, s * .34, 2.2, .1, .13, .13, .13, '#ffd23f', sub=2); S(g, s * .2, .08, .2, .2, .13, .28, '#a05ce0'); S(g, s * .36, 1.24, .5, .08, .05, .05, '#ff9ac0', sub=1)
tube([(.36, .75, .1), (.75, .9, .2), (.95, 1.3, .3)], .11, '#f2f0ff', g, 8); S(g, .98, 1.42, .32, .15, .16, .13, '#8ee04a', sub=2); tube([(-.36, .75, .1), (-.62, .45, .3)], .11, '#f2f0ff', g, 8); S(g, -.64, .38, .34, .14, .14, .14, '#8ee04a', sub=2); smile(g, 0, 1.22, .58, .16, up=-1, r=.028)
# the astronaut cat
g = 'cat'; OR = '#ff9a3c'; S(g, 0, -.5, 0, .56, .62, .48, WH); box(M(0, -.45, -.5), (.8, .9, .4), '#c8c4e0', .12, g, 2); lathe(M(0, .02, 0), [(.42, -.06), (.5, 0), (.5, .08), (.42, .12)], '#8a5ce0', 24, g, cap=False); S(g, 0, .72, .02, .56, .5, .48, OR); S(g, 0, .56, .4, .26, .17, .16, WH); S(g, 0, .64, .55, .06, .045, .04, '#ff7a90', sub=2)
for s in (-1, 1):
    lathe(M(s * .34, 1.08, 0, 0, 0, -s * .3, (1, 1, .6)), [(.2, 0), (0, .36)], OR, 10, g, sharp=2); smile(g, s * .2, .76, .47, .085, r=.028); [tube([(s * .2, .56 + k * .06, .52), (s * .42, .57 + k * .1, .46)], .01, WH, g, 4) for k in (-1, 0, 1)]
    S(g, s * .5, -.35 + (.2 if s > 0 else -.1), .1, .2, .2, .2, WH); tube([(s * .48, -.25, .05), (s * .85, -.1 if s > 0 else -.6, .2)], .16, WH, g, 9); S(g, s * .92, .02 if s > 0 else -.68, .24, .19, .19, .19, '#8a5ce0'); tube([(s * .24, -.95, .05), (s * .34, -1.35, .2)], .2, WH, g, 9); S(g, s * .36, -1.45, .3, .22, .16, .3, '#8a5ce0'); tube([(s * .25, 1.04, .32), (s * .1, 1.14, .3)], .035, '#d86a1e', g, 5)
plate(M(0, -.4, .5, .1), star(.2, .09), .05, GD, g, .01); tube([(0, -.8, -.4), (.2, -1.15, -.6), (.6, -1.1, -.55), (.7, -.8, -.5)], .1, OR, g, 8); smile(g, 0, .56, .56, .1, up=-1); S(g, 0, .72, 0, .1, .1, .1, OR, sub=1)
lathe(M(0, .72, 0, tau / 4 - .1), [(.74, -.1), (.78, 0), (.74, .1)], '#e8e4ff', 28, g, cap=False)
# an old satellite and a rocket (flies along its own +y)
g = 'sat'; lathe(M(), [(0, -.75), (.4, -.7), (.5, -.55), (.5, .5), (.4, .7), (0, .75)], CO, 20, g); [ring(g, M(0, y, 0), .51, .045, GD) for y in (-.5, 0, .45)]; lathe(M(0, .15, .44, tau / 4), [(.3, 0), (.32, .1), (.24, .14), (.22, .1), (0, .08)], GD, 20, g); S(g, 0, .15, .52, .2, .2, .08, '#6fe8ff'); lathe(M(0, .78, 0), [(.05, 0), (.05, .3), (.4, .5), (.42, .53), (0, .4)], WH, 18, g); S(g, 0, 1.36, 0, .07, .07, .07, '#ff5a4a', sub=2)
for s in (-1, 1): tube([(s * .5, 0, 0), (s * .8, 0, 0)], .06, GD, g, 6); [box(M(s * (1.06 + i * .5), j * .46 - .23, 0), (.46, .42, .06), '#6a4ae0' if (i + j) % 2 else '#8460ff', .015, g) for i in range(2) for j in range(2)]; box(M(s * 1.31, 0, -.03), (1.06, .98, .05), GD, .02, g)
g = 'rocket'; lathe(M(), [(.34, -1.2), (.5, -.9), (.62, -.2), (.55, .6), (.3, 1.2), (0, 1.55)], WH, 24, g, sharp=2); lathe(M(), [(.47, .8), (.3, 1.22), (0, 1.57)], '#ff5a4a', 24, g, sharp=2, cap=False); lathe(M(0, .25, .5, tau / 4), [(.28, 0), (.3, .12), (.2, .16), (.2, .1), (0, .1)], GD, 20, g); S(g, 0, .25, .6, .19, .19, .06, '#6fd8ff'); ring(g, M(0, -.75, 0), .55, .06, '#ff5a4a'); lathe(M(0, -1.5, 0), [(.42, 0), (.3, .32)], '#5a5470', 18, g, cap=False)
for i in range(3): a = i / 3 * tau + .5; plate(M(math.sin(a) * .5, -.85, math.cos(a) * .5, 0, a - tau / 4), [(0, .6), (.55, -.2), (.6, -.75), (.25, -.45), (0, -.4)], .1, '#ff5a4a', g)
# the saucer with its pilot
g = 'ufo'; lathe(M(), [(0, -.42), (.7, -.38), (1.0, -.26), (1.5, -.08), (1.62, 0), (1.5, .1), (.9, .28), (.78, .3), (0, .3)], '#9a68ec', 36, g, sharp=.9); lathe(M(), [(1.5, -.1), (1.66, -.05), (1.66, .05), (1.5, .12)], GD, 36, g, cap=False); lathe(M(), [(.7, -.4), (.95, -.3)], '#4a2f8a', 30, g, cap=False); ring(g, M(0, .29, 0), .8, .05, GD)
for i in range(12): a = i / 12 * tau; S(g, math.cos(a) * 1.2, .22, math.sin(a) * 1.2, .11, .08, .11, '#ffd860' if i % 2 else '#7ff4ff', sub=2)
S(g, 0, .62, 0, .34, .36, .32, '#8ee04a'); S(g, 0, .32, 0, .3, .16, .26, '#ff7ab0', sub=2)
for s in (-1, 1): S(g, s * .14, .66, .27, .1, .13, .06, '#1a1430', sub=2); S(g, s * .12, .71, .32, .03, .035, .02, WH, sub=1); tube([(s * .12, .92, 0), (s * .2, 1.12, 0)], .025, '#8ee04a', g, 5); S(g, s * .21, 1.17, 0, .07, .07, .07, GD, sub=2)
g = 'meteor'; ball(M(s=(1, .92, 1)), '#7a4a8c', g, 4, wob=.3); [ball(M(math.sin(a) * .72, b, math.cos(a) * .72, s=.3), '#5a3570', g, 2, wob=.2) for a, b in ((0, .3), (2, -.3), (4, .2))]; [lathe(M(math.sin(a) * .7, b, math.cos(a) * .7, *((Vector((0, 1, 0)).rotation_difference(Vector((math.sin(a), b, math.cos(a))).normalized())).to_euler('YXZ')[i] for i in (0, 1, 2))), [(.16, 0), (.17, .3), (0, .55)], '#ff9a5c', 6, g, sharp=.1) for a, b in ((.8, .1), (2.6, .5), (3.6, -.5), (5.2, .1), (1.6, -.4), (0, .75))]
g = 'star'; plate(M(), star(.62, .3), .2, '#ffc62e', g, .06); S(g, 0, 0, 0, .2, .2, .16, '#ffe488', sub=2)
g = 'wcore'; lathe(M(), [(0, -.75), (.36, -.2), (.42, .1), (.2, .55), (0, .75)], '#ff6a74', 6, g, sharp=.1); g = 'wring'; ring(g, M(), .98, .085, GD, 40, 8); [S(g, math.cos(a) * .98, 0, math.sin(a) * .98, .15, .15, .15, '#ff5a66' if i % 2 else PALE, sub=2) for i, a in enumerate(np.arange(0, tau - .01, tau / 8))]
g = 'wpost'; lathe(M(), [(.66, -1), (.62, -.7), (.36, -.5), (.32, .5), (.46, .8), (.44, .95), (0, .9)], CO, 18, g); [ring(g, M(0, y, 0), r, .05, GD) for y, r in ((-.6, .46), (.0, .345), (.86, .47))]
O = [join(k) for k in list(PARTS)]
for o in O: kit.shade(o, 32, .7); print(o.name, sum(len(p.vertices) - 2 for p in o.data.polygons))
export(O, OUT + '/actors.glb', colors=True)
