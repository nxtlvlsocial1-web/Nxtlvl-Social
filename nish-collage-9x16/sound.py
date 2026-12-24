"""The sound of both films, placed on the picture's own times; loops at 9 s.  python sound.py OUTDIR
Real recordings only (sources: assets/audio/CREDITS.md). Music sits low, effects a little above it."""
import os, subprocess, sys
import numpy as np
from scipy.signal import butter, fftconvolve, resample_poly, sosfiltfilt
SR, T = 48000, 9.; N = int(SR * T); A = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'assets', 'audio')
db = lambda x: 10 ** (x / 20)
def raw(n): return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f'{A}/{n}.mp3', '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True).stdout, np.float32).reshape(-1, 2).astype(np.float64)
def clip(n, a=0., d=None, speed=1., lo=None, hi=None, fi=.01, fo=.05):   # cut, change speed (and pitch), filter, fade; peak 1
    x = raw(n); x = x[int(a * SR):int((a + d) * SR) if d else None].mean(1)
    if speed != 1: i = np.arange(0, len(x) - 1, speed); x = np.interp(i, np.arange(len(x)), x)
    for f, k in ((lo, 'highpass'), (hi, 'lowpass')):
        if f: x = sosfiltfilt(butter(2, f, k, fs=SR, output='sos'), x)
    p, q = int(fi * SR), int(fo * SR); x = x.copy(); x[:p] *= np.linspace(0, 1, p); x[-q:] *= np.linspace(1, 0, q) ** 1.5; return x / abs(x).max()
def lay(M, x, t, g, p0=0., p1=None):   # wraps past 9 s, so tails run into the next loop; pan -1..1 may travel
    p = np.linspace(p0, p0 if p1 is None else p1, len(x)); th = (p + 1) * np.pi / 4; s = np.stack([x * np.cos(th), x * np.sin(th)], 1) * db(g) * 1.2; i = (int(t * SR) + np.arange(len(x))) % N; np.add.at(M, i, s)
def bed(n, a, g, lo=None, hi=None, x=1.5):   # an endless background: its end melts into its start
    b = raw(n)[int(a * SR):int((a + T + x) * SR)]
    for f, k in ((lo, 'highpass'), (hi, 'lowpass')):
        if f: b = sosfiltfilt(butter(2, f, k, fs=SR, output='sos'), b, axis=0)
    k = int(x * SR); w = np.linspace(0, 1, k)[:, None]; o = b[:N].copy(); o[:k] = o[:k] * np.sqrt(w) + b[N:N + k] * np.sqrt(1 - w); return o / np.sqrt((o ** 2).mean()) * db(g)
def loud(o):   # loudness as the ear weighs it (K-weighting: lows count less, highs a little more)
    k = sosfiltfilt(butter(1, 60, 'highpass', fs=SR, output='sos'), o, axis=0); k = k + .58 * sosfiltfilt(butter(1, 1700, 'highpass', fs=SR, output='sos'), k, axis=0); return np.sqrt((k ** 2).sum(1).mean())
def music(n, dur, g, x=.09, lows=0.):   # clip starts 1 s before the chosen bar; dur = the musical length that becomes exactly 9 s
    m = raw(n); m = m - lows * sosfiltfilt(butter(1, 210, 'lowpass', fs=SR, output='sos'), m, axis=0); r = dur / T; i = (np.arange(-int(x * SR), N) * r + SR); m = np.stack([np.interp(i, np.arange(len(m)), m[:, c]) for c in (0, 1)], 1); k = int(x * SR); o = m[k:].copy(); w = np.linspace(0, 1, k)[:, None]
    o[-k:] = o[-k:] * np.sqrt(1 - w) + m[:k] * np.sqrt(w); return o / loud(o) * db(g)
def key(m):   # the notes the music leans on, strongest first (0 = C)
    x = m.mean(1); f = np.fft.rfftfreq(len(x), 1 / SR); s = abs(np.fft.rfft(x)); k = (f > 120) & (f < 2000); return np.argsort(-np.bincount(np.round(12 * np.log2(f[k] / 261.63)).astype(int) % 12, s[k] ** 1.5, 12))
_b = raw('bell').mean(1); STRIKE = max(0, (abs(_b) > .12 * abs(_b).max()).argmax() / SR - .003); _f = np.fft.rfftfreq(SR * 2, 1 / SR); _s = abs(np.fft.rfft(_b[2000:2000 + SR * 2])); BELL = _f[200 + _s[200:].argmax()]
def bell(note, d=2.2):
    x = clip('bell', STRIKE, 6.3, 261.63 * 2 ** (note / 12) / BELL, fi=.002, fo=.3)[:int(d * SR)]; x = x * np.exp(-np.arange(len(x)) / SR / (d * .33)); q = int(.05 * SR); x[-q:] *= np.linspace(1, 0, q); return x
def room(M, wet=.16, d=1.6):   # a soft hall around the bells
    r = np.random.default_rng(1); n = int(d * SR); ir = r.normal(0, 1, (n, 2)) * np.exp(-np.arange(n) / SR / (d / 5))[:, None]; ir = sosfiltfilt(butter(1, 5200, 'lowpass', fs=SR, output='sos'), ir, axis=0); ir /= np.sqrt((ir ** 2).sum(0)); o = M.copy()
    for c in (0, 1): w = fftconvolve(M[:, c], ir[:, c]); q = w[:N].copy(); q[:len(w) - N] += w[N:]; o[:, c] += wet * q
    return o
def notes(K, lo, n):   # rising notes from the music's own five strongest, from note number lo (12 = one octave above middle C)
    P = []
    for k in K:
        if len(P) < 5 and all((k - p) % 12 not in (1, 11) for p in P): P.append(int(k))
    P.sort(); return [x for x in (o * 12 + p for o in range(9) for p in P) if x >= lo][:n]
def panther():
    m = music('music_midnight', 8.940, -24, lows=.82); K = key(m); X = bed('jungle_night', 1, -41, 180, 9000); B = np.zeros((N, 2))
    lay(X, clip('rustle', 1, 1.5, lo=350, fi=.12, fo=.7), 0, -21, -.4, -.8); lay(X, clip('rustle', 4, 1.5, 1.1, lo=350, fi=.12, fo=.7), .05, -22, .4, .8); lay(X, clip('whoosh_air', 0, None, .55), .02, -24)   # leaves part
    lay(X, clip('gust', .5, 4.4, 1.6, fi=.5, fo=1.2), .8, -20); lay(X, clip('fabric', 2, 5, 2.1, lo=300, fi=.6, fo=.9), .95, -22, -.3, .3)   # the ferns fan open
    lay(X, clip('wings', 3.2, 1.35, 1.7, lo=140, fi=.05, fo=.25), 2.98, -15, .95, .5); lay(X, clip('wings', 5.7, 1.3, 1.7, lo=140, fi=.05, fo=.25), 3.62, -14, .8, .5)   # bird one, from the right
    lay(X, clip('wings', 8.3, 1.4, 1.95, lo=160, fi=.05, fo=.25), 3.5, -16, -.95, -.55); lay(X, clip('wings', 13, 1.5, 1.95, lo=160, fi=.05, fo=.3), 4.12, -17, -.8, -.5)   # bird two, from the left
    for t, a, g, p in ((4.75, 15.9, -23, .5), (5.35, 18.2, -25, -.5), (6.55, 3.2, -26, -.5), (7.3, 5.7, -27, -.5)): lay(X, clip('wings', a, 1.3, 1.9, lo=160, fi=.15, fo=.35), t, g, p)
    lay(X, clip('wings', 8.3, 1.4, 1.6, lo=140, fi=.08, fo=.4), 5.95, -18, .4, 1.)   # it flies off
    n = notes(K, 24, 6); lay(B, bell(n[0], 3), 3.95, -19, .1); lay(B, bell(n[2], 3), 4.12, -20, .3); lay(B, bell(n[4], 3), 4.29, -21, .45)   # the eyes light
    for t, k, g, p in ((2.03, 5, -30, 0), (5.7, 4, -28, .1), (7.2, 5, -29, .2)): lay(B, bell(n[k], 1.6), t, g, p)
    lay(X, clip('whoosh_deep', .2, 2.8, 1.15, hi=2500, fi=.3, fo=.9), 6.0, -24); lay(B, bell(n[0] - 12, 3.5), 6.95, -19); lay(B, bell(n[2] - 12, 3.5), 6.99, -23)   # tilt, logo
    lay(X, clip('rustle', 6, 1.3, .95, lo=350, fi=.35, fo=.5), 7.95, -20, -.8, -.2); lay(X, clip('rustle', 2.5, 1.3, 1.05, lo=350, fi=.35, fo=.5), 7.98, -20, .8, .2); lay(X, clip('whoosh_air', 0, None, .5), 8.05, -21)   # leaves close
    return m, X + room(B)
def peacock():
    m = music('music_nomadic', 9.009, -24.5, lows=.35); K = key(m); X = bed('birds_light', 1, -43, 500, 9000); B = np.zeros((N, 2)); n = notes(K, 24, 8)
    lay(X, clip('gust', .6, 3.5, 1.5, fi=.15, fo=1.3), 0, -26)   # palace and lotus rise
    lay(X, clip('gust', .5, 4.4, 1.35, fi=.6, fo=1.3), .65, -19); lay(X, clip('whoosh_deep', .1, 3, 1.2, hi=3000, fi=.25, fo=1.2), .8, -23)   # the fan
    for i, (t, p) in enumerate(((.85, 0), (1.15, .25), (1.4, -.3), (1.65, .45), (1.9, -.5))): lay(X, clip('fabric', 2 + 1.5 * i, 2.2, 1.5 + .1 * i, lo=400, fi=.12, fo=.6), t, -21, p * .4, p * 1.6)
    for i, t in enumerate((1.0, 1.3, 1.6)): lay(X, clip('wings', (3.3, 8.4, 15.9)[i], .9, 1.35, lo=300, fi=.1, fo=.4), t, -27, (-.4, .4, 0)[i])   # feathers snapping out
    for t, a, p0, p1, g in ((4.25, 5.7, -1, -.6, -23), (4.85, 13, -.7, -.6, -28), (4.7, 3.2, 1, .7, -24), (5.3, 18.2, .75, .65, -29), (5.05, 8.3, 1, .4, -25)): lay(X, clip('wings', a, 1.1, .95, lo=250, hi=5000, fi=.15, fo=.4), t, g, p0, p1)   # butterflies
    for i, t in enumerate((4.6, 4.88, 5.16, 5.44)): lay(B, bell(n[i], 2.4), t, -22 - i * .7, (0, .25, -.35, .5)[i])   # the shimmer runs outward
    for i, t in enumerate((6.05, 6.43)): lay(B, bell(n[5 + i], 2), t, -24, .1)   # the charm sparkles
    for t, k, g in ((3.0, 5, -30),): lay(B, bell(n[k], 1.6), t, g, .2)
    lay(X, clip('whoosh_deep', .2, 2.8, 1.15, hi=2500, fi=.3, fo=.9), 6.0, -25); lay(B, bell(n[0] - 12, 3.5), 6.95, -19); lay(B, bell(n[2] - 12, 3.5), 6.99, -23)
    lay(X, clip('fabric', 3, 3, 2.3, lo=400, fi=.35, fo=.4), 7.85, -21, .5, 0); lay(X, clip('whoosh_air', 0, None, .5), 8.1, -23)   # the fan folds
    return m, X + room(B)
if __name__ == '__main__':
    out = sys.argv[1]; os.makedirs(out, exist_ok=True); names = 'C C# D D# E F F# G G# A A# B'.split(); print('bell %.0f Hz' % BELL)
    for f in (panther, peacock):
        m, x = f(); print(f.__name__, 'music leans on', [names[i] for i in key(m)[:5]]); x = x * db(3.5); mix = (m + x) * db(2.5)
        for n, s in (('', mix), ('_music', m), ('_sfx', x)):
            p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', '-c:a', 'pcm_s24le', f'{out}/{f.__name__}{n}.wav'], stdin=subprocess.PIPE); p.communicate(s.astype(np.float32).tobytes())
