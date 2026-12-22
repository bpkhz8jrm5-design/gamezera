#!/usr/bin/env python3
"""Keep the games light: shrink the embedded GLB models and drop pictures/models no game draws.
Run from the repo root. Every asset is as/<sha1 first 12>.txt (base64); a changed asset gets a new name."""
import base64, hashlib, io, json, os, re, struct
from PIL import Image

def read(h): return base64.b64decode(open(f'as/{h}.txt').read())
def write(b):
    h = hashlib.sha1(b).hexdigest()[:12]; open(f'as/{h}.txt', 'w').write(base64.b64encode(b).decode()); return h

def slim_glb(b, tex=512, drop_fingers=False, q=82):
    n = struct.unpack('<I', b[12:16])[0]; j = json.loads(b[20:20 + n]); B = b[28 + n:]
    if drop_fingers:   # toy hands: 40 finger channels per clip, never visible
        fing = {i for i, x in enumerate(j['nodes']) if re.search(r'Hand(Index|Middle|Ring|Pinky|Thumb)', x.get('name', ''))}
        for a in j['animations']:
            a['channels'] = [c for c in a['channels'] if c['target'].get('node') not in fing]
            used = sorted({c['sampler'] for c in a['channels']}); mp = {o: k for k, o in enumerate(used)}
            a['samplers'] = [a['samplers'][o] for o in used]
            for c in a['channels']: c['sampler'] = mp[c['sampler']]
    # only the base colour picture is used by the games' renderer
    keep = set()
    for m in j.get('materials', []):
        p = m.get('pbrMetallicRoughness', {}); t = p.get('baseColorTexture')
        for k in ('normalTexture', 'occlusionTexture', 'emissiveTexture'): m.pop(k, None)
        p.pop('metallicRoughnessTexture', None); m.pop('extensions', None)
        if t: keep.add(j['textures'][t['index']]['source'])
    acc_used = set()
    for me in j['meshes']:
        for p in me['primitives']:
            p['attributes'] = {k: v for k, v in p['attributes'].items() if k in ('POSITION', 'NORMAL', 'TEXCOORD_0', 'JOINTS_0', 'WEIGHTS_0')}
            acc_used |= set(p['attributes'].values()) | ({p['indices']} if 'indices' in p else set())
    for a in j.get('animations', []):
        for s in a['samplers']: acc_used |= {s['input'], s['output']}
    for s in j.get('skins', []):
        if 'inverseBindMatrices' in s: acc_used.add(s['inverseBindMatrices'])
    out = bytearray(); views = []; vmap = {}
    def add(raw, src):
        while len(out) % 4: out.append(0)
        v = {'buffer': 0, 'byteOffset': len(out), 'byteLength': len(raw)}
        for k in ('byteStride', 'target'):
            if src and k in src: v[k] = src[k]
        out.extend(raw); views.append(v); return len(views) - 1
    CS = {5120: 1, 5121: 1, 5122: 2, 5123: 2, 5125: 4, 5126: 4}; NC = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4, 'MAT4': 16}
    amap = {}; accs = []
    for i in sorted(acc_used):   # copy each accessor on its own, tightly packed
        a = dict(j['accessors'][i]); v = j['bufferViews'][a['bufferView']]; es = CS[a['componentType']] * NC[a['type']]; st = v.get('byteStride') or es
        o = v.get('byteOffset', 0) + a.get('byteOffset', 0); raw = B[o:o + a['count'] * es] if st == es else b''.join(B[o + k * st:o + k * st + es] for k in range(a['count']))
        key = (raw, a['componentType'], a['type'])
        if key not in vmap: vmap[key] = add(raw, None)
        a['bufferView'] = vmap[key]; a.pop('byteOffset', None); amap[i] = len(accs); accs.append(a)
    for me in j['meshes']:
        for p in me['primitives']:
            p['attributes'] = {k: amap[v] for k, v in p['attributes'].items()}
            if 'indices' in p: p['indices'] = amap[p['indices']]
    for a in j.get('animations', []):
        for s in a['samplers']: s['input'] = amap[s['input']]; s['output'] = amap[s['output']]
    for s in j.get('skins', []):
        if 'inverseBindMatrices' in s: s['inverseBindMatrices'] = amap[s['inverseBindMatrices']]
    for i, im in enumerate(j.get('images', [])):
        v = j['bufferViews'][im['bufferView']]; raw = B[v.get('byteOffset', 0):v.get('byteOffset', 0) + v['byteLength']]
        if i not in keep: raw = base64.b64decode('R0lGODlhAQABAIAAAAAAAP///yH5BAEAAAAALAAAAAABAAEAAAIBRAA7'); im['mimeType'] = 'image/gif'
        elif tex:
            p = Image.open(io.BytesIO(raw)); 
            if max(p.size) > tex: p = p.resize((tex, round(tex * p.height / p.width)), Image.LANCZOS)
            f = io.BytesIO(); p.convert('RGB').save(f, 'WEBP', quality=q, method=6)
            if len(f.getvalue()) < len(raw): raw = f.getvalue(); im['mimeType'] = 'image/webp'
        im['bufferView'] = add(raw, None)
    j['accessors'] = accs; j['bufferViews'] = views
    while len(out) % 4: out.append(0)
    j['buffers'] = [{'byteLength': len(out)}]; js = json.dumps(j, separators=(',', ':')).encode(); js += b' ' * (-len(js) % 4)
    return struct.pack('<4sII', b'glTF', 2, 28 + len(js) + len(out)) + struct.pack('<I4s', len(js), b'JSON') + js + struct.pack('<I4s', len(out), b'BIN\0') + bytes(out)

if __name__ == '__main__':
    CH = 'fabim pixie roxy volty rocco mango kira nova bassbot echo'.split(); PIX = 'data:image/gif;base64,R0lGODlhAQABAIAAAAAAAP///yH5BAEAAAAALAAAAAABAAEAAAIBRAA7'
    T = {f: open(f + '.html', encoding='utf-8').read() for f in 'blast bridge gift laser paint party puzzle rock snow wars'.split()}
    drop = {f: CH[:] for f in ('gift', 'laser', 'snow')}
    drop['gift'] += 'p_snowman p_xtree p_cabin p_pine p_srock p_cliff p_bridge p_fence p_xarena p_crates p_pedestal p_lantern'.split()
    drop['laser'] += 'p_station p_pillar p_asteroid p_lzfloor p_lzplat'.split(); drop['snow'] += ['p_igloo']
    for f, ks in drop.items():
        for k in ks: T[f] = re.sub(r'"%s": ?"@@GZA:\w+@@"(, ?)?' % k, '', T[f])
        T[f] = re.sub(r',\s*\};', '};', T[f])
    T['gift'] = T['gift'].replace('if (MD.p_xtree && MD.p_xtree.tex) for', 'for')
    # BLAST only ever plays Zera in the forest mine: the other heroes and arenas shrink to a dot
    t = T['blast']
    for k in CH: t = re.sub(r'("%s": ?(?:\{"src": ?)?")data:image/\w+;base64,@@GZA:\w+@@' % k, lambda m: m[1] + PIX, t)
    i = t.index('const AR'); e = t.index('\n', i); line = re.sub(r'data:image/\w+;base64,@@GZA:\w+@@', PIX, t[i:e]); T['blast'] = t[:i] + line + t[e:]
    for k in ('bz_cyan', 'bz_green', 'bz_purple'): T['party'] = re.sub(r'("%s": ?\{"src": ?")data:image/\w+;base64,@@GZA:\w+@@' % k, lambda m: m[1] + PIX, T['party'])
    seen = {}
    for f in T:
        for m in set(re.findall(r'"(blaze|p_\w+)": ?"@@GZA:(\w+)@@"', T[f])):
            k, h = m
            if h not in seen: a = read(h); b = slim_glb(a, 1024 if k == 'blaze' else 512, k == 'blaze'); seen[h] = write(b) if len(b) < len(a) * .97 else h; print(k, len(a) // 1024, '->', len(b) // 1024, 'KB', seen[h])
            T[f] = T[f].replace(h, seen[h])
    for f, t in T.items(): open(f + '.html', 'w', encoding='utf-8').write(t)
    allt = ''.join(open(x, encoding='utf-8').read() for x in os.listdir('.') + ['lib/' + y for y in os.listdir('lib')] if x.endswith(('.html', '.js')))
    for x in os.listdir('as'):
        if x[:-4] not in allt: os.remove('as/' + x)
