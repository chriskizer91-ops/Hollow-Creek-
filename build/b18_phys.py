def apply(r,S):
    r("Redline County · Hollow Creek · 6","Redline County · Hollow Creek · 7")
    r("class Vehicle{\n","""/* =====================================================================================
   HOLLOW CREEK 7: THE TRUCK, BY THE BOOK (the soil and the engine are as they were).
   - every wheel has its own weight and rides on an air-filled tyre, between the ground and the spring: it can hop, hang and
     squash, and the body feels the spring, not the ground;
   - shock absorbers that are stiff for slow movements and give on hard hits, and bump stops that come in gently;
   - a tyre's side grip builds over the first couple of feet it rolls; on loose ground it needs a bigger slide to reach its
     best and then holds it, where on hard ground it peaks early and lets go;
   - brakes and engine push at the ground, so the whole weight shift is there, and the axle's own share goes to the outside tyre;
   - speeding up or stopping the wheels turns the truck the other way: in the air, gas lifts the nose and brakes drop it;
   - weight spread and grip like a real two and a half ton truck's
   ===================================================================================== */
const HC7L={strip:.12,salt:.12,concrete:0,asphalt:0,rock:.1,dirt:.5,trail:.4,grass:.5,gravel:.7,ruts:.8,mud:1,sand:1,water:.7},
  HC7M={strip:.69,salt:.69,concrete:.76,asphalt:.76,rock:.82,dirt:.78,trail:.78,grass:.77,gravel:.82,sand:.90,ruts:.96,mud:1,water:1},
  HC7T={mu:1,kPk:.1,aPk:.1,slide:1,slideW:1,loadSens:.3,fz0:5000};
function hc7Of(t){const c=t.c,big=c.R>.44,m=t.m;t.I[0]=m*(big?.47:.41);t.I[1]=m*(big?2.05:1.95);t.I[2]=m*(big?1.92:1.82);
  return {mu:big?104:66,kt:big?235e3:255e3,ct:big?900:700,sig:big?.62:.46};}
/* the shock absorber: stiff at first, then giving */
const hc7Fd=(xd,cb,cr)=>{const a=Math.abs(xd),c=xd>0?cb:cr,f=c*(a<.3?1.2*a:.36+.56*(a-.3));return xd>0?f:-f;};
/* one wheel for one step: the tyre below it, the spring and shock above it. x: how far up it sits in the body */
function hc7Wheel(wh,H,s,got,cg,dt,soft){
  if(!(wh.xs===wh.xs)||wh.xs===undefined||got&&Math.abs(cg-wh.xs)>.55){wh.xs=Math.max(0,Math.min(s.travel,cg-.025));wh.xd=0;wh.g0=cg;wh.gOk=got;}
  const c0=wh.gOk&&got?wh.g0:cg,cr=got?Math.max(-14,Math.min(14,(cg-c0)/dt)):0,h=dt/2,kt=H.kt*soft,trv=s.travel;let x=wh.xs,xd=wh.xd,Ft=0,Fs=0;const ex=(wh.arb7||0)+(wh.jk||0);
  for(let i=1;i<=2;i++){const d=got?c0+(cg-c0)*i*.5-x:-1;let ft=0;
    if(d>0){const q=d/.085;ft=Math.max(0,Math.min(1e5,kt*d*(1+.8*q*q)+H.ct*(cr-xd)));}
    let fs=wh.k*x+hc7Fd(xd,wh.cb,wh.cr);const b=x-.80*trv;if(b>0)fs+=wh.k*4.5*b*(1+b/.055)*(xd>0?1:.42)+Math.max(0,xd)*wh.cb*1.1;
    xd+=(ft-fs-ex)/H.mu*h;x+=xd*h;if(x<0){x=0;if(xd<0)xd=0;}else if(x>trv+.09){x=trv+.09;if(xd>0)xd=0;}
    Ft+=ft*.5;Fs+=fs*.5;}
  if(x===0&&Ft===0)Fs=Math.max(0,Fs);
  wh.xs=x;wh.xd=xd;wh.g0=cg;wh.gOk=got;wh.Fs7=Fs+(wh.arb7||0);return Ft;}
class Vehicle{
""")
    # ---- the springs
    r("    /* the springs: each wheel finds the ground under it */\n","""    const HC=!this.sim&&typeof WG!=='undefined'&&WG.mlA&&!this.rt&&!c.riderKg&&W.length===4?(this._h7||(this._h7=hc7Of(this))):null;
    if(HC)for(let ax=0;ax<2;ax++){const l=W[ax*2],q=W[ax*2+1],f=(ax?s.arbR:s.arbF)*((l.xs||0)-(q.xs||0)),k=c.rcH/((ax?c.trackR||c.trackF:c.trackF)/2);l.arb7=f;q.arb7=-f;l.jk=l.contact?(l.FyB||0)*k:0;q.jk=q.contact?-(q.FyB||0)*k:0;}
    /* the springs: each wheel finds the ground under it */
""")
    r("      if(got){wh.hint=hit.i;comp=s.rest-(hit.t-R);}\n","""      if(got){wh.hint=hit.i;comp=s.rest-(hit.t-R);}
      if(HC){wh.w07=wh.w;const v0=wh.xd||0,ft=hc7Wheel(wh,HC,s,got,got?comp:-1,dt,this.mlAir?.55:1);wh.comp=wh.xs;wh.len=s.rest-wh.xs;
        const sr=Math.max(0,wh.xd);wh.cv=Math.max(wh.cv||0,sr);if(wh.xs>s.travel*.97)wh.bot=Math.max(wh.bot||0,Math.max(sr,v0));
        if(!got||ft<=0){wh.contact=false;wh.Fz=0;wh.lp=0;wh.bp0=-1;continue;}
        wh.contact=true;nContact++;wh.Fz=ft*(wh.fade??1);wh.cp.set(hit.p);wh.n.set(hit.n);wh.surf=hit.surf;wh.off=hit.off||0;continue;}
""")
    r("    for(let ax=0;ax<2;ax++){const l=W[ax*2],r=W[ax*2+1],k=(ax?s.arbR:s.arbF)*(S?SIMDEV.arb:1)","    if(!HC)for(let ax=0;ax<2;ax++){const l=W[ax*2],r=W[ax*2+1],k=(ax?s.arbR:s.arbF)*(S?SIMDEV.arb:1)")
    # ---- the tyres
    r("      }else{\n      ti.Fz=wh.Fz;ti.kap=kap;ti.tanA=tanA;ti.mu=this._smu(wh,wh.surf)","""      }else if(HC){
        const L=HC7L[wh.surf]??.4,ty=wh.tyre,Q=HC7T,o=1-Math.exp(-(Math.abs(vl)+1.6)*dt/(HC.sig*(.75+.25*wh.Fz/ty.fz0)));
        wh.ta7=(wh.ta7||0)+(tanA-(wh.ta7||0))*o;
        Q.mu=ty.mu;Q.loadSens=ty.loadSens;Q.fz0=ty.fz0;Q.kPk=ty.kPk*(1+1.1*L);Q.aPk=ty.aPk*(1+.75*L);Q.slide=ty.slide+(.97-ty.slide)*L;Q.slideW=ty.slideW*(1+L);
        /* wet or deep ground keeps the grip the soil gives it; firm ground gives a truck tyre what it gives a truck tyre */
        const firm=wh.mlOn?1-sst(.02,.10,wh.mlZ||0):1,km=1-(1-(HC7M[wh.surf]??.8))*(wh.surf==='sand'?1:firm);
        ti.Fz=wh.Fz;ti.kap=kap;ti.tanA=wh.ta7;ti.mu=this._smu(wh,wh.surf)*wetMu*tg*km*(wh.front||!this.tune?1:this.tune.rear);tyreForce(Q,ti,TY);
        wh.Fx=TY.fx;wh.rr=(wh.surfRR?wh.surfRR[wh.surf]??.015:.012)*wh.Fz;wh.vd=(wh.surfDrag?wh.surfDrag[wh.surf]||0:0)*vl;wh.vd=.42*Math.tanh(wh.vd/.42)*wh.Fz;wh.Fy=TY.fy;wh.Kd=TY.dk*R/vn;
        wh.FyB=wh.Fy*(r[0]*M[2]+r[1]*M[5]+r[2]*M[8]);
      }else{
      ti.Fz=wh.Fz;ti.kap=kap;ti.tanA=tanA;ti.mu=this._smu(wh,wh.surf)""")
    r("if(!wh.contact){wh.Fx=wh.Fy=wh.Kd=wh.kap=","if(!wh.contact){wh.ta7=0;wh.FyB=0;wh.Fx=wh.Fy=wh.Kd=wh.kap=")
    # ---- where the forces go in
    r("      }else{\n      af[0]=U[0]*fz;af[1]=U[1]*fz;af[2]=U[2]*fz;this._apply(af,hp);","""      }else if(HC){
        if(wh.jk){const a=this._t2,j=wh.jk;a[0]=wh.hp[0];a[1]=wh.hp[1];a[2]=0;m3va(a,M,a);af[0]=U[0]*j;af[1]=U[1]*j;af[2]=U[2]*j;ap[0]=a[0]+p[0];ap[1]=a[1]+p[1];ap[2]=a[2]+p[2];this._apply(af,ap);}
        af[0]=f[0]*fx;af[1]=f[1]*fx;af[2]=f[2]*fx;this._apply(af,cp);
        af[0]=r[0]*fy;af[1]=r[1]*fy;af[2]=r[2]*fy;ap[0]=cp[0]+n[0]*rc;ap[1]=cp[1]+n[1]*rc;ap[2]=cp[2]+n[2]*rc;this._apply(af,ap);
      }else{
      af[0]=U[0]*fz;af[1]=U[1]*fz;af[2]=U[2]*fz;this._apply(af,hp);""")
    r("    for(let wi=0;wi<W.length;wi++){const wh=W[wi];if(!wh.contact)continue;\n      const hp=wh.hpW","""    if(HC){let Tw=0;for(let wi=0;wi<4;wi++){const wh=W[wi],F=wh.Fs7||0;af[0]=U[0]*F;af[1]=U[1]*F;af[2]=U[2]*F;this._apply(af,wh.hpW);Tw+=wh.Iw*(wh.w-(wh.w07??wh.w))/dt;}
      /* the wheels' spin, given and taken */
      Tw=clamp(Tw,-m*9,m*9);T[0]+=M[2]*Tw;T[1]+=M[5]*Tw;T[2]+=M[8]*Tw;}
    for(let wi=0;wi<W.length;wi++){const wh=W[wi];if(!wh.contact)continue;
      const hp=wh.hpW""")
    r("    for(const wh of this.wheels){wh.w=0;wh.dig=0;","    for(const wh of this.wheels){wh.xs=undefined;wh.xd=0;wh.ta7=0;wh.FyB=0;wh.w=0;wh.dig=0;")
    # ---- the quiet helper from 6: it now lets the truck lean as far as a real one before it steps in, and calms a tumbling nose in the air
    r("ex=Math.max(0,a-.11);","ex=Math.max(0,a-(HC?.155:.11));")
    r("}else if(U[1]>.45)tr=-wr*1.6*this.I[0];","}else if(U[1]>.45){tr=-wr*1.6*this.I[0];if(HC){const wp=w[0]*M[2]+w[1]*M[5]+w[2]*M[8],e=Math.max(0,Math.abs(wp)-.2)*Math.sign(wp),tp=-e*1.7*this.I[2];T[0]+=M[2]*tp;T[1]+=M[5]*tp;T[2]+=M[8]*tp;}}")
