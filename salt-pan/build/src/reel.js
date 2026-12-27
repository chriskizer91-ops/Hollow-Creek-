/* THE REEL: pictures into a film file (mp4), inside the page. Chrome's own video encoder does the squeezing (on a graphics card its own part does it), this writes the file round it.
     const f=await REEL.open({w,h,fps,mbps})    w and h even; throws if this browser has no encoder for that size
     await f.add(canvas)                         the next picture; waits by itself when the encoder is behind
     const blob=await f.close()                  the whole film; f.drop() lets go of it unfinished
     REEL.save(blob,'name.mp4')
   Every picture has the same length, a second starts with a whole picture (so it can be cut anywhere), and the file says which kind of colours it holds. */
const REEL=(()=>{
const T=new TextEncoder(),cat=a=>{let n=0;for(const q of a)n+=q.length;const o=new Uint8Array(n);n=0;for(const q of a){o.set(q,n);n+=q.length;}return o;};
const u=(...v)=>{const o=new Uint8Array(v.length*4);v.forEach((x,i)=>{o[i*4]=x>>>24;o[i*4+1]=x>>>16;o[i*4+2]=x>>>8;o[i*4+3]=x;});return o;},b=(...v)=>new Uint8Array(v),h2=(...v)=>{const o=new Uint8Array(v.length*2);v.forEach((x,i)=>{o[i*2]=x>>>8;o[i*2+1]=x;});return o;};
const big=n=>[Math.floor(n/4294967296),n>>>0],box=(name,...a)=>{const d=cat(a);return cat([u(d.length+8),T.encode(name),d]);},full=(name,v,fl,...a)=>box(name,u(v<<24|fl),...a);
const MTX=u(65536,0,0,0,65536,0,0,0,1073741824);
/* the numbers a film file has for its colours */
const PRI={bt709:1,bt470bg:5,smpte170m:6,bt2020:9,smpte432:12},TRF={bt709:1,smpte170m:6,'iec61966-2-1':13,linear:8,pq:16,hlg:18},MAT={rgb:0,bt709:1,bt470bg:5,smpte170m:6,'bt2020-ncl':9};
const colr=c=>c&&PRI[c.primaries]&&MAT[c.matrix]!==undefined?box('colr',T.encode('nclx'),h2(PRI[c.primaries],TRF[c.transfer]||1,MAT[c.matrix]),b(c.fullRange?128:0)):b();
/* the index of the film. q: w h fps, codec, desc (what the decoder needs to know first), cs colours, size[], key[] (numbers of whole pictures), pts[] (when each is shown, in pictures), at: where the first one starts */
function moov(q){const n=q.size.length,ts=q.fps*512,dur=Math.round(n/q.fps*1000),off=[];let o=q.at;for(const s of q.size){off.push(o);o+=s;}
  const wide=o>4294967295,late=q.pts.some((p,i)=>p!==i),vp=q.codec.split('.');
  const conf=q.codec.startsWith('vp09')?full('vpcC',1,0,b(+vp[1]||0,+vp[2]||51,((+vp[3]||8)<<4)|2|(q.cs&&q.cs.fullRange?1:0),PRI[q.cs&&q.cs.primaries]||1,TRF[q.cs&&q.cs.transfer]||1,MAT[q.cs&&q.cs.matrix]??1),h2(0)):box('avcC',q.desc);
  const entry=box(q.codec.slice(0,4),b(0,0,0,0,0,0),h2(1),new Uint8Array(16),h2(q.w,q.h),u(0x480000,0x480000,0),h2(1),new Uint8Array(32),h2(24,65535),conf,colr(q.cs),box('pasp',u(1,1)));
  const stbl=box('stbl',full('stsd',0,0,u(1),entry),full('stts',0,0,u(1,n,512)),late?full('ctts',1,0,u(n),u(...q.pts.flatMap((p,i)=>[1,(p-i)*512]))):b(),full('stss',0,0,u(q.key.length,...q.key.map(k=>k+1))),full('stsc',0,0,u(1,1,1,1)),full('stsz',0,0,u(0,n),big32(q.size)),wide?full('co64',0,0,u(n),big32(off.flatMap(big))):full('stco',0,0,u(n),big32(off)));
  const minf=box('minf',full('vmhd',0,1,h2(0,0,0,0)),box('dinf',full('dref',0,0,u(1),full('url ',0,1))),stbl);
  const mdia=box('mdia',full('mdhd',0,0,u(0,0,ts,n*512),h2(0x55c4,0)),full('hdlr',0,0,u(0),T.encode('vide'),u(0,0,0),T.encode('SALT PAN\0')),minf);
  return box('moov',full('mvhd',0,0,u(0,0,1000,dur,65536),h2(256,0),u(0,0),MTX,u(0,0,0,0,0,0,2)),box('trak',full('tkhd',0,3,u(0,0,1,0,dur,0,0),h2(0,0,0,0),MTX,u(q.w*65536,q.h*65536)),mdia));}
/* (long lists without spreading them into a call: an hour of film has more pictures than a call takes) */
function big32(a){const o=new Uint8Array(a.length*4),v=new DataView(o.buffer);for(let i=0;i<a.length;i++)v.setUint32(i*4,a[i]>>>0);return o;}
const HEAD=box('ftyp',T.encode('isom'),u(512),T.encode('isomiso2avc1mp41'));
/* the whole file: head, a box with the pictures (its length in eight bytes: a long film in 4K passes four gigabytes), the index */
function file(q,parts){let n=16;for(const s of q.size)n+=s;q.at=HEAD.length+16;return new Blob([HEAD,cat([u(1),T.encode('mdat'),u(...big(n))]),...parts,moov(q)],{type:'video/mp4'});}
const KINDS=[['avc1.640034',{avc:{format:'avc'}}],['avc1.640033',{avc:{format:'avc'}}],['avc1.4d0034',{avc:{format:'avc'}}],['avc1.42e034',{avc:{format:'avc'}}],['vp09.00.51.08',{}]];
async function kind(w,h,fps,mbps){if(typeof VideoEncoder==='undefined')return null;
  for(const hw of ['prefer-hardware','no-preference'])for(const [codec,x] of KINDS){const c={codec,width:w,height:h,framerate:fps,bitrate:mbps*1e6,bitrateMode:'variable',latencyMode:'quality',hardwareAcceleration:hw,...x};
    try{const s=await VideoEncoder.isConfigSupported(c);if(s.supported)return c;}catch(_){}}
  return null;}
/* enough for spray and grain: about a third of a bit for every dot at 30 pictures a second */
const rate=(w,h,fps)=>Math.max(12,Math.min(220,Math.round(w*h*fps*(fps>40?.2:.3)/1e6)));
async function open({w,h,fps=30,mbps}){w&=~1;h&=~1;mbps=mbps||rate(w,h,fps);const c=await kind(w,h,fps,mbps);if(!c)throw Error('This browser cannot make a film of '+w+' x '+h);
  const q={w,h,fps,codec:c.codec,desc:null,cs:null,size:[],key:[],pts:[]},parts=[];let hold=[],held=0,n=0,bad=null,bytes=0;
  const put=()=>{if(hold.length){parts.push(new Blob(hold));hold=[];held=0;}};
  const enc=new VideoEncoder({error:e=>{bad=bad||e;},output:(ch,m)=>{const d=new Uint8Array(ch.byteLength);ch.copyTo(d);const g=m&&m.decoderConfig;if(g&&!q.size.length){if(g.description){const s=g.description;q.desc=new Uint8Array(s.buffer?s.buffer.slice(s.byteOffset,s.byteOffset+s.byteLength):s.slice(0));}q.cs=g.colorSpace||null;}
    if(ch.type==='key')q.key.push(q.size.length);q.size.push(d.length);q.pts.push(Math.round(ch.timestamp*fps/1e6));hold.push(d);held+=d.length;bytes+=d.length;/* (big lumps go to a blob, which Chrome keeps on the disk and not in the memory) */if(held>3.2e7)put();}});
  enc.configure(c);
  return {codec:c.codec,mbps,w,h,fps,get n(){return n;},get bytes(){return bytes;},
    async add(canvas){if(bad)throw bad;const f=new VideoFrame(canvas,{timestamp:Math.round(n*1e6/fps),duration:Math.round(1e6/fps),alpha:'discard'});try{enc.encode(f,{keyFrame:n%fps===0});}finally{f.close();}n++;
      while(enc.encodeQueueSize>3&&!bad)await new Promise(r=>setTimeout(r,2));if(bad)throw bad;},
    async close(){await enc.flush();enc.close();if(bad)throw bad;put();return file(q,parts);},
    drop(){try{enc.close();}catch(_){}hold=[];parts.length=0;}};}
function save(blob,name){const a=document.createElement('a'),url=URL.createObjectURL(blob);a.download=name;a.href=url;document.body.appendChild(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(url),6e5);}
return {open,save,kind,rate,file};
})();
