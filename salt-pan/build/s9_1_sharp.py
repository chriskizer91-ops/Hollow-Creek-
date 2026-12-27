"""Step 9, part 1. The picture stays sharp on the phone. The phone's browser has no clock for the chip, so the game used a flag at the end of each picture (the fence) as one. On the owner's
phone the flag says 36 ms where a picture takes 20: it counts the wait in the queue as well. So the sharpness sat at its lowest for nothing, and the self-tuning, which goes by the sharpness,
took away shadows, palms and a third of the spray. Now only pictures that really come late bring the sharpness down, and it goes all the way up again."""
def apply(r,S):
    # the flag is no clock: go by late pictures, counted in real time (slow motion stretches dt)
    r("""  const sc=RESO.update(dt*1000,sh?R.gpuMs:-1);""","""  const flag=R.gpuSrc==='fence'&&(DEVW.gpuT||'auto')==='auto';if(flag&&R.gpuMs>0)RESO.lat=RESO.lat>0?RESO.lat*.9+R.gpuMs*.1:R.gpuMs;
  const sc=RESO.update(flag?FRAME_MS:dt*1000,sh&&!flag?R.gpuMs:-1);""")
    r("let LAST=0,LAST_RAW=0;","let LAST=0,LAST_RAW=0,FRAME_MS=16;")
    r("  if(HCST.fr&&LAST)HCST.fr.push(ts-LAST);const JS0=performance.now();","  FRAME_MS=LAST?Math.min(100,ts-LAST):16;if(HCST.fr&&LAST)HCST.fr.push(ts-LAST);const JS0=performance.now();")
    # by late pictures: one in six is too many; each time the same sharpness fails, it waits twice as long before it tries again; and the last bit up to the top is no longer left out
    r("""            this.badMs = 15e3;
""","""            this.badMs = this.badW = Math.min(24e4, (this.badW || 7500) * 2);
            this.topMs = 0;
""")
    r("this.slowMs = Math.max(0, (this.slowMs || 0) - frameMs * 0.5);","this.slowMs = Math.max(0, (this.slowMs || 0) - frameMs * 0.3);\n          if (s >= this.max - 1e-6 && (this.topMs = (this.topMs || 0) + frameMs) > 6e4) this.badW = 0;")
    r("            if (s + 0.05 <= cap + 1e-6) s += 0.05;","            if (s < cap - 1e-6) s = Math.min(cap, s + 0.05);")
    # a phone that has plainly room for 60 may still go up: there the flag is good enough, as it only ever says too much
    r("  const g=RESO.gpuSm,q=RESO.min/","  const g=RESO.gpuSm>0?RESO.gpuSm:RESO.lat||-1,q=RESO.min/")
    # "running slow" was said to a phone that kept its 30 pictures a second
    r("RESO.scale<=RESO.min+.001&&APP.fps<34)GFXW.t+=dt;","RESO.scale<=RESO.min+.001&&APP.fps<Math.min(34,RESO.target*.85))GFXW.t+=dt;")
    # the card: how far the game had thinned itself out before the test, and what the longest picture of the drive kept the processor busy with
    r("  perfEnd(dt);if(HCST.fr)(HCST.pr||(HCST.pr=[])).push(performance.now()-JS0);","  perfEnd(dt);if(HCST.fr){const v=performance.now()-JS0;(HCST.pr||(HCST.pr=[])).push(v);if(v>(HCST.pw||0)){HCST.pw=v;HCST.ps=Array.from(PS.prev);}}")
    r("HCST.fr=[];HCST.pr=[];await wait(quick?1500:8000);","HCST.fr=[];HCST.pr=[];HCST.pw=0;HCST.ps=null;await wait(quick?1500:8000);")
    r("O.gpu=R.gpuMs;O.src=R.gpuSrc;","O.gpu=R.gpuMs;O.src=R.gpuSrc;O.thin=was.step;O.long=HCST.pw;O.busy=(HCST.ps||[]).map((v,i)=>[PSN[i].toLowerCase(),v]).filter(a=>a[1]>=.5&&a[0]!=='trees').sort((a,b)=>b[1]-a[1]).slice(0,4).map(a=>a[0]+' '+a[1].toFixed(1)).join(', ');")
    r(" · noise ${O.noise}</div>`)"," · noise ${O.noise} · thinned ${O.thin||0}${O.busy?'<br>longest picture '+f1(O.long||0)+' ms: '+O.busy:''}</div>`)")
    r("const ML_BUILD='Salt Pan · step 8';","const ML_BUILD='Salt Pan · step 9.1';")
