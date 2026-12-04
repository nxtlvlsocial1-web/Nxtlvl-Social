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
SHOTS = json.load(open(os.path.join(ROOT, "footage", "shots.json")))
SX = {str(s["id"]): s.get("subject_x_fraction", .5) for s in SHOTS}

# (id, in-point s, starts at, what)  scene by scene, per the brief's storyboard
PLAN = [("4761423", 2.0, 0.0, "S1 chalked hand, dark gym (motion in the first second)"),
        ("853820", 0.6, 1.75, "S1 tying a shoe"),
        ("8533114", 7.6, 3.4, "S1 hand to the line, set, go"),
        ("15172075", 3.0, start["j01"] - .15, "S2 cricketer batting at the crease"),
        ("6237084", 6.2, start["j01"] + 2.0, "S2 bowler runs in and bowls"),
        ("6077689", 1.0, start["j01"] + 3.25, "S2 agility ladder drill"),
        ("4367640", 0.5, start["j02"] - .2, "S3 a gym-goer looks over the training floor"),
        ("8459966", 2.0, start["j03"] + .4, "S3 recreational athlete warming up"),
        ("6455107", 0.0, start["j04"] - .15, "S4 coach gives guidance"),
        ("8745654", 0.5, start["j04"] + 2.0, "S4 coach and athlete drill on the mitts"),
        ("6388432", 2.0, start["j04"] + 4.5, "S4 box jumps, repeated"),
        ("6767306", 1.5, start["j05"] - .15, "S5 coach raises the whistle"),
        ("8456204", 4.0, start["j05"] + 2.1, "S5 sprinter sets for a timed start"),
        ("3195530", 0.0, start["j06"] + .2, "S5 trainer sets up the session beside an athlete"),
        ("8533114", 10.4, start["j07"] + 1.1, "S5 the sprinter runs toward camera")]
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
        src = os.path.join(ROOT, "footage", "pexels", f"{vid}.mp4")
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
