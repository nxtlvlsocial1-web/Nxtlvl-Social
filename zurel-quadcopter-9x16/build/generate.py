"""ZUREL "How a quadcopter flies" reel: writes index.html and assets/js/quad.js. 1080x1920, 30 fps, about 54 s.

The 3D film (build/js/*.js joined into assets/js/quad.js, Three.js, drawn on hf-seek) plays full frame. This file adds
the HTML layer in ZUREL's brand (brands/zurel/brand.md), a blend of the two client references: the mono breadcrumb, the
hook title on frame 0, numbered chapter headers (numeral, Barlow Condensed title with the key word in blue, subtitle, one
KaTeX formula), bold uppercase captions a few words at a time with key words in blue, small mono data panels, labels
pinned to 3D points (written by the 3D module), and the end card (logo, tagline, follow line). No keyword CTA: there is
nothing to send.

python3 build/generate.py      (from the project root; build/timing.py writes cues.json, build/audio.py the mix)
"""
import json
import os
import re
import subprocess

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
B = os.path.join(ROOT, "build")
CU = json.load(open(os.path.join(B, "cues.json")))
WORDS, LN, DUR = CU["words"], CU["lines"], CU["end"]
Ls = lambda k: LN[k][0]  # noqa: E731
Le = lambda k: LN[k][1]  # noqa: E731
A, HIDE, EV = [], [], []
KATEX_NODE = "/tmp/claude-0/s/561563916566/scratchpad/npm/node_modules/katex"


def add(js):
    A.append("      " + js)


def wd(k, txt):
    for w in WORDS:
        if w["line"] == k and re.sub(r"[^a-z0-9]", "", w["w"].lower()).startswith(txt):
            return w["s"]
    raise SystemExit(f"no word {txt!r} in line {k}")


# ---- formulas: rendered once with KaTeX (node) and cached in build/katex.json, so the build needs no network
TEX = {
    "lift": r"T = k\,\omega^{2}",
    "hover": r"T_1 + T_2 + T_3 + T_4 = mg",
    "twist": r"\tau_{\mathrm{CW}} + \tau_{\mathrm{CCW}} = 0",
    "move": r"F_x = T \sin\theta",
    "turn": r"\tau_z = \tau_{\mathrm{CW}} - \tau_{\mathrm{CCW}}",
    "brain": r"u = K_p\,e + K_i\!\int e\,dt + K_d\,\dot{e}",
}


def katex():
    p = os.path.join(B, "katex.json")
    cache = json.load(open(p)) if os.path.exists(p) else {}
    if all(cache.get(k, {}).get("src") == v for k, v in TEX.items()):
        return {k: v["html"] for k, v in cache.items()}
    js = ("const k=require(process.argv[1]);const t=JSON.parse(process.argv[2]);const o={};"
          "for(const n in t)o[n]={src:t[n],html:k.renderToString(t[n],{throwOnError:true,output:'html'})};"
          "console.log(JSON.stringify(o));")
    out = json.loads(subprocess.check_output(["node", "-e", js, KATEX_NODE, json.dumps(TEX)]))
    json.dump(out, open(p, "w"), indent=1)
    return {k: v["html"] for k, v in out.items()}


def chapters(K):
    h = []
    T = {
        "s2": Ls("push") - .25, "s4": Ls("hover") - .35, "s5": Ls("twist") - .3, "s7": Ls("tilt") - .3,
        "s9": Ls("turn") - .3, "s10": Ls("brain") - .3, "s12": Ls("four") - .3, "s13": Ls("zurel") - .35,
    }
    # the hook title, on screen from frame 0
    h.append('<div class="hookt" id="hookt"><small>ZUREL // FLIGHT SYSTEMS 101</small><b>HOW A QUADCOPTER</b><b><em>ACTUALLY</em> FLIES</b></div>')
    add(f'tl.to("#hookt",{{opacity:0,y:-24,duration:.35,ease:"power2.in"}},{Ls("nowings") - .45:.3f});')
    chs = [
        ("c1", "I.", "LIFT", "PUSH AIR <em>DOWN</em>", "Thrust grows with the square of rotor speed", "lift", T["s2"], T["s4"]),
        ("c1b", "I.", "LIFT", "THRUST <em>=</em> WEIGHT", "Four rotors together carry the drone", "hover", T["s4"], T["s5"]),
        ("c2", "II.", "BALANCE", "CANCEL THE <em>TWIST</em>", "Two props spin each way, so the body stays put", "twist", T["s5"], T["s7"]),
        ("c3", "III.", "MOVE", "TILT TO <em>MOVE</em>", "Lean the thrust and the drone follows it", "move", T["s7"], T["s9"]),
        ("c4", "IV.", "TURN", "YAW IN <em>PLACE</em>", "Speed up one pair, slow the other", "turn", T["s9"], T["s10"]),
        ("c5", "V.", "THE BRAIN", "FLIGHT <em>CONTROLLER</em>", "Sense, compute, correct. Thousands of times a second", "brain", T["s10"], T["s12"]),
    ]
    for i, (cid, num, name, title, sub, fk, a, z) in enumerate(chs):
        same = i > 0 and chs[i - 1][1] == num
        h.append(f'<div class="chap" id="{cid}"><div class="kick"><i>{num}</i><span>{name}</span><u></u></div>'
                 f'<h2>{title}</h2><p>{sub}</p><div class="fx">{K[fk]}</div></div>')
        HIDE.append(f"#{cid}")
        if same:
            add(f'tl.set("#{cid}",{{opacity:1}},{a:.3f}); tl.set("#{chs[i - 1][0]}",{{opacity:0}},{a:.3f});')
            add(f'tl.fromTo("#{cid} h2, #{cid} p, #{cid} .fx",{{opacity:0,y:18}},{{opacity:1,y:0,duration:.35,stagger:.06,ease:"power3.out"}},{a:.3f});')
        else:
            add(f'tl.set("#{cid}",{{opacity:1}},{a:.3f});')
            add(f'tl.fromTo("#{cid} .kick",{{opacity:0,x:-30}},{{opacity:1,x:0,duration:.35,ease:"power3.out"}},{a:.3f});')
            add(f'tl.fromTo("#{cid} .kick u",{{scaleX:0}},{{scaleX:1,duration:.5,ease:"power2.out"}},{a + .1:.3f});')
            add(f'tl.fromTo("#{cid} h2",{{opacity:0,y:30,clipPath:"inset(0 0 100% 0)"}},{{opacity:1,y:0,clipPath:"inset(0 0 0% 0)",duration:.45,ease:"power3.out"}},{a + .08:.3f});')
            add(f'tl.fromTo("#{cid} p",{{opacity:0,y:16}},{{opacity:1,y:0,duration:.35,ease:"power2.out"}},{a + .22:.3f});')
            add(f'tl.fromTo("#{cid} .fx",{{opacity:0,y:16}},{{opacity:1,y:0,duration:.4,ease:"power2.out"}},{a + .34:.3f});')
            EV.append([round(a, 3), "chapter"])
        nxt = chs[i + 1] if i + 1 < len(chs) else None
        if not (nxt and nxt[1] == num):
            add(f'tl.to("#{cid}",{{opacity:0,duration:.22}},{z - .25:.3f});')
    return "".join(h), T


def panels(T):
    """Small mono HUD panels (reference 2). Numbers that move are written by the inline seek script."""
    h = []
    P = [
        ("p1", T["s2"] + .4, T["s4"], [("ROTOR SPEED", '<b id="v_rpm">x1.0</b>'), ("THRUST", '<b id="v_thr">x1.0</b>')]),
        ("p2", T["s4"] + .4, T["s5"], [("THRUST", "<b>T<sub>1</sub>+T<sub>2</sub>+T<sub>3</sub>+T<sub>4</sub></b>"), ("WEIGHT", "<b>mg</b>"), ("STATE", '<b id="v_hov">CLIMB</b>')]),
        ("p3", T["s5"] + .5, T["s7"], [("CW", '<b id="v_cw">0</b>'), ("CCW", '<b id="v_ccw">0</b>'), ("NET TWIST", '<b id="v_net">LEFT</b>')]),
        ("p4", T["s7"] + .4, T["s9"], [("PITCH", '<b id="v_pitch">0.0°</b>'), ("REAR PAIR", '<b id="v_rear">HOLD</b>'), ("MOTION", '<b id="v_mot">HOVER</b>')]),
        ("p5", T["s9"] + .4, T["s10"], [("HEADING", '<b id="v_hdg">000°</b>'), ("PAIR A", '<b id="v_pa">HOLD</b>'), ("PAIR B", '<b id="v_pb">HOLD</b>')]),
        ("p6", T["s10"] + .5, T["s12"], [("SENSOR", "<b>GYRO + ACCEL</b>"), ("UPDATES / SEC", '<b id="v_ups">0</b>'), ("OUTPUT", "<b>4 MOTORS</b>")]),
        ("p7", T["s12"] + .2, T["s13"], [("MOTORS", "<b>4</b>"), ("BRAIN", "<b>1</b>")]),
    ]
    for pid, a, z, rows in P:
        cells = "".join(f'<div class="cell"><small>{k}</small>{v}</div>' for k, v in rows)
        h.append(f'<div class="hud" id="{pid}"><i class="tl"></i><i class="tr"></i><i class="bl"></i><i class="br"></i>{cells}</div>')
        HIDE.append(f"#{pid}")
        add(f'tl.fromTo("#{pid}",{{opacity:0,y:24}},{{opacity:1,y:0,duration:.35,ease:"power3.out"}},{a:.3f});')
        add(f'tl.fromTo("#{pid} .cell",{{opacity:0}},{{opacity:1,duration:.25,stagger:.08}},{a + .1:.3f});')
        add(f'tl.to("#{pid}",{{opacity:0,duration:.2}},{z - .22:.3f});')
    return "".join(h)


KEY = {"wings", "rudder", "flaps", "four", "propellers", "down", "double", "times", "thrust", "weight", "hovers",
       "twists", "clockwise", "counter-", "cancel", "tilts", "back", "dips", "ahead", "turn", "pair", "slows", "rotates",
       "brain", "flight", "controller", "gyroscope", "wobble", "thousands", "corrects", "one", "steer", "speeds"}
NOT_KEY = {("four", "push"), ("thrust", "back")}


def captions():
    html, allch = [], []
    for k, (a, z) in LN.items():
        if k == "zurel":
            continue
        ws = [w for w in WORDS if w["line"] == k]
        chunks, cur = [], []
        for w in ws:
            cur.append(w)
            txt = " ".join(x["w"] for x in cur)
            if len(txt) > 16 or (re.search(r"[.!?,]$", w["w"]) and len(cur) >= 1) or w["w"].endswith("..."):
                chunks.append(cur)
                cur = []
        if cur:
            chunks.append(cur)
        for j, ch in enumerate(chunks):
            allch.append((k, j, ch, z))
    for n, (k, j, ch, z) in enumerate(allch):
        nxt = allch[n + 1][2][0]["s"] if n + 1 < len(allch) else DUR
        same = n + 1 < len(allch) and allch[n + 1][0] == k
        t0 = ch[0]["s"] - .04
        t1 = (nxt - .04) if same else min(nxt - .04, z + .35)
        pid = f"c_{k}_{j}"
        spans = []
        for x in ch:
            w = x["w"].upper().rstrip(",")
            if w.endswith(".") and not w.endswith("..."):
                w = w[:-1]
            key = re.sub(r"[^a-z-]", "", x["w"].lower()) in KEY and (re.sub(r"[^a-z]", "", x["w"].lower()), k) not in NOT_KEY
            sep = "" if x["w"].endswith("-") else " "
            spans.append(f'<span class="{"k" if key else ""}">{w}</span>{sep}')
        html.append(f'<div class="cap" id="{pid}">{"".join(spans).strip()}</div>')
        HIDE.append(f"#{pid}")
        add(f'tl.fromTo("#{pid}",{{opacity:0,y:14,scale:.96,xPercent:-50,x:0}},{{opacity:1,y:0,scale:1,xPercent:-50,x:0,duration:.16,ease:"power3.out"}},{t0:.3f});')
        add(f'tl.to("#{pid}",{{opacity:0,duration:.08}},{t1 - .08:.3f});')
    return "".join(html)


def labels():
    h = []
    for i, (txt, cls) in enumerate([("CW", "b"), ("CCW", "w"), ("CW", "b"), ("CCW", "w")]):
        h.append(f'<div class="pin {cls}" data-anchor="rot{i}">{txt}</div>')
    h.append('<div class="pin w" data-anchor="mg">WEIGHT &middot; mg</div>')
    h.append('<div class="pin b" data-anchor="thr">THRUST</div>')
    h.append('<div class="pin b lead" data-anchor="imu">IMU &middot; GYROSCOPE</div>')
    h.append('<div class="pin w lead" data-anchor="mcu">MCU &middot; PROCESSOR</div>')
    return "".join(h)


def endcard(T):
    a = T["s13"] + .5
    h = ('<div id="endc"><img class="logo" src="assets/img/zurel-logo.svg" alt="ZUREL"/>'
         '<div class="tag">ENGINEERED FOR THE <em>MISSION.</em></div><div class="rule"></div>'
         '<div class="url">ZURELCONTRACTING.COM</div><div class="fol">FOLLOW FOR MORE FLIGHT SYSTEMS BREAKDOWNS</div></div>')
    HIDE.extend(["#endc .logo", "#endc .tag", "#endc .rule", "#endc .url", "#endc .fol"])
    tz = wd("zurel", "zurel")
    add(f'tl.fromTo("#endc .logo",{{opacity:0,scale:.92,filter:"blur(10px)"}},{{opacity:1,scale:1,filter:"blur(0px)",duration:.6,ease:"power3.out"}},{tz - .1:.3f});')
    add(f'tl.fromTo("#endc .rule",{{scaleX:0,opacity:0}},{{scaleX:1,opacity:1,duration:.6,ease:"power2.inOut"}},{tz + .3:.3f});')
    add(f'tl.fromTo("#endc .tag",{{opacity:0,y:20}},{{opacity:1,y:0,duration:.45,ease:"power3.out"}},{wd("zurel", "engineered") - .05:.3f});')
    add(f'tl.fromTo("#endc .url",{{opacity:0}},{{opacity:1,duration:.4}},{Le("zurel") + .1:.3f});')
    add(f'tl.fromTo("#endc .fol",{{opacity:0,y:16}},{{opacity:1,y:0,duration:.4,ease:"power3.out"}},{Le("zurel") + .3:.3f});')
    EV.extend([[round(tz - .1, 3), "logo"], [round(wd("zurel", "engineered"), 3), "tag"]])
    # the breadcrumb leaves with the end card
    add(f'tl.to("#crumb",{{opacity:0,duration:.3}},{a - .6:.3f});')
    return h


CSS = """
@font-face { font-family: "Barlow Condensed"; font-weight: 600; src: url("assets/fonts/barlow-condensed-latin-600-normal.woff2") format("woff2"); }
@font-face { font-family: "Barlow Condensed"; font-weight: 700; src: url("assets/fonts/barlow-condensed-latin-700-normal.woff2") format("woff2"); }
@font-face { font-family: "Barlow Condensed"; font-weight: 800; src: url("assets/fonts/barlow-condensed-latin-800-normal.woff2") format("woff2"); }
@font-face { font-family: "Barlow"; font-weight: 400; src: url("assets/fonts/barlow-latin-400-normal.woff2") format("woff2"); }
@font-face { font-family: "Barlow"; font-weight: 500; src: url("assets/fonts/barlow-latin-500-normal.woff2") format("woff2"); }
@font-face { font-family: "Barlow"; font-weight: 500; font-style: italic; src: url("assets/fonts/barlow-latin-500-italic.woff2") format("woff2"); }
@font-face { font-family: "Barlow"; font-weight: 600; src: url("assets/fonts/barlow-latin-600-normal.woff2") format("woff2"); }
@font-face { font-family: "IBM Plex Mono"; font-weight: 400; src: url("assets/fonts/ibm-plex-mono-latin-400-normal.woff2") format("woff2"); }
@font-face { font-family: "IBM Plex Mono"; font-weight: 500; src: url("assets/fonts/ibm-plex-mono-latin-500-normal.woff2") format("woff2"); }
* { margin: 0; padding: 0; box-sizing: border-box; }
html, body { width: 1080px; height: 1920px; overflow: hidden; background: #060708; }
#root { position: relative; width: 1080px; height: 1920px; overflow: hidden; background: #060708; font-family: "Barlow", sans-serif; color: #F5F7FA; }
.clip { position: absolute; inset: 0; }
#gl { width: 1080px; height: 1920px; display: block; }
#crumb { position: absolute; left: 70px; right: 70px; top: 262px; display: flex; justify-content: space-between; font: 500 24px/1 "IBM Plex Mono"; letter-spacing: 3px; color: #8A9096; }
#crumb b { color: #F5F7FA; font-weight: 500; } #crumb em { font-style: normal; color: #73B7FF; }
.hookt { position: absolute; left: 70px; right: 70px; top: 330px; display: flex; flex-direction: column; }
.hookt small { font: 500 24px/1 "IBM Plex Mono"; letter-spacing: 4px; color: #73B7FF; margin-bottom: 22px; }
.hookt b { font: 700 128px/.92 "Barlow Condensed"; letter-spacing: 1px; color: #F5F7FA; text-shadow: 0 6px 40px rgba(0,0,0,.6); }
.hookt em { font-style: normal; color: #73B7FF; }
.chap { position: absolute; left: 70px; right: 70px; top: 320px; }
.chap .kick { display: flex; align-items: center; gap: 18px; font: 500 26px/1 "IBM Plex Mono"; letter-spacing: 5px; color: #B8B8B8; }
.chap .kick i { font-style: normal; color: #73B7FF; font-weight: 500; }
.chap .kick u { flex: 1; height: 1px; background: linear-gradient(90deg, rgba(115,183,255,.8), rgba(115,183,255,0)); transform-origin: 0 50%; }
.chap h2 { margin-top: 20px; font: 700 112px/.92 "Barlow Condensed"; letter-spacing: 1px; color: #F5F7FA; text-shadow: 0 6px 40px rgba(0,0,0,.65); }
.chap h2 em { font-style: normal; color: #73B7FF; }
.chap p { margin-top: 18px; font: 500 34px/1.25 "Barlow"; color: #B8B8B8; text-shadow: 0 2px 20px rgba(0,0,0,.8); }
.chap .fx { margin-top: 20px; display: inline-block; padding: 12px 24px 14px; border: 1px solid rgba(115,183,255,.35); background: rgba(6,7,8,.55); border-radius: 6px; font-size: 44px; color: #DCEBFF; }
.chap .fx .katex { font-size: 1em; }
.cap { position: absolute; left: 50%; top: 1160px; transform: translateX(-50%); max-width: 960px; white-space: nowrap; text-align: center; font: 700 90px/1 "Barlow Condensed"; letter-spacing: 1.5px; color: #F5F7FA; padding: 8px 24px 12px; background: rgba(6,7,8,.62); border-radius: 6px; text-shadow: 0 4px 24px rgba(0,0,0,.6); }
.cap .k { color: #73B7FF; }
.hud { position: absolute; left: 70px; right: 70px; top: 1330px; display: flex; gap: 0; padding: 20px 8px; background: rgba(8,10,12,.62); border: 1px solid rgba(245,247,250,.14); }
.hud i { position: absolute; width: 14px; height: 14px; border-color: #73B7FF; border-style: solid; border-width: 0; }
.hud .tl { left: -1px; top: -1px; border-left-width: 2px; border-top-width: 2px; } .hud .tr { right: -1px; top: -1px; border-right-width: 2px; border-top-width: 2px; }
.hud .bl { left: -1px; bottom: -1px; border-left-width: 2px; border-bottom-width: 2px; } .hud .br { right: -1px; bottom: -1px; border-right-width: 2px; border-bottom-width: 2px; }
.hud .cell { flex: 1; padding: 0 22px; border-left: 1px solid rgba(245,247,250,.12); } .hud .cell:first-of-type { border-left: 0; }
.hud small { display: block; font: 500 20px/1 "IBM Plex Mono"; letter-spacing: 3px; color: #757575; margin-bottom: 12px; white-space: nowrap; }
.hud b { display: block; font: 500 38px/1 "IBM Plex Mono"; color: #F5F7FA; white-space: nowrap; } .hud b.on { color: #73B7FF; }
.hud sub { font-size: .6em; }
.pin { position: absolute; left: 0; top: 0; padding: 8px 14px 9px; font: 500 24px/1 "IBM Plex Mono"; letter-spacing: 2px; border-radius: 4px; white-space: nowrap; opacity: 0; background: rgba(6,7,8,.7); }
.pin.b { color: #A4CEFF; border: 1px solid rgba(115,183,255,.7); } .pin.w { color: #F5F7FA; border: 1px solid rgba(245,247,250,.45); }
#endc { position: absolute; inset: 0; }
#endc .logo { position: absolute; left: 50%; top: 700px; width: 640px; margin-left: -320px; }
#endc .rule { position: absolute; left: 270px; right: 270px; top: 870px; height: 1px; background: linear-gradient(90deg, rgba(115,183,255,0), #73B7FF, rgba(115,183,255,0)); }
#endc .tag { position: absolute; left: 0; right: 0; top: 905px; text-align: center; font: 700 76px/1 "Barlow Condensed"; letter-spacing: 2px; color: #F5F7FA; }
#endc .tag em { font-style: normal; color: #73B7FF; }
#endc .url { position: absolute; left: 0; right: 0; top: 1015px; text-align: center; font: 500 26px/1 "IBM Plex Mono"; letter-spacing: 6px; color: #8A9096; }
#endc .fol { position: absolute; left: 50%; top: 1360px; transform: translateX(-50%); white-space: nowrap; padding: 18px 30px 20px; border: 1px solid rgba(115,183,255,.6); background: rgba(115,183,255,.08); font: 500 26px/1 "IBM Plex Mono"; letter-spacing: 3px; color: #DCEBFF; }
"""

SEEK = r"""
      // numbers in the HUD panels follow time (deterministic on every seek)
      (function () {
        const C = window.CT, T = window.CT.T;
        const sm = (a, b, t) => { const x = Math.min(1, Math.max(0, (t - a) / (b - a))); return x * x * (3 - 2 * x); };
        const $ = (id) => document.getElementById(id);
        const set = (id, v, on) => { const e = $(id); if (!e) return; if (e.textContent !== v) e.textContent = v; e.classList.toggle("on", !!on); };
        function ui(t) {
          const sp = 1 + sm(T.double, T.double + .7, t), th = sp * sp * (1 - sm(T.thrust - .55, T.thrust + .35, t)) + 4 * sm(T.thrust - .55, T.thrust + .35, t);
          set("v_rpm", "x" + sp.toFixed(1), sp > 1.05); set("v_thr", "x" + th.toFixed(1), th > 1.05);
          set("v_hov", t > T.hovers ? "HOVER" : "CLIMB", t > T.hovers);
          const cw = t > T.cw ? 2 : t > T.s5 + .5 ? 1 : 0, ccw = t > T.ccw ? 2 : 0;
          set("v_cw", String(cw), cw === 2); set("v_ccw", String(ccw), ccw === 2);
          set("v_net", t > T.cancel ? "0" : "TWISTING", t > T.cancel);
          const pitch = t < T.s8 ? 11.5 * sm(T.tilts - .15, T.tilts + .45, t) : 11.5 + 3.4 * sm(T.dips - .2, T.dips + .5, t);
          set("v_pitch", (pitch < .05 ? "" : "-") + pitch.toFixed(1) + "°", pitch > .5);
          set("v_rear", t > T.s8 + .2 ? "FASTER" : "HOLD", t > T.s8 + .2);
          set("v_mot", t > T.push2 ? "FORWARD" : t > T.tilts ? "TILT" : "HOVER", t > T.push2);
          const hd = 90 * sm(T.slows + .15, T.rotates + 1.1, t);
          set("v_hdg", String(Math.round(hd)).padStart(3, "0") + "°", hd > 1);
          set("v_pa", t > T.speeds ? "FASTER" : "HOLD", t > T.speeds); set("v_pb", t > T.slows ? "SLOWER" : "HOLD", t > T.slows);
          const u = sm(T.thousands - .2, T.thousands + 1.4, t);
          set("v_ups", u > .99 ? "1,000s" : Math.round(1000 * u * u).toLocaleString("en-US"), u > .99);
        }
        window.addEventListener("hf-seek", (e) => ui(e.detail.time));
        ui(0);
      })();
"""


def build_js():
    src = os.path.join(B, "js")
    parts = [open(os.path.join(src, f), encoding="utf-8").read() for f in sorted(os.listdir(src)) if f.endswith(".js")]
    os.makedirs(os.path.join(ROOT, "assets", "js"), exist_ok=True)
    open(os.path.join(ROOT, "assets", "js", "quad.js"), "w", encoding="utf-8").write("\n".join(parts))


def times():
    g = lambda k, w: wd(k, w)  # noqa: E731
    return {
        "s5": Ls("twist") - .3, "s8": Ls("back") - .25,
        "double": g("double", "double"), "thrust": g("double", "thrust"), "hovers": g("hover", "hovers") - .1,
        "cw": g("cancel", "clockwise"), "ccw": g("cancel", "counter"), "cancel": g("cancel", "cancel"),
        "tilts": g("tilt", "tilts") - .05, "dips": g("back", "dips") - .08, "push2": g("back", "pushes"),
        "speeds": g("turn", "speeds"), "slows": g("turn", "slows"), "rotates": g("turn", "rotates"),
        "thousands": g("gyro", "thousands"),
    }


def main():
    build_js()
    K = katex()
    chap_html, T = chapters(K)
    hud = panels(T)
    caps = captions()
    lab = labels()
    end = endcard(T)
    crumb = '<div id="crumb"><span><b>ZUREL</b> / HOW IT WORKS</span><span><em>QUADCOPTER</em></span></div>'
    add("gsap.set(" + json.dumps(list(dict.fromkeys(HIDE))) + ",{opacity:0});")
    A.insert(0, A.pop())
    mix = "mix.wav" if os.path.exists(os.path.join(ROOT, "assets", "audio", "mix.wav")) else "vo.wav"
    ct = {"lines": LN, "end": DUR, "words": WORDS, "T": times()}
    html = f"""<!doctype html>
<html lang="en" data-resolution="portrait">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=1080, height=1920" />
    <title>ZUREL quadcopter 9x16</title>
    <script type="importmap">{{"imports":{{"three":"./assets/vendor/three/three.module.min.js","three/addons/":"./assets/vendor/three/addons/"}}}}</script>
    <link rel="stylesheet" href="assets/vendor/katex/katex.min.css" />
    <script src="assets/vendor/gsap.min.js"></script>
    <style>{CSS}</style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{DUR}" data-fps="30" data-width="1080" data-height="1920">
      <canvas id="gl" class="clip" data-hold data-start="0" data-duration="{DUR}" data-track-index="0"></canvas>
      <div id="pins" class="clip" data-start="0" data-duration="{DUR}" data-track-index="2" data-layout-allow-overflow>{lab}</div>
      <div id="ui" class="clip" data-start="0" data-duration="{DUR}" data-track-index="3" data-layout-allow-overflow>{crumb}{chap_html}{hud}{end}</div>
      <div id="caps" class="clip" data-start="0" data-duration="{DUR}" data-track-index="4">{caps}</div>
      <audio id="mix" src="assets/audio/{mix}" data-start="0" data-duration="{DUR}" data-track-index="10" data-volume="1"></audio>
    </div>
    <script>
      window.CT = {json.dumps(ct)};
      window.__timelines = window.__timelines || {{}};
      const tl = gsap.timeline({{ paused: true, defaults: {{ immediateRender: false }} }});
{chr(10).join(A)}
      tl.set({{}}, {{}}, {DUR});
      window.__timelines["main"] = tl;
{SEEK}
    </script>
    <script type="module" src="assets/js/quad.js"></script>
  </body>
</html>
"""
    open(os.path.join(ROOT, "index.html"), "w", encoding="utf-8").write(html)
    json.dump({"ev": sorted(EV), "end": DUR}, open(os.path.join(B, "ev.json"), "w"), indent=1)
    print(f"wrote index.html {len(html) // 1024} KB, {DUR} s, audio {mix}")


if __name__ == "__main__":
    main()
