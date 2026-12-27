# 立體城堡：Blender -b -P castle.py -- <0-5|open> 輸出資料夾 闊度 samples threads → castle{K}.png（全部）＋ castle{K}f.png（女孩前面嗰排城齒）
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(sys.argv[sys.argv.index("-P")+1])))
from kit import *
import random
A=sys.argv[sys.argv.index("--")+1:]; OPEN=A[0]=="open"; K=5 if OPEN else int(A[0]); OUT,W,SPP,THR=A[1],int(A[2]),int(A[3]),int(A[4]); random.seed(3)
ST=[["#c9b79a","#d8c8ac","#bda98a"],["#d6cbb8","#e4dbca","#c7baa4"],["#dfd4c2","#ece4d6","#cfc2ae"],["#e8dccb","#f4ebdd","#d9cbb8"],["#ece6ee","#f8f3f9","#dcd4e2"],["#f3ebff","#fffaff","#e2d6f4"]][K]
RF=[("#b5643a","#d98a52"),("#c93a2e","#f06a4a"),("#c4302c","#f5604a"),("#2f6fd6","#5fa6ff"),("#7a3fd0","#a873f5"),("#e9a312","#ffd84a")][K]
S_=[mat("s%d"%i,c,rough=.75,coat=0) for i,c in enumerate(ST)]; MOR=mat("mor","#a08f78" if K<4 else "#b9a9c9",rough=.9,coat=0)
ROOF=mat("rf",RF[0],rough=.3,col2=RF[1],z0=2.6,z1=3.6); GOLD=mat("g","#ffc62e",rough=.18,coat=1); WOOD=mat("wd","#8a5228",rough=.55); WOOD2=mat("wd2","#a5683a",rough=.55); IRON=mat("ir","#4a4250",rough=.35); WIN=mat("wi","#ffe07a",emit=1.3); DARK=mat("dk","#3a2c4a",rough=.6); POLE=mat("po","#8a5a30",rough=.5)
front=[]; B={}
def box(c,s,m,rot=0): B.setdefault(m.name,(m,[],[])); _,v,f=B[m.name]; n=len(v); ca,sa=math.cos(rot),math.sin(rot); v+=[(c[0]+x*ca-y*sa,c[1]+x*sa+y*ca,c[2]+z) for z in (-s[2]/2,s[2]/2) for x,y in ((-s[0]/2,-s[1]/2),(s[0]/2,-s[1]/2),(s[0]/2,s[1]/2),(-s[0]/2,s[1]/2))]; f+=[tuple(n+i for i in q) for q in ((3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7))]
def flush(tag=False,bev=.022):
    for m,v,f in B.values():
        o=mesh("bx",v,f,m); [setattr(p,"use_smooth",False) for p in o.data.polygons]; b=o.modifiers.new("b","BEVEL"); b.width=bev; b.segments=3; tag and front.append(o)
    B.clear()
def wall(x0,x1,y,z0,z1,h=.19,skip=None):          # 前面一塊塊磚，後面實心
    n=round((z1-z0)/h); h=(z1-z0)/n
    for j in range(n):
        x=x0-(.14 if j%2 else 0)
        while x<x1-.01:
            w=random.uniform(.26,.34); a,b=max(x,x0),min(x+w,x1); x+=w; zc=z0+(j+.5)*h
            if x1-b<.09: b=x1; x=x1
            if b-a<.05 or (skip and skip((a+b)/2,zc)): continue
            box(((a+b)/2,y+random.uniform(-.012,.008),zc),(b-a-.012,.14,h-.012),random.choice(S_))
    flush(); box(((x0+x1)/2,y+.42,(z0+z1)/2),(x1-x0-.02,.80,z1-z0),MOR); flush()
def merlons(x0,x1,y,z,n,tag=False):
    w=(x1-x0)/(2*n-1); box(((x0+x1)/2,y,z+.05),(x1-x0+.08,.22,.10),S_[1]); 
    for i in range(n): box((x0+w*(2*i+.5),y,z+.20),(w,.20,.22),S_[i%2]); K>=4 and box((x0+w*(2*i+.5),y,z+.325),(w+.03,.23,.045),GOLD)
    flush(tag,.03)
def ring(r,x,y,z0,z1,h=.19,n=12):
    k=round((z1-z0)/h); h=(z1-z0)/k
    for j in range(k):
        for i in range(n): t=(i+(j%2)*.5)/n*math.tau; box((x+math.cos(t)*(r-.05),y+math.sin(t)*(r-.05),z0+(j+.5)*h),(.10,math.tau*r/n*.97,h-.012),random.choice(S_),t)
    flush(); cyl(r-.03,x,y,z0,z1,MOR)
def cyl(r,x,y,z0,z1,m,r2=None): bpy.ops.mesh.primitive_cone_add(vertices=48,radius1=r,radius2=r if r2 is None else r2,depth=z1-z0,location=(x,y,(z0+z1)/2)); o=bpy.context.object; fin(o,m); b=o.modifiers.new("b","BEVEL"); b.width=.02; b.segments=3; b.limit_method="ANGLE"; return o
def flag(x,y,z,c,l=.5):
    tube([(x,y,z),(x,y,z+l)],.022,POLE); ball((x,y,z+l),(.04,)*3,GOLD,seg=16); m=mat("f"+c,c,rough=.5); v=[];f=[]
    for i in range(9): t=i/8; w=.115*(1-t*.75); yy=y-.03*math.sin(t*6); v+=[(x+.02+t*.36,yy,z+l-.15-w-.02*math.sin(t*5)),(x+.02+t*.36,yy,z+l-.15+w-.02*math.sin(t*5))]
    for i in range(8): f.append((2*i,2*i+2,2*i+3,2*i+1))
    o=mesh("fl",v,f,m,1); q=o.modifiers.new("t","SOLIDIFY"); q.thickness=.02
def win(x,y,z,w=.11,h=.17):
    ball((x,y,z+h*.5),(w+.045,.05,w+.045),S_[1]); box((x,y,z),(2*w+.09,.09,h),S_[1]); flush(); ball((x,y-.035,z+h*.5),(w,.04,w),WIN); box((x,y-.045,z),(2*w,.06,h),WIN); flush(bev=.005); tube([(x,y-.085,z-h*.45),(x,y-.085,z+h*.5+w*.9)],.013,IRON); tube([(x-w,y-.085,z+h*.35),(x+w,y-.085,z+h*.35)],.013,IRON)
WT=2.05; DW=.36; DZ=.78                       # 牆高、門闊一半、門拱中心
door=lambda x,z: abs(x)<DW+.05 and z<DZ or (x*x+(z-DZ)**2)<(DW+.05)**2
wall(-.80,.80,-.30,0,WT,skip=door)
for s in (-1,1):                               # 圓塔
    ring(.30,s*.84,-.22,0,2.30); cyl(.35,s*.84,-.22,2.28,2.42,S_[1]); K>=4 and cyl(.362,s*.84,-.22,2.40,2.45,GOLD)
    cyl(.41,s*.84,-.22,2.42,3.18,ROOF,.02); ball((s*.84,-.22,3.19),(.055,)*3,GOLD,seg=20)
    win(s*.84,-.53,1.72,.075,.14); K>=3 and win(s*.84,-.53,1.02,.075,.14)
    if K>=1: flag(s*.84,-.22,3.18,["","#43b05c","#43b05c","#ff5d8f","#ffb820","#ff5d8f"][K] if s<0 else ["","#3a7ad6","#3a7ad6","#ffb820","#36b3f0","#36b3f0"][K],.46)
KT=WT
if K>=2: KT=2.90; wall(-.52,.52,-.12,WT-.1,KT); win(-.24,-.21,2.52,.085,.14); win(.24,-.21,2.52,.085,.14); merlons(-.80,.80,-.32,WT,5); merlons(-.56,.56,-.16,KT,4,True)
else: merlons(-.80,.80,-.32,WT,5,True)
# 門
for i in range(11):
    t=math.pi*i/10; box((math.cos(t)*(DW+.09),-.36,DZ+math.sin(t)*(DW+.09)),(.17,.20,.135),GOLD if K>=5 and i%5==0 else S_[i%2],0) if False else None
for i in range(9): t=math.pi*(i+.5)/9; o=ball((math.cos(t)*(DW+.08),-.37,DZ+math.sin(t)*(DW+.08)),(.10,.09,.085),S_[1 if i%2 else 2],(0,-t,0),20)
for s in (-1,1):
    for j in range(4): box((s*(DW+.08),-.37,.10+j*.19),(.18,.18,.175),S_[1 if j%2 else 2])
flush()
def leafdoor(s,ang):
    n=4; w=DW/n
    for i in range(n):
        xi=(i+.5)*w; top=DZ+math.sqrt(max(0,DW*DW-(DW-xi)**2 if False else DW*DW-xi*xi)); d=DW-xi; x=s*(DW-math.cos(ang)*d); y=-.34-math.sin(ang)*d; box((x,y,top/2),(w*.95,.06,top),WOOD if i%2 else WOOD2,-s*ang if s>0 else ang*-s)
    flush(bev=.01)
    for z in (.28,.72): tube([(s*DW,-.385,z),(s*(DW-math.cos(ang)*DW*.86),-.385-math.sin(ang)*DW*.86,z)],.028,IRON)
    ball((s*(DW-math.cos(ang)*DW*.86),-.40-math.sin(ang)*DW*.86,.52),(.045,)*3,GOLD,seg=20)
box((0,-.24,.6),(.8,.04,1.2),WIN if OPEN else DARK); flush()
[leafdoor(s,1.25 if OPEN else 0) for s in (-1,1)]
if K>=3:                                       # 彩旗
    P=[(x,-.44,1.80-.16*(1-(x/.52)**2)) for x in [-.52+i*1.04/20 for i in range(21)]]; tube(P,.012,POLE)
    for i,c in enumerate(["#ff5d8f","#ffc62e","#36b3f0","#5ccf5c","#a873f5"]):
        x=-.40+i*.20; z=1.80-.16*(1-(x/.52)**2); o=mesh("bt",[(x-.075,-.45,z),(x+.075,-.45,z),(x,-.45,z-.17)],[(0,1,2)],mat("b%d"%i,c,rough=.5)); q=o.modifiers.new("t","SOLIDIFY"); q.thickness=.02
if K>=5:
    for x,z,r in ((0,1.40,.13),):
        v=[(x+math.sin(i*math.pi/5)*(r if i%2==0 else r*.48),y,z+math.cos(i*math.pi/5)*(r if i%2==0 else r*.48)) for y in (-.47,-.40) for i in range(10)]; o=mesh("st",v,[tuple(range(10)),tuple(range(10,20))[::-1]]+[(i,10+i,10+(i+1)%10,(i+1)%10) for i in range(10)],GOLD); [setattr(p,"use_smooth",False) for p in o.data.polygons]; b=o.modifiers.new("b","BEVEL"); b.width=.015; b.segments=3
G1=mat("bu","#3f9f35",rough=.8,col2="#7fd14e",z0=0,z1=.4)
for s in (-1,1):                               # 門口矮樹、花
    for dx,r in ((.60,.13),(.76,.17),(.95,.14)): ball((s*dx,-.62,r*.7),(r,r*.8,r),G1,seg=24)
    K>=1 and [ball((s*dx,-.77,z),(.04,)*3,mat("fw%d"%i,c,rough=.5),seg=14) for i,(dx,z,c) in enumerate(((.62,.12,"#ff7fb0"),(.78,.2,"#ffe05a"),(.92,.11,"#ffffff")))]
# 燈、鏡頭
def area(loc,e,sz,col,tgt=(0,0,1.6)): l=bpy.data.lights.new("l","AREA"); l.energy=e; l.size=sz; l.color=col; o=bpy.data.objects.new("l",l); o.location=loc; o.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat("-Z","Y").to_euler(); sc.collection.objects.link(o)
root.rotation_euler=(0,0,rad(5))
area((-4,-5.5,5.5),520,2.6,(1,.96,.88)); area((5,-4.5,2.5),170,4,(.86,.92,1)); area((2.5,4,5),380,2,(1,.95,.85))
w=bpy.data.worlds.new("w"); sc.world=w; w.use_nodes=True; w.node_tree.nodes["Background"].inputs[0].default_value=(.9,.95,1,1); w.node_tree.nodes["Background"].inputs[1].default_value=.5
cam=bpy.data.cameras.new("c"); cam.type="ORTHO"; cam.ortho_scale=5.3; co=bpy.data.objects.new("c",cam); T_=Vector((.04,0,2.50)); co.location=T_+Vector((0,-12,1.7)); co.rotation_euler=(T_-co.location).to_track_quat("-Z","Y").to_euler(); sc.collection.objects.link(co); sc.camera=co
r=sc.render; r.engine="CYCLES"; sc.cycles.samples=SPP; sc.cycles.use_denoising=True; sc.cycles.adaptive_threshold=.03; sc.cycles.max_bounces=4; r.threads_mode="FIXED"; r.threads=THR
r.film_transparent=True; r.resolution_x=W; r.resolution_y=W*2; r.image_settings.file_format="PNG"; r.image_settings.color_mode="RGBA"; sc.view_settings.view_transform="Standard"
nm="castle"+A[0]; r.filepath=os.path.join(OUT,nm+".png"); bpy.ops.render.render(write_still=True)
if not OPEN:
    for o in bpy.data.objects:
        if o.type in("MESH","CURVE") and o not in front: o.hide_render=True
    r.filepath=os.path.join(OUT,nm+"f.png"); bpy.ops.render.render(write_still=True)
