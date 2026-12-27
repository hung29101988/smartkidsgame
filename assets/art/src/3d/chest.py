# 寶箱（3D）。用法：Blender -b -P chest.py -- closed|open 輸出.png 闊度 samples threads
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(sys.argv[sys.argv.index("-P")+1])))
from kit import *
import random
a=sys.argv[sys.argv.index("--")+1:]; OPEN=a[0]=="open"; out,size,spp,thr=a[1],int(a[2]),int(a[3]),int(a[4])
WOOD=mat("wood","#b5652b",rough=.5,col2="#d98a45",z0=0,z1=1.6); WOOD2=mat("wood2","#8a4719",rough=.55); GOLD=mat("gold","#ffc02e",rough=.22,coat=.6); DARK=mat("dark","#4a2108",rough=.8,coat=0); GEM=mat("gem","#ff3b6b",rough=.08,coat=1,emit=.15)
W,Dp,H=1.25,.85,.95
def box(c,s,m,b=.06):
    bpy.ops.mesh.primitive_cube_add(size=2,location=c); o=bpy.context.object; o.scale=s; bpy.ops.object.transform_apply(location=False,rotation=False,scale=True); q=o.modifiers.new("b","BEVEL"); q.width=b; q.segments=4; return fin(o,m)
box((0,0,H/2),(W,Dp,H/2),WOOD,.08)
for z in (.33,.63): box((0,-Dp-.002,z),(W*.99,.012,.014),WOOD2,.005)
for x in (-.86,.86): box((x,0,H/2),(.12,Dp+.05,H/2+.03),GOLD,.04)
box((0,0,.08),(W+.05,Dp+.05,.09),GOLD,.04); box((0,0,H-.05),(W+.05,Dp+.05,.08),GOLD,.04)
hinge=bpy.data.objects.new("hinge",None); sc.collection.objects.link(hinge); hinge.location=(0,Dp,H); hinge.parent=root
def lid(x0,x1,r,m,cap=True):   # 半圓蓋，座標相對鉸位
    n=24; v=[]; f=[]
    for x in (x0,x1):
        for i in range(n+1): t=math.pi*i/n; v.append((x,-Dp+math.cos(t)*r,math.sin(t)*r*.86))
    for i in range(n): f.append((i,i+1,n+2+i,n+1+i))
    f+= [tuple(range(n,-1,-1)),tuple(range(n+1,2*n+2)),(0,n+1,2*n+1,n)]
    o=mesh("lid",v,f,m); o.parent=hinge; b=o.modifiers.new("b","BEVEL"); b.width=.03; b.segments=3; b.limit_method="ANGLE"; return o
lid(-W,W,Dp,WOOD); [lid(x-.12,x+.12,Dp+.05,GOLD) for x in (-.86,.86)]
o=box((0,-Dp*2-.03,.02),(.2,.06,.24),GOLD,.05); o.parent=hinge; g=ball((0,-Dp*2-.10,.02),(.09,.06,.11),GEM); g.parent=hinge
if OPEN:
    hinge.rotation_euler=(rad(-72),0,0); random.seed(4)
    box((0,0,H-.02),(W-.12,Dp-.12,.06),DARK,.02)
    ball((0,.0,H-.08),(1.0,.62,.34),mat('g2','#d9820e',rough=.4))
    for i in range(46):
        t=random.random()*math.tau; q=random.random()**.5; x,y=math.cos(t)*q*1.02,math.sin(t)*q*.64; z=H+.0+.31*(1-q*q)
        bpy.ops.mesh.primitive_cylinder_add(vertices=32,radius=.2,depth=.06,location=(x,y,z),rotation=(random.uniform(-.15,.6),random.uniform(-.4,.4),0)); c=bpy.context.object; b=c.modifiers.new("b","BEVEL"); b.width=.014; b.segments=2; fin(c,GOLD)
root.rotation_euler=(0,0,rad(-20))
def area(loc,e,sz,col,tgt=(0,0,.8)): l=bpy.data.lights.new("l","AREA"); l.energy=e; l.size=sz; l.color=col; o=bpy.data.objects.new("l",l); o.location=loc; o.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat("-Z","Y").to_euler(); sc.collection.objects.link(o)
area((-3.2,-4,5),290,2.6,(1,.96,.88)); area((4,-3.4,2),120,4,(.85,.92,1)); area((2.6,3.4,4),300,2,(1,.9,.7))
w=bpy.data.worlds.new("w"); sc.world=w; w.use_nodes=True; w.node_tree.nodes["Background"].inputs[0].default_value=(.85,.92,1,1); w.node_tree.nodes["Background"].inputs[1].default_value=.55
cam=bpy.data.cameras.new("c"); cam.lens=100; co=bpy.data.objects.new("c",cam); co.location=(0,-11,4.2); co.rotation_euler=(Vector((0,0,1.12))-co.location).to_track_quat("-Z","Y").to_euler(); sc.collection.objects.link(co); sc.camera=co
r=sc.render; r.engine="CYCLES"; sc.cycles.samples=spp; sc.cycles.use_denoising=True; sc.cycles.adaptive_threshold=.03; sc.cycles.max_bounces=5; r.threads_mode="FIXED"; r.threads=thr
r.film_transparent=True; r.resolution_x=r.resolution_y=size; r.image_settings.file_format="PNG"; r.image_settings.color_mode="RGBA"; sc.view_settings.view_transform="Standard"; r.filepath=out; bpy.ops.render.render(write_still=True)
