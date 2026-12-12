import numpy as np
from scipy import signal
from scipy.io.wavfile import write
R=48000
rng=np.random.default_rng(306)
N=28*R
out=np.zeros((N,2))
tau=np.pi*2
sin=lambda x:np.sin(tau*x)
def time(d):return np.arange(int(R*d))/R
def note(k):return 440*2**((k-69)/12)
def put(s,x,p=0):
 i=int(R*s); n=min(len(x),N-i)
 if n>0:out[i:i+n]+=x[:n,None]*np.sqrt([1-p,1+p])
def noise(t,f):
 y=signal.sosfilt(signal.butter(3,f,fs=R,btype='band',output='sos'),rng.normal(size=len(t)))
 return y/np.std(y)
def bell(s,k,vol,p):
 t=time(5);f=note(k);x=0
 for h,a in [(1,1),(2.003,.39),(3.01,.16),(4.13,.07),(5.4,.04),(7.19,.025)]:
  x+=a*sin(f*h*t+.002*sin(4*t))*np.exp(-t*(1.2+h*.42))
 put(s,x*vol*(1-np.exp(-120*t)),p)
def swell(s,d,f,v):
 t=time(d)
 for p in [-.88,.88]:
  x=noise(t,f)*np.sin(np.pi*t/d)**2
  put(s,x*v,p)
def boom(s,v,k=26):
 t=time(3);f=note(k)
 x=f*t-2.9*np.exp(-t*22)-.45*np.exp(-120*t)
 put(s,v*(1-np.exp(-t*400))*(np.exp(-t*2.55)*(sin(x)+.32*sin(2*x)+.11*sin(3*x))+.37*noise(t,[50,195])*np.exp(-7*t)+.1*noise(t,[350,5600])*np.exp(-35*t)))
def choir(s,d,keys,vol):
 t=time(d+.75)
 env=np.clip(t/.53,0,1)*np.clip((d+.75-t)/.99,0,1)
 for j,k in enumerate(keys):
  for p in [-.76,.76]:
   f=note(k)*(1+rng.uniform(-.003,.003))
   ph=t*f+rng.uniform()+.008*sin(4.4*t+rng.random())+.08*sin(.31*t+rng.random())
   x=sum(sin(ph*h+rng.random())/(h**1.45) for h in range(1,10))
   put(s,vol*x*env*(.87+.13*sin(.54*t+rng.random())),p)
for i in range(4):
 swell(i*3.4,6.6,[90,1200],.019)
 swell(i*3.4+.8,4.8,[1200,7000],.005)
for s,d,ch,v in [(0,4,[26,38,45,52],.045),(4,4,[22,34,41,50,57],.056),(8,2,[24,36,43,52,55],.062),(10,2,[26,38,45,53,57],.072),(12,2,[22,34,41,50,57],.068),(14,1.6,[24,36,43,52,62],.069),(16,2,[26,38,45,53,57,64],.105),(18,2,[22,34,41,50,57,65],.092),(20,2,[29,41,48,57,60,67],.083),(22,2,[24,36,43,52,55,62],.073),(24,3,[26,38,45,52,57],.045)]:
 choir(s,d,ch,v)
for s,k in [(.42,74),(1.92,81),(3,76),(4,65),(5.5,69),(6.5,76),(8,67),(9,72),(10.5,81),(11.25,77),(12,74),(16,86),(17.5,81),(18,77),(19,74),(20,81),(21.5,79),(22,76),(24,74),(25.5,81),(26,76)]:
 bell(s,k,.105 if s<24 else .065,.32*sin(.23*s))
for i in range(64):
 s=8+i*.25
 if 15.35<s<16:continue
 k=[[48,55,62,64],[50,57,64,65],[46,53,60,62],[48,55,60,64],[50,57,64,65],[46,53,60,62],[53,60,65,69],[48,55,62,64]][i//8][i%4]
 bell(s,k,.043+.022*(i%4==0),.55*sin(i*.19))
for s,v in [(0,.35),(4,.59),(6,.24),(8,.44),(9,.35),(10.5,.85),(12,.6),(13,.37),(14,.48),(14.75,.31),(15,.33),(16,1.05),(17.5,.38),(18,.63),(20,.71),(21.5,.37),(22,.57),(24,.42)]:boom(s,v)
for s in [4,9,10.5,12,16,20,24]:
 swell(s-1.55,2.6,[130,1800],.048)
 swell(s-.23,1.45,[2600,10000],.011)
for s,d in [(7,3.5),(12,3.95)]:
 t=time(d)
 for j in range(5):put(s,.027*(t/d)**3*sin((75*2**j)*d*(2**(t/d)-1)/np.log(2)),.35*(-1)**j)
t=time(28)
out*=np.interp(t,[0,.04,15.49,15.82,15.985,16,28],[0,1,1,.02,.02,1,1])[:,None]
for i in range(2):
 u=time(3.5);ir=rng.normal(size=len(u))*np.exp(-u*2.35)*np.clip((u-.035)*50,0,1)
 ir=signal.sosfilt(signal.butter(2,[180,6800],fs=R,btype='band',output='sos'),ir)
 out[:,i]+=.38*signal.fftconvolve(out[:,i],ir/np.linalg.norm(ir))[:N]
out=np.tanh(out*1.65)*np.clip((28-t)/1.65,0,1)[:,None]
write('preview/score.wav',R,(out*29400).astype(np.int16))
