"""python audio.py: the finished mix -> assets/audio/mix.flac. Real recordings only (see assets/sfx/CREDITS.md), cut to the picture, quiet under the voice."""
import os, subprocess, json, numpy as np
from scipy.signal import butter, sosfilt, resample_poly
H = os.path.dirname(os.path.abspath(__file__)); SR = 48000; END = 53.8; N = int(END * SR); C = {}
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
def jet(a, b, db, hi=2600, fi=.25, fo=.25, src=20, whine=True):
    put('jconst', a, b - a, src, db - 5, 0, fi, fo, lo=45, hi=hi, wide=.013)
    if whine: put('jwhine', a, b - a, 22, db - 13, .15, fi, fo, lo=300, hi=5200, wide=.009)
def wind(a, b, db, src=3): put('wstorm', a, b - a, src, db - 4, 0, .2, .3, lo=120, wide=.017)
def ping(t, db=-21): put('sonar', t, 1.6, PING, db, 0, .004, 1.2, wide=.014)
PING = onsets('sonar', 1.0, 3)[0]
# radar room
put('rumble', 0, 3.5, 3, -36, hi=260, fi=.05, fo=.1, wide=.01); [ping(t) for t in (.10, 2.2)]; put('whooshdeep3', 2.35, 1.15, 0, -15, fi=.5, fo=.1); put('data', 0.0, 2.4, 0, -41, lo=900, fo=.8)
# out into the storm
thunder(3.36, -15, 'th07', 1, 2.6); thunder(4.36, -8.5, 'th06', 0, 3.6); jet(3.35, 12.75, -21); wind(3.35, 14.7, -24)
thunder(5.05, -16, 'th07', 0, 2.8, hi=2500); thunder(6.30, -20, 'th11', 0, 2.5, hi=900, sub=False); thunder(8.42, -13, 'th06', 2, 2.8, hi=4000); thunder(10.85, -13.5, 'th06', 1, 2.8)
put('jby', 4.75, 3.6, 8.6, -19, -.5, .4, 1.2, pan2=.5); put('swooshwind', 8.25, 1.2, 0, -21, -.4, pan2=.4); put('whooshair', 11.6, 1.0, 0, -25, .4, pan2=-.4)
jet(12.65, 17.35, -23, hi=1900); put('servo', 13.10, .72, 21.0, -23, .1, .05, .12, lo=350, hi=5000, rate=1.5); put('cricket', 13.80, None, 0, -24); thunder(13.70, -19, 'th11', 0, 2.4, hi=1100, sub=False); thunder(15.25, -18, 'th07', 2, 2.4, hi=1500)
put('rumble', 15.5, 1.85, 5, -21, 0, 1.5, .08, hi=320); put('whooshdeep', 16.5, .95, 0, -20, fi=.5, fo=.12)
# inside the bay
put('hatch', 17.28, 1.4, onsets('hatch', 1, 2)[0], -22, 0, .004, .8, hi=1800); jet(17.3, 20.82, -30, hi=330, whine=False, fi=.08, fo=.05)
for q in range(9): t = 17.3 + .35 + .13225 * q; put('beep1' if q % 3 else 'beep2', t, .10, 0, -31 + q * .35, (q % 3 - 1) * .35, .003, .05, lo=700)
put('confirm', 18.95, None, 0, -31)
# the doors
put('door', 20.88, 1.35, onsets('door', 2, 3)[0], -13.5, .1, .01, .35, wide=.008); put('servo', 20.90, 1.12, 21.0, -21, 0, .05, .2, lo=250, hi=4200); put('hatch', 20.86, 1.0, onsets('hatch', 1, 2)[0], -16, 0, .003, .6); jet(20.8, 25.15, -21); wind(20.9, 25.2, -20, 14); thunder(21.82, -9.5, 'th06', 3, 3.4)
# one becomes many: every drone drops with its own engine
R = np.random.default_rng(4)
for i in range(22):
    t = 22.42 + i * .104; s = 1 if i % 2 else -1; put('cub', t, 1.5, 12 + (i * 1.9) % 13, -26 + R.uniform(-2, 1), s * R.uniform(.2, .9), .05, .7, lo=220, hi=6000, rate=1.5 + R.uniform(0, .75), pan2=-s * R.uniform(.1, .8))
    if i % 3 == 0: put('whooshair', t - .03, .55, 0, -23, s * .7, .02, .3, rate=1.2 + R.uniform(0, .3), pan2=s * .1)
put('hover', 23.2, 2.0, 3, -25, 0, .9, .15, lo=180, wide=.012); thunder(22.75, -14, 'th07', 3, 2.4, hi=2600); thunder(24.17, -10.5, 'th10', 0, 3.4); put('whooshdeep', 24.55, .7, 0, -18, fi=.35, fo=.1)
# modules
jet(25.1, 27.5, -25, hi=1500); wind(25.1, 27.5, -28); put('hatch', 25.12, .9, onsets('hatch', 1, 2)[0], -18, .1, .003, .6); put('hatch', 25.62, .8, onsets('hatch', 1, 2)[1], -21, -.1, .003, .5)
jet(27.45, 31.12, -28, hi=1100, whine=False); put('swooshwind', 27.38, .8, 0, -20); put('data', 27.55, 1.2, .5, -30, 0, .05, .3, lo=500, wide=.01); put('beepup', 27.66, None, 0, -29)
put('whooshdeep3', 28.70, .9, 0, -21, fi=.3, fo=.4); put('impactsoft', 28.98, 1.6, 0, -19, hi=600)
for q in range(8): put('beep2', 28.98 + q * .205, .08, 0, -33, R.uniform(-.7, .7), .003, .05, lo=600)
put('confirm', 29.45, None, 0, -28)
# what is confirmed: calm air
jet(31.1, 36.58, -27, hi=1400, fi=.15); wind(31.1, 36.55, -31, 30); put('jby', 33.2, 3.2, 9.0, -22, .5, .7, 1.2, pan2=-.5); put('whooshdeep', 35.85, .75, 0, -21, fi=.4, fo=.1)
# only in animation
put('glitchhit', 36.52, None, 0, -17, fo=.5); put('data', 36.8, 2.3, 0, -33, lo=600, wide=.012, fo=.6); put('data', 38.9, 2.2, .4, -34, lo=600, wide=.012, fo=.5); put('rumble', 36.55, 4.7, 4, -31, hi=420, fi=.05, fo=.3); put('beep1', 37.35, None, 0, -32); put('whooshdeep3', 40.45, .9, 0, -18, fi=.4, fo=.08)
# the network
thunder(41.32, -14, 'th06', 1, 3, hi=3000); jet(41.3, 47.7, -26, hi=1700); wind(41.3, 47.7, -27, 40); put('hover', 41.3, 6.3, 2, -32, 0, .5, .5, lo=200, wide=.013)
for q in range(14): put('beep2' if q % 2 else 'beep1', 41.62 + q * .115, .09, 0, -33.5 + q * .2, R.uniform(-.8, .8), .003, .05, lo=800)
thunder(44.06, -14.5, 'th07', 1, 3.2, hi=2600); put('beepup', 44.42, None, 0, -27); put('whooshair', 45.3, 1.2, 0, -25, -.6, pan2=.6)
# closed again
jet(47.65, 49.75, -22, hi=2000, fo=.12); wind(47.6, 49.7, -24, 50); put('door', 47.72, 1.2, onsets('door', 2, 3)[1], -17, 0, .01, .2); put('hatch', 48.86, 1.1, onsets('hatch', 1, 2)[0], -13, 0, .003, .8); put('impactsoft', 48.88, 1.5, 0, -14, hi=300); thunder(48.97, -15, 'th11', 1, 2.0, hi=1600)
put('rumble', 49.65, 4.1, 3, -36, hi=260, fi=.05, fo=1.0); [ping(t, d) for t, d in ((49.72, -22), (51.12, -19), (52.45, -23))]; put('impactsoft', 52.08, 1.7, 0, -18, fo=1.2)
# music: one long dark tone, under everything
b = load('bed', 2)[:N]; b = filt(b, 38, 3800); e = np.interp(np.arange(N) / SR, [0, .6, 3.3, 3.5, 17.2, 17.5, 22.3, 24.9, 25.3, 31, 31.5, 36.5, 41.2, 45, 47.6, 50, 52.6, END], [.5, .8, .8, 1, 1, 1.25, 1.4, 1.6, 1, 1, .85, .9, 1, 1.45, 1.45, .9, .9, 0]); BUS['bed'] += b * e[:, None] * 10 ** (-31 / 20) / np.sqrt((b ** 2).mean())
vo = load(f'{H}/assets/audio/vo.mp3', 1)[:, 0]; v = np.zeros(N); v[:min(N, len(vo))] = vo[:N]; v = filt(v[:, None], 70)[:, 0]; en = np.sqrt(np.convolve(v ** 2, np.ones(2400) / 2400, 'same')); loud = np.sqrt((v[en > en.max() * .1] ** 2).mean()); v = v * 10 ** (-18.5 / 20) / loud
W = json.load(open(f'{H}/assets/audio/vo_words.json')); bp = lambda x: filt(x, 300, 4000); rms = lambda z: 20 * np.log10(np.sqrt((z ** 2).mean()) + 1e-9)
vb = bp(v[:, None])[:, 0]; fb = bp((BUS['fx'] + BUS['bed'] * .7).mean(1)[:, None])[:, 0]; tm = np.arange(N) / SR; L = [(min(w['s'] for w in W if w['l'] == l), max(w['e'] for w in W if w['l'] == l)) for l in range(22)]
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
print('  '.join('%d:%.0f' % (l, db(*[z[int(min(w['s'] for w in W if w['l'] == l) * SR):int(max(w['e'] for w in W if w['l'] == l) * SR)] for z in (vb, f_)])) for l in range(22)))
if os.environ.get('SHOW'):
    for l in range(22):
        a, b = min(w['s'] for w in W if w['l'] == l), max(w['e'] for w in W if w['l'] == l); r = lambda z: 20 * np.log10(np.sqrt((z[int(a * SR):int(b * SR)] ** 2).mean()) + 1e-9); print(l, '%.2f-%.2f voice %.0f fx %.0f music %.0f' % (a, b, r(vb), r(bp(stems[0].mean(1)[:, None])[:, 0]), r(bp(stems[1].mean(1)[:, None])[:, 0])), ' '.join(w['w'] for w in W if w['l'] == l)[:60])
