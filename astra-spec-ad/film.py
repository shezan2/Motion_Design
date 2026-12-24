# python film.py <A|B> <width> <spp> <outdir> <worker> <workers> [times...]     or: film.py <A|B> proj
import sys, os, math, json, random, time
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE)
import bpy, addon_utils
from mathutils import Vector, Euler, Quaternion, Matrix
from bpy_extras.object_utils import world_to_camera_view
SEG=sys.argv[1]; PROJ=sys.argv[2]=='proj'
W,SPP,OUT,WI,WN=(1920,1,'',0,1) if PROJ else (int(sys.argv[2]),int(sys.argv[3]),sys.argv[4],int(sys.argv[5]),int(sys.argv[6]))
TIMES=[float(x) for x in sys.argv[7:]]
FPS=24; T0,T1=(0,14.5) if SEG=='A' else (18.5,31.6)
bpy.ops.wm.read_factory_settings(use_empty=True); addon_utils.enable('cycles',default_set=True)
import kit, tracks as T
sc=kit.setup(W,SPP,FPS); sc.render.film_transparent=False; sc.cycles.max_bounces=4; sc.cycles.diffuse_bounces=2; sc.cycles.glossy_bounces=3
sc.cycles.adaptive_threshold=.05; sc.cycles.denoising_quality='BALANCED'; sc.cycles.denoising_prefilter='FAST'; sc.render.image_settings.color_mode='RGB'; sc.cycles.caustics_reflective=False
if WN>1: sc.render.threads_mode='FIXED'; sc.render.threads=max(1,4//WN)
P=bpy.ops.mesh; clamp=lambda v:max(0.,min(1.,v))
def sm(a,b,t): u=clamp((t-a)/(b-a)); return u*u*(3-2*u)
def out3(a,b,t): u=clamp((t-a)/(b-a)); return 1-(1-u)**3
def lerp(a,b,u): return a+(b-a)*u
def mix3(a,b,u): return tuple(lerp(x,y,u) for x,y in zip(a,b))
def obj(op,m,loc=(0,0,0),rot=(0,0,0),bevel=0,**k):
    op(location=loc,rotation=rot,**k); o=bpy.context.object; o.data.materials.append(m)
    if bevel: b=o.modifiers.new('b','BEVEL'); b.width=bevel; b.segments=4; b.limit_method='ANGLE'
    bpy.ops.object.shade_smooth(); return o
def speckle(m,c1,c2,scale=26,th=.66):
    nt=m.node_tree; p=nt.nodes['Principled BSDF']; n=nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=scale; n.inputs['Detail'].default_value=2
    tc=nt.nodes.new('ShaderNodeTexCoord'); r=nt.nodes.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position=th; r.color_ramp.elements[1].position=th+.03
    r.color_ramp.elements[0].color=(*c1,1); r.color_ramp.elements[1].color=(*c2,1); nt.links.new(tc.outputs['Object'],n.inputs['Vector']); nt.links.new(n.outputs['Fac'],r.inputs['Fac']); nt.links.new(r.outputs['Color'],p.inputs['Base Color'])
white=kit.mat('white',(.82,.81,.79),.45,coat=.15); black=kit.mat('black',(.012,.012,.014),.22,coat=.6)
clay=kit.mat('clay',(.6,.25,.14),.5,coat=.1); speckle(clay,(.6,.25,.14),(.86,.72,.58))
porc=kit.mat('porc',(.84,.83,.8),.35,coat=.4); speckle(porc,(.84,.83,.8),(.16,.15,.15),34,.70)
ink=kit.mat('ink',(.012,.012,.014),.2,coat=.7)
def vase(m,s):
    prof=[(0,0),(.30,0),(.40,.06),(.58,.35),(.62,.62),(.50,.95),(.27,1.22),(.20,1.42),(.23,1.58),(.29,1.66),(.25,1.65),(.16,1.42),(.0,1.2)]; n=72; V=[];F=[]
    for r,z in prof:
        for i in range(n): a=2*math.pi*i/n; V.append((r*math.cos(a),r*math.sin(a),z))
    for j in range(len(prof)-1):
        for i in range(n): F.append((j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i))
    me=bpy.data.meshes.new('vase'); me.from_pydata(V,[],F); me.materials.append(m); o=bpy.data.objects.new('vase',me); sc.collection.objects.link(o); o.scale=(s,s,s)
    q=o.modifiers.new('s','SUBSURF'); q.levels=q.render_levels=2
    for p in me.polygons: p.use_smooth=True
    return o
def area(size,name):
    o=kit.key_light((0,0,5),(size,size),1000); o.name=name; o.visible_camera=False; return o
def aim(o,loc,tgt): o.location=loc; o.rotation_quaternion=(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y')
bg=sc.world.node_tree.nodes['Background'].inputs[0]; NAVY=(.0008,.0068,.0205)
cam=kit.camera(); cam.data.dof.use_dof=True
moving=[cam]; F=lambda t:round((t-T0)*FPS)+1
def key(o,path,f): o.keyframe_insert(path,frame=f)
vis=[]   # (object, t_on, t_off)
if SEG=='A':
    cam.data.lens=70; BANDS=json.load(open(HERE+'/bands.json')); VOICE=4.0
    # stars
    ms=[]; random.seed(11); me={}
    for n,c,e in(('b',(.22,.5,1),1.5),('w',(.8,.9,1),1.7),('a',(1,.5,.2),1.5)):
        m=bpy.data.materials.new(n); m.use_nodes=True; p=m.node_tree.nodes['Principled BSDF']; p.inputs['Emission Color'].default_value=(*c,1); p.inputs['Emission Strength'].default_value=e
        o=obj(P.primitive_uv_sphere_add,m,(0,-500,0),segments=12,ring_count=8,radius=1); me[n]=o.data; o.hide_render=True
    for i in range(330):
        o=bpy.data.objects.new('st',me[random.choice('bbbwwa')]); sc.collection.objects.link(o); y=random.uniform(4,18); k=(y+14)/9
        xx,zz=random.uniform(-2.9,2.9),random.uniform(-1.6,1.6); xx=xx if math.hypot(xx,zz)>.98 else xx+math.copysign(1.5,xx); o.location=(xx*k,y,zz*k); r=random.choice((.005,.005,.006,.008,.008,.011,.014,.024))*k/2; o.scale=(r,r,r); vis.append((o,-1,9.86))
    sph=obj(P.primitive_uv_sphere_add,white,segments=128,ring_count=64,radius=1); sph.rotation_mode='QUATERNION'; moving.append(sph); vis.append((sph,-1,5.15))
    NB=60; bars=[]
    for i in range(NB):
        a=2*math.pi*i/NB; o=obj(P.primitive_cylinder_add,white,(0,0,0),(0,math.pi/2-a,0),radius=.024,depth=1,vertices=20); o.rotation_mode='QUATERNION'; o['a']=a; bars.append(o); moving.append(o); vis.append((o,4.3,9.55))
    rings=[]
    for k,(r,th) in enumerate([(1.0,.12),(1.34,.12),(1.72,.14),(2.15,.16),(2.65,.18),(3.25,.22),(3.95,.26),(4.8,.3)]):
        cu=bpy.data.curves.new('ring','CURVE'); cu.dimensions='3D'; cu.bevel_resolution=8; cu.resolution_u=40; sp=cu.splines.new('BEZIER'); sp.bezier_points.add(3); c=.5522847
        for j,bp in enumerate(sp.bezier_points):
            a=j*math.pi/2; co=Vector((math.cos(a),0,math.sin(a))); tg=Vector((-math.sin(a),0,math.cos(a)))*c; bp.co=co; bp.handle_left=co-tg; bp.handle_right=co+tg
        sp.use_cyclic_u=True; cu.materials.append(black); o=bpy.data.objects.new('ring',cu); sc.collection.objects.link(o); o.rotation_mode='QUATERNION'; rings.append((o,r,th,k)); moving.append(o); vis.append((o,8.75,99))
    for r,y in((.93,.55),(.9,1.1)): o=obj(P.primitive_torus_add,black,(0,y,0),(math.pi/2,0,0),major_radius=r,minor_radius=.09,major_segments=160,minor_segments=24); vis.append((o,9.86,99))
    # lens body: an annulus whose outer edge grows
    n=160; V=[(.9*math.cos(2*math.pi*i/n),.07,.9*math.sin(2*math.pi*i/n)) for i in range(n)]+[(.95*math.cos(2*math.pi*i/n),.07,.95*math.sin(2*math.pi*i/n)) for i in range(n)]
    bm=bpy.data.meshes.new('body'); bm.from_pydata(V,[],[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)]); body_m=kit.mat('body',(.006,.006,.008),.45); body_m.node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value=.12; bm.materials.append(body_m); body=bpy.data.objects.new('body',bm); sc.collection.objects.link(body); vis.append((body,8.95,99))
    body.shape_key_add(name='Basis'); sk=body.shape_key_add(name='wide')
    for i in range(n): sk.data[n+i].co=(6*math.cos(2*math.pi*i/n),.07,6*math.sin(2*math.pi*i/n))
    blade_m=kit.mat('blade',(.03,.032,.036),.32,metal=.7); blades=[]
    for i in range(9):
        me2=bpy.data.meshes.new('bl'); me2.from_pydata([(0,0,-.85),(.98,0,-.85),(.98,0,.85),(0,0,.85)],[],[(0,1,2,3)]); me2.materials.append(blade_m); o=bpy.data.objects.new('blade',me2); sc.collection.objects.link(o); o.rotation_mode='QUATERNION'; blades.append(o); moving.append(o); vis.append((o,9.45,11.5))
    # studio seen through the lens
    VY=7.2; v=vase(clay,.85); v.rotation_mode='QUATERNION'; moving.append(v); pl=obj(P.primitive_cylinder_add,white,(0,VY,-1.85),bevel=.04,radius=.95,depth=2,vertices=96); bd=obj(P.primitive_plane_add,white,(0,11.5,0),(math.pi/2,0,0),size=22)
    for o in(v,pl,bd): vis.append((o,9.86,99))
    key_l=area(1.7,'key'); st1=area(2.2,'st1'); st2=area(3.5,'st2'); aim(st1,(-3.2,5.2,4.2),(0,VY,-.2)); aim(st2,(-4.5,4,5),(0,11.5,0)); moving.append(key_l)
    KL=T.tracks([(0,(-1.75,7.5,1.05)),(1.4,(-2.3,6.6,1.5)),(4.2,(-4.2,2.2,3.0)),(6.2,(-5.2,-3.5,4.6)),(9.5,(-4.6,-7,4.4)),(14.5,(-3.6,-8.5,4.2))])
    CY=T.mono([(0,-14),(4,-11.4),(8.8,-9.7),(11.4,-5.4),(13.2,-2.3),(14.5,-1.35)]); CX=T.mono([(0,1.9),(4,1.55),(8.2,.3),(9.3,0),(14.5,0)])
    def setf(t,f):
        c=Vector((CX(t),CY(t),0)); tgt=Vector((0,max(0,CY(t)+3),0)); kit.look_at(cam,c,tgt)
        cam.data.dof.aperture_fstop=lerp(2.8,1.4,sm(9,11,t)); cam.data.dof.focus_distance=lerp(c.length,VY-c.y,sm(9.7,11,t)); key(cam.data.dof,'aperture_fstop',f); key(cam.data.dof,'focus_distance',f)
        L=KL(t); aim(key_l,L,(0,0,0)); d=Vector(L).length; key_l.data.energy=d*d*lerp(20,34,sm(3.5,6,t))*sm(0,1.5,t)*lerp(1,.55,sm(9.6,11,t)); key_l.data.color=mix3((.72,.86,1),(.95,.96,1),sm(9.5,11,t)); key(key_l.data,'energy',f); key(key_l.data,'color',f)
        on=1. if t>=9.86 else 0.; st1.data.energy=430*on; st2.data.energy=950*on; key(st1.data,'energy',f); key(st2.data,'energy',f)
        bg.default_value=(*mix3(NAVY,(.02,.02,.021),sm(9.9,11,t)),1); key(bg,'default_value',f)
        fi=(t-VOICE)*24; lo=int(max(0,min(len(BANDS)-1,fi))); hi=min(len(BANDS)-1,lo+1); u=fi-lo if 0<=fi<len(BANDS)-1 else 0
        B=[lerp(BANDS[lo][i],BANDS[hi][i],u)*(1 if fi>=0 else 0) for i in range(30)]; env=sum(B)/30; B=[min(1.,.7*b+.75*env) for b in B]
        tr=1+.05*env*math.sin(t*95)*sm(4.05,4.2,t); s=tr*(1-sm(4.38,5.1,t)**1.3); s=max(s,.0001); sph.scale=(s,s,s)
        grow=out3(4.3,4.95,t); calm=sm(8.3,8.75,t); fold=sm(8.6,9.2,t)
        for i,o in enumerate(bars):
            a=o['a']; b=B[min(i,NB-1-i)] if i<30 else B[NB-1-i]; b=B[abs(((i+15)%NB)-30)-(1 if abs(((i+15)%NB)-30)==30 else 0)]
            h=lerp(.04+.27*b*b**.3,.10,calm)*grow+.001; r=1.0+.12*grow-.12*fold
            o.location=(r*math.cos(a),0,r*math.sin(a)); q=Euler((0,math.pi/2-a,0)).to_quaternion()@Quaternion((0,1,0),0); tang=Quaternion((-math.sin(a),0,math.cos(a)),fold*math.pi/2); o.rotation_quaternion=tang@q; o.scale=(1,1,2*h*lerp(1,.8,fold))
        for o,r,th,k in rings:
            e=sm(8.95+.03*k,9.75+.055*k,t) if k else 0; R=lerp(1,r,e); o.scale=(R,1,R); o.location=(0,-.03*k*e,0); o.data.bevel_depth=max(.0001,(th*1.15/R)*sm(8.75,9.25,t)*(1 if k==0 else sm(8.95,9.3,t))); key(o.data,'bevel_depth',f)
        sk.value=sm(8.95,9.7,t); key(sk,'value',f)
        op=lerp(.99,0,sm(9.42,9.84,t)) if t<9.86 else lerp(0,.99,sm(9.95,11.3,t))
        for i,o in enumerate(blades):
            a=2*math.pi*i/9+math.radians(55)*op; o.rotation_quaternion=Quaternion((0,1,0),-a)@Quaternion((1,0,0),math.radians(2.2)); o.location=(op*math.cos(a),.15,op*math.sin(a))
        v.location=(0,VY,-.85); v.rotation_quaternion=Quaternion((0,0,1),-.5+.32*(t-9))
else:
    cam.data.lens=58; floor=obj(P.primitive_plane_add,white,size=90); random.seed(7)
    S0=Vector((2.9,-1.3,.33)); ball=obj(P.primitive_uv_sphere_add,black,S0,segments=128,ring_count=64,radius=.33); ball.rotation_mode='QUATERNION'; moving.append(ball)
    order=[(2,0),(3,0),(1,0),(4,0),(0,0),(5,0),(0,1),(5,1),(0,2),(5,2),(0,3),(5,3),(1,3),(4,3),(2,3),(3,3)]
    PTS=[[-4.799, -1.07], [3.799, 2.223], [-3.534, 0.812], [4.485, 0.427], [-3.409, -2.349], [2.94, 4.484], [-5.608, 0.042], [-2.104, -2.209], [-2.924, 4.115], [1.322, 4.359], [-4.966, 4.794], [-4.532, -2.657], [4.045, 3.797], [-1.833, 3.861], [2.044, -2.492], [0.098, 4.753]]   # solved by solve.py so no two blocks pass through each other
    blocks=[]; EV=[]
    for i,(c,r) in enumerate(order):
        tgt=Vector(((c-2.5)*.74,0,.355+r*.74)); p0=Vector((*PTS[i],.35))
        o=obj(P.primitive_cube_add,white,bevel=.05,size=.7); o.rotation_mode='QUATERNION'; ts=20.1+.27*i-.004*i*i; blocks.append((o,p0,tgt,random.uniform(-.7,.7),ts,random.choice((-1,1)))); moving.append(o); EV.append(ts+1.35)
    vs=[(vase(porc,.55),-1.0,24.75),(vase(clay,.72),0,25.0),(vase(ink,.55),1.0,25.25)]
    for o,_,ts in vs: o.rotation_mode='QUATERNION'; moving.append(o)
    json.dump({'blocks':EV,'vases':[ts+1.55 for *_,ts in vs]},open(HERE+'/events_b.json','w'))
    kl=area(1,'key'); moving.append(kl)
    CAM=T.tracks([(18.5,(3.05,-6.15,1.55)),(19.1,(3.045,-6.32,1.58)),(22.3,(2.5,-12.4,3.0)),(25.5,(.9,-13.9,3.15)),(28,(0,-14.3,3.2)),(31.6,(0,-14.36,3.2))])
    TG=T.tracks([(18.5,tuple(S0)),(19.0,(2.85,-1.25,.36)),(22,(.45,0,1.45)),(25.5,(.1,0,1.85)),(28,(0,0,1.9)),(31.6,(0,0,1.9))])
    PH=T.mono([(18.5,-70),(20,-40),(22.6,60),(25.3,168),(27.5,214),(31.6,228)])
    def setf(t,f):
        c=CAM(t); tg=TG(t); kit.look_at(cam,c,tg); cam.data.dof.aperture_fstop=2; cam.data.dof.focus_distance=lerp((Vector(c)-S0).length,(Vector(c)-Vector((0,-.2,1))).length,sm(19.2,21.5,t)); key(cam.data.dof,'focus_distance',f)
        day=sm(23.9,26.9,t); ph=math.radians(PH(t)); aim(kl,(9*math.cos(ph),9*math.sin(ph),lerp(3.0,6.2,day)),(0,0,.8)); s=lerp(1.0,1.8,day); kl.data.size=s; kl.data.size_y=s
        kl.data.energy=lerp(2000,4000,day); kl.data.color=mix3((.36,.6,1),(1,.8,.62),day); key(kl.data,'energy',f); key(kl.data,'color',f); key(kl.data,'size',f); key(kl.data,'size_y',f)
        bg.default_value=(*mix3(NAVY,(.42,.265,.17),sm(23.9,27.5,t)),1); key(bg,'default_value',f)
        ball.location=(S0.x+4.6*sm(19.3,24.2,t),S0.y,S0.z)
        for o,p0,tg2,yaw,ts,sg in blocks:
            u=clamp((t-ts)/1.35); m=sm(0,.80,u); hov=max(tg2.z+.80,1.2); z=lerp(p0.z,hov,sm(0,.45,u)) if u<.8 else lerp(hov,tg2.z,((u-.8)/.2)**1.8)
            x=lerp(p0.x,tg2.x,sm(.16,.8,u)); y=lerp(p0.y,tg2.y,sm(.16,.8,u)); o.location=(x,y,z)
            o.rotation_quaternion=Quaternion((0,0,1),yaw*(1-m))@Quaternion((1,0,0),sg*math.pi/2*sm(.1,.75,u))
        for o,x,ts in vs:
            u=clamp((t-ts)/1.55); z=lerp(0,.88,sm(0,.5,u)) if u<.82 else lerp(.88,.708,((u-.82)/.18)**1.6); o.location=(lerp(x*1.55,x,sm(.1,.75,u)),lerp(2.5,-.03,sm(.3,.82,u)),z); o.rotation_quaternion=Quaternion((0,0,1),.9*(1-sm(0,.9,u))+.12*(t-26))
N=int(round((T1-T0)*FPS))+1
if PROJ:
    J=[]
    def pr(p): q=world_to_camera_view(sc,cam,Vector(p)); return [round(q.x*1920,1),round((1-q.y)*1080,1)]
    sc.render.resolution_x=1920; sc.render.resolution_y=1080
    for i in range(N):
        t=T0+i/FPS; setf(t,1); bpy.context.view_layer.update(); d={'t':round(t,4)}
        if SEG=='A': d['star']=pr(key_l.location)
        else:
            d['ball']=pr(ball.location); r=cam.matrix_world.to_quaternion()@Vector((.33,0,0)); d['ballr']=round(pr(ball.location+r)[0]-d['ball'][0],1)
            y=-.35; d['shop']=pr((-2.2,y,2.93))+pr((2.2,y,0)); d['win']=pr((-1.46,y,2.225))+pr((1.46,y,.705)); d['vx']=[pr((x,y,.35)) for x in(-1,0,1)]
        J.append(d)
    json.dump(J,open(f'{HERE}/proj_{SEG}.json','w')); print('proj',len(J),J[0],J[-1]); sys.exit()
sc.use_nodes=False if hasattr(sc,'use_nodes') else None
for i in range(N):
    t=T0+i/FPS; f=i+1; setf(t,f)
    for o in moving:
        q=o.rotation_quaternion.copy(); pv=o.get('_q')
        if pv is not None and Quaternion(pv).dot(q)<0: o.rotation_quaternion=-q
        o['_q']=list(o.rotation_quaternion); key(o,'location',f); key(o,'rotation_quaternion',f); key(o,'scale',f)
for o,a,b in vis:
    for tt,h in((T0,not(a<=T0)),(a,False),(b,True)):
        if T0<=tt<=T1: o.hide_render=h; o.keyframe_insert('hide_render',frame=math.ceil((tt-T0)*FPS-1e-6)+1)
os.makedirs(OUT,exist_ok=True); frames=[F(t) for t in TIMES] if TIMES else sorted(range(1,N+1),key=lambda f:next(k for k in range(6) if (f-1)%(16>>k if k<5 else 1)==0))
STEP=int(os.environ.get('STEP','1')); frames=[f for f in frames if TIMES or (f-1)%STEP==0]
for n,f in enumerate(frames):
    if n%WN!=WI: continue
    p=os.path.join(OUT,f'{f:04d}.png')
    if os.path.exists(p) and os.path.getsize(p)>0: continue
    sc.frame_set(f); sc.render.filepath=p[:-4]+'.tmp.png'; t=time.time(); bpy.ops.render.render(write_still=True); os.replace(p[:-4]+'.tmp.png',p); print('FRAME',f,round(time.time()-t,1),flush=True)
