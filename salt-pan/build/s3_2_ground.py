"""Step 3, part 2. What the wheels make of the new land: five new grounds (firm sand, salt crust, pan mud, the mud that glows, lagoon sand; the five old rows are not touched),
how a spot's layers become grounds, the surface each gives, their colours in the air and on the map, and the sea where the creek's old level was typed in."""
def apply(r,S):
    # ---------- the grounds
    r("        wet:{D:.025,max:.38,berm:.4,dig:.03,roost:14,fling:.5,dust:0,grip:1.08,slump:.6,spring:0,size:.6,c:3,phi:35}}};\n",
      """        wet:{D:.025,max:.38,berm:.4,dig:.03,roost:14,fling:.5,dust:0,grip:1.08,slump:.6,spring:0,size:.6,c:3,phi:35}},
  /* (Salt Pan) firm sand: the bed of the flats, the beach's wet edge, the sandbar, a worn track. It takes a print two fingers deep and no more */
  firm:{dry:{D:.014,max:.06,berm:.2,dig:.005,roost:12,fling:0,dust:.4,grip:1.05,slump:.05,spring:0,size:.4,c:12,phi:34},
        wet:{D:.018,max:.09,berm:.25,dig:.009,roost:12,fling:.5,dust:0,grip:1.06,slump:.3,spring:0,size:.5,c:5,phi:35}},
  /* salt crust: ruts of 3 cm at the most, the old salt's grip (mlGround gives it the surface 'strip') */
  crust:{dry:{D:.006,max:.03,berm:.1,dig:.0015,roost:6,fling:0,dust:.6,grip:1,slump:0,spring:0,size:.8,c:45,phi:28},
        wet:{D:.012,max:.03,berm:.15,dig:.003,roost:8,fling:.5,dust:0,grip:1,slump:0,spring:0,size:.8,c:25,phi:27}},
  /* pan mud: where the flats are deeper and along the channels. A hand deep, greasy, never bottomless */
  pan:{dry:{D:.02,max:.07,berm:.15,dig:.008,roost:8,fling:0,dust:1,grip:1,slump:.1,spring:0,size:.6,c:12,phi:30},
        wet:{D:.07,max:.22,berm:.3,dig:.018,roost:14,fling:1.4,dust:0,grip:.82,slump:.45,spring:0,size:1,c:3.5,phi:17}},
  /* lagoon sand: white and loose under deep water */
  lagoon:{dry:{D:.05,max:.2,berm:.4,dig:.015,roost:18,fling:0,dust:.45,grip:1,slump:.25,spring:0,size:.4,c:1,phi:33},
        wet:{D:.03,max:.18,berm:.35,dig:.02,roost:13,fling:.5,dust:0,grip:1.06,slump:.6,spring:0,size:.6,c:3,phi:34}}};
/* the mud that glows is pan mud with a mark on it: a truck feels no difference */
ML_SOIL.glow=ML_SOIL.pan;
""")
    r("ML_TYPES=['loam','clay','silt','peat','sand'];","ML_TYPES=['loam','clay','silt','peat','sand','firm','crust','pan','glow','lagoon'];")
    # ---------- a spot's layers into grounds
    s=S(); a=s.index("/* what's under a point: the soils' weights (loam is what's left), its moisture, the sod and the woods, the water */"); b=s.index("/* the soil's numbers where a tyre is: each soil's, dry to wet",a)
    r(s[a:b],"""/* what's under a point: how much of each ground, its moisture, the water's level. Six are kept in the layer: clay, silt, peat and sand (cM), salt
   crust (cG) and glowing mud (cWd); loam, the green ground, is what is left. The others follow from how the place lies to the sea:
   - silt at the sea's level is pan mud; the Soup's, up on the land, is the silt it always was;
   - sand under more than a quarter of a metre of water is lagoon sand; from there to the top of the beach it is firm;
     higher up it is loose, with as much firm sand in it as the Jump Dunes had loam (.56 to .44); on a worn track nearly all firm */
const MLW={};
function mlWeights(x,z,o){const M=MLS.NM,M2=M*M,fx=Math.max(0,Math.min(M-1.001,(x-MLS.x0)/MLS.CM-.5)),fz=Math.max(0,Math.min(M-1.001,(z-MLS.z0)/MLS.CM-.5)),i=fx|0,j=fz|0,ax=fx-i,az=fz-j,k=j*M+i;
  const g=(A,q)=>(A[q]+(A[q+1]-A[q])*ax+(A[q+M]-A[q])*az+(A[q]-A[q+1]-A[q+M]+A[q+M+1])*ax*az)/255;
  o.clay=g(MLS.cM,k);o.silt=g(MLS.cM,M2+k);o.peat=g(MLS.cM,2*M2+k);o.sand=g(MLS.cM,3*M2+k);o.crust=g(MLS.cG,k);o.glow=g(MLS.cWd,k);o.grass=0;o.wood=0;o.moist=g(MLS.cMo,k);o.wl=mlWL(x,z);
  const t=o.clay+o.silt+o.peat+o.sand+o.crust+o.glow;if(t>1){const f=1/t;o.clay*=f;o.silt*=f;o.peat*=f;o.sand*=f;o.crust*=f;o.glow*=f;}o.loam=Math.max(0,1-Math.min(1,t));
  const h=g(MLS.cB,k)*255,sea=Math.abs(o.wl)<.02,S=o.sand;o.firm=o.lagoon=o.pan=0;
  if(S>0){const deep=sea?sst(-.2,-.32,h):0,loose=sst(.25,.6,h)*(1-.85*g(MLS.cTr,k));o.lagoon=S*deep;o.sand=S*(1-deep)*.56*loose;o.firm=S-o.lagoon-o.sand;}
  if(sea&&o.silt>0){o.pan=o.silt*sst(.6,.3,h);o.silt-=o.pan;}
  return o;}
""")
    # ---------- the surface under a tyre
    r("wd=MLG.wl-y,soft=MLG.silt+MLG.peat+MLG.clay;\n  o.surf=wd>.2?'water':soft>.5&&MLG.moist>.45?'mud':MLG.sand>.5?'sand':MLG.grass>.5&&ch<130?'grass':ch>130?(MLG.moist>.55?'mud':'ruts'):MLG.moist<.3&&soft<.5?'dirt':'dirt';",
      "wd=MLG.wl-y,soft=MLG.silt+MLG.peat+MLG.clay+MLG.pan+MLG.glow;\n  o.surf=wd>.2?'water':soft>.5&&MLG.moist>.45?'mud':MLG.crust>.5?'strip':MLG.sand+MLG.firm+MLG.lagoon>.5?'sand':ch>130?(MLG.moist>.55?'mud':'ruts'):'dirt';")
    # ---------- the colours of what flies: white coral sand, pale crust, brown-grey pan mud; the drops are the sea's
    r("water:[.3,.25,.18]};\n","water:[.3,.25,.18],\n    firm:[.50,.45,.36],crust:[.58,.56,.52],pan:[.115,.10,.082],glow:[.115,.10,.082],lagoon:[.55,.50,.42],dustfirm:[.62,.57,.47],dustcrust:[.70,.68,.64],dustpan:[.45,.41,.35],dustglow:[.45,.41,.35],dustlagoon:[.62,.57,.47]};\n  MLS.col.sand=[.52,.46,.36];MLS.col.dustsand=[.64,.58,.47];\n")
    # ---------- the readout on the screen
    r("    const weights=MLS.cM;\n    const w=[weights[q],weights[n+q],weights[2*n+q],weights[3*n+q]];w.unshift(255-w[0]-w[1]-w[2]-w[3]);\n    soil=ML_TYPES[w.indexOf(Math.max(...w))];",
      "    const w=mlWeights(t.p[0],t.p[2],HC_SOILW);let best='loam';for(const k of ML_TYPES)if(w[k]>w[best])best=k;\n    soil=HC_SOILN[best];")
    r("function hcInfo(t,C){","/* what the grounds are called on the screen */\nconst HC_SOILW={},HC_SOILN={loam:'Earth',clay:'Red clay',silt:'Mangrove mud',peat:'Black peat',sand:'Loose sand',firm:'Firm sand',crust:'Salt crust',pan:'Pan mud',glow:'Blue mud',lagoon:'Lagoon sand'};\nfunction hcInfo(t,C){")
    # ---------- the current: only the channel runs now, as wide as its bed; it dies away past both mouths
    r("  lay(X.creek,1,0);lay(X.rivers[0],2,0);lay(X.rivers[1],2,5000);","  lay(X.creek,1,0);")
    r("      const w=creek?4+2*N(i/9,0,835):","      const w=creek?7+4*N(i/9,0,835):")
    r("      const speed=creek?.92-.115*(w-4):","      const speed=creek?.92-.06*(w-7):")
    r("      const mouth=creek?1:offset?","      const mouth=creek?sst(-900,-740,p[0])*sst(880,740,p[0]):offset?")
    r("if(stream.speed>0 && Math.abs(wl+.35)<.04){","if(stream.speed>0 && Math.abs(wl)<.04){")
    # ---------- the map: white sand, green land, dark mud, and the sea by its depth, as it looks from the air
    s=S(); a=s.index("function mlPaintMap(){"); b=s.index("  MLS.map=map;MLS.mapC=null;}",a)
    r(s[a:b],"""/* one dot of a map: the green ground first, then what lies over it: clay, mud, peat, sand, salt crust, glowing mud, the
   tracks; then the sea, d metres of it, as it looks from the air: light goes down through the water and up again; red is
   gone after half a metre, blue lasts */
function mlMapDot(d,cy,si,pe,sa,cr,gl,tr){const P=MLPM;P.r=94;P.g=118;P.b=74;
  P.m(cy,152,74,46);P.m(si,108,96,80);P.m(pe,46,40,36);P.m(sa,232,218,190);P.m(cr,238,232,226);P.m(gl,84,96,128);P.m(tr*.56,250,240,214);
  if(d>0){const q=Math.exp(-6*d),e=Math.exp(-1.35*d),f=Math.exp(-.42*d),o=1-q;P.r=P.r*q+18*o;P.g=P.g*e*(1-.22*o)+38*o;P.b=P.b*f*(1-.1*o)+44*o;}}
function mlPaintMap(){
  const M=MLS.NM,M2=M*M,map=new Uint32Array(M2),C=MLS.cM;
  for(let j=0;j<M;j++)for(let i=0;i<M;i++){const k=j*M+i,d=MLS.cW[k]-MLS.cB[k];
    mlMapDot(d,C[k]/255,C[M2+k]/255,C[2*M2+k]/255,C[3*M2+k]/255,MLS.cG[k]/255,MLS.cWd[k]/255,MLS.cTr[k]/255);
    /* hill shade on the land, the light from the north-west */
    const hx=MLS.cB[j*M+Math.min(M-1,i+1)]-MLS.cB[j*M+Math.max(0,i-1)],hz=MLS.cB[Math.min(M-1,j+1)*M+i]-MLS.cB[Math.max(0,j-1)*M+i],sh=d>0?1:Math.max(.72,Math.min(1.12,1+(hx+hz)*-.22));
    map[k]=pack(Math.min(255,MLPM.r*sh),Math.min(255,MLPM.g*sh),Math.min(255,MLPM.b*sh),255);}
""")
