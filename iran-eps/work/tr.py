import sys, json, time, wave
import numpy as np
from faster_whisper import WhisperModel
m = WhisperModel("large-v3", device="cpu", compute_type="int8", cpu_threads=4)
for i in sys.argv[1:]:
    t = time.time()
    w = wave.open(f"ep0{i}.wav"); x = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32)/32768.0
    segs, info = m.transcribe(x, word_timestamps=True, beam_size=5, vad_filter=True, condition_on_previous_text=False, language="hi",
        initial_prompt="Iran, Tehran, India, Indian traveller vlog, customs, Sholay, Chaharshanbe Suri.")
    out = [dict(s=round(s.start,2), e=round(s.end,2), text=s.text.strip(),
           words=[dict(w=q.word.strip(), s=round(q.start,2), e=round(q.end,2), p=round(q.probability,2)) for q in s.words]) for s in segs]
    json.dump(dict(lang=info.language, segs=out), open(f"ep0{i}.json","w"), ensure_ascii=False, indent=0)
    print("=====", i, info.language, round(time.time()-t), "s", flush=True)
