import bpy, math
from mathutils import Vector, Matrix
rad=math.radians
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene
def lin(h): c=[int(h[i:i+2],16)/255 for i in (1,3,5)]; return tuple(x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4 for x in c)+(1,)
def mat(n,col,rough=.38,sss=0,coat=.25,emit=0,col2=None,z0=0,z1=1):
    m=bpy.data.materials.new(n); m.use_nodes=True; t=m.node_tree; b=t.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value=lin(col)
    b.inputs["Roughness"].default_value=rough; b.inputs["Coat Weight"].default_value=coat; b.inputs["Coat Roughness"].default_value=.15
    if sss: b.inputs["Subsurface Weight"].default_value=sss; b.inputs["Subsurface Radius"].default_value=(.25,.35,.12); b.inputs["Subsurface Scale"].default_value=.3
    if emit: b.inputs["Emission Color"].default_value=lin(col); b.inputs["Emission Strength"].default_value=emit
    if col2:   # 上下漸變
        g=t.nodes.new("ShaderNodeNewGeometry"); s=t.nodes.new("ShaderNodeSeparateXYZ"); r=t.nodes.new("ShaderNodeMapRange"); x=t.nodes.new("ShaderNodeMix"); x.data_type="RGBA"
        r.inputs[1].default_value=z0; r.inputs[2].default_value=z1; x.inputs[6].default_value=lin(col); x.inputs[7].default_value=lin(col2)
        t.links.new(g.outputs["Position"],s.inputs[0]); t.links.new(s.outputs[2],r.inputs[0]); t.links.new(r.outputs[0],x.inputs[0]); t.links.new(x.outputs[2],b.inputs["Base Color"])
    return m
root=bpy.data.objects.new("root",None); sc.collection.objects.link(root)
def fin(o,m,sub=0):
    o.data.materials.append(m); o.parent=root
    if o.type=="MESH":
        for p in o.data.polygons: p.use_smooth=True
        if sub: s=o.modifiers.new("s","SUBSURF"); s.levels=s.render_levels=sub
    return o
def ball(c,s,m,rot=(0,0,0),seg=48):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg,ring_count=seg//2,radius=1); o=bpy.context.object; o.location=c; o.scale=s; o.rotation_euler=rot; return fin(o,m)
def mesh(n,v,f,m,sub=0): d=bpy.data.meshes.new(n); d.from_pydata([tuple(x) for x in v],[],f); d.update(); o=bpy.data.objects.new(n,d); sc.collection.objects.link(o); return fin(o,m,sub)
def tube(pts,r,m,cyc=False,rads=None):
    c=bpy.data.curves.new("t","CURVE"); c.dimensions="3D"; c.bevel_depth=r; c.bevel_resolution=8; c.resolution_u=10; c.use_fill_caps=True; s=c.splines.new("BEZIER"); s.bezier_points.add(len(pts)-1); s.use_cyclic_u=cyc
    for i,(b,p) in enumerate(zip(s.bezier_points,pts)): b.co=p; b.handle_left_type=b.handle_right_type="AUTO"; b.radius=rads[i] if rads else 1
    o=bpy.data.objects.new("t",c); sc.collection.objects.link(o); return fin(o,m)
