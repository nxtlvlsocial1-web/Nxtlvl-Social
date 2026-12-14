"""Creator Reset 2027, Day 1 of 20: "5 Instagram rules you missed this year" (Creedom reels PDF, reel 1).

Brand look, safe zones, captions and scene list follow the PDF editor prompt. Changes, agreed with the owner:
- voiceover: ElevenLabs Jessica (Nota2 is out), generated at native speed 1.2 to fit 25 s; used as generated.
- Monument Extended is a Pangram trial licence (personal use only), so small labels use Poppins SemiBold, tracked wide.
- scene times follow the voiceover (PDF: "time every scene to it"); total length stays 25.0 s.
Writes index.html and plan/sfx_events.json.
"""
import json
import math
import pathlib
import random

P = pathlib.Path(__file__).resolve().parent.parent
WORDS = json.loads((P / "plan/words.json").read_text())
DUR = 25.0
BG, WHITE, GREY, ACC = "#0E0E10", "#FFFFFF", "#A1A1AA", "#FF4D2E"

SCRIPT = ("Instagram changed five rules this year, and most creators missed number five. "
          "One, five hashtags max. Two, Reels get ranked in a row, so series win. Three, reposted Reels can get flagged. "
          "Four, Edits runs on desktop, Mac only. Five, realistic AI visuals with no AI label stop getting recommended. "
          "Comment RESET for my 2027 checklist. Day two, tomorrow.").split()
assert len(SCRIPT) == len(WORDS), (len(SCRIPT), len(WORDS))


def W(word, nth=0):
    """Start time of the nth spoken word that begins with `word` (case-insensitive)."""
    hits = [w["s"] for w in WORDS if w["w"].lower().strip(",.!?").startswith(word.lower())]
    return hits[nth]


# scene starts, locked to the voiceover
S2, S3, S4 = W("one") - 0.08, W("two") - 0.08, W("three") - 0.08
S5, S6, S7 = W("four") - 0.08, W("five", 3) - 0.08, W("comment") - 0.08

TL, SFX, EARLY = [], [], {}


def js(d):
    return "{" + ", ".join(f"{k}: {json.dumps(v) if isinstance(v, str) else v}" for k, v in d.items()) + "}"


def _rec(sel, props, t, kind):
    for k, v in props.items():
        if (sel, k) not in EARLY or t < EARLY[(sel, k)][0]:
            EARLY[(sel, k)] = (t, kind, v)


def to(sel, frm, too, t, d, ease="power3.out", pre=True):
    TL.append(f'tl.fromTo("{sel}", {js(frm)}, {{...{js(too)}, duration: {d:.3f}, ease: "{ease}", immediateRender: false}}, {t:.3f});')
    if pre:
        _rec(sel, frm, t, "from")


def st(sel, props, t):
    TL.append(f'tl.set("{sel}", {js(props)}, {max(0, t):.3f});')
    _rec(sel, props, t, "set")


def sfx(kind, t, gain=0.0):
    SFX.append({"kind": kind, "t": round(max(0, t), 3), "gain": gain})


def show(sel, t): st(sel, {"opacity": 1}, t)
def hide(sel, t): st(sel, {"opacity": 0}, t)


def enter(sel, t, y=40, d=0.32, ease="power3.out"):
    to(sel, {"opacity": 0, "y": y}, {"opacity": 1, "y": 0}, t, d, ease)


def punch(sel, t):
    to(sel, {"scale": 1.03}, {"scale": 1}, t, 0.3, "power2.out")


def shake(t, amp=4, dur=0.24):
    for k in range(8):
        a = amp * (1 - k / 8)
        st("#cam", {"x": round(a * math.sin(k * 2.4), 1), "y": round(a * math.cos(k * 1.9), 1)}, t + k * dur / 8)
    st("#cam", {"x": 0, "y": 0}, t + dur)


H = []


def scene(id_, html, t0, t1):
    H.append(f'<div class="sc" id="{id_}">{html}</div>')
    show(f"#{id_}", t0); hide(f"#{id_}", t1)


def title(id_, num, text, y=400, size=104, sub=None):
    s = f'<div class="ttl" id="{id_}" style="top:{y}px;font-size:{size}px"><span class="acc">{num}</span> {text}</div>'
    if sub:
        s += f'<div class="sub" id="{id_}s" style="top:{y + size + 6}px">{sub}</div>'
    return s


# ================================================================== S1 hook (0 -> S2)
scene("s1", '<div id="big5">5</div>'
      '<div class="ttl" id="h1" style="top:900px;font-size:150px"><span id="hw1">RULES</span> <span id="hw2">YOU</span> <span id="hw3" class="acc">MISSED</span></div>'
      '<i id="u5"></i>', 0, S2)
to("#big5", {"scale": 1.4, "opacity": 1}, {"scale": 1, "opacity": 1}, 0, 0.32, "expo.out")
shake(0.04, 4)
sfx("es_boom", 0, -4); sfx("es_swish", 0.3, -10)
for k, t in enumerate((0.18, 0.42, 0.66)):
    to(f"#hw{k + 1}", {"opacity": 0, "y": 30}, {"opacity": 1, "y": 0}, t, 0.25, "power3.out")
to("#u5", {"scaleX": 0}, {"scaleX": 1}, W("missed") - 0.05, 0.35, "power3.out")
punch("#big5", W("five", 1))
sfx("es_glasspop", W("five", 1), -10)

# ================================================================== S2 rule 1: 20 hashtags -> 5
tags = ["#reels", "#viral", "#fyp", "#explore", "#creator", "#trending", "#instagood", "#reelsdaily", "#growth", "#tips",
        "#contentcreator", "#reelsinstagram", "#explorepage", "#instadaily", "#foryou", "#reelitfeelit", "#creatortips",
        "#socialmedia", "#instagramtips", "#reach"]
KEEP = [10, 16, 18, 1, 8]                            # the 5 that stay
rr = random.Random(4)
pos = []
for i in range(20):
    col, row = i % 3, i // 3
    pos.append((64 + col * 300 + rr.randint(-8, 8), 530 + row * 72 + rr.randint(-6, 6)))
pills = "".join(f'<b class="pill" id="pl{i}" style="left:{x}px;top:{y}px">{tags[i]}</b>' for i, (x, y) in enumerate(pos))
scene("s2", title("t2", "1.", "MAX 5 HASHTAGS") + pills + '<div id="cnt2"><b id="c2v">20</b><small>TAGS</small></div>', S2, S3)
enter("#t2", S2, 30, 0.28); punch("#t2", W("hashtags"))
for i in range(20):
    to(f"#pl{i}", {"opacity": 0, "scale": 0.4}, {"opacity": 1, "scale": 1}, S2 + 0.02 * i, 0.25, "back.out(2)")
gone = [i for i in range(20) if i not in KEEP]
t_pop0, t_pop1 = S2 + 0.55, S3 - 0.75
for n, i in enumerate(gone):
    t = t_pop0 + (t_pop1 - t_pop0) * n / (len(gone) - 1)
    to(f"#pl{i}", {"opacity": 1, "scale": 1}, {"opacity": 0, "scale": 0.2}, t, 0.12, "power2.in")
    st("#c2v", {"textContent": str(19 - n)}, t)
    sfx("click", t, -2 if n % 2 else -4)
sfx("es_glasspop", t_pop1, -6)
for n, i in enumerate(KEEP):                         # the five line up
    x0, y0 = pos[i]
    to(f"#pl{i}", {"x": 0, "y": 0}, {"x": 400 - x0, "y": 560 + n * 92 - y0}, t_pop1 + 0.05, 0.4, "power3.inOut")
    st(f"#pl{i}", {"borderColor": ACC}, t_pop1 + 0.3)
st("#c2v", {"color": ACC}, t_pop1)
punch("#cnt2", t_pop1)

# ================================================================== S3 rule 2: dominoes
cards = "".join(f'<div class="rc" id="rc{i}" style="left:{96 + i * 168}px"><i></i><i></i><i></i></div>' for i in range(5))
scene("s3", title("t3", "2.", "REELS ARE RANKED", sub="IN A ROW") + cards +
      f'<div class="stamp" id="sw3">SERIES WIN</div>', S3, S4)
enter("#t3", S3, 30, 0.28); enter("#t3s", S3 + 0.12, 20, 0.25)
for i in range(5):
    to(f"#rc{i}", {"opacity": 0, "y": 60}, {"opacity": 1, "y": 0}, S3 + 0.05 * i, 0.3, "power3.out")
tip0 = W("row") - 0.1
for i in range(5):
    t = tip0 + i * 0.16
    to(f"#rc{i}", {"rotation": 0}, {"rotation": 62}, t, 0.3, "power2.in")
    sfx(f"domino{i % 4}", t + 0.26, -2)
to("#sw3", {"opacity": 0, "scale": 1.6, "rotation": -14}, {"opacity": 1, "scale": 1, "rotation": -6}, W("series") - 0.1, 0.2, "power4.in")
sfx("es_rstamp", W("series") + 0.08, -4)

# ================================================================== S4 rule 3: reposted -> flagged
scene("s4", title("t4", "3.", "REPOSTS GET FLAGGED") +
      '<div class="rc big" id="rpc"><i></i><i></i><i></i><span class="play"></span></div>'
      '<div class="stamp" id="rp4">REPOSTED</div>'
      '<div id="flag4"><i class="pole"></i><i class="cloth"></i></div>', S4, S5)
enter("#t4", S4, 30, 0.28)
to("#rpc", {"opacity": 0, "scale": 0.8}, {"opacity": 1, "scale": 1}, S4 + 0.05, 0.32, "back.out(1.6)")
to("#rp4", {"opacity": 0, "scale": 1.8, "rotation": -18}, {"opacity": 1, "scale": 1, "rotation": -9}, W("reposted") - 0.05, 0.18, "power4.in")
sfx("es_rstamp", W("reposted") + 0.12, -2); shake(W("reposted") + 0.12, 4)
to("#flag4", {"opacity": 0, "y": 60, "scale": 0.5}, {"opacity": 1, "y": 0, "scale": 1}, W("flagged") - 0.12, 0.3, "back.out(2)")
sfx("flag", W("flagged") - 0.1, -6)
to("#rpc", {"filter": "grayscale(0) brightness(1)"}, {"filter": "grayscale(1) brightness(0.55)"}, W("flagged"), 0.4, "power2.out")
punch("#t4", W("flagged"))

# ================================================================== S5 rule 4: a laptop opens
scene("s5", title("t5", "4.", "EDITS ON DESKTOP") +
      '<div id="lap"><div id="lid"><div id="scr5"><b>EDITS</b><span>DESKTOP</span></div></div><i id="base"></i></div>'
      '<div class="tagpill" id="mac5">MAC ONLY</div>', S5, S6)
enter("#t5", S5, 30, 0.28)
to("#lid", {"rotationX": -88}, {"rotationX": 0}, S5 + 0.15, 0.55, "power3.out")
to("#lap", {"opacity": 0, "y": 40}, {"opacity": 1, "y": 0}, S5 + 0.05, 0.3, "power3.out")
sfx("es_whoosh_tech", S5 + 0.12, -10)
to("#scr5", {"opacity": 0}, {"opacity": 1}, S5 + 0.6, 0.25, "power2.out")
to("#mac5", {"opacity": 0, "y": -140, "scale": 0.9}, {"opacity": 1, "y": 0, "scale": 1}, W("mac") - 0.12, 0.32, "back.out(2.2)")
sfx("click", W("mac") + 0.12, 0); punch("#t5", W("mac"))

# ================================================================== S6 rule 5 (the twist, slower)
graph = ('<svg id="gr6" viewBox="0 0 760 220"><path d="M10 200 L750 200" stroke="#3a3a40" stroke-width="4"/>'
         f'<path id="gl6" d="M10 120 C120 100 220 70 330 60 C400 55 430 58 470 60 C520 150 600 190 750 196" stroke="{ACC}" stroke-width="10" fill="none" '
         'pathLength="1" style="stroke-dasharray:1;stroke-dashoffset:1" stroke-linecap="round"/>'
         '<path id="gl6b" d="M470 60 C560 52 660 40 750 18" stroke="#FFFFFF" stroke-width="10" fill="none" pathLength="1" '
         'style="stroke-dasharray:1;stroke-dashoffset:1" stroke-linecap="round"/>'
         '<text x="10" y="30" class="gl">REACH</text></svg>')
scene("s6", title("t6", "5.", "NO AI LABEL = NO REACH", size=92) +
      '<div id="ph6"><div id="phi"></div><small id="phc">AI-MADE PHOTO</small></div>'
      '<div class="tagpill" id="ail6">AI LABEL</div>' + graph +
      '<div class="tagpill red" id="nr6">NOT RECOMMENDED</div>', S6, S7)
enter("#t6", S6, 30, 0.35)
to("#ph6", {"opacity": 0, "scale": 0.92}, {"opacity": 1, "scale": 1}, S6 + 0.1, 0.45, "power3.out")
sfx("es_riser", S6 + 0.1, -10)
tnr = W("no") - 0.05
to("#nr6", {"opacity": 0, "scale": 1.6}, {"opacity": 1, "scale": 1}, tnr, 0.2, "power4.in")
sfx("es_boom", tnr + 0.12, -8); shake(tnr + 0.12, 3)
to("#ph6", {"filter": "grayscale(0)"}, {"filter": "grayscale(1)"}, tnr, 0.35, "power2.out")
tai = W("recommended") - 0.15
to("#gl6", {"strokeDashoffset": 1}, {"strokeDashoffset": 0}, S6 + 0.25, tnr - S6 - 0.1, "power1.inOut")
to("#gl6b", {"strokeDashoffset": 1}, {"strokeDashoffset": 0}, tai + 0.05, 0.45, "power2.out")
to("#gl6", {"opacity": 1}, {"opacity": 0.25}, tai + 0.05, 0.3, "power2.out")
to("#ail6", {"opacity": 0, "scale": 1.7, "rotation": 10}, {"opacity": 1, "scale": 1, "rotation": 4}, tai, 0.2, "power4.in")
sfx("rev_whoosh", tai - 0.25, -8)
to("#ph6", {"filter": "grayscale(1)"}, {"filter": "grayscale(0)"}, tai + 0.05, 0.35, "power2.out")
hide("#nr6", tai + 0.05)
punch("#t6", tai)

# ================================================================== S7 end card (no captions)
scene("s7", '<div id="cmt7">COMMENT</div><div id="box7"><b>RESET</b></div>'
      '<div id="bub7"><i></i></div>'
      '<div id="dm7">I\'ll DM you my 2027 checklist</div><div id="nx7">Day 2 tomorrow: build your own Wrapped</div>', S7, DUR + 1)
enter("#cmt7", S7, 20, 0.25)
to("#box7", {"opacity": 0, "scale": 0.7}, {"opacity": 1, "scale": 1}, W("reset") - 0.1, 0.3, "back.out(1.8)")
to("#box7", {"scale": 1}, {"scale": 1.05}, W("reset") + 0.5, 0.22, "power2.out")
to("#box7", {"scale": 1.05}, {"scale": 1}, W("reset") + 0.72, 0.3, "power2.inOut")
sfx("es_glasspop", W("reset") - 0.05, -4)
to("#bub7", {"opacity": 0, "y": 80, "scale": 0.4}, {"opacity": 1, "y": 0, "scale": 1}, W("reset") + 0.25, 0.4, "back.out(2.5)")
enter("#dm7", W("checklist") - 0.3, 24, 0.3); sfx("es_success", W("checklist") - 0.25, -12)
enter("#nx7", W("day") - 0.05, 16, 0.3)

# series tag on every scene
H.append('<div id="tag"><i></i>RESET · DAY 01/20</div>')

# ================================================================== captions: word by word, Poppins Bold 58, y 1320, none on the end card
caps, CAPT = [], []
cw = [(SCRIPT[i], WORDS[i]["s"], WORDS[i]["e"]) for i in range(len(WORDS)) if WORDS[i]["s"] < S7 - 0.05]
chunks, cur = [], []
for i, (w, s, e) in enumerate(cw):
    cur.append(i)
    if len(cur) == 4 or (len(cur) >= 2 and w[-1] in ",.!?") or sum(len(cw[j][0]) for j in cur) > 20:
        chunks.append(cur); cur = []
if cur:
    chunks.append(cur)
for n, ch in enumerate(chunks):
    cid = f"cp{n}"
    caps.append(f'<div class="cap" id="{cid}">' + " ".join(f'<span id="{cid}w{a}">{cw[i][0].strip(",.!?")}</span>' for a, i in enumerate(ch)) + "</div>")
    t0 = cw[ch[0]][1] - 0.04
    t1 = cw[ch[-1] + 1][1] - 0.04 if ch[-1] + 1 < len(cw) else min(S7 - 0.06, cw[ch[-1]][2] + 0.3)
    CAPT.append([cid, t0, t1])
    for a, i in enumerate(ch):
        we = cw[i + 1][1] if i + 1 < len(cw) else cw[i][2] + 0.25
        st(f"#{cid}w{a}", {"color": ACC}, cw[i][1])
        st(f"#{cid}w{a}", {"color": WHITE}, we)
for k, (cid, t0, t1) in enumerate(CAPT):
    if k + 1 < len(CAPT):
        t1 = min(t1, CAPT[k + 1][1] - 0.01)
    show(f"#{cid}", t0); hide(f"#{cid}", min(t1, S7 - 0.06))

# film grain (3%) boils at 12 fps
for k in range(int(DUR * 12)):
    st("#grain", {"backgroundPosition": f"{random.Random(k).randint(0, 400)}px {random.Random(k + 99).randint(0, 400)}px"}, k / 12)

CSS = f"""
@font-face {{ font-family: Bebas; src: url("assets/fonts/BebasNeue.otf"); }}
@font-face {{ font-family: Poppins; font-weight: 400; src: url("assets/fonts/Poppins-Regular.ttf"); }}
@font-face {{ font-family: Poppins; font-weight: 600; src: url("assets/fonts/Poppins-SemiBold.ttf"); }}
@font-face {{ font-family: Poppins; font-weight: 700; src: url("assets/fonts/Poppins-Bold.ttf"); }}
* {{ margin: 0; padding: 0; box-sizing: border-box; }}
html, body {{ width: 1080px; height: 1920px; overflow: hidden; background: {BG}; }}
#root {{ position: relative; width: 1080px; height: 1920px; overflow: hidden; background: {BG}; color: {WHITE}; font-family: Poppins; }}
#cam {{ position: absolute; inset: 0; }}
.sc {{ position: absolute; inset: 0; opacity: 0; }}
#s1 {{ opacity: 1; }}
.acc {{ color: {ACC}; }}
#tag {{ position: absolute; left: 64px; top: 220px; font: 600 26px Poppins; letter-spacing: 4px; color: rgba(255,255,255,.8); z-index: 20; display: flex; align-items: center; gap: 14px; }}
#tag i {{ width: 12px; height: 12px; border-radius: 50%; background: {ACC}; }}
.ttl {{ position: absolute; left: 64px; right: 140px; font-family: Bebas; line-height: 1; letter-spacing: .01em; transform-origin: 0 50%; }}
.sub {{ position: absolute; left: 64px; right: 140px; font: 600 44px Poppins; color: {GREY}; letter-spacing: 2px; }}
#big5 {{ position: absolute; left: 0; right: 0; top: 250px; text-align: center; font: 640px Bebas; line-height: 1; color: {ACC}; transform-origin: 50% 55%; }}
#h1 {{ left: 64px; right: 64px; text-align: center; transform-origin: 50% 50%; }}
#u5 {{ position: absolute; left: 626px; top: 1036px; width: 347px; height: 12px; background: {ACC}; transform-origin: 0 50%; }}
.pill {{ position: absolute; font: 600 28px Poppins; color: {WHITE}; background: #1c1c20; border: 2px solid #2e2e34; border-radius: 40px; padding: 8px 20px; white-space: nowrap; opacity: 0; }}
#cnt2 {{ position: absolute; left: 64px; top: 1080px; display: flex; align-items: baseline; gap: 14px; }}
#cnt2 b {{ font: 120px Bebas; color: {WHITE}; line-height: 1; }}
#cnt2 small {{ font: 600 30px Poppins; color: {GREY}; letter-spacing: 3px; }}
.rc {{ position: absolute; top: 700px; width: 150px; height: 266px; border-radius: 20px; background: #1c1c22; border: 2px solid #33333a; transform-origin: 100% 100%; overflow: hidden; opacity: 0; }}
.rc i {{ position: absolute; left: 16px; height: 10px; border-radius: 5px; background: #3a3a42; }}
.rc i:nth-child(1) {{ top: 186px; width: 90px; }} .rc i:nth-child(2) {{ top: 206px; width: 110px; }} .rc i:nth-child(3) {{ top: 226px; width: 70px; }}
.rc.big {{ left: 300px; top: 560px; width: 300px; height: 533px; border-radius: 34px; transform-origin: 50% 50%; background: linear-gradient(160deg,#26262e,#18181c); }}
.rc.big i {{ left: 28px; height: 16px; border-radius: 8px; }}
.rc.big i:nth-child(1) {{ top: 400px; width: 180px; }} .rc.big i:nth-child(2) {{ top: 432px; width: 220px; }} .rc.big i:nth-child(3) {{ top: 464px; width: 140px; }}
.play {{ position: absolute; left: 120px; top: 200px; width: 0; height: 0; border-left: 70px solid #4a4a52; border-top: 44px solid transparent; border-bottom: 44px solid transparent; }}
.stamp {{ position: absolute; font: 84px Bebas; color: {ACC}; border: 8px solid {ACC}; border-radius: 14px; padding: 6px 26px 0; letter-spacing: .04em; opacity: 0; white-space: nowrap; }}
#sw3 {{ left: 280px; top: 1040px; }}
#rp4 {{ left: 250px; top: 760px; z-index: 5; background: rgba(14,14,16,.6); }}
#flag4 {{ position: absolute; left: 640px; top: 590px; width: 150px; height: 220px; opacity: 0; }}
#flag4 .pole {{ position: absolute; left: 10px; top: 0; width: 10px; height: 220px; border-radius: 5px; background: #d8d8dc; }}
#flag4 .cloth {{ position: absolute; left: 20px; top: 6px; width: 120px; height: 80px; background: {ACC}; clip-path: polygon(0 0, 100% 0, 78% 50%, 100% 100%, 0 100%); }}
#lap {{ position: absolute; left: 190px; top: 600px; width: 700px; height: 470px; perspective: 1200px; opacity: 0; }}
#lid {{ position: absolute; left: 60px; top: 0; width: 580px; height: 380px; border: 8px solid {WHITE}; border-radius: 22px; transform-origin: 50% 100%; background: #141418; }}
#scr5 {{ position: absolute; inset: 28px; border-radius: 10px; background: #1d1d23; display: flex; flex-direction: column; align-items: center; justify-content: center; gap: 6px; opacity: 0; }}
#scr5 b {{ font: 110px Bebas; line-height: 1; color: {WHITE}; }}
#scr5 span {{ font: 600 30px Poppins; letter-spacing: 8px; color: {GREY}; }}
#base {{ position: absolute; left: 0; top: 380px; width: 700px; height: 34px; border: 8px solid {WHITE}; border-radius: 6px 6px 30px 30px; }}
.tagpill {{ position: absolute; font: 700 40px Poppins; color: {BG}; background: {WHITE}; border-radius: 40px; padding: 14px 34px; letter-spacing: 1px; opacity: 0; white-space: nowrap; }}
.tagpill.red {{ background: {ACC}; color: {WHITE}; }}
#mac5 {{ left: 380px; top: 1110px; background: {ACC}; color: {WHITE}; }}
#ph6 {{ position: absolute; left: 200px; top: 540px; width: 620px; height: 380px; border-radius: 26px; overflow: hidden; opacity: 0; border: 3px solid #2e2e34; }}
#phi {{ position: absolute; inset: 0; background: url(assets/img/d01_ai_photo.png) center/cover, linear-gradient(170deg, #f2b47a 0%, #e07a5a 40%, #6a3e5e 70%, #2a2440 100%); }}
#phc {{ position: absolute; left: 18px; bottom: 14px; font: 600 22px Poppins; letter-spacing: 3px; color: rgba(255,255,255,.75); }}
#ail6 {{ left: 610px; top: 520px; font-size: 30px; padding: 10px 24px; z-index: 5; }}
#gr6 {{ position: absolute; left: 160px; top: 960px; width: 760px; height: 220px; }}
.gl {{ font: 600 22px Poppins; fill: {GREY}; letter-spacing: 4px; }}
#nr6 {{ left: 260px; top: 1000px; z-index: 6; }}
#cmt7 {{ position: absolute; left: 0; right: 0; top: 520px; text-align: center; font: 600 44px Poppins; letter-spacing: 10px; color: {WHITE}; opacity: 0; }}
#box7 {{ position: absolute; left: 190px; top: 600px; width: 700px; height: 300px; border: 6px solid {ACC}; border-radius: 30px; display: flex; align-items: center; justify-content: center; opacity: 0; }}
#box7 b {{ font: 260px Bebas; color: {ACC}; line-height: 1; padding-top: 24px; }}
#bub7 {{ position: absolute; left: 820px; top: 560px; width: 96px; height: 80px; background: {WHITE}; border-radius: 26px; opacity: 0; z-index: 3; }}
#bub7 i {{ position: absolute; left: 18px; bottom: -18px; width: 0; height: 0; border-top: 22px solid {WHITE}; border-right: 26px solid transparent; }}
#dm7 {{ position: absolute; left: 64px; right: 140px; top: 960px; text-align: center; font: 600 40px Poppins; color: {WHITE}; opacity: 0; padding-left: 76px; }}
#nx7 {{ position: absolute; left: 64px; right: 140px; top: 1040px; text-align: center; font: 400 30px Poppins; color: {GREY}; opacity: 0; padding-left: 76px; }}
.cap {{ position: absolute; left: 64px; right: 140px; top: 1270px; text-align: center; font: 700 58px Poppins; line-height: 1.15; color: {WHITE};
  text-shadow: 0 4px 16px rgba(0,0,0,.6); opacity: 0; padding-left: 76px; }}
.cap span {{ display: inline-block; }}
#grain {{ position: absolute; inset: -100px; background-image: url("data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' width='300' height='300'><filter id='n'><feTurbulence type='fractalNoise' baseFrequency='.9' numOctaves='2' stitchTiles='stitch'/></filter><rect width='300' height='300' filter='url(%23n)'/></svg>");
  opacity: .03; mix-blend-mode: screen; pointer-events: none; z-index: 30; }}
#vig {{ position: absolute; inset: 0; background: radial-gradient(85% 65% at 50% 48%, rgba(0,0,0,0) 55%, rgba(0,0,0,.55) 100%); z-index: 29; pointer-events: none; }}
"""

html = f"""<!doctype html>
<html lang="en" data-resolution="portrait">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=1080, height=1920" />
<title>RESET Day 1: 5 Instagram rules you missed 9x16</title>
<script src="assets/vendor/gsap.min.js"></script>
<style>{CSS}</style>
</head>
<body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{DUR:.2f}" data-fps="30" data-width="1080" data-height="1920">
  <div id="cam">{"".join(H)}</div>
  {"".join(caps)}
  <div id="vig"></div><div id="grain"></div>
</div>
<script>
window.__timelines = window.__timelines || {{}};
const tl = gsap.timeline({{paused: true}});
{chr(10).join(TL)}
tl.set({{}}, {{}}, {DUR:.2f});
{chr(10).join(f'gsap.set("{s}", {{{k}: {json.dumps(v) if isinstance(v, str) else v}}});' for (s, k), (t, kind, v) in sorted(EARLY.items()) if kind == "from")}
window.__timelines["main"] = tl;
</script>
</body>
</html>
"""
(P / "index.html").write_text(html)
(P / "plan/sfx_events.json").write_text(json.dumps(sorted(SFX, key=lambda e: e["t"]), indent=0))
print(f"index.html: {len(TL)} entries, {len(SFX)} sfx, scenes at {[round(x, 2) for x in (S2, S3, S4, S5, S6, S7)]}, {len(CAPT)} caption chunks")
