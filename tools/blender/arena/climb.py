"""ZERA! CLIMB: the floors of the ten places and the things on them.   python tools/blender/arena/climb.py out_dir [quality 0..1] [0..9|items]
The tower is a flat page, so these are finished photographs from the front, a little from above. Every floor comes twice: in the light of its
place, and only what its own lamps light (l), which the game adds on the beat. One unit is 30 steps of the game; y = 0 is where the feet stand."""
import sys, os, json, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit; from kit import *
OUT = sys.argv[1]; Q = float(sys.argv[2]) if len(sys.argv) > 2 else 1; ONLY = sys.argv[3] if len(sys.argv) > 3 else ''; os.makedirs(OUT, exist_ok=True); tau = math.tau; JS = {}; P = .4; D = 1.15; LIGHTS = []
def new(seed=5):
    global sc
    sc = kit.start(); R.seed(seed); LIGHTS.clear()
    mat('wood', '#c98548', '#8a5428', 'wood'); mat('wood2', '#b06d36', '#74421e', 'wood'); mat('beam', '#7a4526', '#472614', 'wood'); mat('steel', '#8f93ab', '#666a86', rough=.35, spec=.7); mat('dsteel', '#4a4a68', '#34344e', rough=.4, spec=.6); mat('black', '#25203a', '#1b172c', rough=.25, spec=.8); mat('ink', '#15101f')
    mat('gold', '#ffc23e', '#e08f1c', rough=.25, spec=.8); mat('copper', '#ee8248', '#b8552c', rough=.35, spec=.6); mat('red', '#d8322e', '#a81f28', rough=.4, spec=.4); mat('velvet', '#c4203c', '#7f1030', 'cloth'); mat('white', '#fff6ea', rough=.4, spec=.4); mat('teal', '#12a79c', '#0b7a78', rough=.3, spec=.6); mat('purple', '#7d46dc', rough=.35, spec=.5); mat('pink', '#ff6fb8', rough=.35, spec=.5); mat('yellow', '#ffcf3a', rough=.35, spec=.5); mat('green', '#4fae44', rough=.45); mat('blue', '#3f8df0', rough=.35, spec=.5); mat('orange', '#ff8a2c', rough=.35, spec=.5)
    mat('concrete', '#9a9cb8', '#73758f', 'stone'); mat('brick', '#b0604e', '#7c3f3a', 'stone'); mat('brick2', '#97503f', '#69352f', 'stone'); mat('mortar', '#4b3a4a', '#3c2f3e', 'stone'); mat('coral', '#ff7a7e', '#e24f6c', 'stone', scale=1.4); mat('coral2', '#c868d8', '#9a42b4', 'stone', scale=2); mat('sand', '#ffe0ae', '#f0bd80', 'stone', scale=2); mat('shell', '#ffe9dc', '#ffc4b4', rough=.35, spec=.5)
    mat('choc', '#8a4a2a', '#623019', rough=.45, spec=.4); mat('cream', '#fff0d8', '#ffe0bc', rough=.35, spec=.5, sub=.3); mat('berry', '#ff8fc0', '#ff6aa8', rough=.3, spec=.5, sub=.2); mat('crystal', '#8fe4ff', '#5aa8ff', rough=.12, spec=1, sub=.3); mat('crystal2', '#d9a8ff', '#a06cff', rough=.12, spec=1, sub=.3); mat('iceb', '#a8e2ff', '#63b6f4', 'ice', rough=.15, spec=.9); mat('snow', '#ffffff', '#e4eeff', 'snow', rough=.6)
def neon(name, col, s=5): mat(name, col, col, glow=.6 + s * .24); LIGHTS.append(name); return name
B = lambda m, x, y, z, a, b, c, mt, sub=3, **k: ball(m @ M(x, y, z, s=(a, b, c), **k), mt, 'static', sub)
def ring(m, r, t, mt, n=30, k=8): tube([m @ Vector((math.sin(i / n * tau) * r, 0, math.cos(i / n * tau) * r)) for i in range(n)], t, mt, 'static', k, closed=True)
FR = M(rx=tau / 4)          # turns a lathe towards the camera
F = D / 2                   # the front edge
def bulb(x, y, z, mt, r=.055): lathe(M(x, y + r * .6, z), [(r * .6, 0), (r * .6, r * .8)], 'dsteel', 8); B(M(), x, y, z, r, r * 1.2, r, mt, 2)
def swag(x0, x1, y, dy, z, r, mt, n=12): pts = [(x0 + (x1 - x0) * t, y - dy * 4 * t * (1 - t), z) for t in np.linspace(0, 1, n)]; tube(pts, r, mt, n=6); return pts
def speaker(x, y, z, r, glow): lathe(M(x, y, z) @ FR, [(r, -.02), (r, .05), (r * .86, .07), (r * .8, .02), (r * .4, -.05), (0, -.05)], 'dsteel', 30); lathe(M(x, y, z + .005) @ FR, [(r * .36, -.03), (r * .3, .05), (0, .09)], 'black', 20); ring(M(x, y, z + .065) @ FR, r * .93, r * .09, glow)
# ---------------------------------------------------------------- the ten floors; w = width
def festival(w):
    L = neon('l1', '#ffc65a', 6); n = round(w / .5)
    for i in range(n): a = -w / 2 + (i + .5) * w / n; box(M(a, -.07 + R.uniform(-.012, .012), 0), (w / n - .025, .14, D + R.uniform(0, .05)), ('wood', 'wood2')[i % 2], .03, seg=2)
    box(M(0, -.24, F - .12), (w - .1, .2, .14), 'beam', .03, seg=2)
    for s in (-1, 1):
        m = M(s * (w / 2 - .32), -.36, .12); box(m, (.6, .44, .8), 'wood2', .02, seg=2); [box(m @ M(0, q * .18, .41), (.64, .09, .05), 'wood', .02) for q in (-1, 1)]; [box(m @ M(q * .28, 0, .41), (.09, .44, .06), 'wood', .02) for q in (-1, 1)]; box(m @ M(0, 0, .4, 0, 0, .62), (.7, .08, .04), 'wood', .015); bulb(s * (w / 2 - .06), .02, F + .02, L, .06)
    k = max(1, round((w - 1.3) / 1.4)); u = (w - 1.3) / k
    for i in range(k):
        q = swag(-w / 2 + .65 + i * u, -w / 2 + .65 + (i + 1) * u, -.27, .2, F + .05, .015, 'ink', 8); [bulb(x, y - .06, z, L) for x, y, z in q[1:-1:2]]
        for j, (x, y, z) in enumerate(q[2:-1:2]): plate(M(x, y - .04, z - .02), [(-.09, 0), (.09, 0), (0, -.2)], .03, ('red', 'teal', 'yellow', 'pink')[(i * 3 + j) % 4], r=.005)
def club(w):
    L = neon('l1', '#ff4fd8', 5); C = neon('l2', '#4fe8ff', 5); box(M(0, -.09, 0), (w, .16, D), 'black', .05, seg=3); box(M(0, -.36, -.04), (w - .16, .4, D - .12), 'dsteel', .05, seg=2)
    box(M(0, -.02, F - .005), (w - .12, .05, .05), L, .02, seg=2); [box(M(s * (w / 2 - .005), -.02, 0), (.05, .05, D - .12), L, .02, seg=2) for s in (-1, 1)]; n = round(w / .62)
    for i in range(n): a = -w / 2 + (i + .5) * w / n; box(M(a, -.003, 0), (w / n - .08, .02, D - .22), 'purple' if i % 2 else 'black', .008)
    for s in (-1, 1): speaker(s * (w / 2 - .38), -.36, F - .08, .18, C if w < 4 else L); w > 4 and speaker(s * (w / 2 - .85), -.36, F - .08, .18, C)
    k = round((w - (1.4 if w < 4 else 2.5)) / .13)
    for i in range(k): h = .06 + .27 * abs(math.sin(i * 1.7) * math.cos(i * .6)); box(M((i - (k - 1) / 2) * .13, -.52 + h / 2, F - .08), (.08, h, .05), L if h > .2 else C, .01)
def roof(w):
    L = neon('l1', '#ff4a3a', 7); C = neon('l2', '#ffd47a', 3); box(M(0, -.08, 0), (w, .16, D), 'concrete', .04, seg=2, wob=.006); box(M(0, -.4, -.08), (w - .14, .5, D - .2), 'mortar', 0)
    for r in range(3):
        n = round((w - .16) / .36); u = (w - .16) / n
        for i in range(n + r % 2): a = -w / 2 + .08 + (i + .5 - (r % 2) * .5) * u; a = max(-w / 2 + .16, min(w / 2 - .16, a)); box(M(a, -.24 - r * .16, F - .2 + R.uniform(0, .02)), (u - .03, .13, .1), 'brick' if R.random() < .6 else 'brick2', .02)
    for s in (-1, 1): box(M(s * (w / 2 - .1), -.36, F - .13), (.18, .5, .16), 'concrete', .03, seg=2); lathe(M(s * (w / 2 - .14), 0, -.35), [(.08, 0), (.08, .05), (.06, .07)], 'dsteel', 12); B(M(), s * (w / 2 - .14), .1, -.35, .06, .08, .06, L, 2)
    m = M(-w * .24, .0, -.42); box(m @ M(0, .11, 0), (.5, .22, .26), 'steel', .03, seg=2); [box(m @ M(0, .06 + i * .05, .132), (.4, .02, .02), 'dsteel', 0) for i in range(3)]
    for x in ((0,) if w < 4 else (-w * .2, w * .2)): box(M(x, -.4, F - .13), (.34, .26, .04), C, .01); [box(M(x + q * .1, -.4, F - .1), (.03, .3, .03), 'dsteel', .005) for q in (-1, 0, 1)]
    tube([(w * .32, -.6, F - .06), (w * .32, -.3, F - .06), (w * .32, -.2, F - .1)], .05, 'copper', n=10); tube([(w * .36, 0, -.4), (w * .36, .3, -.4)], .02, 'steel', n=6); [tube([(w * .36 - q, .3 - i * .08, -.4), (w * .36 + q, .3 - i * .08, -.4)], .012, 'steel', n=5) for i, q in enumerate((.1, .15, .1))]
def vinyl(w):
    L = neon('l1', '#ff5ad0', 5); C = neon('l2', '#8a7bff', 5); box(M(0, -.12, 0), (w, .24, D), 'steel', .1, seg=4); box(M(0, -.38, -.04), (w - .3, .34, D - .2), 'black', .08, seg=3); box(M(0, -.235, F - .02), (w - .24, .035, .06), L, .01); k = max(2, round(w / 1.35)); u = (w - .2) / k
    for i in range(k):
        x = (i - (k - 1) / 2) * u; lathe(M(x, 0, 0, s=(1.12, 1, 1)), [(.49, 0), (.49, .03), (.47, .04), (.16, .036)], 'ink', 48, cap=False); [ring(M(x, .036, 0, s=(1.12, 1, 1)), r, .006, 'dsteel', 40, 5) for r in (.44, .38, .32, .26, .21)]; lathe(M(x, .0, 0, s=(1.12, 1, 1)), [(.17, .036), (.17, .045), (.03, .045), (.03, .08), (0, .09)], ('pink', 'teal', 'yellow', 'orange', 'purple')[i % 5], 30, cap=False)
        tube([(x + u * .43, .04, -.38), (x + u * .43, .07, -.02), (x + u * .22, .06, .16)], .022, 'steel', n=7); B(M(), x + u * .43, .05, -.38, .06, .05, .06, 'steel', 2)
    n = round((w - .9) / .2); [lathe(M((i - (n - 1) / 2) * .2, -.38, F - .13) @ FR, [(.055, 0), (.05, .06), (0, .06)], C if i % 3 == 1 else 'steel', 14) for i in range(n)]; [speaker(s * (w / 2 - .32), -.38, F - .12, .14, L) for s in (-1, 1)]
def drums(w):
    L = neon('l1', '#58ffe0', 5); k = max(2, round(w / 1.55)); u = w / k
    for i in range(k):
        m = M((i - (k - 1) / 2) * u, 0, 0, s=(u * .985 / 1.2, 1, 1)); lathe(m, [(.55, -.62), (.6, -.58), (.6, -.04)], 'teal' if i % 2 == 0 else 'purple', 44); lathe(m, [(.54, -.03), (.54, 0), (0, .004)], 'white', 44, cap=False); ring(m @ M(0, -.02, 0), .575, .045, 'gold', 40); ring(m @ M(0, -.58, 0), .575, .045, 'gold', 40); ring(m @ M(0, -.3, 0), .6, .022, L, 40)
        for j in range(8): a = (j - 3.5) / 8 * math.pi; tube([m @ Vector((math.sin(a) * .63, y, math.cos(a) * .63)) for y in (-.54, -.06)], .018, 'steel', n=6); lathe(m @ M(math.sin(a) * .62, -.3, math.cos(a) * .62), [(.035, -.07), (.045, 0), (.035, .07)], 'gold', 10)
        plate(m @ M(0, -.3, .605), star(.17, .08), .05, 'yellow', r=.01)
    for i in range(k - 1): x = (i + 1 - k / 2) * u; tube([(x - .32, -.12, .5), (x + .34, -.5, .52)], .035, 'wood', n=8); tube([(x + .32, -.12, .54), (x - .34, -.5, .56)], .035, 'wood', n=8); B(M(), x - .34, -.1, .5, .06, .05, .05, 'wood', 2); B(M(), x + .34, -.1, .54, .06, .05, .05, 'wood', 2)
def stage(w):
    L = neon('l1', '#ffdc7a', 6); box(M(0, -.09, 0), (w, .18, D), 'gold', .06, seg=4); box(M(0, -.005, 0), (w - .22, .03, D - .2), 'velvet', .01); box(M(0, -.4, -.12), (w - .2, .44, D - .3), 'velvet', 0); n = round((w - .3) / .3); [bulb(-w / 2 + .15 + (i + .5) * (w - .3) / n, -.1, F + .02, L, .05) for i in range(n)]
    k = max(2, round(w / 1.1)); u = (w - .3) / k
    for i in range(k):
        x0 = -w / 2 + .15 + i * u
        for j in range(5): swag(x0 + .02, x0 + u - .02, -.2 - j * .012, .1 + j * .085, F - .08 + .035 * math.sin(j * 1.4), .05, 'velvet', 14)
        swag(x0 + .02, x0 + u - .02, -.25, .53, F - .04, .025, 'gold', 14)
    for i in range(k + 1): x = -w / 2 + .15 + i * u; tube([(x, -.2, F - .02), (x, -.46, F - .02)], .03, 'gold', n=8); lathe(M(x, -.6, F - .02), [(.07, 0), (.05, .1), (.03, .16)], 'gold', 12)
    plate(M(0, -.2, F + .07), star(.27, .125), .08, 'gold', r=.02); [box(M(s * (w / 2 - .07), -.36, F - .1), (.13, .56, .16), 'gold', .04, seg=3) for s in (-1, 1)]
def aurora(w):
    L = neon('l1', '#7af0ff', 4); K = neon('l2', '#d59cff', 4); box(M(0, -.07, 0), (w - .1, .1, D - .1), 'crystal', .03, seg=2); n = round(w / .7)
    for i in range(n): a = -w / 2 + (i + .5) * w / n; plate(M(a, -.018, 0, -tau / 4), [(-w / n * .46, 0), (0, .46), (w / n * .46, 0), (0, -.46)], .03, 'crystal2' if i % 2 else 'crystal', r=.01)
    for z in (-1, 1): box(M(0, -.06, z * (F - .03)), (w, .15, .08), 'gold', .035, seg=3)
    for s in (-1, 1): box(M(s * (w / 2 - .03), -.06, 0), (.08, .15, D), 'gold', .035, seg=3); lathe(M(s * (w / 2 - .06), -.02, F - .05), [(.13, -.13), (.15, 0), (.12, .06), (0, .1)], 'gold', 16); B(M(), s * (w / 2 - .06), .09, F - .05, .075, .11, .075, L, 1)
    k = round(w / .26)
    for i in range(k): a = -w / 2 + .15 + (i + .5) * (w - .3) / k; h = (.2 + .42 * math.cos((a / w) * math.pi)) * R.uniform(.7, 1.1); lathe(M(a, -.12, R.uniform(-.1, .36), rz=R.uniform(-.1, .1)), [(0, -h), (.05, -h * .72), (.085, -h * .25), (.07, 0)], (L if i % 4 == 1 else 'crystal') if i % 2 else (K if i % 4 == 2 else 'crystal2'), 6, sharp=.2)
    plate(M(0, -.1, F + .02), [(-.2, 0), (0, .17), (.2, 0), (0, -.17)], .08, 'gold', r=.02); B(M(), 0, -.1, F + .07, .09, .08, .05, K, 2)
def reef(w):
    L = neon('l1', '#fff0a0', 2.4); n = round(w / .42)
    for i in range(n):
        for z in (-.3, .2): a = -w / 2 + .22 + (i + .5) * (w - .44) / n; h = .3 * (1 - (abs(a) / w * 1.7) ** 3); ball(M(a, -.34 - h * .5 * R.uniform(.6, 1), z, s=(.34, .24 + h * .5, .36)), 'coral', 'static', 3, .16)
    q = box(M(0, -.08, 0), (w - .06, .2, D - .04), 'sand', .1, seg=4)
    for s in (-1, 1):
        for i, (x, z, h) in enumerate(((.1, -.3, .5), (.26, -.38, .34), (.04, .12, .28))): x = s * (w / 2 - x); [tube([(x, -.1, z), (x + s * .02 + d * .4, h * .55, z), (x + d, h * R.uniform(.85, 1.1), z)], .055, 'coral2' if i % 2 else 'coral', n=8, taper=lambda t: 1.1 - .35 * t) for d in (-.14, 0, .13)]
    X = [x * w for x in ((-.3, .05, .33) if w < 6 else (-.4, -.22, -.02, .2, .38))]
    for i, x in enumerate(X):
        if i % 2 == 0: plate(M(x, -.36, F - .03 + .06, -.1, 0, .3), star(.23, .115), .1, 'orange', r=.035); [B(M(), x + math.sin(a) * .07, -.36 + math.cos(a) * .07, F + .09, .017, .017, .012, 'yellow', 1) for a in [j / 5 * tau for j in range(5)]]
        else:
            m = M(x, -.45, F, -.2); [tube([m @ Vector((0, 0, 0)), m @ Vector((math.sin(a) * .13, math.cos(a) * .13, .05)), m @ Vector((math.sin(a) * .24, math.cos(a) * .24, 0))], .045, 'shell', n=8, taper=lambda t: .4 + .8 * t) for a in np.linspace(-1.1, 1.1, 7)]
        B(M(), x + .33, -.3, F + .0, .055, .055, .055, L, 2)
def cake(w):
    n = round(w / .5); box(M(0, -.36, 0), (w - .08, .5, D - .1), 'choc', .12, seg=4); box(M(0, -.36, 0), (w - .05, .09, D - .07), 'berry', .04, seg=3); box(M(0, -.07, 0), (w, .16, D), 'cream', .08, seg=5); k = round(w / .24)
    for i in range(k): a = -w / 2 + .1 + (i + .5) * (w - .2) / k; h = .1 + .26 * abs(math.sin(i * 2.1 + .6)); r = .105; tube([(a, -.06, F - .06), (a, -.1, F - .0), (a, -.1 - h, F - .0)], r, 'cream', n=12, taper=lambda t: 1 if t < .9 else .96); B(M(), a, -.1 - h, F - .0, r * 1.08, r * 1.2, r * 1.05, 'cream')
    C = ('red', 'yellow', 'teal', 'purple', 'blue', 'orange', 'pink')
    for i in range(round(w * 7)): m = M(R.uniform(-w / 2 + .12, w / 2 - .12), .015, R.uniform(-F + .1, F - .1), 0, R.uniform(0, 3)); tube([m @ Vector((-.05, 0, 0)), m @ Vector((.05, 0, 0))], .021, C[i % 7], n=6)
    for s in ((-1, 1) if w > 4 else (1,)):
        x = s * (w / 2 - .3); lathe(M(x, .0, -.36), [(.17, 0), (.2, .05), (.12, .13), (.15, .16), (.07, .26), (0, .32)], 'berry', 20, f=lambda a, y: 1 + .1 * math.sin(a * 7)); B(M(), x, .34, -.36, .085, .085, .085, 'red')
def hull(w):
    L = neon('l1', '#4fe6ff', 6); O = neon('l2', '#ff9a3a', 7); box(M(0, -.13, 0), (w, .26, D), 'steel', .1, seg=4); n = max(2, round(w / 1.25)); u = (w - .24) / n
    for i in range(n): x = -w / 2 + .12 + (i + .5) * u; box(M(x, 0, 0), (u - .06, .04, D - .24), 'steel' if i % 2 else 'dsteel', .02, seg=2); box(M(x, .022, 0), (u * .5, .012, .09), L, .004); [lathe(M(x + a * (u / 2 - .1), .02, b * (F - .22)), [(.028, 0), (.02, .015), (0, .016)], 'dsteel', 8) for a in (-1, 1) for b in (-1, 1)]; box(M(x, -.13, F), (u * .62, .07, .03), L, .01)
    box(M(0, -.4, -.04), (w - .5, .32, D - .3), 'dsteel', .08, seg=3)
    for s in (-1, 1): [box(M(s * (w / 2 - .2 - i * .14), -.21, F - .02, 0, 0, .5), (.06, .13, .05), 'yellow' if i % 2 == 0 else 'ink', .005) for i in range(4)]; x = s * (w / 2 - .5); lathe(M(x, -.76, .1), [(.2, 0), (.22, .05), (.12, .24), (.12, .3)], 'copper', 24, cap=False); lathe(M(x, -.77, .1), [(.17, 0), (.1, .06), (0, .06)], O, 20)
    [lathe(M(x, -.4, F - .2) @ FR, [(.09, 0), (.09, .05), (.06, .06), (.05, .02), (0, .02)], 'copper', 18) for x in ((0,) if w < 4 else (-w * .15, 0, w * .15))]
KIND = [festival, club, roof, vinyl, drums, stage, aurora, reef, cake, hull]
KEY = ['#ffd9a0', '#ffc0f0', '#c4d4ff', '#ffc4ee', '#c4fff0', '#ffe2a8', '#e4d8ff', '#d4f4ff', '#ffe4d8', '#dce6ff']; RIMC = ['#ff9a50', '#ff3fd0', '#5a8cff', '#b45aff', '#2fe6c0', '#ffb030', '#9a6cff', '#40c4ff', '#ff7ac0', '#5a7cff']
# ---------------------------------------------------------------- photographs
def verts():
    for o in sc.objects:
        if o.type == 'MESH' and not o.hide_render: a = np.empty(len(o.data.vertices) * 3, 'f'); o.data.vertices.foreach_get('co', a); a = a.reshape(-1, 3); yield np.stack([a[:, 0], a[:, 2] * math.cos(P) + a[:, 1] * math.sin(P)], 1)
def snap(x0, x1, v0, v1, px, name, samples):
    """the front, a little from above; x and v are the edges of the picture"""
    c = bpy.data.cameras.new('c'); c.type = 'ORTHO'; w, h = x1 - x0, v1 - v0; c.ortho_scale = max(w, h); o = bpy.data.objects.new('c', c); n = Vector((0, -math.cos(P), math.sin(P))); up = Vector((0, math.sin(P), math.cos(P))); o.location = Vector(((x0 + x1) / 2, 0, 0)) + up * (v0 + v1) / 2 + n * 30; o.rotation_euler = (tau / 4 - P, 0, 0); sc.collection.objects.link(o); sc.camera = o
    sc.render.resolution_x = round(px); sc.render.resolution_y = max(8, round(px * h / w)); sc.render.film_transparent = True; sc.cycles.samples = samples; sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = .03; sc.cycles.use_denoising = True; sc.render.image_settings.file_format = 'OPEN_EXR'; sc.render.filepath = f'{OUT}/{name}.exr'; bpy.ops.render.render(write_still=True); i = bpy.data.images.load(f'{OUT}/{name}.exr'); a = kit._px(i).copy(); bpy.data.images.remove(i); os.remove(f'{OUT}/{name}.exr'); return a
def picture(a, exp=1.0): al = np.clip(a[..., 3:4], 0, 1); return np.concatenate([film(a[..., :3] / np.maximum(al, 1e-3), exp, 1.12), (al * 255 + .5).astype('u1')], -1)
def glowing(a):
    """light only, to be added: with a soft halo, brightness goes into the cover"""
    from scipy import ndimage as nd
    b = np.minimum(a[..., :3], 2.5); b = b * .8 + nd.gaussian_filter(b, (3, 3, 0)) * .7 + nd.gaussian_filter(b, (9, 9, 0)) * .7; f = film(b, 1, 1.1).astype('f'); h, w = f.shape[:2]; f *= np.clip(np.minimum.outer(np.minimum(np.arange(h), np.arange(h)[::-1]), np.full(w, 1e9)) / 9, 0, 1)[..., None] * np.clip(np.minimum(np.arange(w), np.arange(w)[::-1]) / 9, 0, 1)[None, :, None]; m = f.max(-1, keepdims=True); return np.concatenate([f / np.maximum(m, 1) * 255, m], -1).astype('u1')
def daylight(key, rim): sky('#dfe4ff', '#8a78a8', .85); sun((-5, 9, 8), key, 2.5, .2); sun((5, 5, -9), rim, 2.2, .3); lamp(0, -2.4, 3.4, rim, 60, 1)
def floors(k):
    for j, (w, px) in enumerate(((3, 300), (5, 520), (8.1, 680))):
        new(5 + k * 3 + j); KIND[k](w); V = np.concatenate(list(verts())); x = w / 2 + .135; v0, v1 = V[:, 1].min() - .05, V[:, 1].max() + .04; v0, v1, x_ = float(v0), float(v1), x + .3; daylight(KEY[k], RIMC[k]); name = f'f{k}_{j}'
        a = picture(snap(-x, x, v0, v1, px * Q, name, int(24 + 100 * Q))); Image.fromarray(a).save(f'{OUT}/{name}.png'); e = {'r': round((v1 - v0) / (2 * x), 4), 'sf': round((v1 + .12) / (v1 - v0), 4), 'k': 1}
        if Q == 1: e['src'] = store(a, q=86)
        if LIGHTS:
            for o in [o for o in sc.objects if o.type == 'LIGHT']: bpy.data.objects.remove(o)
            sky('#000000', '#000000', 0); a = glowing(snap(-x_, x_, v0 - .3, v1 + .3, px * Q * .5 * x_ / x, name + 'l', int(24 + 100 * Q))); Image.fromarray(a).save(f'{OUT}/{name}l.png')
            if Q == 1: e['l'] = store(a, q=80)
        JS[name] = e
# ---------------------------------------------------------------- the special floors and what lies on the way
def cloud(w=4.5):
    for a, r, z in ((-.78, .34, 0), (-.5, .46, .1), (-.2, .54, .05), (.12, .5, .12), (.42, .5, .02), (.74, .36, .06), (-.62, .3, .34), (-.34, .34, .38), (.0, .36, .4), (.3, .33, .4), (.58, .32, .34)): B(M(), a * w / 2, -.1 - r * .9, z, r * 1.15, r, r, 'snow', 4)
    for a in np.linspace(-.8, .8, 6): B(M(), a * w / 2, -.17, R.uniform(-.1, .1), .5, .19, .5, 'snow', 4)
def ice(w=4.5):
    box(M(0, -.09, 0), (w, .18, D), 'iceb', .07, seg=3); k = 13
    for i in range(k): a = (i + .5) / k * 2 - 1; h = (.24 + .5 * (1 - a * a)) * R.uniform(.55, 1.1); lathe(M(a * (w / 2 - .16), -.14, R.uniform(.0, .4)), [(0, -h), (.05, -h * .7), (.13, -h * .2), (.17, 0)], 'iceb' if i % 3 else 'crystal', 8, sharp=.4)
    for i in range(12): a = (i + .5) / 12 * 2 - 1; B(M(), a * (w / 2 - .2), -.02, F - .1, .22, .1, .14, 'snow'); B(M(), a * (w / 2 - .2) + .1, .0, -F + .14, .22, .07, .16, 'snow')
def crumble(f, w=4.5):
    R.seed(3); n = 8
    for i in range(n):
        g = (0, .02, .1)[f]; m = M((i - (n - 1) / 2) * (w / n + g), -.17 - (R.uniform(0, .5) if f == 2 else R.uniform(0, .05) * f), R.uniform(-.04, .04), 0, 0, R.uniform(-1, 1) * (0, .05, .5)[f]); box(m, (w / n - .02, .34, D), 'concrete' if i % 2 else 'sand', .07, seg=3, wob=.012)
        if f: tube([m @ Vector((x, y, F + .012)) for x, y in ((-.1, .17), (.02, .05), (-.06, -.04), (.07, -.17))], .018, 'ink', n=5); tube([m @ Vector((x, .172, z)) for x, z in ((-.1, F), (.05, .2), (-.08, -.1), (.1, -.5))], .016, 'ink', n=5)
        else: [B(m, R.uniform(-.2, .2), .16, R.uniform(-.4, .4), .13, .03, .1, 'green') for _ in range(2)]
def jelly(c, w=4.5):
    mat('jl', ('#ff6cc4', '#62dd72', '#ffa93a', '#4eb0ff')[c], ('#ff4aa8', '#38bd58', '#ff8c1e', '#2f92f4')[c], rough=.12, spec=1, sub=.5); mat('jl2', ('#ffb6e4', '#c0ffb8', '#ffe0a0', '#c0e8ff')[c], rough=.1, spec=1, sub=.4); box(M(0, -.27, 0), (w, .54, D), 'jl', .2, seg=6); box(M(0, -.05, 0), (w - .3, .13, D - .3), 'jl2', .06, seg=4); [B(M(), R.uniform(-w / 2 + .3, w / 2 - .3), R.uniform(-.42, -.2), F - .02, r, r, .03, 'jl2', 2) for r in [R.uniform(.03, .07) for _ in range(14)]]
def belt(w=4.5):
    box(M(0, -.2, 0), (w - .3, .36, D - .1), 'ink', .16, seg=4); [box(M(0, -.2, z * (F - .02)), (w - .05, .46, .1), 'gold', .05, seg=3) for z in (-1, 1)]; k = 7
    for i in range(k): x = (i - (k - 1) / 2) * (w - .5) / (k - 1); lathe(M(x, -.2, F + .02) @ FR, [(.15, 0), (.15, .04), (.11, .07), (.05, .07), (.05, .1), (0, .1)], 'steel' if i % 2 else 'copper', 24)
    [lathe(M(s * (w / 2 - .12), -.2, 0) @ FR, [(.2, -F), (.2, F)], 'dsteel', 24) for s in (-1, 1)]
def coin(f):
    m = M(0, 0, 0, 0, f / 10 * tau / 2); lathe(m @ FR, [(0, -.07), (.8, -.07), (.84, -.13), (.96, -.13), (1, -.08), (1, .08), (.96, .13), (.84, .13), (.8, .07), (0, .07)], 'gold', 56)
    for q in (m, m @ M(ry=tau / 2)): B(q, -.22, -.36, .1, .2, .15, .07, 'copper', rz=.3); B(q, .3, -.24, .1, .2, .15, .07, 'copper', rz=.3); box(q @ M(-.05, .02, .1), (.09, .78, .09), 'copper', .02); box(q @ M(.47, .14, .1), (.09, .78, .09), 'copper', .02); box(q @ M(.21, .46, .1, 0, 0, .23), (.62, .2, .1), 'copper', .02)
def spring():
    lathe(M(0, 0, 0), [(.62, 0), (.66, .08), (.56, .18), (0, .18)], 'gold', 36); tube([(math.sin(i * .42) * .4, .2 + i * .0168, math.cos(i * .42) * .4) for i in range(62)], .075, 'purple', n=10); lathe(M(0, 1.24, 0), [(.56, 0), (.7, .06), (.74, .16), (.7, .27), (.5, .34), (0, .36)], 'red', 40); ring(M(0, 1.4, 0), .73, .045, 'white', 40); plate(M(0, 1.6, 0, -tau / 4), star(.36, .17), .05, 'yellow', r=.015)
def star_():
    plate(M(), star(1, .52), .3, 'yellow', r=.13); [B(M(), s * .2, .08, .17, .075, .13, .05, 'ink') for s in (-1, 1)]; [B(M(), s * .2 + .02, .13, .215, .025, .035, .02, 'white', 2) for s in (-1, 1)]; [B(M(), s * .38, -.09, .16, .09, .055, .03, 'pink') for s in (-1, 1)]; tube([(math.sin(a) * .12, -.05 - math.cos(a) * .1, .18) for a in np.linspace(-1.2, 1.2, 8)], .025, 'ink', n=7)
def chest(op):
    box(M(0, .42, 0), (1.7, .84, 1.15), 'wood2', .05, seg=2); [box(M(0, y, .58), (1.66, .025, .02), 'beam', 0) for y in (.28, .54)]
    for x in (-.72, 0, .72): box(M(x, .42, 0), (.18, .88, 1.21), 'gold', .03, seg=2)
    box(M(0, .8, 0), (1.76, .12, 1.21), 'gold', .03, seg=2); box(M(0, .06, 0), (1.76, .12, 1.21), 'gold', .03, seg=2); L = M(0, .87, -.58, -1.75 if op else 0) @ M(0, 0, .58)
    n = 9; pr = [(math.cos(a) * .575, math.sin(a) * .5) for a in np.linspace(0, math.pi, n)]
    for (x0, x1, g, mt) in ((-.84, .84, 1, 'wood2'), (-.81, -.63, 1.07, 'gold'), (-.09, .09, 1.07, 'gold'), (.63, .81, 1.07, 'gold')): plate(L @ M((x0 + x1) / 2, 0, 0, 0, tau / 4), [(z * g, y * g) for z, y in pr], x1 - x0, mt, r=.02)
    if op:
        neon('l1', '#ffe27a', 5); B(M(), 0, .84, 0, .72, .22, .46, 'l1')
        for i in range(26): lathe(M(R.uniform(-.68, .68), .94 + R.uniform(0, .16), R.uniform(-.4, .45), R.uniform(-.9, .9), R.uniform(0, 6)), [(.15, 0), (.15, .04), (0, .045)], 'gold', 18)
        [lathe(M(x, 1.05, z, .3, i), [(0, -.16), (.15, 0), (.1, .08), (0, .08)], c, 8, sharp=.2) for i, (x, z, c) in enumerate(((-.4, .3, 'pink'), (.1, .4, 'teal'), (.45, .25, 'purple')))]
    else: box(M(0, .82, .62), (.34, .4, .1), 'gold', .05, seg=3); B(M(), 0, .86, .68, .06, .06, .03, 'ink', 2); box(M(0, .77, .675), (.05, .13, .03), 'ink', .01)
def board():
    P_ = [(math.cos(a) * 1.25 * (1 if math.cos(a) > 0 else .96), math.sin(a) * .42) for a in np.linspace(0, tau, 40, endpoint=False)]; plate(M(0, 0, 0, -tau / 4), P_, .13, 'pink', r=.05); plate(M(0, .06, 0, -tau / 4), [(x * .84, y * .72) for x, y in P_], .06, 'orange', r=.02); plate(M(0, .1, 0, -tau / 4), star(.24, .11), .04, 'yellow', r=.01); neon('l1', '#6ffcff', 5)
    for s in (-1, 1): lathe(M(s * .72, -.3, .05), [(.2, 0), (.24, .06), (.2, .26), (.12, .28)], 'dsteel', 24); lathe(M(s * .72, -.31, .05), [(.17, 0), (0, .05)], 'l1', 20); ring(M(s * .72, -.17, .05), .225, .03, 'l1', 24)
ITEMS = {'cloud': (cloud, 440), 'ice': (ice, 440), **{f'cr{i}': (lambda i=i: crumble(i), 440) for i in range(3)}, **{f'jl{i}': (lambda i=i: jelly(i), 360) for i in range(4)}, 'belt': (belt, 440), 'spring': (spring, 110), 'star': (star_, 150), 'ch0': (lambda: chest(0), 190), 'ch1': (lambda: chest(1), 190), 'board': (board, 260)}
def items():
    global P
    for k, (f, px) in ITEMS.items():
        new(9); f(); V = np.concatenate(list(verts())); (x0, v0), (x1, v1) = V.min(0) - .04, V.max(0) + .04; x = float(max(-x0, x1)); v0, v1 = float(v0), float(v1); daylight('#ffeed8', '#a88cff'); a = picture(snap(-x, x, v0, v1, px * Q, k, int(24 + 100 * Q))); Image.fromarray(a).save(f'{OUT}/i_{k}.png'); JS[k] = {'r': round((v1 - v0) / (2 * x), 4), 'sf': round((v1 + (.12 if px in (440, 360) else 0)) / (v1 - v0), 4)}
        if Q == 1: JS[k]['src'] = store(a, q=86)
    P, was = .12, P; A = []
    for i in range(10): new(9); mat('gold', '#ffd445', '#ffbf2c', rough=.2, spec=.9); mat('copper', '#c65a12', '#a8460c', rough=.4); coin(i); sky('#fff4dc', '#ffc070', 1.15); sun((-4, 7, 9), '#fff2d0', 2.6, .2); sun((5, -3, 6), '#ffb060', .8, .3); A.append(picture(snap(-1.06, 1.06, -1.06, 1.06, 104 * max(Q, .5), 'c', int(24 + 100 * Q))))
    P = was; a = np.concatenate(A, 1); Image.fromarray(a).save(f'{OUT}/i_coin.png'); JS['coin'] = {'n': 10}
    if Q == 1: JS['coin']['src'] = store(a, q=88)
if __name__ == '__main__':
    for k in range(10):
        if ONLY in ('', str(k)): floors(k)
    if ONLY in ('', 'items'): items()
    json.dump(JS, open(f'{OUT}/climb_{ONLY or "all"}.json', 'w'))
