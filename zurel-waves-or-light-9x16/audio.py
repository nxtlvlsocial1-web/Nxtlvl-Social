"""python audio.py: the finished mix -> assets/audio/mix.flac. Real recordings only (see assets/sfx/CREDITS.md), cut to the picture, quiet under the voice."""
import os, subprocess, json, numpy as np
from scipy.signal import butter, sosfilt, resample_poly
H = os.path.dirname(os.path.abspath(__file__)); SR = 48000; END = 57.0; N = int(END * SR); C = {}
def load(f, ch=1):
    if (f, ch) not in C: C[f, ch] = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f if '/' in f else f'{H}/assets/sfx/{f}.mp3', '-ac', str(ch), '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32).reshape(-1, ch).astype(np.float64)
    return C[f, ch]
def filt(x, lo=None, hi=None): 
    if lo: x = sosfilt(butter(2, lo, 'high', fs=SR, output='sos'), x, axis=0)
    if hi: x = sosfilt(butter(3, hi, 'low', fs=SR, output='sos'), x, axis=0)
    return x
def onsets(f, gap=2.0, k=9):   # where the hits are in a recording
    x = load(f)[:, 0]; h = SR // 100; e = np.sqrt(np.convolve(x[:len(x) // h * h].reshape(-1, h).std(1) ** 2, np.ones(3) / 3, 'same')); b = np.array([np.median(e[max(0, i - 60):i + 1]) for i in range(len(e))]); s = e / (b + 1e-4) * e; out = []
    for i in np.argsort(-s):
        if all(abs(i - j) > gap * 100 for j in out): out.append(int(i))
        if len(out) >= k: break
    return [max(0, i / 100 - .05) for i in out]
BUS = {'fx': np.zeros((N, 2)), 'bed': np.zeros((N, 2))}
def put(f, t, dur=None, src=0.0, db=-12, pan=0.0, fi=.01, fo=.3, lo=None, hi=None, rate=1.0, bus='fx', rev=False, wide=0.0, pan2=None):   # db = loudness of the loudest 0.3 s
    x = load(f)[int(src * SR):]; d = dur or len(x) / SR; x = x[:int(d * rate * SR) + 1]
    if rate != 1: x = np.interp(np.arange(0, len(x) - 1, rate), np.arange(len(x)), x[:, 0])[:, None]
    x = filt(x.copy(), lo, hi); x = x[::-1] if rev else x; n = len(x); w = max(1, int(.3 * SR)); r = np.sqrt(np.convolve(x[:, 0] ** 2, np.ones(w) / w, 'same').max() + 1e-12); x = x * 10 ** (db / 20) / r; a, b = max(1, int(fi * SR)), max(1, int(fo * SR)); e = np.ones(n); e[:min(a, n)] *= np.linspace(0, 1, a)[:n] ** 1.5; e[-min(b, n):] *= np.linspace(1, 0, b)[-min(b, n):] ** 1.5; x = x[:, 0] * e; p = np.linspace(pan, pan if pan2 is None else pan2, n); l, rr = x * np.cos((p + 1) * np.pi / 4) * 1.414, x * np.sin((p + 1) * np.pi / 4) * 1.414
    if wide: k = int(wide * SR); rr = np.concatenate([np.zeros(k), rr[:-k]])
    i = int(t * SR); j = max(0, -i); i = max(0, i); m = min(n - j, N - i)
    if m > 0: BUS[bus][i:i + m] += np.stack([l, rr], 1)[j:j + m]


TH = {k: onsets(k) for k in ('th06', 'th07', 'th10', 'th11')}
def thunder(t, db, k='th06', i=0, dur=3.2, hi=None, pan=0, sub=True):
    put(k, t, dur, TH[k][i % len(TH[k])], db, pan, .004, dur * .6, hi=hi, wide=.011)
    if sub: put('impactsoft', t, 2.0, 0, db - 3, 0, .004, 1.4, hi=140)
def wind(a, b, db, src=3): put('wstorm', a, b - a, src, db - 4, 0, .12, .25, lo=120, wide=.017)
def rain(a, b, db, src=0, hi=None): put('rain', a, b - a, src, db, 0, .06, .12, lo=650, hi=hi, wide=.019)
def drone(a, b, db, rate=1.0, hi=None, pan=0, pan2=None, fi=.12, fo=.15, src=4): put('hover', a, b - a, src, db, pan, fi, fo, lo=150, hi=hi, rate=rate, wide=.012, pan2=pan2)
def tun(a, b, db): put('rumble', a, b - a, 4, db, 0, .08, .1, hi=240, wide=.012); put('drips', a, min(b - a, 6), 1, db + 3, .4, .05, .3, lo=700, wide=.023)
# 1 the storm
thunder(-.05, -9.5, 'th06', 0, 2.2, hi=5000); rain(0, 2.62, -27); wind(0, 2.6, -28); drone(0, 2.6, -25); thunder(1.40, -11, 'th07', 1, 2.6)
put('whooshdeep3', 1.95, .75, 0, -15, fi=.45, fo=.08)
# 2 time stops: almost silence, one low hit, drops
put('impactsoft', 2.60, 2.4, 0, -11, hi=420, fo=1.8); put('rumble', 2.6, 2.9, 6, -31, hi=180, fi=.02, fo=.3); drone(2.65, 5.4, -36, .42, 900); put('drips', 2.9, 2.4, 2, -30, -.3, .1, .5, lo=900, wide=.021)
put('whooshdeep3', 4.75, .80, 0, -13, fi=.55, fo=.06)
# 3 the dive
thunder(5.52, -9, 'th06', 1, 3.2); rain(5.5, 7.75, -22, 6); wind(5.5, 8.0, -18, 14); drone(5.5, 9.1, -21, 1.25, pan=-.2, pan2=.2); thunder(6.85, -13, 'th07', 0, 2.4, hi=2600); put('whooshdeep', 7.35, .9, 0, -13, fi=.4, fo=.25); put('impactsoft', 7.98, 1.3, 0, -15, hi=500); tun(7.9, 9.1, -25)
# 4 radio: pulses in the air
tun(9.05, 21.05, -30); drone(9.05, 15.6, -28, 1.0, 3800); drone(15.5, 19.3, -27, 1.0, 2600, fo=2.6); drone(19.2, 21.1, -25, 1.12, 4200)
for q in range(11): t = 9.35 + q / 1.7; put('whooshair', t, .5, 0, -31 if t < 12.2 else -28.5, (q % 3 - 1) * .5, .1, .3, hi=2200, rate=.8); put('beep2', t, .1, 0, -37, 0, .003, .06, lo=600)
put('whooshdeep', 12.02, .55, 0, -22, fi=.3, fo=.15)
for q, t in enumerate((15.9, 16.45, 17.0)): put('impactsoft', t, .9, 0, -21 - q, (q - 1) * .4, .004, .5, hi=900)
put('whooshdeep3', 15.6, 3.4, 0, -22, fi=1.2, fo=1.2, rate=.6); put('data', 17.6, 1.6, 0, -34, 0, .3, .5, lo=700, wide=.011)
put('buzz', 19.25, 1.8, 0, -26, .4, .1, .1, lo=250, wide=.013); put('glitchhit', 19.95, .7, 0, -24, -.4, fo=.4); put('data', 19.4, 1.7, .3, -29, -.3, .2, .1, lo=600)
# 5 the picture breaks
drone(21.0, 21.95, -23, 1.2); put('glitchhit', 21.28, .5, 0, -19, .3, fo=.3); put('buzz', 21.2, .8, .2, -20, 0, .02, .05, lo=300); put('glitchhit', 21.66, None, 0, -11, fo=.5); put('data', 21.66, .5, 0, -21, 0, .003, .1, lo=500, wide=.012)
# 6 near silence: the second drone
put('rumble', 22.35, 4.0, 2, -37, hi=200, fi=.5, fo=.4); put('drips', 22.6, 3.4, 3, -31, .5, .1, .4, lo=800, wide=.021); drone(22.9, 26.4, -26, .92, 3400, -.6, .15, .2, .4); put('whooshdeep', 22.75, .9, 0, -21, -.5, .3, .4, pan2=.3)
# 7 glass
tun(26.3, 31.4, -33); drone(26.3, 30.2, -29, .92, 3000, 0, .1, .1, 1.6); put('motor', 26.5, 3.4, 1, -35, 0, .3, .8, lo=900, hi=6000, rate=1.4)
for q in range(8): put('beep1', 28.4 + q * .36, .09, 0, -36 + q * .3, (q % 2) * .6 - .3, .003, .05, lo=1200)
put('whooshdeep3', 30.55, .88, 0, -11, fi=.6, fo=.05); put('impactsoft', 31.40, 1.8, 0, -11, fo=1.3)
put('rumble', 31.4, 7.0, 3, -25, 0, .05, .3, hi=300, wide=.014); put('data', 31.45, 3.4, 0, -31, 0, .05, .4, lo=800, wide=.012); put('data', 34.9, 3.3, .3, -30, 0, .3, .3, lo=800, wide=.013)
for q in range(13): put('whooshair', 31.7 + q * .52, .55, 0, -25, ((-1) ** q) * .75, .05, .3, rate=1.35, pan2=-((-1) ** q) * .75)
put('swooshwind', 36.35, 1.0, 0, -19, .6, .1, .4, pan2=-.6); put('whooshdeep3', 37.55, .9, 0, -12, fi=.6, fo=.05)
# 8 the city in the storm
put('impactsoft', 38.45, 1.8, 0, -13, fo=1.3); thunder(39.0, -11, 'th06', 2, 3.4); rain(38.45, 42.7, -26, 10); wind(38.45, 42.7, -24, 40); thunder(40.8, -12.5, 'th07', 2, 2.8, hi=3000)
for q in range(6): put('whooshair', 38.7 + q * .62, .7, 0, -27, 0, .1, .4, hi=2600)
for q, t in enumerate((39.75, 40.15, 40.50, 40.80, 41.05, 41.27)): put('swooshwind', t - .22, .5, 0, -24 + q * .7, (.8, -.8)[q % 2], .1, .25, lo=180, rate=1.3, pan2=(.95, -.95)[q % 2])   # towers going past
put('whooshdeep3', 40.85, .8, 0, -15, fi=.5, fo=.25); put('impactsoft', 41.48, 1.6, 0, -16, hi=500, fo=1.2); wind(41.4, 42.7, -20, 14)   # and out over the sea
put('whooshdeep', 42.1, .6, 0, -20, fi=.3, fo=.1)
# 9 limits
tun(42.65, 48.2, -32); drone(42.65, 46.3, -29, .92, 2600); put('motor', 42.7, 3.5, 2, -26, 0, .1, .1, lo=500, hi=6500, rate=1.7); put('cricket', 45.55, None, 0, -26, .2)
drone(46.2, 48.25, -27, 1.08, 3200); put('swipe', 46.28, .5, 0, -22, -.3, .01, .2, lo=500); put('cricket', 47.08, None, 0, -21, -.2); put('impactsoft', 47.10, .8, 0, -20, hi=700)
# 10 one, and the other
put('whooshdeep3', 47.6, .62, 0, -16, fi=.4, fo=.05); rain(48.2, 51.95, -25, 3); wind(48.2, 51.95, -27, 24); drone(48.2, 50.05, -24); thunder(48.90, -10.5, 'th06', 3, 2.6)
for q in range(3): put('whooshair', 48.4 + q * .6, .5, 0, -25, 0, .08, .3, hi=2200, rate=.8)
put('swipe', 50.0, .4, 0, -24); drone(50.05, 51.95, -26, .92); thunder(50.58, -12, 'th07', 3, 2.4)
for q in range(5): put('beep1', 50.2 + q * .3, .09, 0, -35, 0, .003, .05, lo=1200)
# 11 out of the mist
rain(51.95, 57, -27, 8); wind(51.95, 57, -26, 50); drone(51.95, 56.6, -25, .92, fo=1.6); put('whooshdeep', 51.9, 1.1, 0, -17, fi=.4, fo=.5); thunder(52.98, -9, 'th06', 0, 3.4); thunder(54.28, -7.5, 'th10', 0, 2.7); put('impactsoft', 54.62, 2.2, 0, -11, fo=1.6); thunder(55.85, -20, 'th11', 1, 1.1, hi=900, sub=False)
# music: one long dark tone, under everything
b = load('bed', 2)[:N]; b = filt(b, 38, 3800); e = np.interp(np.arange(N) / SR, [0, 2.5, 2.7, 5.4, 5.6, 9, 15.5, 21.6, 21.9, 23, 26, 31.3, 31.5, 38.4, 42.6, 43, 48.2, 52, 54.6, 56, END], [1.1, 1.2, .55, .6, 1.4, .95, 1, 1.35, .15, .35, .7, 1, 1.6, 1.7, 1.5, .8, 1.1, 1.4, 1.6, 1.0, 0]); BUS['bed'] += b * e[:, None] * 10 ** (-31 / 20) / np.sqrt((b ** 2).mean())
vo = load(f'{H}/assets/audio/vo.m4a', 1)[:, 0]; v = np.zeros(N); v[:min(N, len(vo))] = vo[:N]; v = filt(v[:, None], 70)[:, 0]; en = np.sqrt(np.convolve(v ** 2, np.ones(2400) / 2400, 'same')); loud = np.sqrt((v[en > en.max() * .1] ** 2).mean()); v = v * 10 ** (-18.5 / 20) / loud
W = json.load(open(f'{H}/assets/audio/vo_words.json')); bp = lambda x: filt(x, 300, 4000); rms = lambda z: 20 * np.log10(np.sqrt((z ** 2).mean()) + 1e-9)
vb = bp(v[:, None])[:, 0]; fb = bp((BUS['fx'] + BUS['bed'] * .7).mean(1)[:, None])[:, 0]; tm = np.arange(N) / SR; NL = max(w['l'] for w in W) + 1; L = [(min(w['s'] for w in W if w['l'] == l), max(w['e'] for w in W if w['l'] == l)) for l in range(NL)]
def track(vals, base, pre=.05, post=.22):   # one value per line, eased in the gaps
    x, y = [0], [base]
    for (a, b), q in zip(L, vals):
        if a - pre > x[-1] + .3: x += [x[-1] + .15, a - pre - .06]; y += [base, base]
        x += [max(a - pre, x[-1] + .01), b + .02]; y += [q, q]
    return np.interp(tm, x + [L[-1][1] + post, END], y + [base, base])
lv = [float(np.clip((-23.5 - rms(vb[int(a * SR):int(b * SR)])) * .8, -4, 9)) for a, b in L]   # level the voice, line by line
v = v * 10 ** (track(lv, 0) / 20); vb = bp(v[:, None])[:, 0]
need = [float(np.clip(10.5 - (rms(vb[int(a * SR):int(b * SR)]) - rms(fb[int(a * SR):int(b * SR)])), 3, 17)) for a, b in L]   # and the effects dip only as far as that line needs
print('voice lift', [round(q) for q in lv]); print('effects dip', [round(q) for q in need]); d = track(need, 0); duck = 10 ** (-d / 20)[:, None]; mus = 10 ** (-np.minimum(d, 4) / 20)[:, None]
stems = BUS['fx'] * duck, BUS['bed'] * mus; m = stems[0] + stems[1] + v[:, None]
def write(x, p, af='anull'): subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-i', '-', '-af', af, '-ar', str(SR), p], input=x.astype(np.float32).tobytes(), check=True)
write(m, f'{H}/assets/audio/mix.flac', 'volume=1.0dB,alimiter=limit=0.80:attack=2:release=60:level=false')
sp = en > en.max() * .15; f_ = bp((stems[0] + stems[1]).mean(1)[:, None])[:, 0]; vb = bp(v[:, None])[:, 0]; db = lambda a, b: 20 * np.log10(np.sqrt((a ** 2).mean()) / np.sqrt((b ** 2).mean() + 1e-12)); print('voice clarity overall %.1f dB' % db(vb[sp], f_[sp]))
print('  '.join('%d:%.0f' % (l, db(*[z[int(min(w['s'] for w in W if w['l'] == l) * SR):int(max(w['e'] for w in W if w['l'] == l) * SR)] for z in (vb, f_)])) for l in range(NL)))
if os.environ.get('SHOW'):
    for l in range(NL):
        a, b = min(w['s'] for w in W if w['l'] == l), max(w['e'] for w in W if w['l'] == l); r = lambda z: 20 * np.log10(np.sqrt((z[int(a * SR):int(b * SR)] ** 2).mean()) + 1e-9); print(l, '%.2f-%.2f voice %.0f fx %.0f music %.0f' % (a, b, r(vb), r(bp(stems[0].mean(1)[:, None])[:, 0]), r(bp(stems[1].mean(1)[:, None])[:, 0])), ' '.join(w['w'] for w in W if w['l'] == l)[:60])
