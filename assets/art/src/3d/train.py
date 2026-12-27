# 立體火車：Blender -b -P train.py -- <loco|wagon1-5|ball|star|tree> 輸出資料夾 闊度 samples threads
# loco 出兩張：loco.png（成架）＋ locof.png（近鏡嗰塊車門，遮住女仔下半身）
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(sys.argv[sys.argv.index("-P")+1])))
from kit import *
A=sys.argv[sys.argv.index("--")+1:]; W_,OUT,SIZE,SPP,THR=A[0],A[1],int(A[2]),int(A[3]),int(A[4])
RED=mat("r","#e02a34",rough=.22,coat=.8); RD=mat("rd","#b3182a",rough=.3,coat=.5); GOLD=mat("g","#ffc02e",rough=.18,coat=1); BLU=mat("b","#2f7be8",rough=.25,coat=.7); TIRE=mat("t","#3b3a4a",rough=.4,coat=.3); CREAM=mat("c","#fff1d6",rough=.4); BLK=mat("k","#1c0f0c",rough=.06,coat=1); SHN=mat("s","#ffffff",emit=1.5); PINK=mat("p","#ff9d92",rough=.6,coat=0); LINE=mat("l","#4a2418",rough=.5); WHT=mat("w","#ffffff",rough=.4)
front=[]
def bev(o,w=.05,n=4,flat=True):
    if flat: [setattr(p,"use_smooth",False) for p in o.data.polygons]
    b=o.modifiers.new("b","BEVEL"); b.width=w; b.segments=n; b.limit_method="ANGLE"; return o
def box(c,s,m,w=.05): x,y,z=[q/2 for q in s]; return bev(mesh("b",[(c[0]+a*x,c[1]+b*y,c[2]+d*z) for d in(-1,1) for a,b in((-1,-1),(1,-1),(1,1),(-1,1))],[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],m),w)
def cyl(c,r,l,m,ax="z",r2=None,w=.03): bpy.ops.mesh.primitive_cone_add(vertices=64,radius1=r,radius2=r if r2 is None else r2,depth=l,location=c,rotation={"z":(0,0,0),"x":(0,rad(90),0),"y":(rad(90),0,0)}[ax]); return bev(fin(bpy.context.object,m),w,3,False)
def wheel(x,y,r,m=RED,n=6):
    cyl((x,y,r),r,.16,TIRE,"y"); cyl((x,y-.05,r),r*.78,.12,m,"y"); [tube([(x,y-.12,r),(x+math.cos(i/n*math.tau)*r*.68,y-.12,r+math.sin(i/n*math.tau)*r*.68)],r*.07,GOLD) for i in range(n)]; ball((x,y-.13,r),(r*.22,.07,r*.22),GOLD,seg=24)
yaw=0; aspect=1
if W_=="loco":
    yaw=22
    cyl((-.50,0,1.02),.50,1.70,RED,"x",w=.06); [cyl((x,0,1.02),.515,.09,GOLD,"x",w=.02) for x in (-1.22,-.55,.18)]; cyl((-1.37,0,1.02),.46,.10,CREAM,"x",w=.04)
    for s in (-1,1): ball((-1.43,s*.17,1.12),(.03,.075,.09),BLK,seg=24); ball((-1.46,s*.17-.03,1.155),(.012,.026,.028),SHN,seg=12); ball((-1.43,s*.30,.98),(.02,.075,.045),PINK,seg=20)
    tube([(-1.435,-.11,.94),(-1.44,0,.88),(-1.435,.11,.94)],.02,LINE,rads=[.7,1,.7])
    cyl((-.98,0,1.66),.13,.40,TIRE,r2=.17); cyl((-.98,0,1.90),.24,.14,GOLD,w=.05); ball((-.32,0,1.50),(.21,.21,.22),GOLD); cyl((.02,0,1.56),.05,.16,GOLD); ball((.02,0,1.66),(.08,.08,.07),GOLD,seg=24)
    box((-.02,0,.48),(2.75,.86,.18),BLU,.06); box((-1.42,0,.42),(.14,1.02,.28),RD,.05); [cyl((-1.55,s*.30,.44),.10,.12,GOLD,"x") for s in (-1,1)]
    [tube([(-1.45,s*.05*i,.36),(-1.72,s*.09*i,.06)],.035,GOLD) for i in range(0,6) for s in (-1,1)]
    box((.90,.42,.92),(1.16,.10,.78),RED); box((.34,0,1.0),(.10,.92,.94),RED); box((1.45,0,.92),(.10,.92,.78),RED)
    n0=set(bpy.data.objects); box((.90,-.44,.92),(1.20,.12,.80),RED,.06); tube([(.30,-.46,1.34),(.90,-.47,1.33),(1.50,-.46,1.34)],.06,GOLD); 
    o=mesh("st",[(.90+math.sin(i*math.pi/5)*(.24 if i%2==0 else .115),y,.92+math.cos(i*math.pi/5)*(.24 if i%2==0 else .115)) for y in (-.56,-.48) for i in range(10)],[tuple(range(10)),tuple(range(10,20))[::-1]]+[(i,10+i,10+(i+1)%10,(i+1)%10) for i in range(10)],GOLD); bev(o,.02,3); front+=list(set(bpy.data.objects)-n0)
    for s in (1,-1): wheel(-1.05,s*.44,.26); wheel(-.42,s*.44,.36); wheel(.36,s*.44,.36); wheel(1.10,s*.44,.36)
    tube([(-.42,-.60,.36),(1.10,-.60,.36)],.045,CREAM); [ball((x,-.62,.36),(.07,.05,.07),GOLD,seg=20) for x in (-.42,.36,1.10)]
    BOX=(-1.78,1.62,0,2.05)
elif W_.startswith("wagon"):
    k=int(W_[5])-1; a,b=[("#ff8a1f","#d9620a"),("#ffc21f","#db9500"),("#4cbf4a","#2b8f35"),("#36a5f0","#1b75c4"),("#a565ee","#7638c4")][k]; M=mat("m",a,rough=.25,coat=.7); D=mat("d",b,rough=.3,coat=.6)
    S_,T=1.0,.13; z0=.42                              # 方框（中間放字卡）＋底盤＋車輪
    box((0,.12,z0+S_),(2*S_-.1,.06,2*S_-.1),CREAM,.02)
    for x,z,sx,sz in ((0,z0+T/2,2*S_,T),(0,z0+2*S_-T/2,2*S_,T),(-S_+T/2,z0+S_,T,2*S_-.02),(S_-T/2,z0+S_,T,2*S_-.02)): box((x,0,z),(sx,.34,sz),M,.055)
    [ball((x*(S_-.07),-.17,z0+S_+z*(S_-.07)),(.05,.035,.05),GOLD,seg=20) for x in (-1,1) for z in (-1,1)]
    box((0,0,.34),(2.0,.5,.16),D,.05); [cyl((s*1.06,0,.34),.06,.16,GOLD,"x") for s in (-1,1)]; [wheel(s*.56,-.20,.29,M) for s in (-1,1)]
    BOX=(-1.14,1.14,0,2.44)
else:
    def face(c,y,dx,r,k=1): 
        for s in (-1,1): ball((s*dx,y,c),(r,.05,r*1.18),BLK,seg=32); ball((s*dx+r*.3,y-.045,c+r*.45),(r*.33,.02,r*.33),SHN,seg=14); ball((s*(dx+.17*k),y+.03,c-.15*k),(.085*k,.03,.055*k),PINK,seg=20)
        tube([(q*.13*k,y-.01,c-.17*k-(1-q*q)*.09*k) for q in (-1,-.5,0,.5,1)],.02*k,LINE)
    if W_=="ball":
        o=ball((0,0,1),(1,1,1),WHT,seg=96); C=[RED,mat("y","#ffc62e",rough=.25,coat=.7),BLU,mat("gn","#3fb54a",rough=.25,coat=.7)]; [o.data.materials.append(c) for c in C]; o.rotation_euler=(rad(24),rad(20),0)
        for p in o.data.polygons: q=(math.atan2(p.center.y,p.center.x)/math.tau*8)%8; p.material_index=0 if int(q)%2 or abs(p.center.z)>.93 else 1+int(q)//2
        face(1.02,-.985,.27,.11); BOX=(-1.02,1.02,-.02,2.02)
    elif W_=="star":
        v=[];k=10
        for y,s in ((-.34,.72),(-.18,1),(.18,1),(.34,.72)): v+=[(math.sin(i/k*math.tau)*(1.08 if i%2==0 else .60)*s,y,1.08+math.cos(i/k*math.tau)*(1.08 if i%2==0 else .60)*s) for i in range(k)]
        o=mesh("star",v,[tuple(range(k))[::-1],tuple(range(3*k,4*k))]+[(j*k+i,j*k+(i+1)%k,(j+1)*k+(i+1)%k,(j+1)*k+i) for j in range(3) for i in range(k)],mat("sy","#ffb81f",rough=.25,coat=.7,col2="#ffe45c",z0=.3,z1=2)); b=o.modifiers.new("b","BEVEL"); b.width=.11; b.segments=6; face(1.10,-.345,.22,.10,.95); BOX=(-1.05,1.05,.15,2.12)
    else:
        G=mat("gt","#2f9a3e",rough=.7,col2="#86d950",z0=.8,z1=3.2,coat=.05); cyl((0,0,.40),.17,.9,mat("tr","#8a5a30",rough=.7),r2=.13)
        for x,y,z,r in ((0,0,1.35,.72),(-.42,.05,1.15,.5),(.42,.05,1.15,.5),(-.26,.05,1.85,.52),(.28,.05,1.85,.5),(0,0,2.30,.48)): ball((x,y,z),(r,r*.9,r),G)
        [ball((x,y,z),(.09,)*3,RED,seg=20) for x,y,z in ((-.55,-.42,1.3),(.52,-.42,1.02),(.38,-.42,1.95),(-.30,-.44,2.02),(.1,-.44,2.42))]; face(1.45,-.70,.20,.095,.95); BOX=(-.95,.95,0,2.80)
root.rotation_euler=(0,0,rad(yaw)); x0,x1,z0,z1=BOX
def area(loc,e,sz,col,tgt=(0,0,1.0)): l=bpy.data.lights.new("l","AREA"); l.energy=e; l.size=sz; l.color=col; o=bpy.data.objects.new("l",l); o.location=loc; o.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat("-Z","Y").to_euler(); sc.collection.objects.link(o)
area((-3.4,-4.6,4.8),300,2.8,(1,.97,.9)); area((4.2,-3.8,2),120,4,(.88,.94,1)); area((2.6,3.4,4.4),330,2,(1,.95,.85))
w=bpy.data.worlds.new("w"); sc.world=w; w.use_nodes=True; w.node_tree.nodes["Background"].inputs[0].default_value=(.9,.95,1,1); w.node_tree.nodes["Background"].inputs[1].default_value=.6
cam=bpy.data.cameras.new("c"); cam.type="ORTHO"; bw,bh=x1-x0,z1-z0+(.25 if yaw else .06); cam.ortho_scale=max(bw,bh)*1.03; co=bpy.data.objects.new("c",cam); T_=Vector(((x0+x1)/2,0,(z0+z1)/2)); co.location=T_+Vector((0,-12,1.9 if yaw else .5)); co.rotation_euler=(T_-co.location).to_track_quat("-Z","Y").to_euler(); sc.collection.objects.link(co); sc.camera=co
r=sc.render; r.engine="CYCLES"; sc.cycles.samples=SPP; sc.cycles.use_denoising=True; sc.cycles.adaptive_threshold=.03; sc.cycles.max_bounces=4; r.threads_mode="FIXED"; r.threads=THR
r.film_transparent=True; r.resolution_x=SIZE; r.resolution_y=int(SIZE*bh/bw); r.image_settings.file_format="PNG"; r.image_settings.color_mode="RGBA"; sc.view_settings.view_transform="Standard"
r.filepath=os.path.join(OUT,W_+".png"); bpy.ops.render.render(write_still=True)
if front:
    for o in bpy.data.objects:
        if o.type in("MESH","CURVE") and o not in front: o.hide_render=True
    r.filepath=os.path.join(OUT,W_+"f.png"); bpy.ops.render.render(write_still=True)
