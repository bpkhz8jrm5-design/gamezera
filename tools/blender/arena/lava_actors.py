"""ZERA! LAVA: rolling pins, hot plate coils, the dragon cooks and the lava serpent.   python lava_actors.py out_dir"""
import sys, os, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit; from kit import *
OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True); sc = start(); tau = math.tau; RL = 3.72
mat('pin', '#d9a468', '#a86c38', 'wood'); mat('gpin', '#ffc02e', '#f09a14', 'wood'); mat('scale', '#e8502e', '#c93a22', 'stone', scale=.8)
BK, WH, YE, OR, RD, DK, GD, SKN = '#241a20', '#fff8ea', '#ffcb4e', '#ff8a2a', '#e2402c', '#9c2320', '#ffc63e', 'scale'
S = lambda g, x, y, z, a, b, d, m, rx=0, ry=0, rz=0, sub=3: ball(M(x, y, z, rx, ry, rz, (a, b, d)), m, g, sub)
horn = lambda g, m, r, h, c=YE: lathe(m, [(r, 0), (r * .85, h * .35), (r * .45, h * .75), (0, h)], c, 9, g, sharp=1.5)
for g, wood, band, end in (('low', 'pin', '#d8743c', '#8a4a24'), ('high', 'gpin', '#e8482e', '#fff0c0')):
    prof = [(0, -RL - .72), (.12, -RL - .7), (.19, -RL - .55), (.17, -RL - .36), (.11, -RL - .22), (.13, -RL - .06), (.36, -RL - .04), (.42, -RL + .06)]; prof += [(.42, z) for z in np.linspace(-RL + .3, RL - .3, 7)]; prof += [(r, -y) for r, y in prof[7::-1]]
    lathe(M(rx=tau / 4), prof, wood, 24, g, sharp=.9)
    for i in range(3):
        z = -RL * .66 + i * RL * .66; lathe(M(0, 0, z, tau / 4), [(.42, -.36), (.485, -.33), (.485, .33), (.42, .36)], band, 24, g, cap=False)
        for e in (-.3, .3): lathe(M(0, 0, z + e, tau / 4), [(.485, -.045), (.515, -.03), (.515, .03), (.485, .045)], end, 24, g, cap=False)
        for j in range(8): a = j / 8 * tau; lathe(M(math.cos(a) * .47, math.sin(a) * .47, z, 0, 0, a - tau / 4), [(.085, 0), (.07, .05), (0, .13)], WH if g == 'low' else GD, 8, g, sharp=1)
    for s in (-1, 1): lathe(M(0, 0, s * (RL - .12), tau / 4), [(.42, -.07), (.47, -.05), (.47, .05), (.42, .07)], band, 24, g, cap=False)
# three rings and a hub, coloured by the game
g = 'coil'
for r in (.14, .3, .46): tube([(math.sin(i / 40 * tau) * r, .055, math.cos(i / 40 * tau) * r) for i in range(40)], .042, '#ffffff', g, 6, closed=True)
# a dragon cook: body and head apart so the head can follow the rollers
g = 'dbody'; S(g, 0, .72, 0, .62, .72, .56, SKN); S(g, 0, .66, .2, .47, .58, .42, YE)
for i in range(4): tube([(math.sin(a) * (.47 - abs(i - 1.5) * .03), .38 + i * .2, .2 + math.cos(a) * .425) for a in np.linspace(-.7, .7, 7)], .018, OR, g, 5)
box(M(0, .62, .56, -.06), (.62, .7, .07), WH, .03, g, 2); box(M(0, .62, .605, -.06), (.3, .22, .03), OR, .02, g); tube([(math.sin(a) * .6, .92, math.cos(a) * .55) for a in [i / 20 * tau for i in range(20)]], .035, WH, g, 6, closed=True)
for s in (-1, 1):
    S(g, s * .32, .14, .16, .26, .17, .34, SKN); [horn(g, M(s * .32 + k * .13, .09, .42, tau / 4 - .1), .055, .16, WH) for k in (-1, 0, 1)]
    tube([(s * .5, 1.02, .08), (s * .78, .82, .28), (s * .72, .86, .56)], .15, SKN, g, 9, taper=lambda u: 1 - .2 * u); S(g, s * .72, .87, .6, .16, .15, .16, SKN)
    P = [(0, 0), (.32, .55), (.78, .82), (.7, .42), (.95, .2), (.62, .08), (.6, -.22), (.3, -.1)]; plate(M(s * .32, .95, -.4, -.25, s * .5 if s > 0 else math.pi + s * .5, .15), P, .07, DK, g, .025); tube([M(s * .32, .95, -.4, -.25, s * .5 if s > 0 else math.pi + s * .5, .15) @ Vector((a, b, .02)) for a, b in P[:3]], .05, SKN, g, 6)
tube([(0, .4, -.35), (.1, .22, -.75), (.45, .16, -.95), (.85, .28, -.85)], .27, SKN, g, 10, taper=lambda u: 1 - .72 * u); lathe(M(.88, .3, -.83, 0, 0, -.7), [(.0, -.1), (.19, .1), (0, .36)], YE, 4, g)
for i in range(4): horn(g, M(0, 1.25 - i * .26, -.34 - i * .1, -1.0 - i * .2), .1, .24)
tube([(-.72, .82, .62), (-.74, 1.3, .7), (-.72, 1.62, .72)], .035, '#a8662e', g, 6); S(g, -.72, 1.72, .73, .13, .17, .06, '#a8662e', sub=2)
def head(g, asleep=False, hat=True):
    S(g, 0, .36, 0, .52, .46, .48, SKN); S(g, 0, .22, .42, .37, .24, .34, SKN); S(g, 0, .1, .36, .33, .15, .3, YE)
    for s in (-1, 1):
        S(g, s * .15, .34, .7, .055, .045, .04, DK, sub=2); S(g, s * .36, .2, .34, .12, .08, .08, OR, sub=2); horn(g, M(s * .36, .64, -.12, -.3, 0, -s * .55), .12, .42); 
        for k in range(3): horn(g, M(s * .48, .4 - k * .16, -.12, -.5, 0, -s * (1.3 + k * .15)), .08, .26, DK)
        if asleep: tube([(s * .2 + math.cos(a) * .12, .5 - math.sin(a) * .06, .42 + .02 * math.sin(a)) for a in np.linspace(0, math.pi, 7)], .025, BK, g, 6)
        else: S(g, s * .2, .52, .33, .155, .18, .14, WH); S(g, s * .185, .51, .44, .075, .1, .05, BK, sub=2); S(g, s * .165, .55, .485, .028, .032, .015, WH, sub=1); tube([(s * .06, .7, .42), (s * .2, .75, .42), (s * .34, .69, .36)], .032, DK, g, 6)
        lathe(M(s * .13, .12, .66, .1), [(.0, -.1), (.04, 0)], WH, 6, g)
    tube([(-.27, .19, .6), (-.12, .115, .74), (.12, .115, .74), (.27, .19, .6)], .02, BK, g, 5)
    if hat:
        lathe(M(0, .74, -.04, -.06), [(.33, 0), (.34, .2), (.32, .22)], WH, 18, g); [S(g, math.sin(a) * .24, 1.08, -.05 + math.cos(a) * .24, .22, .2, .22, WH, sub=2) for a in [i / 6 * tau for i in range(6)]]; S(g, 0, 1.18, -.05, .26, .2, .26, WH, sub=2)
        tube([(math.sin(i / 18 * tau) * .345, .78, -.04 + math.cos(i / 18 * tau) * .345) for i in range(18)], .03, RD, g, 5, closed=True)
head('dhead')
g = 'dsleep'; S(g, 0, .42, 0, .85, .44, .6, SKN); S(g, .1, .3, .3, .6, .28, .4, YE); tube([(-.7, .3, -.1), (-1.05, .18, .3), (-.7, .14, .72), (-.1, .13, .85)], .22, SKN, g, 10, taper=lambda u: 1 - .75 * u); lathe(M(-.05, .14, .86, 0, .3, -tau / 4), [(0, -.1), (.17, .08), (0, .32)], YE, 4, g)
for i in range(5): horn(g, M(-.5 + i * .24, .8 - abs(i - 2) * .05, -.12, -.2), .1, .24)
n0 = len(PARTS[g]); head('tmp', True, False)
for o in PARTS.pop('tmp'): o.data.transform(TO @ M(.75, -.02, .28, .12, .35, 0, .92) @ TO.inverted()); PARTS[g].append(o)
for s in (-1, 1): S(g, .55 + s * .28, .12, .82, .2, .11, .2, SKN, sub=2)
# the serpent: head looks along +x; one scale segment
g = 'shead'; S(g, -.05, .04, 0, .55, .48, .5, SKN); S(g, .4, .1, 0, .42, .24, .36, SKN, rz=-.1); S(g, .34, -.2, 0, .42, .14, .3, YE, rz=-.4); S(g, .28, -.06, 0, .36, .13, .26, '#6a1016', rz=-.2)
for s in (-1, 1):
    S(g, .2, .34, s * .26, .17, .18, .14, WH, sub=2); S(g, .3, .36, s * .3, .08, .13, .09, BK, sub=2); S(g, .12, .5, s * .26, .22, .07, .17, DK, rz=-.3, sub=2); S(g, .76, .2, s * .13, .06, .05, .05, DK, sub=1); horn(g, M(-.24, .4, s * .22, s * .3, 0, .8), .12, .55); horn(g, M(-.3, .1, s * .42, s * 1.1, 0, .9), .13, .42, OR); horn(g, M(-.3, -.12, s * .38, s * 1.5, 0, 1.1), .1, .34, OR)
    for x, z in ((.68, .14), (.52, .24), (.36, .28)): lathe(M(x, .0, s * z, math.pi), [(.045, 0), (0, .15)], WH, 7, g)
g = 'sseg'; S(g, 0, 0, 0, .5, .5, .5, '#ffffff'); S(g, .02, -.12, 0, .44, .42, .42, '#ffd9a0'); horn(g, M(-.05, .42, 0, 0, 0, .5, (1, 1, .4)), .22, .4, '#ffe9b0')
for s in (-1, 1): [S(g, x, y, s * .4, .16, .14, .1, '#d8d0d0', sub=1) for x, y in ((-.15, .22), (.15, .22), (0, .02), (-.28, .02), (.28, .02))]
O = [join(g) for g in list(PARTS)]
for o in O: kit.shade(o, 48, .75); print(o.name, sum(len(p.vertices) - 2 for p in o.data.polygons))
export(O, OUT + '/actors.glb', colors=True)
