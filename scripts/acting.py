"""Performance library: lip-sync from the recorded lines, gestures, listening, looking, walking. Used by every scene."""
import json,math,re,os,numpy as np,soundfile as sf
from mathutils import Vector
import char; from char import K,bone,lids,look,brows,blink,tell_lie,medicine
import npc
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); FPS=24
LINES=json.load(open(ROOT+'/audio/film_dialogue/lines.json'))
VIS={**{c:(.55,.25,0,0) for c in 'aɑæʌɐ'},**{c:(.30,.65,0,0) for c in 'ɛeiɪ'},**{c:(.34,0,.85,0) for c in 'oʊuɔ'},'w':(.10,0,1.,0),'ə':(.28,.15,0,0),'m':(0,0,0,.9),'b':(0,0,0,.9),'p':(0,0,0,.9),'f':(.06,.2,0,.3),'v':(.06,.2,0,.3),'h':(.25,.1,0,0),'ɹ':(.15,0,.45,0)}
def lipsync(C,lid,f0):
    L=LINES[lid]; a,sr=sf.read(f'{ROOT}/audio/film_dialogue/{lid}_{L["who"]}.wav'); hop=sr//100
    e=np.array([np.sqrt((a[i:i+hop]**2).mean()) for i in range(0,len(a)-hop,hop)]); e=np.convolve(e,np.ones(5)/5,'same'); on=e>.035*e.max()/.6
    ch=[c for c in re.split(r'[.,?!:;]+',L['ph']) if c.strip()]; seg=[]; i=0
    while i<len(on):
        if on[i]:
            j=i
            while j<len(on) and on[j:j+7].any(): j+=1
            if j-i>6: seg.append([i/100,j/100])
            i=j
        i+=1
    while len(seg)>len(ch): g=[seg[q+1][0]-seg[q][1] for q in range(len(seg)-1)]; q=int(np.argmin(g)); seg[q:q+2]=[[seg[q][0],seg[q+1][1]]]
    if len(seg)<len(ch): seg=[[seg[0][0],seg[-1][1]]]; ch=[' '.join(ch)]
    beats=[]
    for (t0,t1),p in zip(seg,ch):
        ps=[c for c in p if c.isalpha() or c in 'ɑɹɪʊəɛæʌɔɐˈ']; st=[]; q=[]
        for c in ps:
            if c=='ˈ': st.append(len(q)); continue
            q.append(c)
        wt=np.array([1.7 if c in 'aɑæʌɐɛeiɪoʊuɔə' else .8 for c in q]); T=t0+(t1-t0)*(np.cumsum(wt)-wt/2)/wt.sum(); beats+=[f0+T[min(x,len(T)-1)]*FPS for x in st]
        for k in('jaw_open','wide','round','press'): K(C,k,f0+t0*FPS-2,0)
        for c,t in zip(q,T):
            j,wd,ro,pr=VIS.get(c,(.14,.25,0,0)); em=e[min(len(e)-1,int(t*100))]/e.max(); g=.6+.55*min(1,em*1.3); f=f0+t*FPS
            K(C,'jaw_open',f,j*g); K(C,'wide',f,wd*.8); K(C,'round',f,ro*.9); K(C,'press',f,pr)
        for k in('jaw_open','wide','round','press'): K(C,k,f0+t1*FPS+2.5,0)
    return f0+L['dur']*FPS,beats
ARMS={ # (upper fwd, upper twist, upper side) , forearm, hand   for the LEFT arm; mirrored for the right
 'rest':((4,0,-11),(18,0,0),(5,0,0)),'open':((24,0,-4),(74,0,-20),(-24,0,0)),'shrug':((20,0,10),(96,0,-32),(-42,0,0)),'point':((58,0,-6),(28,0,0),(0,0,0)),'chest':((8,0,-4),(112,0,30),(8,0,0)),'hip':((-14,0,-30),(74,0,46),(0,0,0)),
 'palm':((30,0,-2),(58,0,-8),(-34,0,0)),'drink':((58,0,2),(124,0,20),(-6,0,0)),'both':((30,0,8),(66,0,26),(-20,0,0)),'reach':((66,0,-4),(20,0,0),(0,0,0)),'nose':((62,0,8),(118,0,30),(0,0,0)),'chin':((34,0,2),(128,0,22),(10,0,0)),'up':((104,0,-14),(44,0,0),(-10,0,0)),'fold':((22,0,2),(92,0,46),(0,0,0)),'behind':((-30,0,-10),(46,0,30),(0,0,0)),'carry':((14,0,-7),(20,0,8),(0,0,0)),'knock':((62,0,2),(74,0,6),(0,0,0))}
def arm(C,f,name,side='L',k=1.):
    u,a,h=ARMS[name]; r=ARMS['rest']; g=1 if side=='L' else -1; m=lambda v,b:[b[0]+(v[0]-b[0])*k,g*(b[1]+(v[1]-b[1])*k),g*(b[2]+(v[2]-b[2])*k)]
    bone(C,f'uparm.{side}',f,m(u,r[0])); bone(C,f'forearm.{side}',f,m(a,r[1])); bone(C,f'hand.{side}',f,m(h,r[2]))
def bearing(C,f,p):
    """yaw (deg) from where the body faces to point p at frame f"""
    d=Vector(p)-C.pos(f); a=math.degrees(math.atan2(d.y,d.x))+90-C.rz(f); return (a+180)%360-180
class Actor:
    """wraps a character with remembered placement and a tidy pose timeline"""
    def __init__(s,C,seed,amp=1.):
        s.C=C; s.rng=np.random.default_rng(seed); s.track=[]; s.steps=[]; s.rx=0; s.amp=amp; s.h=(0,0,0); s.mood={}; s.seated=False; s.eyes=(0,0); s.n=C.name
        C.pos=s.pos; C.rz=s.rz; s.look_at=None; s.busy={'L':0,'R':0}
    def pos(s,f):
        t=s.track
        for (a,p,_),(b,q,_) in zip(t,t[1:]):
            if a<=f<=b: return Vector(p).lerp(Vector(q),(f-a)/max(1e-6,b-a))
        return Vector(t[0][1] if f<t[0][0] else t[-1][1])
    def rz(s,f):
        t=[x for x in s.track if x[0]<=f] or s.track[:1]; return t[-1][2]
    def place(s,f,x,y,rz,z=0.):
        """put the actor somewhere (a cut): it stays put until then instead of gliding there"""
        if s.track and f-s.track[-1][0]>1: p=s.pos(f-1); s._place(f-1,p.x,p.y,s.track[-1][2],p.z)
        s._place(f,x,y,rz,z)
    def _place(s,f,x,y,rz,z=0.):
        r=s.C.rig; r.location=(x,y,z); r.rotation_euler=(math.radians(s.rx),0,math.radians(rz)); r.keyframe_insert('location',frame=f); r.keyframe_insert('rotation_euler',frame=f); s.track.append((f,(x,y,z),rz)); s.fix(f)
    def fix(s,f):
        for fc in npc.curves(s.C.rig):
            if fc.data_path in('location','rotation_euler'):
                for k in fc.keyframe_points: k.interpolation='LINEAR'
    def turn(s,f,rz,d=12): x,y,z=s.pos(f); c=s.rz(f); rz=c+((rz-c+180)%360-180); s._place(f,x,y,c,z); s._place(f+d,x,y,rz,z)
    def start(s,f,end):
        C=s.C; bone(C,'spine',f,(0,0,0)); arm(C,f,'rest','L'); arm(C,f,'rest','R'); lids(C,f); look(C,f,0,0); brows(C,f); [K(C,k,f,0) for k in('jaw_open','smile','wide','round','press','frown','squint','smirk')]; bone(C,'head',f,(0,0,0))
        ph=s.rng.uniform(0,6,4)
        for q in range(int(f),int(end)+14,14): w=q/FPS; bone(C,'chest',q,(1.6*math.sin(w*1.7+ph[0]),2.*math.sin(w*.6+ph[1]),1.*math.sin(w*.5+ph[2])))
        q=f+int(s.rng.integers(12,50))
        while q<end: s.blink(q); q+=int(s.rng.integers(46,110))
    def blink(s,f): op=s.mood.get('op',1.); blink(s.C,f,op)
    def sit(s,f=1): npc.sit(s.C,f); s.seated=True
    def gaze(s,f,p,d=7,pitch=0,tilt=None,ez=None):
        """turn head and eyes to a point; the body does not move"""
        yw=bearing(s.C,f+d,p); dz=(p[2] if len(p)>2 else 1.5)-(s.pos(f)[2]+1.5); dist=max(.3,(Vector((p[0],p[1],0))-Vector((*s.pos(f)[:2],0))).length); pt=-math.degrees(math.atan2(dz,dist)); hy=max(-62,min(62,yw*.86)); ey=max(-24,min(24,yw-hy)); hp=max(-28,min(34,pt*.75))+pitch; t=s.rng.uniform(-4,4) if tilt is None else tilt
        bone(s.C,'head',f,s.h); bone(s.C,'head',f+d,(hp,hy,t)); s.h=(hp,hy,t); look(s.C,f+max(1,d*.4),ey*1.4 if abs(ey*1.4)<26 else ey,pt*.25); look(s.C,f+d+2,ey,pt*.25); s.look_at=p
    def feel(s,f,d=7,**k):
        """expression change: smile frown squint smirk op(en) low up tilt one"""
        old=dict(s.mood); s.mood.update(k); m=s.mood; g=lambda q,x:q.get(x,1. if x=='op' else 0.)
        for q,ff in((old,f),(m,f+d)):
            for x in('smile','frown','squint','smirk'): K(s.C,x,ff,g(q,x))
            brows(s.C,ff,g(q,'up'),g(q,'tilt'),g(q,'one')); lids(s.C,ff,g(q,'op'),g(q,'low'))
    def lean(s,f,p=0,t=0,sd=0): bone(s.C,'spine',f,(p,t,sd))
    def hand(s,f,name,side='L',hold=20,ease=9,k=1.):
        """gesture with anticipation, hold and return"""
        a=max(f,s.busy[side]); arm(s.C,a,s.cur(side),side); arm(s.C,a+ease,name,side,k); arm(s.C,a+ease+hold,name,side,k*.92)
        s.__dict__['p'+side]=name; s.busy[side]=a+ease+hold+1; return a+ease
    def cur(s,side): return s.__dict__.get('p'+side,'rest')
    def relax(s,f,side='L',d=12): a=max(f,s.busy[side]); arm(s.C,a,s.cur(side),side); arm(s.C,a+d,'rest',side); s.__dict__['p'+side]='rest'; s.busy[side]=a+d
    def say(s,f,lid,to=None,g=None,energy=1.):
        """speak a line: lips, eye contact, nods on stressed words, body and hand gestures"""
        if to is not None: s.gaze(f-6,to)
        end,b=lipsync(s.C,lid,f); h=s.h; r=s.rng; last=f
        for i,q in enumerate(b):
            if q-last<8: continue
            kx=energy*s.amp; n=(h[0]+r.uniform(3,7)*kx*(1 if i%2 else -1),h[1]+r.uniform(-6,6)*kx,h[2]+r.uniform(-5,5)*kx); bone(s.C,'head',q,n); brows(s.C,q,s.mood.get('up',0)+(.6*kx if i%2==0 else .1),s.mood.get('tilt',0),s.mood.get('one',0)); s.lean(q,r.uniform(-2,4)*kx,r.uniform(-4,4)*kx,r.uniform(-3,3)*kx); last=q
        bone(s.C,'head',end+4,h); s.lean(end+6,0,0,0)
        for sd,name in (g or {}).items(): s.hand(f+2,name,sd,max(6,end-f-14)); s.relax(end+4,sd)
        return end
    def react(s,f,kind='nod',k=1.):
        h=s.h
        if kind=='nod': [bone(s.C,'head',f+t,(h[0]+p,h[1],h[2])) for t,p in((0,0),(4,8),(9,-2),(14,5),(20,0))]
        if kind=='no': [bone(s.C,'head',f+t,(h[0],h[1]+p,h[2])) for t,p in((0,0),(4,13),(10,-13),(16,9),(22,0))]
        if kind=='jump': [bone(s.C,'head',f+t,(h[0]+p,h[1],h[2])) for t,p in((0,0),(3,-13),(12,-7),(24,0))]; s.lean(f,0); s.lean(f+3,-9); s.lean(f+14,-6); s.lean(f+28,0); s.feel(f,3,op=1.45,up=1.6); s.feel(f+26,10,op=1.05,up=.2)
        if kind=='duck':
            for t,(p,hp) in((0,(0,0)),(7,(46,18)),(30,(46,14)),(42,(0,0))): s.lean(f+t,p*k,0,0); bone(s.C,'head',f+t,(h[0]+hp*k,h[1],h[2]))
    def walk(s,a,b,p1,rz_end=None,per=26,A=None):
        """planted-foot walk from the current spot to p1"""
        p0=s.pos(a); d=Vector((p1[0],p1[1],0))-Vector((p0.x,p0.y,0)); hd=math.degrees(math.atan2(d.y,d.x))+90; cur=s.rz(a); hd=cur+((hd-cur+180)%360-180); sp=d.length/(b-a); A=A or math.degrees(math.asin(min(.62,sp*per/4/.83)))
        s._place(a,p0.x,p0.y,cur); s._place(a+5,*(p0+d*(5/(b-a)))[:2],hd); s._place(b,p1[0],p1[1],hd)
        for f in range(int(a),int(b)+9,3):
            amp=min(1,(f-a)/6+.15)*max(0,min(1,(b+6-f)/9)); npc.stepcyc(s.C,f,2*math.pi*(f-a)/per,A,amp); bone(s.C,'chest',f,(2,5*math.sin(2*math.pi*(f-a)/per)*amp,1.5*math.sin(4*math.pi*(f-a)/per)*amp))
        s.steps+=[a+per*(.25+.5*i) for i in range(int((b-a)/per*2)+1)]; s.busy={'L':b+9,'R':b+9}; s.pL=s.pR='rest'
        if rz_end is not None: s._place(b+10,p1[0],p1[1],hd+((rz_end-hd+180)%360-180))
        return b
    def lie(s,f): tell_lie(s.C,f)
    def dose(s,f,dur=48): medicine(s.C,f,dur)
