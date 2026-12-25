// which triangles of a model can ever be seen from outside it, and from which side.  vis <px> <ndir> <npersp> out piece.pos piece.idx [more pieces...]
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#include <omp.h>
typedef struct{float*p;unsigned*i;int nv,nt;int off;}M;
static void*rd(const char*f,long*n){FILE*h=fopen(f,"rb");fseek(h,0,SEEK_END);*n=ftell(h);rewind(h);void*b=malloc(*n);if(fread(b,1,*n,h)!=*n)exit(2);fclose(h);return b;}
static float rnd(unsigned*s){*s=*s*1664525u+1013904223u;return (*s>>8)/16777216.f;}
static float YMIN=-.12f;
int main(int c,char**v){int W=atoi(v[1]),nd=atoi(v[2]),np=atoi(v[3]);M m[8];int k=0,T=0;for(int a=5;a+1<c;a+=2,k++){long n;m[k].p=rd(v[a],&n);m[k].nv=n/12;m[k].i=rd(v[a+1],&n);m[k].nt=n/12;m[k].off=T;T+=m[k].nt;}
  float lo[3]={1e9,1e9,1e9},hi[3]={-1e9,-1e9,-1e9};for(int q=0;q<k;q++)for(int i=0;i<m[q].nv;i++)for(int a=0;a<3;a++){float x=m[q].p[i*3+a];if(x<lo[a])lo[a]=x;if(x>hi[a])hi[a]=x;}
  float C[3],E[3],R=0;for(int a=0;a<3;a++){C[a]=(lo[a]+hi[a])/2;E[a]=(hi[a]-lo[a])/2;R+=E[a]*E[a];}R=sqrtf(R);
  unsigned char*F=calloc(T,1);int H=W;double*SEEN=calloc(T,8),*COV=calloc(T,8);
#pragma omp parallel
  {float*z=malloc(sizeof(float)*W*H);unsigned char*f=calloc(T,1);float*se=calloc(T,4),*co=calloc(T,4);float*sv[8];for(int q=0;q<k;q++)sv[q]=malloc(sizeof(float)*3*m[q].nv);
#pragma omp for schedule(dynamic,2)
  for(int w=0;w<nd+np;w++){float d[3],eye[3];int P=w>=nd;unsigned s=w*7919u+17u;float jx=rnd(&s),jy=rnd(&s);
    if(!P){float t=(w+.5f)/nd,ph=w*2.399963f,y=1-(1-YMIN)*t,r=sqrtf(1-y*y);d[0]=r*cosf(ph);d[1]=y;d[2]=r*sinf(ph);}
    else{ // from a point 0.45 to 2 m off the box round it, looking at a random spot on the model
      float g=.45f+rnd(&s)*rnd(&s)*1.6f;int ax=rnd(&s)*3;for(int a=0;a<3;a++)eye[a]=C[a]+(rnd(&s)*2-1)*(E[a]+g);if(0){}eye[ax]=C[ax]+(rnd(&s)<.5f?-1:1)*(E[ax]+g);
      {float dx=eye[0]-C[0],dz=eye[2]-C[2],hd=sqrtf(dx*dx+dz*dz);if(eye[1]<.62f+YMIN*hd)eye[1]=.62f+YMIN*hd+rnd(&s)*(hi[1]+1-.62f);}
      float q=0;for(int a=0;a<3;a++){float t=C[a]+(rnd(&s)*2-1)*E[a]*.8f;d[a]=eye[a]-t;q+=d[a]*d[a];}q=sqrtf(q);for(int a=0;a<3;a++)d[a]/=q;}
    float u[3]={fabsf(d[1])>.95f?1:0,fabsf(d[1])>.95f?0:1,0},r[3]={u[1]*d[2]-u[2]*d[1],u[2]*d[0]-u[0]*d[2],u[0]*d[1]-u[1]*d[0]},l=sqrtf(r[0]*r[0]+r[1]*r[1]+r[2]*r[2]);for(int a=0;a<3;a++)r[a]/=l;u[0]=d[1]*r[2]-d[2]*r[1];u[1]=d[2]*r[0]-d[0]*r[2];u[2]=d[0]*r[1]-d[1]*r[0];
    float S=P?W*.5f/1.0f:W*.49f/R;for(int i=0;i<W*H;i++)z[i]=P?0:1e9f; // persp: keep 1/depth, bigger is nearer
    for(int q=0;q<k;q++)for(int i=0;i<m[q].nv;i++){float*p=m[q].p+i*3,a[3];for(int b=0;b<3;b++)a[b]=p[b]-(P?eye[b]:C[b]);float x=a[0]*r[0]+a[1]*r[1]+a[2]*r[2],y=a[0]*u[0]+a[1]*u[1]+a[2]*u[2],e=-(a[0]*d[0]+a[1]*d[1]+a[2]*d[2]);float*o=sv[q]+i*3;
      if(P){if(e<.05f){o[2]=-1;continue;}o[0]=x/e*S+W*.5f+jx;o[1]=y/e*S+H*.5f+jy;o[2]=1/e;}else{o[0]=x*S+W*.5f+jx-.5f;o[1]=y*S+H*.5f+jy-.5f;o[2]=e;}}
    for(int pass=0;pass<2;pass++)for(int q=0;q<k;q++)for(int t=0;t<m[q].nt;t++){float*A=sv[q]+m[q].i[t*3]*3,*B=sv[q]+m[q].i[t*3+1]*3,*D=sv[q]+m[q].i[t*3+2]*3;if(P&&(A[2]<0||B[2]<0||D[2]<0))continue;
      float ar=(B[0]-A[0])*(D[1]-A[1])-(B[1]-A[1])*(D[0]-A[0]);if(fabsf(ar)<1e-9f)continue;int side=ar>0?1:2;
      int x0=ceilf(fminf(A[0],fminf(B[0],D[0]))-.5f),x1=floorf(fmaxf(A[0],fmaxf(B[0],D[0]))-.5f),y0=ceilf(fminf(A[1],fminf(B[1],D[1]))-.5f),y1=floorf(fmaxf(A[1],fmaxf(B[1],D[1]))-.5f);if(x0<0)x0=0;if(y0<0)y0=0;if(x1>=W)x1=W-1;if(y1>=H)y1=H-1;
      float ia=1/ar;int hit=0;
      for(int y=y0;y<=y1;y++)for(int x=x0;x<=x1;x++){float px=x+.5f,py=y+.5f,b=((px-A[0])*(D[1]-A[1])-(py-A[1])*(D[0]-A[0]))*ia,g=((B[0]-A[0])*(py-A[1])-(B[1]-A[1])*(px-A[0]))*ia;if(b<0||g<0||b+g>1)continue;float e=A[2]+(B[2]-A[2])*b+(D[2]-A[2])*g,*Z=z+y*W+x;
        if(!pass){if(P?e>*Z:e<*Z)*Z=e;}else if(P?1/e<=1/(*Z)+.004f:e<=*Z+.004f){hit=1;se[m[q].off+t]++;co[m[q].off+t]++;}else co[m[q].off+t]++;}
      if(pass&&!hit){ // a sliver between the dots: by its middle
        int x=floorf((A[0]+B[0]+D[0])/3),y=floorf((A[1]+B[1]+D[1])/3);if(x>=0&&y>=0&&x<W&&y<H){float e=(A[2]+B[2]+D[2])/3,Z=z[y*W+x];if((x1-x0<2||y1-y0<2)&&(P?(Z<=0||1/e<=1/Z+.006f):e<=Z+.006f))hit=1;}}
      if(hit)f[m[q].off+t]|=side;}
  }
#pragma omp critical
  for(int i=0;i<T;i++){F[i]|=f[i];SEEN[i]+=se[i];COV[i]+=co[i];}
  }
  // neighbours of what is seen are kept too (points at the same place count as one)
  unsigned char*G=malloc(T);memcpy(G,F,T);
  for(int q=0;q<k;q++){int hs=1;while(hs<m[q].nv*3)hs*=2;int*h=malloc(4*hs),*id=malloc(4*m[q].nv);memset(h,-1,4*hs);unsigned char*vf=calloc(m[q].nv,1);
    for(int i=0;i<m[q].nv;i++){float*p=m[q].p+i*3;int a=lrintf(p[0]*5000),b=lrintf(p[1]*5000),d=lrintf(p[2]*5000);unsigned x=(a*73856093u^b*19349663u^d*83492791u)&(hs-1);for(;h[x]>=0;x=(x+1)&(hs-1)){float*o=m[q].p+h[x]*3;if(lrintf(o[0]*5000)==a&&lrintf(o[1]*5000)==b&&lrintf(o[2]*5000)==d)break;}if(h[x]<0)h[x]=i;id[i]=h[x];}
    for(int t=0;t<m[q].nt;t++)if(F[m[q].off+t])for(int e=0;e<3;e++)vf[id[m[q].i[t*3+e]]]|=F[m[q].off+t];
    for(int t=0;t<m[q].nt;t++){unsigned char g=0;for(int e=0;e<3;e++)g|=vf[id[m[q].i[t*3+e]]];if(!F[m[q].off+t])G[m[q].off+t]=g;}}
  int n[4]={0},n0[4]={0};for(int q=0;q<k;q++){int a[4]={0};for(int t=0;t<m[q].nt;t++){a[G[m[q].off+t]]++;n[G[m[q].off+t]]++;n0[F[m[q].off+t]]++;}printf("  piece %d: %d triangles, hidden %d (%.0f%%), one side %d, other side %d, both %d\n",q,m[q].nt,a[0],100.*a[0]/m[q].nt,a[1],a[2],a[3]);}
  printf("  all: hidden %d of %d (before keeping neighbours %d)\n",n[0],T,n0[0]);
  FILE*o=fopen(v[4],"wb");for(int i=0;i<T;i++){float r=COV[i]>0?SEEN[i]/COV[i]:0;fwrite(&r,4,1,o);}fclose(o);return 0;}
