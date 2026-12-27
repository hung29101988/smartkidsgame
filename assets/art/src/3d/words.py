# 60 個英文字角色（生果 25、動物 25、蔬菜 10）。用法：Blender -b -P words.py -- 字1,字2,… 輸出資料夾 闊度 samples threads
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
        c=dict(dog=("#d99a55","#f2c88c"),cat=("#f29a3a","#ffc274"),rabbit=("#f3eef0","#ffffff"),pig=("#ff9db0","#ffc4cf"),cow=("#ffffff","#ffffff"),sheep=("#ffe2c4","#ffeeda"),duck=("#ffc81f","#ffe75c"),fish=("#ff7a1f","#ffb14a"),frog=("#4fb53a","#93dd5a"),bee=("#ffc21f","#ffe25a"),monkey=("#8a5530","#b67a48"),elephant=("#8fa3c4","#bccbe4"),lion=("#f5ad3d","#ffd07a"),tiger=("#f58a1f","#ffb453"),bear=("#8f5a30","#bd8450"),panda=("#ffffff","#ffffff"),horse=("#a8683a","#cf9258"),chicken=("#ffffff","#ffffff"),mouse=("#a3a9b8","#cfd4df"),bird=("#2f8ff0","#7cc6ff"),penguin=("#2c3650","#4a5878"),owl=("#9a683a","#c79560"),fox=("#f0701f","#ff9d4a"),turtle=("#5cb84a","#a3e070"),koala=("#9aa3b2","#c6ccd8")).get(n)
        if not c: return False
        F=M(*c,r=.6); B=M({"dog":"#fff0d8","cat":"#fff0dc","pig":"#ffd5dc","cow":"#fff6ee","frog":"#e6f7b8","monkey":"#ffdcb4","elephant":"#d9e3f3","lion":"#ffe7bd","tiger":"#fff1dc","bear":"#f0d0a0","horse":"#f3d0a4","mouse":"#eef0f5","bird":"#e6f5ff","owl":"#f3dcb8","fox":"#fff4e6","turtle":"#f2f0b0","koala":"#eef1f6","duck":"#fff3b0","rabbit":"#ffffff"}.get(n,"#ffffff"),r=.6); PK=M("#ff9fb0",r=.6); OR=M("#ff8a1f",r=.35); K=M("#2a2430",r=.5); HZ=1.48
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
        elif n=="fox": [point(s,.46,HZ+.46,.52,.26,K if False else B) for s in (-1,1)]; [dome(s*.36,HZ-.26,.30,.22,WHT,.03) for s in (-1,1)]; tube([(0,-.55,HZ-.18),(0,-.78,HZ-.20),(0,-.92,HZ-.20)],.2,B,rads=[1.2,.7,.3]); ball((0,-.95,HZ-.18),(.085,.07,.065),K,seg=20); tube([(.25,.35,.35),(.75,.45,.45),(.98,.4,.95)],.2,F,rads=[.6,1.3,.9]); ball((1.0,.4,1.05),(.17,.17,.2),WHT); mo=0
        elif n=="turtle": SH_=M("#8a5a28","#b98142",.3,1.1); ball((0,.26,.66),(.66,.44,.62),SH_); [ball((s*.4,.5,.66),(.2,.2,.2),M("#6d4319")) for s in (-1,1)]; tube([(math.cos(t)*.60,.05,.64+math.sin(t)*.54) for t in [i/20*math.tau for i in range(20)]],.075,M("#e0c47a"),True)
        if n=="frog": 
            for s in (-1,1): ball((s*.38,-.33,HZ+.60),(.13,.05,.15),BLK,seg=24); ball((s*.38+.05,-.385,HZ+.66),(.045,.02,.045),SHN,seg=12)
            line([(q*.3,HZ-.10-(1-q*q)*.14) for q in (-1,-.5,0,.5,1)],.025,LIP); [dome(s*.5,HZ-.05,.09,.06,BLU,.02) for s in (-1,1)]
        else:
            lowm=n in("dog","cat","rabbit","cow","monkey","lion","tiger","bear","panda","horse")
            if lowm: line([(q*.10,HZ-(.37 if n in("cow","horse","monkey") else .30)-(1-q*q)*.05) for q in (-1,-.5,0,.5,1)],.017,LIP) if mo else None; mo=0
            face(ez,.28,.10,mouth=mo)
        return True
    if not (fruit() or animal()): raise SystemExit("冇呢個字："+n)
    root.rotation_euler=(0,0,rad(16)); bpy.context.view_layer.update()
    pt=[o.matrix_world@Vector(c) for o in bpy.data.objects if o.type in("MESH","CURVE") for c in o.bound_box]; x0,x1=min(p.x for p in pt),max(p.x for p in pt); z0,z1=min(p.z for p in pt),max(p.z for p in pt)
    def area(loc,e,sz,col,tgt=(0,0,1.1)): l=bpy.data.lights.new("l","AREA"); l.energy=e; l.size=sz; l.color=col; o=bpy.data.objects.new("l",l); o.location=loc; o.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat("-Z","Y").to_euler(); sc.collection.objects.link(o)
    area((-3.2,-4.2,4.6),240,2.8,(1,.97,.9)); area((4,-3.6,2),105,4,(.88,.94,1)); area((2.6,3.4,4),330,2,(1,.95,.85)); area((-3.4,2.6,2.4),180,2,(1,.95,.85))
    w=bpy.data.worlds.new("w"); sc.world=w; w.use_nodes=True; w.node_tree.nodes["Background"].inputs[0].default_value=(.9,.95,1,1); w.node_tree.nodes["Background"].inputs[1].default_value=.55
    cam=bpy.data.cameras.new("c"); cam.lens=100; co=bpy.data.objects.new("c",cam); T_=Vector(((x0+x1)/2,0,(z0+z1)/2)); co.location=T_+Vector((0,-9.8,.8)); co.rotation_euler=(T_-co.location).to_track_quat("-Z","Y").to_euler(); cam.lens=36*9.4/(max(x1-x0,z1-z0)*1.06); sc.collection.objects.link(co); sc.camera=co
    r=sc.render; r.engine="CYCLES"; sc.cycles.samples=SPP; sc.cycles.use_denoising=True; sc.cycles.adaptive_threshold=.03; sc.cycles.max_bounces=4; r.threads_mode="FIXED"; r.threads=THR
    r.film_transparent=True; r.resolution_x=r.resolution_y=SIZE; r.image_settings.file_format="PNG"; r.image_settings.color_mode="RGBA"; sc.view_settings.view_transform="Standard"; r.filepath=os.path.join(OUT,"w-"+name.replace("_","-").replace(" ","-")+".png"); bpy.ops.render.render(write_still=True)
bad=[]
for x in NAMES:
    try: build(x.replace("_"," "))
    except Exception as e:
        import traceback; traceback.print_exc(); bad.append(x)
if bad: print("壞咗：",bad); sys.exit(1)
