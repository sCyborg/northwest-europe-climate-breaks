#if defined(_WIN32)
#define CLIMATE_EXPORT __declspec(dllexport)
#else
#define CLIMATE_EXPORT __attribute__((visibility("default")))
#endif
#include <math.h>
#include <stdlib.h>
#define G 10512
#define R 6371000.
#define RAD .017453292519943295
#define NLEV 12
static const double lev[12]={1000,925,850,700,600,500,400,300,250,200,150,100};
typedef struct {double x,y,p,cap,top,low;} State;
typedef struct {int a,b; double dx,dy;} Cell;
typedef struct {double u,v,w,t;} Met;
static inline Cell cell(double x,double y){
 double i=(x<0?x+360:x)*.4,j=(90-y)*.4;
 if(i>=144)i-=144;
 int a=(int)i,b=(int)j;
 if(b>71)b=71;if(b<0)b=0;
 Cell c={144*b+a,144*b+(a+1)%144,i-a,j-b};return c;
}
static inline double mix(double a,double b,double f){return a+(b-a)*f;}
static inline double surf(const float *s,Cell c){
 return mix(mix(s[c.a],s[c.b],c.dx),mix(s[c.a+144],s[c.b+144],c.dx),c.dy);
}
static inline double limit(double p,double s){
 double high=s-5;if(high>1000)high=1000;
 return p>high?high:(p<100?100:p);
}
static inline Met sample(const float* f,Cell c,double p,double ft){
 int k=0;
 while(k<10 && p<lev[k+1])k++;
 double dz=(lev[k]-p)/(lev[k]-lev[k+1]);
 double sum[4]={0};
 for(int t=0;t<2;t++){
  double w=t?ft:1-ft;
  if(w==0)continue;
  for(int row=0;row<2;row++)for(int col=0;col<2;col++){
   double wt=w*(row?c.dy:1-c.dy)*(col?c.dx:1-c.dx);
   int pos=(col?c.b:c.a)+144*row-t*G;
   const float *g=f+pos*48+k*4;
   for(int a=0;a<4;a++)sum[a]+=wt*(g[a]+dz*(g[a+4]-g[a]));
  }
 }
 Met m={sum[0],sum[1],sum[2],sum[3]};return m;
}
static inline double wrap(double x){return x>=180?x-360:x< -180?x+360:x;}
static inline State move(State s,State at,Met v,double sec){
 // Project the mid-point tangent velocity onto the initial point in Cartesian coordinates.
 double phi=s.y*RAD,lonDelta=(at.x-s.x)*RAD,lat=at.y*RAD;
 double cl=cos(phi),sl=sin(phi),sa=sin(lat),ca=cos(lat);
 double sd=sin(lonDelta),cd=cos(lonDelta),h=sec/R;
 double x=cl+h*(v.u*sd+v.v*sa*cd),y=h*(-v.u*cd+v.v*sa*sd),z=sl-h*v.v*ca;
 s.x=wrap(s.x+atan2(y,x)/RAD);s.y=atan2(z,sqrt(x*x+y*y))/RAD;
 s.p-=v.w*sec*.01;return s;
}
CLIMATE_EXPORT void run(int nt,int ns,int ticks,int sub,float* f,float* sp,double* stations,float* dest){
 // f and sp contain 30 days of prior history, then nt days. Starts 12 UTC for 6-hour data.
 int L=nt*ns;
 State *state=(State*)calloc(L,sizeof(State));
 for(int i=0;i<nt;i++)for(int j=0;j<ns;j++){
  int k=i*ns+j,idx=(i+30)*ticks+(ticks==4?2:0);
  State s={stations[3*j],stations[3*j+1],0,0,0,0};
  Cell c=cell(s.x,s.y);double ps=surf(sp+idx*G,c);
  s.p=limit(ps*stations[3*j+2],ps);
  Met m=sample(f+idx*G*48,c,s.p,0);
  state[k]=s;dest[30*k]=s.p;dest[30*k+1]=m.t;
 }
 int per=ticks*sub; double dt=86400./per;
 for(int time=(nt-1)*per;time> -30*per;time--){
  int frame=(time+30*per+sub-1)/sub,idx=frame+(ticks==4?2:0);
  double alpha=frame-(time+30*per)/(double)sub;
  const float* field=f+idx*G*48;const float* ps=sp+idx*G;
  int i0=time>0?(time+per-1)/per:0;
  int i1=(time+30*per-1)/per;if(i1>=nt)i1=nt-1;
  for(int i=i0;i<=i1;i++){
   int steps=i*per-time+1;
   int slot=steps==5*per?0:steps==7*per?1:steps==14*per?2:steps==30*per?3:-1;
   for(int j=0;j<ns;j++){
    int k=i*ns+j;State s=state[k];Cell c=cell(s.x,s.y);
    Met v=sample(field,c,s.p,alpha);
    State a=move(s,s,v,.5*dt);Cell ac=cell(a.x,a.y);
    double b=alpha+.5/sub;
    a.p=limit(a.p,mix(surf(ps,ac),surf(ps-G,ac),b));
    Met va=sample(field,ac,a.p,b);
    State r=move(s,a,va,dt);Cell rc=cell(r.x,r.y);
    double end=alpha+1./sub;
    double ground=mix(surf(ps,rc),surf(ps-G,rc),end);
    double unclipped=r.p;r.p=limit(r.p,ground);
    if(unclipped>r.p)r.cap+=1;
    if(unclipped<100)r.top+=1;
    if(ground-r.p<100)r.low+=1;
    state[k]=r;
    if(slot>=0){
     Met m=sample(field,rc,r.p,end);
     float *o=dest+30*k+2+slot*7;
     o[0]=r.x;o[1]=r.y;o[2]=r.p;o[3]=m.t;o[4]=r.cap/steps;o[5]=r.top/steps;o[6]=r.low/steps;
    }
   }
  }
 }
 free(state);
}
