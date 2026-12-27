"""Readable script + spoken read-through, generated from script.py"""
import os
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))   # voice models go in ROOT/models (see github.com/thewh1teagle/kokoro-onnx)
import json,numpy as np,soundfile as sf,subprocess
from script import SCENES,START,VOICE
R=ROOT+'/'; info=json.load(open(R+'audio/film_dialogue/lines.json')); N=dict(OldMan='Old man',HatMan='Man with hat',Boss='Town boss',Vendor='Fish seller',Keeper='Shopkeeper'); nm=lambda w:N.get(w,w)
o=['# Youness and the Town of Liars','','**Full film script, about 7 minutes, 9 scenes**','','👃 marks a lie: the nose grows by exactly 5 cm, and the new length is shown.','']; nose=dict(START); y=[]; sr=24000; clock=0
for sid,title,place,items in SCENES:
    o+=[f'## Scene {sid}: {title}','',f'*{place}*','']; y.append(np.zeros(int(sr*1.1)))
    for it in items:
        if it[0]=='*': o+=[f'*{it[2]}*','']; y.append(np.zeros(int(sr*.7))); 
        else:
            i,w,t,l=it
            if l: nose[w]=round(nose[w]+5,1)
            o+=[f'**{nm(w)}:** {t}'+(f'  👃 {nose[w]:g} cm' if l else ''),'']; y+= [sf.read(R+f'audio/film_dialogue/{i}_{w}.wav')[0],np.zeros(int(sr*.45))]
        if it[0]=='*' and 'preview scene' in it[2]: nose['Mia']+=10
open(R+'docs/Film_Script.md','w').write('\n'.join(o)); a=np.concatenate(y); sf.write('/tmp/read.wav',a,sr)
subprocess.check_call(['ffmpeg','-y','-loglevel','error','-i','/tmp/read.wav','-af','loudnorm=I=-16:TP=-1.5','-ar','44100','-b:a','128k',R+'docs/Voice_Read_Through.mp3']); print('%.0f s'%(len(a)/sr))
