"""Six 2027 life-question reels for Ely Tarot (the client's list: pregnancy, job, house, marriage, reunion, and an everyday
Indian issue: family pressure, "what will people say"). Each opens on the problem, then Ely pulls one card as the answer.
Each chunk is one burned-in caption; a number before it is a pause in seconds (sent to ElevenLabs as a <break>). A leading
"[tag]" is an ElevenLabs v4 delivery cue (spoken style, never shown). "2027" is shown as digits, spoken "twenty twenty-seven".
Brand tone (brands/elytarot/brand.md): warm, mystical, reassuring; no fear-based predictions and no promises
(nothing medical, financial or certain; captions carry "For reflection and entertainment")."""
import re

PULL = (0.5, "Ely pulled one card for you.")
END = [(0.4, "Ely Tarot."), "When you need divine guidance, ask Ely."]

EPISODES = {
    # 1. A calendar of months flips, each page crossed; a small cradle-mobile of moon and stars waits in the dark
    "preg": dict(title="Pregnancy in 2027", card="empress", chunks=[
        "[softly] Waiting for good news in 2027?", "Every month, the same hope.", "Every family function,", "the same question.",
        PULL, (0.6, "The Empress."), "New life.", "Gentle beginnings.", "Your story is not late.", "It's unfolding.",
        (0.3, "[warmly] Ask Ely about your 2027."), *END,
    ]),
    # 2. Rejection letters rain down and pile up; then the Wheel turns
    "job": dict(title="Job in 2027", card="wheel", chunks=[
        "[sighs] Fifty applications.", "Zero replies.", "Will 2027 finally be your year at work?",
        PULL, (0.6, "The Wheel of Fortune."), "The wheel is turning.", "A door you stopped watching", "is about to open.",
        (0.3, "[warmly] Ask Ely about your career."), *END,
    ]),
    # 3. A house of cards keeps collapsing; then it stands, with a warm light in the window
    "house": dict(title="House in 2027", card="emperor", chunks=[
        "[softly] Shifting houses every eleven months.", "Rent going up again.", "Will 2027 give you a home of your own?",
        PULL, (0.6, "The Emperor."), "Strong foundations.", "Slow, steady building.", "2027 is the year you lay the first brick.",
        (0.3, "[warmly] Ask Ely about your home."), *END,
    ]),
    # 4. Two gold rings circle each other and never meet; "When?" bubbles float around them
    "marry": dict(title="Marriage in 2027", card="lovers", chunks=[
        "[softly] Every wedding you attend,", "someone asks.", "When is yours?", "Will 2027 be your year?",
        PULL, (0.6, "The Lovers."), "Not just a match on paper.", "A real choice,", "made with your whole heart.",
        (0.3, "[warmly] Ask Ely about love in 2027."), *END,
    ]),
    # 5. Two small lights on two islands, far apart across a dark sea; a bridge of light forms
    "reunion": dict(title="Reunion in 2027", card="sun", chunks=[
        "[softly] Someone you love is far away.", "Another city.", "Another country.", "Or just silence.",
        "Will 2027 bring you back together?",
        PULL, (0.6, "The Sun."), "Warmth returns.", "A long-awaited homecoming.", "Someone is counting the days too.",
        (0.3, "[warmly] Ask Ely about your reunion."), *END,
    ]),
    # 6. Speech bubbles ("Marks?", "Salary?", "Shaadi kab?") crowd in around one card; a calm wave pushes them away
    "pressure": dict(title="What will people say", card="strength", chunks=[
        "[softly] What will people say?", "Your marks.", "Your job.", "Your marriage.", "Everyone has an opinion.",
        "In 2027, whose life are you living?",
        PULL, (0.6, "Strength."), "Quiet courage.", "Choosing your own path,", "with love.",
        (0.3, "[warmly] Ask Ely for guidance."), *END,
    ]),
}

TAG = re.compile(r"^\[[a-z ]+\]\s*")


def chunks(ep):
    """[(pause_before, caption text)] with delivery tags removed"""
    out = []
    for c in EPISODES[ep]["chunks"]:
        p, txt = c if isinstance(c, tuple) else (0.0, c)
        out.append((p, TAG.sub("", txt)))
    return out


def tts_text(ep):
    out = []
    for c in EPISODES[ep]["chunks"]:
        p, txt = c if isinstance(c, tuple) else (0.0, c)
        if p:
            out.append(f'<break time="{p:.1f}s" />')
        out.append(txt.replace("2027", "twenty twenty-seven"))
    return " ".join(out)
