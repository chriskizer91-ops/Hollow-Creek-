"""Step 9, part 7. The lens of the studio (src/optic.js): a soft background and pictures made out of several, for Ultra's studio only.
The renderer gets six doors, all shut (this.sub is not there) while no picture is being shot; the water says how much of a mirror it is and how far away what it shows is,
in two numbers of its picture that change nothing else: of the one the game only asks whether it is above 0 (it never is here), the other it does not read."""
import os
SRC=os.path.dirname(os.path.abspath(__file__))+'/../src/'
def apply(r,S):
    r("\nfunction worldGL(){","\n"+open(SRC+'optic.js',encoding='utf8').read().rstrip('\n')+"\nfunction worldGL(){")
    # the lens moves inside a dot by the studio's own pattern
    r("const j = JIT[this.frameN % (this.scale < .8 ? 32 : 8)];","const j = this.sub ? this.sub.jit : JIT[this.frameN % (this.scale < .8 ? 32 : 8)];")
    # no smoothing over time: each of the pictures is taken as it is
    r("const Pt = G.use(this.P.taa);","const Pt = G.use(this.sub ? this.sub.copy : this.P.taa);")
    r("mu.uShutter = S.shutter ?? 0.5;","mu.uShutter = this.sub ? this.sub.shutter : S.shutter ?? 0.5;")
    # its noise turned by a chosen part of the round, not by one of 64 numbers (number below 0); the second and third number of the same dot (3 and 11 further on) each in an order of their own
    r("(for dithered marches) */\nfloat ign(vec2 px,int fr){px+=5.588238*float(fr&63);","(for dithered marches) */\nfloat ign(vec2 px,int fr){if(fr<0)return fract(52.9829189*fract(.06711056*px.x+.00583715*px.y)+fract(float(fr>>6&1048575)/1048576.*((fr&63)<1?1.:(fr&63)<8?233.:139.)));px+=5.588238*float(fr&63);")
    # the light of each of them
    r("      this.camera(S);\n      const E = S.env;","      this.camera(S);\n      if (this.sub && OPTIC.light) OPTIC.light(S, this.sub.i, this.sub.n);\n      const E = S.env;")
    # there are more to add: no glow, no eye, nothing on the screen yet
    r("      const Pb = G.use(this.P.bdown);\n","""      if (this.sub && this.sub.more) {
        this.prevVP = this.VPnj;
        this.frameN++;
        if (this.timer) this.timer.end();
        return;
      }
      const Pb = G.use(this.P.bdown);
""")
    # (where the ruts glow one sees the glow and not the mirror: blue is how much of the light is theirs)
    # (both painters of the ground have the first and the last of these lines: the phone's, src/sheet.glsl, and the laptop's and the set's, src/sheet_lap.glsl)
    r("  if(uGw.w>0.){float J=wa.a","  float blue=0.;if(uGw.w>0.){float J=wa.a",2)
    r("    if(J+H>.002){vec3 g=mix(","    if(J+H>.002){vec3 was=col,g=mix(")
    r("vec3(.004,.085,.75)*H*(.55+.45*wm))*uGw.w;}}","vec3(.004,.085,.75)*H*(.55+.45*wm))*uGw.w;blue=1.-dot(was,vec3(1.))/max(dot(col,vec3(1.)),1e-5);}}")
    r("    if(J+H>.002){vec3 gc=mix(","    if(J+H>.002){vec3 was=col,gc=mix(")
    r("(.40+.45*wm+1.1*dot(alb,vec3(.33))*(.5+.8*m.y)))*uGw.w;}}","(.40+.45*wm+1.1*dot(alb,vec3(.33))*(.5+.8*m.y)))*uGw.w;blue=1.-dot(was,vec3(1.))/max(dot(col,vec3(1.)),1e-5);}}")
    r("clamp(vCur.w,0.,59000.));oNrm=vec4(octEnc(normalize(mix(vec3(0,1,0),Nc,cover))),mix(.05,.86,cover),0.);","clamp(vCur.w+D*step(.003,wm),0.,59000.));oNrm=vec4(octEnc(normalize(mix(vec3(0,1,0),Nc,cover))),mix(.05,.86,cover),-wm*(1.-blue));",2)
