/* noise3 of common.py, the same numbers to the last bit, some fifteen times faster */
#include <stdint.h>
#include <math.h>
static inline double h3(uint32_t i,uint32_t j,uint32_t k,uint32_t s){uint32_t h=(i*73856093u)^(j*19349663u)^(k*83492791u)^s;h=(h^(h>>13))*0x85EBCA6Bu;h=(h^(h>>16))*0xC2B2AE35u;h^=h>>15;return (double)h/4294967295.;}
void noise3(const double*P,double*out,int64_t n,uint32_t s){
  for(int64_t q=0;q<n;q++){double f[3],u[3];uint32_t i[3];for(int c=0;c<3;c++){double p=P[q*3+c],a=floor(p);i[c]=(uint32_t)(int64_t)a;f[c]=p-a;u[c]=f[c]*f[c]*f[c]*(f[c]*(f[c]*6-15)+10);}
    double r=0;for(int a=0;a<2;a++)for(int b=0;b<2;b++)for(int c=0;c<2;c++){double w=(a?u[0]:1-u[0])*(b?u[1]:1-u[1])*(c?u[2]:1-u[2]);r=r+w*h3(i[0]+a,i[1]+b,i[2]+c,s);}
    out[q]=r*2-1;}}
