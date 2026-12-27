# 六隻怪獸（3D）。用法：Blender -b -P monsters.py -- 編號1-6 姿勢 輸出資料夾 闊度 samples threads 傷勢,傷勢…
# 傷勢 0-5：眼淚→膠布→肚腩繃帶→膠布→眼淚；輸出 m{編號}-{姿勢}-{傷勢}.png
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(sys.argv[sys.argv.index("-P")+1])))
from kit import *
a=sys.argv[sys.argv.index("--")+1:]; K,pose,out,size,spp=int(a[0]),a[1],a[2],int(a[3]),int(a[4]); HITS=[int(x) for x in a[6].split(",")]
M=[None,
 dict(c=("#3fae3a","#a4ea5c"),lid="#4fb63c",belly="#d2f59a",spot="#2c8f3c",dark="#1f6a34",iris="#e8203c",ring="#7d0a20",r=(1.0,.94,1.05),eyes=1,horn="one"),
 dict(c=("#2468d8","#7fd0ff"),lid="#3f8cec",belly="#d3f0ff",spot="#1c52b8",dark="#173f8c",iris="#ff8a1f",ring="#8c3a00",r=(.98,.92,1.12),eyes=2,tent=1,fins=1),
 dict(c=("#f09a12","#ffe75e"),lid="#f7b524",belly="#fff6c4",spot="#e07f0c",dark="#9a5206",iris="#e0319a",ring="#7a0a50",r=(.95,.90,1.10),eyes=3,spikes="#ff6a3d"),
 dict(c=("#7038d0","#c99cff"),lid="#8a55e4",belly="#efe0ff",spot="#5a28b4",dark="#3f1a86",iris="#58d62e",ring="#1f6a10",r=(1.0,.94,.98),eyes=2,horn="devil",wing=("#54249e","#a56cf0")),
 dict(c=("#cf2430","#ff8562"),lid="#e2453f",belly="#ffe0c4",spot="#a81626",dark="#76101c",iris="#ffb81f",ring="#8c4300",r=(1.08,.98,1.0),eyes=2,horn="bull",spikes="#ffb52e",wing=("#8c1420","#ff7a45"),fang4=1),
 dict(c=("#2b3654","#7f97c8"),lid="#465680",belly="#b9c9ea",spot="#1f2842",dark="#141a2e",iris="#ff2f48",ring="#6e0014",r=(1.08,.98,1.08),eyes=3,horn="crown",tent=1,wing=("#1b2036","#5a4a9c"),fang4=1)][K]
P={ "idle":dict(lid=15,mouth=.13,wide=33,gaze=(-8,-4),sq=1,arm=0,tilt=0),
    "attack":dict(lid=19,mouth=.36,wide=33,gaze=(-10,-4),sq=1.05,arm=75,tilt=-8),
    "hurt":dict(lid=None,mouth=.2,wide=17,gaze=(0,0),sq=.88,arm=60,tilt=11) }[pose]
GREEN=mat("green",M["c"][0],sss=.12,col2=M["c"][1],z0=.1,z1=2.2); LID=mat("lid",M["lid"],sss=.1); BELLY=mat("belly",M["belly"],sss=.1); SPOT=mat("spot",M["spot"],rough=.45)
DARK=mat("brow",M["dark"],rough=.5); WHITE=mat("eye","#ffffff",rough=.12,coat=.8); IRIS=mat("iris",M["iris"],rough=.2,coat=1,emit=.12); RING=mat("ring",M["ring"],rough=.2,coat=1); BLACK=mat("pupil","#12060c",rough=.08,coat=1)
SHINE=mat("shine","#ffffff",emit=2.2); MOUTH=mat("mouth","#6b0f2a",rough=.5); TONGUE=mat("tongue","#ff6f8c",rough=.35,sss=.1); TOOTH=mat("tooth","#fffaf0",rough=.2,coat=.6); HORN=mat("horn","#d8923a",rough=.4,col2="#ffe6a8",z0=2.1,z1=2.9); RIDGE=mat("ridge","#d39a45")
RX,RY,RZ=M['r']; C=Vector((0,0,.15+RZ)); TOP=C.z+RZ-2.25; GOLD=mat('gold','#ffc02e',rough=.22,coat=.6)
def S(az,el,s=1):   # 身體表面上嘅一點；az 左右，el 上下（度）
    x,y=rad(az),rad(el); return C+Vector((math.sin(x)*math.cos(y)*RX,-math.cos(x)*math.cos(y)*RY,math.sin(y)*RZ))*s
ball(C,(RX,RY,RZ),GREEN,seg=96)
def patch(caz,cel,ra,re,m,s=1.004,rot=0,n=40,k=8,shape=None):
    v=[S(caz,cel,s+.006)]; f=[]
    for j in range(1,k+1):
        for i in range(n):
            t=i/n*math.tau; r=j/k; x,y=(shape(t,r) if shape else (math.cos(t)*ra*r,math.sin(t)*re*r)); cr,sr=math.cos(rot),math.sin(rot); v.append(S(caz+x*cr-y*sr,cel+x*sr+y*cr,s+.006*(1-r*r)-(.012 if j==k else 0)))
    for i in range(n): f.append((0,1+i,1+(i+1)%n))
    for j in range(k-1):
        for i in range(n): p,q=1+j*n+i,1+j*n+(i+1)%n; f.append((p,p+n,q+n,q))
    return mesh("p",v,f,m)
patch(0,-58,40,24 if pose!="attack" else 14,BELLY)
for az,el,r in [(-62,34,9),(-78,14,6),(64,42,10),(80,22,7),(60,16,5),(38,62,6)]: patch(az,el,r,r*.85,SPOT)
# 口
W,H,yc=P["wide"],P["mouth"],-14
if pose=="hurt":
    mshape=lambda t,r:(math.cos(t)*W*r,math.sin(t)*H*60*r*.85)
else:
    def mshape(t,r):
        x=math.cos(t); y=math.sin(t); curve=(x*x)*9; return x*W*r, curve*r*r+(y*H*24 if y>0 else y*H*78)*(abs(1-x*x)**.35)*r-4
patch(0,yc,0,0,MOUTH,1.006,shape=mshape,n=64,k=10)
if H>.15: patch(0,yc-(H*36 if pose!="hurt" else 5),W*.5,H*24,TONGUE,1.02)
rim=[]
for i in range(48): x,y=mshape(i/48*math.tau,1); rim.append(S(x,yc+y,1.0))
tube(rim,.032,LID,True)
def tooth(az,el,h,w):
    p=S(az,el,1.0); n=(p-C).normalized(); d=(Vector((0,0,-1))-n*(-n.z)).normalized(); tube([p+d*(-.02)+n*.01,p+d*h*.45+n*.05,p+d*h+n*.03],w,TOOTH,rads=[1,.8,.12])
if pose!="hurt":
    for az in (-19,19): tooth(az,mshape(math.acos(az/W),1)[1]+yc+1,.24,.075)
    if pose=="attack" or M.get("fang4"):
        for az in (-7,7): tooth(az,mshape(math.acos(az/W),1)[1]+yc+1,.13,.06)
# 眼
n_=M["eyes"]; drop=mat("tear","#6fd3ff",rough=.05,coat=1,emit=.25)
EYES=[(0,24,.47,.80,0,1)] if n_==1 else [(-22,22,.33,.90,1,1),(22,22,.33,.90,-1,1)]+([(0,50,.23,.94,0,0)] if n_==3 else [])   # 左右,上下,半徑,深度,邊隻,眼眉
def frame(gx=0,gy=0):
    d=Matrix.Rotation(rad(gx),3,"Z")@Matrix.Rotation(rad(-gy),3,"X")@Vector((0,-1,.10)).normalized(); z=d; x=Vector((0,0,1)).cross(z).normalized(); return Matrix((x,z.cross(x),z)).transposed()
def cap(R,ang,m,M,off=(0,0),k=12,n=48):
    v=[]; fc=[]; o=Matrix.Rotation(rad(off[0]),3,"Y")@Matrix.Rotation(rad(-off[1]),3,"X"); v.append(EC+M@(o@Vector((0,0,R))))
    for j in range(1,k+1):
        q=rad(ang)*j/k; rr=R-(.008 if j==k else 0)
        for i in range(n): t=i/n*math.tau; v.append(EC+M@(o@Vector((math.sin(q)*math.cos(t),math.sin(q)*math.sin(t),math.cos(q))))*rr)
    for i in range(n): fc.append((0,1+i,1+(i+1)%n))
    for j in range(k-1):
        for i in range(n): p,q=1+j*n+i,1+j*n+(i+1)%n; fc.append((p,p+n,q+n,q))
    return mesh("cap",v,fc,m)
for az_,el_,ER,dp,side,brow in EYES:
    EC=S(az_,el_,dp); sg=1 if side>=0 else -1; Q=frame(0,0); rr=ER/.47
    if pose!="hurt":
        ball(EC,(ER,)*3,WHITE,seg=64); G=frame(P["gaze"][0],P["gaze"][1])
        cap(ER+.006,33,RING,G); cap(ER+.012,29,IRIS,G); cap(ER+.018,16,BLACK,G); cap(ER+.024,6.5,SHINE,G,(11,13)); cap(ER+.024,3,SHINE,G,(-11,-12))
        cap(ER+.045*rr,84,LID,Q@Matrix.Rotation(rad((9 if n_==1 else 15)*(sg if brow else 0)),3,"Z").to_3x3()@Matrix.Rotation(rad(-(90+P["lid"]-26)-4),3,"X"),k=20,n=64)
        b=lambda x,z:EC+Q@Vector((sg*x*rr,z*rr,math.sqrt(max(.01,(ER+.13*rr)**2-(x*rr)**2-(z*rr)**2))))
        if brow: tube([b(-.36,.47),b(-.12,.45),b(.14,.37),b(.33,.28)],.075*rr**.6,DARK,rads=[.55,1.05,1.1,.6])
    else:
        ball(EC,(ER*1.04,)*3,LID,seg=64); b=lambda x,z:EC+Q@Vector((sg*x*rr,z*rr,math.sqrt((ER+.03*rr)**2-(x*rr)**2-(z*rr)**2)))
        if brow: tube([b(-.22,.17),b(0,.09),b(.2,0)],.045,DARK); tube([b(.2,0),b(0,-.09),b(-.22,-.17)],.045,DARK)
        else: tube([b(-.24,.04),b(0,-.06),b(.24,.04)],.04,DARK)
if pose=="hurt":
    for x,z,s in [(-1.12,1.95,.12),(1.18,2.1,.1),(1.3,1.7,.075)]: ball((x,-.35,z),(s,s,s*1.35),drop)
# 角、刺、皇冠、翼、鰭
hk=M.get("horn")
if hk=="one":
    hp=[Vector((.02,-.02,2.14+TOP)),Vector((.0,-.04,2.42+TOP)),Vector((-.08,-.06,2.68+TOP)),Vector((-.24,-.09,2.9+TOP))]; tube(hp,.2,HORN,rads=[1.15,.86,.5,.08])
    for z,r,x in [(2.33,.198,.01),(2.52,.147,-.03),(2.68,.1,-.08)]: bpy.ops.mesh.primitive_torus_add(major_radius=r,minor_radius=.018,major_segments=48,location=(x,-.04-.01*(z-2.3)*4,z+TOP),rotation=(0,-(z-2.3)*.9,0)); fin(bpy.context.object,RIDGE)
for sx in (-1,1):
    if hk=="bull":
        p0=S(sx*48,48,.93); tube([p0,p0+Vector((sx*.30,-.04,.10)),p0+Vector((sx*.50,-.10,.34)),p0+Vector((sx*.46,-.16,.62))],.19,HORN,rads=[1.1,.95,.6,.08])
        for q,r_ in ((.10,.205),(.24,.19)): bpy.ops.mesh.primitive_torus_add(major_radius=r_,minor_radius=.02,major_segments=40,location=p0+Vector((sx*q,-.02,q*.28)),rotation=(0,sx*1.25,0)); fin(bpy.context.object,RIDGE)
    if hk=="devil": p0=S(sx*34,60,.94); tube([p0,p0+Vector((sx*.10,-.03,.26)),p0+Vector((sx*.24,-.05,.48)),p0+Vector((sx*.48,-.07,.62))],.17,GOLD,rads=[1.15,.9,.55,.06])
    if M.get("fins"):
        p0=S(sx*84,30,.92); 
        for q in (-1,0,1): tube([p0,p0+Vector((sx*.24,.02,.14+q*.16)),p0+Vector((sx*.40,.0,.20+q*.30))],.12,LID,rads=[1,.85,.45])
    if M.get("wing"):
        WD=mat("wd",M["wing"][0],rough=.45) if sx<0 else WD; WL=mat("wl",M["wing"][1],rough=.5) if sx<0 else WL
        up_={"idle":0,"attack":18,"hurt":-4}[pose]; ws_=.82 if pose=="hurt" else 1; ro=Vector((sx*.80,.42,C.z+.25)); W_=lambda x,z,y=0: ro+Matrix.Rotation(rad(-sx*up_),3,"Y")@Vector((sx*x*ws_,.12+y,z*ws_))
        tip=(1.02,.98); F=[(1.24,.42),(1.12,-.02),(.74,-.28),(.10,-.34)]; ol=[(0,.12),(.34,.62),tip]
        pts=[tip]+F
        for (x1,z1),(x2,z2) in zip(pts,pts[1:]):
            for q in (.25,.5,.75,1): bow=.17*math.sin(math.pi*q); mx,mz=x1+(x2-x1)*q,z1+(z2-z1)*q; ol.append((mx*(1-bow),mz-(mz-.12)*bow))
        v=[W_(.32,.14,-.05)]+[W_(*p) for p in ol]; nn=len(ol); o=mesh("wing",v,[(0,1+i_,1+(i_+1)%nn) for i_ in range(nn)],WL); so=o.modifiers.new("t","SOLIDIFY"); so.thickness=.05
        tube([W_(0,.10),W_(.34,.62),W_(*tip)],.085,WD,rads=[1.1,1,.5])
        for fx_ in F[:3]: tube([W_(.30,.52,-.03),W_(fx_[0]*.7,fx_[1]*.7+.16,-.06),W_(*fx_)],.048,WD,rads=[1,.9,.4])
        ball(W_(.34,.62),(.11,.11,.11),WD); 
if M.get("spikes"):
    SP=mat("spk",M["spikes"],rough=.35,coat=.5)
    for az_,el_,h_ in ([(0,86,.5),(-52,66,.42),(52,66,.42),(-74,42,.34),(74,42,.34)] if not hk else [(0,84,.34),(-22,72,.28),(22,72,.28)]):
        p0=S(az_,el_,.95); nn=(p0-C).normalized(); tube([p0,p0+nn*h_*.55,p0+nn*h_],.16 if not hk else .12,SP,rads=[1.15,.62,.05])
if hk=="crown":
    zc=TOP+2.25-.10; n=60; cr=.46; v=[]
    for i in range(n): t=i/n*math.tau; pk=abs((i/n*6)%1-.5)*2; v+=[Vector((math.cos(t)*cr,math.sin(t)*cr,zc)),Vector((math.cos(t)*cr*1.16,math.sin(t)*cr*1.16,zc+.20+.30*pk))]
    o=mesh("crown",v,[(2*i,2*((i+1)%n),2*((i+1)%n)+1,2*i+1) for i in range(n)],GOLD); so=o.modifiers.new("t","SOLIDIFY"); so.thickness=.06; [setattr(p,"use_smooth",False) for p in o.data.polygons]
    tube([(math.cos(i/24*math.tau)*cr,math.sin(i/24*math.tau)*cr,zc+.03) for i in range(24)],.06,GOLD,True)
    JW=[mat("j%d"%i,c,rough=.08,coat=1,emit=.15) for i,c in enumerate(("#ff3b5c","#38b6ff","#4be06a"))]
    for i in range(6):
        t=i/6*math.tau; ball((math.cos(t)*cr*1.17,math.sin(t)*cr*1.17,zc+.53),(.07,)*3,GOLD,seg=24); t+=math.pi/6; ball((math.cos(t)*cr*1.09,math.sin(t)*cr*1.09,zc+.13),(.075,.075,.085),JW[i%3],seg=24)
# 手腳
if M.get("tent"):
    for i in range(7):
        t=rad(-180+30*i) ; d=Vector((math.cos(t),math.sin(t)*.85,0)); s_=1 if i%2 else -1; pz=Vector((-d.y,d.x,0))*s_
        q=[d*.45+Vector((0,0,.42)),d*.85+Vector((0,0,.20)),d*1.10+pz*.10+Vector((0,0,.13)),d*1.24+pz*.30+Vector((0,0,.20)),d*1.10+pz*.40+Vector((0,0,.32))]; tube(q,.19,GREEN,rads=[1.25,1,.8,.6,.35])
        for p_,r_ in ((q[1],.06),(q[2],.05)): ball(p_+d*.10+Vector((0,-.06,.02)),(r_,r_,r_),BELLY,seg=20)
for sx in (-1,1):
    if not M.get("tent"):
        ball((sx*.46,-.16,.17),(.34,.44,.2),GREEN)
        for k in (-1,0,1): ball((sx*.46+k*.17,-.55+abs(k)*.05,.12),(.085,.1,.085),TOOTH)
    up=rad(P["arm"]); sh=S(sx*82,-6,.95); d=Vector((sx*math.cos(up-.9),-.45,math.sin(up-.9))).normalized(); h=sh+d*.44; tube([sh,sh+d*.22+Vector((sx*.05,0,0)),h],.13,GREEN,rads=[1.05,.9,1.0]); ball(h,(.17,.16,.17),GREEN)
    if K!=2:
        for k in (-1,0,1): ball(h+d*.13+Vector((d.z*k*.1*-sx,-.05,abs(d.x)*k*.1)),(.062,.062,.062),TOOTH)
# 傷勢
SKN=mat("pl","#f7b877",rough=.7,coat=0); PAD=mat("pad","#ffe9c9",rough=.8,coat=0); BAN=mat("ban","#fbf7ea",rough=.85,coat=0); BL=mat("bl","#d8cfb4",rough=.85,coat=0)
def sq(w,h,e=.38): return lambda t,r:(math.copysign(abs(math.cos(t))**e,math.cos(t))*w*r,math.copysign(abs(math.sin(t))**e,math.sin(t))*h*r)
def plaster(az,el,rot): return [patch(az,el,0,0,SKN,1.03,rot,shape=sq(17,6.6)),patch(az,el,0,0,PAD,1.042,rot,shape=sq(5.6,5.6))]
e0=EYES[1 if n_>1 else 0]; e1=EYES[0]
def tear(e,dx): p=S(e[0]+dx,e[1]-(27 if n_==1 else 23),1.05); return [ball(p,(.075,.06,.10),drop,seg=32),tube([p+Vector((0,0,.05)),p+Vector((0,.01,.17))],.05,drop,rads=[1,.1])]
W5=[tear(e0,10),plaster(52,2,.45),[patch(20,-46,0,0,BAN,1.03,.35,shape=sq(24,7))]+[patch(20+q*.94,-46+q*.34,0,0,BL,1.036,.35+.5,shape=sq(.9,6.6)) for q in (-14,-5,4,13)],plaster(-40 if n_!=1 else 44,52 if n_!=1 else 50,.5),tear(e1,-10)]
root.scale=(1/math.sqrt(P["sq"]),1/math.sqrt(P["sq"]),P["sq"]); root.rotation_euler=(0,rad(P["tilt"]),rad(-24))
# 燈光、鏡頭
def area(loc,e,sz,col,tgt=(0,0,1.2)): l=bpy.data.lights.new("l","AREA"); l.energy=e; l.size=sz; l.color=col; o=bpy.data.objects.new("l",l); o.location=loc; o.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat("-Z","Y").to_euler(); sc.collection.objects.link(o)
area((-3.2,-4,5),270,2.6,(1,.96,.88)); area((4,-3.4,2),110,4,(.8,.9,1)); area((2.6,3.4,4),420,2,(.85,1,.8)); area((-3.6,2.6,2.4),220,2,(1,.95,.75))
w=bpy.data.worlds.new("w"); sc.world=w; w.use_nodes=True; w.node_tree.nodes["Background"].inputs[0].default_value=(.75,.88,1,1); w.node_tree.nodes["Background"].inputs[1].default_value=.55
cam=bpy.data.cameras.new("c"); cam.lens=84 if M.get('wing') else 108; co=bpy.data.objects.new("c",cam); co.location=(0,-11.2,2.1); co.rotation_euler=(Vector((0,0,1.60 if M.get('wing') else 1.42))-co.location).to_track_quat("-Z","Y").to_euler(); sc.collection.objects.link(co); sc.camera=co
r=sc.render; r.engine="CYCLES"; sc.cycles.samples=spp; sc.cycles.use_denoising=True; sc.cycles.use_adaptive_sampling=True; sc.cycles.adaptive_threshold=.03; sc.cycles.max_bounces=5; r.threads_mode="FIXED"; r.threads=int(a[5]) if len(a)>5 else 6
r.film_transparent=True; r.resolution_x=r.resolution_y=size; r.image_settings.file_format="PNG"; r.image_settings.color_mode="RGBA"; sc.view_settings.view_transform="Standard"; 
for h_ in HITS:
    for i,w5 in enumerate(W5): [setattr(o,"hide_render",i>=h_) for o in w5]
    r.filepath=os.path.join(out,f"m{K}-{pose}-{h_}.png"); bpy.ops.render.render(write_still=True)
