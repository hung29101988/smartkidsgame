# 餵餵小怪獸 6 隻毛公仔怪獸。用法：Blender -b -P furry.py -- 0-idle,1-open 出圖資料夾 大細 samples threads
# 表情：idle open chew win no blink
import bpy,sys,os,math,random
from mathutils import Vector,Matrix
from mathutils.bvhtree import BVHTree
A=sys.argv[sys.argv.index("--")+1:]; JOBS=A[0].split(","); OUT=A[1]; SIZE=int(A[2]); SPP=int(A[3]); THR=int(A[4]); rad=math.radians
def rgb(h): h=h.lstrip("#"); return tuple(((int(h[i:i+2],16)/255+.055)/1.055)**2.4 if int(h[i:i+2],16)>10 else int(h[i:i+2],16)/255/12.92 for i in (0,2,4))+(1,)
# 深色 淺色 肚 角/斑 眼珠
COL=[("#45c44c","#98e860","#f1ffcf","#ffb52e","#2f9e6e"),("#ff74b4","#ffb3d6","#ffeaf4","#ffd84a","#8a4bd6"),("#3f9cff","#8ad2ff","#e6f6ff","#ff9a3c","#2467c9"),
     ("#ff9226","#ffc257","#fff0cc","#e8434f","#9a5a1e"),("#9160f2","#c3a0ff","#efe4ff","#4fd6bf","#1f9e8f"),("#ffc814","#ffec70","#fffbe0","#ff7a4a","#3f8fe0"),("#7fd0f2","#dcf6ff","#ffffff","#3f9fd0","#2f86d0"),("#e8404f","#ff8f86","#ffe9df","#ffcf3a","#7a4a26")]
# 貼紙：(身形, 顏色, 表情, 手, 頭頂)；手 u=兩隻舉高 r=右手舉高 d=垂低 e=扶住蛋殼
STK={"chef":(3,3,"win","u",-1),"sleepy":(4,4,"sleep","d",-1),"birthday":(1,1,"win","u",-1),"egg":(0,0,"idle","e",0),"ice-cream":(5,5,"win","r",5),"swimming":(2,2,"win","u",2),"winter":(0,6,"idle","u",-1),"king":(3,7,"idle","r",-1)}
def arc(p,q,r0,r1,n=9,bend=(0,0,0)): p,q,b=Vector(p),Vector(q),Vector(bend); return [(p.lerp(q,t)+b*4*t*(1-t),(r0+(r1-r0)*t,)*3) for t in [i/(n-1) for i in range(n)]]
# 身形：一堆波（中心, 半徑）之後溶埋做一件。z 腳底 0、頂唔好過 2.1
BODY=[ [((0,0,1.18),(.98,.84,.96)),((0,.02,.86),(1.0,.86,.72))],
       [((0,0,1.02),(1.0,.86,.86)),((0,0,1.62),(.76,.70,.60))],
       [((0,0,1.10),(1.08,.90,.92)),((0,0,1.55),(.94,.80,.60))],
       [((0,0,1.02),(1.10,.90,.86)),((0,0,1.46),(.92,.78,.66))],
       [((0,0,.98),(.92,.82,.82)),((0,0,1.62),(.84,.76,.58))],
       [((0,0,1.00),(.96,.86,.84)),((0,0,1.56),(.86,.76,.66))] ]
FOOT=[.42,.40,.46,.44,.38,.44]; SHX=[.84,.80,.94,.94,.78,.80]
def build(job):
    sk=next((k for k in STK if job.startswith("w-") and k in job),None)
    if sk: i,ci,ps,arm,top=STK[sk]
    else: i,ps=job.split("-"); i=ci=top=int(i); arm="u" if ps in("open","win") else "c" if ps=="chew" else "d"
    random.seed(ci); bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene
    dk,lt,be,ac,ey=COL[ci]; wide=ps in("open","win")
    def add(me,name="o"): o=bpy.data.objects.new(name,me); sc.collection.objects.link(o); return o
    def mat(c,rough=.35,coat=.5,sss=0):
        m=bpy.data.materials.new("m"); m.use_nodes=True; b=m.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value=rgb(c); b.inputs["Roughness"].default_value=rough; b.inputs["Coat Weight"].default_value=coat; b.inputs["Coat Roughness"].default_value=.08; return m
    def ball(c,r,m,rot=(0,0,0),seg=48):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=seg,ring_count=seg//2,radius=1,location=c,rotation=rot); o=bpy.context.object; o.scale=r; o.data.materials.append(m); o.data.polygons.foreach_set("use_smooth",[True]*len(o.data.polygons)); return o
    def tube(P,r,m,rads=None,cyc=False):
        cu=bpy.data.curves.new("c","CURVE"); cu.dimensions="3D"; cu.bevel_depth=r; cu.bevel_resolution=8; cu.use_fill_caps=True; s=cu.splines.new("NURBS"); s.points.add(len(P)-1); s.order_u=3; s.use_endpoint_u=True; s.use_cyclic_u=cyc; s.resolution_u=16
        for k,(q,p) in enumerate(zip(s.points,P)): q.co=(*p,1); q.radius=rads[k] if rads else 1
        o=add(cu); cu.materials.append(m); return o
    # ---- 毛色：用位置計，毛同皮一齊轉色 ----
    def furmat():
        m=bpy.data.materials.new("fur"); m.use_nodes=True; T=m.node_tree; N=T.nodes; b=N["Principled BSDF"]; g=N.new("ShaderNodeNewGeometry"); sp=N.new("ShaderNodeSeparateXYZ"); T.links.new(g.outputs["Position"],sp.inputs[0])
        def math_(op,a,c,cl=False):
            n=N.new("ShaderNodeMath"); n.operation=op; n.use_clamp=cl
            for k,v in enumerate((a,c)):
                if isinstance(v,(int,float)): n.inputs[k].default_value=v
                else: T.links.new(v,n.inputs[k])
            return n.outputs[0]
        def mix(f,a,c):
            n=N.new("ShaderNodeMix"); n.data_type="RGBA"; T.links.new(f,n.inputs[0])
            for k,v in ((6,a),(7,c)):
                if isinstance(v,tuple): n.inputs[k].default_value=v
                else: T.links.new(v,n.inputs[k])
            return n.outputs[2]
        X,Y,Z=sp.outputs; col=mix(math_("MULTIPLY",math_("SUBTRACT",Z,.25),.6,True),rgb(dk),rgb(lt))
        def spot(col,x,z,rx,rz,c,soft=5,y=0,both=False):
            xx=math_("ABSOLUTE",X,0) if both else X
            d=math_("ADD",math_("POWER",math_("ABSOLUTE",math_("DIVIDE",math_("SUBTRACT",xx,x),rx),0),2),math_("POWER",math_("ABSOLUTE",math_("DIVIDE",math_("SUBTRACT",Z,z),rz),0),2))
            f=math_("MULTIPLY",math_("MULTIPLY",math_("SUBTRACT",1.1,d),soft,True),math_("MULTIPLY",math_("SUBTRACT",y,Y),12,True)); return mix(f,col,rgb(c))
        col=spot(col,0,.60,.56,.46,be,3)
        for x,z,r in (((-.72,1.86,.10),(.78,1.78,.12),(.60,2.00,.08)) if i!=2 else ((-.98,1.22,.11),(-.88,1.44,.07),(.98,1.30,.10))): col=spot(col,x,z,r,r,ac,6)
        col=spot(col,.68,CH,.15,.10,"#ff8a9c",1.0,both=True)
        hi=N.new("ShaderNodeHairInfo"); hv=N.new("ShaderNodeHueSaturation"); T.links.new(col,hv.inputs["Color"]); v=math_("ADD",math_("MULTIPLY",hi.outputs["Random"],.20),math_("ADD",.90,math_("MULTIPLY",hi.outputs["Intercept"],.32))); T.links.new(v,hv.inputs["Value"])
        T.links.new(hv.outputs[0],b.inputs["Base Color"]); b.inputs["Roughness"].default_value=.55; b.inputs["Sheen Weight"].default_value=.35; b.inputs["Specular IOR Level"].default_value=.3; return m
    EX,EZ,ER=(0,1.66,.44) if i==4 else ((.38,.37,.42,.40,0,.37)[i],(1.62,1.62,1.60,1.55,0,1.62)[i],(.34,.33,.33,.34,0,.33)[i]); MZ=(1.02,1.04,1.02,.98,1.0,1.04)[i]; CH=MZ+.10
    FUR=furmat(); AC=mat(ac,.32,.6); DK=mat("#2b1d2e",.3,.6); WH=mat("#ffffff",.12,1); NAIL=mat(be,.3,.7); IN=mat("#8e1c35",.5,.2); TG=mat("#ff7f98",.35,.5)
    # ---- 身體、手、腳溶埋一件 ----
    P=list(BODY[i]); HAND=[]
    for s in (-1,1):
        f=FOOT[i]; P+=[((s*f,-.10,.20),(.31,.40,.20)),((s*f,0,.40),(.30,.32,.34))]
        sh=Vector((s*SHX[i],-.08,1.12)); h=sh+Vector((s*(.27 if SHX[i]<.9 else .19),-.26,.56) if arm=="u" or (arm=="r" and s>0) else (s*.02,-.62,-.12) if arm=="c" else (s*.17,-.66,-.10) if arm=="e" else (s*(.26 if SHX[i]<.9 else .17),-.36,-.34)); P+=arc(sh,h,.20,.135,9,(s*.09,0,-.05)); d=(h-sh).normalized(); P+=[(h,(.19,)*3)]; HAND.append((h,d))
        side=d.cross(Vector((0,1,0))).normalized()
        for a,l in ((-.72,.30),(0,.35),(.72,.30)): e=(d*math.cos(a)+side*math.sin(a)).normalized(); P+=arc(h+e*.08,h+e*l,.095,.092,5)
        if ps=="chew": P+=[((s*.58,-.44,MZ+.02),(.36,.36,.30))]
    if top==2: P+=[((s*.70,.05,2.02),(.32,.17,.32)) for s in (-1,1)]
    if i==4: P+=[x for s in (-1,1) for x in arc((s*.66,.05,1.86),(s*1.02,.05,2.10),.20,.09,6)]
    if top==5: P+=[x for s in (-1,1) for x in [((s*(.34+.05*k),.03+.02*k,2.05+.115*k),((.15,.17,.185,.19,.17,.12)[k],.11,.16)) for k in range(6)]]
    if i in(0,3) and not sk: P+=arc((.55,.55,.55),(1.22,.45,.52),.26,.10,8,(0,0,-.10))          # 尾
    vs=[]; fs=[]; import bmesh; bm=bmesh.new()
    for c,r in P: bmesh.ops.create_icosphere(bm,subdivisions=4,radius=1,matrix=Matrix.Translation(c)@Matrix.Diagonal((*r,1)))
    me=bpy.data.meshes.new("b"); bm.to_mesh(me); bm.free(); o=add(me,"body"); q=o.modifiers.new("r","REMESH"); q.mode="VOXEL"; q.voxel_size=.03; q.use_smooth_shade=True; q=o.modifiers.new("s","SMOOTH"); q.factor=.5; q.iterations=9
    def bake(o): dg=bpy.context.evaluated_depsgraph_get(); m2=bpy.data.meshes.new_from_object(o.evaluated_get(dg)); o.modifiers.clear(); o.data=m2; return o
    bake(o); o.data.materials.clear(); o.data.materials.append(FUR); bv=BVHTree.FromPolygons([v.co for v in o.data.vertices],[p.vertices[:] for p in o.data.polygons])
    def hit(x,z): p,n,_,_=bv.ray_cast(Vector((x,-6,z)),Vector((0,1,0))); return (p,n) if p else (Vector((x,-.3,z)),Vector((0,-1,0)))
    # ---- 真係挖個口 ----
    shp=dict(idle=(.34,.25),open=(.50,.56),win=(.44,.38),blink=(.34,.25),sleep=(.17,.20)).get(ps); mouth=lambda x,z:False
    if shp:
        w,h=shp; topz=MZ+h*.42; tp=lambda x:topz+h*.20*(x/w)**2; bt=lambda x:topz+h*.20-h*1.10*math.sqrt(max(0,1-abs(x/w)**2.3)); K=28
        xs=[-w*math.cos(k/K*math.pi) for k in range(K+1)]; L=[(x,bt(x)) for x in xs]+[(x,tp(x)) for x in xs[::-1][1:-1]]; n=len(L); yb=hit(0,MZ)[0].y+(.46 if wide else .30)
        cm=bpy.data.meshes.new("cut"); cm.from_pydata([(x,-3,z) for x,z in L]+[(x*.86,yb,MZ+(z-MZ)*.86) for x,z in L],[],[tuple(range(n)),tuple(range(n,2*n))[::-1]]+[(k,k+n,(k+1)%n+n,(k+1)%n) for k in range(n)]); cm.update(); b_=bmesh.new(); b_.from_mesh(cm); bmesh.ops.recalc_face_normals(b_,faces=b_.faces); b_.to_mesh(cm); b_.free()
        cm.materials.append(IN); c=add(cm); q=o.modifiers.new("b","BOOLEAN"); q.object=c; q.operation="DIFFERENCE"; q.solver="EXACT"
        try: q.material_mode="TRANSFER"
        except Exception as e: print("mat mode",e)
        bake(o); bpy.data.objects.remove(c); fy=hit(0,bt(0))[0].y; ball((0,fy+.22,bt(0)+h*.02),(w*.62,.30,h*.34),TG)
        mouth=lambda x,z:abs(x)<w and bt(x)-.035<z<tp(x)+.035
        T_=[(-.42,.075,.10),(.42,.075,.10)] if i in(0,2,5) else [(0,.10,.11)] if i==3 else [(-.16,.085,.10),(.16,.085,.10)] if i==1 else [(-.55,.06,.10),(-.18,.06,.08),(.18,.06,.08),(.55,.06,.10)]
        kk=1 if wide else .72
        for x,a,b in T_: x*=w; p=hit(x,tp(x)+.05)[0]; ball((x,p.y+.07,tp(x)-b*kk*.45),(a*kk,.06,b*kk),WH,seg=32)
        # 口唇一圈
        LP=[hit(x,z+(.012 if z>MZ else -.012)) for x,z in L[::2]]; tube([p+n_*.012 for p,n_ in LP],.022,mat(dk,.5,.2),cyc=True)
    else:
        LL=dict(chew=[(-.25,.09),(-.13,-.04),(0,.045),(.13,-.04),(.25,.09)],no=[(-.26,-.09),(-.14,.03),(0,.0),(.14,.05),(.26,-.05)])[ps]
        tube([hit(x,MZ+z)[0]+Vector((0,-.075,0)) for x,z in LL],.036,DK)
        if ps=="no": p=hit(.10,MZ-.06)[0]; ball((.10,p.y-.07,MZ-.09),(.105,.05,.13),TG)
        if ps=="chew":
            for x,z,r in ((-.27,.10,.035),(.30,-.03,.03),(.05,-.12,.028)): p=hit(x,MZ+z)[0]; ball((x,p.y-.08,MZ+z),(r,)*3,AC,seg=16)
    # ---- 眼 ----
    look=dict(open=(0,-.10),chew=(0,-.06),no=(.0,-.12)).get(ps,(0,.0)); shut=ps in("win","blink","sleep"); LID=mat(lt,.5,.1); eyesP=[]
    for s in ((0,) if i==4 else (-1,1)):
        p,_=hit(s*EX,EZ); c=Vector((s*EX,p.y+ER*.42,EZ)); eyesP.append((c,ER))
        if shut:
            ball(c,(ER,ER,ER*.98),LID,seg=64); u=1 if ps=="win" else -1
            Q=[]
            for k in range(9): a=rad(-62+124*k/8); zz=ER*(.34*math.cos(a*1.35)-.10)*u; xx=ER*math.sin(a)*.86; Q.append(c+Vector((xx,-math.sqrt(max(.0,ER*ER-xx*xx-zz*zz))*1.0-.012,zz)))
            tube(Q,.036 if i!=4 else .046,DK); continue
        ball(c,(ER,)*3,WH,seg=64); g=Vector((-s*.17+look[0],-1,look[1]+.03)).normalized(); R_=g.to_track_quat("Z","Y").to_euler()
        def cap(ang,m,k):          # 眼珠：包住眼波嘅一塊圓蓋
            V=[(0,0,ER*k)]; F=[]; S=48; J=10
            for a in range(1,J+1):
                t=ang*a/J; V+=[(math.sin(t)*math.cos(b/S*math.tau)*ER*k,math.sin(t)*math.sin(b/S*math.tau)*ER*k,math.cos(t)*ER*k) for b in range(S)]
            F=[(0,1+b,1+(b+1)%S) for b in range(S)]+[(1+a*S+b,1+(a+1)*S+b,1+(a+1)*S+(b+1)%S,1+a*S+(b+1)%S) for a in range(J-1) for b in range(S)]
            e=bpy.data.meshes.new("i"); e.from_pydata(V,[],F); e.materials.append(m); e.polygons.foreach_set("use_smooth",[True]*len(F)); x=add(e); x.location=c; x.rotation_euler=R_
        big=1.0 if i!=4 else .92; cap(rad(43*big),mat("#2b1d2e",.2,1),1.006); cap(rad(39*big),mat(ey,.2,1),1.012); cap(rad(27*big),mat("#1a1220",.12,1),1.018)
        GL=bpy.data.materials.new("gl"); GL.use_nodes=True; b=GL.node_tree.nodes["Principled BSDF"]; b.inputs["Emission Color"].default_value=(1,1,1,1); b.inputs["Emission Strength"].default_value=1.0
        for dx,dz,r in ((.30,.34,.17),(-.24,-.22,.085)): v=(g+Vector((dx,0,dz))).normalized(); ball(c+v*ER*1.0,(r*ER,r*ER*.55,r*ER),GL,seg=24)
        low=dict(chew=-.30,no=.12,idle=-.27,open=-.32)[ps]                                   # 眼瞼
        V=[];F=[];S=48;J=12; tilt=(s*.30 if ps=="no" else 0)
        for a in range(J+1):
            for b in range(S+1):
                x_=-math.pi/2+math.pi*b/S; zt=(.62-low*1.0); th=math.asin(min(1,max(-1,zt)))+ (math.pi/2-math.asin(min(1,max(-1,zt))))*a/J; V.append((math.cos(th)*math.sin(x_)*ER*1.055,-math.cos(th)*math.cos(x_)*ER*1.055,math.sin(th)*ER*1.055))
        F=[(a*(S+1)+b,a*(S+1)+b+1,(a+1)*(S+1)+b+1,(a+1)*(S+1)+b) for a in range(J) for b in range(S)]
        e=bpy.data.meshes.new("l"); e.from_pydata(V,[],F); e.materials.append(LID); e.polygons.foreach_set("use_smooth",[True]*len(F)); x=add(e); x.location=c; x.rotation_euler=(0,tilt,0); q=x.modifiers.new("t","SOLIDIFY"); q.thickness=.03; q.offset=1
        if i==1: [tube([c+Vector((s*math.sin(a)*ER*1.02,-math.cos(a)*ER*.95,ER*(.55-low))),c+Vector((s*math.sin(a)*ER*1.30,-math.cos(a)*ER*1.12,ER*(.86-low)))],.026,DK,rads=[1,.35]) for a in (rad(38),rad(62),rad(86))]
    # ---- 角、腳甲 ----
    for s in (-1,1):
        for t in (-1,0,1): ball((s*FOOT[i]+t*.15,-.47-.03*(t==0),.11),(.065,.07,.068),NAIL,seg=24)
    if top==0:
        for s in (-1,1):
            H=[Vector((s*.44,-.02,1.92)),Vector((s*.60,-.03,2.16)),Vector((s*.62,-.05,2.40)),Vector((s*.52,-.07,2.60))]; tube(H,.17,AC,rads=[1.15,.95,.6,.14])
            for t,r in ((.38,.158),(.60,.125)): k=t*3; a=int(k); p=H[a].lerp(H[a+1],k-a); d=(H[a+1]-H[a]).normalized(); u=d.orthogonal().normalized(); v=d.cross(u); tube([p+(u*math.cos(b)+v*math.sin(b))*r*.93 for b in [z/16*math.tau for z in range(16)]],.022,mat("#f08a10",.35,.5),cyc=True)
    if top==1:
        for s in (-1,1): tube([(s*.26,0,2.02),(s*.32,-.02,2.36),(s*.50,-.05,2.60)],.045,mat(dk,.5,.2)); PM=ball((s*.54,-.06,2.66),(.15,)*3,AC); PM.name="pom"
    if top==2:
        for s in (-1,1): ball((s*.71,-.085,2.02),(.19,.07,.19),AC)
    if top==3:
        for x,z,h_ in ((-.60,1.84,.34),(-.21,2.02,.46),(.21,2.02,.46),(.60,1.84,.34)): tube([(x,.0,z),(x*1.10,0,z+h_*.55),(x*1.16,.02,z+h_)],.19,AC,rads=[1.15,.72,.10])
        if not sk: tube([(1.16,.42,.52),(1.30,.38,.60),(1.36,.36,.72)],.10,AC,rads=[1.1,.7,.1])
    if top==4:
        H=[(0,-.02,2.08),(.015,-.03,2.40),(0,-.05,2.84)]; tube(H,.20,AC,rads=[1.1,.72,.10]); 
        for t in range(3): z=2.24+t*.17; R=.185-.052*t; tube([(math.cos(b)*R,-.03+math.sin(b)*R,z+.03*math.cos(b)) for b in [k/16*math.tau for k in range(16)]],.020,mat("#2fae9c",.35,.5),cyc=True)
    if top==5:
        for s in (-1,1): e=ball((s*.47,-.055,2.36),(.095,.06,.30),mat("#ff9d78",.5,.2),(0,s*.40,0)); e.location.y=-.06
    # ---- 貼紙嘅衫帽同道具 ----
    BALD=[]; cos,sin,tau=math.cos,math.sin,math.tau
    def mesh(V,F,m,nm="o"): e=bpy.data.meshes.new(nm); e.from_pydata(V,[],F); e.materials.append(m); e.polygons.foreach_set("use_smooth",[True]*len(F)); return add(e,nm)
    def lathe(L,m,c=(0,0,0),yk=1,n=72,nm="o"): V=[(c[0]+cos(a/n*tau)*q,c[1]+sin(a/n*tau)*q*yk,c[2]+z) for q,z in L for a in range(n)]; return mesh(V,[(k*n+a,k*n+(a+1)%n,(k+1)*n+(a+1)%n,(k+1)*n+a) for k in range(len(L)-1) for a in range(n)],m,nm)
    def torus(z,R,w,m,yk=.9,y=0,nm="o",N=96,K=20,c2=None):
        o=mesh([(cos(a/N*tau)*(R+w*cos(b/K*tau)),y+sin(a/N*tau)*(R+w*cos(b/K*tau))*yk,z+w*sin(b/K*tau)) for a in range(N) for b in range(K)],[(a*K+b,((a+1)%N)*K+b,((a+1)%N)*K+(b+1)%K,a*K+(b+1)%K) for a in range(N) for b in range(K)],m,nm)
        if c2: o.data.materials.append(c2); [setattr(f,"material_index",((f.index//K)*8//N)%2) for f in o.data.polygons]
        return o
    HR=HAND[-1][0]+Vector((.02,-.20,.02)); RED=mat("#ec3a48",.35,.6); GO=mat("#ffb71c",.18,1); BLU=mat("#3a86ee",.45,.4); SNOW=mat("#ffffff",.6,.1)
    for b in (GO.node_tree.nodes["Principled BSDF"],): b.inputs["Metallic"].default_value=.35
    def hat(z,R): BALD.append(lambda c:c.z>z and c.x**2+c.y**2<R*R)
    if sk=="chef":
        hat(2.0,.60); W_=mat("#ffffff",.6,.1); lathe([(.50,0),(.53,.10),(.51,.42),(.44,.50)],W_,(0,.04,2.02)); torus(2.07,.53,.055,RED,1,.04)
        [ball((cos(t)*.36,.04+sin(t)*.32,2.62),(.31,.31,.27),W_) for t in [k/7*tau for k in range(7)]]; ball((0,.04,2.80),(.36,.34,.24),W_)
        SV=mat("#c9d3e4",.15,1); SV.node_tree.nodes["Principled BSDF"].inputs["Metallic"].default_value=.6; tube([HR+Vector((0,0,z)) for z in (-.42,.1,.62)],.055,SV); ball(HR+Vector((0,-.02,.82)),(.20,.08,.27),SV)
    elif sk=="sleepy":
        hat(2.02,.62); tube([(0,.10,1.98),(.02,.10,2.30),(.18,.08,2.62),(.55,.02,2.74),(.92,-.06,2.50)],.60,BLU,rads=[.98,.90,.62,.34,.12]); torus(2.12,.58,.12,SNOW,.92,.10,"trim"); ball((.97,-.08,2.42),(.17,)*3,SNOW).name="pom"
        ZZ=mat("#5b7cf0",.3,.6)
        for x,z,q in ((-1.10,2.24,.12),(-1.32,2.66,.17)): [tube([(x+a*q,-.3,z+b*q),(x+(a+c)/2*q,-.3,z+(b+d)/2*q),(x+c*q,-.3,z+d*q)],.32*q,ZZ) for a,b,c,d in ((-1,1,1,1),(1,1,-1,-1),(-1,-1,1,-1))]
    elif sk=="birthday":
        hat(2.05,.50); lathe([(.46,0),(.02,.98)],mat("#3a86ee",.35,.6),(0,.02,2.08)); [torus(2.08+q*.98,.46-.44*q+.01,.04,mat("#ffd84a",.3,.6),1,.02) for q in (.22,.47,.70)]; torus(2.10,.47,.075,SNOW,1,.02,"trim"); ball((0,.02,3.08),(.15,)*3,mat("#ff5f8f",.5,.1)).name="pom"
        [ball((x,-.35,z),(q,)*3,mat(c,.3,.6),seg=20) for x,z,q,c in ((-1.02,2.44,.075,"#ffd21f"),(-.68,2.74,.065,"#35b34e"),(.74,2.72,.075,"#ff9a1f"),(1.10,2.42,.065,"#2f86e0"),(-1.30,2.20,.06,"#e8343f"),(.50,3.02,.055,"#8a4bd6"),(-.42,3.04,.055,"#ff9a1f"))]
    elif sk=="egg":
        BALD.append(lambda c:.32<c.z<.80); N=96; K=16; rr=lambda z:1.27*math.sqrt(max(0,1-((z-1.10)/1.09)**2)); V=[]; SP=[(-.55,.42,.15,"#ff9fc4"),(.12,.44,.17,"#8fd0ff"),(.70,.50,.13,"#ffd84a"),(-.20,.20,.10,"#8fe07c"),(.42,.20,.09,"#c9a4ff"),(-.92,.62,.10,"#8fd0ff")]
        for k in range(K+1):
            for a in range(N): z=.06+(.66+.22*abs((a/N*12)%1-.5)*2)*k/K; V.append((cos(a/N*tau)*rr(z),sin(a/N*tau)*rr(z)*.93,z))
        e=mesh(V,[(k*N+a,k*N+(a+1)%N,(k+1)*N+(a+1)%N,(k+1)*N+a) for k in range(K) for a in range(N)],mat("#fff3da",.4,.4)); q=e.modifiers.new("t","SOLIDIFY"); q.thickness=.06; q.offset=1
        for x,z,q,c in SP: Q=Vector((x,-(rr(z)+.06)*.93*math.sqrt(1-(x/(rr(z)+.06))**2),z)); nn=(Q-Vector((0,0,1.10))).normalized(); ball(Q,(q,q*.92,.05),mat(c,.4,.4),nn.to_track_quat('Z','Y').to_euler())
    elif sk=="ice-cream":
        lathe([(.03,-.52),(.25,.10),(.27,.12)],mat("#e2a050",.6,.1),HR); [ball(HR+Vector((0,0,z)),(q,q,q*.9),mat(c,.4,.4)) for z,q,c in ((.26,.28,"#ff9cc6"),(.58,.24,"#fff3d6"),(.82,.08,"#e8343f"))]; [ball(HR+Vector((x,-.20,.10+z)),(.07,.06,.10),mat("#ff9cc6",.4,.4),seg=20) for x,z in ((-.16,0),(0,-.04),(.16,.01))]
    elif sk=="swimming":
        BALD.append(lambda c:.44<c.z<.92 and abs(c.x)<1.2); torus(.68,1.17,.235,RED,.92,c2=mat("#ffffff",.3,.7)); GB=mat("#ffb71c",.25,.8); GL_=mat("#8fe0ff",.05,1); hat(2.02,.5)
        for s in (-1,1): ball((s*.25,-.50,2.13),(.20,.07,.15),GL_,(rad(-24),0,0)); tube([(s*.25+cos(t)*.21,-.53+sin(t)*.05,2.13+sin(t)*.16) for t in [k/24*tau for k in range(24)]],.05,GB,cyc=True)
        tube([(-.06,-.56,2.13),(0,-.57,2.14),(.06,-.56,2.13)],.045,GB)
    elif sk=="winter":
        hat(1.98,.72); KN=mat("#ec3a48",.75,0); lathe([(.64,0)]+[(.66*cos(rad(a)),.04+.60*sin(rad(a))) for a in range(0,91,6)],KN,(0,.05,2.0),.94); [tube([(cos(t)*.665*cos(a),.05+sin(t)*.62*cos(a),2.04+.605*sin(a)) for a in [rad(q) for q in range(4,88,9)]],.022,mat("#ff6b74",.75,0)) for t in [k/22*tau for k in range(22)]]
        torus(2.04,.65,.13,SNOW,.94,.05,"trim"); ball((0,.05,2.76),(.21,)*3,SNOW).name="pom"; BALD.append(lambda c:.66<c.z<.90 and abs(c.x)<1.02)
        torus(.78,.95,.15,KN,.90,c2=mat('#ffffff',.75,0)); [tube(q_,.15,m_) for q_,m_ in (([(.40,-.92,.76),(.47,-1.02,.62),(.49,-1.05,.50)],KN),([(.49,-1.05,.51),(.49,-1.06,.42),(.48,-1.06,.33)],mat('#ffffff',.75,0)),([(.48,-1.06,.34),(.47,-1.06,.24),(.46,-1.06,.14)],KN))]
        [ball((x,-.3,z),(q,)*3,SNOW,seg=20) for x,z,q in ((-.94,2.56,.08),(-1.34,2.24,.06),(.98,2.60,.075),(1.36,2.26,.085),(-.62,2.86,.055),(.56,2.92,.05))]
    elif sk=="king":
        hat(2.0,.62); N=96; V=[]
        for k in range(9):
            for a in range(N): t=a/N*tau+tau/24; h_=abs((a/N*6)%1-.5)*2; V.append((cos(t)*(.55+.10*k/8),.04+sin(t)*(.52+.10*k/8),2.02+(.24+.36*h_)*k/8))
        e=mesh(V,[(k*N+a,k*N+(a+1)%N,(k+1)*N+(a+1)%N,(k+1)*N+a) for k in range(8) for a in range(N)],GO); q=e.modifiers.new("t","SOLIDIFY"); q.thickness=.06; torus(2.06,.57,.075,GO,.95,.04)
        J=[mat(c,.08,1) for c in ("#ff4b5c","#4fb8ff","#5fe08a")]; [ball((cos(t)*.66,.04+sin(t)*.63,2.67),(.085,)*3,J[k%3],seg=24) for k,t in [(k,k/6*tau+tau/24) for k in range(6)]]; [ball((cos(t)*.64,.04+sin(t)*.61,2.17),(.065,.05,.08),J[(k+1)%3],seg=20) for k,t in [(k,rad(-90+(k-1)*38)) for k in range(3)]]
        tube([HR+Vector((0,0,z)) for z in (-1.0,-.2,.50)],.055,GO); ball(HR+Vector((0,0,.68)),(.19,)*3,mat("#4fb8ff",.05,1)); torus(0,.12,.04,GO,1).location=HR+Vector((0,0,.50))
    # ---- 毛 ----
    gd=o.vertex_groups.new(name="d"); gl=o.vertex_groups.new(name="l"); inm=set(); mi=[k for k,m in enumerate(o.data.materials) if m==IN]
    for p in o.data.polygons:
        if p.material_index in mi: inm.update(p.vertices)
    for v in o.data.vertices:
        c=v.co; d=1; l=1
        if v.index in inm or (c.y<-.2 and mouth(c.x,c.z)): d=0
        for e,r in eyesP:
            if (c-e).length<r*1.03: d=0
        if any(b(c) for b in BALD): d=0
        if top==2 and c.y<0 and (abs(c.x)-.71)**2+(c.z-2.02)**2<.036: d=0
        if c.y<0: l=min(l,max(.42,min(1,((abs(c.x)/.95)**2+((c.z-1.35)/.75)**2)**.5)))
        for hp,_ in HAND: l=min(l,.22+max(0,(c-hp).length-.38)*1.8)
        if c.z<.30: l=min(l,.45+c.z)
        if c.y<-.42 and c.z<.24: l=min(l,.35)
        if c.z>2.02: l=min(l,.62)
        gd.add([v.index],d,"REPLACE"); gl.add([v.index],max(.12,min(1,l)),"REPLACE")
    def fur(o,n,L,ch,vg=True):
        o.modifiers.new("f","PARTICLE_SYSTEM"); y=o.particle_systems[-1]; s=y.settings; s.type="HAIR"; s.use_advanced_hair=True; s.count=n; s.hair_step=4; s.emit_from="FACE"; s.use_modifier_stack=False; s.distribution="RAND"
        s.normal_factor=L/4; s.object_align_factor=(0,-.10*L/4,-.55*L/4); s.brownian_factor=.12*L/4
        s.child_type="INTERPOLATED"; s.rendered_child_count=ch; s.child_percent=1; s.clump_factor=.45; s.clump_shape=.1; s.roughness_2=.02; s.roughness_endpoint=.03; s.child_length=1
        s.radius_scale=.01; s.root_radius=1.0; s.tip_radius=.18; s.render_step=3; s.material=1
        if vg: y.vertex_group_density="d"; y.vertex_group_length="l"
    fur(o,9000,.135,14); [fur(x,700,.07,10,False) for x in list(bpy.data.objects) if x.name.startswith("pom")]; [fur(x,2200,.07,10,False) for x in list(bpy.data.objects) if x.name.startswith("trim")]
    try: sc.cycles_curves.shape="RIBBONS"
    except Exception as e: print(e)
    # ---- 燈、鏡 ----
    rig=add(None,"rig"); rig.rotation_euler=(0,0,rad(-7))
    def area(loc,e,sz,col): l=bpy.data.lights.new("l","AREA"); l.energy=e; l.size=sz; l.color=col; x=add(l); x.location=loc; x.rotation_euler=(Vector((0,0,1.1))-Vector(loc)).to_track_quat("-Z","Y").to_euler(); x.parent=rig
    area((-3.2,-4.2,4.6),270,2.8,(1,.97,.9)); area((4,-3.6,2),120,4,(.88,.94,1)); area((2.6,3.4,4),420,2,(1,.95,.85)); area((-3.4,2.6,2.4),260,2,(1,.95,.85))
    w=bpy.data.worlds.new("w"); sc.world=w; w.use_nodes=True; b=w.node_tree.nodes["Background"]; b.inputs[0].default_value=(.9,.95,1,1); b.inputs[1].default_value=.65
    cam=bpy.data.cameras.new("c"); co=add(cam); T=Vector((0,0,1.46)); co.location=T+Vector((0,-9.8,.8)); co.rotation_euler=(T-co.location).to_track_quat("-Z","Y").to_euler(); cam.lens=36*9.4/(2.92*1.06)
    if sk:
        bpy.context.view_layer.update(); pt=[x.matrix_world@Vector(c) for x in bpy.data.objects if x.type in("MESH","CURVE") and x.scale.x>.01 for c in x.bound_box]; x0,x1=min(q.x for q in pt),max(q.x for q in pt); z0,z1=min(q.z for q in pt),max(q.z for q in pt); T=Vector(((x0+x1)/2,0,(z0+z1)/2)); co.location=T+Vector((0,-9.8,.8)); cam.lens=36*9.4/(max(x1-x0,z1-z0)*1.12)
    co.parent=rig; sc.camera=co
    r=sc.render; r.engine="CYCLES"; sc.cycles.samples=SPP; sc.cycles.use_denoising=True; sc.cycles.adaptive_threshold=.03; sc.cycles.max_bounces=5; r.threads_mode="FIXED"; r.threads=THR
    r.film_transparent=True; r.resolution_x=r.resolution_y=SIZE; r.image_settings.file_format="PNG"; r.image_settings.color_mode="RGBA"; sc.view_settings.view_transform="Standard"; r.filepath=os.path.join(OUT,f"{job}.png"); bpy.ops.render.render(write_still=True)
bad=[]
for j in JOBS:
    try: build(j)
    except Exception: import traceback; traceback.print_exc(); bad.append(j)
if bad: print("壞咗：",bad); sys.exit(1)
