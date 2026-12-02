import cv2, numpy as np, sys, json, os
path=sys.argv[1]; out=sys.argv[2]
cap=cv2.VideoCapture(path); W,H=270,480
prev=None; prevg=None; rows=[]
lk=dict(winSize=(21,21),maxLevel=3,criteria=(cv2.TERM_CRITERIA_EPS|cv2.TERM_CRITERIA_COUNT,30,0.01))
i=0
while True:
    ok,fr=cap.read()
    if not ok: break
    s=cv2.resize(fr,(W,H),interpolation=cv2.INTER_AREA)
    g=cv2.cvtColor(s,cv2.COLOR_BGR2GRAY)
    hsv=cv2.cvtColor(s,cv2.COLOR_BGR2HSV)
    b,gc,r=[s[...,k].astype(float) for k in range(3)]
    lab=cv2.cvtColor(s,cv2.COLOR_BGR2LAB)
    d=dict(f=i,lum=float(g.mean()),std=float(g.std()),sat=float(hsv[...,1].mean()),warm=float((r-b).mean()),
           R=float(r.mean()),G=float(gc.mean()),B=float(b.mean()),
           p5=float(np.percentile(g,5)),p95=float(np.percentile(g,95)),
           sharp=float(cv2.Laplacian(g,cv2.CV_64F).var()),
           vtop=float(g[:96].mean()),vmid=float(g[192:288,68:202].mean()),vbot=float(g[-96:].mean()),vedge=float(np.r_[g[:,:27].ravel(),g[:,-27:].ravel()].mean()))
    # caption: very bright pixels adjacent to very dark (outline) in band
    full=cv2.cvtColor(fr,cv2.COLOR_BGR2GRAY)
    wh=(full>238).astype(np.uint8); dk=(full<50).astype(np.uint8)
    dkd=cv2.dilate(dk,np.ones((7,7),np.uint8))
    txt=wh&dkd
    ys,xs=np.nonzero(txt)
    if len(ys)>400:
        # densest row band
        hist=np.bincount(ys,minlength=1920)
        sm=np.convolve(hist,np.ones(40),'same'); cy=int(sm.argmax())
        sel=np.abs(ys-cy)<90
        if sel.sum()>300:
            yy=ys[sel]; xx=xs[sel]
            d.update(cap_y=int(np.median(yy)),cap_h=int(np.percentile(yy,97)-np.percentile(yy,3)),cap_x0=int(np.percentile(xx,2)),cap_x1=int(np.percentile(xx,98)),cap_n=int(sel.sum()))
    if prev is not None:
        d['diff']=float(cv2.absdiff(s,prev).mean())
        h1=cv2.calcHist([hsv],[0,1],None,[30,32],[0,180,0,256]); h0=cv2.calcHist([prevh],[0,1],None,[30,32],[0,180,0,256])
        d['hcorr']=float(cv2.compareHist(h0,h1,cv2.HISTCMP_CORREL))
        p0=cv2.goodFeaturesToTrack(prevg,300,0.01,6)
        if p0 is not None and len(p0)>20:
            p1,st,_=cv2.calcOpticalFlowPyrLK(prevg,g,p0,None,**lk)
            m=st.ravel()==1
            if m.sum()>15:
                M,inl=cv2.estimateAffinePartial2D(p0[m],p1[m],method=cv2.RANSAC,ransacReprojThreshold=1.5)
                if M is not None:
                    sc=float(np.hypot(M[0,0],M[1,0])); rot=float(np.degrees(np.arctan2(M[1,0],M[0,0])))
                    # translation of centre
                    c=np.array([W/2,H/2]); c2=M[:,:2]@c+M[:,2]
                    d.update(scale=sc,rot=rot,dx=float(c2[0]-c[0])*4,dy=float(c2[1]-c[1])*4,inl=float(inl.mean()))
    rows.append(d); prev=s; prevg=g; prevh=hsv; i+=1
json.dump(rows,open(out,'w'))
print(path,i)
