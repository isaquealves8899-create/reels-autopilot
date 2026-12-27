from setup import *
R=math.radians
def wrot(ob,bn,ax,deg):
    bpy.context.view_layer.update();pb=ob.pose.bones[bn];h=pb.head.copy();M=Matrix.Translation(h)@Matrix.Rotation(R(deg),4,ax)@Matrix.Translation(-h);pb.matrix=M@pb.matrix
def empty(n,loc):
    e=bpy.data.objects.new(n,None);bpy.context.scene.collection.objects.link(e);e.location=loc;return e
def ik(man,bn,tg,pole,ang,n):
    c=man.pose.bones[bn].constraints.new('IK');c.target=tg;c.pole_target=pole;c.pole_angle=R(ang);c.chain_count=n;c.iterations=60;return c
def flat(name,c,rough=.6,em=0,al=1):
    m=bpy.data.materials.new(name);m.use_nodes=True;p=m.node_tree.nodes['Principled BSDF'];p.inputs['Base Color'].default_value=(*c,1);p.inputs['Roughness'].default_value=rough
    if em:p.inputs['Emission Color'].default_value=(*c,1);p.inputs['Emission Strength'].default_value=em
    p.inputs['Alpha'].default_value=al;return m
def build(w=360,h=494,n=16):
    s,cr,man,cm=go(w,h,n)
    # tira olho direito quebrado
    import bmesh;bm=bmesh.new();bm.from_mesh(cm.data);dl=bm.verts.layers.deform.active;gi={g.index:g.name for g in cm.vertex_groups}
    k=[v for v in bm.verts if v[dl].items() and 'r_eyeball' in gi[max(v[dl].items(),key=lambda x:x[1])[0]]];bmesh.ops.delete(bm,geom=k,context='VERTS');bm.to_mesh(cm.data);bm.free()
    root=cr
    while root.parent:root=root.parent
    P=empty('CROCP',(0,0,0));root.parent=P;P.scale=(1.5,)*3;P.location=(.07,1.72,0);bpy.context.view_layer.update()
    # verde mais vivo
    nt=cm.data.materials[0].node_tree;bs=[x for x in nt.nodes if x.type=='BSDF_PRINCIPLED'][0];lk=bs.inputs['Base Color'].links[0];src=lk.from_socket
    bw=nt.nodes.new('ShaderNodeRGBToBW');nt.links.new(src,bw.inputs[0]);rp=nt.nodes.new('ShaderNodeMapRange');rp.inputs[1].default_value=.10;rp.inputs[2].default_value=.30;rp.inputs[3].default_value=1;rp.inputs[4].default_value=0;nt.links.new(bw.outputs[0],rp.inputs[0])
    hs=nt.nodes.new('ShaderNodeMix');hs.data_type='RGBA';hs.blend_type='MULTIPLY';nt.links.new(rp.outputs[0],hs.inputs[0]);hs.inputs[7].default_value=(1.6,3.4,.7,1);nt.links.new(src,hs.inputs[6])
    ga=nt.nodes.new('ShaderNodeHueSaturation');ga.inputs['Saturation'].default_value=1.35;nt.links.new(hs.outputs[2],ga.inputs['Color']);nt.links.new(ga.outputs[0],bs.inputs['Base Color'])
    for l in list(bs.inputs['Roughness'].links):nt.links.remove(l)
    bs.inputs['Roughness'].default_value=.42
    return s,cr,man,cm,P
def body(man,y=.62,z=-.36,lean=42):
    man.location=(0,y,z)
    for b in man.pose.bones:b.rotation_mode='QUATERNION'
    for b,k in(('spine05',.15),('spine04',.25),('spine03',.25),('spine02',.2),('spine01',.15)):wrot(man,b,'X',lean*k)
    wrot(man,'neck01','X',-10);wrot(man,'head','X',-lean*.25)
    fl=empty('FL',(.42,y+.05,.10));fr=empty('FR',(-.42,y+.05,.10));pl=empty('PL',(.75,y-1.2,.5));pr=empty('PR',(-.75,y-1.2,.5))
    for sd,f,p in(('L',fl,pl),('R',fr,pr)):ik(man,'lowerleg02.'+sd,f,p,-90,4)
def arms(man):
    T={}
    for sd,x in(('L',1),('R',-1)):
        T[sd]=empty('H'+sd,(.2*x,-.4,.7));p=empty('EP'+sd,(1.0*x,.3,.5));ik(man,'lowerarm02.'+sd,T[sd],p,-90 if sd=='L' else -90,4)
        c=man.pose.bones['wrist.'+sd].constraints.new('COPY_ROTATION');c.target=T[sd];c.target_space='WORLD';c.owner_space='WORLD';T[sd].rotation_mode='XYZ'
    return T

def frame(f,n,side):
    f=V(f).normalized();n=V(n);n=(n-f*n.dot(f)).normalized();x=n if side=='L' else -n;z=x.cross(f);return Matrix((x,f,z)).transposed()
AX={}
def initcurl(man):
    bpy.context.view_layer.update()
    for sd in'LR':
        for i in range(1,6):
            pb=man.pose.bones[f'finger{i}-1.{sd}'];tipb=man.pose.bones[f'finger{i}-3.{sd}'];w=man.pose.bones['wrist.'+sd];best=None
            for ax in'XYZ':
                for sg in(1,-1):
                    pb.rotation_quaternion=Quaternion({'X':(1,0,0),'Y':(0,1,0),'Z':(0,0,1)}[ax],R(30*sg));bpy.context.view_layer.update()
                    pn=w.matrix.to_3x3().col[0]*(1 if sd=='L' else -1);d=tipb.tail.dot(pn)
                    if best is None or d>best[0]:best=(d,ax,sg)
            pb.rotation_quaternion=(1,0,0,0);AX[(sd,i)]=best[1:]
    print('curl',AX)
def curl(man,sd,a,thumb=None):
    for i in range(1,6):
        ax,sg=AX[(sd,i)];v={'X':(1,0,0),'Y':(0,1,0),'Z':(0,0,1)}[ax];k=a if i>1 else (thumb if thumb is not None else a*.6)
        for j,w in((1,.8),(2,1.1),(3,.7)):man.pose.bones[f'finger{i}-{j}.{sd}'].rotation_quaternion=Quaternion(v,R(k*w*sg))
def hand(T,sd,loc,f,n):T[sd].location=loc;T[sd].rotation_euler=frame(f,n,sd).to_euler()
class Croc:
    def __init__(c,cr,P):
        c.cr=cr;c.P=P;c.J=[b for b in cr.pose.bones if b.name.startswith('head_jaws')][0];c.b0=c.J.matrix_basis.copy();c.H=[b for b in cr.pose.bones if b.name.startswith('head_skn')][0];c.h0=c.H.matrix_basis.copy()
    def jaw(c,a):c.J.matrix_basis=c.b0@Matrix.Rotation(R(-a),4,'X') # a=0 aberta, ~22 fechada
    def neck(c,deg):
        cr=c.cr;bpy.context.view_layer.update()
        if not hasattr(c,'nb'):
            c.nb=[[b for b in cr.pose.bones if b.name.startswith(n)][0] for n in('neck_01','neck_02','head_skn')];c.n0=[b.matrix_basis.copy() for b in c.nb]
        for b,m in zip(c.nb,c.n0):b.matrix_basis=m
        bpy.context.view_layer.update();ax=(cr.matrix_world.to_3x3().inverted()@V((1,0,0))).normalized()
        for b,k in zip(c.nb,(.3,.3,.4)):
            h=b.head.copy();b.matrix=Matrix.Translation(h)@Matrix.Rotation(R(-deg*k),4,ax)@Matrix.Translation(-h)@b.matrix;bpy.context.view_layer.update()
def section(cm,y,dy=.02):
    bpy.context.view_layer.update();e=cm.evaluated_get(bpy.context.evaluated_depsgraph_get());m=e.to_mesh();Q=[e.matrix_world@v.co for v in m.vertices];Q=[p for p in Q if abs(p.y-y)<dy and p.z>.05];e.to_mesh_clear()
    return (min(p.x for p in Q),max(p.x for p in Q),min(p.z for p in Q),max(p.z for p in Q)) if Q else None
