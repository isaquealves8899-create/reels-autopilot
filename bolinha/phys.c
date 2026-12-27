// fisica de bolinhas (PBD) + sprites. gcc -O3 -march=native -ffast-math -shared -fPIC phys.c -o phys.so -lm
#include <math.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#define MAXN 6000
typedef struct{float x,y,px,py,r;int c,cd,hit,alive;float sq;}Ball;
static Ball B[MAXN];static int N;static float CX,CY,CR;static int openw;static float G=1500,REST=.55;
static uint32_t rs=1;static float rnd(){rs^=rs<<13;rs^=rs>>17;rs^=rs<<5;return (rs&0xffffff)/16777216.f;}
void init(float cx,float cy,float cr,float g,float rest,int seed){N=0;CX=cx;CY=cy;CR=cr;G=g;REST=rest;openw=0;rs=seed*2654435761u+7;}
void setopen(int v){openw=v;}
int add(float x,float y,float vx,float vy,float r,int c){if(N>=MAXN)return -1;float d=1/240.f;Ball*b=&B[N];memset(b,0,sizeof*b);b->x=x;b->y=y;b->px=x-vx*d;b->py=y-vy*d;b->r=r;b->c=c;b->cd=30;b->alive=1;return N++;}
int count(){return N;}
void get(float*o){for(int i=0;i<N;i++){o[i*4]=B[i].x;o[i*4+1]=B[i].y;o[i*4+2]=B[i].r;o[i*4+3]=B[i].c;}}
// poligonos: lista de vertices convexos, cada um com velocidade por vertice; flag: 1 = divide, 2 = esmaga
#define GW 128
static int head[GW*GW],nxt[MAXN];
// np: numero de poligonos; nv[]: vertices; vv: x,y; vl: vx,vy; fl: flag. ev: eventos (tipo,x,y,forca). retorna n eventos
int step(int sub,int np,const int*nv,const float*vv,const float*vl,const int*fl,float vmin,int limit,int kids,float*ev,int mev){
  int ne=0;float d=1/240.f;
  for(int s=0;s<sub;s++){
    float ts=(float)(s+1)/sub-1; // poligonos dados na posicao final do quadro
    for(int i=0;i<N;i++){Ball*b=&B[i];float vx=b->x-b->px,vy=b->y-b->py;float v2=vx*vx+vy*vy;float m=9.f;if(v2>m*m){float k=m/sqrtf(v2);vx*=k;vy*=k;}b->px=b->x;b->py=b->y;b->x+=vx*.9998f;b->y+=vy*.9998f+G*d*d;b->sq=0;if(b->cd>0)b->cd--;b->hit=0;}
    for(int it=0;it<2;it++){
      float cs=28;memset(head,-1,sizeof head);
      for(int i=0;i<N;i++){int gx=(int)((B[i].x+400)/cs)&(GW-1),gy=(int)((B[i].y+900)/cs)&(GW-1);int h=gy*GW+gx;nxt[i]=head[h];head[h]=i;}
      for(int i=0;i<N;i++){Ball*a=&B[i];int gx=(int)((a->x+400)/cs),gy=(int)((a->y+900)/cs);
        for(int oy=-1;oy<=1;oy++)for(int ox=-1;ox<=1;ox++){int h=((gy+oy)&(GW-1))*GW+((gx+ox)&(GW-1));
          for(int j=head[h];j>=0;j=nxt[j]){if(j<=i)continue;Ball*b=&B[j];float dx=b->x-a->x,dy=b->y-a->y,R=a->r+b->r,q=dx*dx+dy*dy;if(q<R*R&&q>1e-6f){float l=sqrtf(q),p=(R-l)*.5f;dx/=l;dy/=l;
            // restituicao pequena entre bolas
            a->x-=dx*p;a->y-=dy*p;b->x+=dx*p;b->y+=dy*p;a->px-=dx*p*.75f;a->py-=dy*p*.75f;b->px+=dx*p*.75f;b->py+=dy*p*.75f;}}}}
      // poligonos
      const float*v=vv,*w=vl;
      for(int k=0;k<np;k++){int n=nv[k];
        for(int i=0;i<N;i++){Ball*b=&B[i];float best=-1e9;int be=-1;float bx=0,by=0,bt=0;int out=0;
          for(int e=0;e<n;e++){int f=(e+1)%n;float ax=v[2*e]+w[2*e]*ts/30,ay=v[2*e+1]+w[2*e+1]*ts/30,cx=v[2*f]+w[2*f]*ts/30,cy=v[2*f+1]+w[2*f+1]*ts/30;float ex=cx-ax,ey=cy-ay,l=sqrtf(ex*ex+ey*ey);float nx=ey/l,ny=-ex/l;float dd=(b->x-ax)*nx+(b->y-ay)*ny;if(dd>b->r){out=1;break;}if(dd>best){best=dd;be=e;bx=nx;by=ny;bt=((b->x-ax)*ex+(b->y-ay)*ey)/(l*l);}}
          if(out||be<0)continue;
          int f=(be+1)%n;float nx=bx,ny=by,pen=b->r-best;
          if(best>0&&(bt<0||bt>1)){int c=bt<0?be:f;float cx=v[2*c]+w[2*c]*ts/30,cy=v[2*c+1]+w[2*c+1]*ts/30;float dx=b->x-cx,dy=b->y-cy,l=sqrtf(dx*dx+dy*dy);if(l>=b->r)continue;nx=dx/(l+1e-6f);ny=dy/(l+1e-6f);pen=b->r-l;bt=bt<0?0:1;}
          if(bt<0)bt=0;if(bt>1)bt=1;
          float wx=(w[2*be]*(1-bt)+w[2*f]*bt)*d,wy=(w[2*be+1]*(1-bt)+w[2*f+1]*bt)*d;
          float vx=b->x-b->px-wx,vy=b->y-b->py-wy,vn=vx*nx+vy*ny;
          b->x+=nx*pen;b->y+=ny*pen;
          if(vn<0){float tx=vx-vn*nx,ty=vy-vn*ny;float nvx=tx*.995f-vn*REST*nx+wx,nvy=ty*.995f-vn*REST*ny+wy;b->px=b->x-nvx;b->py=b->y-nvy;}else{b->px+=nx*pen;b->py+=ny*pen;}
          b->sq+=pen;
          float imp=-vn/d;
          if((fl[k]&1)&&b->cd==0&&imp>vmin&&it==0)b->hit=1;
          if((fl[k]&2))b->hit|=4;
        }v+=2*n;w+=2*n;}
      // parede circular
      if(!openw)for(int i=0;i<N;i++){Ball*b=&B[i];float dx=b->x-CX,dy=b->y-CY,l=sqrtf(dx*dx+dy*dy),m=CR-b->r;if(l>m){float nx=-dx/l,ny=-dy/l,pen=l-m;float vx=b->x-b->px,vy=b->y-b->py,vn=vx*nx+vy*ny;b->x+=nx*pen;b->y+=ny*pen;if(vn<0){float nvx=vx-(1+REST)*vn*nx,nvy=vy-(1+REST)*vn*ny;b->px=b->x-nvx;b->py=b->y-nvy;}else{b->px+=nx*pen;b->py+=ny*pen;}b->sq+=pen;b->hit|=8;}}
    }
    int M=N;
    for(int i=0;i<M;i++){Ball*b=&B[i];int sp=0;
      if((b->hit&1)&&b->cd==0){sp=kids;}
      // esmagada: presa entre poligono e outra superficie
      
      if(sp&&N+sp<=limit){b->cd=(int)(60+rnd()*50);if(ne<mev){ev[ne*4]=sp==1?1:2;ev[ne*4+1]=b->x;ev[ne*4+2]=b->y;ev[ne*4+3]=b->c;ne++;}
        for(int k=0;k<sp;k++){float a=rnd()*6.2832f,q=b->r*1.1f;float x=b->x+cosf(a)*q,y=b->y+sinf(a)*q;float dx=x-CX,dy=y-CY,l=sqrtf(dx*dx+dy*dy);if(l>CR-b->r&&!openw){x=CX+dx/l*(CR-b->r-1);y=CY+dy/l*(CR-b->r-1);}float s=140+rnd()*260;int id=add(x,y,cosf(a)*s,sinf(a)*s-120,b->r,(int)(rnd()*97));if(id>=0)B[id].cd=(int)(70+rnd()*60);}}
      else if(sp)b->cd=60;
    }
  }return ne;}
void kick(float s){for(int i=0;i<N;i++){float a=rnd()*6.28f,q=s*rnd()/240;float dx=B[i].x-CX,dy=B[i].y-CY,l=sqrtf(dx*dx+dy*dy)+1;B[i].px-=dx/l*q+cosf(a)*q*.4f;B[i].py-=dy/l*q+sinf(a)*q*.4f+q*.6f;}}
// sprites: buf ARGB32 pre-multiplicado WxH; sp: nc sprites S x S em 4 deslocamentos subpixel (4x4)
void blit(uint32_t*buf,int W,int H,const uint32_t*sp,int S,int nc,float ox,float oy,float z){
  for(int i=0;i<N;i++){float x=(B[i].x-ox)*z+ox,y=(B[i].y-oy)*z+oy;x-=S*.5f;y-=S*.5f;int ix=(int)floorf(x),iy=(int)floorf(y);int sx=(int)((x-ix)*4)&3,sy=(int)((y-iy)*4)&3;const uint32_t*q=sp+((size_t)(B[i].c%nc)*16+sy*4+sx)*S*S;
    for(int r=0;r<S;r++){int yy=iy+r;if(yy<0||yy>=H)continue;uint32_t*d=buf+(size_t)yy*W;for(int c=0;c<S;c++){int xx=ix+c;if(xx<0||xx>=W)continue;uint32_t s=q[r*S+c],a=s>>24;if(!a)continue;if(a==255){d[xx]=s;continue;}uint32_t D=d[xx],ia=255-a;uint32_t rb=((D&0xff00ff)*ia+0x800080)>>8&0xff00ff,ag=((D>>8&0xff00ff)*ia+0x800080)&0xff00ff00;d[xx]=s+rb+ag;}}}}
