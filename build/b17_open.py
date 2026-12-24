def apply(r,S):
    r("Redline County · Hollow Creek · 5","Redline County · Hollow Creek · 6")
    # ---- no little rocks and no logs hidden in the grass: only the big boulders of the far rim stay, and those are seen from a long way off
    r("p=rim?.62:creek?.34:zo.wood>.3?.055:.008;","p=rim?.40:0;")
    r("const s=(rim?.7+1.7*hs(gx,gz,934)","const s=(rim?1.5+1.3*hs(gx,gz,934)")
    r("for(let k=0;k<3;k++){const a=hs(sd,k,935)*6.283","for(let k=0;k<0;k++){const a=hs(sd,k,935)*6.283")
    r("hs(gx,gz,938)<.045)log(","hs(gx,gz,938)<0)log(")
    # the Great Dune: clean sand, no boulders, ledges or broken stone; no pebbles or dead wood on the sand and salt
    r("      if(pick>.003+.3*sst(.63,.8,field))continue;","      if(pick>-1)continue;")
    r("else if(kr<.97){kind=6;sc=.7+.9*size;R=Gc=Bc=.95+.2*tint;}\n      else{kind=4;sc=.5+.6*size;R=Gc=Bc=.85+.3*tint;}","else continue;")
    r("else if(kr<(open?.93:.88)){kind=4;sc=.6+.9*size;R=Gc=Bc=.85+.3*tint;}","else if(kr<(open?.93:.88))continue;")
    r("else{kind=6;sc=.7+.9*size;R=Gc=Bc=.9+.2*tint;}\n    const y=gy","else continue;\n    const y=gy")
    # ---- steadier on its wheels: smooth ground and a little steering no longer tip it over; a real wreck still tumbles
    r("    /* integrate */\n    const acc=this.acc;","""    if(!(P&&P.upright)&&typeof WG!=='undefined'&&WG.mlA&&!this.rt){
      /* HOLLOW CREEK 6: past about 6 degrees of lean against the ground under it, it is eased back; beyond about 55 it is on its own.
         In the air only the rate it is rolling at is calmed */
      let nx=0,ny=0,nz=0,nc=0;for(const h of W)if(h.contact){nx+=h.n[0];ny+=h.n[1];nz+=h.n[2];nc++;}
      const Fx=M[0],Fy=M[3],Fz=M[6],wr=w[0]*Fx+w[1]*Fy+w[2]*Fz;let tr=0;
      if(nc){const l=Math.hypot(nx,ny,nz)||1;nx/=l;ny/=l;nz/=l;
        if(U[0]*nx+U[1]*ny+U[2]*nz>.57){const roll=(U[1]*nz-U[2]*ny)*Fx+(U[2]*nx-U[0]*nz)*Fy+(U[0]*ny-U[1]*nx)*Fz,a=Math.abs(roll),ex=Math.max(0,a-.11);if(ex>0)tr=(Math.sign(roll)*ex*36-wr*Math.min(4.5,ex*45))*this.I[0];}
      }else if(U[1]>.45)tr=-wr*1.6*this.I[0];
      T[0]+=Fx*tr;T[1]+=Fy*tr;T[2]+=Fz*tr;
    }
    /* integrate */
    const acc=this.acc;""")
    # ---- the creek: a shallow dip with easy banks, not a trench; easier still where a trail goes through it
    r("  if(dc<hw+6&&hcV>.02){const k=Math.max(0,1-(dc/hw)**2);h=h+(Math.min(h,-1.0*k+.05*(1-k))-h)*sst(.05,.6,hcV);if(dc<hw*1.05&&hcV>.35)wl=ML_CL;}",
      "  if(dc<24&&hcV>.02){const fo=Math.max(sst(46,20,Math.hypot(u+24,v-150)),sst(46,20,Math.hypot(u-282,v+48))),hq=hw*(1.75+.75*fo),k0=Math.max(0,1-(dc/hq)**2),k=k0*k0*(3-2*k0)*.35+k0*k0*.65;h=h+(Math.min(h,-(.88-.36*fo)*k+.05*(1-k))-h)*sst(.05,.6,hcV);if(dc<hq&&hcV>.35)wl=ML_CL;}")
