"""ActEast / ASEAN explainer, rebuilt (9:16, 174.1 s): writes index.html, the seg_*.html re-render pages and
plan/sfx_events.json.

Option A "Briefing room". Three picture layers, bottom to top: the speaker (talking-head clip, full length), the 3D globe
(assets/js/scene.js, a pure function of time) and the 3D shots of the storm village, the flood rescue and the ships
(shots3d/, rendered once and cut into assets/video/s3_*.mp4 by build/cut_shots.sh). No split screen: the edit moves
between them on the script's own words, with soft-edged iris and wipe reveals, zoom-throughs and parallax pushes.
Headings, cards and captions sit above. Every time below is a word time from plan/words.json (the owner's transcript).
  python3 build/generate.py
"""
import json
import os

import numpy as np
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DUR = 174.1
WORDS = json.load(open(os.path.join(ROOT, "plan", "words.json")))
CAPS = json.load(open(os.path.join(ROOT, "plan", "captions.json")))
STATS = json.load(open(os.path.join(ROOT, "plan", "storm_stats.json")))
RISE0, RSTEP = 6.0, .58                                    # the 11 members rise one by one (shared with scene.js)
HUD, JS, SFX = [], [], []
SP, GW = "#sp", "#gw"


def wt(word, after=0.0):
    for w in WORDS:
        if w["t0"] >= after and w["w"].lower().strip('.,?!"').startswith(word.lower()):
            return w["t0"]
    raise SystemExit(f"word not found: {word} after {after}")


def js(s):
    JS.append(s)


def sfx(kind, t, end=None, **kw):                           # kw: g = gain offset in dB, fi / fo = fade seconds
    e = {"kind": kind, "t": round(max(0, t), 3)}
    if end:
        e["end"] = round(end, 3)
    e.update(kw)
    SFX.append(e)


# ---------------------------------------------------------------- timeline helpers (the JS side is in the page)
def show(sel, t):
    js(f'tl.set("{sel}",{{opacity:1}},{t:.3f});')


def hide(sel, t):
    js(f'tl.set("{sel}",{{opacity:0}},{t:.3f});')


def IN(sel, t, y=34, d=.5, x=0):
    js(f'IN("{sel}",{t:.3f},{y},{d},{x});')


def OUT(sel, t, d=.28):
    js(f'OUT("{sel}",{t:.3f},{d});')


def RISE(sel, t, d=.62):
    js(f'RISE("{sel}",{t:.3f},{d});')


def POP(sel, t):
    js(f'POP("{sel}",{t:.3f});')


def DRAW(sel, t, d=.55):
    js(f'DRAW("{sel}",{t:.3f},{d});')


def group(gid, t0, t1, fade=.26):
    show("#" + gid, t0)
    js(f'tl.to("#{gid}",{{opacity:0,duration:{fade},ease:"power2.in"}},{t1 - fade:.3f});')


def kick(gid, t, sel=None):
    sel = sel or f"#{gid} .kick"
    DRAW(f"{sel} i", t, .4)
    IN(f"{sel} span", t + .1, 0, .4, -14)


# ---- picture transitions. t is the moment of the cut, the move is centred on it.
def zoom_in(U, L, t, d=.62, hide_lower=True):
    ts = t - d / 2
    if L != SP:
        js(f'tl.to("{L}",{{scale:1.5,filter:"blur(14px)",duration:{d},ease:"power2.in"}},{ts:.3f});')
        js(f'tl.set("{L}",{{scale:1,filter:"blur(0px)"{",opacity:0" if hide_lower else ""}}},{ts + d + .03:.3f});')
    else:
        js(f'tl.to("{L}",{{scale:1.5,filter:"blur(14px)",duration:{d},ease:"power2.in"}},{ts:.3f});')
        js(f'tl.set("{L}",{{scale:1,filter:"blur(0px)"}},{ts + d + .03:.3f});')
    js(f'tl.fromTo("{U}",{{opacity:0,scale:.58,filter:"blur(12px)"}},{{opacity:1,scale:1,filter:"blur(0px)",duration:{d * .8:.3f},ease:"power3.out",immediateRender:false}},{ts + d * .28:.3f});')
    js(f'tl.set("{U}",{{"--mx":"540px","--my":"883px","--r":250}},{ts + d * .28 - .01:.3f});')
    js(f'tl.to("{U}",{{"--r":1500,duration:{d * .8:.3f},ease:"power3.in"}},{ts + d * .28:.3f});')
    js(f'tl.set("{U}",{{"--r":3000}},{ts + d * 1.08 + .02:.3f});')
    sfx("trans", ts - .08)


def zoom_out(U, L, t, d=.62):
    ts = t - d / 2
    if L != SP:
        show(L, ts - .02)
    js(f'tl.to("{U}",{{scale:1.7,opacity:0,filter:"blur(14px)",duration:{d},ease:"power2.in"}},{ts:.3f});')
    js(f'tl.set("{U}",{{scale:1,filter:"blur(0px)"}},{ts + d + .03:.3f});')
    js(f'tl.fromTo("{L}",{{scale:1.15}},{{scale:1,duration:{d * 1.1:.3f},ease:"power3.out",immediateRender:false}},{ts + d * .2:.3f});')
    sfx("trans_back", ts - .05)


def iris_in(U, t, cx, cy, d=.66):
    ts = t - d / 2
    js(f'tl.set("{U}",{{"--mx":"{cx}px","--my":"{cy}px","--r":0,opacity:1}},{ts:.3f});')
    js(f'tl.to("{U}",{{"--r":2550,duration:{d},ease:"power2.in"}},{ts:.3f});')
    js(f'tl.set("{U}",{{"--r":3000}},{ts + d + .02:.3f});')
    sfx("swish", ts - .05)


def iris_out(U, L, t, cx, cy, d=.66):
    ts = t - d / 2
    if L != SP:
        show(L, ts - .02)
    js(f'tl.set("{U}",{{"--mx":"{cx}px","--my":"{cy}px","--r":1750}},{ts:.3f});')
    js(f'tl.to("{U}",{{"--r":0,duration:{d},ease:"power1.in"}},{ts:.3f});')
    js(f'tl.set("{U}",{{opacity:0,"--r":3000}},{ts + d + .02:.3f});')
    sfx("swish_soft", ts - .05)


def wipe_in(U, t, ang, d=.62):
    ts = t - d / 2
    js(f'tl.set("{U}",{{"--ang":"{ang}deg","--w":0,opacity:1}},{ts:.3f});')
    js(f'tl.to("{U}",{{"--w":130,duration:{d},ease:"power2.inOut"}},{ts:.3f});')
    sfx("swish", ts - .05)


def wipe_out(U, L, t, ang, d=.62):
    ts = t - d / 2
    if L != SP:
        show(L, ts - .02)
    js(f'tl.set("{U}",{{"--ang":"{ang}deg","--w":130}},{ts:.3f});')
    js(f'tl.to("{U}",{{"--w":0,duration:{d},ease:"power2.inOut"}},{ts:.3f});')
    js(f'tl.set("{U}",{{opacity:0,"--w":130}},{ts + d + .02:.3f});')
    sfx("swish_soft", ts - .05)


def push_in(U, L, t, d=.74):
    ts = t - d / 2
    js(f'tl.set("{U}",{{opacity:1,y:1920}},{ts:.3f});')
    js(f'tl.to("{U}",{{y:0,duration:{d},ease:"expo.inOut"}},{ts:.3f});')
    js(f'tl.to("{L}",{{y:-430,duration:{d},ease:"expo.inOut"}},{ts:.3f});')
    js(f'tl.set("{L}",{{y:0{"" if L == SP else ",opacity:0"}}},{ts + d + .03:.3f});')
    sfx("swish", ts + .05)


def push_out(U, L, t, d=.74):
    ts = t - d / 2
    if L != SP:
        show(L, ts - .02)
    js(f'tl.fromTo("{L}",{{y:430}},{{y:0,duration:{d},ease:"expo.inOut",immediateRender:false}},{ts:.3f});')
    js(f'tl.to("{U}",{{y:-1920,duration:{d},ease:"expo.inOut"}},{ts:.3f});')
    js(f'tl.set("{U}",{{opacity:0,y:0}},{ts + d + .03:.3f});')
    sfx("swish", ts + .05)


def cut(U, prev, t):
    show(U, t)
    hide(prev, t + .04)


# ---------------------------------------------------------------- the 3D shots: name -> (in, length) on the timeline
CLIPS = [("storm", 55.95, 2.6), ("street1", 57.85, 2.4), ("village", 82.3, 2.1), ("shore", 83.85, 2.1), ("palms", 86.9, 3.9),
         ("flood", 90.35, 4.2), ("street2", 93.85, 3.4), ("river", 96.45, 3.8), ("cargo", 112.85, 2.8), ("port1", 149.95, 2.9),
         ("port2", 152.5, 2.9), ("cargo2", 154.8, 3.0)]
SEGS = [("a", 55.6, 60.4), ("b", 82.0, 100.3), ("c", 112.6, 115.8), ("d", 149.7, 158.0)]   # the stretches where they show
F = lambda n: f"#f_{n}"

# ---------------------------------------------------------------- the edit
zoom_in(GW, SP, 3.5)
wipe_out(GW, SP, 15.6, 110)
iris_in(GW, 25.2, 540, 820)
zoom_out(GW, SP, 29.55)
push_in(GW, SP, 39.98)
zoom_in(F("storm"), GW, 56.3)
cut(F("street1"), F("storm"), 57.9)
wipe_out(F("street1"), GW, 59.45, 70)
iris_out(GW, SP, 69.45, 540, 1080)
zoom_in(GW, SP, 73.55)
zoom_in(F("village"), GW, 82.62)
cut(F("shore"), F("village"), 83.9)
show(GW, 84.8)
js(f'tl.to("{F("shore")}",{{opacity:0,scale:1.12,duration:.42,ease:"power1.inOut"}},84.84);')
js(f'tl.set("{F("shore")}",{{scale:1}},85.3);')
sfx("swish_soft", 84.8)
wipe_in(F("palms"), 87.25, 100)
hide(GW, 87.62)
cut(F("flood"), F("palms"), 90.4)
cut(F("street2"), F("flood"), 93.9)
cut(F("river"), F("street2"), 96.5)
push_out(F("river"), SP, 99.35)
zoom_in(GW, SP, 105.4)
iris_in(F("cargo"), 113.2, 620, 900)
iris_out(F("cargo"), GW, 115.0, 540, 900)
wipe_out(GW, SP, 137.65, 250)
push_in(GW, SP, 142.1)
iris_in(F("port1"), 150.3, 540, 980)
hide(GW, 150.7)
cut(F("port2"), F("port1"), 152.55)
cut(F("cargo2"), F("port2"), 154.85)
wipe_out(F("cargo2"), SP, 157.2, 110)
zoom_in(GW, SP, 168.45)
iris_out(GW, SP, 172.92, 540, 1150, .5)
GLOBE_ON = [[3.1, 15.98], [24.8, 29.95], [39.55, 56.7], [59.1, 69.85], [73.2, 83.0], [84.75, 87.66], [105.05, 113.6], [114.6, 138.05],
            [141.7, 150.75], [168.1, 173.25]]
# the globe as a soft backdrop behind the 2D scenes
for a, b, clear in ((24.8, 29.95, False), (39.55, 46.0, True), (129.55, 138.05, False), (141.7, 150.75, False)):
    if a == 129.55:
        js(f'tl.to("#gl",{{filter:"blur(7px) brightness(.5)",duration:.5,ease:"power2.out"}},{a:.3f});')
        js(f'tl.to("#gl-labels",{{opacity:0,duration:.35}},{a:.3f});')
        js('tl.set("#gl-labels",{opacity:1},139.0);')
    else:
        js(f'tl.set("#gl",{{filter:"blur(7px) brightness(.55)"}},{a:.3f});')
    if clear:
        js(f'tl.to("#gl",{{filter:"blur(0px) brightness(1)",duration:.6,ease:"power2.inOut"}},{b:.3f});')
    else:
        js(f'tl.set("#gl",{{filter:"blur(0px) brightness(1)"}},{b + .05:.3f});')

# the speaker: slow pushes and punch-ins on the new thought
for t, s0, s1, d in ((0, 1.03, 1.08, 3.8), (15.3, 1.0, 1.04, 3.7), (19.0, 1.1, 1.14, 6.2), (29.2, 1.04, 1.06, 1.1), (30.32, 1.1, 1.13, 2.5),
                     (32.9, 1.04, 1.08, 7.2), (69.1, 1.05, 1.1, 4.6), (99.0, 1.0, 1.05, 4.4), (103.46, 1.08, 1.11, 2.2), (137.3, 1.08, 1.12, 5.0),
                     (156.9, 1.0, 1.04, 4.5), (161.44, 1.1, 1.13, 7.2), (172.6, 1.04, 1.07, 1.5)):
    js(f'tl.fromTo("#spv",{{scale:{s0}}},{{scale:{s1},duration:{d},ease:"none",immediateRender:false}},{t:.3f});')


def dim_speaker(a, b):
    js(f'tl.to("#spdim",{{opacity:.6,duration:.4,ease:"power2.out"}},{a:.3f});')
    js(f'tl.to("#spv",{{filter:"contrast(1.07) saturate(.9) brightness(.9) blur(8px)",duration:.4,ease:"power2.out"}},{a:.3f});')
    js(f'tl.set("#spdim",{{opacity:0}},{b:.3f});')
    js(f'tl.set("#spv",{{filter:"contrast(1.07) saturate(1.08) brightness(.98) blur(0px)"}},{b:.3f});')


def hd(lines, style="", cls=""):
    return f'<div class="hd {cls}" style="{style}">' + "".join(f'<span class="ln"><span class="li h">{x}</span></span>' for x in lines) + "</div>"


def kk(text, style=""):
    return f'<div class="kick" style="{style}"><i class="h"></i><span class="h">{text}</span></div>'


# ---------------------------------------------------------------- 1. the flight
HUD.append(f'<div class="hud" id="g_fl">{kk("ASEAN Summit")}{hd(["India &rarr;", "Philippines"], "font-size:160px")}</div>')
group("g_fl", 3.5, 5.42)
kick("g_fl", 3.6)
RISE("#g_fl .ln:nth-child(1) .li", 3.66)
RISE("#g_fl .ln:nth-child(2) .li", wt("Philippines", 3) + .02)
sfx("line", 3.62)
sfx("tick", 5.2)
# ---------------------------------------------------------------- 2. ASEAN, 11 members
subw = "".join(f'<span class="h">{w}</span>' for w in ["Association", "of Southeast", "Asian", "Nations"])
HUD.append(f'<div class="hud" id="g_k0">{kk("The group")}</div>')
HUD.append(f'<div class="hud" id="g_as">{hd(["ASEAN"], "font-size:170px;top:306px")}<div class="sub" style="top:466px">{subw}</div>'
           '<div class="cnt h"><b id="cn">1</b><span>of 11 members</span></div></div>')
group("g_k0", 5.5, 15.62)
kick("g_k0", 5.55)
group("g_as", 5.5, 13.6)
RISE("#g_as .li", 5.62)
for i, (w, a) in enumerate((("Association", 8), ("of", 9), ("Asian", 9.8), ("Nations", 10.3))):
    IN(f"#g_as .sub span:nth-child({i + 1})", wt(w, a), 14, .3)
IN("#g_as .cnt", RISE0 - .1, 20, .4)
for i in range(11):
    t = RISE0 + i * RSTEP
    js(f'tl.set("#cn",{{innerHTML:"{i + 1}"}},{t + .12:.3f});')
    sfx("tick", t + .1)
# ---------------------------------------------------------------- 3. India is not in it
HUD.append(f'<div class="hud" id="g_in">{hd(["India?", "<span class=rd>Isme nahi.</span>"], "font-size:150px")}</div>')
group("g_in", 13.66, 15.62)
RISE("#g_in .ln:nth-child(1) .li", 13.7)
RISE("#g_in .ln:nth-child(2) .li", 14.3)
sfx("boom_soft", 14.15)
# ---------------------------------------------------------------- 4. time, paisa, invest (beside the speaker)
# (everything laid over the speaker sits on his chest, y 940-1150: his head moves around the upper frame)
HUD.append('<div class="hud" id="g_tp"><div class="mc h" id="mc1" style="left:80px;top:1010px"><div class="clock"><i class="hh"></i><i class="mh"></i></div>Time</div>'
           '<div class="mc h" id="mc2" style="left:548px;top:1010px"><div class="coin">&#8377;</div>Paisa</div>'
           + hd(["Invest"], "top:968px;font-size:176px;color:var(--saffron)") + "</div>")
group("g_tp", 16.0, 25.0)
POP("#mc1", wt("time", 17))
POP("#mc2", wt("paisa", 17))
js('tl.fromTo("#mc1 .mh",{rotation:0},{rotation:1080,duration:7.4,ease:"none",immediateRender:false},17.5);')
js('tl.fromTo("#mc1 .hh",{rotation:40},{rotation:130,duration:7.4,ease:"none",immediateRender:false},17.5);')
js('tl.fromTo("#mc2 .coin",{rotationY:0},{rotationY:720,duration:1.4,ease:"power2.out",immediateRender:false},18.3);')
OUT("#mc1", wt("invest", 22) - .3, .2)
OUT("#mc2", wt("invest", 22) - .3, .2)
RISE("#g_tp .li", wt("invest", 22))
sfx("tick", 17.48)
sfx("tick", 18.26)
sfx("boom_soft", 23.48)
# ---------------------------------------------------------------- 5. the partnership seal
ring = "India × ASEAN · Comprehensive Strategic Partnership · " * 2
HUD.append(f'<div class="hud" id="g_seal">{kk("India &times; ASEAN")}<div id="sealbg" class="h"></div>'
           '<svg id="seal" viewBox="-380 -380 760 760"><circle class="s1" r="360"/><circle class="s2" r="342"/><circle class="s3" r="262"/>'
           '<path id="sp1" d="M -292 0 A 292 292 0 1 1 292 0 A 292 292 0 1 1 -292 0" fill="none"/>'
           f'<text class="h" id="sealt"><textPath href="#sp1" textLength="1815" lengthAdjust="spacing">{ring.upper()}</textPath></text></svg>'
           '<div id="sealc"><span class="ln"><span class="li h c1">Comprehensive</span></span><span class="ln"><span class="li h c2">Strategic</span></span>'
           '<span class="ln"><span class="li h">Partner</span></span></div>'
           '<div class="chip h" id="sl4" style="left:428px;top:1086px">Since 2022</div></div>')
group("g_seal", 25.1, 29.5)
kick("g_seal", 25.3)
IN("#sealbg", 25.25, 0, .5)
for k, (cls, c) in enumerate((("s1", 2262), ("s2", 2149), ("s3", 1646))):
    js(f'tl.fromTo("#seal .{cls}",{{strokeDasharray:{c},strokeDashoffset:{c}}},{{strokeDashoffset:0,duration:1.1,ease:"power2.inOut",immediateRender:false}},{25.3 + k * .12:.3f});')
js('tl.fromTo("#seal",{rotation:-24,svgOrigin:"0 0"},{rotation:10,duration:4.6,ease:"none",immediateRender:false},25.1);')
IN("#sealt", 25.6, 0, .6)
RISE("#sealc .ln:nth-child(1) .li", wt("comprehensive", 25))
RISE("#sealc .ln:nth-child(2) .li", wt("strategic", 26))
RISE("#sealc .ln:nth-child(3) .li", wt("partner", 27))
POP("#sl4", 28.75)
sfx("line", 25.3)
sfx("tick", 26.5)
sfx("tick", 27.64)
sfx("boom_soft", 28.32)
# ---------------------------------------------------------------- 6. kyun? then the two reasons
HUD.append(f'<div class="hud" id="g_ky">{kk("The question", "top:946px")}{hd(["Kyun?"], "top:984px;font-size:180px;color:var(--saffron)")}</div>')
group("g_ky", 30.2, 32.86)
kick("g_ky", 30.25)
RISE("#g_ky .li", wt("kyun", 29))
sfx("boom", 30.3)
HUD.append(f'<div class="hud" id="g_do">{kk("Kyun?")}{hd(["Do fayde"], "font-size:176px")}'
           '<div class="card h" id="cd1" style="top:560px"><b class="no" style="color:var(--teal)">01</b><div><h3>Desh ke andar</h3><p>India ke liye, internally</p></div></div>'
           '<div class="card h" id="cd2" style="top:800px"><b class="no" style="color:var(--saffron)">02</b><div><h3>World level par</h3><p>Geopolitically, India ki position</p></div></div></div>')
dim_speaker(32.8, 40.5)
group("g_do", 32.9, 39.75)
kick("g_do", 32.95)
RISE("#g_do .li", wt("do", 32.5) - .1)
IN("#cd1", wt("ek", 33.5), 0, .55, -70)
IN("#cd2", wt("doosra", 35.5), 0, .55, -70)
sfx("swish_soft", 32.85)
sfx("tick", 34.24)
sfx("tick", 36.16)
# ---------------------------------------------------------------- chapter 1 kicker
HUD.append(f'<div class="hud" id="g_k1">{kk("01 / Desh ke andar")}</div>')
group("g_k1", 40.0, 73.3)
kick("g_k1", 40.25)
# ---------------------------------------------------------------- 7. the joint statement
bars = "".join(f'<i style="width:{w}%"></i>' for w in (100, 94, 98, 71, 100, 88, 96, 52))
HUD.append('<div class="hud" id="g_doc"><div id="paper" class="h"><div class="ph"><span>ASEAN &ndash; India</span><span>23rd Summit &middot; Manila</span></div>'
           '<h2>Joint<br>Statement</h2><div class="on">on</div>'
           '<div class="hl"><i class="h" id="hl2"></i><span>Cooperation in</span></div><br><div class="hl"><i class="h" id="hl1"></i><span>Disaster Management</span></div>'
           f'<div class="bars">{bars}</div>'
           '<svg class="sig" viewBox="0 0 616 110"><path id="sg1" d="M10 62 C 30 20, 46 88, 66 50 S 96 18, 112 58 S 150 84, 176 40 S 214 66, 250 52"/>'
           '<path id="sg2" d="M366 58 C 384 14, 404 92, 424 44 S 462 26, 478 62 S 520 72, 548 34 S 584 58, 606 48"/>'
           '<line x1="6" y1="80" x2="254" y2="80"/><line x1="362" y1="80" x2="610" y2="80"/><text x="6" y="104">INDIA</text><text x="362" y="104">ASEAN</text></svg>'
           '<div class="stamp h" id="st1" style="right:34px;bottom:150px">Adopted</div></div></div>')
group("g_doc", 40.0, 46.3, .1)
js('tl.fromTo("#paper",{opacity:1,y:1300,rotationX:46,rotationZ:-12,transformPerspective:1700},{y:0,rotationX:15,rotationZ:-3.5,duration:1.0,ease:"power3.out",immediateRender:false},40.2);')
js('tl.to("#paper",{y:-16,rotationZ:-1.8,rotationX:12,duration:4.6,ease:"none"},41.2);')
js('tl.to("#paper",{y:-1500,rotationX:-24,opacity:0,duration:.5,ease:"power2.in"},45.85);')
for k, sg in enumerate(("sg1", "sg2")):
    js(f'tl.fromTo("#{sg}",{{strokeDasharray:330,strokeDashoffset:330}},{{strokeDashoffset:0,duration:.5,ease:"power1.inOut",immediateRender:false}},{wt("deal", 41) + k * .34:.3f});')
js(f'tl.fromTo("#st1",{{opacity:0,scale:2.2,rotation:-24}},{{opacity:1,scale:1,rotation:-11,duration:.3,ease:"power3.in",immediateRender:false}},{wt("adopt", 43):.3f});')
js(f'tl.fromTo("#hl1",{{opacity:.85,scaleX:0}},{{opacity:.85,scaleX:1,duration:.5,ease:"power2.inOut",immediateRender:false}},{wt("disaster", 44):.3f});')
js(f'tl.fromTo("#hl2",{{opacity:.85,scaleX:0}},{{opacity:.85,scaleX:1,duration:.4,ease:"power2.inOut",immediateRender:false}},{wt("cooperation", 45):.3f});')
sfx("swish_soft", 40.3)
sfx("line", 42.3)
sfx("boom_soft", wt("adopt", 43) + .27)
sfx("tick", 44.52)
sfx("trans", 45.9)
# ---------------------------------------------------------------- 8. Bay of Bengal, four states
HUD.append(f'<div class="hud" id="g_bay">{hd(["Bay of Bengal", "<em>Cyclones</em>"], "font-size:124px")}</div>')
group("g_bay", 46.5, 52.3)
RISE("#g_bay .ln:nth-child(1) .li", wt("Bay", 46) - .05)
RISE("#g_bay .ln:nth-child(2) .li", wt("cyclones", 48))
sfx("boom_soft", 48.8)
sfx("amb_wind", 48.6, 56.2)
chips, x = "", 80
ST = [("Andhra Pradesh", 52.3, 244), ("Tamil Nadu", 52.98, 186), ("Odisha", 54.4, 127), ("West Bengal", 55.4, 200)]
for i, (n, t, w) in enumerate(ST):
    chips += f'<div class="chip sm" id="sc{i}" style="left:{x}px;top:470px">{n}</div>'
    x += w + 12
HUD.append(f'<div class="hud" id="g_ec">{hd(["East coast"], "font-size:150px")}{chips}<div class="src" style="top:540px">Real cyclone tracks &middot; NOAA IBTrACS</div></div>')
group("g_ec", 52.3, 56.25)
RISE("#g_ec .li", 52.32)
for i, (n, t, w) in enumerate(ST):
    js(f'tl.fromTo("#sc{i}",{{opacity:0,y:16}},{{opacity:1,y:0,duration:.3,ease:"power3.out",immediateRender:false}},{52.4 + i * .05:.3f});')
    js(f'tl.to("#sc{i}",{{backgroundColor:"#F0484B",borderColor:"#F0484B",duration:.25}},{t + .5:.3f});')
    sfx("line", t)
    sfx("tick", t + .55)
# ---------------------------------------------------------------- 9. the cost (footage)
HUD.append(f'<div class="hud" id="g_loss">{hd(["Jaan.", "Property.", "<span class=rd>Loss.</span>"], "font-size:150px")}</div>')
group("g_loss", 56.5, 59.4)
RISE("#g_loss .ln:nth-child(1) .li", wt("jaan", 56), .4)
RISE("#g_loss .ln:nth-child(2) .li", wt("property", 57), .4)
RISE("#g_loss .ln:nth-child(3) .li", wt("loss", 58), .4)
sfx("amb_howl", 55.9, 58.3, fi=.45)                         # the landfall: storm wind, heavy rain, thunder on the flash
sfx("amb_rain", 56.0, 59.75, fi=.4)
sfx("thunder", 56.72)
sfx("amb_flood", 57.85, 59.75, fi=.2)                       # the flooded street
sfx("thunder_far", 59.22)
# ---------------------------------------------------------------- 10. Philippines + Vietnam, the storm tracks
HUD.append(f'<div class="hud" id="g_pv">{hd(["Philippines", "+ Vietnam"], "font-size:138px")}</div>')
group("g_pv", 62.5, 65.45)
RISE("#g_pv .ln:nth-child(1) .li", wt("Philippines", 62))
RISE("#g_pv .ln:nth-child(2) .li", wt("Vietnam", 63))
sfx("tick", 62.66)
sfx("tick", 63.22)
no = STATS["named_over"]
mx = max(no.values())
rows = ""
for i, (lab, key, col) in enumerate((("Philippines", "philippines", "var(--red)"), ("Vietnam", "vietnam", "var(--red)"), ("India", "india", "var(--saffron)"))):
    rows += (f'<div class="row" style="top:{362 + i * 62}px"><span class="rl h">{lab}</span><i class="rb h" style="width:{no[key] / mx * 520:.0f}px;background:{col}"></i>'
             f'<b class="rn h" id="rn{i}">{no[key]}</b></div>')
HUD.append(f'<div class="hud" id="g_st"><div class="sub h" id="st_t" style="top:312px">Named storms crossing land &middot; {STATS["seasons"][0]}&ndash;26</div>{rows}'
           '<div class="src h" id="st_s" style="top:560px">Source: NOAA IBTrACS storm tracks</div></div>')
group("g_st", 65.5, 69.3)
IN("#st_t", 65.55, 14, .35)
for i, key in enumerate(("philippines", "vietnam", "india")):
    t = 65.75 + i * .28
    IN(f"#g_st .row:nth-of-type({i + 2}) .rl", t, 0, .3, -16)
    js(f'tl.fromTo("#g_st .row:nth-of-type({i + 2}) .rb",{{opacity:1,scaleX:0}},{{opacity:1,scaleX:1,duration:.8,ease:"power3.out",immediateRender:false}},{t:.3f});')
    js(f'tl.fromTo("#rn{i}",{{opacity:1,innerHTML:0}},{{opacity:1,innerHTML:{no[key]},snap:{{innerHTML:1}},duration:.8,ease:"power2.out",immediateRender:false}},{t:.3f});')
    sfx("tick", t)
IN("#st_s", 66.7, 0, .4)
sfx("line", 64.1)
# ---------------------------------------------------------------- 11. ab hoga kya (speaker)
HUD.append(f'<div class="hud" id="g_hk">{kk("Is deal ke baad", "top:946px")}{hd(["Ab hoga <em>kya?</em>"], "top:984px;font-size:164px")}</div>')
group("g_hk", 70.2, 73.3)
kick("g_hk", wt("deal", 69))
RISE("#g_hk .li", wt("hoga", 70) - .25)
sfx("tick", 72.0)
# ---------------------------------------------------------------- 12. prediction, preparation, rescue
steps = "".join(f'<div class="stp" id="s{i + 1}" style="left:{80 + i * 312}px"><i></i><b>0{i + 1}</b>{n}</div>' for i, n in enumerate(("Prediction", "Preparation", "Rescue")))
HUD.append(f'<div class="hud" id="g_step">{steps}</div>')
T1, T2, T3, T4 = wt("prediction", 74), wt("preparation", 78), wt("third", 87), 99.3
group("g_step", 73.7, 99.5)
for i, (a, b) in enumerate(((T1, T2), (T2, T3), (T3, T4))):
    js(f'tl.to("#s{i + 1}",{{color:"#fff",duration:.25}},{a:.3f});')
    js(f'tl.to("#s{i + 1} i",{{scaleX:1,duration:{b - a:.3f},ease:"none"}},{a:.3f});')
    js(f'tl.to("#s{i + 1} i",{{backgroundColor:"#39D0C0",duration:.3}},{b:.3f});')
    sfx("tick", a)
HUD.append(f'<div class="hud" id="g_s1">{hd(["Prediction"], "top:338px;font-size:150px")}<div class="sub h" style="top:486px">Cyclone aane wala hai</div></div>')
group("g_s1", T1 - .05, T2 - .12)
RISE("#g_s1 .li", T1)
IN("#g_s1 .sub", wt("cyclone", 75), 14, .35)
sfx("amb_wind", 74.0, 82.4, g=-3)
HUD.append(f'<div class="hud" id="g_s2">{hd(["Preparation"], "top:338px;font-size:150px")}<div class="sub h" id="p_a" style="top:486px">Door ke villages</div>'
           '<div class="sub h" id="p_b" style="top:486px">Ekdum sea ke paas</div><div class="sub h" id="p_c" style="top:486px">Sabko khaali karana</div></div>')
group("g_s2", T2 - .05, T3 - .2)
RISE("#g_s2 .li", T2)
IN("#p_a", wt("door", 80), 14, .3)
OUT("#p_a", wt("sea", 83) - .3, .2)
IN("#p_b", wt("sea", 83), 14, .3)
OUT("#p_b", wt("khaali", 85.5) - .3, .2)
IN("#p_c", wt("khaali", 85.5), 14, .3)
sfx("amb_sea", 82.3, 85.2, fi=.4)                           # the village on the shore: surf and wind off the sea
sfx("amb_wind", 82.3, 85.2, g=-1)
sfx("line", 85.4)
HUD.append(f'<div class="hud" id="g_s3">{hd(["Rescue"], "top:338px;font-size:150px")}<div class="sub h" id="r_a" style="top:486px">Paani ke beech se</div>'
           '<div class="chip h" id="r_b" style="left:80px;top:476px;border-color:var(--teal);color:var(--teal)">Zinda wapas</div>'
           '<div class="chip h" id="r_c" style="left:80px;top:476px;border-color:var(--saffron);color:var(--saffron)">Damage: minimal</div></div>')
group("g_s3", T3 - .05, 99.2)
RISE("#g_s3 .li", T3)
IN("#r_a", wt("paani", 89), 14, .3)
OUT("#r_a", wt("zinda", 93) - .3, .2)
POP("#r_b", wt("zinda", 93))
OUT("#r_b", wt("minimal", 97) - .3, .2)
POP("#r_c", wt("minimal", 97))
sfx("amb_howl", 86.95, 90.6, fi=.4)                         # the cyclone arrives
sfx("amb_rain", 87.0, 90.65, fi=.4)
sfx("thunder", 87.47)
sfx("thunder", 89.17)
sfx("amb_motor", 90.35, 94.1, fi=.25)                       # the rescue boat under way through the flooded village
sfx("amb_flood", 90.35, 99.7, fi=.3)
sfx("amb_rain_l", 90.4, 96.7, fi=.3)
sfx("amb_idle", 93.85, 96.65, fi=.25)                       # alongside the house: the motor idling, water against the hull
sfx("amb_lap", 93.85, 96.65, fi=.25)
sfx("amb_motor", 96.45, 99.3, g=-2, fi=.25, fo=1.4)         # and in to the shelter
sfx("tick", 94.04)
sfx("tick", 97.58)
HUD.append(f'<div class="hud" id="g_ex">{kk("Saath mein", "top:946px")}{hd(["Joint <em>exercises</em>"], "top:988px;font-size:140px")}</div>')
group("g_ex", 100.2, 103.3)
kick("g_ex", 100.3)
RISE("#g_ex .li", wt("exercises", 100) - .2)
sfx("tick", 100.86)
# ---------------------------------------------------------------- 13. chapter 2
HUD.append(f'<div class="hud" id="g_ch2">{kk("Doosra benefit")}<div class="no2 h">02</div>{hd(["Geopolitics"], "top:780px;font-size:190px")}'
           '<div class="sub h" style="top:974px">World level par India ki position</div></div>')
dim_speaker(103.35, 106.2)
group("g_ch2", 103.45, 105.3)
kick("g_ch2", 103.5)
IN("#g_ch2 .no2", 103.55, 60, .5)
RISE("#g_ch2 .li", 103.95)
IN("#g_ch2 .sub", 104.5, 14, .3)
sfx("boom", 103.5)
HUD.append(f'<div class="hud" id="g_k2">{kk("02 / Geopolitics")}</div>')
group("g_k2", 105.6, 157.2)
kick("g_k2", 105.75)
# ---------------------------------------------------------------- 14. the sea lane
crumbs = "".join(f'<div class="stp" id="b{i + 1}" style="left:{80 + i * 312}px;top:322px"><i></i>{n}</div>' for i, n in enumerate(("Indian Ocean", "Strait of Malacca", "South China Sea")))
HUD.append(f'<div class="hud" id="g_rt">{crumbs}</div>')
group("g_rt", 107.6, 113.1)
B = (wt("Indian", 107.5), wt("Strait", 108), wt("South", 110), 111.9)
for i in range(3):
    js(f'tl.to("#b{i + 1}",{{color:"#fff",duration:.25}},{B[i]:.3f});')
    js(f'tl.to("#b{i + 1} i",{{scaleX:1,duration:{B[i + 1] - B[i]:.3f},ease:"none"}},{B[i]:.3f});')
    sfx("tick", B[i])
sfx("line", 107.9)
sfx("amb_sea", 112.8, 115.45, fi=.4)                        # the container ship in the sea lane
sfx("amb_bow", 112.8, 115.45, fi=.4)
HUD.append(f'<div class="hud" id="g_tr">{hd(["Trade", "route"], "font-size:176px")}<div class="chip h" id="tr_c" style="left:80px;top:660px;border-color:var(--teal);color:var(--teal)">ASEAN nations ke paas</div></div>')
group("g_tr", 113.2, 116.9)
RISE("#g_tr .ln:nth-child(1) .li", wt("trade", 112.5) - .05)
RISE("#g_tr .ln:nth-child(2) .li", wt("trade", 112.5) + .22)
POP("#tr_c", wt("ASEAN", 115))
sfx("horn", 113.35)
sfx("tick", 115.58)
# ---------------------------------------------------------------- 15. South China Sea, the claim
HUD.append(f'<div class="hud" id="g_scs">{hd(["South China", "Sea", "<span class=rd>vs China</span>"], "font-size:128px")}</div>')
group("g_scs", 118.4, 125.9)
RISE("#g_scs .ln:nth-child(1) .li", wt("South", 118) - .05)
RISE("#g_scs .ln:nth-child(2) .li", wt("South", 118) + .25)
RISE("#g_scs .ln:nth-child(3) .li", wt("China", 120.5))
sfx("boom_soft", 121.06)
for t in (122.4, 123.0, 123.6):
    sfx("tick", t)
HUD.append('<div class="hud" id="g_cl"><div class="chip h" id="cl_c" style="left:80px;top:314px;border-color:var(--red);background:var(--red)">China ka claim</div>'
           + hd(["&ldquo;Yeh toh", "hamara hai&rdquo;"], "top:392px;font-size:128px") + "</div>")
group("g_cl", 126.0, 129.5)
POP("#cl_c", wt("China", 125.5))
RISE("#g_cl .ln:nth-child(1) .li", wt("yeh", 127.3))
RISE("#g_cl .ln:nth-child(2) .li", wt("hamara", 127.5))
sfx("line", 125.35)
sfx("boom_soft", 127.12)
# ---------------------------------------------------------------- 16. the table
FL = ["bn", "kh", "id", "la", "my", "mm", "ph", "sg", "th", "vn", "tl"]
seats = ""
for i, c in enumerate(FL):
    a = np.radians(90 + 30 * (i + 1))
    seats += f'<div class="seat h" id="se{i}" style="transform:translate({306 * np.cos(a):.1f}px,{306 * np.sin(a):.1f}px)"><img src="assets/img/flags/{c}.svg" alt=""></div>'
HUD.append(f'<div class="hud" id="g_tb">{hd(["Talks ki table"], "font-size:108px")}<div id="tb"><div class="tbl h"></div><div class="tbr h"></div>{seats}'
           '<div class="rng h" id="rg1" style="transform:translate(0,306px)"></div><div class="rng h" id="rg2" style="transform:translate(0,306px)"></div>'
           '<div class="seat h" id="seat_in"><img src="assets/img/flags/in.svg" alt=""></div>'
           '<div class="tbw c0 h" id="tw0">ASEAN</div><div class="tbw h" id="tw1">Might</div><div class="tbw h" id="tw2" style="font-size:84px">Influence</div></div></div>')
group("g_tb", 129.7, 137.6)
RISE("#g_tb .li", 129.85)
js('tl.fromTo("#tb .tbl",{opacity:0,scale:.7},{opacity:1,scale:1,duration:.6,ease:"power3.out",immediateRender:false},129.8);')
IN("#tb .tbr", 130.1, 0, .5)
IN("#tw0", 130.2, 0, .4)
for i in range(11):
    js(f'tl.fromTo("#se{i}",{{opacity:0}},{{opacity:1,duration:.22,ease:"power2.out",immediateRender:false}},{130.0 + i * .07:.3f});')
TT = wt("talks", 131)
js(f'tl.fromTo("#seat_in",{{opacity:1,x:0,y:760,scale:1.5}},{{opacity:1,x:0,y:306,scale:1,duration:.75,ease:"back.out(1.5)",immediateRender:false}},{TT - .25:.3f});')
for k, (rg, t) in enumerate((("rg1", TT + .45), ("rg2", wt("might", 134.5)), ("rg1", wt("influence", 136)))):
    js(f'tl.fromTo("#{rg}",{{opacity:.9,scale:1}},{{opacity:0,scale:{4.6 + k * .8},duration:1.0,ease:"power2.out",immediateRender:false}},{t:.3f});')
OUT("#tw0", wt("might", 134.5) - .2, .18)
POP("#tw1", wt("might", 134.5))
OUT("#tw1", wt("influence", 136) - .12, .1)
POP("#tw2", wt("influence", 136))
sfx("swish_soft", 129.6)
sfx("boom_soft", TT + .4)
sfx("tick", 135.24)
sfx("tick", 136.34)
# ---------------------------------------------------------------- 17. the policy file
HUD.append('<div class="hud" id="g_pol"><div id="dos" class="h"><div class="tab">Policy file</div><small>India</small>'
           '<h2><span class="ln"><span class="li h">Act <em>East</em></span></span><span class="ln"><span class="li h">Policy</span></span></h2>'
           '<div class="dr h" id="dr1" style="top:470px"><b>01</b><span>Disaster management</span><em class="h" id="ds1">Deal done</em></div>'
           '<div class="dr h" id="dr2" style="top:602px"><b>02</b><span>Maritime cooperation</span><em class="pr h" id="ds2">Proposed</em></div></div></div>')
group("g_pol", 142.2, 150.25, .2)
js('tl.fromTo("#dos",{opacity:1,y:1200,rotationX:40,transformPerspective:1700},{y:0,rotationX:8,duration:.9,ease:"power3.out",immediateRender:false},142.3);')
js('tl.to("#dos",{y:-12,rotationX:5,duration:6.5,ease:"none"},143.2);')
RISE("#dos .ln:nth-child(1) .li", wt("Act", 143) - .08)
RISE("#dos .ln:nth-child(2) .li", wt("Act", 143) + .3)
IN("#dr1", wt("deal", 144), 0, .4, -40)
js(f'tl.fromTo("#ds1",{{opacity:0,scale:2}},{{opacity:1,scale:1,duration:.28,ease:"power3.in",immediateRender:false}},{wt("disaster", 146) + .5:.3f});')
IN("#dr2", wt("doosri", 147), 0, .4, -40)
js(f'tl.fromTo("#ds2",{{opacity:0,scale:2}},{{opacity:1,scale:1,duration:.28,ease:"power3.in",immediateRender:false}},{wt("propose", 147) + .45:.3f});')
sfx("swish_soft", 142.4)
sfx("tick", 143.78)
sfx("boom_soft", wt("disaster", 146) + .75)
sfx("tick", wt("propose", 147) + .7)
# ---------------------------------------------------------------- 18. maritime cooperation (footage)
cks = "".join(f'<div class="ck h" id="ck{i}" style="top:{324 + i * 62}px"><i></i>{n}</div>' for i, n in enumerate(("Coast guards", "Ships", "Coordination", "Seafarers&rsquo; security")))
HUD.append(f'<div class="hud" id="g_mar">{cks}</div>')
group("g_mar", 150.6, 157.1)
for i, (w, a) in enumerate((("coast", 150.5), ("ships", 152), ("coordination", 153), ("seafarers", 154))):
    IN(f"#ck{i}", wt(w, a), 0, .35, -30)
    sfx("tick", wt(w, a))
sfx("amb_sea", 149.95, 157.55, g=-2, fi=.4)                 # the cutters at sea
sfx("amb_bow", 149.95, 157.55, fi=.4)
for t in (152.67, 153.07, 153.37):                          # the three links between the vessels
    sfx("tick", t)
sfx("horn", 155.5)
# ---------------------------------------------------------------- 19. recap (speaker)
HUD.append('<div class="hud" id="g_rc"><div class="rc h" id="rc1" style="top:930px"><b style="color:var(--teal)">01</b><span>Desh ke andar</span><em>Cyclone data + taiyari</em></div>'
           '<div class="rc h" id="rc2" style="top:1046px"><b style="color:var(--saffron)">02</b><span>Indo-Pacific</span><em>Strategic partnership</em></div></div>')
group("g_rc", 161.4, 168.2)
IN("#rc1", wt("Ek", 161), 0, .5, -70)
IN("#rc2", wt("doosra", 163.5), 0, .5, -70)
sfx("tick", 161.44)
sfx("tick", 164.72)
# ---------------------------------------------------------------- 20. close
HUD.append(f'<div class="hud" id="g_end">{kk("India&rsquo;s")}{hd(["Act <em>East</em>", "Policy"], "font-size:190px")}'
           '<div class="chip h" id="en_c" style="left:80px;top:680px">+ ASEAN Summit</div></div>')
group("g_end", 168.7, 172.75)
kick("g_end", 169.6)
RISE("#g_end .ln:nth-child(1) .li", wt("Act", 169) - .1)
RISE("#g_end .ln:nth-child(2) .li", wt("Act", 169) + .3)
POP("#en_c", 171.75)
sfx("line", 169.0)
sfx("boom_soft", 170.78)
HUD.append('<div class="hud" id="g_jh"><div id="sweep" class="h"></div><div id="tri"><i class="h" style="top:0;background:#FF9933"></i><i class="h" style="top:6px;background:#fff"></i>'
           '<i class="h" style="top:12px;background:#138808"></i></div></div>')
show("#g_jh", 172.95)
js('tl.fromTo("#sweep",{opacity:1,x:0},{opacity:1,x:2700,duration:.95,ease:"power2.inOut",immediateRender:false},173.0);')
for i in range(3):
    js(f'tl.fromTo("#tri i:nth-child({i + 1})",{{opacity:1,scaleX:0}},{{opacity:1,scaleX:1,duration:.5,ease:"power3.out",immediateRender:false}},{173.05 + i * .07:.3f});')
sfx("boom", 173.0)
sfx("boom_soft", 0.0)

# ---------------------------------------------------------------- captions: upcoming words dim, spoken words full, key phrase saffron
cap_html = []
for c in CAPS:
    key = set(c["key"])
    lines = "".join("<div>" + " ".join(f'<span id="w{i}">{WORDS[i]["w"]}</span>' for i in ln) + "</div>" for ln in c["lines"])
    cap_html.append(f'<div class="cp" id="c{c["i"]}">{lines}</div>')
    js(f'tl.fromTo("#c{c["i"]}",{{opacity:0,y:14}},{{opacity:1,y:0,duration:.14,ease:"power2.out",immediateRender:false}},{c["t0"]:.3f});')
    js(f'tl.set("#c{c["i"]}",{{opacity:0}},{c["t1"]:.3f});')
    for ln in c["lines"]:
        for i in ln:
            col = "#FFA23A" if i in key else "#FFFFFF"
            js(f'tl.to("#w{i}",{{color:"{col}",duration:.09,ease:"none"}},{max(c["t0"], WORDS[i]["t0"] - .03):.3f});')

# ---------------------------------------------------------------- grain tile
gp = os.path.join(ROOT, "assets", "img", "grain.png")
if not os.path.exists(gp):
    rng = np.random.default_rng(7)
    Image.fromarray(np.clip(rng.normal(128, 46, (512, 512)), 0, 255).astype(np.uint8), "L").save(gp)



def page(seg=None):
    """The whole film, or one stretch of it (t0, t1) as its own page: the same timeline, scrubbed from t0 to t1."""
    t0, t1 = seg or (0, DUR)
    vids = []
    for i, (n, a, d) in enumerate(CLIPS):
        s0, s1 = max(a, t0), min(a + d, t1)
        v = "" if s1 <= s0 else (f'<video id="v_{n}" src="assets/video/s3_{n}.mp4" data-start="{s0 - t0:.2f}" data-duration="{s1 - s0:.2f}" data-media-start="{s0 - a:.2f}" '
                                 f'data-track-index="{i + 2}" muted playsinline></video>')
        vids.append(f'<div class="layer fw" id="f_{n}">{v}</div>\n      ')
    videos = "".join(vids)
    reg = ('window.__timelines["main"] = tl;' if not seg else
           f'const px = {{ get t() {{ return tl.time(); }}, set t(v) {{ tl.time(v, false); }} }}, seg = gsap.timeline({{paused: true}});\n'
           f'      seg.fromTo(px, {{t: {t0}}}, {{t: {t1}, duration: {t1 - t0:.3f}, ease: "none", immediateRender: true}}, 0);\n'
           f'      window.__timelines["main"] = seg;')
    return f"""<!doctype html>
<html lang="en" data-resolution="portrait">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=1080, height=1920" />
    <title>ActEast explainer 9x16</title>
    <link rel="stylesheet" href="assets/css/style.css" />
    <script src="assets/vendor/gsap.min.js"></script>
    <script src="assets/data/geo.js"></script>
    <script>window.AE = {json.dumps({"gw": GLOBE_ON, "rise0": RISE0, "riseStep": RSTEP})}; window.__SEG_T0 = {t0};</script>
    <script type="importmap">{{"imports": {{"three": "./assets/vendor/three/three.module.min.js", "three/addons/": "./assets/vendor/three/addons/"}}}}</script>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{t1 - t0:.2f}" data-fps="30" data-width="1080" data-height="1920">
      <div class="layer" id="sp"><video id="spv" src="assets/video/speaker.mp4" data-start="0" data-duration="{t1 - t0:.2f}" data-media-start="{t0:.2f}" data-track-index="1" muted playsinline></video><div id="spdim"></div></div>
      <div class="layer" id="gw"><canvas id="gl" width="1080" height="1920"></canvas><div id="gshade"></div><div id="gl-labels"></div></div>
      {videos}<div id="shade"></div>
      <div id="vig"></div>
      <div id="grain"></div>
      {chr(10).join("      " + h for h in HUD).strip()}
      <div id="caps">{"".join(cap_html)}</div>
    </div>
    <script>
      window.__timelines = window.__timelines || {{}};
      const tl = gsap.timeline({{paused: true}});
      const IN = (s, t, y = 34, d = .5, x = 0) => tl.fromTo(s, {{opacity: 0, y: y, x: x}}, {{opacity: 1, y: 0, x: 0, duration: d, ease: "power3.out", immediateRender: false}}, t);
      const OUT = (s, t, d = .28) => tl.to(s, {{opacity: 0, duration: d, ease: "power2.in"}}, t);
      const RISE = (s, t, d = .62) => tl.fromTo(s, {{opacity: 1, yPercent: 112}}, {{opacity: 1, yPercent: 0, duration: d, ease: "expo.out", immediateRender: false}}, t);
      const POP = (s, t) => tl.fromTo(s, {{opacity: 0, scale: .6}}, {{opacity: 1, scale: 1, duration: .42, ease: "back.out(1.9)", immediateRender: false}}, t);
      const DRAW = (s, t, d = .55) => tl.fromTo(s, {{opacity: 1, scaleX: 0}}, {{opacity: 1, scaleX: 1, duration: d, ease: "power3.inOut", immediateRender: false}}, t);
      {chr(10).join("      " + j for j in JS).strip()}
      tl.set({{}}, {{}}, {DUR:.2f});
      {reg}
    </script>
    <script type="module" src="assets/js/scene.js"></script>
  </body>
</html>
"""


open(os.path.join(ROOT, "index.html"), "w").write(page())
for k, a, b in SEGS:
    open(os.path.join(ROOT, f"seg_{k}.html"), "w").write(page((a, b)))
SFX.sort(key=lambda e: e["t"])
json.dump(SFX, open(os.path.join(ROOT, "plan", "sfx_events.json"), "w"), indent=0)
print(f"wrote index.html ({DUR} s, {len(CAPS)} captions, {len(HUD)} HUD groups, {len(JS)} timeline calls) and {len(SFX)} sound cues")
