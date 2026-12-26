"""ZERA! LASER: the observatory among the stars.   python tools/blender/arena/laser.py out_dir [quality 0..1] [view|deck|props]"""
import sys, os, json, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit; from kit import *
OUT = sys.argv[1]; Q = float(sys.argv[2]) if len(sys.argv) > 2 else 1; ONLY = sys.argv[3] if len(sys.argv) > 3 else ''; os.makedirs(OUT, exist_ok=True); sc = start(); tau = math.tau
HX, HZ = 9.2, 8; GUN = [(-5.3, -5.1), (5.3, -5.1), (-5.6, 4.1), (5.6, 4.1)]
mat('plate', '#2d6b7c', '#1d4456', 'stone', rough=.45, scale=.6); mat('plate2', '#275a72', '#1a3a50', 'stone', rough=.45, scale=.6); mat('plate3', '#357a86', '#22525f', 'stone', rough=.45, scale=.6); mat('navy', '#2c3a86', '#1c2456', 'stone', rough=.4, scale=.5); mat('gap', '#0c1520'); mat('steel', '#4b9aa0', '#2c626c', 'stone', rough=.4); mat('dark', '#24404e', '#182a38', 'stone')
mat('brass', '#f2b84e', '#c07f2a', rough=.3, spec=.7); mat('gold', '#ffcf5c', '#eda832', rough=.28, spec=.7); mat('copper', '#e08a52', '#a8562e', rough=.35, spec=.6); mat('glowc', '#6ff0ff', glow=3.2); mat('glowg', '#ffd980', glow=2.6); mat('ivory', '#fff2d2'); mat('orange', '#ff9a4a', '#d8602a', 'stone'); mat('violet', '#a970e0', '#6a3fa8', 'stone')
def ring(r, y, t, m, g, n=72, k=6, x=0, z=0, a0=0, a1=tau): full = a1 - a0 >= tau; tube([(x + math.sin(a0 + i / n * (a1 - a0)) * r, y, z + math.cos(a0 + i / n * (a1 - a0)) * r) for i in range(n if full else n + 1)], t, m, g, k, closed=full)
star_ = lambda x, z, r, m, g='deck', y=.03, n=4, q=.28, a=0, h=.05: plate(M(x, y, z, -tau / 4, a), star(r, r * q, n), h, m, g, .012)
# ---------------------------------------------------------------- the deck, photographed from above: plates, brass bands, the orbits of the planets
def deck():
    g = 'deck'; box(M(0, -.3, 0), (HX * 2 + .3, .5, HZ * 2 + .3), 'gap', 0, g); nx, nz = 8, 7; w, d = HX * 2 / nx, HZ * 2 / nz
    for i in range(nx):
        for j in range(nz):
            x, z = -HX + (i + .5) * w, -HZ + (j + .5) * d; box(M(x, -.05 + R.uniform(-.008, .008), z), (w - .06, .1, d - .06), ('plate', 'plate2', 'plate3')[R.randrange(3)], .035, g, 2)
            for u in (-1, 1):
                for v in (-1, 1): ball(M(x + u * (w / 2 - .17), .0, z + v * (d / 2 - .17), s=(.055, .03, .055)), 'brass', g, 2)
    for m in (-1, 1):
        box(M(m * (HX - .16), .03, 0), (.32, .1, HZ * 2), 'brass', .03, g, 2); box(M(0, .03, m * (HZ - .16)), (HX * 2, .1, .32), 'brass', .03, g, 2); box(M(m * (HX - .42), .015, 0), (.07, .07, HZ * 2 - .8), 'copper', .02, g); box(M(0, .015, m * (HZ - .42)), (HX * 2 - .8, .07, .07), 'copper', .02, g)
        for i in range(9): ball(M(m * (HX - .16), .08, -HZ + .9 + i * (HZ * 2 - 1.8) / 8, s=(.09, .05, .09)), 'gold', g, 2); ball(M(-HX + .9 + i * (HX * 2 - 1.8) / 8, .08, m * (HZ - .16), s=(.09, .05, .09)), 'gold', g, 2)
    # orbits
    lathe(M(0, .0, 0), [(6.35, -.03), (6.35, .012), (6.05, .012), (6.05, -.03)], 'brass', 96, g, cap=False); [ring(r, .012, t, m, g, 96) for r, t, m in ((6.4, .035, 'gold'), (6.0, .035, 'gold'), (5.0, .03, 'brass'), (4.0, .03, 'brass'), (3.15, .03, 'brass'))]
    for i in range(48): a = i / 48 * tau; box(M(math.sin(a) * 6.2, .02, math.cos(a) * 6.2, 0, a), (.05, .03, .2 if i % 4 else .3), 'dark', 0, g)
    for a in range(4): b = a / 4 * tau; star_(math.sin(b) * 6.2, math.cos(b) * 6.2, .62, 'gold', a=b, q=.42, h=.08)
    for r, a, s, m in ((4.0, .7, .3, 'orange'), (5.0, 2.2, .42, 'violet'), (3.15, 3.6, .2, 'copper'), (5.0, 4.1, .24, 'steel'), (4.0, 5.3, .22, 'gold'), (3.15, 1.6, .16, 'violet'), (5.0, 5.75, .34, 'orange')):
        x, z = math.sin(a) * r, math.cos(a) * r; ball(M(x, .0, z, s=(s, s * .35, s)), m, g, 4); ring(s * 1.18, .015, .025, 'gold', g, 32, x=x, z=z)
        if s > .3: ring(s * 1.5, .06, .03, 'ivory', g, 32, x=x, z=z)
    for i in range(46):
        a, r = R.uniform(0, tau), R.uniform(2.8, 8.6); x, z = math.sin(a) * r, math.cos(a) * r * .87
        if all(math.hypot(x - gx, z - gz) > 2 for gx, gz in GUN): star_(x, z, R.uniform(.07, .2), 'glowg' if i % 3 else 'glowc', y=.01, a=R.uniform(0, 1), h=.02)
    for s in (-1, 1): ring(1.55, .015, .07, 'brass', g, 48, x=s * 7.4, z=-.4); ring(1.25, .012, .03, 'gold', g, 48, x=s * 7.4, z=-.4); star_(s * 7.4, -.4, .5, 'brass', q=.4, n=5, h=.04)
    for x, z in GUN:
        lathe(M(x, .0, z, 0, tau / 16), [(1.85, -.02), (1.85, .05), (1.72, .07), (1.7, .03), (0, .03)], 'brass', 8, g, sharp=.2); lathe(M(x, .034, z, 0, tau / 16), [(1.62, 0), (1.6, .015), (0, .015)], 'navy', 8, g, sharp=.2); ring(1.36, .05, .03, 'gold', g, 48, x=x, z=z)
        for i in range(24): a = i / 24 * tau; box(M(x + math.sin(a) * 1.2, .055, z + math.cos(a) * 1.2, 0, a), (.04, .02, .22 if i % 3 == 0 else .1), 'gold', 0, g)
        for i in range(8): a = i / 8 * tau; ball(M(x + math.sin(a) * 1.62, .06, z + math.cos(a) * 1.62, s=(.07, .05, .07)), 'glowc' if i % 2 else 'gold', g, 2)
# ---------------------------------------------------------------- the star compass in the middle: photographed alone, the game turns it
def compass():
    g = 'med'; X = 300; q = lambda x, y, z, *a: M(X + x, y, z, *a); lathe(q(0, 0, 0), [(2.45, -.05), (2.45, .06), (2.3, .1), (2.12, .1), (2.05, .04), (0, .04)], 'gold', 96, g); tube([(X + math.sin(i / 64 * tau) * 2.21, .1, math.cos(i / 64 * tau) * 2.21) for i in range(64)], .035, 'copper', g, 6, closed=True); lathe(q(0, .045, 0), [(2.02, 0), (0, .001)], 'navy', 72, g)
    for i in range(48): a = i / 48 * tau; box(q(math.sin(a) * 1.88, .06, math.cos(a) * 1.88, 0, a), (.03, .03, .16 if i % 4 == 0 else .08), 'gold', 0, g)
    for r in (1.7, 1.15): tube([(X + math.sin(i / 64 * tau) * r, .055, math.cos(i / 64 * tau) * r) for i in range(64)], .022, 'brass', g, 6, closed=True)
    for i in range(16): a = i / 16 * tau; l = (1.62, .8, 1.2, .8)[i % 4]; w = (.26, .1, .18, .1)[i % 4]; [plate(q(0, .07 + .01 * (i % 4 == 0), 0, -tau / 4, a), [(0, .2), (s * w, .42), (0, l)], .06, 'gold' if s > 0 else 'copper', g, 0) for s in (-1, 1)]
    lathe(q(0, .05, 0), [(.42, 0), (.42, .1), (.3, .18), (0, .24)], 'gold', 32, g); ball(q(0, .26, 0, 0, 0, 0, (.17, .1, .17)), 'glowc', g, 3)
    for i in range(16): a = (i + .5) / 16 * tau; r = 1.42; star__ = plate(q(math.sin(a) * r, .06, math.cos(a) * r, -tau / 4, a), star(.09, .03, 4), .02, 'glowg' if i % 2 else 'glowc', g, 0)
# ---------------------------------------------------------------- real things: hull, rails, feet of the telescopes
def rail(x0, z0, x1, z1):
    L = math.hypot(x1 - x0, z1 - z0); n = max(1, round(L / 1.1)); at = lambda u: (x0 + (x1 - x0) * u, z0 + (z1 - z0) * u)
    for i in range(n + 1): x, z = at(i / n); lathe(M(x, .06, z), [(.15, 0), (.15, .06), (.08, .1), (.055, .2), (.09, .5), (.055, .85), (.07, .98), (0, 1.0)], 'brass', 10); ball(M(x, 1.12, z, s=.12), 'glowc' if i in (0, n) else 'gold', sub=2)
    for y, r in ((1.0, .06), (.6, .04)): tube([(x0, y, z0), (x1, y, z1)], r, 'gold' if y > .8 else 'brass', n=7)
    a = -math.atan2(z1 - z0, x1 - x0); box(M((x0 + x1) / 2, .2, (z0 + z1) / 2, 0, a), (L, .24, .06), 'steel', .02)
def hull():
    box(M(0, -.6, 0), (HX * 2 + .1, 1.0, HZ * 2 + .1), 'steel', .05); box(M(0, -1.6, 0), (HX * 2 - 1.2, 1.1, HZ * 2 - 1.2), 'dark', .1)
    for m in (-1, 1):
        box(M(m * (HX + .1), -.06, 0), (.26, .36, HZ * 2 + .46), 'brass', .07, seg=2); box(M(0, -.06, m * (HZ + .1)), (HX * 2 + .46, .36, .26), 'brass', .07, seg=2)
        for i in range(11): u = -HX + .84 + i * (HX * 2 - 1.68) / 10; box(M(u, -.68, m * (HZ + .1)), (.34, .95, .34), 'copper', .06, seg=2); i < 10 and ball(M(u + .84, -.62, m * (HZ + .06), s=(.26, .2, .1)), 'glowc' if i % 2 else 'glowg', sub=2)
        for i in range(10): u = -HZ + .8 + i * (HZ * 2 - 1.6) / 9; box(M(m * (HX + .1), -.68, u), (.34, .95, .34), 'copper', .06, seg=2)
        tube([(-HX, -1.15, m * (HZ + .2)), (HX, -1.15, m * (HZ + .2))], .13, 'brass', n=8); rx, rz = HX - .08, HZ - .08; rail(m * rx, rz, m * 5.6, rz); rail(m * rx, rz, m * rx, 4.4); rail(m * rx, -rz, m * 6.4, -rz); rail(m * rx, -rz, m * rx, -5.7)
        for z in (-1, 1): lathe(M(m * 7.6, -4.2, z * 6.6), [(1.5, 0), (1.3, .3), (.8, 1.3), (.6, 1.7), (.75, 2.2), (0, 2.3)], 'copper', 18); lathe(M(m * 7.6, -4.15, z * 6.6), [(1.2, 0), (0, .3)], 'glowg', 14, cap=False); tube([(m * 5, -1.5, z * 5), (m * 4, -6, z * 4)], .5, 'dark', n=10)
    ball(M(0, -7.6, 0, s=(6.2, 4.3, 6.2)), 'steel', sub=4); [ring(6.25 * math.cos(b), -7.6 + 4.32 * math.sin(b), .16, 'brass', 'static', 48) for b in (-.3, .15, .6)]
    for x, z in GUN:
        for i in range(4): a = i / 4 * tau + tau / 8; c, s = math.cos(a), math.sin(a); box(M(x + c * .62, .2, z + s * .62, 0, -a, -.28), (.9, .15, .28), 'steel', .04, seg=2); box(M(x + c * 1.0, .07, z + s * 1.0, 0, -a), (.4, .13, .46), 'copper', .04, seg=2); ball(M(x + c * 1.02, .15, z + s * 1.02, s=(.08, .05, .08)), 'gold', sub=2)
        lathe(M(x, .04, z), [(.56, 0), (.52, .1), (.4, .3), (.42, .36), (.4, .4), (0, .4)], 'steel', 24); ring(.42, .4, .05, 'gold', 'static', 24, x=x, z=z)
deck(); compass(); R.seed(5); hull()
# ---------------------------------------------------------------- light: a white sun, violet from the left nebula, teal from the right one
sky('#8f86d8', '#3a2a66', .5); sun((-8, 22, -7), '#fff0da', 2.1, .08)
for p, c, w in (((-15, 4, 0), '#e070d8', 900), ((15, 4, 0), '#50e0d0', 800), ((0, 6, 3), '#ffd9a0', 520)): lamp(*p, c, w, 1.6)
for x, z in GUN: lamp(x, 1.7, z, '#8fe8ff', 16, .4)
for x in (-7, 0, 7): lamp(x, -1.5, HZ + 3, '#ffb060', 110, .6)
lamp(300, 6, 2, '#ffd9a0', 420, 1.2)
dk, md, st = join('deck'), join('med'), join('static'); EXP = 1.25; FB = (-HX, HX, -HZ, HZ); print('static', sum(len(p.vertices) - 2 for p in st.data.polygons))
if ONLY == 'view': md.location.x = -300; md.location.z = .02; kit.look((0, .87 * 20, .5 * 20), (0, 0, 0), 50, OUT + '/view', exp=EXP, samples=20); sys.exit()
if ONLY in ('', 'deck'):
    json.dump({'deck': store(film(kit.camera(*FB, int(1792 * Q), int(72 * Q), [st], OUT + '/deck.exr'), EXP), q=85), 'med': store(film(kit.camera(300 - 2.45, 300 + 2.45, -2.45, 2.45, int(512 * Q), 64, [], OUT + '/med.exr'), EXP), q=88)}, open(OUT + '/deck.json', 'w'))
    export([card('deck', [(FB[0], 0, FB[3]), (FB[1], 0, FB[3]), (FB[1], 0, FB[2]), (FB[0], 0, FB[2])], [(0, 1), (1, 1), (1, 0), (0, 0)])], OUT + '/sheet.glb')
if ONLY in ('', 'props'):
    kit.VIEW[:] = [Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e))) for a in (-.6, -.3, 0, .3, .6) for e in (.3, .8, 1.2)]; cull(st, -11)
    px = bake([st], int(2048 * Q), int(110 * Q));  np.save(OUT + '/props.npy', px); json.dump({'props': store(film(tidy(px), EXP), q=86)}, open(OUT + '/props.json', 'w')); export([st], OUT + '/props.glb')
