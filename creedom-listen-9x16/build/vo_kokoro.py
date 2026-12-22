"""LISTEN reel voice: Kokoro-82M (hexgrad, Apache 2.0), af_heart, the Creators 100X house voice, directed phrase by phrase.
Every phrase has its own speaking speed and the exact breath after it, so the read slows on the key words, moves through the
connecting ones and always pauses before a reveal. Spoken at that speed by the model: no time-stretch. The closing "listen"
line leans on af_nicole (Kokoro's soft, whispery voice) for the whisper.
  HF_HOME=/root/tts/hf /root/tts/kk/bin/python build/vo_kokoro.py     -> assets/vo/listen_vo.wav, plan/phrases.json"""
import json, pathlib, numpy as np, soundfile as sf
from kokoro import KPipeline
P = pathlib.Path(__file__).resolve().parent.parent; SR = 24000
# (line, text, speed, breath after in s, share of af_nicole)
SCORE = [
 ("l1", "If your last reel could talk,", 1.02, .20, 0),
 ("l1", "it would tell you exactly which [second](+1) to fix.", 1.16, .42, 0),
 ("l2", "So... I let it.", 1.0, .30, 0),
 ("l2", "I gave mine to Creedom.", 1.12, .34, 0),
 ("l3", "It watched the whole reel, second by second, like a real viewer would.", 1.16, .40, 0),
 ("l4", "Then, it answered.", 1.02, .42, 0),
 ("l4", "Zero, zero:", 1.04, .16, 0),
 ("l4", "your contrast grabs attention.", 1.16, .26, 0),
 ("l4", "Zero, eleven:", 1.04, .16, 0),
 ("l4", "the card animations show exactly what people get.", 1.2, .40, 0),
 ("l5", "And zero, sixteen:", .98, .26, 0),
 ("l5", "a second feature may split attention, right before the finish.", 1.13, .46, 0),
 ("l6", "The fix?", 1.0, .30, 0),
 ("l6", "Cut those four seconds.", 1.08, .22, 0),
 ("l6", "Keep one focus.", .98, .46, 0),
 ("l7", "It scored it four point four out of five.", 1.16, .28, 0),
 ("l7", "And it says so itself:", 1.14, .14, 0),
 ("l7", "that's not a virality prediction.", 1.12, .24, 0),
 ("l7", "It's how [sharp](+1) your reel is.", 1.02, .44, 0),
 ("l8", "Comment, listen,", .98, .16, .3),
 ("l8", "and I'll send you the link.", 1.1, 0, .3),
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
  "-ar", "48000", "-ac", "1", str(P / "assets/vo/listen_vo.wav")], check=True)
for p in ph: print(p["s"], p["e"], p["text"])
print("total", round(len(y) / SR, 2))
