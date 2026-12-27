"""Character builder: sculpts characters from signed-distance shapes, rigs them,
adds face shape keys, and the reusable nose system (1 lie = +0.05 m)."""
import bpy, numpy as np, math
from mathutils import Vector, Matrix
from skimage.measure import marching_cubes
LIE=0.05
LOD=1.   # level of detail for townsfolk: >1 = coarser mesh and fewer, thicker strands
# ---------- SDF helpers ----------
def L(v): return np.sqrt((v**2).sum(-1))
def ell(p,c,r):
    q=p-np.array(c); r=np.array(r); k0=L(q/r); k1=L(q/r**2); return k0*(k0-1)/np.maximum(k1,1e-9)
def sph(p,c,r): return L(p-np.array(c))-r
def cap(p,a,b,ra,rb=None):
    rb=ra if rb is None else rb; a=np.array(a);b=np.array(b);ab=b-a
    t=np.clip(((p-a)@ab)/(ab@ab),0,1); return L(p-a-t[...,None]*ab)-(ra+(rb-ra)*t)
def U(a,b,k):
    h=np.clip(.5+.5*(b-a)/k,0,1); return b+(a-b)*h-k*h*(1-h)
def S(a,b,k): return -U(-a,b,k)
def ss(a,b,x):
    t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def mesh_sdf(f,lo,hi,h):
    h=h*min(LOD,1.75)
    ax=[np.arange(l,u+h,h) for l,u in zip(lo,hi)]
    g=np.stack(np.meshgrid(*ax,indexing='ij'),-1).astype(np.float32)
    d=np.concatenate([f(s) for s in np.array_split(g,8)],0)
    v,fa,_,_=marching_cubes(d,0,spacing=(h,)*3); return v+np.array(lo),fa
def mkobj(name,v,f,mat=None,col=None):
    me=bpy.data.meshes.new(name); me.from_pydata(v.tolist(),[],f.tolist()); me.update()
    me.shade_smooth()
    if col is not None:
        a=me.color_attributes.new('Col','FLOAT_COLOR','POINT'); a.data.foreach_set('color',np.c_[col,np.ones(len(col))].ravel().astype(np.float32))
    o=bpy.data.objects.new(name,me); bpy.context.collection.objects.link(o)
    if mat: me.materials.append(mat)
    return o
# ---------- materials ----------
def pmat(name,color,rough=.6,bump=0,bscale=200,**kw):
    m=bpy.data.materials.new(name); m.use_nodes=True; n=m.node_tree.nodes; l=m.node_tree.links; b=n['Principled BSDF']
    b.inputs['Base Color'].default_value=(*color,1); b.inputs['Roughness'].default_value=rough
    for k,v in kw.items(): b.inputs[k.replace('_',' ')].default_value=v
    if bump:
        t=n.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value=bscale; t.inputs['Detail'].default_value=3
        c=n.new('ShaderNodeTexCoord'); l.new(c.outputs['Object'],t.inputs['Vector'])
        bp=n.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=bump; bp.inputs['Distance'].default_value=.004
        l.new(t.outputs['Fac' if 'Fac' in t.outputs else 0],bp.inputs['Height']); l.new(bp.outputs[0],b.inputs['Normal'])
    return m
def skin_mat(name,vc=True,color=(.4,.2,.1)):
    """soft skin: subsurface, pore-scale bump, blotchy roughness so highlights break up instead of looking like plastic"""
    m=pmat(name,color,.55,0,Subsurface_Weight=.12,Subsurface_Scale=.009,Specular_IOR_Level=.32,Sheen_Weight=.06,Sheen_Roughness=.5); n=m.node_tree.nodes; l=m.node_tree.links; B=n['Principled BSDF']
    B.inputs['Subsurface Radius'].default_value=(1,.32,.16); c=n.new('ShaderNodeTexCoord')
    def noise(sc,det): t=n.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value=sc; t.inputs['Detail'].default_value=det; l.new(c.outputs['Object'],t.inputs['Vector']); return t.outputs[0]
    big=noise(38,3); pore=noise(620,2)
    mr=n.new('ShaderNodeMapRange'); mr.inputs[1].default_value=.35; mr.inputs[2].default_value=.65; mr.inputs[3].default_value=.38; mr.inputs[4].default_value=.56; l.new(big,mr.inputs[0]); l.new(mr.outputs[0],B.inputs['Roughness'])
    bp=n.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=.40; bp.inputs['Distance'].default_value=.0012; l.new(pore,bp.inputs['Height']); l.new(bp.outputs[0],B.inputs['Normal'])
    hv=n.new('ShaderNodeHueSaturation'); mv=n.new('ShaderNodeMapRange'); mv.inputs[1].default_value=.3; mv.inputs[2].default_value=.7; mv.inputs[3].default_value=.90; mv.inputs[4].default_value=1.09; l.new(big,mv.inputs[0]); l.new(mv.outputs[0],hv.inputs['Value'])
    if vc: v=n.new('ShaderNodeVertexColor'); v.layer_name='Col'; l.new(v.outputs[0],hv.inputs['Color'])
    else: hv.inputs['Color'].default_value=(*color,1)
    l.new(hv.outputs[0],B.inputs['Base Color']); return m
def iris_mat(name,col,er):
    """layered eye: warm sclera, dark limbal ring, radial iris fibres, soft pupil edge, wet clear-coat"""
    m=pmat(name,(.8,.78,.74),.25,Coat_Weight=1.0,Coat_Roughness=.015,Coat_IOR=1.45,Subsurface_Weight=.05,Subsurface_Scale=.004); n=m.node_tree.nodes; l=m.node_tree.links
    c=n.new('ShaderNodeTexCoord'); s=n.new('ShaderNodeSeparateXYZ'); l.new(c.outputs['Object'],s.inputs[0]); d=n.new('ShaderNodeCombineXYZ'); l.new(s.outputs[0],d.inputs[0]); l.new(s.outputs[2],d.inputs[1])
    ln=n.new('ShaderNodeVectorMath'); ln.operation='LENGTH'; l.new(d.outputs[0],ln.inputs[0]); r=n.new('ShaderNodeValToRGB'); e=r.color_ramp.elements
    mu=n.new('ShaderNodeMath'); mu.operation='MULTIPLY'; mu.inputs[1].default_value=1/er; l.new(ln.outputs['Value'],mu.inputs[0]); l.new(mu.outputs[0],r.inputs[0])
    e[0].position=0; e[0].color=(.002,.002,.002,1); e[1].position=.225; e[1].color=(.002,.002,.002,1)
    for p,cc in((.262,[x*.55 for x in col]),(.36,[min(1,x*1.9) for x in col]),(.47,col),(.525,[x*.10 for x in col]),(.565,(.50,.44,.40)),(.63,(.74,.70,.66))): q=e.new(p); q.color=(*cc,1)
    e[len(e)-1].position=1.; e[len(e)-1].color=(.66,.50,.45,1)
    nv=n.new('ShaderNodeVectorMath'); nv.operation='NORMALIZE'; l.new(d.outputs[0],nv.inputs[0]); t=n.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value=9; t.inputs['Detail'].default_value=2; l.new(nv.outputs[0],t.inputs['Vector'])
    mr=n.new('ShaderNodeMapRange'); mr.inputs[1].default_value=.3; mr.inputs[2].default_value=.7; mr.inputs[3].default_value=.45; mr.inputs[4].default_value=1.6; l.new(t.outputs[0],mr.inputs[0]); h=n.new('ShaderNodeHueSaturation'); l.new(r.outputs[0],h.inputs['Color'])
    gt=n.new('ShaderNodeMath'); gt.operation='LESS_THAN'; gt.inputs[1].default_value=.53; l.new(mu.outputs[0],gt.inputs[0]); mx=n.new('ShaderNodeMix'); mx.inputs[2].default_value=1.; l.new(gt.outputs[0],mx.inputs[0]); l.new(mr.outputs[0],mx.inputs[3]); l.new(mx.outputs[0],h.inputs['Value'])
    l.new(h.outputs[0],n['Principled BSDF'].inputs['Base Color']); return m
def hair_mat(name,c,rough=.45,var=.55):
    """every strand gets its own brightness, so hair never reads as one solid object"""
    m=pmat(name,c,rough,Specular_IOR_Level=.38,Sheen_Weight=.05); n=m.node_tree.nodes; l=m.node_tree.links; i=n.new('ShaderNodeHairInfo'); mr=n.new('ShaderNodeMapRange'); mr.inputs[3].default_value=1-var*.7; mr.inputs[4].default_value=1+var*1.5; l.new(i.outputs['Random'],mr.inputs[0])
    h=n.new('ShaderNodeHueSaturation'); h.inputs['Color'].default_value=(*c,1); l.new(mr.outputs[0],h.inputs['Value']); l.new(h.outputs[0],n['Principled BSDF'].inputs['Base Color']); m['base']=list(c); return m
def cloth_mat(name,kind='jersey',rough=.88):
    """fabric: vertex-colour base, weave or knit relief, fuzzy sheen"""
    m=pmat(name,(.5,.5,.5),rough,Sheen_Weight=.35,Sheen_Roughness=.45,Specular_IOR_Level=.2); n=m.node_tree.nodes; l=m.node_tree.links; B=n['Principled BSDF']; v=n.new('ShaderNodeVertexColor'); v.layer_name='Col'; c=n.new('ShaderNodeTexCoord')
    t=n.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value=30; l.new(c.outputs['Object'],t.inputs['Vector']); h=n.new('ShaderNodeHueSaturation'); mr=n.new('ShaderNodeMapRange'); mr.inputs[3].default_value=.72; mr.inputs[4].default_value=1.25; l.new(t.outputs[0],mr.inputs[0]); l.new(mr.outputs[0],h.inputs['Value']); l.new(v.outputs[0],h.inputs['Color']); l.new(h.outputs[0],B.inputs['Base Color'])
    bp=n.new('ShaderNodeBump'); bp.inputs['Distance'].default_value={'knit':.0018,'denim':.0012,'jersey':.0010,'wool':.002}[kind]; bp.inputs['Strength'].default_value=.7
    if kind=='knit':
        w=n.new('ShaderNodeTexWave'); w.bands_direction='X'; w.inputs['Scale'].default_value=62; w.inputs['Distortion'].default_value=1.2; w.inputs['Detail'].default_value=1; w.inputs['Detail Scale'].default_value=9; w2=n.new('ShaderNodeTexWave'); w2.bands_direction='Z'; w2.inputs['Scale'].default_value=85
        for q in(w,w2): l.new(c.outputs['Object'],q.inputs['Vector'])
        a=n.new('ShaderNodeMath'); a.operation='MULTIPLY_ADD'; a.inputs[1].default_value=.45; l.new(w2.outputs[1],a.inputs[0]); l.new(w.outputs[1],a.inputs[2]); l.new(a.outputs[0],bp.inputs['Height'])
    else:
        f=n.new('ShaderNodeTexNoise'); f.inputs['Scale'].default_value={'denim':520,'jersey':700,'wool':260}[kind]; f.inputs['Detail'].default_value=2; l.new(c.outputs['Object'],f.inputs['Vector']); l.new(f.outputs[0],bp.inputs['Height'])
    l.new(bp.outputs[0],B.inputs['Normal']); return m
# ---------- head ----------
EYE=np.array([.0400,-.0700,.013]); ER=.0285; FY=-.107; NZ=-.020; MZ=-.0700
def curve(pts,z):
    """smooth monotone curve through (z,value) points, evaluated by table lookup"""
    from scipy.interpolate import PchipInterpolator
    P=sorted(pts); t=np.linspace(P[0][0],P[-1][0],600); return np.interp(z,t,PchipInterpolator([a for a,_ in P],[b for _,b in P])(t))
def smax(a,b,k): return -U(-a,-b,k)
SKC=np.array([0,.0160,.0380]); SKR=np.array([.0920,.1060,.0960])        # compact braincase
def nose_parts(c):
    n=c['nose']; k=c.get('nr',.0170)/.0170; tip=FY-n; back=min(.046*k,.60*n); return n,k,tip,back
def head_sdf(p,c):
    """Head sculpt v4. Large forms first (skull, neck, face loft), then soft tissue, then features."""
    q=p.copy(); q[...,0]=np.abs(q[...,0]); x,y,z=q[...,0],q[...,1],q[...,2]; m=q.copy(); m[...,0]=np.sqrt(x*x+.0065**2)      # m: soft mirror, no crease on the centre line
    jw=c['jaw']; male=c.get('male',0); ch=c.get('chin',1.); age=c.get('age',0); jd=c.get('jawdef',.55 if male else .15); cd=c.get('chindrop',0.); ck=c['cheek']; nk=c['neck']
    # ---- skull: smaller, longer than wide, upright forehead
    d=ell(p,SKC,SKR); d=U(d,ell(p,(0,-.028,.048),(.0755,.0745,.064)),.045)
    # ---- neck: short, narrow under the jaw, sweeping out 25% wider at the base; leans forward into the skull
    yc=curve([(-.235,.0520),(-.190,.0400),(-.145,.0325),(-.100,.0280),(-.020,.0290),(.08,.0290)],z); na=curve([(-.235,.0880),(-.205,.0690),(-.175,.0565),(-.140,.0500),(-.100,.0505),(-.020,.0600),(.08,.0680)],z)*nk; nb=curve([(-.235,.0690),(-.205,.0580),(-.175,.0505),(-.140,.0460),(-.100,.0480),(-.020,.0600),(.08,.0680)],z)*nk
    N=(np.sqrt((x/na)**2+((y-yc)/nb)**2)-1)*.90*nb; N=smax(N,z-.010,.07); N=U(N,cap(m,(.016,.066*nk**.5,-.030),(.026,.0830*nk**.5,-.230),.0150,.0165),.045); d=U(d,N,.055)
    d=U(d,ell(q,(.063,.030,-.045),(.024,.026,.036)),.040)                                                  # full mastoid: no hollow behind the ear
    d=U(d,cap(m,(.060,.020,-.075),(.0150,.0010,-.222),.0080,.0042),.022)                                       # faint neck muscle
    # ---- face loft
    pj=.021*(ch-1)
    yf=curve([(-.165,-.056),(-.1420-cd,-.074),(-.1310-cd,-.0945-pj*.6),(-.1190-cd,-.1055-pj),(-.1050-cd*.6,-.1080-pj*.8),(-.0900,-.1085-pj*.3),(-.0760,-.1115),(-.0610,-.1140),(-.0450,-.1130),(-.0200,-.1085),(.005,-.1015),(.026,-.0965),(.045,-.0995),(.070,-.0965)],z)
    cw=.0360*ch**.8
    wd=curve([(-.165,.012),(-.1420-cd,cw*.56),(-.1295-cd,cw*.94),(-.1150-cd*.7,cw*1.26),(-.0980,.0590*jw+.003*jd),(-.0780,.0695*jw+.003*jd),(-.0560,.0775*jw**.7),(-.0320,.0815*jw**.35),(-.0100,.0835*jw**.1),(.015,.0835),(.045,.0800),(.070,.0740)],z)
    D=curve([(-.165,.052),(-.125,.066-.008*jd),(-.090,.090),(-.045,.100),(.0,.090),(.070,.082)],z); pw=2.12
    g=((x/wd)**pw+(np.maximum(yf+D-y,0)/D)**pw)**(1/pw); f=(g-1)*wd*.92
    zb=-.1345-cd+(y+.090)*(.45-.05*jd); f=smax(f,(zb-z)*.90,.017-.004*jd); yr=curve([(-.13,.000),(-.085,.008),(-.020,.0165),(.070,.03)],z); f=smax(f,y-yr,.020-.004*jd); f=smax(f,z-.060,.03)
    f=U(f,cap(m,(.0165*ch,-.0820-pj*.5,-.1175-cd),(.0530*jw+.002*jd,-.0230,-.0900),.0115,.0118+.002*jd),.022)
    d=U(d,f,.017)
    # ---- soft tissue: cheek pads, cheekbone, masseter
    d=U(d,ell(q,(.0450,-.0685,-.0400),(.0225*ck,.0235*ck,.0235*ck)),.030)
    d=U(d,ell(q,(.0420*jw,-.0570,-.0800),(.0140,.0300,.0150)),.034)
    d=U(d,ell(q,(.0610,-.0600,-.0120),(.0215,.0195,.0135)),.026); d=U(d,ell(q,(.0635*jw+.003*jd,-.014,-.050-.004*jd),(.0080+.004*jd,.024,.030+.003*jd)),.028)
    if age>0: d=U(d,ell(q,(.043*jw,-.066,-.106),(.0165*age,.020*age,.014*age)),.030)
    # ---- brow and eye sockets give the face its depth
    br=.0120 if male else .0085; d=U(d,cap(q,(.013,-.0950,.0465),(.058,-.0740,.0475),br*.95,br*.85),.024)
    d=d+.0020*np.exp(-((x-.080)/.020)**2-((y+.052)/.030)**2-((z-.046)/.024)**2)
    # ---- ears
    e=q-np.array([.1010,.0190,-.004]); a=.62; e=np.stack([e[...,0]*math.cos(a)-e[...,1]*math.sin(a),e[...,0]*math.sin(a)+e[...,1]*math.cos(a),e[...,2]-.12*e[...,1]],-1)/.94
    es=ell(e,(0,0,0),(.010,.024,.036)); es=S(es,ell(e,(.011,-.003,.004),(.0118,.0168,.0262)),.0025)
    k_=np.sqrt((e[...,1]/.0225)**2+((e[...,2]-.002)/.0345)**2); rim=np.hypot((k_-1)*.027,e[...,0]-.0050)-.0037; rim=np.where((e[...,1]<-.012)&(e[...,2]<-.004),.02,rim); es=U(es,rim,.0025)
    es=U(es,cap(e,(.003,.010,-.016),(.003,.006,.020),.0034,.0028),.003); es=U(es,ell(e,(.002,-.0075,-.0285),(.0062,.0100,.0105)),.010); es=U(es,sph(e,(.003,-.018,-.004),.0048),.005); d=U(d,es*.94,.0035)
    if age>0: d=U(d,ell(q,(.040,-.0965,-.0215),(.018*age,.0050,.0050)),.012)
    # ---- orbit: lids are separate moving parts, the skin forms the rim, upper crease and under-eye plane
    er=c['er']; d=U(d,sph(q,EYE+np.array([0,.002,0]),er+.0030),.020); d=S(d,ell(q,EYE+np.array([0,-.022,0]),(er*.88,.020,er*.60)),.007); d=S(d,sph(q,EYE,er+.0004),.002)
    d=d+.0014*np.exp(-((np.hypot((x-EYE[0])/1.25,z-EYE[2])-er*1.02)/.0032)**2)*(y<-.06)*(z>EYE[2]+.006)
    d=d+.0013*np.exp(-((x-.030)/.016)**2-((z+.0205-.12*(x-.030))/.0042)**2)*(y<-.07)
    # ---- nose: long bridge with a slight hump, then a real tip: ball, wings, columella and nostrils that travel with the tip
    n,k,tip,back=nose_parts(c); zt=NZ+.0025
    root=np.array([0,-.0915,.0300]); br_=np.array([0,tip+.0230*k,zt+.0060*k]); mid=(root+br_)/2+np.array([0,.0,.0048*min(1,n/.06)])
    d=U(d,cap(p,root,mid,.0072,.0083*k),.016); d=U(d,cap(p,mid,br_,.0083*k,.0078*k),.010)
    fb=np.array([.0045*k,-.0980,NZ-.0010]); d=U(d,cap(m,fb,np.array([.0040*k,tip+.0240*k,zt-.0030*k]),.0138*k,.0108*k),.015)                    # side walls, flaring into the cheeks
    lo=np.array([.0040*k,tip+.0240*k,zt-.0030*k])
    for u_ in(.2,.4,.6,.8): d=U(d,cap(m,root*(1-u_)+(fb+np.array([.004,0,0]))*u_,br_*(1-u_)+lo*u_,.0080+.0050*k*u_,(.0080+.0025*u_)*k),.012)
    sh=k*min(1,(n+.012)/.042); d=U(d,ell(p,(0,tip+.0128*sh,zt+.0002),(.0136*k,.0128*sh,.0122*k)),.007); d=U(d,ell(m,(.0050*k,tip+.0118*sh,zt-.0010),(.0082*k,.0105*sh,.0098*k)),.006)
    al=np.array([.0138*k,tip+.0258*sh,zt-.0062*k]); d=U(d,ell(q,al,(.0088*k,.0128*sh,.0092*k)),.0040)
    d=d+.0021*np.exp(-((np.sqrt(((y-al[1])/(.0150*sh))**2+((z-al[2])/(.0125*k))**2)-1)*.012/.0021)**2)*(x>.008*k)*(z>al[2]-.004*k)*(y<FY+.006)      # crease round the wing
    d=S(d,ell(q,(.0076*k,tip+.0222*sh,zt-.0150*k),(.0046*k,.0084*sh,.0082*k)),.0022)
    # ---- mouth area
    d=d+.0016*np.exp(-(p[...,0]/.0040)**2)*ss(MZ+.014,MZ+.019,z)*ss(NZ-.010,NZ-.018,z)*(y<-.09)                                                    # philtrum
    d=d+.0036*np.exp(-(p[...,0]/.024)**2-((z-(MZ-.0225))/.0070)**2)*(y<-.05)                                                                          # hollow above the chin
    d=U(d,ell(m,(.0040,-.0985-pj,-.1120-cd),(.0165*ch,.0130,.0135)),.024)                                                                            # chin pad
    d=d+.0011*np.exp(-((x-.071)/.014)**2-((y+.050)/.022)**2-((z+.044)/.014)**2)      # plane break under the cheekbone, not a hollow
    d=d+(.0004+.0024*age)*np.exp(-((cap(q,(.024,-.113,NZ-.014),(.044,-.098,MZ-.006),0))/.0048)**2)
    if age>0: d=d+age*.0011*np.sin(z*430+np.sin(p[...,0]*45)*1.1)*ss(.054,.064,z)*ss(.092,.082,z)*(y<-.05)*ss(.07,.04,x)
    # ---- lips: cupid's bow, fuller lower lip in two soft pads, tucked corners
    f=c['lip']; bow=np.clip(x/.03,0,1.3)**2*.004; pl=p.copy(); pl[...,2]+=bow; pl[...,1]-=np.clip(x/.03,0,1.5)**2*.011; ql=pl.copy(); ql[...,0]=np.sqrt(x*x+.0060**2); oy=-.0030
    d=U(d,ell(pl,(0,-.1085+oy,MZ+.0078),(.029,.0088*f,.0070*f)),.0045); d=U(d,ell(ql,(.0085,-.1105+oy,MZ+.0086),(.0100,.0080*f,.0062*f)),.005)
    d=U(d,ell(pl,(0,-.1065+oy,MZ-.0098),(.0245,.0104*f,.0094*f)),.0045); d=U(d,ell(ql,(.0078,-.1078+oy,MZ-.0098),(.0095,.0100*f,.0082*f)),.006)
    d=d+.0011*np.exp(-((x-.0325)**2+(z-MZ+.0042)**2)/(2*.0042**2))*(y<-.07)
    d=S(d,ell(pl,(0,-.100+oy,MZ),(.0265,.030,.0036)),.002); d=S(d,ell(p,(0,-.070,MZ-.004),(.029,.032,.020)),.003)
    return d
def build_head(name,c):
    v,f=mesh_sdf(lambda p:head_sdf(p,c),(-.13,FY-c['nose']-.02,c.get('zmin',-.222)),(.13,.15,.150),.0022)
    if c.get('zmin',-1)>-.2: kn_=ss(-.120,-.165,v[:,2]); v[:,1]=np.where(v[:,1]>.03,.03+(v[:,1]-.03)*(1-.15*kn_),v[:,1])     # nape tucks inside the collar
    x,y,z=v.T; ax=np.abs(x); bow=np.clip(ax/.03,0,1.3)**2*.004; mz=MZ-bow
    # colours
    sk=np.array(c['skin']); col=np.tile(sk,(len(v),1))
    def mix(m,t): col[:]=col*(1-m[:,None])+np.array(t)*m[:,None]
    g=lambda cx,cy,cz,s:np.exp(-((ax-cx)**2+(y-cy)**2+(z-cz)**2)/(2*s*s))
    mix(.40*g(.055,-.09,-.035,.022),c['blush']); mix(.35*np.exp(-((y-(FY-c['nose']))**2+(z-NZ)**2+x*x)/(2*.02**2)),c['blush']); mix(.4*ss(.095,.108,ax),c['blush'])
    lipd=np.minimum(ell(np.c_[x,y-np.clip(ax/.03,0,1.5)**2*.011,z+bow],(0,-.1115,MZ+.0080),(.029,.0095*c['lip'],.0074*c['lip'])),ell(np.c_[x,y-np.clip(ax/.03,0,1.5)**2*.011,z+bow],(0,-.1095,MZ-.0098),(.025,.0108*c['lip'],.0096*c['lip'])))
    mix(ss(.0030,.0008,lipd)*.8,c['lipcol']); mix(ss(-.094,-.082,y)*(ax<.03)*(np.abs(z-MZ)<.03)*(y>-.099)*(y<-.030),(.20,.035,.03))
    mix(.30*np.exp(-((ax-.040)**2/(2*.016**2)+(z+.020)**2/(2*.006**2)))*(y<-.07),sk*np.array([.62,.55,.55])); mix(.22*ss(-.095,-.125,z)*(y>-.06),sk*.6)
    if c.get('freckles'):
        rg=np.random.default_rng(5); 
        for _ in range(90):
            a_,b_=rg.normal(0,.034),rg.normal(-.022,.011); m_=(np.hypot(x-a_,z-b_)<rg.uniform(.0011,.0021))&(y<-.06); mix(m_*.45,sk*np.array([.45,.32,.26]))
    if c.get('mole'): mix(((np.hypot(x-c['mole'][0],z-c['mole'][1])<.0024)&(y<-.06))*.9,(.05,.02,.015))
    mix(c.get('stubble',0)*ss(-.035,-.055,z)*ss(-.150,-.130,z)*ss(.03,-.01,y)*(lipd>.004),sk*np.array([.35,.36,.42]))
    mix(c.get('stache',0)*np.exp(-((z-(MZ+.021))/.006)**2)*ss(.034,.014,ax)*(y<-.09)*(y>-.122),(.03,.018,.012))
    lo=z<mz; inn=ss(.018,.042,ax); band=.0006+.045*inn
    low=ss(.5,-.5,(z-mz)/band)
    front=ss(.012,-.055,y)*ss(-.200,-.150,z)
    # close the modelled slit so the lips meet at rest
    cl=np.exp(-((z-mz)/.012)**2)*ss(.032,.024,ax)*ss(-.088,-.098,y); 
    base=v.copy(); base[:,2]+=np.where(lo,1,-1)*.0024*cl
    o=mkobj(name+'_Head',base,f,skin_mat(name+'_Skin'),col)
    o.shape_key_add(name='Basis')
    def key(n,dv,mx=1.):
        k=o.shape_key_add(name=n); k.data.foreach_set('co',(base+dv).ravel().astype(np.float32)); k.slider_min=-1 if mx==1 else -mx; k.slider_max=mx; k.value=0
    V=np.zeros_like
    corner=np.exp(-((ax-.030)**2+(y+.095)**2+(z-MZ)**2)/(2*.015**2)); sx=np.sign(x)
    th=.27*low*front; hy,hz=.006,-.020; d=V(v); d[:,2]=(z-hz)*(np.cos(th)-1)+(y-hy)*np.sin(th); d[:,1]=(y-hy)*(np.cos(th)-1)-(z-hz)*np.sin(th); d[:,0]=-x*.10*low*front; key('jaw_open',d)   # rotates about the TM joint
    d=V(v); d[:,0]=sx*.010*corner; d[:,2]=.012*corner+.007*np.exp(-((ax-.052)**2+(y+.085)**2+(z+.035)**2)/(2*.018**2)); d[:,1]=.004*corner; key('smile',d)
    d=V(v); d[:,0]=sx*.009*corner; d[:,1]=.003*corner; key('wide',d)
    mouth=np.exp(-((ax/.030)**2+((z-MZ)/.022)**2))*ss(-.07,-.09,y)*(y>-.128)
    d=V(v); d[:,0]=-x*.38*mouth; d[:,1]=-.009*mouth; key('round',d)
    d=V(v); d[:,2]=np.where(lo,1,-1)*.0035*mouth; d[:,1]=.003*mouth; key('press',d)
    d=V(v); d[:,2]=-.009*corner; key('frown',d)
    # nose: 1.0 on this key == exactly +1 m at the tip; the whole tip bulb moves rigidly
    n,nk_,tip_,back_=nose_parts(c); g0=min(.008,.12*n); t=np.clip((FY-g0-y)/max(n-g0-back_,.004),0,1); t=t*t*1.22/(t+.22)      # wings, nostrils and tip ride forward rigidly; only the bridge lengthens, flaring out of the face
    t=t*(ax<.036)*(z>MZ+.0215)*ss(.042,.024,z)
    d=V(v); d[:,1]=-t; key('nose_grow_m',d,10); tl=np.clip((FY-g0-y)/(n-g0),0,1)*(ax<.036)*(z>MZ+.0215)*ss(.042,.024,z); d=V(v); d[:,1]=tl; key('nose_shrink_m',d,10)
    rad=np.c_[x,0*x,z-(NZ+.002)]; bell=np.sin(np.clip(t,0,1)*math.pi)**1.2
    d=V(v)+rad*(t**.6*(1-.5*t))[:,None]*.6; key('nose_thick',d,4)                       # long noses also get thicker
    d=V(v)+rad*bell[:,None]*.55; key('nose_pulse',d)                          # travelling swell while growing
    d=V(v); d[:,2]=-t**2; key('nose_droop_m',d,4); d=V(v); d[:,0]=t**2; key('nose_bend_m',d,4)   # metres at the tip: sag / steer round corners
    w_=np.exp(-((ax-.016)**2+(y-(tip_+.0258*nk_))**2+(z-(NZ-.004))**2)/(2*.008**2)); d=V(v); d[:,0]=sx*.0045*w_; d[:,2]=.002*w_; key('nostril_flare',d)
    # upper face: skin follows brows, cheeks push up into the lower lids
    for nm,g_ in(('browL_up',1),('browR_up',-1)):
        w_=np.exp(-(((x-g_*.038)/.030)**2+((z-.056)/.022)**2))*(y<-.02); d=V(v); d[:,2]=.0085*w_; key(nm,d)
    w_=np.exp(-((ax-.018)/.014)**2-((z-.050)/.014)**2)*(y<-.05); d=V(v); d[:,0]=-x*.22*w_; d[:,2]=-.004*w_; d[:,1]=-.0015*w_; key('brow_knit',d)
    w_=np.exp(-((ax-.050)**2+(y+.092)**2+(z+.026)**2)/(2*.014**2)); d=V(v); d[:,2]=.0075*w_; d[:,1]=-.0025*w_; key('squint',d)
    d=V(v); d[:,1]=-.004*np.exp(-((ax-.052)**2+(z+.055)**2)/(2*.02**2))*(y<-.03); d[:,0]=sx*.008*np.exp(-((ax-.062)**2+(z+.055)**2)/(2*.022**2))*(y<-.02); key('puff',d)
    d=V(v); cr1=np.exp(-((x-.030)**2+(y+.095)**2+(z-MZ)**2)/(2*.015**2)); d[:,2]=.012*cr1; d[:,0]=.008*cr1; d[:,1]=.003*cr1; key('smirk',d)
    return o,v,f
# ---------- hair ----------
def strands(name,P,rad,mat,taper=True):
    """P: (n,k,3) strand points -> Cycles curves"""
    if LOD>1.01: P=P[::int(round(LOD*2))]; rad=rad*(LOD*2)**.55
    n,k,_=P.shape; h=bpy.data.hair_curves.new(name); h.add_curves([k]*n)
    h.attributes['position'].data.foreach_set('vector',P.reshape(-1,3).astype(np.float32).ravel())
    a=h.attributes.get('radius') or h.attributes.new('radius','FLOAT','POINT')
    r=np.tile(rad*(np.linspace(1,.35,k) if taper else np.ones(k)),n); a.data.foreach_set('value',r.astype(np.float32))
    o=bpy.data.objects.new(name,h); bpy.context.collection.objects.link(o); h.materials.append(mat); return o
def hairline(v,fr=.088):
    if fr=='bald': return np.where(v[:,2]<.044+.02*(v[:,1]>.06),hairline(v,.079),-1)
    y=v[:,1]; ax=np.abs(v[:,0])
    z=np.interp(y,[-.12,-.075,-.050,-.042,-.020,-.012,.040,.06,.10],[fr,fr-.005,fr-.030,.006,-.002,.031,.030,-.045,-.055]); return v[:,2]-z
def normals(o):
    a=np.empty(len(o.data.vertices)*3,np.float32); o.data.vertices.foreach_get('normal',a); return a.reshape(-1,3)
def roots(v,nr,n,rng,fr=.088,feather=.010):
    hl=hairline(v,fr)+rng.normal(0,.0016,len(v)); m=(hl>0)&(v[:,2]>-.06)&~((np.abs(v[:,0])>.0955)&(v[:,2]<.031)); idx=np.flatnonzero(m)
    w=.12+.88*ss(0,feather,hl[idx]); i=rng.choice(idx,n,p=w/w.sum()); return v[i]+rng.normal(0,.0011,(n,3)),nr[i]
def curly(name,v,nr,mat,rng,n=15000,k=15,nc=1500):
    """tight coils: strands grouped in small ringlets, short at the sides, fuller on top"""
    r,nn=roots(v,nr,n,rng,.079); sd,sn=roots(v,nr,nc,rng,.079)
    from scipy.spatial import cKDTree
    c=cKDTree(sd).query(r)[1]; up=ss(.040,.110,sd[:,2])*ss(-.115,-.06,sd[:,1]); side=np.abs(sd[:,0])/.1
    ln=(.0100+.029*up)*rng.uniform(.72,1.22,nc)
    d=sn+rng.normal(0,.36,(nc,3))+np.array([0,-.05,.30])*up[:,None]; d/=L(d)[:,None]
    ln=np.where(rng.random(nc)<.05,ln*1.28,ln); a=np.cross(d,[.3,.5,.8]); a/=L(a)[:,None]; b=np.cross(d,a); t=np.linspace(0,1,k)[None,:,None]
    ph=(rng.uniform(0,6.28,nc)[c]+rng.normal(0,.55,n))[:,None,None]; tw=((1.1+1.5*up)*rng.uniform(.8,1.25,nc)*rng.choice([-1,1],nc))[c][:,None,None]
    R=(.0026+.0022*up)[c][:,None,None]*ss(0,.3,t)*rng.uniform(.7,1.25,(n,1,1))
    pull=.62*ss(0,.7,t)*rng.uniform(.35,1.1,(n,1,1)); base=r[:,None]*(1-pull)+(sd[c])[:,None]*pull
    P=base-.0015*nn[:,None]+d[c][:,None]*t*(ln[c]*rng.uniform(.8,1.1,n))[:,None,None]+R*(np.cos(ph+tw*6.28*t)*a[c][:,None]+np.sin(ph+tw*6.28*t)*b[c][:,None])
    return strands(name,P,.00062,mat)
def flowing(name,v,nr,mat,rng,c,n=17000,k=26,length=.37,nc=420):
    from scipy.spatial import cKDTree
    r,nn=roots(v,nr,n,rng,.081,.006); sd=r[:nc]; clump=cKDTree(sd).query(r)[1]; cr=rng.normal(0,1,(nc,4))
    side=np.sign(r[:,0]-.022); side[side==0]=1
    d=nn*.55+np.c_[side*.9,np.full(n,.30),np.full(n,.18)]; d/=L(d)[:,None]
    ln=length*(1+.035*cr[clump,0])*rng.uniform(.88,1.03,n)*np.interp(r[:,2],[-.05,.14],[.55,1.0]); st=ln/(k-1); p=r.copy(); P=[p.copy()]; off=.003+.015*rng.random(n)
    for i in range(1,k):
        s=i/(k-1); g=np.array([0,.03,-1.]); d=d*(.80)+g*.24; d/=L(d)[:,None]
        ph=r[:,1]*22+cr[clump,1]*.55; wv=(.50+.16*cr[clump,3])*np.sin(s*10.5+ph)*ss(.20,.65,s); curl=-.55*ss(.80,1.,s); dd=d+np.c_[(wv+curl)*side,wv*.5,0*wv]
        p=p+dd*st[:,None]
        for _ in range(2):
            q=p-SKC; ra=SKR; e=ell(p,(0,.012,.026),(.0945,.1075,.1050)); gr=q/ra**2; gr/=L(gr)[:,None]; p=p+gr*np.maximum(off-e,0)[:,None]
        fr=(p[:,1]<-.020)&(p[:,2]<.075); lim=np.interp(p[:,2],[-.30,-.13,-.02,.05,.075],[.082,.086,.094,.088,.05]); a=np.abs(p[:,0]); p[:,0]=np.where(fr&(a<lim),side*(a*.4+lim*.6),p[:,0])
        yl=np.interp(p[:,2],[-.30,-.10,.03,.07,.10],[-.015,-.022,-.034,-.060,-.13]); p[:,1]=np.maximum(p[:,1],yl+.004*cr[clump,2]*(p[:,2]<.06))
        nk=(p[:,2]<-.12)&(np.abs(p[:,0])<.075)&(p[:,1]<.07); p[:,1]=np.where(nk,p[:,1]*.5+.075*.5+.01,p[:,1])
        P.append(p.copy())
    P=np.stack(P,1); fly=rng.random(n)<.03; P[fly]+=np.linspace(0,1,k)[None,:,None]**1.5*rng.normal(0,.016,(int(fly.sum()),1,3)); ctr=P[:nc][clump]
    bad=lambda Q:(np.abs(Q[:,:,0])<.080)&(Q[:,:,1]<-.03)&(Q[:,:,2]<.045)
    ok=~(bad(P).any(1)|bad(ctr).any(1)); w=np.linspace(0,.28,k)[None,:,None]; w=w*rng.uniform(.2,1.4,(n,1,1))
    return strands(name,(P*(1-w)+ctr*w)[ok],.00060,mat)
def combed(name,R0,N0,mat,rng,dirf,length,k=12,rad=.0007,grav=.25,curl=0,nc=260,cl=.45,hug=None,proj=None):
    """short/long combed hair, beards, moustaches: dirf(p,n)->direction field"""
    from scipy.spatial import cKDTree
    n=len(R0); rl=rng.random(n); c=cKDTree(R0[:nc]).query(R0)[1]; cr=rng.normal(0,1,(nc,3)); d=dirf(R0,N0)+rng.normal(0,.10,(n,3)); d/=L(d)[:,None]; ln=(length if np.ndim(length) else np.full(n,length))*rng.uniform(.75,1.1,n)*(1+.1*cr[c,0]); p=R0-.001*N0; P=[p]
    for i in range(1,k):
        s=i/(k-1); d=d+np.array([0,0,-grav/k*2])+(hug(p) if hug else 0)+curl*np.c_[np.sin(s*9+cr[c,1]),0*s+0*p[:,0],.4*np.cos(s*9+cr[c,2])]/k; d=d/L(d)[:,None]; p=p+d*(ln/(k-1))[:,None]
        if proj is not None: e_=ell(p,(0,.014,.034),(.0970,.1110,.1010)); g_=p-np.array([0,.014,.034]); g_/=L(g_)[:,None]; tg=.002+proj*rl; m_=(p[:,2]>-.03)[:,None]; p=p-g_*(e_-tg)[:,None]*m_*min(1,i/4)
        P.append(p)
    P=np.stack(P,1); w=np.linspace(0,cl,k)[None,:,None]; return strands(name,P*(1-w)+P[:nc][c]*w,rad,mat)
def facial(v,nr,rng,n,mask): i=np.flatnonzero(mask); i=rng.choice(i,n); return v[i]+rng.normal(0,.0008,(n,3)),nr[i]
def brow(name,sgn,mat,rng,thick,parent_v):
    n=620; u=rng.random(n); w=(rng.random(n)-.5)*thick*np.interp(u,[0,.15,.7,1],[.75,1,.85,.25])
    x=.0125+.052*u; z=.0475+.0065*np.sin(np.clip(u*1.25,0,1)*math.pi*.62)-.007*ss(.65,1,u)+w
    from mathutils.bvhtree import BVHTree
    y=np.array([ (parent_v.ray_cast(Vector((sgn*a,-.3,b)),Vector((0,1,0)))[0] or Vector((0,-.1,0))).y for a,b in zip(x,z)])
    d=np.c_[np.full(n,sgn*1.),np.full(n,.12),np.interp(u,[0,.3,1],[.75,.25,-.25])+rng.normal(0,.15,n)]; d/=L(d)[:,None]
    t=np.linspace(0,1,5)[None,:,None]; r=np.c_[sgn*x,y-.0005,z]
    P=r[:,None]+d[:,None]*t*.0105; P[...,1]-=.0022*np.sin(t[...,0]*3.1)
    P[...,1]+=(np.abs(P[...,0])-x[:,None])*.35
    ctr=np.array([sgn*.036,-.09,.05]); o=strands(name,P-ctr,.00062,mat); o.location=ctr; return o
def lid(name,sgn,mat,upper,r):
    N,M=28,14; vs=[];fs=[]
    r0=r
    for i in range(M+1):
        a=math.radians(100)*i/M; r=r0*(1+.030*math.exp(-(i/1.1)**2)-(.022*math.exp(-((i-5.2)/1.0)**2) if upper else 0))     # rolls from front edge backwards over the top
        for j in range(N+1):
            t=math.pi*j/N; # axis along x
            x=-math.cos(t); s=math.sin(t); vs.append((x*r,-s*math.cos(a)*r,s*math.sin(a)*r*(1 if upper else -1)))
    for i in range(M):
        for j in range(N):
            q=i*(N+1)+j; fs.append((q,q+1,q+N+2,q+N+1) if not upper else (q,q+N+1,q+N+2,q+1))
    o=mkobj(name,np.array(vs),np.array(fs),mat); s=o.modifiers.new('t','SOLIDIFY'); s.thickness=.0020; s.offset=0; sb=o.modifiers.new('s','SUBSURF'); sb.levels=sb.render_levels=1
    return o
def lashes(name,mat,ll,r):
    t=np.linspace(.35,2.8,46); k=np.linspace(0,1,5); base=np.c_[-np.cos(t)*r,-np.sin(t)*r,0*t]
    out=np.c_[-np.cos(t)*.6,-np.sin(t),0*t]; P=base[:,None]+out[:,None]*k[None,:,None]*.0085*ll; P[...,2]+=(k**2)[None]*.0055*ll+.0005
    return strands(name,P,.0006,mat)
# ---------- body ----------
def bones(c):
    s=c['sh']; return {'hips':((0,.02,.92),(0,.02,1.03),None),'spine':((0,.02,1.03),(0,.02,1.17),'hips'),'chest':((0,.02,1.17),(0,.03,1.30),'spine'),
     'neck':((0,.035,1.30),(0,.02,1.41),'chest'),'head':((0,.02,1.41),(0,.02,1.62),'neck'),
     **{f'{b}.{S_}':((g*h[0],h[1],h[2]),(g*t[0],t[1],t[2]),p if p in('chest','hips') else f'{p}.{S_}') for S_,g in(('L',1),('R',-1)) for b,h,t,p in(
      ('uparm',(s,.03,1.243),(s+.075,.035,1.02),'chest'),('forearm',(s+.075,.035,1.02),(s+.125,.0,.80),'uparm'),('hand',(s+.125,0,.80),(s+.14,-.012,.69),'forearm'),
      ('thigh',(.078,.02,.90),(.088,.012,.50),'hips'),('shin',(.088,.012,.50),(.092,.03,.09),'thigh'),('foot',(.092,.03,.09),(.095,-.10,.03),'shin'))}}
def ridge(ph): return (1-np.abs(np.sin(ph)))**2          # soft crease profile
def folds(p,q,amp,zones):
    """cloth wrinkles: warped creases, stronger where cloth bunches (zones = list of (centre z, half height, x centre or None, density))"""
    x,y,z=p[...,0],p[...,1],p[...,2]; wp=1.3*np.sin(x*17+y*9+z*5)+.8*np.sin(y*31-z*13+x*4); d=0
    for zc,h,xc,den in zones:
        m=np.exp(-((z-zc)/h)**2); 
        if xc is not None: m=m*np.exp(-((q[...,0]-xc)/.06)**2)
        d=d-amp*m*(ridge(z*den+wp+q[...,0]*14)-.35)-amp*.5*m*(ridge(z*den*1.7-wp*1.4+y*30)-.35)
    return d
def build_body(name,c,B):
    s=c['sh']; w=c['w']; full=c['sleeve']=='full'; bel=c.get('belly',0); hem=c.get('hem',.875); robe=hem<.7; ab=lambda p:np.stack([np.abs(p[...,0]),p[...,1],p[...,2]],-1)
    A=[np.array(B[k][0],float) for k in('uparm.L','forearm.L','hand.L')]; hb=np.array(B['hand.L'][1],float); sw=c.get('slw',1.); e=A[1] if full else A[0]+(A[1]-A[0])*.66; ax1=(A[1]-A[0])/np.linalg.norm(A[1]-A[0]); ax2=(A[2]-A[1])/np.linalg.norm(A[2]-A[1])
    def top(p):
        q=ab(p); z=p[...,2]
        d=ell(p,(0,.022,1.165),(.148*w,.096*w,.160)); d=U(d,ell(p,(0,.016,.99),(.143*w,.106*w,.17)),.08)
        if c.get('bust'): d=U(d,ell(q,(.052,-.052,1.175),(.050,.036,.048)),.06)
        if bel: d=U(d,ell(p,(0,-.022*bel-.005,.985),(.150*w,.128*w*(1+.14*bel),.175)),.11)
        d=U(d,cap(q,(.03,.034,1.288),(s-.014,.030,1.236),.044,.042),.06)
        d=U(d,ell(q,(s+.010,.028,1.205),(.044*w,.047*w,.062)),.03); d=U(d,cap(q,(.030,.066,1.325),(s-.05,.045,1.262),.024,.022),.05)
        if robe: d=U(d,cap(p,(0,.02,1.02),(0,.015,hem-.05),.135*w,.205*w),.06); d=d+.010*np.sin(np.arctan2(p[...,1]-.02,p[...,0])*9+z*3)*ss(1.0,.45,z)
        a=cap(q,A[0],e,.047*w*sw,(.047 if not full else .041)*w*sw); 
        if not full: a=np.maximum(a,(q-e)@ax1)
        if full: a=U(a,cap(q,A[1],A[2]-ax2*.004,.041*w*sw,(.0335 if not robe else .058)*sw),.02)
        d=U(d,a,.030)
        d=d+folds(p,q,.0050,[(1.0,.055,None,62),(1.165,.05,s-.035,70)]+([(1.03,.05,s+.075,95),(.86,.045,s+.115,120)] if full else [(1.13,.03,s+.045,90)]))
        # openings are hollow, so sleeves, hem and collar have visible cloth thickness
        if not full: d=S(d,cap(q,e-ax1*.026,e+ax1*.05,.0445*w*sw-.0055),.002); d=np.where((np.abs((q-e)@ax1+.017)<.0016)&(q[...,0]>s-.005),d+.0012,d)
        else: tt=(q-A[2])@ax2; d=np.where((tt>-.036)&(tt<.01)&(q[...,0]>s+.04),d+.0016*np.sin(np.arctan2(q[...,1]-A[2][1],q[...,0]-A[2][0])*22)-.001,d) if not robe else S(d,cap(q,A[2]-ax2*.040,A[2]+ax2*.05,.040*sw,.049*sw),.003)
        d=np.where(q[...,0]<s+.045,np.maximum(d,hem-z),d); d=np.where(np.abs(z-hem-.022)<.0022,d+.0012,d)
        d=S(d,cap(p,(0,.041,1.325),(0,.030,1.42),.0605,.080),.008)
        d=U(d,ell(p,(0,.112,1.312),(.055,.013,.034)),.014)      # closes the shirt under the back of the collar
        n_=np.stack([p[...,0],(p[...,1]-.041)*.96,(z-1.320-.16*(p[...,1]-.03))],-1); rr=np.hypot(n_[...,0],n_[...,1]); an=np.arctan2(n_[...,1],n_[...,0]); hi=c.get('collar',.0075)
        rib=.0009*np.sin(an*46) if hi>.009 else 0
        return U(d,np.hypot((rr-.0675)*1.05,np.maximum(np.abs(n_[...,2])-(hi*1.1),0))-.0068+rib,.004)
    def legs(p):
        q=ab(p); z=p[...,2]; h,k,a=[np.array(B[x][0],float) for x in('thigh.L','shin.L','foot.L')]; d=ell(p,(0,.02,.90),(.124*w,.088*w,.085))
        d=U(d,cap(q,h,k,.066*w,.053*w**.5),.03); d=U(d,cap(q,k,a+[0,.004,0],.053*w**.5,.0545),.015)
        d=d+folds(p,q,.0055,[(.50,.055,None,75),(.13,.050,None,105),(.80,.05,.07,60)]); d=np.maximum(d,.058-z); d=S(d,cap(q,a+[0,.004,-.06],a+[0,.004,.0],.049,.046),.002)
        return np.where(np.abs(z-.082)<.0018,d+.0012,d)
    def shoes(p):
        q=ab(p); up=ell(q,(.095,-.050,.048),(.041,.100,.040)); up=U(up,ell(q,(.092,.028,.070),(.040,.050,.055)),.025); up=U(up,ell(q,(.095,-.105,.040),(.040,.045,.032)),.02); up=np.maximum(up,.016-p[...,2])
        lace=ell(q,(.0945,-.045,.090),(.019,.045,.012)); up=U(up,lace-.0012*np.sin(q[...,1]*330),.004); sole=np.maximum(np.maximum(ell(np.stack([q[...,0],q[...,1],0*q[...,2]],-1),(.095,-.042,0),(.0465,.118,1)),-p[...,2]),p[...,2]-.024); return np.minimum(up,sole)
    def arms(p):
        q=ab(p); d=cap(q,A[0],A[1],.0385,.033); d=U(d,ell(q,(A[0]+A[1])/2+[0,-.006,0],(.036,.036,.07)),.02); d=U(d,cap(q,A[1],A[1]*.55+A[2]*.45,.0345,.031),.012); d=U(d,cap(q,A[1]*.55+A[2]*.45,A[2],.031,.0215),.012)
        ax_=(hb-A[2])/np.linalg.norm(hb-A[2]); sd=np.array([0,-1.,-.1]); sd-=ax_*(sd@ax_); sd/=np.linalg.norm(sd); inn=np.cross(ax_,sd); inn*=-np.sign(inn[0]); o=A[2]
        palm=cap(q,o+ax_*.022-sd*.012,o+ax_*.060-sd*.015,.0150,.0125); palm=U(palm,cap(q,o+ax_*.022+sd*.012,o+ax_*.062+sd*.015,.0165,.0125),.016); palm=U(palm,sph(q,o+ax_*.030+sd*.016+inn*.008,.0125),.010); d=U(d,palm,.018)
        for i,ln in enumerate((.058,.066,.062,.048)):
            b_=o+ax_*(.068-.003*abs(i-1))+sd*(.0245-.0163*i); m=b_+ax_*ln*.46+inn*.005; k2=m+ax_*ln*.30+inn*.010; e_=k2+ax_*ln*.18+inn*.012
            fi=U(cap(q,b_,m,.0092,.0083),cap(q,m,k2,.0083,.0075),.003); fi=U(fi,cap(q,k2,e_,.0075,.0066),.003); fi=U(fi,sph(q,m-inn*.001,.0088),.004); d=U(d,fi,.0045)
        b_=o+ax_*.018+sd*.022+inn*.004; m=b_+ax_*.026+sd*.020+inn*.008; e_=m+ax_*.028+sd*.006+inn*.006; d=U(d,U(cap(q,b_,m,.0120,.0098),cap(q,m,e_,.0098,.0076),.004),.009)
        return np.maximum(d,-((q-e)@ax1+.030) if not full else -((q-A[2])@ax2+(.030 if not robe else .055)))
    X=s+.21; parts=[]; ex=.10*(w-1)+.10*robe
    for nm,fn,lo,hi,h,m in(('Top',top,(-X,-.15-ex-.13*bel,min(.76,hem-.02)),(X,.18+ex,1.36),.0046 if robe else (.0034 if c.get('topcol') else .0044),c['mtop']),('Legs',legs,(-.24,-.15,.05),(.24,.18,1.0),.0068,c['mleg']),('Shoes',shoes,(-.16,-.19,-.004),(.16,.11,.14),.0045,c['mshoe']),('Arms',arms,(-X,-.10,.62),(X,.10,1.3),.0040,skin_mat(name+'_ArmSkin',True))):
        v,f=mesh_sdf(fn,lo,hi,h); q=np.c_[np.abs(v[:,0]),v[:,1:]]; base=np.array({'Top':c['ctop'],'Legs':c['cleg'],'Shoes':c['cshoe'],'Arms':c['skin']}[nm],float); col=np.tile(base,(len(v),1))
        def mix(k,t): k=np.clip(k,0,1); col[:]=col*(1-k[:,None])+np.array(t)*k[:,None]
        if nm=='Top':
            if c.get('topcol'): c['topcol'](v,q,mix)
            trim=c.get('ctrim'); nk=(np.hypot(v[:,0],v[:,1]-.041)<.083)&(v[:,2]>1.295)
            if trim: mix(nk*1.,trim); mix((v[:,2]<hem+.020)*(q[:,0]<s+.04)*1.,trim) if c.get('trimhem') else None; mix(((q-A[2])@ax2>-.036)*(q[:,0]>s+.05)*1.,trim) if full else mix(((q-e)@ax1>-.016)*(q[:,0]>s-.02)*1.,trim)
        if nm=='Legs': mix((v[:,2]<.082)*.5,base*1.5); mix(np.exp(-((v[:,2]-.50)/.09)**2)*(v[:,1]<0)*.35,base*1.6)
        if nm=='Shoes': mix((v[:,2]<.0245)*1.,c.get('csole',(.62,.58,.52))); mix((ell(q,(.0945,-.045,.090),(.021,.047,.014))<0)*1.,c.get('clace',(.7,.68,.62)))
        if nm=='Arms': kn=v[:,2]<.80; mix(kn*.28,c['blush'])
        o=mkobj(f'{name}_{nm}',v,f,m,col); weight(o,v,B,nm); parts.append(o)
    return parts
def weight(o,v,B,nm):
    use={'Top':['hips','spine','chest','uparm.L','uparm.R','forearm.L','forearm.R'],'Legs':['hips','thigh.L','thigh.R','shin.L','shin.R'],'Shoes':['foot.L','foot.R'],'Arms':['uparm.L','uparm.R','forearm.L','forearm.R','hand.L','hand.R']}[nm]
    D=[]
    for b in use:
        h,t=B[b][0],B[b][1]; h=np.array(h,float); t=np.array(t,float)
        if b.startswith('uparm') and nm=='Top': h=h+(t-h)*.10
        d=cap(v,h,t,0)
        if b in('spine','chest') : d=np.maximum(d-.085,0)
        if b=='hips': d=np.maximum(d-(.085 if nm=='Top' else .06),0)
        if nm=='Top' and b.startswith('uparm'): d=np.maximum(d-.028,0)
        if b[-2:]=='.L': d=np.where(v[:,0]<-.002,9,d)
        if b[-2:]=='.R': d=np.where(v[:,0]>.002,9,d)
        D.append(d)
    if nm=='Top' and v[:,2].min()<.7: low_=(v[:,2]<.86)&(np.abs(v[:,0])<.235); D=[np.where(low_,0 if b=='hips' else 9,d) for b,d in zip(use,D)]
    W=np.exp(-(np.array(D)/.022)**1.5)+1e-9*(np.array(D)==np.min(D,0)); W/=W.sum(0)
    for b,w in zip(use,W):
        g=o.vertex_groups.new(name=b); q=np.round(w*40).astype(int)
        for lv in range(1,41):
            i=np.flatnonzero(q==lv)
            if len(i): g.add(i.tolist(),lv/40,'REPLACE')
# ---------- assemble ----------
class Char: pass
_t=(1+5**.5)/2; ICO=[(-1,_t,0),(1,_t,0),(-1,-_t,0),(1,-_t,0),(0,-1,_t),(0,1,_t),(0,-1,-_t),(0,1,-_t),(_t,0,-1),(_t,0,1),(-_t,0,-1),(-_t,0,1)]; ICO=[tuple(q/1.9 for q in p) for p in ICO]
ICOF=[(0,11,5),(0,5,1),(0,1,7),(0,7,10),(0,10,11),(1,5,9),(5,11,4),(11,10,2),(10,7,6),(7,1,8),(3,9,4),(3,4,2),(3,2,6),(3,6,8),(3,8,9),(4,9,5),(2,4,11),(6,2,10),(8,6,7),(9,8,1)]
def build(name,c,seed=1):
    rng=np.random.default_rng(seed); col=bpy.data.collections.new(name); bpy.context.scene.collection.children.link(col)
    lc=bpy.context.view_layer.layer_collection.children[name]; bpy.context.view_layer.active_layer_collection=lc
    c.setdefault('er',.0290); c=dict(c); c['er']*=1.13; c['hs']=c.get('hs',1.)*1.24; c['zmin']=-.176; ER=c['er']; B=bones(c); arm=bpy.data.armatures.new(name+'_Rig'); rig=bpy.data.objects.new(name+'_Rig',arm); col.objects.link(rig)
    bpy.context.view_layer.objects.active=rig; bpy.ops.object.mode_set(mode='EDIT')
    for b,(h,t,p) in B.items():
        e=arm.edit_bones.new(b); e.head=h; e.tail=t; e.roll=0
        if p: e.parent=arm.edit_bones[p]
    # align rolls so local X = world X (simple FK angles)
    for e in arm.edit_bones: e.align_roll(Vector((0,-1,0)) if abs(e.vector.normalized().y)<.9 else Vector((0,0,1)))
    bpy.ops.object.mode_set(mode='OBJECT')
    for b in rig.pose.bones: b.rotation_mode='XYZ'
    parts=build_body(name,c,B)
    for o in parts: o.parent=rig; m=o.modifiers.new('Rig','ARMATURE'); m.object=rig
    HC=Vector((0,-.014,1.505)); hs=c.get('hs',1.); head,v,f=build_head(name,c); smat=skin_mat(name+'_Lid',False,[c['skin'][0]*.80,c['skin'][1]*.72,c['skin'][2]*.72])
    nr=normals(head); hm=c['mhair']
    from mathutils.bvhtree import BVHTree
    bv=BVHTree.FromPolygons(v.tolist(),f.tolist()); hd=bpy.data.objects.new(name+'_HeadCtl',None); col.objects.link(hd)
    kids=[head]; C=Char(); C.name=name; C.rig=rig; C.head=head; C.hd=hd; C.c=c; C.nose=c['nose']; C.log=[(0,c['nose'],'start')]
    # scalp cap under the strands so no skin shows through
    fr={'curly':.079,'long':.081,'bun':.083,'ring':'bald','swept':.085,'crop':.081}[c['hair']]; hl=hairline(v,fr); m=(hl>(.009 if c['hair'] in('swept','ring','crop','bun') else 0))&(v[:,2]>-.06)&~((np.abs(v[:,0])>.0955)&(v[:,2]<.031)); ff=f[m[f].all(1)]
    cap_=mkobj(name+'_Scalp',v+nr*.0022,ff,pmat(name+'_ScalpM',[x*.6 for x in hm['base']],1.,Specular_IOR_Level=0.)); kids.append(cap_)
    if c['hair']=='curly': h_=curly(name+'_Hair',v,nr,hm,rng)
    elif c['hair']=='long': h_=flowing(name+'_Hair',v,nr,hm,rng,c)
    else:
        r_,n_=roots(v,nr,{'bun':21000,'ring':8000,'swept':19000,'crop':12000}[c['hair']],rng,fr); r_,n_=(r_,n_)
        tan=lambda D:(lambda p,n:(D(p)-n*(D(p)*n).sum(1)[:,None])+n*.12)
        def hug(p,amt=.9): e_=ell(p,(0,.014,.034),(.0970,.1110,.1010)); g_=(p-[0,.014,.034]); g_/=L(g_)[:,None]; return -g_*np.clip(e_-.004,-.02,.02)[:,None]*13*amt
        if c['hair']=='bun': Bc=np.array([0,.116,.076]); h_=combed(name+'_Hair',r_,n_,hm,rng,tan(lambda p:Bc-p),L(r_-Bc)*1.12,k=16,grav=0,cl=.30,rad=.00052,proj=.011,hug=lambda p:(Bc-p)/L(Bc-p)[:,None]*.5)
        elif c['hair']=='ring': h_=combed(name+'_Hair',r_,n_,hm,rng,lambda p,n:n*.5+np.array([0,.5,-.35]),.030,k=9,curl=1.2,rad=.0006)
        elif c['hair']=='swept': h_=combed(name+'_Hair',r_,n_,hm,rng,lambda p,n:n*.55+np.array([0,.8,.15]),.070,k=14,curl=1.6,rad=.0005,hug=lambda p:hug(p,.25),cl=.55)
        else: h_=combed(name+'_Hair',r_,n_,hm,rng,lambda p,n:n*.45+np.array([.45,.35,-.25]),.030,k=9,rad=.0006)
    kids.append(h_)
    C.brow=[];C.eye=[];C.up=[];C.lo=[]
    im=iris_mat(name+'_Eye',c['iris'],ER); pk=skin_mat(name+'_Caruncle',False,(.55,.16,.13))
    for sg in(1,-1):
        o=brow(f'{name}_Brow{sg}',sg,hm,rng,c['brow'],bv); C.brow.append(o); kids.append(o)
        bpy.ops.mesh.primitive_uv_sphere_add(radius=ER,segments=48,ring_count=32); e=bpy.context.object; e.name=f'{name}_Eye{sg}'
        for vv in e.data.vertices:   # corneal bulge catches the key light
            k=max(0,(-vv.co.y/ER-.86)/.14); vv.co*=1+.055*k*k*(3-2*k)
        e.data.shade_smooth(); e.data.materials.append(im)
        ec=Vector((sg*EYE[0],EYE[1],EYE[2])); e.location=ec; C.eye.append(e); kids.append(e)
        for u,ls in((True,C.up),(False,C.lo)):
            l=lid(f'{name}_Lid{"U" if u else "D"}{sg}',sg,smat,u,ER+.0012); l.location=ec; ls.append(l); kids.append(l)
            if u: la=lashes(f'{name}_Lash{sg}',hm,c.get('lash',.45),ER+.0020); la.parent=l
        cv=mkobj(f'{name}_Caruncle{sg}',np.array([(x*.0045,y*.003,z*.0032) for x,y,z in ICO]),np.array(ICOF),pk); cv.modifiers.new('s','SUBSURF').render_levels=2; cv.location=ec+Vector((-sg*ER*.93,-ER*.36,-.0015)); kids.append(cv)
    if c.get('extras'): kids+=c['extras'](name,v,nr,rng,hm,C)
    # mouth interior
    tm=pmat(name+'_Teeth',(.80,.76,.68),.25); gm=pmat(name+'_Tongue',(.45,.12,.11),.4)
    def arc(nm,z,h,mat,yo):
        t=np.linspace(-.92,.92,25); vs=[];fs=[]
        for a in t:
            for r,zz in((.0215,z),(.0215,z-h),(.016,z-h),(.016,z)): vs.append((math.sin(a)*r*1.02,yo-math.cos(a)*r,zz))
        for i in range(24):
            for j in range(4): fs.append((i*4+j,i*4+(j+1)%4,i*4+4+(j+1)%4,i*4+4+j))
        o=mkobj(nm,np.array(vs),np.array(fs),mat); kids.append(o); return o
    arc(name+'_TeethUp',MZ+.0085,.0125,tm,-.0745); C.tl=arc(name+'_TeethLow',MZ-.004,.008,tm,-.069)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=1); tg=bpy.context.object; tg.name=name+'_Tongue'; tg.scale=(.017,.022,.006); tg.location=(0,-.070,MZ-.011); tg.data.shade_smooth(); tg.data.materials.append(gm); kids.append(tg); C.tg=tg
    for k in kids:
        if k.name in lc.collection.objects or True: k.parent=hd
    hd.parent=rig; hd.parent_type='BONE'; hd.parent_bone='head'; bpy.context.view_layer.update()
    pb=rig.pose.bones['head']; M=rig.matrix_world@pb.matrix@Matrix.Translation((0,pb.length,0)); hd.matrix_parent_inverse=M.inverted(); hd.location=HC; hd.scale=(hs,)*3
    # living neck: its base is held by the chest, its top follows the head, so it bends and twists instead of swinging like a stick
    nb_=bpy.data.objects.new(name+'_NeckBase',None); col.objects.link(nb_); nb_.empty_display_size=.03; nb_.parent=rig; nb_.parent_type='BONE'; nb_.parent_bone='chest'; bpy.context.view_layer.update()
    pc=rig.pose.bones['chest']; Mc=rig.matrix_world@pc.matrix@Matrix.Translation((0,pc.length,0)); nb_.matrix_parent_inverse=Mc.inverted(); nb_.location=(0,.03,1.30); bpy.context.view_layer.update()
    vv=np.empty(len(head.data.vertices)*3,np.float32); head.data.vertices.foreach_get('co',vv); vv=vv.reshape(-1,3); wt=np.maximum(ss(-.075,-.150,vv[:,2])*ss(-.062,-.018,vv[:,1]),ss(-.045,-.140,vv[:,2])*ss(.0,.045,vv[:,1]))
    g_=head.vertex_groups.new(name='NeckBase'); qz=np.round(wt*50).astype(int)
    for lv in range(1,51):
        i_=np.flatnonzero(qz==lv)
        if len(i_): g_.add(i_.tolist(),lv/50,'REPLACE')
    hk=head.modifiers.new('LivingNeck','HOOK'); hk.object=nb_; hk.vertex_group='NeckBase'; hk.falloff_type='NONE'; hk.matrix_inverse=nb_.matrix_world.inverted()@head.matrix_world; hk.center=(0,0,0)
    # nose control: rig["nose_length_m"] drives the shape key directly in metres
    rig['nose_length_m']=float(c['nose']); rig.keyframe_insert('["nose_length_m"]',frame=0); rig.id_properties_ui('nose_length_m').update(min=.02,max=6.,description='Nose length in metres. One lie = +0.05')
    for kn,ex in(('nose_grow_m',f'max(0,n/{hs}-{c["nose"]})'),('nose_shrink_m',f'max(0,{c["nose"]}-n/{hs})')):
        dr=head.data.shape_keys.key_blocks[kn].driver_add('value').driver; dr.type='SCRIPTED'; vr=dr.variables.new(); vr.name='n'; vr.targets[0].id=rig; vr.targets[0].data_path='["nose_length_m"]'; dr.expression=ex
    C.face0(0) if hasattr(C,'face0') else None
    return C
# ---------- animation API ----------
def K(C,key,fr,val):
    k=C.head.data.shape_keys.key_blocks[key]; k.value=val; k.keyframe_insert('value',frame=fr)
    if key=='jaw_open':
        for o,b in((C.tl,(0,0,0)),(C.tg,(0,-.070,MZ-.011))):
            o.location=(b[0],b[1]+.012*val,b[2]-.024*val); o.keyframe_insert('location',frame=fr)
def bone(C,b,fr,rot=None,loc=None):
    if b=='head' and rot is not None:      # a head turn is shared with the neck, as in a real body
        q=C.rig.pose.bones['neck']; q.rotation_euler=[math.radians(a*k) for a,k in zip(rot,(.34,.38,.30))]; q.keyframe_insert('rotation_euler',frame=fr); rot=[a*k for a,k in zip(rot,(.66,.62,.70))]
    p=C.rig.pose.bones[b]
    if rot is not None: p.rotation_euler=[math.radians(a) for a in rot]; p.keyframe_insert('rotation_euler',frame=fr)
    if loc is not None: p.location=loc; p.keyframe_insert('location',frame=fr)
def lids(C,fr,op=1.,low=0.):
    """op: 1 normal, 0 closed, 1.4 wide; low: lower-lid raise"""
    for o in C.up: o.rotation_euler=(math.radians(-(28*op-7)),0,0); o.keyframe_insert('rotation_euler',frame=fr)
    for o in C.lo: o.rotation_euler=(math.radians(21-15*low if op>.05 else 11),0,0); o.keyframe_insert('rotation_euler',frame=fr)
def look(C,fr,yaw,pitch,cross=0):
    for i,o in enumerate(C.eye): o.rotation_euler=(math.radians(pitch),0,math.radians(yaw+(-cross if i==0 else cross))); o.keyframe_insert('rotation_euler',frame=fr)
def brows(C,fr,up=0,tilt=0,one=0):
    for i,o in enumerate(C.brow):
        g=1 if i==0 else -1; base=(g*.036,-.09,.05); u=up+(one if i==0 else 0)
        o.location=(base[0],base[1]+.003*max(u,0),base[2]+.010*u); o.rotation_euler=(0,math.radians(-g*tilt),0); o.keyframe_insert('location',frame=fr); o.keyframe_insert('rotation_euler',frame=fr); K(C,'browL_up' if i==0 else 'browR_up',fr,max(-1,min(1,u*.75)))
    K(C,'brow_knit',fr,max(0,min(1,tilt/9)))
def blink(C,fr,op=1.,low=0.):
    lids(C,fr-2,op,low); lids(C,fr,0,low); lids(C,fr+1,0,low); lids(C,fr+4,op,low)
def tell_lie(C,fr,dur=16,n=1):
    """THE nose rule: exactly +0.05 m per lie, with a small overshoot that settles."""
    a=C.nose; b=round(a+LIE*n,4); sc=C.rig.scale.x      # taller and shorter townsfolk also grow by 5 real centimetres
    for t,x in((0,a),(dur*.55,b+.008),(dur*.8,b-.002),(dur,b)): C.rig['nose_length_m']=float(x)/sc; C.rig.keyframe_insert('["nose_length_m"]',frame=fr+t)
    for t,x in((0,0),(dur*.3,1),(dur*.65,.35),(dur+2,0)): K(C,'nose_pulse',fr+t,x)
    for t,x in((0,0),(dur*.25,1),(dur,.25),(dur+20,0)): K(C,'nostril_flare',fr+t,x)
    C.nose=b; C.log.append((fr,b,'lie'))
def medicine(C,fr,dur=48,original=.03):
    for t,x in((0,C.nose),(dur*.85,original-.003),(dur,original)): C.rig['nose_length_m']=float(x); C.rig.keyframe_insert('["nose_length_m"]',frame=fr+t)
    C.nose=original; C.log.append((fr,original,'medicine'))
def long_nose(C,length,thick=.6,droop=0.,bend=0.):
    C.rig['nose_length_m']=float(length); C.rig.keyframe_insert('["nose_length_m"]',frame=0); C.nose=length; C.log=[(0,length,'start')]
    k=C.head.data.shape_keys.key_blocks; k['nose_thick'].value=thick; k['nose_droop_m'].value=droop; k['nose_bend_m'].value=bend
def child(o,mat=None): return o
def moustache(name,v,nr,rng,mat,n,ln,out=.9,drop=.5,w=.036):
    ax=np.abs(v[:,0]); m=(ax<w)&(v[:,2]>MZ+.0135)&(v[:,2]<MZ+.027)&(v[:,1]<-.098)&(v[:,1]>-.128); R0,N0=facial(v,nr,rng,n,m); return combed(name,R0,N0,mat,rng,lambda p,nn:nn*.35+np.c_[np.sign(p[:,0])*out,0*p[:,0]-.1,0*p[:,0]-drop],ln*np.interp(np.abs(R0[:,0]),[0,w],[.8,1.1]),k=9,rad=.00046,grav=.15,cl=.38)
def beard(name,v,nr,rng,mat,n,ln):
    ax=np.abs(v[:,0]); j=np.interp(ax,[0,.030,.05,.085],[MZ-.022,MZ-.016,MZ+.005,-.005]); m=(v[:,2]<j)&(v[:,2]>-.150)&(v[:,1]<.0)&(ax<.097)&((v[:,2]>-.128)|(v[:,1]<-.045)); R0,N0=facial(v,nr,rng,n,m); fr_=np.interp(np.abs(R0[:,0]),[0,.05,.09],[1.,.62,.16])
    return combed(name,R0,N0,mat,rng,lambda p,nn:nn*.55+np.array([0,-.15,-.75]),ln*fr_,k=14,rad=.00048,grav=.5,curl=1.4,cl=.42 if ln>.08 else .12)
def x_old(n,v,nr,rng,hm,C): return [beard(n+'_Beard',v,nr,rng,hm,15000,.150),moustache(n+'_Tache',v,nr,rng,hm,2800,.050,.55,.8)]
def x_johnny(n,v,nr,rng,hm,C): return [moustache(n+'_Tache',v,nr,rng,hm,4200,.036,.75,.65,.040)]
def x_boss(n,v,nr,rng,hm,C):
    from town import lathe; felt=pmat(n+'_Felt',(.014,.012,.014),.8,.3,400,Sheen_Weight=.12); band=pmat(n+'_Band',(.20,.025,.02),.5)
    pr=[(.001,.108),(.045,.104),(.082,.086),(.101,.055),(.106,.020),(.108,.0),(.122,-.004),(.140,.004),(.149,.016),(.151,.013),(.141,-.002),(.122,-.010),(.104,-.008)]
    h=lathe(n+'_Bowler',(0,.012,.088),[(a*.94,b*.96) for a,b in pr],felt,80); h.scale=(1,1.16,1.); h.rotation_euler=(math.radians(-7),0,0); b_=lathe(n+'_HatBand',(0,.012,.088),[(.1020,.001),(.1040,.003),(.1020,.025),(.1000,.026)],band); b_.scale=h.scale; b_.rotation_euler=h.rotation_euler
    return [h,b_,moustache(n+'_Tache',v,nr,rng,hm,1700,.030,1.,.10,.034)]
def c_johnny(v,q,mix):   # checked shirt + braces
    x,z=v[:,0],v[:,2]; ck=lambda u:(np.sin(u*2*math.pi/.050)>0).astype(float); mix(ck(x+.0125)*.45,(.55,.45,.33)); mix(ck(z)*.40,(.10,.018,.016)); mix((np.abs(q[:,0]-.082-.03*(z-1.2))<.013)*(v[:,2]>.9)*1.,(.055,.035,.022)); mix((np.abs(x)<.002)*(v[:,1]<0)*.8,(.05,.01,.01))
def c_boss(v,q,mix):     # suit: shirt front, tie, lapels, buttons, watch chain
    x,y,z=v[:,0],v[:,1],v[:,2]; f=y<.02; V=np.interp(z,[1.02,1.06,1.31],[0,.004,.062]); mix(ss(.0022,-.0022,q[:,0]-V-.026)*(z>1.06)*f,(.030,.032,.045)); mix(ss(.0022,-.0022,q[:,0]-V)*f*(z>1.03),(.70,.67,.61)); tw=np.interp(z,[1.05,1.27,1.285,1.31],[.017,.010,.016,.013]); mix(ss(.0020,-.0020,q[:,0]-tw)*f*(z>1.05)*1.,(.33,.03,.025)); mix((np.abs(x)<.0018)*(z<1.03)*f*.8,(.004,.004,.006))
    for zz in(.94,.99): mix((np.hypot(x-.012,z-zz)<.0075)*f*1.,(.45,.30,.09))
    mix((np.abs(z-(1.005-.022*np.sin(np.clip((x-.012)/.085,0,1)*math.pi)))<.0028)*(x>.012)*(x<.097)*f*1.,(.70,.45,.10))
def c_old(v,q,mix):      # wrap robe with sash
    x,z=v[:,0],v[:,2]; f=v[:,1]<.03; ed=np.interp(z,[.3,1.0,1.31],[.03,.0,-.055]); mix((np.abs(x-ed)<.012)*f*(z<1.30)*1.,(.33,.22,.10)); bl=(np.abs(z-1.0)<.030)*(q[:,0]<.172); mix(bl*1.,(.20,.085,.035)); mix(bl*(np.sin(z*900)>0)*.35,(.08,.03,.015)); mix((z<.30)*.35,(.02,.016,.012))
def c_jenny(v,q,mix):    # blouse under a dungaree bib
    x,z=v[:,0],v[:,2]; f=v[:,1]<.0; den=(.055,.105,.20); mix((q[:,0]<.092)*(z<1.175)*f*1.,den); mix((z<.985)*(q[:,0]<.155)*1.,den); mix((np.abs(q[:,0]-.068)<.014)*(z>=1.165)*(z<1.312)*1.,den); mix((np.hypot(q[:,0]-.070,z-1.160)<.0085)*f*1.,(.55,.36,.10)); mix((np.abs(z-1.168)<.0016)*(q[:,0]<.092)*f*1.,(.50,.33,.12)); mix((q[:,0]<.045)*(np.abs(z-1.075)<.0018)*f*1.,(.50,.33,.12)); mix((np.abs(q[:,0]-.045)<.0018)*(z<1.075)*(z>1.0)*f*1.,(.50,.33,.12))
def _cast(kind):
    H=hair_mat
    return dict(
 Youness=lambda:dict(skin=(.365,.168,.075),blush=(.43,.13,.06),lipcol=(.36,.115,.085),lip=1.14,jaw=.90,cheek=.88,neck=.98,chin=1.08,hollow=.7,male=1,nose=.085,nr=.0172,stache=.26,er=.0288,sh=.158,w=1.,sleeve='tee',hair='curly',iris=(.050,.022,.009),brow=.0125,ctop=(.012,.018,.075),ctrim=(.009,.013,.052),cleg=(.050,.056,.070),cshoe=(.60,.58,.54),
  mhair=H('Y_Hair',(.017,.011,.008),.50),mtop=cloth_mat('Y_Tee','jersey'),mleg=cloth_mat('Y_Jeans','denim'),mshoe=cloth_mat('Y_Shoe','denim',.6)),
 Mia=lambda:dict(skin=(.50,.265,.150),blush=(.60,.18,.11),lipcol=(.50,.105,.10),lip=1.08,jaw=.86,cheek=1.05,neck=.84,chin=.86,hollow=.2,mole=(.036,-.050),nose=.075,nr=.0148,er=.0308,sh=.138,w=.88,bust=1,sleeve='full',hair='long',lash=1.,iris=(.115,.050,.016),brow=.0070,hs=.97,collar=.013,ctop=(.62,.27,.035),ctrim=(.50,.20,.025),trimhem=1,cleg=(.030,.075,.075),cshoe=(.22,.05,.035),
  mhair=H('M_Hair',(.066,.025,.011),.38),mtop=cloth_mat('M_Sweater','knit',.95),mleg=cloth_mat('M_Trouser','wool'),mshoe=cloth_mat('M_Shoe','jersey',.5)),
 Johnny=lambda:dict(skin=(.56,.27,.175),blush=(.62,.15,.10),lipcol=(.46,.13,.105),lip=.85,jaw=1.10,cheek=1.12,neck=1.14,chin=1.18,hollow=0,male=1,age=.55,stubble=.22,nose=.085,nr=.0200,er=.0275,sh=.176,w=1.16,belly=1.,sleeve='full',hair='ring',iris=(.055,.11,.14),brow=.0135,hs=1.03,ctop=(.40,.055,.04),cleg=(.10,.072,.045),cshoe=(.09,.045,.022),csole=(.05,.035,.025),clace=(.04,.02,.012),topcol=c_johnny,extras=x_johnny,
  mhair=H('J_Hair',(.13,.075,.042),.5),mtop=cloth_mat('J_Shirt','wool'),mleg=cloth_mat('J_Trouser','wool'),mshoe=cloth_mat('J_Boot','jersey',.45)),
 Jenny=lambda:dict(skin=(.60,.32,.22),blush=(.66,.20,.14),lipcol=(.52,.14,.12),lip=.95,jaw=.92,cheek=.96,neck=.88,chin=.98,hollow=.35,freckles=1,nose=.060,nr=.0152,er=.0296,sh=.143,w=.92,bust=1,sleeve='full',hair='bun',lash=.8,iris=(.06,.13,.07),brow=.0080,hs=.98,ctop=(.62,.55,.42),cleg=(.055,.105,.20),cshoe=(.10,.05,.025),topcol=c_jenny,extras=x_bun,
  mhair=H('Je_Hair',(.24,.070,.022),.40),mtop=cloth_mat('Je_Blouse','wool'),mleg=cloth_mat('Je_Denim','denim'),mshoe=cloth_mat('Je_Boot','jersey',.5)),
 OldMan=lambda:dict(skin=(.42,.22,.125),blush=(.48,.16,.10),lipcol=(.36,.13,.10),lip=.80,jaw=.90,cheek=.86,neck=.86,chin=.95,hollow=1.,male=1,age=1.,nose=.042,nr=.0165,er=.0272,sh=.142,w=.93,sleeve='full',slw=1.12,hem=.16,hair='swept',iris=(.13,.17,.19),brow=.0150,collar=.012,ctop=(.115,.085,.060),ctrim=(.33,.22,.10),cleg=(.05,.04,.03),cshoe=(.10,.06,.03),topcol=c_old,extras=x_old,
  mhair=H('O_Hair',(.62,.60,.56),.45,.25),mtop=cloth_mat('O_Robe','wool',.95),mleg=cloth_mat('O_Leg','wool'),mshoe=cloth_mat('O_Shoe','jersey')),
 Boss=lambda:dict(skin=(.27,.125,.062),blush=(.33,.10,.055),lipcol=(.26,.085,.065),lip=1.02,jaw=1.08,cheek=1.10,neck=1.12,chin=1.10,hollow=.1,male=1,age=.35,nose=.026,nr=.0150,er=.0280,sh=.172,w=1.14,belly=.75,sleeve='full',hair='crop',iris=(.045,.022,.010),brow=.0110,hs=1.02,ctop=(.022,.024,.036),cleg=(.022,.024,.036),cshoe=(.012,.010,.010),csole=(.02,.015,.012),clace=(.012,.010,.010),topcol=c_boss,extras=x_boss,
  mhair=H('B_Hair',(.020,.018,.017),.5),mtop=cloth_mat('B_Suit','wool'),mleg=cloth_mat('B_Trouser','wool'),mshoe=cloth_mat('B_Shoe','jersey',.3)))[kind]()
def x_bun(n,v,nr,rng,hm,C):
    N=5200;k=18; c0=np.array([0,.138,.083]); u=rng.normal(0,1,(N,3)); u/=L(u)[:,None]; ax=np.array([.15,.75,.6]); ax/=np.linalg.norm(ax); P=[]; e1=np.cross(ax,[1,0,0]); e1/=np.linalg.norm(e1); e2=np.cross(ax,e1); th0=rng.uniform(0,6.28,N); hh=rng.uniform(-1,1,N); rr=rng.uniform(.86,1.03,N)
    for i in range(k): th=th0+i/(k-1)*2.0; h=np.clip(hh+.35*np.sin(th*1.5),-1,1); rad=np.sqrt(np.maximum(1-h*h,0))*rr; P.append(c0+.043*(rad[:,None]*(np.cos(th)[:,None]*e1+np.sin(th)[:,None]*e2)+.86*h[:,None]*ax))
    out=[strands(n+'_Bun',np.stack(P,1),.0007,hm,False)]; bpy.ops.mesh.primitive_uv_sphere_add(radius=.035,location=c0); o=bpy.context.object; o.name=n+'_BunCore'; o.data.materials.append(pmat(n+'_BunM',[x*.5 for x in hm['base']],1.)); out.append(o)
    m=(np.abs(v[:,0])>.055)&(np.abs(v[:,0])<.092)&(v[:,1]<-.02)&(hairline(v,.083)>0)&(hairline(v,.083)<.012); R0,N0=facial(v,nr,rng,170,m); out.append(combed(n+'_Wisps',R0,N0,hm,rng,lambda p,nn:nn*.35+np.c_[np.sign(p[:,0])*.12,0*p[:,0]-.10,0*p[:,0]-.9],.085,k=14,rad=.0006,grav=.3,curl=2.2,cl=.6)); return out
CAST={k:(lambda k=k:_cast(k)) for k in('Youness','Mia','Johnny','Jenny','OldMan','Boss')}
YOUNESS=CAST['Youness']; MIA=CAST['Mia']
