"""Workshop for the game arenas: rounded parts, painted materials, light baking and export.
An arena script (gift.py ...) builds its place from these parts. Coordinates are the game's own: x right, y up, z toward the camera.

The light is worked out once by Cycles and stored in pictures, so a phone only has to draw a textured mesh.
  ground  -> photographed from straight above (camera(...)), any amount of detail is free
  props   -> baked into one picture (bake(...)), exported as one mesh per name"""
import bpy, bmesh, math, os, sys, random, json, hashlib, pathlib
import numpy as np
from mathutils import Matrix, Vector, Euler, noise
from PIL import Image
R = random.Random(7)
sc = None; MATS = {}; PARTS = {}; ROOT = pathlib.Path(__file__).resolve().parents[3]
TO = Matrix(((1, 0, 0, 0), (0, 0, -1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))          # game space -> Blender

def start():
    global sc
    bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'
    sc.view_settings.view_transform = 'Raw'; sc.cycles.max_bounces = 5; sc.cycles.diffuse_bounces = 3; sc.cycles.sample_clamp_indirect = 4; sc.cycles.caustics_reflective = sc.cycles.caustics_refractive = False
    MATS.clear(); PARTS.clear(); return sc
def lin(h): c = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]; return [v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4 for v in c]
def M(x=0, y=0, z=0, rx=0, ry=0, rz=0, s=1):
    """place in game space; turns are applied z, x, y like three.js 'YXZ'"""
    S = Matrix.Diagonal((*((s,) * 3 if not hasattr(s, '__len__') else s), 1))
    return Matrix.Translation((x, y, z)) @ Matrix.Rotation(ry, 4, 'Y') @ Matrix.Rotation(rx, 4, 'X') @ Matrix.Rotation(rz, 4, 'Z') @ S

# ---------------------------------------------------------------- materials
class N:
    def __init__(s, m): s.t = m.node_tree; s.n = s.t.nodes; s.l = s.t.links
    def add(s, kind, inp=None, **kw):
        n = s.n.new('ShaderNode' + kind)
        for k, v in kw.items(): setattr(n, k, v)
        for k, v in (inp or {}).items():
            if isinstance(v, bpy.types.NodeSocket): s.l.new(v, n.inputs[k])
            else: n.inputs[k].default_value = v
        return n
    def mix(s, f, a, b, mode='MIX'):
        n = s.n.new('ShaderNodeMix'); n.data_type = 'RGBA'; n.blend_type = mode
        for i, v in ((0, f), (6, a), (7, b)):
            if isinstance(v, bpy.types.NodeSocket): s.l.new(v, n.inputs[i])
            else: n.inputs[i].default_value = v if i == 0 else (*v[:3], 1)
        return n.outputs[2]
    def ramp(s, f, a, b): return s.add('MapRange', {0: f, 1: a, 2: b}, clamp=True, interpolation_type='SMOOTHSTEP').outputs[0]
    def math(s, op, a, b=0): return s.add('Math', {0: a, 1: b}, operation=op).outputs[0]

def mat(name, color, color2=None, kind='plain', snow=0, rough=.75, glow=0, spec=.25, sub=0, scale=1, snowc='#f4f7ff', flakes=2.6):
    """kind: plain, wood (grain along the part), stone, cloth, snow, ice. snow = how much lies on everything that faces up (0..1)"""
    m = bpy.data.materials.new(name); m.use_nodes = True; k = N(m); k.n.clear(); c = lin(color); c2 = lin(color2) if color2 else [v * .55 for v in c]
    loc = k.add('Attribute', attribute_name='loc').outputs['Vector']; rnd = k.add('Attribute', attribute_name='rnd').outputs['Fac']; geo = k.add('NewGeometry'); pos = geo.outputs['Position']; up = k.add('SeparateXYZ', {0: geo.outputs['Normal']}).outputs[2]; bump = None; bs, bd = .5, .05
    big = k.add('TexNoise', {'Vector': pos, 'Scale': 1.3 * scale, 'Detail': 3}).outputs[0]
    if kind == 'wood':
        v = k.add('Mapping', {'Vector': loc, 'Scale': (1.6, 16, 16)}).outputs[0]; g = k.add('TexNoise', {'Vector': v, 'Scale': 1.6 * scale, 'Detail': 5, 'Distortion': 1.2}).outputs[0]
        ln = k.add('TexNoise', {'Vector': k.add('Mapping', {'Vector': loc, 'Scale': (.7, 42, 42)}).outputs[0], 'Scale': 1.5 * scale, 'Detail': 2}).outputs[0]
        col = k.mix(k.ramp(g, .34, .68), c2, c); col = k.mix(k.math('MULTIPLY', k.ramp(ln, .56, .7), .45), col, [v * .4 for v in c2]); bump = g; bd = .035
    elif kind == 'stone':
        vo = k.add('TexNoise', {'Vector': pos, 'Scale': 5 * scale, 'Detail': 8, 'Roughness': .62}).outputs[0]; col = k.mix(k.ramp(vo, .28, .74), c2, c); bump = vo; bd = .09
    elif kind == 'cloth':
        g = k.add('TexNoise', {'Vector': pos, 'Scale': 26 * scale, 'Detail': 3}).outputs[0]; col = k.mix(k.ramp(big, .3, .7), [v * .86 for v in c], c); bump = g; bd = .02
    elif kind == 'snow':
        g = k.add('TexNoise', {'Vector': pos, 'Scale': 3.4 * scale, 'Detail': 9, 'Roughness': .6}).outputs[0]; col = k.mix(k.ramp(big, .35, .65), c2 if color2 else [v * .93 for v in c], c); bump = g; bd = .1; bs = .5
    elif kind == 'ice':
        warp = k.add('VectorMath', {0: pos, 1: k.add('VectorMath', {0: k.add('TexNoise', {'Vector': pos, 'Scale': 1.3, 'Detail': 4}).outputs[1], 'Scale': 1.1}, operation='SCALE').outputs[0]}, operation='ADD').outputs[0]
        v1 = k.add('TexVoronoi', {'Vector': warp, 'Scale': .62 * scale}, feature='DISTANCE_TO_EDGE').outputs[0]; v2 = k.add('TexVoronoi', {'Vector': warp, 'Scale': 1.7 * scale}, feature='DISTANCE_TO_EDGE').outputs[0]
        cl = k.add('TexNoise', {'Vector': pos, 'Scale': 1.6 * scale, 'Detail': 6, 'Distortion': 1}).outputs[0]
        col = k.mix(k.ramp(cl, .35, .7), c2, c); col = k.mix(k.math('MULTIPLY', k.math('SUBTRACT', 1, k.ramp(v1, 0, .02)), .8), col, (.9, .97, 1)); col = k.mix(k.math('MULTIPLY', k.math('SUBTRACT', 1, k.ramp(v2, 0, .014)), k.ramp(cl, .45, .7)), col, (.85, .95, 1))
    else: col = k.mix(k.ramp(big, .3, .7), [v * .9 for v in c], c)
    # every part a little lighter or darker than its neighbour
    col = k.mix(1, col, k.add('CombineColor', {i: k.add('MapRange', {0: rnd, 1: 0, 2: 1, 3: .82, 4: 1.14}).outputs[0] for i in range(3)}).outputs[0], 'MULTIPLY')
    nrm = k.add('Bump', {'Height': bump, 'Strength': bs, 'Distance': bd}).outputs[0] if bump else None
    if snow:
        sn = k.add('TexNoise', {'Vector': pos, 'Scale': flakes, 'Detail': 5}).outputs[0]; w = k.math('ADD', up, k.math('MULTIPLY', k.math('SUBTRACT', sn, .5), 1.1)); f = k.ramp(w, 1.12 - snow * .75, 1.24 - snow * .75); col = k.mix(f, col, lin(snowc))
    b = k.add('BsdfPrincipled', {'Base Color': col, 'Roughness': rough, 'Specular IOR Level': spec})
    if sub: b.inputs['Subsurface Weight'].default_value = sub; b.inputs['Subsurface Radius'].default_value = (.5, .7, 1); b.inputs['Subsurface Scale'].default_value = .12
    if nrm: k.l.new(nrm, b.inputs['Normal'])
    if glow: k.l.new(col, b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = glow
    k.l.new(b.outputs[0], k.add('OutputMaterial').inputs[0]); MATS[name] = MATS[m.name] = m; m.diffuse_color = (*c, 1); return m

# ---------------------------------------------------------------- parts
def put(bm, m, material, group='static', smooth=True, sharp=.6):
    """a finished bmesh (in its own space) goes into the scene"""
    me = bpy.data.meshes.new('p'); bm.normal_update(); bm.to_mesh(me); bm.free(); n = len(me.vertices)
    co = np.empty(n * 3, 'f'); me.vertices.foreach_get('co', co); s = m.to_scale(); q = co.reshape(-1, 3) * np.array(s)
    if s[1] > s[0] and s[1] >= s[2]: q = q[:, [1, 0, 2]]
    elif s[2] > s[0]: q = q[:, [2, 1, 0]]
    ext = np.ptp(q, axis=0)
    if len(q) and ext.argmax() != 0: a = int(ext.argmax()); q = q[:, [a] + [i for i in range(3) if i != a]]
    q = q + np.array([R.uniform(0, 50) for _ in range(3)]); a = me.attributes.new('loc', 'FLOAT_VECTOR', 'POINT'); a.data.foreach_set('vector', q.astype('f').ravel())
    a = me.attributes.new('rnd', 'FLOAT', 'POINT'); a.data.foreach_set('value', np.full(n, R.random(), 'f'))
    me.transform(TO @ m)
    if m.determinant() < 0: me.flip_normals()
    if smooth: me.shade_smooth(); me.set_sharp_from_angle(angle=sharp)
    if isinstance(material, str) and material[0] == '#' and material not in MATS: mat(material, material, material)     # a plain colour needs no name
    me.materials.append(MATS[material] if isinstance(material, str) else material); o = bpy.data.objects.new(group, me); sc.collection.objects.link(o); PARTS.setdefault(group, []).append(o); return o
def box(m, size, material, r=.03, group='static', seg=1, wob=0):
    """a box with rounded edges; size = full lengths"""
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1); 
    for v in bm.verts: v.co = Vector((v.co.x * size[0], v.co.y * size[1], v.co.z * size[2])) + Vector([R.uniform(-wob, wob) for _ in range(3)])
    r = min(r, min(size) * .45)
    if r > 0: bmesh.ops.bevel(bm, geom=bm.edges[:], offset=r, segments=seg, profile=.5, affect='EDGES')
    return put(bm, m, material, group)
def lathe(m, prof, material, n=16, group='static', f=None, cap=True, sharp=.6):
    """turned around y; prof = [(radius, height)...] from bottom to top; f(angle, height) scales the radius"""
    bm = bmesh.new(); rows = []
    for r, y in prof:
        if r <= 1e-5: rows.append([bm.verts.new((0, y, 0))] * n); continue
        rows.append([bm.verts.new((math.sin(i / n * math.tau) * r * (f(i / n * math.tau, y) if f else 1), y, math.cos(i / n * math.tau) * r * (f(i / n * math.tau, y) if f else 1))) for i in range(n)])
    for a, b in zip(rows, rows[1:]):
        for i in range(n):
            j = (i + 1) % n; q = [a[i], a[j], b[j], b[i]]; q = list(dict.fromkeys(q))
            if len(q) > 2: bm.faces.new(q)
    if cap:
        if len(set(rows[0])) > 2: bm.faces.new(rows[0][::-1])
        if len(set(rows[-1])) > 2: bm.faces.new(rows[-1])
    return put(bm, m, material, group, sharp=sharp)
def ball(m, material, group='static', sub=2, wob=0, flat=None):
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=1); s = Vector([R.uniform(0, 99) for _ in range(3)])
    for v in bm.verts:
        if wob: v.co *= 1 + wob * noise.noise(v.co * 1.4 + s) * 1.6
        if flat is not None and v.co.y < flat: v.co.y = flat
    return put(bm, m, material, group, sharp=1.2)
def tube(pts, r, material, group='static', n=8, m=None, taper=None, closed=False):
    """a round bar through points; r = radius, taper(u) scales it"""
    P = [Vector(p) for p in pts]; bm = bmesh.new(); rows = []; L = len(P); prev = None
    for i, p in enumerate(P):
        a, b = (P[(i - 1) % L], P[(i + 1) % L]) if closed else (P[max(0, i - 1)], P[min(L - 1, i + 1)]); d = (b - a).normalized(); u = prev if prev and abs(prev.dot(d)) < .95 else (Vector((0, 1, 0)) if abs(d.y) < .9 else Vector((1, 0, 0))); u = (u - d * u.dot(d)).normalized(); prev = u; w = d.cross(u); k = r * (taper(i / max(1, L - 1)) if taper else 1)
        rows.append([bm.verts.new(p + (u * math.cos(j / n * math.tau) + w * math.sin(j / n * math.tau)) * k) for j in range(n)])
    pairs = list(zip(rows, rows[1:])) + ([(rows[-1], rows[0])] if closed else [])
    for a, b in pairs:
        for j in range(n): bm.faces.new([a[j], a[(j + 1) % n], b[(j + 1) % n], b[j]])
    if not closed: bm.faces.new(rows[0][::-1]); bm.faces.new(rows[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); return put(bm, m or Matrix(), material, group, sharp=1)
def plate(m, pts, depth, material, group='static', r=.02):
    """a flat outline (x, y) given thickness along z, with a soft rim"""
    bm = bmesh.new(); f = bm.faces.new([bm.verts.new((x, y, -depth / 2)) for x, y in pts]); e = bmesh.ops.extrude_face_region(bm, geom=[f]); 
    for v in e['geom']:
        if isinstance(v, bmesh.types.BMVert): v.co.z += depth
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    if r: bmesh.ops.bevel(bm, geom=[e for e in bm.edges if len(e.link_faces) == 2 and e.calc_face_angle(0) > .5], offset=r, segments=1, affect='EDGES')
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4]); return put(bm, m, material, group, sharp=.5)
def star(r0=1, r1=.45, n=5): return [(math.sin(i / n * math.pi) * (r1 if i % 2 else r0), math.cos(i / n * math.pi) * (r1 if i % 2 else r0)) for i in range(n * 2)]
def lamp(x, y, z, color, power, r=.15):
    l = bpy.data.lights.new('l', 'POINT'); l.color = lin(color); l.energy = power; l.shadow_soft_size = r; o = bpy.data.objects.new('l', l); o.location = TO @ Vector((x, y, z)); sc.collection.objects.link(o); return o
def sun(frm, color, power, soft=.06):
    l = bpy.data.lights.new('sun', 'SUN'); l.color = lin(color); l.energy = power; l.angle = soft; o = bpy.data.objects.new('sun', l); o.rotation_euler = (TO @ Vector(frm)).to_track_quat('Z', 'Y').to_euler(); sc.collection.objects.link(o); return o
def sky(top, low, power=1):
    w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; k = N(w); k.n.clear(); d = k.add('TexCoord').outputs['Generated']; z = k.add('SeparateXYZ', {0: d}).outputs[2]
    bg = k.add('Background', {0: k.mix(k.ramp(z, -.1, .7), lin(low), lin(top)), 1: power}); k.l.new(bg.outputs[0], k.add('OutputWorld').inputs[0])

# ---------------------------------------------------------------- out of Blender
def film(a, exposure=1, sat=1.08, burn=.6):
    """linear light -> picture: soft shoulder, slightly richer colours; returns uint8"""
    a = np.maximum(a[..., :3], 0) * exposure; m = a.max(-1, keepdims=True); k = np.clip((m - 1.1) / 4, 0, 1) * burn; a = a * (1 - k) + m * np.array([1, .92, .72], 'f') * k      # what is far too bright goes warm white, not neon
    g = a @ np.array([.2126, .7152, .0722], 'f'); a = np.maximum(g[..., None] + (a - g[..., None]) * sat, 0)
    a = np.where(a < .55, a, .55 + .45 * (1 - np.exp(-(np.maximum(a, .55) - .55) / .45))); a = np.where(a <= .0031308, a * 12.92, 1.055 * np.maximum(a, 1e-9) ** (1 / 2.4) - .055); return (np.clip(a, 0, 1) * 255 + .5).astype('u1')
def _px(img): a = np.empty(img.size[0] * img.size[1] * 4, 'f'); img.pixels.foreach_get(a); return a.reshape(img.size[1], img.size[0], 4)[::-1]
def camera(x0, x1, z0, z1, w, samples, hide, out, front=None):
    """photograph the ground from straight above, or a wall from the front (front = z of the camera, z0 and z1 are then its top and bottom); objects in hide still throw shadows and colour but are not seen. Returns linear pixels, top row = z0"""
    c = bpy.data.cameras.new('c'); c.type = 'ORTHO'; c.ortho_scale = max(x1 - x0, abs(z1 - z0)); c.clip_end = 200; o = bpy.data.objects.new('c', c); o.location = ((x0 + x1) / 2, -(z0 + z1) / 2, 60) if front is None else ((x0 + x1) / 2, -front, (z0 + z1) / 2); o.rotation_euler = (0 if front is None else math.pi / 2, 0, 0); sc.collection.objects.link(o); sc.camera = o
    for h in hide: h.visible_camera = False
    sc.render.resolution_x = w; sc.render.resolution_y = round(w * abs(z1 - z0) / (x1 - x0)); sc.render.resolution_percentage = 100; sc.cycles.samples = samples; sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = .035; sc.cycles.use_denoising = True
    sc.render.image_settings.file_format = 'OPEN_EXR'; sc.render.filepath = out; bpy.ops.render.render(write_still=True); i = bpy.data.images.load(out if out.endswith('.exr') else out + '.exr'); i.colorspace_settings.name = 'Non-Color'; a = _px(i).copy(); bpy.data.images.remove(i)
    for h in hide: h.visible_camera = True
    return a
def join(group):
    L = PARTS.pop(group, []); bpy.ops.object.select_all(action='DESELECT')
    for o in L: o.select_set(True)
    bpy.context.view_layer.objects.active = L[0]
    if len(L) > 1: bpy.ops.object.join()
    o = bpy.context.view_layer.objects.active; o.name = o.data.name = group; return o
VIEW = [Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e))) for a in (-.9, -.45, 0, .45, .9) for e in (.2, .6, 1.1)]
def card(name, pts, uv):
    """a flat sheet that carries a photograph: pts and uv corner by corner in game space (v counts from the top)"""
    me = bpy.data.meshes.new(name); me.from_pydata([TO @ Vector(p) for p in pts], [], [tuple(range(len(pts)))]); u = me.uv_layers.new(name='UVMap')
    for i, (a, b) in enumerate(uv): u.data[i].uv = (a, 1 - b)
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.triangulate(bm, faces=bm.faces[:]); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); return o
def look(pos, at, fov, out, w=1280, h=720, exp=1, samples=40, tall=1):
    """a quick picture from the game's camera. tall: the same view goes on below, so many times as high"""
    c = bpy.data.cameras.new('v'); o = bpy.data.objects.new('v', c); sc.collection.objects.link(o); sc.camera = o; c.sensor_fit = 'VERTICAL'; c.angle = 2 * math.atan(math.tan(math.radians(fov / 2)) * tall); c.shift_y = (1 - tall) / 2 / tall; h = int(h * tall); p, a = TO @ Vector(pos), TO @ Vector(at); o.location = p; o.rotation_euler = (a - p).to_track_quat('-Z', 'Y').to_euler()
    sc.render.resolution_x, sc.render.resolution_y = w, h; sc.cycles.samples = samples; sc.cycles.use_denoising = True; sc.render.image_settings.file_format = 'OPEN_EXR'; sc.render.filepath = out + '.exr'; bpy.ops.render.render(write_still=True); i = bpy.data.images.load(out + '.exr'); Image.fromarray(film(_px(i), exp)).save(out + '.png')
def cull(o, floor=.0):
    """the camera always looks from the front and from above: faces it can never see are dropped"""
    bm = bmesh.new(); bm.from_mesh(o.data); bm.normal_update(); bmesh.ops.delete(bm, geom=[f for f in bm.faces if max(f.normal.dot(v) for v in VIEW) < .02 or max(v.co.z for v in f.verts) < floor], context='FACES'); bm.to_mesh(o.data); bm.free()
def bake(objs, size, samples, margin=.0012, kind='COMBINED', weight=None):
    """one shared picture for all objs. weight(name) = share of the picture for that object. Returns linear pixels"""
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs: o.select_set(True); o.data.uv_layers.new(name='UVMap') if not o.data.uv_layers else 0
    bpy.context.view_layer.objects.active = objs[0]; bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=1.1, island_margin=0, area_weight=0, correct_aspect=True, scale_to_bounds=False); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.average_islands_scale()
    if weight:
        bpy.ops.object.mode_set(mode='OBJECT')
        for o in objs: u = o.data.uv_layers[0].data; a = np.empty(len(u) * 2, 'f'); u.foreach_get('uv', a); a *= weight(o.name); u.foreach_set('uv', a)
        bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT')
    bpy.ops.uv.pack_islands(margin=margin, rotate=True, scale=True, margin_method='FRACTION', shape_method='AABB'); bpy.ops.object.mode_set(mode='OBJECT')
    img = bpy.data.images.new('bake', size, size, float_buffer=True, alpha=True); img.generated_color = (0, 0, 0, 0); ms = {m for o in objs for m in o.data.materials}
    for m in ms: n = m.node_tree.nodes.new('ShaderNodeTexImage'); n.image = img; m.node_tree.nodes.active = n
    sc.cycles.samples = samples; sc.cycles.use_adaptive_sampling = False; sc.cycles.use_denoising = False; b = sc.render.bake; b.margin = 0; b.use_clear = True; b.use_pass_glossy = False; b.use_pass_transmission = False
    bpy.ops.object.bake(type=kind, pass_filter={'EMIT', 'DIRECT', 'INDIRECT', 'COLOR', 'DIFFUSE'} if kind == 'COMBINED' else set()); a = _px(img).copy(); bpy.data.images.remove(img); return a
def tidy(a, noise_=0.06):
    """less grain (edge-aware, only inside the baked patches), then colours run past the seams so no dark lines show"""
    from scipy import ndimage as nd
    k = a[..., 3] > .5; c = a[..., :3].copy(); 
    if noise_:
        lg = np.log(np.maximum(c, 1e-4)); out = np.zeros_like(c); W = np.zeros(k.shape, 'f')
        for dy in range(-2, 3):
            for dx in range(-2, 3):
                s = np.roll(lg, (dy, dx), (0, 1)); ks = np.roll(k, (dy, dx), (0, 1)); d = ((s - lg) ** 2).sum(-1); w = np.exp(-d / (2 * noise_ ** 2) - (dx * dx + dy * dy) / 4) * ks; out += np.roll(c, (dy, dx), (0, 1)) * w[..., None]; W += w
        c = np.where(k[..., None], out / np.maximum(W, 1e-6)[..., None], c)
    i = nd.distance_transform_edt(~k, return_distances=False, return_indices=True); return c[i[0], i[1]]
def store(u8, ext='webp', q=86):
    """content-addressed picture in a/"""
    import io; b = io.BytesIO(); Image.fromarray(u8).save(b, 'WEBP', quality=q, method=6); return keep(b.getvalue(), ext)
def keep(data, ext):
    p = ROOT / f'a/{hashlib.sha1(data).hexdigest()[:12]}.{ext}'; p.write_bytes(data); print('wrote', p.name, len(data) >> 10, 'KB'); return f'a/{p.name}'
def shade(o, samples=64, strength=.8, dist=1.2):
    """moving things are lit by the game: only the soft dirt in their creases and their paint go into the corners (vertex colours)"""
    me = o.data; bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o; hid = [x for x in sc.objects if x is not o and not x.hide_render]
    for x in hid: x.hide_render = True
    sc.cycles.samples = samples; sc.render.bake.target = 'VERTEX_COLORS'; L = {}
    for kind in ('AO', 'DIFFUSE'):
        a = me.color_attributes.new(kind, 'FLOAT_COLOR', 'CORNER'); me.color_attributes.active_color = a; bpy.ops.object.bake(type=kind, pass_filter={'COLOR'} if kind == 'DIFFUSE' else set()); v = np.empty(len(a.data) * 4, 'f'); a.data.foreach_get('color', v); L[kind] = v.reshape(-1, 4)[:, :3].copy()
    sc.render.bake.target = 'IMAGE_TEXTURES'
    for x in hid: x.hide_render = False
    ao = 1 - strength * (1 - np.clip(L['AO'], 0, 1)); c = L['DIFFUSE'] * ao
    for n in ('AO', 'DIFFUSE'): me.color_attributes.remove(me.color_attributes[n])
    a = me.color_attributes.new('Color', 'FLOAT_COLOR', 'CORNER'); a.data.foreach_set('color', np.concatenate([c, np.ones((len(c), 1))], 1).astype('f').ravel()); me.color_attributes.active_color = a; me.color_attributes.render_color_index = 0
def export(objs, path, colors=False):
    m = bpy.data.materials.new('out'); 
    for o in objs:
        o.data.materials.clear(); o.data.materials.append(m)
        for n in ('loc', 'rnd'):
            if n in o.data.attributes: o.data.attributes.remove(o.data.attributes[n])
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs: o.select_set(True)
    bpy.ops.export_scene.gltf(filepath=path, export_format='GLB', use_selection=True, export_materials='PLACEHOLDER', export_yup=True, export_apply=True, export_normals=colors or path.endswith('_n.glb'), export_vertex_color='ACTIVE' if colors else 'NONE', export_all_vertex_colors=False, export_animations=False, export_skins=False, export_morph=False)
    print(path, os.path.getsize(path) >> 10, 'KB', sum(len(p.vertices) - 2 for o in objs for p in o.data.polygons), 'tris')

# ---------------------------------------------------------------- one light for many hours (Party): sun and sky are worked out apart
def rebake(objs, size, samples):
    """bakes objs once more into the same places as the last bake()"""
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs: o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]; img = bpy.data.images.new('bake', size, size, float_buffer=True, alpha=True); img.generated_color = (0, 0, 0, 0)
    for m in {m for o in objs for m in o.data.materials}: m.node_tree.nodes.active.image = img
    sc.cycles.samples = samples; bpy.ops.object.bake(type='COMBINED', pass_filter={'EMIT', 'DIRECT', 'INDIRECT', 'COLOR', 'DIFFUSE'}); a = _px(img).copy(); bpy.data.images.remove(img); return a
def shine(sun_on, sky_on):
    for o in sc.objects:
        if o.type == 'LIGHT' and o.data.type == 'SUN': o.hide_render = not sun_on
    for n in sc.world.node_tree.nodes:
        if n.type == 'BACKGROUND': n['full'] = n.get('full', n.inputs[1].default_value); n.inputs[1].default_value = n['full'] if sky_on else 0
def thin(o, tris):
    """fewer triangles for a mesh whose light is baked: small bevels go first"""
    n = sum(len(p.vertices) - 2 for p in o.data.polygons); d = o.modifiers.new('d', 'DECIMATE'); d.ratio = min(1, tris / n); d.use_collapse_triangulate = True; bpy.context.view_layer.objects.active = o; bpy.ops.object.modifier_apply(modifier='d'); print(o.name, n, '->', len(o.data.polygons), 'tris')
LUM = np.array([.2126, .7152, .0722], 'f')
def daylight(sky_, sun_, exp, sat=1.08):
    """picture of both lights together; its fourth channel says how much of it came from the sun, so the game can change the hour"""
    a, b = sky_[..., :3] @ LUM, sun_[..., :3] @ LUM; s = b / np.maximum(a + b, 1e-5); return np.concatenate([film(sky_[..., :3] + sun_[..., :3], exp, sat, 0), (55 + 200 * np.clip(s, 0, 1) + .5).astype('u1')[..., None]], -1)
def store2(u8, q=82):
    """like store(), for a picture with a fourth channel: the channel lies under the picture, both get lossy compression"""
    h, w = u8.shape[:2]; s = np.asarray(Image.fromarray(u8[..., 3]).resize((w // 2, h // 2), Image.BOX)); t = np.zeros((h // 2, w), 'u1'); t[:, :w // 2] = s; return store(np.concatenate([u8[..., :3], np.repeat(t[..., None], 3, -1)], 0), q=q)
def binary(models, path):
    """models = {name: (object, origin)} as one small file: positions 16 bit in their own box, places in the picture 16 bit, glow and paint 8 bit"""
    import struct; H = {}; D = bytearray(); GL = lambda m: (m.get('glow', 0), m.get('paint', 0))
    for name, (o, at) in models.items():
        me = o.data; me.calc_loop_triangles(); n = len(me.loops); u = np.empty(n * 2, 'f'); me.uv_layers[0].data.foreach_get('uv', u); u = u.reshape(-1, 2); vi = np.empty(n, 'i'); me.loops.foreach_get('vertex_index', vi); co = np.empty(len(me.vertices) * 3, 'f'); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3); p = np.stack([co[:, 0], co[:, 2], -co[:, 1]], 1)[vi] - np.array(at, 'f')
        fm = np.empty(len(me.polygons), 'i'); me.polygons.foreach_get('material_index', fm); lt = np.empty(len(me.polygons), 'i'); me.polygons.foreach_get('loop_total', lt); g = np.array([GL(m) for m in me.materials] or [(0, 0)])[np.repeat(fm, lt)]
        lo, hi = p.min(0), p.max(0); q = np.concatenate([np.round((p - lo) / np.maximum(hi - lo, 1e-6) * 65535), np.round(np.clip(np.stack([u[:, 0], 1 - u[:, 1]], 1), 0, 1) * 65535), np.round(g * 255)], 1).astype('i'); V, inv = np.unique(q, axis=0, return_inverse=True); inv = inv.ravel(); tl = np.empty(len(me.loop_triangles) * 3, 'i'); me.loop_triangles.foreach_get('loops', tl); I = inv[tl]
        # vertices in the order in which the triangles use them
        _, f = np.unique(I, return_index=True); order = I[np.sort(f)]; back = np.empty(len(V), 'i'); back[order] = np.arange(len(order)); V = V[order]; I = back[I]; assert len(V) < 65536, name
        while len(D) % 4: D.append(0)
        H[name] = [len(D), len(V), len(I), [round(float(v), 4) for v in lo], [round(float(v), 4) for v in hi]]; D += V[:, :5].astype('<u2').tobytes() + V[:, 5:].astype('u1').tobytes() + I.astype('<u2').tobytes()
    j = json.dumps(H, separators=(',', ':')).encode(); j += b' ' * (-len(j) % 4); pathlib.Path(path).write_bytes(struct.pack('<I', len(j)) + j + bytes(D)); print(path, len(D) >> 10, 'KB', sum(h[2] for h in H.values()) // 3, 'tris')
