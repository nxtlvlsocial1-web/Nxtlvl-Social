"""ZUREL reel 3, "Lost link": writes index.html. 1080x1920, 35 fps, about 50.5 s.

The picture is the Blender plate (plates/plate.mp4, rendered by blender/render_plates.ps1 on the laptop; a draft copy
can be made in the container). Everything else is drawn here in HTML and SVG over it:

- the radio link, a glowing line from the controller to the drone's antenna that flickers and breaks when the signal
  drops and draws back in when it returns, anchored to the 3D points in build/tracks.json (per frame, set on hf-seek)
- the flashback grade and the plan card (1 WAIT / 2 CLIMB / 3 RETURN / 4 LAND) that folds into the drone
- the HOME pin, listening rings, the SAFE HEIGHT line, the heading arrow, the path home, the landing brackets
- ZUREL's brand lock: top-left ZUREL / HOW IT WORKS, top-right topic tag, numbered step tags, word captions in Barlow
  Condensed with the key word on a blue chip, the bottom HUD readout and the end card

python3 build/generate.py      (from the project root; build/timing.py writes cues.json, blender/lostlink.py tracks.json)
"""
import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
B = os.path.join(ROOT, "build")
CU = json.load(open(os.path.join(B, "cues.json")))
TRK = json.load(open(os.path.join(B, "tracks.json")))
WORDS, LN, DUR = CU["words"], CU["lines"], CU["end"]
Ls = lambda k: LN[k][0]  # noqa: E731
Le = lambda k: LN[k][1]  # noqa: E731
FPS = TRK["fps"]
SH = {k: (v[0] / FPS, (v[1] + 1) / FPS) for k, v in TRK["shots"].items()}
END_T = SH["K"][1]
A, HIDE = [], []


def add(js):
    A.append("      " + js)


def wd(k, txt, n=0):
    hits = [w for w in WORDS if w["line"] == k and re.sub(r"[^a-z0-9]", "", w["w"].lower()).startswith(txt)]
    if len(hits) <= n:
        raise SystemExit(f"no word {txt!r} in line {k}")
    return hits[n]["s"]


def pt(name, t):
    f = max(0, min(TRK["frames"] - 1, round(t * FPS)))
    p = TRK["pts"][name][f]
    return p[0] * 1080, p[1] * 1920


T = {
    "drop": wd("drop", "dropped"), "pilot0": wd("drop", "pilot"), "who": Ls("who"), "now": wd("who", "now"),
    "drone": Ls("drone"), "told": Ls("told"), "took": wd("told", "took"),
    "s1": Ls("s1"), "wait": wd("s1", "wait"), "blink": Ls("blink"), "hovers": wd("blink", "hovers"), "listens": wd("blink", "listens"),
    "s2": Ls("s2"), "climb": wd("s2", "climb"), "trees": Ls("trees"), "rises": wd("trees", "rises"),
    "s3": Ls("s3"), "turn": wd("s3", "turn"), "saved": Ls("saved"), "spot": wd("saved", "spot"), "flies": wd("saved", "flies"),
    "s4": Ls("s4"), "land": wd("s4", "land"), "slow": Ls("slow"), "started": wd("slow", "started"),
    "back": Ls("back"), "comes": wd("back", "comes"), "pilot": wd("back", "pilot"),
    "good": Ls("good"), "wrong": wd("wrong", "wrong"), "zurel": wd("zurel", "zurel"),
}
T["reconnect"] = T["comes"] + .25          # the link line draws back in on "comes back"
T["touch"] = SH["I"][0] + 4.4               # touchdown in shot I (lostlink.py: lt 4.4)
T["climb0"], T["climb1"] = 18.4, 22.6        # lostlink.py shot F: z rises 18 -> 50 over these seconds
T["yaw0"], T["yaw1"] = 25.27, 26.42          # lostlink.py shot G: yaw to home

KEY = {("dropped", "drop"), ("anymore", "drop"), ("now", "who"), ("drone", "drone"), ("before", "told"), ("took", "told"),
       ("one", "s1"), ("wait", "s1"), ("listens", "blink"), ("hovers", "blink"), ("two", "s2"), ("climb", "s2"),
       ("above", "trees"), ("three", "s3"), ("home", "s3"), ("takeoff", "saved"), ("back", "saved"), ("four", "s4"),
       ("land", "s4"), ("started", "slow"), ("slowly", "slow"), ("back", "back"), ("over", "back"), ("right", "good"),
       ("wrong", "wrong")}


def captions():
    html, allch = [], []
    weak = {"the", "a", "an", "of", "in", "on", "at", "to", "and", "is", "it", "its", "what", "that", "it's", "by", "so",
            "when", "can't", "who's", "was", "do", "does", "they", "if", "isn't", "where", "for"}
    for k, (a, z) in LN.items():
        if k == "zurel":
            continue
        ws = [w for w in WORDS if w["line"] == k]
        chunks, cur = [], []
        for w in ws:
            cur.append(w)
            txt = " ".join(x["w"] for x in cur)
            if re.search(r"[.!?,:]$", w["w"]) or (len(txt) > 16 and w["w"].lower().strip(".,") not in weak) or len(txt) > 20:
                chunks.append(cur)
                cur = []
        if cur:
            chunks.append(cur)
        for ch in chunks:
            allch.append((k, ch, z))
    for n, (k, ch, z) in enumerate(allch):
        nxt = allch[n + 1][1][0]["s"] if n + 1 < len(allch) else END_T
        same = n + 1 < len(allch) and allch[n + 1][0] == k
        t0 = max(0.0, ch[0]["s"] - .04)
        t1 = (nxt - .04) if same else min(nxt - .04, z + .45)
        t1 = min(t1, END_T - .1)
        pid = f"c{n}"
        spans = []
        for x in ch:
            w = x["w"].upper().rstrip(",:")
            w = w.rstrip(".?").replace("...", "")
            key = (re.sub(r"[^a-z]", "", x["w"].lower()), k) in KEY
            spans.append(f'<span class="k">{w}</span>' if key else f"<span>{w}</span>")
        html.append(f'<div class="cap" id="{pid}">{" ".join(spans)}</div>')
        if t0 > 0:
            HIDE.append(f"#{pid}")
            add(f'tl.fromTo("#{pid}",{{opacity:0,y:16,scale:.96}},{{opacity:1,y:0,scale:1,duration:.16,ease:"power3.out"}},{t0:.3f});')
        add(f'tl.to("#{pid}",{{opacity:0,duration:.08}},{t1 - .08:.3f});')
        for j, x in enumerate(ch):
            if (re.sub(r"[^a-z]", "", x["w"].lower()), k) in KEY:
                col = "255,77,77" if k == "drop" else "115,183,255"
                fg = "#FFFFFF" if k == "drop" else "#06121F"
                add(f'tl.fromTo("#{pid} span:nth-child({j + 1})",{{backgroundColor:"rgba({col},0)",color:"#F5F7FA"}},{{backgroundColor:"rgba({col},1)",color:"{fg}",duration:.12}},{max(0.0, x["s"] - .03):.3f});')
    return "".join(html)


def chapters():
    h = []
    rows = [("01", "<em>WAIT</em>", T["s1"] - .1, T["s2"] - .15),
            ("02", "<em>CLIMB</em>", T["s2"] - .1, T["s3"] - .15),
            ("03", "<em>RETURN</em>", T["s3"] - .1, T["s4"] - .15),
            ("04", "<em>LAND</em>", T["s4"] - .1, T["back"] - .2)]
    for i, (n, title, a, b) in enumerate(rows):
        h.append(f'<div class="chap" id="ch{i}"><i>{n}</i><b>STEP {n[1]}: {title}</b></div>')
        HIDE.append(f"#ch{i}")
        add(f'tl.fromTo("#ch{i}",{{opacity:0,x:-24}},{{opacity:1,x:0,duration:.35,ease:"power3.out"}},{a:.3f});')
        add(f'tl.fromTo("#ch{i} i",{{scale:.4}},{{scale:1,duration:.4,ease:"back.out(2.2)"}},{a:.3f});')
        add(f'tl.to("#ch{i}",{{opacity:0,x:16,duration:.25,ease:"power2.in"}},{b - .25:.3f});')
    return "".join(h)


def brand():
    h = '<div id="brand"><span><em>ZUREL</em> / HOW IT WORKS</span><span>FAILSAFE</span></div>'
    add(f'tl.to("#brand",{{opacity:0,duration:.35}},{END_T - .2:.3f});')
    return h


def hud():
    h = ('<div class="hud" id="hud"><i class="tl"></i><i class="tr"></i><i class="bl"></i><i class="br"></i>'
         '<div class="cell"><small>LINK</small><b id="v_link">OK</b></div>'
         '<div class="cell"><small>FLOWN BY</small><b id="v_mode">PILOT</b></div>'
         '<div class="cell"><small id="l_step">PLAN</small><b id="v_step">READY</b></div>'
         '<div class="note"><span id="n_l">ILLUSTRATIVE SCENARIO</span><span id="meter"><span id="m_lab"></span><s><u id="m_fill"></u></s></span></div></div>')
    # hidden in the flashback (the plan card has the stage), back after it, out for the end card
    add(f'tl.to("#hud",{{opacity:0,y:14,duration:.25,ease:"power2.in"}},{SH["D"][0] - .05:.3f});')
    add(f'tl.to("#hud",{{opacity:1,y:0,duration:.35,ease:"power3.out"}},{SH["E"][0] + .1:.3f});')
    add(f'tl.to("#hud",{{opacity:0,y:20,duration:.35,ease:"power2.in"}},{END_T - .35:.3f});')
    return h


def flashback():
    h = ('<div id="fbv"></div><div id="flash"></div>'
         '<div id="fbtag"><span class="rw"><s></s><s></s></span><b>BEFORE TAKEOFF</b></div>'
         '<div id="plan"><div class="ph">THE PLAN <em>// SET BEFORE TAKEOFF</em></div>'
         '<div class="pr"><i>1</i><b>WAIT</b><span>FOR THE LINK</span></div>'
         '<div class="pr"><i>2</i><b>CLIMB</b><span>ABOVE OBSTACLES</span></div>'
         '<div class="pr"><i>3</i><b>RETURN</b><span>TO HOME</span></div>'
         '<div class="pr"><i>4</i><b>LAND</b><span>ON THE PAD</span></div>'
         '<div class="pf">ILLUSTRATIVE SCENARIO</div></div>')
    HIDE.extend(["#fbv", "#flash", "#fbtag", "#plan", "#plan .pr"])
    a, b = SH["D"]
    # a white pop into the memory and back out
    for tt in (a, b):
        add(f'tl.set("#flash",{{opacity:.85}},{tt - .02:.3f});')
        add(f'tl.to("#flash",{{opacity:0,duration:.32,ease:"power2.out"}},{tt:.3f});')
    add(f'tl.set("#fbv",{{opacity:1}},{a:.3f});')
    add(f'tl.set("#fbv",{{opacity:0}},{b:.3f});')
    add(f'tl.set("#plate",{{filter:"saturate(.35) sepia(.45) hue-rotate(175deg) brightness(1.08) contrast(.92)"}},{a:.3f});')
    add(f'tl.set("#plate",{{filter:"none"}},{b:.3f});')
    add(f'tl.fromTo("#fbtag",{{opacity:0,x:-24}},{{opacity:1,x:0,duration:.3,ease:"power3.out"}},{a + .08:.3f});')
    for k in range(3):
        add(f'tl.to("#fbtag .rw",{{opacity:.3,duration:.1,yoyo:true,repeat:1}},{a + .45 + k * .3:.3f});')
    add(f'tl.to("#fbtag",{{opacity:0,duration:.2}},{b - .25:.3f});')
    # the plan card: in on "It was told what to do", rows tick in, then it folds into the drone on "took off"
    t0 = T["told"] - .05
    add(f'tl.fromTo("#plan",{{opacity:0,scale:.9,y:20}},{{opacity:1,scale:1,y:0,duration:.35,ease:"back.out(1.6)"}},{t0:.3f});')
    for i in range(4):
        add(f'tl.fromTo("#plan .pr:nth-of-type({i + 2})",{{opacity:0,x:-30}},{{opacity:1,x:0,duration:.25,ease:"power3.out"}},{t0 + .3 + i * .22:.3f});')
    tf = T["took"] + .05
    dx, dy = pt("drone", tf + .4)
    cx, cy = 540, 372 + 190  # card centre (top 372, about 380 tall)
    add(f'tl.to("#plan",{{x:{dx - cx:.0f},y:{dy - cy:.0f},scale:.04,opacity:0,duration:.5,ease:"power3.in"}},{tf:.3f});')
    add(f'tl.set("#plan",{{opacity:0}},{b:.3f});')
    return h


def labels():
    L = [("lost", "r", "LINK LOST"), ("noin", "w", "NO PILOT INPUT"), ("who", "w", "FLOWN BY: ?"), ("home", "b", "HOME // SAVED AT TAKEOFF"),
         ("listen", "b", "LISTENING FOR THE LINK"), ("safe", "w", "SAFE HEIGHT"), ("clear", "b", "ABOVE TREES AND WIRES"),
         ("head", "b", "HEADING: HOME"), ("path", "b", "STRAIGHT BACK"), ("landed", "b", "LANDED // ON THE PAD"),
         ("rest", "b", "LINK RESTORED"), ("ctl", "w", "PILOT IN CONTROL"), ("plan", "b", "PLAN // DONE")]
    return "".join(f'<div class="anc" data-anc="{k}"><div class="lab {c}" id="lb_{k}">{t}</div></div>' for k, c, t in L)


def endcard():
    h = ('<div id="scrim"></div><div id="endc"><img class="logo" src="assets/img/zurel-logo.svg" alt="ZUREL"/>'
         '<div class="tag">ENGINEERED FOR THE <em>MISSION.</em></div><div class="rule"></div>'
         '<div class="url">ZURELCONTRACTING.COM</div><div class="fol">FOLLOW FOR MORE SYSTEMS BREAKDOWNS</div></div>')
    HIDE.extend(["#scrim", "#endc .logo", "#endc .tag", "#endc .rule", "#endc .url", "#endc .fol"])
    tz = T["zurel"]
    add(f'tl.fromTo("#scrim",{{opacity:0}},{{opacity:1,duration:.6,ease:"power2.inOut"}},{END_T - .35:.3f});')
    add(f'tl.fromTo("#endc .logo",{{opacity:0,scale:.92,filter:"blur(10px)"}},{{opacity:1,scale:1,filter:"blur(0px)",duration:.6,ease:"power3.out"}},{tz - .1:.3f});')
    add(f'tl.fromTo("#endc .rule",{{scaleX:0,opacity:0}},{{scaleX:1,opacity:1,duration:.6,ease:"power2.inOut"}},{tz + .3:.3f});')
    add(f'tl.fromTo("#endc .tag",{{opacity:0,y:20}},{{opacity:1,y:0,duration:.45,ease:"power3.out"}},{wd("zurel", "engineered") - .05:.3f});')
    add(f'tl.fromTo("#endc .url",{{opacity:0}},{{opacity:1,duration:.4}},{Le("zurel") + .1:.3f});')
    add(f'tl.fromTo("#endc .fol",{{opacity:0,y:16}},{{opacity:1,y:0,duration:.4,ease:"power3.out"}},{Le("zurel") + .3:.3f});')
    return h


CSS = """
@font-face { font-family: "Barlow Condensed"; font-weight: 600; src: url("assets/fonts/barlow-condensed-latin-600-normal.woff2") format("woff2"); }
@font-face { font-family: "Barlow Condensed"; font-weight: 700; src: url("assets/fonts/barlow-condensed-latin-700-normal.woff2") format("woff2"); }
@font-face { font-family: "Barlow Condensed"; font-weight: 800; src: url("assets/fonts/barlow-condensed-latin-800-normal.woff2") format("woff2"); }
@font-face { font-family: "Barlow"; font-weight: 500; src: url("assets/fonts/barlow-latin-500-normal.woff2") format("woff2"); }
@font-face { font-family: "IBM Plex Mono"; font-weight: 500; src: url("assets/fonts/ibm-plex-mono-latin-500-normal.woff2") format("woff2"); }
* { margin: 0; padding: 0; box-sizing: border-box; }
html, body { width: 1080px; height: 1920px; overflow: hidden; background: #05080D; }
#root { position: relative; width: 1080px; height: 1920px; overflow: hidden; background: #05080D; font-family: "Barlow", sans-serif; color: #F5F7FA; }
.clip { position: absolute; inset: 0; }
#plate { position: absolute; left: 0; top: 0; width: 1080px; height: 1920px; object-fit: cover; }
#shade { position: absolute; inset: 0; pointer-events: none;
  background: linear-gradient(180deg, rgba(4,7,12,.55) 0, rgba(4,7,12,0) 300px), linear-gradient(0deg, rgba(4,7,12,.5) 0, rgba(4,7,12,0) 640px); }
#fbv { position: absolute; inset: 0; background: radial-gradient(ellipse at 50% 50%, rgba(0,0,0,0) 45%, rgba(6,14,26,.7) 100%),
  repeating-linear-gradient(0deg, rgba(160,200,255,.05) 0 2px, rgba(0,0,0,0) 2px 5px); }
#flash { position: absolute; inset: 0; background: #EAF4FF; }
#ov { position: absolute; left: 0; top: 0; width: 1080px; height: 1920px; overflow: visible; }
#brand { position: absolute; left: 70px; right: 70px; top: 258px; display: flex; justify-content: space-between; font: 500 23px/1 "IBM Plex Mono"; letter-spacing: 4px; color: #E4E9EE; text-shadow: 0 2px 10px rgba(0,0,0,.85), 0 0 4px rgba(0,0,0,.9), 0 0 18px rgba(10,16,28,.8); }
#brand em { font-style: normal; color: #A3D0FF; }
.chap { position: absolute; left: 70px; top: 312px; display: flex; align-items: center; gap: 20px; }
.chap i { display: grid; place-items: center; width: 64px; height: 64px; border-radius: 50%; background: #73B7FF; color: #06121F; font: 800 34px/1 "Barlow Condensed"; font-style: normal; box-shadow: 0 0 24px rgba(115,183,255,.45); }
.chap b { font: 700 64px/1 "Barlow Condensed"; letter-spacing: 1px; color: #F5F7FA; text-shadow: 0 4px 24px rgba(0,0,0,.7); }
.chap em { font-style: normal; color: #73B7FF; }
#fbtag { position: absolute; left: 70px; top: 312px; display: flex; align-items: center; gap: 18px; }
#fbtag .rw { display: flex; } #fbtag .rw s { width: 0; height: 0; border-top: 22px solid transparent; border-bottom: 22px solid transparent; border-right: 30px solid #CFE5FF; }
#fbtag b { font: 700 60px/1 "Barlow Condensed"; letter-spacing: 2px; color: #E6F1FF; text-shadow: 0 0 24px rgba(115,183,255,.5), 0 4px 20px rgba(0,0,0,.6); }
#plan { position: absolute; left: 190px; width: 700px; top: 372px; padding: 20px 28px 16px; background: rgba(6,12,22,.78); border: 1px solid rgba(115,183,255,.7); border-radius: 10px; box-shadow: 0 0 40px rgba(115,183,255,.25); transform-origin: 50% 50%; }
#plan .ph { font: 500 24px/1 "IBM Plex Mono"; letter-spacing: 3px; color: #A4CEFF; margin-bottom: 18px; } #plan .ph em { font-style: normal; color: #7E8A96; }
#plan .pr { display: flex; align-items: center; gap: 22px; padding: 7px 0; border-top: 1px solid rgba(245,247,250,.1); }
#plan .pr i { display: grid; place-items: center; width: 48px; height: 48px; border-radius: 50%; border: 2px solid #73B7FF; font: 800 32px/1 "Barlow Condensed"; font-style: normal; color: #73B7FF; }
#plan .pr b { font: 700 56px/1 "Barlow Condensed"; letter-spacing: 1px; color: #F5F7FA; width: 210px; }
#plan .pr span { font: 500 24px/1 "IBM Plex Mono"; letter-spacing: 2px; color: #B9C2CB; }
#plan .pf { margin-top: 12px; font: 500 19px/1 "IBM Plex Mono"; letter-spacing: 3px; color: #7E8A96; text-align: right; }
.cap { position: absolute; left: 0; right: 0; top: 1170px; white-space: nowrap; text-align: center; font: 700 82px/1.05 "Barlow Condensed"; letter-spacing: 1.5px; color: #F5F7FA; text-shadow: 0 4px 22px rgba(0,0,0,.85), 0 0 2px rgba(0,0,0,.6); }
.cap span { display: inline-block; padding: 2px 10px 4px; border-radius: 8px; }
.cap .k { text-shadow: none; }
.hud { position: absolute; left: 90px; right: 90px; top: 1312px; display: flex; flex-wrap: wrap; justify-content: center; padding: 18px 10px 16px; background: rgba(6,9,14,.66); border: 1px solid rgba(245,247,250,.14); }
.hud > i { position: absolute; width: 14px; height: 14px; border-color: #73B7FF; border-style: solid; border-width: 0; }
.hud .tl { left: -1px; top: -1px; border-left-width: 2px; border-top-width: 2px; } .hud .tr { right: -1px; top: -1px; border-right-width: 2px; border-top-width: 2px; }
.hud .bl { left: -1px; bottom: -1px; border-left-width: 2px; border-bottom-width: 2px; } .hud .br { right: -1px; bottom: -1px; border-right-width: 2px; border-bottom-width: 2px; }
.hud .cell { flex: 1; padding: 0 12px; border-left: 1px solid rgba(245,247,250,.12); text-align: center; } .hud .cell:first-of-type { border-left: 0; }
.hud small { display: block; font: 500 21px/1 "IBM Plex Mono"; letter-spacing: 3px; color: #A6ACB2; margin-bottom: 12px; white-space: nowrap; }
.hud b { display: block; font: 700 56px/1 "Barlow Condensed"; letter-spacing: 1px; color: #F5F7FA; white-space: nowrap; }
.hud b.on { color: #73B7FF; } .hud b.red { color: #FF5A52; } .hud b.grey { color: #9AA1A8; }
.hud .note { flex-basis: 100%; margin-top: 14px; padding: 0 14px; display: flex; justify-content: space-between; align-items: center; font: 500 19px/1 "IBM Plex Mono"; letter-spacing: 3px; color: #A6ACB2; }
#meter { display: flex; align-items: center; gap: 12px; } #meter s { display: block; width: 180px; height: 8px; border: 1px solid rgba(245,247,250,.35); }
#meter u { display: block; height: 100%; width: 0; background: #73B7FF; box-shadow: 0 0 10px rgba(115,183,255,.6); }
.anc { position: absolute; left: 0; top: 0; width: 0; height: 0; }
.lab { position: absolute; left: 0; top: 0; opacity: 0; padding: 9px 15px 10px; font: 500 28px/1 "IBM Plex Mono"; letter-spacing: 2px; white-space: nowrap; border-radius: 4px; background: rgba(6,9,14,.76); transform-origin: 0 50%; }
.lab.b { color: #A4CEFF; border: 1px solid rgba(115,183,255,.8); } .lab.w { color: #F5F7FA; border: 1px solid rgba(245,247,250,.55); }
.lab.r { color: #FFFFFF; background: #E5332A; border: 1px solid #FF8A80; font: 700 40px/1 "Barlow Condensed"; letter-spacing: 3px; padding: 10px 18px 11px; box-shadow: 0 0 30px rgba(229,51,42,.55); }
#pin { position: absolute; left: 0; top: 0; width: 0; height: 0; }
#pin .pi { position: absolute; left: -26px; top: -78px; width: 52px; height: 78px; transform-origin: 50% 100%; opacity: 0; }
#scrim { position: absolute; inset: 0; background: #05080D; }
#endc { position: absolute; inset: 0; }
#endc .logo { position: absolute; left: 50%; top: 700px; width: 640px; margin-left: -320px; }
#endc .rule { position: absolute; left: 270px; right: 270px; top: 870px; height: 1px; background: linear-gradient(90deg, rgba(115,183,255,0), #73B7FF, rgba(115,183,255,0)); }
#endc .tag { position: absolute; left: 0; right: 0; top: 905px; text-align: center; font: 700 76px/1 "Barlow Condensed"; letter-spacing: 2px; color: #F5F7FA; }
#endc .tag em { font-style: normal; color: #73B7FF; }
#endc .url { position: absolute; left: 0; right: 0; top: 1015px; text-align: center; font: 500 26px/1 "IBM Plex Mono"; letter-spacing: 6px; color: #8A9096; }
#endc .fol { position: absolute; left: 50%; top: 1360px; transform: translateX(-50%); white-space: nowrap; padding: 18px 30px 20px; border: 1px solid rgba(115,183,255,.6); background: rgba(115,183,255,.08); font: 500 26px/1 "IBM Plex Mono"; letter-spacing: 3px; color: #DCEBFF; }
"""

PIN = ('<div id="pin"><svg class="pi" viewBox="0 0 52 78"><defs><filter id="pg" x="-50%" y="-50%" width="200%" height="200%">'
       '<feGaussianBlur stdDeviation="3"/></filter></defs>'
       '<path d="M26 76 C26 76 4 46 4 26 A22 22 0 1 1 48 26 C48 46 26 76 26 76Z" fill="#73B7FF" filter="url(#pg)" opacity=".55"/>'
       '<path d="M26 76 C26 76 4 46 4 26 A22 22 0 1 1 48 26 C48 46 26 76 26 76Z" fill="#73B7FF" stroke="#E8F3FF" stroke-width="2"/>'
       '<text x="26" y="34" text-anchor="middle" font-family="Barlow Condensed" font-weight="800" font-size="24" fill="#06121F">H</text></svg></div>')

SVG = ('<svg id="ov" viewBox="0 0 1080 1920" xmlns="http://www.w3.org/2000/svg"><defs>'
       '<filter id="glow" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="6"/></filter></defs>'
       '<g id="g_link"><path id="lk_glow" fill="none" stroke="#73B7FF" stroke-width="12" stroke-linecap="round" opacity=".55" filter="url(#glow)"/>'
       '<path id="lk_core" fill="none" stroke="#DDEEFF" stroke-width="3.5" stroke-linecap="round"/>'
       '<path id="lk_pk" fill="none" stroke="#FFFFFF" stroke-width="6" stroke-linecap="round" stroke-dasharray="2 46"/>'
       '<g id="lk_fr"></g><circle id="lk_end" r="9" fill="#DDEEFF"/><circle id="lk_burst" r="10" fill="none" stroke="#FF5A52" stroke-width="4"/></g>'
       '<g id="g_rings"><circle r="10" fill="none" stroke="#9CCBFF" stroke-width="3"/><circle r="10" fill="none" stroke="#9CCBFF" stroke-width="3"/>'
       '<circle r="10" fill="none" stroke="#9CCBFF" stroke-width="3"/></g>'
       '<g id="g_safe"><line id="sf_glow" stroke="#FFFFFF" stroke-width="8" opacity=".25" filter="url(#glow)"/>'
       '<line id="sf_line" stroke="#FFFFFF" stroke-width="3" stroke-dasharray="18 12"/></g>'
       '<g id="g_up"><path d="M-22 14 L0 -8 L22 14" fill="none" stroke="#73B7FF" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/>'
       '<path d="M-22 40 L0 18 L22 40" fill="none" stroke="#73B7FF" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/></g>'
       '<g id="g_head"><circle id="hd_ring" r="96" fill="none" stroke="rgba(245,247,250,.45)" stroke-width="2" stroke-dasharray="4 10"/>'
       '<path id="hd_arc" fill="none" stroke="#73B7FF" stroke-width="5" stroke-linecap="round"/>'
       '<path id="hd_arr" fill="#73B7FF" d="M0 0 L-16 -9 L-16 9 Z"/></g>'
       '<g id="g_path"><path id="ph_glow" fill="none" stroke="#73B7FF" stroke-width="10" opacity=".4" filter="url(#glow)"/>'
       '<path id="ph_line" fill="none" stroke="#BFE0FF" stroke-width="4" stroke-dasharray="3 14" stroke-linecap="round"/></g>'
       '<g id="g_brk" fill="none" stroke="#F5F7FA" stroke-width="4"><path/><path/><path/><path/></g>'
       '</svg>')


def main():
    br = brand()
    ch = chapters()
    hd = hud()
    fb = flashback()
    caps = captions()
    end = endcard()
    add("gsap.set(" + json.dumps(list(dict.fromkeys(HIDE))) + ",{opacity:0});")
    A.insert(0, A.pop())
    mix = "mix.wav" if os.path.exists(os.path.join(ROOT, "assets", "audio", "mix.wav")) else "vo.wav"
    ct = {"T": T, "SH": SH, "END": END_T, "DUR": DUR}
    trk = {"fps": FPS, "frames": TRK["frames"], "pts": {k: [[round(p[0], 4), round(p[1], 4), p[2]] for p in v] for k, v in TRK["pts"].items()}}
    html = f"""<!doctype html>
<html lang="en" data-resolution="portrait">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=1080, height=1920" />
    <title>ZUREL lost link 9x16</title>
    <script src="assets/vendor/gsap.min.js"></script>
    <style>{CSS}</style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{DUR}" data-fps="{FPS}" data-width="1080" data-height="1920">
      <video id="plate" class="clip" src="plates/plate.mp4" data-start="0" data-duration="{END_T}" data-track-index="0" muted playsinline></video>
      <div id="fx" class="clip" data-start="0" data-duration="{DUR}" data-track-index="1"><div id="shade"></div>{fb.split('<div id="fbtag">')[0]}</div>
      <div id="pins" class="clip" data-start="0" data-duration="{DUR}" data-track-index="2" data-layout-allow-overflow>{SVG}{PIN}{labels()}</div>
      <div id="ui" class="clip" data-start="0" data-duration="{DUR}" data-track-index="3" data-layout-allow-overflow>{br}{ch}<div id="fbtag">{fb.split('<div id="fbtag">')[1]}{hd}{end}</div>
      <div id="caps" class="clip" data-start="0" data-duration="{DUR}" data-track-index="4">{caps}</div>
      <audio id="mix" src="assets/audio/{mix}" data-start="0" data-duration="{DUR}" data-track-index="10" data-volume="1"></audio>
    </div>
    <script>
      window.CT = {json.dumps(ct)};
      window.TR = {json.dumps(trk, separators=(",", ":"))};
      window.__timelines = window.__timelines || {{}};
      const tl = gsap.timeline({{ paused: true, defaults: {{ immediateRender: false }} }});
{chr(10).join(A)}
      tl.set({{}}, {{}}, {DUR});
      window.__timelines["main"] = tl;
    </script>
    <script src="assets/js/overlay.js"></script>
  </body>
</html>
"""
    open(os.path.join(ROOT, "index.html"), "w", encoding="utf-8").write(html)
    print(f"wrote index.html {len(html) // 1024} KB, {DUR} s, plate to {END_T:.2f} s, audio {mix}")
    print({k: round(v, 2) for k, v in T.items()})


if __name__ == "__main__":
    main()
