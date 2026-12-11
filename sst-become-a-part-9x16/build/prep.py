"""SST "Become a part of SST" (9:16, 35-40 s): cut, crop and grade the Pexels footage (Pexels licence; plan/footage.json)
into 1080x1920 shots timed to the voice (plan/words.json), and write plan/edl.json. One clean sports grade on every shot
(firm contrast, slightly cool shadows, a soft vignette); the hook's close-ups get a darker, more cinematic version.
None of these clips was used on an earlier SST reel.
python3 build/prep.py
"""
import json
import os
import re
import subprocess

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
W = json.load(open(os.path.join(ROOT, "plan", "words.json")))
start, LW = {}, {}
for w in W:
    start.setdefault(w["line"], w["t0"])
    LW.setdefault(w["line"], []).append(w)


def wt(line, word, nth=1):
    """start time of the nth word in a sentence that begins with `word`"""
    hits = [w["t0"] for w in LW[line] if re.sub(r"[^a-z]", "", w["w"].lower()).startswith(word)]
    if len(hits) < nth:
        raise SystemExit(f"{word} x{nth} not in {line}")
    return hits[nth - 1]


END = max(w["t1"] for w in W)
CARD = round(start["j05"] - .35, 2)   # brief 32-40 s: the end card carries the closing question and the CTA
DUR = round(END + 2.6, 2)            # the brief: hold the end card at least 2 s after the last word
FOOT = os.path.join(ROOT, "footage", "pexels")
# subject x position in each landscape frame (0..1)
SX = {"7671777": .62, "8533150": .4, "11755921": .45, "4446327": .42, "8533476": .45, "9431556": .58, "4745635": .5,
      "8533122": .5, "3192023": .62, "6111054": .5, "9441227": .55, "5916533": .5, "2249402": .5}

# (id, in-point s, starts at, what, dark)  scene by scene, per the brief's storyboard
B2, B3, B4 = start["j01"], start["j02"], start["j03"]
PLAN = [("6326807", 3.0, 0.0, "HOOK close-up: an athlete ties his laces", True),
        ("7671777", 4.0, wt("j00", "science") - .05, "HOOK close-up: a hand grips the bar", True),
        ("8533150", 0.6, wt("j00", "more") - .05, "HOOK close-up: focused eyes before the start", True),
        ("11755921", 4.0, wt("j00", "name") - .1, "HOOK wide: a floodlit cricket ground at night", False),
        ("4446327", 0.3, B2 - .05, "INTRO cricket practice on an open ground", False),
        ("8533476", 1.0, wt("j01", "initiatives") - .05, "INTRO a sprinter drives out of the start", False),
        ("4761425", 3.0, wt("j01", "opportunities") - .05, "INTRO strength and movement: a box jump", False),
        ("9431556", 4.0, wt("j01", "people") - .05, "INTRO a coach directs players at training", False),
        ("4745635", 1.0, wt("j01", "world") - .05, "INTRO an athlete chalks up before a lift", False),
        ("8533122", 14.5, wt("j02", "athlete") - .1, "WHO an athlete in the set position", False),
        ("3192023", 0.3, wt("j02", "enthusiast") - .1, "WHO a fan cheering in the stands", False),
        ("6111054", 4.0, wt("j02", "someone") - .05, "WHO a specialist works through a movement with an athlete", False),
        ("2249402", 2.0, wt("j02", "there") - .1, "WHO a floodlit stadium from above: possibilities to explore", False),
        ("9441227", 1.0, B4 - .1, "INVITE a coach and players at training", False),
        ("5916533", 2.0, start["j04"] - .05, "INVITE an athlete chalks his hands, ready", False),
        ("8533150", 14.8, wt("j04", "become") - .05, "INVITE the sprinter runs into the frame's depth", False),
        ("6217384", 0.0, wt("j04", "journey") - .05, "INVITE the team's hands come together", False)]
GRADE = ("eq=contrast=1.10:saturation=.95:gamma=.97,colorbalance=bs=.05:bm=.02:rh=.02,"
         "curves=master='0/0.02 0.5/0.48 1/0.98',vignette=PI/5")
DARK = ("eq=contrast=1.16:saturation=.85:gamma=.86:brightness=-.04,colorbalance=bs=.08:bm=.03,"
        "curves=master='0/0 0.35/0.24 0.7/0.62 1/0.95',vignette=PI/3.6")


def probe(path):
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height", "-of", "csv=p=0", path],
                       capture_output=True, text=True, check=True)
    w, h = r.stdout.strip().split(",")
    return int(w), int(h)


def main():
    os.makedirs(os.path.join(ROOT, "assets", "video"), exist_ok=True)
    shots = []
    for k, (vid, inn, t, what, dark) in enumerate(PLAN):
        t1 = PLAN[k + 1][2] if k + 1 < len(PLAN) else CARD + .4
        d = round(t1 - t + .4, 2)                    # a short handle for the cuts and the one cross-fade into the card
        src = os.path.join(FOOT, f"{vid}.mp4")
        w, h = probe(src)
        if w / h > 1080 / 1920:                      # landscape: crop a 9:16 window around the subject
            cw = int(h * 1080 / 1920) // 2 * 2
            x = int(min(max(SX.get(vid, .5) * w - cw / 2, 0), w - cw))
            crop = f"crop={cw}:{h}:{x}:0,"
        else:
            ch = int(w * 1920 / 1080) // 2 * 2
            crop = f"crop={w}:{min(ch, h)}:0:{max(0, (h - ch) // 2)},"
        out = os.path.join(ROOT, "assets", "video", f"s{k:02d}.mp4")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(inn), "-t", str(d), "-i", src, "-an", "-vf",
                        f"{crop}scale=1080:1920:flags=lanczos,setsar=1,fps=30,{DARK if dark else GRADE},format=yuv420p",
                        "-c:v", "libx264", "-crf", "17", "-preset", "slow", "-g", "15", out], check=True)
        got = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", out],
                                   capture_output=True, text=True).stdout)
        if got < d - .1:
            print(f"  WARNING s{k:02d} {vid}: only {got:.2f}s of {d:.2f}s (in-point too late)")
        shots.append({"id": f"s{k:02d}", "src": vid, "t": round(t, 3), "d": d, "what": what})
        print(f"s{k:02d} {vid} at {t:5.2f} for {d:4.2f}s  {what}")
    json.dump({"dur": DUR, "card": CARD, "shots": shots}, open(os.path.join(ROOT, "plan", "edl.json"), "w"), indent=1)
    fp = json.load(open(os.path.join(FOOT, "pexels.json")))
    used = {s["src"] for s in shots}
    json.dump({"licence": "Pexels licence: free for commercial use, no attribution required (https://www.pexels.com/license/)",
               "note": "Stock footage (no SST footage was supplied): flag for client review, per the brief. None used on an earlier SST reel.",
               "clips": [{"id": v, "url": f"https://www.pexels.com/video/{v}/", "use": [s["what"] for s in shots if s["src"] == v]} for v in fp if v in used]},
              open(os.path.join(ROOT, "plan", "footage.json"), "w"), indent=1)
    print("dur", DUR, "end card at", CARD)


if __name__ == "__main__":
    main()
