"""Builds and renders one scene completely (30 drawings per second) and joins it into renders/clip_X.mp4 + .wav
python3 render_one.py SCENE"""
import subprocess,sys,os
D=os.path.dirname(os.path.abspath(__file__)); k=sys.argv[1]; env=dict(os.environ,STEP='1')
for a in(('movie.py','build',k),('movie.py','plan',k),('movie.py','plates',k),('movie.py','render',k),('moviecomp.py','scene',k)):
    print('>>',*a,flush=True); subprocess.run([sys.executable,'-u',*a],cwd=D,env=env,check=True)
