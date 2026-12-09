"""Word timings in a given language. python3 build/transcribe_lang.py in.wav out.json model lang"""
import json, sys, wave, numpy as np
from faster_whisper import WhisperModel
src, out, model, lang = sys.argv[1:5]
w_ = wave.open(src); audio = np.frombuffer(w_.readframes(w_.getnframes()), np.int16).astype(np.float32) / 32768
m = WhisperModel(model, device="cpu", compute_type="int8")
segs, _ = m.transcribe(audio, word_timestamps=True, language=lang, condition_on_previous_text=False)
words = [{"w": w.word.strip(), "s": round(w.start, 2), "e": round(w.end, 2)} for s in segs for w in s.words]
json.dump(words, open(out, "w"), ensure_ascii=False, indent=0)
