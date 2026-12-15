"""Gamezera background music composer.

Writes a General MIDI arrangement per game style, renders it with FluidSynth
(MuseScore General soundfont, MIT) and builds seamless loops.
Usage: python3 compose.py <outdir> [style ...]
"""
import random, sys, os, subprocess, json
import mido

TPB = 480  # ticks per beat
MAJ = [0, 2, 4, 5, 7, 9, 11]
MIN = [0, 2, 3, 5, 7, 8, 10]
DOR = [0, 2, 3, 5, 7, 9, 10]
MIX = [0, 2, 4, 5, 7, 9, 10]

# GM drum notes
KICK, SNARE, CLAP, RIM, CH, OH, PH, CRASH, RIDE, TAMB, LT, MT, HT, CONGA_H, CONGA_M, CONGA_L, COWBELL, SHAKER, CLAVE, BONGO_H, BONGO_L, TIMB = \
    36, 38, 39, 37, 42, 46, 44, 49, 51, 54, 45, 47, 50, 62, 63, 64, 56, 70, 75, 60, 61, 65

STYLES = {
    # name: tempo, key root, scale, progressions (A,B), instruments, rhythm feel
    'snow':   dict(bpm=128, root=62, scale=MAJ, A=[0, 4, 5, 3], B=[3, 4, 2, 5], lead=9, lead2=8, arp=45, pad=48, bass=32,
                   drums='pop', perc=[TAMB], swing=0, lead_oct=12, arp_rate=2, seed=11),
    'blast':  dict(bpm=140, root=57, scale=MIN, A=[0, 5, 2, 6], B=[5, 6, 0, 4], lead=80, lead2=81, arp=81, pad=90, bass=38,
                   drums='edm', perc=[CLAP], swing=0, lead_oct=12, arp_rate=4, seed=23),
    'bridge': dict(bpm=112, root=60, scale=MIX, A=[0, 6, 3, 0], B=[3, 0, 6, 4], lead=75, lead2=12, arp=24, pad=52, bass=33,
                   drums='tribal', perc=[SHAKER, CONGA_H], swing=0.12, lead_oct=12, arp_rate=2, seed=37),
    'gift':   dict(bpm=150, root=65, scale=MAJ, A=[0, 5, 1, 4], B=[3, 0, 1, 4], lead=61, lead2=9, arp=45, pad=48, bass=58,
                   drums='swing', perc=[TAMB], swing=0.33, lead_oct=0, arp_rate=2, seed=41),
    'laser':  dict(bpm=124, root=59, scale=MIN, A=[0, 5, 2, 6], B=[5, 3, 0, 6], lead=81, lead2=87, arp=81, pad=89, bass=39,
                   drums='synthwave', perc=[], swing=0, lead_oct=12, arp_rate=4, seed=53),
    'paint':  dict(bpm=116, root=64, scale=DOR, A=[0, 3, 0, 3], B=[5, 6, 3, 4], lead=61, lead2=4, arp=27, pad=4, bass=36,
                   drums='funk', perc=[CLAP, COWBELL], swing=0.1, lead_oct=0, arp_rate=4, seed=67),
    'party':  dict(bpm=118, root=67, scale=MAJ, A=[0, 3, 4, 0], B=[5, 3, 1, 4], lead=114, lead2=12, arp=12, pad=21, bass=33,
                   drums='latin', perc=[SHAKER, CLAVE, BONGO_H], swing=0.08, lead_oct=0, arp_rate=2, seed=71),
    'puzzle': dict(bpm=92, root=63, scale=MAJ, A=[0, 5, 3, 4], B=[1, 4, 0, 5], lead=11, lead2=4, arp=4, pad=89, bass=32,
                   drums='lofi', perc=[SHAKER], swing=0.25, lead_oct=0, arp_rate=2, seed=83),
    'wars':   dict(bpm=108, root=58, scale=MIN, A=[0, 5, 6, 0], B=[5, 2, 6, 4], lead=56, lead2=60, arp=48, pad=48, bass=58,
                   drums='march', perc=[], swing=0, lead_oct=0, arp_rate=2, seed=97, timp=True),
    'arcade': dict(bpm=132, root=60, scale=MAJ, A=[0, 4, 5, 3], B=[1, 4, 0, 5], lead=80, lead2=9, arp=81, pad=90, bass=38,
                   drums='pop', perc=[CLAP], swing=0, lead_oct=12, arp_rate=4, seed=109),
}


class Song:
    def __init__(self, bpm):
        self.ev = {}  # channel -> list of (tick, msg)
        self.bpm = bpm

    def note(self, ch, beat, dur, pitch, vel):
        if pitch < 0 or pitch > 127:
            return
        t0 = int(round(beat * TPB)); t1 = int(round((beat + dur) * TPB)) - 2
        self.ev.setdefault(ch, []).append((t0, mido.Message('note_on', channel=ch, note=pitch, velocity=max(1, min(127, int(vel))))))
        self.ev.setdefault(ch, []).append((max(t0 + 1, t1), mido.Message('note_off', channel=ch, note=pitch, velocity=0)))

    def setup(self, ch, program, vol=100, pan=64, rev=40, cho=0):
        L = self.ev.setdefault(ch, [])
        if ch != 9:
            L.append((0, mido.Message('program_change', channel=ch, program=program)))
        for cc, v in ((7, vol), (10, pan), (91, rev), (93, cho)):
            L.append((0, mido.Message('control_change', channel=ch, control=cc, value=v)))

    def save(self, path):
        mf = mido.MidiFile(ticks_per_beat=TPB)
        meta = mido.MidiTrack(); mf.tracks.append(meta)
        meta.append(mido.MetaMessage('set_tempo', tempo=mido.bpm2tempo(self.bpm), time=0))
        for ch, L in sorted(self.ev.items()):
            tr = mido.MidiTrack(); mf.tracks.append(tr)
            L.sort(key=lambda x: (x[0], 0 if x[1].type in ('program_change', 'control_change') else (1 if x[1].type == 'note_off' else 2)))
            last = 0
            for t, m in L:
                tr.append(m.copy(time=t - last)); last = t
        mf.save(path)


def chord_pcs(st, deg, sev=False):
    sc = st['scale']
    n = [sc[(deg + k) % 7] + 12 * ((deg + k) // 7) for k in (0, 2, 4)]
    if sev:
        n.append(sc[(deg + 6) % 7] + 12 * ((deg + 6) // 7))
    return n


def nearest(target, pcs_abs):
    return min(pcs_abs, key=lambda p: (abs(p - target), p))


def scale_notes(st, lo, hi):
    out = []
    for o in range(-2, 9):
        for s in st['scale']:
            p = st['root'] + s + 12 * (o - 5) + 60 - 60
            p = (st['root'] % 12) + s + 12 * o
            if lo <= p <= hi:
                out.append(p)
    return sorted(set(out))


RHYTHMS = {
    'straight': [[(0, 1), (1, .5), (1.5, .5), (2, 1), (3, 1)], [(0, .5), (.5, .5), (1, 1), (2, .5), (2.5, 1.5)],
                 [(0, 1.5), (1.5, .5), (2, .5), (2.5, .5), (3, 1)], [(0, .5), (1, .5), (1.5, 1), (2.5, .5), (3, 1)]],
    'busy': [[(0, .5), (.5, .25), (.75, .25), (1, .5), (1.5, .5), (2, .5), (2.5, .5), (3, 1)],
             [(0, .75), (.75, .75), (1.5, .5), (2, .5), (2.5, .5), (3, .5), (3.5, .5)],
             [(0, .5), (.5, .5), (1, .25), (1.25, .25), (1.5, .5), (2, 1), (3, .5), (3.5, .5)]],
    'march': [[(0, .75), (.75, .25), (1, 1), (2, .75), (2.75, .25), (3, 1)], [(0, 1), (1, .5), (1.5, .5), (2, 2)],
              [(0, .5), (.5, .5), (1, .75), (1.75, .25), (2, 1), (3, 1)]],
}


def make_motif(st, rnd, bars=2, kind='straight'):
    """returns list of (beat, dur, scale-step offset relative, chordtone flag)"""
    out = []
    for b in range(bars):
        rh = rnd.choice(RHYTHMS[kind])
        for (s, d) in rh:
            out.append((b * 4 + s, d))
    # contour: random walk in scale steps
    steps = []; cur = 0
    for i, _ in enumerate(out):
        mv = rnd.choice([-2, -1, -1, 0, 1, 1, 2, 3, -3]) if i else 0
        cur = max(-4, min(6, cur + mv)); steps.append(cur)
    return list(zip(out, steps))


def place_melody(song, st, ch, motif, start_bar, prog_bars, base, vel, rnd, cadence=False, vary=0.0, swing=0):
    snotes = scale_notes(st, base - 10, base + 16)
    prev = base
    for i, ((beat, dur), step) in enumerate(motif):
        bar = start_bar + int(beat // 4)
        deg = prog_bars[(bar) % len(prog_bars)]
        chord = [st['root'] % 12 + p for p in chord_pcs(st, deg)]
        target = base + int(round(step * 1.7))
        if rnd.random() < vary:
            target += rnd.choice([-2, 2, 3, -3])
        strong = (beat % 1 == 0) and (beat % 2 == 0)
        if strong or dur >= 1:
            cands = [p for p in snotes if (p % 12) in [c % 12 for c in chord]]
        else:
            cands = snotes
        p = nearest(target if abs(target - prev) < 8 else (target + prev) // 2, cands)
        b = start_bar * 4 + beat
        if swing and (beat * 2) % 2 == 1:
            b += swing * .5
        v = vel + (8 if strong else 0) + rnd.randint(-6, 6)
        song.note(ch, b, dur * .92, p, v)
        prev = p
    if cadence:
        pass


def build(name, st, bars_per_sec=8):
    rnd = random.Random(st['seed'])
    S = Song(st['bpm'])
    LEAD, LEAD2, ARP, PAD, BASS, TIMP, DR = 0, 1, 2, 3, 4, 5, 9
    S.setup(LEAD, st['lead'], vol=104, pan=60, rev=50, cho=20)
    S.setup(LEAD2, st['lead2'], vol=84, pan=78, rev=60, cho=10)
    S.setup(ARP, st['arp'], vol=74, pan=44, rev=45, cho=30)
    S.setup(PAD, st['pad'], vol=70, pan=64, rev=80, cho=40)
    S.setup(BASS, st['bass'], vol=108, pan=64, rev=10)
    S.setup(DR, 0, vol=110, pan=64, rev=25)
    if st.get('timp'):
        S.setup(TIMP, 47, vol=100, pan=64, rev=50)
    root = st['root']
    # sections: A A' B A'' (8 bars each, 4-bar progression repeated twice)
    plan = [('A', st['A']), ('A2', st['A']), ('B', st['B']), ('A3', st['A'])]
    kind = 'march' if st['drums'] == 'march' else ('busy' if st['bpm'] < 125 and st['drums'] in ('funk', 'latin', 'tribal') else 'straight')
    motA = make_motif(st, rnd, 2, kind)
    motA2 = make_motif(st, rnd, 2, kind)
    motB = make_motif(st, rnd, 2, 'straight' if kind != 'march' else 'march')
    motB2 = make_motif(st, rnd, 2, 'straight' if kind != 'march' else 'march')
    lead_base = root + st['lead_oct'] + 7
    sw = st['swing']
    total_bars = 32
    prev_pad = None
    for si, (sec, prog) in enumerate(plan):
        sb = si * 8
        progb = prog + prog
        # ---- melody
        if sec == 'B':
            place_melody(S, st, LEAD2, motB, sb, progb[0:], lead_base, 82, rnd, swing=sw)
            place_melody(S, st, LEAD2, motB2, sb + 2, progb, lead_base, 80, rnd, swing=sw)
            place_melody(S, st, LEAD, motB, sb + 4, progb, lead_base + 2, 88, rnd, vary=.3, swing=sw)
            place_melody(S, st, LEAD, motB2, sb + 6, progb, lead_base - 1, 90, rnd, vary=.2, swing=sw)
        elif sec == 'A':
            # first A: lighter (counter instrument carries the tune)
            place_melody(S, st, LEAD2, motA, sb, progb, lead_base, 86, rnd, swing=sw)
            place_melody(S, st, LEAD2, motA2, sb + 2, progb, lead_base, 84, rnd, swing=sw)
            place_melody(S, st, LEAD, motA, sb + 4, progb, lead_base, 90, rnd, vary=.15, swing=sw)
            place_melody(S, st, LEAD, motA2, sb + 6, progb, lead_base - 2, 92, rnd, vary=.1, swing=sw)
        else:
            v = .2 if sec == 'A2' else .35
            place_melody(S, st, LEAD, motA, sb, progb, lead_base, 94, rnd, vary=v, swing=sw)
            place_melody(S, st, LEAD, motA2, sb + 2, progb, lead_base, 92, rnd, vary=v, swing=sw)
            place_melody(S, st, LEAD, motA, sb + 4, progb, lead_base + 3, 96, rnd, vary=v, swing=sw)
            place_melody(S, st, LEAD, motA2, sb + 6, progb, lead_base - 2, 94, rnd, vary=v, swing=sw)
            # doubling an octave up / harmony on the counter instrument
            place_melody(S, st, LEAD2, motA, sb + 4, progb, lead_base + 12 + 4, 64, random.Random(st['seed'] + si), vary=0, swing=sw)
        for b in range(8):
            bar = sb + b
            deg = progb[b]
            pcs = chord_pcs(st, deg, sev=(st['drums'] in ('lofi', 'funk', 'swing')))
            # ---- pad (voice-led, around middle C+)
            chord = [root % 12 + 48 + p for p in pcs]
            if prev_pad:
                chord = sorted(nearest(pp, [c + 12 * k for k in (-1, 0, 1)]) for pp, c in zip(sorted(prev_pad), chord))
            prev_pad = chord
            for p in chord:
                S.note(PAD, bar * 4, 4, p + 12 if st['pad'] in (4,) else p, 58 if sec != 'B' else 66)
            # ---- arp
            ar = st['arp_rate']
            arp_notes = [root % 12 + 60 + p for p in pcs] + [root % 12 + 72 + pcs[0]]
            pat = [0, 1, 2, 3, 2, 1, 0, 2] if ar == 2 else [0, 1, 2, 3, 1, 2, 3, 2, 0, 2, 1, 3, 2, 1, 3, 1]
            n = 4 * ar
            for k in range(n):
                if sec == 'A' and b < 4 and k % 2:  # sparse intro
                    continue
                bt = bar * 4 + k / ar
                if sw and k % 2 == 1:
                    bt += sw / ar
                S.note(ARP, bt, 1 / ar * .8, arp_notes[pat[k % len(pat)] % len(arp_notes)], 62 + (10 if k % ar == 0 else 0) + rnd.randint(-5, 5))
            # ---- bass
            r = root % 12 + 36 + pcs[0]
            if r > 47: r -= 12
            fifth = r + 7
            d = st['drums']
            if d in ('edm', 'synthwave'):
                for k in range(8):
                    S.note(BASS, bar * 4 + k * .5, .4, r + (12 if k % 4 == 3 else 0), 96 if k % 2 else 104)
            elif d == 'funk':
                for (s, du, iv) in [(0, .4, 0), (.75, .2, 12), (1.5, .3, 0), (2, .4, 7), (2.75, .2, 10), (3, .3, 12), (3.5, .4, 0)]:
                    S.note(BASS, bar * 4 + s, du, r + iv, 104)
            elif d == 'swing':
                walk = [r, r + 4, fifth, r + 9]
                for k in range(4):
                    S.note(BASS, bar * 4 + k, .9, walk[k], 100)
            elif d == 'march':
                for k in range(4):
                    S.note(BASS, bar * 4 + k, .7, r if k % 2 == 0 else fifth - 12, 104)
                if st.get('timp'):
                    S.note(TIMP, bar * 4, 1, r + 12, 96)
                    if b % 2 == 1: S.note(TIMP, bar * 4 + 3, .5, fifth, 84); S.note(TIMP, bar * 4 + 3.5, .5, fifth, 90)
            elif d == 'latin':
                for (s, du, iv) in [(0, .7, 0), (1.5, .4, 7), (2, .7, 12), (3.5, .4, 7)]:
                    S.note(BASS, bar * 4 + s, du, r + iv, 102)
            elif d == 'lofi':
                S.note(BASS, bar * 4, 1.5, r, 96); S.note(BASS, bar * 4 + 2.5, 1, fifth, 88); S.note(BASS, bar * 4 + 3.5, .4, r + 12, 80)
            elif d == 'tribal':
                for (s, du, iv) in [(0, .45, 0), (.75, .25, 0), (1.5, .45, 7), (2, .45, 12), (3, .45, 7), (3.5, .4, 5)]:
                    S.note(BASS, bar * 4 + s, du, r + iv, 100)
            else:  # pop
                for (s, du, iv) in [(0, .45, 0), (.5, .45, 0), (1.5, .45, 12), (2, .45, 0), (2.5, .45, 7), (3, .45, 12), (3.5, .45, 7)]:
                    S.note(BASS, bar * 4 + s, du, r + iv, 100)
            # ---- drums
            drum_bar(S, st, bar, b, sec, rnd)
    return S, total_bars


def drum_bar(S, st, bar, b, sec, rnd):
    d = st['drums']; B = bar * 4; DR = 9; sw = st['swing']
    fill = (b == 7)
    first = (b == 0)
    light = (sec == 'A' and b < 4)
    h = lambda n, t, v: S.note(DR, B + t, .2, n, v + rnd.randint(-6, 6))
    if first:
        h(CRASH, 0, 100)
    if d in ('edm', 'pop', 'synthwave'):
        for k in range(4):
            if not (light and d == 'pop' and k % 2): h(KICK, k, 112)
        if not light:
            h(SNARE if d != 'edm' else CLAP, 1, 100); h(SNARE if d != 'edm' else CLAP, 3, 104)
            if d == 'synthwave': h(CLAP, 1, 70); h(CLAP, 3, 74)
        else:
            h(RIM, 1, 70); h(RIM, 3, 74)
        for k in range(8):
            h(CH if k % 2 == 0 else (OH if d == 'edm' else CH), k * .5, 70 if k % 2 else 56)
        if d == 'edm' and not light:
            for k in range(16):
                if k % 4 == 2: h(SHAKER, k * .25, 60)
    elif d == 'funk':
        for t in (0, .75, 2.25, 2.5): h(KICK, t, 108)
        h(SNARE, 1, 104); h(SNARE, 3, 104); h(SNARE, 1.75, 48); h(SNARE, 3.25, 44)
        for k in range(16):
            h(CH, k * .25 + (sw * .25 if k % 2 else 0), 62 if k % 4 == 0 else 44)
        h(OH, 3.5, 70)
        if not light: h(COWBELL, 0, 60); h(COWBELL, 2, 56); h(CLAP, 3, 70)
    elif d == 'swing':
        for k in range(4): h(KICK, k, 80 if k % 2 == 0 else 60)
        h(SNARE, 1, 84); h(SNARE, 3, 88)
        for k in range(4):
            h(RIDE, k, 74);
            if k % 2 == 1: h(RIDE, k + .66, 60)
        h(PH, 1, 60); h(PH, 3, 60)
        if not light: h(TAMB, 1, 60); h(TAMB, 3, 60)
    elif d == 'march':
        h(KICK, 0, 110); h(KICK, 2, 104)
        for (t, v) in [(1, 96), (1.5, 70), (1.75, 74), (3, 100), (3.25, 66), (3.5, 72), (3.75, 76)]:
            h(SNARE, t, v)
        h(CRASH if b % 4 == 0 else RIDE, 0, 70)
    elif d == 'latin':
        h(KICK, 0, 104); h(KICK, 1.5, 90); h(KICK, 2, 104); h(KICK, 3.5, 88)
        if not light: h(RIM, 1, 80); h(RIM, 2.5, 76); h(RIM, 3, 84)
        for t in (0, 1.5, 3, 5, 6) if False else (0, .75, 1.5, 2.5, 3):  # clave-ish
            h(CLAVE, t, 66)
        for k in range(8): h(SHAKER, k * .5 + .25, 54)
        for (t, n) in [(0, CONGA_L), (1, CONGA_M), (1.5, CONGA_H), (2, CONGA_L), (3, CONGA_M), (3.5, CONGA_H)]:
            h(n, t, 72)
        h(BONGO_H, 2.75, 60)
    elif d == 'lofi':
        h(KICK, 0, 96); h(KICK, 2.5, 84); h(KICK, 1.75, 60)
        h(SNARE if not light else RIM, 1, 80); h(SNARE if not light else RIM, 3, 84)
        for k in range(8): h(CH, k * .5 + (sw * .5 if k % 2 else 0), 50 if k % 2 else 58)
    elif d == 'tribal':
        h(KICK, 0, 108); h(KICK, 2, 100); h(KICK, 2.75, 80)
        for (t, n, v) in [(0, LT, 80), (.75, MT, 70), (1, HT, 76), (1.5, MT, 70), (2.5, LT, 78), (3, HT, 80), (3.5, MT, 72)]:
            h(n, t, v)
        for k in range(8): h(SHAKER, k * .5 + (sw * .5 if k % 2 else 0), 60 if k % 2 else 48)
        if not light:
            h(RIM, 1, 74); h(RIM, 3, 78)
            for (t, n) in [(0, CONGA_L), (.5, CONGA_H), (1.5, CONGA_M), (2, CONGA_L), (2.5, CONGA_H), (3.5, CONGA_M)]:
                h(n, t, 70)
    for p in st['perc']:
        if not light and p in (TAMB, COWBELL):
            h(p, .5, 46); h(p, 1.5, 46); h(p, 2.5, 46); h(p, 3.5, 50)
    if fill:
        if d == 'march':
            for k in range(8): h(SNARE, 2 + k * .25, 60 + k * 6)
        elif d in ('swing', 'lofi'):
            h(SNARE, 3.5, 80); h(SNARE, 3.75, 90)
        else:
            for (t, n) in [(3, HT), (3.25, HT), (3.5, MT), (3.75, LT)]:
                h(n, t, 96)


def render(name, outdir, sf):
    st = STYLES[name]
    S, bars = build(name, st)
    os.makedirs(outdir, exist_ok=True)
    loop_beats = bars * 4
    # three passes so reverb tails wrap: we keep pass 2 plus padding
    S3 = Song(st['bpm']); S3.ev = {}
    for ch, L in S.ev.items():
        for rep in range(3):
            for (t, m) in L:
                if rep and m.type in ('program_change', 'control_change'):
                    continue
                S3.ev.setdefault(ch, []).append((t + rep * loop_beats * TPB, m))
    mid = os.path.join(outdir, name + '.mid'); S3.save(mid)
    wav = os.path.join(outdir, name + '_raw.wav')
    subprocess.run(['fluidsynth', '-ni', '-g', '0.6', '-r', '44100', '-R', '1', '-C', '1', '-F', wav, sf, mid], check=True,
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    L = loop_beats * 60 / st['bpm']
    pad = 0.5
    start = L - pad  # last 0.5s of pass 1 (identical to end of pass 2 including tails)
    dur = L + 2 * pad
    out = os.path.join(outdir, name + '.mp3')
    af = ('acompressor=threshold=-18dB:ratio=3:attack=10:release=120,'
          'equalizer=f=60:t=q:w=1:g=2,equalizer=f=9000:t=q:w=1:g=2,'
          'loudnorm=I=-13:TP=-1.2:LRA=9,aresample=44100')
    proc = os.path.join(outdir, name + '_proc.wav')
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', wav, '-af', af, '-ac', '2', proc], check=True)
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-ss', f'{start:.5f}', '-t', f'{dur:.5f}', '-i', proc,
                    '-ac', '2', '-b:a', '112k', out], check=True)
    preview = os.path.join(outdir, name + '_seam.wav')  # loop seam check: end of loop + start of loop
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-ss', f'{start:.5f}', '-t', f'{dur:.5f}', '-i', proc, preview], check=True)
    return dict(file=out, loop=[round(pad, 4), round(pad + L, 4)], len=round(L, 3))


if __name__ == '__main__':
    outdir = sys.argv[1]
    names = sys.argv[2:] or list(STYLES)
    sf = '/usr/share/sounds/sf3/MuseScore_General_Full.sf3'
    meta = {}
    for n in names:
        meta[n] = render(n, outdir, sf)
        print(n, meta[n], flush=True)
    json.dump(meta, open(os.path.join(outdir, 'meta.json'), 'w'), indent=1)
