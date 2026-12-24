JS=r'''
/* HOLLOW CREEK 3: THE BIG SPRAY. What a shot is made of: fans of water off the tyres and the bow, sand roosting off the tread and thrown
   wide in a slide, the burst when it lands. Looks only: nothing in the driving reads it. One pool, one draw. Each piece is a ragged
   streak of drops or grains that flies, spreads, thins and falls; against a low sun it lights up from behind (kinds 4 grains, 5 water, 6 wet mud) */
const HCS={N:0,n:0,P:null,B:null,mesh:null,k:0,air:0,vy:0,was:[1,1,1,1],tk:0};
let HCS_RATE=1;function hcsInit(){const l=GFX.level;HCS.N=l==='mobile'?520:l==='low'?900:l==='medium'?1800:3600;HCS_RATE=l==='mobile'?.36:l==='low'?.5:l==='medium'?.7:1;HCS.P=new Float32Array(HCS.N*18);HCS.B=new Float32Array(HCS.N*12);}
/* 0-2 where, 3-5 velocity, 6 age, 7 life, 8 size, 9 growth, 10 alpha, 11 kind, 12-14 colour, 15 drag, 16 seed, 17 ground */
function hcsAdd(x,y,z,vx,vy,vz,life,s,gr,al,kind,c,drag,g){const S=HCS;let i;if(S.n<S.N)i=S.n++;else{i=(S.k=(S.k+7)%S.N);}const P=S.P,o=i*18;P[o]=x;P[o+1]=y;P[o+2]=z;P[o+3]=vx;P[o+4]=vy;P[o+5]=vz;P[o+6]=0;P[o+7]=life;P[o+8]=s;P[o+9]=gr;P[o+10]=al;P[o+11]=kind;P[o+12]=c[0];P[o+13]=c[1];P[o+14]=c[2];P[o+15]=drag;P[o+16]=Math.random();P[o+17]=g;}
const HCS_COL={sand:[.80,.65,.44],salt:[.80,.79,.76],water:[1,1,1],mud:[.075,.046,.027],gumbo:[.092,.030,.013],peat:[.030,.022,.016],dirt:[.42,.29,.17]};
function hcsCol(w){const s=w.surf;if(s==='sand')return HCS_COL.sand;if(s==='strip')return HCS_COL.salt;if(s==='dirt'){const A=WG.mlA;return WG.mlE(w.cp[0]-A.x,w.cp[2]-A.z)>A.old?(w.cp[2]<0?HCS_COL.salt:HCS_COL.sand):HCS_COL.dirt;}
  if(s==='mud'){if(MLS.ready){mlWeights(w.cp[0],w.cp[2],HCS_W);if(HCS_W.clay>.5)return HCS_COL.gumbo;if(HCS_W.peat>.5)return HCS_COL.peat;}return HCS_COL.mud;}return null;}
const HCS_W={};
/* water thrown out of a mud hole is muddy water: tinted by which one it is */
const HCS_WT=[1,1,1],HCS_WG=[.62,.27,.15],HCS_WS=[.50,.36,.24],HCS_WP=[.20,.155,.12];
function hcsWater(x,z){const A=WG.mlA,u=x-A.x,v=z-A.z;for(const M of WG.hcMud)if(Math.hypot((u-M.u)/M.a,(v-M.v)/M.b)<1.2)return M.peat>.5?HCS_WP:M.clay>.5?HCS_WG:HCS_WS;return HCS_WT;}
function hcsEmit(dt,t){
  if(reduce||DEVW.off.fx||!t||t.rt||LOOK.dust<=0)return;if(!HCS.N)hcsInit();const S=HCS,K=LOOK.dust*HCS_RATE,v=t.v,R=Math.random,U=Math.hypot(v[0],v[2]),M=t.M,fl=Math.hypot(M[0],M[6])||1,fx=M[0]/fl,fz=M[6]/fl;
  const WC=hcsWater(t.p[0],t.p[2]);let on=0;for(const w of t.wheels)if(w.contact)on++;const landed=on&&S.air>.22,hard=landed?Math.min(9,Math.max(0,-S.vy)):0;
  if(!on){S.air+=dt;S.vy=Math.min(S.vy*.0+v[1],v[1]);}else if(!landed)S.vy=v[1];
  const wl=mlWL(t.p[0],t.p[2]),wy=wl>-90?wl+MLS.h0:-1e9;
  for(let i=0;i<t.wheels.length;i++){const w=t.wheels[i],cp=w.cp,wd=w.mlWdE||0;
    if(!w.contact)continue;let ux=w.f[0],uz=w.f[2];const l=Math.hypot(ux,uz)||1;ux/=l;uz/=l;const rx=-uz,rz=ux,vl=v[0]*ux+v[2]*uz,vs=v[0]*rx+v[2]*rz,spin=Math.abs(w.w*w.R-vl),sg=w.w*w.R>=0?1:-1,rear=!w.front,out=((cp[0]-t.p[0])*rx+(cp[2]-t.p[2])*rz)<0?-1:1;
    if(wd>.012&&w.surf!=='mud'||wd>.10){
      /* water: thrown out both sides of the tyre, most of it outward, carried along, up in an arc */
      const mud=w.surf==='mud'?hcsCol(w):null,d=Math.min(1,wd/.06),big=HCS_RATE<.5?1.55:1,n=fxCount(d*(Math.max(0,U-1.6)*(w.front?17:12)+spin*7)*K*dt),y=cp[1]+Math.min(wd,.55);
      for(let q=0;q<n;q++){const sd=R()<.8?out:-out,a=R(),b=R(),o=U*(.10+.34*a)+.5,up=.8+U*(.09+.27*b*(1.1-.5*a))+spin*.10*b,c=.42+.42*R();
        hcsAdd(cp[0]+rx*sd*.16+(R()-.5)*.2,y,cp[2]+rz*sd*.16+(R()-.5)*.2,v[0]*c+rx*sd*o-ux*sg*spin*.22,up,v[2]*c+rz*sd*o-uz*sg*spin*.22,(.55+.6*R()+up*.055),(.07+.09*R()+U*.004)*big,(.55+.05*U)*big,.72+.28*R(),mud?6:5,mud||WC,.55,y-.05);}
    }else{const c=hcsCol(w);if(c){const mud=w.surf==='mud',salt=c===HCS_COL.salt,k=mud?.8:salt?.45:c===HCS_COL.dirt?.3:1,sl=Math.abs(vs);
      /* grains: back and up off the tread, wide on the side it slides to */
      const n=fxCount(k*(Math.max(0,spin-.7)*(rear?11:6)+Math.max(0,U-5)*(rear?3.6:2.4)+Math.max(0,sl-1.2)*13)*K*dt);
      for(let q=0;q<n;q++){const a=R(),b=R(),sp=Math.min(20,spin),up=.5+sp*(.12+.26*b)+U*.05*b+sl*(.10+.22*a),lat=(R()-.5)*(1+sp*.13+U*.05)+vs*(.35+.55*b);
        hcsAdd(cp[0]-ux*sg*(.18+.2*a)+(R()-.5)*.26,cp[1]+.06,cp[2]-uz*sg*(.18+.2*a)+(R()-.5)*.26,v[0]*.34-ux*sg*sp*(.16+.36*a)+rx*lat,up,v[2]*.34-uz*sg*sp*(.16+.36*a)+rz*lat,mud?.8+.5*R():.7+.8*R(),(mud?.05:.09)+.10*R(),mud?.35:.95+.5*R(),mud?.95:.60,mud?6:4,c,mud?.35:1.35,cp[1]-.05);}}}
    /* the landing: a crown of it out from under each tyre, the harder the higher */
    if(landed&&hard>1.2){const wet=wd>.03,c=wet?WC:hcsCol(w)||HCS_COL.dirt,mud=w.surf==='mud',n=Math.round((10+hard*13)*K*(wet?1.5:1)*(c===HCS_COL.dirt?.35:1)),y=cp[1]+Math.min(.5,wd)+.04;
      for(let q=0;q<n;q++){const a=R()*6.283,b=R(),o=(.6+hard*.42)*(.4+.8*b),up=(.7+hard*.46)*(.35+.9*R());
        hcsAdd(cp[0]+Math.cos(a)*.25,y,cp[2]+Math.sin(a)*.25,v[0]*(.35+.3*R())+Math.cos(a)*o,up,v[2]*(.35+.3*R())+Math.sin(a)*o,.8+.8*R(),.12+.14*R(),1.1+.6*R(),.78,mud?6:wet?5:4,wet&&!mud?WC:c,wet?.55:1.3,y-.1);}}
  }
  /* the hull: over hub deep the whole nose throws it, both sides, low and wide */
  const deep=wy>-1e8?wy-(t.p[1]-(t.c.hcg||.7)):-1;if(deep>.12&&U>2.2){const n=fxCount(Math.min(1,deep/.35)*(U-1.8)*26*K*dt),vf=v[0]*fx+v[2]*fz,sg=vf>=0?1:-1;
    for(let q=0;q<n;q++){const sd=R()<.5?-1:1,a=R(),b=R(),o=U*(.22+.42*a)+.4,up=.6+U*(.10+.24*b),lx=2.05*sg-1.1*b*b;hcsAdd(t.p[0]+fx*lx-fz*sd*.88,wy+.04,t.p[2]+fz*lx+fx*sd*.88,v[0]*(.6+.25*R())-fz*sd*o,up,v[2]*(.6+.25*R())+fx*sd*o,.6+.6*R()+up*.05,.10+.12*R(),.7+.05*U,.66,5,WC,.5,wy-.05);}}
  /* leaving a crest: what the tyres were carrying streams off them */
  if(!on&&S.air<.5&&S.lastC){const n=fxCount(70*(1-S.air*2)*K*dt);for(let q=0;q<n;q++){const w=t.wheels[(R()*4)|0],h=w.cp;hcsAdd(h[0]+(R()-.5)*.4,h[1]+R()*.4,h[2]+(R()-.5)*.4,v[0]*.72+(R()-.5)*1.5,v[1]*.5+(R()-.5)*1.2,v[2]*.72+(R()-.5)*1.5,.7+.6*R(),.08+.08*R(),.8,.5,S.lastC===HCS_COL.water?5:4,S.lastC,1.2,h[1]-6);}}
  if(on){S.air=0;S.lastC=null;for(const w of t.wheels)if(w.contact){S.lastC=(w.mlWdE||0)>.03?HCS_COL.water:hcsCol(w);break;}}
}
function hcsStep(dt){const S=HCS,P=S.P,W=RANCH.W;S.tk++;
  for(let i=S.n-1;i>=0;i--){const o=i*18;P[o+6]+=dt;let dead=P[o+6]>=P[o+7];const k=1-Math.min(.9,P[o+15]*dt);P[o+3]*=k;P[o+5]*=k;P[o+4]=(P[o+4]-9.4*dt)*(1-Math.min(.9,P[o+15]*.45*dt));P[o]+=P[o+3]*dt;P[o+1]+=P[o+4]*dt;P[o+2]+=P[o+5]*dt;
    if(!dead&&P[o+4]<0){if((i+S.tk)%5===0)P[o+17]=Math.max(P[o+11]===5&&P[o+17]>-1e8?P[o+17]:-1e9,W.heightAt(P[o],P[o+2])-.05);if(P[o+1]<P[o+17])P[o+7]=Math.min(P[o+7],P[o+6]+.10),P[o+3]*=.6,P[o+5]*=.6,P[o+4]=Math.max(P[o+4],-.2);}
    if(dead){S.n--;if(i<S.n)P.copyWithin(o,S.n*18,S.n*18+18);}}}
const HCS_E3=[0,0,0],HCS_EYE=()=>{const c=R.U.uCam;HCS_E3[0]=c[0]+RO[0];HCS_E3[1]=c[1]+RO[1];HCS_E3[2]=c[2]+RO[2];return HCS_E3;};
function hcsDraw(){const S=HCS,P=S.P,B=S.B,cb=R.camBasis;if(!S.n||!cb)return 0;const r=cb.r,u=cb.up,F=cb.f,E=HCS_EYE(),t=GAME.car,film=HCSLO.cls||typeof JUMP!=='undefined'&&JUMP.on||!t;
  /* driving views look through it: a clear lane from the camera to the SUV and over its roof; the film cameras get the lot */
  let D=0,tx=0;if(!film){const a=t.p[0]-E[0],b=t.p[1]-E[1],c=t.p[2]-E[2];D=a*F[0]+b*F[1]+c*F[2];tx=(a*r[0]+b*r[1]+c*r[2])/Math.max(D,1);}
  for(let i=0;i<S.n;i++){const o=i*18,q=i*12,f=P[o+6]/P[o+7],vr=P[o+3]*r[0]+P[o+4]*r[1]+P[o+5]*r[2],vu=P[o+3]*u[0]+P[o+4]*u[1]+P[o+5]*u[2],sp=Math.hypot(vr,vu),kd=P[o+11],s=P[o+8]+P[o+9]*Math.sqrt(P[o+6])*(kd===6?.35:.8);
    B[q]=P[o]-RO[0];B[q+1]=P[o+1]-RO[1];B[q+2]=P[o+2]-RO[2];B[q+3]=sp>.05?Math.atan2(-vr,vu):P[o+16]*6.28;B[q+4]=s*.8;B[q+5]=P[o+16]*97;B[q+6]=Math.min(kd===4?.8:1.5,sp*(kd===4?.05:.12));B[q+7]=kd;B[q+8]=P[o+12];B[q+9]=P[o+13];B[q+10]=P[o+14];B[q+11]=P[o+10]*Math.min(1,P[o+6]*22)*Math.pow(1-f,kd===4?1.25:.85)*(kd===6?1:1/(1+s*(kd===4?.75:.55)));
    const ex=P[o]-E[0],ey=P[o+1]-E[1],ez=P[o+2]-E[2],d=ex*F[0]+ey*F[1]+ez*F[2];let k=sst(1,4.5,d);
    if(!film&&D>2.5&&d<D+1.2&&d>0){const lx=Math.abs(ex*r[0]+ey*r[1]+ez*r[2]-tx*d),w=1.25*d/D+.25+s*.35;k*=.05+.95*sst(w,w*2.3,lx);k*=.45+.55*sst(D*.35,D,d);}
    B[q+11]*=k;}
  if(!S.mesh)S.mesh=makeMesh({pos:new Float32Array([-1,-1,0,1,-1,0,1,1,0,-1,-1,0,1,1,0,-1,1,0]),nrm:new Float32Array(18),col:new Float32Array(24)});
  setInst(S.mesh,B.subarray(0,S.n*12));drawMeshI(S.mesh);return S.n;}
'''
def apply(r,S):
    r("const FXP={tx:null,txSrc:null,ores:[0,0],",JS+"const FXP={tx:null,txSrc:null,ores:[0,0],")
    r("    if(!n&&!ns)return;\n    const G=R.G;this.init();","    if(!n&&!ns&&!HCS.n)return;\n    const G=R.G;this.init();")
    r("    if(n)drawMeshI(PUFF_MESH);gl.bindVertexArray(null);","    if(n)drawMeshI(PUFF_MESH);hcsDraw();gl.bindVertexArray(null);")
    r("mlvTick();fxEmit(dt,t);fxStep(dt);","mlvTick();fxEmit(dt,t);hcsEmit(n*DT||0,t);fxStep(dt);hcsStep(sl?n*DT:dt);")
    r("  if(iB.w>2.5){\n    float f=aPos.x, t=aPos.y","  if(iB.w>2.5&&iB.w<3.5){\n    float f=aPos.x, t=aPos.y")
    r("  if(vKind>2.5){\n    // With age","""  if(vKind>3.5){
    /* the big spray: 4 grains, 5 water, 6 mud. A ragged streak: long threads along the way it flies, torn into drops or grains */
    float r=length(vQ);if(r>1.)discard;float sd=vS;
    vec2 q=vQ;q+=(vec2(vn(vQ*1.7+sd*.7),vn(vQ*1.9-sd*.9))-.5)*.22;float g=vn(vec2(q.x*3.4,q.y*1.9)+sd),h=vn(vec2(q.x*9.5,q.y*5.4)+sd*1.7),f=vn(vec2(q.x*27.,q.y*19.)+sd*2.3);
    float back=pow(max(dot(dir,uSunDir),0.),7.),wide=pow(max(dot(dir,uSunDir),0.),2.);
    if(vKind<4.5){float b2=vn(q*vec2(7.3,8.1)+sd*1.3),b3=vn(q*vec2(23.,20.)+sd*2.1),m=smoothstep(.30,.84,g*.38+b2*.36+b3*.30+(1.-r)*.32-.10);a=vC.a*m*(1.-smoothstep(.45,1.,r))*soft(vZ,.12);
      c=vC.rgb*(vLi*(.56+.30*g)+uSunCol*(.62*back+.10*wide));}
    else if(vKind<5.5){
      /* water: mist, with sheets tearing into beads. Few threads: water breaks into drops, it does not comb */
      float age=1.-smoothstep(.0,.55,vC.a),b1=vn(q*vec2(3.1,4.0)+sd),b2=vn(q*vec2(8.3,12.)+sd*1.9),b3=vn(q*vec2(19.,30.)+sd*2.7),b4=vn(q*vec2(37.,60.)+sd*3.1);
      float body=smoothstep(.34,.78,b1*.50+b2*.32+b3*.14+(1.-r)*.40-.16),sheet=smoothstep(.50,.72,b2*.55+b1*.30+b3*.22),bead=smoothstep(.60,.74,b3*.62+b4*.42),fine=smoothstep(.62,.80,b4*.8+b3*.25);
      a=vC.a*(body*(.40-.16*age)+sheet*body*.34*(1.-.5*age)+bead*(.42+.20*age)*(1.-r*.7)+fine*.22*body)*(1.-smoothstep(.30,1.,r))*soft(vZ,.22);
      vec3 amb=vLi*.17+uSkyHor*.20;c=amb*(.80+.30*sheet+.75*bead)+uSunCol*(back*(.50+.45*sheet+1.1*bead)+wide*.085+.03*bead);c*=vC.rgb;}
    else{float b1=vn(q*vec2(3.4,4.2)+sd),b2=vn(q*vec2(9.,11.)+sd*1.7),b3=vn(q*vec2(24.,29.)+sd*2.3),k=b1*.42+b2*.36+b3*.24+(1.-r)*.26,m=max(smoothstep(.60,.70,k),smoothstep(.70,.78,b2*.45+b3*.62)*.9)*(1.-smoothstep(.55,1.,r)*.6)+.16*smoothstep(.35,.7,k);a=vC.a*min(m,1.)*(1.-smoothstep(.7,1.,r))*soft(vZ,.05);c=vC.rgb*vLi*(.50+.55*h)+uSkyHor*.012*f;}
    if(a<.004)discard;
  }else if(vKind>2.5){
    // With age""")
    r("a=min(a,.91)*smoothstep(.11,vKind>1.5?.96:.43,dist);","a=min(a,.91)*smoothstep(.11,vKind>1.5&&vKind<3.5?.96:vKind>3.5?1.2:.43,dist);")
    # the engine's own few big drops and puffs step back a little where the big spray takes over; dust the colour of our sand
    r("sand:[.8,.77,.7],dirt:","sand:[.8,.66,.46],dirt:")
