import subprocess,numpy as np,json
x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i','sfx/voice.mp3','-ac','1','-ar','24000','-f','f32le','-'],capture_output=True).stdout,np.float32)
N=30; ed=np.geomspace(110,5200,N+1); W=2048; out=[]
for f in range(int(5*24)):
    c=int(f/24*24000); s=np.zeros(W); a=max(0,c-W//2); seg=x[a:c+W//2]; s[:len(seg)]=seg
    P=np.abs(np.fft.rfft(s*np.hanning(W))); fr=np.fft.rfftfreq(W,1/24000)
    out.append([float(np.sqrt((P[(fr>=ed[i])&(fr<max(ed[i+1],ed[i]+12))]**2).mean())) for i in range(N)])
B=np.array(out); B=B/(np.percentile(B,98,axis=0)+1e-9); B=np.clip(B,0,1)**.65
for i in range(1,len(B)): B[i]=np.maximum(B[i],B[i-1]*.72)           # quick rise, soft fall
B=np.apply_along_axis(lambda v:np.convolve(np.pad(v,1,'edge'),[.25,.5,.25],'valid'),1,B)
json.dump(B.round(3).tolist(),open('bands.json','w')); print(B.shape,B.mean())
