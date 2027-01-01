"""python tools/mix.py <picture.json from render.mjs> <out.wav> [voice.wav]
Places the cues on the picture's clock, adds the chapter hand-off whooshes, masters to -18 LUFS (effects only) or -14 (with a voice), peak under -1.5 dB.
With a voice track, effects drop 15 dB while it speaks."""
import json, subprocess, sys, wave
from pathlib import Path
import numpy as np, pyloudnorm as pyln
from scipy.signal import butter, sosfilt
from scipy.ndimage import maximum_filter1d, uniform_filter1d
SR=48000; R=Path(__file__).resolve().parent.parent; info=json.loads(Path(sys.argv[1]).read_text()); N=int(round(info['dur']*SR))
def dec(p):
    return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',str(p),'-f','f32le','-ac','2','-ar',str(SR),'-'],capture_output=True,check=True).stdout,np.float32).reshape(-1,2).astype(float)
HP=dict(hat=400,swish=300,tap=200,pluck=120,bloom=80)
def prep(p):
    x=sosfilt(butter(2,HP.get(p.stem,40),'highpass',fs=SR,output='sos'),dec(p),axis=0); x=sosfilt(butter(2,12000,'lowpass',fs=SR,output='sos'),x,axis=0)
    m=np.abs(x).max(1); pk=m.max(); x=x[max(0,np.argmax(m>.03*pk)-96):]/pk; f=min(len(x),2400); x[-f:]*=np.linspace(1,0,f)[:,None]; return x
S={p.stem:prep(p) for p in (R/'audio/sfx').glob('*.mp3')}; buf=np.zeros((N,2))
def place(c):
    x=S[c['s']]; n=c.get('n',0)
    if n: r=2**(n/12); i=np.arange(0,len(x)-1,r); x=np.stack([np.interp(i,np.arange(len(x)),x[:,k]) for k in (0,1)],1)
    off=int(np.argmax(np.abs(x).max(1))) if c.get('at')=='peak' else len(x) if c.get('at')=='end' else 0
    s=int(c['t']*SR)-off
    if s<0: x=x[-s:]; s=0
    e=min(N,s+len(x))
    if e>s: buf[s:e]+=x[:e-s]*10**(c.get('g',-14)/20)
cues=info['cues']+[dict(t=c['start'],s='whoosh' if i%2 else 'whoosh2',g=-11,at='peak') for i,c in enumerate(info['chapters']) if i]
for c in cues:
    if c['s'] not in S: sys.exit(f"unknown sound {c}")
    place(c)
if len(sys.argv)>3:
    v=dec(sys.argv[3])[:N]; v=np.pad(v,((0,N-len(v)),(0,0))); on=maximum_filter1d((np.abs(v).max(1)>.02).astype(float),int(.5*SR)); g=uniform_filter1d(np.where(on>0,10**(-15/20),1.),int(.12*SR)); buf=buf*g[:,None]+v/np.abs(v).max()*.7
met=pyln.Meter(SR); LU=-14 if len(sys.argv)>3 else -18  # taps alone, with no voice under them, are harsh at -14
for _ in range(4):  # gain, then a look-ahead limiter, until loudness settles
    buf*=10**((LU-met.integrated_loudness(buf))/20); pk=maximum_filter1d(np.abs(buf).max(1),480); g=uniform_filter1d(np.minimum(1,.80/np.maximum(pk,1e-9)),480); buf*=g[:,None]
buf=np.clip(buf,-.84,.84)
with wave.open(sys.argv[2],'wb') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((buf*32767).astype('<i2').tobytes())
print(len(cues),'cues  LUFS %.1f  peak %.1f dB'%(met.integrated_loudness(buf),20*np.log10(np.abs(buf).max())))
