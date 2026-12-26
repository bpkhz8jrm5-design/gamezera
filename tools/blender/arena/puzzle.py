"""ZERA! PUZZLE: the toymaker's table and everything around the picture.   python tools/blender/arena/puzzle.py out_dir [quality 0..1] [wide|tall|frame|bits|cog]
The game is a flat page, so these are finished photographs: two tables (wide and tall screens), the picture frame, the edge of a piece,
the watch, the small frame, the button and two wheels that turn on the table. pack.py writes their names into the TABLE line of puzzle.html."""
import sys, os, json, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit; from kit import *
OUT = sys.argv[1]; Q = float(sys.argv[2]) if len(sys.argv) > 2 else 1; ONLY = sys.argv[3] if len(sys.argv) > 3 else ''; os.makedirs(OUT, exist_ok=True); tau = math.tau; JS = {}
def paints():
    mat('t1', '#a8622f', '#6a3718', 'wood', scale=.8); mat('t2', '#96542a', '#5c2f15', 'wood', scale=.8); mat('t3', '#b56f38', '#77401d', 'wood', scale=.8); mat('gap', '#2c140a')
    mat('oak', '#c98548', '#8a5428', 'wood'); mat('dark', '#6d3a1e', '#42210f', 'wood', scale=1.4); mat('red', '#d8392e', rough=.35, spec=.5); mat('teal', '#18a9a0', rough=.35, spec=.5); mat('pink', '#ea3f8f', rough=.3, spec=.5); mat('yellow', '#ffbf26', rough=.35, spec=.5); mat('purple', '#7c46d8', rough=.35, spec=.5); mat('blue', '#2f7fe0', rough=.35, spec=.5); mat('white', '#fff3e0', rough=.4); mat('green', '#4fa83e', '#2f7a30', rough=.5); mat('orange', '#ff8a2a', rough=.35, spec=.5)
    mat('brass', '#ffc447', '#d98f22', rough=.28, spec=.8); mat('copper', '#ee8248', '#b8552c', rough=.35, spec=.6); mat('iron', '#6d6a7a', '#474556', rough=.4, spec=.6); mat('ink', '#1d1626'); mat('cocoa', '#6b3a22', '#8a5230', rough=.3); mat('bulb', '#ffe6a8', glow=9); mat('felt', '#28306e', '#1f2558', 'cloth'); mat('paper', '#2f63b0', '#28559a', 'cloth'); mat('line', '#bcd8ff'); mat('cream', '#f1dcb4', '#dcc08e', 'cloth'); mat('bristle', '#e8c890', '#c09a5c', 'wood')
B = lambda m, x, y, z, a, b, c, mt, g='static', **k: ball(m @ M(x, y, z, s=(a, b, c), **k), mt, g, 3)
def ring(m, r, t, mt, g='static', n=36, k=8): tube([m @ Vector((math.sin(i / n * tau) * r, 0, math.cos(i / n * tau) * r)) for i in range(n)], t, mt, g, k, closed=True)
FLAT = M(rx=-tau / 4)
def cog(m, r, t, mt, hub='copper', n=12, g='static'):
    """lies flat"""
    m = m @ FLAT
    for i in range(n): a = i / n * tau; box(m @ M(math.sin(a) * r * .9, math.cos(a) * r * .9, 0, 0, 0, -a), (r * tau / n * .52, r * .26, t), mt, r * .035, g, 2)
    lathe(m @ M(rx=tau / 4), [(r * .58, -t * .5), (r * .82, -t * .5), (r * .85, -t * .35), (r * .85, t * .35), (r * .82, t * .5), (r * .76, t * .5), (r * .74, t * .38), (r * .66, t * .38), (r * .64, t * .5), (r * .6, t * .5), (r * .58, t * .4), (r * .58, -t * .5)], mt, 64, g, cap=False)
    for i in range(5): a = i / 5 * tau; box(m @ M(math.sin(a) * r * .38, math.cos(a) * r * .38, 0, 0, 0, -a), (r * .15, r * .52, t * .7), mt, r * .03, g, 2)
    lathe(m @ M(rx=tau / 4), [(r * .25, -t * .5), (r * .25, t * .6), (r * .2, t * .75), (r * .1, t * .75), (r * .1, t * .95), (0, t * .95)], hub, 32, g)
def outline(tabs, n=16):
    """the outline of a jigsaw piece, 1 wide; tabs = out (1), in (-1) or straight (0) for the four sides"""
    P = []
    for k, t in enumerate(tabs):
        a = k * tau / 4; S = [(-.5, 0)]
        if t: S += [(-.13, 0)] + [(-math.sin(q) * .14, (.17 - math.cos(q) * .14) * t) for q in np.linspace(.62, tau - .62, n)] + [(.13, 0)]
        for x, y in S: y += .5; P.append((x * math.cos(a) + y * math.sin(a), -x * math.sin(a) + y * math.cos(a)))
    return P
def piece(x, z, s, ry, mt, tabs=(1, -1, 1, -1), y=0): m = M(x, y + .11 * s, z, 0, ry, 0, s) @ FLAT; plate(m, outline(tabs), .2, mt, r=.045)
def pot(x, z, s, mt, ry=0):
    m = M(x, 0, z, 0, ry, 0, s); lathe(m, [(.8, 0), (.86, .08), (.86, 1.1), (.94, 1.16), (.94, 1.3), (.84, 1.32), (.78, 1.24), (.78, .95)], 'white', 40, cap=False); lathe(m, [(.79, 1.08), (.4, 1.1), (0, 1.12)], mt, 40, cap=False); ring(m @ M(0, 1.02, 0), .88, .035, 'iron')
    for a, l in ((.3, .7), (.75, .42), (-.2, .5)): tube([m @ Vector((math.sin(a) * r, y, math.cos(a) * r)) for r, y in ((.74, 1.12), (.88, 1.36), (.97, 1.25), (.95, 1.2 - l))], .1 * s, mt, n=10); B(m, math.sin(a) * .95, 1.18 - l, math.cos(a) * .95, .13, .16, .11, mt)
def drop(x, z, s, mt):
    n = 40; h = [R.uniform(0, 6) for _ in range(3)]; lathe(M(x, .0, z, s=(s, s * .5, s)), [(1, 0), (.96, .08), (.8, .14), (0, .17)], mt, n, f=lambda a, y: 1 + .16 * math.sin(a * 3 + h[0]) + .12 * math.sin(a * 5 + h[1]) + .06 * math.sin(a * 8 + h[2])); [B(M(), x + math.sin(a) * s * r, 0, z + math.cos(a) * s * r, s * q, s * q * .45, s * q, mt) for a, r, q in ((h[0], 1.5, .16), (h[1], 1.65, .11), (h[2], 1.42, .2))]
def brush(x, z, s, ry, mt, tip):
    m = M(x, .28 * s, z, 0, ry, 0, s); tube([m @ Vector((u, 0, 0)) for u in np.linspace(-3.2, .2, 14)], .2 * s, mt, n=14, taper=lambda u: .55 + .55 * math.sin(min(1, u * 1.15) * 2.2)); lathe(m @ M(.2, 0, 0, 0, 0, -tau / 4), [(.2, 0), (.27, .05), (.27, .16), (.24, .2), (.28, .3), (.3, .75), (.26, .8)], 'brass', 20)
    lathe(m @ M(1, 0, 0, 0, 0, -tau / 4), [(.27, 0), (.33, .35), (.27, .75), (.08, 1.15), (0, 1.2)], 'bristle', 18, f=lambda a, y: 1 + .05 * math.sin(a * 9)); lathe(m @ M(1.42, 0, 0, 0, 0, -tau / 4), [(.33, -.1), (.36, .05), (.29, .36), (.1, .78), (0, .86)], tip, 18, f=lambda a, y: 1 + .06 * math.sin(a * 7))
def pencil(x, z, s, ry, mt): m = M(x, .19 * s, z, 0, ry, 0, s); lathe(m @ M(0, 0, 0, 0, 0, -tau / 4), [(.18, -2.4), (.18, 1.3)], mt, 6, sharp=.3); lathe(m @ M(1.3, 0, 0, 0, 0, -tau / 4), [(.18, 0), (.055, .5)], 'cream', 12); lathe(m @ M(1.8, 0, 0, 0, 0, -tau / 4), [(.055, 0), (0, .14)], 'ink', 10); lathe(m @ M(-2.4, 0, 0, 0, 0, -tau / 4), [(.19, -.25), (.19, 0)], 'brass', 14); lathe(m @ M(-2.65, 0, 0, 0, 0, -tau / 4), [(.12, -.2), (.18, -.12), (.18, 0)], 'pink', 14)
def mug(x, z, s, ry):
    m = M(x, 0, z, 0, ry, 0, s); lathe(m, [(.8, 0), (.95, .1), (1, .5), (1, 1.5), (1.04, 1.6), (.96, 1.66), (.89, 1.58), (.87, 1.2)], 'red', 48, cap=False); lathe(m, [(.9, 1.36), (.5, 1.38), (0, 1.38)], 'cocoa', 40, cap=False); [B(m, math.sin(a) * r, 1.42, math.cos(a) * r, .17, .11, .15, 'white', ry=a) for a, r in ((.4, .3), (1.8, .45), (3.4, .35), (4.7, .5))]
    tube([m @ Vector((math.cos(a) * .5 + .95, .82 + math.sin(a) * .5, 0)) for a in np.linspace(-1.9, 1.9, 16)], .14 * s, 'red', n=12); plate(m @ M(0, .8, .99), star(.42, .19), .08, 'yellow', r=.02)
def spool(x, z, s, mt, lie=0, ry=0): m = M(x, .75 * s if lie else 0, z, tau / 4 if lie else 0, ry, 0, s); [lathe(m @ M(0, y, 0), [(.62, 0), (.75, .05), (.75, .2), (.62, .25), (.2, .25), (.18, .15), (0, .15)] if y else [(.62, 0), (.75, .05), (.75, .2), (.62, .25)], 'oak', 28) for y in (0, 1.35)]; [ring(m @ M(0, .3 + i * .1, 0), .52 + .03 * (i % 2), .065, mt, k=6, n=28) for i in range(11)]
def cube(x, z, s, ry, mt, y=0, deco='star'):
    m = M(x, y + .5 * s, z, 0, ry, 0, s); box(m, (1, 1, 1), mt, .1, seg=3)
    for q in (FLAT @ M(0, 0, .5), M(0, 0, .5), M(.5, 0, 0, 0, tau / 4), M(-.5, 0, 0, 0, -tau / 4)):
        box(m @ q, (.78, .78, .02), 'cream', .04)
        if deco == 'star': plate(m @ q, star(.33, .15), .09, 'yellow', r=.02)
        else: lathe(m @ q @ M(rx=tau / 4), [(.28, 0), (.28, .04), (.24, .05), (0, .05)], 'pink', 24)
def rocket(x, z, s, ry):
    m = M(x, .75 * s, z, 0, ry, 0, s) @ M(0, 0, 0, tau / 4, 0, 0) @ M(rx=0); lathe(m, [(.45, -1.5), (.72, -1), (.8, -.2), (.7, .7), (.42, 1.4)], 'white', 36); lathe(m, [(.43, 1.38), (.3, 1.75), (.1, 2.1), (0, 2.16)], 'red', 36); ring(m @ M(0, 1.36, 0), .45, .06, 'brass'); ring(m @ M(0, -1.02, 0), .73, .06, 'brass'); lathe(m, [(.5, -1.85), (.36, -1.5)], 'iron', 28)
    f = m @ M(rx=-tau / 4); lathe(f @ M(0, .72, -.35), [(.34, 0), (.34, .1), (.27, .13), (.25, .08), (0, .1)], 'brass', 28); lathe(f @ M(0, .8, -.35), [(.24, 0), (.14, .06), (0, .07)], 'blue', 24)
    for a in (0, tau / 2, -tau / 4): plate(m @ M(0, -1.1, 0, 0, a) @ M(0, 0, 0), [(.6, .5), (1.05, .05), (1.35, -.75), (1.1, -.7), (.5, -.3)], .16, 'red', r=.05)
def leaf(x, z, s, ry, y=.15):
    P = [(math.sin(t * math.pi) * .34 * (1 - .3 * t) * q, t) for q, T in ((1, np.linspace(0, 1, 9)), (-1, np.linspace(.88, .12, 7))) for t in T]; m = M(x, y, z, 0, ry, 0, s) @ M(rx=-tau / 4 + .18); plate(m, P, .05, 'green', r=.02); tube([m @ Vector((0, t, .035)) for t in np.linspace(-.25, .9, 6)], .025 * s, '#8fd06a', n=6)
def lampy(x, z, s):
    """the lamp whose light falls on the table"""
    m = M(x, 0, z, s=s); lathe(m, [(1.3, 0), (1.4, .1), (1.4, .28), (1.2, .4), (.6, .55), (.35, .8), (.3, 1.3), (.5, 1.5), (.75, 1.6), (.75, 1.72), (0, 1.72)], 'brass', 48); lathe(m, [(.62, 1.7), (.74, 2.1), (.6, 2.6), (.3, 2.9), (0, 2.95)], 'bulb', 36)
    for i in range(6): a = i / 6 * tau; tube([m @ Vector((math.sin(a) * r, y, math.cos(a) * r)) for r, y in ((.76, 1.65), (.92, 2.1), (.8, 2.65), (.42, 3.05), (.0, 3.15))], .05 * s, 'brass', n=8)
    ring(m @ M(0, 2.15, 0), .92, .05, 'brass'); lathe(m @ M(0, 3.1, 0), [(.2, 0), (.2, .1), (.08, .2), (0, .2)], 'copper', 16)
def plan(x, z, s, ry):
    m = M(x, .03, z, 0, ry, 0, s); box(m, (4.2, .04, 3), 'paper', 0); [box(m @ M(-1.9 + i * .38, .024, 0), (.015, .004, 2.9), 'line', 0) for i in range(11)]; [box(m @ M(0, .024, -1.3 + i * .37), (4.1, .004, .015), 'line', 0) for i in range(8)]
    ring(m @ M(.4, .03, .1), .8, .03, 'line'); ring(m @ M(.4, .03, .1), .32, .03, 'line'); [box(m @ M(.4 + math.sin(a) * .95, .03, .1 + math.cos(a) * .95, 0, a), (.24, .02, .26), 'line', 0) for a in [i / 8 * tau for i in range(8)]]
    tube([m @ Vector((-2.05 - math.cos(a) * .26 * (1 - a * .03), .28 + math.sin(a) * .26 * (1 - a * .03), 0)) for a in np.linspace(-1.6, 0, 3)], .001, 'line'); lathe(m @ M(-2.1, .26, 0, tau / 4), [(.27, -1.5), (.27, 1.5)], 'paper', 28); lathe(m @ M(-2.1, .26, 0, tau / 4), [(.2, -1.51), (.2, 1.51)], 'line', 28)
def ruler(x, z, s, ry): m = M(x, .06 * s, z, 0, ry, 0, s); box(m, (5, .12, .7), 'yellow', .04, seg=2); [box(m @ M(-2.3 + i * .23, .062, -.35 + (.13 if i % 5 else .19)), (.03, .01, .24 if i % 5 else .36), 'ink', 0) for i in range(21)]
def stud(x, z): lathe(M(x, 0, z), [(.12, 0), (.12, .03), (.08, .07), (0, .08)], 'copper', 16)
def table(w, h, up):
    """planks; up = they run from top to bottom"""
    a, b = (h, w) if up else (w, h); y = -b / 2 - 1.5; pw = 2.25; box(M(0, -.6, 0), (w + 12, .3, h + 12), 'gap', 0)
    while y < b / 2 + 1.5:
        u = -a / 2 - R.uniform(0, 8)
        while u < a / 2 + 1:
            l = R.uniform(9, 15); m = M(0, 0, 0, 0, tau / 4 if up else 0) @ M(u + l / 2, -.2 + R.uniform(-.015, .015), y + pw / 2); box(m, (l - .05, .4, pw - .06), ('t1', 't2', 't3', 't1')[R.randrange(4)], .06, seg=2, wob=.0); q = m @ Vector((-l / 2 + .4, .2, 0)); [stud(*(lambda v: (v.x, v.z))(m @ Vector((-l / 2 + .4, 0, k)))) for k in (-.65, .65)]; u += l
        y += pw
def light(w, h, lx, lz):
    sky('#aeb8f0', '#7a5a70', .62); sun((-7, 13, -7), '#ffe2b8', 2.7, .07); lamp(lx, 5.2, lz, '#ffb055', 900, .7)
def photo(name, w, h, px, q=82):
    c = bpy.data.cameras.new('v'); o = bpy.data.objects.new('v', c); sc.collection.objects.link(o); sc.camera = o; c.sensor_fit = 'VERTICAL' if h > w else 'HORIZONTAL'; D = 34; c.angle = 2 * math.atan(max(w, h) / 2 / D); t = .16; p = TO @ Vector((0, D * math.cos(t), D * math.sin(t))); o.location = p; o.rotation_euler = (-p).to_track_quat('-Z', 'Y').to_euler()
    W = round(px * (w / max(w, h))); H = round(px * (h / max(w, h))); sc.render.resolution_x, sc.render.resolution_y = round(W * Q), round(H * Q); sc.cycles.samples = int(16 + 110 * Q); sc.cycles.use_denoising = True; sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = .03; sc.render.image_settings.file_format = 'OPEN_EXR'; sc.render.filepath = f'{OUT}/{name}.exr'; bpy.ops.render.render(write_still=True)
    i = bpy.data.images.load(f'{OUT}/{name}.exr'); u = film(kit._px(i), 1.0, 1.1); Image.fromarray(u).save(f'{OUT}/{name}.png'); from bpy_extras.object_utils import world_to_camera_view as wv
    for k, v in SPOT.items(): s = wv(sc, o, TO @ Vector(v)); JS[f'{name}_{k}'] = [round(s.x * 100, 1), round((1 - s.y) * 100, 1)]
    if Q == 1: JS[name] = store(u, q=q)
def studio(name, half, px, q=88, shadow=True):
    """one thing from straight above on nothing, with its own shadow; half = half of the square seen. What turns in the game gets even light and no shadow"""
    if shadow: f = lathe(M(0, -.02, 0), [(half * 3, -.01), (0, 0)], 'white', 4, 'cat'); f.is_shadow_catcher = True; sun((-6, 11, -8), '#fff0d8', 2.7, .16)
    sky('#c8ccf4', '#9a86a0', .75) if shadow else (sky('#fff2e0', '#6a4a3a', 1.35)); sc.render.film_transparent = True
    a = kit.camera(-half, half, -half, half, int(px * max(Q, .5)), int(24 + 130 * Q), [], f'{OUT}/{name}.exr'); al = np.clip(a[..., 3:4], 0, 1); u = np.concatenate([film(a[..., :3] / np.maximum(al, 1e-3), 1.05, 1.1), (al * 255 + .5).astype('u1')], -1); Image.fromarray(u).save(f'{OUT}/{name}.png')
    if Q == 1: JS[name] = store(u, q=q)
    return a, u
def new():
    global sc
    sc = kit.start(); paints(); R.seed(11)
# ---------------------------------------------------------------- the two tables. The middle stays free: the picture lies there
if ONLY in ('', 'wide'):
    new(); w, h = 26, 12; SPOT = {'lamp': (-11.2, 2.3, -4.4), 'cog1': (-7.6, .25, 4.75), 'cog2': (10.9, .25, 4.6), 'mug': (6.9, 1.4, -4.6)}; table(w, h, False); light(w, h, -11.2, -4.4)
    lampy(-11.2, -4.4, .85); plan(-11, 4.2, .85, .28); rocket(-8.2, -4.2, .75, -.75); mug(6.9, -4.7, .72, -.6); pot(12.0, -4.6, .72, 'teal', -.4); pot(10.4, -5.3, .72, 'pink', .5); pot(12.2, -2.7, .66, 'yellow', -.8); drop(9.5, -3.9, .42, 'pink')
    piece(-7.2, -.9, 1.25, .4, 'purple'); piece(-6.9, 1.9, 1.15, -.5, 'orange', (-1, 1, -1, 1)); piece(7.1, 4.7, 1.2, .7, 'teal', (1, 1, -1, -1)); piece(-12.2, .6, 1.2, .2, 'blue', (1, -1, -1, 1)); piece(6.6, -.6, 1.1, -.35, 'yellow', (-1, 1, 1, -1)); piece(12.4, 1.2, 1.2, .5, 'red', (1, -1, 1, 1))
    brush(-5.8, 5.3, .5, .12, 'red', 'purple'); brush(8.6, 3.2, .5, -2.5, 'teal', 'orange'); drop(-3.6, 5.5, .3, 'purple'); cube(12.2, 5.1, 1.35, .3, 'red'); cube(9.0, 5.3, 1.05, -.35, 'blue', deco='dot'); spool(8.4, -5.3, .62, 'purple', 0); spool(-6.1, -5.2, .6, 'teal', 1, .5); pencil(-9.6, 1.6, .5, .9, 'orange'); cog(M(-6.3, .1, -3.2), .62, .18, 'copper', 'brass', 10); leaf(-12.8, -1.7, 1.2, -1.2); leaf(-12.4, -2.0, 1.1, -.4); leaf(12.9, -.7, 1.2, 1.3); leaf(12.7, -.1, 1.1, 2.1); stud(-9, 5.6)
    photo('wide', w, h, 1792)
if ONLY in ('', 'tall'):
    new(); w, h = 12, 26; SPOT = {'lamp': (-4.5, 2.3, -11.2), 'cog1': (-4.7, .25, 8.6), 'cog2': (4.6, .25, 11.6), 'mug': (4.5, 1.4, 5.4)}; table(w, h, False); light(w, h, -4.5, -11.2)
    lampy(-4.5, -11.2, .72); pot(4.9, -11.9, .7, 'teal', -.4); pot(3.3, -12.4, .66, 'pink', .4); pot(5.2, -10.2, .62, 'yellow', -.8); drop(3.7, -10.5, .34, 'pink'); rocket(-4.6, -8.3, .5, -.35); piece(4.8, -8.4, 1.05, .4, 'purple'); piece(.6, -12.2, 1, .3, 'orange', (-1, 1, -1, 1)); leaf(-5.7, -9.4, 1, -1.0); leaf(5.8, -9.1, 1, 1.4)
    mug(4.6, 5.5, .72, -.7); piece(-4.9, 5.6, 1.15, .5, 'teal', (1, 1, -1, -1)); spool(-5.3, 3.4, .5, 'purple'); piece(1.3, 7.3, 1.05, -.4, 'yellow', (-1, 1, 1, -1)); plan(-3.2, 11.3, .85, .25); brush(1.3, 9.6, .56, -.35, 'red', 'purple'); brush(1.2, 11.6, .5, -.12, 'teal', 'orange'); cube(4.9, 8.6, 1.35, .3, 'red'); cube(5.0, 8.3, .95, -.25, 'blue', 1.36, 'dot'); pencil(-2.0, 8.2, .5, .5, 'orange'); piece(2.3, 12.6, 1.05, .6, 'pink', (1, -1, 1, 1)); leaf(5.7, 10.3, 1, 2.0); leaf(-5.8, 10.0, 1, -1.6); stud(5.5, -5); drop(-1.1, 6.5, .3, 'purple')
    photo('tall', w, h, 1792)
# ---------------------------------------------------------------- the frame: the picture is exactly 2 wide in the middle, the photograph 2.36
if ONLY in ('', 'frame'):
    new(); prof = [(1.0, .06), (1.0, .16), (1.012, .175), (1.03, .16), (1.04, .115), (1.058, .1), (1.07, .13), (1.088, .15), (1.106, .13), (1.115, .06), (1.115, 0)]
    MT = ['brass', 'brass', 'brass', 'oak', 'oak', 'oak', 'oak', 'oak', 'oak', 'oak']
    for (r0, y0), (r1, y1), mt in zip(prof, prof[1:], MT):
        for k in range(4):
            bm = bmesh.new(); m = M(0, 0, 0, 0, k * tau / 4); c = [bm.verts.new((-r0, y0, r0)), bm.verts.new((r0, y0, r0)), bm.verts.new((r1, y1, r1)), bm.verts.new((-r1, y1, r1))]; bm.faces.new(c); bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); bm.normal_update()
            if bm.faces[:][0].normal.dot(Vector((0, .3, 1 if r1 > 1.09 else 0)) if y0 != y1 else Vector((0, 1, 0))) < 0: bmesh.ops.reverse_faces(bm, faces=bm.faces[:])
            put(bm, m, mt)
    for k in range(4):
        q = M(0, 0, 0, 0, k * tau / 4); m = q @ M(1.06, .1, 1.06, 0, tau / 8); lathe(m, [(.105, 0), (.112, .02), (.112, .07), (.1, .09), (.085, .09), (.08, .075), (0, .075)], 'brass', 40); lathe(m @ M(0, .07, 0), [(.07, 0), (.066, .03), (.04, .055), (0, .062)], ('red', 'teal', 'purple', 'yellow')[k], 24); [box(m @ M(math.sin(a) * .118, .045, math.cos(a) * .118, 0, a), (.034, .05, .04), 'brass', .008, seg=2) for a in [i / 12 * tau for i in range(12)]]
        for u in (-.5, 0, .5): lathe(q @ M(u, .1, 1.055), [(.024, 0), (.024, .02), (.014, .034), (0, .036)], 'brass', 16)
        tube([q @ Vector((u, .112, 1.088 + 0 * u)) for u in np.linspace(-.92, .92, 2)], .008, 'brass', n=8)
    box(M(0, .0, 0), (2.04, .04, 2.04), 'felt', 0)
    studio('frame', 1.18, 900, 84)
# ---------------------------------------------------------------- small things
if ONLY in ('', 'bits'):
    # the edge of a piece: only what is lighter or darker than the flat middle is kept
    new(); mat('chalk', '#909090', '#909090', rough=.35, spec=.7); box(M(0, -.1, 0), (2, .3, 2), 'chalk', .11, seg=6); a, u = studio('edge', 1.0, 300); L = a[..., :3].mean(-1); mid = np.median(L[len(L) // 3:-len(L) // 3, len(L) // 3:-len(L) // 3]); d = L / mid - 1; out = np.zeros((*L.shape, 4), 'u1'); out[..., :3] = np.where(d > 0, 255, 0)[..., None] * np.array([1, .97, .88]); out[..., 3] = np.clip(np.where(d > 0, d * 1.5, -d * 1.1) - .02, 0, .8) * 255; Image.fromarray(out).save(f'{OUT}/edge.png')
    if Q == 1: JS['edge'] = store(out, q=90)
    # the watch: a hole of radius .78 for the time
    new(); lathe(M(), [(.78, .02), (.78, .2), (.81, .23), (.85, .2), (.88, .17), (.93, .19), (.97, .14), (.98, .02)], 'brass', 72, cap=False); [lathe(M(math.sin(a) * .87, .18, math.cos(a) * .87), [(.03, 0), (.02, .03), (0, .035)], 'copper', 10) for a in [i / 12 * tau for i in range(12)]]; box(M(0, .1, -1.02), (.18, .16, .14), 'brass', .03, seg=2); lathe(M(0, .1, -1.07, -tau / 4), [(.15, 0), (.17, .03), (.17, .12), (.15, .15), (0, .15)], 'copper', 24); [box(M(math.sin(a) * 1.03, .1, -math.cos(a) * 1.03, 0, -a), (.13, .12, .13), 'copper', .03, seg=2) for a in (-.6, .6)]; studio('watch', 1.24, 260)
    # the small frame around the picture to copy: 2 wide inside
    new()
    for k in range(4): q = M(0, 0, 0, 0, k * tau / 4); box(q @ M(0, .06, 1.09), (2.36, .14, .18), 'oak', .035, seg=3); lathe(q @ M(1.09, .12, 1.09), [(.085, 0), (.085, .03), (.05, .06), (0, .065)], 'brass', 24)
    box(M(0, .16, -1.14, 0, .06), (.62, .03, .24), 'yellow', .01); studio('small', 1.3, 300)
    # button plate
    new(); m = M(); box(M(0, .12, 0), (1.86, .3, 1.74), 'brass', .15, seg=5); box(M(0, .2, 0), (1.66, .3, 1.54), 'purple', .15, seg=6); studio('button', 1.0, 200)
if ONLY in ('', 'cog'): new(); cog(M(0, .1, 0), 1, .24, 'brass', 'copper', 14); studio('cog', 1.06, 260, shadow=False)
json.dump(JS, open(f'{OUT}/puzzle_{ONLY or "all"}.json', 'w')); print(JS)
