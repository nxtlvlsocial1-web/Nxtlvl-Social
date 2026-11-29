---
workflow: general-video
flow: automation
storyboard: no
message: "Bright Beginnings presents UDAAN. Donate today: razorpay.me/@brightbeginnings"
destination: instagram-reels
aspect: 9:16
language: hi
length: 34s
voice: client-supplied ElevenLabs read ("Bunty - Fun Podcast Host")
brand: Bright Beginnings (brands/bright-beginnings/brand.md, provisional; no logo yet)
cta: "Donate Today / razorpay.me/@brightbeginnings / Link in bio"
---

# UDAAN by Bright Beginnings, 40 s cut

Script: udaan-donate-9x16/plan/SHORT_SCRIPT_40s.md. A cutdown of the v2 3D world (udaan-donate-9x16): scene3d.js maps reel
time onto moments of the v2 world (SHORT_MAP), with the walls reading शोषण का डर / बाल विवाह / भेदभाव.

## Build
1. `python3 build/voice.py` (adds 0.6 s before "उड़ान") then `python3 build/mix_audio.py`
2. `npx hyperframes check`, then `setsid nohup bash build/render_draft.sh > /dev/null 2>&1 < /dev/null &`
