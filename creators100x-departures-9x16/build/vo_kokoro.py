"""DEPARTURES reel voice: Kokoro-82M (hexgrad, Apache 2.0), af_heart, the Creators 100X house voice, directed phrase by phrase.
Every phrase has its own speaking speed and the exact breath after it, so the read slows on the key words, moves through the
connecting ones and always pauses before a reveal. Spoken at that speed by the model: no time-stretch. The closing line
takes a touch of af_nicole for warmth.
  HF_HOME=/root/tts/hf /root/tts/kk/bin/python build/vo_kokoro.py     -> assets/vo/vo.wav, plan/phrases.json"""
import json, pathlib, numpy as np, soundfile as sf
from kokoro import KPipeline
P = pathlib.Path(__file__).resolve().parent.parent; SR = 24000
# (line, text, speed, breath after in s, share of af_nicole)
SCORE = [
 ("l1", "Your hook just got [cancelled](+1).", .98, .46, 0),
 ("l2", "Hi guys? Cancelled.", .98, .32, 0),
 ("l2", "So today? Cancelled.", 1.0, .32, 0),
 ("l2", "Wait for it? Delayed.", .98, .46, 0),
 ("l3", "They all make people [wait](+1).", .98, .30, 0),
 ("l3", "So start with the point.", 1.0, .40, 0),
 ("l3", "These three, board right away.", 1.0, .50, 0),
 ("l4", "One. Name the mistake.", 1.0, .28, 0),
 ("l4", "Three mistakes I made early.", 1.02, .50, 0),
 ("l5", "Two. Say who it's for.", 1.0, .28, 0),
 ("l5", "If you film alone, do this.", 1.02, .50, 0),
 ("l6", "Three. Show the result first.", 1.0, .28, 0),
 ("l6", "This took me ten minutes.", 1.02, .52, 0),
 ("l7", "Now read your first line.", 1.02, .28, 0),
 ("l7", "If it could open [any](+1) video, change it.", 1.02, .50, 0),
 ("l8", "Comment, hooks,", .95, .20, .12),
 ("l8", "and I'll send you my list.", 1.02, 0, .12),
]
pipe = KPipeline(lang_code="a", repo_id="hexgrad/Kokoro-82M")
H, N = pipe.load_voice("af_heart"), pipe.load_voice("af_nicole")
def say(t, s, n):
    t = t.replace("Creedom", "[Creedom](/kɹˈidəm/)")
    a = np.concatenate([np.asarray(a, np.float32) for _, _, a in pipe(t, voice=H * (1 - n) + N * n, speed=s)])
    e = np.sqrt(np.convolve(a ** 2, np.ones(240) / 240, "same")); nz = np.where(e > e.max() * .02)[0]
    a = a[max(nz[0] - 360, 0): nz[-1] + 720].copy(); a[:120] *= np.linspace(0, 1, 120); a[-600:] *= np.linspace(1, 0, 600) ** 2
    return a
out, ph, t = [np.zeros(int(.06 * SR), np.float32)], [], .06
for l, tx, s, g, n in SCORE:
    a = say(tx, s, n); ph.append({"line": l, "text": tx, "s": round(t, 3), "e": round(t + len(a) / SR, 3)})
    out += [a, np.zeros(int(g * SR), np.float32)]; t += len(a) / SR + g
y = np.concatenate(out); (P / "assets/vo").mkdir(parents=True, exist_ok=True); sf.write(P / "assets/vo/raw.wav", y, SR)
(P / "plan/phrases.json").write_text(json.dumps(ph, indent=0))
import subprocess
subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(P / "assets/vo/raw.wav"), "-af",
  "highpass=f=75,equalizer=f=220:t=q:w=1:g=1.5,treble=g=1.5:f=7000,acompressor=threshold=-20dB:ratio=2.5:attack=6:release=90:makeup=1.5,loudnorm=I=-16:TP=-2:LRA=9",
  "-ar", "48000", "-ac", "1", str(P / "assets/vo/vo.wav")], check=True)
for p in ph: print(p["s"], p["e"], p["text"])
print("total", round(len(y) / SR, 2))
