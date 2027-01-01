"""Builds the full soundtrack from src/timeline.json: edited VO, synthesised SFX and a small groove. python3 scripts/audio.py out.wav [--novo]"""
import json,subprocess,sys,numpy as np
from scipy.signal import butter,sosfilt
from scipy.io import wavfile
SR=48000;rng=np.random.default_rng(7)
T=json.load(open('src/timeline.json'));D=T['duration'];N=int(D*SR)
P={p['id']:p for p in T['vo']['phrases']};at=lambda k:P[k]['at'];end=lambda k:P[k]['at']+(P[k]['out']-P[k]['in'])/P[k]['tempo']
bus={k:np.zeros((N+SR*3,2)) for k in('vo','sfx','mus')}
def put(b,t,x,g=1,pan=0):
    i=int(t*SR);x=np.asarray(x)*g
    if i<0:x=x[-i:];i=0
    if x.ndim==1:x=np.stack([x*np.sqrt((1-pan)/2)*1.414,x*np.sqrt((1+pan)/2)*1.414],1)
    n=min(len(x),len(bus[b])-i);bus[b][i:i+n]+=x[:n]
def f(x,lo=None,hi=None,o=2):
    if lo and hi:s=butter(o,[lo,hi],'band',fs=SR,output='sos')
    elif lo:s=butter(o,lo,'high',fs=SR,output='sos')
    else:s=butter(o,hi,'low',fs=SR,output='sos')
    return sosfilt(s,x)
tt=lambda d:np.arange(int(d*SR))/SR
noise=lambda d:rng.standard_normal(int(d*SR))
ex=lambda d,k:np.exp(-k*tt(d))
def tone(f0,f1,d,k=6):t=tt(d);fr=f0*(f1/f0)**(t/d);return np.sin(2*np.pi*np.cumsum(fr)/SR)*np.exp(-k*t)
# --- voice
sp='voices'
for p in T['vo']['phrases']:
    af=f"atrim={p['in']}:{p['out']},asetpts=PTS-STARTPTS,atempo={p['tempo']},afade=t=in:d=0.012,highpass=f=85,equalizer=f=3200:t=q:w=1.1:g=2.5,acompressor=threshold=-20dB:ratio=3:attack=5:release=90:makeup=2"
    raw=subprocess.run(['ffmpeg','-v','error','-i',T['vo']['files'][str(p['take'])],'-af',af,'-ar',str(SR),'-ac','1','-f','f32le','-'],capture_output=True,check=True).stdout
    x=np.frombuffer(raw,np.float32).astype(float).copy();n=int(.03*SR);x[-n:]*=np.linspace(1,0,n)
    if '--novo' not in sys.argv: put('vo',p['at'],x,p.get('gain',1))
# --- sfx
def slam(w=1):
    x=tone(150,42,.42,9)*1.0;x[:int(.09*SR)]+=f(noise(.09),300,5000)*ex(.09,45)*.8;y=f(noise(.3),1500,9000)*ex(.3,18)*.22;x[:len(y)]+=y;return x*w
def stamp():x=tone(260,90,.16,22);n=f(noise(.05),800,6000)*ex(.05,70);x[:len(n)]+=n*.9;return x
def whoosh(d=.28,lo=400,hi=5000):
    n=noise(d);t=np.linspace(0,1,len(n));e=np.sin(np.pi*t**1.6)**2;return f(n,lo,hi)*e*.5
def pop(f0=420):return tone(f0,f0*2.1,.09,26)
def slurp(d):
    n=f(noise(d),500,3200);t=tt(d);g=np.clip(np.sin(2*np.pi*(19+5*np.sin(t*9))*t),0,1)**1.5
    b=np.zeros(len(t))
    for _ in range(int(d*26)):
        i=rng.integers(0,max(1,len(t)-3000));z=tone(rng.uniform(320,700),rng.uniform(800,1500),.045,50);b[i:i+len(z)]+=z[:len(b)-i]*.5
    e=np.minimum(1,t/.05)*np.minimum(1,(d-t)/.08);return (n*g*.33+b)*e
def chatter(d): # dot-matrix head
    x=np.zeros(int(d*SR));st=.0165
    for i in range(int(d/st)):
        if rng.random()<.16:continue
        c=f(noise(.012),1800,7500)*ex(.012,260)+tone(1150 if i%2 else 980,800,.012,180)*.4;j=int(i*st*SR);x[j:j+len(c)]+=c[:len(x)-j]*(.7+.3*rng.random())
    m=f(noise(d),120,420)*.10;return x*.9+m
def ding(fr=1568):t=tt(.9);return sum(a*np.sin(2*np.pi*fr*h*t)*np.exp(-k*t) for h,a,k in((1,.6,5),(2.01,.25,8),(3.02,.12,12)))
def boing():t=tt(.5);return np.sin(2*np.pi*(190*t+22*np.sin(2*np.pi*7*t)/7*np.exp(-4*t)))*np.exp(-6*t)*.6
def ha(f0): # cartoon giggle syllable
    t=tt(.085);s=sum(np.sin(2*np.pi*f0*h*(t-1.2*t*t))/h for h in range(1,9));return f(s,600,2600)*np.hanning(len(t))+f(noise(.085),1500,5000)*np.hanning(len(t))*.12
def rip():
    d=.34;n=f(noise(d),900,9000);t=tt(d);return n*(.35+.65*(rng.random(len(t)//260+1).repeat(260)[:len(t)]))*np.minimum(1,t/.01)*np.exp(-5*t)
def drip():return tone(900,1700,.07,40)+np.pad(tone(1300,700,.05,60),(int(.02*SR),0))[:int(.07*SR)]*.5
def buzz(d=.34):t=tt(d);return f(np.sign(np.sin(2*np.pi*155*t))*.5+np.sin(2*np.pi*310*t)*.3,90,1400)*np.minimum(1,t/.01)*np.minimum(1,(d-t)/.05)*(.75+.25*np.sin(2*np.pi*29*t))
def squeak(d=.4):t=tt(d);return f(np.sin(2*np.pi*np.cumsum(620+160*np.sin(2*np.pi*5*t)+90*rng.standard_normal(len(t)))/SR),500,3000)*np.sin(np.pi*t/d)*.35+f(noise(d),1200,6000)*np.sin(np.pi*t/d)*.28
put('sfx',0,slam(.5),.5);put('sfx',0,slurp(.34),.5,.2);put('sfx',.14,whoosh(.2),.55,-.4);put('sfx',.38,slam(1),.85,-.2);put('sfx',1.02,slurp(.3),.4,.2);put('sfx',1.42,squeak(),.6,-.4)
put('sfx',at('again'),stamp(),.8,.2);put('sfx',at('again')+.02,pop(520),.35)
for k in('airbnb','lunch'):put('sfx',at(k)-.16,whoosh(.18),.5);put('sfx',at(k)+.04,slam(),.85)
for k in('mei','sam'):put('sfx',at(k)+.06,stamp(),.85,.25)
b=at('bill');put('sfx',b-.18,whoosh(.2),.6);put('sfx',b+.04,slam(1.2),1.0);put('sfx',b+.2,whoosh(.3,900,8000),.9,.7)
put('sfx',at('airbnb')+.14,pop(360),.45,.5);put('sfx',at('lunch')+.18,pop(610),.45,.5);put('sfx',at('lunch')+.22,boing(),.16,.5);put('sfx',b+.3,boing(),.12,.5)
for i in range(3):put('sfx',b+.55+i*.25,tone(2100,1900,.03,90),.16,.3)
pa=at('bathroom')+.55;put('sfx',pa,pop(700),.28,.8);put('sfx',pa+.48,whoosh(.16,1000,8000),.4,.8)
w=at('maths');put('sfx',w-.14,whoosh(.3),.6);put('sfx',w+.02,buzz(.3),.5,-.3);put('sfx',w+.3,drip(),.4,.7)
put('sfx',w+.42,pop(520),.5);put('sfx',w+.68,pop(620),.5);put('sfx',w+1.0,slam(.6),.6);put('sfx',w+1.0,buzz(.36),.8,-.3);put('sfx',w+1.03,ding(1175),.2)
a=at('prints');put('sfx',a-.24,whoosh(.28),.7);put('sfx',a-.02,slam(.6),.45)
for s0,d in((a+.1,.26),(a+.62,.3),(at('paid')-.24,.16),(at('enjoyed')-.05,.28)):put('sfx',s0,chatter(d),.62);put('sfx',s0+d,stamp(),.28)
pk=at('enjoyed')+.95;put('sfx',pk,ding(1568),.5);put('sfx',pk+.02,ding(2349),.22)
put('sfx',pk+.5,slurp(.62),.75,.3)
s=at('send');put('sfx',s-.42,rip(),.95);put('sfx',s-.2,whoosh(.2),.6);put('sfx',s+.16,slam(.8),.6);put('sfx',s+.27,pop(760),.5);put('sfx',s+.44,pop(480),.35);put('sfx',s+1.04,pop(300),.4);put('sfx',s+1.18,slurp(.42),.45,.25);put('sfx',D-.34,whoosh(.28),.35);put('sfx',D-.3,slurp(.3),.35,.2)
# --- groove
B=60/T['bpm'];nt=lambda m:440*2**((m-69)/12)
def pluck(m,d=.45,br=.5,dec=.995): # Karplus-Strong
    n=int(SR/nt(m));b=f(rng.uniform(-1,1,n),hi=min(9000,nt(m)*(4+br*14)));o=np.empty(int(d*SR));
    for i in range(0,len(o),n):
        k=min(n,len(o)-i);o[i:i+k]=b[:k];b=dec*.5*(b+np.roll(b,1))
    return o*np.minimum(1,(d-tt(d)[:len(o)])/.04)*1.6
def mar(m):t=tt(.35);q=nt(m);return (np.sin(2*np.pi*q*t)*np.exp(-14*t)+.35*np.sin(2*np.pi*q*3.9*t)*np.exp(-40*t))*.6
def snap():x=f(noise(.12),1400,5200)*ex(.12,48);return x
def kick():return tone(120,45,.22,15)
def shk():return f(noise(.05),6000,14000)*ex(.05,70)
def on(t):return not(at('bill')<=t<a-.02) and not(pk-.28<t<s-.02)
roots=[36,36,41,43]
for i in range(int(D/B)*4):
    t=i*B/4;beat=i//4;q=i%4;bar=beat//4
    if not on(t):continue
    r=roots[bar%4];hot=t>=a-.02
    if q==0 and beat%4==0 or q==2 and beat%4==1 or q==0 and beat%4==2 or q==2 and beat%4==3:put('mus',t,pluck(r+[0,7,12,10][beat%4],.5,.25),.8)
    if q==0 and beat%2==0:put('mus',t,kick(),.55)
    if q==0 and beat%2==1:put('mus',t,snap(),.5,.1)
    if q==2:put('mus',t,mar(r+36+[0,3,7,3][beat%4]),.34,-.35)
    if q==2 and beat%2==1:put('mus',t,mar(r+39),.22,.35)
    if hot and q%2==0:put('mus',t,shk(),.16,.4)
    if hot and q==3 and beat%2==1:put('mus',t,mar(r+43),.25,.3)
# --- mix: groove ducks under the voice
v=np.abs(bus['vo']).max(1);k=int(.03*SR);env=np.convolve(v,np.ones(k)/k,'same');env=np.clip(env/.08,0,1);r=int(.12*SR);env=np.convolve(env,np.ones(r)/r,'same')
g=1-(.5 if '--novo' not in sys.argv else 0)*env
m=bus['vo']*1.15+bus['sfx']*.50*(1-.25*env)[:,None]+bus['mus']*.34*g[:,None]
m=m[:N];m=np.tanh(m*1.15)/1.15;fd=int(.012*SR);m[-fd:]*=np.linspace(1,0,fd)[:,None]
wavfile.write('/tmp/_mix.wav',SR,(m/np.abs(m).max()*.95*32767).astype(np.int16))
subprocess.run(['ffmpeg','-v','error','-y','-i','/tmp/_mix.wav','-af','loudnorm=I=-14:TP=-1.2:LRA=9','-ar','48000',sys.argv[1]],check=True)
