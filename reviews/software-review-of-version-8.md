# Redline County: Hollow Creek 8 — a review of the game as software

Review only. `n8` and `n7` are unchanged (checksums match). Line numbers are `code.txt` = `n8/Hollow-Creek.html`. Test scripts and pictures are in `review8/t/`.

**REPRODUCED** = seen in the running game. **CONFIRMED** = read in code that the shipped game runs. **SUSPECTED** = not proved.
All 4,734 comments were read, including the 1,728 inside one packed line (22953).

---

## 1. What this software is

A hand-tuned off-road driving simulator that has grown inside the body of about a dozen earlier games. Its own part is the soil, the water, the truck model, the winch and the camera crew. That part is serious work, and it is sturdy: I started the game with storage blocked, storage full, damaged saves, three kinds of broken background worker and no sound system, and reset the graphics chip mid-drive. It drove or recovered every time.

The weak part is the join between Hollow Creek and the games underneath it. The soil and the driving were rebuilt for the new map. The menus, map lists, place names, garage and some switches still belong to the older games, and a few of them now do the wrong thing. The three worst are small repairs.

It has no safety net as a project. It is made by 390 text replacements on one 24 MB file, there is no version history, and the tests its comments rely on are not in the workspace.

**Size: 28.4 MB (29.8 million bytes). 25.1 MB is pictures and models; 3.3 MB is code, of which 0.73 MB is comments.**

---

## 2. What the comments tell

### Shaped by the owner (the comment says so)

| Line | What it records |
|---|---|
| 16438 | "the owner plays at 200% traction every time, so that is where it starts" |
| 24419 | "his rule: every button has to earn its place" |
| 26534 | The sky-yank: "It might technically be a bug, but it's a bug that's staying." The next words tell the programmer not to add the fix. |
| 5657 | "wet soil is dark not shiny" (14 Nov). All soil shading was redone from this. |
| 24687 | Ripples must be simulated from the solid body moving through water, not drawn (15 Nov). |
| 24940 | A rut dug beside water fills; "It wouldn't explode out of it unless you hit a rut that was already there." |
| 25613 | A drowning engine chokes first; the Stock breathes at the hood, the Rock & Mud at the snorkel (13 Nov). |
| 5785 | "I actually kind of like it being a big giant sand dune that's 10,000 ft tall" (16 Dec) |
| 26259 | Jumping to the lake lands in the middle "as is being requested by one of the play testers, my son." |
| 26991 | Clear All Ruts, so hill climbs can be repeated |
| 27012 | "we're getting close to the point where I want to add the point system." The comment adds "Not points yet". |

Also his: the jumps (12737), the mountain (13135), bigger tyres (26073), engine tunes (26085), winching out of a lake (26570), the map's one MENU button (26907), his own ground photographs (5033), fastest engines for the star SUVs (7892), light graphics tier at every start (16609).

### Decided by the AI authors

- 26438 "GETTING STUCK IS THE GAME."
- 12749 "WHAT THE TEST DRIVES TAUGHT": why ramps have long straight tops.
- 26485 A winched truck must plough mud, with limits "each learned from a hole it dug": "build 9 carved a valley into the pond's bank".
- 11002 A 260 mph hit on a tree spun the truck until the numbers ran out and the screen went black. The cap on tumbling comes from that.
- 10686 "THE TRUCK, BY THE BOOK": Hollow Creek 7's new truck model. No comment ties it to a request.

### Never finished

- **Points** (27012). The jump measuring works; nothing scores it.
- **Recorded voices** (11999): "Empty until they arrive". The list is still empty.
- **Phone budgets** (15940): "None of them can be measured on the Pixel 7a's Mali-G710 from here, so they start where the picture doesn't change and the owner trims". The panel he would trim them with is hidden in this build.

### Comments that no longer match the code (each checked)

| Line | Says | Is |
|---|---|---|
| 6689 | Digital Engine "UNCHANGED... byte for byte" | Edited inside the markers (7459, thin air) |
| 10673 | Realistic: "ABS and the automatic, nothing else" | A steadying hand acts on it too (10988) |
| 10989 | Eased back past "about 6 degrees" | 8.9 degrees with the new truck (10994) |
| 11361 | Non-Sim levels "exactly as before" | They have the new truck; Sim has the old one (10805) |
| 16609 | Laptops start on Low, "the owner's call" | They start on High (16614) |
| 16483 | T steps 75, 100, 125, 150% | 100, 150, 200% (16440) |
| 24418 | No N2O button on the phone | It is there |
| 12565 | The Trailhead, River, Track, Ridge, Quarry map | Most of it is gone |
| 13135 | Mountain starts 3,100 m south | 1,700 m |
| 14827 | Boulders and ledges on the Great Dune | Removed in version 6 |
| 20611 | Lap "a little over a mile" | 0.92 mile |

The comments are the project's only history, and good history. Keep them when code is cut.

---

## 3. Map of the software

KB includes comments. "Ran" comes from recording which code executed in an 11-minute scripted phone session. Background workers cannot be recorded that way, so the land generator and showroom kit are left out of that count.

| System | Lines | KB | State |
|---|---|---|---|
| Renderer, shaders, display (1337-6610) | 5,270 | 290 | Live. 26 KB is the old city's shader, never built |
| Digital Engine (6688-7880) | 1,190 | 96 | Truck engines live. About half is trains, ships, steam, chainsaws |
| Car bodies, machines, builds (8205-10334) | 2,130 | 181 | SUV live; other cars, quads, tractor, semi dead |
| Physics, ground, chassis, Sim (10335-11499) | 1,165 | 90 | Live |
| Computer drivers, electric car (11500-11963) | 465 | 41 | Dead but for the bumping code |
| Land generator (12002-14339) | 2,340 | 216 | Live; town, park, roads and loop inside it dead |
| Streaming, plants, trees, dust, spray (14340-16381) | 2,040 | 175 | Live |
| Garage parts, ratings, showroom, dyno (16805-17414, 21606-22780) | 1,790 | 170 | Live |
| Feats and money (17415-17668) | 254 | 21 | Off |
| Game loop, input, cameras (17786-18490, 23357-23891) | 1,240 | 110 | Live |
| Career, races, traffic, police, clocks, challenges, jobs, career tune (within 18491-20884, 22781-22881) | 2,460 | 221 | Off. The map still draws their marks |
| Soil and water (24479-26058) | 1,580 | 134 | Live; the heart of the game |
| Winch, strap, bog, tyres, map menu, sound on return (26059-27117, less the plane) | 845 | 85 | Live |
| Bush plane (23892-24229, 26163-26376) | 550 | 48 | **Live but hidden** (finding 6) |
| Studio showroom kit (line 22953) | 1 | 1,092 | Parts for 17 cars; this game needs two |

| Embedded data | MB | Used by |
|---|---|---|
| Rock & Mud and Stock play models (1069, 1074) | 8.0 | The parked second SUV, and a fallback |
| Bush plane (1076) | 4.3 | Only the hidden plane |
| Ground photographs | 4.3 | Live |
| The two 218,000-triangle trucks and thin copies | 3.2 | Live |
| Sky, clouds, painted ranges (1387) | 2.4 | Live |
| Leaf pictures (15613) | 2.2 | Live |
| Title picture 0.7, fonts 0.2 | 0.9 | Live |

**What could go unnoticed by a player**
- About 1 MB of code (3-4% of the file): the switched-off games, about 0.45 MB of other cars in the showroom kit, the non-car engines, the city. Outside the generator and kit, 553 KB of about 1,935 KB never ran. The gain is safety and clarity, not speed.
- 4.3 MB more if the plane goes (his choice).
- 8 MB more if the parked SUV is drawn from the newer truck. That needs real work: the phone keeps only one of those in memory now.

---

## 4. Findings, ranked by what matters to the owner

### 1. Held upright, the BAY button does nothing
- **Where:** 21531-21532; `#sasDrive` in the bay's top bar.
- **What happens:** the tap opens the bay, whose DRIVE button is directly under the finger. The end of the same tap presses it, and the bay closes at once. BAY is the only way from driving to the garage, settings, cameras list and driving levels. Sideways it works.
- **How I know:** REPRODUCED on the shipped file, 6 taps of 6, at two phone sizes and two press lengths. Version 7 does the same (3 of 3).
- **Fix:** ignore any click for 0.6 s after BAY is lifted. Tried on a copy: the bay stays open, and DRIVE then works. **One or two lines, very low risk.**

### 2. The game swaps the truck you picked, and loses garage work
- **Where:** two separate records of "your truck": the title and map (26072-26162) and the garage (`RIGS`, rebuilt by `spawnRig` 18004).
- **What happens (all REPRODUCED):**
  - Start in the Stock SUV, set Driving to Sim: you are in the 2,175 hp Rock & Mud. Setting it back does not return the Stock.
  - In the Stock, the garage lists the Rock & Mud's parts (10.4 big-block). Changing the paint puts you in the Rock & Mud.
  - Build > Stock, paint it, close the game: next START gives a factory Stock.
  - It goes the other way too: with the Stock last worked on in the garage, a Rock & Mud on 40s became the 294 hp Stock on 29s when I picked Sim.
- **Fix:** (a) whenever a truck is made, copy its parts to the garage's record. Tried on a copy: the swap on Sim and the wrong parts list are both cured. (b) Keep a saved set of parts for each SUV. **About 30 lines, low to medium risk.**

### 3. The map still sends you to places that are gone
- **Where:** Things to Do 26936-26952 and 17948; guide 26258; map marks 21231-21240; county names 25963; place names 13288, 17875.
- **What happens (REPRODUCED by trying all 20 entries):** ten of twenty are not here.
  - DOWNTOWN sets you down in Big Creek, in water.
  - HILL CLIMB says "AT THE LINE. THE HILL CLIMB: 142 FT" on flat sand.
  - THE TRACK starts a 1.8-mile lap clock in empty dunes.
  - THE LEAP, THE RIVER, THE LAKE, CREEK GAP, RIVER JUMP, LAKE JUMP and BIG AIR lead to bare sand or salt.
  - OR GUIDE ME THERE for The Lake points 2.2 km the wrong way, onto the Great Dune. In Real mode that arrow is what a tap on the map gives you.
  - The map shows small marks for 23 old challenges and for old job-givers. The county view still names DOWNTOWN, HIGH COUNTRY and THE LEAP.
  - A strip about 95 m wide inside the edge of the map is called "The bank", though there is no bank.
- **Fix:** replace the list with this map's own places, delete the lake's old landing, stop drawing the old marks. **About 30 lines, low risk.**

### 4. Two things about the driving he should know and decide
- **"Sim" is the older truck.** Hollow Creek 7's truck model is switched off on Sim (10805), so the level described as the most real is the one without it. Measured: the Stock stops from 60 mph in 162-167 ft on Realistic, 133-141 ft on Sim. CONFIRMED and measured.
- **A hidden hand keeps the truck upright on every level** (10988-10996), Sim included. In one hard flick at 70 mph on grass, the Rock & Mud leaned 15 degrees with it and 68 without. The Stock on Realistic needed no help. The menu still says Realistic "rolls if you ask it to". REPRODUCED.
- **Do:** ask him. Suggestion: give Sim the new truck, turn the hand off there, and say in the menu that Realistic has it. **Small change, medium risk: it needs his test drive.**

### 5. The project could be lost or broken by accident
See section 5. Nothing here fails in play, but it outweighs everything below this line.

### 6. A flyable plane and a paved mountain road nobody is told about
- The bush plane stands on the sand beyond the map's south-east corner. Map > WHOLE MAP > THE HERON > JUMP, then the HERON button. REPRODUCED: I got into it; I did not test flying.
- The Pass, an asphalt road with white lines, still climbs the Great Dune toward a runway that was removed.
- **Decide:** make them features, or remove them (the plane is 4.3 MB). The title picture shows the plane.

### 7. The ten places and the lap have nowhere to be seen
- Places and lap bests are saved (20611-20642), but no screen lists which places are found, which are left, or your best lap. The start line is not marked. CONFIRMED.
- **Fix:** one small page in the map's MENU. It is also the natural home for the points he asked for. **About 40 lines, low risk.**

### 8. "Morning" is the old "Afternoon"
- Version 5 of the build wrote a new morning light (17692). At start-up an older Mud Lab step overwrites it with its own Afternoon (26429-26431). REPRODUCED: with Morning picked, the light in use is named Afternoon.
- The menu and photo mode say Afternoon; the title says Morning.
- **Fix:** keep the light he has been approving and call it Afternoon everywhere, or show him the lost morning. **One line either way.**

### 9. Laptop only: the T key erases engine tunes
- Hand-made engine tunes and the traction setting are saved in the same slot, `hollow:rt-tune` (8058-8062 and 16447-16454). Press T, restart: the tune is gone. Leave the bay: the traction setting is gone. REPRODUCED. A phone has no T key.
- **Fix:** give one its own slot. **Two lines, low risk.**

### 10. Smaller things
- **Drive tab > Build still offers Sleeper (1,478 hp) and Race (1,216 hp).** The garage hides them. REPRODUCED.
- **"Turn your phone sideways" never goes away upright** (68-69).
- **Text and buttons are small:** driving buttons are 62 x 34 with 10-pixel lettering, menu buttons about 30 high. Android's usual advice is 48 high.
- **Old wording:** hints mention "street furniture in town", "rock on the Great Dune" and out-of-date picture settings (15303, 16593). Settings offers "Other cars' engines" and "Clear money". The Easy Trail heads for a quarry that is gone. Saved photos are named "Mud-Lab-...".
- **Nothing says when saving fails.** With storage blocked the game plays normally, then forgets everything. REPRODUCED.
- **Laptop:** U in the film cameras is both slow motion and hook-up. A graphics level picked in the menu lasts for one start only.
- **SUSPECTED, needs his phone:** the steering area touches the screen's left edge, where Android's Back swipe starts, and nothing in the game catches Back. There is also no full-screen button and nothing to keep the screen awake.

---

## 5. Keeping it alive: the build and the owner

**How it is made.** `build.py` opens a finished Look 9 page in another folder and makes 390 exact text replacements from 20 scripts. 68 of them edit text an earlier step made or changed, and 31 are themselves rewritten later.

**Good:** every replacement must match an exact count or the build stops. I re-ran it in memory and got the shipped file exactly.

**Risky:**
- The check proves that text was found, not that the change does anything. Finding 8 passed it.
- The same fact is written in many places. The lake's position is in four live lists and twice in a shader, plus two forgotten old ones. That is how finding 3 happened.
- 22 functions are replaced again later in the file (`resetCar`, `s2For`, `makeCar`...), so reading the first one misleads.
- The original source folders and the tests the comments name (`physcheck.js`, `ml-drive.js`, `ml-yank.py`, `check_de.py`) are not in this workspace. The comments treat them as guards on the feel.
- 34 helper scripts exist. Nearly all print numbers or pictures for someone to judge; only `eq.py` can fail by itself.
- No version control. Old versions are folder copies.

**What an owner who does not code needs**
1. **A backup that is the whole project:** the Look 9 base page, the 20 scripts, `trk/`, `leaf/`, the tests and every shipped version, in one of his GitHub repositories, one labelled entry per version. The finished HTML alone is not enough to rebuild from.
2. **A two-page guide to the game:** what is in it, where things are, what is switched off.
3. **Version notes:** a few plain lines each time, with what he asked for.
4. **A protected list,** given to every AI before it starts. First draft in section 6.
5. **A ten-minute check before each version:** both SUVs' 0-60, stopping distance and lean; pick each truck, change level, still the same truck; every map entry lands where it says; BAY opens upright and sideways; the sky-yank still flies.

**After that,** stop building on Look 9. Make version 8 the new base, split into named parts, with one list of places that everything reads.

---

## 6. What is good and should be protected

**Proved here**
- **Hard to break:** all nine failure tests passed (section 1, plus a browser too old to unpack the new truck model). The chip-reset recovery saves, explains itself and restarts. Sound returns after leaving the page. Rotating the phone with a thumb on the gas does not stick the throttle. The 11-minute session gave no page errors.
- **The Stock SUV behaves like a real one on Realistic:** 294 hp, 2,180 kg, 0-60 in 8.7-9.4 s, 60-0 in 162-167 ft.
- **The sky-yank still works:** 298 mph.
- **Jumping to the lake still lands in the middle.**
- **Private:** no web addresses in the page, and it made no requests.

**Protected settings, first draft**

| What | Where |
|---|---|
| Traction 200% | 16440 |
| Truck model: grip by surface, wheel weight, tyre and shock numbers | 10697-10714 |
| The steadying hand | 10994-10995 |
| Sky-yank: leave this line alone | 26536 |
| Wet soil dark, not shiny | 5657 on |
| Ripples simulated; ruts fill over 2.2 s after a 0.3 s pause | 24687, 24940 |
| Air intakes at 1.05 m and 2.05 m; 3 s of choking | 25639 |
| Reverse comes quickly when rocking free | 26629-26640 |
| Lake jump lands in the lake | 26264 |
| Great Dune: sand to 10,000 ft, snow from 7,000 ft | 5785 |
| Every button has to earn its place | 24419 |

---

## 7. Other people's work in the file

- **Fonts:** Chakra Petch, Saira, Saira Condensed, SIL Open Font License 1.1 (credited, 34).
- **meshoptimizer:** MIT, Arseny Kapoulkine (credited, 23094). The licence text itself is not included.
- **Named in comments without a licence:** a colour curve by Stephen Hill (3283), a crack pattern by Quilez (5155).
- **Pictures:** the ground photographs are described as the owner's texture packs (5033), the plane's paints as his from ChatGPT (24153). No source is stated for the title picture. Its truck wears an oval badge that looks like a real maker's, while the 3D cars were kept badge-free on purpose (8205).
- For private play none of this matters. Before sharing it publicly, add a credits page with the licence texts and paint out the badge.

---

## 8. What I would do next

1. **Back it all up** before anyone changes anything.
2. **Version 9 is repairs only:** findings 1, 2, 3 and 9, plus the wording. About a hundred lines, with a check for each.
3. **Ask him four things:** should Sim get the new truck; should the steadying hand be switchable; plane and paved road, keep or cut; Morning or Afternoon.
4. **Give the lap, the ten places and the jumps one page,** then talk about points.
5. **Rebuild the foundation** (section 5), cutting the dead games as part of it.

**Leave alone:** the soil, the water, the truck's numbers, the engine sound, the camera crew, the sky-yank. Do not cut dead code to gain speed; it barely runs.

---

## 9. What I could not determine

- Real frame rates, heat, battery life and load time on the phone.
- Whether saves survive on his phone. That depends on how he opens the file. Test: find a place, close Chrome fully, open the game again.
- Whether the Back swipe interferes with steering.
- Whether a second finger can open the map while a thumb holds the gas. My test could not lift one finger alone.
- Whether the steadying hand, or High on laptops, was his request. No comment says.
- How the driving feels. The lean and stopping numbers come from one scripted manoeuvre each.
- The laptop levels in play. Every run here used the phone level.
