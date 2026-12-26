"""stores what snow.py and snow_sprites.py made as webp in a/ and writes names, crystals, ledges and the colour under the upright pictures into snow.html.   python snow_put.py places_dir sprites_dir"""
import sys, json, re, pathlib, hashlib, io; import numpy as np; from PIL import Image
P, S = map(pathlib.Path, sys.argv[1:3]); ROOT = pathlib.Path(__file__).resolve().parents[3]; page = ROOT / 'snow.html'; s = page.read_text(); lib = ROOT / 'tools/blender/arena/snow_art.json'; old = json.loads(lib.read_text()) if lib.exists() else {}
def store(im, q): b = io.BytesIO(); im.save(b, 'WEBP', quality=q, method=6); d = b.getvalue(); n = f'a/{hashlib.sha1(d).hexdigest()[:12]}.webp'; (ROOT / n).write_bytes(d); print(n, len(d) >> 10, 'KB'); return n
A = {**old}; J = {}
for i in range(5):
    for k in 'uw':
        f = P / f's{i}{k}.png'
        if f.exists(): im = Image.open(f).convert('RGB'); A[f'{i}{k}'] = store(im, 84); J[f'{i}{k}'] = json.loads(f.with_suffix('.json').read_text())
        if f.exists() and k == 'u': A[f'{i}c'] = '#%02x%02x%02x' % tuple(int(v) for v in np.median(np.asarray(im)[int(im.height * .93):].reshape(-1, 3), 0))
for f in S.glob('*.png'):
    if f.stem in 'peng bal0 bal1 bal2 whale tail seal yeti arm bump crown geyser top side'.split(): im = Image.open(f); im = im.resize((2048, 256), Image.LANCZOS) if f.stem == 'side' else im; A[f.stem] = store(im.convert('RGB') if f.stem in ('top', 'side') else im, 88)
def sub(rx, new):
    global s
    s, n = re.subn(rx, lambda m: new, s, count=1); assert n == 1, rx
ID = lambda k: A[k][2:-5]
if all(f'{i}{k}' in A for i in range(5) for k in 'uw'): sub(r"const SKIES = \[\[.*?\]\],", 'const SKIES = [' + ', '.join(f"['{A[f'{i}u']}', '{A[f'{i}w']}', '{A[f'{i}c']}']" for i in range(5)) + '],')
if '2u' in J and '2w' in J: sub(r"const GEM = \[\[\[.*?\]\]\];", f"const GEM = {json.dumps([J['2w']['gem'], J['2u']['gem']])};"); print('cave ledges', J['2w']['crowd'], J['2w']['yeti'])
if '0w' in J: print('canyon ledges', J['0w'], J['4w'] if '4w' in J else '')
for rx, t in ((r"const ARC = \[.*?\]", f"const ARC = ['{ID('whale')}', '{ID('tail')}', '{ID('seal')}']"), (r"const YTI = \[.*?\]", f"const YTI = ['{ID('yeti')}', '{ID('arm')}']"), (r"const BLN = \[.*?\]", f"const BLN = ['{ID('bal0')}', '{ID('bal1')}', '{ID('bal2')}']"), (r"PENG\.src = '.*?'", f"PENG.src = '{A['peng']}'"), (r"BMI\.src = '.*?'", f"BMI.src = '{A['bump']}'"), (r"CRW\.src = '.*?'", f"CRW.src = '{A['crown']}'"), (r"GEY\.src = '.*?'", f"GEY.src = '{A['geyser']}'"), (r"SC\.art\(IMG\); IMG\.src = '.*?'", f"SC.art(IMG); IMG.src = '{A['top']}'"), (r"SC\.wall\(WALL\); WALL\.src = '.*?'", f"SC.wall(WALL); WALL.src = '{A['side']}'")): sub(rx, t)
for u in set(old.values()) - set(A.values()):
    if u.startswith('a/'): (ROOT / u).unlink(missing_ok=True)
page.write_text(s); lib.write_text(json.dumps(A))
