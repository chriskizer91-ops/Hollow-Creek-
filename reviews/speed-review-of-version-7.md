# Redline County: Hollow Creek 7 — speed review for the Pixel 7a

Review only: nothing under `n7` was changed. Line numbers are `code.txt` / `test.html`.

## In plain words

The game is slower on the phone than it needs to be for six main reasons, none of which is the new look of version 7:

1. **A leftover from the old town** runs every time new plants are laid out: it searches the ground for pavements that no longer exist. It is the largest single cost in the game's own code and the main cause of stutter at speed. One line removes it, with no change to the picture.
2. **The big spray** is drawn at full screen size, about 30 screens' worth of see-through sprites on top of each other, and nearly half of that is sprites already faded to almost nothing. The automatic resolution cannot help with it.
3. **The truck is 218,000 triangles, drawn twice a frame** (picture and shadow). That is 61-79% of every triangle in the frame, for something about 125 pixels tall.
4. **The soil under the truck is prepared on the game's main thread** in lumps (a 41 m block at a time), each lump a visible hitch.
5. **Two habits that phone graphics chips punish**: copying the half-drawn picture mid-frame whenever water is within 47 m (seen or not), and never telling the chip that a full-screen pass replaces its target.
6. **The tuning reacts to the wrong things**: CPU hitches are read as GPU load, and one long splash can strip the woods' detail for the rest of the session.

What version 7 added (longer reflections, sky in still water, sand ridges, blowing sand, salt crust, wind in the grass, lens flare, wheel sub-steps) was measured and is cheap. See "Checked and found fine".

## How this was measured, and what the numbers mean

- Chrome with a software renderer, 2 cores, phone profile: 915x412 CSS px, touch, DPR 2.625, automatic quality. The game picked `mobile`: canvas 1601x721, 3D drawn at 1089x490 (68%), `landSoil` shader built with `MLPHONE HALF LEAN_D MLSOIL`.
- **MEASURED** = counted or timed in the running game: draw calls, triangles, uploads and framebuffer use by wrapping the WebGL calls; JavaScript time per frame; memory through Chrome's debugger. JavaScript times are from the test machine. The phone's big core is probably 1-2x slower, so read them as ratios.
- **MEASURED (software)** = time per pass or per frame under the software renderer, forced to finish with a 1-pixel read. Only before/after ratios on the same frozen view mean anything.
- **COUNTED** = worked out from the code and the sizes in use. **ESTIMATED** = my judgement of the gain on the Mali-G710. No phone was available, so every millisecond figure for the phone's GPU is an estimate.
- Scenes follow the owner's `film.py`: grass field, Great Dune, salt flats, the Mirror with spray up, Big Creek (deep water), Red Gumbo (mud). Frames were driven at the phone's 45 fps beat.

### The frame, as the phone draws it (COUNTED, same in every scene)

22 framebuffer switches a frame:

| Pass | Size | Notes |
|---|---|---|
| Sun shadow, near | 1024x1024 | every frame |
| Sun shadow, middle / far | 1024x1024 | every 2nd / every 4th frame |
| Reflection probe | 64x64 | one face every 3rd frame |
| Main | 1089x490 | 3 targets (RGBA16F, RGBA16F, RG16F) + depth |
| Reflections (SSR) | 544x245 | |
| Fog | 272x123 | |
| Composite | 1089x490 | |
| TAA | **1601x721** | writes two RGBA16F targets |
| Half-size copy + mipmaps | 800x360 | |
| Dust and spray | **1601x721** | blended, own pass |
| Bloom | 800x360 down to 25x11 | 6 down, 5 up |
| Final | **1601x721** | to the screen |

Everything from TAA onward is at full output size and does not shrink when the automatic resolution lowers the 3D render.

### Per scene (MEASURED)

| Scene | Triangles / frame | of which truck | Draw calls | Uploads / frame | JS ms / frame: mean, p99, worst |
|---|---|---|---|---|---|
| Grass field, ~70 mph | 695k | 430k | 113 | 653 KB buffers + 547 KB textures | 6.4-7.7, 25-32, 32-38 |
| Great Dune, ~100 mph | 581k | 430k | 104 | 256 KB | 3.5, 12, 14 |
| Salt flats, ~80 mph | 543k | 430k | 75 | 36 KB | 1.7, 7.5, 8 |
| The Mirror, ~65 mph | 652k | 430k | 104 | 368 KB buffers + 452 KB textures | 10.0, 32, 36 |
| Big Creek, 14 mph | 664k | 430k | 117 | 221 KB + 356 KB | 8.7, 32, 41 |
| Red Gumbo, ~40 mph | 710k | 430k | 122 | 292 KB + 639 KB | 5.9, 26, 44 |

Frame budget at 45 fps is 22.2 ms for JavaScript and GPU together.

Software renderer, share of the frame by pass:

| Scene | Main | TAA | Final | Bloom | Spray/dust | Whole frame |
|---|---|---|---|---|---|---|
| Dune | 160 | 162 | 68 | 50 | 3 | 487 ms |
| Salt | 124 | 162 | 81 | 54 | 3 | 468 ms |
| Grass | 742 | 161 | 67 | 56 | 3 | 1106 ms |
| Mirror, spray up | 661-840 | 160 | 67 | 53 | **835-967** | 1870-2180 ms |

---

## Findings, ranked by expected gain on this phone

### 1. A search for the old town's pavements runs for every new plant plot

- **Where:** `rcLifePlot` 15080, the block starting line 15138 `if(Math.abs(x0+8)<560&&Math.abs(z0+8)<560){`; called from `rcLifePrepare` 15172, up to 12 new plots a frame (15188).
- **Now:** every 16 m plot within 560 m of the map's centre samples the ground at 64 points, plus up to 24 more around each hit, with `groundInto()`, looking for `'concrete'` to stand hydrants, benches, bins, meters and street trees on. In Hollow Creek the centre is the soil square (±819 m) and `rcHard()` is stubbed to `return false` (12921), so `groundInto` always answers from `mlGround` 25072, which can only say water, mud, sand, grass, ruts or dirt. Nothing is ever placed: 0 pieces of street furniture across 431 plots.
- **Why it costs:** each lookup is a full soil query (`mlBase`, four ruts, `mlWeights`). Plots are made out to 152 m from the camera, so the scan also touches soil blocks far outside the 61 m the soil itself needs, and each first touch builds a block on the spot (finding 4).
- **Change:** append to the condition on line 15138:
  `&&!(MLS.ready&&!MLS.off&&x0>MLS.x0+1&&z0>MLS.z0+1&&x0+16<MLS.x0+MLS.WS-1&&z0+16<MLS.z0+MLS.WS-1)`
- **Gain: MEASURED** (two fresh starts, same 270-frame drive from the grass start):

  | | Before | After |
  |---|---|---|
  | JS per frame, mean | 6.44 ms | 4.93 ms (-23%) |
  | p90 / p99 / worst | 12.5 / 27.6 / 32.3 | 8.7 / 19.0 / 24.8 |
  | Frames over 16 ms / over 22 ms | 20 / 7 | 4 / 1 |
  | `rcLifePrepare` per frame (worst) | 1.17 ms (27.4) | 0.04 ms (2.8) |
  | Soil blocks built | 31 | 5 |
  | Street furniture placed | 0 | 0 |

  It costs as much at 14 mph in the creek (2.3 ms/frame, worst 34 ms).
- **Looks:** none. **Risk:** very low. **Effort:** one line.

### 2. The big spray: about 30 screens of overdraw at full output size, half of it invisible

- **Where:** `hcsDraw` 16285, `FXP.particles` 16297-16325, shader `PUFF_FS` 6530-6600, pass at 3996-4003 on `mbFB`.
- **Now:** up to 520 spray sprites plus up to 500 dust puffs (`BUDGET.fx`, 15953) are blended at 1601x721 after TAA. At the Mirror at 62 mph: 453-472 sprites on screen, their quads covering **28-33 screens** in total; 121-133 are wider than 200 px. Each water fragment runs 6-9 hash-noise lookups, two `pow`, a depth read and the sky-fog function. 12-16 of those screens come from sprites whose final opacity is under 3%: the "clear lane" code (16287-16291) fades sprites between camera and truck to about 5% but still draws them full size.
- **Why it costs:** roughly 35 million blended fragments a frame, against about 1 million in the whole main pass. It is outside the automatic resolution, so the render scale drops (softer picture) and the spray costs the same. The low scale then trips `hcTune` (finding 9).
- **Change A (safe):** in `hcsDraw`'s loop, write instances through a separate counter and keep one only if its final alpha is at least 0.02: `q=n*12` in place of `q=i*12`; after `B[q+11]*=k;` add `if(B[q+11]>=.02)n++;`; then `setInst(S.mesh,B.subarray(0,n*12))`, and return early when `n` is 0.
- **Change B (larger):** draw dust and spray into their own RGBA16F target at the 3D render size (`iw` x `ih`, cleared to 0, same blend, `uOutRes=[iw,ih]`), then lay it over `mbT` with one full-screen blended triangle. Use it only when the summed sprite area is above about 2 screens; otherwise draw directly as now.
- **Gain A: MEASURED (software)**, three runs at the Mirror: 517-519 sprites alive, 176-179 kept. Spray pass 875→602, 832→670, 967→642 ms (-20% to -34%); whole frame -11% to -22%. Threshold 0.01 gives -11% of the pass; 0.05 gives -42% and keeps 89 sprites, but that would show.
- **Gain B: COUNTED** -54% of spray fragments at 68% scale, and the spray then shrinks with the automatic resolution. **ESTIMATED** on the phone: A+B turn the worst moments (Mirror, creek crossings, dune roosts) from spray-bound back to normal. High confidence in direction.
- **Looks:** A: none to barely. Each dropped sprite was at most 2% opaque. I could not prove the frames identical: frame-to-frame drift in my comparison (about 2/255) was as large as the difference. B: barely (spray slightly softer when heavy).
- **Risk:** A low; B medium. **Effort:** A about 5 lines; B about 60 lines.

### 3. The truck: 218,183 triangles in the picture and 211,684 again in the near shadow, every frame

- **Where:** `drawWorldCar` 18345 → `drawS2World` 23288 with the `hcLow` model (`HC_LOWD`, from `b10_low.py`); shadow via `CARHOOK.shadow` 18394-18400, `one(GAME.car,k>=1)`. Back-face culling is off for the car (18401).
- **Now:** 198,042 vertices, 10.3 MB. Drawn in full in the main pass and in the near shadow cascade. The middle and far cascades already use a coarse copy.
- **Why it costs:** 430k of the 540-710k triangles in every frame. In the chase view the truck covers about 125x140 px of the 1089x490 render: 12 or more triangles per pixel. A tile-based chip shades every vertex, sorts every triangle into tiles, and shades each sub-pixel triangle as a 2x2 block. The near shadow map's texel is 4.3 cm.
- **Change (a), shadow only:** make a shadow copy of the same model at about 25-40k triangles (within 1 cm) in the same offline thinning step that made `crawler.low` / `stock.low`; store it as extra pieces; draw those in `drawS2World` when `depth` is true. Don't reuse `truckFar` or the play model for the near cascade: their outline differs from this body and the truck shadows itself.
- **Change (b), picture:** in driving cameras at more than about 5 m (not photo mode, film cameras, Wheel cam, Cockpit, Hood, the bay), draw a 60-80k version within 3-5 mm; a pixel on the truck is about 1.5 cm there. The file already carries 50k baked play models (`LR_TRUCK` 49,654 and `ML_SUVB` 51,044 triangles, line 1067 on) with their textures in memory, if the owner prefers to compare those.
- **Gain: COUNTED** (a) -170k to -185k triangles a frame (-25% to -30%); (a)+(b) about -320k (-50%). **MEASURED (software)** with a 37k stand-in in both passes: main pass -8% (grass) to -22% (dune), whole frame -7% to -9%. The shadow change alone does not register in software, which has no tiler. **ESTIMATED** on the Mali: 1-2.5 ms a frame; direction certain, size uncertain.
- **Looks:** (a) none; (b) barely, and needs the owner's eye on the phone.
- **Risk:** low / medium. **Effort:** medium (one offline step, about 20 lines).

### 4. Soil blocks are built on the main thread, 4,096 terrain evaluations at a time

- **Where:** `mlBlock` 24529-24532, reached through `mlBase` 24540 / `mlBC` from `mlUpload`, `groundInto`, the plants.
- **Now:** the first query that touches a 41 m block runs `WG.mlZone` 64x64 times before returning. One block takes 8-18 ms on the test machine (worst single call 17.9 ms). JS frames with one new block: 10-25 ms; with two: 27-34 ms. Blocks are never dropped (finding 11).
- **Why it costs:** each is a dropped frame at 45 fps. After finding 1 about 5 remain per 270 frames at 70 mph. It is also the main source of garbage: `mlZone`, `fbm`, `vn`, `mlNear` return boxed numbers, 0.24 to 2.5 MB a frame while new ground is made.
- **Change:** build blocks ahead in a worker. The world worker (14440-14448) and the soil prep workers (24600-24607) are already made from `WORLDGEN.toString()` with the same seed, so `G.mlZone` exists there. Add a message `{k:'b',bi,bj,x0,z0,BC,n}` that runs the same loop as `mlBlock` and returns `{h,wl,td}` as transferred `Float32Array`s. On the main thread, once a frame in `mlWindow` 25766: for the 5x5 blocks around the truck plus two ahead along its velocity, request any that are neither in `MLS.blocks` nor in flight (one or two at a time); on reply `if(!MLS.blocks.has(key))MLS.blocks.set(key,B)`. Leave `mlBlock` as the fallback. Without a worker: build the nearest missing block 8 rows a frame.
- **Gain: MEASURED** size of each hitch (10-34 ms JS); **ESTIMATED** about one a second at speed after finding 1, removed.
- **Looks:** none (same generator, same numbers). **Risk:** low-medium. **Effort:** about 40 lines.

### 5. The half-drawn picture is copied mid-pass whenever water is within 47 m, seen or not

- **Where:** `hcBindWater` 25015-25024 (`gl.copyTexSubImage2D` into `R.litT`), called from `hcWaterDraw` 25833 inside the main pass; `H.near` set at 24941.
- **Now: COUNTED** one copy every frame in the grass field (no water in view), at the Mirror, in the creek and in the mud; none on the dunes or salt.
- **Why it costs:** a tile-based chip must end the main pass to make the copy: write out three colour targets and depth (24 bytes x 533,610 px = 12.8 MB), copy 4.3 MB, then start a second pass that reads the 12.8 MB back before the water, far land and sky. About 30 MB of extra memory traffic a frame, and hidden-surface removal is lost across the split.
- **Change (safe):** in `hcUpdateFlowField` 24929, keep the bounding box of the cells that set `H.near` (min/max x and z, water level for y). Pass `drawWorld`'s frustum `F` (15375) through `hcWaterDraw` to `hcBindWater` and use `cap=H.near&&boxVisible(F,H.mn,H.mx)&&…`. When not captured it binds `ML_BLANK`, as it already does for far water.
- **Change (larger):** take the view through the water from last frame's picture (`R.pyr` or the TAA history) reprojected with `uPrevVP`, as the reflections do. That removes the split everywhere.
- **Gain: ESTIMATED** 1-2 ms a frame on the Mali whenever it triggers; the safe version saves it on frames where the near water is off screen. Medium confidence: the effect is well known, the size cannot be measured here.
- **Looks:** safe version none; larger version barely (one frame late, softer). **Risk:** low / medium. **Effort:** about 10 lines / about 40.

### 6. Full-screen passes never say their target is being replaced

- **Where:** `G.bind` 1730; binds at 3940 (SSR), 3952 (fog), 3958 (composite), 3965 (TAA), 3974 (half-size copy), 4008 (bloom down), 4023 (exposure).
- **Now: COUNTED** 3.08 clears a frame (shadows, probe, main only), no `invalidateFramebuffer` anywhere, 22 framebuffer switches.
- **Why it costs:** without a clear or invalidate a tile-based chip reads the old contents back before drawing. Wasted reads: SSR 1.1 MB, fog 0.3, composite 4.3, the TAA pair 18.5, half-size 2.3, bloom 3.1: about 29.5 MB a frame.
- **Change:** add `G.bindFresh=R=>{G.bind(R);gl.invalidateFramebuffer(gl.FRAMEBUFFER,R.bufs);}` (targets already carry `bufs`) and use it for `ssrFB`, `fogFB`, `litFB`, `histFB[ho]`, `pyrFB`, each `bl[i].fb` in the down loop, and `expoFB`. Not for the bloom-up passes (additive), the spray pass, or passes that clear. Each listed pass writes every pixel; the TAA writes both outputs on every path (3193, 3204, 3208).
- **Gain: ESTIMATED** 0.5-1.5 ms a frame, medium confidence. **Looks:** none. **Risk:** very low. **Effort:** about 10 lines.

### 7. The soil's textures: whole 64x64 squares re-sent for a tyre print

- **Where:** `mlUpload` 25778-25796; `mlDirtyT` 24571; `mlFillTick` 24919; `mlHalf` 24519.
- **Now: MEASURED** 5.8-8.7 squares a frame on soil (bursts to 24). Each converts 4,096 cells and sends two 32 KB textures: 350-640 KB and 1.4-2.9 ms of JS a frame, inside a 4 ms time box (`mlUploadCap`). Most are squares already on the card that a tyre just touched, or with a rut filling (re-queued every frame for 2.8 s).
- **Change:** (1) keep a dirty rectangle per square: `mlDirtyT(t,i0,j0,i1,j1)` grows it from the callers (stamp footprint, settle, fill, landed clods), with one cell of margin; `mlUpload` converts and sends only that rectangle. A square entering the window is sent whole. (2) Where `Float16Array` exists, write through it in place of `mlHalf()`. (3) With finding 4, let the worker return a new square's base heights (`bc`, 25789).
- **Gain: ESTIMATED from counts** -60% to -75% of `mlUpload` (about 1-2 ms a frame on the test machine); texture upload from about 500 KB to 100-150 KB a frame. Medium-high confidence.
- **Looks:** none if no cell is missed. **Risk:** medium (berms outside the footprint, square edges). **Effort:** about 50 lines.

### 8. The full-size finishing passes are a fixed cost the automatic resolution cannot touch

- **Where:** `TAA_FS` 3163-3205; `FINAL_FS` 3264; bloom 3235-3251; targets made at 3554-3565 and 3590; `QUALITY.mobile` 3373.
- **Now: COUNTED** TAA reads 24 texels per output pixel at 1601x721 (27.7 million reads) and writes two RGBA16F targets (18.5 MB); final 8 reads per pixel; bloom about 8.5 million reads; half-size copy 1.2 million. **MEASURED (software)** these four are about 300 ms of a 470-490 ms frame on dune and salt (62-65%), the same at any render scale.
- **Changes:**
  - (a) TAA: take the nearest depth from 5 of the 9 neighbours (centre and corners). Line 3188 becomes `if(((i+j)&1)==0){float z=texelFetch(uDepth,q,0).r;if(z<nd){nd=z;best=q;}}`.
  - (b) Make the bloom chain, the half-size pyramid and the SSR target `r11g11b10f` (format already at 1660) at 3559, 3564, 3590, when `EXT_color_buffer_float` is present.
  - (c) Optional, costs sharpness: `dpr` 1.75→1.5 with `maxScale` .68→.79, so the 3D render stays 1089 px wide.
- **Gain:** (a) **MEASURED (software)** TAA pass 158-171→111-117 ms (-30%). (b) **COUNTED** about 10 MB less traffic a frame. (c) **COUNTED** -26.5% of the pixels in TAA, spray, bloom and final. **ESTIMATED** on the phone: (a) 0.3-0.8 ms, (b) 0.2-0.5 ms, (c) 1-2 ms.
- **Looks:** (a) barely (thin edges may pick a slightly different motion vector); (b) none expected; (c) visible, a little softer.
- **Risk:** low. **Effort:** small.

### 9. The automatic tuning reacts to the wrong things

- **Where:** fence timer 1789-1823, started at 3810 and ended at 4098; `DRS.update` 4143-4193; `drsStep` 16698; `gpuShare` 16696; `hcTune` 16655; `fpsDivisor` 18461.
- **Now:**
  - (a) On Android the "GPU time" is the wait for a fence from the start of `R.render`, so it includes that function's JavaScript: the `prepare` hooks at 3904 (`rcLifePrepare`, `mlVergePrepare`) and all draw submission. A CPU hitch there reads as GPU load. The scale drops at once (4161) and climbs back one 5% step per 1.5 s.
  - (b) `hcTune` cuts the woods when the scale has been under 80% of its top for 4 s: tree and undergrowth distance, shadow distance. Three steps, never back up in that session. Spray (finding 2) and CPU hitches (1, 4) cause exactly that, and the woods have nothing to do with either.
  - (c) The 45 fps beat is chosen only at 85 Hz and above. At 60 Hz the target is 60 fps with an 11.7 ms GPU budget instead of 15.5 ms. The Pixel 7a ships with Smooth Display off (60 Hz), as far as I know.
- **Change:** (a) run the `prepare` hooks before `this.timer.begin()`. (b) In `hcTune`, don't count time while `HCS.n>150`; keep the starting values and step back up after about 30 s at top scale. (c) Tell the owner to turn Smooth Display on; or, at 60 Hz on touch, fall back to every second refresh when the scale sits at its floor for several seconds.
- **Gain: ESTIMATED** a higher, steadier render scale and woods that keep their detail. Not measurable here.
- **Looks:** better. **Risk:** low. **Effort:** small.

### 10. The 790,000-triangle Studio model is built and loaded on the phone, and the bay draws 2 million triangles a frame

- **Where:** `s2For(APP.bi)` at boot 27214 and in `dybStart` 23046, with no check of the graphics level; `rcS2Drive` 23068 is false on `mobile`; showroom draw 21871.
- **Now: MEASURED** on the `mobile` level a worker builds the 790,531-triangle model. It lands 3 s after START here (11.7 s after page load) as four buffers of 26.6 + 19.9 + 19.9 + 6.7 = 73 MB. Driving never draws it. With the menu open on the garage tab over a drive: **1,990,883 triangles a frame**, 68 draws, three times the driving view, at the full frame rate.
- **Change:** on `mobile`, don't call `s2For` at boot. Show the 218k `hcLow` model at the title and in the bay while the hood is shut (same outside to 2 mm). Build the Studio model only when a bay view needs the inside, and free it on leaving to drive. In the bay redraw shadows only when something moves, and run it at every second or third refresh.
- **Gain: MEASURED** -73 MB of graphics memory; **COUNTED** bay triangles from about 2.0 million toward 0.5 million; **ESTIMATED** a cooler phone at the title and in menus.
- **Looks:** none while driving; the bay needs one look. **Risk:** medium (does `drawS2Car` accept the `hcLow` pieces?). **Effort:** medium.

### 11. Memory grows about 15 MB per kilometre of fresh soil and is never given back

- **Where:** `mlTile` 24567-24569 (56 KB a square, freed only by the rake); `MLS.blocks` 24529 (49 KB each, never freed).
- **Now: MEASURED** typed-array memory 56→106 MB over the first 3.3 km on soil (712 squares, 244 blocks). Half an hour on fresh ground at 30 mph adds about 360 MB.
- **Change:** when `MLS.ntile` passes about 3,000 (168 MB), drop the oldest squares more than 400 m from the truck. Cap `MLS.blocks` at about 400, least recently used first; they rebuild.
- **Gain:** bounded memory; protects against the tab being killed on a long session.
- **Looks:** ruts made several kilometres of driving ago are gone if you return. The owner should pick the cap. **Risk:** low. **Effort:** about 25 lines.

---

## Bugs found on the way

1. **Old town code still runs** (finding 1): `rcHard` 12921 and `rcTd` 12875 are stubbed, but `rcLifePlot`'s pavement scan was left live.
2. **The renderer is resized every frame at the top render scale.** `DRS.update` rounds to steps of 0.05 (4185), so a ceiling of 0.68 becomes 0.70. `Renderer.resize` clamps back to 0.68 (3548). `drsStep` 16700 sees 0.70 ≠ 0.68 every frame and calls `R.resize`, which rebuilds `passObjects()` 3599 each time. MEASURED: 25 calls in 25 frames; the game reports scale 0.7 while drawing at 0.68. Fix: `s=Math.min(this.max,…)` after the rounding, or compare against `Math.min(sc,R.Q.maxScale)`. Cost is small (garbage only).
3. **`hcTune` never steps back** (finding 9b).
4. **The Studio model is built on phones** that never draw it while driving (finding 10).
5. **`mlUpload`'s 4 ms time box is overrun** when a block is built inside it (worst single call 16-17 ms).
6. **Soil squares and blocks are never freed** (finding 11).
7. **The water's screen copy fires with no water in view** (finding 5).

## Checked and found fine

- **Longer reflections (12→26 steps) and the sky in still water:** at the Mirror the SSR pass is 18 ms of about 1,900 (software); 13 ms at 12 steps, 8 ms at none; `hcSky` 2 ms. Few pixels reflect, at half size.
- **Sand ridges, blowing sand, salt crust:** removing `hcRidge` or the blowing sand changed the main pass by less than run-to-run noise (dune 160 vs 164 / 161 ms; salt 124 vs 139).
- **Wind in the grass:** two sines per vertex on at most 43k triangles.
- **Lens flare:** one extra texture read and a few exponentials in a pass that already does eight reads per pixel.
- **Two sub-steps per wheel:** the whole physics step is about 0.4 ms a frame.
- **Shadows apart from the truck:** middle and far cascades every 2nd and 4th frame; the ground casts nothing; trees and props 100-800 triangles a cascade.
- **Reflection probe and fog:** 64 px, one face per three frames; fog at quarter size, 6 steps.
- **State and uniform traffic:** about 300 uniform calls, 22 program switches, 75-137 draw calls a frame; uniforms and texture binds are cached.
- **Draw order:** trees, props and roads before ground, near first; plant shaders discard before the costly work. Moving the verge plants ahead of the ground gained 3% of the main pass in software: not worth doing.
- **Tree and grass lists:** remade only on an 8 m step or when the visible chunks change, 0.2-0.3 ms a frame. Verge plants 0.2-0.4 ms.
- **World chunks:** made in a worker; 5 MB on the card.
- **HUD:** 0.14-0.27 ms a frame; only changed rows uploaded.
- **Hidden tab:** the frame loop stops; audio is suspended on `visibilitychange`.
- **Start-up:** title in 6.4 s here; largest single items are the ground photos' upload (0.65 s) and the soil layer's prep. Nothing dominant that is cheap to remove.
- **Texture memory:** 184 MB while driving: six 1024x1536 play-model atlases 48, two soil textures 36, three full-size HDR targets 26, ground photos 19, a 2560x1280 image 12.5, shadow maps 12. Large but within reach of an 8 GB phone. Buffers 127 MB, of which 73 MB is finding 10.

## Could not be determined without the phone

- **Every GPU millisecond figure.** The game's own readout (Settings → Numbers on screen → Readout) shows `GPU … ms (FENCE)` and the render size; the Dev pass switches ("Dust and spray", "Sun shadows") give shares by subtraction. One run through the Mirror with dust and spray off would confirm finding 2 in a minute.
- **Whether the Mali loses early depth rejection** because the single land shader contains `discard`. If so, a discard-free build for far land and ground outside the patch would be a large win; it costs another long shader compile.
- **Whether hash noise or a small noise texture is cheaper** in the spray shader on this chip. The texture version was slower in software (1,581 vs 835 ms), which proves nothing about the phone.
- **`mediump` versus `highp`** in the TAA, final and spray shaders on this chip.
- **Whether `r11g11b10f` could also carry the TAA history** without banding in dusk skies. Saves about 11 MB a frame more; needs eyes.
- **The fence timer's resolution.** Its self-re-arming `setTimeout(tick,1)` (1804) may be clamped to 4 ms by the browser, which would bias the reading up and the render scale down.
- **Shader compile time at start, and heat over 20-30 minutes** (when throttling starts, and how the scale and `hcTune` respond).
- **Which refresh rate the owner's phone is set to.** The readout prints the beat and the screen's Hz.
- **The stall when the 73 MB Studio model is uploaded mid-drive.** Software rendering hides it.
- **Whether the six play-model atlases (48 MB) are needed on the phone** beyond the parked second SUV.

## Files

- This report: `review/REPORT.md`
- Test page with a debug hook (a copy; the originals are untouched): `review/prof.html`
- Harness: `review/h.py`, `review/srv.sh`
- Scripts, raw outputs and working notes: `review/t/` (`e1.py`-`e11.py`, `q1.py`-`q4.py`, `*.js`, `*.txt`, `*.json`, `NOTES.md`)
