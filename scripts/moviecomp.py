"""Puts the film together. python3 moviecomp.py scene SID | film | status"""
import sys,os,json,subprocess,numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
import render_config as RC
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); W,H=RC.RES; FO=RC.OUT_FPS
from comp import clean_edges,VIG,GR
ORDER=['1','preview','2','3','4','5a','5b','5c','5d','6a','6b','7a','7b','8','9']
def font(z,serif=True):
    for p in(['/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf'] if serif else [])+['/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf']:
        if os.path.exists(p): return ImageFont.truetype(p,z)
    return ImageFont.load_default(z)
def sign(text):
    """hanging wooden day sign"""
    w,h=190,66; im=Image.new('RGBA',(w+20,h+70),(0,0,0,0)); d=ImageDraw.Draw(im); [d.line((x,0,x,44),fill=(60,42,26,255),width=3) for x in(44,w-24)]; d.rounded_rectangle((8,40,w+8,40+h),8,fill=(92,56,30,255),outline=(44,26,14,255),width=4); rg=np.random.default_rng(4)
    for y in range(47,38+h,5): d.line((14,y,w+2,y+int(rg.integers(-1,2))),fill=(104+int(rg.integers(-14,12)),64,36,255),width=1)
    d.text((w/2+8,41+h/2),text,font=font(31),fill=(248,218,160,255),anchor='mm',stroke_width=2,stroke_fill=(40,22,10,255)); sh=Image.new('RGBA',im.size,(0,0,0,0)); sh.paste((0,0,0,120),(4,6),im.split()[3].crop((0,0,im.width-4,im.height-6))); return Image.alpha_composite(sh.filter(ImageFilter.GaussianBlur(4)),im)
_s={}
class Scene:
    def __init__(s,sid):
        s.I=json.load(open(f'{ROOT}/scenes/scene_{sid}.json')); s.D=f'{ROOT}/renders/scene_{sid}'; s.plan=json.load(open(s.D+'/plan.json')); s.P={}; s.sid=sid; s.seg=[]
        for i,sh in enumerate(s.I['shots']):    # a day sign stays up for all shots of that day
            if sh['card'] and i and s.I['shots'][i-1]['card']==sh['card']: s.seg[-1][2]=sh['b']
            else: s.seg.append([sh['card'],sh['a'],sh['b']])
        s.keys={sh['name']:sorted(map(int,s.plan[sh['name']]['frames'])) for sh in s.I['shots']}
    def ready(s): return [f"{i['draw']:05d}" for sh in s.I['shots'] for i in s.plan[sh['name']]['frames'].values() if 'box' in i and not os.path.exists(f"{s.D}/actors/{i['draw']:05d}.png")]
    def drawing(s,sh,f):
        ks=s.keys[sh['name']]; k=max([x for x in ks if x<=round(f*10)] or ks[:1]); F=s.plan[sh['name']]['frames']; d=F[str(k)]['draw']
        while not os.path.exists(f'{s.D}/actors/{d:05d}.png'):     # smooth pass not finished yet: use the previous picture
            p=[x for x in ks if x<d]; 
            if not p: raise FileNotFoundError(d)
            d=F[str(p[-1])]['draw']
        return d
    def frame(s,f):
        sh=next(x for x in s.I['shots'] if x['a']<=f<x['b'] or x is s.I['shots'][-1]); n=sh['name']
        if n not in s.P: s.P={n:Image.open(f'{s.D}/plates/{n}.png').convert('RGB')}
        A=np.asarray(Image.open(f'{s.D}/actors/{s.drawing(sh,f):05d}.png').convert('RGBA')); P=s.P[n]
        if P.size!=(A.shape[1],A.shape[0]): P=P.resize((A.shape[1],A.shape[0]),Image.LANCZOS); s.P[n]=P
        P=np.asarray(P).astype(np.float32)
        if sh['full']:
            A=A.astype(np.float32); al=A[...,3:]/255; b=s.plan[n]['frames'][str(s.drawing(sh,f))]['box']; h,w=al.shape[:2]; X=np.arange(w)/w; Y=1-np.arange(h)/h; e=.03; g=lambda u,l,m:(np.clip((u-l)/e,0,1) if l>.004 else 1)*(np.clip((m-u)/e,0,1) if m<.996 else 1); al=al*(np.ones(w)*g(X,b[0],b[1]))[None,:,None]*(np.ones(h)*g(Y,b[2],b[3]))[:,None,None]
        else: A=clean_edges(A.astype(np.float32)); al=A[...,3:]/255
        I=Image.fromarray(np.clip(P*(1-al)+A[...,:3]*al,0,255).astype(np.uint8)); w,h=I.size; t=min(1,(f-sh['a'])/max(1,sh['b']-sh['a'])); t=t*t*(3-2*t)*.6+t*.4; p=sh['push']; z=p[0]+(p[1]-p[0])*t; cx=p[2]+((p[4]-p[2])*t if len(p)>4 else 0); cy=p[3]+((p[5]-p[3])*t if len(p)>4 else 0); cw,ch=w/z,h/z; x0,y0=(w-cw)*cx,(h-ch)*cy
        G=np.asarray(I.resize((W,H),Image.LANCZOS,box=(x0,y0,x0+cw,y0+ch))).astype(np.float32); day=s.I['light'] in('day','morning')
        gl=np.asarray(Image.fromarray(np.clip((G-(205 if day else 168))*1.9,0,255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(16))).astype(np.float32)*([1.,.90,.74] if day else [1.0,.66,.36]); G=255-(255-G)*(255-gl*(.28 if day else .5))/255; G=G*(1-(1-VIG)*(.6 if day else 1)); G=G+(np.array([4,1,-3]) if day else np.array([-3,0,7]))*(1-G/255)**3+GR[round(f*10)%6]; G=np.clip(G,0,255).astype(np.uint8)
        c,a,b=next(x for x in s.seg if x[1]<=f<x[2] or x is s.seg[-1])
        if c and c.startswith('DAY'):
            if c not in _s: _s[c]=sign(c)
            q=min(1,(f-a)/9); q=1-(1-q)**3; q2=min(1,max(0,(b-f)/6)); im=Image.fromarray(G).convert('RGBA'); im.alpha_composite(_s[c].rotate(3*np.sin((f-a)*.30)*np.exp(-(f-a)/20),center=(100,0),resample=Image.BICUBIC),(28,0),(0,int(_s[c].height*(1-min(q,q2)))) if min(q,q2)<1 else (0,0)); G=np.asarray(im.convert('RGB'))
        if c=='TITLE': G=title(G,(f-a)/24)
        return G
def title(G,t):
    a=np.clip((t-1.6)/1.2,0,1); 
    if a<=0: return G
    m=Image.new('L',(W,H),0); d=ImageDraw.Draw(m); two=t>5.4; q=np.clip(abs(t-5.4)/.5,0,1)
    if not two: d.text((W/2,H*.36),'YOUNESS',font=font(74),fill=255,anchor='mm'); d.text((W/2,H*.50),'and the Town of Liars',font=font(41),fill=255,anchor='mm')
    else:
        for i,(x,z) in enumerate((('Story by Youness',30),('Animated in Blender',22),('Voices: Kokoro (Apache 2.0)',22),('No noses were harmed.',22))): d.text((W/2,H*.30+i*46+(10 if i else 0)),x,font=font(z),fill=255 if i==0 else 215,anchor='mm')
    m=np.asarray(m).astype(np.float32)[...,None]/255*a*q; return (G*(1-.76*a)*(1-m)+np.array([255,214,150])*m).clip(0,255).astype(np.uint8)
ENC=['-c:v','libx264','-crf','17','-preset','medium','-pix_fmt','yuv420p','-r',str(FO)]
def writer(out): return subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FO),'-i','-',*ENC,out],stdin=subprocess.PIPE)
def nframes(sid): return round((json.load(open(f'{ROOT}/scenes/scene_{sid}.json'))['end']-1)/24*FO)
def video(sid):
    import soundfile as sf
    out=f'{ROOT}/renders/clip_{sid}.mp4'
    if sid=='preview':
        import comp; src=ROOT+'/Youness_and_the_Town_of_Liars_PREVIEW.mp4'; n=round(552/24*FO); ff=writer(out+'.t.mp4'); D=ROOT+'/renders/actors/'; P=json.load(open(ROOT+'/renders/plan.json')); have=sorted(int(x[:5]) for x in os.listdir(D) if 'part' not in x)
        def dr(f):
            nme,a,b=next(x for x in comp.SHOTS if x[1]<=f<x[2]+1); c=[x for x in have if a*10-9<=x<=round(f*10)]; return c[-1] if c else next(x for x in have if x>=a*10)
        comp.drawing=dr
        for k in range(n): ff.stdin.write(comp.frame(1+k*24/FO).tobytes())
        ff.stdin.close(); assert ff.wait()==0; a,_=sf.read(ROOT+'/audio/mix.wav'); a=a[:n*48000//FO]; a[-6000:]*=np.linspace(1,0,6000)[:,None]
    else:
        import moviesound; S=Scene(sid); n=nframes(sid); ff=writer(out+'.t.mp4')
        for k in range(n): ff.stdin.write(S.frame(1+k*24/FO).tobytes())
        ff.stdin.close(); assert ff.wait()==0; a=moviesound.scene_mix(sid)[:n*48000//FO]
    L=n*48000//FO; a=np.pad(a,((0,max(0,L-len(a))),(0,0))); sf.write(f'{ROOT}/renders/clip_{sid}.wav',a.clip(-1,1),48000); os.replace(out+'.t.mp4',out); print('CLIP',sid,n/FO,'s')
HOLD={'s4_04_one':4,'s5a_02_swallow':3}      # pictures held at the end of a shot (others: 2)
def held(sid,n):
    """for every picture of a clip: which picture to show. The last ones of a shot already move towards the next shot's pose, so the last good one is held"""
    import comp
    m=list(range(n)); sh=[(a,b+1,x) for x,a,b in comp.SHOTS] if sid=='preview' else [(x['a'],x['b'],x['name']) for x in json.load(open(f'{ROOT}/scenes/scene_{sid}.json'))['shots']]
    for a,b,x in sh:
        e=min(n,int(np.ceil((b-1)*FO/24-1e-6))); h=HOLD.get(x,2); m[e-h:e]=[e-h-1]*h
    return m
def film(name='Youness_and_the_Town_of_Liars.mp4'):
    import soundfile as sf
    au=[]; out=f'{ROOT}/{name}'; v=ROOT+'/renders/film_silent.mp4'; ff=writer(v+'.t.mp4')
    for x in ORDER:
        a=sf.read(f'{ROOT}/renders/clip_{x}.wav')[0]; n=round(len(a)*FO/48000); m=held(x,n); au.append(a); last=None; r=subprocess.Popen(['ffmpeg','-v','error','-i',f'{ROOT}/renders/clip_{x}.mp4','-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE)
        for k in range(n):
            q=r.stdout.read(W*H*3); assert len(q)==W*H*3,(x,k)
            if m[k]==k: last=q
            ff.stdin.write(last)
        assert not r.stdout.read(1),x; r.wait()
    ff.stdin.close(); assert ff.wait()==0; os.replace(v+'.t.mp4',v)
    au=np.concatenate(au); fd=48000*2; au[-fd:]*=np.linspace(1,0,fd)[:,None]; sf.write(ROOT+'/renders/film.wav',au,48000)
    subprocess.check_call(['ffmpeg','-y','-loglevel','error','-i',v,'-i',ROOT+'/renders/film.wav','-map','0:v','-map','1:a','-c:v','copy','-af','loudnorm=I=-16:TP=-2:LRA=11','-ar','48000','-c:a','aac','-b:a','192k','-movflags','+faststart',out+'.t.mp4']); os.replace(out+'.t.mp4',out); print('FILM',out)
def status():
    T=D=0
    for x in ORDER[:1]+ORDER[2:]:
        try: S=Scene(x)
        except FileNotFoundError: print(x,'not planned'); continue
        t=sum('box' in i for sh in S.plan.values() for i in sh['frames'].values()); m=len(S.ready()); T+=t; D+=t-m; print(f'{x:3s} {t-m}/{t}')
    print('ALL',D,'/',T)
if __name__=='__main__':
    c=sys.argv[1]; video(sys.argv[2]) if c=='scene' else film(*sys.argv[2:]) if c=='film' else status()
