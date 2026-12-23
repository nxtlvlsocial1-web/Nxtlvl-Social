"""ZUREL reel 5, "Urban canyon": writes index.html. 1080x1920, 35 fps, 33 s.

The picture is the Blender plate (plates/plate.mp4, from blender/urban.py rendered on the laptop by
build/finish_plates.ps1). Drawn here over it:

- ZUREL's brand lock: top-left ZUREL / HOW IT WORKS, top-right NAVIGATION, word-by-word captions in Barlow Condensed
  with the key word on a blue chip, the end card
- a GPS RECEIVER callout on the roof fin (S2)
- a signal readout whose delay and position error climb with each bounce (ILLUSTRATIVE)
- "WRONG STREET." / "WRONG TURN." impact lines while the GPS fix jumps on the top-down map (S6)
- SKY SIGNAL REJECTED, then the sensor-fusion panel: wheel odometry, inertial, camera / map; each drifts on its own,
  together they hold (ILLUSTRATIVE), with a wheel-tick ring (S8) and map-match points on the facades (S10)
- the fused dot holding on the car, street by street (S12)

python build/generate.py      (from the project root; build/timing.py writes cues.json, blender/urban.py tracks.json)
"""
import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
B = os.path.join(ROOT, "build")
CU = json.load(open(os.path.join(B, "cues.json")))
TRK = json.load(open(os.path.join(B, "tracks.json")))
WORDS, LN = CU["words"], CU["lines"]
FPS = TRK["fps"]
DUR = round(TRK["frames"] / FPS, 3)
SH = {k: (v[0] / FPS, (v[1] + 1) / FPS) for k, v in TRK["shots"].items()}
END_T = round(LN["end"][1] + 0.42, 2)      # the end card comes in just after the last word
A, HIDE = [], []


def add(js):
    A.append("      " + js)


def wd(k, txt, n=0):
    hits = [w for w in WORDS if w["line"] == k and re.sub(r"[^a-z0-9]", "", w["w"].lower()).startswith(txt)]
    if len(hits) <= n:
        raise SystemExit(f"no word {txt!r} in line {k}")
    return hits[n]["s"]


T = {k: v[0] for k, v in LN.items()}
T.update({"gps": wd("lies", "gps"), "glass": wd("fall", "glass"), "itslate": wd("late", "its"),
          "sky": wd("trust", "sky"), "matches": wd("cams", "matches"), "together": wd("hold", "together"),
          "holdw": wd("hold", "hold"), "jumping": wd("dot", "jumping"), "zurel": END_T,
          "hits": [h[1] for h in TRK["beam_hits"]]})

NOCAP = {"wstreet", "wturn"}
BREAK = {("counts", "wheels"), ("what", "cams"), ("time", "late"), ("dot", "dot")}   # forced caption breaks (word, line): these ran past the 60 px margins
KEY = {("gps", "lies"), ("lies", "lies"), ("signal", "fall"), ("glass", "fall"), ("bounces", "bounce"),
       ("late", "late"), ("wrong", "wrong"), ("sky", "trust"), ("wheels", "wheels"), ("turn", "turn"),
       ("cameras", "cams"), ("map", "cams"), ("drifts", "drift"), ("together", "hold"), ("hold", "hold"),
       ("dot", "dot"), ("navigation", "end"), ("gps", "end")}


def captions():
    html, allch = [], []
    weak = {"the", "a", "an", "of", "in", "on", "at", "to", "and", "is", "it", "its", "what", "that", "it's", "by", "so",
            "own", "see", "one", "each", "time", "from", "like", "city", "this"}
    for k, (a, z) in LN.items():
        if k in NOCAP:
            continue
        ws = [w for w in WORDS if w["line"] == k]
        chunks, cur = [], []
        for w in ws:
            cur.append(w)
            txt = " ".join(x["w"] for x in cur)
            if (w["w"].lower(), k) in BREAK or re.search(r"[.!?,:]$", w["w"]) or (len(txt) > 13 and w["w"].lower().strip(".,?") not in weak) or len(txt) > 17:
                chunks.append(cur)
                cur = []
        if cur:
            chunks.append(cur)
        for ch in chunks:
            allch.append((k, ch, z))
    for n, (k, ch, z) in enumerate(allch):
        nxt = allch[n + 1][1][0]["s"] if n + 1 < len(allch) else END_T
        t0 = max(0.0, ch[0]["s"] - .03)
        t1 = min(nxt - .03, z + .35, END_T - .1)
        pid = f"c{n}"
        spans = []
        for x in ch:
            w = x["w"].upper().rstrip(",:").rstrip(".?")
            key = (re.sub(r"[^a-z]", "", x["w"].lower()), k) in KEY
            spans.append(f'<span class="k">{w}</span>' if key else f"<span>{w}</span>")
        html.append(f'<div class="cap" id="{pid}">{" ".join(spans)}</div>')
        HIDE.append(f"#{pid} span")
        for j, x in enumerate(ch):
            tw = max(0.0, x["s"] - .03) if j else t0
            add(f'tl.fromTo("#{pid} span:nth-child({j + 1})",{{opacity:0,y:18,scale:1.18}},{{opacity:1,y:0,scale:1,duration:.12,ease:"power3.out"}},{tw:.3f});')
            if (re.sub(r"[^a-z]", "", x["w"].lower()), k) in KEY:
                add(f'tl.fromTo("#{pid} span:nth-child({j + 1})",{{backgroundColor:"rgba(115,183,255,0)",color:"#F5F7FA"}},{{backgroundColor:"rgba(115,183,255,1)",color:"#06121F",duration:.1}},{tw + .04:.3f});')
        add(f'tl.to("#{pid} span",{{opacity:0,duration:.07}},{t1 - .07:.3f});')
    return "".join(html)


def brand():
    add(f'tl.to("#brand",{{opacity:0,duration:.3}},{END_T - .2:.3f});')
    return '<div id="brand"><span><em>ZUREL</em> / HOW IT WORKS</span><span>NAVIGATION</span></div>'


def fade_box(sel, t0, t1, dy=20):
    HIDE.append(sel)
    add(f'tl.fromTo("{sel}",{{opacity:0,y:{dy}}},{{opacity:1,y:0,duration:.3,ease:"power3.out"}},{t0:.3f});')
    add(f'tl.to("{sel}",{{opacity:0,y:{dy},duration:.2,ease:"power2.in"}},{t1 - .2:.3f});')


def impacts():
    h = []
    for pid, k, tag, big in (("iw1", "wstreet", "GPS FIX // POSITION ERROR", "WRONG STREET."),
                             ("iw2", "wturn", "GPS FIX // POSITION ERROR", "WRONG TURN.")):
        t0, t1 = LN[k]
        h.append(f'<div class="imp" id="{pid}"><small>{tag}</small><b>{big}</b></div>')
        HIDE.append(f"#{pid}")
        add(f'tl.set("#flash",{{opacity:.3}},{t0 - .02:.3f});')
        add(f'tl.to("#flash",{{opacity:0,duration:.25,ease:"power2.out"}},{t0:.3f});')
        add(f'tl.fromTo("#{pid}",{{opacity:0,scale:1.35}},{{opacity:1,scale:1,duration:.16,ease:"power4.out"}},{t0 - .03:.3f});')
        add(f'tl.fromTo("#{pid} small",{{opacity:0,y:10}},{{opacity:1,y:0,duration:.2}},{t0 + .05:.3f});')
        end = LN["wturn"][0] - .05 if k == "wstreet" else LN["trust"][0] - .1
        add(f'tl.to("#{pid}",{{opacity:0,scale:.94,duration:.14,ease:"power2.in"}},{end - .14:.3f});')
    # SKY SIGNAL REJECTED
    h.append('<div id="rej"><div class="gps">GPS<i></i></div><small>SKY SIGNAL // REJECTED</small></div>')
    HIDE.extend(["#rej", "#rej i"])
    add(f'tl.fromTo("#rej",{{opacity:0,scale:1.2}},{{opacity:1,scale:1,duration:.2,ease:"power4.out"}},{T["sky"] - .05:.3f});')
    add(f'tl.fromTo("#rej i",{{opacity:1,scaleX:0}},{{opacity:1,scaleX:1,duration:.22,ease:"power3.inOut"}},{T["sky"] + .2:.3f});')
    add(f'tl.to("#rej",{{opacity:0,duration:.18}},{SH["S7"][1] - .18:.3f});')
    return "".join(h)


def readout():
    h = ('<div id="sig" class="box"><i class="tl"></i><i class="tr"></i><i class="bl"></i><i class="br"></i>'
         '<div class="row"><small>SIGNAL PATH</small><small class="il">ILLUSTRATIVE</small></div>'
         '<div class="two"><div><small>EXTRA DELAY</small><b id="sg_d">+0 NS</b></div>'
         '<div><small>POSITION ERROR</small><b id="sg_e">0 M</b></div></div>'
         '<div class="foot"><span id="sg_b">BOUNCES 0</span><span class="late" id="sg_l">LATE</span></div></div>')
    fade_box("#sig", T["fall"] + .1, SH["S5"][1])
    return h


def fusion():
    rows = [("f1", "WHEEL ODOMETRY", "fv1"), ("f2", "INERTIAL (IMU)", "fv2"), ("f3", "CAMERA / MAP", "fv3")]
    h = ['<div id="fusw"><div id="fus" class="box"><i class="tl"></i><i class="tr"></i><i class="bl"></i><i class="br"></i>'
         '<div class="row"><small>SENSOR FUSION</small><small class="il">ILLUSTRATIVE</small></div>']
    for rid, name, vid in rows:
        h.append(f'<div class="fr" id="{rid}"><span class="n">{name}</span><span class="v" id="{vid}"></span>'
                 f'<span class="dr" id="{rid}d"></span></div>')
    h.append('<div class="fr fz" id="f4"><span class="n">FUSED ESTIMATE</span><span class="v" id="fv4">LOCKED</span>'
             '<span class="dr" id="f4d">&#177;0.3 M</span></div></div></div>')
    # on the orbit shot the panel sits between the caption and the roof, so the ZUREL lettering on the tail stays clear
    add(f'tl.set("#fusw",{{y:-762}},{SH["S11"][0]:.3f});')
    fade_box("#fus", T["wheels"] - .05, SH["S11"][1] + .05)
    for rid, t0 in (("#f1", T["wheels"]), ("#f2", T["turn"]), ("#f3", T["matches"]), ("#f4", T["together"] + .1)):
        HIDE.append(rid)
        add(f'tl.fromTo("{rid}",{{opacity:0,x:-24}},{{opacity:1,x:0,duration:.25,ease:"power3.out"}},{t0:.3f});')
    return "".join(h)


def map_marks():
    return ('<div id="mk">'
            '<div class="true" id="mk_t"><i></i><span>TRUE POSITION</span></div>'
            '<div class="fix" id="mk_f"><em id="mk_r"></em><i></i><span>GPS FIX</span></div>'
            '<svg id="mk_l" width="1080" height="1920"><line id="mk_ln" x1="0" y1="0" x2="0" y2="0"/></svg>'
            '<div class="hold" id="mk_h"><em></em><i></i><span>LOCKED</span></div>'
            '<div id="mk_tr"></div></div>'
            '<div id="fin"><em></em><b></b><span>GPS RECEIVER</span></div>'
            '<div id="wh"><svg viewBox="-100 -100 200 200"><circle r="92" class="ring"/><circle r="92" class="tk" id="wh_tk"/></svg>'
            '<span id="wh_n">TICK 0</span></div>'
            '<div id="ft"></div>')


def endcard():
    h = ('<div id="scrim"></div><div id="endc"><img class="logo" src="assets/img/zurel-logo.svg" alt="ZUREL"/>'
         '<div class="tag">ENGINEERED FOR THE <em>MISSION.</em></div><div class="rule"></div>'
         '<div class="url">ZURELCONTRACTING.COM</div><div class="fol">FOLLOW FOR MORE SYSTEMS BREAKDOWNS</div></div>')
    HIDE.extend(["#scrim", "#endc .logo", "#endc .tag", "#endc .rule", "#endc .url", "#endc .fol"])
    tz = END_T
    add(f'tl.fromTo("#scrim",{{opacity:0}},{{opacity:1,duration:.45,ease:"power2.inOut"}},{tz - .3:.3f});')
    add(f'tl.fromTo("#endc .logo",{{opacity:0,scale:.92,filter:"blur(10px)"}},{{opacity:1,scale:1,filter:"blur(0px)",duration:.6,ease:"power3.out"}},{tz + .05:.3f});')
    add(f'tl.fromTo("#endc .rule",{{scaleX:0,opacity:0}},{{scaleX:1,opacity:1,duration:.6,ease:"power2.inOut"}},{tz + .4:.3f});')
    add(f'tl.fromTo("#endc .tag",{{opacity:0,y:20}},{{opacity:1,y:0,duration:.45,ease:"power3.out"}},{tz + .45:.3f});')
    add(f'tl.fromTo("#endc .url",{{opacity:0}},{{opacity:1,duration:.4}},{tz + .9:.3f});')
    add(f'tl.fromTo("#endc .fol",{{opacity:0,y:16}},{{opacity:1,y:0,duration:.4,ease:"power3.out"}},{tz + 1.2:.3f});')
    return h


CSS = """
@font-face { font-family: "Barlow Condensed"; font-weight: 600; src: url("assets/fonts/barlow-condensed-latin-600-normal.woff2") format("woff2"); }
@font-face { font-family: "Barlow Condensed"; font-weight: 700; src: url("assets/fonts/barlow-condensed-latin-700-normal.woff2") format("woff2"); }
@font-face { font-family: "Barlow Condensed"; font-weight: 800; src: url("assets/fonts/barlow-condensed-latin-800-normal.woff2") format("woff2"); }
@font-face { font-family: "IBM Plex Mono"; font-weight: 500; src: url("assets/fonts/ibm-plex-mono-latin-500-normal.woff2") format("woff2"); }
* { margin: 0; padding: 0; box-sizing: border-box; }
html, body { width: 1080px; height: 1920px; overflow: hidden; background: #000; }
#root { position: relative; width: 1080px; height: 1920px; overflow: hidden; background: #000; color: #F5F7FA; }
.clip { position: absolute; inset: 0; }
#plate { position: absolute; left: 0; top: 0; width: 1080px; height: 1920px; object-fit: cover; }
#shade { position: absolute; inset: 0; background: linear-gradient(180deg, rgba(0,0,0,.5) 0, rgba(0,0,0,0) 560px), linear-gradient(0deg, rgba(0,0,0,.35) 0, rgba(0,0,0,0) 700px); }
#flash { position: absolute; inset: 0; background: #FFE2DE; opacity: 0; }
#brand { position: absolute; left: 70px; right: 70px; top: 258px; display: flex; justify-content: space-between; font: 500 23px/1 "IBM Plex Mono"; letter-spacing: 4px; color: #E4E9EE; text-shadow: 0 2px 10px rgba(0,0,0,.85), 0 0 4px rgba(0,0,0,.9); }
#brand em { font-style: normal; color: #A3D0FF; }
.cap { position: absolute; left: 60px; right: 60px; top: 330px; white-space: nowrap; text-align: center; font: 800 96px/1.05 "Barlow Condensed"; letter-spacing: 1px; color: #F5F7FA; text-shadow: 0 4px 24px rgba(0,0,0,.9), 0 0 3px rgba(0,0,0,.7); }
.cap span { display: inline-block; padding: 0 12px 4px; border-radius: 8px; transform-origin: 50% 70%; }
.cap .k { text-shadow: none; }
.imp { position: absolute; left: 0; right: 0; top: 1170px; text-align: center; transform-origin: 50% 60%; }
.imp small { display: block; font: 500 28px/1 "IBM Plex Mono"; letter-spacing: 4px; color: #FFB4AC; margin-bottom: 14px; text-shadow: 0 2px 12px rgba(0,0,0,.9); }
.imp b { display: block; font: 800 154px/.92 "Barlow Condensed"; letter-spacing: 3px; color: #FFFFFF; text-shadow: 0 0 40px rgba(255,90,78,.7), 0 8px 40px rgba(0,0,0,.85); }
#rej { position: absolute; left: 0; right: 0; top: 1240px; text-align: center; }
#rej .gps { position: relative; display: inline-block; padding: 6px 34px 10px; font: 800 132px/1 "Barlow Condensed"; letter-spacing: 8px; color: #F5F7FA; border: 2px solid rgba(255,90,78,.85); background: rgba(10,4,4,.55); text-shadow: 0 6px 30px rgba(0,0,0,.8); }
#rej .gps i { position: absolute; left: -10px; right: -10px; top: 50%; height: 8px; margin-top: -4px; background: #FF5A4E; transform-origin: 0 50%; transform: rotate(-12deg); box-shadow: 0 0 20px rgba(255,90,78,.8); }
#rej small { display: block; margin-top: 18px; font: 500 28px/1 "IBM Plex Mono"; letter-spacing: 4px; color: #FFB4AC; text-shadow: 0 2px 12px rgba(0,0,0,.9); }
.box { position: absolute; left: 150px; right: 150px; padding: 16px 22px 18px; background: rgba(4,8,14,.68); border: 1px solid rgba(245,247,250,.14); }
.box > i { position: absolute; width: 14px; height: 14px; border-color: #73B7FF; border-style: solid; border-width: 0; }
.box .tl { left: -1px; top: -1px; border-left-width: 2px; border-top-width: 2px; } .box .tr { right: -1px; top: -1px; border-right-width: 2px; border-top-width: 2px; }
.box .bl { left: -1px; bottom: -1px; border-left-width: 2px; border-bottom-width: 2px; } .box .br { right: -1px; bottom: -1px; border-right-width: 2px; border-bottom-width: 2px; }
.box .row { display: flex; justify-content: space-between; font: 500 23px/1 "IBM Plex Mono"; letter-spacing: 3px; color: #A6ACB2; }
.box .row small { font: inherit; } .box .row .il { color: #8E99A4; }
#sig { top: auto; bottom: 420px; }
#sig .two { display: flex; justify-content: space-between; margin: 12px 0 10px; }
#sig .two > div { width: 48%; }
#sig .two small { display: block; font: 500 25px/1 "IBM Plex Mono"; letter-spacing: 2px; color: #8E99A4; margin-bottom: 6px; }
#sig .two b { display: block; font: 800 72px/1 "Barlow Condensed"; letter-spacing: 2px; color: #F5F7FA; font-variant-numeric: tabular-nums; }
#sig .two b.bad { color: #FF7A6E; text-shadow: 0 0 26px rgba(255,90,78,.5); }
#sig .foot { display: flex; justify-content: space-between; align-items: center; font: 500 25px/1 "IBM Plex Mono"; letter-spacing: 2px; color: #DCE6F0; }
#sig .late { padding: 6px 10px 7px; color: #1A0604; background: #FF5A4E; border-radius: 3px; opacity: 0; }
#fusw { position: absolute; inset: 0; }
#fus { top: auto; bottom: 420px; }
#fus .fr { display: none; }
#fus .fr { display: flex; align-items: center; margin-top: 11px; padding: 8px 12px 9px; border: 1px solid rgba(245,247,250,.16); font: 500 28px/1 "IBM Plex Mono"; letter-spacing: 1px; }
#fus .fr .n { flex: 0 0 300px; color: #DCE6F0; }
#fus .fr .v { flex: 1; color: #F5F7FA; font-variant-numeric: tabular-nums; }
#fus .fr .dr { flex: 0 0 140px; text-align: right; color: #FF8F84; font-variant-numeric: tabular-nums; }
#fus .fr.fz { border-color: #73B7FF; background: rgba(115,183,255,.16); }
#fus .fr.fz .n, #fus .fr.fz .v { color: #A3D0FF; } #fus .fr.fz .dr { color: #73B7FF; }
#mk { position: absolute; inset: 0; }
#mk > div { position: absolute; left: 0; top: 0; opacity: 0; }
#mk i { position: absolute; left: -11px; top: -11px; width: 22px; height: 22px; border-radius: 50%; }
#mk span { position: absolute; left: 24px; top: -14px; white-space: nowrap; padding: 7px 11px 8px; font: 500 26px/1 "IBM Plex Mono"; letter-spacing: 2px; border-radius: 3px; }
#mk .true i { border: 3px solid #73B7FF; box-shadow: 0 0 14px rgba(115,183,255,.8); }
#mk .true span { color: #06121F; background: #73B7FF; }
#mk .fix i { background: #FF5A4E; box-shadow: 0 0 22px 6px rgba(255,90,78,.65); }
#mk .fix span { color: #1A0604; background: #FF5A4E; }
#mk .fix em { position: absolute; left: -50px; top: -50px; width: 100px; height: 100px; border-radius: 50%; border: 2px dashed rgba(255,120,110,.8); background: rgba(255,90,78,.1); }
#mk_l { position: absolute; left: 0; top: 0; opacity: 0; } #mk_l line { stroke: rgba(255,140,130,.85); stroke-width: 2; stroke-dasharray: 8 8; }
#mk .hold i { background: #73B7FF; box-shadow: 0 0 24px 8px rgba(115,183,255,.7); }
#mk .hold em { position: absolute; left: -26px; top: -26px; width: 52px; height: 52px; border-radius: 50%; border: 2px solid rgba(115,183,255,.8); }
#mk .hold span { color: #06121F; background: #73B7FF; }
#mk_tr { opacity: 1 !important; }
#mk_tr b { position: absolute; width: 10px; height: 10px; margin: -5px 0 0 -5px; border-radius: 50%; background: #73B7FF; }
#fin { position: absolute; left: 0; top: 0; opacity: 0; }
#fin em { position: absolute; left: -46px; top: -46px; width: 92px; height: 92px; border-radius: 50%; border: 3px solid #73B7FF; box-shadow: 0 0 18px rgba(115,183,255,.8); }
#fin b { position: absolute; left: 32px; top: -32px; width: 150px; height: 2px; background: #73B7FF; transform-origin: 0 50%; transform: rotate(-35deg); }
#fin span { position: absolute; left: 150px; top: -150px; white-space: nowrap; padding: 9px 13px 10px; font: 500 26px/1 "IBM Plex Mono"; letter-spacing: 3px; color: #06121F; background: #73B7FF; border-radius: 3px; }
#wh { position: absolute; left: 0; top: 0; width: 200px; height: 200px; opacity: 0; }
#wh svg { position: absolute; inset: 0; width: 100%; height: 100%; overflow: visible; }
#wh .ring { fill: none; stroke: rgba(115,183,255,.35); stroke-width: 2; vector-effect: non-scaling-stroke; }
#wh .tk { fill: none; stroke: #73B7FF; stroke-width: 9; stroke-dasharray: 3 9; filter: drop-shadow(0 0 6px rgba(115,183,255,.9)); }
#wh span { position: absolute; left: 50%; bottom: 100%; margin-bottom: 14px; transform: translateX(-50%); white-space: nowrap; padding: 6px 10px 7px; font: 500 22px/1 "IBM Plex Mono"; letter-spacing: 2px; color: #06121F; background: #73B7FF; border-radius: 3px; }
#ft { position: absolute; inset: 0; }
#ft b { position: absolute; width: 18px; height: 18px; margin: -9px 0 0 -9px; border: 2px solid #73B7FF; box-shadow: 0 0 8px rgba(115,183,255,.7); }
#ft b:after { content: ""; position: absolute; left: 6px; top: 6px; width: 2px; height: 2px; background: #FFFFFF; }
#scrim { position: absolute; inset: 0; background: #05080D; }
#endc { position: absolute; inset: 0; }
#endc .logo { position: absolute; left: 50%; top: 700px; width: 640px; margin-left: -320px; }
#endc .rule { position: absolute; left: 270px; right: 270px; top: 870px; height: 1px; background: linear-gradient(90deg, rgba(115,183,255,0), #73B7FF, rgba(115,183,255,0)); }
#endc .tag { position: absolute; left: 0; right: 0; top: 905px; text-align: center; font: 700 76px/1 "Barlow Condensed"; letter-spacing: 2px; color: #F5F7FA; }
#endc .tag em { font-style: normal; color: #73B7FF; }
#endc .url { position: absolute; left: 0; right: 0; top: 1015px; text-align: center; font: 500 26px/1 "IBM Plex Mono"; letter-spacing: 6px; color: #8A9096; }
#endc .fol { position: absolute; left: 50%; top: 1360px; transform: translateX(-50%); white-space: nowrap; padding: 18px 30px 20px; border: 1px solid rgba(115,183,255,.6); background: rgba(115,183,255,.08); font: 500 26px/1 "IBM Plex Mono"; letter-spacing: 3px; color: #DCEBFF; }
"""


def main():
    br = brand()
    caps = captions()
    imp = impacts()
    sig = readout()
    fus = fusion()
    end = endcard()
    add("gsap.set(" + json.dumps(list(dict.fromkeys(HIDE))) + ",{opacity:0});")
    A.insert(0, A.pop())
    mix = "mix.wav" if os.path.exists(os.path.join(ROOT, "assets", "audio", "mix.wav")) else "vo.wav"
    ct = {"T": T, "SH": SH, "END": END_T, "DUR": DUR}
    trk = {k: TRK[k] for k in ("fps", "frames", "fin", "car", "ground", "wheel", "wrong_street", "wrong_turn",
                               "px_per_m")}
    f10 = TRK["shots"]["S10"]
    trk["feat0"] = f10[0]
    trk["feat"] = [[[p[0], p[1], p[2]] for p in fr] for fr in TRK["feat"][f10[0]:f10[1] + 1]]
    html = f"""<!doctype html>
<html lang="en" data-resolution="portrait">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=1080, height=1920" />
    <title>ZUREL urban canyon 9x16</title>
    <script src="assets/vendor/gsap.min.js"></script>
    <style>{CSS}</style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{DUR}" data-fps="{FPS}" data-width="1080" data-height="1920">
      <video id="plate" class="clip" src="plates/plate.mp4" data-start="0" data-duration="{DUR}" data-track-index="0" muted playsinline></video>
      <div id="fx" class="clip" data-start="0" data-duration="{DUR}" data-track-index="1"><div id="shade"></div>{map_marks()}</div>
      <div id="ui" class="clip" data-start="0" data-duration="{DUR}" data-track-index="2" data-layout-allow-overflow>{br}{sig}{fus}{imp}<div id="flash"></div>{end}</div>
      <div id="caps" class="clip" data-start="0" data-duration="{DUR}" data-track-index="3">{caps}</div>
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
    print(f"wrote index.html {len(html) // 1024} KB, {DUR} s, end card {END_T:.2f} s, audio {mix}")
    print({k: (round(v, 2) if isinstance(v, float) else v) for k, v in T.items()})


if __name__ == "__main__":
    main()
