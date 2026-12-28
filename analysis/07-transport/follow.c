#if defined(_WIN32)
#define CLIMATE_EXPORT __declspec(dllexport)
#else
#define CLIMATE_EXPORT __attribute__((visibility("default")))
#endif
#include <math.h>
#define GRID (94*192)
#define DEG (111195.08)
static inline double wrap(double x){return x<-180?x+360:x>=180?x-360:x;}
static inline double blend(const float *f,int a,int b,double dx,double dy){
 return (1-dy)*(f[a]+dx*(f[b]-f[a]))+dy*(f[a+192]+dx*(f[b+192]-f[a+192]));
}
static inline void velocity(const float *u,const float *v,const float *lat,int t,double frac,double x,double y,double *east,double *north){
 double gx=(x<0?x+360:x)/1.875;
 int j=(int)gx,i=(int)((88.542-y)/1.9045);
 if(i<0)i=0;if(i>92)i=92;
 while(i>0 && lat[i]<y)i--;
 while(i<92 && lat[i+1]>y)i++;
 double dy=(lat[i]-y)/(lat[i]-lat[i+1]),dx=gx-j;
 int a=i*192+j,b=i*192+(j+1)%192;
 u+=t*GRID;v+=t*GRID;
 *east=((1-frac)*blend(u,a,b,dx,dy)+frac*blend(u-GRID,a,b,dx,dy))/(DEG*cos(y*0.0174532925199433));
 *north=((1-frac)*blend(v,a,b,dx,dy)+frac*blend(v-GRID,a,b,dx,dy))/DEG;
}
CLIMATE_EXPORT void trace(int nt,int ns,int sub,const float *u,const float *v,const float *lat,const double *pos,const unsigned char *mask,const int *mon,const float *sst,const float *ocean,const int *lookup,float *out,float *paths){
 double dt=21600./sub;
 for(int t=0;t<nt;t++)for(int s=0;s<ns;s++){
  double x=pos[2*s],y=pos[2*s+1],e,n,sum=0,all=0;
  int wet=0,land=0,first=-1,post=0,final=0,seen=0,m=0,invalid=0;
  for(int h=0;h<12*sub;h++){
   int k=t+12-h/sub;
   double f=(h%sub)/(double)sub;
   velocity(u,v,lat,k,f,x,y,&e,&n);
   double xx=wrap(x-e*dt*.5),yy=y-n*dt*.5;
   if(yy<=0||yy>=88.54){invalid=1;break;}
   int flag=mask[(int)(yy*40)*14400+(int)((xx+180)*40)];
   int month=mon[k-1];
   if(flag==1){land++;if(!seen)final++;}
   else{
    seen=1;
    int a=lookup[(int)(yy*4)*1440+(int)((xx+180)*4)];
    if(a>=0){all+=ocean[month*8100+a];m++;}
    if(flag==2){
     if(first<0){first=h;post=land;}
     wet++;sum+=sst[month*16500+(int)((yy-50)*10)*150+(int)((xx+5)*10)];
    }
   }
   velocity(u,v,lat,k,f+.5/sub,xx,yy,&e,&n);
   x=wrap(x-e*dt);y-=n*dt;
   if(h%sub==sub-1 && t%120==0){
    int q=((t/120*ns+s)*12+h/sub)*2;
    paths[q]=x;paths[q+1]=y;
   }
   if((h+1)%(4*sub)==0){
    int b=(h+1)/(4*sub)-1;
    float *p=out+((t*ns+s)*3+b)*9;
    p[0]=wet>0;p[1]=wet;p[2]=post;p[3]=final;p[4]=land;p[5]=sum;p[6]=first<0?0:first;p[7]=all;p[8]=m;
   }
  }
  if(invalid)for(int a=0;a<27;a++)out[(t*ns+s)*27+a]=NAN;
 }
}
