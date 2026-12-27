"""Step 9, part 3. Reeds at two shores (src/reeds.js): the west shore of the lagoon and the rim of the Black Bog. Only for the eye, drawn with the palms."""
import os
HERE=os.path.dirname(os.path.abspath(__file__))
src=lambda n:open(HERE+'/src/'+n,encoding='utf8').read().rstrip('\n')
def apply(r,S):
    # right after the palms, whose drawing they join (picture, mirror and programs)
    r("const LAND={c:null,dt:1/60,tris:0,skip0:false,",src('reeds.js')+"\nconst LAND={c:null,dt:1/60,tris:0,skip0:false,")
