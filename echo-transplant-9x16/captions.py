"""Word-by-word captions from the voice's own word times -> captions.ass.  python captions.py"""
import json, os, re
H = os.path.dirname(os.path.abspath(__file__)); RAW = json.load(open(f'{H}/assets/audio/vo_words.json'))
M = []
for a, b, c in ((w['w'], w['s'], w['e']) for w in RAW):   # the transcript splits 3:07 and a.m.
    if M and a[0] in ".'-" : M[-1] = (M[-1][0] + a, M[-1][1], c)
    else: M.append((a, b, c))
W = M
LINES = """3:07|a.m.
The|patient|is|a|*speaker.
And|it|won't|stop
*phoning|*home.
*Scalpel.
Out|comes|*Alexa.
No|*pulse.
No|*cloud.
Nobody|*listening.
In|goes|*Claude.
Same|*ears.
New|*brain.
And|this|one's|*real.
It's|a|*free|project
called|*Echo|*Dot|*Assist.
It|runs|through
*Home|*Assistant,
and|it|never|talks
to|*Amazon|again.
Side|*effects?
Only|some|*old|*Echos
survive.
One|*mistake|can
*kill|yours|for|good.
Would|you|let|it
*operate?
Comment|*Echo
and|I'll|send|you
the|*guide.""".split('\n')
n = sum(len(l.split('|')) for l in LINES); norm = lambda s: re.sub(r'[^a-z0-9]', '', s.lower())
BLUE, ORANGE, RED = '&HFFB24A&', '&H2E8CFF&', '&H4A48FF&'
def ts(t): t = max(0, t); return '%d:%02d:%05.2f' % (t // 3600, t % 3600 // 60, t % 60)
out, k, G = [], 0, []
for l in LINES:
    g = []
    for w in l.split('|'): t = W[k]; g.append((w, t[1], t[2], t[0])); k += 1
    G.append(g)
assert k == len(W), (k, len(W)); bad = [(a, d) for g in G for a, _, _, d in g if norm(a) != norm(d)]; print('spelling differs from the transcript:', bad)
for i, g in enumerate(G):
    a = g[0][1]; end = min(g[-1][2] + .38, G[i + 1][0][1] if i + 1 < len(G) else 34.3); acc = BLUE if a < 8.6 else RED if a < 11.2 or 27.2 <= a < 29.4 else ORANGE
    y = 1215 if 16.1 <= a < 20.1 else 1150 if a >= 31.2 else 1455   # clear of the lit ring
    for j, (w, s, e, _) in enumerate(g):   # one event per spoken word: words so far are lit, the rest wait
        s0 = a - .04 if j == 0 else s - .03; s1 = g[j + 1][1] - .03 if j + 1 < len(g) else end; parts = []
        for m, (x, _, _, _) in enumerate(g):
            c = acc if x.startswith('*') else '&HFFFFFF&'; x = x.lstrip('*')
            if m == j: parts.append(r'{\alpha&H00&\1c%s\fscx112\fscy112\t(0,110,\fscx100\fscy100)}%s' % (c, x))
            elif m < j: parts.append(r'{\alpha&H00&\1c%s\fscx100\fscy100}%s' % (c, x))
            else: parts.append(r'{\alpha&HFF&\fscx100\fscy100}%s' % x)
        out.append(f"Dialogue: 0,{ts(s0)},{ts(s1)},Cap,,0,0,0,,{{\\an5\\pos(540,{y})}}" + ' '.join(parts))
note = lambda a, b, s: out.append(f"Dialogue: 1,{ts(a)},{ts(b)},Note,,0,0,0,,{{\\an5\\pos(540,1345)\\fad(160,160)}}{s}")
note(25.25, 26.98, 'CHECK THE SUPPORTED LIST FIRST'); note(28.0, 29.28, 'UNLOCKING CAN BRICK THE DEVICE')
open(f'{H}/captions.ass', 'w', encoding='utf-8').write("""[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Cap,Transplant Sans,108,&H00FFFFFF,&H00FFFFFF,&H00100A06,&H90000000,-1,0,0,0,100,100,-1,0,1,6,3,5,60,60,0,1
Style: Note,JetBrains Mono,40,&H00E8E2DC,&H00E8E2DC,&H00100A06,&H90000000,-1,0,0,0,100,100,2,0,1,3,1,5,60,60,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
""" + '\n'.join(out) + '\n'); print(len(out), 'events')
