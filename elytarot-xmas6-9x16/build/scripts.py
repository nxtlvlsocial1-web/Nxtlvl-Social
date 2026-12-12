"""The six voiceover scripts. Each chunk is one burned-in caption; a number before it is a pause in seconds
(sent to ElevenLabs as a <break>). Spoken text == captions, so captions are timed from whisper word timings.
Brand tone (brands/elytarot/brand.md): warm, mystical, reassuring; no fear-based predictions."""

EPISODES = {
    # 1. Pick a gift: three wrapped boxes, each hides a card
    "ep1": dict(title="Pick a gift", chunks=[
        "Three gifts.", "One of them is meant for you.", "Pick one, two, or three.",
        (0.6, "Gift one."), "The Sun.", "Joy is coming back to your home this Christmas.",
        (0.3, "Gift two."), "The Empress.", "Something you've been nurturing is about to bloom.",
        (0.3, "Gift three."), "The Magician.", "You already hold everything you need for a fresh start.",
        (0.3, "Tell me which gift you opened."),
        (0.4, "Ely Tarot."), "When you need divine guidance, ask Ely.",
    ]),
    # 2. Snow globe: someone is thinking of you
    "ep2": dict(title="Snow globe", chunks=[
        "If this snow globe found you,", "someone may be thinking of you tonight.",
        (0.5, "Watch the snow settle."),
        (0.8, "The Lovers."), "And not only romance.", "A bond that distance, silence, or time", "never really broke.",
        (0.3, "This Christmas, the door between you is open again."),
        (0.3, "Maybe the message you're waiting for"), "is the one you're meant to send.",
        (0.4, "Ely Tarot."), "When you need divine guidance, ask Ely.",
    ]),
    # 3. Advent calendar: the last door
    "ep3": dict(title="Door 24", chunks=[
        "There's one door left on the calendar.", "And behind it,", "a message about the year you just lived through.",
        (0.7, "Door twenty-four."), (0.4, "The World."), "A full circle.",
        "Everything you carried this year,", "the lessons, the losses, the small wins,", "it all counted.",
        (0.3, "You're not starting over."), "You're starting complete.",
        (0.4, "Ely Tarot."), "When you need divine guidance, ask Ely.",
    ]),
    # 4. A sealed letter on Christmas Eve
    "ep4": dict(title="The letter", chunks=[
        "This letter arrived for you on Christmas Eve.", "It's from the version of you", "who made it through this year.",
        (0.8, "Strength."), "Not the loud kind.", "The quiet kind that got you out of bed", "on the hard days.",
        (0.3, "You were braver than anyone saw."), "Rest now. You've earned it.",
        (0.3, "Save this for the night you need it."),
        (0.4, "Ely Tarot."), "When you need divine guidance, ask Ely.",
    ]),
    # 5. Stop the wreath: pause on a card
    "ep5": dict(title="Pause on a card", chunks=[
        "Pause the video on a card.", "That's your energy for Christmas week.", "Ready?",
        (0.9, "The Star."), "Hope returns, and wishes start coming true.",
        (0.2, "The Sun."), "Pure joy, laughter, warm family moments.",
        (0.2, "The Moon."), "Your dreams are trying to tell you something.",
        (0.2, "The Wheel."), "A lucky turn, right when you least expect it.",
        (0.3, "Comment the card you stopped on."),
        (0.4, "Ely Tarot."), "When you need divine guidance, ask Ely.",
    ]),
    # 6. A candle for someone you miss
    "ep6": dict(title="A candle", chunks=[
        "If there's an empty chair at your table this Christmas,", "this candle is for them.",
        (0.5, "Light it with me."),
        (1.0, "The Star."), "Love doesn't leave when someone does.", "It changes form.",
        "It shows up in a song,", "a smell,", "a sudden warm memory.",
        (0.3, "They're still part of your Christmas."),
        (0.3, "Share this with someone who's missing someone."),
        (0.4, "Ely Tarot."), "When you need divine guidance, ask Ely.",
    ]),
}


def chunks(ep):
    """[(pause_before, text)]"""
    return [c if isinstance(c, tuple) else (0.0, c) for c in EPISODES[ep]["chunks"]]


def tts_text(ep):
    out = []
    for p, txt in chunks(ep):
        if p:
            out.append(f'<break time="{p:.1f}s" />')
        out.append(txt)
    return " ".join(out)
