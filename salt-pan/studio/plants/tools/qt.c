/* A small light tracer for looking at the models while they are made: triangles, pictures by uv, relief, sun and sky, three bounces.
   It is only for the maker's eye; the film's pictures come from Blender (view) and the film set. */
#include <math.h>
#include <stdint.h>
#include <stdlib.h>
#include <string.h>
#include <pthread.h>
typedef struct{float a[3],b[3];int l,n;}Node;
typedef struct{int w,h,c;const uint8_t*d;}Tex;
typedef struct{float col[3],rough,spec,coat,coatr,metal,thin,emit[3],bump;int tex,btex;float sx,sy;}Mat;
typedef struct{const float*P,*N,*U;const uint32_t*I;const uint16_t*M;int nt;Node*nd;int nn;int*id;const Mat*mt;const Tex*tx;const float*env;int eh,ew;float sun[3],sunc[3],sunr,turn;int ground;float gc[3];float gy;int clay;float eye[3],fw[3],rt[3],up[3],fov;int W,H,spp;float*out;int next;pthread_mutex_t mu;float ap,fd;float estr;}Sc;
static float lut[256];
static inline float mn(float a,float b){return a<b?a:b;}static inline float mx(float a,float b){return a>b?a:b;}
static inline float dot(const float*a,const float*b){return a[0]*b[0]+a[1]*b[1]+a[2]*b[2];}
static inline void cross(const float*a,const float*b,float*o){o[0]=a[1]*b[2]-a[2]*b[1];o[1]=a[2]*b[0]-a[0]*b[2];o[2]=a[0]*b[1]-a[1]*b[0];}
static inline void norm(float*a){float l=1/sqrtf(dot(a,a)+1e-20f);a[0]*=l;a[1]*=l;a[2]*=l;}
typedef struct{Sc*s;float*c;float*bb;}Bd;
static int build(Bd*b,int lo,int hi,int depth){Sc*s=b->s;int me=__sync_fetch_and_add(&s->nn,1);Node*n=&s->nd[me];float a[3]={1e30f,1e30f,1e30f},z[3]={-1e30f,-1e30f,-1e30f},ca[3]={1e30f,1e30f,1e30f},cz[3]={-1e30f,-1e30f,-1e30f};
 for(int i=lo;i<hi;i++){int t=s->id[i];for(int k=0;k<3;k++){a[k]=mn(a[k],b->bb[6*t+k]);z[k]=mx(z[k],b->bb[6*t+3+k]);ca[k]=mn(ca[k],b->c[3*t+k]);cz[k]=mx(cz[k],b->c[3*t+k]);}}
 memcpy(n->a,a,12);memcpy(n->b,z,12);if(hi-lo<=4||depth>58){n->l=lo;n->n=hi-lo;return me;}
 int ax=0;for(int k=1;k<3;k++)if(cz[k]-ca[k]>cz[ax]-ca[ax])ax=k;float ex=cz[ax]-ca[ax];int mid=(lo+hi)/2;
 if(ex>1e-12f){enum{B=16};int cn[B]={0};float ba[B][3],bz[B][3];for(int q=0;q<B;q++)for(int k=0;k<3;k++){ba[q][k]=1e30f;bz[q][k]=-1e30f;}
  for(int i=lo;i<hi;i++){int t=s->id[i],q=(int)((b->c[3*t+ax]-ca[ax])/ex*B);if(q>=B)q=B-1;if(q<0)q=0;cn[q]++;for(int k=0;k<3;k++){ba[q][k]=mn(ba[q][k],b->bb[6*t+k]);bz[q][k]=mx(bz[q][k],b->bb[6*t+3+k]);}}
  float ar[B];int c=0;float A[3]={1e30f,1e30f,1e30f},Z[3]={-1e30f,-1e30f,-1e30f};int cl[B];
  for(int q=0;q<B-1;q++){c+=cn[q];for(int k=0;k<3;k++){A[k]=mn(A[k],ba[q][k]);Z[k]=mx(Z[k],bz[q][k]);}float x=Z[0]-A[0],y=Z[1]-A[1],w=Z[2]-A[2];ar[q]=c?(x*y+y*w+w*x)*c:0;cl[q]=c;}
  c=0;for(int k=0;k<3;k++){A[k]=1e30f;Z[k]=-1e30f;}float best=1e30f;int bq=-1;
  for(int q=B-1;q>0;q--){c+=cn[q];for(int k=0;k<3;k++){A[k]=mn(A[k],ba[q][k]);Z[k]=mx(Z[k],bz[q][k]);}float x=Z[0]-A[0],y=Z[1]-A[1],w=Z[2]-A[2];float f=ar[q-1]+(c?(x*y+y*w+w*x)*c:0);if(c&&cl[q-1]&&f<best){best=f;bq=q;}}
  if(bq>0){int i=lo,j=hi-1;while(i<=j){int t=s->id[i],q=(int)((b->c[3*t+ax]-ca[ax])/ex*B);if(q>=B)q=B-1;if(q<0)q=0;if(q<bq)i++;else{int u=s->id[j];s->id[j]=t;s->id[i]=u;j--;}}if(i>lo&&i<hi)mid=i;}}
 n->n=0;build(b,lo,mid,depth+1);int r=build(b,mid,hi,depth+1);s->nd[me].l=r;return me;}
static int hit(const Sc*s,const float*o,const float*d,float*tm,float*bu,float*bv,int any){float iv[3];for(int k=0;k<3;k++)iv[k]=1/(fabsf(d[k])>1e-12f?d[k]:(d[k]<0?-1e-12f:1e-12f));int st[128],sp=0,cur=0,id=-1;
 for(;;){const Node*n=&s->nd[cur];
  if(n->n){for(int i=n->l;i<n->l+n->n;i++){int t=s->id[i];const float*p=s->P+3*s->I[3*t],*q=s->P+3*s->I[3*t+1],*r=s->P+3*s->I[3*t+2];float e1[3]={q[0]-p[0],q[1]-p[1],q[2]-p[2]},e2[3]={r[0]-p[0],r[1]-p[1],r[2]-p[2]},h[3];cross(d,e2,h);float a=dot(e1,h);if(fabsf(a)<1e-16f)continue;float f=1/a,S[3]={o[0]-p[0],o[1]-p[1],o[2]-p[2]};float u=f*dot(S,h);if(u<-1e-6f||u>1.000001f)continue;float Q[3];cross(S,e1,Q);float v=f*dot(d,Q);if(v<-1e-6f||u+v>1.000001f)continue;float T=f*dot(e2,Q);if(T>0&&T<*tm){*tm=T;*bu=u;*bv=v;id=t;if(any)return id;}}
   if(!sp)break;cur=st[--sp];continue;}
  int L=cur+1,R=n->l;float tl,tr;const Node*c=&s->nd[L];float a0=0,a1=*tm;for(int k=0;k<3;k++){float x=(c->a[k]-o[k])*iv[k],y=(c->b[k]-o[k])*iv[k];a0=mx(a0,mn(x,y));a1=mn(a1,mx(x,y));}tl=a0<=a1*1.00001f?a0:1e30f;c=&s->nd[R];a0=0;a1=*tm;for(int k=0;k<3;k++){float x=(c->a[k]-o[k])*iv[k],y=(c->b[k]-o[k])*iv[k];a0=mx(a0,mn(x,y));a1=mn(a1,mx(x,y));}tr=a0<=a1*1.00001f?a0:1e30f;
  if(tl<1e29f&&tr<1e29f){if(tl<tr){st[sp++]=R;cur=L;}else{st[sp++]=L;cur=R;}}else if(tl<1e29f)cur=L;else if(tr<1e29f)cur=R;else{if(!sp)break;cur=st[--sp];}}
 return id;}
static inline uint32_t rn(uint32_t*x){*x^=*x<<13;*x^=*x>>17;*x^=*x<<5;return *x;}static inline float rf(uint32_t*x){return (rn(x)>>8)*(1.f/16777216.f);}
static void texel(const Tex*t,float u,float v,float*o){u-=floorf(u);v-=floorf(v);float x=u*t->w-.5f,y=(1-v)*t->h-.5f;int i=(int)floorf(x),j=(int)floorf(y);float fx=x-i,fy=y-j;for(int k=0;k<t->c;k++)o[k]=0;for(int b=0;b<2;b++)for(int a=0;a<2;a++){int X=(i+a+t->w)%t->w,Y=(j+b+t->h)%t->h;float w=(a?fx:1-fx)*(b?fy:1-fy);const uint8_t*p=t->d+((size_t)Y*t->w+X)*t->c;for(int k=0;k<t->c;k++)o[k]+=w*(t->c==1?p[k]/255.f:lut[p[k]]);}}
static void sky(const Sc*s,const float*d,float*o){float X=d[0],Y=-d[2],Z=d[1];float c=cosf(s->turn),q=sinf(s->turn),x=X*c-Y*q,y=X*q+Y*c;float u=-atan2f(y,x)/(2*M_PI)+.5f,v=asinf(mx(-1,mn(1,Z)))/M_PI+.5f;int i=(int)(u*s->ew)%s->ew,j=(int)(v*s->eh);if(j>=s->eh)j=s->eh-1;if(j<0)j=0;if(i<0)i+=s->ew;const float*p=s->env+3*((size_t)j*s->ew+i);for(int k=0;k<3;k++)o[k]=p[k]*s->estr;}
static void basis(const float*n,float*a,float*b){float t[3]={fabsf(n[0])>.9f?0:1.f,fabsf(n[0])>.9f?1.f:0,0};cross(t,n,a);norm(a);cross(n,a,b);}
static float gn(float x,float z){int i=(int)floorf(x),j=(int)floorf(z);float fx=x-i,fz=z-j;fx=fx*fx*(3-2*fx);fz=fz*fz*(3-2*fz);float r=0;for(int a=0;a<2;a++)for(int b=0;b<2;b++){uint32_t h=(uint32_t)(i+a)*73856093u^(uint32_t)(j+b)*19349663u;h=(h^(h>>13))*0x85EBCA6Bu;h^=h>>16;r+=(a?fx:1-fx)*(b?fz:1-fz)*((h&0xffff)/65535.f);}return r;}
static void path(const Sc*s,float*o,float*d,uint32_t*rs,float*L){float th[3]={1,1,1};L[0]=L[1]=L[2]=0;
 for(int bo=0;bo<4;bo++){float t=1e30f,u,v;int id=hit(s,o,d,&t,&u,&v,0);float n[3],g[3],p[3],col[3];Mat m;memset(&m,0,sizeof m);int gr=0;
  if(s->ground&&d[1]<-1e-6f&&o[1]>s->gy){float q=(s->gy-o[1])/d[1];if(q<t){t=q;gr=1;}}
  if(!gr&&id<0){float e[3];sky(s,d,e);for(int k=0;k<3;k++)L[k]+=th[k]*e[k];return;}
  for(int k=0;k<3;k++)p[k]=o[k]+d[k]*t;
  if(gr){n[0]=n[2]=0;n[1]=1;memcpy(g,n,12);float w=0,a=.5f,f=2;for(int q=0;q<9;q++){w+=a*gn(p[0]*f+q*7,p[2]*f);a*=.62f;f*=2.4f;}for(int k=0;k<3;k++)col[k]=s->gc[k]*(.62f+.5f*w*1.0f);m.rough=s->ground==2?.02f:.95f;m.spec=s->ground==2?.7f:.2f;if(s->ground==1){float e=.0009f,f2=260;float h0=gn(p[0]*f2,p[2]*f2),hx=gn(p[0]*f2+.4f,p[2]*f2),hz=gn(p[0]*f2,p[2]*f2+.4f);n[0]-=(hx-h0)*e*f2*1.2f;n[2]-=(hz-h0)*e*f2*1.2f;f2=18;h0=gn(p[0]*f2,p[2]*f2);hx=gn(p[0]*f2+.1f,p[2]*f2);hz=gn(p[0]*f2,p[2]*f2+.1f);n[0]-=(hx-h0)*.45f;n[2]-=(hz-h0)*.45f;norm(n);}else{float f2=9,h0=gn(p[0]*f2,p[2]*f2),hx=gn(p[0]*f2+.1f,p[2]*f2),hz=gn(p[0]*f2,p[2]*f2+.1f);n[0]-=(hx-h0)*.12f;n[2]-=(hz-h0)*.12f;norm(n);}}
  else{const uint32_t*I=s->I+3*id;m=s->mt[s->M[id]];float w=1-u-v;const float*A=s->P+3*I[0],*B=s->P+3*I[1],*C=s->P+3*I[2];float e1[3],e2[3];for(int k=0;k<3;k++){e1[k]=B[k]-A[k];e2[k]=C[k]-A[k];n[k]=w*s->N[3*I[0]+k]+u*s->N[3*I[1]+k]+v*s->N[3*I[2]+k];}cross(e1,e2,g);norm(g);norm(n);if(dot(g,n)<0)for(int k=0;k<3;k++)g[k]=-g[k];
   const float*a=s->U+2*I[0],*b=s->U+2*I[1],*c=s->U+2*I[2];float uu=(w*a[0]+u*b[0]+v*c[0])*m.sx,vv=(w*a[1]+u*b[1]+v*c[1])*m.sy;memcpy(col,m.col,12);
   if(m.tex>=0)texel(&s->tx[m.tex],uu,vv,col);
   if(dot(g,d)>0){for(int k=0;k<3;k++){g[k]=-g[k];n[k]=-n[k];}}
   if(m.btex>=0){float du1=(b[0]-a[0])*m.sx,dv1=(b[1]-a[1])*m.sy,du2=(c[0]-a[0])*m.sx,dv2=(c[1]-a[1])*m.sy,det=du1*dv2-du2*dv1;if(fabsf(det)>1e-14f){const Tex*T=&s->tx[m.btex];float Tu[3],Tv[3];for(int k=0;k<3;k++){Tu[k]=(e1[k]*dv2-e2[k]*dv1)/det;Tv[k]=(e2[k]*du1-e1[k]*du2)/det;}float eu=1.f/T->w,ev=1.f/T->h,h0,h1,h2;texel(T,uu,vv,&h0);texel(T,uu+eu,vv,&h1);texel(T,uu,vv+ev,&h2);float lu=dot(Tu,Tu),lv=dot(Tv,Tv);float gu=(h1-h0)*m.bump/eu,gv=(h2-h0)*m.bump/ev;for(int k=0;k<3;k++)n[k]-=gu*Tu[k]/lu+gv*Tv[k]/lv;norm(n);}}
   if(s->clay){col[0]=col[1]=col[2]=.42f;m.rough=.6f;m.spec=.3f;m.coat=0;m.metal=0;m.thin=0;m.emit[0]=m.emit[1]=m.emit[2]=0;}
   if(dot(n,d)>-.02f){float q=dot(n,d)+.02f;for(int k=0;k<3;k++)n[k]-=d[k]*q;norm(n);}
   for(int k=0;k<3;k++)L[k]+=th[k]*m.emit[k];}
  float eps=2e-5f+t*2e-6f;
  /* the sun */
  if(s->sunc[0]>0){float ld[3],a[3],b[3];basis(s->sun,a,b);float r=sqrtf(rf(rs))*s->sunr,f=6.2831853f*rf(rs);for(int k=0;k<3;k++)ld[k]=s->sun[k]+r*(cosf(f)*a[k]+sinf(f)*b[k]);norm(ld);float c=dot(n,ld),cg=dot(g,ld);float sg=cg>0?1:-1;float f0=c>0&&cg>0?(1-m.metal):0,ft=(cg<0?m.thin*.55f:0);float w[3];float x=0;for(int k=0;k<3;k++){float tr[3]={1.5f,1.35f,.6f};w[k]=f0*col[k]*c*(1-m.thin*.45f)+ft*col[k]*tr[k]*fabsf(cg);x+=w[k];}
   if(c>0&&cg>0){float h[3]={ld[0]-d[0],ld[1]-d[1],ld[2]-d[2]};norm(h);float nh=mx(0,dot(n,h)),nv=mx(.05f,-dot(n,d)),vh=mx(0,-dot(d,h));for(int q=0;q<2;q++){float ro=q?mx(.03f,m.coatr):mx(.03f,m.rough),k0=q?.04f*m.coat:.08f*m.spec,al=ro*ro,a2=al*al,dd=nh*nh*(a2-1)+1,D=a2/(M_PI*dd*dd),k=al/2,G=1/((nv*(1-k)+k)*(c*(1-k)+k));if(q&&m.coat<=0)break;float F=k0+(1-k0)*powf(1-vh,5)*(q?m.coat:1)*(1-ro*.7f);for(int j=0;j<3;j++){float fj=q?F:F*(1-m.metal)+m.metal*col[j];w[j]+=M_PI*mn(D*G*.25f,40.f)*fj*c;}x+=1;}}
   if(x>1e-4f){float q[3],tm=1e30f,a_,b_;for(int k=0;k<3;k++)q[k]=p[k]+g[k]*sg*eps;if(hit(s,q,ld,&tm,&a_,&b_,1)<0)for(int k=0;k<3;k++)L[k]+=th[k]*w[k]*s->sunc[k];}}
  if(bo==3)return;
  /* on: mirrored or scattered */
  float nv=mx(.0f,-dot(n,d));float fc=m.coat>0?m.coat*(.04f+.96f*powf(1-nv,5)):0,f0=.08f*m.spec,fs=(f0+(1-f0)*powf(1-nv,5)*(1-m.rough*.8f));float pc=fc,ps=(1-pc)*mx(fs,m.metal);float x=rf(rs);float nd[3];float sg=1;
  if(x<pc+ps){float ro=x<pc?m.coatr:m.rough;float al=ro*ro,u1=rf(rs),u2=rf(rs)*6.2831853f,ct=sqrtf((1-u1)/(1+(al*al-1)*u1)),st=sqrtf(mx(0,1-ct*ct)),a[3],b[3],h[3];basis(n,a,b);for(int k=0;k<3;k++)h[k]=a[k]*st*cosf(u2)+b[k]*st*sinf(u2)+n[k]*ct;float q=dot(d,h);for(int k=0;k<3;k++)nd[k]=d[k]-2*q*h[k];if(dot(nd,g)<=0)return;if(x>=pc&&m.metal>0)for(int k=0;k<3;k++)th[k]*=m.metal*col[k]+(1-m.metal);}
  else{if(m.thin>0&&rf(rs)<m.thin*.5f){sg=-1;float tr[3]={1.5f,1.35f,.6f};for(int k=0;k<3;k++)th[k]*=mn(1,col[k]*tr[k]);}else for(int k=0;k<3;k++)th[k]*=col[k];float r=rf(rs),f=6.2831853f*rf(rs),a[3],b[3],q=sqrtf(r),z=sqrtf(1-r),nn[3]={n[0]*sg,n[1]*sg,n[2]*sg};basis(nn,a,b);for(int k=0;k<3;k++)nd[k]=a[k]*q*cosf(f)+b[k]*q*sinf(f)+nn[k]*z;if(dot(nd,g)*sg<=0){float q2=dot(nd,g)*sg;for(int k=0;k<3;k++)nd[k]-=2*q2*g[k]*sg;}norm(nd);}
  for(int k=0;k<3;k++){o[k]=p[k]+g[k]*(dot(nd,g)>0?1:-1)*eps;d[k]=nd[k];}}
}
static void*work(void*a){Sc*s=a;for(;;){pthread_mutex_lock(&s->mu);int y=s->next++;pthread_mutex_unlock(&s->mu);if(y>=s->H)return 0;uint32_t rs=(uint32_t)(y*7919+12345)|1;for(int q=0;q<8;q++)rn(&rs);float k=tanf(s->fov/2);
 for(int x=0;x<s->W;x++){float A[3]={0,0,0};for(int i=0;i<s->spp;i++){float px=((x+rf(&rs))/s->W*2-1)*k,py=(1-(y+rf(&rs))/s->H*2)*k*s->H/s->W;float o[3],d[3],L[3];for(int j=0;j<3;j++){d[j]=s->fw[j]+px*s->rt[j]+py*s->up[j];o[j]=s->eye[j];}
   if(s->ap>0){float r=sqrtf(rf(&rs))*s->ap,f=6.2831853f*rf(&rs),lx=r*cosf(f),ly=r*sinf(f);for(int j=0;j<3;j++){float q=o[j]+d[j]*s->fd;o[j]+=lx*s->rt[j]+ly*s->up[j];d[j]=q-o[j];}}
   norm(d);path(s,o,d,&rs,L);float mxl=mx(L[0],mx(L[1],L[2])),c=mxl>12?12/mxl:1;for(int j=0;j<3;j++)A[j]+=L[j]*c;}
  for(int j=0;j<3;j++)s->out[3*((size_t)y*s->W+x)+j]=A[j]/s->spp;}}}
/* bvh kept between pictures */
void*qt_new(const float*P,const float*N,const float*U,const uint32_t*I,const uint16_t*M,int nt){Sc*s=calloc(1,sizeof(Sc));s->P=P;s->N=N;s->U=U;s->I=I;s->M=M;s->nt=nt;s->nd=malloc(sizeof(Node)*((size_t)nt*2+2));s->id=malloc(4*(size_t)nt);Bd b={s,malloc(12*(size_t)nt),malloc(24*(size_t)nt)};
 for(int t=0;t<nt;t++){s->id[t]=t;for(int k=0;k<3;k++){float a=P[3*I[3*t]+k],q=P[3*I[3*t+1]+k],r=P[3*I[3*t+2]+k];b.bb[6*(size_t)t+k]=mn(a,mn(q,r));b.bb[6*(size_t)t+3+k]=mx(a,mx(q,r));b.c[3*(size_t)t+k]=(b.bb[6*(size_t)t+k]+b.bb[6*(size_t)t+3+k])/2;}}
 build(&b,0,nt,0);free(b.c);free(b.bb);for(int i=0;i<256;i++){float c=i/255.f;lut[i]=c<=.04045f?c/12.92f:powf((c+.055f)/1.055f,2.4f);}return s;}
void qt_free(Sc*s){free(s->nd);free(s->id);free(s);}
void qt_shot(Sc*s,const Mat*mt,const Tex*tx,const float*env,int eh,int ew,float estr,const float*f,int W,int H,int spp,int ground,int clay,int threads,float*out){/* f: eye fw rt up fov sun(3) sunc(3) sunr turn gc(3) gy ap fd */
 s->mt=mt;s->tx=tx;s->env=env;s->eh=eh;s->ew=ew;s->estr=estr;memcpy(s->eye,f,12);memcpy(s->fw,f+3,12);memcpy(s->rt,f+6,12);memcpy(s->up,f+9,12);s->fov=f[12];memcpy(s->sun,f+13,12);memcpy(s->sunc,f+16,12);s->sunr=f[19];s->turn=f[20];memcpy(s->gc,f+21,12);s->gy=f[24];s->ap=f[25];s->fd=f[26];s->W=W;s->H=H;s->spp=spp;s->ground=ground;s->clay=clay;s->out=out;s->next=0;pthread_mutex_init(&s->mu,0);pthread_t t[16];for(int i=0;i<threads;i++)pthread_create(&t[i],0,work,s);for(int i=0;i<threads;i++)pthread_join(t[i],0);}
