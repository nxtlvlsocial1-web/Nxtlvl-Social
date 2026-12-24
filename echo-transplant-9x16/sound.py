"""The film's sound, placed on the picture's own times (blender/film.py) around the voiceover.  python sound.py OUT.wav
Real recordings only, all CC0 (assets/sfx/CREDITS.md); the voice is the owner's."""
import os, subprocess, sys
import numpy as np
from scipy.signal import butter, sosfiltfilt
SR, T = 48000, 34.6; N = int(SR * T); H = os.path.dirname(os.path.abspath(__file__)); db = lambda x: 10 ** (x / 20); C = {}
def raw(p):
    if p not in C: C[p] = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', os.path.join(H, 'assets', p), '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True).stdout, np.float32).reshape(-1, 2).astype(np.float64)
    return C[p]
def filt(x, lo=None, hi=None):
    for f, k in ((lo, 'highpass'), (hi, 'lowpass')):
        if f: x = sosfiltfilt(butter(2, f, k, fs=SR, output='sos'), x, axis=0)
    return x
def clip(n, a=0., d=None, speed=1., lo=None, hi=None, fi=.004, fo=.05):   # a piece of a recording, at its own peak = 1
    x = raw(f'sfx/{n}.mp3'); x = x[int(a * SR):int((a + d) * SR) if d else None].mean(1)
    if speed != 1: i = np.arange(0, len(x) - 1, speed); x = np.interp(i, np.arange(len(x)), x)
    x = filt(x, lo, hi).copy(); p, q = max(1, int(fi * SR)), max(1, min(int(fo * SR), len(x))); x[:p] *= np.linspace(0, 1, p); x[-q:] *= np.linspace(1, 0, q) ** 1.5; return x / abs(x).max()
def lay(M, x, t, g, p0=0., p1=None):
    p = np.linspace(p0, p0 if p1 is None else p1, len(x)); th = (p + 1) * np.pi / 4; s = np.stack([x * np.cos(th), x * np.sin(th)], 1) * db(g) * 1.2; i = int(t * SR); j = max(0, -i); k = min(len(s), N - i); M[i + j:i + k] += s[j:k]
def env(pts): t = np.arange(N) / SR; return db(np.interp(t, [p[0] for p in pts], [p[1] for p in pts]))[:, None]   # level in dB over time
def bed(n, a, g, lo=None, hi=None, x=.8):   # a room tone looped under everything
    r = raw(f'sfx/{n}.mp3')[int(a * SR):]; r = r[int(.2 * SR):-int(.4 * SR)]; k = int(x * SR); w = np.linspace(0, 1, k)[:, None]; o = r
    while len(o) < N: o = np.concatenate([o[:-k], o[-k:] * np.sqrt(1 - w) + r[:k] * np.sqrt(w), r[k:]])
    o = filt(o[:N], lo, hi); return o / np.sqrt((o ** 2).mean()) * db(g)
def tick(i, f=1.2):   # one stroke of the clock recording
    x = raw('sfx/tick.mp3').mean(1); w = int(.6 * SR); a = [int(b * SR) + abs(x[int(b * SR):int(b * SR) + w]).argmax() for b in (.5, 1.2, 1.95, 2.65, 3.4, 4.1)][i % 6] / SR; return clip('tick', a - .008, .06, f, lo=700, fi=.002, fo=.03)
beep = lambda f=1.: clip('ekg70', 1.93, .30, f, lo=300, fi=.002, fo=.08)
thump = lambda f=1.: clip('heartbeat', 6.42, .30, f, hi=420, fi=.006, fo=.12)


def main(out):
    X = np.zeros((N, 2)); cuts = [3.05, 5.35, 6.62, 8.55, 10.98, 11.42, 12.72, 16.10, 20.15, 23.95, 27.02, 29.32, 31.22]
    room = bed('ventilation', 0, -43, 120, 7000) * env([(0, 0), (8.5, 0), (8.62, -5), (10.9, -5), (11.4, 0), (12.6, 0), (12.75, -40), (13.6, -40), (13.8, 0), (29.3, 0), (29.45, -8), (31.1, -8), (31.3, 0), (34.0, 0), (34.6, -30)])
    m = raw('sfx/music_hidden.mp3')[int(8.6 * SR):int(8.6 * SR) + N]; m = m - .55 * filt(m, hi=110); m = m / np.sqrt((m ** 2).mean()) * db(-30) * env([(0, -5), (3, -2), (8.4, 1), (8.6, -4), (11.3, 0), (12.55, 3), (12.75, -60), (13.62, -60), (13.72, 1), (16.2, -3), (23.9, -3), (24.2, 0), (29.2, 1), (31.2, -1), (33.6, -2), (34.6, -26)])
    for i in range(6): lay(X, beep(), .35 + .94 * i, -27 if i > 2 else -25, .35)   # the patient, alive
    for i in range(5): lay(X, beep(1.03), 6.0 + .48 * i, -27, .3)   # and in trouble
    fl = clip('flatline', 11.0, 2.75, lo=300, fi=.02, fo=.35); lay(X, fl * np.interp(np.arange(len(fl)) / SR, [0, .5, .9, 2.7], [1, 1, .55, .42]), 8.62, -23, .1)
    # arms: servo motor recording, cut to each move
    for t, a, d, g, p, s in ((.0, 1.0, 1.7, -30, -.5, 1.1), (1.35, 12.0, 1.6, -29, .5, 1.2), (5.30, 1.5, .40, -24, -.3, 1.6), (6.62, 9.5, 1.2, -25, 0, 1.0), (7.9, 21.5, .9, -28, 0, 1.2), (10.98, 12.2, .75, -26, -.2, 1.3), (11.42, 9.0, .95, -25, 0, .95), (12.36, 22.2, .45, -30, 0, 1.6), (13.75, 1.2, 1.8, -33, .5, 1.0), (16.6, 9.4, 1.2, -29, .5, 1.25), (17.85, 22, .6, -31, .5, 1.4), (21.7, 9.2, 1.0, -26, -.5, 1.2), (23.3, 22, .6, -30, -.5, 1.3), (27.05, 1.4, .75, -27, .5, 1.3), (29.40, 9.0, 1.75, -31, -.2, .8), (31.3, 2, 1.4, -34, 0, 1.0)): lay(X, clip('servo', a, d * s, s, lo=160, fi=.06, fo=.18), t, g, p)
    for t, g in ((3.05, -27), (5.35, -26), (10.98, -27), (16.10, -28), (20.15, -28), (23.95, -26), (27.02, -27)): lay(X, clip('whooshdeep', .15, 1.1, 1.3, fi=.12, fo=.5), t - .30, g)   # turns of the picture
    lay(X, clip('impactsoft', 0, 2.6, fo=1.4), 0.0, -21); lay(X, clip('data'), 3.35, -27, -.2, .5); lay(X, clip('data', speed=1.25), 4.25, -28, .3, -.4); lay(X, clip('throb', .2, 1.8, 1.5, fi=.1, fo=.5), 3.3, -24)   # 3:07, the signal leaving
    lay(X, clip('swipe'), 5.40, -22, -.4, .1); lay(X, clip('arc', 11.2, .95, 1.1, lo=500, fi=.01, fo=.2), 5.67, -19, -.35, .25)   # scalpel
    for i, (t, p) in enumerate(((7.75, -.3), (7.80, .3), (7.86, 0), (7.92, -.15), (7.97, .25))): lay(X, clip('sparks', .08 + .06 * i, .12, .8 + .12 * i, lo=250, fo=.09), t, -21 - i, p)   # nerves tearing
    lay(X, clip('whooshdeep3', 1.8, 2.0, 1.2, fi=.7, fo=.7), 6.7, -26); lay(X, clip('impactsoft', 0, 3, .8, fo=1.8), 8.58, -16); lay(X, clip('hum', 2, 2.2, .8, fi=.3, fo=.6), 8.7, -30)   # the light goes out
    lay(X, clip('whooshdeep', .15, 1.3, .9, fi=.25, fo=.5), 11.55, -24); lay(X, clip('arc', 14.4, .5, .9, lo=200, fi=.002, fo=.35), 12.30, -15); lay(X, clip('impactsoft', 0, 1.2, 1.1, fo=.42), 12.28, -13); lay(X, clip('glitchhit'), 12.20, -25)   # contact
    lay(X, thump(), 13.00, -9); lay(X, thump(1.12), 13.24, -12)   # one heartbeat, alone
    lay(X, clip('whooshdeep3', 2.0, 1.4, 1.5, fi=.3, fo=.5), 13.45, -24); lay(X, clip('confirm'), 13.68, -24); lay(X, clip('impactsoft', 0, 2.2, 1.15, fo=1.3), 13.66, -19)   # awake
    for i in range(3): lay(X, beep(1.12), 13.9 + .83 * i, -26, -.3)
    lay(X, clip('whooshair', speed=.7), 14.90, -27)
    for t in (17.72, 18.10): lay(X, clip('beepup', speed=.8), t, -28, .1)
    for i in range(15): lay(X, tick(i, 1.3 + .05 * (i % 3)), 18.47 + i * 1.1 / 15, -27 - (i % 2), .1)   # typing the name
    for i, t in enumerate((20.42, 20.70, 21.0)): lay(X, clip('swooshwind', speed=.6), t - .05, -29 + i, -.2, .6)   # waves to the house
    lay(X, clip('confirm', speed=1.12), 21.02, -26, .5); lay(X, clip('hum', 6, 1.8, 1.6, fi=.1, fo=.3), 21.3, -33, -.4)
    lay(X, clip('arc', 21.6, .42, 1.0, lo=400, fi=.002, fo=.3), 22.97, -17, -.35); lay(X, clip('swipe', speed=.8), 22.90, -23, -.4); lay(X, clip('impactsoft', 0, 1.4, 1.3, fo=.9), 23.0, -21, -.3)   # the cord is cut
    for i, t in enumerate((25.20, 25.42, 25.64, 25.86, 26.02, 26.14)):
        p = -.35 if i % 2 else .35
        if i in (1, 3): lay(X, clip('beepup', speed=.9), t, -27, p)
        else: lay(X, clip('sparks', .1 + .03 * i, .30, 1.0 + .1 * i, lo=300, fo=.2), t, -20 - .7 * i, p); lay(X, clip('impactsoft', 0, .7, 1.7, fo=.5), t, -25, p)   # one after another
    lay(X, clip('sparks', 2.8, .85, .9, lo=200, fi=.002, fo=.5), 27.82, -14, .2, .05); lay(X, clip('glitchhit', speed=.8), 27.62, -21, .2); lay(X, clip('impactsoft', 0, 2.4, .9, fo=1.6), 27.82, -14); lay(X, clip('flatline', 11.5, 1.35, .97, lo=300, fi=.02, fo=.5), 27.98, -29, -.2)   # the slip
    for i, t in enumerate((25.5 + .72 * 3 - .72, 25.5 + .72 * 3)): lay(X, beep(1.12), t, -29, -.3)
    lay(X, clip('impactsoft', 0, 1.6, .7, fo=1.2), 29.32, -19)
    for i, t in enumerate((29.45, 30.05, 30.65, 31.02)): lay(X, thump(), t, -19 + i, 0); lay(X, thump(1.12), t + .20, -22 + i, 0)   # its heart, from inside
    lay(X, clip('respirator', .3, 1.8, .9, fi=.2, fo=.4), 29.4, -31); lay(X, clip('whooshdeep3', 1.6, 1.3, 1.2, fi=.95, fo=.06), 30.0, -24)
    lay(X, clip('impactsoft', 0, 3, 1.0, fo=1.9), 31.24, -17); lay(X, clip('confirm'), 31.70, -23)
    for t in (31.70, 32.53, 33.36, 34.19): lay(X, beep(1.12), t, -26, 0)
    for i in range(4): lay(X, tick(i), 31.62 + i * .075, -24)
    v = np.zeros((N, 2)); a = raw('audio/vo.mp3'); v[:min(N, len(a))] = a[:N]; v = filt(v, lo=70) * env([(0, 3), (1.3, 3), (1.45, 1.5), (5.0, 0), (5.65, 4), (6.1, 4), (6.6, 3), (8.1, 3), (8.6, -1.5), (10.9, -2), (11.4, 0), (29.5, 0), (29.7, 12), (30.95, 12), (31.2, 0)]); e = abs(v).max(1); k = int(.05 * SR); e = np.sqrt(np.convolve(e ** 2, np.ones(k) / k, 'same')); g = np.clip((20 * np.log10(e + 1e-6) + 45) / 20, 0, 1); k = int(.14 * SR); g = np.convolve(g, np.hanning(k) / np.hanning(k).sum(), 'same')[:, None]
    M = v * db(5.2) + m * db(-5.0 * g) + room + X * db(3.5 - 4.0 * g); d = int(.02 * SR); pk = 10 ** (-1.5 / 20)
    from scipy.ndimage import maximum_filter1d, uniform_filter1d   # gentle look-ahead limiter
    need = np.minimum(1, pk / np.maximum(abs(M).max(1), 1e-9)); need = 1 - maximum_filter1d(1 - need, 2 * d); need = uniform_filter1d(need, d); M *= need[:, None]
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-i', '-', '-c:a', 'pcm_s24le', out], stdin=subprocess.PIPE); p.communicate(M.astype(np.float32).tobytes())
    r = lambda x, a, b: 20 * np.log10(np.sqrt((x[int(a * SR):int(b * SR)] ** 2).mean()) + 1e-9)
    print('limiter max %.1f dB' % (20 * np.log10(need.min()))); [print('%.1f-%.1f voice %.0f effects %.0f music %.0f room %.0f' % (a, b, r(v * db(5.2), a, b), r(X * db(3.5 - 4 * g), a, b), r(m * db(-5 * g), a, b), r(room, a, b))) for a, b in zip([0] + cuts, cuts + [T])]


if __name__ == '__main__': main(sys.argv[1])
