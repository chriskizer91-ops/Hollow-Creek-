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
4. **Look**: `node make.js <name> out/<name> look`, then open `out/<name>/look.jpg`: the beginning, middle and end of every shot, rough. Change, look again. Always before the next step.
5. **Look closely** at the two or three hardest pictures at full size and with all the sub pictures, before a night's work.
6. **Film**: `node make.js <name> out/<name> film --workers 2`, in the background. It carries on where it was stopped. `--shots a,b` draws only those.
7. **Finish**: `python3 finish.py out/<name> song.mp3 --phone`. Title, sound, `film.mp4` and a small copy. `--part 10:20` for a piece.

Watch the whole film before you send it, also as a row of small pictures (`ffmpeg -vf fps=2,scale=320:-1,tile=8x6`).

## How long it takes

One picture of 1920 x 804 out of 24 sub pictures, with the film's models and the true light, costs about 500 seconds of processor time (measured on a computer that was busy with other things: 502 for 24 sub pictures, 288 for 12). That is two minutes and more on four cores: 10 seconds of film at 24 pictures a second are 240 pictures, eight to ten hours. At 1280 x 576 it is about 250 to 300. Most of it goes into the truck, as you see it and once more in the mirror; then the air, and the small pictures the light is made of. `NO_MODELS=1` for trying out a shot, sub pictures 3 or fewer for a quick look (then the models are drawn five times coarser). More sub pictures: 32 is good for a truck that moves, 64 or more for a close look with a soft background. Say honest times to the owner before you begin.

## What makes a good shot here

- Low and close. The lens at the height of the hub, 24 to 40 mm, 3 to 9 metres away; the mirror needs a low sun and still water before the truck.
- Purple to gold (hours 4.3 to 7) and gold to night (17 to 20) are the look of PAN 2. Noon is turquoise and hard: short.
- Blue mud only glows where the tyres have just been: film from behind or beside, and leave it dark round about.
- One thing happens in a shot. Let the truck come into the picture, or let the water come down after it has gone.
- Begin a shot at least a second into its drive, or there is no wake and no spray yet.
- Nothing jumps on a beat. Let a movement arrive on it; put the sharpness into cuts, light and water.
- At most three hard flashes a second.
- The truck keeps its driver and its weight: no camera that shakes for the sake of it.
