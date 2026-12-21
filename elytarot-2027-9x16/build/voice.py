"""Ely Tarot 2027 reels: English voiceover with Kokoro (local, Apache-2.0 model; voice af_heart), then whisper word timings.
The ElevenLabs account was out of credits (4 left) and Flashloop/Higgsfield had no balance, so this runs locally for free.
Script segments (chunks between two pauses in build/scripts.py) are spoken one take each and joined with the scripted pauses.
python3 build/voice.py preg [job ...]   ->  assets/audio/vo/<ep>.wav + plan/words_<ep>.json"""
import json, os, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from scripts import EPISODES, TAG

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PY = "/root/.venvs/kokoro/bin/python"
VOICE, SPEED, GAP = "af_heart", 1.0, 0.16
WHISPER = "/root/.cache/hyperframes/whisper/whisper.cpp/build/bin/whisper-cli"
MODEL_DIR = "/root/.cache/hyperframes/whisper/models"

SYNTH = r"""
import json, sys, numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
k = Kokoro("/root/.cache/hyperframes/tts/models/kokoro-v1.0.onnx", "/root/.cache/hyperframes/tts/voices/voices-v1.0.bin")
segs, out, voice, speed, gap = json.loads(sys.argv[1]), sys.argv[2], sys.argv[3], float(sys.argv[4]), float(sys.argv[5])
parts, sr = [], 24000
for pause, text in segs:
    a, sr = k.create(text, voice=voice, speed=speed, lang="en-us")
    nz = np.where(np.abs(a) > 0.01)[0]
    a = a[max(0, nz[0] - 240): nz[-1] + 1200] if len(nz) else a
    parts += [np.zeros(int(sr * (gap + pause)), dtype=a.dtype), a]
sf.write(out, np.concatenate(parts[1:]), sr)
"""


def segments(ep):
    """Join chunks into spoken segments; a scripted pause starts a new segment."""
    segs = []
    for c in EPISODES[ep]["chunks"]:
        p, txt = c if isinstance(c, tuple) else (0.0, c)
        txt = TAG.sub("", txt).replace("2027", "twenty twenty-seven")
        if p or not segs:
            segs.append([p, txt])
        else:
            segs[-1][1] += " " + txt
    return segs


def words(wav, ep):
    w16 = f"/tmp/y27_{ep}.wav"
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", wav, "-ar", "16000", "-ac", "1", w16], check=True)
    model = next(os.path.join(MODEL_DIR, m) for m in sorted(os.listdir(MODEL_DIR)) if m.startswith("ggml-small"))
    base = f"/tmp/y27_{ep}"
    subprocess.run([WHISPER, "-m", model, "-f", w16, "-l", "en", "-ml", "1", "-sow", "-oj", "-of", base], check=True, capture_output=True)
    out = [[s["text"].strip(), s["offsets"]["from"] / 1000, s["offsets"]["to"] / 1000]
           for s in json.load(open(base + ".json"))["transcription"] if s["text"].strip()]
    json.dump(out, open(os.path.join(ROOT, f"plan/words_{ep}.json"), "w"), indent=0)
    return out


for ep in sys.argv[1:]:
    wav = os.path.join(ROOT, f"assets/audio/vo/{ep}.wav")
    subprocess.run([PY, "-c", SYNTH, json.dumps(segments(ep)), wav, VOICE, str(SPEED), str(GAP)], check=True, capture_output=True)
    dur = subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", wav]).decode().strip()
    w = words(wav, ep)
    print(ep, "dur", dur, "words", len(w), "last word end", w[-1][2] if w else None)
