# SALT PAN, Ultra: the film set

The owner (artist name noiz; films are signed NOIZY STUDIO PRODUCTIONS) wrote on 27 December 2026:

> "Knowing that as it currently stands, the ultra setting will be for Claude sessions to use So it doesn't need to fit within the parameters of my laptop. It just needs to exist so that when rendered slowly to make a film, it's as high of quality as possible that requires making new 3D models of things. That's what I'm asking for"

So Ultra is not a graphics level a player picks. It is a film set that a Claude session opens on a computer without a graphics card, drives, and films slowly: minutes for one picture are fine. It lives in `salt-pan/studio/` and loads its own models over the same world and the same driving. The playable file stays as light as it is.

How a picture is made: the game's own world and light, drawn many times (32 to 256) with the sun moved inside its disc, the sky's light coming from another direction each time, the lens and the moment moved a little, and all of it added up as light. That gives true soft shadows, sky light, depth of field and motion blur. So the models must hold up to that: a true shape, true edges, true thickness. Nothing may be painted on that would be a thing in reality.

## The bar

A close-up at 4K, half a metre away, low sun raking over it, must look like a photograph of the real thing. Test every part like that. What gives models away, and must not be found here:
- edges without a radius (every real edge has one: sheet metal 1 to 3 mm, castings 2 to 6, rubber 1 to 2); shading that kinks or ripples; visible corners on round things (a circle that can fill the picture needs 128 sides or a curve finer than .2 mm)
- things that touch without a joint: no gap, seal, weld, bolt, bracket. Things that float or pass through each other
- everything equally clean, equally spaced, equally straight. Real things repeat with small differences
- big smooth surfaces without a reason, and detail strewn about without a reason. Every bolt holds something
- glass without thickness, lamps without a reflector, a bulb and a lens with a pattern; a cabin that is empty

Triangles are cheap here: 1 to 4 million for a whole truck body, .5 to 1.5 million for a wheel, 1 to 2 million for a palm are fine. Do not waste them on flat faces. File size: at most 45 MB for each .spm.gz.

## The truck

"Rock & Mud", a lifted off-road wagon of the nineties, cream paint, black lower body, roof rack with cases, snorkel, steel bumpers, winch, sliders, 37 inch mud tyres on beadlock wheels. It is the hero of all the films, so it must stay the same truck: outline, proportions, lines, windows, lamps, place of every accessory as in the reference (`ref()` in shop.py), within a centimetre at the outline. Better means: how it is made, not what it is. No real maker's name, badge or grille mark: the badge is NOIZY's own (a plain small mountain mark as in the reference is fine); the number plate says NOIZY.

Frames: body parts in the body frame (x forward, y up, z right, the ground the truck stands on at rest at y=0). Wheel centres at rest x 1.53 and -1.36, z ±.87, y about .457; radius .47, width .318 (rim 17 inch). Wheel parts about their own centre: the axle along z, the outside of the wheel at +z (the brake reaches from z -.09 to -.005); the set turns the same model round for the other side. Suspension travel: the wheel centre moves from .33 m below its highest place; look at spec in the reference's `info`.

Division (one maker each):
- **truck-body**: parts `body` (shell, doors with gaps and seals, sills, arches with lips and flares, bumpers, winch with rope and hook, grille, mirrors, wipers, handles, hinges, snorkel, roof rack with its load and straps, lamps with housings, reflectors, bulbs, aerial, mud flaps, sliders, badge, plates), `glass` (all panes, 4 mm thick, tinted at the back, with black edges and seals; lamp lenses are `lens` material in `body`), `hood`, `cabin` (floor, seats with seams and headrests, dash with instruments that light up, door cards, pillars, roof lining, belts, pedals, levers, cargo behind the seats), `steer` (the steering wheel about its own centre, axis +z of its own frame; info: centre and tilt), `driver` (a person, seated, hands where the wheel is held, calm, plain clothes, cap; no likeness of a real person), `ropes` or other loose things if they should swing (info: where they hang).
- **truck-chassis**: parts `tyre`, `rim`, `disc` (turn with the wheel), `caliper` (steers, does not turn), `axleF`, `axleR` (solid axles with differential housing; frame: middle of the axle, z across), `frame` (ladder frame, cross members, tank, exhaust with silencer to the tip at -2.30,.662,.55, transfer case, skid plates, brake and fuel lines, body mounts, inner wheel arches, floor pan from below: all that is fixed to the body and lies under it), `springF`, `springR` (one coil, from y=0 at the top to y=-1 at the bottom of its own frame, drawn at any length), `shockUp`, `shockLow` (upper and lower half, each about its own eye), `link*` (control arms, track bars, steering rods, each from its first eye at the origin along +x to its second at x=1, thickness not scaled: give the true length in info and keep the ends apart from the middle if you want them unstretched), `shaftF`, `shaftR` (drive shafts with joints). info gives for every one of them where both ends sit, on the body and on the axle.
- **plants**: see the job.

## Handing over

Each maker works only in its own folder `studio/<name>/`: the scripts that make the model (kept in the repository, so they must run from start to end by one command, `python3 make.py`, in under about 15 minutes and give the same result every time), `out/<name>.spm.gz` made by `pack()`, and pictures `out/*.jpg` made by `view()`. Seeds fixed, no downloads, nothing copied from anywhere: everything is made by us.

The set's shader makes the finish (paint, glass, rubber, mud, salt, water, blue light): the model gives shape, materials by their film names, uv in metres where a direction matters (brushed metal, cloth, leaves, tyre walls), and `info`.

## One drive, several workers

`await f.saveTake('x.take')` writes the drive to a file (2 to 8 MB), `await f.loadTake('x.take')` in another process drives it again and stops with an error if a single step is off. The inputs alone are not enough: two pages with the same inputs are metres apart after a few seconds. So never repeat a drive by its hands, use the file. `make.js` does all of this.

**Where parts meet.** A picture must not know by which way the worker came to it. What a picture could take from the ones before, and what stands in its place:

| What | How it is now |
|---|---|
| the eye | it does not go along from picture to picture any more. `F.light(shot)` looks twice a second along the shot, the curve is smoothed and written down (`takes/<shot>.light.json`), and every worker reads the same curve (`SET.curve`). It knows what comes, so it neither lags nor pumps |
| dice of the lens | go by the moment the picture is made for, not by the clock as the picture before had left it |
| the camera that follows softly | goes once for every picture, drawn or not (`SET.skip`), at the moment the shutter opens, after two seconds of run-up |
| which way everything went since the picture before, how far off the lens looked | the picture before is drawn in part, its first and its last sub picture (`SET.warm`) |
| what stands about in the land (it comes from another thread, a few pieces with every picture) | `SET.land` waits until all of it is there, before the first picture of a piece |
| how wet it is under the truck (its lamps behind go by it) | the last half second of the way, not a value that moves on with every picture |
| spray, tracks, wake, soil | go by the steps of the take; reeds, torches and the light on the truck from below too |

`F.begin(shot,n)` does it in this order: jump to two seconds before the shot, let the camera run, count the pictures up to n - 2, warm n - 1. A camera of your own may keep things from picture to picture, but only out of T, dt and the truck it is given.

Measured (480 x 200 out of 4, all models). In the same page, picture 30 begun at 30, at 29 or at 28: 300 to 600 of 96,000 dots differ, by 1 of 255 (light that goes from one picture into the next in the mirrors of the water and the paint). The first picture of a fresh page against the same picture of another process: 413 dots, by 1. What is left: **on water that lies flat and far before the lens** two pages differ in single specks, 1,300 dots, 340 of them by more than 1, the most by 13. One page is always the same with itself; the numbers and all textures that can be read back were equal in both; the points of the meshes and the depth pictures were not compared, and the reason is not found. From one picture to the next 75,000 dots change by more than 1 there: it cannot be seen as a joint.

- begin a shot a second into the drive, so that the wake and the spray are there already
- something new in the world that glides or remembers (a lamp that warms up, a ripple that dies away): put it into the steps of the take (`go` in `src/takes.js`), or work it out from the time

## A long run

What a set holds after many pictures, measured: 60 pictures in one set at 480 x 200 out of 4, two shots of one drive, with all the models. Textures 63, buffers 25, framebuffers 58, programs 42, vertex arrays 10: the same after the first picture and after the sixtieth. The graphics process stayed between 5.1 and 5.3 GB, the numbers of the page (JavaScript) between 286 and 304 MB, a picture took 38 s in the first half and 32 in the second (the computer was busy with other things). The page itself went from 660 to 770 MB in the second half; another set that had driven two drives, read three out of files and drawn some thirty pictures lay between 820 and 940 and did not climb when 600 pictures were saved out of it.

`--fresh 200` closes the set after so many pictures and opens a new one (it costs three to four minutes and the way to its place, and nobody sees the joint). It is off by default. `make.js` writes the gigabytes of a worker into its line once a minute: if that number climbs from hour to hour, stop it, and carry on with `--fresh`.

## The light and the models together

Every sub picture is a whole picture with another point of the sun's disc, other directions of the sky, another corner of a dot, another place on the lens, another moment. `R.sub.i` of `R.sub.n` says which one. What to keep to when something is added:

- **LIGHT has a door for everything that stands in the way**: a hook in `R.extra` with `shadow(R,P,VP,kind,k)` (the sun's and the lamps' maps, with the light on also the close one round the truck, 1.5 mm to a dot) and `sky(R,VP,what,near)` (the 96 small depth pictures a picture is made with once, 12 mm to a dot, and 96 finer ones when the lens is close). What is not in them gives no shade.
- In a shader made with `rutShaders()` ask `flAmb(P,N)` for the light of sky and ground, `sunShadow()` for the sun, `dynLights()` for lamps (shaded by the truck: `flLamp`), `flMirror()` for what a shiny place sees. The light of the sky may be below zero in one sub picture; only the sum of all counts, so nobody may cut it off on the way.
- Dice: `flDice()` gives four numbers for a dot that go evenly through 0 to 1 over the sub pictures. `ign(px,uFrame+k)` with other k does not give as many different ones as it looks: only three are independent of each other.
- What does not change within a picture is made with its first sub picture only (`if(!R.sub||!R.sub.i)`): the box of mirrors, the small depth pictures, the ground from above, the small ripples, which pieces of the models are seen at all.
- Mud, dust and drops on what turns with a wheel are looked up at the place on the piece (`vM` in `film.glsl`), on everything else at the place on the truck. Otherwise the pattern stands still while the wheel turns.
- A dot is taken as it is hit by the middle of the sub picture's own dot. A glint that is met by one of 24 and missed by the others makes sparks: rough where the shape is finer than a dot (`gTurn`), no whole mirror at the rim of a rough coat, no sky for a line that runs into the next lug (`outOf`).
- Everything goes by the take and its time. No counter, no `Date`, no `Math.random`: the same moment drawn again, or in another process, has to be the same picture.
- Another graphics card than the software here: `steps/t9_card.py` (whole floats out of every picture, `pow` below zero) and `machine.js` (which browser, which way of drawing). Between two ways of drawing the same moment lies 0.1 to 0.7 of 255, on edges and in the glitter. `laptop.js test` measures it.
- What there is in models, and how one is made again: `MODELS.md`. In a new container they are unpacked first (`python3 tight.py unpack`).
