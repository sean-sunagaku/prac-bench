#include <metal_stdlib>
using namespace metal;
#define V float3
#define U float2
#define S(a,b,c) smoothstep(float(a),float(b),c)
#define sat(x) saturate(x)
constant V gold=V(1,.385,.088),ice=V(.21,.59,.92);
constant float pi=3.14159265;
float hash(U p){V a=fract(p.xyx*V(.1031,.1030,.0973));a+=dot(a,a.yzx+33.33);return fract((a.x+a.y)*a.z);}
float noise(U p){U q=floor(p),f=fract(p);f=f*f*(3-2*f);return mix(mix(hash(q),hash(q+U(1,0)),f.x),mix(hash(q+U(0,1)),hash(q+1),f.x),f.y);}
U rot(U p,float a){return U(cos(a)*p.x-sin(a)*p.y,sin(a)*p.x+cos(a)*p.y);}
float fb(U p){float a=.5,r=0;for(int i=0;i<7;i++){r+=noise(p)*a;p=U(1.65*p.x+1.22*p.y,-1.22*p.x+1.65*p.y)+7.3;a*=.5;}return r;}
float sq(float x){return x*x;}
float g(float x){return exp(-x*x);}
V stars(V d,float w){
 U p=U(atan2(d.x,-d.z),asin(clamp(d.y,-1.f,1.f)));V c=0;
 for(int j=0;j<3;j++){U s=p*(155.f-j*53.f),id=floor(s);float a=hash(id+42);U r=fract(s)-.12-.76*U(hash(id),hash(id-12));float l=length(r);
 c+=mix(ice,V(1,.84,.61),hash(id+79))*S(.91,.999,a)*(.6+j*1.3)*(g(l/w)+.065*g(l/(w*3)));}
 return c;
}
V galaxy(V d,float t){
 U uv=U(d.x+.47*d.z,d.y+.28*d.x-.14*d.z);
 float a=fb(uv*4+3),b=fb(uv*12+a*3),m=exp(-abs(uv.y+.38*(a-.5))*5);
 return V(.002,.004,.011)+mix(ice,gold,b*b)*m*(.02+1.7*pow(b,5.f))*S(.15,.64,a)+stars(d,.085)*(.35+m);
}
V space(V o,V d,float t){
 // Integrate the null orbit in its plane, in Schwarzschild radii.
 float r=length(o),cs=dot(d,o/r),sn=sqrt(max(.000001f,1-cs*cs));
 V x=o/r,y=normalize(d-cs*x);
 float u=1/r,v=-cs*u/sn,phi=0;V color=0;float trans=1;
 for(int i=0;i<150;i++){
 float dt=min(.072f,.18f*u/max(.001f,abs(v)));
 float prev=u,py=x.y*cos(phi)+y.y*sin(phi);
 v+=.5*dt*u*(1.5*u-1);u+=dt*v;v+=.5*dt*u*(1.5*u-1);phi+=dt;
 V axis=x*cos(phi)+y*sin(phi);
 if(py*axis.y<0){
 float frac=py/(py-axis.y),rad=1/mix(prev,u,frac);
 if(rad>2.18 && rad<13){
 V pos=x*cos(phi-dt*(1-frac))+y*sin(phi-dt*(1-frac));
 float angle=atan2(pos.z,pos.x)+t*3.8/pow(rad,.98f);
 float n=fb(U(rad*3.5+.38*sin(3*angle),2.2*cos(angle))+.35*noise(U(rad*6,sin(angle*4))));
 float fil=fb(U(rad*24,sin(angle*3)+n));
 float mask=S(2.18,2.8,rad)*(1-S(7,13,rad));
 float hot=pow(3/rad,2.4f)*pow(.45+n*1.12,4.f)*(.23+fil*1.65)*pow(1+.52*pos.x,2.f);
 color+=trans*mask*hot*mix(V(1,.14,.024),V(1,.68,.33),sat(hot*.39+1.1/rad))*3;
 trans*=1-mask*.96;
 }}
 if(u>1 || trans<.01)break;
 if(v<0 && u<.028){color+=trans*galaxy(x*cos(phi-u/v)+y*sin(phi-u/v),t);break;}
 }
 float impact=r*sn;
 return color+gold*(2.4*g((impact-2.599)*62)+.13*g((impact-2.6)*5));
}
float sea(U p,float t,int count){
 float z=0,a=.155;p*=U(.66,1.35);
 for(int i=0;i<count;i++){
 float b=noise(p+U(t*.26,t*.18));z+=a*(b-.5);p=U(1.82*p.x+.79*p.y,-.79*p.x+1.82*p.y)+b*.48+16.;a*=.52;t*=1.37;}
 return z;
}
V sky(V d,float t){
 U uv=U(atan2(d.x,-d.z),d.y);float cl=fb(uv*U(3,6)+U(.01*t,5));
 float n=fb(uv*U(6,14)+cl*2);
 float mist=exp(-2.7*abs(d.y));
 V c=mix(V(.004,.013,.031),V(.42,.62,.74),mist*mist)*(.17+1.6*n*n);
 c+=stars(d,.068)*S(.25,.7,d.y)*.46;
 for(int i=0;i<3;i++){
 float h=fb(U(uv.x*6+17*i,2.3+i))*(.33f-i*.045f)*(.35+.65*S(.08,.48,abs(uv.x)));
 h+=.04*(noise(uv*52)-.5);
 c=mix(c,V(.024,.063,.089)*(1.52-.61*i)*(.55+1.35*n+1.3*exp(-abs(d.y)*28)+.45*fb(uv*U(65,12))),1-S(h-.006,h,d.y));}
 return c;
}
float box(U p,U size){U q=abs(p)-size;return length(max(q,0.f))+min(max(q.x,q.y),0.f);}
float ring(V p){
 float r=length(p.xy),a=atan2(p.y,p.x);
 float tooth=S(.38,.42,abs(fract(a*15.27888)-.5));
 return min(min(box(U(r-6,p.z),U(.35,.46-.07*tooth)),box(U(r-6.52,p.z),U(.08,.23))),box(U(r-5.5,p.z),U(.034,.13)));
}
V world(V o,V d,float t,float active){
 V c=sky(d,t);
 float s=max(0.f,(o.z-.55)/max(.001f,-d.z)),gl=100;
 for(int i=0;i<38;i++){V p=o+d*s;float h=ring(p);gl=min(gl,length(U(length(p.xy)-5.5,p.z)));
 if(p.z<-.58)break;
 if(h<.001){
 float r=length(p.xy),a=atan2(p.y,p.x)+.045*t;
 V n=normalize(V(ring(p+V(.002,0,0))-h,ring(p+V(0,.002,0))-h,ring(p+V(0,0,.002))-h));
 float seam=abs(fract(a*45.83662)-.5),grid=hash(U(floor(a*45.83662),floor(r*22)));
 float br=(.08+.92*active);
 float line=g((r-5.68)*42)+g((r-6.27)*100)+g((r-6.52)*160)*.55;
 c=ice*(.008+.12*pow(1-abs(dot(n,d)),3.f)+.036*grid)*(.3+.7*S(.012,.03,seam));
 c+=gold*br*(line*5+14*(1-S(5.55,5.6,r))+.8*S(.93,.98,grid)*S(.25,.3,seam)+1.7*S(.43,.45,seam)*g((r-6)*8));
 break;}
 s+=max(.001f,h*.88);}
 float k=-o.z/d.z;V q=o+k*d;float r=length(q.xy);
 if(k>0 && r<5.46 && active>0){
 V ray=normalize(mix(V(q.xy*.165,-1),d,S(14.6,16,t)));
 ray.yz=rot(ray.yz,-.18);
 c=mix(c,space(V(0,2.1,11),ray,t),S(0,.85,active)*S(r-.3,r+.1,active*6.2));}
 if(k>0)c+=gold*(.1+active)*(.32*g(gl*2)+.062*g(gl*.47)+.88*g(gl*12));
 return c;
}
kernel void scene(device half4 *buf [[buffer(0)]],constant float4 &P [[buffer(2)]],uint2 id [[thread_position_in_grid]]){
 float t=P.z;U uv=(U(id)+.5-.5*P.xy)/P.y;uv.y=-uv.y;
 V o,target=V(0),c;float lens=1,roll=0;
 if(t<4){o=V(3.9+t*.48,-4+.46*t,2.3+.45*t);target=V(5.8,-1.9+.43*t,0);roll=-.65+.14*t;lens=1.25;}
 else if(t<9){float u=t-4;o=V(-4+.87*u,-6.32+.32*u,39-3.2*u);target.y=-1.7+.32*u;lens=1.31;}
 else if(t<12){float u=t-9;o=V(15-2*u,-5.6+.85*u,6.6+2*u);roll=.18-.065*u;lens=1.08;}
 else if(t<16){float u=(t-12)/4;o=V(0,-3.5*(1-u),24-11*u-13*u*u);lens=1.08;roll=-.19*u*u;}
 else {float u=t-16;float a=.18+.32*sin(u*.76)-.057*u;
 if(abs(a)<.0005)a=.0005;float r=11+7*(1-exp(-u*.6))+u*.45;
 o=r*V(0,sin(a),cos(a));roll=-.19+.47*sin(u*.59);lens=1.08+.15*sin(.85*u);}
 V f=normalize(target-o),right=normalize(cross(f,V(0,1,0))),up=cross(right,f);uv=rot(uv,roll);
 V d=normalize(f*lens+uv.x*right+uv.y*up);
 if(t>=16)c=space(o,d,t);
 else {
 float active=S(8.7,10.6,t);
 float dist=-(o.y+6.7)/min(-.0001f,d.y);
 if(d.y<0 && dist<210 && !(d.z<0 && -o.z/d.z<dist && length((o-d*(o.z/d.z)).xy)<6.72)){
 for(int i=0;i<4;i++)dist=mix(dist,(sea((o+d*dist).xz,t,5)-6.7-o.y)/d.y,.69f);
 V p=o+d*dist;float e=.004+dist*.0008;
 float a=sea(p.xz,t,7);
 V n=normalize(V(a-sea(p.xz+U(e,0),t,7),e*1.55,a-sea(p.xz+U(0,e),t,7)));
 V refl=reflect(d,n);refl.y=abs(refl.y);
 c=world(p,refl,t,active)*(.12+.69*pow(1-sat(dot(n,-d)),4.f))+V(.002,.009,.014);
 c=mix(c,V(.025,.056,.076),S(35,210,dist));
 }else c=world(o,d,t,active);
 }
 if(t>8.9 && t<16 && d.z<-.001){
 for(int j=0;j<9;j++){
 float z=j*.78+.45;
 float dist=(z-o.z)/d.z;
 if(dist<.1)continue;
 U xy=o.xy+dist*d.xy;
 float r=length(xy);
 U grid=rot(xy,.05*t+.05*j+.2*(t-9)/(1+r))*1.9;
 float rnd=hash(floor(grid)+j*43);
 U px=fract(grid)-.5;
 float spot=length(px*U(1,1.6));
 float w=.012+.025*rnd+.008*max(0.f,5-dist);
 c+=gold*S(.81,.99,rnd)*S(9,11,t)*(g((r-5.6)*.55)+.06)*(6*g(spot/w)+.35*g(spot/(w*3)));
 }}
 c+=V(1,.82,.6)*(g((t-16)*6)*5+g((t-10.5)*6)*.32);
 buf[id.x+id.y*uint(P.x)]=half4(half3(c),1);
}
kernel void finish(device half4 *buf [[buffer(0)]],device const uchar *mask [[buffer(3)]],device uchar4 *dst [[buffer(1)]],constant float4 &P [[buffer(2)]],uint2 id [[thread_position_in_grid]]){
 uint ix=id.x+id.y*uint(P.x);V c=V(buf[ix].xyz),b=0;float t=P.z;
 U uv=(U(id)+.5-.5*P.xy)/P.y;
 float a=hash(U(id))*6.28;
 for(int j=0;j<80;j++){
 float k=(j+.5)/80;U offset=U(cos(a),sin(a))*(1+P.y*.16*k*k*k);a+=2.39996;
 uint2 loc=uint2(clamp(U(id)+offset,U(0),P.xy-1));
 V v=V(buf[loc.x+loc.y*uint(P.x)].xyz);b+=min(v,V(6))*S(.19,1.2,max(v.x,v.z));}
 c+=b*.004;c*=1.65*exp(-.47*dot(uv,uv));
 c=mix(c,galaxy(normalize(V(uv,-1.3)),t)*.4,S(23.35,24.3,t));
 c=sat((c*(2.51*c+.03))/(c*(2.43*c+.59)+.14));
 c=pow(c,V(.45455));
 if(t>23.7){
 U pos=uv*(1680-28*(t-24))+U(1200,300);
 if(all(pos>=0)&&pos.x<2400&&pos.y<600){
 float ink=float(mask[uint(pos.x)+2400*uint(pos.y)])/255;
 c=mix(c,V(1,.906,.755),ink*S(23.7,24.75,t-.32*abs(uv.x)));}}
 c+=.021*(hash(U(id)+P.w)-.5);
 c*=S(0,.45,t)*(1-S(26.8,28,t));
 dst[ix]=uchar4(uchar3(sat(c)*255),255);
}
