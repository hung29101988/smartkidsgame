# 新版女仔（布料、毛毛帽邊、髮絲、大眼、手指）；由 girl.py 改出嚟，舊檔唔好刪。用法：Blender -b -P girl2.py -- 姿勢 裝備0-5 輸出.png 闊度 samples threads [icon]
# 姿勢：idle atk hurt win jump cry sleep walk0-7 sit eat drink look listen sing have can hug（字卡用）；run0-7 = 跑步 8 格；back0-3 = 背面行路 4 格
# 裝備 6 = 擂台裝（拳套、頭帶、腰帶），姿勢加 fidle fpunch fkick forb
# 換裝衣櫃：裝備位寫 chef fire princess doctor pirate space hero wizard（姿勢 idle win）
# 衣櫃名後面加 +（例如 chef+）= 著住嗰套衫打擂台：戴拳套、唔攞嘢（姿勢 fidle fpunch fkick forb hurt win）
# 裝備：1 劍 2 +盾 3 +盔甲 4 +頭盔 5 +披風；加 icon = 只影最新嗰件裝備
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(sys.argv[sys.argv.index("-P")+1])))
from kit import *
a=sys.argv[sys.argv.index("--")+1:]; FI=a[1].endswith('+'); a[1]=a[1].rstrip('+'); OF='' if a[1].isdigit() else a[1]; pose,GEAR,out,size,spp,thr=a[0],int(a[1]) if a[1].isdigit() else 0,a[2],int(a[3]),int(a[4]),int(a[5]); ICON=len(a)>6; FUR=False
KF=GEAR==6; GEAR=0 if KF else GEAR; g=GEAR>0 or OF not in('','hero'); base=pose.rstrip('0123456789'); FR_=int(pose[len(base):] or 0)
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
    "cry": dict(yaw=10,lean=0,roll=-5,L=(-.50,-.92,1.46),R=(.80,-.50,.90),lf=(.04,0),rf=(-.04,0),mouth="ouch",eye="shut",z=0,sd=(.28,-.12,1)),
    "sleep":dict(yaw=0,lean=0,roll=6,L=(-.72,-.50,.90),R=(.72,-.50,.90),lf=(.03,0),rf=(-.03,0),mouth="smile",eye="shut",z=0,sd=(.28,-.12,1)),
    # K2 字卡姿勢（手有嘢攞，見 PROP）
    "walk": dict(yaw=58,lean=2,roll=0,mouth="smile",eye="dot",sd=(.25,-1.0,.85)),
    "sit":  dict(yaw=22,lean=0,roll=2,L=(-.52,-.66,.86),R=(.52,-.66,.86),lf=(.62,-.12),rf=(.56,-.12),mouth="smile",eye="dot",z=.42),
    "eat":  dict(yaw=14,lean=0,roll=2,L=(-.50,-.95,1.10),R=(.56,-1.12,1.46),lf=(.04,0),rf=(-.04,0),mouth="open",eye="dot",z=0),
    "drink":dict(yaw=14,lean=0,roll=0,L=(-.32,-1.04,1.32),R=(.32,-1.04,1.32),lf=(.04,0),rf=(-.04,0),mouth="ouch",eye="happy",z=0),
    "look": dict(yaw=10,lean=0,roll=0,L=(-.66,-1.22,1.98),R=(.66,-1.22,1.98),lf=(.04,0),rf=(-.04,0),mouth="smile",eye="dot",z=0),
    "listen":dict(yaw=6,lean=0,roll=-7,L=(-.80,-.40,.92),R=(1.12,-.62,1.98),lf=(.04,0),rf=(-.04,0),mouth="smile",eye="happy",z=0),
    "sing": dict(yaw=12,lean=0,roll=5,L=(-1.08,-.50,1.52),R=(.34,-1.16,1.40),lf=(.05,.05),rf=(-.04,0),mouth="open",eye="happy",z=.03),
    "have": dict(yaw=12,lean=0,roll=2,L=(-.60,-.92,1.02),R=(.60,-.92,1.02),lf=(.04,0),rf=(-.04,0),mouth="open",eye="happy",z=0),
    "can":  dict(yaw=8,lean=0,roll=3,L=(-.80,-.95,1.34),R=(.80,-.95,1.34),lf=(.05,0),rf=(-.04,0),mouth="open",eye="happy",z=0),
    "hi":   dict(yaw=10,lean=0,roll=4,L=(-1.20,-.50,1.52),R=(.84,-.42,.88),lf=(.05,0),rf=(-.05,0),mouth="open",eye="dot",z=0),
    "hug":  dict(yaw=10,lean=0,roll=5,L=(-.42,-1.00,1.10),R=(.42,-1.00,1.10),lf=(.04,0),rf=(-.04,0),mouth="smile",eye="happy",z=0),
    "back":dict(yaw=180,lean=0,roll=0,mouth="smile",eye="dot",sd=(.3,-.1,1)) }[base]
if base in("run","back","walk"):   # 腳：着地向後掃，離地向前提；手腳相反
    n_=4 if base=="back" else 8; ph=math.tau*FR_/n_; k=1 if base=="run" else .55
    def leg(t): c,s_=math.cos(t),math.sin(t); return (.56*k*c,.04+(.40*k*max(0,-s_))+.10*k*max(0,-c))
    def hand(t,sx,held): c=math.cos(t); a_=.35 if held else 1; return (sx*(.80 if not held else .84),(-.12 if held else -.08)-.55*k*c*a_,1.02+.16*k*abs(c)*a_)
    P.update(lf=leg(ph),rf=leg(ph+math.pi),L=hand(ph+math.pi,-1,GEAR>1),R=hand(ph,1,GEAR>0),z=.03+.09*k*abs(math.sin(ph)))
FURM=mat("fur","#cb9058",rough=.85,sss=.1,coat=0,col2="#dba66e",z0=0,z1=2.6); EAR=mat("ear","#a5684a",rough=.75,coat=0); INNER=mat("inner","#f7dfbd",rough=.6,sss=.1,coat=0); INNER2=mat("inner2","#e6b98f",rough=.6,coat=0)
RIM=mat("rim","#a06a40",rough=.75,coat=0); SKIN=mat("skin","#ffdcb8",rough=.45,sss=.18,coat=.08); HAIR=mat("hair","#2f1b14",rough=.75,coat=0); HAIRL=mat("hairl","#54332a",rough=.4); EYE=mat("eyeb","#1c0f0c",rough=.06,coat=1); SHINE=mat("shine","#ffffff",emit=1.6)
EYEM=mat("eyem","#1c0f0c",rough=.35,coat=0)
def _eye():      # 眼珠：黑圈、瞳孔、下半啡色發光
    t=EYEM.node_tree; N=t.nodes; L=t.links; tc=N.new("ShaderNodeTexCoord"); sp=N.new("ShaderNodeSeparateXYZ"); L.new(tc.outputs["Object"],sp.inputs[0])
    def M(op,a,b): 
        n=N.new("ShaderNodeMath"); n.operation=op
        for k,v in enumerate((a,b)):
            if isinstance(v,(int,float)): n.inputs[k].default_value=v
            else: L.new(v,n.inputs[k])
        return n.outputs[0]
    r=M("SQRT",M("ADD",M("MULTIPLY",sp.outputs[0],sp.outputs[0]),M("MULTIPLY",sp.outputs[2],sp.outputs[2])),0)
    def MR(v,a,b): n=N.new("ShaderNodeMapRange"); n.inputs[1].default_value=a; n.inputs[2].default_value=b; n.interpolation_type="SMOOTHSTEP"; L.new(v,n.inputs[0]); return n.outputs[0]
    f=M("MULTIPLY",M("MULTIPLY",MR(r,.34,.46),MR(r,.88,.78)),MR(sp.outputs[2],.45,-.65)); x=N.new("ShaderNodeMix"); x.data_type="RGBA"; x.inputs[6].default_value=lin("#1c0f0c"); x.inputs[7].default_value=lin("#a3562a"); L.new(f,x.inputs[0]); b=N["Principled BSDF"]; L.new(x.outputs[2],b.inputs["Base Color"]); L.new(x.outputs[2],b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value=.35
_eye()
BLUSH=mat("blush","#ff9d92",rough=.6,coat=0); NOSE=mat("nose","#e2625c",rough=.3); LINE=mat("line","#4a2418",rough=.5); MOUTH=mat("mouth","#8c1f33",rough=.5); TONGUE=mat("tongue","#ff7d92",rough=.35)
JACK=mat("jacket","#c98d55",rough=.8,sss=.05,coat=0); RIB=mat("rib","#a56c40",rough=.85,coat=0); TEE=mat("tee","#ff7fa8",rough=.7,coat=0); JEAN=mat("jean","#4a7fcb",rough=.8,coat=0); CUFF=mat("cuff","#a9cbf2",rough=.8,coat=0); SHOE=mat("shoe","#ff5f93",rough=.4,coat=.3); SOLE=mat("sole","#ffffff",rough=.5); CORD=mat("cord","#fff3dc",rough=.6,coat=0); ZIP=mat("zip","#ffd98a",rough=.3); PINK=mat("pink","#ff5f93",rough=.35,coat=.5); STEEL=mat("steel","#a9bddb",rough=.2,coat=.6); GOLD=mat("gold","#ffc02e",rough=.25,coat=.6); BLUE=mat("blue","#2f7be8",rough=.3,coat=.6); RED=mat("red","#e8313f",rough=.5,coat=.15); GRIP=mat("grip","#7a4323",rough=.5)
HOODM=mat('hoodm','#c98d55',sss=.05)
def cloth(m,kind="fleece",amt=.25,sheen=.5):      # 布紋：fleece 絨布、knit 羅紋、denim 牛仔布；另加大摺
    t=m.node_tree; N=t.nodes; L=t.links; b=N["Principled BSDF"]; b.inputs["Roughness"].default_value=.9; b.inputs["Coat Weight"].default_value=0; b.inputs["Specular IOR Level"].default_value=.2; b.inputs["Sheen Weight"].default_value=sheen; b.inputs["Sheen Roughness"].default_value=.45
    tc=N.new("ShaderNodeTexCoord"); nz=N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value={"fleece":62,"denim":95,"knit":80}[kind]; nz.inputs["Detail"].default_value=3; big=N.new("ShaderNodeTexNoise"); big.inputs["Scale"].default_value=4.5; big.inputs["Detail"].default_value=1
    for q in (nz,big): L.new(tc.outputs["Object"],q.inputs["Vector"])
    b1=N.new("ShaderNodeBump"); b1.inputs["Strength"].default_value=.35; b1.inputs["Distance"].default_value=.10; L.new(big.outputs["Fac"],b1.inputs["Height"])
    b2=N.new("ShaderNodeBump"); b2.inputs["Strength"].default_value=amt; b2.inputs["Distance"].default_value=.03; L.new(nz.outputs["Fac"],b2.inputs["Height"]); L.new(b1.outputs[0],b2.inputs["Normal"]); L.new(b2.outputs[0],b.inputs["Normal"])
    hs=N.new("ShaderNodeHueSaturation"); mr=N.new("ShaderNodeMapRange"); mr.inputs[1].default_value=.3; mr.inputs[2].default_value=.7; mr.inputs[3].default_value=.86; mr.inputs[4].default_value=1.12; L.new(nz.outputs["Fac"],mr.inputs[0]); L.new(mr.outputs[0],hs.inputs["Value"]); hs.inputs["Color"].default_value=b.inputs["Base Color"].default_value; L.new(hs.outputs[0],b.inputs["Base Color"])
if not OF:
    for m_,k_,a_ in ((JACK,"fleece",.55),(HOODM,"fleece",.9),(TEE,"fleece",.2),(JEAN,"denim",.45),(CUFF,"denim",.4),(RIB,"knit",.4)): cloth(m_,k_,a_)
cloth(HOODM,"fleece",.9) if OF else None
def furmat(n,c,c2):
    m=mat(n,c,rough=.6,coat=0); t=m.node_tree; b=t.nodes["Principled BSDF"]; h_=t.nodes.new("ShaderNodeHairInfo"); x=t.nodes.new("ShaderNodeMix"); x.data_type="RGBA"; x.inputs[6].default_value=lin(c); x.inputs[7].default_value=lin(c2); t.links.new(h_.outputs["Intercept"],x.inputs[0])
    hv=t.nodes.new("ShaderNodeHueSaturation"); mr=t.nodes.new("ShaderNodeMapRange"); mr.inputs[3].default_value=.86; mr.inputs[4].default_value=1.12; t.links.new(h_.outputs["Random"],mr.inputs[0]); t.links.new(mr.outputs[0],hv.inputs["Value"]); t.links.new(x.outputs[2],hv.inputs["Color"]); t.links.new(hv.outputs[0],b.inputs["Base Color"]); b.inputs["Sheen Weight"].default_value=.3; t.links.new(hv.outputs[0],b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value=.16; return m
RIMF=furmat("rimf","#ecbd88","#fff0d6"); EARF=furmat("earf","#a5684a","#d39a6c"); INF=furmat("inf","#ffdcae","#fff0d4")
def fluff(o,n,L_,ch,den=None):       # 毛：L_ = 長度（世界單位）
    o.modifiers.new("f","PARTICLE_SYSTEM"); y=o.particle_systems[-1]; q=y.settings; q.type="HAIR"; q.use_advanced_hair=True; q.count=n; q.hair_step=4; q.emit_from="FACE"; q.use_modifier_stack=False; q.distribution="RAND"
    q.normal_factor=L_/4; q.object_align_factor=(0,0,-.3*L_/4); q.brownian_factor=.16*L_/4; q.child_type="INTERPOLATED"; q.rendered_child_count=ch; q.child_percent=1; q.clump_factor=.45; q.clump_shape=.1; q.roughness_2=.02; q.roughness_endpoint=.03; q.child_length=1
    q.radius_scale=.01; q.root_radius=.9; q.tip_radius=.15; q.render_step=3; q.material=1
    if den:
        g_=o.vertex_groups.new(name="d"); [g_.add([v_.index],den(v_.co),"REPLACE") for v_ in o.data.vertices]; y.vertex_group_density="d"
    return o
def egg(c,r,m,rot=(0,0,0),seg=48):   # 大細寫死喺網格，毛先至長度平均
    o=ball(c,r,m,rot,seg); o.scale=(1,1,1); o.data.transform(Matrix.Diagonal((*r,1))); return o
if OF:   # 換裝：身、T 恤、褲、鞋、袖口顏色
    c={"chef":("#f4f4fa","#ffffff","#4d5670","#e8313f","#dcdcea"),"fire":("#f5b21c","#2b3557","#2f3c66","#2a2a36","#d8dde8"),"princess":("#ff8fbd","#ffd3e6","#ffc4dd","#ffc02e","#ffffff"),"doctor":("#f6f8ff","#59b8ee","#4aa7dc","#ffffff","#dfe6f5"),
       "pirate":("#c9283a","#ffffff","#2c3350","#5a3420","#ffc02e"),"space":("#f3f5fb","#f3f5fb","#e6eaf5","#2f7be8","#2f7be8"),"hero":("#2f7be8","#2f7be8","#2f7be8","#e8313f","#e8313f"),"wizard":("#6a3fd0","#8f6cf0","#4b2ba6","#ffc02e","#ffc02e")}[OF]
    JACK,TEE,JEAN,SHOE,RIB=[mat("o%d"%i,x,rough=r_,coat=.15) for i,(x,r_) in enumerate(zip(c,(.6,.6,.7,.35,.55)))]; CUFF=RIB
    if OF not in("space","hero"): [cloth(m_,k_,a_,.3) for m_,k_,a_ in ((JACK,"fleece",.35),(TEE,"fleece",.2),(JEAN,"denim",.4),(RIB,"knit",.3))]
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
hd=tohead(mesh("hood",v,f,HOODM))
v=[]; A_,B_=96,14                                       # 毛毛帽邊（圈）
for i in range(A_):
    t=i/A_*math.tau; c=H(math.cos(t)*opening(t),math.sin(t)*opening(t),.965,hood); o_=H(math.cos(t)*(opening(t)+4),math.sin(t)*(opening(t)+4),.965,hood); e1=(o_-c).normalized(); e2=c.normalized(); e2=(e2-e1*e2.dot(e1)).normalized()
    v+=[c+(e1*math.cos(q/B_*math.tau)+e2*math.sin(q/B_*math.tau))*.05 for q in range(B_)]
fluff(tohead(mesh("rim",v,[(i*B_+q,((i+1)%A_)*B_+q,((i+1)%A_)*B_+(q+1)%B_,i*B_+(q+1)%B_) for i in range(A_) for q in range(B_)],RIMF)),9000,.072,14,(lambda c_:0 if c_.z>.66 else 1) if OF=="wizard" else None)   # 巫師帽下面冇毛，唔會穿帽
SEAM=mat("seam","#a0693c",rough=.9,coat=0)              # 帽中間車縫線
if GEAR<4 and OF in("","hero","princess"): tohead(tube([Vector((0,-math.cos(rad(q))*hood.y*1.0,math.sin(rad(q))*hood.z*1.0)) for q in range(68,181,8)],.011,SEAM)); [tohead(tube([Vector((sx*.045,-math.cos(rad(q+d_))*hood.y*1.002,math.sin(rad(q+d_))*hood.z*1.002)) for d_ in (0,1.5,3)],.0065,CORD)) for sx in (-1,1) for q in range(68,176,5)]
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
        e=j/KK; q=r+(74-r)*e; lift=.985+(.024+.008*taper)*min(1,(e*3.2))**.55; v.append(H(math.cos(t)*q,math.sin(t)*q-4,lift))
for i in range(n):
    for j in range(KK): p=i*(KK+1)+j; f.append((p,p+KK+1,p+KK+2,p+1))
tohead(mesh("hair",v,f,HAIR))
# 髮絲：一束束由髮界梳落嚟，每束幾十條，髮尾收尖
import random
random.seed(7)
def edge(pl,k):          # 沿住髮邊行 k（0-1）
    ls=[math.dist(p,q) for p,q in zip(pl,pl[1:])]; k*=sum(ls)
    for (p,q),l in zip(zip(pl,pl[1:]),ls):
        if k<=l: return (p[0]+(q[0]-p[0])*k/l,p[1]+(q[1]-p[1])*k/l)
        k-=l
    return pl[-1]
def hmat(n,c,r0=.42):
    m=mat(n,c,rough=r0,coat=0); b=m.node_tree.nodes["Principled BSDF"]; b.inputs["Specular IOR Level"].default_value=.55; return m
HS=[hmat("h%d"%i,c) for i,c in enumerate(("#2b1610","#3a2017","#4b2b1e","#6a4130"))]
cus=[]
for i,m_ in enumerate(HS):
    cu=bpy.data.curves.new("hs","CURVE"); cu.dimensions="3D"; cu.bevel_depth=.0062; cu.bevel_resolution=1; cu.use_fill_caps=True; o=bpy.data.objects.new("hs",cu); sc.collection.objects.link(o); fin(o,m_); tohead(o); cus.append(cu)
LE=px[:9][::-1]; RE=px[9:]                               # 左（大邊）由髮界行去耳邊；右一樣
def lock(E,k,sd,wid,lift,n_,ext=0):
    end=edge(E,k); end=(end[0]-sd*ext*.2,end[1]-ext); rt=(8+sd*random.uniform(0,2),54+26*k); far=abs(end[0]-8)
    ct=(rt[0]+(end[0]-rt[0])*(.62+.42*k),rt[1]-(rt[1]-end[1])*(.16+.08*k)) 
    for _ in range(n_):
        w=random.uniform(-1,1); w=w*abs(w)**.15; dl=random.uniform(-.10,.03); cu=random.choices(cus,(3,5,4,1.3))[0]; M_=11; pts=[]
        h_=math.sqrt(max(0,1-w*w)); js=random.uniform(-.004,.006)
        for j in range(M_):
            t=j/(M_-1)*(1+dl); x=(1-t)**2*rt[0]+2*t*(1-t)*ct[0]+t*t*end[0]; y=(1-t)**2*rt[1]+2*t*(1-t)*ct[1]+t*t*end[1]
            dx=2*(1-t)*(ct[0]-rt[0])+2*t*(end[0]-ct[0]); dy=2*(1-t)*(ct[1]-rt[1])+2*t*(end[1]-ct[1]); l_=math.hypot(dx,dy) or 1
            ws=wid*(.75+.5*math.sin(min(1,t)*math.pi*.8))*max(0,1-max(0,t-.45)/.57)**.75; q=max(0,1-max(0,t-.80)/.24)
            pts.append(H(x-dy/l_*w*ws,y+dx/l_*w*ws,1.006+(lift+.030*h_+js)*(.30+.70*q)))
        sp=cu.splines.new("POLY"); sp.points.add(M_-1)
        for j,(pt,p_) in enumerate(zip(sp.points,pts)): pt.co=(*p_,1); pt.radius=(1,1,1,1,1,1,1,.95,.8,.55,.15)[j]
for lay,(num,wid,lift,cnt) in enumerate(((16,6.5,.020,60),(12,5.0,.036,60))):
    for i in range(num): lock(LE,min(1,max(0,(i+.5*lay+random.uniform(-.2,.2))/(num-.5))),-1,wid*random.uniform(.85,1.15),lift+random.uniform(-.006,.006),cnt,random.uniform(-1.5,2.0))
    for i in range(num-3): lock(RE,min(1,max(0,(i+.5*lay+random.uniform(-.2,.2))/(num-3.5))),1,wid*random.uniform(.8,1.1),lift+random.uniform(-.006,.006),cnt,random.uniform(-1.5,2.0))
# 五官
def dome(u,v_,ru,rv,m,s=.985,dep=.045):
    n_=H(u,v_).normalized(); M=Vector((0,-1,0)).rotation_difference(n_).to_euler(); return tohead(ball(H(u,v_,s),(ru,dep,rv),m,M,40))
for sx in (-1,1):
    if P["eye"] in ("dot","fight"):
        dome(sx*23,-8.5,.142,.168,EYEM,.985,.06); far=sx>0 and P['yaw']>=40; q=H(sx*23,-8.5,1.035 if far else 1.045); [tohead(ball(q+Vector(c_)+(Vector((-.075 if c_[0]>0 else .012,-.004,0)) if far else Vector()),r_,SHINE,seg=32)) for c_,r_ in (((.045,-.012,.066),(.045,.014,.050)),((-.050,-.008,-.058),(.022,.010,.022)),((.050,-.006,-.040),(.011,.008,.011)))]
        tohead(tube([H(sx*23+x_,-8.5+y_,1.022) for x_,y_ in ((-7.2,5.2),(-4,9),(0,10.3),(4,9),(7.2,5.2))],.017,EYE,rads=[.3,.9,1.1,.9,.3]))
        [tohead(tube([H(sx*(23+x_),-8.5+y_,1.022),H(sx*(23+x_+2.2),-8.5+y_+1.9,1.030),H(sx*(23+x_+3.2),-8.5+y_+4.0,1.036)],.012,EYE,rads=[1.1,.8,.15])) for x_,y_ in ((6.0,7.2),)]
    elif P["eye"]=="shut":      # 合埋眼（瞓覺／喊）
        tohead(tube([H(sx*17,-8,1.014),H(sx*20,-12,1.016),H(sx*24,-13.2,1.016),H(sx*28,-12,1.014),H(sx*31,-8,1.012)],.03,EYE,rads=[.7,1,1,1,.7]))
        if base=="cry":
            TEAR=mat("tear","#59b8ff",rough=.08,coat=1,emit=.25)
            for u,v,q in ((24,-18,.07),(26,-25,.09),(27,-33,.11)): dome(sx*u,v,q*.75,q,TEAR,1.0,.04)
    elif P["eye"]=="ouch": tohead(tube([H(sx*29,-3,1.012),H(sx*18,-9,1.016),H(sx*29,-15,1.012)],.03,EYE,rads=[.7,1,.7]))
    else: tohead(tube([H(sx*23-7,-11.5,1.012),H(sx*23,-4.5,1.016),H(sx*23+7,-11.5,1.012)],.027,EYE,rads=[.7,1,.7]))
    tohead(tube([*([H(sx*16,2,1.014),H(sx*22,4.5,1.014),H(sx*29,7,1.012)] if P['eye']=='fight' else [H(sx*17,7,1.012),H(sx*23,5,1.014),H(sx*29,1.5,1.012)] if P['eye']=='ouch' else [H(sx*19,3.5,1.012),H(sx*23.5,6,1.014),H(sx*28,3.5,1.012)])],.02,HAIR,rads=[.5,1,.5])); dome(sx*35,-20,.155,.095,BLUSH,.985,.026)
dome(0,-17,.036,.028,NOSE,1.0,.03)
if P["mouth"]=="w": tohead(tube([H(-5,-22.5,1.01),H(-2.6,-24.6,1.012),H(0,-21.2,1.012),H(2.6,-24.6,1.012),H(5,-22.5,1.01)],.0115,NOSE)); 
elif P["mouth"]=="ouch": dome(0,-28,.115,.10,MOUTH,1.0,.03); dome(0,-30.5,.07,.045,TONGUE,1.012,.03)
elif P["mouth"]=="smile": tohead(tube([H(-8,-22.5,1.01),H(-4.5,-27,1.013),H(0,-28.6,1.014),H(4.5,-27,1.013),H(8,-22.5,1.01)],.019,LINE,rads=[.7,1,1,1,.7]))
else:
    n=40;k=6; v=[H(0,-24.8,1.012)]; f=[]
    for j in range(1,k+1):
        for i in range(n): t=i/n*math.tau; y=math.sin(t); v.append(H(math.cos(t)*10.5*j/k,-24+(y*2 if y>0 else y*11)*j/k,1.012-(.01 if j==k else 0)))
    for i in range(n): f.append((0,1+i,1+(i+1)%n))
    for j in range(k-1):
        for i in range(n): p,q=1+j*n+i,1+j*n+(i+1)%n; f.append((p,p+n,q+n,q))
    tohead(mesh("m",v,f,MOUTH)); dome(0,-31,.09,.05,TONGUE,1.0,.025)
# 耳仔、呆毛
for sx in (-1,1):
    fluff(tohead(egg((sx*1.20,.10,.46),(.38,.18,.40),EARF,(0,sx*.25,-sx*.12))),5200,.07,12,lambda c_:0 if c_.y<-.02 and (c_.x/.26)**2+(c_.z/.28)**2<1 else 1)
    fluff(tohead(egg((sx*1.215,-.045,.45),(.27,.09,.29),INF,(0,sx*.25,-sx*.12))),2600,.04,12)
for x,y,w in [] if GEAR>3 or OF not in('','princess','hero') else [(-.16,.2,.8),(.02,.3,1),(.19,.19,.8)]: tohead(tube([(x*.2,-.02,1.08),(x*.55,-.04,1.08+y*.6),(x*1.15,-.06,1.1+y)],.05*w,FURM,rads=[1.1,.9,.1]))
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
    if GEAR>2 or OF: continue
    c0=J(sx*rad(22),1.27,.05); tube([c0,c0+Vector((sx*.02,-.05,-.12)),c0+Vector((0,-.05,-.27))],.018,CORD); ball(c0+Vector((0,-.05,-.29)),(.03,.03,.04),CORD,seg=24)
v=[J(0,.90,-.04)+Vector((0,-.02,0))]; hs=[]                                             # 心口粉白星星
for i in range(10): rr=.10 if i%2==0 else .048; an=i*math.pi/5; q=J(math.asin(max(-1,min(1,math.sin(an)*rr/.5))),.97+math.cos(an)*rr,-.043); hs.append(q)
o=mesh("st",hs+[J(0,.97,-.02)],[(i,(i+1)%10,10) for i in range(10)],GOLD)
ball((0,.02,.56),(.47,.40,.20),JEAN)
def limb(p,r0,r1,m):
    p=[Vector(x) for x in p]; c=[(1-t)**2*p[0]+2*t*(1-t)*p[1]+t*t*p[2] for t in (0,.25,.5,.75,1)]; return tube(c,r0,m,rads=[1+(r1/r0-1)*i/4 for i in range(5)])
import bmesh
def hand5(h,d,sx,kind):              # 手掌＋四隻手指＋拇指，溶埋一件
    n_=Vector((0,-1,0)) if kind=="open" else Vector((-sx*.85,-.35,0)); n_=(n_-d*n_.dot(d)).normalized(); sd=n_.cross(d).normalized()     # n_ 掌心方向
    if sd.dot(Vector((-sx,0,0)) if kind=="open" else Vector((0,-1,0)))<0: sd=-sd     # sd 拇指嗰邊
    P_=[(h+d*.0+sd*(.045*q)+d*(.03*e),.088) for q in (-1,0,1) for e in (-2,-1,0,1)]
    bend={"open":(.10,.22),"rest":(.55,1.05),"fist":(1.25,1.5)}[kind]; spread=.20 if kind=="open" else .03
    for q,l_ in zip((1.5,.5,-.5,-1.5),(.165,.185,.175,.140)):
        b_=h+d*.065+sd*(q*.064); a0=q*spread; f=(d*math.cos(a0)+sd*math.sin(a0)).normalized(); f1=(f*math.cos(bend[0])+n_*math.sin(bend[0])).normalized(); f2=(f*math.cos(sum(bend))+n_*math.sin(sum(bend))).normalized(); m_=b_+f1*l_*.62; e_=m_+f2*l_*.58
        P_+=[(b_.lerp(m_,i/6),.047) for i in range(7)]+[(m_.lerp(e_,i/6),.047-.004*i/6) for i in range(7)]
    th=(sd*.95+d*.55+n_*.35 if kind=="open" else sd*.42+d*.75+n_*.55).normalized(); b_=h-d*.03+sd*.07; P_+=[(b_+th*(.17*i/8),.055-.006*i/8) for i in range(9)]
    bm=bmesh.new(); [bmesh.ops.create_icosphere(bm,subdivisions=3,radius=r_,matrix=Matrix.Translation(c_)) for c_,r_ in P_]; me=bpy.data.meshes.new("hand"); bm.to_mesh(me); bm.free(); o=bpy.data.objects.new("hand",me); sc.collection.objects.link(o)
    q=o.modifiers.new("r","REMESH"); q.mode="VOXEL"; q.voxel_size=.0085; q.use_smooth_shade=True; q=o.modifiers.new("s","SMOOTH"); q.factor=.5; q.iterations=5; fin(o,SKIN)
for k,sx in (("L",-1),("R",1)):
    h=Vector(P[k]); s0=Vector((sx*.37,.02,1.18)); mid=(s0+h)/2+Vector((sx*.12,.02,-.14)); d=(h-mid).normalized(); w=h-d*.13
    ball(s0,(.19,.19,.19),JACK); limb([s0,mid,w],.185,.165,JACK); tube([w-d*.035,w+d*.035],.168,RIB)
    if not(KF or FI): hand5(h,d,sx,"open" if (base=="hi" and k=="L") or base in("win","hurt","jump") and not (g and k=="R") and not (GEAR>1 and k=="L") else "fist" if g and k=="R" else "rest")
    fy,fz=P["lf" if k=="L" else "rf"]; an=Vector((sx*.235,-fy,.27+fz)); hip=Vector((sx*.225,.02,.56)); kn=(hip+an)/2+Vector((sx*.02,-.07-abs(fy)*.18,.02))
    limb([hip,kn,an],.215,.19,JEAN); e=(an-kn).normalized(); tube([an-e*.05,an+e*.02],.205,CUFF)
    pit=Matrix.Rotation(rad(-62 if base=='fkick' and fy>1 else -34 if fy<-.2 else (24 if fy>.2 else 0)),3,"X"); eu=pit.to_euler()
    ball(an+pit@Vector((0,-.10,-.115)),(.185,.285,.135),SHOE,eu); ball(an+pit@Vector((0,-.10,-.205)),(.195,.30,.062),SOLE,eu); ball(an+pit@Vector((0,-.27,-.13)),(.15,.125,.105),SOLE,eu)
    for q in (-.13,-.06): tube([an+pit@Vector((-.075,q-.02,.0+q*.25+.005)),an+pit@Vector((.075,q-.02,.0+q*.25+.005))],.018,SOLE)
if KF or FI:   # 拳套
    GL=mat("gl","#f0283a",rough=.22,coat=.8); BELT=mat("belt","#26222e",rough=.6)
    for k,sx in (("L",-1),("R",1)):
        h=Vector(P[k]); s0=Vector((sx*.37,.02,1.18)); d=(h-(s0+h)/2-Vector((sx*.12,.02,-.14))).normalized(); ball(h+d*.07,(.25,.25,.24),GL); up=Vector((-sx,-.35,.35)).normalized(); up=(up-d*up.dot(d)).normalized(); ball(h+up*.17+d*.06,(.11,.11,.12),GL,seg=32); tube([h-d*.19,h-d*.09],.185,SOLE)
if KF:   # 頭帶、腰帶
    tube([J(math.tau*i/24,.70,.02) for i in range(24)],.05,BELT,True); ball(J(0,.70,.08),(.09,.06,.08),BELT); [tube([J(0,.70,.09),J(sx*.18,.56,.13),J(sx*.30,.40,.12)],.045,BELT) for sx in (-1,1)]
    BR=Vector((hood.x*1.012,hood.y*1.02,hood.z*1.012)); fw=lambda i:1+.10*min(1,max(0,math.cos(math.tau*i/32)+.15)/.6); pt=lambda i:Vector((math.sin(math.tau*i/32)*BR.x*.80*fw(i),-math.cos(math.tau*i/32)*BR.y*.80*fw(i)+.05,BR.z*.62-math.cos(math.tau*i/32)*.02))
    v=[pt(i)*q+Vector((0,0,dz)) for q,dz in ((1.0,-.10),(1.045,-.09),(1.0,.10),(.93,.115)) for i in range(32)]; tohead(mesh("hb",v,[(j*32+i,j*32+(i+1)%32,(j+1)*32+(i+1)%32,(j+1)*32+i) for j in range(3) for i in range(32)],RED,1)); tohead(ball(pt(0)*1.04,(.10,.03,.10),SOLE)); tohead(ball(pt(0)*1.055,(.055,.03,.055),GOLD))
    [tohead(tube([pt(16)*1.03,pt(16)+Vector((a_,.25,-.12)),pt(16)+Vector((a_*2,.55,-.05+b_))],.055,RED,rads=[.8,1.1,.7])) for a_,b_ in ((-.1,-.3),(-.22,.05))]
# 字卡道具
if base=="sit": W_=mat("wd","#e8913a",rough=.4); tube([(0,.16,-.42),(0,.16,.26)],.56,W_,rads=[1.1,1]); ball((0,.12,.34),(.74,.66,.14),RED); tube([(math.cos(i/24*math.tau)*.60,.16+math.sin(i/24*math.tau)*.60,-.08) for i in range(24)],.05,GOLD,True)
if base=="eat":
    tube([(.62,-1.20,1.44),(.36,-1.22,1.62),(.16,-1.16,1.74)],.035,STEEL); ball((.10,-1.14,1.77),(.13,.09,.07),STEEL); ball((.10,-1.15,1.81),(.10,.07,.06),SOLE)
    n,k=48,10; v=[(math.cos(i/n*math.tau)*r_-.10,math.sin(i/n*math.tau)*r_*.9-1.10,z_) for r_,z_ in [(.24+.26*math.sin(j/k*math.pi/2),.72+.40*j/k) for j in range(k+1)] for i in range(n)]
    mesh("bowl",v,[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(k) for i in range(n)],RED).modifiers.new("t","SOLIDIFY").thickness=.04
    import random; random.seed(2); ball((-.10,-1.10,1.10),(.45,.40,.16),SOLE); [ball((-.10+math.cos(a_)*q_*.42,-1.10+math.sin(a_)*q_*.36,1.16+.10*(1-q_*q_)),(.055,.05,.04),SOLE,seg=12) for a_,q_ in [(random.uniform(0,6.28),random.uniform(0,1)**.5) for _ in range(90)]]
if base=="drink": CP=mat("cp","#35b8dc",rough=.25,coat=.6); tube([(0,-1.20,1.02),(0,-1.17,1.50)],.215,CP,rads=[.85,1.1]); tube([(0,-1.18,1.40),(.0,-1.12,1.62),(0,-1.04,1.76)],.032,RED); ball((0,-1.17,1.51),(.225,.215,.03),SOLE)
if base=="look":
    BK=mat("bk","#2c3350",rough=.3,coat=.5); LN=mat("ln","#7fd0ff",rough=.05,coat=1,emit=.15)
    for sx in (-1,1): tube([(sx*.34,-.92,2.04),(sx*.34,-1.42,2.04)],.23,BK,rads=[.8,1.1]); tube([(sx*.34,-1.40,2.04),(sx*.34,-1.46,2.04)],.262,GOLD); ball((sx*.34,-1.46,2.04),(.215,.05,.215),LN); ball((sx*.34-.07,-1.52,2.12),(.05,.015,.04),SHINE,seg=16)
    tube([(-.2,-1.12,2.06),(.2,-1.12,2.06)],.09,BK)
if base=="sing": tube([(.36,-1.22,1.20),(.26,-1.20,1.60)],.062,mat("bk","#2c3350",rough=.3)); ball((.23,-1.20,1.70),(.14,.14,.15),STEEL); tube([(.34,-1.21,1.59),(.18,-1.19,1.61)],.05,GOLD)
if base=="have":
    x0,z0,q_=0,1.02,.42; v=[(a*q_,-1.02+b*.36,z0+c*.38) for c in(-1,1) for a,b in((-1,-1),(1,-1),(1,1),(-1,1))]; o=mesh("gift",v,[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],PINK)
    [setattr(p,"use_smooth",False) for p in o.data.polygons]; b=o.modifiers.new("b","BEVEL"); b.width=.05; b.segments=4
    tube([(0,-1.39,.62),(0,-1.40,1.41),(0,-1.0,1.42)],.055,GOLD); [tube([(0,-1.10,1.42),(s_*.24,-1.12,1.64),(s_*.36,-1.12,1.50),(0,-1.10,1.42)],.05,GOLD) for s_ in(-1,1)]; ball((0,-1.12,1.44),(.09,.08,.08),GOLD)
if base=="can":
    for k in "LR": h=Vector(P[k]); tube([h+Vector((0,-.04,.05)),h+Vector((0,-.06,.33))],.075,SKIN); ball(h+Vector((0,-.06,.33)),(.078,)*3,SKIN,seg=24); [tube([h+Vector((-.09,-.13,z_)),h+Vector((.09,-.13,z_))],.045,SKIN) for z_ in (.05,-.02,-.09)]
if base=="hug":
    HM=mat("hm","#ff3f62",rough=.2,coat=.8); n=64; g_=lambda t:(16*math.sin(t)**3/17,(13*math.cos(t)-5*math.cos(2*t)-2*math.cos(3*t)-math.cos(4*t))/17); v=[(0,-1.34,1.12),(0,-.86,1.12)]
    for r_,y_ in ((.45,-1.31),(.8,-1.22),(1,-1.08),(.8,-.92)): v+=[(g_(i/n*math.tau)[0]*.52*r_,y_,1.12+g_(i/n*math.tau)[1]*.52*r_) for i in range(n)]
    mesh("hrt",v,[(0,2+(i+1)%n,2+i) for i in range(n)]+[(2+j*n+i,2+j*n+(i+1)%n,2+(j+1)*n+(i+1)%n,2+(j+1)*n+i) for j in range(3) for i in range(n)]+[(1,2+3*n+i,2+3*n+(i+1)%n) for i in range(n)],HM,1)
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
if GEAR>=5 or OF in('hero','wizard'):   # 披風
    CAPE=mat('cp','#7d4be8',rough=.5) if OF=='wizard' else RED
    n,k=60,20; v=[]; f=[]; back=.55 if base in("atk","run","jump") else .12
    for j in range(k+1):
        e=j/k; z=1.33-(.86 if base=='back' else 1.12)*e
        for i in range(n+1):
            t=i/n; an=rad(62+236*t); rr=.43+(.62)*e**.8; fold=.055*e*math.sin(t*math.tau*5.5); v.append(Vector((math.sin(an)*(rr+fold),-math.cos(an)*(rr*.8+fold)+.03+back*e*e,z+.05*e*math.cos(t*math.tau*5.5))))
    for j in range(k):
        for i in range(n): p=j*(n+1)+i; f.append((p,p+1,p+n+2,p+n+1))
    mesh("cape",v,f,CAPE,1).modifiers.new("t","SOLIDIFY").thickness=.03
    for sx in (-1,1): ball((sx*.36,-.24,1.33),(.075,.06,.075),GOLD)
NEW[5]=mark()-m0
if OF:   # 衣櫃配件
    WHITE=mat("wh","#ffffff",rough=.5); DARK=mat("dk2","#232338",rough=.9 if OF=="pirate" else .45,coat=0 if OF=="pirate" else .3); GEM=mat("gem","#ff4f93",rough=.08,coat=1); SKY=mat("sky","#6fd0ff",rough=.1,coat=1)
    h=Vector(P["R"]) if not FI else Vector((0,0,-60)); d=Vector(P.get("sd",(0,0,1))).normalized(); xa=Vector((0,-1,0)).cross(d).normalized()
    def lat(p,m,c=(0,0,0),n=64,rot=(0,0,0),yk=1,on=1):       # 旋轉體，預設黐頭
        v=[(math.cos(t)*r_,math.sin(t)*r_*yk,z) for r_,z in p for t in [i/n*math.tau for i in range(n)]]; o=mesh("la",v,[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(len(p)-1) for i in range(n)],m,1); o.location=c; o.rotation_euler=rot; return tohead(o) if on else o
    def star(c,r,m,th=.05,ax=None,hd_=0):                        # 企身星星
        ax=ax or Vector((0,-1,0)); q=Vector((0,-1,0)).rotation_difference(ax).to_matrix(); v=[Vector(c)+q@Vector((math.sin(i*math.pi/5)*(r if i%2==0 else r*.47),0,math.cos(i*math.pi/5)*(r if i%2==0 else r*.47))) for i in range(10)]+[Vector(c)+q@Vector((0,-th,0)),Vector(c)+q@Vector((0,th,0))]
        o=mesh("sta",v,[(i,(i+1)%10,10) for i in range(10)]+[((i+1)%10,i,11) for i in range(10)],m); [setattr(p_,"use_smooth",False) for p_ in o.data.polygons]; return tohead(o) if hd_ else o
    def hp(u,v_,k=1.02): q=H(u,v_,k,hood); return q                # 帽面一點（同 H 一樣角度）
    def belt(z,m,d_=.05,r_=.05): tube([J(math.tau*i/24,z,d_) for i in range(24)],r_,m,True)
    tl=(rad(-6),0,0)
    LOW=.17 if size<=900 else 0      # 遊戲圖（560）個帽矮少少，唔會出界
    if OF=="chef":
        B4=set(bpy.data.objects)   # 廚師帽：成頂向後側，唔好切入毛毛帽邊
        lat([(.60,.86),(.66,.90),(.66,1.30),(.60,1.34)],WHITE); [tohead(ball((math.cos(t)*.44,math.sin(t)*.44,1.55-LOW),(.37,.37,.33),WHITE)) for t in [i/7*math.tau for i in range(7)]]; tohead(ball((0,0,1.68-LOW),(.56,.56,.36),WHITE)); lat([(.672,1.0),(.69,1.04),(.69,1.12),(.672,1.16)],RED)
        bpy.context.view_layer.update()
        for o in set(bpy.data.objects)-B4: o.matrix_basis=Matrix.Rotation(rad(-13),4,"X")@o.matrix_basis
        tube([J(math.tau*i/24,1.36,.05) for i in range(24)],.085,RED,True); ball(J(0,1.31,.12),(.10,.08,.08),RED); [tube([J(0,1.30,.13),J(s_*.22,1.17,.12)],.06,RED,rads=[1,1.3]) for s_ in (-1,1)]
        [ball(J(s_*rad(34),z,.03),(.04,.03,.04),DARK,seg=20) for s_ in (-1,1) for z in (.72,.88,1.04)]
        ST=mat("ste","#c3cede",rough=.18,coat=.8); tube([h-d*.30,h+d*.55],.045,ST); c_=h+d*.70; lat([(0,-.20),(.15,-.15),(.22,0),(.235,.06),(.20,.06),(.13,-.08),(0,-.10)],ST,tuple(c_),on=0,rot=(rad(55),0,0))
    elif OF=="fire":
        hr=Vector((hood.x*1.05,hood.y*1.06,hood.z*1.10)); R_=mat("rr","#e22531",rough=.22,coat=.9); A=62
        prof=[(math.sin(rad(A)*j/14),math.cos(rad(A)*j/14)) for j in range(15)]; o=lat([(max(.001,a_)*hr.x,b_*hr.z) for a_,b_ in prof],R_,yk=hr.y/hr.x,rot=(rad(-9),0,0)); o=lat([(1.08,.55),(1.36,.44),(1.40,.47),(1.36,.52),(1.06,.62)],R_,yk=.97,rot=(rad(-9),0,0))
        T_=Matrix.Rotation(rad(-9),3,"X"); [tohead(tube([T_@Vector((math.sin(q)*hr.x*1.01*math.cos(t),math.sin(q)*hr.y*1.01*math.sin(t),math.cos(q)*hr.z*1.01)) for q in [rad(x_) for x_ in (4,20,36,50)]],.045,GOLD)) for t in [i/6*math.tau+math.pi/6 for i in range(6)]]
        pc=T_@Vector((0,-hr.y*.80,hr.z*.72)); n_=Vector((0,-.80,.55)).normalized(); tohead(ball(pc,(.27,.07,.31),GOLD,Vector((0,-1,0)).rotation_difference(n_).to_euler())); star(pc+n_*.06,.19,WHITE,.05,n_,1)
        for z in (.72,1.02): tube([J(gap(z)+.05+(math.tau-2*gap(z)-.1)*i/30,z,.02) for i in range(31)],.052,mat("rf","#eef3ff",rough=.25,coat=.8))
        ST=mat("ste","#d8a02a",rough=.2,coat=.8); tube([h-d*.35+Vector((.12,.1,-.35)),h-d*.28,h+d*.05],.075,RED); tube([h,h+d*.45],.085,ST,rads=[1,.8]); tube([h+d*.42,h+d*.56],.12,ST,rads=[.9,1.1])
    elif OF=="princess":
        for k_ in range(3):                                   # 三層裙
            r0,r1,z0,z1=.52+.06*k_,.78+.13*k_,.98-.16*k_,.62-.16*k_; n=96; v=[(math.sin(t)*(r0+(r1-r0)*e)*(1+.05*e*math.cos(t*14)),-math.cos(t)*(r0+(r1-r0)*e)*.92*(1+.05*e*math.cos(t*14)),z0+(z1-z0)*e**1.3) for e in [j/8 for j in range(9)] for t in [i/n*math.tau for i in range(n)]]
            o=mesh("sk",v,[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(8) for i in range(n)],[mat("s0","#ff8fbd",rough=.5,coat=.2),mat("s1","#ffb3d2",rough=.5,coat=.2),mat("s2","#ffd6e8",rough=.5,coat=.2)][k_],1); o.modifiers.new("t","SOLIDIFY").thickness=.03
        belt(.98,GOLD,.06,.05); [ball(J(rad(s_*20),1.0,.10),(.11,.05,.07),GEM,(0,s_*.4,0)) for s_ in (-1,1)]; ball(J(0,1.0,.12),(.055,)*3,GOLD,seg=24)
        A=[rad(x_) for x_ in range(-62,63,2)]; cr=lambda t,z:Vector((math.sin(t)*hood.x*.66,-math.cos(t)*hood.y*.66-.02,hood.z*.80+z)); v=[]; f=[]
        for i,t in enumerate(A): hh=.14+.30*abs(math.cos(t*4.35))**1.5*(1.15-abs(t)*.55); v+=[cr(t,-.10),cr(t,hh)]
        f=[(2*i,2*i+2,2*i+3,2*i+1) for i in range(len(A)-1)]; o=tohead(mesh("ti",v,f,GOLD)); o.modifiers.new("t","SOLIDIFY").thickness=.06
        [tohead(ball(cr(rad(t*41.4),(.14+.30*(1.15-abs(rad(t*41.4))*.55))+.03),(.06,)*3,WHITE,seg=24)) for t in (-1,0,1)]; tohead(ball(cr(0,.13)+Vector((0,-.05,0)),(.10,.05,.13),GEM)); [tohead(ball(cr(rad(s_*41.4),.10)*1.04,(.065,.05,.08),SKY)) for s_ in (-1,1)]
        tube([h-d*.25,h+d*.62],.035,WHITE); star(h+d*.82,.28,GOLD,.08)
    elif OF=="doctor":
        o=lat([(1.0,0),(1.0,.13)],WHITE); bpy.data.objects.remove(o); q=[Vector((math.sin(t)*hood.x*.80,-math.cos(t)*hood.y*.80,hood.z*.62)) for t in [i/32*math.tau for i in range(32)]]; tohead(tube(q,.075,WHITE,True)); ST=mat("ste","#cfd9ea",rough=.12,coat=1); n_=Vector((0,-.86,.42)).normalized(); c_=Vector((0,-hood.y*.86,hood.z*.70)); e=Vector((0,-1,0)).rotation_difference(n_).to_euler(); tohead(ball(c_,(.27,.06,.27),ST,e)); tohead(ball(c_+n_*.055,(.20,.02,.20),mat('mir','#eef4ff',rough=.08,coat=1),e)); tohead(ball(c_+n_*.07,(.06,.03,.06),DARK,e,24))
        SC=mat("sc","#2f3c66",rough=.35,coat=.6); tube([J(rad(-70),1.36,.05),J(rad(-34),1.20,.07),J(rad(-14),1.02,.08),J(0,.92,.09),J(rad(14),1.02,.08),J(rad(34),1.20,.07),J(rad(70),1.36,.05)],.034,SC); tube([J(0,.92,.09),J(rad(6),.80,.10),J(rad(16),.72,.09)],.034,SC); ball(J(rad(18),.70,.10),(.10,.05,.10),ST)
        c_=h+Vector((.02,-.05,-.42)); bg=mat("bg","#e8313f",rough=.4,coat=.5); bpy.ops.mesh.primitive_cube_add(size=1); o=bpy.context.object; o.location=c_; o.scale=(.56,.24,.40); m_=o.modifiers.new("b","BEVEL"); m_.width=.09; m_.segments=5; fin(o,bg); tube([c_+Vector((-.14,0,.18)),h+Vector((-.10,-.03,-.03)),h+Vector((.10,-.03,-.03)),c_+Vector((.14,0,.18))],.032,WHITE); [ball(c_+Vector((s_*.055,-.125,.035)),(.085,.03,.085),WHITE,seg=32) for s_ in (-1,1)]; ball(c_+Vector((0,-.125,-.03)),(.10,.03,.10),WHITE,(0,rad(45),0),32)
    elif OF=="pirate":
        o=lat([(.001,1.22),(.45,1.18),(.78,.98),(.92,.66),(.94,.58)],DARK,rot=tl); n=96; v=[]                 # 三角帽：帽邊三面反上
        for j in range(9):
            e=j/8
            for i in range(n): t=i/n*math.tau; up_=.5+.5*math.cos(3*(t+math.pi/2)); r_=.92+e*(.62-.34*up_); v.append((math.cos(t)*r_*1.05,math.sin(t)*r_,.60+e**1.1*(.12+.52*up_)))
        o=tohead(mesh("br",v,[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(8) for i in range(n)],DARK,1)); o.modifiers.new("t","SOLIDIFY").thickness=.06; o.rotation_euler=tl
        o=tohead(tube([Vector(v[8*n+i*4]) for i in range(24)],.045,GOLD,True)); o.rotation_euler=tl; q=Vector((0,-1.27,.93)); tohead(ball(q+Vector((0,.0,.03)),(.17,.06,.155),WHITE)); tohead(ball(q+Vector((0,-.005,-.12)),(.095,.05,.07),WHITE)); [tohead(ball(q+Vector((s_*.065,-.055,.02)),(.038,.02,.045),DARK,seg=20)) for s_ in (-1,1)]
        belt(.66,mat("be","#5a3420",rough=.5),.05,.065); ball(J(0,.66,.10),(.12,.05,.10),GOLD); [tube([J(-gap(z)+2*gap(z)*i/6,z,-.03) for i in range(7)],.032,mat("sp","#2f55b8",rough=.6)) for z in (.78,.90,1.14,1.26)]
        BR=mat("br2","#b5752f",rough=.3,coat=.6); [tube([h+d*a_,h+d*b_],r_,m_) for a_,b_,r_,m_ in ((-.25,.12,.075,BR),(.12,.42,.10,BR),(.42,.74,.13,BR),(-.27,-.20,.095,GOLD),(.09,.15,.115,GOLD),(.39,.45,.145,GOLD),(.70,.78,.155,GOLD))]; ball(h+d*.78,(.11,.11,.11),SKY)
    elif OF=="space":
        big=Vector((hood.x*1.10,hood.y*1.12,hood.z*1.10)); v=[]
        for j in range(K+1):
            for i in range(N): t=i/N*math.tau; q0=opening(t)-3; q=q0+(180-q0)*j/K; v.append(H(math.cos(t)*q,math.sin(t)*q,1,big))
        tohead(mesh("hel",v,[(j*N+i,(j+1)*N+i,(j+1)*N+(i+1)%N,j*N+(i+1)%N) for j in range(K) for i in range(N)],WHITE)); tohead(tube([H(math.cos(i/40*math.tau)*(opening(i/40*math.tau)-3),math.sin(i/40*math.tau)*(opening(i/40*math.tau)-3),1,big) for i in range(40)],.085,BLUE,True))
        tohead(tube([Vector((.42,.1,1.10)),Vector((.50,.1,1.62))],.03,DARK)); tohead(ball((.50,.1,1.68),(.10,)*3,RED,seg=32)); tohead(tube([Vector((-.14,-.62,1.10)),Vector((-.14,.55,1.12))],.05,RED)); tohead(tube([Vector((.14,-.62,1.10)),Vector((.14,.55,1.12))],.05,BLUE))
        bpy.ops.mesh.primitive_cube_add(size=1); o=bpy.context.object; o.location=J(0,.88,.06); o.scale=(.50,.16,.32); m_=o.modifiers.new("b","BEVEL"); m_.width=.05; m_.segments=4; fin(o,mat("pn","#cfd7e8",rough=.35,coat=.5)); [ball(J(0,.88,.06)+Vector((x_,-.09,z_)),(.045,.03,.045),m_,seg=20) for x_,z_,m_ in ((-.15,.07,RED),(0,.07,GOLD),(.15,.07,BLUE))]; tube([J(0,.88,.06)+Vector((-.15,-.09,-.06)),J(0,.88,.06)+Vector((.15,-.09,-.06))],.03,SKY)
        bpy.ops.mesh.primitive_cube_add(size=1); o=bpy.context.object; o.location=(0,.62,.98); o.scale=(.86,.34,.80); m_=o.modifiers.new("b","BEVEL"); m_.width=.1; m_.segments=4; fin(o,WHITE)
        tube([h-d*.32,h+d*.95],.03,DARK); xa=-xa; fc=h+d*.70+xa*.04; v=[fc+xa*(.62*u)+d*(.24*w_)+Vector((0,.05*math.sin(u*5),0)) for u in [i/8 for i in range(9)] for w_ in (-1,1)]; o=mesh("fg",v,[(2*i,2*i+1,2*i+3,2*i+2) for i in range(8)],BLUE,1); o.modifiers.new("t","SOLIDIFY").thickness=.04; star(fc+xa*.32+Vector((0,-.07,0)),.15,GOLD,.04)
    elif OF=="hero":
        def patch(u0,ru,rv,v0,k=1.012):                       # 貼面嘅眼罩（薄，唔會遮住對眼）
            n=48; v=[H(u0+math.cos(i/n*math.tau)*ru*q/8,v0+math.sin(i/n*math.tau)*rv*q/8,k-(.03 if q==8 else 0)) for q in range(9) for i in range(n)]; tohead(mesh("mk",v,[(q*n+i,(q+1)*n+i,(q+1)*n+(i+1)%n,q*n+(i+1)%n) for q in range(8) for i in range(n)],RED))
        [patch(s_*22,15.5,13.5,-7) for s_ in (-1,1)]; patch(0,12,6,-5,1.008)
        belt(.64,GOLD,.05,.06); ball(J(0,.64,.10),(.12,.05,.10),RED); star(J(0,1.0,.07),.22,GOLD,.06)
    elif OF=="wizard":
        PU=mat("pu","#5b35c4",rough=.5,coat=.3,col2="#8d63f2",z0=2.6,z1=4.4); lat([(.90,.60),(1.44,.50),(1.48,.54),(1.44,.59),(.90,.70)],PU,rot=tl,yk=.95); pts=[Vector((0,.02,.55)),Vector((0,.04,.95)),Vector((.03,.06,1.35)),Vector((.16,.08,1.72)),Vector((.42,.06,1.96))]
        o=tube(pts,.98,PU,rads=[1,.72,.42,.20,.05]); tohead(o); o.rotation_euler=tl; o=lat([(.99,.62),(1.02,.66),(.95,.84),(.90,.86)],GOLD,rot=tl,yk=.97); [star(c_,r_,GOLD,.05,Vector(n_).normalized(),1) for c_,r_,n_ in (((0,-.72,1.12),.20,(0,-1,.45)),((-.46,-.60,1.02),.12,(-.5,-1,.4)))]
        tube([J(rad(-60),1.35,.06),J(0,1.24,.10),J(rad(60),1.35,.06)],.03,GOLD); WD=mat("wd3","#8a5a2c",rough=.6); tube([h-d*.55,h+d*.62],.05,WD); ball(h+d*.80,(.21,)*3,mat("orb","#6fe0ff",rough=.05,coat=1,emit=.35)); [ball(h+d*.80+xa*x_+d*z_+Vector((0,-.1,0)),(.05,)*3,GOLD,seg=16) for x_,z_ in ((-.30,.1),(.28,.22),(.05,.36))]
head.rotation_euler=(0,rad(P["roll"]*1.5),rad(0 if base=="back" else -P["yaw"]*.28)); root.rotation_euler=(rad(P["lean"]),rad(P["roll"]),rad(P["yaw"])); root.location=(0,0,bz)
def area(loc,e,sz,col,tgt=(0,0,1.7)): l=bpy.data.lights.new("l","AREA"); l.energy=e; l.size=sz; l.color=col; o=bpy.data.objects.new("l",l); o.location=loc; o.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat("-Z","Y").to_euler(); sc.collection.objects.link(o)
area((-3.4,-5,5.6),390,3,(1,.96,.9)); area((4.4,-4,2.4),150,4,(.86,.92,1)); area((2.8,3.6,5),480,2,(1,.93,.8)); area((-3.8,2.8,3.4),300,2,(1,.9,.75))
w=bpy.data.worlds.new("w"); sc.world=w; w.use_nodes=True; w.node_tree.nodes["Background"].inputs[0].default_value=(.85,.92,1,1); w.node_tree.nodes["Background"].inputs[1].default_value=.55
cam=bpy.data.cameras.new("c"); cam.lens=91; co=bpy.data.objects.new("c",cam); co.location=(0,-12.6,2.3); co.rotation_euler=(Vector((.10,0,1.86))-co.location).to_track_quat("-Z","Y").to_euler(); sc.collection.objects.link(co); sc.camera=co
r=sc.render; r.engine="CYCLES"; sc.cycles.samples=spp; sc.cycles.use_denoising=True; sc.cycles.adaptive_threshold=.03; sc.cycles.max_bounces=5; r.threads_mode="FIXED"; r.threads=thr; r.hair_type="STRAND"; sc.cycles_curves.shape="RIBBONS"
r.film_transparent=True; r.resolution_x=r.resolution_y=size; r.image_settings.file_format="PNG"; r.image_settings.color_mode="RGBA"; sc.view_settings.view_transform="Standard"; r.filepath=out

if ICON:   # 只留新裝備，擺正鏡頭
    keep=NEW[GEAR]; [setattr(o,"hide_render",True) for o in bpy.data.objects if o.type in("MESH","CURVE") and o not in keep]
    head.rotation_euler=(0,0,0); root.rotation_euler=(0,0,rad(-14 if GEAR in(3,4) else 0)) if GEAR!=5 else (0,0,rad(180)); root.location=(0,0,0); bpy.context.view_layer.update()
    pt=[o.matrix_world@Vector(c) for o in keep for c in o.bound_box]; lo=Vector([min(p[i] for p in pt) for i in range(3)]); hi=Vector([max(p[i] for p in pt) for i in range(3)]); mid=(lo+hi)/2
    co.location=mid+Vector((0,-12,1.6)); co.rotation_euler=(mid-co.location).to_track_quat("-Z","Y").to_euler(); cam.lens=36*12.1/(max(hi.x-lo.x,hi.z-lo.z)*1.12)
bpy.ops.render.render(write_still=True)
