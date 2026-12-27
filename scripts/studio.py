"""Cinematic character studio: python3 studio.py face|turn|lineup|expr [names]"""
import sys,os,time,math; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy; from mathutils import Vector
import char; from char import *; from town import area
def studio(sp=20):
    bpy.ops.wm.read_factory_settings(use_empty=True); s=bpy.context.scene; r=s.render; r.engine='CYCLES'; c=s.cycles; c.samples=sp; c.use_denoising=True; c.max_bounces=4; c.adaptive_threshold=.03; r.use_persistent_data=True; s.view_settings.look='AgX - Medium High Contrast'; s.view_settings.exposure=.25
    w=bpy.data.worlds.new('w'); s.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.020,.030,.045,1)
    n=40; vs=[];fs=[]
    for i in range(n+1):
        a=i/n; y,z=((-7+a*2*9.2,0) if a<.5 else (2.2+3*math.sin((a-.5)*2*1.57),3-3*math.cos((a-.5)*2*1.57)))
        vs+=[(-60,y,z),(60,y,z)]
    vs+=[(-60,5.2,9),(60,5.2,9)]
    for i in range(n+1): fs.append((i*2,i*2+1,i*2+3,i*2+2))
    mkobj('Cyc',np.array(vs),np.array(fs),pmat('Cyc',(.075,.105,.115),.75)); return s
def rig3(x,span=1.,k=1.):
    area('Key',(x-1.7*span,-2.2,2.75),(x,0,1.35),95*k*span,(1,.88,.74),.9); area('Fill',(x+2.4*span,-2.4,1.7),(x,0,1.3),26*k*span,(.55,.72,1.),1.8); area('Rim',(x+1.3*span,1.9,2.7),(x,0,1.45),110*k*span,(.70,.84,1.),.6); area('Rim2',(x-1.5*span,1.8,2.3),(x,0,1.4),55*k*span,(1.,.72,.45),.5); area('BG',(x,1.2,.4),(x,4.5,1.6),45*span,(1.,.60,.30),1.5)
def shoot(s,loc,tgt,lens,fn,wh,f=2.8):
    if not s.camera: cd=bpy.data.cameras.new('c'); s.camera=bpy.data.objects.new("c",cd); s.collection.objects.link(s.camera)
    o=s.camera; o.data.lens=lens; o.location=loc; o.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); o.data.dof.use_dof=True; o.data.dof.focus_distance=(Vector(tgt)-Vector(loc)).length-.06; o.data.dof.aperture_fstop=f; s.render.resolution_x,s.render.resolution_y=wh; s.render.filepath=fn; t=time.time(); bpy.ops.render.render(write_still=True); print('SHOT',fn,round(time.time()-t),flush=True)
def neutral(C,f=1,op=1.):
    for g,sd in((1,'L'),(-1,'R')): bone(C,f'uparm.{sd}',f,(5,0,-12*g)); bone(C,f'forearm.{sd}',f,(16,0,0)); bone(C,f'hand.{sd}',f,(5,0,0))
    lids(C,f,op); look(C,f,0,0); brows(C,f)
if __name__=='__main__':
    m=sys.argv[1]; names=sys.argv[2:] or list(CAST); s=studio()
    if m=='turn':   # front / three-quarter / side
        for i,n in enumerate(names):
            C=build(n,CAST[n](),i+1); neutral(C); K(C,'smile',1,.35); C.rig.location.x=i*6; rig3(i*6,1.,1.25)
            for j,a in enumerate((0,38,90)): C.rig.rotation_euler.z=math.radians(a); s.frame_set(1); shoot(s,(i*6,-4.6,1.15),(i*6,0,.90),78,f'/tmp/t_{n}{j}.png',(400,800),8)
            for o in list(bpy.data.collections[n].all_objects): o.hide_render=True
    if m=='johnny':
        C=build('Johnny',CAST['Johnny'](),3); neutral(C); K(C,'smile',1,.6); char.long_nose(C,4.0,.7,.30,0); C.rig.rotation_euler.z=math.radians(90); C.rig.location.x=-1.9; Y=build('Youness',CAST['Youness'](),1); neutral(Y); Y.rig.location=(1.1,.75,0); Y.rig.rotation_euler.z=math.radians(-28); brows(Y,1,.9,0,.7); look(Y,1,-16,2); lids(Y,1,1.25); rig3(-1.2,1.3,1.2); rig3(1.4,1.3,.8); s.frame_set(1); shoot(s,(.35,-6.6,1.45),(.25,0,1.02),46,'/tmp/johnny.png',(1280,620),8)
    if m=='expr':
        E=dict(happy=dict(smile=1,jaw_open=.35,squint=1,op=.9,up=.5),surprised=dict(jaw_open=.75,round=.45,op=1.5,up=1.6),confused=dict(frown=.5,smirk=.35,one=1.6,up=-.2,tilt=4,op=.95,hd=(0,0,11)),awkward=dict(wide=1,smile=.75,jaw_open=.08,up=1.1,tilt=-13,op=1.15,lk=(-20,3),hd=(3,8,6)))
        for i,n in enumerate(names):
            C=build(n,CAST[n](),i+1); neutral(C); C.rig.location.x=i*6; rig3(i*6)
            for j,(en,e) in enumerate(E.items()):
                f=j+2; e=dict(e); lids(C,f,e.pop('op',1)); brows(C,f,e.pop('up',0),e.pop('tilt',0),e.pop('one',0)); look(C,f,*e.pop('lk',(-6,0))); bone(C,'head',f,e.pop('hd',(0,-10,0)))
                for k in('smile','jaw_open','squint','round','frown','smirk','wide'): K(C,k,f,e.get(k,0))
                s.frame_set(f); shoot(s,(i*6-.55,-1.45,1.55),(i*6,-.03,1.50),84,f'/tmp/e_{n}{j}.png',(480,480))
    if m=='prof':
        for i,n in enumerate(names): C=build(n,CAST[n](),i+1); neutral(C); C.rig.location.x=i*6; rig3(i*6); K(C,'jaw_open',1,.0); K(C,'jaw_open',2,.8); s.frame_set(1); shoot(s,(i*6-1.75,-.55,1.52),(i*6,-.01,1.45),80,f'/tmp/p_{n}.png',(640,640),5.6); s.frame_set(2); shoot(s,(i*6-1.0,-1.25,1.52),(i*6,-.03,1.475),76,f'/tmp/q_{n}.png',(640,640))
    if m=='face':
        for i,n in enumerate(names): C=build(n,CAST[n](),i+1); neutral(C); K(C,'smile',1,.35); K(C,'squint',1,.25); bone(C,'head',1,(0,-14,3)); look(C,1,-8,0); C.rig.location.x=i*6; rig3(i*6); s.frame_set(1); shoot(s,(i*6-.62,-1.45,1.52),(i*6,-.03,1.475),76,f'/tmp/s_{n}.png',(640,640))
