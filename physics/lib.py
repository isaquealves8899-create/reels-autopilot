from pose import *
from mathutils.bvhtree import BVHTree
import random,time
def ss(a,b,x):
    x=max(0,min(1,(x-a)/(b-a)));return x*x*(3-2*x)
def mix(a,b,t):return V(a).lerp(V(b),t)
def bump(a,b,c,d,x):return ss(a,b,x)*(1-ss(c,d,x))
def fast(s):
    c=s.cycles;c.denoising_quality='FAST';c.denoising_prefilter='FAST';c.max_bounces=3;c.diffuse_bounces=1;c.glossy_bounces=1;c.caustics_reflective=False;c.caustics_refractive=False
    for o in bpy.data.objects:
        for m in o.modifiers:
            if m.type=='SUBSURF':m.show_render=False
def noisy(m,scale,st,det=5):
    n=m.node_tree;no=n.nodes.new('ShaderNodeTexNoise');no.inputs['Scale'].default_value=scale;no.inputs['Detail'].default_value=det;bp=n.nodes.new('ShaderNodeBump');bp.inputs['Strength'].default_value=st;n.links.new(no.outputs[0],bp.inputs['Height']);n.links.new(bp.outputs[0],n.nodes['Principled BSDF'].inputs['Normal']);return m
def plane(n,size,loc,mat):
    bpy.ops.mesh.primitive_plane_add(size=size,location=loc);o=bpy.context.object;o.name=n;o.data.materials.append(mat);return o
def box(n,dim,loc,mat,bev=.0,rot=(0,0,0)):
    bpy.ops.mesh.primitive_cube_add(size=1,location=loc);o=bpy.context.object;o.name=n;o.scale=dim;o.rotation_euler=rot;o.data.materials.append(mat)
    if bev:
        bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);m=o.modifiers.new('b','BEVEL');m.width=bev;m.segments=2
    return o
def ball(n,r,loc,mat,seg=24):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg,ring_count=seg//2,radius=r,location=loc);o=bpy.context.object;o.name=n;bpy.ops.object.shade_smooth();o.data.materials.append(mat);return o
def mounts(col=(.10,.32,.72),x0=0,axis='y',z=0):
    mt=flat('mont',col,1);random.seed(5)
    for i in range(16):
        a=(-130+i*16+random.random()*8);b=95+random.random()*20;loc=(a,b,z+2) if axis=='y' else (-b,a,z+2)
        bpy.ops.mesh.primitive_cone_add(vertices=7,radius1=14+random.random()*14,depth=7+random.random()*11,location=loc);bpy.context.object.data.materials.append(mt);bpy.context.object.rotation_euler[2]=random.random()*3
def light(rot,e=3.0):
    for l in [o for o in bpy.data.objects if o.type=='LIGHT']:l.rotation_euler=rot;l.data.energy=e
class Paint:
    """raio X pintado na pele: blobs em coordenadas de um empty"""
    def __init__(p,mat,emp):
        p.nt=nt=mat.node_tree;p.bs=[x for x in nt.nodes if x.type=='BSDF_PRINCIPLED'][0];p.tc=p.nd('ShaderNodeTexCoord');p.tc.object=emp;sx=p.nd('ShaderNodeSeparateXYZ');p.ln(p.tc.outputs['Object'],sx.inputs[0]);p.X,p.Y,p.Z=sx.outputs;p.nz=p.nd('ShaderNodeTexNoise');p.nz.inputs['Scale'].default_value=9;p.ln(p.tc.outputs['Object'],p.nz.inputs['Vector'])
        inp=p.bs.inputs['Base Color']
        if inp.links:p.bc=inp.links[0].from_socket
        else:
            q=p.nd('ShaderNodeRGB');q.outputs[0].default_value=inp.default_value;p.bc=q.outputs[0]
        p.em=p.bc;p.st=p.val(0);p.V={}
    def ln(p,a,b):p.nt.links.new(a,b)
    def nd(p,t,**k):
        x=p.nt.nodes.new(t)
        for a,v in k.items():setattr(x,a,v)
        return x
    def val(p,v):q=p.nd('ShaderNodeValue');q.outputs[0].default_value=v;return q.outputs[0]
    def m(p,op,a,b=None):
        q=p.nd('ShaderNodeMath',operation=op)
        for i,v in enumerate((a,b)):
            if v is None:continue
            if hasattr(v,'links'):p.ln(v,q.inputs[i])
            else:q.inputs[i].default_value=v
        return q.outputs[0]
    def over(p,base,col,fac):
        q=p.nd('ShaderNodeMix',data_type='RGBA');p.ln(base,q.inputs[6]);p.ln(fac,q.inputs[0])
        if hasattr(col,'links'):p.ln(col,q.inputs[7])
        else:q.inputs[7].default_value=(*col,1)
        return q.outputs[2]
    def blob(p,name,cy,cz,ry,rz,rot,kind,col=(.1,.85,1),soft=.15,wob=.35,freq=26,side=None):
        M=p.m;c,sn=math.cos(R(rot)),math.sin(R(rot));y=M('SUBTRACT',p.Y,cy);z=M('SUBTRACT',p.Z,cz);u=M('DIVIDE',M('ADD',M('MULTIPLY',y,c),M('MULTIPLY',z,sn)),ry);v=M('DIVIDE',M('SUBTRACT',M('MULTIPLY',z,c),M('MULTIPLY',y,sn)),rz)
        d=M('ADD',M('SQRT',M('ADD',M('MULTIPLY',u,u),M('MULTIPLY',v,v))),M('MULTIPLY',M('SUBTRACT',p.nz.outputs[0],.5),wob));mr=p.nd('ShaderNodeMapRange',interpolation_type='SMOOTHSTEP');p.ln(d,mr.inputs[0]);mr.inputs[1].default_value=1;mr.inputs[2].default_value=1-soft;mr.inputs[3].default_value=0;mr.inputs[4].default_value=1
        F=p.val(0);G=p.val(.3);PH=p.val(0);p.V[name]=(F,G,PH);f=M('MULTIPLY',mr.outputs[0],F)
        if side is not None:f=M('MULTIPLY',f,M('GREATER_THAN',p.X,side))
        if kind=='muscle':
            fib=M('ADD',M('MULTIPLY',M('SINE',M('ADD',M('MULTIPLY',v,freq),M('MULTIPLY',p.nz.outputs[0],9))),.5),.5);q=p.nd('ShaderNodeMix',data_type='RGBA');q.inputs[6].default_value=(.42,.01,.03,1);q.inputs[7].default_value=(1,.22,.20,1);p.ln(fib,q.inputs[0]);col=q.outputs[2];g=M('MULTIPLY',f,G)
        elif kind=='nerve':
            w=M('ADD',M('MULTIPLY',M('SINE',M('SUBTRACT',M('MULTIPLY',u,freq),PH)),.5),.5);q=p.nd('ShaderNodeMix',data_type='RGBA');q.inputs[6].default_value=(.55,.06,.22,1);q.inputs[7].default_value=(*col,1);p.ln(w,q.inputs[0]);col=q.outputs[2];g=M('MULTIPLY',M('MULTIPLY',f,G),M('ADD',w,.25))
        elif kind=='brain':
            vo=p.nd('ShaderNodeTexNoise');vo.inputs['Scale'].default_value=freq;vo.inputs['Distortion'].default_value=2.5;p.ln(p.tc.outputs['Object'],vo.inputs['Vector']);w=M('ADD',M('MULTIPLY',M('SINE',M('ADD',M('MULTIPLY',vo.outputs[0],42),PH)),.5),.5);q=p.nd('ShaderNodeMix',data_type='RGBA');q.inputs[6].default_value=(.75,.12,.25,1);q.inputs[7].default_value=(*col,1);p.ln(w,q.inputs[0]);col=q.outputs[2];g=M('MULTIPLY',f,G)
        else:g=M('MULTIPLY',f,G)
        p.bc=p.over(p.bc,col,f);p.em=p.over(p.em,col,f);p.st=M('ADD',p.st,g)
    def done(p):p.ln(p.bc,p.bs.inputs['Base Color']);p.ln(p.em,p.bs.inputs['Emission Color']);p.ln(p.st,p.bs.inputs['Emission Strength'])
    def set(p,n,f=None,g=None,ph=None):
        for s,v in zip(p.V[n],(f,g,ph)):
            if v is not None:s.default_value=v
class Cam:
    """tomadas: lista de listas (quadro, pos, alvo, lente)"""
    def __init__(c,s,shots,fst=1.2):
        c.sh=shots;c.c=cam(s,(1,1,1),(0,0,0),50);c.c.data.dof.use_dof=True;c.c.data.dof.aperture_fstop=fst;c.c.data.clip_end=2000
    def at(c,f,shake=0,focus=None):
        K=c.sh[0]
        for q in c.sh:
            if f>=q[0][0]:K=q
        i=0
        while i<len(K)-2 and f>K[i+1][0]:i+=1
        a,b=K[i],K[i+1];p0=K[max(i-1,0)];p3=K[min(i+2,len(K)-1)];h=b[0]-a[0];u=max(0,min(1,(f-a[0])/h))
        def cr(P0,A,B,P3):
            A,B,P0,P3=[V(x) if hasattr(x,'__len__') else V((x,0,0)) for x in(A,B,P0,P3)];m1=(B-P0)*(h/max(1,b[0]-p0[0])) if i else V((0,0,0));m2=(P3-A)*(h/max(1,p3[0]-a[0])) if i<len(K)-2 else V((0,0,0));u2,u3=u*u,u**3;return A*(2*u3-3*u2+1)+m1*(u3-2*u2+u)+B*(3*u2-2*u3)+m2*(u3-u2)
        l,t,le=cr(p0[1],a[1],b[1],p3[1]),cr(p0[2],a[2],b[2],p3[2]),cr(p0[3],a[3],b[3],p3[3]).x
        l=l+V((shake*math.sin(f*2.1),0,shake*math.cos(f*2.7)));t=t+V((0,0,shake*math.sin(f*3.1)))
        c.c.location=l;c.c.rotation_euler=(t-l).to_track_quat('-Z','Y').to_euler();c.c.data.lens=le;c.c.data.dof.focus_distance=((V(focus) if focus else t)-l).length
def imp(e0,f,k=6):return math.exp(-(f-e0)*.3) if f>=e0 else 0
def rx(arm,bn,deg,axis=(1,0,0)):
    b=arm.pose.bones[bn];ax=(arm.data.bones[bn].matrix_local.to_3x3().inverted()@V(axis)).normalized();b.rotation_mode='QUATERNION';b.rotation_quaternion=Quaternion(ax,R(deg))
def stand(man,x,y,z,yaw,lean=0,spread=.12):
    """homem de pe; devolve matriz local->mundo"""
    for b in man.pose.bones:b.rotation_mode='QUATERNION'
    for b,k in(('spine05',.15),('spine04',.25),('spine03',.25),('spine02',.2),('spine01',.15)):wrot(man,b,'X',lean*k)
    man.location=(x,y,z);man.rotation_euler=(0,0,R(yaw));bpy.context.view_layer.update();return man.matrix_world.copy()
def armsW(man,M,poleL=(1.1,.5,.9),poleR=(-1.1,.5,.9)):
    T={}
    for sd,p in(('L',poleL),('R',poleR)):
        T[sd]=empty('H'+sd,M@V((.25 if sd=='L' else -.25,-.4,1.1)));e=empty('EP'+sd,M@V(p));ik(man,'lowerarm02.'+sd,T[sd],e,-90,4);c=man.pose.bones['wrist.'+sd].constraints.new('COPY_ROTATION');c.target=T[sd];c.target_space='WORLD';c.owner_space='WORLD'
    return T
def loop(s,state,FR,OUT):
    for f in FR:
        p=f'{D}{OUT}/{f:04d}.png'
        if os.path.exists(p):continue
        t0=time.time();state(f);s.render.filepath=p;s.render.image_settings.file_format='PNG';s.render.image_settings.compression=15;bpy.ops.render.render(write_still=True);print('QUADRO',f,round(time.time()-t0,1),flush=True)
def nocroc():
    for o in list(bpy.data.objects):
        r=o
        while r.parent:r=r.parent
        if o.name=='CROC' or r.name.startswith(('Sketchfab','GLTF','CROCP','root')) or 'Object_150' in o.name:bpy.data.objects.remove(o)
def importg(f):
    b=set(bpy.data.objects);bpy.ops.import_scene.gltf(filepath=D+f);n=[o for o in bpy.data.objects if o not in b];bpy.context.view_layer.update()
    ms=[o for o in n if o.type=='MESH' and o.name[:9]!='Icosphere']
    for o in ms:
        mw=o.matrix_world.copy();o.parent=None;o.matrix_world=mw
    for o in ms:
        o.data.transform(o.matrix_world);o.matrix_world=Matrix()
    for o in n:
        if o not in ms:bpy.data.objects.remove(o)
    return ms
def catrig(ms,name):
    A=bpy.data.armatures.new(name);ao=bpy.data.objects.new(name,A);bpy.context.scene.collection.objects.link(ao);bpy.context.view_layer.objects.active=ao;bpy.ops.object.mode_set(mode='EDIT')
    def b(n,h,t,p=None):
        e=A.edit_bones.new(n);e.head=h;e.tail=t
        if p:e.parent=A.edit_bones[p]
    b('hip',(0,.62,.14),(0,.72,.14));b('sp1',(0,.62,.14),(0,.15,.12),'hip');b('sp2',(0,.15,.12),(0,-.35,.08),'sp1');b('neck',(0,-.35,.08),(0,-.70,.08),'sp2');b('head',(0,-.70,.08),(0,-1.0,.08),'neck')
    pr='hip';P=[(.70,.20),(.78,.30),(.85,.40),(.90,.50),(.95,.59),(1.0,.68)]
    for i in range(5):b(f't{i}',(0,*P[i]),(0,*P[i+1]),pr);pr=f't{i}'
    for sd,x in(('L',.10),('R',-.10)):
        b('fa'+sd,(x,-.38,-.02),(x,-.36,-.30),'sp2');b('fb'+sd,(x,-.36,-.30),(x,-.38,-.58),'fa'+sd);b('fc'+sd,(x,-.38,-.58),(x,-.46,-.66),'fb'+sd)
        b('ba'+sd,(x,.60,.05),(x,.50,-.25),'hip');b('bb'+sd,(x,.50,-.25),(x,.74,-.45),'ba'+sd);b('bc'+sd,(x,.74,-.45),(x,.60,-.66),'bb'+sd)
    bpy.ops.object.mode_set(mode='OBJECT')
    body=max(ms,key=lambda o:len(o.data.vertices));
    import bmesh;bm=bmesh.new();bm.from_mesh(body.data);n0=len(bm.verts);bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=.0008);bm.to_mesh(body.data);print('fundidos',n0-len(bm.verts));bm.free()
    body.data.polygons.foreach_set('use_smooth',[True]*len(body.data.polygons));print('dorso',[(y/10,round(max(v.co.z for v in body.data.vertices if abs(v.co.x)<.05 and abs(v.co.y-y/10)<.05),3)) for y in(-9,-8,-7,-6,-5,-4,-3,-2,0,2,4,6)])
    bpy.ops.object.select_all(action='DESELECT');body.select_set(True);ao.select_set(True);bpy.context.view_layer.objects.active=ao;bpy.ops.object.parent_set(type='ARMATURE_AUTO')
    nw=sum(1 for v in body.data.vertices if not v.groups)
    for o in ms:
        if o is body:continue
        g=o.vertex_groups.new(name='head');g.add(range(len(o.data.vertices)),1,'REPLACE');m=o.modifiers.new('a','ARMATURE');m.object=ao;o.parent=ao
    print('sem peso',nw);return ao,body

def suit():
    o=[o for o in bpy.data.objects if 'casualsuit' in o.name][0];m=flat('traje',(1,.42,.0),.75);n=m.node_tree;tc=n.nodes.new('ShaderNodeTexCoord');sx=n.nodes.new('ShaderNodeSeparateXYZ');n.links.new(tc.outputs['Generated'],sx.inputs[0]);g=n.nodes.new('ShaderNodeMath');g.operation='GREATER_THAN';g.inputs[1].default_value=.628;n.links.new(sx.outputs['Z'],g.inputs[0])
    q=n.nodes.new('ShaderNodeMix');q.data_type='RGBA';q.inputs[6].default_value=(.05,.09,.28,1);q.inputs[7].default_value=(1,.42,0,1);n.links.new(g.outputs[0],q.inputs[0]);n.links.new(q.outputs[2],n.nodes['Principled BSDF'].inputs['Base Color'])
    o.data.materials.clear();o.data.materials.append(m)
    for p in o.data.polygons:p.material_index=0
