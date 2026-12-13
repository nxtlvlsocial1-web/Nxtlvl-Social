# ZUREL quadcopter, v3: one scenario, start to finish (draft for approval)

Audience: people in federal contracting and engineers in general.
Scenario: after a storm, an inspector needs a close look at one weld under a bridge deck, in the wind. The drone flies
the whole job, and every physics idea is the next step of that job. The bridge and the job carry through every shot.
Length: about 116 words, about 52 to 56 s at the v2 pace.

Guardrails (client brief, 2026-12-13): educational only. A generic scenario, marked ILLUSTRATIVE SCENARIO on screen. No
claim that ZUREL builds, sells, flies or holds contracts for drones or inspections. No performance numbers; any number on
screen is labelled ILLUSTRATIVE. Check with the client that a bridge-inspection scenario does not touch any internal
project before we voice it.

## Voiceover (ElevenLabs, same voice and settings as v2: Odom, Resonant / Powerful / Motivational)

Paste as is. The bracket tags set the delivery.

```
[calm, measured] After a storm, an inspector needs a close look at one weld. Under a bridge. In the wind.
[confident] Here's how a drone gets the shot.

[clear] One: climb. The props push air down. Double the speed, four times the thrust.

[clear] Two: keep the camera steady. Two props spin clockwise, two counter-clockwise, so their twists cancel.

[clear] Three: fly the girder. It tilts. The back motors speed up, the nose dips, and thrust carries it along.
Speed up one diagonal pair, and it turns to face the weld.

[lower, focused] Four: the gust. [pause] The gyroscope feels the wobble, and corrects all four motors, thousands of times a second.

[warm, resolved] It holds. The shot is sharp.
[pause] Four motors. One brain. ZUREL. Engineered for the mission.
```

## Beat sheet

| Beat | VO | Picture (all at the bridge) | On screen |
|---|---|---|---|
| Hook | After a storm... one weld. Under a bridge. In the wind. | Wide on the truss bridge after rain: wet steel sheen, drips, wind streaks. Push in on one gusset weld under the deck, ringed by a blue target box. A dashed flight path draws from the launch spot by the pier up to the weld | `MISSION // POST-STORM INSPECTION`, `TARGET: GIRDER WELD`, tag `ILLUSTRATIVE SCENARIO` |
| Set-up | Here's how a drone gets the shot. | The drone on a launch pad marker beside the pier, props still, then spinning up | A 4-step mission plan: 01 CLIMB / 02 HOLD HEADING / 03 FLY THE GIRDER / 04 HOLD IN THE GUST |
| 01 CLIMB | The props push air down... | Lift-off beside the pier, airflow down, thrust arrows grow x4. Altitude ladder on the side climbs toward the deck | `01 CLIMB`, formula T = k w^2, altitude ladder |
| 02 HOLD HEADING | Two props clockwise... twists cancel. | Top view with the bridge deck edge below: CW and CCW arcs cancel. A camera heading line stays locked on the weld | `02 HOLD HEADING`, heading readout holding steady, NET TWIST 0 |
| 03 FLY THE GIRDER | It tilts... turns to face the weld. | Chase shot under the deck between the floor beams: back motors brighten, nose dips (slow motion), it flies along the girder. Then a diagonal pair speeds up and it yaws to face the weld | `03 FLY THE GIRDER`, waypoint ticks along the path, yaw arc |
| 04 HOLD IN THE GUST | The gyroscope feels the wobble... | Slow motion: a gust through the span knocks it off the hold point, it snaps back. Cut to the flight-controller macro with signal pulses | `04 HOLD IN THE GUST`, HOLD ERROR readout (ILLUSTRATIVE), UPDATES / SEC counter |
| Payoff | It holds. The shot is sharp. | Camera viewfinder overlay: the weld close-up racks into focus, shutter flash | Viewfinder frame, focus box, `IMAGE CAPTURED`; the mission plan ticks all four steps |
| End card | Four motors. One brain. ZUREL... | Hero orbit under the bridge, then the logo | `ENGINEERED FOR THE MISSION.` / zurelcontracting.com / `FOLLOW FOR MORE SYSTEMS BREAKDOWNS` |

Brand lock: top-left `ZUREL / HOW IT WORKS`, top-right topic tag `QUADCOPTER`.

## Build notes

- New: wet-steel and drip pass on the bridge, the launch pad, the flight path and waypoints, the shots under the deck,
  the weld target and close-up, the viewfinder payoff, the mission plan, the altitude ladder and the heading readout.
- Kept from v2: the drone, slow motion, the gust and hold-point system, the flight-controller macro, the sound library.
- Timing re-syncs to the new voiceover once it is recorded; then preview, then final.
