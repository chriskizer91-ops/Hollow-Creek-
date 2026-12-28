// a quick look at the model without a graphics card: triangles, a real sky, soft shade from many directions
#include <math.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
typedef float f;typedef struct{f x,y,z;}v3;
static v3 V(f x,f y,f z){v3 r={x,y,z};return r;}static v3 add(v3 a,v3 b){return V(a.x+b.x,a.y+b.y,a.z+b.z);}static v3 sub(v3 a,v3 b){return V(a.x-b.x,a.y-b.y,a.z-b.z);}static v3 mul(v3 a,f k){return V(a.x*k,a.y*k,a.z*k);}
static f dot(v3 a,v3 b){return a.x*b.x+a.y*b.y+a.z*b.z;}static v3 cross(v3 a,v3 b){return V(a.y*b.z-a.z*b.y,a.z*b.x-a.x*b.z,a.x*b.y-a.y*b.x);}static v3 norm(v3 a){return mul(a,1.f/sqrtf(dot(a,a)+1e-20f));}
static f cl(f a){return a<0?0:a>1?1:a;}
// raster: q screen x,y and depth w (1/depth for perspective, -depth for straight), zb bigger is nearer
static void raster(const v3*q,const uint32_t*I,const uint8_t*use,int nt,int W,int H,f*zb,int32_t*id,int persp,int NB){
#pragma omp parallel for schedule(dynamic) if(NB>1)
 for(int band=0;band<NB;band++){int y0=H*band/NB,y1=H*(band+1)/NB;
 for(int t=0;t<nt;t++){if(use&&!use[t])continue;v3 a=q[I[t*3]],b=q[I[t*3+1]],c=q[I[t*3+2]];if(persp&&(a.z<=0||b.z<=0||c.z<=0))continue;
  f mny=fminf(a.y,fminf(b.y,c.y)),mxy=fmaxf(a.y,fmaxf(b.y,c.y));if(mxy<y0||mny>y1)continue;f mnx=fminf(a.x,fminf(b.x,c.x)),mxx=fmaxf(a.x,fmaxf(b.x,c.x));if(mxx<0||mnx>W)continue;
  f ar=(b.x-a.x)*(c.y-a.y)-(b.y-a.y)*(c.x-a.x);if(fabsf(ar)<1e-12f)continue;f ia=1/ar;int X0=fmaxf(0,ceilf(mnx-.5f)),X1=fminf(W-1,floorf(mxx-.5f)),Y0=fmaxf(y0,ceilf(mny-.5f)),Y1=fminf(y1-1,floorf(mxy-.5f));
  for(int y=Y0;y<=Y1;y++){f py=y+.5f;for(int x=X0;x<=X1;x++){f px=x+.5f;f w1=((px-a.x)*(c.y-a.y)-(py-a.y)*(c.x-a.x))*ia,w2=((b.x-a.x)*(py-a.y)-(b.y-a.y)*(px-a.x))*ia,w0=1-w1-w2;if(w0<-1e-5f||w1<-1e-5f||w2<-1e-5f)continue;f z=w0*a.z+w1*b.z+w2*c.z;int k=y*W+x;if(z>zb[k]){zb[k]=z;if(id)id[k]=t;}}}}}
}
static const f*ENV[8];static int EW[8],EH[8];
static v3 env1(int l,v3 d){int w=EW[l],h=EH[l];f u=(atan2f(d.y,d.x)/(2*M_PI)+.5f)*w-.5f,v=(asinf(cl((d.z+1)/2)*2-1)/M_PI+.5f)*h-.5f;int i=floorf(u),j=floorf(v);f fu=u-i,fv=v-j;v3 s=V(0,0,0);for(int b=0;b<2;b++)for(int a=0;a<2;a++){int x=((i+a)%w+w)%w,y=j+b;y=y<0?0:y>=h?h-1:y;const f*p=ENV[l]+(y*w+x)*3;f k=(a?fu:1-fu)*(b?fv:1-fv);s=add(s,mul(V(p[0],p[1],p[2]),k));}return s;}
static v3 env(v3 d,f r){f l=cl(r)*6;int i=l;if(i>5)i=5;f k=l-i;return add(mul(env1(i,d),1-k),mul(env1(i+1,d),k));}
// everything in Blender's frame. mat: r g b metal rough coat trans emit
void shot(const f*P,const f*N,const uint32_t*I,const int32_t*TM,int nv,int nt,const f*mat,const f*cam /*eye right up back focal(px) or -scale*/,int W,int H,const f**envs,const int*ew,const int*eh,const f*sun /*dir col*/,const f*dirs /*n x (dir col)*/,int nd,int SM,const f*ctr,f rad,int mode,f*out){
 for(int i=0;i<7;i++){ENV[i]=envs[i];EW[i]=ew[i];EH[i]=eh[i];}
 v3 eye=V(cam[0],cam[1],cam[2]),cr=V(cam[3],cam[4],cam[5]),cu=V(cam[6],cam[7],cam[8]),cb=V(cam[9],cam[10],cam[11]);f fo=cam[12];int pers=fo>0;const v3*p=(const v3*)P,*n=(const v3*)N;
 v3*q=malloc(sizeof(v3)*nv);uint8_t*op=malloc(nt),*gl=malloc(nt);for(int t=0;t<nt;t++){op[t]=mat[TM[t]*8+6]<.5f;gl[t]=!op[t];}
#pragma omp parallel for
 for(int i=0;i<nv;i++){v3 d=sub(p[i],eye);f x=dot(d,cr),y=dot(d,cu),z=-dot(d,cb);if(pers){f iz=z>.005f?1/z:-1;q[i]=V(W/2.f+x*fo*iz,H/2.f-y*fo*iz,iz);}else q[i]=V(W/2.f-x*fo,H/2.f+y*fo,1e3f-z);}
 int np=W*H;f*zb=calloc(np,4);int32_t*id=malloc(np*4);memset(id,255,np*4);raster(q,I,op,nt,W,H,zb,id,pers,8);
 // shade maps
 int nm=nd+1;f*maps=malloc((size_t)nm*SM*SM*4);v3*mr=malloc(sizeof(v3)*nm),*mu=malloc(sizeof(v3)*nm),*md=malloc(sizeof(v3)*nm),*mc=malloc(sizeof(v3)*nm);v3 c=V(ctr[0],ctr[1],ctr[2]);
#pragma omp parallel for schedule(dynamic)
 for(int m=0;m<nm;m++){const f*s=m?dirs+(m-1)*6:sun;v3 d=V(s[0],s[1],s[2]);md[m]=d;mc[m]=V(s[3],s[4],s[5]);v3 h=fabsf(d.z)<.9f?V(0,0,1):V(1,0,0);mr[m]=norm(cross(h,d));mu[m]=cross(d,mr[m]);f*zz=maps+(size_t)m*SM*SM;for(int i=0;i<SM*SM;i++)zz[i]=-1e9f;if(mc[m].x+mc[m].y+mc[m].z<=0||mode>1)continue;
  v3*qq=malloc(sizeof(v3)*nv);for(int i=0;i<nv;i++){v3 e=sub(p[i],c);qq[i]=V((dot(e,mr[m])/rad*.5f+.5f)*SM,(dot(e,mu[m])/rad*.5f+.5f)*SM,dot(e,d));}
  raster(qq,I,op,nt,SM,SM,zz,0,0,1);free(qq);}
#pragma omp parallel for
 for(int i=0;i<nv;i++){v3 d=sub(p[i],eye);f x=dot(d,cr),y=dot(d,cu),z=-dot(d,cb);if(pers){f iz=z>.005f?1/z:-1;q[i]=V(W/2.f+x*fo*iz,H/2.f-y*fo*iz,iz);}else q[i]=V(W/2.f-x*fo,H/2.f+y*fo,1e3f-z);}
 // glass: up to 6 layers, by peeling
 int NL=6;for(int layer=-1;layer<NL;layer++){
  static f*zl=0;static int32_t*il=0;
  if(layer<0){}
  #define SHADE
  if(layer<0){
#pragma omp parallel for schedule(dynamic,8)
  for(int y=0;y<H;y++)for(int x=0;x<W;x++){int k=y*W+x;f sx=(x+.5f-W/2.f)/fabsf(fo),sy=(H/2.f-y-.5f)/fabsf(fo);v3 ro=eye,rd;if(pers)rd=norm(sub(add(mul(cr,sx),mul(cu,sy)),cb));else{ro=add(eye,add(mul(cr,sx),mul(cu,sy)));rd=mul(cb,-1);}
   v3 L,gn,sn,pos;f base[3],metal,rough,coat,emit=0;int t=id[k];
   if(t<0){ // ground
    if(rd.z<-1e-4f&&ro.z>0){f s=-ro.z/rd.z;pos=add(ro,mul(rd,s));sn=gn=V(0,0,1);base[0]=base[1]=base[2]=.12f;metal=0;rough=.05f;coat=0;if(s>60||mode){v3 e=mode?V(.55f,.55f,.55f):env(V(rd.x,rd.y,-rd.z*.0f+.02f),.0f);out[k*3]=e.x*.6f;out[k*3+1]=e.y*.6f;out[k*3+2]=e.z*.6f;continue;}}
    else{v3 e=mode?V(.6f,.6f,.6f):env(rd,.0f);out[k*3]=e.x;out[k*3+1]=e.y;out[k*3+2]=e.z;continue;}}
   else{v3 a=p[I[t*3]],b=p[I[t*3+1]],cc=p[I[t*3+2]];gn=cross(sub(b,a),sub(cc,a));f den=dot(gn,rd);f s=dot(gn,sub(a,ro))/(fabsf(den)>1e-20f?den:1e-20f);pos=add(ro,mul(rd,s));f g2=dot(gn,gn)+1e-30f;v3 e=sub(pos,a);f w1=dot(cross(e,sub(cc,a)),gn)/g2,w2=dot(cross(sub(b,a),e),gn)/g2;w1=cl(w1);w2=cl(w2);if(w1+w2>1){f s2=w1+w2;w1/=s2;w2/=s2;}sn=norm(add(mul(n[I[t*3]],1-w1-w2),add(mul(n[I[t*3+1]],w1),mul(n[I[t*3+2]],w2))));gn=norm(gn);int back=dot(gn,rd)>0;if(back)gn=mul(gn,-1);if(dot(sn,gn)<0)sn=mul(sn,-1);
    const f*m=mat+TM[t]*8;base[0]=m[0];base[1]=m[1];base[2]=m[2];metal=m[3];rough=m[4];coat=m[5];emit=m[7];
    if(mode==1){base[0]=base[1]=base[2]=.5f;metal=0;rough=.45f;coat=0;emit=0;}
    if(mode==4&&back){out[k*3]=1;out[k*3+1]=0;out[k*3+2]=1;continue;}
    if(mode==3){out[k*3]=sn.x*.5f+.5f;out[k*3+1]=sn.y*.5f+.5f;out[k*3+2]=sn.z*.5f+.5f;continue;}
    if(mode==2){v3 r=sub(rd,mul(sn,2*dot(rd,sn)));f an=atan2f(r.z,sqrtf(r.x*r.x+r.y*r.y))*180/M_PI,az=atan2f(r.y,r.x)*180/M_PI;f z=(fabsf(fmodf(an+360,10)-5)<2.5f)?.9f:.06f;f z2=(fabsf(fmodf(az+720,20)-10)<.7f)?.5f:1.f;out[k*3]=z*z2;out[k*3+1]=z;out[k*3+2]=z*z2;continue;}}
   v3 po=add(pos,mul(gn,fmaxf(.0012f,1.3f*rad/SM)));f dif[3]={0,0,0};f sv=0;
   uint32_t hs=(uint32_t)(x*73856093u)^(uint32_t)(y*19349663u);f jx=((hs>>3)&255)/255.f-.5f,jy=((hs>>13)&255)/255.f-.5f;
   for(int m=0;m<nm;m++){f nl=dot(sn,md[m]);if(nl<=0||mc[m].x+mc[m].y+mc[m].z<=0)continue;v3 e=sub(po,c);f u=(dot(e,mr[m])/rad*.5f+.5f)*SM+jx*1.5f,v=(dot(e,mu[m])/rad*.5f+.5f)*SM+jy*1.5f;f vis=1;if(u>=0&&v>=0&&u<SM&&v<SM){f zz=maps[(size_t)m*SM*SM+(int)v*SM+(int)u];if(zz>dot(e,md[m])+.35f*rad/SM+.0005f)vis=0;}dif[0]+=mc[m].x*nl*vis;dif[1]+=mc[m].y*nl*vis;dif[2]+=mc[m].z*nl*vis;if(m)sv+=vis*nl;else sv+=0;}
   f sn0=0;for(int m=1;m<nm;m++){f nl=dot(sn,md[m]);if(nl>0)sn0+=nl;}f open=sn0>0?sv/sn0:0;
   // light from the ground below
   {f d=cl(.5f-.5f*sn.z);v3 e=env1(6,V(0,0,-1));f o=.35f+.65f*open;if(sn0<=0||sn.z<0)o=.5f;dif[0]+=e.x*d*1.5f*o;dif[1]+=e.y*d*1.5f*o;dif[2]+=e.z*d*1.5f*o;}
   v3 r=sub(rd,mul(sn,2*dot(rd,sn)));f nv2=cl(-dot(rd,sn));f fr=powf(1-nv2,5);v3 er=env(r,rough),ec=coat>0?env(r,.02f):er;f oc=.25f+.75f*open;if(t<0)oc=1;
   f col[3];f erv[3]={er.x,er.y,er.z},ecv[3]={ec.x,ec.y,ec.z};
   for(int j=0;j<3;j++){f f0=.04f*(1-metal)+base[j]*metal;f F=f0+(fmaxf(1-rough,f0)-f0)*fr;col[j]=dif[j]*base[j]*(1-metal)+erv[j]*F*oc;if(coat>0){f Fc=(.04f+.96f*fr)*coat;col[j]=col[j]*(1-Fc)+ecv[j]*Fc*oc;}col[j]+=emit*base[j];}
   // sun's glint
   {v3 h=norm(sub(md[0],rd));f nh=cl(dot(sn,h)),a=fmaxf((coat>0?.08f:rough),.05f);a*=a;f dd=nh*nh*(a*a-1)+1;f D=a*a/(M_PI*dd*dd);v3 e=sub(po,c);f u=(dot(e,mr[0])/rad*.5f+.5f)*SM,v=(dot(e,mu[0])/rad*.5f+.5f)*SM;f vis=1;if(u>=0&&v>=0&&u<SM&&v<SM&&maps[(int)v*SM+(int)u]>dot(e,md[0])+.004f)vis=0;f nl=cl(dot(sn,md[0]));f s=fminf(D*.25f,40)*nl*vis;f*mcf=(f*)&mc[0];for(int j=0;j<3;j++){f f0=.04f*(1-metal)+base[j]*metal;col[j]+=s*f0*mcf[j]*3;}}
   out[k*3]=col[0];out[k*3+1]=col[1];out[k*3+2]=col[2];}
  if(mode==1||mode==3||mode==4)break;int any=0;for(int t=0;t<nt;t++)any|=gl[t];if(!any)break;continue;}
  // glass, back to front: farthest first by peeling from behind
  if(layer==0){zl=malloc(np*4);il=malloc(np*4);memcpy(zl,zb,np*4);}
  // find the farthest glass nearer than zl : raster on negative depth
  {f*zt=malloc(np*4);int32_t*it=malloc(np*4);memset(it,255,np*4);for(int i=0;i<np;i++)zt[i]=1e30f;int hit=0;
#pragma omp parallel for schedule(static) reduction(|:hit)
   for(int band=0;band<8;band++){int y0=H*band/8,y1=H*(band+1)/8;for(int t=0;t<nt;t++){if(!gl[t])continue;v3 a=q[I[t*3]],b=q[I[t*3+1]],c2=q[I[t*3+2]];if(pers&&(a.z<=0||b.z<=0||c2.z<=0))continue;f mny=fminf(a.y,fminf(b.y,c2.y)),mxy=fmaxf(a.y,fmaxf(b.y,c2.y));if(mxy<y0||mny>y1)continue;f mnx=fminf(a.x,fminf(b.x,c2.x)),mxx=fmaxf(a.x,fmaxf(b.x,c2.x));f ar=(b.x-a.x)*(c2.y-a.y)-(b.y-a.y)*(c2.x-a.x);if(fabsf(ar)<1e-12f)continue;f ia=1/ar;int X0=fmaxf(0,ceilf(mnx-.5f)),X1=fminf(W-1,floorf(mxx-.5f)),Y0=fmaxf(y0,ceilf(mny-.5f)),Y1=fminf(y1-1,floorf(mxy-.5f));
    for(int y=Y0;y<=Y1;y++)for(int x=X0;x<=X1;x++){f px=x+.5f,py=y+.5f;f w1=((px-a.x)*(c2.y-a.y)-(py-a.y)*(c2.x-a.x))*ia,w2=((b.x-a.x)*(py-a.y)-(b.y-a.y)*(px-a.x))*ia,w0=1-w1-w2;if(w0<0||w1<0||w2<0)continue;f z=w0*a.z+w1*b.z+w2*c2.z;int k=y*W+x;if(z>zl[k]*(pers?1.00001f:1)+(pers?0:1e-4f)&&z<zt[k]){zt[k]=z;it[k]=t;hit|=1;}}}}
   if(!hit){free(zt);free(it);break;}
#pragma omp parallel for schedule(dynamic,8)
   for(int y=0;y<H;y++)for(int x=0;x<W;x++){int k=y*W+x;int t=it[k];if(t<0)continue;zl[k]=zt[k];f sx=(x+.5f-W/2.f)/fabsf(fo),sy=(H/2.f-y-.5f)/fabsf(fo);v3 ro=eye,rd;if(pers)rd=norm(sub(add(mul(cr,sx),mul(cu,sy)),cb));else{ro=add(eye,add(mul(cr,sx),mul(cu,sy)));rd=mul(cb,-1);}
    v3 a=p[I[t*3]],b=p[I[t*3+1]],cc=p[I[t*3+2]];v3 gn=cross(sub(b,a),sub(cc,a));f s=dot(gn,sub(a,ro))/dot(gn,rd);v3 pos=add(ro,mul(rd,s));f g2=dot(gn,gn)+1e-30f;v3 e=sub(pos,a);f w1=cl(dot(cross(e,sub(cc,a)),gn)/g2),w2=cl(dot(cross(sub(b,a),e),gn)/g2);v3 sn=norm(add(mul(n[I[t*3]],1-w1-w2),add(mul(n[I[t*3+1]],w1),mul(n[I[t*3+2]],w2))));if(dot(sn,rd)>0)sn=mul(sn,-1);const f*m=mat+TM[t]*8;v3 r=sub(rd,mul(sn,2*dot(rd,sn)));f F=.04f+.96f*powf(1-cl(-dot(rd,sn)),5);v3 er=env(r,m[4]);f*o=out+k*3;f*ev=(f*)&er;for(int j=0;j<3;j++)o[j]=o[j]*(1-F)*sqrtf(m[j])+ev[j]*F+m[7]*m[j];}
   free(zt);free(it);if(layer==NL-1)break;}
 }
 free(q);free(op);free(gl);free(zb);free(id);free(maps);free(mr);free(mu);free(md);free(mc);
}
// loose pieces: every corner gets the number of its piece
void pieces(const uint32_t*I,int nt,int nv,int32_t*l){for(int i=0;i<nv;i++)l[i]=i;
 for(int t=0;t<nt;t++)for(int k=1;k<3;k++){int a=I[t*3],b=I[t*3+k];while(l[a]!=a)a=l[a]=l[l[a]];while(l[b]!=b)b=l[b]=l[l[b]];if(a<b)l[b]=a;else l[a]=b;}
 for(int i=0;i<nv;i++){int a=i;while(l[a]!=a)a=l[a];l[i]=a;}}
