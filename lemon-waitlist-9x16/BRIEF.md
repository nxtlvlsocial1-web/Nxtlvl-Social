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

## Beats

| Time        | Beat                         | On screen                                                        |
| ----------- | ---------------------------- | ---------------------------------------------------------------- |
| 0.0-1.2     | Hook                         | "THE WEBSITE IS LIVE" sticker slams on "live", punch-in, flash   |
| 1.2-4.6     | Waitlist                     | sign-up card types, button taps to "YOU'RE IN", 20% OFF stamp, "ON LAUNCH DAY" |
| 4.9-6.6     | Second thing                 | "AND THE 1ST > 2ND THING" roller                                 |
| 6.6-9.8     | DM me                        | DM card (typing dots, two parent messages), "DM ME!" sticker      |
| 10.0-16.3   | Koi bhi suggestion           | idea bubble, "DIPTESH that's me!" tag with comic zoom, six idea chips |
| 16.3-21.4   | Parents                      | "Aap parent ho?", "DM karo" button, paper plane, "ALWAYS WELCOME" + heart |
| 22.3-25.9   | Better design                | speaker to a face circle on lemon; blurred "Kids' bags today..." collage gets an X; backpack line drawing, "BETTER DESIGN" |
| 26.0-28.6   | India to the world           | "FOR INDIA" (tricolour bar), arrow, spinning globe "WORLD"       |
| 28.7-29.8   | Thanks                       | hearts float up                                                  |
| 29.8-33.0   | End card                     | lemon wipe; logo, "Join the waitlist", "20% OFF AT LAUNCH", "Link in bio", "DM us your ideas" |

## Customizations

- Brand: draft kit in `brands/iamlemon/` (lemon yellow, navy, Fredoka); the client has not given colours or fonts yet.
- The bag collage is shown soft-blurred: it holds third-party characters (Disney, Ben 10, Motu Patlu) we have no
  rights to; blurred, it reads as "colourful cartoon bags" without showing anyone's IP.
- The six idea chips (lighter bag, comfy straps, ...) are illustrative examples of parent suggestions, not product claims.
- Music: generated locally with MusicGen (build/music.py, seed 11), nothing to license. SFX: synthesised (build/mix.py).

## Notes

- Safe zones: house rule (top 250, bottom 400, 60 px sides); captions also keep 110 px off the right edge for the
  Reels action buttons. The CLI's stricter TikTok/Shorts bands are reported as warnings by `check`.
- No website URL was given, so the CTA is "Link in bio".
