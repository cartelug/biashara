# python3 make.py <T1> <T2> <T3> <END> per film via cues.json. Public-domain carols, synthesised here.
import json, sys, os, numpy as np
from scipy.io import wavfile
from scipy.signal import fftconvolve, butter, sosfilt
SR = 48000; here = os.path.dirname(os.path.abspath(__file__)); rng = np.random.default_rng(7)
N = dict(C=0, D=2, E=4, F=5, G=7, A=9, B=11)
def hz(n):  # 'F#4'
    s = N[n[0]] + (n[1] == '#') - (n[1] == 'b'); return 440 * 2 ** ((s + 12 * (int(n[-1]) + 1) - 69) / 12)
def tone(f, d, parts, dec):
    t = np.arange(int(d * SR)) / SR
    return sum(a * np.sin(2 * np.pi * f * r * t) * np.exp(-t * dec * k) for r, a, k in parts) * np.minimum(1, t / .004)
BOX = [(1, 1, 1), (2, .35, 1.6), (4.01, .22, 3), (6.7, .06, 6)]; MAR = [(1, 1, 1), (3.98, .3, 3.5), (9.1, .07, 8)]
def pad(fs, d):
    t = np.arange(int(d * SR)) / SR; e = np.minimum(1, t / .5) * np.minimum(1, (d - t) / .5)
    return e * sum(np.sin(2 * np.pi * f * x * t + p) / (1 + i) for f in fs for x, p, i in [(1, 0, 0), (1.004, 1, .4), (2, 2, 3)]) / len(fs)
S = { # melody (note, beats), chords per bar, beats per bar
 'silent': (3, 'G4:1.5 A4:.5 G4:1 E4:3 G4:1.5 A4:.5 G4:1 E4:3 | D5:2 D5:1 B4:3 C5:2 C5:1 G4:3', 'C C C C G G C C', 'C3 E3 G3 C4'),
 'jingle': (4, 'E5:1 E5:1 E5:2 E5:1 E5:1 E5:2 E5:1 G5:1 C5:1.5 D5:.5 E5:4 | F5:1 F5:1 F5:1.5 F5:.5 F5:1 E5:1 E5:1.5 E5:.5 G5:1 G5:1 F5:1 D5:1 C5:4', 'C C C C F C G C', ''),
 'king': (4, 'G4:1 G4:1 G4:1 A4:1 G4:1 G4:1 D4:2 E4:1 D4:1 E4:1 F#4:1 G4:2 G4:2 | G4:1 G4:1 G4:1 A4:1 G4:1 G4:1 D4:2 E4:1 D4:1 E4:1 F#4:1 G4:2 G4:2', 'G G C G G G C G', ''),
 'auld': (4, 'F4:1.5 F4:.5 F4:1 A4:1 G4:1.5 F4:.5 G4:1 A4:1 F4:1.5 F4:.5 A4:1 C5:1 D5:4 | C5:1.5 A4:.5 A4:1 F4:1 G4:1.5 F4:.5 G4:1 A4:1 F4:1.5 D4:.5 D4:1 C4:1 F4:4', 'F C F Bb F C Bb F', '')}
CH = {'C': ['C3', 'E3', 'G3'], 'G': ['G2', 'B2', 'D3'], 'F': ['F2', 'A2', 'C3'], 'Bb': ['Bb2', 'D3', 'F3']}
FILM = {'b-xmas': ('jingle', 1), 'b-box': ('king', 1), 'b-ny': ('auld', 1), 'c-xmas': ('silent', 0), 'c-box': ('king', 0), 'c-ny': ('auld', 0)}
for key, (T1, T2, T3, END) in json.load(open(here + '/cues.json')).items():
    song, up = FILM[key]; bpb, mel, chords, _ = S[song]; chords = chords.split(); L = int((END + 1) * SR); mix = np.zeros(L); dry = np.zeros(L)
    def put(b, x, t, g=1):
        i = int(t * SR)
        if 0 <= i < L: x = x[:L - i]; b[i:i + len(x)] += x * g
    ny = key == 'c-ny'; start = 2.0 if ny else 0; span = T3 - start; half = mel.split('|')
    if song == 'silent': notes = mel.replace('|', ' ').split(); bars = 4 if span < 9 else 8; notes = notes if bars == 8 else notes[:6]
    elif ny and span < 9: notes = half[0].split()[:8]; bars = 2
    elif span < 11.5: notes = half[0].split(); bars = 4
    else: notes = mel.replace('|', ' ').split(); bars = 4 if span < 9 else 8; notes = notes if bars == 8 else notes[:6]
    beat = span / (bars * bpb); t = start; oct_ = 2 if up else 1
    for n in notes:
        p, d = n.split(':'); f = hz(p)
        put(mix, tone(f * oct_, 2.6, MAR if up else BOX, 5 if up else 2), t, .30)
        if up: put(mix, tone(f, 2, MAR, 6), t, .16)
        t += float(d) * beat
    for b in range(bars):
        c = [hz(x) for x in CH[chords[b]]]; tb = start + b * bpb * beat
        put(mix, pad([2 * x for x in c], bpb * beat + .5), tb, .10 if up else .15)
        for k in range(bpb):
            tk = tb + k * beat
            if up:
                put(dry, tone(c[0] if k % 2 == 0 else c[2] / 2, .5, [(1, 1, 1), (2, .4, 1.5)], 7), tk, .34)
                put(mix, sum(tone(2 * x, .5, MAR, 9) for x in c), tk + beat / 2, .07)
                for h in (0, .5): # sleigh bells / shaker
                    n = rng.normal(size=int(.09 * SR)) * np.exp(-np.arange(int(.09 * SR)) / SR * 45); put(dry, sosfilt(butter(2, 6000, 'hp', fs=SR, output='sos'), n), tk + h * beat, .055 if h else .035)
            elif k == 0: put(dry, tone(c[0], 2, [(1, 1, 1), (2, .3, 1.5)], 1.8), tk, .30)
    root = [hz(x) for x in CH[chords[0]]]
    for i, x in enumerate(root + [2 * v for v in root] + [4 * root[0]]): put(mix, tone(2 * x, 4, BOX, 1.1), T3 + i * .045, .17)
    put(dry, tone(root[0], 3, [(1, 1, 1), (2, .3, 1.5)], 1.3), T3, .36); put(mix, pad([2 * x for x in root], END + 1 - T3), T3, .12)
    if ny: # clock ticks to midnight, then the toll
        for i in range(8): put(dry, tone(2400 if i % 2 else 1900, .05, [(1, 1, 1), (2.7, .5, 1)], 90), i * .25, .22)
        put(mix, tone(174.6, 5, [(1, 1, 1), (2.0, .6, 1.2), (2.4, .4, 1.6), (3, .3, 2), (5.4, .15, 4)], .9), 2.0, .34)
    for T in {T1, T2, T3}: # cut whooshes
        n = rng.normal(size=int(.6 * SR)); e = np.sin(np.linspace(0, np.pi, len(n))) ** 3; put(mix, sosfilt(butter(2, [500, 3500], 'bp', fs=SR, output='sos'), n) * e, T - .3, .07)
    n = int(1.9 * SR); ir = [rng.normal(size=n) * np.exp(-np.arange(n) / SR * 3.2) for _ in range(2)]
    st = []
    for q in ir: w = sosfilt(butter(2, 5000, 'lp', fs=SR, output='sos'), fftconvolve(mix, q)[:L]); st.append(mix + dry + w / np.sqrt(np.mean(w ** 2)) * np.sqrt(np.mean(mix ** 2)) * (.35 if up else .6))
    y = np.stack(st, 1)[:int(END * SR)]; f = int(1.1 * SR); y[-f:] *= np.linspace(1, 0, f)[:, None] ** 1.5
    y = np.tanh(y / np.abs(y).max() * 1.5) * .8; wavfile.write(f'{here}/{key}.wav', SR, (y * 32767).astype(np.int16)); print(key, song, round(60 / beat), 'bpm', round(END, 2), 's')
