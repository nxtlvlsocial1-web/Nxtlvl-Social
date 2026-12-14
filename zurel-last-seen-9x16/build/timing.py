"""Word and line timings for ZUREL reel 2 ("Last seen").

python3 build/timing.py   (from the project root)

With the client's voiceover in voice/vo.mp3 and its faster-whisper word timestamps in build/whisper_words.json, the
approved script words (SCRIPT) are matched onto them in order, so captions show the script's exact spelling at the
voice's timing. Without them it writes estimated timings (about the pace of the quadcopter reel's voice) so the film
can be built and checked before the voice is recorded. Writes build/cues.json: words [{w, s, e, line}], lines
{id: [s, e]}, the voiceover duration and the film's end.
"""
import difflib
import json
import os
import re
import subprocess

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
B = os.path.join(ROOT, "build")
VO = os.path.join(ROOT, "voice", "vo.mp3")
WW = os.path.join(B, "whisper_words.json")
SCRIPT = [
    ("hook", "The screen says the aircraft is right here."),
    ("isnt", "It isn't."),
    ("rew", "Rewind. Watch from one spot."),
    ("one", "One sighting puts one dot on the screen."),
    ("inst", "It shows where the aircraft was at that instant. Not where it's going."),
    ("more", "More sightings come in. The display joins them into a track."),
    ("moving", "Now you can see how it has been moving."),
    ("cloud", "Then it flies into cloud. The sightings stop."),
    ("grey", "The trail turns grey. Last seen."),
    ("stays", "The dot stays put. The aircraft doesn't."),
    ("every", "Every second, it could be farther away."),
    ("back", "There. It comes back out. New sighting. The live dot returns."),
    ("notwhere", "And not where the old track pointed."),
    ("land", "The screen shows what the sensor has seen, not everything that's happening in the sky."),
    ("zurel", "ZUREL. Engineered for the mission."),
]
END_HOLD = 2.1      # the end card holds this long after the last word
GAP = {"isnt": .55, "rew": .45, "zurel": .7}


def norm(w):
    w = re.sub(r"[^a-z0-9]", "", w.lower())
    return {"zural": "zurel", "zorel": "zurel", "gray": "grey"}.get(w, w)


def script_words():
    return [{"w": tok, "line": lid} for lid, txt in SCRIPT for tok in txt.split()]


def estimate(sw):
    t = .25
    prev = None
    for w in sw:
        if prev is not None and w["line"] != prev:
            t += GAP.get(w["line"], .36)
        n = len(re.sub(r"[^A-Za-z0-9]", "", w["w"]))
        d = .1 + .047 * n
        w["s"], w["e"] = round(t, 3), round(t + d, 3)
        t += d + .04
        if re.search(r"[.!?]$", w["w"]):
            t += .22
        elif w["w"].endswith(","):
            t += .12
        prev = w["line"]
    return sw, t


def matched(sw):
    ww = json.load(open(WW))
    a = [norm(w["w"]) for w in sw]
    b = [norm(w["w"]) for w in ww]
    m = {}
    for blk in difflib.SequenceMatcher(a=a, b=b, autojunk=False).get_matching_blocks():
        for k in range(blk.size):
            m[blk.a + k] = blk.b + k
    miss = [sw[i]["w"] for i in range(len(sw)) if i not in m]
    for i, w in enumerate(sw):
        if i in m:
            w["s"], w["e"] = ww[m[i]]["s"], ww[m[i]]["e"]
    for i, w in enumerate(sw):
        if "s" not in w:
            p = next((sw[j]["e"] for j in range(i - 1, -1, -1) if "e" in sw[j]), 0)
            n = next((sw[j]["s"] for j in range(i + 1, len(sw)) if "s" in sw[j]), p + .3)
            w["s"], w["e"] = p, n
    dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", VO],
                               capture_output=True, text=True).stdout)
    return sw, dur, miss


def main():
    sw = script_words()
    if os.path.exists(VO) and os.path.exists(WW):
        words, dur, miss = matched(sw)
        src = "voice"
    else:
        words, dur = estimate(sw)
        miss, src = [], "ESTIMATE (no voiceover yet)"
    lines = {}
    for w in words:
        s, e = lines.get(w["line"], [w["s"], w["e"]])
        lines[w["line"]] = [min(s, w["s"]), max(e, w["e"])]
    end = round(max(dur, words[-1]["e"]) + END_HOLD, 2)
    json.dump({"words": [{**w, "s": round(w["s"], 3), "e": round(w["e"], 3)} for w in words],
               "lines": {k: [round(v[0], 3), round(v[1], 3)] for k, v in lines.items()}, "vo": round(dur, 3),
               "end": end, "src": src},
              open(os.path.join(B, "cues.json"), "w"), indent=1)
    print(f"{src}: {len(words)} words, {len(miss)} unmatched {miss}, end {end}")
    for k, v in lines.items():
        print(f"  {k:9} {v[0]:6.2f} {v[1]:6.2f}")


if __name__ == "__main__":
    main()
