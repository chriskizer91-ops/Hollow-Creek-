()=>__ev(`(()=>{const out={},bare=f=>String(f).replace(/\\/\\*[\\s\\S]*?\\*\\//g,'').replace(/\\s+/g,''),hash=s=>{let h=2166136261;for(let i=0;i<s.length;i++){h^=s.charCodeAt(i);h=Math.imul(h,16777619);}return (h>>>0).toString(16)+' ('+s.length+' letters)';};
 out['traction starts at 200%']=DEV_ALL0;out['traction steps']=DEV_STEPS;
 for(const k of ['crawler','stock']){const i=rigBuild('suv',presetRig(k)),c=buildChassis(i,null),e=specOf(i),n=k==='stock'?'Stock SUV: ':'Rock & Mud: ';
  out[n+'weight, height of its weight, wheelbase']=[c.mass,c.hcg,c.wb];out[n+'springs and shocks']=c.susp;out[n+'engine']=[Math.round(e.peak.hp),Math.round(e.peak.tq),e.redline,e.fd,e.gears];out[n+'every other number of its chassis']=hash(JSON.stringify(c,(q,v)=>typeof v==='number'?+v.toPrecision(9):v));}
 out['tyre grip on each ground']=[HC7L,HC7M];out['where the engines drown (air intakes)']=typeof ML_INTAKE!=='undefined'?ML_INTAKE:null;
 const F={'code: the truck, step by step':()=>Vehicle.prototype.step,'code: the tyres':()=>tyreForce,'code: the wheels':()=>hc7Wheel,'code: a truck\\'s weight and size':()=>hc7Of,'code: the soil under a tyre':()=>mlStepCar,'code: skipping on water':()=>hcPlane,'code: slow motion':()=>hcSlow,'code: filling ruts':()=>mlFillTick};
 for(const k in F){let f=null;try{f=F[k]();}catch(e){f=null;}out[k]=typeof f==='function'?hash(bare(f)):'missing';}
 return JSON.stringify(out);})()`)
