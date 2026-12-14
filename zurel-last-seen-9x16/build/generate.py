"""ZUREL reel 2, "Last seen": writes index.html and assets/js/seen.js. 1080x1920, 30 fps, about 51 s.

The 3D film (build/js/*.js joined into assets/js/seen.js, Three.js, drawn on hf-seek) plays full frame, with the sensor
display (sighting dots, track, last-seen tag, uncertainty ring, line of sight) drawn in SVG over it, projected from 3D
every frame by the same module. This file adds the HTML layer in ZUREL's brand lock (client brief 2026-12-13):
top-left ZUREL / HOW IT WORKS, top-right topic tag, numbered chapter tags, word captions in Barlow Condensed with the
key word on a blue chip (after the client's reference reel), the bottom HUD readout and the end card.

python3 build/generate.py      (from the project root; build/timing.py writes cues.json, build/audio.py the mix)
"""
import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
B = os.path.join(ROOT, "build")
CU = json.load(open(os.path.join(B, "cues.json")))
WORDS, LN, DUR = CU["words"], CU["lines"], CU["end"]
Ls = lambda k: LN[k][0]  # noqa: E731
Le = lambda k: LN[k][1]  # noqa: E731
A, HIDE = [], []


def add(js):
    A.append("      " + js)


def wd(k, txt):
    for w in WORDS:
        if w["line"] == k and re.sub(r"[^a-z0-9]", "", w["w"].lower()).startswith(txt):
            return w["s"]
    raise SystemExit(f"no word {txt!r} in line {k}")


def times():
    cloud = wd("cloud", "cloud")
    return {
        "here": wd("hook", "here"), "isnt": Ls("isnt"), "rew": Ls("rew"), "watch": wd("rew", "watch"),
        "pov": Ls("one") - .3, "s0": wd("one", "sighting") + .1, "inst0": Ls("inst"), "notgo": wd("inst", "not"),
        "more": Ls("more"), "s1": wd("more", "sightings"), "s5": wd("moving", "moving"), "moving": Ls("moving"),
        "s7": cloud - .3, "cloud": cloud, "stop": wd("cloud", "stop"), "grey": wd("grey", "grey"), "last": wd("grey", "last"),
        "wst": Ls("stays") - .1, "doesnt": wd("stays", "doesnt"), "every": Ls("every") - .3,
        "there": wd("back", "there"), "newS": wd("back", "new") + .12, "ret": wd("back", "returns"),
        "old": wd("notwhere", "old"), "pointed": wd("notwhere", "pointed"), "land": Ls("land") - .3, "zurel": Ls("zurel") - .25,
    }


T = times()

KEY = {("here", "hook"), ("isnt", "isnt"), ("rewind", "rew"), ("spot", "rew"), ("dot", "one"), ("instant", "inst"),
       ("going", "inst"), ("track", "more"), ("moving", "moving"), ("cloud", "cloud"), ("stop", "cloud"),
       ("grey", "grey"), ("last", "grey"), ("seen", "grey"), ("put", "stays"), ("doesnt", "stays"),
       ("farther", "every"), ("there", "back"), ("out", "back"), ("live", "back"), ("old", "notwhere"),
       ("seen", "land"), ("sky", "land")}


def captions():
    html, allch = [], []
    for k, (a, z) in LN.items():
        if k == "zurel":
            continue
        ws = [w for w in WORDS if w["line"] == k]
        chunks, cur = [], []
        weak = {"the", "a", "an", "of", "in", "on", "at", "to", "and", "is", "its", "what", "that", "into", "has", "it", "be", "can", "where", "how"}
        for w in ws:
            cur.append(w)
            txt = " ".join(x["w"] for x in cur)
            if re.search(r"[.!?,]$", w["w"]) or (len(txt) > 18 and re.sub(r"[^a-z]", "", w["w"].lower()) not in weak) or len(txt) > 21:
                chunks.append(cur)
                cur = []
        if cur:
            chunks.append(cur)
        for ch in chunks:
            allch.append((k, ch, z))
    for n, (k, ch, z) in enumerate(allch):
        nxt = allch[n + 1][1][0]["s"] if n + 1 < len(allch) else DUR
        same = n + 1 < len(allch) and allch[n + 1][0] == k
        t0 = max(0.0, ch[0]["s"] - .04)
        t1 = (nxt - .04) if same else min(nxt - .04, z + .4)
        pid = f"c{n}"
        spans = []
        for x in ch:
            w = x["w"].upper().rstrip(",")
            if w.endswith("."):
                w = w[:-1]
            key = (re.sub(r"[^a-z]", "", x["w"].lower()), k) in KEY
            spans.append(f'<span class="k">{w}</span>' if key else f"<span>{w}</span>")
        html.append(f'<div class="cap" id="{pid}">{" ".join(spans)}</div>')
        if t0 > 0:
            HIDE.append(f"#{pid}")
            add(f'tl.fromTo("#{pid}",{{opacity:0,y:16,scale:.96}},{{opacity:1,y:0,scale:1,duration:.16,ease:"power3.out"}},{t0:.3f});')
        else:
            pass
        add(f'tl.to("#{pid}",{{opacity:0,duration:.08}},{t1 - .08:.3f});')
        # the key chip pops on its word
        for j, x in enumerate(ch):
            if (re.sub(r"[^a-z]", "", x["w"].lower()), k) in KEY:
                add(f'tl.fromTo("#{pid} span:nth-child({j + 1})",{{backgroundColor:"rgba(115,183,255,0)",color:"#F5F7FA"}},{{backgroundColor:"rgba(115,183,255,1)",color:"#06121F",duration:.12}},{max(0.0, x["s"] - .03):.3f});')
    return "".join(html)


def chapters():
    h = []
    rows = [("01", "ONE <em>SIGHTING</em>", T["pov"] + .1, Ls("more") - .25),
            ("02", "THE <em>TRACK</em>", Ls("more") - .2, Ls("cloud") - .25),
            ("03", "UPDATES <em>STOP</em>", Ls("cloud") - .2, Ls("back") - .25),
            ("04", "BACK IN <em>VIEW</em>", Ls("back") - .2, T["land"])]
    for i, (n, title, a, b) in enumerate(rows):
        h.append(f'<div class="chap" id="ch{i}"><i>{n}</i><b>{title}</b></div>')
        HIDE.append(f"#ch{i}")
        add(f'tl.fromTo("#ch{i}",{{opacity:0,x:-24}},{{opacity:1,x:0,duration:.35,ease:"power3.out"}},{a:.3f});')
        add(f'tl.fromTo("#ch{i} i",{{scale:.4}},{{scale:1,duration:.4,ease:"back.out(2.2)"}},{a:.3f});')
        add(f'tl.to("#ch{i}",{{opacity:0,x:16,duration:.25,ease:"power2.in"}},{b - .25:.3f});')
    return "".join(h)


def brand():
    h = '<div id="brand"><span><em>ZUREL</em> / HOW IT WORKS</span><span>TRACKING</span></div>'
    add(f'tl.to("#brand",{{opacity:0,duration:.35}},{T["zurel"] + .1:.3f});')
    return h


def sensor_frame():
    return ('<div id="frame"><i class="tl"></i><i class="tr"></i><i class="bl"></i><i class="br"></i>'
            '<div class="ft"><span>SENSOR VIEW // OBSERVER 01</span><span>FIXED</span></div>'
            '<div class="fb"><span>EL 10&deg; // AZ 000&deg;</span><span>ILLUSTRATIVE SCENARIO</span></div></div>')


def hud():
    h = ('<div class="hud" id="hud"><i class="tl"></i><i class="tr"></i><i class="bl"></i><i class="br"></i>'
         '<div class="cell"><small>STATUS</small><b id="v_st">LAST SEEN</b></div>'
         '<div class="cell"><small>SIGHTINGS</small><b id="v_n">08</b></div>'
         '<div class="cell"><small>LAST SIGHTING</small><b id="v_ago">8.2 S</b></div>'
         '<div class="note">ILLUSTRATIVE // TIME SINCE LAST SIGHTING</div></div>')
    add(f'tl.to("#hud",{{opacity:0,y:20,duration:.35,ease:"power2.in"}},{T["zurel"] - .1:.3f});')
    return h


def rewind():
    h = '<div id="rew"><span class="tri"><s></s><s></s></span><b>REWIND</b></div>'
    HIDE.append("#rew")
    a, b = T["rew"] - .02, T["rew"] + 1.25
    add(f'tl.fromTo("#rew",{{opacity:0,scale:1.15}},{{opacity:1,scale:1,duration:.14,ease:"power3.out"}},{a:.3f});')
    for k in range(4):
        add(f'tl.to("#rew .tri",{{opacity:.35,duration:.08,yoyo:true,repeat:1}},{a + .25 + k * .25:.3f});')
    add(f'tl.to("#rew",{{opacity:0,duration:.15}},{b:.3f});')
    return h


def labels():
    L = [("last", "g", "LAST SEEN"), ("live", "b", "LIVE"), ("was", "b", "SIGHTING 01 // WAS HERE"), ("unk", "w", "HEADING: ?"),
         ("dir", "b", "DIRECTION OF TRAVEL"), ("nos", "w", "NO SIGHTING"), ("ring", "w", "COULD BE ANYWHERE IN HERE"),
         ("old", "w", "OLD TRACK"), ("act", "b", "ACTUAL POSITION"), ("obs", "w", "STATIONARY OBSERVER"),
         ("los", "w", "NO LINE OF SIGHT"), ("still", "b", "STILL FLYING"), ("notseen", "w", "NOT SEEN"), ("now", "b", "AIRCRAFT NOW")]
    return "".join(f'<div class="lab {c}" data-lab="{k}">{t}</div>' for k, c, t in L)


def endcard():
    h = ('<div id="endc"><img class="logo" src="assets/img/zurel-logo.svg" alt="ZUREL"/>'
         '<div class="tag">ENGINEERED FOR THE <em>MISSION.</em></div><div class="rule"></div>'
         '<div class="url">ZURELCONTRACTING.COM</div><div class="fol">FOLLOW FOR MORE SYSTEMS BREAKDOWNS</div></div>')
    HIDE.extend(["#endc .logo", "#endc .tag", "#endc .rule", "#endc .url", "#endc .fol"])
    tz = wd("zurel", "zurel")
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
#gl { width: 1080px; height: 1920px; display: block; }
#trk { position: absolute; left: 0; top: 0; width: 1080px; height: 1920px; overflow: visible; filter: drop-shadow(0 0 6px rgba(115,183,255,.35)); }
#brand { position: absolute; left: 70px; right: 70px; top: 258px; display: flex; justify-content: space-between; font: 500 23px/1 "IBM Plex Mono"; letter-spacing: 4px; color: #E4E9EE; text-shadow: 0 2px 10px rgba(0,0,0,.85), 0 0 4px rgba(0,0,0,.9), 0 0 18px rgba(10,16,28,.8); }
#brand em { font-style: normal; color: #A3D0FF; }
#frame { position: absolute; left: 50px; right: 50px; top: 404px; height: 724px; }
#frame > i { position: absolute; width: 46px; height: 46px; border: 0 solid rgba(245,247,250,.8); }
#frame > .tl { left: 0; top: 0; border-left-width: 3px; border-top-width: 3px; } #frame > .tr { right: 0; top: 0; border-right-width: 3px; border-top-width: 3px; }
#frame > .bl { left: 0; bottom: 0; border-left-width: 3px; border-bottom-width: 3px; } #frame > .br { right: 0; bottom: 0; border-right-width: 3px; border-bottom-width: 3px; }
#frame .ft, #frame .fb { position: absolute; left: 22px; right: 22px; display: flex; justify-content: space-between; font: 500 19px/1 "IBM Plex Mono"; letter-spacing: 3px; color: #DCE3EA; text-shadow: 0 2px 8px rgba(0,0,0,.9), 0 0 3px rgba(0,0,0,.8); }
#frame .ft { top: 18px; } #frame .fb { bottom: 18px; }
#frame .ft span:first-child { color: #C2DFFF; }
.chap { position: absolute; left: 70px; top: 312px; display: flex; align-items: center; gap: 20px; }
.chap i { display: grid; place-items: center; width: 64px; height: 64px; border-radius: 50%; background: #73B7FF; color: #06121F; font: 800 34px/1 "Barlow Condensed"; font-style: normal; box-shadow: 0 0 24px rgba(115,183,255,.45); }
.chap b { font: 700 64px/1 "Barlow Condensed"; letter-spacing: 1px; color: #F5F7FA; text-shadow: 0 4px 24px rgba(0,0,0,.7); }
.chap em { font-style: normal; color: #73B7FF; }
.cap { position: absolute; left: 0; right: 0; top: 1170px; white-space: nowrap; text-align: center; font: 700 82px/1.05 "Barlow Condensed"; letter-spacing: 1.5px; color: #F5F7FA; text-shadow: 0 4px 22px rgba(0,0,0,.85), 0 0 2px rgba(0,0,0,.6); }
.cap span { display: inline-block; padding: 2px 10px 4px; border-radius: 8px; }
.cap .k { text-shadow: none; }
.hud { position: absolute; left: 90px; right: 90px; top: 1312px; display: flex; flex-wrap: wrap; justify-content: center; padding: 18px 10px 16px; background: rgba(6,9,14,.66); border: 1px solid rgba(245,247,250,.14); }
.hud > i { position: absolute; width: 14px; height: 14px; border-color: #73B7FF; border-style: solid; border-width: 0; }
.hud .tl { left: -1px; top: -1px; border-left-width: 2px; border-top-width: 2px; } .hud .tr { right: -1px; top: -1px; border-right-width: 2px; border-top-width: 2px; }
.hud .bl { left: -1px; bottom: -1px; border-left-width: 2px; border-bottom-width: 2px; } .hud .br { right: -1px; bottom: -1px; border-right-width: 2px; border-bottom-width: 2px; }
.hud .cell { flex: 1; padding: 0 14px; border-left: 1px solid rgba(245,247,250,.12); text-align: center; } .hud .cell:first-of-type { border-left: 0; }
.hud small { display: block; font: 500 19px/1 "IBM Plex Mono"; letter-spacing: 3px; color: #A6ACB2; margin-bottom: 12px; white-space: nowrap; }
.hud b { display: block; font: 700 58px/1 "Barlow Condensed"; letter-spacing: 1px; color: #F5F7FA; white-space: nowrap; }
.hud b.on { color: #73B7FF; } .hud b.grey { color: #9AA1A8; }
.hud .note { flex-basis: 100%; margin-top: 12px; font: 500 16px/1 "IBM Plex Mono"; letter-spacing: 3px; color: #A6ACB2; text-align: center; }
#rew { position: absolute; left: 0; right: 0; top: 540px; display: flex; align-items: center; justify-content: center; gap: 26px; }
#rew .tri { display: flex; } #rew .tri s { width: 0; height: 0; border-top: 40px solid transparent; border-bottom: 40px solid transparent; border-right: 56px solid #F5F7FA; filter: drop-shadow(0 0 16px rgba(115,183,255,.6)); }
#rew b { font: 800 104px/1 "Barlow Condensed"; letter-spacing: 6px; color: #F5F7FA; text-shadow: 0 0 30px rgba(115,183,255,.55), 0 6px 30px rgba(0,0,0,.7); }
.lab { position: absolute; left: 0; top: 0; opacity: 0; padding: 8px 14px 9px; font: 500 23px/1 "IBM Plex Mono"; letter-spacing: 2px; white-space: nowrap; border-radius: 4px; background: rgba(6,9,14,.74); }
.lab.b { color: #A4CEFF; border: 1px solid rgba(115,183,255,.75); } .lab.w { color: #F5F7FA; border: 1px solid rgba(245,247,250,.5); } .lab.g { color: #C9CED3; border: 1px solid rgba(154,161,168,.8); }
#endc { position: absolute; inset: 0; }
#endc .logo { position: absolute; left: 50%; top: 700px; width: 640px; margin-left: -320px; }
#endc .rule { position: absolute; left: 270px; right: 270px; top: 870px; height: 1px; background: linear-gradient(90deg, rgba(115,183,255,0), #73B7FF, rgba(115,183,255,0)); }
#endc .tag { position: absolute; left: 0; right: 0; top: 905px; text-align: center; font: 700 76px/1 "Barlow Condensed"; letter-spacing: 2px; color: #F5F7FA; }
#endc .tag em { font-style: normal; color: #73B7FF; }
#endc .url { position: absolute; left: 0; right: 0; top: 1015px; text-align: center; font: 500 26px/1 "IBM Plex Mono"; letter-spacing: 6px; color: #8A9096; }
#endc .fol { position: absolute; left: 50%; top: 1360px; transform: translateX(-50%); white-space: nowrap; padding: 18px 30px 20px; border: 1px solid rgba(115,183,255,.6); background: rgba(115,183,255,.08); font: 500 26px/1 "IBM Plex Mono"; letter-spacing: 3px; color: #DCEBFF; }
"""


def build_js():
    src = os.path.join(B, "js")
    parts = [open(os.path.join(src, f), encoding="utf-8").read() for f in sorted(os.listdir(src)) if f.endswith(".js")]
    os.makedirs(os.path.join(ROOT, "assets", "js"), exist_ok=True)
    open(os.path.join(ROOT, "assets", "js", "seen.js"), "w", encoding="utf-8").write("\n".join(parts))


def main():
    build_js()
    br = brand()
    ch = chapters()
    hd = hud()
    rw = rewind()
    caps = captions()
    end = endcard()
    add("gsap.set(" + json.dumps(list(dict.fromkeys(HIDE))) + ",{opacity:0});")
    A.insert(0, A.pop())
    mix = "mix.wav" if os.path.exists(os.path.join(ROOT, "assets", "audio", "mix.wav")) else "vo.wav"
    ct = {"lines": LN, "end": DUR, "words": WORDS, "T": T}
    html = f"""<!doctype html>
<html lang="en" data-resolution="portrait">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=1080, height=1920" />
    <title>ZUREL last seen 9x16</title>
    <script type="importmap">{{"imports":{{"three":"./assets/vendor/three/three.module.min.js","three/addons/":"./assets/vendor/three/addons/"}}}}</script>
    <script src="assets/vendor/gsap.min.js"></script>
    <style>{CSS}</style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{DUR}" data-fps="30" data-width="1080" data-height="1920">
      <canvas id="gl" class="clip" data-hold data-start="0" data-duration="{DUR}" data-track-index="0"></canvas>
      <div id="pins" class="clip" data-start="0" data-duration="{DUR}" data-track-index="2" data-layout-allow-overflow><svg id="trk" viewBox="0 0 1080 1920" xmlns="http://www.w3.org/2000/svg"></svg>{labels()}</div>
      <div id="ui" class="clip" data-start="0" data-duration="{DUR}" data-track-index="3" data-layout-allow-overflow>{sensor_frame()}{br}{ch}{hd}{rw}{end}</div>
      <div id="caps" class="clip" data-start="0" data-duration="{DUR}" data-track-index="4">{caps}</div>
      <audio id="mix" src="assets/audio/{mix}" data-start="0" data-duration="{DUR}" data-track-index="10" data-volume="1"></audio>
    </div>
    <script>
      window.CT = {json.dumps(ct)};
      window.__timelines = window.__timelines || {{}};
      const tl = gsap.timeline({{ paused: true, defaults: {{ immediateRender: false }} }});
{chr(10).join(A)}
      tl.set({{}}, {{}}, {DUR});
      window.__timelines["main"] = tl;
    </script>
    <script type="module" src="assets/js/seen.js"></script>
  </body>
</html>
"""
    open(os.path.join(ROOT, "index.html"), "w", encoding="utf-8").write(html)
    print(f"wrote index.html {len(html) // 1024} KB, {DUR} s, audio {mix}")
    print({k: round(v, 2) for k, v in T.items()})


if __name__ == "__main__":
    main()
