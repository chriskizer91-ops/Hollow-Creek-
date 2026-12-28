/* A net of triangles made even: every side about as long as the place asks for (short on tight roundings, growing away from them, long on flat faces), no slivers.
   So the direction of the skin, told at the corners, is told right everywhere in between, and what lies at an edge (wear, shade) stays at the edge.
   work() takes and gives plain arrays. Every run gives the same result. g++ -O3 -shared -fPIC */
#include <cmath>
#include <vector>
#include <algorithm>
#include <cstdint>
#include <cstring>
#include <array>
using namespace std;typedef double d;
struct v3{d x,y,z;};
static inline v3 operator+(v3 a,v3 b){return{a.x+b.x,a.y+b.y,a.z+b.z};}static inline v3 operator-(v3 a,v3 b){return{a.x-b.x,a.y-b.y,a.z-b.z};}static inline v3 operator*(v3 a,d k){return{a.x*k,a.y*k,a.z*k};}
static inline d dot(v3 a,v3 b){return a.x*b.x+a.y*b.y+a.z*b.z;}static inline v3 cross(v3 a,v3 b){return{a.y*b.z-a.z*b.y,a.z*b.x-a.x*b.z,a.x*b.y-a.y*b.x};}
static inline d len(v3 a){return sqrt(dot(a,a));}static inline v3 un(v3 a){d l=len(a);return l>1e-300?a*(1/l):v3{0,0,0};}
struct Net{
  vector<v3>P,N;vector<d>L;vector<char>dead,rim;vector<array<int,3>>T;vector<char>gone;vector<vector<int>>at;
  v3 tn(int t){return cross(P[T[t][1]]-P[T[t][0]],P[T[t][2]]-P[T[t][0]]);}
  d want(int a,int b){return min(L[a],L[b])*.5+.25*(L[a]+L[b]);}
  d rel(int a,int b){return len(P[a]-P[b])/want(a,b);}
  void links(){at.assign(P.size(),{});for(size_t t=0;t<T.size();t++)if(!gone[t])for(int k=0;k<3;k++)at[T[t][k]].push_back((int)t);}
  void around(int v,vector<int>&o){o.clear();for(int t:at[v])for(int k=0;k<3;k++){int w=T[t][k];if(w!=v)o.push_back(w);}sort(o.begin(),o.end());o.erase(unique(o.begin(),o.end()),o.end());}
  int faces(int a,int b,int*f){int n=0;for(int t:at[a]){auto&q=T[t];if(q[0]==b||q[1]==b||q[2]==b){if(n<2)f[n]=t;n++;}}return n;}
  int other(int t,int a,int b){for(int k=0;k<3;k++)if(T[t][k]!=a&&T[t][k]!=b)return T[t][k];return -1;}
  void drop(int v,int t){auto&q=at[v];for(size_t i=0;i<q.size();i++)if(q[i]==t){q[i]=q.back();q.pop_back();return;}}
  void edges(vector<pair<int,int>>&E){E.clear();for(size_t t=0;t<T.size();t++)if(!gone[t])for(int k=0;k<3;k++){int a=T[t][k],b=T[t][(k+1)%3];if(a>b)swap(a,b);E.push_back({a,b});}sort(E.begin(),E.end());E.erase(unique(E.begin(),E.end()),E.end());}
  void rims(){rim.assign(P.size(),0);vector<pair<int,int>>E;E.reserve(T.size()*3);for(size_t t=0;t<T.size();t++)if(!gone[t])for(int k=0;k<3;k++){int a=T[t][k],b=T[t][(k+1)%3];if(a>b)swap(a,b);E.push_back({a,b});}sort(E.begin(),E.end());for(size_t i=0;i<E.size();){size_t j=i;while(j<E.size()&&E[j]==E[i])j++;if(j-i!=2){rim[E[i].first]=1;rim[E[i].second]=1;}i=j;}}
  int split(d most){vector<pair<int,int>>E;edges(E);vector<pair<d,int>>Q;for(size_t i=0;i<E.size();i++){d r=rel(E[i].first,E[i].second);if(r>most)Q.push_back({-r,(int)i});}sort(Q.begin(),Q.end());int n=0;
    for(auto&q:Q){int a=E[q.second].first,b=E[q.second].second,f[2];int k=faces(a,b,f);if(k<1||k>2)continue;if(rel(a,b)<=most)continue;
      v3 e=P[b]-P[a],m=(P[a]+P[b])*.5;d l=len(e);m=m+(N[a]*dot(N[a],e)-N[b]*dot(N[b],e))*(k==2?.125:0.);if(len(m-(P[a]+P[b])*.5)>l*.35)m=(P[a]+P[b])*.5;
      int c=(int)P.size();P.push_back(m);v3 nn=un(N[a]+N[b]);N.push_back(nn);L.push_back(.5*(L[a]+L[b]));dead.push_back(0);rim.push_back(k==1);at.push_back({});
      for(int i=0;i<k;i++){int t=f[i];array<int,3>o=T[t],x=o,y=o;for(int j=0;j<3;j++){if(o[j]==b)x[j]=c;if(o[j]==a)y[j]=c;}int u=(int)T.size();T[t]=x;T.push_back(y);gone.push_back(0);drop(b,t);at[b].push_back(u);at[c].push_back(t);at[c].push_back(u);int w=other(t,a,c);at[w].push_back(u);}
      n++;}
    return n;}
  /* a goes to where b is */
  bool may(int a,int b,int k,d most,d turn){static vector<int>A,B;around(a,A);around(b,B);int both=0;for(size_t i=0,j=0;i<A.size()&&j<B.size();){if(A[i]<B[j])i++;else if(A[i]>B[j])j++;else{both++;i++;j++;}}if(both!=k)return false;
    if(rim[a]){if(!rim[b]||k!=1)return false;/* along the rim, only where it is straight */for(int w:A)if(w!=b&&rim[w]){int f[2];if(faces(a,w,f)==1&&dot(un(P[a]-P[w]),un(P[b]-P[a]))<.995)return false;}}
    for(int w:A)if(w!=b&&len(P[w]-P[b])>most*want(w,b))return false;
    for(int t:at[a]){auto q=T[t];bool has=false;for(int i=0;i<3;i++)has|=q[i]==b;if(has)continue;v3 n0=tn(t);v3 p[3];v3 m={0,0,0};for(int i=0;i<3;i++){int w=q[i]==a?b:q[i];p[i]=P[w];m=m+N[w];}v3 n1=cross(p[1]-p[0],p[2]-p[0]);d a1=len(n1),a0=len(n0);
      d e=max({dot(p[1]-p[0],p[1]-p[0]),dot(p[2]-p[1],p[2]-p[1]),dot(p[0]-p[2],p[0]-p[2])});if(a1<.12*e)return false;if(a0>0&&dot(n0,n1)<turn*a0*a1)return false;if(dot(un(m),n1)<.55*a1)return false;}
    return true;}
  void fold(int a,int b){for(int t:vector<int>(at[a])){auto&q=T[t];bool has=false;for(int i=0;i<3;i++)has|=q[i]==b;if(has){gone[t]=1;for(int i=0;i<3;i++)if(q[i]!=a)drop(q[i],t);}else{for(int i=0;i<3;i++)if(q[i]==a)q[i]=b;at[b].push_back(t);}}at[a].clear();dead[a]=1;L[b]=min(L[b],1.0*max(L[a],L[b]));}
  int collapse(d least,d most,d turn){vector<pair<int,int>>E;edges(E);vector<pair<d,int>>Q;for(size_t i=0;i<E.size();i++){d r=rel(E[i].first,E[i].second);if(r<least)Q.push_back({r,(int)i});}sort(Q.begin(),Q.end());int n=0;vector<char>hit(P.size(),0);
    for(auto&q:Q){int a=E[q.second].first,b=E[q.second].second;if(dead[a]||dead[b]||hit[a]||hit[b])continue;int f[2];int k=faces(a,b,f);if(k<1||k>2)continue;if(rel(a,b)>=least)continue;
      /* the one that knows the finer size stays, if it can */
      if((rim[a]&&!rim[b])||(rim[a]==rim[b]&&L[a]<L[b]))swap(a,b);
      if(!may(a,b,k,most,turn)){swap(a,b);if(!may(a,b,k,most,turn))continue;}
      vector<int>R;around(a,R);fold(a,b);hit[b]=1;for(int w:R)if(rel(w,b)<least*.8)hit[w]=0;n++;}
    return n;}
  int flip(){vector<pair<int,int>>E;edges(E);int n=0;
    for(auto&e:E){int a=e.first,b=e.second,f[2];if(faces(a,b,f)!=2)continue;int c=other(f[0],a,b),g=other(f[1],a,b);if(c<0||g<0||c==g)continue;{int z[2];if(faces(c,g,z)>0)continue;}
      if(at[a].size()<4&&!rim[a])continue;if(at[b].size()<4&&!rim[b])continue;
      auto ang=[&](v3 o,v3 p,v3 q){v3 x=p-o,y=q-o;return atan2(len(cross(x,y)),dot(x,y));};d s=ang(P[c],P[a],P[b])+ang(P[g],P[a],P[b]);if(s<3.1415926536+.02)continue;
      /* f0 holds a->b or b->a */
      auto&t0=T[f[0]];bool ab=false;for(int k=0;k<3;k++)if(t0[k]==a&&t0[(k+1)%3]==b)ab=true;int x=ab?a:b,y=ab?b:a;/* f0: x y c, f1: y x g -> (c x g), (g y c) */
      v3 n0=un(tn(f[0])),n1=un(tn(f[1])),m0=cross(P[x]-P[c],P[g]-P[c]),m1=cross(P[y]-P[g],P[c]-P[g]);d A0=len(m0),A1=len(m1);if(A0<1e-300||A1<1e-300)continue;m0=m0*(1/A0);m1=m1*(1/A1);
      v3 q0=un(N[c]+N[x]+N[g]),q1=un(N[g]+N[y]+N[c]);d was=min(dot(n0,un(N[x]+N[y]+N[c])),dot(n1,un(N[y]+N[x]+N[g]))),is=min(dot(m0,q0),dot(m1,q1));if(is<min(was-.03,.985)&&is<was-1e-3)continue;if(dot(m0,m1)<min(.90,dot(n0,n1)))continue;
      if(is<.5)continue;
      T[f[0]]={c,x,g};T[f[1]]={g,y,c};drop(y,f[0]);drop(x,f[1]);at[g].push_back(f[0]);at[c].push_back(f[1]);n++;}
    return n;}
  void relax(d k){vector<v3>Q(P);for(size_t v=0;v<P.size();v++){if(dead[v]||rim[v]||at[v].empty())continue;v3 s={0,0,0};d w=0;for(int t:at[v]){auto&q=T[t];d l=(L[q[0]]+L[q[1]]+L[q[2]])/3;d a=len(tn(t))/(l*l);a=min(a,4.0);s=s+(P[q[0]]+P[q[1]]+P[q[2]])*(a/3);w+=a;}if(w<=0)continue;v3 g=s*(1/w)-P[v];g=g-N[v]*dot(N[v],g);d l=len(g),mx=.45*L[v];if(l>mx)g=g*(mx/l);Q[v]=P[v]+g*k;}
    /* what would turn a triangle over stays where it was */
    for(size_t v=0;v<P.size();v++){if(dead[v]||rim[v]||at[v].empty())continue;v3 o=P[v];bool ok=true;P[v]=Q[v];for(int t:at[v]){v3 n=tn(t);auto&q=T[t];if(dot(n,un(N[q[0]]+N[q[1]]+N[q[2]]))<.4*len(n)){ok=false;break;}}if(!ok)P[v]=o;}}
  void grade(d g){/* the size asked for grows no faster than g for every metre */
    vector<int>q;q.reserve(P.size());vector<char>in(P.size(),1);vector<pair<d,int>>s;for(size_t v=0;v<P.size();v++)if(!dead[v])s.push_back({L[v],(int)v});sort(s.begin(),s.end());for(auto&x:s)q.push_back(x.second);
    vector<int>A;for(size_t i=0;i<q.size();i++){int v=q[i];in[v]=0;for(int t:at[v])for(int k=0;k<3;k++){int w=T[t][k];if(w==v)continue;d m=L[v]+g*len(P[w]-P[v]);if(m<L[w]-1e-9){L[w]=m;if(!in[w]){in[w]=1;q.push_back(w);}}}if(q.size()>200*P.size())break;}}
  void size(d eps,d lo,d hi,d g,const d*cap){for(size_t v=0;v<P.size();v++){if(dead[v])continue;d k=0;for(int t:at[v])for(int j=0;j<3;j++){int w=T[t][j];if(w==(int)v)continue;v3 e=P[w]-P[v];d l=len(e);if(l<1e-9)continue;d c=len(N[w]-N[v])/max(l,lo*.7);if(c>k)k=c;}d s=k>1e-9?sqrt(6*eps/k):1e9;d m=cap?cap[v]:1;L[v]=min(max(s*m,lo*m),hi);}grade(g);}
};
#include <array>
/* what: how many rounds of splitting, folding, flipping; relaxing at the end. n, m: how many corners and triangles there are, and there will be; the arrays have room for nmax and mmax. returns 0, or 1 if there is no room */
extern "C" int work(d*V,d*Nn,int*n,int*I,int*m,long nmax,long mmax,d eps,d lo,d hi,d g,const d*cap,int rounds,d least,d most,d relaxed){
  Net S;S.P.resize(*n);S.N.resize(*n);S.L.assign(*n,hi);S.dead.assign(*n,0);for(int i=0;i<*n;i++){S.P[i]={V[3*i],V[3*i+1],V[3*i+2]};S.N[i]={Nn[3*i],Nn[3*i+1],Nn[3*i+2]};}
  S.T.resize(*m);S.gone.assign(*m,0);for(int i=0;i<*m;i++)S.T[i]={I[3*i],I[3*i+1],I[3*i+2]};S.links();S.rims();S.size(eps,lo,hi,g,cap);
  for(int r=0;r<rounds;r++){int a=0,b=0,c=0;if(most<50)a=S.split(most);b=S.collapse(least,max(1.33,min(most,1.6)),.5);c=S.flip();if(!(a+b+c*0))break;}
  if(relaxed>0){for(int i=0;i<3;i++){S.relax(relaxed);S.flip();}}
  vector<int>id(S.P.size(),-1);int k=0;for(size_t t=0;t<S.T.size();t++)if(!S.gone[t])for(int j=0;j<3;j++){int v=S.T[t][j];if(id[v]<0)id[v]=0;}for(size_t v=0;v<S.P.size();v++)if(id[v]==0)id[v]=k++;if(k>nmax)return 1;
  for(size_t v=0;v<S.P.size();v++)if(id[v]>=0){d*p=V+3*id[v],*q=Nn+3*id[v];p[0]=S.P[v].x;p[1]=S.P[v].y;p[2]=S.P[v].z;q[0]=S.N[v].x;q[1]=S.N[v].y;q[2]=S.N[v].z;}
  int u=0;for(size_t t=0;t<S.T.size();t++)if(!S.gone[t]){if(u>=mmax)return 1;for(int j=0;j<3;j++)I[3*u+j]=id[S.T[t][j]];u++;}*n=k;*m=u;return 0;}
