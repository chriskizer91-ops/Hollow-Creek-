# SALT PAN: guide for Claude

A driving game in one HTML file, made out of Hollow Creek 11: the same trucks and the same driving, a new world (a small tropical island in an endless flooded salt flat) with the look of the film PAN 2. The owner, artist name **noiz**, can't code, plays on a Pixel 7a and on a laptop with an RTX 5060. Explain in plain words, show pictures, send a file that opens in Chrome. The credit is **NOIZY STUDIO PRODUCTIONS**, with a Z and a Y.

The brief: `drive/salt-pan/BRIEF.md` on branch `claude/gifted-albattani-p78dmk` of `lantern-engine`, with the goal pictures beside it.

## Never

- Never change anything outside `salt-pan/`: version 11 is a film set of its own.
- Never change the driving (weight, springs, engine, tyres, traction). `checks/protected.json` holds the fingerprints of those functions, `checks/check.py` compares them. Do not run it with `--write`.
- Never draw from `Math.random` in anything that runs while driving: it decides the soil, and the drive would come out different.
- Mobile and Low are for the phone. What only a laptop can pay for goes behind `lv()` or `#ifdef LAP / FINE`.

## How it is built

`build/base` is version 11. Every step `build/s<number>_<name>.py` changes it by exact replacement of text (`r(old, new)`; it stops if the old text is not there exactly once) and brings in whole files from `build/src/`.

```
cd build
python3 build.py              # Salt-Pan.html and test.html (test.html has the handles the checks need)
python3 build.py --release    # and copies it to ../game/Salt-Pan-1.html, the file the owner gets
python3 build.py --studio     # the film set, ../studio/out/set.html
```

| Source | What it does |
|---|---|
| `clock.js`, `sky_pairs.json`, `../art/` | the clock, sun and moon, the film's skies mixed by the hour |
| `island.js`, `places.js`, `flats.js`, `endless.js` | the island, its places and depths of water, the flats that go along with the truck and have no edge |
| `sheet.js`, `sheet.glsl`, `sheet_lap.glsl` | ground and water in one painter: the phone's, and the laptop's with its own (Medium, High, Ultra). The mirror |
| `trail.js` | wakes, the blue in the ruts, and on a laptop the track itself, sharp |
| `spray.js` | sheets, drops, mist, crowns, dust |
| `truck.js`, `truck.glsl` | paint, dirt, lamps, blue light from below |
| `palms.js`, `palms_place.js`, `reeds.js`, `flares.js`, `glass.js` | palms, reeds, the red torches, wet panes |

Levels: `mobile`, `low`, `medium`, `high`, and `ultra`, which is no level for a player: it is the film set (`studio/CLAUDE.md`).

## Checks

- `python3 checks/check.py --part=1` to `--part=4`: 87 checks in four parts, about 25 minutes together on four cores. All of them before every release.
- `python3 checks/same.py`: drives the same way in version 11 and here, and compares to the last digit.
- `node checks/set.js <port> [page] [W] [H] [level] [phone]` keeps the game open; send it JavaScript by `curl --data-binary` and it saves a picture. `SHOT.go({u,v,yaw,hour,drive:{thr,s},n,eye,look,fov})`.
- A picture just after a cut has steps on its edges, and a slow computer lowers the sharpness by itself (`res` in the answer). Draw 25 pictures or more before you judge edges.
- The speed of a real machine can't be measured here. The owner sends the speed test card out of the game's menu; `SPEED.md` keeps them.

## Places (u, v: metres east and south of the island's middle)

camp 0,650 · beach 0,700 · jumps 480,420 · lagoon 360,-215 · pass 652,-404 · sandbar -727,-222 · mangrove mud -340,640 and -560,610 · palm road -560,60 · open flats 0,1500 · the blue mud 60,1790 and 260,1790
