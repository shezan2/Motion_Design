import json,random
random.seed(3); C=[]
def bed(f,a,b,db,fi,fo,**k): C.append(dict(type='bed',file=f,at=a,to=b,db=db,fade_in=fi,fade_out=fo,**k))
def hit(f,db,ev=None,at=None,**k): C.append({**({'event':ev} if ev else {'at':at}),'file':f,'db':db,**k})
bed('night.mp3',0,14.2,-41,2,2); bed('night.mp3',18.6,26.2,-33,1.2,3,**{'from':2}); bed('birds.mp3',25.2,34.8,-27,2.2,4)
bed('voice.mp3',4.0,8.55,-7.5,0,0.02,hp=140)
hit('shimmer',-19,at=1.6,align='peak'); hit('sub',-19,at=.45); hit('airy',-20,'split'); hit('sub',-20,'split',pitch=1.25)
hit('deep',-17,at=9.35); hit('lens',-13,'irisClose'); hit('lens',-15,at=10.25,pitch=.86); hit('deep',-27,at=12.4,pitch=.9)
hit('airy',-19,'shrink',pitch=1.15); hit('pop',-18,'thumb'); hit('pop',-19,'memo',pitch=1.14)
hit('click',-10,'press'); hit('sub',-21,'press',pitch=1.3); hit('airy',-23,at=18.1,pitch=.85); hit('deep',-19,'night')
pan=[-.1,.1,-.25,.25,-.4,.4]*3
for i in range(16): hit('clack1' if i%2 else 'clack2',-13+random.uniform(-2.5,1),'block%d'%i,pitch=round(random.uniform(.82,1.12),2),pan=pan[i]); 
for i in range(0,16,3): hit('airy',-32,'block%d'%i,offset=-.75,pitch=round(random.uniform(.95,1.25),2),pan=-pan[i])
for i,(p,x) in enumerate([(1.1,-.3),(.88,0),(1.0,.3)]): hit('vase',-10,'vase%d'%i,pitch=p,pan=x)
hit('airy',-22,'page',pitch=.95)
for i,p in enumerate((1,1.1,1.22)): hit('pop',-25,'prod%d'%i,pitch=p,pan=(i-1)*.3)
hit('shimmer',-17,at=30.9); hit('airy',-19,at=30.75,pitch=.8); hit('sub',-15,'name')
json.dump(C,open('cues.json','w'))
