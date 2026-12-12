"""Writes the six Ely Tarot Christmas reels (30 s, 1080x1920) to build/out/ep1..ep6.html and copies one to index.html.
Captions and 3D cue times come from the voiceover's whisper word timings (plan/words_<ep>.json, build/voice.py);
the caption text is the script itself (build/scripts.py). The 3D layer is xmas6.js; it reads window.__CFG.
python3 build/make.py [ep1..ep6]   (default ep1)"""
import difflib, json, os, re, shutil, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from scripts import EPISODES, chunks

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
W, H, TOTAL = 1080, 1920, 30.0
VO_OFF = 0.25  # the voiceover starts this far into the timeline (build/mix_audio.py)
norm = lambda w: re.sub(r"[^a-z0-9]", "", w.lower())


def timing(ep):
    """-> list of (start, end, text, [word starts]) per chunk, in timeline seconds."""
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
        out.append((st[idx[0]] + VO_OFF, en[idx[-1]] + VO_OFF, txt, [st[i] + VO_OFF for i in idx]))
    return out


def find(tm, text):
    for c in tm:
        if c[2] == text:
            return c
    raise KeyError(text)


# ------------------------------------------------------------------ per-episode overlays and 3D cues
def spec(ep, tm):
    s = lambda txt: find(tm, txt)[0]
    end = s("Ely Tarot.")
    if ep == "ep1":
        pick = find(tm, "Pick one, two, or three.")[3]
        T = dict(p1=pick[1], p2=pick[2], p3=pick[4], g1=s("Gift one."), n1=s("The Sun."), g2=s("Gift two."), n2=s("The Empress."),
                 g3=s("Gift three."), n3=s("The Magician."), tell=s("Tell me which gift you opened."), end=end)
        hl = [(0, T["g1"] - 0.15, [("hh gold", "PICK A GIFT", 128), ("wh", "one of them is meant for you", 62)], 270),
              (T["n1"] + 0.15, T["g2"] - 0.25, [("hh gold", "THE SUN", 112), ("wh", "joy comes home", 60)], 270),
              (T["n2"] + 0.15, T["g3"] - 0.25, [("hh gold", "THE EMPRESS", 104), ("wh", "something is about to bloom", 60)], 270),
              (T["n3"] + 0.15, T["tell"] - 0.25, [("hh gold", "THE MAGICIAN", 100), ("wh", "a fresh start is in your hands", 60)], 270),
              (T["tell"] + 0.1, end - 0.15, [("hh gold", "WHICH GIFT", 96), ("hh gold", "DID YOU OPEN?", 96)], 270)]
        nums = [(191, 1.0), (540, 1.0), (889, 1.0)]
        extra = "".join(f'        <div class="num" id="num{i+1}" style="left:{x - 60}px; top:820px">{i+1}</div>\n' for i, (x, _) in enumerate(nums))
        anims = [f'tl.fromTo(".num", {{ opacity: 0, y: 20 }}, {{ opacity: 1, y: 0, duration: 0.4, stagger: 0.08, ease: E }}, 0.1);']
        for i, k in enumerate(["p1", "p2", "p3"]):
            anims.append(f'tl.fromTo("#num{i+1}", {{ scale: 1 }}, {{ scale: 1.35, duration: 0.14, yoyo: true, repeat: 1, ease: "power2.out", immediateRender: false }}, {T[k]:.2f});')
        anims.append(f'tl.to(".num", {{ opacity: 0, y: -10, duration: 0.25 }}, {T["g1"] - 0.35:.2f});')
        rowlab = [("1", 220), ("2", 540), ("3", 860)]
        extra += "".join(f'        <div class="rowlab" style="left:{x - 80}px; top:1000px">GIFT {n}</div>\n' for n, x in rowlab)
        anims.append(f'tl.fromTo(".rowlab", {{ opacity: 0, y: 14 }}, {{ opacity: 1, y: 0, duration: 0.3, stagger: 0.07, ease: E }}, {T["tell"] + 0.5:.2f});')
        anims.append(f'tl.to(".rowlab", {{ opacity: 0, duration: 0.2 }}, {end - 0.2:.2f});')
        music = ("music_musicbox_tree.mp3", 0.0, -12)
        sfx = [("sleigh", 0.05, -16)] + [("sparkle", T[k], -20) for k in ("p1", "p2", "p3")]
        for g, n in (("g1", "n1"), ("g2", "n2"), ("g3", "n3")):
            sfx += [("whoosh", T[g] + 0.3, -18), ("glimmer", T[g] + 0.45, -12), ("flip", T[n] + 0.05, -8), ("glimmer", T[n] + 0.2, -10)]
        sfx += [("whoosh", T["tell"] - 0.1, -16), ("singing_bowl", end, -12), ("bell_long", end + 0.2, -20)]
    elif ep == "ep2":
        T = dict(settle=s("Watch the snow settle."), lovers=s("The Lovers."), door=s("This Christmas, the door between you is open again."),
                 maybe=s("Maybe the message you're waiting for"), send=s("is the one you're meant to send."), end=end)
        hl = [(0, T["lovers"] - 0.3, [("hh gold", "THIS SNOW GLOBE", 92), ("hh gold", "FOUND YOU", 92)], 280),
              (T["lovers"] + 0.2, T["door"] - 0.2, [("hh gold", "THE LOVERS", 112), ("wh", "a bond that never broke", 60)], 270),
              (T["door"] + 0.05, T["maybe"] - 0.2, [("hh gold", "THE DOOR", 104), ("hh gold", "IS OPEN AGAIN", 92)], 280),
              (T["maybe"] + 0.05, end - 0.15, [("hh gold", "SEND", 112), ("hh gold", "THE MESSAGE", 100)], 280)]
        extra, anims = "", []
        music = ("music_musicbox_tree.mp3", 64.0, -12)
        sfx = [("glimmer", 0.1, -12), ("sparkle", T["settle"], -18), ("whoosh", T["lovers"] - 0.3, -16), ("flip", T["lovers"] + 0.05, -8),
               ("glimmer", T["lovers"] + 0.2, -9), ("sparkle", T["door"], -18), ("glimmer", T["send"] + 0.6, -9),
               ("singing_bowl", end, -12), ("bell_long", end + 0.2, -20)]
    elif ep == "ep3":
        T = dict(door24=s("Door twenty-four."), world=s("The World."), circle=s("A full circle."), counted=s("it all counted."),
                 over=s("You're not starting over."), end=end)
        hl = [(0, T["door24"] - 0.1, [("hh gold", "ONE DOOR", 120), ("hh gold", "LEFT", 120)], 280),
              (T["world"] + 0.2, T["over"] - 0.2, [("hh gold", "THE WORLD", 112), ("wh", "a full circle", 60)], 270),
              (T["over"] + 0.05, end - 0.15, [("hh gold", "STARTING", 104), ("hh gold", "COMPLETE", 104)], 280)]
        extra, anims = "", []
        music = ("music_mystical.mp3", 0.0, -12)
        sfx = [("sleigh", 0.05, -16), ("riserhit", T["door24"] - 1.2, -18), ("whoosh", T["door24"] + 0.35, -14), ("glimmer", T["door24"] + 0.5, -10),
               ("flip", T["world"] + 0.05, -8), ("glimmer", T["world"] + 0.2, -9), ("sparkle", T["circle"], -18),
               ("singing_bowl", T["counted"] + 0.3, -12), ("bell_long", end + 0.2, -20)]
    elif ep == "ep4":
        st = s("Strength.")
        T = dict(seal=st - 0.95, strength=st, braver=s("You were braver than anyone saw."), save=s("Save this for the night you need it."), end=end)
        hl = [(0, T["seal"] - 0.05, [("hh gold", "A LETTER", 120), ("hh gold", "FOR YOU", 120)], 280),
              (T["strength"] + 0.2, T["save"] - 0.2, [("hh gold", "STRENGTH", 116), ("wh", "the quiet kind", 60)], 270),
              (T["save"] + 0.05, end - 0.15, [("hh gold", "SAVE THIS", 108), ("wh", "for the night you need it", 60)], 270)]
        extra, anims = "", []
        music = ("music_spiritual.mp3", 0.0, -12)
        sfx = [("sparkle", 0.15, -18), ("flip", T["seal"], -6), ("glimmer", T["seal"] + 0.1, -12), ("whoosh", T["seal"] + 0.45, -18),
               ("flip", T["strength"] + 0.05, -8), ("glimmer", T["strength"] + 0.2, -9), ("singing_bowl", T["braver"], -13),
               ("sparkle", T["save"], -18), ("bell_long", end + 0.2, -20)]
    elif ep == "ep5":
        T = dict(ready=s("Ready?"), star=s("The Star."), sun=s("The Sun."), moon=s("The Moon."), wheel=s("The Wheel."),
                 comment=s("Comment the card you stopped on."), end=end)
        hl = [(0, T["star"] - 0.3, [("hh gold", "PAUSE", 128), ("hh gold", "ON A CARD", 104)], 280),
              (T["star"] + 0.15, T["sun"] - 0.25, [("hh gold", "THE STAR", 112), ("wh", "wishes come true", 60)], 270),
              (T["sun"] + 0.15, T["moon"] - 0.25, [("hh gold", "THE SUN", 112), ("wh", "pure joy", 60)], 270),
              (T["moon"] + 0.15, T["wheel"] - 0.25, [("hh gold", "THE MOON", 112), ("wh", "listen to your dreams", 60)], 270),
              (T["wheel"] + 0.15, T["comment"] - 0.25, [("hh gold", "THE WHEEL", 112), ("wh", "a lucky turn", 60)], 270),
              (T["comment"] + 0.1, end - 0.15, [("hh gold", "WHICH ONE", 100), ("hh gold", "DID YOU GET?", 100)], 270)]
        labs = [("STAR", 137), ("SUN", 406), ("MOON", 674), ("WHEEL", 943)]
        extra = "".join(f'        <div class="rowlab" style="left:{x - 80}px; top:948px">{n}</div>\n' for n, x in labs)
        anims = [f'tl.fromTo(".rowlab", {{ opacity: 0, y: 14 }}, {{ opacity: 1, y: 0, duration: 0.3, stagger: 0.07, ease: E }}, {T["comment"] + 0.45:.2f});',
                 f'tl.to(".rowlab", {{ opacity: 0, duration: 0.2 }}, {end - 0.2:.2f});']
        music = ("music_musicbox_tree.mp3", 128.0, -12)
        sfx = [("shuffle", 0.05, -16), ("shuffle", T["ready"], -13)]
        for k in ("star", "sun", "moon", "wheel"):
            sfx += [("flip", T[k] - 0.2, -8), ("glimmer", T[k] + 0.25, -10)]
        sfx += [("sparkle", T["comment"], -16), ("singing_bowl", end, -12), ("bell_long", end + 0.2, -20)]
    elif ep == "ep6":
        T = dict(lightMe=s("Light it with me."), star=s("The Star."), still=s("They're still part of your Christmas."),
                 share=s("Share this with someone who's missing someone."), end=end)
        hl = [(0, T["lightMe"] - 0.1, [("hh gold", "FOR THE", 100), ("hh gold", "EMPTY CHAIR", 100)], 280),
              (T["lightMe"] + 0.05, T["star"] - 0.2, [("wh", "light it with me", 76)], 330),
              (T["star"] + 1.0, T["share"] - 0.2, [("hh gold", "THE STAR", 112), ("wh", "love changes form", 60)], 240),
              (T["share"] + 0.05, end - 0.15, [("hh gold", "SHARE", 104), ("hh gold", "THE LIGHT", 96)], 240)]
        extra, anims = "", []
        music = ("music_hope_piano.mp3", 0.0, -12)
        sfx = [("whoosh", T["lightMe"] + 0.45, -24), ("sparkle", T["lightMe"] + 0.55, -16), ("singing_bowl", T["star"], -12),
               ("glimmer", T["star"] + 0.3, -10), ("sparkle", T["still"], -18), ("bell_long", end + 0.2, -22)]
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
.cap span { display: inline-block; padding: 12px 28px 10px; font-size: 44px; line-height: 1.36; border-radius: 22px; background: rgba(12,4,30,.76); border: 1px solid rgba(245,195,90,.25);
  font-family: "Inter"; font-weight: 600; color: #fff; box-shadow: 0 10px 30px rgba(0,0,0,.3); }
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
      });
      document.querySelectorAll(".hl[data-t]").forEach((h) => {
        const [a, b] = h.dataset.t.split(",").map(Number);
        const kids = h.querySelectorAll(".line");
        tl.fromTo(kids[0], { opacity: 0, scale: a < 0.05 ? 1.0 : 0.8, filter: a < 0.05 ? "blur(0px)" : "blur(8px)" }, { opacity: 1, scale: 1, filter: "blur(0px)", duration: 0.4, ease: "back.out(1.6)" }, a);
        if (kids[1]) tl.fromTo(kids[1], { opacity: 0, y: 18 }, { opacity: 1, y: 0, duration: 0.32, ease: E }, a + 0.18);
        tl.to(h, { opacity: 0, y: -16, duration: 0.2, ease: "power2.in" }, b);
      });
"""


def build(ep):
    tm = timing(ep)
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
    for (a, b, txt, _) in tm:
        if a >= end - 0.05:
            break  # the end card carries the tagline
        out.append(f'        <div class="cap" data-t="{a:.2f},{b:.2f}"><span>{txt}</span></div>')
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
    cfg = dict(W=W, H=H, ep=ep, T={k: round(v, 3) for k, v in T.items()}, cool=0.8 if ep == "ep6" else 0)
    html = f"""<!doctype html>
<html lang="en" data-resolution="portrait">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width={W}, height={H}" />
    <title>Ely Tarot Christmas {ep}: {EPISODES[ep]["title"]}</title>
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
    <script type="module" src="xmas6.js"></script>
    <script>{''.join(x + chr(10) for x in js)}    </script>
  </body>
</html>
"""
    audio = dict(music=music, sfx=sfx, total=TOTAL, vo_off=VO_OFF)
    return html, audio


if __name__ == "__main__":
    pick = sys.argv[1] if len(sys.argv) > 1 else "ep1"
    os.makedirs(os.path.join(ROOT, "build/out"), exist_ok=True)
    for ep in EPISODES:
        html, audio = build(ep)
        open(os.path.join(ROOT, "build/out", f"{ep}.html"), "w").write(html)
        json.dump(audio, open(os.path.join(ROOT, "build/out", f"{ep}.audio.json"), "w"), indent=1)
    shutil.copyfile(os.path.join(ROOT, "build/out", f"{pick}.html"), os.path.join(ROOT, "index.html"))
    print("wrote 6 compositions; index.html =", pick)
