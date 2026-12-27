"""Sound for the whole film: approved voices + synthesised effects, ambience and music (all made here, no samples)."""
import json,os,numpy as np,soundfile as sf
from scipy.signal import butter,sosfilt,resample_poly
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); SR=48000; r=np.random.default_rng(8)
T=lambda d:np.arange(int(d*SR))/SR
def bp(x,a,b,o=2): return sosfilt(butter(o,[a,b],'band',fs=SR,output='sos'),x)
def lp(x,a): return sosfilt(butter(2,a,'low',fs=SR,output='sos'),x)
def hp(x,a): return sosfilt(butter(2,a,'high',fs=SR,output='sos'),x)
N=lambda t:r.normal(0,1,len(t))
def nose():
    t=T(.75); f=170*2**(1.5*np.clip(t/.55,0,1)**.8)*(1+.03*np.sin(2*np.pi*17*t)); p=2*np.pi*np.cumsum(f)/SR; x=(np.sin(p)+.5*np.sin(2*p)+.25*np.sin(3*p))*np.exp(-((t-.32)/.26)**4)*(.75+.25*np.sin(2*np.pi*34*t)); d=np.zeros_like(t); q=t[t>=.55]-.55; d[t>=.55]=(np.sin(2*np.pi*1760*q)+.4*np.sin(2*np.pi*3520*q))*np.exp(-q*16)*.35; return (x*.5+d)*.42
def bell(f,d,k=3.,h=(1,2.01,2.98,4.2)): t=T(d); return sum(np.sin(2*np.pi*f*m*t)*np.exp(-t*k*(1+.6*i))/(i+1) for i,m in enumerate(h))
def medicine():
    t=T(2.2); x=sum(np.pad(bell(f,1.1,5)*.13,(int(SR*.11*i),0))[:len(t)] if len(np.pad(bell(f,1.1,5),(int(SR*.11*i),0)))>=len(t) else np.pad(bell(f,1.1,5)*.13,(int(SR*.11*i),len(t)-int(SR*.11*i)-int(1.1*SR))) for i,f in enumerate((1568,1319,1175,988,784,659,523))); f=900*2**(-1.6*np.clip(t/1.6,0,1)); return x+.10*np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-((t-.8)/.7)**4)
def knock(): t=T(.18); return (np.sin(2*np.pi*165*t)*np.exp(-t*42)+bp(N(t),500,2400)*np.exp(-t*90)*.6)*.5
def splash(): t=T(.8); return bp(N(t),500,5200)*np.exp(-t*6.5)*np.clip(t*60,0,1)*.32+lp(N(t),380)*np.exp(-t*9)*.5
def rope(): t=T(1.); return bp(N(t),700,2100)*(np.sin(2*np.pi*11*t)>.2)*np.exp(-t*2.2)*.13
def creak(): t=T(.42); f=310+130*np.sin(np.pi*t/.42); return lp((np.cumsum(f)/SR%1*2-1)*(np.sin(2*np.pi*38*t)>0),1500)*np.sin(np.pi*t/.42)*.10
def thud(): t=T(.3); return np.sin(2*np.pi*(70+50*np.exp(-t*30))*t)*np.exp(-t*15)*.6+lp(N(t),700)*np.exp(-t*40)*.4
def bonk(): t=T(.5); return (np.sin(2*np.pi*310*t)+.5*np.sin(2*np.pi*497*t))*np.exp(-t*13)*.42
def smash(): t=T(.9); return sum(np.pad(bell(f,.4,18)*.10,(int(SR*q),int(.9*SR)-int(.4*SR)-int(SR*q))) for q,f in zip(r.uniform(0,.42,14),r.uniform(1500,5200,14)))+hp(N(t),1800)*np.exp(-t*24)*.35
def crash(): t=T(.7); return sum(np.pad(thud()*.6,(int(SR*q),int(.7*SR)-int(.3*SR)-int(SR*q))) for q in(0,.10,.21))+bp(N(t),300,1800)*np.exp(-t*12)*.12
def whoosh(): t=T(1.5); return bp(N(t),180,900)*np.sin(np.pi*t/1.5)**2*.30
def gulp(): t=T(.24); return np.sin(2*np.pi*np.cumsum(170+190*np.sin(np.pi*t/.24)**2)/SR)*np.sin(np.pi*t/.24)*.30
def clink(): return bell(2250,.4,14,(1,2.7,4.3))*.14
def shimmer(): t=T(2.4); return sum(np.sin(2*np.pi*f*t+p)*np.sin(np.pi*t/2.4)*(.6+.4*np.sin(2*np.pi*v*t)) for f,p,v in((1318,0,3),(1568,1,4),(1976,2,5),(2637,3,3.6)))*.022
def mystery(): t=T(1.8); return sum(np.sin(2*np.pi*f*t)*np.exp(-t*1.4)*np.clip(t*14,0,1) for f in(220,277,330,466))*.065
def splat(): t=T(.3); return bp(N(t),250,1900)*np.exp(-t*26)*.5+np.sin(2*np.pi*120*t)*np.exp(-t*30)*.4
def drip(): t=T(.14); return np.sin(2*np.pi*np.cumsum(900+1500*t/.14)/SR)*np.exp(-t*30)*.20
def tremble(): t=T(2.1); return (np.cumsum(190+26*np.sin(2*np.pi*13*t))/SR%1*2-1)*lp(np.ones_like(t),40)*(np.sin(2*np.pi*13*t)>0)*np.sin(np.pi*t/2.1)*.06
def birds():
    t=T(4.5); x=np.zeros_like(t)
    for q in np.sort(r.uniform(0,4.1,15)): d=T(.13); b=r.uniform(2500,4200); c=np.sin(2*np.pi*np.cumsum(b+900*np.sin(2*np.pi*r.uniform(7,15)*d))/SR)*np.sin(np.pi*d/.13); i=int(q*SR); x[i:i+len(d)]+=c*r.uniform(.02,.07)
    return x
def dog():
    t=T(.9); x=np.zeros_like(t)
    for q in(0,.28,.62): d=T(.17); c=lp((np.cumsum(520*np.exp(-d*5))/SR%1*2-1)+.5*N(d),1700)*np.sin(np.pi*d/.17)**.6; i=int(q*SR); x[i:i+len(d)]+=c*.16
    return x
def singing():   # gloriously off key
    t=T(2.15); no=[220,262,247,311,233]; f=np.interp(t,np.linspace(0,2.15,len(no)*2),np.repeat(no,2))*(1+.035*np.sin(2*np.pi*5.8*t)); s_=np.cumsum(f)/SR%1*2-1; return (bp(s_,500,900)+.8*bp(s_,900,1300)+.3*bp(s_,2200,2900))*np.sin(np.pi*np.clip(t/2.15,0,1))**.4*.42
def sigh(): t=T(1.); return bp(N(t),350,1300)*np.sin(np.pi*t)**2*.10
def slide(): t=T(.7); return bp(N(t),300,1500)*np.sin(np.pi*t/.7)*.11
def warm(): t=T(3.); return sum(np.sin(2*np.pi*f*t)*np.sin(np.pi*t/3)*.035 for f in(262,330,392,523))
def evening_bell(): return bell(523,3.2,1.3)*.10
def step(k): t=T(.16); return (bp(N(t),300,2600)*np.exp(-t*48)*.6+np.sin(2*np.pi*(92-8*k)*t)*np.exp(-t*38)*.6)
FX=dict(nose=nose,medicine=medicine,knock=knock,splash=splash,rope=rope,creak=creak,thud=thud,bonk=bonk,smash=smash,crash=crash,whoosh=whoosh,gulp=gulp,clink=clink,shimmer=shimmer,mystery=mystery,splat=splat,drip=drip,tremble=tremble,birds=birds,dog=dog,singing=singing,sigh=sigh,slide=slide,warm=warm,evening_bell=evening_bell)
def pluck(f,d=1.6): t=T(d); return (np.sin(2*np.pi*f*t)+.45*np.sin(4*np.pi*f*t)*np.exp(-t*5)+.2*np.sin(6*np.pi*f*t)*np.exp(-t*9))*np.exp(-t*3.2)*np.clip(t*300,0,1)
A=lambda n:440*2**((n-69)/12)
MIN=[(45,57,60,64),(50,57,62,65),(52,56,59,64),(45,57,60,64),(41,57,60,65),(43,55,59,62),(48,55,60,64),(52,56,59,64)]; MAJ=[(48,55,60,64),(45,57,60,64),(41,57,60,65),(43,55,59,62),(48,55,60,64),(40,55,59,64),(41,57,60,65),(43,55,59,62)]
#            mode, seconds per beat, level, bars from the start (None = whole scene), bars at the end
MUSIC={'1':(MIN,.46,.055,7,0),'2':(MIN,.62,.035,4,2),'3':(MAJ,.44,.032,3,2),'4':(MAJ,.36,.040,None,0),'5a':(MIN,.55,.030,4,0),'5b':(MAJ,.40,.038,None,0),'5c':(MIN,.44,.034,None,0),'5d':(MIN,.80,.034,None,0),'6a':(MIN,.60,.036,4,2),'6b':(MAJ,.72,.040,None,0),'7a':(MAJ,.58,.042,None,0),'7b':(MAJ,.50,.030,3,2),'8':(MAJ,.46,.032,3,3),'9':(MAJ,.50,.042,None,0)}
def scene_mix(sid):
    I=json.load(open(f'{ROOT}/scenes/scene_{sid}.json')); D=(I['end']-1)/24; n=int(D*SR); B={k:np.zeros((n+SR*5,2)) for k in('voice','fx','amb','music')}; dl={k:v['who'] for k,v in json.load(open(ROOT+'/audio/film_dialogue/lines.json')).items()}
    def put(b,x,t,g=1.,pan=0.):
        i=max(0,int(t*SR)); e=min(len(x),len(B[b])-i)
        if e>0: B[b][i:i+e,0]+=x[:e]*g*np.cos((pan+1)*np.pi/4)*1.414; B[b][i:i+e,1]+=x[:e]*g*np.sin((pan+1)*np.pi/4)*1.414
    for lid,_,t in I['lines']:
        a,s=sf.read(f'{ROOT}/audio/film_dialogue/{lid}_{dl[lid]}.wav'); a=resample_poly(a,SR//1000,s//1000); a=hp(a,85); a=a/np.sqrt((a[np.abs(a)>.02]**2).mean())*.13; put('voice',np.tanh(a*1.3)/1.15,t)
    for nm,t,g,p in I['cues']:
        if nm in FX: put('fx',FX[nm](),t,g,p)
    for t,g in I.get('steps',[]): put('fx',step(int(t*3)%2),t,g)
    t=T(D+4); inside=sid in('5d','6b','7a'); air=lp(N(t),420)*(.018 if inside else .042)*(1+.3*np.sin(t*.7)); put('amb',air,0)
    if I['light'] in('night','evening'):
        cr=lp(np.sin(2*np.pi*4300*t)*(np.sin(2*np.pi*31*t)>0)*(np.sin(2*np.pi*1.35*t)>.35),6000); put('amb',cr,0,.003 if inside else .008,-.6); put('amb',np.roll(cr,SR//3),0,.002 if inside else .006,.7)
    elif not inside:
        for q in np.arange(1,D,5.5): put('amb',birds(),q,.45,r.uniform(-.7,.7))
    if sid=='5d': put('amb',bp(N(t),900,6500),0,.030); put('amb',lp(N(t),300),0,.05)
    if sid in('1','5b','5c','9','4','3'):
        for v in range(5):
            f0=r.uniform(95,210); pit=f0*(1+.10*np.sin(2*np.pi*r.uniform(.3,.8)*t+v)+.04*np.sin(2*np.pi*2.3*t+v*2)); src=(np.cumsum(pit)/SR%1)*2-1; m=bp(src,350,800)+.6*bp(src,1000,1700); syl=np.clip(np.sin(2*np.pi*r.uniform(2.6,3.9)*t+v*1.7),0,1)*(np.sin(2*np.pi*r.uniform(.09,.17)*t+v*2.1)>-.1); put('amb',lp(m*lp(syl,12),1900),0,.022 if sid in('1','5c','9') else .010,r.uniform(-.9,.9))
    ch,bt,g,nb,ne=MUSIC[sid]
    def bars(t0,k,sh=0):
        for b in range(k):
            c=ch[(b+sh)%8]; put('music',pluck(A(c[0]),2.2),t0+b*3*bt,g,-.1)
            for q in(1,2): [put('music',pluck(A(x),.9),t0+(b*3+q)*bt+j*.012,g*.42,.2) for j,x in enumerate(c[1:])]
            if b%2==0: put('music',pluck(A(c[3]+12)),t0+b*3*bt,g*.7,.1); put('music',pluck(A(c[2]+12)),t0+(b*3+1.5)*bt,g*.55,.1)
    whole=int((D-1.0)//(3*bt)); bars(.15,whole if nb is None else min(nb,whole))
    if ne: bars(max(0,D-ne*3*bt-.2),ne,4)
    v=np.abs(B['voice']).max(1); env=np.convolve(v,np.ones(SR//4)/(SR//4),'same'); duck=1-.55*np.clip(env/.03,0,1)[:,None]; M=B['voice']*1.35+B['fx']+B['amb']*(.65+.35*duck)+B['music']*duck; dry=B['voice']+B['fx']*.7; rv=np.zeros_like(M)
    for d,q in (((.013,.16),(.021,.12),(.034,.07)) if inside else ((.031,.12),(.047,.09),(.071,.06),(.103,.035))): k=int(d*SR); rv[k:]+=dry[:-k]*q
    M=(M+rv)[:n]; fd=int(.12*SR); M[:fd]*=np.linspace(0,1,fd)[:,None]; M[-fd:]*=np.linspace(1,0,fd)[:,None]; return M
