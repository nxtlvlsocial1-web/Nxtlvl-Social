"""Word and line timings for the ZUREL quadcopter reel, read from the client's ElevenLabs voiceover.

python3 build/timing.py   (from the project root)

build/whisper_words.json holds faster-whisper word timestamps of voice/vo_elevenlabs.mp3. The approved script words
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
    ("hook", "This drone is holding perfectly still in the wind."),
    ("nowings", "No wings. No rudder. No flaps. Just four propellers."),
    ("push", "Each one pushes air down."),
    ("double", "Double its speed, and you get four times the thrust."),
    ("hover", "When all four together match the drone's weight... it hovers."),
    ("twist", "But every spinning prop twists the body the other way."),
    ("cancel", "So two spin clockwise, two counter-clockwise, and the twists cancel out."),
    ("tilt", "To fly forward, it doesn't steer. It tilts."),
    ("back", "The back motors speed up, the nose dips, and the thrust pushes it ahead."),
    ("turn", "To turn, one pair speeds up, the other slows down, and it rotates in place."),
    ("brain", "The brain is the flight controller."),
    ("gyro", "Its gyroscope feels every wobble, up to thousands of times a second, and corrects all four motors before you'd ever notice."),
    ("four", "Four motors. One brain."),
    ("zurel", "ZUREL. Engineered for the mission."),
]
END_HOLD = 2.2      # the end card holds this long after the last word


def norm(w):
    return re.sub(r"[^a-z0-9]", "", w.lower())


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
                                os.path.join(ROOT, "voice", "vo_elevenlabs.mp3")], capture_output=True, text=True).stdout)
    end = round(max(dur, words[-1]["e"]) + END_HOLD, 2)
    json.dump({"words": [{**w, "s": round(w["s"], 3), "e": round(w["e"], 3)} for w in words],
               "lines": {k: [round(v[0], 3), round(v[1], 3)] for k, v in lines.items()}, "vo": round(dur, 3), "end": end},
              open(os.path.join(B, "cues.json"), "w"), indent=1)
    print(f"{len(words)} words, {len(miss)} unmatched {miss}, end {end}")
    for k, v in lines.items():
        print(f"  {k:8} {v[0]:6.2f} {v[1]:6.2f}")


if __name__ == "__main__":
    main()
