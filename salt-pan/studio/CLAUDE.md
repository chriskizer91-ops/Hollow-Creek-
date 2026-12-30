# The film set of SALT PAN: guide for Claude

The owner (artist name **noiz**) sends a song or an idea; you make the film and send back `film.mp4` and a phone copy. The creative choices are yours unless they make them. Every film is signed **NOIZY STUDIO PRODUCTIONS** (with a Z and a Y). Never commit films, songs or pictures of a film.

This is the game's Ultra level: not for playing. The real truck is really driven over the real island, the drive is written down, and then it is filmed as slowly as it takes, every picture added up out of many. What it is and how good it has to be: `STUDIO.md`. The game itself: `../CLAUDE.md`.

## Start

```
apt-get install -y libegl1 libgles2 libegl-mesa0 libgl1-mesa-dri fonts-inter ffmpeg     # five times faster drawing, and the letters
pip install numpy pillow
python3 tight.py unpack                                                                 # once: the film's models (MODELS.md)
python3 ../build/build.py --studio                                                      # out/set.html; again after every change in build/ or studio/
```
Playwright with Chromium must be there. One worker takes about 6 GB at 1920 wide with the film's own models, 2 to 3 GB without them: on a computer with 16 GB two workers and nothing beside them.

**On a Windows computer with an NVIDIA card** everything that differs stands in `machine.js`; the other programs are the same. `node laptop.js check` says what is missing and which card draws, `node laptop.js test` draws one picture of each shot of `first-light`, times it and lays it beside an older one (from `example/` in the folder above `salt-pan`, or `FILM_EXAMPLE=`). OpenGL or Vulkan has to do the drawing: Direct3D 11 gives a shader 16 textures and the ground needs 28. One worker on a card with 8 GB: a set takes about 4.7 of them. Python is called `python` there, ffmpeg comes with `pip install imageio-ffmpeg`. Tried on a stand-in Windows without a card only, until somebody writes the numbers of a real one here.

What makes the picture, one line each:

- **MODELS** (`src/models.js`, `src/film.glsl`, `steps/t5_models.py`): the film's truck, palms, reeds and what lies on the shore, read out of `models/*.spm.gz`. `SET.film={truck:true,plants:true}` switches them, `NO_MODELS=1` or `open({models:false})` leaves them out from the start (opens faster, for trying out a shot), `MODELS.S.missing` and `MODELS.S.err` must be empty.
- **LIGHT** (`src/light.js`, `src/light.glsl`, `steps/t4_light.py`): the sun as a disc, the light of the whole sky and of the ground with everything that stands in its way, lamps with the truck's shade. On as long as the set is open; `LIGHT.on=false` to compare. It needs sub pictures: 16 at least, and best 16, 32 or 64, then every direction of the sky is asked equally often.
- **GROUND** (`src/ground.js`, `src/ground.glsl`, `steps/t6_ground.py`): the ground and the water near the lens really stand up: tread prints, grains, salt plates, the wave before the tyre, foam. `GROUND.S.on=false` shows the game's own sheet.
- **THROW** (`src/throw.js`, `src/throw.glsl`, `steps/t7_throw.py`): water as real drops, skins and mist, run-off, dust, clods. `SET.film.spray=false` shows the game's own. The numbers to turn are at the head of the file.
- **FINE** (`src/skies.js`, `src/moon.glsl`, `steps/t8_skies.py`, `sky/film/`): the film's skies at 8192 x 2048 and a moon for long lenses. `await FINE.use(false)` hangs the game's own. `python3 sky/make_film_skies.py` makes them again (50 minutes).

## From a song or an idea to a film

1. **Listen**, if there is a song: `python3 lantern.py listen song.mp3` in the `lantern-engine` repository, look at its picture, keep `song.json`. Its `hits`, silences and drops are what the shots hang on.
2. **Write** `films/<name>.js`: drives (`F.take`), then shots (`F.shot`) that follow each other without a gap, then `F.show`. The words are explained at the top of `stage.js`; `films/first-light.js` is the shortest example.
3. **Drive**: `node make.js <name> out/<name> drive --song song.json`. It says for every drive when the truck is in the air, when it hits water and how fast it was. Put those moments on the music: `key:[second of the film, second of the drive]`.
4. **Look**: `node make.js <name> out/<name> look --quick`, then open `out/<name>/look.jpg`: the beginning, middle and end of every shot, small and with the game's own truck and palms. For where the camera stands and what happens. Then the same without `--quick`: larger, with the film's models. Change, look again. Always before the next step.
5. **Look closely** at the two or three hardest pictures at full size and with all the sub pictures, before a night's work.
6. **Film**: `node make.js <name> out/<name> film --workers 2`, in the background (1920 x 804, 24 pictures a second out of 24 sub pictures each, unless `--size --fps --sub` say otherwise). `--shots a,b` draws only those. `node make.js <name> out/<name> strip` makes a sheet of small pictures of what is there so far, `strip.jpg`, without disturbing the work: look at it now and then.
7. **Finish**: `python3 finish.py out/<name> song.mp3 --phone`. Title, sound, `film.mp4` and a small copy. `--part 10:20` for a piece.

Watch the whole film before you send it, also as a row of small pictures (`ffmpeg -vf fps=2,scale=320:-1,tile=8x6`).

**A film without music: the sound of the drive itself.** `sound/` works out everything one would hear standing at the lens (engine, tyres, water, wind, small things) from the numbers of the drive, no recordings: `sound/README.md`. Example: `films/salt-sound.js`.

## What make.js keeps, and what it draws again

- **It carries on where it was stopped**, also in the middle of a shot. A worker that crashes is replaced and its piece goes on; a picture at which three have fallen is left out and named at the end, the same command tries it again.
- **A drive is never driven a second time without need.** The same drive never comes out the same twice, so all its pictures would be another film's. It is kept in `takes/` and driven anew only when its own words in the film file, or the game's driving, have changed (or `drive --again name`). A set that only draws differently keeps it.
- **Pictures drawn by an older set stay.** One line says how many there are; `--redo` draws them again (with `--shots`, only those of these shots). Two sets in one shot can show as a jump: redo the whole shot.
- When the words of a shot or its drive change, its old pictures go to `old/` and it is drawn anew. Pictures are written whole or not at all.
- **Where two parts meet nobody sees it.** How bright a shot is, is worked out once and written down (`takes/<shot>.light.json`), and every worker reads the same curve: nothing pumps. `bright:1.2` in a shot makes it a fifth brighter, `eye:number` holds it. How it is done, and what a new thing in the world has to keep to: `STUDIO.md`, "One drive, several workers".
- Before a worker can draw, its set opens (three to four minutes with the models) and it goes to its place (a drive is driven once more, then half a minute). So long shots of the same drive are cheaper than many drives.

## How long it takes

Measured on four cores without a graphics card, 1920 x 804, 16 sub pictures, the film's models and the true light, one worker: a wide shot with the truck small 35 to 45 seconds a picture; the truck driving off, with much spray against the sun, 67; from the side, filling the picture, 94; a wheel very near 108; blue mud under the lens 120 to 130. 24 sub pictures cost half as much again. Two workers get through nearly twice as much, if 16 GB are there for them alone. What runs past the lens asks the whole sky in every sub picture (`uFLk`), and with two workers on one computer each is slower: then the truck filling the picture took 135 seconds, the wheel very near 156, the blue mud 160 to 190, the drive off 170 while it passes and 80 when it is small. The 16 seconds of `first-light` are 384 pictures, seven to eight hours with two workers. When a run was stopped, count the pictures before you finish: the same command without `--shots` and `--redo` draws only what is missing. Most of it goes into the truck, as you see it and once more in the mirror; then the air, and the small pictures the light is made of. `NO_MODELS=1` for trying out a shot, sub pictures 3 or fewer for a quick look (then the models are drawn five times coarser). 16 sub pictures are enough for a truck that moves, 32 for a close one that stands, 64 or more for a close look with a soft background. Say honest times to the owner before you begin.

## What makes a good shot here

- Low and close. The lens at the height of the hub, 24 to 40 mm, 3 to 9 metres away; the mirror needs a low sun and still water before the truck.
- Purple to gold (hours 4.3 to 7) and gold to night (17 to 20) are the look of PAN 2. Noon is turquoise and hard: short.
- Blue mud only glows where the tyres have just been: film from behind or beside, and leave it dark round about.
- One thing happens in a shot. Let the truck come into the picture, or let the water come down after it has gone.
- Begin a shot at least a second into its drive, or there is no wake and no spray yet.
- Nothing jumps on a beat. Let a movement arrive on it; put the sharpness into cuts, light and water.
- At most three hard flashes a second.
- Spray hides what throws it. With the sun behind it, or close to the lens, set the air thinner: `each:()=>{THROW.mist=.2;THROW.veil=.3;}`. These two numbers stay as they are until something else is written into them, so every shot of a film writes them, also the ones that want 1.
- A wheel near the lens wants a short shutter (.35) and not too soft a lens (`soft` 2 to 3), or nothing in the picture is sharp.
- Straight into the sun: `bright` .8, and the truck's way lined up with the sun, so that it stands dark before it.
- The truck keeps its driver and its weight: no camera that shakes for the sake of it.
