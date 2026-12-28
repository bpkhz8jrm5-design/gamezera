"""ZERA! CLIMB: the ten places behind the floors.   python tools/blender/arena/climb_places.py out_dir [quality 0..1] [0..9]
The game shows the middle three quarters and glides from the ground to the sky while the player climbs, so the sides are rich and the middle is calm.
The picture is 9.2 wide and 22 high at z = 0. Two photographs (far and near) and a painted sky, with haze between them: the near one stays a picture of its own."""
import sys, os, json, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
WANT = sys.argv[3] if len(sys.argv) > 3 else ''; sys.argv[3:] = ['none']
import climb as C, party as Y; from climb import *; from scipy import ndimage as nd
W_, H_, PXW = 9.2, 22, 640; SS = (-1, 1)
def world(seed): new(seed); keep = dict(kit.MATS); Y.paints(); kit.MATS.update(keep); mat('trunk', '#5c3b28', '#3c2518', 'wood'); mat('glass', '#ffd98a', glow=1.2); mat('glass2', '#6fe8ff', glow=1.1); mat('dark', '#1c1730', rough=.5)
class far:
    """what is made inside belongs to the far photograph"""
    L = []
    def __enter__(s): s.n = set(C.sc.objects)
    def __exit__(s, *a): far.L += [o for o in C.sc.objects if o not in s.n]
def shoot(px, samples, name, hide):
    for o in C.sc.objects:
        if o.type == 'MESH': o.hide_render = (o in far.L) != (hide == 'near')
    c = bpy.data.cameras.new('c'); o = bpy.data.objects.new('c', c); C.sc.collection.objects.link(o); C.sc.camera = o; c.sensor_fit = 'VERTICAL'; c.angle = 2 * math.atan(H_ / 2 / 42); o.location = (0, -42, H_ / 2); o.rotation_euler = (tau / 4, 0, 0); r = C.sc.render
    r.resolution_x = round(px); r.resolution_y = round(px * H_ / W_); r.film_transparent = True; cy = C.sc.cycles; cy.samples = samples; cy.use_adaptive_sampling = True; cy.adaptive_threshold = .04; cy.use_denoising = True; r.image_settings.file_format = 'OPEN_EXR'; r.filepath = f'{OUT}/{name}.exr'; bpy.ops.render.render(write_still=True); i = bpy.data.images.load(f'{OUT}/{name}.exr'); a = kit._px(i).copy(); bpy.data.images.remove(i); os.remove(f'{OUT}/{name}.exr'); return a
# ---------------------------------------------------------------- shared pieces; s = -1 left tower, 1 right tower; x is measured from the middle of the picture
def slab(k, s, y, w=3, x=3.95, z=.2): 
    """one of the game's own floors as a balcony"""
    n = set(C.sc.objects); C.KIND[k](w); bpy.context.view_layer.update()
    for o in [o for o in C.sc.objects if o not in n]:
        if o.type == 'MESH': o.data.transform(kit.TO @ M(s * x, y, z)) if 0 else o.data.transform(kit.TO @ M(s * x, y, z) @ kit.TO.inverted())
def beam(a, b, r, mt, n=8): tube([a, b], r, mt, n=n)
def truss(s, x0, x1, y0, y1, mt, z=.0, r=.07, step=1.3):
    for x in (x0, x1):
        for q in (0, -1.1): beam((s * x, y0, z + q), (s * x, y1, z + q), r, mt)
    y = y0
    while y < y1 - .1: beam((s * x0, y, z), (s * x1, min(y1, y + step), z), r * .6, mt, 6); beam((s * x1, y, z), (s * x0, min(y1, y + step), z), r * .6, mt, 6); beam((s * x0, y, z), (s * x1, y, z), r * .8, mt, 6); y += step
def box3(x, y, z, a, b, c, mt, r=.05): return box(M(x, y, z), (a, b, c), mt, r, seg=2)
def stack(s, y, sc_=1, glow='l1', x=3.5, n=2):
    """loudspeakers on top of each other"""
    for i in range(n):
        m = M(s * x, y + (.8 + i * 1.62) * sc_, .2, 0, -s * .35, s=sc_); box(m, (1.5, 1.56, 1.1), 'black', .07, seg=2)
        for yy, r in ((-.28, .5), (.5, .2)): lathe(m @ M(0, yy, .55) @ FR, [(r, -.02), (r, .05), (r * .86, .07), (r * .8, .02), (r * .35, -.08), (0, .02)], 'dsteel', 30); tube([m @ M(0, yy, .62) @ Vector((math.sin(a) * r * .93, math.cos(a) * r * .93, 0)) for a in np.linspace(0, tau, 30, endpoint=False)], .03, glow, n=6, closed=True)
def bulbs(y0, y1, dip, z, mt, n=15, r=.075, x=4.9):
    P_ = [(-x + 2 * x * t, y0 + (y1 - y0) * t - dip * 4 * t * (1 - t), z) for t in np.linspace(0, 1, n)]; tube(P_, .02, 'ink', n=5); [B(M(), a, b - .1, c, r, r * 1.25, r, mt, 2) for a, b, c in P_[1:-1]]
def flags(y0, y1, dip, z, n=17, cs=('red', 'yellow', 'teal', 'pink')):
    P_ = [(-4.9 + 9.8 * t, y0 + (y1 - y0) * t - dip * 4 * t * (1 - t), z) for t in np.linspace(0, 1, n)]; tube(P_, .02, 'ink', n=5); [plate(M(a, b, c), [(-.2, 0), (.2, 0), (0, -.42)], .03, cs[i % len(cs)], r=.005) for i, (a, b, c) in enumerate(P_[1:-1])]
def tree(x, y, z, s=1, mt=('leaf', 'leaf2', 'bush')):
    beam((x, y, z), (x, y + 1.6 * s, z), .16 * s, 'trunk')
    for i in range(12): a = i * 2.4; r = .62 * s * math.sqrt(i / 12 + .1); ball(M(x + math.cos(a) * r, y + (1.9 + .42 * math.sin(i * 1.7)) * s, z + math.sin(a) * r, s=(.55 * s, .48 * s, .55 * s)), mt[i % 3], 'static', 3, .25)
def leaves(x, y, z, n=10, w=.5, h=.4): [ball(M(x + R.uniform(-w, w), y + R.uniform(-h, h), z + R.uniform(-.1, .2), s=(.24, .2, .22)), ('leaf', 'leaf2', 'bush')[i % 3], 'static', 2, .3) for i in range(n)]
def city(mt, n=16, z=-14, h=(3, 9), y=0, lit=('glass', 'glass2')):
    for i in range(n):
        x = (i / (n - 1) * 2 - 1) * 7.4 + R.uniform(-.3, .3); w = R.uniform(.7, 1.3); t = R.uniform(*h) * (.55 + .45 * abs(x) / 7); box3(x, y + t / 2, z + R.uniform(-1, 1), w, t, 1, mt, .02); R.random() < .4 and beam((x, y + t, z), (x, y + t + .8, z), .04, mt)
        for j in range(int(t / .42) - 1):
            for q in range(int(w / .28)):
                if R.random() < .42: box3(x - w / 2 + .2 + q * .28, y + .4 + j * .42, z + 1.55, .13, .2, .04, lit[R.random() < .3], 0)
def crowd(y, z, mt='dark', n=34, s=1):
    for i in range(n):
        x = (i + R.random()) / n * 11 - 5.5; h = R.uniform(.0, .25) * s; B(M(), x, y + .62 * s + h, z, .14 * s, .17 * s, .14 * s, mt, 2); B(M(), x, y + .2 * s + h, z, .22 * s, .32 * s, .16 * s, mt, 2)
        if R.random() < .55: [beam((x + q * .18 * s, y + .4 * s + h, z), (x + q * .3 * s, y + 1.0 * s + h, z), .045 * s, mt, 5) for q in SS]
def ground(mt, line=None, zc=-5.5):
    """the near part belongs to the near photograph, the rest lies in the haze"""
    def part(z0, z1):
        box3(0, -.15, (z0 + z1) / 2, 34, .3, z0 - z1, mt, 0)
        if line: [box3(x, .01, (z0 + z1) / 2, .05, .02, z0 - z1, line, 0) for x in np.arange(-9, 9.1, 1.5)]; [box3(0, .01, z, 20, .02, .05, line, 0) for z in np.arange(z1, z0, 1.5)]
    part(3, zc)
    with far(): part(zc, -24)
def lampS(x, y, z, c, p, r=.4): lamp(x, y, z, c, p, r)
# ---------------------------------------------------------------- the painted sky: h, w -> linear colours
def grad(h, w, stops): y = np.linspace(1, 0, h); cs = np.array([lin(c) for _, c in stops]); return np.stack([np.interp(y, [p for p, _ in stops], cs[:, i]) for i in range(3)], -1)[:, None].repeat(w, 1).astype('f')
def noise2(h, w, sx, sy, seed): r = np.random.default_rng(seed); out = 0; [None for _ in ()]; k = 1; t = 0; out = np.zeros((h, w), 'f')
def cloudy(h, w, seed, sc_=1.0, ay=2.2):
    r = np.random.default_rng(seed); out = np.zeros((h, w), 'f'); t = 0
    for o, a in ((3, 1), (6, .5), (12, .27), (24, .14), (48, .07)): n = int(o * sc_) + 2; q = r.random((max(2, int(n * h / w * ay / 2.2)) + 3, n + 3)).astype('f'); out += a * nd.zoom(q, (h / (q.shape[0] - 2), w / (q.shape[1] - 2)), order=3)[:h, :w]; t += a
    return out / t
def stars(a, seed, n=260, lo=.35, p=1.0):
    h, w = a.shape[:2]; r = np.random.default_rng(seed)
    for _ in range(n): y = int(r.random() * h * (1 - lo)); x = int(r.random() * w); b = r.random() ** 3 * p * (1 - y / h / (1 - lo) * .7); a[y, x] += b * 2.2; b > .3 and a[max(0, y - 1):y + 2, max(0, x - 1):x + 2].__iadd__(b * .35)
def disc_(a, x, y, r, col, soft=1.5):
    h, w = a.shape[:2]; yy, xx = np.mgrid[:h, :w]; d = np.hypot(xx - x * w, yy - y * h); k = np.clip((r * w - d) / soft + .5, 0, 1)[..., None]; a[:] = a * (1 - k) + np.array(lin(col)) * k; return d
def halo(a, x, y, r, col, p): h, w = a.shape[:2]; yy, xx = np.mgrid[:h, :w]; a += (np.exp(-(np.hypot(xx - x * w, yy - y * h) / (r * w)) ** 2) * p)[..., None] * np.array(lin(col), 'f')
def rays(a, x, y, dirs, col, p, wd=.05, len_=2.2):
    """beams of light from a point; dirs = angles from straight up"""
    h, w = a.shape[:2]; yy, xx = np.mgrid[:h, :w].astype('f'); dx = (xx - x * w) / w; dy = (y * h - yy) / w; d = np.hypot(dx, dy) + 1e-4; an = np.arctan2(dx, dy)
    for t in dirs: k = np.exp(-((an - t) / wd) ** 2 * 1.0) * np.clip(1 - d / len_, 0, 1) ** 1.2 * np.clip(d * 6, 0, 1); a += (k * p)[..., None] * np.array(lin(col), 'f')
# ---------------------------------------------------------------- the ten places; each one builds, and returns (sky painter, haze colour, haze strength, light)
def p_festival():
    ground('sstone', 'groove'); L = neon('l1', '#ffc65a', 3); neon('l2', '#ff5fb0', 3)
    with far():
        cx, cy, r = .9, 7.2, 3.0; [tube([(cx + math.cos(a) * r * k, cy + math.sin(a) * r * k, -13 + z) for a in np.linspace(0, tau, 48, endpoint=False)], .07, 'steel', n=6, closed=True) for k, z in ((1, 0), (1, .7), (.62, .35))]
        for i in range(12): a = i / 12 * tau; x, y = cx + math.cos(a) * r, cy + math.sin(a) * r; beam((cx, cy, -12.6), (x, y, -12.6), .04, 'steel', 5); B(M(), x, y, -12.1, .1, .1, .1, L, 2); lathe(M(x, y - .55, -12.3), [(.1, .45), (.36, .3), (.36, .24), (.3, -.1), (.12, -.2), (0, -.2)], ('red', 'yellow', 'teal', 'pink')[i % 4], 14); a += tau / 24; B(M(), cx + math.cos(a) * r, cy + math.sin(a) * r, -12.1, .08, .08, .08, 'l2', 2)
        [beam((cx, cy, -12.6 + z), (cx + q * 1.9, 0, -12.6 + z), .11, 'steel') for q in SS for z in (0, .9)]; B(M(), cx, cy, -12, .35, .35, .3, 'gold', 3)
        for x, w, c in ((-4.4, 1.7, 'red'), (-1.9, 1.3, 'teal'), (3.4, 1.4, 'yellow'), (5.6, 1.7, 'pink')):
            for k in range(10): a0 = k / 10 * tau; [plate(M(x, 0, -9), [(math.sin(a0) * w, 1.5), (math.sin(a0 + tau / 10) * w, 1.5), (0, 3.3)], .05, c if k % 2 else 'cream', r=0) if math.cos(a0 + .3) > 0 else 0]
            lathe(M(x, 0, -9), [(w * .94, 0), (w * .94, 1.5)], 'cream', 20); beam((x, 3.2, -9), (x, 3.9, -9), .04, 'steel'); plate(M(x + .28, 3.7, -9), [(-.26, -.16), (.28, 0), (-.26, .16)], .03, c, r=0)
        [tree(x, 0, -11, 1.5) for x in (-6, -3.2, 2.2, 4.6, 6.6)]; crowd(0, -7.2, n=30, s=.9)
    for s in SS:
        truss(s, 3.15, 4.7, 0, 21, 'wood2', r=.13, step=2.6)
        for i, y in enumerate((3.4, 7.8, 12.2, 16.6)): y += (s > 0) * 2.1; slab(0, s, y, 3, 4.15); [tube([(s * (2.75 + j * .4), y + 1.9, .75), (s * (2.75 + j * .4), y + 1.75, .1), (s * (2.75 + j * .4), y + 2.1, -.6)], .2, ('red', 'cream')[j % 2], n=8) for j in range(6)] if i % 2 == 0 else (plate(M(s * 3.7, y + 1.55, .5), [(-.5, .7), (.5, .7), (.5, -.55), (0, -.85), (-.5, -.55)], .05, ('purple', 'teal')[s > 0], r=.01), plate(M(s * 3.7, y + 1.65, .55), star(.33, .15), .05, 'yellow', r=.01)); lampS(s * 3.3, y + .8, 1.4, '#ffb45a', 26); leaves(s * 4.3, y + .25, .5, 9)
        tree(s * 3.9, 20.4, .2, 1.1)
    m = M(-3.6, 0, 1.2, 0, .35); box(m @ M(0, .95, 0), (2.2, 1.5, 1.3), 'pink', .12, seg=3); box(m @ M(0, 1.25, .64), (1.5, .75, .06), 'glass', .02); [box(m @ M(-.75 + j * .25, 1.85, .95, .5), (.25, .06, .8), ('red', 'cream')[j % 2], .02) for j in range(7)]; [lathe(m @ M(x, .28, .62) @ FR, [(.28, 0), (.28, .1), (.12, .13), (0, .13)], 'ink', 22) for x in (-.7, .7)]; lampS(-3.2, 1.5, 3, '#ffc070', 30)
    m = M(3.7, 0, 1.2); [Y.gift(m @ M(x, 0, z), a, b, c) for x, z, a, b, c in ((-.5, .3, .8, 'purple', 'yellow'), (.4, 0, 1.0, 'teal', 'pink'), (.1, .9, .5, 'red', 'cream'))]
    bulbs(8.8, 9.6, .5, -.9, L); bulbs(14.2, 13.6, .6, -.9, L); bulbs(19.6, 19.9, .5, -.9, L); flags(5.6, 5.0, .4, -1.2); flags(16.8, 17.4, .5, -1.2)
    def S(h, w): a = grad(h, w, ((0, '#ff9a5c'), (.22, '#f0688c'), (.45, '#a04aa8'), (.72, '#4a2f8a'), (1, '#1f1a58'))); c = cloudy(h, w, 3, 1, 5); a += (np.clip((c - .5) * 5, 0, 1) * np.linspace(.2, 1, h)[:, None] * .35)[..., None] * np.array(lin('#ffb0a0'), 'f'); stars(a, 1, 200, .4, .8); halo(a, .5, .97, .7, '#ffb060', .7); return a
    return S, '#c0608c', .42, ('#ffd8a8', '#7a5ab8', (-4, 6, 8), 2.0, .8)
def p_club():
    ground('black', neon('l1', '#ff3fd0', 2.4)); C2 = neon('l2', '#3fe4ff', 2.6); neon('l3', '#8a5cff', 2.6)
    with far():
        for y in (4.6, 10.2, 15.8): box3(0, y, -10, 12, .3, 1.4, 'dsteel'); box3(0, y - .02, -9.25, 12, .08, .06, 'l1', 0); crowd(y + .1, -9.6, n=30, s=.8); [beam((x, y, -10), (x, y - 5.6, -10), .14, 'dsteel') for x in (-3.4, 3.4)]
        for y in (7.2, 12.9):
            for i in range(19): h = .3 + 1.7 * abs(math.sin(i * 1.3 + y) * math.cos(i * .53)); [box3((i - 9) * .34, y - .9 + j * .17, -11, .24, .12, .05, ('l2', 'l3', 'l1')[min(2, j // 4)], 0) for j in range(int(h / .17))]
        crowd(0, -7, n=26)
    for s in SS:
        box3(s * 4.4, 11, -1.3, 2.2, 22, 1.6, 'black'); [box3(s * 3.27, 11, -.6 + q, .06, 22, .06, ('l1', 'l2')[s > 0], 0) for q in (0,)]
        for i, y in enumerate((.2, 5.6, 11, 16.4)):
            y += (s > 0) * 1.6
            stack(s, y, .95, 'l1' if (i + (s > 0)) % 2 else 'l2', 3.75); slab(1, s, y + 4.1, 3, 4.3); box3(s * 3.95, y + 4.75, -.3, 1.5, .9, .1, 'ink'); [box3(s * (3.4 + j * .16), y + 4.4 + h * .5, -.22, .11, h, .03, ('l3', 'l2', 'l1')[j % 3], 0) for j in range(8) for h in [.15 + .6 * abs(math.sin(j * 2.1 + i + s))]]; lampS(s * 2.6, y + 2, 2.4, ('#ff4fd0', '#4fd8ff')[(i + (s > 0)) % 2], 60)
        tube([(s * 4.9, 21.5, .3), (s * 3.2, 21.2, .3), (s * 2.2, 20.6, .3)], .1, 'dsteel'); lathe(M(s * 2.2, 20.2, .3, 0, 0, -s * .5), [(.4, -.4), (.3, .3), (0, .35)], 'steel', 20, cap=False)
    def S(h, w): a = grad(h, w, ((0, '#7a1f9a'), (.3, '#4a1a86'), (.65, '#241058'), (1, '#0e0830'))); rays(a, .5, 1.0, (-.42, -.2, .06, .28, .46), '#ff4fd0', .8, .018, 2.6); rays(a, .1, -.02, (2.75, 2.95), '#4fd8ff', .7, .02, 2.4); rays(a, .9, -.02, (-2.75, -2.95), '#a45cff', .8, .02, 2.4); halo(a, .5, 1, .6, '#ff5fd8', .6); return a
    return S, '#5a2090', .4, ('#d8b8ff', '#5a2a9a', (-3, 6, 8), 1.0, .5)
def p_roof():
    ground('concrete', 'mortar'); L = neon('l1', '#ffb84a', 3); neon('l2', '#4fd8ff', 3); neon('l3', '#ff4f8a', 3)
    with far(): mat('bld', '#2c3f8a', '#22306e'); mat('bld2', '#1e2a62'); city('bld2', 18, -18, (7, 13)); city('bld', 14, -13, (3, 8.5))
    for s in SS:
        for i, y in enumerate((0, 7.4, 14.8)):
            x = 4.25 - .3 * ((i + (s > 0)) % 2); box3(s * x, y + 3.6, -.9, 2.3, 7.2, 2, ('brick', 'brick2')[(i + (s > 0)) % 2], .03); box3(s * x, y + 7.25, -.8, 2.6, .3, 2.4, 'concrete')
            for r in range(16):
                for q in range(6): R.random() < .3 and box3(s * x - 1 + q * .4 + (r % 2) * .2, y + .3 + r * .44, .11, .36, .17, .05, ('brick2', 'mortar')[R.random() < .4], .02)
            for j, yy in enumerate((1.4, 3.6, 5.6)):
                g = 'glass' if (i + j + (s > 0)) % 3 else 'glass2'; wx = s * (x - .45); box3(wx, y + yy, .12, .9, 1.15, .12, 'concrete'); box3(wx, y + yy, .17, .7, .95, .1, g, .01); box3(wx, y + yy, .24, .05, .95, .04, 'dsteel', 0); box3(wx, y + yy, .24, .7, .05, .04, 'dsteel', 0); box3(wx, y + yy - .68, .3, 1.0, .12, .4, 'concrete', .02); j != 1 and leaves(wx, y + yy - .5, .4, 6, .4, .1)
            slab(2, s, y + (2.6 if s < 0 else 4.7), 3, 4.55, .7); lampS(s * 2.9, y + 3.4, 2, '#ffb45a', 40)
        beam((s * 3.05, 0, .4), (s * 3.05, 20, .4), .07, 'copper')
    m = M(-3.7, 22.2 - 3.6, .2); 
    for x, z in ((-.6, .5), (.6, .5), (-.6, -.5), (.6, -.5)): beam(m @ Vector((x, -1, z)), m @ Vector((x * .8, .3, z * .8)), .07, 'dsteel')
    lathe(m, [(.85, .3), (.9, .5), (.9, 1.9), (.95, 1.95), (.5, 2.4), (0, 2.6)], 'wood', 28); [lathe(m @ M(0, y, 0), [(.91, 0), (.94, .02), (.94, .1), (.91, .12)], 'dsteel', 28, cap=False) for y in (.6, 1.5)]
    Y.dish(M(3.6, 15 - .1 + 3.1, .5, 0, -.5), 1.0); box3(3.7, 8.6, .5, 1.3, 1.6, .15, 'ink'); plate(M(3.7, 8.6, .62), star(.55, .26), .06, 'l3', r=.02)
    bulbs(12.4, 11.4, .8, -1.5, L); tube([(-4.9, 5.2, -1), (0, 4.4, -1), (4.9, 5.0, -1)], .02, 'ink')
    def S(h, w):
        a = grad(h, w, ((0, '#4a6ad8'), (.25, '#2f48a8'), (.6, '#182668'), (1, '#0a1038'))); stars(a, 2, 420, .25); halo(a, .63, .115, .32, '#9ab8ff', .7); disc_(a, .63, .115, .085, '#fff2cc'); c = cloudy(h, w, 7, 1, 5); a += (np.clip((c - .55) * 5, 0, 1) * .22)[..., None] * np.array(lin('#8aa4ff'), 'f')
        for x, y, c in ((.36, .36, '#ff5f9a'), (.6, .47, '#ffd060'), (.42, .6, '#5fe0ff')):
            for i in range(16): t = i / 16 * tau; [halo(a, x + math.cos(t) * r, y + math.sin(t) * r * w / h, .006, c, 1.6 * r / .09) for r in (.03, .055, .08)]
        return a
    return S, '#2c449c', .5, ('#b8c8ff', '#3a4a98', (4, 7, 8), 1.3, .5)
def record(m, r, lab): lathe(m @ FR, [(0, -.06), (r, -.06), (r, .06), (0, .06)], 'dark', 64); [tube([m @ Vector((math.sin(a) * q, math.cos(a) * q, .065)) for a in np.linspace(0, tau, 60, endpoint=False)], .012 * r, 'dsteel', n=5, closed=True) for q in np.linspace(.42, .95, 9) * r]; lathe(m @ M(0, 0, .06) @ FR, [(r * .33, 0), (r * .32, .04), (0, .04)], lab, 40); lathe(m @ M(0, 0, .1) @ FR, [(r * .05, 0), (0, .01)], 'ink', 14)
def mirror(x, y, z, r, top=22.5):
    cs = ('#b08cff', '#ff8ae0', '#8ae0ff', '#f0e8ff'); [mat(f't{i}', c, c, rough=.15, spec=1, glow=.25) for i, c in enumerate(cs)]; beam((x, y + r, z), (x, top, z), .025, 'steel', 5); lathe(M(x, y + r * .95, z), [(r * .25, 0), (r * .25, r * .15), (0, r * .2)], 'gold', 16)
    for j in range(1, 10): e = j / 10 * math.pi - tau / 4; n = max(6, round(20 * math.cos(e))); [box(M(x, y, z, 0, i / n * tau) @ M(rx=-e) @ M(0, 0, r), (tau * r * math.cos(e) / n - .02 * r, r * .29, r * .06), f't{(i * 3 + j * 5 + i * j) % 4}', .01) for i in range(n)]
def p_vinyl():
    ground('black', neon('l1', '#c04fff', 2.2)); neon('l2', '#ff4fb8', 3); mat('lab1', '#ff4fa8', rough=.4); mat('lab2', '#ffb03a', rough=.4); mat('lab3', '#38c8e8', rough=.4)
    with far(): 
        record(M(0, 11.2, -12), 3.7, 'lab1'); tube([(math.cos(a) * 3.95, 11.2 + math.sin(a) * 3.95, -12) for a in np.linspace(0, tau, 60, endpoint=False)], .07, 'l2', closed=True); [mirror(x, y, -8, r) for x, y, r in ((-2.4, 17.6, .75), (2.0, 19.0, .95), (.2, 15.9, .5))]; crowd(0, -7, n=28); box3(0, 3.6, -10, 13, .3, 1.4, 'dsteel'); box3(0, 3.6, -9.25, 13, .08, .06, 'l1', 0); crowd(3.7, -9.6, n=30, s=.8)
    for s in SS:
        box3(s * 4.6, 11, -1.4, 2.2, 22, 1.4, 'purple')
        for i in range(5):
            y = i * 4.5 + (s > 0) * 1.7; slab(3, s, y + .35 if i else 3.2, 3, 4.2) if i or s > 0 else 0
            if i % 2 == 0: record(M(s * 3.75, y + 2.2, .15, 0, -s * .5), 1.2, ('lab1', 'lab2', 'lab3')[(i + (s > 0)) % 3])
            else: stack(s, y + .35, .85, 'l2', 3.7, 2) if i == 1 else [record(M(s * (3.1 + j * .28), y + 1.5, .1 - j * .1, 0, -s * 1.15), 1.0, ('lab2', 'lab3', 'lab1')[j % 3]) for j in range(5)]
            lampS(s * 2.6, y + 2.4, 2.4, ('#ff6fd0', '#a070ff')[i % 2], 55)
    def S(h, w): a = grad(h, w, ((0, '#8a2fa8'), (.35, '#5a2494'), (.7, '#2c1466'), (1, '#12093a'))); rays(a, .28, .19, (2.5, 2.9, 3.3, 3.7), '#ff9ae8', .35, .04, 1.6); rays(a, .7, .13, (2.7, 3.1, 3.5), '#b09aff', .4, .04, 1.8); stars(a, 5, 160, .2, .8); halo(a, .5, .5, .55, '#d04fd0', .5); return a
    return S, '#6a2a9c', .4, ('#f0c8ff', '#5a2a98', (-4, 6, 8), 1.15, .5)
def bigdrum(m, r, h, mt): 
    lathe(m, [(r * .95, 0), (r, .06), (r, h - .06), (r * .95, h)], mt, 48); lathe(m @ M(0, h, 0), [(r * .95, -.02), (r * .9, .03), (0, .05)], 'cream', 48, cap=False); [tube([m @ Vector((math.sin(a) * r * 1.03, y, math.cos(a) * r * 1.03)) for a in np.linspace(0, tau, 48, endpoint=False)], .07, 'gold', closed=True) for y in (.06, h - .03)]
    for i in range(12): a = (i + .5) / 12 * tau; q = m @ M(0, 0, 0, 0, a); beam(q @ Vector((0, .1, r * 1.05)), q @ Vector((0, h - .08, r * 1.05)), .03, 'steel', 6); box(q @ M(0, h / 2, r * 1.02), (.12, .26, .1), 'steel', .03)
    plate(m @ M(0, h / 2, r * 1.03), star(min(.5, h * .33), min(.24, h * .16)), .08, 'yellow', r=.02)
def cymbal(x, y, z, r, tilt): m = M(x, y, z, .28, 0, tilt); lathe(m, [(r, -.05), (r * .5, .03), (r * .2, .07), (r * .16, .18), (0, .22)], 'gold', 48, cap=False); beam((x, y - 2, z), (x, y, z), .035, 'steel'); B(m, 0, .25, 0, .07, .07, .07, 'steel', 2)
def p_drums():
    ground('dark', neon('l1', '#2fe6c0', 2)); neon('l2', '#ffcf5a', 3)
    with far():
        record_ = [tube([(math.cos(a) * r, 11.5 + math.sin(a) * r, -12) for a in np.linspace(0, tau, 60, endpoint=False)], t, k, closed=True) for r, t, k in ((3.6, .16, 'gold'), (3.25, .05, 'l1'))]; [(beam((-q * 2.3, 9.3, -11.6 + q * .2), (q * 2.1, 13.5, -11.6 + q * .2), .15, 'wood2'), B(M(), q * 2.2, 13.65, -11.6 + q * .2, .26, .34, .26, 'wood2')) for q in SS]
        [bigdrum(M(x, y, -9.5), r, h, c) for x, y, r, h, c in ((-3.5, 0, 1.5, 2.2, 'purple'), (3.4, 0, 1.6, 2.6, 'teal'), (0, 0, 1.3, 1.5, 'red'))]; crowd(0, -6.8, n=26); [cymbal(x, y, -9, r, t) for x, y, r, t in ((-2.6, 17.5, 1.2, .2), (2.5, 18.8, 1.3, -.2), (2.9, 6.2, 1.0, -.15), (-3, 5.6, 1.0, .15))]
    cs = ('teal', 'purple', 'red', 'blue')
    for s in SS:
        truss(s, 3.7, 4.9, 0, 22, 'dsteel', -1, .09, 1.8)
        for i in range(6):
            y = i * 3.75 + (s > 0) * 1.6; r = 1.15 + .15 * (i % 2); bigdrum(M(s * 3.95, y, .1, .16, 0, s * .06), r, 1.45, cs[(i + 2 * (s > 0)) % 4]); i % 2 == 0 and cymbal(s * 3.0, y + 2.75, .5, .95, -s * .28); lampS(s * 2.6, y + 2.3, 2.6, ('#5affe0', '#ffc860')[i % 2], 50); i % 2 and [beam((s * (3.5 + j * .3), y + 1.5, .3), (s * (3.3 + j * .5), y + 2.9, .4), .07, 'wood') for j in range(3)]
        slab(4, s, 20.4 if s < 0 else 1.2, 3, 4.3, .4)
    def S(h, w): a = grad(h, w, ((0, '#1fa898'), (.3, '#14786e'), (.65, '#0d4452'), (1, '#071c34'))); rays(a, .5, 1.02, (-.4, -.16, .12, .36), '#6affe0', .5, .035, 2.7); rays(a, .06, -.02, (2.7, 2.9), '#b8fff0', .4, .025, 2.2); rays(a, .94, -.02, (-2.7, -2.9), '#ffe08a', .4, .025, 2.2); return a
    return S, '#1f8a88', .42, ('#d0fff0', '#1f6a78', (-4, 6, 8), 1.2, .55)
def drape(s, y0, y1, x0, x1, z):
    n = 9
    for j in range(n): t = j / (n - 1); x = x0 + (x1 - x0) * t; tube([(s * x, y1, z + .1 * math.sin(j * 1.9)), (s * (x + .1 * (1 - t)), (y0 + y1) / 2 + .8, z + .12 * math.sin(j * 1.9)), (s * (x1 - (x1 - x) * .45), y0 + 1.1, z + .1), (s * (x1 - (x1 - x) * .8), y0, z + .1 * math.sin(j * 1.9))], .17, 'velvet', n=8)
    tube([(s * (x0 + .55), y0 + 1.25, z + .3), (s * (x1 - .3), y0 + .95, z + .35), (s * x1, y0 + 1.0, z)], .09, 'gold')
def p_stage():
    ground('wood', 'gold'); L = neon('l1', '#ffd05a', 3.2); neon('l2', '#ff9a3a', 2)
    with far():
        [tube([(x * k, 12 + y * k, -12) for x, y in star(3.7, 1.75)], .1 * (1 if k == 1 else .7), L, n=8, closed=True) for k in (1, .8)]; [B(M(), x * .9, 12 + y * .9, -11.9, .13, .13, .13, 'cream', 2) for x, y in star(3.7, 1.75)]; city('dark', 14, -15, (2, 7), 4.4, ('l2', 'l1')); [box3(0, y, -10, 13, .3, 1.4, 'gold') for y in (4.4,)]; crowd(4.5, -9.6, n=30, s=.85); crowd(0, -7, n=26)
        [(beam((x, y, -9), (x, 23, -9), .02, 'steel', 5), plate(M(x, y, -9, 0, r * .4), star(r, r * .47), .16, L, r=.05)) for x, y, r in ((-2.5, 18.3, .55), (2.1, 17.2, .45), (.2, 19.6, .65), (-1.2, 16.6, .3))]
    for s in SS:
        lathe(M(s * 3.35, 0, .5), [(.42, 0), (.42, .4), (.28, .6), (.26, 21), (.4, 21.4), (.4, 22)], 'gold', 26); [lathe(M(s * 3.35, y, .5), [(.27, 0), (.36, .06), (.36, .18), (.27, .24)], 'copper', 26, cap=False) for y in np.arange(2, 21, 3.1)]; box3(s * 4.9, 11, -1.4, 2, 22, 1.2, 'velvet')
        for i, y in enumerate((1.2, 8.2, 15.2)):
            y += (s > 0) * 2.6; drape(s, y, y + 4.6, 3.0, 4.9, .1); slab(5, s, y + 5.35, 3, 4.3, .4); lampS(s * 2.7, y + 3, 2.8, '#ffc060', 60); m = M(s * 3.1, y + 4.75, 1.0, .5, 0, s * .5); lathe(m, [(.34, -.5), (.3, -.1), (.2, .25), (0, .3)], 'dsteel', 20, cap=False); lathe(m, [(.31, -.45), (0, -.42)], L, 20)
            plate(M(s * 3.35, y + 6.4, .95), star(.5, .24), .12, L, r=.03)
    [box3(0, .1 + i * .18, 1.4 - i * .5, 5.4 - i * .6, .18, 1.0, 'velvet' if i % 2 else 'gold', .03) for i in range(3)]
    def S(h, w): a = grad(h, w, ((0, '#a85a28'), (.28, '#6e2f4c'), (.6, '#341a50'), (1, '#140a30'))); rays(a, .5, .72, (-.62, -.36, -.12, .12, .36, .62), '#ffcf6a', .55, .045, 2.0); halo(a, .5, .46, .5, '#ffb040', .5); stars(a, 9, 140, .3, .8); return a
    return S, '#7a3a50', .38, ('#ffe4b8', '#6a3a78', (-4, 6, 8), 1.2, .5)
def isle(x, y, z, s): 
    lathe(M(x, y, z, 0, x), [(0, -1.5 * s), (.35 * s, -1.0 * s), (.8 * s, -.4 * s), (1.1 * s, -.08 * s), (1.05 * s, .02 * s), (0, .06 * s)], 'moon', 14, f=lambda a, q: 1 + .14 * math.sin(a * 3 + q * 4), sharp=.3); Y.iceshards(M(x, y, z), .8 * s, 'crys'); Y.iceshards(M(x + .5 * s, y, z + .3 * s), .45 * s, 'crys2')
def p_aurora():
    ground('panel2', 'gold'); neon('l1', '#7af0ff', 2); neon('l2', '#d59cff', 2)
    with far(): [isle(x, y, -10, s) for x, y, s in ((-2.7, 14.6, 1.1), (2.4, 17.4, 1.3), (1.6, 8.8, .9), (-1.7, 6.3, .8), (3.6, 12.4, .7))]; [Y.iceshards(M(x, -.4, -11), 2.2, 'crys2' if i % 2 else 'crys') for i, x in enumerate((-5.5, -3.2, 3.3, 5.6))]
    for s in SS:
        for i in range(5):
            y = i * 4.6 + (s > 0) * 1.4 - 1.4; m = M(s * 4.05, y, -.2); lathe(m, [(.62, 0), (.5, .3), (.46, 3.9), (.62, 4.2)], 'white', 28, f=lambda a, q: 1 + .05 * math.cos(a * 10)); [lathe(m @ M(0, q, 0), [(.5, 0), (.66, .05), (.66, .22), (.5, .27)], 'gold', 28, cap=False) for q in (.1, 3.95)]; slab(6, s, y + 4.65, 3, 4.15, .1)
            Y.iceshards(M(s * 4.1, y + 4.65, -.1), .85, 'crys' if i % 2 else 'crys2'); Y.iceshards(M(s * 3.3, y + 4.65, .2), .4, 'crys2' if i % 2 else 'crys'); tube([(s * 3.9, y + 3.4, .1), (s * 2.9, y + 3.1, .2), (s * 2.65, y + 2.2, .2)], .06, 'gold'); lathe(M(s * 2.65, y + 1.7, .2), [(0, -.3), (.2, .1), (.12, .45), (0, .5)], 'l1' if i % 2 else 'l2', 6, sharp=.2); lampS(s * 2.6, y + 2, 1.8, ('#7ae4ff', '#d09aff')[i % 2], 45)
    def S(h, w):
        a = grad(h, w, ((0, '#b08cf0'), (.2, '#6a58c8'), (.55, '#2c2a80'), (1, '#0c0e3a'))); stars(a, 4, 420, .3); xx = np.linspace(0, 1, w)[None]; yy = np.linspace(0, 1, h)[:, None]
        for c, y0, f, ph, p in (('#3fffb0', .24, 5, 0, .9), ('#5fd0ff', .34, 4, 2, .7), ('#d05fff', .15, 6, 4, .8)): l = y0 + .05 * np.sin(xx * f + ph) + .025 * np.sin(xx * f * 2.7 + ph * 2); d = l - yy; k = np.where(d > 0, np.exp(-d * 9), np.exp(d * 70)) * (.65 + .35 * np.sin(xx * 60 + 6 * np.sin(xx * 9 + ph))); a += (k * p * .75)[..., None] * np.array(lin(c), 'f')
        c = cloudy(h, w, 11, 1, 4); k = np.clip((c - .42) * 4, 0, 1) * np.clip((yy - .55) * 2.6, 0, 1); a[:] = a * (1 - k[..., None] * .7) + (k * .7)[..., None] * np.array(lin('#e0b8ff'), 'f'); return a
    return S, '#7a66d0', .4, ('#fff0ff', '#7a6ad0', (-4, 7, 8), 1.1, .5)
def p_reef():
    ground('seasand'); neon('l1', '#ffe27a', 2)
    with far():
        [Y.castle(M(x, y, -12), 'marble', s, 'coral3') for x, y, s in ((2.5, 0, 3.6), (-2.9, 0, 2.6))]; [ball(M(x, y, -13, s=(r * 1.3, r, r)), 'searock', 'static', 4, .2) for x, y, r in ((-5, 0, 2.6), (5.5, 0, 3), (0, -.6, 1.4), (4.6, 8, 1.2), (-4.8, 12, 1.4))]; Y.castle(M(4.3, 8.9, -12.4), 'marble', 1.7, 'coral'); [Y.kelp(M(x, 0, -9), h, 5) for x, h in ((-1.6, 3.5), (.8, 2.6), (3.7, 4))]
        [tube([(x + u * .55 * s_, y + .16 * math.sin(u * 3) * s_, -8) for u in np.linspace(-1, 1, 7)], .17 * s_, c, n=10, taper=lambda t: max(.12, math.sin(math.pi * min(1, t * .85 + .1)))) and plate(M(x - .62 * s_, y, -8), [(0, 0), (-.34 * s_, .24 * s_), (-.24 * s_, 0), (-.34 * s_, -.24 * s_)], .04, c, r=0) for x, y, s_, c in ((-1.1, 13.4, .7, 'orange'), (-.3, 12.6, .5, 'yellow'), (1.4, 16.2, .6, 'pink'), (.4, 7.4, .6, 'orange'), (1.3, 6.8, .45, 'yellow'))]
    for s in SS:
        for i in range(8): ball(M(s * (4.6 + .2 * math.sin(i * 2)), i * 3, -1.2, s=(1.25 + .25 * math.sin(i * 1.7 + s), 2.0, 1.2)), 'searock', 'static', 4, .22)
        for i in range(5):
            y = i * 4.4 + (s > 0) * 1.9; k = (i * 2 + (s > 0)) % 4; slab(7, s, y + .2, 3, 4.15, .3) if i or s > 0 else 0; m = M(s * 3.75, y + .2, .3)
            if k == 0: Y.column(m @ M(0, 0, -.2), 3.6, i % 2 == 0, .95); Y.coral(m @ M(-s * .75, 0, .3), 1.3, 'coral2')
            elif k == 1: Y.coral(m, 2.9, 'coral'); Y.coral(m @ M(s * .7, 0, -.2), 2.0, 'coral3')
            elif k == 2: Y.clam(m @ M(0, 0, .2, .1, -s * .4), 1.0); Y.kelp(m @ M(s * .7, 0, -.3), 3.0, 5)
            else: Y.castle(m @ M(0, 0, -.1), 'marble', 1.5, 'coral'); Y.kelp(m @ M(-s * .8, 0, .2), 1.6, 4)
            [B(M(), s * (3.0 + .2 * math.sin(j)), y - .5 + j * .3, .6, .13, .13, .13, ('coral', 'coral2', 'coral3')[j % 3], 2) for j in range(2)]; lampS(s * 2.5, y + 2, 2.6, ('#8af0ff', '#ffd0a0')[i % 2], 40)
    Y.chest(M(3.3, .1, 1.6, 0, -.4), 1.1); Y.kelp(M(-3.2, 0, 1.4), 2.4, 5); Y.starfish(M(-2.4, .05, 2), .4, 'orange')
    def S(h, w):
        a = grad(h, w, ((0, '#0a4f8c'), (.3, '#0f74b4'), (.65, '#1f9fd4'), (.92, '#6fdcf0'), (1, '#c8fbff'))); rays(a, .5, -.12, (2.62, 2.84, 3.02, 3.2, 3.38, 3.6), '#c8fbff', .45, .04, 2.6); r = np.random.default_rng(3)
        for _ in range(46): x, y, q = r.random() * .6 + .2, r.random(), r.random() ** 2 * .012 + .004; halo(a, x, y, q, '#d8ffff', .25); halo(a, x - q * .4, y - q * .2, q * .4, '#ffffff', .6)
        return a
    return S, '#1c86bc', .52, ('#e8ffff', '#2a86b8', (-2, 9, 6), 1.6, .8)
def p_candy():
    ground('frost', 'cream'); neon('l1', '#ffe27a', 2)
    with far():
        [ball(M(x, y, -13, s=(r * 1.5, r, r)), c, 'static', 4) for x, y, r, c in ((-5, -.6, 3, 'mint'), (4.8, -.8, 3.4, 'lilac'), (0, -1.2, 2.6, 'frost'))]; Y.gingerhouse(M(-1.2, 1.1, -10, 0, .3), .9); Y.lolly(M(1.7, 1.2, -10.5), 3.4, 'purple', 'white'); Y.lolly(M(3.4, 2.2, -11), 3.0, 'mint', 'white'); Y.cane(M(-3.3, 1.7, -10.5), 2.4)
        for x, y, k in ((-2.6, 14.5, 1), (2.7, 17.6, 1.2), (1.9, 9.4, .8), (-1.3, 19.6, .7)): [B(M(), x + q * k, y + b * k, -10, r * k, r * .8 * k, r * k, 'cream', 3) for q, b, r in ((-.9, 0, .5), (-.3, .25, .65), (.4, .15, .6), (1, 0, .42))]
    for s in SS:
        for i in range(5):
            y = i * 4.5 + (s > 0) * 1.8 - 1.2; c = ('ginger', 'wafer', 'berry')[(i + (s > 0)) % 3]; m = M(s * 4.2, y, -.5); lathe(m, [(1.05, 0), (1.0, .2), (.98, 4.0), (1.05, 4.2)], c, 30); lathe(m @ M(0, 4.0, 0), [(1.1, -.2), (1.22, 0), (1.15, .3), (.9, .45)], 'cream', 30, cap=False)
            [tube([(s * 4.2 + math.sin(a) * 1.12, y + 4.0, -.5 + math.cos(a) * 1.12), (s * 4.2 + math.sin(a) * 1.13, y + 3.9 - h, -.5 + math.cos(a) * 1.13)], .15, 'cream', n=10) or B(M(), s * 4.2 + math.sin(a) * 1.13, y + 3.88 - h, -.5 + math.cos(a) * 1.13, .16, .17, .16, 'cream') for a, h in [(j / 9 * math.pi - math.pi / 2, .15 + .6 * abs(math.sin(j * 2.3 + i))) for j in range(10)]]
            lathe(M(s * 3.95, y + 1.9, .42) @ FR, [(.42, 0), (.42, .12), (.3, .14), (.3, .02), (0, .02)], 'cream', 26); lathe(M(s * 3.95, y + 1.9, .45) @ FR, [(.3, 0), (0, .02)], 'glass', 22); [box3(s * 3.95, y + 1.9, .55, *q, .05, 'cream', .01) for q in ((.06, .6), (.6, .06))]
            slab(8, s, y + 4.55, 3, 4.2, .1); n = M(s * 3.5, y + 4.6, .1); k = (i + 2 * (s > 0)) % 4
            if k == 0: Y.lolly(n, 2.3, 'candyred', 'white')
            elif k == 1: Y.cupcake(n, .95, 'frost'); Y.cane(n @ M(s * .8, 0, .3), 1.6)
            elif k == 2: Y.gumdrops(n, 1.0); Y.lolly(n @ M(s * .7, 0, -.4), 2.5, 'purple', 'white')
            else: Y.gingerman(n @ M(ry=-s * .3), .75); Y.cane(n @ M(s * .85, 0, 0), 2)
            lampS(s * 2.6, y + 2.3, 2.6, ('#ffd0a0', '#ffb0e0')[i % 2], 40)
    def S(h, w): a = grad(h, w, ((0, '#ffc0a8'), (.25, '#ff9cc8'), (.55, '#b87ae0'), (1, '#5a44b8'))); c = cloudy(h, w, 21, 1, 3.5); k = np.clip((c - .5) * 5, 0, 1) * .4; a[:] = a * (1 - k[..., None]) + k[..., None] * np.array(lin('#ffd8ec'), 'f'); stars(a, 6, 180, .4, .8); halo(a, .5, 1, .7, '#fff0c0', .4); return a
    return S, '#e09ad0', .42, ('#fff0e0', '#b08ad8', (-4, 7, 8), 1.9, .95)
def p_space():
    ground('moon', 'panel2'); neon('l1', '#4fe6ff', 2.4); neon('l2', '#ff9a3a', 2.4)
    with far(): 
        [ball(M(x, y, -13, s=(r * 1.5, r, r)), 'moon2', 'static', 4, .16) for x, y, r in ((-5, -1, 2.6), (4.8, -1.4, 3.2), (0, -1.6, 2.4))]; Y.rocket(M(-1.5, 1.0, -10), 1.0); Y.dome(M(1.9, 1.0, -10), 1.2); Y.dish(M(3.8, 1.8, -11), 1.1)
        [ball(M(x, y, -11, s=(r, r * .8, r)), 'moon', 'static', 3, .3) for x, y, r in ((-1.9, 8.4, .35), (1.2, 10.2, .45), (2.6, 7.2, .28), (-.4, 13.2, .3))]
    for s in SS:
        for i in range(5):
            y = i * 4.5 + (s > 0) * 1.7 - 1.3; m = M(s * 4.25, y, -.4); lathe(m, [(.8, 0), (1.05, .25), (1.05, 3.5), (.8, 3.8), (.7, 4.3)], 'panel', 30); [lathe(m @ M(0, q, 0), [(1.06, 0), (1.12, .03), (1.12, .16), (1.06, .19)], c, 30, cap=False) for q, c in ((.5, 'orange'), (3.1, 'orange'), (1.0, 'l1'))]
            lathe(M(s * 3.95, y + 2.1, .55) @ FR, [(.5, -.1), (.5, .08), (.36, .1), (.36, 0)], 'steel', 28, cap=False); B(M(), s * 3.95, y + 2.1, .5, .38, .38, .14, 'glass' if i % 2 else 'glass2'); slab(9, s, y + 4.5, 3, 4.2, .1); n = M(s * 3.65, y + 4.55, .1); k = (i + 2 * (s > 0)) % 4
            if k == 0: Y.dome(n, .85); Y.fern(n @ M(0, .3, 0), .5)
            elif k == 1: Y.dish(n, 1.0)
            elif k == 2: Y.robot(n @ M(ry=-s * .4), .75)
            else: Y.crystals(n, .8)
            tube([(s * 3.2, y + .3, .3), (s * 2.95, y + .6, .4), (s * 2.95, y + 3.3, .4), (s * 3.2, y + 3.7, .3)], .09, 'copper', n=10); i % 2 == 0 and [box(M(s * 2.6, y + 1.6 + q * .55, .2, .5, s * .5), (.9, .5, .05), 'blue', .02) for q in (0, 1)]; lampS(s * 2.5, y + 2.3, 2.6, ('#7fe8ff', '#ffb070')[i % 2], 38)
    def S(h, w):
        a = grad(h, w, ((0, '#5a4ac8'), (.25, '#34289a'), (.6, '#170f58'), (1, '#08062c'))); c = cloudy(h, w, 31, 1.2, 2.2); d = cloudy(h, w, 32, 1.2, 2.2); a += (np.clip((c - .5) * 4, 0, 1) * .4)[..., None] * np.array(lin('#a04fe0'), 'f') + (np.clip((d - .52) * 4, 0, 1) * .35)[..., None] * np.array(lin('#3f8aff'), 'f'); stars(a, 8, 620, .1, 1.1)
        yy, xx = np.mgrid[:h, :w].astype('f')
        for x, y, r, c1, c2, ring_ in ((.62, .17, .15, '#ff9a6a', '#8a3a9a', 1), (.33, .38, .07, '#7fe0d8', '#2a5a9a', 0), (.66, .55, .045, '#ffd8a0', '#a05a5a', 0)):
            u = (xx - x * w) / (r * w); v = (yy - y * h) / (r * w); q = np.hypot(u, v); k = np.clip((1 - q) * r * w / 1.5 + .5, 0, 1)[..., None]; l = np.clip(.75 - .55 * (u + v) * .7 - .25 * q ** 4, .04, 1)[..., None]; bd = (.5 + .5 * np.sin(v * 9 + np.sin(u * 3) * .6))[..., None]; col = (np.array(lin(c1)) * bd + np.array(lin(c2)) * (1 - bd)) * l * 1.3; back = a.copy(); a[:] = a * (1 - k) + col * k
            if ring_: uu = u * .94 + v * .34; vv = (-u * .34 + v * .94) * 3.6; e = np.hypot(uu, vv); rk = (np.clip((e - 1.35) * 12, 0, 1) * np.clip((2.05 - e) * 12, 0, 1) * (.55 + .45 * np.sin(e * 28)))[..., None] * .85; vis = np.where((vv > 0)[..., None] | (q[..., None] > 1), 1, 0); a[:] = a * (1 - rk * vis) + np.array(lin('#ffd8b8')) * rk * vis
        halo(a, .5, 1, .5, '#8a7aff', .4); return a
    return S, '#4a3aa8', .42, ('#f4f0ff', '#4a40a0', (-5, 7, 8), 1.25, .45)
PL = [p_festival, p_club, p_roof, p_vinyl, p_drums, p_stage, p_aurora, p_reef, p_candy, p_space]
def dim(im):
    """a little darker, so that the floors stand out; done here because a second sheet over the whole screen costs the phone time"""
    return (np.asarray(im) * .82 + np.array([6, 2, 20]) * .18).round().astype('u1')
def place(k):
    far.L = []; world(40 + k); S, haze, hz, (key, rimc, frm, kp, sp) = PL[k](); sky(key, rimc, sp); sun(frm, key, kp, .3); sun((5, 4, -7), rimc, 1.6, .4); px = PXW * (1 if Q >= .5 else .5); n = int(16 + 44 * Q)
    f = shoot(px, n, f'p{k}f', 'near'); a = shoot(px, n, f'p{k}n', 'far'); h, w = a.shape[:2]; o = S(h, w); hc = np.array(lin(haze), 'f'); yy = np.linspace(0, 1, h)[:, None, None]
    m = hz * (.75 + .5 * yy); o = o * (1 - f[..., 3:4]) + f[..., :3] * (1 - m) + hc * m * f[..., 3:4]; o = nd.gaussian_filter(o, (.7 * w / 640, .7 * w / 640, 0)); al = a[..., 3:4]
    def bleed(o): b = np.clip(o - .75, 0, 2.5); return nd.gaussian_filter(b, (w / 110, w / 110, 0)) * .5 + nd.gaussian_filter(b, (w / 32, w / 32, 0)) * .45      # bright lamps bleed a little
    # two pictures: the game moves the towers at the sides (n) faster than what lies behind them (p); the towers' lamps shine on both
    g = bleed(a[..., :3]); o = film((o + bleed(o) + g).astype('f'), 1.0, 1.1); c = film((a[..., :3] / np.maximum(al, .02) + g).astype('f'), 1.0, 1.1); near = np.concatenate([c, (np.clip(al, 0, 1) * 255).round().astype('u1')], -1)
    im = Image.fromarray(o); im.paste(Image.fromarray(near[..., :3]), (0, 0), Image.fromarray(near[..., 3])); im.save(f'{OUT}/place_{k}.png')
    if Q == 1: near[..., :3] = dim(near[..., :3]); json.dump({f'p{k}': {'src': store(dim(o), q=82)}, f'n{k}': {'src': store(near, q=82)}}, open(f'{OUT}/place_{k}.json', 'w'))
if __name__ == '__main__':
    for k in range(10):
        if WANT in ('', str(k)): place(k); print('done', k, flush=True)
