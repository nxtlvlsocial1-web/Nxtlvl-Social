"""Dr S Kokila, "Stop a panic attack in under 60 seconds" (the 5-4-3-2-1 method), 9:16: writes index.html.

Her edit template (brands/dr-kokila/brand.md, "Edit template"), as in kokila-wounds-9x16:
- Opening split: a stock clip in the top (a woman in a soft anxious moment, calming), her face below, white seam line,
  the hook in her box style (white rounded box, Montserrat Black Italic, red key words); a 60 s timer badge on "60
  seconds" and the five numbers 5-4-3-2-1 popping in as she says them.
- Full-screen B-roll literal to the line, warm and positive (owner: clips must look positive and beautiful): the future
  vs the present moment, one clip per sense with a sense card and a five-step tracker, the 3D brain (assets/brain3d.js:
  a panic stream into the amygdala, then the senses take over and it calms), lanes switching, "what if" flipped to
  "what is", the people she used it with, magic struck into neuroscience, a save card, a week of daily practice and
  the closing line.
- Captions: her small white rounded boxes, black Fredoka; low, clear of her lips.
- No music (her standard); light sound effects (build/sfx_sheet.py). No transition packs. Stock: Pexels, Indian
  people or no faces, nothing religious.
python3 build/generate.py
"""
import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WF = json.load(open(os.path.join(ROOT, "plan", "words_final.json")))
W, LINES = WF["words"], WF["lines"]
FW, FH, FPS = 1080, 1920, 30
VDUR = round(WF["dur"], 3)
DUR = round(VDUR + 1.4, 3)
SEAM = 860
A, HIDE, POST, CUES, TOPV, OVER = [], [], [], [], [], []
NID = [0]
HOOK = ['<b>5-4-3-2-1</b> Technique', 'for <b>anxiety</b>']
REF_SHARE = .40
BRAIN_CFG = {}
CLIPS = json.load(open(os.path.join(ROOT, "plan", "clips.json"))) if os.path.exists(os.path.join(ROOT, "plan", "clips.json")) else {}


def js(s):
    A.append("      " + s)


FROMTO = re.compile(r'tl\.fromTo\("([^"]+)", (\{[^{}]*\}), \{.*\}, ([0-9.]+)\);$')


def start_states():
    """gsap.set each target to the from-state of its first fromTo (see kokila-wounds-9x16: without it an entrance
    showed for a frame, popped to invisible and faded in)."""
    first = {}
    for line in A:
        m = FROMTO.search(line.strip())
        if m and (m.group(1) not in first or float(m.group(3)) < first[m.group(1)][1]):
            first[m.group(1)] = (m.group(2), float(m.group(3)))
    return "\n".join(f'      gsap.set("{sel}", {frm});' for sel, (frm, _) in first.items())


def nid(p):
    NID[0] += 1
    return f"{p}{NID[0]}"


def T(i):
    return W[i]["s"]


def CUT(i):
    if i >= len(W):
        return VDUR
    if i and W[i - 1]["line"] == W[i]["line"]:
        return W[i]["s"] - .04
    return LINES[W[i]["line"]][0]


def line_end(i):
    return LINES[W[i]["line"]][1]


def word(i):
    return re.sub(r"[,.?!]", "", W[i]["text"]).strip()


def wi(txt, start=0):
    """index of the first word at or after start that reads txt (punctuation and hyphens ignored)"""
    key = txt.lower().strip("-")
    for i in range(start, len(W)):
        if word(i).lower().strip("-") == key:
            return i
    raise SystemExit(f"word not found: {txt!r} after {start}")


def LW(line):
    """index of a line's first word"""
    return next(i for i, w in enumerate(W) if w["line"] == line)


def show(sel, t0, t1):
    HIDE.append(sel)
    js(f'tl.set("{sel}", {{opacity: 1}}, {max(0, t0):.3f});')
    if t1 < DUR:
        js(f'tl.set("{sel}", {{opacity: 0}}, {t1:.3f});')


# ------------------------------------------------------------------------------------------------ captions
FUNC = {"the", "a", "is", "to", "and", "of", "you", "your", "it", "by", "or", "are", "that", "them", "with", "in",
        "from", "these", "just", "i'll", "do", "but", "so", "if", "this", "and", "like", "less", "can", "things", "thing"}


def chunks(a, b, maxw=3, maxc=18):
    out, cur = [], []
    for i in range(a, b):
        cur.append(i)
        txt = " ".join(word(j) for j in cur)
        end = W[i]["text"][-1] in ",.?" or i + 1 == b or W[i + 1]["line"] != W[i]["line"]
        glued = i + 1 < b and W[i + 1]["text"].startswith("-")          # keep "5-4-3-2-1" and "mid-panic" in one box
        if not glued and (len(cur) >= maxw or len(txt) >= maxc or end) and (end or word(i).lower() not in FUNC or len(cur) >= maxw + 1):
            out.append(cur)
            cur = []
    if cur:
        out.append(cur)
    return out


def captions():
    ch = chunks(0, len(W))
    k = 0                                     # a chunk on screen under .35 s flashes: join it to the next one
    while k + 1 < len(ch):
        if T(ch[k + 1][0]) - T(ch[k][0]) < .35:
            ch[k:k + 2] = [ch[k] + ch[k + 1]]
        else:
            k += 1
    for k, c in enumerate(ch):
        t0 = T(c[0]) - .02
        t1 = T(ch[k + 1][0]) - .02 if k + 1 < len(ch) else DUR
        top = 1560 if c[0] < SPLIT_END else 1310
        i = nid("cp")
        txt = ""
        for j in c:                           # Whisper hears "5 -4 -3" and "mid -panic": join them back up
            t = W[j]["text"].rstrip(",")
            txt += t if (t.startswith("-") and txt) else (" " + t if txt else t.lstrip("-"))
        POST.append(f'<div class="cap" id="{i}" style="top:{top}px"><span>{txt}</span></div>')
        show(f"#{i}", t0, t1)
        js(f'tl.fromTo("#{i} span", {{scale: .86, y: 10}}, {{scale: 1, y: 0, duration: .18, ease: "back.out(2.5)", immediateRender: false}}, {t0:.3f});')


# ------------------------------------------------------------------------------------------------ 3D pieces
def flip_word(t0, t_flip, t1, front, back, top=None):
    """a 3D card shows one word, then flips over to the other"""
    i = nid("fw")
    POST.append(f'<div class="flipw" id="{i}"{f' style="top:{top}px"' if top else ''}><div class="fin"><div class="ff">{front}</div><div class="fb">{back}</div></div></div>')
    show(f"#{i}", t0, t1)
    js(f'tl.fromTo("#{i} .fin", {{rotationX: -95, opacity: 0, y: 60}}, {{rotationX: 0, opacity: 1, y: 0, duration: .55, ease: "back.out(1.6)", immediateRender: false}}, {t0:.3f});')
    js(f'tl.set("#{i} .fb", {{opacity: 0}}, {t0:.3f});')
    js(f'tl.to("#{i} .fin", {{rotationX: 180, duration: .6, ease: "back.inOut(1.4)"}}, {t_flip:.3f});')
    js(f'tl.set("#{i} .ff", {{opacity: 0}}, {t_flip + .3:.3f});')
    js(f'tl.set("#{i} .fb", {{opacity: 1}}, {t_flip + .3:.3f});')
    js(f'tl.to("#{i}", {{opacity: 0, y: -40, duration: .28, ease: "power2.in"}}, {t1 - .28:.3f});')
    CUES.extend([(t0, "pop"), (t_flip, "whoosh"), (t_flip + .35, "hit")])


def strike_to(t0, t_strike, t1, a, b):
    i = nid("st")
    POST.append(f'<div class="strk" id="{i}"><div class="sa">{a}<i class="sl"></i></div><div class="sb">{b}</div></div>')
    show(f"#{i}", t0, t1)
    js(f'tl.fromTo("#{i} .sa", {{rotationY: -80, opacity: 0}}, {{rotationY: 0, opacity: 1, duration: .5, ease: "back.out(1.6)", immediateRender: false}}, {t0:.3f});')
    js(f'tl.fromTo("#{i} .sl", {{scaleX: 0}}, {{scaleX: 1, duration: .25, ease: "power4.out", immediateRender: false}}, {t_strike:.3f});')
    js(f'tl.to("#{i} .sa", {{opacity: .35, scale: .8, y: -20, duration: .3, ease: "power2.out"}}, {t_strike + .2:.3f});')
    js(f'tl.fromTo("#{i} .sb", {{scale: 2.2, opacity: 0, rotation: -6}}, {{scale: 1, opacity: 1, rotation: -3, duration: .35, ease: "back.out(2)", immediateRender: false}}, {t_strike + .3:.3f});')
    js(f'tl.to("#{i}", {{opacity: 0, y: -40, duration: .28, ease: "power2.in"}}, {t1 - .28:.3f});')
    CUES.extend([(t0, "pop"), (t_strike, "hit"), (t_strike + .3, "stamp")])


def checklist(t0, t1, items, head, mark="&#10003;", bad=False):
    """strips stack in as 3D rows as she says each one, each marked (a green tick, or a red cross when bad)"""
    i = nid("ck")
    rows = "".join(f'<div class="crow" id="{i}r{k}"><span class="ckn">{k + 1:02d}</span><span class="ckt">{txt}</span><span class="ckb{' x' if bad else ''}">{mark}</span></div>'
                   for k, (_, txt) in enumerate(items))
    POST.append(f'<div class="check" id="{i}"><div class="chd">{head}</div>{rows}</div>')
    show(f"#{i}", t0, t1)
    js(f'tl.fromTo("#{i} .chd", {{opacity: 0, y: -20}}, {{opacity: 1, y: 0, duration: .4, ease: "expo.out", immediateRender: false}}, {t0:.3f});')
    for k, (tt, _) in enumerate(items):
        ta = max(t0 + .1 + k * .06, tt)
        js(f'tl.fromTo("#{i}r{k}", {{rotationX: -90, opacity: 0, y: 30}}, {{rotationX: 0, opacity: 1, y: 0, duration: .5, ease: "back.out(1.6)", immediateRender: false}}, {ta:.3f});')
        js(f'tl.fromTo("#{i}r{k} .ckb", {{scale: 0, rotation: -90}}, {{scale: 1, rotation: 0, duration: .35, ease: "back.out(3)", immediateRender: false}}, {ta + .3:.3f});')
        CUES.append((ta, "pop"))
    js(f'tl.to("#{i}", {{opacity: 0, y: -40, duration: .3, ease: "power2.in"}}, {t1 - .3:.3f});')


def title3d(t0, t1, small, big, hold=False):
    i = nid("tt")
    lab = f'<div class="t3s">{small}</div>' if small else ''
    POST.append(f'<div class="t3" id="{i}">{lab}<div class="t3b">{big}</div></div>')
    show(f"#{i}", t0, t1)
    if small:
        js(f'tl.fromTo("#{i} .t3s", {{opacity: 0, y: 20}}, {{opacity: 1, y: 0, duration: .4, ease: "expo.out", immediateRender: false}}, {t0:.3f});')
    js(f'tl.fromTo("#{i} .t3b", {{rotationX: -90, opacity: 0}}, {{rotationX: 0, opacity: 1, duration: .6, ease: "back.out(1.6)", immediateRender: false}}, {t0 + .15:.3f});')
    if not hold:
        js(f'tl.to("#{i}", {{opacity: 0, y: -40, duration: .28, ease: "power2.in"}}, {t1 - .28:.3f});')
    CUES.append((t0, "shimmer"))



def brain_tag(t0, t1, x, y, w, h, label, sub, mode="alarm", t_hit=None, side="right", ly=None, anchor=None):
    """a glowing region on the brain clip (x, y = its centre on the 1080x1920 frame; w x h its size), a leader line and
    a label. mode "alarm": red glow pulses with ripples; "off": the region glows, then at t_hit flickers and goes dark"""
    i = nid("bt")
    col = "227,32,43" if mode == "alarm" else "120,220,255"
    ly = y - 260 if ly is None else ly
    lx = 120 if side == "left" else FW - 120
    POST.append(f'<div class="bt{" anch" if anchor else ""}" id="{i}">'
                f'<div class="btg" style="left:{x - w / 2:.0f}px;top:{y - h / 2:.0f}px;width:{w}px;height:{h}px;'
                f'background:radial-gradient(ellipse at center, rgba({col},.95) 0%, rgba({col},.55) 38%, rgba({col},0) 70%)"></div>'
                + "".join(f'<div class="btr" style="left:{x - w / 2:.0f}px;top:{y - h / 2:.0f}px;width:{w}px;height:{h}px;border-color:rgba({col},.9)"></div>' for _ in range(2 if mode == "alarm" else 0))
                + f'<svg class="btl" viewBox="0 0 {FW} {FH}"><polyline points="{x:.0f},{y:.0f} {x + (lx - x) * .35:.0f},{ly:.0f} {lx:.0f},{ly:.0f}"'
                + (f' data-anchor="{anchor}" data-lx="{lx}" data-ly="{ly}"' if anchor else '') + ' /></svg>'
                f'<div class="btlab {side} m-{mode}" style="top:{ly - 54:.0f}px"><b>{label}</b><span>{sub}</span></div></div>')
    show(f"#{i}", t0, t1)
    js(f'tl.fromTo("#{i} .btg", {{scale: .2, opacity: 0}}, {{scale: 1, opacity: 1, duration: .45, ease: "back.out(2)", immediateRender: false}}, {t0:.3f});')
    js(f'tl.fromTo("#{i} .btl polyline", {{strokeDashoffset: 1400}}, {{strokeDashoffset: 0, duration: .45, ease: "power2.out", immediateRender: false}}, {t0 + .2:.3f});')
    js(f'tl.fromTo("#{i} .btlab", {{opacity: 0, x: {-40 if side == "left" else 40}}}, {{opacity: 1, x: 0, duration: .4, ease: "back.out(1.8)", immediateRender: false}}, {t0 + .45:.3f});')
    CUES.append((t0, "pop"))
    if mode == "alarm":
        n = max(1, int((t1 - t0 - .8) / .55))
        js(f'tl.fromTo("#{i} .btg", {{scale: 1}}, {{scale: 1.25, duration: .275, repeat: {2 * n - 1}, yoyo: true, ease: "sine.inOut", immediateRender: false}}, {t0 + .5:.3f});')
        for k in range(2):
            js(f'tl.fromTo("#{i} .btr:nth-of-type({k + 2})", {{scale: .6, opacity: .9}}, {{scale: 2.6, opacity: 0, duration: 1.1, repeat: {max(0, int((t1 - t0 - .6) / 1.1) - 1)}, ease: "power1.out", immediateRender: false}}, {t0 + .4 + k * .55:.3f});')
    else:
        th = t_hit if t_hit is not None else (t0 + t1) / 2
        js(f'tl.to("#{i} .btg", {{opacity: .25, duration: .06, repeat: 5, yoyo: true, ease: "none"}}, {th:.3f});')
        js(f'tl.to("#{i} .btg", {{opacity: 0, scale: .8, duration: .35, ease: "power2.in"}}, {th + .4:.3f});')
        js(f'tl.to("#{i} .btlab", {{filter: "grayscale(1)", opacity: .75, duration: .3}}, {th + .4:.3f});')
        js(f'tl.set("#{i} .btlab span", {{textContent: "SHUT DOWN"}}, {th + .4:.3f});')
        CUES.append((th, "hit"))
    js(f'tl.to("#{i}", {{opacity: 0, duration: .25, ease: "power2.in"}}, {t1 - .25:.3f});')





# ------------------------------------------------------------------------------------------------ new pieces for this reel
def countdown(times, t_label, t1, y=470):
    """the five numbers pop in one by one as she says them, then the method's name under them"""
    i = nid("cd")
    tiles = "".join(f'<div class="cdt" id="{i}t{k}">{5 - k}</div>' for k in range(5))
    TOPV.append(f'<div class="cdn" id="{i}" style="top:{y}px"><div class="cdrow">{tiles}</div><div class="cdl">THE 5-4-3-2-1 METHOD</div></div>')
    show(f"#{i}", times[0] - .05, t1)
    for k, tk in enumerate(times):
        js(f'tl.fromTo("#{i}t{k}", {{scale: 0, rotation: -25, opacity: 0}}, {{scale: 1, rotation: 0, opacity: 1, duration: .32, ease: "back.out(2.6)", immediateRender: false}}, {tk - .05:.3f});')
        CUES.append((tk - .05, "pop"))
    js(f'tl.fromTo("#{i} .cdl", {{opacity: 0, y: 20}}, {{opacity: 1, y: 0, duration: .4, ease: "expo.out", immediateRender: false}}, {t_label:.3f});')
    js(f'tl.to("#{i} .cdt", {{y: -10, duration: .18, yoyo: true, repeat: 1, stagger: .05, ease: "sine.inOut"}}, {t_label:.3f});')
    CUES.append((t_label, "shimmer"))


def timer_badge(t0, t1):
    """a 60 s timer on "under 60 seconds": the ring sweeps round once"""
    i = nid("tm")
    TOPV.append(f'<div class="tmr" id="{i}"><svg viewBox="0 0 200 200"><circle class="tmb" cx="100" cy="100" r="84"/>'
                f'<circle class="tmf" cx="100" cy="100" r="84"/></svg><div class="tmt">60<small>s</small></div></div>')
    show(f"#{i}", t0, t1)
    js(f'tl.fromTo("#{i}", {{scale: .3, opacity: 0, rotation: -40}}, {{scale: 1, opacity: 1, rotation: 0, duration: .45, ease: "back.out(2.2)", immediateRender: false}}, {t0:.3f});')
    js(f'tl.fromTo("#{i} .tmf", {{strokeDashoffset: 0}}, {{strokeDashoffset: 528, duration: {max(.6, t1 - t0 - .4):.2f}, ease: "none", immediateRender: false}}, {t0 + .3:.3f});')
    js(f'tl.to("#{i}", {{opacity: 0, scale: .8, duration: .25, ease: "power2.in"}}, {t1 - .25:.3f});')
    CUES.append((t0, "pop"))


SENSES = [("5", "SEE", "things you can see"), ("4", "TOUCH", "things you can touch"), ("3", "HEAR", "things you can hear"),
          ("2", "SMELL", "things you can smell"), ("1", "TASTE", "thing you can taste")]


def sense_card(t0, t1, step):
    """a white 3D card per sense: the red number, the sense, and the five-step tracker"""
    n, big, sub = SENSES[step]
    i = nid("sc")
    dots = "".join(f'<i class="{"done" if k < step else "on" if k == step else ""}"></i>' for k in range(5))
    POST.append(f'<div class="ecard" id="{i}"><div class="card3d"><div class="cnum">{n}</div><div><div class="csk">{big}</div>'
                f'<div class="cen">{sub}</div></div></div><div class="dots">{dots}</div></div>')
    show(f"#{i}", t0, t1)
    js(f'tl.fromTo("#{i} .card3d", {{rotationX: -90, opacity: 0, y: 40}}, {{rotationX: 0, opacity: 1, y: 0, duration: .5, ease: "back.out(1.7)", immediateRender: false}}, {t0:.3f});')
    js(f'tl.fromTo("#{i} .cnum", {{scale: .3, rotation: -30}}, {{scale: 1, rotation: 0, duration: .45, ease: "back.out(2.5)", immediateRender: false}}, {t0 + .12:.3f});')
    js(f'tl.fromTo("#{i} .dots i.on", {{scale: .2}}, {{scale: 1.25, duration: .35, ease: "back.out(3)", immediateRender: false}}, {t0 + .3:.3f});')
    CUES.append((t0, "pop"))


def lanes(t0, t_switch, t1):
    """labels over the 3D road (blender/lanes.py): PANIC on the coral lane, SENSES on the aqua one; at "switch" PANIC is
    struck through and SENSES lights up"""
    i = nid("ln")
    POST.append(f'<div class="lanes" id="{i}"><div class="lane l0"><b>PANIC</b></div><div class="lane l1"><b>SENSES</b></div></div>')
    show(f"#{i}", t0, t1)
    js(f'tl.fromTo("#{i} .lane", {{y: 40, opacity: 0, scale: .7}}, {{y: 0, opacity: 1, scale: 1, duration: .45, ease: "back.out(2)", stagger: .12, immediateRender: false}}, {t0:.3f});')
    js(f'tl.to("#{i} .l0", {{opacity: .45, scale: .88, duration: .3}}, {t_switch + .15:.3f});')
    js(f'tl.fromTo("#{i} .l0 b", {{"--strike": 0}}, {{"--strike": 1, duration: .25, immediateRender: false}}, {t_switch + .15:.3f});')
    js(f'tl.fromTo("#{i} .l1", {{scale: 1}}, {{scale: 1.15, duration: .35, ease: "back.out(3)", immediateRender: false}}, {t_switch + .25:.3f});')
    js(f'tl.fromTo("#{i} .l1 b", {{boxShadow: "0 0 0px rgba(80,220,210,0)"}}, {{boxShadow: "0 0 50px rgba(80,220,210,.95)", duration: .4, immediateRender: false}}, {t_switch + .25:.3f});')
    js(f'tl.to("#{i}", {{opacity: 0, duration: .25, ease: "power2.in"}}, {t1 - .25:.3f});')
    CUES.extend([(t0, "pop"), (t_switch, "swish")])


def week(t0, t1, t_calm):
    """seven days tick by, one after another (use it once every day), then 'even when you're calm'"""
    i = nid("wk")
    days = "".join(f'<div class="wd"><span>{d}</span><i>&#10003;</i></div>' for d in "MTWTFSS")
    POST.append(f'<div class="week" id="{i}"><div class="whd">ONCE EVERY DAY</div><div class="wrow">{days}</div>'
                f'<div class="wcalm">even when you\'re calm</div></div>')
    show(f"#{i}", t0, t1)
    js(f'tl.fromTo("#{i} .whd", {{opacity: 0, y: -20}}, {{opacity: 1, y: 0, duration: .4, ease: "expo.out", immediateRender: false}}, {t0:.3f});')
    js(f'tl.fromTo("#{i} .wd", {{opacity: 0, y: 30, rotationX: -80}}, {{opacity: 1, y: 0, rotationX: 0, duration: .4, ease: "back.out(1.8)", stagger: .07, immediateRender: false}}, {t0 + .1:.3f});')
    js(f'tl.fromTo("#{i} .wd i", {{scale: 0}}, {{scale: 1, duration: .3, ease: "back.out(3)", stagger: .12, immediateRender: false}}, {t0 + .55:.3f});')
    js(f'tl.fromTo("#{i} .wcalm", {{opacity: 0, scale: .8}}, {{opacity: 1, scale: 1, duration: .4, ease: "back.out(2)", immediateRender: false}}, {t_calm:.3f});')
    js(f'tl.to("#{i}", {{opacity: 0, y: -40, duration: .28, ease: "power2.in"}}, {t1 - .28:.3f});')
    CUES.extend([(t0, "pop"), (t0 + .55, "shimmer"), (t_calm, "pop")])


def stamp(t0, t1, txt):
    """a red stamp slams on"""
    i = nid("sp")
    POST.append(f'<div class="stamp" id="{i}"><div class="spb">{txt}</div></div>')
    show(f"#{i}", t0, t1)
    js(f'tl.fromTo("#{i} .spb", {{scale: 2.4, opacity: 0, rotation: -14}}, {{scale: 1, opacity: 1, rotation: -6, duration: .32, ease: "power4.in", immediateRender: false}}, {t0:.3f});')
    js(f'tl.fromTo("#{i}", {{x: -10}}, {{x: 10, duration: .05, repeat: 3, yoyo: true, ease: "none", immediateRender: false}}, {t0 + .32:.3f});')
    js(f'tl.set("#{i}", {{x: 0}}, {t0 + .52:.3f});')
    js(f'tl.to("#{i}", {{opacity: 0, scale: .9, duration: .25, ease: "power2.in"}}, {t1 - .25:.3f});')
    CUES.append((t0 + .3, "stamp"))


def brain_stage():
    """the 3D brain (assets/brain3d.js) on a soft sky stage: PANIC pours into the amygdala, then the 5 SENSES, and it calms"""
    import random
    rnd = random.Random(11)
    a, b = BRAIN_SPAN
    T1, E1 = CUT(a), CUT(b) + .1
    i_amy, i_thr, i_sen, i_same = wi("amygdala", a), wi("threat", a), wi("sensory", a), wi("same", a)
    chips = [("PANIC", 150, (180, 200)), ("5 SENSES", 238, (230, 290))]
    BRAIN_CFG.update(T1=T1, E1=E1, tAmy=T(i_amy) - .05, tPanic=T(i_thr) - .05, tSense=T(i_sen) - .1, tCalm=T(i_sen) + .5,
                     tBlock=T(i_same) + .2, chips=[c for _, _, c in chips])
    bokeh = "".join(f'<i class="bk" style="left:{rnd.randint(-60, 1000)}px;top:{rnd.randint(-60, 1800)}px;width:{d}px;height:{d}px;'
                    f'opacity:{rnd.uniform(.25, .6):.2f}"></i>' for d in [rnd.randint(90, 260) for _ in range(14)])
    OVER.append(f'<div id="bstage"><div class="bsbg"></div>{bokeh}<canvas id="brain3d" width="{FW}" height="{FH}"></canvas>'
                + "".join(f'<div class="bchip bc{k}" style="top:{y}px">{t}</div>' for k, (t, y, _) in enumerate(chips))
                + '<div class="bchip bone" style="top:1120px">Not both at once</div></div>')
    show("#bstage", T1, E1)
    js(f'tl.fromTo("#bstage", {{scale: 1.1, filter: "blur(8px)"}}, {{scale: 1.0, filter: "blur(0px)", duration: .5, ease: "expo.out", immediateRender: false}}, {T1:.3f});')
    js(f'tl.fromTo("#bstage .bk", {{y: 0}}, {{y: -90, duration: {E1 - T1:.2f}, ease: "sine.inOut", stagger: .05, immediateRender: false}}, {T1:.3f});')
    CUES.extend([(T1 - .05, "whoosh"), (T1 + .4, "shimmer")])
    for k, tk in enumerate((T(i_thr) - .05, T(i_sen) - .1)):
        js(f'tl.fromTo("#bstage .bc{k}", {{opacity: 0, x: -60}}, {{opacity: 1, x: 0, duration: .35, ease: "back.out(1.8)", immediateRender: false}}, {tk:.3f});')
        CUES.append((tk, "pop"))
    js(f'tl.to("#bstage .bc0", {{opacity: .35, textDecoration: "line-through", duration: .3}}, {T(i_same) + .2:.3f});')
    js(f'tl.fromTo("#bstage .bone", {{opacity: 0, scale: .7}}, {{opacity: 1, scale: 1, duration: .4, ease: "back.out(2)", immediateRender: false}}, {T(i_same) - .1:.3f});')
    CUES.extend([(T(i_sen) + .5, "shimmer"), (T(i_same) - .1, "pop")])
    brain_tag(T(i_amy) - .05, E1, 540, 900, 150, 130, "AMYGDALA", "the alarm", side="right", ly=980, anchor="amy")
    js(f'tl.to({{}}, {{duration: {DUR:.3f}, onUpdate: function () {{ if (window.__brainRender) window.__brainRender(tl.time()); }}}}, 0);')



def train_stage(a):
    """2D end card for L17 ("So you can train the brain before the panic, not during."): a cute brain does dumbbell reps while
    a CALM STRENGTH bar fills; on "panic" a storm cloud rushes in, bounces off an aqua shield and dissolves"""
    import random
    rnd = random.Random(7)
    t0 = CUT(a)
    t_train, t_panic, t_not = T(wi("train", a)), T(wi("panic", a)), T(wi("not", a))
    bokeh = "".join(f'<i class="bk" style="left:{rnd.randint(-60, 1000)}px;top:{rnd.randint(-60, 1800)}px;width:{d}px;height:{d}px;'
                    f'opacity:{rnd.uniform(.25, .6):.2f}"></i>' for d in [rnd.randint(90, 240) for _ in range(12)])
    lobes = [(190, 300, 95), (290, 245, 108), (400, 290, 96), (240, 370, 92), (360, 372, 92), (300, 330, 110)]
    folds = ["M200 260 Q230 230 260 262", "M318 200 Q300 240 330 270", "M395 250 Q370 280 405 315", "M150 300 Q175 280 168 330",
             "M445 300 Q425 285 440 330"]
    brain = (''.join(f'<circle cx="{x}" cy="{y}" r="{r}" fill="#f7a9c4"/>' for x, y, r in lobes)
             + '<ellipse cx="250" cy="225" rx="70" ry="34" fill="#fcd3e1" opacity=".9"/>'
             + ''.join(f'<path d="{d}" fill="none" stroke="#e07ca3" stroke-width="9" stroke-linecap="round"/>' for d in folds)
             + '<ellipse cx="255" cy="318" rx="15" ry="19" fill="#3a1f2c"/><ellipse cx="345" cy="318" rx="15" ry="19" fill="#3a1f2c"/>'
             + '<circle cx="260" cy="311" r="5" fill="#fff"/><circle cx="350" cy="311" r="5" fill="#fff"/>'
             + '<ellipse cx="222" cy="352" rx="20" ry="11" fill="#f27fa6" opacity=".55"/><ellipse cx="378" cy="352" rx="20" ry="11" fill="#f27fa6" opacity=".55"/>'
             + '<path class="tsmile" d="M268 356 Q300 388 332 356" fill="none" stroke="#3a1f2c" stroke-width="8" stroke-linecap="round"/>')
    bell = ('<g class="tdb"><path d="M200 300 L150 168" stroke="#e98bb0" stroke-width="22" stroke-linecap="round"/>'
            '<path d="M400 300 L450 168" stroke="#e98bb0" stroke-width="22" stroke-linecap="round"/>'
            '<rect x="70" y="152" width="460" height="18" rx="9" fill="#8a8fa8"/>'
            '<rect x="60" y="112" width="44" height="98" rx="12" fill="#4b4f73"/><rect x="496" y="112" width="44" height="98" rx="12" fill="#4b4f73"/>'
            '<rect x="100" y="126" width="22" height="70" rx="8" fill="#6a6f96"/><rect x="478" y="126" width="22" height="70" rx="8" fill="#6a6f96"/>'
            '<circle cx="150" cy="161" r="20" fill="#e98bb0"/><circle cx="450" cy="161" r="20" fill="#e98bb0"/></g>')
    spark = "".join(f'<b class="tsp" style="left:{x}px;top:{y}px">&#10022;</b>' for x, y in ((200, 560), (850, 600), (170, 900), (880, 930), (520, 470)))
    cloud = ('<div class="tcloud"><svg viewBox="0 0 300 220" width="300" height="220">'
             '<circle cx="95" cy="110" r="58" fill="#6d6680"/><circle cx="160" cy="85" r="70" fill="#7a7290"/><circle cx="220" cy="118" r="52" fill="#6d6680"/>'
             '<rect x="60" y="110" width="200" height="60" rx="30" fill="#6d6680"/>'
             '<path d="M150 150 L128 196 L152 192 L138 226 L184 174 L160 178 L176 150 Z" fill="#ffd24a"/></svg><b>PANIC</b></div>')
    OVER.append(f'<div id="tstage"><div class="bsbg"></div>{bokeh}<div class="tshield"></div>'
                f'<svg class="tbrain" viewBox="0 0 600 600" width="600" height="600">{bell}<g class="tbody">{brain}</g></svg>{spark}{cloud}'
                f'<div class="tmeter"><span>CALM STRENGTH</span><div class="tbar"><i></i></div></div></div>')
    show("#tstage", t0, DUR)
    js(f'tl.fromTo("#tstage", {{opacity: 0}}, {{opacity: 1, duration: .35, ease: "power2.out", immediateRender: false}}, {t0:.3f});')
    js(f'tl.fromTo("#tstage .tbrain", {{scale: .3, y: 80}}, {{scale: 1, y: 0, duration: .55, ease: "back.out(2.2)", immediateRender: false}}, {t0 + .05:.3f});')
    js(f'tl.fromTo("#tstage .tmeter", {{opacity: 0, y: 30}}, {{opacity: 1, y: 0, duration: .4, ease: "expo.out", immediateRender: false}}, {t0 + .25:.3f});')
    js(f'tl.fromTo("#tstage .bk", {{y: 0}}, {{y: -80, duration: {DUR - t0:.2f}, ease: "sine.inOut", stagger: .05, immediateRender: false}}, {t0:.3f});')
    CUES.extend([(t0 - .05, "whoosh"), (t0 + .1, "pop")])
    # reps: the dumbbell goes up and down, the brain squashes a little on each lift, sparkles pop, the bar fills
    reps, tr, half = 0, t_train - .05, .3
    while tr + 2 * half <= t_panic - .05:
        js(f'tl.fromTo("#tstage .tdb", {{y: 0}}, {{y: 46, duration: {half}, ease: "sine.inOut", yoyo: true, repeat: 1, immediateRender: false}}, {tr:.3f});')
        js(f'tl.fromTo("#tstage .tbody", {{scaleY: 1, scaleX: 1}}, {{scaleY: .95, scaleX: 1.04, duration: {half}, ease: "sine.inOut", yoyo: true, repeat: 1, immediateRender: false}}, {tr:.3f});')
        js(f'tl.fromTo("#tstage .tsp:nth-of-type({reps % 5 + 1})", {{scale: 0, opacity: 0, rotation: -40}}, {{scale: 1.2, opacity: 1, rotation: 0, duration: .25, ease: "back.out(3)", immediateRender: false}}, {tr + half:.3f});')
        js(f'tl.to("#tstage .tsp:nth-of-type({reps % 5 + 1})", {{opacity: 0, scale: .6, duration: .3}}, {tr + half + .35:.3f});')
        CUES.append((tr + half, "swish" if reps % 2 else "pop"))
        reps += 1
        tr += 2 * half
    js(f'tl.fromTo("#tstage .tbar i", {{scaleX: 0}}, {{scaleX: 1, duration: {t_panic - t_train:.2f}, ease: "power1.inOut", immediateRender: false}}, {t_train:.3f});')
    js(f'tl.fromTo("#tstage .tbar", {{boxShadow: "0 0 0px rgba(60,210,200,0)"}}, {{boxShadow: "0 0 34px rgba(60,210,200,.9)", duration: .3, immediateRender: false}}, {t_panic - .1:.3f});')
    # the panic cloud rushes in, hits the shield, bounces off and dissolves; the brain smiles on
    js(f'tl.fromTo("#tstage .tcloud", {{x: 520, opacity: 0, rotation: 8}}, {{x: 0, opacity: 1, rotation: 0, duration: .5, ease: "power3.out", immediateRender: false}}, {t_panic - .45:.3f});')
    js(f'tl.fromTo("#tstage .tcloud", {{x: 0}}, {{x: -60, duration: .3, ease: "power2.in", immediateRender: false}}, {t_panic + .05:.3f});')
    js(f'tl.fromTo("#tstage .tshield", {{scale: .5, opacity: 0}}, {{scale: 1, opacity: 1, duration: .3, ease: "back.out(2.5)", immediateRender: false}}, {t_panic + .3:.3f});')
    js(f'tl.to("#tstage .tcloud", {{x: 420, y: -160, rotation: 25, scale: .35, opacity: 0, duration: .6, ease: "power2.out"}}, {t_panic + .38:.3f});')
    js(f'tl.fromTo("#tstage .tshield", {{boxShadow: "0 0 0px 0px rgba(80,230,220,0)"}}, {{boxShadow: "0 0 90px 20px rgba(80,230,220,.75)", duration: .25, yoyo: true, repeat: 1, immediateRender: false}}, {t_panic + .3:.3f});')
    js(f'tl.to("#tstage .tshield", {{opacity: .45, duration: .5}}, {t_not + .4:.3f});')
    js(f'tl.fromTo("#tstage .tbrain", {{y: 0}}, {{y: -14, duration: .8, ease: "sine.inOut", yoyo: true, repeat: 3, immediateRender: false}}, {t_panic + .4:.3f});')
    CUES.extend([(t_panic - .45, "whoosh"), (t_panic + .35, "hit"), (t_panic + .4, "shimmer")])


# ------------------------------------------------------------------------------------------------ layout
L = lambda n: LW(f"L{n}")
SPLIT_END = wi("most")                         # the split runs through "It's called the 5-4-3-2-1 method"
TOP_VIDS = [(0, "b_hook", 0.0)]                # 3D (blender/heart.py): a heart racing in a panic, then calming
# full-screen B-roll: (first word, word after the last, clip, media start); holds 0.1 s under the next one
FULL_REFS = [(L(3), wi("this", L(3)), "b_time", 0.0),        # 3D clock (blender/clock.py): When anxiety hits, ... the future.
             (wi("this", L(3)), L(4), "b_time", None),       # This technique brings it back to the present moment. (same clip, runs on)
             (L(5), L(6), "f_see", 0.0),                     # Name five things that you can see.
             (L(6), L(7), "f_touch", 0.0),                   # Four things that you can physically touch.
             (L(7), L(8), "f_hear", 0.0),                    # Three things you can hear,
             (L(8), wi("one", L(8)), "f_smell", 0.0),        # two things you can smell
             (wi("one", L(8)), L(9), "f_taste", 0.0),        # and one thing you can taste.
             (L(11), L(12), "b_lanes", 0.0),                 # 3D road (blender/lanes.py): So you're essentially forcing your brain to switch lanes.
             (L(12), L(13), "f_imagine", 0.0),               # Anxiety needs your imagination to survive, and this method removes it.
             (L(13), wi("students", L(13)), "f_eng", 0.0),   # I've used this with engineers mid-breakdown,
             (wi("students", L(13)), wi("professionals", L(13)), "f_stud", 0.0),   # students before exams
             (wi("professionals", L(13)), L(14), "f_prof", 0.0),                   # and professionals before presentations.
             (L(16), L(17), "b_daily", 0.0)]                 # 3D sunrise (blender/sunrise.py): Or better yet, use it once every day, even if you're calm.
BRAIN_SPAN = (L(10), L(11))                    # Your amygdala cannot process a threat or a panic attack and a sensory input at the same time.
END_CLIP = None                                # L17 "So you can train the brain before the panic, not during." is on her face (client: the end B-roll did not fit)


def layout():
    ts = CUT(SPLIT_END)
    show("#split", 0, ts)
    for k, (i, clip, at) in enumerate(TOP_VIDS):
        t0 = 0.0 if i == 0 else CUT(i)
        t1 = ts if k + 1 == len(TOP_VIDS) else CUT(TOP_VIDS[k + 1][0])
        a0 = max(0, t0 - .25)
        vid = nid("tv")
        TOPV.append(f'<video id="{vid}" class="topv" src="assets/video/{clip}.mp4" data-start="{a0:.3f}" data-duration="{t1 + .3 - a0:.3f}" '
                    f'data-media-start="{at:.3f}" data-track-index="{3 + k % 2}" muted playsinline></video>')
        HIDE.append(f"#{vid}")
        if k:
            js(f'tl.fromTo("#{vid}", {{opacity: 0}}, {{opacity: 1, duration: .5, ease: "sine.inOut", immediateRender: false}}, {a0:.3f});')
        else:
            js(f'tl.set("#{vid}", {{opacity: 1}}, 0);')
        if t1 < ts:
            js(f'tl.set("#{vid}", {{opacity: 0}}, {t1 + .3:.3f});')
        js(f'tl.fromTo("#{vid}", {{scale: 1.0}}, {{scale: 1.08, duration: {t1 + .3 - a0:.2f}, ease: "none", immediateRender: false}}, {a0:.3f});')
    TOPV.append('<div id="vig"></div>')
    js('tl.fromTo("#hook .hb", {scale: 1.2, opacity: 0, rotation: -2}, {scale: 1, opacity: 1, rotation: 0, duration: .5, ease: "back.out(2)", immediateRender: false}, 0.02);')
    js('tl.fromTo("#hook .hl", {y: 18, opacity: 0}, {y: 0, opacity: 1, duration: .4, ease: "expo.out", stagger: .08, immediateRender: false}, .1);')
    CUES.append((0.0, "boom"))
    i60 = wi("60")
    timer_badge(T(i60) - .05, CUT(L(2)) + .3)
    n5 = wi("5", L(2))
    countdown([T(n5 + k) for k in range(5)], T(wi("method", L(2))) - .05, ts)
    # full: her face with a jump-cut punch-in on alternate lines; full-screen footage on some lines
    show("#full", ts, DUR)
    js(f'tl.fromTo("#fullin", {{scale: 1.25, filter: "blur(14px)"}}, {{scale: 1, filter: "blur(0px)", duration: .45, ease: "expo.out", immediateRender: false}}, {ts:.3f});')
    CUES.append((ts - .05, "whoosh_big"))
    starts = sorted({LINES[W[i]["line"]][0] for i in range(SPLIT_END, len(W))})
    for k, t0 in enumerate(starts):
        js(f'tl.set("#punch", {{scale: {1.0 if k % 2 == 0 else 1.1}}}, {t0 + .001:.3f});')
    for k, (a, b, clip, at) in enumerate(FULL_REFS):
        t0, t1 = CUT(a), CUT(b)
        if at is None:                                 # the same clip runs on from the slot before
            at = t0 - CUT(FULL_REFS[k - 1][0]) + (FULL_REFS[k - 1][3] or 0.0)
        if (k + 1 < len(FULL_REFS) and FULL_REFS[k + 1][0] == b) or b == BRAIN_SPAN[0] or (END_CLIP and b == END_CLIP[0]):
            t1 += .1                                   # hold under the next: her frame never flashes between
        vid = nid("fv")
        OVER.append(f'<video id="{vid}" class="fullref" src="assets/video/{clip}.mp4" data-start="{t0:.3f}" data-duration="{t1 - t0:.3f}" '
                    f'data-media-start="{at:.3f}" data-track-index="{5 + k % 2}" muted playsinline></video>')
        show(f"#{vid}", t0, t1)
        if clip.startswith("b_") and k and FULL_REFS[k - 1][2] == clip:
            js(f'tl.set("#{vid}", {{scale: 1.0}}, {t0:.3f});')          # a continuation: no punch, the 3D camera moves
        elif clip.startswith("b_"):
            js(f'tl.fromTo("#{vid}", {{opacity: 0, scale: 1.06}}, {{opacity: 1, scale: 1.0, duration: .35, ease: "power2.out", immediateRender: false}}, {t0:.3f});')
        else:
            js(f'tl.fromTo("#{vid}", {{scale: 1.18, filter: "blur(10px)"}}, {{scale: 1.0, filter: "blur(0px)", duration: .45, ease: "expo.out", immediateRender: false}}, {t0:.3f});')
            js(f'tl.to("#{vid}", {{scale: 1.06, duration: {max(.3, t1 - t0 - .5):.2f}, ease: "none"}}, {t0 + .5:.3f});')
        if k == 0 or FULL_REFS[k - 1][1] != a:
            CUES.append((t0 - .05, "whoosh"))
    if END_CLIP:
        ea, eclip = END_CLIP
        vid = nid("fv")
        OVER.append(f'<video id="{vid}" class="fullref" src="assets/video/{eclip}.mp4" data-start="{CUT(ea):.3f}" data-duration="{DUR - CUT(ea):.3f}" '
                    f'data-media-start="0.000" data-track-index="7" muted playsinline></video>')
        show(f"#{vid}", CUT(ea), DUR)
        js(f'tl.fromTo("#{vid}", {{opacity: 0, scale: 1.08}}, {{opacity: 1, scale: 1.0, duration: .6, ease: "power2.out", immediateRender: false}}, {CUT(ea):.3f});')
        js(f'tl.to("#{vid}", {{scale: 1.05, duration: {DUR - CUT(ea) - .6:.2f}, ease: "none"}}, {CUT(ea) + .6:.3f});')
        CUES.append((CUT(ea) - .05, "shimmer"))
    # graphics, in script order
    stamp(T(wi("doing", L(2))) - .05, CUT(L(3)), "Doing it<br>wrong")
    flip_word(T(wi("nervous", L(3))) - .05, T(wi("present", L(3))) - .1, CUT(L(4)), "THE FUTURE", "THE PRESENT", top=1060)
    for k, n in enumerate((5, 6, 7, 8)):
        sense_card(T(L(n)) - .05, CUT(L(n + 1)) if n < 8 else CUT(wi("one", L(8))), k)
    sense_card(T(wi("one", L(8))) - .05, CUT(L(9)), 4)
    title3d(T(wi("why", L(9))) - .1, CUT(L(10)), "", "Why it <b>works</b>")
    brain_stage()
    lanes(CUT(L(11)) + .05, T(wi("switch", L(11))) - .05, CUT(L(12)) + .1)
    flip_word(T(L(12)) + .1, T(wi("removes", L(12))) - .1, CUT(L(13)), "WHAT IF...?", "WHAT IS.")
    checklist(T(L(13)) + .1, CUT(L(14)) + .1, [(T(wi("engineers", L(13))) - .05, "Engineers"), (T(wi("students", L(13))) - .05, "Students"),
                                              (T(wi("professionals", L(13))) - .05, "Professionals")], "I'VE USED IT WITH")
    strike_to(T(wi("magic", L(14))) - .1, T(wi("but", L(14))) - .05, CUT(L(15)), "Magic", "Neuroscience")
    title3d(T(L(15)) - .05, CUT(L(16)), "SAVE THIS", "For your next<br><b>spiral</b>")
    week(T(wi("every", L(16))) - .1, CUT(L(17)) + .1, T(wi("even", L(16))) - .05)
    train_stage(L(17))
    title3d(T(wi("before", L(17))) - .05, DUR, "", "Train it <b>before</b><br>the panic.", hold=True)
    HIDE.append("#hold")
    js(f'tl.set("#hold", {{opacity: 1}}, {VDUR - .04:.3f});')


def share():
    ref = CUT(SPLIT_END) + sum(CUT(b) - CUT(a) for a, b, _, _ in FULL_REFS) + (DUR - CUT(END_CLIP[0]) if END_CLIP else 0) + CUT(BRAIN_SPAN[1]) - CUT(BRAIN_SPAN[0])
    return ref, ref / DUR


CSS = f"""
@font-face {{ font-family: "Mont"; font-weight: 900; font-style: italic; src: url("assets/fonts/montserrat-latin-900-italic.woff2"); }}
@font-face {{ font-family: "Mont"; font-weight: 800; font-style: italic; src: url("assets/fonts/montserrat-latin-800-italic.woff2"); }}
@font-face {{ font-family: "Fredoka"; font-weight: 600; src: url("assets/fonts/fredoka-latin-600-normal.woff2"); }}
@font-face {{ font-family: "Inter"; font-weight: 800; src: url("assets/fonts/inter-latin-800-normal.woff2"); }}
@font-face {{ font-family: "Inter"; font-weight: 500; src: url("assets/fonts/inter-latin-500-normal.woff2"); }}
* {{ margin: 0; padding: 0; box-sizing: border-box; }}
html, body {{ width: {FW}px; height: {FH}px; overflow: hidden; background: #000; }}
#root {{ position: relative; width: {FW}px; height: {FH}px; overflow: hidden; background: #000; }}
#split, #full {{ position: absolute; inset: 0; opacity: 0; overflow: hidden; }}
#top {{ position: absolute; left: 0; top: 0; width: {FW}px; height: {SEAM}px; overflow: hidden; background: #0b0a0e; perspective: 1400px; }}
.topi {{ position: absolute; max-width: none; opacity: 0; filter: saturate(1.08); }}
#vig {{ position: absolute; inset: 0; z-index: 5; pointer-events: none; background: radial-gradient(ellipse 80% 75% at 50% 45%, rgba(0,0,0,0) 62%, rgba(40,20,0,.18) 100%); }}
#bot {{ position: absolute; left: 0; top: {SEAM}px; width: {FW}px; height: {FH - SEAM}px; overflow: hidden; }}
#bot video {{ width: 100%; height: 100%; object-fit: cover; display: block; }}
#seamline {{ position: absolute; left: 0; top: {SEAM - 2}px; width: {FW}px; height: 4px; background: #fff; z-index: 6; }}
#hook {{ position: absolute; left: 0; width: {FW}px; top: {SEAM}px; transform: translateY(-50%); text-align: center; z-index: 8; }}
#hook .hb {{ display: inline-block; background: #fff; border-radius: 22px; padding: 14px 36px 18px; text-align: left; box-shadow: 0 6px 18px rgba(0,0,0,.2); }}
#hook .hl {{ font: italic 900 62px/1.12 "Mont"; color: #111; letter-spacing: -.01em; white-space: nowrap; }}
#hook .hl b {{ color: #e3202b; font-weight: 900; }}
#fullin, #punch {{ position: absolute; inset: 0; transform-origin: 50% 32%; }}
#fullin video, #hold {{ position: absolute; inset: 0; width: 100%; height: 100%; object-fit: cover; display: block; }}
#hold {{ opacity: 0; }}
#overs {{ position: absolute; inset: 0; perspective: 1400px; }}
.fullref {{ position: absolute; inset: 0; width: 100%; height: 100%; object-fit: cover; opacity: 0; }}
.dkwrap {{ position: absolute; inset: 0; z-index: 7; opacity: 0; perspective: 1600px; }}
.dkglow {{ position: absolute; left: 540px; top: 380px; width: 1100px; height: 800px; margin: -400px 0 0 -550px; opacity: 0;
  background: radial-gradient(ellipse at center, rgba(255,206,110,.6), rgba(255,170,60,.18) 45%, rgba(0,0,0,0) 68%); }}
.dkfan {{ position: absolute; inset: 0; }}
.dkc {{ position: absolute; width: 272px; height: 312px; perspective: 900px; }}
.dkin {{ position: absolute; inset: 0; transform-style: preserve-3d; }}
.dkf, .dkb {{ position: absolute; inset: 0; border-radius: 22px; backface-visibility: hidden; box-shadow: 0 18px 40px rgba(40,15,0,.5); }}
.dkf {{ background: linear-gradient(170deg, #fffaf0, #f4e2bd); border: 5px solid #d4a73a; padding: 18px 14px 16px;
  box-shadow: inset 0 0 0 3px #fffaf0, inset 0 0 0 5px #e7c978, 0 18px 40px rgba(40,15,0,.5);
  display: flex; flex-direction: column; align-items: center; text-align: center; }}
.dkn {{ font: italic 900 80px/1 "Mont"; color: #e3202b; }}
.dkd {{ display: block; width: 64px; height: 4px; margin: 10px 0 14px; border-radius: 2px; background: linear-gradient(90deg, #e7c978, #b8862b, #e7c978); }}
.dks {{ font: italic 900 44px/1.02 "Mont"; color: #1d1208; flex: 1; display: flex; flex-direction: column; justify-content: center; }}
.dke {{ font: 500 25px/1.15 "Inter"; color: #6b5432; }}
.dkr {{ position: absolute; inset: -5px; border-radius: 22px; border: 5px solid #e3202b; opacity: 0;
  box-shadow: 0 0 26px rgba(227,32,43,.85), inset 0 0 18px rgba(227,32,43,.35); }}
.dkb {{ transform: rotateY(180deg); border: 5px solid #d4a73a;
  background: radial-gradient(circle at 50% 50%, #f2c94c 0 16px, #8e1424 17px 24px, #f2c94c 25px 27px, rgba(0,0,0,0) 28px),
    repeating-conic-gradient(from 0deg at 50% 50%, rgba(242,201,76,.42) 0 7deg, rgba(0,0,0,0) 7deg 20deg),
    radial-gradient(circle at 50% 50%, #9a1628, #4a0610 75%); }}
.ringwrap {{ position: absolute; left: 0; right: 0; top: 150px; height: 560px; perspective: 1600px; opacity: 0; z-index: 7; }}
#full ~ .ringwrap, .ringwrap.face {{ top: 200px; }}
.ring {{ position: absolute; left: 50%; top: 50%; width: 0; height: 0; transform-style: preserve-3d; }}
.tile {{ position: absolute; left: -150px; top: -190px; width: 300px; height: 380px; border-radius: 28px; padding: 28px 24px;
  background: linear-gradient(160deg, #ffffff, #f1ece6); box-shadow: 0 20px 50px rgba(0,0,0,.45); backface-visibility: hidden;
  display: flex; flex-direction: column; justify-content: space-between; }}
.tn {{ font: italic 900 92px/1 "Mont"; color: #e3202b; }}
.ts {{ font: italic 900 46px/1.05 "Mont"; color: #111; }}
.te {{ font: 500 28px/1.2 "Inter"; color: #555; }}
.ecard {{ position: absolute; left: 0; right: 0; top: 240px; text-align: center; z-index: 9; opacity: 0; perspective: 1400px; }}
.card3d {{ display: inline-flex; align-items: center; gap: 30px; background: #fff; border-radius: 30px; padding: 26px 46px 26px 30px;
  box-shadow: 0 26px 60px rgba(0,0,0,.4), 0 0 0 6px rgba(255,255,255,.25); transform-style: preserve-3d; text-align: left; }}
.cnum {{ width: 150px; height: 150px; border-radius: 26px; background: #e3202b; color: #fff; display: grid; place-items: center;
  font: italic 900 88px/1 "Mont"; box-shadow: inset 0 -10px 0 rgba(0,0,0,.18); }}
.csk {{ font: italic 900 74px/1 "Mont"; color: #111; letter-spacing: -.01em; }}
.cen {{ font: 800 40px/1.2 "Inter"; color: #e3202b; margin-top: 10px; }}
.dots {{ margin-top: 24px; display: flex; justify-content: center; gap: 14px; }}
.dots i {{ width: 26px; height: 26px; border-radius: 7px; background: rgba(255,255,255,.55); box-shadow: 0 4px 10px rgba(0,0,0,.3); }}
.dots i.done {{ background: #fff; }}
.dots i.on {{ background: #e3202b; transform: scale(1.25); }}
.flipw {{ position: absolute; left: 0; right: 0; top: 260px; text-align: center; z-index: 9; opacity: 0; perspective: 1200px; }}
.fin {{ display: inline-block; position: relative; width: 880px; height: 200px; transform-style: preserve-3d; }}
.ff, .fb {{ position: absolute; inset: 0; border-radius: 30px; display: grid; place-items: center; backface-visibility: hidden;
  font: italic 900 118px/1 "Mont"; letter-spacing: .02em; box-shadow: 0 26px 60px rgba(0,0,0,.4); }}
.ff {{ background: #fff; color: #111; }}
.fb {{ background: #e3202b; color: #fff; transform: rotateX(180deg); }}
.strk {{ position: absolute; left: 0; right: 0; top: 230px; text-align: center; z-index: 9; opacity: 0; perspective: 1200px; }}
.sa {{ display: inline-block; position: relative; font: italic 900 72px/1 "Mont"; color: #111; background: #fff; padding: 14px 30px 18px; border-radius: 20px; box-shadow: 0 14px 34px rgba(0,0,0,.3); }}
.sl {{ position: absolute; left: 16px; right: 16px; top: 46%; height: 14px; background: #e3202b; border-radius: 8px; transform-origin: 0 50%; }}
.sb {{ display: block; width: max-content; margin: 18px auto 0; font: italic 900 86px/1 "Mont"; color: #fff; background: #e3202b;
  padding: 10px 40px 18px; border-radius: 22px; box-shadow: 0 20px 50px rgba(0,0,0,.4); }}
.t3 {{ position: absolute; left: 0; right: 0; top: 250px; text-align: center; z-index: 9; opacity: 0; perspective: 1200px; }}
.t3s {{ display: inline-block; font: 800 30px/1 "Inter"; letter-spacing: .3em; color: #fff; background: #e3202b; padding: 12px 22px; border-radius: 10px; }}
.t3b {{ margin: 22px auto 0; width: max-content; font: italic 900 92px/1.05 "Mont"; color: #111; background: #fff; padding: 22px 44px 28px;
  border-radius: 26px; box-shadow: 0 24px 60px rgba(0,0,0,.4); }}
.check {{ position: absolute; left: 90px; right: 90px; top: 150px; z-index: 9; opacity: 0; perspective: 1200px; }}
.chd {{ display: inline-block; font: 800 26px/1 "Inter"; letter-spacing: .22em; color: #fff; background: #e3202b; padding: 12px 20px; border-radius: 10px; margin-bottom: 18px; }}
.crow {{ display: flex; align-items: center; gap: 22px; background: #fff; border-radius: 20px; padding: 18px 24px; margin-bottom: 14px;
  box-shadow: 0 14px 34px rgba(0,0,0,.35); transform-origin: 50% 0%; }}
.ckn {{ font: italic 900 44px/1 "Mont"; color: #e3202b; }}
.ckt {{ flex: 1; font: italic 900 46px/1.05 "Mont"; color: #111; }}
.ckb {{ width: 50px; height: 50px; border-radius: 50%; background: #13a45c; color: #fff; display: grid; place-items: center; font: 800 30px/1 "Inter"; }}
#kw {{ position: absolute; left: 0; right: 0; top: 260px; text-align: center; z-index: 11; opacity: 0; perspective: 1200px; }}
#kw .kwl {{ display: inline-block; font: 800 30px/1 "Inter"; letter-spacing: .3em; color: #fff; background: #111; padding: 12px 24px; border-radius: 10px; }}
#kw .kwb {{ margin: 18px auto 0; width: max-content; font: italic 900 110px/1 "Mont"; color: #e3202b; background: #fff; padding: 20px 46px 26px;
  border-radius: 26px; box-shadow: 0 24px 60px rgba(0,0,0,.4); }}
#kw .kws {{ margin-top: 18px; font: 800 34px/1.2 "Inter"; color: #fff; text-shadow: 0 3px 14px rgba(0,0,0,.6); }}
.topv {{ position: absolute; left: 0; top: 0; width: {FW}px; height: {SEAM}px; object-fit: cover; opacity: 0; }}
#quote {{ position: absolute; left: 24px; top: 520px; width: 400px; text-align: left; z-index: 7; opacity: 0; }}
#quote .qb {{ position: relative; display: inline-block; background: #fff; border-radius: 34px; padding: 18px 22px 22px; max-width: 860px;
  font: italic 900 40px/1.08 "Mont"; color: #111; box-shadow: 0 18px 40px rgba(0,0,0,.28); }}
#quote .qb b {{ color: #e3202b; }}
#quote .qb::after {{ content: ""; position: absolute; left: 70px; top: -30px; border: 16px solid transparent; border-bottom: 22px solid #fff; border-left: 18px solid #fff; }}
.stamp {{ position: absolute; left: 0; right: 0; top: 330px; text-align: center; z-index: 9; opacity: 0; }}
.spb {{ display: inline-block; font: italic 900 84px/1.04 "Mont"; color: #e3202b; text-transform: uppercase; padding: 18px 40px 24px;
  border: 12px solid #e3202b; border-radius: 26px; background: rgba(255,255,255,.88); box-shadow: 0 20px 50px rgba(0,0,0,.4); }}
.t3b b {{ color: #e3202b; }}
.bt, .pw, .meter, .srep, .alarm {{ position: absolute; opacity: 0; }}
.bt, .pw, .srep {{ inset: 0; z-index: 8; }}
.btg, .btr {{ position: absolute; border-radius: 50%; }}
.btr {{ border: 6px solid; background: none; }}
.btl {{ position: absolute; inset: 0; width: 100%; height: 100%; }}
.btl polyline {{ fill: none; stroke: #fff; stroke-width: 5; stroke-dasharray: 1400; filter: drop-shadow(0 2px 6px rgba(0,0,0,.6)); }}
.btlab {{ position: absolute; background: #fff; border-radius: 18px; padding: 14px 26px 16px; box-shadow: 0 8px 22px rgba(0,0,0,.35); }}
.btlab.right {{ right: 60px; text-align: right; }} .btlab.left {{ left: 60px; }}
.btlab b {{ display: block; font: italic 900 58px/1.02 "Mont"; color: #111; }}
.btlab.m-alarm b {{ color: #e3202b; }}
.btlab span {{ display: block; margin-top: 6px; font: 800 26px/1 "Inter"; letter-spacing: .2em; color: #555; text-transform: uppercase; }}
.alarm {{ inset: 0; z-index: 7; box-shadow: inset 0 0 170px 40px rgba(240,112,112,.6); }}
#bstage {{ position: absolute; inset: 0; overflow: hidden; opacity: 0; }}
#tstage {{ position: absolute; inset: 0; overflow: hidden; opacity: 0; }}
#tstage .bsbg {{ position: absolute; inset: 0; background: radial-gradient(ellipse 70% 40% at 50% 42%, #e9e2ff 0%, rgba(233,226,255,0) 70%), linear-gradient(180deg, #f4f1ff 0%, #fbeef0 55%, #fde3d6 100%); }}
#tstage .bk {{ position: absolute; border-radius: 50%; background: radial-gradient(circle, rgba(255,255,255,.95) 0%, rgba(255,236,226,.5) 45%, rgba(255,236,226,0) 70%); }}
#tstage .tbrain {{ position: absolute; left: 240px; top: 470px; overflow: visible; filter: drop-shadow(0 26px 30px rgba(150,90,140,.28)); }}
#tstage .tbody {{ transform-origin: 300px 420px; transform-box: view-box; }}
#tstage .tshield {{ position: absolute; left: 180px; top: 450px; width: 720px; height: 720px; border-radius: 50%; opacity: 0;
  border: 8px solid rgba(90,225,215,.9); background: radial-gradient(circle, rgba(120,240,230,0) 55%, rgba(120,240,230,.22) 100%); }}
#tstage .tsp {{ position: absolute; font-size: 58px; color: #ffc94a; opacity: 0; text-shadow: 0 0 18px rgba(255,200,80,.8); }}
#tstage .tcloud {{ position: absolute; left: 730px; top: 690px; width: 300px; text-align: center; opacity: 0; }}
#tstage .tcloud b {{ display: inline-block; margin-top: -26px; background: #fff; color: #e3202b; border-radius: 12px; padding: 8px 16px 10px;
  font: italic 900 38px/1 "Mont"; box-shadow: 0 8px 20px rgba(0,0,0,.25); }}
#tstage .tmeter {{ position: absolute; left: 190px; width: 700px; top: 1130px; text-align: center; opacity: 0; }}
#tstage .tmeter span {{ display: inline-block; font: 800 28px/1 "Inter"; letter-spacing: .24em; color: #fff; background: #12a594; padding: 10px 18px; border-radius: 10px; }}
#tstage .tbar {{ margin-top: 16px; height: 34px; border-radius: 17px; background: rgba(255,255,255,.85); padding: 6px; box-shadow: 0 8px 22px rgba(120,80,140,.2); }}
#tstage .tbar i {{ display: block; height: 100%; border-radius: 12px; background: linear-gradient(90deg, #7be3d6, #19b3a3); transform-origin: 0 50%; transform: scaleX(0); }}
#brain3d {{ position: absolute; inset: 0; width: 100%; height: 100%; }}
.bt.anch .btg, .bt.anch .btr {{ display: none; }}
#bstage .bsbg {{ position: absolute; inset: 0; background: radial-gradient(ellipse 70% 40% at 45% 38%, #e9e2ff 0%, rgba(233,226,255,0) 70%), linear-gradient(180deg, #f4f1ff 0%, #fbeef0 55%, #fde3d6 100%); }}
#bstage .bk {{ position: absolute; border-radius: 50%; background: radial-gradient(circle, rgba(255,255,255,.95) 0%, rgba(255,236,226,.5) 45%, rgba(255,236,226,0) 70%); }}
#bbrain {{ position: absolute; inset: 0; transform-origin: 45% 40%; }}
#bbrain img {{ position: absolute; left: 0; top: 0; width: {FW}px; height: {FH}px; }}
#bbrain .brs {{ filter: drop-shadow(0 0 10px rgba(255,140,170,.55)); }}
#bbrain .bgl {{ position: absolute; left: 140px; top: 380px; width: 720px; height: 720px; border-radius: 50%; background: radial-gradient(circle, rgba(255,186,196,.75) 0%, rgba(255,214,200,.35) 45%, rgba(255,214,200,0) 70%); }}
#bbrain .bsps {{ position: absolute; inset: 0; width: 100%; height: 100%; }}
#bbrain .bsps path {{ fill: none; stroke: #ffc35a; stroke-width: 9; stroke-linecap: round; filter: drop-shadow(0 0 8px #ffb347); }}
#bbrain .cfl {{ position: absolute; width: 900px; height: 900px; border-radius: 50%; opacity: 0; background: radial-gradient(circle, rgba(255,176,64,.75) 0%, rgba(255,196,110,.4) 40%, rgba(255,210,150,0) 70%); }}
#bbrain .cds {{ position: absolute; inset: 0; }}
#bbrain .cd {{ position: absolute; border-radius: 50%; opacity: 0; background: radial-gradient(circle at 35% 35%, #fff4d6 0%, #ffc24d 45%, #f28c28 100%); box-shadow: 0 0 14px rgba(255,170,60,.8); }}
#bbrain .pfd {{ position: absolute; width: 460px; height: 460px; border-radius: 50%; opacity: 0; background: radial-gradient(circle, rgba(225,214,208,.92) 0%, rgba(225,214,208,.6) 45%, rgba(225,214,208,0) 70%); }}
#bstage .bars {{ position: absolute; inset: 0; width: 100%; height: 100%; }}
#bstage .bars path {{ fill: none; stroke: #e8506e; stroke-width: 8; stroke-linecap: round; stroke-dasharray: 900; }}
#bstage .bchip {{ position: absolute; left: 60px; opacity: 0; background: #fff; border-radius: 16px; padding: 12px 24px 14px; font: italic 900 44px/1 "Mont"; color: #e3202b; box-shadow: 0 8px 22px rgba(160,80,60,.25); }}
#bstage .bchip.bc1 {{ font-size: 38px; color: #111; }}
.meter {{ right: 70px; top: 470px; width: 190px; height: 820px; z-index: 9; }}
.mlab {{ background: #fff; border-radius: 14px; padding: 10px 0 12px; text-align: center; font: italic 900 30px/1 "Mont"; color: #111; }}
.mlab em {{ display: inline-block; font-style: normal; color: #e3202b; }}
.mtube {{ position: relative; margin: 18px auto 0; width: 92px; height: 700px; border: 7px solid #fff; border-radius: 46px; overflow: hidden;
  background: rgba(0,0,0,.35); box-shadow: 0 8px 26px rgba(0,0,0,.45); }}
.mtube i {{ position: absolute; left: 0; width: 26px; height: 4px; background: rgba(255,255,255,.7); z-index: 2; }}
.mfill {{ position: absolute; left: 0; right: 0; bottom: 0; height: 100%; transform-origin: 50% 100%;
  background: linear-gradient(0deg, #8f0d14, #e3202b 60%, #ff6a4d); }}
.srk {{ position: absolute; left: 0; right: 0; text-align: center; opacity: 0; }}
.srk .spb {{ display: inline-block; font-size: 64px; }}
.srt {{ display: block; width: max-content; margin: 12px auto 0; font: 800 28px/1 "Inter"; letter-spacing: .3em; color: #fff; background: #111; padding: 8px 16px; border-radius: 8px; }}
.pw svg {{ position: absolute; inset: 0; width: 100%; height: 100%; }}
.pw path {{ fill: none; stroke-width: 12; stroke-linecap: round; }}
.pw .pws {{ stroke-width: 16; }}
.pwlab {{ position: absolute; left: 0; right: 0; margin: 0 auto; width: max-content; background: #fff; border-radius: 18px; border: 0 solid;
  border-left-width: 12px; padding: 14px 30px 16px; text-align: center; box-shadow: 0 8px 22px rgba(0,0,0,.35); }}
.pwlab b {{ display: block; font: italic 900 56px/1.02 "Mont"; color: #111; }}
.pwlab span {{ display: block; margin-top: 6px; font: 800 26px/1 "Inter"; letter-spacing: .2em; color: #555; text-transform: uppercase; }}
.ckb.x {{ background: #e3202b; }}
.cap {{ position: absolute; left: 0; width: {FW}px; text-align: center; opacity: 0; z-index: 10; }}
.cap span {{ display: inline-block; background: #fff; color: #000; font: 600 46px/1 "Fredoka"; padding: 10px 20px 12px; border-radius: 12px; }}
.bchip.bone {{ left: 0; right: 0; margin: 0 auto; width: max-content; color: #0f8f86; font-size: 46px; }}
.cdn {{ position: absolute; left: 0; right: 0; text-align: center; z-index: 7; opacity: 0; }}
.cdrow {{ display: flex; justify-content: center; gap: 18px; }}
.cdt {{ width: 150px; height: 150px; border-radius: 30px; background: #fff; display: grid; place-items: center; font: italic 900 104px/1 "Mont";
  color: #e3202b; box-shadow: 0 16px 36px rgba(0,0,0,.3), inset 0 -8px 0 rgba(0,0,0,.06); opacity: 0; }}
.cdl {{ display: inline-block; margin-top: 18px; font: 800 30px/1 "Inter"; letter-spacing: .22em; color: #fff; background: #e3202b; padding: 12px 22px; border-radius: 10px; }}
.tmr {{ position: absolute; right: 50px; top: 60px; width: 200px; height: 200px; z-index: 7; opacity: 0; }}
.tmr svg {{ position: absolute; inset: 0; width: 100%; height: 100%; transform: rotate(-90deg); }}
.tmr circle {{ fill: none; stroke-width: 18; }}
.tmb {{ fill: #fff !important; stroke: rgba(227,32,43,.18); }}
.tmf {{ stroke: #e3202b; stroke-linecap: round; stroke-dasharray: 528; }}
.tmt {{ position: absolute; inset: 0; display: grid; place-items: center; font: italic 900 78px/1 "Mont"; color: #111; }}
.tmt small {{ font-size: 40px; color: #e3202b; }}
.lanes {{ position: absolute; inset: 0; z-index: 8; opacity: 0; }}
.lane {{ position: absolute; top: 1110px; }}
.lane b {{ position: relative; display: inline-block; background: #fff; border-radius: 14px; padding: 10px 18px 12px; --strike: 0;
  font: italic 900 44px/1 "Mont"; white-space: nowrap; box-shadow: 0 8px 22px rgba(0,0,0,.3); }}
.lane b::after {{ content: ""; position: absolute; left: 10px; right: 10px; top: 50%; height: 6px; border-radius: 3px; background: #e3202b;
  transform: scaleX(var(--strike)); transform-origin: 0 50%; }}
.lane.l0 {{ left: 120px; }}
.lane.l0 b {{ color: #e3202b; }}
.lane.l1 {{ right: 120px; }}
.lane.l1 b {{ color: #0f8f86; }}
.week {{ position: absolute; left: 0; right: 0; top: 230px; text-align: center; z-index: 9; opacity: 0; perspective: 1200px; }}
.whd {{ display: inline-block; font: 800 32px/1 "Inter"; letter-spacing: .26em; color: #fff; background: #e3202b; padding: 12px 22px; border-radius: 10px; }}
.wrow {{ display: flex; justify-content: center; gap: 14px; margin-top: 22px; }}
.wd {{ width: 118px; height: 150px; border-radius: 22px; background: #fff; box-shadow: 0 14px 30px rgba(0,0,0,.3);
  display: flex; flex-direction: column; align-items: center; justify-content: center; gap: 10px; }}
.wd span {{ font: italic 900 44px/1 "Mont"; color: #111; }}
.wd i {{ width: 54px; height: 54px; border-radius: 50%; background: #13a45c; color: #fff; display: grid; place-items: center; font: 800 30px/1 "Inter"; font-style: normal; }}
.wcalm {{ display: inline-block; margin-top: 24px; font: italic 900 56px/1 "Mont"; color: #0f8f86; background: #fff; padding: 14px 30px 18px; border-radius: 20px; box-shadow: 0 14px 30px rgba(0,0,0,.3); }}
.ecard {{ top: 220px !important; }}
.cen {{ color: #555 !important; font-size: 36px !important; }}
"""


def main():
    layout()
    captions()
    hook = '<div id="hook"><div class="hb">' + "".join(f'<div class="hl">{l}</div>' for l in HOOK) + '</div></div>'
    html = f"""<!doctype html>
<html lang="en" data-resolution="portrait">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width={FW}, height={FH}" />
    <title>Kokila panic 5-4-3-2-1 9x16</title>
    <script src="assets/vendor/gsap.min.js"></script>
    <style>{CSS}</style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{DUR}" data-fps="{FPS}" data-width="{FW}" data-height="{FH}">
      <div id="full"><div id="fullin"><div id="punch"><video id="vfull" class="clip" src="assets/video/face_full.mp4" data-start="0" data-duration="{VDUR}" data-track-index="1" muted playsinline></video><img id="hold" src="assets/img/last_full.png" alt=""></div></div>
        <div id="overs">{"".join(OVER)}</div></div>
      <div id="split">
        <div id="top">{"".join(TOPV)}</div>
        <div id="bot"><video id="vsplit" class="clip" src="assets/video/face_split.mp4" data-start="0" data-duration="{VDUR}" data-track-index="2" muted playsinline></video></div>
        <div id="seamline"></div>{hook}
      </div>
      {"".join(POST)}
      <audio id="voice" src="assets/audio/voice.wav" data-start="0" data-duration="{VDUR}" data-track-index="10" data-volume="1"></audio>
    </div>
    <script>
      window.__BRAIN_CFG = {json.dumps(BRAIN_CFG)};
      window.__hf = window.__hf || {{}}; window.__hf.buildReady = window.__hf.buildReady || {{}};
      window.__hf.buildReady["brain3d"] = new Promise(function (res) {{ window.__brainReady = res; }});
    </script>
    <script type="module" src="assets/brain3d.js"></script>
    <script>
      window.__timelines = window.__timelines || {{}};
      const tl = gsap.timeline({{ paused: true }});
      gsap.set({json.dumps(list(dict.fromkeys(HIDE)))}, {{opacity: 0}});
{start_states()}
{chr(10).join(A)}
      tl.set({{}}, {{}}, {DUR});
      tl.time({DUR}, true); tl.time(0, true);
      window.__timelines["main"] = tl;
    </script>
  </body>
</html>
"""
    open(os.path.join(ROOT, "index.html"), "w", encoding="utf-8").write(html)
    ev = sorted(({"t": round(t, 3), "type": k} for t, k in CUES if 0 <= t < DUR), key=lambda e: e["t"])
    json.dump(ev, open(os.path.join(ROOT, "plan", "sfx_events.json"), "w"), indent=0)
    ref, sh = share()
    print(f"reference {ref:.2f} s of {DUR:.2f} s = {sh:.0%} (target {REF_SHARE:.0%}); her full frame {1 - sh:.0%}; {len(ev)} sound moments")


if __name__ == "__main__":
    main()
