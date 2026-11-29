import cv2,numpy as np,sys,json
path=sys.argv[1]; name=sys.argv[2]
cap=cv2.VideoCapture(path); hs=[]; smalls=[]
while True:
    ok,fr=cap.read()
    if not ok: break
    s=cv2.resize(fr,(108,192),interpolation=cv2.INTER_AREA)
    # mask caption band
    s2=s.copy(); s2[125:150]=0
    hsv=cv2.cvtColor(s2,cv2.COLOR_BGR2HSV)
    h=cv2.calcHist([hsv],[0,1,2],None,[12,8,8],[0,180,0,256,0,256]); cv2.normalize(h,h); hs.append(h.flatten())
    smalls.append(s)
n=len(hs); K=8
corr=[1.0]*n
for i in range(n-K):
    corr[i+K//2]=float(cv2.compareHist(hs[i],hs[i+K],cv2.HISTCMP_CORREL))
corr=np.array(corr)
# boundaries: local minima below 0.6
bd=[]
for i in range(K,n-K):
    if corr[i]<0.55 and corr[i]==corr[max(0,i-10):i+11].min(): bd.append(i)
json.dump(dict(corr=corr.tolist(),bd=bd),open(name+'_p2.json','w'))
# contact sheet 1fps
tiles=[smalls[i] for i in range(0,n,30)]
cols=10; rows=(len(tiles)+cols-1)//cols
sheet=np.zeros((rows*192,cols*108,3),np.uint8)
for k,t in enumerate(tiles):
    r,c=divmod(k,cols); sheet[r*192:(r+1)*192,c*108:(c+1)*108]=t
    cv2.putText(sheet,str(k),(c*108+3,r*192+14),cv2.FONT_HERSHEY_SIMPLEX,0.4,(0,255,255),1)
cv2.imwrite(name+'_sheet.jpg',sheet,[cv2.IMWRITE_JPEG_QUALITY,85])
print(name,n,len(bd),bd)
