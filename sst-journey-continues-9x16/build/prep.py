"""SST "The Journey Continues" (9:16): cut, crop and grade the Pexels footage (Pexels licence; plan/footage.json) into
1080x1920 shots timed to the voice (plan/words.json), and write plan/edl.json. One navy documentary grade on every shot
(cool shadows, lifted contrast, a soft vignette) so stock from different shooters reads as one film.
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
S3, S4, S5 = start["j05"], start["j08"], start["j10"]


def wt(line, word, nth=1):
    """start time of the nth word in a sentence that begins with `word`"""
    hits = [w["t0"] for w in LW[line] if re.sub(r"[^a-z]", "", w["w"].lower()).startswith(word)]
    if len(hits) < nth:
        raise SystemExit(f"{word} x{nth} not in {line}")
    return hits[nth - 1]
END = max(w["t1"] for w in W)
DUR = round(END + 2.4, 2)          # the name lands, the title line follows, a short hold: about 58-59.5 s (brief 55-60)
CARD = round(start["j12"] - .4, 2)  # brief S6: the end card carries "The work continues. The vision moves forward." and the name
# owner: "different new footage": 21 Pexels clips, none used on an SST reel before (plan/footage.json); the subject's x
# position in each landscape frame
FOOT = os.path.join(ROOT, "footage", "pexels")
SX = {"39425741": .55, "6734222": .5, "9617184": .62, "6100411": .4, "33222598": .72, "9617513": .5, "10620276": .62,
      "36017452": .32, "32336493": .5, "6346221": .45, "7948198": .62, "32788087": .45, "9618046": .7, "32156317": .62,
      "6944071": .22, "35649915": .5}

# (id, in-point s, starts at, what)  scene by scene, per the brief's storyboard
PLAN = [("7612013", 1.0, 0.0, "S1 a fountain pen moves over a page in low light"),
        ("39425741", 2.0, start["j01"] - .2, "S1 a hand writes in a journal, warm lamp"),
        ("6734222", 4.0, start["j01"] + 1.7, "S1 a hand and a notebook in cold blue light"),
        ("9617184", 2.0, start["j02"] - .2, "S2 drawing plans at a desk lamp"),
        ("6100411", 3.0, start["j03"] - .15, "S2 pinning notes to a planning board"),
        ("33222598", 2.0, start["j04"] - .15, "S2 sketching an idea beside a laptop"),
        ("9617513", 3.0, wt("j04", "forward") + .3, "S2 studying a large plan, backlit"),
        ("10620276", 0.0, S3 - .6, "S3 a face lit blue by a screen, darkness around"),
        ("19532053", 3.0, start["j06"] - .2, "S3 a laptop in a dark room, light through blinds"),
        ("36017452", 0.5, wt("j06", "tracking") - .1, "S3 a phone lights up on a bedside table (screen unreadable)"),
        ("32336493", 0.0, wt("j06", "harassment") - .1, "S3 a network of light points (symbolic)"),
        ("6346221", 1.5, wt("j06", "attempts") - .1, "S3 a woman's face in blue screen light, concerned"),
        ("9618040", 2.0, start["j07"] - .15, "S3 end: a figure sits facing the window light (it needs to stop)"),
        ("7948198", 4.0, S4 - .2, "S4 a man in profile in the dark, street lights behind"),
        ("32788087", 3.0, wt("j08", "when", 2) - .1, "S4 a silhouette at a desk under a lamp"),
        ("9618046", 0.0, wt("j08", "question") - .15, "S4 head in hand over papers"),
        ("14470912", 0.0, start["j09"] - .15, "S4 hands open a laptop: the choice to continue"),
        ("6944071", 8.0, S5 - .4, "S5 curtains open, light enters the room"),
        ("35649915", 6.0, S5 + 2.2, "S5 sunrise through a studio window"),
        ("34056836", 0.5, start["j11"] - .1, "S5 morning light across a desk by a window"),
        ("6754817", 1.0, start["j11"] + 1.6, "S5 walking to a lit workstation"),
        ("10577869", 1.0, start["j11"] + 3.3, "S5 a long corridor toward the light (holds to the end card)")]
GRADE = ("eq=contrast=1.08:saturation=.86:gamma=.96,colorbalance=bs=.06:bm=.03:rh=-.02,"
         "curves=master='0/0.03 0.5/0.47 1/0.97',vignette=PI/4.6")


def probe(path):
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height", "-of", "csv=p=0", path],
                       capture_output=True, text=True, check=True)
    w, h = r.stdout.strip().split(",")
    return int(w), int(h)


def main():
    os.makedirs(os.path.join(ROOT, "assets", "video"), exist_ok=True)
    shots = []
    for k, (vid, inn, t, what) in enumerate(PLAN):
        t1 = PLAN[k + 1][2] if k + 1 < len(PLAN) else CARD + .4
        d = round(t1 - t + .5, 2)                    # a half-second handle for the cross-fades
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
                        f"{crop}scale=1080:1920:flags=lanczos,setsar=1,fps=30,{GRADE},format=yuv420p",
                        "-c:v", "libx264", "-crf", "17", "-preset", "slow", "-g", "15", out], check=True)
        shots.append({"id": f"s{k:02d}", "src": vid, "t": round(t, 3), "d": d, "what": what})
        print(f"s{k:02d} {vid} at {t:5.2f} for {d:4.2f}s  {what}")
    json.dump({"dur": DUR, "card": CARD, "shots": shots}, open(os.path.join(ROOT, "plan", "edl.json"), "w"), indent=1)
    print("dur", DUR, "end card at", CARD)


if __name__ == "__main__":
    main()
