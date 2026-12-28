/* Small helpers for packing: which triangles hang together, and an order of triangles that keeps neighbours close (smaller files, faster drawing). gcc -O3 -shared -fPIC */
#include <stdint.h>
#include <stdlib.h>
static int32_t root(int32_t*p,int32_t a){while(p[a]!=a){p[a]=p[p[a]];a=p[a];}return a;}
void loose(int32_t n,const int32_t*I,int64_t m,int32_t*p){for(int32_t i=0;i<n;i++)p[i]=i;for(int64_t t=0;t<m;t++){int32_t a=root(p,I[3*t]);for(int k=1;k<3;k++){int32_t b=root(p,I[3*t+k]);if(a!=b){if(a<b)p[b]=a;else{p[a]=b;a=b;}}}}for(int32_t i=0;i<n;i++)p[i]=root(p,i);}
void order(int32_t n,const int32_t*I,int64_t m,int64_t*out){
  int64_t*st=calloc(n+1,8);int64_t*tr=malloc(m*24);char*done=calloc(m,1);for(int64_t i=0;i<3*m;i++)st[I[i]+1]++;for(int32_t i=0;i<n;i++)st[i+1]+=st[i];int64_t*at=malloc(n*8);for(int32_t i=0;i<n;i++)at[i]=st[i];for(int64_t t=0;t<m;t++)for(int k=0;k<3;k++)tr[at[I[3*t+k]]++]=t;
  int64_t h=0,e=0;for(int64_t s=0;s<m;s++){if(done[s])continue;done[s]=1;out[e++]=s;while(h<e){int64_t t=out[h++];for(int k=0;k<3;k++){int32_t v=I[3*t+k];for(int64_t j=st[v];j<st[v+1];j++){int64_t u=tr[j];if(!done[u]){done[u]=1;out[e++]=u;}}}}}
  free(st);free(tr);free(done);free(at);}
