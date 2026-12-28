# The film set of SALT PAN: guide for Claude

The owner (artist name **noiz**) sends a song or an idea; you make the film and send back `film.mp4` and a phone copy. The creative choices are yours unless they make them. Every film is signed **NOIZY STUDIO PRODUCTIONS** (with a Z and a Y). Never commit films, songs or pictures of a film.

This is the game's Ultra level: not for playing. The real truck is really driven over the real island, the drive is written down, and then it is filmed as slowly as it takes, every picture added up out of many. What it is and how good it has to be: `STUDIO.md`. The game itself: `../CLAUDE.md`.

## Start

```
apt-get install -y libegl1 libgles2 libegl-mesa0 libgl1-mesa-dri fonts-inter ffmpeg     # five times faster drawing, and the letters
pip install numpy pillow
python3 ../build/build.py --studio                                                      # out/set.html; again after every change in build/ or studio/
```
Playwright with Chromium must be there. One worker takes 1.5 to 3 GB at 1920 wide, about twice that at 3840.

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

One picture of 1920 x 804 out of 24 sub pictures costs about 165 seconds of processor time, 40 seconds on a quiet computer with four cores. 10 seconds of film are 300 pictures, about three and a half hours. More sub pictures: 32 is good for a truck that moves, 64 or more for a close look with a soft background. Say honest times to the owner before you begin.

## What makes a good shot here

- Low and close. The lens at the height of the hub, 24 to 40 mm, 3 to 9 metres away; the mirror needs a low sun and still water before the truck.
- Purple to gold (hours 4.3 to 7) and gold to night (17 to 20) are the look of PAN 2. Noon is turquoise and hard: short.
- Blue mud only glows where the tyres have just been: film from behind or beside, and leave it dark round about.
- One thing happens in a shot. Let the truck come into the picture, or let the water come down after it has gone.
- Begin a shot at least a second into its drive, or there is no wake and no spray yet.
- Nothing jumps on a beat. Let a movement arrive on it; put the sharpness into cuts, light and water.
- At most three hard flashes a second.
- The truck keeps its driver and its weight: no camera that shakes for the sake of it.
