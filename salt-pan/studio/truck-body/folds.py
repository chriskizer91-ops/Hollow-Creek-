"""looks for folds in the surface functions that nobody asked for: places where the direction of the skin turns by more than a few degrees within a millimetre"""
from lines import *
import sys
for nm,F in[q for q in(('low',low),('green',green),('whole',whole),('bump_f',bump_f),('bump_r',bump_r)) if len(sys.argv)<2 or q[0] in sys.argv]:
    P=[]
    for c in((1.6,1.05,.2),(.0,1.05,.2),(-1.5,1.05,.2),(.0,1.62,.2),(-1.4,1.62,.2)):
        if nm=='green' and c[1]<1.5 or nm in('low','bump_f','bump_r') and c[1]>1.5:continue
        a,b=np.meshgrid(np.linspace(-.2,np.pi+.2,500),np.linspace(-.5,1.5,260),indexing='ij');d=np.stack([np.cos(b)*np.cos(a),np.sin(b),np.cos(b)*np.sin(a)],-1).reshape(-1,3);o=np.array(c)
        k=F(np.array(c)[None])[0]<0
        if not k:continue
        P.append(shoot(F,o,d,.02,3.2))
    p=np.concatenate(P);p=p[(p[:,2]>0)&(np.abs(p[:,0])<2.5)&(p[:,1]>.6)];g=normal(F,p);t=un(np.cross(g,A3(.3,.5,.81)));w=0
    for q in(t,np.cross(g,t)):w=np.maximum(w,np.degrees(np.arccos(np.clip((normal(F,p+q*.0005)*normal(F,p-q*.0005)).sum(1),-1,1))))
    k=w>3.0;print(nm,len(p),'points,',k.sum(),'on folds');q=p[k];c=np.round(q/[.25,.10,.15]).astype(int);u,i,n=np.unique(c,axis=0,return_index=True,return_counts=True)
    for j in n.argsort()[::-1][:14]:m=(c==u[j]).all(1);print('   ',q[m].mean(0).round(3),n[j],'turn up to',w[k][m].max().round(1))
