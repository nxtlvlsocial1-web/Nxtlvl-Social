---
workflow: talking-head-recut
flow: automation
storyboard: no
message: "The i am lemon website is live: join the waitlist for 20% off at launch, and DM Diptesh your ideas for better kids' bags."
destination: instagram-reels
aspect: 9:16
language: en + hinglish
audience: parents in India
length: 33 s (30.4 s of footage + 2.6 s end card)
---

# i am lemon: waitlist talking-head reel (draft)

## Intent

The owner sent Diptesh's 30 s selfie clip (IMG_5147.mov), the "i am lemon" logo and a collage of kids' bags, and
asked for an engaging talking-head ad: captions, the logo, motion graphics, stickers, SFX and music, built as a draft.

## Script (as spoken; captions follow it word for word)

Hey hi, the website is live! You can join waitlist for the 20% off whenever we drop our product. And the second
thing, you can always DM me if you have anything in your mind, like... Koi bhi suggestion ho, aapko lag raha hai ki
yaar Diptesh, yeh hona chahiye, yeh kami nahi, yeh kami nahi, yeh, yeh, yeh, whatever things. Aap agar parent ho,
directly DM kar sakte ho. Your suggestions are always welcome to me. I love to do for the better design for your
kids, for India, to the world. Thanks so much!

## Beats (draft 2: three layouts, one transition)

Owner's notes on draft 1: too many transitions, use split screen for some parts and full screen for others, nothing
tilted, everything aligned; the website is iamlemon.in. Draft 2 uses one move only (the lemon panel slides up or down),
no rotation, shakes, bounces, confetti or flashes, and centred elements on a 90 px margin grid.

| Time        | Layout                         | On screen                                                       |
| ----------- | ------------------------------ | --------------------------------------------------------------- |
| 0.0-0.5     | full screen                    | captions only                                                   |
| 0.5-4.6     | split (speaker top, panel 860) | browser window at iamlemon.in: LIVE, email typed, YOU'RE IN, 20% OFF at launch |
| 4.6-6.6     | full screen                    | captions only, slow push-in                                     |
| 6.6-16.1    | split                          | DM window (typing, two parent messages), then "Koi bhi suggestion?" with a 2x3 grid of ideas |
| 16.1-22.1   | full screen                    | one centred pill: "Parent ho? DM karo", then "Ideas always welcome" |
| 22.1-26.0   | full-screen graphic            | "Kids' bags today..." (blurred collage, X), then the backpack draws, "BETTER DESIGN" |
| 26.0-29.8   | full screen                    | one centred pill: "For India" (tricolour), then "India to the world" |
| 29.8-33.0   | full-screen graphic (end card) | logo, "Join the waitlist at", iamlemon.in, 20% OFF AT LAUNCH, "DM us your ideas" |

## Customizations

- Brand: draft kit in `brands/iamlemon/` (lemon yellow, navy, Fredoka); the client has not given colours or fonts yet.
- The bag collage is shown soft-blurred: it holds third-party characters (Disney, Ben 10, Motu Patlu) we have no
  rights to; blurred, it reads as "colourful cartoon bags" without showing anyone's IP.
- The six idea chips (lighter bag, comfy straps, ...) are illustrative examples of parent suggestions, not product claims.
- Music: generated locally with MusicGen (build/music.py, seed 11), nothing to license. SFX: synthesised (build/mix.py).

## Notes

- Safe zones: house rule (top 250, bottom 400, 60 px sides); captions also keep 110 px off the right edge for the
  Reels action buttons. The CLI's stricter TikTok/Shorts bands are reported as warnings by `check`.
- Website: iamlemon.in (on the browser window and the end card).
