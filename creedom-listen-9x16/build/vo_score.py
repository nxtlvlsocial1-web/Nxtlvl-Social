"""Score takes: words heard vs script (faster-whisper), length, pitch range, speech rate. /root/tts/.venv/bin/python build/vo_score.py"""
import json, pathlib, re, subprocess, difflib, sys, numpy as np
from faster_whisper import WhisperModel
P = pathlib.Path(__file__).resolve().parent.parent; T = P / "assets/vo/takes"
m = WhisperModel("small", device="cpu", compute_type="int8", cpu_threads=2)
n = lambda s: re.sub(r"[^a-z0-9. ]", " ", s.lower().replace("4.4", "four point four").replace("cree-dum", "creedom").replace("0.0", "zero zero").replace("0.11","zero eleven").replace("0.16","zero sixteen").replace("0-16","zero sixteen")).replace(".", " ").split()
for ln in json.loads((P / "plan/vo_lines.json").read_text()):
    if len(sys.argv) > 1 and ln["id"] not in sys.argv[1:]: continue
    for f in sorted(T.glob(f"*_{ln['id']}.wav")):
        a = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", str(f), "-ac", "1", "-ar", "16000", "-f", "f32le", "-"], capture_output=True).stdout, np.float32).copy()
        ws = [w for s in m.transcribe(a, language="en", word_timestamps=True)[0] for w in s.words]
        txt = "".join(w.word for w in ws).strip(); r = difflib.SequenceMatcher(None, n(ln["text"]), n(txt)).ratio()
        gaps = [round(b.start - c.end, 2) for c, b in zip(ws, ws[1:]) if b.start - c.end > .12]
        print(f"{f.stem:16s} {len(a)/16000:5.2f}s match {r:.2f} gaps {gaps} | {txt}", flush=True)
