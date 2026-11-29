import json,glob,numpy as np
allz=[];peaks=[];fades=[];ints=[]
for fn in sorted(glob.glob('*_p2.json')):
    name=fn[:-8]; P=json.load(open(fn)); R=json.load(open(name+'.json'))
    diff=np.array([r.get('diff',0) for r in R]); sc=np.array([r.get('scale',1) for r in R]); inl=np.array([r.get('inl',0) for r in R])
    bd=P['bd']; n=len(R)
    # fade length around each boundary
    fl=[]
    for b in bd:
        base=np.median(np.r_[diff[max(1,b-30):max(1,b-12)],diff[b+12:b+30]]) if b+30<n else np.median(diff[max(1,b-30):b-12])
        w=diff[b-12:b+13]; m=w>max(2.2*base,base+2.5)
        # longest run containing center-ish
        best=0;cur=0
        for x in m:
            cur=cur+1 if x else 0; best=max(best,cur)
        fl.append(best)
    fades+=fl
    iv=np.diff([0]+bd+[n])/30; ints+=list(iv)
    # zoom moves profile
    zin=(inl>0.5)&(diff<25)&(sc>1.0015)
    s=None
    for i,m in enumerate(list(zin)+[False]):
        if m and s is None: s=i
        if not m and s is not None:
            if i-s>=10:
                seg=np.log(sc[s:i]); tot=seg.sum(); 
                allz.append((i-s,float(np.exp(tot))))
                peaks.append(float(np.argmax(np.convolve(seg,np.ones(3)/3,'same'))/(i-s)))
            s=None
    print(name,'fades',fl,'median shot',round(float(np.median(iv)),1),'s')
z=np.array(allz)
print('\nfade len (frames) pct10/50/90',np.percentile(fades,[10,50,90]))
print('shot interval s pct10/50/90',np.round(np.percentile(ints,[10,50,90]),1))
print('zoom-in moves',len(z),'dur f pct',np.percentile(z[:,0],[10,50,90]),'factor pct',np.round(np.percentile(z[:,1],[10,50,90]),2))
print('zoom peak position (0=start,1=end) pct',np.round(np.percentile(peaks,[10,25,50,75,90]),2))
