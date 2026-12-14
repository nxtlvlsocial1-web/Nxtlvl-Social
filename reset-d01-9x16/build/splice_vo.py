"""Swap rule 4 of the Day 1 voiceover for a newly recorded line, then re-time the whole reel.

    python3 build/splice_vo.py <new_rule4_clip.mp3>

Keeps the recorded voice exactly as it is (no speed change, no trimming inside words):
  original VO up to just before "Four"  +  the new clip (edge silence trimmed)  +  original VO from "And five" on.
The gaps around rule 4 keep the original pauses. Writes assets/vo/d01_vo.mp3 (the old one is kept as
d01_vo_v9_edits.mp3), then transcribes the result with faster-whisper and writes plan/words.json.
"""
import json
import shutil
import subprocess
import sys
from pathlib import Path

import numpy as np

P = Path(__file__).resolve().parent.parent
OLD_VO = P / "assets/vo/d01_vo_v9_edits.mp3"          # the Eryn take with "Edits now runs on Mac"
OLD_WORDS = json.loads((P / "plan/words_v9_edits.json").read_text())
OUT = Path(sys.argv[2]) if len(sys.argv) > 2 else P / "assets/vo/d01_vo.mp3"   # 2nd arg: test output
SR = 48000


def load(path, sr=SR):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-ac", "1", "-ar", str(sr), "-f", "f32le", "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).copy()


def trim_edges(a, thr_db=-45, pad=0.04):
    """Cut leading/trailing silence only (never inside the line); keep a short pad so breaths/consonants survive."""
    win = int(0.01 * SR)
    env = np.sqrt(np.convolve(a ** 2, np.ones(win) / win, mode="same"))
    loud = np.nonzero(env > 10 ** (thr_db / 20))[0]
    s, e = max(0, loud[0] - int(pad * SR)), min(len(a), loud[-1] + int(pad * SR))
    return a[s:e]


def main(clip):
    if not OLD_VO.exists():
        shutil.copy(P / "assets/vo/d01_vo.mp3", OLD_VO)
    vo = load(OLD_VO)
    idx = {w["w"].lower().strip(",.:"): i for i, w in reversed(list(enumerate(OLD_WORDS)))}
    i4, iand = idx["four"], idx["four"] + 6
    assert OLD_WORDS[iand]["w"].lower().startswith("and"), OLD_WORDS[iand]
    gap_before = OLD_WORDS[i4]["s"] - OLD_WORDS[i4 - 1]["e"]                  # pause after "buried."
    gap_after = OLD_WORDS[iand]["s"] - OLD_WORDS[iand - 1]["e"]               # pause after "Mac."
    cut_a = OLD_WORDS[i4 - 1]["e"] + 0.06                                     # just after "buried."
    cut_b = OLD_WORDS[iand]["s"] - 0.06                                       # just before "And"
    new = trim_edges(load(clip))
    sil = lambda sec: np.zeros(int(max(0.0, sec) * SR), np.float32)
    out = np.concatenate([vo[: int(cut_a * SR)], sil(gap_before - 0.06), new, sil(gap_after - 0.06), vo[int(cut_b * SR):]])
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-",
                    "-c:a", "libmp3lame", "-b:a", "256k", str(OUT)], input=out.tobytes(), check=True)
    print(f"new rule 4 line: {len(new) / SR:.2f} s; VO {len(vo) / SR:.2f} s -> {len(out) / SR:.2f} s -> {OUT.name}")

    from faster_whisper import WhisperModel
    m = WhisperModel("small", device="cpu", compute_type="int8")
    segs, _ = m.transcribe(load(OUT, 16000), language="en", word_timestamps=True)
    words = []
    for s in segs:
        for w in s.words:
            t = w.word.strip()
            if words and t.startswith("-"):                          # "re" + "-upload" -> one token
                words[-1]["w"] += t; words[-1]["e"] = round(w.end, 3); continue
            words.append({"w": t, "s": round(w.start, 3), "e": round(w.end, 3)})
    wp = P / "plan/words.json" if len(sys.argv) <= 2 else OUT.with_suffix(".json")
    wp.write_text(json.dumps(words, indent=0))
    print(f"{len(words)} words -> {wp}")
    print(" ".join(w["w"] for w in words))


if __name__ == "__main__":
    main(sys.argv[1])
