"""Finds a hug pose on the real meshes: bodies touch, nothing goes inside anything else. Result -> hug.json"""
import sys,os,json,math,time; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy,numpy as np; from mathutils import Vector; from mathutils.bvhtree import BVHTree
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
bpy.ops.wm.open_mainfile(filepath=ROOT+'/scenes/scene_9.blend'); s=bpy.context.scene; rg=np.random.default_rng(3)
NM=('Johnny','Jenny'); PT=('Top','Arms','Head'); K={f'{n}_{p}' for n in NM for p in PT}|{n+'_Rig' for n in NM}|{n+x for n in NM for x in('_HeadCtl','_NeckBase')}
for o in s.objects: o.hide_viewport=o.name not in K
for n in NM:
    r=bpy.data.objects[n+'_Rig']; s.frame_set(int(1)); r.animation_data.action=None
    for o in bpy.data.collections[n].all_objects:
        if o and o.type=='MESH' and o.data.shape_keys and o.data.shape_keys.animation_data: o.data.shape_keys.animation_data.action=None
# x: J=(posx,posy,rz) etc.  Jenny on the left facing +x, Johnny on the right facing -x
P=dict(Johnny=dict(loc=[3.79,-.45],rz=-90.,spine=[4.,0,0.],head=[2.,0,0.],L=[62,0,-34,62,0,38,0],R=[62,0,34,62,0,-38,0]),
       Jenny =dict(loc=[3.42,-.66],rz= 90.,spine=[4.,0,0.],head=[2.,0,0.],L=[80,0,-30,60,0,40,0],R=[80,0,30,60,0,-40,0]))
def setp():
    for n in NM:
        p=P[n]; r=bpy.data.objects[n+'_Rig']; r.location=(*p['loc'],0); r.rotation_euler=(0,0,math.radians(p['rz'])); b=r.pose.bones; e=lambda k,v:setattr(b[k],'rotation_euler',[math.radians(a) for a in v]); e('spine',p['spine']); e('chest',(0,0,0)); h=p['head']; e('head',(h[0]*.66,h[1]*.62,h[2]*.70)); e('neck',(h[0]*.34,h[1]*.38,h[2]*.30))
        for sd in 'LR': a=p[sd]; e('uparm.'+sd,a[:3]); e('forearm.'+sd,a[3:6]); e('hand.'+sd,(a[6],0,0))
    bpy.context.view_layer.update()
def geo():
    dg=bpy.context.evaluated_depsgraph_get(); G={}
    for n in NM:
        for q in PT:
            o=bpy.data.objects[f'{n}_{q}'].evaluated_get(dg); m=o.data; v=np.empty(len(m.vertices)*3,np.float32); m.vertices.foreach_get('co',v); M=np.array(o.matrix_world); v=v.reshape(-1,3)@M[:3,:3].T+M[:3,3]; G[n,q]=(v,o,M)
    return G
_f={}
def tree(G,k):
    v,o,_=G[k]
    if k not in _f: _f[k]=[tuple(p.vertices) for p in o.data.polygons]
    return BVHTree.FromPolygons(v.tolist(),_f[k])
def depth(v,t,step):
    """(max depth, mean depth) of points inside a closed surface"""
    w=0;S=0
    for p in v[::step]:
        q,nr,i,d=t.find_nearest(Vector(p),.14)
        if q is not None and (Vector(p)-q).dot(nr)<0: w=max(w,d); S+=d
    return w,S/max(1,len(v[::step]))*100
def torso():
    setp(); G=geo(); c=0; info={}; T={b:tree(G,('Johnny',b)) for b in('Top','Head')}
    for a in('Top','Head'):
        for b in('Top','Head'):
            v=G['Jenny',a][0]
            if a=='Top': v=v[np.abs((v-np.array([*P['Jenny']['loc'],0]))[:,1])<.17]
            w,m=depth(v,T[b],5); lim=.018 if (a,b)==('Top','Top') else .001; info[a+b]=round(w*100,1); c+=max(0,w-lim)*160+m*(1 if a+b=='TopTop' else 6)
    gap=J['loc'][0]-E['loc'][0]; lat=J['loc'][1]-E['loc'][1]; hj,he=[G[n,'Head'][0].mean(0) for n in('Johnny','Jenny')]
    # heads end up beside each other, cheek to cheek, not face to face
    c+=gap*16+max(0,(hj[0]-he[0])-.06)*30+sum(abs(P[n][k][i])*w for n in P for k,i,w in(('spine',2,.03),('spine',0,.02),('head',2,.02),('head',0,.03),('head',1,.02)))+max(0,.16-lat)*10
    return c,info,round(gap,3),round(lat,3),(hj-he).round(3).tolist()
def descend(fn,refs,n,sc):
    best=fn()[0]
    for it in range(n):
        o,i,z=refs[it%len(refs)]; old=o[i]; o[i]=old+rg.normal()*z*sc(it/n); c=fn()[0]
        if c<best: best=c
        else: o[i]=old
    return best
t=time.time(); J,E=P['Johnny'],P['Jenny']; Q=json.load(open(ROOT+'/scenes/hug.json')); rg=np.random.default_rng(12)
for n in NM: P[n].update(Q[n])
P['Jenny']['L']=[98,0,-6,46,0,42,18]; P['Jenny']['R']=[86,-12,10,23,0,30,10]; P['Johnny']['L']=[50,0,-44,62,0,46,12]; print('TORSO',torso(),flush=True)
def armcost(n,sd):
    o='Jenny' if n=='Johnny' else 'Johnny'; g=1 if sd=='L' else -1; setp(); G0=geo(); To={q:tree(G0,(o,q)) for q in PT}; Me=tree(G0,(n,'Top')); r=bpy.data.objects[n+'_Rig']; Mo=np.array(bpy.data.objects[o+'_Rig'].matrix_world)
    for x in K:
        if x.endswith(PT) and not x.startswith(n+'_Arms') and not x.startswith(n+'_Top'): bpy.data.objects[x].hide_viewport=True
    z={('Jenny','L'):1.31,('Jenny','R'):1.22,('Johnny','L'):1.07,('Johnny','R'):1.08}[n,sd]
    c0=Vector(Mo[:3,3]+Mo[:3,1]*.40-Mo[:3,0]*((.11 if (n,sd)==('Johnny','L') else .03)*g)+np.array([0,0,z])); hit=To['Top'].ray_cast(c0,Vector(-Mo[:3,1]))[0]; tgt=np.array(hit)+Mo[:3,1]*.022
    def f():
        p=P[n][sd]; b=r.pose.bones; e=lambda k,v:setattr(b[k],'rotation_euler',[math.radians(q) for q in v]); e('uparm.'+sd,p[:3]); e('forearm.'+sd,p[3:6]); e('hand.'+sd,(p[6],0,0)); bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get(); W=np.array(r.matrix_world); A={}
        for q in('Arms','Top'): ob=bpy.data.objects[f'{n}_{q}'].evaluated_get(dg); m=ob.data; v=np.empty(len(m.vertices)*3,np.float32); m.vertices.foreach_get('co',v); A[q]=v.reshape(-1,3)@W[:3,:3].T+W[:3,3]
        a=A['Arms'][((A['Arms']-W[:3,3])@W[:3,0])*g>-.30]; el=np.array(r.matrix_world@b['forearm.'+sd].head); ha=np.array(r.matrix_world@b['hand.'+sd].head.lerp(b['hand.'+sd].tail,.7)); sl=A['Top'][np.linalg.norm(A['Top']-el,axis=1)<.21]; near=a[np.linalg.norm(a-ha,axis=1)<.13]; hb=b['hand.'+sd]; fl=sum(abs((To['Top'].find_nearest(r.matrix_world@q)[3] or .2)-w) for q,w in((hb.tail,.016),(hb.head,.030)))
        D=[depth(near,To['Top'],2),depth(np.r_[sl,near][::1],To['Head'],4),depth(np.r_[sl,near],To['Arms'],3),depth(sl,To['Top'],3)]; rch=np.linalg.norm(ha-tgt); lim=(.004,.0,.004,.012)
        tw=abs(p[1])*.010+abs(p[4])*.010+max(0,abs(p[6])-25)*.05+max(0,-p[3])*.2+max(0,p[3]-120)*.1+max(0,p[0]-125)*.1+max(0,(20 if (n,sd)==('Johnny','L') else 60 if n=='Jenny' else 0)-p[0])*.3+max(0,abs(p[2])-75)*.1+max(0,abs(p[5])-80)*.1
        return rch*9+fl*22+sum(max(0,w-l)*150+m*2 for (w,m),l in zip(D,lim))+tw,[round(w*100,1) for w,_ in D]+[round(float(rch)*100,1)]
    return f
def unhide(): [setattr(bpy.data.objects[x],'hide_viewport',False) for x in K]
for rnd in range(1):
    for n,sd in(('Johnny','L'),('Jenny','L'),('Jenny','R')):
        unhide(); a=P[n][sd]; f=armcost(n,sd); descend(f,[(a,i,z) for i,z in enumerate((16,8,16,18,8,20,12))],750 if n!='Jenny' or sd=='L' else 250 if rnd==0 else 300,lambda q:(1.4 if rnd==0 else .5)*(1-.8*q)); print('ARM',n,sd,f(),[round(x) for x in a],round(time.time()-t),flush=True)
unhide(); print('TORSO',torso()); json.dump(P,open(ROOT+'/scenes/hug.json','w'),indent=1)
