/* =====================================================================================
   SALT PAN: THE FILM'S MODELS (Ultra). What stands in studio/models (*.spm.gz, made by the workshop, studio/shop.py) in place of the game's own truck and plants,
   on the film set only. Nothing here is read by the driving, nothing asks Math.random, and everything that moves goes by the take's own time: a picture made twice is the same.
     SET.film={truck:true,plants:true}   on and off, for comparison (at any time; both off before SET.ready: they are not even read, and come in at the first SET.open after they are switched on)
     MODELS.load()                        reads all files (the set does it by itself while it opens; what is missing is left out and the game's own is drawn)
     MODELS.front()                       how near to the lens the picture may begin (the set's near limit), from what stands there: 4 cm in the cabin, 30 cm in the open
     MODELS.S                             numbers to turn: dust (salt and dust on the truck), wiped, drops, amb, fine (how coarse a shape may be, in dots), melt (one step of it goes over into the next through the sub pictures; false: at once), shadeFine (the same in the shadow maps), skyFine (and in the small pictures of the sky's light close by), clod (how bright flying soil is), dots (truck and plants painted once a dot; false: piece by piece, the same picture, with reeds close by at twice the cost),
                                          reach (how far off the plants are the film's, metres), palms (how many of them at most)
     MODELS.info()                        what is loaded, how many triangles the last sub picture took
     MODELS.again('truck-body')           reads one file anew (the workshop has made a better one)
     MODELS.S.as=t=>...                   for tests: a truck in another pose (t with its own steer and wheels' len), nothing but the picture sees it
   How it goes: every part lies in the graphics card once, with thinner lists of triangles for things far off and for the shadow maps (made while loading: corners that fall
   into one small cell become one), cut into pieces of a hand to half a metre; of these only those in sight are drawn, each as fine as a dot of the picture needs it.
   A picture of three sub pictures or fewer (looking, setting the exposure) gets shapes five times coarser: judge a still with four or more.
   ===================================================================================== */
const MODELS=(()=>{
const S={ready:false,F:{},fine:1.4,melt:true,shadeFine:1.2,skyFine:7,most:14,dots:true,dust:.26,drops:1,wiped:.85,amb:[.75,1.05],lamp:.55,clod:.8,pic:{palms:2048,reeds:1024,mangrove:1024,small:512,flare:1024},reach:{palm:95,reed:13,mang:70,small:9,flare:42},palms:14,as:null,tris:0,shade:0,open:[0,0],draws:0,err:[],missing:[]};
const SRC=String.raw`@@FILM_GLSL@@`,VS=SRC.slice(SRC.indexOf('//@VS')+5,SRC.indexOf('//@GEO')),GEO=SRC.slice(SRC.indexOf('//@GEO')+6,SRC.indexOf('//@FS')),FS=SRC.slice(SRC.indexOf('//@FS')+5),HEAD=SRC.slice(0,SRC.indexOf('//@VS'));
const KIND={paint:0,metal:1,chrome:2,rubber:3,lens:4,lamp:5,glass:6,cloth:7,leather:8,skin:9,plastic:10,wood:11,leaf:12,bark:13,paper:14,stone:15,salt:16,sand:16,flame:17},BUMP={grain:1,leather:2,cast:3,brushed:4,weave:5,orange:6,fibre:7},LAMP={head:1,tail:2,brake:3,amber:4,reverse:5,roof:6,ditch:6};
const HANDS=/glove|shirt|skin|button/,STR=20,rest=()=>new Promise(r=>setTimeout(r,0));let G,P={},matT=null,matN=0,matD=new Float32Array(512*8*4),pieT=null,pieN=0,pieD=new Float32Array(256*64*4);
/* ---------- the files ---------- */
async function unpack(n){const b=await SET.file('models/'+n+'.spm.gz');return new Response(new Blob([b]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer();}
/* what a file says about itself, without reading all of it; null where there is none */
async function head(n){let b;try{b=await SET.file('models/'+n+'.spm.gz');}catch(e){return null;}if(!b||!b.byteLength)return null;const s=new Blob([b]).stream().pipeThrough(new DecompressionStream('gzip')).getReader(),L=[];let k=0,h=1e9;
  while(k<h+8){const {value,done}=await s.read();if(done)return null;L.push(value);k+=value.length;if(h===1e9&&k>=8){const a=new Uint8Array(await new Blob(L).arrayBuffer());h=new DataView(a.buffer).getUint32(4,true);}}
  s.cancel();return JSON.parse(new TextDecoder().decode(new Uint8Array(await new Blob(L).arrayBuffer(),8,h)));}
/* the materials' numbers, a row each (film.glsl says which is which) */
function rows(M,o){const r0=matN;for(const m of M){const a=matN++*32,D=matD,e=m.emit||[0,0,0],b=m.bump||{};if(matN>512)throw Error('too many materials');
  const n0=x=>+x||0;D.set([...m.color,KIND[m.kind]??10,n0(m.metal),m.rough??.6,m.spec??.5,n0(m.coat),m.coatRough??.03,n0(m.flake),n0(m.trans),n0(m.thin),e[0],e[1],e[2],m.lamp?LAMP[m.lamp]||0:m.kind==='lamp'?7:0,BUMP[b.type]||0,b.size||.001,b.depth||0,m.dust??1,-1,0,/^tyre(White|Letter)$/.test(m.name)?3:/hair|beard/.test(m.name)?5:0,HANDS.test(m.name)||LEAF.test(m.name)?1:0],a);
  if(o.pics&&m.tex&&m.tex.color){D[a+20]=o.pics.get(m.tex.color+'|'+(m.tex.bump||''))??-1;D[a+21]=m.tex.bump?(/leaf|reed_dry|yellow|grass/.test(m.name)?.0003:.002):0;}}
  return r0;}
/* its pictures: colour, and the relief as the fourth number, one layer for each pair */
async function pictures(n,M,size){const K=new Map();for(const m of M)if(m.tex&&m.tex.color){const k=m.tex.color+'|'+(m.tex.bump||'');if(!K.has(k))K.set(k,K.size);}if(!K.size)return null;
  const T=G.texture(size,size,'srgb8',{layers:K.size,mips:true,wrap:'repeat',aniso:8}),c=new OffscreenCanvas(size,size),x=c.getContext('2d',{willReadFrequently:true});x.imageSmoothingQuality='high';
  const get=async f=>{const b=await createImageBitmap(new Blob([await SET.file('models/'+f)]),{colorSpaceConversion:'none'});x.drawImage(b,0,0,size,size);b.close();return x.getImageData(0,0,size,size).data;};
  for(const [k,i] of K){const [a,b]=k.split('|');let q;try{q=await get(a);}catch(e){S.missing.push(a);q=new Uint8ClampedArray(size*size*4).fill(128);}if(b){try{const r=await get(b);for(let j=0;j<r.length;j+=4)q[j+3]=r[j];}catch(e){S.missing.push(b);}}
    gl.activeTexture(gl.TEXTURE0+15);gl.bindTexture(gl.TEXTURE_2D_ARRAY,T.t);gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL,false);gl.texSubImage3D(gl.TEXTURE_2D_ARRAY,0,0,0,i,size,size,1,gl.RGBA,gl.UNSIGNED_BYTE,new Uint8Array(q.buffer));await rest();}
  gl.activeTexture(gl.TEXTURE0+15);gl.bindTexture(gl.TEXTURE_2D_ARRAY,T.t);gl.generateMipmap(gl.TEXTURE_2D_ARRAY);gl.bindTexture(gl.TEXTURE_2D_ARRAY,null);T.K=K;return T;}
/* ---------- long leaves (palm, reed) ----------
   Their corners stand in rows across the leaf and the picture's numbers say which: v 0 at the foot, 1 at the tip, u across. A thinner one keeps a few of these rows, and of
   each its two edges, or its edges and its fold: a leaf stays a leaf down to four triangles. leaves() finds which corners hang together, rep() who stands in for whom */
const LEAF=/^(leaf_green|leaf_old|leaf_dead|reed_leaf|reed_dry)$/,HF=(()=>{const T=new Float32Array(65536);for(let i=0;i<65536;i++){const e=i>>10&31,m=i&1023,s=i>>15?-1:1;T[i]=e===0?s*m*2**-24:e===31?0:s*(1+m/1024)*2**(e-15);}return T;})();
function leaves(vb,I,nv,M){const is=M.map(m=>LEAF.test(m.name)),H=new Uint16Array(vb.buffer,vb.byteOffset,nv*10),p=new Int32Array(nv).fill(-1),up=i=>{while(p[i]!==i){p[i]=p[p[i]];i=p[i];}return i;};
  for(let i=0;i<nv;i++)if(is[vb[i*STR+6]])p[i]=i;for(let i=0;i<I.length;i+=3){if(p[I[i]]<0)continue;const a=up(I[i]),b=up(I[i+1]),c=up(I[i+2]);p[b]=a;p[c]=a;}
  /* (two halves of a leaf share no corner where the fold has two directions: each is thinned for itself, and their rows agree) */
  const lo=new Float32Array(nv).fill(1e9),hi=new Float32Array(nv).fill(-1e9),X=new Float32Array(nv),Y=new Float32Array(nv);for(let i=0;i<nv;i++)if(p[i]>=0){const a=up(i),u=HF[H[i*10+6]]*8;p[i]=a;X[i]=u;Y[i]=HF[H[i*10+7]];if(u<lo[a])lo[a]=u;if(u>hi[a])hi[a]=u;}
  for(let i=0;i<nv;i++)if(p[i]>=0){const a=p[i];X[i]=(X[i]-lo[a])/Math.max(hi[a]-lo[a],1e-4)*2-1;}
  return {at:p,rep(rep,rows,cols){const nr=rows.length,nc=cols.length,best=new Map(),near=(L,x)=>{let k=0,d=9;for(let j=0;j<L.length;j++){const e=Math.abs(L[j]-x);if(e<d){d=e;k=j;}}return k;};
    for(let i=0;i<nv;i++){if(p[i]<0)continue;const a=near(rows,Y[i]),b=near(cols,X[i]),k=p[i]*32+a*nc+b,c=Math.abs(rows[a]-Y[i])*2+Math.abs(cols[b]-X[i]),q=best.get(k);if(!q||c<q[0])best.set(k,[c,i]);rep[i]=k;}
    for(let i=0;i<nv;i++)if(p[i]>=0){const a=near(rows,Y[i]),b=near(cols,X[i]);rep[i]=best.get(p[i]*32+a*nc+b)[1];}}};}
/* glass: a pane is one piece, its two faces and its rim (what is smaller than a hand, the lamps' little lenses: those of a place together). of: which piece a corner belongs to, face: the way the largest of its faces looks */
function whole(U,B,I,nv,lens,sz){const p=new Int32Array(nv).fill(-1),up=i=>{while(p[i]!==i){p[i]=p[p[i]];i=p[i];}return i;},K=new Map();for(let i=0;i<nv;i++)if(lens[B[i*STR+6]]){const u=i*10,k=U[u]+U[u+1]*65536+U[u+2]*4294967296,j=K.get(k);if(j===undefined){K.set(k,i);p[i]=i;}else p[i]=j;}
  for(let i=0;i<I.length;i+=3){if(p[I[i]]<0)continue;const a=up(I[i]);p[up(I[i+1])]=a;p[up(I[i+2])]=a;}
  const s=sz.map(a=>a/65535),bx=new Map(),of=new Int32Array(nv).fill(-1);for(let i=0;i<nv;i++)if(p[i]>=0){const a=up(i);let b=bx.get(a);if(!b)bx.set(a,b=[1e9,1e9,1e9,-1e9,-1e9,-1e9,-1]);for(let e=0;e<3;e++){const v=U[i*10+e]*s[e];if(v<b[e])b[e]=v;if(v>b[e+3])b[e+3]=v;}}
  const ids=new Map();let n=0;for(const b of bx.values()){const m=Math.max(b[3]-b[0],b[4]-b[1],b[5]-b[2]);if(m>.12){b[6]=n++;continue;}const k=[0,1,2].map(e=>(b[e]+b[e+3])/.72|0).join();if(!ids.has(k))ids.set(k,n++);b[6]=ids.get(k);}
  for(let i=0;i<nv;i++)if(p[i]>=0)of[i]=bx.get(up(i))[6];const face=[],most=new Float32Array(n);for(let i=0;i<n;i++)face.push([0,1,0]);
  for(let i=0;i<I.length;i+=3){const c=of[I[i]];if(c<0)continue;const q=[0,1,2].map(k=>[0,1,2].map(e=>U[I[i+k]*10+e]*s[e])),w=cross(sub(q[1],q[0]),sub(q[2],q[0])),l=len(w);if(l>most[c]){most[c]=l;face[c]=w.map(a=>a/l);}}
  return {n,of,face};}
/* ---------- one part: thinner lists made, cut into pieces ----------
   o.lod the cells (m) of the thinner lists, o.cell the size of a piece, o.dir: what looks another of six ways is another piece (so what looks away is not drawn at all), o.turn: pieces of a ring about
   the axle instead of squares, o.solid the cells of a second set of lists in which only the shape counts, for the pictures that are nothing but distance. A piece's corners lie side by side in the
   card's memory, and each knows its piece (P.I): with one drawing for each part the card tells how many dots of every piece are seen */
const DIRS=[[0,1,0],[0,-1,0],[1,0,0],[-1,0,0],[0,0,1],[0,0,-1]],ROUND=24;
function part(name,vb,I,q,F,o){const nv=q.nv,U=new Uint16Array(vb.buffer,vb.byteOffset,nv*10),B=vb,sz=q.mx.map((a,i)=>Math.max(a-q.mn[i],1e-6)),lens=F.mats.map(m=>m.kind==='glass'||m.kind==='lens'),x0=sz.map(a=>a/65535);
  /* (of the corners in one cell the one with the largest triangle at it stands for the others: the flat of a door and not the rounding of its edge, or the door would shine like the rounding) */
  const big=new Float32Array(nv);{const x=x0;for(let i=0;i<I.length;i+=3){const a=I[i]*10,b=I[i+1]*10,c=I[i+2]*10,p=(U[b]-U[a])*x[0],q=(U[b+1]-U[a+1])*x[1],r=(U[b+2]-U[a+2])*x[2],u=(U[c]-U[a])*x[0],v=(U[c+1]-U[a+1])*x[1],w=(U[c+2]-U[a+2])*x[2],e=(q*w-r*v)**2+(r*u-p*w)**2+(p*v-q*u)**2;for(let k=0;k<3;k++)if(e>big[I[i+k]])big[I[i+k]]=e;}}
  /* which of the six ways a corner faces */
  const way=new Uint8Array(nv);for(let i=0,u=0;i<nv;i++,u+=10){const nx=(U[u+4]<<16>>16)/32767,nz=(U[u+5]<<16>>16)/32767,ax=Math.abs(nx),az=Math.abs(nz),ny=1-ax-az;way[i]=ny>.5?0:ny<-.5?1:ax>az?(nx>0?2:3):(nz>0?4:5);}
  const LF=o.leaf&&F.mats.some(m=>LEAF.test(m.name))?leaves(vb,I,nv,F.mats):null,lr=LF?new Uint32Array(nv):null,NO=0xffffffff,rep=new Uint32Array(nv),top=1<<Math.ceil(Math.log2(Math.min(nv,I.length)*1.6+2)),tab=new Int32Array(top),k1=new Uint32Array(nv),k2=new Uint32Array(nv),best=new Uint32Array(nv),seen=new Int32Array(top*2);
  /* (where two sheets meet at an edge there are two corners at one place, each with its own direction or material. Thinned each for itself they would go apart, by as much as a cell: a crack as wide as a dot
     along every fold, and the light from behind in it, dotted. So of each list it is also kept where its corners lie (W), and what lay at one place before lies at one place again) */
  const weld=!!o.weld,W=[],one=weld?(()=>{const m=(1<<Math.ceil(Math.log2(nv*1.6+2)))-1,t=new Int32Array(m+1).fill(-1),to=new Uint32Array(nv);for(let i=0,u=0;i<nv;i++,u+=10){let h=(Math.imul(U[u]|U[u+1]<<16,0x9E3779B1)^Math.imul(U[u+2]+1,0x85EBCA6B))>>>0;h=(h^h>>>15)&m;let j;while((j=t[h])>=0){const v=j*10;if(U[v]===U[u]&&U[v+1]===U[u+1]&&U[v+2]===U[u+2])break;h=h+1&m;}if(j<0)t[h]=j=i;to[i]=j;}return to;})():null;
  if(weld)W.push(I.map(i=>one[i]));
  const head=weld?new Int32Array(nv):null,up=i=>{while(rep[i]!==i)i=rep[i]=rep[rep[i]];return i;};
  /* a list with cells of c out of the list L0. bare: only the shape. w0: where its corners lie */
  const thin=(L0,c,lv,bare,w0)=>{const s0=x0[0]/c,s1=x0[1]/c,s2=x0[2]/c,mask=(1<<Math.ceil(Math.log2(Math.min(nv,L0.length)*1.6+2)))-1,turned=bare||(o.leaf||o.soft)&&c>.01,loose=bare||o.soft&&c>.05;tab.fill(-1,0,mask+1);rep.fill(NO);if(LF)LF.rep(lr,...o.leaf[lv]);
    for(let e=0;e<L0.length;e++){const i=L0[e];if(rep[i]!==NO||LF&&LF.at[i]>=0)continue;const u=(w0?w0[e]:i)*10,b=i*STR,ix=U[u]*s0|0,iy=U[u+1]*s1|0,iz=U[u+2]*s2|0;
      /* (corners that face quite different ways stay apart: an edge stays an edge) */
      const a=(ix|iy<<13|(turned?0:way[i])<<26)>>>0,d=(bare?iz:iz|B[b+6]<<16|(loose?0:B[b+7])<<24)>>>0;let h=(Math.imul(a,0x9E3779B1)^Math.imul(d,0x85EBCA6B))>>>0;h=(h^h>>>15)&mask;let j;while((j=tab[h])>=0&&(k1[j]!==a||k2[j]!==d))h=h+1&mask;if(j<0){tab[h]=i;k1[i]=a;k2[i]=d;rep[i]=i;best[i]=i;}else{rep[i]=j;if(big[i]>big[best[j]])best[j]=i;}}
    const L=new Uint32Array(L0.length),mk=mask*2+1;let n=0;seen.fill(-1,0,mk+1);const of=LF?i=>LF.at[i]>=0?lr[i]:best[rep[i]]:i=>best[rep[i]];
    if(w0){/* the corners that stand for others, and then those among them that must lie at one place: the place of the one with the largest triangle */
      const at=new Uint32Array(L0.length),go=new Uint32Array(L0.length),P=new Uint32Array(L0.length);for(let e=0;e<L0.length;e++){go[e]=of(L0[e]);at[e]=rep[L0[e]];}head.fill(-1);
      for(let e=0;e<L0.length;e++){const w=w0[e],a=up(at[e]),b=head[w];if(b<0){head[w]=a;continue;}const q=up(b);if(q!==a){if(big[best[a]]>big[best[q]]){rep[q]=a;}else rep[a]=q;}}
      for(let i=0;i<L0.length;i+=3){const a=go[i],b=go[i+1],d=go[i+2],x=one[best[up(at[i])]],y=one[best[up(at[i+1])]],z=one[best[up(at[i+2])]];if(x===y||y===z||x===z)continue;P[n]=x;L[n++]=a;P[n]=y;L[n++]=b;P[n]=z;L[n++]=d;}
      W.push(P.slice(0,n));return L.slice(0,n);}
    for(let i=0;i<L0.length;i+=3){const a=of(L0[i]),b=of(L0[i+1]),d=of(L0[i+2]);if(a===b||b===d||a===d)continue;
      /* (the same three corners are drawn once) */const p=Math.min(a,b,d),r=Math.max(a,b,d),m=a+b+d-p-r;let h=(Math.imul(p,0x9E3779B1)^Math.imul(m,0x85EBCA6B)^Math.imul(r,0xC2B2AE35))>>>0;h=(h^h>>>14)&mk;let t,dup=false;while((t=seen[h])>=0){const x=L[t],y=L[t+1],z=L[t+2],e=Math.min(x,y,z),g=Math.max(x,y,z);if(e===p&&g===r&&x+y+z-e-g===m){dup=true;break;}h=h+1&mk;}if(dup)continue;seen[h]=n;L[n++]=a;L[n++]=b;L[n++]=d;}
    return L.slice(0,n);};
  /* (made out of the thinnest list that has cells of a third or less: the same shape, and quicker by far. What is all shape needs no list of its own as long as it is that fine) */
  const lists=[I],from=c=>{let l=LF?0:o.lod.length;while(l>0&&!(o.lod[l-1]*3.2<=c&&lists[l]))l--;return lists[l];};o.lod.forEach((c,lv)=>{const L=from(c);lists.push(thin(L,c,lv,false,weld?W[lists.indexOf(L)]:null));});const NL=lists.length;let glassy=lens.some(Boolean);
  if(o.solid){const see=i=>lens[B[i*STR+6]];for(const c of o.solid){const A=from(c);let L=weld?W[lists.indexOf(A)]:A;if(glassy)L=L.filter((v,i)=>!see(A[i-i%3]));lists.push(thin(L,c,0,true));}}
  /* the pieces: which one each corner belongs to. A triangle goes with its last corner, that is the one whose number the card hands on */
  const g=o.turn?[Math.ceil(Math.max(-q.mn[0],q.mx[0])*1.06/o.cell),Math.max(1,Math.ceil(sz[2]/o.cell)),ROUND]:sz.map(a=>Math.max(1,Math.min(48,Math.ceil(a/o.cell)))),N0=g[0]*g[1]*g[2],gs=g.map(a=>a/65536),W6=o.dir?6:1,PN=glassy?whole(U,B,I,nv,lens,sz):null,raw=new Int32Array(N0*W6+(PN?PN.n:0)).fill(-1),at=new Uint32Array(nv);
  for(let i=0;i<nv;i++){if(PN&&PN.of[i]>=0){at[i]=N0*W6+PN.of[i];continue;}const u=i*10;let c;if(o.turn){const x=q.mn[0]+U[u]*x0[0],y=q.mn[1]+U[u+1]*x0[1];c=(Math.min(g[0]-1,Math.hypot(x,y)/o.cell|0)*g[1]+(U[u+2]*g[1]/65536|0))*ROUND+Math.min(ROUND-1,(Math.atan2(y,x)/(2*Math.PI)+.5)*ROUND|0);}else c=((U[u]*gs[0]|0)*g[1]+(U[u+1]*gs[1]|0))*g[2]+(U[u+2]*gs[2]|0);at[i]=o.dir?c*6+way[i]:c;}
  for(let l=0;l<NL;l++){const L=lists[l];for(let i=2;i<L.length;i+=3)raw[at[L[i]]]=0;}let N=0,nb=0;for(let i=0;i<raw.length;i++){if(i===N0*W6)nb=N;if(!raw[i])raw[i]=N++;}if(!PN||!PN.n)nb=N;if(N>65535)throw Error(name+': too many pieces');
  const p={name,mn:q.mn,mx:q.mx,sz,N,nb,NL,lod:o.lod,row:F.row,pie:0,pic:F.pic,see:N>nb,BX:new Float32Array(N*6),rg:new Uint32Array(N*NL*2),whole:new Uint32Array(NL*2),way:o.dir?new Uint8Array(N):null,ch:[],n:lists.slice(0,NL).map(l=>l.length/3)};for(let i=0;i<N;i++)for(let e=0;e<3;e++){p.BX[i*6+e]=1e9;p.BX[i*6+3+e]=-1e9;}
  if(o.turn){p.ring=new Uint16Array(N);p.arc=new Uint8Array(N);p.rings=g[0]*g[1];}
  raw.forEach((n,r)=>{if(n<0||r>=N0*W6)return;const c=o.dir?r/6|0:r;if(o.dir)p.way[n]=r%6;if(o.turn){p.ring[n]=c/ROUND|0;p.arc[n]=c%ROUND;}});
  const total=lists.reduce((a,l)=>a+l.length,0),out=new Uint32Array(total);let put=0;const BX=p.BX;
  /* (a corner that no longer lies where it lay is one more: what it is made of from ma, its place from mp) */
  let ma=new Uint32Array(1<<16),mp=new Uint32Array(1<<16),nm=0;const mine_=weld?new Int32Array(nv):null;
  for(let l=0;l<NL;l++){const L=lists[l],wl=weld&&l?W[l]:null,n=new Uint32Array(N+1),t=new Uint16Array(L.length/3);if(wl)mine_.fill(-1);for(let i=2,j=0;i<L.length;i+=3,j++){const c=t[j]=raw[at[L[i]]];n[c+1]+=3;}for(let c=0;c<N;c++)n[c+1]+=n[c];const m=n.slice();
    for(let i=0,j=0;i<L.length;i+=3,j++){const c=t[j],d=put+m[c],b=c*6;m[c]+=3;for(let k=0;k<3;k++){let v=L[i+k],u=v*10;if(wl){u=wl[i+k]*10;if(one[v]!==wl[i+k]){let j=mine_[v];if(j<0){if(nm===ma.length){const x=new Uint32Array(nm*2),y=new Uint32Array(nm*2);x.set(ma);y.set(mp);ma=x;mp=y;}ma[nm]=v;mp[nm]=wl[i+k];j=mine_[v]=nm++;}v=nv+j;}}out[d+k]=v;for(let e=0;e<3;e++){const w=U[u+e];if(w<BX[b+e])BX[b+e]=w;if(w>BX[b+3+e])BX[b+3+e]=w;}}}
    for(let c=0;c<N;c++){p.rg[(c*NL+l)*2]=put+n[c];p.rg[(c*NL+l)*2+1]=n[c+1]-n[c];}p.whole[l*2]=put;p.whole[l*2+1]=n[nb];put+=L.length;lists[l]=null;if(weld)W[l]=null;}
  for(let i=0;i<N*6;i++)BX[i]=q.mn[i%3]+BX[i]*x0[i%3];
  /* all that is only shape: the lists for the maps of the sun and the sky, in pieces of half a metre */
  if(o.solid){const c=.5,h=sz.map(a=>Math.max(1,Math.ceil(a/c))),M=h[0]*h[1]*h[2],D={N:M,nb:M,NL:o.solid.length,lod:o.solid.slice(1),BX:new Float32Array(M*6),rg:new Uint32Array(M*o.solid.length*2)};for(let i=0;i<M;i++)for(let e=0;e<3;e++){D.BX[i*6+e]=1e9;D.BX[i*6+3+e]=-1e9;}
    for(let l=0;l<D.NL;l++){const L=lists[NL+l],n=new Uint32Array(M+1),of=v=>((U[v*10]/65536*h[0]|0)*h[1]+(U[v*10+1]/65536*h[1]|0))*h[2]+(U[v*10+2]/65536*h[2]|0);for(let i=2;i<L.length;i+=3)n[of(L[i])+1]+=3;for(let c=0;c<M;c++)n[c+1]+=n[c];const m=n.slice();
      for(let i=0;i<L.length;i+=3){const c=of(L[i+2]),d=put+m[c],b=c*6;m[c]+=3;for(let k=0;k<3;k++){const v=L[i+k];out[d+k]=v;for(let e=0;e<3;e++){const w=q.mn[e]+U[v*10+e]*x0[e];if(w<D.BX[b+e])D.BX[b+e]=w;if(w>D.BX[b+3+e])D.BX[b+3+e]=w;}}}
      for(let c=0;c<M;c++){D.rg[(c*D.NL+l)*2]=put+n[c];D.rg[(c*D.NL+l)*2+1]=n[c+1]-n[c];}put+=L.length;}p.bare=D;}
  /* the corners in the order they are first asked for */
  const V0=new Uint32Array(vb.buffer,vb.byteOffset,nv*5),V1=new Uint32Array((nv+nm)*5),V2=new Uint16Array(V1.buffer),to=nm?new Uint32Array(nv+nm).fill(NO):rep.fill(NO);let nn=0;for(let i=0;i<total;i++){const v=out[i];let w=to[v];if(w===NO){w=to[v]=nn++;const q=v<nv?v:ma[v-nv],a=q*5,b=w*5;V1[b]=V0[a];V1[b+1]=V0[a+1];V1[b+2]=V0[a+2];V1[b+3]=V0[a+3];V1[b+4]=V0[a+4];if(v>=nv){const e=mp[v-nv]*10,f=w*10;V2[f]=U[e];V2[f+1]=U[e+1];V2[f+2]=U[e+2];}V2[w*10+9]=raw[at[q]];}out[i]=w;}
  /* (which way a pane looks out of the truck: across its flattest side, away from the middle of the cabin) */
  if(PN)raw.forEach((n,r)=>{if(n<0||r<N0*W6)return;const w=PN.face[r-N0*W6],m=[0,1,2].map(i=>(BX[n*6+i]+BX[n*6+3+i])/2),v=[m[0]+.7,m[1]-1.2,m[2]];p.ch.push({i:n,m,out:w[0]*v[0]+w[1]*v[1]+w[2]*v[2]<0?w.map(a=>-a):w});});
  const vao=p.vao=gl.createVertexArray(),b=p.b=gl.createBuffer(),ib=p.ib=gl.createBuffer();gl.bindVertexArray(vao);gl.bindBuffer(gl.ARRAY_BUFFER,b);gl.bufferData(gl.ARRAY_BUFFER,V1.subarray(0,nn*5),gl.STATIC_DRAW);
  [[0,3,gl.UNSIGNED_SHORT,true,0],[1,2,gl.UNSIGNED_BYTE,false,6],[2,2,gl.SHORT,true,8],[3,2,gl.HALF_FLOAT,false,12],[4,2,gl.UNSIGNED_BYTE,true,16],[5,1,gl.UNSIGNED_SHORT,false,18]].forEach(([i,n,t,z,a])=>{gl.enableVertexAttribArray(i);gl.vertexAttribPointer(i,n,t,z,STR,a);});
  gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER,ib);gl.bufferData(gl.ELEMENT_ARRAY_BUFFER,out,gl.STATIC_DRAW);gl.bindVertexArray(null);return p;}
/* triangles that lie wholly where cut(x,y,z) says: made into nothing */
function clear(q,a,at,cut){const U=new Uint16Array(a,at+q.v,q.nv*10),I=new Uint32Array(a,at+q.i,q.nt*3),s=q.mx.map((m,i)=>(m-q.mn[i])/65535),c=new Uint8Array(q.nv);for(let i=0;i<q.nv;i++)c[i]=+cut(U[i*10]*s[0]+q.mn[0],U[i*10+1]*s[1]+q.mn[1],U[i*10+2]*s[2]+q.mn[2]);for(let i=0;i<I.length;i+=3)if(c[I[i]]&c[I[i+1]]&c[I[i+2]])I[i+1]=I[i+2]=I[i];}
/* the materials of the parts that are kept (a picture nobody shows need not lie there) */
function shown(H,a,at,o){const u=new Set();for(const k in H.parts){if(o.only&&!o.only(k))continue;const q=H.parts[k],b=new Uint8Array(a,at+q.v,q.nv*STR);for(let i=6;i<b.length;i+=STR)u.add(b[i]);}return H.mats.filter((m,i)=>u.has(i));}
async function file(n,o){let a;try{a=await unpack(n);}catch(e){S.missing.push(n);return null;}const v=new DataView(a),h=v.getUint32(4,true),H=JSON.parse(new TextDecoder().decode(new Uint8Array(a,8,h))),at=8+h;if(v.getUint32(0)!==0x53504D31)throw Error(n+': not a model');
  if(o.cut)for(const k in o.cut)if(H.parts[k])clear(H.parts[k],a,at,o.cut[k]);const F={name:n,info:H.info||{},mats:H.mats,part:{},pic:null};if(o.pic){/* (the palms' files show the same pictures: they lie there once) */const q=o.share;F.pic=q?q.T||(q.T=await pictures(n,q.mats,o.pic)):await pictures(n,shown(H,a,at,o),o.pic);F.share=q;if(F.pic)o.pics=F.pic.K;}F.row=rows(H.mats,o);
  for(const k in H.parts){if(o.only&&!o.only(k))continue;const q=H.parts[k];F.part[k]=part(k,new Uint8Array(a,at+q.v,q.nv*STR),new Uint32Array(a,at+q.i,q.nt*3),q,F,typeof o.part==='function'?Object.assign({},o,o.part(k)):o);await rest();}
  return S.F[n]=F;}
/* the pieces of a plant that move by themselves: two rows of 256: foot and kind (0 none, 1 leaf, 2 swings, 4 stands still); the way it points and its length */
function pieces(L,f){const r=pieN;pieN+=2;if(pieN>64)throw Error('too many plants');for(const q of L){const [a,b]=f(q);pieD.set(a,(r*256+q.byte)*4);if(b)pieD.set(b,((r+1)*256+q.byte)*4);}return r;}
/* switched on only later: they are read when the camera comes in the next time */
let asked=false;const want=async()=>{if(!asked)await bring();},bring=()=>load().catch(e=>{S.err.push(String(e&&e.stack||e));console.error('the film models: '+(e&&e.message||e)+' (the game\'s own are shown)');});
/* what is read, and how it is cut */
const LV=[[[0,.09,.235,.41,.59,.82,1],[-1,0,1]],[[0,.3,.65,1],[-1,1]],[[0,.45,1],[-1,1]],[[0,.45,1],[-1,1]],[[0,1],[-1,1]]],TL_=[.0026,.0035,.0047,.0063,.0085,.0115,.0155,.021,.03,.05],BARE=[.012,.025,.05,.08],TR=(cell,o)=>Object.assign({cell,lod:TL_,solid:BARE,dir:1,weld:1},o),ONE=k=>/^(axle)/.test(k)?{cell:.16}:{cell:9,dir:0},PALM={pic:S.pic.palms,cell:1.6,lod:[.006,.014,.03,.06,.12],leaf:LV},NEAR=['palm_tall','palm_bow','palm_sprout'],FILES={'truck-body':TR(.16,{cut:{cabin:(x,y,z)=>Math.abs(z)>.70&&Math.hypot(x+1.36,y-.50)<.64}}),'truck-wheel':TR(.09,{part:k=>/^cal/.test(k)?{cell:9,dir:0}:{turn:1}}),'truck-axles':TR(.16,{part:ONE}),'truck-frame':TR(.16),'truck-under':TR(.16),
  palms:PALM,reeds:{pic:S.pic.reeds,cell:9,lod:[.002,.005,.014,.04],leaf:[LV[0],LV[1],LV[2],LV[4]]},mangrove:{pic:S.pic.mangrove,cell:1.2,lod:[.004,.010,.025,.06,.13],soft:1},small:{pic:S.pic.small,cell:9,lod:[.0012,.004,.012,.035],soft:1},flare:{pic:S.pic.flare,only:k=>/^(stake|flare|ember)$/.test(k),cell:9,lod:[.002,.006,.02]}};
/* (where the reeds stand is laid out in any case: how they are bent belongs to a take, and a take must fit a page with the models and one without) */
async function load(){const t0=performance.now(),F=S.F;G=R.G;MD=gl.getExtension('WEBGL_multi_draw');if(!REEDS.list)REEDS.init();if(!SET.film.truck&&!SET.film.plants)return 0;asked=true;
  /* the palms: a file for each kind, as fine as the lens could want it; for a kind that has none, the lighter file that holds them all */
  {const share={mats:[]},want=[];for(const n of [...NEAR,'palms']){const H=await head(n),k=n.slice(5);if(n==='palms'){if(!want.length)delete FILES.palms;else{FILES.palms=Object.assign({share,only:k=>want.includes(k)},PALM);if(H)share.mats.push(...H.mats);}}else if(H){FILES[n]=Object.assign({share},PALM);share.mats.push(...H.mats);}else want.push(k);}}
  for(const k in FILES)await file(k,Object.assign({},FILES[k]));joints();tables();
  if(F['truck-body']&&F['truck-wheel']&&F['truck-axles'])S.rig=rigs();programs();hook();S.ready=true;S.ms=Math.round(performance.now()-t0);const e=gl.getError();if(e)S.err.push('load '+e);return S.ms;}
function joints(){const F=S.F;pieN=0;
  S.trees={};for(const n of ['palms',...NEAR])if(F[n])for(const k in F[n].part)S.trees[k]=F[n].part[k];
  for(const n of ['palms',...NEAR])if(F[n])for(const k in F[n].info.palms){const p=F[n].info.palms[k],m=F[n].part[k];if(!m)continue;m.palm=p;m.pie=pieces(p.pieces,q=>[[...(q.p||[0,0,0]),q.kind==='frond'?1:q.kind==='still'?0:2],[q.az||0,q.L||1,q.age||0,0]]);}
  if(F.reeds)for(const k in F.reeds.info.pieces)if(F.reeds.part[k])F.reeds.part[k].pie=pieces(F.reeds.info.pieces[k],q=>[[...q.p,q.h]]);
  if(F.mangrove)F.mangrove.part.all.pie=pieces(F.mangrove.info.pieces,q=>[[...(q.p||[0,0,0]),q.kind==='spray'?1:0]]);}
function tables(){for(const T of [matT,pieT])if(T)gl.deleteTexture(T.t);matT=G.texture(8,512,'rgba32f',{filter:'nearest',data:matD});pieT=G.texture(256,64,'rgba32f',{filter:'nearest',data:pieD});}
/* (for the workshop: one of the truck's files has been made anew) */
async function again(n){const o=S.F[n];if(o)for(const k in o.part){const p=o.part[k];gl.deleteVertexArray(p.vao);gl.deleteBuffer(p.b);gl.deleteBuffer(p.ib);}if(o&&o.pic&&!o.share)G.del(o.pic);S.missing.length=0;now=old=null;stamp=-1;await file(n,Object.assign({},FILES[n]));joints();tables();S.rig=rigs();return Object.keys(S.F[n].part);}
/* ---------- the programs: made again whenever the land's are (another way to light) ---------- */
const FULL='void main(){gl_Position=vec4(vec2(gl_VertexID&1,gl_VertexID>>1)*4.-1.,0.,1.);}';let made=null,landSeen=null;const key=()=>JSON.stringify(landDefs())+rutShaders().LITFN.length;
function programs(){const L='#define FLPX gl_FragCoord.xy\n'+rutShaders().LITFN,d=landDefs(),old=Object.values(P);if(L.includes('vec3 flAmb('))d.TRUELIGHT=1;if(L.includes('vec3 flMirror('))d.TRUESELF=1;made=key();landSeen=P_LAND;const mk=(n,x)=>G.program('film '+n,HEAD+VS,L+FS,Object.assign({},d,x));
  P={T:mk('truck',{}),Q:mk('plants',{PICS:1}),G:mk('glass',{GLASS:1}),D:G.program('film depth',HEAD+VS,'out vec4 o;void main(){o=vec4(0.);}',{DEPTH:1}),S:G.program('film sheets',HEAD+VS,GEO,{}),X:G.program('film truck, dot by dot',FULL,L+FS,Object.assign({DEFER:1},d)),I:G.program('film numbers',HEAD+VS,'flat in int vId;out vec4 o;void main(){o=vec4(float(vId&255),float(vId>>8&255),float(vId>>16&255),255.)/255.;}',{DEPTH:1,NUMBER:1})};
  /* (the plants dot by dot look at nineteen pictures at once) */if(gl.getParameter(gl.MAX_TEXTURE_IMAGE_UNITS)>=20)Object.assign(P,{L:G.program('film leaves',HEAD+VS,GEO,{LEAVES:1}),Y:G.program('film plants, dot by dot',FULL,L+FS,Object.assign({DEFER:1,PICS:1},d))});landDrop(old);for(const k in P)G.finish(P[k]);}
/* ================= THE TRUCK =================
   Everything that moves is laid out from the game's own numbers: the wheels' height on their springs, the steering, how far each wheel has turned. rig() makes the list
   of parts for one moment; the list of the moment before gives the way each has moved */
const V=(a,b,k)=>[a[0]+b[0]*k,a[1]+b[1]*k,a[2]+b[2]*k],sub=(a,b)=>[a[0]-b[0],a[1]-b[1],a[2]-b[2]],dot=(a,b)=>a[0]*b[0]+a[1]*b[1]+a[2]*b[2],cross=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]],len=a=>Math.hypot(a[0],a[1],a[2]),un=a=>{const l=len(a)||1;return [a[0]/l,a[1]/l,a[2]/l];};
const at=(M,p)=>[M[0]*p[0]+M[4]*p[1]+M[8]*p[2]+M[12],M[1]*p[0]+M[5]*p[1]+M[9]*p[2]+M[13],M[2]*p[0]+M[6]*p[1]+M[10]*p[2]+M[14]],axes=(x,y,z,o)=>new Float32Array([x[0],x[1],x[2],0,y[0],y[1],y[2],0,z[0],z[1],z[2],0,o[0],o[1],o[2],1]),mul=(...L)=>L.reduce((a,b)=>M4.mul(a,b));
const inv=M=>{/* turned and moved only */const o=new Float32Array(16);for(let r=0;r<3;r++)for(let c=0;c<3;c++)o[c*4+r]=M[r*4+c];for(let r=0;r<3;r++)o[12+r]=-(M[r*4]*M[12]+M[r*4+1]*M[13]+M[r*4+2]*M[14]);o[15]=1;return o;};
function rigs(){const A=S.F['truck-axles'],W=S.F['truck-wheel'],B=S.F['truck-body'],I=A.info,pa=A.part,I0=B.info;
  /* the steering wheel: its middle and the way its axis looks, wherever the file says so */
  const st=I0.steer||I0.steering||{},c=st.c||st.at||st.centre||st.center||[.28,1.405,-.38],n=un(st.n||st.axis||[-.882,.471,0]),up=un(st.up||[.471,.882,0]);
  return {I,A:pa,W:W.part,B:B.part,F:S.F['truck-frame'],U:S.F['truck-under'],sc:c,sn:n,sm:axes(cross(up,n),up,n,c),ropes:I0.ropes||I0.loose||null};}
const FLOOR={y:0,n:[0,1,0],surf:''},TOP=.603;
function pose(t){/* numbers of the truck at this moment, in its own frame (ground under it at rest y=0) */
  const q=S.rig.I.wheels,X={M:carMatrix(t).slice(),w:[]};
  for(const w of t.wheels){/* how far the tyre gives: by the load it carries; the wheel's middle comes down by as much */
    const load=w.contact?(w.mlFz===undefined?w.Fz:Math.min(w.Fz*1.5+300,w.mlFz)):0,sink=Math.min(1,Math.max(0,(w.mlZ||0)/.10)),soft=Math.min(.042,load/330e3)*(1-.55*sink),y0=w.hp[1]-w.len+t.cg[1]-soft,/* (its middle comes to 60 cm over the ground the truck stands on, no higher: over that are the screws of the arch. The rest of the way the tyre is pressed flatter) */y=y0<TOP-.03?y0:TOP-.03*Math.exp((TOP-.03-y0)/.03),give=soft+y0-y;
    X.w.push({x:w.hp[0]+t.cg[0],y,z:w.hp[2],R:w.R,k:w.R/q.radius,ang:w.ang,front:w.front,side:w.hp[2]<0?-1:1,give,n:[w.n[0],w.n[1],w.n[2]],w});}
  X.st=t.steer;return X;}
function rig(t){const X=pose(t),K=S.rig,A=K.A,I=K.I,HZ=I.wheels.centreF[2],L=[],M0=X.M,put=(p,M,o)=>{if(p)L.push(Object.assign({p,M:M4.mul(M0,M),how:0,A:Z4,B:Z4,C:Z4,g:1},o));};
  /* the two axles stand between the middles of their wheels */
  const ax={};for(const f of [true,false]){const l=X.w.find(w=>w.front===f&&w.side<0),r=X.w.find(w=>w.front===f&&w.side>0),hz=(r.z-l.z)/2,roll=Math.asin(Math.max(-.7,Math.min(.7,(r.y-l.y)/(2*hz))));ax[f?'F':'R']={M:mul(M4T((l.x+r.x)/2,(l.y+r.y)/2,0),M4RX(-roll)),l,r,low:I.wheels.centreF[1]-(l.y+r.y)/2};}
  const kn=s=>mul(ax.F.M,M4T(0,0,HZ*s),M4RY(-X.st));X.ax=ax;
  /* body, cabin, glass; the bonnet lies shut */
  const S2=hcLow(t.bi),Mb=S2&&S2.pitch?mul(M4T(S2.fx,S2.R,0),M4RZ(S2.pitch),M4T(-S2.fx,-S2.R,0)):M4.id();X.Mb=Mb;
  const hand=.72*Math.tanh(-X.st*8/.72),turn=mul(Mb,K.sm,M4RZ(-X.st*8));
  for(const k in K.B){if(k==='steer')put(K.B[k],turn,{in:1,f:1.6});else if(k==='driver')put(K.B[k],Mb,{in:1,f:1.6,how:4,A:[...K.sc,hand],B:[...K.sn,0]});else if(k==='cabin')put(K.B[k],Mb,{in:1,f:1.8});else if(!/^rope/.test(k)||!K.ropes)put(K.B[k],Mb,{first:k==='body'});else loose(k,K,Mb,X,t,put);}
  /* the wheels */
  X.w.forEach((w,i)=>{const a=ax[w.front?'F':'R'],C=mul(a.M,M4T(0,0,HZ*w.side),w.front?M4RY(-X.st):M4.id()),s=w.side,T=mul(C,s<0?M4RY(Math.PI):M4.id(),M4RZ(-s*w.ang),M4S(w.k,w.k,w.k));w.C=C;w.T=T;
    /* the ground under it: a plane through the lowest place the tyre reaches */
    const m=at(M4.mul(M0,C),[0,0,0]),o=M4.mul(M0,C),e=un([o[8],o[9],o[10]]),n=un(w.n),D=w.R-w.give;
    const ty={how:3,A:[...n,D-dot(n,m)],B:[...m,w.give],C:[...e,w.R],g:2,w:i,rot:-s};put(K.W.tyre,T,ty);put(K.W.rim,T,{g:1,w:i,wh:1,rot:-s});put(K.W.disc,T,{g:1,w:i,wh:1,rot:-s});
    const cal=w.front?(s>0?'caliper':'caliperFL'):(s>0?'caliperRR':'caliperRL');put(K.W[cal]||K.W.caliper,K.W[cal]?C:mul(C,s<0?M4RY(Math.PI):M4.id()),{wh:1});});
  put(A.axleF,ax.F.M,{un:1});put(A.axleR,ax.R.M,{un:1});
  /* springs and shocks: from an eye on the axle to an eye on the body */
  for(const q of I.springs){const a=ax[q.axle.slice(-1)].M,lo=at(a,q.on),hi=at(Mb,q.body),d=sub(hi,lo),l=len(d),y=un(d);let x=un(cross(y,un([a[8],a[9],a[10]+1]))),z=cross(x,y);if(q.side==='left'){x=x.map(v=>-v);z=z.map(v=>-v);}
    put(A[q.low],axes(x,y,z,lo),{un:1});put(A[q.up],axes(x,y,z,hi),{un:1});if(q.spring)put(A[q.spring],axes(x,y,z,V(hi,y,-q.seatUp)),{un:1,how:2,A:[q.springLength,l-q.seatLow-q.seatUp,0,0]});}
  /* the steering: the pitman arm turns so that the drag link keeps its length */
  const p=I.pitman,KR=kn(1),KL=kn(-1),drag=I.links.find(q=>q.part==='linkDrag'),end=at(KR,drag.second.at),c=at(Mb,p.axis),b0=[c[0],c[1]-p.ballBelow,c[2]],d=sub(end,b0),k=(dot(d,d)+p.radius*p.radius-p.dragLength*p.dragLength)/(2*p.radius),h=Math.hypot(d[0],d[2]),mid=Math.atan2(d[2],-d[0]),e=Math.acos(Math.max(-1,Math.min(1,k/h))),wr=a=>Math.atan2(Math.sin(a),Math.cos(a)),f1=wr(mid+e),f2=wr(mid-e),f=Math.abs(f1-p.rest)<Math.abs(f2-p.rest)?f1:f2,ball=V(b0,[-Math.cos(f),0,Math.sin(f)],p.radius);
  X.pit=f;X.dragOff=len(sub(end,ball))-p.dragLength;put(A.pitman,mul(M4T(...c),M4RY(f)),{un:1});
  /* links, bars, shafts, hoses: from eye to eye. A shaft turns with its wheels, four times as fast */
  const frame=(o,s)=>o==='axleF'?ax.F.M:o==='axleR'?ax.R.M:o==='knuckle'?(s==='left'?KL:KR):o==='knuckle right'?KR:o==='knuckle left'?KL:Mb,eye=(q,s)=>q.of==='pitman ball'?ball:q.of==='linkDrag'?V(V(end,sub(ball,end),q.share),[0,1,0],q.lift||0):at(frame(q.of,s),q.at);X.off=[];
  for(const q of I.links){const a=q.first?eye(q.first,q.side):at(Mb,q.body),b=q.second?eye(q.second,q.side):at(frame(q.of,q.side),q.on),d=sub(b,a),l=len(d),x=un(d);let z;if(q.z){/* half the body's way to stand, half the axle's */const m=(q.of||'').startsWith('axle')?frame(q.of,q.side):null,w=m?un([q.z[0]+m[0]*q.z[0]+m[4]*q.z[1]+m[8]*q.z[2],q.z[1]+m[1]*q.z[0]+m[5]*q.z[1]+m[9]*q.z[2],q.z[2]+m[2]*q.z[0]+m[6]*q.z[1]+m[10]*q.z[2]]):q.z;z=un(V(w,x,-dot(w,x)));}else z=un(cross(x,q.up||[0,1,0]));const y=cross(z,x);let M=axes(x,y,z,a);
    if(/^shaft/.test(q.part)){const w=X.w.filter(w=>w.front===/F$/.test(q.part)),an=(w[0].ang+w[1].ang)/2*4.1;M=M4.mul(M,M4RX(-an));}
    X.off.push([q.part,q.side||'',+(l-q.length).toFixed(4)]);put(A[q.part],M,{un:1,how:1,A:[q.rigid[0],q.rigid[1],q.length,l]});}
  for(const F of [K.F,K.U])if(F)for(const k in F.part)put(F.part[k],Mb,{un:1,f:1.5});
  /* what hides most comes first: what lies behind it is then not painted at all */
  X.L=L.sort((a,b)=>RANK(a.p.name)-RANK(b.p.name));L.forEach((q,i)=>{q.key='t'+i;q.no=i;});return X;}
/* (what is too thin or too well hidden to keep any sky from anything) */const SMALL=/^(link|hose|coil|shock|pitman|rope|steer|pipes|caliper|spring|shaft)/;const HID=i=>i.in||SMALL.test(i.p.name)||/^(disc|drive|engine)$/.test(i.p.name),Z4=[0,0,0,0],RK=['body','hood','tyre','rim','frame','axleF','axleR','shells','pipes','drive','engine'],RANK=n=>{const i=RK.indexOf(n);return i>=0?i:/^(cabin|driver|steer)$/.test(n)?40:20;};
/* what hangs loose swings: a slow and a quick sway, set off by how the truck turns and brakes */
function loose(k,K,Mb,X,t,put){const q=Array.isArray(K.ropes)?K.ropes.find(r=>r.part===k):K.ropes[k],p=q&&(q.p||q.at||q.pivot);if(!p){put(K.B[k],Mb,{});return;}
  const B=t.M,g=[B[3],B[4],B[5]],i=k.length?k.charCodeAt(k.length-1):0,v=Math.min(1,(t.speed||0)/18),w=APP.t,a=.30*v*(Math.sin(w*7.3+i)+.6*Math.sin(w*11.9+i*2.1))+.10*v,b=.22*v*Math.sin(w*6.1+i*1.7);
  /* (hangs down in the world: turned back by the truck's own lean) */
  put(K.B[k],mul(Mb,M4T(...p),M4RZ(Math.atan2(g[0],g[1])*-1-a),M4RX(Math.atan2(g[2],g[1])+b),M4T(-p[0],-p[1],-p[2])),{});}
/* ================= DRAWING =================
   E: what is looked at with: VP the matrix, e the eye (null: from the sun, straight), k dots for a metre (at one metre from the eye) */
/* (a piece that comes nearer must not change its shape from one picture to the next. Each sub picture asks for a little more or less, all of them together for one whole step of the lists: so the finer shape comes in in one of them,
   then in two, and nobody sees it come) */
const step=()=>{const s=R.sub;return s&&s.n>3&&S.melt?Math.pow(1.36,OPTIC.pair(9)[0]-.5):1;};
const eyeOf=(U,h)=>{const v=U.uVPnj||U.uVP;return {VP:U.uVP,e:U.uCam,k:Math.hypot(v[1],v[5],v[9])*h*.5,f:S.fine*idle()*step()};},sunOf=(VP,n)=>({VP,e:null,min:S.least,k:Math.hypot(VP[0],VP[4],VP[8])*n*.5,f:S.fine*idle()*step()});
let UP=null;const last={};/* while the set only runs itself in (no picture is being made) a coarse truck and few palms will do */
const idle=()=>R.sub&&R.sub.n>3?1:5;const u4=(k,v)=>{const u=UP.u[k];if(u)gl.uniform4f(u.loc,v[0],v[1],v[2],v[3]);},m4=(k,m)=>{const u=UP.u[k];if(u)gl.uniformMatrix4fv(u.loc,false,m);};
/* one part. it: its place and how it moves; old: the same a moment before; see: its glass, or what is not glass; it.pad how far it may sway out of its box, it.scale */
/* a tyre that turns is smeared while the shutter is open, and what is smeared over many dots need not be as fine as one */
const blur=(it,E)=>{const w=GAME.car.wheels[it.w],a=Math.abs(w&&w.w||0)*(SET.shut||0)*w.R*.6,M=it.M,d=E.e?Math.hypot(E.e[0]-M[12],E.e[1]-M[13],E.e[2]-M[14]):1,n=a*E.k/Math.max(d,.3);return 1+.8*Math.min(1,Math.max(0,(n-6)/18));};
const MANY=4096,RC=new Int32Array(MANY),RO_=new Int32Array(MANY);let MD=null;
function draw(it,old,E,see){const p=it.p,o=UP.u;if(see&&!p.see)return 0;const M=it.M,sc=it.scale||1,pad=it.pad||(it.how===3?.05:0);
  /* the eye (or, for the maps of the sun, the lens they are made for) in the part's own frame */let ex=0,ey=0,ez=0;const le=E.e||E.le;if(le){const x=le[0]-M[12],y=le[1]-M[13],z=le[2]-M[14],q=1/(sc*sc);ex=(M[0]*x+M[1]*y+M[2]*z)*q;ey=(M[4]*x+M[5]*y+M[6]*z)*q;ez=(M[8]*x+M[9]*y+M[10]*z)*q;if(it.eye){ex=it.eye[0];ey=it.eye[1];ez=it.eye[2];}}
  /* where is it: outside the picture altogether, or wholly in it */
  let F=null;if(!it.all){F=frustum(M4.mul(E.VP,M));const a=it.how===1?[Math.min(0,p.mn[0])*it.A[3]-.1,p.mn[1]-.03,p.mn[2]-.03]:it.how===2?[p.mn[0],-it.A[1]-.05,p.mn[2]]:p.mn,b=it.how===1?[Math.max(1,p.mx[0])*it.A[3]+.1,p.mx[1]+.03,p.mx[2]+.03]:it.how===2?[p.mx[0],.05,p.mx[2]]:p.mx;let all=true;
    for(let i=0;i<6;i++){const f=F[i],u=Math.max(f[0]*a[0],f[0]*b[0])+Math.max(f[1]*a[1],f[1]*b[1])+Math.max(f[2]*a[2],f[2]*b[2])+f[3]+pad*1.7;if(u<0)return 0;if(Math.min(f[0]*a[0],f[0]*b[0])+Math.min(f[1]*a[1],f[1]*b[1])+Math.min(f[2]*a[2],f[2]*b[2])+f[3]-pad*1.7<0)all=false;}if(all||it.how===1||it.how===2)F=null;}
  let on=false,n=0,s=0,c=0,m=0;const lay=()=>{on=true;gl.bindVertexArray(p.vao);if(o.uBo)gl.uniform3f(o.uBo.loc,p.mn[0],p.mn[1],p.mn[2]);gl.uniform3f(o.uBs.loc,p.sz[0],p.sz[1],p.sz[2]);m4('uM',M);gl.uniform1i(o.uHow.loc,it.how);if(o.uItem)gl.uniform1i(o.uItem.loc,it.no);if(o.uRow)gl.uniform4i(o.uRow.loc,p.row,p.pie,0,0);
      u4('uA',it.A);u4('uB',it.B);u4('uC',it.C);if(it.D)u4('uD',it.D);if(it.W)u4('uW',it.W);
      if(o.uPrevM){const v=it.how===0||it.how===3?0:it.g===3?2:1;gl.uniform1i(o.uMove.loc,v);if(!v)m4('uPrevM',(old||it).M);}},
    flush=()=>{if(!c)return;if(m===MANY)send();RC[m]=c;RO_[m++]=s*4;n+=c/3;c=0;},send=()=>{if(!m)return;if(!on)lay();/* (all of a part's pieces with one word to the card) */if(MD)MD.multiDrawElementsWEBGL(gl.TRIANGLES,RC,0,gl.UNSIGNED_INT,RO_,0,m);else for(let i=0;i<m;i++)gl.drawElements(gl.TRIANGLES,RC[i],gl.UNSIGNED_INT,RO_[i]);S.draws++;m=0;};
  /* (the truck for the lens a step finer than S.fine asks: at its full width the lips of two sheets that lie on each other come apart by a dot, and there is a dashed line) */
  const fine=E.f*(it.f||1)*(it.how===3&&!E.ids?blur(it,E):1)*(E.tidy&&it.g!==3&&it.no!==undefined?.75:1),cellOf=far=>E.e?fine*far/E.k:Math.max(fine*S.shadeFine/(E.k*sc),E.min||0,far*.005),away=(x0,y0,z0,x1,y1,z1)=>{const x=ex<x0?x0-ex:ex>x1?ex-x1:0,y=ey<y0?y0-ey:ey>y1?ey-y1:0,z=ez<z0?z0-ez:ez>z1?ez-z1:0;return Math.sqrt(x*x+y*y+z*z);};
  if(E.ids){/* (the whole part at once: every corner knows its piece) */const cell=Math.max(E.least,cellOf(away(p.mn[0],p.mn[1],p.mn[2],p.mx[0],p.mx[1],p.mx[2])));let l=0;while(l<p.lod.length&&p.lod[l]<=cell)l++;s=p.whole[l*2];c=p.whole[l*2+1];if(!c)return 0;E.ids.push({it,l,base:E.next});gl.uniform1i(o.uFirst.loc,E.next);E.next+=p.N;flush();send();return n;}
  const V=E.vis&&it.key?E.vis.get(it.key):null,q=E.bare&&p.bare||p,BX=q.BX,rg=q.rg,NL=q.NL,lod=q.lod,last=NL-1,one=see&&E.one!==undefined&&E.one!==null,i0=one?E.one:see?p.nb:0,i1=one?i0+1:see?p.N:q.nb,rot=it.rot!==undefined&&p.way,truck=it.no!==undefined&&it.g!==3;let tx=ex,ty=ey,tz=ez;if(rot&&!E.e){const d=E.dir;if(d){tx=(M[0]*d[0]+M[1]*d[1]+M[2]*d[2])*99;ty=(M[4]*d[0]+M[5]*d[1]+M[6]*d[2])*99;tz=(M[8]*d[0]+M[9]*d[1]+M[10]*d[2])*99;}}
  for(let i=i0;i<i1;i++){const v=V&&q===p?V[i]:-1;if(v===-2&&!see){if(!(E.shade&&E.broad))continue;}
    const b=i*6;let x0=BX[b],y0=BX[b+1],z0=BX[b+2],x1=BX[b+3],y1=BX[b+4],z1=BX[b+5];if(pad){x0-=pad;y0-=pad;z0-=pad;x1+=pad;y1+=pad;z1+=pad;}
    if(F){let k=0;for(;k<6;k++){const f=F[k];if((f[0]>0?x1:x0)*f[0]+(f[1]>0?y1:y0)*f[1]+(f[2]>0?z1:z0)*f[2]+f[3]<0)break;}if(k<6)continue;}
    else if(it.how===1){x0=Math.min(0,x0)*it.A[3]-.1;x1=Math.max(1,x1)*it.A[3]+.1;}else if(it.how===2){y0=-it.A[1]-.05;y1=.05;}
    /* (of what turns with a wheel, the pieces that look straight away) */if(rot&&!see&&q===p&&(E.e||E.dir)){const d=DIRS[p.way[i]],x=tx-(x0+x1)*.5,y=ty-(y0+y1)*.5,z=tz-(z0+z1)*.5;if(d[0]*x+d[1]*y+d[2]*z<-.88*Math.sqrt(x*x+y*y+z*z))continue;}
    let cell=cellOf(le?away(x0,y0,z0,x1,y1,z1):0),l=0;if(V&&!see&&v<=0&&v!==-1){if(truck){if(!E.tidy)cell=v===-.75?cell*2:E.shade?Math.max(cell,.03):cell*4;}else{if(E.shade)continue;cell=1e9;}}while(l<last&&lod[l]<=cell)l++;
    const a=(i*NL+l)*2,k=rg[a+1];if(!k)continue;if(V&&!see&&v>0){const m=(it.how===3?2.5:it.w!==undefined?2:1)*S.most*v*(E.shade?E.area/(cell*cell):E.area);if(l<last&&k>9*Math.max(m,60)&&rg[a+3]){l++;const f=rg[a+2],j=rg[a+3];if(c&&f===s+c)c+=j;else{flush();s=f;c=j;}continue;}}
    const f=rg[a];if(c&&f===s+c)c+=k;else{flush();s=f;c=k;}}
  flush();send();return n;}
/* ---------- what can be seen at all ----------
   Once for a picture, with its first sub picture, every piece is drawn with its own number instead of its paint, from the lens, from the sun and from under the water. Of the truck a piece that is not
   seen, and nothing near it either, is not drawn at all; one that is not seen beside others that are is as fine as they are for the lens (or there would be holes and notches where the two meet: along the edge of a plate, in the rim of an arch), and half or a quarter as fine
   for the sun and under the water. Of the plants, what is not seen gets a handful of triangles and goes into no shadow map. What turns with a wheel comes round while the shutter is open: there all counts that the turning brings
   to where something is seen */
const VIS={eye:new Map(),sun:new Map(),mir:new Map(),ea:1,sa:1,ma:1,T:null},NUM=1024,GR=[40,22,20],GC=.16;
function number(VP,e,k,w,h,to,all,dir){const T=VIS.T||(VIS.T=(()=>{const c=G.texture(NUM,NUM,'rgba8',{filter:'nearest'}),d=G.texture(NUM,NUM,'depth32f',{filter:'nearest'});return {f:G.target([c],d),px:new Uint8Array(NUM*NUM*4)};})()),E={VP,e,k,f:2.2,ids:[],next:1,least:.0085,dir};
  G.bind(T.f);gl.viewport(0,0,w,h);gl.disable(gl.BLEND);gl.disable(gl.CULL_FACE);gl.enable(gl.DEPTH_TEST);gl.depthFunc(gl.LESS);gl.depthMask(true);gl.clearColor(0,0,0,0);gl.clear(gl.COLOR_BUFFER_BIT|gl.DEPTH_BUFFER_BIT);
  UP=G.use(P.I);G.uni(P.I,'uVP',VP);G.tex(P.I,{uMat:matT,uPie:pieT});last.p=null;if(now)for(const i of now.L)draw(i,null,E,0);const mine=E.ids.length;if(all){E.least=.014;plantDraw(E);}gl.bindVertexArray(null);
  gl.readPixels(0,0,w,h,gl.RGBA,gl.UNSIGNED_BYTE,T.px);const n=new Uint32Array(E.next+1),q=new Uint32Array(T.px.buffer,0,w*h);for(let i=0;i<w*h;i++)n[q[i]&0xffffff]++;to.clear();
  const [gx,gy,gz]=GR,A=new Uint8Array(gx*gy*gz),L=[];E.ids.forEach(({it,l,base},j)=>{const p=it.p,V=new Float32Array(p.N);to.set(it.key,V);for(let i=0;i<p.nb;i++)V[i]=p.rg[(i*p.NL+l)*2+1]?n[base+i]:-1;if(j>=mine)return;
    if(it.rot!==undefined&&p.ring){/* where it is seen, a slice of the round each, and how far it turns */const seen=new Uint8Array(p.rings*ROUND);for(let i=0;i<p.nb;i++)if(V[i]>0)seen[p.ring[i]*ROUND+p.arc[i]]=1;const a=it.rot*(GAME.car.wheels[it.w].w||0)*(SET.shut||0)/(2*Math.PI)*ROUND,lo=Math.floor(Math.min(a,0))-1,hi=Math.ceil(Math.max(a,0))+1;
      for(let i=0;i<p.nb;i++){let y=0;for(let k=lo;k<=hi&&k<lo+ROUND&&!y;k++)y=seen[p.ring[i]*ROUND+((p.arc[i]+k)%ROUND+ROUND)%ROUND];V[i]=y?-1:0;}return;}
    /* which small cube round the truck each piece lies in */const m=M4.mul(S.trk,it.M),C=new Int32Array(p.nb),b=p.BX;for(let i=0;i<p.nb;i++){const x=(b[i*6]+b[i*6+3])/2,y=(b[i*6+1]+b[i*6+4])/2,z=(b[i*6+2]+b[i*6+5])/2,f=(k,g,o)=>Math.max(1,Math.min(g-2,((m[k]*x+m[k+4]*y+m[k+8]*z+m[k+12]+o)/GC)|0));C[i]=(f(0,gx,3.2)*gy+f(1,gy,.5))*gz+f(2,gz,1.6);if(V[i]>0)A[C[i]]=2;}
    let d=null;if(p.way){d=e?un([0,1,2].map(k=>{const v=[e[0]-it.M[12],e[1]-it.M[13],e[2]-it.M[14]];return it.M[k*4]*v[0]+it.M[k*4+1]*v[1]+it.M[k*4+2]*v[2];})):un([0,1,2].map(k=>it.M[k*4]*dir[0]+it.M[k*4+1]*dir[1]+it.M[k*4+2]*dir[2]));}L.push([p,V,C,d,it]);});
  for(let i=0;i<A.length;i++)if(A[i]===2)for(const a of [-gy*gz,0,gy*gz])for(const b of [-gz,0,gz])for(const c of [-1,0,1])if(!A[i+a+b+c])A[i+a+b+c]=1;
  for(const [p,V,C,d,it] of L)for(let i=0;i<p.nb;i++)if(V[i]<=0){const a=A[C[i]];V[i]=!a?-2:a===2&&(!d||V[i]<0||dot(DIRS[p.way[i]],d)>-.1)?-.75:0;}}
function see(){const s=R.sub;if(!s||s.n<4){/* (a look for the eye alone costs less than finding out what is seen in it) */VIS.eye.clear();VIS.sun.clear();return;}if(s.i)return;const U=R.U,w=Math.min(NUM,R.W),h=Math.min(NUM,Math.round(w*R.H/R.W)),E=eyeOf(U,h);number(U.uVP,U.uCam,E.k,w,h,VIS.eye,true);VIS.ea=(R.W/w)**2;
  if(now&&U.uCSMOn){const d=U.uSunDir,f=S.floor,c=[f[0],f[1]-.2,f[2]],r=3.7,x=un(cross(Math.abs(d[1])>.97?[1,0,0]:[0,1,0],d)),y=cross(d,x),M=new Float32Array(16);[[x,1/r],[y,1/r],[d,-1/12]].forEach(([a,k],j)=>{for(let i=0;i<3;i++)M[i*4+j]=a[i]*k;M[12+j]=-dot(a,c)*k;});M[15]=1;number(M,null,NUM/2/r,NUM,NUM,VIS.sun,false,d);VIS.sa=(2*r/NUM)**2;}else VIS.sun.clear();}
/* ---------- what every paint program needs ---------- */
function use(Pq,U,texs,g){const t=GAME.car;UP=G.use(Pq);G.set(Pq,U);G.tex(Pq,texs);G.tex(Pq,{uMat:matT,uPie:pieT});G.uni(Pq,'uGlowK',LOOK.glow);G.uni(Pq,'uDrawFar',worldFar());const u=UP.u;m4('uTrk',S.trk||M4_ID);m4('uPrevT',(old||now||{M:M4_ID}).M);if(u.uGrp)gl.uniform1i(u.uGrp.loc,g);
  const am=S.amb;if(u.uAmbM)gl.uniform4f(u.uAmbM.loc,am[0],am[1],0,0);u4('uSalt',[S.dust,S.drops,S.wiped,0]);u4('uSalt0',[S.dust,S.drops,S.wiped,0]);if(u.uFloor)gl.uniform4fv(u.uFloor.loc,S.floor);if(u.uDice){const i=R.sub?R.sub.i:0,d=k=>((i+.5)*k%1-.5)*.24;gl.uniform3f(u.uDice.loc,d(.8191725),d(.6710436),d(.5497005));}
  if(u.uLampK){const on=APP.lights?1:0,k=S.lamp,rv=t.rev||t.pt&&t.pt.gear<0?1:0;gl.uniform1fv(u.uLampK.loc,[1,on*k*1.3,on*k,t.brkIn>.05?k*1.2:0,on*k*.6,rv*k,on*k,(on?.09:.012)]);}
  if(u.uCoatGc)gl.uniform3fv(u.uCoatGc.loc,S.gc);
  if(g!==3){const L=litOf(Pq).u;mlCoatBind(t,L);if(L.uPatTread)gl.uniform4f(L.uPatTread,0,0,0,0);}}
/* ---------- the truck's own list, once a picture ---------- */
let now=null,old=null,stamp=-1,look=null;
const mine=t=>S.ready&&SET.on&&SET.film.truck&&S.rig&&t===GAME.car&&mlSuvKind(t)==='crawler'&&!t.rt;
function shift(X){if(!X||X.r0===RO[0]&&X.r2===RO[2])return;const dx=X.r0-RO[0],dy=X.r1-RO[1],dz=X.r2-RO[2];for(const i of X.L){i.M=i.M.slice();i.M[12]+=dx;i.M[13]+=dy;i.M[14]+=dz;if(i.how===3){i.B=[i.B[0]+dx,i.B[1]+dy,i.B[2]+dz,i.B[3]];i.A=[i.A[0],i.A[1],i.A[2],i.A[3]-(i.A[0]*dx+i.A[1]*dy+i.A[2]*dz)];}}X.r0=RO[0];X.r1=RO[1];X.r2=RO[2];}
/* (looks at the same moment all have the same number: they are told apart by the sub picture they belong to, or the truck would drag a smear from where it stood before a jump in time) */
function lay(){const t=GAME.car;if(stamp===R.frameN&&look===R.sub)return;stamp=R.frameN;look=R.sub;if(!mine(t)){now=old=null;return;}old=now;now=rig(S.as?S.as(t):t);now.r0=RO[0];now.r1=RO[1];now.r2=RO[2];shift(old);if(!old||old.L.length!==now.L.length||old.t!==t)old=null;now.t=t;
  /* (between two sub pictures no wheel turns further than a third of a round for the smear) */
  S.trk=inv(now.M);const wl=mlWL(t.p[0],t.p[2]);t.world.groundAt(t.p[0],t.p[2],FLOOR);let y=FLOOR.y;if(wl>-90)y=Math.max(y,MLS.h0+wl);S.floor=[t.p[0]-RO[0],t.p[1]+1.1-RO[1],t.p[2]-RO[2],y-RO[1]];const k=SHEET.glow*.16*.8;S.gc=[.045*k,.55*k,k];}
function truck(E,see,depth,big){if(!now)return 0;let n=0;const tell=depth?null:teller();
  for(let i=0;i<now.L.length;i++){const it=now.L[i];if(see&&!it.p.see||big&&big(it))continue;if(tell)tell(it);n+=draw(it,old&&old.L[i],E,see);}
  return n;}
/* (uSalt.w: how much nearer the wheels it hangs; below nothing: it is in the cabin, where no mud flies) */
function teller(){const u=UP.u,t=GAME.car,L=litOf(UP).u;let g=-1,w=-1,un=-1;return it=>{if(it.g!==g){g=it.g;gl.uniform1i(u.uGrp.loc,g);}if(it.w!==undefined&&it.w!==w){w=it.w;mlTreadBind(t,now.w[w].w,L);TRUCKS.bind(t,L);}else if(it.w===undefined&&w!==-1){w=-1;TRUCKS.bind(t,L);}
  const x=it.in?2:it.un||it.wh?1:0;if(x!==un){un=x;u4('uSalt',[S.dust*(x===1?.8:1),S.drops,S.wiped,x>1?-1:x?.20:0]);}};}
/* all that is glass, piece by piece: the farthest first, and of each the face that looks away before the one that looks at us. So what is seen through two panes has the dust, the tint and the shine of both */
function panes(E){const L=[],e=E.e,tell=teller();for(const it of now.L)if(it.p.see)for(const q of it.p.ch){const c=at(it.M,q.m),d=sub(c,e),M=it.M,o=q.out;/* (all that looks away from the lens, on the truck's far side, lies behind all that looks at it) */L.push([len(d)+(d[0]*(M[0]*o[0]+M[4]*o[1]+M[8]*o[2])+d[1]*(M[1]*o[0]+M[5]*o[1]+M[9]*o[2])+d[2]*(M[2]*o[0]+M[6]*o[1]+M[10]*o[2])>0?100:0),it,q.i]);}
  L.sort((a,b)=>b[0]-a[0]);let n=0;for(const [,it,q] of L){tell(it);E.one=q;for(const f of [gl.FRONT,gl.BACK]){gl.cullFace(f);n+=draw(it,old&&old.L[it.no],E,1);}}E.one=null;return n;}
/* ---------- the truck in the picture: first what is where, then every dot painted once (film.glsl, //@GEO) ---------- */
const sheet0=()=>({t:[],f:null,d:null,it:null,pt:null}),DA=sheet0(),DB=sheet0(),ROWS=new Float32Array(128*8*4);let DF=DA;
/* the sheets the first step writes on, empty; Pq: with which program. O: where it is painted: D its sheets, z its depth, back() the canvas itself again, cut what of it is wanted (its lowest rows) or null */
const PICT=R=>({D:DA,z:R.dT,back:()=>G.bind(R.mainFB),cut:null});
function sheets(U,Pq,O){DF=O.D;if(DF.d!==O.z.t){for(const x of DF.t)G.del(x);if(DF.f)G.delTarget(DF.f);DF.t=[0,1,2].map(()=>G.texture(O.z.w,O.z.h,'rgba32f',{filter:'nearest'}));DF.f=G.target(DF.t,O.z);DF.d=O.z.t;}
  G.bind(DF.f);gl.clearBufferfv(gl.COLOR,0,[0,0,0,0]);gl.disable(gl.BLEND);gl.depthMask(true);UP=G.use(Pq);G.uni(Pq,'uVP',U.uVP);G.tex(Pq,{uMat:matT,uPie:pieT});}
/* a row of numbers for each piece, eight times four */
function table(o,n){if(!o||o.h<n){if(o)G.del(o);return G.texture(8,Math.max(128,1<<Math.ceil(Math.log2(n))),'rgba32f',{filter:'nearest'});}return o;}
const fill=(o,n,D)=>{gl.activeTexture(gl.TEXTURE0+15);gl.bindTexture(gl.TEXTURE_2D,o.t);gl.texSubImage2D(gl.TEXTURE_2D,0,0,0,8,n,gl.RGBA,gl.FLOAT,D);gl.bindTexture(gl.TEXTURE_2D,null);};
/* the second step: over the whole picture or a part of it, no depth */
const flat=(Pq,U,texs,g,E,it)=>{use(Pq,U,texs,g);G.tex(Pq,{uG0:DF.t[0],uG1:DF.t[1],uG2:DF.t[2],uIt:it});gl.uniform1f(UP.u.uFloorPx.loc,1/E.k);gl.disable(gl.DEPTH_TEST);gl.depthMask(false);gl.bindVertexArray(G.empty);};
function dots(O,U,texs,E){sheets(U,P.S,O);const n=truck(E,0,true);gl.bindVertexArray(null);O.back();
  /* a row for each piece: its turn, how it moved, what it is, on which wheel; and where it was a moment before */
  const D=ROWS;D.fill(0);if(now.L.length>128)throw Error('too many pieces');now.L.forEach((q,i)=>{const M=q.M,o=(old&&old.L[i]||q).M,a=i*32;D.set([M[0],M[1],M[2],q.how===0||q.how===3?0:1,M[4],M[5],M[6],q.g===2?2:q.in?4:q.un||q.wh?3:1,M[8],M[9],M[10],q.w===undefined?-1:q.w,o[0],o[4],o[8],o[12],o[1],o[5],o[9],o[13],o[2],o[6],o[10],o[14]],a);});
  DF.it=table(DF.it,128);fill(DF.it,128,D);flat(P.X,U,texs,1,E,DF.it);const u=UP.u,L=litOf(UP).u,t=GAME.car,W=O.z.w,H=O.cut||O.z.h;gl.enable(gl.SCISSOR_TEST);
  /* the truck, then wheel by wheel (each has its own mud), only where it can be */
  for(let w=-1;w<4;w++){const r=w<0?box(U.uVP,at(now.M,[.1,1.1,0]),2.75,W,O.z.h):box(U.uVP,now.w[w].T.length?at(M4.mul(now.M,now.w[w].T),[0,0,0]):null,.62,W,O.z.h);if(!r)continue;r[3]=Math.min(r[3],H-r[1]);if(r[3]<=0)continue;gl.scissor(...r);gl.uniform1i(u.uWheel.loc,w);if(w>=0)mlTreadBind(t,now.w[w].w,L);TRUCKS.bind(t,L);gl.drawArrays(gl.TRIANGLES,0,3);}
  if(O.cut)gl.scissor(0,0,W,H);else gl.disable(gl.SCISSOR_TEST);gl.bindVertexArray(null);gl.enable(gl.DEPTH_TEST);gl.depthMask(true);return n;}
/* the plants the same way (a reed bed has many more blades than the picture has dots), one set of pictures after the other */
function greens(O,U,texs,E){const L=PL.L,N=L.length,sets=[];if(!DA.P||DA.P.length<N*32)DA.P=new Float32Array(Math.max(128,1<<Math.ceil(Math.log2(N)))*32);const D=DA.P;L.forEach((q,i)=>{const M=q.M,a=i*32;let k=sets.indexOf(q.p.pic);if(k<0)k=sets.push(q.p.pic)-1;q.no=i;D.set([M[0],M[1],M[2],2,M[4],M[5],M[6],5,M[8],M[9],M[10],k,q.lit??1,q.up||0],a);});
  sheets(U,P.L,O);last.p=null;const n=plantDraw(E);gl.bindVertexArray(null);O.back();DF.pt=table(DF.pt,N);fill(DF.pt,N,D);flat(P.Y,U,texs,3,E,DF.pt);
  sets.forEach((p,k)=>{if(p)G.tex(P.Y,{uPic:p});gl.uniform1i(UP.u.uWheel.loc,k);gl.drawArrays(gl.TRIANGLES,0,3);});gl.bindVertexArray(null);gl.enable(gl.DEPTH_TEST);gl.depthMask(true);return n;}
/* the dots a ball may cover (left, bottom, width, height), or null */
function box(VP,c,r,W,H){let x0=1,x1=-1,y0=1,y1=-1;for(let i=0;i<8;i++){const p=[c[0]+(i&1?r:-r),c[1]+(i&2?r:-r),c[2]+(i&4?r:-r)],w=VP[3]*p[0]+VP[7]*p[1]+VP[11]*p[2]+VP[15];if(w<.05)return [0,0,W,H];const x=(VP[0]*p[0]+VP[4]*p[1]+VP[8]*p[2]+VP[12])/w,y=(VP[1]*p[0]+VP[5]*p[1]+VP[9]*p[2]+VP[13])/w;x0=Math.min(x0,x);x1=Math.max(x1,x);y0=Math.min(y0,y);y1=Math.max(y1,y);}
  x0=Math.max(-1,x0);y0=Math.max(-1,y0);x1=Math.min(1,x1);y1=Math.min(1,y1);if(x1<=x0||y1<=y0)return null;const a=Math.floor((x0*.5+.5)*W),b=Math.floor((y0*.5+.5)*H);return [a,b,Math.ceil((x1*.5+.5)*W)-a,Math.ceil((y1*.5+.5)*H)-b];}
/* ================= THE PLANTS ================= */
const PL={palm:new Map(),reed:new Map(),L:[],t:0,cells:new Map()};
const h1=(i,j,k)=>{let h=Math.imul(i,73856093)^Math.imul(j,19349663)^Math.imul(k,83492791);h=Math.imul(h^h>>>13,0x85EBCA6B);h=Math.imul(h^h>>>16,0xC2B2AE35);return((h^h>>>15)>>>0)/4294967296;};
/* whether the film's model stands there in this picture. Near the end of its reach it does so in some of the sub pictures and the game's own in the others: one melts into the other */
const half=w=>{if(w>=1)return true;if(w<=0)return false;const s=R.sub;return s?((s.i*.61803398875+.37)%1)<w:w>.5;};
const planted=()=>S.ready&&SET.on&&SET.film.plants&&!DEVW.off.trees;
/* a plant's place among the numbers of its program: A its foot and turn */
function plants(){PL.L=[];PL.palm.clear();PL.reed.clear();if(!planted())return;const U=R.U,e=[U.uCam[0]+RO[0],U.uCam[1]+RO[1],U.uCam[2]+RO[2]],tan=1/U.uProj[5],z=.32/Math.max(.02,tan),F=S.F,T=GAME.car.p,ss=(a,b,x)=>{x=Math.min(1,Math.max(0,(x-a)/(b-a)));return x*x*(3-2*x);};
  PL.t=APP.t;const W=[palmWind(PL.t),PL.t,0,0];
  const put=(p,A,B,C,D,o)=>{const M=M4.id();PL.L.push(Object.assign({p,M,how:0,A:[A[0]-RO[0],A[1]-RO[1],A[2]-RO[2],A[3]],B,C,D,W,g:3,all:0},o));return PL.L[PL.L.length-1];};
  /* (how far: by how large a dot is there; a long lens brings them nearer) */
  const zoom=Math.min(5,Math.max(.6,z));
  if(S.trees.tall){if(!PALMS.list)PALMS.init();const N=[],L=PALMS.list;for(let i=0;i<L.length;i++){const q=L[i],d=Math.min(Math.hypot(q.x-e[0],q.cy-e[1],q.z-e[2])/zoom,Math.hypot(q.x-T[0],q.z-T[2])*3.2);if(d<S.reach.palm)N.push([d,i]);}N.sort((a,b)=>a[0]-b[0]);const most=idle()>1?3:S.palms,lim=N.length>most?N[most][0]:S.reach.palm;
    N.slice(0,most).forEach(([d,i])=>{const w=1-ss(lim*.80,lim*.99,d);if(!half(w))return;const c=L[i].d,k=c[5]/c[4]>.13?'bow':'tall',p=S.trees[k];if(!p)return;PL.palm.set(i,1);const m=p.palm;
      put(p,[c[0],c[1]+.1,c[2],c[3]],[c[4],c[5],c[6],c[7]],[c[8]/(m.size||1)*.98,c[10],c[11]*.5,0],[m.H,m.lean,m.S,m.q],{how:5,yaw:c[3],pad:.9,box:L[i],scale:1,key:'p'+i});
      /* young ones at its foot: some of them, on the side the truck never comes to */
      if(S.trees.sprout&&c[10]>.45){const a=c[10]*37,r=1.3+c[9]*1.6,x=c[0]+Math.cos(a)*r,z=c[2]+Math.sin(a)*r;if(free(x,z,2.2)){const y=ground(x,z);if(y!==null){const m=S.trees.sprout.palm;put(S.trees.sprout,[x,y-.03,z,a*3],[1,0,0,2],[.55+.6*((c[10]*13)%1),c[10]+.3,0,0],[1,0,0,2],{how:5,yaw:a*3,pad:.4,flat:1,key:'s'+i});}}}});}
  if(F.reeds&&!REEDS.off&&REEDS.list){const L=REEDS.list,P1=F.reeds.part,st=REEDS.st,k0=TAKES.film?Math.min(1,Math.max(0,1+TAKES.lag*TAKES.hz)):1,far=S.reach.reed*zoom;for(const b of REEDS.belts){if(e[0]<b.x0-far||e[0]>b.x1+far||e[2]<b.z0-far||e[2]>b.z1+far)continue;for(let i=b.from;i<b.to;i++){const q=L[i],d=Math.hypot(q[0]-e[0],q[1]+.8-e[1],q[2]-e[2]);if(d>far)continue;if(!half(1-ss(far*.7,far,d)))continue;PL.reed.set(i,1);const n=q[7],k=i*6,g=q[6]>0?(n<.3?'reedA':n<.55?'reedB':n<.8?'reedC':'reedD'):n<.5?'grassB':'grassA';if(P1[g]){const v=st;put(P1[g],[q[0],q[1],q[2],q[3]],[v[k+4]+(v[k]-v[k+4])*k0,v[k+5]+(v[k+1]-v[k+5])*k0,q[4],0],[1,q[5],0,0],Z4,{how:6,yaw:q[3],pad:.9,scale:q[4],key:'r'+i});}}}}
  if(F.mangrove)for(const q of mangroves()){const d=Math.hypot(q[0]-e[0],q[1]+1.5-e[1],q[2]-e[2])/zoom;if(d<S.reach.mang*(half(1-ss(.8*S.reach.mang,S.reach.mang,d))?1:0))put(F.mangrove.part.all,q,[0,0,q[4],0],[1,q[5],0,0],Z4,{how:7,yaw:q[3],pad:.35,scale:q[4],key:'m'+q[0]+q[2]});}
  if(F.flare&&FLARES.ready)flares(e,zoom,put);
  if(F.small)small(e,zoom,put);}
/* the ground there, or null where it is no place for a thing that lies on the ground */
const ground=(x,z)=>{const A=WG.mlA;return A?WG.mlBaseH(x-A.x,z-A.z)+WG.mlLevel():null;};
/* does the drive that is filmed ever come that near? */
function free(x,z,r){if(!TAKES.has)return true;const a=TAKES.path(0),b=TAKES.path(1),id=[TAKES.n,TAKES.bytes,a&&a.x,a&&a.z,b&&b.x,b&&b.z].join();if(PL.pathOf!==id){PL.pathOf=id;PL.path=[];PL.cells.clear();MG=null;const n=Math.min(3000,Math.ceil(TAKES.n/TAKES.hz*18));for(let i=0;i<=n;i++){const q=TAKES.path(i/n);if(q)PL.path.push([q.x,q.z,q.a]);}}
  for(const q of PL.path)if(Math.abs(q[0]-x)<r+1.2&&Math.abs(q[1]-z)<r+1.2)return false;return true;}
const rolled=(x,z)=>{free(1e9,1e9,0);for(const q of PL.path||[]){const a=x-q[0],b=z-q[1];if(a*a+b*b>7)continue;const c=Math.cos(q[2]),s=Math.sin(q[2]),l=Math.abs(b*c-a*s),d=a*c+b*s;if(l>.62&&l<1.12&&d>-1.9&&d<2.1)return true;}return false;};
/* ---------- mangroves: out of the same rule for the place on every machine: at the edge of the lagoon and of the black bog, ankle deep, in twos and threes ---------- */
let MG=null;
function mangroves(){free(1e9,1e9,0);if(MG)return MG;MG=[];const A=WG.mlA,o={};if(!A)return MG;const L0=WG.mlLevel();
  for(const [u0,u1,v0,v1,step,full,n] of [[236,392,-330,-96,7,.16,1],[-70,96,-285,-150,8,.13,2]])for(let i=0;u0+i*step<u1;i++)for(let j=0;v0+j*step<v1;j++){if(h1(i,j,200+n)>full)continue;for(let k=0;k<1+(h1(i,j,210+n)*2.4|0);k++){const u=u0+(i+h1(i,j,220+k))*step*1.0+k*1.1,v=v0+(j+h1(i,j,230+k))*step+k*.9,z=WG.mlZone(u,v,o),d=z.wl-z.h;if(z.wl<-90||d<-.02||d>.16||z.trail<5||z.trk>.03||z.pave>.03||z.strip>.02||!free(A.x+u,A.z+v,3.2))continue;const s=.62+.55*h1(i,j,240+k);MG.push([A.x+u,L0+z.h,A.z+v,h1(i,j,250+k)*6.283,s,h1(i,j,260+k)]);}}
  return MG;}
/* ---------- what the water leaves behind: driftwood and lines of weed along the edge, shells and stones where the lens is near ---------- */
const SM=[['cockle',.20,1],['cockleup',.36,1],['auger',.46,1],['turban',.55,1],['cowrie',.61,1],['coral',.68,1],['stone1',.74,1],['stone2',.80,1],['stone3',.87,1],['stone4',.93,1],['stone5',1.01,1]];
function cell(i,j,big){const c=big?9:.55,A=WG.mlA,k=(big?'b':'s')+i+','+j;let r=PL.cells.get(k);if(r!==undefined)return r;r=null;const f=big?300:320,u=(i+h1(i,j,f))*c,v=(j+h1(i,j,f+1))*c,z=WG.mlZone(u,v,{}),L0=WG.mlLevel();
  /* how near the water's edge: a hand above it things lie thick, further up fewer */
  const sea=z.wl>-90?z.wl:0,up=z.h-sea,edge=Math.exp(-Math.pow((up-.05)/.09,2)),p=big?.62*edge:.10*edge+.010*Math.exp(-Math.pow((up-.2)/.4,2));
  if(up>-.03&&h1(i,j,f+2)<p&&z.trail>1.5&&!(z.pave>.03)&&!(z.strip>.02)&&(big?free(A.x+u,A.z+v,1.4):!rolled(A.x+u,A.z+v))){const w=h1(i,j,f+3),y=L0+z.h,E=.35,gx=WG.mlBaseH(u+E,v)-WG.mlBaseH(u-E,v),gz=WG.mlBaseH(u,v+E)-WG.mlBaseH(u,v-E);
    let n,s=1,yaw=h1(i,j,f+4)*6.283;if(big){n=w<.30?'driftA':w<.55?'driftB':w<.9?'weed':w<.95?'husk':'nutdry';s=n==='weed'?.9+.4*h1(i,j,f+5):.8+.7*h1(i,j,f+5);if(n==='weed'||n[0]==='d')yaw=-Math.atan2(-gx,-gz)+(n==='weed'?(w-.5)*.6:(h1(i,j,f+6)-.5)*2.2+(h1(i,j,f+7)<.5?Math.PI:0));}else{n=SM.find(q=>w<q[1])[0];s=.8+.9*h1(i,j,f+5);}
    r={n,x:A.x+u,y,z:A.z+v,yaw,s,gx:gx/(2*E),gz:gz/(2*E)};}
  PL.cells.set(k,r);if(PL.cells.size>60000)PL.cells.clear();return r;}
/* how much nearer to the sun the sand asks for its shadow (the same numbers as in its own program), a little less */
const nearer=d=>typeof LIGHT!=='undefined'&&LIGHT.film?.027+d*.0011:.036;
/* how deep the sand has closed round it: what stands on its tips alone seems to float */
const bed=(n,P1)=>n[0]==='d'?.035:({coral:.016,husk:.018,nutdry:.016})[n]||(/^stone/.test(n)?.16*P1[n].mx[1]:.004);
function small(e,zoom,put){const A=WG.mlA;if(!A)return;free(1e9,1e9,0);const P1=S.F.small.part;for(const big of [true,false]){const c=big?9:.55,far=(big?60:S.reach.small)*zoom,gy=ground(e[0],e[2]);if(gy===null||e[1]-gy>far)continue;const u=e[0]-A.x,v=e[2]-A.z,n=Math.min(big?14:40,Math.ceil(far/c)),fw=R.camBasis.f;
  for(let i=Math.floor(u/c)-n;i<=u/c+n;i++)for(let j=Math.floor(v/c)-n;j<=v/c+n;j++){/* (behind the lens nothing is looked for) */if(((i+.5)*c-u)*fw[0]+((j+.5)*c-v)*fw[2]<-c*1.5&&Math.abs(fw[1])<.8)continue;const q=cell(i,j,big);if(!q||!P1[q.n])continue;const d=Math.hypot(q.x-e[0],q.y-e[1],q.z-e[2]);if(d>far)continue;
    const y=un([-q.gx,1,-q.gz]),x0=[Math.cos(q.yaw),0,-Math.sin(q.yaw)],z=un(cross(x0,y)),x=cross(y,z),s=q.s*Math.min(1,(far-d)/(far*.15)),M=axes(x.map(a=>a*s),y.map(a=>a*s),z.map(a=>a*s),[q.x-RO[0],q.y-RO[1]-bed(q.n,P1)*s,q.z-RO[2]]);const it=put(P1[q.n],[0,0,0,0],Z4,Z4,Z4,{scale:s});it.M=M;it.fix=1;it.f=.5;it.up=nearer(d);}}}
/* ---------- the torches: the stake, the stick bound to it, its glowing end ---------- */
function flares(e,zoom,put){const P1=S.F.flare.part;PL.flare=new Set();for(const f of FLARES.list||[]){if(!f.dir)continue;const d=Math.hypot(f.x-e[0],f.y+.7-e[1],f.z-e[2]);if(d>S.reach.flare*zoom)continue;if(!half(1-Math.max(0,(d/(S.reach.flare*zoom)-.8)/.2)))continue;PL.flare.add(f);
  /* the lean as the game has it: turned by a about the level line square to (ax, az), after the turn by yaw */
  const k=[f.az,0,-f.ax],a=f.a,C=Math.cos(a),D=Math.sin(a),rot=p=>{const c=cross(k,p),q=dot(k,p)*(1-C);return [p[0]*C+c[0]*D+k[0]*q,p[1]*C+c[1]*D+k[1]*q,p[2]*C+c[2]*D+k[2]*q];},cy=Math.cos(f.yaw),sy=Math.sin(f.yaw),x=rot([cy,0,-sy]),y=rot([0,1,0]),z=rot([sy,0,cy]),o=[f.x-RO[0],f.y-RO[1],f.z-RO[2]],up=.62*(f.tall-1);
  const it=(p,M,o)=>{const q=put(p,[0,0,0,0],Z4,Z4,Z4,Object.assign({scale:1,f:.5},o));q.M=M;q.fix=1;q.up=nearer(d);return q;};
  it(P1.stake,axes(x,y.map(v=>v*(.66+up)/.66),z,o));const O=V(o,y,up);it(P1.flare,axes(x,y,z,O));if(f.k>.01&&P1.ember)it(P1.ember,axes(x,y,z,O),{lit:14*(f.b||0)});}}
/* which of them are in the picture; the eye in the plant's own frame */
function plantDraw(E){let n=0;/* (their shadows fall from high up: the sun's own width has long smoothed what is finer than a finger) */if(E.shade&&!E.wide){E.wide=1;E.f*=2.2;}for(let i=0;i<PL.L.length;i++){const it=PL.L[i];
  if(!it.fix){const b=it.box,A=it.A;if(!it.B2){/* (its box in the picture's frame, once) */const r=it.how===5?(it.flat?2.2:0):1.8*(it.scale||1),h=it.how===5?it.flat?2.6:0:3.7*(it.scale||1);it.B2=b?[[b.mn[0]-RO[0],b.mn[1]-RO[1],b.mn[2]-RO[2]],[b.mx[0]-RO[0],b.mx[1]-RO[1],b.mx[2]-RO[2]]]:[[A[0]-r,A[1]-.5,A[2]-r],[A[0]+r,A[1]+h,A[2]+r]];}
    if(!boxVisible(E.F||(E.F=frustum(E.VP).map(a=>Array.from(a))),it.B2[0],it.B2[1]))continue;
    if(E.e){const x=E.e[0]-A[0],y=E.e[1]-A[1],z=E.e[2]-A[2],c=Math.cos(it.yaw),s=Math.sin(it.yaw),k=it.scale||1;it.eye=[(c*x-s*z)/k,y/k,(s*x+c*z)/k];if(it.how===5&&!it.flat){const h=it.D[0]/it.B[0];it.eye[1]=it.eye[1]>it.B[0]?it.eye[1]-it.B[0]+it.D[0]:it.eye[1]*h;it.eye[0]+=it.D[1]-it.B[1];}}
    it.all=1;}
  if(E.shade&&it.fix&&Math.max(...it.p.sz)*it.scale*E.k<2)continue;if(it.lit!==undefined&&UP.u.uLampK)gl.uniform1fv(UP.u.uLampK.loc,[it.lit,0,0,0,0,0,0,0]);
  if(it.p!==last.p){last.p=it.p;if(it.p.pic&&UP.samplers.uPic!==undefined)G.tex(UP,{uPic:it.p.pic});}
  if(it.fix&&!E.shade&&UP.u.uSalt)u4('uSalt',[S.dust,S.drops,S.wiped,it.up]);
  if(E.lift&&it.fix){const M=it.M,o=[M[12],M[13],M[14]],d=R.U.uSunDir;for(let i=0;i<3;i++)M[12+i]+=d[i]*it.up+(i===1?E.lift:0);n+=draw(it,null,E,0);M.set(o,12);}else n+=draw(it,null,E,0);}
  return n;}
/* ---------- the clods the tyres throw ----------
   The game's are chips with flat sides, made to be seen from afar. Here each is a lump of its soil, rounded and dented, turning as it flies. None in the closed cabin or under the bonnet, none right before the lens */
let lump=null;function clods(){if(!lump){let V=[[0,1,1.618],[0,-1,1.618],[0,1,-1.618],[0,-1,-1.618],[1,1.618,0],[-1,1.618,0],[1,-1.618,0],[-1,-1.618,0],[1.618,0,1],[-1.618,0,1],[1.618,0,-1],[-1.618,0,-1]].map(un),I=[0,1,8,0,8,4,0,4,5,0,5,9,0,9,1,1,6,8,8,6,10,8,10,4,4,10,2,4,2,5,5,2,11,5,11,9,9,11,7,9,7,1,1,7,6,3,6,7,3,7,11,3,11,2,3,2,10,3,10,6];
    for(let k=0;k<3;k++){const M=new Map(),J=[],mid=(a,b)=>{const q=Math.min(a,b)*1e5+Math.max(a,b);if(!M.has(q)){M.set(q,V.length);V.push(un([0,1,2].map(i=>V[a][i]+V[b][i])));}return M.get(q);};for(let i=0;i<I.length;i+=3){const [a,b,c]=[I[i],I[i+1],I[i+2]],x=mid(a,b),y=mid(b,c),z=mid(c,a);J.push(a,x,z,x,b,y,z,y,c,x,y,z);}I=J;}
    const w=(p,f,s)=>Math.sin(p[0]*f+s+1.3*Math.sin(p[1]*f*.8+s*2.1))*Math.sin(p[1]*f*1.1+s*1.7+Math.sin(p[2]*f*.7+s))*Math.sin(p[2]*f*.9+s*.6+Math.sin(p[0]*f*.6));V=V.map(p=>{const k=.80+.34*w(p,2.6,1.1)+.16*w(p,5.7,4.2)+.07*w(p,13.1,2.7);return [p[0]*k,p[1]*k*.85,p[2]*k];});
    const N=V.map(()=>[0,0,0]);for(let i=0;i<I.length;i+=3){const a=V[I[i]],n=cross(sub(V[I[i+1]],a),sub(V[I[i+2]],a));for(let k=0;k<3;k++)for(let e=0;e<3;e++)N[I[i+k]][e]+=n[e];}lump=makeMesh({pos:new Float32Array(V.flat()),nrm:new Float32Array(N.map(un).flat()),col:new Float32Array(V.flatMap(()=>[1,1,1,0])),mat:new Float32Array(V.length).fill(MAT.COL),idx:new Uint16Array(I)});}
  const e=R.U.uCam,A=GAME.car?inv(carMatrix(GAME.car)):null;let n=0;for(const p of FX){if(p.kind!=='mud'||!(p.s>0))continue;const c=[p.x-RO[0],p.y-RO[1],p.z-RO[2]],d=Math.hypot(c[0]-e[0],c[1]-e[1],c[2]-e[2]);if(d<.55+p.s)continue;if(A){const q=at(A,c),z=Math.abs(q[2]);if(q[0]>-2.35&&q[0]<2.15&&q[1]<2.1&&(q[1]>.62&&z<.70||q[1]>1.12&&z<.97))continue;}
    const o=n++*12,y=p.yaw,s=p.s*.64,/* (the island's earth is brown here; the game's is the red of its old deserts) */b=p.soil==='loam'?p.r/MLS.col.loam[0]:0,q=b?[.17*b,.122*b,.08*b]:[p.r,p.g,p.b];FX_BUF.set([...c,y+p.life*(3+y),s*(.75+.5*(y*1.7%1)),s*(.7+.45*(y*2.9%1)),s*(.75+.5*(y*4.3%1)),0,q[0]*S.clod,q[1]*S.clod,q[2]*S.clod,0],o);}
  if(!n)return 0;setInst(lump,FX_BUF.subarray(0,n*12));gl.uniform1f(CUR.u.uInst,1);drawMeshI(lump);gl.uniform1f(CUR.u.uInst,0);return n*1280;}
/* how near to the lens the picture may begin. As near as something is: a hand on the wheel, a leaf, the sand under a low lens. With nothing near as far off as in the game, or far things would lose their depth */
const front=()=>{const q=SET.last;if(!q||!GAME.car)return .3;const e=q.eye,t=GAME.car,M=carMatrix(t),x=e[0]-RO[0]-M[12],y=e[1]-RO[1]-M[13],z=e[2]-RO[2]-M[14],o=(k,a,b)=>{const v=M[k]*x+M[k+1]*y+M[k+2]*z;return Math.max(a-v,0,v-b);};let d=Math.hypot(o(0,-2.4,2.5),o(4,0,2.4),o(8,-1.1,1.1));
  FLOOR.y=-1e9;t.world.groundAt(e[0],e[2],FLOOR);d=Math.min(d,e[1]-FLOOR.y);{const w=mlWL(e[0],e[2]);if(w>-90)d=Math.min(d,Math.abs(e[1]-MLS.h0-w));}for(const i of PL.L){if(d<=0)break;const c=i.fix?[i.M[12],i.M[13],i.M[14]]:i.A,r=i.fix?Math.max(...i.p.sz)*i.scale*.6:i.box?5:1.5*(i.scale||1);const b=i.box;d=Math.min(d,b?Math.hypot(Math.max(b.mn[0]-e[0],0,e[0]-b.mx[0]),Math.max(b.mn[1]-e[1],0,e[1]-b.mx[1]),Math.max(b.mn[2]-e[2],0,e[2]-b.mx[2])):Math.hypot(c[0]+RO[0]-e[0],c[2]+RO[2]-e[2])-r);}
  return Math.min(.3,Math.max(.04,d*.5));};
/* ================= THE RENDERER'S DOORS ================= */
const off=()=>!S.ready||showActive()||!SET.on;
const it={
  prepare(){S.tris=S.shade=S.draws=0;if(off()){now=old=null;PL.L.length=0;return;}if(landSeen!==P_LAND){landSeen=P_LAND;if(made!==key())programs();}lay();
    /* (a shadow map need not be finer than the picture can show from where the lens is) */{const U=R.U,m=S.floor||[0,0,0],d=Math.max(.25,Math.hypot(U.uCam[0]-m[0],U.uCam[1]-m[1],U.uCam[2]-m[2])-2.5);S.least=1.3*S.fine*d/eyeOf(U,R.H||U.uRes[1]).k;}plants();see();},
  /* into every map of the sun and of the lamps; the truck not into its own lamps' */
  shadow(R,Pd,VP,kind,k){if(off()||CARHOOK.skip0&&(kind==='hl'||k===0)/* (the renderer goes round twice; the second time these go nowhere) */)return;UP=G.use(P.D);G.uni(P.D,'uVP',VP);G.tex(P.D,{uMat:matT,uPie:pieT});gl.disable(gl.CULL_FACE);const E=sunOf(VP,kind==='hl'?R.Q.hl:R.Q.csm||1024);E.shade=1;E.dir=R.U.uSunDir;E.broad=R.U.uSunSoft>.02;E.le=R.U.uCam;const true_=typeof LIGHT!=='undefined'&&LIGHT.film,close=true_&&LIGHT.closing;if(kind!=='hl'){E.vis=VIS.sun;E.area=VIS.sa;}if(kind==='hl'){E.e=R.hlPos;E.k=R.Q.hl*.5;}last.p=null;
    /* (with the light half's close map round the truck, the game's own three only show its shadow where that one ends: a coarse truck will do) */const f=E.f;if(true_&&!close&&kind!=='hl'&&LIGHT.covers(R)){E.f=Math.max(f,.051*E.k/S.shadeFine);E.bare=1;E.vis=null;}
    if(kind!=='hl'){S.shade+=truck(E,0,true,E.bare?HID:null);/* tinted glass keeps back a third of the sun: it stands in its way in a third of the sub pictures */if(R.sub&&R.sub.n>3&&(R.sub.i*.61803398875+.2)%1<.32)S.shade+=truck(E,1,true);}E.f=f;/* (of the plants, too, the two far maps show no more than the outside: their dots are as wide as a leaf, and the sun's width makes it soft) */E.bare=+(true_&&!close&&k>0);if(kind!=='hl')E.vis=VIS.sun;
    /* (the sand asks these maps a little above itself and three centimetres nearer to the sun, or it would be speckled by its own coarse stand-in. A shell is smaller than that and would have no shadow at all: what lies on the sand is moved by the same, and its own faces ask from as much further out) */if(kind!=='hl')E.lift=!true_&&k!==undefined?.02+.03*k*k:close?2.1/E.k+.0004:2.2/E.k;S.shade+=plantDraw(E);gl.bindVertexArray(null);G.use(Pd);},
  /* and into the small pictures that say what stands in the way of the sky (src/light.js): as coarse as they are */
  sky(R,VP,what,near){/* near: how wide a dot is, when they are drawn only round what the lens is close to: there nothing is left out */if(off()||what==='truck'&&!now)return;UP=G.use(P.D);G.uni(P.D,'uVP',VP);G.tex(P.D,{uMat:matT,uPie:pieT});gl.disable(gl.CULL_FACE);const E=sunOf(VP,R.Q.csm);E.shade=1;E.wide=1;E.bare=1;E.min=0;E.f=(near?near*S.skyFine:what==='truck'?.081:.131)*E.k/S.shadeFine;last.p=null;
    S.open[what==='truck'?0:1]+=what==='truck'?truck(E,0,true,near?null:HID):plantDraw(E);gl.bindVertexArray(null);G.use(R.P.depth);},
  opaque(R,U,texs){if(off())return;const E=eyeOf(U,U.uRes[1]);E.vis=VIS.eye;E.area=VIS.ea;E.tidy=1;gl.disable(gl.CULL_FACE);gl.enable(gl.DEPTH_TEST);last.p=null;if(now){if(S.dots)S.tris+=dots(PICT(R),U,texs,E);else{use(P.T,U,texs,1);S.tris+=truck(E,0,false);}}if(PL.L.length){if(S.dots&&P.Y)S.tris+=greens(PICT(R),U,texs,E);else{use(P.Q,U,texs,3);S.tris+=plantDraw(E);}}gl.bindVertexArray(null);},
  /* the panes and the lamps' glasses, after all that stands behind them; the picture's own distances stay */
  glass(R,U,texs){if(off()||!now)return;use(P.G,U,texs,1);gl.enable(gl.BLEND);gl.blendFuncSeparate(gl.ONE,gl.ONE_MINUS_SRC_ALPHA,gl.ZERO,gl.ONE);gl.enable(gl.DEPTH_TEST);gl.depthMask(false);gl.enable(gl.CULL_FACE);const E=eyeOf(U,U.uRes[1]);
    S.tris+=panes(E);gl.cullFace(gl.BACK);gl.disable(gl.CULL_FACE);gl.blendFunc(gl.ONE,gl.ONE_MINUS_SRC_ALPHA);gl.bindVertexArray(null);}};
/* upside down in the water (src/sheet.js draws that picture) */
function mirror(R,U,texs){if(off())return;const E=eyeOf(U,U.uRes[1]);E.f*=2;const s=R.sub;
  /* (what of them the water shows at all: once for a picture, like for the lens itself. The cabin, the frame and the springs are not in it) */
  if(s&&s.n>3){if(!s.i){const f=gl.getParameter(gl.FRAMEBUFFER_BINDING),v=gl.getParameter(gl.VIEWPORT),w=Math.min(NUM,U.uRes[0]),h=Math.min(NUM,Math.round(w*U.uRes[1]/U.uRes[0]));gl.disable(gl.SCISSOR_TEST);number(U.uVP,U.uCam,E.k*h/U.uRes[1],w,h,VIS.mir,true);VIS.ma=(U.uRes[0]/w)**2;
      G.bind(null);gl.bindFramebuffer(gl.FRAMEBUFFER,f);gl.viewport(...v);gl.enable(gl.SCISSOR_TEST);gl.depthFunc(gl.LEQUAL);}E.vis=VIS.mir;E.area=VIS.ma;}
  gl.disable(gl.CULL_FACE);last.p=null;
  /* (the same two steps as for the picture itself, on sheets of its own) */
  const fb=gl.getParameter(gl.FRAMEBUFFER_BINDING),box=gl.getParameter(gl.SCISSOR_BOX),z=gl.getFramebufferAttachmentParameter(gl.FRAMEBUFFER,gl.DEPTH_ATTACHMENT,gl.FRAMEBUFFER_ATTACHMENT_OBJECT_NAME),[w,h]=U.uRes,O={D:DB,z:{t:z,target:gl.TEXTURE_2D,w,h},back:()=>{gl.bindFramebuffer(gl.FRAMEBUFFER,fb);gl.viewport(0,0,w,h);},cut:Math.min(h,box[1]+box[3])};
  if(now){S.tris+=dots(O,U,texs,E);/* its panes are dark there */use(P.G,U,texs,1);truck(E,1,false);}if(PL.L.length){if(P.Y)S.tris+=greens(O,U,texs,E);else{use(P.Q,U,texs,3);S.tris+=plantDraw(E);}}gl.bindVertexArray(null);}
function hook(){/* (first of all: the game's own palms, reeds and stakes ask what stands here before they are laid out) */if(!R.extra.includes(it))R.extra.unshift(it);}
/* the game asks here whether to leave its own out */
const palm=i=>PL.palm.has(i),reed=i=>PL.reed.has(i),torch=f=>!!(PL.flare&&PL.flare.has(f));
/* for the tests: every eye against the length it was made for, the truck in any pose */
const info=()=>({ready:S.ready,ms:S.ms,missing:S.missing,files:Object.fromEntries(Object.entries(S.F).map(([k,f])=>[k,Object.fromEntries(Object.entries(f.part).map(([n,p])=>[n,[p.N,...p.n]]))])),tris:S.tris,shade:S.shade,open:S.open,draws:S.draws,plants:PL.L.length});
/* (for the tools: this file read again while the set is open takes over what the old one had loaded) */
const adopt=o=>{const i=R.extra.indexOf(o.it);if(i>=0)R.extra.splice(i,1);S.F=o.F;S.ms=o.ms;S.missing=o.missing;S.trees=o.trees;{const k=o.kept();if(Array.isArray(k))[matT,pieT]=k;else({matT,pieT,matN,matD,pieN,pieD}=k);}G=R.G;MD=gl.getExtension('WEBGL_multi_draw');landDrop(Object.values(o.P));programs();if(S.F['truck-body'])S.rig=rigs();hook();S.ready=true;return S;};
return Object.defineProperties(Object.assign(S,{S,adopt,kept:()=>({matT,pieT,matN,matD,pieN,pieD}),load,want,bring,again,truckAt:rig,mirror,mine,palm,reed,torch,front,clods,cell,info,it,PL,programs,VIS}),{now:{get:()=>now,configurable:true},P:{get:()=>P,configurable:true}});
})();
SET.film={truck:true,plants:true};SET.load.push(MODELS.bring);
