"""Day 2 (concept A): transcribe the owner's Eryn voiceover (assets/vo/d02a_vo.mp3, used exactly as recorded) with faster-whisper
and write plan/words.json (word, start, end). The draft timings stay in plan/words_draft.json."""
import json, pathlib, subprocess
import numpy as np
from faster_whisper import WhisperModel
P = pathlib.Path(__file__).resolve().parent.parent
raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(P / "assets/vo/d02a_vo.mp3"), "-ac", "1", "-ar", "16000", "-f", "f32le", "-"],
                     capture_output=True, check=True).stdout
m = WhisperModel("small", device="cpu", compute_type="int8")
segs, _ = m.transcribe(np.frombuffer(raw, np.float32).copy(), language="en", word_timestamps=True,
                       initial_prompt="Spotify Wrapped. Instagram. Ask Creedom. Cree checks your numbers. Comment WRAPPED.")
words = []
for s in segs:
    for w in s.words:
        t = w.word.strip()
        if words and t.startswith("-"):
            words[-1]["w"] += t; words[-1]["e"] = round(w.end, 3); continue
        words.append({"w": t, "s": round(w.start, 3), "e": round(w.end, 3)})
for i in range(len(words) - 1):                 # the script writes "most-viewed" as one word
    if words[i]["w"].lower() == "most" and words[i + 1]["w"].lower().startswith("viewed"):
        words[i] = {"w": "most-" + words[i + 1]["w"], "s": words[i]["s"], "e": words[i + 1]["e"]}; del words[i + 1]; break
(P / "plan/words.json").write_text(json.dumps(words, indent=0))
print(len(words), "words;", " ".join(w["w"] for w in words))
print("last word ends", words[-1]["e"])
