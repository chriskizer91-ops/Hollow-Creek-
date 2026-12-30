# The sound kit: what a drive sounds like, worked out in code

No recordings, no samples. A drive of the film set is played back, everything the truck does is written down, and out of those numbers every sound is made from what physically happens. First film: `films/salt-sound.js` ("Salt and Sound", 20 seconds, no music).

It grew out of the owner's Digital Engine Synth (pressure pulses that really run through real pipes): `K.Pipe` is that synth's waveguide. `bar.js` plays the untouched synth to the same drive, to compare with.

## A sound for a film

```
node make.js <film> out/<film> drive                 # the drive (once; it is kept)
node sound/notes.js <film> out/<film>                # what the truck did, 240 times a second, and where the lens was. Two minutes
node sound/mix.js out/<film>                         # all sounds: sound/mix.wav, engine.wav, water.wav, ground.wav, details.wav (48 kHz, 24 bit). About a minute
python3 sound/check.py out/<film>                    # is it on the picture, is it clean, does a telephone carry it
python3 sound/see.py out/<film>/sound/mix.wav        # a picture of the sound. --from 10 --to 11 looks closely, --phone as a telephone gives it back
python3 finish.py out/<film> out/<film>/sound/mix.wav --phone       # the film with its sound
```

**The same drive never comes out twice.** The one "Salt and Sound" was made from is kept in `films/salt-sound.takes/`: copy it to `out/salt-sound/takes/` before `make.js`, and pictures and sound are those of the first time.

Needs Node, and Python with numpy, scipy, soundfile and matplotlib (`check.py`, `see.py` only).

After a shot's camera has been changed: `notes.js` and `mix.js` again. The sound goes by the lens.

**What a film has to keep to:** one drive, shots that follow it in one go at full speed (no slow motion, no jump back). Several drives would each need their own notes and a cut in the sound; not made yet.

## The files

| File | What it does |
|---|---|
| `ear.js`, `notes.js` | the notes: 39 numbers of the truck and 28 of each wheel for every step (revs, load, gear, wheel speed, slip, spring speed, load on the tyre, depth of the water, what the ground is made of), what the picture's own spray throws, the lens |
| `kit.js` | dice, filters, ringing bodies, pipes, reading the notes, **the ear**: two capsules at the lens. Distance, left and right, the pitch that falls as it goes by, the ground's echo and the cut to another shot all come from the way the sound has to travel, nothing is painted on |
| `engine.js` | cylinders, pipes, silencer, blower, starter, gears, run-down |
| `ground.js` | tyres on dry crust, on wet sand, under water |
| `water.js` | the hit, the sheets, the roar, the drops that fall back, foam, waves after the stop |
| `body.js` | wind, lapping, springs, loose things, brakes, hot metal, drips |
| `mix.js` | the desk: every part at its true level (in pascal), then one hand on one fader for all, so the parts always add up to the mix |
| `probe.js` | a steady tone at the exhaust, to check the ear itself: `mix.js out/<film> --only probe --raw` |

One sound by itself: `node sound/mix.js out/<film> --only water` (into `sound/try-water/`).

## Changing something

- The numbers to turn stand at the head of each module, with a word on each. Levels are true ones: dB at one metre. If something is too quiet, first ask whether it is too quiet out there, or only covered.
- `HAND` in `mix.js` is how much of the real difference between quiet and loud is kept (`ratio` 1: all of it, 100 dB; .5: half). `floor`: what is quieter than this is not lifted any more.
- A new sound is a module that gives `{sources,grains}`; how, is told at the top of `kit.js`. Name it in `MODS` in `mix.js`.
- Everything is seeded: the same notes give the same sound to the last bit. Never `Math.random`.

## Learned the hard way

- The game's gearbox trembles for a tenth of a second at every gear change (the numbers jump up and down from step to step). Read revs with `N.track('rpmOut',{med:.03,sig:.012})`, or it buzzes.
- A truck coming at 12 m/s is heard 3.5 % too high. Whoever measures revs in the finished sound has to take that out first.
- 20 m away a splash is heard one and a half pictures after it is seen. That is true, and is left so; `check.py` takes the way into account.
- Nobody here can hear. What a picture of the sound shows well: when, how high, how long, how even. What it does not show: whether it is beautiful. Ask the owner.
