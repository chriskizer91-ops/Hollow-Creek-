// visibility and ambient light: depth pictures from many directions
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#include <string.h>
#define R 1792
#define ND 240
typedef struct{int nv,nt;float*p,*n;unsigned*i;float off[3];float mz;int occ;int tgt;char nm[64];unsigned short*vc;float*a,*w;}M;
static void*rd(const char*f,long*n){FILE*h=fopen(f,"rb");if(!h){printf("no %s\n",f);exit(1);}fseek(h,0,2);*n=ftell(h);rewind(h);void*b=malloc(*n);fread(b,1,*n,h);fclose(h);return b;}
static float*Z;
int main(int c,char**v){ // vis key fx wb R tw  (pieces fixed)
 const char*K=v[1];float fx=atof(v[2]),wb=atof(v[3]),Rw=atof(v[4]),tw=atof(v[5]);
 const char*nm[]={"body","hood","liner","engine","brake","wheel","bodyG"};M m[16];int k=0;
 for(int q=0;q<7;q++){int reps=q==4||q==5?4:1;for(int r=0;r<reps;r++){M*o=&m[k++];char f[99];long n;snprintf(f,99,"%s_%s.pos",K,nm[q]);o->p=rd(f,&n);o->nv=n/12;snprintf(f,99,"%s_%s.nrm",K,nm[q]);o->n=rd(f,&n);snprintf(f,99,"%s_%s.idx",K,nm[q]);o->i=rd(f,&n);o->nt=n/12;o->mz=1;o->off[0]=o->off[1]=o->off[2]=0;
   if(reps==4){o->off[0]=r<2?fx:fx-wb;o->off[1]=Rw;o->mz=r&1?-1:1;o->off[2]=o->mz*tw;for(int j=0;j<o->nv;j++){}}
   o->occ=q==5?2:q==6?0:1;o->tgt=r==0||reps==1;strcpy(o->nm,nm[q]);o->vc=calloc(o->nt,2);o->a=calloc(o->nv,4);o->w=calloc(o->nv,4);}}
 Z=malloc(R*R*4);float*Z2=malloc(R*R*4);
 for(int d=0;d<ND;d++){float y=1-2*(d+.5f)/ND,rr=sqrtf(1-y*y),an=d*2.399963f,D[3]={rr*cosf(an),y,rr*sinf(an)};
  float U[3],V[3];{float t[3]={fabsf(D[1])>.9?1:0,fabsf(D[1])>.9?0:1,0};U[0]=t[1]*D[2]-t[2]*D[1];U[1]=t[2]*D[0]-t[0]*D[2];U[2]=t[0]*D[1]-t[1]*D[0];float l=sqrtf(U[0]*U[0]+U[1]*U[1]+U[2]*U[2]);for(int j=0;j<3;j++)U[j]/=l;V[0]=D[1]*U[2]-D[2]*U[1];V[1]=D[2]*U[0]-D[0]*U[2];V[2]=D[0]*U[1]-D[1]*U[0];}
  float S=R/6.2f;for(int j=0;j<R*R;j++)Z[j]=-1e9;
#define PJ(o,vi,X,Y,Q) {float*e=(o)->p+3*(vi);float a=e[0]+(o)->off[0],b=e[1]+(o)->off[1]-1.0f,g=e[2]*(o)->mz+(o)->off[2];X=(a*U[0]+b*U[1]+g*U[2])*S+R/2;Y=(a*V[0]+b*V[1]+g*V[2])*S+R/2;Q=a*D[0]+b*D[1]+g*D[2];}
  for(int pass=1;pass<=2;pass++){for(int q=0;q<k;q++){M*o=&m[q];if(o->occ!=pass)continue;for(int t=0;t<o->nt;t++){float x[3],yy[3],z[3];for(int j=0;j<3;j++)PJ(o,o->i[t*3+j],x[j],yy[j],z[j]);
    float ar=(x[1]-x[0])*(yy[2]-yy[0])-(x[2]-x[0])*(yy[1]-yy[0]);if(fabsf(ar)<1e-6)continue;int x0=ceilf(fminf(x[0],fminf(x[1],x[2]))-.5f),x1=floorf(fmaxf(x[0],fmaxf(x[1],x[2]))-.5f),y0=ceilf(fminf(yy[0],fminf(yy[1],yy[2]))-.5f),y1=floorf(fmaxf(yy[0],fmaxf(yy[1],yy[2]))-.5f);
    if(x0<0)x0=0;if(y0<0)y0=0;if(x1>=R)x1=R-1;if(y1>=R)y1=R-1;float ia=1/ar;
    for(int py=y0;py<=y1;py++)for(int px=x0;px<=x1;px++){float X=px+.5f,Y=py+.5f;float w1=((X-x[0])*(yy[2]-yy[0])-(x[2]-x[0])*(Y-yy[0]))*ia,w2=((x[1]-x[0])*(Y-yy[0])-(X-x[0])*(yy[1]-yy[0]))*ia;if(w1<0||w2<0||w1+w2>1)continue;float zz=z[0]+w1*(z[1]-z[0])+w2*(z[2]-z[0]);float*o2=&Z[py*R+px];if(zz>*o2)*o2=zz;}}}
   if(pass==1){ // what shows, with the wheels off
    for(int q=0;q<k;q++){M*o=&m[q];if(!o->tgt)continue;for(int t=0;t<o->nt;t++){int hit=0;for(int s=0;s<4&&!hit;s++){float X=0,Y=0,Q=0;static const float W[4][3]={{.3334f,.3333f,.3333f},{.8f,.1f,.1f},{.1f,.8f,.1f},{.1f,.1f,.8f}};for(int j=0;j<3;j++){float qa,qb,qg;PJ(o,o->i[t*3+j],qa,qb,qg);X+=qa*W[s][j];Y+=qb*W[s][j];Q+=qg*W[s][j];}int px=X,py=Y;if(px<0||py<0||px>=R||py>=R){hit=1;break;}if(Q>=Z[py*R+px]-.0035f)hit=1;}o->vc[t]+=hit;}}}}
  for(int q=0;q<k;q++){M*o=&m[q];if(!o->tgt)continue;for(int j=0;j<o->nv;j++){float*n=o->n+3*j,co=n[0]*D[0]+n[1]*D[1]+n[2]*o->mz*D[2];if(co<=.05f)continue;co*=D[1]>0?1:.45f;float X,Y,Q;PJ(o,j,X,Y,Q);X+=(n[0]*U[0]+n[1]*U[1]+n[2]*o->mz*U[2])*.012f*S;Y+=(n[0]*V[0]+n[1]*V[1]+n[2]*o->mz*V[2])*.012f*S;Q+=.012f*(n[0]*D[0]+n[1]*D[1]+n[2]*o->mz*D[2])+.004f;int px=X,py=Y;o->w[j]+=co;if(px<0||py<0||px>=R||py>=R||Q>=Z[py*R+px])o->a[j]+=co;}}}
 for(int q=0;q<k;q++){M*o=&m[q];if(!o->tgt)continue;char f[99];snprintf(f,99,"%s_%s.vis",K,o->nm);FILE*h=fopen(f,"wb");fwrite(o->vc,2,o->nt,h);fclose(h);long s=0,s4=0;for(int t=0;t<o->nt;t++){s+=o->vc[t]>0;s4+=o->vc[t]>=4;}double A=0;for(int j=0;j<o->nv;j++){o->a[j]=o->w[j]>0?o->a[j]/o->w[j]:.5f;A+=o->a[j];}
  snprintf(f,99,"%s_%s.ao",K,o->nm);h=fopen(f,"wb");fwrite(o->a,4,o->nv,h);fclose(h);printf("%s %s tris %d seen %ld seen4 %ld ao %.2f\n",K,o->nm,o->nt,s,s4,A/o->nv);}
}
