# 英文字 3D 圖：60 個角色（生果 25、動物 25、蔬菜 10）＋ things() 其他字。用法：Blender -b -P words.py -- 字1,字2,… 輸出資料夾 闊度 samples threads
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(sys.argv[sys.argv.index("-P")+1])))
import kit, importlib, random
A=sys.argv[sys.argv.index("--")+1:]; NAMES=A[0].split(","); OUT,SIZE,SPP,THR=A[1],int(A[2]),int(A[3]),int(A[4])
def build(name):
    importlib.reload(kit); g=globals(); g.update({k:v for k,v in vars(kit).items() if not k.startswith("__")}); random.seed(7)
    M=lambda c,c2=None,z0=.5,z1=2.1,r=.4,**k: mat("m",c,rough=r,sss=.06,col2=c2,z0=z0,z1=z1,**k)
    BLK=mat("k","#1c0f0c",rough=.06,coat=1); WHT=mat("w","#ffffff",rough=.4); SHN=mat("s","#ffffff",emit=1.6); BLU=mat("bl","#ff8f8a",rough=.6,coat=0); LIP=mat("l","#5a2418",rough=.5); MTH=mat("mo","#a3223a",rough=.5)
    GRN=M("#3f9f35","#7fd14e",.8,2.5); LEAF=M("#4cb23c"); STEM=M("#8a5a2c"); LIMB=mat("li","#4a3526",rough=.5); SHOE=mat("sh","#2f7be8",rough=.3,coat=.5); DK=mat("dk","#3a2a22",rough=.5)
    bpy.context.view_layer.update()
    def lathe(p,m,cz=0,ribs=0,amp=0,front=1,s=1,sub=1,n=72,yk=1,x=0):
        L=[]                                              # p=[(半徑,高)] 平滑插值
        for i in range(len(p)-1):
            a,b,c,d=p[max(0,i-1)],p[i],p[i+1],p[min(len(p)-1,i+2)]
            for j in range(6): t=j/6; L.append(tuple(.5*((2*b[k])+(c[k]-a[k])*t+(2*a[k]-5*b[k]+4*c[k]-d[k])*t*t+(-a[k]+3*b[k]-3*c[k]+d[k])*t**3) for k in (0,1)))
        L.append(p[-1]); mid=(p[0][1]+p[-1][1])/2; v=[]; f=[]
        for r_,z in L:
            for i in range(n):
                t=i/n*math.tau; q=max(0,r_)*s*(1-amp*(1-abs(math.cos(t*ribs/2)))**2 if ribs else 1); y=math.sin(t)*q*yk; v.append((x+math.cos(t)*q,y*(front if y<0 else 1),cz+mid+(z-mid)*s))
        for j in range(len(L)-1):
            for i in range(n): f.append((j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i))
        return mesh("lathe",v,f,m,sub)
    def hit(x,z,y0=-6):
        dg=bpy.context.evaluated_depsgraph_get(); ok,p,nn,*_=sc.ray_cast(dg,Vector((x,y0,z)),Vector((0,1,0))); return (p,nn) if ok else (Vector((x,-.5,z)),Vector((0,-1,0)))
    def dome(x,z,ru,rv,m,dep=.05,push=0):
        p,nn=hit(x,z)
        if nn.y==-1 and p.y==-.5: return
        nn=Vector((nn.x*.6,nn.y,nn.z*.6)).normalized(); return ball(p+nn*push,(ru,dep,rv),m,Vector((0,-1,0)).rotation_difference(nn).to_euler(),32)
    def line(pts,r,m,rads=None,push=.008): return tube([hit(x,z)[0]+Vector((0,-push,0)) for x,z in pts],r,m,rads=rads)
    def eyes(z,dx,r=.095,x0=0):
        P=[hit(x0+s*dx,z)[0] for s in (-1,1)]; 
        for p in P: ball(p,(r,.055,r*1.18),BLK,seg=32)
        for p in P: ball(p+Vector((r*.32,-.05,r*.45)),(r*.33,.02,r*.33),SHN,seg=16); ball(p+Vector((-r*.3,-.05,-r*.4)),(r*.15,.012,r*.15),SHN,seg=12)
    def face(z,dx=.24,r=.095,x0=0,mouth=1,bl=1,k=1):
        S_=[(x0+q*.13*k,z-.17*k-(1-(q*q))*.09*k) for q in (-1,-.5,0,.5,1)]; mp=[hit(*q)[0] for q in S_] if mouth else []; bp=[hit(x0+s*(dx+.17*k),z-.15*k) for s in (-1,1)] if bl else []
        eyes(z,dx,r,x0)
        for p,nn in bp: ball(p,(.085*k,.025,.055*k),BLU,Vector((0,-1,0)).rotation_difference(nn).to_euler(),24)
        if mouth: tube([p+Vector((0,-.012,0)) for p in mp],.02*k,LIP,rads=[.7,1,1,1,.7])
    def limbs(az,ax,lz,lx=.22,foot=1):       # 手（白手套）腳（藍鞋）
        for s in (-1,1):
            a=Vector((s*ax,-.02,az)); h=Vector((s*(ax+.30),-.24,az+(.26 if s>0 else -.16))); tube([a,(a+h)/2+Vector((s*.06,0,-.08)),h],.042,LIMB); ball(h,(.095,.09,.095),WHT,seg=24)
            if foot: tube([(s*lx,0,lz+.12),(s*lx*1.05,0,.16)],.05,LIMB); ball((s*lx*1.08,-.07,.09),(.13,.19,.09),SHOE,seg=24); ball((s*lx*1.08,-.07,.035),(.137,.197,.04),WHT,seg=24)
    def leaf(p,d,l=.42,w=.15,m=None):
        p,d=Vector(p),Vector(d).normalized(); x=d.cross(Vector((0,1,0))).normalized(); v=[];f=[]; n=10
        for i in range(n+1):
            t=i/n; c=p+d*l*t+Vector((0,-.02,-.12*l*t*t*2)); q=w*math.sin(math.pi*min(1,t*.96+.04))**.8; v+=[c-x*q,c+Vector((0,-.035,-.02)),c+x*q]
        for i in range(n): f+=[(3*i,3*i+1,3*i+4,3*i+3),(3*i+1,3*i+2,3*i+5,3*i+4)]
        o=mesh("leaf",v,f,m or LEAF,1); q=o.modifiers.new("t","SOLIDIFY"); q.thickness=.03; return o
    stem=lambda z,h=.24,r=.045,m=None: tube([(0,0,z-.08),(.02,0,z+h*.5),(.09,0,z+h)],r,m or STEM,rads=[1.1,.9,1.1])
    circ=lambda r,z0,n=10:[(r*math.sin(math.pi*i/n),z0+r-r*math.cos(math.pi*i/n)) for i in range(n+1)]
    ell=lambda r,h,z0,n=10:[(r*math.sin(math.pi*i/n),z0+h/2-h/2*math.cos(math.pi*i/n)) for i in range(n+1)]
    def calyx(z,n,l,w,m=None,d=-.15,r0=0): [leaf((math.cos(i/n*math.tau)*r0,math.sin(i/n*math.tau)*r0,z),(math.cos(i/n*math.tau),math.sin(i/n*math.tau),d),l,w,m) for i in range(n)]
    def cut(prof,skin,pith,flesh,s1=.94,s2=.86,k=.12): lathe(prof,skin,front=k); lathe(prof,pith,s=s1,front=k+.05); return lathe(prof,flesh,s=s2,front=k+.13)
    n=name
    def fruit():
        if n=="apple": lathe([(0,.5),(.3,.4),(.62,.62),(.80,1.15),(.72,1.6),(.42,1.82),(.12,1.72),(0,1.66)],M("#d3141f","#ff4a3d")); stem(1.74,.3); leaf((.05,0,1.88),(1,-.3,.5),.5,.17); face(1.2); limbs(1.05,.74,.4)
        elif n=="banana":
            Y=M("#f7b81a","#ffe552"); pts=[(.42,0,.42),(.02,-.05,.68),(-.16,-.08,1.2),(-.05,-.05,1.75),(.30,0,2.18)]; tube(pts,.36,Y,rads=[.42,.92,1.06,.92,.36]); ball((.44,0,.40),(.13,.13,.11),DK); tube([(.27,0,2.14),(.40,0,2.36)],.09,M("#8f7a22")); face(1.35,.17,.085,-.13,k=.85); limbs(1.05,.30,.5,.18)
        elif n=="orange": lathe(circ(.80,.36),M("#f57c00","#ffae2b")); [ball(hit(x,z)[0],(.012,.008,.012),M("#d96a00"),seg=8) for x,z in [(random.uniform(-.62,.62),random.uniform(.6,1.8)) for _ in range(34)]]; calyx(1.95,5,.16,.06); leaf((.03,0,1.95),(1,-.3,.55),.5,.18); face(1.22); limbs(1.05,.76,.4)
        elif n=="grape":
            G=[M("#6a28b8","#a25be8"),M("#7d38cc","#b574f2")]
            for i,(z,row) in enumerate([(1.72,[-.6,-.2,.2,.6]),(1.42,[-.66,.66]),(1.12,[-.52,.52]),(.84,[-.34,0,.34]),(.55,[-.13,.15])]):
                for j,x in enumerate(row): ball((x,random.uniform(-.06,.06),z),(.27,)*3,G[(i+j)%2],seg=32); ball((x*.7,.24,z),(.27,)*3,G[(i+j+1)%2],seg=24)
            ball((0,-.14,1.3),(.47,.42,.45),G[1],seg=48); stem(1.95,.28,.055); leaf((0,0,2.02),(1,-.3,.35),.5,.22); leaf((0,0,2.02),(-1,-.3,.35),.42,.2); face(1.36,.19,.09,k=.9); limbs(1.12,.70,.5,.18)
        elif n=="strawberry":
            lathe([(0,.38),(.22,.44),(.52,.85),(.76,1.35),(.70,1.68),(.40,1.82),(0,1.82)],M("#e0142c","#ff4b52")); S1=mat("sd","#ffe07a",rough=.4)
            for z,k in ((1.68,5),(1.42,6),(1.08,6),(.80,4),(.58,3)):
                for i in range(k): x=(i-(k-1)/2)*.27+(.0 if k%2 else 0); 
                for i in range(k):
                    x=(i-(k-1)/2)*(.26 if z>.7 else .16); 
                    if abs(x)<.4 and .95<z<1.5: continue
                    dome(x,z,.026,.042,S1,.02)
            calyx(1.83,8,.48,.13,d=-.12); stem(1.85,.24); face(1.3); limbs(1.12,.70,.45,.18)
        elif n=="watermelon":
            def half(r,y,m,z0=1.75):
                k=40; v=[(math.cos(math.pi*i/k)*r,s*y,z0-math.sin(math.pi*i/k)*r) for s in (-1,1) for i in range(k+1)]; o=mesh("h",v,[tuple(range(k,-1,-1)),tuple(range(k+1,2*k+2))]+[(i,i+1,k+2+i,k+1+i) for i in range(k)]+[(0,k+1,2*k+1,k)],m); [setattr(p,"use_smooth",False) for p in o.data.polygons]; b=o.modifiers.new("b","BEVEL"); b.width=.03; b.segments=3; b.limit_method="ANGLE"; return o
            half(1.12,.20,M("#1f8a38","#34b04a")); half(1.02,.215,M("#e9f9c8")); half(.94,.235,M("#f02f45","#ff5a63"))
            for x,z in [(-.62,1.55),(.62,1.55),(-.58,1.18),(.58,1.18),(0,.98),(-.3,.95),(.3,.95),(0,1.62)]: dome(x,z,.035,.055,BLK,.02)
            face(1.42,.26); limbs(1.25,.95,.7,.24)
        elif n=="pear": lathe([(0,.38),(.42,.42),(.76,.80),(.70,1.2),(.42,1.62),(.36,1.95),(.18,2.1),(0,2.1)],M("#9fc422","#e3ec5a")); stem(2.1,.24); leaf((.05,0,2.2),(1,-.3,.4),.42,.15); face(1.12); limbs(1.0,.70,.4)
        elif n=="peach": lathe([(0,.40),(.45,.45),(.80,.95),(.76,1.45),(.45,1.80),(.1,1.76),(0,1.70)],M("#ff8f6b","#ffc49a")); line([(-.02,1.74),(-.13,1.66),(-.2,1.5)],.018,M("#e8604f"),[1,1,.2]); stem(1.74,.14); leaf((.02,0,1.8),(1,-.3,.4),.55,.17); leaf((.02,0,1.8),(-1,-.3,.4),.48,.16); face(1.16); limbs(1.02,.76,.4)
        elif n=="lemon": lathe([(0,.36),(.10,.40),(.16,.52),(.52,.78),(.70,1.2),(.52,1.65),(.16,1.92),(.10,2.04),(0,2.06)],M("#f7c51e","#fff05e")); leaf((.02,0,2.0),(1,-.3,.35),.46,.16); face(1.25); limbs(1.08,.66,.5)
        elif n=="cherry":
            R=M("#c40f26","#ff3348",.4,1.4)
            for s in (-1,1): ball((s*.47,0,.98),(.50,.48,.48),R); tube([(s*.45,0,1.40),(s*.36,0,1.85),(.05,0,2.28)],.035,M("#6f9a2f"))
            leaf((.05,0,2.26),(1,-.3,.1),.6,.2); face(1.03,.14,.075,-.47,k=.7); face(1.03,.14,.075,.47,k=.7); limbs(.92,.92,.55,.42)
        elif n=="mango": o=lathe([(0,.36),(.45,.45),(.76,.9),(.72,1.4),(.45,1.85),(.15,2.0),(0,2.0)],M("#ff9a1f","#ff5b3a",1.0,2.0)); o.rotation_euler=(0,.16,0); o.location=(-.18,0,0); stem(1.95,.16).location=(.10,0,0); leaf((.14,0,2.06),(1,-.3,.3),.42,.15); face(1.15); limbs(1.0,.74,.4)
        elif n=="pineapple":
            lathe(ell(.66,1.42,.36),M("#f09a12","#ffd447")); L=M("#b8700c",r=.6)
            for d in (-1,1):
                for c in (-1.1,-.75,-.4,0,.4,.75,1.1): 
                    pts=[(x,1.07+c+d*x*1.1) for x in [i*.1 for i in range(-6,7)] if .47<1.07+c+d*x*1.1<1.68 and x*x/.38+(c+d*x*1.1)**2/.45<.96]
                    if len(pts)>1: line(pts,.012,L,push=0)
            for h,k,l,t in ((1.70,8,.5,.7),(1.78,7,.62,1.5),(1.85,5,.7,3.5)): [leaf((0,0,h),(math.cos(i/k*math.tau+h*9),math.sin(i/k*math.tau+h*9),t),l,.11,GRN) for i in range(k)]
            face(1.12,.22); limbs(1.0,.62,.4,.2)
        elif n=="coconut": cut(circ(.80,.36),M("#6b4022","#94603a",r=.9,coat=0),M("#5a3218"),M("#ffffff"),.97,.86); face(1.22); limbs(1.05,.78,.4)
        elif n=="kiwi":
            cut(ell(.80,1.5,.36),M("#7a5526","#a37a3e",r=.9,coat=0),M("#d9ee9a"),M("#7cc62f","#96da45"),.95,.90); ball((0,-.10,1.12),(.40,.10,.36),M("#f3f8d6")); [dome(math.cos(t)*.56,1.12+math.sin(t)*.52,.022,.04,BLK,.02) for t in [i/16*math.tau for i in range(16)]]; face(1.2,.18,.08,k=.8,bl=0); limbs(1.02,.76,.4)
        elif n=="melon": lathe(circ(.80,.36),M("#8fca62","#cdeb9c"),ribs=10,amp=.05); L=M("#eef7d2",r=.7); [line([(x,z) for x,z in [(.12*i,1.16+c+d*.12*i*.8) for i in range(-6,7)] if (x/.72)**2+((z-1.16)/.72)**2<1 and not(abs(x)<.45 and .93<z<1.4)],.014,L,push=0) for d in (-1,1) for c in (-.9,-.62,.62,.9)]; tube([(0,0,1.92),(0,0,2.12)],.045,M("#6f9a3a")); tube([(-.18,0,2.12),(.18,0,2.14)],.045,M("#6f9a3a")); face(1.22); limbs(1.05,.76,.4)
        elif n=="plum": lathe([(0,.40),(.45,.45),(.74,.95),(.70,1.45),(.42,1.78),(.1,1.74),(0,1.70)],M("#4b1f8a","#8f4fd6")); line([(.0,1.72),(.12,1.62),(.18,1.46)],.016,M("#36136a"),[1,1,.2]); stem(1.74,.2); leaf((.04,0,1.86),(1,-.3,.4),.44,.15); face(1.16); limbs(1.02,.72,.4)
        elif n=="tomato": lathe([(0,.44),(.5,.42),(.86,.85),(.84,1.25),(.55,1.58),(.15,1.54),(0,1.5)],M("#d81e17","#ff5a3a"),ribs=6,amp=.06); calyx(1.57,6,.42,.08,d=.02); stem(1.55,.2,.045,LEAF); face(1.05); limbs(.95,.82,.4)
        elif n=="blueberry":
            lathe(circ(.80,.36),M("#2f49b8","#6f8df0")); 
            for i in range(8): t=i/8*math.tau; leaf((math.cos(t)*.2,math.sin(t)*.2,1.92),(math.cos(t)*.4,math.sin(t)*.4,1),.22,.09,M("#28409f"))
            ball((0,0,1.93),(.22,.22,.04),M("#1c2c78")); face(1.22); limbs(1.05,.76,.4)
        elif n=="avocado": p=[(0,.36),(.45,.42),(.76,.82),(.68,1.25),(.44,1.65),(.32,1.98),(.14,2.12),(0,2.13)]; cut(p,M("#1f4a1c","#3a7328",r=.6),M("#8fc43a"),M("#f3f0a0"),.95,.88); ball((0,-.14,.80),(.27,.2,.27),M("#7a4320","#a8642f",.5,1.1)); face(1.42,.17,.08,k=.75); limbs(1.1,.66,.4)
        elif n=="papaya": p=[(0,.34),(.40,.42),(.70,.85),(.64,1.35),(.42,1.8),(.18,2.12),(0,2.16)]; cut(p,M("#e8a21a","#8fbf3a",.8,2.0),M("#ffc04a"),M("#ff7a2e","#ff9a45"),.95,.89); [ball((random.uniform(-.17,.17),-.12,random.uniform(.62,.95)),(.05,.05,.05),BLK,seg=16) for _ in range(20)]; face(1.38,.18,.08,k=.78); limbs(1.12,.62,.4)
        elif n=="lychee":
            ball((0,0,1.22),(.72,.70,.74),M("#fff4ee")); R=M("#c81f3f","#f0566b",.3,1.2)
            v=lathe([(0,.36),(.42,.42),(.74,.72),(.80,1.02),(.78,1.06),(.7,1.04)],R)
            for i in range(120):
                t=i*2.39996; z=.42+.6*(i/120); q=.80*math.sqrt(max(.05,1-((z-1.12)/.80)**2)); ball((math.cos(t)*q,math.sin(t)*q,z),(.06,.06,.05),R,seg=10)
            face(1.42,.22); stem(1.94,.2); leaf((.04,0,2.0),(1,-.3,.4),.44,.15); limbs(1.0,.78,.4)
        elif n=="durian":
            D=M("#7f9a24","#c3cc4e"); D2=M("#a5a030","#e0dc78"); lathe(ell(.72,1.42,.40),D)
            for i in range(190):
                z=1-2*(i+.5)/190; t=i*2.39996; r=math.sqrt(1-z*z); d=Vector((math.cos(t)*r,math.sin(t)*r,z)); p=Vector((d.x*.71,d.y*.71,1.11+d.z*.70))
                if d.y<-.55 and abs(p.x)<.47 and .85<p.z<1.45: continue
                bpy.ops.mesh.primitive_cone_add(vertices=8,radius1=.085,depth=.21,location=p+d*.07,rotation=d.to_track_quat("Z","Y").to_euler()); fin(bpy.context.object,D2)
            tube([(0,0,1.8),(.02,0,2.1)],.075,STEM); face(1.2,.22); limbs(1.0,.76,.4)
        elif n=="dragon fruit":
            P_=M("#e0187a","#ff5aa8"); cut(ell(.72,1.5,.38),P_,M("#ff9cc8"),M("#ffffff"),.95,.86)
            for i in range(9): t=math.pi*(i+.5)/9-.0; [leaf((s*.70*math.sin(t),.0,1.13-.74*math.cos(t)),(s*(.9*math.sin(t)+.1),.0,.9),.32,.12,M("#e0187a","#8fd04a",1.0,2.2)) for s in (-1,1)]
            [leaf((0,0,1.8),(math.cos(i),.3*math.sin(i),2),.5,.12,M("#e0187a","#9bd84e",1.7,2.2)) for i in (0,1.2,2.2,3.1)]
            [dome(x,z,.018,.026,BLK,.015) for x,z in [(random.uniform(-.48,.48),random.uniform(.6,1.68)) for _ in range(46)] if (x/.55)**2+((z-1.13)/.58)**2<1 and not(abs(x)<.44 and .9<z<1.42)]
            face(1.22,.2,.085,k=.85); limbs(1.0,.74,.4)
        elif n=="starfruit":
            v=[];k=10
            for y,s in ((-.30,.80),(-.20,1),(.2,1),(.3,.8)):
                for i in range(k): r=(.98 if i%2==0 else .56)*s; t=i/k*math.tau; v.append((math.sin(t)*r,y,1.22+math.cos(t)*r))
            f=[tuple(range(k))[::-1],tuple(range(3*k,4*k))]+[(j*k+i,j*k+(i+1)%k,(j+1)*k+(i+1)%k,(j+1)*k+i) for j in range(3) for i in range(k)]
            o=mesh("star",v,f,M("#f2b90f","#ffef5a")); b=o.modifiers.new("b","BEVEL"); b.width=.09; b.segments=5; face(1.24,.2,.09,k=.9); limbs(1.02,.60,.62,.3)
        elif n=="grapefruit":
            cut(circ(.80,.36),M("#f58a1f","#ffb347"),M("#fff3df"),M("#fff0e4"),.97,.93)
            for i in range(10):
                t0,t1=(i+.06)/10*math.tau,(i+.94)/10*math.tau; pts=[(.24,(t0+t1)/2)]+[(.70,t0+(t1-t0)*q/6) for q in range(7)]; v=[(math.cos(t)*r,y,1.16+math.sin(t)*r) for y in (-.13,-.05) for r,t in pts]; kk=len(pts); o=mesh("seg",v,[tuple(range(kk)),tuple(range(kk,2*kk))[::-1]]+[(a,kk+a,kk+(a+1)%kk,(a+1)%kk) for a in range(kk)],M("#f23a50","#ff6a6a")); b=o.modifiers.new("b","BEVEL"); b.width=.03; b.segments=3
            ball((0,-.12,1.16),(.40,.06,.34),M("#ff7f80")); face(1.23,.18,.085,k=.8,bl=0); limbs(1.05,.78,.4)
        elif n=="carrot":
            lathe([(0,.22),(.10,.26),(.30,.70),(.50,1.25),(.56,1.62),(.40,1.80),(0,1.82)],M("#f0700f","#ff9d3a")); [line([(x0,z),(x0+.18*s,z-.015)],.014,M("#d25a06"),[.4,1]) for x0,z,s in ((-.42,1.62,1),(.44,.98+.5,-1),(-.26,.8,1),(.22,.65,-1))]
            for i in range(9): t=i/9*math.tau; tube([(0,0,1.78),(math.cos(t)*.14,math.sin(t)*.1,2.1),(math.cos(t)*.38,math.sin(t)*.25,2.38)],.055,GRN,rads=[.8,1.2,.6])
            face(1.36,.19,.088,k=.9); limbs(1.15,.46,.62,.16)
        elif n=="potato": o=lathe([(0,.38),(.48,.44),(.72,.8),(.64,1.2),(.68,1.6),(.44,1.95),(0,2.02)],M("#b98345","#e0b273",r=.75,coat=0)); [dome(x,z,.035,.025,M("#8f6230"),.015) for x,z in ((-.42,1.72),(.36,1.78),(.45,.72),(-.4,.68),(.02,.62))]; face(1.3); limbs(1.05,.66,.4)
        elif n=="corn":
            lathe([(0,.36),(.36,.42),(.50,.9),(.48,1.5),(.30,2.02),(0,2.18)],M("#f0a814","#ffd83a")); K_=[M("#ffc52b","#ffe45c"),M("#ffd13d","#ffec70")]
            for j in range(13):
                z=.62+j*.115; q=.50 if z<1.5 else .50*math.sqrt(max(.05,1-((z-1.45)/.72)**2))
                for i in range(20):
                    t=i/20*math.tau+(j%2)*.157
                    if math.sin(t)<-.55 and 1.06<z<1.62: continue
                    ball((math.cos(t)*q,math.sin(t)*q,z),(.082,.06,.062),K_[(i+j)%2],seg=12)
            for s in (-1,1): leaf((s*.12,-.18,.36),(s*.75,-.35,1.5),1.25,.30,GRN); leaf((s*.2,.2,.36),(s*.7,.3,1.6),1.45,.32,GRN)
            face(1.38,.17,.085,k=.85); limbs(1.1,.60,.4,.18)
        elif n=="broccoli":
            lathe([(0,.36),(.30,.38),(.34,.8),(.42,1.25),(.3,1.4),(0,1.4)],M("#a7d468","#c9ea8c")); G=M("#2c8a34","#5cc04a",1.2,2.3,r=.8)
            for x,y,z,r in [(-.52,0,1.42,.36),(.52,0,1.42,.36),(0,.1,1.62,.5),(-.3,-.12,1.74,.36),(.3,-.12,1.74,.36),(0,0,2.02,.34),(-.5,.1,1.72,.3),(.5,.1,1.72,.3),(0,-.3,1.58,.26)]:
                ball((x,y,z),(r,)*3,G,seg=24)
                for i in range(26): zz=1-2*(i+.5)/26; t=i*2.4; q=math.sqrt(1-zz*zz); ball((x+math.cos(t)*q*r,y+math.sin(t)*q*r,z+zz*r),(r*.27,)*3,G,seg=10)
            face(1.02,.16,.08,k=.75); limbs(.85,.34,.4,.16)
        elif n=="cucumber": lathe([(0,.36),(.30,.40),(.44,.7),(.46,1.3),(.42,1.85),(.26,2.14),(0,2.18)],M("#2f8a34","#58b848")); [line([(x*f_,z) for z,f_ in ((.6,.8),(.95,1),(1.1,1))],.022,M("#a5dc7a"),[.2,1,.2]) for x in (-.26,0,.26)]; [line([(x,z) for z in (1.75,1.9,2.05)],.02,M("#a5dc7a"),[.2,1,.2]) for x in (-.15,.02,.17)]; tube([(0,0,2.12),(.04,0,2.28)],.06,GRN); face(1.5,.18,.088,k=.9); limbs(1.15,.44,.4,.18)
        elif n=="mushroom": lathe([(0,.34),(.38,.36),(.40,.7),(.34,1.15),(0,1.2)],M("#ffe9c9","#fff6e4")); lathe([(.3,1.12),(.80,1.08),(.90,1.22),(.74,1.62),(.40,1.92),(0,2.0)],M("#d61f22","#ff4b3a")); [dome(x,z,r,r*.8,WHT,.03) for x,z,r in ((0,1.68,.17),(-.48,1.42,.13),(.5,1.45,.14),(-.24,1.88,.07),(.28,1.9,.06),(.12,1.28,.08),(-.18,1.24,.06))]; face(.84,.16,.085,k=.8); limbs(.7,.40,.4,.18)
        elif n=="onion": lathe([(0,.42),(.45,.46),(.80,.85),(.76,1.2),(.42,1.55),(.14,1.82),(.08,2.12),(0,2.14)],M("#c98232","#f2c06a")); [line([(x*math.sqrt(max(0,1-((z-.95)/.62)**2)),z) for z in (1.5,1.42,1.3)],.012,M("#a5621c")) for x in (-.6,-.3,.3,.6)]; [line([(x*math.sqrt(max(0,1-((z-.95)/.55)**2)),z) for z in (.7,.6,.5)],.012,M("#a5621c")) for x in (-.6,-.25,.25,.6)]; tube([(0,0,2.05),(.1,0,2.34)],.05,GRN); tube([(0,0,2.05),(-.12,0,2.28)],.045,GRN); face(1.02); limbs(.95,.74,.42)
        elif n=="eggplant": lathe([(0,.36),(.42,.40),(.72,.78),(.66,1.15),(.44,1.55),(.34,1.86),(.16,2.0),(0,2.0)],M("#42157a","#7b38c4")); calyx(1.98,6,.42,.13,GRN,d=-.55); tube([(0,0,1.95),(.06,0,2.32)],.075,GRN); face(1.08); limbs(.98,.66,.4)
        elif n=="pepper": lathe([(0,.42),(.32,.36),(.60,.62),(.74,1.25),(.70,1.6),(.42,1.80),(.12,1.70),(0,1.66)],M("#d31818","#ff4a2e"),ribs=5,amp=.16); tube([(0,0,1.66),(.02,0,1.9),(.14,0,2.14)],.085,GRN,rads=[1.6,.9,1]); face(1.25); limbs(1.05,.68,.4)
        elif n=="pumpkin": lathe([(0,.5),(.5,.40),(.94,.8),(.96,1.15),(.64,1.56),(.2,1.54),(0,1.48)],M("#e8690c","#ff9a2e"),ribs=10,amp=.17); tube([(0,0,1.46),(.02,0,1.72),(.16,0,1.92)],.1,GRN,rads=[1.4,.85,1]); leaf((.06,0,1.62),(1,-.3,.3),.42,.18); face(1.06,.27,.1); limbs(.95,.90,.42,.28)
        else: return False
        return True
    def animal():
        c={"t rex":("#4f9a35","#9ad85a"),"dragon":("#d8303a","#ff7a5c"),"giraffe":("#ffc233","#ffe27a"),"zebra":("#ffffff","#ffffff"),"unicorn":("#fdf4ff","#ffffff")}.get(n) or dict(dog=("#d99a55","#f2c88c"),cat=("#f29a3a","#ffc274"),rabbit=("#f3eef0","#ffffff"),pig=("#ff9db0","#ffc4cf"),cow=("#ffffff","#ffffff"),sheep=("#ffe2c4","#ffeeda"),duck=("#ffc81f","#ffe75c"),fish=("#ff7a1f","#ffb14a"),frog=("#4fb53a","#93dd5a"),bee=("#ffc21f","#ffe25a"),monkey=("#8a5530","#b67a48"),elephant=("#8fa3c4","#bccbe4"),lion=("#f5ad3d","#ffd07a"),tiger=("#f58a1f","#ffb453"),bear=("#8f5a30","#bd8450"),panda=("#ffffff","#ffffff"),horse=("#a8683a","#cf9258"),chicken=("#ffffff","#ffffff"),mouse=("#a3a9b8","#cfd4df"),bird=("#2f8ff0","#7cc6ff"),penguin=("#2c3650","#4a5878"),owl=("#9a683a","#c79560"),fox=("#f0701f","#ff9d4a"),turtle=("#5cb84a","#a3e070"),koala=("#9aa3b2","#c6ccd8")).get(n)
        if not c: return False
        F=M(*c,r=.6); B=M({"t rex":"#f3f5c0","dragon":"#ffe0a0","giraffe":"#fff3d0","zebra":"#ffffff","unicorn":"#ffd9ec","dog":"#fff0d8","cat":"#fff0dc","pig":"#ffd5dc","cow":"#fff6ee","frog":"#e6f7b8","monkey":"#ffdcb4","elephant":"#d9e3f3","lion":"#ffe7bd","tiger":"#fff1dc","bear":"#f0d0a0","horse":"#f3d0a4","mouse":"#eef0f5","bird":"#e6f5ff","owl":"#f3dcb8","fox":"#fff4e6","turtle":"#f2f0b0","koala":"#eef1f6","duck":"#fff3b0","rabbit":"#ffffff"}.get(n,"#ffffff"),r=.6); PK=M("#ff9fb0",r=.6); OR=M("#ff8a1f",r=.35); K=M("#2a2430",r=.5); HZ=2.05 if n=="giraffe" else 1.48
        if n=="fish":
            lathe(ell(.80,1.45,.52),F,yk=.72); [tube([hit(x*math.sqrt(max(0,1-((z-1.24)/.72)**2)),z)[0]+Vector((0,-.005,0)) for z in (.75,1.0,1.24,1.5,1.72)],.06,WHT,rads=[.3,1,1.1,1,.3]) for x in (-.72,.72)]
            leaf((0,.1,1.8),(-.35,.6,1),.6,.32,OR); leaf((0,.1,1.8),(.3,.6,1),.6,.32,OR); [leaf((s*.72,-.1,1.05),(s,-.25,-.25),.5,.24,OR) for s in (-1,1)]; [leaf((-.45,.55,1.2),(-1,.4,q),.85,.34,OR) for q in (.8,-.5)]; face(1.32,.26,.12); return True
        def ear(s,x,z,rx,rz,inner=None,rot=0,y=.05): ball((s*x,y,z),(rx,.12,rz),F,(0,s*rot,0)); inner and ball((s*x,y-.075,z-.01),(rx*.62,.07,rz*.65),inner,(0,s*rot,0))
        def point(s,x,z,h=.42,w=.26,inner=PK,m=None):
            for q,mm,yy in ((1,m or F,.05),(.58,inner,-.07)): d=Vector((s*.35,0,1)).normalized(); p=Vector((s*x,yy,z)); tube([p,p+d*h*q*.55,p+d*h*q],w*q,mm,rads=[1,.62,.12])
        hr=(.78,.70,.68); head=ball((0,0,HZ),hr,F,seg=64)
        bird_=n in("duck","chicken","bird","penguin","owl")
        ball((0,.03,.56),(.46,.40,.46),F); ball((0,-.10,.54),(.34,.31,.36),B)
        FT=OR if bird_ else F
        for s in (-1,1):
            ball((s*.24,-.12,.12),(.17,.24,.12),FT,seg=24)
            if bird_ or n=="bee": ball((s*.50,.02,.62),(.12,.26,.30),F,(0,-s*.45,0),24)
            else: h=Vector((s*.70,-.24,.80 if s>0 else .52)); tube([(s*.34,-.02,.72),(s*.56,-.10,.62),tuple(h)],.115,F); ball(h,(.13,)*3,F,seg=24)
        def slab_(P,s): P=P[::s]; k=len(P); o=mesh("wg",[(x,y,z) for y in (.18,.27) for x,z in P],[tuple(range(k))[::-1],tuple(range(k,2*k))]+[(i,(i+1)%k,k+(i+1)%k,k+i) for i in range(k)],M("#ff9a3a","#ffcf5a",r=.4)); return o
        def muzzle(m=B,rx=.33,rz=.23,z=HZ-.24,y=-.56,nose=K,nr=.085): ball((0,y,z),(rx,.24,rz),m); ball((0,y-.22,z+rz*.55),(nr*1.25,.06,nr*.85),nose,seg=24)
        ez=HZ+.05; mo=1
        if n=="dog": [ball((s*.76,-.02,HZ+.02),(.17,.24,.42),M("#8a5226",r=.6),(0,-s*.22,0)) for s in (-1,1)]; dome(.27,HZ+.10,.22,.24,M("#8a5226",r=.6),.03); muzzle(); ball((0,-.76,HZ-.42),(.09,.05,.11),M("#ff6f86")); mo=0
        elif n=="cat": [point(s,.46,HZ+.48) for s in (-1,1)]; [line([(x,HZ+.62),(x*.9,HZ+.40)],.035,M("#c96a12"),[1,.3]) for x in (-.17,0,.17)]; muzzle(rx=.26,rz=.17,nose=PK,nr=.06); [tube([(s*.30,-.62,HZ-.22+q*.07),(s*.86,-.55,HZ-.20+q*.15)],.011,WHT) for s in (-1,1) for q in (-1,0,1)]; tube([(.3,.3,.4),(.8,.4,.5),(.86,.35,1.0)],.09,F)
        elif n=="rabbit": [ear(s,.28,HZ+.92,.17,.50,PK,.16) for s in (-1,1)]; muzzle(rx=.22,rz=.14,nose=PK,nr=.06); [ball((s*.045,-.80,HZ-.40),(.04,.02,.06),WHT,seg=12) for s in (-1,1)]
        elif n=="pig": [point(s,.46,HZ+.46,.34,.2) for s in (-1,1)]; ball((0,-.68,HZ-.16),(.25,.16,.19),M("#ff7f98")); [ball((s*.09,-.83,HZ-.15),(.04,.03,.06),M("#a83a55"),seg=16) for s in (-1,1)]
        elif n=="cow": [ball((s*.84,.0,HZ+.22),(.24,.10,.14),K if s<0 else WHT,(0,-s*.3,0)) for s in (-1,1)]; [tube([(s*.30,0,HZ+.60),(s*.44,0,HZ+.78),(s*.36,0,HZ+.96)],.09,M("#ecd9a8"),rads=[1.1,.8,.15]) for s in (-1,1)]; dome(-.32,HZ+.14,.26,.30,K,.03); dome(.45,HZ+.42,.16,.12,K,.03); ball((.3,-.25,.55),(.16,.14,.18),K); ball((0,-.58,HZ-.26),(.40,.24,.24),M("#ffb3bd")); [ball((s*.13,-.80,HZ-.20),(.045,.03,.06),M("#b0485c"),seg=16) for s in (-1,1)]
        elif n=="sheep":
            W_=M("#f4efe6","#ffffff",r=.9)
            for i in range(60):
                z=1-2*(i+.5)/60; t=i*2.4; q=math.sqrt(1-z*z); p=Vector((math.cos(t)*q*.80,math.sin(t)*q*.72+.10,HZ+.08+z*.72))
                if p.y<-.2 and abs(p.x)<.6 and p.z<HZ+.42: continue
                ball(p,(.21,)*3,W_,seg=16)
            for i in range(40): z=1-2*(i+.5)/40; t=i*2.4; q=math.sqrt(1-z*z); ball((math.cos(t)*q*.44,math.sin(t)*q*.38+.03,.58+z*.38),(.16,)*3,W_,seg=14)
            [ball((s*.88,-.12,HZ+.05),(.22,.09,.12),F,(0,s*.35,0)) for s in (-1,1)]; ball((0,-.68,HZ-.13),(.07,.05,.05),PK)
        elif n in("duck","chicken","bird","penguin","owl"):
            if n=="duck": ball((0,-.76,HZ-.16),(.30,.26,.085),OR); ball((0,-.72,HZ-.24),(.24,.2,.06),M("#e86f0c")); [tube([(0,0,HZ+.62),(q*.1,0,HZ+.80),(q*.22,0,HZ+.88)],.05,F,rads=[1,.8,.2]) for q in (-1,.4,1.3)]; mo=0
            else:
                w={"chicken":.13,"bird":.12,"penguin":.13,"owl":.10}[n]; bz=HZ-.14
                if n=="penguin": [dome(s*.24,HZ-.02,.32,.40,WHT,.03) for s in (-1,1)]; dome(0,HZ-.28,.38,.26,WHT,.035)
                if n=="bird": dome(0,HZ-.30,.42,.26,B,.03); [tube([(0,0,HZ+.62),(q*.1,.02,HZ+.84),(q*.2,.05,HZ+.98)],.06,F,rads=[1,.8,.2]) for q in (-.6,.3,1.1)]
                if n=="owl": [dome(s*.27,HZ+.02,.31,.33,B,.04) for s in (-1,1)]; [point(s,.48,HZ+.46,.40,.2,F) for s in (-1,1)]; [ball((x,-.38,z),(.07,.03,.05),M("#9a683a"),seg=12) for x,z in ((-.14,.66),(.14,.66),(0,.55),(-.14,.44),(.14,.44))]
                if n=="chicken": [ball((0,-.12+q*.2,HZ+.70+(.06 if q==1 else 0)),(.09,.15,.17),M("#ee2f35")) for q in (0,1,2)]; [ball((s*.055,-.74,HZ-.38),(.06,.05,.10),M("#ee2f35"),seg=16) for s in (-1,1)]
                tube([(0,-.62,bz),(0,-.80,bz-.02),(0,-.96,bz-.07)],w,OR,rads=[1.15,.75,.1]); mo=0
        elif n=="frog": [ball((s*.38,-.12,HZ+.58),(.25,.24,.25),F) for s in (-1,1)]; dome(0,HZ-.34,.46,.24,B,.03)
        elif n=="bee":
            [ball((0,.03,z),(.475*math.sqrt(1-((z-.56)/.47)**2)+.012,.415*math.sqrt(1-((z-.56)/.47)**2)+.03,.055),K) for z in (.36,.58,.79)]; [tube([(s*.2,0,HZ+.60),(s*.28,-.05,HZ+.85),(s*.42,-.1,HZ+.95)],.03,K) for s in (-1,1)]; [ball((s*.42,-.1,HZ+.97),(.08,)*3,K,seg=16) for s in (-1,1)]; [ball((s*.72,.30,.95),(.42,.05,.27),mat("wg","#d8f2ff",rough=.1,coat=1),(0,-s*.5,0)) for s in (-1,1)]
        elif n=="monkey": [ear(s,.84,HZ,.23,.25,M("#ffdcb4",r=.6)) for s in (-1,1)]; [dome(s*.22,HZ+.06,.28,.30,B,.03) for s in (-1,1)]; ball((0,-.52,HZ-.26),(.44,.24,.27),B); [ball((s*.05,-.755,HZ-.16),(.022,.02,.03),K,seg=10) for s in (-1,1)]; tube([(-.3,.3,.3),(-.85,.4,.35),(-.95,.35,.85),(-.72,.35,.95)],.065,F)
        elif n=="elephant": [ear(s,.98,HZ+.05,.46,.50,M("#ffc4d0",r=.6),0,.12) for s in (-1,1)]; tube([(0,-.60,HZ-.10),(0,-.86,HZ-.32),(.02,-.98,HZ-.62),(.16,-1.05,HZ-.72),(.26,-1.06,HZ-.58)],.165,F,rads=[1.2,1,.8,.7,.68]); mo=0
        elif n=="lion":
            MN=M("#a8521a","#d4762a",r=.8); [ball((math.cos(t)*.80,.08,HZ+math.sin(t)*.76),(.27,.24,.27),MN,seg=20) for t in [i/16*math.tau for i in range(16)]]; ball((0,.2,HZ),(.86,.5,.82),MN); [ear(s,.52,HZ+.55,.17,.17,PK,0,-.12) for s in (-1,1)]; muzzle(rx=.3,rz=.2)
        elif n in("tiger","bear","panda","koala","mouse"):
            if n=="mouse": [ear(s,.68,HZ+.50,.38,.38,PK) for s in (-1,1)]; ball((0,-.72,HZ-.18),(.075,.07,.06),M("#ff7f98")); [tube([(s*.2,-.68,HZ-.24+q*.06),(s*.72,-.62,HZ-.22+q*.14)],.010,K) for s in (-1,1) for q in (-1,1)]; tube([(.3,.35,.25),(.85,.4,.25),(.98,.35,.7)],.045,PK)
            elif n=="koala": [ball((s*.80+math.cos(t)*.16,.08,HZ+.36+math.sin(t)*.16),(.22,.14,.22),F,seg=20) for s in (-1,1) for t in (0,1.26,2.5,3.8,5)]; [ball((s*.80,-.04,HZ+.36),(.22,.10,.22),PK) for s in (-1,1)]; ball((0,-.70,HZ-.10),(.13,.10,.20),K)
            else:
                e={"tiger":F,"bear":F,"panda":K}[n]; [ball((s*.54,.03,HZ+.54),(.23,.14,.23),e) for s in (-1,1)]; n!="panda" and [ball((s*.54,-.07,HZ+.53),(.14,.08,.14),B) for s in (-1,1)]
                if n=="panda": [dome(s*.27,HZ+.02,.19,.23,K,.03) for s in (-1,1)]; [ball((s*.44,.0,.72),(.2,.28,.2),K) for s in (-1,1)]; [ball((s*.24,-.12,.12),(.18,.25,.125),K,seg=24) for s in (-1,1)]; [ball((s*.70,-.24,.80 if s>0 else .52),(.14,)*3,K,seg=24) for s in (-1,1)]
                muzzle(rx=.27,rz=.18)
                if n=="tiger": [line(p,.04,K,[.3,1,.3]) for p in ([(-.12,HZ+.60),(0,HZ+.50),(.12,HZ+.60)],[(-.10,HZ+.42),(0,HZ+.33),(.10,HZ+.42)])]; [line([(s*.74,HZ+q),(s*.62,HZ+q-.02),(s*.50,HZ+q-.01)],.035,K,[.8,1,.2]) for s in (-1,1) for q in (.12,-.04,-.22)]
        elif n=="horse": [point(s,.36,HZ+.52,.38,.17,B) for s in (-1,1)]; ball((0,-.62,HZ-.28),(.36,.32,.30),B); [ball((s*.13,-.92,HZ-.22),(.035,.03,.055),K,seg=12) for s in (-1,1)]; MN=M("#4a2a18",r=.6); [ball((x,y,z),(r,r*.8,r*1.2),MN,seg=20) for x,y,z,r in ((0,-.32,HZ+.66,.17),(.05,-.52,HZ+.48,.13),(0,0,HZ+.74,.18),(0,.35,HZ+.62,.2),(0,.6,HZ+.3,.22))]
        elif n in("zebra","unicorn","giraffe"):
            [point(s,.40,HZ+.50,.36,.17,PK) for s in (-1,1)] if n!="giraffe" else [ear(s,.80,HZ+.22,.24,.13,PK,-.35) for s in (-1,1)]
            ball((0,-.62,HZ-.28),(.36,.32,.30),K if n=="zebra" else B); [ball((s*.13,-.92,HZ-.22),(.035,.03,.055),M("#a86a7a") if n!="zebra" else M("#8a8494"),seg=12) for s in (-1,1)]
            if n=="zebra": [ball((x,y,z),(.12,.13,.22),K,seg=20) for x,y,z in ((0,-.36,HZ+.66),(0,-.10,HZ+.76),(0,.18,HZ+.74),(0,.42,HZ+.58),(0,.58,HZ+.34))]; [line([(s*.70,HZ+q),(s*.66,HZ+q-.01),(s*.58,HZ+q-.03),(s*.46,HZ+q+.02)],.05,K,[.9,1,1,.15],0) for s in (-1,1) for q in (.20,.02,-.16)]; [line([(s*.14,HZ+.62),(s*.10,HZ+.44),(s*.05,HZ+.32)],.045,K,[1,.9,.15]) for s in (-1,1)]; [tube([(x*math.sqrt(1-((z-.56)/.47)**2)*.47,-.04-.38*math.sqrt(max(0,1-x*x))*math.sqrt(1-((z-.56)/.47)**2),z) for x in (s*1.0,s*.9,s*.72)],.045,K,rads=[1,1,.2]) for s in (-1,1) for z in (.40,.58,.76)]
            elif n=="unicorn":
                tube([(0,-.40,HZ+.52),(0,-.55,HZ+.85),(0,-.68,HZ+1.16)],.15,M("#ffc62e","#ffe680",r=.2),rads=[1.1,.7,.08]); [ball((x,y,z),(q,q*.8,q*1.2),M(c_,r=.5),seg=24) for x,y,z,q,c_ in ((.20,-.42,HZ+.56,.17,"#ff7fb5"),(-.18,-.40,HZ+.58,.16,"#8fd0ff"),(.48,-.28,HZ+.52,.17,"#c79aff"),(.72,-.05,HZ+.30,.20,"#ff9ed0"),(.82,.05,HZ+.0,.20,"#8fd0ff"),(.80,.10,HZ-.32,.19,"#ffd76a"),(.70,.14,HZ-.60,.16,"#c79aff"),(0,.0,HZ+.72,.2,"#c79aff"),(0,.4,HZ+.62,.22,"#ff9ed0"))]
                [ball((.55+q*.15,.38,.42+q*.20),(.15,.14,.18),M(c_,r=.5),seg=20) for q,c_ in enumerate(("#ff9ed0","#c79aff","#8fd0ff"))]
            else:
                BR=M("#b5662a",r=.6); tube([(0,.05,.80),(0,.05,1.1),(0,.05,1.55)],.27,F,rads=[1.2,1,1]); [(tube([(s*.22,0,HZ+.58),(s*.25,0,HZ+.90)],.065,F),ball((s*.25,0,HZ+.95),(.115,)*3,BR,seg=20)) for s in (-1,1)]; [dome(x,z,a,b,BR,.02) for x,z,a,b in ((-.46,HZ+.36,.13,.11),(.48,HZ+.32,.12,.13),(.02,HZ+.46,.12,.09),(-.12,1.20,.09,.08),(.13,1.05,.08,.09),(-.36,.70,.08,.10),(.38,.42,.07,.09))]
        elif n in("dragon","t rex"):
            YL=M("#ffc62e","#ffe680",r=.3); ball((0,-.55,HZ-.24),(.48,.34,.30),F); ball((0,-.58,HZ-.36),(.42,.30,.20),B); [ball((s*.17,-.84,HZ-.08),(.045,.03,.05),K,seg=12) for s in (-1,1)]; [ball((0,y,z),(.09,.17,.17),YL if n=="dragon" else M("#ff8a1f"),seg=20) for y,z in ((-.28,HZ+.66),(.02,HZ+.74),(.32,HZ+.66),(.55,HZ+.42))]; tube([(.2,.3,.35),(.70,.4,.22),(1.05,.35,.38),(1.20,.3,.72)],.22,F,rads=[1.3,.95,.6,.2])
            if n=="dragon": [tube([(s*.42,0,HZ+.52),(s*.60,.02,HZ+.80),(s*.58,.02,HZ+1.02)],.11,YL,rads=[1.1,.75,.12]) for s in (-1,1)]; [slab_([(s*.42,.95),(s*1.18,1.42),(s*1.16,1.05),(s*.98,1.02),(s*.92,.78),(s*.72,.80),(s*.45,.62)],s) for s in (-1,1)]; [ball((1.24,.3,.82),(.13,.09,.17),YL,seg=20)]
            else: [tube([(s*.27,-.80,HZ-.33),(s*.27,-.83,HZ-.45)],.055,WHT,rads=[1,.1]) for s in (-1,1)]; [dome(x,z,.09,.08,M("#2f6f22",r=.6),.02) for x,z in ((-.50,HZ+.38),(.52,HZ+.36),(-.62,HZ+.18))]
        elif n=="fox": [point(s,.46,HZ+.46,.52,.26,K if False else B) for s in (-1,1)]; [dome(s*.36,HZ-.26,.30,.22,WHT,.03) for s in (-1,1)]; tube([(0,-.55,HZ-.18),(0,-.78,HZ-.20),(0,-.92,HZ-.20)],.2,B,rads=[1.2,.7,.3]); ball((0,-.95,HZ-.18),(.085,.07,.065),K,seg=20); tube([(.25,.35,.35),(.75,.45,.45),(.98,.4,.95)],.2,F,rads=[.6,1.3,.9]); ball((1.0,.4,1.05),(.17,.17,.2),WHT); mo=0
        elif n=="turtle": SH_=M("#8a5a28","#b98142",.3,1.1); ball((0,.26,.66),(.66,.44,.62),SH_); [ball((s*.4,.5,.66),(.2,.2,.2),M("#6d4319")) for s in (-1,1)]; tube([(math.cos(t)*.60,.05,.64+math.sin(t)*.54) for t in [i/20*math.tau for i in range(20)]],.075,M("#e0c47a"),True)
        if n=="frog": 
            for s in (-1,1): ball((s*.38,-.33,HZ+.60),(.13,.05,.15),BLK,seg=24); ball((s*.38+.05,-.385,HZ+.66),(.045,.02,.045),SHN,seg=12)
            line([(q*.3,HZ-.10-(1-q*q)*.14) for q in (-1,-.5,0,.5,1)],.025,LIP); [dome(s*.5,HZ-.05,.09,.06,BLU,.02) for s in (-1,1)]
        else:
            lowm=n in("dog","cat","rabbit","cow","monkey","lion","tiger","bear","panda","horse","zebra","unicorn","giraffe","dragon","t rex")
            if lowm: line([(q*.10,HZ-(.37 if n in("cow","horse","monkey","zebra","unicorn","giraffe","dragon","t rex") else .30)-(1-q*q)*.05) for q in (-1,-.5,0,.5,1)],.017,LIP) if mo else None; mo=0
            face(ez,.28,.10,mouth=mo)
        return True
    def things():       # 英文大擂台其餘嘅字：顏色、身體、家人、食物、交通、大自然、數字、衣服、屋企、昆蟲、玩具
        G=lambda c,c2=None,z0=.4,z1=2,r=.28,coat=.6: mat("t",c,rough=r,coat=coat,col2=c2,z0=z0,z1=z1)
        def bv(o,w,sg=4): 
            [setattr(p,"use_smooth",False) for p in o.data.polygons]; b=o.modifiers.new("b","BEVEL"); b.width=w; b.segments=sg; b.limit_method="ANGLE"; return o
        def box(c,s,m,w=.06,rot=(0,0,0)):
            x,y,z=[q/2 for q in s]; o=bv(mesh("b",[(a*x,b*y,d*z) for d in(-1,1) for a,b in((-1,-1),(1,-1),(1,1),(-1,1))],[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],m),w); o.location=c; o.rotation_euler=rot; bpy.context.view_layer.update(); return o
        def cyl(c,r,l,m,ax="z",r2=None,w=.04):
            bpy.ops.mesh.primitive_cone_add(vertices=64,radius1=r,radius2=r if r2 is None else r2,depth=l,location=c,rotation={"z":(0,0,0),"x":(0,rad(90),0),"y":(rad(90),0,0)}[ax]); o=fin(bpy.context.object,m); b=o.modifiers.new("b","BEVEL"); b.width=w; b.segments=3; b.limit_method="ANGLE"; bpy.context.view_layer.update(); return o
        def slab(pts,y0,y1,m,w=.08):            # 平面圖形加厚；pts 由前面睇逆時針
            k=len(pts); return bv(mesh("sl",[(x,y,z) for y in (y0,y1) for x,z in pts],[tuple(range(k)),tuple(range(k,2*k))[::-1]]+[(i,k+i,k+(i+1)%k,(i+1)%k) for i in range(k)],m),w)
        def wheels(xs,r=.27,y=-.42):
            for x in xs:
                for s in (1,-1): cyl((x,s*abs(y),r),r,.2,DK,"y"); 
                cyl((x,y-.09,r),r*.55,.06,mat("hub","#e9eef6",rough=.25),"y",w=.02)
        SK=mat("sk","#ffd9b4",rough=.45,sss=.18,coat=.08); GLASS=mat("gls","#bfe8ff",rough=.08,coat=1); YE=G("#ffb81f","#ffe04a"); RED=G("#d81e2c","#ff4b4b"); BL=G("#1f63d6","#55a5ff"); WH=mat("wh","#ffffff",rough=.35,coat=.4)
        COLS=dict(red=("#cf1424","#ff3b3b"),blue=("#1450d8","#3f8dff"),green=("#1f9a35","#4fce4f"),yellow=("#f7b500","#ffe233"),pink=("#ff5fa2","#ff9cc6"))
        COLS.update({"orange ball":("#f56a00","#ff9d2e"),"purple":("#6a1fc0","#a55cf0"),"brown":("#6b3a18","#a5683a"),"black":("#0d0d12","#34343f"),"white":("#eceff6","#ffffff")})   # K3 字卡
        if n in COLS:                            # 顏料團
            m=G(*COLS[n],r=.12,coat=1); ball((0,0,1),(.95,.90,.90),m,seg=96); ball((-.46,-.62,1.46),(.16,.05,.09),SHN,(0,-.6,0),24)
            if n=="black": [dome(s_*.30,1.05,.21,.25,WHT,.04) for s_ in (-1,1)]; bpy.context.view_layer.update(); tube([hit(q*.17,.80-(1-q*q)*.10)[0]+Vector((0,-.014,0)) for q in (-1,-.5,0,.5,1)],.026,WHT); face(1.04,.30,.125,mouth=0,k=1.15)
            else: face(1.04,.30,.125,k=1.15)
        elif n=="ear":
            IN=mat("in","#f4a98c",rough=.5,sss=.2,coat=.05); ball((0,.10,1.12),(.62,.22,.86),SK,seg=64); ball((-.12,.08,.42),(.30,.20,.30),SK); ball((-.02,-.07,1.12),(.44,.12,.62),IN)
            tube([(.46,-.10,1.10),(.50,-.10,1.30),(.42,-.08,1.68),(.06,-.08,1.88),(-.34,-.08,1.72),(-.52,-.08,1.32)],.135,SK,rads=[1,1,1,1,.9,.3]); tube([(.50,-.10,1.30),(.46,-.10,.92),(.22,-.10,.58),(-.12,-.08,.40)],.135,SK,rads=[1,.9,.7,.2])
            tube([(.20,-.18,1.52),(.24,-.20,1.18),(.06,-.18,.86),(-.16,-.14,.72)],.085,SK,rads=[.2,1,1,.2]); ball((-.40,-.10,1.04),(.14,.12,.17),SK); ball((-.08,-.17,1.16),(.12,.04,.15),mat("in2","#d9755c",rough=.6))
        elif n=="foot":
            lathe([(0,.06),(.28,.12),(.43,.42),(.40,.80),(.42,1.08),(.55,1.42),(.50,1.72),(.28,1.86),(0,1.88)],SK,yk=.48)
            [ball((x,-.02,z),(r,r*.9,r*1.12),SK,seg=32) for x,z,r in ((-.44,1.96,.21),(-.12,2.04,.155),(.15,2.00,.14),(.38,1.90,.125),(.56,1.75,.11))]
            [ball((x,-.02-r*.9,z),(r*.55,.03,r*.6),BLU,seg=24) for x,z,r in ((-.44,1.98,.21),(-.12,2.05,.155),(.15,2.01,.14),(.38,1.91,.125),(.56,1.76,.11))]; ball((-.03,-.235,1.46),(.38,.07,.20),BLU); ball((.02,-.21,.48),(.25,.05,.25),BLU)
        elif n=="noodles":
            lathe([(0,.36),(.42,.36),(.48,.46),(.86,.86),(1.04,1.32),(1.0,1.36),(.94,1.30),(0,1.22)],G("#2f7be8","#6db0ff")); NO=G("#ffd257","#ffe89a",r=.4); random.seed(4)
            for _ in range(90):
                a=random.uniform(0,6.28); q=random.uniform(.1,.72); c_=(math.cos(a)*q,math.sin(a)*q*.8); w=random.uniform(.18,.34); t=random.uniform(0,3.14); h=1.46+.42*(1-q)
                tube([(c_[0]+math.cos(t+j*1.5)*w*(.9 if j%2 else .6),c_[1]+math.sin(t+j*1.5)*w*.7,h+random.uniform(-.05,.07)) for j in range(4)],.042,NO)
            ball((.56,-.46,1.52),(.25,.18,.19),WH); ball((.56,-.58,1.56),(.14,.10,.12),YE); [leaf((-.62,-.42,1.44),(d_,-.5,.5),.42,.13) for d_ in (-1,-.3,.4)]
            RD=G("#c22b2b"); [tube([(.35+d_,.1,1.5),(1.05+d_*1.6,.1,2.5)],.035,RD) for d_ in (0,.16)]; bpy.context.view_layer.update(); face(.92,.26,.10)
        elif n=="meat":
            MT=G("#a4461f","#d9793a",r=.3); BN=G("#fff3df","#ffffff"); tube([(-1.25,0,1.15),(1.25,0,1.15)],.13,BN); [ball((s_*1.30,0,1.15+q_*.13),(.17,.16,.17),BN,seg=32) for s_ in(-1,1) for q_ in(-1,1)]
            ball((0,0,1.15),(.90,.66,.68),MT,seg=96); [line([(x_,1.66-abs(x_)*.25),(x_+.10,1.50-abs(x_)*.2)],.03,G("#7a2f12"),[.5,1]) for x_ in (-.45,-.15,.15,.45)]; bpy.context.view_layer.update(); face(1.18,.28,.11)
        elif n=="bok choy":
            ST=G("#f2f8e4","#ffffff"); GL=G("#2f9e3a","#63cf55",1.2,2.4)
            for x_,y_,r_ in ((-.42,.10,.30),(.42,.10,.30),(0,.16,.32),(-.22,-.12,.30),(.22,-.12,.30)): tube([(x_*.55,y_,.42),(x_*.95,y_-.04,.80),(x_*1.25,y_,1.42)],r_,ST,rads=[.85,1.1,.45])
            for x_,y_,z_,a_ in ((-.86,.12,1.78,-.45),(.86,.12,1.78,.45),(0,.22,2.10,0),(-.42,-.04,1.86,-.2),(.42,-.04,1.86,.2)): ball((x_,y_,z_),(.44,.13,.58),GL,(0,a_,0),48); tube([(x_*.72,y_-.12,z_-.50),(x_,y_-.14,z_+.25)],.035,ST,rads=[1.3,.4])
            bpy.context.view_layer.update(); face(.86,.20,.09,k=.85)
        elif n=="blocks":
            for x_,z_,c_ in ((-.86,.36,"red"),(0,.36,"yellow"),(.86,.36,"blue"),(-.43,1.10,"green"),(.43,1.10,"pink"),(0,1.84,"purple")): box((x_,0,z_),(.76,.70,.72),G(*COLS[c_]),.09); box((x_,-.36,z_),(.50,.04,.46),WH,.03); ball((x_,-.40,z_),(.15,.04,.15),G(*COLS[c_]),seg=24)
        elif n=="top hat": B_=G("#101018","#3a3a48",r=.35); cyl((0,0,.12),1.0,.12,B_,w=.05); cyl((0,0,.80),.60,1.3,B_,r2=.70,w=.06); cyl((0,0,.36),.64,.26,G("#6c6c7a"),w=.03)
        elif n=="school":
            C_=G("#ffe9bd","#fff6df"); RF=G("#d8432f","#ff7452"); DR=G("#2f7be8","#5aa5ff")
            box((0,.35,.75),(3.5,1.1,1.5),C_,.05); box((0,.35,1.58),(3.7,1.3,.18),RF,.06); box((0,.10,1.15),(1.15,1.3,2.3),C_,.05); slab([(-.78,2.26),(.78,2.26),(0,2.98)],-.66,.86,RF,.06)
            cyl((0,-.56,1.80),.33,.08,RED,"y"); cyl((0,-.60,1.80),.27,.08,WH,"y"); tube([(0,-.66,1.80),(0,-.66,1.99)],.025,BLK); tube([(0,-.66,1.80),(.13,-.66,1.80)],.025,BLK)
            box((0,-.56,.48),(.72,.10,.96),WH,.03); [box((s_*.165,-.62,.46),(.30,.08,.88),DR,.03) for s_ in (-1,1)]; [ball((s_*.05,-.68,.46),(.035,)*3,YE,seg=16) for s_ in (-1,1)]; box((0,-.62,1.16),(.86,.08,.22),RED,.03)
            for s_ in (-1,1):
                for q_ in (.88,1.40): box((s_*q_,-.22,.92),(.40,.08,.56),WH,.03); box((s_*q_,-.26,.92),(.30,.08,.46),GLASS,.02); tube([(s_*q_,-.32,.70),(s_*q_,-.32,1.14)],.018,WH); tube([(s_*q_-.14,-.32,.92),(s_*q_+.14,-.32,.92)],.018,WH)
                [ball((s_*(.80+k_*.28),-.38,.12),(.20,.18,.18),GRN,seg=24) for k_ in range(4)]
            tube([(0,.1,2.9),(0,.1,3.62)],.03,WH); slab([(.03,3.22),(.62,3.34),(.03,3.58)],.07,.13,YE,.02); box((0,-.80,.04),(1.0,.5,.08),G("#b9c2d4"),.03)
        elif n=="playground":
            F_=G("#2f7be8","#5aa5ff"); SL=G("#ffb400","#ffe04a")
            for x_ in (-1.75,-1.15):
                for y_ in (-.30,.30): tube([(x_,y_,.0),(x_,y_,1.62)],.055,F_)
            box((-1.45,0,1.62),(.78,.78,.10),RED,.04); [tube([(-1.75,-.30,z_),(-1.75,.30,z_)],.04,WH) for z_ in (.3,.6,.9,1.2)]; [tube([(x_,-.33,1.62),(x_,-.33,2.15),(x_+.55,-.33,2.15) if x_<-1.5 else (x_,-.33,2.15)],.045,F_) for x_ in (-1.75,)]; tube([(-1.15,-.33,1.62),(-1.15,-.33,2.15)],.045,F_)
            slab([(-1.95,2.12),(-.95,2.12),(-1.45,2.62)],-.45,.45,RED,.05)
            q=[(-1.10,1.64),(-.75,1.42),(-.30,.88),(.05,.46),(.35,.28),(.62,.26)]
            for y_ in (-.28,.28): tube([(x_,y_,z_+.09) for x_,z_ in q],.07,RED)
            m_=mesh("sl",[(x_,y_,z_) for x_,z_ in q for y_ in (-.28,.28)],[(2*i,2*i+1,2*i+3,2*i+2) for i in range(len(q)-1)],SL,2); t_=m_.modifiers.new("t","SOLIDIFY"); t_.thickness=.07
            for x_ in (1.0,2.3): tube([(x_-.0,-.42,0),(x_,0,2.0)],.06,F_); tube([(x_,.42,0),(x_,0,2.0)],.06,F_)
            tube([(.92,0,2.0),(2.38,0,2.0)],.07,F_); [tube([(x_,0,1.98),(x_,-.05,.58)],.022,G("#6c7688")) for x_ in (1.40,1.90)]; box((1.65,-.05,.55),(.64,.30,.08),RED,.03)
            slab([(math.cos(t_*math.tau/40)*2.65+.15,math.sin(t_*math.tau/40)*.06-.06) for t_ in range(40)],-1.0,1.0,GRN,.02)
        elif n=="shop":
            box((0,.4,1.05),(2.8,1.2,2.1),G("#ffe2b0","#fff3d8"),.05); box((0,.35,2.20),(3.0,1.35,.22),RED,.06); box((0,-.28,2.55),(1.9,.16,.60),WH,.06)
            slab([(-.30,2.40),(.30,2.40),(.38,2.66),(-.38,2.66)],-.42,-.34,RED,.03); tube([(-.28,-.38,2.64),(0,-.38,2.86),(.28,-.38,2.64)],.03,YE)
            for i_ in range(8): o_=box((-1.225+i_*.35,-.52,1.78),(.35,.72,.10),RED if i_%2==0 else WH,.02,(rad(28),0,0)); cyl((-1.225+i_*.35,-.84,1.60),.175,.07,RED if i_%2==0 else WH,"y",w=.02)
            box((.72,-.24,.72),(.80,.10,1.40),G("#2f9e58","#56cc7c"),.04); box((.72,-.29,.90),(.58,.08,.86),GLASS,.03); ball((.44,-.36,.62),(.06,)*3,YE,seg=16)
            box((-.55,-.24,.92),(1.36,.10,.86),WH,.04); box((-.55,-.29,.92),(1.22,.08,.72),GLASS,.03); box((-.55,-.50,.36),(1.5,.50,.12),G("#9a5a2c","#c07a40"),.03); box((-.55,-.48,.16),(1.4,.40,.30),G("#b06c36","#d68f52"),.03)
            for i_,c_ in enumerate((RED,YE,GRN,mat("or","#ff8a1f",rough=.3),mat("pu","#8a3fd6",rough=.3),RED)): ball((-1.13+i_*.23,-.56,.52),(.13,.13,.13),c_,seg=24); ball((-1.02+i_*.21,-.42,.62),(.12,.12,.12),c_,seg=24)
        elif n=="eyes":
            for s in (-1,1):
                ball((s*.55,0,1),(.50,.42,.62),WH); ball((s*.50,-.36,.96),(.27,.12,.34),mat("ir","#7a4a2a",rough=.2,coat=1)); ball((s*.49,-.44,.95),(.16,.08,.21),BLK); ball((s*.49+.08,-.52,1.08),(.065,.02,.075),SHN); tube([(s*.10,-.12,1.68),(s*.52,-.24,1.86),(s*.98,-.10,1.66)],.075,DK,rads=[.6,1.2,.5])
                [tube([(s*(.55+q*.36),-.30,1.42+(.12 if q==0 else 0)),(s*(.60+q*.56),-.44,1.60+(.10 if q==0 else 0))],.028,DK,rads=[1.2,.4]) for q in (.0,.6,1.0)]
        elif n=="nose": lathe([(0,.35),(.40,.40),(.55,.70),(.40,1.15),(.26,1.6),(.18,1.95),(0,2.05)],SK); [ball((s*.46,-.02,.66),(.30,.34,.27),SK) for s in (-1,1)]; ball((0,-.30,.70),(.36,.36,.32),SK); [ball((s*.27,-.36,.47),(.12,.12,.07),mat("ns","#a5583f",rough=.6),seg=24) for s in (-1,1)]
        elif n=="mouth":
            Lp=G("#e0304a","#ff5f74",r=.2); ball((0,.12,1),(.98,.16,.58),mat("in","#7a1428",rough=.5)); ball((0,-.02,1.24),(.74,.14,.17),WH); ball((0,-.03,.72),(.48,.17,.22),mat("tg","#ff8a9c",rough=.3))
            tube([(-1.08,0,1.08),(-.62,-.10,1.46),(-.20,-.16,1.56),(0,-.16,1.48),(.20,-.16,1.56),(.62,-.10,1.46),(1.08,0,1.08)],.15,Lp,rads=[.4,.95,1.15,1.0,1.15,.95,.4]); tube([(-1.08,0,1.08),(-.70,-.12,.60),(0,-.18,.38),(.70,-.12,.60),(1.08,0,1.08)],.17,Lp,rads=[.35,1,1.25,1,.35])
        elif n=="hands":
            for s in (-1,1):
                cx=s*.72; ball((cx,0,.88),(.43,.19,.46),SK); [tube([(cx+s*x,0,1.12),(cx+s*x*1.35,-.02,1.12+l)],.115,SK,rads=[1.05,.95]) for x,l in ((-.31,.62),(-.10,.78),(.12,.74),(.32,.54))]
                [ball((cx+s*x*1.35,-.02,1.12+l),(.112,)*3,SK,seg=24) for x,l in ((-.31,.62),(-.10,.78),(.12,.74),(.32,.54))]; tube([(cx-s*.26,-.02,.76),(cx-s*.60,-.06,1.12)],.13,SK); ball((cx-s*.60,-.06,1.12),(.128,)*3,SK,seg=24); cyl((cx,0,.36),.32,.30,BL if s<0 else G("#ff7a2e"),w=.08); ball((cx,-.17,.86),(.20,.05,.20),BLU,seg=24)
        elif n in ("mother","father","brother","sister","queen"):
            H={"queen":"#6b3218","mother":"#5a2f1c","father":"#2a1a14","brother":"#2f1d15","sister":"#4a2818"}[n]; HR=mat("hr",H,rough=.35,coat=.4); T={"queen":G("#d81f4a","#ff5f86"),"mother":G("#8f4fd6","#b985f0"),"father":G("#2a5fb0","#4f8fe0"),"brother":G("#2f9a3e","#66cc52"),"sister":G("#ff6fa3","#ffa3c6")}[n]; k=1 if n in("mother","father","queen") else .86; Z=1.62*k if k<1 else 1.62; q=k
            Z=1.52*q; lathe([(0,.02),(.50*q,.02),(.56*q,.12*q),(.50*q,.50*q),(.40*q,.80*q),(.18*q,.98*q),(0,1.0*q)],T,yk=.75)
            for s in (-1,1): hp=Vector((s*.86*q,-.26*q,(1.02 if s>0 else .30)*q)); a0=Vector((s*.36*q,-.02,.74*q)); tube([a0,(a0+hp)/2+Vector((s*.08,0,-.06)),hp],.13*q,T,rads=[1.1,1,.9]); ball(hp,(.135*q,)*3,SK,seg=24)
            ball((0,0,Z),(.70*q,.64*q,.68*q),SK,seg=64); [ball((s*.70*q,.02,Z-.05),(.12*q,.09*q,.15*q),SK,seg=24) for s in (-1,1)]
            bpy.context.view_layer.update(); face(Z-.03,.24*q,.09*q,k=.9*q)
            if n in("mother","queen"): ball((0,.20,Z+.10),(.84,.62,.80),HR); [ball((s*.62,.12,Z-.55),(.27,.30,.62),HR) for s in (-1,1)]
            else: ball((0,.17,Z+.12*q),(.76*q,.60*q,.70*q),HR)
            if n in("mother","sister","queen"): [ball((s*.34*q,-.36*q,Z+.47*q),(.42*q,.26*q,.19*q),HR,(0,s*.55,0)) for s in (-1,1)]
            elif n=="father": [ball((x*q,-.34*q,Z+.52*q),(.20*q,.24*q,.16*q),HR,(0,x,0)) for x in (-.45,-.18,.12,.42)]
            if n=="father": tube([(-.22,-.62,Z-.17),(-.10,-.67,Z-.13),(0,-.68,Z-.16),(.10,-.67,Z-.13),(.22,-.62,Z-.17)],.05,HR,rads=[.3,1.1,.8,1.1,.3]); [tube([(s*.24+math.cos(i/14*math.tau)*.19,-.70,Z-.02+math.sin(i/14*math.tau)*.18) for i in range(14)],.022,DK,True) for s in (-1,1)]; tube([(-.05,-.71,Z),(.05,-.71,Z)],.02,DK); slab([(-.09,.80),(0,.28),(.09,.80)],-.50,-.40,RED,.02)
            if n in("mother","queen"): [ball((s*.72,-.12,Z-.26),(.06,)*3,YE,seg=16) for s in (-1,1)]
            if n=="queen":
                go=mat("go","#ffb71c",rough=.16,coat=1,col2="#ffe25a",z0=2.2,z1=2.9); c0=Z+.74; tube([(math.cos(t)*.46,math.sin(t)*.42,c0) for t in [i/40*math.tau for i in range(40)]],.12,go,True)
                for i in range(7): t=-math.pi/2+i/7*math.tau; x,y=math.cos(t),math.sin(t); tube([(x*.45,y*.41,c0),(x*.50,y*.45,c0+.40)],.13,go,rads=[1.15,.25]); ball((x*.50,y*.45,c0+.44),(.075,)*3,RED if i%2==0 else WH,seg=20)
                ball((0,-.54,c0),(.10,.05,.10),mat("ru","#2f7be8",rough=.08,coat=1),seg=24); [ball((x,-.40+abs(x)*.35,Z-.66-(.10-abs(x)*.25)),(.055,)*3,WH,seg=16) for x in (-.27,-.14,0,.14,.27)]
            if n=="sister": [ball((s*.80*q,.06,Z+.30*q),(.27*q,.25*q,.33*q),HR) for s in (-1,1)]; [ball((s*.64*q,-.06,Z+.40*q),(.09*q,)*3,RED,seg=20) for s in (-1,1)]
            if n=="brother": lathe([(.74*q,Z+.26*q),(.72*q,Z+.52*q),(.45*q,Z+.80*q),(0,Z+.86*q)],BL); ball((0,-.66*q,Z+.36*q),(.52*q,.40*q,.07*q),G('#1450b8','#2f74e0')); ball((0,0,Z+.87*q),(.08*q,)*3,YE,seg=16)
        elif n=="egg": lathe([(0,.36),(.45,.42),(.74,.85),(.68,1.3),(.42,1.78),(.18,1.98),(0,2.02)],G("#f2d3ac","#fff3df")); face(1.10); limbs(1.0,.72,.4)
        elif n=="milk":
            box((0,0,1.0),(1.10,.80,1.30),WH,.06); box((0,0,.72),(1.13,.83,.50),BL,.05); v=[(-.55,-.40,1.63),(.55,-.40,1.63),(.55,.40,1.63),(-.55,.40,1.63),(-.55,-.03,2.05),(.55,-.03,2.05),(.55,.03,2.05),(-.55,.03,2.05)]; bv(mesh("rf",v,[(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(4,5,6,7),(3,2,1,0)],BL),.03); box((0,0,2.12),(1.10,.10,.20),WH,.03); face(1.24,.22); limbs(1.05,.54,.4)
        elif n=="basket":                        # 超市籃：頁面將前面一截（籃邊以下）疊喺貨品上面，貨品就好似喺籃入面
            R=G("#d81e2c","#ff5a4b",.1,1.2); W_=G("#ffb81f","#ffe04a",.1,1.2)
            def rr(w,d,z,k=.28): P=[]; [P.append((sx*(w-k)+math.cos(t)*k,sy*(d-k)+math.sin(t)*k,z)) for sx,sy,t0 in ((1,1,0),(-1,1,90),(-1,-1,180),(1,-1,270)) for t in (rad(t0+q*30) for q in range(4))]; return P
            tube(rr(1.42,.86,1.12),.10,R,True); tube(rr(1.33,.80,.76),.045,R,True); tube(rr(1.27,.75,.44),.045,R,True); tube(rr(1.18,.68,.10),.09,R,True); box((0,0,.08),(2.1,1.2,.08),R)
            for i in range(-5,6): x=i/5; [tube([(x*1.06,y*.68,.10),(x*1.24,y*.86,1.12)],.05,R) for y in (-1,1)]
            for i in range(-2,3): y=i/3; [tube([(q*1.18,y*.68,.10),(q*1.42,y*.86,1.12)],.05,R) for q in (-1,1)]
            box((0,-.84,.62),(1.0,.08,.52),WH,.05,(rad(10),0,0)); slab([(math.sin(-i*math.pi/5)*(.19 if i%2==0 else .09),.64+math.cos(i*math.pi/5)*(.19 if i%2==0 else .09)) for i in range(10)],-.96,-.88,W_,.02)
            tube([(-1.36,.10,1.14),(-1.22,.34,1.86),(-.62,.50,2.30),(.62,.50,2.30),(1.22,.34,1.86),(1.36,.10,1.14)],.085,W_)
        elif n=="cash register":                 # 收銀機：螢幕留空，銀碼由網頁寫上去
            T=G("#1597a5","#4fd6d0",.0,1.5); D=G("#0f6f80","#1f98a6",0,.6); box((0,.05,.30),(2.30,1.40,.56),D,.10); box((0,-.68,.30),(1.96,.10,.36),T,.05); tube([(-.30,-.80,.30),(-.18,-.86,.30),(.18,-.86,.30),(.30,-.80,.30)],.05,YE)
            v=[(-1.05,-.62,.56),(1.05,-.62,.56),(1.05,.62,.56),(-1.05,.62,.56),(-1.05,-.50,.74),(1.05,-.50,.74),(1.05,.62,1.34),(-1.05,.62,1.34)]; bv(mesh("rg",v,[(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(4,5,6,7),(3,2,1,0)],T),.09)
            K=["#ffffff","#ffd23f","#ff7a8a"]
            for r_ in range(3):
                for c_ in range(5): t=(r_+.5)/3; box((-.72+c_*.36,-.44+t*.92,.80+t*.50),(.26,.22,.12),mat("k%d"%r_,K[2] if c_==4 else K[1] if c_==3 else K[0],rough=.3,coat=.5),.04,(rad(28),0,0))
            cyl((0,.55,1.42),.12,.40,D); box((0,.42,2.02),(2.16,.26,.92),T,.10,(rad(-6),0,0)); box((0,.29,2.02),(1.90,.06,.68),mat("scr","#12313a",rough=.25,coat=.6),.04,(rad(-6),0,0))
        elif n=="cake":
            cyl((0,0,.36),1.08,.08,WH); cyl((0,0,.72),.90,.64,G("#ffd59a","#ffe6bb"),w=.06); cyl((0,0,1.08),.92,.20,G("#ff8fb5"),w=.08); [ball((math.cos(t)*.90,math.sin(t)*.90,.98),(.13,.10,.16+.05*(i%2)),G("#ff8fb5"),seg=20) for i,t in [(i,i/16*math.tau) for i in range(16)]]
            cyl((0,0,1.34),.58,.36,G("#fff3e0"),w=.06); cyl((0,0,1.54),.60,.12,G("#ff8fb5"),w=.05); [ball((math.cos(t)*.42,math.sin(t)*.42,1.66),(.10,.10,.12),RED,seg=20) for t in [i/6*math.tau+.3 for i in range(6)]]; cyl((0,0,1.80),.05,.40,BL,w=.01); lathe([(0,2.02),(.08,2.10),(.05,2.24),(0,2.34)],mat("fl","#ffb42e",emit=1.4)); face(.74,.24,.09,k=.85)
        elif n=="car":
            box((0,0,.62),(2.3,.92,.52),RED,.18); box((-.08,0,1.06),(1.35,.80,.62),RED,.2); [box((x,-.41,1.08),(.50,.04,.36),GLASS,.05) for x in (-.36,.22)]; wheels((-.66,.66)); ball((1.13,-.24,.68),(.07,.12,.11),YE,seg=20); ball((-1.13,-.28,.68),(.05,.1,.09),G("#ff7a2e"),seg=20); box((0,-.02,.42),(2.42,.90,.12),WH,.05); eyes(1.09,.29,.085,-.07); tube([(-.14,-.47,.70),(-.07,-.48,.65),(0,-.47,.70)],.02,LIP)
        elif n=="bus":
            box((0,0,1.05),(2.5,.95,1.35),YE,.18); [box((x,-.48,1.30),(.42,.04,.46),GLASS,.06) for x in (-.88,-.36,.16)]; box((.78,-.48,1.06),(.48,.04,.98),GLASS,.05); tube([(.78,-.52,.60),(.78,-.52,1.52)],.02,DK); box((-.36,-.475,.74),(1.55,.05,.12),RED,.02); wheels((-.70,.45),.29,-.44); box((0,0,1.78),(1.9,.6,.10),RED,.04); ball((1.25,-.28,.66),(.05,.10,.10),WH,seg=20)
        elif n=="boat":
            slab([(-1.15,.78),(-.80,.25),(.75,.25),(1.25,.78)],-.36,.36,RED,.09); slab([(-1.12,.80),(-1.06,.66),(1.14,.66),(1.24,.80)],-.40,.40,WH,.04); tube([(0,0,.75),(0,0,2.45)],.045,STEM); slab([(.08,.92),(1.0,.92),(.08,2.30)],-.05,.05,WH,.03); slab([(-.08,.92),(-.08,2.08),(-.78,.92)],-.05,.05,BL,.03); slab([(0,2.32),(.36,2.44),(0,2.56)],-.02,.02,RED,.01); face(.50,.20,.075,k=.6)
        elif n=="plane":
            tube([(-1.15,0,1.10),(-.6,0,1.0),(.3,0,1.0),(1.02,0,1.0)],.42,WH,rads=[.35,.9,1.05,.8]); ball((1.0,0,1.0),(.38,.335,.335),WH); slab([(-.95,1.15),(-.62,1.15),(-.95,1.85),(-1.25,1.85)],-.05,.05,RED,.03); 
            for s in (-1,1): o=slab([(-.42,0),(.34,0),(-.10,1.15),(-.48,1.15)],-.05,.05,BL,.04); o.rotation_euler=(rad(118) if s<0 else rad(-62),0,0); o.location=(0,s*.30,.90)
            [ball((x,-.40,1.16),(.085,.05,.10),GLASS,seg=20) for x in (-.55,-.28,-.01)]; ball((.92,-.20,1.17),(.20,.16,.12),GLASS); bpy.context.view_layer.update(); eyes(1.10,.13,.06,.55); line([(.45,.96),(.55,.92),(.65,.96)],.018,LIP)
        # 識字小戰士第一關：山 火 木 石 雲 雨 心
        elif n=="mountain":
            def peak(x,y,r_,h,c1,c2):
                lathe([(r_,0),(r_*.86,h*.16),(r_*.60,h*.45),(r_*.32,h*.76),(r_*.13,h*.95),(0,h)],mat("mt",c1,rough=.7,coat=.1,col2=c2,z0=0,z1=h),ribs=7,amp=.06,x=x).location.y=y
                k=.985; lathe([(r_*.47,h*.64),(r_*.36,h*.74),(r_*.17,h*.93),(0,h*1.03)],mat("sn","#a9cdf5",rough=.5,col2="#eaf4ff",z0=h*.62,z1=h),ribs=7,amp=.22,x=x).location.y=y
            peak(.78,.35,.95,1.55,"#4d8f55","#9a86b8"); peak(-.25,0,1.35,2.35,"#3f8a4a","#8b78b0"); bpy.context.view_layer.update(); face(.92,.25,.10,-.25)
        elif n=="fire":
            def flame(c1,c2,k,y): return lathe([(0,0),(.46*k,.08*k),(.78*k,.52*k),(.66*k,1.05*k),(.36*k,1.55*k),(.14*k,2.02*k),(0,2.35*k)],G(c1,c2,.2,1.9*k),yk=.75)
            flame("#ff3d14","#ff9a1f",1,0); [lathe([(0,.25),(.26,.35),(.34,.72),(.20,1.12),(.07,1.48),(0,1.62)],G("#ff3d14","#ff9a1f",.2,1.5),x=x_,yk=.8) for x_ in (-.60,.60)]
            q=lathe([(0,.10),(.34,.16),(.54,.50),(.42,.92),(.17,1.30),(0,1.58)],G("#ffc21f","#ffe86a",.2,1.4),yk=.6); q.location.y=-.40; bpy.context.view_layer.update(); face(.72,.20,.09,k=.85)
        elif n=="wood":
            BK=mat("bk","#7a4a26",rough=.75,coat=.05); EN=mat("en","#e9bd84",rough=.6,coat=.1); RG=mat("rg","#b57a42",rough=.6)
            def log(cx,cz,r_,L,f_=0):
                o=lathe([(r_*.96,-L/2),(r_,-L/2+.05),(r_,L/2-.05),(r_*.96,L/2)],BK,ribs=14,amp=.05); o.rotation_euler=(rad(90),0,0); o.location=(cx,0,cz)
                ball((cx,-L/2,cz),(r_*.93,.05,r_*.93),EN); [tube([(cx+math.cos(t)*r_*k_,-L/2-.05*math.sqrt(1-(k_*.93)**2)-.004,cz+math.sin(t)*r_*k_) for t in [i/28*math.tau for i in range(28)]],.014,RG,True) for k_ in ((.80,) if f_ else (.75,.48,.22))]
            log(-.56,.50,.50,1.7); log(.56,.50,.50,1.7); log(0,1.36,.52,1.7,1); bpy.context.view_layer.update(); face(1.42,.19,.085,k=.8); leaf((.38,-.70,1.72),(.8,-.2,.6),.42,.15)
        elif n=="stone":
            SG=mat("sg","#6f7389",rough=.7,coat=.1,col2="#b4b8c8",z0=.1,z1=1.7); S2=mat("s2","#8b8796",rough=.7,coat=.1,col2="#cbc8d4",z0=0,z1=.8)
            def st(x,y,z,a_,b_,c_,rz,m):              # 有稜角嘅石
                bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1,radius=1); o=bpy.context.object; o.location=(x,y,z); o.scale=(a_,b_,c_); o.rotation_euler=(.25,.18,rz); fin(o,m)
                for q in o.data.polygons: q.use_smooth=False
                b=o.modifiers.new("b","BEVEL"); b.width=.16; b.segments=5; b.limit_method="NONE"; o.data.shade_smooth(); return o
            st(0,.1,.88,1.18,.95,1.02,.35,SG); st(.98,-.55,.30,.44,.40,.38,1.0,S2); bpy.context.view_layer.update(); face(.92,.25,.10,-.08); [leaf((x,-.80,.02),(d,-.1,1),.46,.09,GRN) for x,d in ((-.80,-.5),(-.73,0),(-.66,.5))]
        elif n in("cloud","rain"):
            c1=("#6fb4ff","#d9edff") if n=="cloud" else ("#7f93b8","#c9d6ea"); CL=mat("cl",c1[0],rough=.65,coat=.05,col2=c1[1],z0=.9,z1=1.7)
            [ball((x,y,z),(r_,r_*.8,r_*k_),CL) for x,y,z,r_,k_ in ((0,0,1.55,.72,1),(-.68,.05,1.30,.50,1),(.70,.05,1.34,.54,1),(-1.12,.08,1.14,.32,1),(1.16,.08,1.14,.34,1),(0,.05,1.12,.95,.42))]; bpy.context.view_layer.update(); face(1.45,.25,.10)
            if n=="rain": [lathe([(0,0),(.09,.03),(.13,.13),(.08,.26),(0,.42)],G("#1f8ff0","#6cc8ff",0,.6,.1,1),cz=z,x=x) for x,z in ((-.85,.28),(-.42,.02),(0,.30),(.42,.02),(.85,.28))]
        elif n=="heart":
            v=[]; f=[]; N=64; K=20
            for j in range(K+1):
                a_=math.pi*j/K; w_=math.sin(a_)**.75; y=-.42*math.cos(a_)
                for i in range(N): t=i/N*math.tau; v.append((w_*16*math.sin(t)**3*.066,y,1.18+w_*(13*math.cos(t)-5*math.cos(2*t)-2*math.cos(3*t)-math.cos(4*t))*.066))
            f=[(j*N+i,j*N+(i+1)%N,(j+1)*N+(i+1)%N,(j+1)*N+i) for j in range(K) for i in range(N)]
            mesh("heart",v,f,G("#e0123c","#ff5a7a",.3,2,.18,1),1); bpy.context.view_layer.update(); face(1.28,.26,.10); limbs(1.05,.80,.4,.18)
        # 第二、四關：牙 虹 電 雷 冰 雪 草 筆 燈
        elif n=="tooth":
            TW=mat("tw","#dbe7f7",rough=.18,coat=1,col2="#ffffff",z0=.3,z1=1.6); [tube([(s_*.36,0,1.15),(s_*.42,0,.70),(s_*.30,0,.22)],.34,TW,rads=[1.1,.85,.35]) for s_ in (-1,1)]
            ball((0,0,1.35),(.80,.55,.52),TW); [ball((s_*.36,0,1.62),(.42,.46,.34),TW) for s_ in (-1,1)]; bpy.context.view_layer.update(); face(1.38,.25,.10); limbs(1.15,.72,.4,foot=0)
        elif n=="rainbow":
            for i,c in enumerate(("#f0323c","#ff8a1f","#ffd22e","#3fbf4a","#2f8df5","#8a4fe0")): R_=1.42-i*.165; tube([(math.cos(t)*R_,0,.35+math.sin(t)*R_) for t in [j/16*math.pi for j in range(17)]],.088,G(c,None,r=.35))
            CL=mat("cl","#8cc4ff",rough=.65,coat=.05,col2="#e3f1ff",z0=.1,z1=.75); [ball((s_*1.02+x,-.12,z),(r_,r_*.8,r_*.85),CL) for s_ in (-1,1) for x,z,r_ in ((0,.42,.36),(-.34,.30,.25),(.34,.30,.25))]; bpy.context.view_layer.update(); [eyes(.42,.11,.055,s_*1.02) for s_ in (-1,1)]
        elif n in("lightning","thunder"):
            Z=[(-.12,2.30),(-.72,1.08),(-.16,1.08),(-.44,.10),(.70,1.42),(.10,1.42),(.52,2.30)]
            if n=="lightning": slab(Z,-.20,.20,G("#ff9d00","#ffe23a",.2,2.2),.07); bpy.context.view_layer.update(); face(1.36,.17,.085,-.03,k=.75)
            else:
                slab([(x*.62,z*.62-.18) for x,z in Z],-.12,.12,G("#ff9d00","#ffe23a",0,1.2),.05); CL=mat("cl","#4d5580",rough=.65,coat=.05,col2="#98a3cc",z0=.9,z1=2)
                [ball((x,-.1+y,z),(r_,r_*.8,r_*k_),CL) for x,y,z,r_,k_ in ((0,0,1.65,.72,1),(-.68,.05,1.40,.50,1),(.70,.05,1.44,.54,1),(-1.12,.08,1.24,.32,1),(1.16,.08,1.24,.34,1),(0,.05,1.22,.95,.42))]; bpy.context.view_layer.update(); face(1.55,.25,.10)
        elif n=="ice":
            IC=mat("ic","#58b8f5",rough=.05,coat=1,col2="#d6f3ff",z0=.1,z1=1.7); o=box((0,0,.85),(1.45,1.30,1.45),IC,.20); root.rotation_euler=(0,0,0); bpy.context.view_layer.update()
            [tube([(x,-.67,z),(x+.16,-.67,z+.16)],.028,SHN) for x,z in ((-.54,1.18),(-.54,1.02))]; face(.92,.26,.10); [ball((x,-.55,.07),(w_,.22,.06),mat("pd","#8fd4ff",rough=.05,coat=1)) for x,w_ in ((-.45,.42),(.40,.52))]
        elif n=="snow":
            SF=mat("sf","#4fa8f2",rough=.25,coat=.8,col2="#a9dcff",z0=.1,z1=2.2)
            for i in range(6):
                t=i/6*math.tau+math.pi/2; d=Vector((math.cos(t),0,math.sin(t))); c_=Vector((0,0,1.15)); tube([c_,c_+d*.6,c_+d*1.12],.085,SF)
                for k_,l_ in ((.55,.34),(.83,.24)): [tube([c_+d*k_,c_+d*k_+Vector((math.cos(t+q*.95),0,math.sin(t+q*.95)))*l_],.07,SF) for q in (-1,1)]
            ball((0,-.05,1.15),(.46,.20,.46),SF); bpy.context.view_layer.update(); face(1.20,.17,.08,k=.75)
        elif n=="grass":
            GA=[M("#2f8f35","#8ede55",.0,1.5),M("#3aa53c","#a8ea62",.0,1.4)]
            for y_,k_ in ((.18,1),(-.12,.72)):
                for i in range(13): q=(i-6)/6; leaf((q*.85,y_+.05*(i%2),.02),(q*.55+.10*math.sin(i*2.1),-.05,1),(1.75-.65*abs(q)+.22*math.sin(i*2.7))*k_,.15,GA[i%2])
            ball((0,.05,.03),(1.08,.42,.13),GA[0])
        elif n=="pencil":
            lathe([(.30,.62),(.30,2.0)],G("#ffb31f","#ffd84a"),n=6*12); lathe([(.30,2.0),(.31,2.02),(.31,2.20),(.30,2.22)],mat("fe","#b9c3cf",rough=.2,coat=.8)); lathe([(.29,2.22),(.29,2.40),(.20,2.50),(0,2.52)],G("#ff7f96")); lathe([(0,.08),(.10,.24),(.29,.62)],mat("wd","#f1cf9c",rough=.6)); lathe([(0,.06),(.05,.14),(.105,.25)],DK); bpy.context.view_layer.update(); face(1.45,.13,.075,k=.62); limbs(1.15,.27,.4,foot=0)
        elif n=="lamp":
            lathe([(.24,.55),(.30,.70),(.62,1.18),(.70,1.55),(.52,1.98),(.22,2.17),(0,2.20)],mat("lb","#ffd03a",rough=.06,coat=1,col2="#fff2a0",z0=.7,z1=2.2,emit=.12)); lathe([(0,.08),(.14,.10),(.25,.22),(.27,.55),(.26,.60)],mat("mt","#93a0b3",rough=.25,coat=.8)); [tube([(math.cos(t)*.27,math.sin(t)*.27,z) for t in [j/24*math.tau for j in range(24)]],.035,mat("m2","#6f7d92",rough=.3),True) for z in (.26,.38,.50)]
            [tube([(math.cos(t)*.95,0,1.5+math.sin(t)*.95),(math.cos(t)*1.18,0,1.5+math.sin(t)*1.18)],.05,YE) for t in (0,.6,1.2,1.94,2.54,math.pi)]; bpy.context.view_layer.update(); face(1.50,.22,.095)
        # 第四、六關：窗 火車 單車 電車（叮叮）輪船 牙刷 雨傘 手錶 電話
        elif n=="window":
            WD=G("#a5683a","#cf9358",0,2.2,.5,.2); box((0,.06,1.2),(1.62,.04,1.92),mat("gl","#8fd2ff",rough=.08,coat=1,col2="#dcf3ff",z0=.3,z1=2.2),.01); [box((x,0,1.2),(.17,.22,2.12),WD,.05) for x in (-.86,.86)]; [box((0,0,z),(1.89,.22,.17),WD,.05) for z in (.20,2.20)]; box((0,-.02,1.2),(.11,.18,1.95),WD,.03); box((0,-.02,1.2),(1.65,.18,.11),WD,.03); box((0,-.10,.06),(2.15,.44,.14),WD,.05)
            [tube([(x,-.0,z),(x+.24,-.0,z+.24)],.03,SHN) for x,z in ((-.62,1.60),(.22,1.60),(-.62,.55))]
        elif n=="steam train":
            box((-.75,0,1.10),(.80,.92,1.25),RED,.10); box((-.75,0,1.78),(1.02,1.10,.14),BL,.06); box((-.75,-.45,1.32),(.44,.06,.42),GLASS,.05); o=lathe([(.42,-.75),(.44,-.70),(.44,.70),(.42,.75)],G("#2560c9","#55a5ff",.5,1.4)); o.rotation_euler=(0,rad(90),0); o.location=(.42,0,.95); ball((1.16,0,.95),(.12,.40,.40),YE)
            lathe([(.13,1.3),(.13,1.65),(.24,1.80),(.24,1.92),(0,1.92)],DK,x=.85); lathe([(.17,1.3),(.17,1.45),(0,1.56)],YE,x=.22); box((.08,0,.46),(2.55,.80,.16),DK,.05); wheels((-.80,-.10,.62),.27,-.42); slab([(1.28,.18),(1.72,.18),(1.32,.58)],-.36,.36,RED,.04)
            [ball((x,0,z),(r_,)*3,mat("smk","#c3d3e6",rough=.9,col2="#eef5fc",z0=2,z1=2.9),seg=32) for x,z,r_ in ((.78,2.12,.16),(.60,2.36,.21),(.34,2.60,.26))]; bpy.context.view_layer.update(); face(1.00,.17,.085,.42,k=.8)
        elif n=="bicycle":
            FR=G("#e8202f","#ff5b4b",.4,1.6); MT=mat("mt2","#9aa7b8",rough=.25,coat=.8)
            for x in (-.88,.88): tube([(x+math.cos(t)*.56,0,.62+math.sin(t)*.56) for t in [i/32*math.tau for i in range(32)]],.065,DK,True); [tube([(x+math.cos(t)*.5,0,.62+math.sin(t)*.5),(x-math.cos(t)*.5,0,.62-math.sin(t)*.5)],.014,MT) for t in [i/6*math.pi for i in range(6)]]; ball((x,0,.62),(.09,.12,.09),MT,seg=20)
            st=lambda a_,b_,r_=.06,m=FR: tube([(a_[0],0,a_[1]),((a_[0]+b_[0])/2,0,(a_[1]+b_[1])/2),(b_[0],0,b_[1])],r_,m)
            st((-.88,.62),(-.12,.60)); st((-.88,.62),(-.40,1.32)); st((-.12,.60),(-.46,1.50)); st((-.40,1.32),(.60,1.38)); st((-.12,.60),(.62,1.28)); st((.88,.62),(.56,1.72)); tube([(.42,-.30,1.80),(.56,-.10,1.74),(.56,.10,1.74),(.42,.30,1.80)],.05,DK); ball((-.48,0,1.56),(.27,.15,.09),DK); ball((-.12,-.02,.60),(.17,.08,.17),YE,seg=24); tube([(-.12,-.14,.60),(.06,-.20,.36)],.03,MT); box((.09,-.24,.34),(.24,.14,.06),DK,.02)
            box((.98,0,1.52),(.46,.50,.36),mat("bk","#d99a55",rough=.7),.06); bpy.context.view_layer.update(); eyes(1.56,.09,.05,.98)
        elif n=="tram":
            TG=G("#0f7a4c","#25b877",.2,2.7); box((0,0,.92),(2.05,.95,1.05),TG,.12); box((0,0,2.0),(2.05,.95,1.05),TG,.14); box((0,0,1.46),(2.12,1.0,.12),WH,.04); box((0,0,2.56),(1.9,.85,.10),WH,.04)
            [box((x,-.48,2.06),(.44,.04,.46),GLASS,.05) for x in (-.68,-.02,.64)]; [box((x,-.48,1.10),(.44,.04,.40),GLASS,.05) for x in (-.68,-.02)]; box((.68,-.48,.92),(.40,.04,.86),GLASS,.05); wheels((-.55,.55),.20,-.36); tube([(.1,0,2.6),(-.35,0,3.0)],.035,DK); tube([(-.55,-.0,3.0),(-.15,0,3.0)],.035,DK); bpy.context.view_layer.update(); face(.72,.16,.07,-.34,k=.6)
        elif n=="ship":
            slab([(-1.55,.95),(-1.25,.10),(1.20,.10),(1.75,1.05)],-.42,.42,G("#1d4fb0","#3f86e8",.1,1),.10); slab([(-1.34,.32),(-1.27,.12),(1.21,.12),(1.34,.32)],-.44,.44,RED,.03); DE=mat("de","#ffd98a",rough=.4,coat=.4,col2="#fff0c4",z0=.9,z1=1.8); box((-.05,0,1.14),(2.25,.72,.42),DE,.08); box((-.10,0,1.52),(1.60,.60,.38),DE,.08); [ball((x,-.37,1.15),(.09,.04,.09),BL,seg=20) for x in (-.85,-.50,-.15,.20,.55,.88)]; [box((x,-.30,1.54),(.26,.04,.18),GLASS,.03) for x in (-.62,-.24,.14,.50)]
            for x in (-.55,.0,.55): lathe([(.17,1.65),(.17,2.02)],RED,x=x-.05); lathe([(.175,2.02),(.175,2.20),(.12,2.20),(0,2.12)],DK,x=x-.05)
            bpy.context.view_layer.update(); face(.72,.18,.075,.15,k=.6)
        elif n=="toothbrush":
            tube([(0,0,.12),(0,0,.8),(.02,0,1.45),(0,0,2.0),(0,0,2.72)],.21,G("#16a7c9","#5fe0ee",.1,2.6),rads=[1.1,1.35,.8,.75,.95]); [box((x,-.32,z),(.15,.34,.13),mat("br","#ffd23a") if (i+j)%2 else BL,.03) for i,x in enumerate((-.10,.10)) for j,z in enumerate((2.12,2.27,2.42,2.57,2.72))]; tube([(-.02,-.50,2.10),(.03,-.53,2.35),(-.02,-.52,2.70)],.12,G("#ff7aa0","#ffb0c6",2,2.8),rads=[1,1.1,.7]); bpy.context.view_layer.update(); eyes(1.0,.11,.065); line([(-.05,.88),(0,.85),(.05,.88)],.016,LIP); root.rotation_euler=(0,0,0)
        elif n=="rain umbrella":
            R_=1.35; CA=[mat("ua","#7a3fd6",rough=.35,coat=.5),mat("ub","#b07cff",rough=.35,coat=.5)]; K_=8; J=8
            for g_ in range(K_):
                v=[];f=[]; m_=6
                for j in range(J+1):
                    ph=j/J*math.pi/2
                    for i in range(m_+1): t=(g_+i/m_)/K_*math.tau+math.pi/8; q=1-.10*math.sin(i/m_*math.pi)*(j/J)**2; v.append((math.cos(t)*R_*math.sin(ph)*q,math.sin(t)*R_*math.sin(ph)*q*.9,1.45+math.cos(ph)*.95+.10*math.sin(i/m_*math.pi)*(j/J)**4))
                f=[(j*(m_+1)+i,j*(m_+1)+i+1,(j+1)*(m_+1)+i+1,(j+1)*(m_+1)+i) for j in range(J) for i in range(m_)]; o=mesh("um",v,f,CA[g_%2]); q=o.modifiers.new("t","SOLIDIFY"); q.thickness=.05
            tube([(0,0,2.3),(0,0,1.2),(0,0,.35),(.10,0,.12),(.28,0,.10),(.38,0,.30)],.055,STEM); ball((0,0,2.46),(.07,.07,.14),STEM,seg=20); bpy.context.view_layer.update(); face(1.95,.25,.10)
        elif n=="watch":
            [slab([(s_*x_,z_) if s_>0 else (x_,z_) for x_,z_ in P],.0,.16,BL,.05) for s_,P in ((-1,[(-.36,.10),(.36,.10),(.44,.80),(-.44,.80)]),(-1,[(-.44,1.60),(.44,1.60),(.36,2.35),(-.36,2.35)]))]
            o=lathe([(0,-.16),(.70,-.16),(.76,-.10),(.76,.10),(.70,.16),(0,.16)],YE); o.rotation_euler=(rad(90),0,0); o.location=(0,0,1.2); ball((0,-.16,1.2),(.62,.05,.62),WH); [ball((math.sin(t)*.50,-.19,1.2+math.cos(t)*.50),(.045,.03,.045) if i%3 else (.07,.03,.07),RED if i%3==0 else DK,seg=16) for i,t in enumerate([i/12*math.tau for i in range(12)])]
            tube([(0,-.25,1.2),(0,-.25,1.58)],.032,DK); tube([(0,-.25,1.2),(.24,-.25,1.34)],.04,DK); ball((0,-.26,1.2),(.06,.04,.06),RED,seg=16); ball((.82,0,1.2),(.09,.09,.09),YE,seg=20); bpy.context.view_layer.update(); eyes(1.10,.20,.06); line([(-.08,.93),(0,.89),(.08,.93)],.018,LIP)
        elif n=="telephone":
            slab([(-1.05,.10),(1.05,.10),(.72,1.22),(-.72,1.22)],-.48,.40,RED,.14); [box((x,0,1.38),(.20,.36,.34),RED,.06) for x in (-.42,.42)]; tube([(-1.02,-.02,1.42),(-.80,-.02,1.70),(0,-.02,1.80),(.80,-.02,1.70),(1.02,-.02,1.42)],.17,RED,rads=[1.45,1,.95,1,1.45])
            [box((x,-.52,z),(.19,.10,.14),WH,.04) for x in (-.27,0,.27) for z in (.30,.50,.70)]; bpy.context.view_layer.update(); eyes(1.0,.22,.08); line([(-.09,.90),(0,.86),(.09,.90)],.018,LIP)
        elif n=="sun": ball((0,0,1.1),(.68,.60,.68),YE); [tube([(math.cos(t)*.72,0,1.1+math.sin(t)*.72),(math.cos(t)*1.10,0,1.1+math.sin(t)*1.10)],.15,G("#ff9a1f"),rads=[1.1,.15]) for t in [i/12*math.tau for i in range(12)]]; face(1.16)
        elif n=="moon":
            A=[rad(62)+i/12*rad(236) for i in range(13)]; tube([(math.cos(t)*.66+.15,0,1.1+math.sin(t)*.80) for t in A],.40,G("#ffd23f","#fff08a"),rads=[.06,.30,.52,.72,.88,.97,1,.97,.88,.72,.52,.30,.06])
            bpy.context.view_layer.update(); face(1.18,.15,.08,-.52,k=.72); [slab([(x+math.sin(-i*math.pi/5)*(r if i%2==0 else r*.46),z+math.cos(i*math.pi/5)*(r if i%2==0 else r*.46)) for i in range(10)],-.08,.08,YE,.03) for x,z,r in ((.52,1.45,.25),(.36,.92,.16))]
        elif n=="flower":
            tube([(0,.1,1.4),(.05,.08,.8),(0,.05,.1)],.075,GRN); leaf((0,.03,.45),(-1,-.2,.9),.62,.2,GRN); leaf((0,.03,.35),(1,-.2,.9),.62,.2,GRN); [ball((math.cos(t)*.58,.02,1.70+math.sin(t)*.58),(.36,.16,.30),G("#ff5f9c","#ff9cc6"),(0,-t,0)) for t in [i/6*math.tau+.52 for i in range(6)]]; ball((0,-.10,1.70),(.46,.24,.46),YE); face(1.74,.17,.085,k=.8)
        elif n in ("one","two","three","four","five"):
            d="one two three four five".split().index(n)+1; m=G(*[("#e3202e","#ff5a4a"),("#f58a00","#ffb93a"),("#1f9a35","#5fd04f"),("#1450d8","#4a9bff"),("#8a35d6","#bd7af5")][d-1]); bpy.ops.object.text_add(); o=bpy.context.object; o.data.body=str(d); o.data.font=bpy.data.fonts.load("/System/Library/Fonts/Supplemental/Arial Rounded Bold.ttf"); o.data.size=2.5; o.data.extrude=.17; o.data.bevel_depth=.07; o.data.bevel_resolution=5; o.data.align_x="CENTER"; bpy.ops.object.convert(target="MESH"); o=bpy.context.object; fin(o,m); [setattr(p,"use_smooth",False) for p in o.data.polygons]; o.rotation_euler=(rad(90),0,0); o.location=(0,0,.62)
            [ball(((i-(d-1)/2)*.46,-.05,.22),(.19,)*3,YE,seg=32) for i in range(d)]
        elif n=="shirt": slab([(-.52,.35),(.52,.35),(.54,1.30),(.86,1.02),(1.12,1.36),(.56,1.92),(.26,1.95),(0,1.80),(-.26,1.95),(-.56,1.92),(-1.12,1.36),(-.86,1.02),(-.54,1.30)],-.17,.17,BL,.08); tube([(-.27,-.12,1.94),(0,-.20,1.76),(.27,-.12,1.94)],.055,WH); face(1.12)
        elif n=="dress":
            P_=G("#ff4f94","#ff9cc4"); lathe([(.98,.35),(.92,.45),(.60,1.0),(.36,1.45),(.42,1.75),(.40,1.98)],P_,ribs=12,amp=.07,yk=.6); [tube([(s*.30,0,1.95),(s*.26,0,2.2)],.06,P_) for s in (-1,1)]; tube([(math.cos(t)*.39,math.sin(t)*.25,1.42) for t in [i/20*math.tau for i in range(20)]],.06,YE,True); [ball((s*.13,-.29,1.42),(.13,.06,.09),YE,(0,s*.4,0),24) for s in (-1,1)]; tube([(math.cos(t)*.95,math.sin(t)*.57,.38) for t in [i/24*math.tau for i in range(24)]],.07,WH,True); face(.98,.2,.085,k=.85)
        elif n=="hat": lathe([(.86,.80),(.85,1.05),(.72,1.42),(.40,1.70),(0,1.78)],RED,yk=.95); ball((.62,-.42,.80),(.78,.62,.075),BL,(0,rad(4),rad(-32))); ball((0,0,1.79),(.10,.10,.07),BL,seg=24); tube([(math.cos(t)*.86,math.sin(t)*.82,.82) for t in [i/24*math.tau for i in range(24)]],.05,BL,True); face(1.22,.2,.085,-.22,k=.85)
        elif n=="shoes":
            for cx,cy,an in ((-.55,-.15,rad(-52)),(.55,.15,rad(-52))):
                b0=set(bpy.data.objects); y=0; ball((.32,y,.48),(.68,.34,.32),RED); ball((-.28,y,.66),(.40,.33,.50),RED); ball((-.28,y,1.06),(.27,.22,.10),DK); box((.16,y,.20),(1.56,.70,.20),WH,.09); ball((.82,y,.42),(.24,.30,.22),WH); [tube([(.04+q*.17,y-.25,.86-q*.11),(.12+q*.17,y,.97-q*.11),(.04+q*.17,y+.25,.86-q*.11)],.035,WH) for q in range(3)]
                M_=Matrix.Translation((cx,cy,0))@Matrix.Rotation(an,4,"Z")
                for o in set(bpy.data.objects)-b0: o.matrix_basis=M_@o.matrix_basis
        elif n=="socks":
            for x,y,m in ((-.42,-.18,G("#36a5f0")),(.38,.22,G("#ff7fb0"))):
                tube([(x,y,2.0),(x,y,1.3),(x+.02,y,.75),(x+.22,y,.45),(x+.62,y,.40)],.30,m,rads=[1.05,.95,1,1.08,.92]); ball((x+.64,y,.40),(.27,.275,.275),WH); ball((x+.04,y,.52),(.31,.31,.31),WH); cyl((x,y,1.98),.35,.26,WH,w=.07); [tube([(x+math.cos(t)*.295,y+math.sin(t)*.295,z) for t in [i/16*math.tau for i in range(16)]],.045,WH,True) for z in (1.62,1.38)]
        elif n=="bed":
            W1=G("#a5683a","#c98a55"); box((-1.12,0,.88),(.16,1.25,1.35),W1,.07); box((1.12,0,.62),(.16,1.25,.84),W1,.07); box((0,0,.48),(2.2,1.18,.24),W1,.05); box((0,0,.72),(2.1,1.12,.30),WH,.12); box((.34,0,.84),(1.42,1.20,.30),BL,.12); box((-.33,0,.98),(.20,1.22,.10),WH,.05); ball((-.75,0,.98),(.27,.46,.17),WH); [ball((x,-.61,.80),(.07,.02,.07),YE,seg=16) for x in (.0,.35,.7)]; [cyl((x,y,.18),.08,.34,W1) for x in (-1.1,1.1) for y in (-.52,.52)]
        elif n=="chair": W1=G("#d9822e","#f5ac55"); box((0,0,.98),(1.12,1.0,.16),W1,.07); [box((x,y,.48),(.15,.15,.92),W1,.04) for x in (-.46,.46) for y in (-.40,.40)]; [box((x,.42,1.60),(.15,.13,1.16),W1,.05) for x in (-.47,.47)]; box((0,.42,1.88),(1.16,.12,.52),W1,.09); box((0,.42,1.35),(.9,.09,.14),W1,.04); box((0,-.02,1.09),(.94,.84,.12),RED,.06); face(1.93,.2,.08,k=.75)
        elif n=="door": W1=G("#9a5a2c","#c07a40"); F1=G("#fff0d8"); box((0,.08,1.2),(1.42,.16,2.32),F1,.05); box((0,-.03,1.17),(1.14,.14,2.12),W1,.04); [box((0,-.10,z),(.82,.07,h),G("#b06c36","#d68f52"),.05) for z,h in ((1.68,.72),(.62,.72))]; ball((.44,-.19,1.15),(.09,)*3,YE,seg=24); box((0,-.10,.02),(1.7,.5,.08),G("#d1443a"),.03); face(1.72,.18,.08,k=.8)
        elif n=="book": BK=G("#d1303c","#f0555a"); [box((s*.62,0,1.05),(1.22,.10,1.55),BK,.05,(0,0,s*rad(-14))) for s in (-1,1)]; [box((s*.59,-.12,1.06),(1.12,.14,1.42),WH,.05,(0,0,s*rad(-14))) for s in (-1,1)]; cyl((0,.10,1.05),.09,1.55,BK); [box((.60,-.24+.0,1.52-q*.17),(.76,.03,.05),mat("tx","#9db2cc",rough=.6),.01,(0,0,rad(-14))) for q in range(6)]; ball((-.60,-.24,1.30),(.28,.05,.28),YE); slab([(-.95,.62),(-.25,.62),(-.45,.98),(-.60,.80),(-.75,1.02)],-.25,-.18,GRN,.01)
        elif n=="cup": m=G("#22a7c9","#6fdcf0"); lathe([(0,.40),(.50,.40),(.56,.52),(.68,1.60),(.64,1.64),(.58,1.60),(.5,1.45),(0,1.42)],m); cyl((0,0,1.47),.60,.04,G("#8a4a22"),w=.01); tube([(.58,0,1.38),(1.02,0,1.32),(1.0,0,.84),(.54,0,.76)],.085,m); face(1.05); [tube([(x,0,1.75),(x+.08,0,1.92),(x-.05,0,2.08),(x+.04,0,2.24)],.045,WH,rads=[.4,1,1,.2]) for x in (-.2,.16)]
        elif n=="butterfly":
            for s in (-1,1): ball((s*.68,.10,1.52),(.60,.09,.55),G("#ff8a1f","#ffc02e"),(0,s*-.5,0)); ball((s*.55,.10,.78),(.44,.08,.40),G("#ff5f9c","#ff9cc6"),(0,s*.5,0)); ball((s*.80,.03,1.60),(.27,.06,.25),YE); ball((s*.58,.03,.76),(.18,.05,.17),WH); tube([(s*.08,-.05,1.88),(s*.18,-.1,2.18),(s*.38,-.12,2.30)],.03,DK); ball((s*.40,-.12,2.31),(.065,)*3,DK,seg=16)
            lathe([(0,.40),(.14,.55),(.20,.9),(.17,1.3),(0,1.35)],G("#6a3fb0")); ball((0,-.06,1.60),(.38,.34,.36),G("#7f52cc","#a87ff0")); face(1.62,.15,.075,k=.65)
        elif n=="snail":
            ball((.05,0,.26),(1.05,.34,.20),G("#e9c06a","#ffe3a0")); tube([(-.70,0,.30),(-.88,0,.72),(-.86,0,1.10)],.26,G("#e9c06a","#ffe3a0"),rads=[1.1,.95,1]); ball((-.86,-.02,1.18),(.40,.36,.36),G("#e9c06a","#ffe3a0")); [tube([(-.86+s*.16,0,1.48),(-.86+s*.26,-.04,1.84)],.04,LIMB) for s in (-1,1)]; [ball((-.86+s*.27,-.04,1.88),(.085,)*3,LIMB,seg=20) for s in (-1,1)]
            SHL=G("#d9622a","#ff9a55"); ball((.32,.02,.98),(.76,.42,.74),SHL); tube([(.32+math.cos(t)*(.62-t*.040),-.40-.012*t,.98+math.sin(t)*(.60-t*.040)) for t in [i*.45 for i in range(33)]],.055,G("#ffd59a"),rads=[.5]+[1]*31+[.5]); face(1.20,.15,.075,-.86,k=.7)
        elif n=="ant":
            m=G("#8a2f1a","#c8512e"); ball((.78,0,.80),(.52,.42,.44),m); ball((.10,0,.74),(.30,.27,.27),m); ball((-.62,-.02,1.0),(.52,.46,.48),m); [tube([(-.62+s*.18,0,1.42),(-.62+s*.30,-.05,1.78),(-.62+s*.55,-.1,1.92)],.035,DK) for s in (-1,1)]; [ball((-.62+s*.56,-.1,1.93),(.065,)*3,DK,seg=16) for s in (-1,1)]
            [tube([(x,y*.15,.64),(x+dx*.6,y*.45,.62),(x+dx,y*.55,.08)],.05,DK) for x,dx in ((-.08,-.32),(.12,.04),(.30,.40)) for y in (-1,1)]; face(1.04,.20,.095,-.62,k=.8)
        elif n=="bread":
            C=G("#b8692a","#dc9044",r=.6,coat=.1); I=G("#ffdf9f","#ffefc8",r=.7,coat=0); P=[(-.72,.42),(.72,.42),(.74,1.20),(.92,1.42),(.88,1.72),(.62,1.92),(.2,1.98),(-.2,1.98),(-.62,1.92),(-.88,1.72),(-.92,1.42),(-.74,1.20)]; slab(P,-.20,.22,C,.13); slab([(x*.86,1.2+(z-1.2)*.86) for x,z in P],-.25,.0,I,.10); face(1.25,.25); limbs(1.05,.72,.42)
        elif n=="rice":
            m=G("#d1343c","#f0605a"); lathe([(0,.34),(.36,.34),(.40,.46),(.78,.80),(.98,1.22),(.94,1.25),(.8,1.15),(0,1.1)],m); ball((0,0,1.22),(.88,.84,.56),WH); 
            for i in range(110): z=(i+.5)/110; t=i*2.39996; r=math.sqrt(1-z*z); ball((math.cos(t)*r*.88,math.sin(t)*r*.84,1.22+z*.56),(.075,.075,.05),WH,(t,z*3,0),10)
            face(.88,.22,.09,k=.75); [tube([(.55+q*.14,-.1,1.55),(1.15+q*.14,.15,2.25)],.035,STEM) for q in (0,1)]
        elif n=="ice cream":
            lathe([(0,.10),(.10,.14),(.52,1.10),(.50,1.14),(0,1.14)],G("#d98a3a","#f5b566",r=.6)); [line([(d*(-.40+j*.1)+0,z0+j*.10) for j in range(9) if abs(d*(-.40+j*.1))<.05+(z0+j*.10-.14)*.40],.014,G("#b06a24")) if sum(abs(d*(-.40+j*.1))<.05+(z0+j*.10-.14)*.40 for j in range(9))>1 else None for d in (-1,1) for z0 in (.05,.25,.45)]
            ball((0,0,1.42),(.62,.58,.52),G("#ff8fb5","#ffb5ce")); [ball((math.cos(t)*.50,math.sin(t)*.48,1.14),(.15,.14,.11+.05*(i%2)),G("#ff8fb5","#ffb5ce"),seg=20) for i,t in [(i,i/12*math.tau) for i in range(12)]]; ball((0,0,1.98),(.46,.44,.42),G("#fff0c8","#fffaf0")); ball((.02,0,2.44),(.13,)*3,RED,seg=24); face(1.46,.22,.09,k=.85)
        elif n=="water": m=G("#1f8ff0","#8fdcff",r=.08,coat=1); lathe([(0,.36),(.42,.42),(.76,.88),(.66,1.32),(.34,1.80),(.10,2.20),(0,2.30)],m); ball((-.40,-.45,1.35),(.09,.05,.20),SHN,(0,.45,0),20); face(1.02); limbs(.95,.74,.4)
        elif n=="juice": box((0,0,1.05),(1.12,.80,1.42),G("#ff8a1f","#ffb23a"),.08); box((0,-.02,.62),(1.15,.83,.42),GRN,.05); ball((.0,-.42,.62),(.17,.06,.17),YE); box((0,0,1.80),(1.12,.80,.08),WH,.03); tube([(.22,0,1.80),(.22,0,2.20),(.36,0,2.36),(.62,0,2.42)],.055,WH); [ball((.22,-.0,z),(.062,.062,.03),RED,seg=16) for z in (1.92,2.08)]; face(1.32,.24); limbs(1.05,.55,.4)
        elif n=="balloon": lathe([(0,.86),(.10,.90),(.46,1.15),(.72,1.65),(.62,2.10),(.30,2.36),(0,2.40)],G("#e0202e","#ff5555",r=.1,coat=1)); lathe([(.13,.76),(.05,.86),(0,.90)],RED); tube([(0,0,.8),(.10,0,.55),(-.08,0,.30),(.06,0,.02)],.02,WH); ball((-.36,-.48,2.0),(.08,.04,.17),SHN,(0,.5,0),20); face(1.68)
        elif n=="kite":
            Q=[((0,1.5),(-.72,1.5),(0,.55),RED),((0,1.5),(0,.55),(.72,1.5),YE),((0,1.5),(0,2.35),(-.72,1.5),BL),((0,1.5),(.72,1.5),(0,2.35),GRN)]; [slab(list(q[:3]),-.05,.05,q[3],.015) for q in Q]; tube([(0,-.07,2.33),(0,-.07,.57)],.025,STEM); tube([(-.70,-.07,1.5),(.70,-.07,1.5)],.025,STEM); tube([(0,0,.55),(.22,0,.32),(-.12,0,.12),(.18,0,-.12)],.022,DK)
            [ball((x+s*.10,-.03,z),(.11,.04,.07),m,(0,s*.4,0),20) for x,z,m in ((.16,.36,RED),(-.06,.14,BL),(.16,-.10,YE)) for s in (-1,1)]; [ball((s*.20,-.09,1.62),(.08,.04,.10),BLK,seg=24) for s in (-1,1)]; [ball((s*.20+.03,-.125,1.66),(.025,.012,.028),SHN,seg=10) for s in (-1,1)]; tube([(-.10,-.09,1.36),(0,-.10,1.30),(.10,-.09,1.36)],.02,LIP)
        elif n=="drum":
            cyl((0,0,.90),.88,.95,RED,w=.03); [cyl((0,0,z),.93,.15,YE,w=.05) for z in (.44,1.36)]; cyl((0,0,1.42),.85,.10,WH,w=.03); face(.95); 
            for i in range(12): t=i/12*math.tau; t2=t+math.tau/24; [tube([(math.cos(a)*.90,math.sin(a)*.90,z1),(math.cos(b)*.90,math.sin(b)*.90,z2)],.022,WH) for a,b,z1,z2 in ((t,t2,.52,1.28),(t2,t+math.tau/12,1.28,.52)) if not (math.sin((a+b)/2)<-.80)]
            for s in (-1,1): tube([(s*.10,-.1,1.55),(s*.80,-.2,2.15)],.05,STEM); ball((s*.08,-.1,1.55),(.11,)*3,STEM,seg=24)
        elif n=="robot":
            m=G("#5fa8d6","#a8dcf5"); box((0,0,.78),(.95,.62,.72),m,.12); box((0,0,1.60),(1.25,.80,.86),m,.18); box((0,-.40,1.60),(1.0,.06,.62),G("#22304a"),.08); [ball((s*.24,-.45,1.66),(.12,.04,.14),mat("ey","#7dffe8",emit=1.6),seg=24) for s in (-1,1)]; tube([(-.13,-.45,1.43),(0,-.45,1.38),(.13,-.45,1.43)],.025,mat("ey2","#7dffe8",emit=1.6)); tube([(0,0,2.0),(0,0,2.28)],.035,DK); ball((0,0,2.34),(.11,)*3,RED,seg=24); [cyl((s*.68,0,1.60),.17,.14,YE,"x") for s in (-1,1)]; [ball((x,-.32,.82),(.075,.04,.075),c,seg=20) for x,c in ((-.24,RED),(0,YE),(.24,GRN))]
            for s in (-1,1): tube([(s*.48,0,.96),(s*.80,-.08,.80),(s*.92,-.2,.98 if s>0 else .58)],.09,DK); ball((s*.94,-.22,1.04 if s>0 else .52),(.15,)*3,YE,seg=24); cyl((s*.25,0,.34),.10,.26,DK); box((s*.25,-.06,.12),(.36,.52,.20),m,.08)
        # ---- 貼紙簿 ----
        elif n in("crown","diamond","medal","crystal ball","gift","boxing glove","football","basketball","guitar","trumpet","paint","trophy"):
            GO=mat("go","#ffb71c",rough=.16,coat=1,col2="#ffe25a",z0=.3,z1=2.2); PU=G("#7a35d0","#b07af5"); star5=lambda x,z,r,y0,y1,m:slab([(x+math.sin(-i*math.pi/5)*(r if i%2==0 else r*.46),z+math.cos(i*math.pi/5)*(r if i%2==0 else r*.46)) for i in range(10)],y0,y1,m,.02)
            if n=="crown":
                cyl((0,0,.72),.92,.62,GO,w=.08); [tube([(math.cos(t)*.86,math.sin(t)*.86,.95),(math.cos(t)*.93,math.sin(t)*.93,1.35),(math.cos(t)*1.0,math.sin(t)*1.0,1.75)],.30,GO,rads=[1.05,.62,.12]) for t in [i/8*math.tau+.393 for i in range(8)]]; [ball((math.cos(t)*1.0,math.sin(t)*1.0,1.80),(.12,)*3,(RED,BL,GRN,YE)[i%4],seg=24) for i,t in [(i,i/8*math.tau+.393) for i in range(8)]]
                ball((0,0,1.0),(.82,.82,.55),mat("vl","#c22038",rough=.7)); [tube([(math.cos(t)*.93,math.sin(t)*.93,z) for t in [i/40*math.tau for i in range(40)]],.055,YE,True) for z in (.45,1.0)]; face(.76,.24,.10); [ball((s*.72,-.60,.72),(.10,.07,.12),BL if s<0 else GRN,seg=24) for s in (-1,1)]
            elif n=="diamond":
                R=[[(math.cos(t)*r,math.sin(t)*r,z) for t in [(i+o)/8*math.tau for i in range(8)]] for r,z,o in ((.62,1.85,.5),(1.05,1.42,0))]; v=R[0]+R[1]+[(0,0,.25)]; f=[tuple(range(8))]+[(8+i,8+(i+1)%8,i) for i in range(8)]+[(i,8+(i+1)%8,(i+1)%8) for i in range(8)]+[(8+(i+1)%8,8+i,16) for i in range(8)]
                bv(mesh("dm",v,f,G("#2fb4f5","#b5f0ff",r=.05,coat=1)),.025); face(1.12,.20,.10,k=.85); [star5(x,z,r,-1.0,-.96,mat("spk","#ffffff",emit=1.3)) for x,z,r in ((-.95,1.95,.16),(.98,.75,.13))]
            elif n=="medal": [slab([(s*.10,1.35),(s*.52,2.5),(s*.98,2.4),(s*.50,1.25)][::s],-.04,.06,RED if s<0 else BL,.02) for s in (-1,1)]; cyl((0,0,.88),.80,.22,GO,"y",w=.06); cyl((0,-.10,.88),.62,.06,YE,"y",w=.02); face(.94,.22,.10); star5(0,1.40,.20,-.20,-.10,WH)
            elif n=="crystal ball": ball((0,0,1.28),(.88,.88,.88),G("#6f3fe0","#d9b8ff",z0=.4,z1=2.1,r=.04,coat=1),seg=96); lathe([(0,.10),(.78,.12),(.80,.24),(.55,.40),(.62,.58),(.50,.62)],GO); ball((-.40,-.66,1.72),(.15,.05,.09),SHN,(0,-.6,0),24); [star5(x,z,r,-.92,-.60,YE) for x,z,r in ((.46,1.72,.14),(-.62,1.10,.09))]; face(1.24,.26,.11)
            elif n=="gift":
                m=G("#ff4f8b","#ff86b0"); box((0,0,.72),(1.62,1.40,1.20),m,.08); box((0,0,1.42),(1.82,1.58,.34),m,.08); box((0,0,.74),(.34,1.45,1.24),YE,.03); box((0,0,1.43),(.36,1.63,.37),YE,.03); [tube([(0,0,1.66),(s*.34,-.05,2.12),(s*.80,-.05,2.16),(s*.74,-.05,1.80),(0,0,1.66)],.12,YE,rads=[.7,1.1,1.3,1.1,.7]) for s in (-1,1)]; ball((0,-.05,1.72),(.18,.17,.16),YE)
                [ball((x,-.70,z),(.09,.03,.09),WH,seg=20) for x,z in ((-.62,.30),(.62,.30),(-.62,1.05),(.62,1.05))]; face(.78,.27,.11)
            elif n=="boxing glove": m=G("#d81e2c","#ff4b4b",r=.14,coat=1); ball((.05,0,1.50),(.82,.62,.72),m); ball((.05,0,1.05),(.66,.52,.52),m); ball((-.66,-.22,1.18),(.26,.28,.44),m,(0,.35,0)); cyl((.05,0,.48),.52,.52,WH,w=.08); cyl((.05,0,.56),.54,.16,RED,w=.03); face(1.52,.25,.11,.10)
            elif n=="football":
                g=(1+5**.5)/2; V=[Vector(p).normalized() for a in (-1,1) for b in (-g,g) for p in ((0,a,b),(a,b,0),(b,0,a))]; h=(V[0]+next(p+q for p in V for q in V if p.dot(V[0])>.4 and q.dot(V[0])>.4 and .4<p.dot(q)<.5 and p!=V[0] and q!=V[0])).normalized(); Q=h.rotation_difference(Vector((0,-1,.03))); V=[Q@p for p in V]; C=Vector((0,0,1)); BK=mat("bk","#23232b",rough=.25,coat=.6); nb=lambda p:[q for q in V if .4<p.dot(q)<.5]
                ball(C,(1,1,1),WH,seg=96)
                for p in V:
                    a=p.orthogonal().normalized(); b=p.cross(a); cs=sorted([(2*p+q)/3 for q in nb(p)],key=lambda c:math.atan2(c.dot(b),c.dot(a))); vv=[p*1.006]; ff=[]; N=8
                    for k in range(1,N+1): vv+=[(p*(1-k/N)+(cs[i//N]*(1-(i%N)/N)+cs[(i//N+1)%5]*((i%N)/N))*(k/N)).normalized()*1.006 for i in range(5*N)]
                    M_=5*N; ff=[(0,1+i,1+(i+1)%M_) for i in range(M_)]+[(1+(k-1)*M_+i,1+k*M_+i,1+k*M_+(i+1)%M_,1+(k-1)*M_+(i+1)%M_) for k in range(1,N) for i in range(M_)]; mesh("pt",[C+q for q in vv],ff,BK)
                    for q in nb(p):
                        if V.index(q)>V.index(p): tube([C+(p*(1-t)+q*t).normalized()*1.0 for t in (1/3,.42,.5,.58,2/3)],.014,BK)
                face(1.02,.17,.095,k=.62)
            elif n=="basketball":
                C=Vector((0,0,1)); ball(C,(1,1,1),G("#e8641a","#ff9440",r=.45,coat=.3),seg=96); T_=[i/48*math.tau for i in range(48)]; BK=mat("bk","#3a2018",rough=.6); [tube([C+Vector((s*.70,math.cos(t)*.717,math.sin(t)*.717)) for t in T_],.028,BK,True) for s in (-1,1)]; tube([C+Vector((math.cos(t),math.sin(t)*math.cos(.72),-math.sin(t)*math.sin(.72))) for t in T_],.028,BK,True); tube([C+Vector((math.cos(t),math.sin(t)*math.cos(-.85),math.sin(t)*math.sin(.85))) for t in T_],.028,BK,True); face(1.06,.24,.115)
            elif n=="guitar":
                W1=G("#e0702a","#ffab52"); [ball((0,0,z),(r,.20,q),W1) for z,r,q in ((.62,.78,.62),(1.28,.58,.46),(.95,.56,.4))]; ball((0,-.13,1.30),(.23,.09,.23),DK); box((0,-.10,2.05),(.20,.12,1.15),G("#7a4322"),.03); box((0,-.10,2.76),(.36,.12,.40),W1,.05); [ball((s*.24,-.10,z),(.07,.06,.06),WH,seg=16) for s in (-1,1) for z in (2.66,2.86)]; box((0,-.21,.97),(.46,.06,.08),G("#7a4322"),.02); [tube([(x,-.25,.97),(x,-.20,1.5),(x,-.175,2.6)],.010,WH) for x in (-.06,0,.06)]; face(.62,.25,.10)
            elif n=="trumpet":
                tube([(-1.25,0,1.35),(-.6,0,1.35),(.3,0,1.35),(.70,0,1.35),(.95,0,1.35),(1.10,0,1.35)],.10,GO,rads=[.9,1,1,1.7,3.2,5.6]); ball((1.13,0,1.35),(.06,.50,.50),mat("in","#b86a10",rough=.4)); tube([(math.cos(t)*0+x,0,z) for t,x,z in ((0,.35,1.32),(0,.62,1.12),(0,.62,.88),(0,.35,.72),(0,-.55,.72),(0,-.82,.88),(0,-.82,1.12),(0,-.55,1.33))],.085,GO); [(cyl((x,-.02,1.05),.115,.82,GO,w=.03),cyl((x,-.02,1.56),.045,.24,WH,w=.01),ball((x,-.02,1.70),(.10,.10,.05),c,seg=24)) for x,c in ((-.38,RED),(-.10,BL),(.18,GRN))]; cyl((-1.28,0,1.35),.13,.12,WH,"x",r2=.09)
                [tube([(1.45,-.1,z),(1.70,-.1,z+d)],.04,RED) for z,d in ((1.62,.16),(1.35,0),(1.08,-.16))]
            elif n=="paint":
                W1=G("#d9954f","#f2c083"); slab([(math.cos(t)*(1.08+.07*math.sin(2*t)),1.0+math.sin(t)*(.80+.05*math.cos(3*t))) for t in [i/48*math.tau for i in range(48)]],-.10,.10,W1,.07); ball((.66,-.09,.62),(.17,.06,.14),DK); [ball((x,-.13,z),(.19,.10,.17),G(*c),seg=32) for x,z,c in ((-.76,1.12,COLS["red"]),(-.48,1.50,COLS["yellow"]),(0,1.62,COLS["green"]),(.48,1.50,COLS["blue"]),(.78,1.14,COLS["pink"]))]; face(1.02,.24,.10)
                tube([(-1.0,-.35,.10),(-.62,-.35,.42)],.05,STEM); tube([(-.62,-.35,.42),(-.50,-.35,.52)],.07,WH); tube([(-.50,-.35,.52),(-.36,-.35,.64),(-.26,-.35,.76)],.09,PU,rads=[.9,1.1,.15])
            else:
                lathe([(0,.10),(.58,.10),(.60,.34),(.44,.40),(0,.42)],G("#8a4a22","#b06a34")); lathe([(.40,.40),(.16,.56),(.12,.78),(.42,.98),(.72,1.40),(.80,2.05),(.74,2.08),(.6,1.95),(0,1.9)],GO); [tube([(s*.74,0,1.88),(s*1.10,0,1.85),(s*1.10,0,1.45),(s*.62,0,1.22)],.085,GO) for s in (-1,1)]; tube([(math.cos(t)*.79,math.sin(t)*.79,2.05) for t in [i/32*math.tau for i in range(32)]],.05,YE,True); face(1.62,.25,.105); star5(0,.25,.13,-.64,-.50,YE)
        elif n in("magic wand","spell book","brush","crayon","ink","eraser","ruler","school bag"):   # 寫字魔法師貼紙
            GO=mat("go","#ffb71c",rough=.16,coat=1,col2="#ffe25a",z0=.3,z1=2.4); PU=G("#6a2fd0","#a873f5"); star5=lambda x,z,r,y0,y1,m,w=.02,k=.5:slab([(x+math.sin(-i*math.pi/5)*(r if i%2==0 else r*k),z+math.cos(i*math.pi/5)*(r if i%2==0 else r*k)) for i in range(10)],y0,y1,m,w); upd=bpy.context.view_layer.update
            if n=="magic wand":
                D_=Vector((-.42,0,-.91)); C_=Vector((.18,0,1.78)); at=lambda t:tuple(C_+D_*t); tube([at(.3),at(2.0)],.115,PU); [tube([at(t),at(t+.12)],.16,GO) for t in (.80,1.84)]; ball(at(2.02),(.17,)*3,GO,seg=32)
                star5(.18,1.78,.98,-.24,.20,GO,.12,.56); upd(); face(1.80,.25,.11,.18); [star5(x,z,r,-.3,-.2,m,.02,.42) for x,z,r,m in ((-1.02,1.55,.20,YE),(1.02,.86,.24,mat("pk","#ff7fb6",rough=.3)),(-.80,2.42,.15,mat("bb","#5cc4ff",rough=.3)),(.62,.42,.13,YE))]
            elif n=="spell book":
                [box((0,y,1.15),(1.62,.13,2.06),PU,.06) for y in (-.27,.27)]; box((-.78,0,1.15),(.16,.62,2.06),PU,.07); box((.03,0,1.15),(1.46,.42,1.90),mat("pg","#fff4d6",rough=.6),.02)
                [slab([(x*.80+.0,z),(x*.80-x*.36,z),(x*.80,z-q*.36)][::(1 if x*q<0 else -1)],-.37,-.30,GO,.015) for x,z,q in ((-1,2.17,1),(1,2.17,1),(-1,.13,-1),(1,.13,-1))]
                star5(0,1.72,.30,-.42,-.32,GO,.02); [star5(x,z,.10,-.37,-.32,YE,.01) for x,z in ((-.48,1.60),(.48,1.60))]; box((.80,0,1.05),(.16,.76,.30),GO,.05); upd(); face(1.08,.26,.115); tube([(.25,.0,.24),(.27,-.05,-.02),(.20,-.07,-.22)],.07,RED)
            elif n=="brush":
                BA=G("#c98a3c","#f0c77c",.8,2.6); lathe([(0,1.12),(.40,1.12),(.40,2.36),(.34,2.46),(0,2.48)],BA); [tube([(math.cos(t)*.405,math.sin(t)*.405,z) for t in [i/32*math.tau for i in range(32)]],.032,mat("bd","#a56a28",rough=.5),True) for z in (2.02,)]
                lathe([(0,.94),(.44,.96),(.48,1.07),(.44,1.20),(0,1.22)],mat("cl","#c22038",rough=.3,coat=.6)); lathe([(0,.44),(.34,.52),(.52,.76),(.43,1.00),(0,1.02)],mat("hr","#fff6e6",rough=.7)); lathe([(0,.02),(.07,.12),(.20,.32),(.375,.56),(.36,.59),(0,.59)],mat("ik","#2a2350",rough=.12,coat=1)); tube([(0,0,2.46),(-.15,0,2.70),(0,0,2.86),(.15,0,2.70),(0,0,2.46)],.04,RED)
                upd(); face(1.62,.17,.09,k=.8); limbs(1.36,.38,.4,foot=0)
            elif n=="crayon":
                m=G("#ff4f6e","#ff8f7a",.3,2.6); lathe([(0,.12),(.42,.12),(.44,.18),(.44,1.95),(.42,2.0),(0,2.0)],m); lathe([(0,1.96),(.34,1.98),(.34,2.10),(.15,2.52),(.11,2.60),(0,2.62)],m); lathe([(.45,.42),(.475,.46),(.475,1.70),(.45,1.74)],mat("wr","#fff0c9",rough=.55)); [tube([(math.cos(t)*.48,math.sin(t)*.48,z+.05*math.sin(t*6)) for t in [i/72*math.tau for i in range(72)]],.035,m,True) for z in (.62,1.55)]
                upd(); face(1.14,.18,.09,k=.8); limbs(.95,.46,.12,.2)
            elif n=="ink":
                lathe([(0,.10),(.72,.10),(.86,.24),(.88,.62),(.80,1.05),(.52,1.28),(.34,1.36),(.34,1.56),(0,1.56)],mat("gl","#1f3fae",rough=.05,coat=1,col2="#5c8cff",z0=.1,z1=1.6)); lathe([(.36,1.46),(.44,1.50),(.44,1.62),(.36,1.68),(0,1.68)],GO); upd(); dome(0,.66,.60,.40,mat("lb","#fff6dc",rough=.6),.06); upd(); face(.72,.23,.10,k=.85)
                qp=[(.05,.10,1.60),(.22,.10,2.05),(.52,.12,2.52),(.98,.14,2.92)]; tube(qp,.035,WH); v=[];f=[]; N=14
                for i in range(N+1):
                    t=i/N; p=Vector((.17+.85*t,.11,1.95+1.02*t-.12*t*t)); q=.27*math.sin(math.pi*min(1,.12+t*.90))**.7*(1+.10*(i%2)); d_=Vector((-.75,0,.66)); v+=[p+d_*q,p+Vector((0,-.05,0)),p-d_*q]
                for i in range(N): f+=[(3*i,3*i+1,3*i+4,3*i+3),(3*i+1,3*i+2,3*i+5,3*i+4)]
                o=mesh("ft",v,f,mat("fe","#ff7fb6",rough=.5,col2="#ffd0e6",z0=1.9,z1=3.0),1); q=o.modifiers.new("t","SOLIDIFY"); q.thickness=.05
            elif n=="eraser":
                box((0,0,1.62),(1.26,.62,1.10),G("#ff8fb4","#ffc4d8",1,2.2),.14); box((0,0,.86),(1.32,.68,1.10),G("#2f7be8","#5aa4ff",.3,1.4),.05); [box((0,0,z),(1.335,.695,.10),WH,.02) for z in (.52,1.20)]; upd(); face(1.72,.25,.11,k=.95); limbs(.92,.66,.34,.3)
                [ball((x,-.55,z),(r_,)*3,G("#ff9dbf"),seg=16) for x,z,r_ in ((.98,.08,.07),(1.14,.05,.05),(-1.02,.06,.06))]
            elif n=="ruler":
                box((0,0,1.45),(.98,.20,2.80),G("#ffc21f","#ffe25a",.1,2.8),.06); K_=mat("tk","#8a4b00",rough=.5); [box((-.49+(.30 if i%4==0 else .17)/2+.02,-.105,.32+i*.142),(.30 if i%4==0 else .17,.02,.034),K_,.004) for i in range(17)]; cyl((.18,-.0,2.58),.12,.22,mat("ho","#a86200",rough=.5),"y",w=.01)
                upd(); face(1.42,.17,.09,.14,k=.8); limbs(1.12,.48,.10,.22)
            else:
                R1=G("#e8343f","#ff6f5e",.2,2.3); R2=G("#c9202f","#e8434a",.2,1.4); box((0,0,1.14),(1.62,.78,1.96),R1,.30); box((0,-.10,1.72),(1.68,.78,.86),R2,.26); box((0,-.46,.66),(1.18,.32,.74),R1,.13); box((0,-.62,.86),(1.20,.06,.10),YE,.02); [box((s*.50,-.52,1.22),(.16,.08,.42),YE,.03) for s in (-1,1)]
                tube([(-.26,.05,2.08),(-.22,.05,2.40),(.22,.05,2.40),(.26,.05,2.08)],.075,R2); [tube([(s*.72,.30,1.90),(s*1.06,.20,1.50),(s*1.02,.20,.80),(s*.74,.28,.36)],.12,BL) for s in (-1,1)]; star5(0,.50,.17,-.68,-.60,YE); upd(); face(1.76,.27,.115)
        elif n in("planet","alien","satellite","telescope","comet","earth","space helmet","moon car"):   # 拼音小火箭貼紙
            GO=mat("go","#ffb71c",rough=.16,coat=1,col2="#ffe25a",z0=.3,z1=2.4); SV=mat("sv","#b9c4d8",rough=.22,coat=.8,col2="#f4f8ff",z0=.2,z1=2.4); upd=bpy.context.view_layer.update; hoop=lambda p,r_,w_,m,ax="z",N=48:tube([tuple(Vector(p)+(Vector((math.cos(t)*r_,math.sin(t)*r_,0)) if ax=="z" else Vector((math.cos(t)*r_,0,math.sin(t)*r_)))) for t in [i/N*math.tau for i in range(N)]],w_,m,True)
            if n=="planet":
                ball((0,0,1.3),(.84,)*3,G("#8a3fe0","#ff9ad0",.5,2.1),seg=64); upd(); [dome(x,z,ru,rv,G("#ffc3e4","#ffe0f2"),.03) for x,z,ru,rv in ((-.36,1.86,.17,.09),(.44,1.78,.10,.06),(.50,.74,.12,.07))]; face(1.42,.27,.12)
                for a_,b_,m_ in ((1.00,1.14,mat("r1","#ffb52e",rough=.3,coat=.6)),(1.18,1.34,mat("r2","#ffe27a",rough=.3,coat=.6))):
                    v=[];f=[];N=96
                    for i in range(N):
                        t=i/N*math.tau
                        for r_ in (a_,b_): x,y=math.cos(t)*r_,math.sin(t)*r_; z=y*.30; v.append((x*.94-z*.0,y,1.12+z+x*.30))
                    for i in range(N): j=(i+1)%N; f.append((2*i,2*i+1,2*j+1,2*j))
                    o=mesh("ring",v,f,m_,1); q=o.modifiers.new("t","SOLIDIFY"); q.thickness=.05
            elif n=="alien":
                m=G("#35b34a","#a6f06a",.3,2.4); lathe([(0,.36),(.34,.38),(.44,.60),(.38,.92),(.26,1.10),(0,1.12)],mat("su","#6a3fe0",rough=.3,coat=.6,col2="#a583ff",z0=.3,z1=1.1)); hoop((0,0,1.04),.29,.07,GO); ball((0,0,1.68),(.86,.70,.68),m,seg=64)
                [(tube([(s*.34,0,2.22),(s*.46,0,2.50),(s*.62,-.02,2.68)],.05,m),ball((s*.64,-.02,2.74),(.13,)*3,mat("an","#ff7fb6",rough=.25,coat=.8),seg=32),ball((s*.88,0,1.66),(.13,.10,.20),m,seg=32)) for s in (-1,1)]
                upd(); dome(0,.70,.16,.15,YE,.05); face(1.74,.33,.17); limbs(.82,.40,.34,.2)
            elif n=="satellite":
                P_=mat("pn","#1f58d8",rough=.12,coat=1,col2="#4aa0ff",z0=.8,z1=1.8); box((0,0,1.25),(1.08,.80,1.20),GO,.16)
                for s in (-1,1):
                    tube([(s*.50,0,1.25),(s*.72,0,1.25)],.07,SV); box((s*1.09,0,1.25),(.80,.08,.98),SV,.04); [box((s*(.91+i*.36),-.045,1.25+(j-.5)*.45),(.32,.03,.40),P_,.015) for i in range(2) for j in range(2)]
                tube([(0,0,1.82),(0,0,2.02)],.06,SV); lathe([(0,2.00),(.22,2.03),(.46,2.16),(.60,2.36),(.55,2.37),(.40,2.22),(.18,2.12),(0,2.10)],WH); tube([(0,0,2.10),(0,0,2.46)],.03,SV); ball((0,0,2.50),(.09,)*3,RED,seg=24)
                tube([(0,0,.72),(0,0,.52)],.10,SV); ball((0,0,.48),(.14,.14,.09),RED,seg=24); upd(); face(1.34,.25,.125)
            elif n=="telescope":
                [tube([(0,0,1.28),p],.065,G("#8a5a2c","#c98a4a",0,1.3)) for p in ((-.62,-.25,.05),(.62,-.25,.05),(.05,.55,.05))]; ball((0,0,1.26),(.17,)*3,GO,seg=32)
                D_=Vector((.80,0,.60)); C_=Vector((0,-.05,1.66)); at=lambda t:tuple(C_+D_*t); tube([at(-.80),at(.62)],.36,G("#2458d8","#6fb0ff",1,2.3)); tube([at(.52),at(1.18)],.45,G("#2458d8","#6fb0ff",1,2.6)); tube([at(1.10),at(1.26)],.50,GO); tube([at(.44),at(.56)],.47,GO); tube([at(-.86),at(-.72)],.40,GO); tube([at(-1.14),at(-.84)],.21,SV); tube([at(-1.24),at(-1.12)],.26,mat("ey","#2a2350",rough=.3))
                upd(); face(1.70,.18,.10,-.06,k=.85); [slab([(x+math.sin(-i*math.pi/5)*(r_ if i%2==0 else r_*.45),z+math.cos(i*math.pi/5)*(r_ if i%2==0 else r_*.45)) for i in range(10)],-.2,-.1,YE,.02) for x,z,r_ in ((-.52,2.42,.24),(-1.02,2.02,.14),(.02,2.80,.15))]
            elif n=="comet":
                B_=Vector((-.45,0,.95)); D_=Vector((.76,0,.65)).normalized(); U_=Vector((-D_.z,0,D_.x)); q_=lambda t,u,y:tuple(B_+D_*t+U_*u+Vector((0,y,0)))
                for u,L_,w_,m,y in ((0,2.35,.62,mat("t1","#ff7a1c",rough=.4,col2="#ffb52e",z0=.8,z1=2.4),.22),(.42,1.75,.36,mat("t2","#ff4f6e",rough=.4,col2="#ff9ad0",z0=.8,z1=2.4),.16),(-.42,1.75,.36,mat("t2b","#ff4f6e",rough=.4,col2="#ff9ad0",z0=.8,z1=2.4),.16),(.18,1.90,.30,mat("t3","#ffe25a",rough=.4,col2="#fff6c0",z0=.8,z1=2.4),-.20),(-.20,1.55,.28,mat("t3b","#ffe25a",rough=.4,col2="#fff6c0",z0=.8,z1=2.4),-.20)): tube([q_(.05,u*.8,y),q_(L_*.35,u*1.05,y),q_(L_*.7,u*1.1,y),q_(L_,u*1.0,y)],w_,m,rads=[1,.9,.55,.06])
                ball(tuple(B_+Vector((0,-.12,0))),(.76,.74,.76),G("#3f9fe8","#b8f0ff",.2,1.7),seg=64); upd(); [dome(x,z,ru,ru*.85,G("#2f86d8","#7cc8ff",.2,1.7),.03) for x,z,ru in ((-.86,1.36,.12),(-.10,1.46,.10),(-.72,.42,.11),(-.02,.52,.08))]; face(1.02,.26,.125,-.47)
                [ball((x,-.1,z),(r_,)*3,YE,seg=16) for x,z,r_ in ((.55,.52,.09),(1.10,.98,.07),(-.35,2.10,.08),(.35,2.52,.06))]
            elif n=="earth":
                ball((0,0,1.32),(.88,)*3,G("#1f74e0","#63c4ff",.4,2.2),seg=64); upd(); g1=G("#3fae3a","#8fe05a",.5,2.2)
                [dome(x,z,ru,rv,g1,.035) for x,z,ru,rv in ((-.46,1.78,.24,.18),(-.62,1.60,.16,.16),(-.26,1.92,.20,.11),(-.70,1.28,.07,.12),(-.40,.78,.17,.16),(-.34,.62,.12,.13),(.48,1.86,.20,.13),(.66,1.66,.14,.17),(.32,1.98,.14,.08),(.56,.86,.20,.17),(.44,.70,.13,.11),(.70,1.0,.09,.12))]
                [ball((x,y,z),(r_,r_*.7,r_*.75),WH,seg=32) for x,y,z,r_ in ((.70,-.62,2.02,.17),(.90,-.55,1.98,.14),(.52,-.68,1.97,.13),(-.86,-.52,.70,.15),(-.68,-.62,.66,.13),(-1.02,-.40,.68,.11))]; face(1.36,.27,.125); limbs(1.12,.82,.38)
            elif n=="space helmet":
                ball((0,.06,1.42),(1.0,.92,.98),mat("hl","#dfe6f2",rough=.2,coat=.8,col2="#ffffff",z0=.4,z1=2.3),seg=64); lathe([(.62,.34),(.80,.34),(.84,.46),(.80,.60),(.62,.62)],BL); hoop((0,0,.62),.70,.06,GO)
                v=G("#3f8ff0","#bdeeff",.8,2.1,.06,1); ball((0,-.42,1.42),(.76,.60,.66),v,seg=64); tube([(math.cos(t)*.78,-.50-.10*abs(math.sin(t))+.10,1.42+math.sin(t)*.68) for t in [i/64*math.tau for i in range(64)]],.075,GO,True)
                [(cyl((s*1.0,.05,1.40),.27,.20,RED,"x"),cyl((s*1.11,.05,1.40),.15,.10,WH,"x")) for s in (-1,1)]; tube([(1.05,.05,1.60),(1.12,.05,2.30)],.035,SV); ball((1.12,.05,2.36),(.11,)*3,RED,seg=32)
                slab([(-.13,2.26),(.13,2.26),(.13,2.44),(-.13,2.44)][::-1],-.3,.4,RED,.05); upd(); face(1.46,.27,.12); dome(-.42,1.80,.13,.07,SHN,.01)
            else:
                W_=mat("ty","#3a3f55",rough=.6); [(cyl((x,y,.42),.42,.30,W_,"y",w=.08),cyl((x,y-.13,.42),.25,.12,SV,"y",w=.03),ball((x,y-.20,.42),(.09,.05,.09),YE,seg=24)) for x in (-.86,.86) for y in (.50,-.50)]
                box((0,0,.92),(2.30,.86,.62),G("#ff7a1c","#ffc13a",.6,1.3),.20); box((-.28,.10,1.42),(.66,.62,.14),BL,.05); box((-.58,.10,1.74),(.16,.62,.66),BL,.06); tube([(.30,0,1.18),(.48,0,1.56)],.05,SV); hoop((.48,0,1.58),.17,.04,W_)
                tube([(.92,.10,1.18),(.92,.10,1.98)],.05,SV); o=ball((.92,.0,2.16),(.42,.14,.42),WH,(0,0,0),48); ball((.92,-.10,2.16),(.32,.09,.32),mat("ds","#9fd4ff",rough=.3,coat=.6),seg=48); tube([(.92,-.1,2.16),(.92,-.34,2.16)],.03,SV); ball((.92,-.36,2.16),(.08,)*3,RED,seg=24)
                tube([(-1.02,.10,1.15),(-1.02,.10,2.42)],.035,SV); slab([(-1.0,2.40),(-.36,2.30),(-1.0,1.98)],.07,.13,RED,.01); ball((-1.02,.10,2.45),(.07,)*3,YE,seg=20); upd(); face(1.02,.24,.12,k=.95); [ball((1.12,s*.26,.98),(.09,.12,.12),YE,seg=24) for s in (-1,1)]
        elif n in("chick","thumb","bath","moth","chip","quiz"):   # 拼音小火箭 sh ch th qu
            upd=bpy.context.view_layer.update
            if n=="chick":
                m=G("#ffc21f","#ffe96a",.3,2.0); o_=mat("or","#ff8a1f",rough=.35,coat=.5); ball((0,0,.86),(.66,.60,.60),m,seg=64); ball((0,-.06,1.52),(.62,.56,.56),m,seg=64); [tube([(x*.3,-.05,2.02),(x,-.05,2.30)],.06,m,rads=[1,.35]) for x in (-.16,.02,.18)]
                [ball((s*.66,-.02,.94),(.16,.30,.30),m,(0,s*.5,0),32) for s in (-1,1)]; upd(); eyes(1.60,.24,.115); p=hit(0,1.42)[0]; ball(p+Vector((0,-.07,.02)),(.13,.17,.075),o_,seg=32); ball(p+Vector((0,-.05,-.06)),(.10,.12,.05),mat("o2","#e86f0c",rough=.35),seg=32); [dome(s*.40,1.42,.09,.055,BLU,.02) for s in (-1,1)]
                [(tube([(s*.22,-.04,.36),(s*.22,-.06,.10)],.045,o_),[tube([(s*.22,-.06,.08),(s*.22+q*.13,-.28,.05)],.045,o_) for q in (-1,0,1)]) for s in (-1,1)]
            elif n=="thumb":
                m=mat("sk","#ffb98c",rough=.45,sss=.08,col2="#ffd9b8",z0=.7,z1=2.3); box((0,.02,.40),(1.20,.86,.76),G("#2458d8","#5c9cff",0,.9),.20); box((0,.02,.82),(1.34,.98,.20),WH,.09); ball((-.02,.06,1.34),(.78,.52,.58),m,seg=64)
                [tube([(-.30,-.30,1.05+i*.20),(.18,-.52,1.05+i*.20),(.56,-.38,1.05+i*.20),(.66,-.06,1.05+i*.20)],.145,m) for i in range(4)]; tube([(-.42,-.10,1.36),(-.62,-.12,1.76),(-.62,-.12,2.06)],.27,m,rads=[1.15,1.08,1.0]); ball((-.62,-.12,2.10),(.285,.27,.27),m,seg=48); upd(); dome(-.60,2.16,.15,.17,mat("nl","#ffe9e4",rough=.12,coat=1),.035)
                face(.52,.24,.10,k=.8); [slab([(x+math.sin(-i*math.pi/5)*(r_ if i%2==0 else r_*.45),z+math.cos(i*math.pi/5)*(r_ if i%2==0 else r_*.45)) for i in range(10)],-.1,0,YE,.02) for x,z,r_ in ((.02,2.42,.20),(-1.14,2.30,.16),(.46,2.16,.13))]
            elif n=="bath":
                w_=mat("tb","#e6eef8",rough=.12,coat=1,col2="#ffffff",z0=.2,z1=1.2); v=[];f=[];N=64; pr=[(.0,.22),(.62,.24),(.84,.42),(.95,.80),(1.0,1.16),(1.07,1.20),(1.05,1.27),(.95,1.24),(.90,1.10),(.86,1.02),(0,1.02)]
                for r_,z in pr:
                    for i in range(N): t=i/N*math.tau; v.append((math.copysign(abs(math.cos(t))**.8,math.cos(t))*r_*1.45,math.copysign(abs(math.sin(t))**.8,math.sin(t))*r_*.80,z))
                for j in range(len(pr)-1):
                    for i in range(N): f.append((j*N+i,j*N+(i+1)%N,(j+1)*N+(i+1)%N,(j+1)*N+i))
                mesh("tub",v,f,w_,1); [ball((x,y,.14),(.14,.14,.16),YE,seg=24) for x in (-.9,.9) for y in (-.42,.42)]
                bb=mat("bb","#ffffff",rough=.12,coat=1,col2="#d6f0ff",z0=1,z1=2); [ball((random.uniform(-1.12,1.12),random.uniform(-.42,.45),1.16+random.uniform(0,.16)),(q,)*3,bb,seg=24) for q in [random.uniform(.14,.27) for _ in range(34)]]
                [ball((x,-.1,z),(r_,)*3,mat("b2","#8fd4ff",rough=.05,coat=1,col2="#e8f8ff",z0=1.6,z1=2.4),seg=24) for x,z,r_ in ((-.72,1.86,.13),(-.36,2.14,.09),(-1.02,2.10,.07),(.12,1.90,.08))]
                tube([(1.30,.0,1.20),(1.30,0,1.78),(1.12,0,1.92),(.94,0,1.84),(.92,0,1.70)],.075,mat("tp","#ffb71c",rough=.16,coat=1)); D=mat("dy","#ffd21f",rough=.3,coat=.6); ball((.30,-.18,1.50),(.26,.22,.18),D,seg=32); ball((.20,-.24,1.76),(.17,)*3,D,seg=32); ball((.10,-.42,1.74),(.08,.09,.04),mat("bk","#ff8a1f",rough=.3),seg=20); upd(); eyes(1.80,.07,.032,.17)
                face(.80,.25,.12)
            elif n=="moth":
                w1=G("#b98a5a","#f0d6a8",.6,2.4,.6,.1); w2=G("#9a6c44","#d8b07c",.4,1.6,.6,.1); bd=G("#e8cfa6","#fff3da",.5,2.2,.7,0); dk=mat("d_","#7a4a2a",rough=.6)
                for s_ in (-1,1):
                    P=[(.10,1.55),(.55,2.22),(1.25,2.42),(1.55,2.15),(1.42,1.62),(.95,1.22),(.15,1.10)]; slab([(s_*x,z) for x,z in (P[::-1] if s_>0 else P)],.02,.10,w1,.10); P=[(.12,1.25),(.95,1.28),(1.18,.90),(.92,.46),(.50,.42),(.12,.80)]; slab([(s_*x,z) for x,z in (P[::-1] if s_>0 else P)],.10,.18,w2,.09)
                    upd(); [(ball((s_*x,.0,z),(r_,.05,r_),dk,seg=32),ball((s_*x,-.04,z),(r_*.6,.04,r_*.6),YE,seg=32)) for x,z,r_ in ((1.05,1.92,.21),(.74,.86,.15))]; tube([(s_*.14,-.12,2.02),(s_*.24,-.14,2.36),(s_*.50,-.14,2.58)],.035,dk); [tube([(s_*(.20+t*.26),-.14,2.26+t*.27),(s_*(.36+t*.26),-.14,2.20+t*.27)],.022,dk) for t in (0,.33,.66,1)]
                lathe([(0,.42),(.17,.52),(.27,.85),(.30,1.20),(0,1.40)],bd); [tube([(math.cos(t)*r_,math.sin(t)*r_-.0,z) for t in [i/24*math.tau for i in range(24)]],.03,dk,True) for r_,z in ((.24,.76),(.285,.98))]; [ball((math.cos(t)*.26,-.05+math.sin(t)*.2,1.36),(.15,.15,.13),WH,seg=20) for t in [i/8*math.tau for i in range(8)]]; ball((0,-.08,1.74),(.42,.38,.38),bd,seg=64); upd(); face(1.78,.17,.09,k=.75)
            elif n=="chip":
                m=G("#ffd45a","#fff0a8",.6,2.1,.5,.15); v=[];f=[];N=22; ed=mat("ed","#e59a2c",rough=.5)
                P_=lambda r_,t:(math.cos(t)*r_*1.28,.42*(math.cos(t)*r_*1.28)**2-.50*(math.sin(t)*r_*.84)**2+.035*math.sin(math.cos(t)*r_*1.28*17),1.40+math.sin(t)*r_*.84+.10*math.cos(t)*r_)
                for j in range(N+1):
                    for i in range(96): v.append(P_(j/N,i/96*math.tau))
                for j in range(N):
                    for i in range(96): f.append((j*96+i,j*96+(i+1)%96,(j+1)*96+(i+1)%96,(j+1)*96+i)[::-1])
                o=mesh("chip",v,f,m,1); q=o.modifiers.new("t","SOLIDIFY"); q.thickness=.06; tube([P_(1.0,i/96*math.tau) for i in range(96)],.042,ed,True); upd(); face(1.48,.26,.12); limbs(1.10,1.04,.52,.24)
            else:
                box((0,0,1.36),(1.74,.26,1.90),G("#6a3fe0","#a583ff",.4,2.3),.20); box((0,-.12,1.36),(1.50,.08,1.66),mat("pp","#fffaf0",rough=.6),.10); Q_=mat("qm","#ff5f3a",rough=.25,coat=.8,col2="#ff9a4a",z0=.9,z1=2.1)
                tube([(-.30,-.24,1.74),(-.24,-.24,1.96),(0,-.24,2.06),(.25,-.24,1.96),(.29,-.24,1.72),(.14,-.24,1.54),(.01,-.24,1.42),(0,-.24,1.26)],.105,Q_); ball((0,-.24,1.03),(.125,)*3,Q_,seg=32)
                [ball((s*.52,-.18,.78),(.19,.08,.19),c_,seg=40) for s,c_ in ((-1,mat("gy","#35b34e",rough=.3,coat=.6)),(1,mat("rx","#e8343f",rough=.3,coat=.6)))]; tube([(-.61,-.28,.78),(-.55,-.28,.70),(-.42,-.28,.87)],.032,WH); [tube([(.52-.08,-.28,.78-q*.08),(.52+.08,-.28,.78+q*.08)],.032,WH) for q in (-1,1)]; limbs(1.10,.88,.44,.3)
        elif n in("hammer","spanner","screwdriver","toolbox","safety helmet","magnet","crane","factory"):   # 拼字工場貼紙
            upd=bpy.context.view_layer.update; SV=mat("sv","#a9b6cc",rough=.2,coat=.9,col2="#f2f6ff",z0=.2,z1=2.6); GO=G("#ff9a1f","#ffd23f",.2,2.6); arc=lambda cx,cz,r_,a,b,N=28:[(cx+math.cos(rad(a+(b-a)*i/N))*r_,cz+math.sin(rad(a+(b-a)*i/N))*r_) for i in range(N+1)]
            if n=="hammer":
                lathe([(0,.10),(.24,.12),(.29,.35),(.23,.80),(.20,1.30),(.22,1.75),(0,1.80)],G("#c47a35","#f0b56a",.1,1.8,.45,.2)); lathe([(.235,.22),(.31,.30),(.30,.52),(.255,.74),(.20,.76)],RED)
                box((.02,0,2.12),(1.02,.72,.78),SV,.16); cyl((-.64,0,2.12),.27,.34,SV,"x"); cyl((-.92,0,2.12),.40,.32,SV,"x",w=.07)
                for y in (-.20,.20): tube([(.45,y,2.18),(.82,y*1.1,2.22),(1.10,y*1.3,2.08),(1.28,y*1.5,1.80)],.19,SV,rads=[1.5,1.25,.9,.35])
                upd(); face(2.20,.24,.11); limbs(1.15,.18,.3,foot=0)
            elif n=="spanner":
                P=arc(0,2.02,.86,-68,58)+[(.33,2.66),(.33,2.18),(.18,2.03),(-.18,2.03),(-.33,2.18),(-.33,2.66)]+arc(0,2.02,.86,122,248)+arc(0,.55,.52,125,415)
                slab(P,-.20,.20,G("#2f7be8","#7cc0ff",.2,2.7,.2,.9),.09); cyl((0,-.17,.55),.27,.14,mat("ho","#1f3f8e",rough=.5),"y",w=.02); tube([(math.cos(t)*.29,-.21,.55+math.sin(t)*.29) for t in [i/40*math.tau for i in range(40)]],.055,WH,True); upd(); face(1.72,.30,.12); limbs(1.12,.26,.4,foot=0)
            elif n=="screwdriver":
                lathe([(0,.10),(.38,.12),(.54,.34),(.56,.75),(.50,1.15),(.56,1.36),(.40,1.52),(0,1.54)],RED); [tube([(math.cos(t)*.53,math.sin(t)*.53,.40),(math.cos(t)*.555,math.sin(t)*.555,.72),(math.cos(t)*.505,math.sin(t)*.505,1.10)],.05,YE,rads=[.6,1,.6]) for t in [rad(q) for q in (0,28,152,180)]]
                lathe([(0,1.44),(.30,1.48),(.27,1.62),(.18,1.70),(0,1.72)],YE); cyl((0,0,2.05),.13,.85,SV); slab([(-.13,2.40),(.13,2.40),(.23,2.62),(.19,2.90),(-.19,2.90),(-.23,2.62)],-.06,.06,SV,.03); upd(); face(.88,.23,.11); limbs(.72,.52,.3,foot=0)
            elif n=="toolbox":
                tube([(-.34,.1,1.7),(-.44,.1,2.40)],.09,G("#c47a35","#f0b56a")); box((-.44,.1,2.46),(.62,.26,.26),SV,.07); tube([(.50,.12,1.6),(.56,.12,2.22)],.10,SV); slab(arc(.58,2.42,.25,-230,50)+[(.68,2.42),(.48,2.42)],.02,.20,SV,.04)
                box((0,0,.84),(2.30,1.05,1.12),RED,.16); box((0,0,1.50),(2.40,1.14,.30),GO,.10); tube([(-.52,-.34,1.62),(-.52,-.34,1.98),(-.40,-.34,2.08),(.40,-.34,2.08),(.52,-.34,1.98),(.52,-.34,1.62)],.085,mat("hd","#3a3f63",rough=.45,coat=.4)); [box((x,-.58,1.34),(.22,.10,.34),SV,.04) for x in (-.80,.80)]; [box((x,0,.24),(.34,.9,.18),mat("ft","#3a3f63",rough=.5),.05) for x in (-.78,.78)]; upd(); face(.96,.30,.125)
            elif n=="safety helmet":
                m=G("#ffae12","#ffe04a",.6,2.3,.2,.9); lathe([(1.12,.78),(1.10,1.05),(1.02,1.45),(.80,1.86),(.45,2.12),(0,2.20)],m,yk=1.05); lathe([(0,.70),(1.10,.70),(1.30,.72),(1.36,.79),(1.28,.86),(1.08,.90),(0,.90)],m,front=1.30)
                [tube([(x_,-math.cos(t)*1.12*k_,.84+math.sin(t)*1.38*k_) for t in [rad(58+i*5.1) for i in range(21)]],.10,m) for x_,k_ in ((0,1.0),)]; [tube([(s*.42,-math.cos(t)*1.05,.86+math.sin(t)*1.24) for t in [rad(38+i*6.5) for i in range(17)]],.075,m) for s in (-1,1)]
                tube([(math.cos(t)*1.13,math.sin(t)*1.18,.98) for t in [i/64*math.tau for i in range(64)]],.055,WH,True); upd(); face(1.36,.30,.125)
            elif n=="magnet":
                P=[(x,0,z) for x,z in [(.78,.95),(.78,1.25)]+arc(0,1.50,.80,0,180,30)+[(-.78,1.25),(-.78,.95)]]; tube(P,.40,G("#d81e2c","#ff5a5a",.6,2.6,.2,.9)); [cyl((s*.78,0,.68),.405,.62,SV,w=.07) for s in (-1,1)]
                for s in (-1,1): slab([(s*x+s*.0,z) for x,z in ([(1.40,.98),(1.62,.72),(1.50,.72),(1.66,.42),(1.32,.78),(1.45,.78),(1.32,.98)][::-1 if s>0 else 1])],-.06,.06,YE,.02)
                [tube([(-.20+i*.0,-.1,.62-i*.20),(-.07,-.1,.72-i*.20),(.07,-.1,.62-i*.20),(.20,-.1,.72-i*.20)],.05,YE) for i in range(2)]; upd(); face(2.38,.25,.115,k=.9)
            elif n=="crane":
                DB=mat("db","#3a3f63",rough=.5,coat=.3); box((-.45,0,.16),(1.35,1.0,.32),DB,.10); [tube([(-.45+a*.24,b*.24,.3),(-.45+a*.24,b*.24,1.6)],.065,GO) for a in (-1,1) for b in (-1,1)]
                for i in range(3): z=.36+i*.42; [tube([(-.45-q*.24,-.25,z),(-.45+q*.24,-.25,z+.40)],.045,GO) for q in (-1,1)]
                box((-.45,0,1.95),(1.05,.86,.86),BL,.16); box((-.45,-.40,1.97),(.86,.12,.66),mat("wd","#fff8e2",rough=.3,coat=.5),.10)
                tube([(-1.35,0,2.52),(1.42,0,2.52)],.085,GO); tube([(-.45,0,2.98),(1.40,0,2.56)],.055,GO); tube([(-.45,0,2.98),(-1.30,0,2.56)],.055,GO); tube([(-.45,0,2.35),(-.45,0,2.98)],.09,GO); [tube([(x,0,2.52),(x+.16,0,2.98-(x+.61)*.227)],.04,GO) for x in (-.10,.25,.60)]; box((-1.22,0,2.36),(.46,.46,.42),DB,.08)
                tube([(1.0,0,2.5),(1.0,0,1.66)],.03,DB); ball((1.0,0,1.62),(.11,.11,.11),RED,seg=24); [tube([(1.0,0,1.60),(1.0+s*.30,0,1.28)],.028,DB) for s in (-1,1)]; box((1.0,0,.98),(.72,.60,.62),G("#ff5fa2","#ffa6cb",.6,1.3),.10); ball((1.0,-.31,1.0),(.17,.05,.17),WH,seg=32); upd(); face(2.06,.21,.10,x0=-.45,k=.9)
            else:
                W_=G("#ff8f5a","#ffc08a",.2,1.9); box((0,0,.92),(2.50,1.10,1.50),W_,.09); [slab([(x-.41,1.60),(x+.41,1.60),(x+.41,1.72),(x-.41,2.14)],-.55,.55,G("#2f7be8","#69b6ff",1.5,2.2),.05) for x in (-.83,0,.83)]; box((0,0,.14),(2.70,1.26,.24),mat("bs","#8b93b8",rough=.6),.06)
                for x,h in ((.55,2.62),(1.02,2.40)): cyl((x,.25,(h+1.5)/2),.17,h-1.5,RED,r2=.14); cyl((x,.25,h),.19,.14,WH,w=.03)
                [ball((x,.2,z),(r_,)*3,WH,seg=24) for x,z,r_ in ((.50,2.86,.15),(.34,3.04,.19),(.08,3.14,.14),(1.02,2.62,.12),(1.14,2.78,.15))]
                slab([(-.24,.24),(.24,.24),(.24,.52)]+arc(0,.52,.24,0,180,12)+[(-.24,.52)],-.62,-.54,mat("dr","#7a4a26",rough=.6),.02); [box((s*.86,-.56,1.12),(.46,.10,.46),WH,.05) for s in (-1,1)]; [box((s*.86,-.60,1.12),(.34,.08,.34),GLASS,.03) for s in (-1,1)]; upd(); face(1.34,.21,.105,k=.9)
        elif "monster" in n:   # 餵餵小怪獸：monster 0–5 idle/open/chew/win；其餘 = 貼紙（顏色, 表情, 頭頂）
            MS={"chef monster":(3,"win",-1),"sleepy monster":(4,"sleep",-1),"birthday monster":(1,"win",-1),"monster egg":(0,"idle",0),"ice cream monster":(5,"idle",5),"swimming monster":(2,"win",2),"winter monster":(6,"idle",-1),"monster king":(7,"idle",-1)}
            i_,ps,tp=MS[n] if n in MS else (int(n.split(" ")[1]),n.split(" ")[2],int(n.split(" ")[1])); upd=bpy.context.view_layer.update
            c1,c2,lt,ac=(("#2fae4e","#9be86a","#e9ffd0","#ffb52e"),("#e8559a","#ffa9cf","#ffe6f2","#ffd84a"),("#2f86e0","#86ccff","#e0f4ff","#ff9a3c"),("#f07a1a","#ffc05a","#fff0cc","#e8434f"),("#7a45d8","#bd93ff","#efe4ff","#5fd6c0"),("#f0b400","#ffe76a","#fffad0","#ff7a4a"),("#6fc4e6","#eafaff","#ffffff","#3f9fd0"),("#cf2f45","#ff8d84","#ffe6dc","#ffcf3a"))[i_]
            m=G(c1,c2,.2,2.3,.38,.4); L_=mat("lt",lt,rough=.45,coat=.2); AC=mat("ac",ac,rough=.3,coat=.6); up=ps in("open","win"); one=n in("ice cream monster","monster king"); q=1.05 if ps=="chew" else 1
            ball((0,0,1.22),(1.04*q,.90,1.02/q),m,seg=96); [ball((sx*.42,-.20,.16),(.30,.40,.18),m,seg=48) for sx in (-1,1)]; [ball((sx*.42+t*.15,-.56,.13),(.07,.06,.07),L_,seg=20) for sx in (-1,1) for t in (-1,0,1)]
            for sx in (-1,1):
                sh=Vector((sx*.88,-.10,1.20)); h=sh+(Vector((sx*.36,-.16,.52)) if up or (one and sx>0) else Vector((sx*.22,-.42,-.26))); tube([sh,(sh+h)/2+Vector((sx*.10,0,0)),h],.13,m); ball(h,(.17,.16,.17),m,seg=32)
            if tp==0: [tube([(sx*.42,0,2.02),(sx*.56,0,2.30),(sx*.52,-.02,2.58)],.15,AC,rads=[1.1,.8,.25]) for sx in (-1,1)]
            elif tp==1: [(tube([(sx*.30,0,2.1),(sx*.38,0,2.42),(sx*.54,0,2.62)],.045,m),ball((sx*.56,0,2.68),(.14,)*3,AC,seg=32)) for sx in (-1,1)]
            elif tp==2: [(ball((sx*.68,.05,2.02),(.31,.20,.31),m,seg=48),ball((sx*.70,-.10,2.03),(.18,.10,.18),AC,seg=32)) for sx in (-1,1)]
            elif tp==3: [tube([(x,0,z),(x*1.18,0,z+h_)],.17,AC,rads=[1.1,.12]) for x,z,h_ in ((-.58,1.98,.36),(-.20,2.16,.46),(.20,2.16,.46),(.58,1.98,.36))]
            elif tp==4: tube([(0,-.05,2.12),(.02,-.05,2.42),(0,-.05,2.78)],.19,AC,rads=[1.1,.75,.12]); [ball((sx*.86,.05,1.86),(.26,.12,.17),m,(0,sx*-.6,0),32) for sx in (-1,1)]
            elif tp==5: [(ball((sx*.36,.02,2.42),(.17,.12,.46),m,(0,sx*.22,0),48),ball((sx*.36,-.08,2.42),(.09,.06,.32),AC,(0,sx*.22,0),32)) for sx in (-1,1)]
            upd(); dome(0,.56,.48,.32,L_,.04); upd(); [dome(x,z,r_,r_*.8,AC,.03) for x,z,r_ in ((-.74,1.72,.09),(.78,1.62,.11),(.66,1.86,.07))]
            if ps=="win": [line([(sx*.40-.19,1.58),(sx*.40-.10,1.70),(sx*.40,1.74),(sx*.40+.10,1.70),(sx*.40+.19,1.58)],.045,BLK) for sx in (-1,1)]
            elif ps=="sleep": [line([(sx*.40-.19,1.64),(sx*.40-.10,1.54),(sx*.40,1.51),(sx*.40+.10,1.54),(sx*.40+.19,1.64)],.045,BLK) for sx in (-1,1)]
            else:
                for sx in (-1,1): dome(sx*.40,1.62,.27,.30,WHT,.07)
                upd(); eyes(1.60 if ps!="open" else 1.56,.37,.165)
            if ps=="chew": upd(); [dome(sx*.62,1.12,.27,.24,m,.16) for sx in (-1,1)]; upd(); [dome(sx*.64,1.14,.12,.08,BLU,.02) for sx in (-1,1)]; line([(-.17,1.12),(-.08,1.17),(0,1.11),(.08,1.17),(.17,1.12)],.035,LIP)
            else:
                [dome(sx*.70,1.24,.12,.08,BLU,.025) for sx in (-1,1)]; w_,h_,z_=dict(idle=(.30,.13,1.16),sleep=(.15,.13,1.18),open=(.54,.40,.98),win=(.42,.26,1.08))[ps]; top=lambda x:z_+h_*.45+h_*.42*(x/w_)**2; bot=lambda x:z_+h_*.87-h_*1.87*math.sqrt(max(0,1-(x/w_)**2))
                def patch(w1,lo,hi,mm,ps_,N=30,K=10):      # 貼住塊面嘅一塊：上下兩條線之間
                    pp=[]; 
                    for a in range(N+1):
                        x=-w1+2*w1*a/N; l,u=lo(x),max(lo(x),hi(x)); pp+=[(x,l+(u-l)*b/K) for b in range(K+1)]
                    hh=[hit(*q) for q in pp]; mesh("mo",[tuple(q+nn*ps_) for q,nn in hh],[(a*(K+1)+b,(a+1)*(K+1)+b,(a+1)*(K+1)+b+1,a*(K+1)+b+1) for a in range(N) for b in range(K)],mm,0)
                patch(w_,bot,top,MTH,.045); patch(w_*.66,lambda x:bot(x)+.02,lambda x:min(top(x)-.03,z_-h_*.52-h_*.35*(x/w_/.66)**2),mat("tg","#ff7f98",rough=.35),.058)
                [ball(hit(sx*w_*.40,top(sx*w_*.40)-(.05 if ps!="idle" else .03))[0]+Vector((0,-.05,0)),((.08,.05,.09) if ps in("open","win") else (.055,.04,.055)),WHT,seg=24) for sx in (-1,1) if ps!="sleep"]
            upd(); GO=mat("go","#ffb71c",rough=.16,coat=1,col2="#ffe25a",z0=1.9,z1=2.9); ring=lambda z,R,w_,mm,ry=.88,N=60: tube([(math.cos(t)*R,math.sin(t)*R*ry,z) for t in [k/N*math.tau for k in range(N)]],w_,mm,True); HR=Vector((1.24,-.26,1.72))
            if n=="chef monster":
                cyl((0,0,2.30),.50,.44,WH,w=.05); ring(2.13,.51,.06,RED,1); [ball((math.cos(t)*.36,math.sin(t)*.30,2.62),(.32,.32,.27),WH,seg=40) for t in [k/6*math.tau for k in range(6)]]; ball((0,0,2.78),(.36,.34,.26),WH,seg=40)
                SV=mat("sv","#b9c4d8",rough=.2,coat=.9,col2="#f4f8ff",z0=1.6,z1=2.8); tube([HR+Vector((-.05,-.12,-.34)),HR+Vector((.03,-.12,.62))],.06,SV); ball(HR+Vector((.05,-.13,.82)),(.21,.09,.27),SV,seg=40)
            elif n=="sleepy monster":
                c_=G("#2f6fe0","#7fb8ff",2,2.9); ring(2.02,.66,.13,WH,.95); tube([(0,0,1.98),(.02,0,2.30),(.18,-.02,2.58),(.52,-.06,2.70),(.86,-.10,2.52)],.60,c_,rads=[1.08,.92,.62,.34,.14]); ball((.94,-.12,2.40),(.17,)*3,WH,seg=32)
                [tube([(x+a*q,-.3,z+b*q),(x+(a+c)/2*q,-.3,z+(b+d)/2*q),(x+c*q,-.3,z+d*q)],.32*q,mat("zz","#5b7cf0",rough=.3,coat=.6)) for a,b,c,d in((-1,1,1,1),(1,1,-1,-1),(-1,-1,1,-1)) for x,z,q in ((-1.12,2.02,.12),(-1.34,2.44,.17))]
            elif n=="birthday monster":
                P=[(.50,2.10),(0,3.02)]; cyl((0,0,2.52),.46,.96,mat("ph","#2f86e0",rough=.35,coat=.5),r2=.02,w=.01); [ring(z,.46*(1-(z-2.04)/.96)+.012,.045,YE,1) for z in (2.24,2.50,2.74)]; ring(2.06,.47,.07,WH,1); ball((0,0,3.02),(.15,)*3,mat("pp","#ff5f8f",rough=.4),seg=32)
                [ball((x,-.35,z),(r_,)*3,mat("cf"+str(k),c_,rough=.3,coat=.6),seg=20) for k,(x,z,r_,c_) in enumerate(((-1.30,2.30,.08,"#ffd21f"),(-.92,2.66,.07,"#35b34e"),(1.02,2.62,.08,"#ff9a1f"),(1.40,2.28,.07,"#2f86e0"),(-1.46,1.98,.06,"#e8343f"),(.74,2.94,.06,"#8a4bd6")))]
            elif n=="monster egg":
                N=72; v=[]; f=[]; sm=G("#efe0c0","#fffaf0",0,1.1,.4,.3); K=14; rr=lambda z:1.20*math.sqrt(max(0,1-((z-1.05)/1.06)**2))
                for k in range(K+1):
                    for i in range(N): t=i/N*math.tau; tri=abs((i/N*12)%1-.5)*2; z=(.0+(.74+.24*tri)*k/K); v.append((math.cos(t)*rr(z),math.sin(t)*rr(z)*.93,z))
                for k in range(K):
                    for i in range(N): f.append((k*N+i,k*N+(i+1)%N,(k+1)*N+(i+1)%N,(k+1)*N+i))
                f.append(tuple(range(N))[::-1]); o=mesh("sh",v,f,sm,0); q=o.modifiers.new("t","SOLIDIFY"); q.thickness=.06; q.offset=1; upd(); [dome(x,z,r_,r_*.85,mat("sp"+str(k),c_,rough=.4),.03) for k,(x,z,r_,c_) in enumerate(((-.62,.44,.15,"#ff9fc4"),(.10,.40,.17,"#8fd0ff"),(.72,.52,.12,"#ffd84a"),(-.24,.20,.09,"#8fe07c"),(.46,.20,.09,"#c9a4ff")))]
            elif n=="ice cream monster":
                h=HR+Vector((.02,-.14,0)); cyl(h+Vector((0,0,.10)),.04,.62,mat("cn","#d9923f",rough=.6,col2="#f5c27a",z0=1.5,z1=2.2),r2=.25,w=.01); [ball(h+Vector((x,0,z)),(r_,r_,r_*.9),mat("ic"+str(k),c_,rough=.35,coat=.4),seg=40) for k,(x,z,r_,c_) in enumerate(((0,.50,.28,"#ff9cc6"),(0,.82,.24,"#fff6e0"),(0,1.05,.08,"#e8343f")))]; dome(-.08,.96,.10,.09,mat("dr","#ff9cc6",rough=.3),.03)
            elif n=="swimming monster":
                N=96; R=1.10; w_=.25
                for k in range(8): t0=k/8*math.tau; tube([(math.cos(t)*R,math.sin(t)*R*.92,.70) for t in [t0+j/12*math.tau/8 for j in range(13)]],w_,mat("rg"+str(k%2),("#ff4b5c","#ffffff")[k%2],rough=.25,coat=.8))
                [(ring_:=tube([(sx*.30+math.cos(t)*.22,-.62-.02,2.02+math.sin(t)*.17) for t in [k/32*math.tau for k in range(32)]],.05,mat("gg","#ffb71c",rough=.25,coat=.8),True),ball((sx*.30,-.60,2.02),(.20,.06,.15),GLASS,seg=32)) for sx in (-1,1)]
            elif n=="winter monster":
                kn=G("#d8323f","#ff6b6b",2,2.8,.7,.05); ball((0,0,2.04),(.74,.68,.52),kn,seg=64); ring(2.02,.76,.14,WH,.93); ball((0,0,2.68),(.22,)*3,WH,seg=32); sc_=mat("sf","#d8323f",rough=.75); ring(.80,.98,.17,sc_,.90); tube([(.42,-.86,.78),(.50,-.98,.50),(.48,-1.0,.26)],.17,sc_); ring_=tube([(.29,-1.03,.40),(.46,-1.17,.40),(.66,-1.03,.40)],.05,WH)
                [ball((x,-.3,z),(r_,)*3,WH,seg=20) for x,z,r_ in ((-1.24,2.36,.09),(-1.44,1.86,.07),(1.22,2.48,.08),(1.42,2.02,.10),(-.86,2.78,.06))]
            elif n=="monster king":
                N=60; v=[]; f=[]
                for k in range(2):
                    for i in range(N): t=i/N*math.tau; tri=abs((i/N*6)%1-.5)*2; v.append((math.cos(t)*(.56+.08*k),math.sin(t)*(.52+.08*k),2.08+k*(.26+.34*tri)))
                for i in range(N): f.append((i,(i+1)%N,N+(i+1)%N,N+i))
                o=mesh("cr",v,f,GO,0); q=o.modifiers.new("t","SOLIDIFY"); q.thickness=.07; ring(2.11,.60,.07,GO,.93); [ball((math.cos(t)*.64,math.sin(t)*.60,2.72),(.085,)*3,mat("j"+str(k),("#ff4b5c","#4fb8ff","#5fe08a")[k%3],rough=.1,coat=1),seg=20) for k,t in enumerate([(k+0)/6*math.tau for k in range(6)])]
                tube([HR+Vector((0,-.12,-.9)),HR+Vector((0,-.12,.55))],.055,GO); ball(HR+Vector((0,-.12,.72)),(.19,)*3,mat("orb","#4fb8ff",rough=.08,coat=1,col2="#b8ecff",z0=2.2,z1=2.7),seg=40)
        elif n in("gear","word machine"):   # 拼字工場
            upd=bpy.context.view_layer.update
            def cog(c,r_,m,m2,T=10,y0=-.16,y1=.16):
                P=[]
                for i in range(T):
                    for da,q in ((-.30,.80),(-.19,1),(.19,1),(.30,.80)): t=(i+da)/T*math.tau; P.append((c[0]+math.cos(t)*r_*q,c[1]+math.sin(t)*r_*q))
                slab(P,y0,y1,m,.05); cyl((c[0],y0-.03,c[1]),r_*.56,.10,m2,"y",w=.03)
            if n=="gear": cog((0,1.3),1.15,G("#ff9a1f","#ffd23f",.2,2.4),mat("g2","#fff3cf",rough=.3,coat=.6)); upd(); face(1.36,.24,.12)
            else:
                bd=G("#2f7be8","#69b6ff",.2,2.4); or_=G("#ff9a1f","#ffd23f",.2,3.4); SV=mat("sv","#b9c4d8",rough=.22,coat=.8,col2="#f4f8ff",z0=.2,z1=2.4)
                box((0,0,1.40),(2.10,1.05,1.90),bd,.22); box((0,0,.36),(2.70,1.20,.30),mat("bs","#3a3f63",rough=.5),.10); [cyl((x,-.62,.36),.12,.10,SV,"y",w=.02) for x in (-1.1,-.55,0,.55,1.1)]
                lathe([(.30,2.30),(.34,2.50),(.72,2.95),(.78,3.02),(.70,3.04),(.30,2.62),(0,2.60)],or_); tube([(math.cos(t)*.75,math.sin(t)*.75,3.02) for t in [i/40*math.tau for i in range(40)]],.06,WH,True)
                box((0,-.50,1.52),(1.62,.12,1.12),WH,.14); box((0,-.56,1.52),(1.42,.10,.94),mat("sc","#fff8e2",rough=.3,coat=.5),.10); upd(); face(1.60,.27,.13); [ball((x,-.56,.72),(.10,.07,.10),mat("b"+str(i),c_,rough=.2,coat=.8,emit=.25),seg=24) for i,(x,c_) in enumerate(((-.60,"#e8343f"),(-.30,"#ffd21f"),(0,"#35b34e")))]; box((.55,-.54,.72),(.50,.08,.13),mat("vt","#1f4fae",rough=.5),.03)
                cog((1.22,1.75),.42,or_,WH,8,-.30,-.06); cog((1.36,1.05),.30,mat("pk","#ff6fa3",rough=.3,coat=.6),WH,8,-.28,-.08); tube([(-1.02,0,1.9),(-1.42,0,1.95),(-1.46,0,2.45)],.11,SV); lathe([(.12,2.40),(.20,2.46),(.20,2.62),(.12,2.66),(0,2.66)],or_,x=-1.46); [ball((-1.46+x,0,z),(r_,)*3,WH,seg=24) for x,z,r_ in ((.02,2.88,.15),(-.12,3.10,.19),(.10,3.34,.23))]
        elif n in("octopus","whale","dolphin","crab","dinosaur"):
            if n=="octopus":
                m=G("#e0457f","#ff8fb8"); ball((0,0,1.45),(.80,.72,.78),m,seg=64); [(tube([(math.cos(t)*.35,math.sin(t)*.30,.95),(math.cos(t)*.62,math.sin(t)*.52,.45),(math.cos(t)*.95,math.sin(t)*.80,.16),(math.cos(t)*1.20,math.sin(t)*1.0,.30),(math.cos(t)*1.16,math.sin(t)*.96,.50)],.20,m,rads=[1.3,1.1,.85,.6,.35])) for t in [i/8*math.tau+.2 for i in range(8)]]; [dome(x,z,.10,.08,G("#ffc0d6"),.02) for x,z in ((-.35,1.98),(-.10,2.10),(.30,2.02))]; face(1.42,.28,.12)
            elif n=="whale":
                m=G("#2f7fdc","#6db8ff"); ball((-.15,0,.85),(1.12,.80,.74),m,seg=64); ball((-.20,-.08,.60),(1.0,.76,.52),WH,seg=64); tube([(.6,0,.85),(1.05,0,1.05),(1.28,0,1.45)],.34,m,rads=[1.3,.7,.42]); [ball((1.30+s*.24,0,1.62),(.30,.13,.15),m,(0,-s*.55,0)) for s in (-1,1)]; ball((.10,-.74,.55),(.16,.12,.32),m,(0,.7,0)); wt=G("#6fd0ff","#c9f2ff",r=.1); [tube([(-.25,0,1.55),(-.25+s*.06,0,1.85),(-.25+s*.30,0,2.05),(-.25+s*.46,0,1.90)],.075,wt,rads=[1,1.1,1,.5]) for s in (-1,1)]; ball((-.25,0,2.02),(.10,.10,.14),wt,seg=24); face(.98,.28,.115,-.45)
            elif n=="dolphin":
                m=G("#3f8fd0","#7cc6f5"); P=[(-.92,0,.92),(-.58,0,1.22),(-.05,0,1.38),(.50,0,1.20),(.88,0,.78),(1.05,0,.36)]; tube(P,.44,m,rads=[.80,1,1.02,.76,.40,.2]); tube([(x-.03,y-.10,z-.14) for x,y,z in P[:5]],.38,WH,rads=[.72,1,1.02,.72,.3]); ball((-.88,0,.98),(.38,.36,.35),m); tube([(-1.05,-.02,.82),(-1.32,-.03,.70),(-1.48,-.03,.64)],.17,m,rads=[1.2,.9,.55]); tube([(.02,.05,1.70),(.18,.05,1.98),(.38,.05,2.06)],.20,m,rads=[1.2,.7,.15]); [ball((1.05+s*.22,0,.24),(.28,.12,.12),m,(0,s*.5,0)) for s in (-1,1)]; ball((-.30,-.46,.82),(.13,.10,.32),m,(.3,.6,0)); face(1.06,.19,.095,-.86,k=.7)
                wt=G("#4fbdf5","#bdf0ff",r=.1); [ball((x,-.1,z),(r,r*.8,r),wt,seg=24) for x,z,r in ((-.75,.22,.15),(-.45,.12,.20),(-.10,.10,.17),(.22,.16,.13),(-.28,.42,.09))]
            elif n=="crab":
                m=G("#e23a22","#ff7a4a"); ball((0,0,.85),(.98,.66,.60),m,seg=64); [tube([(s*.24,-.18,1.30),(s*.27,-.24,1.66)],.055,m) for s in (-1,1)]; [ball((s*.27,-.24,1.74),(.17,.16,.17),WH) for s in (-1,1)]; [(ball((s*.27+.0,-.385,1.75),(.095,.03,.11),BLK,seg=24),ball((s*.27+.03,-.42,1.80),(.03,.012,.03),SHN,seg=12)) for s in (-1,1)]
                for s in (-1,1): tube([(s*.78,-.10,1.0),(s*1.12,-.16,1.12),(s*1.16,-.2,1.42)],.10,m); ball((s*1.16,-.2,1.62),(.27,.17,.26),m); tube([(s*1.00,-.2,1.72),(s*.94,-.2,1.95),(s*1.06,-.2,2.12)],.12,m,rads=[1.2,1,.2]); tube([(s*1.32,-.2,1.72),(s*1.38,-.2,1.92),(s*1.26,-.2,2.08)],.10,m,rads=[1.2,1,.2]); [tube([(s*.65,y,.62),(s*(1.02+q*.05),y*1.1,.52),(s*(1.12-q*.12),y*1.2,.06)],.075,m,rads=[1.1,1,.4]) for q,y in ((0,-.05),(1,-.32),(2,.25))]
                line([(q*.24,.86-(1-q*q)*.14) for q in (-1,-.5,0,.5,1)],.028,LIP); [dome(s*.48,.90,.11,.07,BLU,.02) for s in (-1,1)]
            else:
                m=G("#2f9fb8","#6fdcd8"); ball((.25,0,.92),(.82,.58,.60),m,seg=64); ball((.22,-.10,.78),(.68,.52,.48),G("#d8f7ea")); tube([(-.30,0,1.05),(-.62,0,1.45),(-.72,0,1.95),(-.78,0,2.30)],.27,m,rads=[1.35,1,.9,.95]); ball((-.86,-.03,2.42),(.46,.40,.38),m); tube([(.85,0,.85),(1.30,.05,.60),(1.62,.05,.62),(1.82,.05,.82)],.30,m,rads=[1.2,.75,.42,.12]); [(cyl((x,y,.28),.20,.52,m,w=.08),[ball((x+q*.10,y-.18,.08),(.05,.04,.05),WH,seg=12) for q in (-1,0,1)]) for x,y in ((-.16,-.26),(.66,-.26),(-.12,.28),(.62,.28))]
                [ball((x,0,z),(.13,.10,.15),YE,seg=20) for x,z in ((-.50,2.10),(-.44,1.78),(-.28,1.50),(.02,1.48),(.36,1.54),(.70,1.40),(1.02,1.05))]; [dome(x,z,.10,.09,G("#1f7f98"),.02) for x,z in ((.55,1.18),(.30,1.28),(.78,1.02))]; face(2.44,.20,.095,-.88,k=.7)
        elif n=="rocket": lathe([(0,.52),(.40,.54),(.58,.95),(.60,1.45),(.44,1.95),(.40,2.02)],WH); lathe([(.44,1.95),(.30,2.26),(.12,2.50),(0,2.56)],RED); tube([(math.cos(t)*.45,math.sin(t)*.45,1.95) for t in [i/30*math.tau for i in range(30)]],.05,YE,True); [slab([(s*.44,1.05),(s*.98,.52),(s*.98,.22),(s*.40,.56)][::-s],-.08,.08,RED,.05) for s in (-1,1)]; cyl((0,0,.48),.30,.14,DK,r2=.36); lathe([(0,-.30),(.16,-.02),(.27,.26),(.22,.42)],mat("fl","#ff8a1f",emit=1.2)); lathe([(0,-.08),(.10,.10),(.17,.30),(.15,.42)],mat("f2","#ffe04a",emit=1.5),front=1.9); cyl((0,-.50,1.66),.22,.10,YE,"y",w=.03); ball((0,-.55,1.66),(.16,.04,.16),GLASS); face(1.20,.22,.10,k=.9)
        elif n=="helicopter":
            m=G("#ff9a1f","#ffcf3a"); ball((-.30,0,1.0),(.82,.60,.62),m,seg=64); tube([(.3,0,1.10),(.9,0,1.22),(1.45,0,1.32)],.20,m,rads=[1.4,.8,.5]); slab([(1.28,1.30),(1.52,1.30),(1.68,1.78),(1.44,1.78)],-.05,.05,RED,.03); cyl((1.50,-.12,1.40),.24,.03,GLASS,"y",w=.01); cyl((-.25,0,1.68),.07,.24,DK); box((-.25,0,1.82),(2.5,.17,.05),RED,.02,(0,0,.22)); ball((-.25,0,1.86),(.12,.12,.08),YE,seg=24)
            [ball((x,-.50,1.16),(.17,.06,.17),GLASS,seg=32) for x in (.24,)]; [tube([(-.98,y,.28),(-.80,y,.18),(.30,y,.18)],.05,DK) for y in (-.42,.42)]; [tube([(x,y*.7,.55),(x,y,.20)],.04,DK) for x in (-.62,.08) for y in (-.42,.42)]; face(1.06,.27,.115,-.50)
        elif n=="fire engine": box((.15,0,.82),(1.95,.92,.82),RED,.10); box((-1.0,0,.98),(.72,.92,1.14),RED,.14); box((-1.02,-.46,1.20),(.46,.04,.42),GLASS,.05); box((-.05,-.02,.52),(2.62,.94,.12),WH,.03); [box((x,-.47,.90),(.44,.04,.40),mat("sh2","#c9d4e0",rough=.3),.03) for x in (-.28,.26,.80)]; [tube([(-.62,y,1.42),(1.25,y,1.66)],.045,YE) for y in (-.18,.18)]; [tube([(-.45+q*.27,-.18,1.44+q*.035),(-.45+q*.27,.18,1.44+q*.035)],.035,YE) for q in range(7)]; box((-1.0,0,1.62),(.36,.40,.16),BL,.05); wheels((-.85,.72),.27,-.43); eyes(1.22,.12,.075,-1.02); ball((-1.37,-.26,.74),(.05,.10,.10),YE,seg=20)
        elif n=="police car": box((0,0,.62),(2.3,.92,.52),WH,.18); box((-.05,0,.62),(1.05,.95,.50),BL,.05); box((-.08,0,1.06),(1.35,.80,.62),WH,.2); [box((x,-.41,1.08),(.50,.04,.36),GLASS,.05) for x in (-.36,.22)]; wheels((-.72,.72)); [box((-.08+s*.20,0,1.44),(.38,.34,.18),RED if s<0 else BL,.06) for s in (-1,1)]; ball((1.13,-.24,.68),(.07,.12,.11),YE,seg=20); box((0,-.02,.40),(2.40,.90,.10),DK,.04); slab([(-.05+math.sin(-i*math.pi/5)*(.15 if i%2==0 else .07),.66+math.cos(i*math.pi/5)*(.15 if i%2==0 else .07)) for i in range(10)],-.51,-.46,YE,.01); eyes(1.09,.29,.085,-.07)
        elif n=="tractor":
            m=G("#2a9a3c","#5fd05a"); box((-.55,0,.95),(1.15,.62,.55),m,.12); box((.42,0,.95),(.90,.70,.60),m,.10); [box((x,y,1.62),(.07,.07,.90),DK,.02) for x in (.08,.78) for y in (-.30,.30)]; box((.43,0,2.10),(1.02,.86,.13),RED,.05); box((.52,0,1.36),(.36,.44,.32),DK,.06); tube([(-.62,.0,1.2),(-.62,.0,1.72)],.055,DK); tube([(.02,-.05,1.28),(.16,-.05,1.52)],.03,DK); [cyl((.55,s*.48,.62),.60,.28,DK,"y",w=.08) for s in (-1,1)]; cyl((.55,-.63,.62),.34,.06,YE,"y",w=.02); [cyl((-.78,s*.40,.36),.35,.22,DK,"y",w=.06) for s in (-1,1)]; cyl((-.78,-.52,.36),.19,.05,YE,"y",w=.02); face(1.02,.17,.085,-.62,k=.62)
        elif n=="ferris wheel":
            for s in (-1,1): tube([(0,.22,1.40),(s*.78,.22,.05)],.07,BL)
            box((0,.1,.05),(2.0,.7,.12),BL,.04); [tube([(math.cos(t)*r,0,1.40+math.sin(t)*r) for t in [i/60*math.tau for i in range(60)]],w,m,True) for r,w,m in ((.98,.055,RED),(.62,.035,WH))]; [tube([(math.cos(t)*.3,0,1.40+math.sin(t)*.3),(math.cos(t)*.98,0,1.40+math.sin(t)*.98)],.03,WH) for t in [i/8*math.tau for i in range(8)]]
            for i in range(8): t=i/8*math.tau; x,z=math.cos(t)*.98,1.40+math.sin(t)*.98; c=(RED,YE,BL,GRN)[i%4]; ball((x,-.05,z-.10),(.21,.19,.17),c,seg=32); lathe([(.23,z+.02),(.15,z+.14),(0,z+.19)],WH,x=x)
            ball((0,-.05,1.40),(.36,.20,.36),YE); face(1.43,.13,.07,k=.55)
        elif n=="flying saucer":
            ball((0,0,1.55),(.55,.50,.62),G("#5fc63a","#a8ee6a")); [tube([(s*.16,0,2.05),(s*.26,-.03,2.34)],.035,GRN) for s in (-1,1)]; [ball((s*.27,-.03,2.38),(.085,)*3,YE,seg=20) for s in (-1,1)]; ball((0,0,1.0),(1.25,1.10,.36),G("#8f9fd8","#d5dcff",r=.12,coat=1),seg=96); ball((0,0,.80),(.72,.64,.30),G("#6a45d8","#9a7af0")); tube([(math.cos(t)*.62,math.sin(t)*.56,1.30) for t in [i/40*math.tau for i in range(40)]],.055,YE,True); [ball((math.cos(t)*1.12,math.sin(t)*.99,1.0),(.11,.11,.10),(RED,YE,GRN)[i%3],seg=20) for i,t in [(i,i/12*math.tau) for i in range(12)]]; face(1.68,.20,.105,k=.8); [tube([(x,0,.55),(x*1.25,0,.22)],.05,DK) for x in (-.42,.42)]; [ball((x*1.27,0,.18),(.11,.11,.06),DK,seg=20) for x in (-.42,.42)]
        # ---- 場景佈置（冇面，唔好搶怪獸同題目嘅注意）；底部 z=0 ----
        elif n.startswith("prop "):
            q=n[5:]; TR=mat("tr","#7a4a26",rough=.7,col2="#a86c3c",z0=0,z1=1.4); GR=lambda a,b,z0=.4,z1=2.6:mat("g",a,rough=.65,coat=.1,col2=b,z0=z0,z1=z1); star5=lambda x,z,r,y0,y1,m:slab([(x+math.sin(-i*math.pi/5)*(r if i%2==0 else r*.46),z+math.cos(i*math.pi/5)*(r if i%2==0 else r*.46)) for i in range(10)],y0,y1,m,.02)
            if q=="tree":
                g=GR("#2f8f35","#7fd45a",1.0,3.0); tube([(0,0,0),(0,0,.5),(.02,0,1.3)],.22,TR,rads=[1.35,1,.9]); tube([(0,0,.85),(.35,0,1.25)],.10,TR); [ball((x,y,z),(r,r*.9,r*.92),g) for x,y,z,r in ((0,.1,2.35,.72),(-.62,0,1.72,.62),(.64,0,1.74,.62),(0,-.25,1.72,.66),(-.36,-.12,2.22,.52),(.42,-.10,2.24,.50))]
                bpy.context.view_layer.update(); [ball(hit(x,z)[0],(.12,)*3,RED,seg=24) for x,z in ((-.62,1.60),(.70,1.80),(.12,1.45),(-.22,2.20),(.38,2.42))]
            elif q in("pine","snowpine"):
                sn=q=="snowpine"; g=GR("#1d6f42","#4fb865",.4,2.8) if not sn else GR("#2f7f78","#6cc0b0",.4,2.8); tube([(0,0,0),(0,0,.6)],.18,TR,rads=[1.2,1])
                for z,r,h in ((.42,.95,.95),(1.05,.76,.88),(1.62,.56,.90)): lathe([(0,z-.02),(r*.85,z-.03),(r,z+.06),(r*.62,z+h*.42),(r*.26,z+h*.80),(0,z+h)],g,ribs=9,amp=.08); sn and lathe([(r*.70,z+h*.24),(r*.80,z+h*.27),(r*.66,z+h*.46),(r*.30,z+h*.84),(0,z+h*1.05)],WH,ribs=9,amp=.12)
            elif q=="bush":
                g=GR("#2f8f35","#7fd45a",0,1.2); [ball((x,y,z),(r,r*.8,r*.92),g) for x,y,z,r in ((-.75,0,.34,.46),(.78,0,.34,.46),(-.32,.05,.56,.56),(.36,.05,.58,.58),(0,-.22,.36,.50),(-.5,-.2,.24,.36),(.52,-.2,.24,.36))]; box((0,0,-.55),(3,2,1.1),g,.01) if False else None
                bpy.context.view_layer.update(); [[ball(hit(x+math.cos(t)*.07,z+math.sin(t)*.07)[0],(.055,.04,.055),G("#ff8fc0"),seg=16) for t in [i/5*math.tau for i in range(5)]]+[ball(hit(x,z)[0]+Vector((0,-.03,0)),(.04,)*3,YE,seg=12)] for x,z in ((-.62,.46),(.05,.72),(.66,.50),(-.12,.28))]
            elif q in("flower","tulip"):
                tube([(0,.1,1.5),(.04,.08,.8),(0,.05,0)],.075,GRN); leaf((0,.03,.30),(-1,-.2,1.0),.75,.2,GRN); leaf((0,.03,.20),(1,-.2,1.0),.70,.2,GRN)
                if q=="flower": [ball((math.cos(t)*.46,.02,1.80+math.sin(t)*.46),(.32,.15,.26),G("#ff5f9c","#ff9cc6"),(0,-t,0)) for t in [i/6*math.tau+.52 for i in range(6)]]; ball((0,-.10,1.80),(.30,.18,.30),YE)
                else: m=G("#ff9d1f","#ffd04a",1.3,2.3); [ball((math.cos(t)*.20,math.sin(t)*.18,1.78),(.27,.24,.52),m,(0,math.cos(t)*.18,0)) for t in [i/5*math.tau+.3 for i in range(5)]]; ball((0,0,1.55),(.36,.34,.32),m)
            elif q=="house":
                w=G("#ffe6bd","#fff6e2",0,1.4,.6,.1); rf=G("#d8402f","#ff7a5a",1.2,2.4,.45,.3); box((0,0,.62),(1.90,1.3,1.24),w,.05); slab([(-.95,1.2),(.95,1.2),(0,2.05)],-.62,.62,w,.03)
                for s in (-1,1): o=box((0,0,0),(1.62,1.72,.16),rf,.06,(0,s*rad(41),0)); o.location=(s*.56,0,1.72)
                tube([(0,-.86,2.24),(0,.86,2.24)],.10,rf); box((.58,.25,2.05),(.28,.28,.66),G("#c96a4a"),.03); box((.58,.25,2.40),(.36,.36,.10),WH,.03)
                box((0,-.66,.44),(.50,.10,.88),G("#8a4f28","#b06f3c"),.05); ball((.15,-.73,.44),(.045,)*3,YE,seg=16); box((0,-.80,.04),(.72,.36,.08),mat("st","#cfc6b8",rough=.7),.02)
                for x in (-.62,.62): box((x,-.65,.74),(.42,.08,.42),WH,.03); box((x,-.68,.74),(.32,.07,.32),mat("wd","#8fdcff",rough=.1,coat=1),.02); box((x,-.72,.74),(.03,.03,.34),WH,.005); box((x,-.72,.74),(.34,.03,.03),WH,.005); box((x,-.74,.48),(.46,.16,.10),G("#a5683a"),.02); [ball((x+k*.13,-.78,.56),(.07,)*3,G("#ff6fa8") if k else YE,seg=16) for k in (-1,0,1)]
                cyl((0,-.63,1.52),.17,.08,WH,"y",w=.02); cyl((0,-.66,1.52),.12,.07,mat("wd2","#8fdcff",rough=.1,coat=1),"y",w=.01)
            elif q=="cactus":
                g=mat("cg","#2c8a45",rough=.55,coat=.2,col2="#6fcf72",z0=0,z1=2.4); lathe([(.30,0),(.38,.15),(.40,1.0),(.37,1.75),(.22,2.08),(0,2.16)],g,ribs=10,amp=.12)
                for s,z,h in ((-1,.85,.65),(1,1.10,.70)): tube([(s*.30,0,z),(s*.66,0,z+.02),(s*.80,0,z+.20),(s*.80,0,z+h)],.19,g); ball((s*.80,0,z+h),(.19,.19,.19),g)
                [ball((math.cos(t)*.13,-.04+math.sin(t)*.13,2.20),(.13,.13,.09),G("#ff6fa8","#ff9cc6"),seg=20) for t in [i/5*math.tau for i in range(5)]]; ball((0,-.04,2.26),(.08,)*3,YE,seg=16); bpy.context.view_layer.update(); [ball(hit(x,z)[0],(.022,.03,.022),WH,seg=10) for x,z in ((-.18,.4),(.16,.55),(-.12,.9),(.18,1.15),(-.16,1.4),(.10,1.65),(-.80,1.3),(.80,1.55))]
            elif q=="rock":
                m=mat("rk","#7d7a90",rough=.8,coat=.05,col2="#b9b6c6",z0=0,z1=1.1); m2=mat("rk2","#96939f",rough=.8,coat=.05,col2="#d0cdd8",z0=0,z1=.8); 
                def rk(x,y,r,h,mm,k): v=[(x+math.cos(t)*r*(1+.09*math.sin(t*3+k)),y+math.sin(t)*r*.75,0) for t in [i/8*math.tau for i in range(8)]]+[(x+math.cos(t+.2)*r*.92,y+math.sin(t+.2)*r*.66,h*(.52+.10*math.sin(t*2+k))) for t in [i/8*math.tau for i in range(8)]]+[(x+math.cos(t)*r*.46+.05,y+math.sin(t)*r*.34,h*(.96+.04*math.sin(t+k))) for t in [i/8*math.tau for i in range(8)]]; bv(mesh("rk",v,[tuple(range(8))[::-1]]+[(a*8+i,a*8+(i+1)%8,a*8+8+(i+1)%8,a*8+8+i) for a in (0,1) for i in range(8)]+[tuple(range(16,24))],mm),.09)
                rk(-.10,.1,.95,1.05,m,0); rk(.92,-.15,.52,.55,m2,2); rk(-.98,-.25,.38,.38,m2,4); [leaf((x,-.62,.0),(d,-.1,1),.34,.07,GRN) for x,d in ((.28,-.4),(.33,0),(.38,.4))]
            elif q=="palm":
                P=[(0,0,0),(.10,0,.6),(.14,0,1.2),(.08,0,1.8),(-.05,0,2.35)]; tube(P,.17,TR,rads=[1.35,1.05,.95,.85,.85]); [tube([(x+math.cos(t)*.165*k,math.sin(t)*.165*k,z) for t in [i/16*math.tau for i in range(16)]],.028,mat("rg","#6a3f20",rough=.7),True) for x,z,k in ((.06,.35,1.12),(.11,.72,1.02),(.14,1.10,.95),(.12,1.48,.9),(.06,1.86,.85))]
                g=GR("#1f8f4a","#7ad85f",1.7,2.9)
                for i in range(9):
                    t=i/9*math.tau+.2; dx,dy=math.cos(t),math.sin(t); v=[];f=[];N=9
                    for k in range(N+1): u=k/N; c=Vector((-.05+dx*1.15*u,dy*1.0*u,2.42+.42*math.sin(u*2.2)-.95*u*u)); wd=.20*math.sin(math.pi*min(1,u*.93+.07))**.6*(1 if k%2 else .82); sd=Vector((-dy,dx,0)); v+=[c-sd*wd-Vector((0,0,.10*wd*4)),c,c+sd*wd-Vector((0,0,.10*wd*4))]
                    for k in range(N): f+=[(3*k,3*k+1,3*k+4,3*k+3),(3*k+1,3*k+2,3*k+5,3*k+4)]
                    o=mesh("fr",v,f,g,1); s_=o.modifiers.new("t","SOLIDIFY"); s_.thickness=.045
                [ball((-.05+x,y,2.26),(.14,.14,.15),mat("cc","#6d3f1c",rough=.6),seg=24) for x,y in ((-.15,-.12),(.13,-.16),(.02,.12))]
            elif q=="mushroom": lathe([(0,0),(.36,.0),(.40,.12),(.30,.55),(.34,.95),(0,1.0)],G("#fff0d8","#ffffff",0,1,.6,.1)); lathe([(0,.86),(.80,.84),(.98,.95),(.92,1.28),(.60,1.66),(.22,1.80),(0,1.82)],G("#cf1f2c","#ff5548",.8,1.8)); bpy.context.view_layer.update(); [dome(x,z,a,a*.85,WH,.03) for x,z,a in ((-.48,1.26,.17),(.12,1.50,.18),(.62,1.18,.14),(.10,1.06,.11),(-.16,1.74,.08))]
            elif q=="crystal":
                for x,y,r,h,a,c1,c2 in ((0,.1,.42,2.1,0,"#7a3ff0","#d2b0ff"),(-.62,0,.30,1.25,-.22,"#2fa8f0","#a8e8ff"),(.62,-.05,.32,1.4,.20,"#3f7ff5","#a8d0ff"),(.22,-.42,.20,.75,.12,"#ff6fc0","#ffc0e8"),(-.28,-.40,.18,.65,-.14,"#7a3ff0","#d2b0ff")):
                    v=[(math.cos(t)*r*.86,math.sin(t)*r*.86,0) for t in [i/6*math.tau for i in range(6)]]+[(math.cos(t)*r,math.sin(t)*r,h*.74) for t in [i/6*math.tau for i in range(6)]]+[(0,0,h)]; o=bv(mesh("cr",v,[tuple(range(6))[::-1]]+[(i,(i+1)%6,6+(i+1)%6,6+i) for i in range(6)]+[(6+i,6+(i+1)%6,12) for i in range(6)],mat("c",c1,rough=.06,coat=1,emit=.0,col2=c2,z0=0,z1=h)),.03); o.location=(x,y,0); o.rotation_euler=(0,a,.3)
            elif q=="lamp":
                ir=mat("ir","#2f3558",rough=.35,coat=.5,col2="#59629a",z0=0,z1=3); lathe([(0,0),(.36,0),(.36,.10),(.22,.18),(.14,.40),(.08,.50),(.07,.6)],ir); cyl((0,0,1.6),.065,2.2,ir); ball((0,0,1.55),(.11,.11,.09),YE,seg=24); cyl((0,0,2.72),.24,.08,ir,r2=.30); lathe([(.24,2.76),(.36,2.95),(.36,3.12),(.26,3.32)],mat("gl","#ffe58a",emit=1.5)); lathe([(.44,3.30),(.30,3.44),(.10,3.56),(0,3.58)],ir); ball((0,0,3.62),(.07,)*3,YE,seg=16)
            elif q=="snowman":
                m=mat("sn","#dcebfa",rough=.6,coat=.1,col2="#ffffff",z0=0,z1=1.0); ball((0,0,.62),(.76,.70,.64),m,seg=64); ball((0,0,1.62),(.52,.49,.50),m,seg=64); tube([(math.cos(t)*.42,math.sin(t)*.40,1.20) for t in [i/24*math.tau for i in range(24)]],.11,RED,True); tube([(.22,-.40,1.18),(.30,-.56,.95),(.30,-.62,.70)],.11,RED,rads=[1,1,1.15]); tube([(0,-.46,1.60),(.02,-.86,1.55)],.085,G("#ff8a1f"),rads=[1.1,.15]); bpy.context.view_layer.update(); eyes(1.74,.19,.065); line([(k*.17,1.44-(1-k*k)*.08) for k in (-1,-.5,0,.5,1)],.022,LIP); [dome(0,z,.055,.055,DK,.03) for z in (.92,.66,.42)]
                cyl((0,0,2.05),.50,.06,DK,w=.02); cyl((0,0,2.28),.33,.44,DK,w=.04); cyl((0,0,2.13),.345,.10,RED,w=.01); [tube([(s*.66,0,.86),(s*1.02,-.05,1.22 if s>0 else 1.02)],.035,TR) for s in (-1,1)]; [tube([(s*.90,-.03,1.10 if s>0 else .95),(s*1.08,-.05,1.08 if s>0 else .90)],.025,TR) for s in (-1,1)]
            elif q=="pole": lathe([(0,0),(.40,0),(.40,.12),(.30,.18),(.28,.30),(.12,.38),(.10,.42)],mat("po","#c9b98a",rough=.4,coat=.5,col2="#efe3bd",z0=0,z1=.5)); cyl((0,0,2.55),.12,4.5,mat("pw","#e9edf5",rough=.25,coat=.8),w=.01); [cyl((0,0,z),.15,.09,YE,w=.01) for z in (.60,4.72)]; ball((0,0,4.92),(.17,)*3,YE)
            elif q=="flag":
                v=[];f=[];N=16; H=8; fl=G("#d81e2c","#ff5148",0,1.6,.45,.3); wv=lambda u:.16*math.sin(u*4.2+.4)*min(1,u*3)
                for k in range(N+1):
                    u=k/N
                    for j in range(H+1): w=j/H; v.append((-2.1*u+(.42*u*u*(1-abs(2*w-1)) if u>.0 else 0),wv(u),.75+(w-.5)*1.5*(1-.10*u)-.08*u))
                f=[(k*(H+1)+j,k*(H+1)+j+1,(k+1)*(H+1)+j+1,(k+1)*(H+1)+j) for k in range(N) for j in range(H)]; o=mesh("fl",v,f,fl,1); s_=o.modifiers.new("t","SOLIDIFY"); s_.thickness=.07; s_.offset=0; star5(-.92,.72,.42,wv(.44)-.13,wv(.44)-.05,YE)
            elif q in("umbrella","balloon"):
                def gores(p,ms,N,b,cz=0):              # 一瓣瓣彩布；b = 每瓣鼓起幾多
                    for g_ in range(N):
                        v=[];f=[];K=8
                        for r_,z in p:
                            for k in range(K+1): t=(g_+k/K)/N*math.tau+.2; e=1+b*math.sin(math.pi*k/K); v.append((math.cos(t)*r_*e,math.sin(t)*r_*e,cz+z))
                        for j in range(len(p)-1):
                            for k in range(K): f.append((j*(K+1)+k,j*(K+1)+k+1,(j+1)*(K+1)+k+1,(j+1)*(K+1)+k))
                        o=mesh("go",v,f,ms[g_%len(ms)],1); s_=o.modifiers.new("t","SOLIDIFY"); s_.thickness=.05
                if q=="umbrella":
                    rd=G("#e0303a","#ff6a5e",1.9,2.9,.45,.3); gores([(1.42*math.sin(a),1.62+1.0*math.cos(a)) for a in [i/12*math.pi*.46 for i in range(13)]][::-1],(rd,WH),10,.035)
                    tube([(0,0,2.62),(0,0,0)],.065,mat("po","#c98a4a",rough=.45,coat=.4)); ball((0,0,2.70),(.10,.10,.13),YE,seg=24); ball((0,0,-.02),(.52,.42,.15),mat("sd","#f3d08a",rough=.9)); root.rotation_euler=(0,0,0)
                else:
                    c=[G(*x) for x in (("#e0303a","#ff6a5e",1.2,3.2),("#f7b81a","#ffe066",1.2,3.2),("#2f86ea","#74bcff",1.2,3.2))]
                    gores([(.34,1.02),(.44,1.12),(.72,1.45),(.98,1.85),(1.10,2.30),(1.02,2.75),(.76,3.10),(.40,3.30),(.02,3.36)],c,12,.05); tube([(math.cos(t)*.36,math.sin(t)*.36,1.02) for t in [i/32*math.tau for i in range(32)]],.05,WH,True)
                    [tube([(x*.30,y*.26,1.02),(x*.27,y*.23,.50)],.025,TR) for x in (-1,1) for y in (-1,1)]; bk=G("#a5683a","#cf9358",0,.6,.7,.1); lathe([(0,0),(.26,0),(.32,.08),(.35,.30),(.36,.50),(.30,.50),(0,.44)],bk); [tube([(math.cos(t)*r_,math.sin(t)*r_,z) for t in [i/32*math.tau for i in range(32)]],w_,TR,True) for r_,z,w_ in ((.36,.50,.05),(.345,.26,.025),(.32,.10,.025))]
            elif q=="volcano":
                lathe([(1.55,0),(1.42,.14),(1.02,.72),(.70,1.30),(.52,1.72),(.44,1.76),(.36,1.62),(0,1.56)],mat("vo","#5d3340",rough=.8,coat=.05,col2="#a8685a",z0=0,z1=1.8),ribs=9,amp=.07)
                lv=mat("lv","#ff5a12",rough=.3,coat=.6,col2="#ffc531",z0=.5,z1=1.8,emit=.25); ball((0,0,1.68),(.43,.40,.12),lv); bpy.context.view_layer.update()
                [tube([(x0*.9,-.30,1.72)]+[hit(x0+(x1-x0)*t,1.62-(1.62-z1)*t)[0] for t in (0,.25,.5,.75,1)],w_,lv,rads=[.8,1,.95,.9,1,1.15]) and ball(hit(x1,z1)[0],(w_*1.3,w_*1.1,w_*1.5),lv,seg=24) for x0,x1,z1,w_ in ((-.24,-.46,.92,.10),(.02,.06,.55,.13),(.26,.52,1.05,.09))]
                [ball((x,.05,z),(r_,)*3,mat("smk","#cfc8d6",rough=.9,col2="#ffffff",z0=1.9,z1=2.9),seg=32) for x,z,r_ in ((-.06,2.02,.20),(.12,2.28,.27),(-.12,2.42,.24),(.10,2.66,.30))]
            elif q=="shell":
                m=G("#f58a9c","#ffe3cf",.1,1.7,.35,.5); N=9
                for i in range(N): t=(i-(N-1)/2)/((N-1)/2)*1.12; L=1.55-.28*abs(t)**2; tube([(math.sin(t)*.10,0,.22),(math.sin(t)*L*.55,-.20*math.cos(t),.22+math.cos(t)*L*.55),(math.sin(t)*L,-.02,.22+math.cos(t)*L)],.19,m,rads=[.35,.85,1.12])
                ball((0,-.02,.20),(.30,.16,.17),m); [ball((x_,-.0,.16),(.20,.12,.13),m) for x_ in (-.30,.30)]
            elif q=="bat":
                b_=G("#5a3f9c","#8f6fd8",.5,1.9,.5,.15); w_=G("#3f2c78","#6a4cb8",.5,1.9,.5,.15)
                for s_ in (-1,1):
                    P=[(.25,1.45),(.85,1.95),(1.75,1.75),(1.62,1.15),(1.25,1.30),(1.10,.88),(.80,1.08),(.58,.72),(.25,.95)]; slab([(s_*x_,z_) for x_,z_ in (P if s_>0 else P[::-1])],.02,.12,w_,.03)
                    tube([(s_*.30,.0,1.45),(s_*.85,-.0,1.92),(s_*1.74,.0,1.74)],.05,b_); lathe([(.17,1.72),(.13,1.95),(0,2.20)],b_,x=s_*.27)
                ball((0,-.02,1.32),(.50,.42,.56),b_,seg=64); bpy.context.view_layer.update(); face(1.46,.18,.09,k=.75); [ball((s_*.13,-.10,.76),(.09,.12,.08),w_,seg=20) for s_ in (-1,1)]; root.rotation_euler=(0,0,0)
            else: return False
        else: return False
        return True
    if not (fruit() or animal() or things()): raise SystemExit("冇呢個字："+n)
    root.rotation_euler=(rad(14),0,0) if n=="basket" else (rad(8),0,0) if n=="cash register" else (0,0,rad(7)) if "monster" in n else (0,0,rad(16)); bpy.context.view_layer.update()
    pt=[o.matrix_world@Vector(c) for o in bpy.data.objects if o.type in("MESH","CURVE") for c in o.bound_box]; x0,x1=min(p.x for p in pt),max(p.x for p in pt); z0,z1=min(p.z for p in pt),max(p.z for p in pt)
    if n[:8] in("monster "+c for c in "012345"): x0,x1,z0,z1=-1.45,1.45,0,2.92   # 四個表情同一大細，換圖唔會跳
    def area(loc,e,sz,col,tgt=(0,0,1.1)): l=bpy.data.lights.new("l","AREA"); l.energy=e; l.size=sz; l.color=col; o=bpy.data.objects.new("l",l); o.location=loc; o.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat("-Z","Y").to_euler(); sc.collection.objects.link(o)
    area((-3.2,-4.2,4.6),240,2.8,(1,.97,.9)); area((4,-3.6,2),105,4,(.88,.94,1)); area((2.6,3.4,4),330,2,(1,.95,.85)); area((-3.4,2.6,2.4),180,2,(1,.95,.85))
    w=bpy.data.worlds.new("w"); sc.world=w; w.use_nodes=True; w.node_tree.nodes["Background"].inputs[0].default_value=(.9,.95,1,1); w.node_tree.nodes["Background"].inputs[1].default_value=.55
    cam=bpy.data.cameras.new("c"); cam.lens=100; co=bpy.data.objects.new("c",cam); T_=Vector(((x0+x1)/2,0,(z0+z1)/2)); co.location=T_+Vector((0,-9.8,.8)); co.rotation_euler=(T_-co.location).to_track_quat("-Z","Y").to_euler(); cam.lens=36*9.4/(max(x1-x0,z1-z0)*(1.16 if n=="gift" else 1.06)); sc.collection.objects.link(co); sc.camera=co
    r=sc.render; r.engine="CYCLES"; sc.cycles.samples=SPP; sc.cycles.use_denoising=True; sc.cycles.adaptive_threshold=.03; sc.cycles.max_bounces=4; r.threads_mode="FIXED"; r.threads=THR
    r.film_transparent=True; r.resolution_x=r.resolution_y=SIZE; r.image_settings.file_format="PNG"; r.image_settings.color_mode="RGBA"; sc.view_settings.view_transform="Standard"; r.filepath=os.path.join(OUT,"w-"+name.replace("_","-").replace(" ","-")+".png"); bpy.ops.render.render(write_still=True)
bad=[]
for x in NAMES:
    try: build(x.replace("_"," "))
    except Exception as e:
        import traceback; traceback.print_exc(); bad.append(x)
if bad: print("壞咗：",bad); sys.exit(1)
