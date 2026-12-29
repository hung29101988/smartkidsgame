# 小火車排排坐「故事排序」卡（12 個故事 × 4 格，全 3D 場景）。用法：Blender -b -P story.py -- 名1,名2,…(或 all) 輸出資料夾 闊度 samples threads
# 同一個故事：同一個人、同一套衫、同一個場景、同一個鏡頭，淨係動作唔同 → 小朋友先睇得出次序
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(sys.argv[sys.argv.index("-P")+1])))
import kit, importlib, random
A=sys.argv[sys.argv.index("--")+1:]; OUT,SIZE,SPP,THR=A[1],int(A[2]),int(A[3]),int(A[4])
IDS=[s+str(i) for s in "m g w b d p bath bake doc frog slide road".split() for i in (1,2,3,4)]
NAMES=IDS if A[0]=="all" else A[0].split(",")
def start():
    importlib.reload(kit); globals().update({k:v for k,v in vars(kit).items() if not k.startswith("__")}); random.seed(5); CM.clear()
CM={}
def C(c,r=.42,coat=.25,emit=0,sss=0):
    k=(c,r,coat,emit,sss)
    if k not in CM: CM[k]=mat("m",c,rough=r,coat=coat,emit=emit,sss=sss)
    return CM[k]
V=kit.Vector
def nodes(k,c,rough=.5,coat=0,sheen=0):              # 有貼圖嘅物料：傳返 (material, 加node, 駁線, bsdf)；第二次用返舊嗰隻
    m=mat("t",c,rough=rough,coat=coat); t=m.node_tree; b=t.nodes["Principled BSDF"]; CM[k]=m
    if sheen: b.inputs["Sheen Weight"].default_value=sheen; b.inputs["Sheen Roughness"].default_value=.4
    def N(ty,**q):
        n=t.nodes.new("ShaderNode"+ty)
        for a,v in q.items():
            if a[1:].isdigit(): n.inputs[int(a[1:])].default_value=v
            else: setattr(n,a,v)
        return n
    return m,N,t.links.new,b
def mth(N,L,op,a,b_=None,clamp=False):
    n=N("Math",operation=op,use_clamp=clamp)
    for i,q in enumerate((a,b_)):
        if q is None: continue
        if isinstance(q,(int,float)): n.inputs[i].default_value=q
        else: L(q,n.inputs[i])
    return n.outputs[0]
def rmp(N,L,x,a,b_,c=0,d=1): n=N("MapRange",interpolation_type="SMOOTHSTEP",i1=a,i2=b_,i3=c,i4=d); L(x,n.inputs[0]); return n.outputs[0]
def mixc(N,L,f,a,b_):
    n=N("Mix",data_type="RGBA"); L(f,n.inputs[0])
    for i,q in ((6,a),(7,b_)):
        if isinstance(q,str): n.inputs[i].default_value=lin(q)
        else: L(q,n.inputs[i])
    return n.outputs[2]
def bump(N,L,b,h,st=.2,d=.02): n=N("Bump",i0=st,i1=d); L(h,n.inputs["Height"]); n.inputs[0].default_value=st; n.inputs[1].default_value=d; L(n.outputs[0],b.inputs["Normal"])
def sh(c,k):                                         # 深啲(k<1)／淺啲(k>1)
    q=[int(c[i:i+2],16) for i in (1,3,5)]; q=[v*k if k<1 else 255-(255-v)*(2-k) for v in q]; return "#%02x%02x%02x"%tuple(int(max(0,min(255,v))) for v in q)
def SK():
    k="skin"
    if k in CM: return CM[k]
    m,N,L,b=nodes(k,"#ffd3b0",.48,.05); b.inputs["Subsurface Weight"].default_value=.12; b.inputs["Subsurface Radius"].default_value=(1,.38,.22); b.inputs["Subsurface Scale"].default_value=.06; return m
def fab(c,pat=None,c2="#ffffff",f=7):                # 布：細紋 + 絨邊；pat = stripe 橫間 / check 格仔
    k=("fab",c,pat,c2,f)
    if k in CM: return CM[k]
    m,N,L,b=nodes(k,c,.85,0,.35); o=N("TexCoord").outputs["Object"]; n=N("TexNoise",i2=70.0,i3=2.0); L(o,n.inputs["Vector"]); bump(N,L,b,n.outputs[0],.35,.012)
    if pat:
        q=N("SeparateXYZ"); L(o,q.inputs[0]); z=mth(N,L,"FRACT",mth(N,L,"MULTIPLY",q.outputs[2],f)); g=rmp(N,L,z,.60,.64)
        if pat=="check": g=mth(N,L,"MULTIPLY",mth(N,L,"ADD",g,rmp(N,L,mth(N,L,"FRACT",mth(N,L,"MULTIPLY",q.outputs[0],f)),.55,.6)),.5)
        L(mixc(N,L,g,c,c2),b.inputs["Base Color"])
    return m
def wood(c,sc=1,ax=0,coat=.15):                      # 木紋（ax＝木紋方向）
    k=("wood",c,sc,ax)
    if k in CM: return CM[k]
    m,N,L,b=nodes(k,c,.5,coat); v=[14*sc]*3; v[ax]=1.1*sc; mp=N("Mapping"); mp.inputs["Scale"].default_value=v; L(N("TexCoord").outputs["Object"],mp.inputs[0]); n=N("TexNoise",i2=1.0,i3=4.0); L(mp.outputs[0],n.inputs["Vector"]); f=rmp(N,L,n.outputs[0],.32,.68); L(mixc(N,L,f,sh(c,.80),sh(c,1.12)),b.inputs["Base Color"]); bump(N,L,b,n.outputs[0],.15,.02); return m
def grain(c,c2,sc=6,rough=.9,st=.3,d=.03,det=5.0):   # 泥、沙、柏油、草地：兩隻色溝埋
    k=("grain",c,c2,sc)
    if k in CM: return CM[k]
    m,N,L,b=nodes(k,c,rough); o=N("NewGeometry").outputs["Position"]; n=N("TexNoise",i2=float(sc),i3=det); L(o,n.inputs["Vector"]); L(mixc(N,L,rmp(N,L,n.outputs[0],.35,.65),c,c2),b.inputs["Base Color"]); bump(N,L,b,n.outputs[0],st,d); return m
def bricks(c,c2,l,w,h,ax="xz",off=.5,mort=.012,rough=.3,coat=.5,z0=0): # 磚／地板：Brick texture
    k=("br",c,c2,l,w,h,ax,off)
    if k in CM: return CM[k]
    m,N,L,b=nodes(k,c,rough,coat); q=N("SeparateXYZ"); L(N("NewGeometry").outputs["Position"],q.inputs[0]); cb=N("CombineXYZ"); L(q.outputs["xyz".index(ax[0])],cb.inputs[0]); L(q.outputs["xyz".index(ax[1])],cb.inputs[1])
    r=N("TexBrick",offset=off); L(cb.outputs[0],r.inputs["Vector"])
    for a,v in (("Color1",lin(c)),("Color2",lin(c2)),("Mortar",lin(l)),("Scale",1),("Mortar Size",mort),("Mortar Smooth",.15),("Brick Width",w),("Row Height",h)): r.inputs[a].default_value=v
    L(r.outputs[0],b.inputs["Base Color"]); bump(N,L,b,mth(N,L,"SUBTRACT",1,r.outputs[1]),.5,.02); return m
def blush(c="#ff6f6a",a=.62):                        # 軟邊胭脂
    k=("bl",c,a)
    if k in CM: return CM[k]
    m,N,L,b=nodes(k,c,.6); g=N("VectorMath",operation="LENGTH"); q=N("SeparateXYZ"); L(N("TexCoord").outputs["Object"],q.inputs[0]); cb=N("CombineXYZ"); L(q.outputs[0],cb.inputs[0]); L(q.outputs[2],cb.inputs[1]); L(cb.outputs[0],g.inputs[0]); L(rmp(N,L,g.outputs["Value"],.15,.98,a,0),b.inputs["Alpha"]); return m
def EYM(c="#a85a24"):                                # 眼珠：深色瞳孔 + 下半發亮嘅棕色
    k=("eye",c)
    if k in CM: return CM[k]
    m,N,L,b=nodes(k,"#1a0d0a",.05,1); q=N("SeparateXYZ"); L(N("TexCoord").outputs["Object"],q.inputs[0]); x,z=q.outputs[0],q.outputs[2]; r=mth(N,L,"SQRT",mth(N,L,"ADD",mth(N,L,"MULTIPLY",x,x),mth(N,L,"MULTIPLY",z,z)))
    f=mth(N,L,"MULTIPLY",mth(N,L,"MULTIPLY",rmp(N,L,z,.30,-.65),rmp(N,L,r,.90,.74)),rmp(N,L,r,.36,.50)); cl=mixc(N,L,f,"#1a0d0a",c); L(cl,b.inputs["Base Color"]); L(cl,b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value=.25; return m
def hairM(c):
    k=("hair",c)
    if k in CM: return CM[k]
    m,N,L,b=nodes(k,c,.42,.12); q=N("SeparateXYZ"); L(N("TexCoord").outputs["Object"],q.inputs[0]); L(mixc(N,L,rmp(N,L,q.outputs[2],-.5,.6),sh(c,.85),sh(c,1.10)),b.inputs["Base Color"]); return m
def bv(o,w,sg=4):
    for p in o.data.polygons: p.use_smooth=False
    b=o.modifiers.new("b","BEVEL"); b.width=w; b.segments=sg; b.limit_method="ANGLE"; return o
def box(c,s,m,w=.06,rot=(0,0,0)):
    x,y,z=[q/2 for q in s]; o=bv(mesh("b",[(a*x,b*y,d*z) for d in(-1,1) for a,b in((-1,-1),(1,-1),(1,1),(-1,1))],[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],m),w); o.location=c; o.rotation_euler=rot; return o
def cyl(c,r,l,m,ax="z",r2=None,w=.03):
    bpy.ops.mesh.primitive_cone_add(vertices=48,radius1=r,radius2=r if r2 is None else r2,depth=l,location=c,rotation={"z":(0,0,0),"x":(0,rad(90),0),"y":(rad(90),0,0)}[ax]); o=fin(bpy.context.object,m); b=o.modifiers.new("b","BEVEL"); b.width=w; b.segments=3; b.limit_method="ANGLE"; return o
def slab(pts,y0,y1,m,w=.04):
    k=len(pts); return bv(mesh("sl",[(x,y,z) for y in (y0,y1) for x,z in pts],[tuple(range(k)),tuple(range(k,2*k))[::-1]]+[(i,k+i,k+(i+1)%k,(i+1)%k) for i in range(k)],m),w)
def lathe(p,m,c=(0,0,0),yk=1,n=56,th=0):
    L=[]
    for i in range(len(p)-1):
        a,b,c_,d=p[max(0,i-1)],p[i],p[i+1],p[min(len(p)-1,i+2)]
        for j in range(5): t=j/5; L.append(tuple(.5*((2*b[k])+(c_[k]-a[k])*t+(2*a[k]-5*b[k]+4*c_[k]-d[k])*t*t+(-a[k]+3*b[k]-3*c_[k]+d[k])*t**3) for k in (0,1)))
    L.append(p[-1]); v=[(c[0]+math.cos(i/n*math.tau)*max(0,r),c[1]+math.sin(i/n*math.tau)*max(0,r)*yk,c[2]+z) for r,z in L for i in range(n)]
    o=mesh("la",v,[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(len(L)-1) for i in range(n)],m)
    if th: o.modifiers.new("t","SOLIDIFY").thickness=th
    return o
def grp(fn,loc=(0,0,0),rot=(0,0,0),s=1):          # fn 整出嚟嘅嘢成組郁
    b=set(bpy.data.objects); fn(); e=bpy.data.objects.new("g",None); sc.collection.objects.link(e)
    for o in list(bpy.data.objects):
        if o not in b and o is not e and o.parent in (root,None): o.parent=e
    e.location=loc; e.rotation_euler=[rad(q) for q in rot]; e.scale=(s,)*3; e.parent=root; return e
def on(c,R,u,v,s=1):                               # 橢圓球面一點（度，正面＝-y）
    u,v=rad(u),rad(v); n=V((math.sin(u)*math.cos(v),-math.cos(u)*math.cos(v),math.sin(v))); return V(c)+V((n.x*R[0],n.y*R[1],n.z*R[2]))*s, V((n.x/R[0],n.y/R[1],n.z/R[2])).normalized()
def spot(c,R,u,v,ru,rv,m,dep=.03,s=1):
    p,n=on(c,R,u,v,s); return ball(p,(ru,dep,rv),m,V((0,-1,0)).rotation_difference(n).to_euler(),28)
def face(c,R,k=1,eye="dot",mouth="smile",du=21,ev=-2,cheek="#ff6f6a",look=0,ppl=0):
    B=C("#1c0f0c",.06,1); S=C("#ffffff",.4,0,1.5); L=C("#6a2a1c",.5)
    ring=lambda q,z=1.015:[on(c,R,x,y,z)[0] for x,y in q]
    for s in (-1,1):
        u=s*du+look; ru,rv=(.092*k,.120*k) if ppl else (.085*k,.105*k); au,av=math.degrees(ru/R[0]),math.degrees(rv/R[2])
        if eye=="dot":
            spot(c,R,u,ev,ru,rv,EYM(),.045*k); p,_=on(c,R,u,ev,1.0); ball(p+V((-.030*k,-.046*k,.050*k)),(.036*k,.014*k,.040*k),S,seg=20); ball(p+V((.036*k,-.042*k,-.048*k)),(.017*k,.010*k,.017*k),S,seg=12)
            if ppl: tube(ring([(u+math.sin(rad(a))*au*1.10*1,ev+math.cos(rad(a))*av*1.10) for a in (range(-62,100,18) if s>0 else range(62,-100,-18))]+[(u+s*au*1.62,ev+av*.30)],1.02),.017*k,B,rads=[.5,.8,1,1.1,1.2,1.2,1.1,1,.9,.3])
        elif eye=="happy": tube([on(c,R,u+x,ev+y,1.015)[0] for x,y in ((-9,-4),(-5,3),(0,5.5),(5,3),(9,-4))],.025*k,B,rads=[.5,1,1.2,1,.5])
        elif eye=="shut": tube([on(c,R,u+x,ev+y,1.015)[0] for x,y in ((-8,1),(-4,-3),(0,-4),(4,-3),(8,1))],.024*k,B,rads=[.7,1,1,1,.7])
        elif eye=="sick": tube([on(c,R,u+x,ev+y,1.015)[0] for x,y in ((-8,0),(0,-2),(8,0))],.026*k,B)
        if ppl:                                        # 眉
            bw=((-7,15),(0,14),(7,9)) if eye=="sick" else ((-6,13.5),(0,16.5),(6,14.5)) if mouth!="open" else ((-6,15),(0,18.5),(6,16))
            tube(ring([(u+x*s,ev+y+1) for x,y in bw]),.016*k,C(ppl if isinstance(ppl,str) else "#35201a",.6),rads=[.6,1,.4])
        spot(c,R,s*(du+15)+look*.8,ev-16,.155*k,.110*k,blush(cheek),.03*k,1.004)
    if ppl: spot(c,R,look,-11,.040*k,.030*k,C("#ffb48e",.4,.1),.030*k,1.0)
    P=lambda q:[on(c,R,x+look,y,1.015)[0] for x,y in q]
    if mouth=="smile": tube(P([(-9,-18),(-5,-22.5),(0,-24),(5,-22.5),(9,-18)]),.019*k,L,rads=[.6,1,1,1,.6])
    elif mouth=="sad": tube(P([(-8,-26),(-4,-22.5),(0,-21.5),(4,-22.5),(8,-26)]),.02*k,L,rads=[.7,1,1,1,.7])
    elif mouth=="open":                                # D 形笑口：上平下圓
        n=36;K_=6; v=[on(c,R,look,-22,1.012)[0]]; f=[]
        for j in range(1,K_+1):
            for i in range(n): t=i/n*math.tau; y=math.sin(t); v.append(on(c,R,look+math.cos(t)*11.5*j/K_,-20+(y*1.8 if y>0 else y*11.5)*j/K_,1.018-(.014 if j==K_ else 0))[0])
        f+=[(0,1+i,1+(i+1)%n) for i in range(n)]+[(1+j*n+i,1+j*n+n+i,1+j*n+n+(i+1)%n,1+j*n+(i+1)%n) for j in range(K_-1) for i in range(n)]
        mesh("mo",v,f,C("#9c1f38",.55)); spot(c,R,look,-27.3,.075*k,.036*k,C("#ff7d92",.4,.3),.016*k,1.016); tube(P([(-8.4,-19.6),(0,-20.2),(8.4,-19.6)]),.017*k,C("#ffffff",.3,.4),rads=[.6,1,.6])
    elif mouth=="o": spot(c,R,look,-23,.058*k,.066*k,C("#9c1f38",.5),.02*k,1.0); spot(c,R,look,-25,.035*k,.028*k,C("#ff7d92"),.02*k,1.01)
HR=(.66,.60,.63)
STY={"bob":(63,146,152,9),"hood":(63,100,108,9),"long":(63,196,214,8),"pig":(61,86,116,8),"bun":(47,82,116,3),"short":(56,78,120,13),"pony":(63,146,152,9)}
def sm(x,a,b): t=max(0,min(1,(x-a)/(b-a))); return t*t*(3-2*t)
def hairmesh(st,m):                                  # 由頭頂向下一束束嘅頭髮；前面係瀏海，兩邊同後面長啲
    F,SD,BK_,A=STY[st]; N=360;K=40; v=[]; lw=15 if st!="short" else 19
    for i in range(N):
        ph=i-180.0; a=abs(ph); pt=F+4*(a/50)**2-(13*math.exp(-((ph-17)/9)**2) if st not in("short","bun") else 0); w=sm(a,47,60)
        e=pt*(1-w)+w*(SD+(BK_-SD)*sm(a,85,130)); fr=(ph/lw)%1; tip=1-abs(2*fr-1)**1.7; e+=(A*(1-w)+w*(5 if st!="bun" else 2))*(tip-.55); fine=math.sin(ph*math.pi/180*88)
        for j in range(K+1):
            th=3+(e-3)*j/K; g=sm(th,12,58); r=1.075+(.045*tip**.6-.012)*g+.0045*fine*g-.045*(1-w)*sm(j/K,.72,1); pr=rad(ph+(1-sm(a,18,52))*9*(j/K)**2*(1 if st!="bun" else 0))
            if th<=90: q=math.sin(rad(th)); z=math.cos(rad(th))
            else:
                h=rad(th-90); hm=rad(max(1,e-90)); u=h/hm; q=1+(.09*math.sin(u*2.6)-.09*u**3)*min(1,hm); z=-h
            v.append((HR[0]*r*q*math.sin(pr),.02-HR[1]*r*q*math.cos(pr),HR[2]*(r*z if z>0 else z)))
    f=[(i*(K+1)+j,i*(K+1)+j+1,((i+1)%N)*(K+1)+j+1,((i+1)%N)*(K+1)+j) for i in range(N) for j in range(K)]; f.append(tuple(i*(K+1) for i in range(N)))
    o=mesh("hair",v,f,m); o.modifiers.new("t","SOLIDIFY").thickness=.045; return o
def tuft(p,d,l,r,m,droop=.35):                       # 一紮頭髮（孖辮／馬尾）
    p,d=V(p),V(d).normalized(); N=72;K=24; v=[]
    for j in range(K+1):
        t=j/K; c=p+d*l*t+V((0,0,-droop*l*t*t)); dd=(d+V((0,0,-2*droop*t))).normalized(); a=dd.cross(V((0,1,0))).normalized(); b=dd.cross(a); w=r*(math.sin(math.pi*min(1,.10+t*.90))**.7)*(1-.25*t)+.006
        for i in range(N): q=i/N*math.tau; k=w*(1+.10*abs(math.cos(q*3.5+t*1.2))); v.append(c+a*math.cos(q)*k+b*math.sin(q)*k)
    mesh("tf",v,[(j*N+i,j*N+(i+1)%N,j*N+N+(i+1)%N,j*N+N+i) for j in range(K) for i in range(N)]+[tuple(range(N)),tuple(K*N+i for i in range(N))],m)
def handm(h,d,m,op,k=1):                             # 有手指嘅手：op 張開 / 握住
    d=V(d).normalized(); f_=V((0,-1,0)); la=d.cross(f_); la=la.normalized() if la.length>.25 else V((1,0,0)); sg=1 if la.dot(V((0,0,h.z+.3))-h)>0 else -1
    ball(h,(.118*k,)*3,m,seg=28)
    if op:
        for q in (-1.5,-.5,.5,1.5): b=h+d*.06+la*q*.056; e=b+(d+la*q*.17).normalized()*(.125-.012*abs(q)); tube([b,e],.043,m); ball(e,(.043,)*3,m,seg=16)
        b=h+la*sg*.07; e=b+(d*.55+la*sg).normalized()*.10; tube([b,e],.045,m); ball(e,(.045,)*3,m,seg=16)
    else:
        for q in (-1.5,-.5,.5,1.5): ball(h+f_*.085*k+d*.045+la*q*.056*k,(.044*k,.050*k,.044*k),m,seg=16)
        ball(h+f_*.075*k-d*.04+la*sg*.075*k,(.045*k,.05*k,.045*k),m,seg=16)
def person(loc=(0,0,0),yaw=0,k=1,hair="bob",hc="#35201a",top="#ff6fa3",pants="#4a7fcb",shoe="#ff5f93",L=(-.72,-.20,.60),R=(.72,-.20,.60),lf=(0,0),rf=(0,0),eye="dot",mouth="smile",tilt=0,turn=0,nod=0,hood=0,legs=1,look=0,roll=0,lean=0,cheek="#ff8f8a",hand=None,hat=None,bag=0,extra=None,slim=0,skirt=None,star=1,hz=0,sit=0,wl=0,cape=None,pat=None,c2="#ffffff",cuff=None,bib=None,col=1):
    g=None; T=fab(top,pat,c2); P_=fab(pants,pat if pants==top else None,c2); H_=hairM(hc); CU=fab(cuff or sh(top,1.45)); cheek="#ff6f6a" if cheek=="#ff8f8a" else cheek; HD=C(hand,.6) if hand else SK(); JK="#c98d55"
    if hood: T=fab(JK); CU=fab("#a56c40")
    def w2l(p):
        if not wl: return V(p)
        d=V(p)-V(loc); a=rad(-yaw); return V((d.x*math.cos(a)-d.y*math.sin(a),d.x*math.sin(a)+d.y*math.cos(a),d.z))/k
    def body():
        up=hz
        if cape: lathe([(0,.12),(.50,.12),(.54,.20),(.50,.6),(.44,1.0),(.30,1.22),(0,1.26)],fab(cape),yk=.85)
        else:
            q=1-.12*slim; lathe([(0,.40+up*0),(.40*q,.40),(.47*q,.48),(.44*q,.72),(.36*q,1.0),(.22*q,1.18+up),(0,1.22+up)],T,yk=.8)
            tube([(math.cos(t)*.425,math.sin(t)*.34,.425) for t in [i/24*math.tau for i in range(24)]],.040,CU,True)
            if col and not hood: tube([(math.cos(t)*.235,math.sin(t)*.19-.01,1.165+up) for t in [i/20*math.tau for i in range(20)]],.045,CU,True)
            if bib:
                Bm=fab(bib); lathe([(0,.385),(.44,.385),(.488,.48),(.478,.60),(.462,.70),(.44,.70)],Bm,yk=.81); v=[]; gx,gz=14,10
                for a_ in range(gz+1):
                    for b_ in range(gx+1): u=-34+68*b_/gx; z=.64+.38*a_/gz; r_=.49-.13*sm(z,.72,1.05)-.02*sm(z,.9,1.05); v.append((math.sin(rad(u))*r_,-math.cos(rad(u))*r_*.83,z))
                mesh("bib",v,[(a_*(gx+1)+b_,a_*(gx+1)+b_+1,(a_+1)*(gx+1)+b_+1,(a_+1)*(gx+1)+b_) for a_ in range(gz) for b_ in range(gx)],Bm).modifiers.new("t","SOLIDIFY").thickness=.05
                for s in (-1,1): tube([(s*.19,-.325,.99),(s*.21,-.22,1.13),(s*.20,0,1.20),(s*.17,.24,1.08)],.045,Bm); ball((s*.19,-.355,.97),(.045,.025,.045),C("#ffd04a",.3,.5),seg=20)
                spot((0,0,.80),(.45,.375,.6),0,-9,.12,.09,fab(sh(bib,1.25)),.04)
            if hood: spot((0,0,.8),(.42,.36,.5),0,0,.20,.36,C("#ff7fa8",.7,0),.05); [tube([on((0,0,.8),(.44,.37,.5),s*24,v,1.03)[0] for v in (-38,0,34)],.026,C("#ffd98a",.3)) for s in (-1,1)]
            elif star and not bib:
                p,n=on((0,0,.80),(.42,.345,.6),0,4,1.0); pt=[(math.sin(i*math.pi/5)*(.12 if i%2==0 else .055),math.cos(i*math.pi/5)*(.12 if i%2==0 else .055)) for i in range(10)]; o=slab(pt[::-1],-.03,.03,C("#ffd04a",.35,.4),.008); o.location=p; o.rotation_euler=(rad(-12),0,0)
        if skirt: lathe([(.30,.72),(.44,.55),(.62,.30),(.60,.27),(.40,.5)],C(skirt,.6,.1))
        if legs:
            if not cape: ball((0,.0,.43),(.41-.05*slim,.33,.17),P_)
            for s,f in ((-1,lf),(1,rf)):
                an=V((s*.20,-f[0],.15+f[1])); hp=V((s*.20,0,.40)); kn=(hp+an)/2+V((0,-.05-abs(f[0])*.10,.03))
                tube([hp,kn,an],.165,SK() if skirt or cape else P_,rads=[1.1,1,.95]); shoe!="skin" and tube([an+V((0,0,.10)),an+V((0,0,.03))],.172,fab("#ffffff") if skirt else fab(sh(pants,1.35))); up_=f[0]>.45
                if shoe=="skin": ball(an+V((0,-.07,-.05)),(.13,.20,.10),SK())
                elif up_: ball(an+V((0,-.06,.03)),(.155,.11,.20),C(shoe,.4,.3)); ball(an+V((0,-.13,.03)),(.15,.05,.195),C("#ffffff"))
                else: ball(an+V((0,-.08,-.04)),(.155,.235,.115),C(shoe,.4,.3)); ball(an+V((0,-.08,-.115)),(.165,.245,.045),C("#ffffff")); ball(an+V((0,-.235,-.065)),(.115,.095,.075),C("#ffffff",.4,.2),seg=24); tube([an+V((x*.135,-.10-.03*(1-abs(x)),-.03+.105*(1-x*x)**.5)) for x in (-1,-.6,0,.6,1)],.026,C("#ffffff",.4,.2))
        for s,h in ((-1,L),(1,R)):
            if h is None: continue
            h=w2l(h); a0=V((s*.285,-.01,1.0)); mid=(a0+h)/2+V((s*.10,.02,-.10)); d=(h-mid).normalized(); M_=fab(cape) if cape else T
            if not cape: tube([a0,mid,h-d*.08],.135,M_,rads=[1.12,1.02,.95]); ball(a0,(.150,)*3,M_,seg=28); tube([h-d*.165,h-d*.075],.140,CU)
            else: tube([a0,mid,h-d*.08],.135,M_,rads=[1.12,1.05,1.05]); tube([h-d*.17,h-d*.07],.150,fab("#ffffff"))
            handm(h,d,HD,(h.z>1.22 and abs(h.x)>.68) or h.z<.76)
        if bag:
            box((0,.46,.86),(.66,.32,.74),fab(bag),.13); [tube([(s*.20,.30,1.10),(s*.235,.0,1.19),*[on((0,0,.80),(.45,.37,.6),s*46,v,1.0)[0] for v in (28,8,-12)],(s*.44,.05,.62)],.055,fab(bag)) for s in (-1,1)]
        e=grp(headf,(0,0,1.74+hz),(nod,tilt,turn))
        if extra: extra()
    def headf():
        o=(0,0,0); ball(o,HR,SK(),seg=64)
        if hair in("short","baby","bun","pig") and not hood: [(ball((s*.655,.05,-.07),(.095,.085,.135),SK(),seg=24),ball((s*.70,-.005,-.07),(.045,.04,.08),C("#ffa585",.6),seg=20)) for s in (-1,1)]
        face(o,HR,1.05,eye,mouth,look=look,cheek=cheek,ppl="#8a8a99" if hc=="#e4e4ee" else "#4a2c20")
        if hair=="baby": [tube([(x*.3,-.02,.60),(x*.6+.03,-.09,.60+l*.75),(x+.10,-.16,.60+l),(x+.13,-.22,.60+l*.75)],.045,H_,rads=[1.2,1,.7,.2]) for x,l in ((0,.24),(-.10,.15),(.12,.14))]
        else: ball((0,.12,.07),(.675,.55,.62),H_,seg=48); hairmesh("hood" if hood or hat=="towel" else hair,H_)
        if hair=="pig" and not hood:
            for s in (-1,1): tuft((s*.60,.06,.30),(s*1,-.05,.28),.60,.205,H_,.75); tube([(s*.64+math.cos(t)*.03,.06+math.cos(t)*.10,.315+math.sin(t)*.10) for t in [i/12*math.tau for i in range(12)]],.045,C("#ff6fa3",.4,.3),True)
        elif hair=="bun": ball((0,.10,.78),(.27,.26,.23),H_); [tube([(math.cos(t)*.272*math.cos(w_),.10+math.cos(t)*.262*math.sin(w_),.78+math.sin(t)*.232) for t in [i/16*math.tau for i in range(16)]],.018,H_,True) for w_ in (.2,.8,1.4,2.0,2.6)]; tube([(math.cos(t)*.19,.10+math.sin(t)*.18,.645) for t in [i/16*math.tau for i in range(16)]],.05,C("#ff6fa3",.5,.2),True)
        if star and hair in("bob","long","pig") and not hood and not hat:      # 同一個女仔：星星髮夾
            pt=[(math.sin(i*math.pi/5)*(.13 if i%2==0 else .06),math.cos(i*math.pi/5)*(.13 if i%2==0 else .06)) for i in range(10)]; p_,n_=on(o,HR,42,34,1.17); s_=slab(pt[::-1],-.03,.03,C("#ffd04a",.3,.5),.012); s_.location=p_; s_.rotation_euler=V((0,-1,0)).rotation_difference(n_).to_euler()
        if hood:
            J=fab(JK); ball((0,.20,.06),(.80,.64,.78),J,seg=64); tube([(math.cos(t)*.665,-.22-.05*math.sin(t),math.sin(t)*.655+.02) for t in [i/28*math.tau for i in range(28)]],.105,J,True)
            for s in (-1,1): ball((s*.68,.02,.66),(.28,.15,.28),fab("#a5684a")); ball((s*.69,-.10,.65),(.18,.08,.18),fab("#f7dfbd"))
        if hat=="chef": cyl((0,.05,.62),.50,.24,C("#ffffff",.6),w=.05); [ball((math.cos(t)*.32,.05+math.sin(t)*.28,.92),(.30,.28,.25),C("#ffffff",.6)) for t in [i/6*math.tau for i in range(6)]]; ball((0,.05,1.02),(.36,.34,.26),C("#ffffff",.6))
        if hat=="foam": [ball((x,y,z),(r,)*3,C("#ffffff",.5),seg=24) for x,y,z,r in ((0,0,.68,.26),(-.26,-.05,.60,.2),(.27,-.03,.60,.21),(.05,-.12,.86,.17),(-.12,-.28,.56,.15),(.16,-.28,.56,.14))]
        if hat=="towel": ball((0,.20,.07),(.79,.64,.77),fab(cape),seg=64); tube([(math.cos(t)*.66,-.20,math.sin(t)*.64+.02) for t in [i/28*math.tau for i in range(28)]],.10,C("#ffffff",.95,0),True); [(ball((s*.60,.02,.70),(.25,.14,.25),fab(cape)),ball((s*.61,-.10,.69),(.15,.06,.15),C("#ffffff",.95,0))) for s in (-1,1)]
        if hat=="cool": box((0,-.52,.30),(.52,.10,.24),C("#7fd0ff",.25,.6),.06,(rad(-24),0,0))
        if hat=="glasses": [tube([on(o,HR,s*21+math.cos(t)*13,-3+math.sin(t)*13,1.06)[0] for t in [i/16*math.tau for i in range(16)]],.022,C("#7a4ad0",.3,.5),True) for s in (-1,1)]; tube([on(o,HR,u,-1,1.07)[0] for u in (-8,0,8)],.02,C("#7a4ad0",.3,.5))
    return grp(body,loc,(lean,roll,yaw),k)
# ===== 佈景 =====
def sky(c0,c1,z0=-1,z1=5,y=9):                      # c0 下 c1 上
    CM.pop("sky",0); m=bpy.data.materials.new("sky"); m.use_nodes=True; t=m.node_tree; t.nodes.clear(); e=t.nodes.new("ShaderNodeEmission"); o=t.nodes.new("ShaderNodeOutputMaterial"); g=t.nodes.new("ShaderNodeNewGeometry"); s=t.nodes.new("ShaderNodeSeparateXYZ"); r=t.nodes.new("ShaderNodeMapRange"); x=t.nodes.new("ShaderNodeMix"); x.data_type="RGBA"
    r.inputs[1].default_value=z0; r.inputs[2].default_value=z1; x.inputs[6].default_value=lin(c0); x.inputs[7].default_value=lin(c1); t.links.new(g.outputs["Position"],s.inputs[0]); t.links.new(s.outputs[2],r.inputs[0]); t.links.new(r.outputs[0],x.inputs[0]); t.links.new(x.outputs[2],e.inputs[0]); t.links.new(e.outputs[0],o.inputs[0])
    return mesh("sky",[(-16,y,-8),(16,y,-8),(16,y,14),(-16,y,14)],[(0,1,2,3)],m)
def plane(m,z=0): return box((0,3,z-.1),(30,26,.2),m,.01)
def room(wall="#ffe3b8",floor="#d99a5b",skirt="#ffffff",y=1.7,rug=None,dado=1):     # 牆紙直間 + 護牆板 + 木地板 + 地氈
    k=("wp",wall)
    if k not in CM:
        m,N,L,b=nodes(k,wall,.9); q=N("SeparateXYZ"); L(N("NewGeometry").outputs["Position"],q.inputs[0]); g=rmp(N,L,mth(N,L,"FRACT",mth(N,L,"MULTIPLY",q.outputs[0],2.2)),.48,.52); L(mixc(N,L,g,wall,sh(wall,1.35)),b.inputs["Base Color"])
    box((0,y+.1,3),(16,.2,8),CM[k],.01); plane(bricks(sh(floor,1.12),sh(floor,.92),sh(floor,.62),1.9,.42,"xy",.5,.010,.42,.25))
    if dado: W=C(sh(wall,1.72),.6,.1); [box((x*.46,y-.02,.52),(.425,.07,.86),W,.03) for x in range(-9,10)]; box((0,y-.05,1.0),(16,.12,.09),C(skirt,.5,.2),.03)
    box((0,y-.05,.12),(16,.12,.24),C(skirt,.5,.2),.03)
    if rug: ball((0,-.15,.0),(1.75,.95,.035),fab(rug)); ball((0,-.15,.012),(1.50,.78,.036),fab(sh(rug,1.55))); ball((0,-.15,.024),(1.32,.66,.036),fab(rug))
def window(x,z,y=1.62,c="#a9e2ff",sun=0,s=1.3,cur="#ff9db8"):                      # 窗外有天、山、雲；兩邊窗簾
    k=("wv",z,s)
    if k not in CM:
        m,N,L,b=nodes(k,c,1); q=N("SeparateXYZ"); L(N("NewGeometry").outputs["Position"],q.inputs[0]); cl=mixc(N,L,rmp(N,L,q.outputs[2],z-s*.5,z+s*.5),"#e4f7ff","#7cc8f8"); L(cl,b.inputs["Base Color"]); L(cl,b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value=.55
    W=C("#ffffff",.4,.3); box((x,y,z),(s+.02,.06,s+.02),CM[k],.01); [box((x+a*s*.53,y-.05,z),(.11,.16,s+.20),W,.03) for a in (-1,1)]; [box((x,y-.05,z+a*s*.53),(s+.20,.16,.11),W,.03) for a in (-1,1)]; box((x,y-.12,z-s*.58),(s+.40,.30,.09),W,.03)
    G=C("#8fd968",.9,0,.15); ball((x-.18*s,y-.03,z-.44*s),(.30*s,.02,.18*s),G); ball((x+.24*s,y-.035,z-.46*s),(.25*s,.02,.13*s),C("#74c94f",.9,0,.12)); [ball((x+(a-.18)*s,y-.03,z+(b+.24)*s),(r*s,.015,r*s*.8),C("#ffffff",.9,0,.35),seg=20) for a,b,r in ((0,0,.09),(-.10,-.02,.06),(.10,-.02,.065))]
    if sun: ball((x+.20*s,y-.045,z+.10*s),(.21,.03,.21),C("#ffc91f",.5,0,.7)); [tube([(x+.20*s+math.cos(t)*.25,y-.045,z+.10*s+math.sin(t)*.25),(x+.20*s+math.cos(t)*.31,y-.045,z+.10*s+math.sin(t)*.31)],.018,C("#ffc91f",.5,0,.7)) for t in [q/10*math.tau for q in range(10)]]
    box((x,y-.08,z),(.06,.06,s),W,.01); box((x,y-.08,z),(s,.06,.06),W,.01)
    if cur:
        tube([(x-s*.80,y-.24,z+s*.72),(x+s*.80,y-.24,z+s*.72)],.035,wood("#b9783f",1,0)); [ball((x+a*s*.82,y-.24,z+s*.72),(.07,)*3,C("#ffd04a",.3,.5),seg=20) for a in (-1,1)]
        for a in (-1,1):
            v=[];n=60;K_=24
            for j in range(K_+1):
                t=j/K_; zz=z+s*.70-t*s*1.42; w=s*.36*(1-.52*math.exp(-((t-.62)/.16)**2)); 
                for i in range(n+1): e=i/n; v.append((x+a*(s*.76-w*e),y-.24+.035*math.sin(e*31),zz))
            mesh("cu",v,[(j*(n+1)+i,j*(n+1)+i+1,(j+1)*(n+1)+i+1,(j+1)*(n+1)+i) for j in range(K_) for i in range(n)],fab(cur)).modifiers.new("t","SOLIDIFY").thickness=.02
            box((x+a*(s*.76-s*.09),y-.25,z+s*.70-.62*s*1.42),(s*.24,.12,.07),C("#ffd04a",.4,.3),.03)
def pic(x,z,k="cat",w=.62,y=1.62):                                                  # 掛牆畫
    box((x,y-.02,z),(w,.10,w),wood("#c98a4e"),.04); box((x,y-.08,z),(w*.80,.03,w*.80),C({"cat":"#bfe8ff","flower":"#fff0c4","boat":"#c9f0ff"}[k],.7,0),.01); Y=y-.11; q=w/.62
    if k=="cat": O=C("#ff9d3f",.6); ball((x,Y,z-.03),(.15*q,.03,.13*q),O); [slab([(x+a*.13*q-.05*q,z+.05*q),(x+a*.13*q+.05*q,z+.05*q),(x+a*.13*q,z+.17*q)],Y-.02,Y+.01,O,.01) for a in (-1,1)]; [ball((x+a*.055*q,Y-.03,z-.01),(.018*q,.01,.024*q),C("#1c0f0c"),seg=12) for a in (-1,1)]; ball((x,Y-.03,z-.05*q),(.018*q,.01,.013*q),C("#ff6f8a"),seg=12)
    if k=="flower": [ball((x+math.cos(t)*.10*q,Y,z+.03+math.sin(t)*.10*q),(.065*q,.02,.065*q),C("#ff7fa8"),seg=16) for t in [i/6*math.tau for i in range(6)]]; ball((x,Y-.02,z+.03),(.06*q,.02,.06*q),C("#ffd04a"),seg=16); tube([(x,Y,z-.08*q),(x,Y,z-.22*q)],.018,C("#4fae3a"))
    if k=="boat": slab([(x-.16*q,z-.08*q),(x-.10*q,z-.17*q),(x+.10*q,z-.17*q),(x+.16*q,z-.08*q)][::-1],Y-.02,Y+.01,C("#e8503f"),.01); slab([(x-.01,z-.05*q),(x-.01,z+.18*q),(x-.14*q,z-.05*q)],Y-.02,Y+.01,C("#ffffff"),.005); slab([(x+.02,z-.05*q),(x+.13*q,z-.05*q),(x+.02,z+.13*q)],Y-.02,Y+.01,C("#ffd04a"),.005)
def shelf(x,z,w=1.2,it="toy",y=1.45):                                               # 層架 + 擺設
    box((x,y,z),(w,.36,.07),wood("#d9a066"),.02); [box((x+a*w*.36,y+.10,z-.10),(.06,.16,.16),wood("#d9a066"),.02) for a in (-1,1)]; h=z+.035
    if it=="toy":
        x0=x-w*.40
        for i,(c,t,g) in enumerate((("#ff6b6b",.09,.36),("#4a90f0",.07,.42),("#ffc02e",.10,.33),("#5fc244",.07,.39))): box((x0,y-.02,h+g/2),(t,.24,g),C(c,.5,.2),.015); x0+=t+.015
        T=fab("#c98d55"); X=x+w*.22; ball((X,y,h+.13),(.13,.11,.14),T,seg=28); ball((X,y-.02,h+.33),(.13,.12,.12),T,seg=28); [ball((X+a*.10,y,h+.43),(.05,.04,.05),T,seg=16) for a in (-1,1)]; ball((X,y-.13,h+.30),(.055,.03,.045),fab("#f7dfbd"),seg=16); [ball((X+a*.05,y-.135,h+.36),(.016,)*3,C("#1c0f0c",.1,1),seg=12) for a in (-1,1)]
    if it=="jar":
        for i,(c,g) in enumerate((("#ff9d5a",.30),("#8fd968",.38),("#ff7fa8",.26),("#ffd04a",.34))): X=x-w*.36+i*w*.24; cyl((X,y,h+g/2),.105,g,C(c,.25,.7),w=.03); cyl((X,y,h+g+.03),.095,.06,wood("#b9783f"),w=.015); box((X,y-.105,h+g*.45),(.10,.02,.10),C("#ffffff",.7),.01)
    if it=="bath":
        for i,(c,g) in enumerate((("#ff9cc0",.32),("#8fd968",.26),("#ffffff",.22))): X=x-w*.32+i*w*.22; cyl((X,y,h+g/2),.085,g,C(c,.25,.6),w=.04); cyl((X,y,h+g+.04),.035,.09,C("#ffffff"),w=.01)
        for i,c in enumerate(("#ffb3c9","#ffffff","#8fd3ff")): box((x+w*.30,y,h+.05+i*.095),(.34,.28,.09),fab(c),.04)
def pot(x,y,s=1,c="#ff8a5a",z=0):                                                   # 盆栽
    def f():
        lathe([(0,0),(.17,0),(.23,.30),(.26,.31),(.26,.38),(.20,.38),(0,.34)],C(c,.5,.2)); random.seed(3)
        for i in range(13): t=i*2.4; leaf((0,0,.36),(math.cos(t),math.sin(t)*.7,1.0+random.uniform(0,1.3)),random.uniform(.42,.66),.085,("#4fae3a","#6fcb45","#3f9f45")[i%3],.02)
    grp(f,(x,y,z),s=s)
def cloud(x,y,z,s=1,c="#ffffff"): [ball((x+a*s,y+d*s,z+b*s),(r*s,r*s*.7,r*s*.86),C(c,.95,0,.12),seg=28) for a,b,r,d in ((0,.04,.46,0),(-.46,-.06,.32,.05),(.48,-.05,.35,.05),(.22,.22,.36,.1),(-.20,.20,.33,.1),(-.80,-.14,.19,.08),(.84,-.13,.20,.08),(0,-.12,.40,-.05))]
def leaves(P,n,m,sz=.13,seed=1):                                                    # 好多塊細葉貼喺球面 → 蓬鬆樹冠
    rn=random.Random(seed); v=[]; f=[]
    for c,r in P:
        for i in range(int(n*r*r)):
            z=rn.uniform(-.8,1); t=rn.uniform(0,math.tau); q=math.sqrt(1-z*z); d=V((q*math.cos(t),q*math.sin(t),z)); 
            if d.y>.55: continue
            a=d.cross(V((rn.uniform(-1,1),rn.uniform(-1,1),rn.uniform(-1,1)))).normalized(); b=d.cross(a); o=V(c)+d*r*rn.uniform(.97,1.07); a=(a+d*.45).normalized(); L_=sz*rn.uniform(.8,1.25); k=len(v)
            v+=[o-a*L_*.5,o+b*L_*.33+d*.02,o+a*L_*.65+d*.03,o-b*L_*.33+d*.02]; f.append((k,k+1,k+2,k+3))
    return mesh("lv",v,f,m)
def tree(x,y,s=1,c=("#3f9f3a","#5fc24a","#8ada62"),z=0,fruit=None):
    def f():
        tube([(0,0,-.1),(.02,0,.5),(0,0,1.2)],.17,wood("#8a5a34",1,2,0),rads=[1.45,.95,.8]); [tube([(0,0,.85),(a*.35,0,1.25)],.08,wood("#8a5a34",1,2,0)) for a in (-1,1)]
        P=[((0,0,1.95),.62),((-.50,-.05,1.55),.48),((.52,-.05,1.58),.50),((0,-.28,1.50),.50),((-.30,-.05,2.05),.42),((.34,-.05,2.08),.42)]
        [ball(p,(r*.97,)*3,C(c[0],.8,0),seg=28) for p,r in P]; leaves(P,520,C(c[1],.6,0)); leaves([((p[0],p[1],p[2]+.05),r) for p,r in P],190,C(c[2],.6,0),.13,2)
        if fruit: [ball((a,b,h),(.085,)*3,C(fruit,.3,.5),seg=20) for a,b,h in ((-.5,-.55,1.5),(.1,-.80,1.45),(.55,-.55,1.75),(-.15,-.60,1.98),(.32,-.62,1.28))]
    grp(f,(x,y,z),s=s)
def bush(x,y,s=1,z=0,c=("#3f9f3a","#63c84c","#94de6a")): P=[((0,0,.25),.36),((-.36,.03,.17),.27),((.38,.03,.18),.28)]; grp(lambda:([ball(p,(r*.96,)*3,C(c[0],.8,0),seg=24) for p,r in P],leaves(P,620,C(c[1],.6,0),.11),leaves(P,220,C(c[2],.6,0),.11,2)),(x,y,z),s=s)
def grass(zf,x0,x1,y0,y1,n,h=.13,c=("#4fa83a","#7ccc4a","#a5e066"),no=None,seed=7,w=.016):  # 一條條草；zf(x,y)＝地面高度，no(x,y)＝唔生草嘅地方
    rn=random.Random(seed); B=[([],[]) for _ in c]
    for i in range(n):
        x,y=rn.uniform(x0,x1),rn.uniform(y0,y1)
        if no and no(x,y): continue
        z=zf(x,y)
        if z is None: continue
        v,f=B[rn.choices(range(len(c)),(3,4,2)[:len(c)])[0]]; H_=h*rn.uniform(.6,1.25); a=rn.uniform(-.6,.6)*H_; b=rn.uniform(-.5,.2)*H_; q=w*rn.uniform(.8,1.3); k=len(v)
        v+=[(x-q,y,z-.02),(x+q,y,z-.02),(x+q*.7+a*.35,y+b*.3,z+H_*.6),(x-q*.7+a*.35,y+b*.3,z+H_*.6),(x+a,y+b,z+H_)]; f+=[(k,k+1,k+2,k+3),(k+3,k+2,k+4)]
    for (v,f),q in zip(B,c): v and nob(mesh("gr",v,f,C(q,.7,0)))
def nob(o): o.visible_diffuse=False; return o
def hill(c,r,col): nob(ball(c,r,grain(sh(col,.93),sh(col,1.12),2.5,.95,.1),seg=96)); return lambda x,y:(lambda q:None if q>.93 else c[2]+r[2]*math.sqrt(1-q))(((x-c[0])/r[0])**2+((y-c[1])/r[1])**2)
def fence(x0,x1,y,z=0,c="#ffffff"):
    n=int((x1-x0)/.30); [box(((x0+x1)/2,y+.05,z+h),(x1-x0,.05,.08),C(c,.6,.1),.02) for h in (.22,.48)]; [slab([(x0+i*.30-.08,z),(x0+i*.30+.08,z),(x0+i*.30+.08,z+.58),(x0+i*.30,z+.70),(x0+i*.30-.08,z+.58)],y-.03,y+.03,C(c,.6,.1),.02) for i in range(n+1)]
def flowerS(x,y,c="#ff6fa8",s=1,z=0):
    def f(): tube([(0,0,0),(.02,0,.2),(0,0,.40)],.022,C("#3f9f35")); leaf((0,0,.10),(1,-.2,.9),.20,.05,"#5fbf40",.015); leaf((0,0,.14),(-1,-.2,.9),.18,.05,"#5fbf40",.015); [ball((math.cos(t)*.095,-.03,.47+math.sin(t)*.095),(.085,.028,.055),C(c,.5,.1),(0,-t,0),seg=20) for t in [i/6*math.tau for i in range(6)]]; ball((0,-.06,.47),(.055,.035,.055),C("#ffc83a",.7),seg=20)
    grp(f,(x,y,0+z),s=s)
def meadow(no=None,fn=1,tr=1):
    sky("#d9f4ff","#5ab8f2"); nob(plane(grain("#6cbf48","#86d058",3,.95,.1))); a=hill((-3.4,6.5,-1.0),(4.4,2,2.3),"#8fd968"); b=hill((3.4,6.8,-1.0),(4.4,2,2.1),"#9be073"); cloud(-1.6,8.4,4.0,.85); cloud(2.2,8.6,4.7,.95)
    grass(lambda x,y:0,-3.2,3.2,-2.2,3.4,15000,.12,no=no); grass(lambda x,y:0,-5,5,3.4,5.5,3500,.16,no=no)
    if tr: tree(-2.75,5.6,.85,z=.3); tree(3.2,6.0,.7,z=.35)
    if fn: fence(-4.5,-.9,3.0) if fn==1 else fence(-4.5,4.5,3.0)
    rn=random.Random(4)
    for i in range(16):
        x,y=rn.uniform(-2.6,2.6),rn.uniform(.9,2.8)
        if not(no and no(x,y)): flowerS(x,y,rn.choice(("#ff6fa8","#ffffff","#ffb531","#b98af0")),.62)
def bed(c="#4a90f0",sick=0):
    W=wood("#d08a4a"); box((0,1.05,.95),(2.5,.18,1.9),W,.14); box((0,.93,1.20),(2.1,.06,1.1),wood("#dd9c5e"),.10); [ball((a*1.17,1.03,1.95),(.13,)*3,W) for a in (-1,1)]; box((0,-.45,.35),(2.3,2.9,.36),W,.08); box((0,-.45,.62),(2.16,2.8,.30),fab("#ffffff"),.12)
    ball((0,.72,1.05),(.88,.26,.44),fab("#ffffff")); box((0,-1.0,.86),(2.34,1.75,.36),fab(c),.16); box((0,-.13,.98),(2.38,.36,.22),fab("#ffffff"),.10); box((0,-1.885,.72),(2.30,.05,.12),fab(sh(c,1.5)),.03)
    [ball((x,-1.0+y,1.040),(.11,.11,.014),fab("#ffe36b"),seg=20) for x,y in ((-.85,-.50),(-.42,-.12),(0,-.50),(.42,-.12),(.85,-.50),(-.85,.25),(0,.25),(.85,.25))]
    [ball((x,-1.885,.86),(.075,.012,.075),fab("#ffe36b"),seg=16) for x in (-.9,-.45,0,.45,.9)]
def table(c="#e6a45e",y=-.85,z=.78,cloth=None):
    box((0,y,z),(3.0,1.15,.14),wood(c),.06); box((0,y-.50,z-.15),(2.6,.06,.16),wood(sh(c,.9)),.02); [box((x,y,z/2),(.17,.17,z),wood(sh(c,.95),1,2),.04) for x in (-1.25,1.25)]
    if cloth: box((0,y-.05,z+.075),(1.35,.92,.02),fab(cloth,"check","#ffffff",6),.008)
def bowl(x,y,z,c="#ff6b5e",r=.34,fill=None):
    lathe([(0,0),(r*.5,0),(r*.85,r*.3),(r,r*.75),(r*.93,r*.75),(r*.8,r*.4),(0,r*.35)],C(c,.3,.6),(x,y,z)); fill and ball((x,y,z+r*.56),(r*.86,r*.86,r*.16),C(fill,.5))
def sink(x,y): lathe([(0,0),(.30,0),(.26,.10),(.16,.3),(.18,.62),(.30,.72)],C("#ffffff",.25,.7),(x,y,0)); lathe([(0,.70),(.40,.72),(.62,.92),(.66,1.02),(.58,1.02),(.48,.90),(0,.84)],C("#ffffff",.25,.7),(x,y,0)); S=C("#b9c6d8",.2,.7); tube([(x,y+.55,.98),(x,y+.55,1.42),(x,y+.36,1.55),(x,y+.12,1.50),(x,y+.10,1.40)],.06,S); [ball((x+s*.24,y+.52,1.08),(.10,.08,.08),C(c),seg=20) for s,c in ((-1,"#ff5a5a"),(1,"#4aa0ff"))]
def tiles(c="#bfeaf5",l="#ffffff",f="#f3d9b4"):
    y=1.7; box((0,y+.1,3),(16,.2,8),bricks(c,sh(c,1.22),l,.40,.40,"xz",0,.014),.01); box((0,y-.02,1.12),(16,.08,.16),C(sh(c,.80),.25,.7),.03); plane(bricks("#ffffff",sh(c,1.35),"#d5e3ea",.52,.52,"xy",0,.010,.3,.5)); box((0,y-.05,.10),(16,.12,.20),C("#ffffff",.4,.4),.03)
def mirror(x,z,y=1.55): box((x,y,z),(1.10,.10,1.2),wood("#e0a468"),.12); box((x,y-.06,z),(.92,.04,1.02),C("#cfeefc",.08,1,.22),.08); [slab([(x+a-.05,z-.30),(x+a+.05,z-.30),(x+a+.33,z+.32),(x+a+.23,z+.32)],y-.09,y-.075,C("#f4fcff",.3,0,.5),.004) for a in (-.30,-.12)]
def mat_(x,y,c="#ff9cc0",r=.75): ball((x,y,.0),(r,r*.55,.045),fab(c)); ball((x,y,.014),(r*.82,r*.42,.045),fab(sh(c,1.5)))
def water(x,y,z0,z1): tube([(x,y,z1),(x,y,z0)],.06,C("#5cc4ff",.1,1,.15))
def bub(P): [ball((x,y,z),(r,)*3,C("#ffffff",.25,.8),seg=24) for x,y,z,r in P]
def spark(P): 
    for x,y,z,r in P: o=slab([(math.sin(i*math.pi/4)*(r if i%2==0 else r*.3),math.cos(i*math.pi/4)*(r if i%2==0 else r*.3)) for i in range(8)][::-1],-.02,.02,C("#fff3a0",.4,0,.8),.004); o.location=(x,y,z)
def brush(p,q): tube([p,q],.032,C("#ff5f93")); 
def leaf(p,d,l,w,c="#55b83f",th=.05,up=(0,1,0)):
    p,d=V(p),V(d).normalized(); x=d.cross(V(up)).normalized(); l>.5 and th>.04 and tube([p+d*l*t-V((0,0,.12*l*t*t))-x.cross(d)*(.06*l+.035) for t in (.04,.35,.65,.94)],.013,C(sh(c,1.4),.6),rads=[1.2,1,.8,.3]); n_=x.cross(d); v=[];f=[]; n=12
    for i in range(n+1): t=i/n; b=p+d*l*t-V((0,0,.12*l*t*t)); q=w*math.sin(math.pi*min(1,t*.95+.05))**.8; v+=[b-x*q,b-n_*.06*l,b+x*q]
    for i in range(n): f+=[(3*i,3*i+1,3*i+4,3*i+3),(3*i+1,3*i+2,3*i+5,3*i+4)]
    o=mesh("leaf",v,f,C(c,.5),1); o.modifiers.new("t","SOLIDIFY").thickness=th; return o
def arrow(x,y,z,s):                                 # 左望右望箭嘴
    o=slab([(-.34,-.09),(.05,-.09),(.05,-.24),(.36,0),(.05,.24),(.05,.09),(-.34,.09)] if s>0 else [(.34,.09),(-.05,.09),(-.05,.24),(-.36,0),(-.05,-.24),(-.05,-.09),(.34,-.09)],-.05,.05,C("#ff8a1f",.35,.4,.25),.03); o.location=(x,y,z)
CAM=dict(loc=(0,-10,2.5),tgt=(0,0,1.18),w=3.7); LIGHT=dict(key=560,col=(1,.95,.87),world=.62,wc=(.93,.95,1,1))
# ===== 12 個故事 =====
def bigleaf():                                      # 一塊大葉：中間葉脈、邊微微翹起
    v=[];f=[];n=60;K_=16
    for i in range(n+1):
        t=i/n; x=-1.62+3.24*t; w=.62*math.sin(math.pi*min(1,.03+t*.97))**.62*(1-.18*t)
        for j in range(K_+1): e=j/K_*2-1; v.append((x,w*e*(1+.03*math.sin(t*60)*abs(e)),.17*e*e+.20*(t-.5)**2*2-.02*abs(math.sin(t*32+abs(e)*5))*(1-abs(e))))
    f=[(i*(K_+1)+j,(i+1)*(K_+1)+j,(i+1)*(K_+1)+j+1,i*(K_+1)+j+1) for i in range(n) for j in range(K_)]; mesh("bl",v,f,C("#5fc244",.45,.3)).modifiers.new("t","SOLIDIFY").thickness=.035
    q=C("#a8e67a",.6); tube([(-1.62,0,.12),(-.8,0,.055),(0,0,.03),(.8,0,.055),(1.58,0,.12)],.024,q,rads=[1.3,1.2,1,.8,.3]); [tube([(x,0,.05),(x+.20,a*.24,.075),(x+.36,a*.46,.14)],.012,q,rads=[1,.8,.2]) for x in (-1.2,-.8,-.4,0,.4,.8) for a in (-1,1)]
def worm(): 
    M_=C("#ff9aa5",.45,.3); tube([(-.34,0,-.05),(-.16,-.02,.07),(.02,-.02,-.05),(.20,-.03,.08)],.085,M_,rads=[.5,1,1,1.1]); c=(.24,-.05,.12); ball(c,(.13,.12,.125),M_,seg=28); face(c,(.13,.12,.125),.24)
def kelp(x,y,h,c):
    v=[];n=30
    for i in range(n+1): t=i/n; w=.085*math.sin(math.pi*min(1,.12+t*.88))**.6; cx=x+.10*math.sin(t*7+x*5)*(.3+t); v+=[(cx-w,y,-.5+(h+.5)*t),(cx,y-.03,-.5+(h+.5)*t),(cx+w,y,-.5+(h+.5)*t)]
    mesh("k",v,[(3*i+a,3*i+a+1,3*i+a+4,3*i+a+3) for i in range(n) for a in (0,1)],C(c,.45,.3)).modifiers.new("t","SOLIDIFY").thickness=.025
def coral(x,y,c,k):
    M_=C(c,.7,.1); rn=random.Random(int(x*10)+20)
    def br(p,d,l,r,q):
        e=p+d*l; tube([p,(p+e)/2+V((rn.uniform(-.03,.03),0,0)),e],r,M_,rads=[1.1,1,.9]); ball(e,(r*1.0,)*3,M_,seg=14)
        if q: [br(e,(d+V((a,rn.uniform(-.2,.2),.25))).normalized(),l*.78,r*.8,q-1) for a in (-.65,.65)]
    grp(lambda:br(V((0,0,0)),V((0,0,1)),.34,.075,2),(x,y,-.47),s=k)
def rays_(x,w):
    m=bpy.data.materials.new("ray"); m.use_nodes=True; b=m.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value=(0,0,0,1); b.inputs["Emission Color"].default_value=lin("#e8ffff"); b.inputs["Emission Strength"].default_value=1; b.inputs["Alpha"].default_value=.10
    o=mesh("ray",[(x,4.2,4.5),(x+w,4.2,4.5),(x+w*2.2+1.0,4.2,-.4),(x+1.0,4.2,-.4)],[(0,1,2,3)],m); o.visible_shadow=False; o.visible_diffuse=False
def car():                                            # 停定喺斑馬線後面等嘅車（車頭向住我哋）
    R0=C("#ff5a4a",.2,.8); box((0,0,.42),(1.25,1.9,.46),R0,.16); box((0,.15,.82),(1.02,1.05,.50),R0,.18); box((0,-.36,.84),(.86,.08,.34),C("#bfeaff",.1,1),.05); [ball((a*.43,-.94,.46),(.13,.05,.13),C("#fff6c8",.2,.6,.5),seg=24) for a in (-1,1)]; box((0,-.96,.30),(.55,.05,.13),C("#ffffff",.3,.5),.03); [cyl((a*.58,b,.20),.22,.20,C("#2a2f3a",.7,0),"x") for a in (-1,1) for b in (-.6,.6)]; tube([(-.22,-.97,.47),(0,-.98,.42),(.22,-.97,.47)],.02,C("#8a2a20"))
def cat():
    F_=fab("#ffb25a"); W=fab("#fff3dc"); lathe([(0,0),(.40,0),(.44,.14),(.34,.52),(.20,.74),(0,.78)],F_); spot((0,0,.36),(.42,.42,.4),0,0,.20,.26,W,.05); H_=(.40,.35,.34); c=(0,-.10,.98); ball(c,H_,F_); [slab([(a*.24-.13,1.18),(a*.24+.13,1.18),(a*.30,1.46)],-.12,-.02,F_,.02) for a in (-1,1)]
    face(c,H_,.62,"happy","smile"); [tube([(a*.10,-.38,.30),(a*.12,-.44,.06)],.09,F_) or ball((a*.12,-.48,.05),(.10,.12,.07),W,seg=20) for a in (-1,1)]; tube([(.36,.12,.08),(.62,.05,.10),(.70,-.1,.34),(.60,-.12,.52)],.07,F_)
def wing(pts,m1,m2,y=.1,r=.0):                       # 蝴蝶翼：深色邊 + 鮮色心
    def sp(P,k,c): return [((x-c[0])*k+c[0],(z-c[1])*k+c[1]) for x,z in P]
    P=[];n=len(pts)
    for i in range(n):
        a,b,c_,d=pts[i-1],pts[i],pts[(i+1)%n],pts[(i+2)%n]
        for j in range(8): t=j/8; P.append(tuple(.5*(2*b[k]+(c_[k]-a[k])*t+(2*a[k]-5*b[k]+4*c_[k]-d[k])*t*t+(-a[k]+3*b[k]-3*c_[k]+d[k])*t**3) for k in (0,1)))
    if sum(P[i-1][0]*P[i][1]-P[i][0]*P[i-1][1] for i in range(len(P)))>0: P=P[::-1]
    c=(sum(q[0] for q in P)/len(P),sum(q[1] for q in P)/len(P)); slab(P,y-.03,y+.03,m1,.02); slab(sp(P,.80,c),y-.055,y,m2,.02); return c
def scene(n):
    s,i=n.rstrip("1234"),int(n[-1]); cam=dict(CAM); li=dict(LIGHT); GIRL=dict(hair="bob"); PJ=dict(top="#7dbcff",pants="#7dbcff",pat="stripe",cuff="#ffffff")
    if s=="m":
        if i==1: room("#ffe6bf","#d99a5b"); window(-1.15,2.55,sun=1); shelf(1.25,2.35,1.0); pot(1.62,1.25,1.15); bed(); person((0,.28,.42),**GIRL,**PJ,legs=0,L=(-.98,-.12,1.62),R=(.98,-.12,1.62),eye="happy",mouth="open"); cam.update(tgt=(0,0,1.45),w=3.6)
        if i==2:
            tiles(); mirror(1.0,2.45); shelf(-1.25,2.62,1.0,"bath"); mat_(-.35,-.15,"#ffd04a"); sink(1.0,.1)
            person((-.35,-.1,0),14,**GIRL,**PJ,shoe="#ffd04a",L=(-.62,-.45,.95),R=(.44,-.80,1.34),mouth="o",extra=lambda:(tube([(.50,-.82,1.34),(.08,-.75,1.47)],.035,C("#ff4f8b")),box((.10,-.72,1.50),(.17,.09,.09),C("#ffffff"),.02),bub([(-.03,-.63,1.42,.07),(.07,-.64,1.39,.055),(-.10,-.62,1.46,.045)]),lathe([(0,0),(.11,0),(.13,.26),(.11,.26),(0,.2)],C("#ffb531"),(-.62,-.58,.92))))
        if i==3:
            room("#fff0c4","#d99a5b"); window(1.15,2.5,cur="#7fc9a0"); shelf(-1.15,2.45,1.05,"jar"); person((0,.05,.18),**GIRL,top="#ffb531",pants="#4a7fcb",legs=0,L=(-.46,-.78,.92),R=(.40,-.82,1.24),mouth="open"); table(cloth="#ff8f8f"); bowl(-.05,-.98,.85,"#4a90f0",.36,"#fff6dc"); tube([(.44,-.80,1.42),(.20,-.90,1.56)],.03,C("#c5d0de",.2,.7)); ball((.14,-.92,1.59),(.09,.07,.05),C("#c5d0de",.2,.7))
            lathe([(0,0),(.17,0),(.19,.44),(.16,.44),(0,.38)],C("#ffffff",.25,.6),(.92,-.85,.85)); [box((-.98+q*.05,-.85,.92+q*.09),(.44,.40,.09),C("#f0b765",.8),.04) for q in (0,1)]; ball((-.93,-.88,1.08),(.12,.12,.05),C("#ffcf3a")); cam.update(tgt=(0,0,1.40),w=3.4)
        if i==4:
            PT=lambda x,y:abs(x-.18*(y+1)-.05)<.80; meadow(PT,fn=0); [nob(cyl((.18*(y+1)+.05+(.32 if q%2 else -.30)+dx,y,.0),.36,.05,grain("#e9cf9f","#f7e4bf",5,.9,.15),w=.02)) for q,y in enumerate([-2.4+.36*t for t in range(16)]) for dx in (0,)]; slab([(-1.10,0),(.55,0),(.55,.01),(-1.10,.01)],-2.4,4,grain("#d9bd8a","#e8cfa0",5,.95,.2),.002); bush(-1.75,1.7,.9); bush(2.15,1.6,.8)
            def sch(): box((0,0,.8),(2.6,1,1.6),C("#ffcf86",.7),.05); slab([(-1.5,1.55),(1.5,1.55),(.9,2.15),(-.9,2.15)],-.62,.62,C("#e8503f"),.05); box((0,-.1,1.25),(.9,1.1,2.5),C("#ffe3b0",.7),.05); slab([(-.62,2.45),(.62,2.45),(0,3.05)],-.75,.5,C("#e8503f"),.05); box((0,-.66,.45),(.5,.1,.9),C("#9a5a2c"),.05); cyl((0,-.66,1.85),.25,.08,C("#ffffff"),"y"); tube([(0,-.72,2.02),(0,-.72,1.85),(.11,-.72,1.80)],.02,C("#333344")); [(box((x,-.50,.95),(.52,.08,.60),C("#ffffff"),.03),box((x,-.54,.95),(.42,.08,.5),C("#8fdcff",.2,.6),.03),box((x,-.60,.95),(.04,.03,.5),C("#ffffff"),.01),box((x,-.60,.95),(.42,.03,.04),C("#ffffff"),.01),box((x,-.62,.60),(.50,.16,.10),wood("#c98a4e"),.02),[ball((x+a,-.64,.70),(.07,.06,.07),C(c_),seg=16) for a,c_ in ((-.15,"#ff6fa8"),(0,"#ffd04a"),(.15,"#ff6fa8"))]) for x in (-.88,.88)]; ball((.14,-.73,.45),(.035,)*3,C("#ffd04a",.3,.5),seg=16); box((0,-.80,.04),(.9,.35,.09),C("#f0e0c8"),.02); tube([(0,0,3.0),(0,0,3.7)],.03,C("#c5d0de")); slab([(0,3.4),(.5,3.4),(.5,3.7),(0,3.7)],-.02,.02,C("#4a90f0"),.01)
            grp(sch,(1.0,3.4,0),s=1.0); person((-.55,-.5,0),12,hood=1,bag="#e8313f",R=(.95,-.20,1.52),lf=(.24,.05),rf=(-.20,.02),mouth="open",hair="bob"); cam.update(tgt=(0,0,1.32),w=3.8)
    elif s=="g":
        PK="#ff6fa3"; room("#d9ecff","#dca468",rug="#ffc85a"); window(-1.28,2.75,s=1.1,cur="#ffb24a"); pic(1.05,2.75,"flower",.70); i!=3 and pic(1.72,2.25,"boat",.5); i in(2,3) and pot(1.62,1.0,1.2); i==4 and pot(-1.62,1.0,1.2); cam.update(w=3.6,tgt=(0,0,1.32))
        if i==1:
            [(box((x,y,z),(.30,.30,.30),C(c_,.45,.3),.04,(0,0,r_)),) for x,y,z,c_,r_ in ((-1.15,.35,.17,"#4a90f0",.3),(-1.42,.30,.17,"#5fc244",-.2),(-1.27,.32,.47,"#ff6b5e",.1),(1.28,.3,.17,"#ffc02e",-.3))]; person((0,.1,.02),k=.92,hair="baby",top=PK,pants=PK,shoe=PK,lf=(.62,-.02),rf=(.62,-.02),L=(-.66,-.42,.70),R=(.74,-.42,1.15),mouth=None,extra=lambda:(ball((0,-.62,1.55),(.13,.06,.11),C("#4ab8ff")),ball((0,-.69,1.55),(.07,.05,.07),C("#ffe36b")),tube([(.76,-.46,1.10),(.80,-.50,1.42)],.035,C("#ffffff")),ball((.81,-.51,1.52),(.17,)*3,C("#ffd04a")),ball((.81,-.51,1.52),(.175,.175,.05),C("#ff5a5a")))); cam.update(tgt=(0,0,1.10),w=3.1)
        if i==2: person((0,0,0),8,k=.98,hair="pig",top=PK,pants="#4a7fcb",L=(-.95,-.15,1.30),R=(.95,-.15,1.30),lf=(.18,.12),mouth="open",eye="dot",bib="#4a7fcb"); ball((1.12,-.55,.30),(.30,)*3,C("#ffffff",.35,.5)); [ball((1.12+a,-.55+b,.30+h),(.19,)*3,C(c_,.35,.5)) for a,b,h,c_ in ((-.09,-.10,.10,"#ff5a5a"),(.12,-.08,-.06,"#4a90f0"),(.03,-.04,.14,"#ffd04a"))]; cam.update(tgt=(0,0,1.25),w=3.3)
        if i==3:
            def ex(): box((-.86,-.12,.28),(.44,.20,.36),C("#8a5a34"),.06); tube([(-.98,-.12,.44),(-.94,-.12,.60),(-.78,-.12,.60),(-.74,-.12,.44)],.03,C("#8a5a34"))
            tallw(PK,ex); cam.update(tgt=(0,0,1.62),w=3.9)
        if i==4: person((0,0,0),-6,k=1.0,hair="bun",hc="#e4e4ee",top=PK,pants="#7a68b8",shoe="#8a5a34",skirt="#a88ae0",L=(-.70,-.30,.62),R=(.62,-.62,.92),hat="glasses",eye="happy",lean=5,extra=lambda:(tube([(.64,-.64,0),(.64,-.64,.92),(.58,-.64,1.10),(.44,-.64,1.10)],.05,C("#9a5a2c")))); cam.update(tgt=(0,0,1.36),w=3.5); grp(lambda:cat(),(1.12,-.15,.02),(0,0,-24),.62)
    elif s=="w":
        O=dict(hair="pig",top="#ffd04a",pants="#4a7fcb",shoe="#ff5f93",bib="#4a7fcb"); MUD="#7a4a26"
        if i==1:
            meadow(lambda x,y:(x/1.72)**2+((y+.75)/.95)**2<1); ball((0,-.75,0),(1.65,.90,.05),C(MUD,.18,.8)); [ball((x,y,.03),(r,r*.7,.05),C("#8a5630",.3,.6),seg=20) for x,y,r in ((-.75,-1.2,.16),(.62,-1.25,.12),(1.15,-.45,.14),(-1.25,-.5,.12))]; person((0,.1,0),0,**O,L=(-.66,-.72,1.05),R=(.66,-.72,1.05),hand=MUD,mouth="open",eye="happy",extra=lambda:([spot((0,0,1.74),HR,u,v,r,r*.8,C(MUD,.5),.02) for u,v,r in ((-42,-6,.08),(30,18,.07),(38,-30,.06))],[spot((0,0,.8),(.44,.37,.6),u,v,.09,.07,C(MUD,.5),.03) for u,v in ((-30,-10),(28,12))],[ball((s*x,-.80,z),(r,)*3,C(MUD,.3,.5),seg=16) for s in (-1,1) for x,z,r in ((.70,.86,.05),(.62,.74,.035),(.72,1.20,.06))]))
            lathe([(0,0),(.36,0),(.33,.10),(.29,.34),(.25,.36),(0,.36)],grain(MUD,"#8f5c34",9,.7),(-1.08,-1.10,.03)); [box((-1.08+math.cos(t)*.21,-1.10+math.sin(t)*.21,.43),(.12,.12,.12),grain(MUD,"#8f5c34",9,.7),.02,(0,0,t)) for t in [q/6*math.tau+.3 for q in range(6)]]; tube([(-1.08,-1.1,.40),(-1.08,-1.1,.82)],.014,C("#ffffff")); slab([(-1.07,.66),(-.84,.74),(-1.07,.82)],-1.11,-1.09,C("#ff5a5a"),.004); lathe([(0,0),(.22,0),(.30,.42),(.27,.42),(0,.1)],C("#ff5a5a",.3,.5),(1.12,-.95,.03)); tube([(.84,-.95,.44),(1.12,-.95,.74),(1.40,-.95,.44)],.025,C("#ffffff")); flowerS(-1.5,.6); flowerS(1.5,.8,"#ffffff"); cam.update(tgt=(0,0,1.20),w=3.6)
        if i in(2,3):
            tiles("#c9f0d8","#ffffff"); sink(.85,-.25); mirror(.95,2.62); i==2 and shelf(-1.25,2.62,1.0,"bath"); mat_(-.42,-.12,"#ff9d5a"); tube([(-1.65,1.5,1.95),(-1.65,1.42,1.95),(-1.05,1.42,1.95),(-1.05,1.5,1.95)],.03,C("#c5d0de",.2,.7)); i==2 and (box((-1.35,1.40,1.62),(.46,.07,.72),fab("#4ab8ff"),.03),box((-1.35,1.36,1.38),(.47,.03,.05),fab("#ffffff"),.01))
            if i==2: person((-.42,-.1,0),44,**O,L=(.62,-.62,1.08),R=(.98,-.52,1.08),wl=1,hand="#ffffff",mouth="open",nod=6); water(.85,-.15,.98,1.42); bub([(.62,-.72,1.16,.12),(.98,-.66,1.17,.12),(.80,-.78,1.10,.13),(.80,-.62,1.24,.10),(1.18,-.62,1.10,.09),(.45,-.82,1.06,.08),(1.12,-.7,1.42,.07),(.55,-.8,1.48,.05),(1.32,-.6,1.62,.09),(.30,-.85,1.30,.05)])
            else: 
                person((-.42,-.1,0),8,**O,L=(-.36,-.80,1.08),R=(.40,-.80,1.08),mouth="smile",eye="happy"); TW=C("#4ab8ff",.95,0); box((-.34,-.86,.86),(.84,.12,.62),fab("#4ab8ff"),.05,(rad(-6),0,rad(8))); [box((-.34,-.90,z),(.86,.17,.05),C("#ffffff",.9,0),.02,(rad(-6),0,rad(8))) for z in (.66,.74)]; spark([(-1.25,-.9,1.35,.13),(.42,-.9,1.62,.11)])
            cam.update(tgt=(.12,0,1.26),w=3.5)
        if i==4:
            room("#fff0c4","#d99a5b"); window(-1.18,2.5,cur="#7fc9a0"); shelf(1.22,2.45,1.0,"jar"); person((0,.05,.18),**O,legs=0,L=(-.24,-.74,1.10),R=(.24,-.74,1.10),mouth="open",eye="happy"); 
            lathe([(0,-.22),(.14,-.24),(.27,-.08),(.26,.10),(.14,.20),(0,.15)],C("#e8242e",.2,.8),(0,-.84,1.30)); tube([(0,-.84,1.44),(.03,-.84,1.58)],.022,C("#7a4a26")); leaf((.02,-.84,1.52),(1,0,.5),.2,.07)
            table(cloth="#8fc9ff"); lathe([(0,0),(.4,0),(.58,.07),(.55,.09),(0,.04)],C("#ffffff",.3,.5),(.82,-.88,.85)); [ball((x,y,z),(.14,)*3,C(c,.3,.5)) for x,y,z,c in ((.68,-.9,1.02,"#ff9d1f"),(.95,-.95,1.02,"#ffd04a"),(.82,-.72,1.03,"#8fd04a"))]; spark([(-.66,-.9,1.55,.16),(-.50,-.9,1.22,.10),(.62,-.9,1.62,.12)]); cam.update(tgt=(0,0,1.42),w=3.3)
    elif s=="b":
        sky("#e6f8c8","#9ddcf5",-1,4); [hill((x,7,z),(r*1.3,.8,r),c) for x,z,r,c in ((.2,-1.2,1.9,"#98d46e"),(-2.4,-.4,1.9,"#a9dd7c"),(2.6,-.2,2.0,"#b8e48c"))]; [bush(x,5.2,1.6,-.45) for x in (-2.1,-.7,.8,2.2)]; [flowerS(x,3.6,c,1.6,-.55) for x,c in ((-1.6,"#ff8fb5"),(-.4,"#ffffff"),(.75,"#ffd04a"),(1.75,"#b98af0"))]; cloud(-1.9,8,3.3,.7)
        tube([(-2.6,.1,2.75),(-.8,0,2.62),(1.0,.05,2.72),(2.6,.1,2.60)],.12,wood("#94623a",1.2,0,0),rads=[1.2,1,.95,.8]); [leaf((x,-.02,2.68),(a,-.2,b),.42,.13,c,.02) for x,a,b,c in ((-1.45,-1,.6,"#6fcb45"),(-1.25,.7,.9,"#5fb840"),(1.45,1,.7,"#6fcb45"),(1.2,-.4,1,"#5fb840"))]; cam.update(loc=(0,-10,2.3),tgt=(0,0,1.45),w=3.2)
        if i<3:
            tube([(-1.5,0,2.62),(-1.75,-.1,1.9),(-1.5,-.2,1.12)],.06,C("#4fa53a")); grp(lambda:bigleaf(),(0,-.40,.90),(40,0,0))
        if i==1: [ball((x,-.70,z),(.17,.15,.19),C("#fff3c4",.15,.9),seg=32) for x,z in ((-.36,1.02),(0,1.02),(.36,1.02),(-.18,1.32),(.18,1.32),(0,1.60),(-.52,1.32),(.52,1.30))]
        if i==2:
            for q in range(5): ball((-1.02+q*.38,-.58,1.36+.20*(q%2)),(.30,.28,.31),C("#a4dd3a" if q%2 else "#7cc628",.35,.4)); [ball((-1.02+q*.38+x,-.68,1.08+.2*(q%2)),(.06,.06,.07),C("#ff9d1f"),seg=16) for x in (-.1,.1)]
            c=(.92,-.66,1.72); ball(c,(.45,.42,.44),C("#a4dd3a",.35,.4),seg=48); face(c,(.45,.42,.44),.85); [(tube([(c[0]+x*.18,-.66,2.12),(c[0]+x*.28,-.7,2.36)],.028,C("#3a2a22")),ball((c[0]+x*.29,-.7,2.39),(.07,)*3,C("#ff5a5a"),seg=16)) for x in (-1,1)]
        if i==3:
            tube([(0,-.05,2.66),(0,-.1,2.42)],.04,C("#fff3dc")); lathe([(0,.52),(.10,.60),(.30,.95),(.46,1.45),(.48,1.85),(.34,2.22),(.12,2.42),(0,2.46)],C("#58b83c",.35,.5),(0,-.1,0)); [tube([(math.sin(t)*r,-.1-math.cos(t)*r*1.0,z) for t in [rad(a) for a in range(-100,101,20)]],.022,C("#d9ef6a")) for z,r in ((.88,.27),(1.12,.36),(1.38,.445),(1.64,.485))]
            face((0,-.1,1.86),(.47,.47,.6),.72,"shut","smile",ev=2); leaf((-1.0,-.1,2.62),(-.5,-.3,-1),.9,.24); leaf((1.15,-.1,2.66),(.5,-.3,-1),.9,.24)
        if i==4:
            cam.update(tgt=(0,0,1.40),w=3.4); tube([(.05,.1,-1),(0,.1,.35)],.07,C("#4fa53a")); [ball((math.cos(t)*.46,.02,.50+math.sin(t)*.36),(.30,.08,.13),C("#ffffff",.5),(0,-t,0)) for t in [q/13*math.tau for q in range(13)]]; [leaf((0,.1,z),(a,-.2,.5),.62,.17,"#5fbf40") for z,a in ((-.25,1),(-.32,-1))]; ball((0,-.06,.50),(.29,.18,.25),C("#ffc62e",.8)); random.seed(2); [ball((x_*.27,-.06-.24*(1-x_*x_-z_*z_)**.5,.50+z_*.23),(.022,)*3,C("#e89a1a",.7),seg=10) for x_,z_ in [(math.cos(q*2.4)*(q/40)**.5*.9,math.sin(q*2.4)*(q/40)**.5*.9) for q in range(40)]]
            def bf():
                for s_ in (-1,1):
                    DK=C("#5a2a1c",.4,.4); wing([(s_*x,z) for x,z in ((.10,1.10),(.16,1.50),(.52,2.02),(1.02,2.16),(1.24,1.86),(1.12,1.42),(.66,1.12))],DK,C("#ff951f",.3,.5)); wing([(s_*x,z) for x,z in ((.10,1.08),(.55,1.08),(.98,.94),(.98,.58),(.68,.34),(.34,.50))],DK,C("#ff5f9c",.3,.5),.12)
                    [ball((s_*x,.03,z),(r,.03,r*1.1),C(c_,.4,.3),seg=24) for x,z,r,c_ in ((.82,1.72,.17,"#ffe04a"),(.48,1.50,.09,"#ffe04a"),(.70,.74,.12,"#ffffff"),(.42,.86,.06,"#ffffff"))]; [ball((s_*x,.045,z),(.035,.02,.035),C("#ffffff"),seg=12) for x,z in ((1.06,2.06),(1.16,1.88),(1.13,1.68),(.95,.86),(.95,.66),(.82,.50))]
                    tube([(s_*.08,-.05,1.88),(s_*.18,-.1,2.18),(s_*.38,-.12,2.30)],.03,C("#3a2a22")); ball((s_*.40,-.12,2.31),(.065,)*3,C("#ff5a5a"),seg=16)
                lathe([(0,.40),(.14,.55),(.20,.9),(.17,1.3),(0,1.35)],C("#7cc628",.35,.4)); ball((0,-.06,1.60),(.38,.34,.36),C("#a4dd3a",.35,.4)); face((0,-.06,1.60),(.38,.34,.36),.72)
            grp(bf,(0,-.4,.62),(0,-6,0),.82)
    elif s=="d":
        c={1:("#ffe9b8","#8fd3f5"),2:("#c9efff","#2f9ff0"),3:("#ff9a4a","#8a4fb8"),4:("#2f4a9a","#0f1a4a")}[i]; sky(*c,.2,4.2); G1,G2={1:("#9bd46a","#84c457"),2:("#8fe05a","#6fcb45"),3:("#a88a4a","#8a6f45"),4:("#2f6a5a","#28584f")}[i]
        li.update({1:dict(col=(1,.88,.7),key=430),2:dict(key=620),3:dict(col=(1,.62,.38),key=380,world=.5,wc=(1,.75,.75,1)),4:dict(col=(.5,.62,1),key=150,world=.32,wc=(.5,.62,1,1))}[i])
        h1=hill((-2.2,3,-1.6),(4.2,2,2.4),G1); h2=hill((2.4,2.2,-1.9),(4.4,2,2.5),G2); lit=i in(3,4); GC={1:("#86c455","#a8dc78","#c4ea92"),2:("#5fbf3c","#8fdc58","#b4ec78"),3:("#8a7038","#b0904c","#cfa85a"),4:("#235446","#357260","#46897a")}[i]; hz_=lambda x,y:max([q for q in (h1(x,y),h2(x,y)) if q is not None] or [-9]); gz=lambda x,y:(lambda q:q if q>-1.2 else None)(hz_(x,y)); grass(gz,-3,3,.6,2.9,15000,.09,GC,no=lambda x,y:abs(x-.72)<.17 and y<1.3)
        [flowerS(x,y,c_,.75,hz_(x,y)-.03) for x,y,c_ in ((-1.5,1.7,"#ff6fa8"),(-.95,1.45,"#ffffff"),(-1.75,1.35,"#ffd04a"),(.2,1.25,"#ff6fa8"),(1.65,1.0,"#ffd04a"),(-.1,1.0,"#ffffff"),(1.45,.85,"#ff6fa8"))]; [ball((.70+(.05 if q%2 else -.05),.55+q*.17,hz_(.70,.55+q*.17)+.0),(.17,.075,.035),C("#e9d9bd" if i<4 else "#5a6a8a",.9,0),seg=20) for q in range(4)]
        def ho(): box((0,0,.55),(1.3,.9,1.1),C("#fff0d8",.7),.04); slab([(-.85,1.05),(.85,1.05),(0,1.75)],-.6,.6,C("#e8503f"),.05); slab([(-.70,1.10),(.70,1.10),(0,1.66)],-.63,-.58,C("#fff0d8",.7),.02); cyl((0,-.62,1.32),.13,.06,C("#ffd34a" if lit else "#8fdcff",.3,.3,1.4 if lit else .1),"y"); box((.48,.1,1.62),(.22,.22,.62),C("#c97a5a",.8),.03); box((.48,.1,1.94),(.28,.28,.08),C("#ffffff"),.02); box((-.28,-.46,.35),(.36,.08,.7),wood("#9a5a2c",1,2),.04); ball((-.17,-.52,.35),(.03,)*3,C("#ffd04a",.3,.5),seg=12); box((-.28,-.52,.02),(.52,.22,.08),C("#d9c9b0"),.02); box((.30,-.50,.35),(.52,.16,.10),wood("#b9783f"),.02); [ball((.30+a,-.53,.44),(.06,.05,.06),C(c_),seg=14) for a,c_ in ((-.16,"#ff6fa8"),(0,"#ffd04a"),(.16,"#ff6fa8"))]; box((.30,-.46,.62),(.40,.08,.40),C("#ffd34a" if lit else "#8fdcff",.3,.3,1.6 if lit else .1),.03); box((.30,-.51,.62),(.04,.04,.4),C("#ffffff"),.01); box((.30,-.51,.62),(.4,.04,.04),C("#ffffff"),.01)
        grp(ho,(.98,1.72,hz_(.98,1.45)-.03),(0,0,-10),.92); TC={3:("#6a5a2a","#9a7c38","#c49a48"),4:("#1c4438","#2c6450","#3c7c66")}.get(i,("#3f9f3a","#5fc24a","#8ada62")); tree(2.05,2.35,.92,TC,hz_(2.05,2.35)-.05,"#ff4f4f" if i<3 else None); bush(-1.72,2.4,.62,hz_(-1.72,2.4)-.05,TC)
        def sun(x,z,r,c="#ffc91f",e="dot",rays=1,y=6): ball((x,y,z),(r,r*.5,r),C(c,.5,0,.7),seg=64); face((x,y,z),(r,r*.5,r),r*1.4,e,"smile",cheek="#ff8a4a"); rays and [tube([(x+math.cos(t)*r*1.18,y+.2,z+math.sin(t)*r*1.18),(x+math.cos(t)*r*1.42,y+.2,z+math.sin(t)*r*1.42)],r*.09,C(c,.5,0,.7)) for t in [q/12*math.tau for q in range(12)]]
        cam.update(loc=(0,-10,1.9),tgt=(0,0,1.45),w=3.7,f=3)
        if i==1:
            sun(-1.35,1.75,.95); cloud(1.4,6,3.4,.7)
            def ck(): ball((0,0,.5),(.36,.30,.32),C("#ffffff")); ball((.16,-.02,.95),(.24,.22,.24),C("#ffffff")); [ball((.10+x*.12,0,1.20-abs(x)*.05),(.08,.05,.11),C("#e8242e"),seg=16) for x in (-1,0,1)]; lathe([(.07,0),(0,.2)],C("#ffb531"),(0,0,0)).matrix_local=Matrix.Translation((.38,-.05,.94))@Matrix.Rotation(rad(90),4,"Y"); [ball((-.38-.06*q,.0,.72+.12*q),(.20,.07,.09),C(c_),(0,.9-.3*q,0)) for q,c_ in enumerate(("#4a90f0","#3fae5a","#ff9d1f"))]; [tube([(x,0,.25),(x,0,0)],.03,C("#ffb531")) for x in (-.1,.1)]; ball((.24,-.21,1.0),(.035,.02,.045),C("#1c0f0c",.1,1),seg=12); ball((.30,-.10,.78),(.05,.04,.08),C("#e8242e"),seg=12)
            grp(ck,(-.42,1.75,hz_(-.42,1.75)-.02),s=.88)
        if i==2: sun(.0,3.35,.80); cloud(-2.0,6,2.5,.7); cloud(2.1,6.2,3.3,.6); [flowerS(x,y,c_,1.3) or 0 for x,y,c_ in ()]
        if i==3: sun(2.45,1.75,.95,"#ff6a2a","shut",0) if 0 else sun(-.55,.98,1.05,"#ff5f2a","shut",0); cloud(1.7,6,3.6,.7,"#ffb08a"); cloud(-1.9,6.2,3.0,.6,"#ff9a9a"); [tube([(x-.22*k_,4,z+.10*k_),(x-.08*k_,4,z+.13*k_),(x,4,z),(x+.08*k_,4,z+.13*k_),(x+.22*k_,4,z+.10*k_)],.03*k_,C("#4a2a5a"),rads=[.3,1,1,1,.3]) for x,z,k_ in ((-.7,3.0,1.2),(-.1,3.3,1),(.45,2.95,1))]
        if i==4:
            m=C("#ffe98a",.6,0,.75); n_=22; o=[(math.cos(t)*.85,math.sin(t)*.85) for t in [rad(70)+q/n_*rad(260)*1.0-rad(0) for q in range(n_+1)]]; inn=[(math.cos(t)*.68+.30,math.sin(t)*.72+.05) for t in [rad(75)+q/n_*rad(225) for q in range(n_+1)]]
            ms=slab((o+inn[::-1])[::-1],-.12,.12,m,.05); ms.location=(-1.15,6,3.15); ms.rotation_euler=(0,rad(-12),0); random.seed(4)
            for x,z,r in ((.2,4.0,.17),(1.1,3.3,.13),(1.9,4.1,.18),(-2.9,3.2,.10),(2.2,2.9,.12),(-2.3,4.4,.13),(.6,2.7,.08),(-2.4,2.5,.1)): o=slab([(math.sin(q*math.pi/5)*(r if q%2==0 else r*.45),math.cos(q*math.pi/5)*(r if q%2==0 else r*.45)) for q in range(10)][::-1],-.02,.02,C("#fff3a8",.5,0,1),.004); o.location=(x,6,z)
    elif s=="p":
        sky("#e9f9ff","#7ccbf7",0,4.5); i>1 and (cloud(-1.9,6,3.5,.7),cloud(2.2,6,2.9,.6))
        D=grain("#7a4726","#9a6238",5,.95,.6,.05); box((0,1.4,-.55),(9,3.8,2.7),D,.12); box((0,1.45,.86),(9,3.8,.22),grain("#5fb03e","#7ccb52",4,.95,.1),.08); grass(lambda x,y:.96,-2.8,2.8,-.46,2.6,9000,.17); random.seed(9); grass(lambda x,y:.84,-2.6,2.6,-.53,-.46,900,.20,seed=5); hill((-2.6,6.5,-1),(3.6,1.5,2.7),"#a5de82"); hill((2.8,6.9,-1),(3.8,1.5,2.5),"#b4e692"); random.seed(8); [ball((random.uniform(-2.2,2.2),-.50,random.uniform(-.75,.68)),(random.uniform(.02,.045),.03,random.uniform(.02,.035)),C(random.choice(("#c99462","#5e3318","#a86f42")),.9,0),seg=10) for q in range(46)]; grp(worm,(1.32,-.55,-.02),s=.8)
        [ball((x,-.50,z),(r*1.3,.06,r),C(c_,.9,0),seg=20) for x,z,r,c_ in ((-1.4,.35,.13,"#b57a4a"),(-1.62,-.55,.15,"#b9a08a"),(-1.1,-.35,.10,"#6e3f22"),(1.15,.55,.08,"#6e3f22"),(-1.55,-.1,.07,"#c99462"),(.95,-.4,.09,"#c99462"))]
        cam.update(loc=(0,-10,2.0),tgt=(0,0,1.32),w=4.1); GR="#4fae3a"; root_=lambda P:[tube([(x,-.56,z) for x,z in p],.045,C("#f3dcb4",.7),rads=[1.2]+[.8]*(len(p)-2)+[.25]) for p in P]
        ball((0,-.50,.15),(.62,.10,.50),C("#5e3318",.95,0)); sd=lambda e="shut":(ball((0,-.60,.15),(.36,.24,.30),C("#e0a050",.35,.5)),face((0,-.60,.15),(.36,.24,.30),.62,e))
        if i==1: sd(); [ball((x,-.7,z),(.07,.06,.10),C("#4ab4ff",.1,1),seg=20) for x,z in ((-.72,1.9),(0,2.05),(.70,1.85),(-.36,1.45),(.40,1.4))]; cloud(0,-.3,2.75,.8,"#d5e6f5")
        else:
            sd("happy" if i<4 else "shut"); root_([[(-.1,-.05),(-.25,-.3),(-.2,-.55)],[(.08,-.08),(.12,-.35),(.3,-.6)]]+([[(-.25,.0),(-.55,-.2),(-.75,-.3)],[(.25,0),(.55,-.15),(.8,-.35)]] if i>2 else [])); T_={2:1.55,3:2.05,4:2.05}[i]; tube([(0,-.58,.38),(.04,-.56,(T_+.4)/2),(0,-.55,T_)],.06,C(GR),rads=[1.1,1,.8])
            if i==2: leaf((0,-.55,1.50),(-1,-.1,.55),.62,.22,"#6fcb45"); leaf((0,-.55,1.50),(1,-.1,.55),.62,.22,"#6fcb45")
            else: [leaf((0,-.55,z),(s_,-.15,.5),l_,.20,"#5fbf40") for z,s_,l_ in ((1.10,-1,.76),(1.22,1,.76),(1.48,-1,.62),(1.60,1,.60))]
            if i==3: ball((0,-.55,2.18),(.17,.16,.24),C("#6fcb45")); ball((0,-.55,2.34),(.10,.10,.13),C("#ff6fa8"))
            if i==4: [ball((math.cos(t)*.50,-.55,2.45+math.sin(t)*.50),(.31,.13,.24),C("#ff6fa8",.35,.4),(0,-t,0)) for t in [q/8*math.tau for q in range(8)]]; ball((0,-.62,2.45),(.37,.20,.37),C("#ffd04a"),seg=48); face((0,-.62,2.45),(.37,.20,.37),.66,"happy","open")
    elif s=="bath":
        tiles("#bfeaf5"); window(-1.35,2.75,s=.9,cur="#ffc95a"); shelf(.95,2.62,1.15,"bath"); W=C("#ffffff",.2,.8); box((0,.1,.02),(3.0,1.8,.05),C("#ffb3c9",.95,0),.02) if 0 else 0; i!=2 and mat_(-.66,-.62,"#7fb8ff",.72)
        def tub(foam): 
            n_=56; pr=[(.0,.18),(.80,.18),(1.02,.40),(1.12,.98),(1.20,1.02),(1.20,1.08),(1.06,1.08),(.98,.95),(.9,.80),(0,.80)]; grp(lambda:lathe(pr,W,yk=.62),(.55,.35,0)); [ball((.55+x*.75,.35+y*.4,.10),(.13,.13,.13),C("#ffc02e",.25,.6)) for x in (-1,1) for y in (-1,1)]
            ball((.55,.35,.90),(1.02,.62,.05),C("#6fd0ff",.1,1)); S=C("#ffc02e",.2,.7); tube([(1.72,.5,1.0),(1.72,.5,1.55),(1.55,.42,1.62),(1.42,.38,1.5)],.055,S)
            if foam: random.seed(3); bub([(.55+math.cos(t)*r_*1.02,.35+math.sin(t)*r_*.62,1.02+random.uniform(-.02,.12),random.uniform(.15,.24)) for r_ in (.95,.62) for t in [q/15*math.tau+r_ for q in range(15)]])
        def duck(x,y,z): Y=C("#ffd21f",.3,.5); ball((x,y,z),(.22,.17,.15),Y); ball((x-.10,y-.02,z+.22),(.14,.13,.14),Y); ball((x-.25,y-.05,z+.20),(.08,.07,.035),C("#ff7a1f"),seg=16); ball((x-.15,y-.14,z+.26),(.025,.015,.03),C("#1c0f0c",.1,1),seg=12)
        cam.update(tgt=(0,0,1.28),w=3.7); F="#ff9cc0"
        if i==1: tub(0); duck(1.0,.05,1.04); person((-.72,-.65,0),12,**GIRL,top="#ffd04a",pants="#4a7fcb",L=(-.34,-.62,.86),R=(.34,-.62,.86),mouth="open",star=1); box((-.60,-1.30,1.0),(.86,.36,.13),C(F,.95,0),.06,(0,0,rad(12))); box((-.60,-1.30,1.13),(.80,.34,.13),C("#ffffff",.95,0),.06,(0,0,rad(12)))
        if i==2: tub(1); duck(1.38,-.18,1.20); person((.42,.32,.10),-6,**GIRL,top="#ffffff",legs=0,star=0,L=None,R=None,eye="happy",mouth="open",hat="foam"); [handm(V((.42+s_*.78,-.05,1.52)),(s_*.3,-.1,.9),SK(),1) for s_ in (-1,1)]; [tube([(.42+s_*.60,.10,1.1),(.42+s_*.78,-.05,1.50)],.10,SK()) for s_ in (-1,1)]; bub([(-.36,-.14,1.42,.09),(1.20,-.14,1.42,.09),(-.9,-.3,2.1,.10),(1.5,-.3,2.35,.13),(-.6,-.3,2.55,.07),(1.2,-.2,2.0,.06),(.42,-.28,1.12,.24),(.12,-.26,1.10,.22),(.72,-.26,1.10,.22),(.42,-.30,1.28,.16)]); cam.update(tgt=(.35,0,1.45),w=3.5)
        if i==3: tub(0); duck(1.0,.05,1.04); person((-.62,-.75,0),10,**GIRL,cape=F,hat="towel",star=0,shoe="skin",L=(-.20,-.58,.92),R=(.22,-.58,.92),eye="happy",mouth="smile"); ball((-.55,-.85,.01),(.62,.40,.02),C("#8fd8ff",.1,1)) if 0 else 0; [ball((-.62+x,-1.35,z),(.035,.03,.05),C("#5cc4ff",.1,1),seg=14) for x,z in ((-.78,1.5),(.80,1.55),(-.72,.9),(.74,.85))]
        if i==4: tub(0); duck(1.0,.05,1.04); st=lambda:[spot((0,0,.8),(.45,.375,.62),u,v,.05,.05,C("#ffffff",.7),.02) for u,v in ((-30,15),(25,20),(-20,-18),(32,-14),(2,-32),(0,28))]; person((-.62,-.65,0),10,**GIRL,top="#7a8cf0",pants="#7a8cf0",shoe="#ffb3c9",star=1,L=(-.88,-.10,1.28),R=(.88,-.10,1.28),eye="happy",mouth="open",extra=st); spark([(-1.55,-.9,2.2,.17),(.35,-.9,2.35,.13),(-1.62,-.9,1.2,.11)])
    elif s=="bake":
        room("#ffd9c4","#e0b070"); B=dict(hair="short",hc="#2f1d15",top="#4a90f0",pat="stripe",star=0,hat="chef",legs=0); AP=lambda:(spot((0,0,.80),(.43,.36,.6),0,-6,.30,.40,fab("#ffffff"),.05),[tube([(a*.17,-.34,1.0),(a*.20,-.20,1.16)],.035,fab("#ffffff")) for a in (-1,1)]); cam.update(tgt=(0,0,1.62),w=3.7)
        shelf(-1.32,2.40,1.15,"jar"); [(tube([(x,1.45,1.78),(x,1.42,1.50)],.02,C("#c5d0de",.2,.7)),ball((x,1.42,1.40),(.09,.03,.12),C(c_,.4,.4),seg=20)) for x,c_ in ((-1.65,"#c98a4a"),(-1.38,"#c5d0de"),(-1.11,"#ff6b5e"))]; tube([(-1.8,1.5,1.78),(-.96,1.5,1.78)],.025,wood("#b9783f")); window(1.38,2.7,s=.95,cur="#7fc9a0") if i!=3 else 0
        if i<3 or i==4: table("#e6a45e",-.85,.78,"#ffb0a0" if i<3 else "#ff9cc0")
        if i==1:
            person((0,.05,.18),**B,L=(-.44,-.80,.98),R=(.30,-.86,1.36),mouth="open",extra=AP); bowl(0,-1.02,.85,"#ff6b5e",.52,"#ffe08a"); tube([(.30,-.86,1.62),(.14,-1.0,1.20)],.04,C("#c98a4a")); [tube([(.14,-1.0,1.24),(.10+math.cos(t)*.11,-1.02+math.sin(t)*.11,1.14),(.08,-1.02,1.02)],.013,C("#c5d0de",.2,.7)) for t in [q/6*math.tau for q in range(6)]]
            [ball((x,-.80,.98),(.13,.13,.16),C("#fff0d8",.4),seg=24) for x in (.86,1.14)]; lathe([(0,0),(.20,0),(.22,.4),(.17,.44),(0,.44)],C("#ffffff",.9,0),(-1.05,-.75,.85)); ball((-1.05,-.92,1.05),(.10,.04,.12),C("#ffb531"),seg=16)
        if i==2:
            person((-.55,.05,.18),20,**B,L=(-.05,-1.02,1.32),R=(.62,-.62,1.36),wl=1,mouth="smile",nod=4,extra=AP)
            grp(lambda:bowl(0,0,0,"#ff6b5e",.46,"#ffe08a"),(.22,-.98,1.18),(0,48,0),.92); tube([(.66,-1.02,1.22),(.80,-1.03,1.14),(.83,-1.03,.98)],.085,C("#ffe08a",.3,.5),rads=[1.3,1,1]); T=C("#8f9fb5",.3,.5); lathe([(0,0),(.46,0),(.50,.24),(.46,.24),(.43,.06),(0,.05)],T,(.86,-1.03,.85)); ball((.86,-1.03,1.02),(.44,.44,.05),C("#ffe08a",.3,.5))
        if i==3:
            O_=C("#f4f6fb",.3,.5); box((.85,.65,1.05),(1.75,1.5,2.1),O_,.08); box((.85,-.10,1.12),(1.38,.06,1.02),C("#40303a",.5),.05); box((.85,-.14,1.12),(1.20,.06,.84),C("#ff9a2e",.6,0,1.0),.05); [tube([(.32,-.19,z),(1.38,-.19,z)],.02,C("#c5d0de",.2,.6)) for z in (.94,)]; [cyl((x,-.12,1.88),.09,.08,C("#ff6b5e"),"y") for x in (.35,.62,1.1,1.36)]
            box((.85,-.62,.52),(1.38,.98,.10),O_,.04); box((.85,-.62,.58),(1.1,.74,.03),C("#40303a",.4),.02)
            B2=dict(B,legs=1); person((-.72,-.75,0),52,pants="#4a5a80",shoe="#e8313f",**B2,L=(.22,-1.0,1.10),R=(.22,-.42,1.10),wl=1,mouth="open",extra=AP); T=C("#8f9fb5",.3,.5); lathe([(0,0),(.40,0),(.44,.24),(.40,.24),(.38,.06),(0,.05)],T,(.60,-.62,1.02)); ball((.60,-.62,1.24),(.39,.39,.07),C("#ffe08a",.3,.5)); [ball(p,(.17,)*3,C("#e8313f",.8,0)) for p in ((.22,-1.0,1.12),(.22,-.45,1.12))]; cam.update(tgt=(.12,0,1.42),w=3.9)
        if i==4:
            cam.update(tgt=(0,0,1.75),w=3.9); [slab([(x-.13,z),(x+.13,z),(x,z-.26)][::-1],1.36,1.38,C(c_,.6),.004) for x,z,c_ in [(-1.75+q*.32,3.42-.16*math.sin(q/11*math.pi),("#ff6b6b","#ffd04a","#5fc244","#4a90f0")[q%4]) for q in range(12)]]; tube([(-1.95,1.37,3.44),(-.9,1.37,3.32),(0,1.37,3.26),(.9,1.37,3.32),(1.95,1.37,3.44)],.015,C("#ffffff")); person((0,.10,.50),**B,L=(-.95,-.25,1.50),R=(.95,-.25,1.50),eye="happy",mouth="open",extra=AP); c=(0,-1.0,.85); cyl((0,-1,.88),.80,.05,C("#ffffff",.3,.5)); cyl((0,-1,1.08),.64,.36,C("#ffd08a"),w=.05); cyl((0,-1,1.27),.67,.15,C("#ff8fb5",.3,.4),w=.06); [ball((math.cos(t)*.64,-1+math.sin(t)*.64,1.20-.05*(q%2)),(.09,.08,.13),C("#ff8fb5",.3,.4),seg=20) for q,t in [(q,q/16*math.tau) for q in range(16)]]; [ball((math.cos(t)*.46,-1+math.sin(t)*.46,1.42),(.10,.10,.12),C("#e8242e",.2,.6),seg=20) for t in [q/7*math.tau+.2 for q in range(7)]]
            [(tube([(x,-1,1.34),(x,-1,1.54)],.035,C(c_)),ball((x,-1,1.61),(.04,.04,.07),C("#ffb42e",.5,0,1.5),seg=14)) for x,c_ in ((-.2,"#4a90f0"),(0,"#6fcb45"),(.2,"#ffb531"))]; spark([(-1.25,-.9,1.1,.15),(1.25,-.9,1.15,.15),(1.45,-.9,2.1,.12),(-1.45,-.9,2.15,.12)])
    elif s=="doc":
        Gd=dict(hair="pony",star=0); GO=dict(hair="bob",top="#ffb531",pants="#4a7fcb")
        if i==1:
            room("#cfe0ff","#c99a6a"); window(1.28,2.7,s=.95,cur="#9a8af0"); pic(-1.2,2.55,"cat",.7); bed("#8fa8f0"); person((0,.30,.40),tilt=7,hair="bob",top="#ffb531",legs=0,L=None,R=None,eye="sick",mouth="sad",cheek="#ff4a3a",hat="cool",extra=lambda:(tube([(.05,-.60,1.50),(.42,-.80,1.42)],.034,C("#ffffff",.2,.7)),ball((.43,-.80,1.42),(.06,)*3,C("#e8242e"),seg=16),[ball(on((0,0,1.74),HR,u,v,1.03)[0],(.045,.03,.065),C("#5cc4ff",.1,1),seg=16) for u,v in ((-46,18),(46,12))])); cam.update(tgt=(0,0,1.42),w=3.5)
        if i==2:
            room("#d5f5ea","#e8d5b5",rug="#8fd3c0"); pic(-.05,2.75,"cat",.62); i==2 and shelf(-1.35,2.72,.95); box((1.35,1.55,2.6),(.62,.08,.62),C("#ffffff"),.04); [box((1.35,1.48-j*.012,2.6),q,C("#e8313f"),.01) for j,q in enumerate(((.40,.05,.13),(.13,.05,.40)))]
            cyl((.78,.0,.28),.42,.56,C("#7fb0ff"),w=.06); person((.78,-.02,.20),-38,k=.92,**GO,sit=1,lf=(.50,.05),rf=(.50,.05),L=(-.50,-.42,.62),R=(.50,-.42,.62),mouth="smile")
            def st(): S=C("#4a5a80",.4,.4); tube([(-.24,-.18,1.16),(-.20,-.42,.98),(0,-.44,.80),(.20,-.42,.98),(.24,-.18,1.16)],.03,S); [tube([on((0,0,.8),(.42,.35,.6),s_*12,v,1.03)[0] for v in (-35,0,30)],.012,C("#c5d0de")) for s_ in (0,)]
            person((-.85,-.05,0),42,k=1.12,hair="short",hc="#4a3024",top="#ffffff",pants="#4aa7dc",shoe="#ffffff",star=0,L=(-.30,-.65,.72),R=(.36,-.52,1.05),wl=0,mouth="smile",hat="glasses",extra=st); tube([(-.35,-.62,.95),(-.05,-.82,.82),(.20,-.72,.98),(.42,-.45,.88)],.028,C("#4a5a80",.4,.4)); ball((.46,-.42,.90),(.10,.10,.10),C("#c5d0de",.2,.8)); cam.update(tgt=(-.02,0,1.36),w=3.8)
        if i==3:
            room("#ffe6bf","#c99a6a"); window(-1.25,2.6,s=1.0,cur="#9a8af0"); pic(1.2,2.55,"flower",.7); person((0,.05,.18),**GO,legs=0,L=(-.60,-.62,.92),R=(.46,-.82,1.30),mouth="o",eye="dot",cheek="#ff7a6a"); table(cloth="#b8a8f5")
            tube([(.52,-.86,1.36),(.16,-.86,1.46)],.032,C("#c5d0de",.2,.7)); ball((.09,-.86,1.47),(.12,.09,.05),C("#c5d0de",.2,.7)); ball((.09,-.87,1.50),(.10,.075,.045),C("#d8306a",.1,.8)); lathe([(0,0),(.23,0),(.25,.08),(.25,.46),(.12,.62),(.12,.70),(0,.70)],C("#d8306a",.15,.9),(-.82,-.92,.85)); cyl((-.82,-.92,1.62),.15,.16,C("#ffffff")); box((-.82,-1.17,1.10),(.34,.05,.28),C("#ffffff"),.03); [box((-.82,-1.21-j*.008,1.10),q,C("#e8313f"),.005) for j,q in enumerate(((.18,.03,.06),(.06,.03,.18)))]
            lathe([(0,0),(.14,0),(.17,.40),(.15,.40),(.13,.05),(0,.05)],C("#d5f0ff",.08,1),(.92,-.88,.85)); cyl((.92,-.88,1.02),.13,.26,C("#8fd8ff",.1,1)); cam.update(tgt=(0,0,1.42),w=3.3)
        if i==4:
            meadow(); tree(1.62,2.4,.95,fruit="#ff4f4f"); person((0,-.2,.10),0,**GO,L=(-.98,-.15,1.55),R=(.98,-.15,1.55),lf=(.22,.16),rf=(-.10,.0),eye="happy",mouth="open"); [flowerS(x,y,c_,1.2) for x,y,c_ in ((-1.4,.2,"#ff6fa8"),(1.3,-.2,"#ffffff"),(-1.1,-1.0,"#ffd04a"))]; spark([(1.22,-.9,2.15,.14),(-1.25,-.9,2.25,.12)]); cam.update(tgt=(0,0,1.30),w=3.4)
    elif s=="frog":
        sky("#1f86b8","#7fdcf0",-.8,3.2,5); i<4 and [ball((x,4.5,z),(.10,.1,.10*1),C("#d5f8ff",.2,.5,.3),seg=16) for x,z in ((-1.4,2.2),(1.6,1.5),(1.2,2.9))]; plane(grain("#cfb277","#e6cf98",5,.95,.5,.05),-.45); i<4 and [rays_(x,w_) for x,w_ in ((-1.7,.5),(-.5,.35),(.7,.6))]; i<4 and [coral(x,y,c_,k_) for x,y,c_,k_ in ((-.95,1.3,"#ff7f9f",.75),(1.05,1.5,"#ffb04a",.7),(.2,2.4,"#c98af0",.8))]; [ball((x,y,-.42),(r,r*.7,r*.6),C(c_,.8),seg=28) for x,y,r,c_ in ((-1.5,.6,.36,"#8fa0ad"),(1.45,.8,.45,"#7f93a5"),(1.0,-.4,.18,"#a9b7c2"))]
        for x,y,h in ((-1.75,1.2,2.0),(-1.45,1.5,1.5),(1.8,1.4,2.2),(1.5,1.7,1.5)): [kelp(x+dx,y+dy,h*q,c_) for dx,dy,q,c_ in ((0,0,1,"#3fa85a"),(.16,.15,.72,"#59c06a"),(-.15,.1,.60,"#2f9152"))]
        cam.update(loc=(0,-10,1.7),tgt=(0,0,1.15),w=3.4); BK="#56678a"; GN="#5fc93f"
        if i==1:
            jm=bpy.data.materials.new("j"); jm.use_nodes=True; b=jm.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value=lin("#dff8ff"); b.inputs["Alpha"].default_value=.20; b.inputs["Roughness"].default_value=.05; b.inputs["Coat Weight"].default_value=1
            P=[(0,0),(.62,.05),(-.62,.02),(.32,.55),(-.32,.56),(.32,-.52),(-.32,-.52),(.0,1.05),(.92,.58),(-.92,.56)]
            for q,(x,z) in enumerate(P): y=-.3-.12*(q%3); ball((x,y,1.0+z),(.36,.34,.36),jm); ball((x,y,1.0+z),(.17,.16,.17),C("#1f2430",.4,.4),seg=32)
        def tad(leg):
            c=(-.42,-.4,1.2); R_=(.66,.58,.60); ball(c,R_,C(BK,.3,.5),seg=64); v=[]; pts=[(.0,.36),(.5,.40),(1.0,.28),(1.45,.30),(1.95,.04)]
            W_=[(t/24*1.95,(.30-.02*t/24)*(1-(t/24)**3)**.6*(1+.10*math.sin(t/24*9))) for t in range(25)]; slab([(x-.05,1.2-h+.08*math.sin(x*2.6)) for x,h in W_]+[(x-.05,1.2+h+.08*math.sin(x*2.6)) for x,h in W_[::-1][1:]],-.38,-.30,C("#8fa3c4",.4,.4),.03); tube([(0,-.36,1.2),(.5,-.36,1.27),(1.0,-.36,1.24),(1.6,-.36,1.13)],.17,C(BK,.3,.5),rads=[1.7,1.1,.7,.2])
            [spot(c,R_,u-10,6,.18,.19,C("#ffffff",.3),.03) for u in (-22,22)]; face(c,R_,1.15,look=-10,ev=5)
            if leg:
                for y,dx in ((-.05,.20),(-.74,0)):   # 後腳：大髀向後、小腿向前、腳掌有蹼
                    L_=C("#5f7f6a" if y>-.5 else "#6b8f72",.35,.5); H0=V((.02+dx,y,.98)); K0=V((.52+dx,y-.04,.80)); A0=V((.22+dx,y-.06,.50)); tube([H0,(H0+K0)/2+V((0,0,.05)),K0],.12,L_,rads=[1.35,1.15,.75]); ball(K0,(.092,)*3,L_,seg=20); tube([K0,(K0+A0)/2,A0],.088,L_,rads=[1,.95,.7]); ball(A0,(.066,)*3,L_,seg=16)
                    T_=[(.36,-.02),(.33,-.15),(.22,-.24)]; [(tube([A0,A0+V((a,-.02,b))],.036,L_,rads=[1.3,.9]),ball(A0+V((a,-.02,b)),(.050,)*3,L_,seg=14)) for a,b in T_]; mesh("web",[A0]+[A0+V((a*.8,-.02,b*.8)) for a,b in T_],[(0,1,2),(0,2,3)],C("#8fb394",.4,.4)).modifiers.new("t","SOLIDIFY").thickness=.03
        if i==2: grp(lambda:tad(0),(-.12,0,.16),s=.84); bub([(-1.25,-.5,1.85,.07),(-1.12,-.5,2.15,.10),(-1.28,-.5,2.5,.06)])
        if i==3: grp(lambda:tad(1),(-.12,0,.24),s=.84); bub([(-1.25,-.5,1.85,.07),(-1.12,-.5,2.15,.10),(-1.28,-.5,2.5,.06)])
        if i==4:
            bpy.data.objects.remove([o for o in bpy.data.objects if o.name.startswith("sky")][0]); sky("#d9f6d0","#8fdcf5",.6,3.6,8); box((0,3,.10),(30,13,.5),C("#3fb4dd",.08,1),.02); lathe([(0,0),(1.25,.0),(1.42,.05),(1.38,.09),(0,.05)],C("#3f9f45",.4,.4),(0,-.5,.38),yk=.62); [tube([(0,-.5,.45),(math.cos(t)*1.2,-.5+math.sin(t)*.72,.47)],.018,C("#8fd968")) for t in [q/9*math.tau for q in range(9)]]
            F_=C(GN,.35,.5); BE=C("#e6f7b0",.5,.2); c=(0,-.5,1.62); R_=(.78,.62,.58)
            ball((0,-.42,.92),(.58,.48,.52),F_,seg=48); spot((0,-.42,.92),(.58,.48,.52),0,-4,.38,.40,BE,.05); ball(c,R_,F_,seg=64); [ball((s_*.42,-.55,2.12),(.26,.24,.26),F_) for s_ in (-1,1)]
            for s_ in (-1,1): e=(s_*.42,-.55,2.13); spot(e,(.26,.24,.26),0,2,.17,.18,C("#ffffff"),.04); spot(e,(.26,.24,.26),0,2,.10,.12,C("#1c0f0c",.06,1),.075); ball((e[0]+.04,-.86,2.19),(.035,.02,.035),C("#ffffff",.4,0,1.5),seg=14); spot(c,R_,s_*42,-8,.12,.08,C("#ff8f8a",.6,0),.02); ball((s_*.62,-.50,.66),(.36,.34,.24),F_); [ball((s_*(.62+.16*a),-.92,.52),(.13,.18,.07),F_,seg=20) for a in (-1,0,1)]; tube([(s_*.42,-.62,1.12),(s_*.52,-.95,.85),(s_*.30,-1.05,.58)],.10,F_); ball((s_*.30,-1.08,.55),(.15,.14,.07),F_)
            tube([on(c,R_,u,v,1.015)[0] for u,v in ((-28,-10),(-14,-20),(0,-23),(14,-20),(28,-10))],.028,C("#2f6a28"),rads=[.7,1,1,1,.7]); cam.update(tgt=(0,0,1.32),w=3.3)
    elif s=="slide":
        meadow(lambda x,y:abs(y)<1.5,fn=0,tr=0); fence(-4.5,4.5,2.6); tree(-2.0,4.2,1.0); tree(2.2,4.4,.9); bush(.9,3.2,.8); nob(box((0,0,.01),(9,3,.05),grain("#f2cf8a","#ffe6b0",6,.95,.5,.04),.02)); lathe([(0,0),(.13,0),(.18,.24),(.16,.24),(0,.05)],C("#4a90f0",.3,.5),(-.35,-1.0,.03)); ball((.02,-1.02,.05),(.22,.18,.12),grain("#f2cf8a","#ffe6b0",6,.95,.5,.04)); Y=C("#ffc02e",.3,.5); B_=C("#2f7be8",.3,.5); R0=C("#ff4f5e",.25,.7)
        [box((x,y,1.05),(.13,.13,2.1),B_,.03) for x in (-1.75,-.95) for y in (-.1,.85)]; box((-1.35,.38,1.72),(.98,1.1,.12),Y,.04); [box((-1.75,.38,z),(.09,1.0,.08),Y,.02) for z in (.4,.8,1.2)]; [tube([(-1.75,y,2.1),(-1.75,y,2.45),(-.95,y,2.45),(-.95,y,2.1)],.055,R0) for y in (.88,)]
        pr=[(-.95,1.78),(-.65,1.72),(-.2,1.32),(.35,.80),(.85,.44),(1.25,.32),(1.65,.32)]
        L=[]; 
        for a_ in range(len(pr)-1):
            p0,p1,p2,p3=pr[max(0,a_-1)],pr[a_],pr[a_+1],pr[min(len(pr)-1,a_+2)]
            for j in range(6): t=j/6; L.append(tuple(.5*((2*p1[k])+(p2[k]-p0[k])*t+(2*p0[k]-5*p1[k]+4*p2[k]-p3[k])*t*t+(-p0[k]+3*p1[k]-3*p2[k]+p3[k])*t**3) for k in (0,1)))
        L.append(pr[-1]); cs=[(-.02,.20),(.02,.03),(.12,0),(.64,0),(.74,.03),(.78,.20)]; v=[(x,y,z+h) for x,z in L for y,h in cs]; n_=len(cs); o=mesh("sl",v,[(a*n_+b,a*n_+b+1,(a+1)*n_+b+1,(a+1)*n_+b) for a in range(len(L)-1) for b in range(n_-1)],R0); o.modifiers.new("t","SOLIDIFY").thickness=.06; [tube([(x,y,z+.21) for x,z in L[::3]],.05,Y) for y in (-.02,.78)]; box((1.35,.38,.14),(.12,.5,.28),B_,.03)
        S_=dict(hood=1,hair="bob",k=.62); cam.update(tgt=(-.05,0,1.52),w=4.35)
        def rider(x,z,l,**q): person((x,.36,z),62,lean=0,roll=0,lf=(.62,-.0),rf=(.62,-.0),**S_,**q)
        if i==1: rider(-1.18,1.62,0,L=(-.62,-.45,.62),R=(.62,-.45,.62),mouth="smile")
        if i==2: rider(-.32,1.30,0,L=(-.85,-.10,1.42),R=(.85,-.10,1.42),mouth="open",eye="happy")
        if i==3: rider(.62,.44,0,L=(-.85,-.10,1.42),R=(.85,-.10,1.42),mouth="open",eye="happy")
        if i==4: person((1.02,-.75,.03),4,hood=1,hair="bob",k=.74,L=(-.95,-.15,1.50),R=(.95,-.15,1.50),lf=(.10,.06),mouth="open",eye="happy"); spark([(.12,-1,1.85,.12),(1.95,-1,2.0,.10)])
    elif s=="road":
        sky("#d9f4ff","#6fc4f7"); plane(grain("#626a78","#737b89",14,.95,.3,.02),0); PV=bricks("#f3dfb8","#e9cf9f","#c9ad7c",.62,.62,"xy",.5,.014,.85,0); box((-2.5,3,.04),(3.4,26,.24),PV,.04); box((3.55,3,.04),(3.0,26,.24),PV,.04); [box((-.82,3,.05),(.12,26,.24),C("#ffd04a"),.02)]
        [box((x,-.35,.015),(.30,2.3,.03),C("#ffffff",.8,0),.005) for x in (-.42,.12,.66,1.20,1.74)]
        grp(car,(1.02,4.9,.0),s=1.0)
        for x,y,w_,h,c_ in ((-2.2,7,2.0,3.6,"#ffb3a0"),(-.2,8,1.9,2.8,"#ffe0a0"),(1.8,7.6,1.9,4.0,"#a9d8f5"),(3.8,7,1.9,3.0,"#c9e8a8")): box((x,y,h/2),(w_,1,h),C(c_,.8,0),.05); (box((x,y,h+.06),(w_+.16,1.12,.16),C("#ffffff",.6),.04),[(box((x+a*.55,y-.51,b),(.42,.05,.50),C("#ffffff",.4),.02),box((x+a*.55,y-.54,b),(.32,.05,.40),C("#7cc4ee",.15,.8),.02)) for a in (-1,0,1) for b in [1.65+.80*q for q in range(max(0,int((h-1.35)/.80)))]],box((x,y-.55,.62),(w_*.8,.06,.85),C("#8fd3f5",.15,.8),.02),[box((x-w_*.45+(q+.5)*w_*.9/6,y-.78,1.16),(w_*.9/6,.55,.07),C("#ffffff" if q%2 else {"#ffb3a0":"#ff5a5a","#ffe0a0":"#4aa7dc","#a9d8f5":"#ff9d1f","#c9e8a8":"#e85fa0"}[c_],.6),.015,(rad(28),0,0)) for q in range(6)]); [grp(lambda:(tree(0,0,.62)),(x_,y_,.12)) for x_,y_ in ((-1.35,4.6),(3.05,4.4))] if 1 else 0
        go=i>1; D=C("#2f3a4a",.5,.3); tube([(2.20,.75,0),(2.20,.75,1.7)],.07,D); box((2.02,.66,2.42),(.78,.36,1.46),D,.10)
        ball((2.02,.46,2.76),(.30,.07,.30),C("#ff2a2a" if not go else "#5a2a30",.4,.2,1.3 if not go else 0)); ball((2.02,.46,2.08),(.30,.07,.30),C("#25e06a" if go else "#23483a",.4,.2,1.1 if go else 0))
        W=C("#ffffff" if 1 else "#000000",.5,0,.8); 
        if not go: ball((2.02,.37,2.92),(.055,.03,.055),W,seg=14); tube([(2.02,.37,2.82),(2.02,.37,2.70)],.05,W); [tube([(2.02+x*.03,.37,2.70),(2.02+x*.045,.37,2.57)],.028,W) for x in (-1,1)]
        else: ball((2.02,.37,2.24),(.055,.03,.055),W,seg=14); tube([(2.02,.37,2.15),(2.02,.37,2.03)],.045,W); [tube([(2.02,.37,2.03),(2.02+x*.10,.37,1.89)],.028,W) for x in (-1,1)]; [tube([(2.02,.37,2.13),(2.02+x*.12,.37,2.05)],.02,W) for x in (-1,1)]
        K=dict(hair="short",hc="#2f1d15",top="#ffd04a",pants="#2f7be8",shoe="#ffffff",bag="#e8313f",star=1,k=.98); cam.update(loc=(0,-10,3.0),tgt=(.20,0,1.45),w=4.55)
        if i==1: person((-1.0,-.35,.16),34,**K,mouth="smile",L=(-.60,-.25,.60),R=(.60,-.25,.60))
        if i==2: person((-1.0,-.35,.16),34,**K,mouth="open",L=(-.60,-.25,.60),R=(.80,-.45,1.62),extra=lambda:0)
        if i==3: person((-1.0,-.35,.16),10,**K,mouth="o",turn=-34,L=(-.60,-.25,.60),R=(.60,-.25,.60)); arrow(-1.42,-.9,2.72,-1); arrow(-.38,-.9,2.72,1)
        if i==4: person((.62,-.35,.03),40,**K,mouth="open",eye="happy",L=(-.62,.30,.72),R=(.72,-.28,1.72),lf=(.36,.05),rf=(-.30,.06))
    return cam,li
def tallw(PK,ex):                                   # 大人：同一個女仔，腳長啲、頭髮長啲
    def f(): 
        person((0,0,.62),-6,k=1.0,hair="long",top=PK,pants="#5a4a8a",legs=0,L=(-.80,-.10,.60),R=(.86,-.22,1.36),mouth="smile",slim=1); P_=C("#5a6ab0",.6,.1); ball((0,0,1.06),(.37,.30,.20),P_)
        for s_ in (-1,1): tube([(s_*.17,0,1.0),(s_*.19,-.02,.55),(s_*.19,0,.18)],.165,P_,rads=[1.1,1,.95]); ball((s_*.19,-.08,.10),(.15,.24,.11),C("#e8313f",.3,.5))
    grp(f); grp(ex,(0,0,.55))
def render(n):
    start(); cam,li=scene(n); bpy.context.view_layer.update()
    def area(loc,e,sz,col,tgt=(0,0,1.2)): l=bpy.data.lights.new("l","AREA"); l.energy=e; l.size=sz; l.color=col; o=bpy.data.objects.new("l",l); o.location=loc; o.rotation_euler=(V(tgt)-V(loc)).to_track_quat("-Z","Y").to_euler(); sc.collection.objects.link(o)
    area((-4,-6,6.5),li["key"],2.6,li["col"]); area((5,-5,3),li["key"]*.22,4,(.88,.93,1)); area((3.2,3.4,5.6),li["key"]*li.get("rim",.45),2.2,li["col"],(0,-.3,1.3))
    w=bpy.data.worlds.new("w"); sc.world=w; w.use_nodes=True; b=w.node_tree.nodes["Background"]; b.inputs[0].default_value=li["wc"]; b.inputs[1].default_value=li["world"]
    cd=bpy.data.cameras.new("c"); co=bpy.data.objects.new("c",cd); sc.collection.objects.link(co); co.location=cam["loc"]; d=V(cam["tgt"])-co.location; co.rotation_euler=d.to_track_quat("-Z","Y").to_euler(); cd.lens=36*d.length/cam["w"]; sc.camera=co; cd.dof.use_dof=True; cd.dof.focus_distance=d.length-.35; cd.dof.aperture_fstop=cam.get("f",.55)
    r=sc.render; r.engine="CYCLES"; sc.cycles.samples=SPP; sc.cycles.use_denoising=True; sc.cycles.adaptive_threshold=.04; sc.cycles.max_bounces=4; sc.cycles.transparent_max_bounces=12; r.threads_mode="FIXED"; r.threads=THR
    r.resolution_x=r.resolution_y=SIZE; r.image_settings.file_format="PNG"; r.image_settings.color_mode="RGB"; sc.view_settings.exposure=-.12; sc.view_settings.view_transform="Standard"; r.filepath=os.path.join(OUT,n+".png"); bpy.ops.render.render(write_still=True)
bad=[]
for x in NAMES:
    try: render(x); print("OK",x,flush=True)
    except Exception:
        import traceback; traceback.print_exc(); bad.append(x)
print("壞咗：",bad); sys.exit(1 if bad else 0)
