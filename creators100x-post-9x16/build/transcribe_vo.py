"""Word times for the captions and cues (faster-whisper) -> plan/words.json, checked against the script."""
import json, pathlib, subprocess, numpy as np
from faster_whisper import WhisperModel
P = pathlib.Path(__file__).resolve().parent.parent
raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(P / "assets/vo/post_vo.wav"), "-ac", "1", "-ar", "16000", "-f", "f32le", "-"], capture_output=True, check=True).stdout
a = np.frombuffer(raw, np.float32).copy(); m = WhisperModel("small", device="cpu", compute_type="int8")
ws = [w for s in m.transcribe(a, language="en", word_timestamps=True, initial_prompt="Do these three things before you post. Write, easy pasta for students. Open media quality. Comment, post, and I will send you my posting checklist.")[0] for w in s.words]
print(" ".join(w.word.strip() for w in ws)); json.dump([{"w": w.word.strip(), "s": round(float(w.start), 3), "e": round(float(w.end), 3)} for w in ws], open(P / "plan/heard.json", "w"), indent=0)
