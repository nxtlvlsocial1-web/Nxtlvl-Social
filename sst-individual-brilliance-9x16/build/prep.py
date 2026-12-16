"""SST "From Individual Brilliance to Systemic Benefits" (9:16, 35-45 s): cut, crop and grade the Pexels footage (Pexels licence; plan/footage.json)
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
CARD = round(start["j05"] - .35, 2)   # brief 38-45 s: the brand close and end card start on "Sports Science Technology"
DUR = round(END + 2.8, 2)            # the brief: hold the end card 2-3 s after the last word
FOOT = os.path.join(ROOT, "footage", "pexels")
# subject x position in each landscape frame (0..1)
SX = {"33923676": .27, "20784262": .55, "18234770": .5, "6084027": .52, "36754728": .5, "9441630": .36}

# (id, in-point s, starts at, what, dark)  scene by scene, per the brief's storyboard
B2, B3, B4 = start["j01"], start["j03"], start["j04"]
PLAN = [("32928952", 0.3, 0.0, "HOOK a batter settles into his stance in the nets", True),
        ("33923676", 0.3, wt("j00", "cricket") - .05, "HOOK close-up: a batter's gloves on the handle, the bowler beyond", True),
        ("32067873", 4.0, wt("j00", "every") - .05, "HOOK close-up: an athlete's eyes lift before the start (every other sport)", True),
        ("32928952", 3.3, wt("j00", "deserves") - .05, "HOOK the batter plays his shot", True),
        ("20784262", 2.0, wt("j00", "detail") - .05, "HOOK wide: a cricket stadium from the air (Eden Gardens, Kolkata)", True),
        ("37317945", 0.6, B2 - .05, "DEMANDS cricket: a bowler's delivery stride in the nets", False),
        ("38997477", 4.6, wt("j01", "sport") - .05, "DEMANDS cricket: a batter plays a drive", False),
        ("32067871", 1.0, wt("j01", "its") - .05, "DEMANDS athletics: a sprinter in the set position", False),
        ("18234770", 3.0, start["j02"] - .05, "DEMANDS football: close control through the cones", False),
        ("6084027", 3.8, wt("j02", "requirements") - .05, "DEMANDS football: a change of direction around the cones", False),
        ("36754728", 1.8, wt("j02", "process") - .05, "DEMANDS cricket: a bowler runs in at the nets", False),
        ("38997514", 0.4, B3 - .05, "APPROACH a coach observes the session", False),
        ("38997513", 5.0, wt("j03", "structured") - .05, "APPROACH a structured batting drill, a line of players", False),
        ("9441630", 2.0, wt("j03", "greater") - .05, "APPROACH a coach explains, crouched with the players", False),
        ("6454295", 2.0, wt("j03", "individual") - .05, "APPROACH one-to-one: a trainer works with an athlete", False),
        ("37317949", 2.6, wt("j03", "needs") - .05, "APPROACH a bowling drill, the coach watching", False),
        ("38997508", 1.4, B4 - .05, "VISION one athlete runs in", False),
        ("38997509", 2.0, wt("j04", "beyond") - .05, "VISION a whole group in the same drill", False),
        ("6078635", 3.0, wt("j04", "create") - .05, "VISION a team huddle around the coach", False),
        ("38997506", 1.5, wt("j04", "wider") - .05, "VISION the whole squad on the field", False)]
GRADE = ("eq=contrast=1.12:saturation=.84:gamma=.93,colorbalance=bs=.06:bm=.03:rh=-.01,"
         "curves=master='0/0.02 0.5/0.46 1/0.96',vignette=PI/4.4")
DARK = ("eq=contrast=1.18:saturation=.80:gamma=.84:brightness=-.04,colorbalance=bs=.08:bm=.03,"
        "curves=master='0/0 0.35/0.23 0.7/0.6 1/0.94',vignette=PI/3.6")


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
                        f"{crop}scale=1080:1920:flags=lanczos,setsar=1,fps=30,{(GRADE if k == 0 else DARK) if dark else GRADE},format=yuv420p",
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
