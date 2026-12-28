"""Step 10, part 3. The laptop's spray, shadows, palms and air (Medium, High, Ultra). Every program is told once, in its first line, that it runs on a laptop
(FINE 1, 2 or 3); Mobile and Low get no such line, and what reads it is left out of theirs. The spray is src/spray.js, the palms src/palms.js; here are
the numbers of the levels, the shadows of the sun, the moon and the headlights, the beams in the haze, and what the new dust takes the place of."""
def apply(r,S):
    # ---- the numbers. fine: which of the laptop's programs; mid: the middle map is drawn every so many frames; splits: where the maps end
    r("medium: { csm: 1536, hl: 768,","medium: { fine: 1, mid: 2, splits: [0, 15, 52, 190], csm: 2048, hl: 1024,")
    r("fogSteps: 14, fogLights: 10, fogDiv: 2,","fogSteps: 14, fogLights: 10, fogDiv: 2,")
    r("high: { csm: 2048, hl: 1024,","high: { fine: 2, mid: 1, splits: [0, 17, 62, 260], csm: 3072, hl: 2048,")
    r("fogSteps: 20, fogLights: 14, fogDiv: 2,","fogSteps: 26, fogLights: 14, fogDiv: 2,")
    r("ultra: { csm: 3072, hl: 1536,","ultra: { fine: 3, mid: 1, splits: [0, 20, 76, 320], csm: 4096, hl: 4096,")
    r("fogSteps: 28, fogLights: 20, fogDiv: 2,","fogSteps: 56, fogLights: 20, fogDiv: 1,")
    r("maxScale: 1.25, dpr: 2, probeEvery: 1, farCSM: 2 }","maxScale: 1, dpr: 2, probeEvery: 1, farCSM: 1 }")
    r("For a laptop: 1536 shadow maps, a 192 probe, half-resolution fog, full render scale, all the ground\\'s detail.","For a laptop: 2048 shadow maps and one of their own round the truck, soft shadows, the film\\'s spray and palms, half-resolution fog, full render scale, all the ground\\'s detail.")
    r("For a gaming laptop or a desktop: 2048 shadow maps, a 256 probe, the land and the far country drawn further out.","For a gaming laptop or a desktop: 3072 shadow maps, twice the spray, finer haze, the land and the far country drawn further out.")
    r("For a fast desktop: 3072 shadow maps, 28 fog steps, the render scale up to 1.25, the land drawn furthest.","For filming: 4096 shadow maps, 56 fog steps at full size, five times the spray, every leaf of every palm, the land drawn furthest.")
    # ---- the line at the head of every program
    r("""`#define ${k} ${v === true ? "" : v}`).join("\\n") + "\\n";""","""`#define ${k} ${v === true ? "" : v}`).join("\\n") + (G.fine ? "\\n#define FINE " + G.fine : "") + "\\n";""")
    r("this.Q = QUALITY[quality] || QUALITY.high;","this.Q = QUALITY[quality] || QUALITY.high;\n      G.fine = this.Q.fine || 0;\n      if (G.fine) this.Q.csm = Math.min(this.Q.csm, gl.getParameter(gl.MAX_TEXTURE_SIZE) >> 1);")
    # ---- the maps: the first is two in one on a laptop, side by side: right round the truck on the left, the near cascade on the right
    r('this.csm = [0, 1, 2].map(() => G.texture(Q.csm, Q.csm, "depth32f", { compare: true }));','this.csm = [0, 1, 2].map((k) => G.texture(k || !Q.fine ? Q.csm : 2 * Q.csm, Q.csm, "depth32f", { compare: true }));')
    r("uCSMM: new Float32Array(48),","uCSMM: new Float32Array(48),\n        ...(Q.fine ? { uCSMN: new Float32Array(16), uCSMT: new Float32Array(16) } : {}),")
    r("C = this.cs, splits = CSM_SPLITS;","C = this.cs, splits = Q.splits || CSM_SPLITS;")
    r("(k === 1 && (this.frameN + 1) % 2 || k === 2","(k === 1 && (this.frameN + 1) % (Q.mid || 2) || k === 2")
    r("if (k === 1 && (this.frameN + 1) % 2) continue;","if (k === 1 && (this.frameN + 1) % (this.Q.mid || 2)) continue;")
    r("        U.uCSMM.set(M, k * 16);\n      }\n    }","""        U.uCSMM.set(M, k * 16);
        if (Q.fine) this.fineMap(k + 1, M, rad, k ? 1 : 2);
      }
      if (Q.fine) this.nearMap(L, V);
    }
    /* (laptop) what the programs want to know of a map: half its width and its depth in metres, how wide the sun is */
    fineMap(i, M, rad, half) {
      const U = this.U, T = U.uCSMT, o = i * 4;
      T[o] = rad;
      T[o + 1] = 2 * rad + 340;
      T[o + 2] = 1 / this.Q.csm;
      T[o + 3] = Math.min(.03, .0075 + .05 * (U.uSunSoft || 0)) * (i ? 1 : 1.9);
      /* the near cascade fills the right half of its picture, the map round the truck the left */
      if (half === 2) for (let c = 0; c < 4; c++) U.uCSMM[c * 4] = .5 * M[c * 4] + .5 * M[c * 4 + 3];
    }
    /* (laptop) the map of its own round the truck: everything the truck throws a shadow on lies in its beam, however far the shadow is */
    nearMap(L, V) {
      const C = this.cs, U = this.U, t = GAME.car, c = C.c, lc = C.lc, rad = t ? 3.7 : 6, tex = 2 * rad / this.Q.csm, m = 0;
      for (let j = 0; j < 3; j++) c[j] = t ? t.p[j] - RO[j] : U.uCam[j];
      M4.xformTo(V, c, lc);
      const cx = Math.round(lc[0] / tex) * tex, cy = Math.round(lc[1] / tex) * tex;
      const M = this.csmN = M4.mul(M4.ortho(cx - rad, cx + rad, cy - rad, cy + rad, -lc[2] - rad - 260, -lc[2] + rad + 80, C.O), V, this.csmN || new Float32Array(16));
      this.fineMap(0, M, rad, 0);
      U.uCSMN.set(M);
      for (let j = 0; j < 4; j++) U.uCSMN[j * 4] = .5 * M[j * 4] - .5 * M[j * 4 + 3];
    }""")
    r("""          G.uni(P, "uVP", this.csmM[k]);
          if (own)""","""          if (k === 0 && this.Q.fine) {
            const n = this.Q.csm;
            gl.viewport(0, 0, n, n);
            G.uni(P, "uVP", this.csmN);
            for (const h of this.extra) h.shadow && h.shadow(this, P, this.csmN, "sun", 0);
            gl.viewport(n, 0, n, n);
          }
          G.uni(P, "uVP", this.csmM[k]);
          if (own)""")
    # ---- reading them: how far off the thing is that stands in the light says how soft the edge of its shadow is
    r("float sunShadow(vec3 P,vec3 N,float vd,vec2 px){\n","""#ifdef FINE
uniform mat4 uCSMN;uniform vec4 uCSMT[4];
#if FINE>2
#define SH_LOOK 14
#define SH_TAPS 24
#elif FINE>1
#define SH_LOOK 8
#define SH_TAPS 14
#else
#define SH_LOOK 5
#define SH_TAPS 7
#endif
float shTap(int k,vec3 c){return k<2?textureLod(uCSM0,c,0.):k==2?textureLod(uCSM1,c,0.):textureLod(uCSM2,c,0.);}
/* map k (0 round the truck, 1 to 3 the cascades) at P: 0 in shadow .. 1 in the light, -1 where it does not reach.
   First looks along a widening cone toward the sun tell how far off the thing in the way is, then as many again, over as wide a round as the sun makes of that
   distance, how much of the light it takes. Right behind a tyre the edge is a line, behind a palm's crown a hand wide */
float shMap(int k,vec3 P,vec3 N,vec2 dice){
  vec4 T=uCSMT[k];float hw=k<2?.5:1.,tex=2.*T.x*T.z,nl=clamp(abs(dot(N,uSunDir)),.24,1.),slope=sqrt(1.-nl*nl)/nl;
#ifdef TRUCK
  vec3 Q=P+N*(.022+tex);float b0=.020+tex;   /* (the truck that throws the shadow is a simpler one than the truck that is seen) */
#else
  vec3 Q=P+N*tex*.8;float b0=.005+tex*.6;
#endif
  vec4 q=k==0?uCSMN*vec4(Q,1.):uCSMM[k-1]*vec4(Q,1.);vec3 p=q.xyz*.5+.5;float x0=k==1?.5:0.,m=T.z*2.+(k==0?.004+.03*dice.y:0.);
  if(p.x<x0+m*hw||p.x>x0+hw-m*hw||p.y<m||p.y>1.-m||p.z<.001||p.z>.999)return -1.;
  vec2 uv=vec2(hw,1.)/(2.*T.x),lo=vec2(x0+T.z*hw*.5,0.),hi=vec2(x0+hw-T.z*hw*.5,1.);float n=0.,a=dice.x*6.2831853;
  for(int i=0;i<SH_LOOK;i++){float f=(float(i)+dice.y)/float(SH_LOOK),d=.05*pow(320.,f),s=1.4*T.w*d*sqrt(fract(float(i)*.618+dice.x));a+=2.3999632;
    vec2 o=vec2(cos(a),sin(a))*max(s,tex*.7);n+=1.-shTap(k,vec3(clamp(p.xy+o*uv,lo,hi),p.z-(b0+d+length(o)*slope)/T.y));}
#if FINE<3
  if(n<.03)return 1.;if(n>float(SH_LOOK)-.03)return 0.;   /* (nothing in the way, or all of it: most of the picture is done here) */
#endif
  float far=.05*pow(320.,n/float(SH_LOOK)),w=clamp(far*T.w,tex*.85,1.2),sh=0.;a=dice.y*6.2831853;
  for(int i=0;i<SH_TAPS;i++){float s=w*sqrt((float(i)+.5)/float(SH_TAPS));a+=2.3999632;sh+=shTap(k,vec3(clamp(p.xy+vec2(cos(a),sin(a))*s*uv,lo,hi),p.z-(b0+s*slope)/T.y));}
  return sh/float(SH_TAPS);}
float sunShadow(vec3 P,vec3 N,float vd,vec2 px){
  if(uCSMOn<=0.0)return 1.0;
#ifndef NO_SKIP
  if(vd>=uCSMS.z)return 1.0;
#endif
  /* (one map goes over into the next in a drizzle of dots, never along a line) */
  vec2 dice=vec2(ign(px,uFrame),ign(px.yx+vec2(31.,87.),uFrame+7));float s=shMap(0,P,N,dice),v=vd*(1.+.16*dice.y);
  if(s<0.){int k=v<uCSMS.x?1:v<uCSMS.y?2:3;s=shMap(k,P,N,dice);if(s<0.&&k<3)s=shMap(k+1,P,N,dice);if(s<0.)return 1.;}
  s=mix(s,1.,smoothstep(uCSMS.z*.75,uCSMS.z,vd));
  return mix(1.,s,uShK);}
#else
float sunShadow(vec3 P,vec3 N,float vd,vec2 px){
""")
    r("  if(k==2)s=mix(s,1.0,smoothstep(uCSMS.z*.8,uCSMS.z,vd));\n  return mix(1.,s,uShK);\n}","  if(k==2)s=mix(s,1.0,smoothstep(uCSMS.z*.8,uCSMS.z,vd));\n  return mix(1.,s,uShK);\n}\n#endif")
    # ---- the headlights' map: as sharp as it is big, a soft edge in place of a stair
    r("  float b=.0004;vec2 tx=vec2(1.0/1024.0);float s=0.0;\n","""#ifdef FINE
  {float w=q.w,b=(.025+.006*w)*.36/(w*w),t=1./float(textureSize(uHLSh,0).x),s=0.,a=ign(P.xz*977.+P.y*311.,uFrame)*6.2831853,g=t*1.6+.0011;
  for(int i=0;i<4+2*FINE;i++){a+=2.3999632;s+=textureLod(uHLSh,vec3(p.xy+vec2(cos(a),1.35*sin(a))*g*sqrt((float(i)+.5)/float(4+2*FINE)),p.z-b),0.);}return s/float(4+2*FINE);}
#endif
  float b=.0004;vec2 tx=vec2(1.0/1024.0);float s=0.0;
""")
    # ---- the haze: its beams read the same maps, and it is laid over the picture along the edges of things, not across them
    r("float csmVis(vec3 X){if(uCSMOn<=0.0)return 1.0;\n","""float csmVis(vec3 X){if(uCSMOn<=0.0)return 1.0;
#ifdef FINE
  {vec4 n=uCSMN*vec4(X,1.);vec3 p=n.xyz*.5+.5;if(all(greaterThan(p,vec3(.001)))&&p.x<.499&&p.y<.999&&p.z<.999)return mix(1.,textureLod(uCSM0,vec3(p.xy,p.z-.0002),0.),uShK);
  n=uCSMM[0]*vec4(X,1.);p=n.xyz*.5+.5;if(p.x<=.501){for(int k=1;k<3;k++){vec4 q=uCSMM[k]*vec4(X,1.);p=q.xyz*.5+.5;if(all(greaterThan(p,vec3(.001)))&&all(lessThan(p,vec3(.999))))return mix(1.,csmTap(k,vec3(p.xy,p.z-.0004)),uShK);}return 1.;}}
#endif
""")
    r("  vec4 f=texture(uFog,vT);\n  if(uDive.x>0.){","""  vec4 f=texture(uFog,vT);
#ifdef FINE
  /* (the haze is worked out smaller than the picture: each dot takes it from those of the four round it that lie as far away as it does) */
  {vec2 fs=vec2(textureSize(uFog,0));if(fs.x<uRes.x-.5){vec2 g=vT*fs-.5,i=floor(g),w=g-i;float d0=1.-texture(uDepth,vT).r,ws=0.;vec4 fa=vec4(0.);
    for(int y=0;y<2;y++)for(int x=0;x<2;x++){vec2 e=vec2(x,y);ivec2 t=ivec2(clamp(i+e,vec2(0.),fs-1.));float d=1.-texture(uDepth,(vec2(t)+.5)/fs).r,k=(x==1?w.x:1.-w.x)*(y==1?w.y:1.-w.y)+.002;k/=.02+abs(d-d0)/max(max(d,d0),1e-7);fa+=texelFetch(uFog,t,0)*k;ws+=k;}f=fa/ws;}}
#endif
  if(uDive.x>0.){""")
    # the lamps in the air. The air of the pan is so clear that nothing of a beam would be seen in it; over the water hangs a thin mist that drifts in wisps. How much of
    # a soft cone of light a look goes through is one sum for each lamp, worked out without steps: so it has no grain and no edge. It is light and nothing but light: it
    # is added and takes nothing away, and it is as strong as a night can bear, so that at sunset nearly nothing is left of it
    r("float hlVis(vec3 X){","""#ifdef FINE
float mh(vec2 p){vec3 q=fract(vec3(p.xyx)*.1031);q+=dot(q,q.yzx+33.33);return fract((q.x+q.y)*q.z);}
float mn(vec2 p){vec2 i=floor(p),f=p-i;f=f*f*(3.-2.*f);return mix(mix(mh(i),mh(i+vec2(1.,0.)),f.x),mix(mh(i+vec2(0.,1.)),mh(i+vec2(1.)),f.x),f.y);}
float mist(vec3 X){vec2 p=vec2(X.x+X.z*.6,X.y*2.6+X.z*.35)*1.5-vec2(.55,.12)*uTime;float a=mn(p)*.6+mn(p*2.3+7.1)*.4;return .45+1.9*a*a;}
vec3 lampAir(vec3 rd,float far){
  vec3 F=uHL[2].xyz;float b=dot(F,rd),hb=.5-.5*b,dn=max(1.-b*b,.03),s=0.;
  for(int i=0;i<2;i++){vec3 L=uHL[i].xyz,w0=L-uCam;float z=clamp((b*dot(rd,w0)-dot(F,w0))/dn,.0,7.),t=dot(w0+F*z,rd);if(t<.05)continue;
    vec3 X=uCam+rd*t,q=X-L;float za=dot(q,F),r2=dot(q,q)-za*za,zz=max(za,0.),w=.060+.150*zz;
    s+=exp(-r2/(w*w))/(w*sqrt(dn))*exp(-zz*.62)*smoothstep(-.10,.05,za)*saturate((far-t)/(w+.05)*.5+.5)*mist(X);}
  return uHL[4].rgb*(s*uHL[0].w*(.55+.9*hb*hb*hb));}
#endif
float hlVis(vec3 X){""")
    r("  o=vec4(S,Tr);\n}`;","""
#ifdef FINE
  if(uHL[0].w>0.&&uFogDen<.004)S+=lampAir(rd,min(length(P-uCam),160.))*.00006*(1.-smoothstep(.012,.050,dot(uSkyHor,vec3(.3,.6,.1))));
#endif
  o=vec4(S,Tr);
}`;""")
    r("    if(dot(uSunCol,uSunCol)>1e-6)Li+=uSunCol*sunPh*csmVis(X);\n","""#ifdef FINE
    if(dot(uSunCol,uSunCol)>1e-6){float v=csmVis(X);Li+=uSunCol*sunPh*v;if(uShK>.01)S+=uSunCol*sunPh*(v*uShK*dt*.0011*exp(-t*.017-h*.07)*Tr*step(uFogDen,.004));}
#else
    if(dot(uSunCol,uSunCol)>1e-6)Li+=uSunCol*sunPh*csmVis(X);
#endif
""")
    # ---- dry ground: the spray paints its dust and grains now. The game's own fly on unseen, because they have dice of their own
    r("p.kind==='mud'||p.life<=0||SPRAY.on&&(","p.kind==='mud'||p.life<=0||SPRAY.fine&&p.kind==='dust'&&p.r-p.b>.02||SPRAY.on&&(")
    r("for(let i=0;i<S.n;i++){const o=i*18,q=m*12,f=P[o+6]/P[o+7],","for(let i=0;i<S.n;i++){if(SPRAY.fine&&P[i*18+11]===4)continue;const o=i*18,q=m*12,f=P[o+6]/P[o+7],")
    r("seen=SPRAY.on&&(w.mlWdE||0)>.03&&!(W.clay+W.peat>.3)?0:1,","seen=SPRAY.on&&(SPRAY.fine||(w.mlWdE||0)>.03)&&!(W.clay+W.peat>.3)?0:1,")
    # ---- the smear of what moves: one glint a dot wide, taken up by one look in five, came out as a row of white stitches. On a laptop a dot counts the less the
    # further it is above white (an even patch keeps its light to the last bit), and the looks lie closer together where there is something to smear
    r("uniform sampler2D uSrc;uniform sampler2D uVel;uniform highp sampler2D uDepth;uniform float uShutter;uniform vec2 uOutRes;uniform float uNear;uniform float uFar;uniform int uFrame;\n","""uniform sampler2D uSrc;uniform sampler2D uVel;uniform highp sampler2D uDepth;uniform float uShutter;uniform vec2 uOutRes;uniform float uNear;uniform float uFar;uniform int uFrame;
#ifdef FINE
uniform sampler2D uEx;
#define MBN 18
#define MBF 18.
#define MBW(c) (1./(1.+.55*max(max((c).r,max((c).g,(c).b))*ex-1.,0.)))
#else
#define MBN 14
#define MBF 14.
#endif
""")
    r("  int N=int(clamp(vl*.5,4.,14.));float j=ign(gl_FragCoord.xy,uFrame)-.5;\n  vec3 s=c0;float ws=1.0;\n  for(int i=0;i<14;i++){","""  int N=int(clamp(vl*.5,4.,MBF));float j=ign(gl_FragCoord.xy,uFrame)-.5;
#ifdef FINE
  float ex=max(texture(uEx,vec2(.5)).r,1e-4),ws=MBW(c0);vec3 s=c0*ws;
#else
  vec3 s=c0;float ws=1.0;
#endif
  for(int i=0;i<MBN;i++){""")
    r("    s+=texture(uSrc,uv).rgb*w;ws+=w;}\n  o=vec4(s/ws,1.0);","    \n#ifdef FINE\n    vec3 q=texture(uSrc,uv).rgb;w*=MBW(q);s+=q*w;ws+=w;}\n#else\n    s+=texture(uSrc,uv).rgb*w;ws+=w;}\n#endif\n\n  o=vec4(s/ws,1.0);")
    r("        po.mbTex.uSrc = this.hist[ho];\n","        po.mbTex.uSrc = this.hist[ho];\n        if (Q.fine) po.mbTex.uEx = this.expo[this.expoI];\n")
