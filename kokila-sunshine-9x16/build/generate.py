"""Dr S Kokila, "Should an exam decide your life?" (exam pressure), 9:16: writes index.html.

Editorial documentary style (owner, 2026-12-07), the new look being tried for her reels:
- Serif display type (Instrument Serif) with key words in italic red, clean sans captions (Inter) with the spoken word
  underlined, small mono labels (IBM Plex Mono); off-white paper sections, warm grain throughout.
- Cold open: her line, then "Watch this" and her frame folds into a letterboxed film frame: the 3 Idiots moment
  (10.6 s, English subtitles, credited), the hook title held above it in the black bar.
- A designed post-mortem report card ("Mental pressure: NOT MENTIONED") that the camera flies through to her face.
- Real footage on the lines that ask for it, type-only paper cards for "One exam / one result / one rank" and the exam
  names struck out one by one, closing line set in serif, the keyword card, and a warm hold for the song.
- Screen time (owner rule): about 60 % her full frame, 40 % film, footage and cards. Hard cuts, whips and mask reveals;
  no transition packs. No music in the file (the owner adds "Give Me Some Sunshine" in Instagram).
python3 build/generate.py
"""
import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WF = json.load(open(os.path.join(ROOT, "plan", "words_final.json")))
E = json.load(open(os.path.join(ROOT, "plan", "edit.json")))
W0, LINES0 = WF["words"], WF["lines"]
FW, FH, FPS = 1080, 1920, 30
INS, FILM, DUR, VDUR = E["ins"], E["film"], E["dur"], E["vdur"]
A, HIDE, POST, CUES, VIDS = [], [], [], [], []
NID = [0]
FACE_N = [0]
HOOK_LINES = [[("Should", ""), ("an", ""), ("exam", "red")], [("decide", ""), ("your", ""), ("life", "red"), ("?", "att")]]
# v3 (owner, 2026-12-07): the hook in her template box (white rounded box, Montserrat Black Italic, red key words),
# as in her earlier reels; HOOK_STYLE=editorial gives the v1/v2 serif-then-Archivo hook
HOOK_STYLE = os.environ.get("HOOK_STYLE", "box")
KEYWORD = "ME"                      # her spoken CTA keyword, as transcribed (to confirm with the owner)
SUBS = [(0.1, 3.75, "Those fools think he died because of the pressure here."),
        (5.45, 8.5, "And the pressure here, for the last four years... what about that?"),
        (9.35, 10.5, "That's not in the report, sir.")]


def at(t):
    """voice clock -> film clock (the 3 Idiots clip is inserted after L1)"""
    return t if t < INS else t + FILM


W = [dict(w, s=at(w["s"]), e=at(w["e"])) for w in W0]
LINES = {k: [at(a), at(b)] for k, (a, b) in LINES0.items()}
FILM_A, FILM_B = INS, INS + FILM


def js(s):
    A.append("      " + s)


def nid(p):
    NID[0] += 1
    return f"{p}{NID[0]}"


def T(i):
    return W[i]["s"]


def show(sel, t0, t1):
    HIDE.append(sel)
    js(f'tl.set("{sel}", {{opacity: 1}}, {max(0, t0):.3f});')
    if t1 < DUR:
        js(f'tl.set("{sel}", {{opacity: 0}}, {t1:.3f});')


def word(i):
    return re.sub(r"[,.?!]", "", W[i]["text"]).strip()


# ------------------------------------------------------------------------------------------------ sections
# (start, end, kind, extra). kinds: face (her full frame), film, report, foot (full-screen footage),
# paper (type card on paper), frame (footage framed on paper)
L = LINES
SECTIONS = [
    (0.0, FILM_A, "face", {}),
    (FILM_A, FILM_B, "film", {}),
    (FILM_B, L["L3"][0], "report", {}),
    (L["L3"][0], T(24) - .04, "face", {}),                       # It's what happens when a child starts believing
    (T(24) - .04, L["L4"][0], "foot", {"clip": "f_exam", "at": 1.0}),   # one exam is more important than their entire life.
    (L["L4"][0], L["L5"][0], "paper", {"card": "three"}),         # One exam, one result, one rank.
    (L["L5"][0], T(43) - .04, "face", {}),                       # And suddenly it is,
    (T(43) - .04, L["L6"][0], "foot", {"clip": "f_stress", "at": 2.0,
                                       "notes": [(43, "What if I fail?", 120, 380, -4), (47, "What will people say?", 150, 560, 3)]}),
    (L["L6"][0], L["L10"][0], "face", {"marks": True}),          # left behind ... marks decide your worth. They don't.
    (L["L10"][0], L["L11"][0], "paper", {"card": "exams"}),       # Not your 10th boards ... not your JEE,
    (L["L11"][0], L["L14"][0], "face", {}),                      # not any exam ... don't carry it alone.
    (L["L14"][0], L["L16"][0], "frame", {"clip": "f_mom", "at": 14.0}),  # Talk to someone ... pressure grows in silence.
    (L["L16"][0], DUR, "face", {"close": True}),                 # a rank can decide your college ... CTA, hold
]


# ------------------------------------------------------------------------------------------------ captions
FUNC = {"the", "a", "is", "to", "and", "of", "you", "your", "it", "it's", "when", "than", "their", "if", "i", "i'm",
        "what", "will", "that", "that's", "can", "but", "so", "don't", "for", "in", "with", "were", "are", "this"}


def chunks(a, b, maxw=4, maxc=22):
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


def sec_kind(t):
    for a, b, k, x in SECTIONS:
        if a - .01 <= t < b:
            return k
    return "face"


def captions():
    """One line, sentence case, clean sans; the word being spoken gets a red underline. Ink on paper cards."""
    ch = chunks(0, len(W))
    for k, c in enumerate(ch):
        t0 = T(c[0]) - .03
        if FILM_A - .01 <= t0 < FILM_B:
            continue
        t1 = min(T(ch[k + 1][0]) - .03 if k + 1 < len(ch) else DUR, FILM_A if t0 < FILM_A else DUR)
        ink = sec_kind(t0) in ("paper", "frame", "report")
        i = nid("cp")
        spans = " ".join(f'<span class="w" id="{i}w{j}">{W[j]["text"].rstrip(",")}</span>' for j in c)
        POST.append(f'<div class="cap{" ink" if ink else ""}" id="{i}">{spans}</div>')
        show(f"#{i}", t0, t1)
        js(f'tl.fromTo("#{i}", {{y: 26, scale: .92, filter: "blur(8px)"}}, {{y: 0, scale: 1, filter: "blur(0px)", duration: .3, ease: "expo.out", immediateRender: false}}, {t0:.3f});')
        for j in c:
            tw = max(t0, T(j) - .03)
            js(f'tl.fromTo("#{i}w{j}", {{opacity: .32, y: 10, scale: .9}}, {{opacity: 1, y: 0, scale: 1, duration: .22, ease: "back.out(3)", immediateRender: false}}, {tw:.3f});')
            js(f'tl.set("#{i}w{j}", {{className: "w on"}}, {tw:.3f});')
            js(f'tl.set("#{i}w{j}", {{className: "w"}}, {min(t1, W[j]["e"] + .05):.3f});')


# ------------------------------------------------------------------------------------------------ kinetic type
def wtype(lines):
    """lines: [[(text, kind)]], kind "" | "red" | "neq" | "att" (attach to the previous word, no space).
    Each word sits in a mask (.m) so it can rise into view; red words get a drawn underline (.sw)."""
    out = []
    for ln in lines:
        parts = []
        for txt, kind in ln:
            if kind == "neq":                      # drawn, not typed: the web font has no "≠" glyph
                txt = ('<svg class="neqsvg" viewBox="0 0 100 100"><path d="M18 38 H82 M18 62 H82 M66 14 L34 86" fill="none" '
                       'stroke="currentColor" stroke-width="11" stroke-linecap="round"/></svg>')
            inner = f'<span class="wi{" red" if kind == "red" else ""}{" neq" if kind == "neq" else ""}">{txt}'
            inner += '<span class="sw"></span></span>' if kind == "red" else '</span>'
            parts.append(("" if kind == "att" or not parts else " ") + f'<span class="m">{inner}</span>')
        out.append('<div class="ln">' + "".join(parts) + '</div>')
    return "".join(out)


def chars(txt):
    return "".join(f'<span class="ch">{c if c != " " else "&nbsp;"}</span>' for c in txt)


def reveal(sel, t0, stagger=.065, drift=None):
    js(f'tl.fromTo("{sel} .wi", {{yPercent: 118, rotation: 8, opacity: 0}}, {{yPercent: 0, rotation: 0, opacity: 1, duration: .7, ease: "expo.out", stagger: {stagger}, immediateRender: false}}, {t0:.3f});')
    js(f'tl.fromTo("{sel} .neq", {{scale: 0, rotation: -120}}, {{scale: 1, rotation: 0, duration: .55, ease: "back.out(3)", immediateRender: false}}, {t0 + .25:.3f});')
    js(f'tl.fromTo("{sel} .sw", {{scaleX: 0}}, {{scaleX: 1, duration: .5, ease: "power3.inOut", stagger: .12, immediateRender: false}}, {t0 + .45:.3f});')
    if drift:
        js(f'tl.fromTo("{sel}", {{scale: 1}}, {{scale: 1.045, duration: {drift:.2f}, ease: "none", immediateRender: false}}, {t0:.3f});')


def exit_words(sel, t1):
    js(f'tl.to("{sel} .wi", {{yPercent: -115, opacity: 0, duration: .32, ease: "power2.in", stagger: .03}}, {t1 - .36:.3f});')


def flash(t0, peak=.7):
    js(f'tl.fromTo("#flash", {{opacity: 0}}, {{opacity: {peak}, duration: .05, immediateRender: false}}, {t0 - .03:.3f});')
    js(f'tl.to("#flash", {{opacity: 0, duration: .28, ease: "power2.out"}}, {t0 + .03:.3f});')


def shake(sel, t0, amp=16):
    seq = [amp, -amp * .8, amp * .55, -amp * .35, amp * .15, 0]
    for k, v in enumerate(seq):
        js(f'tl.to("{sel}", {{x: {v:.1f}, y: {-v * .4:.1f}, duration: .045, ease: "none"}}, {t0 + k * .045:.3f});')


# ------------------------------------------------------------------------------------------------ pieces
def vid(src, t0, t1, media, cls, track):
    i = nid("v")
    VIDS.append(f'<video id="{i}" class="{cls}" src="assets/video/{src}.mp4" data-start="{t0:.3f}" data-duration="{t1 - t0:.3f}" '
                f'data-media-start="{media:.3f}" data-track-index="{track}" muted playsinline></video>')
    return i


def whip_in(sel, t0):
    js(f'tl.fromTo("{sel}", {{x: 180, filter: "blur(22px)"}}, {{x: 0, filter: "blur(0px)", duration: .3, ease: "expo.out", immediateRender: false}}, {t0:.3f});')
    js(f'tl.fromTo("#sweep", {{opacity: .0, x: -900}}, {{opacity: .55, x: 0, duration: .16, ease: "power2.in", immediateRender: false}}, {t0 - .08:.3f});')
    js(f'tl.to("#sweep", {{opacity: 0, x: 900, duration: .24, ease: "power2.out"}}, {t0 + .08:.3f});')
    CUES.append((t0 - .08, "whoosh"))


def wipe_up(sel, t0):
    """a page slides up over the frame, tilted, and settles"""
    js(f'tl.fromTo("{sel}", {{yPercent: 100, rotation: -5, transformOrigin: "0% 100%"}}, {{yPercent: 0, rotation: 0, duration: .6, ease: "expo.out", immediateRender: false}}, {t0:.3f});')
    CUES.append((t0, "swish"))


ENTRY = ["zoom", "whip", "push"]


def face_in(t0, n):
    kind = ENTRY[n % 3]
    if kind == "whip":
        whip_in("#faceL", t0)
    elif kind == "zoom":
        js(f'tl.fromTo("#faceL", {{scale: 1.35, filter: "blur(18px)"}}, {{scale: 1, filter: "blur(0px)", duration: .45, ease: "expo.out", immediateRender: false}}, {t0:.3f});')
        flash(t0, .35)
        CUES.append((t0 - .05, "whoosh_big"))
    else:
        js(f'tl.fromTo("#faceL", {{yPercent: 14, filter: "blur(16px)"}}, {{yPercent: 0, filter: "blur(0px)", duration: .42, ease: "expo.out", immediateRender: false}}, {t0:.3f});')
        CUES.append((t0 - .05, "whoosh"))


def face(a, b, k, x):
    """her full frame; a jump-cut punch-in on alternate lines inside it"""
    starts = sorted({LINES[W[i]["line"]][0] for i in range(len(W)) if a - .01 <= LINES[W[i]["line"]][0] < b} | {a})
    for n, t in enumerate(starts):
        js(f'tl.set("#facewrap", {{scale: {1.0 if n % 2 == 0 else 1.1}}}, {t:.3f});')
    show("#faceL", a, b)
    FACE_N[0] += 1
    if a > 0:
        face_in(a, FACE_N[0])
    js(f'tl.fromTo("#facedrift", {{scale: 1, rotation: 0}}, {{scale: 1.05, rotation: .6, duration: {b - a:.2f}, ease: "none", immediateRender: false}}, {a:.3f});')
    if x.get("marks"):                                  # "your marks decide your worth" -> MARKS ≠ WORTH, then crossed
        t0, t1 = T(81) - .05, L["L10"][0]
        POST.append('<div id="marks" class="dtype top">' + wtype([[("Marks", ""), ("&ne;", "neq"), ("worth", "red")]]) + '</div>')
        show("#marks", t0, t1)
        reveal("#marks", t0, .1, drift=t1 - t0)
        exit_words("#marks", t1)
        CUES.extend([(t0, "pop"), (t0 + .25, "hit")])
    if x.get("close"):                                  # the closing line in serif, then the keyword card
        t0, t1 = T(143) - .05, T(149) - .05
        POST.append('<div id="close1" class="dtype top">' + wtype([[("A", ""), ("rank", ""), ("can", ""), ("decide", "")], [("your", ""), ("college.", "")]]) + '</div>'
                    '<div id="close2" class="dtype top">' + wtype([[("It", ""), ("should", ""), ("never", "")], [("decide", ""), ("your", ""), ("worth.", "red")]]) + '</div>')
        t2 = LINES["L17"][0]
        show("#close1", t0, t1)
        show("#close2", t1, t2)
        reveal("#close1", t0, drift=t1 - t0)
        exit_words("#close1", t1)
        reveal("#close2", t1 + .05, drift=t2 - t1)
        exit_words("#close2", t2)
        tk = T(156) - .05
        POST.append(f'<div id="kw"><div class="kwl">{chars("COMMENT")}</div><div class="kww">{KEYWORD}</div>'
                    '<div class="kws">for a practical guide to exam stress</div></div>')
        show("#kw", tk, DUR)
        js(f'tl.fromTo("#kw", {{y: 60, opacity: 0, scale: .8, rotation: -3}}, {{y: 0, opacity: 1, scale: 1, rotation: 0, duration: .6, ease: "back.out(1.8)", immediateRender: false}}, {tk:.3f});')
        js(f'tl.fromTo("#kw .ch", {{opacity: 0, y: 14}}, {{opacity: 1, y: 0, duration: .25, stagger: .04, ease: "power3.out", immediateRender: false}}, {tk + .15:.3f});')
        js(f'tl.fromTo("#kw .kww", {{scale: 0, rotation: -8}}, {{scale: 1, rotation: 0, duration: .7, ease: "elastic.out(1, .5)", immediateRender: false}}, {tk + .3:.3f});')
        js(f'tl.fromTo("#kw .kws", {{opacity: 0, y: 16}}, {{opacity: 1, y: 0, duration: .4, ease: "expo.out", immediateRender: false}}, {tk + .7:.3f});')
        js(f'tl.to("#kw .kww", {{scale: 1.06, duration: .5, ease: "sine.inOut", yoyo: true, repeat: {max(1, int((DUR - tk - 1.2) / .5))}}}, {tk + 1.1:.3f});')
        CUES.extend([(t0, "pop"), (tk, "notify")])
        th = VDUR + FILM                                 # warm hold on her last frame for the song
        js(f'tl.set("#hold", {{opacity: 1}}, {th - .04:.3f});')
        js(f'tl.fromTo("#warm", {{opacity: 0}}, {{opacity: .32, duration: 1.2, ease: "sine.inOut", immediateRender: false}}, {th - .6:.3f});')
        CUES.append((th - .3, "shimmer"))


def film(a, b):
    """letterboxed film frame; her frame folds into it on "Watch this"; subtitles and credit; the hook above"""
    show("#filmL", a, b)
    vid("film", a, b, 0, "filmv", 3)
    js(f'tl.fromTo("#filmbox", {{clipPath: "inset(30% 22% 30% 22% round 26px)", scale: 1.06}}, {{clipPath: "inset(0% 0% 0% 0% round 0px)", scale: 1, duration: .55, ease: "expo.out", immediateRender: false}}, {a:.3f});')
    js(f'tl.to("#facewrap", {{scale: .42, rotation: -4, opacity: 0, filter: "blur(8px)", duration: .4, ease: "power3.in"}}, {a - .32:.3f});')
    js(f'tl.set("#facewrap", {{rotation: 0}}, {b:.3f});')
    flash(a, .8)
    js(f'tl.fromTo(".filmv", {{scale: 1.18}}, {{scale: 1.0, duration: 1.2, ease: "expo.out", immediateRender: false}}, {a:.3f});')
    js(f'tl.set("#facewrap", {{opacity: 1, filter: "blur(0px)"}}, {b:.3f});')
    CUES.append((a - .2, "whoosh_big"))
    for k, (s, e, txt) in enumerate(SUBS):
        i = nid("sb")
        POST.append(f'<div class="sub" id="{i}">{txt}</div>')
        show(f"#{i}", a + s, a + e)
        js(f'tl.fromTo("#{i}", {{y: 18, opacity: 0, filter: "blur(6px)"}}, {{y: 0, opacity: 1, filter: "blur(0px)", duration: .3, ease: "expo.out", immediateRender: false}}, {a + s:.3f});')
    show("#credit", a + .4, b)


def report(a, b):
    """post-mortem report card on paper; the red stamp; the camera flies through it to her face"""
    show("#reportL", a - .9, b)                     # rises over the last second of the film
    js(f'tl.fromTo("#card", {{y: 520, rotation: 4, opacity: 0}}, {{y: 0, rotation: -2, opacity: 1, duration: .6, ease: "expo.out", immediateRender: false}}, {a - .9:.3f});')
    js(f'tl.fromTo("#card .hd .ch", {{opacity: 0}}, {{opacity: 1, duration: .01, stagger: .025, immediateRender: false}}, {a - .75:.3f});')
    js(f'tl.fromTo("#card .t", {{opacity: 0, y: 24}}, {{opacity: 1, y: 0, duration: .4, ease: "expo.out", immediateRender: false}}, {a - .55:.3f});')
    js(f'tl.fromTo("#r1", {{opacity: 0, x: -40}}, {{opacity: 1, x: 0, duration: .35, ease: "expo.out", immediateRender: false}}, {a - .45:.3f});')
    js(f'tl.fromTo("#r1 .tick", {{scale: 0, rotation: -90}}, {{scale: 1, rotation: 0, duration: .35, ease: "back.out(3)", immediateRender: false}}, {a - .25:.3f});')
    js(f'tl.fromTo("#r2", {{opacity: 0, x: -40}}, {{opacity: 1, x: 0, duration: .35, ease: "expo.out", immediateRender: false}}, {a - .05:.3f});')
    ts = a + .35
    js(f'tl.fromTo("#stamp", {{scale: 3, opacity: 0, rotation: -24}}, {{scale: 1, opacity: 1, rotation: -8, duration: .22, ease: "power4.in", immediateRender: false}}, {ts - .22:.3f});')
    shake("#card", ts, 20)
    js(f'tl.fromTo("#redflash", {{opacity: 0}}, {{opacity: .35, duration: .04, immediateRender: false}}, {ts:.3f});')
    js(f'tl.to("#redflash", {{opacity: 0, duration: .35, ease: "power2.out"}}, {ts + .04:.3f});')
    js(f'tl.to("#card", {{scale: 3.2, opacity: 0, filter: "blur(10px)", duration: .42, ease: "power3.in"}}, {b - .42:.3f});')
    js(f'tl.fromTo("#paperbg", {{opacity: 0}}, {{opacity: 1, duration: .35, immediateRender: false}}, {a - .05:.3f});')
    js(f'tl.to("#paperbg", {{opacity: 0, duration: .3}}, {b - .25:.3f});')
    CUES.extend([(a - .9, "swish"), (a - .3, "pop"), (ts, "stamp"), (b - .42, "whoosh")])


def foot(a, b, x):
    i = vid(x["clip"], a, b, x["at"], "fullv", 4 + len(VIDS) % 2)
    show(f"#{i}", a, b)
    whip_in(f"#{i}", a)
    js(f'tl.fromTo("#{i}", {{scale: 1.12, rotation: -1}}, {{scale: 1.0, rotation: 0, duration: {b - a:.2f}, ease: "power1.out", immediateRender: false}}, {a:.3f});')
    for wi, txt, xx, yy, rot in x.get("notes", []):
        n = nid("nt")
        POST.append(f'<div class="note" id="{n}" style="left:{xx}px;top:{yy}px;transform:rotate({rot}deg)">{txt}<span class="nu"></span></div>')
        show(f"#{n}", T(wi) - .05, b)
        js(f'tl.fromTo("#{n}", {{clipPath: "inset(-20% 100% -20% 0)", scale: 1.15}}, {{clipPath: "inset(-20% 0% -20% 0)", scale: 1, duration: .55, ease: "power3.out", immediateRender: false}}, {T(wi) - .05:.3f});')
        js(f'tl.fromTo("#{n} .nu", {{scaleX: 0}}, {{scaleX: 1, duration: .4, ease: "power3.inOut", immediateRender: false}}, {T(wi) + .35:.3f});')
        js(f'tl.set("#{n}", {{clipPath: "none"}}, {T(wi) + .55:.3f});')
        CUES.append((T(wi) - .05, "pop"))


def paper(a, b, x):
    i = nid("pp")
    if x["card"] == "three":                        # One exam. One result. One rank.
        rows = [(33, [("One", ""), ("exam.", "")]), (35, [("One", ""), ("result.", "")]), (37, [("One", ""), ("rank.", "red")])]
        POST.append(f'<div class="paper" id="{i}"><div class="lab">{chars("THE PRESSURE")}</div><div class="rows">' +
                    "".join(f'<div class="big" id="{i}r{k}">{wtype([ws])}</div>' for k, (_, ws) in enumerate(rows)) + '</div></div>')
        js(f'tl.fromTo("#{i} .lab .ch", {{opacity: 0}}, {{opacity: 1, duration: .01, stagger: .03, immediateRender: false}}, {a + .2:.3f});')
        js(f'tl.fromTo("#{i} .rows", {{scale: 1}}, {{scale: 1.06, duration: {b - a:.2f}, ease: "none", immediateRender: false, transformOrigin: "10% 30%"}}, {a:.3f});')
        for k, (wi, _) in enumerate(rows):
            t0 = T(wi) - .05
            js(f'tl.fromTo("#{i}r{k}", {{scaleX: 1.14, transformOrigin: "0% 50%"}}, {{scaleX: 1, duration: .7, ease: "expo.out", immediateRender: false}}, {t0:.3f});')
            reveal(f"#{i}r{k}", t0, .08)
            for j in range(k):                       # earlier rows step back
                js(f'tl.to("#{i}r{j}", {{opacity: {.28 if j < k - 1 else .4}, duration: .35, ease: "power2.out"}}, {t0:.3f});')
            CUES.append((t0, "pop"))
        js(f'tl.to("#{i}r0, #{i}r1", {{opacity: 1, duration: .3}}, {b - .5:.3f});')
    else:                                           # 10th boards, 12th boards, NEET, JEE: each struck out
        rows = [(89, "10th Boards"), (93, "12th Boards"), (97, "NEET"), (100, "JEE")]
        POST.append(f'<div class="paper" id="{i}"><div class="lab">{chars("DOES NOT DECIDE YOUR WORTH")}</div><div class="rows">' +
                    "".join(f'<div class="big ex" id="{i}r{k}">{chars(t)}<i class="strike"></i></div>' for k, (_, t) in enumerate(rows)) + '</div></div>')
        js(f'tl.fromTo("#{i} .lab .ch", {{opacity: 0}}, {{opacity: 1, duration: .01, stagger: .022, immediateRender: false}}, {a + .2:.3f});')
        js(f'tl.fromTo("#{i} .rows", {{scale: 1}}, {{scale: 1.05, duration: {b - a:.2f}, ease: "none", immediateRender: false, transformOrigin: "10% 30%"}}, {a:.3f});')
        for k, (wi, _) in enumerate(rows):
            t0 = T(wi) - .06
            js(f'tl.fromTo("#{i}r{k} .ch", {{opacity: 0, y: 40, rotation: 12}}, {{opacity: 1, y: 0, rotation: 0, duration: .35, ease: "back.out(2.2)", stagger: .028, immediateRender: false}}, {t0:.3f});')
            js(f'tl.fromTo("#{i}r{k} .strike", {{scaleX: 0}}, {{scaleX: 1, duration: .24, ease: "power4.out", immediateRender: false}}, {t0 + .42:.3f});')
            js(f'tl.to("#{i}r{k}", {{opacity: .45, x: 14, duration: .3, ease: "power2.out"}}, {t0 + .62:.3f});')
            shake(f"#{i}r{k}", t0 + .42, 6)
            CUES.append((t0 + .42, "hit"))
    show(f"#{i}", a, b)
    wipe_up(f"#{i}", a)


def frame(a, b, x):
    i = nid("fr")
    VIDS.append(f'<div class="paper" id="{i}"><div class="lab">{chars("TALK. REACH OUT. ASK FOR HELP.")}</div><div class="frm">'
                f'<video id="{i}v" src="assets/video/{x["clip"]}.mp4" data-start="{a:.3f}" data-duration="{b - a:.3f}" '
                f'data-media-start="{x["at"]:.3f}" data-track-index="6" muted playsinline></video></div>'
                f'<div class="foot">{wtype([[("Pressure", ""), ("grows", ""), ("in", ""), ("silence.", "red")]])}</div></div>')
    show(f"#{i}", a, b)
    wipe_up(f"#{i}", a)
    js(f'tl.fromTo("#{i} .frm", {{y: -260, rotation: 9, scale: 1.1}}, {{y: 0, rotation: -1.5, scale: 1, duration: .9, ease: "elastic.out(1, .65)", immediateRender: false}}, {a + .1:.3f});')
    js(f'tl.to("#{i} .frm", {{rotation: .8, y: -8, duration: {b - a - 1.0:.2f}, ease: "sine.inOut"}}, {a + 1.0:.3f});')
    js(f'tl.fromTo("#{i} .lab .ch", {{opacity: 0}}, {{opacity: 1, duration: .01, stagger: .02, immediateRender: false}}, {a + .3:.3f});')
    tf = T(135) - .05
    js(f'tl.set("#{i} .foot", {{opacity: 1}}, {tf - .01:.3f});')
    reveal(f"#{i} .foot", tf, .09)


def layout():
    for a, b, k, x in SECTIONS:
        {"face": lambda: face(a, b, k, x), "film": lambda: film(a, b), "report": lambda: report(a, b),
         "foot": lambda: foot(a, b, x), "paper": lambda: paper(a, b, x), "frame": lambda: frame(a, b, x)}[k]()
    # the hook: on her frame, then held in the film's top bar, gone with the film
    js('tl.set("#hook", {opacity: 1}, 0);')
    if HOOK_STYLE == "box":
        js('tl.fromTo("#hook .hb", {scale: 1.25, opacity: 0, rotation: -2}, {scale: 1, opacity: 1, rotation: 0, duration: .5, ease: "back.out(2)", immediateRender: false}, 0.02);')
    reveal("#hook", .1 if HOOK_STYLE == "box" else .05, .07, drift=FILM_B - .05)
    if HOOK_STYLE == "box":
        js(f'tl.to("#hook .hb", {{scale: .9, opacity: 0, y: -30, duration: .3, ease: "power2.in"}}, {FILM_B - 1.0:.3f});')
    else:
        exit_words("#hook", FILM_B - .7)
    CUES.append((0.05, "boom"))
    HIDE.extend(["#sweep", "#warm", "#hold", "#flash", "#redflash"])


def share():
    her = sum(b - a for a, b, k, x in SECTIONS if k == "face")
    return her / DUR


CSS = f"""
@font-face {{ font-family: "Display"; font-weight: 800; src: url("assets/fonts/archivo-latin-800-normal.woff2"); }}
@font-face {{ font-family: "Display"; font-weight: 800; font-style: italic; src: url("assets/fonts/archivo-latin-800-italic.woff2"); }}
@font-face {{ font-family: "Inter"; font-weight: 500; src: url("assets/fonts/inter-latin-500-normal.woff2"); }}
@font-face {{ font-family: "Inter"; font-weight: 700; src: url("assets/fonts/Inter-700.woff2"); }}
@font-face {{ font-family: "Mont"; font-weight: 900; font-style: italic; src: url("assets/fonts/montserrat-latin-900-italic.woff2"); }}
@font-face {{ font-family: "Mono"; font-weight: 500; src: url("assets/fonts/ibm-plex-mono-latin-500-normal.woff2"); }}
* {{ margin: 0; padding: 0; box-sizing: border-box; }}
html, body {{ width: {FW}px; height: {FH}px; overflow: hidden; background: #0d0c0b; }}
#root {{ position: relative; width: {FW}px; height: {FH}px; overflow: hidden; background: #0d0c0b; }}
.layer {{ position: absolute; inset: 0; opacity: 0; overflow: hidden; }}
#facewrap {{ position: absolute; inset: 0; transform-origin: 50% 34%; }}
#facewrap video, #hold {{ position: absolute; inset: 0; width: 100%; height: 100%; object-fit: cover; }}
#hold {{ opacity: 0; }}
#faceL::after {{ content: ""; position: absolute; inset: 0; pointer-events: none;
  background: linear-gradient(180deg, rgba(10,8,6,.78) 0%, rgba(10,8,6,.55) 22%, rgba(10,8,6,0) 40%, rgba(10,8,6,0) 58%, rgba(10,8,6,.5) 100%); }}
#filmL {{ background: #0d0c0b; }}
#filmbox {{ position: absolute; left: 0; top: {(FH - 498) // 2}px; width: {FW}px; height: 498px; overflow: hidden; }}
.filmv {{ width: 100%; height: 100%; object-fit: cover; display: block; }}
.sub {{ position: absolute; left: 90px; right: 90px; top: {(FH + 498) // 2 + 44}px; text-align: center; opacity: 0; z-index: 9;
  font: 500 40px/1.3 "Inter"; color: #f4efe8; }}
#credit {{ position: absolute; left: 0; top: {(FH - 498) // 2 - 44}px; width: {FW}px; text-align: center; opacity: 0; z-index: 9;
  font: 500 20px/1 "Mono"; letter-spacing: .14em; color: rgba(244,239,232,.6); }}
#hook {{ position: absolute; left: 70px; right: 70px; top: 300px; z-index: 12; opacity: 0;
  font: 800 98px/1.0 "Display"; color: #fff; letter-spacing: -.025em; filter: drop-shadow(0 3px 10px rgba(0,0,0,.35)); }}
#hook i {{ color: #ff4d63; }}
.fullv {{ position: absolute; inset: 0; width: 100%; height: 100%; object-fit: cover; opacity: 0; }}
.paper, #paperbg {{ position: absolute; inset: 0; background: #f4efe8; opacity: 0; }}
.paper::before, #paperbg::before {{ content: ""; position: absolute; inset: 0; background: url(assets/img/grain.png); opacity: .22; mix-blend-mode: multiply; }}
.lab {{ position: absolute; left: 96px; top: 330px; font: 500 22px/1 "Mono"; letter-spacing: .18em; color: #8a8178; }}
.big {{ position: relative; left: 90px; font: 800 140px/1.02 "Display"; color: #141414; letter-spacing: -.03em; }}
.rows {{ position: absolute; left: 0; right: 0; top: 400px; }}
.big i {{ color: #c8102e; }}
.big.ex {{ font-size: 124px; width: max-content; }}
.strike {{ position: absolute; left: -10px; right: -10px; top: 52%; height: 11px; background: #c8102e; transform-origin: 0 50%; border-radius: 6px; }}
#reportL {{ z-index: 10; }}
#card {{ position: absolute; left: 110px; top: 470px; width: 860px; padding: 56px 58px 64px; background: #fbf8f2;
  box-shadow: 0 30px 80px rgba(0,0,0,.45); border-radius: 6px; }}
#card::before {{ content: ""; position: absolute; inset: 0; background: url(assets/img/grain.png); opacity: .18; mix-blend-mode: multiply; }}
#card .hd {{ font: 500 24px/1 "Mono"; letter-spacing: .2em; color: #6f675f; border-bottom: 2px solid #141414; padding-bottom: 20px; }}
#card .t {{ font: 800 62px/1.05 "Display"; letter-spacing: -.02em; color: #141414; margin: 28px 0 30px; }}
#card .row {{ display: flex; align-items: center; justify-content: space-between; font: 500 36px/1.3 "Inter"; color: #141414;
  padding: 22px 0; border-bottom: 1px solid #ded6cc; }}
.tick {{ width: 50px; height: 50px; border-radius: 50%; background: #141414; color: #fbf8f2; display: grid; place-items: center; font: 700 30px/1 "Inter"; }}
#stamp {{ position: absolute; right: 50px; bottom: 34px; font: 700 50px/1 "Inter"; letter-spacing: .06em; color: #c8102e;
  border: 6px solid #c8102e; padding: 12px 22px; border-radius: 10px; opacity: 0; background: rgba(251,248,242,.6); }}
.note {{ position: absolute; z-index: 9; opacity: 0; font: italic 800 70px/1.05 "Display"; color: #fff; letter-spacing: -.02em; filter: drop-shadow(0 3px 10px rgba(0,0,0,.4)); }}
.frm {{ position: absolute; left: 60px; top: 400px; width: 960px; height: 1040px; overflow: hidden; border-radius: 10px;
  box-shadow: 0 30px 70px rgba(40,30,20,.35); outline: 14px solid #fff; }}
.frm video {{ width: 100%; height: 100%; object-fit: cover; display: block; }}
.paper .foot {{ position: absolute; left: 0; width: {FW}px; top: 1640px; text-align: center; font: 800 62px/1 "Display"; color: #141414; opacity: 0; letter-spacing: -.02em; }}
.paper .foot i {{ color: #c8102e; }}
.dtype {{ position: absolute; left: 80px; right: 80px; z-index: 9; opacity: 0; font: 800 90px/1.02 "Display"; color: #fff; letter-spacing: -.025em;
  filter: drop-shadow(0 3px 10px rgba(0,0,0,.35)); }}
.dtype.top {{ top: 300px; }}
.dtype i {{ color: #ff4d63; }}
.neq {{ color: #ff4d63; }}
#kw {{ position: absolute; left: 190px; width: 700px; top: 300px; text-align: center; z-index: 11; opacity: 0;
  background: rgba(14,12,10,.72); border-radius: 22px; padding: 30px 30px 34px; backdrop-filter: blur(8px); }}
#kw .kwl {{ font: 500 26px/1 "Mono"; letter-spacing: .24em; color: #f4efe8; }}
#kw .kww {{ display: inline-block; margin-top: 18px; font: 800 128px/1 "Display"; color: #141414; background: #f4efe8; letter-spacing: -.02em; padding: 6px 54px 16px; border-radius: 14px; }}
#kw .kws {{ margin-top: 20px; font: 500 30px/1.2 "Inter"; color: #f4efe8; text-shadow: 0 3px 16px rgba(0,0,0,.5); }}
.cap {{ position: absolute; left: 60px; right: 60px; top: 1330px; text-align: center; z-index: 9; opacity: 0;
  font: 700 50px/1.2 "Inter"; color: #fff; letter-spacing: -.01em; text-shadow: 0 3px 18px rgba(0,0,0,.55); }}
.cap.ink {{ color: #141414; text-shadow: none; top: 1480px; font-size: 42px; }}
.cap .w {{ border-bottom: 6px solid transparent; padding-bottom: 2px; }}
.cap .w.on {{ border-bottom-color: #e8344a; }}
#sweep {{ position: absolute; left: -200px; top: -200px; width: 1480px; height: 2320px; z-index: 20; opacity: 0; mix-blend-mode: screen;
  background: linear-gradient(100deg, rgba(255,230,200,0) 30%, rgba(255,236,214,.9) 50%, rgba(255,230,200,0) 70%); }}
#warm {{ position: absolute; inset: 0; z-index: 19; opacity: 0; background: radial-gradient(90% 70% at 50% 30%, rgba(255,190,120,.9), rgba(255,140,60,.2)); mix-blend-mode: soft-light; }}
#hook.box {{ left: 0; right: 0; top: 290px; text-align: center; filter: none; }}
#hook.box .hb {{ display: inline-block; background: #fff; border-radius: 22px; padding: 18px 44px 24px; text-align: left;
  box-shadow: 0 8px 24px rgba(0,0,0,.22); }}
#hook.box .ln {{ font: italic 900 76px/1.12 "Mont"; color: #111; letter-spacing: -.01em; white-space: nowrap; }}
#hook.box .wi.red {{ color: #e3202b; }}
#hook.box .sw {{ display: none; }}
#facedrift {{ position: absolute; inset: 0; transform-origin: 50% 40%; }}
.ln {{ display: block; }}
.m {{ display: inline-block; overflow: hidden; vertical-align: bottom; padding: 0 .04em .12em; margin-bottom: -.12em; }}
.wi {{ display: inline-block; position: relative; transform-origin: 0% 100%; }}
.wi.red {{ color: #ff4d63; font-style: italic; }}
.paper .wi.red, .big .wi.red {{ color: #c8102e; }}
.wi.neq {{ color: #ff4d63; }}
.neqsvg {{ width: .62em; height: .62em; vertical-align: -.02em; }}
.sw {{ position: absolute; left: 2%; right: 2%; bottom: .04em; height: .07em; background: currentColor; border-radius: 99px; transform-origin: 0% 50%; transform: scaleX(0); }}
.ch {{ display: inline-block; }}
.wi, .lab .ch, .ex .ch, #kw .ch, #card .hd .ch {{ opacity: 0; }}   /* revealed by the timeline at their moment */
.strike {{ transform: scaleX(0); }}
#r1, #r2, #card .t {{ opacity: 0; }}
.note .nu {{ position: absolute; left: 0; right: 0; bottom: -10px; height: 6px; background: #ff4d63; border-radius: 6px; transform-origin: 0 50%; transform: scaleX(0); }}
#flash {{ position: absolute; inset: 0; z-index: 22; opacity: 0; background: #fff6ea; }}
#redflash {{ position: absolute; inset: 0; z-index: 22; opacity: 0; background: #c8102e; mix-blend-mode: multiply; }}
#grain {{ position: absolute; inset: 0; z-index: 21; pointer-events: none; opacity: .07; background: url(assets/img/grain.png); mix-blend-mode: overlay; }}
"""


def main():
    layout()
    captions()
    fa = f'<video id="faceA" src="assets/video/face_full.mp4" data-start="0" data-duration="{FILM_A:.3f}" data-media-start="0" data-track-index="1" muted playsinline></video>'
    fb = (f'<video id="faceB" src="assets/video/face_full.mp4" data-start="{FILM_B:.3f}" data-duration="{VDUR - INS:.3f}" '
          f'data-media-start="{INS:.3f}" data-track-index="2" muted playsinline></video>')
    report_html = (f'<div class="layer" id="reportL"><div id="paperbg"></div><div id="card"><div class="hd">{chars("POST-MORTEM REPORT")}</div>'
                   '<div class="t">Cause of death</div>'
                   '<div class="row" id="r1"><span>Pressure on windpipe</span><span class="tick">&#10003;</span></div>'
                   '<div class="row" id="r2"><span>Mental pressure</span><span></span></div>'
                   '<div id="stamp">NOT MENTIONED</div></div></div>')
    html = f"""<!doctype html>
<html lang="en" data-resolution="portrait">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width={FW}, height={FH}" />
    <title>Kokila exam pressure 9x16</title>
    <script src="assets/vendor/gsap.min.js"></script>
    <style>{CSS}</style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{DUR}" data-fps="{FPS}" data-width="{FW}" data-height="{FH}">
      <div class="layer" id="faceL" style="opacity:1"><div id="facedrift"><div id="facewrap">{fa}{fb}<img id="hold" src="assets/img/last_full.png" alt=""></div></div></div>
      <div class="layer" id="filmL"><div id="filmbox">{"".join(v for v in VIDS if 'class="filmv"' in v)}</div><div id="credit">SCENE: 3 IDIOTS (2009)</div></div>
      {"".join(v for v in VIDS if 'class="filmv"' not in v)}
      {report_html}
      <div id="hook" class="{HOOK_STYLE}">{'<div class="hb">' + wtype(HOOK_LINES) + '</div>' if HOOK_STYLE == "box" else wtype(HOOK_LINES)}</div>
      {"".join(POST)}
      <div id="sweep"></div><div id="warm"></div><div id="flash"></div><div id="redflash"></div><div id="grain"></div>
      <audio id="voice" src="assets/audio/voice_clean.wav" data-start="0" data-duration="{DUR}" data-track-index="10" data-volume="1"></audio>
    </div>
    <script>
      window.__timelines = window.__timelines || {{}};
      const tl = gsap.timeline({{ paused: true }});
      gsap.set({json.dumps([h for h in dict.fromkeys(HIDE) if h != "#faceL"])}, {{opacity: 0}});
{chr(10).join(A)}
      tl.set({{}}, {{}}, {DUR});
      window.__timelines["main"] = tl;
    </script>
  </body>
</html>
"""
    open(os.path.join(ROOT, "index.html"), "w", encoding="utf-8").write(html)
    ev = sorted(({"t": round(t, 3), "type": k} for t, k in CUES if 0 <= t < DUR), key=lambda e: e["t"])
    json.dump(ev, open(os.path.join(ROOT, "plan", "sfx_events.json"), "w"), indent=0)
    print(f"her full frame {share():.0%} of {DUR:.1f} s; {len(ev)} sound moments; index.html {len(html) // 1024} KB")


if __name__ == "__main__":
    main()
