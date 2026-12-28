"""WINDOWS: black door frames, rubber lips, the panes themselves (4 mm, black baked border with its dots, heating wires at the back) and the mouldings under the side windows."""
from lines import *
K=Kit('glass')
Cg=Chart(green,'z',t=(.1,1.2));FR=roll(.0025,.016,5);LIPR=roll(.0016,.0040,4)
def lip(F,kind,q,name,w=.0075,sink=.0010,both=True,**c):
    """the rubber lip lying on the edge of a pane"""
    q=ccw(q);K.add('body',name,RUB,skin(Chart(off(F,sink),kind,**c),[ins(q,-.0004),ins(q,w)],LIPR,cell=.03),both)
from p_glass_lines import *
for n,o,w,g in(('front',fdo,fdw,'glass'),('rear',rdo,rdw,'glass dark'),('quarter',qo,qw,'glass dark')):
    K.add('body','frame_'+n,'black satin' if n!='quarter' else 'black satin',skin(Cg,[ccw(o),ccw(w)],[FR,roll(.002,.008,4)],cell=.035,gap=[.002 if n!='quarter' else .0010,0]),True)
    lip(green,'z',w,'lip_'+n,t=(.1,1.2));pane(K,'glass','pane_'+n,green,'z',ins(w,-.001),g,off_=.0035,frit=0 if n!='quarter' else .022,dots=n=='quarter',t=(.1,1.2))
gutter(K,green,np.array([Sg(xBg(y),y) for y in np.linspace(1.405,DT,40)]),'frame_b');gutter(K,green,np.array([Sg(xCg(y),y) for y in np.linspace(1.405,DT,40)]),'frame_c')
# the mouldings between door and glass: a rubber lip wiping the glass, a satin cap over it
cap=np.array([(.0030,-.0100),(.0034,.0010),(.0026,.0042),(.0006,.0066),(-.0030,.0086),(-.0075,.0104),(-.0092,.0098),(-.0098,.0078),(-.0098,-.0100)]);wipe=np.array([(-.0098,-.004),(-.0098,.0085),(-.0118,.0120),(-.0136,.0126),(-.0140,.0114),(-.0128,.0080),(-.0128,-.004)])
def smooth_sec(Q,r=.0008):return rounded([(a,b,r) for a,b in Q],step=9,deg=20)
for n,x0,x1 in(('front',.8900,-.1405),('rear',-.1445,-1.1220),('quarter',-1.1260,-2.0800)):
    x=np.unique(np.r_[np.linspace(x0,x1,60),np.r_[.890-np.array([0,.0003,.0008,.0016,.0028,.0045]),np.linspace(.8830,.70,60)] if n=='front' else -2.080+np.array([0,.0003,.0008,.0016,.0028,.0045]) if n=='quarter' else x0])[::-1];P=T_L=shoot(low if n!='quarter' else whole,np.stack([x,0*x,0*x+ZL-.0006],1),A3(0,1,0),.9,1.4300);xx=np.linspace(-2.15,.95,621);zz=np.array([Sg(min(a,.866),1.418)[2] for a in xx])
    for _ in range(3):zz=np.convolve(np.pad(zz,4,mode='edge'),np.ones(9)/9,'valid')      # its bend at the front is an easy one
    zg=np.interp(x,xx,zz);P[:,2]=zg+.0115;P[:,1]=[T_(a,min(ZL+.001,b+.0130),low if n!='quarter' else whole)[1] for a,b in zip(x,zg)]
    nose_=np.sqrt(np.clip(1-((x-.8840)/.0060).clip(0,1)**2,0,1)) if n=='front' else np.sqrt(np.clip(1-((-2.0740-x)/.0060).clip(0,1)**2,0,1)) if n=='quarter' else np.ones(len(x));k_=lambda Q:pull(P,Q,up=(0,1,0),scale=.62+.38*nose_)      # rounded at its front end
    K.add('body','belt_'+n,'black satin',k_(smooth_sec(cap)),True);K.add('body','belt_wipe_'+n,RUB,k_(smooth_sec(wipe,.0005)),True)
# the foot of the frames goes down into the door behind the wiping lip: nobody looks into the cabin under the glass
for n,x0,x1 in(('front',.8655,-.1390),('rear',-.1460,-1.1210),('quarter',-1.1270,-2.0700)):
    P=np.array([Sg(x,yB+.0020) for x in np.linspace(x0,x1,60)]);P[:,2]-=.0030;K.add('body','frame_foot_'+n,'black satin',pull(P,rrect(.0016,.0260,.0007,(0,-.0130),step=9,deg=30),up=(0,1,0)),True)
# ---------- windscreen ----------
wo=screen_line();wg=innerline(wo,.0125,.012,.005)
K.add('body','screen_seal',RUB,skin(Chart(green,**Cv),[ins(wo,.0008),wg],[roll(.003,.010,5),roll(.0022,.0045,5)],cell=.04))
pane(K,'glass','windscreen',green,Cv['kind'],innerline(wo,.009,.010,.005),'glass',T=.0048,off_=.0040,frit=.034,dots=True,both=False,c=Cv['c'],R=Cv['R'],t=Cv['t'])
# ---------- rear window ----------
Cb=dict(GK);ro=ccw(loop(Chart(whole,**Cb),RW));rg=innerline(ro,.012,.004)
K.add('body','rear_seal',RUB,skin(Chart(whole,**Cb),[ins(ro,.0006),rg],[roll(.003,.010,5),roll(.0022,.0045,5)],cell=.04))
pane(K,'glass','rear_window',whole,GK['kind'],innerline(ro,.008,.004),'glass dark',off_=.0040,frit=.030,dots=True,both=False,c=GK['c'],R=GK['R'],t=GK['t'])
ck=Chart(off(whole,.0088),'x',t=(1.0,2.8),sg=-1);H=[]
for y in np.linspace(1.545,1.850,12):
    z=np.linspace(-1,1,40)*(.7285-.128*(y-1.55)-.030);p=ck.lift(np.stack([z,0*z+y],1));n=normal(ck.F,p);w=np.cross(n,un(np.gradient(p,axis=0)))*.0004;V=np.stack([p-w,p+w],1).reshape(-1,3);i=np.arange(39)*2;f=np.concatenate([np.stack([i,i+2,i+3],1),np.stack([i,i+3,i+1],1)]);m=Mesh(V,f,np.repeat(n,2,0));H+=[m,m.flip()]
K.add('glass','rear_heat','heat wire',H)
if __name__=='__main__':K.save()
