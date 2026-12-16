"""The five voiceover scripts (Christmas + New Year 2027). Each chunk is one burned-in caption; a number before it is a
pause in seconds (sent to ElevenLabs as a <break>). A leading "[tag]" is an ElevenLabs v4 delivery cue (spoken style,
never shown). "2027" is shown as digits and spoken as "twenty twenty-seven".
Brand tone (brands/elytarot/brand.md): warm, mystical, reassuring; no fear-based predictions."""
import re

EPISODES = {
    # 1. Three glass ornaments on a tree, each hides a card
    "ny1": dict(title="Pick an ornament", chunks=[
        "[softly] Three ornaments.", "One holds your new year message.", "Pick one, two, or three.",
        (0.5, "Ornament one."), "The High Priestess.", "Trust the feeling you keep ignoring.",
        (0.3, "Ornament two."), "The Chariot.", "2027 moves fast,", "and you're driving.",
        (0.3, "Ornament three."), "The Hierophant.", "Someone wiser opens a door.", "Say yes.",
        (0.3, "[warmly] Which one did you pick?"),
        (0.4, "Ely Tarot."), "When you need divine guidance, ask Ely.",
    ]),
    # 2. A clock face of twelve cards; at midnight one turns
    "ny2": dict(title="Midnight", chunks=[
        "[whispers] It's almost midnight.", "[softly] Twelve cards.", "One of them opens your new year.",
        (0.4, "[excited] Three."), (0.3, "Two."), (0.3, "One."),
        (0.8, "[warmly] The Fool."), "A brand new beginning.", "Jump,", "even before you see the whole path.",
        (0.3, "2027 is your blank page."),
        (0.3, "Save this for midnight."),
        (0.4, "Ely Tarot."), "When you need divine guidance, ask Ely.",
    ]),
    # 3. A tree made of light; one gift under it is still unopened
    "ny3": dict(title="Under the tree", chunks=[
        "[softly] One gift under the tree", "is still unopened.", "It's yours.",
        (0.7, "Temperance."), "Peace is coming back to your home.", "The arguments soften.",
        "This Christmas,", "you get to just breathe.",
        (0.3, "[warmly] Send this to someone who needs calm."),
        (0.4, "Ely Tarot."), "When you need divine guidance, ask Ely.",
    ]),
    # 4. Three fireworks over the city, each bursts into a card
    "ny4": dict(title="Three fireworks", chunks=[
        "[excited] Three fireworks.", "Three messages for 2027.", "Pick one, two, or three.",
        (0.5, "Firework one."), "The Emperor.", "Your work finally gets respect.",
        (0.3, "Firework two."), "Justice.", "What felt unfair comes back into balance.",
        (0.3, "Firework three."), "Judgement.", "A calling you can't ignore anymore.",
        (0.3, "[warmly] Comment your number."),
        (0.4, "Ely Tarot."), "When you need divine guidance, ask Ely.",
    ]),
    # 5. A sky lantern: let go of one thing before the year ends
    "ny5": dict(title="The lantern", chunks=[
        "[softly] Before the year ends,", "think of one thing to let go of.", "Put it in the lantern.",
        (0.5, "Now let it rise."),
        (0.9, "The Hermit."), "You don't need permission to start again.", "Your own light", "will guide you into 2027.",
        (0.3, "[warmly] Comment one word you're releasing."),
        (0.4, "Ely Tarot."), "When you need divine guidance, ask Ely.",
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
