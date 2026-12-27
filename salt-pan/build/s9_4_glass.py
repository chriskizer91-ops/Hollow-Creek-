"""Step 9, part 4. Water on the glass of the bonnet camera (src/glass.js): drops from the front wheels, a skin of water at a splash, brown drops and specks from
a mud hole, a few that glow over the blue mud. It takes the place of the game's own drops (uLensRain) in that camera only."""
import os
SRC=os.path.dirname(os.path.abspath(__file__))+'/src/'
def apply(r,S):
    r("const TRAIL=(()=>{",open(SRC+'glass.js',encoding='utf8').read().rstrip('\n')+"\nconst TRAIL=(()=>{")
    # made with the spray's programs, and painted after everything else that is laid over the picture
    r("SPRAY.init(TILE,full);","SPRAY.init(TILE,full);WETLENS.init();")
    # the game's own drops, for rain and for coming up out of the water, stay in the other two cameras on the truck
    r("lensRain:MLS.eyeUnder?0:Math.max(HCdive.drops,","lensRain:MLS.eyeUnder||WETLENS.on()?0:Math.max(HCdive.drops,")
    # the bonnet from close by: the relief of the mud on it is taken from the screen's own dots, and an arm's length away its edges are steps, not relief
    r("N=normalize(N-grad*inversesqrt(1.+6.*dot(grad,grad))*(1.-smoothstep(.009,.052,gFP)));",
      "N=normalize(N-grad*inversesqrt(1.+6.*dot(grad,grad))*(1.-smoothstep(.009,.052,gFP))*(tyre?1.:mix(.18,1.,smoothstep(1.2,3.6,length(vP-uCam)))));")
