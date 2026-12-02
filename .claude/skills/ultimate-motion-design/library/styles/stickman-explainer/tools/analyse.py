import json,glob,numpy as np,os
def runs(mask):
    out=[];s=None
    for i,m in enumerate(mask):
        if m and s is None: s=i
        if not m and s is not None: out.append((s,i-1)); s=None
    if s is not None: out.append((s,len(mask)-1))
    return out
summ={}
for fn in sorted(glob.glob('*.json')):
    R=json.load(open(fn)); n=len(R); name=fn[:-5]
    diff=np.array([r.get('diff',0) for r in R]); hc=np.array([r.get('hcorr',1) for r in R])
    sc=np.array([r.get('scale',1) for r in R]); dx=np.array([r.get('dx',0) for r in R]); dy=np.array([r.get('dy',0) for r in R]); inl=np.array([r.get('inl',0) for r in R]); rot=np.array([r.get('rot',0) for r in R])
    med=np.median(diff[1:])
    # hard cuts: single-frame spike
    hard=[i for i in range(2,n-1) if diff[i]>max(14,6*np.median(diff[max(1,i-6):i+7])) and diff[i-1]<0.5*diff[i] and diff[i+1]<0.5*diff[i]]
    # soft transitions: runs of elevated diff with low inliers
    soft_mask=(diff>max(3*med,4))&(inl<0.6)
    soft=[(a,b) for a,b in runs(soft_mask) if 2<=b-a+1<=30 and not any(a<=h<=b for h in hard)]
    # motion classes per frame (ignore cut frames)
    ok=(inl>0.5)&(diff<25)
    zin=ok&(sc>1.0015); zout=ok&(sc<0.9985); pan=ok&(np.hypot(dx,dy)>3); still=ok&~zin&~zout&(np.hypot(dx,dy)<=1.5)
    whip=ok&(np.hypot(dx,dy)>40) | ((diff>12)&(inl<0.5)&(inl>0.0))
    # zoom moves: runs of zin/zout >= 8 frames
    zr=[(a,b,float(np.prod(sc[a:b+1]))) for a,b in runs(zin) if b-a>=8]
    zo=[(a,b,float(np.prod(sc[a:b+1]))) for a,b in runs(zout) if b-a>=8]
    pr=[(a,b) for a,b in runs(pan) if b-a>=8]
    lum=np.array([r['lum'] for r in R]); sat=np.array([r['sat'] for r in R]); warm=np.array([r['warm'] for r in R]); std=np.array([r['std'] for r in R])
    vig=np.array([r['vedge']-r['vmid'] for r in R])
    cy=[r['cap_y'] for r in R if 'cap_y' in r]; ch=[r['cap_h'] for r in R if 'cap_y' in r]; cw=[r['cap_x1']-r['cap_x0'] for r in R if 'cap_y' in r]
    capfr=len(cy)/n
    # caption changes: cap_n jumps
    summ[name]=dict(frames=n,sec=round(n/30,1),hard_cuts=hard,n_hard=len(hard),soft=soft[:60],n_soft=len(soft),
      pct_zoom_in=round(100*zin.mean()),pct_zoom_out=round(100*zout.mean()),pct_pan=round(100*pan.mean()),pct_still=round(100*still.mean()),
      zoom_in_moves=[(a,b,round(z,2)) for a,b,z in zr][:40], zoom_out_moves=[(a,b,round(z,2)) for a,b,z in zo][:40],
      max_zoom_rate=round(float(sc[ok].max()),4) if ok.any() else None,
      max_pan_px=round(float(np.hypot(dx,dy)[ok].max())) if ok.any() else None,
      rot_frames=int((ok&(np.abs(rot)>0.15)).sum()),
      lum=[round(float(np.percentile(lum,p))) for p in (5,50,95)], sat=[round(float(np.percentile(sat,p))) for p in (5,50,95)], warm=[round(float(np.percentile(warm,p))) for p in (5,50,95)],contrast=round(float(np.median(std))),
      p5=round(float(np.median([r['p5'] for r in R]))),p95=round(float(np.median([r['p95'] for r in R]))),
      vignette=round(float(np.median(vig)),1),
      caption_frames_pct=round(100*capfr), cap_y=[int(np.percentile(cy,p)) for p in (10,50,90)] if cy else None, cap_h=int(np.median(ch)) if ch else None, cap_w=[int(np.percentile(cw,p)) for p in (10,50,90)] if cw else None)
json.dump(summ,open('summary.json','w'),indent=1)
for k,v in summ.items():
    print('\n##',k); 
    for kk,vv in v.items():
        if kk in('soft','zoom_in_moves','zoom_out_moves'): vv=vv[:25]
        print(' ',kk,vv)
