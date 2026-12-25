"""Captions and labels from the voice's own word times -> captions.ass.  python captions.py  (needs pillow, fonttools)"""
import json, os, re
from PIL import ImageFont
from fontTools.ttLib import TTFont
H = os.path.dirname(os.path.abspath(__file__)); W = [(w['w'], w['s'], w['e']) for w in json.load(open(f'{H}/assets/audio/vo_words.json'))]
LINES = """On|*radar,
this|is|one|aircraft.
Look|*closer.
China|calls|it|*Jiutian.
Nine|Heavens.
*Sixteen|*tonnes.
Wings|*twenty-five
*metres|across.
And|*nobody|on|board.
But|the|real|story
is|in|its|*side.
A|*mission|*bay,
designed|to|carry
*smaller|*drones.
The|doors|*open.
And|one|aircraft
becomes|*many.
Change|the|*module,
and|it|could
haul|*cargo,
map|*terrain,
or|bring|back
a|*signal
after|a|disaster.
So,|what's|actually
*confirmed?
It|*flew.
December|*2025.
The|swarm|*release?
So|far,|the|public
has|only|seen|that
in|*animation.
But|the|bigger|shift
isn't|the|aircraft.
It's|the|*network.
Many|machines,
acting|as|*one.
And|until|those
doors|*open,
all|you|see
is|*one.""".split('\n')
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
    Y = 318 if g[0][1] < 3.2 or g[0][1] > 49.6 else 385   # above the dial on the radar
    a = 0 if i == 0 else g[0][1] - .05; end = min(g[-1][2] + .40, G[i + 1][0][1] - .05 if i + 1 < len(G) else 52.1); ws = [F.getlength(w.lstrip('*').upper()) for w, _, _ in g]; tot = sum(ws) + GAP * (len(g) - 1); x = 540 - tot / 2; assert tot < 960, (g, tot)
    for (w, s, e), wd in zip(g, ws):
        key = w.startswith('*'); w = w.lstrip('*').upper(); c = x + wd / 2; x += wd + GAP; s = 0 if i == 0 else max(a, s - .04); pop = r'\fscx88\fscy88\t(0,120,\fscx100\fscy100)'
        if key: out.append(f"Dialogue: 1,{ts(s)},{ts(end)},Box,,0,0,0,,{{\\an5\\pos({c:.0f},{Y + 3}){pop}\\p1}}{rrect(round(wd + PAD * 2), 104)}{{\\p0}}")
        out.append(f"Dialogue: 2,{ts(s)},{ts(end)},{'Key' if key else 'Cap'},,0,0,0,,{{\\an5\\pos({c:.0f},{Y}){pop}}}{w}")
def tag(a, b, s, y=1448, st='Tag'): out.append(f"Dialogue: 1,{ts(a)},{ts(b)},{st},,0,0,0,,{{\\an5\\pos(540,{y})\\fad(140,{0 if st == 'End' else 140})}}{s}")
tag(5.9, 8.2, 'JIUTIAN  /  AVIC, CHINA'); tag(8.6, 10.1, 'MAX TAKE-OFF WEIGHT  16 T'); tag(10.3, 12.6, 'WINGSPAN  25 M'); tag(13.0, 14.6, 'UNCREWED'); tag(17.6, 20.7, 'ILLUSTRATIVE BAY LAYOUT'); tag(20.95, 25.0, r'ILLUSTRATIVE\NRELEASE NOT PUBLICLY DEMONSTRATED')
tag(25.3, 27.4, 'MODULE  /  CARGO'); tag(27.55, 28.8, 'MODULE  /  TERRAIN MAPPING'); tag(28.95, 31.0, 'MODULE  /  SIGNAL RELAY'); tag(33.8, 36.4, 'FIRST FLIGHT  11 DEC 2025'); tag(36.8, 41.2, 'RELEASE SHOWN IN ANIMATION ONLY'); tag(41.5, 47.5, 'ILLUSTRATIVE'); tag(52.15, 53.8, 'ENGINEERED FOR THE MISSION', 1512, 'End')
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
