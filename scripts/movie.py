"""Scene engine. python3 movie.py build|look|plan|plates|render|video SCENE [args]   (SCENE = 1..9)
Every scene lives in scenes.py; this file turns it into a .blend, a render plan, pictures and a finished clip."""
import sys,os,json,math,time; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import render_config as RC
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); FPS=24
P=lambda sid:dict(blend=f'{ROOT}/scenes/scene_{sid}.blend',info=f'{ROOT}/scenes/scene_{sid}.json',dir=f'{ROOT}/renders/scene_{sid}')
# ---------------- light for each time of day
LIGHT=dict(
 night  =dict(sky=((.040,.050,.105),(.006,.010,.034),1.),sun=None,win=.85,lan=1.7,bulb=14,sign=3.5,exp=.35,keep=1.),
 evening=dict(sky=((.62,.26,.13),(.075,.085,.24),.9),sun=((-62,0,-58),1.5,(1.,.50,.24),3.),win=.85,lan=1.7,bulb=12,sign=3.2,exp=.42,keep=.85),
 day    =dict(sky=((.52,.66,.86),(.20,.36,.70),1.5),sun=((-50,0,-30),4.2,(1.,.90,.76),1.5),win=.0,lan=.12,bulb=0,sign=.25,exp=.55,keep=.0),
 morning=dict(sky=((.78,.52,.38),(.30,.42,.68),1.35),sun=((-62,0,-42),3.6,(1.,.76,.52),2.),win=.10,lan=.12,bulb=0,sign=.3,exp=.50,keep=.0))
def relight(s,mode):
    import bpy
    L=LIGHT[mode]; s.view_settings.exposure=L['exp']; w=s.world.node_tree.nodes; r=next(n for n in w if n.type=='VALTORGB'); r.color_ramp.elements[0].color=(*L['sky'][0],1); r.color_ramp.elements[1].color=(*L['sky'][1],1); w['Background'].inputs[1].default_value=L['sky'][2]
    for m,v in(('WindowGlow',L['win']),('LanternGlow',L['lan']),('PaperGlow',L['lan']),('Bulb',L['bulb']),('SignGlow',L['sign']),('MoonMat',1.6 if mode=='night' else 0)):
        if m in bpy.data.materials: b=bpy.data.materials[m].node_tree.nodes['Principled BSDF']; b.inputs['Emission Strength'].default_value=v
        if m=='WindowGlow' and m in bpy.data.materials and mode in('day','morning'): b.inputs['Base Color'].default_value=(.03,.045,.06,1); b.inputs['Roughness'].default_value=.12
    if mode in('day','morning') and 'Cobble' in bpy.data.materials:     # dry stones in daylight
        for n in bpy.data.materials['Cobble'].node_tree.nodes:
            if n.type=='MAP_RANGE': n.inputs[3].default_value=.55; n.inputs[4].default_value=.85
    for o in bpy.data.collections['Town'].all_objects:
        if o.type=='LIGHT' and o.name.split('.')[0] in('Moonlight','MoonRim','StreetKey','LampPt','LanPt','StreetPt'): o.data.energy*=L['keep']; o.hide_render=L['keep']==0
        if o.name=='Moon': o.hide_render=mode!='night'
    if L['sun']:
        a,e,c,ang=L['sun']; l=bpy.data.lights.new('Sun','SUN'); l.energy=e; l.color=c; l.angle=math.radians(ang); o=bpy.data.objects.new('Sun',l); bpy.data.collections['Town'].objects.link(o); o.rotation_euler=[math.radians(x) for x in a]; o.rotation_euler.x*=-1
def empty_set():
    """an empty stage with a sky, for interiors"""
    import bpy; from town import emit
    c=bpy.data.collections.new('Town'); bpy.context.scene.collection.children.link(c); w=bpy.data.worlds.new('Sky'); bpy.context.scene.world=w; w.use_nodes=True; N=w.node_tree.nodes; l=w.node_tree.links; tc=N.new('ShaderNodeTexCoord'); x=N.new('ShaderNodeSeparateXYZ'); r=N.new('ShaderNodeValToRGB'); r.color_ramp.elements[1].position=.45; l.new(tc.outputs['Generated'],x.inputs[0]); l.new(x.outputs[2],r.inputs[0]); l.new(r.outputs[0],N['Background'].inputs[0]); emit('WindowGlow',(1.,.42,.11),.85)
def far_side():
    """the other side of the street, seen in reverse shots"""
    import bpy,town as T; from mathutils import Matrix
    M=bpy.data.materials; col=bpy.data.collections['Town']; bpy.context.view_layer.active_layer_collection=bpy.context.view_layer.layer_collection.children['Town']; old=set(o.name for o in col.all_objects if o); W=[M[f'Plaster{i}'] for i in range(4)]
    for i,(x,h) in enumerate(((-9.4,4.2),(-5.6,4.8),(-1.9,4.0),(1.8,4.6),(5.5,4.1),(9.3,4.9))): T.house(30+i,x,14.2+(i%2)*.5,3.4,3.,h,W[(i*3+1)%4],M['Tile' if i%2 else 'Tile2'],M['WoodDark'],M['WindowGlow'],M['GlassDark'],M[f'Door{i%3}'])
    n0=set(o.name for o in col.all_objects if o); ends=[]
    for sd in(1,-1):
        for i,yy in enumerate((-10.5,-6.6,-2.9,.9)):
            b4=set(o.name for o in col.all_objects if o); T.house(40+i+(4 if sd>0 else 0),0,1.5,3.4,3.,3.9+.35*((i*2+sd)%3),W[(i+sd)%4],M['Tile' if i%2 else 'Tile2'],M['WoodDark'],M['WindowGlow'],M['GlassDark'],M[f'Door{(i+1)%3}']); ends.append((sd,yy,[o for o in col.all_objects if o and o.name not in b4]))
    bpy.context.view_layer.update()
    for sd,yy,obs in ends:
        E=Matrix.Translation((sd*16.5,yy,0))@Matrix.Rotation(-sd*math.pi/2,4,'Z')
        for o in obs: o.matrix_world=E@o.matrix_world
    old|=set(o.name for _,_,obs in ends for o in obs)
    bpy.context.view_layer.update(); R=Matrix.Rotation(math.pi,4,'Z')
    for o in col.all_objects:
        if o and o.name not in old: o.matrix_world=R@o.matrix_world
# ---------------- stage used by scenes.py
class Stage:
    def __init__(s,sid,light='night',seed=1,town=True):
        import bpy; from film import rset; from town import build_town
        s.sid=sid; bpy.ops.wm.read_factory_settings(use_empty=True); 
        cache=ROOT+'/scenes/town_cache.blend'; os.makedirs(ROOT+'/scenes',exist_ok=True)
        if town:
            if not os.path.exists(cache) or os.path.getmtime(cache)<os.path.getmtime(ROOT+'/scripts/town.py'): build_town(); far_side(); bpy.ops.wm.save_as_mainfile(filepath=cache,compress=True)
            bpy.ops.wm.open_mainfile(filepath=cache)
        else: empty_set()
        s.sc=bpy.context.scene; rset(s.sc); relight(s.sc,light); pc=bpy.data.collections.new('Props'); s.sc.collection.children.link(pc); s.holds=[]; s.light=light; s.t=1.; s.shots=[]; s.A={}; s.cues=[]; s.lines=[]; s.seed=seed; s.end=6000; s.root()
    def root(s): import bpy; bpy.context.view_layer.active_layer_collection=bpy.context.view_layer.layer_collection
    def cast(s,*names,lod=1.,noses=None):
        """heroes by name; townsfolk by npc recipe name"""
        import char,npc; from acting import Actor
        for n in names:
            if n in char.CAST: char.LOD=lod; C=char.build(n,char.CAST[n](),{'Youness':1,'Mia':2}.get(n,3+list(char.CAST).index(n))); char.LOD=1.
            else: C=npc.make(n,20+list(npc.TOWN).index(n),1. if n in('Vendor','ChatA','ChatB','Keeper') else max(lod,1.5),1+.05*math.sin(7*list(npc.TOWN).index(n)))
            s.A[n]=Actor(C,s.seed*31+len(s.A)); s.root()
            if noses and n in noses: s.nose(n,noses[n])
        return [s.A[n] for n in names]
    def nose(s,n,cm):
        C=s.A[n].C; C.nose=cm/100; sc=C.rig.scale.x; C.rig['nose_length_m']=cm/100/sc
        for fc in __import__('npc').curves(C.rig):
            if 'nose_length_m' in fc.data_path:
                for k in fc.keyframe_points: k.co.y=cm/100/sc
        kb=C.head.data.shape_keys.key_blocks; kb['nose_thick'].value=min(1.,max(0,(cm-20)/200))*.75
    def shot(s,name,loc,tgt,lens=50,f=2.8,focus=None,seen=None,full=False,push=(1.,1.05,.5,.45),scale=None,card=None):
        """camera is locked in 3D; push=(zoom start, zoom end, x, y[, x end, y end]) is done in the edit"""
        import bpy; from mathutils import Vector
        if s.shots: s.shots[-1]['b']=s.t
        n=f's{s.sid}_{len(s.shots)+1:02d}_{name}'; cd=bpy.data.cameras.new(n); o=bpy.data.objects.new(n,cd); s.sc.collection.objects.link(o); cd.lens=lens; o.location=loc; o.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); cd.dof.use_dof=True; cd.dof.aperture_fstop=f; cd.dof.focus_distance=(Vector(focus or tgt)-Vector(loc)).length
        mk=s.sc.timeline_markers.new(n,frame=int(round(s.t))); mk.camera=o; s.shots.append(dict(name=n,a=s.t,b=None,seen=seen,full=full,push=push,card=card,scale=scale or (112 if full else 100))); return s.t
    def prop(s,*obs):
        """movable things are drawn together with the actors, not baked into the background"""
        import bpy
        for o in obs:
            for c in list(o.users_collection): c.objects.unlink(o)
            bpy.data.collections['Props'].objects.link(o)
        return obs[0] if len(obs)==1 else obs
    def hold(s,prop,n,side,f0,f1,off=(0,0,0),rot=None): s.holds.append((prop,n,side,int(f0),int(f1),off,rot))
    def bake_holds(s):
        """props follow the hands: positions are read from the finished animation"""
        import bpy; from mathutils import Vector
        for o in s.sc.objects: o.hide_viewport=o.type in('MESH','CURVES')
        for prop,n,side,f0,f1,off,rot in s.holds:
            rg=s.A[n].C.rig
            for f in list(range(f0,f1,2))+[f1]:
                s.sc.frame_set(f); g=lambda b:rg.matrix_world@rg.pose.bones[b].tail.lerp(rg.pose.bones[b].head,.45); p=g('head') if side=='H' else g('hand.L').lerp(g('hand.R'),.5) if side=='B' else g('hand.'+side); a=rg.rotation_euler.z; o=Vector(off); prop.location=p+Vector((o.x*math.cos(a)-o.y*math.sin(a),o.x*math.sin(a)+o.y*math.cos(a),o.z)); prop.keyframe_insert('location',frame=f)
                if rot: prop.rotation_euler=[math.radians(x) for x in rot]; prop.keyframe_insert('rotation_euler',frame=f)
        for o in s.sc.objects: o.hide_viewport=False
    def audible(s,n,f):
        sh=next((x for x in s.shots if x['a']<=f<x['b']),None); return bool(sh) and (sh['seen'] is None or n in sh['seen'])
    def wait(s,sec): s.t=round(s.t+sec*FPS); return s.t
    def say(s,lid,to=None,gap=.4,lie=False,**k):
        """speak now; the clock moves to the end of the line"""
        from acting import LINES
        who=LINES[lid]['who']; a=s.A[WHO.get(who,who)]; f=s.t; end=a.say(f,lid,to=to,**k); s.lines.append((lid,who,round(f/FPS-1/FPS,3)))
        if lie: s.lie(a.n,end+2); end+=16
        s.t=round(end+gap*FPS); return f,end
    def lie(s,n,f): s.A[n].lie(f); s.fx('nose',f)
    def fx(s,name,f=None,gain=1.,pan=0.): s.cues.append((name,round(((s.t if f is None else f)-1)/FPS,3),gain,pan))
    def all_start(s,f=1): [a.start(f,s.end) for a in s.A.values()]
    def save(s):
        import bpy
        s.shots[-1]['b']=s.t; s.bake_holds(); s.sc.frame_start=1; s.sc.frame_end=int(s.t); s.sc.camera=bpy.data.objects[s.shots[0]['name']]
        for a in s.A.values():     # drop animation past the end of the scene
            for ob in [a.C.rig]:
                pass
        p=P(s.sid); os.makedirs(ROOT+'/scenes',exist_ok=True); json.dump(dict(sid=s.sid,light=s.light,shots=s.shots,cast=list(s.A)+['Props'],lines=s.lines,steps=[(round((f-1)/FPS,3),.24 if n in('Youness','Mia','Johnny','Boss') else .10) for n,a in s.A.items() for f in a.steps if f<s.t and s.audible(n,f)],cues=s.cues,end=s.t,ledger={n:a.C.log for n,a in s.A.items()}),open(p['info'],'w'),indent=1); bpy.ops.wm.save_as_mainfile(filepath=p['blend'],compress=True); print('BUILT scene',s.sid,'%.1f s'%((s.t-1)/FPS),len(s.shots),'shots')
WHO=dict(HatMan='ChatA',Neighbour='ChatB')
# ---------------- rendering
def load(sid):
    import bpy; from film import rset
    p=P(sid); I=json.load(open(p['info'])); bpy.ops.wm.open_mainfile(filepath=p['blend']); s=bpy.context.scene; bpy.context.view_layer.update(); e=s.view_settings.exposure; rset(s); s.view_settings.exposure=e; return s,I,p
def mode(s,I,sh,plate,cull=()):
    import bpy
    r=s.render; full=sh['full']; r.resolution_percentage=(sh['scale'] if sh['scale']>115 else 100) if full else (104 if plate else 100); r.use_border=False; r.use_crop_to_border=False; night=I['light'] in('night','evening')
    for o in [o for o in bpy.data.collections['Town'].all_objects if o]:
        if 'hr' not in o: o['hr']=int(o.hide_render)
        st=o.name.startswith('Steam'); o.is_holdout=not(plate or full); o.visible_camera=o.type!='LIGHT'; o.hide_render=bool(o['hr']) or st or (not plate and not full and o.name.split('.')[0] in RC.FAR_LIGHTS)
    for n in I['cast']:
        on=sh['seen'] is None or n in sh['seen'] or n=='Props'
        for o in [o for o in bpy.data.collections[n].all_objects if o]: o.hide_render=(not on) or o.name in cull; o.visible_camera=not plate; 
    if plate and full:     # wide shots redraw the street with its shadows, so the plate must be empty
        for n in I['cast']:
            for o in [o for o in bpy.data.collections[n].all_objects if o]: o.hide_render=True
    for o in s.objects:      # something that slides during this shot must not leave its shadow in the still background
        if plate and o.get('slides') and o['slides'] in sh['name']: o.hide_render=True
    fill(s,I,sh)
    r.film_transparent=not plate; r.image_settings.file_format='PNG'; r.image_settings.color_mode='RGB' if plate else 'RGBA'; r.image_settings.compression=30; s.cycles.samples=RC.SAMPLES_PLATE if plate else (6 if full else RC.SAMPLES_ACTORS); s.cycles.adaptive_threshold=.02 if plate else RC.NOISE_ACTORS
FILL=dict(day=(34,(1.,.95,.88)),morning=(30,(1.,.90,.78)),evening=(17,(1.,.84,.70)),night=(13,(1.,.84,.68)))
def fill(s,I,sh):
    """soft fill beside the camera in close shots, as on a real film set"""
    import bpy; from mathutils import Vector
    o=bpy.data.objects.get('CamFill')
    if not o: l=bpy.data.lights.new('CamFill','AREA'); l.size=1.1; o=bpy.data.objects.new('CamFill',l); s.collection.objects.link(o); o.visible_camera=False
    c=bpy.data.objects[sh['name']]; d=c.matrix_world.to_quaternion()@Vector((0,0,-1)); D=c.data.dof.focus_distance; e,col=FILL[I['light']]; o.data.energy=e*min(3,(D/1.4)**2); o.data.color=col; o.location=c.location+Vector((0,0,.55))+c.matrix_world.to_quaternion()@Vector((-.5,0,.1)); t=c.location+d*D; o.rotation_euler=(t-o.location).to_track_quat('-Z','Y').to_euler(); o.hide_render=sh['full'] and I['light'] in('night','evening')
def times(a,b): return [f for f in RC.times(a,b-1)]
def extent(allp,w,pm):
    """which part of the picture an object really covers; where it runs off one side, the area reaches that side (long noses!)"""
    h=np.c_[w,np.ones(len(w))]@pm.T; ok=h[:,3]>.05; q=h[ok,:2]/h[ok,3:4]*.5+.5
    if ((q>=0)&(q<=1)).all(1).any(): allp.append(np.clip(q[(np.abs(q-.5)<.65).all(1)],0,1))
def plan(sid,repair=False,check=False):
    import bpy
    s,I,p=load(sid); W,H=RC.RES; out={}; rg=np.random.default_rng(1); pk={}; sun=bpy.data.objects.get('Sun'); sd=np.array(sun.matrix_world.to_3x3()@__import__('mathutils').Vector((0,0,-1))) if sun else None; tot=0
    for sh in I['shots']:
        cam=bpy.data.objects[sh['name']]; names=I['cast'] if sh['seen'] is None else sh['seen']+['Props']; objs=[(n,o) for n in names for o in bpy.data.collections[n].all_objects if o and o.type in('MESH','CURVES')]; F={}; seen=set(); last=None; hold=0; U=[1,0,1,0]
        for f in times(sh['a'],sh['b']):
            s.frame_set(f//10,subframe=(f%10)/10); dg=bpy.context.evaluated_depsgraph_get(); pm=np.array(cam.calc_matrix_camera(dg,x=W,y=H))@np.array(cam.evaluated_get(dg).matrix_world.inverted()); Q={}; allp=[]; mv=0
            for n,o in objs:
                e=o.evaluated_get(dg); d=e.data; me=o.type=='MESH'; c=len(d.vertices) if me else len(d.points); v=np.empty(c*3,np.float32); (d.vertices.foreach_get('co',v) if me else d.attributes['position'].data.foreach_get('vector',v))
                if (o.name,c) not in pk: pk[o.name,c]=rg.choice(c,min(c,260 if me else 1500),replace=False)
                va=v.reshape(-1,3); v=va[pk[o.name,c]]; M=np.array(e.matrix_world); wv=v@M[:3,:3].T+M[:3,3]; sets=[wv]; wa=va[::max(1,c//20000)]@M[:3,:3].T+M[:3,3]; extent(allp,wa,pm)
                if sh['full'] and sd is not None and me: extent(allp,wa-sd*(wa[:,2:3]/min(sd[2],-.15)),pm)
                if sh['full'] and sd is not None and me: sets.append(wv-sd*(wv[:,2:3]/min(sd[2],-.15)))
                for q_,ww in enumerate(sets):
                    h=np.c_[ww,np.ones(len(ww))]@pm.T; ok=h[:,3]>.05; q=np.where(ok[:,None],h[:,:2]/np.maximum(h[:,3:4],.05),9)*.5+.5; vis=(np.abs(q-.5)<.56).all(1)
                    if vis.any(): allp.append(q[vis]); seen.add(o.name)
                    if q_==0:
                        Q[o.name]=q
                        if last is not None and vis.any() and o.name in last: mv=max(mv,np.percentile(np.hypot(*((q-last[o.name])[vis]*[W,H]).T),95))
            if not allp: allp=[np.array([[.4,.4],[.6,.6]])]
            if last is None or mv>=RC.HOLD_PX or hold+1>=RC.MAX_HOLD:
                q=np.concatenate(allp); lo=np.clip(q.min(0)-RC.CROP_MARGIN,0,1); hi=np.clip(q.max(0)+RC.CROP_MARGIN,0,1); F[f]=dict(draw=f,box=[float(x) for x in(lo[0],hi[0],lo[1],hi[1])],geo=[float(x) for x in np.clip([q.min(0)[0],q.max(0)[0],q.min(0)[1],q.max(0)[1]],0,1)]); U=[min(U[0],lo[0]),max(U[1],hi[0]),min(U[2],lo[1]),max(U[3],hi[1])]; last=Q; cur=f; hold=0
            else: F[f]=dict(draw=cur); hold+=1
        if sh['full']:
            for v in F.values():
                if 'box' in v: v['box']=[float(x) for x in U]
        cull=[o.name for _,o in objs if o.name not in seen and o.name.endswith(('_Legs','_Shoes','_Arms','_Top') if not sh['full'] else ('~',))]; out[sh['name']]=dict(frames=F,cull=cull); nd=sum('box' in v for v in F.values()); tot+=nd; print('PLAN',sh['name'],'%.1fs'%((sh['b']-sh['a'])/FPS),nd,'drawings',flush=True)
    os.makedirs(p['dir'],exist_ok=True); P=p['dir']+'/plan.json'
    if repair:   # keep the finished pictures, throw away only those that were cut off
        old=json.load(open(P)); bad=0
        for n,x in out.items():
            a={str(f) for f,v in x['frames'].items() if 'box' in v}; ob=old[n]['frames']; b={f for f,v in ob.items() if 'box' in v}; assert a==b,(n,len(a),len(b)); c=0
            for f,v in x['frames'].items():
                if 'box' not in v: continue
                g,o=v['geo'],ob[str(f)]['box']
                if g[0]<o[0]-.002 or g[1]>o[1]+.002 or g[2]<o[2]-.002 or g[3]>o[3]+.002:
                    q=f"{p['dir']}/actors/{int(f):05d}.png"; c+=1
                    os.makedirs(p['dir']+'/cut',exist_ok=True)
                    if os.path.exists(q) and not check: os.replace(q,f"{p['dir']}/cut/{int(f):05d}.png")
            bad+=c; print('CUT',n,c,'of',len(a),flush=True)
        print('CUT total',bad)
    if check: return
    json.dump(out,open(P+'.t','w')); os.replace(P+'.t',P); print('PLAN total',tot)
def render(sid,what,only=()):
    import bpy
    s,I,p=load(sid); D=p['dir']; jobs=[]; pl=json.load(open(D+'/plan.json')) if what=='render' else None
    for sh in I['shots']:
        if only and not any(x in sh['name'] for x in only): continue
        if what=='plates': jobs.append((f'{D}/plates/{sh["name"]}.png',int((sh['a']+sh['b'])/2)*10,sh,True))
        elif what=='render': jobs+=[(f'{D}/actors/{int(f):05d}.png',int(f),sh,False) for f,i in pl[sh['name']]['frames'].items() if 'box' in i]
    todo=[j for j in jobs if not os.path.exists(j[0])]; print('TODO',len(todo),'of',len(jobs),flush=True); last=None; t0=time.time()
    for k,(q,f,sh,plate) in enumerate(todo):
        os.makedirs(os.path.dirname(q),exist_ok=True)
        if last!=sh['name']: mode(s,I,sh,plate,pl[sh['name']]['cull'] if pl else ()); last=sh['name']
        t=time.time(); s.frame_set(f//10,subframe=(f%10)/10); s.camera=bpy.data.objects[sh['name']]
        if not plate: r=s.render; b=pl[sh['name']]['frames'][str(f)]['box']; r.use_border=True; r.border_min_x,r.border_max_x,r.border_min_y,r.border_max_y=b
        s.render.filepath=q[:-4]+'.part.png'; bpy.ops.render.render(write_still=True); os.replace(q[:-4]+'.part.png',q); print('FRAME',sh['name'],f,round(time.time()-t,1),'| %d/%d, about %d min left'%(k+1,len(todo),(time.time()-t0)/(k+1)*(len(todo)-k-1)/60),flush=True)
def look(sid,specs):
    """quick low-quality layout pictures: SHOT_INDEX[:fraction]"""
    import bpy
    s,I,p=load(sid); r=s.render; os.makedirs('/tmp/look',exist_ok=True)
    for sp in specs:
        i,_,fr=sp.partition(':'); sh=I['shots'][int(i)-1]; mode(s,I,sh,True)
        for n in I['cast']:
            for o in [o for o in bpy.data.collections[n].all_objects if o]: o.hide_render=not(sh['seen'] is None or n in sh['seen'] or n=='Props'); o.visible_camera=True
        f=sh['a']+(sh['b']-sh['a'])*float(fr or .5); s.frame_set(int(f)); s.camera=bpy.data.objects[sh['name']]; r.resolution_percentage=50; s.cycles.samples=5; r.image_settings.color_mode='RGB'; r.filepath=f'/tmp/look/{sid}_{int(i):02d}_{int(float(fr or .5)*100):02d}.png'; t=time.time(); bpy.ops.render.render(write_still=True); print('LOOK',r.filepath,sh['name'],round(time.time()-t),flush=True)
if __name__=='__main__':
    c,sid=sys.argv[1:3]
    if c=='build': import scenes; scenes.build(sid)
    elif c in('plan','repair','check'): plan(sid,c!='plan',c=='check')
    elif c in('plates','render'): render(sid,c,sys.argv[3:])
    elif c=='look': look(sid,sys.argv[3:])
