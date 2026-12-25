# Redline County: Hollow Creek

An off-road driving game that runs in a phone's browser. Two trucks, one valley, endless salt flats one way and a 10,000 ft sand dune the other. The whole game is one file, with nothing to install.

This is an open experiment in how much detail a phone can carry: soil that packs, ruts and turns to mud, water that ripples because something moved it, and a truck with real weight on every wheel.

**To play:** download `game/Redline-County-Hollow-Creek-11.html` and open it in Chrome.

Designed and test-driven by **Noise Productions**. The code was written by Claude. The driving physics came from Claude Fable and Opus with Noise Productions testing every step, and a lot of real mud, ice and race-track driving went into it.

## What's in the game

- **Rock & Mud:** 2,175 hp on 37-inch tyres.
- **Stock SUV:** 294 hp on 29-inch tyres.
- **Ten places to find:** The Trailhead, The Jump Dunes, The Mirror, The Lake, The Rolling Grass, Red Gumbo, Chocolate Soup, The Black Bog, The Salt, The Great Dune.
- **Things to Do** (tap the little map, then MENU): the Creek Loop lap, the bog, the pull test, three trails, a rescue, top speed on the salt, the timed climb up the Great Dune, and more.
- **Four driving levels:** Kids, Middle, Realistic, and Sim, which adds tyre pressure, weather, brakes that fade and ground that can trip a sliding truck.
- **Switches in Settings:** slow motion on jumps, the jump camera, and rollover help.
- **Speed test** (Settings): about 30 seconds, then one card that says what your phone or laptop can do.
- **Cameras:** chase, hood, cockpit, drones, roadside, Film and Cinema 2.

## Don't touch

These are the owner's own calls. Don't "fix" any of them unless he asks.

1. **Traction starts at 200%.** That is how he plays.
2. **The sky-yank stays.** Get in the other SUV with the pull test's line still on, and it flies. His words: "It might technically be a bug, but it's a bug that's staying."
3. **JUMP to the Lake drops you in the middle of it.** One of the play testers asked for that.
4. **Wet soil is dark, not shiny.**
5. **Ruts fill with water** when they're dug down to it. They don't burst.
6. **Ripples come from the water moving.** They are never just painted on.
7. **An engine chokes before it drowns,** and how deep each truck can go depends on where its air intake is.
8. **Getting stuck is the game.** Reverse comes in quickly so you can rock the truck free.
9. **Every button has to earn its place.** Keep the phone's screen clear.
10. **The Great Dune is all sand,** 10,000 ft of it. No mountain, no paved road.
11. **No little rocks to trip the truck,** and the grass stays thin and wide.
12. **How each truck drives:** weight, springs, engine, tyres and soil. `checks/check.py` keeps a record of these and fails if any has moved.

## Versions

| Version | What changed |
|---|---|
| 1 | First small map: one valley, two SUVs |
| 2 | Sharper on the phone, with a phone truck made from the full Studio model |
| 3 | Opened up: grass, dunes, the Mirror, the Lake, four kinds of mud, salt one way, the Great Dune the other |
| 4 | Hit water fast and the truck skips |
| 5 | Switches for slow motion and the jump camera; Cinema 2 |
| 6 | Little rocks gone, thinner grass seen further, the steadying hand |
| 7 | New truck physics for Kids, Middle and Realistic; better ground, water and light |
| 8 | Speed: wasted work taken out, same look and driving |
| 9 | Repairs: BAY works upright, your truck stays the one you picked, the map lists only places that exist |
| 10 | Sim gets the new truck physics; rollover help has a switch; the bush plane and the paved road are gone, and the file is 4.5 MB smaller |
| 11 | Speed for the phone and the laptop, same look and driving: grass has its own light shader, 1,158 lamps from the old town that lit the empty fields are gone, two old hidden truck models are out (8.4 MB), and slow phones settle on an even 30. Settings has a speed test |

Versions 1 to 10 are in `older/`, each one playable.

**Never built:** points for jumps.

## For whoever works on it next

- **`build/`** makes the game. Run `python3 build.py`. It starts from the last big-map version in `build/base/` and applies the `b1` to `b23` files in number order. Each change must match the old text exactly, or the build stops and says so. It also makes `test.html`, the same game with hooks for testing.
- **`checks/check.py`** plays the game in a phone-sized browser and prints FAIL if something it knows about has changed. Run it before anything goes out. It needs Python, Playwright and Chrome.
- **`checks/`** also has `levels.py` (cornering, braking, flicks and jumps on any driving level), `same.py` (do two versions drive exactly alike?), `climb.py` (can both trucks still reach the summit?), `phys.py`, `haz.py`, `eq.py`, `air.py` and `film.py`.
- **`build/truck_order.c`** worked out which of the trucks' triangles show most, so the game draws those first. Its result is `truck_order.json`.
- **`reviews/`** has the speed review of version 7 and the software review of version 8.
- The computer that ran these checks had no graphics chip. Frame rate, sound and feel can only be judged on a real phone.

## Other people's work

- Fonts: Chakra Petch, Saira and Saira Condensed, SIL Open Font License 1.1.
- meshoptimizer's decoder by Arseny Kapoulkine, MIT licence.
- The ACES colour curve is Stephen Hill's fit. The way cracks are drawn is Inigo Quilez's.

The licence texts are in `licences/`, and inside the game file from version 10 on.
