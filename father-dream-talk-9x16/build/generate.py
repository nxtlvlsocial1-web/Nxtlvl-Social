"""index.html (captions + elements over assets/video/base.mp4), plan/cards.json (when a card is up) and plan/sfx.json.
Look: the ASEAN (ActEast v3) captions and pills."""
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
    js(f'tl.set("#{cid}",{{opacity:1}},{t0:.3f});tl.to("#{cid}",{{opacity:0,y:-22,duration:.22,ease:"power2.in"}},{t1 - .22:.3f});')
    if not over: CARDS.append([round(t0, 3), round(t1, 3)])
def pop(sel, at, snd="pop", g=0):
    js(f'tl.fromTo("{sel}",{{opacity:0,scale:.72,y:26}},{{opacity:1,scale:1,y:0,duration:.42,ease:"back.out(1.7)"}},{at:.3f});')
    if snd: sfx(snd, at + .03, g)
def rise(sel, at, snd=None):
    js(f'tl.fromTo("{sel}",{{opacity:0,y:34}},{{opacity:1,y:0,duration:.36,ease:"power3.out"}},{at:.3f});')
    if snd: sfx(snd, at + .02, -3)
PIN = '<svg class="pin" viewBox="0 0 24 24"><path fill="#fff" d="M12 1.5a7.6 7.6 0 0 0-7.6 7.6c0 5.6 7.6 13.4 7.6 13.4s7.6-7.8 7.6-13.4A7.6 7.6 0 0 0 12 1.5Zm0 10.6a3 3 0 1 1 0-6 3 3 0 0 1 0 6Z"/></svg>'
def title(cid, t0, t1, a, b, at2=None):
    box(cid, t0, t1, f'<div class="tt" id="{cid}a" style="top:262px">{a}</div><div class="yb" id="{cid}b" style="top:372px">{b}</div>')
    rise(f"#{cid}a", t0, "swish"); pop(f"#{cid}b", at2 or t0 + .22, "pop")
def person(cid, t0, t1, name, role, at2=None):
    box(cid, t0, t1, f'<div class="pl" id="{cid}a" style="top:300px">{name}</div><div class="pl white" id="{cid}b" style="top:436px">{role}</div>')
    pop(f"#{cid}a", t0, "pop"); rise(f"#{cid}b", at2 or t0 + .28)
def place(cid, t0, t1, name, sub=None, over=False):
    box(cid, t0, t1, f'<div class="pl" id="{cid}a" style="top:300px">{PIN}{name}</div>' + (f'<div class="pl white" id="{cid}b" style="top:436px">{sub}</div>' if sub else ""), over)
    pop(f"#{cid}a", t0, "ping")
    if sub: rise(f"#{cid}b", t0 + .3)
def tag(cid, t0, t1, a, cls="white", over=False, snd="pop", top=320):
    box(cid, t0, t1, f'<div class="pl {cls}" id="{cid}a" style="top:{top}px">{a}</div>', over); pop(f"#{cid}a", t0, snd)

box("k0", 0, 6.55, '<div class="tt" id="k0a" style="top:262px;opacity:1">Mera bachpan ka sapna</div><div class="yb" id="k0b" style="top:372px;opacity:1">ab bete ke naam</div>')
js('tl.fromTo("#k0b",{scale:1},{scale:1.07,duration:.18,yoyo:true,repeat:1,ease:"power2.out"},.5);')
box("k1", t("99%", 11.8), 16.05, '<div class="yb big" id="k1a" style="top:262px">99%</div><div class="pl white" id="k1b" style="top:480px">filmon ki ijaazat nahi dete the</div>')
pop("#k1a", t("99%", 11.8), "thud"); rise("#k1b", t("filmon", 13.8))
place("k2", t("Mumbai", 28.5), 31.2, "Mumbai", None, True)
tag("k3", t("himmat", 43.1), 46.0, "Papa se kehne ki himmat nahi thi", "white sm")
box("k4", t("zimmedariyon", 68.5), 74.4, '<div class="pl white" id="k4a" style="top:290px">Apna sapna</div><div class="pl" id="k4b" style="top:426px">Pehle ghar ki zimmedari</div>')
pop("#k4b", t("zimmedariyon", 68.5), "pop"); rise("#k4a", t("sarvopari", 69.6)); js(f'tl.to("#k4a",{{opacity:.55,scale:.88,duration:.5,ease:"power2.inOut"}},{t("uthate", 72.2):.3f});')
person("k5", t("Sahil", 93.9), 98.0, "Sahil", "Chhota beta, acting ka shauk")
box("k6", t("Wo", 111.2), 121.1, '<div class="pl white" id="k6a" style="top:290px">Pehle: aasaan tha</div><div class="pl" id="k6b" style="top:426px">Ab: bahut competition</div>')
pop("#k6a", t("Wo", 111.2), "pop"); pop("#k6b", t("Lekin", 115.3), "pop")
place("k7", t("Kanpur", 145.7), 151.0, "Kidwai Nagar, Kanpur", "Yahin se shuruaat")
person("k8", t("Sushil", 157.3), 162.4, "Sushil Chak ji", "Bade bhai, sahi raasta dikhaya")
person("k9", t("Ratan", 168.8), 175.9, "Shri Ratan Rathore ji", "Actor, bade bannaron ke saath kaam", t("acting", 172.3))
tag("k10", t("pehla", 181.9), 185.85, "Pehla theatre", "", True, "swish")
person("k11", t("Omendra", 205.7), 212.0, "Dr. Omendra Kumar ji", "Bade dil se saath diya", t("dil", 209.6))
th = [("Ratan Rathore ji", t("Ratan", 218.9)), ("Dr. Omendra Kumar ji", t("Omendra", 220.7)), ("Sushil Chak ji", t("Sushil", 222.6))]
box("k12", t("dhanyavaad", 217.8), 227.8, '<div class="pl" id="k12h" style="top:236px">Dhanyavaad</div>' + "".join(f'<div class="pl white sm" id="k12_{i}" style="top:{372 + i * 104}px">{n}</div>' for i, (n, _) in enumerate(th)))
pop("#k12h", t("dhanyavaad", 217.8), "ping")
for i, (n, a) in enumerate(th): rise(f"#k12_{i}", a, "tick")
ck = [("Kadi mehnat", t("kadi", 237.9)), ("Tyaag", t("tyaag", 239.3)), ("Samay", t("samay", 240.1)), ("Aarthik saath", t("aarthik", 241.4))]
box("k13", ck[0][1] - .05, 246.9, "".join(f'<div class="pl white half" id="k13_{i}" style="top:{290 + (i // 2) * 128}px;left:{70 + (i % 2) * 480}px"><i></i>{n}</div>' for i, (n, _) in enumerate(ck)))
for i, (n, a) in enumerate(ck): pop(f"#k13_{i}", a, "tick")
person("k14", t("Utkarsh", 260.9), 264.95, "Utkarsh Chak", "Production house ke director", t("production", 262.5))
place("k15", t("Delhi", 265.1), 267.4, "Delhi", None, True)
tag("k16", t("IAS", 267.6), 269.95, "IAS ki coaching", "white", True, "pop", 236)
place("k17", t("Connaught", 294.9), 300.5, "Bela Theatre", "Connaught Place, Delhi")
tag("k18", t("audition", 307.2) - .5, 308.45, "Sahil ka audition", "", True, "pop", 236)
box("k19", t("12", 318.7), 323.6, '<div class="yb big" id="k19a" style="top:262px">12 play</div><div class="pl white" id="k19b" style="top:480px">har play 4 baar</div>')
pop("#k19a", t("12", 318.7), "thud"); pop("#k19b", t("chaar", 322.1), "pop")
box("k20", t("Indira", 327.2), 335.6, '<div class="pl" id="k20a" style="top:300px">Acting ka diploma</div><div class="pl white" id="k20b" style="top:436px">Indira Gandhi University</div>')
rise("#k20b", t("Indira", 327.2)); pop("#k20a", t("diploma", 329.0), "pop")
box("k21", t("dridh", 340.3), 346.05, '<div class="pl white half" id="k21a" style="top:290px;left:70px">Dridh nishchay</div><div class="pl white half" id="k21b" style="top:290px;left:550px">Imaandari</div><div class="yb" id="k21c" style="top:426px">Safalta zaroor milegi</div>')
pop("#k21a", t("dridh", 340.3), "tick"); pop("#k21b", t("imaandari", 342.3), "tick"); pop("#k21c", t("safalta", 344.6), "ping")
box("k22", t("sapna", 358.6), DUR + 1, '<div class="tt" id="k22a" style="top:262px">Mera sapna</div><div class="yb" id="k22b" style="top:372px">sach hoga</div>')
rise("#k22a", t("sapna", 358.6)); pop("#k22b", t("sach", 359.1), "ping")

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
      @font-face {{ font-family: "Barlow Condensed"; font-weight: 800; src: url(assets/fonts/BarlowCondensed-ExtraBold.ttf); }}
      @font-face {{ font-family: "Inter Tight"; font-weight: 100 900; src: url(assets/fonts/InterTight-wght.ttf); }}
      * {{ margin: 0; padding: 0; box-sizing: border-box; }}
      html, body {{ width: 1080px; height: 1920px; overflow: hidden; background: #0b0d10; }}
      #root {{ position: relative; width: 1080px; height: 1920px; overflow: hidden; color: #fff; }}
      #base {{ position: absolute; left: 0; top: 0; width: 1080px; height: 1920px; }}
      #caps {{ position: absolute; inset: 0; }}
      .cp {{ position: absolute; left: 60px; right: 60px; top: 1330px; text-align: center; font: 800 62px/1.16 "Inter Tight"; letter-spacing: -.015em; color: rgba(255,255,255,.6); opacity: 0; text-shadow: 0 4px 14px rgba(0,0,0,.75), 0 0 2px rgba(0,0,0,.9); }}
      .cp div {{ white-space: nowrap; }}
      .hud {{ position: absolute; inset: 0; opacity: 0; }}
      .tt, .yb, .pl {{ position: absolute; left: 0; right: 0; margin: 0 auto; width: max-content; white-space: nowrap; font: 800 80px/1 "Barlow Condensed"; opacity: 0; }}
      .tt {{ font-size: 100px; letter-spacing: .01em; color: #fff; text-shadow: 0 5px 18px rgba(0,0,0,.8), 0 0 4px rgba(0,0,0,.7); }}
      .yb {{ font-size: 100px; padding: 10px 34px 16px; background: #FFD23A; color: #111; border-radius: 10px; box-shadow: 0 12px 26px rgba(0,0,0,.35); }}
      .yb.big {{ font-size: 176px; padding: 4px 44px 18px; border-radius: 16px; }}
      .pl {{ padding: 14px 40px 18px; border-radius: 26px; letter-spacing: .02em; color: #fff; border: 6px solid rgba(255,255,255,.92); background: linear-gradient(#f2403a, #c81f1b); box-shadow: 0 12px 26px rgba(0,0,0,.4); }}
      .pl.white {{ background: linear-gradient(#fff, #e9edf2); color: #d8231f; border-color: #f2403a; font-size: 60px; }}
      .pl.sm {{ font-size: 56px; padding: 10px 34px 14px; border-width: 5px; border-radius: 22px; }}
      .pl.half {{ right: auto; margin: 0; width: 460px; text-align: center; padding-left: 16px; padding-right: 16px; }}
      .pl .pin {{ width: 62px; height: 62px; vertical-align: -6px; margin-right: 14px; }}
      .pl i {{ display: inline-block; width: 24px; height: 42px; margin: 0 22px 2px 0; border: solid #d8231f; border-width: 0 9px 9px 0; transform: rotate(42deg); vertical-align: 2px; }}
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
