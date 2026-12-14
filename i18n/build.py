#!/usr/bin/env python3
"""Build ../gz-i18n.js from engine.js + dict.tsv.
dict.tsv: one entry per line: turkish<TAB>english<TAB>portuguese. '//' starts a comment line.
'<e>' means empty. '#' inside a phrase stands for any number, '{}' for any text (names)."""
import json, os, sys
here = os.path.dirname(os.path.abspath(__file__))
rows, seen = [], {}
for ln, line in enumerate(open(os.path.join(here, 'dict.tsv'), encoding='utf-8'), 1):
    line = line.rstrip('\n')
    if not line.strip() or line.startswith('//'):
        continue
    p = line.split('\t')
    if len(p) != 3 or not all(x.strip() for x in p):
        sys.exit(f'dict.tsv:{ln}: need 3 non-empty tab-separated columns: {line!r}')
    p = [x.strip() for x in p]
    p = [' ' if x == '<e>' else x for x in p]  # <e> = translate to (almost) nothing
    if p[0] in seen and seen[p[0]] != p:
        print(f'warning dict.tsv:{ln}: duplicate turkish key {p[0]!r}', file=sys.stderr)
    seen[p[0]] = p
    rows.append(p)
import re
imgs = {}
srcs = {}
for ln, line in enumerate(open(os.path.join(here, 'images.tsv'), encoding='utf-8'), 1):
    line = line.rstrip('\n')
    if not line.strip() or line.startswith('//'):
        continue
    f, key, style, *txt = line.split('\t')
    if len(txt) != 3:
        sys.exit(f'images.tsv:{ln}: need 6 columns')
    if f not in srcs:
        srcs[f] = open(os.path.join(here, '..', f + '.html'), encoding='utf-8').read()
        # base64 payloads live in ../as/<hash>.txt; put them back to find the image
        srcs[f] = re.sub(r'@@GZA:([0-9a-f]+)@@', lambda m: open(os.path.join(here, '..', 'as', m.group(1) + '.txt')).read(), srcs[f])
    m = re.search(r'"%s": *\{[^{}]*?"src": *"(data:image/[a-z]+;base64,[A-Za-z0-9+/=]+)"' % re.escape(key), srcs[f])
    if not m:
        sys.exit(f'images.tsv:{ln}: asset {key} not found in {f}.html')
    uri = m.group(1)
    fp = '%d:%s' % (len(uri), uri[-48:-8])
    own = [i for i, t in enumerate(txt) if t.startswith('=')]
    import base64, io
    from PIL import Image
    w, h = Image.open(io.BytesIO(base64.b64decode(uri.split(',', 1)[1]))).size
    imgs[fp] = {'w': w, 'h': h, 'c': style.split(','), 'o': own[0] if own else -1, 't': [t.lstrip('=') for t in txt]}
eng = open(os.path.join(here, 'engine.js'), encoding='utf-8').read()
js = eng.replace('/*DICT*/[]', json.dumps(rows, ensure_ascii=False, separators=(',', ':')))
js = js.replace('/*IMGS*/{}', json.dumps(imgs, ensure_ascii=False, separators=(',', ':')))
open(os.path.join(here, '..', 'gz-i18n.js'), 'w', encoding='utf-8').write(js)
print(f'gz-i18n.js: {len(rows)} entries, {len(imgs)} images, {len(js)//1024} KB')
