"""The Option School reels: writes index.html for both projects (this one, and ../optionschool-shrink-the-loss-9x16).

python build/generate.py

The picture is the Blender plate (blender/tos.py). Drawn over it: his name, word-by-word captions in his own words, the
labels pinned to the 3D points, the "educational only" line on every frame, the 2D warning scene (reel 1) and the end card.
Captions follow edit/reel<n>.json (word times). Only light grammar is added for reading ("the", "a").
"""
import json
import os

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OTHER = os.path.join(os.path.dirname(HERE), "optionschool-shrink-the-loss-9x16")
FPS = 30

# caption phrases: words separated by spaces, "/" = new line, *word* = yellow box, word|n = covers n spoken words,
# +word = added for reading (no spoken word). ~ joins words shown as one.
CAPS = {
    1: ["+Nifty~fell almost|6 / *500|1 points|1*", "But are we / *worried?*", "We are *not* / worried.",
        "Now, biggest / thing is", "my risk is very, / very *defined.*", "Only *₹2,000*|2", "whatever happens / to the market.",
        "Because we do not / know at the start / of the month", "whether the market / will go *up*", "or whether the market / will go *down.*",
        "I do not want any kind / of *unlimited loss.*", "There are *three / zones* in this / payoff diagram.", "The lower zone, / the *red* area here:",
        "I can lose maximum / *₹2,138.*", "There is a middle / area in which", "I can make / maximum *₹17,000.*|3", "And there is an / upper area",
        "in which again I can / lose maximum / *₹2,000.*|2", "You can definitely do / +a lot of / *wrong things*", "also, to / *attract losses.*", "So we should be / very *careful.*",
        "But before committing / any money", "in any of the / strategies,", "please do / +a lot of / *back testing,*", "+a lot of / *paper trading.*"],
    2: ["My max|2 loss|4 was|2 / around *₹83,000.*|2", "So our first aim is", "I am *not* going to / bear this kind of / a loss,", "*not at all.*",
        "Again, there are / *three zones* / in this trade.", "Two *red areas.*", "On +the left-hand|2 / side, which means", "in case +the market / falls below *22,261,*|2",
        "there can be a / *loss.*", "In case +the market / goes above *23,039,*", "there can again / be a *loss.*", "And if +the market / stays within",
        "*22,261*|2 and / *23,039,*", "which is this / green zone, / green triangle,", "in that case there / will be a profit.",
        "Whenever +the market / has gone *down,*", "it makes a lot of / sense to reduce the", "*upside loss,*", "because that will be / much *cheaper* / to do that.",
        "So, definitely, / downside loss has", "slightly *increased.*", "But whenever / +the market goes *up,*", "we will do the same / thing on the *put side.*",
        "Now the max loss is / *₹46,000.*|3", "Do not *overdo*|2 the / adjustment part.", "If I know / the adjustment,", "that doesn't mean I / need to keep on doing",
        "*unnecessary* / adjustments."],
}
NOTE = {1: "Past example, 1 lot. Graph not to scale.", 2: "Past example, October 2026: 8 lots, about ₹8.6 lakh margin."}
VO = {1: 49.31, 2: 54.96}
END = {1: 49.60, 2: 55.00}
DUR = {1: 52.4, 2: 57.8}
FL = {1: [(1.66, .1), (7.80, .35), (9.45, .2), (10.02, .2), (19.72, .16), (37.94, .14), (39.62, .14)], 2: [(.27, .45), (45.30, .3)]}
TURNS = [47.45, 48.2, 49.15, 50.6, 51.35, 52.25, 52.9]


def lab(k, a, b, c, h, w, dx=0, dy=0, ax=.5, sw=None):
    d = dict(k=k, a=a, b=b, c=c, h=h, w=w, dx=dx, dy=dy, ax=ax)
    if sw:
        d["sw"] = sw
    return d


LABELS = {
    1: [lab("drop", 2.70, 4.88, "w", "About 500 points", 270, 56, -248, 1),
        lab("slab", 8.72, 11.24, "y", "About ₹2,000, for 1 lot", 380, 0, 4),
        lab("start", 13.95, 17.24, "w", "Start of the month", 300, 0, -76),
        lab("up", 15.40, 17.24, "g", "Up?", 96, -20, 78, 1), lab("dn", 16.66, 17.25, "r", "Down?", 124, -50, 0, 1),
        lab("price", 18.55, 19.66, "r", "No limit", 160, 50, -30, 0),
        lab("left", 23.55, 27.38, "r", "<small>Lower zone</small>Max loss ₹2,138", 300, -20, 62),
        lab("mid", 28.95, 31.88, "g", "<small>Middle zone</small>Max profit ₹17,000", 330, 70, 0, 0),
        lab("right", 33.10, 36.02, "r", "<small>Upper zone</small>Max loss ₹2,000", 300, 30, 66)],
    2: [lab("left", 12.45, 16.88, "r", "<small>Lower red zone</small>Max loss ₹83,720", 310, -10, 62),
        lab("bl", 14.62, 16.88, "w", "22,261", 122, 0, -62), lab("right", 17.50, 21.18, "r", "<small>Upper red zone</small>Max loss ₹83,720", 310, 60, 62),
        lab("br", 18.55, 21.18, "w", "23,039", 122, 0, -62), lab("bl", 22.35, 29.70, "w", "22,261", 122, -30, -62), lab("br", 23.60, 29.70, "w", "23,039", 122, 30, -62),
        lab("right", 34.10, 39.08, "k", "<small>Upside max loss</small><span class='old'>₹83,720</span> <span class='new'>about ₹38,000</span>", 440, 90, 74, .5, 35.75),
        lab("left", 39.30, 41.68, "k", "<small>Downside max loss</small><span class='old'>₹83,720</span> <span class='new'>₹90,792</span>", 370, 0, 64, .5, 41.0),
        lab("ghost", 45.50, 47.02, "o", "At the start: ₹83,000", 330, 0, -78),
        lab("small", 45.95, 47.02, "w", "Includes losses already booked", 460, 0, 250)],
}

CSS = """
@font-face { font-family: "TOS C"; font-weight: 800; src: url("assets/fonts/tos-condensed-800.woff2") format("woff2"); }
@font-face { font-family: "TOS B"; font-weight: 600; src: url("assets/fonts/tos-600.woff2") format("woff2"); }
@font-face { font-family: "TOS B"; font-weight: 500; src: url("assets/fonts/tos-500.woff2") format("woff2"); }
* { margin: 0; padding: 0; box-sizing: border-box; }
html, body { width: 1080px; height: 1920px; overflow: hidden; background: #03060F; }
#root { position: relative; width: 1080px; height: 1920px; overflow: hidden; background: #03060F; color: #F4F7FB; }
.clip { position: absolute; inset: 0; }
video.clip { width: 1080px; height: 1920px; object-fit: cover; }
#shade { position: absolute; inset: 0; background: linear-gradient(180deg, rgba(2,5,14,.86) 0, rgba(2,5,14,.8) 300px, rgba(2,5,14,.45) 540px, rgba(2,5,14,0) 740px), linear-gradient(0deg, rgba(2,5,14,.55) 0, rgba(2,5,14,0) 560px); }
#brand { position: absolute; left: 64px; top: 262px; font: 600 29px/1 "TOS B"; letter-spacing: 1px; color: #FFCF1F; }
.cap { position: absolute; left: 60px; right: 60px; top: 328px; text-align: center; font: 800 104px/112px "TOS C"; color: #F4F7FB; text-shadow: 0 4px 26px rgba(0,0,0,.85); }
.cap .ln { display: block; white-space: nowrap; }
.cap .ln > span { display: inline-block; padding: 0 10px; transform-origin: 50% 80%; }
.cap .k { color: #07101F; background: #FFCF1F; text-shadow: none; line-height: 100px; padding: 0 18px 4px; margin: 0 8px; border-radius: 10px; }
.lb { position: absolute; left: 0; top: 0; padding: 11px 16px 13px; border-radius: 10px; font: 600 31px/1.15 "TOS B"; text-align: center; white-space: nowrap; transform-origin: 50% 50%; box-shadow: 0 8px 30px rgba(0,0,0,.45); }
.lb small { display: block; font: 600 28px/1.2 "TOS B"; opacity: .88; }
.lb.r { background: #FF4A4F; color: #1C0204; } .lb.g { background: #38D978; color: #03180B; } .lb.y { background: #FFCF1F; color: #1B1400; }
.lb.w { background: #EAF1F9; color: #07101F; } .lb.o { background: rgba(9,14,28,.86); color: #FF9A9D; border: 2px dashed #FF6A6E; }
.lb.k { background: rgba(9,14,28,.92); color: #F4F7FB; border: 2px solid #FF4A4F; font-size: 35px; }
.lb .old.cut { color: #9AA6B6; text-decoration: line-through; text-decoration-color: #FF4A4F; text-decoration-thickness: 4px; } .lb .new { display: none; color: #FFCF1F; margin-left: 10px; }
#dis { position: absolute; left: 60px; right: 60px; top: 1428px; text-align: center; font: 500 28px/38px "TOS B"; color: #D3DCE7; text-shadow: 0 2px 12px rgba(0,0,0,.95), 0 0 4px rgba(0,0,0,.8); }
#dis > div { display: inline-block; padding: 7px 20px 9px; border-radius: 12px; background: rgba(4,8,20,.66); }
#dis b { font-weight: 600; color: #F4F7FB; }
#flash { position: absolute; inset: 0; background: #FFF1EE; opacity: 0; }
#cntb { position: absolute; left: 340px; width: 400px; top: 590px; padding: 12px 0 14px; text-align: center; border-radius: 10px; background: rgba(9,14,28,.9); border: 2px solid #FF4A4F; font: 600 34px/1.1 "TOS B"; }
#cntb span { color: #FFCF1F; font: 800 44px/1 "TOS C"; margin-left: 8px; }
#warn { position: absolute; inset: 0; background: radial-gradient(900px 900px at 540px 1040px, #4A0710 0, #22040C 46%, #09040D 100%); overflow: hidden; }
#warn svg { position: absolute; left: 0; top: 0; }
#endc { position: absolute; inset: 0; background: radial-gradient(1000px 1000px at 540px 860px, #0B2A52 0, #071430 45%, #03060F 100%); }
#endc .card { position: absolute; left: 230px; top: 560px; width: 620px; height: 470px; border-radius: 40px; background: #FFFFFF; overflow: hidden; box-shadow: 0 30px 90px rgba(0,0,0,.5); }
#endc .card img { position: absolute; left: 20px; top: -62px; width: 580px; height: 580px; }
#endc .t1 { position: absolute; left: 60px; right: 60px; top: 1094px; text-align: center; font: 800 96px/1 "TOS C"; }
#endc .t2 { position: absolute; left: 60px; right: 60px; top: 1206px; text-align: center; font: 600 34px/1.2 "TOS B"; color: #FFCF1F; }
"""


def parse(ph):
    """-> lines of (text, highlighted, spoken words covered)"""
    lines, key = [[]], False
    for tok in ph.split(" "):
        if tok == "/":
            lines.append([])
            continue
        if tok.startswith("*"):
            key, tok = True, tok[1:]
        n = 1
        end = False
        if "*|" in tok:
            tok, n = tok.split("*|")
            end = True
        elif tok.endswith("*"):
            tok, end = tok[:-1], True
        if "|" in tok:
            tok, n = tok.split("|")
        if tok.startswith("+"):
            tok, n = tok[1:], 0
        lines[-1].append((tok.replace("~", " "), key, int(n)))
        key = key and not end
    return lines


def captions(r, A, hide):
    W = [w for s in json.load(open(os.path.join(HERE, "edit", f"reel{r}.json"))) for w in s["w"]]
    i, out, ph = 0, [], []
    for p in CAPS[r]:
        ln = parse(p)
        n = sum(t[2] for q in ln for t in q)
        ph.append((ln, W[i][0], i))
        i += n
    if i != len(W):
        raise SystemExit(f"reel {r}: captions cover {i} of {len(W)} spoken words; at {W[min(i, len(W) - 1)]}")
    for c, (ln, t0, wi) in enumerate(ph):
        t1 = ph[c + 1][1] - .05 if c + 1 < len(ph) else END[r] - .12
        gap = {1: [(36.04, 35.98)], 2: []}[r]
        for _, g in gap:
            if t0 < g < t1 and t1 - g < .3:
                t1 = g
        cid, h, k = f"c{r}_{c}", [], 0
        for q in ln:
            sp = []
            groups = []
            for tx, key, n in q:                                   # neighbouring highlighted words share one box
                tw = W[min(wi, len(W) - 1)][0]
                if key and groups and groups[-1][1]:
                    groups[-1][0] += " " + tx
                else:
                    groups.append([tx, key, tw])
                wi += n
            for tx, key, tw in groups:
                k += 1
                sp.append(f'<span id="{cid}_{k}"{" class=k" if key else ""}>{tx}</span>')
                s = 0.0 if c == 0 else max(t0 - .04, tw - .04)
                if c == 0:
                    continue
                A.append(f'tl.fromTo("#{cid}_{k}",{{opacity:0,y:{22 if not key else 0},scale:{1.0 if not key else 1.28}}},{{opacity:1,y:0,scale:1,duration:{.13 if not key else .2},ease:"{"power3.out" if not key else "back.out(2)"}"}},{s:.3f});')
                hide.append(f"#{cid}_{k}")
            h.append(f'<span class="ln">{"".join(sp)}</span>')
        A.append(f'tl.set("#{cid}",{{opacity:0}},{t1:.3f});')
        out.append(f'<div class="cap" id="{cid}">{"".join(h)}</div>')
    return "".join(out)


def warn(A, hide):
    """Reel 1, 36.04-42.52: wrong moves, drawn as a falling account line that gets crossed out, then a caution sign."""
    P = [(110, 800), (215, 770), (300, 860), (395, 835), (480, 985), (570, 950), (665, 1130), (755, 1100), (850, 1270), (970, 1330)]
    X = [(2, 36.55), (4, 37.10), (6, 37.94), (8, 38.70)]
    seg, tot = [], 0
    for p, q in zip(P, P[1:]):
        tot += ((p[0] - q[0]) ** 2 + (p[1] - q[1]) ** 2) ** .5
    d = "M" + " L".join(f"{x} {y}" for x, y in P)
    g = "".join(f'<path d="M0 {y}H1080" stroke="#FF5A60" stroke-opacity=".13" stroke-width="2"/>' for y in range(740, 1420, 85))
    g += "".join(f'<path d="M{x} 720V1410" stroke="#FF5A60" stroke-opacity=".09" stroke-width="2"/>' for x in range(60, 1080, 120))
    h = f'<svg id="w_ch" width="1080" height="1920" viewBox="0 0 1080 1920">{g}<path id="w_fill" d="{d} L970 1410 L110 1410 Z" fill="#FF3B42" fill-opacity=".10"/>'
    h += f'<path id="w_ln" d="{d}" fill="none" stroke="#FF4A4F" stroke-width="13" stroke-linejoin="round" stroke-linecap="round" stroke-dasharray="{tot:.0f}" stroke-dashoffset="{tot:.0f}" style="filter:drop-shadow(0 0 16px rgba(255,70,76,.8))"/>'
    A.append(f'tl.fromTo("#w_ln",{{strokeDashoffset:{tot:.0f}}},{{strokeDashoffset:0,duration:3.3,ease:"power1.inOut"}},36.08);')
    A.append('tl.fromTo("#w_fill",{opacity:0},{opacity:1,duration:2.4},36.8);')
    hide.append("#w_fill")
    for i, t in X:
        x, y = P[i]
        h += f'<g transform="translate({x} {y})"><g id="wx{i}"><circle r="52" fill="#1A0206" stroke="#FF4A4F" stroke-width="5"/><path d="M-21 -21L21 21M21 -21L-21 21" stroke="#FFF" stroke-width="13" stroke-linecap="round"/></g></g>'
        A.append(f'tl.fromTo("#wx{i}",{{opacity:0,scale:2.1,transformOrigin:"50% 50%"}},{{opacity:1,scale:1,duration:.2,ease:"power4.out"}},{t:.2f});')
        hide.append(f"#wx{i}")
    h += "</svg>"
    h += ('<svg id="w_sg" width="1080" height="1920" viewBox="0 0 1080 1920"><path d="M540 770 L850 1290 Q870 1330 826 1330 L254 1330 Q210 1330 230 1290 Z" fill="#FFCF1F" stroke="#FFCF1F" stroke-width="44" stroke-linejoin="round"/>'
          '<path d="M540 800 L822 1296 L258 1296 Z" fill="none" stroke="#07101F" stroke-width="14" stroke-linejoin="round"/>'
          '<path d="M540 960V1130" stroke="#07101F" stroke-width="52" stroke-linecap="round"/><circle cx="540" cy="1222" r="31" fill="#07101F"/></svg>')
    A.append('tl.fromTo("#w_ch",{x:0},{x:0,duration:.01},36.04);')
    for i, t in X:
        A.append(f'tl.fromTo("#w_ch",{{x:{14 if i % 4 else -14}}},{{x:0,duration:.35,ease:"elastic.out(1.2,.3)"}},{t:.2f});')
    A.append('tl.to("#w_ch",{opacity:.14,duration:.35},40.85);')
    A.append('tl.fromTo("#w_sg",{opacity:0,scale:.3,transformOrigin:"540px 1080px"},{opacity:1,scale:1,duration:.42,ease:"back.out(1.7)"},40.98);')
    A.append('tl.fromTo("#w_sg",{rotation:0},{rotation:3,duration:.09,yoyo:true,repeat:5,ease:"sine.inOut",transformOrigin:"540px 1080px"},42.02);')
    hide.append("#w_sg")
    A.append('tl.fromTo("#warn",{scale:1.0,transformOrigin:"540px 1040px"},{scale:1.05,duration:6.48,ease:"none"},36.04);')
    return f'<div id="warnclip" class="clip" data-start="36.04" data-duration="6.48" data-track-index="2"><div id="warn">{h}</div></div>'


def build(r, root):
    A, hide = [], []
    d, e = DUR[r], END[r]
    caps = captions(r, A, hide)
    if r == 1:
        vids = ('<video id="pa" class="clip" src="plates/plate_a.mp4" data-start="0" data-duration="36.04" data-track-index="0" muted playsinline></video>'
                '<video id="pb" class="clip" src="plates/plate_b.mp4" data-start="42.52" data-duration="7.05" data-track-index="0" muted playsinline></video>') + warn(A, hide)
    else:
        vids = '<video id="pa" class="clip" src="plates/plate_a.mp4" data-start="0" data-duration="54.98" data-track-index="0" muted playsinline></video>'
    for t, o in FL[r]:
        A.append(f'tl.fromTo("#flash",{{opacity:{o}}},{{opacity:0,duration:.28,ease:"power2.out"}},{t:.2f});')
    cnt = ""
    if r == 2:
        cnt = '<div id="cntb">Adjustments:<span id="cnt">0</span></div>'
        A.append('tl.fromTo("#cntb",{opacity:0,y:20},{opacity:1,y:0,duration:.25,ease:"power3.out"},47.35);')
        A.append('tl.to("#cntb",{opacity:0,duration:.2},53.75);')
        hide.append("#cntb")
    A.append(f'tl.to("#labels,#shade",{{opacity:0,duration:.1}},{e - .05:.2f});')
    endc = ('<div id="endc"><div class="card"><img src="assets/img/tos_logo.jpg" alt="The Option School"/></div>'
            '<div class="t1">Full video on the channel</div><div class="t2">youtube.com/@theoptionschoolofficial</div></div>')
    A.append(f'tl.fromTo("#endc",{{opacity:0}},{{opacity:1,duration:.22}},{e - .06:.2f});')
    A.append(f'tl.fromTo("#endc .card",{{scale:.82,opacity:0}},{{scale:1,opacity:1,duration:.42,ease:"back.out(1.5)"}},{e:.2f});')
    A.append(f'tl.fromTo("#endc .t1",{{y:36,opacity:0}},{{y:0,opacity:1,duration:.32,ease:"power3.out"}},{e + .22:.2f});')
    A.append(f'tl.fromTo("#endc .t2",{{y:26,opacity:0}},{{y:0,opacity:1,duration:.32,ease:"power3.out"}},{e + .36:.2f});')
    A.append(f'tl.set("#note",{{display:"none"}},{e:.2f});')
    A.append(f'tl.to("#brand",{{opacity:0,duration:.15}},{e - .05:.2f});')
    hide += ["#endc", "#endc .card", "#endc .t1", "#endc .t2", "#flash"]
    A.insert(0, "gsap.set(" + json.dumps(list(dict.fromkeys(hide))) + ",{opacity:0});")
    tr = json.load(open(os.path.join(HERE, "build", f"tracks_r{r}.json")))
    use = {}
    for l in LABELS[r]:
        for f in range(int(l["a"] * FPS) - 1, int(l["b"] * FPS) + 2):
            v = tr["frames"].get(str(f), {}).get(l["k"])
            if v:
                use.setdefault(f, {})[l["k"]] = [round(v[0]), round(v[1])] if False else v
    script = "\n".join("      " + x for x in A)
    html = f"""<!doctype html>
<html lang="en" data-resolution="portrait">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=1080, height=1920" />
    <title>The Option School reel {r}, 9x16</title>
    <script src="assets/vendor/gsap.min.js"></script>
    <style>{CSS}</style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{d}" data-fps="{FPS}" data-width="1080" data-height="1920">
      {vids}
      <div id="fx" class="clip" data-start="0" data-duration="{d}" data-track-index="3" data-layout-allow-overflow><div id="shade"></div><div id="labels"></div>{cnt}</div>
      <div id="caps" class="clip" data-start="0" data-duration="{d}" data-track-index="4"><div id="brand">THE OPTION SCHOOL</div>{caps}<div id="flash"></div></div>
      <div id="outro" class="clip" data-start="0" data-duration="{d}" data-track-index="5">{endc}</div>
      <div id="legal" class="clip" data-start="0" data-duration="{d}" data-track-index="6"><div id="dis"><div><b>Educational only. Not investment advice.</b><br/><span id="note">{NOTE[r]}</span></div></div></div>
      <audio id="mix" src="assets/audio/mix.m4a" data-start="0" data-duration="{d}" data-track-index="10" data-volume="1"></audio>
    </div>
    <script>
      window.TR = {json.dumps({"fps": FPS, "frames": use}, separators=(",", ":"))};
      window.LB = {json.dumps(LABELS[r], ensure_ascii=False)};
      window.TURNS = {json.dumps(TURNS)};
      window.__timelines = window.__timelines || {{}};
      const tl = gsap.timeline({{ paused: true, defaults: {{ immediateRender: false }} }});
{script}
      tl.set({{}}, {{}}, {d});
      window.__timelines["main"] = tl;
    </script>
    <script src="assets/js/labels.js"></script>
  </body>
</html>
"""
    open(os.path.join(root, "index.html"), "w", encoding="utf-8").write(html)
    print(f"reel {r}: {len(html) // 1024} KB, {d} s, {len(CAPS[r])} captions")


build(1, HERE)
build(2, OTHER)
