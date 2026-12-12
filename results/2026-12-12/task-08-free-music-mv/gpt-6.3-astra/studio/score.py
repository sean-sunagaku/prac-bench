import numpy as np
from scipy import signal
from scipy.io import wavfile
R=48000; B=.4; N=96*R
rng=np.random.default_rng(33)
dry,band,send=[np.zeros((N,2)) for i in range(3)]
duck=np.ones(N)
def tm(s):return np.arange(round(R*s))/R
def filt(x,f,k='low'):return signal.sosfilt(signal.butter(2,f,k,fs=R,output='sos'),x,axis=0)
def noise(t):return rng.normal(size=len(t))
def put(b,x,a,p=0,d=band,w=0):
 i=round(b*B*R);n=min(N-i,len(x))
 if n<=0:return
 y=x[:n,None]*a*np.sqrt([1-p,1+p])
 d[i:i+n]+=y
 if w:send[i:i+n]+=w*y
def hz(m):return 440*2**((m-69)/12)
sin=np.sin;ex=np.exp;pi=np.pi*2
def env(t,a,s,r):return np.minimum(t/a,1)*ex(-np.maximum(0,t-s)/r)
def bell(b,m,v,p=0):
 t=tm(2.6);x=pi*t*hz(m)
 y=sin(x+2.8*ex(-t*17)*sin(x*2.003))+.36*sin(x*1.002)+.15*sin(x*3.01)*ex(-6*t)
 put(b,y*env(t,.003,0,.38),v,p,band,.63)
def saw(x):return 2*(x%1)-1
def stack(b,m,l,v,lead=False):
 s=l*B;t=tm(s+(.21 if lead else .7));f=hz(m)
 ph=f*t+(.002*f*sin(pi*5.3*t)*np.minimum(t*3,1)/5.3 if lead else 0)
 for j in [-1,1]:
  y=sum(saw(ph*(1+j*k)+rng.random()) for k in [.001,.005,.010])
  y=filt(y,5100 if lead else 1800)
  y=y*.62+sin(pi*ph)*.72 if lead else y
  put(b,y*env(t,.012 if lead else .09,s,.044 if lead else .14),v,j*.6,band,.32)
def bass(b,m,l,v):
 t=tm(l*B);x=pi*t*hz(m)
 y=sin(x)+.25*sin(x*2)+.17*sin(x*3)
 z=np.tanh(2.4*(saw(x/pi*2)+saw(x/pi*2.014+.25)))
 put(b,(y+.29*filt(z,860))*np.minimum(1,t*140)*np.minimum(1,(t[-1]-t)*65),v)
t=tm(.44);kick=np.tanh(1.65*sin(pi*(46*t+2.55*(1-ex(-t*39))+.44*(1-ex(-t*330))))*ex(-t*9))+.12*noise(t)*ex(-280*t)
def K(b):
 put(b,kick,.84,0,dry);i=round(b*R*B)
 duck[i:i+len(t)]=np.minimum(duck[i:i+len(t)],.08+.92*(1-ex(-np.maximum(0,t-.042)*12))**2)
u=tm(.48)
sn=.69*sin(pi*(181*u+.96*(1-ex(-u*94))))*ex(-u*24)+filt(noise(u),[990,12400],'band')*(ex(-u*13)+.5*ex(-abs(u-.016)*260))
def S(b,v=.46):put(b,sn,v,0,dry,.23)
def hat(b,v,o=False):
 h=tm(.34 if o else .09);put(b,filt(noise(h),8500,'high')*ex(-h*(18 if o else 66)),v,rng.uniform(-.55,.55),dry,.09)
ch=[(26,[54,57,61,64]),(33,[52,57,61,68]),(28,[52,56,59,66]),(30,[49,54,57,64]),(26,[50,57,61,66]),(33,[52,57,61,64]),(30,[49,54,57,68]),(28,[52,56,59,66])]
mel=[[(0,73,1.4),(1.5,76,.46),(2,78,1.7)],[(0,76,.7),(.75,73,.65),(1.5,69,1.3),(3,71,.45),(3.5,73,.43)],[(0,71,1.38),(1.5,68,.44),(2,66,.9),(3,68,.87)],[(0,69,2.35),(2.5,71,.42),(3,73,.42),(3.5,76,.4)],[(0,78,1.4),(1.5,81,1.3),(3,80,.86)],[(0,76,1.36),(1.5,73,.45),(2,69,1.76)],[(0,73,.65),(.75,71,.62),(1.5,69,.92),(2.5,66,1.35)],[(0,68,1.38),(1.5,71,.9),(2.5,76,.46),(3,73,.88)]]
for bar in range(60):
 b=bar*4;j=bar%8;root,c=ch[j];drop=16<=bar<32 or 40<=bar<56
 build=8<=bar<16 or 36<=bar<40
 end=bar in (15,31,39,55)
 if bar>=56:root,c=ch[3]
 if bar>=57:break
 for m in c:
  stack(b,m,2 if end else 4,.049 if drop else .035)
  if drop:stack(b,m-12,2 if end else 3.8,.035)
 if drop:
  for k,l in [(0,1.4),(1.5,.45),(2,.7),(2.75,.68),(3.5,.45)]:
   if not end or k<2:bass(b+k,root+12*(k==2.75),l,.37)
 elif bar>=4 or bar==0:bass(b,root,2 if end else 3.96,.195 if build else .132)
 for i in range(8):
  if end and i>=4:break
  m=c[[0,2,1,3,2,1,3,2][i]]+12
  if bar<56 and (bar>=4 or i%3==0):bell(b+i*.5,m,.046 if drop else .079,(-1)**i*.54)
 for k,m,l in (mel[j] if bar<56 else [(0,66,2)]):
  if end and k>=2:continue
  if drop:
   stack(b+k,m,l,.132,True)
   if bar>=40 or 24<=bar<31:stack(b+k,m-12,l,.075,True)
   bell(b+k,m+12,.055)
  elif bar<8 or bar>=32 or bar>=12:bell(b+k,m-(12 if 32<=bar<36 else 0),.16)
 if drop or build:
  fast=bar>=40 or 24<=bar<32
  ks=([0,1.5,2.5] if j%2==0 else [0,.75,2,2.75]) if fast else [0,1.5,3.25] if j%2 else [0,.75,3]
  for k in ks if drop else [0,2]:
   if not end or k<2:K(b+k)
  for k in ([1,3] if fast else [2]):
   if not end or k<=2:S(b+k)
  for i in range(16):
   if end and i>8:break
   if i%2==0 or fast or j%2 and i>11:hat(b+i*.25,.087 if i%4==2 else .053 if i%2==0 else .032,i%4==2)
  if build and j>=4:
   for i in range(2**(j-3)):
    k=i*4/2**(j-3)
    if j!=7 or k<3:S(b+k,.085+.055*(j-4)+.024*k)
  if j in (3,7) and drop:
   for i in range(4):S(b+3+i/4,.13+i*.06)
for bar in [8,16,24,32,40,48,56]:
 b=bar*4
 for p in [-.6,.6]:
  a=tm(3.2);put(b-8,filt(noise(a),[1200,8500],'band')*(a/3.2)**3,.104,p,band,.2)
  put(b,filt(noise(a),4800,'high')*ex(-a*1.85),.113,p,dry,.33)
 if bar in [32,56]:K(b)
for i in range(2):
 a=tm(3);ir=filt(noise(a),[300,6900],'band')*ex(-a*2.55)*(1-ex(-a*60))
 band[:,i]+=signal.fftconvolve(send[:,i],ir/np.linalg.norm(ir))[:N]*.66
 for j in range(1,5):
  k=round(R*B*.75*j);band[k:,i]+=send[:-k,(i+j)%2]*.57**j
x=filt(dry+band*duck[:,None],26,'high')
x=np.tanh(x*1.12)*.84
x[-3*R:]*=np.linspace(1,0,3*R)[:,None]**1.4
print([round(np.mean(y*y)**.5,3) for y in np.split(x,15)])
wavfile.write('UMBRA.wav',R,x.astype('float32'))
