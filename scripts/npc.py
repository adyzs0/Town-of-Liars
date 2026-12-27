"""Townsfolk: every NPC is a unique recipe (face, build, hair, clothes, nose) made by the hero-character system at a lighter level of detail."""
import bpy, math, numpy as np
import char
from char import *
def checks(a,b,sz): 
    def f(v,q,mix): mix((np.sin(v[:,0]*6.283/sz)>0)*.5,a); mix((np.sin(v[:,2]*6.283/sz)>0)*.5,b)
    return f
def stripes(a,sz):
    def f(v,q,mix): mix(ss(-.15,.15,np.sin(v[:,2]*6.283/sz)),a)
    return f
def apron(col):
    def f(v,q,mix): mix((q[:,0]<np.interp(v[:,2],[1.0,1.06,1.24],[.17,.10,.075]))*(v[:,2]<1.24)*(v[:,1]<.03)*1.,col); mix((np.abs(q[:,0]-.066)<.009)*(v[:,2]>=1.23)*1.,col)
    return f
def waistcoat(a,shirt):
    def f(v,q,mix): V=np.interp(v[:,2],[1.05,1.30],[.0,.058]); mix((q[:,0]>.145)*(v[:,2]<1.26)*.0,shirt); mix((q[:,0]<V)*(v[:,1]<.02)*1.,shirt); mix((np.abs(v[:,0])<.0025)*(v[:,1]<0)*(v[:,2]<1.05)*1.,(.01,.01,.01))
    return f
def x_headband(col):
    def f(n,v,nr,rng,hm,C):
        t=np.linspace(0,2*math.pi,49); vs=[];fs=[]
        for a in t:
            for z,k in((.050,.985),(.075,.965)): vs.append((.104*k*math.cos(a),-0+.013+.120*k*math.sin(a),z+.012*math.cos(a-1.57)))
        for i in range(48): fs.append((i*2,i*2+2,i*2+3,i*2+1))
        return [mkobj(n+'_Band',np.array(vs),np.array(fs),pmat(n+'_BandM',col,.85,.3,300))]
    return f
def x_flatcap(col):
    def f(n,v,nr,rng,hm,C):
        g,fa=mesh_sdf(lambda p:np.maximum(U(ell(p,(0,.012,.070),(.106,.124,.062)),ell(p,(0,-.100,.060),(.074,.052,.010)),.02),.051-p[...,2]+.10*(p[...,1]+.02)*0),(-.13,-.18,.04),(.13,.16,.16),.006); return [mkobj(n+'_Cap',g,fa,pmat(n+'_CapM',col,.9,.6,240,Sheen_Weight=.2))]
    return f
def x_scarf(col):   # headscarf
    def f(n,v,nr,rng,hm,C):
        def sd(p):
            o=ell(p,(0,.018,.040),(.114,.134,.120)); o=U(o,cap(p,(0,.02,-.07),(0,.03,-.20),.088,.105),.07); i=ell(p,(0,-.075,-.012),(.074,.080,.094)); return S(o,i,.012)
        g,fa=mesh_sdf(sd,(-.14,-.15,-.30),(.14,.17,.18),.007); return [mkobj(n+'_Scarf',g,fa,pmat(n+'_ScarfM',col,.8,.4,120,Sheen_Weight=.3))]
    return f
def x_all(*fs): return lambda *a:[o for f in fs for o in f(*a)]
def x_tache(n,v,nr,rng,hm,C): return [moustache(n+'_T',v,nr,rng,hm,2400,.028,.9,.35)]
def x_shortbeard(n,v,nr,rng,hm,C): return [beard(n+'_B',v,nr,rng,hm,17000,.032),moustache(n+'_T',v,nr,rng,hm,3200,.020,.7,.7)]
H=lambda n,c,r=.45:hair_mat(n,c,r)
def recipe(n,skin,hair,hc,top,trs,shoe,nose,male=1,kind='wool',**k):
    base=dict(skin=skin,blush=(min(1,skin[0]*1.15),skin[1]*.70,skin[2]*.75),lipcol=(skin[0]*.92,skin[1]*.48,skin[2]*.62),lip=.95,jaw=.95,cheek=1.,neck=1.02 if male else .87,chin=1.,hollow=.3,nose=nose,er=.0285,sh=.158 if male else .140,w=1. if male else .90,sleeve='full',hair=hair,iris=(.05,.025,.01),brow=.0115 if male else .0075,ctop=top,cleg=trs,cshoe=shoe,mhair=H(n+'_H',hc),mtop=cloth_mat(n+'_Top',kind),mleg=cloth_mat(n+'_Leg','denim'),mshoe=cloth_mat(n+'_Shoe','jersey',.5))
    if male: base['male']=1
    else: base.update(bust=1,lash=.9)
    base.update(k); return base
TOWN={
 'Vendor':  lambda n:recipe(n,(.48,.24,.15),'swept',(.09,.05,.03),(.13,.22,.30),(.08,.07,.06),(.04,.03,.02),.090,w=1.08,belly=.6,cheek=1.1,topcol=apron((.62,.60,.54)),stubble=.85,extras=x_all(x_flatcap((.30,.10,.05)),x_shortbeard)),
 'Keeper':  lambda n:recipe(n,(.46,.23,.13),'crop',(.02,.015,.012),(.62,.58,.50),(.05,.05,.06),(.03,.025,.02),.070,w=1.10,belly=.7,cheek=1.14,sleeve='tee',topcol=apron((.05,.12,.17)),extras=x_all(x_headband((.55,.04,.03)),x_tache)),
 'DinerA':  lambda n:recipe(n,(.24,.105,.052),'curly',(.015,.012,.010),(.10,.22,.13),(.10,.085,.06),(.06,.03,.02),.105,jaw=1.0,topcol=stripes((.45,.42,.30),.07)),
 'DinerB':  lambda n:recipe(n,(.55,.30,.19),'bun',(.05,.03,.018),(.34,.06,.13),(.06,.06,.09),(.10,.04,.03),.090,male=0,kind='knit',extras=x_bun),
 'TableA':  lambda n:recipe(n,(.50,.27,.17),'ring',(.30,.28,.26),(.09,.11,.19),(.07,.06,.055),(.03,.02,.015),.150,age=.8,w=1.05,belly=.5,topcol=waistcoat(None,(.60,.57,.50)),stubble=.85,extras=x_shortbeard),
 'TableB':  lambda n:recipe(n,(.42,.21,.12),'long',(.10,.045,.02),(.07,.20,.24),(.20,.16,.11),(.07,.03,.02),.080,male=0,extras=x_scarf((.52,.16,.05))),
 'ChatA':   lambda n:recipe(n,(.33,.16,.08),'crop',(.03,.02,.015),(.30,.17,.06),(.04,.05,.08),(.05,.03,.02),.120,jaw=1.08,sh=.168,stubble=.85,extras=x_all(x_flatcap((.10,.085,.07)),x_shortbeard)),
 'ChatB':   lambda n:recipe(n,(.62,.36,.26),'long',(.42,.25,.09),(.17,.10,.26),(.05,.05,.06),(.12,.05,.04),.055,male=0,iris=(.06,.13,.16)),
 'WalkA':   lambda n:recipe(n,(.38,.19,.105),'swept',(.05,.04,.035),(.06,.13,.10),(.12,.09,.055),(.05,.03,.02),.095,jaw=.90,kind='knit'),
 'WalkB':   lambda n:recipe(n,(.28,.13,.065),'bun',(.012,.010,.009),(.48,.20,.09),(.045,.08,.07),(.06,.03,.02),.110,male=0,topcol=stripes((.60,.50,.32),.05),extras=x_bun)}
def make(name,seed,lod,height=1.):
    char.LOD=lod; C=build(name,TOWN[name](name),seed); char.LOD=1.; C.rig.scale=(height,)*3; C.rig['nose_length_m']=C.nose/height
    for fc in curves(C.rig):
        if 'nose_length_m' in fc.data_path:
            for k in fc.keyframe_points: k.co.y=C.nose/height
    return C
def base_pose(C,f=1):
    for g,sd in((1,'L'),(-1,'R')): bone(C,f'uparm.{sd}',f,(5,0,-12*g)); bone(C,f'forearm.{sd}',f,(18,0,0)); bone(C,f'hand.{sd}',f,(5,0,0))
    lids(C,f); look(C,f,0,0); brows(C,f)
def sit(C,f=1):
    for g,sd in((1,'L'),(-1,'R')): bone(C,f'thigh.{sd}',f,(82,0,-5*g)); bone(C,f'shin.{sd}',f,(-80,0,0)); bone(C,f'foot.{sd}',f,(2,0,0))
def idle(C,a,b,rng,amp=1.):
    ph=rng.uniform(0,6,6)
    for f in range(a,b+14,14):
        w=f/24; bone(C,'chest',f,(1.3*math.sin(w*1.6+ph[0]),2*amp*math.sin(w*.5+ph[1]),0)); bone(C,'spine',f,(1.*math.sin(w*.7+ph[2]),0,1.4*amp*math.sin(w*.45+ph[3]))); 
    f=a+int(rng.integers(5,60))
    while f<b: blink(C,f); f+=int(rng.integers(50,120))
def chat(C,a,b,rng,yaw=0,talk=()):
    """talk: [(start,end)] frame ranges with mouth movement and hand gestures; nods while listening"""
    for f in range(a,b,18): bone(C,'head',f,(rng.uniform(-4,6),yaw+rng.uniform(-6,6),rng.uniform(-5,5)))
    for s0,s1 in talk:
        K(C,'jaw_open',s0-3,0)
        for f in range(s0,s1,4): K(C,'jaw_open',f,rng.uniform(.05,.42)); K(C,'wide',f,rng.uniform(0,.5))
        K(C,'jaw_open',s1+2,0); K(C,'wide',s1+2,0); sd=rng.choice(['L','R']); g=1 if sd=='L' else -1
        bone(C,f'forearm.{sd}',s0-6,(18,0,0)); bone(C,f'forearm.{sd}',s0+8,(82,0,-12*g)); bone(C,f'forearm.{sd}',(s0+s1)//2,(68,0,6*g)); bone(C,f'forearm.{sd}',s1,(80,0,-8*g)); bone(C,f'forearm.{sd}',s1+16,(20,0,0))
def eat(C,a,b,rng,per=54):
    """chopsticks hand rises to the mouth, chew, lower"""
    f=a-int(rng.integers(0,per))
    while f<b:
        for t,u,fo,hd,jw in((0,30,72,16,0),(16,52,112,12,0),(20,52,114,11,.45),(24,50,112,9,.05),(36,32,76,8,.18),(41,30,72,8,.02),(46,30,72,10,.15)):
            if f+t>=1: bone(C,'uparm.R',f+t,(u,0,-2)); bone(C,'forearm.R',f+t,(fo,0,16)); bone(C,'head',f+t,(hd,rng.uniform(-3,3),0)); K(C,'jaw_open',f+t,jw)
        f+=per
    bone(C,'uparm.L',1,(34,0,2)); bone(C,'forearm.L',1,(66,0,-20))
def walk(C,a,b,p0,p1,per=26,carry=False,yaw=0):
    """planted-foot walk: stride matched to travel speed"""
    d=Vector(p1)-Vector(p0); hd=math.degrees(math.atan2(d.y,d.x))+90; C.rig.rotation_euler=(0,0,math.radians(hd)); sp=d.length/(b-a); A=math.degrees(math.asin(min(.6,sp*per/4/.83)))
    for f,p in((a,p0),(b,p1)):
        C.rig.location=p; C.rig.keyframe_insert('location',frame=f)
    for fc in curves(C.rig):
        if fc.data_path=='location':
            for k in fc.keyframe_points: k.interpolation='LINEAR'
    for f in range(a,b+1,3):
        t=2*math.pi*(f-a)/per; stepcyc(C,f,t,A,1.,carry)
        bone(C,'chest',f,(2,4*math.sin(t),0)); bone(C,'head',f,(1,yaw-3*math.sin(t),0))
def stepcyc(C,f,t,A,amp,carry=False):
    for sd,g in(('L',1),('R',-1)):
        sw=math.sin(t)*g; lift=max(0,math.cos(t)*g); bone(C,f'thigh.{sd}',f,((A*sw+A*.35*lift+2)*amp,0,0)); bone(C,f'shin.{sd}',f,(-(5+42*lift+6*max(0,-sw))*amp,0,0)); bone(C,f'foot.{sd}',f,((9*sw+6*lift)*amp,0,0))
        if carry and g<0: bone(C,'uparm.R',f,(2,0,8)); bone(C,'forearm.R',f,(10,0,0))
        else: bone(C,f'uparm.{sd}',f,(4-16*sw*amp,0,-11*g)); bone(C,f'forearm.{sd}',f,(20+9*max(0,-sw)*amp,0,0))
    bone(C,'hips',f,None,(0,(.020*abs(math.cos(t))-.022)*amp,0))
def curves(o):
    a=o.animation_data.action
    try: return [fc for ly in a.layers for st in ly.strips for cb in st.channelbags for fc in cb.fcurves]
    except Exception: return list(a.fcurves)
