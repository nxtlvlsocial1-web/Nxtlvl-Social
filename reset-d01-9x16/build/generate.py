"""Creator Reset 2027, Day 1 of 20: "5 Instagram rules you missed this year" (Creedom reels PDF, reel 1).

Brand look, safe zones, captions and scene list follow the PDF editor prompt. Changes, agreed with the owner:
- voiceover: ElevenLabs Jessica (Nota2 is out), generated at native speed 1.2 to fit 25 s; used as generated.
- Monument Extended is a Pangram trial licence (personal use only), so small labels use Poppins SemiBold, tracked wide.
- scene times follow the voiceover (PDF: "time every scene to it"); length = voiceover + 0.9 s.
v2 (owner feedback): one text system only. The spoken words are the on-screen headline (word by word, upper
middle), replacing both the scene titles and the bottom captions. The 5 is centred on its ink. Rule 2 is now
"viewers choose their topics, stick to one niche"; rule 3 is "re-uploading other people's videos gets you buried".
Writes index.html and plan/sfx_events.json.
"""
import json
import math
import pathlib
import random

P = pathlib.Path(__file__).resolve().parent.parent
WORDS = json.loads((P / "plan/words.json").read_text())
BG, WHITE, GREY, ACC = "#0E0E10", "#FFFFFF", "#A1A1AA", "#FF4D2E"
INK5 = 0      # px nudge so the 5's ink (not its advance box) sits on the centre line; measured in the browser

# "|" marks where the on-screen headline changes to its next phrase (no one-word orphans)
SCRIPT_RAW = ("Instagram changed | five rules this year, | and most creators | missed number five! | "
              "One: five hashtags max. | Two: viewers can now | choose their topics, | so stick to one niche. | "
              "Three: accounts that mostly | re-upload other people's videos | get buried. | "
              "Four: Edits runs on desktop, | Mac only. | Five: realistic AI visuals | with no AI label | stop getting recommended. | "
              "Comment RESET for my 2027 checklist. Day two, tomorrow.").split()
SCRIPT, BREAK = [], set()
for tok in SCRIPT_RAW:
    if tok == "|":
        BREAK.add(len(SCRIPT))
    else:
        SCRIPT.append(tok)
assert len(SCRIPT) == len(WORDS), (len(SCRIPT), len(WORDS))
DUR = round(WORDS[-1]["e"] + 0.9, 2)


def W(word, nth=0):
    """Start time of the nth script word equal to `word` (case-insensitive, punctuation ignored)."""
    hits = [WORDS[i]["s"] for i, w in enumerate(SCRIPT) if w.lower().strip(",.!?:") == word.lower()]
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
scene("s1", '<div id="big5"><b>5</b></div>', 0, S2)
to("#big5 b", {"scale": 1.4, "opacity": 1}, {"scale": 1, "opacity": 1}, 0, 0.32, "expo.out")
shake(0.04, 4)
sfx("es_boom", 0, -4); sfx("es_swish", W("missed") - 0.2, -10)
punch("#big5 b", W("five", 1))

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
    pos.append((64 + col * 300 + rr.randint(-8, 8), 650 + row * 72 + rr.randint(-6, 6)))
pills = "".join(f'<b class="pill" id="pl{i}" style="left:{x}px;top:{y}px">{tags[i]}</b>' for i, (x, y) in enumerate(pos))
scene("s2", pills + '<div id="cnt2"><b id="c2v">20</b><small>TAGS</small></div>', S2, S3)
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
    to(f"#pl{i}", {"x": 0, "y": 0}, {"x": 400 - x0, "y": 680 + n * 92 - y0}, t_pop1 + 0.05, 0.4, "power3.inOut")
    st(f"#pl{i}", {"borderColor": ACC}, t_pop1 + 0.3)
st("#c2v", {"color": ACC}, t_pop1)
punch("#cnt2", t_pop1)

# ================================================================== S3 rule 2: viewers choose topics -> one niche
TOP = ["FITNESS", "MEMES", "TRAVEL"]
chips = "".join(f'<b class="chip" id="ch{i}"><i></i>{t}</b>' for i, t in enumerate(TOP))
vcs = "".join(f'<div class="rc tp" id="tc{i}" style="left:{150 + i * 290}px"><i></i><i></i><i></i><em>{t}</em></div>' for i, t in enumerate(TOP))
scene("s3", f'<div id="pan3"><small>VIEWER\'S TOPICS</small><div id="chips">{chips}</div></div>' + vcs +
      '<div class="stamp" id="sn3">ONE NICHE</div>', S3, S4)
to("#pan3", {"opacity": 0, "y": 40}, {"opacity": 1, "y": 0}, S3 + 0.05, 0.32, "power3.out")
for i in range(3):
    to(f"#ch{i}", {"opacity": 0, "scale": 0.6}, {"opacity": 1, "scale": 1}, S3 + 0.12 + 0.06 * i, 0.25, "back.out(2)")
tch = W("choose") - 0.05
st("#ch0", {"backgroundColor": ACC, "borderColor": ACC, "color": WHITE}, tch); st("#ch0 i", {"opacity": 1}, tch)
punch("#ch0", tch); sfx("click", tch, 2); sfx("es_toggle", tch, -10)
for i in range(3):
    to(f"#tc{i}", {"opacity": 0, "y": 80}, {"opacity": 1, "y": 0}, W("topics") - 0.1 + 0.08 * i, 0.3, "power3.out")
sfx("es_swish", W("topics") - 0.15, -12)
tni = W("stick") - 0.05
for i in (1, 2):
    to(f"#tc{i}", {"opacity": 1, "y": 0, "rotation": 0}, {"opacity": 0.15, "y": 160, "rotation": 10 if i == 2 else -8}, tni, 0.4, "power2.in")
sfx("es_whoosh_tech", tni, -12)
to("#tc0", {"x": 0, "scale": 1, "borderColor": "#33333a"}, {"x": 290, "scale": 1.3, "borderColor": ACC}, tni + 0.1, 0.45, "power3.inOut")
to("#sn3", {"opacity": 0, "scale": 1.6, "rotation": -14}, {"opacity": 1, "scale": 1, "rotation": -6}, W("niche") - 0.08, 0.2, "power4.in")
sfx("es_rstamp", W("niche") + 0.1, -4); shake(W("niche") + 0.1, 3)

# ================================================================== S4 rule 3: re-upload someone's video -> buried
scene("s4", '<div class="vc" id="og4"><span class="play"></span><em>@someone_else</em></div>'
      '<div id="pit4"><div class="vc" id="cpy4"><span class="play"></span><em>@someone_else</em>'
      '<div class="stamp" id="ru4">RE-UPLOAD</div></div></div>'
      '<i id="gnd4"></i><small id="yp4">YOUR PAGE</small>'
      + "".join(f'<i class="dirt" id="dt{k}"></i>' for k in range(7)), S4, S5)
to("#og4", {"opacity": 0, "scale": 0.8}, {"opacity": 1, "scale": 1}, S4 + 0.05, 0.32, "back.out(1.6)")
to("#gnd4", {"scaleX": 0}, {"scaleX": 1}, S4 + 0.15, 0.4, "power3.out")
tru = W("re-upload") - 0.08
to("#cpy4", {"opacity": 0, "x": -400, "rotation": 0}, {"opacity": 1, "x": 0, "rotation": 4}, tru, 0.42, "power3.out")
sfx("es_swish", tru - 0.05, -8)
to("#yp4", {"opacity": 0}, {"opacity": 1}, tru + 0.2, 0.25, "power2.out")
to("#ru4", {"opacity": 0, "scale": 1.8, "rotation": -18}, {"opacity": 1, "scale": 1, "rotation": -9}, W("videos") - 0.05, 0.18, "power4.in")
sfx("es_rstamp", W("videos") + 0.1, -3)
tb = W("buried") - 0.12
to("#cpy4", {"y": 0}, {"y": 560}, tb, 0.5, "power3.in")
sfx("es_boom", tb + 0.45, -6); shake(tb + 0.45, 5)
rd = random.Random(7)
for k in range(7):
    dx, dy = rd.randint(-170, 170), rd.randint(-150, -70)
    to(f"#dt{k}", {"opacity": 0, "x": 0, "y": 0}, {"opacity": 1, "x": dx * 0.6, "y": dy}, tb + 0.45, 0.22, "power2.out", pre=True)
    to(f"#dt{k}", {"opacity": 1, "x": dx * 0.6, "y": dy}, {"opacity": 0, "x": dx, "y": 10}, tb + 0.67, 0.35, "power2.in", pre=False)

# ================================================================== S5 rule 4: a laptop opens
scene("s5", 
      '<div id="lap"><div id="lid"><div id="scr5"><b>EDITS</b><span>DESKTOP</span></div></div><i id="base"></i></div>'
      '<div class="tagpill" id="mac5">MAC ONLY</div>', S5, S6)
to("#lid", {"rotationX": -88}, {"rotationX": 0}, S5 + 0.15, 0.55, "power3.out")
to("#lap", {"opacity": 0, "y": 40}, {"opacity": 1, "y": 0}, S5 + 0.05, 0.3, "power3.out")
sfx("es_whoosh_tech", S5 + 0.12, -10)
to("#scr5", {"opacity": 0}, {"opacity": 1}, S5 + 0.6, 0.25, "power2.out")
to("#mac5", {"opacity": 0, "y": -140, "scale": 0.9}, {"opacity": 1, "y": 0, "scale": 1}, W("mac") - 0.12, 0.32, "back.out(2.2)")
sfx("click", W("mac") + 0.12, 0)

# ================================================================== S6 rule 5 (the twist, slower)
graph = ('<svg id="gr6" viewBox="0 0 760 220"><path d="M10 200 L750 200" stroke="#3a3a40" stroke-width="4"/>'
         f'<path id="gl6" d="M10 120 C120 100 220 70 330 60 C400 55 430 58 470 60 C520 150 600 190 750 196" stroke="{ACC}" stroke-width="10" fill="none" '
         'pathLength="1" style="stroke-dasharray:1;stroke-dashoffset:1" stroke-linecap="round"/>'
         '<path id="gl6b" d="M470 60 C560 52 660 40 750 18" stroke="#FFFFFF" stroke-width="10" fill="none" pathLength="1" '
         'style="stroke-dasharray:1;stroke-dashoffset:1" stroke-linecap="round"/>'
         '<text x="10" y="30" class="gl">REACH</text></svg>')
scene("s6", 
      '<div id="ph6"><div id="phi"></div><small id="phc">AI-MADE PHOTO</small></div>'
      '<div class="tagpill" id="ail6">AI LABEL</div>' + graph +
      '<div class="tagpill red" id="nr6">NOT RECOMMENDED</div>', S6, S7)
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

# ================================================================== the one text: spoken words as the headline
NUM = {"one": "1.", "two": "2.", "three": "3.", "four": "4.", "five": "5."}
def disp(tok):
    w = tok.strip(",.!?:")
    if tok.endswith(":") and w.lower() in NUM:
        return NUM[w.lower()], True                          # rule number, always accent
    return ("5" if w.lower() == "five" else w).upper(), False
caps, CAPT = [], []
cw = [(SCRIPT[i], WORDS[i]["s"], WORDS[i]["e"]) for i in range(len(WORDS)) if WORDS[i]["s"] < S7 - 0.05]
chunks, cur = [], []
for i in range(len(cw)):
    if i in BREAK and cur:
        chunks.append(cur); cur = []
    cur.append(i)
if cur:
    chunks.append(cur)
for n, ch in enumerate(chunks):
    cid = f"cp{n}"
    hook = cw[ch[0]][1] < S2 - 0.05
    words = [disp(cw[i][0]) for i in ch]
    caps.append(f'<div class="hl{" hk" if hook else ""}" id="{cid}">' +
                " ".join(f'<span id="{cid}w{a}"{" class=acc" if num else ""}>{t}</span>' for a, (t, num) in enumerate(words)) + "</div>")
    t0 = cw[ch[0]][1] - 0.04
    t1 = cw[ch[-1] + 1][1] - 0.04 if ch[-1] + 1 < len(cw) else min(S7 - 0.06, cw[ch[-1]][2] + 0.3)
    CAPT.append([cid, t0, t1])
    for a, i in enumerate(ch):
        we = cw[i + 1][1] if i + 1 < len(cw) else cw[i][2] + 0.25
        to(f"#{cid}w{a}", {"opacity": 0, "y": 22}, {"opacity": 1, "y": 0}, cw[i][1] - 0.03, 0.14, "power3.out")
        if not words[a][1]:
            st(f"#{cid}w{a}", {"color": ACC}, cw[i][1]); st(f"#{cid}w{a}", {"color": WHITE}, we)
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
#big5 {{ position: absolute; left: 0; width: 1080px; top: 420px; height: 520px; display: flex; justify-content: center; }}
#big5 b {{ display: block; font: 640px Bebas; line-height: 520px; height: 520px; color: {ACC}; transform-origin: 50% 50%; margin-left: {INK5}px; }}
.pill {{ position: absolute; font: 600 28px Poppins; color: {WHITE}; background: #1c1c20; border: 2px solid #2e2e34; border-radius: 40px; padding: 8px 20px; white-space: nowrap; opacity: 0; }}
#cnt2 {{ position: absolute; left: 64px; top: 1190px; display: flex; align-items: baseline; gap: 14px; }}
#cnt2 b {{ font: 120px Bebas; color: {WHITE}; line-height: 1; }}
#cnt2 small {{ font: 600 30px Poppins; color: {GREY}; letter-spacing: 3px; }}
.rc {{ position: absolute; top: 960px; width: 200px; height: 356px; border-radius: 24px; background: #1c1c22; border: 3px solid #33333a; transform-origin: 50% 100%; overflow: hidden; opacity: 0; }}
.rc i {{ position: absolute; left: 20px; height: 12px; border-radius: 6px; background: #3a3a42; }}
.rc i:nth-child(1) {{ top: 236px; width: 120px; }} .rc i:nth-child(2) {{ top: 260px; width: 150px; }} .rc i:nth-child(3) {{ top: 284px; width: 90px; }}
.rc em {{ position: absolute; left: 20px; top: 22px; font: 700 24px Poppins; font-style: normal; letter-spacing: 3px; color: {WHITE}; }}
#pan3 {{ position: absolute; left: 110px; top: 640px; width: 860px; padding: 26px 30px 30px; border-radius: 30px; background: #17171b; border: 2px solid #2a2a30; opacity: 0; }}
#pan3 small {{ display: block; font: 600 24px Poppins; letter-spacing: 5px; color: {GREY}; margin-bottom: 20px; }}
#chips {{ display: flex; gap: 22px; }}
.chip {{ display: flex; align-items: center; gap: 12px; font: 700 34px Poppins; color: {GREY}; border: 3px solid #3a3a42; border-radius: 40px; padding: 12px 28px; opacity: 0; }}
.chip i {{ width: 14px; height: 26px; border: solid {WHITE}; border-width: 0 6px 6px 0; transform: rotate(45deg) translateY(-4px); opacity: 0; margin-right: 4px; }}
#sn3 {{ left: 330px; top: 1370px; z-index: 5; }}
.vc {{ position: absolute; width: 260px; height: 462px; border-radius: 30px; overflow: hidden; opacity: 0;
  background: linear-gradient(160deg, #6b74ff 0%, #b95cff 55%, #ff7a9a 100%); border: 3px solid rgba(255,255,255,.25); }}
.vc .play {{ left: 96px; top: 170px; border-left-color: rgba(255,255,255,.85); }}
.vc em {{ position: absolute; left: 20px; bottom: 22px; font: 700 26px Poppins; font-style: normal; color: {WHITE}; }}
#og4 {{ left: 120px; top: 680px; }}
#pit4 {{ position: absolute; left: 0; top: 0; width: 1080px; height: 1160px; overflow: hidden; }}
#cpy4 {{ left: 610px; top: 690px; }}
#ru4 {{ left: -14px; top: 300px; font-size: 64px; padding: 4px 18px 0; background: rgba(14,14,16,.65); }}
#gnd4 {{ position: absolute; left: 90px; top: 1158px; width: 900px; height: 8px; border-radius: 4px; background: #5a5a62; transform-origin: 0 50%; }}
#yp4 {{ position: absolute; left: 610px; top: 640px; font: 600 24px Poppins; letter-spacing: 5px; color: {GREY}; opacity: 0; }}
.dirt {{ position: absolute; left: 720px; top: 1140px; width: 22px; height: 22px; border-radius: 50%; background: #6a6a72; opacity: 0; }}
.play {{ position: absolute; left: 120px; top: 200px; width: 0; height: 0; border-left: 70px solid #4a4a52; border-top: 44px solid transparent; border-bottom: 44px solid transparent; }}
.stamp {{ position: absolute; font: 84px Bebas; color: {ACC}; border: 8px solid {ACC}; border-radius: 14px; padding: 6px 26px 0; letter-spacing: .04em; opacity: 0; white-space: nowrap; }}
#lap {{ position: absolute; left: 190px; top: 680px; width: 700px; height: 470px; perspective: 1200px; opacity: 0; }}
#lid {{ position: absolute; left: 60px; top: 0; width: 580px; height: 380px; border: 8px solid {WHITE}; border-radius: 22px; transform-origin: 50% 100%; background: #141418; }}
#scr5 {{ position: absolute; inset: 28px; border-radius: 10px; background: #1d1d23; display: flex; flex-direction: column; align-items: center; justify-content: center; gap: 6px; opacity: 0; }}
#scr5 b {{ font: 110px Bebas; line-height: 1; color: {WHITE}; }}
#scr5 span {{ font: 600 30px Poppins; letter-spacing: 8px; color: {GREY}; }}
#base {{ position: absolute; left: 0; top: 380px; width: 700px; height: 34px; border: 8px solid {WHITE}; border-radius: 6px 6px 30px 30px; }}
.tagpill {{ position: absolute; font: 700 40px Poppins; color: {BG}; background: {WHITE}; border-radius: 40px; padding: 14px 34px; letter-spacing: 1px; opacity: 0; white-space: nowrap; }}
.tagpill.red {{ background: {ACC}; color: {WHITE}; }}
#mac5 {{ left: 380px; top: 1200px; background: {ACC}; color: {WHITE}; }}
#ph6 {{ position: absolute; left: 200px; top: 650px; width: 620px; height: 380px; border-radius: 26px; overflow: hidden; opacity: 0; border: 3px solid #2e2e34; }}
#phi {{ position: absolute; inset: 0; background: url(assets/img/d01_ai_photo.png) center/cover, linear-gradient(170deg, #f2b47a 0%, #e07a5a 40%, #6a3e5e 70%, #2a2440 100%); }}
#phc {{ position: absolute; left: 18px; bottom: 14px; font: 600 22px Poppins; letter-spacing: 3px; color: rgba(255,255,255,.75); }}
#ail6 {{ left: 610px; top: 630px; font-size: 30px; padding: 10px 24px; z-index: 5; }}
#gr6 {{ position: absolute; left: 160px; top: 1080px; width: 760px; height: 220px; }}
.gl {{ font: 600 22px Poppins; fill: {GREY}; letter-spacing: 4px; }}
#nr6 {{ left: 260px; top: 1120px; z-index: 6; }}
#cmt7 {{ position: absolute; left: 0; right: 0; top: 520px; text-align: center; font: 600 44px Poppins; letter-spacing: 10px; color: {WHITE}; opacity: 0; }}
#box7 {{ position: absolute; left: 190px; top: 600px; width: 700px; height: 300px; border: 6px solid {ACC}; border-radius: 30px; display: flex; align-items: center; justify-content: center; opacity: 0; }}
#box7 b {{ font: 260px Bebas; color: {ACC}; line-height: 1; padding-top: 24px; }}
#bub7 {{ position: absolute; left: 820px; top: 560px; width: 96px; height: 80px; background: {WHITE}; border-radius: 26px; opacity: 0; z-index: 3; }}
#bub7 i {{ position: absolute; left: 18px; bottom: -18px; width: 0; height: 0; border-top: 22px solid {WHITE}; border-right: 26px solid transparent; }}
#dm7 {{ position: absolute; left: 64px; right: 140px; top: 960px; text-align: center; font: 600 40px Poppins; color: {WHITE}; opacity: 0; padding-left: 76px; }}
#nx7 {{ position: absolute; left: 64px; right: 140px; top: 1040px; text-align: center; font: 400 30px Poppins; color: {GREY}; opacity: 0; padding-left: 76px; }}
.hl {{ position: absolute; left: 64px; right: 140px; top: 360px; padding-left: 76px; text-align: center; font: 132px Bebas; line-height: .98;
  color: {WHITE}; text-shadow: 0 6px 22px rgba(0,0,0,.55); opacity: 0; }}
.hl.hk {{ top: 970px; font-size: 140px; }}
.hl span {{ display: inline-block; }}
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
