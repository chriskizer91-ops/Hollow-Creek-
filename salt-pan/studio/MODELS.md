# The film's models

Made for the film set (Ultra), by us, with scripts. `STUDIO.md` says how good they must be; here is what there is.

```
python3 tight.py unpack          # once in a new container, before the set is opened: models/*.spm.xz -> models/*.spm.gz
```

| File in `models/` | What it is | Triangles |
|---|---|---|
| `truck-body` | the whole outside of the truck, glass, bonnet, cabin, steering wheel, driver, loose straps on the rack | 5.1 million |
| `truck-wheel` | tyre, rim, brake disc, the four calipers | 4.5 million |
| `truck-axles` | both axles, links, rods, shafts, springs, dampers, hoses | 3.1 million |
| `truck-frame`, `truck-under` | ladder frame; gearbox, exhaust, tank, wheelhouses, engine block | 3.7 and 5.1 million |
| `palm_tall`, `palm_bow`, `palm_sprout` | one palm each, for those near the lens | 4.2, 3.9, .8 million |
| `palms` | all five palms in a light form, for those behind | 1.7 million |
| `reeds`, `mangrove`, `small`, `flare` | reeds and grass; a mangrove; weed, driftwood, husks, coral, shells, stones; flares, stakes, floats, posts | 2.7, 2.5, 3.8, 2 million |

The pictures beside them (`*.jpg`) are bark, leaves, wood, rope and shells; `*_relief.jpg` is what stands up in them.

## Making one again

The scripts are in `truck-body/`, `truck-chassis/` and `plants/`, each with one command, on what they share (`shop.py`, the game's own truck in `ref/`):

```
pip install bpy numpy pillow
cd truck-body && python3 make.py            # 5 to 12 minutes; truck-chassis 11 to 25, plants 13 to 25
cp out/truck-body.spm.gz ../models/ && cd .. && python3 tight.py pack truck-body
```

The same scripts give the same model every time. `plants/make.py` also makes `palm_over` and `palm_young` for close views; they are not kept here because the set does not use them yet. Never keep a new version in git for a small change: every one stays in the history for good.

## What is known to be weak

- The driver is good through glass, not for a bare face close to the lens. The pose is fixed: the hands follow the wheel only a little.
- The bonnet does not stand a close-up when it is open. Doors and tailgate do not open.
- The four wheels are one and the same: the same chips return. Rubber from a hand's breadth away wants cuts and small stones in its grooves.
- One mangrove, three clumps of tall reed, one set of bark: turn and scale them, and keep two trunks from standing side by side in a close view.
- Cabin parts that hung into the rear wheelhouse are cut out when the set loads them (`src/models.js`).
