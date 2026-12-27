"""Step 2, part 3. The film's last pass (lantern-engine, drive/parts/lens.js, section 3): bright light rolls off towards its own colour and not towards white, the dark parts keep
their detail, a warm ring round what dazzles, softer corners, and a colour for all that is not bright (uShade: it turns the brown of a sunset into plum)."""
def apply(r,S):
    s=S(); i=s.index("  var FINAL_FS = FRAME + NOISE + `"); 
    r("in vec2 vT;out vec4 o;\nuniform sampler2D uSrc;uniform sampler2D uBloom;uniform sampler2D uExpo;uniform sampler2D uDirt;","in vec2 vT;out vec4 o;\nuniform sampler2D uSrc;uniform sampler2D uBloom;uniform sampler2D uExpo;uniform sampler2D uB1;uniform sampler2D uB3;uniform vec3 uShade;")
    r("void main(){\n  vec2 uv=vT;vec3 lr=vec3(0);","""/* bright light rolls off towards its own colour, not towards white; only the very brightest goes pale in the middle */
vec3 roll(vec3 c){vec3 a=aces(c);float m=max(max(c.r,c.g),c.b);if(m<1e-5)return a;vec3 h=c/m;float t=aces(vec3(m)).g;float pale=smoothstep(1.,5.5,log2(max(m,1e-3)))*.62;vec3 k=mix(h,vec3(1.),pale*pale);k=pow(k,vec3(mix(1.,.80,smoothstep(.2,2.5,m))));return mix(a,k*t,.85*smoothstep(.12,.9,m));}
void main(){
  vec2 uv=vT;vec3 lr=vec3(0);""")
    r("c=clamp(c+(4.*c-a-b-d-e)*.45,","c=clamp(c+(4.*c-a-b-d-e)*.36,")
    r("  c=c+b*uBloomK;\n","""  {/* the glow is light that was taken from somewhere: the picture gives what the glow gets */vec3 wide=texture(uB3,uv).rgb*(1./3.);c=mix(c,b*(1./6.),.15)+wide*.010;
   vec3 hb=texture(uB1,uv).rgb*.2;float hl=max(max(hb.r,hb.g),hb.b);c+=vec3(1.,.30,.10)*hb*.22*smoothstep(1.2,9.,hl*ex);
   /* a little light is let into the dark parts, as a printer does with a hand under the lamp */float yl=max(dot(c,vec3(.25,.65,.1))*ex,1e-5);if(yl<.2)c*=min(pow(.2/yl,.07),3.2);}
""")
    r("      c+=w*vis*(","      c+=.5*w*vis*(")
    r("      c+=vec3(1.,.72,.50)*vis*","      c+=.5*vec3(1.,.72,.50)*vis*")
    s=S(); a=s.index("      vec2 ax=(vec2(.5)-s)*a,p=(uv-.5)*a;\n      c+=vec3(.95,.60,.28)*vis"); b=s.index("}}\n  c=aces(c);",a); r(s[a:b],"      ")
    r("  c=aces(c);\n  // Scatter","""  {vec2 v=cq*vec2(1.,.82);float e2=dot(v,v);c*=mix(1.,1./pow(1.+2.6*e2,2.),.22);}c=roll(c);
  if(uShade.r!=1.||uShade.g!=1.||uShade.b!=1.){const vec3 lw=vec3(.25,.65,.1);float ys=dot(c,lw);c=mix(c*uShade/dot(uShade,lw),c,smoothstep(.04,.62,ys));}
  c+=.10*vec3(.0075,.0085,.0105)*exp(-c*26.);
  // Scatter""")
    r("c=clamp((c-.5)*uGrade.y+.5,0.,1.);\n  c=srgb(c);","{/* film bends where a straight line would cut the dark to black */c=clamp(c,0.,1.);float y=max(dot(c,vec3(.2126,.7152,.0722)),1e-5),x=pow(y,.4545),g=1.+(uGrade.y-1.)*1.25,n=x<.45?.45*pow(x/.45,g):1.-.55*pow((1.-x)/.55,g);c=min(c*pow(n/x,2.2),vec3(1.));}\n  c=srgb(c);")
    r("  float e=dot(cq,cq);c*=1.0-e*uVig;\n  c+=(h12(gl_FragCoord.xy+fract(uTime*7.3)*97.)-.5)*uGrain;","  {vec2 gp=gl_FragCoord.xy+floor(fract(uTime*7.3)*97.)*vec2(17.,31.);float gr=h12(gp)+h12(gp+vec2(1.,1.))-1.,y=dot(c,vec3(.25,.65,.1));c+=gr*.012*(.35+.9*y*(1.-y)*2.6);}")
    r("finTex: { uSrc: this.mbT, uBloom: this.bl[0].t, uExpo: null,","finTex: { uSrc: this.mbT, uBloom: this.bl[0].t, uB1: (this.bl[1] || this.bl[0]).t, uB3: (this.bl[3] || this.bl[0]).t, uExpo: null,")
