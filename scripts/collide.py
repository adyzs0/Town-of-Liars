"""Looks through a finished scene for characters going into each other or into furniture-like props. python3 collide.py SID [step]"""
import sys,os,json,math; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy,numpy as np; from mathutils import Vector; from mathutils.bvhtree import BVHTree
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sid=sys.argv[1]; st=int(sys.argv[2]) if len(sys.argv)>2 else 12
I=json.load(open(f'{ROOT}/scenes/scene_{sid}.json')); bpy.ops.wm.open_mainfile(filepath=f'{ROOT}/scenes/scene_{sid}.blend'); s=bpy.context.scene; C=[c for c in I['cast'] if c!='Props']; PT=('Top','Arms','Head','Legs')
keep={f'{n}_{p}' for n in C for p in PT}|{n+'_Rig' for n in C}|{n+x for n in C for x in('_HeadCtl','_NeckBase')}
for o in s.objects: o.hide_viewport=o.name not in keep
F={}; bad={}
for sh in I['shots']:
    ns=[n for n in C if sh['seen'] is None or n in sh['seen']]
    if len(ns)<2: continue
    for f in range(int(sh['a']),int(sh['b']),st):
        s.frame_set(f); dg=bpy.context.evaluated_depsgraph_get(); G={}
        for n in ns:
            for q in PT:
                o=bpy.data.objects[f'{n}_{q}'].evaluated_get(dg); m=o.data; v=np.empty(len(m.vertices)*3,np.float32); m.vertices.foreach_get('co',v); M=np.array(o.matrix_world); G[n,q]=(v.reshape(-1,3)@M[:3,:3].T+M[:3,3],m)
        tr={}
        for i,a in enumerate(ns):
            for b in ns[i+1:]:
                for p in PT:
                    for q in PT:
                        v,w=G[a,p][0],G[b,q][0]; lo,hi=np.maximum(v.min(0),w.min(0)),np.minimum(v.max(0),w.max(0))
                        if (lo>=hi).any(): continue
                        z=v[((v>=lo)&(v<=hi)).all(1)][::3]
                        if not len(z): continue
                        if (b,q) not in tr:
                            if (b,q) not in F: F[b,q]=[tuple(x.vertices) for x in G[b,q][1].polygons]
                            tr[b,q]=BVHTree.FromPolygons(w.tolist(),F[b,q])
                        d=0
                        for x in z:
                            c,nr,_,e=tr[b,q].find_nearest(Vector(x),.2)
                            if c is not None and (Vector(x)-c).dot(nr)<0: d=max(d,e)
                        if d>.008: k=(sh['name'],a,b); bad[k]=max(bad.get(k,(0,)),(round(d*100,1),f,p+'-'+q))
for k,v in bad.items(): print('HIT',*k,'%.1f cm at frame %d (%s)'%v)
print('CHECKED',sid,len(bad),'problems')
