"""Dr S Kokila, "Adult problems are childhood wounds in disguise", 9:16: writes index.html.

Her edit template (brands/dr-kokila/brand.md, "Edit template"), as in kokila-sixthings-9x16:
- Opening split: literal stock clips in the top (a parent scolding a child, the child alone), her face below, white seam
  line, the hook in her box style (white rounded box, Montserrat Black Italic, red key words); the parent's sentence
  "Why can't you be more like him?" pops up as a speech bubble.
- Full-screen B-roll literal to the line (brain, tiger, a disappointed parent, cortisol, the child crying, the years),
  her face with a "shut down" list (confidence, decision-making, focus), "Personality trait" struck into "Biological
  response", a 3D card flip "TRAINED" -> "RETRAINED", a save card and the closing line "It wasn't their fault."
- Captions: her small white rounded boxes, black Fredoka; low, clear of her lips.
- No music (her standard); light sound effects (build/sfx_sheet.py). No transition packs. Stock: Pexels, Indian
  people or no faces, nothing religious (plan/broll_picks.json).
- The "IQ by 15%" claim is hers (spoken) and is not put on screen as a stat.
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
HOOK = ['Adult problems are', '<b>childhood wounds</b>', 'in disguise']
REF_SHARE = .40


def js(s):
    A.append("      " + s)


FROMTO = re.compile(r'tl\.fromTo\("([^"]+)", (\{[^{}]*\}), \{.*\}, ([0-9.]+)\);$')


def start_states():
    """gsap.set each target to the from-state of its first fromTo. With immediateRender: false, GSAP sends a target
    back to its pre-tween state whenever the playhead is before the tween; without this, that state was the plain CSS
    (fully visible), so entrances showed for a frame, popped to invisible and faded in."""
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
    if i and W[i - 1]["line"] == W[i]["line"]:
        return W[i]["s"] - .04
    return LINES[W[i]["line"]][0]


def line_end(i):
    return LINES[W[i]["line"]][1]


def word(i):
    return re.sub(r"[,.?!]", "", W[i]["text"]).strip()


def show(sel, t0, t1):
    HIDE.append(sel)
    js(f'tl.set("{sel}", {{opacity: 1}}, {max(0, t0):.3f});')
    if t1 < DUR:
        js(f'tl.set("{sel}", {{opacity: 0}}, {t1:.3f});')


SPLIT_END = 32                        # the split runs to "That's it." (after the parent's sentence)
# top of the split: (start word, clip in assets/video, media start); cross-dissolves between them
TOP_VIDS = [(0, "t_hook", 0.0)]   # v9: generated mother-and-son scene (she reads his paper, then says the line; his eyes drop)
QUOTE = (25, 32, "Why can't you be more like <b>him?</b>")
# v8 (owner: clips should feel positive and look beautiful): warm, soft-light clips; the brain still recoloured light
FULL_REFS = [(49, 52, "f_tiger", 0.0),         # a tiger and   (Bengal tiger on a forest track)
             (52, 55, "f_boy", 0.0),           # a parent's disappointment.   (the hook's boy, eyes down, hurt)
             (87, 96, "f_rain", 0.0),          # And tells you one thing, you're not good enough.   (rain on glass, golden bokeh)
             (96, 100, "f_years", 0.0),        # On repeat for years.   (clouds drifting, the stamp slams again and again)
             (112, 118, "f_broken", 0.0),      # Which means you were never broken.   (reaching for the sun)
             (118, 129, "f_road", 0.0),        # Your brain was just doing what it was trained to do.   (one winding road: the trained path)
             (129, 135, "f_sunrise", 0.0)]     # And what's trained can be retrained.   (sunrise over mist, a new pathway)
# v10 (owner: "animated brain part demonstrations that look positive toned", the cortisol one too): the brain lines on a
# warm cream-peach stage, drawn in, gold signals running through it, the amygdala glowing, both threats flowing into it,
# amber cortisol flooding out of it, the prefrontal cortex dimming. Spans of words, as in FULL_REFS.
BRAIN_SPANS = [(36, 43), (55, 87)]
END_CLIP = (151, "f_hug")                      # They need to know it wasn't their fault.   (mother and daughter, golden hour) to the end


# ------------------------------------------------------------------------------------------------ captions
FUNC = {"the", "a", "is", "to", "and", "of", "you", "your", "it", "by", "or", "are", "that", "them", "with", "in",
        "from", "these", "just", "i'll", "do", "but", "so", "if", "this", "and", "like", "less"}


def chunks(a, b, maxw=3, maxc=18):
    out, cur = [], []
    for i in range(a, b):
        cur.append(i)
        txt = " ".join(word(j) for j in cur)
        end = W[i]["text"][-1] in ",.?" or i + 1 == b or W[i + 1]["line"] != W[i]["line"]
        if (len(cur) >= maxw or len(txt) >= maxc or end) and (end or word(i).lower() not in FUNC or len(cur) >= maxw + 1):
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
        txt = " ".join(W[j]["text"].rstrip(",") for j in c)
        POST.append(f'<div class="cap" id="{i}" style="top:{top}px"><span>{txt}</span></div>')
        show(f"#{i}", t0, t1)
        js(f'tl.fromTo("#{i} span", {{scale: .86, y: 10}}, {{scale: 1, y: 0, duration: .18, ease: "back.out(2.5)", immediateRender: false}}, {t0:.3f});')


# ------------------------------------------------------------------------------------------------ 3D pieces
def flip_word(t0, t_flip, t1, front, back):
    """a 3D card shows one word, then flips over to the other"""
    i = nid("fw")
    POST.append(f'<div class="flipw" id="{i}"><div class="fin"><div class="ff">{front}</div><div class="fb">{back}</div></div></div>')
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


# ------------------------------------------------------------------------------------------------ layout
def layout():
    ts = CUT(SPLIT_END)
    show("#split", 0, ts)
    for k, (i, clip, at) in enumerate(TOP_VIDS):
        t0 = 0.0 if i == 0 else CUT(i)
        t1 = ts if k + 1 == len(TOP_VIDS) else CUT(TOP_VIDS[k + 1][0])
        a0 = max(0, t0 - .25)                         # cross-dissolve: the next clip fades in over this one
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
    qa, qb, qt = QUOTE                                 # the parent's sentence as a speech bubble over the top clip
    t0, t1 = T(qa) - .05, CUT(qb)
    TOPV.append(f'<div id="quote"><div class="qb">{qt}</div></div>')
    show("#quote", t0, t1)
    js(f'tl.fromTo("#quote .qb", {{scale: .4, opacity: 0, rotation: -8}}, {{scale: 1, opacity: 1, rotation: -2, duration: .45, ease: "back.out(2.2)", immediateRender: false}}, {t0:.3f});')
    js(f'tl.to("#quote .qb", {{x: 6, duration: .06, repeat: 5, yoyo: true, ease: "none"}}, {T(31) - .05:.3f});')
    CUES.extend([(t0, "pop"), (T(31) - .05, "hit")])
    js('tl.fromTo("#hook .hb", {scale: 1.2, opacity: 0, rotation: -2}, {scale: 1, opacity: 1, rotation: 0, duration: .5, ease: "back.out(2)", immediateRender: false}, 0.02);')
    js('tl.fromTo("#hook .hl", {y: 18, opacity: 0}, {y: 0, opacity: 1, duration: .4, ease: "expo.out", stagger: .08, immediateRender: false}, .1);')
    CUES.append((0.0, "boom"))
    # full: her face with a jump-cut punch-in on alternate lines; full-screen footage on some lines
    show("#full", ts, DUR)
    js(f'tl.fromTo("#fullin", {{scale: 1.25, filter: "blur(14px)"}}, {{scale: 1, filter: "blur(0px)", duration: .45, ease: "expo.out", immediateRender: false}}, {ts:.3f});')
    CUES.append((ts - .05, "whoosh_big"))
    starts = sorted({LINES[W[i]["line"]][0] for i in range(SPLIT_END, len(W))})
    for k, t0 in enumerate(starts):
        js(f'tl.set("#punch", {{scale: {1.0 if k % 2 == 0 else 1.1}}}, {t0 + .001:.3f});')
    for k, (a, b, clip, at) in enumerate(FULL_REFS):
        t0, t1 = CUT(a), CUT(b)
        if (k + 1 < len(FULL_REFS) and FULL_REFS[k + 1][0] == b) or any(sa == b for sa, _ in BRAIN_SPANS):   # hold under the next: her frame never flashes between
            t1 += .1
        vid = nid("fv")
        OVER.append(f'<video id="{vid}" class="fullref" src="assets/video/{clip}.mp4" data-start="{t0:.3f}" data-duration="{t1 - t0:.3f}" '
                    f'data-media-start="{at:.3f}" data-track-index="{5 + k % 2}" muted playsinline></video>')
        show(f"#{vid}", t0, t1)
        js(f'tl.fromTo("#{vid}", {{scale: 1.18, filter: "blur(10px)"}}, {{scale: 1.0, filter: "blur(0px)", duration: .45, ease: "expo.out", immediateRender: false}}, {t0:.3f});')
        js(f'tl.to("#{vid}", {{scale: 1.06, duration: {max(.3, t1 - t0 - .5):.2f}, ease: "none"}}, {t0 + .5:.3f});')
        if k == 0 or FULL_REFS[k - 1][1] != a:            # no whoosh on a quick cut from one clip to the next
            CUES.append((t0 - .05, "whoosh"))
    ea, eclip = END_CLIP                               # the closing clip runs under the last title to the end
    vid = nid("fv")
    OVER.append(f'<video id="{vid}" class="fullref" src="assets/video/{eclip}.mp4" data-start="{CUT(ea):.3f}" data-duration="{DUR - CUT(ea):.3f}" '
                f'data-media-start="0.000" data-track-index="7" muted playsinline></video>')
    show(f"#{vid}", CUT(ea), DUR)
    js(f'tl.fromTo("#{vid}", {{opacity: 0, scale: 1.08}}, {{opacity: 1, scale: 1.0, duration: .6, ease: "power2.out", immediateRender: false}}, {CUT(ea):.3f});')
    js(f'tl.to("#{vid}", {{scale: 1.05, duration: {DUR - CUT(ea) - .6:.2f}, ease: "none"}}, {CUT(ea) + .6:.3f});')
    CUES.append((CUT(ea) - .05, "shimmer"))
    AMY, PFC = (430, 800), (285, 680)           # on the brain stage (1080x1920): amygdala, prefrontal cortex
    brain_stage(AMY, PFC)
    brain_tag(T(39) - .05, CUT(43), *AMY, 150, 130, "AMYGDALA", "threat system", side="right", ly=380)
    title3d(T(50) - .05, CUT(52), "", "Tiger")
    title3d(T(53) - .05, CUT(55), "", "Parent's<br>disappointment")
    alarm_edge(CUT(55), CUT(62))
    brain_tag(T(55) - .05, CUT(62), *AMY, 170, 150, "DANGER", "both, to the amygdala", side="right", ly=1190)
    meter(T(64) - .1, CUT(69), "CORTISOL")
    brain_tag(T(72) - .1, T(80) - .1, *PFC, 330, 330, "PREFRONTAL CORTEX", "confidence &middot; focus", mode="off",
              t_hit=T(74) + .25, side="left", ly=380)
    checklist(T(80) - .05, T(87) + .05, [(T(82) - .05, "Confidence"), (T(83) - .05, "Decision-making"), (T(86) - .05, "Focus")],
              "PREFRONTAL CORTEX: SHUT DOWN", "&#10005;", bad=True)
    stamp(T(92) - .05, CUT(96) + .1, "You're not<br>good enough")
    stamp_repeat(CUT(96) + .05, CUT(100), "You're not<br>good enough", ["AGE 6", "AGE 12", "AGE 18"])
    strike_to(T(100) - .05, T(105) - .05, line_end(111), "Personality trait", "Biological response")
    pathway(CUT(118), CUT(129), [(600, 850), (430, 930), (490, 1040), (640, 1110), (900, 1200), (1010, 1290), (1050, 1380),
                                 (1000, 1480), (930, 1600), (870, 1710), (780, 1800), (600, 1860), (500, 1880)],   # along the road in f_road
            "THREAT &rarr; ALARM", "a trained pathway", ly=330)
    flip_word(T(129) - .05, T(132) - .1, CUT(135), "TRAINED", "RETRAINED")
    pathway(T(130) - .05, CUT(135), [(120, 1000), (320, 640), (520, 1060), (700, 760), (820, 560), (900, 820), (980, 620)],
            "NEW PATHWAY", "it can be rewired", color="46,204,113", loops=False, ly=1080)
    title3d(T(135) - .05, line_end(150), "SAVE THIS", "Send it to someone<br>who needs it")
    title3d(T(151) - .05, DUR, "", "It wasn't<br><b>their fault.</b>", hold=True)
    HIDE.append("#hold")
    js(f'tl.set("#hold", {{opacity: 1}}, {VDUR - .04:.3f});')


def stamp(t0, t1, txt):
    """a red stamp slams onto the footage, then the words echo (on repeat)"""
    i = nid("sp")
    POST.append(f'<div class="stamp" id="{i}"><div class="spb">{txt}</div></div>')
    show(f"#{i}", t0, t1)
    js(f'tl.fromTo("#{i} .spb", {{scale: 2.4, opacity: 0, rotation: -14}}, {{scale: 1, opacity: 1, rotation: -6, duration: .32, ease: "power4.in", immediateRender: false}}, {t0:.3f});')
    js(f'tl.fromTo("#{i}", {{x: -10}}, {{x: 10, duration: .05, repeat: 3, yoyo: true, ease: "none", immediateRender: false}}, {t0 + .32:.3f});')
    js(f'tl.set("#{i}", {{x: 0}}, {t0 + .52:.3f});')
    js(f'tl.to("#{i}", {{opacity: 0, scale: .9, duration: .25, ease: "power2.in"}}, {t1 - .25:.3f});')
    CUES.append((t0 + .3, "stamp"))


def brain_tag(t0, t1, x, y, w, h, label, sub, mode="alarm", t_hit=None, side="right", ly=None):
    """a glowing region on the brain clip (x, y = its centre on the 1080x1920 frame; w x h its size), a leader line and
    a label. mode "alarm": red glow pulses with ripples; "off": the region glows, then at t_hit flickers and goes dark"""
    i = nid("bt")
    col = "227,32,43" if mode == "alarm" else "120,220,255"
    ly = y - 260 if ly is None else ly
    lx = 120 if side == "left" else FW - 120
    POST.append(f'<div class="bt" id="{i}">'
                f'<div class="btg" style="left:{x - w / 2:.0f}px;top:{y - h / 2:.0f}px;width:{w}px;height:{h}px;'
                f'background:radial-gradient(ellipse at center, rgba({col},.95) 0%, rgba({col},.55) 38%, rgba({col},0) 70%)"></div>'
                + "".join(f'<div class="btr" style="left:{x - w / 2:.0f}px;top:{y - h / 2:.0f}px;width:{w}px;height:{h}px;border-color:rgba({col},.9)"></div>' for _ in range(2 if mode == "alarm" else 0))
                + f'<svg class="btl" viewBox="0 0 {FW} {FH}"><polyline points="{x:.0f},{y:.0f} {x + (lx - x) * .35:.0f},{ly:.0f} {lx:.0f},{ly:.0f}" /></svg>'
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


def brain_stage(AMY, PFC):
    """v10: the animated brain (assets/img/brain_head.png + brain_rose.png, build/brain_layers.py) on a warm stage"""
    import math
    import random
    rnd = random.Random(7)
    (a1, b1), (a2, b2) = BRAIN_SPANS
    T1, E1, T2, E2 = CUT(a1), CUT(b1), CUT(a2), CUT(b2)
    bokeh = "".join(f'<i class="bk" style="left:{rnd.randint(-60, 1000)}px;top:{rnd.randint(-60, 1800)}px;width:{d}px;height:{d}px;'
                    f'opacity:{rnd.uniform(.25, .6):.2f}"></i>' for d in [rnd.randint(90, 260) for _ in range(14)])
    # gold signals running along short neural paths inside the brain (x 167-821, y 457-1028)
    paths = [[(230, 760), (330, 560), (520, 520), (640, 600)], [(260, 900), (380, 980), (560, 940), (700, 860)],
             [(330, 640), (440, 720), (560, 640), (760, 700)], [(780, 560), (700, 480), (520, 470), (400, 520)],
             [(210, 640), (280, 820), (420, 860), (520, 790)], [(600, 980), (700, 900), (790, 820), (800, 700)],
             [(420, 600), (480, 680), (620, 760), (720, 780)]]
    sp = ""
    for k, q in enumerate(paths):
        L = round(_bez_len(q))
        sp += (f'<path class="bsp{k}" d="M{q[0][0]},{q[0][1]} C{q[1][0]},{q[1][1]} {q[2][0]},{q[2][1]} {q[3][0]},{q[3][1]}" '
               f'style="stroke-dasharray:70 {L + 200};stroke-dashoffset:70"/>')
    # cortisol: amber droplets burst out of the amygdala and fill the head
    drops = []
    for k in range(48):
        ang = rnd.uniform(0, 2 * math.pi)
        r = rnd.uniform(120, 430)
        tx, ty = AMY[0] + r * math.cos(ang) * 1.05, AMY[1] + r * math.sin(ang) * .85 - 60
        d = rnd.randint(14, 34)
        drops.append((tx - AMY[0], ty - AMY[1], d, rnd.uniform(0, .7), rnd.uniform(1.0, 1.6)))
    dr = "".join(f'<i class="cd" style="left:{AMY[0] - d / 2}px;top:{AMY[1] - d / 2}px;width:{d}px;height:{d}px"></i>' for _, _, d, _, _ in drops)
    # both threats flow into the amygdala
    chips = [("TIGER", 150), ("A PARENT'S DISAPPOINTMENT", 238)]
    arrows = [f'M{x0},{y0} C{x0 + 40},{y0 + 260} {AMY[0] - 160},{AMY[1] - 260} {AMY[0]},{AMY[1] - 40}' for x0, y0 in ((180, 214), (300, 302))]
    OVER.append(f'<div id="bstage"><div class="bsbg"></div>{bokeh}<div id="bbrain"><div class="bgl"></div>'
                f'<img class="bhd" src="assets/img/brain_head.png" alt=""><img class="brs" src="assets/img/brain_rose.png" alt="">'
                f'<svg class="bsps" viewBox="0 0 {FW} {FH}">{sp}</svg>'
                f'<div class="cfl" style="left:{AMY[0] - 450}px;top:{AMY[1] - 450}px"></div><div class="cds">{dr}</div>'
                f'<div class="pfd" style="left:{PFC[0] - 230}px;top:{PFC[1] - 230}px"></div></div>'
                f'<svg class="bars" viewBox="0 0 {FW} {FH}">' + "".join(f'<path class="bar{k}" d="{d}" style="stroke-dasharray:900;stroke-dashoffset:900"/>' for k, d in enumerate(arrows)) + '</svg>'
                + "".join(f'<div class="bchip bc{k}" style="top:{y}px">{t}</div>' for k, (t, y) in enumerate(chips)) + '</div>')
    for t0, t1 in ((T1, E1), (T2, E2)):
        show("#bstage", t0, t1)
        js(f'tl.fromTo("#bstage", {{scale: 1.14, filter: "blur(10px)"}}, {{scale: 1.0, filter: "blur(0px)", duration: .5, ease: "expo.out", immediateRender: false}}, {t0:.3f});')
        CUES.append((t0 - .05, "whoosh"))
        # the brain breathes; the bokeh drifts; gold signals run through it
        js(f'tl.fromTo("#bbrain", {{scale: 1.0}}, {{scale: 1.04, duration: {(t1 - t0) / 2:.2f}, repeat: 1, yoyo: true, ease: "sine.inOut", immediateRender: false}}, {t0:.3f});')
        js(f'tl.fromTo("#bstage .bk", {{y: 0}}, {{y: -90, duration: {t1 - t0:.2f}, ease: "sine.inOut", stagger: .05, immediateRender: false}}, {t0:.3f});')
        for k, q in enumerate(paths):
            L = round(_bez_len(q))
            d0 = t0 + .7 + k * .23
            n = max(1, int((t1 - d0) / 1.3))
            js(f'tl.fromTo("#bstage .bsp{k}", {{strokeDashoffset: 70}}, {{strokeDashoffset: {-L - 20}, duration: 1.1, repeat: {n - 1}, repeatDelay: .2, ease: "power1.inOut", immediateRender: false}}, {d0:.3f});')
    # first appearance: the head, then the brain, draw in from left to right
    js(f'tl.fromTo("#bstage .bhd", {{clipPath: "inset(0% 100% 0% 0%)"}}, {{clipPath: "inset(0% 0% 0% 0%)", duration: .9, ease: "power2.inOut", immediateRender: false}}, {T1 + .05:.3f});')
    js(f'tl.fromTo("#bstage .brs", {{clipPath: "inset(0% 100% 0% 0%)"}}, {{clipPath: "inset(0% 0% 0% 0%)", duration: .9, ease: "power2.inOut", immediateRender: false}}, {T1 + .3:.3f});')
    js(f'tl.fromTo("#bstage .bgl", {{opacity: 0, scale: .6}}, {{opacity: 1, scale: 1, duration: 1.0, ease: "power2.out", immediateRender: false}}, {T1 + .5:.3f});')
    CUES.append((T1 + .3, "shimmer"))
    # both threats: two chips drop in, their arrows draw into the amygdala
    tb = T(55) - .05
    for k in range(2):
        tk = tb + k * .45
        js(f'tl.fromTo("#bstage .bc{k}", {{opacity: 0, x: -60}}, {{opacity: 1, x: 0, duration: .35, ease: "back.out(1.8)", immediateRender: false}}, {tk:.3f});')
        js(f'tl.fromTo("#bstage .bar{k}", {{strokeDashoffset: 900}}, {{strokeDashoffset: 0, duration: .6, ease: "power2.inOut", immediateRender: false}}, {tk + .2:.3f});')
        CUES.append((tk, "pop"))
    js(f'tl.to("#bstage .bchip, #bstage .bars", {{opacity: 0, duration: .3}}, {CUT(62) - .3:.3f});')
    # cortisol floods out of the amygdala
    tc = T(64) - .1
    js(f'tl.fromTo("#bstage .cfl", {{opacity: 0, scale: .15}}, {{opacity: .85, scale: 1, duration: 1.4, ease: "power2.out", immediateRender: false}}, {tc:.3f});')
    for k, (dx, dy, d, dl, du) in enumerate(drops):
        js(f'tl.fromTo("#bstage .cd:nth-child({k + 1})", {{x: 0, y: 0, scale: 0, opacity: 0}}, {{x: {dx:.0f}, y: {dy:.0f}, scale: 1, opacity: .95, duration: {du:.2f}, ease: "power2.out", immediateRender: false}}, {tc + dl:.3f});')
    js(f'tl.to("#bstage .cds", {{y: -40, duration: {CUT(69) - tc - .2:.2f}, ease: "sine.inOut"}}, {tc + .2:.3f});')
    js(f'tl.to("#bstage .cds, #bstage .cfl", {{opacity: 0, duration: .5, ease: "power2.in"}}, {CUT(69) + .1:.3f});')
    CUES.append((tc + .1, "whoosh_big"))
    # the prefrontal cortex dims (after the "off" tag flickers out)
    th = T(74) + .25
    js(f'tl.fromTo("#bstage .pfd", {{opacity: 0}}, {{opacity: 1, duration: .5, ease: "power2.in", immediateRender: false}}, {th + .4:.3f});')
    js(f'tl.to("#bstage .bsps", {{opacity: .35, duration: .5}}, {th + .4:.3f});')


def alarm_edge(t0, t1):
    """the frame's edges flash red, like an alarm"""
    i = nid("al")
    POST.append(f'<div class="alarm" id="{i}"></div>')
    show(f"#{i}", t0, t1)
    n = max(1, int((t1 - t0) / .5))
    js(f'tl.fromTo("#{i}", {{opacity: 0}}, {{opacity: 1, duration: .25, repeat: {2 * n - 1}, yoyo: true, ease: "sine.inOut", immediateRender: false}}, {t0:.3f});')


def meter(t0, t1, label):
    """a level gauge fills up (cortisol flooding)"""
    i = nid("mt")
    ticks = "".join(f'<i style="bottom:{k * 10}%"></i>' for k in range(1, 10))
    POST.append(f'<div class="meter" id="{i}"><div class="mlab">{label} <em>&#9650;</em></div><div class="mtube">{ticks}<div class="mfill"></div></div></div>')
    show(f"#{i}", t0, t1)
    js(f'tl.fromTo("#{i}", {{opacity: 0, x: 80}}, {{opacity: 1, x: 0, duration: .4, ease: "back.out(1.6)", immediateRender: false}}, {t0:.3f});')
    js(f'tl.fromTo("#{i} .mfill", {{scaleY: .08}}, {{scaleY: .96, duration: {max(.8, t1 - t0 - .7):.2f}, ease: "power2.in", immediateRender: false}}, {t0 + .3:.3f});')
    js(f'tl.fromTo("#{i} .mlab em", {{y: 8}}, {{y: -8, duration: .2, repeat: {max(1, int((t1 - t0) / .2) - 1)}, yoyo: true, ease: "sine.inOut", immediateRender: false}}, {t0 + .3:.3f});')
    js(f'tl.to("#{i}", {{opacity: 0, x: 60, duration: .25, ease: "power2.in"}}, {t1 - .25:.3f});')
    CUES.append((t0, "riser_hit"))


def stamp_repeat(t0, t1, txt, tags):
    """the same stamp slams again and again, year after year (on repeat for years)"""
    i = nid("sr")
    spots = [(300, -6), (610, 5), (920, -7)][:len(tags)]
    POST.append(f'<div class="srep" id="{i}">' + "".join(
        f'<div class="srk" style="top:{y}px"><div class="spb" style="transform:rotate({r}deg)">{txt}</div><div class="srt">{tag}</div></div>'
        for (y, r), tag in zip(spots, tags)) + '</div>')
    show(f"#{i}", t0, t1)
    gap = (t1 - t0 - .5) / len(tags)
    for k in range(len(tags)):
        tk = t0 + k * gap
        js(f'tl.fromTo("#{i} .srk:nth-child({k + 1})", {{scale: 2.2, opacity: 0}}, {{scale: 1, opacity: 1, duration: .22, ease: "power4.in", immediateRender: false}}, {tk:.3f});')
        if k:
            js(f'tl.to("#{i} .srk:nth-child({k})", {{opacity: .45, duration: .2}}, {tk + .2:.3f});')
        CUES.append((tk + .2, "stamp"))
    js(f'tl.to("#{i}", {{opacity: 0, duration: .25, ease: "power2.in"}}, {t1 - .25:.3f});')


def _bez_len(p):
    import math
    L, prev = 0.0, p[0]
    for k in range(1, 201):
        u = k / 200
        q = [(1 - u) ** 3 * p[0][j] + 3 * (1 - u) ** 2 * u * p[1][j] + 3 * (1 - u) * u * u * p[2][j] + u ** 3 * p[3][j] for j in (0, 1)]
        L += math.dist(prev, q)
        prev = q
    return L


def pathway(t0, t1, pts, label, sub, color="227,32,43", t_draw=None, loops=True, ly=1240):
    """a neural pathway: drawn as a glowing line, then a signal travels along it again and again ("trained")"""
    i = nid("pw")
    d, L = f"M{pts[0][0]},{pts[0][1]}", 0.0
    segs = [pts[k:k + 4] for k in range(0, len(pts) - 1, 3)]
    for sg in segs:
        d += f" C{sg[1][0]},{sg[1][1]} {sg[2][0]},{sg[2][1]} {sg[3][0]},{sg[3][1]}"
        L += _bez_len(sg)
    L = round(L)
    POST.append(f'<div class="pw" id="{i}"><svg viewBox="0 0 {FW} {FH}">'
                f'<path class="pwb" d="{d}" style="stroke:rgba({color},.55);stroke-dasharray:{L};stroke-dashoffset:{L}"/>'
                f'<path class="pws" d="{d}" style="stroke:rgb(255,255,255);filter:drop-shadow(0 0 14px rgb({color}));stroke-dasharray:90 {L}"/>'
                + "".join(f'<circle cx="{x}" cy="{y}" r="16" style="fill:rgb({color})"/>' for x, y in (pts[0], pts[-1]))
                + f'</svg><div class="pwlab" style="top:{ly}px;border-color:rgb({color})"><b>{label}</b><span>{sub}</span></div></div>')
    show(f"#{i}", t0, t1)
    td = t0 if t_draw is None else t_draw
    js(f'tl.fromTo("#{i} .pwb", {{strokeDashoffset: {L}}}, {{strokeDashoffset: 0, duration: .9, ease: "power2.inOut", immediateRender: false}}, {td:.3f});')
    js(f'tl.fromTo("#{i} .pwlab", {{opacity: 0, y: 30}}, {{opacity: 1, y: 0, duration: .4, ease: "back.out(1.8)", immediateRender: false}}, {td + .3:.3f});')
    if loops:
        n = max(1, int((t1 - td - 1.0) / .8))
        js(f'tl.fromTo("#{i} .pws", {{strokeDashoffset: 90}}, {{strokeDashoffset: {-L}, duration: .8, repeat: {n - 1}, ease: "power1.in", immediateRender: false}}, {td + .9:.3f});')
    else:
        js(f'tl.set("#{i} .pws", {{opacity: 0}}, {t0:.3f});')
    CUES.append((td, "whoosh"))
    js(f'tl.to("#{i}", {{opacity: 0, duration: .25, ease: "power2.in"}}, {t1 - .25:.3f});')


def share():
    ref = CUT(SPLIT_END) + sum(CUT(b) - CUT(a) for a, b, _, _ in FULL_REFS) + DUR - CUT(END_CLIP[0]) + sum(CUT(b) - CUT(a) for a, b in BRAIN_SPANS)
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
#bstage .bsbg {{ position: absolute; inset: 0; background: radial-gradient(ellipse 70% 40% at 45% 38%, #ffd9dc 0%, rgba(255,217,220,0) 70%), linear-gradient(180deg, #fff6ec 0%, #fde3d3 60%, #fbd2c0 100%); }}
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
    <title>Kokila childhood wounds 9x16</title>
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
