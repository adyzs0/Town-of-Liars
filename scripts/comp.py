"""Composite actors over plates, camera push, glow, grade."""
import sys,os,json,numpy as np; from PIL import Image,ImageFilter
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); W,H=960,540
SHOTS=[('S1_wide',1,96),('S2_youness',97,168),('S3_mia_lie1',169,276),('S4_reaction',277,336),('S5_two_shot_lie2',337,468),('S6_mia_truth',469,552)]
PUSH={'S1_wide':(1.0,1.15,.45,.62),'S2_youness':(1.,1.035,.4,.45),'S3_mia_lie1':(1.,1.05,.6,.45),'S4_reaction':(1.,1.06,.5,.42),'S5_two_shot_lie2':(1.,1.05,.5,.42),'S6_mia_truth':(1.,1.05,.55,.42)}
BOX=(.0,1.,.03,.585); _p={}; yy,xx=np.mgrid[0:H,0:W]; VIG=1-.30*(((xx/W-.5)/.72)**2+((yy/H-.5)/.72)**2)[...,None]**1.3; rng=np.random.default_rng(0); GR=[rng.normal(0,1.3,(H,W,1)) for _ in range(6)]
PLAN=json.load(open(f"{ROOT}/renders/plan.json")) if os.path.exists(f"{ROOT}/renders/plan.json") else {}; _n=np.random.default_rng(11); _tex=[]
def drawing(f):
    """which rendered drawing is on screen at film frame f"""
    n,a,b=next(x for x in SHOTS if x[1]<=f<x[2]+1); F=PLAN[n]['frames']; ks=sorted(map(int,F)); k=max([x for x in ks if x<=round(f*10)] or ks[:1])
    return F[str(k)]['draw']
def tex():
    """tileable soft cloud, built once"""
    if not _tex:
        t=0
        for g,w in((6,1.),(12,.55),(24,.28)):
            v=_n.random((g,g)); v=np.tile(v,(3,3)).astype(np.float32); im=Image.fromarray(v).resize((768*3,768*3),Image.BICUBIC); t=t+w*np.asarray(im)[768:1536,768:1536]
        t=(t-t.min())/(t.max()-t.min()); _tex.append(np.clip((t-.42)/.36,0,1))
    return _tex[0]
def steam(P,n,f):
    """rising steam over the soup pots: drawn in 2D between the background and the actors, instead of in 3D"""
    h,w=P.shape[:2]; T=tex()
    for k,(x0,y0,x1,y1) in enumerate(PLAN[n]['steam']):
        X0,X1,Y0,Y1=int(x0*w),int(x1*w),int((1-y1)*h),int((1-y0)*h); xa,xb,ya,yb=max(X0,0),min(X1,w),max(Y0,0),min(Y1,h)
        if xb<=xa or yb<=ya: continue
        u=(np.arange(xa,xb)-X0)/(X1-X0); v=(np.arange(ya,yb)-Y0)/(Y1-Y0); U_,V=np.meshgrid(u,v); g=np.clip(1-np.hypot((U_-.5)*2.,(V-.62)*1.7),0,1)
        t=T[((V*330+f*2.1+k*210)%768).astype(int),((U_*250+26*np.sin(V*5+f*.035+k)+k*300)%768).astype(int)]; al=(t*g*.42)[...,None]; P[ya:yb,xa:xb]=P[ya:yb,xa:xb]*(1-al*.55)+np.array([236,206,176])*al
    return P
def clean_edges(A):
    """the denoiser does not treat alpha, so soft out-of-focus edges can be dotted: median-filter only the half-transparent pixels"""
    from scipy.ndimage import median_filter,maximum_filter
    a=A[...,3]; m=maximum_filter((a>8)&(a<247),3); a2=median_filter(a,3); rough=np.abs(a-a2)>45; m&=maximum_filter(rough,3)
    if m.any():
        B=A.copy(); pm=A[...,:3]*(a/255)[...,None]; pm=np.stack([median_filter(pm[...,i],3) for i in range(3)],-1); B[...,3]=np.where(m,a2,a); B[...,:3]=np.where(m[...,None],pm/np.maximum(a2/255,.02)[...,None],A[...,:3]); A=np.clip(B,0,255)
    return A
def frame(f):
    n,a,b=next(x for x in SHOTS if x[1]<=f<x[2]+1)
    if n not in _p: _p[n]=np.asarray(Image.open(f'{ROOT}/renders/plates/{n}.png').convert('RGB')).astype(np.float32)
    P=_p[n] if n=='S1_wide' else steam(_p[n].copy(),n,f); A=np.asarray(Image.open(f'{ROOT}/renders/actors/{drawing(f):05d}.png').convert('RGBA'))
    if A.shape[:2]!=P.shape[:2]: P=np.asarray(Image.fromarray(np.clip(P,0,255).astype(np.uint8)).resize((A.shape[1],A.shape[0]),Image.LANCZOS)).astype(np.float32)
    A=clean_edges(A.astype(np.float32)); al=A[...,3:]/255
    if n=='S1_wide': h,w=P.shape[:2]; Y=1-np.arange(h)/h; e=.04; al=al*(np.clip((Y-BOX[2])/e,0,1)*np.clip((BOX[3]-Y)/e,0,1))[:,None,None]
    I=Image.fromarray(np.clip(P*(1-al)+A[...,:3]*al,0,255).astype(np.uint8)); w,h=I.size
    t=min(1,(f-a)/max(1,b-a)); t=t*t*(3-2*t)*.6+t*.4; z0,z1,cx,cy=PUSH[n]; z=z0+(z1-z0)*t; cw,ch=w/z,h/z; x0=(w-cw)*cx; y0=(h-ch)*cy
    G=np.asarray(I.resize((W,H),Image.LANCZOS,box=(x0,y0,x0+cw,y0+ch))).astype(np.float32)
    gl=np.asarray(Image.fromarray(np.clip((G-168)*1.9,0,255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(16))).astype(np.float32)*[1.0,.66,.36]
    G=255-(255-G)*(255-gl*.5)/255; G=G*VIG; G=G+np.array([-3,0,7])*(1-G/255)**3+GR[round(f*10)%6]; return np.clip(G,0,255).astype(np.uint8)
if __name__=='__main__':
    for f in map(float,sys.argv[1:]): Image.fromarray(frame(f)).save(f'/tmp/f{round(f*10):05d}.png')
