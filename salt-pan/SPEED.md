# Speed on the owner's phone (Pixel 7a, Mali-G710, 60 Hz, tier "mobile")

One frame at full sharpness, in ms, from the speed test card in the game. 30 pictures a second leave 33 ms for everything, about 26 ms for the chip.

| | Version 11 | Salt Pan, step 2 | step 5 |
|---|---|---|---|
| Dots of the 3D picture | 489 x 1034 (held upright) | the same | | the same |
| Driving, pictures a second | 33 of 60 | 30 of 30 | 44 of 60 |
| Slowest frames | 100 | 33.5 | 66.7 |
| Sharpness while driving | 59% | 59% | 59% |
| Rolling Grass | 48.6 | 43.1 | 30.2 (Open Flats) |
| The Mirror | 51.0 | 47.1 | 25.5 (The Lagoon) |
| Jump Dunes | 66.2 | 60.3 | 25.0 (Palm Road) |
| without grass and trees | -4.8 | -4.8 | -0.4 (palms) |
| without shadows | -0.5 | -0.0 | -0.7 |
| without reflections | -0.2 | -0.3 | 0.0 |
| with 30% less sharpness | -15.9 | -14.6 | -7.9 |
| processor | 6.8 | 2.7 | 2.3 |

What follows from it: 30% less sharpness is 51% fewer dots, so about 31 ms hang on the dots of the 3D picture (the ground's material above all) and about 17 ms do not (the passes at screen size,
the triangles, the processor). The estimates of the brief (21 ms at 30 a second) were too hopeful by about two.

Step 5: about 15 ms hang on the dots, about 15 ms do not. At the lowest sharpness that makes 20 ms, too much for 60 pictures a second (16.7) and well inside 30 (33.3), at full sharpness.
In between it wobbles, one picture late, the next in time: 44 a second, the slowest 66.7 ms. The game does fall back to an even 30 by itself, but only after half a minute, and the test is over sooner.
So from step 6 on a 60 Hz phone starts at 30 and goes up only if the chip has room (s6_2_beat.py); "Frame rate" in the settings still forces 60. Not known yet: whether the 66.7 ms are the chip's
queue or the processor's; from step 6 the card says so.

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
