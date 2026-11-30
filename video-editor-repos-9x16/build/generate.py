"""NXTLVLSOCIAL.AI "5 GitHub repos that turn Claude Code into a video editor" (9:16, ~48 s): writes index.html,
plan/sfx_events.json, plan/edit.json.

Recreated from a reference reel (refs/ref_76772.mp4: paper background, big top captions with a framed accent word, a 1-5
step tracker, GitHub repo cards, mini UIs, a pixel mascot, dark intro and outro) in NXTLVLSOCIAL.AI colours, with our own
motion, an original pixel mascot (not the reference's, which resembles Claude Code's own), our voice and sound. No audio
or footage from the reference. Facts checked against each README on 2026-11-30 (caption.md): today's star counts, not the
reference's older ones. All DOM + GSAP on one paused timeline; 3D comes from CSS perspective on the stage.
python3 build/generate.py
"""
import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
W = []
for w in json.load(open(os.path.join(ROOT, "plan", "words.json"))):
    if W and w["w"][:1] in ".,-" and W[-1]["line"] == w["line"]:
        W[-1]["w"] += w["w"]; W[-1]["t1"] = w["t1"]
    else:
        W.append(dict(w))
JS, SFX, HTML = [], [], []
INK, VIOLET, ORCHID, LAV, PAPER, NIGHT, GOLD, GREEN, RED = "#140a2e", "#6516c7", "#a75bfc", "#b687f9", "#f4f2f8", "#0b0716", "#ffc23d", "#22b35e", "#e5484d"


def js(s):
    JS.append(s)


def sfx(kind, t):
    SFX.append({"type": kind, "t": round(max(0, t), 3)})


def ft(sel, t, d, frm, to_, ease="power3.out"):
    js(f'tl.fromTo("{sel}", {frm}, {{...{to_}, duration: {d}, ease: "{ease}", immediateRender: false}}, {max(0, t):.3f});')


def to(sel, t, d, props, ease="power2.out"):
    js(f'tl.to("{sel}", {{...{props}, duration: {d}, ease: "{ease}"}}, {max(0, t):.3f});')


def st(sel, t, props):
    js(f'tl.set("{sel}", {props}, {max(0, t):.3f});')


def key(w):
    return re.sub(r"[^a-z0-9]", "", w.lower())


def wt(words, n=0, after=0.0):
    words = words if isinstance(words, (list, tuple)) else [words]
    hits = [w for w in W if w["t0"] >= after and any(key(w["w"]).startswith(x) for x in words)]
    if not hits:
        raise SystemExit(f"none of {words} after {after}")
    return hits[min(n, len(hits) - 1)]["t0"]


END = max(w["t1"] for w in W)
DUR = round(END + 1.5, 2)
T = {}
T["b1"] = wt("one", after=6); T["b2"] = wt("two"); T["b3"] = wt("three"); T["b4"] = wt("four"); T["b5"] = wt("and", after=wt("five", after=T["b4"]) - 1)
T["b6"] = wt("send"); T["b7"] = wt("comment")
T["editor"] = wt("editor"); T["s93"] = wt(["93", "ninety"]); T["slash"] = wt("animate", after=T["b1"] + .3); T["code"] = wt("code", after=T["b1"])
T["styles"] = wt("styles"); T["ref"] = wt("reference"); T["rebuilds"] = wt("rebuilds"); T["brand"] = wt("brand")
T["transcript"] = wt("transcript"); T["ums"] = wt("ums"); T["nofoot"] = wt("no", after=T["b4"]); T["topic"] = wt("topic")
T["script"] = wt("script", after=T["b4"]); T["visuals"] = wt("visuals"); T["voices"] = wt("voices"); T["edits"] = wt("edits", after=T["b4"])
T["paste"] = wt("paste"); T["launch"] = wt("launch"); T["hand"] = wt("hand"); T["kw"] = wt("edit", after=T["b7"])
B = [T["b1"], T["b2"], T["b3"], T["b4"], T["b5"], T["b6"]]

# ------------------------------------------------------------------ backgrounds: dark intro -> iris wipe to paper -> dark CTA
ft("#bgLight", T["b1"] - .35, .7, "{clipPath: 'circle(0% at 50% 52%)'}", "{clipPath: 'circle(140% at 50% 52%)'}", "power3.inOut")
ft("#bgDark2", T["b7"] - .3, .6, "{clipPath: 'circle(0% at 50% 52%)'}", "{clipPath: 'circle(140% at 50% 52%)'}", "power3.inOut")
sfx("whoosh_big", T["b1"] - .35); sfx("whoosh_big", T["b7"] - .3)
js(f'tl.call(() => document.getElementById("root").classList.add("light"), null, {T["b1"]:.3f}); tl.call(() => document.getElementById("root").classList.remove("light"), null, {T["b1"] - .01:.3f});')
js(f'tl.call(() => document.getElementById("root").classList.remove("light"), null, {T["b7"]:.3f}); tl.call(() => document.getElementById("root").classList.add("light"), null, {T["b7"] - .01:.3f});')

# ------------------------------------------------------------------ the mascot: an original pixel character (violet body, star antenna)
PIX = [".......y........", "......yyy.......", ".......y........", ".......v........", "....vvvvvvvv....", "...vllvvvvvvv...",
       "..vlvvvvvvvvvv..", "..vvvvvvvvvvvv..", "..vvvvvvvvvvvv..", "..vvvvvvvvvvvv..", "..vvvvvvvvvvvv..", "...vvvvvvvvvv...", "....vv....vv...."]
COL = {"v": VIOLET, "l": ORCHID, "y": GOLD}
cells = "".join(f'<rect x="{x}" y="{y}" width="1.02" height="1.02" fill="{COL[c]}"/>' for y, row in enumerate(PIX) for x, c in enumerate(row) if c in COL)
eyes_open = '<g class="eo"><rect x="4" y="7" width="2" height="2" fill="#fff"/><rect x="5" y="8" width="1" height="1" fill="#140a2e"/><rect x="10" y="7" width="2" height="2" fill="#fff"/><rect x="11" y="8" width="1" height="1" fill="#140a2e"/></g>'
eyes_happy = '<g class="eh" opacity="0"><rect x="4" y="8" width="1" height="1" fill="#fff"/><rect x="5" y="7" width="1" height="1" fill="#fff"/><rect x="6" y="8" width="1" height="1" fill="#fff"/><rect x="10" y="8" width="1" height="1" fill="#fff"/><rect x="11" y="7" width="1" height="1" fill="#fff"/><rect x="12" y="8" width="1" height="1" fill="#fff"/></g>'
eyes_wow = '<g class="ew" opacity="0"><rect x="4" y="6" width="3" height="3" fill="#fff"/><rect x="5" y="7" width="1" height="1" fill="#140a2e"/><rect x="9" y="6" width="3" height="3" fill="#fff"/><rect x="10" y="7" width="1" height="1" fill="#140a2e"/></g>'
mouth = '<rect class="mo" x="7" y="10" width="2" height="1" fill="#140a2e"/>'
arm = '<g class="arm"><rect x="14" y="8" width="2" height="1" fill="#6516c7"/><rect x="15" y="6" width="1" height="2" fill="#6516c7"/></g>'
MASCOT = f'<div id="mascot"><svg viewBox="0 0 16 13" shape-rendering="crispEdges">{cells}{eyes_open}{eyes_happy}{eyes_wow}{mouth}{arm}</svg></div>'
HTML.append(MASCOT)
# where it stands per scene (left/top in px of a 160x130 sprite), its mood, a hop on each beat
SPOTS = [(0.0, 460, 1330, "open"), (T["s93"] - .1, 460, 1330, "wow"), (T["b1"], 850, 1130, "open"), (T["code"], 850, 1300, "happy"), (T["b2"], 70, 1310, "open"),
         (T["brand"], 70, 1310, "happy"), (T["b3"], 850, 1310, "open"), (T["ums"], 850, 1310, "wow"), (T["b4"], 870, 1300, "open"), (T["edits"], 870, 1380, "happy"),
         (T["b5"], 850, 1130, "wow"), (T["launch"], 850, 1330, "happy"), (T["b6"], 460, 1330, "open"), (T["b7"], 860, 1250, "happy")]
st("#mascot", 0, f'{{x: {SPOTS[0][1]}, y: {SPOTS[0][2]}}}')
for i, (t0, x, y, mood) in enumerate(SPOTS):
    if i:
        ft("#mascot", t0, .5, "{}", f"{{x: {x}, y: {y}}}", "back.out(1.6)")
        ft("#mascot svg", t0, .45, "{y: 0}", "{y: -38, yoyo: true, repeat: 1}", "power2.out")
    for m in ("eo", "eh", "ew"):
        st(f"#mascot .{m}", t0, f'{{opacity: {1 if m == {"open": "eo", "happy": "eh", "wow": "ew"}[mood] else 0}}}')
js(f'tl.to("#mascot .arm", {{rotation: -35, svgOrigin: "14 8", duration: .18, yoyo: true, repeat: {int(DUR / .36)}, ease: "sine.inOut"}}, 0);')
for k in range(int(DUR / 3.1)):                     # blinks
    at = 1.6 + k * 3.1
    st("#mascot .eo", at, "{scaleY: .15, svgOrigin: '8 8'}"); st("#mascot .eo", at + .12, "{scaleY: 1}")

# ------------------------------------------------------------------ intro: repo badges orbit, the star counter, a mini editor
BADGES = ["animate", "openmotion", "video-use", "OpenMontage", "hyperframes"]
HTML.append('<div id="intro">' + "".join(f'<div class="badge" id="bd{i}"><b>#{i + 1}</b>{n}</div>' for i, n in enumerate(BADGES))
            + '<div id="editor"><div class="ed-top"><i></i><i></i><i></i><span>Claude Code</span><em>video editor</em></div><div class="ed-view"><div class="ed-frame"></div><div class="ed-side"><s></s><s></s><s></s></div></div>'
            + '<div class="ed-tl">' + "".join(f'<div class="trk"><u style="left:{a}%;width:{b}%"></u><u style="left:{a + b + 3}%;width:{c}%"></u></div>' for a, b, c in ((2, 30, 40), (10, 25, 35), (0, 60, 30)))
            + '<div class="wave">' + "".join(f'<i style="height:{12 + (k * 37 % 60)}%"></i>' for k in range(48)) + '</div><div class="ph"></div></div></div>'
            + f'<div id="star93"><svg viewBox="0 0 24 24"><path d="M12 2l3 6.6 7.2.8-5.4 4.9 1.5 7.1L12 17.8 5.7 21.4l1.5-7.1L1.8 9.4 9 8.6z" fill="{GOLD}"/></svg><b id="n93">0</b></div>'
            + "".join(f'<i class="spark" id="sp{i}"></i>' for i in range(18)) + '</div>')
for i in range(5):
    ang = i * 72
    st(f"#bd{i}", 0, "{opacity: 1}")   # on screen from frame 1
    sfx("pop", .15 + i * .08)
js("""const ORB = {a: 0}; tl.to(ORB, {a: 1, duration: %.2f, ease: "none", onUpdate: () => { for (let i = 0; i < 5; i++) { const a = (i / 5 + ORB.a * .35) * Math.PI * 2;
  const el = document.getElementById("bd" + i); const sc = .8 + .2 * Math.sin(a); el.style.transform = "translate(" + (540 + Math.cos(a) * 330 - 110) + "px," + (1000 + Math.sin(a) * 150 - 30) + "px) scale(" + sc + ")"; el.style.zIndex = Math.sin(a) > 0 ? 6 : 2; } }}, 0);""" % (T["b1"]))
ft("#editor", 0, .8, "{opacity: .6, rotationX: 55, y: 80, scale: .9}", "{opacity: 1, rotationX: 18, y: 0, scale: 1}", "power3.out")   # frame 1 already shows the editor
js(f'tl.fromTo("#editor .ph", {{x: 0}}, {{x: 720, duration: {T["b1"]:.2f}, ease: "none", immediateRender: false}}, 0);')
sfx("whoosh", 0.0)
ft("#star93", T["s93"] - .25, .5, "{opacity: 0, scale: .4}", "{opacity: 1, scale: 1}", "back.out(2.2)")
js(f'const N93 = {{v: 0}}; tl.to(N93, {{v: 93000, duration: 1.0, ease: "power2.out", onUpdate: () => {{ document.getElementById("n93").textContent = Math.round(N93.v).toLocaleString("en-US"); }}}}, {T["s93"]:.3f});')
for i in range(18):
    a = i / 18 * 6.283
    ft(f"#sp{i}", T["s93"] + .5, .9, "{opacity: 1, x: 0, y: 0, scale: 1}", f"{{opacity: 0, x: {round(300 * __import__('math').cos(a))}, y: {round(220 * __import__('math').sin(a))}, scale: .3}}", "power2.out")
sfx("shimmer", T["s93"]); sfx("upgrade", T["s93"] + .9)
to("#intro", T["b1"] - .35, .35, "{opacity: 0, scale: .92}", "power2.in")

# ------------------------------------------------------------------ step tracker
NAMES = ["Animate", "OpenMotion", "video-use", "OpenMontage", "HyperFrames"]
HTML.append('<div id="steps">' + "".join(f'<div class="stp" id="stp{i}"><span class="n">{i + 1}</span><span class="nm">{n}</span><svg class="ck" viewBox="0 0 24 24"><path d="M5 12.5l4.5 4.5L19 7.5"/></svg></div>' for i, n in enumerate(NAMES)) + '</div>')
ft("#steps", T["b1"] - .05, .5, "{opacity: 0, y: -20}", "{opacity: 1, y: 0}", "back.out(1.6)")
for i in range(5):
    js(f'tl.call(() => {{ const e = document.getElementById("stp{i}"); e.classList.add("on"); e.classList.remove("done"); }}, null, {B[i]:.3f});')
    js(f'tl.call(() => {{ const e = document.getElementById("stp{i}"); e.classList.remove("on"); }}, null, {B[i] - .01:.3f});')
    js(f'tl.call(() => {{ const e = document.getElementById("stp{i}"); e.classList.remove("on"); e.classList.add("done"); }}, null, {B[i + 1]:.3f});')
    js(f'tl.call(() => {{ const e = document.getElementById("stp{i}"); e.classList.add("on"); e.classList.remove("done"); }}, null, {B[i + 1] - .01:.3f});')
to("#steps", T["b6"] - .2, .3, "{opacity: 0, y: -20}", "power2.in")

# ------------------------------------------------------------------ scene builder: each scene is a 3D-flipping stack of cards
STARS = ["2.6k", "18k", "32k", "85k", "93k"]
REPOS = [("cth9191", "animate", "A Claude Code skill that makes short animated videos entirely in code.", ["claude-code-skill", "motion-graphics", "canvas"], "JavaScript", "MIT"),
         ("nexu-io", "openmotion", "An agentic video studio: recreate a reference video with your own brand kit.", ["video-editing", "motion-graphics", "agent-skills"], "TypeScript", "Apache-2.0"),
         ("browser-use", "video-use", "Edit videos with Claude Code. Drop raw footage in a folder, get final.mp4 back.", ["video-editing", "transcript", "ffmpeg"], "Python", "MIT"),
         ("OpenMontageInc", "OpenMontage", "The first open-source, agentic video production system.", ["agentic", "text-to-video", "narration"], "Python", "AGPL-3.0"),
         ("heygen-com", "hyperframes", "The open-source AI video editor. Write HTML. Render video. Built for agents.", ["html-to-video", "agents", "rendering"], "TypeScript", "Apache-2.0")]


def repo_card(i):
    o, n, d, tags, lang, lic = REPOS[i]
    return (f'<div class="card repo" id="rc{i}"><div class="rh"><span class="av">{o[0].upper()}</span><b>{o} / {n}</b><em>Public</em></div><p>{d}</p>'
            f'<div class="tags">{"".join(f"<span>{t}</span>" for t in tags)}</div><div class="rf"><span><i></i>{lang}</span><span>{lic}</span>'
            f'<span class="st"><svg viewBox="0 0 24 24"><path d="M12 2l3 6.6 7.2.8-5.4 4.9 1.5 7.1L12 17.8 5.7 21.4l1.5-7.1L1.8 9.4 9 8.6z"/></svg><b id="sn{i}">0</b></span></div></div>')


def scene(i, inner):
    HTML.append(f'<div class="scn" id="sc{i}">{repo_card(i)}{inner}</div>')
    t0, t1 = B[i], B[i + 1]
    st(f"#sc{i}", t0 - .2, "{opacity: 1}")
    ft(f"#rc{i}", t0 - .15, .6, "{opacity: 0, rotationY: -70, x: -160, z: -300}", "{opacity: 1, rotationY: 0, x: 0, z: 0}", "back.out(1.3)")
    val = float(STARS[i].rstrip("k")) * 1000
    js(f'(() => {{ const o = {{v: 0}}; tl.to(o, {{v: {val}, duration: .9, ease: "power2.out", onUpdate: () => {{ const v = o.v; document.getElementById("sn{i}").textContent = v >= 1000 ? (v / 1000).toFixed(v < 10000 ? 1 : 0) + "k" : Math.round(v); }}}}, {t0 + .35:.3f}); }})();')
    sfx("flip", t0 - .2); sfx("bass", t0); sfx("tick", t0 + .35)
    ft(f"#sc{i}", t1 - .3, .3, "{opacity: 1, rotationY: 0, x: 0}", "{opacity: 0, rotationY: 50, x: 200}", "power2.in")


# 1 Animate: prompt -> code -> three style tiles
scene(0, '<div class="card prompt" id="pr0"><small>Claude Code</small><div class="in"><span class="typ" id="ty0"></span><i class="caret"></i></div><b class="send">&#8593;</b></div>'
      '<div class="card code" id="cd0"><small>scene.js</small>' + "".join(f'<div class="ln" id="ln{k}"><em>{k + 1}</em>{s}</div>' for k, s in enumerate(
          ["// a rocket launch, cut paper style", "function frame(t) {", "  layer(sky, t * 0.2)", "  drawRocket(ease(t), PAPER)", "}"])) + '</div>'
      '<div class="tiles" id="tl0"><div class="tile cut"><div class="c1"></div><div class="c2"></div><div class="c3"></div><span>cut paper</span></div>'
      '<div class="tile pix">' + "".join(f'<i style="left:{x * 12.5}%;top:{y * 12.5}%;background:{c}"></i>' for x, y, c in ((3, 3, GOLD), (4, 3, GOLD), (2, 4, ORCHID), (3, 4, VIOLET), (4, 4, VIOLET), (5, 4, ORCHID), (3, 5, VIOLET), (4, 5, VIOLET), (1, 7, INK), (2, 7, INK), (3, 7, INK), (4, 7, INK), (5, 7, INK), (6, 7, INK))) + '<span>pixel art</span></div>'
      '<div class="tile mth"><svg viewBox="0 0 100 70"><path d="M8 62H94M8 62V6" stroke="#140a2e" stroke-width="2" fill="none"/><path id="sine" d="M8 36 C20 6, 32 6, 44 36 S68 66, 80 36 S92 14, 96 20" stroke="#6516c7" stroke-width="3" fill="none"/></svg><span>math explainer</span></div></div>')
ft("#pr0", T["slash"] - .4, .5, "{opacity: 0, y: 60, rotationX: -40}", "{opacity: 1, y: 0, rotationX: 0}", "back.out(1.5)")
js(f'(() => {{ const s = "/animate a rocket launch, cut paper style"; const o = {{v: 0}}; tl.to(o, {{v: s.length, duration: 1.3, ease: "none", onUpdate: () => {{ document.getElementById("ty0").textContent = s.slice(0, Math.round(o.v)); }}}}, {T["slash"] - .1:.3f}); }})();')
for k in range(8):
    sfx("click", T["slash"] - .05 + k * .15)
to("#rc0", T["code"] - .6, .5, "{y: -40, scale: .9, opacity: .0}", "power2.in")
to("#pr0", T["code"] - .6, .55, "{y: -340}", "power3.inOut")
ft("#cd0", T["code"] - .4, .5, "{opacity: 0, rotationX: 60, y: 80}", "{opacity: 1, rotationX: 0, y: 0}", "back.out(1.4)")
for k in range(5):
    ft(f"#ln{k}", T["code"] - .2 + k * .1, .3, "{opacity: 0, x: -30}", "{opacity: 1, x: 0}")
to("#pr0", T["styles"] - .4, .3, "{opacity: 0, y: -40}", "power2.in"); to("#cd0", T["styles"] - .4, .3, "{opacity: 0, y: -40}", "power2.in")
ft("#tl0", T["styles"] - .2, .4, "{opacity: 0}", "{opacity: 1}")
for k in range(3):
    ft(f"#tl0 .tile:nth-child({k + 1})", T["styles"] - .1 + k * .32, .55, "{opacity: 0, rotationY: 90, scale: .7}", "{opacity: 1, rotationY: 0, scale: 1}", "back.out(1.6)")
    sfx("pop", T["styles"] + k * .32)
js(f'tl.fromTo("#sine", {{strokeDasharray: 200, strokeDashoffset: 200}}, {{strokeDashoffset: 0, duration: 1.0, ease: "power2.inOut", immediateRender: false}}, {T["styles"] + .6:.3f});')
js(f'tl.fromTo("#tl0 .c1", {{y: 40}}, {{y: 0, duration: .6, ease: "back.out(2)", immediateRender: false}}, {T["styles"]:.3f}); tl.fromTo("#tl0 .c2", {{y: 60}}, {{y: 0, duration: .7, ease: "back.out(2)", immediateRender: false}}, {T["styles"] + .1:.3f}); tl.fromTo("#tl0 .c3", {{y: -50, rotation: -20}}, {{y: 0, rotation: 0, duration: .7, ease: "back.out(2)", immediateRender: false}}, {T["styles"] + .2:.3f});')

# 2 OpenMotion: reference video -> breakdown chips -> brand kit recolours it
scene(1, '<div class="card player" id="pl1"><small>reference.mp4</small><div class="vid" id="vid1"><div class="bar1"></div><div class="bar2"></div><div class="dot"></div></div><div class="prog"><i id="pg1"></i></div></div>'
      '<div class="chips3" id="ch1"><span>shots</span><span>transitions</span><span>pacing</span></div>'
      f'<div class="card kit" id="kit1"><small>your brand kit</small><div class="kr"><span class="lg"><img src="assets/img/logo-mark.svg" alt=""></span><i style="background:{VIOLET}"></i><i style="background:{ORCHID}"></i><i style="background:{INK}"></i><b>Montserrat</b></div></div>')
to("#rc1", T["ref"] - .5, .45, "{y: -40, scale: .9, opacity: 0}", "power2.in")
ft("#pl1", T["ref"] - .35, .55, "{opacity: 0, rotationX: 50, y: 80}", "{opacity: 1, rotationX: 0, y: 0}", "back.out(1.4)")
js(f'tl.fromTo("#pg1", {{scaleX: 0}}, {{scaleX: 1, duration: {T["brand"] - T["ref"]:.2f}, ease: "none", immediateRender: false}}, {T["ref"]:.3f});')
js(f'tl.fromTo("#vid1 .dot", {{x: 0}}, {{x: 560, duration: 1.2, yoyo: true, repeat: 3, ease: "power2.inOut", immediateRender: false}}, {T["ref"]:.3f});')
for k in range(3):
    ft(f"#ch1 span:nth-child({k + 1})", T["rebuilds"] + .15 + k * .3, .4, "{opacity: 0, y: 30, scale: .7}", "{opacity: 1, y: 0, scale: 1}", "back.out(2)")
    sfx("pop", T["rebuilds"] + .2 + k * .3)
ft("#kit1", T["brand"] - .7, .5, "{opacity: 0, x: 200, rotationY: -60}", "{opacity: 1, x: 0, rotationY: 0}", "back.out(1.5)")
js(f'tl.to("#vid1", {{background: "linear-gradient(135deg, {VIOLET}, {ORCHID})", duration: .6, ease: "power2.inOut"}}, {T["brand"]:.3f});')
sfx("shimmer_soft", T["brand"])

# 3 video-use: a transcript; the um and the retake get struck and cut; the timeline closes up
TR = [("So,", ""), ("um,", "cut"), ("today", ""), ("I'm", ""), ("showing", ""), ("you", ""), ("this", ""), ("tool", ""), ("that...", "cut"), ("wait,", "cut"), ("let", "cut"),
      ("me", "cut"), ("redo", "cut"), ("that.", "cut"), ("This", ""), ("tool", ""), ("edits", ""), ("your", ""), ("video.", "")]
scene(2, '<div class="card trans" id="tr2"><small>transcript</small><div class="tp"><p class="p1">' + " ".join(f'<span class="w{" x" if c else ""}">{w}</span>' for w, c in TR) + '</p>'
      '<p class="p2">' + " ".join(f'<span class="w">{w}</span>' for w, c in TR if not c) + '</p></div></div>'
      '<div class="card tline" id="tlx2"><div class="t1">' + "".join(f'<i class="{"x" if c else ""}" style="width:{len(w) * 1.6 + 2}%"></i>' for w, c in TR) + '</div>'
      '<div class="t2">' + "".join(f'<i style="width:{len(w) * 1.6 + 2}%"></i>' for w, c in TR if not c) + '</div></div>')
to("#rc2", T["transcript"] - .5, .45, "{y: -40, scale: .9, opacity: 0}", "power2.in")
ft("#tr2", T["transcript"] - .35, .55, "{opacity: 0, rotationX: 50, y: 80}", "{opacity: 1, rotationX: 0, y: 0}", "back.out(1.4)")
ft("#tlx2", T["transcript"] - .2, .55, "{opacity: 0, y: 60}", "{opacity: 1, y: 0}", "back.out(1.4)")
js(f'tl.to("#tr2 .p1 .w.x", {{color: "{RED}", duration: .2, stagger: .05}}, {T["ums"] - .3:.3f});')
js(f'tl.call(() => document.getElementById("tr2").classList.add("strike"), null, {T["ums"] - .3:.3f}); tl.call(() => document.getElementById("tr2").classList.remove("strike"), null, {T["ums"] - .31:.3f});')
js(f'tl.to("#tr2 .p1 .w.x", {{opacity: 0, scale: .6, duration: .3, stagger: .03, ease: "power2.in"}}, {T["ums"] + .4:.3f});')
js(f'tl.to("#tr2 .p1", {{opacity: 0, duration: .25}}, {T["ums"] + .85:.3f}); tl.fromTo("#tr2 .p2", {{opacity: 0, y: 14}}, {{opacity: 1, y: 0, duration: .35, ease: "power3.out", immediateRender: false}}, {T["ums"] + .9:.3f});')
js(f'tl.to("#tlx2 .t1 i.x", {{background: "{RED}", duration: .2}}, {T["ums"] - .3:.3f}); tl.to("#tlx2 .t1 i.x", {{scaleY: 0, opacity: 0, duration: .3, stagger: .03, ease: "power2.in"}}, {T["ums"] + .4:.3f});')
js(f'tl.to("#tlx2 .t1", {{opacity: 0, duration: .25}}, {T["ums"] + .85:.3f}); tl.fromTo("#tlx2 .t2", {{opacity: 0, scaleX: 1.15}}, {{opacity: 1, scaleX: 1, duration: .4, ease: "power3.out", immediateRender: false}}, {T["ums"] + .9:.3f});')
for k in range(3):
    sfx("swish", T["ums"] + .5 + k * .12)

# 4 OpenMontage: empty footage folder -> topic -> script, visuals, voice, edit
STEPS4 = [("Script", "script"), ("Visuals", "visuals"), ("Voiceover", "voices"), ("Edit", "edits")]
scene(3, '<div class="card empty" id="em3"><small>footage/</small><div class="eb"><svg viewBox="0 0 24 24"><path d="M3 7h4l2-2h6l2 2h4v12H3z M12 10a3.5 3.5 0 1 0 0 7a3.5 3.5 0 1 0 0-7" fill="none" stroke="#8a8299" stroke-width="1.6"/></svg><b>0 clips</b></div></div>'
      '<div class="card prompt" id="pr3"><small>topic</small><div class="in"><span class="typ" id="ty3"></span><i class="caret"></i></div><b class="send">&#8593;</b></div>'
      '<div class="card checks" id="ck3">' + "".join(f'<div class="row" id="rw{k}"><b>{n}</b><span class="viz v{k}">' + ("".join("<i></i>" for _ in range(10 if k != 1 else 4))) + '</span><svg viewBox="0 0 24 24"><path d="M5 12.5l4.5 4.5L19 7.5"/></svg></div>' for k, (n, _) in enumerate(STEPS4)) + '</div>')
to("#rc3", T["nofoot"] - .45, .4, "{y: -40, scale: .9, opacity: 0}", "power2.in")
ft("#em3", T["nofoot"] - .3, .5, "{opacity: 0, scale: .7}", "{opacity: 1, scale: 1}", "back.out(1.8)")
to("#em3", T["topic"] - .35, .3, "{opacity: 0, scale: .8}", "power2.in")
ft("#pr3", T["topic"] - .3, .45, "{opacity: 0, y: 60}", "{opacity: 1, y: 0}", "back.out(1.5)")
js(f'(() => {{ const s = "why is the sky blue?"; const o = {{v: 0}}; tl.to(o, {{v: s.length, duration: .9, ease: "none", onUpdate: () => {{ document.getElementById("ty3").textContent = s.slice(0, Math.round(o.v)); }}}}, {T["topic"]:.3f}); }})();')
ft("#ck3", T["script"] - .4, .5, "{opacity: 0, rotationX: 50, y: 80}", "{opacity: 1, rotationX: 0, y: 0}", "back.out(1.4)")
for k, (_, w) in enumerate(STEPS4):
    ft(f"#rw{k}", T[w] - .15, .35, "{opacity: .25}", "{opacity: 1}")
    js(f'tl.call(() => document.getElementById("rw{k}").classList.add("ok"), null, {T[w] + .1:.3f}); tl.call(() => document.getElementById("rw{k}").classList.remove("ok"), null, {T[w] + .09:.3f});')
    sfx("chime_soft" if k < 3 else "chime", T[w] + .1)

# 5 HyperFrames: a URL is pasted, the site becomes a filmstrip, launch.mp4 plays
scene(4, '<div class="card url" id="ur4"><small>paste a link</small><div class="in"><span class="typ" id="ty4"></span><i class="caret"></i></div></div>'
      '<div class="card site" id="si4"><div class="sb"><i></i><i></i><i></i></div><div class="sh"><b>Your product</b><span></span><span class="s2"></span><em>Get started</em></div></div>'
      '<div class="film" id="fm4">' + "".join(f'<div class="fr" id="fr{k}"><div class="fb" style="background:{c}"></div></div>' for k, c in enumerate((f"linear-gradient(135deg,{VIOLET},{ORCHID})", INK, f"linear-gradient(135deg,{ORCHID},#ffd6f5)", f"linear-gradient(135deg,{INK},{VIOLET})")))
      + '<div class="play">&#9654;</div><b class="mp4">launch.mp4</b></div>')
to("#rc4", T["paste"] - .45, .4, "{y: -40, scale: .9, opacity: 0}", "power2.in")
ft("#ur4", T["paste"] - .35, .45, "{opacity: 0, y: 60}", "{opacity: 1, y: 0}", "back.out(1.5)")
js(f'tl.call(() => {{ document.getElementById("ty4").textContent = ""; }}, null, {T["paste"] - .36:.3f}); tl.call(() => {{ document.getElementById("ty4").textContent = "https://yourproduct.com"; }}, null, {T["paste"] + .25:.3f});')
sfx("click", T["paste"] + .25)
ft("#si4", T["paste"] + .45, .55, "{opacity: 0, rotationX: 50, y: 80}", "{opacity: 1, rotationX: 0, y: 0}", "back.out(1.4)")
to("#si4", T["launch"] - .6, .35, "{opacity: 0, scale: .6, rotationY: 40}", "power2.in")
for k in range(4):
    ft(f"#fr{k}", T["launch"] - .45 + k * .1, .5, "{opacity: 0, y: 120, rotationZ: -10}", "{opacity: 1, y: 0, rotationZ: 0}", "back.out(1.6)")
ft("#fm4 .play", T["launch"] + .2, .4, "{opacity: 0, scale: .3}", "{opacity: 1, scale: 1}", "back.out(2.4)")
ft("#fm4 .mp4", T["launch"] + .3, .4, "{opacity: 0, y: 20}", "{opacity: 1, y: 0}")
sfx("whoosh", T["launch"] - .5); sfx("upgrade", T["launch"] + .2)

# 6 share: the five repo cards fan out
HTML.append('<div class="scn" id="sc5">' + "".join(f'<div class="mini" id="mn{i}"><b>{REPOS[i][1]}</b><span><svg viewBox="0 0 24 24"><path d="M12 2l3 6.6 7.2.8-5.4 4.9 1.5 7.1L12 17.8 5.7 21.4l1.5-7.1L1.8 9.4 9 8.6z"/></svg>{STARS[i]}</span></div>' for i in range(5)) + '</div>')
st("#sc5", T["b6"] - .2, "{opacity: 1}")
for i in range(5):
    ft(f"#mn{i}", T["b6"] - .1 + i * .07, .55, "{opacity: 0, y: 200, rotation: 0}", f"{{opacity: 1, y: {abs(i - 2) * 26}, rotation: {(i - 2) * 7}, x: {(i - 2) * 150}}}", "back.out(1.5)")
    sfx("pop", T["b6"] + i * .07)
to("#sc5", T["b7"] - .3, .3, "{opacity: 0, scale: .9}", "power2.in")

# 7 CTA (dark): the comment box and the DM card
HTML.append('<div id="cta"><div id="cbox"><div class="av"><img src="assets/img/logo-mark.svg" alt=""></div><div class="tx">' + "".join(f'<span id="ck{i}">{c}</span>' for i, c in enumerate("EDIT")) + '</div><b id="cpost">Post</b></div>'
            '<div id="dm"><div class="dmh"><span class="av"><img src="assets/img/logo-mark.svg" alt=""></span><b>nxtlvlsocial.ai</b><em>here are all 5 links</em></div>'
            + "".join(f'<div class="lk" id="lk{i}">github.com/{REPOS[i][0]}/{REPOS[i][1]}</div>' for i in range(5)) + '</div></div>')
ft("#cbox", T["b7"] - .05, .45, "{opacity: 0, y: 50, scale: .92}", "{opacity: 1, y: 0, scale: 1}", "back.out(1.8)")
for i in range(4):
    ft(f"#ck{i}", T["kw"] - .15 + i * .06, .04, "{opacity: 0}", "{opacity: 1}", "none")
    sfx("click", T["kw"] - .15 + i * .06)
ft("#cpost", T["kw"] + .25, .25, "{color: '#8a8299'}", f"{{color: '{VIOLET}'}}", "power2.out")
ft("#dm", T["kw"] + .4, .55, "{opacity: 0, y: 80, rotationX: 40}", "{opacity: 1, y: 0, rotationX: 0}", "back.out(1.5)")
for i in range(5):
    ft(f"#lk{i}", T["kw"] + .7 + i * .09, .3, "{opacity: 0, x: -20}", "{opacity: 1, x: 0}")
sfx("notify", T["kw"] + .45); sfx("impact_soft", T["kw"] + .5)

# ------------------------------------------------------------------ top captions: phrases of up to four words; key words framed
ACC = {"GitHub", "video", "editor.", "93,000", "Animate.", "/animate", "code,", "OpenMotion.", "reference", "brand.", "video-use.", "transcript,", "ums",
       "OpenMontage.", "topic,", "script,", "HyperFrames", "launch", "hand.", "EDIT,"}
groups, cur = [], []
for w in W:
    if cur and (len(cur) == 4 or cur[-1]["line"] != w["line"] or cur[-1]["w"][-1:] in ".:?," or w["t0"] - cur[-1]["t1"] > .35):
        groups.append(cur); cur = []
    cur.append(w)
groups.append(cur)
for k, g in enumerate(groups):
    nxt = groups[k + 1][0]["t0"] if k + 1 < len(groups) else g[-1]["t1"] + .5
    nxt = min(nxt, g[-1]["t1"] + .55)
    spans = " ".join((f'<span class="cw acc" id="cw{k}_{j}">{w["w"]}<i class="bx"><u></u><u></u><u></u><u></u></i></span>' if w["w"] in ACC else f'<span class="cw" id="cw{k}_{j}">{w["w"]}</span>') for j, w in enumerate(g))
    HTML.append(f'<div class="cap" id="cp{k}">{spans}</div>')
    st(f"#cp{k}", g[0]["t0"] - .1, "{opacity: 1}")
    for j, w in enumerate(g):
        ft(f"#cw{k}_{j}", w["t0"] - .08, .3, "{opacity: 0, y: 34, filter: 'blur(8px)'}", "{opacity: 1, y: 0, filter: 'blur(0px)'}", "back.out(2)")
        if w["w"] in ACC:
            ft(f"#cw{k}_{j} .bx", w["t0"] + .05, .3, "{scaleX: 0, opacity: 0}", "{scaleX: 1, opacity: 1}", "power3.out")
    to(f"#cp{k}", max(g[0]["t0"] + .05, nxt - .17), .07, "{opacity: 0, y: -16}", "power2.in")   # gone before the next phrase appears

CSS = f"""
@font-face {{ font-family: Mont; font-weight: 100 900; src: url("assets/fonts/montserrat.ttf"); }}
@font-face {{ font-family: Serif; font-style: italic; src: url("assets/fonts/InstrumentSerif-Italic.ttf"); }}
@font-face {{ font-family: Mono; font-weight: 700; src: url("assets/fonts/JetBrainsMono-Bold.ttf"); }}
@font-face {{ font-family: Inter; font-weight: 600; src: url("assets/fonts/inter-latin-600-normal.woff2"); }}
@font-face {{ font-family: Inter; font-weight: 700; src: url("assets/fonts/inter-latin-700-normal.woff2"); }}
* {{ margin: 0; padding: 0; box-sizing: border-box; }}
html, body {{ width: 1080px; height: 1920px; overflow: hidden; background: {NIGHT}; }}
#root {{ position: relative; width: 1080px; height: 1920px; overflow: hidden; font-family: Inter; font-weight: 600; color: #fff; }}
.bg {{ position: absolute; inset: 0; }}
#bgDark, #bgDark2 {{ background: radial-gradient(60% 40% at 50% 55%, rgba(101,22,199,.45), rgba(0,0,0,0) 70%), radial-gradient(50% 30% at 15% 10%, rgba(167,91,252,.25), rgba(0,0,0,0) 70%), {NIGHT}; }}
#bgDark2 {{ clip-path: circle(0% at 50% 52%); }}
#bgLight {{ background: radial-gradient(70% 50% at 50% 50%, #fdfcff, #ece7f6 75%, #e2dbf0); clip-path: circle(0% at 50% 52%); }}
.grain {{ position: absolute; inset: 0; opacity: .07; mix-blend-mode: multiply; background-image: url("data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' width='160' height='160'><filter id='n'><feTurbulence type='fractalNoise' baseFrequency='.9' numOctaves='2'/></filter><rect width='160' height='160' filter='url(%23n)'/></svg>"); }}
#bar {{ position: absolute; left: 64px; right: 64px; top: 252px; display: flex; justify-content: space-between; align-items: center; z-index: 20; }}
#brand {{ display: flex; align-items: center; gap: 14px; font-family: Mono; font-size: 24px; letter-spacing: .14em; color: rgba(255,255,255,.75); }}
#root.light #brand {{ color: {INK}; }}
#brand i {{ width: 46px; height: 46px; border-radius: 13px; background: {INK}; display: grid; place-items: center; box-shadow: 0 0 0 2px rgba(255,255,255,.15); }}
#brand i img {{ width: 34px; height: 34px; }}
.cap {{ position: absolute; left: 50px; right: 50px; top: 340px; text-align: center; opacity: 0; z-index: 15; font-family: Mont; font-weight: 800; font-size: 68px; letter-spacing: -.03em; line-height: 1.12; color: #fff; }}
#root.light .cap {{ color: {INK}; }}
.cw {{ display: inline-block; opacity: 0; }}
.cw.acc {{ position: relative; font-family: Serif; font-style: italic; font-weight: 400; font-size: 80px; letter-spacing: -.01em; color: {LAV}; padding: 0 10px; }}
#root.light .cw.acc {{ color: {VIOLET}; }}
.bx {{ position: absolute; left: 0; right: 0; top: 6px; bottom: 2px; border: 3px solid {ORCHID}; background: rgba(167,91,252,.12); transform-origin: 0 50%; opacity: 0; pointer-events: none; }}
.bx u {{ position: absolute; width: 12px; height: 12px; background: #fff; border: 3px solid {ORCHID}; }}
.bx u:nth-child(1) {{ left: -8px; top: -8px; }} .bx u:nth-child(2) {{ right: -8px; top: -8px; }} .bx u:nth-child(3) {{ left: -8px; bottom: -8px; }} .bx u:nth-child(4) {{ right: -8px; bottom: -8px; }}
#steps {{ position: absolute; left: 0; right: 0; top: 520px; display: flex; justify-content: center; gap: 14px; z-index: 12; opacity: 0; }}
.stp {{ height: 52px; min-width: 52px; border-radius: 26px; display: flex; align-items: center; justify-content: center; gap: 10px; background: #fff; color: {INK};
  box-shadow: 0 6px 16px rgba(40,20,90,.12), 0 0 0 2px rgba(101,22,199,.15); font-family: Mono; font-size: 24px; padding: 0 16px; transition: none; }}
.stp .nm {{ display: none; font-family: Inter; font-weight: 700; font-size: 26px; }} .stp .ck {{ display: none; width: 26px; height: 26px; fill: none; stroke: #fff; stroke-width: 3.4; stroke-linecap: round; stroke-linejoin: round; }}
.stp.on {{ background: {VIOLET}; color: #fff; }} .stp.on .nm {{ display: inline; }}
.stp.done {{ background: {INK}; }} .stp.done .n {{ display: none; }} .stp.done .ck {{ display: block; }}
#stage {{ position: absolute; inset: 0; perspective: 1500px; perspective-origin: 50% 45%; z-index: 10; }}
.scn {{ top: 110px !important; }}
.scn {{ position: absolute; inset: 0; opacity: 0; transform-style: preserve-3d; }}
.card {{ position: absolute; left: 90px; right: 90px; background: #fff; color: {INK}; border-radius: 30px; padding: 30px 34px; opacity: 0;
  box-shadow: 0 30px 70px rgba(40,20,90,.18), 0 0 0 2px rgba(20,10,46,.06); }}
.card small {{ display: block; font-family: Mono; font-size: 22px; letter-spacing: .06em; color: #615a78; margin-bottom: 14px; }}
.repo {{ top: 640px; }}
.rh {{ display: flex; align-items: center; gap: 16px; }} .rh .av {{ width: 58px; height: 58px; border-radius: 50%; background: {INK}; color: #fff; display: grid; place-items: center; font-weight: 700; font-size: 28px; }}
.rh b {{ font-size: 36px; }} .rh em {{ font-style: normal; font-size: 20px; border: 2px solid #ddd6ea; color: #6b6385; border-radius: 99px; padding: 2px 12px; }}
.repo p {{ font-size: 30px; line-height: 1.35; color: #3a3352; margin: 20px 0; }}
.tags {{ display: flex; flex-wrap: wrap; gap: 10px; }} .tags span {{ font-size: 22px; color: {VIOLET}; background: #efe7ff; border-radius: 99px; padding: 6px 16px; }}
.rf {{ display: flex; gap: 28px; align-items: center; margin-top: 22px; font-size: 24px; color: #6b6385; }}
.rf i {{ display: inline-block; width: 16px; height: 16px; border-radius: 50%; background: {ORCHID}; margin-right: 8px; }}
.rf .st {{ margin-left: auto; display: flex; align-items: center; gap: 8px; font-size: 34px; color: {INK}; }} .rf .st svg {{ width: 34px; height: 34px; fill: {GOLD}; }}
.prompt {{ top: 660px; }} #pr0 {{ top: 1000px; }} .prompt .in {{ font-family: Mono; font-size: 30px; min-height: 80px; color: {INK}; }}
.typ {{ white-space: pre-wrap; }} .caret {{ display: inline-block; width: 4px; height: 34px; background: {VIOLET}; vertical-align: middle; margin-left: 4px; }}
.send {{ position: absolute; right: 28px; bottom: 24px; width: 54px; height: 54px; border-radius: 16px; background: {VIOLET}; color: #fff; display: grid; place-items: center; font-size: 30px; }}
.code {{ top: 940px; background: #120c22; color: #e6defa; }} .code small {{ color: #8a83a8; }}
.ln {{ font-family: Mono; font-size: 26px; line-height: 1.7; opacity: 0; }} .ln em {{ font-style: normal; color: #5d5578; margin-right: 22px; }}
.tiles {{ position: absolute; left: 70px; right: 70px; top: 650px; display: flex; gap: 22px; opacity: 0; transform-style: preserve-3d; }}
.tile {{ position: relative; flex: 1; height: 520px; border-radius: 26px; overflow: hidden; background: #fff; box-shadow: 0 24px 60px rgba(40,20,90,.18); opacity: 0; }}
.tile span {{ position: absolute; left: 0; right: 0; bottom: 18px; text-align: center; font-weight: 700; font-size: 26px; color: {INK}; }}
.tile.cut {{ background: #ffe9d6; }} .cut div {{ position: absolute; left: -10%; right: -10%; border-radius: 50% 50% 0 0; }}
.cut .c1 {{ bottom: 0; height: 46%; background: #f4a259; }} .cut .c2 {{ bottom: 0; height: 30%; background: #bc4b51; }} .cut .c3 {{ top: 22%; left: 34%; right: 34%; height: 70px; border-radius: 50%; background: #5b8e7d; }}
.tile.pix {{ background: #1b1236; }} .pix i {{ position: absolute; width: 12.5%; height: 12.5%; }} .pix span {{ color: #fff; }}
.tile.mth {{ background: #f7f5ff; }} .mth svg {{ position: absolute; left: 8%; top: 18%; width: 84%; }}
.player {{ top: 650px; }} .vid {{ position: relative; height: 330px; border-radius: 18px; background: linear-gradient(135deg, #2ec4b6, #8fd8a0); overflow: hidden; }}
.vid .bar1 {{ position: absolute; left: 10%; top: 30%; width: 60%; height: 34px; border-radius: 8px; background: rgba(255,255,255,.85); }} .vid .bar2 {{ position: absolute; left: 10%; top: 48%; width: 40%; height: 24px; border-radius: 8px; background: rgba(255,255,255,.6); }}
.vid .dot {{ position: absolute; left: 10%; bottom: 14%; width: 60px; height: 60px; border-radius: 50%; background: #fff; }}
.prog {{ height: 8px; border-radius: 4px; background: #eee9f6; margin-top: 18px; overflow: hidden; }} .prog i {{ display: block; height: 100%; background: {RED}; transform-origin: 0 50%; }}
.chips3 {{ position: absolute; left: 0; right: 0; top: 1160px; display: flex; justify-content: center; gap: 16px; }}
.chips3 span {{ opacity: 0; font-weight: 700; font-size: 30px; padding: 12px 24px; border-radius: 16px; background: {INK}; color: #fff; }}
.kit {{ top: 1250px; padding: 22px 30px; }} .kr {{ display: flex; align-items: center; gap: 16px; }} .kr .lg {{ width: 56px; height: 56px; border-radius: 14px; background: {INK}; display: grid; place-items: center; }} .kr .lg img {{ width: 40px; }}
.kr i {{ width: 44px; height: 44px; border-radius: 50%; }} .kr b {{ margin-left: auto; font-family: Mont; font-weight: 800; font-size: 30px; }}
.trans {{ top: 650px; }} .trans p {{ font-size: 40px; line-height: 1.5; color: {INK}; }} .trans .w {{ display: inline-block; margin-right: 10px; }}
.trans.strike .w.x {{ text-decoration: line-through; text-decoration-thickness: 4px; }}
.tline {{ top: 1130px; padding: 26px; height: 120px; background: #120c22; }} .tline .t1, .tline .t2 {{ position: absolute; left: 26px; right: 26px; top: 26px; bottom: 26px; display: flex; gap: 4px; transform-origin: 0 50%; }}
.tline .t2 {{ opacity: 0; }} .tline i {{ display: block; height: 100%; border-radius: 6px; background: {ORCHID}; }}
.tp {{ position: relative; min-height: 240px; }} .tp p {{ position: absolute; left: 0; right: 0; top: 0; }} .tp .p2 {{ opacity: 0; }}
.empty {{ top: 700px; left: 240px; right: 240px; text-align: center; }} .eb svg {{ width: 120px; height: 120px; }} .eb b {{ display: block; font-size: 34px; color: #8a8299; margin-top: 10px; }}
#pr3 {{ top: 650px; }}
.checks {{ top: 860px; padding: 20px 30px; }} .checks .row {{ display: flex; align-items: center; gap: 20px; height: 98px; border-bottom: 2px solid #f0ecf7; opacity: .25; }}
.checks .row:last-child {{ border: 0; }} .row b {{ width: 190px; font-size: 32px; }} .viz {{ flex: 1; display: flex; gap: 6px; align-items: center; height: 60px; }}
.viz i {{ flex: 1; border-radius: 4px; background: #e9e2f7; height: 40%; }} .v1 i {{ height: 100%; border-radius: 10px; background: linear-gradient(135deg, {VIOLET}, {ORCHID}); }}
.v2 i:nth-child(odd) {{ height: 90%; background: {ORCHID}; }} .v2 i:nth-child(even) {{ height: 45%; background: {ORCHID}; }} .v3 i {{ height: 70%; background: {INK}; }}
.row svg {{ width: 44px; height: 44px; fill: none; stroke: #d9d2e8; stroke-width: 3.4; stroke-linecap: round; stroke-linejoin: round; }}
.row.ok svg {{ stroke: {GREEN}; }}
.url {{ top: 650px; }} .url .in {{ font-family: Mono; font-size: 34px; color: {VIOLET}; min-height: 50px; }}
.site {{ top: 850px; padding: 0; overflow: hidden; }} .sb {{ height: 48px; background: #f1eff6; display: flex; gap: 10px; align-items: center; padding: 0 20px; }} .sb i {{ width: 14px; height: 14px; border-radius: 50%; background: #d9d2e8; }}
.sh {{ padding: 46px; height: 380px; background: linear-gradient(160deg, #fbfaff, #efe7ff); }} .sh b {{ font-family: Mont; font-weight: 800; font-size: 54px; }} .sh span {{ display: block; height: 22px; width: 70%; border-radius: 8px; background: #ddd2f3; margin-top: 22px; }}
.sh .s2 {{ width: 50%; }} .sh em {{ display: inline-block; margin-top: 34px; font-style: normal; color: #fff; background: {VIOLET}; border-radius: 14px; padding: 14px 26px; font-size: 26px; }}
.film {{ position: absolute; left: 70px; right: 70px; top: 760px; height: 560px; }} .fr {{ position: absolute; top: 40px; width: 220px; height: 390px; border-radius: 20px; background: {INK}; padding: 10px; opacity: 0; box-shadow: 0 24px 50px rgba(40,20,90,.25); }}
.fr:nth-child(1) {{ left: 0; }} .fr:nth-child(2) {{ left: 240px; }} .fr:nth-child(3) {{ left: 480px; }} .fr:nth-child(4) {{ left: 720px; }} .fb {{ width: 100%; height: 100%; border-radius: 12px; }}
.play {{ position: absolute; left: 50%; top: 235px; width: 120px; height: 120px; margin: -60px 0 0 -60px; border-radius: 50%; background: #fff; color: {VIOLET}; display: grid; place-items: center; font-size: 48px; opacity: 0; box-shadow: 0 20px 50px rgba(40,20,90,.3); }}
.mp4 {{ position: absolute; left: 0; right: 0; top: 470px; text-align: center; font-family: Mono; font-size: 30px; color: {INK}; opacity: 0; }}
#sc5 .mini {{ position: absolute; left: 400px; top: 820px; width: 280px; height: 300px; border-radius: 26px; background: #fff; color: {INK}; padding: 28px; opacity: 0; box-shadow: 0 24px 60px rgba(40,20,90,.2); }}
.mini b {{ display: block; font-size: 30px; }} .mini span {{ display: flex; align-items: center; gap: 8px; margin-top: 150px; font-size: 40px; font-weight: 700; }} .mini svg {{ width: 40px; height: 40px; fill: {GOLD}; }}
#intro {{ position: absolute; inset: 0; z-index: 9; perspective: 1400px; }}
.badge {{ position: absolute; left: 0; top: 0; width: 220px; height: 60px; border-radius: 16px; background: rgba(255,255,255,.08); border: 2px solid rgba(182,135,249,.5); color: #fff; display: flex; align-items: center; gap: 12px; padding: 0 16px; font-size: 24px; opacity: 0; }}
.badge b {{ color: {GOLD}; font-family: Mono; }}
#editor {{ position: absolute; left: 110px; right: 110px; top: 620px; height: 470px; border-radius: 26px; background: #120c22; border: 2px solid rgba(182,135,249,.35); padding: 18px; opacity: 1; transform-origin: 50% 100%; box-shadow: 0 40px 100px rgba(101,22,199,.35); }}
.ed-top {{ display: flex; align-items: center; gap: 8px; color: #b9b0d6; font-size: 20px; }} .ed-top i {{ width: 12px; height: 12px; border-radius: 50%; background: #3a3058; }} .ed-top span {{ margin-left: 10px; }}
.ed-top em {{ margin-left: auto; font-style: normal; color: #fff; background: {VIOLET}; border-radius: 99px; padding: 4px 12px; }}
.ed-view {{ display: flex; gap: 12px; margin: 14px 0; height: 200px; }} .ed-frame {{ flex: 2; border-radius: 12px; background: linear-gradient(160deg, #ff9a62, #c03d7a 55%, #3b1c6e); }}
.ed-side {{ flex: 1; display: flex; flex-direction: column; gap: 10px; }} .ed-side s {{ flex: 1; border-radius: 10px; background: #221a3a; }}
.ed-tl {{ position: relative; }} .trk {{ position: relative; height: 34px; margin-bottom: 8px; border-radius: 8px; background: #1c1530; }} .trk u {{ position: absolute; top: 4px; bottom: 4px; border-radius: 6px; background: {ORCHID}; }}
.trk:nth-child(2) u {{ background: #4cc9a6; }} .trk:nth-child(3) u {{ background: #f4a259; }}
.wave {{ display: flex; gap: 3px; align-items: center; height: 60px; }} .wave i {{ flex: 1; border-radius: 3px; background: {LAV}; }}
.ph {{ position: absolute; left: 4%; top: -6px; bottom: -6px; width: 4px; background: {RED}; border-radius: 2px; }}
#star93 {{ position: absolute; left: 0; right: 0; top: 1150px; display: flex; justify-content: center; align-items: center; gap: 18px; opacity: 0; }}
#star93 svg {{ width: 110px; height: 110px; filter: drop-shadow(0 0 30px rgba(255,194,61,.5)); }} #star93 b {{ font-family: Mont; font-weight: 800; font-size: 120px; letter-spacing: -.04em; color: {GOLD}; font-variant-numeric: tabular-nums; }}
.spark {{ position: absolute; left: 540px; top: 1210px; width: 16px; height: 16px; border-radius: 50%; background: {GOLD}; opacity: 0; }}
#mascot {{ position: absolute; left: 0; top: 0; width: 160px; height: 130px; z-index: 14; }} #mascot svg {{ width: 160px; height: 130px; filter: drop-shadow(0 10px 14px rgba(40,20,90,.3)); }}
#cta {{ position: absolute; inset: 0; z-index: 11; perspective: 1400px; }}
#cbox {{ position: absolute; left: 90px; right: 90px; top: 620px; height: 132px; border-radius: 66px; opacity: 0; display: flex; align-items: center; gap: 24px;
  padding: 0 38px 0 26px; background: #fff; color: {INK}; box-shadow: 0 30px 80px rgba(0,0,0,.4), 0 0 0 3px {VIOLET}; }}
#cbox .av, .dmh .av {{ width: 80px; height: 80px; border-radius: 50%; background: {INK}; display: grid; place-items: center; flex: none; }} #cbox .av img, .dmh .av img {{ width: 54px; }}
#cbox .tx {{ flex: 1; font-family: Mont; font-weight: 800; font-size: 56px; letter-spacing: .04em; }} #cbox .tx span {{ opacity: 0; }}
#cpost {{ font-size: 36px; color: #8a8299; }}
#dm {{ position: absolute; left: 90px; right: 90px; top: 800px; border-radius: 30px; background: #fff; color: {INK}; padding: 28px 34px; opacity: 0; box-shadow: 0 30px 80px rgba(0,0,0,.4); }}
.dmh {{ display: flex; align-items: center; gap: 16px; margin-bottom: 14px; }} .dmh .av {{ width: 60px; height: 60px; }} .dmh .av img {{ width: 40px; }} .dmh b {{ font-size: 30px; }} .dmh em {{ font-style: normal; color: #8a8299; font-size: 24px; }}
.lk {{ font-family: Mono; font-size: 24px; color: {VIOLET}; padding: 12px 0; border-top: 2px solid #f0ecf7; opacity: 0; }}
"""
html = f"""<!doctype html>
<html lang="en" data-resolution="portrait">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=1080, height=1920" />
    <title>NXTLVL video editor repos 9x16</title>
    <script src="assets/vendor/gsap.min.js"></script>
    <style>{CSS}</style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{DUR:.2f}" data-fps="30" data-width="1080" data-height="1920">
      <div class="bg" id="bgDark"></div><div class="bg" id="bgLight"></div><div class="bg" id="bgDark2"></div><div class="grain"></div>
      <div id="bar"><div id="brand"><i><img src="assets/img/logo-mark.svg" alt=""></i>NXTLVLSOCIAL.AI</div></div>
      <div id="stage">{chr(10).join(h for h in HTML if h.startswith('<div class="scn"') or h.startswith('<div id="intro"') or h.startswith('<div id="cta"'))}</div>
      {chr(10).join(h for h in HTML if not (h.startswith('<div class="scn"') or h.startswith('<div id="intro"') or h.startswith('<div id="cta"')))}
    </div>
    <script>
      window.__timelines = window.__timelines || {{}};
      const tl = gsap.timeline({{paused: true}});
      {chr(10).join("      " + j for j in JS).strip()}
      tl.set({{}}, {{}}, {DUR:.2f});
      window.__timelines["main"] = tl;
    </script>
  </body>
</html>
"""
open(os.path.join(ROOT, "index.html"), "w").write(html)
SFX.sort(key=lambda e: e["t"])
json.dump(SFX, open(os.path.join(ROOT, "plan", "sfx_events.json"), "w"), indent=0)
json.dump({"dur": DUR}, open(os.path.join(ROOT, "plan", "edit.json"), "w"), indent=1)
print(f"wrote index.html: {DUR:.2f} s, {len(JS)} timeline lines, {len(SFX)} sfx, {len(groups)} caption groups")
print({k: round(v, 2) for k, v in T.items()})
