#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#include <float.h>
// in: W H n then faces: 4 pts (x y z) screen, rgb a
int main(){int W,H,n;scanf("%d %d %d",&W,&H,&n);float*z=malloc(4*W*H),*c=calloc(3*W*H,4);for(int i=0;i<W*H;i++)z[i]=FLT_MAX;
for(int i=0;i<W*H;i++){float t=(float)(i/W)/H;c[3*i]=.10+.16*t;c[3*i+1]=.12+.14*t;c[3*i+2]=.22+.13*t;}
for(int f=0;f<n;f++){float p[4][3],k[4];for(int i=0;i<4;i++)scanf("%f %f %f",p[i],p[i]+1,p[i]+2);scanf("%f %f %f %f",k,k+1,k+2,k+3);
for(int t=0;t<2;t++){float*A=p[0],*B=p[1+t],*C=p[2+t];float d=(B[0]-A[0])*(C[1]-A[1])-(C[0]-A[0])*(B[1]-A[1]);if(fabsf(d)<1e-6)continue;
int x0=fmaxf(0,floorf(fminf(A[0],fminf(B[0],C[0])))),x1=fminf(W-1,ceilf(fmaxf(A[0],fmaxf(B[0],C[0])))),y0=fmaxf(0,floorf(fminf(A[1],fminf(B[1],C[1])))),y1=fminf(H-1,ceilf(fmaxf(A[1],fmaxf(B[1],C[1]))));
for(int y=y0;y<=y1;y++)for(int x=x0;x<=x1;x++){float u=((x-A[0])*(C[1]-A[1])-(C[0]-A[0])*(y-A[1]))/d,v=((B[0]-A[0])*(y-A[1])-(x-A[0])*(B[1]-A[1]))/d;if(u<0||v<0||u+v>1)continue;
float iz=1/A[2]+u*(1/B[2]-1/A[2])+v*(1/C[2]-1/A[2]),w=1/iz;int q=y*W+x;if(w<z[q]){if(k[3]>.99)z[q]=w;for(int j=0;j<3;j++)c[3*q+j]+=(k[j]-c[3*q+j])*k[3];}}}}
fwrite(c,4,3*W*H,stdout);}
