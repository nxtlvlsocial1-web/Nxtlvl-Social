"""Captions and labels from the voice's own word times -> captions.ass.  python captions.py  (needs pillow, fonttools)"""
import json, os, re
from PIL import ImageFont
from fontTools.ttLib import TTFont
H = os.path.dirname(os.path.abspath(__file__)); W = [(w['w'], w['s'], w['e']) for w in json.load(open(f'{H}/assets/audio/vo_words.json'))]
LINES = """Two|*drones.
Same|*storm.
Same|*motors.
Same|*battery.
One|big|*difference:
how|they|*talk.
The|first|uses|*radio.
Commands|and|video
travel|through|the
open|air
as|*invisible|*waves.
But|walls|*block
those|waves.
Distance
*weakens|them.
Other|signals
*crowd|in.
And|the|picture...
*breaks.
The|second|drone
doesn't|*talk
through|the|*air.
Behind|it,
a|strand|of|*glass
*unwinds,
about|as|thin
as|a|*hair.
Inside|it:|*light.
Video|becomes|*pulses,
racing|back
to|the|pilot.
Commands|race
the|*other|way.
It's|the|same|idea
that|carries
the|*internet
across|*cities
and|*oceans.
It|has|*limits.
The|drone|can|only|go
as|far|as|its|*spool,
and|the|strand
can|*snag.
One|speaks|in|*waves.
The|other|speaks
in|*light.
The|right|*link
depends|on
the|*mission.""".split('\n')
f = f'{H}/assets/fonts/barlowc.ttf'; t = TTFont(f); FAM = t['name'].getDebugName(1); EM = 100; K = (t['OS/2'].usWinAscent + t['OS/2'].usWinDescent) / t['head'].unitsPerEm; F = ImageFont.truetype(f, EM); MONO = TTFont(f'{H}/assets/fonts/plexmono.ttf'); MF = MONO['name'].getDebugName(1); MK = (MONO['OS/2'].usWinAscent + MONO['OS/2'].usWinDescent) / MONO['head'].unitsPerEm
def ts(t): t = max(0, t); return '%d:%02d:%05.2f' % (t // 3600, t % 3600 // 60, t % 60)
def rrect(w, h, r=9): return f'm {r} 0 l {w-r} 0 b {w} 0 {w} 0 {w} {r} l {w} {h-r} b {w} {h} {w} {h} {w-r} {h} l {r} {h} b 0 {h} 0 {h} 0 {h-r} l 0 {r} b 0 0 0 0 {r} 0'
out, k, G = [], 0, []
for l in LINES:
    g = []
    for w in l.split('|'):
        q = W[k]; assert re.sub(r'\W', '', w.lower()) == re.sub(r'\W', '', q[0].lower()), (w, q); g.append((w, q[1], q[2])); k += 1
    G.append(g)
assert k == len(W), (k, len(W)); GAP, PAD = 26, 14
for i, g in enumerate(G):
    Y = 385
    a = 0 if i == 0 else g[0][1] - .05; end = min(g[-1][2] + .40, G[i + 1][0][1] - .05 if i + 1 < len(G) else 54.6); ws = [F.getlength(w.lstrip('*').upper()) for w, _, _ in g]; tot = sum(ws) + GAP * (len(g) - 1); x = 540 - tot / 2; assert tot < 960, (g, tot)
    for (w, s, e), wd in zip(g, ws):
        key = w.startswith('*'); w = w.lstrip('*').upper(); c = x + wd / 2; x += wd + GAP; s = 0 if i == 0 else max(a, s - .04); pop = r'\fscx88\fscy88\t(0,120,\fscx100\fscy100)'
        if key: out.append(f"Dialogue: 1,{ts(s)},{ts(end)},Box,,0,0,0,,{{\\an5\\pos({c:.0f},{Y + 3}){pop}\\p1}}{rrect(round(wd + PAD * 2), 104)}{{\\p0}}")
        out.append(f"Dialogue: 2,{ts(s)},{ts(end)},{'Key' if key else 'Cap'},,0,0,0,,{{\\an5\\pos({c:.0f},{Y}){pop}}}{w}")
def tag(a, b, s, y=1448, st='Tag'): out.append(f"Dialogue: 1,{ts(a)},{ts(b)},{st},,0,0,0,,{{\\an5\\pos(540,{y})\\fad(140,{0 if st == 'End' else 140})}}{s}")
tag(9.3, 12.2, 'RADIO LINK'); tag(12.4, 15.45, 'RADIO WAVES  /  ILLUSTRATIVE'); tag(15.75, 17.35, 'CONCRETE'); tag(17.75, 19.2, 'DISTANCE'); tag(19.45, 21.0, 'INTERFERENCE')
tag(23.3, 26.2, 'FIBER OPTIC LINK'); tag(27.1, 31.0, 'GLASS FIBER  /  ILLUSTRATIVE'); tag(32.9, 36.15, 'VIDEO  TO  PILOT'); tag(36.55, 38.3, 'COMMANDS  TO  DRONE'); tag(38.7, 42.5, 'FIBER NETWORK  /  ILLUSTRATIVE')
tag(43.9, 46.15, 'LIMIT  /  SPOOL LENGTH'); tag(46.4, 48.1, 'LIMIT  /  SNAGGING'); tag(48.4, 49.95, 'RADIO'); tag(50.25, 51.85, 'FIBER OPTIC'); tag(55.0, 57.0, 'ENGINEERED FOR THE MISSION', 1420, 'End')
open(f'{H}/captions.ass', 'w', encoding='utf-8').write(f"""[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 2
ScaledBorderAndShadow: yes
YCbCr Matrix: TV.709

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Cap,{FAM},{EM*K:.1f},&H00FAF7F5,&H00FAF7F5,&H60000000,&H90000000,-1,0,0,0,100,100,0,0,1,2.5,3,5,0,0,0,1
Style: Key,{FAM},{EM*K:.1f},&H001F1206,&H001F1206,&HFF000000,&HFF000000,-1,0,0,0,100,100,0,0,1,0,0,5,0,0,0,1
Style: Box,{FAM},20,&H00FFB773,&H00FFB773,&HFF000000,&HFF000000,0,0,0,0,100,100,0,0,1,0,0,5,0,0,0,1
Style: Tag,{MF},{37*MK:.1f},&H00FAF7F5,&H00FAF7F5,&H30000000,&H70000000,-1,0,0,0,100,100,1.2,0,1,2.5,3,5,0,0,0,1
Style: End,{MF},{37*MK:.1f},&H00FFB773,&H00FFB773,&H50000000,&H90000000,0,0,0,0,100,100,3,0,1,0,0,5,0,0,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
""" + '\n'.join(out) + '\n'); print(len(out), 'events')
