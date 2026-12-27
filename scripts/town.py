"""Night street: noodle shop, houses, well, lanterns, cobbles, lights."""
import bpy, math, numpy as np, random
from mathutils import Vector
from char import pmat, mkobj
R=random.Random(4)
def box(n,c,s,m,bev=.012,rot=(0,0,0)):
    bpy.ops.mesh.primitive_cube_add(size=1,location=c,rotation=rot); o=bpy.context.object; o.name=n; o.scale=s; bpy.ops.object.transform_apply(location=False,rotation=False)
    if bev: b=o.modifiers.new('b','BEVEL'); b.width=bev; b.segments=2; 
    o.data.materials.append(m); return o
def cyl(n,c,r,h,m,r2=None,v=28,rot=(0,0,0)):
    bpy.ops.mesh.primitive_cone_add(radius1=r,radius2=r if r2 is None else r2,depth=h,vertices=v,location=c,rotation=rot); o=bpy.context.object; o.name=n; o.data.shade_smooth_by_angle() if hasattr(o.data,'shade_smooth_by_angle') else o.data.shade_smooth(); o.data.materials.append(m); b=o.modifiers.new('b','BEVEL'); b.width=min(.01,h*.2); b.segments=2; return o
def lathe(n,c,prof,m,v=36):
    vs=[];fs=[];k=len(prof)
    for i in range(v):
        a=2*math.pi*i/v
        for r,z in prof: vs.append((r*math.cos(a),r*math.sin(a),z))
    for i in range(v):
        for j in range(k-1): fs.append((i*k+j,((i+1)%v)*k+j,((i+1)%v)*k+j+1,i*k+j+1))
    o=mkobj(n,np.array(vs),np.array(fs),m); o.location=c; return o
def emit(n,c,e):
    m=bpy.data.materials.new(n); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']; m.cycles.emission_sampling='NONE'; b.inputs['Base Color'].default_value=(*c,1); b.inputs['Emission Color'].default_value=(*c,1); b.inputs['Emission Strength'].default_value=e; return m
def wood(n,c1,c2,sc=6):
    m=pmat(n,c1,.55,0); N=m.node_tree.nodes; l=m.node_tree.links; tc=N.new('ShaderNodeTexCoord'); mp=N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(1.2,9,9); t=N.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value=sc; t.inputs['Detail'].default_value=5; t.inputs['Distortion'].default_value=1.2
    r=N.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position=.35; r.color_ramp.elements[0].color=(*c2,1); r.color_ramp.elements[1].position=.68; r.color_ramp.elements[1].color=(*c1,1)
    l.new(tc.outputs['Object'],mp.inputs[0]); l.new(mp.outputs[0],t.inputs['Vector']); l.new(t.outputs[0],r.inputs[0]); b=N['Principled BSDF']; l.new(r.outputs[0],b.inputs['Base Color']); bp=N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=.35; bp.inputs['Distance'].default_value=.004; l.new(t.outputs[0],bp.inputs['Height']); l.new(bp.outputs[0],b.inputs['Normal']); return m
def cobble():
    m=pmat('Cobble',(.10,.095,.09),.5); N=m.node_tree.nodes; l=m.node_tree.links; tc=N.new('ShaderNodeTexCoord'); b=N['Principled BSDF']
    v=N.new('ShaderNodeTexVoronoi'); v.feature='DISTANCE_TO_EDGE'; v.inputs['Scale'].default_value=6; v2=N.new('ShaderNodeTexVoronoi'); v2.inputs['Scale'].default_value=6
    for x in(v,v2): l.new(tc.outputs['Object'],x.inputs['Vector'])
    r=N.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position=.01; r.color_ramp.elements[1].position=.16; l.new(v.outputs[0],r.inputs[0])
    h=N.new('ShaderNodeHueSaturation'); h.inputs['Saturation'].default_value=.25; h.inputs['Value'].default_value=.22; l.new(v2.outputs['Color'],h.inputs['Color'])
    mx=N.new('ShaderNodeMixRGB'); mx.blend_type='MULTIPLY'; mx.inputs[0].default_value=1; l.new(h.outputs[0],mx.inputs[1]); l.new(r.outputs[0],mx.inputs[2]); mw=N.new('ShaderNodeMixRGB'); mw.inputs[0].default_value=.55; mw.inputs[2].default_value=(.085,.075,.065,1); l.new(mx.outputs[0],mw.inputs[1]); l.new(mw.outputs[0],b.inputs['Base Color'])
    n=N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=.9; l.new(tc.outputs['Object'],n.inputs['Vector']); rr=N.new('ShaderNodeMapRange'); rr.inputs[1].default_value=.40; rr.inputs[2].default_value=.62; rr.inputs[3].default_value=.16; rr.inputs[4].default_value=.62; l.new(n.outputs[0],rr.inputs[0]); l.new(rr.outputs[0],b.inputs['Roughness'])
    bp=N.new('ShaderNodeBump'); bp.inputs['Distance'].default_value=.03; bp.inputs['Strength'].default_value=.8; l.new(r.outputs[0],bp.inputs['Height']); l.new(bp.outputs[0],b.inputs['Normal']); return m
def tiles(n,c,w,d,drop,m,rows=7,face=1):
    """tiled slope running down toward -y"""
    vs=[];fs=[]; nx=int(w/.05)
    for r in range(rows):
        for e in(0,1):
            f=(r+e)/rows; 
            for i in range(nx+1):
                x=-w/2+w*i/nx; vs.append((x,-d*f*face-.02*e*face,-drop*f+.018*abs(math.sin(x/.16*math.pi))+(.022 if e else .0)))
        b=len(vs)-2*(nx+1)
        for i in range(nx): fs.append((b+i,b+nx+1+i,b+nx+2+i,b+i+1))
    o=mkobj(n,np.array(vs),np.array(fs),m); o.location=c; s=o.modifiers.new('s','SOLIDIFY'); s.thickness=.03; return o
def text(n,t,c,sz,m,ext=.012,rot=(math.pi/2,0,0)):
    f=bpy.data.curves.new(n,'FONT'); f.body=t; f.size=sz; f.extrude=ext; f.bevel_depth=.002; f.align_x='CENTER'; f.align_y='CENTER'; o=bpy.data.objects.new(n,f); o.location=c; o.rotation_euler=rot; bpy.context.collection.objects.link(o); f.materials.append(m); return o
def area(n,loc,tgt,e,c,sz,szy=None):
    l=bpy.data.lights.new(n,'AREA'); l.energy=e; l.color=c; l.size=sz
    if szy: l.shape='RECTANGLE'; l.size_y=szy
    o=bpy.data.objects.new(n,l); bpy.context.collection.objects.link(o); o.location=loc; o.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); return o
def point(n,loc,e,c,r=.05):
    l=bpy.data.lights.new(n,'POINT'); l.energy=e; l.color=c; l.shadow_soft_size=r; o=bpy.data.objects.new(n,l); bpy.context.collection.objects.link(o); o.location=loc; return o
def lantern(i,x,y,z,m,mc,s=1.):
    lathe(f'Lantern{i}',(x,y,z),[(.05*s,-.17*s),(.10*s,-.15*s)]+[((.135+.008*math.cos(k*math.pi))*s,(-.11+.0245*k)*s) for k in range(10)]+[(.10*s,.15*s),(.05*s,.17*s)],m); cyl(f'LCapA{i}',(x,y,z+.18*s),.06*s,.03*s,mc); cyl(f'LCapB{i}',(x,y,z-.18*s),.06*s,.03*s,mc); cyl(f'LStr{i}',(x,y,z+.30*s),.004,.24*s,mc,v=6)
def bowl(n,c,m,s=1.):
    return lathe(n,c,[(.001,.012),(.035*s,.012),(.038*s,0),(.045*s,0),(.047*s,.012),(.075*s,.030*s),(.095*s,.062*s),(.102*s,.088*s),(.098*s,.088*s),(.088*s,.060*s),(.066*s,.032*s),(.03*s,.020*s),(.001,.018*s)],m)
def house(i,x,y,w,d,h,wall,roof,tim,win,dark,door):
    box(f'House{i}',(x,y,h/2),(w,d,h),wall,.02); f=y-d/2
    vs=np.array([(-w/2-.2,-d/2-.25,0),(w/2+.2,-d/2-.25,0),(w/2+.2,d/2+.25,0),(-w/2-.2,d/2+.25,0),(-w/2-.1,0,w*.42),(w/2+.1,0,w*.42)]); o=mkobj(f'RoofB{i}',vs,np.array([(0,3,2),(0,2,1)]),roof); 
    mkobj(f'Gable{i}',vs*np.array([.92,.92,.9]),np.array([(0,4,3),(1,2,5)]),wall).location=(x,y,h); o.location=(x,y,h)
    tiles(f'RoofT{i}',(x,y,h+w*.42),w+.4,d/2+.3,w*.42+.02,roof,9)
    for sx in(-1,1): box(f'Tim{i}{sx}',(x+sx*(w/2-.06),f-.02,h/2),(.12,.06,h),tim)
    for zz in(h*.5,h-.07): box(f'TimH{i}{zz:.1f}',(x,f-.02,zz),(w,.06,.12),tim)
    nw=2 if w>2.4 else 1
    for fl in(.27,.74):
        for k in range(nw):
            wx=x+(k-(nw-1)/2)*w*.46; 
            if fl<.5 and k==0: box(f'Door{i}',(wx,f-.02,.98),(.85,.07,1.95),door); box(f'DoorF{i}',(wx,f-.015,1.02),(1.0,.05,2.08),tim); cyl(f'Knob{i}',(wx+.3,f-.075,.98),.025,.04,dark,rot=(math.pi/2,0,0)); continue
            lit=R.random()<.62; box(f'Win{i}{fl}{k}',(wx,f-.012,h*fl),(.62,.04,.78),win if lit else dark,0)
            for a,b,c,e in((0,.41,.74,.07),(0,-.41,.78,.08),(.34,0,.06,.85),(-.34,0,.06,.85),(0,0,.035,.8),(0,.08,.65,.035)): box(f'WF{i}{fl}{k}{a}{b}',(wx+a,f-.045,h*fl+b),(c,.05,e),tim,.006)
    box(f'Chim{i}',(x+w*.28,y+.2,h+w*.45),(.34,.34,.9),wall)
def build_town():
    col=bpy.data.collections.new('Town'); bpy.context.scene.collection.children.link(col); bpy.context.view_layer.active_layer_collection=bpy.context.view_layer.layer_collection.children['Town']
    W=wood('Wood',(.26,.115,.045),(.10,.040,.016)); WD=wood('WoodDark',(.085,.040,.020),(.030,.014,.008)); red=pmat('RedCloth',(.42,.035,.022),.85,.5,300,Sheen_Weight=.4); tile=pmat('Tile',(.055,.070,.095),.42,.2,40); tile2=pmat('Tile2',(.16,.055,.035),.55,.3,40)
    metal=pmat('Metal',(.45,.43,.40),.28,.05,60,Metallic=1.); black=pmat('Iron',(.02,.02,.022),.45,.2,80); cer=pmat('Ceramic',(.62,.58,.50),.18,.03,60,Coat_Weight=.6); cerb=pmat('CeramicBlue',(.03,.10,.28),.18,0,60,Coat_Weight=.7); cerr=pmat('CeramicRed',(.40,.03,.02),.18,0,60,Coat_Weight=.7)
    lan=emit('LanternGlow',(1.,.15,.03),1.7); lan2=emit('PaperGlow',(1.,.50,.18),1.7); win=emit('WindowGlow',(1.,.42,.11),.85); dark=pmat('GlassDark',(.012,.018,.03),.08); bulb=emit('Bulb',(1.,.66,.32),14)
    walls=[pmat('Plaster%d'%i,c,.9,.6,28) for i,c in enumerate([(.36,.29,.21),(.24,.27,.27),(.38,.22,.16),(.27,.25,.20)])]; doors=[pmat('Door%d'%i,c,.5,.3,60) for i,c in enumerate([(.05,.13,.12),(.22,.05,.035),(.06,.07,.14)])]
    bpy.ops.mesh.primitive_plane_add(size=60,location=(0,0,0)); g=bpy.context.object; g.name='Street'; g.data.materials.append(cobble())
    # ----- noodle shop -----
    box('ShopFloor',(0,1.75,.04),(4.2,2.7,.08),W); box('ShopBack',(0,3.05,1.5),(4.3,.1,3.0),W); 
    for x in(-2.1,2.1): box('ShopSide',(x,1.8,1.5),(.1,2.5,3.0),pmat('SidePlaster%d'%x,(.20,.055,.035),.85,.35,28)); box('Post',(x,.42,1.3),(.15,.15,2.6),WD)
    box('Counter',(0,.52,.50),(4.05,.42,.94),W); box('CounterTop',(0,.47,1.0),(4.2,.62,.07),WD,.02)
    for k in range(14): box(f'Slat{k}',(-1.9+k*.292,.30,.48),(.035,.03,.86),WD,.005)
    box('Beam',(0,.42,2.56),(4.4,.18,.2),WD); box('Ceil',(0,1.7,2.95),(4.3,2.8,.06),WD)
    tiles('Awning',(0,.75,3.05),4.9,1.35,.55,tile,8); box('Upper',(0,1.95,3.5),(4.3,2.3,1.1),walls[0]); 
    for x in(-1.35,0,1.35):
        box('UpWin',(x,.79,3.62),(.56,.04,.62),win if x else dark,0)
        for a,b,cw,e in((0,.33,.68,.06),(0,-.33,.72,.07),(.30,0,.05,.68),(-.30,0,.05,.68),(0,0,.03,.62),(0,.05,.58,.03)): box('UpWF',(x+a,.76,3.62+b),(cw,.05,e),WD,.006)
        for sg in(-1,1): box('Shutter',(x+sg*.45,.77,3.62),(.24,.035,.66),pmat('Shut%d%d'%(x*10,sg),(.05,.13,.14),.6,.3,60),.006)
    for x in(-2.09,-.68,.68,2.09): box('UpTim',(x,.78,3.5),(.10,.05,1.1),WD)
    tiles('ShopRoof',(0,1.95,4.95),4.9,1.55,.95,tile,9)
    for k in range(5):  # split curtain
        x=-1.52+k*.76; n=16; vs=[];fs=[]
        for i in range(n+1):
            for j in range(7): u=i/n; vs.append((x-.35+.70*u,.36+.016*math.sin(u*14+k)*j/6,2.44-.36*j/6))
        for i in range(n):
            for j in range(6): a=i*7+j; fs.append((a,a+1,a+8,a+7))
        mkobj(f'Noren{k}',np.array(vs),np.array(fs),red)
    box('SignBoard',(0,-.62,2.78),(2.3,.07,.46),WD,.02); text('SignText','NOODLES',(0,-.665,2.775),.36,emit('SignGlow',(1.,.70,.32),3.5))
    for i,x in enumerate((-1.95,1.95,-1.42,1.42)): lantern(i,x,-.42,2.10 if i<2 else 2.2,lan if i<2 else lan2,black,1.15 if i<2 else .9)
    for r in range(2):
        z=1.62+r*.46; box(f'Shelf{r}',(0,2.88,z),(3.7,.26,.04),WD)
        for k in range(12):
            x=-1.7+k*.31+R.uniform(-.03,.03)
            if R.random()<.55: 
                for q in range(R.randint(1,4)): bowl(f'SB{r}{k}{q}',(x,2.86,z+.02+q*.035),R.choice([cer,cerb,cerr]),.95)
            else: h=R.uniform(.18,.28); lathe(f'Btl{r}{k}',(x,2.86,z+.02),[(.001,0),(.042,0),(.045,.01),(.045,h*.6),(.018,h*.78),(.016,h),(.001,h)],R.choice([cerb,cerr,pmat('Glz%d%d'%(r,k),(.12,.16,.06),.15)]))
    for k in range(5): box(f'Menu{k}',(-1.2+k*.6,2.98,2.55),(.20,.02,.42),lan2 if k==2 else W); 
    box('Stove',(.9,2.05,.5),(1.5,.6,.95),black); pot=[(.001,0),(.21,0),(.23,.02),(.23,.30),(.245,.31),(.245,.33),(.215,.33),(.21,.05),(.001,.05)]
    lathe('PotA',(.55,2.05,.98),pot,metal); lathe('PotB',(1.2,2.05,.98),pot,metal); cyl('Broth',(.55,2.05,1.24),.21,.01,pmat('Broth',(.35,.15,.04),.1)); 
    for k in range(4): cyl(f'Lad{k}',(-1.5+k*.16,2.78,2.35),.007,.36,metal,v=8); lathe(f'LadB{k}',(-1.5+k*.16,2.76,2.15),[(.001,0),(.03,.008),(.045,.035)],metal)
    # counter props: the empty bowl is the joke
    bowl('EmptyBowl',(-.03,.40,1.036),cerr,1.12); 
    for a in(0,1): cyl(f'Chop{a}',(-.02,.385+a*.017,1.133),.0038,.25,W,.0025,8,(0,math.pi/2-.02,.35+.06*a))
    for k in range(3): bowl(f'Stk{k}',(1.05,.50,1.036+k*.036),cer)
    cyl('Holder',(-.95,.50,1.09),.04,.11,cerb)
    for k in range(6): cyl(f'CH{k}',(-.95+R.uniform(-.02,.02),.5+R.uniform(-.02,.02),1.16),.0035,.2,W,v=6,rot=(R.uniform(-.13,.13),R.uniform(-.13,.13),0))
    lathe('SoyA',(-.78,.52,1.036),[(.001,0),(.03,0),(.032,.07),(.012,.10),(.012,.125),(.001,.125)],pmat('Soy',(.03,.012,.008),.1)); lathe('SoyB',(.80,.56,1.036),[(.001,0),(.03,0),(.032,.07),(.012,.10),(.012,.125),(.001,.125)],cerr)
    for x in(1.08,1.68): cyl('Stool',(x,-.22,.62),.17,.06,red); cyl('StoolLeg',(x,-.22,.3),.03,.6,black); cyl('StoolBase',(x,-.22,.015),.15,.03,black)
    for x,cc in((1.08,cerb),(1.68,cerr)): bowl('DineBowl',(x,.36,1.036),cc,1.1); cyl('DineBroth',(x,.36,1.10),.088,.008,pmat('Soup',(.40,.17,.045),.12))
    # table for two
    cyl('Table',(2.85,-1.35,.72),.40,.045,W); cyl('TableLeg',(2.85,-1.35,.36),.04,.70,black); cyl('TableFoot',(2.85,-1.35,.02),.22,.04,black)
    for sx in(-1,1):
        x=2.85+sx*.72; box('ChairSeat',(x,-1.35,.455),(.38,.38,.035),W); box('ChairBack',(x+sx*.185,-1.35,.78),(.03,.38,.30),W)
        for a in(-.16,.16):
            for b in(-.16,.16): box('ChairLeg',(x+a,-1.35+b,.22),(.035,.035,.44),WD,.004)
        bowl('TabBowl',(2.85+sx*.17,-1.33,.743),cerb if sx>0 else cer,1.05); cyl('Cup',(2.85+sx*.06,-1.52+.32*(sx>0),.785),.028,.08,cerr)
    # ----- neighbours -----
    house(1,-4.35,2.35,3.3,3.0,4.3,walls[1],tile2,WD,win,dark,doors[0]); house(2,-8.1,1.9,3.4,3.0,3.9,walls[2],tile,WD,win,dark,doors[1]); house(3,4.35,2.45,3.2,3.0,4.7,walls[2],tile,WD,win,dark,doors[2]); house(4,8.0,1.8,3.3,3.0,4.0,walls[3],tile2,WD,win,dark,doors[0])
    for i in range(6): house(10+i,-11+i*4.4,8.5+R.uniform(-.6,.6),3.4,3,5.2+R.uniform(-.5,1.2),R.choice(walls),R.choice([tile,tile2]),WD,win,dark,doors[i%3])
    house(20,-12.2,-1.4,3.2,3,4.2,walls[0],tile,WD,win,dark,doors[2]); house(21,12.2,-1.4,3.2,3,4.4,walls[1],tile2,WD,win,dark,doors[1])
    # well
    st=pmat('Stone',(.17,.165,.16),.85,.9,18); wx,wy=-4.6,-.9
    for r in range(4):
        for k in range(14): a=(k+.5*(r%2))*2*math.pi/14; box(f'WS{r}{k}',(wx+.55*math.cos(a),wy+.55*math.sin(a),.11+r*.2),(.17,.235,.185),st,.03,(0,0,a))
    for s_ in(-1,1): box('WP',(wx+s_*.62,wy,1.15),(.09,.09,2.1),WD)
    cyl('WAx',(wx,wy,1.75),.055,1.3,W,rot=(0,math.pi/2,0)); tiles('WRoofA',(wx,wy,2.6),1.6,.6,.42,tile2,5); o=tiles('WRoofB',(wx,wy,2.6),1.6,.6,.42,tile2,5); o.rotation_euler=(0,0,math.pi); cyl('WRope',(wx,wy,1.35),.011,.8,pmat('Rope',(.35,.25,.13),.9),v=8); lathe('WBucket',(wx,wy,.82),[(.001,0),(.10,0),(.13,.22),(.12,.22),(.09,.02),(.001,.02)],W)
    # clutter
    for i,(x,y) in enumerate([(-2.65,.55),(2.65,.45),(2.95,.75)]): lathe(f'Barrel{i}',(x,y,0),[(.001,0),(.22,0),(.27,.2),(.285,.4),(.27,.6),(.22,.8),(.001,.79)],W); [cyl(f'Hoop{i}{z}',(x,y,z),.279,.035,black) for z in(.2,.6)]
    box('Crate',(-3.05,.35,.22),(.44,.44,.44),W,rot=(0,0,.3)); leaf=pmat('Leaf',(.03,.10,.03),.5)
    for i,(x,y) in enumerate([(-2.42,-.05),(2.40,-.1),(5.3,.75)]):
        lathe(f'Plant{i}',(x,y,0),[(.001,0),(.11,0),(.15,.24),(.13,.24),(.001,.2)],pmat(f'Terra{i}',(.36,.12,.06),.8,.4,50)); vs=[];fs=[]
        for k in range(90):
            a=R.uniform(0,6.28);e=R.uniform(.25,1.35);r=R.uniform(.12,.36); p=Vector((math.cos(a)*math.cos(e)*r,math.sin(a)*math.cos(e)*r,.24+math.sin(e)*r)); t=Vector((-math.sin(a),math.cos(a),0))*.022; u=Vector((math.cos(a),math.sin(a),R.uniform(-.3,.5)))*.055; b=len(vs); vs+=[p-u,p+t,p+u,p-t]; fs+=[(b,b+1,b+2),(b,b+2,b+3)]
        mkobj(f'PLeaf{i}',np.array(vs),np.array(fs),leaf).location=(x,y,0)
    # street lamp + string lights
    cyl('LampPost',(3.6,-1.2,1.5),.045,3.0,black); cyl('LampBase',(3.6,-1.2,.12),.11,.24,black,.07); cyl('LampGlass',(3.6,-1.2,3.1),.08,.26,bulb,.12); cyl('LampCap',(3.6,-1.2,3.28),.17,.12,black,.02)
    for (a,b) in(((-2.6,.9,3.7),(-10,-1.6,3.7)),((2.6,.9,3.7),(10,-1.6,3.7))):
        for k in range(17):
            f=k/16; p=[a[i]+(b[i]-a[i])*f for i in range(3)]; p[2]-=.75*4*f*(1-f)*.6; bpy.ops.mesh.primitive_uv_sphere_add(radius=.032,location=p,segments=10,ring_count=6); bpy.context.object.data.materials.append(bulb); bpy.context.object.name='FairyBulb'
    # moon + stars
    bpy.ops.mesh.primitive_uv_sphere_add(radius=1.5,location=(-16,42,20)); bpy.context.object.name='Moon'; bpy.context.object.data.materials.append(emit('MoonMat',(.75,.84,1.),1.6))
    # lights
    area('ShopCeil',(0,1.5,2.8),(0,1.4,0),80,(1.,.66,.38),2.6,1.2); area('CounterGlow',(0,.55,2.45),(0,-.2,1.0),24,(1.,.68,.40),2.2,.3)
    area('Moonlight',(-7,3,9),(0,-.5,1),420,(.42,.58,1.),2.5); area('MoonRim',(4.5,3.5,6.),(0,0,1.4),190,(.45,.60,1.),1.5)
    area('StreetKey',(.7,-3.3,2.7),(0,-.2,1.4),88,(1.,.86,.70),1.2); point('LampPt',(3.6,-1.2,3.1),60,(1.,.62,.30),.12)
    for x in(-1.95,1.95): point('LanPt',(x,-.66,2.05),7,(1.,.30,.10),.12)
    for x,y in((-6,-2.2),(7,-2.0),(-3,5.2),(4,5.2)): point('StreetPt',(x,y,2.6),45,(1.,.55,.24),.3)
    w=bpy.data.worlds.new('Night'); bpy.context.scene.world=w; w.use_nodes=True; N=w.node_tree.nodes; l=w.node_tree.links; bg=N['Background']; tc=N.new('ShaderNodeTexCoord'); s=N.new('ShaderNodeSeparateXYZ'); r=N.new('ShaderNodeValToRGB'); e=r.color_ramp.elements; e[0].color=(.040,.050,.105,1); e[0].position=.0; e[1].position=.45; e[1].color=(.006,.010,.034,1); l.new(tc.outputs['Generated'],s.inputs[0]); l.new(s.outputs[2],r.inputs[0]); l.new(r.outputs[0],bg.inputs[0]); bg.inputs[1].default_value=1.0
    # steam cards
    m=bpy.data.materials.new('Steam'); m.use_nodes=True; N=m.node_tree.nodes; l=m.node_tree.links; N.clear(); out=N.new('ShaderNodeOutputMaterial'); mix=N.new('ShaderNodeMixShader'); tr=N.new('ShaderNodeBsdfTransparent'); em=N.new('ShaderNodeEmission'); em.inputs[0].default_value=(1,.80,.60,1); em.inputs[1].default_value=.45
    tc=N.new('ShaderNodeTexCoord'); mp=N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(1.3,.8,1); no=N.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value=2.4; no.inputs['Detail'].default_value=3; no.inputs['Distortion'].default_value=.15; l.new(tc.outputs['UV'],mp.inputs[0]); l.new(mp.outputs[0],no.inputs['Vector'])
    m.cycles.emission_sampling='NONE'
    for f,v in((1,0),(700,-6.2)): mp.inputs['Location'].default_value=(0,v,0); mp.inputs['Location'].keyframe_insert('default_value',frame=f)
    gr=N.new('ShaderNodeTexGradient'); gr.gradient_type='SPHERICAL'; mg=N.new('ShaderNodeMapping'); mg.inputs['Location'].default_value=(-1,-.8,0); mg.inputs['Scale'].default_value=(2,1.7,1); l.new(tc.outputs['UV'],mg.inputs[0]); l.new(mg.outputs[0],gr.inputs[0]); rp=N.new('ShaderNodeMapRange'); rp.inputs[1].default_value=.42; rp.inputs[2].default_value=.75; rp.inputs[4].default_value=.55; l.new(no.outputs[0],rp.inputs[0]); mu=N.new('ShaderNodeMath'); mu.operation='MULTIPLY'; l.new(rp.outputs[0],mu.inputs[0]); l.new(gr.outputs[0],mu.inputs[1]); l.new(mu.outputs[0],mix.inputs[0]); l.new(tr.outputs[0],mix.inputs[1]); l.new(em.outputs[0],mix.inputs[2]); l.new(mix.outputs[0],out.inputs[0])
    for x in(.55,1.2): bpy.ops.mesh.primitive_plane_add(size=1,location=(x,1.95,1.95),rotation=(math.pi/2,0,0)); bpy.context.object.scale=(.8,1.3,1); bpy.context.object.name='SteamCard'; bpy.context.object.data.materials.append(m)
