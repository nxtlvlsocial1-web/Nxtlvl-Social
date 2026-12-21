"""Word and line timings for ZUREL reel 4 ("Signal in noise").

python3 build/timing.py   (from the project root)

The recorded voice (voice/vo.mp3) splits cleanly on its pauses into the 24 phrases below. Pauses come from
ffmpeg silencedetect; each phrase is matched to one speech run in order, and its words are spread across the run by
syllable weight, so captions keep the script's exact spelling at the voice's timing. Writes build/cues.json:
words [{w, s, e, line}], lines {id: [s, e]}, phrases [[s, e, text]], the voice duration and the film's end.
"""
import json
import os
import re
import subprocess

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VO = os.path.join(ROOT, "voice", "vo.mp3")
OUT = os.path.join(ROOT, "build", "cues.json")

# (line id, phrase); one phrase per speech run in the recording
PHRASES = [
    ("hook", "How does a radar find one aircraft... in a sky full of junk?"),
    ("pulse", "It fires a pulse."),
    ("echo", "Everything it hits sends an echo back."),
    ("rain", "Rain."),
    ("birds", "Birds."),
    ("hills", "Hills. Waves."),
    ("thou", "Thousands of echoes."),
    ("thou", "At once."),
    ("throw", "So it starts throwing them away."),
    ("g1", "Hills don't move."),
    ("g1x", "Gone."),
    ("g2", "Rain and birds are slow."),
    ("g2", "Their echoes barely shift."),
    ("g2x", "Gone."),
    ("g3", "Anything that isn't there on the next sweep?"),
    ("g3x", "Gone."),
    ("left", "What's left is fast."),
    ("left", "Solid."),
    ("left", "There"),
    ("left", "every time."),
    ("target", "That's your target."),
    ("hard", "The hard part was never seeing."),
    ("ignore", "It's knowing what to ignore."),
    ("follow", "Follow for more systems breakdowns."),
]
END_HOLD = 2.6  # end card holds this long after the last word


def duration():
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", VO],
                         capture_output=True, text=True).stdout
    return float(out.strip())


def speech_runs(total):
    log = subprocess.run(["ffmpeg", "-hide_banner", "-i", VO, "-af", "silencedetect=noise=-38dB:d=0.12", "-f",
                          "null", "-"], capture_output=True, text=True).stderr
    starts = [float(x) for x in re.findall(r"silence_start: ([\d.]+)", log)]
    ends = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", log)]
    sil = list(zip(starts, ends + [total] * (len(starts) - len(ends))))
    runs, t = [], 0.0
    for s, e in sil:
        if s - t > 0.05:
            runs.append((t, s))
        t = e
    if total - t > 0.05:
        runs.append((t, total))
    return runs


def syl(w):
    w = re.sub(r"[^a-z]", "", w.lower())
    n = len(re.findall(r"[aeiouy]+", w))
    if w.endswith("e") and n > 1 and not w.endswith("le"):
        n -= 1
    return max(1, n) + 0.35  # a little weight for consonant clusters and the gap between words


def main():
    total = duration()
    runs = speech_runs(total)
    assert len(runs) == len(PHRASES), f"{len(runs)} speech runs for {len(PHRASES)} phrases"
    words, lines, phrases = [], {}, []
    for (lid, txt), (s, e) in zip(PHRASES, runs):
        toks = txt.split()
        wts = [syl(t) for t in toks]
        tot, t = sum(wts), s
        for tok, wt in zip(toks, wts):
            d = (e - s) * wt / tot
            words.append({"w": tok, "s": round(t, 3), "e": round(t + d, 3), "line": lid})
            t += d
        a, b = lines.get(lid, (s, e))
        lines[lid] = (round(min(a, s), 3), round(max(b, e), 3))
        phrases.append([round(s, 3), round(e, 3), txt])
    end = round(runs[-1][1] + END_HOLD, 2)
    json.dump({"words": words, "lines": lines, "phrases": phrases, "vo": round(total, 3), "end": end},
              open(OUT, "w"), indent=1)
    for p in phrases:
        print(f"{p[0]:6.2f}-{p[1]:6.2f}  {p[2]}")
    print("vo", round(total, 2), "end", end)


if __name__ == "__main__":
    main()
