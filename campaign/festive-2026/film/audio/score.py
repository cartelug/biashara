# Score and sound design for the six films. Public-domain carols, everything synthesised here. python3 score.py
import os, numpy as np
from scipy.io import wavfile
from scipy.signal import fftconvolve, butter, sosfilt
SR = 48000; here = os.path.dirname(os.path.abspath(__file__)); rng = np.random.default_rng(3); N = dict(C=0, D=2, E=4, F=5, G=7, A=9, B=11)
def hz(n): s = N[n[0]] + (n[1] == '#') - (n[1] == 'b'); return 440 * 2 ** ((s + 12 * (int(n[-1]) + 1) - 69) / 12)
def T(d): return np.arange(int(d * SR)) / SR
def tone(f, d, parts, dec, atk=.003): t = T(d); return sum(a * np.sin(2 * np.pi * f * r * t) * np.exp(-t * dec * k) for r, a, k in parts) * np.minimum(1, t / atk)
def flt(x, lo=None, hi=None): return sosfilt(butter(2, [lo, hi], 'bp', fs=SR, output='sos') if lo and hi else butter(2, lo or hi, 'hp' if lo else 'lp', fs=SR, output='sos'), x)
def nz(d): return rng.normal(size=int(d * SR))
KAL = [(1, 1, 1), (2.0, .12, 1.5), (5.4, .18, 7), (8.9, .06, 11)]; BOX = [(1, 1, 1), (2, .3, 1.5), (4.01, .2, 3), (6.7, .05, 6)]; UP = [(1, 1, 1), (2, .45, 1.6), (3, .18, 2.6)]
def pad(fs, d):
    t = T(d); e = np.minimum(1, t / .7) * np.minimum(1, (d - t) / .7); return flt(e * sum(np.sin(2 * np.pi * f * m * t * x + p) / (h + 1) ** 1.3 for f in fs for h in range(4) for m in [h + 1] for x, p in ((1, 0), (1.003, 1.3), (.9975, 2.1))) / len(fs), hi=2200)
# ---- sound effects
def whoosh(d=.7, lo=300, hi=3000): n = nz(d); return flt(n, lo, hi) * np.sin(np.linspace(0, np.pi, len(n))) ** 2.5
def clunk(f=90, d=.5): t = T(d); return (np.sin(2 * np.pi * f * t * (1 - .3 * t)) * np.exp(-t * 16) + .35 * sum(np.sin(2 * np.pi * q * t) * np.exp(-t * 26) for q in (410, 873, 1330)) + flt(nz(d), 900, 5000) * np.exp(-t * 70) * .8)
def shutter(d): # slats rattling over the guide, then the drop
    x = np.zeros(int((d + .6) * SR)); k = 0; s = 0
    while s < d: q = tone(rng.uniform(1500, 2400), .05, [(1, 1, 1), (1.7, .6, 1)], 90) + flt(nz(.05), 1800, 7000) * np.exp(-T(.05) * 90) * 1.2; i = int(s * SR); x[i:i + len(q)] += q * rng.uniform(.5, 1); s += .043 + .05 * abs(s / d - .5)
    x += np.pad(flt(nz(d), 500, 2500) * .25 * np.sin(np.linspace(0, np.pi, int(d * SR))), (0, len(x) - int(d * SR))); q = clunk(70); i = int(d * SR); x[i:i + len(q)] += q[:len(x) - i] * 1.6; return x
def boom(): # rocket burst: thump, then crackle
    t = T(2.4); x = flt(nz(2.4), hi=160) * np.exp(-t * 4) * 5 + np.sin(2 * np.pi * 52 * t * (1 - .1 * t)) * np.exp(-t * 6) * 1.2
    for _ in range(90): s = rng.uniform(.25, 1.7); i = int(s * SR); q = flt(nz(.012), 2500, 9000) * np.linspace(1, 0, int(.012 * SR)); x[i:i + len(q)] += q * rng.uniform(.1, .5) * np.exp(-s)
    return x
def pop(f=700): t = T(.12); return np.sin(2 * np.pi * (f + 900 * t) * t) * np.exp(-t * 45)
def click(): return flt(nz(.02), 1500, 6000) * np.exp(-T(.02) * 300)
def kick(): t = T(.18); return np.sin(2 * np.pi * (150 - 300 * t) * t) * np.exp(-t * 28) + flt(nz(.18), 700, 2500) * np.exp(-t * 90) * .5
def crickets(d):
    t = T(d); x = 0
    for f, r, p in ((4300, 2.1, 0), (4750, 2.7, 1), (3900, 1.7, 2)): x = x + np.sin(2 * np.pi * f * t) * (np.sin(2 * np.pi * 34 * t) > 0) * np.clip(np.sin(2 * np.pi * r * t + p) * 3, 0, 1)
    return flt(x, 3000, 6000) * np.minimum(1, t / .4)
def birds(d):
    x = np.zeros(int(d * SR))
    for _ in range(int(d * 2.2)):
        f = rng.uniform(2600, 4600); i = int(rng.uniform(0, max(.1, d - .6)) * SR)
        for k in range(rng.integers(2, 5)): t = T(.075); q = np.sin(2 * np.pi * (f * t + rng.choice([-1, 1]) * 5200 * t * t)) * np.sin(np.linspace(0, np.pi, len(t))); j = i + int(k * .11 * SR); x[j:j + len(q)] += q[:max(0, len(x) - j)] * rng.uniform(.4, 1)
    return x
SONG = {'silent': (3, 'G4:1.5 A4:.5 G4:1 E4:3 G4:1.5 A4:.5 G4:1 E4:3', 'C F C C'), 'jingle': (4, 'E4:1 E4:1 E4:2 E4:1 E4:1 E4:2 E4:1 G4:1 C4:1.5 D4:.5 E4:4', 'C C C G'),
        'king': (4, 'G4:1 G4:1 G4:1 A4:1 G4:1 G4:1 D4:2 E4:1 D4:1 E4:1 F#4:1 G4:2 G4:2', 'G G C D'), 'auld': (4, 'F4:1.5 F4:.5 F4:1 A4:1 G4:1.5 F4:.5 G4:1 A4:1 F4:1.5 F4:.5 A4:1 C5:1 D5:4', 'F C F Bb')}
CH = {'C': 'C3 E3 G3', 'G': 'G2 B2 D3', 'F': 'F2 A2 C3', 'Bb': 'Bb2 D3 F3', 'D': 'D3 F#3 A3'}
END = 2.8
S1, S2, S3 = 0, 1, 2
FILM = { # song, upbeat, shot lengths, night/day per shot, start of music, bars, events (shot, time, sound, gain)
 'b-xmas': ('jingle', 1, (1.8, 3.4, 4.6), 'nnn', 0, 4, [(1, .35 + k * .32, pop, .16) for k in range(8)] + [(0, .1, lambda: whoosh(1.6, 200, 1200), .22), (2, .2, lambda: whoosh(3.0, 300, 1800), .2), (2, 3.25, lambda: tone(hz('C6'), 2.5, BOX, 1.6), .2)] + [(2, .4 + k * .19, lambda k=k: tone(hz(['C5', 'E5', 'G5', 'C6'][k % 4]) * (1 + k // 8), .8, KAL, 6), .05) for k in range(15)]),
 'b-box': ('king', 1, (2.6, 2.8, 4.4), 'ddd', 0, 4, [(0, .5, lambda: shutter(1.2), .2), (1, .1, lambda: whoosh(1.1), .25), (1, .55, lambda: whoosh(1.1), .25), (1, 1.62, lambda: pop(420), .4)] + [(2, .2 + i * .16, lambda: pop(560), .2) for i in range(5)] + [(2, k * 1.15 - .3, kick, .5) for k in range(1, 5)]),
 'b-ny': ('auld', 1, (3.0, 2.8, 4.4), 'ndd', 0, 4, [(0, x, boom, .3) for x in (.15, .7, 1.35, 1.8, 2.35)] + [(1, .75, lambda: shutter(1.25), .17), (1, 1.7, click, .3), (2, .15, lambda: whoosh(2.0, 300, 2000), .28)]),
 'c-xmas': ('silent', 0, (3.4, 3.2, 3.8), 'nnn', 0, 4, [(0, .35 + .24 * k, click, .35) for k in range(10)] + [(1, 1.2, click, .5), (1, 2.2, lambda: flt(nz(.16), 900, 3000) * .5, .14), (2, .5, lambda: tone(hz('G5'), 3, BOX, 1.2) + tone(hz('E5'), 3, BOX, 1.2), .13)]),
 'c-box': ('king', 0, (3.0, 2.8, 4.0), 'ddd', 0, 4, [(0, .2 + k * .08, lambda: clunk(160, .1), .1) for k in range(6)] + [(0, .7, lambda: pop(320), .5), (0, .75, lambda: whoosh(.7), .3), (0, 1.78, kick, .4), (1, .75, lambda: whoosh(1.2, 120, 700), .3), (1, 1.95, lambda: clunk(82, .8), .75)] + [(2, k * .604, kick, .2) for k in range(1, 6)]),
 'c-ny': ('auld', 0, (2.9, 3.4, 3.9), 'nnn', 2.3, 2, [(0, k * .23, lambda k=k: tone(2100 if k % 2 else 1700, .06, [(1, 1, 1), (2.7, .5, 1)], 80), .22) for k in range(10)] + [(0, 2.3, lambda: tone(174.6, 5, [(1, 1, 1), (2, .6, 1.2), (2.4, .4, 1.6), (3, .3, 2), (5.4, .15, 4)], .9), .34)] + [(1, x, boom, .3) for x in (.1, .6, 1.2, 1.75, 2.2, 2.7)] + [(2, x, boom, .13) for x in (.1, .9, 1.7, 2.5)])}
for key, (song, up, sh, amb, start, bars, ev) in FILM.items():
    cut = np.cumsum((0,) + sh); T3 = cut[-1]; TOT = T3 + END; Lg = int((TOT + .5) * SR); wet = np.zeros(Lg); dry = np.zeros(Lg); fx = np.zeros(Lg)
    def put(b, x, t, g=1):
        i = int(max(0, t) * SR); x = x[:max(0, Lg - i)]; b[i:i + len(x)] += x * g
    for i, a in enumerate(amb): put(fx, (crickets if a == 'n' else birds)(sh[i]), cut[i], .012 if a == 'n' else .03)
    put(fx, (crickets if amb[2] == 'n' else birds)(END), T3, .006)
    for s, t, f, g in ev: put(fx, f(), cut[s] + t, g)
    bpb, mel, ch = SONG[song]; ch = ch.split(); beat = (T3 - start) / (bars * bpb); notes = mel.split(); notes = notes[:8] if bars == 2 else notes; t = start; octv = 2 if song != 'jingle' else 2
    for n in notes:
        p, d = n.split(':'); f = hz(p); put(wet, tone(f * octv, 2.8, KAL if up else BOX, 3.2 if up else 1.6), t + rng.uniform(0, .008), .26); put(wet, tone(f, 2.5, UP, 3 if up else 2), t, .13); t += float(d) * beat
    for b in range(bars):
        c = [hz(x) for x in CH[ch[b]].split()]; tb = start + b * bpb * beat; put(wet, pad([2 * x for x in c], bpb * beat + .9), max(0, tb - .1), .13 if up else .19); put(dry, tone(c[0], 2.5, UP, 1.6), tb, .26)
        for k in range(bpb * 2): # rolling kalimba
            put(wet, tone([2 * c[0], 2 * c[2], 4 * c[0], 2 * c[1]][k % 4], 1.4, KAL, 6), tb + k * beat / 2 + rng.uniform(0, .01), .075 if up else .05)
            if up: h = nz(.05) * np.exp(-T(.05) * 70); put(dry, flt(h, lo=6500), tb + k * beat / 2, .05 if k % 2 else .025)
        if up:
            for k in range(0, bpb, 2): tt = T(.25); put(dry, np.sin(2 * np.pi * (95 - 130 * tt) * tt) * np.exp(-tt * 17), tb + k * beat, .42)
            for k in range(1, bpb, 2): put(dry, flt(nz(.12), 900, 3800) * np.exp(-T(.12) * 38), tb + k * beat, .09)
    r = [hz(x) for x in CH[ch[0]].split()]
    for i, x in enumerate(r + [2 * v for v in r] + [4 * r[0]]): put(wet, tone(2 * x, 4, KAL if up else BOX, 1.3), T3 + i * .05, .16)
    put(dry, tone(r[0], 3, UP, 1.1), T3, .34); put(wet, pad([2 * x for x in r], END + .5), T3, .16); put(fx, whoosh(.6), T3 - .35, .2)
    n = int(2.2 * SR); st = []
    for _ in range(2): ir = flt(rng.normal(size=n) * np.exp(-T(2.2) * 2.9), 180, 5500); w = fftconvolve(wet + .35 * fx, ir)[:Lg]; st.append(wet + dry + fx + w / np.sqrt(np.mean(w ** 2)) * np.sqrt(np.mean(wet ** 2)) * (.4 if up else .65))
    y = np.stack(st, 1)[:int(TOT * SR)]; f = int(1.2 * SR); y[-f:] *= np.linspace(1, 0, f)[:, None] ** 1.4; y = np.tanh(y / np.percentile(np.abs(y), 99.8) * 1.0) * .8
    wavfile.write(f'{here}/{key}.wav', SR, (y * 32767).astype(np.int16)); print(key, song, round(60 / beat), 'bpm', round(TOT, 2))
