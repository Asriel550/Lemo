// Lemo Render 0.6. Single-scatter integration in world space against the primary hit.
// Colour inputs are display-referred. All light addition and interpolation is linear.
#include <algorithm>
#include <cmath>
#include <fstream>
#include <iostream>
#include <sstream>
#include <vector>
#include <cstdint>
#include <omp.h>
#include <cstring>
#include <charconv>
using namespace std;
struct V{
 float x=0,y=0,z=0;
 V operator+(V b)const{return {x+b.x,y+b.y,z+b.z};}
 V operator-(V b)const{return {x-b.x,y-b.y,z-b.z};}
 V operator*(V b)const{return {x*b.x,y*b.y,z*b.z};}
 V operator*(float a)const{return {x*a,y*a,z*a};}
 V operator/(float a)const{return (*this)*(1/a);}
 V& operator+=(V b){return *this=*this+b;}
};
istream& operator>>(istream& in,V &v){return in>>v.x>>v.y>>v.z;}
float dot(V a,V b){return a.x*b.x+a.y*b.y+a.z*b.z;}
float norm(V a){return sqrtf(dot(a,a));}
V unit(V a){return a/max(norm(a),1.e-9f);}
V cross(V a,V b){return {a.y*b.z-a.z*b.y,a.z*b.x-a.x*b.z,a.x*b.y-a.y*b.x};}
float sat(float x){return min(1.f,max(0.f,x));}
float mix(float a,float b,float t){return a+t*(b-a);}
V mix(V a,V b,float t){return a+(b-a)*t;}
float sm(float x){x=sat(x);return x*x*(3-2*x);}
float smooth(float a,float b,float x){return sm((x-a)/(b-a));}
float sq(float a){return a*a;}
V rgb(float a){return {a,a,a};}
uint32_t hash32(uint32_t a){a^=a>>16;a*=0x7feb352du;a^=a>>15;a*=0x846ca68bu;return a^(a>>16);}
float ran(uint32_t a){return float(hash32(a)>>8)*(1.f/16777216.f);}
float table[64*64*64];
float field(int x,int y,int z){return table[(x&63)+64*(y&63)+4096*(z&63)];}
float noise(V p){
 int i=floorf(p.x),j=floorf(p.y),k=floorf(p.z);
 float u=sm(p.x-i),v=sm(p.y-j),w=sm(p.z-k);
 auto f=[&](int k){return mix(mix(field(i,j,k),field(i+1,j,k),u),mix(field(i,j+1,k),field(i+1,j+1,k),u),v);};
 return mix(f(k),f(k+1),w);
}
float fbm(V p){return noise(p)*.54f+noise(p*2.12f)*.25f+noise(p*4.49f)*.135f+noise(p*9.05f)*.075f;}
struct Tri {V a,b,c;};
vector<Tri> triangles;
// The cached prefix ends at an object boundary. Keep vertex indices global
// to allow faces in the suffix to refer to the static mesh.
vector<V> verts(1);
string saved;
size_t fixedV=1,fixedT=0;
bool same=false;
void readobj(string path,int n){
 ifstream obj(path,ios::binary|ios::ate);if(!obj)throw runtime_error("missing world mesh");
 string data(size_t(obj.tellg()),' ');obj.seekg(0);obj.read(data.data(),data.size());
 size_t cut=0;
 if(n>0){
  for(int j=0;j<=n;j++){
   cut=data.find("\no ",cut);
   if(cut==string::npos){cut=data.size();break;}
   ++cut;
  }
 }
 same=cut>0&&saved.size()==cut&&!memcmp(data.data(),saved.data(),cut);
 if(!same){
  saved=data.substr(0,cut);fixedV=1;fixedT=0;
 }
 verts.resize(fixedV);triangles.resize(fixedT);
 size_t i=same?cut:0;
 while(i<data.size()){
  size_t last=data.find('\n',i);if(last==string::npos)last=data.size();
  if(last-i>=3&&data[i+1]==' '){
   const char* p=data.c_str()+i+2;
   if(data[i]=='v'){
    V v;if(sscanf(p,"%f %f %f",&v.x,&v.y,&v.z)!=3)throw runtime_error("vertex");
    verts.push_back(v);
   }
   if(data[i]=='f'){
    int a=0,b=0,c=0;
    const char* e=data.c_str()+last;
    while(p<e){
     while(p<e&&*p==' ')p++;
     if(p==e)break;
     auto r=from_chars(p,e,c);if(r.ec!=errc()||c<1)throw runtime_error("face");
     if(b)triangles.push_back({verts.at(a),verts.at(b),verts.at(c)});
     if(!a)a=c;else b=c;
     p=r.ptr;
    }
   }
  }
  i=last+1;
  if(!same&&cut>0&&i==cut){fixedV=verts.size();fixedT=triangles.size();}
 }
}
constexpr int N=192;
struct Light{
 V pos,dir,right,up,hue;
 float inner,outer,scale,power,falloff,radius2;
 bool beam;
 vector<float> depth;
 V local(V p)const{V d=p-pos;return {dot(d,right),dot(d,up),dot(d,dir)};}
 V project(V v)const{return {N*.5f+scale*v.x/v.z,N*.5f+scale*v.y/v.z,1/v.z};}
 void draw(V a,V b,V c){
  a=project(a);b=project(b);c=project(c);
  int x0=max(0,int(ceilf(min({a.x,b.x,c.x})))),x1=min(N-1,int(floorf(max({a.x,b.x,c.x}))));
  int y0=max(0,int(ceilf(min({a.y,b.y,c.y})))),y1=min(N-1,int(floorf(max({a.y,b.y,c.y}))));
  if(x0>x1||y0>y1)return;
  V e=b-a,f=c-a;float d=e.x*f.y-e.y*f.x;if(abs(d)<1e-7f)return;
  for(int y=y0;y<=y1;y++)for(int x=x0;x<=x1;x++){
   float u=((x-a.x)*f.y-(y-a.y)*f.x)/d,v=(e.x*(y-a.y)-e.y*(x-a.x))/d;
   if(u>=-1e-5f&&v>=-1e-5f&&u+v<=1.00001f)depth[y*N+x]=max(depth[y*N+x],a.z+u*e.z+v*f.z);
  }
 }
 void shadow(){
  depth.assign(N*N,0);
  right=unit(cross(dir,abs(dir.z)>.96f?V{0,1,0}:V{0,0,1}));
  up=cross(right,dir);scale=(N*.5f-2)*outer/sqrtf(1-outer*outer);
  for(auto &tri:triangles){
   V p[]={local(tri.a),local(tri.b),local(tri.c)},q[6];int count=0;
   constexpr float near=.014f;
   for(int i=0;i<3;i++){
    V a=p[i],b=p[(i+1)%3];
    if(a.z>=near)q[count++]=a;
    if((a.z>=near)!=(b.z>=near))q[count++]=mix(a,b,(near-a.z)/(b.z-a.z));
   }
   for(int j=2;j<count;j++)draw(q[0],q[j-1],q[j]);
  }
 }
 float visibility(V d,float z)const{
  float u=N*.5f+scale*dot(d,right)/z,v=N*.5f+scale*dot(d,up)/z;
  int x=int(u),y=int(v);
  if(x<0||y<0||x>=N-1||y>=N-1)return 0;
  float h=1/max(.001f,z-.014f-.003f*z);
  auto vfn=[&](int i){return depth[i]<h?1.f:0.f;};
  int i=y*N+x;
  return mix(mix(vfn(i),vfn(i+1),u-x),mix(vfn(i+N),vfn(i+N+1),u-x),v-y);
 }
 float illumination(V pt)const{
  V d=pt-pos;float s=dot(d,d),z=dot(d,dir);
  if(s>=radius2||z<.002f||z*z<=outer*outer*s)return 0;
  float cosine=z/sqrtf(s);
  return smooth(outer,inner,cosine)*sq(1-s/radius2)*power/(falloff+s)*visibility(d,z);
 }
};
struct Settings{
 int w,h,frame,threads,steps,seed;
 float t,density,ground,mist,shafts,torch,dust,dirt,wet,grain,bloom,grade,plane;
 V cam,aim;float fov;
} cfg;
vector<Light> lamps;
struct Pixel{unsigned char r,g,b;};
struct Input{Pixel raw,mirror,depth; unsigned char tag;};
static_assert(sizeof(Input)==10);
vector<Input> image;vector<V> film;
V linear(Pixel p){V v=V{float(p.r),float(p.g),float(p.b)}/255;return v*v;}
float rangeat(int i){auto q=image[i].depth;int z=(q.r<<16)+(q.g<<8)+q.b;return z?z*.001f:24.f;}
V forwardV,rightV,upV;float fl;
V direction(int x,int y){return unit(forwardV+rightV*((x+.5f-cfg.w*.5f)/fl)+upV*((cfg.h*.5f-y-.5f)/fl));}
V sampleMirror(float x,float y){
 x=clamp(x,0.f,cfg.w-1.01f);y=clamp(y,0.f,cfg.h-1.01f);
 int i=int(y)*cfg.w+int(x);float u=x-int(x),v=y-int(y);
 return mix(mix(linear(image[i].mirror),linear(image[i+1].mirror),u),
  mix(linear(image[i+cfg.w].mirror),linear(image[i+cfg.w+1].mirror),u),v);
}
V surface(V c,V p,V ray,int tag,int x,int y){
 if(tag==1&&cfg.wet>0){
  V q={p.x,p.y,2.82f};float pool=fbm(q*1.7f);
  float ridge=noise(q*14.8f);
  float wet=smooth(.365f,.53f,pool+.076f*(ridge-.5f))*cfg.wet;
  float fres=.28f+.65f*sq(1-abs(ray.z));
  // small disturbances on the ripple normal and rings under a leaking pipe
  float dx=noise(q*V{15,30,1})-.5f,dy=noise(q*V{7,65,1})-.5f;
  for(auto drop:{V{.46,1.19f,0},V{-.27,2.38f,.44},V{.28,-1,.15},V{-.61,3.4,.78}}){
   float a=fmodf(cfg.t+drop.z,1.33f);
   float r=sqrtf(sq(p.x-drop.x)+sq(p.y-drop.y))+.0001f;
   float phase=r-a*.42f;
   float ring=cosf(phase*114)*expf(-sq(phase*12))*smooth(0,.07,a)*smooth(1.3,.45,a);
   dx+=ring*(p.x-drop.x)/r;dy+=ring*2*(p.y-drop.y)/r;
  }
  float amp=cfg.h/576.f*(1.85f+2*ridge);
  V reflection=sampleMirror(x+amp*dx,y+amp*1.8f*dy);
  c=mix(c,c*.21f+reflection*(fres*1.4f),sat(wet));
  c=c*(1-.31f*cfg.dirt*smooth(.45f,.72f,fbm(q*7)));
 }
 if((tag==2||tag==3)&&cfg.dirt>0){
  float u=abs(p.x)>1.0f?p.y:p.x;
  V q={u+3*roundf(p.x),p.z,5.2f};float base=fbm(q*V{3,2,1});
  float fine=fbm(q*42);
  float run=noise(q*V{26,1.6,2})+.24f*noise(q*V{125,3,1});
  float damp=smooth(.53f,.8f,base*.79f+fine*.31f+.34f*expf(-abs(p.z)*2.7f)+.15f*smooth(1.95,2.8,p.z));
  float streak=smooth(.58f,.92f,run)*smooth(.26f,.7f,base+fine*.18f);
  float moss=smooth(.47f,.81f,.44f*damp+.65f*fine+.13f*noise(q*190));
  float amount=cfg.dirt*(tag==3?.57f:1.f);
  c=c*mix(rgb(1),V{.43,.47,.29},sat(amount*(.72f*damp+.58f*streak)));
  c=mix(c,c*V{.14,.25,.13}+V{.008,.009,.003},sat(moss*amount));
  float salt=smooth(.7f,.81f,fine+.095f*base);
  c+=V{.042,.039,.023}*(amount*salt);
 }
 return c;
}
float density(V q){
 float z=max(0.f,q.z-cfg.plane);
 V p={q.x*1.25f-cfg.t*.084f,q.y*.81f+cfg.t*.032f,z*2.35f};
 float a=noise(p),b=noise(p*2.47f+V{0,0,cfg.t*.075f});
 float layers=.31f+.92f*a+.44f*b;
 float low=expf(-z*(3.2f+1.85f*b))*sq(.25f+1.7f*noise(p*1.69f));
 float local=smooth(.32f,3.65f,norm(q-cfg.cam));
 return cfg.density*layers*(.23f+.81f*local)+cfg.ground*low*(.38f+.61f*local);
}
// Intersect a truncated, finite-aperture cone before sampling a small light.
// A narrow flashlight would otherwise fall between consecutive fog steps.
V pencil(const Light& l,V ray,float end){
 V p=cfg.cam-l.pos;
 float z=dot(p,l.dir),u=dot(ray,l.dir),dist=sqrtf(l.radius2),k=.035f*l.outer/sqrtf(1-l.outer*l.outer);
 float lo=0,hi=end;
 if(fabsf(u)>1e-6f){
  float a=-z/u,b=(dist-z)/u;
  lo=max(lo,min(a,b));hi=min(hi,max(a,b));
 }else if(z<0||z>dist)return {};
 if(hi<=lo)return {};
 V off=p+l.dir*k;
 float cc=sq(l.outer),A=u*u-cc,B=u*(z+k)-cc*dot(off,ray),C=sq(z+k)-cc*dot(off,off);
 float D=B*B-A*C;
 if(fabsf(A)<1e-6f){
  if(fabsf(B)<1e-8f){if(C<0)return {};}
  else if(B>0)lo=max(lo,-C/(2*B));else hi=min(hi,-C/(2*B));
 }else if(D>0){
  float a=(-B-sqrtf(D))/A,b=(-B+sqrtf(D))/A;
  if(A<0){lo=max(lo,b);hi=min(hi,a);}
  else if(u>0)lo=max(lo,b);else hi=min(hi,a);
 }else if(A<0)return {};
 if(hi<=lo)return {};
 int n=18;float ds=(hi-lo)/n,total=0;
 for(int i=0;i<n;i++){
  float t=lo+(i+.5f)*ds;
  V d=p+ray*t;
  float zz=z+t*u,rr=dot(d,d);
  float cosA=(zz+k)/norm(d+l.dir*k);
  float visible=zz<.08f?1:l.visibility(d+l.dir*k,zz+k);
  float sigma=.45f*cfg.density+.60f*density(cfg.cam+ray*t);
  total+=visible*smooth(l.outer,l.inner,cosA)*expf(-cfg.density*t*.69f)*sigma*sq(sat(1-rr/l.radius2))/(l.falloff+rr);
 }
 return l.hue*(total*ds*cfg.torch*l.power*(.9f+sq(sat(-u))));
}

// 0.5 lab. Each half-metre cell stores a conservative list. Keep source
// ordering, fall back outside the grid and for unusually large light sets.
constexpr int GX=16,GY=32,GZ=12;
uint64_t grid[GX*GY*GZ],anyLights;
bool usable;
void prepareCells(){
 usable=lamps.size()<=64;
 if(!usable)return;
 anyLights=0;
 for(size_t k=0;k<lamps.size();k++)if(!lamps[k].beam)anyLights|=uint64_t(1)<<k;
 for(int z=0;z<GZ;z++)for(int y=0;y<GY;y++)for(int x=0;x<GX;x++){
  V center={.5f*x-3.75f,.5f*y-3.75f,.5f*z-1.75f};
  uint64_t bits=0;
  constexpr float r=.435f; // sqrt(3)*.25, rounded up
  for(size_t k=0;k<lamps.size();k++){
   auto &l=lamps[k];if(l.beam)continue;
   V d=center-l.pos;
   float len=norm(d);
   if(len>sqrtf(l.radius2)+r)continue;
   // Maximum axial projection and minimum distance throughout the cell.
   if(l.outer>=0 && dot(d,l.dir)+r<l.outer*max(0.f,len-r))continue;
   bits|=uint64_t(1)<<k;
  }
  grid[x+GX*(y+GY*z)]=bits;
 }
}
inline uint64_t atCell(V q){
 int x=int(floorf(2*q.x))+8, y=int(floorf(2*q.y))+8, z=int(floorf(2*q.z))+4;
 if(unsigned(x)>=GX||unsigned(y)>=GY||unsigned(z)>=GZ)return anyLights;
 return grid[x+GX*(y+GY*z)];
}
V trace(int x,int y){
 int idx=y*cfg.w+x;auto in=image[idx];
 float end=min(17.f,rangeat(idx));
 V r=direction(x,y);
 V c=surface(linear(in.raw),cfg.cam+r*end,r,in.tag,x,y);
 float contrast=cfg.grade;
 c=c*(1.f-.135f*contrast);
 c=c*mix(V{1,1,1},V{.9,1.025,1.085},contrast*sat((end-1.8f)/3.5f));
 int n=max(12,min(cfg.steps,int(end*cfg.steps*.21f+8)));
 float ds=end/n,T=1;
 float start=.25f+.50f*ran(idx+cfg.seed);
 V ins{};
 for(int j=0;j<n;j++){
  V q=cfg.cam+r*((j+start)*ds);
  float extinction=density(q),step=expf(-ds*extinction);
  V s=V{.027,.055,.085}*cfg.mist;
  if(usable){
   uint64_t bits=atCell(q);
   while(bits){
    auto &l=lamps[__builtin_ctzll(bits)];bits&=bits-1;
    float intensity=l.illumination(q);
    if(intensity<=0)continue;
    float axis=dot(r,l.dir);
    float phase=.73f+.75f*sq(sat(-axis));
    s+=l.hue*(intensity*phase*cfg.shafts);
   }
  }else for(auto &l:lamps){
   if(l.beam)continue;
   float intensity=l.illumination(q);
   if(intensity<=0)continue;
   float axis=dot(r,l.dir);
   float phase=.73f+.75f*sq(sat(-axis));
   s+=l.hue*(intensity*phase*(l.beam?cfg.torch:cfg.shafts));
  }
  ins+=s*(T*(1-step));T*=step;
 }
 for(auto &l:lamps)if(l.beam)ins+=pencil(l,r,end);
 V v=c*T+ins;
 return v;
}
void particles(){
 if(cfg.dust<=0)return;
 // Positions advect slowly in world space. Occlusion is checked per pixel.
 for(int k=0;k<int(4700*cfg.dust);k++){
  uint32_t v=hash32(k+cfg.seed*479u);
  float t=cfg.t,phi=6.28f*ran(v+1);
  V p={-1.25f+2.5f*ran(v)+.050f*sinf(phi+t*.8f),-3.25f+13.2f*ran(v+2)+.12f*cosf(t*.45f+phi),
       3.1f*ran(v+3)-.034f*t+.033f*sinf(phi+t*.47f)};
  V q=p-cfg.cam;float z=dot(q,forwardV);if(z<.22f||z>9)continue;
  float x=fl*dot(q,rightV)/z+cfg.w*.5f-.5f,y=cfg.h*.5f-fl*dot(q,upV)/z-.5f;
  if(x<-8||x>cfg.w+8||y<-8||y>cfg.h+8)continue;
  float rad=clamp((.00052f+.00126f*ran(v+4))*fl/z+.21f,.4f,2.9f);
  V light={.018,.023,.028};
  for(auto &l:lamps)light+=l.hue*(l.illumination(p)*(l.beam?cfg.torch:cfg.shafts));
  float fade=smooth(.22f,.64f,z)*expf(-z*.25f)*(.17f+.62f*ran(v+5));
  light=light*(fade/(1+.75f*rad*rad));
  int w=ceilf(2.75f*rad);float d=norm(q);
  for(int a=max(0,int(y)-w);a<=min(cfg.h-1,int(y)+w);a++)for(int b=max(0,int(x)-w);b<=min(cfg.w-1,int(x)+w);b++){
   int i=a*cfg.w+b;if(d>rangeat(i))continue;
   film[i]+=light*expf(-.5f*(sq(a-y)+sq(b-x))/sq(rad));
  }
 }
}
void glow(){
 int w=cfg.w,h=cfg.h;if(cfg.bloom<=0)return;
 vector<V> buf(film.size()),tmp(film.size());
 for(size_t i=0;i<film.size();i++){
  auto v=film[i];float br=max({v.x,v.y,v.z});
  buf[i]=v*(smooth(.44f,1.08f,br)*min(1.f,1.9f/max(br,.01f)));
 }
 for(int pass=0;pass<3;pass++){
  int r=max(2,int(h*(pass==0?.006f:pass==1?.021f:.056f)));
  for(int j=0;j<2;j++){
   for(int y=0;y<h;y++){
    V s{};for(int x=-r;x<=r;x++)s+=buf[y*w+max(0,x)];
    for(int x=0;x<w;x++){
     tmp[y*w+x]=s/(r*2+1);
     s+=buf[y*w+min(w-1,x+r+1)]-buf[y*w+max(0,x-r)];
    }
   }
   for(int x=0;x<w;x++){
    V s{};for(int y=-r;y<=r;y++)s+=tmp[max(0,y)*w+x];
    for(int y=0;y<h;y++){
     buf[y*w+x]=s/(r*2+1);
     s+=tmp[min(h-1,y+r+1)*w+x]-tmp[max(0,y-r)*w+x];
    }
   }
  }
  for(size_t i=0;i<film.size();i++)film[i]+=buf[i]*(cfg.bloom*(pass==0?.21f:pass==1?.36f:.62f));
 }
}
vector<vector<float>> cached;
int run(const string& conf,const string& mesh,int n){
 auto old=move(lamps);lamps.clear();
 auto &a=cfg;
 ifstream in(conf);
 in>>a.w>>a.h>>a.frame>>a.threads>>a.steps>>a.seed>>a.t>>a.density>>a.ground>>a.mist>>a.shafts>>a.torch>>a.dust>>a.dirt>>a.wet>>a.grain>>a.bloom>>a.grade>>a.plane>>a.cam>>a.aim>>a.fov;
 if(!in||a.w<16||a.h<16||a.w>8192||a.h>8192||a.fov<=0||a.fov>=178||a.threads<1||a.threads>64)return 2;
 omp_set_num_threads(a.threads);
 for(unsigned j=0;j<64*64*64;j++)table[j]=ran(j+a.seed);
 forwardV=unit(a.aim-a.cam);rightV=unit(cross(forwardV,{0,0,1}));
 if(norm(rightV)<.1f)rightV={1,0,0};
 upV=cross(rightV,forwardV);fl=a.h*.5f/tanf(a.fov*.00872664626f);
 readobj(mesh,n);
 Light l;float theta,penumbra;int beam;
 while(in>>l.pos>>l.dir>>l.hue>>theta>>penumbra>>l.power>>l.falloff>>l.radius2>>beam){
  l.dir=unit(l.dir);l.outer=cosf(theta*.0174532925f);l.inner=cosf(theta*(1-penumbra)*.0174532925f);
  l.radius2*=l.radius2;l.beam=beam;lamps.push_back(l);
 }
 // Keep the original rasterization loop intact, including its FP rounding.
 // A max-depth map of a union is the maximum of its independent maps.
 cached.resize(lamps.size());
 vector<Tri> moving(triangles.begin()+fixedT,triangles.end());
 triangles.resize(fixedT);
 #pragma omp parallel for schedule(dynamic)
 for(int j=0;j<(int)lamps.size();j++){
  auto &l=lamps[j];
  if(same&&j<(int)old.size()&&old[j].outer==l.outer&&
     old[j].pos.x==l.pos.x&&old[j].pos.y==l.pos.y&&old[j].pos.z==l.pos.z&&
     old[j].dir.x==l.dir.x&&old[j].dir.y==l.dir.y&&old[j].dir.z==l.dir.z)continue;
  l.shadow();cached[j]=l.depth;
 }
 triangles.swap(moving);
 #pragma omp parallel for schedule(dynamic)
 for(int j=0;j<(int)lamps.size();j++){
  auto &l=lamps[j];l.shadow();
  for(int i=0;i<N*N;i++)l.depth[i]=max(l.depth[i],cached[j][i]);
 }
 triangles.swap(moving);
 prepareCells();
 image.resize(a.w*a.h);film.resize(image.size());
 if(!cin.read((char*)image.data(),image.size()*sizeof(Input)))return 3;
 #pragma omp parallel for schedule(dynamic,4)
 for(int y=0;y<a.h;y++)for(int x=0;x<a.w;x++)film[y*a.w+x]=trace(x,y);
 particles();glow();
 vector<Pixel> result(image.size());
 for(unsigned i=0;i<film.size();i++){
  V v=film[i];float g=(ran(i+a.seed+15485863u*a.frame)+ran(i+17713u*a.frame+6723)-1)*a.grain;
  auto channel=[&](float q){
   q=max(0.f,q*(1+.07f*a.grade)-min(q*.66f,.012f*a.grade));
   if(q>.73f)q=.73f+.27f*(1-expf(-3.7037f*(q-.73f)));
   return (unsigned char)(255*sat(sqrtf(max(q,0.f))+g)+.5f);
  };
  result[i]={channel(v.x),channel(v.y),channel(v.z)};
 }
 cout.write((char*)result.data(),result.size()*sizeof(Pixel));cout.flush();
 return 0;
}

int main(int argc,char** argv){
 if(argc==3)return run(argv[1],argv[2],0);
 if(argc!=2||string(argv[1])!="--stream")return 1;
 string cfgpath,mesh,length;
 while(getline(cin,cfgpath)&&getline(cin,mesh)&&getline(cin,length)){
  int rc=run(cfgpath,mesh,stoi(length));
  if(rc)return rc;
 }
 return 0;
}
