"""English voiceover via ElevenLabs (premade voice "Sarah", eleven_multilingual_v2). python3 build/voice.py full|cut30"""
import json, os, subprocess, sys, urllib.request
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VOICE = "EXAVITQu4vr4xnSDxMaL"  # Sarah - Mature, Reassuring, Confident (American)
name = sys.argv[1]
text = open(os.path.join(ROOT, f"plan/vo_{name}.txt")).read()
body = json.dumps({"text": text, "model_id": "eleven_multilingual_v2",
                   "voice_settings": {"stability": 0.5, "similarity_boost": 0.8, "style": 0.25, "use_speaker_boost": True, "speed": 0.95}}).encode()
req = urllib.request.Request(f"https://api.elevenlabs.io/v1/text-to-speech/{VOICE}?output_format=mp3_44100_128", data=body,
                             headers={"xi-api-key": "proxy-injected", "Content-Type": "application/json"})
out = os.path.join(ROOT, f"assets/audio/vo/vo_{name}.mp3")
with urllib.request.urlopen(req, timeout=180) as r:
    open(out, "wb").write(r.read()); print("cost", r.headers.get("character-cost"))
print(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", out]).decode().strip())
