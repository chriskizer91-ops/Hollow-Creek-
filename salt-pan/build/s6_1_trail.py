"""Step 6, part 1. What the wheels leave: fine waves and churned water behind every tyre, the mud that glows blue, and its light on the truck from below (src/trail.js)."""
import os
SRC=os.path.dirname(os.path.abspath(__file__))+'/src/'
def apply(r,S):
    r("const SHEET=(()=>{",open(SRC+'trail.js',encoding='utf8').read().rstrip('\n')+"\nconst SHEET=(()=>{")
    # each wheel tells where it is, after the soil has been pressed; the driving reads nothing of it, and the tyres' own code (protected) is not touched
    r("function mlCars(dt,t){MLS.clock+=dt;mlStepCar(dt,t);","function mlCars(dt,t){MLS.clock+=dt;mlStepCar(dt,t);TRAIL.car(t);")
    r("mlStepCar(dt,o);o.mlDirt=","mlStepCar(dt,o);TRAIL.car(o);o.mlDirt=")
    # small lamps: one under each axle, and one behind, where both tracks are brightest, for the tailgate
    r("  if(SKY.lightsOn&&t.build.underglow&&t.build.glow){","""  if(SHEET.glow>0){const q=TRAIL.under(t,Math.min(.1,LAND.dt||1/60));for(let i=0;i<2;i++){const k=q[i]*SHEET.glow*TRAIL.up,A=t.wheels[i*2].cp,B=t.wheels[i*2+1].cp;
    if(k>.004&&A&&B)L.dyn.push({pos:[(A[0]+B[0])/2-RO[0],(A[1]+B[1])/2+.16-RO[1],(A[2]+B[2])/2-RO[2]],r:3.2,col:[.05*k,.55*k,k],type:0});if(k>.004&&i&&A&&B)L.dyn.push({pos:[(A[0]+B[0])/2-F[0]*1.95-RO[0],(A[1]+B[1])/2+.10-RO[1],(A[2]+B[2])/2-F[2]*1.95-RO[2]],r:3.4,col:[.02*k,.30*k,.55*k],type:0});}}
  if(SKY.lightsOn&&t.build.underglow&&t.build.glow){""")
