"""Transcribe every take with faster-whisper (MIT): the words actually said, and when. python build/check_takes.py VOICEDIR"""
import glob
import json
import os
import subprocess
import sys

import numpy as np
from faster_whisper import WhisperModel

D = sys.argv[1]
wm = WhisperModel("small.en", device="cpu", compute_type="int8", cpu_threads=os.cpu_count())
log = {}
for f in sorted(glob.glob(os.path.join(D, "*_[0-4].wav"))):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", f, "-ac", "1", "-ar", "16000", "-f", "f32le", "-"], capture_output=True, check=True).stdout
    a = np.frombuffer(raw, np.float32)
    seg, _ = wm.transcribe(a, word_timestamps=True, beam_size=5, language="en")
    ws = [[w.word.strip(), round(w.start, 2), round(w.end, 2), round(w.probability, 2)] for s in seg for w in s.words]
    v = np.abs(a) > .02
    on = [round(int(np.argmax(v)) / 16000, 2), round((len(a) - int(np.argmax(v[::-1]))) / 16000, 2)]
    k = os.path.basename(f)[:-4]
    log[k] = {"words": ws, "voice": on, "sec": round(len(a) / 16000, 2)}
    print(k, on, " ".join(f"{w[0]}@{w[1]}" for w in ws), "| min p", min((w[3] for w in ws), default=0), flush=True)
json.dump(log, open(os.path.join(D, "takes.json"), "w"), indent=1)
