"""English voiceover via ElevenLabs (premade voice "Sarah", eleven_multilingual_v2), then whisper word timings.
python3 build/voice.py ep1 [ep2 ...]   ->  assets/audio/vo/<ep>.mp3 + plan/words_<ep>.json"""
import json, os, subprocess, sys, urllib.request
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from scripts import tts_text

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VOICE = "EXAVITQu4vr4xnSDxMaL"  # Sarah - Mature, Reassuring, Confident (American)
WHISPER = "/root/.cache/hyperframes/whisper/whisper.cpp/build/bin/whisper-cli"
MODEL_DIR = "/root/.cache/hyperframes/whisper/models"

def words(mp3, ep):
    wav = f"/tmp/xmas6_{ep}.wav"
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", mp3, "-ar", "16000", "-ac", "1", wav], check=True)
    model = next(os.path.join(MODEL_DIR, m) for m in sorted(os.listdir(MODEL_DIR)) if m.startswith("ggml-small"))
    base = f"/tmp/xmas6_{ep}"
    subprocess.run([WHISPER, "-m", model, "-f", wav, "-l", "en", "-ml", "1", "-sow", "-oj", "-of", base], check=True, capture_output=True)
    d = json.load(open(base + ".json"))
    out = []
    for s in d["transcription"]:
        w = s["text"].strip()
        if w:
            out.append([w, s["offsets"]["from"] / 1000, s["offsets"]["to"] / 1000])
    json.dump(out, open(os.path.join(ROOT, f"plan/words_{ep}.json"), "w"), indent=0)
    return out

for ep in sys.argv[1:]:
    text = tts_text(ep)
    body = json.dumps({"text": text, "model_id": "eleven_multilingual_v2",
                       "voice_settings": {"stability": 0.5, "similarity_boost": 0.8, "style": 0.3, "use_speaker_boost": True, "speed": 1.08}}).encode()
    req = urllib.request.Request(f"https://api.elevenlabs.io/v1/text-to-speech/{VOICE}?output_format=mp3_44100_128", data=body,
                                 headers={"xi-api-key": "proxy-injected", "Content-Type": "application/json"})
    out = os.path.join(ROOT, f"assets/audio/vo/{ep}.mp3")
    with urllib.request.urlopen(req, timeout=180) as r:
        open(out, "wb").write(r.read())
        cost = r.headers.get("character-cost")
    dur = subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", out]).decode().strip()
    w = words(out, ep)
    print(ep, "chars", cost, "dur", dur, "words", len(w), "last word end", w[-1][2] if w else None)
