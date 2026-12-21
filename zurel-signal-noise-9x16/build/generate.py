"""ZUREL reel 4, "Signal in noise": writes index.html. 1080x1920, 35 fps, 38.6 s.

The picture is the Blender plate (plates/plate.mp4, from blender/signal.py rendered on the laptop by
build/finish_plates.ps1). Drawn here over it, in the reference's style (fast cuts, word-by-word captions near the top,
big caps impact lines):

- ZUREL's brand lock: top-left ZUREL / HOW IT WORKS, top-right RADAR, word-by-word captions in Barlow Condensed with
  the key word on a blue chip, the end card
- the three "GONE." impact lines, each with its filter tag, and "THAT'S YOUR TARGET."
- an echo counter (labelled ILLUSTRATIVE) that climbs into the thousands and falls with each filter, with the three
  filter chips (STATIONARY / SLOW / RANDOM) crossing out as they fire
- lock brackets on the aircraft from build/tracks.json (screen point and size per frame, set on hf-seek)

python3 build/generate.py      (from the project root; build/timing.py writes cues.json, blender/signal.py tracks.json)
"""
import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
B = os.path.join(ROOT, "build")
CU = json.load(open(os.path.join(B, "cues.json")))
TRK = json.load(open(os.path.join(B, "tracks.json")))
WORDS, LN, DUR = CU["words"], CU["lines"], CU["end"]
FPS = TRK["fps"]
SH = {k: (v[0] / FPS, (v[1] + 1) / FPS) for k, v in TRK["shots"].items()}
END_T = SH["O"][1]
A, HIDE = [], []


def add(js):
    A.append("      " + js)


def wd(k, txt, n=0):
    hits = [w for w in WORDS if w["line"] == k and re.sub(r"[^a-z0-9]", "", w["w"].lower()).startswith(txt)]
    if len(hits) <= n:
        raise SystemExit(f"no word {txt!r} in line {k}")
    return hits[n]["s"]


T = {k: v[0] for k, v in LN.items()}
T.update({"kg": TRK["kill"]["kg"], "kw": TRK["kill"]["kw"], "ks": TRK["kill"]["ks"], "lock": TRK["lock"],
          "thou": wd("thou", "thousands"), "fast": wd("left", "fast"), "solid": wd("left", "solid"),
          "there": wd("left", "there"), "every": wd("left", "every"), "seeing": wd("hard", "seeing"),
          "ignore": wd("ignore", "ignore"), "zurel": END_T})

# lines the picture says in big type instead of a caption
NOCAP = {"g1x", "g2x", "g3x", "target", "follow"}
KEY = {("aircraft", "hook"), ("junk", "hook"), ("pulse", "pulse"), ("echo", "echo"), ("rain", "rain"),
       ("birds", "birds"), ("hills", "hills"), ("waves", "hills"), ("thousands", "thou"), ("once", "thou"),
       ("away", "throw"), ("move", "g1"), ("slow", "g2"), ("barely", "g2"), ("next", "g3"), ("fast", "left"),
       ("solid", "left"), ("every", "left"), ("time", "left"), ("seeing", "hard"), ("ignore", "ignore")}


def captions():
    html, allch = [], []
    weak = {"the", "a", "an", "of", "in", "on", "at", "to", "and", "is", "it", "its", "what", "that", "it's", "by", "so",
            "when", "isn't", "was", "do", "does", "how", "find", "one", "full", "there", "your", "their"}
    for k, (a, z) in LN.items():
        if k in NOCAP:
            continue
        ws = [w for w in WORDS if w["line"] == k]
        chunks, cur = [], []
        for w in ws:
            cur.append(w)
            txt = " ".join(x["w"] for x in cur)
            if re.search(r"[.!?,:]$", w["w"]) or (len(txt) > 13 and w["w"].lower().strip(".,?") not in weak) or len(txt) > 17:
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
            w = x["w"].upper().rstrip(",:").rstrip(".?").replace("...", "")
            key = (re.sub(r"[^a-z]", "", x["w"].lower()), k) in KEY
            spans.append(f'<span class="k">{w}</span>' if key else f"<span>{w}</span>")
        html.append(f'<div class="cap" id="{pid}">{" ".join(spans)}</div>')
        HIDE.append(f"#{pid} span")
        # word by word: each word punches in on its own start time
        for j, x in enumerate(ch):
            tw = max(0.0, x["s"] - .03) if j else t0
            add(f'tl.fromTo("#{pid} span:nth-child({j + 1})",{{opacity:0,y:18,scale:1.18}},{{opacity:1,y:0,scale:1,duration:.12,ease:"power3.out"}},{tw:.3f});')
            if (re.sub(r"[^a-z]", "", x["w"].lower()), k) in KEY:
                add(f'tl.fromTo("#{pid} span:nth-child({j + 1})",{{backgroundColor:"rgba(115,183,255,0)",color:"#F5F7FA"}},{{backgroundColor:"rgba(115,183,255,1)",color:"#06121F",duration:.1}},{tw + .04:.3f});')
        add(f'tl.to("#{pid} span",{{opacity:0,duration:.07}},{t1 - .07:.3f});')
    return "".join(html)


def brand():
    add(f'tl.to("#brand",{{opacity:0,duration:.3}},{END_T - .2:.3f});')
    return '<div id="brand"><span><em>ZUREL</em> / HOW IT WORKS</span><span>RADAR</span></div>'


def impacts():
    rows = [("i1", T["g1x"], "FILTER 01 // IT DOESN'T MOVE", "GONE."),
            ("i2", T["g2x"], "FILTER 02 // TOO SLOW", "GONE."),
            ("i3", T["g3x"], "FILTER 03 // NOT THERE NEXT SWEEP", "GONE.")]
    h = []
    for pid, t0, tag, big in rows:
        h.append(f'<div class="imp" id="{pid}"><small>{tag}</small><b>{big}</b></div>')
        HIDE.append(f"#{pid}")
        add(f'tl.set("#flash",{{opacity:.28}},{t0 - .02:.3f});')
        add(f'tl.to("#flash",{{opacity:0,duration:.25,ease:"power2.out"}},{t0:.3f});')
        add(f'tl.fromTo("#{pid}",{{opacity:0,scale:1.35}},{{opacity:1,scale:1,duration:.16,ease:"power4.out"}},{t0 - .03:.3f});')
        add(f'tl.fromTo("#{pid} small",{{opacity:0,y:10}},{{opacity:1,y:0,duration:.2}},{t0 + .05:.3f});')
        add(f'tl.to("#{pid}",{{opacity:0,scale:.94,duration:.18,ease:"power2.in"}},{t0 + .72:.3f});')
    t0 = T["target"]
    h.append('<div class="imp tgt" id="itg"><b><i>THAT\'S YOUR</i> TARGET.</b></div>')
    HIDE.append("#itg")
    add(f'tl.set("#flash",{{opacity:.35}},{t0 - .02:.3f});')
    add(f'tl.to("#flash",{{opacity:0,duration:.3,ease:"power2.out"}},{t0:.3f});')
    add(f'tl.fromTo("#itg",{{opacity:0,scale:1.3}},{{opacity:1,scale:1,duration:.18,ease:"power4.out"}},{t0 - .03:.3f});')
    add(f'tl.to("#itg",{{opacity:0,y:-20,duration:.22,ease:"power2.in"}},{LN["target"][1] + .2:.3f});')
    return "".join(h)


def counter():
    h = ('<div id="cnt"><i class="tl"></i><i class="tr"></i><i class="bl"></i><i class="br"></i>'
         '<div class="row"><small>ECHOES ON SCREEN</small><small class="il">ILLUSTRATIVE</small></div>'
         '<b id="cn_v">0</b>'
         '<div class="chips"><span id="ch1">STATIONARY</span><span id="ch2">SLOW</span><span id="ch3">RANDOM</span></div></div>')
    HIDE.append("#cnt")
    add(f'tl.fromTo("#cnt",{{opacity:0,y:20}},{{opacity:1,y:0,duration:.3,ease:"power3.out"}},{T["echo"] + .05:.3f});')
    add(f'tl.to("#cnt",{{opacity:0,y:20,duration:.2,ease:"power2.in"}},{T["target"] - .25:.3f});')
    return h


def lock():
    return ('<div id="lock"><svg viewBox="-100 -100 200 200" preserveAspectRatio="none"><g fill="none" stroke="#73B7FF" stroke-width="3" vector-effect="non-scaling-stroke">'
            '<path vector-effect="non-scaling-stroke" d="M-100 -60 V-100 H-60"/><path vector-effect="non-scaling-stroke" d="M60 -100 H100 V-60"/>'
            '<path vector-effect="non-scaling-stroke" d="M100 60 V100 H60"/><path vector-effect="non-scaling-stroke" d="M-60 100 H-100 V60"/></g></svg>'
            '<div class="lab" id="lk_lab">TRACK 01 // LOCKED</div></div>')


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
    add(f'tl.fromTo("#endc .fol",{{opacity:0,y:16}},{{opacity:1,y:0,duration:.4,ease:"power3.out"}},{T["follow"] - .05:.3f});')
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
#shade { position: absolute; inset: 0; background: linear-gradient(180deg, rgba(0,0,0,.5) 0, rgba(0,0,0,0) 560px); }
#flash { position: absolute; inset: 0; background: #DDEEFF; opacity: 0; }
#brand { position: absolute; left: 70px; right: 70px; top: 258px; display: flex; justify-content: space-between; font: 500 23px/1 "IBM Plex Mono"; letter-spacing: 4px; color: #E4E9EE; text-shadow: 0 2px 10px rgba(0,0,0,.85), 0 0 4px rgba(0,0,0,.9); }
#brand em { font-style: normal; color: #A3D0FF; }
.cap { position: absolute; left: 60px; right: 60px; top: 330px; white-space: nowrap; text-align: center; font: 800 96px/1.05 "Barlow Condensed"; letter-spacing: 1px; color: #F5F7FA; text-shadow: 0 4px 24px rgba(0,0,0,.9), 0 0 3px rgba(0,0,0,.7); }
.cap span { display: inline-block; padding: 0 12px 4px; border-radius: 8px; transform-origin: 50% 70%; }
.cap .k { text-shadow: none; }
.imp { position: absolute; left: 0; right: 0; top: 780px; text-align: center; transform-origin: 50% 60%; }
.imp small { display: block; font: 500 28px/1 "IBM Plex Mono"; letter-spacing: 4px; color: #A4CEFF; margin-bottom: 14px; text-shadow: 0 2px 12px rgba(0,0,0,.9); }
.imp b { display: block; font: 800 250px/.9 "Barlow Condensed"; letter-spacing: 4px; color: #FFFFFF; text-shadow: 0 0 40px rgba(115,183,255,.75), 0 8px 40px rgba(0,0,0,.8); }
.imp.tgt { top: 1235px; }
.imp.tgt b { font-size: 168px; color: #73B7FF; text-shadow: 0 0 50px rgba(115,183,255,.8), 0 8px 40px rgba(0,0,0,.85); }
.imp.tgt b i { display: block; font-style: normal; font-size: 80px; color: #F5F7FA; letter-spacing: 6px; }
#cnt { position: absolute; left: 230px; right: 230px; top: 1330px; padding: 16px 22px 18px; background: rgba(4,8,14,.66); border: 1px solid rgba(245,247,250,.14); text-align: center; }
#cnt > i { position: absolute; width: 14px; height: 14px; border-color: #73B7FF; border-style: solid; border-width: 0; }
#cnt .tl { left: -1px; top: -1px; border-left-width: 2px; border-top-width: 2px; } #cnt .tr { right: -1px; top: -1px; border-right-width: 2px; border-top-width: 2px; }
#cnt .bl { left: -1px; bottom: -1px; border-left-width: 2px; border-bottom-width: 2px; } #cnt .br { right: -1px; bottom: -1px; border-right-width: 2px; border-bottom-width: 2px; }
#cnt .row { display: flex; justify-content: space-between; font: 500 19px/1 "IBM Plex Mono"; letter-spacing: 3px; color: #A6ACB2; }
#cnt .row .il { color: #7E8A96; }
#cnt b { display: block; margin: 8px 0 12px; font: 800 92px/1 "Barlow Condensed"; letter-spacing: 3px; color: #F5F7FA; font-variant-numeric: tabular-nums; }
#cnt b.one { color: #73B7FF; text-shadow: 0 0 30px rgba(115,183,255,.6); }
#cnt .chips { display: flex; justify-content: center; gap: 10px; }
#cnt .chips span { position: relative; padding: 7px 10px 8px; font: 500 19px/1 "IBM Plex Mono"; letter-spacing: 2px; color: #DCE6F0; border: 1px solid rgba(245,247,250,.35); border-radius: 3px; }
#cnt .chips span.off { color: #06121F; background: #73B7FF; border-color: #73B7FF; }
#lock { position: absolute; left: 0; top: 0; width: 200px; height: 200px; opacity: 0; }
#lock svg { position: absolute; inset: 0; width: 100%; height: 100%; overflow: visible; filter: drop-shadow(0 0 8px rgba(115,183,255,.8)); }
#lock .lab { position: absolute; left: 0; bottom: 100%; margin-bottom: 14px; padding: 8px 13px 9px; white-space: nowrap; font: 500 24px/1 "IBM Plex Mono"; letter-spacing: 2px; color: #06121F; background: #73B7FF; border-radius: 3px; }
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
    cnt = counter()
    end = endcard()
    add("gsap.set(" + json.dumps(list(dict.fromkeys(HIDE))) + ",{opacity:0});")
    A.insert(0, A.pop())
    mix = "mix.wav" if os.path.exists(os.path.join(ROOT, "assets", "audio", "mix.wav")) else "vo.wav"
    ct = {"T": T, "SH": SH, "END": END_T, "DUR": DUR}
    trk = {"fps": FPS, "frames": TRK["frames"], "plane": TRK["pts"]["plane"], "psz": TRK["pts"]["psz"]}
    html = f"""<!doctype html>
<html lang="en" data-resolution="portrait">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=1080, height=1920" />
    <title>ZUREL signal in noise 9x16</title>
    <script src="assets/vendor/gsap.min.js"></script>
    <style>{CSS}</style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{DUR}" data-fps="{FPS}" data-width="1080" data-height="1920">
      <video id="plate" class="clip" src="plates/plate.mp4" data-start="0" data-duration="{END_T}" data-track-index="0" muted playsinline></video>
      <div id="fx" class="clip" data-start="0" data-duration="{DUR}" data-track-index="1"><div id="shade"></div>{lock()}</div>
      <div id="ui" class="clip" data-start="0" data-duration="{DUR}" data-track-index="2" data-layout-allow-overflow>{br}{cnt}{imp}<div id="flash"></div>{end}</div>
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
    print(f"wrote index.html {len(html) // 1024} KB, {DUR} s, plate to {END_T:.2f} s, audio {mix}")
    print({k: round(v, 2) for k, v in T.items()})


if __name__ == "__main__":
    main()
