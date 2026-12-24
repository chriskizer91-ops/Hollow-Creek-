import base64
b64=lambda f:base64.b64encode(open('leaf/'+f,'rb').read()).decode()
def apply(r,S):
    # ---- the pictures
    r('{id:"hay",t:"HAY",m:[0.5607, 0.3336, 0.1237],scale:1,has:false,src:""}','{id:"litter",t:"HAY",m:[0.16,0.0899,0.0437],scale:2.5,has:true,src:"data:image/webp;base64,'+b64('litter.webp')+'"}')
    r('{id:"brick",t:"BRICK",m:[0.5, 0.5, 0.5],scale:1.2,has:false,src:""}','{id:"bark",t:"BRICK",m:[0.11,0.0868,0.0644],scale:1,has:true,src:"data:image/webp;base64,'+b64('bark.webp')+'"}')
    r('{id:"rock",t:"ROCK",m:[0.3459, 0.2001, 0.1369],scale:1.5,has:false,src:""}','{id:"rock",t:"ROCK",m:[0.2238,0.2019,0.1704],scale:3.4,has:true,src:"data:image/webp;base64,'+b64('rock.webp')+'"}')
    # ---- the woods' floor: fallen leaves
    r("  c=mix(c,vec3(.17,.105,.045),smoothstep(.6,.9,v2)*.3);c=mlGr(c,T_MUD,wp*1.3,.8);",
"""  c=mlGr(c,T_MUD,wp*1.3,.8);
  /* (HOLLOW CREEK) fallen leaves, deep in drifts, thin where it is wet or the wind has cleared it */
  {float dr=smoothstep(.16,.62,vn(wp*.31+2.)*.6+vn(wp*1.1+6.)*.4+.12-.22*moist);vec3 lf=mlT(T_HAY,wp);
    if(mlTf<.998){vec2 q=rot2(wp,.9)*1.37+3.1;vec3 l2=mlTx(vec3(q/TEXINFO[T_HAY].w,float(T_HAY)),rot2(mlDx,.9)*1.37/TEXINFO[T_HAY].w,rot2(mlDy,.9)*1.37/TEXINFO[T_HAY].w).rgb;lf=mix(lf,mix(l2,TEXINFO[T_HAY].rgb,mlTf),smoothstep(.35,.65,vn(wp*.23+9.)));}
    c=mix(c,lf*mix(1.05,.5,smoothstep(.35,.85,moist))*(.75+.4*v),dr);}""")
    # ---- rock where the ground is too steep to hold soil (the rim)
    r("        /* past where the trees are drawn, the woods show as their canopy: from the Heron the woods are woods */\n",
"""        {float rkK=smoothstep(.86,.73,Ng.y+.10*(vn(wp*.7)-.5));if(rkK>.003){vec3 an=abs(Ng);bool sx=an.x>an.z;vec2 ru=vec2(sx?Pw.z:Pw.x,Pw.y)/3.4,rx=vec2(sx?dPx.z:dPx.x,dPx.y)/3.4,ry=vec2(sx?dPy.z:dPy.x,dPy.y)/3.4;
          vec3 rc=mlTx(vec3(ru,float(T_ROCK)),rx,ry).rgb;rc*=(.30+.62*vn(ru*vec2(.7,2.1)+3.))*(.62+.5*vn(ru*vec2(2.3,7.)+1.7));float rh=dot(rc,vec3(.4)),rh2=dot(mlTx(vec3(ru+vec2(0.,.008),float(T_ROCK)),rx,ry).rgb,vec3(.4)),rh3=dot(mlTx(vec3(ru+vec2(.008,0.),float(T_ROCK)),rx,ry).rgb,vec3(.4));
          alb=mix(alb,mix(rc,vec3(.05,.07,.025),smoothstep(.55,.8,vn(wp*.6+4.)+.25*Ng.y-.1)*.6),rkK);cv*=1.-rkK;gG=mix(gG,vec2((rh-rh3)*5.,(rh-rh2)*5.),rkK*.8);}}
        /* past where the trees are drawn, the woods show as their canopy: from the Heron the woods are woods */
""")
    # ---- bark from its own picture; boulders (62) and fallen logs (63)
    r("      /* Bark. Deep, irregular vertical furrows, silver flecks higher up, lichen at the roots. */\n","""#if defined(MLSOIL)&&!defined(PROBE)
      if(vUV.x>.25){
        float sp=floor(vUV.x*.1);vec2 bu=vec2(vUV.x-sp*10.,vUV.y);vec3 bt=mlTx(vec3(bu,float(T_BRICK)),mlt1,mlt2).rgb;
        float bl=dot(bt,vec3(.36)),big2=vn(vec2(bu.x*.9,vL.y*.35)+sp*7.);
        if(dist<34.){float bk=1.-smoothstep(16.,34.,dist),b1=dot(mlTx(vec3(bu+vec2(.007,0.),float(T_BRICK)),mlt1,mlt2).rgb,vec3(.36)),b2=dot(mlTx(vec3(bu+vec2(0.,.007),float(T_BRICK)),mlt1,mlt2).rgb,vec3(.36));
          vec3 lT=dPx*mlt2.y-dPy*mlt1.y,lB=dPy*mlt1.x-dPx*mlt2.x;lT/=max(length(lT),1e-9);lB/=max(length(lB),1e-9);N=normalize(N+(lT*(bl-b1)+lB*(bl-b2))*(sp>1.5?3.5:11.)*bk);}
        if(sp>1.5)alb=mix(vec3(.19,.182,.165)*(.72+.4*big2),bt*1.5,.34)*(.8+.3*vn(vec2(bu.x*3.,vL.y*2.6)));
        else if(sp>.5)alb=bt*mix(vec3(1.25,.98,.82),vec3(1.95,1.12,.72),smoothstep(3.,11.,vL.y))*(.8+.4*big2);
        else alb=bt*vec3(1.12,1.06,1.)*(.75+.5*big2);
        float ms=smoothstep(.45,.8,big2+.35*N.x+.12)*sat(1.7-vL.y*.6);alb=mix(alb,vec3(.055,.085,.022)*(.6+bl*5.),ms*.85);
        ao=(.55+.45*sat(vL.y*.9))*(.6+.4*smoothstep(.0,.1,bl));spec=.03;ground=false;
      }else
#endif
      {
      /* Bark. Deep, irregular vertical furrows, silver flecks higher up, lichen at the roots. */
""")
    r("      ao=.58+.42*sat(vL.y*.84);spec=.03;ground=false;}\n","""      ao=.58+.42*sat(vL.y*.84);spec=.03;ground=false;}}
    else if(m==62||m==63){
      ground=false;spec=.04;shin=12.;vec3 an=abs(N);
#if defined(MLSOIL)&&!defined(PROBE)
      vec2 ru,rx,ry;int L=T_ROCK;
      if(m==62){ru=an.y>max(an.x,an.z)?Pw.xz:an.x>an.z?Pw.zy:Pw.xy;rx=an.y>max(an.x,an.z)?dPx.xz:an.x>an.z?dPx.zy:dPx.xy;ry=an.y>max(an.x,an.z)?dPy.xz:an.x>an.z?dPy.zy:dPy.xy;ru/=2.1;rx/=2.1;ry/=2.1;}
      else{vec2 ld=vC.rg*2.-1.;ru=vec2(Pw.y+dot(Pw.xz,vec2(-ld.y,ld.x)),dot(Pw.xz,ld))/vec2(.62,.95);rx=vec2(dPx.y+dot(dPx.xz,vec2(-ld.y,ld.x)),dot(dPx.xz,ld))/vec2(.62,.95);ry=vec2(dPy.y+dot(dPy.xz,vec2(-ld.y,ld.x)),dot(dPy.xz,ld))/vec2(.62,.95);L=T_BRICK;}
      vec3 rt=mlTx(vec3(ru,float(L)),rx,ry).rgb;float rl=dot(rt,vec3(.36));
      if(dist<30.){float r1=dot(mlTx(vec3(ru+vec2(.007,0.),float(L)),rx,ry).rgb,vec3(.36)),r2=dot(mlTx(vec3(ru+vec2(0.,.007),float(L)),rx,ry).rgb,vec3(.36));vec3 lT=dPx*ry.y-dPy*rx.y,lB=dPy*rx.x-dPx*ry.x;lT/=max(length(lT),1e-9);lB/=max(length(lB),1e-9);N=normalize(N+(lT*(rl-r1)+lB*(rl-r2))*7.*(1.-smoothstep(12.,30.,dist)));}
      alb=m==62?rt*(.34+.42*vC.r)*(.6+.7*vn(Pw.xz*2.3+Pw.y*1.7)):rt*vec3(.95,.86,.8);
      float ms=smoothstep(.42,.74,vn(Pw.xz*1.9+Pw.y)*.6+.55*Ng.y-.12+(m==63?vC.b*.25:0.));
      alb=mix(alb,vec3(.05,.082,.018)*(.55+rl*4.)*(.7+.6*vn(Pw.xz*21.)),ms*.92);
#else
      alb=vec3(.16,.145,.12);
#endif
    }
""")
    # ---- undergrowth from the leaf pictures: ferns with real fronds, young maple and beech, oak scrub
    r("    if(aMat==39.){\n      vec2 root=iA.xz+mat2(c,-s,s,c)*(aUV*iB.xz);","    if(aMat==39.||aMat>48.05&&aMat<48.15){\n      vec2 root=aMat>40.?iA.xz:iA.xz+mat2(c,-s,s,c)*(aUV*iB.xz);")
    r("    if(dist<6.&&ign(gl_FragCoord.xy,uFrame)>smoothstep(1.4,6.,dist))discard;","    if(dist<6.&&vMat<48.05&&ign(gl_FragCoord.xy,uFrame)>smoothstep(1.4,6.,dist))discard;")
    r("ao=(.5+.5*sat(.55*vN.y+.5))*(.6+.4*sat(vL.y/7.));}","ao=vMat>48.05?.45+.55*sat(vL.y*2.6):(.5+.5*sat(.55*vN.y+.5))*(.6+.4*sat(vL.y/7.));}")
    r("  return forms;}\n/* Each plot lives in one 5.12 m square","""  /* (HOLLOW CREEK) 3 again, and 7 to 9: cards of the leaf pictures (HC_ATLAS), bent along their length */
  const cards=(limit,make)=>{const p=[],n=[],c=[],uv=[],ix=[];
    make((P,az,el,w,h,k,droop,seg,flip,roll=0)=>{let e=el,Q=P.slice(),pv=null;for(let i=0;i<=seg;i++){const f=i/seg,ca=co(az),sa=si(az),s0=[-sa*co(roll),si(roll),ca*co(roll)],nn=[-ca*si(e),co(e),-sa*si(e)],row=[];
        for(const s of [-1,1]){const a=.55+.6*f;p.push(Q[0]+s0[0]*s*w*.5,Q[1]+s0[1]*s*w*.5,Q[2]+s0[2]*s*w*.5);n.push(nn[0]*.6+s0[0]*s*.3,nn[1]*.6+.6,nn[2]*.6+s0[2]*s*.3);c.push(a,a,a,0);const t=HC_TILE(k,.5+.5*s*flip*.985,.008+f*.984);uv.push(t[0],t[1]);row.push(p.length/3-1);}
        if(pv)ix.push(pv[0],pv[1],row[1],pv[0],row[1],row[0]);pv=row;Q=[Q[0]+ca*co(e)*h/seg,Q[1]+si(e)*h/seg,Q[2]+sa*co(e)*h/seg];e-=droop/seg;}});
    const mesh=makeMesh({pos:new Float32Array(p),nrm:new Float32Array(n),col:new Float32Array(c),mat:new Float32Array(p.length/3).fill(48.1),uv:new Float32Array(uv),idx:new Uint16Array(ix)});return {mesh,n:0,tris:ix.length/3,limit,data:new Float32Array(12*limit),hc:1};};
  forms[3]=cards(1700,K=>{for(let j=0;j<9;j++){const L=r(.5,.92);K([0,-.03,0],j*2.4+r(-.3,.3),r(.75,1.2),L*.46,L,11,r(1.1,1.75),6,j&1?1:-1,r(-.25,.25));}});
  const scrub=(t0,t1,H)=>cards(620,K=>{for(let q=0;q<4;q++){const a=q*1.7+r(-.4,.4),P=[co(a)*.07,-.05,si(a)*.07];K(P,a,r(1.15,1.45),H*.62,H,q&1?t0:t1,r(.1,.5),3,1,r(-.4,.4));}
    for(let q=0;q<8;q++){const a=q*2.4+r(-.3,.3),h=H*r(.12,.72);K([co(a)*.12*H,h,si(a)*.12*H],a,r(.15,.75),H*.5,H*r(.42,.6),q&1?t1:t0,r(.2,.9),2,q&1?-1:1,r(-.5,.5));}});
  forms.push(scrub(2,2,1.25),scrub(4,4,1.05),scrub(0,1,.8));
  return forms;}
/* Each plot lives in one 5.12 m square""")
    r("const floor=(g*1.62+.37*wood+sedge)","const floor=(g*1.62+.50*wood+sedge)")
    r("      else if(wood>.34&&rand()<.29+.33*wood){kind=3;R=.053;G=.148;D=.029;sz=.65+.68*scale;}",
      "      else if(wood>.3&&rand()<.55+.34*wood){const q=rand()+.55*(drift-.5);kind=q<.78?3:q<.88?7:q<.96?8:9;const b=.8+.5*rand();R=(kind===3?.060:.066)*b;G=(kind===3?.088:.086)*b;D=.030*b;sz=kind===3?.62+.62*scale:.6+.75*scale;w=sz;if(kind>3&&rand()<.08){R=.15*b;G=.085*b;D=.024;}}")
    r("  for(let i=shadow?6:0;i<(shadow?7:6);i++)if(P[i].n)drawMeshI(P[i].mesh);\n","""  if(!shadow){const pr=CUR.P,loc=pr.woodLoc||(pr.woodLoc=gl.getUniformLocation(CUR.p,'uRTa'));gl.activeTexture(gl.TEXTURE0+22);gl.bindTexture(gl.TEXTURE_2D,TREES.atlas);gl.activeTexture(gl.TEXTURE0);
    for(let i=0;i<P.length;i++)if(i!==6&&P[i].n&&!P[i].hc)drawMeshI(P[i].mesh);
    gl.uniform1i(loc,22);for(const b of P)if(b.hc&&b.n)drawMeshI(b.mesh);gl.uniform1i(loc,13);}
  else drawMeshI(P[6].mesh);
""")
    # ---- boulders and fallen logs (solid), chunk by chunk
    r("  {const hcG0=0;}\n","""
  {const G=8,zo={},hh=(x,z)=>sample(x,z,CRo).h,ICO=(()=>{const t=(1+Math.sqrt(5))/2,V=[[-1,t,0],[1,t,0],[-1,-t,0],[1,-t,0],[0,-1,t],[0,1,t],[0,-1,-t],[0,1,-t],[t,0,-1],[t,0,1],[-t,0,-1],[-t,0,1]].map(a=>{const l=Math.hypot(...a);return a.map(q=>q/l);});let F=[[0,11,5],[0,5,1],[0,1,7],[0,7,10],[0,10,11],[1,5,9],[5,11,4],[11,10,2],[10,7,6],[7,1,8],[3,9,4],[3,4,2],[3,2,6],[3,6,8],[3,8,9],[4,9,5],[2,4,11],[6,2,10],[8,6,7],[9,8,1]];
      for(let k=0;k<2;k++){const M={},mid=(a,b)=>{const K=a<b?a+'_'+b:b+'_'+a;if(M[K]===undefined){const p=[0,1,2].map(i=>V[a][i]+V[b][i]),l=Math.hypot(...p);V.push(p.map(q=>q/l));M[K]=V.length-1;}return M[K];};F=F.flatMap(([a,b,c])=>{const x=mid(a,b),y=mid(b,c),z=mid(c,a);return [[a,x,z],[b,y,x],[c,z,y],[x,y,z]];});}return {V,F};})();
    const boulder=(x,z,s,sd)=>{const y=hh(x,z)-s*.22,sq=.62+.3*hs(sd,3,922),ex=1+.5*hs(sd,4,922),a=hs(sd,5,922)*6.283,ca=Math.cos(a),sa=Math.sin(a),Q=ICO.V.map(([p,q,r])=>{let k=1+.55*(vn(p*1.3+sd*.37,q*1.3+r*1.7,923)-.5)+.3*(vn(p*3.1+sd,r*3.1+q*2.3,924)-.5);k=Math.min(k,1.0+.1*vn(p*2,r*2+sd,925));{const f=Math.round((p*.6+q+r*.3)*3.2+sd)/3.2,g=(p*.6+q+r*.3)-(f-sd/3.2);k*=1-.16*Math.abs(g)*3.2+.05*(vn(p*7+sd,q*7+r*5,929)-.5)*2;}const X=p*k*s*ex,Z=r*k*s;return [x+ca*X-sa*Z,y+q*k*s*sq,z+sa*X+ca*Z];}),
        N=Q.map(()=>[0,0,0]);for(const [i,j,k] of ICO.F){const A=Q[i],B=Q[j],C=Q[k],u=[B[0]-A[0],B[1]-A[1],B[2]-A[2]],w=[C[0]-A[0],C[1]-A[1],C[2]-A[2]],n=[u[1]*w[2]-u[2]*w[1],u[2]*w[0]-u[0]*w[2],u[0]*w[1]-u[1]*w[0]];for(const m of [i,j,k])for(let d=0;d<3;d++)N[m][d]+=n[d];}
      const tone=.35+.6*hs(sd,6,922),b0=PB.n;Q.forEach((p,i)=>{const l=Math.hypot(...N[i])||1;PB.v(p[0],p[1],p[2],N[i][0]/l,N[i][1]/l,N[i][2]/l,tone,tone,tone,0,62);});for(const [i,j,k] of ICO.F)PB.I.push(b0+i,b0+j,b0+k);
      if(s>.42)cols.push({t:'c',x,z,r:s*.8*Math.sqrt(ex),top:y+s*sq*.85});};
    const log=(x,z,a,L,r,sd)=>{const ca=Math.cos(a),sa=Math.sin(a),n=6,row=[];let mn=1e9;for(let i=0;i<=n;i++){const t=(i/n-.5)*L;if(mlZone(x+ca*t-ML_A.x,z+sa*t-ML_A.z,zo).trail<4.5||zo.wl>ML_NONE+1)return;}
      const h0=hh(x-ca*L/2,z-sa*L/2),h1=hh(x+ca*L/2,z+sa*L/2),hm=hh(x,z);if(Math.abs(h1-h0)>L*.35)return;const lift=Math.max(0,hm-(h0+h1)/2);
      for(let i=0;i<=n;i++){const f=i/n,t=(f-.5)*L,rr=r*(1-.45*f)*(1+.1*(vn(f*5,sd,926)-.5)),cy=h0+(h1-h0)*f+lift+rr*.62,R=[];for(let k=0;k<=10;k++){const q=k/10*6.283,c=Math.cos(q),s=Math.sin(q),nx=-sa*c,nz=ca*c;R.push(PB.v(x+ca*t+nx*rr,cy+s*rr,z+sa*t+nz*rr,nx,s,nz,.5+.5*ca,.5+.5*sa,hs(sd,7,927),0,63));}row.push(R);
        if(i<n)cols.push({t:'c',x:x+ca*(t+L/n/2),z:z+sa*(t+L/n/2),r:rr+.06,top:cy+rr});if(i<n)cols.push({t:'c',x:x+ca*t,z:z+sa*t,r:rr+.04,top:cy+rr});}
      for(let i=0;i<n;i++)for(let k=0;k<10;k++)PB.I.push(row[i][k],row[i][k+1],row[i+1][k+1],row[i][k],row[i+1][k+1],row[i+1][k]);
      for(const e of [0,n]){const t=(e/n-.5)*L,c0=row[e].map(q=>[PB.P[q*3]+PB.ox,PB.P[q*3+1],PB.P[q*3+2]+PB.oz]),cc=c0.slice(0,10).reduce((s,p)=>[s[0]+p[0]/10,s[1]+p[1]/10,s[2]+p[2]/10],[0,0,0]),sg=e?1:-1,m=PB.v(cc[0],cc[1],cc[2],ca*sg,0,sa*sg,.5,.5,0,0,63),rr=c0.map(p=>PB.v(p[0],p[1],p[2],ca*sg,0,sa*sg,.5,.5,0,0,63));for(let k=0;k<10;k++)PB.I.push(m,rr[k],rr[k+1]);}
      /* a broken limb or two */
      for(let q=0;q<2;q++){const f=.35+.4*hs(sd,q,928),t=(f-.5)*L,b=[x+ca*t,h0+(h1-h0)*f+lift+r*.8,z+sa*t],up=.5+.7*hs(sd,q,929),s=q?1:-1;PB.bar(b,[b[0]-sa*s*up*.7+ca*.3*up,b[1]+up*.8,b[2]+ca*s*up*.7+sa*.3*up],r*.16,[.5,.5,0],63);}};
    for(let gz=Math.floor(z0/G);gz*G<z1;gz++)for(let gx=Math.floor(x0/G);gx*G<x1;gx++){const x=(gx+.1+.8*hs(gx,gz,931))*G,z=(gz+.1+.8*hs(gx,gz,932))*G;if(!inC(x,z))continue;const u=x-ML_A.x,v=z-ML_A.z,rr=rbR(u,v);if(rr>1.75||ML_E(u,v)>ML_A.old)continue;
      mlZone(u,v,zo);const q=hs(gx,gz,933),sd=((gx*73856093)^(gz*19349663))&65535;if(zo.trail<6.5||zo.strip>.5||(Math.abs(u)<34&&v>560&&v<670))continue;for(const H of ML_HOLES)if(Math.hypot(u-H.u,v-H.v)<H.L+5){zo.trail=0;break;}if(zo.trail<6.5)continue;
      const creek=zo.dc<15&&zo.dc>3.2,rim=rr>1.38&&rr<1.6,p=rim?.62:creek?.34:zo.wood>.3?.055:.008;
      if(q<p){const s=(rim?.7+1.7*hs(gx,gz,934):creek?.28+.85*Math.pow(hs(gx,gz,934),1.8):.3+.8*Math.pow(hs(gx,gz,934),2));boulder(x,z,s,sd);
        /* smaller stones broken off round it */
        for(let k=0;k<3;k++){const a=hs(sd,k,935)*6.283,d=s*(1.15+.9*hs(sd,k,936));const xx=x+Math.cos(a)*d,zz=z+Math.sin(a)*d;if(inC(xx,zz)&&mlZone(xx-ML_A.x,zz-ML_A.z,zo).trail>5)boulder(xx,zz,s*(.16+.2*hs(sd,k,937)),sd+k*17+3);}}
      else if(zo.wl<ML_NONE+1&&zo.wood>.35&&rr<1.4&&hs(gx,gz,938)<.045)log(x,z,hs(gx,gz,939)*6.283,4+6*hs(gx,gz,940),.15+.2*hs(gx,gz,941),sd);}}
""")
    # ---- nothing floating in the world, fewer buttons
    r("function chalDraw(cam){","function chalDraw(cam){return 0;")
    r("lapStep(dt,t);runStep(dt,t);parkStep(dt,t);chalStep(dt,t,ev);}else if(!$('obj').hidden)","hcLap(dt,t);}else if(!$('obj').hidden)")
    r("function chalDraw(cam){return 0;","function hcLap(dt,t){}\nfunction chalDraw(cam){return 0;")
    r("#rcJobs[hidden]{display:none!important}","#rcJobs,#gfx,#res{display:none!important}")
    r("#mTabs [data-t=cool],#mTabs [data-t=runs],#tabDev,","#mTabs [data-t=cool],#mTabs [data-t=runs],#mTabs [data-t=chals],#mTabs [data-t=races],#tabDev,")
