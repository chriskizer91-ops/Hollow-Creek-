"""IS IT TRUE TO THE PICTURE, IS IT CLEAN, DOES A TELEPHONE CARRY IT.   python3 sound/check.py <out folder>
1 what happens (from the notes: the drive the picture shows) against when it is heard in the finished parts, less the time the sound needs to come over: within one picture
2 the engine's revs, measured out of the finished engine part, against the truck's
3 peaks, clipping, hum under everything, the parts add up to the mix
4 a telephone's speaker: how far each moment stands over the quiet"""
import sys,os,json,subprocess
import numpy as np,soundfile as sf
from scipy import signal
D=sys.argv[1]+'/sound/';HERE=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,HERE)
from see import phone
desk=json.load(open(D+'desk.json'));E=desk['events'];FPS=desk['fps'];W={}
for k in ('mix','engine','water','ground','details'):W[k],sr=sf.read(D+k+'.wav',always_2d=True)
bad=0
def say(ok,t):
    global bad;bad+=not ok;print(('ok    ' if ok else 'BAD   ')+t)
# the truck's places and the lens, from the kit itself
js="""const K=require('%s/kit.js'),N=K.notes('%snotes.json'),e=[0,0,0],p=[0,0,0],S={tip:N.spot([-2.3,.66,.55]),box:N.spot([.1,.55,0]),bay:N.spot([1.35,1,0]),front:(t,o)=>{const a=N.foot(0)(t,[0,0,0]),b=N.foot(1)(t,[0,0,0]);for(let i=0;i<3;i++)o[i]=(a[i]+b[i])/2;return o;},rear:(t,o)=>{const a=N.foot(2)(t,[0,0,0]),b=N.foot(3)(t,[0,0,0]);for(let i=0;i<3;i++)o[i]=(a[i]+b[i])/2;return o;}},R={};
for(const k in S)R[k]=[];const t=[],rpm=N.track('rpmOut',{med:.03,sig:.012}),q=[],wf=[],wr=[],v=[];for(let s=0;s<N.dur;s+=.005){t.push(s);q.push(N.of(rpm,s));N.cam(s).eye(s,e);for(const k in S){S[k](s,p);R[k].push(Math.hypot(p[0]-e[0],p[1]-e[1],p[2]-e[2])/K.C);}const i=N.stepOf(s);wf.push(Math.max(N.thrown(i,0).wet,N.thrown(i,1).wet));wr.push(Math.max(N.thrown(i,2).wet,N.thrown(i,3).wet));v.push(N.at('speed',s));}console.log(JSON.stringify({t,rpm:q,way:R,wf,wr,v}));"""%(HERE,D)
G=json.loads(subprocess.run(['node','-e',js],capture_output=True,text=True,check=True).stdout);T=np.array(G['t']);way=lambda k,t:float(np.interp(t,T,G['way'][k]))
one=1/FPS
def rise(x,t0,t1,lo,hi,under=10,win=.004):
    """when an event stands up in a band between t0 and t1: the first moment it comes within so many dB of its own height"""
    a=int((t0)*sr);b=int(t1*sr);s=signal.butter(4,[lo,hi],'bp',fs=sr,output='sos');y=signal.sosfiltfilt(s,x.mean(1)[max(0,a-sr//5):b+sr//10]);a0=a-max(0,a-sr//5);w=int(win*sr);e=10*np.log10(np.convolve(y*y,np.ones(w)/w,'same')+1e-14);e=e[a0:a0+b-a];base=np.median(e[:max(1,len(e)//8)]);top=np.max(e);i=int(np.argmax(e>top-under));return t0+i/sr,base,top
print('--- 1. picture and sound')
def match(name,what,part,src,band,span,under=10):
    seen=what+way(src,what);h,b,t=rise(W[part],seen-span[0],seen+span[1],*band,under=under);d=(h-seen)*1000;say(abs(d)<=one*1000,f'{name:34s} happens {what:6.3f}, comes over by {seen:6.3f}, heard {h:6.3f}: {d:+5.0f} ms ({abs(d)/one/1000:.1f} pictures), {t-b:.0f} dB over what was before')
match('starter begins to turn',E['crank'],'engine','bay',(200,4000),(.12,.2))
match('engine catches',E['catch'],'engine','tip',(150,900),(.08,.25),under=12)
i=int(np.argmax((np.array(G['wf'])>.25)&(T>E['away']+2)));hitF=T[i];i=int(np.argmax((np.array(G['wr'])>.25)&(T>E['away']+2)));hitR=T[i]
match('front wheels hit the water',hitF,'water','front',(300,9000),(.25,.25))
print(f'      (the rear wheels follow at {hitR:.3f})')
# the splash is loudest when the wheels go by the lens
w=W['water'].mean(1);n=int(.05*sr);e=np.convolve(w*w,np.ones(n)/n,'same');c=int(np.argmax(e[int(11*sr):int(14.5*sr)]))/sr+11;m=(T>11)&(T<14.5);nf=T[m][np.argmin(np.array(G['way']['front'])[m])];nr=T[m][np.argmin(np.array(G['way']['rear'])[m])];say(nf-.1<=c<=nr+.15,f'the water is loudest at {c:.2f}: front wheels nearest the lens at {nf:.2f}, rear wheels at {nr:.2f}')
print('--- 2. revs')
# the engine part is unrolled along the truck's own crank (from the notes, less the way to the lens). If sound and truck agree, the pulses of the eight cylinders stand still there; how far one has to shift them
# until they stand stillest is how much too early or late the engine is heard. Only where the revs move can that be told
x=signal.resample_poly(W['engine'].mean(1),1,12);r12=sr/12;tx=np.arange(len(x))/r12;te=tx.copy()
for _ in range(4):te=tx-np.interp(te,T,G['way']['tip'])
def still(a,b,lag):
    m=(tx>=a)&(tx<b);ph=np.cumsum(np.interp(te+lag,T,G['rpm'])*np.gradient(te)*r12)[m]/60/r12;y=x[m];n=int(.3*r12);s=0
    for i in range(0,len(y)-n+1,n//3):
        w=y[i:i+n]*np.hanning(n);p=ph[i:i+n];f=np.gradient(p)*r12;e=(w*w).sum()+1e-12
        for k in range(3,33):
            if k/2*f.mean()<900:s+=abs((w*np.exp(-2j*np.pi*k/2*p)).sum())**2/e/n
    return s
lags=np.arange(-.15,.1501,.01);res=[]
for n_,a,b in (('pulls away',5.5,6.6),('second gear',7.15,7.9),('foot down in the water',11.4,12.6),('foot off',12.85,14.2)):
    v=np.array([still(a,b,l) for l in lags]);i=int(np.argmax(v));l=lags[i]
    if 0<i<len(v)-1:l+=.01*.5*(v[i-1]-v[i+1])/(v[i-1]-2*v[i]+v[i+1])
    res.append([n_,float(l)]);say(abs(l)<=one,f'{n_:24s} the pulses follow the crank {-l*1000:+5.0f} ms late or early (peak {v[i]/np.median(v):.1f} times the rest)')
print('--- 3. clean')
X=W['mix'];up=signal.resample_poly(X,4,1,axis=0);tp=20*np.log10(np.abs(up).max());say(tp<=-1,f'highest true peak {tp:.2f} dB');
def flat(v):
    m=np.concatenate([[0],(np.abs(v)>=.995*np.abs(v).max()).astype(int),[0]]);d=np.diff(m);return int((np.where(d<0)[0]-np.where(d>0)[0]).max())
run=max(flat(X[:,c]) for c in (0,1));say(run<4,f'longest flat top {run} samples')
say(desk['limiter']>-3,f"the safety limiter takes away {desk['limiter']} dB at the most");dc=np.abs(X.mean(0)).max();say(dc<1e-3,f'no lean: {dc:.1e}')
S=sum(W[k] for k in ('engine','water','ground','details'));say(np.abs(S-X).max()<2e-6,f'the parts add up to the mix: off by {np.abs(S-X).max():.1e}')
jump=np.abs(np.diff(X,axis=0));
q=signal.sosfilt(signal.butter(4,17000,'hp',fs=sr,output='sos'),X.mean(1));e=np.abs(q);loc=np.convolve(np.abs(X.mean(1)),np.ones(960)/960,'same')+1e-4;k=np.argsort(e/loc)[-1];print(f'      sharpest click against its surroundings: at {k/sr:.3f} s, {20*np.log10((e/loc)[k]):.0f} dB')
for c in desk['cuts'][1:]:
    i=int(c*sr);a=np.abs(np.diff(X[i-480:i+480].mean(1))).max();b=np.abs(np.diff(X[i-9600:i-960].mean(1))).max();say(a<b*3,f'cut at {c}: no click ({a:.4f} against {b:.4f} around it)')
print('--- 4. loudness')
def lufs(x):
    y=signal.lfilter([1.53512485958697,-2.69169618940638,1.19839281085285],[1,-1.69065929318241,.73248077421585],x,axis=0);y=signal.lfilter([1,-2,1],[1,-1.99004745483398,.99007225036621],y,axis=0);n=int(.4*sr);h=int(.1*sr);return np.array([-.691+10*np.log10((y[i:i+n]**2).mean(0).sum()+1e-12) for i in range(0,len(y)-n,h)])
M=lufs(X);g=M[M>-70];gi=-.691+10*np.log10(np.mean(10**((g+.691)/10)));g=g[g>gi-10];I=-.691+10*np.log10(np.mean(10**((g+.691)/10)));print(f'      whole film {I:.1f} LUFS, loudest moment {M.max():.1f}, quietest {M[2:-3].min():.1f}')
ph=phone(X,sr)[:,None];Q=lufs(np.repeat(ph,2,1));P=[('quiet start',.5,2.7),('starter',3.05,3.75),('idle',4.3,4.9),('pulls away',5.5,6.2),('dry crust',7.2,9.6),('water coming',10.9,11.8),('goes by',12.4,13.2),('stops',14.2,15.4),('ticks and drips',16.5,19.5)]
print('      moment             full range     on a telephone   (LUFS, middle of the moment)')
for n_,a,b in P:
    i,j=int(a*10),max(int(a*10)+1,int((b-.4)*10));print(f'      {n_:18s} {np.median(M[i:j]):7.1f}        {np.median(Q[i:j]):7.1f}')
say(np.median(Q[4:23])>-62,'the quiet start can still be heard on a telephone turned up')
print('all is well' if not bad else f'{bad} to look at');json.dump({'revs':res},open(D+'check.json','w'))
