# 熊仔耳連帽外套女仔（3D）。用法：Blender -b -P girl.py -- 姿勢 裝備0-5 輸出.png 闊度 samples threads [icon]
# 姿勢：idle atk hurt win jump；run0-7 = 跑步 8 格；back0-3 = 背面行路 4 格
# 裝備 6 = 擂台裝（拳套、頭帶、腰帶），姿勢加 fidle fpunch fkick forb
# 裝備：1 劍 2 +盾 3 +盔甲 4 +頭盔 5 +披風；加 icon = 只影最新嗰件裝備
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(sys.argv[sys.argv.index("-P")+1])))
from kit import *
a=sys.argv[sys.argv.index("--")+1:]; pose,GEAR,out,size,spp,thr=a[0],int(a[1]),a[2],int(a[3]),int(a[4]),int(a[5]); ICON=len(a)>6; FUR=False
KF=GEAR==6; GEAR=0 if KF else GEAR; g=GEAR>0; base=pose.rstrip('0123456789'); FR_=int(pose[len(base):] or 0)
P={ "idle":dict(yaw=24,lean=0,roll=3,L=(-.78,-.52,.92),R=(1.02,-.35,1.02) if g else (.84,-.42,.86),lf=(.05,0),rf=(-.06,0),mouth="smile",eye="dot",z=0,sd=(.28,-.12,1)),
    "atk": dict(yaw=40,lean=4,roll=9,L=(-.84,-.30,.95),R=(1.0,-.62,1.28),lf=(-.34,.05),rf=(.36,.04),mouth="open",eye="fight",z=.04,sd=(.42,-.55,.72)),
    "hurt":dict(yaw=20,lean=-4,roll=-11,L=(-.98,-.30,1.22),R=(1.0,-.25,1.25),lf=(.20,.16),rf=(-.05,0),mouth="ouch",eye="ouch",z=.02,sd=(.75,-.1,.7)),
    "win": dict(yaw=8,lean=0,roll=4,L=(-1.0,-.34,1.40) if GEAR>1 else (-1.14,-.52,1.60),R=(1.16,-.52,1.52),lf=(.05,.16),rf=(0,.02),mouth="open",eye="happy",z=.10,sd=(.50,-.25,1)),
    "jump":dict(yaw=52,lean=6,roll=0,L=(-1.0,-.35,1.52) if GEAR<2 else (-.95,-.5,1.22),R=(1.02,-.45,1.62),lf=(.42,.24),rf=(-.40,.30),mouth="open",eye="dot",z=.06,sd=(.45,-.45,.9)),
    "fidle":dict(yaw=40,lean=3,roll=2,L=(-.60,-.80,1.20),R=(.66,-.66,1.06),lf=(.24,0),rf=(-.24,0),mouth="smile",eye="fight",z=0),
    "fpunch":dict(yaw=54,lean=9,roll=4,L=(-.66,-.42,1.12),R=(.34,-1.38,1.26),lf=(.40,.02),rf=(-.44,.05),mouth="open",eye="fight",z=0),
    "fkick":dict(yaw=60,lean=-9,roll=0,L=(-.74,-.46,1.24),R=(.86,-.20,1.12),lf=(1.08,.66),rf=(-.04,0),mouth="open",eye="fight",z=.10),
    "forb":dict(yaw=52,lean=7,roll=0,L=(-.30,-1.18,1.16),R=(.36,-1.18,1.16),lf=(.36,.02),rf=(-.40,.04),mouth="open",eye="fight",z=0),
    "run": dict(yaw=60,lean=9,roll=0,mouth="smile",eye="dot",sd=(.25,-1.0,.85)),
    "back":dict(yaw=180,lean=0,roll=0,mouth="smile",eye="dot",sd=(.3,-.1,1)) }[base]
if base in("run","back"):   # 腳：着地向後掃，離地向前提；手腳相反
    n_=8 if base=="run" else 4; ph=math.tau*FR_/n_; k=1 if base=="run" else .55
    def leg(t): c,s_=math.cos(t),math.sin(t); return (.56*k*c,.04+(.40*k*max(0,-s_))+.10*k*max(0,-c))
    def hand(t,sx,held): c=math.cos(t); a_=.35 if held else 1; return (sx*(.80 if not held else .84),(-.12 if held else -.08)-.55*k*c*a_,1.02+.16*k*abs(c)*a_)
    P.update(lf=leg(ph),rf=leg(ph+math.pi),L=hand(ph+math.pi,-1,GEAR>1),R=hand(ph,1,GEAR>0),z=.03+.09*k*abs(math.sin(ph)))
FURM=mat("fur","#cb9058",rough=.85,sss=.1,coat=0,col2="#dba66e",z0=0,z1=2.6); EAR=mat("ear","#a5684a",rough=.75,coat=0); INNER=mat("inner","#f7dfbd",rough=.6,sss=.1,coat=0); INNER2=mat("inner2","#e6b98f",rough=.6,coat=0)
RIM=mat("rim","#a06a40",rough=.75,coat=0); SKIN=mat("skin","#ffdcb8",rough=.45,sss=.18,coat=.08); HAIR=mat("hair","#2f1b14",rough=.34,coat=.35); HAIRL=mat("hairl","#54332a",rough=.4); EYE=mat("eyeb","#1c0f0c",rough=.06,coat=1); SHINE=mat("shine","#ffffff",emit=1.6)
BLUSH=mat("blush","#ff9d92",rough=.6,coat=0); NOSE=mat("nose","#e2625c",rough=.3); LINE=mat("line","#4a2418",rough=.5); MOUTH=mat("mouth","#8c1f33",rough=.5); TONGUE=mat("tongue","#ff7d92",rough=.35)
JACK=mat("jacket","#c98d55",rough=.8,sss=.05,coat=0); RIB=mat("rib","#a56c40",rough=.85,coat=0); TEE=mat("tee","#ff7fa8",rough=.7,coat=0); JEAN=mat("jean","#4a7fcb",rough=.8,coat=0); CUFF=mat("cuff","#a9cbf2",rough=.8,coat=0); SHOE=mat("shoe","#ff5f93",rough=.4,coat=.3); SOLE=mat("sole","#ffffff",rough=.5); CORD=mat("cord","#fff3dc",rough=.6,coat=0); ZIP=mat("zip","#ffd98a",rough=.3); PINK=mat("pink","#ff5f93",rough=.35,coat=.5); STEEL=mat("steel","#a9bddb",rough=.2,coat=.6); GOLD=mat("gold","#ffc02e",rough=.25,coat=.6); BLUE=mat("blue","#2f7be8",rough=.3,coat=.6); RED=mat("red","#e8313f",rough=.5,coat=.15); GRIP=mat("grip","#7a4323",rough=.5)
HC=Vector((0,0,2.18)); head=bpy.data.objects.new("head",None); sc.collection.objects.link(head); head.parent=root; head.location=HC
FR=Vector((1.0,.90,.94))
def H(u,v,s=1,R=FR):   # 頭面上一點：u 左右、v 上下（度），由正面數
    q=math.hypot(u,v); t=math.atan2(v,u); q=rad(q); return Vector((math.sin(q)*math.cos(t)*R.x,-math.cos(q)*R.y,math.sin(q)*math.sin(t)*R.z))*s
def tohead(o): o.parent=head; return o
def furry(o,n,ln,seed=1):
    if not FUR: return o
    ps=o.modifiers.new("fur","PARTICLE_SYSTEM").particle_system; ps.seed=seed; s=ps.settings; s.type="HAIR"; s.count=n; s.hair_length=ln; s.hair_step=3; s.child_type="INTERPOLATED"; s.rendered_child_count=7; s.child_length=1; s.roughness_1=.012; s.roughness_2=.02; s.roughness_endpoint=.02
    s.root_radius=.55; s.tip_radius=.05; s.radius_scale=.016; s.use_advanced_hair=True; s.factor_random=ln*.12; s.tangent_factor=0; s.material=1; return o
ORB=lambda s,c,m,rot=(0,0,0):ball(c,s,m,rot,64)
tohead(ORB(tuple(FR),(0,0,0),SKIN))
# 帽：由臉洞邊起，一圈圈包到後腦
N=96
def opening(t): return 60 if math.sin(t)>=0 else 60-3*abs(math.sin(t))
hood=Vector((1.17,1.08,1.13)); v=[]; f=[]; K=26
for j in range(K+1):
    for i in range(N):
        t=i/N*math.tau; q0=opening(t); e=j/K; q=q0+(180-q0)*e; bulge=1-.055*(1-min(1,e*7))**2; v.append(H(math.cos(t)*q,math.sin(t)*q,bulge,hood))
for j in range(K):
    for i in range(N): p,q=j*N+i,j*N+(i+1)%N; f.append((p,p+N,q+N,q))
hd=tohead(mesh("hood",v,f,JACK))
tohead(tube([H(math.cos(i/40*math.tau)*opening(i/40*math.tau),math.sin(i/40*math.tau)*opening(i/40*math.tau),.955,hood) for i in range(40)],.05,RIM,True))
# 頭髮：帽洞同臉之間，斜陰 + 兩邊短髮（輪廓跟 icon）
px=[(-46,-40),(-47,-22),(-48,-6),(-46,0),(-39,7),(-28,10),(-14,10.5),(-2,9.5),(6,7.5),(8,11.5),(15,17),(24,22),(29,17),(37,9),(44,0),(46,-6),(46,-20),(43,-34)]
def inner(t):   # 由臉中心 (0,-4) 射出去，搵頭髮內邊
    d=(math.cos(t),math.sin(t)); best=None
    for (x1,y1),(x2,y2) in zip(px,px[1:]):
        y1+=4;y2+=4; ex,ey=x2-x1,y2-y1; det=d[0]*-ey+ex*d[1]
        if abs(det)<1e-9: continue
        r=(x1*-ey+ex*y1)/det; s=(d[0]*y1-d[1]*x1)/det
        if r>0 and -1e-6<=s<=1+1e-6: best=r if best is None else min(best,r)
    return best
n=260; v=[]; f=[]; ts=[]; t0=math.atan2(px[-1][1]+4,px[-1][0]); t1=math.atan2(px[0][1]+4,px[0][0])+math.tau; KK=9
for i in range(n+1):
    t=t0+(t1-t0)*i/n; r=inner(t) or 58; ts.append(t); taper=min(1,min(i,n-i)/10)
    for j in range(KK+1):
        e=j/KK; q=r+(74-r)*e; lift=.985+(.05+.03*taper)*min(1,(e*3.2))**.55; v.append(H(math.cos(t)*q,math.sin(t)*q-4,lift))
for i in range(n):
    for j in range(KK): p=i*(KK+1)+j; f.append((p,p+KK+1,p+KK+2,p+1))
tohead(mesh("hair",v,f,HAIR))
# 髮絲只喺斜陰加兩條幼高光
for p3 in [((22,50),(6,40),(-6,25)),((8,52),(-14,42),(-28,26))]: tohead(tube([H(x,y,1.034) for x,y in p3],.02,HAIRL,rads=[.2,1,.1]))
# 五官
def dome(u,v_,ru,rv,m,s=.985,dep=.045):
    n_=H(u,v_).normalized(); M=Vector((0,-1,0)).rotation_difference(n_).to_euler(); return tohead(ball(H(u,v_,s),(ru,dep,rv),m,M,40))
for sx in (-1,1):
    if P["eye"] in ("dot","fight"):
        dome(sx*23,-9,.112,.128,EYE); q=H(sx*23,-9,1.03); tohead(ball(q+Vector((.036,-.02,.05)),(.034,.018,.036),SHINE)); tohead(ball(q+Vector((-.036,-.018,-.045)),(.016,.01,.016),SHINE))
    elif P["eye"]=="ouch": tohead(tube([H(sx*29,-3,1.012),H(sx*18,-9,1.016),H(sx*29,-15,1.012)],.03,EYE,rads=[.7,1,.7]))
    else: tohead(tube([H(sx*23-7,-11.5,1.012),H(sx*23,-4.5,1.016),H(sx*23+7,-11.5,1.012)],.027,EYE,rads=[.7,1,.7]))
    tohead(tube([*([H(sx*16,2,1.014),H(sx*22,4.5,1.014),H(sx*29,7,1.012)] if P['eye']=='fight' else [H(sx*17,7,1.012),H(sx*23,5,1.014),H(sx*29,1.5,1.012)] if P['eye']=='ouch' else [H(sx*19,3.5,1.012),H(sx*23.5,6,1.014),H(sx*28,3.5,1.012)])],.02,HAIR,rads=[.5,1,.5])); dome(sx*35,-20,.155,.095,BLUSH,.985,.026)
dome(0,-17,.036,.028,NOSE,1.0,.03)
if P["mouth"]=="w": tohead(tube([H(-5,-22.5,1.01),H(-2.6,-24.6,1.012),H(0,-21.2,1.012),H(2.6,-24.6,1.012),H(5,-22.5,1.01)],.0115,NOSE)); 
elif P["mouth"]=="ouch": dome(0,-28,.115,.10,MOUTH,1.0,.03); dome(0,-30.5,.07,.045,TONGUE,1.012,.03)
elif P["mouth"]=="smile": tohead(tube([H(-8,-22.5,1.01),H(-4.5,-27,1.013),H(0,-28.6,1.014),H(4.5,-27,1.013),H(8,-22.5,1.01)],.019,LINE,rads=[.7,1,1,1,.7]))
else:
    n=40;k=6; v=[H(0,-26,1.012)]; f=[]
    for j in range(1,k+1):
        for i in range(n): t=i/n*math.tau; y=math.sin(t); v.append(H(math.cos(t)*10.5*j/k,-24+(y*2 if y>0 else y*11)*j/k,1.012-(.01 if j==k else 0)))
    for i in range(n): f.append((0,1+i,1+(i+1)%n))
    for j in range(k-1):
        for i in range(n): p,q=1+j*n+i,1+j*n+(i+1)%n; f.append((p,p+n,q+n,q))
    tohead(mesh("m",v,f,MOUTH)); dome(0,-31,.09,.05,TONGUE,1.0,.025)
# 耳仔、呆毛
for sx in (-1,1):
    tohead(ORB((.40,.20,.42),(sx*1.20,.10,.46),EAR,(0,sx*.25,-sx*.12)))
    tohead(ORB((.27,.09,.30),(sx*1.215,-.075,.45),INNER2,(0,sx*.25,-sx*.12))); tohead(ORB((.225,.07,.25),(sx*1.235,-.125,.435),INNER,(0,sx*.25,-sx*.12)))
for x,y,w in [] if GEAR>3 else [(-.16,.2,.8),(.02,.3,1),(.19,.19,.8)]: tohead(tube([(x*.2,-.02,1.08),(x*.55,-.04,1.08+y*.6),(x*1.15,-.06,1.1+y)],.05*w,FURM,rads=[1.1,.9,.1]))
# 身：T 恤 + 開胸外套 + 牛仔褲 + 波鞋
bz=P["z"]; Z=[(.56,.52),(.62,.565),(.80,.57),(1.0,.54),(1.16,.48),(1.28,.40),(1.38,.30)]
def rx(z):
    for (z1,r1),(z2,r2) in zip(Z,Z[1:]):
        if z<=z2: k=max(0,(z-z1)/(z2-z1)); return r1+(r2-r1)*k
    return Z[-1][1]
def J(t,z,d=0): R_=rx(z)+d; return Vector((math.sin(t)*R_,-math.cos(t)*R_*.86+.02,z))   # t=0 係正前方
def gap(z): return rad(27-13*(z-.56)/.82)
def shell(d,m,op,n=72,k=22):
    v=[];f=[]
    for j in range(k+1):
        z=.56+.82*j/k; g=gap(z) if op else 0
        for i in range(n+1): v.append(J(g+(math.tau-2*g)*i/n,z,d))
    for j in range(k):
        for i in range(n): p=j*(n+1)+i; f.append((p,p+1,p+n+2,p+n+1))
    return mesh("shell",v,f,m,1)
shell(-.05,TEE,0); shell(0,JACK,1).modifiers.new("t","SOLIDIFY").thickness=.035
tube([J(gap(.6)+(math.tau-2*gap(.6))*i/30,.6,.0) for i in range(31)],.05,RIB)
for sx in (-1,1):
    tube([J(sx*gap(z),z,.012) for z in (.58,.75,.95,1.15,1.34)],.024,ZIP)
    tube([J(sx*rad(42),.74,.014),J(sx*rad(58),.84,.014),J(sx*rad(66),.90,.012)],.02,RIB)      # 袋口
    if GEAR>2: continue
    c0=J(sx*rad(22),1.27,.05); tube([c0,c0+Vector((sx*.02,-.05,-.12)),c0+Vector((0,-.05,-.27))],.018,CORD); ball(c0+Vector((0,-.05,-.29)),(.03,.03,.04),CORD,seg=24)
v=[J(0,.90,-.04)+Vector((0,-.02,0))]; hs=[]                                             # 心口粉白星星
for i in range(10): rr=.10 if i%2==0 else .048; an=i*math.pi/5; q=J(math.asin(max(-1,min(1,math.sin(an)*rr/.5))),.97+math.cos(an)*rr,-.043); hs.append(q)
o=mesh("st",hs+[J(0,.97,-.02)],[(i,(i+1)%10,10) for i in range(10)],GOLD)
ball((0,.02,.56),(.47,.40,.20),JEAN)
def limb(p,r0,r1,m):
    p=[Vector(x) for x in p]; c=[(1-t)**2*p[0]+2*t*(1-t)*p[1]+t*t*p[2] for t in (0,.25,.5,.75,1)]; return tube(c,r0,m,rads=[1+(r1/r0-1)*i/4 for i in range(5)])
for k,sx in (("L",-1),("R",1)):
    h=Vector(P[k]); s0=Vector((sx*.37,.02,1.18)); mid=(s0+h)/2+Vector((sx*.12,.02,-.14)); d=(h-mid).normalized(); w=h-d*.13
    ball(s0,(.19,.19,.19),JACK); limb([s0,mid,w],.185,.165,JACK); tube([w-d*.035,w+d*.035],.168,RIB)
    ball(h,(.145,.14,.145),SKIN); up=Vector((-sx,-.35,.35)).normalized(); up=(up-d*up.dot(d)).normalized(); tube([h+up*.08,h+up*.17+d*.04],.05,SKIN); ball(h+up*.17+d*.04,(.05,)*3,SKIN,seg=24)
    fy,fz=P["lf" if k=="L" else "rf"]; an=Vector((sx*.235,-fy,.27+fz)); hip=Vector((sx*.225,.02,.56)); kn=(hip+an)/2+Vector((sx*.02,-.07-abs(fy)*.18,.02))
    limb([hip,kn,an],.215,.19,JEAN); e=(an-kn).normalized(); tube([an-e*.05,an+e*.02],.205,CUFF)
    pit=Matrix.Rotation(rad(62 if base=='fkick' and fy>1 else -34 if fy<-.2 else (24 if fy>.2 else 0)),3,"X"); eu=pit.to_euler()
    ball(an+pit@Vector((0,-.10,-.115)),(.185,.285,.135),SHOE,eu); ball(an+pit@Vector((0,-.10,-.205)),(.195,.30,.062),SOLE,eu); ball(an+pit@Vector((0,-.27,-.13)),(.15,.125,.105),SOLE,eu)
    for q in (-.13,-.06): tube([an+pit@Vector((-.075,q-.02,.0+q*.25+.005)),an+pit@Vector((.075,q-.02,.0+q*.25+.005))],.018,SOLE)
if KF:   # 擂台裝
    GL=mat("gl","#f0283a",rough=.22,coat=.8); BELT=mat("belt","#26222e",rough=.6)
    for k,sx in (("L",-1),("R",1)):
        h=Vector(P[k]); s0=Vector((sx*.37,.02,1.18)); d=(h-(s0+h)/2-Vector((sx*.12,.02,-.14))).normalized(); ball(h+d*.07,(.25,.25,.24),GL); up=Vector((-sx,-.35,.35)).normalized(); up=(up-d*up.dot(d)).normalized(); ball(h+up*.17+d*.06,(.11,.11,.12),GL,seg=32); tube([h-d*.19,h-d*.09],.185,SOLE)
    tube([J(math.tau*i/24,.70,.02) for i in range(24)],.05,BELT,True); ball(J(0,.70,.08),(.09,.06,.08),BELT); [tube([J(0,.70,.09),J(sx*.18,.56,.13),J(sx*.30,.40,.12)],.045,BELT) for sx in (-1,1)]
    BR=Vector((hood.x*1.012,hood.y*1.02,hood.z*1.012)); pt=lambda i:Vector((math.sin(math.tau*i/32)*BR.x*.80,-math.cos(math.tau*i/32)*BR.y*.80+.05,BR.z*.62-math.cos(math.tau*i/32)*.02))
    v=[pt(i)*q+Vector((0,0,dz)) for q,dz in ((1.0,-.10),(1.045,-.09),(1.0,.10),(.93,.115)) for i in range(32)]; tohead(mesh("hb",v,[(j*32+i,j*32+(i+1)%32,(j+1)*32+(i+1)%32,(j+1)*32+i) for j in range(3) for i in range(32)],RED,1)); tohead(ball(pt(0)*1.04,(.10,.03,.10),SOLE)); tohead(ball(pt(0)*1.055,(.055,.03,.055),GOLD))
    [tohead(tube([pt(16)*1.03,pt(16)+Vector((a_,.25,-.12)),pt(16)+Vector((a_*2,.55,-.05+b_))],.055,RED,rads=[.8,1.1,.7])) for a_,b_ in ((-.1,-.3),(-.22,.05))]
NEW={}; mark=lambda: set(bpy.data.objects)
m0=mark()
if GEAR>=1:
    h=Vector(P["R"]); d=Vector(P['sd']).normalized(); x=Vector((0,-1,0)).cross(d).normalized(); y=d.cross(x)
    tube([h-d*.22,h+d*.16],.05,GRIP); ball(h-d*.25,(.075,)*3,GOLD); tube([h+d*.2-x*.24,h+d*.2,h+d*.2+x*.24],.055,GOLD,rads=[1.2,.9,1.2])
    w=.115; v=[];f=[]
    for l,ww in ((.2,w),(1.05,w*.95),(1.28,.004)): v+=[h+d*l-x*ww,h+d*l-y*.045*(ww/w),h+d*l+x*ww,h+d*l+y*.045*(ww/w)]
    for j in (0,1): f+=[(j*4+i,j*4+(i+1)%4,j*4+4+(i+1)%4,j*4+4+i) for i in range(4)]
    o=mesh("blade",v,f,STEEL); [setattr(p,"use_smooth",False) for p in o.data.polygons]
NEW[1]=mark()-m0; m0=mark()
if GEAR>=2:
    c=Vector(P["L"])+Vector((-.06,-.24,.04)); q=(-.05,0,-.22)
    from mathutils import Euler
    R3=Euler(q).to_matrix(); out2=[(0,.50),(.24,.44),(.44,.42),(.44,.02),(.32,-.28),(0,-.54),(-.32,-.28),(-.44,.02),(-.44,.42),(-.24,.44)]
    def plate(s,dy,m,thick): 
        n=len(out2); v=[c+R3@Vector((x*s,dy-thick-(.07*(1-abs(x)/.44)),z*s)) for x,z in out2]+[c+R3@Vector((x*s,dy,z*s)) for x,z in out2]+[c+R3@Vector((0,dy-thick-.12,.0))]
        o=mesh("sh",v,[(i,(i+1)%n,2*n) for i in range(n)]+[(i,n+i,n+(i+1)%n,(i+1)%n) for i in range(n)],m); b=o.modifiers.new("b","BEVEL"); b.width=.012; b.segments=2; return o
    plate(1.0,0,GOLD,.05); plate(.84,-.035,BLUE,.05)
    v=[c+R3@Vector((math.sin(i*math.pi/5)*(.21 if i%2==0 else .095),-.195,math.cos(i*math.pi/5)*(.21 if i%2==0 else .095)+.03)) for i in range(10)]+[c+R3@Vector((0,-.265,.03))]
    o=mesh("star",v,[(i,(i+1)%10,10) for i in range(10)],GOLD); [setattr(p,"use_smooth",False) for p in o.data.polygons]
NEW[2]=mark()-m0; m0=mark()
if GEAR>=3:   # 盔甲：胸甲 + 金邊 + 膊頭
    def band(z0,z1,d,m,k=10,n=72):
        v=[J(math.tau*i/n,z0+(z1-z0)*j/k,d+.035*math.sin(math.pi*j/k)) for j in range(k+1) for i in range(n)]; return mesh("arm",v,[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(k) for i in range(n)],m)
    band(.70,1.24,.075,STEEL)
    for z in (.70,1.24): tube([J(math.tau*i/24,z,.075) for i in range(24)],.036,GOLD,True)
    v=[J(math.asin((.15 if i%2==0 else .07)*math.sin(i*math.pi/5)/.6),.97+(.15 if i%2==0 else .07)*math.cos(i*math.pi/5),.122) for i in range(10)]+[J(0,.97,.19)]
    o=mesh("st2",v,[(i,(i+1)%10,10) for i in range(10)],GOLD); [setattr(p,"use_smooth",False) for p in o.data.polygons]
    for sx in (-1,1): ball((sx*.47,.0,1.24),(.25,.25,.19),STEEL,(0,sx*.5,0)); ball((sx*.56,-.14,1.28),(.045,)*3,GOLD,seg=20)
NEW[3]=mark()-m0; m0=mark()
if GEAR>=4:   # 頭盔：扣喺帽上面，熊仔耳照露出嚟
    TL=-7; T=Matrix.Rotation(rad(TL),3,"X"); n,k,A=72,16,56; hr=Vector((hood.x*1.05,hood.y*1.07,hood.z*1.25)); E=lambda q,t,s=1:(lambda w:Vector((w.x*hr.x,w.y*hr.y,w.z*hr.z))*s)(T@Vector((math.sin(q)*math.cos(t),math.sin(q)*math.sin(t),math.cos(q))))
    v=[E(0,0)]+[E(rad(A)*j/k,math.tau*i/n) for j in range(1,k+1) for i in range(n)]
    f=[(0,1+i,1+(i+1)%n) for i in range(n)]+[(1+(j-1)*n+i,1+j*n+i,1+j*n+(i+1)%n,1+(j-1)*n+(i+1)%n) for j in range(1,k) for i in range(n)]
    tohead(mesh("helm",v,f,STEEL)); tohead(tube([E(rad(A),math.tau*i/32,1.005) for i in range(32)],.066,GOLD,True))
    tohead(tube([E(rad(q),-math.pi/2,1.01) if q>=0 else E(rad(-q),math.pi/2,1.01) for q in range(50,-41,-10)],.05,GOLD))
    for i in range(6): t=math.tau*(i+.5)/6-math.pi/2; tohead(ball(E(rad(A),t,1.05),(.036,)*3,STEEL,seg=20))
    for i in range(9): q=30-i*11; b=E(rad(abs(q)),-math.pi/2 if q>=0 else math.pi/2,1.0); w=.17+.05*math.sin(math.pi*i/8); tohead(ball(b*(1+.105),(.085,.13,w),RED,((T@Vector((0,0,1))).angle(b.normalized())*(1 if q>=0 else -1)+rad(TL),0,0),32))
NEW[4]=mark()-m0; m0=mark()
if GEAR>=5:   # 披風
    n,k=60,20; v=[]; f=[]; back=.55 if base in("atk","run","jump") else .12
    for j in range(k+1):
        e=j/k; z=1.33-(.86 if base=='back' else 1.12)*e
        for i in range(n+1):
            t=i/n; an=rad(62+236*t); rr=.43+(.62)*e**.8; fold=.055*e*math.sin(t*math.tau*5.5); v.append(Vector((math.sin(an)*(rr+fold),-math.cos(an)*(rr*.8+fold)+.03+back*e*e,z+.05*e*math.cos(t*math.tau*5.5))))
    for j in range(k):
        for i in range(n): p=j*(n+1)+i; f.append((p,p+1,p+n+2,p+n+1))
    mesh("cape",v,f,RED,1).modifiers.new("t","SOLIDIFY").thickness=.03
    for sx in (-1,1): ball((sx*.36,-.24,1.33),(.075,.06,.075),GOLD)
NEW[5]=mark()-m0
head.rotation_euler=(0,rad(P["roll"]*1.5),rad(0 if base=="back" else -P["yaw"]*.28)); root.rotation_euler=(rad(P["lean"]),rad(P["roll"]),rad(P["yaw"])); root.location=(0,0,bz)
def area(loc,e,sz,col,tgt=(0,0,1.7)): l=bpy.data.lights.new("l","AREA"); l.energy=e; l.size=sz; l.color=col; o=bpy.data.objects.new("l",l); o.location=loc; o.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat("-Z","Y").to_euler(); sc.collection.objects.link(o)
area((-3.4,-5,5.6),390,3,(1,.96,.9)); area((4.4,-4,2.4),150,4,(.86,.92,1)); area((2.8,3.6,5),480,2,(1,.93,.8)); area((-3.8,2.8,3.4),300,2,(1,.9,.75))
w=bpy.data.worlds.new("w"); sc.world=w; w.use_nodes=True; w.node_tree.nodes["Background"].inputs[0].default_value=(.85,.92,1,1); w.node_tree.nodes["Background"].inputs[1].default_value=.55
cam=bpy.data.cameras.new("c"); cam.lens=91; co=bpy.data.objects.new("c",cam); co.location=(0,-12.6,2.3); co.rotation_euler=(Vector((.10,0,1.86))-co.location).to_track_quat("-Z","Y").to_euler(); sc.collection.objects.link(co); sc.camera=co
r=sc.render; r.engine="CYCLES"; sc.cycles.samples=spp; sc.cycles.use_denoising=True; sc.cycles.adaptive_threshold=.03; sc.cycles.max_bounces=5; r.threads_mode="FIXED"; r.threads=thr; r.hair_type="STRAND"
r.film_transparent=True; r.resolution_x=r.resolution_y=size; r.image_settings.file_format="PNG"; r.image_settings.color_mode="RGBA"; sc.view_settings.view_transform="Standard"; r.filepath=out

if ICON:   # 只留新裝備，擺正鏡頭
    keep=NEW[GEAR]; [setattr(o,"hide_render",True) for o in bpy.data.objects if o.type in("MESH","CURVE") and o not in keep]
    head.rotation_euler=(0,0,0); root.rotation_euler=(0,0,rad(-14 if GEAR in(3,4) else 0)) if GEAR!=5 else (0,0,rad(180)); root.location=(0,0,0); bpy.context.view_layer.update()
    pt=[o.matrix_world@Vector(c) for o in keep for c in o.bound_box]; lo=Vector([min(p[i] for p in pt) for i in range(3)]); hi=Vector([max(p[i] for p in pt) for i in range(3)]); mid=(lo+hi)/2
    co.location=mid+Vector((0,-12,1.6)); co.rotation_euler=(mid-co.location).to_track_quat("-Z","Y").to_euler(); cam.lens=36*12.1/(max(hi.x-lo.x,hi.z-lo.z)*1.12)
bpy.ops.render.render(write_still=True)
