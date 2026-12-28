"""ZERA! WARS: what is thrown, dropped or stands around on the battlefield.   python tools/blender/arena/wars_things.py out_dir [quality 0..1] [name,name]
Each thing is photographed while it turns, side by side in one strip; the game tips the picture as well, so a grenade really tumbles.
In the page (THINGS in wars.html): n = poses, w and h = size of one pose in steps, f = how far it reaches below its middle or its feet."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from climb_things import *; import climb_things as W
def curve(P, n=14):
    """a smooth line through the points"""
    P = np.array(P, float); t = np.arange(len(P)); from scipy.interpolate import PchipInterpolator as I
    return [tuple(v) for v in I(t, P)(np.linspace(0, len(P) - 1, n))]
def lf(m, x, y, z, a, l, w, mt): B(m @ M(x, y, z, .9, a), 0, l * .4, 0, w * .5, l * .5, .03, mt)
def letter(m, ch, s, mt):
    """T and N, made of bars"""
    k = .24 * s
    if ch == 'T': box(m @ M(0, .38 * s, 0), (.8 * s, k, .08), mt, .02); box(m, (k, s, .08), mt, .02)
    else: [box(m @ M(x * s, 0, 0), (k, s, .08), mt, .02) for x in (-.28, .28)]; box(m @ M(rz=.52), (k, s * 1.02, .07), mt, .02)
def hoop(m, y, r, mt='steel', h=.08): lathe(m @ M(0, y, 0), [(r - .06, -h), (r, -h), (r, h), (r - .06, h)], mt, 40, cap=False)
def tnt(f):
    m = M(0, 0, 0, 0, .25); mat('tred', '#ff3b28', '#e02a1c', rough=.38, spec=.5); mat('ttop', '#b81f16', '#9c1812', rough=.6)
    for i in range(12):
        a = (i + .5) / 12 * tau; P = [(math.sin(a) * r, y, math.cos(a) * r) for y, r in ((.03, .43), (.45, .55), (.85, .59), (1.25, .55), (1.67, .43))]
        tube([m @ Vector(p) for p in curve(P)], .155, 'tred', n=12)
    lathe(m, [(0, .08), (.52, .08), (.52, 1.6), (0, 1.6)], 'ttop', 36); hoop(m, .3, .68, 'gold'); hoop(m, 1.4, .68, 'gold')
    box(M(0, .86, .7, 0, .0), (1.0, .56, .1), 'cream', .05, seg=3); [letter(M(x, .86, .77), c, .36, 'ink') for x, c in ((-.31, 'T'), (0, 'N'), (.31, 'T'))]
    tube([m @ Vector(v) for v in curve([(0, 1.6, 0), (.05, 1.85, 0), (.2, 1.98, 0), (.34, 2.1, 0)])], .045, 'cream', n=8)
def para(f):
    n = 12
    for i in range(n):
        a = (i + .5) / n * tau; B(M(0, 0, 0, 0, a), 0, .62, .72, .5, .82, .92, 'red' if i % 2 else 'cream', 4)
    B(M(), 0, 1.42, 0, .2, .14, .2, 'yellow'); lathe(M(0, .42, 0), [(1.48, -.1), (1.56, 0), (1.46, .1)], 'yellow', 48, cap=False)
    [tube([(math.sin(a) * 1.45, .38, math.cos(a) * 1.45), (math.sin(a) * .12, -1.7, math.cos(a) * .12)], .022, 'beam', n=6) for a in [(i + .5) / 6 * tau for i in range(6)]]
def bals(f):
    for i, (x, y, z, c, d) in enumerate(((-.95, 2.6, .1, '#ff3fbd', '#e0249c'), (.95, 2.6, .1, '#28ccff', '#10a4e6'), (0, 3.4, -.25, '#ffc928', '#f5a40c'))):
        mat(f'b{i}', c, d, rough=.18, spec=.8); q = M(x, y, z, 0, 0, -x * .12); B(q, 0, 0, 0, .86, 1.04, .86, f'b{i}', 5); lathe(q @ M(0, -1.2, 0), [(.16, 0), (.05, .16), (.02, .2)], f'b{i}', 14)
        tube([q @ Vector((0, -1.18, 0)), Vector((x * .35, .9, 0)), Vector((0, .2, 0))], .03, 'cream', n=6)
def disc3(m):
    mat('tr', '#ff3d4f', '#e8283a', rough=.35, spec=.5); mat('tw', '#fffaf0', '#f2eadb', rough=.45); lathe(m @ FR, [(0, -.22), (1.62, -.22), (1.72, -.1), (1.72, .1), (1.62, .16), (0, .16)], 'wood2', 56)
    for r, c, z in ((1.5, 'tw', .16), (1.2, 'tr', .2), (.84, 'tw', .24), (.5, 'tr', .28), (.22, 'yellow', .32)): lathe(m @ FR, [(0, 0), (r, 0), (r, z), (r - .04, z + .03), (0, z + .03)], c, 56)
def tgt(f):
    m = M(0, 0, 0, 0, .55 * math.sin(f * tau)); disc3(m)
    for s in (-1, 1):
        q = m @ M(s * 1.6, .1, -.05, 0, 0, s * (.15 + .55 * math.sin(f * tau * 2)))
        for i in range(5): t = i / 4; b = s * (1.35 - t * .95); l = 1.5 * (1 - .4 * t); B(q @ M(0, -.1 * i, -.03 * i, 0, 0, -b), 0, l * .5, 0, .2, l * .55, .06, 'white')
def stand(f): disc3(M(0, 0, 0, 0, .3)); [tube([(s * .5, -.6, -.1), (s * 1.0, -1.85, .1)], .13, 'wood2', n=10) for s in (-1, 1)]; tube([(0, -.3, -.2), (0, -1.75, -.9)], .12, 'wood2', n=10)
def dyn(f):
    m = M(0, 0, 0, 0, f * tau); mat('tred', '#ff3b28', '#e02a1c', rough=.38, spec=.5)
    for x, z in ((-.24, -.14), (.24, -.14), (0, .27)): lathe(m @ M(x, -.72, z), [(0, 0), (.2, 0), (.25, .05), (.25, 1.3), (.2, 1.36), (0, 1.36)], 'tred', 24); [lathe(m @ M(x, y, z), [(.2, 0), (.27, 0), (.27, .1), (.2, .1)], 'cream', 24, cap=False) for y in (-.7, .5)]
    lathe(m @ M(0, -.16, 0), [(.44, 0), (.53, .02), (.53, .3), (.44, .32)], 'beam', 30, cap=False); star5(m @ M(0, 0, .54), .18, .06, 'yellow')
    tube([m @ Vector(v) for v in curve([(0, .6, 0), (.04, .85, 0), (.2, 1.0, 0), (.32, 1.1, 0)])], .045, 'cream', n=8); neon('sp', '#ffd84a', 9); [lathe(m @ M(.34, 1.12, 0, 0, 0, i / 7 * tau), [(.05, .02), (0, .22)], 'sp', 6) for i in range(7)]
def nade(f):
    m = M(0, 0, 0, 0, f * tau); mat('ng', '#5fae3a', '#47902a', rough=.42, spec=.45); mat('ng2', '#3c7a22', '#336b1d', rough=.5); B(m, 0, -.1, 0, .62, .74, .62, 'ng2', 4)
    for j in range(5):
        v = (j - 2) * .52
        for i in range(8): a = (i + .5) / 8 * tau; box(m @ M(math.sin(a) * .57 * math.cos(v), -.1 + math.sin(v) * .7, math.cos(a) * .57 * math.cos(v), 0, a) @ M(rx=-v), (.36 * math.cos(v), .26, .16), 'ng', .06, seg=3)
    lathe(m @ M(0, .56, 0), [(.3, 0), (.3, .14), (.2, .18), (.2, .34), (0, .36)], 'gold', 28); box(m @ M(.32, .62, 0, 0, 0, -.5), (.62, .09, .2), 'steel', .03, seg=2); box(m @ M(.62, .28, 0, 0, 0, -1.25), (.6, .08, .2), 'steel', .03, seg=2); ring(m @ M(-.42, .74, 0) @ FR, .2, .04, 'gold', 24)
def snowb(f):
    m = M(0, 0, 0, 0, f * tau); mat('sn', '#ffffff', '#dcecff', rough=.8); ball(m, 'sn', sub=4, wob=.05)
    rnd = np.random.default_rng(4)
    for i in range(16): v = rnd.normal(size=3); v /= np.linalg.norm(v); B(m, *(v * .9), .2, .2, .2, 'sn')
def paintb(f):
    m = M(0, 0, 0, .3, f * tau); mat('pk', '#ff43b8', '#f0209c', rough=.15, spec=.9); ball(m, 'pk', sub=5)
    rnd = np.random.default_rng(7)
    for i, c in enumerate(['#ffd23f', '#28ccff', '#7dff5a', '#ffd23f', '#28ccff', '#7dff5a', '#ff8a2a', '#ff8a2a']):
        mat(f'q{i}', c, c, rough=.15, spec=.9); v = rnd.normal(size=3); v /= np.linalg.norm(v); [B(m, *((v + rnd.normal(size=3) * .3 * (k > 0)) * .8), *(3 * [.27 if k == 0 else .22]), f'q{i}') for k in range(4)]
def chest(f):
    m = M(0, 0, 0, 0, .5 * math.sin(f * tau)); mat('cw', '#8d3fd0', '#7430b4', rough=.4, spec=.4); mat('cw2', '#a254e6', '#8a40cc', rough=.4, spec=.4)
    box(m @ M(0, .5, 0), (2.1, .95, 1.35), 'cw', .08, seg=3); lathe(m @ M(-1.05, .98, 0, 0, 0, -tau / 4), [(0, 0), (.66, 0), (.7, .05), (.7, 2.05), (.66, 2.1), (0, 2.1)], 'cw2', 40)
    for x in (-.8, 0, .8): box(m @ M(x, .5, 0), (.2, 1.02, 1.46), 'gold', .04, seg=2); lathe(m @ M(x - .1, .98, 0, 0, 0, -tau / 4), [(.68, 0), (.77, .02), (.77, .18), (.68, .2)], 'gold', 40, cap=False)
    box(m @ M(0, .98, 0), (2.2, .13, 1.46), 'gold', .04, seg=2); box(m @ M(0, .06, 0), (2.2, .13, 1.46), 'gold', .04, seg=2); box(m @ M(0, .86, .78), (.5, .56, .14), 'gold', .08, seg=3); star5(m @ M(0, .88, .87), .2, .08, 'np')
def rip(f):
    m = M(0, 0, 0, 0, .35); mat('gs', '#a9a6c4', '#8d8aac', rough=.8); mat('leaf', '#6cc04a', '#4c9c34', rough=.7); P = [(-.72, 0), (-.72, 1.2)] + [(math.sin(a) * .72, 1.2 + math.cos(a) * .66) for a in np.linspace(-tau / 4, tau / 4, 15)] + [(.72, 1.2), (.72, 0)]
    plate(m, P[::-1], .42, 'gs', r=.07); box(m @ M(0, .06, 0), (1.9, .24, .9), 'gs', .08, seg=3); B(m, 0, 1.18, .24, .34, .32, .1, 'white', 4); box(m @ M(0, .9, .26), (.34, .24, .1), 'white', .06, seg=3)
    [B(m, s * .13, 1.17, .33, .09, .11, .05, 'ink') for s in (-1, 1)]; [box(m @ M(x, .84, .32), (.03, .14, .03), 'ink', .0) for x in (-.07, 0, .07)]; [lf(m, s * x, .1, .5, a, .42, .16, 'leaf') for s in (-1, 1) for x, a in ((.7, .4), (.9, -.5), (.55, 0))]
def bee(f):
    m = M(0, 0, 0, 0, .35); a = .5 + .9 * f; mat('by', '#ffc928', '#f5a80c', rough=.4)
    B(m, 0, 0, 0, .62, .46, .46, 'by', 4); [lathe(m @ M(x, 0, 0, 0, 0, tau / 4), [(r - .05, -.08), (r + .02, -.06), (r + .02, .06), (r - .05, .08)], 'ink', 30, cap=False) for x, r in ((-.28, .41), (.04, .46))]; lathe(m @ M(-.58, 0, 0, 0, 0, tau / 4), [(.1, 0), (0, .24)], 'ink', 10)
    [eye(m @ M(ry=.1), .44, .1, s * .22 + .12, .13, .2) for s in (-1, 1)]; [B(m @ M(-.02, .4, s * .14, s * a, 0, .3), 0, .38, 0, .24, .42, .04, 'white') for s in (-1, 1)]
T = {'tnt': (tnt, [0]), 'para': (para, [0]), 'bals': (bals, [0]), 'tgt': (tgt, POSE(8)), 'stand': (stand, [0]), 'dyn': (dyn, POSE(8)), 'nade': (nade, POSE(8)), 'snowb': (snowb, POSE(6)), 'paintb': (paintb, POSE(8)), 'chest': (chest, POSE(8)), 'rip': (rip, [0]), 'bee': (bee, [0, 1])}
if __name__ == '__main__':
    W.T = T
    for k in T:
        if not W.ONLY or k in W.ONLY: W.PX = {'dyn': 3.6, 'nade': 3.2, 'tgt': 2, 'stand': 2, 'para': 2, 'bals': 2}.get(k, 2.6); W.thing(k); print('done', k, JS['o_' + k], flush=True)
    json.dump(JS, open(f'{OUT}/things_{"_".join(W.ONLY)[:20] or "all"}.json', 'w'))
