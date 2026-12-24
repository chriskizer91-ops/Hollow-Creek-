def apply(r,S):
    # splashes take the creek's colour: less white, thinner; the drops small and glassy
    r("    c=(vLi*vec3(.183,.168,.137)+uSkyHor*.29)*(1.+.84*rim);\n    c+=uSunCol*(.052+.21*rim)*smoothstep(.59,.92,grain);","    c=(vLi*vec3(.150,.128,.092)+uSkyHor*vec3(.13,.13,.12))*(1.+.7*rim);\n    c+=uSunCol*(.014+.075*rim)*smoothstep(.59,.92,grain);a*=.74;")
    r("    c=mix(vC.rgb*vLi*.57,uSkyHor*.66+vLi*.25,.26+.63*lip);\n    c+=(uSunCol*.22+vLi*.53)*(glint+.32*lip);","    c=mix(vC.rgb*vLi*.5,uSkyHor*.24+vLi*.10,.2+.5*lip);\n    c+=(uSunCol*.07+vLi*.16)*(glint+.2*lip);a*=.72;")
    r("      c*=vec3(.73,.8,.89)*(.86+.35*facing);","      c*=vec3(.50,.49,.44)*(.82+.6*facing);a*=.72;")
    r("PUFF_BUF[o+4]=p.s*(p.kind==='water'?.93:","PUFF_BUF[o+4]=p.s*(p.kind==='water'?.58:")
    r("PUFF_BUF[o+6]=Math.min(2.6,sp*.0047/Math.max(.022,p.s));","PUFF_BUF[o+6]=Math.min(4.2,sp*.0075/Math.max(.018,p.s));")
    # clods: broken lumps, every one its own shape, not little balls
    r("const mb=new MB();mb.blob([0,0,0],1,1,1,[1,1,1],0,MAT.COL);FX_MESH=mb.build();","const mb=new MB();mb.blob([0,0,0],1,1,1,[1,1,1],0,MAT.COL);{const P=mb.p,h=(a,b,c)=>{const s=Math.sin(Math.round(a*50)*12.99+Math.round(b*50)*78.23+Math.round(c*50)*37.7)*43758.55;return s-Math.floor(s);};for(let i=0;i<P.length;i+=3){const k=.5+.85*h(P[i],P[i+1],P[i+2]);P[i]*=k;P[i+1]*=k*.8;P[i+2]*=k;}const N=mb.n;for(let i=0;i<P.length;i+=9){const a=[P[i+3]-P[i],P[i+4]-P[i+1],P[i+5]-P[i+2]],b=[P[i+6]-P[i],P[i+7]-P[i+1],P[i+8]-P[i+2]],n=V3.norm(V3.cross(a,b));for(let q=0;q<3;q++)for(let d=0;d<3;d++)N[i+q*3+d]=n[d];}}FX_MESH=mb.build();")
    r("FX_BUF[o+4]=p.s;FX_BUF[o+5]=p.s*(p.kind==='dust'?.8:1);FX_BUF[o+6]=p.s;","{const y=p.yaw,k=.74;FX_BUF[o+3]=y+p.life*(3+y);FX_BUF[o+4]=p.s*k*(.55+.75*(y*1.7%1));FX_BUF[o+5]=p.s*k*(.5+.6*(y*2.9%1));FX_BUF[o+6]=p.s*k*(.6+.8*(y*4.3%1));}")
    # undergrowth reaches further on the laptop's levels
    r("GFX.level==='ultra'?44:39;","GFX.level==='ultra'?66:56;")
    r("if(L.size>480)L.delete(","if(L.size>1200)L.delete(")
    r("  form(tuft(20),5100);","  form(tuft(20),7600);")
    r("  forms[3]=cards(1700,","  forms[3]=cards(3200,"); r("cards(620,K=>","cards(1100,K=>")
