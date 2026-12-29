"""What another graphics card needs so that the film set draws the same picture on it (the laptop's own, instead of the software that has drawn everything here)."""
def apply(r,S):
    # Every shader of the set begins with these lines. First: what is read out of a picture comes as whole floats. Left unsaid the language's own default is a rough one, and the software here takes it at its word: it rounded
    # them to 16 bits (heights and places are read out of pictures too), a desktop card does not. With the line both draw the same; it moved this machine's pictures by 0.13 of 255, a waterline at a wheel by a few dots.
    # Then pow: of a number below nothing it is whatever the card likes, broken numbers mostly. The software made x*x out of pow(x,2.) and was right for both sides of a bump; and a grazing angle that rounds to a hair over 1
    # gave 1.-NoV just below 0. So the squares are squares, and the rest starts at 0
    HEAD="precision highp sampler2D;precision highp sampler3D;\\n"+"".join(f"{t} setPow({t} a,{t} b){{return {q}pow(max(a,0.),b);}}" for t,q in [("float","b==2.?a*a:b==4.?(a*a)*(a*a):"),("vec2",""),("vec3",""),("vec4","")])+"\\n#define pow setPow\\n"
    r('precision highp usampler2D;precision highp samplerCube;\\n" + Object.entries(defs || {}).map(([k, v]) => `#define ${k} ${v === true ? "" : v}`).join("\\n") + (G.fine ? "\\n#define FINE " + G.fine : "") + "\\n";',
      'precision highp usampler2D;precision highp samplerCube;\\n" + Object.entries(defs || {}).map(([k, v]) => `#define ${k} ${v === true ? "" : v}`).join("\\n") + (G.fine ? "\\n#define FINE " + G.fine : "") + "\\n'+HEAD+'";')
    r("precision highp usampler2D;precision highp samplerCube;\\n'+defs;","precision highp usampler2D;precision highp samplerCube;\\n'+defs+'"+HEAD+"';")
