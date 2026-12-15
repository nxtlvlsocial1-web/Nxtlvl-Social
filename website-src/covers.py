"""Cover and share images in the site's style, drawn as HTML and rendered with Chromium.

Run:  python3 website-src/covers.py              only the images that are missing
      python3 website-src/covers.py --all        every image in COVERS
      python3 website-src/covers.py <slug> ...   the named ones
      add --out DIR to write previews into DIR instead of the real places

To add a cover: one line in COVERS, then run. Needs Node with Playwright (Chromium) and Pillow.
  headline  wraps by itself and shrinks to fit; put | where a line must break
  motif     bubbles, tags, columns, calendar, pin, plate, cap, tiles, bars, cards or nodes (drawn in SVG below)
  accent    green, pink, blue, amber or violet

kind 'guide'    -> website/img/guide-<slug>-1280.webp, guide-<slug>-640.webp and og-<slug>.jpg
kind 'og'       -> website/img/og-<slug>.jpg (1200x630, for pages that are not guides)
kind 'site'     -> website/og-image.png (the default share image)
kind 'linkedin' -> brands/nxtlvl/linkedin/banner-1512x256.png, banner-3024x512.png (2x) and logo-400.png
"""
import json
import os
import subprocess
import sys
import tempfile

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..'))
IMG = os.path.join(ROOT, 'website', 'img')
FONTS = os.path.join(ROOT, 'website', 'fonts')
LINKEDIN = os.path.join(ROOT, 'brands', 'nxtlvl', 'linkedin')
STAR = json.load(open(os.path.join(HERE, 'star.json')))
WORD = json.load(open(os.path.join(HERE, 'wordmark.json')))['paths']

# accent: (glow at the bottom right, start of the motif gradient). Every gradient ends in the brand violet.
ACCENTS = {'green': ('#32B681', '#47D4A0'), 'pink': ('#CE4C8D', '#FF5FAB'), 'blue': ('#3F74D2', '#4D8BFF'),
           'amber': ('#C7A144', '#F7C864'), 'violet': ('#8A3FFC', '#C9B1FF')}
VIOLET = '#6A24C4'
TOP_LIGHT = {'pink': '#8A2CFE'}   # the first pink covers have a lighter violet at the top left; every other accent keeps the brand violet

COVERS = [
    dict(slug='whatsapp-business-api-pricing-india', kind='guide', pill='AI Automation', headline='WhatsApp API pricing in India',
         footer='nxtlvlsocial.ai/guides', motif='tags', accent='green'),
    dict(slug='agency-vs-in-house-vs-ai-team', kind='guide', pill='AI Marketing', headline='Agency, in-house or an AI team?',
         footer='nxtlvlsocial.ai/guides', motif='columns', accent='amber'),
    dict(slug='industry-clinics', kind='og', pill='Clinics', headline='Every enquiry answered.|Every appointment|reminded.',
         footer='nxtlvlsocial.ai/industries', motif='calendar', accent='green'),
    dict(slug='industry-real-estate', kind='og', pill='Real estate', headline='Every property lead qualified and followed up',
         footer='nxtlvlsocial.ai/industries', motif='pin', accent='blue'),
    dict(slug='industry-restaurants-cafes', kind='og', pill='Restaurants and cafés', headline='Table bookings|and menu questions,|handled',
         footer='nxtlvlsocial.ai/industries', motif='plate', accent='amber'),
    dict(slug='industry-coaching-study-abroad', kind='og', pill='Coaching and study abroad', headline='Every admission enquiry answered and followed up',
         footer='nxtlvlsocial.ai/industries', motif='cap', accent='pink'),
    dict(slug='industries', kind='og', pill='Industries', headline='An AI growth team,|set up for|your industry',
         footer='nxtlvlsocial.ai/industries', motif='tiles', accent='violet'),
    dict(slug='og-image', kind='site', pill='AI startup · New Delhi', headline='Better output.|Lower cost.',
         sub='Six AI agents and a senior team for marketing, automation, creative, websites and software', footer='nxtlvlsocial.ai'),
    dict(slug='linkedin', kind='linkedin', headline='Better output.|Lower cost.',
         sub='Six AI agents and a senior team: marketing, automation, creative, websites, software', footer='nxtlvlsocial.ai'),
]

# ---------------------------------------------------------------- logo (same drawing as build.py)
def star_svg(uid='s'):
    g = lambda gid, col, x1, y1, x2, y2: (f'<linearGradient id="{gid}" gradientUnits="userSpaceOnUse" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}">'
        f'<stop offset="0" stop-color="{col}" stop-opacity="0"/><stop offset=".55" stop-color="{col}" stop-opacity=".9"/><stop offset="1" stop-color="{col}"/></linearGradient>')
    return (f'<svg viewBox="20.6 31.6 147.8 147.8"><defs>{g(uid + "a", "#FFFFFF", 28.3, 171.7, 121.6, 78.4)}{g(uid + "b", "#A95CFF", 69.3, 164.7, 121.6, 112.3)}'
            f'{g(uid + "c", "#B98AFF", 43.8, 122.2, 82.0, 84.0)}</defs><path d="{STAR["t0"]}" fill="url(#{uid}a)"/><path d="{STAR["t1"]}" fill="url(#{uid}b)"/>'
            f'<path d="{STAR["t2"]}" fill="url(#{uid}c)"/><path d="{STAR["s"]}" fill="#FFFFFF"/></svg>')

def wordmark_svg():
    return f'<svg class="word" viewBox="118 24 313 54"><path d="{WORD[0][0]}" fill="#FFFFFF"/><path d="{WORD[1][0]}" fill="#D8BBFF"/></svg>'

TILE_BG = ('radial-gradient(70% 70% at 15% 10%, rgba(126,26,246,.95), rgba(126,26,246,0)), '
           'radial-gradient(70% 70% at 90% 95%, rgba(94,6,242,.9), rgba(94,6,242,0)), #0A0620')

def logo_html(tile=54):
    return (f'<div class="logo"><span class="tile" style="width:{tile}px;height:{tile}px;border-radius:{tile * .27:.1f}px">{star_svg()}</span>{wordmark_svg()}</div>')

# ---------------------------------------------------------------- motifs (drawn in a 440 x 400 box)
GLASS = 'fill="url(#glass)" stroke="rgba(255,255,255,.2)" stroke-width="1.5"'
ACC = 'fill="url(#acc)"'
SOFT = 'fill="rgba(255,255,255,.2)"'

def bubble(x, y, w, h, r, tail, attrs):
    """A chat bubble: rounded rectangle with one sharp lower corner ('l' or 'r')."""
    bl, br = (5, r) if tail == 'l' else (r, 5)
    return (f'<path d="M{x + r} {y}h{w - 2 * r}a{r} {r} 0 0 1 {r} {r}v{h - r - br}a{br} {br} 0 0 1 -{br} {br}h-{w - bl - br}'
            f'a{bl} {bl} 0 0 1 -{bl} -{bl}v-{h - r - bl}a{r} {r} 0 0 1 {r} -{r}z" {attrs}/>')

def price_tag(x, y, rot):
    """A small price tag with a rupee sign."""
    return (f'<g transform="translate({x} {y}) rotate({rot})"><path d="M0 23 L17 3 Q20 0 24 0 H82 Q92 0 92 10 V36 Q92 46 82 46 H24 Q20 46 17 43 Z" fill="#120C22" stroke="url(#acc)" stroke-width="2.5"/>'
            f'<circle cx="19" cy="23" r="4.5" fill="none" stroke="rgba(255,255,255,.75)" stroke-width="2"/>'
            f'<text x="58" y="33" text-anchor="middle" font-family="Bricolage Grotesque" font-weight="700" font-size="29" fill="#fff">₹</text></g>')

def m_bubbles():
    return bubble(10, 40, 280, 90, 28, 'l', GLASS) + f'<g filter="url(#glow)">{bubble(130, 160, 300, 110, 30, "r", ACC)}</g>' + bubble(40, 300, 200, 76, 24, 'l', GLASS)

def m_tags():
    return (bubble(0, 34, 270, 88, 28, 'l', GLASS) + f'<rect x="30" y="64" width="120" height="12" rx="6" {SOFT}/><rect x="30" y="86" width="76" height="12" rx="6" fill="rgba(255,255,255,.12)"/>'
            + price_tag(214, 4, -8)
            + f'<g filter="url(#glow)">{bubble(120, 156, 310, 108, 30, "r", ACC)}</g><rect x="152" y="192" width="150" height="13" rx="6.5" fill="rgba(255,255,255,.55)"/><rect x="152" y="216" width="96" height="13" rx="6.5" fill="rgba(255,255,255,.35)"/>'
            + price_tag(352, 126, 7)
            + bubble(30, 300, 210, 76, 24, 'l', GLASS) + f'<rect x="58" y="332" width="96" height="12" rx="6" {SOFT}/>'
            + price_tag(186, 276, -6))

def m_columns():
    def col(x, y, h, hot):
        rows = ''.join(f'<rect x="{x + 22}" y="{y + 84 + i * 44}" width="{w}" height="11" rx="5.5" fill="rgba(255,255,255,{".6" if hot else ".2"})"/>' for i, w in enumerate((84, 60, 76, 48, 68)[:(h - 100) // 44]))
        card = f'<rect x="{x}" y="{y}" width="128" height="{h}" rx="24" {ACC if hot else GLASS}/>'
        head = f'<circle cx="{x + 36}" cy="{y + 40}" r="14" fill="rgba(255,255,255,{".9" if hot else ".28"})"/>'
        return (f'<g filter="url(#glow)">{card}</g>' if hot else card) + head + rows
    return col(0, 70, 290, False) + col(156, 70, 290, False) + col(312, 30, 340, True)

def m_calendar():
    cells = ''
    for r in range(4):
        for c in range(6):
            x, y = 34 + c * 64, 110 + r * 62
            if (r, c) == (1, 3):
                cells += f'<g filter="url(#glow)"><rect x="{x}" y="{y}" width="50" height="48" rx="13" fill="url(#acc)"/></g><path d="M{x + 15} {y + 25}l8 8 13-15" fill="none" stroke="#fff" stroke-width="4.5" stroke-linecap="round" stroke-linejoin="round"/>'
            else:
                cells += f'<rect x="{x}" y="{y}" width="50" height="48" rx="13" fill="rgba(255,255,255,{".2" if (r, c) in ((0, 1), (2, 4), (3, 2)) else ".07"})"/>'
    return (f'<rect x="6" y="20" width="428" height="360" rx="30" {GLASS}/><rect x="34" y="56" width="130" height="14" rx="7" fill="rgba(255,255,255,.5)"/>'
            f'<circle cx="360" cy="63" r="11" fill="rgba(255,255,255,.14)"/><circle cx="394" cy="63" r="11" fill="rgba(255,255,255,.14)"/>' + cells)

def m_pin():
    streets = ''.join(f'<path d="{d}" fill="none" stroke="rgba(255,255,255,.1)" stroke-width="{w}" stroke-linecap="round"/>' for d, w in (
        ('M20 150 H420', 10), ('M20 290 H420', 10), ('M130 40 V370', 10), ('M320 40 V370', 10), ('M20 60 L420 220', 6), ('M210 150 V290', 6)))
    return (f'<rect x="6" y="26" width="428" height="350" rx="30" {GLASS}/><clipPath id="mapc"><rect x="6" y="26" width="428" height="350" rx="30"/></clipPath><g clip-path="url(#mapc)">{streets}</g>'
            f'<ellipse cx="226" cy="262" rx="62" ry="17" fill="rgba(0,0,0,.35)"/><ellipse cx="226" cy="262" rx="96" ry="27" fill="none" stroke="rgba(255,255,255,.18)" stroke-width="1.5"/>'
            f'<g filter="url(#glow)"><path d="M226 258 C186 208 160 178 160 142 A66 66 0 0 1 292 142 C292 178 266 208 226 258 Z" fill="url(#acc)"/></g><circle cx="226" cy="140" r="25" fill="#fff"/>'
            f'<circle cx="76" cy="96" r="9" fill="rgba(255,255,255,.3)"/><circle cx="372" cy="330" r="9" fill="rgba(255,255,255,.3)"/><circle cx="380" cy="104" r="9" fill="rgba(255,255,255,.3)"/>')

def m_plate():
    fork = ('<g fill="none" stroke="rgba(255,255,255,.55)" stroke-width="11" stroke-linecap="round" stroke-linejoin="round"><path d="M36 84 V150 Q36 176 58 176 Q80 176 80 150 V84"/>'
            '<path d="M58 84 V330"/></g>')
    knife = '<path d="M390 84 Q352 110 352 190 V214 H390 Z M371 214 V330" fill="rgba(255,255,255,.3)" stroke="rgba(255,255,255,.55)" stroke-width="11" stroke-linecap="round" stroke-linejoin="round"/>'
    return (f'<circle cx="214" cy="204" r="130" {GLASS}/><circle cx="214" cy="204" r="94" fill="none" stroke="rgba(255,255,255,.16)" stroke-width="1.5"/>'
            f'<g filter="url(#glow)"><circle cx="214" cy="204" r="56" fill="url(#acc)"/></g>' + fork + knife)

def m_cap():
    return (f'<g transform="rotate(-7 220 250)"><rect x="96" y="122" width="250" height="262" rx="26" {GLASS}/><rect x="126" y="276" width="140" height="12" rx="6" {SOFT}/>'
            f'<rect x="126" y="304" width="190" height="12" rx="6" fill="rgba(255,255,255,.12)"/><rect x="126" y="332" width="110" height="12" rx="6" fill="rgba(255,255,255,.12)"/></g>'
            f'<path d="M120 150 V214 Q220 266 320 214 V150" fill="#1B1430" stroke="rgba(255,255,255,.28)" stroke-width="1.5"/>'
            f'<g filter="url(#glow)"><path d="M220 46 L414 124 L220 202 L26 124 Z" fill="url(#acc)" stroke="url(#acc)" stroke-width="10" stroke-linejoin="round"/></g>'
            f'<path d="M398 126 V214" fill="none" stroke="rgba(255,255,255,.85)" stroke-width="5" stroke-linecap="round"/><circle cx="398" cy="226" r="12" fill="#fff"/>')

ICONS = {  # 24px line icons
    'calendar': '<rect x="3" y="5" width="18" height="16" rx="2.5"/><path d="M3 10h18M8 3v4M16 3v4"/>',
    'pin': '<path d="M12 21.5s7-6.4 7-11.8A7 7 0 0 0 5 9.7c0 5.4 7 11.8 7 11.8z"/><circle cx="12" cy="9.7" r="2.6"/>',
    'plate': '<path d="M7 3v18M4.5 3v5.5a2.5 2.5 0 0 0 5 0V3M17.5 3c-2.2 1.6-3.3 4.2-3.3 7.4V13h3.3zM17.5 13v8"/>',
    'cap': '<path d="M2 9.5l10-5 10 5-10 5z"/><path d="M6 12v4.4c1.8 1.6 3.8 2.4 6 2.4s4.2-.8 6-2.4V12M22 9.5v6"/>',
}

def m_tiles():
    out = ''
    for i, name in enumerate(('calendar', 'pin', 'plate', 'cap')):
        x, y, hot = 8 + (i % 2) * 218, 4 + (i // 2) * 200, i == 1
        rect = f'<rect x="{x}" y="{y}" width="200" height="184" rx="30" {ACC if hot else GLASS}/>'
        out += (f'<g filter="url(#glow)">{rect}</g>' if hot else rect)
        out += (f'<g transform="translate({x + 64} {y + 56}) scale(3)" fill="none" stroke="rgba(255,255,255,{"1" if hot else ".72"})" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round">{ICONS[name]}</g>')
    return out

def m_bars():
    hs = (116, 177, 238, 340)
    return ''.join((f'<g filter="url(#glow)"><rect x="{50 + i * 90.7:.0f}" y="{380 - h}" width="68" height="{h}" rx="17" fill="url(#accv)"/></g>' if i == 3 else
                    f'<rect x="{50 + i * 90.7:.0f}" y="{380 - h}" width="68" height="{h}" rx="17" fill="url(#accv)" opacity=".5"/>') for i, h in enumerate(hs))

def m_cards():
    return (f'<rect x="40" y="40" width="250" height="170" rx="24" {GLASS} transform="rotate(-8 165 125)"/><rect x="90" y="96" width="250" height="170" rx="24" {GLASS} transform="rotate(-2 215 181)"/>'
            f'<g filter="url(#glow)"><rect x="130" y="170" width="270" height="180" rx="24" fill="url(#acc)" transform="rotate(5 265 260)"/></g>')

def m_nodes():
    sq = lambda x, y: f'<rect x="{x}" y="{y}" width="70" height="70" rx="18" {GLASS}/>'
    lines = ''.join(f'<path d="M220 200 L{x} {y}" stroke="rgba(255,255,255,.3)" stroke-width="1.5" stroke-dasharray="7 7"/>' for x, y in ((95, 75), (345, 65), (85, 325), (355, 315)))
    return lines + sq(60, 40) + sq(310, 30) + sq(50, 290) + sq(320, 280) + '<g filter="url(#glow)"><rect x="165" y="145" width="110" height="110" rx="28" fill="url(#acc)"/></g>'

MOTIFS = {'bubbles': m_bubbles, 'tags': m_tags, 'columns': m_columns, 'calendar': m_calendar, 'pin': m_pin, 'plate': m_plate, 'cap': m_cap,
          'tiles': m_tiles, 'bars': m_bars, 'cards': m_cards, 'nodes': m_nodes}

def motif_svg(name, accent):
    glow, start = ACCENTS[accent]
    return (f'<svg class="motif" viewBox="0 0 440 400"><defs>'
            f'<linearGradient id="acc" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{start}"/><stop offset="1" stop-color="{VIOLET}"/></linearGradient>'
            f'<linearGradient id="accv" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{start}"/><stop offset="1" stop-color="{VIOLET}"/></linearGradient>'
            f'<linearGradient id="glass" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#fff" stop-opacity=".17"/><stop offset="1" stop-color="#fff" stop-opacity=".07"/></linearGradient>'
            f'<filter id="glow" x="-60%" y="-60%" width="220%" height="220%"><feGaussianBlur in="SourceGraphic" stdDeviation="20" result="b"/>'
            f'<feColorMatrix in="b" type="matrix" values="1 0 0 0 0  0 1 0 0 0  0 0 1 0 0  0 0 0 .5 0" result="c"/><feMerge><feMergeNode in="c"/><feMergeNode in="SourceGraphic"/></feMerge></filter>'
            f'</defs>{MOTIFS[name]()}</svg>')

# ---------------------------------------------------------------- background
def rgb(colour):
    c = colour.lstrip('#')
    return [int(c[i:i + 2], 16) for i in (0, 2, 4)]

def glow(rx, ry, cx, cy, colour, alpha, cap=None):
    """One soft light: an ellipse that is `alpha` strong at its centre and fades evenly to nothing at its edge.
    A lower `cap` flattens the middle."""
    return [rx, ry, cx, cy, *rgb(colour), alpha, cap or alpha]

def family_glows(w, h, accent='#5E06F2', top='#7D18FC', k=1.0):
    """The lights every cover shares: violet from the top left, a cool haze, the accent colour at the bottom right.
    The numbers are fitted to the first twelve guide covers (1280 wide); k scales them for other canvases."""
    return [glow(451 * k, 517 * k, 150 * k, -20 * k, top, .92, .81), glow(249 * k, 253 * k, w - 410 * k, 90 * k, '#3B97B0', .28),
            glow(377 * k, 401 * k, w - 180 * k, h + 15 * k, accent, .78)]

# The background is painted pixel by pixel on a canvas, not with CSS gradients. Chromium dithers CSS gradients with a
# pattern that makes a PNG about 100 KB heavier; this paints the same lights with a column dither, which hides banding
# just as well and packs small.
GROUND = '''<canvas id="ground" style="position:absolute;left:0;top:0;width:100%;height:100%"></canvas><script>(() => {
const glows = GLOWS, base = BASE, cv = document.getElementById('ground'), k = window.devicePixelRatio;
cv.width = Math.round(innerWidth * k); cv.height = Math.round(innerHeight * k);
const ctx = cv.getContext('2d'), im = ctx.createImageData(cv.width, cv.height), d = im.data;
for (let y = 0, i = 0; y < cv.height; y++) for (let x = 0; x < cv.width; x++, i += 4) {
  let r = base[0], g = base[1], b = base[2]; const px = (x + .5) / k, py = (y + .5) / k, t = (x * 0.618034) % 1;
  for (const [rx, ry, cx, cy, gr, gg, gb, a0, cap] of glows) { const a = Math.min(cap, a0 * (1 - Math.hypot((px - cx) / rx, (py - cy) / ry)));
    if (a > 0) { r += (gr - r) * a; g += (gg - g) * a; b += (gb - b) * a; } }
  d[i] = Math.floor(r + t); d[i + 1] = Math.floor(g + t); d[i + 2] = Math.floor(b + t); d[i + 3] = 255; }
ctx.putImageData(im, 0, 0); })();</script>'''

def ground(glows, base='#0C0717'):
    """The page background: `base` with the glows laid over it in order."""
    return GROUND.replace('GLOWS', json.dumps(glows)).replace('BASE', json.dumps(rgb(base)))

# ---------------------------------------------------------------- pages

BASE_CSS = f'''
@font-face {{ font-family: "Bricolage Grotesque"; src: url("file://{FONTS}/bricolage-variable.woff2") format("woff2"); font-weight: 200 800; }}
@font-face {{ font-family: "Satoshi"; src: url("file://{FONTS}/satoshi-400.woff2") format("woff2"); font-weight: 400; }}
@font-face {{ font-family: "Satoshi"; src: url("file://{FONTS}/satoshi-500.woff2") format("woff2"); font-weight: 500; }}
@font-face {{ font-family: "Satoshi"; src: url("file://{FONTS}/satoshi-700.woff2") format("woff2"); font-weight: 600 700; }}
* {{ margin: 0; padding: 0; box-sizing: border-box; }}
html, body {{ overflow: hidden; background: #0C0717; }}
body {{ position: relative; font-family: "Satoshi", sans-serif; color: #fff; -webkit-font-smoothing: antialiased; }}
.logo {{ display: flex; align-items: center; gap: 10px; }}
.tile {{ display: grid; place-items: center; flex: none; background: {TILE_BG}; }}
.tile svg {{ width: 74%; height: 74%; }}
.word {{ height: 31px; width: auto; aspect-ratio: 313 / 54; }}
.hl {{ font-family: "Bricolage Grotesque", sans-serif; font-weight: 700; letter-spacing: -0.045em; line-height: .96; text-wrap: balance; }}
.grad {{ background: linear-gradient(95deg, #FFFFFF 0%, #EAD9FF 28%, #C9A6FF 62%, #A95CFF 100%); -webkit-background-clip: text; background-clip: text; color: transparent; padding-right: .06em; }}
'''
# Shrinks the headline until it fits its width and line count, then tells the renderer the page is ready.
FIT_JS = '''<script>document.fonts.ready.then(() => { const h = document.querySelector('[data-fit]');
if (h) { const [max, min, lines] = h.dataset.fit.split(',').map(Number); let s = max;
  const ok = () => { h.style.fontSize = s + 'px'; const lh = parseFloat(getComputedStyle(h).lineHeight); return h.getBoundingClientRect().height <= lh * lines + 2 && h.scrollWidth <= h.clientWidth + 1; };
  while (!ok() && s > min) s -= 2; }
window.__ready = true; });</script>'''

def html_page(w, h, css, body):
    return f'<!doctype html><html><head><meta charset="utf-8"><style>{BASE_CSS}html, body {{ width: {w}px; height: {h}px; }}{css}</style></head><body>{body}{FIT_JS}</body></html>'

def lines(headline, grad_last=False, sep='<br>'):
    """'A|B' breaks the headline by hand; with grad_last the last part takes the lilac gradient."""
    parts = headline.split('|')
    return sep.join(f'<span class="grad">{p}</span>' if grad_last and i == len(parts) - 1 else p for i, p in enumerate(parts))

def cover_page(c, w=1280, h=720):
    """A guide or page cover, laid out on a 1280-wide canvas (720 high for guides, 672 for 1200x630 share images)."""
    max_lines = max(c['headline'].count('|') + 1, 2 if len(c['headline']) <= 32 else 3)
    css = '''
/* the faint grid behind the motif: its strength and fade are fitted to the first covers, like the lights */
.grid { position: absolute; inset: 0; background-image: linear-gradient(rgba(255,255,255,.052) 1px, transparent 1px), linear-gradient(90deg, rgba(255,255,255,.052) 1px, transparent 1px); background-size: 64px 64px;
  -webkit-mask-image: radial-gradient(ellipse 44% 50% at 72% 45%, #000 20%, transparent); }
.logo { position: absolute; left: 72px; top: 64px; }
.motif { position: absolute; right: 60px; width: 440px; height: 400px; overflow: visible; }
.copy { position: absolute; left: 72px; bottom: 92px; width: 664px; display: grid; gap: 26px; justify-items: start; }
.pill { height: 48px; padding: 0 18px; display: inline-flex; align-items: center; border-radius: 24px; background: rgba(255,255,255,.09); border: 1px solid rgba(255,255,255,.17); font-weight: 500; font-size: 22px; color: #ECE7F7; white-space: nowrap; }
.hl { width: 100%; line-height: .967; }
.foot { position: absolute; left: 72px; bottom: 44px; font-weight: 500; font-size: 18px; color: rgba(255,255,255,.46); }
'''
    body = (ground(family_glows(w, h, ACCENTS[c['accent']][0], TOP_LIGHT.get(c['accent'], '#7D18FC'))) + '<div class="grid"></div>' + logo_html()
            + f'<div style="position:absolute;right:0;top:{h / 2 - 220:.0f}px;width:100%;height:400px">{motif_svg(c["motif"], c["accent"])}</div>'
            + f'<div class="copy"><span class="pill">{c["pill"]}</span><div class="hl" data-fit="93.3,56,{max_lines}">{lines(c["headline"])}</div></div>'
            + f'<div class="foot">{c["footer"]}</div>')
    return html_page(w, h, css, body)

AGENTS = ['content', 'reply', 'ads', 'edit', 'seo', 'report']

def site_page(c, w=1200, h=630):
    """The default share image: logo, the positioning line and the mascot from the home page."""
    css = '''
.logo { position: absolute; left: 68px; top: 60px; }
.copy { position: absolute; left: 68px; bottom: 112px; width: 700px; display: grid; gap: 24px; justify-items: start; }
.eyebrow { height: 44px; padding: 0 18px 0 14px; display: inline-flex; align-items: center; gap: 10px; border-radius: 22px; background: rgba(125,24,252,.2); border: 1px solid rgba(201,177,255,.34); font-weight: 500; font-size: 19px; color: #D9C8FF; }
.eyebrow i { width: 9px; height: 9px; border-radius: 50%; background: #5BE38F; box-shadow: 0 0 0 5px rgba(91,227,143,.18); }
.hl { font-size: 92px; white-space: nowrap; }
.sub { font-size: 25px; line-height: 1.36; color: #C9C5D6; max-width: 600px; text-wrap: balance; }
.foot { position: absolute; left: 68px; bottom: 52px; font-weight: 500; font-size: 19px; color: rgba(255,255,255,.55); }
.mascot { position: absolute; left: 774px; top: 144px; width: 330px; height: 400px; }
'''
    # the family lights, a violet halo behind the mascot and its shadow on the floor
    lights = family_glows(w, h, k=.9375) + [glow(212, 212, 940, 316, '#7D18FC', .55), glow(129, 17, 938, 539, '#000000', .6)]
    body = (ground(lights) + logo_html(50) + f'<img class="mascot" src="file://{IMG}/mascot.webp" alt="">'
            + f'<div class="copy"><span class="eyebrow"><i></i>{c["pill"]}</span><div class="hl">{lines(c["headline"], True)}</div><p class="sub">{c["sub"]}</p></div>'
            + f'<div class="foot">{c["footer"]}</div>')
    return html_page(w, h, css, body)

def banner_page(c, w=1512, h=256):
    """LinkedIn company cover (1512 x 256). The page logo covers the lower left and small screens trim the edges, so
    the copy sits centre-right, clear of every edge; only the agents (decoration) come near the right side."""
    agents = ''.join(f'<img src="file://{IMG}/agent-{a}.webp" alt="">' for a in AGENTS)
    css = '''
.copy { position: absolute; left: 507px; top: 0; height: 100%; display: grid; align-content: center; justify-items: start; gap: 12px; }
.hl { font-size: 67px; white-space: nowrap; }
.sub { font-weight: 500; font-size: 19.5px; color: #CFC9E0; white-space: nowrap; }
.url { font-weight: 700; font-size: 20px; color: #D8BBFF; letter-spacing: .01em; }
.team { position: absolute; right: 59px; top: 0; height: 100%; display: grid; grid-template-columns: repeat(2, 62px); gap: 3px 5px; align-content: center; }
.team img { width: 62px; height: 62px; }
'''
    lights = [glow(697, 402, 80, -40, '#7D18FC', .8), glow(576, 349, w - 80, h + 54, '#5E06F2', .75)]
    body = (ground(lights) + f'<div class="copy"><div class="hl">{lines(c["headline"], True, " ")}</div><p class="sub">{c["sub"]}</p><span class="url">{c["footer"]}</span></div>'
            + f'<div class="team">{agents}</div>')
    return html_page(w, h, css, body)

def logo_page(size=400):
    """The square page logo: the shooting star on the logo tile's ground (the same two lights as TILE_BG)."""
    lights = [glow(.7 * size, .7 * size, .9 * size, .95 * size, '#5E06F2', .9), glow(.7 * size, .7 * size, .15 * size, .1 * size, '#7E1AF6', .95)]
    css = '.sq { position: absolute; inset: 0; display: grid; place-items: center; } .sq svg { width: 70%; height: 70%; }'
    return html_page(size, size, css, ground(lights, '#0A0620') + f'<div class="sq">{star_svg()}</div>')

# ---------------------------------------------------------------- render
RENDER_JS = r'''
const { chromium } = require('playwright'); const fs = require('fs');
(async () => {
  const jobs = JSON.parse(fs.readFileSync(process.argv[1], 'utf8'));
  const browser = await chromium.launch();
  for (const j of jobs) {
    const ctx = await browser.newContext({ viewport: { width: j.w, height: j.h }, deviceScaleFactor: j.scale });
    const page = await ctx.newPage();
    await page.goto('file://' + j.html);
    await page.waitForFunction(() => window.__ready === true);
    await page.screenshot({ path: j.png });
    await ctx.close();
  }
  await browser.close();
})().catch(e => { console.error(e); process.exit(1); });
'''

def outputs(c, out=None):
    """The files one COVERS entry makes: (path, page key, page builder, viewport, device scale, final size)."""
    s, place = c['slug'], (lambda d, name: os.path.join(out or d, name))
    og = (place(IMG, f'og-{s}.jpg'), s + ':og', lambda: cover_page(c, 1280, 672), (1280, 672), 1.875, (1200, 630))
    if c['kind'] == 'guide':
        return [(place(IMG, f'guide-{s}-1280.webp'), s + ':cover', lambda: cover_page(c), (1280, 720), 2, (1280, 720)),
                (place(IMG, f'guide-{s}-640.webp'), s + ':cover', lambda: cover_page(c), (1280, 720), 2, (640, 360)), og]
    if c['kind'] == 'og':
        return [og]
    # PNGs are screenshotted at their final size: scaling them afterwards would smear the dither that keeps them small
    if c['kind'] == 'site':
        return [(place(os.path.join(ROOT, 'website'), 'og-image.png'), s, lambda: site_page(c), (1200, 630), 1, (1200, 630))]
    return [(place(LINKEDIN, 'banner-3024x512.png'), s + ':banner@2', lambda: banner_page(c), (1512, 256), 2, (3024, 512)),
            (place(LINKEDIN, 'banner-1512x256.png'), s + ':banner@1', lambda: banner_page(c), (1512, 256), 1, (1512, 256)),
            (place(LINKEDIN, 'logo-400.png'), s + ':logo', logo_page, (400, 400), 1, (400, 400))]

def save(png, path, size):
    im = Image.open(png).convert('RGB')
    if im.size != size:
        im = im.resize(size, Image.LANCZOS)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    if path.endswith('.webp'):
        im.save(path, 'WEBP', quality=82, method=6)
    elif path.endswith('.jpg'):
        im.save(path, 'JPEG', quality=86, optimize=True, progressive=True)
    else:
        im.save(path, 'PNG', optimize=True)

def main(argv):
    out = None
    if '--out' in argv:
        i = argv.index('--out')
        if i + 1 == len(argv):
            sys.exit('--out needs a folder')
        out = os.path.abspath(argv[i + 1]); argv = argv[:i] + argv[i + 2:]
    everything = '--all' in argv
    wanted = [a for a in argv if not a.startswith('--')]
    unknown = [s for s in wanted if s not in {c['slug'] for c in COVERS}]
    if unknown:
        sys.exit('unknown slug: ' + ', '.join(unknown))
    todo = []
    for c in COVERS:
        for o in outputs(c, out):
            if c['slug'] in wanted or everything or (not wanted and not os.path.exists(o[0])):
                todo.append(o)
    if not todo:
        print('nothing to make: every image exists (use --all or name a slug to redo one)')
        return
    with tempfile.TemporaryDirectory() as tmp:
        jobs = {}   # page key -> render job; sizes cut from the same page share one screenshot
        for path, key, build, (w, h), scale, size in todo:
            if key not in jobs:
                stem = os.path.join(tmp, str(len(jobs)))
                with open(stem + '.html', 'w') as f:
                    f.write(build())
                jobs[key] = dict(html=stem + '.html', png=stem + '.png', w=w, h=h, scale=scale)
        with open(os.path.join(tmp, 'jobs.json'), 'w') as f:
            json.dump(list(jobs.values()), f)
        subprocess.run(['node', '-e', RENDER_JS, os.path.join(tmp, 'jobs.json')], check=True)
        for path, key, build, view, scale, size in todo:
            save(jobs[key]['png'], path, size)
            print(f'{os.path.relpath(path, out or ROOT)}  {size[0]}x{size[1]}  {os.path.getsize(path) / 1024:.0f} KB')

if __name__ == '__main__':
    main(sys.argv[1:])
