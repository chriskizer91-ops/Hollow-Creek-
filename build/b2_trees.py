import base64
# stage 2: trees grown branch by branch, with real leaves
JS=r'''
/* HOLLOW CREEK: THE TREES. Five kinds (white oak, red maple, beech, two pines), each grown once: a trunk with a flare at its roots, limbs
   that leave it at their kind's own angle and curve up to the light, branches off those, twigs off those, and on the twigs the leaf
   pictures (HC_ATLAS: sixteen boughs and twigs drawn from real leaf shapes in 3D; the left half their colour, the right half which way each bit
   of leaf faces and how thin it is). l 0 near, 1 the middle distance (the same limbs, bigger sprays), 2 far (clumps) */
const HC_TILE=(k,fx,fy)=>[((k%4)+fx)/8,((k/4|0)+1-fy)/4];
function hcTree(v,l){
  const phone=GFX.level==='mobile'||GFX.level==='low',rn=mulberry(0x51a7+v*7919),r=(a,b)=>a+(b-a)*rn(),co=Math.cos,si=Math.sin;
  const pine=v>=3,hero=l===3,K=[
    {H:13.6,W:5.4,r0:.27,base:.25,n:16,e0:.05,e1:1.15,tile:[0,1],sp:12,ss:.54,far:8,card:2.05,cn:9,bark:0},
    {H:14.8,W:4.4,r0:.225,base:.23,n:17,e0:.30,e1:1.25,tile:[2,2],sp:13,ss:.47,far:8,card:1.9,cn:9,bark:2},
    {H:15.6,W:4.7,r0:.24,base:.19,n:19,e0:.12,e1:1.1,tile:[4,4],sp:14,ss:.42,far:9,card:1.85,cn:9,bark:2},
    {H:18.4,W:3.2,r0:.235,base:.36,n:22,e0:-.02,e1:.9,tile:[6,7],sp:15,ss:.4,far:10,card:1.3,cn:8,bark:1},
    {H:15.2,W:3.6,r0:.215,base:.17,n:24,e0:-.12,e1:.8,tile:[6,7],sp:15,ss:.4,far:10,card:1.3,cn:8,bark:1}][v];
  const p=[],n=[],c=[],m=[],u=[],ix=[];
  const V=(P,N,C,a,mt,U)=>{const L=Math.hypot(N[0],N[1],N[2])||1;p.push(P[0],P[1],P[2]);n.push(N[0]/L,N[1]/L,N[2]/L);c.push(C[0],C[1],C[2],a);m.push(mt);u.push(U[0],U[1]);return p.length/3-1;};
  const nz=a=>{const L=Math.hypot(a[0],a[1],a[2])||1;return [a[0]/L,a[1]/L,a[2]/L];},x3=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]],ad=(a,b,k)=>[a[0]+b[0]*k,a[1]+b[1]*k,a[2]+b[2]*k];
  /* a round branch along points Q ([p, radius] each) */
  const tube=(Q,sd,flare)=>{let pv=null,ln=0;const rep=Math.max(1,Math.round(TAU*Q[0][1]/.55));for(let i=0;i<Q.length;i++){if(i)ln+=Math.hypot(Q[i][0][0]-Q[i-1][0][0],Q[i][0][1]-Q[i-1][0][1],Q[i][0][2]-Q[i-1][0][2]);const a=Q[Math.max(0,i-1)][0],b=Q[Math.min(Q.length-1,i+1)][0],D=nz([b[0]-a[0],b[1]-a[1],b[2]-a[2]]),S=nz(Math.abs(D[1])>.93?x3(D,[1,0,0]):x3(D,[0,1,0])),T=x3(S,D),row=[];
      for(let k=0;k<=sd;k++){const an=k/sd*TAU,ca=co(an),sa=si(an),N=[S[0]*ca+T[0]*sa,S[1]*ca+T[1]*sa,S[2]*ca+T[2]*sa];let rr=Q[i][1];if(flare){const y=Q[i][0][1];rr*=1+.95*Math.exp(-Math.max(0,y+.12)*2.6)*(.62+.38*Math.max(0,si(an*2.5+v*1.7))+.25*co(an*4+v));}
        row.push(V(ad(Q[i][0],N,rr),N,[1,1,1],2,46,[K.bark*10+.5+rep*k/sd,ln/.9]));}
      if(pv)for(let k=0;k<sd;k++)ix.push(pv[k],row[k+1],row[k],pv[k],pv[k+1],row[k+1]);pv=row;}};
  /* where the crown's middle is, for how its leaves face the light and how deep in shade they are */
  const cy=K.H*(K.base+1)*.5+.4,ch=K.H*(1-K.base)*.5;
  const shade=P=>{const x=Math.hypot(P[0],P[2])/K.W,y=(P[1]-cy)/ch,q=Math.min(1,Math.hypot(x,y*.9));return (.42+.58*q*q)*(.8+.2*Math.max(-1,Math.min(1,y)));};
  /* a card of leaves: from P along D, w wide, h long; bent once along its length and drooping at its end */
  const card=(P,D,roll,w,h,k,flip,far)=>{const U=Math.abs(D[1])>.95?[1,0,0]:[0,1,0],S0=nz(x3(D,U)),N0=x3(S0,D),S=[S0[0]*co(roll)+N0[0]*si(roll),S0[1]*co(roll)+N0[1]*si(roll),S0[2]*co(roll)+N0[2]*si(roll)],Nc=x3(S,D),dr=pine?.05:.13,R=far?1:2;
    const br=r(.86,1.14);let pv=null;for(let i=0;i<=R;i++){const f=i/R,C=ad(P,D,h*f*.98),row=[];C[1]-=dr*h*f*f;
      for(const s of [-1,1]){const q=ad(C,S,s*w*.5),b=ad(q,Nc,far?0:-.1*w*Math.abs(s)*(1-f*.4)),out=nz([q[0]*.55,(q[1]-cy)*.42+.55,q[2]*.55]),a=shade(q)*br;
        row.push(V(b,[out[0]+S[0]*s*.35+Nc[0]*.3,out[1]+S[1]*s*.35+Nc[1]*.3,out[2]+S[2]*s*.35+Nc[2]*.3],[a,a,a],0,48,HC_TILE(k,.5+.5*s*flip*.985,.008+f*.984)));}
      if(pv)ix.push(pv[0],pv[1],row[1],pv[0],row[1],row[0]);pv=row;}};
  /* the trunk: not quite straight */
  const w1=r(0,6.28),w2=r(0,6.28),lean=r(.1,.34)*(pine?.5:1),at=h=>{const f=h/K.H;return [lean*si(f*3.1+w1)*f*1.6+.12*si(f*9+w2)*f,h,lean*co(f*2.7+w2)*f*1.6+.1*co(f*8+w1)*f];},rad=h=>K.r0*Math.pow(Math.max(.02,1-h/K.H),pine?.85:.72);
  {const Q=[],N=l===2?4:l===1?7:hero?22:14;for(let i=0;i<=N;i++){const f=i/N,h=-.35+(K.H*(l===2?.8:.97)+.35)*Math.pow(f,l===2?1:1.35);Q.push([at(Math.max(0,h)),rad(Math.max(0,h))]);Q[i][0][1]=h;}tube(Q,l===2?5:l===1?7:hero?20:phone?9:12,l!==2);}
  if(l===2){
    /* far: rafts of leaves on the ends of where the limbs would be */
    const N=(pine?17:24)+(phone?0:8);for(let i=0;i<N;i++){const f=(i+.5)/N,h=K.H*(K.base+.05+(1.0-K.base)*f),a=i*2.4+r(-.3,.3),w=K.W*hcCrown(K,pine,f)*(i%4===3?.18:.6),P0=at(h),s=(pine?3.1:4.4)*r(.82,1.15)*(phone?1.06:.94)*(pine?1.14-.52*f:1.1-.3*f);
      const C=[P0[0]+co(a)*w,h,P0[2]+si(a)*w],aa=a+(i%2?PI/2:0)+r(-.5,.5);
      card([C[0],C[1]-s*.5,C[2]],nz([co(aa+PI/2)*.14,1,si(aa+PI/2)*.14]),(i%2?0:PI/2)+r(-.4,.4),s*(pine?1.12:1.2),s,K.far,i&1?1:-1,true);}
    /* (and a few laid flat, so it has a roof from above and shade below) */
    if(!pine)for(let i=0;i<4;i++){const a=i*1.571+.6,h=K.H*(.5+.13*i),w=K.W*.42;card([co(a)*w-co(a)*2.2,h,si(a)*w-si(a)*2.2],nz([co(a),.22,si(a)]),0,4.8,4.4,K.far,1,true);}
  }else{
    const near=l!==1,nl=phone?Math.round(K.n*(near?.8:.7)):K.n;
    for(let i=0;i<nl;i++){
      /* (each limb from its own numbers, so the same limb stands in the same place in every version of the tree) */
      const q0=mulberry(9133+v*977+i*53),z=(a,b)=>a+(b-a)*q0(),f=(i+z(.1,.9))/nl,h=K.H*(K.base+(.97-K.base)*f),a=i*2.4+z(-.35,.35),e=K.e0+(K.e1-K.e0)*Math.pow(f,1.3)+z(-.1,.1),L=K.W*hcCrown(K,pine,f)*z(.84,1.12);if(L<.35)continue;
      const kinks=[0,1,2,3,4,5].map(()=>z(-.13,.13)),bz=mulberry(77+i*331+v*13),zb=(a,b)=>a+(b-a)*bz();
      /* the limb, curving up toward the light (a pine's sags, then lifts at its end) */
      const Q=[],seg=near?6:3,rb=Math.min(rad(h)*.62,.03+L*.021),pts=[];let P=at(h),el=e,az=a;
      for(let q=0;q<=seg;q++){const t=q/seg;Q.push([P.slice(),rb*Math.pow(1-t*.88,.9)]);pts.push([P.slice(),az,el]);if(q<seg){el+=(pine?(t<.5?-.05:.13):.1)*(6/seg)*.8;az+=near?kinks[q]:kinks[q*2]+kinks[q*2+1];P=ad(P,[co(el)*co(az),si(el),co(el)*si(az)],L/seg);}}
      tube(Q,hero?9:near?(phone?5:6):3);
      const on=t=>{const g=Math.min(seg-1e-3,t*seg),q=g|0,w=g-q,A=pts[q],B=pts[q+1];return {p:[lerp(A[0][0],B[0][0],w),lerp(A[0][1],B[0][1],w),lerp(A[0][2],B[0][2],w)],az:A[1],el:lerp(A[2],B[2],w)};};
      const nb=Math.max(2,Math.round(K.cn*Math.min(1.25,L/K.W+.22)*(phone&&near?.85:1)));
      for(let b=0;b<=nb;b++){const tip=b===nb,t=tip?1:.22+.74*(b+zb(.1,.7))/nb,o=on(t),sg=b%2?1:-1,ba=o.az+(tip?0:sg*zb(.55,1.05)),be=o.el+zb(-.22,.34)*(pine?.5:1),bl=(tip?.2:.42)*L*(1.15-.6*t)*zb(.8,1.2)+.22,D=[co(be)*co(ba),si(be),co(be)*si(ba)];
        if(!near&&b%2&&!tip)continue;
        const E=ad(o.p,D,bl);E[1]+=bl*.07;
        if(near)tube([[o.p,rb*.42*(1.1-.6*t)],[ad(ad(o.p,D,bl*.55),[0,1,0],-bl*.03),rb*.27*(1.1-.6*t)],[E,.007]],hero?5:phone?3:4);else tube([[o.p,rb*.4],[E,.012]],3);
        if(hero){
          /* the tree you can touch: twigs off every branch, and a sprig of real leaves every hand's breadth */
          const nt=Math.max(3,Math.round(3+bl*3.2));
          for(let q=0;q<nt;q++){const g=q===0?1:.18+.8*(q+r(-.3,.3))/nt,cp=ad(o.p,D,bl*g),s2=q%2?1:-1,ca=ba+(q===0?0:s2*r(.45,1.15)),ce=be*.6+r(-.35,.45)+.05,CD=nz([co(ce)*co(ca),si(ce),co(ce)*si(ca)]),tl=(pine?.42:.62)*r(.75,1.3),TE=ad(cp,CD,tl);TE[1]-=pine?-.05:.05;
            tube([[cp,.011],[TE,.004]],3);
            const ns=pine?7:9;for(let k=0;k<ns;k++){const u=k===0?1:.06+.92*(k+r(-.4,.4))/ns,sp=[lerp(cp[0],TE[0],u),lerp(cp[1],TE[1],u),lerp(cp[2],TE[2],u)],s3=k%2?1:-1,sa=ca+(k===0?r(-.3,.3):s3*r(.4,1.3)),se=ce+r(-.55,.5)+(pine?.25:-.06),SD=nz([co(se)*co(sa),si(se),co(se)*si(sa)]),w=K.ss*r(.74,1.2);
              card(sp,SD,(rn()<.75?r(-.55,.55):r(-1.5,1.5)),w,w,K.sp,rn()<.5?1:-1,true);}}
        }else{
          const S=near?K.card*(phone?1.08:1):K.card*1.42,cards=near?(phone?(pine?3:2):4):1;
          for(let q=0;q<cards;q++){const g=q===0?.86:near?.95-q*.24+r(-.06,.06):.42,cp=ad(o.p,D,bl*g),s2=q%2?1:-1,ca=ba+(q===0?r(-.2,.2):s2*r(.5,1.15)),ce=be*.6+r(-.3,.42)+(pine?.08:.05),CD=nz([co(ce)*co(ca),si(ce),co(ce)*si(ca)]),sz=S*r(.78,1.15)*(q===0?1:.86);
            card(ad(cp,CD,-sz*.42),CD,(pine?rn()<.6:rn()<.34)?r(-.5,.5):(rn()<.5?1:-1)*r(.65,1.57),sz*1.04,sz,K.tile[(b+q)%2],rn()<.5?1:-1,!near||phone&&q>0);}
        }
      }}
    /* the leader */
    for(let q=0;q<(near?6:3);q++){const a=q*2.1,P=at(K.H*(.9+.014*q)),s=K.card*(near?.8:1.05);card(ad(P,[0,1,0],-.3),nz([co(a)*.55,.9,si(a)*.55]),r(-1,1),s,s,K.tile[q%2],1,!near);}
  }
  const M=makeMesh({pos:new Float32Array(p),nrm:new Float32Array(n),col:new Float32Array(c),mat:new Float32Array(m),uv:new Float32Array(u),idx:new Uint32Array(ix)});M.tris=ix.length/3;return M;}
/* what grows under them: young beech and maple, holly, spicebush. 3 every twig, 0 near, 1 middle, 2 far (three crossed pictures) */
function hcBush(k,l){const phone=GFX.level==='mobile'||GFX.level==='low',rn=mulberry(4021+k*97+l),r=(a,b)=>a+(b-a)*rn(),co=Math.cos,si=Math.sin,p=[],n=[],c=[],m=[],u=[],ix=[];
  const T=[[2,2,13,8],[4,4,14,9]][k],H=[2.1,1.6][k],W=[1.25,1.35][k];
  const card=(P,az,el,w,h,t,roll,flip,seg)=>{let pv=null,Q=P.slice(),e=el;for(let i=0;i<=seg;i++){const f=i/seg,ca=co(az),sa=si(az),S=[-sa*co(roll)-ca*si(e)*si(roll),co(e)*si(roll),ca*co(roll)-sa*si(e)*si(roll)],row=[];
      for(const s of [-1,1]){const q=[Q[0]+S[0]*s*w/2,Q[1]+S[1]*s*w/2,Q[2]+S[2]*s*w/2],a=(.38+.62*Math.min(1,Math.max(0,q[1]/H)))*(.75+.25*Math.min(1,Math.hypot(q[0],q[2])/W)),N=[q[0]*.7+S[0]*s*.3,.7+q[1]*.3,q[2]*.7+S[2]*s*.3],L=Math.hypot(...N);p.push(...q);n.push(N[0]/L,N[1]/L,N[2]/L);c.push(a,a,a,0);m.push(48);const uv=HC_TILE(t,.5+.5*s*flip*.985,.008+f*.984);u.push(uv[0],uv[1]);row.push(p.length/3-1);}
      if(pv)ix.push(pv[0],pv[1],row[1],pv[0],row[1],row[0]);pv=row;Q=[Q[0]+ca*co(e)*h/seg,Q[1]+si(e)*h/seg,Q[2]+sa*co(e)*h/seg];e-=.35/seg;}};
  if(l===2){for(let i=0;i<3;i++)card([co(i*2.1)*.12,-.25,si(i*2.1)*.12],i*2.1,1.35,W*2.1,H*1.12,T[3],PI/2,i&1?1:-1,1);card([-W*.9,H*.55,0],0,.15,W*1.9,W*1.9,T[3],0,1,1);}
  else if(l===3){for(let i=0;i<34;i++){const a=i*2.4,f=(i+.5)/34,R=W*(.25+.75*Math.sqrt(f)),h=H*(1.02-.78*f*r(.5,1.1)),B=[co(a)*R*.25,h*.35,si(a)*R*.25];
      for(let j=0;j<13;j++){const g=(j+.6)/13,P=[lerp(B[0],co(a)*R,g),lerp(B[1],h,Math.sqrt(g)),lerp(B[2],si(a)*R,g)];card(P,a+(j%2?1:-1)*r(.3,1.4),r(-.35,.8),.36*r(.75,1.2),.38*r(.75,1.2),T[2],r(-.6,.6),j&1?1:-1,1);}}}
  else{const N=l?6:phone?9:16;for(let i=0;i<N;i++){const f=(i+.5)/N,a=i*2.4+r(-.3,.3),s=(l?1.55:1.2)*r(.8,1.15);card([co(a)*.12,H*(.02+.5*f),si(a)*.12],a,lerp(.35,1.35,f)+r(-.15,.15),s,s*1.1,T[i&1],(i%3?1:0)*r(.6,1.57)*(i&1?1:-1),i&1?1:-1,l?1:2);}}
  const M=makeMesh({pos:new Float32Array(p),nrm:new Float32Array(n),col:new Float32Array(c),mat:new Float32Array(m),uv:new Float32Array(u),idx:new Uint32Array(ix)});M.tris=ix.length/3;return M;}
/* prairie grass, a tussock at a time: k 0 tall with seed heads, 1 lower and fuller. It follows the ruts and lies down under the tyres (48.1, as the verges' plants do) */
function hcGrass(k,l){const phone=GFX.level==='mobile'||GFX.level==='low',rn=mulberry(771+k*31+l),r=(a,b)=>a+(b-a)*rn(),co=Math.cos,si=Math.sin,p=[],n=[],c=[],u=[],ix=[],T=[3,5][k],H=[1.12,1.10][k],W=[2.3,2.6][k];
  const card=(x,z,a,w,h,lean,seg,flip)=>{let pv=null;for(let i=0;i<=seg;i++){const f=i/seg,row=[],q=lean*f*f;for(const s of [-1,1]){p.push(x+co(a)*s*w/2-si(a)*q,-.04+h*f,z+si(a)*s*w/2+co(a)*q);const N=[-si(a)*.25+co(a)*s*.25,1,co(a)*.25+si(a)*s*.25],L=Math.hypot(...N);n.push(N[0]/L,N[1]/L,N[2]/L);const g=.86+.36*f,tn=l===2?[.92,.95,.80]:[1,1,1];c.push(g*tn[0],g*tn[1],g*tn[2],0);const t=HC_TILE(T,.5+.5*s*flip*.985,.008+f*.984);u.push(t[0],t[1]);row.push(p.length/3-1);}if(pv)ix.push(pv[0],pv[1],row[1],pv[0],row[1],row[0]);pv=row;}};
  if(l===3){ /* the laptop's, close by: every blade its own bent leaf, five triangles each, coloured from solid spots in the painted grass */
    const Pg=k?[[0.4523,0.2352],[0.7977,0.207],[0.3258,0.2602],[0.8383,0.1992],[0.2367,0.232]]:[[0.3023,0.2289],[0.6695,0.2008],[0.5023,0.2102]],Py=k?[[0.2758,0.2633],[0.3117,0.2055],[0.2383,0.318],[0.5695,0.1992],[0.5352,0.2289]]:[[0.3164,0.268],[0.3555,0.2117],[0.3945,0.2164],[0.257,0.2242],[0.6805,0.2305]],n0=GFX.level==='ultra'?170:125;
    for(let i=0;i<n0;i++){const stalk=!k&&i%14===0,a=i*2.39996+r(-.4,.4),d=(k?1.15:1.0)*Math.sqrt(rn()),h=H*(stalk?r(.92,1.12):r(.34,.86)*(1-.18*d)),lean=stalk?r(.05,.22):r(.10,.55)*(.7+.5*d),w=stalk?.0045:r(.007,.0135),fa=a+r(-.9,.9),ox=co(a)*d,oz=si(a)*d,dx=co(fa),dz=si(fa),tw=fa+1.571+r(-.5,.5),sx=co(tw),sz=si(tw),dry=rn()<(k?.24:.4)||stalk,C=dry?Py[(rn()*Py.length)|0]:Pg[(rn()*Pg.length)|0],t=HC_TILE(T,C[0],C[1]),br=r(.82,1.18);
      const F=[0,.38,.74,1],b0=p.length/3;for(let q=0;q<4;q++){const f=F[q],off=lean*Math.pow(f,1.9),y=h*(f-.16*lean*f*f)-.03,wd=w*(q===0?.8:q===1?1.05:q===2?.72:0),g=(.42+.72*f)*br;for(const s of q<3?[-1,1]:[0]){p.push(ox+dx*off+sx*s*wd,y,oz+dz*off+sz*s*wd);const N=[dx*.30+sx*s*.45,.9,dz*.30+sz*s*.45],L=Math.hypot(...N);n.push(N[0]/L,N[1]/L,N[2]/L);c.push(g,g,g,0);u.push(t[0],t[1]);}}
      ix.push(b0,b0+1,b0+3,b0,b0+3,b0+2,b0+2,b0+3,b0+5,b0+2,b0+5,b0+4,b0+4,b0+5,b0+6);
      if(stalk){const b1=p.length/3,e=[ox+dx*lean,h*(1-.16*lean)-.03,oz+dz*lean],t2=HC_TILE(T,.468,.4086);for(const [x,y,s] of [[0,-.13,0],[-.012,-.06,1],[.012,-.06,1],[0,.05,0]]){p.push(e[0]+sx*x+dx*y*.3,e[1]+y,e[2]+sz*x+dz*y*.3);n.push(dx*.4,.8,dz*.4);c.push(1.1,1.1,1.1,0);u.push(t2[0],t2[1]);}ix.push(b1,b1+1,b1+2,b1+1,b1+3,b1+2);}}
  }else{
  const N=l===0?(phone?4:6):l===1?3:2;for(let i=0;i<N;i++){const a=i*(l===2?1.571:2.4)+r(-.2,.2),d=l<1||l===3?r(.10,.55):l===1?.35:0,f=r(.82,1.12);card(co(i*2.4)*d,si(i*2.4)*d,a,W*f*(l===2?1.3:1),H*f*(l===2?.96:1),l===2?0:r(-.28,.28),l===2?1:l===1?1:2,i&1?1:-1);}}
  const M=makeMesh({pos:new Float32Array(p),nrm:new Float32Array(n),col:new Float32Array(c),mat:new Float32Array(p.length/3).fill(48.1),uv:new Float32Array(u),idx:new Uint32Array(ix)});M.tris=ix.length/3;return M;}
/* how wide the crown is, f of the way up it */
function hcCrown(K,pine,f){return pine?Math.pow(1-f,.72)*(.62+.38*Math.min(1,f*5)):Math.pow(Math.max(0,Math.sin(PI*Math.min(1,.17+f*.8))),.62);}
/* the leaf pictures' texture: each smaller copy keeps as much leaf as the one before (plain averaging thins leaves away with distance) */
const HC_ATLAS="data:image/webp;base64,@@ATLAS@@";
let HC_IMG=null;const HC_READY=(async()=>{try{const b=await(await fetch(HC_ATLAS)).blob();HC_IMG=await createImageBitmap(b,Object.assign({premultiplyAlpha:'none',colorSpaceConversion:'none'},GFX.level==='mobile'||GFX.level==='low'?{resizeWidth:2560,resizeHeight:1280,resizeQuality:'high'}:{}));}catch(e){try{const im=new Image();im.src=HC_ATLAS;await im.decode();HC_IMG=im;}catch(q){console.error('leaves',q);}}hcAtlasFill();})();
let HC_TX=null;
function hcAtlas(){const tx=HC_TX=gl.createTexture();gl.activeTexture(gl.TEXTURE0+22);gl.bindTexture(gl.TEXTURE_2D,tx);gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA8,1,1,0,gl.RGBA,gl.UNSIGNED_BYTE,new Uint8Array([120,128,100,255]));gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,gl.LINEAR);gl.activeTexture(gl.TEXTURE0);hcAtlasFill();return tx;}
function hcAtlasFill(){if(!HC_TX||!HC_IMG||HC_TX.done)return;HC_TX.done=1;const T=gl.TEXTURE_2D,W0=HC_IMG.width,H0=HC_IMG.height,half=false;
  gl.activeTexture(gl.TEXTURE0+22);gl.bindTexture(T,HC_TX);gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL,false);gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL,false);gl.pixelStorei(gl.UNPACK_COLORSPACE_CONVERSION_WEBGL,gl.NONE);
  gl.texImage2D(T,0,gl.RGBA8,gl.RGBA,gl.UNSIGNED_BYTE,HC_IMG);
  const fb=gl.createFramebuffer(),was=gl.getParameter(gl.FRAMEBUFFER_BINDING);gl.bindFramebuffer(gl.FRAMEBUFFER,fb);gl.framebufferTexture2D(gl.FRAMEBUFFER,gl.COLOR_ATTACHMENT0,T,HC_TX,0);
  let A=new Uint8Array(W0*H0*4),w=W0,h=H0,ok=gl.checkFramebufferStatus(gl.FRAMEBUFFER)===gl.FRAMEBUFFER_COMPLETE;if(ok)gl.readPixels(0,0,W0,H0,gl.RGBA,gl.UNSIGNED_BYTE,A);gl.bindFramebuffer(gl.FRAMEBUFFER,was);gl.deleteFramebuffer(fb);
  /* how much of each picture is leaf, at the cut the shader makes */
  const cover=(B,w,h,tx,ty,k)=>{const s=w/8|0,x0=tx*s,y0=ty*(h/4|0);let n=0;for(let y=0;y<s;y++)for(let x=0;x<s;x++)if(B[((y0+y)*w+x0+x)*4+3]*k>=102)n++;return n/(s*s);};
  const want=[];if(ok)for(let k=0;k<16;k++)want.push(cover(A,w,h,k%4,k/4|0,1));
  let lv=0;
  while(ok&&lv<6){const w2=w>>1,h2=h>>1,B=new Uint8Array(w2*h2*4);
    for(let y=0;y<h2;y++)for(let x=0;x<w2;x++){const i=(y*2*w+x*2)*4,j=i+4,k=i+w*4,q=k+4,o=(y*w2+x)*4,a=A[i+3],b=A[j+3],c=A[k+3],d=A[q+3],S=a+b+c+d;
      if(S>0){B[o]=(A[i]*a+A[j]*b+A[k]*c+A[q]*d)/S;B[o+1]=(A[i+1]*a+A[j+1]*b+A[k+1]*c+A[q+1]*d)/S;B[o+2]=(A[i+2]*a+A[j+2]*b+A[k+2]*c+A[q+2]*d)/S;}else{B[o]=A[i];B[o+1]=A[i+1];B[o+2]=A[i+2];}B[o+3]=S>>2;}
    lv++;const s=w2/8|0;for(let k=0;k<16;k++){let lo=.5,hi=6;for(let q=0;q<8;q++){const md=(lo+hi)/2;if(cover(B,w2,h2,k%4,k/4|0,md)<want[k])lo=md;else hi=md;}const g=1+((lo+hi)/2-1)*.45;
      for(const xo of [0,4])for(let y=0;y<s;y++)for(let x=0;x<s;x++){const o=(((k/4|0)*(h2/4|0)+y)*w2+(k%4+xo)*s+x)*4+3;B[o]=Math.min(255,B[o]*g);}}
    gl.texImage2D(T,lv,gl.RGBA8,w2,h2,0,gl.RGBA,gl.UNSIGNED_BYTE,B);A=B;w=w2;h=h2;}
  gl.texParameteri(T,gl.TEXTURE_WRAP_S,gl.CLAMP_TO_EDGE);gl.texParameteri(T,gl.TEXTURE_WRAP_T,gl.CLAMP_TO_EDGE);gl.texParameteri(T,gl.TEXTURE_MAG_FILTER,gl.LINEAR);
  if(ok){gl.texParameteri(T,gl.TEXTURE_MAX_LEVEL,lv);if(half)gl.texParameteri(T,gl.TEXTURE_BASE_LEVEL,1);}else gl.generateMipmap(T);
  gl.texParameteri(T,gl.TEXTURE_MIN_FILTER,gl.LINEAR_MIPMAP_LINEAR);{const e=gl.getExtension('EXT_texture_filter_anisotropic');if(e)gl.texParameterf(T,e.TEXTURE_MAX_ANISOTROPY_EXT,GFX.level==='mobile'?2:8);}
  gl.pixelStorei(gl.UNPACK_COLORSPACE_CONVERSION_WEBGL,gl.BROWSER_DEFAULT_WEBGL);gl.activeTexture(gl.TEXTURE0);}
'''
def apply(r,S):
    at=base64.b64encode(open('leaf/atlas3.webp','rb').read()).decode()
    r("/* how near a tree is drawn in full (beyond, its single lump): by graphics tier (55_gfx) */\n",JS.replace('@@ATLAS@@',at)+"/* how near a tree is drawn in full (beyond, its single lump): by graphics tier (55_gfx) */\n")
    r("for(let v=0;v<5;v++)out.push([grove(v,0),grove(v,1),grove(v,2)]);","for(let v=0;v<5;v++)out.push([hcTree(v,0),hcTree(v,1),hcTree(v,2),GFX.q.treeHero?hcTree(v,3):null]);")
    r("TREES.atlas=canopyTexture();","TREES.atlas=hcAtlas();")
    # the old add-on leaves for the nearest trees are not needed
    r("  if(!R||!cam||!WORLD.ready||DEVW.off.trees||RCLOOK.v!=='full'||!TREES.shapes)return;","  if(R>=0)return;")
    # shader: cut, colour, slope, thinness
    r("    if(sampleLeaf.a<mix(.425,.29,smoothstep(12.,92.,dist)))discard;\n    bough=sampleLeaf.rgb/max(sampleLeaf.a,.01);}",
      "    {vec2 lf=vec2(textureSize(uRTa,0));float fp=max(length(mlt1*lf),length(mlt2*lf));if(sampleLeaf.a<mix(.4,.20+.44*ign(gl_FragCoord.xy,uFrame),smoothstep(1.2,3.6,fp)))discard;}\n    bough=sampleLeaf.rgb;}")
    r("""      float gain=.22+1.63*bough.g,bright=bough.r-.4;
      alb*=vec3(1.+.69*bright,1.+bright*.085,1.-.5*bright)*gain;
      /* Curved leaf clusters keep their own distribution of normals. */
      N=normalize(vN+vec3(bough.g-.43,(bough.b-.5)*.95,(bough.r-.45)*1.18));
      if(dot(N,V)<0.)N=-N;Ng=N;
      spec=.042;shin=9.;trans=.41;ground=false;
      ao=(.54+.46*sat(.52*vN.y+.51))*(.65+.35*sat(vL.y/6.));
      emc=uSunCol*alb*(.018*sat(.64-dot(N,uSunDir)));}""",
"""      /* (HOLLOW CREEK) each leaf's own colour over the tree's, its own slope, and how much light comes through it */
      {float bl=dot(bough,vec3(.3333)),dp=vn(vL.xz*1.55+vL.y*1.2)*.58+vn(vL.xy*3.7+vL.z*2.6)*.42;bough*=mix(1.,clamp(bl/.45,.25,1.9),.45)*mix(.58,1.2,smoothstep(.3,.68,dp));}
      alb*=bough*2.05;
      vec3 lt=textureGrad(uRTa,vUV+vec2(.5,0.),mlt1,mlt2).rgb;vec2 ls=(lt.xy-.5)*2.;
      float dw=1.-.55*smoothstep(25.,120.,dist);
      vec3 lT=dPx*mlt2.y-dPy*mlt1.y,lB=dPy*mlt1.x-dPx*mlt2.x;lT/=max(length(lT),1e-9);lB/=max(length(lB),1e-9);
      N=normalize(normalize(vN)+(lT*ls.x-lB*ls.y)*1.2*dw);
      if(dot(N,V)<-.15)N=normalize(N-2.*dot(N,V)*V*.8);Ng=normalize(vN);
      spec=.016;shin=3.2;trans=.10+.42*lt.b;mlSpec=.12;ground=false;
      ao=(.5+.5*sat(.55*vN.y+.5))*(.6+.4*sat(vL.y/7.));}""")
    r("if(vWoody>47.5&&texture(uRTa,vBough).a<.38)discard;","if(vWoody>47.5){vec2 lf=fwidth(vBough)*vec2(textureSize(uRTa,0));if(texture(uRTa,vBough).a<mix(.4,.08+.8*fract(52.9829189*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715)))),smoothstep(.8,3.,max(lf.x,lf.y))))discard;}")

    # four sizes of tree: 3 is the one you can touch (laptop levels)
    r("L.cnt.push([0,0,0]);L.buf.push([new Float32Array(12*64),new Float32Array(12*256),new Float32Array(12*256)]);L.gb.push([gl.createBuffer(),gl.createBuffer(),gl.createBuffer()]);","L.cnt.push([0,0,0,0]);L.buf.push([new Float32Array(12*64),new Float32Array(12*256),new Float32Array(12*256),new Float32Array(12*64)]);L.gb.push([gl.createBuffer(),gl.createBuffer(),gl.createBuffer(),gl.createBuffer()]);")
    r("c[0]=0;c[1]=0;c[2]=0;}\n  const nn=TREE_NEAR*TREE_NEAR,nn0=nn*(budgetOn()?.112:.145);","c[0]=0;c[1]=0;c[2]=0;c[3]=0;}\n  const nn=TREE_NEAR*TREE_NEAR,nn0=GFX.q.treeFull*GFX.q.treeFull,nnH=id==='v'&&GFX.q.treeHero?GFX.q.treeHero*GFX.q.treeHero:-1;")
    r("l=nearOnly?2:d2<nn0?0:d2<nn?1:2,cn=L.cnt[v];","l=v>8?(id!=='v'?1:d2<hr2&&TREES.shapes[v][3]?3:d2<hr0?0:d2<hr1?1:2):nearOnly?2:d2<nnH&&TREES.shapes[v][3]?3:id!=='v'&&budgetOn()?(d2<1000?1:2):d2<nn0?0:d2<nn?1:2,cn=L.cnt[v];")
    r("for(let v=0;v<L.cnt.length;v++)for(let l=0;l<3;l++){const n=L.cnt[v][l];if(!n)continue;gl.bindBuffer","for(let v=0;v<L.cnt.length;v++)for(let l=0;l<4;l++){const n=L.cnt[v][l];if(!n)continue;gl.bindBuffer")
    r("for(let v=0;v<L.cnt.length;v++)for(let l=0;l<3;l++){const n=L.cnt[v][l];if(!n)continue;const m=","for(const l of HC_NEARFIRST)for(let v=0;v<L.cnt.length;v++){const n=L.cnt[v][l];if(!n)continue;const m=")
    # nearest woods first, so what stands behind a leaf already drawn is never coloured in
    r("  for(let i=0;i<CL.length;i++){const c=CL[i],T=c.st&&c.st.trees;if(!T||!T.length)continue;\n    const dx=bx0(c.x0,ctr[0]),dz=bx0(c.z0,ctr[2]);if(dx*dx+dz*dz>md)continue;\n    if(F&&!","  const CS=HC_CS;CS.length=0;for(let i=0;i<CL.length;i++){const c=CL[i];if(!c.st||!c.st.trees||!c.st.trees.length)continue;const dx=c.x0+CHK/2-ctr[0],dz=c.z0+CHK/2-ctr[2];c.hcD=dx*dx+dz*dz;CS.push(c);}CS.sort((a,b)=>a.hcD-b.hcD);\n  for(let i=0;i<CS.length;i++){const c=CS[i],T=c.st.trees;\n    const dx=bx0(c.x0,ctr[0]),dz=bx0(c.z0,ctr[2]);if(dx*dx+dz*dz>md)continue;\n    if(F&&!")
    r("function treeList(id,ctr,maxD,F,nearOnly){","const HC_CS=[],HC_NEARFIRST=[3,0,1,2];\nfunction treeList(id,ctr,maxD,F,nearOnly){")
    r("propD:420,treeNear:85, ","propD:420,treeNear:85,treeFull:32, ")
    r("propD:500,treeNear:95, ","propD:500,treeNear:150,treeFull:55, ")
    r("propD:560,treeNear:110,","propD:560,treeNear:240,treeFull:95,treeHero:30,")
    r("propD:680,treeNear:130,","propD:680,treeNear:320,treeFull:130,treeHero:40,")

    # the pictures on leaves and ground are read as sharply as the rebuilt picture can show them, not as softly as the smaller frame would
    r("vec4 sampleLeaf=textureGrad(uRTa,vUV,mlt1,mlt2);","vec4 sampleLeaf=textureGrad(uRTa,vUV,mlt1*.7,mlt2*.7);")
    r("vec2 mlt1=dFdx(vUV),mlt2=dFdy(vUV);mlDx=dPx.xz;mlDy=dPy.xz;","""
#ifdef MLPHONE
  const float mlSh=.6;
#else
  const float mlSh=.9;
#endif
  vec2 mlt1=dFdx(vUV)*mlSh,mlt2=dFdy(vUV)*mlSh;mlDx=dPx.xz*mlSh;mlDy=dPy.xz*mlSh;""")

    # what grows under the trees: shapes 7 and 8, planted with them
    r("  /* two palms (the town's, City Limits')","  const hcB=[0,1].map(k=>[hcBush(k,0),hcBush(k,1),hcBush(k,2),GFX.q.treeHero?hcBush(k,3):null]);\n  /* two palms (the town's, City Limits')")
    r("fronds(B,9,3.2,3);}),","fronds(B,9,3.2,3);}),",1)
    r("B.blob(top,2.6,.9,2.6,5,2);})]);}\n  return out;\n}","B.blob(top,2.6,.9,2.6,5,2);})]);}\n  out.push(...hcB,...[0,1].map(k=>[hcGrass(k,0),hcGrass(k,1),hcGrass(k,2),GFX.q.treeHero?hcGrass(k,3):null]));return out;\n}")
    r("const pine=v>=3&&v<5,palm=v>=5,tint=","const bush=v>=7,pine=v>=3&&v<5,palm=v>=5&&v<7,tint=")
    r("t=palm?[86,110,52]:pine?(v===3?[51,81,58]:[60,87,51]):tint<.032?[153,75,31]:tint<.113?[152,109,43]:tint<.27?[111,119,49]:tint<.49?[73,93,40]:tint<.77?[90,111,45]:[63,88,44]","t=palm?[86,110,52]:pine?(v===3?[70,94,58]:[78,102,54]):bush?(tint<.05?[140,96,44]:tint<.2?[104,110,48]:tint<.6?[70,90,42]:[60,80,42]):tint<.028?[146,74,36]:tint<.085?[146,106,46]:tint<.22?[108,113,50]:tint<.52?[72,90,42]:tint<.78?[86,104,46]:[62,84,44]")
    r("    cols.push({t:'c',x,z,r:palm?.32*sc:.35*sc+.15,top:","    if(!bush)cols.push({t:'c',x,z,r:palm?.32*sc:.35*sc+.15,top:")
    r("  if(ML)mlTrees(x0,z0,x1,z1,addTree);\n","""  if(ML){mlTrees(x0,z0,x1,z1,addTree);
    const G=3.6,zo={};for(let gz=Math.floor(z0/G);gz*G<z1;gz++)for(let gx=Math.floor(x0/G);gx*G<x1;gx++){const q=hs(gx,gz,951);if(q>.62)continue;const x=(gx+.05+.9*hs(gx,gz,952))*G,z=(gz+.05+.9*hs(gx,gz,953))*G;if(!inC(x,z))continue;const u=x-ML_A.x,v=z-ML_A.z;if(ML_E(u,v)>ML_A.old+ML_A.m||rbR(u,v)>2.05)continue;
      mlZone(u,v,zo);if(zo.trail<5.2||zo.wl>ML_NONE+1||zo.strip>.5||zo.jmp||zo.rock>.3||(Math.abs(u)<34&&v>560&&v<670))continue;const wd=Math.max(zo.wood,zo.dc>8&&zo.dc<30?.34:0,.05),cl=vn(u/17+3,v/17-5,6107);if(q>.62*wd*sst(.24,.62,cl)*.62||zo.sand>.3||zo.clay>.35||zo.moist>.9)continue;
      addTree(x,z,7+(hs(gx,gz,954)<.45?0:1),.5+.85*hs(gx,gz,955)*(.6+.6*cl),1);}}
  if(ML){const G=2.35,zo={};for(let gz=Math.floor(z0/G);gz*G<z1;gz++)for(let gx=Math.floor(x0/G);gx*G<x1;gx++){const x=(gx+.02+.96*hs(gx,gz,971))*G,z=(gz+.02+.96*hs(gx,gz,972))*G;if(!inC(x,z))continue;const u=x-ML_A.x,v=z-ML_A.z;if(ML_E(u,v)>ML_A.old-3)continue;
      mlZone(u,v,zo);if(zo.trail<2.6||zo.wl>zo.h-.04)continue;const dune=zo.sand>.5,g=dune?.10*sst(.62,.8,vn(u/19+4,v/19,6111)):zo.grass*(1-zo.wood*.7);const big=fbm(u/85+2,v/85-7,2,6109),q=hs(gx,gz,973);const gd=g*(.80+.35*sst(.3,.62,big));if(q>gd)continue;
      const gm=Math.max(0,Math.min(1,.15+1.05*(zo.moist-.22)+.9*(vn(u/38,v/38,6113)-.5))),br=1.0+.46*hs(gx,gz,974),tall=(.56+.80*Math.pow(hs(gx,gz,975),1.6))*(.78+.62*sst(.40,.66,big)),k=hs(gx,gz,976)<.30+.35*sst(.45,.7,big)?9:10;
      trees.push(x,ML_A.h0+zo.h,z,hs(gx,gz,977)*6.283,tall*(dune?.8:1.05),tall*(dune?.75:.92),tall*(dune?.8:1.05),k,(.315-.165*gm)*br,(.262-.075*gm)*br,(.105-.05*gm)*br,0);
}}
  {const hcG0=0;}
""")

    r("d2=ex*ex+ez*ez;if(d2>md)continue;\n      const v=T[o+7]|0,","d2=ex*ex+ez*ez;if(d2>md)continue;\n      const v=T[o+7]|0;if(v>8&&(id!=='v'&&!(id==='c0'&&gr0&&d2<900)||d2>gr2||gr3&&(o/12)%gr3))continue;const ")
    r("  const CS=HC_CS;CS.length=0;","  const hrw=budgetOn()||GFX.level==='low'||GFX.level==='medium',hrh=(GFX.q.treeHero||0)*1.6,hr2=hrh*hrh,hr0=hrw?200:4200,hr1=hrw?2300:13000,gr1=(GFX.q.grass||150)*HCSELF.k,gr2=gr1*gr1,gr0=!budgetOn(),gr3=GFX.level==='low'?2:0,grw=budgetOn()?1.0:gr3?1.05:.94;const CS=HC_CS;CS.length=0;")
    r("for(let q=3;q<12;q++)b[k+q]=T[o+q];}}","for(let q=3;q<12;q++)b[k+q]=T[o+q];if(v>8){b[k+7]=1;const f=Math.min(1,(1-Math.sqrt(d2)/gr1)*4),w=grw*(1+.75*Math.min(1,Math.sqrt(d2)/210));b[k+4]*=w;b[k+6]*=w;b[k+5]*=.35+.65*f;}}}")
    r("treeNear:150,treeFull:55, ","treeNear:150,treeFull:55,grass:320, "); r("treeNear:240,treeFull:95,treeHero:30,","treeNear:240,treeFull:95,treeHero:30,grass:430,"); r("treeNear:320,treeFull:130,treeHero:40,","treeNear:320,treeFull:130,treeHero:40,grass:520,")
