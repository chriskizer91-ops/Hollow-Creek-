/* A quick look at a model without waiting for the big renderer (only a working aid, not needed for the finished files).
   Triangles are drawn into a picture that keeps place, direction and finish of what is seen; then light comes from many
   directions one after another, each with its own depth picture, and is added up. gcc -O3 -shared -fPIC -fopenmp */
#include <math.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
typedef float f;
/* nearest triangle for every point of the picture. S: corners already in the picture (x,y in points, z depth, larger is farther; w=1/depth) */
static void ras(const f*S,const uint32_t*I,int nt,int W,int H,f*Z,int32_t*T){
  for(int t=0;t<nt;t++){const f*a=S+3*I[3*t],*b=S+3*I[3*t+1],*c=S+3*I[3*t+2];
    if(a[2]<=0||b[2]<=0||c[2]<=0)continue;
    f x0=fminf(a[0],fminf(b[0],c[0])),x1=fmaxf(a[0],fmaxf(b[0],c[0])),y0=fminf(a[1],fminf(b[1],c[1])),y1=fmaxf(a[1],fmaxf(b[1],c[1]));
    if(x1<0||y1<0||x0>=W||y0>=H)continue;
    int i0=x0<0?0:(int)ceilf(x0-.5f),i1=x1>=W?W-1:(int)floorf(x1-.5f),j0=y0<0?0:(int)ceilf(y0-.5f),j1=y1>=H?H-1:(int)floorf(y1-.5f);
    f d=(b[0]-a[0])*(c[1]-a[1])-(c[0]-a[0])*(b[1]-a[1]);if(fabsf(d)<1e-9f)continue;f q=1/d;
    for(int j=j0;j<=j1;j++){f y=j+.5f;
      for(int i=i0;i<=i1;i++){f x=i+.5f;
        f v=((x-a[0])*(c[1]-a[1])-(c[0]-a[0])*(y-a[1]))*q,w=((b[0]-a[0])*(y-a[1])-(x-a[0])*(b[1]-a[1]))*q,u=1-v-w;
        if(u<0||v<0||w<0)continue;f z=u*a[2]+v*b[2]+w*c[2];f*o=Z+(size_t)j*W+i;if(z<*o){*o=z;if(T)T[(size_t)j*W+i]=t;}}}}}
/* eye picture: out G = place, direction, material number; persp by 1/z as depth */
void gbuf(const f*P,const f*N,const int32_t*M,int nv,const uint32_t*I,int nt,const f*eye,const f*R,const f*U,const f*D,f k,int W,int H,f*GP,f*GN,int32_t*GM){
  f*S=malloc(nv*12ul);size_t n=(size_t)W*H;f*Z=malloc(n*4);int32_t*T=malloc(n*4);
  for(size_t i=0;i<n;i++){Z[i]=0;T[i]=-1;}
  #pragma omp parallel for
  for(int i=0;i<nv;i++){f p[3]={P[3*i]-eye[0],P[3*i+1]-eye[1],P[3*i+2]-eye[2]};f z=p[0]*D[0]+p[1]*D[1]+p[2]*D[2];
    if(z<.004f){S[3*i+2]=-1;continue;}
    S[3*i]=W*.5f+(p[0]*R[0]+p[1]*R[1]+p[2]*R[2])/z*k;S[3*i+1]=H*.5f-(p[0]*U[0]+p[1]*U[1]+p[2]*U[2])/z*k;S[3*i+2]=1/z;}
  /* depth as -1/z is linear on the picture: draw with 2-1/z*tiny kept positive */
  f mx=0;for(int i=0;i<nv;i++)if(S[3*i+2]>mx)mx=S[3*i+2];
  for(int i=0;i<nv;i++)if(S[3*i+2]>0)S[3*i+2]=2-S[3*i+2]/mx;
  for(size_t i=0;i<n;i++)Z[i]=1e9;
  ras(S,I,nt,W,H,Z,T);
  #pragma omp parallel for
  for(int j=0;j<H;j++)for(int i=0;i<W;i++){size_t o=(size_t)j*W+i;int t=T[o];if(t<0){GM[o]=-1;continue;}
    const uint32_t*q=I+3*t;const f*a=S+3*q[0],*b=S+3*q[1],*c=S+3*q[2];f x=i+.5f,y=j+.5f,d=1/((b[0]-a[0])*(c[1]-a[1])-(c[0]-a[0])*(b[1]-a[1]));
    f v=((x-a[0])*(c[1]-a[1])-(c[0]-a[0])*(y-a[1]))*d,w=((b[0]-a[0])*(y-a[1])-(x-a[0])*(b[1]-a[1]))*d,u=1-v-w;
    u*=2-a[2];v*=2-b[2];w*=2-c[2];f s=1/(u+v+w);u*=s;v*=s;w*=s;f nn=0;
    for(int k=0;k<3;k++){GP[3*o+k]=u*P[3*q[0]+k]+v*P[3*q[1]+k]+w*P[3*q[2]+k];GN[3*o+k]=u*N[3*q[0]+k]+v*N[3*q[1]+k]+w*N[3*q[2]+k];nn+=GN[3*o+k]*GN[3*o+k];}
    nn=1/sqrtf(nn+1e-20f);f s2=0;for(int k=0;k<3;k++){GN[3*o+k]*=nn;s2+=GN[3*o+k]*(eye[k]-GP[3*o+k]);}
    if(s2<0){/* seen from behind: marked, so that wrong faces show */GM[o]=M[q[0]]|1<<20;for(int k=0;k<3;k++)GN[3*o+k]=-GN[3*o+k];}else GM[o]=M[q[0]];}
  free(S);free(Z);free(T);}
/* light from nd directions L (towards the light) with colours C; Q: per material color3 metal rough */
void light(const f*P,int nv,const uint32_t*I,int nt,const f*GP,const f*GN,const int32_t*GM,size_t n,const f*eye,const f*L,const f*C,const f*size,int nd,int R,f bias,const f*Q,int threads,f*out){
  f mn[3]={1e9,1e9,1e9},mx[3]={-1e9,-1e9,-1e9};for(size_t i=0;i<n;i++)if(GM[i]>=0)for(int k=0;k<3;k++){f v=GP[3*i+k];if(v<mn[k])mn[k]=v;if(v>mx[k])mx[k]=v;}
  memset(out,0,n*12);
  #pragma omp parallel num_threads(threads)
  {f*S=malloc(nv*12ul),*Z=malloc((size_t)R*R*4),*A=calloc(n*3,4);
   #pragma omp for schedule(dynamic,1)
   for(int d=0;d<nd;d++){const f*l=L+3*d;f u[3]={fabsf(l[1])<.9f?l[2]:0,0,fabsf(l[1])<.9f?-l[0]:0};if(fabsf(l[1])>=.9f){u[0]=0;u[1]=l[2];u[2]=-l[1];}
    f q=1/sqrtf(u[0]*u[0]+u[1]*u[1]+u[2]*u[2]);for(int k=0;k<3;k++)u[k]*=q;f v[3]={l[1]*u[2]-l[2]*u[1],l[2]*u[0]-l[0]*u[2],l[0]*u[1]-l[1]*u[0]};
    f a0=1e9,a1=-1e9,b0=1e9,b1=-1e9;for(int c=0;c<8;c++){f p[3];for(int k=0;k<3;k++)p[k]=(c>>k&1)?mx[k]:mn[k];f a=p[0]*u[0]+p[1]*u[1]+p[2]*u[2],b=p[0]*v[0]+p[1]*v[1]+p[2]*v[2];if(a<a0)a0=a;if(a>a1)a1=a;if(b<b0)b0=b;if(b>b1)b1=b;}
    f sc=(R-4)/fmaxf(a1-a0,b1-b0);for(int i=0;i<nv;i++){const f*p=P+3*i;S[3*i]=(p[0]*u[0]+p[1]*u[1]+p[2]*u[2]-a0)*sc+2;S[3*i+1]=(p[0]*v[0]+p[1]*v[1]+p[2]*v[2]-b0)*sc+2;S[3*i+2]=100-(p[0]*l[0]+p[1]*l[1]+p[2]*l[2]);}
    for(size_t i=0;i<(size_t)R*R;i++)Z[i]=1e9;ras(S,I,nt,R,R,Z,0);f px=1/sc;
    for(size_t i=0;i<n;i++){if(GM[i]<0)continue;const f*g=GN+3*i,*p=GP+3*i;f nl=g[0]*l[0]+g[1]*l[1]+g[2]*l[2];if(nl<=0)continue;
      f off=bias+px*1.2f;f pp[3]={p[0]+g[0]*off,p[1]+g[1]*off,p[2]+g[2]*off};f x=(pp[0]*u[0]+pp[1]*u[1]+pp[2]*u[2]-a0)*sc+2,y=(pp[0]*v[0]+pp[1]*v[1]+pp[2]*v[2]-b0)*sc+2,z=100-(pp[0]*l[0]+pp[1]*l[1]+pp[2]*l[2]);
      f vis=0;int xi=(int)x,yi=(int)y;for(int a=0;a<2;a++)for(int b=0;b<2;b++){int X=(int)(x-.5f)+a,Y=(int)(y-.5f)+b;if(X<0||Y<0||X>=R||Y>=R)vis+=1;else{f wx=x-.5f-(int)(x-.5f),wy=y-.5f-(int)(y-.5f);vis+=(Z[(size_t)Y*R+X]>z-bias?1:0)*(a?wx:1-wx)*(b?wy:1-wy);}}
      if(vis<=0)continue;const f*m=Q+5*(GM[i]&0xffff);
      f e[3],en=0;for(int k=0;k<3;k++){e[k]=eye[k]-p[k];en+=e[k]*e[k];}en=1/sqrtf(en);f h[3],hn=0;for(int k=0;k<3;k++){e[k]*=en;h[k]=e[k]+l[k];hn+=h[k]*h[k];}hn=1/sqrtf(hn+1e-12f);f nh=0,vh=0,nv_=0;for(int k=0;k<3;k++){h[k]*=hn;nh+=h[k]*g[k];vh+=h[k]*e[k];nv_+=g[k]*e[k];}
      if(nv_<.02f)nv_=.02f;f al=m[4]*m[4]+size[d];if(al>1)al=1;f a2=al*al,dd=nh*nh*(a2-1)+1,Dg=a2/(3.14159f*dd*dd),kk=al*.5f,G=.25f/((nl*(1-kk)+kk)*(nv_*(1-kk)+kk)),F=powf(1-vh,5);
      for(int k=0;k<3;k++){f f0=.04f*(1-m[3])+m[k]*m[3],sp=(f0+(1-f0)*F)*Dg*G,df=m[k]*(1-m[3])*.31831f;A[3*i+k]+=vis*nl*C[3*d+k]*(df+sp);}}}
   #pragma omp critical
   for(size_t i=0;i<n*3;i++)out[i]+=A[i];
   free(S);free(Z);free(A);}}
