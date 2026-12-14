# ZUREL reel 2: "Last seen" (draft for voicing)

Audience: people in federal contracting and engineers in general.
Idea (client notes, 2026-12-14): seeing something once is not the same as knowing where it is going. One sighting
says where it was at that instant. More sightings become a track that shows how it has been moving. If it goes into
cloud, the last known spot stays on screen, but that does not mean it is still there.
Point of view: one stationary observer on the ground, looking up. Story device taken from the client's reference reel:
open on the mistake, rewind, then walk through it.
Landing line (client): "The screen shows what the sensor has seen, not everything that's happening in the sky."
Length: about 121 words, about 52 to 55 s of voice, about 56 s with the end card.

Guardrails (PDF brand lock and guardrails, 2026-12-13): educational only. A generic light aircraft, a generic observer,
no named sensor or system. No claim that ZUREL builds, sells or holds contracts for anything shown. No range,
accuracy or update-rate claims; any number on screen is a clock or a count, labelled ILLUSTRATIVE. No em dashes.

## Voiceover (ElevenLabs, same voice and settings as the quadcopter reel: Odom, Resonant / Powerful / Motivational)

Paste as is. The bracket tags set the delivery.

```
[calm, certain] The screen says the aircraft is right here.
[flat] It isn't.
[quick] Rewind. Watch from one spot.

[clear] One sighting puts one dot on the screen.
It shows where the aircraft was at that instant. Not where it's going.

[building] More sightings come in. The display joins them into a track.
Now you can see how it has been moving.

[slower] Then it flies into cloud. The sightings stop.
The trail turns grey. Last seen.
The dot stays put. The aircraft doesn't.
[tense] Every second, it could be farther away.

[lift] There. It comes back out. New sighting. The live dot returns.
And not where the old track pointed.

[measured] The screen shows what the sensor has seen, not everything that's happening in the sky.
[warm] ZUREL. Engineered for the mission.
```

## Beat sheet

| Beat | VO | Picture | On screen |
|---|---|---|---|
| Hook (0-4 s) | The screen says the aircraft is right here. It isn't. | Observer's view of a dusk sky over low hills, a bank of cloud. A grey dot sits on the screen with a grey trail, labelled LAST SEEN. Pull back to a wide shot: the real aircraft, nav lights blinking, is coming out of the far side of the cloud, far from the dot | `LAST SEEN` tag on the grey dot, `ACTUAL` callout on the aircraft, topic tag `TRACKING` |
| Rewind | Rewind. Watch from one spot. | Rewind icon, the picture scrubs back, the aircraft flies backwards out of the cloud. Drop to the observer: a small tripod post on a hilltop, marked STATIONARY OBSERVER, then into its view | `OBSERVER // STATIONARY`, `ILLUSTRATIVE SCENARIO` |
| 01 One sighting | One sighting puts one dot... Not where it's going. | Observer view. The aircraft crosses the sky. A sighting pulse rings it once and leaves one blue dot. A question-mark fan of possible headings opens from the dot | `01 ONE SIGHTING`, dot label `T+0`, fan labelled `HEADING: UNKNOWN`. HUD: `SIGHTINGS 1` |
| 02 Track | More sightings come in... how it has been moving. | More pulses. Each leaves a dot, the display joins them into a line. The fan closes into one arrow along the track | `02 TRACK`, dots timestamped `T+1, T+2...`, `DIRECTION: KNOWN` arrow. HUD: `SIGHTINGS 6` |
| 03 Cloud | Then it flies into cloud... The aircraft doesn't. | The aircraft slips into the cloud. Pulses stop. The trail drains from blue to grey, the head dot gets a `LAST SEEN` tag and a clock. Cut wide (side view): the sight line from the observer to the aircraft hits the cloud and breaks. Inside the cloud the aircraft keeps flying and turns, while the grey dot stays where it was | `03 NO UPDATES`, `LAST SEEN` tag, `NO LINE OF SIGHT` on the broken sight line. HUD: `LAST SIGHTING 00:03 AGO` counting up |
| Uncertainty | Every second, it could be farther away. | Back in the observer view: an amber ring grows around the grey dot as the clock runs | Ring labelled `COULD BE ANYWHERE IN HERE` (ILLUSTRATIVE). HUD clock still counting |
| 04 Back in view | There. It comes back out... not where the old track pointed. | The aircraft breaks out of the cloud on a new heading. A pulse, a new blue live dot. The old grey track's arrow points somewhere empty; a new blue track starts from the live dot | `04 LIVE AGAIN`, `LIVE` tag, the old arrow labelled `OLD TRACK`. HUD: `STATUS LIVE` |
| Landing line | The screen shows what the sensor has seen... | Pull back to the wide view: the observer, the cloud, the grey trail, the gap, the new blue track. The whole story in one frame | Captions word by word, hold on the line |
| End card | ZUREL. Engineered for the mission. | Logo card | `ENGINEERED FOR THE MISSION.` / zurelcontracting.com / `FOLLOW FOR MORE SYSTEMS BREAKDOWNS` |

Brand lock: top-left `ZUREL / HOW IT WORKS`, top-right topic tag `TRACKING`, word captions in the condensed face,
bottom HUD readout, safe zones top 250 px and bottom 400 px.

## Look (different from the quadcopter reel, as the PDF asks)

- Blue-hour sky over dark hills, real 3D cloud bank lit warm from below, a small generic light aircraft with blinking
  red, green and white nav lights.
- The display is drawn over the sky like a sensor screen: thin white lines, blue for live, grey for last seen, amber
  for uncertainty. No grid floor.
- Two camera views only: the fixed observer view (never moves, because the observer is stationary) and a wide side
  view that shows what the observer cannot see.
- Slow motion on the sighting pulses and on the moment the aircraft comes out of the cloud.

## Build notes

- Timing syncs to the recorded voice; then preview, then final.
- Sound: wind bed, soft sighting pings, a dull cut-off when the updates stop, a ticking clock under the last-seen beat,
  a brighter ping for the live dot. Commercial-use licences only.
