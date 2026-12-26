"""ZERA! LAVA: the dragon's kitchen.   python tools/blender/arena/lava.py out_dir [quality 0..1] [view|walls|props]"""
import sys, os, json, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit; from kit import *
OUT = sys.argv[1]; Q = float(sys.argv[2]) if len(sys.argv) > 2 else 1; ONLY = sys.argv[3] if len(sys.argv) > 3 else ''; os.makedirs(OUT, exist_ok=True); sc = start(); tau = math.tau
GAP, X0, STEPS = 1.75, 4.6, 5; EDGE = X0 - 4 * GAP - 1.05; GATE, HZ, LAVA, WZ = 14.6, 3.75, -2.5, -4.3; LANE = [2.55, -.85, .85, -2.55]; LAMPS = [(-1.2, 3.3), (4.4, 3.3), (10, 3.3)]; XR = GATE + 3
# ---------------------------------------------------------------- paint
mat('brick', '#a4513f', '#6e2f2a', 'stone', rough=.85); mat('brick2', '#8a3f38', '#5a2628', 'stone', rough=.85); mat('mortar', '#4a2c2a', '#38201f', 'stone')
mat('slab', '#8f6b5a', '#54393a', 'stone', rough=.6); mat('slab2', '#735650', '#463236', 'stone', rough=.6); mat('joint', '#2a1a1c'); mat('foot', '#8c7468', '#5d4a45', 'stone')
mat('iron', '#5b5866', '#3d3a48', rough=.4, spec=.6); mat('black', '#2a2632'); mat('copper', '#ee8a4e', '#b9572c', rough=.3, spec=.7); mat('brass', '#ffc650', '#d08a20', rough=.3, spec=.7)
mat('wood', '#b5733d', '#6f4022', 'wood'); mat('log', '#8a5a38', '#54331e', 'wood'); mat('cut', '#f0c78c', '#d39a58', 'wood'); mat('flame', '#ffd267', glow=5); mat('ember', '#ff6a18', glow=5); mat('bone', '#fff0cc', '#e3c48e', 'stone')
mat('red', '#e23f2c', '#a32222', 'stone', scale=.6); mat('red2', '#b32a2a', '#7a1a26', 'stone', scale=.6); mat('soup', '#ff9a2a', '#e0641a', glow=.5); mat('slime', '#8fe04a', '#4fa82a', glow=.35); mat('white', '#fff6e6'); mat('green', '#4fae4a'); mat('sausage', '#c4452e', '#8f2a22'); mat('sack', '#e2c08c', '#b58d58', 'cloth'); mat('rope', '#d8b070'); mat('jar', '#5cc8d8', rough=.2); mat('jar2', '#ffd05a', rough=.2); mat('jar3', '#e06ad0', rough=.2); mat('throat', '#7a1408', glow=.6)

def row(axis, at, a0, a1, y0, y1, out, g, W=1.45, H=.62, D=.4, skip=None):
    """bricks in rows, each a little different; out = which way the wall faces"""
    n = round((y1 - y0) / H); H = (y1 - y0) / n
    for r in range(n):
        a = a0 - (r % 2) * W / 2
        while a < a1:
            w = W * R.uniform(.86, 1.14); l, h = max(a, a0), min(a + w, a1); a += w; y = y0 + (r + .5) * H
            if h - l < .2 or (skip and skip((l + h) / 2, y)): continue
            d = R.uniform(-.05, .07); s = ((h - l) - .07, H - .07, D); c = (l + h) / 2; m = 'brick' if R.random() < .62 else 'brick2'; t = R.uniform(-.012, .012)
            box(M(c, y, at + out * (d - D / 2), 0, 0, t) if axis == 'x' else M(at + out * (d - D / 2), y, c, 0, tau / 4, t), s, m, .06, g, 2, .012)
# ---------------------------------------------------------------- the back wall and the floor are photographed, so every brick may be real
WX = (-17, XR + 3); WY = (8.4, LAVA - .3); SP = -8.2
row('x', WZ + .3, WX[0], WX[1], LAVA - .4, 8.8, 1, 'wall', skip=lambda x, y: abs(x - SP) < 1 and 2.2 < y < 4.4); box(M(1.5, 3, WZ - .12), (39, 13, .5), 'mortar', 0, 'wall')
x = EDGE + .02; i = 0
while x < XR + .5:
    w = R.uniform(1.5, 2.1); z = -4.0
    while z < HZ - .1:
        d = R.uniform(1.2, 2.1); d = HZ - z if HZ - z - d < .8 else d; box(M(x + w / 2, -.16 + R.uniform(-.012, .012), z + d / 2, 0, R.uniform(-.008, .008)), (w - .07, .32, d - .07), 'slab' if R.random() < .6 else 'slab2', .06, 'floor', 2, .025); z += d
    x += w; i += 1
box(M((EDGE + XR) / 2, -.3, -.2), (XR - EDGE, .4, 8), 'joint', 0, 'floor')
for s in range(STEPS):        # iron trays of the hot plates; the glowing coils are drawn by the game
    for l in LANE:
        m = M(X0 - s * GAP, 0, l); box(m @ M(0, .0, 0), (GAP - .14, .09, 1.54), 'iron', .035, 'floor', 2); lathe(m @ M(0, .045, 0), [(.71, 0), (.70, .025), (.66, .025), (.64, .0)], 'brass', 40, 'floor', cap=False); lathe(m, [(.64, .02), (.64, .047), (0, .047)], 'black', 40, 'floor')
        for u in (-1, 1):
            for v in (-1, 1): ball(m @ M(u * .7, .05, v * .64, s=(.06, .03, .06)), 'brass', 'floor', 2)
        lamp(X0 - s * GAP, .5, l, '#ff7a28', [0, 0, 2, 5, 9][s], .3) if s > 1 else 0
# ---------------------------------------------------------------- real things
box(M((EDGE + XR) / 2, -1.6, -.2), (XR - EDGE - .3, 2.3, HZ + 3.6), 'mortar', 0)
row('x', HZ + .16, EDGE - .06, XR, LAVA - .3, -.36, 1, 'static', W=1.5, H=.66); row('z', EDGE - .1, -4.1, HZ + .1, LAVA - .3, -.36, -1, 'static', W=1.5, H=.66)
x = EDGE - .14
while x < XR: w = R.uniform(1.6, 2.3); box(M(x + w / 2, -.17, HZ + .1), (w - .05, .36, .42), 'foot', .07, seg=2, wob=.02); x += w
z = -4.0
while z < HZ - .1: w = min(R.uniform(1.4, 2), HZ - .1 - z); box(M(EDGE - .05, -.17, z + w / 2), (.42, .36, w - .05), 'foot', .07, seg=2, wob=.02); z += w
x = EDGE + .6
while x < XR: box(M(x, -.62, HZ + .22), (.36, .38, .6), 'wood', .05); lathe(M(x, -.62, HZ + .52, tau / 4), [(.13, 0), (.13, .04), (0, .06)], 'iron', 10); x += 2.6
def pier(x):
    y = LAVA - .3; n = 0
    while y < 8.4: h = .62; box(M(x, y + h / 2, WZ + .62), (1.24 if n % 2 else 1.12, h - .05, .86), 'brick' if n % 3 else 'brick2', .06, seg=1, wob=.015); y += h; n += 1
    if x < EDGE: box(M(x, LAVA + .4, WZ + .7), (1.7, 1.2, 1.15), 'foot', .1, seg=2)
    else: box(M(x, .16, WZ + .7), (1.55, .36, 1.1), 'foot', .07, seg=2)
    for y in (1.75, 4.7):
        box(M(x, y, WZ + .64), (1.38, .34, .98), 'iron', .03); [box(M(x, y + u * .17, WZ + .64), (1.42, .06, 1.02), 'copper', .015) for u in (-1, 1)]
        for u in (-.45, 0, .45): ball(M(x + u, y, WZ + 1.14, s=(.065, .065, .045)), 'brass', sub=1)
for x in (-12.6, -4.6, 1.6, 7.2, 12.8): pier(x)
def logs(x, z, n=3, r=.19):
    for j in range(n):
        for i in range(n - j): c = (x + (i - (n - 1 - j) / 2) * r * 2.05, r + j * r * 1.75, z + R.uniform(-.08, .08)); tube([(c[0], c[1], c[2] - r * 2.4), (c[0], c[1], c[2] + r * 2.4)], r, 'log', n=10); lathe(M(c[0], c[1], c[2] + r * 2.4, tau / 4), [(r * .86, 0), (r * .8, .02), (0, .02)], 'cut', 10)
logs(1.75, WZ + 1.02, 3, .17); logs(7.4, WZ + 1.6, 4); logs(13.3, WZ + 1.7, 3)
def lantern(x, y):
    z = WZ + 1.15; box(M(x, y + 1.1, WZ + .36), (.32, .62, .12), 'iron', .03); tube([(x, y + 1.25, WZ + .4), (x, y + 1.32, WZ + .8), (x, y + 1.24, z), (x, y + .95, z)], .05, 'copper', n=7); c = M(x, y, z)
    lathe(c, [(.1, -.72), (.2, -.62), (.38, -.5), (.44, -.46), (.44, -.4), (.34, -.4)], 'brass', 14); lathe(c, [(.5, .5), (.5, .56), (.3, .74), (.12, .94), (.1, 1.0), (0, 1.02)], 'copper', 14); lathe(c, [(.42, .44), (.47, .5)], 'brass', 14, cap=False)
    for k in range(6): a = k / 6 * tau + .3; tube([(x + math.sin(a) * .37, y - .42, z + math.cos(a) * .37), (x + math.sin(a) * .4, y + .5, z + math.cos(a) * .4)], .026, 'brass', n=5)
    lathe(c, [(.14, -.4), (.13, -.18), (0, -.17)], 'bone', 10); lathe(c, [(.02, -.2), (.13, -.06), (.15, .06), (.1, .22), (.03, .38), (0, .42)], 'flame', 10); lamp(x, y + .05, z + .55, '#ffa548', 170, .3)
for l in LAMPS: lantern(*l)
tube([(-3.9, 6.2, WZ + .8), (12.2, 6.2, WZ + .8)], .06, 'iron')
for x, r in ((-3.3, .5), (-2.3, .36), (2.7, .4), (3.3 + .4, .52), (5.6, .36), (6.3, .3), (8.6, .5), (9 + .0, .3), (11.4, .42)):
    z = WZ + .84; tube([(x, 6.2, z), (x, 5.35, z)], .035, 'iron', n=6); lathe(M(x, 5.3 - r, z + .06, tau / 4), [(r * .9, -.14), (r, 0), (r * 1.04, .03), (r * .98, .05), (r * .9, -.06), (0, -.07)], 'copper', 24)
def shelf(x, y, w):
    box(M(x, y, WZ + .72), (w, .12, .62), 'wood', .03); [box(M(x + s * w * .36, y - .22, WZ + .62), (.1, .34, .4), 'iron', .02) for s in (-1, 1)]; u = -w / 2 + .3; k = 0
    while u < w / 2 - .15: h = R.uniform(.34, .6); r = R.uniform(.14, .2); lathe(M(x + u, y + .06, WZ + .76), [(r, 0), (r * 1.06, h * .5), (r * .9, h * .85), (r * .55, h), (r * .6, h + .07), (0, h + .08)], ('jar', 'copper', 'jar2', 'jar3', 'bone')[k % 5], 12); u += r * 2 + .1; k += 1
shelf(4.4, 1.55, 2.6); shelf(10, 1.55, 2.4); shelf(-1.5, 1.35, 0.0) if 0 else None
def cauldron(x, z, s, stuff):
    m = M(x, 0, z, s=s)
    for i in range(9): a = i / 9 * tau; ball(m @ M(math.sin(a) * .72, .08, math.cos(a) * .72, ry=a, s=(.2, .15, .16)), 'foot', sub=1, wob=.2)
    for i in range(5): a = i * 1.26; tube([m @ Vector((math.sin(a) * .55, .1, math.cos(a) * .55)), m @ Vector((0, .3, 0))], .09 * s, 'log', n=7)
    for i in range(8): a = i * .8; lathe(m @ M(math.sin(a) * .36, .12, math.cos(a) * .36), [(.1, 0), (.13, .12), (.05, .3), (0, .4)], 'ember', 7)
    lathe(m, [(.2, .42), (.6, .52), (.82, .82), (.84, 1.1), (.7, 1.38), (.74, 1.46), (.8, 1.5), (.76, 1.55), (.66, 1.5), (.64, 1.4), (0, 1.4)], 'iron', 26, sharp=.9); lathe(m, [(.65, 1.42), (0, 1.47)], stuff, 20, cap=False)
    for i in range(7): a = i * 2.4; r = .1 + i * .07; ball(m @ M(math.sin(a) * r, 1.45, math.cos(a) * r, s=(.1, .07, .1)), stuff if i % 3 else 'bone', sub=1)
    for s_ in (-1, 1): tube([m @ Vector((s_ * (.8 + .16 * math.sin(t)), 1.2 - .16 * math.cos(t), 0)) for t in [i / 7 * math.pi for i in range(8)]], .045 * s, 'brass', n=6)
    tube([m @ Vector((.1, 1.4, 0)), m @ Vector((.5, 2.1, -.1))], .045 * s, 'wood', n=6); lamp(x, .35, z + .9 * s, '#ff7a28', 45, .3)
cauldron(-2.5, WZ + .98, .72, 'soup'); cauldron(15.4, WZ + 1.7, 1.1, 'slime')
def rack(x, y):
    tube([(x - 1, y, WZ + .95), (x + 1, y, WZ + .95)], .07, 'wood'); [box(M(x + s * .85, y, WZ + .62), (.12, .3, .6), 'iron', .02) for s in (-1, 1)]
    for i, k in enumerate((-.7, -.42)): tube([(x + k, y, WZ + 1), (x + k, y - .3, WZ + 1.02), (x + k - .1, y - .5, WZ + 1.04), (x + k - .06, y - .85, WZ + 1.04), (x + k + .08, y - 1.0, WZ + 1.03)], .11, 'sausage', n=9, taper=lambda u: .3 if u < .3 else (1 if u < .95 else .4))
    for j in range(7): ball(M(x - .02 + (j % 2) * .16 - .08, y - .25 - j * .11, WZ + 1.02, s=(.12, .13, .12)), 'white'); 
    for j in range(8): a = j * .9; lathe(M(x + .55 + math.sin(a) * .1, y - .3 - j * .05, WZ + 1.02 + math.cos(a) * .08, 0, 0, math.pi + math.sin(a) * .5), [(.07, 0), (.075, .1), (.05, .3), (0, .46)], 'sausage' if 0 else 'red', 7); 
    ball(M(x + .55, y - .22, WZ + 1.02, s=(.14, .09, .12)), 'green')
rack(-.95 + .1, 2.35 - .4)
def sack(x, z, s): m = M(x, 0, z, s=s); lathe(m, [(.42, 0), (.55, .2), (.56, .55), (.4, .85), (.2, .98), (.3, 1.12), (.22, 1.1), (0, 1.02)], 'sack', 16, f=lambda a, y: 1 + .05 * math.sin(a * 5 + y * 4), sharp=1.5); tube([m @ Vector((math.sin(i / 10 * tau) * .22, .97, math.cos(i / 10 * tau) * .22)) for i in range(10)], .035 * s, 'rope', n=5, closed=True)
sack(16.9, WZ + 1.9, 1.1); sack(11.2, WZ + 1.55, .8)
for x, z, r in ((8.9, WZ + 1.6, .42), (9.7, WZ + 1.7, .36)): lathe(M(x, 0, z), [(r * .84, 0), (r, r * .9), (r * .86, r * 1.9), (r * .7, r * 1.86), (0, r * 1.86)], 'wood', 14); [tube([(x + math.sin(i / 16 * tau) * r * q, r * h, z + math.cos(i / 16 * tau) * r * q) for i in range(16)], .035, 'iron', n=5, closed=True) for q, h in ((.93, .4), (.94, 1.45))]
# the spout of the lava fall
for s in (-1, 1): box(M(SP + s * 1.3, 3.3, WZ + .6), (.5, 2.9, .9), 'foot', .07, seg=2)
box(M(SP, 4.85, WZ + .6), (3.2, .5, 1), 'foot', .08, seg=2); box(M(SP, 1.95, WZ + .6), (3.2, .4, 1.1), 'foot', .08, seg=2)
row('z', -16.7, -4, 13, LAVA - .3, 6.8, 1, 'static', W=2.2, H=1.05)
for x, z, h, s in ((-9.8, 3.6, 1.5, 1.1), (-12.8, .8, 2.7, 1.3), (-6.6, 6.7, .8, .9), (3.6, 7.2, .7, 1), (11, 6.9, 1.1, 1.2)):
    y = 0
    while y < h + .3: box(M(x + R.uniform(-.09, .09), LAVA + y, z + R.uniform(-.09, .09), R.uniform(-.05, .05), R.uniform(-.2, .2)), (s, .52, s), 'brick' if R.random() < .5 else 'foot', .08, seg=2, wob=.04); y += .53
# the oven the pins roll out of: a stone dragon with its mouth open
MZ = (HZ - 4.15) / 2; S = lambda x, y, z, a, b, c, m_, rx=0, rz=0, w=0, sub=3: ball(M(x, y, z, rx, 0, rz, (a, b, c)), m_, sub=sub, wob=w)
box(M(GATE + 3.2, 2, -.1), (.3, 5, HZ + 5), 'throat', 0); lamp(GATE + 1.8, 1.8, MZ, '#ff6a20', 420, .8)
for s in (-1, 1):
    z = HZ + .1 if s > 0 else -4.2; box(M(GATE + 1.6, 1.6, z), (3, 4, .55), 'red2', .15, seg=2); S(GATE + .6, 3.2, z, 1, 1.3, .55, 'red', w=.1); S(GATE + .2, .5, z, .8, .6, .5, 'red', w=.1)
    lathe(M(GATE + 2.1, 5.6, MZ + s * 2.0, s * .45, 0, -.5), [(.5, 0), (.44, .6), (.3, 1.5), (.12, 2.3), (0, 2.7)], 'bone', 14, sharp=1.5); plate(M(GATE + 1.9, 4.4, MZ + s * 3.7, 0, s * .5 + (0 if s > 0 else 0)), [(-.6, -.8), (.9, -.5), (1.4, .9), (.5, .5), (.1, 1.5), (-.5, .7)], .16, 'red2', r=.04)
    S(GATE + .15, 5.2, MZ + s * 1.6, .5, .55, .62, 'bone'); S(GATE - .22, 5.2, MZ + s * 1.55, .2, .38, .3, 'flame', sub=2); S(GATE - .38, 5.2, MZ + s * 1.53, .07, .3, .08, 'black', sub=2); S(GATE + .3, 5.72, MZ + s * 1.65, .75, .2, .85, 'red2', rx=-s * .3); S(GATE - .85, 4.72, MZ + s * .8, .42, .34, .4, 'red'); S(GATE - 1.2, 4.74, MZ + s * .82, .12, .15, .15, 'black', sub=2)
S(GATE + 1.6, 4.75, MZ, 2.1, 1.2, HZ * .5 + 2.1, 'red', w=.04); S(GATE + .1, 4.35, MZ, 1.35, .62, 2.9, 'red', w=.04)
for i in range(8): lathe(M(GATE - .35 + abs(i - 3.5) * .09, 3.95, MZ - 2.5 + i * .72, math.pi), [(.24, 0), (.19, .3), (.08, .7 if i not in (1, 6) else 1), (0, .8 if i not in (1, 6) else 1.15)], 'bone', 10, sharp=1.5)
for i in range(5): lathe(M(GATE + .7 + i * .55, 5.85 - i * .05, MZ, 0, 0, -.5), [(.32, 0), (.2, .5), (0, 1)], 'brass', 8, sharp=1.5)
# ---------------------------------------------------------------- light: fire from below and from the lanterns, a cool haze above so shapes stay readable
sky('#7d8cff', '#5a4a86', .62); sun((-3, 17, 9), '#ffe2c0', 1.5, .25)
bpy.ops.mesh.primitive_plane_add(size=1, location=(-2, -8, LAVA)); lv = bpy.context.object; lv.scale = (44, 28, 1); mat('lava', '#ff6a14', '#ff3a08', glow=2.4); lv.data.materials.append(MATS['lava'])
wall, floor, st = join('wall'), join('floor'), join('static'); res = {}; EXP = 1.15
if ONLY == 'view': kit.look((2.5 - 12.9 * .24, .15 + 12.9 * .62, 12.9 * .78), (2.5, .15, 0), 46, OUT + '/view', exp=EXP); sys.exit()
FL = (EDGE - .1, XR, -4.1, HZ + .05)
if ONLY in ('', 'walls'):
    res['wall'] = store(film(kit.camera(WX[0], WX[1], WY[0], WY[1], int(2048 * Q), int(64 * Q), [st, floor, lv], OUT + '/wall.exr', front=30), EXP), q=84); res['floor'] = store(film(kit.camera(*FL, int(2048 * Q), int(72 * Q), [st, wall, lv], OUT + '/floor.exr'), EXP), q=85)
    a = card('wall', [(WX[0], WY[1], WZ + .34), (WX[1], WY[1], WZ + .34), (WX[1], WY[0], WZ + .34), (WX[0], WY[0], WZ + .34)], [(0, 1), (1, 1), (1, 0), (0, 0)]); b = card('floor', [(FL[0], 0, FL[3]), (FL[1], 0, FL[3]), (FL[1], 0, FL[2]), (FL[0], 0, FL[2])], [(0, 1), (1, 1), (1, 0), (0, 0)]); export([a, b], OUT + '/sheets.glb'); json.dump(res, open(OUT + '/walls.json', 'w'))
if ONLY in ('', 'props'):
    kit.VIEW[:] = [Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e))) for a in (-1.57, -1, -.5, 0, .5) for e in (.2, .6, 1.1)]; cull(st, LAVA)
    px = bake([st], int(2048 * Q), int(110 * Q));  np.save(OUT + '/props.npy', px); res['props'] = store(film(tidy(px), EXP), q=86); export([st], OUT + '/props.glb'); json.dump(res, open(OUT + '/props.json', 'w'))
