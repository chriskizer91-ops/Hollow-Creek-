"""Step 3, part 3. Everything that names a place or sends a truck to one: the camp, the start places, JUMP, the ten places to find, THINGS TO DO, the names on the
plate and on the maps, and the chart of the flats. The Climb, the Leap and the Summit go with the mountain; the pond's bank goes with the pond."""
def apply(r,S):
    def cut(a,b,new=''):
        """takes out everything from the text a up to the text b (b stays)"""
        s=S()
        if s.count(a)!=1: raise SystemExit(f's3_3: {s.count(a)} times: {a[:120]!r}')
        i=s.index(a); r(s[i:s.index(b,i+len(a))],new)

    # ---------- the camp: on the dry sand behind the south beach, the truck facing the sea
    r("const HOME=[WG.mlA.x,WG.mlA.z+630,1.571];","const HOME=[WG.mlA.x,WG.mlA.z+640,-1.1];")
    cut("  PLACES=[['garage',","}\n/* the name of the place the car is in */","  PLACES=[['trail','The Beach Camp',...HOME]];\n")
    r("  const L=WG.L,P=WG.PARK,K=WG.PKW,hx=WG.HWY_X,rz=z=>WG.offNS(0,z);\n  const A=WG.mlA;\n  PLACES=","  PLACES=")
    cut("const RC_STARTS=[{id:'trail'","function rcStartAt(){","""const RC_STARTS=[{id:'trail',name:'Beach Camp',at:()=>[HOME[0],HOME[1],HOME[2]]},{id:'jumps',name:'Palm Road',at:hcAt(640,-90,1.15)},{id:'mirror',name:'The Lagoon',at:hcAt(250,-150,.42)},{id:'dunes',name:'Jump Dunes',at:hcAt(372,440,0)},{id:'grass',name:'Open Flats',at:hcAt(0,900,-.98)},{id:'mud',name:'Mud Country',at:hcAt(-228,598,-2.78)}];
""")
    r("  /* (Redline County) where to start: downtown in your garage, the Trailhead, out on the salt, in the dunes */\n","  /* where to start */\n")

    # ---------- the speed test: the same three runs as ever, on the new ground
    s=S(); a=s.index("async function hcSpeedTest(quick){"); b=s.index("/* ---------- a slow frame rate at the lowest render scale",a); t=s[a:b]
    n=t.replace("'Rolling Grass","'Open Flats").replace("['mirror','The Mirror'],['jumps','Jump Dunes']","['mirror','The Lagoon'],['jumps','Palm Road']").replace("straight over the grass","straight out over the flats").replace("What it saves on the grass to go without","What it saves on the flats to go without")
    if n==t or 'Grass' in n: raise SystemExit('s3_3: the speed test')
    r(t,n)

    # ---------- the name plate
    cut("function placeName(x,z){","/* REDLINE COUNTY: THE SALT'S RECORD.","function placeName(x,z){return WG.mlPlace(x-WG.mlA.x,z-WG.mlA.z);}\n")
    # your best speed out on the flats, kept car by car (over 60 mph; said once you lift)
    cut("/* REDLINE COUNTY: THE SALT'S RECORD.","const RCSALT=","/* THE FLATS' RECORD. Your top speed out there is kept, per car, and said when you beat it (once you lift, so it is\n   said once, not all the way up) */\n")
    r("say('THE SALT: '+mph+' MPH · '","say('TOP SPEED ON THE FLATS: '+mph+' MPH · '")
    r("else say('SALT RUN: '+mph+' MPH (BEST '+old+')',2.6);","else say('FLAT OUT: '+mph+' MPH (BEST '+old+')',2.6);")

    # ---------- the mountain's games go; its soft landing after two seconds in the air stays (it is part of how the truck drives, and of the sky-yank)
    cut("""/* =====================================================================================
   REDLINE COUNTY 2: THE MOUNTAIN'S GAMES.""","/* THE FALL MADE LANDABLE","""/* the front door's one line of records: the best of any car */
function rcRecLine(){let m=0;for(const k in RCSALT.best)m=Math.max(m,RCSALT.best[k]);return m?'TOP SPEED '+m+' MPH':'';}
""")
    cut("/* the map's places beyond the high country (its THINGS TO DO list","function say(t,k=2.4,col){","""/* the places out on the flats, for JUMP and for THINGS TO DO */
function rcPlaces(){return WG.spFar.map(([name,u,v,yaw,brief])=>({name,u,v,yaw,exact:true,brief,kind:'water',big:2}));}
""")

    r("rcSaltTick(GAME.car);rcMtnTick(GAME.car,dt);}","rcSaltTick(GAME.car);}")
    r("+rcPlateMore(t);",";")
    r("if(!RCREC.leap&&GAME.time-(RCREC.landT||-9)>1)say('IN THE AIR '","say('IN THE AIR '")
    r("dune=surf==='dirt'&&t.p[2]>(RC_FXZ||(RC_FXZ=WG.rcX().zf+150)),col=dune?(t.p[1]>2300?FX_SNOW:FX_DUNE):FX_COL[surf]||FX_COL.dirt,","col=FX_COL[surf]||FX_COL.dirt,")
    r("const k0=dune?1.7:surf===","const k0=surf===")
    r("const FX_DUNE=[.8,.66,.45],FX_SNOW=[.88,.9,.95];let RC_FXZ=0;\n","")
    r("if(/^strip$/i.test(soil))soil='Salt';else if(/^sand$/i.test(soil))soil='Gypsum sand';else if(t.p[2]>WG.rcX().zf+200&&/^dirt$/i.test(soil))soil=t.p[1]>2300?'Snow':'Sand';","if(/^strip$/i.test(soil))soil='Salt crust';else if(/^sand$/i.test(soil))soil='Firm sand';else if(/^mud$/i.test(soil))soil='Pan mud';")

    # ---------- the lap and the ten places
    r("The Creek Loop is a lap of a little over a mile: across the line at the south end either way","The Channel Loop is a lap of a mile: across the line at the south end either way")
    cut("const HCF={L:[['trailhead'","  got:(()=>","""const HCF={L:[['camp','The Beach Camp',0,650,26],['jumps','The Jump Dunes',480,420,60],['lagoon','The Lagoon',360,-215,70],['pass','The Pass',652,-404,40],['sandbar','The Sandbar',-727,-222,40],['gumbo','Red Gumbo',-340,640,50],['soup','Chocolate Soup',-560,610,46],['bog','The Black Bog',40,-215,50],['pan','The Pan',-1500,900,500],['blue','The Blue Mud',260,1790,300]],
""")
    r("(q[0]!=='trailhead'||t.speed>1)","(q[0]!=='camp'||t.speed>1)")
    r("h:'Creek Loop'","h:'Channel Loop'",3)

    # ---------- JUMP: the lagoon's middle, and its beach for the guide's arrow
    r("const MLV_LAND={'THE LAKE':[250,-150,.42]};","const MLV_LAND={'THE LAGOON':[250,-150,.42]};")
    r("const MLV_IN={'THE LAKE':1};","const MLV_IN={'THE LAGOON':1,'THE SANDBAR':1,'THE GREAT BAY':1,'THE PASS':1,'THE LOWER FORD':1};")
    r("function mlvPlaces(){const A=WG.mlA,o=WG.mlPlaces.map(([name,u,v,kind,big])=>({name,u,v,kind,big}));","function mlvPlaces(){const A=WG.mlA,o=WG.mlPlaces.map(([name,u,v,kind,big])=>({name,u,v,kind,big})).concat(rcPlaces());")
    # room round a truck that is set down: the palms are asked for everywhere, not only where the woods were
    r(" const A=WG.mlA,u=x-A.x,v=z-A.z;\n if(u>720||v>655||v< -495||zone.dc>43&&(Math.abs(u+172)>90||Math.abs(v-556)>68))return true;\n","")

    # ---------- THINGS TO DO
    cut("const ML_POND_AT=","function mlmDo(){")
    r("function mlmDo(){const B=WG.mlBog,P=MLB_POST(),A=WG.mlA,T=WG.mlTrails,C=WG.mlClimb,","function mlmDo(){const B=WG.mlBog,P=MLB_POST(),A=WG.mlA,T=WG.mlTrails,")
    cut("  return [{name:'CREEK LOOP LAP',lap:1,","    {name:'RED GUMBO',u:-340","""  return [{name:'CHANNEL LOOP LAP',lap:1,u:l0[0],v:l0[1],yaw:Math.atan2(-(l1[1]-l0[1]),l1[0]-l0[0]),exact:true,brief:'THE CHANNEL LOOP: OVER THE LINE JUST AHEAD AND THE CLOCK RUNS. BOTH FORDS, ALL THE WAY ROUND, BACK OVER IT'},
    tr(9,3,'THE PALM ROAD','THE PALM ROAD: RIGHT ROUND THE ISLAND AND HOME, 2.7 MILES. HARD SAND AND TWO FORDS'),
    tr(10,0,'THE SANDBAR RUN','THE SANDBAR: A TRACK JUST UNDER THE WATER, OUT ACROSS THE BAY AND BACK. DEEP ON BOTH SIDES'),
    {name:'JUMP THE DUNES',u:430,v:470,yaw:0,exact:true,brief:'THE JUMP DUNES: FULL GAS EAST AND PICK A CREST'},
    {name:'THE LAGOON SHELF',u:250,v:-150,yaw:.42,exact:true,brief:'THE LAGOON: HUB DEEP ALONG THIS SIDE. FAR OUT IT DROPS TO 11 FT'},
""")
    r("""    tr(4,48,'EASY TRAIL','EASY: THE FIELD TRACK, EAST. KEEP MOVING THROUGH THE PUDDLES'),
    tr(0,4,'MEDIUM TRAIL','MEDIUM: THE CREEK LOOP, NORTH. THE FORDS STOP THE STOCK SUV'),
""","")
    cut("    Object.assign({name:'THE POND\\'S BANK'","    {name:'A RESCUE',rescue:1}")
    r("MLR.note='TOWED HOME TO THE TRAILHEAD'","MLR.note='TOWED HOME TO THE BEACH CAMP'")
    # the names in the notes on the screen
    r("ML_BUILD='Salt Pan · step 2'","ML_BUILD='Salt Pan · step 3'")

    # ---------- the maps: a mile, the island, and the chart of the flats, three miles across
    cut("/* =====================================================================================\n   REDLINE COUNTY 4: THE COUNTY ON THE MAP.","function mlMapFill(","""/* THE CHART OF THE FLATS: the big map's third view, three miles across. Painted once from the world's own ground, a dot
   every 16 m, the first time it is asked for, in the same colours as the island's own map */
const HC_OLDMARKS=false;/* (the older game's challenges and people are not in this one) */
const RCMAP={img:null,G:304,m:16,x0:-2432,z0:-2182};
function rcMapBuild(){const M=RCMAP,G=M.G,img=M.img=new Uint32Array(G*G),o={},T=WG.spTest;
  for(let j=0;j<G;j++){const z=M.z0+(j+.5)*M.m;for(let i=0;i<G;i++){let x=M.x0+(i+.5)*M.m;
    /* (the test strip is not on the chart) */
    if(z<T.v1+80&&Math.abs(x-T.u)<T.hw+90)x+=300;
    WG.mlZone(x,z,o);mlMapDot(o.wl-o.h,o.clay,o.silt,o.peat,o.sand,o.crust,o.glow,o.trail<4?.5:0);img[j*G+i]=pack(MLPM.r|0,MLPM.g|0,MLPM.b|0,255);}}}
function rcMapOut(x,z,out){const M=RCMAP;if(!M.img){try{rcMapBuild();}catch(e){console.error(e);M.img=new Uint32Array(M.G*M.G).fill(out);}}
  const i=Math.floor((x-M.x0)/M.m),j=Math.floor((z-M.z0)/M.m);return i<0||j<0||i>=M.G||j>=M.G?out:M.img[j*M.G+i];}
function rcChartLand(c,x0,y0,size,A,V){const M=RCMAP;if(!M.img)rcMapOut(0,0,0);
  if(!M.cv){const d=M.cv=document.createElement('canvas');d.width=d.height=M.G;d.getContext('2d').putImageData(new ImageData(new Uint8ClampedArray(M.img.buffer),M.G,M.G),0,0);}
  c.drawImage(M.cv,(A.x+V.cu-V.span/2-M.x0)/M.m,(A.z+V.cv-V.span/2-M.z0)/M.m,V.span/M.m,V.span/M.m,x0,y0,size,size);}
""")
    r("if(V.county){V.cu=1000-A.x;V.cv=4200-A.z;V.span=20000;}","if(V.county){V.cu=-A.x;V.cv=250-A.z;V.span=4860;}")
    r("return V.county?false:V.whole?!!p:","return V.county?p===2:V.whole?p===1||p===true:")
    r("?'CLOSE UP':V.whole?'COUNTY':'WHOLE MAP'","?'CLOSE UP':V.whole?'THE FLATS':'THE ISLAND'")
    r("V.county?'REDLINE COUNTY   /   12 MILES':V.whole?'REDLINE COUNTY   /   10,000 FT':'REDLINE COUNTY   /   5,000 FT'","V.county?'THE FLATS   /   3 MILES':V.whole?'THE ISLAND   /   1 MILE':'THE ISLAND   /   HALF A MILE'")
    r("  if(V.county)rcMapMarks(toM);else if(typeof mlvMap==='function')mlvMap(toM);}","  if(typeof mlvMap==='function')mlvMap(toM);}")
    r("  if(V.county)rcChartMarks(c,toM,sc);\n","")
    r("if(V.county)rcChartLand(c,x0,y0,size,A,V);","if(V.whole)rcChartLand(c,x0,y0,size,A,V);")   # (under the island's own map too: it reaches a little past it)
    # the island's own map: no airstrip on it; the tracks as pale sand, the sandbar's in the water's colour
    r("  const S=WG.mlStrip;c.fillStyle='#ac9ecc';c.fillRect(S.u0,S.v-4,S.u1-S.u0,8);\n  hcLine(c,S.u0,S.v,S.u1,S.v,'#454940',3);\n","")
    r("c.strokeStyle='#2b243cc7';c.lineWidth=11;c.stroke();\n    c.strokeStyle=tr.lap?'#72e3ef':'#a7e9f0';c.lineWidth=5.6;c.stroke();","c.strokeStyle='#4a3b2a99';c.lineWidth=tr.road?13:10;c.stroke();\n    c.strokeStyle=tr.bar?'#c9f3ee':tr.lap?'#ffd9a0':'#fff3d6';c.lineWidth=tr.road?8:5.6;c.stroke();")
    # the older game's note in its tools
    r("""    `City Limits' town in the middle, Highway 40 straight through it east and west, country out to about two miles, then the salt flats to the edge, ${WG.HALF*2/1609.34|0} miles across.`;""","    `The island in the middle, the flats round it, ${WG.HALF*2/1609.34|0} miles across.`;")
    # what told the mountain's place to whoever asked: nobody asks any more (the plants on the Dune did, until s2_4)
    if "WG.rcX()" not in S():
        cut("const RC_ZF=1e7;function rcX(){","\n"); r("RC_HX,rcX,","RC_HX,")
