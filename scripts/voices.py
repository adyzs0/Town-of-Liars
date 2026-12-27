"""Free local text-to-speech (Kokoro-82M, Apache-2.0). Replace any WAV in audio/dialogue with your own recording (same name)."""
import os
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))   # voice models go in ROOT/models (see github.com/thewh1teagle/kokoro-onnx)
import soundfile as sf, numpy as np, json
from kokoro_onnx import Kokoro
k=Kokoro(ROOT+'/models/kokoro-v1.0.int8.onnx',ROOT+'/models/voices-v1.0.bin')
LINES=[('y1','am_puck',.95,"Mia... Where are my noodles?"),('m1','af_heart',.98,"Noodles? I have no idea!"),
('y2','am_puck',.85,"Hmm."),('m2','af_heart',.95,"Okay, okay. I had... one bite."),('y3','am_puck',.88,"One."),('m3','af_heart',1.0,"One... bowl?")]
import os; os.makedirs(ROOT+'/audio/dialogue',exist_ok=True); info={}
for n,v,sp,t in LINES:
    a,sr=k.create(t,voice=v,speed=sp,lang='en-us'); e=np.abs(a)>.012; i=np.flatnonzero(e); a=a[max(0,i[0]-600):i[-1]+1800]; a=a/np.abs(a).max()*.8
    sf.write(ROOT+f'/audio/dialogue/{n}.wav',a,sr); info[n]=dict(dur=round(len(a)/sr,3),text=t,voice=v,ph=k.tokenizer.phonemize(t,'en-us')); print(n,info[n])
json.dump(info,open(ROOT+'/audio/dialogue/lines.json','w'),indent=1)
