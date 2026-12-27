"""All effects, ambience and music are synthesised here from scratch: no samples, no licences needed. Dialogue: Kokoro TTS (Apache-2.0)."""
import numpy as np, soundfile as sf, os
from scipy.signal import butter,sosfilt,resample_poly
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); SR=48000; FPS=24; DUR=625/FPS; N=int(DUR*SR); r=np.random.default_rng(3)
def bp(x,a,b,o=2): return sosfilt(butter(o,[a,b],'band',fs=SR,output='sos'),x)
def lp(x,a): return sosfilt(butter(2,a,'low',fs=SR,output='sos'),x)
bus={k:np.zeros((N+SR*3,2)) for k in('voice','fx','amb','music')}
def put(b,x,t,g=1.,pan=0.):
    i=int(t*SR); x=x*g; l,rr=np.cos((pan+1)*np.pi/4)*1.414,np.sin((pan+1)*np.pi/4)*1.414; e=min(len(x),len(bus[b])-i); bus[b][i:i+e,0]+=x[:e]*l; bus[b][i:i+e,1]+=x[:e]*rr
T=lambda d:np.arange(int(d*SR))/SR
def nose():  # rising rubbery creak + tiny ding at full length
    t=T(.75); f=170*2**(1.5*np.clip(t/.55,0,1)**.8)*(1+.03*np.sin(2*np.pi*17*t)); p=2*np.pi*np.cumsum(f)/SR; x=(np.sin(p)+.5*np.sin(2*p)+.25*np.sin(3*p))*np.exp(-((t-.32)/.26)**4)*(.75+.25*np.sin(2*np.pi*34*t)); d=np.zeros_like(t); q=t[t>=.55]-.55; d[t>=.55]=(np.sin(2*np.pi*1760*q)+.4*np.sin(2*np.pi*3520*q))*np.exp(-q*16)*.35; return x*.5+d
def step(k): t=T(.16); return (bp(r.normal(0,1,len(t)),300,2600)*np.exp(-t*48)*.6+np.sin(2*np.pi*(92-8*k)*t)*np.exp(-t*38)*.6)
CUES=dict(y1=112,m1=181,y2=310,m2=349,y3=436,m3=485); PAN=dict(y=-.18,m=.18)
for n,f in CUES.items():
    a,s=sf.read(f'{ROOT}/audio/dialogue/{n}.wav'); a=resample_poly(a,SR//1000,s//1000); a=sosfilt(butter(2,85,'high',fs=SR,output='sos'),a); a=a/np.sqrt((a[np.abs(a)>.02]**2).mean())*.13; put('voice',np.tanh(a*1.3)/1.15,f/FPS,1,PAN[n[0]])
for f in(217,404): put('fx',nose(),f/FPS,.42,.15)
for i in range(6): put('fx',step(i%2),(7+13*i-4)/FPS,.30,-.7+.11*i)
for i in range(9): put('fx',step(i%2),(5+12.5*i)/FPS,.10,.8-.05*i)
for i in range(8): put('fx',step(i%2),(3+13*i)/FPS,.08,-.6-.04*i)
def clink(f): t=T(.35); return sum(np.sin(2*np.pi*f*m*t)*np.exp(-t*(20+9*m))/m for m in(1,2.7,4.3))
for tt,fr,p in((1.9,2100,.5),(6.4,2500,.6),(9.6,1900,.5),(12.9,2300,-.3),(17.8,2650,.4),(20.9,2000,.6)): put('fx',clink(fr),tt,.045,p)
# ambience: night air, crickets, simmering broth, wordless crowd murmur
t=T(DUR+2); air=lp(r.normal(0,1,len(t)),420)*.05*(1+.3*np.sin(t*.7)); put('amb',air,0)
cr=np.sin(2*np.pi*4300*t)*(np.sin(2*np.pi*31*t)>0)*(np.sin(2*np.pi*1.35*t)>.35); put('amb',lp(cr,6000),0,.0085,-.6); put('amb',np.roll(lp(cr,6000),SR//3),0,.006,.7)
bub=np.zeros(len(t))
for k in r.uniform(0,DUR,330): i=int(k*SR); q=T(.05); f0=r.uniform(260,620); e=min(len(q),len(bub)-i); bub[i:i+e]+=(np.sin(2*np.pi*(f0+f0*7*q)*q)*np.exp(-q*70)*r.uniform(.2,1))[:e]
put('amb',lp(bub,1800),0,.030,.25)
for v in range(6):   # murmur: formant-filtered pulses, deliberately unintelligible
    f0=r.uniform(95,210); pit=f0*(1+.10*np.sin(2*np.pi*r.uniform(.3,.8)*t+v)+.04*np.sin(2*np.pi*2.3*t+v*2)); src=((np.cumsum(pit)/SR)%1)*2-1; m=bp(src,350,800)+.6*bp(src,1000,1700); syl=np.clip(np.sin(2*np.pi*r.uniform(2.6,3.9)*t+v*1.7),0,1)*(np.sin(2*np.pi*r.uniform(.09,.17)*t+v*2.1)>-.1); put('amb',lp(m*lp(syl,12),1900),0,.028,r.uniform(-.9,.9))
# music: sparse plucked waltz, ducks under dialogue
def pluck(f,d=1.6): t=T(d); return (np.sin(2*np.pi*f*t)+.45*np.sin(4*np.pi*f*t)*np.exp(-t*5)+.2*np.sin(6*np.pi*f*t)*np.exp(-t*9))*np.exp(-t*3.2)*np.clip(t*300,0,1)
A=lambda n:440*2**((n-69)/12); ch=[(45,57,60,64),(50,57,62,65),(52,56,59,64),(45,57,60,64),(41,57,60,65),(43,55,59,62),(48,55,60,64),(52,56,59,64)]; bt=.46
def bars(t0,n,g,mel=()):
    for b in range(n):
        c=ch[b%8]; put('music',pluck(A(c[0]),2.2),t0+b*3*bt,g,-.1)
        for k in(1,2): [put('music',pluck(A(x),.9),t0+(b*3+k)*bt+j*.012,g*.42,.2) for j,x in enumerate(c[1:])]
    for q,nn in mel: put('music',pluck(A(nn)),t0+q*bt,g*.8,.1)
bars(.1,3,.085,[(0,76),(1.5,77),(2,76),(3,74),(5,72),(6,71)]); put('music',pluck(A(40),3),216/FPS,.07); bars(11.6,2,.045); put('music',pluck(A(40),3),403/FPS,.07); bars(19.7,4,.075,[(0,72),(2,74),(3,76),(5,77),(6,76),(8,71),(9,69),(9.5,76),(10,81)])
v=np.abs(bus['voice']).max(1); env=np.convolve(v,np.ones(SR//4)/(SR//4),'same'); duck=1-.55*np.clip(env/.03,0,1)[:,None]
M=bus['voice']*1.35+bus['fx']+bus['amb']*(1-.35*(1-duck)/.55)+bus['music']*duck
rv=np.zeros_like(M); 
for d,g in((.031,.12),(.047,.09),(.071,.06),(.103,.035)): k=int(d*SR); rv[k:]+=(bus['voice']+bus['fx'])[:-k]*g
M=(M+rv)[:N]; fade=np.clip(np.minimum(np.arange(N)/(.4*SR),(N-np.arange(N))/(1.1*SR)),0,1)[:,None]; M=M*fade; M=M/np.abs(M).max()*.89; sf.write(ROOT+'/audio/mix.wav',M,SR); print('mix',round(DUR,2),{k:round(float(np.sqrt((b**2).mean())),4) for k,b in bus.items()})
