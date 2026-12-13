"""Word and line timings for the ZUREL quadcopter reel, read from the client's ElevenLabs voiceover.

python3 build/timing.py   (from the project root)

build/whisper_words.json holds faster-whisper word timestamps of voice/vo_v2_fit.mp3 (the client's v2 voiceover, 3% faster to fit under 60 s). The approved script words
(SCRIPT below, the text the client voiced) are matched onto them in order, so captions show the script's exact
spelling and punctuation at the voice's timing. Writes build/cues.json: words [{w, s, e, line}], lines {id: [s, e]},
the voiceover duration and the film's end.
"""
import difflib
import json
import os
import re
import subprocess

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
B = os.path.join(ROOT, "build")
SCRIPT = [
    ("hook", "Hold position next to a bridge. In a gust. With no pilot input."),
    ("spec", "That's one line in a spec. Here's how it's met."),
    ("nowings", "No wings. No rudder. No flaps. Just four propellers."),
    ("req1", "Requirement one: stay up."),
    ("push", "The props push air down."),
    ("double", "Double the speed, and you get four times the thrust."),
    ("req2", "Two: don't spin."),
    ("cancel", "Two props turn clockwise, two counter-clockwise."),
    ("twist", "The twists cancel."),
    ("req3", "Three: move."),
    ("tilt", "It tilts."),
    ("back", "The back motors speed up, the nose dips, and thrust pushes it ahead."),
    ("turn", "Speed up one diagonal pair, and it turns in place."),
    ("req4", "Four: the gust."),
    ("gyro", "The gyroscope feels every wobble, and corrects all four motors, thousands of times a second."),
    ("four", "Four motors. One brain."),
    ("trace", "Every requirement, traced back to physics."),
    ("zurel", "ZUREL. Engineered for the mission."),
]
END_HOLD = 1.9      # the end card holds this long after the last word


def norm(w):
    w = re.sub(r"[^a-z0-9]", "", w.lower())
    return {"zural": "zurel", "counterclockwise": "counter"}.get(w, w)     # whisper's spellings of the script words


def main():
    ww = json.load(open(os.path.join(B, "whisper_words.json")))
    # whisper splits "counter-clockwise" and joins nothing else; split the script the same way
    sw = []
    for lid, txt in SCRIPT:
        for tok in txt.split():
            parts = tok.split("-") if "counter-clockwise" in tok else [tok]
            for i, p in enumerate(parts):
                sw.append({"w": p + ("-" if i < len(parts) - 1 else ""), "line": lid})
    a = [norm(w["w"]) for w in sw]
    b = [norm(w["w"]) for w in ww]
    sm = difflib.SequenceMatcher(a=a, b=b, autojunk=False)
    m = {}
    for blk in sm.get_matching_blocks():
        for k in range(blk.size):
            m[blk.a + k] = blk.b + k
    miss = [sw[i]["w"] for i in range(len(sw)) if i not in m]
    # unmatched script words take the gap between their matched neighbours
    for i, w in enumerate(sw):
        if i in m:
            w["s"], w["e"] = ww[m[i]]["s"], ww[m[i]]["e"]
    for i, w in enumerate(sw):
        if "s" not in w:
            p = next((sw[j]["e"] for j in range(i - 1, -1, -1) if "e" in sw[j]), 0)
            n = next((sw[j]["s"] for j in range(i + 1, len(sw)) if "s" in sw[j]), p + .3)
            w["s"], w["e"] = p, n
    # join the split hyphen word back into one caption word
    words = []
    for w in sw:
        if words and words[-1]["w"].endswith("-"):
            words[-1]["w"] += w["w"]; words[-1]["e"] = w["e"]
        else:
            words.append(dict(w))
    lines = {}
    for w in words:
        s, e = lines.get(w["line"], [w["s"], w["e"]])
        lines[w["line"]] = [min(s, w["s"]), max(e, w["e"])]
    dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0",
                                os.path.join(ROOT, "voice", "vo_v2_fit.mp3")], capture_output=True, text=True).stdout)
    end = round(max(dur, words[-1]["e"]) + END_HOLD, 2)
    json.dump({"words": [{**w, "s": round(w["s"], 3), "e": round(w["e"], 3)} for w in words],
               "lines": {k: [round(v[0], 3), round(v[1], 3)] for k, v in lines.items()}, "vo": round(dur, 3), "end": end},
              open(os.path.join(B, "cues.json"), "w"), indent=1)
    print(f"{len(words)} words, {len(miss)} unmatched {miss}, end {end}")
    for k, v in lines.items():
        print(f"  {k:8} {v[0]:6.2f} {v[1]:6.2f}")


if __name__ == "__main__":
    main()
