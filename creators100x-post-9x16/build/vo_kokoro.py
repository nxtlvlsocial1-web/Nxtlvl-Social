"""POST reel voice: Kokoro-82M (hexgrad, Apache 2.0), af_heart, the Creators 100X house voice, directed phrase by phrase.
Every phrase has its own speaking speed and the exact breath after it, so the read slows on the key words, moves through the
connecting ones and always pauses before a reveal. Spoken at that speed by the model: no time-stretch. The closing line
takes a touch of af_nicole for warmth.
  HF_HOME=/root/tts/hf /root/tts/kk/bin/python build/vo_kokoro.py     -> assets/vo/post_vo.wav, plan/phrases.json"""
import json, pathlib, numpy as np, soundfile as sf
from kokoro import KPipeline
P = pathlib.Path(__file__).resolve().parent.parent; SR = 24000
# (line, text, speed, breath after in s, share of af_nicole)
SCORE = [
 ("l1", "Stop counting on hashtags.", 1.08, .24, 0),
 ("l1", "Do these [three](+1) things, before you post.", 1.14, .42, 0),
 ("l2", "The head of Instagram says hashtags don't get you more reach.", 1.2, .26, 0),
 ("l2", "And now, you only get [five](+1).", 1.06, .46, 0),
 ("l3", "So, number one.", 1.04, .28, 0),
 ("l3", "Write your caption the way people [search](+1).", 1.14, .32, 0),
 ("l3", "Not, new vlog.", 1.04, .24, 0),
 ("l3", "Write, easy pasta for students.", 1.08, .46, 0),
 ("l4", "Number two.", 1.04, .26, 0),
 ("l4", "In your settings, open media quality,", 1.16, .14, 0),
 ("l4", "and turn on, upload at highest quality.", 1.12, .46, 0),
 ("l5", "Number three.", 1.04, .26, 0),
 ("l5", "Tap your caption, and add a [poll](+1).", 1.12, .26, 0),
 ("l5", "Now people can answer with one tap.", 1.14, .46, 0),
 ("l6", "They won't save a weak reel.", 1.06, .26, 0),
 ("l6", "But they're quick, so do them every time.", 1.14, .44, 0),
 ("l7", "Comment, post,", .98, .18, .12),
 ("l7", "and I'll send you my posting checklist.", 1.1, 0, .12),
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
  "-ar", "48000", "-ac", "1", str(P / "assets/vo/post_vo.wav")], check=True)
for p in ph: print(p["s"], p["e"], p["text"])
print("total", round(len(y) / SR, 2))
