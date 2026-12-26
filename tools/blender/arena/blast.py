"""ZERA! BLAST: inside the clock tower.   python tools/blender/arena/blast.py out_dir [quality 0..1] [view|wall|floor|props]"""
import sys, os, json, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit; from kit import *
OUT = sys.argv[1]; Q = float(sys.argv[2]) if len(sys.argv) > 2 else 1; ONLY = sys.argv[3] if len(sys.argv) > 3 else ''; os.makedirs(OUT, exist_ok=True); sc = start(); tau = math.tau
FL, RIM, RIMN = -6.6, 10.15, 40; WR = 20.2                     # tower floor, ring of posts, radius of the wall
mat('oak', '#b87440', '#6b3f20', 'wood'); mat('oak2', '#9a5c30', '#58331c', 'wood'); mat('oak3', '#d08c4e', '#8a5528', 'wood'); mat('beam', '#7d4a28', '#452818', 'wood'); mat('red', '#b8402c', '#74201c', 'wood'); mat('teal', '#1f7f86', '#12525e', 'stone', scale=.5)
mat('brick', '#b0634c', '#7a3f36', 'stone'); mat('brick2', '#94503f', '#66352f', 'stone'); mat('mortar', '#4a3230', '#3a2627', 'stone'); mat('stone', '#b6a694', '#7f7268', 'stone'); mat('moss', '#6fae4c', '#3f7a38', 'stone')
mat('brass', '#ffc447', '#d98f22', rough=.3, spec=.7); mat('copper', '#ee8248', '#b8552c', rough=.35, spec=.6); mat('iron', '#5e5a68', '#3c3a48', rough=.4, spec=.6); mat('dark', '#2a2430'); mat('ivory', '#fff0d2', '#e8cfa0'); mat('glass', '#ffd48a', glow=1.4); mat('pane', '#ffbe62', '#ff9a48', glow=1.15); mat('pane2', '#e29ad8', '#b87ad0', glow=1.0); mat('flame', '#ffd267', glow=6); mat('sand', '#ffd36a', '#f0b040', glow=.3)
S = lambda x, y, z, a, b, c, m, g='static', rx=0, ry=0, rz=0, sub=3: ball(M(x, y, z, rx, ry, rz, (a, b, c)), m, g, sub)
ring = lambda x, y, z, r, t, m, g='static', n=24, k=7: tube([(x + math.sin(i / n * tau) * r, y, z + math.cos(i / n * tau) * r) for i in range(n)], t, m, g, k, closed=True)
def cog(m, r, t, mt, n=12, g='static', hub='copper'):
    P = []
    for i in range(n):
        a = i / n * tau; w = tau / n
        for k, q in ((-.30, .84), (-.2, 1), (.2, 1), (.30, .84)): P.append((math.sin(a + k * w) * r * q, math.cos(a + k * w) * r * q))
    # an open wheel: rim made of a ring, spokes and a hub
    for i in range(n):
        a = i / n * tau; box(m @ M(math.sin(a) * r * .9, math.cos(a) * r * .9, 0, 0, 0, -a), (r * tau / n * .52, r * .26, t), mt, r * .03, g)
    prof = [(r * .62, -t * .5), (r * .82, -t * .5), (r * .84, -t * .4), (r * .84, t * .4), (r * .82, t * .5), (r * .62, t * .5), (r * .6, t * .4), (r * .6, -t * .4), (r * .62, -t * .5)]; lathe(m @ M(0, 0, 0, tau / 4), prof, mt, 36, g, cap=False)
    for i in range(5): a = i / 5 * tau; box(m @ M(math.sin(a) * r * .38, math.cos(a) * r * .38, 0, 0, 0, -a), (r * .15, r * .56, t * .7), mt, r * .02, g)
    lathe(m @ M(0, 0, 0, tau / 4), [(0, -t * .8), (r * .2, -t * .8), (r * .24, -t * .6), (r * .24, t * .6), (r * .2, t * .8), (0, t * .8)], hub, 20, g); lathe(m @ M(0, 0, t * .8, tau / 4), [(r * .1, 0), (r * .1, t * .25), (0, t * .25)], 'iron', 6, g)
# ---------------------------------------------------------------- one stretch of the wall, photographed from the front far away from the rest: a pier and two tall windows
PX, PW_, PH = 400, 8.8, 16.6
def panel():
    g = 'panel'; H = .62; n = round(PH / H); H = PH / n
    win = lambda x, y: any(abs(x - c) < 1.12 and 5.4 < y < 11.7 + math.sqrt(max(0, 1.12 ** 2 - (x - c) ** 2)) for c in (3.1, 6.5)); box(M(PX + PW_ / 2, PH / 2, -.5), (PW_ + 6, PH + 1, .3), 'mortar', 0, g)
    for r in range(n):
        k = 8 if r % 2 else 7.999; w = PW_ / 8; a = -w * 1.5 + (r % 2) * w / 2
        while a < PW_ + w:
            i = round(a / w * 2) % 16; R.seed(r * 100 + i); y = (r + .5) * H; x = a + w / 2; a += w
            if win(x - .3, y) or win(x + .3, y) or win(x, y): continue
            d = R.uniform(-.05, .08); box(M(PX + x, y, d - .2, 0, 0, R.uniform(-.014, .014)), (w - .07, H - .07, .4), 'brick' if R.random() < .6 else 'brick2', .06, g, 2, .014)
    for c in (3.1, 6.5):
        x = PX + c; box(M(x, 8.6, -.32), (2.2, 7, .08), 'pane' if c < 5 else 'pane2', 0, g)
        for i in range(9): a = i / 8 * math.pi; box(M(x + math.cos(a) * 1.22, 11.7 + math.sin(a) * 1.22, .05, 0, 0, a), (.4, .46, .45), 'stone', .05, g, 2, .012)
        for s in (-1, 1): [box(M(x + s * 1.22, 5.7 + j * .75, .05), (.4, .69, .45), 'stone', .05, g, 2, .012) for j in range(8)]
        box(M(x, 5.3, .16), (3, .34, .75), 'stone', .07, g, 2, .01); [box(M(x, y, -.2), (2.2, .1, .14), 'beam', .02, g) for y in (6.8, 8.3, 9.8, 11.3)]; box(M(x, 8.7, -.2), (.12, 7, .14), 'beam', .02, g); lamp(x, 8.6, 1.5, '#ffb870', 60, .8)
    for y in (3.9, 14.4):
        box(M(PX + PW_ / 2, y, .1), (PW_ + 4, .55, .7), 'beam', .06, g)
        for i in range(9): ball(M(PX + i * PW_ / 8, y, .46, s=(.09, .09, .05)), 'brass', g, 2)
# ---------------------------------------------------------------- the oak floor and the great dial under the stones: photographed from above
def floor():
    g = 'floor'; z = -21; r = 0
    while z < 17:
        x = -24 - R.uniform(0, 4)
        while x < 24: l = R.uniform(4, 7.5); box(M(x + l / 2, FL - .1 + R.uniform(-.02, .02), z + .5), (l - .05, .2, .95), ('oak', 'oak2', 'oak', 'oak3')[R.randrange(4)], .03, g, 1); [ball(M(x + u, FL + .0, z + v, s=(.06, .03, .06)), 'iron', g, 1) for u in (.25, l - .25) for v in (.25, .75)]; x += l
        z += 1
    y = FL + .7; lathe(M(0, y, 0), [(12.4, -.4), (12.4, 0), (0, .01)], 'teal', 72, g, cap=False)
    for k in range(60): a = k / 60 * tau; b = k % 5 == 0; box(M(math.sin(a) * (10.6 if b else 11.6), y + .08, math.cos(a) * (10.6 if b else 11.6), 0, a), (.42 if b else .12, .14, 2.4 if b else .5), 'brass', .05, g)
    for r_, t in ((8.8, .16), (5.2, .2), (5.7, .07), (12.1, .1)): ring(0, y + .05, 0, r_, t, 'brass', g, 80)
    for i in range(16): a = i / 16 * tau; plate(M(math.sin(a) * 3.3, y + .08, math.cos(a) * 3.3, -tau / 4, a, 0), [(-.28, .6), (0, -1.25 if i % 2 else -.7), (.28, .6)], .14, 'brass' if i % 2 else 'copper', g, .03)
    lathe(M(0, y, 0), [(2.4, 0), (2.4, .1), (2.1, .3), (0, .6)], 'brass', 40, g)
    for i in range(8): a = (i + .5) / 8 * tau; cog(M(math.sin(a) * 7, y + .05, math.cos(a) * 7, tau / 4, a), 1.45 if i % 2 else 1.1, .16, ('copper', 'brass')[i % 2], 12, g, 'iron')
    lathe(M(0, FL, 0), [(13.7, 0), (13.7, .9), (13.6, 1.05), (12.6, 1.05), (12.5, .9), (12.5, .5)], 'brass', 96, 'drum', cap=False); ring(0, FL + 1.05, 0, 13.55, .1, 'copper', 'drum', 96); ring(0, FL + 1.05, 0, 12.65, .1, 'copper', 'drum', 96)
    for i in range(24): a = i / 24 * tau; lathe(M(math.sin(a) * 13.1, FL + 1.04, math.cos(a) * 13.1), [(.2, 0), (.19, .07), (.1, .12), (0, .13)], 'iron', 10, 'drum')
# ---------------------------------------------------------------- real things
def posts():
    for i in range(RIMN):
        a = i / RIMN * tau + .04; x, z = math.cos(a) * RIM, math.sin(a) * RIM; y = -.04; lathe(M(x, y, z, 0, R.uniform(0, 6)), [(1.05, -6.5), (.84, -3.4), (.8, -1.7), (.86, -.66), (.94, -.6), (.96, -.2), (.92, -.12), (.9, 0), (0, .02)], 'stone', 10, f=lambda q, h: 1 + (.03 * math.sin(q * 3 + i) if h < -.2 else 0)); ring(x, y - .3, z, .955, .07, 'brass', n=14, k=5)
    for i, a in enumerate((.31, 1.25, 2.2, 2.98, 3.93, 4.4, 5.2, 5.82)): x, z = math.cos(a) * RIM, math.sin(a) * RIM; lathe(M(x, 1.2, z), [(.24, 0), (.26, .05), (.12, .08), (.12, .1)], 'brass', 12); lathe(M(x, 1.28, z), [(.12, 0), (.125, .36), (.1, .42), (0, .4)], 'ivory', 10)
def barrel(x, z, k, lie=0, y=FL, ry=0):
    m = M(x, y + (.74 if lie else 1) * k * 1.25, z, tau / 4 if lie else 0, ry, 0, k * 1.25); lathe(m, [(.56, -1), (.6, -.98), (.7, -.5), (.74, 0), (.7, .5), (.6, .98), (.56, 1), (.54, .92), (0, .92)], 'oak3' if k > 1 else 'oak', 20)
    for y_ in (-.66, -.3, .3, .66): tube([m @ Vector((math.sin(i / 20 * tau) * (.755 - .1 * abs(y_)**1.5), y_, math.cos(i / 20 * tau) * (.755 - .1 * abs(y_)**1.5))) for i in range(20)], .045 * k, 'brass', n=5, closed=True)
def deck(x0, x1, z0, z1, y):
    x = x0
    while x < x1: box(M(x + .4, y - .1, (z0 + z1) / 2), (.76, .2, z1 - z0 + R.uniform(-.1, .1)), ('oak', 'oak3', 'oak')[R.randrange(3)], .03); x += .8
    for x in (x0 + .3, x1 - .2):
        for z in (z0 + .4, z1 - .4): box(M(x, (y + FL) / 2 - .1, z), (.45, y - FL - .2, .45), 'beam', .05); box(M(x, y - .35, (z0 + z1) / 2), (.36, .3, z1 - z0), 'beam', .04)
def bell(x, y, z, s, ry):
    m = M(x, y, z, 0, ry, 0, s); box(m @ M(0, .12, 0), (2.6, .24, 1.3), 'stone', .06, seg=2)
    for q in (-1, 1): box(m @ M(q * 1.05, 1.25, 0), (.26, 2.2, .3), 'red', .05); box(m @ M(q * 1.05, .35, 0), (.4, .3, .8), 'brass', .05)
    box(m @ M(0, 2.35, 0), (2.7, .28, .36), 'red', .06); lathe(m @ M(0, .75, 0), [(.78, 0), (.8, .08), (.66, .22), (.52, .6), (.46, .95), (.34, 1.2), (.12, 1.3), (.1, 1.45)], 'brass', 26); S_ = m @ M(0, .68, 0, s=.17); ball(S_, 'iron', sub=2); cog(m @ M(1.3, 1.9, .1, 0, 0, .2), .55, .14, 'copper', 10, hub='brass')
def hourglass(x, y, z, s, ry=0):
    m = M(x, y, z, 0, ry, 0, s)
    for h in (0, 2.3): lathe(m @ M(0, h, 0), [(.8, 0), (.84, .06), (.84, .2), (.7, .3), (0, .3)], 'brass', 24)
    for i in range(4): a = i / 4 * tau + .6; lathe(m @ M(math.sin(a) * .66, .3, math.cos(a) * .66), [(.07, 0), (.11, .3), (.06, .6), (.1, 1), (.06, 1.4), (.11, 1.7), (.07, 2)], 'red', 9)
    lathe(m, [(.44, .3), (.5, .55), (.42, .95), (.06, 1.3), (.42, 1.65), (.5, 2.05), (.44, 2.3)], 'glass', 20); 
    for h, r in ((.55, .515), (2.02, .515)): ring_ = [m @ Vector((math.sin(i / 20 * tau) * r, h, math.cos(i / 20 * tau) * r)) for i in range(20)]; tube(ring_, .03, 'sand', n=5, closed=True)
def candelabra(x, y, z, s):
    m = M(x, y, z, s=s); lathe(m, [(.62, 0), (.6, .12), (.3, .24), (.14, .4), (.2, .6), (.1, .8), (.12, 1.3), (.22, 1.4), (.1, 1.5), (.1, 2.1)], 'brass', 16)
    for q in (-1, 0, 1):
        if q: tube([m @ Vector(p) for p in ((0, 1.35, 0), (q * .5, 1.1, 0), (q * .95, 1.35, 0), (q * .95, 1.75, 0))], .07 * s, 'brass', n=7)
        h = 2.1 if q == 0 else 1.75; lathe(m @ M(q * .95, h, 0), [(.1, 0), (.3, .1), (.28, .16), (.15, .16), (.15, .75), (0, .74)], 'ivory', 12); lathe(m @ M(q * .95, h + .74, 0), [(0, 0), (.1, .14), (.06, .32), (0, .46)], 'flame', 8); lamp(x + q * .95 * s, y + (h + 1.4) * s, z + .3, '#ffae5a', 40, .2)
def cuckoo(x, y, z, s, ry):
    m = M(x, y, z, 0, ry, 0, s); box(m @ M(0, 1.6, 0), (2.1, 2.2, 1.2), 'oak', .06, seg=2); box(m @ M(0, .3, 0), (2.5, .6, 1.5), 'beam', .06, seg=2)
    for q in (-1, 1):
        for k in range(4): box(m @ M(q * (.28 + k * .38), 3.55 - k * .32, 0, 0, 0, -q * .7), (.56, .13, 1.75), 'teal', .03, seg=1, wob=.02)
        tube([m @ Vector((q * 1.12, .7, .55)), m @ Vector((q * 1.12, 2.6, .55))], .1 * s, 'brass', n=8)
    plate(m @ M(0, 2.7, .0), [(-1.05, 0), (1.05, 0), (0, .95)], 1.2, 'oak', r=.02); lathe(m @ M(0, 1.55, .6, tau / 4), [(.82, 0), (.86, .1), (.78, .14), (.74, .08), (0, .08)], 'brass', 28); lathe(m @ M(0, 1.55, .69, tau / 4), [(.72, 0), (0, .02)], 'ivory', 28)
    for i in range(12): a = i / 12 * tau; box(m @ M(math.sin(a) * .58, 1.55 + math.cos(a) * .58, .73, 0, 0, -a), (.05, .13, .04), 'dark', 0)
    for a, l in ((.9, .5), (-.7, .36)): box(m @ M(math.sin(a) * l / 2, 1.55 + math.cos(a) * l / 2, .76, 0, 0, -a), (.07, l, .04), 'dark', .01)
    for q, h in ((-.4, .1), (.4, -.1)): S_ = m @ M(q, h + .55, .85, s=(.13, .24, .13)); ball(S_, 'copper', sub=2)
    cog(m @ M(0, 3.75, .5), .42, .14, 'brass', 10)
def owl(x, y, z, s, ry):
    m = M(x, y, z, 0, ry, 0, s); [box(m @ M(0, .15 + i * .3, .0), (2.4 - i * .4, .3, 1.8 - i * .35), 'stone', .07, seg=2, wob=.02) for i in range(2)]; b = lambda px, py, pz, a, bb, c, mt, **k: ball(m @ M(px, py, pz, s=(a, bb, c), **k), mt, sub=3)
    b(0, 1.35, 0, .62, .8, .52, 'stone'); b(0, 2.15, .05, .56, .45, .46, 'stone')
    for q in (-1, 1): b(q * .23, 2.2, .42, .22, .22, .1, 'ivory'); b(q * .21, 2.2, .5, .1, .11, .06, 'dark'); b(q * .58, 1.35, .02, .16, .6, .36, 'stone', rz=q * .15); lathe(m @ M(q * .36, 2.45, 0, 0, 0, -q * .5), [(.16, 0), (0, .4)], 'stone', 8); [b(q * .2 + k * .09, .66, .42, .06, .06, .14, 'brass') for k in (-1, 0, 1)]
    lathe(m @ M(0, 2.12, .5, tau / 4 + .5), [(.08, 0), (0, .2)], 'brass', 8); [b(R.uniform(-1, 1), .35, R.uniform(.3, .8), .2, .1, .16, 'moss') for _ in range(6)]
def robot(x, y, z, s, ry):
    m = M(x, y, z, 0, ry, 0, s); b = lambda px, py, pz, a, bb, c, mt, **k: ball(m @ M(px, py, pz, s=(a, bb, c), **k), mt, sub=3)
    box(m @ M(0, 1.35, 0), (1.15, 1.1, .85), 'brass', .2, seg=3); box(m @ M(0, 1.3, .43), (.6, .55, .1), 'red', .05, seg=2); box(m @ M(0, 2.45, 0), (1.35, .95, .95), 'brass', .24, seg=3); box(m @ M(0, 2.45, .47), (1.0, .56, .1), 'dark', .12, seg=2); lathe(m @ M(0, 1.9, 0), [(.25, 0), (.25, .12)], 'copper', 14)
    for q in (-1, 1):
        tube([m @ Vector((q * .25 + math.cos(a) * .14, 2.43 + math.sin(a) * .13, .54)) for a in np.linspace(.3, math.pi - .3, 6)], .045 * s, 'flame', n=6); lathe(m @ M(q * .68, 2.45, 0, 0, 0, -q * tau / 4), [(.26, 0), (.26, .12), (.12, .2), (0, .2)], 'red', 14); b(q * .72, 1.7, 0, .24, .24, .24, 'red')
        up = q > 0; tube([m @ Vector(p) for p in (((.75, 1.65, 0), (1.1, 1.75, .1), (1.15, 2.2, .15)) if up else ((-.75, 1.65, 0), (-1.0, 1.3, .1), (-.85, 1.0, .35)))], .11 * s, 'copper', n=8); hx, hy, hz = (1.15, 2.35, .15) if up else (-.85, .95, .4); [b(hx + k * .1, hy + (.12 if up else -.05), hz, .07, .15, .1, 'brass') for k in (-1, 1)]
        lathe(m @ M(q * .3, .3, 0), [(.16, 0), (.16, .55)], 'copper', 12); box(m @ M(q * .32, .17, .1), (.5, .34, .75), 'red', .12, seg=2)
    lathe(m @ M(0, 2.9, 0), [(.12, 0), (.05, .1), (.05, .3)], 'copper', 10); b(0, 3.28, 0, .13, .13, .13, 'red')
def maker(x, y, z, s, ry):
    """the old clockmaker waves from his bench"""
    m = M(x, y, z, 0, ry, 0, s); b = lambda px, py, pz, a, bb, c, mt, **k: ball(m @ M(px, py, pz, s=(a, bb, c), **k), mt, sub=3); SK, SH, AP = '#ffb98c', '#f3e6d0', '#8a4a2a'
    b(0, 1.2, 0, .82, .95, .68, SH); box(m @ M(0, 1.0, .5, -.1), (1.1, 1.1, .4), AP, .16, seg=2); cog(m @ M(0, 1.0, .73, -.1), .24, .08, 'brass', 9); b(0, 1.95, .15, .6, .16, .5, '#d8322c'); b(0, 2.6, 0, .72, .72, .66, SK)
    for q in (-1, 1): lathe(m @ M(q * .3, .3, .05), [(.24, -.3), (.24, .3)], '#5a4a6a', 12); box(m @ M(q * .32, .12, .15), (.44, .28, .75), 'dark', .1, seg=2); b(q * .6, 2.55, .1, .26, .34, .3, 'ivory'); b(q * .28, 2.35, .55, .33, .18, .2, 'ivory', rz=-q * .35); tube([m @ Vector((q * .24 + math.cos(a) * .12, 2.72 + math.sin(a) * .09, .62)) for a in np.linspace(.2, math.pi - .2, 6)], .035 * s, 'dark', n=6); b(q * .25, 2.93, .55, .17, .07, .08, 'ivory', rz=q * .2); lathe(m @ M(q * .24, 3.2, .52, tau / 4 - .3), [(.2, 0), (.22, .06), (.18, .12), (.16, .06), (0, .06)], 'brass', 14)
    b(0, 2.52, .7, .17, .15, .16, '#ff9a70'); b(0, 2.12, .5, .24, .2, .16, 'ivory'); b(0, 3.1, -.05, .78, .42, .74, AP); b(0, 3.02, .5, .58, .09, .34, AP)
    tube([m @ Vector(p) for p in ((.62, 1.75, 0), (1.15, 1.75, .15), (1.25, 2.4, .25))], .21 * s, SH, n=10); b(1.27, 2.72, .28, .22, .26, .16, AP); [b(1.27 + k * .11, 2.98 - abs(k) * .03, .28, .06, .17, .07, AP) for k in (-1, 0, 1)]; b(1.02, 2.72, .32, .13, .07, .07, AP, rz=-.4); tube([m @ Vector(p) for p in ((-.62, 1.75, 0), (-1.0, 1.3, .2), (-.7, 1.1, .6))], .21 * s, SH, n=10); b(-.62, 1.08, .66, .19, .19, .19, AP)
def lantern(x, y, z, s=1):
    m = M(x, y, z, s=s); lathe(m, [(.4, 0), (.42, .12), (.34, .2), (.3, .2), (.36, .5), (.32, .85), (.24, .9), (.38, .95), (.22, 1.15), (.1, 1.2), (0, 1.2)], 'copper', 16); lathe(m, [(.33, .22), (.4, .5), (.35, .84)], 'glass', 16, cap=False); tube([m @ Vector((math.cos(a) * .38, 1.0 + math.sin(a) * .5, 0)) for a in np.linspace(0, math.pi, 9)], .035 * s, 'copper', n=6); lamp(x, y + .5 * s, z + .5, '#ffae5a', 60, .3)
def spring(x, y, z, s): m = M(x, y, z, s=s); lathe(m, [(.7, 0), (.72, .3), (.6, .4), (0, .4)], 'brass', 18); tube([m @ Vector((math.sin(i * .5) * .45, .45 + i * .034, math.cos(i * .5) * .45)) for i in range(50)], .085 * s, 'copper', n=7); lathe(m @ M(0, 2.15, 0), [(.6, 0), (.6, .2), (.45, .3), (0, .3)], 'brass', 18)
def props():
    posts()
    for a in ((-14.8, 6.8, 1.15), (-16.8, 7.8, 1), (14.9, 7.2, 1.15), (16.8, 6.3, .95), (-18, 1.6, 1), (18.1, 1, 1.05)): barrel(*a)
    barrel(-15.2, 9.6, .9, 1, ry=.7); barrel(15.9, 9.4, .95, 1, ry=.7)
    deck(-17.4, -11.6, -4.6, 3, -2.4); deck(11.6, 17.4, -4.6, 3, -2.4)
    bell(-13.2, -2.4, -2.6, 1.25, .35); hourglass(-13.1, -2.4, .9, 1.15, .2); lantern(-15.9, -2.4, 1.6, 1.3); owl(13.3, -2.4, -2.4, 1.15, -.35); candelabra(13.1, -2.4, 1, 1.15); lantern(15.9, -2.4, 1.8, 1.3); spring(-15.8, -2.4, -.6, .9); spring(15.9, -2.4, -.4, .9)
    for q in (-1, 1): lathe(M(q * 9.6, FL, -10.3), [(2.7, 0), (2.7, .5), (2.3, .7), (2.1, 4.2), (2.5, 4.5), (2.5, 4.8), (0, 4.8)], 'oak2', 24); ring(q * 9.6, FL + 4.65, -10.3, 2.52, .12, 'brass', n=28); ring(q * 9.6, FL + .55, -10.3, 2.6, .12, 'brass', n=28)
    maker(-9.6, FL + 4.8, -10.2, 1.05, .35); robot(9.6, FL + 4.8, -10.2, 1.0, -.35); cuckoo(0, -1.9, -14.6, 1.3, 0)
    lathe(M(0, FL, -14.6), [(2.6, 0), (2.6, .5), (2.2, .7), (2.1, 4.2), (2.4, 4.7), (0, 4.7)], 'oak2', 24); ring(0, FL + 4.5, -14.6, 2.36, .12, 'brass', n=28)
    # piers and beams in front of the brick wall
    for i in range(26):
        if i % 3: continue
        a = math.pi * (.93 + i / 25 * 1.14); x, z = math.cos(a) * (WR + .2), math.sin(a) * (WR - .6); m = M(x, 0, z, 0, -a - tau / 4)
        for y in np.arange(FL, 9, 1.25): box(m @ M(R.uniform(-.03, .03), y + .62, .3), (1.6, 1.18, 1.3), 'brick' if R.random() < .5 else 'brick2', .09, seg=2, wob=.03)
        box(m @ M(0, FL + .4, .5), (2.1, .8, 1.9), 'stone', .1, seg=2); box(m @ M(0, 1.6, .5), (1.9, .4, 1.7), 'stone', .08, seg=2); tube([m @ Vector(p) for p in ((0, 1.0, 1.0), (0, 1.0, 1.7))], .07, 'iron', n=6); q = m @ Vector((0, .1, 1.75)); lantern(q.x, q.y - .5, q.z, 1)
    # pipes and gear stacks on the oak floor
    for x, z, r, h in ((-17.6, -7, 1.5, .3), (-17, -6.4, 1, .75), (17.7, -7.2, 1.5, .3), (17.2, -6.2, 1, .75), (-5.2, -15.4, 1.3, .3), (5.4, -15.2, 1.4, .3), (-18, 11, 1.4, .3), (18.2, 11.4, 1.5, .3)): cog(M(x, FL + h, z, tau / 4, R.uniform(0, 1)), r, .36, 'copper' if h > .5 else 'brass', 12)
    for q in (-1, 1): tube([(q * 19, 3.2, -9), (q * 18.6, 3.2, -3), (q * 18.6, 2.6, 4)], .22, 'copper', n=10); tube([(q * 18.8, 3.8, -9), (q * 18.4, 3.8, -3), (q * 18.4, 3.6, 5)], .13, 'brass', n=8)
panel(); R.seed(7); floor(); props()
# ---------------------------------------------------------------- light: evening sun through the windows, a big warm lamp over the clock face, lanterns
sky('#a9b8e8', '#6a4a5e', .55); sun((-11, 21, -9), '#ffdcae', 2.2, .12); lamp(0, 7, .5, '#ffc070', 2600, 1.2)
for i in range(26):
    if i % 3 == 0: continue
    a = math.pi * (.93 + i / 25 * 1.14); lamp(math.cos(a) * 17.2, 0, math.sin(a) * 16.6, ('#ffc27a', '#ffb070', '#e6a0d0')[i % 3], 130, 1.4)
pa, fl, dr, st = join('panel'), join('floor'), join('drum'), join('static'); EXP = 1.25; FB = (-21.5, 21.5, -20, 15); JS = {}
if ONLY == 'view': kit.look((0, math.sin(1) * 27, .75 + math.cos(1) * 27), (0, 0, .75), 42, OUT + '/view', exp=EXP, samples=24); kit.look((PX + PW_ / 2, 8, 24), (PX + PW_ / 2, 8, 0), 42, OUT + '/viewp', w=640, h=640, exp=EXP, samples=16); sys.exit()
if ONLY in ('', 'wall'): JS['wall'] = store(film(kit.camera(PX, PX + PW_, PH, 0, int(768 * Q), 64, [], OUT + '/wall.exr', front=30), EXP), q=84); json.dump(JS, open(OUT + '/wall.json', 'w'))
if ONLY in ('', 'floor'):
    JS = {'floor': store(film(kit.camera(*FB, int(2048 * Q), int(72 * Q), [st], OUT + '/floor.exr'), EXP), q=85)}; json.dump(JS, open(OUT + '/floor.json', 'w'))
    export([card('floor', [(FB[0], FL, FB[3]), (FB[1], FL, FB[3]), (FB[1], FL, FB[2]), (FB[0], FL, FB[2])], [(0, 1), (1, 1), (1, 0), (0, 0)])], OUT + '/sheet.glb')
if ONLY in ('', 'props'):
    # the drum joins the baked things, its ring stands a little proud of the photograph
    kit.VIEW[:] = [Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e))) for a in (-.6, -.3, 0, .3, .6) for e in (.75, .95, 1.15)]; bpy.ops.object.select_all(action='DESELECT'); st.select_set(True); dr.select_set(True); bpy.context.view_layer.objects.active = st; bpy.ops.object.join(); cull(st, FL)
    px = bake([st], int(2048 * Q), int(110 * Q));  np.save(OUT + '/props.npy', px); JS = {'props': store(film(tidy(px), EXP), q=86)}; export([st], OUT + '/props.glb'); json.dump(JS, open(OUT + '/props.json', 'w'))
