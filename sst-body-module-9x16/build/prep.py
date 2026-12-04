"""SST body-understanding reel: cut, crop and grade the Pexels footage (Pexels licence; footage/pexels/pexels.json) into
1080x1920 shots timed to the voice (plan/words.json), and write plan/edl.json. One navy documentary grade on every shot
(cool shadows, lifted contrast, a soft vignette) so stock from different shooters reads as one film.
python3 build/prep.py
"""
import json
import os
import subprocess

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
W = json.load(open(os.path.join(ROOT, "plan", "words.json")))
start = {}
for w in W:
    start.setdefault(w["line"], w["t0"])
END = max(w["t1"] for w in W)
DUR = round(END + 5.2, 2)      # the end card holds for about 9 s (brief: at least 2); keeps the reel inside 40-45 s
CARD = round(start["j08"] - .15, 2)
# v2 (owner: "use different reference videos, these are used before"): 15 new Pexels clips, none used on an SST reel
# before (footage/pexels2/, credits in footage/pexels2/pexels.json); the subject's x position in each landscape frame
FOOT = os.path.join(ROOT, "footage", "pexels2")
SX = {"39959840": .5, "39959841": .4, "4745632": .45, "37115439": .45, "3196218": .55, "32259382": .5, "6572833": .5}

# (id, in-point s, starts at, what)  scene by scene, per the brief's storyboard
PLAN = [("39959841", 0.5, 0.0, "S1 a hand turns a worn cricket ball in low light"),
        ("4745632", 1.0, 1.9, "S1 hands chalk up, dark"),
        ("7672123", 3.5, 3.6, "S1 an athlete breathes against a brick wall"),
        ("38997475", 0.5, start["j01"] - .15, "S2 batter in helmet and pads at the stumps"),
        ("37317943", 4.0, start["j01"] + 1.6, "S2 bowler delivers in the nets"),
        ("37115439", 2.0, start["j01"] + 3.1, "S2 stumps at the crease, batter and bowler beyond"),
        ("35829195", 0.5, start["j02"] - .2, "S3 tying running shoes on a track"),
        ("6454294", 1.0, start["j03"] + 1.0, "S3 a trainer guides a newcomer through lunges"),
        ("3196218", 2.0, start["j04"] - .15, "S4 resistance sprint, towing a sled"),
        ("9033213", 1.0, start["j04"] + 2.4, "S4 box jumps"),
        ("32259382", 0.0, start["j04"] + 4.3, "S4 a sprinter drives out of the start"),
        ("35804207", 0.0, start["j05"] - .15, "S5 batter in the nets, seen through the netting"),
        ("39959840", 1.0, start["j05"] + 2.2, "S5 a worn cricket ball, close, low light"),
        ("37264421", 2.0, start["j06"] - .1, "S5 an athlete sprints toward camera"),
        ("6572833", 2.0, start["j07"] + 1.4, "S5 an athlete, hands on hips, looks into camera")]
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
