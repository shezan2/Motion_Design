import numpy as np, random, json, sys, time
R=random.Random(int(sys.argv[1])); t=np.arange(20.0,26.8,1/24)
def sm(a,b,x): u=np.clip((x-a)/(b-a),0,1); return u*u*(3-2*u)
order=[(2,0),(3,0),(1,0),(4,0),(0,0),(5,0),(0,1),(5,1),(0,2),(5,2),(0,3),(5,3),(1,3),(4,3),(2,3),(3,3)]
TG=np.array([((c-2.5)*.74,0,.355+r*.74) for c,r in order]); ts=np.array([20.1+.27*i-.004*i*i for i in range(16)])
U=np.clip((t[None]-ts[:,None])/1.35,0,1); HV=np.maximum(TG[:,2]+.80,1.2)[:,None]
Z=np.where(U<.8,.35+(HV-.35)*sm(0,.45,U),HV+(TG[:,2:3]-HV)*np.clip((U-.8)/.2,0,1)**1.8); M=sm(.16,.8,U)
EXT=np.where((U>0)&(U<.76),.86,.70)
VS=[(-1,.55),(0,.72),(1,.55)]; VP=[]
for (x,s),q in zip(VS,(24.75,25.,25.25)):
    u=np.clip((t-q)/1.55,0,1); z=np.where(u<.82,.88*sm(0,.5,u),.88+(.708-.88)*np.clip((u-.82)/.18,0,1)**1.6)
    VP.append((np.stack([x*1.55-.55*x*sm(.1,.75,u),2.5-2.53*sm(.3,.82,u),z+.83*s],1),np.array([.37+.62*s,.37+.62*s,.37+.83*s])))
iu=np.triu_indices(16,1); E2=(EXT[iu[0]]+EXT[iu[1]])/2-.006
def okp(x,y,pts):
    if abs(x)<2.8 and -1.2<y<1.2: return False
    if abs(x)<2.6 and 1.2<y<3.6: return False
    if x>1.2 and -2.4<y<-.2: return False
    if abs(x)<1.6 and y<-1.2: return False
    return all((x-a)**2+(y-b)**2>=1.2 for a,b in pts)
def cost(L):
    p=np.array(L); X=p[:,:1]+(TG[:,:1]-p[:,:1])*M; Y=p[:,1:]*(1-M); P=np.stack([X,Y,Z],2)
    c=np.clip(E2-np.abs(P[iu[0]]-P[iu[1]]).max(2),0,None).sum()
    for V,m in VP: c+=np.clip((m-np.abs(P-V)).min(2),0,None).sum()
    return c
if __name__=='__main__':
    T=time.time(); best=(9e9,None)
    while time.time()-T<40 and best[0]>0:
        pts=[]
        for _ in range(4000):
            x,y=R.uniform(-5.6,5.4),R.uniform(-2.6,4.6)
            if okp(x,y,pts): pts.append((x,y))
            if len(pts)==16: break
        if len(pts)<16: continue
        L=[];pool=pts[:]
        for g in TG: j=min(range(len(pool)),key=lambda j:(pool[j][0]-g[0])**2+.3*pool[j][1]**2); L.append(pool.pop(j))
        c=cost(L)
        for st in range(1500):
            if c==0 or time.time()-T>40: break
            N=L[:]; a,b=R.sample(range(16),2)
            if R.random()<.4: N[a],N[b]=N[b],N[a]
            else:
                x,y=N[a][0]+R.gauss(0,.9),N[a][1]+R.gauss(0,.9)
                if not(-5.8<x<5.6 and -2.7<y<4.8 and okp(x,y,[p for q,p in enumerate(N) if q!=a])): continue
                N[a]=(x,y)
            n=cost(N)
            if n<=c: L,c=N,n
        if c<best[0]: best=(c,L)
    print(json.dumps([float(best[0]),[[round(a,3),round(b,3)] for a,b in best[1]]]))
