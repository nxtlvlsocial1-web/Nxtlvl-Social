"""Word and line timings for ZUREL reel 5 ("Urban canyon").

python build/timing.py   (from the project root)

Word times come from the recorded voice (build/whisper_words.json, faster-whisper on voice/vo.mp3); the words shown
on screen are the script's own, matched one to one in order, so captions keep the script's spelling at the voice's
timing. Writes build/cues.json: words [{w, s, e, line}], lines {id: [s, e]}, the voice length and the film's end.
"""
import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
B = os.path.join(ROOT, "build")

LINES = [
    ("hook", "In a city like this,"),
    ("lies", "GPS lies."),
    ("fall", "The signal falls from space and hits glass."),
    ("bounce", "It bounces, tower to tower."),
    ("late", "By the time it reaches the car, it's late."),
    ("wrong", "And late means wrong."),
    ("wstreet", "Wrong street,"),
    ("wturn", "wrong turn."),
    ("trust", "So the car stops trusting the sky."),
    ("wheels", "It counts its own wheels,"),
    ("turn", "feels every turn,"),
    ("cams", "matches what its cameras see to the map."),
    ("drift", "Each one drifts on its own."),
    ("hold", "Together, they hold."),
    ("dot", "The dot stops jumping, street by street."),
    ("end", "That's navigation without GPS."),
]
FILM_END = 33.0   # the plate's length (blender/anim.py SHOTS)


def norm(w):
    return re.sub(r"[^a-z0-9']", "", w.lower())


def main():
    heard = json.load(open(os.path.join(B, "whisper_words.json")))
    script = [(lid, w) for lid, txt in LINES for w in txt.split()]
    assert len(heard) == len(script), f"{len(heard)} heard words for {len(script)} script words"
    words, lines = [], {}
    for (lid, w), h in zip(script, heard):
        if norm(w) != norm(h["w"]):
            print(f"  note: script {w!r} heard as {h['w']!r}")
        words.append({"w": w, "s": h["s"], "e": h["e"], "line": lid})
        a, b = lines.get(lid, (h["s"], h["e"]))
        lines[lid] = (round(min(a, h["s"]), 3), round(max(b, h["e"]), 3))
    vo = heard[-1]["e"]
    json.dump({"words": words, "lines": lines, "vo": vo, "end": FILM_END}, open(os.path.join(B, "cues.json"), "w"),
              indent=1)
    for lid, (s, e) in lines.items():
        print(f"{s:6.2f}-{e:6.2f}  {lid}")


if __name__ == "__main__":
    main()
