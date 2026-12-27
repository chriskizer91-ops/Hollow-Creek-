"""Step 2, part 1. The film's sky pass (lantern-engine, drive/parts/sky.patch.js), trimmed to one picture: a real sky hung round the whole world, that the ground, the
trucks, the mirrors and the far haze all take their colour from; the drawn stars, the moon's face and the sun's disc. Written for exactly version 11's text, so it runs before anything else touches the light."""
import json,os
HERE=os.path.dirname(os.path.abspath(__file__))
def apply(r,S):
    for a,b in json.load(open(HERE+'/src/sky_pairs.json',encoding='utf8')): r(a,b)
