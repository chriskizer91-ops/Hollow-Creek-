/* FIRST LIGHT: the trial film of the set. The last of the night over still water, the blue mud, the first violet, and the sun. 16 seconds, no music */
/* what the wheels throw: how much of it is fine mist, and how thick the finest drops lie. Slow in a finger of water throws next to none, and too much hides the wheels */
const air=(mist,veil)=>()=>{THROW.mist=mist;THROW.veil=veil;};
const south=[[-300,1500],[-299,1580],[-302,1660],[-300,1740],[-298,1830],[-300,1920]];
F.take('far',{u:-352,v:1775,yaw:-Math.PI/2,hour:4.7,hands:F.follow([[-352,1775],[-350,1850],[-350,1930],[-352,2010]],{v:16,max:12})});
F.take('blue',{u:225,v:1735,yaw:-.9,hour:4.75,hands:F.follow([[225,1735],[250,1768],[285,1790],[300,1830],[270,1862],[230,1850]],{v:13,max:9})});
F.take('south',{u:-300,v:1500,yaw:-Math.PI/2,hour:6.2,hands:F.follow(south,{v:19,max:14})});
F.take('east',{u:-540,v:1520,yaw:0,hour:6.2,hands:F.follow([[-540,1520,13],[-470,1520,12],[-450,1520.6,10],[-420,1524.4,8.5],[-380,1526,8.5],[-300,1529,8.5]],{v:12,max:14})});
F.shot('still',0,3.6,{take:'far',at:6.7,shutter:.35,each:air(1,1),cam:F.stand([-400,1893,.42],{mm:32,look:[-340,1893,4.5],hand:.004})});
F.shot('blue',3.6,6.6,{take:'blue',at:3,soft:2,shutter:.35,each:air(.2,.3),cam:F.glide({d:4.8,az:150,el:4,mm:26,k:7,aim:[.2,-.25,.2]},{d:4.2,az:132,el:3})});
F.shot('violet',6.6,9.2,{take:'south',at:4.4,hour:5.35,soft:3,shutter:.35,bright:1.12,each:air(.5,.6),cam:F.glide({d:2.7,az:104,el:2,mm:30,k:12,aim:[1.35,-.45,.75],hand:.01},{d:2.4,az:92,el:1.5})});
F.shot('sun',9.2,12.4,{take:'south',at:6,hour:6.18,soft:2,shutter:.4,each:air(.5,.6),cam:F.glide({d:8.6,az:98,el:2.4,mm:38,k:5,aim:[.1,.05,0]},{d:7.6,az:80,el:2})});
F.shot('gone',12.4,16,{take:'east',at:7.6,hour:6.12,bright:.8,each:air(.16,1),cam:F.stand([-452,1523.4,.5],{mm:32,ease:7,aim:[0,.1,0]})});
F.show={title:{text:'SALT PAN',a:.7,b:2.9,out:3.55},credit:{text:'NOIZY STUDIO PRODUCTIONS',a:13.6,b:15.8,y:.88,dim:.35},fade:[15.3,16]};
