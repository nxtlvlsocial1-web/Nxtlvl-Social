"""Word timestamps of voice/vo.mp3 with faster-whisper -> build/whisper_words.json"""
import json, os
from faster_whisper import WhisperModel
import wave, numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
m = WhisperModel("small.en", device="cpu", compute_type="int8")
segs, _ = m.transcribe(np.frombuffer(wave.open(os.path.join(ROOT, "build", "vo16k.wav")).readframes(10**8), np.int16).astype(np.float32) / 32768, word_timestamps=True, beam_size=5)
words = [{"w": w.word.strip(), "s": round(w.start, 3), "e": round(w.end, 3)} for s in segs for w in s.words]
json.dump(words, open(os.path.join(ROOT, "build", "whisper_words.json"), "w"), indent=1)
print(" ".join(f"{x['w']}[{x['s']:.2f}-{x['e']:.2f}]" for x in words))
