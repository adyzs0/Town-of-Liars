"""Render planner. Looks at the animation (no rendering) and decides, shot by shot:
 - which drawings are really new and which are visually identical to the previous one (held),
 - the smallest rectangle that contains the actors,
 - which objects never enter the picture and can be skipped.  Writes renders/plan.json"""
import sys,os,json; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); sys.argv=['plan','none']
import bpy,numpy as np; from film import *; from render_config import *
_pk={}
def pick(n,cnt,k):
    if (n,cnt) not in _pk: _pk[n,cnt]=np.random.default_rng(1).choice(cnt,min(k,cnt),replace=False)
    return _pk[n,cnt]
def main():
    bpy.ops.wm.open_mainfile(filepath=BLEND); s=bpy.context.scene; rset(s); W,H=RES; plan={}
    for shot,a,b in SHOTS:
        cam=bpy.data.objects[shot]; wide=shot=='S1_wide'; names=['Youness','Mia']+([n for n in CASTN[2:]] if SEEN[shot] is None else SEEN[shot]); objs=[]
        for n in names:
            for o in bpy.data.collections[n].all_objects:
                if o and o.type in('MESH','CURVES') and not o.name.startswith('Chopstick'): objs.append((n,o))
        last=None; out={}; seen={o.name:False for _,o in objs}; hold=0; boxes=[]; frames=times(a,b)
        for f in frames:
            s.frame_set(f//10,subframe=(f%10)/10); dg=bpy.context.evaluated_depsgraph_get(); pm=np.array(cam.calc_matrix_camera(dg,x=W,y=H))@np.array(cam.evaluated_get(dg).matrix_world.inverted()); P={}
            for n,o in objs:
                e=o.evaluated_get(dg); d=e.data; at=d.vertices if o.type=='MESH' else None; cnt=len(at) if at else len(d.points); v=np.empty(cnt*3,np.float32)
                (at.foreach_get('co',v) if at else d.attributes['position'].data.foreach_get('vector',v)); v=v.reshape(-1,3); v=v[pick(o.name,cnt,4000 if o.type=='CURVES' else 500)]     # random points: a fixed step can hit only the hair roots
                h=np.c_[v,np.ones(len(v))]@(pm@np.array(e.matrix_world)).T; wv=h[:,3:4]; ok=wv[:,0]>.05; p=np.where(ok[:,None],h[:,:2]/np.maximum(wv,.05),9)
                P[o.name]=(n,(p*[.5,.5]+.5).astype(np.float32))
            mv=0; D=[]
            allp=[]
            for k,(n,p) in P.items():
                vis=(np.abs(p-.5)<.5+.06).all(1)
                if vis.any(): seen[k]=True; allp.append(p[vis])
                if last is not None and vis.any(): dd=np.percentile(np.hypot(*((p-last[k][1])[vis]*[W,H]).T),95); mv=max(mv,dd/HOLD_PX if n in('Youness','Mia') else 0); D.append((dd,k))
            if D and os.environ.get('MOTION'): h_=max([x for x in D if x[1].startswith(('Youness','Mia'))]); print('MOV',shot,f,'%.2f'%h_[0],h_[1],'bg %.2f'%max([x[0] for x in D if not x[1].startswith(('Youness','Mia'))] or [0]))
            if last is None or mv>=1 or hold+1>=MAX_HOLD:
                q=np.concatenate(allp); lo=np.clip(q.min(0)-CROP_MARGIN,0,1); hi=np.clip(q.max(0)+CROP_MARGIN,0,1); out[f]=dict(draw=f,box=[float(lo[0]),float(hi[0]),float(lo[1]),float(hi[1])]); last=P; cur=f; hold=0
            else: out[f]=dict(draw=cur); hold+=1
        # steam rectangles for the compositor
        st=[]
        for o in bpy.data.collections['Town'].all_objects:
            if o.name.startswith('SteamCard'):
                c=np.array([list(o.matrix_world@v.co)+[1] for v in o.data.vertices])@pm.T; c=c[:,:2]/c[:,3:4]*.5+.5; st.append([float(x) for x in(*c.min(0),*c.max(0))])
        new=sum(v['draw']==k for k,v in out.items()); ar=np.mean([(v['box'][1]-v['box'][0])*(v['box'][3]-v['box'][2]) for v in out.values() if 'box' in v])
        plan[shot]=dict(frames=out,cull=[k for k,v in seen.items() if not v],steam=st); print('PLAN',shot,'steps',len(frames),'new drawings',new,'mean picture area %.0f%%'%(ar*100),'culled',len(plan[shot]['cull']),flush=True)
    try: old=load_plan()
    except Exception: old={}
    for k in old:
        done=[f for f,i in old[k]['frames'].items() if i['draw']==int(f) and os.path.exists(f'{ROOT}/renders/actors/{int(f):05d}.png')]
        if done and set(old[k]['frames'])==set(map(str,plan[k]['frames'])): plan[k]=old[k]; print('PLAN keep',k,len(done),'drawings already on disk')
    os.makedirs(ROOT+'/renders',exist_ok=True); json.dump(plan,open(ROOT+'/renders/plan.json','w'))
main()
