"""Creators 100X reel: "Cut every breath" (keyword CUTS). Lane A (growth tips, no AI, no Creedom in the reel).

Voice: the owner's ElevenLabs Eryn recording, used exactly as recorded (assets/vo/cuts_vo.mp3).
Look: neo-Swiss (owner, Dec 18: "use one gradient from this reel ... go with neo swiss"; reference: the "LIGHT NEEDS
SHADOW." poster, lime / fuchsia / forest green). The darkest colour anchors the blend at the top, a fuchsia band crosses
the middle, a pink haze and a lime corner fade out at the bottom, grain on top so it never bands. Bold white grotesk
(Inter 800, tight), flush left on a grid, small mono labels (JetBrains Mono), crosshair marks. No series tag.
The spoken words are the only headline (word by word); key words get a fuchsia bar.
3D (build/three_layer.js): the hero is an editing timeline: word clips with gaps (breath / um / pause) between them that
get cut out and close up; a lime blade; the CUTS keycaps.

Scenes (times follow plan/words.json; length = last word + 1.5 s):
  S1 hook   frame 0: the timeline, a ruler "TOO LONG?" (struck on "isn't"); "gaps": the grey gaps light up fuchsia
  S2        the timeline rises; each gap is named as it is spoken (BREATH, UM, PAUSE) in an inspector card
  S3        "a second with nothing to watch": a ring timer counts 0.0 -> 1.0 s over a phone showing nothing; the thumb
            swipes and the next reel slides in
  S4        "cut them": the blade sweeps and marks every gap; REC TAKE 01 + ONE TAKE brace; each gap is cut and flies
            out as it is spoken; the words close up and touch; ghost outline of the old length
  S5        "choppy?": the timeline glitches
  S6        the trick: a waveform zoom; a cut line lands just before the first sound of the next word (crosshair), a
            tiny tail is bracketed after the last word, the silence collapses and the words touch
  S7        the first cut: a playhead at 00:00, a breath before the first word; it is cut and the first word moves to
            frame 1
  S8 CTA    COMMENT + CUTS keycaps (3D), the jump cut checklist ticks
  loop      the last beat returns to the frame-0 timeline and headline
Writes index.html and plan/sfx_events.json.
"""
import json
import math
import pathlib
import random

P = pathlib.Path(__file__).resolve().parent.parent
WORDS = json.loads((P / "plan/words.json").read_text())
BG, PAPER, FUCH, LIME, PINKH = "#041409", "#F3F1EA", "#D8359A", "#D4F470", "#F4CFC6"
DIM = "rgba(243,241,234,.62)"

SCRIPT_RAW = ("Your reel isn't too long. | It's full of gaps. | The breath | before a sentence. | The um. | "
              "The pause while you | remember your line. | Each one is a second | with nothing to watch. | So cut them. | "
              "Film your script | in one take. | Delete every breath, | every um, | every restart. | Leave the words touching. | "
              "But won't it | sound choppy? | Here's the trick. | Cut right before | the first sound | of a word. | "
              "Leave a tiny tail | after the last word. | And the cut | most people forget? | The very first one. | "
              "Your reel should | start mid-sentence. | Not on the breath | before it. | Comment CUTS. | "
              "And I'll send you my jump cut checklist.").split()
SCRIPT, BREAK = [], set()
for tok in SCRIPT_RAW:
    if tok == "|":
        BREAK.add(len(SCRIPT))
    else:
        SCRIPT.append(tok)
assert len(SCRIPT) == len(WORDS), (len(SCRIPT), len(WORDS))
DUR = round(WORDS[-1]["e"] + 1.5, 2)
KEY = {"long", "gaps", "breath", "um", "pause", "second", "nothing", "cut", "take", "delete", "restart", "touching",
       "choppy", "trick", "first", "tail", "last", "forget", "mid-sentence"}


def norm(w):
    return w.lower().strip(',.!?:"').replace("’", "'")


def W(word, nth=0):
    return [WORDS[i]["s"] for i, w in enumerate(SCRIPT) if norm(w) == word][nth]


def WE(word, nth=0):
    return [WORDS[i]["e"] for i, w in enumerate(SCRIPT) if norm(w) == word][nth]


S2, S3, S4, S5 = W("the") - 0.08, W("each") - 0.08, W("so") - 0.08, W("but") - 0.08
S6, S7, S8 = W("here's") - 0.08, W("and") - 0.08, W("comment") - 0.08
tlp = DUR - 0.42

TL, SFX, EARLY = [], [], {}
H, OVER = [], []
SPK = [0]


def js(d):
    return "{" + ", ".join(f"{k}: {json.dumps(v) if isinstance(v, str) else v}" for k, v in d.items()) + "}"


def _rec(sel, props, t, kind):
    for k, v in props.items():
        if (sel, k) not in EARLY or t < EARLY[(sel, k)][0]:
            EARLY[(sel, k)] = (t, kind, v)


def to(sel, frm, too, t, d, ease="power3.out", pre=True, rep=0, yoyo=True):
    r = f", repeat: {rep}, yoyo: {'true' if yoyo else 'false'}" if rep else ""
    TL.append(f'tl.fromTo("{sel}", {js(frm)}, {{...{js(too)}, duration: {d:.3f}, ease: "{ease}", immediateRender: false{r}}}, {t:.3f});')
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


def pop(sel, t, d=0.3, s0=0.5):
    to(sel, {"opacity": 0, "scale": s0}, {"opacity": 1, "scale": 1}, t, d, "back.out(2)")


def out(sel, t, d=0.2):
    to(sel, {"opacity": 1}, {"opacity": 0}, t, d, "power2.in", pre=False)


def punch(sel, t, s=1.06):
    to(sel, {"scale": s}, {"scale": 1}, t, 0.3, "power2.out", pre=False)


def shake(t, amp=4, dur=0.24):
    for k in range(8):
        a = amp * (1 - k / 8)
        st("#cam", {"x": round(a * math.sin(k * 2.4), 1), "y": round(a * math.cos(k * 1.9), 1)}, t + k * dur / 8)
    st("#cam", {"x": 0, "y": 0}, t + dur)


def scene(id_, html, t0, t1, first=False):
    H.append(f'<div class="sc" id="{id_}"{" style=\"opacity:1\"" if first else ""}>{html}</div>')
    if not first:
        to(f"#{id_}", {"opacity": 0, "y": 70}, {"opacity": 1, "y": 0}, t0, 0.34, "power3.out")
        sfx("swish", t0 - 0.06, -14)
    if t1 < DUR:
        to(f"#{id_}", {"opacity": 1, "y": 0}, {"opacity": 0, "y": -60}, t1 - 0.16, 0.16, "power2.in", pre=False)
        hide(f"#{id_}", t1)


def sparkle(t, x, y, n=8, r=130):
    k0 = SPK[0]
    rd = random.Random(k0)
    for k in range(n):
        i = k0 + k
        a = 2 * math.pi * k / n + rd.uniform(-0.3, 0.3)
        sz = rd.randint(16, 30)
        c = FUCH if k % 2 else LIME
        H.append(f'<i class="spk" id="sp{i}" style="left:{x - sz // 2}px;top:{y - sz // 2}px;width:{sz}px;height:{sz}px;background:{c}"></i>')
        dx, dy = round(math.cos(a) * r * rd.uniform(0.7, 1.1)), round(math.sin(a) * r * rd.uniform(0.7, 1.1))
        to(f"#sp{i}", {"opacity": 0, "x": 0, "y": 0, "scale": 0.2, "rotation": 0},
           {"opacity": 1, "x": dx * 0.7, "y": dy * 0.7, "scale": 1, "rotation": 90}, t, 0.22, "power2.out")
        to(f"#sp{i}", {"opacity": 1, "x": dx * 0.7, "y": dy * 0.7, "scale": 1, "rotation": 90},
           {"opacity": 0, "x": dx, "y": dy, "scale": 0.3, "rotation": 180}, t + 0.22, 0.35, "power2.in", pre=False)
    SPK[0] += n


def ring(id_, x, y, size, t, col=LIME, d=0.6, over=False):
    (OVER if over else H).append(f'<i class="rng" id="{id_}" style="left:{x - size // 2}px;top:{y - size // 2}px;width:{size}px;height:{size}px;border-color:{col}"></i>')
    to(f"#{id_}", {"opacity": 0.9, "scale": 0.25}, {"opacity": 0, "scale": 1.5}, t, d, "power2.out", pre=False)


def bob(sel, t0, t1, amp=8, per=1.2, prop="y"):
    n = int((t1 - t0) / (per / 2))
    if n >= 2:
        to(sel, {prop: 0}, {prop: -amp}, t0, per / 2, "sine.inOut", pre=False, rep=n - 1)


def chev(id_, x, y, rot, t0, t1, axis="y", amp=14, col=FUCH):
    H.append(f'<i class="chv" id="{id_}" style="left:{x}px;top:{y}px"><b style="transform:rotate({rot}deg);border-color:{col}"></b></i>')
    to(f"#{id_}", {"opacity": 0, "scale": 0.4}, {"opacity": 1, "scale": 1}, t0, 0.2, "back.out(2)")
    n = int((t1 - t0 - 0.2) / 0.22)
    if n >= 2:
        to(f"#{id_}", {axis: 0}, {axis: amp}, t0 + 0.2, 0.22, "sine.inOut", pre=False, rep=n - 1)
    to(f"#{id_}", {"opacity": 1}, {"opacity": 0}, max(t1 - 0.15, t0 + 0.4), 0.15, "power2.in", pre=False)


def stamp(sel, t, s0=1.8, rot=-14):
    to(sel, {"opacity": 0, "scale": s0, "rotation": rot - 12}, {"opacity": 1, "scale": 1, "rotation": rot}, t, 0.2, "power4.in")


# timeline geometry (must match build/three_layer.js): left anchored at X0, clip and gap widths, spacing
X0, SP, GW = 142, 8, 76
CWS = [150, 125, 140, 105]
TY1, TY2 = 1120, 900          # track centre y: S1 / S4 / S7, and S2
CH = 196                      # clip height (three_layer.js reads it from __T)
TOP = TY1 - CH // 2


def gap_centres():
    x, out_ = X0, []
    for i, w in enumerate(CWS):
        x += w + SP
        if i < 3:
            out_.append(x + GW / 2)
            x += GW + SP
    return out_


GC = gap_centres()            # [338, 555, 787]
TRACK_W = sum(CWS) + 3 * GW + 6 * SP

GLASS = ("background: linear-gradient(150deg, rgba(255,255,255,.16), rgba(255,255,255,.05)); backdrop-filter: blur(26px) saturate(1.4); "
         "-webkit-backdrop-filter: blur(26px) saturate(1.4); border: 1.5px solid rgba(255,255,255,.30); "
         "box-shadow: 0 30px 80px rgba(0,0,0,.30), inset 0 1.5px 0 rgba(255,255,255,.35);")

# ================================================================== frame furniture: labels, grid, crosshairs
LABELS = [("01", "GAPS", 0), ("02", "DEAD AIR", S2), ("03", "THE COST", S3), ("04", "THE CUT", S4), ("05", "CHOPPY?", S5),
          ("06", "THE TRICK", S6), ("07", "FIRST CUT", S7), ("08", "CHECKLIST", S8)]
OVER.append('<div id="tL">CUT EVERY BREATH.</div><div id="tR">' +
            "".join(f'<span id="ix{k}"{" style=\"opacity:1\"" if k == 0 else ""}><b>{n}</b> / {lab}</span>' for k, (n, lab, _) in enumerate(LABELS)) + "</div>")
for k, (_, _, t) in enumerate(LABELS):
    if k:
        to(f"#ix{k}", {"opacity": 0, "y": 26}, {"opacity": 1, "y": 0}, t + 0.05, 0.3, "power3.out")
    t_end = LABELS[k + 1][2] if k + 1 < len(LABELS) else tlp
    to(f"#ix{k}", {"opacity": 1, "y": 0}, {"opacity": 0, "y": -26}, t_end - 0.12, 0.15, "power2.in", pre=False)
st("#ix0", {"opacity": 1, "y": 0}, tlp)
H.insert(0, '<div id="gridl"><i style="left:120px"></i><i style="left:959px"></i><b></b></div>'
            '<i class="xh" style="left:106px;top:1506px"></i><i class="xh" style="left:946px;top:1506px"></i>')

# ================================================================== S1 hook: not too long, full of gaps
t_isnt, t_long, t_gaps = W("isn't"), W("long"), W("gaps")
scene("s1", "", 0, S2, first=True)
# the ruler + TOO LONG? lives outside the scene so the loop can bring it back
H.append(f'<div id="rul" style="left:{X0}px;width:{TRACK_W}px;opacity:1"><i></i></div>'
         '<div id="tlong" style="opacity:1">TOO LONG?<i id="tstrk"></i></div>')
st("#rul", {"opacity": 1}, 0); st("#tlong", {"opacity": 1}, 0)
to("#tstrk", {"scaleX": 0}, {"scaleX": 1}, t_isnt + 0.05, 0.28, "power3.out")
sfx("boom", 0, -8); sfx("pop", 0.05, -10); sfx("snap", t_isnt + 0.05, -8)
punch("#tlong", t_long, 1.1)
out("#rul", t_gaps - 0.05); out("#tlong", t_gaps - 0.05)
for k, x in enumerate(GC):
    chev(f"cvg{k}", round(x - 20), TOP - 70, 45, t_gaps + 0.06 * k, S2 - 0.1, "y", 12)
sfx("boom", t_gaps, -4); shake(t_gaps + 0.04, 6)
OVER.append(f'<div id="ph1" style="left:{X0 - 2}px;top:{TOP - 40}px;height:{CH + 80}px;opacity:1"><i></i></div>')
to("#ph1", {"x": 0}, {"x": TRACK_W}, 0, S2 - 0.1, "none")
out("#ph1", S2 - 0.25, 0.15)
st("#ph1", {"opacity": 1, "x": 0}, tlp); to("#ph1", {"x": 0}, {"x": 60}, tlp, DUR - tlp, "none", pre=False)
sparkle(t_gaps + 0.05, round(GC[1]), TY1, 10, 220)

# ================================================================== S2 name the gaps
t_br0, t_um0, t_pa0 = W("breath"), W("um"), W("pause")
WAVE_BREATH = "".join(f'<i style="left:{20 + k * 14}px;height:{6 + round(10 * abs(math.sin(k * 1.7)) * (0.4 + 0.6 * math.sin(k / 52 * math.pi)))}px"></i>' for k in range(52))
WAVE_UM = "".join(f'<i style="left:{20 + k * 14}px;height:{6 + round(70 * math.sin(k / 51 * math.pi) ** 1.4 * (0.75 + 0.25 * abs(math.sin(k * 0.9))))}px"></i>' for k in range(52))
WAVE_PAUSE = "".join(f'<i style="left:{20 + k * 14}px;height:4px"></i>' for k in range(52))
insp = (f'<div class="gl" id="insp"><small class="mo" id="ihd">INSPECT GAP</small><small class="mo r">DEAD AIR</small>'
        + "".join(f'<div class="iv" id="iv{k}"><small class="mo">GAP 0{k + 1}</small><b>{nm}.</b><div class="wv">{wv}</div></div>'
                  for k, (nm, wv) in enumerate((("BREATH", WAVE_BREATH), ("UM", WAVE_UM), ("PAUSE", WAVE_PAUSE))))
        + '</div><i id="con"></i>')
scene("s2", insp, S2, S3)
enter("#insp", S2 + 0.1, 60, 0.4)
for k, t in enumerate((t_br0, t_um0, t_pa0)):
    to(f"#iv{k}", {"opacity": 0, "x": 60}, {"opacity": 1, "x": 0}, t - 0.04, 0.28, "power3.out")
    if k < 2:
        to(f"#iv{k}", {"opacity": 1, "x": 0}, {"opacity": 0, "x": -60}, (t_um0, t_pa0)[k] - 0.14, 0.14, "power2.in", pre=False)
    to(f"#iv{k} .wv i", {"scaleY": 0}, {"scaleY": 1}, t + 0.05, 0.35, "power3.out")
    st("#con", {"left": round(GC[k]) - 2}, t - 0.04)
    to("#con", {"scaleY": 0}, {"scaleY": 1}, t - 0.04, 0.2, "power3.out", pre=(k == 0))
    sfx("pop", t, -6)

# ================================================================== S3 a second with nothing to watch
t_sec, t_noth, t_watch = W("second"), W("nothing"), W("watch")
cnt = "".join(f'<b id="n{k}">{k / 10:.1f}<small>s</small></b>' for k in range(11))
ph = ('<div id="ph3"><div id="scr3"><div id="feedA"><i class="who"></i><i class="ln1"></i><i class="ln2"></i><div id="dots3"><i></i><i></i><i></i></div>'
      '<em id="nil">NOTHING ON SCREEN</em></div><div id="feedB"><i class="tpl"></i><em>NEXT REEL</em></div></div></div>')
s3 = (f'<div id="tmr"><svg viewBox="0 0 280 280" width="280" height="280"><circle cx="140" cy="140" r="122" fill="none" stroke="rgba(255,255,255,.18)" stroke-width="10"/>'
      f'<circle id="arc" cx="140" cy="140" r="122" fill="none" stroke="{LIME}" stroke-width="10" stroke-linecap="round" '
      f'stroke-dasharray="767" stroke-dashoffset="767" transform="rotate(-90 140 140)"/></svg><div id="cnt">{cnt}</div></div>' + ph)
scene("s3", s3, S3, S4)
pop("#tmr", S3 + 0.08, 0.35, 0.6)
enter("#ph3", S3 + 0.18, 80, 0.4)
st("#n0", {"opacity": 1}, S3)
for k in range(1, 11):
    tk = t_sec + (t_noth + 0.25 - t_sec) * k / 10
    st(f"#n{k}", {"opacity": 1}, tk); st(f"#n{k - 1}", {"opacity": 0}, tk)
to("#arc", {"strokeDashoffset": 767}, {"strokeDashoffset": 0}, t_sec, t_noth + 0.25 - t_sec, "none")
sfx("tick", t_sec, -2)
punch("#tmr", t_noth + 0.25, 1.1); ring("rg3", 540, 790, 300, t_noth + 0.27)
to("#feedA .who, #feedA .ln1, #feedA .ln2", {"opacity": 1}, {"opacity": 0.12}, t_noth, 0.3, "power2.out", pre=False)
pop("#nil", t_noth + 0.1, 0.3, 0.7)
bob("#dots3 i", S3 + 0.3, t_watch, 6, 0.5)
H.append('<div class="cur" id="cur3" style="left:508px;top:1330px"><i></i></div>')
to("#cur3", {"opacity": 0, "y": 120}, {"opacity": 1, "y": 0}, t_watch - 0.35, 0.25, "power3.out")
to("#cur3", {"y": 0}, {"y": -300}, t_watch, 0.3, "power2.in", pre=False)
out("#cur3", t_watch + 0.28, 0.12)
to("#feedA", {"y": 0}, {"y": -520}, t_watch + 0.05, 0.32, "power3.inOut")
to("#feedB", {"y": 520}, {"y": 0}, t_watch + 0.05, 0.32, "power3.inOut")
sfx("swish", t_watch, -6)

# ================================================================== S4 cut them: one take, delete, touching
t_cut0, t_film, t_take = W("cut"), W("film"), W("one", 1)
t_del, t_d1, t_d2, t_d3 = W("delete"), W("breath", 1), W("um", 1), W("restart")
t_touch = W("touching")
s4 = (f'<div id="rec"><i></i>REC<span>TAKE 01</span></div>'
      f'<div id="brc" style="left:{X0}px;width:{TRACK_W}px"><b>ONE TAKE</b></div>'
      f'<div id="ghost" style="left:{X0}px;width:{TRACK_W}px;top:{TOP}px"><small class="mo">BEFORE</small></div>'
      '<div id="dl"><span id="dl0">&#10005; BREATH</span><span id="dl1">&#10005; UM</span><span id="dl2">&#10005; RESTART</span></div>'
      '<div id="shorter">SAME WORDS. NO GAPS.</div>')
scene("s4", s4, S4, S5)
sfx("slice", t_cut0 + 0.02, -2); sfx("boom", t_cut0 + 0.05, -10); shake(t_cut0 + 0.12, 5)
pop("#rec", t_film - 0.02, 0.3, 0.6); sfx("rec", t_film, -2)
to("#rec i", {"opacity": 1}, {"opacity": 0.2}, t_film + 0.3, 0.4, "steps(1)", pre=False, rep=int((S5 - t_film - 0.3) / 0.4) - 1)
to("#brc", {"opacity": 0, "scaleX": 0.3}, {"opacity": 1, "scaleX": 1}, t_take - 0.03, 0.35, "power3.out")
sfx("pop", t_take, -8)
out("#brc", t_del - 0.15)
to("#ghost", {"opacity": 0}, {"opacity": 1}, t_del, 0.3, "power2.out")
for k, t in enumerate((t_d1, t_d2, t_d3)):
    pop(f"#dl{k}", t + 0.05, 0.3, 0.5)
    sfx("slice", t - 0.02, -2); sfx("snap", t + 0.3, -4)
    shake(t + 0.04, 4)
to("#shorter", {"opacity": 0, "y": 30}, {"opacity": 1, "y": 0}, t_touch - 0.02, 0.3, "power3.out")
sfx("snap", t_touch, -2); sfx("chime", t_touch + 0.1, -12)

# ================================================================== S5 choppy?
t_chop = W("choppy")
H.append('<div id="scan"></div>')
for (a, b) in ((S5 + 0.05, S5 + 0.35), (t_chop - 0.05, t_chop + 0.55)):
    n = int((b - a) * 15)
    for k in range(n):
        tt = a + k / 15
        dx = random.Random(int(tt * 1000)).choice((-10, -6, 6, 10))
        st("#gl3d", {"filter": f"drop-shadow({dx}px 0 0 rgba(216,53,154,.9)) drop-shadow({-dx}px 0 0 rgba(120,255,220,.7))"}, tt)
        st("#scan", {"opacity": random.Random(int(tt * 999)).choice((0.25, 0.5, 0.1))}, tt)
    st("#gl3d", {"filter": "none"}, b); st("#scan", {"opacity": 0}, b)
sfx("glitch", S5 + 0.05, -6); sfx("glitch", t_chop - 0.05, -2)

# ================================================================== S6 the trick: waveform zoom
t_trick, t_cut1, t_bef1, t_first0 = W("trick"), W("cut", 1), W("before", 1), W("first")
t_sound1, t_tiny, t_after, t_wd1 = W("sound", 1), W("tiny"), W("after"), WE("word", 1)
rd = random.Random(7)
A_bars = [(60 + k * 10, rd.randint(70, 230)) for k in range(28)]
T_bars = [(340 + k * 10, round(48 * (1 - k / 8) ** 1.6) + 4) for k in range(8)]
B_bars = [(560 + k * 10, (230, 210, 180) [k] if k < 3 else rd.randint(80, 220)) for k in range(24)]


def bars(lst, cls=""):
    return "".join(f'<rect class="{cls}" x="{x}" y="{330 - h / 2}" width="6" height="{h}" rx="3"/>' for x, h in lst)


wsvg = (f'<svg id="wsv" viewBox="0 0 840 620" width="840" height="620">'
        f'<defs><pattern id="hatch" width="14" height="14" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">'
        f'<rect width="5" height="14" fill="rgba(216,53,154,.55)"/></pattern></defs>'
        f'<line x1="40" y1="330" x2="800" y2="330" stroke="rgba(255,255,255,.25)" stroke-width="2"/>'
        f'<g id="wa" fill="{PAPER}">{bars(A_bars)}</g><g id="wt" fill="{PAPER}" opacity=".85">{bars(T_bars)}</g>'
        f'<g id="ws"><rect x="414" y="150" width="134" height="360" fill="url(#hatch)" opacity=".9"/>'
        f'<line x1="414" y1="330" x2="548" y2="330" stroke="{PAPER}" stroke-width="3"/>'
        f'<text x="481" y="140" text-anchor="middle" class="mt" fill="{FUCH}">SILENCE</text></g>'
        f'<g id="wb"><g fill="{PAPER}">{bars(B_bars[3:])}</g><g id="wb0" fill="{PAPER}">{bars(B_bars[:3])}</g>'
        f'<text x="675" y="575" text-anchor="middle" class="mt" fill="{DIM}">NEXT WORD</text></g>'
        f'<text x="195" y="575" text-anchor="middle" class="mt" fill="{DIM}">LAST WORD</text>'
        f'<g id="brT"><path d="M334 128 V108 H412 V128" fill="none" stroke="{FUCH}" stroke-width="6" stroke-linecap="round"/>'
        f'<text x="373" y="90" text-anchor="middle" class="mt" fill="{FUCH}">TINY TAIL</text></g>'
        f'<g id="cutA"><line x1="414" y1="170" x2="414" y2="500" stroke="{LIME}" stroke-width="6"/></g>'
        f'<g id="cutB"><line x1="548" y1="150" x2="548" y2="520" stroke="{LIME}" stroke-width="6"/>'
        f'<rect x="508" y="100" width="80" height="40" rx="8" fill="{LIME}"/><text x="548" y="129" text-anchor="middle" class="mt" fill="{BG}">CUT</text></g>'
        f'<g id="xhB"><circle cx="548" cy="330" r="9" fill="{LIME}"/><path d="M548 290 V370 M508 330 H588" stroke="{LIME}" stroke-width="3"/></g>'
        f'<circle id="seam" cx="414" cy="330" r="30" fill="none" stroke="{LIME}" stroke-width="6"/>'
        '</svg>')
s6 = (f'<div class="gl" id="wvp"><small class="mo" style="left:40px;top:30px">WAVEFORM</small>'
      f'<small class="mo" style="right:40px;top:30px">ZOOM</small>{wsvg}</div>')
scene("s6", s6, S6, S7)
enter("#wvp", S6 + 0.08, 70, 0.4)
to("#wa rect, #wt rect, #wb rect", {"scaleY": 0, "transformOrigin": "50% 50%"}, {"scaleY": 1, "transformOrigin": "50% 50%"}, t_trick - 0.1, 0.45, "power3.out")
to("#cutB", {"x": 300, "opacity": 0}, {"x": 0, "opacity": 1}, t_cut1, t_bef1 + 0.15 - t_cut1, "power4.out")
sfx("snap", t_bef1 + 0.12, -2)
to("#xhB", {"opacity": 0, "scale": 2.4, "transformOrigin": "50% 50%"}, {"opacity": 1, "scale": 1, "transformOrigin": "50% 50%"}, t_first0 - 0.05, 0.25, "back.out(2)")
sfx("pop", t_first0, -6)
to("#wb0", {"fill": PAPER}, {"fill": LIME}, t_sound1 - 0.03, 0.12, "power2.out", pre=False)
to("#brT", {"opacity": 0, "y": -20}, {"opacity": 1, "y": 0}, t_tiny - 0.03, 0.3, "back.out(2)")
sfx("pop", t_tiny, -6)
to("#cutA", {"x": -260, "opacity": 0}, {"x": 0, "opacity": 1}, t_after - 0.05, 0.3, "power4.out")
sfx("snap", t_after + 0.2, -4)
tcol = t_wd1 + 0.08
to("#ws", {"opacity": 1}, {"opacity": 0}, tcol, 0.18, "power2.in", pre=False)
to("#wb", {"x": 0}, {"x": -134}, tcol + 0.05, 0.3, "power3.inOut", pre=False)
to("#cutB", {"x": 0, "opacity": 1}, {"x": -134, "opacity": 0}, tcol + 0.05, 0.3, "power3.inOut", pre=False)
to("#seam", {"opacity": 0.9, "scale": 0.3, "transformOrigin": "50% 50%"}, {"opacity": 0, "scale": 2, "transformOrigin": "50% 50%"}, tcol + 0.3, 0.45, "power2.out")
sfx("snap", tcol + 0.3, -2)

# ================================================================== S7 the first cut
t_forget, t_very, t_first1, t_start, t_mid = W("forget"), W("very"), W("first", 1), W("start"), W("mid-sentence")
t_not, t_br2 = W("not"), W("breath", 2)
OVER.append(f'<div id="phd" style="left:{X0 - 2}px"><b>00:00</b><i></i></div>'
            f'<div id="f1" style="left:{X0}px">FRAME 1 = FIRST WORD</div>'
            '<div id="nb">BREATH<i></i></div>')
s7 = ""
scene("s7", s7, S7, S8)
to("#phd", {"opacity": 0, "y": -40}, {"opacity": 1, "y": 0}, S7 + 0.35, 0.3, "back.out(2)")
out("#phd", S8 - 0.16)
punch("#phd b", t_forget, 1.25); sfx("pop", t_forget, -6)
sfx("pop", t_first1, -6)
sfx("slice", t_start + 0.1, -2); shake(t_start + 0.16, 5)
to("#f1", {"opacity": 0, "x": -30}, {"opacity": 1, "x": 0}, t_mid + 0.05, 0.3, "power3.out")
out("#f1", S8 - 0.16)
pop("#nb", t_not - 0.02, 0.3, 0.6)
to("#nb i", {"scaleX": 0, "rotation": -6}, {"scaleX": 1, "rotation": -6}, t_br2, 0.22, "power4.out")
sfx("boom", t_br2 + 0.02, -8); sfx("snap", t_br2 + 0.02, -6)
out("#nb", S8 - 0.16)

# ================================================================== S8 CTA: COMMENT CUTS, the checklist
t_cm, t_cuts, t_jump, t_ck = W("comment"), W("cuts"), W("jump"), W("checklist")
ROWS = ["Film in one take", "Cut every gap", "Leave a tiny tail", "Start mid-sentence"]
s8 = ('<div id="cm8">COMMENT</div><i id="box8"></i>'
      '<div class="gl" id="ck8"><small class="mo" style="left:44px;top:34px">JUMP CUT CHECKLIST</small>'
      '<small class="mo" style="right:44px;top:34px;color:' + LIME + '">IN YOUR DMS</small>'
      + "".join(f'<div class="ckr" id="ckr{k}"><i><u></u></i><b>0{k + 1}</b>{r}</div>' for k, r in enumerate(ROWS)) + '</div>')
scene("s8", s8, S8, tlp)
enter("#cm8", S8 + 0.04, 30, 0.3)
for k in range(4):
    sfx("key", t_cuts - 0.14 + 0.07 * k + 0.1, -10)
to("#box8", {"opacity": 0, "scale": 1.15}, {"opacity": 1, "scale": 1}, t_cuts + 0.25, 0.3, "back.out(2)")
to("#box8", {"scale": 1}, {"scale": 1.04}, t_cuts + 0.6, 0.35, "sine.inOut", pre=False, rep=3)
enter("#ck8", t_cuts + 0.3, 80, 0.4)
for k, t in enumerate((t_jump - 0.05, W("cut", 3), t_ck, t_ck + 0.5)):
    to(f"#ckr{k} i", {"backgroundColor": "rgba(255,255,255,0)", "borderColor": "rgba(243,241,234,.7)"},
       {"backgroundColor": LIME, "borderColor": LIME}, t, 0.15, "power2.out")
    pop(f"#ckr{k} u", t, 0.25, 0.3)
    st(f"#ckr{k}", {"color": PAPER}, t)
    sfx("pop", t, -8)
sfx("chime", t_ck + 0.55, -8)
sparkle(t_ck + 0.55, 540, 1190, 10, 260)

# ================================================================== camera push, wipes, loop
SCN = [("s1", 0, S2), ("s2", S2, S3), ("s3", S3, S4), ("s4", S4, S5), ("s5", S5, S6), ("s6", S6, S7), ("s7", S7, S8), ("s8", S8, tlp)]
for sid, a, b in SCN:
    if sid == "s5":
        continue
    t0 = a + (0.36 if a else 0)
    to(f"#{sid}", {"scale": 1}, {"scale": 1.03}, t0, max(0.5, b - t0), "sine.inOut", pre=(a == 0))
WIPES = (S3, S6, S8, tlp)
for k, t in enumerate(WIPES):
    H.append(f'<i class="wp" id="wpa{k}"></i><i class="wp fu" id="wpb{k}"></i>')
    to(f"#wpa{k}", {"x": 0}, {"x": 3200}, t - 0.22, 0.42, "power2.inOut")
    to(f"#wpb{k}", {"x": 0}, {"x": 3200}, t - 0.16, 0.42, "power2.inOut")
    sfx("swish", t - 0.2, -10)
H.append('<div class="hl" id="hlloop">' + " ".join(f'<span{" style=\"color:" + LIME + "\"" if w == "YOUR" else ""}>{w}</span>'
                                                  for w in ("YOUR", "REEL", "ISN'T", "TOO", "LONG.")) + '</div>')
hide("#s8", tlp); show("#hlloop", tlp)
st("#rul", {"opacity": 1}, tlp); st("#tlong", {"opacity": 1}, tlp); st("#tstrk", {"scaleX": 0}, tlp)

# ================================================================== the one text: spoken words as the headline


def disp(tok):
    return tok.upper(), ("key" if norm(tok) in KEY else "")


caps, CAPT = [], []
cw = [(SCRIPT[i], WORDS[i]["s"], WORDS[i]["e"]) for i in range(len(WORDS)) if WORDS[i]["s"] < S8 - 0.05]
chunks, cur = [], []
for i in range(len(cw)):
    if i in BREAK and cur:
        chunks.append(cur); cur = []
    cur.append(i)
if cur:
    chunks.append(cur)
for n, ch in enumerate(chunks):
    cid = f"hl{n}"
    words = [disp(cw[i][0]) for i in ch]
    caps.append(f'<div class="hl" id="{cid}"{" style=\"opacity:1\"" if n == 0 else ""}>' +
                " ".join(f'<span id="{cid}w{a}" class="{k}"{" style=\"color:" + LIME + "\"" if n == 0 and a == 0 else ""}>{t}</span>' for a, (t, k) in enumerate(words)) + "</div>")
    t0 = 0 if n == 0 else cw[ch[0]][1] - 0.04
    t1 = cw[ch[-1] + 1][1] - 0.04 if ch[-1] + 1 < len(cw) else min(S8 - 0.06, cw[ch[-1]][2] + 0.3)
    CAPT.append([cid, t0, t1])
    for a, i in enumerate(ch):
        we = cw[i + 1][1] if i + 1 < len(cw) else cw[i][2] + 0.25
        if n == 0:
            punch(f"#{cid}w{a}", max(0, cw[i][1] - 0.02), 1.06)
        else:
            to(f"#{cid}w{a}", {"opacity": 0, "y": 30}, {"opacity": 1, "y": 0}, cw[i][1] - 0.03, 0.16, "power3.out")
        st(f"#{cid}w{a}", {"color": LIME}, cw[i][1]); st(f"#{cid}w{a}", {"color": PAPER}, we)
        if words[a][1] == "key":
            to(f"#{cid}w{a}", {"backgroundSize": "0% 24%"}, {"backgroundSize": "100% 24%"}, cw[i][1] + 0.05, 0.25, "power2.out")
for k, (cid, t0, t1) in enumerate(CAPT):
    if k + 1 < len(CAPT):
        t1 = min(t1, CAPT[k + 1][1] - 0.01)
    if k:
        show(f"#{cid}", t0)
    hide(f"#{cid}", min(t1, S8 - 0.06))
st("#hl0w0", {"color": LIME}, 0)

# ================================================================== living background: the neo-Swiss gradient
to("#band", {"x": 0, "y": 0, "rotation": -16}, {"x": 60, "y": -70, "rotation": -10}, 0, DUR / 2, "sine.inOut")
to("#band", {"x": 60, "y": -70, "rotation": -10}, {"x": 0, "y": 0, "rotation": -16}, DUR / 2, DUR / 2, "sine.inOut", pre=False)
to("#haze", {"x": 0, "y": 0, "scale": 1}, {"x": -90, "y": -40, "scale": 1.12}, 0, DUR / 2, "sine.inOut")
to("#haze", {"x": -90, "y": -40, "scale": 1.12}, {"x": 0, "y": 0, "scale": 1}, DUR / 2, DUR / 2, "sine.inOut", pre=False)
to("#limeg", {"x": 0, "y": 0, "scale": 1}, {"x": -60, "y": -50, "scale": 1.1}, 0, DUR / 3, "sine.inOut")
to("#limeg", {"x": -60, "y": -50, "scale": 1.1}, {"x": 0, "y": 0, "scale": 1}, DUR / 3, DUR / 3, "sine.inOut", pre=False)
to("#limeg", {"x": 0, "y": 0, "scale": 1}, {"x": -60, "y": -50, "scale": 1.1}, 2 * DUR / 3, DUR / 3, "sine.inOut", pre=False)
for t in (S2, S3, S4, S5, S6, S7, S8):
    to("#bgall", {"opacity": 1.0}, {"opacity": 0.75}, t - 0.05, 0.12, "power2.out", pre=False)
    to("#bgall", {"opacity": 0.75}, {"opacity": 1.0}, t + 0.07, 0.5, "power2.out", pre=False)
for k in range(int(DUR * 12)):
    st("#grain", {"backgroundPosition": f"{random.Random(k).randint(0, 400)}px {random.Random(k + 99).randint(0, 400)}px"}, k / 12)

CSS = f"""
@font-face {{ font-family: Inter; font-weight: 500; src: url("assets/fonts/inter-latin-500-normal.woff2"); }}
@font-face {{ font-family: Inter; font-weight: 600; src: url("assets/fonts/inter-latin-600-normal.woff2"); }}
@font-face {{ font-family: Inter; font-weight: 700; src: url("assets/fonts/inter-latin-700-normal.woff2"); }}
@font-face {{ font-family: Inter; font-weight: 800; src: url("assets/fonts/inter-latin-800-normal.woff2"); }}
@font-face {{ font-family: Mono; font-weight: 700; src: url("assets/fonts/JetBrainsMono-Bold.ttf"); }}
* {{ margin: 0; padding: 0; box-sizing: border-box; }}
html, body {{ width: 1080px; height: 1920px; overflow: hidden; background: {BG}; }}
#root {{ position: relative; width: 1080px; height: 1920px; overflow: hidden; background: {BG}; color: {PAPER}; font-family: Inter; }}
#bgall {{ position: absolute; inset: 0; overflow: hidden; }}
#bgall i {{ position: absolute; display: block; }}
#band {{ left: -560px; top: 860px; width: 2200px; height: 1150px;
  background: radial-gradient(ellipse 50% 50% at 50% 50%, rgba(218,58,156,1) 0%, rgba(218,58,156,.92) 30%, rgba(178,40,120,.55) 52%, rgba(120,30,80,0) 72%); }}
#haze {{ left: 330px; top: 1290px; width: 1100px; height: 820px; background: radial-gradient(ellipse 50% 50% at 50% 50%, rgba(244,207,198,.9), rgba(244,207,198,0) 70%); }}
#limeg {{ left: 480px; top: 1480px; width: 1200px; height: 1000px; background: radial-gradient(ellipse 50% 50% at 50% 50%, rgba(212,244,112,1) 0%, rgba(212,244,112,.85) 28%, rgba(212,244,112,0) 66%); }}
#shade {{ left: 0; top: 0; width: 1080px; height: 1920px; background: linear-gradient(180deg, {BG} 0%, {BG} 33%, rgba(4,20,9,.55) 44%, rgba(4,20,9,0) 56%); }}
#gridl {{ position: absolute; inset: 0; pointer-events: none; }}
#gridl i {{ position: absolute; top: 296px; width: 1.5px; height: 1224px; background: rgba(255,255,255,.12); display: block; }}
#gridl b {{ position: absolute; left: 120px; top: 296px; width: 840px; height: 1.5px; background: rgba(255,255,255,.14); display: block; }}
.xh {{ position: absolute; width: 28px; height: 28px; display: block; }}
.xh:before, .xh:after {{ content: ""; position: absolute; background: rgba(243,241,234,.6); }}
.xh:before {{ left: 13px; top: 0; width: 2px; height: 28px; }} .xh:after {{ top: 13px; left: 0; height: 2px; width: 28px; }}
#tL, #tR {{ position: absolute; top: 258px; font: 700 22px Mono; letter-spacing: 1px; color: {DIM}; z-index: 20; }}
#tL {{ left: 120px; }}
#tR {{ right: 120px; width: 400px; height: 30px; }}
#tR span {{ position: absolute; right: 0; top: 0; white-space: nowrap; opacity: 0; }}
#tR b {{ color: {LIME}; }}
#cam {{ position: absolute; inset: 0; }}
.sc {{ position: absolute; inset: 0; opacity: 0; }}
.gl {{ position: absolute; border-radius: 34px; {GLASS} opacity: 0; }}
.mo {{ position: absolute; font: 700 22px Mono; letter-spacing: 2px; color: {DIM}; }}
.mo.r {{ right: 40px; top: 30px; }}
.mt {{ font: 700 22px Mono; letter-spacing: 2px; }}
.hl {{ position: absolute; left: 116px; width: 860px; top: 322px; text-align: left; font: 800 104px Inter; line-height: .95;
  letter-spacing: -4px; color: {PAPER}; opacity: 0; z-index: 15; }}
.hl span {{ display: inline-block; padding: 0 4px; background: linear-gradient({FUCH}, {FUCH}) no-repeat 0 90% / 0% 24%; }}
#hlloop {{ opacity: 0; }}
.spk {{ position: absolute; opacity: 0; clip-path: polygon(50% 0, 62% 38%, 100% 50%, 62% 62%, 50% 100%, 38% 62%, 0 50%, 38% 38%); z-index: 25; }}
.wp {{ position: absolute; left: -1500px; top: -100px; width: 1300px; height: 2200px; background: {LIME}; z-index: 28; display: block; }}
.wp.fu {{ width: 240px; left: -440px; background: {FUCH}; }}
.rng {{ position: absolute; border: 6px solid {LIME}; border-radius: 50%; opacity: 0; z-index: 16; display: block; }}
.chv {{ position: absolute; width: 40px; height: 40px; opacity: 0; z-index: 7; display: block; }}
.chv b {{ position: absolute; inset: 6px; border: solid {FUCH}; border-width: 0 9px 9px 0; display: block; }}
.cur {{ position: absolute; width: 64px; height: 64px; border-radius: 50%; background: rgba(255,255,255,.28); border: 4px solid #fff; z-index: 12; opacity: 0; }}
.cur i {{ position: absolute; inset: -4px; border-radius: 50%; border: 4px solid {LIME}; opacity: 0; display: block; }}
.tpl {{ position: absolute; left: 50%; top: 44%; margin: -24px 0 0 -16px; width: 0; height: 0; border-left: 40px solid rgba(255,255,255,.95);
  border-top: 24px solid transparent; border-bottom: 24px solid transparent; display: block; }}
/* S1 */
#rul {{ position: absolute; top: {TOP - 80}px; height: 26px; border-left: 3px solid rgba(243,241,234,.7); border-right: 3px solid rgba(243,241,234,.7); opacity: 0; }}
#rul i {{ position: absolute; left: 0; right: 0; top: 11px; height: 3px; background: rgba(243,241,234,.7); display: block; }}
#tlong {{ position: absolute; left: 0; right: 0; margin: 0 auto; width: max-content; top: {TOP - 110}px; font: 700 34px Mono; letter-spacing: 2px; color: {PAPER};
  background: {BG}; border: 2px solid rgba(243,241,234,.7); padding: 10px 22px 8px; border-radius: 12px; opacity: 0; z-index: 3; }}
#tstrk {{ position: absolute; left: -10px; right: -10px; top: 46%; height: 7px; background: {LIME}; transform-origin: 0 50%; display: block; }}
#ph1 {{ position: absolute; width: 5px; background: {LIME}; z-index: 18; box-shadow: 0 0 24px rgba(212,244,112,.8); }}
#ph1 i {{ position: absolute; left: -12px; top: -14px; border-left: 14px solid transparent; border-right: 14px solid transparent; border-top: 18px solid {LIME}; display: block; }}
/* S2 */
#insp {{ left: 120px; top: 1080px; width: 840px; height: 400px; }}
#ihd {{ left: 40px; top: 30px; }}
.iv {{ position: absolute; inset: 0; opacity: 0; }}
.iv small {{ left: 40px; top: 96px; color: {LIME}; }}
.iv b {{ position: absolute; left: 36px; top: 124px; font: 800 120px Inter; letter-spacing: -5px; color: {PAPER}; line-height: 1; }}
.wv {{ position: absolute; left: 40px; right: 40px; bottom: 40px; height: 120px; border-top: 1.5px solid rgba(255,255,255,.16); }}
.wv i {{ position: absolute; top: 60px; width: 7px; border-radius: 4px; background: {FUCH}; transform: translateY(-50%); display: block; }}
#con {{ position: absolute; top: {TY2 + CH // 2}px; width: 4px; height: {1080 - TY2 - CH // 2}px; background: {LIME}; transform-origin: 50% 0; display: block; z-index: 2; }}
#con:after {{ content: ""; position: absolute; left: -7px; bottom: -9px; width: 18px; height: 18px; border-radius: 50%; background: {LIME}; }}
/* S3 */
#tmr {{ position: absolute; left: 400px; top: 650px; width: 280px; height: 280px; opacity: 0; }}
#cnt {{ position: absolute; inset: 0; }}
#cnt b {{ position: absolute; left: 0; right: 0; top: 92px; text-align: center; font: 700 84px Mono; color: {LIME}; opacity: 0; letter-spacing: -2px; }}
#cnt small {{ font-size: 40px; }}
#ph3 {{ position: absolute; left: 380px; top: 960px; width: 320px; height: 500px; border: 10px solid #0B0F0C; border-radius: 46px; background: #0B0F0C;
  box-shadow: 0 30px 70px rgba(0,0,0,.4); opacity: 0; }}
#scr3 {{ position: absolute; inset: 0; border-radius: 36px; overflow: hidden; }}
#feedA, #feedB {{ position: absolute; inset: 0; }}
#feedA {{ background: linear-gradient(170deg, #26332B, #141C17); }}
#feedA .who {{ position: absolute; left: 95px; top: 120px; width: 110px; height: 110px; border-radius: 50%; background: rgba(255,255,255,.35); display: block; }}
#feedA .ln1, #feedA .ln2 {{ position: absolute; left: 50px; height: 18px; border-radius: 9px; background: rgba(255,255,255,.3); display: block; }}
#feedA .ln1 {{ top: 330px; width: 200px; }} #feedA .ln2 {{ top: 362px; width: 140px; }}
#dots3 {{ position: absolute; left: 0; right: 0; top: 260px; text-align: center; }}
#dots3 i {{ display: inline-block; width: 16px; height: 16px; border-radius: 50%; background: {PAPER}; margin: 0 6px; }}
#nil {{ position: absolute; left: 0; right: 0; top: 410px; text-align: center; font: normal 700 18px Mono; letter-spacing: 2px; color: {FUCH}; opacity: 0; }}
#feedB {{ background: linear-gradient(160deg, {BG} 0%, {FUCH} 55%, {LIME} 100%); }}
#feedB em {{ position: absolute; left: 0; right: 0; bottom: 40px; text-align: center; font: normal 700 20px Mono; letter-spacing: 3px; color: {BG}; }}
/* S4 */
#rec {{ position: absolute; left: 0; right: 0; margin: 0 auto; width: max-content; top: 770px; font: 700 34px Mono; letter-spacing: 3px; color: {PAPER};
  padding: 12px 26px 10px 66px; border-radius: 40px; background: rgba(4,20,9,.75); border: 2px solid rgba(255,255,255,.3); opacity: 0; }}
#rec i {{ position: absolute; left: 26px; top: 19px; width: 26px; height: 26px; border-radius: 50%; background: {FUCH}; display: block; }}
#rec span {{ margin-left: 22px; color: {LIME}; }}
#brc {{ position: absolute; top: {TOP - 60}px; height: 34px; border: 4px solid {LIME}; border-bottom: 0; border-radius: 12px 12px 0 0; opacity: 0; }}
#brc b {{ position: absolute; left: 0; right: 0; margin: 0 auto; width: max-content; top: -24px; background: {LIME}; color: {BG}; font: 700 26px Mono;
  letter-spacing: 2px; padding: 6px 16px 4px; border-radius: 8px; }}
#ghost {{ position: absolute; height: {CH}px; border: 3px dashed rgba(243,241,234,.45); border-radius: 18px; opacity: 0; }}
#ghost small {{ right: 14px; top: -34px; }}
#dl {{ position: absolute; left: 120px; right: 120px; top: {TOP + CH + 70}px; display: flex; justify-content: center; gap: 18px; }}
#dl span {{ font: 700 28px Mono; letter-spacing: 1px; color: {PAPER}; background: rgba(216,53,154,.9); padding: 10px 18px 8px; border-radius: 10px; opacity: 0; white-space: nowrap; }}
#shorter {{ position: absolute; left: 0; right: 0; text-align: center; top: {TOP + CH + 160}px; font: 700 34px Mono; letter-spacing: 3px; color: {LIME}; opacity: 0; }}
#scan {{ position: absolute; inset: 0; background: repeating-linear-gradient(0deg, rgba(255,255,255,.07) 0 2px, rgba(0,0,0,0) 2px 7px); opacity: 0; z-index: 17; pointer-events: none; }}
/* S6 */
#wvp {{ left: 120px; top: 700px; width: 840px; height: 640px; }}
#wvp .mo {{ position: absolute; }}
#wsv {{ position: absolute; left: 0; top: 10px; }}
#brT, #cutA, #cutB, #xhB, #seam {{ opacity: 0; }}
/* S7 */
#phd {{ position: absolute; top: {TOP - 90}px; width: 4px; height: {CH + 180}px; background: {LIME}; opacity: 0; z-index: 18; }}
#phd b {{ position: absolute; left: -2px; top: -44px; background: {LIME}; color: {BG}; font: 700 26px Mono; padding: 6px 12px 4px; border-radius: 8px; white-space: nowrap; }}
#phd i {{ position: absolute; left: -12px; top: -4px; border-left: 14px solid transparent; border-right: 14px solid transparent; border-top: 16px solid {LIME}; display: block; }}
#f1 {{ position: absolute; top: {TOP + CH + 110}px; font: 700 30px Mono; letter-spacing: 2px; color: {LIME}; opacity: 0; z-index: 18; white-space: nowrap; }}
#nb {{ position: absolute; left: 0; right: 0; margin: 0 auto; width: max-content; top: 800px; font: 800 64px Inter; letter-spacing: -2px; color: {PAPER};
  background: rgba(216,53,154,.95); padding: 6px 30px 10px; border-radius: 16px; opacity: 0; z-index: 18; }}
#nb i {{ position: absolute; left: -16px; right: -16px; top: 46%; height: 10px; background: {LIME}; transform-origin: 0 50%; display: block; }}
/* S8 */
#cm8 {{ position: absolute; left: 0; right: 0; top: 680px; text-align: center; font: 700 40px Mono; letter-spacing: 14px; color: {PAPER}; opacity: 0; }}
#box8 {{ position: absolute; left: 172px; top: 748px; width: 736px; height: 196px; border-radius: 34px; border: 6px solid {LIME}; opacity: 0; display: block; }}
#ck8 {{ left: 150px; top: 1000px; width: 780px; height: 420px; }}
.ckr {{ position: absolute; left: 44px; right: 44px; height: 70px; font: 600 40px Inter; letter-spacing: -1px; color: {DIM}; padding-left: 74px; line-height: 70px; }}
.ckr b {{ font: 700 24px Mono; color: {LIME}; margin-right: 18px; letter-spacing: 1px; }}
.ckr i {{ position: absolute; left: 0; top: 13px; width: 44px; height: 44px; border-radius: 10px; border: 3px solid rgba(243,241,234,.7); display: block; }}
.ckr u {{ position: absolute; left: 13px; top: 4px; width: 11px; height: 22px; border: solid {BG}; border-width: 0 6px 6px 0; opacity: 0; display: block; transform: rotate(45deg); }}
#ckr0 {{ top: 96px; }} #ckr1 {{ top: 170px; }} #ckr2 {{ top: 244px; }} #ckr3 {{ top: 318px; }}
#grain {{ position: absolute; inset: -100px; background-image: url("data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' width='300' height='300'><filter id='n'><feTurbulence type='fractalNoise' baseFrequency='.85' numOctaves='2' stitchTiles='stitch'/></filter><rect width='300' height='300' filter='url(%23n)'/></svg>");
  opacity: .16; mix-blend-mode: overlay; pointer-events: none; z-index: 30; }}
#gl3d {{ position: absolute; left: 0; top: 0; width: 1080px; height: 1920px; z-index: 14; pointer-events: none; transform-origin: 50% 50%; }}
"""

BGH = ('<div id="bgall"><i id="band"></i><i id="haze"></i><i id="limeg"></i><i id="shade"></i></div>')

T3 = {"S2": S2, "S3": S3, "S4": S4, "S5": S5, "S6": S6, "S7": S7, "S8": S8, "DUR": DUR, "tlp": tlp,
      "t_gaps": t_gaps, "t_br0": t_br0, "t_um0": t_um0, "t_pa0": t_pa0, "t_cut0": t_cut0, "t_take": t_take,
      "t_d1": t_d1, "t_d2": t_d2, "t_d3": t_d3, "t_touch": t_touch, "t_chop": t_chop, "t_forget": t_forget,
      "t_first1": t_first1, "t_start": t_start, "t_cuts": t_cuts, "X0": X0, "SP": SP, "GW": GW, "TY1": TY1, "TY2": TY2, "CH": CH}
T3 = {k: round(v, 3) for k, v in T3.items()}
T3["CWS"] = CWS
GLYPHS = (P / "plan/glyphs.json").read_text()

html = f"""<!doctype html>
<html lang="en" data-resolution="portrait">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=1080, height=1920" />
<title>Cut every breath 9x16</title>
<script src="assets/vendor/gsap.min.js"></script>
<script type="importmap">{{"imports": {{"three": "./assets/vendor/three/three.module.min.js", "three/addons/": "./assets/vendor/three/"}}}}</script>
<style>{CSS}</style>
</head>
<body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{DUR:.2f}" data-fps="30" data-width="1080" data-height="1920">
  {BGH}
  <div id="cam">{"".join(H)}</div>
  {"".join(caps)}
  <canvas id="gl3d" width="1080" height="1920"></canvas>
  {"".join(OVER)}
  <div id="grain"></div>
</div>
<script>
window.__timelines = window.__timelines || {{}};
const tl = gsap.timeline({{paused: true}});
{chr(10).join(TL)}
tl.set({{}}, {{}}, {DUR:.2f});
{chr(10).join(f'gsap.set("{s}", {{{k}: {json.dumps(v) if isinstance(v, str) else v}}});' for (s, k), (t, kind, v) in sorted(EARLY.items()) if kind == "from")}
window.__timelines["main"] = tl;
window.__T = {json.dumps(T3)};
window.__G = {GLYPHS};
</script>
<script type="module" src="build/three_layer.js"></script>
</body>
</html>
"""
(P / "index.html").write_text(html)
(P / "plan/sfx_events.json").write_text(json.dumps(sorted(SFX, key=lambda e: e["t"]), indent=0))
print(f"index.html: {len(TL)} entries, {len(SFX)} sfx, DUR {DUR}, scenes at {[round(x, 2) for x in (S2, S3, S4, S5, S6, S7, S8)]}, "
      f"{len(CAPT)} headline chunks, gaps at {GC}, track width {TRACK_W}")
