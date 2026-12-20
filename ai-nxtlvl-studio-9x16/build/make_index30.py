"""Build index.html for the 30 s cut of the AI.NXTLVL "Studio" reel.

Same editing language as the 48 s version (the page's own "direct" reel): two-line headline at the top, key word in
violet italic serif, lines that rise in and lift out through a mask, a framed stage, mono chips, prompt pills and the
movement / light / camera / sound timeline at the bottom. New here: every decision gets its own subject and a split
slider, basic on the left and directed on the right, that sweeps away to leave the directed shot.

All timing comes from build/beats30.py (the VO's words). Background clips are cut by build/prep_clips30.py.

  python3 build/mix_sfx30.py && python3 build/make_index30.py     -> assets/audio/mix30.mp3, index.html
"""
import html
import math
import re
import subprocess
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "build"))
from beats30 import (A, CLIPS, CUT, DUR, END_T0, FPS, HOOK_SWEEP, IMPACTS, LAND, LIGHT, SWEEP, SOUND_CUT2,  # noqa: E402
                     at, clip_time, q)

VIOLET = "#b59bff"
TRACK_W = 730
CUT2 = SOUND_CUT2()
LAND_T = clip_time("finale", LAND - END_T0)
SOUND_HITS = [clip_time("sound_on", t) for t in IMPACTS]

# ---------------------------------------------------------------- headlines: (start, line 1, line 2)
# a line is a string or a list of (html, time) segments; "sm:" in front of the first segment sets the smaller size
CARDS = [
    (0.0, "Same prompt. Same Claude.", [("Only one is <em>studio-made.</em>", A["only"])]),
    (CUT["diff"], "Not a longer prompt.", [("<em>Four decisions.</em>", A["four"])]),
    (CUT["mov"], "<em>Movement.</em>", [("sm:Wind up, ", A["wind"]), ("overshoot, ", A["over"]), ("settle.", A["settle"])]),
    (CUT["light"], "<em>Light.</em>", [("sm:Key. ", A["key"]), ("Rim. ", A["rim"]), ("One bright spot.", A["bright"])]),
    (CUT["cam"], "<em>Camera.</em>", [("sm:A real lens. ", A["lens"]), ("One move.", A["move"])]),
    (CUT["sound"], "<em>Sound.</em>", [("sm:Without it,", A["without"])]),
    (q(A["weight"] - 0.62), "nothing has", [("<em>weight.</em>", SOUND_HITS[0] - 0.04)]),
    (CUT["all"], "All four, in one", [("<em>Claude skill.</em>", at("claude", 2) - 0.05)]),
    (CUT["idea"], "One idea in.", [("<em>A directed shot out.</em>", at("directed") - 0.12)]),
    (q(A["comment"] - 0.05), "Comment <em>STUDIO</em>", [("and I&rsquo;ll send it to you.", A["send"] - 0.25)]),
]

# split comparisons: beat, sweep (start, end), left chip, right chip
COMPARE = [
    ("hook", 0.0, HOOK_SWEEP, "one prompt", "directed", CUT["diff"]),
    ("mov", CUT["mov"], SWEEP["mov"], "basic", "directed", CUT["light"]),
    ("light", CUT["light"], SWEEP["light"], "basic", "directed", CUT["cam"]),
    ("cam", CUT["cam"], SWEEP["cam"], "basic", "directed", CUT["sound"]),
]
BASIC_OF = {"hook": "hook_basic", "mov": "mov_basic", "light": "light_basic", "cam": "cam_basic"}

# spec chip under the stage: (in, out, text) -- real values from blender/anim.py and blender/concepts.py
SPECS = [
    (CUT["mov"] + 0.3, CUT["light"] - 0.15, "wind-up 0.77 s &middot; spin 385&deg;"),
    (CUT["light"] + 0.3, CUT["cam"] - 0.15, "key 2600 W &middot; rim 3200 W"),
    (CUT["cam"] + 0.3, CUT["sound"] - 0.15, "85 mm &middot; f/1.4 &middot; rack + dolly"),
    (CUT["sound"] + 0.3, CUT["all"] - 0.15, f"{len(IMPACTS)} hits &middot; restitution 0.45"),
]
TRACKS = ["movement", "light", "camera", "sound"]
TRACK_ON = [CUT["mov"], CUT["light"], CUT["cam"], CUT["sound"]]
FLASH_AT = [CUT["diff"], CUT["mov"], CUT["light"], CUT["cam"], CUT["sound"], CUT2, CUT["all"],
            *(c["t0"] for c in CLIPS if c["name"] in ("mont_sphere", "mont_marble")), CUT["idea"]]

PILLS = [  # id, text, top, type from, type to, strike at, out at
    ("p1", "cinematic, 4k, epic, glowing, smooth, realistic, masterpiece", 1140,
     CUT["diff"] + 0.10, A["longer"] + 0.35, A["longer"] + 0.45, A["four"] - 0.20),
    ("p2", "/studio &quot;the nxtlvl star, directed&quot;", 1090, A["idea"] + 0.05, A["out"] - 0.45, None, LAND_T - 0.30),
    ("p3", "STUDIO", 560, A["studio2"], A["studio2"] + 0.35, None, None),
]
CH = 27 * 0.6
PILL_VIS = 780 - 32 - 14 - 56 - 16 - 8

EM_N = [0]


def ems(markup):
    ids = []

    def rep(_m):
        EM_N[0] += 1
        ids.append(f"e{EM_N[0]}")
        return f'<em id="e{EM_N[0]}">'

    return re.sub(r"<em>", rep, markup), ids


def norm(line, t0):
    return [(line, t0)] if isinstance(line, str) else line


def cards():
    out_html, t = [], []
    for ci, (s, l1, l2) in enumerate(CARDS):
        nxt = CARDS[ci + 1][0] if ci + 1 < len(CARDS) else None
        lines = []
        for li, line in enumerate((norm(l1, s), norm(l2, s))):
            lid = f"k{ci}{'ab'[li]}"
            small = line[0][0].startswith("sm:")
            segs = []
            for si, (mk, ts) in enumerate(line):
                mk, ids = ems(mk[3:] if mk.startswith("sm:") else mk)
                segs.append(f'<span class="sg" id="{lid}s{si}">{mk}</span>')
                if si > 0:
                    t.append(f'tl.fromTo("#{lid}s{si}", {{opacity: 0, y: 18}}, {{opacity: 1, y: 0, duration: 0.24, ease: "power2.out"}}, {ts:.3f});')
                for e in ids:
                    t.append(f'tl.fromTo("#{e}", {{clipPath: "inset(-30% 104% -30% -10%)"}}, '
                             f'{{clipPath: "inset(-30% -10% -30% -10%)", duration: 0.45, ease: "power2.out"}}, {ts + 0.04:.3f});')
                    t.append(f'tl.fromTo("#{e}", {{backgroundSize: "0% 3px"}}, {{backgroundSize: "100% 3px", duration: 0.35, ease: "power2.inOut"}}, {ts + 0.26:.3f});')
            t0 = line[0][1]
            if t0 > 0:
                dur = 0.45 if nxt is None else max(0.12, min(0.45, nxt - 0.28 - t0))
                # a waiting line is also transparent: glyphs taller than the line box would otherwise peek into the mask
                t.append(f'tl.fromTo("#{lid}", {{yPercent: 115, opacity: 0}}, {{yPercent: 0, opacity: 1, duration: {dur:.3f}, ease: "power3.out"}}, {t0:.3f});')
            if nxt is not None:
                # lift out AND fade: descenders that hang below the line box must not stay behind in the mask
                t.append(f'tl.fromTo("#{lid}", {{yPercent: 0, opacity: 1}}, {{yPercent: -115, opacity: 0, duration: 0.24, ease: "power2.in", immediateRender: false}}, {nxt - 0.25:.3f});')
            lines.append(f'<div class="ln"><span class="in{" sm" if small else ""}" id="{lid}">{"".join(segs)}</span></div>')
        if nxt is not None:  # and the whole card is switched off once the next one is in
            t.append(f'tl.set("#k{ci}", {{autoAlpha: 0}}, {nxt + 0.02:.3f});')
        out_html.append(f'<div class="card" id="k{ci}">{"".join(lines)}</div>')
    return "\n        ".join(out_html), t


def envelope(n):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(ROOT / "assets/audio/mix30.mp3"), "-ac", "1", "-ar", "8000",
                          "-f", "f32le", "-"], capture_output=True, check=True).stdout
    a = np.frombuffer(raw, dtype=np.float32)
    r = np.array([math.sqrt(float(np.mean(c * c))) for c in np.array_split(a[: int(DUR * 8000)], n)])
    return r / (r.max() + 1e-9)


def wave_svg(w, h, periods, amp, sw, cls=""):
    pts = [(x, h / 2 + amp * math.sin(2 * math.pi * periods * x / w)) for x in np.linspace(0, w, 160)]
    d = "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in pts)
    length = sum(math.dist(pts[i], pts[i + 1]) for i in range(len(pts) - 1))
    return (f'<svg class="{cls}" width="{w}" height="{h}" viewBox="0 0 {w} {h}"><path d="{d}" fill="none" stroke="{VIOLET}" '
            f'stroke-width="{sw}" stroke-linecap="round" stroke-dasharray="{length:.0f}" stroke-dashoffset="0" /></svg>'), length


def bars_svg(w, h, env, bw, gap, cls="", bid=""):
    out = []
    for i, v in enumerate(env):
        bh = max(2.0, (0.12 + 0.88 * v) * h)
        out.append(f'<rect {f"class={bid!r}" if bid else ""} x="{i * (bw + gap):.1f}" y="{(h - bh) / 2:.1f}" width="{bw}" height="{bh:.1f}" rx="{bw / 2}" fill="{VIOLET}" />')
    return f'<svg class="{cls}" width="{w}" height="{h}" viewBox="0 0 {w} {h}">{"".join(out)}</svg>'


def hud():
    wave, wl = wave_svg(TRACK_W, 26, 5, 7, 2.2, "trk")
    rows = [
        f'<div class="tr" id="tr0">{wave}</div>',
        '<div class="tr" id="tr1"><i class="lbar"></i></div>',
        '<div class="tr" id="tr2"><i class="cline"></i><i class="cdot" id="cd0"></i><i class="cdot" id="cd1"></i><i class="cdot" id="cd2"></i></div>',
        f'<div class="tr" id="tr3">{bars_svg(TRACK_W, 24, envelope(146), 3, 2.0, "trk", "sb")}</div>',
    ]
    labels = "".join(f'<div class="hl" id="hl{i}">{n}</div>' for i, n in enumerate(TRACKS))
    markup = (f'<div id="hud" data-layout-ignore><div class="labs">{labels}</div><div class="trks">{"".join(rows)}</div>'
              f'<div id="ph"><i class="pd"></i></div></div>')
    t = ['tl.fromTo("#ph", {x: 0}, {x: %d, duration: %.3f, ease: "none"}, 0);' % (TRACK_W, DUR)]
    blink = [A["four"] + 0.13 * i for i in range(4)]
    for i, s in enumerate(blink):
        t.append(f'tl.fromTo("#hl{i}", {{color: "#5d5770"}}, {{color: "#ffffff", duration: 0.1}}, {s:.3f});')
        t.append(f'tl.fromTo("#hl{i}", {{color: "#ffffff"}}, {{color: "#5d5770", duration: 0.25, immediateRender: false}}, {CUT["mov"] - 0.35:.3f});')
    for i, s in enumerate(TRACK_ON):
        t.append(f'tl.fromTo("#hl{i}", {{color: "#5d5770"}}, {{color: "#ffffff", duration: 0.18, immediateRender: false}}, {s:.3f});')
    t.append(f'tl.fromTo("#tr0 path", {{strokeDashoffset: {wl:.0f}}}, {{strokeDashoffset: 0, duration: {A["settle"] + 0.3 - A["wind"]:.3f}, ease: "power2.inOut"}}, {A["wind"]:.3f});')
    t.append(f'tl.fromTo("#tr1 .lbar", {{scaleX: 0}}, {{scaleX: 0.08, duration: 0.25}}, {CUT["light"]:.3f});')
    for k, s in enumerate([A["key"], A["rim"], A["bright"]]):
        t.append(f'tl.fromTo("#tr1 .lbar", {{scaleX: {0.08 + 0.92 * k / 3:.3f}}}, {{scaleX: {0.08 + 0.92 * (k + 1) / 3:.3f}, duration: 0.3, ease: "power3.out", immediateRender: false}}, {s:.3f});')
    t.append(f'tl.fromTo("#tr2 .cline", {{scaleX: 0}}, {{scaleX: 1, duration: 0.6, ease: "power2.inOut"}}, {CUT["cam"]:.3f});')
    t.append(f'tl.fromTo("#cd0", {{opacity: 0, scale: 0}}, {{opacity: 1, scale: 1, duration: 0.22, ease: "back.out(2)"}}, {A["lens"] - 0.25:.3f});')
    t.append(f'tl.fromTo("#cd1", {{opacity: 0, scale: 0}}, {{opacity: 1, scale: 1, duration: 0.22, ease: "back.out(2)"}}, {A["lens"] + 0.30:.3f});')
    t.append(f'tl.fromTo("#cd2", {{opacity: 0}}, {{opacity: 1, duration: 0.1}}, {A["move"]:.3f});')
    t.append(f'tl.fromTo("#cd2", {{x: 0}}, {{x: {TRACK_W * 0.3:.0f}, duration: {CUT["sound"] - A["move"]:.3f}, ease: "power1.inOut", immediateRender: false}}, {A["move"]:.3f});')
    t.append(f'tl.fromTo("#tr3 .sb", {{scaleY: 0}}, {{scaleY: 1, duration: 0.22, ease: "power2.out", stagger: 0.005, transformOrigin: "50% 50%"}}, {CUT2:.3f});')
    return markup, t


def card():
    wave, _ = wave_svg(300, 18, 3, 5, 2)
    mini = [wave, '<i class="mbar"></i>', '<i class="mline"></i>', bars_svg(300, 18, envelope(60), 3, 2.0)]
    rows = "".join(f'<div class="cr"><span class="cl">{n}</span><span class="cm">{m}</span></div>' for n, m in zip(TRACKS, mini))
    markup = (f'<div id="card"><i class="fold"></i><div class="st" id="stA" data-layout-ignore>{rows}'
              f'<div class="ct">Studio</div><div class="cs">Claude skill</div></div></div>')
    a0 = CUT["all"]
    t = [f'tl.fromTo("#card", {{opacity: 0, y: 50, scale: 0.96}}, {{opacity: 1, y: 0, scale: 1, duration: 0.4, ease: "power3.out"}}, {a0 + 0.05:.3f});',
         f'tl.fromTo("#stA .cr", {{opacity: 0, x: -20}}, {{opacity: 1, x: 0, duration: 0.25, stagger: 0.1, ease: "power2.out"}}, {a0 + 0.22:.3f});',
         f'tl.fromTo("#stA .ct, #stA .cs", {{opacity: 0, y: 14}}, {{opacity: 1, y: 0, duration: 0.3, stagger: 0.07, ease: "power2.out"}}, {A["skill"]:.3f});',
         f'tl.fromTo("#card", {{opacity: 1, y: 0}}, {{opacity: 0, y: 40, duration: 0.25, ease: "power2.in", immediateRender: false}}, {CUT["idea"] - 0.26:.3f});']
    return markup, t


def pills():
    out, t = [], []
    for pid, text, top, a, b, strike, end in PILLS:
        n = len(html.unescape(text))
        sk = '<i class="strike"></i>' if strike else ""
        out.append(f'<div class="pill" id="{pid}" style="top:{top}px"><span class="pw"><span class="pt">'
                   f'<span class="ty" id="{pid}t">{text}</span><i class="caret"></i>{sk}</span></span>'
                   f'<span class="send"><svg width="26" height="26" viewBox="0 0 26 26"><path d="M13 20V6M7 12l6-6 6 6" '
                   f'stroke="#fff" stroke-width="3" fill="none" stroke-linecap="round" stroke-linejoin="round"/></svg></span></div>')
        t.append(f'tl.fromTo("#{pid}", {{opacity: 0, y: 24, scale: 0.97}}, {{opacity: 1, y: 0, scale: 1, duration: 0.3, ease: "power3.out"}}, {a - 0.18:.3f});')
        # type one character per step; the line scrolls left on the same step once it is longer than the pill
        fit = int(PILL_VIS // CH)
        t.append(f'tl.set("#{pid}t", {{width: "0ch"}}, {a - 0.2:.3f});')
        t.append(f'tl.set("#{pid} .pt", {{x: 0}}, {a - 0.2:.3f});')
        for k in range(1, n + 1):
            tk = a + (b - a) * (k - 1) / max(1, n - 1)
            t.append(f'tl.set("#{pid}t", {{width: "{k}ch"}}, {tk:.4f});')
            if k > fit:
                t.append(f'tl.set("#{pid} .pt", {{x: {-(k - fit) * CH:.1f}}}, {tk:.4f});')
        t.append(f'tl.fromTo("#{pid} .send", {{scale: 1}}, {{scale: 1.18, duration: 0.12, yoyo: true, repeat: 1, ease: "power2.out", immediateRender: false}}, {b + 0.1:.3f});')
        if strike:
            t.append(f'tl.fromTo("#{pid} .strike", {{scaleX: 0}}, {{scaleX: 1, duration: 0.25, ease: "power2.inOut"}}, {strike:.3f});')
            t.append(f'tl.fromTo("#{pid}t", {{color: "#ffffff"}}, {{color: "#7d7690", duration: 0.25, immediateRender: false}}, {strike:.3f});')
        if end:
            t.append(f'tl.fromTo("#{pid}", {{opacity: 1}}, {{opacity: 0, duration: 0.2, immediateRender: false}}, {end:.3f});')
    return "\n        ".join(out), t


def videos():
    """Directed clips underneath, basic clips above them inside a wrapper the slider clips."""
    base, top = [], []
    for c in CLIPS:
        v = (f'<video id="v_{c["name"]}" class="clip" src="assets/video/c30/{c["name"]}.mp4" data-start="{c["t0"]:.3f}" '
             f'data-duration="{c["t1"] - c["t0"]:.3f}" data-media-start="0" data-track-index="{c["track"]}" muted playsinline></video>')
        if c["track"] == 1:
            top.append(f'<div class="vw basic" id="w_{c["name"]}">{v}</div>')
        else:
            base.append(f'<div class="vw" id="w_{c["name"]}">{v}</div>')
    return "\n      ".join(base + top)


def compare():
    out, t = [], []
    for i, (beat, b0, (s0, s1), la, lb, b1) in enumerate(COMPARE):
        out.append(f'<div class="chip cmpA" id="ca{i}">{la}</div><div class="chip cmpB" id="cb{i}">{lb}</div>')
        w = f"#w_{BASIC_OF[beat]}"
        ir = "" if b0 == 0 else ", immediateRender: false"
        # the slider sits at the centre from the cut, nudges once, then sweeps left to leave the directed shot
        t.append(f'tl.fromTo("#slider", {{x: 0, opacity: 1}}, {{x: 0, opacity: 1, duration: 0.01{ir}}}, {b0:.3f});')
        t.append(f'tl.fromTo("#slider .knob", {{scale: 0.6}}, {{scale: 1, duration: 0.25, ease: "back.out(2.5)"{ir}}}, {b0:.3f});')
        t.append(f'tl.fromTo("#slider", {{x: 0}}, {{x: -541, duration: {s1 - s0:.3f}, ease: "power2.inOut", immediateRender: false}}, {s0:.3f});')
        t.append(f'tl.fromTo("{w}", {{clipPath: "inset(0px 540px 0px 0px)"}}, {{clipPath: "inset(0px 1080px 0px 0px)", duration: {s1 - s0:.3f}, ease: "power2.inOut", immediateRender: false}}, {s0:.3f});')
        t.append(f'tl.fromTo("#slider", {{opacity: 1}}, {{opacity: 0, duration: 0.12, immediateRender: false}}, {s1:.3f});')
        t.append(f'tl.fromTo("#ca{i}, #cb{i}", {{opacity: 0, y: 8}}, {{opacity: 1, y: 0, duration: 0.2, stagger: 0.08}}, {b0 + 0.08:.3f});')
        t.append(f'tl.fromTo("#ca{i}", {{opacity: 1}}, {{opacity: 0, duration: 0.18, immediateRender: false}}, {s0:.3f});')
        t.append(f'tl.fromTo("#cb{i}", {{scale: 1}}, {{scale: 1.12, duration: 0.15, yoyo: true, repeat: 1, ease: "power2.out", immediateRender: false}}, {s1:.3f});')
        t.append(f'tl.fromTo("#cb{i}", {{opacity: 1}}, {{opacity: 0, duration: 0.18, immediateRender: false}}, {b1 - 0.22:.3f});')
    return "".join(out), t


def build():
    k_html, k_tl = cards()
    h_html, h_tl = hud()
    c_html, c_tl = card()
    p_html, p_tl = pills()
    cmp_html, cmp_tl = compare()
    tl = cmp_tl[:]
    for i, (a, b, _) in enumerate(SPECS):
        tl.append(f'tl.fromTo("#sp{i}", {{opacity: 0, y: 8}}, {{opacity: 1, y: 0, duration: 0.2, ease: "power2.out"}}, {a:.3f});')
        tl.append(f'tl.fromTo("#sp{i}", {{opacity: 1}}, {{opacity: 0, duration: 0.15, immediateRender: false}}, {b:.3f});')
    # sound: the silent drop, then the drop with sound
    tl.append(f'tl.fromTo("#soff", {{opacity: 0, y: 8}}, {{opacity: 1, y: 0, duration: 0.2}}, {CUT["sound"] + 0.08:.3f});')
    tl.append(f'tl.fromTo("#soff", {{opacity: 1}}, {{opacity: 0, duration: 0.1, immediateRender: false}}, {CUT2 - 0.05:.3f});')
    tl.append(f'tl.fromTo("#son", {{opacity: 0, scale: 0.8}}, {{opacity: 1, scale: 1, duration: 0.22, ease: "back.out(2.5)"}}, {CUT2:.3f});')
    tl.append(f'tl.fromTo("#son", {{opacity: 1}}, {{opacity: 0, duration: 0.18, immediateRender: false}}, {CUT["all"] - 0.22:.3f});')
    for i, s in enumerate(SOUND_HITS[:3]):
        if s < CUT["all"] - 0.1:
            tl.append(f'tl.fromTo("#ring{i}", {{opacity: {0.9 - 0.25 * i:.2f}, scale: 0.2}}, {{opacity: 0, scale: {1.4 - 0.3 * i:.2f}, duration: 0.6, ease: "power2.out", immediateRender: false}}, {s:.3f});')
    # cut flashes
    for s in FLASH_AT:
        tl.append(f'tl.fromTo("#cf", {{opacity: 0.22}}, {{opacity: 0, duration: 0.2, ease: "power1.out", immediateRender: false}}, {s:.3f});')
    tl += k_tl + h_tl + c_tl + p_tl
    tl.append(f'tl.fromTo("#wm", {{opacity: 0, clipPath: "inset(0 100% 0 0)"}}, {{opacity: 1, clipPath: "inset(0 0% 0 0)", duration: 0.5, ease: "power3.out"}}, {LAND_T - 0.05:.3f});')
    tl.append(f'tl.fromTo("#flash", {{opacity: 0.55, scale: 0.3}}, {{opacity: 0, scale: 1.4, duration: 0.55, ease: "power2.out", immediateRender: false}}, {LAND_T:.3f});')
    # after the landing the render holds still: a slow push-in keeps the end card alive (no frozen frame under the CTA).
    # Both layers scale by the same amount about the landed star (645, 739 in the frame), so the star and the wordmark
    # stay locked together.
    push = f'{{scale: 1.06, duration: {DUR - LAND_T - 0.3:.3f}, ease: "sine.inOut", immediateRender: false}}, {LAND_T + 0.3:.3f}'
    tl.append(f'tl.fromTo("#w_finale", {{scale: 1, transformOrigin: "645px 739px"}}, {push});')
    tl.append(f'tl.fromTo("#wm", {{scale: 1, transformOrigin: "405px -48px"}}, {push});')
    tl.append(f"tl.set({{}}, {{}}, {DUR});")

    specs = "".join(f'<div class="chip spec" id="sp{i}">{s}</div>' for i, (_, _, s) in enumerate(SPECS))
    page = TEMPLATE
    for k, v in {"__DUR__": f"{DUR:.3f}", "__FPS__": str(FPS), "__VIDEOS__": videos(), "__CMP__": cmp_html,
                 "__CARDS__": k_html, "__HUD__": h_html, "__CARD__": c_html, "__PILLS__": p_html, "__SPECS__": specs,
                 "__TL__": "\n      ".join(tl)}.items():
        page = page.replace(k, v)
    (ROOT / "index.html").write_text(page)
    print(f"index.html written: {DUR:.2f} s, {len(CARDS)} headlines, {len(CLIPS)} clips, lands at {LAND_T:.2f} s")


TEMPLATE = r"""<!doctype html>
<html lang="en" data-resolution="portrait">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=1080, height=1920" />
    <title>AI.NXTLVL studio 9x16 (30 s)</title>
    <script src="assets/vendor/gsap.min.js"></script>
    <style>
@font-face { font-family: "Manrope"; font-weight: 200 800; src: url("assets/fonts/manrope.ttf"); }
@font-face { font-family: "Serif"; font-style: italic; font-weight: 400; src: url("assets/fonts/InstrumentSerif-Italic.ttf"); }
@font-face { font-family: "Mono"; font-weight: 700; src: url("assets/fonts/JetBrainsMono-Bold.ttf"); }
* { margin: 0; padding: 0; box-sizing: border-box; }
html, body { width: 1080px; height: 1920px; overflow: hidden; background: #07050f; }
#root { position: relative; width: 1080px; height: 1920px; overflow: hidden; background: #07050f; }
.vw { position: absolute; inset: 0; }
.vw.basic { clip-path: inset(0px 540px 0px 0px); }
.vw video { position: absolute; inset: 0; width: 1080px; height: 1920px; object-fit: cover; }
.layer { position: absolute; inset: 0; pointer-events: none; }
#cf { position: absolute; inset: 0; background: #f4efff; opacity: 0; }
/* slider */
#slider { position: absolute; left: 539px; top: 560px; width: 2px; height: 720px; background: rgba(255,255,255,.85); }
#slider .knob { position: absolute; left: -27px; top: 332px; width: 56px; height: 56px; border-radius: 50%; border: 2px solid #fff;
  background: rgba(20,16,30,.85); color: #fff; font: 700 22px/52px "Mono"; text-align: center; letter-spacing: -2px; }
/* stage frame */
.brk { position: absolute; width: 38px; height: 38px; border-color: rgba(255,255,255,.26); border-style: solid; border-width: 0; }
.brk.tl { left: 100px; top: 560px; border-left-width: 2px; border-top-width: 2px; }
.brk.tr { right: 100px; top: 560px; border-right-width: 2px; border-top-width: 2px; }
.brk.bl { left: 100px; top: 1242px; border-left-width: 2px; border-bottom-width: 2px; }
.brk.br { right: 100px; top: 1242px; border-right-width: 2px; border-bottom-width: 2px; }
.chip { position: absolute; top: 586px; font: 700 28px/1 "Mono"; padding: 9px 14px; border-radius: 7px; opacity: 0; white-space: nowrap; }
.cmpA { left: 124px; background: #3b3944; color: #e2dfe9; }
.cmpB { right: 124px; background: #7a2ffb; color: #fff; transform-origin: 100% 50%; }
.spec { top: 1262px; left: 50%; transform: translateX(-50%); background: rgba(16,8,36,.62); color: #e9dcff; border: 1px solid rgba(181,155,255,.35); }
#soff { right: 124px; background: #3b3944; color: #e2dfe9; display: flex; align-items: center; gap: 10px; }
#son { right: 124px; background: #7a2ffb; color: #fff; display: flex; align-items: center; gap: 10px; transform-origin: 100% 50%; }
/* headlines */
#hls { position: absolute; left: 40px; right: 40px; top: 300px; height: 200px; }
.card { position: absolute; left: 0; right: 0; top: 0; text-align: center; }
.ln { display: block; overflow: hidden; padding: 6px 40px 16px; margin: -6px -40px -16px; }
.in { display: inline-block; font: 800 66px/1.12 "Manrope"; color: #fff; letter-spacing: -2.2px; white-space: nowrap;
  text-shadow: 0 3px 26px rgba(7,5,15,.55); }
.in.sm { font-size: 54px; letter-spacing: -1.6px; margin-top: 6px; }
.sg { display: inline-block; white-space: pre; }
.in em { display: inline-block; font: italic 400 80px/0.9 "Serif"; color: #b59bff; letter-spacing: -0.5px; padding: 0 6px 8px 2px;
  background-image: linear-gradient(#b59bff, #b59bff); background-repeat: no-repeat; background-position: 4px 100%; background-size: 100% 3px; }
/* prompt pills */
.pill { position: absolute; left: 150px; width: 780px; height: 84px; border-radius: 42px; background: rgba(14,9,28,.86);
  border: 1.5px solid rgba(181,155,255,.32); box-shadow: 0 20px 60px rgba(0,0,0,.35); display: flex; align-items: center; padding: 0 14px 0 32px; opacity: 0; }
.pw { flex: 1; overflow: hidden; display: flex; margin-right: 16px; }
.pt { position: relative; display: inline-flex; align-items: center; white-space: nowrap; flex: none; }
.pill .ty { display: inline-block; overflow: hidden; white-space: nowrap; width: 0ch; font: 700 27px/1.3 "Mono"; color: #fff; }
.pill .caret { display: inline-block; width: 3px; height: 32px; background: #b59bff; margin-left: 3px; }
.pill .strike { position: absolute; left: -4px; right: 0; top: 50%; height: 4px; background: #b59bff; transform-origin: 0 50%; transform: scaleX(0); }
.pill .send { width: 56px; height: 56px; border-radius: 50%; background: #7a2ffb; display: flex; align-items: center; justify-content: center;
  box-shadow: 0 0 30px rgba(122,47,251,.6); flex: none; }
/* impact rings on the floor */
#rings { position: absolute; left: 0; top: 926px; width: 1080px; height: 500px; transform: scaleY(0.28); }
.ring { position: absolute; left: 290px; top: 0; width: 500px; height: 500px; border-radius: 50%; border: 3px solid rgba(201,168,255,.9); opacity: 0; }
/* bottom timeline */
#hud { position: absolute; left: 100px; top: 1336px; width: 880px; height: 116px; }
#hud .labs { position: absolute; left: 0; top: 0; }
.hl { height: 29px; font: 700 20px/26px "Mono"; color: #5d5770; letter-spacing: .5px; }
#hud .trks { position: absolute; left: 150px; top: 0; width: 730px; }
.tr { position: relative; height: 29px; }
.tr::before { content: ""; position: absolute; left: 0; right: 0; top: 13px; height: 1px; background: rgba(255,255,255,.12); }
.tr svg.trk { position: absolute; left: 0; top: 0; }
#tr3 svg.trk { top: 1px; }
.lbar { position: absolute; left: 0; top: 10px; width: 730px; height: 7px; border-radius: 4px; transform-origin: 0 50%; transform: scaleX(0);
  background: linear-gradient(90deg, rgba(181,155,255,.12), #b59bff 70%, #efe6ff); }
.cline { position: absolute; left: 0; top: 12px; width: 730px; height: 2px; transform-origin: 0 50%; transform: scaleX(0);
  background: repeating-linear-gradient(90deg, #b59bff 0 10px, transparent 10px 18px); }
.cdot { position: absolute; top: 6px; width: 14px; height: 14px; border-radius: 50%; background: #fff; box-shadow: 0 0 14px #b59bff; opacity: 0; }
#cd0 { left: 150px; background: transparent; border: 2px solid #b59bff; } #cd1 { left: 400px; } #cd2 { left: 460px; width: 10px; height: 10px; top: 8px; }
#ph { position: absolute; left: 150px; top: -16px; width: 2px; height: 136px; background: rgba(255,255,255,.75); }
#ph .pd { position: absolute; left: -5px; top: -5px; width: 12px; height: 12px; border-radius: 50%; background: #fff; box-shadow: 0 0 12px rgba(255,255,255,.8); }
#tr3 .sb { transform: scaleY(0); }
/* skill card */
#card { position: absolute; left: 190px; top: 965px; width: 700px; height: 300px; border-radius: 24px; background: rgba(16,8,36,.84);
  border: 1.5px solid rgba(181,155,255,.45); box-shadow: 0 30px 80px rgba(0,0,0,.45); opacity: 0; overflow: hidden; }
#card .fold { position: absolute; right: 0; top: 0; width: 46px; height: 46px; background: linear-gradient(225deg, #07050f 50%, rgba(181,155,255,.55) 50%); }
.st { position: absolute; left: 34px; right: 34px; top: 30px; }
.cr { display: flex; align-items: center; height: 36px; opacity: 0; }
.cl { width: 140px; font: 700 18px/1 "Mono"; color: #9b93b3; }
.cm { position: relative; width: 300px; height: 18px; }
.cm svg { position: absolute; left: 0; top: 0; }
.mbar { position: absolute; left: 0; top: 5px; width: 300px; height: 7px; border-radius: 4px; background: linear-gradient(90deg, rgba(181,155,255,.12), #b59bff 70%, #efe6ff); }
.mline { position: absolute; left: 0; top: 8px; width: 300px; height: 2px; background: repeating-linear-gradient(90deg, #b59bff 0 10px, transparent 10px 18px); }
.ct { margin-top: 18px; font: 800 52px/1 "Manrope"; color: #fff; letter-spacing: -1.5px; opacity: 0; }
.cs { margin-top: 8px; font: 700 20px/1 "Mono"; color: #b59bff; opacity: 0; }
/* finale */
#wm { position: absolute; left: 240px; top: 787px; width: 600px; opacity: 0; }
#flash { position: absolute; left: 697px; top: 730px; width: 200px; height: 200px; border-radius: 50%;
  background: radial-gradient(circle, rgba(220,238,255,.9) 0, rgba(201,168,255,.4) 35%, transparent 70%); opacity: 0; }
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="__DUR__" data-fps="__FPS__" data-width="1080" data-height="1920">
      __VIDEOS__
      <div class="layer clip" id="ov" data-start="0" data-duration="__DUR__" data-track-index="5">
        <div id="cf"></div>
        <div id="slider"><span class="knob">&lsaquo;&rsaquo;</span></div>
        <i class="brk tl"></i><i class="brk tr"></i><i class="brk bl"></i><i class="brk br"></i>
        __CMP__
        <div class="chip" id="soff"><svg width="26" height="26" viewBox="0 0 26 26"><path d="M4 10h5l6-5v16l-6-5H4z" fill="#e2dfe9"/><path d="M18 9l6 8M24 9l-6 8" stroke="#e2dfe9" stroke-width="2.4" stroke-linecap="round"/></svg>sound off</div>
        <div class="chip" id="son"><svg width="26" height="26" viewBox="0 0 26 26"><path d="M4 10h5l6-5v16l-6-5H4z" fill="#fff"/><path d="M18.5 9.5a5 5 0 0 1 0 7M21.5 6.5a9 9 0 0 1 0 13" stroke="#fff" stroke-width="2.2" fill="none" stroke-linecap="round"/></svg>sound on</div>
        __SPECS__
        <div id="rings"><div class="ring" id="ring0"></div><div class="ring" id="ring1"></div><div class="ring" id="ring2"></div></div>
        __CARD__
        __PILLS__
        <div id="flash"></div>
        <img id="wm" src="assets/img/wordmark-letters.png" alt="nxtlvl" />
        __HUD__
        <div id="hls" data-layout-allow-overlap>
        __CARDS__
        </div>
      </div>
      <audio id="mix" src="assets/audio/mix30.mp3" data-start="0" data-duration="__DUR__" data-track-index="10" data-volume="1"></audio>
    </div>
    <script>
      window.__timelines = window.__timelines || {};
      const tl = gsap.timeline({ paused: true });
      __TL__
      window.__timelines["main"] = tl;
    </script>
  </body>
</html>
"""

if __name__ == "__main__":
    build()
