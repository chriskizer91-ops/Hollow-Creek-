"""PICTURES OF THE SOUND.   python3 sound/see.py <file.wav> [out.png] [--from 0] [--to 20] [--phone] [--lo 30]
The upper field: how loud each pitch is at each moment (left+right, 30 Hz to 20 kHz, 90 dB from dark to bright). Under it: the wave, how loud it is (short: 50 ms), and left against right.
With a desk.json beside the file, the cuts and what happens are marked. --phone: as a telephone's speaker lets it through (tight.phone in check.py)"""
import sys,os,json,argparse
import numpy as np,matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
import soundfile as sf
from scipy import signal
P=argparse.ArgumentParser();P.add_argument('wav');P.add_argument('out',nargs='?');P.add_argument('--from',dest='a',type=float,default=0);P.add_argument('--to',dest='b',type=float);P.add_argument('--phone',action='store_true');P.add_argument('--lo',type=float,default=30);P.add_argument('--fft',type=int);P.add_argument('--db',type=float,default=90)
def phone(x,sr):
    """a telephone lying on a table: nothing under 300 Hz to speak of, a hill at 1 to 3 kHz, mono"""
    m=x.mean(1);s=signal.butter(3,350,'hp',fs=sr,output='sos');s2=signal.butter(2,12000,'lp',fs=sr,output='sos');return signal.sosfilt(s2,signal.sosfilt(s,m))
if __name__=='__main__':
    A=P.parse_args();x,sr=sf.read(A.wav,always_2d=True);T=len(x)/sr;b=A.b or T;x=x[int(A.a*sr):int(b*sr)]
    m=phone(x,sr) if A.phone else x.mean(1);n=A.fft or (4096 if b-A.a>6 else 2048 if b-A.a>1.5 else 512);h=max(1,int(len(m)/1700));f,t,S=signal.stft(m,sr,nperseg=n,noverlap=n-min(h,n//2),boundary=None,padded=False);S=20*np.log10(np.abs(S)+1e-9);t=t+A.a
    lf=np.geomspace(A.lo,min(20000,sr/2),420);I=np.array([np.interp(lf,f,S[:,j]) for j in range(S.shape[1])]).T;top=np.percentile(I,99.95)+3
    fig,ax=plt.subplots(3,1,figsize=(17,10.5),sharex=True,gridspec_kw={'height_ratios':[6,1.3,1.3],'hspace':.06});a=ax[0];a.pcolormesh(t,lf,I,cmap='magma',vmin=top-A.db,vmax=top,shading='nearest',rasterized=True);a.set_yscale('log');a.set_yticks([50,100,200,500,1000,2000,5000,10000,20000]);a.set_yticklabels(['50','100','200','500','1k','2k','5k','10k','20k']);a.set_ylabel('Hz')
    tt=np.arange(len(m))/sr+A.a;k=max(1,len(m)//6000);q=len(m)//k*k;ax[1].fill_between(tt[:q:k],m[:q].reshape(-1,k).min(1),m[:q].reshape(-1,k).max(1),lw=0,color='#3b7dd8');ax[1].set_ylabel('wave')
    w=int(.05*sr);c=np.ones(w)/w;e=lambda y:10*np.log10(np.convolve(y*y,c,'same')+1e-12);ax[2].plot(tt[::200],e(x[:,0])[::200],lw=.8,label='left');ax[2].plot(tt[::200],e(x[:,-1])[::200],lw=.8,label='right');ax[2].set_ylim(-85,0);ax[2].legend(loc='upper left',fontsize=8);ax[2].grid(alpha=.3);ax[2].set_ylabel('dB');ax[2].set_xlabel('seconds of the film')
    d=os.path.join(os.path.dirname(os.path.abspath(A.wav)),'desk.json')
    if os.path.exists(d):
        D=json.load(open(d));E=D['events'];M=[(v,k) for k,v in E.items() if isinstance(v,(int,float))]+[(g[0],f'gear {int(g[2])}') for g in E['gears']]
        for v in D['cuts'][1:]:
            if A.a<v<b:[z.axvline(v,color='w' if z is a else 'k',ls=':',lw=1) for z in ax]
        for v,k in M:
            if A.a<v<b:a.axvline(v,color='#7fe0ff',lw=.7,alpha=.8);a.text(v,17500,' '+k,color='#7fe0ff',fontsize=8,rotation=90,va='top')
    ax[0].set_xlim(A.a,b);ax[0].set_title(os.path.basename(A.wav)+(' through a telephone' if A.phone else ''),fontsize=10,loc='left');o=A.out or A.wav[:-4]+'.png';plt.savefig(o,dpi=70,bbox_inches='tight');print(o)
