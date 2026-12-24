def apply(r,S):
    r('<small class="tagw">One Map</small>','<small class="tagw">Hollow Creek</small>')
    r("  document.title='Redline County';","  document.title='Redline County: Hollow Creek';")
    r("#rcJobs,#gfx,#res,#rcMore,#rcRec{display:none!important}","#rcJobs,#gfx,#res,#rcMore,#rcRec,section:has(>#gCars),section:has(>#mCars),#gPresets [data-hcx],#menu .wallet,.tab[data-tab=drive] section:has(#mTraffic),.tab[data-tab=drive] section:has(#mPolice){display:none!important}")
    r("function hcTaskCard(){","setInterval(()=>{const g=$('gPresets');if(g)for(const b of g.children)if(/sleeper|race/i.test(b.textContent)&&!b.dataset.hcx)b.dataset.hcx=1;},400);\nfunction hcTaskCard(){")
