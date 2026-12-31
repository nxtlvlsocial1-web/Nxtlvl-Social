"""Sound: his voice (denoised, tight cut, each phrase levelled, EQ + compression), piano bed that dips under the voice, soft accents
on the elements. RAW=... python mix.py renders/master.mp4 renders/OUT.mp4"""
import json, os, subprocess, sys, re
import numpy as np, soundfile as sf
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); RAW = os.environ["RAW"]; SR = 48000; C = f"{ROOT}/cache"
def load(f, ch=1, af=None): return np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", f, "-ac", str(ch), "-ar", str(SR), *(["-af", af] if af else []), "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32).reshape(-1, ch).copy()
K = json.load(open(f"{ROOT}/plan/keep.json")); P = []
for n, L in (("main", K["main"]), ("end", K["end"][:3])):
    x = load(f"{RAW}/dn/{n}.wav")[:, 0]
    for a, b in L:
        s = x[int(round(a * SR)):int(round(b * SR))].copy(); f = int(.008 * SR); r = np.linspace(0, 1, f); s[:f] *= r; s[-f:] *= r[::-1]; P.append(s)
def lev(s):
    m = len(s) // 480; e = np.sqrt((s[:m * 480].reshape(m, 480) ** 2).mean(1)); e = e[e > e.max() * .12]; return 20 * np.log10(np.sqrt((e ** 2).mean()) + 1e-9)
L = np.array([lev(s) for s in P]); d = np.array([len(s) for s in P]) / SR; ix = np.arange(len(P))
g = np.array([-24 - (L * (w := np.exp(-.5 * ((ix - i) / .8) ** 2) * np.minimum(d, 2))).sum() / w.sum() for i in ix]).clip(-10, 14)
sf.write(f"{C}/v0.wav", np.concatenate([s * 10 ** (k / 20) for s, k in zip(P, g)]), SR, subtype="FLOAT")
v = load(f"{C}/v0.wav", 1, "highpass=f=80,equalizer=f=280:t=q:w=1:g=-2.5,equalizer=f=1100:t=q:w=1.2:g=-1.5,equalizer=f=3200:t=q:w=.9:g=4,treble=g=5:f=6500,deesser=i=.25,"
                          "acompressor=threshold=-26dB:ratio=3:attack=6:release=130:makeup=4,acompressor=threshold=-14dB:ratio=4:attack=2:release=60")[:, 0]
DUR = len(v) / SR + 1.9; N = int(DUR * SR); V = np.zeros(N, np.float32); V[:len(v)] = v[:N]
act = np.abs(V) > 0; rms = lambda x: 20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-9); V *= 10 ** ((-18 - rms(V[act])) / 20)
# music: reflective piano for his own story, then the hopeful piece from "sapna har insaan ko dekhna chahiye"; it slips in under the first one's own closing rest (226 s)
X = 222.8; a = load(f"{ROOT}/assets/music/Promises_to_Keep.mp3", 2, "highpass=f=60"); b = load(f"{ROOT}/assets/music/Eternal_Hope.mp3", 2, "highpass=f=60")
def even(m):                                                    # hold the bed at one level: slow gain ride on a 3 s loudness curve
    h = SR // 2; e = np.array([rms(m[max(0, i - 3 * SR // 2):i + 3 * SR // 2]) for i in range(0, len(m), h)]); k = np.clip(-26 - e, -12, 22); return m * (10 ** (np.interp(np.arange(len(m)), np.arange(len(e)) * h, k) / 20))[:, None].astype(np.float32)
nz = lambda m: m[np.argmax(np.abs(m).max(1) > .004):]
def hall(m, sec=4.5, wet=.7):                                  # long soft tail so the piano's rests keep ringing instead of dropping out
    n = int(sec * SR); t = np.arange(n) / SR; rg = np.random.default_rng(3); L2 = 1 << int(np.ceil(np.log2(len(m) + n))); out = m.copy()
    for c in (0, 1):
        ir = rg.standard_normal(n) * np.exp(-t * 6.9 / sec) * np.minimum(t / .03, 1); I = np.fft.rfft(ir, L2); f = np.fft.rfftfreq(L2, 1 / SR); I *= 1 / (1 + (f / 2600) ** 2) * (f > 140)
        w = np.fft.irfft(np.fft.rfft(m[:, c], L2) * I, L2)[:len(m)]; out[:, c] += (w * wet * m[:, c].std() / (w.std() + 1e-9)).astype(np.float32)
    return out
a, b = even(hall(nz(a))), even(nz(b)); M = np.zeros((N, 2), np.float32); xf = 3.0
na = int((X + 5.5) * SR); f = np.ones(na, np.float32); f[-int(xf * SR):] = np.linspace(1, 0, int(xf * SR)) ** 1.3; f[:int(.4 * SR)] *= np.linspace(0, 1, int(.4 * SR)); M[:na] += a[:na] * f[:, None]
st = int(X * SR); nb = N - st; off = max(0, int(0 * SR)); f = np.ones(nb, np.float32); f[:int(xf * SR)] = np.linspace(0, 1, int(xf * SR)) ** .7; M[st:] += b[off:off + nb] * f[:, None]
h = 480; e = np.sqrt((V[:N // h * h].reshape(-1, h) ** 2).mean(1)); on = (e > 10 ** (-38 / 20)).astype(np.float32); y = 0; env = np.zeros(len(on))
for i, o in enumerate(on): y += (o - y) * (.12 if o > y else .012); env[i] = y          # quick dip, slow return
duck = 10 ** (np.interp(np.arange(N), np.arange(len(env)) * h, -6 * env) / 20); G = np.ones(N, np.float32); T = int(1.9 * SR); G[-T:] = 1.35; G[-int(1.1 * SR):] *= np.linspace(1, 0, int(1.1 * SR)) ** 1.2
M *= (duck * G)[:, None].astype(np.float32) * 10 ** (-1.5 / 20)
FX = {"pop": ("pop", -25), "ping": ("ping", -27), "tick": ("click-soft", -25), "swish": ("whoosh-short", -28), "thud": ("impact-bass-2", -22)}; S = np.zeros((N, 2), np.float32); c = {}
for q in json.load(open(f"{ROOT}/plan/sfx.json")):
    n, pk = FX[q["k"]]
    if n not in c: z = load(f"{ROOT}/assets/sfx/{n}.mp3", 2); z = nz(z)[:int(1.2 * SR)]; z[-int(.15 * SR):] *= np.linspace(1, 0, int(.15 * SR))[:, None] if len(z) > .3 * SR else 1; c[n] = z / np.abs(z).max()
    z = c[n] * 10 ** ((pk + q["g"]) / 20); i = int(q["t"] * SR); m = min(len(z), N - i); S[i:i + m] += z[:m]
mix = V[:, None] + M + S; sf.write(f"{C}/mix.wav", mix, SR, subtype="FLOAT"); sf.write(f"{C}/bed.wav", M + S, SR, subtype="FLOAT"); sf.write(f"{C}/voice.wav", V, SR, subtype="FLOAT")
sp = act & (np.repeat(on, h).astype(bool)[:N] if len(on) * h >= N else np.pad(np.repeat(on, h), (0, N - len(on) * h)).astype(bool))
print("duration %.2f  voice %.1f dB  bed under voice %.1f dB  -> voice over bed %.1f dB" % (DUR, rms(V[sp]), rms((M + S)[sp].mean(1)), rms(V[sp]) - rms((M + S)[sp].mean(1))))
print("phrase level sd before %.1f after %.1f dB" % (L.std(), (L + g).std()))
r = subprocess.run(["ffmpeg", "-i", f"{C}/mix.wav", "-af", "loudnorm=I=-14:TP=-1.5:LRA=9:print_format=json", "-f", "null", "-"], capture_output=True, text=True).stderr; j = json.loads(re.search(r"\{[^{}]*\}\s*$", r).group(0))
ln = f"loudnorm=I=-14:TP=-1.5:LRA=9:measured_I={j['input_i']}:measured_TP={j['input_tp']}:measured_LRA={j['input_lra']}:measured_thresh={j['input_thresh']}:offset={j['target_offset']}"
if len(sys.argv) > 2:
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", sys.argv[1], "-i", f"{C}/mix.wav", "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-af", ln, "-ar", "48000", "-c:a", "aac", "-b:a", "256k", "-movflags", "+faststart", "-shortest", sys.argv[2]], check=True)
else: subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f"{C}/mix.wav", "-af", ln, "-ar", "48000", f"{C}/final.wav"], check=True)
print("MIX DONE")
