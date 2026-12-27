"""Renders the whole film on one weak computer. Safe to stop at any time; run it again and it continues.
Pass 1 draws 15 pictures per second for every scene (a complete film as early as possible), pass 2 fills in the rest for full 30.
python3 render_film.py [1|2]"""
import subprocess,sys,os,json
D=os.path.dirname(os.path.abspath(__file__)); R=os.path.dirname(D); ORDER=['1','2','3','4','5a','5b','5c','5d','6a','6b','7a','7b','8','9']; ps=sys.argv[1] if len(sys.argv)>1 else '1'; env=dict(os.environ,STEP='2' if ps=='1' else '1')
def run(*a): return subprocess.run([sys.executable,'-u',*a],cwd=D,env=env).returncode
for k in ORDER:
    m=f'{R}/renders/scene_{k}/plan_pass{ps}.done'; clip=f'{R}/renders/scene_{k}/clip_pass{ps}.done'; b=f'{R}/scenes/scene_{k}.blend'
    if os.path.exists(clip): continue
    if not os.path.exists(m) or os.path.getmtime(m)<os.path.getmtime(b): 
        if run('movie.py','plan',k): sys.exit('plan failed '+k)
        open(m,'w').write('ok')
    if run('movie.py','plates',k) or run('movie.py','render',k) or run('moviecomp.py','scene',k): sys.exit('failed '+k)
    open(clip,'w').write('ok'); print('SCENE DONE',k,'pass',ps,flush=True)
if ps=='2' or all(os.path.exists(f'{R}/renders/clip_{x}.mp4') for x in ORDER): run('moviecomp.py','scene','preview'); run('moviecomp.py','film'); print('FILM DONE pass',ps,flush=True)
