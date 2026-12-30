"""Builds nxtlvlsocial.ai into ../website: shared header, footer, schema and styles for every page.

Run:  python3 website-src/build.py
Edit the copy in PAGES below, then rebuild. Output: website/*.html, site.css, site.js, sitemap.xml, llms.txt.
"""
import html
import json
import os
import re
import shutil
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.abspath(os.path.join(HERE, '..', 'website'))
SITE = 'https://nxtlvlsocial.ai'
EMAIL = 'connect@nxtlvlsocial.ai'
UPDATED = '2026-12-16'   # date of the last sitewide change: versions site.css and site.js, WebPage dateModified and the sitemap (guides and industry pages carry their own dates)
MONTHS = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December']
def nice_date(iso):
    """'2026-12-15' -> '15 December 2026'."""
    y, m, d = iso.split('-')
    return f'{int(d)} {MONTHS[int(m) - 1]} {y}'
LASTMOD = {}   # path -> ISO date, filled by page() and read by the sitemap
# The one sentence that says what Nxtlvl Social is. Used in the schema, llms.txt, the About page and the home FAQ, so every source agrees.
ENTITY = ('Nxtlvl Social is a DPIIT-recognised AI startup from New Delhi, India, a brand of Nxtlvl AI Private Limited. Six specialist AI agents and a small senior team run marketing, '
          'WhatsApp and Instagram automation, creative production, websites and custom software for Indian businesses on one monthly plan. The agents do the hours-heavy work, '
          'so a plan is built to cost less than an agency retainer or an in-house hire, and a person checks the work.')
NCR = ['New Delhi', 'Gurugram', 'Noida', 'Ghaziabad', 'Faridabad']
AREA = [{'@type': 'Country', 'name': 'India'}] + [{'@type': 'City', 'name': c} for c in NCR]
# Legal entity. Nxtlvl Social is the brand; the company is Nxtlvl AI Private Limited, incorporated 8 December 2026 (CIN below).
COMPANY = {
    'name': 'Nxtlvl AI Private Limited',
    'short': 'Nxtlvl AI',
    'cin': 'U62011DL2026PTC473248',
    'incorporated': '2026-12-08',
    'street': 'DPT 808B, 8th Floor, DLF Prime Tower, F-79 & 80, Okhla Industrial Area Phase I',
    'locality': 'New Delhi', 'region': 'Delhi', 'postcode': '110020',
    'phone': '',
    'dpiit': 'December 2026',   # recognised as a startup by DPIIT (Startup India); month of recognition
    'dpiit_no': '',             # recognition number, exactly as printed on the certificate; shown once filled in
}
DPIIT = 'Recognised as a startup by DPIIT, Government of India' + (f" ({COMPANY['dpiit_no']})" if COMPANY['dpiit_no'] else '')
DPIIT_FULL = ('the Department for Promotion of Industry and Internal Trade (DPIIT), Government of India, under the Startup India initiative')
COMPANY['address'] = f"{COMPANY['street']}, {COMPANY['locality']}, {COMPANY['region']} {COMPANY['postcode']}"
MAPS = 'https://www.google.com/maps/search/?api=1&query=' + __import__('urllib.parse').parse.quote('DLF Prime Tower, Okhla Industrial Area Phase I, New Delhi 110020')
FOUNDERS = [('Shubhjeet Singh', 'Founder & CEO', 'Founder and Chief Executive Officer'), ('Rishabh Rana', 'Co-founder & CMO', 'Co-founder and Chief Marketing Officer')]
TEAM = [('Lorenzo Plazas', 'CTO', 'Chief Technology Officer')]  # leadership who are not founders
INCORPORATED = bool(COMPANY['cin'])
LEGAL_NAME = COMPANY['name'] if INCORPORATED else 'Nxtlvl Social'
WE = f"{COMPANY['name']}, trading as Nxtlvl Social" if INCORPORATED else 'Nxtlvl Social'

def legal_line():
    """The company details Indian company law asks a website to show, once the company exists."""
    if not INCORPORATED:
        return ''
    bits = [f"Nxtlvl Social and nxtlvl.ai are brands of {COMPANY['name']}", f"CIN {COMPANY['cin']}", DPIIT, f"Registered office: {COMPANY['address']}", EMAIL]
    if COMPANY['phone']:
        bits.append(COMPANY['phone'])
    return '<p class="company">' + ' · '.join(e(b) for b in bits) + '</p>'

LINKEDIN = 'https://www.linkedin.com/company/nxtlvl-social/'  # company LinkedIn page; shown in the footer, the contact page, llms.txt and the Organization sameAs
CF_ANALYTICS_TOKEN = ''  # Cloudflare Web Analytics site token (cookieless visitor counts); the beacon and the privacy wording switch on once set
ANALYTICS_TAG = (f'\n<script defer src="https://static.cloudflareinsights.com/beacon.min.js" data-cf-beacon=\'{{"token": "{CF_ANALYTICS_TOKEN}"}}\'></script>' if CF_ANALYTICS_TOKEN else '')
ANALYTICS_LI = ('<li><strong>Visit counts.</strong> We use Cloudflare Web Analytics to count visits: which pages are viewed, the referring site, country, and browser and device type. It sets no cookies, does not use your IP address to identify you and does not follow you across other sites.</li>' if CF_ANALYTICS_TOKEN else '')
INSTAGRAM = [('Instagram · @ai.nxtlvl', 'https://www.instagram.com/ai.nxtlvl/')] + ([('LinkedIn · LinkedIn', LINKEDIN)] if LINKEDIN else [])
STAR = json.load(open(os.path.join(HERE, 'star.json')))
e = html.escape

# ---------------------------------------------------------------- icons (24px line icons, stroke = currentColor)
P = {
    'bot': '<rect x="4" y="8" width="16" height="12" rx="3"/><path d="M12 4v4M9.5 13.5h.01M14.5 13.5h.01M9.5 17h5"/>',
    'pen': '<path d="M4 20l4-1 11-11-3-3L5 16z"/><path d="M14 6l3 3"/>',
    'bolt': '<path d="M13 3L5 14h6l-1 7 8-11h-6z"/>',
    'spark': '<path d="M12 3v3M12 18v3M3 12h3M18 12h3M5.6 5.6l2.1 2.1M16.3 16.3l2.1 2.1M5.6 18.4l2.1-2.1M16.3 7.7l2.1-2.1"/><circle cx="12" cy="12" r="2.5"/>',
    'trend': '<path d="M3 17l6-6 4 4 8-8"/><path d="M15 7h6v6"/>',
    'flow': '<rect x="3" y="3" width="7" height="7" rx="2"/><rect x="14" y="14" width="7" height="7" rx="2"/><path d="M10 6.5h4a3 3 0 0 1 3 3V14"/>',
    'camera': '<path d="M4 8h3l2-3h6l2 3h3v11H4z"/><circle cx="12" cy="13" r="3.5"/>',
    'code': '<path d="M8 8l-4 4 4 4M16 8l4 4-4 4M13.5 5l-3 14"/>',
    'arrow': '<path d="M5 12h14M13 6l6 6-6 6"/>',
    'check': '<path d="M5 12.5l4.5 4.5L19 7.5"/>',
    'chat': '<path d="M4 5h16v11H9l-5 4z"/><path d="M8 10h8M8 13h5"/>',
    'film': '<rect x="3" y="5" width="18" height="14" rx="2"/><path d="M10 9.5v5l4.5-2.5z"/>',
    'palette': '<path d="M12 3a9 9 0 1 0 0 18c1.3 0 2-.8 2-1.8 0-1.4-1.2-1.7-1.2-3 0-1 .8-1.7 1.9-1.7H17a4 4 0 0 0 4-4C21 6.6 17 3 12 3z"/><circle cx="7.5" cy="11" r="1"/><circle cx="10" cy="7" r="1"/><circle cx="15" cy="7.5" r="1"/>',
    'chart': '<path d="M4 20V10M10 20V4M16 20v-7M22 20H2"/>',
    'search': '<circle cx="11" cy="11" r="6.5"/><path d="M20 20l-4.2-4.2"/>',
    'users': '<circle cx="9" cy="8" r="3.5"/><path d="M2.5 20c.8-3.6 3.4-5.5 6.5-5.5s5.7 1.9 6.5 5.5M16 4.6a3.5 3.5 0 0 1 0 6.8M18.5 14.8c1.6.8 2.6 2.5 3 5.2"/>',
    'key': '<circle cx="8" cy="15" r="4"/><path d="M11 12l8-8M16 7l2 2M14 9l2 2"/>',
    'refresh': '<path d="M20 11a8 8 0 1 0-2.3 5.7M20 4v7h-7"/>',
    'layers': '<path d="M12 3l9 5-9 5-9-5z"/><path d="M3 13l9 5 9-5"/>',
    'calendar': '<rect x="3" y="5" width="18" height="16" rx="2"/><path d="M3 10h18M8 3v4M16 3v4"/>',
    'shield': '<path d="M12 3l8 3v6c0 4.5-3.4 8-8 9-4.6-1-8-4.5-8-9V6z"/><path d="M8.5 12l2.5 2.5 4.5-5"/>',
    'mega': '<path d="M3 10v4h4l6 4V6L7 10z"/><path d="M17 9a4 4 0 0 1 0 6"/>',
    'globe': '<circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3c2.5 2.6 3.8 5.6 3.8 9s-1.3 6.4-3.8 9c-2.5-2.6-3.8-5.6-3.8-9S9.5 5.6 12 3z"/>',
    'menu': '<path d="M4 7h16M4 12h16M4 17h16"/>',
    'mail': '<rect x="3" y="5" width="18" height="14" rx="2"/><path d="M3.5 6l8.5 7 8.5-7"/>',
    'clock': '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>',
}
BRAND = json.load(open(os.path.join(HERE, 'brandicons.json')))   # Simple Icons (CC0) paths and official colours
DARK_OK = {'notion': 'FFFFFF', 'razorpay': '3395FF'}               # brand marks too dark for a dark page

def brand(slug, mono=False, cls='bi'):
    b = BRAND[slug]; col = 'currentColor' if mono else '#' + DARK_OK.get(slug, b['hex'])
    return f'<svg class="{cls}" viewBox="0 0 24 24" fill="{col}" aria-hidden="true"><path d="{b["d"]}"/></svg>'

def icon(name, cls=''):
    if name.startswith('b:'):
        return brand(name[2:])
    return f'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"{(' class="' + cls + '"') if cls else ''}>{P[name]}</svg>'

def star_svg(uid='s', dark=False):
    main = '#0B0816' if dark else '#FFFFFF'
    g = lambda gid, col, x1, y1, x2, y2: (f'<linearGradient id="{gid}" gradientUnits="userSpaceOnUse" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}">'
        f'<stop offset="0" stop-color="{col}" stop-opacity="0"/><stop offset=".55" stop-color="{col}" stop-opacity=".9"/><stop offset="1" stop-color="{col}"/></linearGradient>')
    return (f'<svg viewBox="20.6 31.6 147.8 147.8" aria-hidden="true"><defs>{g(uid + "a", main, 28.3, 171.7, 121.6, 78.4)}{g(uid + "b", "#A95CFF", 69.3, 164.7, 121.6, 112.3)}'
            f'{g(uid + "c", "#7D18FC" if dark else "#B98AFF", 43.8, 122.2, 82.0, 84.0)}</defs><path d="{STAR["t0"]}" fill="url(#{uid}a)"/><path d="{STAR["t1"]}" fill="url(#{uid}b)"/>'
            f'<path d="{STAR["t2"]}" fill="url(#{uid}c)"/><path d="{STAR["s"]}" fill="{main}"/></svg>')


WORD = json.load(open(os.path.join(HERE, 'wordmark.json')))['paths']   # "nxtlvl social" from brands/nxtlvl/logo-white.svg
def wordmark_svg(label=False):
    lab = ' role="img" aria-label="Nxtlvl Social"' if label else ' aria-hidden="true"'
    return f'<svg class="lg-word" viewBox="118 24 313 54"{lab}><path d="{WORD[0][0]}" fill="#FFFFFF"/><path d="{WORD[1][0]}" fill="#D8BBFF"/></svg>'

def logo_html(uid='lg', by='by Nxtlvl AI'):
    """Nxtlvl Social logo: the shooting star on its violet gradient tile, the wordmark, and the company it belongs to."""
    return f'<span class="lg-tile">{star_svg(uid)}</span><span class="lg-stack">{wordmark_svg()}<span class="lg-by">{by}</span></span>'

# ---------------------------------------------------------------- shared blocks
NAV = [('/ai-marketing', 'Marketing'), ('/ai-automation', 'Automation'), ('/creative-studio', 'Creative'), ('/website-development', 'Websites'), ('/software-development', 'Software'), ('/industries', 'Industries'), ('/about', 'About')]
SERVICES = [  # url, name, short, icon, need
    ('/ai-marketing', 'AI Marketing', 'Social media management, campaigns, ads and SEO, planned with AI and run by strategists.', 'trend', 'marketing'),
    ('/ai-automation', 'AI Automation', 'WhatsApp and Instagram replies, lead capture and follow-ups that work around the clock.', 'flow', 'automation'),
    ('/creative-studio', 'Creative Studio', 'Shoots, reel and video editing, and graphic design that look like your brand.', 'camera', 'creative'),
    ('/website-development', 'Websites', 'Fast, SEO-ready websites and landing pages built to turn visitors into enquiries.', 'globe', 'website'),
    ('/software-development', 'Software Development', 'Custom web apps, dashboards, CRMs and AI tools built around how your business works.', 'code', 'software'),
]

def header(active):
    links = ''.join(f'<a href="{u}"' + (' aria-current="page"' if u == active else '') + f'>{t}</a>' for u, t in NAV)
    mlinks = ''.join(f'<a href="{u}">{t}</a>' for u, t in NAV + [('/technology', 'Technology'), ('/guides', 'Guides'), ('/contact', 'Contact')])
    return f'''<a class="skip" href="#main">Skip to content</a>
<header class="bar frame" style="max-width:none">
  <div class="in">
    <a class="logo" href="/" aria-label="Nxtlvl Social by Nxtlvl AI, home">{logo_html("lg")}</a>
    <nav class="menu" aria-label="Main">{links}</nav>
    <span class="sp"></span>
    <a class="btn btn-primary hide-m" href="/contact">Book a free call</a>
    <button class="burger" type="button" aria-label="Menu" aria-expanded="false" aria-controls="mob">{icon("menu")}</button>
  </div>
  <div class="mob" id="mob" hidden><nav aria-label="Mobile">{mlinks}<a class="btn btn-primary" href="/contact">Book a free call</a></nav></div>
</header>'''

def footer():
    svc = ''.join(f'<li><a href="{u}">{n}</a></li>' for u, n, *_ in SERVICES)
    social = ''.join(f'<li><a href="{u}" rel="me noopener" target="_blank">{e(t.split(" · ")[1])}</a></li>' for t, u in INSTAGRAM)
    ind = ''.join(f'<li><a href="/industries/{x["slug"]}">{e(x["name"])}</a></li>' for x in INDUSTRIES)
    return f'''<footer class="frame">
  <div class="fcols">
    <div class="brand-f"><a class="logo" href="/" aria-label="Nxtlvl Social by Nxtlvl AI Private Limited, home">{logo_html("fl", "by Nxtlvl AI Private Limited")}</a><p>A DPIIT-recognised AI startup from New Delhi. Six AI agents and a senior team run your marketing, automation, creative, websites and software on one monthly plan.</p></div>
    <div><h2>Services</h2><ul>{svc}</ul></div>
    <div><h2>Industries</h2><ul>{ind}<li><a href="/industries">All industries</a></li></ul></div>
    <div><h2>Company</h2><ul><li><a href="/technology">Technology</a></li><li><a href="/about">About</a></li><li><a href="/guides">Guides</a></li><li><a href="/contact">Contact</a></li><li><a href="/privacy">Privacy</a></li><li><a href="/terms">Terms</a></li><li><a href="/refund-policy">Refunds and cancellation</a></li></ul></div>
    <div><h2>Reach us</h2><ul><li><a href="mailto:{EMAIL}">{EMAIL}</a></li>{social}<li><address><a href="{MAPS}" rel="noopener" target="_blank">DLF Prime Tower, Okhla Phase I, New Delhi 110020</a></address></li></ul></div>
  </div>
  <div class="bigmark" aria-hidden="true"><span class="word">{wordmark_svg()}</span></div>
  {legal_line()}
  <div class="legal"><span>© 2026 {e(LEGAL_NAME)} · DPIIT-recognised AI startup, New Delhi, India</span><span>AI agents do the drafts. People check the work.</span></div>
</footer>'''

def faq_block(items, title='Questions, answered'):
    bands = ''.join(f'<div class="band"><h3>{e(q)}</h3><div class="a">{"".join(f"<p>{x}</p>" for x in a)}</div></div>' for q, a in items)
    return f'''<section class="faq frame" id="faq" aria-labelledby="faq-h" data-sec><div class="wrapq">
  <div class="h" data-rise><img class="faq-mascot" src="/img/pose-think.webp" width="360" height="549" alt="" loading="lazy" decoding="async"><h2 id="faq-h">{title}</h2><p class="soft">Anything we missed? Ask us, and a person replies within one business day.</p><div class="btns"><a class="btn btn-light" href="/contact">Ask a question</a></div></div>
  <div class="list">{bands}</div></div></section>'''

def faq_schema(items):
    strip = lambda s: html.unescape(re.sub(r'<[^>]+>', '', s))
    return {'@type': 'FAQPage', 'mainEntity': [{'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': ' '.join(strip(x) for x in a)}} for q, a in items]}

NEEDS = [('unsure', 'Not sure yet, help me choose'), ('marketing', 'AI Marketing'), ('automation', 'AI Automation'), ('creative', 'Creative Studio: shoots, edits, design'), ('website', 'Website development'), ('software', 'Custom software development'), ('platform', 'Early access: growth platform')]
def contact_form(heading_id='book-h'):
    opts = ''.join(f'<option value="{v}">{e(l)}</option>' for v, l in NEEDS)
    return f'''<form class="book" novalidate aria-labelledby="{heading_id}">
  <div class="f"><label for="name">Your name</label><input id="name" name="name" autocomplete="name" required placeholder="Full name"></div>
  <div class="f"><label for="business">Business</label><input id="business" name="business" autocomplete="organization" placeholder="Brand or company"></div>
  <div class="f full"><label for="email">Work email</label><input id="email" name="email" type="email" autocomplete="email" required placeholder="you@company.com"></div>
  <div class="f full"><label for="need">What do you need?</label><select id="need" name="need">{opts}</select></div>
  <div class="f full"><label for="message">Tell us about your goals</label><textarea id="message" name="message" placeholder="What you sell, who you sell to, and what growth looks like for you."></textarea></div>
  <div class="hp" aria-hidden="true"><label for="website">Website</label><input id="website" name="website" tabindex="-1" autocomplete="off"></div>
  <div class="form-msg" role="status" hidden></div>
  <div class="f full"><button class="btn btn-primary" type="submit">Book my free call</button></div>
  <p class="form-note">We reply within one business day. Prefer email? Write to <a class="link" href="mailto:{EMAIL}">{EMAIL}</a>.</p>
</form>'''

def close_row(title='Ready to meet your AI growth team?', sub='Book a free 20-minute call. We look at your brand, channels and goals, then send a written scope and quote you can keep and compare, whether or not you work with us.'):
    return f'''<section class="sec frame" data-sec aria-labelledby="close-h"><div class="close" data-rise>
  <img class="close-mascot" src="/img/pose-celebrate.webp" width="360" height="432" alt="" loading="lazy" decoding="async">
  <h2 id="close-h">{title}</h2><p>{sub}</p>
  <form action="/contact" method="get" aria-label="Start with your email"><label class="sr" for="close-email">Work email</label><input id="close-email" name="email" type="email" placeholder="you@company.com" autocomplete="email"><input type="hidden" name="need" value="unsure"><button class="btn btn-primary" type="submit">Book a free call {icon("arrow")}</button></form>
</div></section>'''

ORG = {
    '@type': 'Organization', '@id': f'{SITE}/#org', 'name': 'Nxtlvl Social', 'alternateName': ['Next Level Social', 'Nxtlvl', 'Nxtlvl AI', 'Nxtlvlsocial.AI'],
    'url': f'{SITE}/', 'logo': f'{SITE}/icon-512.png', 'image': f'{SITE}/og-image.png', 'email': EMAIL,
    'description': ENTITY,
    'disambiguatingDescription': 'An AI startup, not a traditional agency: six AI agents with human review deliver marketing, automation, creative, websites and software on a monthly plan.',
    'slogan': 'Better output. Lower cost.', 'areaServed': AREA,
    'contactPoint': {'@type': 'ContactPoint', 'contactType': 'sales', 'email': EMAIL, 'areaServed': 'IN', 'availableLanguage': ['English', 'Hindi']},
    'sameAs': [u for _, u in INSTAGRAM],
    'legalName': COMPANY['name'], 'foundingDate': COMPANY['incorporated'],
    'hasCredential': {'@type': 'EducationalOccupationalCredential', 'name': 'Startup recognition (Startup India)', 'credentialCategory': 'Government recognition',
                      'recognizedBy': {'@type': 'GovernmentOrganization', 'name': 'Department for Promotion of Industry and Internal Trade (DPIIT), Government of India',
                                       'url': 'https://www.startupindia.gov.in/'}},
    'identifier': {'@type': 'PropertyValue', 'propertyID': 'CIN', 'value': COMPANY['cin']},
    'address': {'@type': 'PostalAddress', 'streetAddress': COMPANY['street'], 'addressLocality': COMPANY['locality'], 'addressRegion': COMPANY['region'],
                'postalCode': COMPANY['postcode'], 'addressCountry': 'IN'},
    'founder': [{'@type': 'Person', '@id': f'{SITE}/about#{n.split()[0].lower()}', 'name': n, 'jobTitle': jt} for n, _, jt in FOUNDERS],
    'employee': [{'@type': 'Person', '@id': f'{SITE}/about#{n.split()[0].lower()}', 'name': n, 'jobTitle': jt} for n, _, jt in TEAM],
    'brand': {'@type': 'Brand', 'name': 'Nxtlvl Social'},
    'knowsAbout': ['AI agents', 'AI marketing', 'Social media management', 'Performance marketing', 'Search engine optimisation', 'Answer engine optimisation',
                   'Marketing automation', 'WhatsApp automation', 'Instagram DM automation', 'Lead generation', 'Video editing', 'Product photography', 'Graphic design', 'Website development',
                   'Custom software development', 'AI integration'],
    'hasOfferCatalog': {'@type': 'OfferCatalog', 'name': 'What a Nxtlvl Social plan can cover', 'itemListElement': [
        {'@type': 'Offer', 'itemOffered': {'@type': 'Service', 'name': n, 'url': SITE + u, 'description': s}} for u, n, s, *_ in SERVICES]},
}
WEBSITE = {'@type': 'WebSite', '@id': f'{SITE}/#website', 'url': f'{SITE}/', 'name': 'Nxtlvl Social', 'publisher': {'@id': f'{SITE}/#org'}, 'inLanguage': 'en-IN'}

def page(path, title, desc, body, active='', crumbs=None, extra_schema=(), noindex=False, page_type='WebPage', og_image='/og-image.png', og_type='website', modified=None, published=None):
    url = SITE + (path if path != '/index' else '/')
    modified = modified or UPDATED
    LASTMOD['/' if path == '/index' else path] = modified
    # Demo panels carry made-up example figures; data-nosnippet keeps search engines from quoting them as claims.
    body = re.sub(r'(\sdata-ui)(?=[\s>])', r'\1 data-nosnippet', body)
    art_meta = (f'\n<meta property="article:published_time" content="{published or modified}">\n<meta property="article:modified_time" content="{modified}">'
                if og_type == 'article' else '')
    graph = [ORG, WEBSITE, {'@type': page_type, '@id': url + '#page', 'url': url, 'name': title, 'description': desc, 'isPartOf': {'@id': f'{SITE}/#website'},
             'about': {'@id': f'{SITE}/#org'}, 'inLanguage': 'en-IN', 'dateModified': modified}]
    if crumbs:
        graph.append({'@type': 'BreadcrumbList', 'itemListElement': [{'@type': 'ListItem', 'position': i + 1, 'name': n, 'item': SITE + u} for i, (u, n) in enumerate(crumbs)]})
    graph += list(extra_schema)
    ld = json.dumps({'@context': 'https://schema.org', '@graph': graph}, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/')
    return f'''<!doctype html>
<html lang="en-IN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
{'<meta name="robots" content="noindex">' if noindex else f'<link rel="canonical" href="{url}">'}
<meta name="theme-color" content="#0B0B0F">
<meta property="og:type" content="{og_type}">{art_meta}
<meta property="og:site_name" content="Nxtlvl Social">
<meta property="og:locale" content="en_IN">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{SITE}{og_image}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="icon" href="/favicon-48.png" sizes="48x48" type="image/png">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<link rel="manifest" href="/site.webmanifest">
<link rel="preload" href="/fonts/bricolage-variable.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="/fonts/satoshi-400.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/site.css?v={UPDATED}">
<script type="application/ld+json">{ld}</script>
</head>
<body>
{header(active)}
<main id="main">
{body}
</main>
{footer()}
<script src="/site.js?v={UPDATED}" defer></script>{ANALYTICS_TAG}
</body>
</html>
'''

def crumbs_html(crumbs):
    out = []
    for i, (u, n) in enumerate(crumbs):
        out.append(f'<a href="{u}">{n}</a>' if i < len(crumbs) - 1 else f'<span aria-current="page">{n}</span>')
    return '<nav class="crumbs" aria-label="Breadcrumb">' + '<span aria-hidden="true">/</span>'.join(out) + '</nav>'

# ---------------------------------------------------------------- home
AGENCY_FAQ = ('Is Nxtlvl Social a marketing agency?', ['No. Nxtlvl Social is an AI startup from New Delhi. Its company, Nxtlvl AI Private Limited, is recognised as a startup by DPIIT, Government of India. It delivers what a digital marketing agency delivers: social media, Meta and Google Ads, SEO, WhatsApp and Instagram automation, creative, websites and software. The difference is who does the work: six AI agents do the research, drafts, first replies and reports, and a senior team checks the work. If you are comparing AI marketing agencies in India, compare us on the same written list of deliverables. <a href="/guides/agency-vs-in-house-vs-ai-team">Agency, in-house or an AI team: the full comparison</a>.'])
COST_FAQ = ('How does it cost less than an agency?', ['Agencies charge for people\'s hours. Our AI agents do the hours-heavy part (research, first drafts, first replies and reports), so the same scope needs fewer paid hours and you pay mostly for a senior team\'s judgement. Your quote comes in writing after a free 20-minute call, so you can compare it line by line with an agency quote or the cost of a hire.'])
HOME_FAQ = [
    ('What is Nxtlvl Social?', ['Nxtlvl Social is an AI startup from New Delhi, India, a brand of Nxtlvl AI Private Limited, which is recognised as a startup by DPIIT, Government of India. Six specialist AI agents and a small senior team run marketing, WhatsApp and Instagram automation, creative production, websites and custom software for businesses on one monthly plan. The agents do the research, first drafts, first replies and reports. People set the strategy, direct the creative work and check content, campaigns and reports before they go out.']),
    AGENCY_FAQ, COST_FAQ,
    ('What can a plan include?', ['Plans are built from five parts: <a href="/ai-marketing">AI marketing</a> (social media management, campaigns, ads, SEO and being named by AI assistants), <a href="/ai-automation">AI automation</a> (WhatsApp and Instagram DM flows, lead capture, a CRM to track every enquiry, and follow-ups), the <a href="/creative-studio">creative studio</a> (shoots, reel and video editing, graphic design), <a href="/website-development">website development</a> and <a href="/software-development">custom software development</a> (web apps, dashboards, CRMs and AI tools). You choose what you need, and we scope it with you on a free call.']),
    ('How does the monthly plan work?', ['Each plan has a written monthly scope and one point of contact. There is no long contract: you can change the scope, pause or stop at the end of any billing month. Pricing depends on the scope, so we send a written quote after a free 20-minute call, before any work starts.']),
    ('Where do you work?', ['Our registered office is in Okhla, New Delhi, and the team works remote-first. We work with businesses across Delhi NCR (Delhi, Gurugram, Noida, Ghaziabad and Faridabad), anywhere else in India, and abroad. Shoots are arranged on location when a project needs them.']),
    ('Who owns the content and accounts?', ['You do, once the work is paid for. Final files, source files, ad accounts and any systems we set up belong to your business.']),
]

FRAG = {
    'ads': '<div class="frag" data-ui><div class="fbox"><div class="fhead">Meta lead ads <small>Example · last 30 days</small></div><div class="kv3"><div><span>Spend</span><b>₹18,000</b></div><div><span>Leads</span><b>142</b></div><div><span>Per lead</span><b>₹127</b></div></div><div class="fhead"><span class="pillx ok">Optimised Tuesday</span><small>3 creatives in rotation</small></div></div></div>',
    'flow': '<div class="frag" data-ui><div class="fbox"><div class="fhead">Flow: price enquiry <small>Live</small></div><div class="flow"><div>New DM: "price?" <small>trigger</small></div><div>Ask budget and area <small>2 questions</small></div><div class="hot">Qualified lead <small>tagged hot</small></div><div>Owner notified <small>WhatsApp</small></div></div></div></div>',
    'reel': '<div class="frag" data-ui><div class="fbox"><div class="fhead">Reel · festive offer <small>0:28</small></div><div class="tl">\n        <div class="row">Video<div class="lane"><i class="d" style="flex:3"></i><i class="d" style="flex:2"></i><i class="d" style="flex:4"></i><i class="d" style="flex:2"></i></div></div>\n        <div class="row">Text<div class="lane"><i class="v" style="flex:2"></i><i class="l" style="flex:1"></i><i class="v" style="flex:3"></i><i class="l" style="flex:1"></i><i class="v" style="flex:4"></i></div></div>\n        <div class="row">Audio<div class="lane"><i style="flex:11"></i></div></div></div><div class="fhead"><span class="pillx v">Ready for review</span><small>Hook B approved</small></div></div></div>',
    'web': '<div class="frag" data-ui><div class="fbox"><div class="score"><b>98</b><div><div class="fhead">Performance</div><small class="soft">Mobile, landing page</small></div></div><div class="check"><div>Mobile-first layout<em>Pass</em></div><div>Schema markup<em>Pass</em></div><div>Enquiry form to WhatsApp<em>Pass</em></div></div></div></div>',
    'seo': '<div class="frag" data-ui><div class="fbox"><div class="fhead">Search readiness <small>Example · monthly check</small></div><div class="check"><div>Pages indexed on Google<em>7 of 7</em></div><div>Questions answered on page<em>36</em></div><div>Facts file for AI crawlers<em>Live</em></div></div></div></div>',
    'report': '<div class="frag" data-ui><div class="fbox"><div class="fhead">Leads by week <small>Example · 114 total</small></div><div class="bars" role="img" aria-label="Leads rising from 18 to 39 per week"><i style="height:46%"></i><i style="height:67%"></i><i style="height:79%"></i><i style="height:100%"></i></div><div class="fhead"><small>Week 1: 18</small><small>Week 4: 39</small></div></div></div>',
}

COLLABS = [('Klap', 'klap-mark.svg'), ('Creedom AI', 'creedom.webp'), ('YepAPI', 'yepapi-mark.svg'), ('FavStash', 'favstash.webp')]   # brand collaborations on @ai.nxtlvl (story highlights)
# Brands we have worked with: client work and creator collaborations on @ai.nxtlvl (the heading says both, so the strip does not read as a client list).
# (name, file in /img/clients/, width, height, 'full' for a logo that already carries the name, 'mark' for a symbol shown beside the name)
LOGOS = [('iamlemon', 'iamlemon.webp', 197, 96, 'full'), ('Coursera', 'coursera.svg', 24, 24, 'mark'), ('The Burger Club', 'burger-club.webp', 112, 102, 'mark'),
         ('Klap', 'klap.svg', 270, 108, 'full'), ('Creedom AI', 'creedom.webp', 96, 96, 'mark'), ('YepAPI', 'yepapi.svg', 756, 250, 'full'),
         ('FavStash', 'favstash.webp', 96, 96, 'mark')]
def logo_item(name, src, w, h, kind, hidden=False):
    alt = '' if hidden or kind == 'mark' else e(name)
    img = f'<img src="/img/clients/{src}" width="{w}" height="{h}" alt="{alt}" loading="lazy" decoding="async">'
    return f'<li class="cl-{kind}">{img}' + (f'<span>{e(name)}</span>' if kind == 'mark' else '') + '</li>'
def trust_strip():
    names = ', '.join(n for n, *_ in LOGOS)
    a = ''.join(logo_item(*l) for l in LOGOS); b = ''.join(logo_item(*l, hidden=True) for l in LOGOS)
    return f'''<section class="frame trust" data-sec aria-labelledby="trust-h">
  <h2 id="trust-h" data-rise>Brands we have made content with: client work and collaborations on our page @ai.nxtlvl</h2>
  <div class="cl-track" data-rise><ul class="cl" aria-label="{names}">{a}</ul><ul class="cl" aria-hidden="true">{b}</ul></div>
</section>'''
VERIFIED = '<svg class="ig-tick" viewBox="0 0 24 24" aria-label="Verified"><path fill="#0095F6" d="M12 1.5l2.4 1.8 3-.2 1 2.8 2.6 1.6-.6 2.9 1.4 2.6-2 2.2v3l-2.9.8-1.6 2.5-2.9-.7-2.4 1.8-2.4-1.8-2.9.7-1.6-2.5-2.9-.8v-3l-2-2.2 1.4-2.6-.6-2.9 2.6-1.6 1-2.8 3 .2z"/><path d="M8 12.2l2.7 2.7L16.2 9.4" fill="none" stroke="#fff" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg>'

def ig_card():
    """The @ai.nxtlvl profile as live HTML (numbers as of the date shown), instead of a screenshot that goes stale."""
    hl = ''.join(f'<li><span><img src="/img/clients/{f}" width="40" height="40" alt="" loading="lazy" decoding="async"></span>{e(n)}</li>' for n, f in COLLABS)
    return f'''<div class="tile igcard" data-rise>
      <div class="ig-top"><span class="ig-av" aria-hidden="true">{star_svg("ig")}</span>
        <div class="ig-id"><p class="ig-name">ai.nxtlvl {VERIFIED}</p><p class="ig-sub">Nxtlvl.ai · by Shubhjeet Singh</p>
          <ul class="ig-stats"><li><b>42</b> posts</li><li><b>13.7K</b> followers</li><li><b>21</b> following</li></ul></div></div>
      <p class="ig-bio">Discover the world of AI.<br>Tools · Automation · Innovation</p>
      <p class="small soft" style="margin-top:18px">Brand collaborations</p><ul class="ig-hl">{hl}</ul>
      <p class="over">Profile figures as of December 2026. <a href="https://www.instagram.com/ai.nxtlvl/" rel="noopener" target="_blank">See the page</a></p>
    </div>'''

WORK = [dict(name='iamlemon', video='work-iamlemon', logo=('/img/clients/iamlemon.webp', 197, 96), kind='Launch reel · 0:28 · 9:16',
             title='Website launch reel for iamlemon',
             text='A face-to-camera announcement of the new iamlemon website, a backpack brand for kids. We cut the talking head tight, set word-by-word captions in the brand\'s red and yellow, '
                  'dropped in the website and the backpack range as screen inserts, and closed on a branded card with the waitlist offer.',
             chips=['Talking-head edit', 'Kinetic captions', 'Screen inserts', 'Motion graphics', 'Branded end card'])]

def work_section():
    items = ''
    for w in WORK:
        if not os.path.exists(os.path.join(VIDEO_DIR, w['video'] + '.mp4')):
            continue
        src, lw, lh = w['logo']
        chips = ''.join(f'<li>{e(c)}</li>' for c in w['chips'])
        items += f'''<div class="work">
    <figure class="reel" data-rise><video data-autoplay muted loop playsinline preload="none" poster="/video/{w["video"]}.jpg" aria-label="{e(w["title"])}, edited by Nxtlvl Social"><source src="/video/{w["video"]}.mp4" type="video/mp4"></video>
      <button class="snd" type="button" aria-pressed="false"><span class="sr">Sound</span>{icon("mega")}</button></figure>
    <div class="work-copy" data-rise><img class="wl" src="{src}" width="{lw}" height="{lh}" alt="{e(w["name"])} logo" loading="lazy">
      <p class="tag">{w["kind"]}</p><h3>{e(w["title"])}</h3><p class="soft">{e(w["text"])}</p><ul class="wchips">{chips}</ul>
      <div class="btns"><a class="btn btn-primary" href="/creative-studio">Creative Studio {icon("arrow")}</a></div></div>
  </div>'''
    if not items:
        return ''
    return f'''<section class="sec frame" id="work" data-sec aria-labelledby="work-h">
  <div class="sec-head"><h2 id="work-h" data-rise>Recent edits</h2><p class="soft" data-rise>Reels, motion graphics and launches for the brands we work with.</p></div>
  {items}
</section>'''

FRAG['app'] = ('<div class="frag" data-ui><div class="fbox"><div class="fhead">Operations dashboard <small>Example · today</small></div><div class="kv3"><div><span>Bookings</span><b>38</b></div>'
               '<div><span>To approve</span><b>4</b></div><div><span>Reply time</span><b>6 min</b></div></div><div class="fhead"><span class="pillx ok">Synced with WhatsApp</span><small>Razorpay · Sheets</small></div></div></div>')
FRAG['ship'] = ('<div class="frag" data-ui><div class="fbox"><div class="fhead">Release 1.4 <small>Example · client portal</small></div><div class="check"><div>Automated tests<em>128 of 128</em></div>'
                '<div>Security and speed checks<em>Pass</em></div><div>Approved by the client<em>Yes</em></div></div></div></div>')

# The five services on the home page: url, icon, name, line, items
SVC5 = [('/ai-marketing', 'mega', 'AI Marketing', 'Campaigns and content planned on research and optimised every week.', ['Social media management', 'Meta and Google Ads', 'SEO and AEO', 'Content calendar']),
        ('/ai-automation', 'bolt', 'AI Automation', 'Replies, lead capture and follow-ups that run around the clock.', ['WhatsApp automation', 'Instagram DM automation', 'Lead capture and CRM', 'Bookings and reminders']),
        ('/creative-studio', 'film', 'Creative Studio', 'Shoots, edits and design that look like your brand.', ['Reels and video editing', 'Product and brand shoots', 'Graphic design', 'Brand identity']),
        ('/website-development', 'globe', 'Websites', 'Fast sites and landing pages that rank and turn visitors into enquiries.', ['Websites and landing pages', 'Built for Google and AI search', 'Enquiry and WhatsApp forms', 'Hosting and updates']),
        ('/software-development', 'code', 'Software Development', 'Custom web apps, dashboards, CRMs and AI tools, built around how you work.', ['Web apps and portals', 'CRMs and booking systems', 'AI tools on your data', 'Integrations and APIs'])]

# The relay: one agent between four channels and the work it does. Each scenario: source, what it says, then four results.
RELAY = [('b:instagram', 'Instagram DM', '"Price for the 2 BHK?"', [('chat', 'Replied in your voice', 'In seconds'), ('users', 'Lead qualified', 'Budget, area, timeline'), ('b:googlesheets', 'Saved to your CRM', 'Sheets, HubSpot or Zoho'), ('b:whatsapp', 'Owner notified', 'Hot lead, call today')]),
         ('b:whatsapp', 'WhatsApp', '"Table for 4 tonight?"', [('chat', 'Replied in your voice', 'In seconds'), ('calendar', 'Table booked', 'Tonight, 9:00 pm, 4 guests'), ('clock', 'Reminder scheduled', 'Two hours before'), ('b:googlesheets', 'Saved to your CRM', 'Guest added to the list')]),
         ('globe', 'Website form', '"Quote for a new logo"', [('chat', 'Replied with next steps', 'Within a minute'), ('pen', 'Brief collected', 'Style, budget, deadline'), ('calendar', 'Call booked', 'Thursday, 4:00 pm'), ('refresh', 'Follow-up set', 'In 24 h if no reply')]),
         ('b:meta', 'Meta lead ad', 'Rahul · 2 BHK · Noida', [('b:whatsapp', 'WhatsApp sent', 'Within a minute'), ('users', 'Lead qualified', 'Ready to visit this week'), ('calendar', 'Site visit booked', 'Saturday, 11:00 am'), ('mail', 'Team notified', 'With the full brief')])]

def relay_html():
    srcs = ''.join(f'<button type="button" class="rl-s" data-src="{i}" aria-pressed="{"true" if i == 0 else "false"}"><i>{icon(ic)}</i><span><b>{n}</b><small>{e(say)}</small></span></button>' for i, (ic, n, say, _) in enumerate(RELAY))
    outs = lambda res: ''.join(f'<li><i>{icon(ic)}</i><span><b>{t}</b><small>{d}</small></span><em aria-hidden="true">{icon("check")}</em></li>' for ic, t, d in res)
    data = json.dumps([outs(r) for *_, r in RELAY]).replace("'", '&#39;')
    return f'''<div class="relay" data-relay data-nosnippet data-rise data-scen='{data}'>
    <svg class="rl-wires" aria-hidden="true"><defs><linearGradient id="rlg" x1="0" x2="1"><stop offset="0" stop-color="#A95CFF"/><stop offset="1" stop-color="#5BE3FF"/></linearGradient></defs></svg>
    <div class="rl-src" role="group" aria-label="Channels: pick one to see what happens">{srcs}</div>
    <div class="rl-core" data-rl-core><img src="/img/pin-nextyy.webp" width="96" height="96" alt="" loading="lazy" decoding="async"><b>Reply Agent</b><small data-rl-say>Reads, replies, qualifies</small><span class="rl-lat">replies in <b>seconds</b></span></div>
    <div class="rl-out-w"><p class="rl-h">What happens next (example)</p><ol class="rl-out" data-rl-out aria-live="polite">{outs(RELAY[0][3])}</ol></div>
    <div class="rl-foot"><span><b>24/7</b> replies</span><span><b>Every</b> lead logged</span><span><b>1 tap</b> human handover</span><span class="rl-count">Example: handled today <b data-handled>1,284</b></span></div>
  </div>'''

def home():
    a = icon('arrow')
    GUIDE_CARDS = guide_cards(['social-media-management-cost-india', 'business-automation-what-to-automate-first', 'get-recommended-by-chatgpt-and-ai-search'])
    feed0 = [('pen', 'Content Agent', 'Drafted 3 hooks for the festive reel', 'now'), ('b:instagram', 'Reply Agent', 'Answered "price?" on Instagram in seconds', '1m'),
             ('mega', 'Ads Agent', 'Shifted ₹2,000 to the better creative', '3m'), ('film', 'Edit Agent', 'Reel v2 ready: 0:28, captions on', '6m'), ('b:meta', 'Meta lead ad', 'New lead: Rahul, 2 BHK, Noida, call today', '8m'), ('b:whatsapp', 'Automation', 'Hot lead sent to the owner on WhatsApp', '9m')]
    feed = ''.join(f'<div class="row-f"><span class="av">{icon(i)}</span><div><b>{w}</b><small>{t}</small></div><em>{m}</em></div>' for i, w, t, m in feed0)
    agents_nav = [('Content Agent', True), ('Reply Agent', False), ('Ads Agent', False), ('Edit Agent', True), ('SEO Agent', False), ('Report Agent', False)]
    nav_ag = ''.join(f'<span class="ag">{n}<i class="{"busy" if b else ""}"></i></span>' for n, b in agents_nav)
    tools = [('whatsapp', 'WhatsApp'), ('instagram', 'Instagram'), ('meta', 'Meta Ads'), ('facebook', 'Facebook'), ('googleads', 'Google Ads'), ('youtube', 'YouTube'),
             ('google', 'Google Search'), ('googlemaps', 'Google Business'), ('shopify', 'Shopify'), ('googlesheets', 'Google Sheets'), ('hubspot', 'HubSpot'),
             ('razorpay', 'Razorpay'), ('zapier', 'Zapier'), ('googlegemini', 'Gemini')]
    mq = ''.join(f'<span role="listitem">{brand(b, mono=True)}{t}</span>' for b, t in tools)
    tools_txt = ', '.join(t for _, t in tools)
    SVC_HTML = ''.join(f'''<article class="svc"><span class="svc-ic" aria-hidden="true">{icon(ic)}</span>
      <h3><a href="{u}">{t}</a></h3><p>{d}</p><ul>{"".join(f"<li>{x}</li>" for x in li)}</ul><span class="svc-go" aria-hidden="true">Explore {icon("arrow")}</span>
    </article>''' for u, ic, t, d, li in SVC5)
    old = [('Social media agency', '₹30,000 to ₹1,50,000 a month'), ('Ads manager', '10 to 20% of ad spend, or from ₹10,000 a month'), ('Editor and shoots', '₹8,000 to ₹30,000 a shoot day'),
           ('Automation setup', '₹40,000 to ₹2,50,000 once'), ('Website or software build', '₹25,000 to ₹12 lakh once')]
    new = [('6 AI agents', 'Research, drafts, replies and reports'), ('A senior team', 'Strategy, editing, design and code'), ('One strategist', 'Your single point of contact'),
           ('One monthly report', 'Every channel, in plain words'), ('No long contract', 'Cancel at the end of any month')]
    rows = lambda items: ''.join(f'<li><b>{t}</b><span>{d}</span></li>' for t, d in items)
    body = f'''
<section class="hero" data-sec aria-labelledby="hero-h">
  <div class="frame hero-in">
   <div class="hero-copy">
    <p class="eyebrow" data-rise>DPIIT-recognised AI startup · New Delhi</p>
    <h1 id="hero-h" data-rise><span>Better output.</span> <span>Lower cost.</span></h1>
    <p class="lead" data-rise>Six AI agents and a small senior team run your marketing, WhatsApp replies, creative, website and software on one monthly plan.</p>
    <div class="btns" data-rise><a class="btn btn-primary" href="/contact">Book a free call {a}</a><a class="btn btn-ghost" href="#equation">Compare the cost</a></div>
    <p class="hero-note" data-rise><span>Cancel at the end of any month</span><span>A person checks the work</span><span>You own everything</span></p>
   </div>
   <div class="stage" data-stage data-nosnippet data-rise><div class="stage-in" aria-hidden="true">
    <div class="stage-floor"></div>
    <div class="stage-shadow"></div>
    <img class="stage-mascot" src="/img/mascot.webp" width="480" height="582" alt="" fetchpriority="high" decoding="async">
    <div class="card3d k1">{brand("whatsapp")}<div><b>Table for 4 booked</b><small>WhatsApp, 11:43 pm</small></div></div>
    <div class="card3d k2">{brand("meta")}<div><b>New lead from Meta ads</b><small>Sent to the owner</small></div></div>
    <div class="card3d k3">{brand("instagram")}<div><b>"Price?" answered in seconds</b><small>Reply Agent</small></div></div>
   </div><p class="stage-l">Nextyy, our mascot, with example agent activity</p></div>
  </div>
</section>

<section class="sec frame" id="equation" data-sec aria-labelledby="eq-h">
  <div class="sec-head center"><h2 id="eq-h" data-rise>Five invoices, or one plan</h2>
    <p class="soft" data-rise>Hiring separately means an agency, an ads manager, an editor, an automation setup and a developer. Here is what that usually costs in India, and what changes when AI agents do the hours-heavy work.</p></div>
  <div class="eq" data-rise>
    <div class="eq-col old"><h3>The usual way</h3><ul>{rows(old)}</ul>
      <p class="eq-total"><b>5 vendors, 5 invoices</b><span>From about ₹48,000 a month, plus setup fees</span></p></div>
    <div class="eq-col new"><h3>The Nxtlvl way</h3><ul>{rows(new)}</ul>
      <p class="eq-total win"><b>1 plan, 1 invoice</b><span>Built to cost less. Quoted in writing, so you can compare.</span></p></div>
    <div class="eq-why">
      <div><h3>Why it costs less</h3><p>Agencies charge for people's hours. Nxtlvl Social's AI agents do the hours-heavy part: research, first drafts, first replies and reports. The same scope needs fewer paid hours, so you pay mostly for a senior team's judgement.</p></div>
      <div><h3>Why the output is better</h3><p>Replies go out in seconds, at any hour. A first draft takes minutes, so there is time to revise it before anything goes out. A strategist, editor or designer checks content, ads and reports before they reach you.</p></div>
    </div>
    <p class="eq-src">The usual-way figures are typical 2026 rates in India, from our guides to <a href="/guides/social-media-management-cost-india">social media management costs</a> and <a href="/guides/custom-software-development-cost-india">custom software costs</a>. ₹48,000 is the lowest agency retainer (₹30,000) plus the lowest ads fee (₹10,000) plus one shoot day (₹8,000). Your own plan is quoted in writing after a free 20-minute call. <a href="/guides/agency-vs-in-house-vs-ai-team">Agency, in-house or an AI team: the full comparison</a>.</p>
  </div>
</section>

{trust_strip()}
{work_section()}

<section class="sec frame" id="services" data-sec aria-labelledby="eng-h">
  <div class="sec-head"><h2 id="eng-h" data-rise>Five jobs you would hire five vendors for</h2>
    <p class="soft" data-rise>Pick what your business needs this quarter. You get one plan and one strategist, and a single monthly report covers everything.</p></div>
  <div class="svcs" data-rise>{SVC_HTML}</div>
</section>

<section class="sec frame" id="workspace" data-sec aria-labelledby="ws-h">
  <div class="sec-head center"><h2 id="ws-h" data-rise>Watch the agents work</h2>
    <p class="soft" data-rise>Agents draft, reply, run ads and log leads. Your strategist checks content, ads and reports before they go out.</p></div>
    <div class="console" data-ui data-rise role="img" aria-label="Example Nxtlvl workspace: AI agents drafting hooks, replying to messages, optimising ads and editing reels, with live counters and a WhatsApp booking.">
      <div class="c-top"><span class="dots"><i></i><i></i><i></i></span><b>Example workspace</b><span class="hide-s">· Café Aroma</span><span class="sp"></span><span class="live">Agents running</span></div>
      <div class="c-body">
        <div class="c-nav"><span class="on">{icon("chart")} Overview</span><span>{icon("pen")} Content</span><span>{icon("mega")} Campaigns</span><span>{icon("flow")} Automations</span><span>{icon("users")} Leads</span><small>Agents</small>{nav_ag}</div>
        <div class="c-main">
          <div class="stats"><div class="stat"><span>Tasks done today <em class="delta">+18%</em></span><b data-tick="128">128</b><svg class="mini" viewBox="0 0 80 24" preserveAspectRatio="none" aria-hidden="true"><path d="M0 20 C10 18 16 14 26 15 S42 8 52 9 S70 3 80 2"/></svg><small>by agents and team</small></div><div class="stat"><span>Messages answered <em class="delta">+9%</em></span><b data-tick="47">47</b><svg class="mini" viewBox="0 0 80 24" preserveAspectRatio="none" aria-hidden="true"><path d="M0 18 C12 19 18 12 28 13 S44 15 54 9 S72 6 80 4"/></svg><small>24/7, in seconds</small></div><div class="stat"><span>Leads this week <em class="delta">+24%</em></span><b data-tick="39">39</b><svg class="mini" viewBox="0 0 80 24" preserveAspectRatio="none" aria-hidden="true"><path d="M0 21 C10 20 18 17 28 16 S46 10 56 8 S72 5 80 1"/></svg><small>all logged</small></div></div>
          <div class="feed"><h4>Live activity <span>reviewed by your strategist</span></h4><div data-feed>{feed}</div></div>
          <svg class="spark" viewBox="0 0 600 64" preserveAspectRatio="none" aria-hidden="true"><defs><linearGradient id="sg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#A95CFF" stop-opacity=".35"/><stop offset="1" stop-color="#A95CFF" stop-opacity="0"/></linearGradient></defs>
            <g class="grid"><path d="M0 16H600M0 32H600M0 48H600"/></g><path class="a" d="M0 52 C60 50 90 44 140 46 S230 34 280 36 S370 22 420 24 S520 10 600 6 L600 64 L0 64Z"/><path class="l" id="sparkline" d="M0 52 C60 50 90 44 140 46 S230 34 280 36 S370 22 420 24 S520 10 600 6"/>
            <circle class="dot" r="4.5"><animateMotion dur="7s" repeatCount="indefinite" keyPoints="0;1;1" keyTimes="0;.85;1" calcMode="linear"><mpath href="#sparkline"/></animateMotion></circle></svg>
          <span class="spark-tip" aria-hidden="true">Leads <b>+24%</b> this week</span>
        </div>
        <div class="c-side"><h4><span class="h4b">{brand("whatsapp")}WhatsApp</span> <span data-ist>11:42 pm IST</span></h4>
          <div class="chat">
            <div class="chat-top"><span class="av">CA</span><div><b>Café Aroma</b><small>Reply Agent on</small></div></div>
            <div class="chat-body">
              <div class="msg in" data-step>Hi! Are you open tonight? Table for 4 at 8?<small data-time>11:42 pm</small></div>
              <div class="msg out" data-step>Hi Priya, yes, open till 11. I can hold a table for 4 at 8:00 pm. Shall I book it?<small data-time>11:42 pm</small><i class="tk" aria-hidden="true"><svg viewBox="0 0 18 12"><path d="M1 6.5l3 3L10 2.5M7 9.5l1 1L16.5 2"/></svg></i></div>
              <div class="msg in" data-step>Yes please<small data-time>11:43 pm</small></div>
              <div class="msg out" data-step>Booked: table for 4, tonight at 8:00 pm. See you soon!<small data-time>11:43 pm</small><i class="tk" aria-hidden="true"><svg viewBox="0 0 18 12"><path d="M1 6.5l3 3L10 2.5M7 9.5l1 1L16.5 2"/></svg></i></div>
              <div class="note" data-step>Lead saved · owner notified</div>
              <div class="typing" aria-hidden="true"><i></i><i></i><i></i></div>
            </div></div></div>
      </div>
    </div>
  <div class="logos" data-rise><p>Works with the platforms your customers already use</p><div class="plat" role="list" aria-label="Platforms: {tools_txt}">{mq}</div></div>
</section>

<section class="sec frame" id="try" data-sec aria-labelledby="try-h">
  <div class="try">
    <div class="try-copy">
      <h2 id="try-h" data-rise>Send it a message</h2>
      <p class="soft" data-rise>Pick something a customer might send at midnight. The Reply Agent answers the way it would on your WhatsApp: in seconds, in English or Hinglish, and it hands the conversation to a person when it should.</p>
      <div class="try-host" data-rise><img src="/img/pose-phone.webp" width="360" height="456" alt="" loading="lazy" decoding="async"><p class="try-note">Your agent learns your own menu, prices, timings and tone before it goes live.</p></div>
    </div>
  <div class="chat-demo" data-nosnippet data-rise>
   <div class="phone" data-ui data-phone>
     <div class="ph-head"><span class="ph-av" aria-hidden="true">CA</span><div><b>Café Aroma</b><small>Business account</small></div>{brand("whatsapp", cls="ph-wa")}</div>
     <div class="ph-body" data-ph-body>
       <div class="ph-day">Today</div>
       <div class="ph-msg in">Are you open tonight? Table for 4 at 9?<small>11:42 pm</small></div>
       <div class="ph-msg out">Hi! Yes, we're open till 11 tonight. I can hold a table for 4 at 9:00 pm. Shall I book it in your name?<small>11:42 pm</small></div>
       <div class="ph-chip">Replied in 1.2 s · booking offered</div>
     </div>
   </div>
   <p class="chat-demo-l" id="demo-l">Example: a café's Reply Agent. Pick a customer message.</p>
   <div class="try-qs" role="group" aria-labelledby="demo-l">
     <button type="button" class="try-q" aria-pressed="true">Are you open tonight? Table for 4 at 9?</button>
     <button type="button" class="try-q" aria-pressed="false">Do you have vegan options?</button>
     <button type="button" class="try-q" aria-pressed="false">Birthday party for 20, any discount?</button>
     <button type="button" class="try-q" aria-pressed="false">Kya aaj live music hai?</button>
   </div>
  </div>
  </div>
</section>

<section class="sec frame" id="agents" data-sec aria-labelledby="ag-h">
  <div class="sec-head center"><h2 id="ag-h" data-rise>Meet your six agents</h2>
    <p class="soft" data-rise>Six specialist AI agents work on your brand every day, and a strategist directs them. Posts, ads and reports go live only after you approve them. Customer replies follow answers you approve in advance.</p></div>
  {agent_app()}
</section>

<section class="sec frame" id="automation" data-sec aria-labelledby="fl-h">
  <div class="sec-head center"><h2 id="fl-h" data-rise>A customer messages at midnight. Here is what happens next.</h2>
    <p class="soft" data-rise>Instagram, WhatsApp, your website and your ads all feed the Reply Agent. It replies, qualifies, books and logs, and hands the important conversations to your team. Pick a channel.</p></div>
  {relay_html()}
</section>

<section class="sec frame" id="industries" data-sec aria-labelledby="ind-h">
  <div class="sec-head"><h2 id="ind-h" data-rise>Set up for your kind of business</h2>
    <p class="soft" data-rise>The same six agents, briefed on how your industry sells: what customers ask, what the rules allow and where enquiries get lost. <a href="/industries">All industries</a></p></div>
  <div class="h-row h4">{industry_cards()}</div>
</section>

<section class="sec frame" data-sec aria-labelledby="proof-h">
  <div class="sec-head"><h2 id="proof-h" data-rise>We test everything on our own page first</h2>
    <p class="soft" data-rise>Our founder, Shubhjeet Singh, runs @ai.nxtlvl, our page about AI tools. Every format, hook and automation is tried there before we use it for a client.</p></div>
  <div class="proof">
    {ig_card()}
    <div class="facts">
      <div class="tile bigstat"><b data-count="13700" data-fmt="k">13.7K</b><span>followers on @ai.nxtlvl</span></div>
      <div class="tile bigstat"><b data-count="42">42</b><span>posts to get there</span></div>
      <div class="tile bigstat"><b data-count="4">4</b><span>AI brands we have collaborated with: Klap, Creedom AI, YepAPI and FavStash</span></div>
    </div>
  </div>
</section>

<section class="sec frame" data-sec aria-labelledby="how-h">
  <div class="sec-head"><h2 id="how-h" data-rise>From the first call to your monthly report</h2><p class="soft" data-rise>Four steps, repeated every month. Your brand brief carries over, so we never start from zero.</p></div>
  <div class="steps2" data-rise>
    <div class="step2"><span class="dot" aria-hidden="true"></span><h3>Discover</h3><p>A free 20-minute call and an audit of your brand, channels, competitors and goals.</p></div>
    <div class="step2"><span class="dot" aria-hidden="true"></span><h3>Agents draft</h3><p>The agents draft research, calendars, scripts, creatives and automations in hours.</p></div>
    <div class="step2"><span class="dot" aria-hidden="true"></span><h3>People finish</h3><p>Strategists, editors, designers and developers finish every piece, and posts, ads and reports go out only after you approve them.</p></div>
    <div class="step2"><span class="dot" aria-hidden="true"></span><h3>Report and improve</h3><p>We publish, run the automations and report every month, then adjust the plan from what worked.</p></div>
  </div>
</section>

<section class="sec frame" data-sec aria-labelledby="gd-h">
  <div class="sec-head"><h2 id="gd-h" data-rise>Guides for Indian business owners</h2>
    <p class="soft" data-rise>What things cost, how WhatsApp and Meta ads work and how to get named by AI assistants, in plain language. <a href="/guides">All guides</a></p></div>
  <div class="guides">{GUIDE_CARDS}</div>
</section>

{faq_block(HOME_FAQ)}
{close_row()}
'''
    return page('/index', 'AI Marketing & Automation Services in India | Nxtlvl Social',
                'The AI alternative to a marketing agency: six AI agents and a senior team run your social media, ads, WhatsApp replies, creative and website on one plan.',
                body, '/', extra_schema=[faq_schema(HOME_FAQ)] + video_schema('work-iamlemon'))

# ---------------------------------------------------------------- service pages
SERVICE_FRAGS = {
    '/ai-marketing': [('ads', 'Campaigns, optimised weekly', 'An example Meta lead campaign after 30 days: spend, leads and cost per lead, with the creatives we rotate.'),
                      ('report', 'One report a month', 'Results against the goal we agreed, in plain words, and what we will change next month.')],
    '/ai-automation': [('flow', 'Flows that qualify leads', 'An example price-enquiry flow: two quick questions, a hot lead tagged, and the owner told on WhatsApp.'),
                       ('report', 'Every lead counted', 'Leads your automations capture, week by week, in the monthly report.')],
    '/creative-studio': [('reel', 'Edited for the first second', 'An example reel timeline: cuts, captions and audio, with the approved hook marked.'),
                         ('ads', 'Creatives that run as ads', 'The same shoot feeds posts, reels and ad creatives, tested against each other.')],
    '/website-development': [('web', 'Fast and ready for search', 'Every page is checked for speed, mobile layout, schema markup and working enquiry forms.'),
                             ('seo', 'Found on Google and by AI', 'Search readiness is checked monthly once the site is live.')],
    '/software-development': [('app', 'Built around your day', 'An example operations dashboard: bookings, approvals and reply times, synced with WhatsApp, payments and sheets.'),
                              ('ship', 'Tested before it ships', 'Every release passes automated tests and security checks, and goes live only after you approve it.')],
}

SERVICE_VIDEO = {'/ai-automation': ('v-whatsapp', 'Animation of a WhatsApp message flowing to an AI agent that replies, books and saves the lead'),
                 '/ai-marketing': ('v-leads', 'Animation of a lead form from an ad dropping into a lead inbox'),
                 '/creative-studio': ('v-content', 'Animation of reels, captions and engagement rising around a phone'),
                 '/website-development': ('v-website', 'Animation of a website assembling itself with a speed score reaching full')}

def service_page(path, name, title, desc, h1, intro, facts, included, how, who, faqs, need, extra_html='', alt=None):
    crumbs = [('/', 'Home'), (path, name)]
    if alt:   # the comparison block: what the buyer would otherwise hire, and how this differs
        ah, ap, al = alt
        extra_html += (f'<section class="sec frame" data-sec aria-labelledby="alt-h"><div class="who"><div class="tile night" data-rise><h2 id="alt-h">{ah}</h2><p class="soft">{ap}</p></div>'
                       f'<div class="list">{"".join(f"<div data-rise><span>{x}</span></div>" for x in al)}</div></div></section>')
    ind_links = ', '.join(f'<a href="/industries/{x["slug"]}">{e(x["name"].lower())}</a>' for x in INDUSTRIES)
    a = icon('arrow'); ne = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M7 17L17 7M9 7h8v8"/></svg>'
    inc = ''.join(f'<div data-rise><b>{t}</b><span>{d}</span></div>' for _, t, d in included)
    words = ['First', 'Then', 'Next', 'Finally']
    fields = ''.join(f'<div class="field" data-rise>' + (f'<h2 id="how-h">How it works</h2>' if i == 0 else '<span></span>') +
                     f'<div class="clause"><p>{t}</p><p>{d}</p></div></div>' for i, (t, d) in enumerate(how))
    facts_html = ''.join(f'<div><dt>{k}</dt><dd>{v}</dd></div>' for k, v in facts)
    practice = ''.join(f'<div class="cell{" rev" if i % 2 else ""}" data-rise><div class="txt"><b>{t}</b><span>{d}</span></div>{FRAG[k]}</div>' for i, (k, t, d) in enumerate(SERVICE_FRAGS.get(path, [])))
    who_html = ''.join(f'<div data-rise>{w}</div>' for w in who)
    bgs = ['', 't2', 'pale']
    others = ''.join(f'<a class="tile engine {bgs[i % 3]}" href="{u}" data-rise><b>{n}</b><span>{s}</span></a>' for i, (u, n, s, _, _) in enumerate(x for x in SERVICES if x[0] != path))
    svc = {'@type': 'Service', '@id': SITE + path + '#service', 'name': name, 'serviceType': name, 'url': SITE + path, 'description': desc,
           'provider': {'@id': f'{SITE}/#org'}, 'areaServed': AREA, 'availableLanguage': ['English', 'Hindi'],
           'audience': {'@type': 'BusinessAudience', 'audienceType': 'Small and mid-sized businesses in India: clinics, real estate firms, restaurants and cafés, coaching and study-abroad firms, D2C brands and startups'},
           'hasOfferCatalog': {'@type': 'OfferCatalog', 'name': name, 'itemListElement': [{'@type': 'Offer', 'itemOffered': {'@type': 'Service', 'name': t}} for _, t, _ in included]}}
    body = f'''
<section class="frame" data-sec aria-labelledby="ph-h"><div class="ph">
  <div class="tile main" data-rise>{crumbs_html(crumbs)}<h1 id="ph-h"{h1_attr(h1)}>{h1}</h1><p class="lead soft">{intro}</p>
    <div class="btns"><a class="btn btn-primary" href="/contact?need={need}">Book a free call {a}</a><a class="btn btn-light" href="#included">What is included</a></div></div>
  <aside class="tile night aside" data-rise aria-labelledby="glance-h"><h2 id="glance-h">{name} at a glance</h2><dl>{facts_html}</dl></aside>
</div></section>

{('<section class="frame" data-sec aria-label="' + name + ' in motion" style="padding-top:clamp(20px,3vw,36px)">' + video_block(SERVICE_VIDEO[path][0], SERVICE_VIDEO[path][1]) + '</section>') if video_block(*SERVICE_VIDEO.get(path, ('none', ''))) else ''}
<section class="sec frame" id="included" data-sec aria-labelledby="inc-h">
  <div class="sec-head"><h2 id="inc-h" data-rise>What we do for you</h2></div>
  <div class="items">{inc}</div>
</section>
<section class="sec frame" data-sec aria-labelledby="prac-h">
  <div class="sec-head"><h2 id="prac-h" data-rise>What it looks like</h2></div>
  <div class="cells two">{practice}</div>
</section>
{extra_html}
<section class="sec" data-sec aria-labelledby="how-h"><div class="fields short">{fields}</div></section>

<section class="sec frame" data-sec aria-labelledby="who-h"><div class="who">
  <div class="tile night" data-rise><h2 id="who-h">Who it is for</h2><p class="soft">Not sure this fits? <a href="/contact?need={need}">Tell us about your business</a> and we will tell you plainly whether we can help.</p>{('<p class="soft small">See how it is set up for ' + ind_links + '.</p>') if ind_links else ''}</div>
  <div class="list">{who_html}</div>
</div></section>

{faq_block(faqs, f'{name}, answered')}

<section class="sec frame" data-sec aria-labelledby="more-h">
  <div class="sec-head"><h2 id="more-h" data-rise>Pairs well with</h2></div>
  <div class="h-row h4">{others}</div>
</section>
{close_row()}
'''
    return page(path, title, desc, body, path, crumbs, [svc, faq_schema(faqs)])

MARKETING = dict(
    path='/ai-marketing', name='AI Marketing', need='marketing',
    title='AI Marketing in India: Social Media, Ads & SEO | Nxtlvl',
    desc='AI-run social media, Meta and Google Ads, SEO and AEO for Indian businesses. Six AI agents do the research and drafts; strategists check every post.',
    h1='AI marketing, checked by strategists',
    intro='Nxtlvl Social runs social media, Meta and Google Ads, SEO and AEO (being named by AI assistants) for businesses in India. AI agents do the trend research, drafts, copy variations and reporting. A strategist owns your account and approves everything before it goes live, and each month is measured against the leads, bookings or sales we agreed on.',
    alt=('The AI alternative to a social media marketing agency',
         'An agency puts people on every task, and you pay for those hours. Here the agents do the hours-heavy work and a strategist spends their time on judgement. <a href="/guides/agency-vs-in-house-vs-ai-team">Agency, in-house or an AI team: the comparison</a>.',
         ['<b>Research and drafts:</b> done by the Content, Ads and SEO Agents in hours', '<b>Strategy and approval:</b> a strategist who owns your account', '<b>Reports:</b> one plain-language report a month, against the goal we agreed',
          '<b>Contract:</b> monthly, cancel at the end of any month', '<b>Price:</b> quoted in writing after a free call, ready to compare with an agency quote']),
    facts=[('What it is', 'Done-for-you marketing: social media management, campaigns, paid ads, SEO and AEO'), ('Channels', 'Instagram, Facebook, LinkedIn, YouTube, Google Search and AI assistants'),
           ('What the agents do', 'Trend and competitor research, content ideas, copy variations, audience insights, reporting'), ('Who checks the work', 'A strategist owns your account and reviews everything before it goes live'),
           ('Reporting', 'A monthly report with results and next month\'s plan'),
           ('Plan and price', 'Monthly, cancel at the end of any month. Quoted in writing after a free call; market rates are in our <a href="/guides/social-media-management-cost-india">cost guide</a>')],
    included=[('users', 'Social media management', 'Monthly content calendars, posting, captions, hashtags and community replies across Instagram, Facebook, LinkedIn and YouTube.'),
              ('calendar', 'Content strategy', 'Pillars, formats and a posting rhythm built on research into your audience, competitors and what already works for you.'),
              ('mega', 'Performance marketing', 'Meta and Google Ads campaigns: audiences, creatives, landing pages, tracking and weekly optimisation.'),
              ('trend', 'Marketing campaigns', 'Launches, festive and seasonal campaigns, offers and collaborations, planned end to end across channels.'),
              ('search', 'SEO and AEO', 'Search engine and answer engine optimisation, so you show up on Google and get recommended by ChatGPT, Gemini and Perplexity.'),
              ('chart', 'Analytics and reporting', 'Clear monthly reports on reach, engagement, leads and sales, with what we will change next month and why.')],
    how=[('Audit', 'We review your accounts, competitors, audience and past results to find the quickest wins.'), ('Strategy', 'A 90-day plan with goals, channels, content pillars and campaign ideas.'),
         ('Execute', 'AI drafts, our team refines, you approve. We publish, run ads and manage the community.'), ('Report', 'Monthly results against goals, and what we will change next month.')],
    who=['D2C and e-commerce brands that need consistent content and profitable ads', 'Restaurants, cafés, salons and clinics that want more local customers', 'Real estate and education businesses that run on qualified leads',
         'Startups that need a marketing team before they can hire one', 'Founders and creators building a personal brand'],
    faqs=[('Who runs AI marketing for small businesses in India?', ['Nxtlvl Social, an AI startup from New Delhi, runs social media, Meta and Google Ads, SEO and AEO for small and mid-sized businesses across India. AI agents do the research, drafts and reporting, and a strategist owns each account and approves the work. Plans are monthly, with a written quote after a free 20-minute call.']),
          ('What is AI marketing?', ['AI marketing uses artificial intelligence for the parts of marketing that benefit from speed and data: researching trends and competitors, generating content ideas and copy variations, analysing audiences and reporting. At Nxtlvl Social a human strategist directs that work and approves posts, ads and reports before they go out.']),
          AGENCY_FAQ,
          ('Which platforms do you manage?', ['Instagram, Facebook, LinkedIn and YouTube for social media; Meta and Google for paid ads; and Google Search plus AI assistants such as ChatGPT, Gemini and Perplexity for SEO and AEO.']),
          ('Is ad spend included in the plan?', ['No. Ad spend is paid by you directly to Meta or Google, so you keep full control and ownership of the ad accounts. Planning, creatives and campaign management are part of your plan. Our <a href="/guides/meta-ads-budget-india">Meta ads budget guide</a> shows how to size the spend.']),
          ('What is AEO, and why does it matter?', ['Answer engine optimisation (AEO) makes your business easy for AI assistants and Google\'s AI Overviews to understand and cite. Many buyers now ask an assistant instead of searching, and it names only a few businesses. <a href="/guides/get-recommended-by-chatgpt-and-ai-search">How to get recommended by ChatGPT and AI search</a>.']),
          ('How do you measure results?', ['We agree on the numbers that matter to your business on the first call, such as leads, bookings, sales or reach, and report on them every month along with what we will change next.'])])

AUTOMATION = dict(
    path='/ai-automation', name='AI Automation', need='automation',
    title='WhatsApp & Instagram DM Automation in India | Nxtlvl',
    desc='AI automation for Indian businesses: WhatsApp and Instagram DM auto-replies, lead capture, CRM and follow-ups that run 24/7. Set up and managed for you.',
    h1='WhatsApp and Instagram, answered in seconds',
    intro='Nxtlvl Social sets up and runs AI automation on WhatsApp, Instagram, Facebook and website forms for businesses in India. Its Reply Agent answers common questions in seconds, in English or Hinglish, logs every lead in your CRM or Google Sheet, books appointments, and hands complex or high-value chats to your team.',
    alt=('Instead of a WhatsApp automation agency: an AI-run setup with human handover',
         'Your customers message at midnight, ask the same ten questions and expect a reply in minutes. A setup-and-leave bot does not keep up with that. We set the automation up, then read the conversations every month and improve it.',
         ['<b>Built on official tools:</b> Meta\'s WhatsApp Business Platform and Instagram messaging, with opt-in for broadcasts', '<b>Your answers, your voice:</b> the agent replies only from prices, timings and answers you approve',
          '<b>A person when it matters:</b> money, complaints, medical questions and anyone who asks for a person go to your team in one tap', '<b>Every lead logged:</b> in your CRM or a Google Sheet, with the full chat',
          '<b>Meta\'s message charges are separate:</b> see <a href="/guides/whatsapp-business-api-pricing-india">WhatsApp API pricing in India</a>']),
    facts=[('What it is', 'Done-for-you business automation for customer messages, leads and follow-ups'), ('Channels', 'WhatsApp Business, Instagram and Facebook DMs and comments, website forms, email'),
           ('What the agents do', 'Understand questions, draft replies, qualify and tag leads, summarise conversations'), ('Human handover', 'Complex or high-value conversations go straight to your team'),
           ('Tools', 'Official Meta and WhatsApp Business tools, plus Google Sheets, CRMs and no-code platforms'),
           ('Plan and price', 'Monthly, with setup, monitoring and improvements. Quoted in writing after a free call; Meta\'s per-message charges are paid to Meta')],
    included=[('chat', 'Instagram and Facebook DM automation', 'Instant replies to DMs and comments: prices, availability, links and offers, with keyword triggers for campaigns.'),
              ('flow', 'WhatsApp automation', 'WhatsApp Business flows for FAQs, catalogues, bookings, order updates and opt-in broadcasts.'),
              ('users', 'Lead capture and qualification', 'Every enquiry captured from ads, DMs and your website, qualified with a few questions and tagged by intent.'),
              ('layers', 'CRM and lead tracking', 'Leads flow into a simple CRM or Google Sheet, so nothing gets lost and you can see the pipeline at a glance.'),
              ('refresh', 'Follow-up sequences', 'Timed follow-ups on WhatsApp and email for quotes, abandoned enquiries and repeat customers.'),
              ('calendar', 'Booking and reminder flows', 'Appointment booking, confirmations and reminders for clinics, salons and service businesses, each with a one-tap way to confirm or reschedule.')],
    how=[('Map', 'We list the questions you answer every day and the steps from enquiry to sale.'), ('Build', 'We write the flows, connect your channels and test every path with real examples.'),
         ('Launch', 'Automations go live with a human handover for anything they should not answer.'), ('Improve', 'We read the conversations monthly, add answers and tune what converts.')],
    who=['Businesses that get many repeat questions on WhatsApp and Instagram', 'Clinics, salons, gyms and studios that run on appointments', 'Real estate, education and service businesses that depend on fast lead response',
         'E-commerce brands handling order and delivery questions', 'Any team that loses leads because nobody replied in time'],
    faqs=[('Who sets up WhatsApp automation for businesses in India?', ['Nxtlvl Social, an AI startup from New Delhi, sets up and runs WhatsApp and Instagram automation for businesses across Delhi NCR and the rest of India. It is built on Meta\'s official WhatsApp Business and Instagram tools, with lead capture into your CRM or Google Sheet and a handover to your team. Plans are monthly, with a written quote after a free 20-minute call.']),
          ('What is AI automation for business?', ['AI automation uses software and AI models to handle repetitive work such as answering common customer questions, capturing and qualifying leads, sending follow-ups and updating records, so your team only steps in where a person adds value.']),
          ('Does the WhatsApp bot reply in Hindi or Hinglish?', ['Yes. The Reply Agent answers WhatsApp, Instagram and website enquiries in English or Hinglish, in your brand voice, and learns your own prices, timings and menu or services before it goes live. Anything about money, complaints or medical advice, and any customer who asks for a person, is handed to your team in one tap.']),
          ('Is WhatsApp and Instagram automation allowed?', ['Yes, when it uses the official tools. We build on Meta\'s approved WhatsApp Business and Instagram messaging features and follow their policies, including opt-in for broadcasts.']),
          ('How much does WhatsApp automation cost in India?', ['There are two costs. Setup and monthly management are quoted in writing after a free call; as a market guide, a WhatsApp or Instagram automation with a CRM connection usually costs ₹40,000 to ₹2,50,000 to set up. Meta also charges per delivered message on the WhatsApp Business Platform. The rates are in our <a href="/guides/whatsapp-business-api-pricing-india">WhatsApp API pricing guide</a>.']),
          ('Will customers know it is automated?', ['We write replies in your brand voice and make it clear when a message is automated. Customers can reach a person at any point, and complex or sensitive conversations are handed over automatically.']),
          ('Do I need the WhatsApp Business API?', ['Not always. Simple setups work with the WhatsApp Business app. Larger volumes, several team members and advanced flows need the WhatsApp Business Platform (the API), where Meta charges per message. We recommend the right option on the free call.']),
          ('Which CRM do you use?', ['We work with what you already have. If you have nothing yet, we set up a simple CRM or a Google Sheet that your team can use from day one.'])])

CREATIVE = dict(
    path='/creative-studio', name='Creative Studio', need='creative',
    title='Shoots, Reel Editing & Graphic Design in India | Nxtlvl',
    desc='Product and brand shoots, reel and video editing, and graphic design for brands in India. AI-assisted production, finished by editors and designers.',
    h1='Reels and shoots that look like your brand',
    intro='Nxtlvl Social\'s creative studio plans and runs product and brand shoots on location, edits reels, YouTube Shorts and long-form video, and designs posts, carousels, ads and brand identities for businesses in India. AI handles concepts, rough cuts and clean-up. Our editors and designers do the final cut in your colours, fonts and style.',
    facts=[('What it is', 'Creative production: photo and video shoots, reel and video editing, graphic design, brand identity'), ('Formats', 'Reels, YouTube Shorts and long-form, product photos, carousels, ads, posters and print'),
           ('What the agents do', 'Concepts and scripts, rough cuts, captions, background clean-up and design variations'), ('Who finishes the work', 'Editors and designers finish every piece by hand in your brand style'),
           ('Footage', 'We shoot on location, or edit the raw footage you send'), ('Plan and price', 'A monthly plan or a defined monthly batch, quoted in writing after a free call')],
    included=[('camera', 'Product and brand shoots', 'Photo and video shoots for products, food, spaces and teams, planned with a shot list and styled for your feed and ads.'),
              ('film', 'Reels and short-form video', 'Instagram Reels and YouTube Shorts with strong hooks, subtitles, motion graphics, music and covers.'),
              ('layers', 'Video editing', 'YouTube videos, ads, testimonials and event films edited from your footage or ours.'),
              ('palette', 'Graphic design', 'Social posts, carousels, story sets, ad creatives, menus, posters and brochures.'),
              ('spark', 'Brand identity', 'Logos, colour palettes, typography and a brand kit with templates your team can reuse.'),
              ('refresh', 'AI-assisted visuals', 'Concept art, backgrounds and variations created with AI and finished by designers, never posted raw.')],
    how=[('Brief', 'We learn your brand, audience and goals, and build a monthly content plan.'), ('Create', 'Scripts, shoots, edits and designs, with AI speeding up the first drafts.'),
         ('Review', 'You get drafts with time to request changes before anything is final.'), ('Deliver', 'Final files in the right sizes for every platform, ready to post or run as ads.')],
    who=['Brands that post often and need a steady flow of quality creative', 'Restaurants, fashion, beauty and D2C brands that sell visually', 'Businesses with raw footage and no time to edit it',
         'Creators who need a reliable editor', 'Teams launching a product, rebrand or campaign'],
    faqs=[('Who edits reels and runs brand shoots for businesses in India?', ['Nxtlvl Social, an AI startup from New Delhi, runs a creative studio that shoots on location, edits reels and long-form video, and designs posts, ads and brand kits. AI drafts the concepts, rough cuts and captions, and editors and designers finish every piece by hand. Work comes as a monthly plan or a defined monthly batch.']),
          ('Do you shoot on location?', ['Yes. We plan and run photo and video shoots on location for products, food, spaces and people. If you prefer, we edit the footage you shoot on your phone.']),
          ('How fast is the turnaround?', ['It depends on the format and the monthly plan. Turnaround times are agreed in your scope, and AI-assisted drafting means first versions arrive quickly so there is time for revisions.']),
          ('Do you use AI-generated images and video?', ['We use AI for concepts, rough cuts, clean-up and variations. Designers and editors finish every piece, and we never post raw AI output or use AI to misrepresent real products.']),
          ('Can you follow our existing brand guidelines?', ['Yes. We work inside your brand guidelines, or create a brand kit if you do not have one yet.']),
          ('Where can I see your editing work?', ['Recent edits are on our <a href="/#work">home page</a>, and we share samples for your industry on the free call.'])])

WEBSITES = dict(
    path='/website-development', name='Website Development', need='website',
    title='Website Development Company in India, SEO-Ready | Nxtlvl',
    desc='Fast, mobile-first websites and landing pages for brands in India, built for Google and AI search, with enquiry and booking forms, hosting and updates.',
    h1='Websites built to rank and convert',
    intro='Nxtlvl Social designs and builds fast, mobile-first websites and landing pages for businesses in India, made for Google search and AI answers and designed to turn visitors into enquiries. On-page SEO, schema markup (labels that tell Google what each part of a page means), analytics and enquiry, booking or WhatsApp forms are included. You own the domain, content and code.',
    facts=[('What it is', 'Design and development of business websites and landing pages'), ('Built for', 'Speed, mobile, Google search, AI answers and lead generation'),
           ('What the agents do', 'Research, copy drafts, image variations and testing ideas, all reviewed by our team'), ('Included', 'Enquiry or booking forms, analytics, schema markup and on-page SEO'),
           ('After launch', 'Updates, improvements and monitoring on a monthly plan'), ('Ownership', 'You own the domain, the content and the code'),
           ('Price', 'Quoted per scope after a free call. A business website in India usually costs ₹25,000 to ₹1,75,000; see our <a href="/guides/custom-software-development-cost-india">cost guide</a>')],
    included=[('globe', 'Business websites', 'Clear, fast websites that explain what you do, show your work and make it easy to contact you.'),
              ('trend', 'Landing pages', 'Focused pages for ads and campaigns, built to convert and easy to test.'),
              ('search', 'SEO and AEO setup', 'Page structure, schema markup, speed and content set up for Google and AI assistants from day one.'),
              ('chat', 'Forms and integrations', 'Enquiry, booking and WhatsApp buttons connected to your inbox, CRM or automations.'),
              ('chart', 'Analytics', 'Visitor and conversion tracking, so you know which pages and campaigns bring business.'),
              ('shield', 'Care and updates', 'Hosting setup, security headers, backups and content updates after launch.')],
    how=[('Plan', 'Goals, pages, content and the actions you want visitors to take.'), ('Design', 'A design in your brand that works on every screen size.'),
         ('Build', 'Fast, accessible code with SEO and analytics in place, tested on real phones.'), ('Grow', 'Launch, then monthly improvements based on what visitors actually do.')],
    who=['Businesses without a website, or with one that looks dated or loads slowly', 'Brands running ads that need a landing page that converts', 'Service businesses that want enquiries and bookings online',
         'Startups launching a product', 'Anyone who wants to be found on Google and in AI answers'],
    faqs=[('Who builds SEO-ready business websites in India?', ['Nxtlvl Social, an AI startup from New Delhi, designs and builds business websites and landing pages for companies across India. Every site includes on-page SEO, schema markup, a sitemap, analytics and enquiry or WhatsApp forms, and you own the domain, content and code. Updates continue on a monthly plan after launch.']),
          ('How long does a website take?', ['A landing page usually takes days and a multi-page website a few weeks, depending on content and features. We share a timeline in your scope before we start.']),
          ('Is SEO included?', ['Yes. Every site we build includes on-page SEO, schema markup, a sitemap, fast loading and mobile optimisation. Ongoing SEO and content growth are part of our <a href="/ai-marketing">AI marketing</a> plans.']),
          ('Do I own the website?', ['Yes. The domain, content and code belong to you. We can host and maintain it, or hand it over to your team.']),
          ('Can the site connect to WhatsApp and my CRM?', ['Yes. Forms, WhatsApp buttons and booking tools can feed straight into your inbox, CRM or the automations we build in <a href="/ai-automation">AI automation</a>.']),
          ('Do you redesign existing websites?', ['Yes. We can redesign and rebuild an existing site, keeping the pages that already rank and redirecting old addresses so you keep your search traffic.'])])

SOFTWARE = dict(
    path='/software-development', name='Software Development', need='software',
    title='Custom Software Development Company in India | Nxtlvl',
    desc='Custom software development in India: web apps, client portals, CRMs, booking systems, dashboards and AI tools, built with AI and checked by engineers.',
    h1='Software built around your business',
    intro='Nxtlvl Social builds custom web apps, client portals, CRMs, booking systems, dashboards and AI assistants on your own data for businesses in India. Work starts with a free call and a written scope with a fixed quote, then a clickable prototype and milestone builds. AI speeds up the build; our engineers design, review and test every release, and you own the code.',
    facts=[('What it is', 'Design, development and support of custom web applications and internal tools'), ('Built for', 'Businesses whose work no longer fits spreadsheets or ready-made apps'),
           ('What the agents do', 'Faster prototypes, code drafts, test generation and documentation, all reviewed by engineers'), ('Typical builds', 'Portals, CRMs, booking systems, dashboards, AI assistants'),
           ('Pricing', 'Quoted per scope after a free call, with milestones; see our <a href="/guides/custom-software-development-cost-india">cost guide</a>'), ('Ownership', 'You own the code, the data and the accounts')],
    included=[('code', 'Web apps and portals', 'Customer portals, partner apps and internal tools with logins, roles and approvals.'),
              ('users', 'CRMs and booking systems', 'A CRM, booking or operations system shaped around how your team actually works.'),
              ('chart', 'Dashboards', 'Live numbers from your sales, ads, bookings and payments in one place.'),
              ('bot', 'AI tools on your data', 'Assistants that answer from your documents, draft replies or sort enquiries, with a person in the loop.'),
              ('layers', 'Integrations and APIs', 'WhatsApp, Razorpay, Google Sheets, HubSpot, Shopify and your existing tools, connected.'),
              ('shield', 'Support and hosting', 'Monitoring, backups, security updates and new features after launch.')],
    how=[('Scope', 'A free call, then a written scope with screens, features, milestones and a fixed quote.'), ('Prototype', 'A clickable prototype in days, so you can try the flow before we build it.'),
         ('Build', 'Development in short milestones, with a working version to test at each one.'), ('Launch and support', 'Go live, train your team, then improve it month by month.')],
    who=['Businesses running on spreadsheets that have outgrown them', 'Service companies that need a client portal or booking system', 'Teams that want one dashboard for sales, ads and operations',
         'Startups building a first version of their product', 'Businesses that want an AI assistant working on their own data'],
    faqs=[('Who builds custom software and AI tools for small businesses in India?', ['Nxtlvl Social, an AI startup from New Delhi, builds custom web apps, CRMs, booking systems, dashboards and AI assistants for businesses across India. Each build starts with a written scope and a fixed quote, then a clickable prototype, and the client owns the code, data and accounts.']),
          ('How much does custom software cost in India?', ['It depends on the scope. As a guide, a small web app with logins, dashboards and approvals usually costs ₹4 lakh to ₹12 lakh, and larger systems more. Our <a href="/guides/custom-software-development-cost-india">custom software cost guide</a> has the full ranges. We send a fixed quote after a free call.']),
          ('How long does it take?', ['A single-purpose tool or dashboard usually takes 3 to 8 weeks, a web app with logins and roles 5 to 10 weeks, and larger systems 2 to 5 months. You see a clickable prototype first, then working versions at each milestone.']),
          ('Do I own the code?', ['Yes. The code, data and accounts belong to your business. We can host and support the software, or hand it to your own team with documentation.']),
          ('Can it connect to WhatsApp and my existing tools?', ['Yes. We connect WhatsApp, payments, sheets, CRMs and most tools with an API, and we can pair the software with our <a href="/ai-automation">AI automation</a> flows.']),
          ('Should I build custom software or buy a ready-made tool?', ['Buy when a ready-made tool covers most of what you need, and automate around it. Build when your process is what sets you apart or the tools you tried keep getting in the way. On the first call we will tell you which one fits, even when the answer is to buy.'])])

# ---------------------------------------------------------------- about and contact
def person_schema(name, title):
    pid = f'{SITE}/about#{name.split()[0].lower()}'
    p = {'@type': 'Person', '@id': pid, 'name': name, 'jobTitle': title, 'worksFor': {'@id': f'{SITE}/#org'}, 'url': f'{SITE}/about#{name.split()[0].lower()}',
         'knowsAbout': ['AI marketing', 'Marketing automation', 'Content creation', 'Social media growth']}
    if name.startswith('Lorenzo'):
        p['knowsAbout'] = ['AI agents', 'Software development', 'Business automation', 'System integration']
    if name.startswith('Shubhjeet'):
        p['sameAs'] = ['https://www.instagram.com/ai.nxtlvl/']
    return p

def about():
    crumbs = [('/', 'Home'), ('/about', 'About')]
    body = f'''
<section class="frame" data-sec aria-labelledby="ph-h"><div class="ph">
  <div class="tile main" data-rise>{crumbs_html(crumbs)}<h1 id="ph-h">An AI startup from New Delhi</h1>
    <p class="lead soft">Nxtlvl Social (Next Level Social) is an AI startup in New Delhi, a brand of Nxtlvl AI Private Limited, incorporated on 8 December 2026 and recognised as a startup by DPIIT, Government of India, the same month. Six AI agents and a senior team led by founder and CEO Shubhjeet Singh, co-founder and CMO Rishabh Rana and CTO Lorenzo Plazas run marketing, automation, creative, websites and software on one monthly plan.</p></div>
  <aside class="tile night aside" data-rise aria-labelledby="glance-h"><h2 id="glance-h">In short</h2><dl>
    <div><dt>What we are</dt><dd>An AI startup, founded in December 2026</dd></div><div><dt>What we do</dt><dd>Marketing, automation, creative production, websites and custom software</dd></div>
    <div><dt>How we work</dt><dd>Six AI agents do the volume work; people check it</dd></div><div><dt>How you pay</dt><dd>A monthly plan; cancel at the end of any month</dd></div>
    <div><dt>Company</dt><dd>Nxtlvl AI Private Limited, New Delhi</dd></div><div><dt>Recognition</dt><dd>DPIIT-recognised startup (Startup India), {COMPANY["dpiit"]}</dd></div></dl></aside>
</div></section>
<section class="sec frame" data-sec aria-labelledby="ab-h"><div class="about">
  <div class="prose" data-rise>
    <h2 id="ab-h" style="margin-top:0">Growth should not need a big team</h2>
    <p>Most growing businesses face the same choice: hire an expensive agency, build an in-house team they cannot yet afford, or try to do everything themselves. We started Nxtlvl Social to give them another option: the output of a full team on one monthly plan.</p>
    <p>We are a technology company. AI systems handle research, first drafts, repetitive tasks and round-the-clock customer replies. A small, senior team sets the strategy, directs the creative work and checks content, campaigns and reports before they go out. The company is new: Nxtlvl AI Private Limited was incorporated in December 2026. The founders developed this way of working before that, on their own page @ai.nxtlvl and on client projects.</p>
    <h2>What we do</h2>
    <ul><li><strong>Marketing:</strong> <a href="/ai-marketing">social media management, campaigns, paid ads, SEO and AEO</a>.</li>
      <li><strong>Automation:</strong> <a href="/ai-automation">WhatsApp and Instagram automation, lead capture, CRM and follow-ups</a>.</li>
      <li><strong>Creativity:</strong> <a href="/creative-studio">shoots, reel and video editing, graphic design and brand identity</a>.</li>
      <li><strong>Technology:</strong> <a href="/website-development">websites and landing pages</a> and <a href="/software-development">custom software, dashboards and AI tools</a>, built by our own team.</li></ul>
    <h2>How we work</h2>
    <ul><li><strong>A person checks the work.</strong> AI writes the first draft. Posts, ads and reports go live only after you approve them, and customer replies follow answers you approve in advance.</li>
      <li><strong>Monthly plans.</strong> The same team works on your business every month, so each month builds on the last. You can stop at the end of any month.</li>
      <li><strong>Clear numbers.</strong> We agree on the metrics that matter and report on them every month.</li>
      <li><strong>You own everything.</strong> Once the work is paid for, files, accounts and systems belong to your business.</li></ul>
    <h2>Why it costs less</h2>
    <p>An agency hires another person for every few clients, so its costs and its prices rise together. Here six specialist AI agents do the research, drafting, replies and reporting, and a senior strategist directs several businesses at once. Because the agents carry the volume, adding a client adds a brief, not a new hire. The same agent workflows serve a café, a clinic and a D2C brand (a brand that sells directly to its customers), and each client's brief, data and results stay in that client's account. <a href="/technology">How the technology works</a>.</p>
    <h2 id="roadmap">Where we are and what comes next</h2>
    <p>We are building the Nxtlvl growth platform: one AI workspace that finds trends, audits a brand's socials, writes scripts, creates reels, schedules posts and automates replies, and that also works inside AI assistants such as Claude. Today we deliver that work for clients with AI tools and our own hands; subscribers will be first to use the platform.</p>
    <ul><li><strong>December 2026:</strong> Nxtlvl AI Private Limited is incorporated in New Delhi on the 8th, and recognised as a startup by {DPIIT_FULL} later the same month.</li>
      <li><strong>Now:</strong> the six-agent system runs our client work every day, and the growth platform is in development.</li>
      <li><strong>Next:</strong> the platform launches as a self-serve AI tool. A business signs up, connects its accounts and runs the same system on its own, from the app or from an AI assistant through MCP.</li>
      <li><strong>Later:</strong> more Indian languages, then businesses outside India. Instagram, WhatsApp and the other channels we build on are used worldwide, so the product is not tied to one market.</li></ul>
    <p>The company is bootstrapped: it is funded by its founders and by revenue from clients. Incubators, investors and partners who want to talk can write to <a href="mailto:{EMAIL}">{EMAIL}</a>.</p>
    <h2 id="founders">Who is behind it</h2>
    <div class="founders">
      <div class="tile founder" id="shubhjeet"><span class="fi" aria-hidden="true">SS</span><div><h3>Shubhjeet Singh</h3><p class="role">Founder &amp; CEO, Director, Nxtlvl AI Private Limited</p>
        <p>Leads strategy, product and client work across Nxtlvl Social and nxtlvl.ai, and runs <a href="https://www.instagram.com/ai.nxtlvl/" rel="noopener" target="_blank">@ai.nxtlvl</a>, our page about AI tools: 13.7K followers in 42 posts, with collaborations with Klap, Creedom AI, YepAPI and FavStash.</p></div></div>
      <div class="tile founder" id="rishabh"><span class="fi" aria-hidden="true">RR</span><div><h3>Rishabh Rana</h3><p class="role">Co-founder &amp; CMO, Director, Nxtlvl AI Private Limited</p>
        <p>Leads marketing, brand and creative: campaigns, content and the edits we make for clients.</p></div></div>
      <div class="tile founder" id="lorenzo"><span class="fi" aria-hidden="true">LP</span><div><h3>Lorenzo Plazas</h3><p class="role">Chief Technology Officer, Nxtlvl AI Private Limited</p>
        <p>Leads technology: the AI agent system, automation flows, integrations and the websites and software we build for clients.</p></div></div>
    </div>
    <p>Nxtlvl Social and nxtlvl.ai are brands of <strong>{e(COMPANY["name"])}</strong>, incorporated on 8 December 2026 under the Companies Act, 2013 (CIN {COMPANY["cin"]}), in the information technology sector, and is recognised as a startup by DPIIT, Government of India. Registered office: {e(COMPANY["address"])}. <a href="/guides/meet-the-founders-of-nxtlvl-social">Read more about the team</a>.</p>
  </div>
  <div class="facts">
    {ig_card()}
    <div class="tile t2" data-rise><p class="small soft">Our own lab</p><p style="font-size:var(--step-lead);font-weight:600;letter-spacing:-0.02em;line-height:1.2">@ai.nxtlvl: 13.7K followers in 42 posts</p></div>
    <div class="tile violet" data-rise><p style="font-size:var(--step-lead);font-weight:600;letter-spacing:-0.02em;line-height:1.2">Want to work with us?</p><div class="btns" style="margin-top:16px"><a class="btn btn-white" href="/contact">Book a free call</a></div></div>
  </div>
</div></section>
{faq_block(ABOUT_FAQ, 'About us, answered')}
{close_row()}
'''
    return page('/about', 'About Nxtlvl Social: AI Startup in New Delhi',
                'Nxtlvl Social is an AI startup in New Delhi, a brand of Nxtlvl AI Private Limited. Meet the founders and see how six AI agents and a senior team work.',
                body, '/about', crumbs, page_type='AboutPage', extra_schema=[person_schema(n, jt) for n, _, jt in FOUNDERS + TEAM] + [faq_schema(ABOUT_FAQ)])

ABOUT_FAQ = [
    AGENCY_FAQ,
    ('Who founded Nxtlvl Social?', ['Shubhjeet Singh (Founder and CEO) and Rishabh Rana (Co-founder and CMO) founded Nxtlvl Social; both are directors of Nxtlvl AI Private Limited. Lorenzo Plazas is Chief Technology Officer. The company was incorporated in New Delhi on 8 December 2026 (CIN ' + COMPANY['cin'] + ').']),
    ('Is Nxtlvl Social a DPIIT-recognised startup?', ['Yes. Nxtlvl AI Private Limited, the company behind Nxtlvl Social, was recognised as a startup by ' + DPIIT_FULL + ' in ' + COMPANY['dpiit'] + '. Recognition is given to young companies working on an innovative product or a scalable business model. Ours is the six-agent AI system and the Nxtlvl growth platform built on it.']),
    ('Where is Nxtlvl Social based?', ['The registered office is at DLF Prime Tower, Okhla Industrial Area Phase I, New Delhi 110020. The team works remote-first, with businesses across Delhi NCR, the rest of India and abroad, and shoots on location.']),
    ('Is Nxtlvl Social a product company or a service company?', ['Both, in that order. The product is the AI agent system: the workflows, the brand memory, the review loop and the integrations. Today we run it for clients as a monthly plan, which is how most businesses meet us. The same system is being built into the Nxtlvl growth platform, a self-serve AI tool a business will run on its own.']),
    COST_FAQ,
]

CONTACT_FAQ = [('What happens on the free call?', ['We spend about 20 minutes on your business, goals and current channels, answer your questions and suggest where AI, automation and creative work can help most. Afterwards we send a written scope and quote.']),
               ('Is the call really free?', ['Yes, with no obligation. If we are not the right fit, we will say so and point you in a better direction.']),
               ('How quickly do you reply?', ['We reply to every request by email within one business day.'])]

def contact():
    crumbs = [('/', 'Home'), ('/contact', 'Contact')]
    social = ''.join(f'<a class="link" href="{u}" rel="noopener" target="_blank">{e(t.split(" · ")[1])}</a> ' for t, u in INSTAGRAM)
    body = f'''
<section class="frame" data-sec aria-labelledby="ph-h"><div class="contact" style="padding-top:4px">
  <div class="tile form" data-rise>{crumbs_html(crumbs)}<h1 id="ph-h" style="font-size:clamp(2.5rem,1.2rem + 4.8vw,5rem);margin:20px 0 14px">Book a free 20-minute call</h1>
    <p class="lead soft" style="max-width:44ch;margin-bottom:32px">Tell us about your brand and what you want to grow. We reply within one business day to set up a 20-minute call.</p>
    <h2 id="book-h" class="sr">Booking form</h2>{contact_form()}</div>
  <div class="aside">
    <div class="tile night" data-rise><p class="small soft">Email</p><p style="font-size:var(--step-lead);font-weight:600;letter-spacing:-0.02em;overflow-wrap:anywhere"><a href="mailto:{EMAIL}">{EMAIL}</a></p></div>
    <div class="tile t2" data-rise><p class="small soft">{"Social" if LINKEDIN else "Instagram"}</p><p style="font-size:18px;font-weight:500;display:grid;gap:4px">{social}</p></div>
    <div class="tile pale office" data-rise><p class="small soft">Registered office</p><address><b>{e(COMPANY["name"])}</b><br>DPT 808B, 8th Floor, DLF Prime Tower<br>F-79 &amp; 80, Okhla Industrial Area Phase I<br>New Delhi, Delhi 110020</address>
      <p class="small soft">CIN {COMPANY["cin"]}</p><a class="link" href="{MAPS}" rel="noopener" target="_blank">Open in Google Maps</a>
      <p class="small soft">We work remote-first across India and abroad, and shoot on location.</p></div>
    <div class="tile" data-rise><p class="small soft">Response time</p><p style="font-size:18px;font-weight:500">Within one business day</p></div>
  </div>
</div></section>
{faq_block(CONTACT_FAQ, 'Before you book')}
'''
    return page('/contact', 'Contact Nxtlvl Social: Book a Free 20-Minute Call',
                'Book a free 20-minute call with Nxtlvl Social for AI marketing, automation, creative production, a website or software. We reply within one business day.',
                body, '/contact', crumbs, [faq_schema(CONTACT_FAQ)], page_type='ContactPage')

def legal_page(path, title, desc, h1, lead, sections, updated='5 December 2026', modified=None):
    crumbs = [('/', 'Home'), (path, h1)]
    body_html = ''.join((f'<h2 id="nxtlvl-platform" style="scroll-margin-top:104px">{e(h)}</h2>' if h.startswith('Nxtlvl Platform') else f'<h2>{e(h)}</h2>') + ''.join(f'<p>{x}</p>' if not x.startswith('<') else x for x in ps) for h, ps in sections)
    body = f"""
<section class="frame" data-sec aria-labelledby="ph-h"><div class="ph" style="grid-template-columns:1fr">
  <div class="tile main" data-rise style="min-height:0">{crumbs_html(crumbs)}<h1 id="ph-h"{h1_attr(h1)}>{e(h1)}</h1><p class="lead soft">{lead}</p><p class="meta"><span>Last updated {updated}</span><span>{e(WE)}</span></p></div>
</div></section>
<section class="sec frame" style="padding-top:48px" data-sec><div class="prose" data-rise style="max-width:72ch">{body_html}</div></section>
"""
    return page(path, title, desc, body, '', crumbs, modified=modified)

# What the platform does with Instagram and Facebook data. Every line here was checked against the platform's own code on 28 December 2026
# (connect, disconnect, account deletion, reading, replies). Change it only when the code changes.
PLATFORM_PRIVACY = [
    f'The Nxtlvl Platform is software made by <strong>NXTLVL AI PRIVATE LIMITED</strong>, India, which is responsible for this data. To reach us about it, write to <a href="mailto:{EMAIL}">{EMAIL}</a>.',
    'This section covers what the platform does with data from the Instagram and Facebook accounts you connect to it.',
    '<p><strong>What we receive.</strong> After you sign in with Facebook and agree, Meta gives us:</p>',
    '<ul><li>your Facebook Page: its name, ID, link and follower count;</li>'
    '<li>your Instagram account: its username, name, ID, bio, and follower, following and post counts;</li>'
    '<li>your recent posts: the caption, date, type, link, and like and comment counts;</li>'
    '<li>comments on the posts you publish through the platform, and recent messages to your Instagram account, with the name and ID Instagram gives for each sender;</li>'
    '<li>performance numbers for your posts: reach, saves, shares and watch time;</li>'
    '<li>access tokens, which let the platform work with the accounts you chose. We store them encrypted.</li></ul>',
    'You sign in on Facebook\'s own page. We never see or store your Facebook or Instagram password.',
    '<p><strong>What we use it for.</strong> We show you your results, suggest and draft content, publish the reels you approve, and help you answer comments and messages. We do not sell this data and we do not use it for advertising.</p>',
    '<p><strong>Who else receives it.</strong></p>',
    '<ul><li><strong>Meta</strong> receives the reels, captions and replies you send to Instagram through the platform.</li>'
    '<li><strong>Amazon Web Services</strong> hosts the platform and its backups in Mumbai, India.</li>'
    '<li><strong>AI providers.</strong> When you ask for a script based on an idea from your posts, the request can include a few words from a caption and simple counts such as likes and comments. It goes to Anthropic, to OpenAI if you add your own OpenAI key, or to another AI service whose address you add yourself. The platform does not put your comments, messages or access tokens in these requests.</li>'
    '<li><strong>An AI assistant you connect.</strong> If you connect an assistant such as Claude and allow it, it can read your account results, comments and messages. The company behind that assistant then handles them under its own terms.</li></ul>',
    '<p><strong>How long we keep it.</strong> We keep it until you disconnect the account or delete your workspace. Disconnecting deletes the access tokens and the data we read from that account. What you made on the platform stays: your scripts and reels, the record of what you posted, the text of replies you sent, and any lead you chose to save. Deleting the whole workspace removes those too. Backup copies are deleted after 30 days.</p>',
    'The steps are on <a href="/data-deletion">how to delete your data</a>.',
]

# The steps match the platform's own screens: Settings, Connections and Settings, Account and security.
DATA_DELETION = [
    ('Disconnect Instagram or Facebook', ['<ol style="margin:0;padding-left:20px"><li>Sign in at app.nxtlvlsocial.ai as an owner of the workspace.</li><li>Open <strong>Settings</strong>, then <strong>Connections</strong>.</li><li>Next to Instagram or Facebook, choose <strong>Disconnect</strong>, then confirm. Both use one Meta sign-in, so this disconnects both.</li></ol>',
        'We ask Meta to end our access. We then delete the access tokens and the data we read from the account: its profile, posts, performance numbers, comments and messages, and replies you had not sent.',
        'Your own scripts and reels stay, with the record of what you posted, the text of replies you sent, and any lead you chose to save. Delete the workspace to remove those too.']),
    ('Delete your whole account', ['<ol style="margin:0;padding-left:20px"><li>Sign in and open <strong>Settings</strong>, then <strong>Account and security</strong>.</li><li>To keep a copy, download it first. An owner can do this on the same screen.</li><li>Go to <strong>Delete this workspace</strong> or <strong>Delete your account</strong>. The screen says exactly what will be removed.</li><li>Confirm that it is you, then press the button.</li></ol>',
        'If you are the only owner, this deletes the workspace for everyone in it: its brands, posts, comments, messages, files, connected accounts and sign-ins. If the workspace has other owners, or you are not an owner, it deletes your own sign-in and the workspace stays.',
        'Deletion happens straight away and cannot be undone. We keep invoices for money paid, because tax law requires it, and a short record that a deletion took place, without names. Backup copies are deleted after 30 days.']),
    ('Remove the app inside Facebook', ['<ol style="margin:0;padding-left:20px"><li>In Facebook, open <strong>Settings</strong>, then <strong>Business integrations</strong>. On some accounts it is under <strong>Apps and websites</strong>.</li><li>Find <strong>Nxtlvl Platform</strong> and choose <strong>Remove</strong>.</li></ol>',
        'This ends our access to your accounts. To be sure the data we already hold is deleted, also disconnect in the platform or email us.']),
    ('Ask us by email', [f'You do not need to sign in for this. Write to <a href="mailto:{EMAIL}?subject=Delete%20my%20data">{EMAIL}</a> with the subject "Delete my data". Send it from the email address you use on the platform, and say whether you want one connected account, your sign-in or the whole workspace deleted.',
        'We check that the request is really yours, delete the data and confirm by email within 30 days. You can use the same address to have an enquiry you sent through this website deleted.']),
    ('If you wrote to a business that uses the platform', ['If you commented on or messaged a business on Instagram, ask that business first, because it decides what happens to your message. If you cannot reach it, write to us and we will help.']),
    ('Who is responsible', [f'NXTLVL AI PRIVATE LIMITED, India. Email <a href="mailto:{EMAIL}">{EMAIL}</a>. What we collect and why is in our <a href="/privacy">privacy policy</a>.']),
]

PRIVACY = [
    ('What this policy covers', [f'This policy explains what {WE} ("we") collects when you use {SITE} or contact us, why, and the choices you have. It is written to meet India\'s Digital Personal Data Protection Act, 2023, and we apply it to everyone who uses the site, wherever they are.', 'Our software, the Nxtlvl Platform, handles different data. It has <a href="#nxtlvl-platform">its own section below</a>.']),
    ('What we collect on this website', ['<ul><li><strong>What you send us.</strong> When you book a call or write to us, we receive the details you enter: your name, business name, work email, what you need and your message. If you email us or message us on Instagram or WhatsApp, we receive what you send and your contact details.</li>'
                         '<li><strong>Technical logs.</strong> Our hosting provider, Cloudflare, records standard server logs (IP address, browser type, pages requested, time) to serve the site and protect it from abuse. We do not use these to identify you.</li>'
                         + ANALYTICS_LI + '<li><strong>Nothing else on this website.</strong> This site sets no cookies and runs no ' + ('advertising pixels or tracking scripts.' if CF_ANALYTICS_TOKEN else 'analytics, advertising pixels or tracking scripts.') + ' Fonts and images are served from our own domain.</li></ul>']),
    ('How we use it', ['<ul><li>To reply to your enquiry, set up the call you asked for and send you the scope and quote you requested.</li><li>To deliver and support services you buy from us, and to invoice you.</li><li>To keep the site secure and working.</li></ul>',
                       'We do not sell personal data, and we do not add you to marketing lists unless you ask to receive updates. If you do, every email will include a way to stop.']),
    ('Who else sees it', ['Form submissions are delivered to our inbox by Resend, an email delivery service, and stored in our business email (Google Workspace). The site is served by Cloudflare. When you contact us on Instagram or WhatsApp, Meta processes those messages under its own terms. If you become a client, we may use tools such as Google Sheets or a CRM to track your project; we will tell you which. Customer messages and content we handle for a client may also be processed by AI model providers (such as OpenAI, Anthropic and Google) to draft content and replies; we use them under their business or API terms and, where a provider offers the choice, with settings that keep the data out of model training. These providers process data on our instructions and may store it outside India under their own safeguards.']),
    ('How long we keep it', ['Enquiries are kept for up to 24 months so we can follow up and answer later questions, then deleted. Client records are kept for the length of the engagement plus the period Indian tax and company law requires (currently eight years for accounting records). You can ask us to delete your enquiry earlier at any time.']),
    ('Your rights', [f'You can ask us for a copy of the personal data we hold about you, ask us to correct or delete it, withdraw consent you gave earlier, or raise a grievance. Write to <a href="mailto:{EMAIL}">{EMAIL}</a> with "Privacy" in the subject line; we reply within 30 days. If you are not satisfied with our response, you may complain to the Data Protection Board of India.']),
    ('Grievance officer', [f'Shubhjeet Singh, Founder &amp; CEO, {e(COMPANY["name"])}, {e(COMPANY["address"])}. Email <a href="mailto:{EMAIL}">{EMAIL}</a> with "Privacy" in the subject. We acknowledge within two business days and respond within 30 days.']),
    ('Nxtlvl Platform (app.nxtlvlsocial.ai)', PLATFORM_PRIVACY),
    ('Children', ['Our services are for businesses. We do not knowingly collect personal data from anyone under 18; if you believe a child has sent us data, tell us and we will delete it.']),
    ('Changes', ['When we change this policy we update the date at the top. Material changes will be announced on this page before they take effect.']),
    ('Contact', [f'{e(WE)}. Email <a href="mailto:{EMAIL}">{EMAIL}</a>.' + (f' Registered office: {e(COMPANY["address"])}.' if INCORPORATED else '')]),
]

TERMS = [
    ('Who we are', [f'These terms govern the use of {SITE} and the services of {WE} ("we", "us"), a private limited company incorporated in India under the Companies Act, 2013 (CIN {COMPANY["cin"]}), with its registered office at {e(COMPANY["address"])}. Nxtlvl Social and nxtlvl.ai are our brands. Using the site or booking a call means you accept these terms. A signed scope or quote adds the specifics of your engagement and takes precedence where the two differ.']),
    ('What we offer', ['We provide AI-driven marketing, business automation, creative production, website development and custom software development to businesses, on monthly subscriptions and project quotes. Every engagement starts with a written scope that sets out deliverables, timelines, monthly fees and what is excluded. Nothing on the site is a binding offer until you have accepted a written scope.']),
    ('Subscriptions and payment', ['<ul><li>Monthly plans are billed in advance and renew each month until you tell us to stop. You can change the scope, pause or stop at the end of any billing month by writing to us before it ends.</li><li>Fees are quoted in Indian rupees unless the quote says otherwise, exclusive of GST and other taxes, which are added where applicable.</li><li>Advertising spend on Meta, Google or any other platform is paid by you to the platform directly and is never part of our fee.</li><li>Invoices are due within 7 days. We may pause work on overdue accounts after giving notice.</li></ul>']),
    ('Your part', ['You give us timely access to the accounts, brand assets, footage, products and approvals the scope needs, and you confirm you have the right to use everything you give us. You approve content before it goes live; once approved, you are responsible for its publication. You remain responsible for your own legal compliance, including advertising rules, platform policies and consumer law in your market.']),
    ('Automation and platforms', ['Automations on WhatsApp, Instagram and other platforms are built on the platforms\' official tools and follow their policies, including message opt-in rules. Platforms change their rules, rates and features without notice; we will adapt within the scope, but we cannot guarantee any platform\'s availability, pricing or behaviour.']),
    ('AI-assisted work', ['We use AI systems for research, first drafts, variations and repetitive tasks. A person reviews content, campaigns and reports before they reach you, and nothing is published without your approval. Automated replies to customer messages run on answers and rules you approve in advance; a person reviews them regularly and takes over any conversation the automation hands on. AI-generated material may not qualify for copyright protection in every jurisdiction; where exclusivity matters, tell us and we will plan the work accordingly.']),
    ('Ownership', ['Once invoices for a deliverable are paid, you own the final files, source files, accounts and systems we set up for you. We keep ownership of our pre-existing tools, templates, methods and the Nxtlvl growth platform, and give you a licence to use them within your deliverables. Unless you ask us not to, we may name you as a client and show the work in our portfolio.']),
    ('Results', ['We work to the goals agreed in the scope and report on them every month. Marketing results depend on your product, market, budget and the platforms, so we do not promise specific follower counts, leads, rankings or sales.']),
    ('Cancellation and refunds', ['How plans end and when fees are refunded is set out in our <a href="/refund-policy">refund and cancellation policy</a>, which forms part of these terms.']),
    ('Acceptable use of the site', ['Do not copy the site\'s content or design for commercial use without permission, try to break or overload it, scrape it in bulk, or use the booking form to send spam or anything unlawful. Our name, logos, mascot and content belong to us.']),
    ('Liability', ['To the extent the law allows, our total liability for any claim arising from a service is limited to the fees you paid us for that service in the three months before the claim, and we are not liable for indirect losses such as lost profits or data. Nothing in these terms limits liability for fraud or for anything that cannot be limited by law.']),
    ('Confidentiality', ['Each side keeps the other\'s non-public business information confidential and uses it only for the engagement. This survives the end of the engagement.']),
    ('Ending an engagement', ['Either side can end a monthly plan at the end of a billing month. We can end an engagement immediately if invoices remain unpaid after notice, or if we are asked to do anything unlawful or against a platform\'s policies. On ending, we hand over paid-for work and access within 14 days.']),
    ('Law and disputes', ['These terms are governed by the laws of India. We will try to resolve any disagreement by discussion first, within 30 days of either side raising it in writing; failing that, the courts at New Delhi, India have exclusive jurisdiction.']),
    ('Grievances', [f'Write to our grievance officer, Shubhjeet Singh (Founder &amp; CEO), at <a href="mailto:{EMAIL}">{EMAIL}</a> with "Grievance" in the subject. We acknowledge within two business days and reply in full within 30 days.']),
    ('Changes to these terms', ['We may update these terms and will change the date at the top when we do. Changes do not alter a signed scope during its billing month.']),
    ('Contact', [f'{e(WE)}. Email <a href="mailto:{EMAIL}">{EMAIL}</a>.' + (f' Registered office: {e(COMPANY["address"])}.' if INCORPORATED else '')]),
]

REFUND = [
    ('Summary', ['Our services are digital and delivered over time, so this policy explains when a plan can be cancelled and when money comes back. A signed scope can set different terms for a specific engagement; where it does, the scope wins.']),
    ('Monthly plans', ['<ul><li>Plans are billed monthly in advance and renew until you stop them.</li><li>To cancel, email us before your next billing date. The plan ends at the end of the month you have paid for, and you are not billed again.</li><li>Fees for a month in which work has started are not refunded, because the team and tools for that month are already committed to you.</li><li>If we have not started work within 7 days of your first payment, you can cancel for a full refund.</li></ul>']),
    ('Projects and one-time work', ['<ul><li>Projects such as websites, shoots or a batch of edits are usually billed as an advance and a balance, as set out in the quote.</li><li>Once work begins (planning, booking a shoot or starting design), the advance is kept against the milestones completed.</li><li>If a project is cancelled midway, you pay for the milestones completed and receive those files; any part of the advance that covers work not yet started is refunded.</li><li>Shoot costs paid to third parties, such as studios, travel, props or talent, are refundable only to the extent those parties refund us.</li></ul>']),
    ('Third-party costs', ['Advertising spend is paid by you to Meta, Google or other platforms directly and is governed by their refund rules. Software, domains, templates or stock media bought on your behalf at your request are not refundable once bought.']),
    ('If something goes wrong', ['If a deliverable does not match the agreed scope, tell us within 7 days of delivery and we will revise it within the revisions in your scope. If we cannot put it right, we will refund the fee for that deliverable.']),
    ('How refunds are paid', ['Approved refunds are paid to the original payment method or bank account within 7 to 10 business days. Bank or payment-gateway charges, if any, may be deducted.']),
    ('Delivery', ['All our services are delivered digitally, by email, shared drive or directly in your accounts. We do not ship physical goods.']),
    ('Contact', [f'{e(WE)}, {e(COMPANY["address"])}. Email <a href="mailto:{EMAIL}">{EMAIL}</a> with "Refund" in the subject.']),
]

def refund_policy():
    return legal_page('/refund-policy', 'Refund and Cancellation Policy | Nxtlvl Social', 'When Nxtlvl Social plans and projects can be cancelled, which fees are refundable, how refunds are paid, and how our digital services are delivered.',
                      'Refund and cancellation policy', 'How cancelling works for monthly plans and projects, and when you get money back.', REFUND, updated='15 December 2026')

def privacy():
    return legal_page('/privacy', 'Privacy Policy | Nxtlvl Social', 'How Nxtlvl Social collects and uses personal data when you use the site or contact us, and the rights you have under India\'s DPDP Act.',
                      'Privacy policy', 'What we collect, why, and the choices you have. On this website that is only what you send us' + (' and anonymous visit counts, with no cookies.' if CF_ANALYTICS_TOKEN else ', with no cookies and no tracking.') + ' Our software, the Nxtlvl Platform, has <a href="#nxtlvl-platform">its own section</a>.', PRIVACY, updated='28 December 2026', modified='2026-12-28')

def data_deletion():
    return legal_page('/data-deletion', 'Delete Your Data | Nxtlvl Social', 'How to disconnect Instagram or Facebook from the Nxtlvl Platform, delete your whole account, remove the app inside Facebook, or ask us by email.',
                      'Delete your data', 'How to remove what the Nxtlvl Platform (app.nxtlvlsocial.ai) holds about you, in the app or by email.', DATA_DELETION, updated='28 December 2026', modified='2026-12-28')

def terms():
    return legal_page('/terms', 'Terms of Service | Nxtlvl Social', 'The terms for using the Nxtlvl Social website and services: subscriptions, payment, approvals, ownership, results and liability.',
                      'Terms of service', 'The ground rules for working with us. Your written scope adds the specifics.', TERMS, updated='15 December 2026')

TECH_FAQ = [
    ('How is an AI startup different from an agency that uses AI?', ['An agency that uses AI still sells people\'s hours and adds tools on top. Nxtlvl Social is built around software from the start: six specialist agents do the repetitive parts of marketing, automation and reporting from one shared brief, and a small senior team does strategy, creative direction and the final check. Because the agents carry the volume, the same scope needs fewer paid hours, which is why a plan is built to cost less.']),
    ('Which AI models do the agents use?', ['The agents run on large language and image models from OpenAI, Anthropic and Google, chosen per task and swapped as better models arrive. What is ours is the workflow around them: the briefs, the brand memory, the review steps, the integrations with WhatsApp, Instagram, Meta and Google, and the reporting.']),
    ('Is any of this proprietary?', ['The agent workflows, the review and approval system, the brand memory per client and the reporting layer are built and maintained by us. The underlying models are licensed from their providers, as they are for every company in this field.']),
    ('How do you keep AI from making mistakes with my brand?', ['Three ways. Every agent works from a written brand brief and examples you have approved. Content, ads and reports are checked by a person, and nothing is published without your approval. The Reply Agent answers only from replies you have approved, and hands any conversation it is unsure about, or that involves money, a complaint or a medical question, to a person.']),
    ('How is this scalable?', ['Adding a client adds setup work and a few hours of a strategist\'s week: a brand brief, connected accounts and the answers the Reply Agent may give. The agents do the volume work, so the team grows more slowly than the client list. The next step is a self-serve platform (in development), so a business can run the same system itself and reach our team on WhatsApp or email when it needs help.']),
    ('Is my data safe?', ['Your accounts stay yours and we connect through official platform tools. Customer conversations are processed to answer and log them, stored in your CRM or sheet, and handled under India\'s DPDP Act. We do not sell data or train public models on it. Our <a href="/privacy">privacy policy</a> has the detail.']),
]

def technology():
    crumbs = [('/', 'Home'), ('/technology', 'Technology')]
    agents = [('Content Agent', 'Researches trends and your best posts, then drafts hooks, scripts and captions in your voice.'),
              ('Reply Agent', 'Answers Instagram, WhatsApp and website enquiries in seconds, in English or Hinglish, qualifies the lead and books.'),
              ('Ads Agent', 'Builds and tests creatives and audiences on Meta and Google, and moves budget to what converts.'),
              ('Edit Agent', 'Cuts reels, adds captions and covers, and prepares versions for each platform.'),
              ('SEO Agent', 'Finds the questions your buyers ask, drafts pages and answers, and checks search and AI visibility.'),
              ('Report Agent', 'Pulls numbers from every channel into one plain-language monthly report and flags what to change.')]
    ag_html = ''.join(f'<div data-rise><img src="/img/agent-{n.split()[0].lower()}.webp" width="88" height="88" alt="{n}, one of the Nxtlvl AI agents" loading="lazy" decoding="async"><b>{n}</b><span>{d}</span></div>' for n, d in agents)
    loop = [('Brief', 'Your brand, voice, customers and goals, written once and kept current. Every agent reads it.'),
            ('Draft', 'Agents research, write, design, edit and reply. A first draft takes minutes.'),
            ('Review', 'A strategist, editor or designer checks content, ads and reports for accuracy, voice and quality.'),
            ('Approve', 'You see posts, ads and reports before they go out. Approve with one tap, or reply with what to change.'),
            ('Learn', 'Results flow back into the brief, so next month starts from what worked.')]
    loop_html = ''.join(f'<div class="step2"><span class="dot" aria-hidden="true"></span><h3>{t}</h3><p>{d}</p></div>' for t, d in loop)
    app = {'@type': 'SoftwareApplication', '@id': f'{SITE}/technology#platform', 'name': 'Nxtlvl growth platform', 'applicationCategory': 'BusinessApplication', 'operatingSystem': 'Web',
           'description': 'An all-in-one AI workspace by Nxtlvl AI for social media growth: trend research, account audits, scripts, reel creation, scheduling and comment and DM automation, with a connection to AI assistants through MCP. In development; subscribers get early access.',
           'featureList': ['Trend research', 'Account audit', 'Script and caption writing in English and Hinglish', 'Reel creation', 'Scheduling to social platforms', 'Comment and DM automation', 'MCP connection to AI assistants'],
           'creator': {'@id': f'{SITE}/#org'}, 'offers': {'@type': 'Offer', 'availability': 'https://schema.org/PreOrder', 'url': f'{SITE}/contact?need=platform'}}
    body = f"""
<section class="frame" data-sec aria-labelledby="ph-h"><div class="ph">
  <div class="tile main" data-rise>{crumbs_html(crumbs)}<h1 id="ph-h">Marketing, built as software</h1>
    <p class="lead soft">How six specialist AI agents, a human review loop and one shared brief let a small senior team take on the volume of a full marketing department.</p></div>
  <aside class="tile night aside" data-rise aria-labelledby="glance-h"><h2 id="glance-h">In short</h2><dl>
    <div><dt>The product</dt><dd>An agent system for marketing, automation and reporting, run for clients today; next, an all-in-one growth platform (in development)</dd></div>
    <div><dt>What is ours</dt><dd>The workflows, brand memory, review loop, integrations and reporting</dd></div>
    <div><dt>Models</dt><dd>OpenAI, Anthropic and Google, chosen per task</dd></div>
    <div><dt>Built for</dt><dd>Indian businesses: WhatsApp-first, Hinglish, rupee budgets</dd></div></dl></aside>
</div></section>
<section class="sec frame" data-sec aria-labelledby="ag-h">
  <div class="sec-head"><h2 id="ag-h" data-rise>Six agents, one brief</h2><p class="soft" data-rise>Each agent does one job well and reads the same brand brief, so a café's reel, its WhatsApp replies and its ad all sound like the same business.</p></div>
  <div class="items">{ag_html}</div>
</section>
<section class="sec frame" data-sec aria-labelledby="loop-h">
  <div class="sec-head"><h2 id="loop-h" data-rise>The review loop</h2><p class="soft" data-rise>Content, ads and reports are checked by a person before they go out. Customer replies run on answers you have approved, and a person reviews those conversations regularly.</p></div>
  <div class="steps2 five" data-rise>{loop_html}</div>
</section>
<section class="sec frame" data-sec aria-labelledby="built-h"><div class="who">
  <div class="tile" data-rise><h2 id="built-h">What we have built so far</h2><p class="soft">The platform is next, but the system behind it already runs our work every day. These are built and maintained by our own team.</p></div>
  <div class="list">
    <div data-rise><span><b>Agent workflow library.</b> Content, video, captions, SEO and ads run on agent workflows we keep in version control, with a brand kit, settings and a checklist for every client.</span></div>
    <div data-rise><span><b>Video as code.</b> Reels and motion graphics are built from code templates, so each client's captions, colours and end cards are reused and render the same every time.</span></div>
    <div data-rise><span><b>Nxtlvl Ledger.</b> Our finance system for Indian rules: GST invoices numbered by financial year, a UPI QR code on every invoice, and bank statements from any Indian bank imported and matched to invoices.</span></div>
    <div data-rise><span><b>This website and its lead API.</b> Our own code: pages built for Google and AI search, and a booking form that sends every enquiry straight to the team.</span></div>
  </div>
</div></section>
<section class="sec frame" data-sec aria-labelledby="scale-h"><div class="who">
  <div class="tile night" data-rise><h2 id="scale-h">Why it costs less and scales</h2><p class="soft">An agency adds people as it adds clients. We add a brief and a few hours of a strategist's week, because the agents carry the volume.</p></div>
  <div class="list">
    <div data-rise>Quotes in writing before any work starts, so you can compare them with an agency's quote for the same deliverables</div>
    <div data-rise>Replies in seconds, including at 2 am on a Sunday</div>
    <div data-rise>One set of agent workflows for a café, a clinic, a D2C brand and a real-estate broker</div>
    <div data-rise>Our own page, @ai.nxtlvl, as the test bench: 13.7K followers from 42 posts (December 2026)</div>
    <div data-rise>Next: the self-serve platform, so businesses run the system themselves, with our team on WhatsApp or email when they need help</div>
  </div>
</div></section>
<section class="sec frame" data-sec aria-labelledby="plat-h">
  <div class="tile platform" data-rise>
    <div style="display:grid;gap:18px"><h2 id="plat-h">The Nxtlvl growth platform</h2>
      <p class="soft">In development: one AI workspace that runs a brand's social growth end to end, from what to post to posting it. A product of Nxtlvl AI.</p>
      <ol class="mods">
        <li><b>Trends</b> Finds what is working in your niche and on competitors' pages this week.</li>
        <li><b>Audit</b> Checks your profile and recent posts, and says what to fix first.</li>
        <li><b>Script</b> Writes hooks, scripts and captions in your voice, in English or Hinglish.</li>
        <li><b>Create</b> Turns an approved script into a ready-to-post reel with captions.</li>
        <li><b>Schedule and automate</b> Posts to your socials on time and replies to comments and DMs.</li>
      </ol>
      <p class="small soft">It will also connect to Claude and other AI assistants through MCP (Model Context Protocol, a standard way to plug tools into AI assistants), so a business can run it from the chat it already uses. Early access opens to our subscribers first.</p>
      <div class="btns"><a class="btn btn-primary" href="/contact?need=platform">Join the waitlist {icon('arrow')}</a></div></div>
    <div class="prompt" data-ui aria-hidden="true"><div class="in-p"><b>Make a Diwali offer reel for my café</b><i>{icon('arrow')}</i></div>
      <div class="outs"><div><b>Idea</b>Behind the counter at 6 am, one sweet at a time</div><div><b>Script</b>0:00 hook · 0:04 offer · 0:22 call to action</div><div><b>Reel</b><i></i></div></div></div>
  </div>
</section>
{faq_block(TECH_FAQ, 'Technology, answered')}
{close_row('See the system run on your business', 'Book a free 20-minute call. We show the agents working on a brand like yours, then send a written scope and quote you can keep.')}
"""
    return page('/technology', 'How Nxtlvl Works: 6 AI Agents and Human Review',
                'How Nxtlvl Social works: six specialist AI agents, a human review loop and one shared brief let a small senior team do the work of a marketing department.',
                body, '/technology', crumbs, [faq_schema(TECH_FAQ), app])

def not_found():
    body = f'''<section class="frame" data-sec aria-labelledby="nf-h"><div class="ph"><div class="tile main" style="grid-column:1/-1"><h1 id="nf-h">This page took a different route</h1>
<p class="lead soft">The page you are looking for has moved or no longer exists.</p>
<div class="btns"><a class="btn btn-primary" href="/">Go to the home page</a><a class="btn btn-light" href="/contact">Contact us</a></div></div></div></section>'''
    return page('/404', 'Page not found | Nxtlvl Social', 'This page could not be found.', body, noindex=True)

# ---------------------------------------------------------------- industries and guides
AGENT_CHATS = [
    ('violet', 'Content Agent', 'Writing', 'Researches trends and your best posts, then drafts hooks, scripts and captions.', '3 hooks ready for Friday\'s reel',
     ['I studied your top 20 posts and this week\'s trends. Three hooks for Friday\'s reel:<ol><li>The one mistake people make when ordering coffee</li><li>60 seconds inside our kitchen at 7 am</li><li>We tested 3 brunch offers. Here is the winner.</li></ol>'],
     'use hook 2', ['Done. The script, shot list and captions for hook 2 are in your calendar. Your strategist reviews them at 4 pm.']),
    ('green', 'Reply Agent', 'Online 24/7', 'Answers DMs, comments and WhatsApp messages in your voice, and books appointments.', '47 messages answered overnight',
     ['Overnight I answered 47 messages on Instagram and WhatsApp. 9 asked for prices, 6 booked a table, and 2 need you.'],
     'show me the 2', ['Priya wants a cake for 20 people on Saturday, and Rahul asked about a corporate lunch for 40. I have drafted both replies, so you only need to tap send.']),
    ('orange', 'Ads Agent', 'Optimising', 'Watches Meta and Google campaigns daily and moves budget to what converts.', 'Creative B is 38% cheaper per lead',
     ['Creative B is bringing leads at ₹62, 38% cheaper than A. Shall I move ₹2,000 from A to B?'],
     'yes, move it', ['Moved. I will check again tomorrow at 9 am and tell you if the cost per lead changes.']),
    ('pink', 'Edit Agent', 'Rendering', 'Rough-cuts reels with captions and beats, so editors spend their time on the finish.', 'Reel v2 ready: 0:28',
     ['Reel v2 is ready: 0:28, captions on, cuts on the beat. Your editor has finished the colour grade.'],
     'send it to the client', ['Sent to Café Aroma on WhatsApp for approval. I will tell you the moment they reply.']),
    ('blue', 'SEO Agent', 'Researching', 'Finds the questions buyers search for and drafts the answers, for Google and for AI assistants.', '2 new FAQ answers drafted',
     ['Two questions people search for near you have no answer on your website: "Is there parking near Café Aroma in Hauz Khas?" and "Do you take table bookings for groups?". I drafted both answers.'],
     'publish them', ['Published and submitted to Google for indexing. I will check where the pages rank next Monday.']),
    ('teal', 'Report Agent', 'Counting', 'Pulls every channel into one plain-language monthly report, with next month\'s plan.', 'November report is ready',
     ['November is done: reach up 31%, 114 enquiries and 63 bookings. Next month\'s plan focuses on weekday lunch offers.'],
     'share it with the team', ['Shared with 3 people as a PDF and a one-page summary.']),
]

AGENT_STEPS = {
    'Content Agent': (['Scanned your top 20 posts', 'Checked this week\'s trends', 'Drafted 3 hooks'], 'Added to calendar · Friday 6 pm'),
    'Reply Agent': (['Read 47 new messages', 'Answered FAQs in your voice', 'Flagged 2 for you'], '2 replies drafted · tap to send'),
    'Ads Agent': (['Pulled Meta ads data', 'Compared cost per lead', 'Found a winner'], '₹2,000 moved · Creative A → B'),
    'Edit Agent': (['Cut to the beat', 'Burned in captions', 'Colour graded'], 'Sent on WhatsApp · awaiting approval'),
    'SEO Agent': (['Checked 40 keywords', 'Found 2 missing answers', 'Wrote FAQ answers'], '2 answers live · submitted to Google'),
    'Report Agent': (['Pulled 5 channels', 'Compared with October', 'Wrote next month\'s plan'], 'PDF shared · 3 people'),
}
SPIN = '<span class="sp-i" aria-hidden="true"><svg viewBox="0 0 16 16"><circle cx="8" cy="8" r="6"/><path d="M4.5 8.2l2.3 2.3 4.7-4.9"/></svg></span>'

def agent_app():
    tabs, panels = [], []
    for i, (col, name, state, role, preview, first, ask, reply) in enumerate(AGENT_CHATS):
        sel = 'true' if i == 0 else 'false'
        tabs.append(f'<button class="aa-tab" role="tab" id="aa-t{i}" aria-controls="aa-p{i}" aria-selected="{sel}" tabindex="{0 if i == 0 else -1}">'
                    f'<img src="/img/agent-{name.split()[0].lower()}.webp" width="40" height="40" alt=""><span><b>{name}</b><small>{preview}</small></span><i class="aa-prog" aria-hidden="true"></i></button>')
        steps, receipt = AGENT_STEPS[name]
        chips = ''.join(f'<span class="stp">{SPIN}{x}</span>' for x in steps)
        msgs = (f'<div class="steps" data-m data-steps>{chips}</div>' + ''.join(f'<div class="am" data-m>{m}</div>' for m in first) +
                f'<div class="um" data-m>{ask}</div><div class="aa-new" data-m><span>New</span></div>' +
                ''.join(f'<div class="am" data-m>{m}<span class="rcpt"><i aria-hidden="true"><svg viewBox="0 0 12 12" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M2.5 6.2l2.3 2.3 4.7-5"/></svg></i>{receipt}</span></div>' for m in reply))
        panels.append(f'<div class="aa-panel" role="tabpanel" id="aa-p{i}" aria-labelledby="aa-t{i}"{"" if i == 0 else " hidden"}>'
                      f'<div class="aa-head"><img src="/img/agent-{name.split()[0].lower()}.webp" width="44" height="44" alt=""><div><b>{name}</b><small>{role}</small></div><span class="state">{state}</span></div>'
                      f'<div class="aa-msgs">{msgs}<div class="aa-typing" aria-hidden="true"><span class="think">{name.split()[0]} Agent is thinking</span><i></i><i></i><i></i></div></div></div>')
    return f'''<div class="agentapp" data-ui data-agentapp data-settle data-rise>
    <aside class="aa-side"><div class="aa-pins" aria-hidden="true"><span><img src="/img/pin-nextyy.webp" width="56" height="56" alt=""><small>Nextyy</small></span><span><img src="/img/pin-strategist.webp" width="56" height="56" alt=""><small>Strategist</small></span></div>
      <div class="aa-list" role="tablist" aria-label="Your AI agents">{"".join(tabs)}</div>
      <div class="aa-me"><span>CA</span>Café Aroma · example</div></aside>
    <div class="aa-main">{"".join(panels)}<div class="aa-input" aria-hidden="true"><span>+</span><em data-ph>Message your agents</em><span class="mic"><b></b><b></b><b></b><b></b><b></b></span><i></i></div></div>
  </div>'''


VIDEO_DIR = os.path.join(os.path.dirname(HERE), 'website', 'video')
def video_block(name, label, ratio='16 / 9'):
    """A muted looping clip that plays only on screen; empty until website/video/<name>.mp4 exists."""
    if not os.path.exists(os.path.join(VIDEO_DIR, name + '.mp4')):
        return ''
    webm = f'<source src="/video/{name}.webm" type="video/webm">' if os.path.exists(os.path.join(VIDEO_DIR, name + '.webm')) else ''
    return (f'<figure class="vframe" data-rise style="aspect-ratio:{ratio}"><video data-autoplay muted loop playsinline preload="none" poster="/video/{name}.jpg" aria-label="{label}">'
            f'{webm}<source src="/video/{name}.mp4" type="video/mp4"></video></figure><p class="vcap">{label}</p>')

VIDEO_META = {
    'v-hero': dict(name='Nxtlvl Social: your AI growth team in 22 seconds',
                   description='How Nxtlvl Social works: AI agents answer customer messages on WhatsApp and Instagram in seconds, plan content, run ads, '
                               'capture every lead into your CRM, and a person checks every result. Ends with our own Instagram growth: 1.0M views in 30 days.',
                   duration='PT22S', upload='2026-11-22'),
    'work-iamlemon': dict(name='iamlemon website launch reel, edited by Nxtlvl Social',
                   description='A 28-second vertical launch reel for iamlemon, a backpack brand for kids: talking-head edit, word-by-word captions, website and product screen inserts and a branded end card. Edited by Nxtlvl Social.',
                   duration='PT28S', upload='2026-12-08'),
}
def video_schema(name):
    """VideoObject for Google video results; only once website/video/<name>.mp4 and its poster exist."""
    m = VIDEO_META.get(name)
    if not m or not os.path.exists(os.path.join(VIDEO_DIR, name + '.mp4')):
        return []
    return [{'@type': 'VideoObject', '@id': f'{SITE}/#video-{name}', 'name': m['name'], 'description': m['description'],
             'thumbnailUrl': f'{SITE}/video/{name}.jpg', 'contentUrl': f'{SITE}/video/{name}.mp4', 'uploadDate': m['upload'],
             'duration': m['duration'], 'publisher': {'@id': f'{SITE}/#org'}, 'inLanguage': 'en-IN', 'isFamilyFriendly': True}]

from guides import GUIDES
from industries import INDUSTRIES

def guide_words(g, everything=False):
    """Words in a guide's article body (Article wordCount); with everything=True, the questions and answers too (read time)."""
    text = g['answer'] + ' ' + ' '.join(' '.join(p) for _, p in g['sections'])
    if everything:
        text += ' ' + ' '.join(q + ' ' + ' '.join(a) for q, a in g['faqs'])
    return len(re.sub(r'<[^>]+>', ' ', text).split())

def read_time(g):
    return f'{max(2, round(guide_words(g, True) / 210))} min read'

def guide_cards(slugs=None):
    by = {g['slug']: g for g in GUIDES}
    picked = [by[x] for x in slugs] if slugs else GUIDES
    return ''.join(f'<a class="tile guide" href="/guides/{g["slug"]}" data-tag="{g["tag"]}"><img src="/img/guide-{g["slug"]}-640.webp" width="640" height="360" loading="lazy" decoding="async" alt=""><span class="tag">{g["tag"]} · {read_time(g)}</span><h3>{g["h1"]}</h3><p>{g["desc"]}</p><span class="go">Read the guide {icon("arrow")}</span></a>' for g in picked)

def with_brand(title):
    """Page titles carry the brand only while the whole title stays within 60 characters."""
    return title + ' | Nxtlvl' if len(html.unescape(title)) <= 51 else title

GUIDE_CTA = {   # the sidebar offer on a guide, by its related service
    '/ai-marketing': ('Want this run for you?', 'Our agents draft the posts and ads, a strategist checks them, and you approve what goes out.'),
    '/ai-automation': ('Want this set up for you?', 'We connect WhatsApp and Instagram, write the replies with you, and hand over to your team when a person is needed.'),
    '/creative-studio': ('Want this shot and edited?', 'We plan the shoot, edit the reels and hand over files you own.'),
    '/website-development': ('Want a site built this way?', 'We design, write and build it, then check speed, schema and the enquiry form before launch.'),
    '/software-development': ('Want a quote for your build?', 'Tell us the process you want to fix. We reply with a written scope, timeline and price.'),
}

def h1_attr(text):
    """Inner-page headlines over 45 characters take the smaller size (site.css .ph .main h1.long) so they stay within three lines."""
    return ' class="long"' if len(html.unescape(re.sub(r'<[^>]+>', '', text))) > 45 else ''


def label_tables(markup):
    """Phones show each table row as a stacked card (site.css), so every cell carries its column heading as data-label.
    The roles keep the table readable by screen readers when the cells stop being laid out as a table."""
    def table(m):
        heads = [e(html.unescape(re.sub(r'<[^>]+>', '', h)).strip()) for h in re.findall(r'<th>(.*?)</th>', m.group(0), re.S)]
        def row(r):
            it = iter(heads)
            return re.sub(r'<td>', lambda _: f'<td role="cell" data-label="{next(it, "")}">', r.group(0))
        t = re.sub(r'<tr>.*?</tr>', row, m.group(0), flags=re.S)
        for tag, role in (('table', 'table'), ('thead', 'rowgroup'), ('tbody', 'rowgroup'), ('tr', 'row'), ('th', 'columnheader')):
            t = t.replace(f'<{tag}>', f'<{tag} role="{role}">')
        return t
    return re.sub(r'<table>.*?</table>', table, markup, flags=re.S)

def guide_page(g):
    path = f'/guides/{g["slug"]}'
    crumbs = [('/', 'Home'), ('/guides', 'Guides'), (path, g['h1'])]
    body_html = label_tables(''.join(f'<h2 id="s{i}">{t}</h2>' + ''.join(x if x.startswith('<') else f'<p>{x}</p>' for x in paras) for i, (t, paras) in enumerate(g['sections'])))
    toc = ''.join(f'<li><a href="#s{i}">{t}</a></li>' for i, (t, _) in enumerate(g['sections']))
    art = {'@type': 'Article', '@id': SITE + path + '#article', 'headline': html.unescape(g['h1']), 'description': g['desc'], 'image': f'{SITE}/img/og-{g["slug"]}.jpg',
           'author': {'@id': f'{SITE}/#org'}, 'publisher': {'@id': f'{SITE}/#org'}, 'datePublished': g['published'], 'dateModified': g['updated'],
           'mainEntityOfPage': SITE + path, 'inLanguage': 'en-IN', 'about': g['tag'], 'articleSection': g['tag'], 'wordCount': guide_words(g)}
    stamp = lambda label, iso: f'<span>{label} <time datetime="{iso}">{nice_date(iso)}</time></span>'
    dates = stamp('Published', g['published']) + (stamp('Updated', g['updated']) if g['updated'] != g['published'] else '')
    related = [x['slug'] for x in GUIDES if x['slug'] != g['slug'] and x['tag'] == g['tag']]
    related += [x['slug'] for x in GUIDES if x['slug'] != g['slug'] and x['slug'] not in related]
    cta_h, cta_p = GUIDE_CTA.get(g['service'], ('Want this done for you?', 'Our agents and team set it up and run it, on one monthly plan.'))
    inds = [x for x in INDUSTRIES if g['slug'] in x['guides']] or INDUSTRIES
    ind_links = ', '.join(f'<a href="/industries/{x["slug"]}">{x["name"]}</a>' for x in inds)
    body = f'''<div class="progress" aria-hidden="true"><i></i></div>
<section class="frame" data-sec aria-labelledby="ph-h"><div class="ph" style="grid-template-columns:1fr">
  <div class="tile main gh" data-rise style="min-height:0">{crumbs_html(crumbs)}<h1 id="ph-h"{h1_attr(g["h1"])} style="max-width:24ch">{g["h1"]}</h1>
    <p class="meta"><span>{g["tag"]}</span><span>{read_time(g)}</span><span>By the <a href="/about#founders">Nxtlvl Social team</a></span>{dates}</p></div>
</div></section>
<div class="frame cover" data-rise><img src="/img/guide-{g["slug"]}-1280.webp" srcset="/img/guide-{g["slug"]}-640.webp 640w, /img/guide-{g["slug"]}-1280.webp 1280w" sizes="(max-width: 1280px) 100vw, 1280px" width="1280" height="720" alt="{g["cover_alt"]}" fetchpriority="high"></div>
<section class="sec frame" style="padding-top:48px" data-sec><div class="article">
  <article class="body" data-rise><div class="answer"><b>The short answer</b><p>{g["answer"]}</p></div>{body_html}</article>
  <aside><div class="tile toc"><h2>On this page</h2><ol>{toc}</ol></div>
    <div class="tile violet"><p style="font-family:var(--display);font-weight:600;font-size:20px;letter-spacing:-0.02em;line-height:1.2">{cta_h}</p><p class="soft" style="margin:10px 0 16px;font-size:15px">{cta_p}</p><a class="btn btn-white" href="/contact?need={g["need"]}">Book a free call</a></div>
    <div class="tile t2"><p class="small soft">Related service</p><p style="margin-top:6px"><a href="{g["service"]}">{dict((u, n) for u, n, *_ in SERVICES)[g["service"]]}</a></p>
      <p class="small soft" style="margin-top:14px">By industry</p><p style="margin-top:6px">{ind_links}</p></div></aside>
</div></section>
{faq_block(g["faqs"], 'Questions, answered')}
<section class="sec frame" data-sec aria-labelledby="rel-h"><div class="sec-head"><h2 id="rel-h" data-rise>Keep reading</h2></div><div class="guides">{guide_cards(related[:3])}</div></section>
{close_row()}
'''
    return page(path, with_brand(g['title']), g['desc'], body, '/guides', crumbs, [art, faq_schema(g['faqs'])], og_image=f'/img/og-{g["slug"]}.jpg',
                og_type='article', modified=g['updated'], published=g['published'])

def guides_hub():
    crumbs = [('/', 'Home'), ('/guides', 'Guides')]
    tags = []
    for g in GUIDES:
        if g['tag'] not in tags:
            tags.append(g['tag'])
    tagbtns = ''.join(f'<button type="button" aria-pressed="false" data-f="{t}">{t}</button>' for t in tags)
    body = f'''
<section class="frame" data-sec aria-labelledby="ph-h"><div class="ph">
  <div class="tile main" data-rise>{crumbs_html(crumbs)}<h1 id="ph-h">Guides for Indian businesses</h1>
    <p class="lead">Plain-language guides from Nxtlvl Social on what marketing, WhatsApp automation, CRM, websites and software cost in India, and how to set them up. Every figure shows where it comes from.</p></div>
  <aside class="tile night aside" data-rise><h2>Start here</h2><dl><div><dt>New to AI marketing?</dt><dd><a href="/guides/ai-marketing-for-small-business-india">AI marketing for small businesses</a></dd></div>
    <div><dt>Agency, in-house hire or AI team?</dt><dd><a href="/guides/agency-vs-in-house-vs-ai-team">The three compared</a></dd></div>
    <div><dt>Drowning in WhatsApp messages?</dt><dd><a href="/guides/whatsapp-automation-for-business">WhatsApp automation for business</a></dd></div>
    <div><dt>What does WhatsApp charge per message?</dt><dd><a href="/guides/whatsapp-business-api-pricing-india">WhatsApp Business API pricing in India</a></dd></div>
    <div><dt>Comparing quotes?</dt><dd><a href="/guides/social-media-management-cost-india">What social media management costs</a></dd></div>
    <div><dt>Planning Meta ads?</dt><dd><a href="/guides/meta-ads-budget-india">How much to spend on Meta ads</a></dd></div></dl></aside>
</div></section>
<section class="sec frame" data-sec aria-label="All guides">
  <div class="chips-f" role="group" aria-label="Filter guides by topic"><button type="button" class="on" aria-pressed="true" data-f="">All</button>{tagbtns}</div>
  <div class="guides" data-filter>{guide_cards()}</div></section>
{close_row()}
'''
    coll = {'@type': 'CollectionPage', '@id': f'{SITE}/guides#list', 'name': 'Guides for Indian businesses',
            'hasPart': [{'@type': 'Article', 'headline': html.unescape(g['h1']), 'url': f'{SITE}/guides/{g["slug"]}'} for g in GUIDES]}
    return page('/guides', 'AI Marketing & Automation Guides for India | Nxtlvl',
                'Plain guides on what marketing, WhatsApp automation, CRM, websites and software cost in India, and how to set them up, with the working shown.', body, '/guides', crumbs, [coll],
                modified=max(g['updated'] for g in GUIDES))

# ---------------------------------------------------------------- industries
def industry_cards(skip=None):
    return ''.join(f'<a class="tile engine" href="/industries/{x["slug"]}" data-rise><i class="e-ic" aria-hidden="true">{icon(x["icon"])}</i><b>{x["name"]}</b><span>{x["card"]}</span></a>'
                   for x in INDUSTRIES if x['slug'] != skip)

def og_or_default(src):
    return src if os.path.exists(os.path.join(OUT, src.strip('/'))) else '/og-image.png'

def industry_page(d):
    path = f'/industries/{d["slug"]}'
    crumbs = [('/', 'Home'), ('/industries', 'Industries'), (path, d['name'])]
    a = icon('arrow')
    names = dict((u, (n, s)) for u, n, s, *_ in SERVICES)
    facts_html = ''.join(f'<div><dt>{k}</dt><dd>{v}</dd></div>' for k, v in d['facts'])
    pains = ''.join(f'<div data-rise><b>{t}</b><span>{x}</span></div>' for t, x in d['pains'])
    fields = ''.join('<div class="field" data-rise>' + ('<h2 id="setup-h">What we set up</h2>' if i == 0 else '<span></span>') +
                     f'<div class="clause"><p>{t}</p><p>{x}</p></div></div>' for i, (t, x) in enumerate(d['setup']))
    fl = d['flow']
    steps = ''.join(('<div class="hot">' if i == fl['hot'] else '<div>') + f'{t} <small>{s}</small></div>' for i, (t, s) in enumerate(fl['steps']))
    flow = f'<div class="frag" data-ui><div class="fbox"><div class="fhead">{fl["head"]} <small>Example</small></div><div class="flow">{steps}</div></div></div>'
    body_html = label_tables(''.join(f'<h2 id="s{i}">{t}</h2>' + ''.join(x if x.startswith('<') else f'<p>{x}</p>' for x in paras) for i, (t, paras) in enumerate(d['sections'])))
    toc = ''.join(f'<li><a href="#s{i}">{t}</a></li>' for i, (t, _) in enumerate(d['sections']))
    rules = ''
    if d.get('rules'):
        r = d['rules']
        li = lambda xs: ''.join(f'<li>{x}</li>' for x in xs)
        rules = (f'<section class="rules" id="rules" aria-labelledby="rules-h"><h2 id="rules-h">{r["title"]}</h2><p>{r["intro"]}</p>'
                 f'<div class="rules-2"><div class="ok"><h3>What is fine</h3><ul>{li(r["allowed"])}</ul></div><div class="no"><h3>What to avoid</h3><ul>{li(r["avoid"])}</ul></div></div>'
                 f'<p class="small">{r["note"]}</p></section>')
        toc += f'<li><a href="#rules">{r["title"]}</a></li>'
    svc_links = ''.join(f'<li><a href="{u}">{names[u][0]}</a></li>' for u in d['services'])
    svc = {'@type': 'Service', '@id': SITE + path + '#service', 'name': html.unescape(d['title']), 'serviceType': names[d['services'][0]][0], 'url': SITE + path, 'description': d['desc'],
           'provider': {'@id': f'{SITE}/#org'}, 'areaServed': AREA, 'availableLanguage': ['English', 'Hindi'], 'audience': {'@type': 'BusinessAudience', 'audienceType': d['audience']}}
    body = f'''
<section class="frame" data-sec aria-labelledby="ph-h"><div class="ph">
  <div class="tile main" data-rise>{crumbs_html(crumbs)}<h1 id="ph-h"{h1_attr(d["h1"])}>{d["h1"]}</h1><p class="lead soft">{d["lead"]}</p>
    <div class="btns"><a class="btn btn-primary" href="/contact?need={d["need"]}">Book a free call {a}</a><a class="btn btn-light" href="#setup">What we set up</a></div></div>
  <aside class="tile night aside" data-rise aria-labelledby="glance-h"><h2 id="glance-h">{d["name"]} at a glance</h2><dl>{facts_html}</dl></aside>
</div></section>
<section class="sec frame" data-sec aria-labelledby="pain-h">
  <div class="sec-head"><h2 id="pain-h" data-rise>Where the enquiries go missing</h2></div>
  <div class="items">{pains}</div>
</section>
<section class="sec" id="setup" data-sec aria-labelledby="setup-h"><div class="fields short">{fields}</div></section>
<section class="sec frame" data-sec aria-labelledby="look-h">
  <div class="sec-head"><h2 id="look-h" data-rise>What it looks like</h2></div>
  <div class="cells two">
    <div class="cell" data-rise><div class="txt"><b>One enquiry, start to finish</b><span>An example of what the Reply Agent does with a new message. The questions and answers are written with you before anything goes live.</span></div>{flow}</div>
    <div class="cell rev" data-rise><div class="txt"><b>Every enquiry counted</b><span>Enquiries, bookings and reply times, week by week, in one monthly report.</span></div>{FRAG["report"].replace("Leads by week", "Enquiries by week").replace("Leads rising", "Enquiries rising")}</div>
  </div>
</section>
<section class="sec frame" data-sec><div class="article">
  <article class="body" data-rise>{body_html}{rules}</article>
  <aside><div class="tile toc"><h2>On this page</h2><ol>{toc}</ol></div>
    <div class="tile violet"><p style="font-family:var(--display);font-weight:600;font-size:20px;letter-spacing:-0.02em;line-height:1.2">See it on your own enquiries</p><p class="soft" style="margin:10px 0 16px;font-size:15px">A free 20-minute call. We look at how enquiries reach you today, then send a written scope and quote.</p><a class="btn btn-white" href="/contact?need={d["need"]}">Book a free call</a></div>
    <div class="tile t2"><p class="small soft">Services used here</p><ul class="plain">{svc_links}</ul></div></aside>
</div></section>
{faq_block(d["faqs"], f'{d["name"]}: questions, answered')}
<section class="sec frame" data-sec aria-labelledby="rel-h"><div class="sec-head"><h2 id="rel-h" data-rise>Guides that go with this</h2></div><div class="guides">{guide_cards(d["guides"])}</div></section>
<section class="sec frame" data-sec aria-labelledby="more-h">
  <div class="sec-head"><h2 id="more-h" data-rise>Other industries</h2></div>
  <div class="h-row h3">{industry_cards(skip=d["slug"])}</div>
</section>
{close_row(d["close_title"], d["close_sub"])}
'''
    return page(path, with_brand(d['title']), d['desc'], body, '/industries', crumbs, [svc, faq_schema(d['faqs'])],
                og_image=og_or_default(f'/img/og-industry-{d["slug"]}.jpg'), modified=d['updated'])

IND_FAQ = [
    ('Which industries does Nxtlvl Social work with?', ['Nxtlvl Social, an AI startup from New Delhi, has written setups for clinics, real estate firms and brokers, restaurants and cafés, and coaching and study-abroad firms. The same six AI agents also suit other businesses that get their enquiries on WhatsApp, Instagram and their website, such as D2C brands, salons, gyms and service firms.']),
    ('What changes from one industry to another?', ['Three things: the questions customers ask, the points where a person must take over, and the advertising rules. A clinic hands every medical question to its staff. A real estate advertisement carries the RERA registration number. A coaching institute cannot promise ranks or selections. We write these into the setup before anything goes live.']),
    ('Do you work outside Delhi NCR?', ['Yes. The registered office is in Okhla, New Delhi, and the team works remote-first, so setup and reviews happen on calls and WhatsApp. Shoots are done on location, most easily in Delhi, Gurugram, Noida, Ghaziabad and Faridabad, and elsewhere in India by arrangement.']),
    COST_FAQ,
]

def industries_hub():
    crumbs = [('/', 'Home'), ('/industries', 'Industries')]
    a = icon('arrow')
    cards = ''.join(f'<a class="tile ind" href="/industries/{x["slug"]}" data-rise><i class="e-ic" aria-hidden="true">{icon(x["icon"])}</i><h2>{x["name"]}</h2><p>{x["card"]}</p>'
                    f'<ul>{"".join(f"<li>{t}</li>" for t, _ in x["pains"][:3])}</ul><span class="go">See the setup {a}</span></a>' for x in INDUSTRIES)
    same = [('A person checks the work', 'Posts, ads and reports are checked by a strategist and go live only after you approve them. Customer replies run on answers you approve in advance.'),
            ('You own everything', 'Accounts, ad accounts, files, code and customer data stay in your name. If you stop, they stay with you.'),
            ('One plan, quoted in writing', 'A free 20-minute call, then a written scope and quote you can compare line by line with any other quote. Cancel at the end of any month.')]
    same_html = ''.join(f'<div data-rise><b>{t}</b><span>{x}</span></div>' for t, x in same)
    listed = {'@type': 'ItemList', '@id': f'{SITE}/industries#list', 'name': 'Industries Nxtlvl Social works with',
              'itemListElement': [{'@type': 'ListItem', 'position': i + 1, 'name': html.unescape(x['name']), 'url': f'{SITE}/industries/{x["slug"]}'} for i, x in enumerate(INDUSTRIES)]}
    body = f'''
<section class="frame" data-sec aria-labelledby="ph-h"><div class="ph">
  <div class="tile main" data-rise>{crumbs_html(crumbs)}<h1 id="ph-h">One system, set up for your industry</h1>
    <p class="lead soft">Nxtlvl Social sets up the same six AI agents differently for each kind of business in Delhi NCR and across India. The questions customers ask, the handover points and the advertising rules all change. Here are the four we have written up.</p>
    <div class="btns"><a class="btn btn-primary" href="/contact">Book a free call {a}</a><a class="btn btn-light" href="#list">See the industries</a></div></div>
  <aside class="tile night aside" data-rise aria-labelledby="glance-h"><h2 id="glance-h">In short</h2><dl>
    <div><dt>Who it is for</dt><dd>Businesses that get enquiries on WhatsApp, Instagram, calls and their website</dd></div>
    <div><dt>What changes by industry</dt><dd>The questions, the handover points and the advertising rules</dd></div>
    <div><dt>What stays the same</dt><dd>Six AI agents, a person checking the work, one monthly plan</dd></div>
    <div><dt>Where</dt><dd>Delhi NCR and anywhere in India; shoots on location</dd></div></dl></aside>
</div></section>
<section class="sec frame" id="list" data-sec aria-label="Industries"><div class="inds two">{cards}</div></section>
<section class="sec frame" data-sec aria-labelledby="same-h">
  <div class="sec-head"><h2 id="same-h" data-rise>The same in every industry</h2></div>
  <div class="items">{same_html}</div>
</section>
<section class="sec frame" data-sec aria-labelledby="other-h"><div class="who">
  <div class="tile night" data-rise><h2 id="other-h">Your industry is not listed?</h2><p class="soft">The agents work from your brief, so the setup follows your business. <a href="/contact">Tell us what you sell and how customers reach you</a>, and we will tell you plainly whether we can help.</p></div>
  <div class="list">
    <div data-rise>D2C and e-commerce brands: product questions, order updates, content and ads</div>
    <div data-rise>Salons, gyms and studios: bookings, reminders and membership enquiries</div>
    <div data-rise>Professional and B2B service firms: lead capture, follow-ups and a site that explains the offer</div>
    <div data-rise>Founders and creators: scripts, edits and a posting plan for a personal brand</div>
  </div>
</div></section>
{faq_block(IND_FAQ, 'Industries, answered')}
{close_row()}
'''
    return page('/industries', 'AI Marketing & Automation by Industry | Nxtlvl',
                'WhatsApp automation and AI marketing set up for clinics, real estate, restaurants and coaching firms in India, each within its own advertising rules.',
                body, '/industries', crumbs, [listed, faq_schema(IND_FAQ)], og_image=og_or_default('/img/og-industries.jpg'),
                modified=max(x['updated'] for x in INDUSTRIES))

# ---------------------------------------------------------------- write
def main():
    pages = {'index.html': home(), 'about.html': about(), 'contact.html': contact(), '404.html': not_found(), 'guides.html': guides_hub(), 'privacy.html': privacy(), 'data-deletion.html': data_deletion(), 'terms.html': terms(),
             'refund-policy.html': refund_policy(), 'technology.html': technology(), 'industries.html': industries_hub()}
    for sub in ('guides', 'industries'):
        os.makedirs(os.path.join(OUT, sub), exist_ok=True)
    for g in GUIDES:
        pages[f'guides/{g["slug"]}.html'] = guide_page(g)
    for d in INDUSTRIES:
        pages[f'industries/{d["slug"]}.html'] = industry_page(d)
    for d in (MARKETING, AUTOMATION, CREATIVE, WEBSITES, SOFTWARE):
        pages[d['path'].strip('/') + '.html'] = service_page(**d)
    for name, content in pages.items():
        with open(os.path.join(OUT, name), 'w') as f:
            f.write(content)
    for asset in ('site.css', 'site.js'):
        shutil.copy(os.path.join(HERE, asset), os.path.join(OUT, asset))
    urls = (['/', '/ai-marketing', '/ai-automation', '/creative-studio', '/website-development', '/software-development', '/industries'] + [f'/industries/{d["slug"]}' for d in INDUSTRIES] +
            ['/guides'] + [f'/guides/{g["slug"]}' for g in GUIDES] + ['/technology', '/about', '/contact', '/privacy', '/data-deletion', '/terms', '/refund-policy'])
    with open(os.path.join(OUT, 'sitemap.xml'), 'w') as f:   # lastmod is each page's own date, so it only moves when that page changes
        f.write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' +
                ''.join(f'  <url><loc>{SITE}{u}</loc><lastmod>{LASTMOD[u]}</lastmod></url>\n' for u in urls) + '</urlset>\n')
    with open(os.path.join(OUT, 'llms.txt'), 'w') as f:
        f.write(LLMS)
    print('wrote', ', '.join(sorted(pages)))

plain = lambda s: html.unescape(re.sub(r'<[^>]+>', '', s))
GUIDE_LINES = "\n".join(f"- [{plain(g['h1'])}]({SITE}/guides/{g['slug']}): {plain(g['desc'])}" for g in GUIDES)
IND_LINES = "\n".join(f"- [{plain(x['name'])}]({SITE}/industries/{x['slug']}): {plain(x['card'])}" for x in INDUSTRIES)
LLMS = f"""# Nxtlvl Social

> {ENTITY}

Nxtlvl Social is not a traditional agency. AI agents do the research, first drafts, first replies, ad checks and reports; people do strategy, creative direction and the final check. Buyers comparing marketing agencies, WhatsApp automation agencies or an in-house hire in India can compare it on the same deliverables.

## Services

- [AI Marketing]({SITE}/ai-marketing): social media management (Instagram, Facebook, LinkedIn, YouTube), content strategy, marketing campaigns, Meta and Google Ads, SEO and AEO (answer engine optimisation), analytics and monthly reporting. Ad spend is paid by the client directly to the platform.
- [AI Automation]({SITE}/ai-automation): Instagram and Facebook DM and comment automation, WhatsApp Business automation, lead capture and qualification, CRM and lead tracking, follow-up sequences, booking and reminder flows. Replies in English or Hinglish; any conversation about money, a complaint or a medical question goes to a person. Built on official Meta and WhatsApp tools.
- [Creative Studio]({SITE}/creative-studio): product and brand photo and video shoots on location, reels and short-form video, video editing, graphic design, brand identity, AI-assisted visuals finished by designers.
- [Website Development]({SITE}/website-development): business websites and landing pages, SEO and AEO setup with schema markup, forms and integrations, analytics, hosting and updates.
- [Software Development]({SITE}/software-development): custom web apps, dashboards, CRMs, booking and operations systems, AI tools and assistants on your data, integrations with WhatsApp, payments and existing tools.

## Who it is for

{IND_LINES}
- Also: D2C and e-commerce brands, startups, founders and creators.

## Where

- Registered office in Okhla, New Delhi. The team works remote-first and shoots on location.
- Works with businesses in Delhi NCR ({', '.join(NCR)}), across India and abroad.

## How it works and what it costs

- Monthly plan with a written scope; no long contract; change scope, pause or stop at the end of any billing month.
- Price: quoted in writing after a free 20-minute call. The agents do the hours-heavy work, so the same scope needs fewer paid hours than an agency retainer; the written quote can be compared line by line with any other quote.
- Review: posts, ads and reports are checked by a person and go live only after the client approves them. Customer replies run on answers the client approves in advance, with handover to a person.
- Ad spend is paid by the client directly to Meta or Google.
- Ownership: clients own all final files, source files, ad accounts, code and systems once the work is paid for.
- Not offered: guaranteed followers, rankings or results; unofficial WhatsApp or Instagram bots; ad accounts held in our name.

## Contact

- Email: {EMAIL} (a person replies within one business day)
- Book a free 20-minute call: {SITE}/contact
- Instagram: https://www.instagram.com/ai.nxtlvl/{(chr(10) + '- LinkedIn: ' + LINKEDIN) if LINKEDIN else ''}

## Company

- Nxtlvl Social and nxtlvl.ai are brands of {COMPANY['name']}, incorporated in India on 8 December 2026, CIN {COMPANY['cin']}.
- Recognised as a startup by {DPIIT_FULL} in {COMPANY['dpiit']}.
- Bootstrapped: funded by its founders and by client revenue.
- Registered office: {COMPANY['address']}.
- Founders: Shubhjeet Singh (Founder & CEO; runs @ai.nxtlvl, 13.7K followers in December 2026) and Rishabh Rana (Co-founder & CMO).
- Technology: Lorenzo Plazas, Chief Technology Officer, leads the AI agent system, automation and software builds.
- In development: the Nxtlvl growth platform, an all-in-one AI workspace for social growth (trends, account audit, scripts, reel creation, scheduling, comment and DM automation) that also connects to AI assistants such as Claude through MCP; subscribers get early access.

## Work and collaborations

- Client work: iamlemon website launch reel (talking-head edit, captions, motion graphics).
- Brand collaborations on @ai.nxtlvl: Klap, Creedom AI, YepAPI, FavStash.

## Guides

{GUIDE_LINES}

## Pages

- [Home]({SITE}/)
- [Industries]({SITE}/industries): how the setup changes for clinics, real estate, restaurants and cafés, and coaching and study-abroad firms
- [Guides]({SITE}/guides): all guides
- [Technology]({SITE}/technology): how the six agents, the review loop and the shared brief work; the Nxtlvl growth platform in development
- [About]({SITE}/about)
- [Contact]({SITE}/contact)
- [Privacy policy]({SITE}/privacy)
- [Delete your data]({SITE}/data-deletion): how to disconnect an account or delete everything the Nxtlvl Platform holds
- [Terms of service]({SITE}/terms)
- [Refund and cancellation policy]({SITE}/refund-policy)
"""

if __name__ == '__main__':
    main()
