// Orthographic rasterization of the actual 3-D KMC state.
// A fixed camera observes +x,+y,+z faces. The only geometric operation
// on the sample is a removable front octant or a phase visibility mask.
#include <cmath>
#include <algorithm>
#include <array>
#include <vector>
using namespace std;
struct V {double x,y,z; V operator+(V b)const{return {x+b.x,y+b.y,z+b.z};}
 V operator*(double s)const{return {x*s,y*s,z*s};}
};

struct P{double x,y;P operator+(P b)const{return {x+b.x,y+b.y};} P operator*(double k)const{return {x*k,y*k};}};
extern "C" void paint(unsigned char* pix,const float* bc,int w,int h,int mode,double az,double el,double unit,int N,const unsigned char* rgb){
 const int S=N*N*N;
 V colors[3];
 for(int i=0;i<3;i++) colors[i]={double(rgb[3*i]),double(rgb[3*i+1]),double(rgb[3*i+2])};
 const double a=az*M_PI/180.0,e=el*M_PI/180.0;
 P axes[3]={{-sin(a)*unit,cos(a)*sin(e)*unit},{cos(a)*unit,sin(a)*sin(e)*unit},{0.,-cos(e)*unit}};
 P center={w/2.,h/2.};
 vector<unsigned char> occ(S);
 auto idx=[N](int x,int y,int z){return (x*N+y)*N+z;};
 auto valid=[N](int x,int y,int z){return x>=0 && x<N && y>=0 && y<N && z>=0 && z<N;};
 auto filled=[&](int *q){return valid(q[0],q[1],q[2])&&occ[idx(q[0],q[1],q[2])];};
 for(int x=0;x<N;x++)for(int y=0;y<N;y++)for(int z=0;z<N;z++){
   int j=idx(x,y,z);
   occ[j]=mode==0? !(x>=N/2 && y>=N/2 && z>=N/2) : mode==3?true:bc[j*2+mode-1]>=.5f;
 }
 // Isometric back-to-front order guarantees hidden surfaces are masked.
 const int last=N-1;
 for(int d=0;d<=3*last;d++)for(int x=max(d-2*last,0);x<=min(d,last);x++)for(int y=max(d-x-last,0);y<=min(last,d-x);y++){
  int z=d-x-y; int j=idx(x,y,z); if(!occ[j])continue;
  double B=bc[2*j],C=bc[2*j+1],A=max(0.,1.-B-C);
  V base=(mode==1||mode==2)?colors[mode]:colors[0]*A+colors[1]*B+colors[2]*C;
  int v[3]={x,y,z};
  P corner=center+axes[0]*(x-N/2)+axes[1]*(y-N/2)+axes[2]*(z-N/2);
  for(int k=0;k<3;k++){
    int nk[3]={x,y,z};nk[k]++;
    if(filled(nk))continue;
    int i1=(k+1)%3,i2=(k+2)%3;
    P p=corner+axes[k],u=axes[i1],v2=axes[i2];
    double det=u.x*v2.y-u.y*v2.x;
    double dux=v2.y/det,duy=-v2.x/det,dvx=-u.y/det,dvy=u.x/det;
    int x0=max(0,(int)floor(p.x+min(0.,u.x)+min(0.,v2.x))),x1=min(w-1,(int)ceil(p.x+max(0.,u.x)+max(0.,v2.x)));
    int y0=max(0,(int)floor(p.y+min(0.,u.y)+min(0.,v2.y))),y1=min(h-1,(int)ceil(p.y+max(0.,u.y)+max(0.,v2.y)));
    double light[2][2];
    for(int b1=0;b1<2;b1++)for(int b2=0;b2<2;b2++){
      int q[3]={nk[0],nk[1],nk[2]};
      q[i1]+=2*b1-1;int f1=filled(q);
      q[i2]+=2*b2-1;int f3=filled(q);
      q[i1]-=2*b1-1;int f2=filled(q);
      double ao=1.-.117*(f1+f2)-.068*f3;
      if(mode==0 && nk[k]==N/2){
        double d1=v[i1]+b1-N/2, d2=v[i2]+b2-N/2;
        const double r=3.4*N/32.;
        ao*=.99-.145*exp(-d1/r)-.145*exp(-d2/r);
      }
      light[b1][b2]=ao;
    }
    double lit=(k==0?.927:k==1?.791:1.047);
    double whiten=k==2?.094:k==0?.012:0.;
    V col=base*(lit*(1.-whiten))+V{255,255,255}*whiten;
    for(int iy=y0;iy<=y1;iy++)for(int ix=x0;ix<=x1;ix++){
      double dx=(ix+.5-p.x),dy=(iy+.5-p.y),a1=dx*dux+dy*duy,a2=dx*dvx+dy*dvy;
      if(a1<-.00003 || a2<-.00003 || a1>1.00003 || a2>1.00003)continue;
      double shade=((1-a1)*light[0][0]+a1*light[1][0])*(1-a2)+((1-a1)*light[0][1]+a1*light[1][1])*a2;
      double bdist=min(min(a1,a2),min(1-a1,1-a2));
      shade*=1.-(mode==0?.113:.101)*max(0.,1.-bdist*16.);
      unsigned char* out=pix+(iy*w+ix)*4;
      out[0]=clamp(int(col.x*shade+.5),0,255);out[1]=clamp(int(col.y*shade+.5),0,255);out[2]=clamp(int(col.z*shade+.5),0,255);out[3]=255;
    }
  }
 }
}
