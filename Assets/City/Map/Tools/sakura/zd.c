#include <stdio.h>
#include <stdlib.h>
#include <math.h>
int main(int c,char**v){int W=atoi(v[1]),H=atoi(v[2]);float*z=malloc(W*H*4);float*im=malloc(W*H*12);for(int i=0;i<W*H;i++){z[i]=1e9;float y=(float)(i/W)/H/.55;if(y>1)y=1;im[i*3]=(226+18*y);im[i*3+1]=(176+52*y);im[i*3+2]=(122+100*y);}
float t[13];while(fread(t,4,13,stdin)==13){float x0=t[0],y0=t[1],z0=t[2],x1=t[3],y1=t[4],z1=t[5],x2=t[6],y2=t[7],z2=t[8];
if(z0<2||z1<2||z2<2)continue;float d=(x1-x0)*(y2-y0)-(x2-x0)*(y1-y0);if(fabsf(d)<1e-6)continue;int a=fmaxf(0,floorf(fminf(x0,fminf(x1,x2)))),b=fminf(W-1,ceilf(fmaxf(x0,fmaxf(x1,x2)))),e=fmaxf(0,floorf(fminf(y0,fminf(y1,y2)))),f=fminf(H-1,ceilf(fmaxf(y0,fmaxf(y1,y2))));
for(int y=e;y<=f;y++)for(int x=a;x<=b;x++){float u=((x1-x)*(y2-y)-(x2-x)*(y1-y))/d,w=((x2-x)*(y0-y)-(x0-x)*(y2-y))/d,q=1-u-w;if(u<0||w<0||q<0)continue;float dz=1/(u/z0+w/z1+q/z2);if(dz<z[y*W+x]){z[y*W+x]=dz;float g=(1-expf(-dz/1900))*(t[12]>0?.3:.75);float F[3]={236,226,220};for(int k=0;k<3;k++)im[(y*W+x)*3+k]=t[9+k]*(1-g)+F[k]*g;if(t[12]>0)im[(y*W+x)*3]+=1000;}}}
fwrite(im,4,W*H*3,stdout);}
