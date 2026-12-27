"""Numeric checks: true nose length measured on the evaluated mesh, and actor/NPC spacing."""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); sys.argv=['q','none']
import bpy,numpy as np; from film import *
bpy.ops.wm.open_mainfile(filepath=BLEND); s=bpy.context.scene
def tip(n):
    dg=bpy.context.evaluated_depsgraph_get(); o=bpy.data.objects[n+'_Head'].evaluated_get(dg); m=o.to_mesh(); a=np.empty(len(m.vertices)*3); m.vertices.foreach_get('co',a); a=a.reshape(-1,3); sc=o.matrix_world.to_scale().x; i=a[:,1].argmin(); r=(-.107-a[i,1])*sc; w=o.matrix_world@Vector(a[i]); o.to_mesh_clear(); return r,w
for f in(150,200,216,222,240,276,288,300,360,392,400,404,408,411,414,420,436,448,468,500,530,552):
    s.frame_set(f); y,wy=tip('Youness'); m,wm=tip('Mia'); print('NOSE',f,'Youness %.1f cm'%(y*100),'Mia %.1f cm'%(m*100),'tip gap %.1f cm'%((wm-wy).length*100))
