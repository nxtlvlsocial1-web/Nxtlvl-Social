# ZUREL: How a quadcopter drone works (9:16 Reel)

Style: a blend of both client references. A detailed matte-grey 3D quadcopter with smooth macro camera moves through
its parts (reference 1), on ZUREL's dark wireframe grid with numbered chapters, one formula and small mono data panels
(reference 2). ZUREL blue `#73B7FF` is the only accent; bold Barlow Condensed captions with the key word in blue.
Voiceover: made by the client in ElevenLabs (Eleven v3, audio tags in brackets). No music.

## Voiceover script (paste into ElevenLabs as is)

```
[calm] This drone is holding perfectly still in the wind.
[curious] No wings. No rudder. No flaps. Just four propellers.
[explaining] Each one pushes air down. Double its speed, and you get four times the thrust.
When all four together match the drone's weight... it hovers.
[short pause] But every spinning prop twists the body the other way.
So two spin clockwise, two counter-clockwise, and the twists cancel out.
[building] To fly forward, it doesn't steer. It tilts. The back motors speed up, the nose dips, and the thrust pushes it ahead.
To turn, one pair speeds up, the other slows down, and it rotates in place.
[impressed] The brain is the flight controller. Its gyroscope feels every wobble, up to thousands of times a second, and corrects all four motors before you'd ever notice.
[short pause] [confident] Four motors. One brain.
[calm] ZUREL. Engineered for the mission.
```

About 135 words, roughly 48-52 s at a natural pace.

## Shot plan (timed to the voiceover once it arrives)

| VO line | Picture | Overlay |
| --- | --- | --- |
| Holding still in the wind | Drone hovering over the wireframe terrain, wind streaks passing it, camera orbits slowly | Hook title |
| No wings, no rudder, no flaps | Macro push along the bare arms past each motor | |
| Pushes air down, 4x thrust | Into one propeller: blue airflow lines pulled down through the disc | I. LIFT, `T ∝ ω²`, panel: rpm x2 -> thrust x4 |
| All four match its weight, hovers | Pull back: four thrust arrows up, one weight arrow down, balanced | panel: thrust = weight |
| Every prop twists the body | Top view, one prop spins, the body starts to rotate the other way (ghost) | II. BALANCE |
| Two CW, two CCW, cancel | Top view, rotation arrows on the diagonal pairs, the twist arrows cancel | panel: CW 2, CCW 2, net 0 |
| To fly forward, it tilts | Side view, back motors glow, nose dips, thrust vector tilts, drone glides | III. MOVE |
| To turn, one pair speeds up | Top view, one diagonal pair glows, the drone yaws in place | IV. TURN |
| The brain is the flight controller | Macro dive into the board: IMU chip, blue signal pulses run along the wires to the four ESCs and motors | V. THE BRAIN, panel: loop up to kHz |
| Four motors. One brain. | Pull all the way back to the hovering drone | |
| ZUREL. Engineered for the mission. | Logo on the dark terrain | End card |

## Fact notes

- Static propeller thrust scales roughly with the square of rotational speed (T ≈ k·ω²), so doubling the speed gives
  about four times the thrust.
- Diagonal motor pairs spin the same way; two clockwise and two counter-clockwise cancel each other's reaction torque.
- Pitch and roll come from differential thrust (back pair faster tilts the nose down); yaw comes from speeding one
  diagonal pair and slowing the other.
- Flight-controller gyro loops run from hundreds of times a second (many autopilots) up to several thousand
  (FPV flight controllers), hence "up to thousands of times a second".
