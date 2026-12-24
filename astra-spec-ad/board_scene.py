# Storyboard stills: python board_scene.py <shot> <width> <samples> <out.png>
import sys, os, math, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, addon_utils
shot, W, SPP, OUT = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
bpy.ops.wm.read_factory_settings(use_empty=True)
addon_utils.enable('cycles', default_set=True)
import kit
from mathutils import Vector
sc = kit.setup(W, SPP, 24, world=0.0015)
sc.render.film_transparent = False
sc.cycles.max_bounces = 5
white = kit.mat('white', (.82,.81,.79), .45, coat=.15)
black = kit.mat('black', (.012,.012,.014), .22, coat=.6)
clay = kit.mat('clay', (.62,.27,.15), .55)
def add(op, m, loc=(0,0,0), rot=(0,0,0), smooth=True, bevel=0, scale=None, **k):
    op(location=loc, rotation=rot, **k); o = bpy.context.object; o.data.materials.append(m)
    if scale: o.scale = scale
    if bevel: b = o.modifiers.new('b','BEVEL'); b.width = bevel; b.segments = 5; b.limit_method='ANGLE'
    if smooth: bpy.ops.object.shade_smooth()
    return o
P = bpy.ops.mesh
def light(loc, size, power, target=(0,0,0), col=(1,1,1)):
    o = kit.key_light(loc, size, power, target); o.data.color = col; return o
def cam(eye, tgt, lens=75, f=None, focus=None):
    c = kit.camera(); c.data.lens = lens; kit.look_at(c, eye, tgt)
    if f: c.data.dof.use_dof=True; c.data.dof.aperture_fstop=f; c.data.dof.focus_distance=focus or (Vector(eye)-Vector(tgt)).length
    return c
def vase(m, loc, s=1.0):
    prof=[(0,0),(.30,0),(.40,.06),(.58,.35),(.62,.62),(.50,.95),(.27,1.22),(.20,1.42),(.23,1.58),(.29,1.66),(.25,1.65),(.16,1.42),(.0,1.2)]
    n=72; V=[];F=[]
    for r,z in prof:
        for i in range(n): a=2*math.pi*i/n; V.append((r*math.cos(a),r*math.sin(a),z))
    for j in range(len(prof)-1):
        for i in range(n): F.append((j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i))
    me=bpy.data.meshes.new('vase'); me.from_pydata(V,[],F); me.materials.append(m); o=bpy.data.objects.new('vase',me); sc.collection.objects.link(o)
    o.location=loc; o.scale=(s,s,s); q=o.modifiers.new('s','SUBSURF'); q.levels=q.render_levels=2
    for p in me.polygons: p.use_smooth=True
    return o
def night(stars=True):
    sc.world.node_tree.nodes['Background'].inputs[0].default_value=(.0008,.0068,.0205,1)
    if not stars: return
    import random; random.seed(11)
    ms=[]
    for n,c,e in(('b',(.35,.62,1),5),('w',(.9,.95,1),6),('a',(1,.62,.32),5)):
        m=bpy.data.materials.new(n); m.use_nodes=True; p=m.node_tree.nodes['Principled BSDF']; p.inputs['Emission Color'].default_value=(*c,1); p.inputs['Emission Strength'].default_value=e; ms.append(m)
    me={}
    for m in ms:
        o=add(P.primitive_uv_sphere_add,m,(0,-500,0),segments=12,ring_count=8,radius=1); me[m.name]=o.data
    for i in range(170):
        o=bpy.data.objects.new('st',me[random.choice('bbbwwa')]); sc.collection.objects.link(o); y=random.uniform(4,16); k=(y+13)/9
        o.location=(random.uniform(-2.9,2.9)*k,y,random.uniform(-1.6,1.6)*k); r=random.choice((.008,.011,.016,.03)); o.scale=(r,r,r)
if shot in '12': night()
if shot=='1':      # the point: a crescent of light on a sphere in the dark
    add(P.primitive_uv_sphere_add, white, segments=128, ring_count=64, radius=1)
    light((-3.4,3.6,2.6),(1.6,1.6),1700,col=(.72,.86,1)); cam((0,-9,0),(0,0,0),70)
elif shot=='2':    # tell it: ring of capsules, pulsing as a voice waveform
    n=72
    for i in range(n):
        a=2*math.pi*i/n; h=.16+.62*abs(math.sin(a*3)*math.cos(a*5+.6))*(.55+.45*math.sin(a*2+1))
        o=add(P.primitive_cylinder_add, white, (1.75*math.cos(a),0,1.75*math.sin(a)), (0,math.pi/2-a,0), bevel=.03, radius=.045, depth=2*h, vertices=24)
    light((-5,-4,6),(3,3),1500,col=(.72,.86,1)); cam((3.0,-13.2,1.2),(0,0,0),62,f=1.2)
elif shot=='3':    # show it: down a lens barrel, the vase held in the glass
    for i,(r,y) in enumerate([(2.1,0),(1.82,.5),(1.55,1.0),(1.3,1.5)]):
        add(P.primitive_torus_add, black, (0,y,0),(math.pi/2,0,0), major_radius=r, minor_radius=.17, major_segments=160, minor_segments=32)
    vase(clay,(0,5.2,-1.05),.92); add(P.primitive_cylinder_add, white,(0,5.2,-2.05),bevel=.04,radius=1.0,depth=2,vertices=96)
    bd=add(P.primitive_plane_add, white,(0,9,0),(math.pi/2,0,0),size=14)
    light((-5,-4,5),(3,3),900); light((-3,3.6,4),(2,2),420,target=(0,5.2,0),col=(1,.86,.72)); cam((0,-8,.0),(0,2,0),62,f=1.0,focus=13)
elif shot in('5','6'):
    add(P.primitive_plane_add, white, size=80)
    import random; random.seed(4)
    if shot=='5':  # leave it: blocks assemble, one low light sweeps round like a sundial
        for x in range(6):
            for z in range(4):
                if random.random()<(.28+.2*z): continue
                dz=0 if random.random()>.25 else random.uniform(.2,.8)
                add(P.primitive_cube_add, white,((x-2.5)*.74,0+(.0 if dz==0 else -.3),.36+z*.74+dz),(0,0,0 if dz==0 else .4),bevel=.05,size=.7)
        add(P.primitive_uv_sphere_add, black,(2.9,-1.3,.33),segments=96,ring_count=48,radius=.33)
        light((-7,-2.5,2.6),(.9,.9),1500,target=(0,0,1),col=(.36,.6,1)); night(False); cam((4.4,-13.2,5.4),(.25,0,1.75),58,f=2)
    else:          # wake up to it: morning, blocks have become a shopfront
        for x in range(6):
            for z in range(4):
                if z in(1,2) and 1<=x<=4 : continue
                add(P.primitive_cube_add, white,((x-2.5)*.74,0,.36+z*.74),bevel=.05,size=.7)
        for x,m,s in((-1.0,white,.55),(0,clay,.72),(1.0,black,.55)): vase(m,(x,-.05,.71),s)
        light((-7,-6,6),(1.6,1.6),3300,target=(0,0,1),col=(1,.8,.62)); cam((0,-13.4,2.9),(0,0,1.95),58,f=2)
        sc.world.node_tree.nodes['Background'].inputs[0].default_value=(.10,.07,.06,1)
sc.render.filepath=OUT; t=time.time(); bpy.ops.render.render(write_still=True); print('SHOT',shot,round(time.time()-t,1),'s')
