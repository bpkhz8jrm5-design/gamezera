"""ZERA! TICK: what moves or breaks: bombs, coconut, log stack, spring pads, crab, penguin, turtle.   python tick_actors.py out_dir"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit; from kit import *; import party; from party import *
OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True); sc = start(); paints(); sky('#ffffff', '#cfcadb', 1); I = M()
mat('bombc', '#343a52', '#262a3d'); mat('bombg', '#ffcb3d', '#f0a21e'); mat('padp', '#7a3fd8', '#5a2ab0'); mat('pady', '#ffc93a', '#f0a020'); mat('crabc', '#ff5a36', '#e03a22'); mat('shellt', '#3fae5a', '#1f7f48'); mat('skin', '#9bd86a', '#74b84c'); mat('log', '#b87a42', '#7e4e26', 'wood'); mat('logend', '#f0c585', '#d6a060')
def bomb(g, c, face=False):
    G[0] = g; B(I, 0, 0, 0, .46, .46, .46, c, sub=4); L(M(0, .4, 0, .0, 0, -.18), [(.2, -.03), (.2, .1), (.15, .13), (0, .13)], 'gold', 18); T(I, [(.08, .5, 0), (.1, .64, 0), (.19, .74, 0), (.3, .76, 0)], .04, 'rope', 7); B(I, .32, .77, 0, .07, .07, .07, 'flame', sub=2)
    B(I, -.2, .24, .3, .1, .06, .05, 'white', rz=.6, sub=2); B(I, -.07, .33, .3, .035, .035, .03, 'white', sub=2)
    for q in (-1, 1): B(I, q * .15, .0, .42, .075, .1, .05, 'white', sub=2); B(I, q * .135, -.01, .462, .036, .055, .022, 'black', sub=2); T(I, [(q * .25, .16, .4), (q * .07, .1, .47)], .025, 'red', 5)
    T(I, [(math.sin(a) * .15, -.15 - math.cos(a) * .05, .445 - abs(a) * .012) for a in (-1.2, -.5, 0, .5, 1.2)], .022, 'white', 5)
bomb('bomb', 'bombc'); bomb('bombg', 'bombg')
G[0] = 'coco'; B(I, 0, 0, 0, .43, .44, .43, 'darkwood', sub=3, wob=.06); [B(I, math.cos(a) * .14, .39, math.sin(a) * .14, .06, .05, .06, 'black', sub=1) for a in (0, 2.1, 4.2)]; [T(I, [(math.sin(a) * .42 * math.cos(e), math.sin(e) * .43, math.cos(a) * .42 * math.cos(e)) for e in (-.5, 0, .6)], .03, 'bark', 4) for a in (.3, 1.4, 2.9, 4.1, 5.3)]
# three logs with a fourth on top, held by one rope: the obstacle keeps its size (radius .92, height 1.8)
G[0] = 'logs'
def log(x, z, y=0, k=1): m = M(x, y, z, 0, x * 5); L(m, [(.37, 0), (.4, .06), (.39, .45), (.4, .84), (.37, .9)], 'log', 14, f=lambda a, h: 1 + .025 * math.sin(a * 5), cap=False); L(m, [(.37, .9), (.33, .915), (0, .915)], 'logend', 14, cap=False); [ring(m @ M(0, .917, 0), r, .012, 'wood', 14, 4) for r in (.12, .23)]
for a in (.5, 2.6, 4.7): log(math.cos(a) * .47, math.sin(a) * .47)
G[0] = 'lrope'; ring(M(0, .5, 0), .86, .065, 'white', 26, 7); ring(M(0, .62, 0), .86, .055, 'white', 26, 7); B(I, .05, .56, .9, .12, .12, .08, 'white', sub=2)
G[0] = 'foot'; L(I, [(.95, 0), (.93, .1), (.86, .16), (0, .16)], 'padp', 30, cap=False)
for i in range(8): a = i / 8 * tau; X(I, math.cos(a) * .9, .09, math.sin(a) * .9, .3, .18, .13, 'pady', .03, ry=-a + tau / 4)
G[0] = 'top'; L(I, [(.78, -.07), (.84, -.03), (.86, .02), (.82, .075), (.74, .075), (.72, .05), (0, .05)], 'pady', 36, cap=False); L(I, [(.72, .052), (0, .056)], 'padp', 36, cap=False); P(M(0, .06, 0, -tau / 4, 0, 0, .46), star(1, .47), .1, 'pady', .04); ring(M(0, .06, 0), .58, .022, 'white', 34, 5)
G[0] = 'crab'; B(I, 0, .34, 0, .42, .27, .32, 'crabc', sub=3); B(I, 0, .28, .14, .32, .18, .24, 'orange')
for q in (-1, 1):
    T(I, [(q * .13, .55, .12), (q * .15, .74, .16)], .04, 'crabc', 6); B(I, q * .15, .8, .17, .1, .11, .09, 'white'); B(I, q * .14, .8, .245, .045, .06, .03, 'black'); T(I, [(q * .36, .4, .12), (q * .58, .5, .2), (q * .62, .68, .22)], .07, 'crabc', 7)
    for e in (-1, 1): B(I, q * .62 + e * .09, .82, .22, .08, .17, .1, 'crabc', rz=-e * .35)
    for k in range(3): T(I, [(q * .32, .26, -.12 + k * .13), (q * .54, .3, -.16 + k * .17), (q * .64, .03, -.18 + k * .19)], .045, 'crabc', 5, taper=lambda u: 1.1 - .6 * u)
T(I, [(-.1, .27, .37), (0, .23, .385), (.1, .27, .37)], .02, 'black', 5)
G[0] = 'penguin'; party.penguin(I, .75)
G[0] = 'turtle'; B(I, 0, .22, 0, .46, .3, .55, 'shellt', sub=3, flat=-.35); ring(M(0, .14, 0, 0, 0, 0, (1, 1, 1.2)), .46, .06, 'skin', 22, 6); [B(I, x, .22 + .29 * math.sqrt(max(0, 1 - (x / .46) ** 2 - (z / .55) ** 2)), z, .12, .035, .13, 'leaf2', rx=z * 1.1, rz=-x * 1.3) for x, z in ((0, 0), (0, .3), (0, -.3), (.24, .14), (-.24, .14), (.24, -.16), (-.24, -.16))]
B(I, 0, .25, .72, .17, .16, .19, 'skin'); [B(I, q * .1, .31, .82, .04, .05, .03, 'black', sub=1) for q in (-1, 1)]; [B(I, q * .5, .1, z, .3, .05, .14, 'skin', ry=q * z * 1.2, rz=-q * .15) for q in (-1, 1) for z in (.38, -.34)]
G[0] = 'fish'   # near white, tinted by the school; # swims toward +x
B(I, 0, 0, 0, .62, .42, .2, 'white', sub=3); [ring(M(x, 0, 0, 0, 0, tau / 4, (r, 1, r * .5)), 1, .05, 'white', 16, 5) for x, r in ((.24, .39), (-.18, .41))]; P(M(-.72, 0, 0), [(.22, 0), (-.25, .36), (-.12, 0), (-.25, -.36)], .08, 'white', .02); P(M(0, .42, 0), [(-.35, -.08), (.3, -.08), (-.1, .24), (-.4, .2)], .06, 'white', .02); [(B(I, .4, .08, q * .15, .1, .11, .05, 'white'), B(I, .43, .08, q * .19, .05, .06, .03, 'black', sub=1), P(M(.05, -.1, q * .2, q * .5, 0, -.4), [(0, -.08), (.0, .08), (-.32, .14), (-.32, -.14)], .04, 'yellow', .01)) for q in (-1, 1)]
O = [join(k) for k in ('fish', 'bomb', 'bombg', 'coco', 'logs', 'lrope', 'foot', 'top', 'crab', 'penguin', 'turtle')]
for o in O: kit.shade(o, 32, .75); print(o.name, sum(len(p.vertices) - 2 for p in o.data.polygons))
export(O, OUT + '/actors.glb', colors=True)
