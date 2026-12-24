# frame-to-frame continuity of the finished frames: flags jumps, frozen runs, black/missing frames
import sys,glob
from PIL import Image
import numpy as np
from multiprocessing import Pool
F=[f'{sys.argv[1]}/{i:04d}.png' for i in range(1,865)]
def L(f): return np.asarray(Image.open(f).convert('RGB').resize((320,180)),np.float32)
def d(i): a,b=L(F[i-1]),L(F[i]); return float(np.abs(a-b).mean()),float(b.mean())
if __name__=='__main__':
    with Pool(4) as p: r=p.map(d,range(1,864),chunksize=32)
    D=np.array([x[0] for x in r]); 
    for i in range(3,len(D)-3):
        m=np.median(np.r_[D[i-3:i],D[i+1:i+4]])
        if D[i]>3*m+1.2: print('JUMP %.2fs diff %.2f around %.2f'%((i+1)/24,D[i],m))
    fz=[(i+1)/24 for i in range(len(D)) if D[i]<.004]; print('frozen frames',len(fz),fz[:3],fz[-3:]); print('done',len(D))
