"""Preview scene: 'Where are my noodles?'  Usage: film.py build | film.py still F [F..] | film.py render A B out_dir"""
import sys,os,json,math,time; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy, numpy as np, soundfile as sf
from mathutils import Vector
import render_config as RC
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); BLEND=ROOT+'/Youness_Town_of_Liars_preview.blend'; FPS=24
SHOTS=[('S1_wide',1,96),('S2_youness',97,168),('S3_mia_lie1',169,276),('S4_reaction',277,336),('S5_two_shot_lie2',337,468),('S6_mia_truth',469,552)]
CUES=dict(y1=112,m1=181,y2=310,m2=349,y3=436,m3=485); LIES=[217,404]   # frame numbers
def rset(s,q='final'):
    """final render configuration (values in render_config.py)"""
    r=s.render; r.engine='CYCLES'; c=s.cycles; c.device='CPU'; c.samples=RC.SAMPLES_ACTORS; c.use_adaptive_sampling=True; c.adaptive_threshold=RC.NOISE_ACTORS; c.adaptive_min_samples=RC.MIN_SAMPLES
    c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'; c.denoising_input_passes='RGB_ALBEDO_NORMAL'; c.denoising_prefilter=RC.DENOISE_PREFILTER; c.denoising_quality=RC.DENOISE_QUALITY
    c.max_bounces=4; c.diffuse_bounces=2; c.glossy_bounces=2; c.transmission_bounces=1; c.transparent_max_bounces=6; c.volume_bounces=0; c.caustics_reflective=c.caustics_refractive=False; c.sample_clamp_indirect=3; c.use_light_tree=True
    r.resolution_x,r.resolution_y=RC.RES; r.fps=RC.FPS; r.use_persistent_data=True; r.use_compositing=False; r.use_sequencer=False; r.image_settings.file_format='JPEG'; r.image_settings.quality=96; s.view_settings.view_transform='AgX'; s.view_settings.look='AgX - Medium High Contrast'; s.view_settings.exposure=.35
def build():
    bpy.ops.wm.read_factory_settings(use_empty=True); s=bpy.context.scene
    import char; from char import build as mk,YOUNESS,MIA,K,bone,lids,look,brows,blink,tell_lie; from town import build_town
    build_town(); Y=mk('Youness',YOUNESS(),1); M=mk('Mia',MIA(),2); bpy.context.view_layer.active_layer_collection=bpy.context.view_layer.layer_collection
    rset(s); s.frame_start=1; s.frame_end=552
    lines=json.load(open(ROOT+'/audio/dialogue/lines.json')); rnd=np.random.default_rng(7)
    # ---- idle life: breathing and tiny weight shifts, layered into the poses below
    def pose(C,fr,**k):
        for b,v in k.items(): bone(C,b.replace('_L','.L').replace('_R','.R'),fr,v)
    REST=dict(uparm_L=(4,0,-11),uparm_R=(4,0,11),forearm_L=(16,0,0),forearm_R=(18,0,0),hand_L=(5,0,0),hand_R=(5,0,0))
    for C in(Y,M): pose(C,1,**REST); lids(C,1); brows(C,1); look(C,1,0,0); [K(C,k,1,0) for k in('jaw_open','smile','wide','round','press','frown')]
    for C,ph in((Y,0),(M,1.7)):
        for f in range(1,553,14):
            w=f/FPS; bone(C,'chest',f,(1.6*math.sin(w*1.7+ph),2.2*math.sin(w*.6+ph),1.0*math.sin(w*.5+ph*2)))
    H=lambda C,f,p=0,y=0,t=0:bone(C,'head',f,(p,y,t))
    # ---- placement
    X=.300; M.rig.location=(X,-.22,0); M.rig.rotation_euler=(0,0,math.radians(-90)); 
    def yr(f,x,rz): Y.rig.location=(x,-.22 if x>-1 else -.55,0); Y.rig.rotation_euler=(0,0,math.radians(rz)); Y.rig.keyframe_insert('location',frame=f); Y.rig.keyframe_insert('rotation_euler',frame=f)
    yr(1,-2.75,90); yr(68,-.42,90); yr(78,-X,90)
    # walk (24-frame cycle, planted-foot speed matched)
    for f in range(1,79,3):
        a=2*math.pi*f/26; amp=1 if f<62 else max(0,(78-f)/16)
        for sd,g in(('L',1),('R',-1)):
            sw=math.sin(a)*g; bone(Y,f'thigh.{sd}',f,(23*sw*amp+3*amp,0,0)); bone(Y,f'shin.{sd}',f,(-(8+34*max(0,math.cos(a)*g))*amp,0,0)); bone(Y,f'foot.{sd}',f,(8*sw*amp,0,0))
            bone(Y,f'uparm.{sd}',f,(4-18*sw*amp,0,-11*g)); bone(Y,f'forearm.{sd}',f,(18+8*amp,0,0))
        bone(Y,'hips',f,None,(0,.016*abs(math.cos(a))*amp-.012*amp,0))
    # ---- S1: Mia guiltily by the bowl; notices him
    H(M,1,10,38,0); look(M,1,14,8); H(M,34,8,34,0); H(M,46,-2,0,0); look(M,40,0,0); H(M,96,0,0,2); H(Y,1,2,8,0); H(Y,60,3,10,0); H(Y,84,14,30,0); look(Y,84,8,14); look(Y,60,0,0)
    K(M,'smile',30,0); K(M,'smile',48,.8); brows(M,30); brows(M,46,.7); blink(M,43); blink(Y,30)
    # ---- S2: looks at empty bowl, then at Mia
    H(Y,97,16,36,0); look(Y,97,10,16); H(Y,107,14,34,0); H(Y,117,2,4,-3); look(Y,109,10,14); look(Y,114,0,1); brows(Y,97,-.3,4); brows(Y,107,-.3,4); brows(Y,117,.5,-2,.7); blink(Y,112); H(Y,132,-2,2,3); H(Y,143,4,0,3); brows(Y,140,.3,0,.9); H(Y,168,1,0,4); blink(Y,155); brows(Y,168,0,3,.8)
    pose(Y,106,uparm_L=(4,0,-11),forearm_L=(18,0,0)); pose(Y,118,uparm_L=(24,0,-24),forearm_L=(66,0,0),hand_L=(-12,0,0)); pose(Y,146,uparm_L=(22,0,-22),forearm_L=(62,0,0),hand_L=(-4,0,0)); pose(Y,166,uparm_L=(6,0,-11),forearm_L=(20,0,0),hand_L=(5,0,0))
    # ---- S3: Mia, all innocence... lie #1
    K(M,'smile',160,.8); K(M,'smile',176,.15); H(M,169,0,2,0); brows(M,169,.8,-6); H(M,184,-5,6,5); brows(M,184,1.5,-9); lids(M,176,1.); lids(M,184,1.35); look(M,169,0,0); H(M,200,-3,-5,-5); H(M,212,-2,4,4); look(M,196,-14,-6); look(M,206,0,0)
    pose(M,176,uparm_L=(4,0,-11),uparm_R=(4,0,11),forearm_L=(16,0,0),forearm_R=(18,0,0)); pose(M,190,uparm_L=(16,0,6),uparm_R=(16,0,-6),forearm_L=(88,0,-24),forearm_R=(88,0,24),hand_L=(-30,0,0),hand_R=(-30,0,0)); pose(M,212,uparm_L=(16,0,4),uparm_R=(16,0,-4),forearm_L=(84,0,-22),forearm_R=(84,0,22),hand_L=(-26,0,0),hand_R=(-26,0,0)); pose(M,240,**REST)
    K(M,'smile',214,.1); K(M,'smile',222,.9); tell_lie(M,LIES[0]); look(M,220,0,0); look(M,229,0,15,15); brows(M,218,1.2,-6); brows(M,230,-.1,-12); H(M,222,0,3,3); H(M,232,3,0,0); look(M,248,0,15,15); look(M,252,0,0); lids(M,232,1.05); lids(M,248,1.05); K(M,'smile',246,.9); K(M,'smile',256,1.); blink(M,251,1.05); brows(M,256,1.1,-10); H(M,262,-2,0,7); H(M,276,-2,0,8); blink(M,268,1.1)
    # ---- S4: his eyes follow the tip; slow deadpan
    H(Y,277,0,0,0); look(Y,277,0,1); lids(Y,277,1.); brows(Y,277,.2,0,.3); look(Y,286,-3,9); look(Y,298,-3,9); brows(Y,292,1.0,0,.5); lids(Y,290,1.25); look(Y,303,0,-1); lids(Y,303,1.); 
    for a,b in((306,.35),): lids(Y,a,b)
    lids(Y,309,0); lids(Y,313,0); lids(Y,319,.62,.4); brows(Y,308,.3,2); brows(Y,320,-.4,3,1.5); H(Y,306,1,0,0); H(Y,322,4,0,-6); H(Y,336,4,0,-6); K(Y,'press',300,0); K(Y,'press',322,.5); K(Y,'frown',306,0); K(Y,'frown',322,.6)
    # ---- S5: profile two-shot, lie #2 stops just short of his nose
    H(M,337,0,0,6); K(M,'smile',337,.7); K(M,'smile',345,.2); brows(M,340,.6,-8); H(M,356,4,0,-4); H(M,372,-2,0,4); lids(M,337,1.05); H(M,390,2,0,-2); brows(M,380,1.2,-10); look(M,337,0,0); look(M,368,-16,4); look(M,382,-16,2); look(M,388,0,0)
    pose(M,360,uparm_R=(4,0,11),forearm_R=(18,0,0),hand_R=(5,0,0)); pose(M,380,uparm_R=(24,0,4),forearm_R=(105,0,14),hand_R=(12,0,0)); pose(M,412,uparm_R=(23,0,4),forearm_R=(100,0,14),hand_R=(8,0,0)); pose(M,440,uparm_R=(6,0,11),forearm_R=(22,0,0),hand_R=(5,0,0))
    tell_lie(M,LIES[1]); K(M,'smile',404,.1); K(M,'smile',414,.7); look(M,408,0,0); look(M,418,0,11,5); look(M,452,0,11,5); blink(M,455); look(M,457,0,0); brows(M,404,1.2,-8); brows(M,416,.2,-14)
    H(Y,337,3,0,-4); K(Y,'press',345,.4); H(Y,404,2,0,-2); H(Y,413,-7,0,0); look(Y,337,0,0); look(Y,406,0,2); look(Y,414,0,11,4); look(Y,428,0,11,4); look(Y,432,0,0); lids(Y,337,.75,.3); lids(Y,404,.75,.3); lids(Y,412,1.35); lids(Y,426,1.2); blink(Y,431,.7,.3); brows(Y,345,-.2,3,1.0); brows(Y,404,-.2,3,1.0); brows(Y,412,1.5,-3); brows(Y,436,-.3,4,1.2); H(Y,434,1,0,-3); H(Y,468,2,0,-5); K(Y,'frown',345,.35); K(Y,'frown',468,.5)
    # ---- S6: the truth. No growth.
    H(M,469,3,0,0); look(M,469,0,2); brows(M,469,.5,-12); look(M,476,-18,6); look(M,492,-18,6); look(M,497,0,0); K(M,'smile',469,.4); K(M,'smile',482,0); H(M,486,6,-12,4); H(M,499,-3,0,8); brows(M,500,1.4,-14); lids(M,480,.9); lids(M,500,1.3); K(M,'smile',508,.1); K(M,'smile',518,1.); look(M,520,0,0); look(M,526,0,13,14); look(M,536,0,13,14); look(M,541,0,0); blink(M,539,1.1); H(M,530,2,0,4); H(M,552,-1,0,9); brows(M,528,.3,-6); brows(M,544,1.1,-8); K(M,'smile',552,1.)
    pose(M,470,uparm_L=(6,0,-11),forearm_L=(22,0,0)); pose(M,498,uparm_L=(20,0,2),forearm_L=(96,0,-14),hand_L=(-18,0,0)); pose(M,526,uparm_L=(18,0,2),forearm_L=(92,0,-14),hand_L=(-12,0,0))
    # ---- body acting on the spine: (forward lean, twist, side lean). Bigger than life, as animated acting should be
    def body(C,*keys):
        for f,*a in keys: bone(C,'spine',f,a)
    body(Y,(1,3,0,0),*[(f,3,7*math.sin(2*math.pi*f/26),1.5*math.sin(4*math.pi*f/26)) for f in range(4,64,3)],(68,1,0,0),(78,0,0,0),(88,11,5,0),(97,13,6,0),(108,13,6,0),(118,-3,-3,0),(128,-2,-3,2),(140,5,2,-2),(150,3,0,2),(168,6,-2,3),
         (277,1,0,0),(288,7,3,2),(302,8,2,1),(310,0,-2,-2),(322,-3,-4,-4),(336,-3,-4,-5),(337,0,-4,-3),(366,2,2,1),(396,3,0,2),(405,2,0,0),(412,-9,0,-2),(424,-8,2,-2),(436,1,-2,3),(448,4,-3,3),(468,5,-3,4),(552,3,0,2))
    body(M,(1,4,8,0),(34,4,8,0),(46,-3,0,0),(96,-1,0,2),(169,0,0,0),(178,-4,0,0),(184,-7,-4,3),(196,-4,6,-3),(208,-3,-6,3),(216,-1,0,0),(222,-5,0,0),(232,-3,0,0),(250,-3,3,2),(262,-1,-5,4),(276,0,4,-3),
         (337,0,3,2),(352,2,-3,-2),(368,4,4,2),(392,5,2,-2),(404,4,0,0),(411,-6,-2,3),(426,-6,3,2),(446,-4,-4,-2),(469,-2,-3,2),(480,3,-9,4),(494,2,-8,4),(500,-2,3,-3),(516,-3,5,-4),(530,0,-5,3),(552,2,5,-5))
    # ---- extra head acting: shaking 'no', nods on stressed words, a startled jerk when the nose grows
    for f,p,yw,t in((188,-5,13,4),(194,-4,-13,-3),(200,-4,11,3),(206,-3,-8,-4),(217,-2,2,3),(221,-10,0,0),(227,1,0,2),(240,-1,-6,5),(252,-2,5,-4)): H(M,f,p,yw,t)
    for f,p,yw,t in((352,6,5,-5),(360,-3,-6,5),(380,5,4,-5),(396,3,-3,3),(405,0,0,0),(410,-11,2,0),(418,1,0,-2),(434,-1,-7,5),(456,2,6,-4)): H(M,f,p,yw,t)
    for f,p,yw,t in((474,8,-14,5),(492,6,-15,6),(505,-6,2,9),(512,2,0,-6),(522,-4,4,8),(540,1,-7,5)): H(M,f,p,yw,t)
    for f,p,yw,t in((121,-5,2,-4),(127,3,3,-2),(133,-5,2,4),(139,5,-2,5),(150,1,4,-3),(160,3,-2,6)): H(Y,f,p,yw,t)
    for f,p,yw,t in((286,6,-3,3),(298,8,-2,5),(306,-1,0,0),(314,1,3,-4),(326,4,-5,-8),(352,2,5,-5),(372,4,-3,3),(392,0,3,-4),(424,-5,0,2),(438,7,-3,-5),(445,1,2,-3),(458,4,-4,-7)): H(Y,f,p,yw,t)
    # ---- hands: Youness opens both arms, Mia shrugs, covers her mouth, fidgets
    pose(Y,110,uparm_R=(4,0,11),forearm_R=(18,0,0),hand_R=(5,0,0)); pose(Y,122,uparm_R=(26,0,2),forearm_R=(74,0,22),hand_R=(-22,0,0)); pose(Y,136,uparm_R=(30,0,-6),forearm_R=(66,0,30),hand_R=(-28,0,0)); pose(Y,150,uparm_R=(20,0,4),forearm_R=(60,0,16),hand_R=(-6,0,0)); pose(Y,166,uparm_R=(6,0,11),forearm_R=(22,0,0),hand_R=(5,0,0))
    pose(Y,340,uparm_L=(10,0,-4),forearm_L=(62,0,28),uparm_R=(12,0,4),forearm_R=(70,0,-28)); pose(Y,404,uparm_L=(10,0,-4),forearm_L=(64,0,28),uparm_R=(12,0,4),forearm_R=(72,0,-28)); pose(Y,413,uparm_L=(-6,0,-14),forearm_L=(122,0,-6),hand_L=(-34,0,0),uparm_R=(-6,0,14),forearm_R=(122,0,6),hand_R=(-34,0,0)); pose(Y,428,uparm_L=(-4,0,-13),forearm_L=(112,0,-4),hand_L=(-24,0,0),uparm_R=(-4,0,13),forearm_R=(112,0,4),hand_R=(-24,0,0)); pose(Y,442,uparm_L=(6,0,-11),forearm_L=(24,0,0),hand_L=(5,0,0),uparm_R=(4,0,10),forearm_R=(104,0,4),hand_R=(0,0,0)); pose(Y,464,uparm_R=(8,0,10),forearm_R=(40,0,2),hand_R=(4,0,0)); pose(Y,472,uparm_L=(0,0,-11),forearm_L=(12,0,0),uparm_R=(0,0,11),forearm_R=(12,0,0),hand_R=(5,0,0))
    pose(M,196,uparm_L=(22,0,14),uparm_R=(22,0,-14),forearm_L=(98,0,-34),forearm_R=(98,0,34),hand_L=(-44,0,0),hand_R=(-44,0,0)); pose(M,206,uparm_L=(14,0,2),uparm_R=(14,0,-2),forearm_L=(82,0,-20),forearm_R=(82,0,20),hand_L=(-24,0,0),hand_R=(-24,0,0))
    pose(M,412,uparm_L=(14,0,-6),forearm_L=(50,0,0),hand_L=(-20,0,0)); pose(M,440,uparm_L=(5,0,-11),forearm_L=(18,0,0),hand_L=(5,0,0))
    pose(M,482,uparm_R=(5,0,11),forearm_R=(20,0,0),hand_R=(5,0,0)); pose(M,502,uparm_R=(20,0,-4),forearm_R=(92,0,20),hand_R=(-34,0,0)); pose(M,512,uparm_L=(24,0,8),forearm_L=(100,0,-24),hand_L=(-38,0,0),uparm_R=(24,0,-8),forearm_R=(100,0,26),hand_R=(-40,0,0)); pose(M,534,uparm_R=(12,0,4),forearm_R=(70,0,-10),hand_R=(0,0,0)); pose(M,552,uparm_L=(12,0,-4),forearm_L=(72,0,10),hand_L=(0,0,0),uparm_R=(12,0,4),forearm_R=(74,0,-12),hand_R=(4,0,0))
    # ---- lip-sync: phoneme timing fitted to the voiced parts of each WAV
    VIS={**{c:(.55,.25,0,0) for c in 'aɑæʌɐ'},**{c:(.30,.65,0,0) for c in 'ɛeiɪ'},**{c:(.34,0,.85,0) for c in 'oʊuɔ'},'w':(.10,0,1.,0),'ə':(.28,.15,0,0),'m':(0,0,0,.9),'b':(0,0,0,.9),'p':(0,0,0,.9),'f':(.06,.2,0,.3),'v':(.06,.2,0,.3),'h':(.25,.1,0,0),'ɹ':(.15,0,.45,0)}
    for n,f0 in CUES.items():
        C=Y if n[0]=='y' else M; a,sr=sf.read(f'{ROOT}/audio/dialogue/{n}.wav'); hop=sr//100; e=np.array([np.sqrt((a[i:i+hop]**2).mean()) for i in range(0,len(a)-hop,hop)]); e=np.convolve(e,np.ones(5)/5,'same'); on=e>.035*e.max()/.6
        import re; ch=[c for c in re.split(r'[.,?!]+',lines[n]['ph']) if c.strip()]
        seg=[];i=0
        while i<len(on):
            if on[i]:
                j=i
                while j<len(on) and on[j:j+7].any(): j+=1
                if j-i>6: seg.append([i/100,j/100]); 
                i=j
            i+=1
        while len(seg)>len(ch): g=[seg[q+1][0]-seg[q][1] for q in range(len(seg)-1)]; q=int(np.argmin(g)); seg[q:q+2]=[[seg[q][0],seg[q+1][1]]]
        if len(seg)<len(ch): seg=[[seg[0][0],seg[-1][1]]]; ch=[' '.join(ch)]
        for (t0,t1),p in zip(seg,ch):
            ps=[c for c in p if c.isalpha() or c in 'ɑɹɪʊəɛæʌɔɐ']; wt=np.array([1.7 if c in 'aɑæʌɐɛeiɪoʊuɔə' else .8 for c in ps]); T=t0+(t1-t0)*(np.cumsum(wt)-wt/2)/wt.sum()
            fr0=f0+t0*FPS
            for k in('jaw_open','wide','round','press'): K(C,k,fr0-2,0)
            for c,t in zip(ps,T):
                j,wd,ro,pr=VIS.get(c,(.14,.25,0,0)); em=e[min(len(e)-1,int(t*100))]/e.max(); g=.6+.55*min(1,em*1.3); f=f0+t*FPS
                K(C,'jaw_open',f,j*g); K(C,'wide',f,wd*.8); K(C,'round',f,ro*.9); K(C,'press',f,pr)
            for k in('jaw_open','wide','round','press'): K(C,k,f0+t1*FPS+2.5,0)
    # ---- townsfolk: layered background life, each one unique
    import npc; from npc import make,base_pose,sit,idle,chat,eat,walk; N={}
    for i,(n,l,h) in enumerate((('Keeper',1.5,1.02),('DinerA',2.,1.03),('DinerB',2.,.96),('TableA',2.,.98),('TableB',2.,.95),('ChatA',2.,1.06),('ChatB',2.,.97),('WalkA',2.,1.01),('WalkB',2.,.93))): N[n]=make(n,20+i,l,h); base_pose(N[n]); idle(N[n],1,552,rnd)
    def put(n,x,y,z,rz): N[n].rig.location=(x,y,z); N[n].rig.rotation_euler=(0,0,math.radians(rz))
    put('Keeper',.03,1.35,.0,0); k_=N['Keeper']
    for f in range(1,553,22):   # wiping a bowl, glancing at customers
        g=(f//22)%2; bone(k_,'uparm.L',f,(38,0,-2)); bone(k_,'forearm.L',f,(78,0,-32)); bone(k_,'uparm.R',f,(36+5*g,0,2)); bone(k_,'forearm.R',f,(80+10*g,0,30+6*g)); 
    for f,a in((1,(14,0,0)),(40,(12,4,0)),(58,(0,-14,0)),(90,(2,-10,0)),(337,(13,0,0)),(400,(13,2,0)),(412,(-4,8,0)),(440,(-3,10,3)),(452,(-2,-9,0)),(468,(8,0,0))): bone(k_,'head',f,a)
    brows(k_,400); brows(k_,413,1.6); lids(k_,400,.8); lids(k_,413,1.4); brows(k_,460,.9); K(k_,'smile',430,0); K(k_,'smile',448,.7)
    for n,x in(('DinerA',1.08),('DinerB',1.68)): put(n,x,-.22,-.20,180); sit(N[n])
    eat(N['DinerA'],1,552,rnd); eat(N['DinerB'],1,190,rnd,62); eat(N['DinerB'],470,552,rnd,62); chat(N['DinerB'],252,470,rnd,30,[(280,320),(400,440)])
    a_=N['DinerA']
    for t0 in(228,508):  # he turns to stare at Mia's nose
        bone(a_,'head',t0,(8,0,0)); bone(a_,'head',t0+10,(-2,-52,0)); bone(a_,'chest',t0+10,(0,-16,0)); bone(a_,'head',t0+38,(-2,-52,4))
    for n,sx in(('TableA',-1),('TableB',1)): put(n,2.85+sx*.72,-1.35,-.375,90*-sx); sit(N[n])
    chat(N['TableA'],1,552,rnd,0,[(6,50),(110,150),(190,240),(330,380),(480,520)]); eat(N['TableB'],60,300,rnd,70); chat(N['TableB'],300,552,rnd,0,[(385,430),(525,550)])
    put('ChatA',-3.75,-.62,0,68); put('ChatB',-3.12,-.42,0,-112); chat(N['ChatA'],1,270,rnd,0,[(1,34),(120,150)]); chat(N['ChatB'],1,270,rnd,0,[(40,92),(155,170)])
    for n,yw in(('ChatA',26),('ChatB',160-112)): 
        q=N[n]; bone(q,'head',278,(0,0,0)); bone(q,'head',290,(-2,yw if n=='ChatA' else 58,0)); bone(q,'head',336,(-2,yw if n=='ChatA' else 58,4)); brows(q,290,1.3); K(q,'jaw_open',292,.3)
    q=N['ChatA']; bone(q,'uparm.R',284,(5,0,12)); bone(q,'forearm.R',284,(18,0,0)); bone(q,'uparm.R',297,(74,0,-14)); bone(q,'forearm.R',297,(12,0,0)); bone(q,'uparm.R',325,(72,0,-14)); bone(q,'uparm.R',336,(20,0,8))
    walk(N['WalkA'],1,176,(-1.75,-1.75,0),(-7.4,-1.55,0),26,yaw=0); walk(N['WalkB'],1,130,(6.1,-2.55,0),(1.75,-2.5,0),25,True); 
    bone(N['WalkA'],'head',14,(0,-34,0)); bone(N['WalkA'],'head',26,(0,-30,0))   # nods to Youness as they pass
    w_=N['WalkB'].rig; w_.location=(-1.3,-2.05,0); w_.keyframe_insert('location',frame=272); w_.location=(-3.6,-2.0,0); w_.keyframe_insert('location',frame=340)
    for f in range(272,341,3): npc.stepcyc(N['WalkB'],f,2*math.pi*(f-272)/25,15,1.,True)
    from town import mkobj as mo
    from char import mesh_sdf,cap,S as Sx,pmat as pm
    import char as ch
    g_,f_=mesh_sdf(lambda p:Sx(np.maximum(ch.L(np.maximum(np.abs(p-np.array([0,0,-.24]))-np.array([.055,.12,.14]),0))-.012,p[...,2]+.10),ch.L(np.maximum(np.abs(p-np.array([0,0,-.22]))-np.array([.052,.115,.15]),0))-.006,.002),(-.09,-.16,-.42),(.09,.16,-.08),.009); bag=mo('ShoppingBag',g_,f_,pm('BagM',(.50,.33,.15),.8,.3,120)); hs_=[]
    def attach(o,C,b,off=(0,0,0)): o.parent=C.rig; o.parent_type='BONE'; o.parent_bone=b; bpy.context.view_layer.update(); pb=C.rig.data.bones[b]; o.matrix_parent_inverse=(pb.matrix_local@__import__('mathutils').Matrix.Translation((0,pb.length,0))).inverted(); o.location=(Vector(pb.tail_local)+Vector(off)); bpy.data.collections[C.name].objects.link(o) if o.name not in bpy.data.collections[C.name].objects else None
    attach(bag,N['WalkB'],'hand.R',(0,0,.06))
    wd=pm('ChopM',(.45,.25,.10),.5)
    for n in('DinerA','DinerB','TableB'):
        for a in(0,1): bpy.ops.mesh.primitive_cylinder_add(radius=.004,depth=.24,vertices=6); o=bpy.context.object; o.name='Chopstick'; o.data.materials.append(wd); o.rotation_euler=(math.radians(72+5*a),0,.1); attach(o,N[n],'hand.R',(.01,-.07,.02+.012*a))
    bpy.context.view_layer.active_layer_collection=bpy.context.view_layer.layer_collection
    # ---- cameras (bound to timeline markers)
    def cam(n,keys,lens,foc,fst):
        if n!='S1_wide': keys=[(f,(l[0]*1.10,l[1]*1.10-.24,l[2]+.05),(t[0],t[1]-.24,t[2]+.045)) for f,l,t in keys]; foc=(foc[0],foc[1]-.24,foc[2])
        keys=keys[:1] if n!='S5_two_shot_lie2' else keys[1:2]
        cd=bpy.data.cameras.new(n); o=bpy.data.objects.new(n,cd); s.collection.objects.link(o); cd.lens=lens; cd.dof.use_dof=True; cd.dof.aperture_fstop=fst
        for f,loc,tg in keys: o.location=loc; o.rotation_euler=(Vector(tg)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); o.keyframe_insert('location',frame=f); o.keyframe_insert('rotation_euler',frame=f); cd.dof.focus_distance=(Vector(foc)-Vector(loc)).length; cd.dof.keyframe_insert('focus_distance',frame=f)
        mk_=s.timeline_markers.new(n,frame=dict((a,b) for a,b,_ in SHOTS)[n]); mk_.camera=o; return o
    cam('S1_wide',[(1,(-1.9,-7.2,1.75),(-.35,0,1.75)),(96,(-1.0,-5.6,1.60),(-.10,0,1.62))],30,(0,0,1.4),4)
    cam('S2_youness',[(97,(.62,-1.02,1.52),(-.26,.05,1.43)),(168,(.56,-.96,1.52),(-.25,.05,1.44))],50,(-.22,-.02,1.5),2.8)
    cam('S3_mia_lie1',[(169,(-.70,-.98,1.50),(.20,.02,1.44)),(276,(-.64,-.90,1.50),(.18,.02,1.455))],52,(.2,-.02,1.5),2.8)
    cam('S4_reaction',[(277,(.42,-.82,1.50),(-.235,.02,1.475)),(336,(.36,-.75,1.50),(-.235,.02,1.48))],56,(-.21,-.02,1.5),2.8)
    cam('S5_two_shot_lie2',[(337,(0,-1.78,1.47),(0,0,1.40)),(400,(0,-1.62,1.48),(0,0,1.43)),(468,(0,-1.48,1.48),(0,0,1.445))],52,(0,-.02,1.5),3.2)
    cam('S6_mia_truth',[(469,(-.62,-.86,1.49),(.185,.02,1.455)),(552,(-.54,-.76,1.49),(.185,.02,1.465))],56,(.2,-.02,1.5),2.8)
    # sound strip-free: audio is mixed by audio.py; nose log for QC
    json.dump({C.name:C.log for C in(Y,M)},open(ROOT+'/docs/nose_ledger.json','w'),indent=1)
    s.camera=bpy.data.objects['S1_wide']; bpy.ops.wm.save_as_mainfile(filepath=BLEND,compress=True)
def setcam(s,f):
    for n,a,b in SHOTS:
        if a<=f<=b: s.camera=bpy.data.objects[n]
BOX=(.0,1.,.03,.585)   # S1: full-width street band is re-rendered every frame so every walker has true foot shadows
SEEN={'S1_wide':None,'S2_youness':[],'S3_mia_lie1':['DinerA','DinerB','TableA','TableB'],'S4_reaction':[],'S5_two_shot_lie2':['Keeper'],'S6_mia_truth':['DinerA','DinerB','TableA','TableB']}
CASTN=['Youness','Mia','Keeper','DinerA','DinerB','TableA','TableB','ChatA','ChatB','WalkA','WalkB']
def load_plan(): return json.load(open(ROOT+'/renders/plan.json'))
def mode(s,shot,plate,plan=None):
    """plate: town only, high quality, rendered once per shot. actors: characters with alpha, the town acting as a holdout so counters and posts still hide people.
    Close-ups: parts that never enter the picture, far street lights and 3D steam (now added in comp.py) are switched off."""
    r=s.render; town=[o for o in bpy.data.collections['Town'].all_objects if o]; w=shot=='S1_wide'; cull=set(plan[shot]['cull']) if plan and not plate and not w else set()
    ov=RC.SHOT_OVERRIDE.get(shot,{}); r.resolution_percentage=RC.SCALE_WIDE if w else (RC.SCALE_PLATE if plate else ov.get('scale',RC.SCALE_ACTORS)); r.use_border=False; r.use_crop_to_border=False
    for o in town:
        st=o.name.startswith('Steam'); o.is_holdout=not(plate or w or st); o.visible_camera=(not plate) if st else o.type!='LIGHT'
        o.hide_render=(st and not w) or (not plate and not w and o.name.split('.')[0] in RC.FAR_LIGHTS)
    for n in CASTN:
        on=n in('Youness','Mia') or SEEN[shot] is None or n in SEEN[shot]
        for o in [o for o in bpy.data.collections[n].all_objects if o]:
            o.hide_render=not on or (o.name in cull and (n not in('Youness','Mia') or o.name.endswith(RC.LOWER))); o.visible_camera=not plate
    r.film_transparent=not plate; r.image_settings.file_format='PNG'; r.image_settings.color_mode='RGB' if plate else 'RGBA'; r.image_settings.compression=30
    s.cycles.samples=RC.SAMPLES_PLATE if plate else (RC.SAMPLES_ACTORS_WIDE if w else ov.get('samples',RC.SAMPLES_ACTORS)); s.cycles.adaptive_threshold=.02 if plate else RC.NOISE_ACTORS
def region(s,shot,info):
    """draw only the rectangle that contains the actors"""
    r=s.render; b=BOX if shot=='S1_wide' else info.get('box',[0,1,0,1]); r.use_border=True; r.border_min_x,r.border_max_x,r.border_min_y,r.border_max_y=b
def shot_of(f): return next(x for x in SHOTS if x[1]<=f<=x[2])
if __name__=='__main__':
    m=sys.argv[1]
    if m=='build': build(); print('BUILT')
    elif m in('plates','render','still'):
        bpy.ops.wm.open_mainfile(filepath=BLEND); s=bpy.context.scene; rset(s); R=ROOT+'/renders'; plan=load_plan() if m!='plates' else None
        for o in s.objects: o.hide_viewport=False
        if m=='plates': jobs=[(f'{R}/plates/{n}.png',(a+b)//2,n,True) for n,a,b in SHOTS]
        else:
            only=set(sys.argv[2:]) if m=='render' else set(); want=set(map(int,sys.argv[2:])) if m=='still' else None
            jobs=[(f'{R}/actors/{int(f):05d}.png',int(f),n,False) for n,_,_ in SHOTS for f,i in plan[n]['frames'].items() if i['draw']==int(f) and (want is None or int(f) in want) and (not only or n in only)]
        if os.environ.get('STATS'):   # timestamps of Cycles' own status messages, for finding bottlenecks
            T0=[time.time(),'']
            def st_(x,*a):
                x=str(x).split('|')[-1].strip()
                if x!=T0[1]: print('STAT %.2f %s'%(time.time()-T0[0],x[:70]),flush=True); T0[1]=x
            bpy.app.handlers.render_stats.append(st_)
        todo=[j for j in jobs if not os.path.exists(j[0])]; print('TODO',len(todo),'of',len(jobs),flush=True); last=None; t0=time.time()
        for k,(p,f,n,pl) in enumerate(todo):
            os.makedirs(os.path.dirname(p),exist_ok=True)
            if (n,pl)!=last: mode(s,n,pl,plan); last=(n,pl)
            t=time.time(); s.frame_set(f if pl else f//10,subframe=0. if pl else (f%10)/10); s.camera=bpy.data.objects[n]
            if not pl: region(s,n,plan[n]['frames'][str(f)])
            s.render.filepath=p[:-4]+'.part.png'; bpy.ops.render.render(write_still=True); os.replace(p[:-4]+'.part.png',p)
            print('FRAME',n,f,round(time.time()-t,1),'| %d/%d, about %d min left'%(k+1,len(todo),(time.time()-t0)/(k+1)*(len(todo)-k-1)/60),flush=True)
