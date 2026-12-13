# ZUREL quadcopter, v2: storyline cut (draft for approval)

Audience: people in federal contracting and engineers in general.
Story device: a single requirement line ("hold position in wind, no pilot input") is broken into four requirements, and
each one is met with physics. The gust at the end is the test the spec was written for.
Length: about 111 words, about 52 to 55 s at the same calm pace as v1.

Guardrails (from the client's 2026-12-13 brief): educational only. No claim that ZUREL builds, sells or holds contracts
for drones. No performance numbers. The bridge is a generic scenario, not a real program.

## Voiceover (ElevenLabs, same voice as v1: "Joseff Novak - Calm and Professional")

Paste as is. The bracket tags set the delivery; ElevenLabs v3 reads them as direction, not words.

```
[calm, measured] Hold position next to a bridge. In a gust. With no pilot input.
[slight pause] That's one line in a spec. [confident] Here's how it's met.

[matter-of-fact] No wings. No rudder. No flaps. [beat] Just four propellers.

[clear] Requirement one: stay up. The props push air down. Double the speed, and you get four times the thrust.

[clear] Two: don't spin. Two props turn clockwise, two counter-clockwise. [beat] The twists cancel.

[clear] Three: move. It tilts. The back motors speed up, the nose dips, and thrust pushes it ahead.
Speed up one diagonal pair, and it turns in place.

[lower, focused] Four: the gust. [pause] The gyroscope feels every wobble, and corrects all four motors, thousands of times a second.

[warm, resolved] Four motors. One brain. Every requirement, traced back to physics.
[pause] ZUREL. Engineered for the mission.
```

## Beat sheet

| Beat | VO | Picture | On screen |
|---|---|---|---|
| Hook | Hold position next to a bridge... | NEW: the drone holds beside a wireframe bridge truss, wind streaks, slow motion | A spec line types itself: `REQ-001  HOLD POSITION IN WIND. NO PILOT INPUT.` |
| The problem | No wings. No rudder. No flaps. | v1 macro moves with the blue ghost wing, rudder and flaps | Captions only |
| REQ 01 STAY UP | Props push air down... | v1 lift shot: airflow, thrust arrow grows x4 | Tag `REQ 01 / STAY UP`, formula T = k w^2 |
| REQ 02 DON'T SPIN | Two props clockwise... | v1 top view: torque arcs cancel | Tag `REQ 02 / DON'T SPIN` |
| REQ 03 MOVE | It tilts... it turns in place | v1 tilt, chase (slow-motion dip) and yaw shots | Tag `REQ 03 / MOVE ON COMMAND` |
| REQ 04 THE GUST | The gyroscope feels every wobble... | NEW: wide, slow motion: a gust visibly knocks the drone off its spot by the bridge, then it snaps back. Then the v1 flight-controller macro with signal pulses | Tag `REQ 04 / REJECT THE GUST`, single stat `UPDATES / SEC 1,000s` |
| Resolution | Four motors. One brain... | v1 hero orbit in slow motion | A 4-line checklist: REQ 01 to REQ 04, each ticks blue as it is named |
| End card | ZUREL. Engineered for the mission. | v1 climb-out, logo | `ENGINEERED FOR THE MISSION.` / zurelcontracting.com / `FOLLOW FOR MORE SYSTEMS BREAKDOWNS` |

Brand lock from the client's brief: top-left `ZUREL / HOW IT WORKS`, top-right topic tag `QUADCOPTER`.

## Build notes

- Reused from v1: the drone, every physics shot, slow motion, sound library. New: the bridge set, the gust shot, the spec
  line, the requirement tags and the closing checklist.
- Timing re-syncs to the new voiceover once it is recorded (word timestamps), then preview, then final.
