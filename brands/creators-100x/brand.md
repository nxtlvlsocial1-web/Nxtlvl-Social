# Creators 100X

The owner's brand for lead magnets and automation resources (the PDFs sent by keyword auto-DMs). Owner's rule: **make
PDFs in this branding whenever asked** ("make the pdf with this creators 100x branding whenever i say to").

## Logo

- `logo-square.png`: the artwork as supplied (1254 x 1254, on the brand gradient).
- `logo.png`: tile + wordmark on a transparent background; `logo-mark.png`: the tile alone. Both cut by `make_logo.py`
  from the square artwork. For light backgrounds (the pink X and the black wordmark need them).
- The mark: a rounded black tile with a lightning bolt, top half white, bottom half lime. The wordmark: "Creators" in a
  heavy geometric sans, "100X" in a heavy italic with the X in hot pink.

## Colours (sampled from the artwork)

| role | hex |
| --- | --- |
| ink (tile, text) | `#101111` |
| hot pink (the X, accents, numbers) | `#FD0B68` |
| lime (the bolt, highlights, chips on black) | `#CCFB79` |
| background | `#FDF4F4` (warm off-white) |
| corner glows | lime `#CEFB8F` top-left / bottom-right, pink `#FE70B3` top-right / bottom-left |

The look: an off-white page with soft lime and pink glows in the corners, black type, one hot-pink accent per line,
lime highlighter on the words to fill in, black pills with lime text for labels.

## Type

Inter (OFL, `fonts/`): 800 for titles and hook lines, 700 for labels, 600 for body. Titles tight (-0.035 to -0.045 em).

## Reels and covers (owner's standing rule, Dec 15, 2026)

No "Creator Reset" series line in the videos or on the covers: no "RESET · DAY 02/20" tag, no "CREATOR RESET · DAY 2" pill.
The series name can stay in the caption and the PDF.

## PDFs

`make_pdf.cjs` turns a content JSON into a branded, phone-friendly PDF (4:5 pages, 1080 x 1350): a cover (logo,
kicker pill, big title with a pink word, subtitle), text pages with numbered steps, card pages (number, category pill,
the line with [blanks] in lime, an example, why it works), and a closing checklist with the logo. Every page body is
auto-fitted above the footer (logo mark, "Creators 100X", page number).

```bash
node brands/creators-100x/make_pdf.cjs brands/creators-100x/pdf/20-hooks-that-work.json brands/creators-100x/pdf/creators100x_20-hooks-that-work.pdf --png
```

The PDF is flat by default: each page is one 2x image with the links laid on top, because phone viewers (iOS) drew the
vector shadows, translucent cards and gradients as grey bands, pink boxes and white seams. `--vector` gives the old
selectable-text PDF. `--png` also writes a preview image per page (look at them before delivering; keep them out of git). The content
schema is at the top of `make_pdf.cjs`. Name outputs `creators100x_<topic>.pdf`. No emojis in the copy.

Made so far: `pdf/creators100x_20-hooks-that-work.pdf` (the "HOOK" keyword resource for the reel-flop reel).

### Every automation PDF carries Creedom (owner's standing rule, Dec 14, 2026)

From now on, every reel's automation PDF ends with a Creedom section, after the main guide:

1. **The main guide** for the reel (cover, how to use it, the cards). The Creedom part never replaces or shortens it.
2. **A partner page** (`"type": "partner"`): kicker "Partner pick", a heading that ties Creedom to this reel's topic
   (e.g. RESET: "Know a reel is ready *before* you post"), the Creedom logo (`brands/creedom/logo.png`), one Cree pose,
   2 to 4 points taken only from the allowed claims in `knowledge/creedom-creators100x/creedom-brief.md`, and a CTA button.
   No "Partner link" note or disclaimer line on the page (owner, Dec 14).
3. **"Use *Creedom* with ..."**: a text page with 3 or 4 steps that put real Creedom features (Audit my Instagram
   profile, Ideas tuned to your account, @write-script, upload or paste a reel to check) onto this guide's advice, a
   second Cree pose and a link button.
4. **The checklist** includes one Creedom step (e.g. "Next reel checked in Creedom before I post").

Link: https://link.creedom.ai/creators100x (on every button; the builder also prints it as text so it works when printed).
Cree: only the 13 approved poses in `brands/creedom/cree/` (gitignored; copied from
`creedom-4checks-9x16/assets/img/poses/`); never redraw or recolour him; one pose per Creedom page. No guaranteed
views, no invented numbers. If the partnership is paid, the reel or DM gets Instagram's paid-partnership label.

Blocks: text blocks take `"pose": "brands/creedom/cree/<pose>.png"` and `"link": {"label": ..., "url": ...}`; the partner
block takes `kicker, heading, logo, intro, points, pose, cta, url`. Example: `pdf/creator-reset-d01.json`.

Also made: `pdf/creators100x_creator-reset-d01.pdf` (RESET, Creator Reset Day 1; first PDF with the Creedom pages).
