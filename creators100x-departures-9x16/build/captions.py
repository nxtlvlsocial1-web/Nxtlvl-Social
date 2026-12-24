"""Captions for the DEPARTURES reel, timed to the spoken words -> plan/captions.ass (burned in by build/finish.sh). One line each, centre, inside the safe area."""
import json, pathlib, re
P = pathlib.Path(__file__).resolve().parent.parent; W = json.loads((P / "plan/heard.json").read_text()); END = 31.0
# the on-screen lines, in spoken order; *word* = board colour (r red, y yellow, g green)
L = ["Your hook just got", "r:cancelled.", "Hi guys?", "r:Cancelled.", "So today?", "r:Cancelled.", "Wait for it?", "y:Delayed.", "They all make", "people y:wait.", "So start with", "the y:point.",
     "These y:three", "g:board right away.", "One.", "Name the y:mistake.", "Three mistakes", "I made early.", "Two.", "Say y:who it's for.", "If you film alone,", "do this.", "Three.", "Show the y:result first.", "This took me", "y:10 minutes.",
     "Now read your", "y:first line.", "If it could open", "r:any video,", "g:change it.", "Comment", "y:HOOKS", "and I'll send you", "y:my list."]
C = {"r": "&H3B4BFF&", "y": "&H1FBEFF&", "g": "&H6FE06B&", "w": "&HFFFFFF&"}; ts = lambda t: f"{int(t // 3600)}:{int(t // 60) % 60:02d}:{t % 60:05.2f}"; norm = lambda x: re.sub(r"[^a-z0-9']", "", x.lower())
out, k, rows = [], 0, []
for ln in L:
    ws = ln.split(); s = W[k]["s"]
    for w in ws:
        w2 = norm(re.sub(r"^[ryg]:", "", w)); h = norm(W[k]["w"]); assert w2 == h, (w2, h, k); k += 1
    rows.append([s, W[k - 1]["e"], ln])
assert k == len(W), (k, len(W)); rows[0][0] = 0
CUTS = [1.72, 3.46, 5.08, 6.74, 8.40, 9.98, 11.98, 15.28, 18.84, 22.44, 26.40, 27.66]
for i, (s, e, ln) in enumerate(rows):
    nx = rows[i + 1][0] if i + 1 < len(rows) else END; off = nx if nx - e < .5 else e + .42
    for c in CUTS:
        if s + .2 < c < off and c > e: off = c
        elif s < c < s + .2: pass
    if i == len(rows) - 1: off = e + .42  # the printer strip rises into the caption after this
    y = 1490 if s > 27.5 else 1466; col = "w"; tx = ""
    for w in ln.split():
        m = re.match(r"([ryg]):(.*)", w)
        if m: col, w = m[1], m[2]
        tx += f"{{\\1c{C[col]}}}{w} "
    pop = "" if i == 0 else "\\fscx82\\fscy82\\t(0,90,\\fscx104\\fscy104)\\t(90,150,\\fscx100\\fscy100)"
    big = 140 if len(re.sub(r"[ryg]:", "", ln)) <= 12 else 128
    if s > 27.5: big = 96
    for lay, st in ((0, "Glow"), (1, "Cap")): out.append(f"Dialogue: {lay},{ts(s)},{ts(off)},{st},,0,0,0,,{{\\an5\\pos(540,{y})\\fs{big}{pop}}}" + (re.sub(r"\{\\1c[^}]*\}", "", tx) if lay == 0 else tx).strip())
head = """[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
ScaledBorderAndShadow: yes
WrapStyle: 2

[V4+ Styles]
Format: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding
Style: Glow,Barlow Condensed SemiBold,104,&HFF000000,&HFF000000,&H38000000,&H00000000,0,0,0,0,100,100,1,0,1,16,0,5,60,60,0,1
Style: Cap,Barlow Condensed SemiBold,104,&H00FFFFFF,&H00FFFFFF,&H30000000,&H60000000,0,0,0,0,100,100,1,0,1,3,3,5,60,60,0,1

[Events]
Format: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text
"""
body = "\n".join(o.replace("{\\an5\\pos", "{\\blur14\\an5\\pos") if ",Glow," in o else o for o in out)
(P / "plan/captions.ass").write_text(head + body + "\n", newline="\n"); print(len(rows), "captions"); [print(round(a, 2), round(b, 2), t) for a, b, t in rows]
