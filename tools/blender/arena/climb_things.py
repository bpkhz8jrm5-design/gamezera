"""ZERA! CLIMB: everything that stands, rolls or flies on the floors.   python tools/blender/arena/climb_things.py out_dir [quality 0..1] [name,name]
Each thing is photographed in every pose it needs, side by side in one strip. One unit is 20 steps of the game, y = 0 is where the feet stand.
In the page: n = poses, w and h = size of one pose in steps, f = how far it reaches below the feet."""
import sys, os, json, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
WANT = sys.argv[3].split(',') if len(sys.argv) > 3 else []; sys.argv[3:] = ['none']
import climb as C; from climb import *; ONLY = WANT
from scipy import ndimage as nd
U = 20; PX = 2.9; C.P = .3
def star5(m, r, d, mt): plate(m, star(r, r * .48), d, mt, r=.02)
def bolt(m, s, mt, d=.08): plate(m @ M(s=(s, s, 1)), [(.12, .5), (-.3, -.06), (-.03, -.06), (-.14, -.5), (.3, .1), (.04, .1)], d, mt, r=.01)
def eye(m, x, y, z, r, look=.3, brow=0, mt='white'):
    B(m, x, y, z, r, r * 1.12, r * .55, mt); B(m, x + r * look, y - r * .05, z + r * .4, r * .5, r * .6, r * .25, 'ink'); B(m, x + r * look + r * .16, y + r * .22, z + r * .62, r * .16, r * .18, r * .08, 'white', 2)
    if brow: box(m @ M(x, y + r * .95, z + r * .35, 0, 0, brow), (r * 2.3, r * .5, r * .4), 'ink', r * .15, seg=2)
def wing(m, s, a, L, mt, tip, n=6):
    """feathers fanned out from the shoulder; a = how far it is raised"""
    q = m @ M(0, 0, 0, -s * a)
    for i in range(n):
        t = i / (n - 1); b = .18 - t * 1.15; l = L * (1 - .42 * t); d = Vector((math.sin(b), 0, s * math.cos(b)))
        B(q @ M(d.x * l * .5, -.02 * i, d.z * l * .5, 0, math.atan2(d.x, d.z)), 0, 0, 0, L * .13, .045, l * .55, mt); B(q @ M(d.x * l * .92, -.02 * i, d.z * l * .92, 0, math.atan2(d.x, d.z)), 0, 0, 0, L * .1, .05, l * .2, tip)
    B(q, -.1, .03, s * L * .2, L * .3, .08, L * .3, mt)
# ---------------------------------------------------------------- the things; f = pose, 0..1 through the movement
def robot(f):
    m = M(0, 0, 0, 0, .42); a = math.sin(f * tau); neon('eye', '#4ff4ff', 8); neon('tip', '#ff4a4a', 6)
    for s in (-1, 1):
        q = m @ M(0, .27, s * .36); box(q, (1.16, .5, .3), 'ink', .2, seg=5); [lathe(q @ M(x, 0, s * .15) @ (FR if s > 0 else M(rx=-tau / 4)), [(.15, 0), (.13, .04), (0, .05)], 'yellow', 16) for x in (-.33, 0, .33)]
        [box(q @ M(math.cos(k) * .3 + (.28 if math.cos(k) > 0 else -.28), math.sin(k) * .27, 0, 0, 0, k), (.07, .07, .32), 'steel', .01) for k in [(i + f * 2) / 10 * tau for i in range(10)]]
    b = m @ M(0, .0 + abs(a) * .03, 0, 0, 0, a * .03); box(b @ M(0, .82, 0), (.95, .72, .72), 'red', .16, seg=4); box(b @ M(.02, .82, .37), (.5, .4, .06), 'white', .05, seg=2); star5(b @ M(.02, .82, .42), .16, .05, 'yellow'); lathe(b @ M(0, 1.16, 0), [(.2, 0), (.2, .14)], 'dsteel', 20)
    h = b @ M(0, 1.6, 0, 0, 0, a * .05); box(h, (1.12, .74, .82), 'white', .2, seg=5); box(h @ M(.05, 0, .39), (.88, .5, .08), 'black', .1, seg=3); [box(h @ M(.05 + s * .2, .02, .45, 0, 0, s * .28), (.2, .15, .03), 'eye', .05, seg=2) for s in (-1, 1)]; box(h @ M(.05, -.15, .44), (.24, .04, .02), 'eye', .01)
    for s in (-1, 1): lathe(h @ M(s * .55, 0, 0, 0, 0, -s * tau / 4), [(.22, 0), (.22, .09), (.12, .14), (0, .14)], 'orange', 24)
    tube([h @ Vector((0, .35, 0)), h @ Vector((a * .03, .55, 0))], .03, 'steel'); B(h, a * .04, .62, 0, .09, .09, .09, 'tip')
    for s in (-1, 1):
        u = b @ M(s * .5, 1.0, .1, s * a * .5); B(u, 0, 0, 0, .16, .16, .16, 'steel'); tube([u @ Vector((0, 0, 0)), u @ Vector((s * .2, -.24, .1)), u @ Vector((s * .2, -.4, .3))], .08, 'dsteel', n=10); [box(u @ M(s * .2 + k * .1, -.42, .42, .3, 0, k * .3), (.07, .12, .24), 'orange', .03, seg=2) for k in (-1, 1)]
def barrel(f):
    m = M(0, .84, 0, 0, .5) @ M(0, 0, 0, 0, 0, -f * tau / 5); L = .62; mat('oak', '#cf8a48', '#b8743a', rough=.5); mat('oak2', '#b06f36', '#985c2a', rough=.5)
    for i in range(10):
        a = (i + .5) / 10 * tau; q = [(z, (.84 - .14 * (z / L) ** 2)) for z in np.linspace(-L, L, 7)]
        tube([m @ Vector((math.sin(a) * (r - .12), math.cos(a) * (r - .12), z)) for z, r in q], .225, ('oak', 'oak2')[i % 2], n=14)
    lathe(m @ FR, [(0, L - .1), (.66, L - .1)], 'oak2', 40); lathe(m @ M(ry=tau / 2) @ FR, [(0, L - .1), (.66, L - .1)], 'oak2', 40)
    for z in (-.5, -.2, .2, .5): r = .9 - .14 * (z / L) ** 2 + .06; lathe(m @ M(0, 0, z) @ FR, [(r - .08, -.06), (r, -.055), (r, .055), (r - .08, .06)], 'steel', 48, cap=False)
    lathe(m @ M(0, 0, L - .06) @ FR, [(.62, 0), (.76, 0), (.76, .1), (.62, .1), (.62, 0)], 'steel', 48, cap=False); star5(m @ M(0, 0, L), .42, .1, 'yellow')
    for i in range(10): a = i / 10 * tau; B(m, math.sin(a) * .69, math.cos(a) * .69, L + .05, .04, .04, .03, 'dsteel', 2)
def bird(m, f, kind):
    c, t, w = {'crow': ('#4a4372', '#241c48', '#6a61a0'), 'pigeon': ('#8d83b8', '#ff4fc0', '#b8b0dc'), 'blue': ('#3f9df5', '#1f62d0', '#6fc0ff')}[kind]; mat('fur', c, c, rough=.5); mat('tipc', t, t, rough=.5); mat('wingc', w, w, rough=.55); mat('belly', {'crow': '#6d659c', 'pigeon': '#cfc6e8', 'blue': '#ffe9cc'}[kind], rough=.6)
    B(m, 0, .0, 0, .66, .46, .46, 'fur', 4, rz=.15); B(m, .14, -.1, 0, .5, .4, .44, 'belly', 4, rz=.2); h = m @ M(.55, .38, 0); B(h, 0, 0, 0, .38, .37, .36, 'fur', 4)
    for y, l in ((.0, .3), (-.1, .24)): lathe(h @ M(.3, y - .02, 0, 0, 0, -tau / 4 + (.05 if y == 0 else -.22)), [(.13, 0), (.09, .16), (0, l)], 'orange', 16)
    for i in (-1, 0, 1): B(m @ M(-.62, .02, 0, 0, i * .32, .12), -.22, 0, 0, .36, .05, .11, 'tipc')
    for s in (-1, 1): wing(m @ M(-.02, .2, s * .3), s, .15 + .95 * math.sin(f * tau), 1.15, 'wingc', 'tipc')
    for s in (-1, 1): tube([m @ Vector((-.05, -.36, s * .14)), m @ Vector((-.2, -.56, s * .16))], .035, 'orange'); [tube([m @ Vector((-.2, -.56, s * .16)), m @ Vector((-.1 + k * .05, -.62, s * .16 + k * .07))], .028, 'orange', n=6) for k in (-1, 0, 1)]
    if kind == 'crow':
        for s in (-1, 1): e = h @ M(.2, .09, s * .24, 0, s * .0 + .5 * s * (1 if s > 0 else -1)); eye(h @ M(ry=.45 if s > 0 else .0), .16 if s > 0 else .3, .07, .3 if s > 0 else -.08, .17, .3, -.42)
        for i in range(3): B(h @ M(-.12 - i * .06, .34 - i * .05, 0, 0, 0, .6 + i * .3), 0, .1, 0, .05, .16, .05, 'tipc')
    elif kind == 'pigeon':
        q = h @ M(ry=.45); [box(q @ M(x, .05, .32), (.25, .19, .07), 'ink', .06, seg=3) for x in (.0, .29)]; box(q @ M(.14, .09, .33), (.2, .05, .04), 'ink', .01); [box(q @ M(x - .04, .09, .36, 0, 0, .6), (.12, .03, .01), 'pink', 0) for x in (.0, .29)]
        lathe(h @ M(0, .14, 0), [(.38, 0), (.37, .12), (.24, .26), (0, .3)], 'purple', 28); B(h, .36, .15, 0, .26, .035, .3, 'pink'); lathe(h @ M(-.06, .0, .34) @ FR, [(.15, 0), (.15, .08), (.1, .12), (0, .12)], 'pink', 22); ring(m @ M(.36, .1, 0, 0, 0, -.5), .37, .04, 'gold', 24)
    else:
        q = h @ M(ry=.45); tube([h @ Vector((math.sin(a) * .39, .1, math.cos(a) * .37)) for a in np.linspace(0, tau, 24, endpoint=False)], .045, 'beam', closed=True); [(ring(q @ M(x, .12, .33) @ FR, .13, .04, 'copper', 20), B(q, x, .12, .32, .11, .11, .05, 'iceb'), B(q, x + .03, .1, .37, .05, .07, .03, 'ink')) for x in (-.02, .27)]
def crow(f): bird(M(0, 1.05, 0, 0, .35), f, 'crow')
def pigeon(f): bird(M(0, .98, 0, 0, .35), f, 'pigeon')
def blue(f): bird(M(0, 0, 0, 0, .35), f, 'blue')
def slime(f):
    mat('sl', '#6fe22c', '#46bd14', rough=.1, spec=1, sub=.5); lathe(M(), [(.5, 0), (1.0, .02), (1.02, .12), (.8, .3), (.62, .62), (.4, .92), (.16, 1.1), (0, 1.14)], 'sl', 48, f=lambda a, y: 1 + .13 * math.sin(a * 5 + 1) * max(0, 1 - y * 1.1), sharp=3)
    [B(M(), x, y, z, r, r, r, 'sl') for x, y, z, r in ((-.85, .82, .2, .1), (.8, .98, .1, .13), (.62, 1.22, 0, .07))]; [eye(M(ry=s * .3), s * .2, .56, .6, .19, -s * .1, s * .35) for s in (-1, 1)]; tube([(-.16, .27, .84), (0, .33, .86), (.16, .27, .84)], .03, 'ink'); B(M(), -.24, .92, .3, .12, .07, .06, 'white', rz=.5)
def ball_(f):
    m = M(0, .92, 0, 0, f * tau / 6); cs = ('#7a3df0', '#ff4fc4', '#36c8ff', '#c4b0ff'); [mat(f't{i}', c, c, rough=.12, spec=1, glow=.12) for i, c in enumerate(cs)]; B(m, 0, 0, 0, .84, .84, .84, 'ink', 4)
    for j in range(1, 11):
        e = j / 11 * math.pi - tau / 4; r = math.cos(e); n = 24 if r > .5 else 12
        for i in range(n): a = i / n * tau; box(m @ M(0, 0, 0, 0, a) @ M(rx=-e) @ M(0, 0, .85), (.86 * tau * r / n - .02, .215, .07), f't{(i + j * 3 + (j * i) % 2) % 4}', .012)
    lathe(M(0, 1.74, 0), [(.24, 0), (.24, .14), (.12, .2), (.1, .32), (0, .32)], 'gold', 26); ring(M(0, 2.12, 0) @ FR, .1, .03, 'gold', 16)
def note(f):
    m = M(0, 1.02, 0, 0, (f - .5) * 1.5) @ M(rz=-.12); D_ = .26
    for x, y in ((-.52, -.68), (.42, -.5)): B(m, x, y, 0, .34, .26, .2, 'np', 4, rz=.35); [lathe(m @ M(x, y, 0, 0, 0, a), [(.075, .2), (0, .5)], 'steel', 10) for a in (1.5, 2.5, 3.4)]
    mat('np2', '#ff2f8e', '#d8166e', rough=.25, spec=.7)
    for x, y in ((-.24, -.62), (.7, -.44)): box(m @ M(x, y + .68, 0), (.16, 1.36, D_), 'np', .04, seg=2)
    plate(m, [(-.32, .5), (-.32, .9), (.78, 1.1), (.78, .7)], D_ + .04, 'np', r=.04)
    for x, y, a in ((-.1, .92, .18), (.3, 1.0, .18), (.7, 1.06, -.4), (.78, .6, -1.5), (-.32, .75, 1.3)): lathe(m @ M(x, y, 0, 0, 0, a), [(.09, 0), (0, .26)], 'steel', 10)
def cat(f):
    mat('fur', '#8a8aa8', '#74748f', rough=.7); mat('dk', '#4a4a64', rough=.7); mat('mz', '#f4f0f6', rough=.6); m = M(); B(m, .3, .42, 0, .72, .46, .5, 'fur', 4); [tube([(.12 + i * .24, .42 + .47 * math.cos(a) * (1 - .1 * i), .5 * math.sin(a)) for a in np.linspace(-.2, 1.2, 8)], .05, 'dk', n=6) for i in range(3)]
    tube([(.95, .3, -.05), (1.08, .2, .25), (.85, .14, .5), (.5, .13, .6)], .115, 'fur', n=12, taper=lambda t: 1 - .25 * t); B(m, .46, .14, .62, .13, .1, .1, 'dk'); h = M(-.48, .5 + f * .1, .3, 0, -.12); B(h, 0, 0, 0, .48, .4, .4, 'fur', 4); [B(h, s * .12, -.13, .34, .15, .12, .1, 'mz') for s in (-1, 1)]; B(h, 0, -.05, .43, .05, .035, .03, 'pink', 2)
    for s in (-1, 1): lathe(h @ M(s * .28, .26, 0, 0, 0, -s * .3), [(.17, 0), (.1, .18), (0, .34)], 'fur', 12); lathe(h @ M(s * .28, .28, .07, 0, 0, -s * .3), [(.1, 0), (0, .22)], 'pink', 10); [box(h @ M(s * .12 * k, .34, .15, -.5), (.05, .16, .04), 'dk', .01) for k in (0, 1)]; B(m, -.48 + s * .22, .1, .62, .17, .1, .16, 'mz')
    if f: [eye(h, s * .19, .06, .32, .115, 0) for s in (-1, 1)]
    else: [tube([h @ Vector((s * .19 + math.cos(a) * .1, .05 + math.sin(a) * .06, .385)) for a in np.linspace(math.pi, tau, 8)], .02, 'ink', n=6) for s in (-1, 1)]
    ring(M(-.14, .42, .16, 0, 0, 1.25), .36, .07, 'orange', 24)
def corners(m, a, b, c, mt, r=.13): [box(m @ M(x * a / 2, y * b / 2, z * c / 2), (r * 2, r * 2, r * 2), mt, .06, seg=3) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)]
def amp(f):
    m = M(0, .86, 0, 0, -.3); box(m, (1.46, 1.34, .8), 'purple', .1, seg=3); corners(m, 1.42, 1.3, .76, 'gold'); box(m @ M(0, -.14, .39), (1.22, .92, .06), 'black', .04, seg=2); [box(m @ M(x, -.14, .425), (.015, .9, .01), 'dsteel', 0) for x in np.linspace(-.56, .56, 15)]; [box(m @ M(0, y, .427), (1.2, .015, .01), 'dsteel', 0) for y in np.linspace(-.56, .28, 11)]
    neon('zap', '#ffd21e', 4 if f else .5); bolt(m @ M(0, -.14, .46), .78, 'zap'); box(m @ M(0, .47, .39), (1.2, .2, .06), 'gold', .03, seg=2); neon('kn', '#ff3f6c' if f else '#58ffb0', 6); [lathe(m @ M(x, .47, .42) @ FR, [(.065, 0), (.055, .07), (0, .07)], 'kn' if i == 3 else 'ink', 16) for i, x in enumerate((-.4, -.13, .13, .4))]
    tube([m @ Vector(v) for v in ((-.3, .66, 0), (-.28, .84, 0), (.28, .84, 0), (.3, .66, 0))], .06, 'ink', n=10); f and lamp(0, .8, 1.6, '#ffd84a', 25, .3)
def cannon(f):
    m = M(0, 0, 0, 0, .3); b = m @ M(.02, .85, 0, 0, 0, -.72); lathe(b, [(0, -.72), (.12, -.68), (.1, -.58), (.36, -.5), (.44, -.3), (.4, .1), (.36, .75), (.46, .8), (.46, .98), (.34, 1.0), (.3, .7), (0, .7)], 'purple', 40); [lathe(b @ M(0, y, 0), [(r, 0), (r + .05, .02), (r + .05, .12), (r, .14)], 'gold', 40, cap=False) for y, r in ((-.32, .43), (.3, .38), (.82, .44))]; star5(b @ M(-.02, .02, .42), .2, .07, 'yellow')
    for s in (-1, 1):
        w = m @ M(-.14, .42, s * .5) @ (FR if s > 0 else M(rx=-tau / 4)); lathe(w, [(.3, -.05), (.42, -.06), (.42, .06), (.3, .05), (.3, -.05)], 'gold', 36, cap=False); lathe(w, [(.13, -.07), (.13, .08), (.07, .13), (0, .13)], 'pink', 20)
        for k in range(6): a = k / 6 * tau; tube([w @ Vector((math.sin(a) * .1, 0, math.cos(a) * .1)), w @ Vector((math.sin(a) * .34, 0, math.cos(a) * .34))], .04, 'wood', n=8)
    tube([m @ Vector((-.1, .5, 0)), m @ Vector((-.85, .1, 0))], .1, 'wood2', n=10); tube([(b @ Vector((0, -.66, 0))), (b @ Vector((-.1, -.86, 0)))], .03, 'cream')
def crystal(f):
    box(M(0, .2, 0), (2.1, .4, .9), 'dsteel', .1, seg=3); [box(M(-.42 + i * .21, .2, .46, 0, 0, -.5), (.1, .34, .02), 'yellow' if i % 2 == 0 else 'ink', 0) for i in range(5)]; neon('en', '#ff4fd0', 6 if f else 1.5); [box(M(s * .82, .2, .45), (.24, .14, .06), 'en', .05, seg=2) for s in (-1, 1)]
    mat('cr', '#3fd8e8', '#1c8fc0', rough=.08, spec=1, glow=.12) if not f else neon('cr', '#3fe0ff', 1.6)
    for x, z, h, r, a in ((0, -.05, 1.75, .3, 0), (-.42, .05, 1.15, .22, .3), (.42, .0, 1.25, .23, -.28), (-.72, .1, .75, .16, .62), (.74, .1, .72, .16, -.62), (.16, .28, .75, .16, -.1), (-.2, .3, .6, .14, .16)): lathe(M(x, .32, z, 0, x * 3, a), [(r * .75, 0), (r, h * .6), (0, h)], 'cr', 6, sharp=.2)
    if f: lamp(0, 1, 1.5, '#5cf6ff', 40, .3)
def hammer(f):
    x0, y0 = -.5, 1.0; a = 1.2 - 1.4 * f; box(M(x0, .14, 0), (1.3, .28, .95), 'dsteel', .08, seg=3); [box(M(x0 - .42 + i * .21, .14, .48, 0, 0, -.5), (.1, .22, .02), 'yellow' if i % 2 == 0 else 'ink', 0) for i in range(5)]; plate(M(x0, 0, 0), [(-.45, .26), (-.24, 1.02), (.24, 1.02), (.45, .26)], .6, 'purple', r=.05); lathe(M(x0, y0, .3) @ FR, [(.27, 0), (.27, .08), (.2, .13), (0, .13)], 'gold', 30); bolt(M(x0, y0, .46), .3, 'ink', .03)
    n = M(x0, y0, 0, 0, 0, a); box(n @ M(.95, 0, 0), (1.9, .24, .24), 'steel', .06, seg=2); neon('l1', '#ff4fd0', 5); [box(n @ M(.55 + i * .3, 0, .13), (.17, .08, .02), 'l1', .02) for i in range(3)]; h = n @ M(2.24, 0, 0)
    lathe(h, [(.4, -.56), (.47, -.5), (.47, .5), (.4, .56)], 'purple', 40); [lathe(h @ M(0, y, 0), [(.46, -.1), (.55, -.08), (.55, .08), (.46, .1)], 'gold', 40, cap=False) for y in (-.44, .44)]; [lathe(h @ M(rz=q), [(.4, .5), (.4, .58), (0, .6)], 'pink', 40) for q in (0, math.pi)]; star5(h @ M(0, 0, .47), .22, .06, 'l1')
def speaker_(f):
    g = (0, .5, 1)[round(f * 2)]; m = M(0, 1.2, 0, 0, .5) @ M(s=(1, 1 + .03 * g, 1)); neon('cone', '#ff4fd0', .2 + g * 2.2); neon('eyes', '#ff5ad8', 1.2 + g * 2); box(m, (1.7, 1.95, 1.2), 'black', .12, seg=3); corners(m, 1.62, 1.86, 1.12, 'steel', .15); [box(m @ M(s * .5, -1.05, 0), (.4, .22, 1.0), 'dsteel', .04, seg=2) for s in (-1, 1)]
    c = m @ M(0, -.32, .6); lathe(c @ FR, [(.62, 0), (.62, .07), (.52, .08), (.46, .02), (.2, -.12 + g * .22), (0, -.1 + g * .24)], 'dsteel', 44); ring(c @ M(0, 0, .07) @ FR, .55, .035, 'cone', 40); lathe(c @ M(0, 0, g * .2) @ FR, [(.2, -.12), (.17, .0), (0, .05)], 'cone', 28); lathe(c @ FR, [(.44, .03), (.22, -.08 + g * .2)], 'cone' if g else 'ink', 36, cap=False)
    for s in (-1, 1): plate(m @ M(s * .4, .55, .62, 0, 0, 0), [(-.24, .15 * -s), (-.24, -.12), (.24, -.12), (.24, .15 * s)] if 0 else [(s * -.22, -.12), (s * -.22, .02), (s * .24, .16), (s * .22, -.08)], .06, 'eyes', r=.02); box(m @ M(s * .4, .74, .64, 0, 0, s * .34), (.6, .12, .12), 'purple', .03, seg=2)
    bolt(m @ M(-.87, .0, 0, 0, -tau / 4), .8, 'eyes', .04); bolt(m @ M(.87, .0, 0, 0, tau / 4), .8, 'eyes', .04); tube([m @ Vector(v) for v in ((-.4, .95, 0), (-.36, 1.17, 0), (.36, 1.17, 0), (.4, .95, 0))], .07, 'purple', n=10)
def drum_(f, fly=0):
    p = (0, .22, -.08)[round(f * 2)]; m = M(0, 0, 0, s=(1 + p * .25, 1 - p, 1 + p * .25)); neon('l1', '#4fe8ff', 5); neon('l2', '#ff3fd0', 1.5 + 3 * (p > 0)); lathe(m, [(.8, .06), (.84, .12), (.84, .86), (.8, .9)], 'purple', 48); lathe(m, [(.8, .92), (.4, .92 - max(p, 0) * .5), (0, .92 - max(p, 0) * .7)], 'white', 48, cap=False); ring(m @ M(0, .9, 0), .82, .065, 'gold', 48); ring(m @ M(0, .1, 0), .82, .065, 'gold', 48); ring(m @ M(0, .935 - max(p, 0) * .3, 0), .5, .03, 'l2', 40)
    plate(m @ M(0, .93 - max(p, 0) * .6, 0, -tau / 4), star(.34, .16), .03, 'l2', r=.005); star5(m @ M(0, .5, .85), .24, .07, 'yellow')
    for i in range(8):
        a = (i + .5) / 8 * tau; q = m @ M(0, 0, 0, 0, a); tube([q @ Vector((0, .14, .88)), q @ Vector((0, .86, .88))], .025, 'steel', n=6); box(q @ M(0, .5, .87), (.1, .2, .1), 'steel', .03, seg=2); i % 2 and box(m @ M(0, 0, 0, 0, a + .39) @ M(0, .5, .84), (.1, .42, .04), 'l1', .03)
def fdrum(f):
    global B
    k = 1.62; import builtins; old = C.kit.M; n0 = len(C.sc.objects); drum_(round(f * 2) / 2); bpy.context.view_layer.update()
    for o in list(C.sc.objects)[n0:]: o.data.transform(Matrix.Translation((0, 0, -1.06)) @ Matrix.Diagonal((k, k * .82, k * .82, 1)))
    neon('jet', '#3fd8ff', 2.5); [(lathe(M(s * .95, -1.42, 0), [(.2, 0), (.26, .06), (.18, .34), (.1, .4)], 'steel', 24), lathe(M(s * .95, -1.42 - .55 - .1 * abs(f - .5), 0), [(0, 0), (.1, .2), (.16, .5), (.14, .56)], 'jet', 18)) for s in (-1, 1)]
def bomb(f):
    m = M(0, 0, 0, 0, .3, -.15); B(m, 0, 0, 0, .62, .62, .62, 'black', 5); lathe(m @ M(0, .55, 0), [(.2, 0), (.2, .16), (.14, .2), (0, .2)], 'gold', 24); tube([m @ Vector(v) for v in ((0, .74, 0), (.06, .9, 0), (.2, 1.0, 0), (.33, .98, 0))], .04, 'cream', n=8); neon('sp', '#ffd84a', 9); neon('sp2', '#ff7a2a', 7)
    [lathe(m @ M(.36, .98, 0, 0, 0, i / 7 * tau + f * 2.3), [(.045, .03), (0, .17 + .13 * ((i + round(f * 4)) % 2))], 'sp' if i % 2 else 'sp2', 6) for i in range(7)]; B(m, .36, .98, 0, .08, .08, .08, 'sp'); [eye(m @ M(ry=s * .32), s * .08, .06, .57, .15, 0, s * .4) for s in (-1, 1)]; tube([m @ Vector((x, -.24 - x * x * -1.4 * -1, .57)) for x in (-.16, -.08, 0, .08, .16)], .03, 'red', n=6)
def spikes(f):
    neon('l1', '#ff4fd0', 4); box(M(0, .06, 0), (1.95, .14, .7), 'dsteel', .05, seg=2); box(M(0, .06, .35), (1.75, .05, .03), 'l1', .01)
    for z, X in ((-.12, (-.62, 0, .62)), (.16, (-.31, .31))): [lathe(M(x, .1, z), [(.21, 0), (.12, .42), (0, .82 if z < 0 else .6)], 'steel', 16) for x in X]
def balloon(f):
    [B(M(0, 0, 0, 0, (i + .5) / 12 * tau), 0, 1.15, .1, .37, 1.32, 1.12, 'red' if i % 2 else 'cream', 4) for i in range(12)]; lathe(M(0, -.42, 0), [(.42, 0), (.6, .34)], 'orange', 30, cap=False); star5(M(0, 1.2, 1.24, -.0), .4, .08, 'yellow')
    [tube([(math.sin(a) * .5, -.2, math.cos(a) * .5), (math.sin(a) * .36, -1.05, math.cos(a) * .36)], .025, 'beam', n=6) for a in [(i + .5) / 6 * tau for i in range(6)]]; lathe(M(0, -1.55, 0), [(.3, 0), (.38, .1), (.42, .5), (.36, .5), (.32, .2)], 'wood2', 30); ring(M(0, -1.04, 0), .41, .06, 'copper', 30); [ring(M(0, y, 0), .4, .02, 'beam', 30) for y in (-1.4, -1.25)]
def jet(f):
    mat('fl', '#ff8a1e', glow=1.3); mat('fl2', '#ffe25a', glow=1.6); [(lathe(M(s * .72, 0, 0), [(.3, -.55), (.36, -.4), (.36, .4), (.3, .62), (.16, .78), (0, .84)], 'orange', 32), [lathe(M(s * .72, y, 0), [(.35, 0), (.385, .02), (.385, .14), (.35, .16)], 'cream', 32, cap=False) for y in (-.25, .2)], lathe(M(s * .72, -.82, 0), [(.32, 0), (.2, .28)], 'dsteel', 28, cap=False), lathe(M(s * .72, -.8 - (.75 + .25 * f), 0), [(0, 0), (.13, .3), (.24, .6 + .2 * f), (.2, .85 + .2 * f)], 'fl', 20), lathe(M(s * .72, -.8 - (.45 + .2 * f), .12), [(0, 0), (.12, .3), (.1, .55)], 'fl2', 16)) for s in (-1, 1)]
    box(M(0, .05, 0), (.8, .8, .4), 'copper', .1, seg=3); star5(M(0, .08, .24), .26, .08, 'yellow'); [tube([(s * .3, .4, .1), (s * .34, .85, .0), (s * .2, .95, -.2)], .07, 'beam', n=8) for s in (-1, 1)]
def disc(f):
    m = M(0, 1, 0, 0, .25) @ M(rz=-f * tau); mat('black', '#2a2342', '#221b38', rough=.55, spec=.35); neon('ey', '#ff4fd0', 1.6); lathe(m @ FR, [(0, -.07), (.95, -.07), (1, -.03), (1, .03), (.95, .07), (0, .07)], 'black', 64); [ring(m @ M(0, 0, .07) @ FR, r, .008, 'dsteel', 56, 5) for r in np.arange(.42, .95, .065)]; lathe(m @ M(0, 0, .07) @ FR, [(.32, 0), (.31, .03), (0, .03)], 'pink', 40); lathe(m @ M(0, 0, .1) @ FR, [(.06, 0), (0, .01)], 'ink', 14)
    for s in (-1, 1): plate(m @ M(s * .42, .5, .1), [(s * -.24, -.12), (s * -.24, .0), (s * .26, .2), (s * .22, -.1)], .05, 'ey', r=.015); B(m, s * .38, .46, .13, .06, .07, .03, 'ink'); box(m @ M(s * .42, .68, .12, 0, 0, s * .42), (.62, .13, .1), 'purple', .03, seg=2)
    box(m @ M(0, -.6, .1), (.66, .24, .05), 'ink', .09, seg=3); [box(m @ M(x, -.6, .13), (.13, .16, .04), 'white', .02) for x in (-.22, -.075, .075, .22)]; [star5(m @ M(s * .66, -.25, .09), .13, .04, 'yellow') for s in (-1, 1)]
POSE = lambda n: [i / n for i in range(n)]; ENDS = lambda n: [i / max(1, n - 1) for i in range(n)]
T = {'robot': (robot, POSE(8)), 'barrel': (barrel, POSE(6)), 'crow': (crow, POSE(6)), 'pigeon': (pigeon, POSE(6)), 'slime': (slime, [0]), 'ball': (ball_, POSE(6)), 'note': (note, ENDS(7)), 'cat': (cat, [0, 1]), 'amp': (amp, [0, 1]), 'cannon': (cannon, [0]), 'crystal': (crystal, [0, 1]),
     'hammer': (hammer, ENDS(7)), 'speaker': (speaker_, ENDS(3)), 'drum': (drum_, ENDS(3)), 'fdrum': (fdrum, ENDS(3)), 'vinyl': (disc, POSE(12)), 'bomb': (bomb, POSE(4)), 'spikes': (spikes, [0]), 'balloon': (balloon, [0]), 'bluebird': (blue, POSE(6)), 'jet': (jet, ENDS(3))}
def rim(a):
    """a thin dark edge, so that it stands off any background"""
    al = a[..., 3].astype('f') / 255; d = np.clip(nd.gaussian_filter(nd.maximum_filter(al, footprint=nd.iterate_structure(nd.generate_binary_structure(2, 1), 2)), .6), 0, 1) * .9; o = al + d * (1 - al); c = (a[..., :3] * al[..., None] + np.array([24, 10, 44]) * (d * (1 - al))[..., None]) / np.maximum(o, 1e-3)[..., None]; return np.concatenate([np.clip(c, 0, 255), o[..., None] * 255], -1).round().astype('u1')
def thing(k):
    f, S = T[k]; box_ = None; k0 = []
    for s in S:                                   # one frame that holds every pose
        new(9); mat('np', '#ff2f8e', '#e01a78', rough=.25, spec=.7); f(s); V = np.concatenate(list(verts())); k0 += [V.min(0), V.max(0)]
    (x0, v0), (x1, v1) = np.min(k0, 0) - .13, np.max(k0, 0) + .13; x = float(max(-x0, x1)); v0, v1 = float(v0), float(v1); A = []; px = round(2 * x * U * PX * (1 if Q == 1 else .6))
    for s in S: new(9); mat('np', '#ff2f8e', '#e01a78', rough=.25, spec=.7); f(s); sky('#e6e8ff', '#9a7cc0', .95); sun((-5, 8, 8), '#fff0d8', 2.7, .2); sun((6, 4, -6), '#c07aff', 2.6, .3); sun((4, -2, 7), '#ff9ad8', .5, .4); A.append(rim(picture(snap(-x, x, v0, v1, px, k, int(20 + 60 * Q)))))
    a = np.concatenate(A, 1); Image.fromarray(a).save(f'{OUT}/o_{k}.png'); JS['o_' + k] = {'n': len(S), 'w': round(2 * x * U, 1), 'h': round((v1 - v0) * U, 1), 'f': round(-v0 * U, 1)}
    if Q == 1: JS['o_' + k]['src'] = store(a, q=86)
if __name__ == '__main__':
    for k in T:
        if not ONLY or k in ONLY: thing(k); print('done', k, JS['o_' + k], flush=True)
    json.dump(JS, open(f'{OUT}/things_{"_".join(ONLY)[:20] or "all"}.json', 'w'))
