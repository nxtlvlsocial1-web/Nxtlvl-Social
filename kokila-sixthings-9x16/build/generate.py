"""Dr S Kokila, "These 6 things make you unsuccessful despite working hard" (Vidur Niti), 9:16: writes index.html.

Her edit template (brands/dr-kokila/brand.md, "Edit template") with a blend of 3D animation and real footage (owner,
2026-12-09: "use a blend of animation and 3d reference and stick with hook text style that we usually do"):
- Opening split: reference in the top 45 % (a candlelit old book, then a 3D ring of the six enemies turning), her face
  below, white seam line, the hook in her box style (white rounded box, Montserrat Black Italic, red key words).
- Each enemy gets a 3D flip card over her frame (number, Sanskrit name, English name) with a row of six tiles that
  light up as she counts. Full-screen footage on the lines that show the enemy at work.
- 3D card flip "LATER" -> "NEVER", "Habits" struck into "Enemies", a 3D checklist of the five student traits, the
  ring again on her question, a keyword card on the CTA.
- Captions: her small white rounded boxes, black Fredoka; low, clear of her lips.
- Screen time (owner rule): 60 % her full frame, 40 % reference (split + full-screen footage), by duration.
- No music (her standard); light sound effects (build/sfx_sheet.py). No transition packs.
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
HOOK = ['These <b>6</b> things make you', '<b>unsuccessful</b> despite', 'working hard']
KEYWORD = "VIDUR NITI"
REF_SHARE = .40
ENEMIES = [(29, "01", "Nidra", "Excessive sleep"), (45, "02", "Tandra", "Fake busyness"), (67, "03", "Bhay", "Fear"),
           (88, "04", "Krodh", "Anger"), (102, "05", "Alasya", "Laziness"), (118, "06", "Dirgha Sutrata", "Procrastination")]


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


SPLIT_END = 29                        # the split runs to "First," (the first enemy)
# v4 (owner, 2026-12-10): the hook is bright Mahabharata paintings (public domain, cache/pd/pd.json), and the six
# enemies are real B-roll again: her face with the name card on the line that names each enemy, full-screen B-roll on
# the lines that explain it. (The 3D animated scenes of v3 are retired: "the animations are not connecting".)
# (start word, image in assets/img, width at 1100 px tall, move): Ken Burns on each painting in the top of the split
# v8 (owner, 2026-12-13: client wants bright, cinematic digital Mahabharata art like their reference): AI illustrations
# from the Easy-Peasy.AI public gallery, CC BY 4.0 (credit in the post); sources in plan/hook_credits.json.
TOP_IMGS = [(0, "h_ep_chariot", 1080, 1080, "push", "45% 35%"),   # These six enemies from the Mahabharata (Krishna drives the golden chariot, sun rays)
            (6, "h_ep_arjuna", 1080, 1080, "push", "42% 25%"),    # are destroying people's life ... (Arjuna draws the Gandiva, golden halo)
            (14, "h_ep_counsel", 1080, 1080, "push", "45% 40%"),  # In Vidur Niti, Vidur reveals (wise counsel at golden sunset)
            (19, "h_ep_sunrise", 1080, 1080, "pan", "50% 50%")]   # six doshas ... (the ring of six turns over the chariot at sunrise)
FULL_REFS = [(34, 39, "b_nidra_a", 0.0),       # It destroys your life by
             (39, 45, "b_nidra_b", 0.0),       # stealing your time, discipline, and opportunities.
             (50, 59, "b_tandra_a", 0.0),      # You stay busy all day, but productivity is zero.
             (59, 67, "b_tandra_b", 0.0),      # You just waste years with no real progress.
             (71, 83, "b_bhay_a", 0.0),        # It is so destructive because it prevents possibilities even before they begin
             (83, 88, "b_bhay_b", 0.0),        # and leaves you with regret.
             (92, 97, "b_krodh_a", 0.0),       # It destroys your life by
             (97, 102, "b_krodh_b", 0.0),      # damaging relationships and your reputation.
             (106, 113, "b_alasya_a", 0.0),    # It keeps your dreams in the future
             (113, 118, "b_alasya_b", 0.0),    # because without action, nothing changes.
             (123, 131, "b_dirgha_a", 0.0),    # You often say I'll do it later, but
             (131, 136, "b_dirgha_b", 0.0),    # later quietly turns to never.
             (151, 156, "f_crow", 1.0),        # Be curious like a crow,
             (156, 160, "f_crane", 1.0),       # focused like a crane.
             (160, 165, "b_alert", 0.0),       # Stay alert with less sleep.
             (168, 171, "b_eatless", 0.0)]     # detach from comfort.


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
def ring_html(rid, size):
    tiles = "".join(f'<div class="tile" style="transform: rotateY({k * 60}deg) translateZ({size}px)"><div class="tn">{n}</div>'
                    f'<div class="ts">{s}</div><div class="te">{e}</div></div>' for k, (_, n, s, e) in enumerate(ENEMIES))
    return f'<div class="ringwrap" id="{rid}"><div class="ring">{tiles}</div></div>'


def ring(rid, t0, t1, where):
    """six tiles on a turning 3D ring; rises in, turns, leaves"""
    host = TOPV if where == "top" else POST
    host.append(ring_html(rid, 330))
    show(f"#{rid}", t0, t1)
    js(f'tl.fromTo("#{rid}", {{y: 120, scale: .6, opacity: 0}}, {{y: 0, scale: 1, opacity: 1, duration: .7, ease: "expo.out", immediateRender: false}}, {t0:.3f});')
    js(f'tl.fromTo("#{rid} .ring", {{rotationY: 40, rotationX: -14}}, {{rotationY: -320, rotationX: -8, duration: {t1 - t0:.2f}, ease: "power1.inOut", immediateRender: false}}, {t0:.3f});')
    js(f'tl.fromTo("#{rid} .tile", {{opacity: 0}}, {{opacity: 1, duration: .25, stagger: .08, immediateRender: false}}, {t0 + .1:.3f});')
    js(f'tl.to("#{rid}", {{scale: .8, opacity: 0, y: -60, duration: .3, ease: "power2.in"}}, {t1 - .3:.3f});')
    CUES.extend([(t0, "whoosh_big"), (t0 + .1, "shimmer")])


def fan(rid, t0, t1, t_hit, t_close):
    """v9 (owner, 2026-12-13: "improve the 6 ... hook animations or try a different concept"): the six are dealt like
    cards (the dice game of the Mahabharata) onto two rows of three, each flying in face-down and flipping so all six
    names read; they shudder red on "destroy", gather into one stack on "unsuccessful" and fly off"""
    CW, CH = 272, 312
    cols, rows = [220, 540, 860], [62, 402]
    tilts = [-5, 2.5, -3, 3.5, -2, 5]
    cards = ""
    for k, (_, num, sk, en) in enumerate(ENEMIES):
        cx, ty = cols[k % 3], rows[k // 3]
        cards += (f'<div class="dkc" id="{rid}c{k}" style="left: {cx - CW // 2}px; top: {ty}px"><div class="dkin"><div class="dkf">'
                  f'<div class="dkn">{num}</div><i class="dkd"></i><div class="dks">{"".join(f"<span>{w}</span>" for w in sk.split())}</div>'
                  f'<div class="dke">{en}</div><i class="dkr"></i></div><div class="dkb"></div></div></div>')
    TOPV.append(f'<div class="dkwrap" id="{rid}"><div class="dkglow"></div><div class="dkfan">{cards}</div></div>')
    show(f"#{rid}", t0, t1)
    js(f'tl.fromTo("#{rid} .dkglow", {{opacity: 0, scale: .6}}, {{opacity: 1, scale: 1, duration: .8, ease: "sine.out", immediateRender: false}}, {t0:.3f});')
    for k in range(len(ENEMIES)):
        cx, ty = cols[k % 3], rows[k // 3]
        dx, dy = 540 - cx, 380 - (ty + CH // 2)          # offset to the centre of the window
        td = t0 + .05 + k * .16
        js(f'tl.fromTo("#{rid}c{k}", {{x: {dx}, y: 820, rotation: {tilts[k] - 30}, scale: .6, opacity: 0}}, {{x: 0, y: 0, rotation: {tilts[k]}, scale: 1, opacity: 1, duration: .55, ease: "back.out(1.3)", immediateRender: false}}, {td:.3f});')
        js(f'tl.fromTo("#{rid}c{k} .dkin", {{rotationY: 180}}, {{rotationY: 0, duration: .45, ease: "power2.inOut", immediateRender: false}}, {td + .28:.3f});')
        js(f'tl.to("#{rid}c{k}", {{x: {dx}, y: {dy}, rotation: {(k - 2.5) * 3:.1f}, scale: .9, duration: .4, ease: "power3.inOut"}}, {t_close + k * .03:.3f});')
        if k % 2 == 0:
            CUES.append((td + .28, "pop"))
    td_end = t0 + .05 + 5 * .16 + .75
    js(f'tl.fromTo("#{rid} .dkfan", {{scale: 1}}, {{scale: 1.03, duration: {max(.3, t_hit - td_end):.2f}, ease: "sine.inOut", transformOrigin: "540px 380px", immediateRender: false}}, {td_end:.3f});')
    js(f'tl.fromTo("#{rid} .dkfan", {{x: -12}}, {{x: 12, duration: .05, repeat: 7, yoyo: true, ease: "none", immediateRender: false}}, {t_hit:.3f});')
    js(f'tl.set("#{rid} .dkfan", {{x: 0}}, {t_hit + .42:.3f});')
    js(f'tl.fromTo("#{rid} .dkr", {{opacity: 0}}, {{opacity: 1, duration: .15, immediateRender: false}}, {t_hit:.3f});')
    js(f'tl.fromTo("#{rid}", {{y: 0, scale: 1}}, {{y: -560, scale: .55, duration: .38, ease: "power2.in", immediateRender: false}}, {t1 - .4:.3f});')
    CUES.extend([(t0, "whoosh_big"), (t0 + .1, "shimmer"), (t_hit, "hit"), (t_close, "whoosh")])


def enemy_card(k, wi, num, sk, en):
    """a 3D card flips in over her frame on the line that names the enemy; the six tiles under it count along"""
    ten = next((j for j in range(wi + 2, wi + 6) if W[j]["text"].lower().startswith("or")), wi + 2) + 1
    ten = min(ten, len(W) - 1)
    t0, t1 = T(wi) - .08, line_end(ten)                 # up until the end of the line naming it in English
    i = nid("ec")
    dots = "".join(f'<i class="{"on" if j == k else ("done" if j < k else "")}"></i>' for j in range(6))
    POST.append(f'<div class="ecard" id="{i}"><div class="card3d"><div class="cnum">{num}</div><div class="cbody">'
                f'<div class="csk">{sk}</div><div class="cen">{en}</div></div></div><div class="dots">{dots}</div></div>')
    show(f"#{i}", t0, t1)
    js(f'tl.fromTo("#{i} .card3d", {{rotationY: -105, rotationX: 12, z: -300, opacity: 0}}, {{rotationY: 0, rotationX: 0, z: 0, opacity: 1, duration: .75, ease: "back.out(1.4)", immediateRender: false}}, {t0:.3f});')
    js(f'tl.fromTo("#{i} .cnum", {{scale: 0, rotation: -40}}, {{scale: 1, rotation: 0, duration: .45, ease: "back.out(3)", immediateRender: false}}, {t0 + .25:.3f});')
    js(f'tl.fromTo("#{i} .csk", {{x: -40, opacity: 0}}, {{x: 0, opacity: 1, duration: .4, ease: "expo.out", immediateRender: false}}, {T(wi + 1) - .05:.3f});')
    js(f'tl.fromTo("#{i} .cen", {{x: -40, opacity: 0}}, {{x: 0, opacity: 1, duration: .4, ease: "expo.out", immediateRender: false}}, {T(min(ten, len(W) - 1)) - .05:.3f});')
    js(f'tl.fromTo("#{i} .dots i", {{scale: 0}}, {{scale: 1, duration: .3, stagger: .04, ease: "back.out(3)", immediateRender: false}}, {t0 + .3:.3f});')
    js(f'tl.fromTo("#{i} .dots i.on", {{backgroundColor: "#ffffff"}}, {{backgroundColor: "#e3202b", duration: .2, immediateRender: false}}, {t0 + .6:.3f});')
    js(f'tl.to("#{i} .card3d", {{rotationY: 6, rotationX: -3, duration: {max(.4, t1 - t0 - 1.2):.2f}, ease: "sine.inOut"}}, {t0 + .8:.3f});')
    js(f'tl.to("#{i} .card3d", {{rotationY: 100, opacity: 0, duration: .32, ease: "power2.in"}}, {t1 - .32:.3f});')
    CUES.extend([(t0, "whoosh"), (t0 + .25, "pop")])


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


def checklist(t0, t1, items):
    """the five traits stack in as 3D strips, each ticked as she says it"""
    i = nid("ck")
    rows = "".join(f'<div class="crow" id="{i}r{k}"><span class="ckn">{k + 1:02d}</span><span class="ckt">{txt}</span><span class="ckb">&#10003;</span></div>'
                   for k, (_, txt) in enumerate(items))
    POST.append(f'<div class="check" id="{i}"><div class="chd">VIDYARTHI PANCHA LAKSHANAM</div>{rows}</div>')
    show(f"#{i}", t0, t1)
    js(f'tl.fromTo("#{i} .chd", {{opacity: 0, y: -20}}, {{opacity: 1, y: 0, duration: .4, ease: "expo.out", immediateRender: false}}, {t0:.3f});')
    for k, (tt, _) in enumerate(items):
        ta = max(t0 + .1 + k * .06, tt)
        js(f'tl.fromTo("#{i}r{k}", {{rotationX: -90, opacity: 0, y: 30}}, {{rotationX: 0, opacity: 1, y: 0, duration: .5, ease: "back.out(1.6)", immediateRender: false}}, {ta:.3f});')
        js(f'tl.fromTo("#{i}r{k} .ckb", {{scale: 0, rotation: -90}}, {{scale: 1, rotation: 0, duration: .35, ease: "back.out(3)", immediateRender: false}}, {ta + .3:.3f});')
        CUES.append((ta, "pop"))
    js(f'tl.to("#{i}", {{opacity: 0, y: -40, duration: .3, ease: "power2.in"}}, {t1 - .3:.3f});')


def title3d(t0, t1, small, big):
    i = nid("tt")
    POST.append(f'<div class="t3" id="{i}"><div class="t3s">{small}</div><div class="t3b">{big}</div></div>')
    show(f"#{i}", t0, t1)
    js(f'tl.fromTo("#{i} .t3s", {{opacity: 0, y: 20}}, {{opacity: 1, y: 0, duration: .4, ease: "expo.out", immediateRender: false}}, {t0:.3f});')
    js(f'tl.fromTo("#{i} .t3b", {{rotationX: -90, opacity: 0}}, {{rotationX: 0, opacity: 1, duration: .6, ease: "back.out(1.6)", immediateRender: false}}, {t0 + .15:.3f});')
    js(f'tl.to("#{i}", {{opacity: 0, y: -40, duration: .28, ease: "power2.in"}}, {t1 - .28:.3f});')
    CUES.append((t0, "shimmer"))


# ------------------------------------------------------------------------------------------------ layout
def layout():
    ts = CUT(SPLIT_END)
    show("#split", 0, ts)
    tr = T(19) - .1                                   # "six doshas": the painting dims a little, the 3D ring of the six turns
    for k, (i, img, iw, ih, move, org) in enumerate(TOP_IMGS):
        t0 = 0.0 if i == 0 else (tr if i == 19 else CUT(i))
        t1 = ts if k + 1 == len(TOP_IMGS) else (tr if TOP_IMGS[k + 1][0] == 19 else CUT(TOP_IMGS[k + 1][0]))
        sc = max(FW / iw, (SEAM + 40) / ih)           # cover the window with a little to spare for the move
        wd, h = round(iw * sc), round(ih * sc)
        top = 0 if move == "pan" else -round((h - SEAM) / 2)
        vid = nid("ti")
        TOPV.append(f'<img id="{vid}" class="topi" src="assets/img/{img}.jpg" alt="" style="width: {wd}px; height: {h}px; '
                    f'left: {round((FW - wd) / 2)}px; top: {top}px; transform-origin: {org}">')
        HIDE.append(f"#{vid}")
        a0 = max(0, t0 - .25)                         # cross-dissolve: the next painting fades in over this one
        d = t1 - a0 + .3
        if k:
            js(f'tl.fromTo("#{vid}", {{opacity: 0}}, {{opacity: 1, duration: .5, ease: "sine.inOut", immediateRender: false}}, {a0:.3f});')
            CUES.append((a0, "whoosh"))
        else:
            js(f'tl.set("#{vid}", {{opacity: 1}}, 0);')
        if t1 < ts:
            js(f'tl.set("#{vid}", {{opacity: 0}}, {t1 + .3:.3f});')
        if move == "pan":                             # down the painting: Duryodhana, then Krishna and the elders of the court
            js(f'tl.fromTo("#{vid}", {{y: 0, scale: 1.0}}, {{y: {-(h - SEAM)}, scale: 1.03, duration: {d:.2f}, ease: "sine.inOut", immediateRender: false}}, {a0:.3f});')
        elif move == "drift":
            js(f'tl.fromTo("#{vid}", {{scale: 1.02, y: 30}}, {{scale: 1.1, y: -30, duration: {d:.2f}, ease: "none", immediateRender: false}}, {a0:.3f});')
        else:
            js(f'tl.fromTo("#{vid}", {{scale: 1.0}}, {{scale: 1.12, duration: {d:.2f}, ease: "none", immediateRender: false}}, {a0:.3f});')
    TOPV.append('<div id="vig"></div>')
    js(f'tl.fromTo(".topi", {{filter: "saturate(1.08) brightness(1)"}}, {{filter: "saturate(1.08) brightness(.88) blur(1.5px)", duration: .5, immediateRender: false}}, {tr + .3:.3f});')
    fan("fan1", tr, ts, T(22) - .03, T(28) + .1)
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
        CUES.append((t0 - .05, "whoosh"))
    for k, (wi, num, sk, en) in enumerate(ENEMIES):
        enemy_card(k, wi, num, sk, en)
    flip_word(T(126) - .05, T(135) - .25, line_end(135), "LATER", "NEVER")
    strike_to(T(136) - .05, T(140) - .05, line_end(140), "Habits", "Enemies")
    title3d(T(143) - .05, LINES[W[151]["line"]][0], "ANCIENT WISDOM", "Vidyarthi<br>Pancha Lakshanam")
    checklist(LINES[W[160]["line"]][0], line_end(168),
              [(LINES[W[160]["line"]][0], "Curious like a crow"), (LINES[W[160]["line"]][0], "Focused like a crane"),
               (T(160) - .05, "Alert, with less sleep"), (T(165) - .05, "Eats less"), (T(168) - .05, "Detached from comfort")])
    ring("ring2", T(174) - .05, line_end(184), "face")
    tk = T(192) - .05
    POST.append(f'<div id="kw"><div class="kwl">COMMENT</div><div class="kwb">{KEYWORD}</div><div class="kws">for an easy guide you can follow</div></div>')
    show("#kw", tk, DUR)
    js(f'tl.fromTo("#kw", {{rotationX: -90, opacity: 0, y: 40}}, {{rotationX: 0, opacity: 1, y: 0, duration: .6, ease: "back.out(1.6)", immediateRender: false}}, {tk:.3f});')
    js(f'tl.to("#kw .kwb", {{scale: 1.05, duration: .5, ease: "sine.inOut", yoyo: true, repeat: {max(1, int((DUR - tk - 1) / .5))}}}, {tk + .8:.3f});')
    CUES.append((tk, "notify"))
    HIDE.append("#hold")
    js(f'tl.set("#hold", {{opacity: 1}}, {VDUR - .04:.3f});')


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
.fin {{ display: inline-block; position: relative; width: 760px; height: 230px; transform-style: preserve-3d; }}
.ff, .fb {{ position: absolute; inset: 0; border-radius: 30px; display: grid; place-items: center; backface-visibility: hidden;
  font: italic 900 150px/1 "Mont"; letter-spacing: .02em; box-shadow: 0 26px 60px rgba(0,0,0,.4); }}
.ff {{ background: #fff; color: #111; }}
.fb {{ background: #e3202b; color: #fff; transform: rotateX(180deg); }}
.strk {{ position: absolute; left: 0; right: 0; top: 230px; text-align: center; z-index: 9; opacity: 0; perspective: 1200px; }}
.sa {{ display: inline-block; position: relative; font: italic 900 120px/1 "Mont"; color: #fff; text-shadow: 0 6px 24px rgba(0,0,0,.45); }}
.sl {{ position: absolute; left: -10px; right: -10px; top: 50%; height: 14px; background: #e3202b; border-radius: 8px; transform-origin: 0 50%; }}
.sb {{ display: block; width: max-content; margin: 18px auto 0; font: italic 900 130px/1 "Mont"; color: #fff; background: #e3202b;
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
    <title>Kokila six enemies 9x16</title>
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
