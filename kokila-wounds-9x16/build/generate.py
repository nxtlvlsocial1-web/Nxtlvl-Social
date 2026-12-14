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
TOP_VIDS = [(0, "t_scold", 0.0),        # One sentence from a parent can lower a child's IQ by 15%.
            (12, "t_sad", 0.0),         # One sentence.
            (14, "t_alone", 0.0),       # Not years of abuse, not a bad childhood, just one sentence.
            (25, "t_compare", 0.0)]     # Why can't you be more like him?
QUOTE = (25, 32, "Why can't you be more like <b>him?</b>")
# full-screen B-roll: (first word, word after the last, clip, media start)
FULL_REFS = [(36, 43, "f_brain", 0.0),         # Because your brain's threat system, the amygdala,
             (49, 51, "f_tiger", 0.0),         # a tiger
             (51, 55, "f_disappoint", 0.0),    # and a parent's disappointment.
             (62, 69, "f_cortisol", 0.0),      # So it floods you with cortisol
             (87, 96, "f_cry", 0.0),           # And tells you one thing, you're not good enough.
             (96, 100, "f_years", 0.0),        # On repeat for years.
             (112, 129, "f_calm", 0.0),        # Which means you were never broken, your brain was just doing what it was trained to do.
             (129, 135, "f_retrain", 0.0)]     # And what's trained can be retrained.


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
        if k + 1 < len(FULL_REFS) and FULL_REFS[k + 1][0] == b:   # hold under the next clip: her frame never flashes between
            t1 += .1
        vid = nid("fv")
        OVER.append(f'<video id="{vid}" class="fullref" src="assets/video/{clip}.mp4" data-start="{t0:.3f}" data-duration="{t1 - t0:.3f}" '
                    f'data-media-start="{at:.3f}" data-track-index="{5 + k % 2}" muted playsinline></video>')
        show(f"#{vid}", t0, t1)
        js(f'tl.fromTo("#{vid}", {{scale: 1.18, filter: "blur(10px)"}}, {{scale: 1.0, filter: "blur(0px)", duration: .45, ease: "expo.out", immediateRender: false}}, {t0:.3f});')
        js(f'tl.to("#{vid}", {{scale: 1.06, duration: {max(.3, t1 - t0 - .5):.2f}, ease: "none"}}, {t0 + .5:.3f});')
        if k == 0 or FULL_REFS[k - 1][1] != a:            # no whoosh on a quick cut from one clip to the next
            CUES.append((t0 - .05, "whoosh"))
    title3d(T(55) - .05, line_end(61), "TO YOUR BRAIN", "Both =<br><b>DANGER</b>")
    checklist(T(69) - .05, line_end(86), [(T(82) - .05, "Confidence"), (T(83) - .05, "Decision-making"), (T(86) - .05, "Focus")],
              "PREFRONTAL CORTEX: SHUT DOWN", "&#10005;", bad=True)
    stamp(T(92) - .05, CUT(96) + .1, "You're not<br>good enough")
    strike_to(T(100) - .05, T(105) - .05, line_end(111), "Personality trait", "Biological response")
    flip_word(T(129) - .05, T(134) - .25, line_end(134), "TRAINED", "RETRAINED")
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


def share():
    ref = CUT(SPLIT_END) + sum(CUT(b) - CUT(a) for a, b, _, _ in FULL_REFS)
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
#quote {{ position: absolute; left: 0; right: 0; top: 300px; text-align: center; z-index: 7; opacity: 0; }}
#quote .qb {{ position: relative; display: inline-block; background: #fff; border-radius: 34px; padding: 26px 40px 30px; max-width: 860px;
  font: italic 900 64px/1.1 "Mont"; color: #111; box-shadow: 0 22px 50px rgba(0,0,0,.45); }}
#quote .qb b {{ color: #e3202b; }}
#quote .qb::after {{ content: ""; position: absolute; left: 120px; bottom: -36px; border: 22px solid transparent; border-top: 26px solid #fff; border-left: 26px solid #fff; }}
.stamp {{ position: absolute; left: 0; right: 0; top: 330px; text-align: center; z-index: 9; opacity: 0; }}
.spb {{ display: inline-block; font: italic 900 84px/1.04 "Mont"; color: #e3202b; text-transform: uppercase; padding: 18px 40px 24px;
  border: 12px solid #e3202b; border-radius: 26px; background: rgba(255,255,255,.88); box-shadow: 0 20px 50px rgba(0,0,0,.4); }}
.t3b b {{ color: #e3202b; }}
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
