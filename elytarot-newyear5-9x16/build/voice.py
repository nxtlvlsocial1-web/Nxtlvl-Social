"""English voiceover via ElevenLabs (premade voice "Lily", eleven_v4 with delivery tags), then whisper word timings.
python3 build/voice.py ny1 [ny2 ...]   (--post: redo the trim + timings only)   ->  assets/audio/vo/<ep>.mp3 + plan/words_<ep>.json"""
import json, os, re, subprocess, sys, urllib.request
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from scripts import tts_text

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VOICE = "pFZP5JQG7iQjIQuC4Bku"  # Lily - velvety British actress (premade)
WHISPER = "/root/.cache/hyperframes/whisper/whisper.cpp/build/bin/whisper-cli"
MODEL_DIR = "/root/.cache/hyperframes/whisper/models"

def words(mp3, ep):
    wav = f"/tmp/ny5_{ep}.wav"
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", mp3, "-ar", "16000", "-ac", "1", wav], check=True)
    model = next(os.path.join(MODEL_DIR, m) for m in sorted(os.listdir(MODEL_DIR)) if m.startswith("ggml-small"))
    base = f"/tmp/ny5_{ep}"
    subprocess.run([WHISPER, "-m", model, "-f", wav, "-l", "en", "-ml", "1", "-sow", "-oj", "-of", base], check=True, capture_output=True)
    d = json.load(open(base + ".json"))
    out = []
    for s in d["transcription"]:
        w = s["text"].strip()
        if w:
            out.append([w, s["offsets"]["from"] / 1000, s["offsets"]["to"] / 1000])
    json.dump(out, open(os.path.join(ROOT, f"plan/words_{ep}.json"), "w"), indent=0)
    return out

# Long natural pauses are capped (ElevenLabs v4 pauses generously between sentences); TEMPO speeds a take that is
# still too long for 30 s. The raw take is kept as <ep>_raw.mp3 so this can be redone without a new API call.
MAXGAP, TEMPO = 0.45, {"ny1": 1.08, "ny4": 1.04}

def post(ep):
    raw, out = os.path.join(ROOT, f"assets/audio/vo/{ep}_raw.mp3"), os.path.join(ROOT, f"assets/audio/vo/{ep}.mp3")
    log = subprocess.run(["ffmpeg", "-nostdin", "-i", raw, "-af", f"silencedetect=n=-40dB:d={MAXGAP}", "-f", "null", "-"],
                         capture_output=True, text=True).stderr
    st = [float(x) for x in re.findall(r"silence_start: ([0-9.]+)", log)]
    en = [float(x) for x in re.findall(r"silence_end: ([0-9.]+)", log)]
    cuts = [(a + MAXGAP / 2, b - MAXGAP / 2) for a, b in zip(st, en) if a > 0.05]  # keep MAXGAP of each long pause
    af = "aselect='not(" + "+".join(f"between(t,{a:.3f},{b:.3f})" for a, b in cuts) + ")',asetpts=N/SR/TB" if cuts else "anull"
    if ep in TEMPO:
        af += f",atempo={TEMPO[ep]}"
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", raw, "-af", af, "-c:a", "libmp3lame", "-b:a", "192k", out], check=True)
    return out

args = sys.argv[1:]
only_post = "--post" in args
for ep in [a for a in args if not a.startswith("--")]:
    cost = "-"
    if not only_post:
        text = tts_text(ep)
        body = json.dumps({"text": text, "model_id": "eleven_v4",
                           "voice_settings": {"stability": 0.5, "similarity_boost": 0.8, "style": 0.35, "use_speaker_boost": True, "speed": 1.1}}).encode()
        req = urllib.request.Request(f"https://api.elevenlabs.io/v1/text-to-speech/{VOICE}?output_format=mp3_44100_128", data=body,
                                     headers={"xi-api-key": "proxy-injected", "Content-Type": "application/json"})
        with urllib.request.urlopen(req, timeout=180) as r:
            open(os.path.join(ROOT, f"assets/audio/vo/{ep}_raw.mp3"), "wb").write(r.read())
            cost = r.headers.get("character-cost")
    out = post(ep)
    dur = subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", out]).decode().strip()
    w = words(out, ep)
    print(ep, "chars", cost, "dur", dur, "words", len(w), "last word end", w[-1][2] if w else None)
