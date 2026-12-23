"""Creators 100X reel: "Three things before you post" (keyword POST). Lane A: creator tips, no AI, no Creedom on screen.

Voice: Kokoro-82M af_heart (open source, Apache 2.0), build/vo_kokoro.py. No music (owner rule), quiet Epidemic SFX.
Look: Space age (gradient rotation, brands/creators-100x/gradients.md): black, ultramarine, aqua, a planet's horizon; coral
only means OFF. Saira Condensed caps for the captions. No series tag, no floating balls, no underlines.

  S1 hook   frame 0: a huge lit "#" over its switch; the switch slams OFF, the "#" cracks and falls; three switches rise
  S2        thirty hashtag tiles, a flat reach line; a laser cuts them down to five
  S3  1     switch 1; "new vlog" matches nothing; "easy pasta for students" locks into the search bar, the reel comes up
  S4  2     switch 2; settings, media quality, the toggle; the soft reel is scanned sharp
  S5  3     switch 3; tap the caption, add a poll, taps land, bars fill (example numbers, labelled)
  S6        all three on, the weak reel still falls over; quick lap, then every reel
  S7 CTA    POST keys, the checklist; the "#" switch slides in for the loop to frame 0
Writes index.html and plan/sfx_events.json."""
import json, pathlib, random
P = pathlib.Path(__file__).resolve().parent.parent
HW = json.loads((P / "plan/heard.json").read_text())
BLK, ULT, AQUA, WHITE, HOT = "#04060F", "#2340FF", "#35F0DC", "#F3F8FF", "#FF5A3C"
DUR = round(HW[-1]["e"] + 1.45, 2); tlp = DUR - 0.45
norm = lambda w: w.lower().strip(",.!?:'")
for w in HW:
    if norm(w["w"]) == "comment": w["s"] = 29.79      # whisper stamps the pause before it; the phrase starts here (plan/phrases.json)
def W(word, nth=0): return [w["s"] for w in HW if norm(w["w"]) == word][nth]

# "|" breaks the line, *word* is aqua, {n}: spoken words shown elsewhere (the 3D keys)
CH = ["Stop counting | on *hashtags.*", "Do these | *three* *things*", "before | you *post.*", "The *head* of | *Instagram* says", "hashtags don't get | you more *reach.*", "And now, you | only get *five.*", "So, | *number* *one.*",
      "Write your | *caption*", "the way | people *search.*", "Not | “new vlog”.", "Write “*easy* *pasta* | *for* *students*”.", "*Number* *two.*", "In your | *settings,*", "open | *media* *quality*", "and | turn *on*",
      "“Upload at | *highest* *quality*”.", "*Number* *three.*", "Tap your | *caption*", "and add | a *poll.*", "Now people can | answer with *one* *tap.*", "They won't save | a *weak* reel.", "But they're | *quick,*", "so do them | *every* *time.*", "Comment {1}", "and I'll send you my | *posting* *checklist.*"]
wi, chunks = 0, []
for c in CH:
    lines, cur, first = [], [], wi
    for tok in c.split():
        if tok == "|": lines.append(cur); cur = []; continue
        if tok[0] == "{": wi += int(tok[1:-1]); continue
        cur.append((tok.replace("*", ""), "*" in tok, HW[wi]["s"])); wi += 1
    lines.append(cur); chunks.append({"t": HW[first]["s"], "lines": lines})
assert wi == len(HW), (wi, len(HW))

T3 = {"DUR": DUR, "tlp": tlp, "slam": .46, "crack": .60, "t_these": W("these"), "t_three": W("three"), "S2": W("the") - .1, "t_dont": W("don't"), "t_reach": W("reach"), "t_only": W("only"), "t_five": W("five"), "laser": W("five") - .34,
      "S3": W("so") - .1, "f1": W("one") + .02, "t_write": W("write") - .04, "t_search": W("search"), "t_not": W("not"), "t_easy": W("easy"), "t_students": W("students"), "res": W("students") + .2,
      "S4": W("number", 1) - .1, "f2": W("two") + .02, "t_settings": W("settings"), "t_media": W("media"), "t_quality": W("quality"), "tog": W("on", 1), "t_upload": W("highest") - .22, "scan": W("highest") + .06,
      "S5": W("number", 2) - .08, "f3": W("three", 1) + .02, "t_tap": W("tap"), "t_cap3": W("caption", 1), "t_add": W("add"), "t_poll": W("poll"), "t_tap2": W("tap", 1),
      "S6": W("they") - .08, "t_weak": W("week"), "t_but": W("but"), "t_quick": W("quick") - .06, "t_so": W("every") - .22, "S7": W("comment") - .1, "t_post": W("post", 1)}
T3 = {k: round(v, 3) for k, v in T3.items()}; t = T3
T3["MT"] = [round(W(w, n) + .06, 3) for w, n in (("easy", 0), ("pasta", 0), ("for", 0), ("students", 0))]
T3["TAPS"] = [[24.12, 380, 1052], [24.42, 700, 1162], [24.72, 560, 1052], [24.98, 440, 1272], [t["t_tap2"], 540, 1052]]
TL, SFX, EARLY, OVER = [], [], {}, []
js = lambda d: "{" + ", ".join(f"{k}: {json.dumps(v) if isinstance(v, str) else v}" for k, v in d.items()) + "}"
def _rec(sel, props, tt, kind):
    for k, v in props.items():
        if (sel, k) not in EARLY or tt < EARLY[(sel, k)][0]: EARLY[(sel, k)] = (tt, kind, v)
def to(sel, a, b, tt, d, ease="power3.out", pre=True):
    TL.append(f'tl.fromTo("{sel}", {js(a)}, {js({**b, "duration": round(d, 3), "ease": ease})[:-1]}, immediateRender: false}}, {max(0, tt):.3f});')
    if pre: _rec(sel, a, tt, "from")
def st(sel, p, tt): TL.append(f'tl.set("{sel}", {js(p)}, {max(0, tt):.3f});'); _rec(sel, p, tt, "set")
def sfx(kind, tt, g=0.0): SFX.append({"kind": kind, "t": round(max(0, tt), 3), "gain": g})

# ---------------------------------------------------------------- captions: the line stands dim, each word snaps on as it is spoken
DIM, LIT = {"opacity": .3, "scale": .94, "y": 8}, {"opacity": 1, "scale": 1, "y": 0}
big = {0: 142, 1: 142, 2: 142, 6: 142, 11: 160, 16: 160, 19: 112, 21: 142, 23: 150, 24: 112}
for k, c in enumerate(chunks):
    t0 = 0 if k == 0 else c["t"] - .1; t1 = chunks[k + 1]["t"] - .1 if k + 1 < len(chunks) else tlp + .05; n, html = 0, ""
    for ln in c["lines"]:
        row = ""
        for w, key, s in ln:
            row += f'<span id="h{k}w{n}"{" class=k" if key else ""}>{w}</span> '
            if not (k == 0 and n == 0): to(f"#h{k}w{n}", DIM, LIT, s - .06, .16, "back.out(2.4)")
            n += 1
        html += f"<div>{row}</div>"
    OVER.append(f'<div class="hl" id="hl{k}" style="font-size:{big.get(k, 124)}px{";opacity:1" if k == 0 else ""}"><section>{html}</section></div>')
    if k: to(f"#hl{k}", {"opacity": 0, "y": 46}, {"opacity": 1, "y": 0}, t0, .13)
    to(f"#hl{k}", {"opacity": 1, "y": 0}, {"opacity": 0, "y": -34}, t1 - .09, .08, "power2.in", pre=False)
st("#hl0", {"opacity": 0}, tlp - .02); to("#hl0", {"opacity": 0, "y": 46}, {"opacity": 1, "y": 0}, tlp + .05, .25, pre=False)
for n in range(1, 4): st(f"#h0w{n}", DIM, tlp)

# ---------------------------------------------------------------- cuts: a bar of light sweeps the frame
OVER.append('<div id="sweep"></div>')
for i, tt in enumerate([t["S2"], t["S3"], t["t_write"], t["S4"], t["t_settings"] - .2, t["S5"], t["t_tap"] - .06, t["S6"], t["S7"]]):
    d = 1 if i % 2 else -1; to("#sweep", {"x": -1500 * d, "skewX": -14, "opacity": .85}, {"x": 1500 * d, "skewX": -14, "opacity": .85}, tt - .17, .34, "none", pre=i == 0); sfx("whoosh", tt - .5, -4)

# ---------------------------------------------------------------- cards and labels
def pill(id_, tx, y, t0, t1, cls="", x=540):
    OVER.append(f'<div class="pl {cls}" id="{id_}" style="top:{y}px;left:{x - 500}px"><span>{tx}</span></div>')
    to(f"#{id_}", {"opacity": 0, "scale": .6}, {"opacity": 1, "scale": 1}, t0, .28, "back.out(2)"); to(f"#{id_}", {"opacity": 1}, {"opacity": 0}, t1 - .14, .12, "power2.in", pre=False)
def card(id_, html, top, w, t0, t1, cls="", drop=150):
    OVER.append(f'<div class="ap {cls}" id="{id_}" style="top:{top}px;width:{w}px;left:{(1080 - w) // 2}px">{html}</div>')
    to(f"#{id_}", {"opacity": 0, "y": drop, "rotationX": 42 if drop > 0 else -42, "scale": .84}, {"opacity": 1, "y": 0, "rotationX": 0, "scale": 1}, t0, .42, "back.out(1.5)")
    to(f"#{id_}", {"opacity": 1, "y": 0}, {"opacity": 0, "y": -drop / 2}, t1 - .16, .16, "power2.in", pre=False)
pill("p_mos", "ADAM MOSSERI, HEAD OF INSTAGRAM", 566, W("instagram"), t["laser"])
pill("p_rch", "REACH", 690, t["t_dont"] - .1, t["laser"], "bare", 230)
pill("p_five", "HASHTAGS PER POST, MAX", 1390, t["t_five"] - .06, t["S3"], "on")

# S3: the search bar and the caption
q = ["easy", "pasta", "for", "students"]
card("sb", '<u id="sp">Search</u><p>' + " ".join(f'<span id="sw{i}">{w}</span>' for i, w in enumerate(q)) + "</p>", 588, 940, t["t_write"], t["S4"] - .02, "gl sb", -150)
for i in range(4):
    to(f"#sw{i}", {"opacity": 0, "y": 14}, {"opacity": 1, "y": 0}, W("people") - .16 + i * .15, .12); sfx("key", W("people") - .16 + i * .15, 0)
    to(f"#sw{i}", {"color": WHITE, "scale": 1}, {"color": AQUA, "scale": 1.1}, T3["MT"][i] + .12, .1, pre=True); to(f"#sw{i}", {"scale": 1.1}, {"scale": 1}, T3["MT"][i] + .22, .2, pre=False)
pill("p_srch", "WHAT PEOPLE TYPE", 766, W("way"), t["t_not"] - .04)
card("cc", '<small>YOUR CAPTION</small><div class="ln"><u id="cp">Write a caption</u><b id="bad">new vlog</b><p>' + " ".join(f'<span id="cw{i}">{w}</span>' for i, w in enumerate(["Easy", "pasta", "for", "students"])) + "</p></div>", 1010, 940, W("caption") - .12, t["res"] + .02, "gl cc")
to("#sp", {"opacity": .6}, {"opacity": 0}, W("people") - .2, .08); to("#cp", {"opacity": .6}, {"opacity": 0}, W("new") - .1, .08)
to("#bad", {"opacity": 0, "y": 20}, {"opacity": 1, "y": 0}, W("new") - .04, .14); to("#bad", {"opacity": 1, "x": 0}, {"opacity": 0, "x": -160}, W("write", 1) - .04, .14, "power2.in", pre=False)
card("nm", '<i>&times;</i><p>No match</p>', 850, 470, W("vlog") + .06, W("write", 1), "hot nm", 60)
for i, dx in enumerate((-16, 14, -9, 0)): to("#cc", {"x": [0, -16, 14, -9][i]}, {"x": dx}, W("vlog") + .1 + i * .045, .045, "none", pre=i == 0)
for i in range(4): to(f"#cw{i}", {"opacity": 0, "y": 40, "scale": .6}, {"opacity": 1, "y": 0, "scale": 1}, T3["MT"][i] - .1, .18, "back.out(2)"); sfx("key", T3["MT"][i] - .08, 4)
pill("p_ex1", "EXAMPLE", 800, t["res"] + .1, t["S4"] - .06, "", 900)

# S4: where it is
pill("p_path", "PROFILE &rsaquo; MENU &rsaquo; YOUR APP AND MEDIA", 1456, t["t_settings"] - .06, t["tog"] - .2)
pill("p_soft", "SOFT", 1456, t["t_upload"] + .16, t["scan"] + .3, "off"); pill("p_shrp", "SHARP", 1456, t["scan"] + .5, t["S5"] - .1, "on")

# S5: the poll lifts off the phone
opts = [("One-pan pasta", 58), ("Fried rice", 27), ("Tacos", 15)]
card("po", '<small>EXAMPLE POLL</small><h4>What should I cook next?</h4>' + "".join(f'<div class="op"><i id="b{i}"></i><p>{o}</p><b id="n{i}">{n}%</b></div>' for i, (o, n) in enumerate(opts)), 824, 860, t["t_poll"] - .04, t["S6"] - .02, "gl po", 190)
for i, (o, n) in enumerate(opts):
    a = [0, 1, 3][i]; to(f"#b{i}", {"scaleX": 0}, {"scaleX": n / 100}, T3["TAPS"][a][0], .55, "power2.out"); to(f"#n{i}", {"opacity": 0, "x": 20}, {"opacity": 1, "x": 0}, T3["TAPS"][a][0] + .1, .25)
to("#po .op:nth-of-type(1) p", {"color": WHITE, "textShadow": "0px 2px 10px rgba(4,6,15,0.55)"}, {"color": BLK, "textShadow": "0px 2px 10px rgba(4,6,15,0)"}, t["t_tap2"], .15); to("#b0", {"backgroundColor": "#4A63FF"}, {"backgroundColor": AQUA}, t["t_tap2"], .15); to("#po", {"scale": 1}, {"scale": 1.045}, t["t_tap2"] + .02, .08, pre=False); to("#po", {"scale": 1.045}, {"scale": 1}, t["t_tap2"] + .1, .25, pre=False)

# S7: the comment being typed, then the checklist
card("cm", '<i></i><p><u id="cu">Add a comment</u>' + "".join(f'<b id="cl{i}">{c}</b>' for i, c in enumerate("POST")) + '</p><em id="cs">Post</em>', 1010, 860, t["S7"] + .1, W("send") - .06, "gl cm", 160)
to("#cu", {"opacity": .75}, {"opacity": 0}, t["t_post"] - .08, .06); to("#cs", {"scale": 1}, {"scale": 1.18}, t["t_post"] + .42, .08); to("#cs", {"scale": 1.18}, {"scale": 1}, t["t_post"] + .5, .2, pre=False)
for i in range(4): to(f"#cl{i}", {"opacity": 0, "y": 16}, {"opacity": 1, "y": 0}, t["t_post"] - .04 + i * .07, .08)
card("ck", '<h4>Posting checklist</h4>' + "".join(f'<div class="ci"><i id="c{i}"><b id="k{i}">&#10003;</b></i><p>{x}</p></div>' for i, x in enumerate(["Caption in search words", "Highest quality is on", "Poll added"])), 960, 860, W("send") - .1, tlp, "gl ck", 200)
for i in range(3): to(f"#c{i}", {"backgroundColor": "rgba(255,255,255,0.12)", "scale": .8}, {"backgroundColor": AQUA, "scale": 1}, W("posting") + .02 + i * .2, .18, "back.out(3)"); to(f"#k{i}", {"opacity": 0}, {"opacity": 1}, W("posting") + .04 + i * .2, .08); sfx("pop", W("posting") + .04 + i * .2, 3)

# ---------------------------------------------------------------- sound: soft, under the voice
sfx("power", 0, -12); sfx("lever", t["slam"] - .03, 14); sfx("boom", t["slam"], -2); sfx("glass", t["crack"] - .02, 6)
for i in range(3): sfx("pop", t["t_three"] - .04 + .1 * i, 2)
for i in range(7): sfx("key", t["S2"] + .1 + i * .1, -4)
sfx("laser", t["laser"] - .05, 6); sfx("boom", t["t_five"], -4); sfx("shimmer", t["t_five"] + .05, -8)
for f in ("f1", "f2", "f3"): sfx("lever", t[f], 10); sfx("power", t[f] + .06, -9)
for i in range(4): sfx("key", W("new") - .04 + i * .09, 1)
sfx("boom", W("vlog") + .06, -7); sfx("bowl", t["res"] + .2, 6); sfx("shimmer", t["res"], -4); sfx("pop", t["t_media"] + .1, 5); sfx("lever", t["tog"], 6); sfx("ok", t["tog"] + .08, -10); sfx("scan", t["scan"] - .06, -3); sfx("shimmer", t["scan"] + .7, -6)
sfx("pop", t["t_cap3"], 4); sfx("pop", t["t_add"] + .1, 4); sfx("whoosh", t["t_poll"] - .45, -4)
for s, _, _ in T3["TAPS"]: sfx("pop", s, 5)
sfx("ok", t["t_tap2"] + .05, -9); sfx("boom", t["t_weak"] + .46, 0)
for i in range(3): sfx("lever", t["t_quick"] + .02 + i * .14, 3); sfx("whoosh", t["t_so"] - .5 + i * .12, -9)
for i in range(4): sfx("key", t["t_post"] - .04 + i * .07, 12)
sfx("shimmer", t["t_post"] + .2, -8); sfx("ok", W("checklist") + .2, -10); sfx("whoosh", tlp - .45, -6)
for k in range(int(DUR * 12)): st("#grain", {"backgroundPosition": f"{random.Random(k).randint(0, 400)}px {random.Random(k + 99).randint(0, 400)}px"}, k / 12)

F = lambda fam, w, f: f'@font-face {{ font-family: {fam}; font-weight: {w}; src: url("assets/fonts/{f}"); }}'
CSS = "\n".join([F("Inter", w, f"inter-latin-{w}-normal.woff2") for w in (600, 700)] + [F("Mono", 700, "JetBrainsMono-Bold.ttf"), F("Saira", 800, "saira-condensed-latin-800-normal.woff2")]) + f"""
* {{ margin: 0; padding: 0; box-sizing: border-box; }}
html, body {{ width: 1080px; height: 1920px; overflow: hidden; background: {BLK}; }}
#root {{ position: relative; width: 1080px; height: 1920px; overflow: hidden; background: {BLK}; color: {WHITE}; font-family: Inter; }}
canvas {{ position: absolute; left: 0; top: 0; width: 1080px !important; height: 1920px !important; pointer-events: none; }}
#fxa {{ z-index: 10; }} #gl3d {{ z-index: 14; }} #fxb {{ z-index: 21; }}
.hl {{ position: absolute; left: 60px; width: 960px; top: 262px; height: 280px; display: flex; align-items: center; justify-content: center; text-align: center; font: 800 124px/.92 Saira; text-transform: uppercase; letter-spacing: -.012em;
  opacity: 0; z-index: 24; text-shadow: 0 6px 30px rgba(4,6,15,.85), 0 0 50px rgba(35,64,255,.55); }}
.hl span {{ display: inline-block; }} .hl div {{ white-space: nowrap; }} .hl .k {{ color: {AQUA}; }}
#sweep {{ position: absolute; left: 340px; top: -100px; width: 400px; height: 2120px; background: linear-gradient(90deg, rgba(35,64,255,0), rgba(53,240,220,.55) 45%, rgba(243,248,255,.95) 50%, rgba(53,240,220,.55) 55%, rgba(35,64,255,0)); opacity: 0; mix-blend-mode: screen; z-index: 22; }}
.pl {{ position: absolute; width: 1000px; text-align: center; opacity: 0; z-index: 20; }} .pl span {{ display: inline-block; font: 700 30px/60px Mono; letter-spacing: .5px; padding: 0 30px; border-radius: 30px; background: rgba(10,18,80,.82); color: {WHITE}; box-shadow: 0 0 0 2px rgba(120,150,255,.55), 0 14px 40px rgba(4,6,15,.5); }}
.pl.on span {{ background: {AQUA}; color: {BLK}; box-shadow: 0 0 50px rgba(53,240,220,.55); }} .pl.off span {{ background: {HOT}; color: {BLK}; box-shadow: 0 0 50px rgba(255,90,60,.5); }} .pl.bare span {{ background: rgba(4,6,15,.7); box-shadow: 0 0 0 2px {HOT}; }}
.ap {{ position: absolute; opacity: 0; z-index: 18; border-radius: 52px; transform-origin: 50% 50%; transform-perspective: 1300px; }}
.gl {{ background: linear-gradient(150deg, rgba(70,98,255,.62), rgba(14,24,110,.78) 60%, rgba(10,18,80,.86)); box-shadow: 0 0 0 2px rgba(150,175,255,.6), 0 0 90px rgba(35,64,255,.6), 0 40px 90px rgba(4,6,15,.6), inset 0 3px 0 rgba(243,248,255,.55); }}
.ap small {{ display: block; font: 700 28px/34px Mono; letter-spacing: .5px; color: #C9D6FF; }} .ap h4 {{ font: 700 54px/64px Inter; letter-spacing: -.035em; }}
.sb {{ height: 144px; border-radius: 72px; padding: 0 60px; }} .sb p {{ font: 600 58px/140px Inter; letter-spacing: -.03em; white-space: nowrap; }} .sb u, .cc u {{ position: absolute; text-decoration: none; font: 600 58px/140px Inter; letter-spacing: -.03em; color: #C9D6FF; }} .cc u {{ line-height: 90px; }} .sb span, .cc span {{ display: inline-block; }}
.cc {{ padding: 44px 60px 0; height: 236px; }} .cc .ln {{ position: relative; margin-top: 26px; height: 90px; }} .cc b, .cc p {{ position: absolute; left: 0; top: 0; font: 700 66px/90px Inter; letter-spacing: -.035em; white-space: nowrap; }} .cc b {{ color: #FF9A84; }}
.nm {{ display: flex; align-items: center; justify-content: center; gap: 22px; height: 112px; border-radius: 56px; background: {HOT}; color: {BLK}; box-shadow: 0 0 90px rgba(255,90,60,.6); }} .nm i {{ font: 700 78px/100px Inter; }} .nm p {{ font: 700 52px Inter; letter-spacing: -.03em; }}
.po {{ padding: 40px 48px; z-index: 20; background: linear-gradient(150deg, #3049E8, #101C82 60%, #0B1460); }} .po small {{ margin-bottom: 14px; }} .po h4 {{ margin-bottom: 24px; }} .op {{ position: relative; height: 92px; margin-bottom: 18px; border-radius: 26px; overflow: hidden; background: rgba(4,6,15,.42); display: flex; align-items: center; justify-content: space-between; padding: 0 32px; }} .op:last-child {{ margin-bottom: 0; }}
.op i {{ position: absolute; left: 0; top: 0; width: 100%; height: 100%; transform-origin: 0 50%; background: #4A63FF; }} .op p, .op b {{ position: relative; font: 700 40px Inter; letter-spacing: -.02em; text-shadow: 0 2px 10px rgba(4,6,15,.55); }}
.cm {{ height: 170px; border-radius: 85px; display: flex; align-items: center; padding: 0 44px 0 32px; gap: 30px; }} .cm i {{ width: 106px; height: 106px; border-radius: 50%; flex: none; background: linear-gradient(140deg, {AQUA}, {ULT}); }} .cm p {{ position: relative; flex: 1; height: 90px; font: 700 64px/90px Inter; letter-spacing: -.02em; }} .cm b {{ display: inline-block; font-weight: 700; }} .cm u {{ position: absolute; left: 0; top: 0; text-decoration: none; font: 600 46px/90px Inter; letter-spacing: -.03em; color: #C9D6FF; }} .cm em {{ font: 700 44px Inter; color: {AQUA}; }}
.ck {{ padding: 42px 52px 46px; }} .ck h4 {{ margin-bottom: 26px; }} .ci {{ display: flex; align-items: center; gap: 28px; height: 96px; }} .ci i {{ width: 68px; height: 68px; border-radius: 22px; font: 700 46px/68px Inter; text-align: center; flex: none; color: {BLK}; }} .ci b {{ display: block; font-weight: 700; }} .ci p {{ font: 600 46px Inter; letter-spacing: -.03em; }}
#grain {{ position: absolute; inset: -100px; background-image: url("data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' width='300' height='300'><filter id='n'><feTurbulence type='fractalNoise' baseFrequency='.85' numOctaves='2' stitchTiles='stitch'/></filter><rect width='300' height='300' filter='url(%23n)'/></svg>"); opacity: .13; mix-blend-mode: overlay; pointer-events: none; z-index: 30; }}
"""
html = f"""<!doctype html>
<html lang="en" data-resolution="portrait">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=1080, height=1920" />
<title>Three things before you post 9x16</title>
<script src="assets/vendor/gsap.min.js"></script>
<script type="importmap">{{"imports": {{"three": "./assets/vendor/three/three.module.min.js", "three/addons/": "./assets/vendor/three/"}}}}</script>
<style>{CSS}</style>
</head>
<body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{DUR:.2f}" data-fps="30" data-width="1080" data-height="1920">
  <canvas id="fog" width="270" height="480"></canvas>
  <canvas id="fxa" width="1080" height="1920"></canvas>
  <canvas id="gl3d" width="1080" height="1920"></canvas>
  <canvas id="fxb" width="1080" height="1920"></canvas>
  {"".join(OVER)}
  <div id="grain"></div>
</div>
<script>
window.__timelines = window.__timelines || {{}};
const tl = gsap.timeline({{paused: true}});
{chr(10).join(TL)}
tl.set({{}}, {{}}, {DUR:.2f});
{chr(10).join(f'gsap.set("{s}", {{{k}: {json.dumps(v) if isinstance(v, str) else v}}});' for (s, k), (tt, kind, v) in sorted(EARLY.items()) if kind == "from")}
window.__timelines["main"] = tl;
window.__T = {json.dumps(T3)};
window.__V = {(P / "plan/voice.json").read_text()};
window.__G = {(P / "plan/glyphs.json").read_text()};
</script>
<script type="module" src="build/three_layer.js"></script>
</body>
</html>
"""
(P / "index.html").write_text(html); (P / "plan/sfx_events.json").write_text(json.dumps(sorted(SFX, key=lambda e: e["t"]), indent=0))
print(f"{len(TL)} entries, {len(SFX)} sfx, DUR {DUR}", T3)
