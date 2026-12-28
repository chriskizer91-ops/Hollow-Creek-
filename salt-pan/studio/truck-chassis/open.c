/* How open every corner of a model lies: from many directions a depth picture is drawn, and each corner asks whether it is seen in it.
   Weighted by the slope of the skin there, as light from an even sky would be. gcc -O3 -shared -fPIC -fopenmp */
#include <math.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
typedef float f;
static void ras(const f*S,const uint32_t*I,int nt,int W,f*Z){
  for(int t=0;t<nt;t++){const f*a=S+3*I[3*t],*b=S+3*I[3*t+1],*c=S+3*I[3*t+2];
    f x0=fminf(a[0],fminf(b[0],c[0])),x1=fmaxf(a[0],fmaxf(b[0],c[0])),y0=fminf(a[1],fminf(b[1],c[1])),y1=fmaxf(a[1],fmaxf(b[1],c[1]));
    if(x1<0||y1<0||x0>=W||y0>=W)continue;
    int i0=x0<0?0:(int)ceilf(x0-.5f),i1=x1>=W?W-1:(int)floorf(x1-.5f),j0=y0<0?0:(int)ceilf(y0-.5f),j1=y1>=W?W-1:(int)floorf(y1-.5f);
    f d=(b[0]-a[0])*(c[1]-a[1])-(c[0]-a[0])*(b[1]-a[1]);if(fabsf(d)<1e-9f)continue;f q=1/d;
    for(int j=j0;j<=j1;j++){f y=j+.5f;for(int i=i0;i<=i1;i++){f x=i+.5f;
        f v=((x-a[0])*(c[1]-a[1])-(c[0]-a[0])*(y-a[1]))*q,w=((b[0]-a[0])*(y-a[1])-(x-a[0])*(b[1]-a[1]))*q,u=1-v-w;
        if(u<0||v<0||w<0)continue;f z=u*a[2]+v*b[2]+w*c[2];f*o=Z+(size_t)j*W+i;if(z<*o)*o=z;}}}}
/* P,N: the ng corners asked about; V,I: everything that stands in the way; L: nd directions; reach: only things nearer than this count (0: all, and only then exact) */
void openness(const f*P,const f*N,int ng,const f*V,int nv,const uint32_t*I,int nt,const f*L,int nd,int R,f bias,int threads,f*out){
  f mn[3]={1e9,1e9,1e9},mx[3]={-1e9,-1e9,-1e9};for(int i=0;i<ng;i++)for(int k=0;k<3;k++){f v=P[3*i+k];if(v<mn[k])mn[k]=v;if(v>mx[k])mx[k]=v;}
  uint32_t*sum=calloc(ng,4),*tot=calloc(ng,4);const f ONE=1<<20;                 /* whole numbers: the sum is the same in whatever order the directions come */
  #pragma omp parallel num_threads(threads)
  {f*S=malloc(nv*12ul),*Z=malloc((size_t)R*R*4);uint32_t*A=calloc(ng,4),*B=calloc(ng,4);
   #pragma omp for schedule(dynamic,1)
   for(int d=0;d<nd;d++){const f*l=L+3*d;f u[3]={l[2],0,-l[0]};if(fabsf(l[1])>=.9f){u[0]=0;u[1]=l[2];u[2]=-l[1];}
    f q=1/sqrtf(u[0]*u[0]+u[1]*u[1]+u[2]*u[2]);for(int k=0;k<3;k++)u[k]*=q;f v[3]={l[1]*u[2]-l[2]*u[1],l[2]*u[0]-l[0]*u[2],l[0]*u[1]-l[1]*u[0]};
    f a0=1e9,a1=-1e9,b0=1e9,b1=-1e9;for(int c=0;c<8;c++){f p[3];for(int k=0;k<3;k++)p[k]=(c>>k&1)?mx[k]:mn[k];f a=p[0]*u[0]+p[1]*u[1]+p[2]*u[2],b=p[0]*v[0]+p[1]*v[1]+p[2]*v[2];if(a<a0)a0=a;if(a>a1)a1=a;if(b<b0)b0=b;if(b>b1)b1=b;}
    f sc=(R-4)/fmaxf(a1-a0,b1-b0);for(int i=0;i<nv;i++){const f*p=V+3*i;S[3*i]=(p[0]*u[0]+p[1]*u[1]+p[2]*u[2]-a0)*sc+2;S[3*i+1]=(p[0]*v[0]+p[1]*v[1]+p[2]*v[2]-b0)*sc+2;S[3*i+2]=100-(p[0]*l[0]+p[1]*l[1]+p[2]*l[2]);}
    for(size_t i=0;i<(size_t)R*R;i++)Z[i]=1e9;ras(S,I,nt,R,Z);f px=1/sc;
    for(int i=0;i<ng;i++){const f*g=N+3*i,*p=P+3*i;f nl=g[0]*l[0]+g[1]*l[1]+g[2]*l[2];if(nl<=.02f)continue;B[i]+=(uint32_t)(nl*ONE+.5f);
      f off=bias+px*1.3f;f x=(p[0]*u[0]+p[1]*u[1]+p[2]*u[2]+off*(g[0]*u[0]+g[1]*u[1]+g[2]*u[2])-a0)*sc+1.5f,y=(p[0]*v[0]+p[1]*v[1]+p[2]*v[2]+off*(g[0]*v[0]+g[1]*v[1]+g[2]*v[2])-b0)*sc+1.5f,z=100-(p[0]*l[0]+p[1]*l[1]+p[2]*l[2])-off*nl-bias;
      int X=(int)x,Y=(int)y;f wx=x-X,wy=y-Y,vis=0;for(int a=0;a<2;a++)for(int b=0;b<2;b++){int s=X+a,t=Y+b;if(s<0||t<0||s>=R||t>=R||Z[(size_t)t*R+s]>z)vis+=(a?wx:1-wx)*(b?wy:1-wy);}
      A[i]+=(uint32_t)(nl*vis*ONE+.5f);}}
   #pragma omp critical
   for(int i=0;i<ng;i++){sum[i]+=A[i];tot[i]+=B[i];}
   free(S);free(Z);free(A);free(B);}
  for(int i=0;i<ng;i++)out[i]=tot[i]?(f)((double)sum[i]/(double)tot[i]):0;free(sum);free(tot);}
