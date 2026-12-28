/* FIRST LIGHT: the trial film of the set. Out of the night over the still water, across the blue mud, and along the beach as the sun comes up. 14 seconds, no music */
F.take('night',{u:-1800,v:700,yaw:-.675,hour:4.4,hands:F.follow([[-1800,700],[-1740,748],[-1660,800],[-1570,900],[-1480,1000]],{v:17,max:9})});
F.take('blue',{u:225,v:1735,yaw:-.9,hour:4.75,hands:F.follow([[225,1735],[250,1768],[285,1790],[300,1830],[270,1862],[230,1850]],{v:12,max:9})});
F.take('beach',{u:-30,v:700,yaw:-.08,hour:6.35,hands:F.follow([[-30,700],[20,704],[70,712],[130,712],[200,700]],{v:16,max:9})});
F.shot('far',0,4,{take:'night',at:2.5,cam:F.glide({d:17,az:205,el:9,mm:30,k:2},{d:12,az:190,el:5})});
F.shot('glow',4,8,{take:'blue',at:2.5,soft:4,cam:F.glide({d:5.2,az:118,el:6,mm:28,k:9,aim:[.6,-.25,.2]},{d:4.4,az:100,el:4})});
F.shot('sun',8,14,{take:'beach',at:2,soft:3,cam:F.glide({d:9,az:62,el:3,mm:40},{d:7.4,az:40,el:2.4})});
F.show={title:{text:'SALT PAN',a:1.1,b:3.2,out:3.9},credit:{text:'NOIZY STUDIO PRODUCTIONS',a:11.2,b:13.7},fade:[13.3,14]};
