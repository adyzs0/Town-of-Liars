"""Looks for things that pop in or out right before or after a cut, in the finished scene clips: python3 cutqc.py [SCENE ...]"""
import subprocess,sys,os,json,math,numpy as np
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); W,H=240,135; n=0
def clip(p): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',p,'-vf',f'scale={W}:{H}','-pix_fmt','gray','-f','rawvideo','-'],capture_output=True).stdout,np.uint8).reshape(-1,H,W).astype(np.float32)
def pops(x,N=8):
    """[(shot, first, end, [frames that jump])], frame numbers count inside the clip"""
    F=clip(f'{R}/renders/clip_{x}.mp4'); D=np.abs(np.diff(F,axis=0)); B=np.r_[0,D[:,:132,:].reshape(len(D),11,12,20,12).mean((2,4)).max((1,2))]; out=[]
    for s in json.load(open(f'{R}/scenes/scene_{x}.json'))['shots']:
        a=max(0,math.ceil((s['a']-1)*1.25)); b=min(len(F),math.ceil((s['b']-1)*1.25)); mid=B[max(a+1,b-28):b-N]; m=np.median(mid) if len(mid) else 0; mx=mid.max() if len(mid) else 0; s0=B[a+N:a+28]; m0=np.median(s0)
        out.append((s['name'],a,b,[(i,round(float(B[i]))) for i in range(max(a+1,b-N),b) if B[i]>max(14,2.5*m+5)],[(i,round(float(B[i]))) for i in range(a+1,min(b,a+N)) if B[i]>max(14,2.5*m0+5)],round(float(m)),round(float(m0))))
    return out
if __name__=='__main__':
    for x in sys.argv[1:] or['1','2','3','4','5a','5b','5c','5d','6a','6b','7a','7b','8','9']:
        for nme,a,b,e,s,m,m0 in pops(x):
            if e or s: n+=1; print(f'{x:3s}{nme:28s} frames {a}-{b}  before cut {[(i-b,v) for i,v in e]} usual {m}   after cut {[(i-a,v) for i,v in s]} usual {m0}')
    print(n,'shots to look at')
