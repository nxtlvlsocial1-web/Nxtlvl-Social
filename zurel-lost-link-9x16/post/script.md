# ZUREL reel 3: "Lost link" (draft for voicing)

Audience: people in federal contracting and engineers in general.
Idea: when the radio link between pilot and drone drops, the drone does not panic. It runs a plan it was given before
takeoff: wait, climb, turn for home, land. If the link comes back on the way, the pilot takes over again.
Point of view: one generic quadcopter on a survey flight over a valley at golden hour, and its pilot on the ground.
Story device: open on the moment the link breaks, then walk through the four steps.
Landing line: "A good system isn't judged by what it does when things go right. It's judged by what it does when they
go wrong."
Length: about 120 words, about 48 to 52 s of voice, about 54 s with the end card.

Guardrails (PDF brand lock and guardrails, 2026-12-13): educational only. A generic quadcopter, a generic hand
controller, no named autopilot, product or system. No claim that ZUREL builds, sells or holds contracts for anything
shown. No range, timing, altitude or battery claims; any number on screen is a clock, a height bar or a count,
labelled ILLUSTRATIVE. No em dashes.

## Voiceover (ElevenLabs, same voice and settings as the quadcopter and "Last seen" reels: Odom, Resonant / Powerful / Motivational)

Paste as is. The bracket tags set the delivery.

```
[tense] The signal just dropped. The pilot can't fly it anymore.
[beat] So who's flying it now?
[certain] The drone. It was told what to do before it ever took off.

[clear] Step one: wait. Links blink out all the time.
It holds still and listens for a few seconds.

[building] Step two: climb. The way home might cross trees or wires,
so it rises to a safe height first.

[steady] Step three: turn for home. It saved that spot the moment it lifted off,
and it flies straight back to it.

[slower] Step four: land. Slowly, right where it started.

[lift] And if the signal comes back on the way, the pilot simply takes over again.

[measured] A good system isn't judged by what it does when things go right.
It's judged by what it does when they go wrong.
[warm] ZUREL. Engineered for the mission.
```

## Beat sheet

| Beat | VO | Picture | On screen |
|---|---|---|---|
| Hook (0-5 s) | The signal just dropped... So who's flying it now? | Low close-up of the drone over a golden river valley. A thin glowing link line runs from it back to the pilot's controller far below. The line flickers and snaps into fragments. Cut to the controller screen: picture freezes, `LINK LOST` | `LINK LOST` in red, topic tag `FAILSAFE` |
| Answer | The drone. It was told... before it ever took off. | Quick flashback: the drone lifting off a launch pad, a pin `HOME` dropping onto the pad and a plan card folding into the drone: `1 WAIT, 2 CLIMB, 3 RETURN, 4 LAND` | `PLAN // SET BEFORE TAKEOFF`, `ILLUSTRATIVE SCENARIO` |
| 01 Wait | Step one: wait... listens for a few seconds. | Back to the drone hovering still, props spinning, slow push-in. Ripples of a "listening" ring pulse outward from its antenna. A short countdown runs | `01 WAIT`, ring `LISTENING FOR LINK`, HUD timer (ILLUSTRATIVE) |
| 02 Climb | Step two: climb... safe height first. | Wide side view: tree line and power lines between the drone and home. The drone rises straight up past them; a dashed "safe height" line it stops at | `02 CLIMB`, `SAFE HEIGHT` line, HUD height bar rising (ILLUSTRATIVE) |
| 03 Return | Step three: turn for home... flies straight back to it. | The drone yaws toward the home pin, then flies a straight line over the valley. Chase cam, sun flaring behind it. A dotted path draws ahead to `HOME` | `03 RETURN`, path line, `HOME` pin, HUD distance-to-home counting down (ILLUSTRATIVE) |
| 04 Land | Step four: land... right where it started. | Top-down over the launch pad: the drone descends onto the H, props slow, dust puff | `04 LAND`, pad marks, `LANDED` |
| Link back | And if the signal comes back... takes over again. | Split moment: same return flight, but the link line reconnects halfway; the controller lights up and the pilot's input takes over | `LINK RESTORED // PILOT IN CONTROL` |
| Landing line | A good system isn't judged... when they go wrong. | Slow wide pull-back at dusk: valley, the drone on its pad, the pilot walking to it | Captions word by word, hold on the line |
| End card | ZUREL. Engineered for the mission. | Logo card | `ENGINEERED FOR THE MISSION.` / zurelcontracting.com / `FOLLOW FOR MORE SYSTEMS BREAKDOWNS` |

Brand lock: top-left `ZUREL / HOW IT WORKS`, top-right topic tag `FAILSAFE`, word captions in the condensed face,
bottom HUD readout, safe zones top 250 px and bottom 400 px.

## Look (different from the quadcopter and "Last seen" reels)

- Golden hour over a green river valley: low warm sun, long shadows, haze in the distance, rim light on the drone.
- 3D shots rendered in Blender (Cycles) on the user's laptop for real lighting, depth of field and motion blur; the
  HUD, captions and link line are drawn on top in HyperFrames.
- The radio link is the hero graphic: a thin glowing line between controller and drone that flickers, breaks into
  fragments, and reconnects in the "link back" beat.
- Colours: blue for the link and the plan, red only for `LINK LOST`, white for the HUD.

## Build notes

- Timing syncs to the recorded voice; then preview, then final.
- Blender plates: one image sequence per shot at 1080x1920, 30 fps, rendered on the laptop, copied back and placed
  under the HyperFrames overlays.
- Sound: wind and prop hum, a radio crackle and cut when the link drops, a soft countdown tick in the wait, a rising
  tone on the climb, a whoosh on the turn, a settling thud on landing, a bright reconnect chirp. Commercial-use
  licences only.
