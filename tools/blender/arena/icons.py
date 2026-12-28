"""ZERA! the little pictures between the words (gem, crown, heart, skull ...) as our own 3D icons instead of the emoji of the phone, which are flat and different on every device.
    python icons.py out_dir [name ...]      # draws them (only the named ones), out_dir/icons.png shows them all; when all are drawn the font a/<hash>.woff2 is written and lib/ztext.js points at it
The pictures sit in a font (sbix) under the usual characters, so the games keep writing '💎 3', on the page and on a canvas. Needs: pip install fonttools brotli"""
import sys, os; ARG = sys.argv[1:]; sys.argv = [sys.argv[0], ARG[0], '-']
import things as t; from things import *
import io, hashlib, re, pathlib
OUT = ARG[0]; ONLY = ARG[1:]
def digit(n, m):
    P = {1: [(-.13, .16), (.03, .3), (.03, -.3)], 2: [(-.16, .16), (-.08, .28), (.08, .28), (.16, .14), (.08, 0), (-.16, -.28), (.18, -.28)], 3: [(-.15, .22), (0, .3), (.14, .18), (.1, .03), (-.03, .01), (.12, -.03), (.16, -.17), (.02, -.3), (-.16, -.22)]}[n]
    T([(x, y, -.02) for x, y in P], .1, 'dark', 8, m); T([(x, y, .05) for x, y in P], .058, 'white', 8, m)
def medal(n, a, b, c):
    P_('ma', a, b, gl=.9); P_('mb', c, a, gl=.9); [Pl(M(q * .3, .62, -.1, 0, 0, q * -.42), [(-.2, .5), (.2, .5), (.17, -.45), (-.17, -.45)], .08, k, .02) for q, k in ((-1, 'blue'), (1, 'red'))]
    L([(.72, 0), (.78, .06), (.78, .16), (.7, .22), (.62, .16), (0, .16)], 'ma', 44, M(0, -.22, -.1, tau / 4)); L([(.6, 0), (.5, .06), (0, .07)], 'mb', 40, M(0, -.22, .06, tau / 4)); digit(n, M(0, -.22, .16, s=1.35))
def heart():
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=5, radius=1)
    for v in bm.verts:
        x, y, z = v.co; a = abs(x); w = 1 - .42 * max(0, -y) ** 1.4; v.co = (x * 1.02 * w, y * .84 + a ** .85 * .62 * (1 - .25 * a) - .22 - .2 * max(0, -y), z * .52 * (1 - .3 * max(0, -y)))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); put(bm, Matrix(), 'red', t.g, sharp=3); S(-.5, .36, .4, .17, .1, .06, 'glow', rx=-.3, ry=-.3, rz=.7, sub=2)
def burst():
    for r, z, m, n, q in ((1.05, 0, 'hotr', 11, 0), (.76, .14, 'orange', 10, .2), (.5, .26, 'gemy', 9, .5)): Pl(M(0, 0, z, 0, 0, q), [(math.sin(i / n / 2 * tau) * r * (.6 if i % 2 else 1 + .1 * math.sin(i * 2.3)), math.cos(i / n / 2 * tau) * r * (.6 if i % 2 else 1 + .1 * math.sin(i * 2.3))) for i in range(n * 2)], .22, m, .06)
    S(0, 0, .4, .24, .24, .12, 'glow')
def skull():
    S(0, .18, 0, .82, .74, .72, 'cream', sub=4); X(0, -.5, .1, .84, .5, .72, 'cream', .14, seg=3); [S(q * .34, .06, .56, .23, .25, .2, 'black') for q in (-1, 1)]; Pl(M(0, -.24, .7), [(0, .12), (.1, -.06), (-.1, -.06)], .1, 'black', .02); [X(x, -.62, .47, .035, .26, .06, 'black', .01) for x in (-.2, 0, .2)]; [S(q * .4, .16, .72, .06, .06, .04, 'glow', sub=1) for q in (-1, 1)]
def coin(): L([(.86, 0), (.95, .06), (.95, .18), (.86, .26), (.74, .2), (0, .2)], 'gold', 48, M(0, 0, -.13, tau / 4)); gem_star(M(0, 0, .09), .56, .14, 'gold2', .48)
def flame_():
    P_('hot', '#ff7a1f', '#ff3d1f', e=.35); P_('hot2', '#ffd23f', '#ffa51f', e=.7); w = lambda s: (lambda a, h: 1 + .1 * math.sin(a * 3 + h * 3 + s)); L([(.0, -.9), (.5, -.8), (.74, -.42), (.68, .0), (.44, .42), (.24, .72), (0, 1.1)], 'hot', 40, f=w(0), sharp=3); [L([(0, -.3), (.2, -.2), (.22, .1), (.1, .4), (0, .62)], 'hot', 24, sharp=3, at=M(q * .55, .05, 0, 0, 0, -q * .22)) for q in (-1, 1)]; L([(.0, -.6), (.34, -.5), (.46, -.2), (.32, .16), (.14, .42), (0, .58)], 'hot2', 32, sharp=3, at=M(0, -.18, .42)); S(0, -.46, .8, .2, .26, .12, 'glow')
def bomba(): P_('govde', '#666fb8', '#434a8c', gl=.8); S(-.08, -.12, 0, .8, .8, .8, 'govde', sub=4); L([(.26, 0), (.26, .2), (0, .22)], 'steel', 20, M(.36, .52, .1, 0, 0, -.62)); T([(.46, .66, .1), (.6, .88, .1), (.76, .92, .14), (.88, .8, .18)], .05, 'cream', 8); gem_star(M(.9, .78, .24), .28, .12, 'gemy', .45); S(-.38, .24, .6, .17, .12, .06, 'glow', rx=-.3, ry=-.4, rz=.6, sub=2)
def gift(): X(0, -.24, 0, 1.36, 1.06, 1.36, 'red', .06); X(0, .36, 0, 1.52, .32, 1.52, 'pink', .06); X(0, -.2, 0, .3, 1.2, 1.42, 'gold', .03); X(0, -.2, 0, 1.42, 1.2, .3, 'gold', .03); X(0, .37, 0, .32, .36, 1.58, 'gold', .03); X(0, .37, 0, 1.58, .36, .32, 'gold', .03); [ring(M(q * .3, .74, 0, tau / 4 - .2, 0, q * .5, (1.3, 1, .85)), .22, .085, 'gold2', 20, 8) for q in (-1, 1)]; S(0, .62, .04, .15, .13, .15, 'gold2')
def sack(): P_('bag', '#c98a48', '#9a6030', 'cloth', gl=.15); L([(0, -.92), (.6, -.9), (.86, -.6), (.8, -.16), (.5, .22), (.26, .42), (.3, .5), (.42, .74), (.3, .7), (0, .6)], 'bag', 48, f=lambda a, h: 1 + .025 * math.sin(a * 7), sharp=3); ring(M(0, .43, 0), .27, .08, 'gold', 24, 8); L([(.36, 0), (.4, .04), (.4, .12), (.33, .15), (0, .13)], 'gold', 32, M(0, -.34, .68, tau / 4 - .12)); gem_star(M(0, -.33, .84, -.12), .24, .08, 'gold2', .48)
def qmark():
    A = [(-.42, .42)] + [(math.cos(a) * .44, .42 + math.sin(a) * .42) for a in np.linspace(math.pi, -.5, 12)] + [(.2, .0), (0, -.2), (0, -.4)]
    T([(x, y, -.06) for x, y in A], .27, 'purple', 14); S(0, -.84, -.06, .28, .28, .27, 'purple'); T([(x, y, .13) for x, y in A], .15, 'gold', 14); S(0, -.84, .13, .17, .17, .16, 'gold')
def face(): S(0, 0, 0, .92, .92, .86, 'gemy', sub=4); [S(q * .34, .2, .74, .13, .17, .1, 'black', sub=2) for q in (-1, 1)]; [S(q * .34 + .04, .28, .83, .045, .05, .03, 'glow', sub=1) for q in (-1, 1)]; T([(-.5, .48, .68), (-.32, .54, .72), (-.18, .48, .78)], .045, 'wood', 6); T([(.18, .6, .7), (.34, .7, .6), (.52, .62, .58)], .045, 'wood', 6); T([(-.12, -.22, .86), (.06, -.18, .88), (.26, -.24, .82)], .045, 'wood', 6); S(-.3, -.72, .66, .3, .2, .2, 'orange', rz=.2); T([(-.28, -.66, .74), (-.38, -.46, .8), (-.42, -.34, .8)], .1, 'orange', 8); T([(-.12, -.62, .8), (.14, -.54, .82), (.3, -.5, .8)], .09, 'orange', 8)
def tick(): X(0, 0, 0, 1.6, 1.6, .5, 'lime', .22, seg=4); T([(-.42, .0, .3), (-.12, -.34, .3), (.46, .4, .3)], .15, 'white', 12)
def clock(): L([(.78, 0), (.86, .06), (.86, .26), (.78, .32), (.68, .26), (0, .24)], 'orange', 44, M(0, -.12, -.16, tau / 4)); L([(.67, 0), (.6, .03), (0, .03)], 'white', 40, M(0, -.12, .09, tau / 4)); X(0, .82, 0, .22, .22, .2, 'gold', .04); X(0, .98, 0, .42, .16, .24, 'gold', .06); X(.62, .6, 0, .2, .2, .18, 'gold', .05, rz=-.75); T([(0, -.12, .18), (0, .34, .18)], .07, 'dark', 8); T([(0, -.12, .18), (.26, -.12, .18)], .07, 'red', 8); S(0, -.12, .2, .11, .11, .08, 'dark', sub=2)
def croc():
    S(0, .1, 0, .84, .6, .6, 'green', sub=4); [(S(q * .42, .62, .1, .28, .3, .26, 'green'), S(q * .42, .68, .3, .17, .2, .12, 'white', sub=2), S(q * .4, .68, .41, .085, .12, .06, 'black', sub=2), S(q * .22, .06, .98, .06, .05, .05, 'black', sub=1)) for q in (-1, 1)]; S(0, -.16, .46, .66, .32, .52, 'lime'); S(0, -.48, .3, .62, .22, .5, 'green'); [Pl(M(x, -.38, .82 - abs(x) * .4), [(-.08, .08), (.08, .08), (0, -.13)], .07, 'white', .01) for x in (-.42, -.21, 0, .21, .42)]
def magnet(): A = np.linspace(0, math.pi, 13); T([(-.55, -.6, 0), (-.55, .2, 0)] + [(-math.cos(a) * .55, .25 + math.sin(a) * .55, 0) for a in A] + [(.55, .2, 0), (.55, -.6, 0)], .25, 'red', 16); [L([(.27, 0), (.28, .03), (.28, .34), (.26, .37), (0, .37)], 'white', 20, M(x, -.92, 0)) for x in (-.55, .55)]; S(-.36, .68, .22, .15, .06, .05, 'glow', rz=.7, sub=2)
def bolt(): Pl(Matrix(), [(.22, 1.0), (-.56, -.14), (-.06, -.14), (-.26, -1.0), (.58, .22), (.1, .22), (.5, 1.0)], .3, 'orange', .07); Pl(M(.0, .0, .14, s=(.76, .8, 1)), [(.22, 1.0), (-.56, -.14), (-.06, -.14), (-.26, -1.0), (.58, .22), (.1, .22), (.5, 1.0)], .16, 'gemy', .05)
def star_(): gem_star(M(0, -.06, 0), 1.05, .42, 'gold', .54); gem_star(M(0, -.06, .1), .62, .36, 'gold2', .54)
# name: character, model, turn (x, y)
ICONS = {'gem': ('💎', lambda: cut(M(), 1, 'gemc', 'gemcd', 'gemcl'), .5, .35), 'soru': ('❓', qmark, .05, -.25), 'patla': ('💥', burst, 0, -.15), 'kafa': ('💀', skull, .05, -.25), 'kalp': ('❤', heart, 0, -.2), 'tac': ('👑', t.crown, .3, .2), 'para': ('🪙', coin, .05, -.4), 'yildiz': ('⭐', star_, 0, -.2), 'simsek': ('⚡', bolt, 0, -.25), 'ates': ('🔥', flame_, 0, 0), 'bomba': ('💣', bomba, 0, 0), 'miknatis': ('🧲', magnet, .1, -.3), 'mad1': ('🥇', lambda: medal(1, '#ffcf3a', '#f5a81e', '#ffe27a'), 0, -.2), 'mad2': ('🥈', lambda: medal(2, '#c9d4ee', '#97a5cc', '#eaf0ff'), 0, -.2), 'mad3': ('🥉', lambda: medal(3, '#e8975a', '#b8652e', '#ffbe8a'), 0, -.2), 'hediye': ('🎁', gift, .32, .6), 'kese': ('💰', sack, .1, -.1), 'dusun': ('🤔', face, 0, 0), 'tamam': ('✅', tick, .05, -.25), 'sure': ('⏱', clock, 0, -.25), 'timsah': ('🐊', croc, .15, -.35)}
for n, (ch, f, rx, ry) in ICONS.items():
    if ONLY and n not in ONLY: continue
    sc = start(); t.sc = sc; kit.R.seed(5); sky('#ffffff', '#b9b4e6', .75); pots(); P_('hotr', '#ff5a2a', '#e8301a', gl=.6); t.g = n; f(); o = join(n); bpy.context.view_layer.update()
    o.matrix_world = TO @ M(0, 0, 0, rx, ry) @ TO.inverted() @ o.matrix_world; bpy.context.view_layer.update(); B = [o.matrix_world @ Vector(v.co) for v in o.data.vertices]; I = [TO.inverted() @ v for v in B]; lo = [min(v[i] for v in I) for i in range(3)]; hi = [max(v[i] for v in I) for i in range(3)]; c = [(a + b) / 2 for a, b in zip(lo, hi)]; r = max(hi[0] - lo[0], hi[1] - lo[1]) / 2 * 1.03
    sun((-.5, .8, .9), '#fff4dc', 2.3, .25); sun((.9, .1, -.4), '#8fb4ff', 1.4, .3); sc.render.film_transparent = True; cam = bpy.data.cameras.new('c'); cam.type = 'ORTHO'; cam.ortho_scale = r * 2; e = bpy.data.objects.new('c', cam); sc.collection.objects.link(e); sc.camera = e; p, a = TO @ Vector((c[0], c[1], c[2] + 9)), TO @ Vector(c); e.location = p; e.rotation_euler = (a - p).to_track_quat('-Z', 'Y').to_euler()
    sc.render.resolution_x = sc.render.resolution_y = 256; sc.cycles.samples = 48; sc.cycles.use_denoising = True; sc.render.image_settings.file_format = 'OPEN_EXR'; sc.render.image_settings.color_mode = 'RGBA'; q = f'{OUT}/ic_{n}'; sc.render.filepath = q + '.exr'; bpy.ops.render.render(write_still=True)
    i = bpy.data.images.load(q + '.exr'); v = np.empty(256 * 256 * 4, 'f'); i.pixels.foreach_get(v); v = v.reshape(256, 256, 4)[::-1]; al = np.clip(v[..., 3:], 0, 1); rgb = kit.film(v[..., :3] / np.maximum(al, 1e-3), 1.05, 1.15); Image.fromarray(np.dstack([rgb, (al[..., 0] * 255 + .5).astype('u1')]), 'RGBA').save(q + '.png')
S_ = Image.new('RGB', (7 * 150, 3 * 150), '#2a1a5c')
for i, n in enumerate(ICONS):
    if os.path.exists(f'{OUT}/ic_{n}.png'): p = Image.open(f'{OUT}/ic_{n}.png'); S_.paste(p.resize((128, 128), 1), (i % 7 * 150 + 4, i // 7 * 150 + 11), p.resize((128, 128), 1)); k = p.resize((22, 22), 1); S_.paste(k, (i % 7 * 150 + 126, i // 7 * 150 + 122), k)
S_.save(f'{OUT}/icons.png')
if all(os.path.exists(f'{OUT}/ic_{n}.png') for n in ICONS) and not (ONLY and ONLY[0] != 'font'):
    # the font: empty outlines, one 112 px picture each (Safari, Chrome, Edge and Firefox all read sbix)
    from fontTools.fontBuilder import FontBuilder; from fontTools.ttLib import newTable; from fontTools.ttLib.tables._g_l_y_f import Glyph as G0; from fontTools.ttLib.tables.sbixStrike import Strike; from fontTools.ttLib.tables.sbixGlyph import Glyph as SG; from fontTools.pens.ttGlyphPen import TTGlyphPen
    PX = 112; U = 1024; order = ['.notdef', 'vs16'] + list(ICONS); f = FontBuilder(U, isTTF=True); f.setupGlyphOrder(order); f.setupCharacterMap({0xFE0F: 'vs16', **{ord(c): n for n, (c, *_) in ICONS.items()}})
    def box_():      # a box without area: gives the picture its place, draws nothing where pictures are not read
        p = TTGlyphPen(None); p.moveTo((0, -180)); p.lineTo((U, 844)); p.lineTo((0, -180)); p.closePath(); return p.glyph()
    f.setupGlyf({n: box_() if n in ICONS else G0() for n in order}); f.setupHorizontalMetrics({n: (0 if n == 'vs16' else U + 60, 0) for n in order}); f.setupHorizontalHeader(ascent=900, descent=-240); f.setupNameTable({'familyName': 'GZE', 'styleName': 'Regular'}); f.setupOS2(sTypoAscender=900, sTypoDescender=-240, usWinAscent=900, usWinDescent=240); f.setupPost()
    s = newTable('sbix'); s.version = 1; s.flags = 1; s.numStrikes = 1; k = Strike(ppem=PX, resolution=72); s.strikes = {PX: k}
    for n in order:
        if n in ICONS:
            b = io.BytesIO(); Image.open(f'{OUT}/ic_{n}.png').resize((PX, PX), Image.LANCZOS).quantize(128, method=Image.Quantize.FASTOCTREE, dither=Image.Dither.NONE).save(b, 'PNG', optimize=True); k.glyphs[n] = SG(glyphName=n, graphicType='png ', originOffsetX=3, originOffsetY=0, imageData=b.getvalue())
        else: k.glyphs[n] = SG(glyphName=n)
    f.font['sbix'] = s; f.font.flavor = 'woff2'; b = io.BytesIO(); f.font.save(b); d = b.getvalue(); root = pathlib.Path(__file__).resolve().parents[3]; name = f'a/{hashlib.sha1(d).hexdigest()[:12]}.woff2'; q = root / 'lib/ztext.js'; x = q.read_text(encoding='utf-8'); old = re.search(r"const ICONS = '(.*?)'", x)
    if not old: raise SystemExit("put a line const ICONS = ''; in lib/ztext.js first")
    if old[1] and old[1] != name: (root / old[1]).unlink(missing_ok=True)
    (root / name).write_bytes(d); q.write_text(x.replace(old[0], f"const ICONS = '{name}'"), encoding='utf-8'); print(name, len(d))
