"""Measures the real nose on the model before and after every lie and every dose. python3 noseqc.py"""
import sys,os,json; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy,numpy as np
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); bad=0
def tip(n):
    dg=bpy.context.evaluated_depsgraph_get(); o=bpy.data.objects[n+'_Head'].evaluated_get(dg); m=o.to_mesh(); a=np.empty(len(m.vertices)*3); m.vertices.foreach_get('co',a); a=a.reshape(-1,3); sc=o.matrix_world.to_scale().x; r=(-.107-a[a[:,1].argmin(),1])*sc; o.to_mesh_clear(); return r*100
for sid in sys.argv[1:] or['1','3','5b','5c','7a','7b','8']:
    I=json.load(open(f'{ROOT}/scenes/scene_{sid}.json')); L={k:v for k,v in I['ledger'].items() if v}
    if not L: continue
    bpy.ops.wm.open_mainfile(filepath=f'{ROOT}/scenes/scene_{sid}.blend'); s=bpy.context.scene
    for n,log in L.items():
        for e in log: print('LOG',sid,n,e)
        fs=sorted({0 if not isinstance(e,(list,tuple)) else int(e[0]) for e in log})
        for i,f in enumerate(fs):
            nx=fs[i+1] if i+1<len(fs) else int(I['end']); s.frame_set(max(1,f-2)); a=tip(n); s.frame_set(min(nx-2,f+130)); b=tip(n); print(f'NOSE scene {sid} {n}: {a:.1f} -> {b:.1f} cm  change {b-a:+.2f}')
