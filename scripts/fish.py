"""A proper market fish: lofted body, counter-shaded skin with scales, gill plate, glassy eye, rayed fins, forked tail."""
import math,numpy as np,bpy
from char import mkobj,ss,pmat
def fishmat(name,wet=.75):
    m=pmat(name,(.5,.5,.5),.30,0,Coat_Weight=wet,Coat_Roughness=.10,Metallic=.18,Specular_IOR_Level=.5,Subsurface_Weight=.05,Subsurface_Scale=.004); n=m.node_tree.nodes; l=m.node_tree.links; B=n['Principled BSDF']; v=n.new('ShaderNodeVertexColor'); v.layer_name='Col'; l.new(v.outputs[0],B.inputs['Base Color'])
    c=n.new('ShaderNodeTexCoord'); mp=n.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(1,.3,1.15); w=n.new('ShaderNodeTexVoronoi'); w.inputs['Scale'].default_value=115; w.inputs['Randomness'].default_value=.35; l.new(c.outputs['Object'],mp.inputs[0]); l.new(mp.outputs[0],w.inputs['Vector']); b=n.new('ShaderNodeBump'); b.inputs['Strength'].default_value=.45; b.inputs['Distance'].default_value=.0016; b.invert=True; l.new(w.outputs[0],b.inputs['Height']); l.new(b.outputs[0],B.inputs['Normal']); return m
KIND=dict(mackerel=dict(back=(.030,.105,.155),side=(.42,.50,.52),belly=(.72,.70,.64),fin=(.16,.20,.20),h=1.,bars=1.),
          snapper =dict(back=(.42,.055,.035),side=(.66,.20,.13),belly=(.78,.55,.44),fin=(.50,.08,.05),h=1.32,bars=0.),
          bream   =dict(back=(.20,.15,.055),side=(.60,.50,.28),belly=(.76,.70,.56),fin=(.36,.26,.10),h=1.22,bars=.35))
def make(name,kind,L=.36,sag=0.):
    """head at -x, tail at +x, back up (+z). sag bends the body a little"""
    k=KIND[kind]; mats={x:bpy.data.materials.get(x) for x in('FishSkin','FishEye','FishFin')}
    skin=mats['FishSkin'] or fishmat('FishSkin'); eye=mats['FishEye'] or pmat('FishEye',(.5,.5,.5),.06,Coat_Weight=1.); 
    if 'done' not in eye: v=eye.node_tree.nodes.new('ShaderNodeVertexColor'); v.layer_name='Col'; eye.node_tree.links.new(v.outputs[0],eye.node_tree.nodes['Principled BSDF'].inputs['Base Color']); eye['done']=1
    n,m=64,32; u=np.linspace(0,1,n); up=np.interp(u,[0,.02,.07,.16,.30,.45,.62,.78,.88,1],[.001,.016,.034,.055,.068,.066,.050,.028,.0165,.0185]); dn=np.interp(u,[0,.02,.07,.16,.30,.45,.62,.78,.88,1],[.001,.013,.030,.050,.066,.064,.046,.026,.0155,.0185]); wd=np.interp(u,[0,.02,.07,.16,.30,.45,.62,.78,.88,1],[.001,.010,.021,.032,.037,.035,.026,.014,.0075,.0030])
    sm=lambda a:np.convolve(np.pad(a,4,'edge'),np.hanning(9)/np.hanning(9).sum(),'valid'); up,dn,wd=[np.maximum(sm(a),.0008)*q for a,q in((up,k['h']),(dn,k['h']),(wd,1.05))]; up[0]=dn[0]=wd[0]=.0006
    vs=[];col=[];fs=[]; X=(u-.46)*L*.86
    for i in range(n):
        for j in range(m):
            t=2*math.pi*j/m; c,s=math.cos(t),math.sin(t); y=wd[i]*c*abs(c)**-.12 if abs(c)>1e-6 else 0; z=(up[i] if s>0 else dn[i])*s
            g=u[i]-(.235+.030*(1-(z/(.055*k['h']))**2)); y*=1+.05*math.exp(-((g+.012)/.012)**2)-.09*math.exp(-(g/.006)**2)          # raised gill plate and its slit
            if u[i]<.075: y*=1-.35*math.exp(-((z+.004-.10*u[i])/.0022)**2)                                                                # mouth line
            vs.append((X[i],y,z)); r=z/(up[i] if s>0 else dn[i]); b=ss(.05,.62,r); w=ss(-.05,-.70,r); q=np.array(k['side'])*(1-b)+np.array(k['back'])*b; q=q*(1-w)+np.array(k['belly'])*w
            if k['bars']: q=q*(1-.62*k['bars']*ss(.10,.45,r)*(math.sin(u[i]*78+3.0*math.sin(r*4))>.15))
            q=q*(1-.55*math.exp(-(g/.005)**2))*(1-.10*math.exp(-((r-.10)/.05)**2)*(u[i]>.27)); 
            if u[i]<.10: q=q*.80
            col.append(q)
    for i in range(n-1):
        for j in range(m): fs.append((i*m+j,i*m+(j+1)%m,(i+1)*m+(j+1)%m,(i+1)*m+j))
    fs+=[(0,j+1,j) for j in range(1,m-1)]
    def fin(root,tip,rays,cl,thin=.0011):
        """membrane between a root line and a tip line, with ribs"""
        b=len(vs); a=len(root)
        for i in range(a):
            for q in range(6): t=q/5; p=np.array(root[i])*(1-t)+np.array(tip[i])*t; rib=math.cos(i/(a-1)*rays*2*math.pi); vs.append((p[0],p[1]+thin*rib,p[2])); col.append(np.array(cl)*(.80+.28*rib)*(1.05-.35*t))
        for i in range(a-1):
            for q in range(5): fs.append((b+i*6+q,b+i*6+q+1,b+(i+1)*6+q+1,b+(i+1)*6+q))
    N=40; H=k['h']; at=lambda t,a:float(np.interp(t,u,a)); xu=lambda t:(t-.46)*L*.86; F=k['fin']
    ts=np.linspace(.30,.74,N); fin([(xu(t),0,at(t,up)*.95) for t in ts],[(xu(t)+.016,0,at(t,up)+(.030*H)*(abs(math.sin((t-.30)/.44*math.pi))**.55*(1.15-.6*(t-.30)/.44)+.05)) for t in ts],11,F)
    ts=np.linspace(.62,.80,N//2); fin([(xu(t),0,-at(t,dn)*.95) for t in ts],[(xu(t)+.014,0,-at(t,dn)-.021*H*(abs(math.sin((t-.62)/.18*math.pi))**.6+.05)) for t in ts],6,F)
    a=np.linspace(-1,1,N); fin([(xu(.985),0,.0175*q) for q in a],[(xu(.985)+.034+.046*abs(q)**1.5,0,.060*H**.5*q) for q in a],12,F)                             # forked tail
    for sg in(1,-1):
        ts=np.linspace(0,1,N//2); fin([(xu(.285),sg*(at(.285,wd)*.96),-.012+.012*t) for t in ts],[(xu(.285)+.050-.012*t,sg*(at(.38,wd)+.010+.004*t),-.030+.036*t) for t in ts],5,F); fin([(xu(.34)+.010*t,sg*.010,-at(.34,dn)*.93) for t in ts],[(xu(.34)+.028+.012*t,sg*.016,-at(.34,dn)-.018+.010*t) for t in ts],4,F)
    V=np.array(vs); 
    if sag: V[:,2]-=sag*((V[:,0]/L*2)**2-.3)
    me=bpy.data.meshes.new(name); me.from_pydata(V.tolist(),[],fs); me.update(); me.shade_smooth(); at_=me.color_attributes.new('Col','FLOAT_COLOR','POINT'); at_.data.foreach_set('color',np.c_[np.array(col),np.ones(len(col))].ravel().astype(np.float32)); me.materials.append(skin); o=bpy.data.objects.new(name,me); bpy.context.collection.objects.link(o)
    out=[o]; ex=.098
    for sg in(1,-1):
        bpy.ops.mesh.primitive_uv_sphere_add(radius=.0115,segments=28,ring_count=18); e=bpy.context.object; e.name=f'{name}_Eye{sg}'; e.data.shade_smooth(); q=np.array([v.co[:] for v in e.data.vertices]); d=np.hypot(q[:,0],q[:,2])/.0115; c=np.where(d[:,None]<.50,(.004,.004,.005),np.where(d[:,None]<.80,(.62,.50,.22),(.55,.55,.52))); at_=e.data.color_attributes.new('Col','FLOAT_COLOR','POINT'); at_.data.foreach_set('color',np.c_[c,np.ones(len(c))].ravel().astype(np.float32)); e.data.materials.append(eye); e.parent=o; e.scale=(1,.55,1); e.location=(xu(ex),sg*at(ex,wd)*.93,.0125*H-(sag*((xu(ex)/L*2)**2-.3) if sag else 0)); out.append(e)
    return out
