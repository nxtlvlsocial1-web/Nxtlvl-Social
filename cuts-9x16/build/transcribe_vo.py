"""CUTS reel: transcribe the owner's Eryn voiceover (assets/vo/cuts_vo.mp3, used exactly as recorded) with faster-whisper
and write plan/words.json (word, start, end)."""
import json, pathlib, subprocess
import numpy as np
from faster_whisper import WhisperModel
P = pathlib.Path(__file__).resolve().parent.parent
raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(P / "assets/vo/cuts_vo.mp3"), "-ac", "1", "-ar", "16000", "-f", "f32le", "-"],
                     capture_output=True, check=True).stdout
m = WhisperModel("small", device="cpu", compute_type="int8")
segs, _ = m.transcribe(np.frombuffer(raw, np.float32).copy(), language="en", word_timestamps=True,
                       initial_prompt="Your reel isn't too long. It's full of gaps. The breath, the um. Comment CUTS.")
words = []
for s in segs:
    for w in s.words:
        t = w.word.strip()
        if words and t.startswith("-"):
            words[-1]["w"] += t; words[-1]["e"] = round(w.end, 3); continue
        words.append({"w": t, "s": round(w.start, 3), "e": round(w.end, 3)})
(P / "plan/words.json").write_text(json.dumps(words, indent=0))
print(len(words), "words;", " ".join(w["w"] for w in words))
for w in words: print(f'{w["s"]:6.2f} {w["e"]:6.2f} {w["w"]}')
