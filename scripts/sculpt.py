"""Bare-head sculpt review, identical camera and lighting for any version.
python3 sculpt.py sheet OUT names...  |  python3 sculpt.py spin MODULE OUTDIR name [frames]"""
import sys,os,importlib; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
mode=sys.argv[1]
if mode=='spin': import types; sys.modules['char']=importlib.import_module(sys.argv[2])
from studio import *; import char, subprocess
s=studio(12); s.view_settings.exposure=.15
w=s.world.node_tree.nodes['Background'].inputs[0]; w.default_value=(.030,.038,.050,1); bpy.data.objects.remove(bpy.data.objects['Cyc'])
clay=pmat('Clay',(.42,.30,.24),.6,0,Subsurface_Weight=.05); eye=pmat('EyeC',(.75,.75,.75),.25,Coat_Weight=1.)
def head(n,X):
    c=CAST[n](); c.setdefault('er',.029); c['er']*=1.13; r=build_head(n,c); o=r[0]; o.data.materials.clear(); o.data.materials.append(clay); o.scale=(1.2,)*3; o.location=(X,0,1.5)
    for sg in (1,-1):
        bpy.ops.mesh.primitive_uv_sphere_add(radius=c['er'],segments=32,ring_count=20); e=bpy.context.object; e.data.shade_smooth(); e.data.materials.append(eye); L_=[e]
        for u in (True,False): l=char.lid(f'l{n}{sg}{u}',sg,clay,u,c['er']+.0012); l.rotation_euler.x=math.radians(-22 if u else 19); L_.append(l)
        for z_ in L_: z_.parent=o; z_.location=(sg*char.EYE[0],char.EYE[1],char.EYE[2])
    return o,c
def lights(X): area('K',(X-1.3,-1.1,2.6),(X,0,1.45),38,(1,.95,.9),.5); area('F',(X+1.5,-1.8,1.5),(X,0,1.45),9,(.7,.8,1),1.2); area('R',(X+.6,1.5,2.2),(X,0,1.5),30,(.8,.9,1),.5)
if mode=='sheet':
    out=sys.argv[2]; names=sys.argv[3:]
    for i,n in enumerate(names):
        X=i*4.; o,c=head(n,X); lights(X)
        for j,(l,a) in enumerate((((-1.9,-.03,1.46),0),((-1.35,-1.35,1.50),0),((0,-1.9,1.47),0),((-1.9,-.03,1.46),180+45),((0,-1.9,1.47),180))): o.rotation_euler.z=math.radians(a); shoot(s,(X+l[0],l[1],l[2]),(X,-.03 if a==0 else 0,1.455),112,f'/tmp/k_{n}{j}.png',(460,520),11)
        o.rotation_euler.z=0
        if i==0:
            k=o.data.shape_keys.key_blocks['nose_grow_m']
            for j,L_ in enumerate((.03,.085,.185,.40,1.0)): g_=L_/1.2-c['nose']; k.value=max(0,g_); o.data.shape_keys.key_blocks['nose_shrink_m'].value=max(0,-g_); sh=max(0,L_-.1)*.5; shoot(s,(X-1.55,-1.05-sh,1.50) if L_<.3 else (X-1.9,-.03-sh,1.46),(X,-.05-sh,1.455),112 if L_<.3 else (70 if L_<.6 else 38),f'/tmp/k_z{j}.png',(460,520),11)
    names=names+['z']; ins=[x for n in names for j in range(5) for x in('-i',f'/tmp/k_{n}{j}.png')]; k=len(names)
    subprocess.run(['ffmpeg','-y','-loglevel','error',*ins,'-filter_complex',''.join(''.join(f'[{r*5+j}]' for j in range(5))+f'hstack=5[r{r}];' for r in range(k))+''.join(f'[r{r}]' for r in range(k))+f'vstack={k}',out])
else:
    D,n,N=sys.argv[3],sys.argv[4],int(sys.argv[5]); os.makedirs(D,exist_ok=True); o,c=head(n,0.); lights(0.)
    for i in range(N): o.rotation_euler.z=2*math.pi*i/N; shoot(s,(0,-2.05,1.47),(0,0,1.455),104,f'{D}/{i:03d}.png',(480,600),11)
