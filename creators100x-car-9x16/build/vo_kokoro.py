"""CAR reel voice: Kokoro-82M (hexgrad, Apache 2.0), af_heart, the Creators 100X house voice, directed phrase by phrase.
Every phrase has its own speaking speed and the exact second it starts at, so the read slows on the key words, moves through the
connecting ones and always pauses before a reveal. Spoken at that speed by the model: no time-stretch. The closing line
takes a touch of af_nicole for warmth.
  HF_HOME=/root/tts/hf /root/tts/kk/bin/python build/vo_kokoro.py     -> assets/vo/vo.wav, plan/phrases.json"""
import json, pathlib, numpy as np, soundfile as sf
from kokoro import KPipeline
P = pathlib.Path(__file__).resolve().parent.parent; SR = 24000
# (line, text, speed, second it starts at, share of af_nicole)
SCORE = [
 ("a", "Make two clips look like [one](+1).", 1.02, .06, 0),
 ("b", "Not like [this](+1).", .92, 1.76, 0),
 ("c", "Film clip one until the mug covers the [camera](+1).", 1.0, 3.18, 0),
 ("d", "Start clip two behind the [same](+1) mug.", 1.0, 6.05, 0),
 ("e", "Now put them [together](+1).", .96, 8.42, 0),
 ("f", "And it looks like one [shot](+1).", .97, 10.72, 0),
 ("g", "Do it again for the [moon](+1).", .95, 12.9, 0),
 ("h", "Your [hand](+1) works too.", .92, 15.98, 0),
 ("i", "Comment [car](+1) for the full list.", .96, 17.28, 0),
]
pipe = KPipeline(lang_code="a", repo_id="hexgrad/Kokoro-82M")
H, N = pipe.load_voice("af_heart"), pipe.load_voice("af_nicole")
def say(t, s, n):
    t = t.replace("Creedom", "[Creedom](/kɹˈidəm/)")
    a = np.concatenate([np.asarray(a, np.float32) for _, _, a in pipe(t, voice=H * (1 - n) + N * n, speed=s)])
    e = np.sqrt(np.convolve(a ** 2, np.ones(240) / 240, "same")); nz = np.where(e > e.max() * .02)[0]
    a = a[max(nz[0] - 360, 0): nz[-1] + 720].copy(); a[:120] *= np.linspace(0, 1, 120); a[-600:] *= np.linspace(1, 0, 600) ** 2
    return a
def level(a, share=.85, up=13, down=3):
    """Ride the volume so the last word of a line is as loud as the first (the model drops it by 7 to 9 dB). Speed and pitch stay as spoken."""
    w = int(.09 * SR); env = 10 * np.log10(np.convolve(a ** 2, np.hanning(w) / np.hanning(w).sum(), "same") + 1e-10)
    top = np.percentile(env[env > env.max() - 25], 75); on = env > env.max() - 27
    g = np.where(on, np.clip((top - env) * share, -down, up), np.nan); i = np.arange(len(a)); g = np.interp(i, i[on], g[on])
    k = int(.07 * SR); g = np.convolve(np.pad(g, k, "edge"), np.hanning(k) / np.hanning(k).sum(), "same")[k:-k]
    g = g + 2 * np.clip((i / len(a) - .45) / .15, 0, 1)      # and a small push on the closing key word
    if len(a) < .8 * SR: g = g - 4.5 * (1 - np.clip((i / SR - .12) / .06, 0, 1))      # 'The flip.': the key word leads, not 'The'
    a = (a * 10 ** (g / 20)).astype(np.float32); a[-900:] *= np.linspace(1, 0, 900) ** 1.5
    return a
out, ph, t = [], [], 0.
for l, tx, s, at, n in SCORE:
    a = level(say(tx, s, n)); assert at >= t, f"line {l} starts before the last one ends ({t:.2f})"
    ph.append({"line": l, "text": tx, "s": round(at, 3), "e": round(at + len(a) / SR, 3)}); out += [np.zeros(int((at - t) * SR), np.float32), a]; t = at + len(a) / SR
y = np.concatenate(out); (P / "assets/vo").mkdir(parents=True, exist_ok=True); sf.write(P / "assets/vo/raw.wav", y, SR)
(P / "plan/phrases.json").write_text(json.dumps(ph, indent=0))
import subprocess
subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(P / "assets/vo/raw.wav"), "-af",
  "highpass=f=75,equalizer=f=220:t=q:w=1:g=1.5,treble=g=1.5:f=7000,acompressor=threshold=-20dB:ratio=2.5:attack=6:release=90:makeup=1.5,loudnorm=I=-16:TP=-2:LRA=9",
  "-ar", "48000", "-ac", "1", str(P / "assets/vo/vo.wav")], check=True)
for p in ph: print(p["s"], p["e"], p["text"])
print("total", round(len(y) / SR, 2))
