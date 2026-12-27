"""One place for every render decision. Tuned for a 2-core CPU, 8 GB RAM, no graphics card."""
ENGINE='CYCLES'            # EEVEE needs a graphics card; on this machine it falls back to slow software emulation (see OPTIMISATION_REPORT)
RES=(960,540); FPS=24        # FPS is the animation timeline; do not change it, the sound is timed to it
OUT_FPS=30                 # frames per second of the finished video (24 or 30)
SAMPLES_ACTORS=5; SAMPLES_ACTORS_WIDE=10; SAMPLES_PLATE=18   # sampling is ~90% of the time per drawing (measured), about 2 s per sample
SCALE_ACTORS=100; SCALE_WIDE=115; SCALE_PLATE=104            # percent of 960x540
SHOT_OVERRIDE={}                                             # e.g. {'S2_youness':dict(samples=8,scale=104)} for one special shot
NOISE_ACTORS=.06; MIN_SAMPLES=5             # equal to the sample count: no early stopping, which left dotted edges on blurred hair
DENOISE_QUALITY='BALANCED'; DENOISE_PREFILTER='ACCURATE'
import os
STEP=int(os.environ.get('STEP','1'))                     # 1 = a new drawing for every video frame (smooth), 2 = every second one (half the rendering time)
MAX_HOLD=2                 # a drawing may be held for at most 2 steps (4 frames)
HOLD_PX=0.7                # hold only while the main characters shift less than this many pixels (out of 960)
CROP_MARGIN=.05           # border kept round the actors: hair tips plus foreground depth-of-field blur
FAR_LIGHTS=('StreetPt',)   # distant street lights: baked into the background plates, skipped when drawing actors in close-ups
LOWER=('_Legs','_Shoes')   # body parts culled when they are outside the picture

def times(a,b):
    """drawing ids of a shot. id = 10 x position on the 24 fps timeline, so 24 and 30 fps versions share matching drawings"""
    n=int(10**4); return [round((1+k*FPS/OUT_FPS)*10) for k in range(0,n,1) if a<=1+k*FPS/OUT_FPS<b+1-1e-6][::STEP]
