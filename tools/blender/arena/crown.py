"""ZERA! CROWN: the circus yard.   python tools/blender/arena/crown.py out_dir [quality 0..1] [view|fans|floor|props]
The solid things (BL) stand exactly where crown.html has them."""
import sys, os, json, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit; from kit import *
from PIL import ImageDraw
OUT = sys.argv[1]; Q = float(sys.argv[2]) if len(sys.argv) > 2 else 1; ONLY = sys.argv[3] if len(sys.argv) > 3 else ''; os.makedirs(OUT, exist_ok=True); sc = start(); tau = math.tau
RED, CR, GD, TL, PU, DK = 'red', 'cream', 'gold', 'teal', '#7a3fb0', 'dark'
mat('red', '#d8352a', '#a82226', 'cloth'); mat('cream', '#fff0d0', '#ecd6a8', 'cloth'); mat('gold', '#ffc23a', '#d98f1e', rough=.3, spec=.7); mat('teal', '#2fa3a0', '#1d7478', 'cloth'); mat('dark', '#2a2230'); mat('steel', '#8d8a94', '#5e5c68', rough=.4, spec=.6)
mat('paintred', '#cf3226', '#8f1d1e', 'wood'); mat('paintcream', '#f7e3b8', '#d2b27c', 'wood'); mat('paintteal', '#2f9a9c', '#1c686e', 'wood'); mat('wood', '#c98d52', '#87552c', 'wood'); mat('wood2', '#a26a3a', '#5e3a20', 'wood'); mat('tyre', '#39333c', '#241f28'); mat('corn', '#fff6dc', '#ffe39a'); mat('bulb', '#ffd27a', glow=5); mat('pink', '#ff9ab0'); mat('skin', '#ffbd90'); mat('lion', '#ffb347', '#ec9230'); mat('mane', '#b8501f', '#863214'); mat('ele', '#9a94b8', '#7d779e'); mat('fire', '#ff8a2a', glow=6)
F = lambda x, z, a, y=0: M(x, y, z, 0, -a)
def B(m, x, y, z, sx, sy, sz, c, r=.03, g='static', rx=0, ry=0, rz=0, **k): return box(m @ M(x, y, z, rx, ry, rz), (sx, sy, sz), c, r, g, **k)
def E(m, x, y, z, a, b, c, mt, g='static', rx=0, ry=0, rz=0, sub=3): return ball(m @ M(x, y, z, rx, ry, rz, (a, b, c)), mt, g, sub)
def T(m, pts, r, mt, g='static', n=8, **k): s = m.to_scale()[0]; return tube([m @ Vector(p) for p in pts], r * s, mt, g, n, **k)
def rnd(m, r, t, mt, y=0, g='static', n=24, k=6): T(m, [(math.sin(i / n * tau) * r, y, math.cos(i / n * tau) * r) for i in range(n)], t, mt, g, k, closed=True)
def smile(m, x, y, z, w, mt=DK, r=.03, up=1, g='static'): T(m, [(x + math.cos(a) * w, y + up * math.sin(a) * w * .7, z) for a in np.linspace(.25, math.pi - .25, 6)], r, mt, g, 5)
def wheel(m, x, y, z, r, s=1):
    w = m @ M(x, y, z, tau / 4 * s); lathe(w, [(r * .78, -.05), (r * .8, -.07), (r * .97, -.07), (r, -.04), (r, .04), (r * .97, .07), (r * .8, .07), (r * .78, .05)], GD, 24, cap=False); lathe(w, [(r * .8, -.02), (r * .8, .02), (0, .02)], 'paintred', 20)
    for i in range(6): B(w, 0, .035, 0, r * 1.6, .06, r * .13, 'paintcream', .01, ry=i * tau / 12) if i < 3 else 0
    lathe(w, [(r * .24, 0), (r * .22, .12), (r * .1, .16), (0, .16)], GD, 12)
# ---------------------------------------------------------------- the solid things of the yard
def wagon(x, z, hl, hw, a, H, c1, c2):
    m = F(x, z, a); B(m, 0, (H + .42) / 2, 0, hl * 2 - .1, H - .46, hw * 2 - .1, c1, .04); n = round(hl * 2 / .42)
    for s in (-1, 1):
        for i in range(n): w = hl * 2 / n; B(m, -hl + w * (i + .5), (H + .4) / 2, s * (hw - .03), w - .025, H - .62, .1, c1 if i % 2 else c2, .02)
        k = round(hw * 2 / .42)
        for i in range(k): w = hw * 2 / k; B(m, s * (hl - .03), (H + .4) / 2, -hw + w * (i + .5), .1, H - .62, w - .025, c1 if i % 2 else c2, .02)
        for y, h in ((.44, .15), (H - .1, .16)): B(m, 0, y, s * (hw + .02), hl * 2 + .12, h, .1, GD, .03); B(m, s * (hl + .02), y, 0, .1, h, hw * 2 + .12, GD, .03)
        for t in (-1, 1): B(m, s * (hl - .02), (H + .4) / 2, t * (hw - .02), .17, H - .5, .17, GD, .03)
        # a scalloped hem of canvas under the roof, and a star on the side
        q = round(hl * 2 / .5)
        for i in range(q): w = hl * 2 / q; lathe(m @ M(-hl + w * (i + .5), H - .2, s * (hw + .07), tau / 4 * s, 0, 0, (1, .5, 1)), [(w * .48, 0), (w * .42, .07), (0, .08)], RED if i % 2 else CR, 14)
        if hl > 2: lathe(m @ M(0, H * .55, s * (hw + .03), tau / 4 * s), [(.52, 0), (.5, .06), (.43, .06), (.42, .03), (0, .03)], GD, 24); plate(m @ M(0, H * .55, s * (hw + .075), 0, 0 if s > 0 else math.pi), star(.38, .17), .06, CR, r=.015)
        for u in (-.66, .66) if hl > 2 else (-.5, .5): wheel(m, u * hl, .42, s * (hw + .08), .42, s)
    k = round(hl * 2 / .55)
    for i in range(k):                      # the canvas roof: soft rolls, flat enough to run on
        w = hl * 2 / k; box(m @ M(-hl + w * (i + .5), H - .03, 0), (w + .01, .13, hw * 2 + .16), CR if i % 2 else RED, .05, seg=2)
def planks(x0, z0, y0, x1, z1, y1, w=.62):
    L = math.hypot(x1 - x0, z1 - z0); m = M((x0 + x1) / 2, (y0 + y1) / 2 - .06, (z0 + z1) / 2, 0, -math.atan2(z1 - z0, x1 - x0), math.atan2(y1 - y0, L)); L = math.hypot(L, y1 - y0) + .5
    for i in range(3): B(m, R.uniform(-.12, .12), 0, (i - 1) * w * .66, L, .1, w * .63, 'wood' if i % 2 else 'paintcream', .025, seg=2)
    for t in np.arange(-.44, .45, .125): B(m, t * L, -.08, 0, .13, .08, w * 2 + .06, 'wood2', .015); [E(m, t * L, .05, s * w * .8, .035, .025, .035, 'steel', sub=1) for s in (-1, 1)]
def crate(x, z, hl, a, h):
    m = F(x, z, a); w = hl * 2; B(m, 0, h / 2, 0, w - .12, h - .08, w - .12, 'wood2', .02); n = 4
    for s in (-1, 1):
        for i in range(n): B(m, (i - 1.5) * w / n, h / 2, s * (hl - .05), w / n - .025, h - .1, .06, 'wood', .012); B(m, s * (hl - .05), h / 2, (i - 1.5) * w / n, .06, h - .1, w / n - .025, 'wood', .012)
        for y in (.09, h - .09): B(m, 0, y, s * (hl - .02), w, .17, .09, 'paintred', .02); B(m, s * (hl - .02), y, 0, .09, .17, w, 'paintred', .02)
        for t in (-1, 1): B(m, s * (hl - .06), h / 2, t * (hl - .06), .17, h, .17, 'paintred', .02); [B(m, s * (hl - .05), y, t * (hl - .05), .2, .2, .2, GD, .02) for y in (.1, h - .1)]
        B(m, 0, h / 2, s * (hl - .015), w * 1.1, .13, .06, 'paintred', .015, rz=s * .75); B(m, s * (hl - .015), h / 2, 0, .06, .13, w * 1.1, 'paintred', .015, rx=.75)
    for i in range(n): B(m, (i - 1.5) * w / n, h - .035, 0, w / n - .025, .07, w - .08, 'wood', .015)
    plate(m @ M(0, h + .002, 0, -tau / 4), star(.3, .13), .03, GD, r=.01)
def trailer(x, z, hl, hw, a, h):
    m = F(x, z, a); n = 13
    for i in range(n): w = hl * 2 / n; B(m, -hl + (i + .5) * w, h - .06, 0, w - .03, .13, hw * 2 - .1, 'paintred' if i % 2 else 'paintcream', .025, seg=2)
    for s in (-1, 1):
        B(m, 0, h - .16, s * (hw - .02), hl * 2 + .08, .26, .12, GD, .04); B(m, s * hl, h - .16, 0, .12, .26, hw * 2, GD, .04); B(m, 0, .74, s * .5, hl * 2 - .1, .2, .14, 'steel', .02); [wheel(m, u, .46, s * (hw - .2), .46, s) for u in (-1.9, -.9, 1.7)]
        for i in range(8): E(m, -hl + (i + .5) * hl / 4, h - .16, s * (hw + .05), .07, .07, .05, 'bulb', sub=2)
def cannon(x, z, a):
    m = F(x, z, a); T_ = -tau / 4 + .13; q = m @ M(-.3, .72, 0, 0, 0, T_)
    prof = [(0, -1.75), (.12, -1.72), (.2, -1.6), (.14, -1.5), (.42, -1.44), (.5, -1.3), (.52, -.4), (.5, .9), (.5, 1.2), (.56, 1.6), (.66, 1.98), (.7, 2.06), (.68, 2.16), (.54, 2.18), (.5, 2.0), (.44, 1.2), (0, 1.1)]; lathe(q, prof, RED, 28, sharp=.8)
    for y, r in ((-1.25, .56), (-.35, .575), (.55, .56), (1.2, .56)): lathe(q, [(r - .06, y - .1), (r, y - .07), (r, y + .07), (r - .06, y + .1)], GD, 28, cap=False)
    lathe(q, [(.66, 2.0), (.74, 2.06), (.74, 2.16), (.66, 2.2), (.56, 2.18)], GD, 28, cap=False); lathe(q, [(.52, 1.95), (0, 1.96)], 'fire', 20, cap=False); [plate(q @ M(math.sin(b) * .53, .1, math.cos(b) * .53, 0, b), star(.24, .1), .06, GD, r=.01) for b in (0, tau / 2, tau * .25, tau * .75)]
    B(m, -.2, .3, 0, 3.4, .24, 1.2, 'wood2', .04)
    for s in (-1, 1): B(m, -.1, .52, s * .55, 1.8, .5, .13, TL, .05); wheel(m, .3, .5, s * .82, .5, s); wheel(m, -1.5, .36, s * .74, .36, s)
    p = m @ Vector((1.95, 1.1, 0)); lamp(p.x, p.y, p.z, '#ff8a3a', 160, .3)
def horse(x, z, a):
    m = F(x, z, a); e = lambda *k, **q: E(m, *k, **q); lathe(m, [(1.05, 0), (1.1, .05), (1.1, .15), (1, .22), (0, .22)], GD, 28); lathe(m, [(.94, .22), (.92, .25), (0, .25)], TL, 28); lathe(m, [(.05, .2), (.05, 2.35), (.1, 2.38), (0, 2.5)], GD, 10); W = '#fff6e4'
    e(0, .98, 0, .68, .34, .32, W); e(-.02, 1.2, 0, .3, .14, .34, RED); e(-.02, 1.28, 0, .2, .1, .24, GD); e(.6, 1.35, 0, .2, .46, .18, W, rz=-.55); e(.93, 1.68, 0, .31, .17, .16, W, rz=-.4); e(1.12, 1.58, 0, .12, .11, .12, 'pink', sub=2); [e(.46 - i * .02, 1.75 - i * .16, 0, .14, .13, .08, TL, sub=2) for i in range(5)]; e(.76, 1.9, 0, .12, .08, .07, TL, sub=2)
    T(m, [(-.62, 1.05, 0), (-.95, 1.0, 0), (-1.05, .7, 0), (-.95, .45, 0)], .13, TL, taper=lambda u: 1 - .6 * u); T(m, [(.86, 1.86, .15), (1.02, 1.62, .17), (.98, 1.5, 0), (1.02, 1.62, -.17), (.86, 1.86, -.15)], .025, RED, n=5)
    for s in (-1, 1): e(.98, 1.74, s * .13, .035, .05, .03, DK, sub=2); lathe(m @ M(.76, 1.82, s * .09, s * .2), [(.06, 0), (0, .2)], W, 7); [(T(m, [(u, .85, s * .17), (u + .16 * d, .58, s * .18), (u + .02 * d, .36, s * .18)], .1, W, taper=lambda t: 1 - .35 * t), e(u + .02 * d, .33, s * .18, .1, .07, .09, GD, sub=2)) for u, d in ((.42, 1), (-.42, -1))]
def jersey(x, z, hl, a):
    m = F(x, z, a); P = [(-.36, 0), (.36, 0), (.32, .2), (.15, .42), (.12, .85), (-.12, .85), (-.15, .42), (-.32, .2)]; plate(m @ M(0, 0, 0, 0, tau / 4), P, hl * 2, RED, r=.02); B(m, 0, .88, 0, hl * 2 + .08, .1, .36, GD, .04); B(m, 0, .06, 0, hl * 2 + .08, .12, .8, GD, .03)
    for i in range(5): [E(m, -hl + (i + .5) * hl * .4, .63, s * .14, .12, .12, .05, (CR, TL)[i % 2], sub=2) for s in (-1, 1)]
def barrel(x, z, c, lie=0):
    m = M(x, .38, z, tau / 4, .6) if lie else M(x, .52, z); lathe(m, [(.33, -.52), (.36, -.5), (.37, -.2), (.37, .2), (.36, .5), (.33, .53), (.31, .49), (0, .49)], c, 20); [rnd(m, .375, .03, GD, y) for y in (-.47, -.17, .17, .49)]; plate(m @ M(0, 0, .37), star(.18, .08), .03, GD, r=0)
def tyres(x, z, n):
    for i in range(n): lathe(M(x + R.uniform(-.06, .06), .19 + i * .34, z + R.uniform(-.06, .06), 0, R.uniform(0, 6)), [(.24, -.02), (.27, -.13), (.42, -.18), (.57, -.12), (.62, 0), (.57, .12), (.42, .18), (.27, .13), (.24, .02)], (RED, CR, TL)[i % 3], 24, cap=False)
def reel(x, z, y, r, h): m = M(x, y, z, 0, R.uniform(0, 3)); [lathe(m @ M(0, q, 0), [(r, 0), (r, .1), (r * .2, .1), (r * .2, .14), (0, .14)], 'wood', 22) for q in (0, h - .1)]; lathe(m, [(r * .66, .1), (r * .7, h / 2), (r * .66, h - .1)], RED, 20, cap=False); [T(m, [(math.sin(t) * r * .7, .16 + (h - .32) * t / 32, math.cos(t) * r * .7) for t in np.arange(0, 32, .5)], .045, CR, n=5)]
def popcorn(x, z, s):
    a = R.uniform(0, 6.28); m = M(x, s * .27, z, 0, a, 0, s); w = .9
    for i in range(5):
        for q in (-1, 1): B(m, 0, (i - 2) * .11, q * .27, w, .108, .03, RED if i % 2 else CR, .004); B(m, 0, q * .27, (i - 2) * .11, w, .03, .108, RED if i % 2 else CR, .004)
    B(m, -.44, 0, 0, .03, .55, .55, RED, 0)
    for i in range(14): u = R.random(); corn(m @ Vector((.3 + u * .95, -.27, R.uniform(-.2, .2) * (1 + u * 2))), .1 * s, .16 * (1 - u) * s)
def corn(p, r, y=0): c = [M(p[0] + R.uniform(-r, r) * .6, max(.02, y) + r * .6 + (r * .4 if k == 2 else 0), p[2] + R.uniform(-r, r) * .6, s=r * R.uniform(.6, .85)) for k in range(3)]; [ball(q, 'corn', sub=1, wob=.15) for q in c]
def fence(x0, z0, x1, z1):
    L = math.hypot(x1 - x0, z1 - z0); n = max(1, round(L / 2.3)); at = lambda u: (x0 + (x1 - x0) * u, z0 + (z1 - z0) * u); [tube([(x0, y, z0), (x1, y, z1)], .04, 'steel', n=6) for y in (.1, 2.02)]
    for i in range(n + 1): x, z = at(i / n); lathe(M(x, 0, z), [(.13, 0), (.12, .08), (.06, .12), (.06, 2.05), (.12, 2.1), (.13, 2.2), (.07, 2.3), (0, 2.32)], RED if i % 2 else 'steel', 10)
# ---------------------------------------------------------------- the troupe
def master(m):
    e = lambda *k, **q: E(m, *k, **q); [(lathe(m @ M(s * .22, 0, 0), [(.17, 0), (.2, .7)], DK, 12), e(s * .24, .1, .12, .18, .12, .3, DK)) for s in (-1, 1)]; e(0, 1.15, 0, .58, .66, .46, RED); e(0, 1.12, .18, .36, .56, .34, CR); lathe(m @ M(0, .5, -.05), [(.66, 0), (.5, .5)], RED, 20, cap=False); T(m, [(0, 1.35, .5), (0, .75, .5)], .03, GD); [e(s * .13, 1.62, .42, .14, .09, .07, DK, rz=s * .4) for s in (-1, 1)]
    e(0, 2.15, 0, .52, .52, .48, 'skin'); e(0, 2.08, .5, .1, .1, .1, '#ff9468'); lathe(m @ M(0, 2.45, -.02, -.08), [(.75, 0), (.76, .06), (.44, .1), (.42, .25), (.45, .8), (.42, .85), (0, .85)], DK, 24); lathe(m @ M(0, 2.45, -.02, -.08), [(.45, .1), (.45, .27)], RED, 24, cap=False); plate(m @ M(0, 2.85, .42, -.1), star(.2, .09), .05, GD, r=.01)
    for s in (-1, 1): T(m, [(0, 1.98, .5), (s * .2, 1.93, .5), (s * .4, 2.05, .38), (s * .42, 2.2, .34)], .075, 'mane', taper=lambda u: 1 - .65 * u); smile(m, s * .19, 2.22, .46, .09); e(s * .56, 1.6, 0, .24, .12, .24, GD)
    T(m, [(.5, 1.5, 0), (.95, 1.55, .1), (1.2, 2.0, .2)], .17, RED); e(1.24, 2.15, .22, .17, .19, .13, '#ffffff'); T(m, [(-.5, 1.5, 0), (-.85, 1.1, .1), (-.55, .85, .3)], .17, RED); e(-.5, .85, .34, .16, .16, .16, '#ffffff')
def clown(m):
    e = lambda *k, **q: E(m, *k, **q); [(lathe(m @ M(s * .24, 0, 0), [(.22, .1), (.24, .7)], (RED, TL)[s > 0], 12), e(s * .28, .12, .2, .24, .15, .42, GD)) for s in (-1, 1)]; e(0, 1.15, 0, .58, .66, .48, PU); [e(0, .95 + i * .3, .47, .08, .08, .06, GD, sub=2) for i in range(2)]
    [e(math.sin(a) * .42, 1.68, math.cos(a) * .36, .17, .1, .17, (CR, RED)[i % 2], sub=2) for i, a in enumerate(np.arange(0, tau, tau / 10))]; e(0, 2.15, 0, .5, .5, .46, 'skin'); e(0, 2.08, .5, .13, .13, .13, RED); e(0, 1.92, .42, .24, .12, .08, '#ffffff'); e(0, 1.91, .47, .16, .06, .05, RED, sub=2)
    for s in (-1, 1): smile(m, s * .18, 2.22, .45, .09); [e(s * (.46 + (k % 2) * .1), 2.05 + k * .14, -.02, .2, .19, .2, '#ff7a1e', sub=2) for k in range(4)]; T(m, [(s * .5, 1.5, 0), (s * .9, 1.3, .2), (s * 1.0, 1.65, .4)], .16, CR); [rnd(m @ M(s * (.62 + i * .15), 1.43 - i * .06, .06 + i * .06, 0, 0, s * tau / 4), .165, .03, RED, n=12, k=5) for i in range(3)]; e(s * 1.0, 1.75, .42, .17, .15, .17, '#ffffff'); e(s * 1.0, 2.02, .42, .16, .16, .16, (GD, TL)[s > 0])
    e(-.6, 3.0, .3, .16, .16, .16, 'pink'); e(.55, 3.15, .3, .16, .16, .16, PU); lathe(m @ M(0, 2.55, 0, -.05, 0, .1), [(.55, 0), (.55, .05), (.32, .08), (.34, .5), (0, .5)], PU, 20); lathe(m @ M(0, 2.55, 0, -.05, 0, .1), [(.34, .08), (.345, .2)], GD, 20, cap=False)
def drum(m, r, h, c):
    lathe(m, [(r * .96, 0), (r, .06), (r, h - .06), (r * .96, h), (0, h)], CR, 28); [lathe(m @ M(0, y, 0), [(r, 0), (r * 1.06, .02), (r * 1.06, .12), (r, .14)], GD, 28, cap=False) for y in (0, h - .14)]; n = 10
    for i in range(n): a = i / n * tau; w = r * math.tan(tau / n / 2) * .95; plate(m @ M(math.sin(a) * r * .985, h / 2, math.cos(a) * r * .985, 0, a), [(-w, -h / 2 + .14), (w, -h / 2 + .14), (0, h / 2 - .14)], .05, c, r=0)
def elephant(m):
    drum(m, .85, .7, RED); e = lambda *k, **q: E(m, *k, **q); [lathe(m @ M(s * .28, .7, .1), [(.25, 0), (.24, .1), (.21, .6)], 'ele', 14) for s in (-1, 1)]; e(0, 1.65, -.05, .6, .68, .56, 'ele', rx=-.3); e(0, 1.85, -.3, .5, .3, .46, RED, rx=-.4); e(0, 2.5, .25, .52, .5, .48, 'ele')
    T(m, [(0, 2.35, .7), (0, 2.25, 1.05), (0, 2.55, 1.3), (0, 2.95, 1.25)], .17, 'ele', n=10, taper=lambda u: 1 - .45 * u)
    for s in (-1, 1): e(s * .72, 2.5, .08, .4, .5, .1, 'ele', ry=-s * .5); e(s * .74, 2.48, .15, .28, .38, .07, 'pink', ry=-s * .5); smile(m, s * .22, 2.58, .7, .08); lathe(m @ M(s * .24, 2.2, .62, tau / 4 + .3), [(.08, 0), (.05, .22), (0, .3)], CR, 10); T(m, [(s * .4, 1.9, .3), (s * .5, 1.8, .7), (s * .5, 2.0, .95)], .18, 'ele', n=9); [e(s * .5 + k * .08, 2.1, 1.03, .05, .05, .05, CR, sub=1) for k in (-1, 0, 1)]
    lathe(m @ M(0, 2.9, .15, -.15), [(.32, 0), (.26, .25), (0, .28)], RED, 16); rnd(m @ M(0, 2.92, .15, -.15), .33, .05, GD, n=16)
def lionman(m):
    drum(m, 1.0, .5, PU); q = m @ M(0, .5, 0); e = lambda *k, **p: E(q, *k, **p); e(.25, .42, -.1, .85, .42, .5, 'lion'); T(q, [(1.0, .4, -.1), (1.3, .2, .3), (.9, .12, .7)], .1, 'lion'); e(.8, .14, .75, .18, .14, .14, 'mane'); [e(math.cos(a) * .48 - .45, .68 + math.sin(a) * .46, .22, .24, .24, .24, 'mane', sub=2) for a in np.arange(0, tau, tau / 11)]; e(-.45, .68, .32, .46, .42, .4, 'lion'); e(-.45, .54, .66, .22, .15, .16, CR); e(-.45, .63, .8, .08, .06, .06, DK, sub=2)
    for s in (-1, 1): T(q, [(-.45 + s * .2 - .09, .76, .69), (-.45 + s * .2, .72, .72), (-.45 + s * .2 + .09, .76, .69)], .025, DK, n=5); e(-.45 + s * .34, 1.08, .15, .13, .13, .08, 'lion', sub=2); e(-.45 + s * .3, .14, .75, .2, .13, .26, 'lion')
    lathe(q @ M(-.45, 1.1, .1, 0, 0, .15), [(.2, 0), (0, .5)], RED, 14); e(-.53, 1.62, .1, .08, .08, .08, GD, sub=2)
def cart(m):
    B(m, 0, .95, 0, 1.7, .6, 1, 'paintred', .06); [B(m, 0, y, 0, 1.85, .1, 1.12, GD, .03) for y in (.62, 1.28)]; plate(m @ M(0, .95, .52), star(.24, .11), .05, GD, r=.01); [B(m, s * .8, 1.75, t * .45, .08, .95, .08, GD, .01) for s in (-1, 1) for t in (-1, 1)]; [ball(m @ M(R.uniform(-.65, .65), 1.38 + R.uniform(0, .25), R.uniform(-.35, .4), s=.13), 'corn', sub=1, wob=.2) for _ in range(46)]
    n = 8; [box(m @ M((i - 3.5) * .25, 2.32, s * .33, s * .42), (.25, .06, .75), RED if i % 2 else CR, .02) for i in range(n) for s in (-1, 1)]; [lathe(m @ M((i - 3.5) * .25, 2.17, .67, tau / 4), [(.12, 0), (0, .02)], RED if i % 2 else CR, 10) for i in range(n)]; plate(m @ M(0, 2.72, .1), star(.26, .12), .08, GD, r=.01); [wheel(m, -.35, .5, s * .62, .5, s) for s in (-1, 1)]; [lathe(m @ M(.65, 0, s * .4), [(.05, 0), (.06, .65)], GD, 8) for s in (-1, 1)]; lamp((m @ Vector((0, 2, .6))).x, 2, (m @ Vector((0, 2, .9))).z, '#ffc870', 35, .2)
def booth(m):
    n = 8; r = 1.1; lathe(m, [(1.2, 0), (1.2, .14), (0, .14)], GD, 8)
    for i in range(n):
        a = i / n * tau; lathe(m @ M(math.sin(a) * r, .1, math.cos(a) * r), [(.07, 0), (.07, 2.1)], GD, 8); b = a + tau / n / 2; w = 2 * r * math.sin(tau / n / 2); [box(m @ M(math.sin(b) * r * .92 + math.cos(b) * (k - 1.5) * w / 4, .5, math.cos(b) * r * .92 - math.sin(b) * (k - 1.5) * w / 4, 0, b), (w / 4, .8, .08), RED if k % 2 else CR, .01) for k in range(4)]; box(m @ M(math.sin(b) * r * .95, .95, math.cos(b) * r * .95, 0, b), (w + .1, .1, .22), GD, .03)
        for k in range(2): c = a + (k + .5) * tau / n / 2; q = m @ M(0, 2.1, 0, 0, c); me = [(-.24, 1.22), (.24, 1.22), (0, 0)]; plate(q @ M(0, .32, .0, -tau / 4 + .5, 0, math.pi) @ M(0, 0, 0), [(x_, y_) for x_, y_ in me], .05, RED if k else CR, r=0)
        lathe(m @ M(math.sin(b) * 1.13, 2.02, math.cos(b) * 1.13, tau / 4, b), [(.23, -.03), (.22, .03), (0, .03)], (CR, RED)[i % 2], 12)
    lathe(m, [(1.25, 2.08), (1.2, 2.16), (.62, 2.62), (.12, 3.0), (0, 3.02)], RED, 8, sharp=.2); E(m, 0, 3.12, 0, .17, .17, .17, GD); lathe(m, [(.95, .1), (.95, 2.1)], DK, 8, cap=False)
def dumbbell(m): T(m, [(-.7, .5, 0), (.7, .5, 0)], .07, CR); [(E(m, s * .8, .5, 0, .42, .42, .42, DK), rnd(m @ M(s * .5, .5, 0, 0, 0, tau / 4), .16, .06, GD, n=14), plate(m @ M(s * .8, .5, .42), star(.2, .09), .05, GD, r=.01)) for s in (-1, 1)]
def drums(m):
    drum(m @ M(-.8, 0, 0), .72, .8, TL); drum(m @ M(.8, 0, .1), .72, .8, RED); drum(m @ M(0, .8, 0), .66, .7, PU); q = m @ M(0, 1.75, 0, 0, .3, .25); T(q, [(-.8, 0, 0), (.4, 0, 0)], .07, GD); lathe(q @ M(.4, 0, 0, 0, 0, -tau / 4), [(.07, 0), (.1, .3), (.2, .55), (.38, .72), (.36, .72), (.16, .5), (0, .3)], GD, 18); T(q, [(-.3, 0, 0), (-.35, -.25, 0), (0, -.32, 0), (.25, -.2, 0), (.2, 0, 0)], .05, GD); [lathe(q @ M(-.2 + i * .15, 0, 0), [(.05, 0), (.05, .2), (.07, .22), (0, .24)], GD, 8) for i in range(3)]
# ---------------------------------------------------------------- everything in its place (see BL in crown.html)
for a in ((-7.2, -5.4, 2.8, 1.2, .35, 2.4, 'paintteal', 'paintcream'), (3.2, -6.2, 2.8, 1.2, 0, 2.4, 'paintred', 'paintcream'), (-1.9, -7.3, 1.35, 1.3, .1, 2.6, 'paintred', 'paintcream'), (-8.6, 2.2, 2.8, 1.2, -.5, 2.4, 'paintred', 'paintcream')): wagon(*a)
for a in ((-7, 3.45, .62, -.5, 1.15), (1.4, -4.32, .62, .08, 1.15), (10.7, 6.5, .62, .3, 1.15), (11.9, 5.9, .55, -.2, 1.05)): crate(*a)
trailer(8.3, 2.5, 2.6, 1.15, .1, 1.2); cannon(-5, 6.7, .2); horse(7.6, -2.9, 2.5); jersey(-10.3, 6.9, 1.05, .3); jersey(3.1, 1.15, 1.05, -.12); barrel(-4.5, -1.6, 'paintteal'); barrel(12.6, -4.2, 'paintred'); barrel(12.9, -3.3, 'paintteal'); barrel(13.2, -7.6, 'paintteal', 1); tyres(12.8, 2.1, 3); tyres(13, 3.4, 2); tyres(14.3, 2.9, 4); reel(-12.6, -7.9, 0, .85, .75); reel(-12.7, -7.9, .75, .7, .7); reel(-11.2, -8.9, 0, .6, .7)
planks(-12.3, -1.9, 0, -9, -4.75, 2.45); planks(10.6, -5.5, 0, 6.05, -6.1, 2.45); planks(-8.1, 1.5, 2.48, -7.3, -4.7, 2.48); planks(-5.3, -5, 2.48, -2.6, -6.8, 2.68, .55); planks(-1, -7, 2.68, 1.3, -6.7, 2.48, .55)
m = F(-12.7, 5.1, .2)
for k in range(5): [B(m, -.56 + i * .28, .14 + k * .18, 0, .23, .05, 1.2, 'wood', .012) for i in range(5)]; [B(m, 0, .07 + k * .18, z, 1.4, .09, .1, 'wood2', .012) for z in (-.5, 0, .5)]
for x, z, s in ((-13, -1.7, 1), (-10.9, -7.9, .8), (5.2, -3.9, .95), (6.3, -8.4, .9), (-4.2, -8.7, 1), (12.9, -8.7, .9), (13, .2, .9), (-12.9, 7.7, 1.2), (-11.9, 8.9, 1.1), (11.7, 8.8, 1.2), (12.9, 7.9, 1), (6.1, 9, .8), (-5.1, 9, .9), (-.4, -5.1, .6)): popcorn(x, z, s * .72)
for i in range(46): s = R.random(); corn((R.uniform(-14, 14), 0, R.uniform(8.2, 9.6) if s < .45 else R.uniform(1.5, 1.85) if s < .75 else R.uniform(-9, -1)), R.uniform(.06, .12))
FZ = -.8
for f in ((-14.2, FZ, -1.6, FZ), (2.6, FZ, 9.4, FZ), (12.4, FZ, 14.2, FZ), (-14.2, -9.75, 14.2, -9.75), (-14.25, -9.7, -14.25, FZ), (14.25, -9.7, 14.25, FZ)): fence(*f)
master(M(-10.4, 0, -9.1, 0, .2, 0, 1.15)); lionman(M(8.9, 0, -9, 0, -.2, 0, 1.15)); cart(M(13.2, 0, -6.6, 0, -.5, 0, 1.05)); dumbbell(M(.4, 0, -9.1, 0, .1, 0, 1)); elephant(M(-13.5, 0, -4.5, 0, .9, 0, 1.05)); clown(M(-7.5, 0, -9.0, 0, .1, 0, 1.0)); booth(M(13.4, 0, -2.4, 0, -.5, 0, 1.0)) if 0 else booth(M(15.6, 0, -2.2, 0, -.6, 0, 1.05)); drums(M(-15.4, 0, .9, 0, .8, 0, 1.0))
# the piece of fence that was torn down
for a, b in (((-1.4, .1, -.7), (1.5, .06, -1.3)), ((1.5, .06, -1.3), (1.9, .3, .3)), ((1.9, .3, .3), (-1, .08, .7)), ((-1, .08, .7), (-1.4, .1, -.7))): tube([a, b], .045, 'steel', n=6)
# floodlight mast
for s in (-1, 1): [tube([(14.4 + s * .22, 0, -1.1 + t * .22), (14.4 + s * .22, 6.5, -1.1 + t * .22)], .05, GD, n=6) for t in (-1, 1)]
for i in range(8): [tube([(14.4 - .22, .4 + i * .75, -1.1 + s * .22), (14.4 + .22, 1.1 + i * .75, -1.1 + s * .22)][::1 if i % 2 else -1], .03, 'steel', n=5) for s in (-1, 1)]
# ---------------------------------------------------------------- the ring floor: painted boards under a great star
def boards():
    n = 2048; i = Image.new('L', (n, n), 0); d = ImageDraw.Draw(i); c = n / 2; k = n / 40; P = lambda r0, r1, q, a0=0: [(c + math.sin(a0 + j / q * math.pi) * (r1 if j % 2 else r0) * k, c - math.cos(a0 + j / q * math.pi) * (r1 if j % 2 else r0) * k) for j in range(q * 2)]
    d.ellipse([c - 15.2 * k, c - 15.2 * k, c + 15.2 * k, c + 15.2 * k], outline=255, width=int(.5 * k)); d.polygon(P(14, 5.8, 5), fill=255); d.polygon(P(9.2, 3.8, 5), fill=0); d.polygon(P(7.4, 3.0, 5), fill=255); d.ellipse([c - 1.9 * k, c - 1.9 * k, c + 1.9 * k, c + 1.9 * k], fill=0); d.polygon(P(1.6, .7, 5), fill=255)
    for a in range(5): b = (a + .5) / 5 * tau; x, y = c + math.sin(b) * 11 * k, c - math.cos(b) * 11 * k; d.polygon([(x + math.sin(j / 5 * math.pi) * (.5 if j % 2 else 1.1) * k, y - math.cos(j / 5 * math.pi) * (.5 if j % 2 else 1.1) * k) for j in range(10)], fill=255)
    i.save(OUT + '/star.png'); im = bpy.data.images.load(OUT + '/star.png'); im.colorspace_settings.name = 'Non-Color'
    for name, a, b in (('fl', ('#a32a28', '#74191d'), ('#e8c78e', '#b98c56')),):
        m = mat(name, *a, 'wood'); nt = m.node_tree; k_ = kit.N(m); bs = next(x for x in nt.nodes if x.type == 'BSDF_PRINCIPLED'); link = bs.inputs['Base Color'].links[0].from_socket; pos = k_.add('NewGeometry').outputs['Position']; uv = k_.add('Mapping', {'Vector': pos, 'Location': (.5, .5, 0), 'Scale': (1 / 40, 1 / 40, 1)}).outputs[0]
        t = k_.add('TexImage', {'Vector': uv}); t.image = im; t.extension = 'EXTEND'; wear = k_.add('TexNoise', {'Vector': pos, 'Scale': 3, 'Detail': 9, 'Roughness': .7}).outputs[0]
        hsv = k_.add('HueSaturation', {'Hue': .555, 'Saturation': .62, 'Value': 2.5, 'Color': link}).outputs[0]; col = k_.mix(k_.math('MULTIPLY', t.outputs[0], k_.ramp(wear, .22, .42)), link, hsv); col = k_.mix(k_.math('MULTIPLY', k_.ramp(wear, .6, .78), .5), col, lin('#6d4630')); nt.links.new(col, bs.inputs['Base Color'])
    z = -13
    while z < 13:
        x = -19 - R.uniform(0, 3)
        while x < 19: l = R.uniform(3.5, 6.5); box(M(x + l / 2, -.1 + R.uniform(-.012, .012), z + .5), (l - .035, .2, .965), 'fl', .02, 'floor', 1); [ball(M(x + u, .0, z + v, s=(.045, .02, .045)), 'steel', 'floor', 1) for u in (.2, l - .2) for v in (.25, .75)]; x += l
        z += 1
    box(M(0, -.25, 0), (60, .1, 60), DK, 0, 'under')
boards()
# ---------------------------------------------------------------- the audience: photographed from the front, far away from the yard; repeats every 10 units
FX = 400
def crowd():
    g = 'fans'; B(M(FX, 1.9, -1.4), 0, 0, 0, 16, 6, .2, '#3a1c4e', 0, g); H = ['#8a4fff', '#ff5aa8', '#ffb02e', '#3fc0ff', '#6a3a22', '#ff7030', '#fff0d8', '#2a2230', '#58c65a']; C = [RED, TL, PU, GD, '#ff7ab0', '#3f7ae0', '#58b850', CR]; SK = ['#ffc79c', '#ffb488', '#c9855a', '#8a5638', '#ffd6b4']
    for row in range(3):
        y0 = row * 1.25; z = -.0 - row * .4; yr = y0 + .14; [B(M(FX, yr, z + .42), 0, 0, 0, 16, .12, .14, GD, .03, g), B(M(FX, y0 + .02, z + .3), 0, 0, 0, 16, .3, .08, 'paintred' if row == 0 else '#5a2a5a', .02, g)]
        for i in range(-1, 11):
            R.seed(row * 50 + i % 9); 
            if i > 9: continue
            x = FX - 5 + (i + .5 + (row % 2) * .5) * 10 / 9; m = M(x, y0 + .28 + R.uniform(-.04, .08), z, 0, R.uniform(-.25, .25), R.uniform(-.08, .08), 1.12); e = lambda *k, **q: E(m, *k, g, **q); sk, ha, cl = R.choice(SK), R.choice(H), R.choice(C); kind = R.randrange(7); e(0, .02, 0, .34, .3, .24, cl, sub=2); e(0, .5, .02, .33, .32, .3, sk)
            for s in (-1, 1): smile(m, s * .12, .53, .31, .06, DK, .02, 1, g) if R.random() < .6 or kind == 6 else e(s * .12, .54, .3, .04, .055, .03, DK, sub=2); e(s * .33, .5, 0, .07, .09, .06, sk, sub=1); e(s * .2, .42, .27, .06, .04, .04, '#ff8a80', sub=1)
            smile(m, 0, .41, .315, .1, '#5a1a2a', .024, -1, g); up = R.random() < .5
            for s in (-1, 1): h = .55 if up else .12; T(m, [(s * .28, .12, .05), (s * .46, .1 + h * .3, .15), (s * .45, .15 + h, .2)], .075, cl, g, 7); e(s * .45, .22 + h, .21, .095, .1, .09, sk, sub=2)
            if kind == 0: lathe(m @ M(0, .72, -.02, -.1), [(.4, 0), (.4, .04), (.24, .06), (.25, .34), (0, .35)], DK, 16, g); lathe(m @ M(0, .72, -.02, -.1), [(.255, .06), (.255, .14)], RED, 16, g, cap=False)
            elif kind == 1: [e(math.sin(a) * .27, .68 + .1 * math.cos(a * 2), -.08 + math.cos(a) * .15, .18, .17, .17, ha, sub=2) for a in np.arange(0, tau, tau / 7)]; e(0, .84, -.05, .24, .16, .22, ha, sub=2)
            elif kind == 2: lathe(m @ M(0, .74, 0, -.05, 0, .15), [(.24, -.02), (0, .5)], cl, 14, g); e(-.07, 1.2, 0, .07, .07, .07, GD, sub=2); e(0, .62, -.1, .35, .25, .28, ha, sub=2)
            elif kind == 3: e(0, .64, -.08, .36, .27, .31, ha); [e(s * .36, .48, -.05, .12, .24, .13, ha, sub=2) for s in (-1, 1)]; [e(s * .2, .74, .16, .13, .1, .06, 'teal', sub=2) for s in (-1, 1)]
            elif kind == 4: e(0, .66, -.04, .36, .26, .33, ha); lathe(m @ M(0, .68, .16, .2), [(.3, 0), (.29, .03), (0, .04)], ha, 14, g)
            elif kind == 5: e(0, .65, -.09, .35, .26, .3, ha); [lathe(m @ M(s * .2 * k, .8, -.02, 0, 0, -s * .5 * k), [(.1, 0), (0, .32)], ha, 8, g) for s in (-1, 1) for k in (.4, 1)]
            else: e(0, .62, -.1, .35, .27, .3, ha); [e(math.cos(a) * .2, .34 + .1 * math.sin(a), .22, .12, .12, .09, ha, sub=2) for a in np.arange(math.pi, tau + .1, .5)]
    for i in range(10): lamp(FX - 4.5 + i, 3.9, 2, '#ffd2a0', 26, .4)
    for i in range(-1, 21): x = FX - 5 + i * .5; plate(M(x + .25, .1, .5), [(-.24, .02), (.24, .02), (0, -.3)], .03, (RED, GD, TL, CR)[i % 4], g, 0); i % 2 or E(M(x, .18, .52), 0, 0, 0, .06, .06, .06, 'bulb', g, sub=2)
def tent():
    g = 'tent'; X = FX + 60; n = 12; w = .85
    for i in range(n): x = X + (i + .5) * w - w * 3; lathe(M(x, 0, -.35, 0, 0, 0, (1, 1, .5)), [(w * .56, 0), (w * .52, 5.7)], CR if i % 2 else RED, 14, g, cap=False); lathe(M(x, 4.5, .05, tau / 4, 0, 0, (1, .5, 1.3)), [(w * .5, 0), (w * .45, .12), (0, .14)], RED if i % 2 else CR, 16, g); B(M(x, 4.75, .05), 0, 0, 0, w, .5, .12, RED if i % 2 else CR, .03, g); E(M(x + w / 2, 4.42, .2), 0, 0, 0, .1, .1, .1, 'bulb', g, sub=2)
    B(M(X + w * 3, 5.05, .08), 0, 0, 0, w * 14, .16, .2, GD, .04, g); lamp(X + 2.5, 3, 5, '#ffc090', 220, 1); lamp(X + 2.5, 6.5, 2, '#ffc090', 60, 1)
sd = R.getstate(); crowd(); tent(); R.setstate(sd)
# ---------------------------------------------------------------- light: warm bulbs all round, a cool evening from above, the lamp on the back wall
sky('#8d9ae0', '#5a3350', .5); sun((12, 19, 8), '#ffd9ae', 2.0, .1); lamp(-3.6, 4.4, -8.3, '#ffa850', 420, .4); lamp(0, 9, 2, '#ffbe80', 1100, 1.5)
for x in (-14, 14): lamp(x, 5, 4, '#ff9a60', 330, .8)
for x in (-11, -4, 4, 11): lamp(x, 4.6, -9.4, '#ffb870', 90, .5)
fl, un, fn, te, st = join('floor'), join('under'), join('fans'), join('tent'), join('static'); EXP = 1.2; FB = (-17, 17, -11, 11.5); print('static', sum(len(p.vertices) - 2 for p in st.data.polygons))
def card3():
    export([card('floor', [(FB[0], 0, FB[3]), (FB[1], 0, FB[3]), (FB[1], 0, FB[2]), (FB[0], 0, FB[2])], [(0, 1), (1, 1), (1, 0), (0, 0)])], OUT + '/sheet.glb')
if ONLY == 'view': kit.look((0, 21 * .783, 21 * .62 - .7), (0, 0, -.7), 42, OUT + '/view', exp=EXP, samples=20); sys.exit()
if ONLY == 'viewf': kit.look((FX, 2, 14), (FX, 2, 0), 24, OUT + '/viewf', w=960, h=400, exp=EXP, samples=16); kit.look((FX + 62.5, 3, 14), (FX + 62.5, 3, 0), 28, OUT + '/viewt', w=480, h=400, exp=EXP, samples=16); sys.exit()
if ONLY in ('', 'fans'): json.dump({'fans': store(film(kit.camera(FX - 5, FX + 5, 3.75, 0, int(1536 * Q), 64, [], OUT + '/fans.exr', front=30), 1.25), q=84), 'tent': store(film(kit.camera(FX + 60, FX + 60 + .85 * 6, 5.2, 0, int(512 * Q), 64, [], OUT + '/tent.exr', front=30), 1), q=84)}, open(OUT + '/fans.json', 'w'))
if ONLY in ('', 'floor'): json.dump({'floor': store(film(kit.camera(*FB, int(2048 * Q), int(72 * Q), [st], OUT + '/floor.exr'), EXP), q=85)}, open(OUT + '/floor.json', 'w')); card3()
if ONLY in ('', 'props'):
    kit.VIEW[:] = [Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e))) for a in (-.6, -.3, 0, .3, .6) for e in (.25, .6, .95)]; cull(st, 0)
    px = bake([st], int(2048 * Q), int(110 * Q));  np.save(OUT + '/props.npy', px); json.dump({'props': store(film(tidy(px), EXP), q=86)}, open(OUT + '/props.json', 'w')); export([st], OUT + '/props.glb')
