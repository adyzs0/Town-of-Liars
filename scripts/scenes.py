"""The nine scenes: staging, acting and cameras. Lines and lies come from script.py, movement from acting.py."""
import math,numpy as np
from movie import Stage
def G(): import bpy; return bpy
def town(): return [o for o in G().data.collections['Town'].all_objects if o]
def hide(*pre):
    for o in town():
        if o.name.startswith(pre): o.hide_render=True
def shift(dx,dy,*pre):
    for o in town():
        if o.name.startswith(pre): o.location.x+=dx; o.location.y+=dy
def into_town(): bpy=G(); bpy.context.view_layer.active_layer_collection=bpy.context.view_layer.layer_collection.children['Town']
_last={}
def key(o,f,loc=None,rot=None):
    """move a prop. Appearing or disappearing (z below -5) is a cut, never a glide"""
    if loc is not None:
        p=_last.get(o.name)
        if p and f-p[0]>1 and (loc[2]<-5)!=(p[1][2]<-5): o.location=p[1]; o.keyframe_insert('location',frame=f-1)
        o.location=loc; o.keyframe_insert('location',frame=f); _last[o.name]=(f,tuple(loc))
    if rot is not None: o.rotation_euler=[math.radians(a) for a in rot]; o.keyframe_insert('rotation_euler',frame=f)
# -------------------------------------------------- shared props
def fish_stall(x,y):
    import town as T; from char import pmat,mesh_sdf,mkobj,ell,cap,U
    into_town(); W=G().data.materials['Wood']; WD=G().data.materials['WoodDark']; ice=pmat('Ice',(.55,.66,.72),.35,.8,60); awn=pmat('StallCloth',(.10,.24,.30),.85,.4,200)
    T.box('StallTop',(x,y,.86),(1.7,.70,.06),W); T.box('StallFront',(x,y-.33,.44),(1.7,.04,.80),WD); T.box('StallIce',(x,y-.02,.915),(1.5,.56,.06),ice,.02)
    for sx in(-.82,.82): T.box('StallPost',(x+sx,y+.30,1.15),(.06,.06,2.3),WD); T.box('StallPostF',(x+sx,y-.33,1.05),(.06,.06,2.1),WD)
    n=26; vs=[];fs=[]
    for i in range(n+1):
        u=i/n; [vs.append((x-1.0+2.0*u,y+.45-1.05*j/6,2.34-.26*j/6-.035*abs(math.sin(u*math.pi*6))*j/6)) for j in range(7)]
    for i in range(n): fs+=[(i*7+j,i*7+j+1,i*7+j+8,i*7+j+7) for j in range(6)]
    mkobj('StallAwning',np.array(vs),np.array(fs),awn)
    import fish,random; r=random.Random(5)
    for k in range(150):      # crushed ice
        a=r.uniform(.010,.026); T.box('IceCube',(x+r.uniform(-.73,.73),y-.02+r.uniform(-.26,.26),.945+r.uniform(-.004,.010)),(a,a*r.uniform(.7,1.2),a*.8),ice,.002,(r.uniform(0,3),r.uniform(0,3),r.uniform(0,3)))
    for k,kd in enumerate(('snapper','mackerel','bream','snapper','mackerel')):
        o=fish.make(f'Fish{k}',kd,.36+.03*(k%3==1),r.uniform(-.004,.010))[0]; o.location=(x-.27+.235*k,y-.03+.02*(k%2),.992); o.rotation_euler=(math.radians(90 if k%3 else 84),0,math.radians(38+r.uniform(-6,6)))
    for k in range(3): T.cyl(f'Lemon{k}',(x-.24+.36*k,y+.21,.965),.034,.012,pmat(f'LemonM{k}',(.78,.55,.05),.4),v=20,rot=(.5,.3*k,0))
    h=fish.make('FishHero','mackerel',.42)[0]; h.location=(x-.62,y-.22,1.66); h.rotation_euler=(0,math.radians(90),0); T.cyl('FishHook',(x-.62,y-.22,1.97),.004,.24,G().data.materials['Iron'],v=6); return h
def open_door(house=3,x=3.614,y=.95,leaf=True):
    """replace the door leaf by a dark doorway, with the leaf standing open"""
    import town as T; from char import pmat
    into_town(); dk=pmat(f'DoorDark{house}',(.010,.008,.007),1.); 
    for o in town():
        if o.name in(f'Door{house}',f'Knob{house}'): o.hide_render=True
    T.box(f'DoorHole{house}',(x,y-.055,.98),(.85,.05,1.95),dk,0)
    if leaf: T.box(f'DoorLeaf{house}',(x-.46,y-.44,.98),(.05,.80,1.93),G().data.materials['Door2'],.01)
def open_window(house,x,z,y=.95):
    from char import pmat; import town as T
    into_town(); T.box('WinHole',(x,y-.040,z),(.60,.03,.76),pmat('WinDark',(.012,.010,.010),1.),0)
    for o in town():
        if o.name.startswith(f'WF{house}0.271') and abs(o.location.x-x)<.05 and abs(o.location.z-z)<.12: o.hide_render=True
def cloths(x,ys,z):
    from char import mkobj,pmat; into_town(); out=[]
    for k,(y,w,h,c) in enumerate(ys):
        vs=[];fs=[];n=12
        for i in range(n+1):
            for j in range(9): u=i/n; v=j/8; vs.append((.012*math.sin(u*9+v*3)*v+(.045 if j else .0)*0+.02*math.cos(v*2)*(1 if k%2 else -1)*v,(u-.5)*w,-h*v+.004))
        for i in range(n): fs+=[(i*9+j,i*9+j+1,i*9+j+10,i*9+j+9) for j in range(8)]
        o=mkobj(f'Cloth{k}',np.array(vs),np.array(fs),pmat(f'ClothM{k}',c,.9,.4,260)); o.location=(x,y,z); m=o.modifiers.new('t','SOLIDIFY'); m.thickness=.004; out.append(o)
    return out
# -------------------------------------------------- 1
def s1():
    s=Stage('1','evening',1); hide('Table','Chair','TabBowl','Cup','Lamp'); shift(.0,.0)
    fish=s.prop(fish_stall(6.9,-.55)); [s.prop(o) for o in list(fish.children)]; open_door()
    import town as T; from char import pmat; into_town(); dk=pmat('BackDark',(.012,.010,.010),1.); WD=G().data.materials['WoodDark']
    T.box('BackWin',(3.614,3.965,1.50),(.62,.05,.74),dk,0)
    for a,b,c,e in((0,.40,.76,.07),(0,-.40,.84,.09),(.34,0,.07,.84),(-.34,0,.07,.84)): T.box('BackWF',(3.614+a,4.0,1.50+b),(c,.10,e),WD,.006)
    pot=T.lathe('BackPot',(3.86,4.03,1.145),[(.001,0),(.055,0),(.075,.12),(.065,.12),(.001,.10)],pmat('TerraB',(.36,.12,.06),.8,.4,50)); T.lantern('Stall',6.1,-.85,2.0,G().data.materials['PaperGlow'],G().data.materials['Iron'],.8); T.point('StallLight',(6.45,-1.05,1.95),16,(1.,.66,.36),.12); s.prop(pot); s.root()
    V,H,N,B,J,WA,WB,Y,K_=s.cast('Vendor','ChatA','ChatB','Boss','Johnny','WalkA','WalkB','DinerA','Keeper'); s.nose('Johnny',400); al=s.A
    K_.place(1,.03,1.35,0); Y.place(1,1.08,-.22,180,-.20)
    V.place(1,6.9,.02,0); WB.place(1,7.75,-1.35,150); H.place(1,-1.55,-1.7,90); N.place(1,-.75,-1.7,-90); B.place(1,-5.6,-2.45,90); J.place(1,-12,-2.35,90); WA.place(1,-3.4,-3.2,90); s.all_start(); Y.sit()
    import npc; r=np.random.default_rng(5); npc.eat(Y.C,1,400,r)
    # wide
    s.shot('town',(-1.2,-10.5,3.3),(.6,.8,2.9),30,8,full=True,push=(1.42,1.16,.45,.05,.5,.96),scale=135); WA.walk(1,170,(4.4,-3.2),A=20); H.gaze(2,(-.75,-1.7,1.5)); N.gaze(2,(-1.55,-1.7,1.5)); s.fx('evening_bell',12,.5); s.wait(7)
    # fish
    s.shot('fish',(5.95,-2.95,1.55),(7.05,-.2,1.32),44,2.8,(6.9,-.1,1.5),['Vendor','WalkB'],push=(1.,1.07,.55,.4)); V.feel(s.t-10,smile=.8,up=.6); WB.gaze(s.t-8,(6.9,-.1,1.5)); V.hand(s.t,'open','R',30); s.wait(.5)
    f,e=s.say('a1',to=(7.75,-1.35,1.5),lie=True,g={'L':'open'}); WB.gaze(e+6,(6.28,-.77,1.6)); V.feel(e+4,smile=1,op=1.2); drip=s.t; 
    f0=s.t; key(fish,f0,loc=(6.28,-.77,1.66),rot=(0,90,0)); key(fish,f0+8,loc=(6.28,-.77,1.62),rot=(0,90,0)); key(fish,f0+14,loc=(6.28,-.76,1.38),rot=(20,86,10)); key(fish,f0+21,loc=(6.30,-.68,.995),rot=(90,0,34)); key(fish,f0+25,loc=(6.31,-.67,1.035),rot=(78,-6,39)); key(fish,f0+29,loc=(6.31,-.66,.992),rot=(90,0,36)); s.fx('splat',f0+21); s.fx('splat',f0+29,.4); V.gaze(s.t+18,(6.28,-.8,.95)); V.gaze(s.t+44,(7.75,-1.35,1.5)); V.feel(s.t+44,smile=.9,up=1.4); V.hand(s.t+22,'point','R',16,k=.6); V.hand(s.t+50,'shrug','L',18,k=.8); V.hand(s.t+50,'shrug','R',18,k=.8); WB.react(s.t+40,'no'); s.wait(3)
    # hat
    s.shot('hat',(-1.05,-4.05,1.55),(-1.15,-1.7,1.40),46,2.8,(-1.15,-1.75,1.5),['ChatA','ChatB'],push=(1.,1.06,.5,.42)); s.wait(.35); H.feel(s.t,smile=.6,up=.5); H.hand(s.t,'up','R',26); s.say('a2',to=(-.75,-1.7,1.5)); N.feel(s.t-4,up=1.2,op=1.2); N.gaze(s.t-2,(-1.5,-1.7,1.78)); s.wait(.35); N.feel(s.t,smile=1.,wide=0)
    f,e=s.say('a3',lie=True,g={'R':'chest'}); cp=G().data.objects['ChatA_Cap']; z0=cp.location.copy()
    for d,q in((0,0),(6,.035),(13,.0)): cp.location=(z0.x,z0.y,z0.z+q); cp.keyframe_insert('location',frame=e+4+d)
    H.gaze(e+8,(-.95,-1.7,1.48)); H.feel(e+8,one=1.4,frown=.3); s.wait(1.6)
    # boss
    s.shot('boss_walk',(.4,-6.9,1.6),(-.55,-2.3,1.12),40,4,(-.3,-2.6,1.3),['Boss','ChatA','ChatB','Keeper','DinerA'],full=True,push=(1.,1.08,.5,.6)); a=s.t; B.place(a-1,-3.3,-2.75,90); B.walk(a,a+84,(-.1,-2.75),rz_end=-126); H.turn(a+30,40); N.turn(a+34,-30); H.react(a+60,'nod'); s.wait(4)
    s.shot('boss_close',(-1.75,-1.62,1.55),(-.10,-2.72,1.47),56,2.8,None,['Boss'],push=(1.,1.07,.5,.42)); B.gaze(s.t-6,(-1.4,-1.7,1.5)); s.wait(.3); s.say('a4',to=(-1.4,-1.7,1.5),g={'R':'palm'}); B.react(s.t-6,'nod'); s.wait(.5)
    s.shot('honest',(-.55,-3.35,1.52),(-1.35,-1.72,1.44),52,2.8,None,['ChatA','ChatB'],push=(1.,1.05,.45,.42)); N.gaze(s.t-4,(-.3,-2.7,1.5)); H.gaze(s.t-4,(-.3,-2.7,1.5)); s.wait(.3); s.say('a5',to=(-.75,-1.7,1.5)); N.react(s.t-10,'nod'); s.wait(.3)
    # the nose
    a=s.t; s.shot('nose_arrives',(1.6,-7.4,1.65),(.2,-2.2,1.18),38,5.6,(0,-2.3,1.4),['Johnny','ChatA','ChatB','WalkA','Keeper','DinerA'],full=True,push=(1.,1.05,.5,.55)); H.place(a-1,-1.35,-1.75,-20); N.place(a-1,-.55,-1.78,10); WA.place(a-1,1.35,-1.8,-90); WA.gaze(a,(-3,-2.3,1.5)); J.place(a-2,-6.9,-2.35,90); J.walk(a-1,a+172,(-.95+.0,-2.35),per=27)
    J.h=(-5,0,0); bone_=__import__('char').bone; bone_(J.C,'head',a-1,J.h); J.feel(a,smile=.7,up=.3); tip=lambda f:J.pos(f).x+.147+4.05
    for A_ in(H,N,WA):
        f0=next(f for f in range(a,a+200) if tip(f)>A_.pos(a).x-.75); A_.gaze(f0-10,(A_.pos(a).x-1,-2.35,1.48)); A_.feel(f0-8,op=1.45,up=1.5); A_.react(f0-1,'duck')
    s.fx('whoosh',a+30,.5); s.wait(7.2)
    s.shot('perfectly_normal',(.95,-4.35,1.62),(-.72,-2.38,1.44),50,2.8,(-.9,-2.4,1.5),['Johnny','ChatB','ChatA'],push=(1.,1.05,.5,.42)); J.hand(s.t,'open','R',40); J.hand(s.t,'open','L',40); s.wait(.3); s.say('a6',lie=True); J.feel(s.t,smile=1,op=1.1); s.wait(.6)
    # the door
    a=s.t; s.shot('front_door',(-.4,-6.9,2.5),(3.0,-1.2,1.22),35,8,(3.5,-1.5,1.3),['Johnny'],full=True,push=(1.,1.06,.6,.55)); J.place(a-1,3.614,-4.55,180); J.place(a,3.614,-4.55,180); 
    bone_(J.C,'head',a-1,(-3,0,0)); J.h=(-3,0,0); J.walk(a+1,a+150,(3.614,.15),per=27); s.wait(4.2)
    s.shot('back_window',(5.75,6.45,1.75),(3.75,4.35,1.40),36,4,(3.6,4.5,1.48),['Johnny'],full=True,push=(1.,1.05,.4,.45)); s.wait(2.6); s.fx('creak',s.t-30,.5); s.say('a7',lie=True); 
    f=s.t-6; key(pot,f,(3.86,4.03,1.145),(0,0,0)); key(pot,f+4,(3.90,4.10,1.15),(-20,0,0)); key(pot,f+14,(3.93,4.30,.05),(-110,0,20)); s.fx('smash',f+14,.8); s.wait(2.); s.save()
# -------------------------------------------------- 2
def s2():
    s=Stage('2','night',2); Y,O,K_,D=s.cast('Youness','OldMan','Keeper','DinerB'); s.nose('Youness',8.5)
    K_.place(1,.55,1.35,-20); D.place(1,1.68,-.22,180,-.20); Y.place(1,-6.3,-1.9,90); O.place(1,-1.30,-.42,97); s.all_start(); D.sit(); import npc; npc.eat(D.C,1,900,np.random.default_rng(3),62)
    s.shot('street',(-2.9,-7.4,1.8),(-1.0,-.2,1.62),31,5.6,(-1,-.5,1.4),['Youness','Keeper','DinerB'],full=True,push=(1.,1.14,.5,.62)); Y.lean(1,4); Y.gaze(3,(0,0,1.8)); Y.walk(2,128,(-.42,-.36),rz_end=168); Y.hand(150,'chest','R',10); K_.gaze(70,(-1,-1,1.5)); s.wait(6)
    s.shot('order',(.62,1.02,1.60),(-.36,-.34,1.44),46,2.8,None,['Youness'],push=(1.,1.05,.5,.42)); Y.gaze(s.t-6,(.55,1.35,1.5)); K_.react(s.t+20,'nod'); s.wait(.3); Y.feel(s.t,one=1.2); s.say('b1',to=(.55,1.35,1.5),g={'R':'point'}); s.wait(.7); Y.gaze(s.t-8,(-.5,.4,1.05)); s.fx('mystery',s.t-4,.7); s.wait(.6)
    two=((-.78,-2.95,1.55),(-.86,-.40,1.40),46,2.8,(-.85,-.4,1.5)); s.shot('old_man_appears',*two,['Youness','OldMan'],push=(1.,1.05,.5,.42)); O.feel(1,smile=.3,op=.85); f=s.t; Y.turn(f+8,-84,8); Y.gaze(f+8,(-1.3,-.42,1.5),6); Y.react(f+16,'jump'); s.wait(2.); 
    oc=((-.02,-1.42,1.54),(-1.22,-.43,1.46),52,2.8,(-1.25,-.45,1.5)); yc=((-1.72,-1.40,1.54),(-.46,-.38,1.46),52,2.8,(-.45,-.38,1.5)); oh=(-.42,-.36,1.5); yh=(-1.3,-.42,1.5)
    O.gaze(s.t-20,oh); s.shot('name',*oc,['OldMan','Youness']); s.wait(.2); s.say('b2',to=oh); s.shot('youness',*yc,['Youness','OldMan']); s.wait(.35); Y.feel(s.t,op=1.1,up=.7,one=.5); s.say('b3',to=yh); s.wait(.25)
    s.shot('offer',*oc,['OldMan','Youness'],push=(1.,1.10,.42,.42)); s.wait(.2); s.say('b4',to=oh,g={'R':'palm'},energy=.8); s.wait(.2)
    s.shot('think',*yc,['Youness','OldMan'],push=(1.,1.07,.55,.42)); Y.gaze(s.t+2,(-.75,-.38,1.44),8); from char import look; look(Y.C,s.t+12,0,13,7); look(Y.C,s.t+34,0,13,7); Y.hand(s.t+4,'chin','R',34); s.wait(1.9); Y.gaze(s.t-6,yh); Y.relax(s.t,'R'); s.say('b5',to=yh)
    s.shot('first_task',*oc,['OldMan','Youness'],push=(1.04,1.12,.42,.42)); O.feel(s.t,smile=0,tilt=3); s.wait(.2); s.say('b6',to=oh,g={'L':'palm'},energy=.8); s.shot('strange',*yc,['Youness','OldMan']); Y.feel(s.t,one=1.5,frown=.4,up=0); s.wait(.3); s.say('b7',to=yh); s.shot('strange_town',*oc,['OldMan','Youness']); O.feel(s.t,smile=.7,tilt=0,op=.8); s.wait(.3); s.say('b8',to=oh); s.wait(.4)
    s.shot('gone',*two,['Youness'],push=(1.,1.08,.6,.42)); f=s.t; Y.gaze(f-6,(-.3,.4,1.05)); Y.feel(f,one=0,frown=0,up=.2,op=1.); Y.gaze(f+26,yh,6); Y.feel(f+32,op=1.4,up=1.3); Y.gaze(f+46,(-2.6,-2,1.5),7); Y.gaze(f+58,(1.6,-2,1.5),8); s.fx('mystery',f+28,.6); s.wait(3.); s.save()
# -------------------------------------------------- 3
def s3():
    s=Stage('3','day',3); hide('Table','Chair','TabBowl','Cup','Lamp','Fairy'); open_door(leaf=False); open_window(3,5.086,1.269); wx=5.086
    J,Je,Y,WA,CB=s.cast('Johnny','Jenny','Youness','WalkA','ChatB'); s.nose('Johnny',410); s.nose('Youness',8.5); s.nose('ChatB',10.5)
    J.place(1,wx,2.62,0,-.17); Je.place(1,3.60,.38,-14); Y.place(1,8.9,-.62,-90); WA.place(1,-1.5,-3.4,90); CB.place(1,1.0,-2.2,60); s.all_start(); J.C.head.data.shape_keys.key_blocks['nose_droop_m'].value=.10
    cz=1.262; cl=s.prop(*cloths(wx,[(.28,.34,.46,(.62,.58,.50)),(-.14,.30,.34,(.42,.06,.05)),(-.55,.36,.50,(.10,.22,.34))],cz))
    s.shot('morning',(7.4,-6.0,1.75),(4.95,-.1,1.22),37,8,(5,-.6,1.3),['Youness','Johnny','WalkA','ChatB'],full=True,push=(1.,1.07,.45,.55)); Y.walk(2,96,(3.42,-.62),rz_end=182); Y.gaze(6,(5.1,-.6,1.5)); f0=next(f for f in range(2,96) if Y.pos(f).x<wx+.55); Y.react(f0-5,'duck',1.28); Y.gaze(74,(3.6,.6,1.5)); Y.hand(108,'knock','R',4); [Y.hand(116+6*i,'knock' if i%2 else 'chest','R',1,3) for i in range(3)]; [s.fx('knock',112+7*i) for i in range(3)]; WA.walk(2,150,(3.8,-3.6)); s.wait(5.4)
    jh=(3.60,.38,1.5); yh=(3.42,-.62,1.5); jc=((2.62,-1.72,1.55),(3.55,.30,1.45),52,2.8,(3.6,.3,1.5)); yc=((4.72,.56,1.56),(3.50,-.56,1.45),50,2.8,(3.42,-.6,1.5)); tw=((1.55,-.62,1.52),(3.50,-.12,1.43),50,2.8,(3.5,-.1,1.5))
    s.shot('jenny_opens',*jc,['Jenny','Youness']); Je.gaze(s.t-6,yh); Je.feel(s.t-4,smile=.9,up=.5); s.wait(.5); s.shot('about_your_father',*yc,['Youness','Jenny']); s.wait(.2); Y.feel(s.t,up=.4,tilt=-4); s.say('c1',to=jh,g={'L':'open'})
    s.shot('what_now',*jc,['Jenny','Youness']); s.wait(.15); Je.feel(s.t,smile=.1,low=.4,op=.75,up=-.2); Je.hand(s.t,'hip','L',90); s.say('c2',to=yh); s.shot('warning',*yc,['Youness','Jenny'],push=(1.,1.08,.5,.42)); Y.feel(s.t,tilt=-6,up=.3,frown=.4); s.wait(.2); s.say('c3',to=jh,energy=.8); s.wait(.3)
    s.shot('worried',*jc,['Jenny','Youness'],push=(1.03,1.13,.55,.42)); Je.feel(s.t,10,smile=0,frown=.7,tilt=-11,up=.9,op=1.25,low=0); s.wait(2.1); s.say('c4',to=yh,g={'R':'open'}); s.wait(.25); Je.feel(s.t,tilt=-5,up=.2,op=.9); s.say('c5',to=yh,g={'R':'chest'}); s.wait(.1)
    s.shot('never_lie',(7.05,-3.0,1.62),(4.70,.15,1.28),42,4,(4.9,0,1.3),['Youness','Jenny','Johnny'],full=True,push=(1.,1.06,.5,.5)); s.wait(.2); f=s.t; Je.gaze(f+14,(wx,.3,1.3)); Y.gaze(f+16,(wx,.3,1.3)); s.say('c6',lie=True); f=s.t-16
    for k,o in enumerate(cl): y=o.location.y; key(o,f,(wx,y,cz)); key(o,f+10+3*k,(wx,y-.16-.05*k,cz-.004)); key(o,f+18+3*k,(wx,y-.13-.05*k,cz-.004))
    s.wait(1.); s.shot('the_look',*tw,['Jenny','Youness'],push=(1.,1.05,.5,.42)); Je.gaze(s.t+4,yh,9); Y.gaze(s.t+8,jh,9); Y.feel(s.t+8,up=1.,op=1.2,frown=0); Je.feel(s.t+6,op=.7,low=.4,tilt=0,frown=.4,up=-.2); s.wait(1.7); s.shot('nineteen',*jc,['Jenny','Youness'],push=(1.08,1.12,.55,.42)); s.wait(.35); s.say('c7',to=yh,energy=.6); s.wait(.7); Je.feel(s.t,10,smile=.7,op=1.,low=.1,tilt=-6,up=.4,frown=0); Je.relax(s.t,'L'); s.say('c8',to=yh,g={'R':'chest'},energy=.7); Y.react(s.t-14,'nod'); s.wait(.9); s.save()
# -------------------------------------------------- props for 4-9
def bucket(k,water=True,sc=1.3):
    import bpy; from town import lathe,cyl; from char import pmat,mkobj; into_town(); W=bpy.data.materials['Wood']; o=lathe(f'Bucket{k}',(0,0,0),[(.001,0),(.10,0),(.135,.24),(.125,.24),(.092,.02),(.001,.02)],W); kids=[]
    for z,r in((.05,.111),(.19,.1335)): c=cyl(f'BHoop{k}{z}',(0,0,z),r,.022,bpy.data.materials['Iron']); kids.append(c)
    if water: m=bpy.data.materials.get('Water') or pmat('Water',(.10,.24,.32),.04,.25,14,Coat_Weight=1.); kids.append(cyl(f'BWater{k}',(0,0,.205),.120,.006,m))
    for c in kids: c.parent=o
    o.scale=(sc,)*3; return [o]+kids
def splash(s,x,y,z,f,n=10,v=2.6,k='',seed=0):
    import bpy; from char import pmat
    r=np.random.default_rng(seed+int(f)); m=bpy.data.materials.get('Water') or pmat('Water',(.10,.24,.32),.04,.25,14,Coat_Weight=1.); s.fx('splash',f,.7)
    for i in range(n):
        bpy.ops.mesh.primitive_uv_sphere_add(radius=float(r.uniform(.010,.026)),segments=10,ring_count=6,location=(x,y,-9)); o=bpy.context.object; o.name=f'Drop{k}{f}{i}'; o.data.materials.append(m); s.prop(o); a=r.uniform(0,6.28); u=r.uniform(.25,1.)*v*.35; w=r.uniform(.7,1.2)*v; key(o,f-1,(x,y,-9))
        for t in range(0,22,2): q=t/24; h=z+w*q-4.9*q*q; key(o,f+t,(x+math.cos(a)*u*q,y+math.sin(a)*u*q,h if h>.02 or q<.1 else -9))
def bench(x,y,rz=0):
    import bpy,town as T; into_town(); W=bpy.data.materials['Wood']; T.box('BenchSeat',(x,y,.455),(1.5,.36,.045),W); [T.box('BenchLeg',(x+d,y,.22),(.06,.30,.44),W) for d in(-.6,.6)]
def bottle(k,col=(.10,.75,.62)):
    import bpy; from town import lathe,emit,cyl; from char import pmat; into_town(); m=bpy.data.materials.get('Medicine') or emit('Medicine',col,1.6); m.node_tree.nodes['Principled BSDF'].inputs['Coat Weight'].default_value=1.
    o=lathe(f'Bottle{k}',(0,0,0),[(.001,0),(.030,0),(.034,.012),(.034,.055),(.014,.078),(.013,.096),(.017,.100),(.001,.100)],m); c=cyl(f'Cork{k}',(0,0,.108),.012,.022,pmat(f'CorkM{k}',(.40,.24,.12),.8)); c.parent=o; return [o,c]
def bedroom(light):
    """Youness's room: window, bed, shelf, rug"""
    import bpy,town as T; from char import pmat; into_town(); W=T.wood('Wood',(.26,.115,.045),(.10,.040,.016)); WD=T.wood('WoodDark',(.085,.040,.020),(.030,.014,.008)); wall=pmat('RoomWall',(.30,.27,.20),.9,.4,24); wl=pmat('RoomWall2',(.22,.26,.24),.9,.4,24); blue=pmat('Blanket',(.05,.10,.22),.9,.5,260,Sheen_Weight=.3); white=pmat('Linen',(.62,.58,.50),.9,.4,260); iron=pmat('Iron',(.02,.02,.022),.45)
    T.box('Floor',(0,0,-.05),(5,4,.1),W,0); [T.box('Plank',(-2.4+.3*i,0,.001),(.012,4,.004),WD,0) for i in range(17)]
    # back wall with a real window opening at x -0.9..0.1, z 1.05..2.15
    for c,z in(((-1.70,1.95,1.35),(1.60,.12,2.7)),((1.30,1.95,1.35),(2.40,.12,2.7)),((-.40,1.95,.525),(1.0,.12,1.05)),((-.40,1.95,2.425),(1.0,.12,.55))): T.box('BackWall',c,z,wall,0)
    T.box('SideL',(-2.5,0,1.35),(.12,4,2.7),wl,0); T.box('SideR',(2.5,0,1.35),(.12,4,2.7),wl,0); T.box('RoomCeil',(0,0,2.75),(5.1,4.1,.1),wall,0); T.box('Skirting',(0,1.87,.07),(5,.03,.14),WD,.004)
    for a,b,c,e in((0,.57,1.14,.08),(0,-.57,1.22,.10),(.53,0,.08,1.18),(-.53,0,.08,1.18),(0,0,.045,1.1),(0,.08,1.0,.045)): T.box('RoomWF',(-.40+a,1.88,1.60+b),(c,.10,e),WD,.006)
    T.box('Shelf',(-1.62,1.76,1.55),(1.0,.24,.045),W); [T.box('ShelfB',(-1.62+d,1.80,1.47),(.04,.16,.13),WD) for d in(-.40,.40)]
    for k,(x,h,c) in enumerate(((-2.04,.20,(.35,.05,.04)),(-1.99,.24,(.05,.12,.24)),(-1.935,.19,(.30,.22,.06)),(-1.88,.22,(.06,.18,.10)))): T.box(f'Book{k}',(x,1.76,1.573+h/2),(.045,.16,h),pmat(f'BookM{k}',c,.7),.004)
    # bed along x, head on the right
    T.box('BedBase',(1.05,.95,.26),(2.15,.98,.22),WD,.02); T.box('Mattress',(1.05,.95,.45),(2.08,.92,.20),white,.05); T.box('HeadB',(2.16,.95,.62),(.08,1.02,.95),WD,.02); p=T.box('Pillow',(1.82,.95,.60),(.38,.62,.13),white,.06); p.rotation_euler=(0,.18,0); [T.box('BedLeg',(x,y,.08),(.08,.08,.16),WD) for x in(.05,2.05) for y in(.53,1.37)]
    T.cyl('Rug',(-1.0,-.35,.008),.95,.016,pmat('RugM',(.34,.06,.045),.95,.6,180)); T.cyl('RugIn',(-1.0,-.35,.012),.70,.016,pmat('RugM2',(.45,.32,.14),.95,.6,180)); T.box('SideT',(-2.15,1.45,.36),(.5,.5,.72),W); T.lathe('Lamp',(-2.15,1.45,.72),[(.001,0),(.08,0),(.02,.03),(.02,.20),(.14,.20),(.09,.38)],white)
    for i,(x,h) in enumerate(((-5.5,3.),(-1.5,2.4),(3.2,3.2))): T.box(f'OutHouse{i}',(x,14,h/2-2),(3.6,3,h),wl,0); T.box(f'OutRoof{i}',(x,14,h-1.8),(4.,3.4,.5),pmat(f'OutR{i}',(.16,.055,.035),.7),0)
    if light=='night': T.area('MoonWin',(-1.6,4.6,3.6),(-.1,.6,.6),900,(.45,.60,1.),.9); T.area('RoomFill',(-1.0,-1.6,2.4),(.6,.7,.8),62,(.50,.62,1.),1.6); T.point('LampLt',(-2.15,1.45,1.12),9,(1.,.62,.30),.08)
    else: T.area('SunWin',(-2.6,5.2,3.4),(.2,.2,.5),1500,(1.,.74,.46),.6); T.area('RoomFill',(-.6,-1.7,2.5),(-.2,.8,1.),42,(1.,.88,.74),1.8)
def blanket(s,x0,x1,y,w,z):
    """cloth over a lying body"""
    from char import mkobj; n,m=46,26; vs=[];fs=[]
    for i in range(n+1):
        for j in range(m+1):
            u=x0+(x1-x0)*i/n; v=(j/m-.5)*2; body=math.exp(-(v/.42)**4)*(.215 if u>x0+.35 else .13+.24*(1-abs(u-x0-.12)/.35)); side=-.20*max(0,(abs(v)-.80)/.2); vs.append((u,y+v*w/2,z+.02+body+side+.010*math.sin(u*17+v*5)+.007*math.sin(u*31-v*9)))
    for i in range(n): fs+=[(i*(m+1)+j,(i+1)*(m+1)+j,(i+1)*(m+1)+j+1,i*(m+1)+j+1) for j in range(m)]
    o=mkobj('BlanketCloth',np.array(vs),np.array(fs),G().data.materials['Blanket']); k=o.modifiers.new('t','SOLIDIFY'); k.thickness=.025; k.offset=0; return s.prop(o)
def sip(s,b,n,side,a,d,rz,fy=-.05):
    """bottle tilts to the mouth while drinking, then is gone"""
    key(b,1,rot=(0,0,0)); key(b,a-1,rot=(0,0,0)); s.hold(b,n,side,a,a+d,(-.075 if side=='L' else .075,fy,.045),(-58,0,rz)); key(b,a+d+1,(0,0,-9))
SHELF=((142,34,9,-5,14),(121,39,38,-7,3),(122,40,63,-3,2))      # right arm on each bottle's place (solved on the skeleton), standing at (-1.36,1.36) facing 262
def shelf_arm(a,f,i,hold=4):
    from char import bone
    u,sd,fo,h,ln=SHELF[i]
    for q in(f,f+hold): bone(a.C,'uparm.R',q,(u,0,sd)); bone(a.C,'forearm.R',q,(fo,0,0)); bone(a.C,'hand.R',q,(h,0,0)); a.lean(q,ln)
    a.busy['R']=f+hold
def lie_down(a,f,x,y,z):
    if a.track and f-a.track[-1][0]>1: p=a.pos(f-1); a._place(f-1,p.x,p.y,a.track[-1][2],p.z)
    a.rx=-90; a.place(f,x,y,-90,z); a.fix(f)
# -------------------------------------------------- 4
def s4():
    s=Stage('4','day',4); hide('Table','Chair','TabBowl','Cup','Lamp','Fairy'); bench(-7.1,-.75); s.prop(*[o for o in town() if o.name in('WBucket','WRope')]); bpy=G(); wb=bpy.data.objects['WBucket']; rope=bpy.data.objects['WRope']; bs=[bucket(k) for k in range(5)]; [s.prop(*b) for b in bs]; B=[b[0] for b in bs]; hat=bucket(9,False,1.95); s.prop(*hat); hat=hat[0]; s.root()
    for o in B+[hat]: key(o,1,(0,0,-9))
    Y,O,CA,D=s.cast('Youness','OldMan','ChatA','DinerB'); s.nose('Youness',8.5); wx,wy=-4.6,-.9; Y.place(1,-3.55,-1.62,66); O.place(1,-2.62,-1.42,-80); CA.place(1,-7.45,-.80,0,-.375); D.place(1,-6.8,-.80,0,-.375); s.all_start(); CA.sit(); D.sit(); CA.gaze(5,(-4.6,-1.4,1.3)); D.gaze(5,(-4.6,-1.4,1.3))
    yh=(-3.55,-1.62,1.5); oh=(-2.62,-1.42,1.5); oc=((-3.95,-2.55,1.55),(-2.70,-1.45,1.46),50,2.8,(-2.7,-1.45,1.5)); yc=((-2.35,-2.72,1.55),(-3.50,-1.60,1.45),50,2.8,(-3.5,-1.6,1.5))
    s.shot('second_task',(-3.1,-4.6,1.6),(-3.35,-1.3,1.28),40,4,(-3.1,-1.5,1.4),full=True,push=(1.,1.07,.5,.42)); Y.gaze(3,oh); O.gaze(3,yh); s.wait(.7); O.hand(s.t+40,'point','R',30); s.say('d1',to=yh,energy=.8); O.relax(s.t,'R'); s.wait(.2)
    s.shot('only_five',*yc,['Youness','OldMan']); s.wait(.25); Y.feel(s.t,smirk=1,one=1.3,smile=.3); s.say('d2',to=oh); s.wait(.6)
    # rope
    s.shot('well',(-1.75,-4.3,1.75),(-5.0,-1.0,1.12),36,5.6,(-4.6,-1.4,1.2),['Youness','ChatA','DinerB'],full=True,push=(1.,1.07,.45,.5)); a=s.t; Y.place(a-1,-4.35,-1.78,-8+180); Y.gaze(a,(-4.6,-.9,.9)); Y.feel(a,smile=0,smirk=0,one=0)
    key(wb,a,(wx,wy,1.12)); key(wb,a+10,(wx,wy,1.12)); key(wb,a+26,(wx,wy,-.55)); key(wb,a+62,(wx,wy,-.55)); key(wb,a+140,(wx,wy,1.12)); 
    for f,z in((a,1.),(a+10,1.),(a+26,3.),(a+62,3.),(a+140,1.)): rope.scale.z=z*.8; rope.location.z=1.75-.4*z*.8; rope.keyframe_insert('scale',frame=f); rope.keyframe_insert('location',frame=f)
    s.fx('rope',a+8); splash(s,wx,wy,.35,a+27,12,3.); [s.fx('creak',a+62+16*i,.45) for i in range(5)]; Y.gaze(a+30,(wx,wy,.5)); D.react(a+30,'jump')
    from acting import arm
    for i in range(10): f=a+60+8*i; arm(Y.C,f,'reach' if i%2 else 'both','L'); arm(Y.C,f,'both' if i%2 else 'reach','R'); Y.lean(f,8 if i%2 else -6,6 if i%2 else -6)
    Y.busy={'L':a+146,'R':a+146}; Y.lean(a+146,0); s.wait(6)
    def carry(k,f0,f1): Y.hand(f0-9 if f0>9 else f0,'both','L',f1-f0); Y.hand(f0-9 if f0>9 else f0,'both','R',f1-f0); s.hold(B[k],'Youness','B',f0,f1,(0,-.02,-.23))
    from acting import ARMS
    s.shot('one',(-2.95,-3.05,1.52),(-4.28,-1.86,1.42),46,2.8,None,['Youness']); a=s.t; Y.place(a-1,-4.35,-1.92,48); Y.busy={'L':a-20,'R':a-20}; [arm(Y.C,a+q,'both',sd) for q in(-1,30) for sd in'LR']; key(B[0],a-1,(0,0,-9)); s.hold(B[0],'Youness','B',a,a+34,(0,-.02,-.23)); Y.gaze(a-6,(-3.1,-2.8,1.5)); Y.feel(a,smile=.9,up=.5); s.wait(.3); s.say('d3'); s.wait(.1)
    def trudge(k,a,x0,x1,y,d):
        key(B[k],a-2,(0,0,-9)); Y.place(a-1,x0,y,90); Y.walk(a,a+d,(x1,y),per=22); [arm(Y.C,a+q,'both',sd) for q in range(0,d+9,3) for sd in'LR']; key(B[k],a-1,(0,0,-9),(0,0,0)); [Y.lean(a+q,10+3*math.sin(q),6*math.sin(q*.28),5*math.cos(q*.28)) for q in range(0,d,5)]; s.hold(B[k],'Youness','B',a,a+d+4,(0,-.02,-.23)); Y.gaze(a,(x1+1,y,1.2)); Y.feel(a,op=1.2,up=.8,frown=.5,smile=0)
    s.shot('carry',(-2.6,-6.3,1.6),(-2.7,-1.9,1.05),36,5.6,None,['Youness','OldMan'],full=True,push=(1.,1.08,.5,.55)); a=s.t; O.place(a-1,-1.45,-1.25,-28); O.gaze(a,(-3,-2,1.4)); trudge(0,a,-4.1,-2.05,-2.15,96); [splash(s,-3.9+.5*i,-2.35,1.1,a+14+24*i,5,1.6,'c') for i in range(4)]; key(B[0],a+112,(-2.0,-1.95,0)); Y.lean(a+104,30); Y.lean(a+122,0); s.wait(4.9)
    # slip
    s.shot('two',(-2.0,-5.7,1.35),(-2.85,-1.95,.90),38,4,None,['Youness','OldMan'],full=True,push=(1.,1.06,.45,.55)); a=s.t; key(B[0],a-1,(-1.35,-1.95,0)); trudge(1,a,-4.3,-2.95,-2.15,52); s.wait(.5); s.say('d4'); f=a+54; Y.feel(f,4,op=1.5,up=1.8,frown=0); Y.lean(f,8); Y.lean(f+6,-34); Y.place(f+4,-2.95,-2.15,90); 
    for q,x,z in((0,-2.95,0),(6,-2.82,.10),(13,-2.75,-.78)): Y._place(f+4+q,x,-2.15,90,z)
    from char import bone
    for sd in'LR': bone(Y.C,f'thigh.{sd}',f+4,(6,0,0)); bone(Y.C,f'shin.{sd}',f+4,(-8,0,0)); bone(Y.C,f'thigh.{sd}',f+16,(86,0,-6 if sd=='L' else 6)); bone(Y.C,f'shin.{sd}',f+16,(-8,0,0)); arm(Y.C,f+8,'up',sd); arm(Y.C,f+20,'rest',sd)
    Y.lean(f+18,4); key(B[1],f+2,rot=(0,0,0)); key(B[1],f+6,(-2.6,-2.15,1.5)); key(B[1],f+13,(-2.65,-2.15,2.1),(150,0,0)); key(B[1],f+14,(0,0,-9),(0,0,0)); key(hat,f+13,(-2.68,-2.15,2.1),(150,0,0)); hat0=f+20; splash(s,-2.7,-2.15,1.0,f+20,16,2.6,'s'); s.fx('thud',f+17); s.fx('bonk',f+21); O.react(f+22,'no'); s.t=f+34; s.wait(.3)
    s.shot('still_two',(-1.35,-3.15,.92),(-2.70,-2.13,.76),50,2.8,None,['Youness'],push=(1.,1.05,.5,.42)); a=s.t; Y._place(a,-2.75,-2.15,58,-.78);  Y.gaze(a-6,(-1.4,-3.1,.95)); Y.feel(a-2,op=.65,low=.4,up=-.2,frown=.5,one=.6); s.fx('drip',a+8); s.fx('drip',a+22); s.wait(1.0); s.say('d5',energy=.4); s.wait(.9)
    # three quick ones
    for sd in'LR': bone(Y.C,f'thigh.{sd}',s.t,(0,0,0)); bone(Y.C,f'shin.{sd}',s.t,(0,0,0))
    s.hold(hat,'Youness','H',hat0,s.t-1,(0,-.055,.245),(180,6,0)); key(hat,s.t,(0,0,-9)); a=s.t; Y.place(a,-4.35,-1.78,172); Y.feel(a,3,op=1.,low=0,up=0,frown=.4,one=0)
    s.shot('three',(-3.1,-2.9,1.6),(-4.45,-1.35,1.25),44,2.8,None,['Youness']); s.fx('splash',a+4,.6); [(arm(Y.C,a+6*i,'reach' if i%2 else 'both','L'),arm(Y.C,a+6*i,'both' if i%2 else 'reach','R'),Y.lean(a+6*i,8 if i%2 else -6)) for i in range(8)]; [s.fx('creak',a+12*i,.4) for i in range(3)]; s.wait(1.6)
    a=s.t; Y.lean(a,0); s.shot('four',(-1.6,-3.6,1.5),(-2.75,-2.1,1.22),44,2.8,None,['Youness','OldMan']); trudge(3,a,-3.5,-2.72,-2.15,34); splash(s,-2.9,-2.35,1.1,a+16,6,1.6,'f'); s.wait(1.7)
    a=s.t; s.shot('five',(-.9,-3.7,.75),(-1.9,-2.0,.45),44,2.8,None,['Youness'],push=(1.,1.08,.5,.6)); xs=[-1.0-.38*i for i in range(5)]; [key(B[i],a-1,(xs[i],-1.95,0)) for i in range(4)]; key(B[1],a-1,(xs[1],-1.95,0),(0,0,0)); Y.place(a-1,-3.0,-1.95,90); Y.lean(a-1,40); key(B[4],a-1,(xs[4]+.0,-1.95,.45)); key(B[4],a+12,(xs[4],-1.95,0)); s.fx('thud',a+12,.7); splash(s,xs[4],-1.95,.3,a+13,7,1.6,'v'); [arm(Y.C,a+q,'both',sd) for q in(-1,12) for sd in'LR']; [arm(Y.C,a+30,'rest',sd) for sd in'LR']; Y.lean(a+30,20); s.wait(1.7)
    s.shot('i_count_five',(-1.85,-5.5,1.6),(-1.9,-1.8,.82),37,4,None,['Youness','OldMan'],full=True,push=(1.,1.07,.5,.5)); a=s.t; Y.place(a-1,-3.05,-1.95,82); O.place(a-1,-1.75,-1.22,-18); Y.lean(a,16); Y.busy={'L':a,'R':a}; Y.gaze(a,(-1.75,-1.3,1.5)); O.gaze(a,(-1.8,-1.95,.2)); s.wait(.7); O.hand(s.t-8,'palm','R',50); s.say('d6',to=(-3.05,-1.95,1.5),energy=.8); s.wait(.2)
    s.shot('arms_disagree',(-1.75,-2.95,1.45),(-3.0,-1.97,1.36),50,2.8,None,['Youness'],push=(1.,1.05,.5,.42)); s.wait(.2); Y.feel(s.t,frown=.5,op=.8,up=.3,tilt=-8); Y.hand(s.t,'shrug','L',30,k=.6); Y.hand(s.t,'shrug','R',30,k=.6); s.say('d7',to=(-1.75,-1.3,1.5)); s.wait(1.1); s.save()
# -------------------------------------------------- 5a  evening: the last task + day 1
def s5a():
    s=Stage('5a','evening',5); Y,O,K_=s.cast('Youness','OldMan','Keeper'); s.nose('Youness',8.5); s.root(); O.place(1,-1.30,-.60,97); Y.place(1,-.42,-.54,-84); K_.place(1,1.05,1.32,0); s.all_start()
    oh=(-.42,-.54,1.5); yh=(-1.3,-.60,1.5); oc=((.00,-1.62,1.54),(-1.22,-.61,1.46),52,2.8,(-1.25,-.62,1.5)); yc=((-1.74,-1.58,1.54),(-.46,-.56,1.46),52,2.8,(-.45,-.56,1.5))
    s.shot('last_task',*oc,['OldMan','Youness'],push=(1.,1.09,.42,.42)); O.gaze(2,oh); Y.gaze(2,yh); s.wait(.4); s.say('e1',to=oh,g={'R':'palm'},energy=.8); s.wait(.3)
    s.shot('swallow',*yc,['Youness','OldMan'],push=(1.,1.07,.55,.42)); f=s.t; Y.feel(f,op=1.35,up=1.2,tilt=-8); Y.react(f+14,'nod'); from char import K; [K(Y.C,'press',f+t,v) for t,v in((8,0),(14,.8),(24,0))]; s.fx('gulp',f+15); s.wait(1.8)
    a=s.t; s.shot('good_soup',(2.05,-2.05,1.58),(.78,.35,1.36),42,2.8,(.5,.2,1.4),['Youness','Keeper'],card='DAY 1',push=(1.,1.05,.5,.42)); O.place(a-1,-9,-6,0); Y.place(a-1,.42,-.20,148); K_.place(a-1,1.05,1.12,20); kh=(1.05,1.12,1.5); yh2=(.42,-.2,1.5); Y.feel(a-2,op=1.,up=0,tilt=0); Y.gaze(a-8,(.6,.4,1.05)); K_.gaze(a-8,yh2); K_.feel(a,smile=.8,up=.6); s.wait(.7); s.say('e2',to=yh2); s.wait(.1)
    s.shot('fight',(1.42,1.02,1.60),(.44,-.18,1.47),50,2.8,None,['Youness'],card='DAY 1',push=(1.,1.12,.5,.42)); f=s.t; Y.gaze(f-7,kh); Y.feel(f,frown=0,smile=.7,tilt=-10,up=.8,op=1.2); from char import look
    for t in range(6,56,4): Y.C.rig['nose_length_m']=.085+(.0022 if (t//4)%2 else -.0012); Y.C.rig.keyframe_insert('["nose_length_m"]',frame=f+t)
    Y.C.rig['nose_length_m']=.085; Y.C.rig.keyframe_insert('["nose_length_m"]',frame=f+5); Y.C.rig.keyframe_insert('["nose_length_m"]',frame=f+58); s.fx('tremble',f+6,.6); look(Y.C,f+20,0,14,8); look(Y.C,f+44,0,14,8); s.wait(2.5); Y.feel(s.t-8,smile=.3,op=.95,tilt=0,up=.4); s.say('e3',to=kh); s.wait(.9); s.save()
# -------------------------------------------------- 5b  days 2, 3, 4
def s5b():
    s=Stage('5b','day',6); hide('Table','Chair','TabBowl','Cup','Lamp','Fairy'); open_door(2,-8.882,.40); s.root(); Y,H,M,J,WB=s.cast('Youness','ChatA','Mia','Johnny','WalkB'); s.nose('Youness',8.5); s.nose('Mia',17.5); s.nose('Johnny',415)
    Y.place(1,1.30,-2.1,-90); H.place(1,.42,-2.1,90); M.place(1,-8.88,-.32,0); J.place(1,14,8,0); WB.place(1,4.5,-3.9,-90); s.all_start(); hh=(.42,-2.1,1.5); yh=(1.3,-2.1,1.5)
    s.shot('my_hat',(.86,-4.2,1.55),(.86,-2.1,1.43),48,2.8,None,['Youness','ChatA','WalkB'],card='DAY 2',push=(1.,1.06,.5,.42)); WB.walk(2,200,(-3.5,-3.9)) if False else None; H.gaze(2,yh); Y.gaze(2,hh); H.feel(2,smile=.8,up=.6); H.hand(6,'up','R',40); s.wait(.5); s.say('e4',to=yh); f=s.t; Y.gaze(f,(.42,-2.1,1.82)); Y.feel(f,one=1.4,op=.9); s.wait(1.3); Y.feel(s.t-6,smile=.5,one=.4); s.say('e5',to=hh,g={'L':'palm'}); H.gaze(s.t-6,yh); H.feel(s.t-4,smile=0,frown=.4,one=1.2); s.wait(.9)
    a=s.t; mh=(-8.88,-.32,1.5); yh=(-8.75,-1.42,1.5); Y.place(a-1,-8.75,-1.42,176); Y.busy={'L':a,'R':a}
    s.shot('miss_me',(-9.72,-2.35,1.55),(-8.83,-.38,1.44),50,2.8,None,['Mia','Youness'],card='DAY 3',push=(1.,1.05,.5,.42)); M.gaze(a-6,yh); M.feel(a-6,smile=.9,up=.5); Y.gaze(a-8,mh); s.wait(.4); s.say('e6',to=yh,g={'R':'chest'}); s.wait(.0)
    s.shot('yes',(-7.72,-.36,1.55),(-8.72,-1.38,1.46),50,2.8,None,['Youness','Mia'],card='DAY 3'); s.wait(.15); Y.feel(s.t-6,one=0,op=1.1,up=.4,smile=.3); s.say('e7',to=mh,gap=.3); s.shot('that_was_fast',(-9.72,-2.35,1.55),(-8.83,-.38,1.44),50,2.8,None,['Mia','Youness'],card='DAY 3',push=(1.05,1.09,.5,.42)); M.feel(s.t-3,one=1.2,smirk=.8,smile=.4); s.wait(.2); s.say('e8',to=yh); s.shot('easy',(-7.72,-.36,1.55),(-8.72,-1.38,1.46),50,2.8,None,['Youness','Mia'],card='DAY 3',push=(1.03,1.08,.5,.42)); Y.feel(s.t,smile=1.,squint=.5,up=.5); Y.react(s.t+8,'nod'); s.wait(1.4)
    # day 4: singing
    a=s.t; J.place(a-1,-2.2,-2.35,72); Y.place(a-1,-.15,-1.62,-72); yh=(-.15,-1.62,1.5); jh=(-2.2,-2.35,1.5); J.gaze(a-8,(2.5,-2.9,1.6)); J.h=(-7,0,0); Y.gaze(a-8,jh); Y.feel(a-2,smile=0,squint=0,frown=.6,op=.7,low=.4,up=-.2)
    s.shot('singer',(-.2,-6.3,1.6),(-.55,-2.0,1.12),36,5.6,None,['Johnny','Youness','ChatA'],full=True,card='DAY 4',push=(1.,1.08,.45,.5)); H.place(a-1,2.9,-1.5,-90); H.gaze(a,(-2,-2.3,1.5)); J.busy={'L':a,'R':a}; J.hand(a,'open','L',44); J.hand(a,'chest','R',44); from char import K,bone
    for t in range(0,48,6): K(J.C,'jaw_open',a+t,.95 if (t//6)%2 else .45); K(J.C,'round',a+t,.7); bone(J.C,'head',a+t,(-9-5*math.sin(t*.4),4*math.sin(t*.3),6*math.sin(t*.25)))
    [K(J.C,k,a+52,0) for k in('jaw_open','round')]; bone(J.C,'head',a+54,(-5,0,0)); s.fx('singing',a,.8); Y.hand(a+4,'nose','L',34,k=.8); H.react(a+10,'no'); H.walk(a+24,a+90,(7.5,-1.6)); s.wait(2.2); J.feel(s.t,smile=1,up=.8); s.say('e9',g={'L':'open'}); s.wait(.2)
    s.shot('long_pause',(-1.35,-2.95,1.55),(-.20,-1.63,1.47),52,2.8,None,['Youness'],card='DAY 4',push=(1.,1.13,.5,.42)); f=s.t; Y.relax(f-10,'L',6); Y.gaze(f-8,jh); Y.feel(f,op=1.3,up=.9,tilt=-9,frown=.3); look=__import__('char').look; look(Y.C,f+18,18,0); look(Y.C,f+30,-18,3); look(Y.C,f+46,0,0); s.fx('dog',f+24,.6); s.wait(2.4); Y.feel(s.t-8,smile=.5,op=1.,tilt=0); s.say('e10',to=jh); s.wait(1.); s.save()
# -------------------------------------------------- 5c  day 5: the broken bowl
def s5c():
    s=Stage('5c','night',7); from town import bowl; bpy=G(); into_town(); br=[bowl(f'Broken{i}',(0,0,0),bpy.data.materials['CeramicRed'],1.12) for i in range(2)]
    import bmesh
    for i,o in enumerate(br):
        b=bmesh.new(); b.from_mesh(o.data); bmesh.ops.bisect_plane(b,geom=b.verts[:]+b.edges[:]+b.faces[:],plane_co=(0,.012,0),plane_no=(.15,1 if i==0 else -1,.1),clear_outer=True); b.to_mesh(o.data); b.free()
    s.prop(*br); s.root(); K_,A,B,Y,WA=s.cast('Keeper','DinerA','DinerB','Youness','WalkA'); s.nose('Youness',8.5); K_.place(1,.20,1.12,0); A.place(1,1.08,-.22,180,-.20); B.place(1,1.68,-.22,180,-.20); WA.place(1,-.78,-.30,166); Y.place(1,-.05,-.42,178); s.all_start(); A.sit(); B.sit(); kh=(.2,1.12,1.5)
    c=((-.55,1.02,1.62),(.75,-.30,1.36),36,4,(.6,-.3,1.45))
    s.shot('who_broke',(.30,-1.95,1.56),(.20,1.08,1.40),56,2.8,None,['Keeper'],card='DAY 5',push=(1.,1.05,.5,.45)); a=s.t; [arm_(K_,a,'open',sd,.9) for sd in'LR']; s.hold(br[0],'Keeper','L',1,200,(0,-.06,.03),(0,25,8)); s.hold(br[1],'Keeper','R',1,200,(0,-.06,.03),(0,-25,-8)); K_.gaze(3,(.3,-1.6,1.5)); K_.feel(1,frown=.8,tilt=8,op=.9); s.wait(.4); s.say('e11',energy=1.1); s.wait(.2)
    s.shot('everyone_points',(.55,1.72,1.72),(.50,-.34,1.30),25,5.6,(.4,-.3,1.45),['DinerA','DinerB','Youness','WalkA'],card='DAY 5',push=(1.,1.06,.5,.45)); f=s.t; [x.gaze(f-8,kh) for x in(A,B,Y,WA)]; A.gaze(f+8,(1.68,-.22,1.3)); A.hand(f+6,'point','R',44); B.gaze(f+11,(1.08,-.22,1.3)); B.hand(f+9,'point','L',44); WA.gaze(f+14,(1.08,-.22,1.3)); WA.hand(f+11,'point','R',44); [s.lie(n,f+22+5*i) for i,n in enumerate(('DinerA','DinerB','WalkA'))]; Y.gaze(f+30,(1.2,-.2,1.4)); Y.gaze(f+46,(-.8,-.3,1.4)); Y.feel(f+20,op=1.3,up=1.); s.wait(3.)
    s.shot('i_did',(.42,1.02,1.60),(-.05,-.40,1.46),50,2.8,None,['Youness','WalkA'],card='DAY 5',push=(1.,1.09,.5,.42)); s.wait(.5); Y.feel(s.t-6,op=1.,tilt=-10,up=.5,frown=.3); s.say('e12',to=kh,g={'R':'chest'},energy=.7); s.wait(1.1); s.save()
def arm_(a,f,name,sd,k=1.): from acting import arm; arm(a.C,f,name,sd,k); a.__dict__['p'+sd]=name; a.busy[sd]=f+1
# -------------------------------------------------- 5d  day 6: awake in bed
def s5d():
    s=Stage('5d','night',8,town=False); bedroom('night'); s.root(); Y,=s.cast('Youness'); s.nose('Youness',8.5); lie_down(Y,1,.16,.95,.66); s.all_start(); blanket(s,.0,1.28,.95,1.0,.56); from char import bone,look,lids
    s.shot('awake',(.15,-1.55,1.95),(1.05,.85,.72),36,4,(1.5,.9,.8),card='DAY 6',push=(1.,1.10,.62,.5)); s.fx('rain_on',1); bone(Y.C,'head',1,(0,0,0)); Y.h=(0,0,0); Y.hand(26,'nose','R',46); look(Y.C,30,0,0); look(Y.C,40,0,14,9); look(Y.C,70,0,14,9); look(Y.C,78,0,0); Y.feel(1,op=1.3,up=.7,tilt=-6); bone(Y.C,'head',82,(0,0,0)); bone(Y.C,'head',92,(0,36,0)); Y.relax(80,'R'); Y.feel(94,op=1.4,up=1.,frown=.3); s.fx('sigh',98,.6); s.wait(5.); s.save()
# -------------------------------------------------- 6a  day 7 + the doses
def s6a():
    s=Stage('6a','evening',9); bs=[bottle(i) for i in range(3)]; [s.prop(*b) for b in bs]; s.root(); Y,O,K_,D=s.cast('Youness','OldMan','Keeper','DinerB'); s.nose('Youness',8.5); O.place(1,-1.30,-.70,97); Y.place(1,-6.6,-1.9,90); K_.place(1,.6,1.35,-10); D.place(1,1.68,-.22,180,-.20); s.all_start(); D.sit(); import npc; npc.eat(D.C,1,300,np.random.default_rng(3),62)
    oh=(-.42,-.64,1.5); yh=(-1.3,-.70,1.5); oc=((.02,-1.72,1.54),(-1.22,-.71,1.44),50,2.8,(-1.25,-.72,1.5)); yc=((-1.74,-1.68,1.54),(-.46,-.66,1.46),52,2.8,(-.45,-.66,1.5))
    Y.place(1,-4.4,-1.6,90); s.shot('day7',(-1.9,-6.2,1.65),(-1.25,-.5,1.35),36,5.6,(-1,-.7,1.4),full=True,card='DAY 7',push=(1.,1.10,.5,.5)); Y.walk(2,78,(-2.18,-.78),rz_end=94); O.turn(40,-97); O.gaze(46,(-2.18,-.78,1.5)); Y.gaze(4,yh); s.wait(3.6)
    yh2=(-2.18,-.78,1.5); s.shot('seven_days',(-2.62,-1.86,1.54),(-1.36,-.72,1.45),50,2.8,None,['OldMan','Youness'],push=(1.,1.06,.55,.42)); O.feel(s.t,smile=.8,op=.85); s.wait(.2); s.say('e13',to=yh2,energy=.8); s.shot('it_wanted_to',(-.86,-1.82,1.54),(-2.12,-.80,1.46),52,2.8,None,['Youness','OldMan']); s.wait(.3); Y.feel(s.t-4,smirk=.8,smile=.5,one=.8); s.say('e14',to=yh); s.wait(.7)
    a=s.t; s.shot('three_bottles',(-1.98,-1.62,1.42),(-1.62,-.80,1.16),50,2.8,(-1.6,-.85,1.15),['OldMan'],push=(1.,1.10,.5,.5)); O.busy={'L':a,'R':a}; O.hand(a-6,'both','L',250); O.hand(a-6,'both','R',250); 
    for i,b in enumerate(bs): key(b[0],1,(0,0,-9)); key(b[0],a-3,(0,0,-9)); s.hold(b[0],'OldMan','L',a-2,a+330,((i-1)*.011,-.010-(i-1)*.052,.024)); b[0].scale=(.8,)*3
    O.gaze(a-8,(-1.65,-.85,1.1)); s.fx('shimmer',a+2,.6); s.wait(1.9)
    s.shot('be_careful',(-2.62,-1.86,1.54),(-1.36,-.72,1.40),46,2.8,None,['OldMan','Youness'],push=(1.,1.12,.55,.42)); O.feel(s.t,smile=.2,tilt=4,op=.95); Y.gaze(s.t-6,(-1.65,-.85,1.15)); s.say('f1',to=yh2,energy=.7); s.wait(.3); s.shot('i_mean_it',(-.86,-1.82,1.54),(-2.12,-.80,1.46),52,2.8,None,['Youness','OldMan'],push=(1.,1.06,.5,.42)); Y.feel(s.t-3,smirk=0,smile=.8,one=0,up=.6,tilt=-6); s.wait(.3); s.say('f2',to=yh,g={'R':'chest'},energy=.7); Y.react(s.t-12,'nod'); s.wait(.7); s.save()
# -------------------------------------------------- 6b  tomorrow, I'll decide
def s6b():
    s=Stage('6b','night',10,town=False); bedroom('night'); bs=[bottle(i) for i in range(3)]; [s.prop(*b) for b in bs]; import town as T; into_town(); T.point('MedGlow',(-1.62,1.60,1.70),2.2,(.25,1.,.85),.05); s.root(); Y,=s.cast('Youness'); s.nose('Youness',8.5); Y.place(1,1.9,-1.2,-90); s.all_start(); sx=[-1.74,-1.60,-1.46]; from char import bone,lids
    s.shot('shelf',(-1.95,-1.95,1.82),(-1.02,1.2,1.26),31,4,(-1.1,1.,1.4),full=True,push=(1.,1.07,.55,.45)); Y.walk(2,60,(-1.36,1.36),rz_end=262); Y.feel(1,smile=.9,up=.4); Y.gaze(56,(-1.7,1.7,1.6)); arm_(Y,69,'rest','R'); Y.lean(69,0); [shelf_arm(Y,f,i) for i,f in enumerate((80,94,108))]; arm_(Y,124,'rest','R'); Y.lean(124,0)
    for i,b in enumerate(bs): s.hold(b[0],'Youness','R',1,81+14*i,((i-1)*.045,-.05,-.03)); key(b[0],84+14*i,(sx[i],1.72,1.573)); s.fx('clink',84+14*i,.6)
    Y.react(118,'nod'); s.wait(6.)
    a=s.t; lie_down(Y,a-1,.16,.95,.66); Y.lean(a-1,0); Y.busy={'L':a-14,'R':a-14}; arm_(Y,a-1,'rest','L'); bl=blanket(s,.0,1.28,.95,1.0,.56); key(bl,1,(0,0,-9)); key(bl,a-1,(0,0,0)); bone(Y.C,'head',a-1,(0,-14,0)); Y.h=(0,-14,0)
    s.shot('tomorrow',(.55,-.75,1.45),(1.55,.88,.82),44,2.8,(1.6,.9,.8),push=(1.,1.07,.6,.5)); Y.feel(a-2,smile=.5,op=.8,up=.2); s.wait(.7); s.say('f3',energy=.4); f=s.t; Y.feel(f,14,smile=.5,op=.45); lids(Y.C,f+22,.45); lids(Y.C,f+34,0); [lids(Y.C,q,0) for q in range(f+38,f+260,20)]; s.end=f+30; s.wait(1.7)
    s.shot('glow',(-.70,.05,1.62),(-1.56,1.70,1.60),56,2.8,(-1.6,1.72,1.62),[],push=(1.,1.16,.55,.5)); s.fx('shimmer',s.t+6,.7); s.wait(3.6); s.save()
# -------------------------------------------------- 7a  morning: the first dose
def s7a():
    s=Stage('7a','morning',11,town=False); bedroom('morning'); bs=[bottle(i) for i in range(3)]; [s.prop(*b) for b in bs]; s.root(); Y,=s.cast('Youness'); s.nose('Youness',8.5); Y.place(1,-1.36,1.36,262); s.all_start(); [key(b[0],1,(x,1.72,1.573)) for b,x in zip(bs,(-1.74,-1.60,-1.46))]
    s.shot('sunrise',(-1.95,-1.95,1.78),(-.95,1.2,1.30),31,4,(-1.1,1.,1.4),full=True,push=(1.,1.08,.5,.45)); s.fx('birds',1,.7); Y.gaze(4,(-1.74,1.7,1.6)); arm_(Y,14,'rest','R'); Y.lean(14,0); shelf_arm(Y,28,0,5); arm_(Y,46,'rest','R'); Y.lean(46,0); key(bs[0][0],31,(-1.74,1.72,1.573)); s.hold(bs[0][0],'Youness','R',34,119,(0,-.02,-.03)); Y.turn(48,383,14); Y.walk(62,100,(-.55,-.50),rz_end=0); Y.hand(110,'palm','R',12); s.wait(5.)
    a=s.t; c=((-.55,-2.02,1.56),(-.55,-.50,1.46),50,2.8,(-.55,-.6,1.5)); s.shot('drink',*c,push=(1.,1.06,.5,.42)); Y.place(a-1,-.55,-.50,0); Y.gaze(a-8,(-.55,-2.,1.5)); Y.hand(a-8,'drink','L',36); sip(s,bs[0][0],'Youness','L',a-1,46,0); Y.feel(a,op=.9,up=.4); from char import bone; [bone(Y.C,'head',a+t,(p,0,0)) for t,p in((10,0),(18,-22),(38,-22),(48,0))]; Y.feel(a+18,op=.3); Y.feel(a+42,op=1.3,up=1.); s.fx('gulp',a+22); s.fx('gulp',a+32); Y.relax(a+44,'L'); s.wait(2.2)
    a=s.t; s.shot('transform',(-1.28,-1.68,1.55),(-.58,-.62,1.48),54,2.8,None,push=(1.,1.10,.5,.42)); Y.gaze(a-10,(-.55,-2.,1.5)); Y.feel(a,op=1.4,up=1.5); from char import look; look(Y.C,a+10,0,13,14); look(Y.C,a+50,0,13,8); look(Y.C,a+62,0,0); s.fx('medicine',a+12); Y.dose(a+12,46); s.wait(3.2)
    s.shot('my_face',*c,push=(1.02,1.10,.5,.42)); Y.hand(s.t-4,'nose','R',22); Y.feel(s.t+4,smile=.6,op=1.25,up=1.2); s.wait(1.3); Y.relax(s.t-6,'R'); s.say('g1',energy=.8); Y.feel(s.t,smile=1.,squint=.6,op=.95); s.wait(1.2); s.save()
# -------------------------------------------------- 7b  Mia
def s7b():
    s=Stage('7b','morning',12); hide('Fairy'); open_door(2,-8.882,.40,leaf=False); bs=[bottle(i) for i in range(2)]; [s.prop(*b) for b in bs]; s.root(); Y,M,J,CB=s.cast('Youness','Mia','Johnny','ChatB'); s.nose('Youness',3); s.nose('Mia',17.5); s.nose('Johnny',415); s.nose('ChatB',10.5); s.end=2400
    [key(b[0],1,(0,0,-9)) for b in bs]; mh=(-8.88,-.22,1.5); yh=(-8.72,-1.38,1.5); M.place(1,-8.88,-.22,0); Y.place(1,-5.0,-1.7,-90); J.place(1,-30,8,0); CB.place(1,-4.2,-2.6,-60); s.all_start(); mc=((-9.72,-2.28,1.55),(-8.84,-.28,1.44),50,2.8,(-8.85,-.3,1.5)); yc=((-7.70,-.30,1.55),(-8.70,-1.34,1.46),50,2.8,(-8.7,-1.35,1.5)); tw=((-7.15,-2.75,1.55),(-8.75,-.78,1.40),46,2.8,(-8.8,-.8,1.45))
    s.shot('door_opens',(-5.9,-5.1,1.7),(-8.2,-.7,1.28),38,5.6,(-8.5,-.8,1.4),['Youness','Mia','ChatB'],full=True,push=(1.,1.08,.45,.45)); Y.walk(2,70,(-8.72,-1.38),rz_end=176-360); Y.feel(1,smile=.8); M.gaze(3,(-6,-1.6,1.5)); M.feel(3,smile=.6); M.gaze(50,yh); M.react(66,'jump'); s.wait(3.5)
    s.shot('where_did_it_go',*mc,['Mia','Youness'],push=(1.,1.06,.5,.42)); Y.gaze(s.t-10,mh); M.feel(s.t,op=1.45,up=1.7,smile=0); s.wait(.3); s.say('g2',to=yh,g={'R':'point'},energy=1.2); s.shot('i_told_the_truth',*yc,['Youness','Mia']); s.wait(.25); Y.feel(s.t,smile=.6,up=.3); s.say('g3',to=mh,g={'L':'palm'}); s.shot('how_was_it',*mc,['Mia','Youness'],push=(1.03,1.07,.5,.42)); M.feel(s.t-4,op=1.1,up=.5,one=.5); s.wait(.15); s.say('g4',to=yh,energy=.7)
    s.shot('strange_then_quiet',*yc,['Youness','Mia'],push=(1.,1.11,.5,.42)); s.wait(.4); Y.feel(s.t-4,smile=.2,tilt=-5); s.say('g5',to=mh,energy=.7); s.wait(.4)
    s.shot('confession',*mc,['Mia','Youness'],push=(1.02,1.12,.5,.42)); f=s.t; M.gaze(f+2,(-8.8,-1.0,.6),12); M.feel(f,10,op=.8,up=.4,tilt=-13,frown=.6,one=0); s.wait(2.); s.say('g6',energy=.6); M.gaze(s.t-6,yh); s.wait(.3); s.shot('i_know',*yc,['Youness','Mia'],push=(1.04,1.08,.5,.42)); Y.feel(s.t-4,smile=.9,op=.9,up=.3,tilt=0); s.wait(.45); s.say('g7',to=mh,energy=.5); s.wait(.3)
    a=s.t; s.shot('gift',*tw,['Youness','Mia'],push=(1.,1.07,.5,.45)); Y.busy={'L':a-20,'R':a-20}; Y.hand(a-8,'both','L',58); s.hold(bs[0][0],'Youness','L',a-1,a+50,(0,-.02,-.03)); g0=a+52; s.wait(.3); s.say('g8',to=mh); M.gaze(s.t-22,(-8.75,-.9,1.1)); M.feel(s.t-14,op=1.35,up=1.3,frown=0,tilt=-4,smile=.4); M.hand(a+30,'both','R',30); s.wait(1.2)
    a=s.t; s.shot('mia_drinks',*mc,['Mia'],push=(1.,1.08,.5,.42)); from char import bone,look; M.busy['R']=a-10; M.gaze(a-10,(-9.2,-1.6,1.5)); M.hand(a-4,'drink','R',30); s.hold(bs[0][0],'Mia','R',g0,a-2,(0,-.02,-.03)); sip(s,bs[0][0],'Mia','R',a-1,40,0); [bone(M.C,'head',a+t,(p,M.h[1],0)) for t,p in((8,0),(16,-20),(32,-20),(42,0))]; M.feel(a+14,op=.3,smile=0); M.feel(a+36,op=1.45,up=1.6); s.fx('gulp',a+18); s.fx('gulp',a+28); M.relax(a+36,'R'); s.fx('medicine',a+50); M.dose(a+50,58); look(M.C,a+54,0,13,12); look(M.C,a+100,0,13,7); look(M.C,a+112,0,0); s.wait(5.)
    M.gaze(s.t-6,(-8.8,-.75,0.),7); s.wait(.5); M.feel(s.t-4,smile=1.,op=1.2,up=1.2); s.say('g9',g={'L':'open','R':'open'},energy=1.3); M.gaze(s.t-4,yh); s.wait(.7)
    a=s.t; s.shot('one_left',(-8.85,-4.35,1.56),(-8.80,-.9,1.38),44,2.8,(-8.8,-1.0,1.45),['Youness','Mia','Johnny'],push=(1.,1.07,.5,.42)); Y.place(a-1,-9.28,-1.42,60); M.place(a-1,-8.34,-1.42,-60); yh=(-9.28,-1.42,1.5); mh=(-8.34,-1.42,1.5); Y.gaze(a-8,mh); M.gaze(a-8,yh); Y.busy['R']=a-10; Y.hand(a,'both','R',60); s.hold(bs[1][0],'Youness','R',a-1,a+230,(0,-.02,-.03)); s.wait(.3); s.say('g10',to=mh); f=s.t-14; J.place(f-1,-16.6,-.48,90); J.walk(f,f+72,(-14.25,-.48),per=28); J.h=(-2,0,0); s.wait(2.6); M.gaze(s.t-34,(-9.6,-.5,1.5)); Y.gaze(s.t-28,(-9.6,-.5,1.5)); [x.feel(s.t-30,op=1.3,up=1.2,smile=.1) for x in(Y,M)]; M.gaze(s.t-4,yh); Y.gaze(s.t,mh); s.say('g11',to=yh); Y.react(s.t-6,'nod'); M.react(s.t-2,'nod'); s.wait(1.); s.save()
# -------------------------------------------------- 8
def scarf(s,x,y):
    from char import mkobj,cloth_mat,pmat; n=150; w=.15; vs=[];fs=[]; col=[]
    for i in range(n+1):
        t=i/n*4.2; d=max(0,t-1.05); px=x+.10*math.sin(d*4.2)*min(1,d*2); 
        if t<.22: py,pz=y+.10-t*.5,1.12+.02*math.sin(t*14)
        elif t<1.05: py,pz=y-.01-(t-.22)*.22,1.12-(t-.22)*1.30
        else: py,pz=y-.20-(t-1.05)*.98,.045+.010*math.sin(d*11)
        for j in range(5): v=(j/4-.5)*w; vs.append((px+v,py,max(.02,pz+.006*math.cos(j*1.57)))); c=(.42,.05,.04) if int(t/.21)%2 else (.62,.55,.42); col.append(c)
    for i in range(n): fs+=[(i*5+j,i*5+j+1,i*5+j+6,i*5+j+5) for j in range(4)]
    o=mkobj('Scarf',np.array(vs),np.array(fs),cloth_mat('ScarfM','knit',.95),np.array(col,float)); m=o.modifiers.new('t','SOLIDIFY'); m.thickness=.022; return s.prop(o)
def s8():
    s=Stage('8','day',13); hide('Lamp','Fairy','Table','TabBowl','Cup'); open_door(leaf=False); bpy=G(); ch=[o for o in town() if o.name.startswith('Chair')]
    import mathutils; bpy.context.view_layer.update(); half=[o for o in ch if o.matrix_world.translation.x>2.85]; [setattr(o,'hide_render',True) for o in ch if o not in half]; piv=bpy.data.objects.new('ChairPivot',None); bpy.data.collections['Props'].objects.link(piv); piv.location=(3.57,-1.35,0); bpy.context.view_layer.update()
    for o in half: M_=o.matrix_world.copy(); o.parent=piv; o.matrix_parent_inverse=piv.matrix_world.inverted(); o.matrix_world=M_; s.prop(o)
    b=bottle(0); s.prop(*b); b=b[0]; s.root(); J,Y,M,WA,CB=s.cast('Johnny','Youness','Mia','WalkA','ChatB'); s.nose('Johnny',415); s.nose('Youness',3); s.nose('Mia',3); s.nose('ChatB',10.5); s.end=1500
    dx=3.614; Y.place(1,3.00,-1.40,172); M.place(1,4.28,-1.45,-168); J.place(1,dx,5.6,0); WA.place(1,.6,-3.2,90); CB.place(1,.9,-2.0,60); s.all_start(); key(b,1,(0,0,-9)); piv.rotation_euler=(0,0,math.radians(-90)); key(piv,1,(3.60,-4.02,0)); jh=(dx,.50,1.5); yh=(3.05,-1.35,1.5); mh=(4.25,-1.45,1.5)
    s.shot('knock',(6.6,-6.2,1.8),(3.7,-1.3,1.18),36,8,(3.7,-1.3,1.3),full=True,push=(1.,1.06,.5,.5)); WA.gaze(4,(3.6,-2,1.5)); CB.gaze(4,(3.6,-2,1.5)); [Y.gaze(3,(dx,.6,1.5)),M.gaze(3,(dx,.6,1.5))]; Y.hand(8,'knock','R',4); [Y.hand(16+6*i,'knock' if i%2 else 'chest','R',1,3) for i in range(3)]; [s.fx('knock',12+7*i) for i in range(3)]; J.place(44,dx,5.3,0); J._place(45,dx,5.3,0); J._place(100,dx,.62,0); s.fx('creak',42); s.fx('whoosh',52,.6); J.h=(-2,0,0); __import__('char').bone(J.C,'head',44,(-2,0,0)); [x.react(58+3*i,'duck') for i,x in enumerate((Y,M))]; WA.react(80,'jump'); s.wait(4.8)
    jc=((2.62,-1.25,1.56),(3.54,.42,1.45),48,2.8,(3.6,.4,1.5)); tw=((3.64,.02,1.28),(3.64,-1.42,1.44),30,4,(3.6,-1.4,1.45))
    s.shot('i_dont_need',*jc,['Johnny'],push=(1.,1.05,.5,.42)); J.feel(s.t-4,smile=.5,one=1.,up=.4); J.gaze(s.t-9,(dx-.05,-1.6,1.5)); s.wait(.3); s.say('h1',g={'L':'open','R':'open'},lie=True); s.wait(.0)
    a=s.t; s.shot('chair',(6.2,-7.2,1.35),(3.85,-3.0,.95),38,5.6,(3.6,-3.9,.9),full=True,push=(1.,1.06,.42,.6)); f=a+10
    piv.rotation_mode='XYZ'; key(piv,f,(3.60,-4.02,0),(0,0,-90)); key(piv,f+10,(3.60,-4.16,.02),(78,0,-90)) if False else None
    for t,r_,z in((0,0,0),(8,40,.02),(14,86,.05),(17,80,.05),(20,86,.05)): piv.location=(3.60,-4.02-.002*r_,z); piv.rotation_euler=(math.radians(r_),0,math.radians(-90)); piv.keyframe_insert('location',frame=f+t); piv.keyframe_insert('rotation_euler',frame=f+t)
    s.fx('crash',f+13); [x.gaze(f+14,(3.6,-4.1,.4)) for x in(Y,M)]; s.wait(2.6)
    s.shot('not_fine',*jc,['Johnny'],push=(1.,1.13,.5,.42)); J.feel(s.t,10,smile=0,one=0,frown=.7,tilt=-12,up=.6,op=.85); s.wait(1.2); s.say('h2',energy=.6); s.wait(.5); J.feel(s.t,tilt=-14,op=1.1); s.say('h3',energy=.5); s.wait(.5)
    s.shot('they_look',*tw,['Youness','Mia','Johnny'],push=(1.,1.05,.5,.42)); f=s.t; Y.gaze(f-6,jh); M.gaze(f-6,jh); M.gaze(f+8,yh); Y.gaze(f+12,mh); M.feel(f+8,smile=.8,tilt=-6); Y.feel(f+14,smile=.8); Y.react(f+22,'nod'); Y.gaze(f+38,jh); Y.busy['R']=f; Y.hand(f+34,'both','R',26); s.hold(b,'Youness','R',f+20,f+57,(0,-.02,-.03)); s.wait(2.4)
    a=s.t; s.shot('last_dose',*jc,['Johnny'],push=(1.,1.05,.5,.42)); from char import bone,look; J.busy={'L':a-20,'R':a-20}; J.hand(a-6,'drink','L',34); sip(s,b,'Johnny','L',a-1,46,0,0.); J.feel(a,op=.9,up=.8,frown=0,tilt=-6); [bone(J.C,'head',a+t,(p,0,0)) for t,p in((10,-2),(18,-14),(34,-14),(44,-2))]; s.fx('gulp',a+20); s.fx('gulp',a+30); J.relax(a+40,'L'); s.wait(2.1)
    a=s.t; s.shot('shrink',(7.2,-6.6,2.0),(3.75,-1.7,1.15),33,8,(3.7,-1.6,1.3),full=True,push=(1.,1.10,.42,.42)); J.feel(a,op=1.45,up=1.6); s.fx('medicine',a+8); s.fx('whoosh',a+20,.8); J.dose(a+8,112); kb=J.C.head.data.shape_keys.key_blocks['nose_thick']; kb.value=.75; kb.keyframe_insert('value',frame=a+8); kb.value=0; kb.keyframe_insert('value',frame=a+100)
    for x in(Y,M,CB,WA): x.gaze(a+4,(3.6,-3.4,1.4)); x.gaze(a+64,(3.6,-1.6,1.45),20); x.gaze(a+100,jh); x.feel(a+20,op=1.35,up=1.3)
    J._place(a+128,dx,.62,0); J.walk(a+130,a+158,(dx,-.10),per=22); s.wait(7.)
    J.gaze(s.t-10,(dx-.1,-1.6,1.5)); jh=(dx,-.10,1.5); jc2=((2.98,-1.78,1.56),(3.56,-.14,1.45),50,2.8,(3.6,-.15,1.5)); [x.gaze(s.t-6,jh) for x in(Y,M)]
    s.shot('my_own_face',*jc2,['Johnny'],push=(1.,1.10,.5,.42)); f=s.t; J.hand(f,'nose','R',56); look(J.C,f+6,0,13,10); look(J.C,f+30,0,0); s.wait(1.4); J.feel(s.t,smile=.8,op=1.25,up=1.2); s.say('h4',energy=.8); s.wait(.6); J.feel(s.t,10,smile=1.,op=.9,tilt=-10,squint=.6,up=.4); s.say('h5',to=(3.6,-1.5,1.5),g={'L':'chest'},energy=.7); s.wait(.6)
    a=s.t; sc=scarf(s,dx,-.44); key(sc,1,(0,0,-9)); key(sc,a-1,(0,0,0)); J.busy={'L':a-20,'R':a-20}; [arm_(J,a-1,'both',sd) for sd in'LR']; Y.place(a-1,2.75,-1.75,-140+290); M.place(a-1,4.55,-1.75,-150); [x.gaze(a-8,(3.6,-1.2,.4)) for x in(Y,M)]; [x.feel(a-2,op=1.2,up=.8,smile=.6) for x in(Y,M)]
    s.shot('scarf',(3.62,-6.4,1.75),(3.62,-1.2,1.02),40,5.6,(3.6,-.4,1.3),['Johnny','Youness','Mia'],full=True,push=(1.,1.07,.5,.45)); J.gaze(a-8,(3.6,-2.2,.3)); J.feel(a-2,one=1.2,smile=.6,squint=0,tilt=0,op=1.); s.wait(1.5); s.say('h6',to=(3.6,-2.6,1.5)); s.wait(.3); [x.gaze(s.t-4,yh2) for x,yh2 in((Y,(4.55,-1.75,1.5)),(M,(2.75,-1.75,1.5)))]; [x.feel(s.t,smile=1.,squint=.6) for x in(Y,M)]; s.wait(1.5); s.save()
# -------------------------------------------------- 9
def hug(s,J,E,a):
    """arms open, one step in, bodies meet, then the arms close round each other (pose solved on the meshes by hugsolve.py)"""
    import json; from movie import ROOT; from char import bone; P=json.load(open(ROOT+'/scenes/hug.json')); WIDE=dict(L=(38,0,-46,34,0,8,-8),R=(38,0,46,34,0,-8,-8))
    for x,n,sg in((J,'Johnny',1),(E,'Jenny',-1)):
        p=P[n]; C=x.C; q=x.pos(a); r0=x.rz(a); x._place(a,q.x,q.y,r0); fx_=(p['loc'][0]+sg*.30,p['loc'][1]); x._place(a+8,*fx_,p['rz']); x._place(a+22,p['loc'][0]+sg*.02,p['loc'][1],p['rz']); x._place(a+27,*p['loc'],p['rz'])
        def body(f,k): bone(C,'spine',f,[v*k for v in p['spine']])
        body(a+8,0); body(a+24,1.); body(a+40,1.06); body(a+58,.98); body(a+76,1.05); body(a+92,1.)
        for f,k in((a+12,0),(a+26,1.),(a+92,1.)): h=p['head']; bone(C,'head',f,[x.h[i]*(1-k)+h[i]*k for i in range(3)])
        for f in range(a+10,a+100,6): bone(C,'chest',f,(0,0,0))
        for sd in 'LR':
            def arm(f,v,k=1.): bone(C,f'uparm.{sd}',f,v[:3]); bone(C,f'forearm.{sd}',f,v[3:6]); bone(C,f'hand.{sd}',f,(v[6],0,0))
            r=(4,0,-11,18,0,0,5) if sd=='L' else (4,0,11,18,0,0,5); v=p[sd]; mid=[v[0],v[1],v[2]+(-26 if sd=='L' else 26),v[3]*.55,v[4],v[5]*.2,v[6]]; arm(a,r); arm(a+12,WIDE[sd]); arm(a+24,mid); arm(a+34,v); arm(a+92,v)
        if n=='Johnny':    # two soft pats on her back
            for t,d in((48,-9),(53,0),(58,-9),(63,0)): v=p['R']; bone(C,'hand.R',a+t,(v[6]+d,0,0))
        x.feel(a+4,8,smile=1.,frown=0,squint=.6,op=.9,tilt=-8); x.feel(a+28,10,op=.05,squint=.7); [__import__('char').lids(C,a+q,.04) for q in range(39,93,3)]; x.busy={'L':a+93,'R':a+93}; s.nob=1
def s9():
    s=Stage('9','evening',14); hide('Lamp'); shift(-1.55,0,'Stk'); open_door(leaf=False); bpy=G(); bw=[o for o in town() if o.name.startswith(('DineBowl','DineBroth'))]; s.prop(*bw); s.root(); mine=[o for o in bw if o.location.x<1.4]
    J,Je,Y,M,B,K_,CA,CB=s.cast('Johnny','Jenny','Youness','Mia','Boss','Keeper','ChatA','ChatB'); [s.nose(n,3) for n in('Johnny','Youness','Mia')]; s.nose('ChatB',10.5); s.end=1500; J.place(1,3.95,-.55,-78); Je.place(1,3.05,-.55,78); Y.place(1,9,-2,-90); M.place(1,9,-1.4,-90); B.place(1,-7,-2.2,90); K_.place(1,.1,1.35,0); CA.place(1,-2.6,-.9,60); CB.place(1,-1.95,-.6,-120); s.all_start(); jh=(3.95,-.55,1.5); eh=(3.05,-.55,1.5); import npc; npc.chat(CA.C,1,700,np.random.default_rng(1),0,[(20,60),(200,240)])
    s.shot('burned_dinner',(2.95,-1.95,1.55),(3.86,-.58,1.45),50,2.8,None,['Johnny','Jenny'],push=(1.,1.05,.5,.42)); Je.gaze(2,jh); J.gaze(2,eh); J.feel(1,tilt=-12,up=.5,frown=.3); s.wait(.6); s.say('i1',to=eh,energy=.8); s.wait(.1)
    s.shot('nothing_happens',(4.25,-1.85,1.55),(3.12,-.58,1.45),50,2.8,None,['Jenny','Johnny'],push=(1.,1.09,.5,.42)); f=s.t; from char import look; Je.feel(f,op=1.2,up=.7,one=.8); look(Je.C,f+10,0,7,2); look(Je.C,f+46,0,7,2); look(Je.C,f+54,0,0); s.wait(2.4); Je.feel(s.t,12,smile=1.,op=1.,one=0,tilt=-8,up=.5,squint=.4); s.wait(.6); s.say('i2',to=jh,energy=.7); s.wait(.2)
    a=s.t; s.shot('hug',(3.62,-3.05,1.5),(3.61,-.55,1.30),46,2.8,None,['Jenny','Johnny'],push=(1.,1.09,.5,.42)); hug(s,J,Je,a); s.fx('warm',a+10,.6); s.t=a+15
    s.shot('hug_close',(5.02,-1.72,1.66),(3.62,-.56,1.36),50,2.8,(3.5,-.6,1.45),['Jenny','Johnny'],push=(1.,1.09,.5,.42)); s.wait(3.1)
    a=s.t; s.shot('boss_nods',(-.4,-6.9,1.65),(-.1,-1.9,1.15),38,5.6,(-.2,-2.1,1.35),['Youness','Mia','Boss','Keeper','ChatA','ChatB'],full=True,push=(1.,1.10,.5,.48)); B.place(a-1,-2.9,-2.45,90); B.walk(a,a+74,(-.62,-2.45)); Y.place(a-1,3.1,-2.15,-90); M.place(a-1,3.1,-1.55,-90); Y.walk(a,a+76,(.45,-2.15)); M.walk(a+1,a+76,(.45,-1.55)); [x.feel(a,smile=.8) for x in(Y,M)]; B.gaze(a+60,(.45,-1.9,1.5)); Y.gaze(a+62,(-.62,-2.45,1.5)); M.gaze(a+64,(-.62,-2.45,1.5)); B.feel(a+74,up=1.2,op=1.2); look(B.C,a+80,5,4); look(B.C,a+90,-6,4); s.wait(4.1); B.feel(s.t-4,up=.4,smile=.7,op=1.); B.react(s.t,'nod'); s.wait(.6)
    s.shot('good_evening',(.52,-3.5,1.55),(-.52,-2.42,1.47),52,2.8,None,['Boss'],push=(1.,1.06,.5,.42)); s.wait(.2); s.say('i3',to=(.45,-1.9,1.5),g={'L':'up'},energy=.6); s.wait(.5)
    # noodle shop: two bowls
    a=s.t; [x.place(a-1,xx,-.22,180,-.20) for x,xx in((Y,1.08),(M,1.68))]; [x.sit(a-1) for x in(Y,M)]; [x.lean(a-1,0) for x in(Y,M)]; yh=(1.08,-.22,1.32); mh=(1.68,-.22,1.32); K_.place(a-1,-.4,1.35,-20); Y.gaze(a-8,(1.08,.36,1.1)); M.gaze(a-8,(1.68,.36,1.1)); CA.place(a-1,-.2,-3.4,20); CB.place(a-1,.35,-3.1,-60)
    two=((1.38,1.72,1.58),(1.38,-.22,1.24),40,2.8,(1.38,-.2,1.3)); s.shot('two_bowls',*two,['Youness','Mia','ChatA','ChatB'],push=(1.,1.05,.5,.45)); s.fx('clink',a+6,.6); Y.busy={'L':a,'R':a}; Y.hand(a+4,'both','R',34); [x.feel(a,smile=.7) for x in(Y,M)]; s.wait(2.); M.gaze(s.t-10,(1.08,.3,1.1)); M.feel(s.t-4,smile=.9,up=.7,tilt=-6); s.say('i4',to=yh); s.wait(.25); Y.feel(s.t-3,smile=0,op=.9); s.say('i5',to=mh,energy=.4)
    s.shot('waiting',(1.36,1.12,1.50),(1.38,-.20,1.31),48,2.8,(1.38,-.2,1.33),['Youness','Mia'],push=(1.,1.12,.5,.42)); f=s.t; look(M.C,f+4,0,3); look(Y.C,f+6,0,14,12); look(Y.C,f+40,0,14,12); [x.feel(f+2,op=1.25,up=.9) for x in(Y,M)]; look(Y.C,f+48,0,0); s.wait(2.2); M.feel(s.t-6,smile=.6,op=.8,one=1.2,up=.2); s.say('i6',to=yh,energy=.7); Y.feel(s.t-10,smile=1.,squint=.7,op=.8,up=.4); from char import K
    for q in range(0,30,5): Y.lean(s.t+q,3 if (q//5)%2 else -3); K(Y.C,'jaw_open',s.t+q,.35 if (q//5)%2 else .12)
    K(Y.C,'jaw_open',s.t+32,0); s.fx('laugh',s.t,.0); s.wait(1.3)
    a=s.t; s.shot('shares',*two,['Youness','Mia','ChatA','ChatB'],push=(1.03,1.09,.5,.45)); Y.busy={'L':a,'R':a}; Y.hand(a,'reach','L',22,k=.8); 
    for o in mine: o['slides']='shares'; p=o.location.copy(); key(o,a+8,tuple(p)); key(o,a+26,(p.x+.27,p.y,p.z))
    s.fx('slide',a+9,.6); M.gaze(a+8,(1.4,.36,1.1)); M.feel(a+14,smile=1.,op=1.2,up=1.); Y.relax(a+30,'L'); s.wait(1.8); M.gaze(s.t-12,yh); Y.feel(s.t-6,op=.95,squint=.3,smile=.7); s.say('i7',to=mh,energy=.7); M.react(s.t-6,'nod'); s.wait(.9)
    a=s.t; s.shot('town_glows',(-.2,-10.8,3.5),(.4,.8,3.0),30,8,full=True,card='TITLE',push=(1.20,1.0,.55,.80,.5,.35),scale=120); J.place(a-1,3.95,-1.3,-20); Je.place(a-1,3.45,-1.3,20); J.busy={'L':a,'R':a}; B.place(a-1,-5.6,-2.7,-90); B.walk(a,a+200,(-9.5,-2.7)); CA.place(a-1,-2.6,-1.3,60); CB.place(a-1,-1.95,-1.0,-120); s.wait(9.); s.save()
ORDER=['1','2','3','4','5a','5b','5c','5d','6a','6b','7a','7b','8','9']
def build(sid): globals()['s'+sid]()
