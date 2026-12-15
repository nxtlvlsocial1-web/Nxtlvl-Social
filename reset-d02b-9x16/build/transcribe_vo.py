"""Day 2 concept B: transcribe the owner's Eryn voiceover (assets/vo/d02b_vo.mp3, used exactly as recorded) with faster-whisper
and write plan/words.json (word, start, end). The draft timings stay in plan/words_draft.json."""
import json, pathlib, subprocess
import numpy as np
from faster_whisper import WhisperModel
P = pathlib.Path(__file__).resolve().parent.parent
raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(P / "assets/vo/d02b_vo.mp3"), "-ac", "1", "-ar", "16000", "-f", "f32le", "-"],
                     capture_output=True, check=True).stdout
m = WhisperModel("small", device="cpu", compute_type="int8")
segs, _ = m.transcribe(np.frombuffer(raw, np.float32).copy(), language="en", word_timestamps=True,
                       initial_prompt="Spotify Wrapped. Instagram. Creedom. Cree. Send my 2026 Wrapped. Comment WRAPPED.")
words = []
for s in segs:
    for w in s.words:
        t = w.word.strip()
        if words and t.startswith("-"):
            words[-1]["w"] += t; words[-1]["e"] = round(w.end, 3); continue
        words.append({"w": t, "s": round(w.start, 3), "e": round(w.end, 3)})
# the script must match generate.py token for token: "2026" stays one word, "didn't" one word
assert len(words) == 60, (len(words), [w["w"] for w in words])
(P / "plan/words.json").write_text(json.dumps(words, indent=0))
print(len(words), "words;", " ".join(w["w"] for w in words))
print("last word ends", words[-1]["e"])
