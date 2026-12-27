"""Composite every film frame, add the title card, mix the sound and write the final MP4."""
import sys,os,subprocess,numpy as np; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from PIL import Image,ImageDraw,ImageFont,ImageFilter
from comp import frame,drawing,SHOTS,W,H,ROOT,PLAN
import render_config as RC; FO=RC.OUT_FPS; NF=round(SHOTS[-1][2]/RC.FPS*FO); TITLE=3*FO; OUT=ROOT+'/'+(sys.argv[1] if len(sys.argv)>1 else 'Youness_and_the_Town_of_Liars_PREVIEW.mp4')
missing=[(n,k) for n,_,_ in SHOTS for k,i in PLAN[n]['frames'].items() if not os.path.exists(f'{ROOT}/renders/actors/{i["draw"]:05d}.png')]
if missing: sys.exit(f'{len(missing)} drawings are not rendered yet. Run: python3 film.py render')
if not os.path.exists(ROOT+'/audio/mix.wav'): subprocess.check_call([sys.executable,os.path.dirname(os.path.abspath(__file__))+'/audio.py'])
ff=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FO),'-i','-','-i',ROOT+'/audio/mix.wav','-map','0:v','-map','1:a','-af','loudnorm=I=-16:TP=-1.5:LRA=11','-ar','48000','-c:v','libx264','-crf','17','-preset','slow','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-shortest','-movflags','+faststart',OUT+'.part.mp4'],stdin=subprocess.PIPE)
for k in range(NF):
    g=frame(1+k*RC.FPS/FO).astype(np.float32)
    if k<12: g*=(k+1)/12
    ff.stdin.write(g.clip(0,255).astype(np.uint8).tobytes())
bg=Image.fromarray(frame(SHOTS[0][2])).filter(ImageFilter.GaussianBlur(9)); b=np.asarray(bg).astype(np.float32)*.42
def font(sz):
    for p in('/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf','DejaVuSerif-Bold.ttf'):
        try: return ImageFont.truetype(p,sz)
        except OSError: pass
    return ImageFont.load_default(sz)
t=Image.new('L',(W,H),0); d=ImageDraw.Draw(t); d.text((W/2,H/2-62),'YOUNESS',font=font(66),fill=255,anchor='mm'); d.text((W/2,H/2+4),'and the Town of Liars',font=font(38),fill=255,anchor='mm'); d.text((W/2,H/2+66),'style preview',font=font(19),fill=175,anchor='mm'); ta=np.asarray(t).astype(np.float32)[...,None]/255
for k in range(TITLE):
    a=min(1,k/17); e=min(1,(TITLE-1-k)/20); g=(b*(1-ta*a)+np.array([255,214,150])*ta*a)*e; ff.stdin.write(g.clip(0,255).astype(np.uint8).tobytes())
ff.stdin.close(); assert ff.wait()==0,'ffmpeg failed'; os.replace(OUT+'.part.mp4',OUT); print('DONE',OUT)
