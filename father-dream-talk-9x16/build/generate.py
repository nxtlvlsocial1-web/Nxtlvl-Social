"""index.html (captions + elements over assets/video/base.mp4), plan/cards.json (when a card is up) and plan/sfx.json.
Look: the ASEAN (ActEast v3) captions; on top, film-title lettering: small gold line, white serif name, thin gold rule. No boxes."""
import json, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
W = json.load(open(f"{ROOT}/plan/words.json")); CAPS = json.load(open(f"{ROOT}/plan/captions.json")); K = json.load(open(f"{ROOT}/plan/keep.json"))
SPEECH = sum(b - a for a, b in K["main"]) + sum(b - a for a, b in K["end"][:3]); DUR = round(round((SPEECH + 1.9) * 30) / 30, 3)
def t(word, near):
    c = [w for w in W if w["w"].strip(".,").lower() == word.lower()]; w = min(c, key=lambda w: abs(w["t0"] - near)); assert abs(w["t0"] - near) < 1.2, (word, near, w)
    return round(w["t0"] - .04, 3)
HUD, JS, CARDS, SFX = [], [], [], []
js = JS.append
def sfx(k, at, g=0): SFX.append(dict(k=k, t=round(at, 3), g=g))
def box(cid, t0, t1, inner, over=False):
    HUD.append(f'<div class="hud" id="{cid}"{" style=\"opacity:1\"" if t0 == 0 else ""}>{inner}</div>')
    js(f'tl.set("#{cid}",{{opacity:1}},{t0:.3f});tl.to("#{cid}",{{opacity:0,duration:.25,ease:"power2.in"}},{t1 - .25:.3f});')
    if not over: CARDS.append([round(t0, 3), round(t1, 3)])
def line(sel, at, d=.5):                                         # rises out of its own baseline
    js(f'tl.fromTo("{sel} b",{{yPercent:112}},{{yPercent:0,duration:{d},ease:"power3.out"}},{at:.3f});tl.set("{sel}",{{opacity:1}},{at:.3f});')
def fade(sel, at, snd=None, g=0):
    js(f'tl.fromTo("{sel}",{{opacity:0,y:12}},{{opacity:1,y:0,duration:.4,ease:"power2.out"}},{at:.3f});')
    if snd: sfx(snd, at + .02, g)
def rule(sel, at): js(f'tl.fromTo("{sel}",{{scaleX:0}},{{scaleX:1,duration:.6,ease:"power2.inOut"}},{at:.3f});')
def name(cid, t0, t1, main, small=None, at2=None, size=104, over=False, snd="swish", g=-3):
    """small gold line, serif name, thin rule: the one title style of this film"""
    y = 238 if small else 250
    box(cid, t0, t1, (f'<div class="k" id="{cid}k" style="top:{y}px">{small}</div>' if small else "") + f'<div class="m" id="{cid}a" style="top:{y + (50 if small else 0)}px;font-size:{size}px"><b>{main}</b></div><div class="r" id="{cid}r" style="top:{y + (50 if small else 0) + round(size * 1.26) + 12}px"></div>', over)
    line(f"#{cid}a", t0); rule(f"#{cid}r", t0 + .15); sfx(snd, t0 + .03, g)
    if small: fade(f"#{cid}k", at2 or t0 + .2)
def src(cid, t0, t1, txt, y=1264):                              # what the archive picture is
    HUD.append(f'<div class="src" id="{cid}" style="top:{y}px">{txt}</div>'); js(f'tl.fromTo("#{cid}",{{opacity:0}},{{opacity:1,duration:.3}},{t0 + .1:.3f});tl.to("#{cid}",{{opacity:0,duration:.18}},{t1 - .14:.3f});')

box("k0", 0, 6.55, '<div class="m" id="k0a" style="top:246px;font-size:90px;opacity:1"><b>Mera bachpan ka sapna</b></div><div class="r" id="k0r" style="top:382px"></div><div class="k big" id="k0b" style="top:402px;opacity:1">ab bete ke naam</div>')
js('tl.fromTo("#k0r",{scaleX:.25},{scaleX:1,duration:1.1,ease:"power2.out"},.1);')
box("k1", t("99%", 11.8), 16.05, '<div class="m gold" id="k1a" style="top:232px;font-size:156px"><b>99%</b></div><div class="k big" id="k1b" style="top:430px">filmon ki ijaazat nahi dete the</div>')
line("#k1a", t("99%", 11.8)); sfx("thud", t("99%", 11.8) + .03); fade("#k1b", t("filmon", 13.8))
name("k2", t("Mumbai", 28.5), 31.2, "Mumbai", None, None, 120, True, "ping")
name("k3", t("papa", 42.0), 43.85, "Kehne ki himmat nahi thi", "Papa se", None, 84)
box("k4", t("zimmedariyon", 68.5), 74.4, '<div class="m" id="k4b" style="top:238px;font-size:88px"><b>Pehle ghar ki zimmedari</b></div><div class="r" id="k4r" style="top:362px"></div><div class="k big" id="k4a" style="top:382px">phir apna sapna</div>')
line("#k4b", t("zimmedariyon", 68.5)); rule("#k4r", t("zimmedariyon", 68.5) + .15); sfx("swish", t("zimmedariyon", 68.5), -3); fade("#k4a", t("sarvopari", 69.6))
name("k5", t("Sahil", 93.9), 98.0, "Sahil", "Chhota beta", None, 124)
box("k6", t("Wo", 111.2), 121.1, '<div class="k" id="k6a" style="top:250px;right:550px">Us daur mein</div><div class="m" id="k6c" style="top:300px;right:550px;font-size:72px"><b>Aasaan</b></div><div class="v" id="k6v"></div><div class="k" id="k6b" style="top:250px;left:550px">Aaj</div><div class="m" id="k6d" style="top:300px;left:550px;font-size:72px"><b>Competition</b></div>')
fade("#k6a", t("Wo", 111.2)); line("#k6c", t("Wo", 111.2) + .1); sfx("swish", t("Wo", 111.2), -3); q = t("Lekin", 115.3); js(f'tl.fromTo("#k6v",{{scaleY:0}},{{scaleY:1,duration:.5,ease:"power2.inOut"}},{q:.3f});'); fade("#k6b", q + .1); line("#k6d", q + .2); sfx("swish", q + .1, -3)
name("k7", t("Kanpur", 145.7), 151.0, "Kanpur", "Kidwai Nagar", None, 124, False, "ping")
name("k8", t("Sushil", 157.3), 162.4, "Sushil Chak ji", "Bade bhai", None, 112)
name("k9", t("Ratan", 168.8), 175.9, "Shri Ratan Rathore ji", "Actor", t("acting", 172.3), 96)
name("k10", t("pehla", 181.9), 185.85, "Pehla theatre", "Sahil ka", None, 116, True)
name("k11", t("Omendra", 205.7), 212.0, "Dr. Omendra Kumar ji", "Bade dil se saath diya", t("dil", 209.6), 96)
th = [("Shri Ratan Rathore ji", t("Ratan", 218.9)), ("Dr. Omendra Kumar ji", t("Omendra", 220.7)), ("Sushil Chak ji", t("Sushil", 222.6))]
box("k12", t("dhanyavaad", 217.8), 227.8, '<div class="k big" id="k12h" style="top:232px">Dhanyavaad</div><div class="r" id="k12r" style="top:294px"></div>' + "".join(f'<div class="m" id="k12_{i}" style="top:{306 + i * 72}px;font-size:58px"><b>{n}</b></div>' for i, (n, _) in enumerate(th)))
fade("#k12h", t("dhanyavaad", 217.8), "ping"); rule("#k12r", t("dhanyavaad", 217.8) + .1)
for i, (n, a) in enumerate(th): line(f"#k12_{i}", a); sfx("tick", a, -3)
ck = [("Kadi mehnat", t("kadi", 237.9)), ("Tyaag", t("tyaag", 239.3)), ("Samay", t("samay", 240.1)), ("Aarthik saath", t("aarthik", 241.4))]
box("k13", ck[0][1] - .05, 246.9, "".join(f'<div class="m" id="k13_{i}" style="top:{250 + (i // 2) * 100}px;{"right:550px" if i % 2 == 0 else "left:550px"};font-size:62px"><b>{n}</b></div>' for i, (n, _) in enumerate(ck)) + '<div class="r" id="k13r" style="top:338px"></div>')
rule("#k13r", ck[0][1])
for i, (n, a) in enumerate(ck): line(f"#k13_{i}", a); sfx("tick", a, -3)
name("k14", t("Utkarsh", 260.9), 264.95, "Utkarsh Chak", "Director, production house", t("production", 262.5), 116)
name("k15", t("Delhi", 265.1), 267.4, "Delhi", None, None, 124, True, "ping")
name("k17", t("Connaught", 294.9), 300.5, "Bela Theatre", "Connaught Place, Delhi", None, 120, False, "ping")
name("k18", t("audition", 307.2) - .5, 308.45, "Sahil ka audition", None, None, 104, True)
box("k19", t("12", 318.7), 323.6, '<div class="m gold" id="k19a" style="top:232px;font-size:130px"><b>12 play</b></div><div class="k big" id="k19b" style="top:398px">har play chaar chaar baar</div>')
line("#k19a", t("12", 318.7)); sfx("thud", t("12", 318.7) + .03); fade("#k19b", t("chaar", 322.1))
name("k20", t("Indira", 327.2), 335.6, "Acting ka diploma", "Indira Gandhi University", None, 108)
box("k21", t("dridh", 340.3), 346.05, '<div class="k big" id="k21a" style="top:238px;right:560px">Dridh nishchay</div><div class="k big" id="k21b" style="top:238px;left:560px">Imaandari</div><div class="m" id="k21c" style="top:308px;font-size:96px"><b>Safalta zaroor milegi</b></div><div class="r" id="k21r" style="top:442px"></div>')
fade("#k21a", t("dridh", 340.3), "tick", -3); fade("#k21b", t("imaandari", 342.3), "tick", -3); line("#k21c", t("safalta", 344.6), .4); rule("#k21r", t("safalta", 344.6)); sfx("ping", t("safalta", 344.6))
box("k22", t("sapna", 358.6), DUR + 1, '<div class="m" id="k22a" style="top:236px;font-size:96px"><b>Mera sapna</b></div><div class="m gold" id="k22b" style="top:346px;font-size:96px"><b>sach hoga</b></div><div class="r" id="k22r" style="top:478px"></div>')
line("#k22a", t("sapna", 358.6)); line("#k22b", t("sach", 359.1)); rule("#k22r", t("sach", 359.1) + .2); sfx("ping", t("sach", 359.1))
RH, TD = "Raja Harishchandra, 1913", "A Throw of Dice, 1929"
src("s0", 8.17, 10.38, "Bharat ki pehli feature film, 1913"); src("s1", 21.62, 25.73, RH, 1180); src("s2", 31.32, 33.74, RH); src("s3", 36.75, 39.76, "Dadasaheb Phalke", 1540); src("s4", 52.40, 54.41, "Alam Ara ki recording, 1931", 1540)
src("s5", 85.28, 87.61, RH); src("s6", 111.17, 115.20, TD); src("s7", 133.57, 136.45, TD); src("s8", 201.31, 205.63, RH); src("s9", 318.62, 323.68, RH)

cap = []
for c in CAPS:
    key = set(c["key"]); c["t1"] = min(c["t1"], DUR)
    cap.append(f'<div class="cp" id="c{c["i"]}">' + "".join("<div>" + " ".join(f'<span id="w{i}">{W[i]["w"].replace("...", "")}</span>' for i in ln) + "</div>" for ln in c["lines"]) + "</div>")
    js(f'tl.fromTo("#c{c["i"]}",{{opacity:0,y:14}},{{opacity:1,y:0,duration:.14,ease:"power2.out",immediateRender:false}},{c["t0"]:.3f});tl.set("#c{c["i"]}",{{opacity:0}},{c["t1"]:.3f});')
    for ln in c["lines"]:
        for i in ln: js(f'tl.to("#w{i}",{{color:"{"#FFD23A" if i in key else "#FFFFFF"}",duration:.09,ease:"none"}},{max(c["t0"], W[i]["t0"] - .03):.3f});')
open(f"{ROOT}/index.html", "w").write(f"""<!doctype html>
<html lang="en" data-resolution="portrait">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=1080, height=1920" />
    <title>Father's dream talk 9x16</title>
    <style>
      @font-face {{ font-family: "DM Serif Display"; font-weight: 400; src: url(assets/fonts/DMSerifDisplay.woff2); }}
      @font-face {{ font-family: "Inter Tight"; font-weight: 100 900; src: url(assets/fonts/InterTight-wght.ttf); }}
      * {{ margin: 0; padding: 0; box-sizing: border-box; }}
      html, body {{ width: 1080px; height: 1920px; overflow: hidden; background: #0b0d10; }}
      #root {{ position: relative; width: 1080px; height: 1920px; overflow: hidden; color: #fff; }}
      #base {{ position: absolute; left: 0; top: 0; width: 1080px; height: 1920px; }}
      #caps {{ position: absolute; inset: 0; }}
      .cp {{ position: absolute; left: 60px; right: 60px; top: 1330px; text-align: center; font: 800 62px/1.16 "Inter Tight"; letter-spacing: -.015em; color: rgba(255,255,255,.6); opacity: 0; text-shadow: 0 4px 14px rgba(0,0,0,.75), 0 0 2px rgba(0,0,0,.9); }}
      .cp div {{ white-space: nowrap; }}
      .hud {{ position: absolute; inset: 0; opacity: 0; }}
      .hud::before {{ content: ""; position: absolute; left: 0; right: 0; top: 0; height: 700px; background: linear-gradient(rgba(8,6,4,.62), rgba(8,6,4,.5) 45%, rgba(8,6,4,0)); }}
      .m, .k {{ position: absolute; left: 0; right: 0; margin: 0 auto; width: max-content; white-space: nowrap; text-align: center; opacity: 0; }}
      .m {{ font-family: "DM Serif Display"; font-weight: 400; line-height: 1.26; color: #fff; overflow: hidden; padding: 0 10px; }}
      .m b {{ display: block; font-weight: 400; text-shadow: 0 2px 10px rgba(0,0,0,.45); }}
      .gold {{ color: #F0CB82; }}
      .k {{ font: 600 40px/1.2 "Inter Tight"; color: #F0CB82; text-shadow: 0 2px 8px rgba(0,0,0,.6); }}
      .k.big {{ font-size: 48px; }}
      .r {{ position: absolute; left: 390px; width: 300px; height: 3px; background: linear-gradient(90deg, rgba(240,203,130,0), #F0CB82 25%, #F0CB82 75%, rgba(240,203,130,0)); }}
      .v {{ position: absolute; left: 539px; top: 250px; width: 3px; height: 150px; background: linear-gradient(rgba(240,203,130,0), #F0CB82 25%, #F0CB82 75%, rgba(240,203,130,0)); }}
      .src {{ position: absolute; left: 0; right: 0; text-align: center; font: 500 32px/1.2 "Inter Tight"; color: rgba(255,248,235,.86); text-shadow: 0 2px 8px rgba(0,0,0,.9); opacity: 0; }}
    </style>
    <script src="assets/vendor/gsap.min.js"></script>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{DUR:.3f}" data-fps="30" data-width="1080" data-height="1920">
      <video id="base" src="assets/video/base.mp4" data-start="0" data-duration="{DUR:.3f}" data-media-start="0" data-track-index="1" muted playsinline></video>
      {chr(10).join("      " + h for h in HUD).strip()}
      <div id="caps">{"".join(cap)}</div>
    </div>
    <script>
      window.__timelines = window.__timelines || {{}};
      const tl = gsap.timeline({{ paused: true }});
      {chr(10).join("      " + j for j in JS).strip()}
      tl.set({{}}, {{}}, {DUR:.3f});
      window.__timelines["main"] = tl;
    </script>
  </body>
</html>
""")
json.dump(CARDS, open(f"{ROOT}/plan/cards.json", "w")); json.dump(sorted(SFX, key=lambda s: s["t"]), open(f"{ROOT}/plan/sfx.json", "w"), indent=0)
print("duration", DUR, "cards", len(HUD), "sfx", len(SFX))
