#include <metal_stdlib>
using namespace metal;
typedef float2 V;
typedef float3 C;
float hash(V p){
 C a=fract(p.xyx*C(.1031,.1030,.0973));a+=dot(a,a.yzx+33.33);return fract((a.x+a.y)*a.z);
}
float noise(V p){
 V f=fract(p),i=floor(p);f=f*f*(3.-2.*f);
 return mix(mix(hash(i),hash(i+V(1,0)),f.x),mix(hash(i+V(0,1)),hash(i+1.),f.x),f.y);
}
V rot(V p,float a){return V(p.x*cos(a)-p.y*sin(a),p.x*sin(a)+p.y*cos(a));}
float fb(V p){
 float v=0.,a=.52;
 for(int i=0;i<7;i++){v+=a*noise(p);p=rot(p,.71)*2.06+5.4;a*=.5;}
 return v;
}
float g(float x){return exp(-abs(x));}
float sm(float x){return smoothstep(0.,1.,x);}
float stars(V p){
 V i=floor(p);float k=hash(i);
 return sm((k-.916)*12.)*g(length(fract(p)-V(hash(i+1.),hash(i+3.)))*32.);
}
kernel void draw(device uchar4 *out,constant float &t,device uchar4 *label,uint2 id [[thread_position_in_grid]]){
 uint idx=id.y*1920+id.x;
 V uv=(V(id)-V(960,540))/1080.;uv.y*=-1.;
 float b=t*2.5,bar=b*.25,beat=fract(b);
 bool drop=(bar>=16&&bar<32)||(bar>=40&&bar<56);
 float kick=g(beat*7.),drive=drop?1.:.22;
 float step=fract(bar)*4.;
 if(drop){
 bool fast=bar>=40.||bar>=24.;
 bool odd=fract(bar*.5)>=.5;
 float last=fast?(odd?(step>=2.75?2.75:step>=2.?2.:step>=.75?.75:0.):(step>=2.5?2.5:step>=1.5?1.5:0.)):(odd?(step>=3.25?3.25:step>=1.5?1.5:0.):(step>=3.?3.:step>=.75?.75:0.));
 kick=g((step-last)*5.);
 }
 float phase=fract(bar*.25),shot=floor(bar*.25);
 int mode=0;
 if(shot==2||shot==8||shot==12)mode=1;
 if(shot==3||shot==5||shot==9||shot==11||shot==13)mode=2;
 if(shot==3&&phase<.5)mode=0;
 if(shot==4&&phase>.5)mode=1;
 if(shot==6&&phase>.5)mode=2;
 if(shot==7&&phase<.5)mode=1;
 if(shot==10&&phase>.5)mode=2;
 if(shot==13&&phase>.75)mode=0;
 float heat=sm((bar-6.)*.13)*(1.-sm((bar-31.)*1.))* .96+sm((bar-36.)*.25)*(1.-sm((bar-55.)*.4));
 if(shot==5||shot==12)heat=.2;
 C hot=mix(C(.14,.66,1.05),C(1.,.165,.036),heat);
 C bright=mix(C(.77,1.,1.),C(1.,.71,.31),heat);
 C dark=mix(C(.006,.012,.04),C(.036,.003,.023),heat);
 V p=uv*(1.-drive*.038*kick);
 if(shot==8||shot==9&&phase<.5||shot==12&&phase<.5||shot==6&&phase<.5)mode=3;
 float turn=.04*sin(t*.42);
 if(drop)turn+=.16*sin(t*1.2);
 p=rot(p,turn);
 float horizon=-.12;
 float radius=.154+.062*sin(t*.25);
 V sun=V(.28*sin(t*.29),.24);
 if(shot<2){sun=V(0,.188+.06*bar/8.);radius=.095+.085*bar/8.;horizon=-.067;}
 if(shot==3||shot==9){radius=.13+.32*phase*phase;sun=V(0,.26);}
 if(drop){sun=V(.14*sin(t),.29);radius=.21+.11*phase;}
 if(shot==14){radius=.173-.12*phase;sun=V(0,.205-.106*phase);horizon=-.04;}
 if(mode==3){horizon=-.7;radius=.21+.11*phase;sun=V(.18*cos(t*.57),.72+.06*sin(t*.5));}
 if(mode==1){horizon=-.82;radius=.51+.28*phase;sun=V((shot==8?1.:-1.)*(.6-.22*phase),.81+.13*sin(t*.5));}
 p.y-=horizon;
 bool sea=p.y<0.;
 float ripple=0.;
 if(sea){
  float d=1./(-p.y+.003);
  V a=V(p.x*d*3.,d*4.+t*1.7);
  ripple=fb(a+fb(a*.7-t*.42))-.5;
  p.y=-p.y+ripple*(.045+.44*abs(p.y));
  p.x+=ripple*.068;
 }
 V q=p-sun;
 if(mode==2){q=rot(uv,.35*t+.3*sin(t));radius=.064+.034*sin(t*2.)+.013*kick;
 q+=V(.125*cos(t*1.7),.08*sin(t*1.17));}
 float r=max(.00001,length(q)),x=r-radius,ang=atan2(q.y,q.x);V dir=q/r;
 float n=fb(p*V(2.,5.)+V(t*.023,1.));
 float cloud=fb(p*V(3.,8.)+V(n*2.-t*.05,n*2.));
 float rays=fb(dir*6.4+t*.09+log(r)*.6);
 float strand=fb(dir*37.-t*.29+r*3.);
 C col=dark*(.5+cloud*1.6)+hot*(.023+.36*cloud*cloud)*g(p.y*2.);
 col+=hot*g(p.y*16.)*(.32+cloud);
 col+=C(.6,.8,1.)*(stars(p*46.+t*.012)+stars(p*99.)*.45);
 col+=hot*g(x*4.5)*(.18+2.7*rays*rays)*(.25+cloud);
 col+=bright*g(x*18.)*strand*strand*2.;
 float edge=x+.009*(strand-.49)+.005*(rays-.5);
 float dawn=sm((bar-44.)/10.)*(1.-sm((bar-55.9)*10.));
 C core=dark*.36+hot*(.17*g(x*33.)+.03*n);
 core+=dawn*dawn*(bright*(.45+2.*cloud)+hot*strand);
 col=mix(core,col,sm(edge*650.+.5));
 col+=(hot*2.4+bright*.75)*g(edge*116.)*(.4+strand)+bright*g(edge*580.)*3.;
 float flare=q.y+radius*.68;
 col+=bright*g(flare*470.)*g((q.x-radius*.73)*5.)*.36;
 if(mode==3){
  V w=rot(q,.22+.21*sin(t*.34))/radius;
  V ring=w*V(1.,5.8);
  float l=length(ring);
  float f=fb(V(l*54.,.06*t));
  float k=fb(V(l*8.,.1*t));
  float face=sm((l-1.22)*12.)*sm((2.74-l)*4.)*sm((abs(l-2.09)-.025)*55.);
  if(x>0.){
   col=dark*.26+hot*pow(cloud,4.)*.83+bright*(stars(p*74.)+stars(p*148.)*.58+stars(p*31.)*1.3);
   col+=hot*g(x*10.)*(.35+.65*rays)+bright*g(x*119.);
  }else{
   float z=sqrt(max(0.,1.-r*r/(radius*radius)));
   float light=sm((-.82*w.x+.51*w.y-.45*z)*3.);
   float clouds=fb(w*V(3.,16.)+V(.16*t+z,2.*n));
   col=mix(dark*.24,bright*(clouds*clouds+.12)*(.38+z),light)+hot*g(x*126.)*(light*2.+.34);
  }
  if(w.y<0.||x>0.)col=mix(col,(bright*f*f+hot*k)*(.5+k),face*.93);
  V satellite=q+V(.41-.089*sin(t*.66),-.18+.025*sin(t));
  float moon=length(satellite)-.042;
  col=mix(dark*.25+hot*g(moon*430.)*sm(satellite.x*30.),col,sm(moon*860.));
 }
 if(mode!=2&&mode!=3){
 for(int j=0;j<3;j++){
  float h=fb(V(p.x*(4.+j*1.7)+t*.032,21.+j*17.));
  h=(.024+.3*abs(p.x))*(h*h+.18)*(1.-.23*j);
  col=mix(col,dark*(1.+h)+hot*(.12-.05*j),sm((h-p.y)*1200.));
 }
 if(sea){col*=.44+1.18*ripple;col+=bright*g(q.x*10.)*pow(max(0.,.45+1.3*ripple),9.)*.9;}
 }
 if(mode==2){
 float a=ang/6.283185+.5;
 float travel=t*(shot==9?1.:1.7);
 for(int i=0;i<13;i++){
  float z=fract((float(i)-travel)/13.)*13.+.15;
  float rr=.92/z;
  V u=q+V(.048*sin(z*.44+t),.064*cos(z*.53+t))*(1.-sm(z/10.));
  float rad=length(u),al=atan2(u.y,u.x)/6.283185+.5;
  float f=al*(18.+6.*float(i%4))+float(i)*6.+t*(i%2==0?1.2:-1.);
  float k=hash(V(floor(f),i));
  float diff=rad-rr*(1.+.15*k);
  float w=rr*(.013+.095*k);
  float mask=sm((fract(f)-.028)*75.)*sm((.98-fract(f))*75.)*sm((12.-z)*.45);
  float line=abs(diff)-w;
  col=mix(col,dark*(1.+k)+hot*.08*noise(V(f,diff*32.)),mask*sm(-line*880.));
  col+=(k>.68?bright:hot)*(g(line*810.)+g(line*95.)*.25)*mask*(.22+k*k*1.8);
 }
 float s=a*520.+t*4.;float xx=hash(V(floor(s),3.));
 col+=bright*g((fract(s)-.5)*12.)*g((fract(.26/r+t*2.+xx)-.5)*13.)*xx*sm((r-.1)*5.);
 }
 // orbiting shards
 for(int j=0;j<3;j++){
  float sc=9.+j*12.; V u=rot(q,.18*sin(t*.4)+.33)*V(1,3.6)*sc+V(t*(.61+j*.4),j*17.);
  float k=hash(floor(u));V v=rot(fract(u)-.5,k*34.+t*.21);
  float h=max(abs(v.x)*.42+abs(v.y),abs(v.x)*.65)-.12*k*k;
  float m=sm((k-.7)*6.)*sm((.17-abs(length(rot(q,.18*sin(t*.4)+.33)*V(1,3.6))-.45))*9.);
  col=mix(col,dark*.4+bright*g(h*92.)*.6,m*sm(-h*34.));
 }
 col*=1.+.19*drive*kick;col*=1.14-.52*dot(uv,uv);
 col=1.-exp(-max(col,C(0.))*1.34);
 col=pow(col,C(.74));
 float title=sm((t-1.1)*1.4)*(1.-sm((t-5.)*.95))+sm((t-90.)*1.4)*(1.-sm((t-94.)*.8));
 col*=1.-title*.79*g(length((uv+V(0,.25))*V(5.,9.))*1.1);
 col=mix(col,C(1.,.98,.89),title*float(label[idx].a)/255.);
 col+=(hash(V(id)+fract(t)*830.)-.5)*.012;
 col*=sm(t*1.6)*sm((96.-t)*.56);
 out[idx]=uchar4(uchar3(saturate(col)*255.),255);
}
