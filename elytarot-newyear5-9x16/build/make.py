"""Writes the five Ely Tarot Christmas + New Year reels (30 s, 1080x1920) to build/out/ny1..ny5.html and copies one to index.html.
Captions and 3D cue times come from the voiceover's whisper word timings (plan/words_<ep>.json, build/voice.py);
the caption text is the script itself (build/scripts.py). The 3D layer is ny5.js; it reads window.__CFG.
python3 build/make.py [ny1..ny5]   (default ny1)"""
import difflib, json, os, re, shutil, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from scripts import EPISODES, chunks

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
W, H, TOTAL = 1080, 1920, 30.0
norm = lambda w: re.sub(r"[^a-z0-9]", "", w.lower())


# Extra silence inserted before a chunk (seconds; "lead" = before the first word). Gives the reveals room to breathe and
# fills 30 s for the shorter takes; build/mix_audio.py cuts the voiceover at the same points.
STRETCH = {
    "ny1": dict(lead=0.25),
    "ny2": {"lead": 0.6, "Three.": 0.5, "Two.": 0.35, "One.": 0.35, "The Fool.": 0.8, "2027 is your blank page.": 0.5,
            "Save this for midnight.": 0.4, "Ely Tarot.": 0.6},
    "ny3": {"lead": 1.2, "It's yours.": 0.4, "Temperance.": 1.4, "Peace is coming back to your home.": 0.6, "The arguments soften.": 0.5,
            "This Christmas,": 0.6, "you get to just breathe.": 0.8, "Send this to someone who needs calm.": 0.8, "Ely Tarot.": 0.8},
    "ny4": {"lead": 0.25, "The Emperor.": 0.25, "Justice.": 0.25, "Judgement.": 0.25},
    "ny5": {"lead": 0.8, "Put it in the lantern.": 0.6, "Now let it rise.": 1.0, "The Hermit.": 1.5, "You don't need permission to start again.": 0.4,
            "Your own light": 0.4, "will guide you into 2027.": 0.2, "Comment one word you're releasing.": 0.6, "Ely Tarot.": 0.8},
}


def vo_timing(ep):
    """-> list of (start, end, text, [word starts]) per chunk, in voiceover-file seconds."""
    words = json.load(open(os.path.join(ROOT, f"plan/words_{ep}.json")))
    wt = [norm(w[0]) for w in words]
    ch = chunks(ep)
    toks, owner = [], []
    for ci, (_, txt) in enumerate(ch):
        for w in txt.split():
            toks.append(norm(w)); owner.append(ci)
    m = {}
    for a, b, n in difflib.SequenceMatcher(None, toks, wt, autojunk=False).get_matching_blocks():
        for k in range(n):
            m[a + k] = b + k
    # unmatched script tokens: interpolate between matched neighbours
    st, en = [None] * len(toks), [None] * len(toks)
    for i in range(len(toks)):
        if i in m:
            st[i], en[i] = words[m[i]][1], words[m[i]][2]
    for i in range(len(toks)):
        if st[i] is None:
            prev = next((j for j in range(i - 1, -1, -1) if st[j] is not None), None)
            nxt = next((j for j in range(i + 1, len(toks)) if st[j] is not None), None)
            a = en[prev] if prev is not None else 0.0
            b = st[nxt] if nxt is not None else a + 0.4
            st[i] = en[i] = a + (b - a) * 0.5
    out = []
    for ci, (_, txt) in enumerate(ch):
        idx = [i for i in range(len(toks)) if owner[i] == ci]
        out.append((st[idx[0]], en[idx[-1]], txt, [st[i] for i in idx]))
    return out


def timing(ep):
    """Chunks in timeline seconds after the stretch, and the voiceover cut points [(vo_time, extra_silence)]."""
    vt, sp = vo_timing(ep), STRETCH.get(ep, {})
    shift, out, cuts = sp.get("lead", 0.0), [], []
    for i, (a, b, txt, ws) in enumerate(vt):
        e = sp.get(txt, 0.0) if i else 0.0
        if e:
            cuts.append(((vt[i - 1][1] + a) / 2, e)); shift += e
        out.append((a + shift, b + shift, txt, [w + shift for w in ws]))
    return out, cuts


def find(tm, text):
    for c in tm:
        if c[2] == text:
            return c
    raise KeyError(text)


# ------------------------------------------------------------------ per-episode overlays and 3D cues
def pick_row(T, keys, top, labels):
    xs = [220, 540, 860]
    extra = "".join(f'        <div class="rowlab" style="left:{x - 80}px; top:{top}px">{n}</div>\n' for n, x in zip(labels, xs))
    anims = [f'tl.fromTo(".rowlab", {{ opacity: 0, y: 14 }}, {{ opacity: 1, y: 0, duration: 0.3, stagger: 0.07, ease: E }}, {T[keys[0]] + 0.5:.2f});',
             f'tl.to(".rowlab", {{ opacity: 0, duration: 0.2 }}, {T[keys[1]] - 0.2:.2f});']
    return extra, anims


def spec(ep, tm):
    s = lambda txt: find(tm, txt)[0]
    end = s("Ely Tarot.")
    G = lambda a, b: [("hh gold", a, 112 if len(a) < 11 else 92), ("wh", b, 60)]
    if ep == "ny1":
        pick = find(tm, "Pick one, two, or three.")[3]
        T = dict(p1=pick[1], p2=pick[2], p3=pick[4], o1=s("Ornament one."), n1=s("The High Priestess."), o2=s("Ornament two."),
                 n2=s("The Chariot."), o3=s("Ornament three."), n3=s("The Hierophant."), tell=s("Which one did you pick?"), end=end)
        hl = [(0, T["o1"] - 0.15, [("hh gold", "PICK AN", 112), ("hh gold", "ORNAMENT", 112)], 270),
              (T["n1"] + 0.15, T["o2"] - 0.25, [("hh gold", "THE HIGH", 100), ("hh gold", "PRIESTESS", 100), ("wh", "trust that feeling", 58)], 262),
              (T["n2"] + 0.15, T["o3"] - 0.25, G("THE CHARIOT", "2027 moves fast"), 270),
              (T["n3"] + 0.15, T["tell"] - 0.25, [("hh gold", "THE", 100), ("hh gold", "HIEROPHANT", 100), ("wh", "say yes to the open door", 58)], 262),
              (T["tell"] + 0.1, end - 0.15, [("hh gold", "WHICH ONE", 100), ("hh gold", "DID YOU PICK?", 100)], 270)]
        extra, anims = pick_row(T, ("tell", "end"), 1000, ["1", "2", "3"])
        music = ("music_musicbox_tree.mp3", 96.0, -12)
        sfx = [("fairy", 0.0, -22)] + [("sparkle", T[k], -18) for k in ("p1", "p2", "p3")]
        for o, n in (("o1", "n1"), ("o2", "n2"), ("o3", "n3")):
            sfx += [("glimmer", T[o] + 0.1, -12), ("fw_cluster", T[o] + 0.5, -14), ("flip", T[n] + 0.05, -8), ("chime", T[n] + 0.15, -10)]
        sfx += [("whoosh", T["tell"] - 0.1, -16), ("singing_bowl", end, -12), ("bell_long", end + 0.2, -20)]
    elif ep == "ny2":
        T = dict(twelve=s("Twelve cards."), c3=s("Three."), c2=s("Two."), c1=s("One."), fool=s("The Fool."), begin=s("A brand new beginning."),
                 jump=s("Jump,"), page=s("2027 is your blank page."), save=s("Save this for midnight."), end=end)
        hl = [(0, T["c3"] - 0.15, [("hh gold", "IT'S ALMOST", 104), ("hh gold", "MIDNIGHT", 120)], 270),
              (T["fool"] + 0.6, T["page"] - 0.2, G("THE FOOL", "a brand new beginning"), 270),
              (T["page"] + 0.05, T["save"] - 0.2, [("hh gold yr", "2027", 210), ("wh", "your blank page", 62)], 250),
              (T["save"] + 0.05, end - 0.15, [("hh gold", "SAVE THIS", 108), ("wh", "for midnight", 62)], 270)]
        extra = "".join(f'        <div class="cnt" id="cnt{n}">{n}</div>\n' for n in (3, 2, 1))
        anims = []
        for n, k in ((3, "c3"), (2, "c2"), (1, "c1")):
            anims.append(f'tl.fromTo("#cnt{n}", {{ opacity: 0, scale: 1.8 }}, {{ opacity: 1, scale: 1, duration: 0.3, ease: "power3.out" }}, {T[k] - 0.05:.2f});')
            anims.append(f'tl.to("#cnt{n}", {{ opacity: 0, scale: 0.7, duration: 0.25, ease: "power2.in" }}, {T[k] + 0.55:.2f});')
        music = ("music_mystical.mp3", 20.0, -13)
        sfx = [("clock_tick", 0.1, -10), ("clock_tick", 6.4, -12), ("riserhit", T["c1"] - 0.3, -16)]
        sfx += [("bell_long", T[k] - 0.02, -14) for k in ("c3", "c2", "c1")]
        sfx += [("fw_one", T["fool"] - 0.1, -6), ("fw_show", T["fool"] + 0.4, -14), ("flip", T["fool"] + 0.35, -8), ("chime", T["fool"] + 0.5, -10),
                ("sparkle", T["page"], -16), ("fw_one", T["page"] + 0.1, -14), ("singing_bowl", end, -12), ("bell_long", end + 0.2, -20)]
    elif ep == "ny3":
        T = dict(yours=s("It's yours."), temp=s("Temperance."), peace=s("Peace is coming back to your home."), soften=s("The arguments soften."),
                 xmas=s("This Christmas,"), breathe=s("you get to just breathe."), send=s("Send this to someone who needs calm."), end=end)
        hl = [(0, T["temp"] - 0.3, [("hh gold", "ONE GIFT", 120), ("hh gold", "UNOPENED", 112)], 270),
              (T["temp"] + 0.3, T["breathe"] - 0.2, G("TEMPERANCE", "peace comes home"), 270),
              (T["breathe"] + 0.1, T["send"] - 0.2, [("hh gold", "JUST", 120), ("hh gold", "BREATHE", 120)], 270),
              (T["send"] + 0.05, end - 0.15, [("hh gold", "SEND THIS", 108), ("wh", "to someone who needs calm", 58)], 270)]
        extra, anims = "", []
        music = ("music_musicbox_tree.mp3", 32.0, -12)
        sfx = [("fairy", 0.0, -20), ("sparkle", T["yours"], -16), ("whoosh", T["temp"] - 0.5, -16), ("flip", T["temp"] + 0.05, -8),
               ("chime", T["temp"] + 0.2, -10), ("singing_bowl", T["breathe"] + 0.2, -12), ("glimmer", T["send"], -12), ("bell_long", end + 0.2, -20)]
    elif ep == "ny4":
        pick = find(tm, "Pick one, two, or three.")[3]
        T = dict(p1=pick[1], p2=pick[2], p3=pick[4], f1=s("Firework one."), n1=s("The Emperor."), f2=s("Firework two."), n2=s("Justice."),
                 f3=s("Firework three."), n3=s("Judgement."), comment=s("Comment your number."), end=end)
        hl = [(0, T["f1"] - 0.15, [("hh gold", "3 FIREWORKS", 112), ("wh", "three messages for 2027", 60)], 270),
              (T["n1"] + 0.15, T["f2"] - 0.25, G("THE EMPEROR", "respect is coming"), 270),
              (T["n2"] + 0.15, T["f3"] - 0.25, G("JUSTICE", "balance returns"), 270),
              (T["n3"] + 0.15, T["comment"] - 0.25, G("JUDGEMENT", "answer the call"), 270),
              (T["comment"] + 0.1, end - 0.15, [("hh gold", "COMMENT", 112), ("hh gold", "YOUR NUMBER", 100)], 270)]
        extra, anims = pick_row(T, ("comment", "end"), 1000, ["1", "2", "3"])
        music = ("music_spiritual.mp3", 40.0, -12)
        sfx = [("fw_show", 0.0, -20)] + [("sparkle", T[k], -18) for k in ("p1", "p2", "p3")]
        for f, n in (("f1", "n1"), ("f2", "n2"), ("f3", "n3")):
            sfx += [("whoosh", T[f] - 0.1, -14), ("fw_one", T[f] + 0.75, -6), ("fw_cluster", T[f] + 1.0, -12), ("chime", T[n] + 0.1, -10)]
        sfx += [("fw_show", T["comment"], -18), ("singing_bowl", end, -12), ("bell_long", end + 0.2, -20)]
    elif ep == "ny5":
        T = dict(put=s("Put it in the lantern."), rise=s("Now let it rise."), hermit=s("The Hermit."), perm=s("You don't need permission to start again."),
                 light=s("Your own light"), guide=s("will guide you into 2027."), comment=s("Comment one word you're releasing."), end=end)
        hl = [(0, T["rise"] - 0.2, [("hh gold", "LET IT GO", 120), ("wh", "before the year ends", 62)], 270),
              (T["rise"] + 0.05, T["hermit"] - 0.2, [("hh gold", "LET IT", 120), ("hh gold", "RISE", 140)], 270),
              (T["hermit"] + 0.6, T["comment"] - 0.2, G("THE HERMIT", "your own light leads"), 270),
              (T["comment"] + 0.05, end - 0.15, [("hh gold", "COMMENT", 112), ("wh", "one word you're releasing", 60)], 270)]
        extra, anims = "", []
        music = ("music_hope_piano.mp3", 40.0, -12)
        sfx = [("fairy", 0.0, -22), ("whoosh", T["put"] + 0.4, -18), ("glimmer", T["put"] + 1.0, -12), ("riserhit", T["rise"] + 0.1, -18),
               ("singing_bowl", T["hermit"] - 0.6, -12), ("chime", T["hermit"] + 0.1, -10), ("sparkle", T["guide"], -16), ("bell_long", end + 0.2, -20)]
    return T, hl, extra, anims, music, sfx


CSS = """
@font-face { font-family: "Cinzel"; font-weight: 400 900; src: url("assets/fonts/Cinzel.ttf"); }
@font-face { font-family: "Inter"; font-weight: 100 900; src: url("assets/fonts/Inter.ttf"); }
@font-face { font-family: "Playfair"; font-style: italic; font-weight: 400 900; src: url("assets/fonts/PlayfairItalic.ttf"); }
/* Ely Tarot: site theme #13072E, logo gold -> rose -> violet (brands/elytarot/brand.md); Cinzel titles, Playfair italic, Inter */
:root { --night: #13072e; --gold: #f5c35a; --rose: #f06bb4; --violet: #a678f0; --cream: #fff4e6; }
* { margin: 0; padding: 0; box-sizing: border-box; }
html, body { width: 1080px; height: 1920px; overflow: hidden; background: #05030c; }
#root { position: relative; width: 100%; height: 100%; overflow: hidden; font-family: "Inter"; color: var(--cream); background: #05030c; }
.full { position: absolute; inset: 0; }
.abs { position: absolute; }
#gl { position: absolute; inset: 0; width: 1080px; height: 1920px; display: block; }
#topshade { background: linear-gradient(180deg, rgba(8,2,22,.55) 0%, rgba(8,2,22,.15) 20%, rgba(8,2,22,0) 30%, rgba(8,2,22,0) 64%, rgba(8,2,22,.35) 80%, rgba(8,2,22,.6) 100%); }
#grain { opacity: .05; mix-blend-mode: overlay; }
#vignette { background: radial-gradient(115% 75% at 50% 46%, rgba(0,0,0,0) 55%, rgba(4,1,12,.6) 100%); }
.line { display: block; }
.hl { position: absolute; left: 50px; width: 980px; text-align: center; }
.hh { font-family: "Cinzel"; font-weight: 800; line-height: 1.06; letter-spacing: .02em; }
.gold { background: linear-gradient(180deg, #fff6d6 0%, #ffd77a 45%, #f0a83a 100%); -webkit-background-clip: text; background-clip: text; color: transparent;
  filter: drop-shadow(0 3px 2px rgba(10,3,30,.9)) drop-shadow(0 0 12px rgba(8,2,24,.8)) drop-shadow(0 0 22px rgba(245,170,60,.45)); }
.wh { font-family: "Playfair"; font-style: italic; font-weight: 600; line-height: 1.2; margin-top: .15em; color: #fff8ec; text-shadow: 0 4px 22px rgba(6,2,20,.9), 0 0 2px rgba(6,2,20,.9); }
.cz { font-family: "Cinzel"; font-weight: 700; letter-spacing: .1em; color: var(--gold); text-shadow: 0 3px 16px rgba(6,2,20,.9); }
.num { position: absolute; width: 120px; text-align: center; font: 800 112px/1 "Cinzel"; color: #ffe2a0; text-shadow: 0 0 30px rgba(245,170,60,.85), 0 4px 10px rgba(8,2,24,.9); opacity: 0; }
.rowlab { position: absolute; width: 160px; text-align: center; font: 700 30px/1 "Inter"; letter-spacing: .08em; color: var(--gold); opacity: 0; }
.rowlab { padding: 10px 0 8px; border-radius: 999px; background: rgba(12,4,30,.78); border: 1.5px solid rgba(245,195,90,.6); }
.cap { position: absolute; left: 60px; width: 960px; top: 1330px; text-align: center; opacity: 0; }
.cap .pill { display: inline-block; padding: 12px 28px 10px; font-size: 44px; line-height: 1.36; border-radius: 22px; background: rgba(12,4,30,.76); border: 1px solid rgba(245,195,90,.25);
  font-family: "Inter"; font-weight: 600; color: #fff; box-shadow: 0 10px 30px rgba(0,0,0,.3); }
.cap .w { display: inline-block; color: #fff; }
.cnt { position: absolute; left: 340px; top: 700px; width: 400px; text-align: center; font: 900 420px/1 "Cinzel"; color: #ffe6a8; opacity: 0;
  text-shadow: 0 0 40px rgba(245,170,60,.95), 0 0 120px rgba(245,120,40,.6), 0 8px 18px rgba(8,2,24,.9); }
.yr { letter-spacing: .04em; }
.disc { display: flex; align-items: center; justify-content: center; border-radius: 50%;
  background: radial-gradient(circle, #fffaf0 0%, #fff1dc 62%, #f6dcae 100%); box-shadow: 0 0 0 4px rgba(245,195,90,.75), 0 0 60px rgba(245,195,90,.6); }
#logoWrap { left: 460px; top: 262px; width: 160px; height: 160px; opacity: 0; } #logo { width: 138px; height: 138px; }
#eName { top: 440px; font-size: 64px; }
#eLine { top: 530px; }
#btn { position: absolute; left: 190px; top: 1318px; width: 700px; height: 118px; display: flex; align-items: center; justify-content: center; border-radius: 999px;
  background: linear-gradient(135deg, #ffe39a 0%, #f5c35a 40%, #e08a2a 100%); color: var(--night); font: 800 58px/1 "Inter";
  box-shadow: 0 0 0 4px rgba(255,240,200,.25), 0 24px 60px rgba(245,170,60,.45), inset 0 3px 0 rgba(255,255,255,.6); opacity: 0; }
#bio { position: absolute; left: 60px; width: 960px; top: 1462px; text-align: center; font: 700 40px/1 "Inter"; color: #fff; opacity: 0; }
#bio svg { width: .8em; height: .8em; vertical-align: -.1em; margin-left: .25em; }
"""

JS_HEAD = """
      const tl = gsap.timeline({ paused: true });
      const E = "power3.out";
      const capEls = Array.from(document.querySelectorAll(".cap"));
      capEls.forEach((c, i) => {
        const [a, b] = c.dataset.t.split(",").map(Number);
        const next = capEls[i + 1] ? Number(capEls[i + 1].dataset.t.split(",")[0]) : 999;
        tl.fromTo(c, { opacity: 0, y: 16 }, { opacity: 1, y: 0, duration: 0.16, ease: E }, Math.max(0, a - 0.05));
        tl.to(c, { opacity: 0, duration: 0.12, ease: "power1.in" }, Math.min(b + 0.25, next - 0.14));
        // karaoke: the word being spoken turns gold
        const ws = Array.from(c.querySelectorAll(".w"));
        ws.forEach((w, j) => {
          const t0 = Number(w.dataset.w);
          tl.fromTo(w, { color: "#ffffff" }, { color: "#ffd36e", duration: 0.08, ease: "none", immediateRender: false }, t0);
          if (ws[j + 1]) tl.to(w, { color: "#ffffff", duration: 0.12, ease: "none" }, Number(ws[j + 1].dataset.w));
        });
      });
      document.querySelectorAll(".hl[data-t]").forEach((h) => {
        const [a, b] = h.dataset.t.split(",").map(Number);
        const kids = h.querySelectorAll(".line");
        tl.fromTo(kids[0], { opacity: 0, scale: a < 0.05 ? 1.0 : 0.8, filter: a < 0.05 ? "blur(0px)" : "blur(8px)" }, { opacity: 1, scale: 1, filter: "blur(0px)", duration: 0.4, ease: "back.out(1.6)" }, a);
        Array.from(kids).slice(1).forEach((k, j) => tl.fromTo(k, { opacity: 0, y: 18 }, { opacity: 1, y: 0, duration: 0.32, ease: E }, a + 0.14 + j * 0.12));
        tl.to(h, { opacity: 0, y: -16, duration: 0.2, ease: "power2.in" }, b);
      });
"""


def build(ep):
    tm, cuts = timing(ep)
    T, hl, extra, anims, music, sfx = spec(ep, tm)
    end = T["end"]
    out = []
    out.append(f'      <div id="world" class="clip full" data-start="0" data-duration="{TOTAL}" data-track-index="1" data-layout-ignore>\n        <canvas id="gl" width="{W}" height="{H}"></canvas>\n      </div>')
    out.append(f'      <div id="topshade" class="clip full" data-start="0" data-duration="{TOTAL}" data-track-index="2" data-layout-ignore></div>')
    out.append(f'      <div id="heads" class="clip full" data-start="0" data-duration="{TOTAL}" data-track-index="3">')
    for i, (a, b, lines, top) in enumerate(hl):
        out.append(f'        <div id="h{i+1}" class="hl" data-t="{a:.2f},{b:.2f}" style="top:{top}px">')
        for cls, txt, size in lines:
            out.append(f'          <span class="line {cls}" style="font-size:{size}px">{txt}</span>')
        out.append("        </div>")
    out.append(extra.rstrip("\n")) if extra else None
    out.append("      </div>")
    out.append(f'      <div id="s_end" class="clip full" data-start="{end:.2f}" data-duration="{TOTAL - end:.2f}" data-track-index="4">')
    out.append('        <div id="logoWrap" class="abs disc"><img id="logo" src="assets/img/logo.png" alt="Ely Tarot logo" /></div>')
    out.append('        <div id="eName" class="hl cz">ELY TAROT</div>')
    out.append('        <div id="eLine" class="hl"><span class="line hh gold" style="font-size:80px">WHEN YOU NEED</span><span class="line hh gold" style="font-size:80px">DIVINE GUIDANCE</span></div>')
    out.append('        <div id="btn">elytarot.com</div>')
    out.append('        <div id="bio">Link in bio<svg viewBox="0 0 40 40"><path d="M20 6v26M8 21l12 12 12-12" stroke="#f5c35a" stroke-width="5" fill="none" stroke-linecap="round" stroke-linejoin="round"/></svg></div>')
    out.append("      </div>")
    out.append(f'      <div id="caps" class="clip full" data-start="0" data-duration="{TOTAL}" data-track-index="5">')
    for (a, b, txt, wst) in tm:
        if a >= end - 0.05:
            break  # the end card carries the tagline
        ws = " ".join(f'<span class="w" data-w="{w:.2f}">{t}</span>' for t, w in zip(txt.split(), wst))
        out.append(f'        <div class="cap" data-t="{a:.2f},{b:.2f}"><span class="pill">{ws}</span></div>')
    out.append("      </div>")
    out.append(f'      <svg id="grain" class="clip full" data-start="0" data-duration="{TOTAL}" data-track-index="6" viewBox="0 0 {W} {H}" data-layout-ignore>\n'
               f'        <filter id="nz"><feTurbulence type="fractalNoise" baseFrequency=".9" numOctaves="2" seed="17" stitchTiles="stitch"/><feColorMatrix type="saturate" values="0"/></filter>\n'
               f'        <rect width="{W}" height="{H}" filter="url(#nz)"/>\n      </svg>')
    out.append(f'      <div id="vignette" class="clip full" data-start="0" data-duration="{TOTAL}" data-track-index="7" data-layout-ignore></div>')
    out.append(f'      <audio id="mix" src="assets/audio/mix_{ep}.wav" data-start="0" data-duration="{TOTAL}" data-track-index="8" data-volume="1"></audio>')
    js = [JS_HEAD] + ["      " + a for a in anims]
    el = end + 0.75
    js.append(f"""      tl.fromTo("#logoWrap", {{ opacity: 0, scale: 0.4, rotation: -30 }}, {{ opacity: 1, scale: 1, rotation: 0, duration: 0.6, ease: "back.out(1.7)" }}, {end + 0.05:.2f});
      tl.fromTo("#logoWrap", {{ boxShadow: "0 0 0 4px rgba(245,195,90,.7), 0 0 30px rgba(245,195,90,.35)" }}, {{ boxShadow: "0 0 0 4px rgba(245,195,90,.9), 0 0 70px rgba(245,195,90,.8)", duration: 0.9, ease: "sine.inOut", repeat: {int((TOTAL - end - 0.7) / 0.9) - 1}, yoyo: true, immediateRender: false }}, {end + 0.7:.2f});
      tl.fromTo("#eName", {{ opacity: 0, y: 20 }}, {{ opacity: 1, y: 0, duration: 0.3, ease: E }}, {end + 0.25:.2f});
      tl.fromTo("#eLine", {{ opacity: 0, scale: 0.8, filter: "blur(8px)" }}, {{ opacity: 1, scale: 1, filter: "blur(0px)", duration: 0.45, ease: "back.out(1.6)" }}, {el:.2f});
      tl.fromTo("#btn", {{ opacity: 0, scale: 0.6 }}, {{ opacity: 1, scale: 1, duration: 0.45, ease: "back.out(2)" }}, {el + 0.9:.2f});
      tl.fromTo("#btn", {{ scale: 1 }}, {{ scale: 1.06, duration: 0.45, ease: "sine.inOut", repeat: {int((TOTAL - el - 1.6) / 0.45) - 1}, yoyo: true, immediateRender: false }}, {el + 1.4:.2f});
      tl.fromTo("#bio", {{ opacity: 0, y: 14 }}, {{ opacity: 1, y: 0, duration: 0.35, ease: E }}, {el + 1.6:.2f});
      tl.fromTo("#bio svg", {{ y: 0 }}, {{ y: 9, duration: 0.4, ease: "sine.inOut", repeat: 5, yoyo: true }}, {el + 2.0:.2f});
      window.__timelines = window.__timelines || {{}};
      window.__timelines["main"] = tl;
      tl.seek(0);""")
    cfg = dict(W=W, H=H, ep=ep, T={k: round(v, 3) for k, v in T.items()}, cool={"ny2": 0.7, "ny4": 0.9, "ny5": 0.8}.get(ep, 0))
    html = f"""<!doctype html>
<html lang="en" data-resolution="portrait">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width={W}, height={H}" />
    <title>Ely Tarot New Year {ep}: {EPISODES[ep]["title"]}</title>
    <!-- generated by build/make.py ({ep}); edit the spec there, not this file -->
    <script src="assets/vendor/gsap.min.js"></script>
    <script type="importmap">
      {{ "imports": {{ "three": "./assets/vendor/three/build/three.module.js", "three/addons/": "./assets/vendor/three/examples/jsm/" }} }}
    </script>
    <style>{CSS}    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{TOTAL}" data-width="{W}" data-height="{H}">
{chr(10).join(o for o in out if o)}
    </div>
    <script>window.__CFG = {json.dumps(cfg, separators=(",", ":"))};</script>
    <script type="module" src="ny5.js"></script>
    <script>{''.join(x + chr(10) for x in js)}    </script>
  </body>
</html>
"""
    audio = dict(music=music, sfx=sfx, total=TOTAL, lead=STRETCH.get(ep, {}).get("lead", 0.0), cuts=cuts)
    return html, audio


if __name__ == "__main__":
    pick = sys.argv[1] if len(sys.argv) > 1 else "ny1"
    os.makedirs(os.path.join(ROOT, "build/out"), exist_ok=True)
    for ep in EPISODES:
        html, audio = build(ep)
        open(os.path.join(ROOT, "build/out", f"{ep}.html"), "w").write(html)
        json.dump(audio, open(os.path.join(ROOT, "build/out", f"{ep}.audio.json"), "w"), indent=1)
    shutil.copyfile(os.path.join(ROOT, "build/out", f"{pick}.html"), os.path.join(ROOT, "index.html"))
    print("wrote", len(EPISODES), "compositions; index.html =", pick)
