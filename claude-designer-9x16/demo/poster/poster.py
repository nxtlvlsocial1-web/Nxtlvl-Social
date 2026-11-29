import math, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter

S = 3                      # supersample
W, H = 1080, 1350
F = "/home/user/Nxtlvl-Social/.claude/skills/canvas-design/canvas-fonts/"
OUT = "/home/user/Nxtlvl-Social/claude-designer-9x16/demo/poster/"

PAPER = (238, 231, 219)
INK = (38, 28, 22)
INK_SOFT = (38, 28, 22, 150)
RED = (178, 64, 44)

def s(v): return int(round(v * S))

img = Image.new("RGB", (W * S, H * S), PAPER)

# --- paper tooth -------------------------------------------------------------
random.seed(7)
noise = Image.effect_noise((W * S // 2, H * S // 2), 18).resize((W * S, H * S), Image.BICUBIC)
noise = noise.filter(ImageFilter.GaussianBlur(1.2))
tint = Image.new("RGB", img.size, (222, 212, 196))
img = Image.composite(img, tint, noise.point(lambda p: 255 - max(0, min(255, (128 - p) * 0.55 + 18))))

d = ImageDraw.Draw(img, "RGBA")

def font(name, size): return ImageFont.truetype(F + name, s(size))

M = 72                       # outer margin
CX, CY = 540, 526            # bloom centre
R = 300                      # bloom radius

# --- the bloom: concentric rings of perfect dots -----------------------------
dr = 10.0
r0 = 6.0
def profile(t):
    # dense core, quiet middle, a crest near the rim, fading to dust at the edge
    core = math.exp(-((t - 0.0) / 0.30) ** 2) * 0.95
    crest = math.exp(-((t - 0.80) / 0.11) ** 2) * 1.0
    floor = 0.22
    v = max(core, crest, floor * (1 - t ** 3))
    edge = 1 - max(0.0, (t - 0.9) / 0.1) ** 1.6
    return max(0.0, v * edge)

i = 0
r = r0
while r <= R:
    t = r / R
    n = max(6, int(round(2 * math.pi * r / dr)))
    phase = (i % 2) * math.pi / n
    for k in range(n):
        a = 2 * math.pi * k / n + phase
        swirl = 0.12 * math.sin(3 * a + t * 7.0) + 0.06 * math.sin(7 * a - t * 11.0)
        rad = (0.35 + 3.9 * profile(t) * (1 + swirl))
        rad = min(rad, dr * 0.46)
        if rad < 0.3:
            continue
        x = CX + r * math.cos(a)
        y = CY + r * math.sin(a)
        d.ellipse([s(x - rad), s(y - rad), s(x + rad), s(y + rad)], fill=INK)
    r += dr
    i += 1

# --- the pour: an archimedean spiral, knocked out then drawn in red ----------
turns = 4.25
pts = []
steps = 2400
for j in range(steps + 1):
    u = j / steps
    th = u * turns * 2 * math.pi - math.pi / 2
    rr = 4 + u * (R * 0.93 - 4)
    pts.append((s(CX + rr * math.cos(th)), s(CY + rr * math.sin(th))))
d.line(pts, fill=PAPER, width=s(5.2), joint="curve")
d.line(pts, fill=RED, width=s(1.25), joint="curve")
# pour origin marker
d.ellipse([s(CX - 3.2), s(CY - 3.2), s(CX + 3.2), s(CY + 3.2)], fill=RED)

# --- calendar ring: thirteen deliveries a year --------------------------------
RO = R + 26
d.ellipse([s(CX - RO), s(CY - RO), s(CX + RO), s(CY + RO)], outline=INK + (170,), width=s(0.7))
mono_xs = font("DMMono-Regular.ttf", 9.5)
for k in range(13):
    a = -math.pi / 2 + 2 * math.pi * k / 13
    c, sn = math.cos(a), math.sin(a)
    x1, y1 = CX + (RO - 5) * c, CY + (RO - 5) * sn
    x2, y2 = CX + (RO + 7) * c, CY + (RO + 7) * sn
    d.line([(s(x1), s(y1)), (s(x2), s(y2))], fill=INK, width=s(0.9))
    lx, ly = CX + (RO + 22) * c, CY + (RO + 22) * sn
    label = f"{k + 1:02d}"
    d.text((s(lx), s(ly)), label, font=mono_xs, fill=INK if k else RED, anchor="mm")
# the current delivery
a0 = -math.pi / 2
d.ellipse([s(CX - 3), s(CY - RO - 3), s(CX + 3), s(CY - RO + 3)], fill=RED)

# fine minor ticks: 52 weeks
for k in range(52):
    if k % 4 == 0:
        continue
    a = -math.pi / 2 + 2 * math.pi * k / 52
    c, sn = math.cos(a), math.sin(a)
    d.line([(s(CX + (RO - 2) * c), s(CY + (RO - 2) * sn)),
            (s(CX + (RO + 2) * c), s(CY + (RO + 2) * sn))], fill=INK + (130,), width=s(0.6))

# --- registration: crosshair stubs at cardinal points ------------------------
RC = RO + 44
for (dx, dy) in [(0, -1), (-1, 0), (1, 0)]:
    x1, y1 = CX + dx * RC, CY + dy * RC
    x2, y2 = CX + dx * (RC + 16), CY + dy * (RC + 16)
    d.line([(s(x1), s(y1)), (s(x2), s(y2))], fill=INK + (160,), width=s(0.7))

def corner(x, y, sx, sy, L=14):
    d.line([(s(x), s(y)), (s(x + sx * L), s(y))], fill=INK + (170,), width=s(0.7))
    d.line([(s(x), s(y)), (s(x), s(y + sy * L))], fill=INK + (170,), width=s(0.7))
corner(M - 28, M - 28, 1, 1); corner(W - M + 28, M - 28, -1, 1)
corner(M - 28, H - M + 28, 1, -1); corner(W - M + 28, H - M + 28, -1, -1)

# --- header notes --------------------------------------------------------------
mono = font("DMMono-Regular.ttf", 11)
d.text((s(M), s(M)), "PL. 04", font=mono, fill=INK, anchor="lt")
d.text((s(W / 2), s(M)), "THE BLOOM, OBSERVED", font=mono, fill=INK, anchor="mt")
d.text((s(W - M), s(M)), "45 S  /  93 °C", font=mono, fill=INK, anchor="rt")

# --- wordmark ----------------------------------------------------------------------
serif = font("InstrumentSerif-Regular.ttf", 128)
word = "Kettlewick"
tracking = 2.0
widths = [d.textlength(ch, font=serif) / S for ch in word]
total = sum(widths) + tracking * (len(word) - 1)
x = W / 2 - total / 2
WY = 1026
for ch, w in zip(word, widths):
    d.text((s(x), s(WY)), ch, font=serif, fill=INK, anchor="ls")
    x += w + tracking

ital = font("InstrumentSerif-Italic.ttf", 25)
d.text((s(W / 2), s(1078)), "Small-batch coffee, roasted to order and sent every fourth week.",
       font=ital, fill=INK, anchor="ms")

# --- foot: rule and three columns ----------------------------------------------
RY = 1144
d.line([(s(M), s(RY)), (s(W - M), s(RY))], fill=INK + (190,), width=s(0.7))
cols = [("BATCH", "Forty bags a roast"), ("CADENCE", "Thirteen a year"), ("ORIGIN", "One farm at a time")]
cw = (W - 2 * M) / 3
lab = font("DMMono-Regular.ttf", 10)
val = font("InstrumentSerif-Regular.ttf", 19)
for idx, (k, v) in enumerate(cols):
    cx = M + cw * idx + cw / 2
    d.text((s(cx), s(RY + 26)), k, font=lab, fill=RED if idx == 1 else INK, anchor="mt")
    d.text((s(cx), s(RY + 64)), v, font=val, fill=INK, anchor="ms")
# small column dividers
for idx in (1, 2):
    xx = M + cw * idx
    d.line([(s(xx), s(RY + 22)), (s(xx), s(RY + 70))], fill=INK + (90,), width=s(0.6))

d.text((s(M), s(H - M)), "FIG. 1", font=mono, fill=INK, anchor="lb")
d.text((s(W - M), s(H - M)), "BY SUBSCRIPTION", font=mono, fill=INK, anchor="rb")

final = img.resize((W, H), Image.LANCZOS)
final.save(OUT + "poster.png", optimize=True)
final.save(OUT + "poster.pdf", resolution=144)
print("ok")
