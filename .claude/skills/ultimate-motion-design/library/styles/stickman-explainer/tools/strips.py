import cv2,numpy as np,sys,json
path,name=sys.argv[1],sys.argv[2]; centers=[int(x) for x in sys.argv[3].split(',')]
cap=cv2.VideoCapture(path); frames={}
need=set()
for c in centers:
    for k in range(c-8,c+9,2): need.add(k)
i=0
while True:
    ok,fr=cap.read()
    if not ok or i>max(need): break
    if i in need: frames[i]=cv2.resize(fr,(108,192),interpolation=cv2.INTER_AREA)
    i+=1
rows=[]
for c in centers:
    row=[]
    for k in range(c-8,c+9,2):
        t=frames.get(k,np.zeros((192,108,3),np.uint8)).copy(); cv2.putText(t,str(k),(3,14),cv2.FONT_HERSHEY_SIMPLEX,0.4,(0,255,255),1); row.append(t)
    rows.append(np.hstack(row))
cv2.imwrite(name+'_strips.jpg',np.vstack(rows),[cv2.IMWRITE_JPEG_QUALITY,85])
