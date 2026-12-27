"""One command for everything. Safe to stop at any time: run it again and it continues where it stopped.
python3 make_film.py            plan -> backgrounds -> characters -> sound -> MP4
python3 make_film.py --rebuild  also rebuilds the Blender scene from the scripts first (after changing acting or models)"""
import subprocess,sys,os
D=os.path.dirname(os.path.abspath(__file__)); run=lambda *a:subprocess.check_call([sys.executable,*a],cwd=D)
if '--rebuild' in sys.argv: run('film.py','build')
for a in(['plan.py'],['film.py','plates'],['film.py','render'],['audio.py'],['finish.py']): print('==',*a,flush=True); run(*a)
