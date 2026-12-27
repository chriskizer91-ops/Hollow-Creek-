# Speed on the owner's phone (Pixel 7a, Mali-G710, 60 Hz, tier "mobile")

One frame at full sharpness, in ms, from the speed test card in the game. 30 pictures a second leave 33 ms for everything, about 26 ms for the chip.

| | Version 11 | Salt Pan, step 2 | step 5 | step 8 | step 9.1 (battery saver on / off) |
|---|---|---|---|---|---|
| Dots of the 3D picture | 489 x 1034 (held upright) | the same | the same | the same | the same |
| Driving, pictures a second | 33 of 60 | 30 of 30 | 44 of 60 | 30 of 30 | 30 of 30 |
| Slowest frames | 100 | 33.5 | 66.7 | 33.4 | 33.5 / 33.4 |
| Of that the processor, at most | | | | 13.2 | 11.3 / 10.1 |
| Sharpness while driving | 59% | 59% | 59% | 59% | 100% |
| Rolling Grass | 48.6 | 43.1 | 30.2 (Open Flats) | 20.2 | 19.1 / 19.5 |
| The Mirror | 51.0 | 47.1 | 25.5 (The Lagoon) | 19.2 | 18.0 / 17.6 |
| Jump Dunes | 66.2 | 60.3 | 25.0 (Palm Road) | 19.3 | 18.3 / 18.3 |
| The Blue Mud | | | | 22.1 | 21.3 / 21.0 |
| without grass and trees | -4.8 | -4.8 | -0.4 (palms) | -0.7 | -0.1 / 0.0 |
| without shadows | -0.5 | -0.0 | -0.7 | -0.9 | -0.6 / -0.5 |
| without reflections | -0.2 | -0.3 | 0.0 | -1.2 | 0.0 |
| without the mirror | | | | -2.5 | -2.1 / -1.9 |
| without the blue, in its mud | | | | -1.6 | -0.8 / -0.9 |
| without the spray, at speed | | | | -1.8 | -1.0 / -1.5 |
| with 30% less sharpness | -15.9 | -14.6 | -7.9 | -3.9 | -3.3 / -2.9 |
| processor | 6.8 | 2.7 | 2.3 | 2.9 | 2.4 / 2.0 |
| chip, by the browser's flag (fence) | | | | 35.9 | 34.4 / 35.9 |

What follows from it: 30% less sharpness is 51% fewer dots, so about 31 ms hang on the dots of the 3D picture (the ground's material above all) and about 17 ms do not (the passes at screen size,
the triangles, the processor). The estimates of the brief (21 ms at 30 a second) were too hopeful by about two.

Step 5: about 15 ms hang on the dots, about 15 ms do not. At the lowest sharpness that makes 20 ms, too much for 60 pictures a second (16.7) and well inside 30 (33.3), at full sharpness.
In between it wobbles, one picture late, the next in time: 44 a second, the slowest 66.7 ms. The game does fall back to an even 30 by itself, but only after half a minute, and the test is over sooner.
So from step 6 on a 60 Hz phone starts at 30 and goes up only if the chip has room (s6_2_beat.py); "Frame rate" in the settings still forces 60. Not known yet: whether the 66.7 ms are the chip's
queue or the processor's; from step 6 the card says so.

Step 8: a picture at full sharpness takes 20 to 22 ms of the 33 there are, and not one came late, yet the sharpness sat at its lowest (59%). The flag the browser gives at the end of a picture
says 36 ms: it counts the wait in the queue too, and the automatic sharpness took it for the chip's time. The self-tuning went by the sharpness, so it had also shortened the shadows, simplified the
palms and taken a third of the drops. From step 9 (s9_1_sharp.py) only pictures that really come late bring the sharpness down.

Step 9.1: the repair of the sharpness holds: 100% all the time and not one late picture, with the battery saver on or off alike. 12 of the 33 ms are left over in the slowest place. So step 9.2
(s9_9_phone.py) lifts the top of the sharpness from 489 x 1034 to 613 x 1294 dots (56% more), which by the row "30% less sharpness" should cost 3 to 4 ms. Not measured on the phone yet.

# Speed on the owner's laptop (NVIDIA GeForce RTX 5060 Laptop, tier "high", 1910 x 873)

| | Version 11 | Salt Pan, step 2 |
|---|---|---|
| Screen, pictures a second | 75 | 144 |
| Driving, pictures a second | 63 of 72 | 72 of 72 |
| Slowest frames | 34.6 | 14.1 |
| Sharpness while driving | 95% | 100% |
| Rolling Grass | 10.4 | 5.4 |
| The Mirror | 9.4 | 5.0 |
| Jump Dunes | 9.4 | 5.5 |
| without grass and trees | -3.5 | -2.3 |
| with 30% less sharpness | -2.1 | -1.7 |
| processor | 3.9 | 0.6 |

The two were not measured alike: the screen ran at 75 Hz in the first and 144 Hz in the second, and the processor's own share fell to a sixth, so the laptop was most likely saving power the first time.
Only the second column says what the laptop can do: 5.5 of the 13.9 ms it has at 72 pictures a second.
